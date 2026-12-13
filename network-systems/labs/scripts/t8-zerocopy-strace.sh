#!/usr/bin/env bash
# E8.2 脚本化：零拷贝路径的 syscall 对比（行为观察级，非生产结论——strace 本身大幅减速，只看调用结构不看绝对时间）。
# 用法：bash t8-zerocopy-strace.sh [readwrite|sendfile|both]
set -euo pipefail
MODE="${1:-both}"
PORT=9102
PAYLOAD=/tmp/t8payload.bin
CHUNK=262144   # 256KB

command -v strace >/dev/null || { echo "MISSING: strace（sudo apt install strace）"; exit 1; }
[ -f "$PAYLOAD" ] || head -c $((64*1024*1024)) /dev/urandom > "$PAYLOAD"

run_mode() {
  local m="$1"
  echo "=== 模式: $m（64MB / 256KB 块 → 环回 socket）==="
  strace -c -f python3 - "$m" "$PORT" "$PAYLOAD" "$CHUNK" <<'EOF'
import os, socket, threading, sys
mode, port, payload, chunk = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
total = os.path.getsize(payload)
srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", port)); srv.listen(1)
sink = os.open("/dev/null", os.O_WRONLY)
def server():
    c, _ = srv.accept()
    while True:
        d = c.recv(65536)
        if not d: break
        os.write(sink, d)
threading.Thread(target=server, daemon=True).start()
c = socket.socket(); c.connect(("127.0.0.1", port))
if mode == "sendfile":
    fd = os.open(payload, os.O_RDONLY); off = 0
    while off < total:
        off += os.sendfile(c.fileno(), fd, off, chunk)
    os.close(fd)
else:
    with open(payload, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b: break
            c.sendall(b)
c.close()
print(f"[{mode}] 已发送 {total} 字节", file=sys.stderr)
EOF
  echo
}

case "$MODE" in
  both)        run_mode readwrite; run_mode sendfile ;;
  readwrite|sendfile) run_mode "$MODE" ;;
  *) echo "用法: $0 [readwrite|sendfile|both]"; exit 1 ;;
esac

echo "（可选）perf stat 对比："
echo "  perf stat -e task-clock,instructions,context-switches python3 -c '...同款脚本...'   # 需 linux-tools-\$(uname -r)"
echo "判读：sendfile 版 read 计数应为 0、客户端侧 syscall 总数约减半；python 的 send 可能显示为 sendto（libc 映射），看计数不看名字。"
