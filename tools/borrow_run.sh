#!/bin/bash
# 先行册整册借库首跑（1f，本机沙箱；账号B G4 组 2026-12-07）：不存包、不回库、不推库、不标 main。
# 用法: tools/borrow_run.sh <册> [<册>...]   在书仓根目录跑；先做好：
#   1) 装按册钉的 cv（0.10.31）与 manager，`guji model fetch`；apt 装 djvulibre-bin
#   2) 读令牌 `guji db pull -w .`；借库副本用 guji_manager.datastore.workcopy.readonly_copy(src,'glyphlib-wyg-v1','main',(GS,)) 拉，
#      再 `guji glyph-db rebuild -w .`，把 output/glyph.db 拷到沙箱 $SB/glyph.db
set -e
SB=${SB:-/home/user/work/sandbox/$(basename $PWD | cut -d- -f1)}; mkdir -p $SB/feedback
export GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_READ GUJI_AUTO_BACKFILL=0 GUJI_AUTO_ONLINE_LISTS=0
export GUJI_PRODUCTS_DIR=$SB/products GUJI_GLYPH_DB=$SB/glyph.db GUJI_FEEDBACK_DIR=$SB/feedback
export GUJI_ALLOW_NO_EVENTS=1   # 新书中心库还没有人裁事件；只在沙箱试跑用，正式跑要用户点头
for V in "$@"; do
  guji start source pull $V -w .
  guji pipeline guji_default $V -w . --pages all --no-pack > $SB/run1_$V.log 2>&1
  guji pipeline guji_default $V -w . --pages all --from glyph_near --to glyph_near --no-pack > $SB/near_$V.log 2>&1
  guji pipeline guji_default $V -w . --pages all --no-pack > $SB/run2_$V.log 2>&1
  guji seg check $V -w . > $SB/seg_$V.log 2>&1 || true
  python3 tools/borrow_run_stats.py $SB/products/$V $GUJI_DATA_HOME/main/$(basename $PWD | cut -d- -f1)/corpus/page_pins.jsonl $V
done
