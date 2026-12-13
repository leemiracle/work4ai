#!/usr/bin/env bash
# E2.4 变体（2026-09-26）：bufferbloat 的用户态复现——WSL2 无 sch_netem 的替代路径。
# 内核版（t2-bufferbloat.sh）依赖 netem/tc，本机 ⛔〔需扩展环境〕；本变体把瓶颈搬进
# 用户态代理（t2-userspace-netem.py）：共享 FIFO 队列 + 令牌桶限速 + 固定时延注入。
# 判读核心不变：吞吐相近、满载探针 RTT 相差数倍 → bloat 的本质是排队时延不是带宽。
# 结论级别：行为观察（userspace 注入，非内核 qdisc）。
# 用法：bash labs/scripts/t2-bufferbloat-user.sh   （无需 root，约 70s）
set -euo pipefail
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
PROXY="$SCRIPT_DIR/t2-userspace-netem.py"
HTTP=8801; PROXY_PORT=8800; RATE=8; DELAY=40
WORK=$(mktemp -d); PIDS=()
cleanup(){ kill "${PIDS[@]}" 2>/dev/null || true; rm -rf "$WORK"; }
trap cleanup EXIT

printf 'ok' > "$WORK/small.txt"
head -c 28M /dev/urandom > "$WORK/big.bin"
nohup python3 -m http.server "$HTTP" --directory "$WORK" >/dev/null 2>&1 &
PIDS+=($!)
sleep 0.5

probe(){ curl -s -o /dev/null -w '%{time_total}\n' "http://127.0.0.1:$PROXY_PORT/small.txt" || true; }
med(){ sort -n | awk '{a[NR]=$1} END{print (NR%2)?a[int(NR/2)+1]*1000:(a[NR/2]+a[NR/2+1])*500}'; }

run_config(){  # $1=queue_kb  $2=label  $3=tag
  local Q=$1 TAG=$3
  nohup python3 "$PROXY" -l "127.0.0.1:$PROXY_PORT" -t "127.0.0.1:$HTTP" \
      --delay-ms "$DELAY" --rate-mbps "$RATE" --queue-kb "$Q" >"$WORK/proxy-$TAG.log" 2>&1 &
  local PP=$!; PIDS+=("$PP"); sleep 0.8
  : > "$WORK/$TAG.idle"
  for _ in 1 2 3; do probe >> "$WORK/$TAG.idle"; done
  nohup curl -s -o /dev/null -w '%{speed_download}\n' "http://127.0.0.1:$PROXY_PORT/big.bin" \
      > "$WORK/$TAG.speed" 2>/dev/null &
  local CP=$!; PIDS+=("$CP")
  : > "$WORK/$TAG.loaded"
  for _ in $(seq 1 20); do probe >> "$WORK/$TAG.loaded"; sleep 0.5; done
  wait "$CP" 2>/dev/null || true
  kill "$PP" 2>/dev/null || true
  local IDLE LOADED SPEED
  IDLE=$(med < "$WORK/$TAG.idle")
  LOADED=$(awk 'NR>=6 && NR<=18' "$WORK/$TAG.loaded" | med)
  SPEED=$(awk '{printf "%.1f", $1*8/1e6}' "$WORK/$TAG.speed" 2>/dev/null || echo n/a)
  echo "$IDLE $LOADED $SPEED"
}

echo "=== bufferbloat 用户态复现：注入时延 ${DELAY}ms/向（RTT≈$((DELAY*2))ms+），瓶颈 ${RATE}Mbps，大文件 28MB ==="
echo "队列容量           空闲RTT(ms)   满载RTT中位(ms)   下载吞吐(Mbps)"
for CFG in "512:bloat:远大于 BDP" "64:right:≈BDP"; do
  IFS=: read -r Q TAG NOTE <<<"$CFG"
  read -r IDLE LOADED SPEED < <(run_config "$Q" "$TAG" "$TAG")
  printf '%-6sKB(%s)  %10.0f  %14.0f  %16s\n' "$Q" "$NOTE" "$IDLE" "$LOADED" "$SPEED"
done
echo "判读：两配置吞吐相近而满载 RTT 相差数倍——队列远大于 BDP(${RATE}Mbps×$((DELAY*2))ms≈$((RATE*1000*DELAY*2/8/1024))KB) 时"
echo "      standing queue 抬高所有分组的时延（bufferbloat 的本质是排队时延不是带宽）；队列≈BDP 时反压"
echo "      提前止住队列增长，延迟上界被钉在 BDP 附近（真实链路里对应 AQM/小缓存的折衷：容量是延迟旋钮，[02]）。"
