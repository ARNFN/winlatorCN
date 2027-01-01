#!/usr/bin/env python3
"""Append (or override) files into a Winlator rootfs_patches.tzst.

Usage:
  python inject_files_tzst.py <input.tzst> <output.tzst> <local> <archive-path> [<local> <archive-path> ...]

Missing parent directories are added as explicit directory entries before files,
because Winlator's TarCompressorUtils.extract() does not create parent dirs.
"""
from __future__ import annotations

import io
import posixpath
import sys
import tarfile
import time
from pathlib import Path

import zstandard


def norm(name: str) -> str:
    name = name.replace("\\", "/")
    if not name.startswith("./"):
        name = "./" + name
    return name.rstrip("/") or "."


def ancestors(name: str) -> list[str]:
    out = []
    d = posixpath.dirname(name).rstrip("/")
    while d not in ("", ".", "/", "./"):
        out.append(d if d.startswith("./") else "./" + d)
        d = posixpath.dirname(d).rstrip("/")
    return out


def main(argv: list[str]) -> int:
    if len(argv) < 5 or (len(argv) - 3) % 2 != 0:
        print(__doc__, file=sys.stderr)
        return 2
    src_tzst, out_tzst = Path(argv[1]), Path(argv[2])
    pairs = [(Path(argv[i]), norm(argv[i + 1])) for i in range(3, len(argv), 2)]

    raw = zstandard.ZstdDecompressor().decompress(src_tzst.read_bytes(), max_output_size=1 << 30)
    src = tarfile.open(fileobj=io.BytesIO(raw), mode="r:")
    original = src.getmembers()
    original_names = {norm(m.name) for m in original}

    for local, arc in pairs:
        if not local.is_file():
            raise SystemExit(f"missing local file: {local}")

    need_dirs: set[str] = set()
    for _, arc in pairs:
        parent = posixpath.dirname(arc).rstrip("/")
        if parent in ("", ".", "./"):
            continue
        if parent not in original_names:
            need_dirs.add(parent)
        for a in ancestors(arc):
            if a not in original_names:
                need_dirs.add(a)

    # drop existing copies (override) or duplicate check
    overrides = {arc for _, arc in pairs}
    tmp_tar = out_tzst.with_suffix(".tar.tmp")
    now = int(time.time())
    with tarfile.open(tmp_tar, "w", format=tarfile.GNU_FORMAT) as dst:
        for m in original:
            if norm(m.name) in overrides:
                continue
            dst.addfile(m, src.extractfile(m) if m.isfile() else None)
        for d in sorted(need_dirs, key=lambda x: (x.count("/"), x)):
            ti = tarfile.TarInfo(d)
            ti.type = tarfile.DIRTYPE
            ti.mode = 0o755
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = "root"
            ti.mtime = now
            dst.addfile(ti)
        for local, arc in pairs:
            ti = dst.gettarinfo(str(local), arcname=arc)
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = "root"
            ti.mode = 0o644
            ti.mtime = now
            with open(local, "rb") as fp:
                dst.addfile(ti, fp)

    with open(tmp_tar, "rb") as fin, open(out_tzst, "wb") as fout:
        zstandard.ZstdCompressor(level=19).copy_stream(fin, fout)
    tmp_tar.unlink()
    print(f"wrote {out_tzst} size={out_tzst.stat().st_size} added_dirs={len(need_dirs)} files={len(pairs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
