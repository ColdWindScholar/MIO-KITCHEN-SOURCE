# Copyright (C) 2022-2026 The MIO-KITCHEN-SOURCE Project
#
# Licensed under the GNU AFFERO GENERAL PUBLIC LICENSE, Version 3.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.gnu.org/licenses/agpl-3.0.en.html#license-text
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Helpers for building Android compatible EROFS images with ``mkfs.erofs``.

The module centralises the command line construction so the standalone
``MKFS_EROFS`` tool and the regular partition repack path always use the same
(and valid) compressor/level syntax.  In particular, ``lz4`` must not receive a
compression level, ``lzma`` uses ``100-109`` for its extreme levels and the
other compressors have their own valid ranges.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess

def _tool_bin() -> str:
    # Imported lazily so this helper can be smoke-tested in minimal CI
    # environments without pulling the full GUI/runtime dependency set.
    from src.core.utils import tool_bin

    return tool_bin

EROF_COMPRESSORS = ("lz4", "lz4hc", "lzma", "deflate", "zstd")

# Slider ranges exposed by the GUI.  LZMA gets an extra 10 positions that are
# translated to the 100-109 "extreme" range supported by erofs-utils.
EROF_SLIDER_RANGES = {
    "lz4": (0, 0),
    "lz4hc": (0, 12),
    "lzma": (0, 19),
    "deflate": (0, 9),
    "zstd": (0, 22),
}

EROF_DEFAULT_LEVELS = {
    "lz4": 0,
    "lz4hc": 9,
    "lzma": 6,
    "deflate": 1,
    "zstd": 3,
}

DEFAULT_BLOCK_SIZE = 4096
DEFAULT_CLUSTER_SIZE = 65536
SUPPORTED_BLOCK_SIZES = (4096, 8192, 16384)


def resolve_erofs_level(algorithm: str, slider_value: int) -> int | None:
    """Convert a GUI slider position to the level understood by ``mkfs.erofs``.

    ``lz4`` has no level at all.  Values 10-19 on the LZMA slider select the
    extreme range 100-109.
    """
    algorithm = algorithm.lower()
    if algorithm == "lz4":
        return None

    low, high = EROF_SLIDER_RANGES.get(algorithm, (0, 22))
    value = max(low, min(int(slider_value), high))
    if algorithm == "lzma" and value >= 10:
        return 100 + (value - 10)
    return value


def erofs_level_text(algorithm: str, slider_value: int) -> str:
    """Human readable level, including the LZMA extreme marker."""
    level = resolve_erofs_level(algorithm, slider_value)
    if level is None:
        return "default"
    if algorithm.lower() == "lzma" and level >= 100:
        return f"{level} (extreme)"
    return str(level)


def erofs_compress_argument(algorithm: str, slider_value: int) -> str:
    algorithm = algorithm.lower().strip()
    if algorithm not in EROF_COMPRESSORS:
        raise ValueError(f"Unsupported EROFS compressor: {algorithm}")
    level = resolve_erofs_level(algorithm, slider_value)
    return f"{algorithm},{level}" if level is not None else algorithm


def _mkfs_erofs_binary() -> str | None:
    bundled = os.path.join(_tool_bin(), "mkfs.erofs")
    if os.path.exists(bundled):
        return bundled
    return shutil.which("mkfs.erofs")


def available_erofs_compressors() -> tuple[str, ...]:
    """Return the compressors reported by the local ``mkfs.erofs`` binary."""
    binary = _mkfs_erofs_binary()
    if not binary:
        return EROF_COMPRESSORS

    try:
        result = subprocess.run(
            [binary, "--help"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=10,
            check=False,
        )
        text = result.stdout.decode("utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError):
        return EROF_COMPRESSORS

    match = re.search(r"available compressors:\s*([^\n]+)", text, re.IGNORECASE)
    if not match:
        return EROF_COMPRESSORS

    supported = tuple(
        compressor.strip()
        for compressor in match.group(1).split(",")
        if compressor.strip() in EROF_COMPRESSORS
    )
    return supported or EROF_COMPRESSORS


def unique_uuid() -> str:
    import uuid
    return str(uuid.uuid4())


def _normalise_mount_point(name: str | None) -> str:
    mount_point = (name or "erofs").strip().replace("\\", "/")
    if not mount_point.startswith("/"):
        mount_point = "/" + mount_point
    mount_point = mount_point.rstrip("/") or "/"
    return mount_point


def _normalise_label(label: str | None, fallback: str) -> str | None:
    text = (label or fallback or "").strip()
    if not text:
        return None
    # EROFS volume labels are limited to 15 bytes (not characters).
    return text.encode("utf-8")[:15].decode("utf-8", errors="ignore")


def build_mkfs_erofs_command(
        input_dir: str,
        output_path: str,
        *,
        algorithm: str = "lz4hc",
        level: int = 9,
        mount_point: str | None = None,
        label: str | None = None,
        old_kernel: bool = False,
        all_root: bool = True,
        compact_inodes: bool = False,
        fs_config: str | None = None,
        file_contexts: str | None = None,
        product_out: str | None = None,
        timestamp: int | str | None = None,
        block_size: int = DEFAULT_BLOCK_SIZE,
        cluster_size: int = DEFAULT_CLUSTER_SIZE,
        fs_uuid: str | None = None,
) -> list[str]:
    """Build a valid ``mkfs.erofs`` command for an Android image.

    The caller is responsible for validating paths.  Keeping this function free
    of GUI code also makes the packing rules easy to reuse and test.
    """
    algorithm = (algorithm or "lz4hc").lower().strip()
    compress = erofs_compress_argument(algorithm, level)

    block_size = int(block_size or DEFAULT_BLOCK_SIZE)
    if block_size not in SUPPORTED_BLOCK_SIZES:
        raise ValueError(f"Unsupported EROFS block size: {block_size}")

    command = [
        "mkfs.erofs",
        f"-z{compress}",
        f"-b{block_size}",
        f"-C{int(cluster_size or DEFAULT_CLUSTER_SIZE)}",
    ]

    if timestamp is not None:
        command.extend(["-T", str(timestamp), "--all-time"])
    if all_root:
        command.append("--all-root")
    if old_kernel:
        command.extend(["-E", "legacy-compress"])
    if compact_inodes:
        command.extend(["-E", "force-inode-compact"])

    mount_point = _normalise_mount_point(mount_point)
    command.append(f"--mount-point={mount_point}")

    volume_label = _normalise_label(label, os.path.basename(os.path.normpath(input_dir)))
    if volume_label:
        command.extend(["-L", volume_label])

    if fs_uuid:
        command.extend(["-U", str(fs_uuid)])
    if fs_config:
        command.append(f"--fs-config-file={os.path.abspath(fs_config)}")
    if file_contexts:
        command.append(f"--file-contexts={os.path.abspath(file_contexts)}")
    if product_out:
        command.append(f"--product-out={os.path.abspath(product_out)}")

    command.extend([os.path.abspath(output_path), os.path.abspath(input_dir)])
    return command


def erofs_output_inside_source(input_dir: str, output_path: str) -> bool:
    """Return ``True`` when the output image would be packed into itself."""
    try:
        source = os.path.realpath(input_dir)
        target = os.path.realpath(output_path)
        return os.path.commonpath([source, target]) == source
    except (OSError, ValueError):
        return False
