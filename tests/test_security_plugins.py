"""Regression tests for plugin sandbox and safe MPK extraction."""
import io
import zipfile
from pathlib import Path

import pytest

from src.core.plugin_sandbox import _validate_plugin_command, safe_extract_zip_members

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('command', [
    "self.gavs['foo'] = 'bar'",
    "info('hello')",
    "run_plugin('my_plugin')",
    'clear()',
])
def test_valid_plugin_panel_commands(command):
    assert _validate_plugin_command(command) is not None


@pytest.mark.parametrize('command', [
    'import os',
    'from os import system',
    "os.system('id')",
    "open('/etc/passwd').read()",
    "self.gavs.update({'x': 1})",
    "__import__('subprocess').run(['id'])",
    'self.master.close()',
])
def test_blocked_plugin_panel_commands(command):
    with pytest.raises((ValueError, SyntaxError)):
        _validate_plugin_command(command)


def test_safe_extract_zip_members_extracts_normal_files(tmp_path):
    dest = tmp_path / 'plugin'
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as zf:
        zf.writestr('main.py', 'print("ok")')
        zf.writestr('assets/icon.png', b'png')
    buf.seek(0)
    with zipfile.ZipFile(buf, 'r') as zf:
        safe_extract_zip_members(zf, str(dest))
    assert (dest / 'main.py').read_text() == 'print("ok")'
    assert (dest / 'assets' / 'icon.png').read_bytes() == b'png'


@pytest.mark.parametrize('member', ['../evil.txt', '/etc/passwd', 'a/../../evil.txt', 'a\\..\\..\\evil.txt'])
def test_safe_extract_zip_members_rejects_zip_slip(tmp_path, member):
    dest = tmp_path / 'plugin'
    dest.mkdir()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as zf:
        zf.writestr(member, 'pwned')
    buf.seek(0)
    with zipfile.ZipFile(buf, 'r') as zf:
        with pytest.raises(RuntimeError, match='Unsafe path'):
            safe_extract_zip_members(zf, str(dest))
    assert not (tmp_path / 'evil.txt').exists()


def test_no_unsafe_primitives_left_in_updater_or_plugins():
    assert 'verify=False' not in (ROOT / 'config').read_text(encoding='utf-8')
    assert 'extractall(' not in (ROOT / 'src' / 'qtui' / 'plugins.py').read_text(encoding='utf-8')
