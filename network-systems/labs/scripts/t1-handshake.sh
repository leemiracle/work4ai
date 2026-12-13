#!/usr/bin/env bash
# E1.1 脚本化：自带监听器，抓一次完整握手+挥手（无监听时演示 RST），打印关键行。
# 用法：sudo bash t1-handshake.sh [端口]   （tcpdump 需 root；已 setcap 可去 sudo）
set -euo pipefail
PORT="${1:-9001}"
IFACE=lo
OUT=/tmp/t1-handshake.txt

# 起一次性监听器（模拟真实服务，保证握手+挥手完整）
python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 &
HPID=$!
sleep 0.5

tcpdump -ni "$IFACE" "tcp port $PORT" -l > "$OUT" 2>/dev/null &
TPID=$!
sleep 0.3

python3 -c "from socket import *; s=socket(); s.settimeout(1)
try: s.connect(('127.0.0.1', $PORT)); s.recv(100)
except Exception as e: pass
s.close()" 2>/dev/null || true
sleep 0.5

kill $TPID $HPID 2>/dev/null || true
wait $TPID 2>/dev/null || true

echo "=== 握手/挥手关键行（相对序号；[R]=复位）==="
grep -E "Flags \[S\]|Flags \[S\.]|Flags \[\.\]|Flags \[F|Flags \[R" "$OUT" | head -14
echo "=== 完整输出: $OUT ==="
