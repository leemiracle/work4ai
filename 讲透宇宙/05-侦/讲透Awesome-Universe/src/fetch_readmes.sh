#!/bin/bash
# 经 gh-proxy 抓 top 索引仓 README（分支/文件名多探测，命中即停）
unset http_proxy https_proxy all_proxy
AU=/usr-data/data2/aiplus/awesome-universe
mkdir -p $AU/readmes
tail -n +2 $AU/topics-universe.tsv | tail -n +31 | while IFS=$'\t' read -r slug tset stars lang arch push desc; do
  out="$AU/readmes/${slug//\//__}.md"
  [ -s "$out" ] && continue
  for br in main master; do
    for fn in readme.md README.md Readme.md README.markdown; do
      url="https://gh-proxy.com/https://raw.githubusercontent.com/$slug/$br/$fn"
      curl -s --max-time 20 -H "User-Agent: Mozilla/5.0" -o "$out" "$url"
      if [ -s "$out" ] && ! grep -qE "^(404|400): " "$out" && [ "$(head -c 100 "$out")" != "Not Found" ]; then
        echo "OK $slug ($br/$fn, $(wc -c < "$out")B)"; break 2
      fi
      rm -f "$out"
    done
  done
  [ -s "$out" ] || echo "MISS $slug"
  sleep 0.5
done
