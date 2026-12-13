#!/usr/bin/env bash
# E3.2 脚本化：select/poll/epoll 单次等待开销 × 总 fd 数（64/512/1024 三档）。
# 形态结论：select/poll 随 N 线性涨；epoll 随就绪数而非总数。绝对值不作生产结论。
set -euo pipefail
python3 - <<'EOF'
import select, socket, time, resource

try: resource.setrlimit(resource.RLIMIT_NOFILE, (65535, 65535))
except Exception as e: print("rlimit 提升失败（继续，可能在高档报错）:", e)

def bench(fn, iters=2000):
    t0 = time.perf_counter()
    for _ in range(iters): fn()
    return (time.perf_counter() - t0) / iters * 1e6  # μs/次

for N in (64, 512, 1024):
    pairs, peers = [], []
    try:
        for _ in range(N):
            a, b = socket.socketpair(); pairs.append(a); peers.append(b)  # 双端都持住，保持"无数据未就绪"
    except OSError as e:
        print(f"N={N}: 建流失败（{e}）——fd 上限，先 ulimit -n"); break
    peers[0].send(b'x')                                # 恰 1 个可读
    fds = [p.fileno() for p in pairs]

    # select：每轮重建 fd_set（返回时被就地改写——B1#3 的重建代价就在这里）
    try:
        r = bench(lambda: select.select(pairs, [], [], 0))
        print(f"N={N:5d}  select : {r:8.2f} us/wait")
    except ValueError as e:
        print(f"N={N:5d}  select : ValueError({e})  ← fd 号越过 FD_SETSIZE=1024，B1#4 实证")

    p = select.poll()
    for fd in fds: p.register(fd, select.POLLIN)
    r = bench(lambda: p.poll(0))
    print(f"N={N:5d}  poll   : {r:8.2f} us/wait")

    ep = select.epoll()
    for fd in fds: ep.register(fd, select.EPOLLIN)     # 注册一次，内核持久
    r = bench(lambda: ep.poll(0))
    print(f"N={N:5d}  epoll  : {r:8.2f} us/wait   （就绪数恒为 1）")

    ep.close()
    for s in pairs + peers: s.close()
    print()
EOF
echo "=== 判读：看斜率——select/poll 随 N 线性、epoll 平坦；WSL2 定时噪声下只认数量级 ==="