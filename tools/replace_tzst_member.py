#!/usr/bin/env python3
"""Replace one file member inside a rootfs_patches.tzst (zstd tar)."""
import io, sys, tarfile
from pathlib import Path
import zstandard

target_tzst = Path(sys.argv[1])
member_name = sys.argv[2]
replacement = Path(sys.argv[3])
out_tzst = Path(sys.argv[4])

raw = zstandard.ZstdDecompressor().decompress(target_tzst.read_bytes(), max_output_size=1 << 30)
src = tarfile.open(fileobj=io.BytesIO(raw), mode="r:")
tmp_tar = out_tzst.with_suffix(".tar.tmp")
replaced = 0
with tarfile.open(tmp_tar, "w", format=tarfile.GNU_FORMAT) as dst:
    for m in src:
        if m.name == member_name:
            data = replacement.read_bytes()
            m.size = len(data)
            dst.addfile(m, io.BytesIO(data))
            replaced += 1
        else:
            dst.addfile(m, src.extractfile(m) if m.isfile() else None)
if replaced != 1:
    raise SystemExit(f"expected to replace 1 member, got {replaced}")
with open(tmp_tar, "rb") as fin, open(out_tzst, "wb") as fout:
    zstandard.ZstdCompressor(level=19).copy_stream(fin, fout)
tmp_tar.unlink()
print("wrote", out_tzst, out_tzst.stat().st_size)
