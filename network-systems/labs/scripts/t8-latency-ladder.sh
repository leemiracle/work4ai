#!/usr/bin/env bash
# E8.1 脚本化：延迟数量级阶梯实测（行为观察级，非生产结论——看数量级与相邻档差距，不看精确值）。
# 用法：bash t8-latency-ladder.sh   （纯 python3，无需 root）
set -euo pipefail

python3 - <<'EOF'
import os, socket, threading, time, random

N_MEM, N_FILE, N_DISK, N_PIPE, N_TCP = 200000, 2000, 200, 5000, 5000

def bench(label, n, fn, ref):
    fn()  # warmup
    ts = []
    for _ in range(n):
        t0 = time.perf_counter_ns()
        fn()
        ts.append(time.perf_counter_ns() - t0)
    ts.sort()
    med, p90 = ts[len(ts)//2], ts[int(len(ts)*0.9)]
    print(f"{label:<24} median {med:>10,} ns (p90 {p90:>10,} ns)   参考: {ref}")

print("=== T8 E8.1 延迟数量级阶梯（行为观察级，非生产结论）===")
print("python 底噪 ~50-150ns/操作 —— L1(~1ns)/L2(~4ns) 本工具不可分辨\n")

# 1) DRAM 随机访问（64MB，索引预生成，random 开销不进样本）
buf = bytearray(64*1024*1024)
idx = [random.randrange(len(buf)-1) for _ in range(N_MEM)]
i = 0
def mem_access():
    global i
    v = buf[idx[i]]; i = (i+1) % N_MEM
bench("DRAM 随机访问 64MB", N_MEM, mem_access, "DRAM ~100ns")

small = bytearray(64*1024)
idx2 = [random.randrange(len(small)-1) for _ in range(N_MEM)]
j = 0
def small_access():
    global j
    v = small[idx2[j]]; j = (j+1) % N_MEM
bench("小数组 64KB(命中缓存)", N_MEM, small_access, "L1/L2 1-4ns——与上行不可分辨即符合预期")

# 2) 页缓存读（4KB 反复读）
tmp = "/tmp/t8pc.bin"
with open(tmp, "wb") as f: f.write(b"x"*4096)
def cached_read():
    fd = os.open(tmp, os.O_RDONLY); os.read(fd, 4096); os.close(fd)
bench("页缓存 4KB 读", N_FILE, cached_read, "~1-2us（内存档+一次 syscall）")

# 3) 磁盘小读（fadvise 尽力逐出；WSL2 可能被宿主缓存吸收——见判读②）
def disk_read():
    fd = os.open(tmp, os.O_RDONLY)
    os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
    os.read(fd, 4096); os.close(fd)
bench("磁盘小读(fadvise 后)", N_DISK, disk_read, "SSD ~100us 级；若仅 us 级=虚拟盘被宿主缓存吸收")

# 4) 管道往返（双管道 ping-pong）
p1r, p1w = os.pipe()   # main -> 反射线程
p2r, p2w = os.pipe()   # 反射线程 -> main
def reflector():
    while True:
        if os.read(p1r, 1):
            os.write(p2w, b"r")
threading.Thread(target=reflector, daemon=True).start()
def pipe_trip():
    os.write(p1w, b"x"); os.read(p2r, 1)
bench("管道往返(1B)", N_PIPE, pipe_trip, "~5-20us（两次 syscall+唤醒）")

# 5) 环回 TCP RTT（两端 TCP_NODELAY，防 T1 的 40ms 延迟 ACK 混入）
srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", 9101)); srv.listen(1)
def server():
    c, _ = srv.accept()
    c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    while True:
        if not c.recv(1): break
        c.send(b"r")
threading.Thread(target=server, daemon=True).start()
cli = socket.socket(); cli.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
cli.connect(("127.0.0.1", 9101))
def tcp_trip():
    cli.send(b"x"); cli.recv(1)
bench("环回 TCP RTT(1B)", N_TCP, tcp_trip, "~20-80us（栈两趟+调度；无传播/网卡 DMA，非真实网络延迟）")

os.unlink(tmp)
print("\n判读：看相邻档差距（1-3 个数量级）与 B1#1 表对照；精确值受虚拟化影响不可外推。")
EOF
