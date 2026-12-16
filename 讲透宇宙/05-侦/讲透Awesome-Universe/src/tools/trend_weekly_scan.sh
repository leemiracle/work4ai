#!/bin/bash
# trend_weekly_scan.sh — GitHub trending 月榜周扫（DEEP-ANALYSIS 建议4 落地）
# 零 token：curl 抓榜 → 与上周快照 diff → 新仓清单落盘（token 消费留给按需评估）
# 手动: bash trend_weekly_scan.sh；cron: 每周一 08:37（错开 finance 周报 08:12）
U=/usr-data/data2/aiplus/awesome-universe
S=$U/trend-snap
mkdir -p $S
W=$(date +%G-W%V)
T=$S/trend-$W.tsv
[ -s "$T" ] && { echo "本周快照已有 $T"; exit 0; }
curl -sL --max-time 90 -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64)" \
  "https://github.com/trending?since=monthly" | \
  grep -oE 'href="/[^/]+/[^/"]+/stargazers"' | sed 's|href="/||;s|/stargazers"||' | sort -u > $T
N=$(wc -l < "$T")
L=$(ls -t $S/trend-*.tsv 2>/dev/null | sed -n 2p)
if [ -n "$L" ]; then
  comm -13 "$L" "$T" > $S/new-$W.tsv
  echo "本周 $N 仓 · 较上期新增 $(wc -l < $S/new-$W.tsv) → $S/new-$W.tsv"
else
  echo "首跑基线 $N 仓 → $T"
fi
# 与 A 层本地仓对照，新晋 A 层候选直接标出（供 inventory 轮消费）
D=/usr-data/data2/repos/agent-repos/deepwiki-batch
if [ -s "$S/new-$W.tsv" ] && [ -f "$D/stars.tsv" ]; then
  join -t$'\t' -1 1 -2 1 <(sort $S/new-$W.tsv) <(awk -F'\t' '$2>10000' $D/stars.tsv | sort) 2>/dev/null | head -20 > $S/new-A-$W.tsv
  [ -s "$S/new-A-$W.tsv" ] && echo "新晋 A 层候选 $(wc -l < $S/new-A-$W.tsv) 个 → $S/new-A-$W.tsv"
fi
