#!/usr/bin/env bash
# dw_worker.sh — 语音线 T1：单仓 DeepWiki 抓取 + 四态分类 + 状态原子写
# 用法: bash dw_worker.sh <slug> <key>
# 环境变量（由 driver export；单独手跑时用下方默认值）:
#   DW_OUTBASE    输出根目录
#   DW_STATUS_DIR 状态目录
#   DW_LOG_DIR    日志目录
# 分类优先级（钉版，勿改顺序）:
#   exit 0 → DONE；日志含 "not found"（不区分大小写）→ NOT_INDEXED（先于 exit 1 判）；
#   exit 1 且日志无 Traceback → EXIT1_INCOMPLETE；其余 → ERROR。
set -u

ROOT=/usr-data/data2/aiplus/voice-agent-synthesis
FETCH=$HOME/ai/pipeline-bin/deepwiki/dw_fetch_mcp.py

slug="${1:?用法: bash dw_worker.sh <slug> <key>}"
key="${2:?缺少 key}"

OUTBASE="${DW_OUTBASE:-$HOME/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Landscape}"
STATUS_DIR="${DW_STATUS_DIR:-$ROOT/_work/dw-batch/status}"
LOG_DIR="${DW_LOG_DIR:-$ROOT/_work/dw-batch/logs}"

mkdir -p "$STATUS_DIR" "$LOG_DIR"
sf="$STATUS_DIR/$key.status"
lf="$LOG_DIR/$key.log"

# 断点续跑：终态跳过；ERROR 删状态重抓
if [ -f "$sf" ]; then
  prev="$(cat "$sf" 2>/dev/null)"
  case "$prev" in
    DONE|NOT_INDEXED|EXIT1_INCOMPLETE)
      echo "[$key] skip（终态 $prev）"
      exit 0 ;;
    ERROR)
      rm -f "$sf" ;;
  esac
fi

outd="$OUTBASE/$key/deepwiki"
tmp="$LOG_DIR/.run-$key.$$"

# 本次运行输出先落 tmp（供分类只看本轮日志），再追加进完整日志
timeout 900 python3 "$FETCH" --repo "$slug" --out "$outd" >"$tmp" 2>&1
rc=$?
cat "$tmp" >>"$lf"

if [ "$rc" -eq 0 ]; then
  st=DONE
elif grep -qi 'not found' "$tmp"; then
  st=NOT_INDEXED
elif [ "$rc" -eq 1 ] && ! grep -q 'Traceback' "$tmp"; then
  st=EXIT1_INCOMPLETE
else
  st=ERROR
fi
rm -f "$tmp"

# NOT_INDEXED：清掉 dw_fetch_mcp.py 预建的空目录（rmdir 只删空目录）
if [ "$st" = NOT_INDEXED ]; then
  rmdir "$outd" 2>/dev/null
  rmdir "$OUTBASE/$key" 2>/dev/null
fi

# ERROR：日志尾 3 行另存，便于排查
if [ "$st" = ERROR ]; then
  tail -n 3 "$lf" >"$STATUS_DIR/err-$key.log"
fi

# 状态原子写：先写 .tmp 再 mv
printf '%s\n' "$st" >"$sf.tmp.$$"
mv -f "$sf.tmp.$$" "$sf"
echo "[$key] $st rc=$rc"
exit 0
