#!/bin/bash
# clone_driver.sh — model-ops 阶段 A · W2-D 克隆派发器（只派 worklist-clone.tsv 里的 MISSING 仓）
# 依赖: /usr-data/data2/aiplus/tools/clone_worker.sh <slug> <base> <depth>
#       depth 取 worklist 第 2 列（reconcile 一律写 depth1 = clone_worker 的 --depth 1 浅克隆令牌；
#       注意 clone_worker 只认字面 "depth1"，其它值会退化为 full 深克隆）。
# 铁律: 预检任一不过即退出（绝不碰已存在的仓——那是别的线的软链/真实仓）。
# 用法: bash tools/clone_driver.sh [worklist路径]   （默认 $M/worklist-clone.tsv）
set -u

M="/usr-data/data2/aiplus/model-ops"
WORKLIST="${1:-$M/worklist-clone.tsv}"
WORKER="/usr-data/data2/aiplus/tools/clone_worker.sh"
PIDFILE="$M/logs/clone-driver.pid"
TS="$(date '+%Y%m%d-%H%M%S')"
LOG="$M/logs/clone-driver-${TS}.log"
PAR=4            # 并发仓数
MIN_AVAIL_KB=$((50 * 1024 * 1024))   # 50G

die(){ echo "[clone_driver] $*" >&2; exit 1; }

# ---------- 预检 ----------
[ -f "$WORKER" ] || die "clone_worker 不存在: $WORKER"
[ -f "$WORKLIST" ] || die "worklist 不存在: $WORKLIST"
NROWS=$(awk -F'\t' 'NR>1 && NF>=2 && $1!=""' "$WORKLIST" | wc -l)
[ "$NROWS" -gt 0 ] || die "worklist 无数据行: $WORKLIST"

# 每个 slug 的目标位置必须不存在（软链/真实目录/残缺目录都不许碰）
CONFLICT=$(awk -F'\t' 'NR>1 && NF>=2 && $1!="" {print $1}' "$WORKLIST" | sort -u | while read -r slug; do
  org="${slug%%/*}"; name="${slug#*/}"
  dest="$M/repos/$org/$name"
  if [ -e "$dest" ] || [ -L "$dest" ]; then echo "$dest"; fi
done)
[ -z "$CONFLICT" ] || die "以下目标已存在，拒绝克隆（防误 pull 别线的仓）:$CONFLICT"

# data2 可用空间 > 50G
AVAIL_KB=$(df -k /usr-data/data2 | awk 'NR==2{print $4}')
[ -n "$AVAIL_KB" ] && [ "$AVAIL_KB" -gt "$MIN_AVAIL_KB" ] \
  || die "data2 可用空间不足: ${AVAIL_KB} kB < ${MIN_AVAIL_KB} kB (50G)"

# 旧 driver 还活着则退出
if [ -f "$PIDFILE" ]; then
  OLDPID=$(cat "$PIDFILE" 2>/dev/null || true)
  if [ -n "${OLDPID:-}" ] && kill -0 "$OLDPID" 2>/dev/null; then
    die "已有 clone-driver 在跑 (pid=$OLDPID)，拒绝双开"
  fi
fi

mkdir -p "$M/repos" "$M/logs"

# ---------- 派发 ----------
# 流: <slug>\t$M\t<depth>  →  xargs -n3 展开3参喂 clone_worker
echo "[clone_driver] $(date '+%F %T') worklist=$WORKLIST rows=$NROWS par=$PAR log=$LOG"
awk -F'\t' -v base="$M" 'NR>1 && NF>=2 && $1!="" {print $1 "\t" base "\t" $2}' "$WORKLIST" \
  | ionice -c3 nice -n 19 xargs -P "$PAR" -n 3 bash "$WORKER" >"$LOG" 2>&1 &
XARGS_PID=$!
echo "$XARGS_PID" > "$PIDFILE"
echo "[clone_driver] xargs pid=$XARGS_PID → $PIDFILE"
wait "$XARGS_PID"; RC=$?
rm -f "$PIDFILE"

# ---------- 汇总 ----------
echo "[clone_driver] $(date '+%F %T') xargs 退出码=$RC；状态分布:"
for st in DONE EMPTY GONE FAIL; do
  n=$(grep -l "^${st}" "$M"/status/* 2>/dev/null | wc -l)
  echo "  $st=$n"
done
echo "[clone_driver] 完成。逐仓日志在 $M/logs/<org>_<name>.log；driver 日志 $LOG"
