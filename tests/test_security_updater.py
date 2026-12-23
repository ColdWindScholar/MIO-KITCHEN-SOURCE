"""Regression tests for the updater supply-chain guards in `config`."""
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import tempfile
import tarfile
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def cfg():
    loader = importlib.machinery.SourceFileLoader('mio_updater_config', str(ROOT / 'config'))
    spec = importlib.util.spec_from_loader('mio_updater_config', loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


@pytest.mark.parametrize('member', ['../evil', '/etc/passwd', 'a/../../b', 'sub/../../../escape'])
def test_safe_member_target_rejects_traversal(cfg, tmp_path, member):
    dest = tmp_path / 'extract'
    dest.mkdir()
    with pytest.raises(RuntimeError, match='Unsafe path'):
        cfg._safe_member_target(str(dest), member)


def test_safe_member_target_accepts_normal_path(cfg, tmp_path):
    dest = tmp_path / 'extract'
    assert cfg._safe_member_target(str(dest), 'sub/file.bin') == str(dest / 'sub' / 'file.bin')


def test_safe_extract_zip_member_rejects_zip_slip(cfg, tmp_path):
    dest = tmp_path / 'extract'
    dest.mkdir()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as zf:
        zf.writestr('../escaped.txt', 'pwned')
    buf.seek(0)
    with zipfile.ZipFile(buf, 'r') as zf:
        with pytest.raises(RuntimeError, match='Unsafe path'):
            cfg.safe_extract_zip_member(zf, zf.infolist()[0], str(dest))
    assert not (tmp_path / 'escaped.txt').exists()


def test_safe_extract_tar_member_rejects_device(cfg, tmp_path):
    member = tarfile.TarInfo('dev/null')
    member.type = tarfile.CHRTYPE
    member.devmajor = 1
    member.devminor = 3
    with pytest.raises(RuntimeError, match='Block/char device'):
        cfg.safe_extract_tar_member(None, member, str(tmp_path))


def test_verify_file_accepts_intact_and_rejects_tampered(cfg, tmp_path, monkeypatch):
    target = tmp_path / 'binary'
    payload = b'verified-binary-contents'
    target.write_bytes(payload)
    rel = cfg.manifest_rel(str(target))
    entry = {'sha256': hashlib.sha256(payload).hexdigest(), 'size': len(payload)}
    monkeypatch.setattr(cfg, 'load_manifest', lambda: {rel: entry})

    assert cfg.verify_file(str(target), remove_on_mismatch=False) is True

    target.write_bytes(payload + b'X')
    assert cfg.verify_file(str(target), remove_on_mismatch=False) is False

    target.write_bytes(payload)
    assert cfg.verify_file(str(target), remove_on_mismatch=True) is True
    # Same size but different content must fail SHA-256 and remove the bad file.
    target.write_bytes(b'X' * len(payload))
    assert cfg.verify_file(str(target), remove_on_mismatch=True) is False
    assert not target.exists()


def test_download_api_uses_tls_verification(cfg, monkeypatch):
    class FakeResponse:
        headers = {'Content-Length': '4'}

        def iter_content(self, chunk_size):
            yield b'data'

    seen = {}

    class FakeSession:
        def head(self, url):
            return FakeResponse()

        def get(self, url, **kwargs):
            seen.update(kwargs)
            return FakeResponse()

    monkeypatch.setattr(cfg.requests, 'Session', FakeSession)
    with tempfile.TemporaryDirectory() as dest:
        list(cfg.download_api('https://example.test/file.bin', dest))
        assert seen['verify'] is True
        assert (Path(dest) / 'file.bin').read_bytes() == b'data'


def test_manifest_matches_shipped_binaries(cfg, monkeypatch):
    monkeypatch.chdir(ROOT)
    data = json.loads((ROOT / 'bin' / 'manifest.json').read_text(encoding='utf-8'))
    assert data['version'] == 1
    assert len(data['files']) >= 100
    for rel, entry in data['files'].items():
        path = ROOT / rel
        assert path.is_file(), f'missing recorded binary: {rel}'
        assert path.stat().st_size == entry['size'], f'size mismatch: {rel}'
        assert cfg._sha256_file(str(path)) == entry['sha256'], f'hash mismatch: {rel}'
