#!/usr/bin/env bash
set -euo pipefail

# Usage: W64DEVKIT_BIN=/path/to/w64devkit/bin ./build_wfm_zh.sh <wfm-src-dir> <out-exe>
SRC_DIR="${1:?wfm source dir}"
OUT_EXE="${2:?output exe}"
W64DEVKIT_BIN="${W64DEVKIT_BIN:?set W64DEVKIT_BIN to w64devkit/bin}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

GCC="$W64DEVKIT_BIN/gcc"
RC="$W64DEVKIT_BIN/windres"
[ -x "$GCC.exe" ] && GCC="$GCC.exe"
[ -x "$RC.exe" ] && RC="$RC.exe"

if [ ! -d "$SRC_DIR/.git" ]; then
  git clone --depth 1 https://github.com/brunodev85/wfm.git "$SRC_DIR"
fi
cd "$SRC_DIR"
git apply --check "$SCRIPT_DIR/wfm-zh.patch" 2>/dev/null && git apply "$SCRIPT_DIR/wfm-zh.patch" || echo "patch already applied or failed to apply (check manually)"
rm -rf obj && mkdir -p obj
for f in src/*.c; do
  "$GCC" -O2 -std=c99 -DUNICODE -D_UNICODE -DCOBJMACROS -DWINVER=0x0600 -Wall \
    -Iinclude -Iinclude/libcdio -c "$f" -o "obj/$(basename "${f%.c}").o"
done
"$RC" -Iinclude -Ires -i res/resource.rc -o obj/resource.o
"$GCC" -o "$OUT_EXE" obj/*.o -s -lcomctl32 -lgdi32 -lole32 -luuid ./libcdio.dll -Wl,--subsystem,windows
echo "built: $OUT_EXE"
