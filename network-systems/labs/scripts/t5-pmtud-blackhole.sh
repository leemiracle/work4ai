#!/usr/bin/env bash
# E5.3 脚本化：PMTUD 黑洞——发送端防火墙吞掉 ICMP frag-needed 后“小包通大包卡”。
# 拓扑：t5-a(10.6.1.2) --a0(root 路由器 10.6.1.1) / b0(10.6.2.1, MTU 1400 窄口)-- t5-b(10.6.2.2)
#       窄口必须是“转发出口”才触发 PMTUD（直连对端 veth 的小 MTU 不产生 ICMP）。
# 用法：sudo bash labs/scripts/t5-pmtud-blackhole.sh
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "需要 root"; exit 1; }
NSA=t5-a; NSB=t5-b
OLDFWD=$(sysctl -n net.ipv4.ip_forward 2>/dev/null || echo 1)   # 先存原值，退出恢复（避免残留开启）
cleanup() {
  ip netns del "$NSA" 2>/dev/null || true
  ip netns del "$NSB" 2>/dev/null || true
  ip link del a0 2>/dev/null || true
  ip link del b0 2>/dev/null || true
  iptables -D FORWARD -s 10.6.1.0/24 -d 10.6.2.0/24 -j ACCEPT 2>/dev/null || true
  iptables -D FORWARD -s 10.6.2.0/24 -d 10.6.1.0/24 -j ACCEPT 2>/dev/null || true
  sysctl -w "net.ipv4.ip_forward=$OLDFWD" >/dev/null 2>&1 || true
}
trap cleanup EXIT
cleanup   # 清掉上次残留

# 1) 拓扑：root 作路由器，b0 是窄口（转发出口 MTU 1400）
ip netns add "$NSA"; ip netns add "$NSB"
ip link add a0 type veth peer name a1
ip link add b0 type veth peer name b1
ip addr add 10.6.1.1/24 dev a0; ip link set a0 up
ip addr add 10.6.2.1/24 dev b0; ip link set b0 up; ip link set b0 mtu 1400
ip link set a1 netns "$NSA"; ip netns exec "$NSA" ip addr add 10.6.1.2/24 dev a1
ip netns exec "$NSA" ip link set a1 up; ip netns exec "$NSA" ip link set lo up
ip link set b1 netns "$NSB"; ip netns exec "$NSB" ip addr add 10.6.2.2/24 dev b1
ip netns exec "$NSB" ip link set b1 up; ip netns exec "$NSB" ip link set lo up
ip netns exec "$NSA" ip route add default via 10.6.1.1
ip netns exec "$NSB" ip route add default via 10.6.2.1
sysctl -w net.ipv4.ip_forward=1 >/dev/null
# WSL2 常带 Docker 的 FORWARD DROP 策略——为实验网段放行（退出自动撤销）
iptables -I FORWARD 1 -s 10.6.1.0/24 -d 10.6.2.0/24 -j ACCEPT
iptables -I FORWARD 1 -s 10.6.2.0/24 -d 10.6.1.0/24 -j ACCEPT

echo "=== 阶段0：反馈回路健在（窄口=root 转发出口 b0, MTU=1400） ==="
echo "--- 小包 1372+8+20=1400B（应通） ---"
ip netns exec "$NSA" ping -c1 -W2 -M do -s 1372 10.6.2.2 2>&1 | tail -2 || true
echo "--- 大包 1400+28=1428B, DF（应回显：From 10.6.1.1 ... Frag needed and DF set (mtu = 1400)） ---"
OUT=$(ip netns exec "$NSA" ping -c1 -W2 -M do -s 1400 10.6.2.2 2>&1 || true)
echo "$OUT" | grep -E "Frag|mtu|From" | head -2 \
  || echo "(未看到 frag-needed：核对窄口在转发出口而非直连对端，见实验判读)"
echo "(旁路证据：ip netns exec $NSA tcpdump -ni a1 icmp 可见 type3/code4)"

echo "=== 阶段1：发送端防火墙吞掉 frag-needed → 黑洞 ==="
ip netns exec "$NSA" iptables -A INPUT -p icmp --icmp-type fragmentation-needed -j DROP
ip netns exec "$NSA" ip route flush cache   # 清掉阶段0学到的 PMTU，让大包重新上路（否则本地直接 EMSGSIZE，不是黑洞）
echo "--- 小包（仍通） ---"
ip netns exec "$NSA" ping -c1 -W2 -M do -s 1372 10.6.2.2 2>&1 | tail -2 || true
echo "--- 大包 DF（无任何提示、100% 超时 = 经典“小包通大包卡”） ---"
ip netns exec "$NSA" ping -c2 -W2 -M do -s 1400 10.6.2.2 2>&1 | tail -2 || true
echo "(此刻 tcpdump -ni a1 icmp 已看不到 type3/code4 —— 被 INPUT 链吞掉)"
