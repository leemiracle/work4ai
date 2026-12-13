#!/usr/bin/env bash
# E5.4 脚本化：端口扫描行为对比 + SYN cookie 观察。
# 伦理边界：仅对自建环境（本机 127.0.0.1 与自起 netns 拓扑）演示洪泛。
# 说明：回环上 raw 注入的本地源 SYN 会被 martian 检查丢弃——洪泛必须走 netns veth（非本地源）。
# 用法：sudo bash labs/scripts/t5-synscan.sh   （root 供 nmap -sS、netns 与 raw socket）
set -euo pipefail
PORT_OPEN=9601; PORT_CLOSED=9602
NSF=t5-f

python3 -m http.server "$PORT_OPEN" --bind 0.0.0.0 >/dev/null 2>&1 &
SRV=$!
OLDBACKLOG=$(sysctl -n net.ipv4.tcp_max_syn_backlog)
cleanup() {
  ip netns del "$NSF" 2>/dev/null || true
  ip link del f0 2>/dev/null || true
  sysctl -w "net.ipv4.tcp_max_syn_backlog=$OLDBACKLOG" >/dev/null 2>&1 || true
  kill "$SRV" 2>/dev/null || true
}
trap cleanup EXIT
sleep 1

command -v nmap >/dev/null 2>&1 || { echo "缺 nmap：sudo apt install -y nmap"; exit 1; }
# SYN cookie 计数：netstat(精简镜像可能缺失)→nstat 双通道
cookie_counters() {
  if command -v netstat >/dev/null 2>&1; then
    netstat -s | grep -i "SYN cookies" || true
  else
    nstat -az 2>/dev/null | grep -i syncookie || true
  fi
}

echo "=== 半开扫描 nmap -sS（SYN→SYN/ACK→RST，不完成握手） ==="
nmap -sS -p "$PORT_OPEN,$PORT_CLOSED" 127.0.0.1 2>/dev/null | grep -E "PORT|^[0-9]+/" || true
echo "=== 全连接扫描 nmap -sT（完整三次握手后关闭） ==="
nmap -sT -p "$PORT_OPEN,$PORT_CLOSED" 127.0.0.1 2>/dev/null | grep -E "PORT|^[0-9]+/" || true
echo "(tcpdump 证据：sudo tcpdump -ni lo \"tcp port $PORT_OPEN or tcp port $PORT_CLOSED\" 看尾巴 R vs .)"

echo "=== SYN cookie：netns 洪泛前后计数（监听端=root，伪造源=t5-f/10.7.0.2） ==="
echo "net.ipv4.tcp_syncookies = $(sysctl -n net.ipv4.tcp_syncookies)"
echo "--- 洪泛前 ---"
cookie_counters

# 1) 拓扑：t5-f(10.7.0.2) --f0(10.7.0.1,root)-- ；洪泛源在 ns 内（非本地源才不会当 martian 丢弃）
ip netns add "$NSF"
ip link add f0 type veth peer name f1
ip addr add 10.7.0.1/24 dev f0; ip link set f0 up
ip link set f1 netns "$NSF"
ip netns exec "$NSF" ip addr add 10.7.0.2/24 dev f1
ip netns exec "$NSF" ip link set f1 up; ip netns exec "$NSF" ip link set lo up
# 2) ns 内丢掉到 closed 端口的回程 RST，让监听端的半连接滞留占满队列（退出自动清理）
ip netns exec "$NSF" iptables -A OUTPUT -p tcp --tcp-flags RST RST --dport "$PORT_OPEN" -j DROP
# 3) 调低半连接队列让实验不必真打满默认值（退出自动恢复）
sysctl -w net.ipv4.tcp_max_syn_backlog=128 >/dev/null

if ip netns exec "$NSF" python3 -c 'import scapy.all' 2>/dev/null; then
  ip netns exec "$NSF" python3 - "$PORT_OPEN" <<'EOF'
import random, sys, time
from scapy.all import IP, TCP, send
port = int(sys.argv[1])
pkts = [IP(src="10.7.0.2", dst="10.7.0.1") /
        TCP(sport=random.randint(1024, 65535), dport=port, flags="S",
            seq=random.randint(1, 2**31)) for _ in range(300)]
t0 = time.time()
send(pkts, verbose=0)
print(f"洪泛 300 个未完成握手的 SYN 用时 {time.time()-t0:.1f}s")
EOF
else
  echo "缺 scapy：sudo apt install -y python3-scapy；或 hping3 -S -p $PORT_OPEN --flood 10.7.0.1"
fi

echo "--- 洪泛后（SyncookiesSent 应增长到洪泛量级；syn-recv 残留约等于队列上限） ---"
cookie_counters
ss -tan state syn-recv 2>/dev/null | grep "$PORT_OPEN" | head -5 || true
echo "(判读：计数不动→洪泛量加倍；本实验临时把 tcp_max_syn_backlog 降为 128 并已自动恢复)"
