#!/bin/bash
# 单仓 DeepWiki 抓取 worker（钉版分类: DONE/NOT_INDEXED/EXIT1_INCOMPLETE/ERROR）
slug="$1"
B=/usr-data/data2/aiplus/awesome-universe/ai-10k/deepwiki-batch
OUT=~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K
dir="${OUT}/${slug//\//__}/deepwiki"
st="$B/status/${slug//\//__}.status"
[ -s "$st" ] && grep -q "^DONE" "$st" && [ -s "$dir/INDEX.md" ] && exit 0   # 断点续跑
log="$B/logs/${slug//\//__}.log"
out=$(python3 ~/ai/pipeline-bin/deepwiki/dw_fetch_mcp.py --repo "$slug" --out "$dir" 2>&1)
rc=$?
echo "$out" >> "$log"
if [ $rc -eq 0 ]; then
  echo "DONE" > "$st"
elif echo "$out" | grep -qi "not found\|not indexed"; then
  echo "NOT_INDEXED" > "$st"
elif [ $rc -eq 1 ] && ! echo "$out" | grep -q "Traceback"; then
  echo "EXIT1_INCOMPLETE" > "$st"
else
  echo "ERROR" > "$st"
fi
exit 0
