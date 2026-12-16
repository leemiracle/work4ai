#!/bin/bash
# 11 个 NOT_INDEXED 仓 repo-docs 兜底：depth1 克隆 → repodocs_one.sh 收割 → 判 _filelist 非空
B=/usr-data/data2/aiplus/awesome-universe/ai-10k/deepwiki-batch
OUT=~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K
TMP=/tmp/au10k-repodocs
ONE=/usr-data/data2/repos/agent-repos/deepwiki-batch/repodocs_one.sh
mkdir -p "$TMP"
grep -lE "^(EMPTY_DOCS|CLONE_FAIL)" "$B"/status/*.status | sed 's|.*/||;s|\.status||' | while read d; do
  slug="${d//__//}"
  st="$B/status/$d.status"
  # 断点：已有非空产物即跳过
  if [ -s "$OUT/$d/repo-docs/_filelist.txt" ]; then echo "REPO_DOCS" > "$st"; echo "[skip] $slug"; continue; fi
  rm -rf "$TMP/$d"
  # 通道1 direct，通道2 gh-proxy
  git clone -q --depth 1 "https://github.com/$slug.git" "$TMP/$d" 2>/dev/null || \
  git clone -q --depth 1 "https://gh-proxy.com/https://github.com/$slug.git" "$TMP/$d" 2>/dev/null || \
  { echo "CLONE_FAIL" > "$st"; echo "[clone-fail] $slug"; continue; }
  mkdir -p "$OUT/$d"
  r=$(bash "$ONE" "$TMP/$d" "$OUT/$d")
  if [ -s "$OUT/$d/repo-docs/_filelist.txt" ]; then
    echo "REPO_DOCS" > "$st"; echo "[ok] $slug → $r"
  else
    echo "EMPTY_DOCS" > "$st"; echo "[empty] $slug"
  fi
done
