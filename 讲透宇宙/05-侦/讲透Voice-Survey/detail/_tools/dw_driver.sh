#!/usr/bin/env bash
# dw_driver.sh — 语音线 T1：66 仓 DeepWiki 批抓（xargs 10 并发）
#   + 收尾三件事：① dw_reconcile_dir.py 终判 ② NOT_INDEXED 仓 repo-docs 兜底 ③ SUMMARY.md
# 用法: nohup bash dw_driver.sh >> <根>/_work/dw-batch/driver.log 2>&1 &
# 判活: cat <根>/_work/dw-batch/driver.pid && ps -p $(cat <根>/_work/dw-batch/driver.pid)
set -u

ROOT=/usr-data/data2/aiplus/voice-agent-synthesis
WORK="$ROOT/_work/dw-batch"
WORKLIST="$ROOT/_work/dw-worklist.tsv"
WORKER="$ROOT/_tools/dw_worker.sh"
OUTBASE="$HOME/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Landscape"
RECON=$HOME/ai/pipeline-bin/deepwiki/dw_reconcile_dir.py
DLOG="$WORK/driver.log"

mkdir -p "$WORK/status" "$WORK/logs" "$OUTBASE"

log() { echo "[$(date '+%F %T')] $*" >>"$DLOG"; }

# 单实例护栏
exec 9>"$WORK/driver.lock"
if ! flock -n 9; then
  echo "[$(date '+%F %T')] 另一 driver 在跑（$WORK/driver.lock 被占），退出" >>"$DLOG"
  exit 3
fi

echo $$ >"$WORK/driver.pid"

# 直连 mcp.deepwiki.com：unset 全部代理环境变量（小写 + 大写）
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY

export DW_OUTBASE="$OUTBASE"
export DW_STATUS_DIR="$WORK/status"
export DW_LOG_DIR="$WORK/logs"

log "driver start pid=$$ worklist=$WORKLIST 并发=10"

# ============ 批抓（含 ERROR 有界重试：终态仓 worker 自动跳过） ============
pass=1
while :; do
  awk -F'\t' 'NR>1 && NF>=2 {print $1 "\t" $2}' "$WORKLIST" \
    | xargs -P 10 -n 2 bash "$WORKER" >>"$DLOG" 2>&1
  nerr=0
  for sf in "$WORK"/status/*.status; do
    [ -f "$sf" ] || continue
    grep -qx 'ERROR' "$sf" && nerr=$((nerr+1))
  done
  log "第 $pass 轮 xargs 结束，ERROR=$nerr / 66"
  [ "$nerr" -eq 0 ] && break
  pass=$((pass+1))
  if [ "$pass" -gt 3 ]; then
    log "ERROR 仍剩 $nerr，停止重试（断点续跑：重跑本 driver 即可）"
    break
  fi
  log "重试第 $pass 轮（只重抓 ERROR 仓）"
done

# ============ ① reconcile 全层级终判（--write 回写 _coverage-check.md） ============
shopt -s nullglob
dwdirs=("$OUTBASE"/*/deepwiki)
shopt -u nullglob
if [ "${#dwdirs[@]}" -gt 0 ]; then
  python3 "$RECON" "${dwdirs[@]}" --write >>"$DLOG" 2>&1
  rrc=$?
  log "reconcile 终判完成 exit=$rrc 目录数=${#dwdirs[@]}"
else
  log "reconcile 跳过：无 deepwiki 目录"
fi

# ============ ② NOT_INDEXED 仓 repo-docs 兜底 ============
# 规则：README*（任意扩展名，全仓 find，剪枝 .git/node_modules/vendor/dist/build）
#       + 仓根 *.md + docs/ 下 *.md；单文件 ≤2MB；每仓 ≤300 件；保留仓内相对路径。
#       一个文档都没有 → 不建目录，记「无文档」清单。
nodocs=""
repodocs_n=0
while IFS=$'\t' read -r wslug wkey wpath wrest; do
  [ -n "${wkey:-}" ] || continue
  st="$(cat "$WORK/status/$wkey.status" 2>/dev/null || true)"
  [ "$st" = "NOT_INDEXED" ] || continue
  src="$wpath"
  dest="$OUTBASE/$wkey/repo-docs"
  if [ ! -d "$src" ]; then
    nodocs+="$wkey（local_path 不存在：$src）"$'\n'
    log "repo-docs 源缺失：$wkey ($src)"
    continue
  fi
  listf="$WORK/.repodocs-list.$wkey"
  {
    find "$src" \( -name .git -o -name node_modules -o -name vendor \
                    -o -name dist -o -name build \) -prune -o \
         -type f -iname 'README*' -size -2M -print 2>/dev/null
    find "$src" -maxdepth 1 -type f -name '*.md' -size -2M -print 2>/dev/null
    if [ -d "$src/docs" ]; then
      find "$src/docs" \( -name .git -o -name node_modules -o -name vendor \
                           -o -name dist -o -name build \) -prune -o \
           -type f -name '*.md' -size -2M -print 2>/dev/null
    fi
  } | sort -u | head -300 >"$listf"
  if [ ! -s "$listf" ]; then
    rm -f "$listf"
    nodocs+="$wkey"$'\n'
    log "repo-docs 无文档：$wkey"
    continue
  fi
  mkdir -p "$dest"
  : >"$dest/_filelist.txt"
  while IFS= read -r f; do
    rel="${f#"$src"/}"
    mkdir -p "$dest/$(dirname "$rel")"
    cp -p -- "$f" "$dest/$rel"
    printf '%s\t%s\n' "$rel" "$(stat -c%s -- "$f")" >>"$dest/_filelist.txt"
  done <"$listf"
  rm -f "$listf"
  repodocs_n=$((repodocs_n+1))
  log "repo-docs 兜底：$wkey（$(wc -l <"$dest/_filelist.txt") 件）"
