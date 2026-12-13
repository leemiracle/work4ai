#!/usr/bin/env bash
# E2.1 脚本化：按固定间隔采样 iperf3 连接的 cwnd/rtt/retrans，输出时间序列。
# 用法：sudo bash t2-cwnd-trace.sh [端口] [采样秒数] ；需先加 netem 劣化并另起 iperf3 客户端。
set -euo pipefail
PORT="${1:-5301}"
DURATION="${2:-15}"
INTERVAL=0.2
OUT="/tmp/t2-cwnd-trace.txt"

: > "$OUT"
# 注意：ss 的 cwnd: 字段单位是"段"（packets），非字节——直接按段报告；rtt 单位 ms
echo "t(s)  cwnd_segs  rtt_ms  retrans" | tee -a "$OUT"

START=$(date +%s.%N)
END=$(echo "$START + $DURATION" | bc 2>/dev/null || echo "$START + $DURATION" | awk '{print $1+$2}')

while :; do
  NOW=$(date +%s.%N)
  # 到时退出（bc 缺失时用 awk 比较）
  if command -v bc >/dev/null 2>&1; then
    LEFT=$(echo "$END - $NOW" | bc)
  else
    LEFT=$(echo "$END $NOW" | awk '{print $1-$2}')
  fi
  if awk "BEGIN{exit !($LEFT <= 0)}"; then break; fi

  # 抓 ESTABLISHED 且目标端口匹配的连接的 tcp info 行
  LINE=$(ss -tin "dst :$PORT" 2>/dev/null | tr '\n' ' ' || true)
  [ -z "$LINE" ] && { sleep "$INTERVAL"; continue; }

  CWND=$(echo "$LINE"  | grep -o 'cwnd:[0-9]*'   | head -1 | cut -d: -f2)
  RTT=$(echo "$LINE"   | grep -o 'rtt:[0-9.]*'    | head -1 | cut -d: -f2)
  RETR=$(echo "$LINE"  | grep -o 'retrans:[0-9]*' | head -1 | cut -d: -f2)
  [ -z "$CWND" ] && { sleep "$INTERVAL"; continue; }

  T=$(echo "$NOW $START" | awk '{printf "%.1f", $1-$2}')
  echo "$T  $CWND  ${RTT:-NA}  ${RETR:-NA}" | tee -a "$OUT"
  sleep "$INTERVAL"
done

echo "=== 采样完成: $OUT ==="
echo "提示: 相邻行 cwnd 近似 x2 为慢启动指数段；近似 +MSS*(interval/RTT) 为拥塞避免线性段；骤降即 MD 事件。"
