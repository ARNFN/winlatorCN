#!/usr/bin/env python3
"""Patch Wine's explorer.exe zh_CN string "起点" (Start button) -> "开始".

Usage:
  python patch_wine_explorer_zh.py <rootfs.tzst> <rootfs_patches.tzst> [<output_patches.tzst>]

Extracts /opt/wine/lib/wine/{i386,x86_64}-windows/explorer.exe from rootfs.tzst,
replaces the UTF-16LE string 起点 with 开始 (same length, in-place), and injects
the patched binaries into rootfs_patches.tzst so applyGeneralPatches() overrides
the rootfs copies on container launch.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

import zstandard

OLD = "起点".encode("utf-16le")
NEW = "开始".encode("utf-16le")
MEMBERS = [
    ("./opt/wine/lib/wine/i386-windows/explorer.exe", "explorer-i386.exe"),
    ("./opt/wine/lib/wine/x86_64-windows/explorer.exe", "explorer-x86_64.exe"),
]


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4):
        print(__doc__, file=sys.stderr)
        return 2
    rootfs = Path(argv[1])
    patches = Path(argv[2])
    out = Path(argv[3]) if len(argv) == 4 else patches.with_suffix(".out.tzst")

    d = zstandard.ZstdDecompressor()
    with tempfile.TemporaryDirectory(prefix="wl-explorer-") as td:
        tmp = Path(td)
        wanted = {m for m, _ in MEMBERS}
        with open(rootfs, "rb") as f:
            t = tarfile.open(fileobj=d.stream_reader(f), mode="r|")
            for m in t:
                name = m.name if m.name.startswith("./") else "./" + m.name
                for arc, local in MEMBERS:
                    if name == arc:
                        data = t.extractfile(m).read()
                        if data.count(OLD) != 1:
                            raise SystemExit(f"{arc}: expected 1 occurrence of 起点, got {data.count(OLD)}")
                        (tmp / local).write_bytes(data.replace(OLD, NEW))
        missing = [arc for arc, local in MEMBERS if not (tmp / local).is_file()]
        if missing:
            raise SystemExit("not found in rootfs: " + ", ".join(missing))

        script = Path(__file__).with_name("inject_files_tzst.py")
        args = [sys.executable, str(script), str(patches), str(out)]
        for arc, local in MEMBERS:
            args += [str(tmp / local), arc]
        subprocess.run(args, check=True)
    if out != patches:
        print("output:", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