done < <(tail -n +2 "$WORKLIST")

# ============ ③ SUMMARY.md ============
done_l=""; ni_l=""; inc_l=""; err_l=""; oth_l=""
while IFS=$'\t' read -r wslug wkey wpath wrest; do
  [ -n "${wkey:-}" ] || continue
  st="$(cat "$WORK/status/$wkey.status" 2>/dev/null || echo MISSING_STATUS)"
  case "$st" in
    DONE)              done_l+="$wkey"$'\n' ;;
    NOT_INDEXED)       ni_l+="$wkey"$'\n' ;;
    EXIT1_INCOMPLETE)  inc_l+="$wkey"$'\n' ;;
    ERROR)             err_l+="$wkey"$'\n' ;;
    *)                 oth_l+="$wkey($st)"$'\n' ;;
  esac
done < <(tail -n +2 "$WORKLIST")

n_done=$(printf '%s' "$done_l" | grep -c .)
n_ni=$(printf '%s' "$ni_l" | grep -c .)
n_inc=$(printf '%s' "$inc_l" | grep -c .)
n_err=$(printf '%s' "$err_l" | grep -c .)
n_oth=$(printf '%s' "$oth_l" | grep -c .)

# DONE 仓内容页：deepwiki/ 下 .md，排除 INDEX.md / _coverage-check.md / wiki_full.md / _ 前缀件
pages_total=0
pages_table=""
while IFS= read -r k; do
  [ -n "$k" ] || continue
  d="$OUTBASE/$k/deepwiki"
  n=$(find "$d" -maxdepth 1 -type f -name '*.md' ! -name 'INDEX.md' \
        ! -name 'wiki_full.md' ! -name '_*' 2>/dev/null | wc -l)
  pages_total=$((pages_total+n))
  pages_table+="| $k | $n |"$'\n'
done <<<"$done_l"

# reconcile 后 TRUE_100 目录数（含 EXIT1_INCOMPLETE 被终判翻案的）
t100=0
shopt -s nullglob
for d in "$OUTBASE"/*/deepwiki; do
  [ -f "$d/_coverage-check.md" ] || continue
  grep -q '终判: TRUE_100' "$d/_coverage-check.md" && t100=$((t100+1))
done
shopt -u nullglob

SM="$WORK/SUMMARY.md"
{
  echo "# T1 · 66 仓 DeepWiki 批抓汇总"
  echo
  echo "- 时间：$(date '+%F %T')　driver pid：$(cat "$WORK/driver.pid" 2>/dev/null)"
  echo "- worklist：$WORKLIST　OUTBASE：$OUTBASE"
  echo
  echo "## 状态计数（共 $((n_done+n_ni+n_inc+n_err+n_oth)) 仓）"
  echo
  echo "| 状态 | 数量 |"
  echo "|---|---|"
  echo "| DONE | $n_done |"
  echo "| NOT_INDEXED | $n_ni |"
  echo "| EXIT1_INCOMPLETE | $n_inc |"
  echo "| ERROR | $n_err |"
  [ "$n_oth" -gt 0 ] && echo "| 其它（异常缺状态） | $n_oth |"
  echo
  echo "## DeepWiki 内容页（仅 DONE 仓；每仓计 deepwiki/ 下 .md，"
  echo "不含 INDEX.md / _coverage-check.md / wiki_full.md / _ 前缀件）"
  echo
  echo "合计 **$pages_total** 页；reconcile 终判 TRUE_100 目录数 **$t100**"
  echo
  echo "| key | 内容页数 |"
  echo "|---|---|"
  printf '%s' "$pages_table"
  echo
  echo "## repo-docs 兜底（NOT_INDEXED 仓）"
  echo
  echo "- 兜底仓数：$repodocs_n / $n_ni"
  echo
  echo "### NOT_INDEXED 清单"
  printf '%s' "$ni_l"
  echo
  echo "### 无文档仓（未建 repo-docs 目录）"
  if [ -n "$nodocs" ]; then
    printf '%s' "$nodocs"
  else
    echo "（无）"
  fi
  echo
  echo "## ERROR 清单"
  if [ "$n_err" -gt 0 ]; then
    printf '%s' "$err_l"
    echo "（日志尾见 status/err-<key>.log，重跑 driver 即断点重抓）"
  else
    echo "（无）"
  fi
  echo
  echo "## EXIT1_INCOMPLETE 清单（reconcile 终判见各自 _coverage-check.md）"
  if [ "$n_inc" -gt 0 ]; then
    printf '%s' "$inc_l"
  else
    echo "（无）"
  fi
} >"$SM"
log "SUMMARY.md 已写：$SM"

log "driver 全部完成"
