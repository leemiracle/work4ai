#!/usr/bin/env bash
# E2.4 扩展环境版：ip netns + veth 模拟两机经瓶颈链路，对比大/小缓冲与 fq_codel 的 RTT 膨胀。
# 用法：sudo bash t2-bufferbloat.sh ；结束后自动清理 netns 与 veth。
# 语义：ns1(客户端) --veth-- ns2(服务端)，瓶颈整形+排队挂在 ns1 侧 veth-bb1 egress（ns1→ns2 数据方向）。
# 注意 veth 方向语义：对端发的包走本端 ingress——若挂在 ns2 侧 egress，只会整到 ns2→ns1 的回程（ACK/ping 应答），数据流不受限。
set -euo pipefail
NS1=bb1
NS2=bb2
V1=veth-bb1
V2=veth-bb2
RATE=10mbit
DELAY=50ms
BIG=5000
SMALL=50
DUR=15
RESULT=/tmp/t2-bufferbloat.txt

cleanup() {
  ip netns del "$NS1" 2>/dev/null || true
  ip netns del "$NS2" 2>/dev/null || true
  ip link del "$V1" 2>/dev/null || true
}
trap cleanup EXIT

# 拓扑：一对 veth 分别移入两个 netns，配静态 IP
ip netns add "$NS1"
ip netns add "$NS2"
ip link add "$V1" type veth peer name "$V2"
ip link set "$V1" netns "$NS1"
ip link set "$V2" netns "$NS2"
ip netns exec "$NS1" ip addr add 10.99.0.1/24 dev "$V1"
ip netns exec "$NS2" ip addr add 10.99.0.2/24 dev "$V2"
ip netns exec "$NS1" ip link set "$V1" up
ip netns exec "$NS2" ip link set "$V2" up
ip netns exec "$NS2" ip link set lo up
ip netns exec "$NS1" ip link set lo up

run_case() {   # $1=标签 $2..=传给 qdisc 的参数
  local label="$1"; shift
  ip netns exec "$NS1" tc qdisc replace dev "$V1" root netem delay "$DELAY" rate "$RATE" "$@"
  ip netns exec "$NS2" iperf3 -s -p 5304 -D 2>/dev/null || true
  sleep 0.5
  # 受害者流量：ns1 里持续 ping 瓶颈对端
  ip netns exec "$NS1" ping -i 0.3 -c $((DUR * 3 + 5)) 10.99.0.2 > /tmp/t2-ping-"$label".txt 2>&1 &
  PINGPID=$!
  MB=$(ip netns exec "$NS1" iperf3 -c 10.99.0.2 -p 5304 -t "$DUR" -J 2>/dev/null \
       | python3 -c "import json,sys
try: print(round(json.load(sys.stdin)['end']['sum_received']['bits_per_second']/1e6,1))
except Exception: print('NA')")
  wait "$PINGPID" 2>/dev/null || true
  RTT=$(grep rtt /tmp/t2-ping-"$label".txt | tail -1)
  echo "[$label] 吞吐=${MB}Mbit/s  ping尾行=${RTT}" | tee -a "$RESULT"
}

: > "$RESULT"
echo "== bufferbloat 对照（rate=$RATE delay=$DELAY BDP≈$((10*1000*50/8/1500))包）=="
run_case "big-limit"    "limit" "$BIG"
run_case "bdp-limit"    "limit" "$SMALL"
# fq_codel 版（内核不支持则记录并跳过）
if ip netns exec "$NS1" tc qdisc replace dev "$V1" root fq_codel limit "$SMALL" target 50ms 2>/dev/null; then
  ip netns exec "$NS2" iperf3 -s -p 5304 -D 2>/dev/null || true
  sleep 0.5
  ip netns exec "$NS1" ping -i 0.3 -c $((DUR * 3 + 5)) 10.99.0.2 > /tmp/t2-ping-fqcodel.txt 2>&1 &
  PINGPID=$!
  MB=$(ip netns exec "$NS1" iperf3 -c 10.99.0.2 -p 5304 -t "$DUR" -J 2>/dev/null \
       | python3 -c "import json,sys
try: print(round(json.load(sys.stdin)['end']['sum_received']['bits_per_second']/1e6,1))
except Exception: print('NA')")
  wait "$PINGPID" 2>/dev/null || true
  echo "[fq_codel] 吞吐=${MB}Mbit/s  ping尾行=$(grep rtt /tmp/t2-ping-fqcodel.txt | tail -1)" | tee -a "$RESULT"
else
  echo "[fq_codel] 内核不支持，跳过（记录环境缺失）" | tee -a "$RESULT"
fi

echo "=== 结果: $RESULT ==="
echo "判读提示: big-limit 应表现为吞吐≈rate 而 RTT 膨胀数百 ms 以上；bdp-limit/fq_codel 的 RTT 应回落且吞吐基本保持。行为观察级结论。"
