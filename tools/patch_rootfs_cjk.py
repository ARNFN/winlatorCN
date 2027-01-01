#!/usr/bin/env python3
"""Inject CJK locale/X11/font assets into Winlator rootfs_patches.tzst."""
from __future__ import annotations

import io
import posixpath
import sys
import tarfile
import time
from pathlib import Path

import zstandard

INPUT = Path(sys.argv[1])
CJK = Path(sys.argv[2])
OUTPUT = Path(sys.argv[3])

FONT = "wqy-microhei.ttc"
REQUIRED = [
    "./usr/lib/locale/zh_CN.utf8/LC_CTYPE",
    "./usr/lib/locale/zh_CN.utf8/LC_COLLATE",
    "./usr/share/X11/locale/zh_CN.UTF-8/XLC_LOCALE",
    "./usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "./etc/fonts/conf.d/69-wqy.conf",
    "./home/xuser/.wine/drive_c/windows/Fonts/wqy-microhei.ttc",
]


def norm(name: str) -> str:
    name = name.replace("\\", "/")
    if not name.startswith("./"):
        name = "./" + name
    return name.rstrip("/") or "."


def collect_entries() -> list[tuple[Path, str]]:
    entries: list[tuple[Path, str]] = []
    for sub, prefix in (("zh_CN.utf8", "./usr/lib/locale/zh_CN.utf8/"),
                        ("x11", "./usr/share/X11/locale/")):
        d = CJK / sub
        if not d.is_dir():
            raise SystemExit(f"missing {d}")
        for p in sorted(d.rglob("*")):
            if p.is_file():
                entries.append((p, prefix + p.relative_to(d).as_posix()))
    entries += [
        (CJK / FONT, "./usr/share/fonts/truetype/wqy/" + FONT),
        (CJK / "69-wqy.conf", "./etc/fonts/conf.d/69-wqy.conf"),
        (CJK / FONT, "./home/xuser/.wine/drive_c/windows/Fonts/" + FONT),
    ]
    for local, _ in entries:
        if not local.is_file():
            raise SystemExit(f"missing {local}")
    return entries


def ancestors(name: str) -> list[str]:
    out = []
    d = posixpath.dirname(name).rstrip("/")
    while d not in ("", ".", "/", "./"):
        out.append(d if d.startswith("./") else "./" + d)
        d = posixpath.dirname(d).rstrip("/")
    return out


def main() -> int:
    entries = collect_entries()

    with open(INPUT, "rb") as f:
        data = zstandard.ZstdDecompressor().decompress(f.read(), max_output_size=1 << 30)

    src = tarfile.open(fileobj=io.BytesIO(data), mode="r:")
    original = src.getmembers()
    original_names = {norm(m.name) for m in original}
    new_names = {norm(a) for _, a in entries}
    dup = sorted(new_names & original_names)
    if dup:
        raise SystemExit("already present in input: " + ", ".join(dup))

    need_dirs: set[str] = set()
    for _, arc in entries:
        for a in ancestors(arc):
            if a not in original_names:
                need_dirs.add(a)

    out_tmp = OUTPUT.with_suffix(".tar.tmp")
    now = int(time.time())
    with tarfile.open(out_tmp, "w", format=tarfile.GNU_FORMAT) as dst:
        for m in original:
            if m.isfile():
                dst.addfile(m, src.extractfile(m))
            else:
                dst.addfile(m)

        # parents first, and do not add a directory that was already present as a file path
        for d in sorted(need_dirs, key=lambda x: (x.count("/"), x)):
            ti = tarfile.TarInfo(d)
            ti.type = tarfile.DIRTYPE
            ti.mode = 0o755
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = "root"
            ti.mtime = now
            dst.addfile(ti)

        for local, arc in entries:
            ti = dst.gettarinfo(str(local), arcname=arc)
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = "root"
            ti.mode = 0o644
            ti.mtime = now
            with open(local, "rb") as fp:
                dst.addfile(ti, fp)

    # verify extraction order: every file's ancestors appear earlier as directory entries
    seen: set[str] = set()
    with tarfile.open(out_tmp, "r:") as chk:
        for m in chk:
            n = norm(m.name)
            if m.isdir():
                seen.add(n)
            elif m.isfile():
                # ancestors may exist in the target rootfs already; only check ones we added
                for a in ancestors(n):
                    if a in need_dirs and a not in seen:
                        raise SystemExit(f"parent dir not before file: {a} for {n}")
        names = [norm(m.name) for m in chk.getmembers()]
    missing = [r for r in REQUIRED if r not in names]
    if missing:
        raise SystemExit("missing required: " + ", ".join(missing))

    cctx = zstandard.ZstdCompressor(level=19)
    with open(out_tmp, "rb") as fin, open(OUTPUT, "wb") as fout:
        cctx.copy_stream(fin, fout)
    out_tmp.unlink()
    print(f"wrote {OUTPUT} size={OUTPUT.stat().st_size} entries={len(names)} added_files={len(entries)} added_dirs={len(need_dirs)}")
    print("dirs added:", sorted(need_dirs, key=lambda x: (x.count('/'), x)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
