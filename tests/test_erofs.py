"""EROFS command construction tests (migrated from the CI inline smoke test)."""
import os

from src.core.erofs import (
    build_mkfs_erofs_command,
    erofs_compress_argument,
    erofs_output_inside_source,
    resolve_erofs_level,
)


def test_resolve_erofs_level():
    assert resolve_erofs_level('lz4', 9) is None
    assert resolve_erofs_level('lz4hc', 12) == 12
    assert resolve_erofs_level('lzma', 15) == 105
    assert resolve_erofs_level('lzma', 19) == 109
    assert resolve_erofs_level('deflate', 9) == 9
    assert resolve_erofs_level('zstd', 22) == 22


def test_erofs_compress_argument():
    assert erofs_compress_argument('lz4', 0) == 'lz4'
    assert erofs_compress_argument('lz4hc', 9) == 'lz4hc,9'
    assert erofs_compress_argument('lzma', 19) == 'lzma,109'
    assert erofs_compress_argument('zstd', 22) == 'zstd,22'


def test_build_mkfs_erofs_command(tmp_path):
    src = tmp_path / 'system'
    out = tmp_path / 'system.img'
    os.makedirs(src)
    cmd = build_mkfs_erofs_command(
        str(src),
        str(out),
        algorithm='lz4hc',
        level=9,
        mount_point='/system',
        label='system',
        old_kernel=True,
        fs_config=None,
        file_contexts=None,
        timestamp=1234567890,
    )
    assert cmd[0] == 'mkfs.erofs'
    assert '-zlz4hc,9' in cmd
    assert '-b4096' in cmd
    assert '-T' in cmd and '1234567890' in cmd
    assert '--all-time' in cmd
    assert '--all-root' in cmd
    assert '--mount-point=/system' in cmd
    assert '-L' in cmd and 'system' in cmd
    assert '-E' in cmd and 'legacy-compress' in cmd
    assert cmd[-2:] == [os.path.abspath(out), os.path.abspath(src)]
    assert not erofs_output_inside_source(str(src), str(out))
