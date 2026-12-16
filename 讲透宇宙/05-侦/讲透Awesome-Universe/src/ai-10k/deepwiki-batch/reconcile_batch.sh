#!/bin/bash
# EXIT1_INCOMPLETE 批量终判（8 并行；TRUE_100 回写 status）
B=/usr-data/data2/aiplus/awesome-universe/ai-10k/deepwiki-batch
OUT=~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K
: > "$B/reconcile-result.tsv"
grep -l "^EXIT1_INCOMPLETE" "$B"/status/*.status | sed 's|.*/||;s|\.status||' | \
xargs -P 8 -I{} bash -c '
  s={}; r=$(python3 ~/ai/pipeline-bin/deepwiki/dw_reconcile_dir.py --write "'"$OUT"'/$s/deepwiki" 2>&1 | tail -1)
  echo -e "$s\t$r" >> "'"$B"'/reconcile-result.tsv"
'
echo "== reconcile done: $(wc -l < "$B/reconcile-result.tsv")"
awk -F'\t' '{print $2}' "$B/reconcile-result.tsv" | grep -oE '(TRUE_100|REAL_MISSING|NO_DIR[^ ]*|[A-Z_]+)$' | sort | uniq -c
