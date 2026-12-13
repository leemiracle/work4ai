#!/usr/bin/env bash
# E2.2 脚本化：算法 x 丢包率矩阵，对比 reno/cubic/bbr 在 netem 丢包下的吞吐。
# 用法：sudo bash t2-cc-compare.sh [端口] [算法...]   （默认 reno cubic bbr）
# 依赖：iperf3(>=3.1.5, 支持 -C)、netem、bc/awk。结束时自动清理 qdisc 与本脚本起的 iperf3 服务端守护进程。
set -euo pipefail
PORT="${1:-5302}"
shift || true
if [ $# -eq 0 ]; then set -- reno cubic bbr; fi   # 只传端口时用默认三算法（"${@:-}" 会得到一个空串元素，长度判断永假）
CCS=("$@")
DELAY_MS=40
LOSSES=(0 0.5 1 2 5)
DUR=5
IFACE=lo
RESULT="/tmp/t2-cc-compare.txt"

cleanup() {
  tc qdisc del dev "$IFACE" root 2>/dev/null || true
  pkill -f "iperf3 -s -p $PORT" 2>/dev/null || true   # 收掉 -D 起的服务端守护进程（按端口限定，避免误伤）
}
trap cleanup EXIT

echo "可用算法: $(sysctl -n net.ipv4.tcp_available_congestion_control)"
for cc in "${CCS[@]}"; do
  case " $(sysctl -n net.ipv4.tcp_available_congestion_control) " in
    *" $cc "*) : ;;
    *) echo "WARN: $cc 当前不可用（尝试 modprobe tcp_$cc）"; modprobe "tcp_$cc" 2>/dev/null || \
       echo "SKIP: $cc 不可用，跳过（记录环境缺失）" ;;
  esac
done

iperf3 -s -p "$PORT" -D 2>/dev/null || true   # 守护方式起服务端（已起则忽略报错）
sleep 0.5

echo "algo loss% Mbits/s retrans" | tee "$RESULT"
for cc in "${CCS[@]}"; do
  case " $(sysctl -n net.ipv4.tcp_available_congestion_control) " in
    *" $cc "*) : ;;
    *) continue ;;
  esac
  for loss in "${LOSSES[@]}"; do
    tc qdisc replace dev "$IFACE" root netem delay "${DELAY_MS}ms" loss "${loss}%"
    OUT=$(iperf3 -c 127.0.0.1 -p "$PORT" -t "$DUR" -C "$cc" -J 2>/dev/null || echo '{}')
    MB=$(echo "$OUT" | python3 -c "import json,sys
try: d=json.load(sys.stdin); print(d['end']['sum_received']['bits_per_second']/1e6)
except Exception: print('NA')"
)
    RT=$(echo "$OUT" | python3 -c "import json,sys
try: d=json.load(sys.stdin); print(d['end']['sum_sent']['retransmits'])
except Exception: print('NA')"
)
    echo "$cc ${loss}% ${MB} ${RT}" | tee -a "$RESULT"
  done
done

echo "=== 结果: $RESULT ==="
echo "判读提示: reno 列随 loss 增大大致按 1/sqrt(p) 递减；bbr 列应基本平坦；只下行为观察结论（趋势），不下性能结论。"
