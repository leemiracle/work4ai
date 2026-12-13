#!/usr/bin/env bash
# E8.3 脚本化：中断与软中断分布观察（行为观察级，非生产结论）。
# 用法：bash t8-irq-softnet.sh [目标(默认 127.0.0.1)] [时长秒(默认 10)]
set -euo pipefail
TARGET="${1:-127.0.0.1}"
DUR="${2:-10}"
OUT=/tmp/t8-irq

command -v iperf3 >/dev/null || { echo "MISSING: iperf3（见 labs/README.md 环境安装）"; exit 1; }

snap() {  # $1=tag
  grep -iE "virtio|eth[0-9]|mlx|net" /proc/interrupts > "$OUT.intr.$1" 2>/dev/null || true
  grep "NET_RX" /proc/softirqs > "$OUT.rx.$1"
  cat /proc/net/softnet_stat > "$OUT.soft.$1"
}

echo "=== 基线快照 ==="; snap base
iperf3 -s -D 2>/dev/null || true   # 已有服务端也不报错
sleep 1
echo "=== iperf3 打流: -P 4 -t $DUR → $TARGET ==="
iperf3 -c "$TARGET" -P 4 -t "$DUR" >/dev/null
sleep 0.3
echo "=== 打流后快照 ==="; snap post

python3 - "$OUT" <<'EOF'
import sys
out = sys.argv[1]
# NET_RX 软中断每 CPU 增量
def rx(path):
    parts = open(path).readline().split()
    return [int(p) for p in parts[1:] if p.isdigit()]
try:
    b, p = rx(f"{out}.rx.base"), rx(f"{out}.rx.post")
    deltas = [y-x for x, y in zip(b, p)]
    print(f"NET_RX 软中断增量: 总计 {sum(deltas):,}")
    for cpu, d in sorted(enumerate(deltas), key=lambda t: -t[1])[:6]:
        if d: print(f"  CPU{cpu}: +{d:,}")
except Exception as e:
    print("NET_RX 解析失败:", e)
# softnet_stat 每行前三个十六进制列: processed / dropped / time_squeeze
def softnet(path):
    rows = []
    for line in open(path):
        f = line.split()
        if len(f) >= 3:
            rows.append(tuple(int(x, 16) for x in f[:3]))
    return rows
sb, sp = softnet(f"{out}.soft.base"), softnet(f"{out}.soft.post")
if len(sb) == len(sp):
    dp = sum(y[0]-x[0] for x, y in zip(sb, sp))
    dd = sum(y[1]-x[1] for x, y in zip(sb, sp))
    dt = sum(y[2]-x[2] for x, y in zip(sb, sp))
    print(f"softnet_stat 增量: processed +{dp:,}  dropped +{dd:,}  time_squeeze +{dt:,}")
EOF

echo "=== /proc/interrupts 网卡相关行差异（有输出=硬中断计数增长）==="
diff "$OUT.intr.base" "$OUT.intr.post" || true

pkill -x iperf3 2>/dev/null || true
echo "判读：环回流量不经网卡硬中断（无 DMA/IRQ），看 NET_RX 分布即有效；WSL2 virtio 可能仅 1 队列——用 taskset 改绑核观察分布变化。数字为行为观察级。"
