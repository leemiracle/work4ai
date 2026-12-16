#!/bin/bash
# W8: mem-bench 7仓 DeepWiki MCP 抓取 worker（单仓原子状态文件）
R="$1"  # org/name
NAME="${R//\//__}"
BASE=~/ai/work4ai/讲透mem-bench
mkdir -p "$BASE/_batch/logs" "$BASE/_batch/status"
S="$BASE/_batch/status/$NAME.status"
[ -f "$S" ] && grep -q DONE "$S" && exit 0
OUT="$BASE/$NAME/deepwiki"
mkdir -p "$OUT"
timeout 600 python3 ~/ai/pipeline-bin/deepwiki/dw_fetch_mcp.py --repo "$R" --out "$OUT" > "$BASE/_batch/logs/$NAME.log" 2>&1
RC=$?
if [ $RC -eq 0 ]; then echo "DONE exit0 $(date +%H:%M)" > "$S"
elif grep -qi "not found\|not indexed" "$BASE/_batch/logs/$NAME.log"; then echo "NOT_INDEXED $(date +%H:%M)" > "$S"
elif [ $RC -eq 1 ]; then echo "EXIT1_INCOMPLETE $(date +%H:%M)" > "$S"
else echo "ERROR rc=$RC $(date +%H:%M)" > "$S"; fi
