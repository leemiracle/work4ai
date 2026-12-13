#!/usr/bin/env bash
# E3.3 脚本化：ET 漏读事故复现（读一次就走 → 残留滞留），附 LT 与 ET+循环读到 EAGAIN 两个修法对照。
set -euo pipefail
python3 - <<'EOF'
import fcntl, select, socket, struct, time

def pending_bytes(fd):                       # FIONREAD：内核接收缓冲现存字节数（滞留的直接证据）
    return struct.unpack("i", fcntl.ioctl(fd, 0x541B, struct.pack("i", 0)))[0]

def phase(title, et, drain):
    a, b = socket.socketpair(); a.setblocking(False); b.setblocking(False)
    flags = select.EPOLLIN | (select.EPOLLET if et else 0)
    ep = select.epoll(); ep.register(a.fileno(), flags)
    b.send(b'A' * 100); time.sleep(0.2); b.send(b'B' * 100)   # 两批数据落在同一"无→有"跃迁窗口
    evs = ep.poll(1.0)
    got = 0; reads = 0
    if drain:                               # 修法B：循环读到 EAGAIN（排空才算处理完）
        while True:
            try: got += len(a.recv(64)); reads += 1
            except BlockingIOError: break
    else:                                   # 事故/修法A：只读一次就走
        got += len(a.recv(64)); reads += 1
    stuck = pending_bytes(a.fileno())
    ev2 = ep.poll(1.0 if not et else 1.5)   # 之后再等一轮：还有事件吗？
    print(f"[{title:16s}] reads={reads} got={got:3d}B 滞留={stuck:3d}B 后续事件={len(ev2)}")
    ep.close(); a.close(); b.close()

phase("事故 ET读一次 ", et=True,  drain=False)
phase("修法A LT     ", et=False, drain=False)
phase("修法B ET+循环", et=True,  drain=True)
print("=== 判读：事故行'后续事件=0'且滞留>0 → 数据卡死至对端再发；修法B 滞留=0 ===")
EOF