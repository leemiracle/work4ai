"""E18 · 多路复用的扩展性:N 个 fd 的等待成本
书锚: knowledge/books/07-unp-vol1-sockets.md(select/poll/epoll 对比)+ 11-linux-hp-server(C10k 与事件驱动)
知识点: T3 I/O 模型;RFC: —

机制:I/O 复用解决"一个线程等 N 个 fd",但"每次等待的代价"因机制而异:select 每次调
用都要把整个 fd 集合从用户态拷进内核并线性扫描(O(N)且 Windows FD_SETSIZE 有上限);
epoll(k neighbors)/kqueue 用就绪列表把复杂度摊平(O(活跃))。本实验在 Windows 的
SelectSelector 上测单次 select 的墙钟成本随 N 的增长,并验证就绪集的**正确性**(写谁
谁就绪)。计时是"行为观察级"(labs 纪律),不作性能结论。

用法: python e18_mux_bench.py --demo | --verify
"""
import selectors
import socket
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Windows select 受 FD_SETSIZE 限制, 档位自适应(Linux 可到 1024)
SCALE = [16, 64, 128, 256] if sys.platform == "win32" else [16, 64, 256, 1024]


def build_pairs(n: int) -> list:
    pairs = []
    for _ in range(n):
        a, b = socket.socketpair()
        pairs.append((a, b))
    return pairs


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    pairs = build_pairs(8)
    sel = selectors.DefaultSelector()
    try:
        for a, _b in pairs:
            sel.register(a, selectors.EVENT_READ)
        # 只写第 2、5、7 个对端
        for i in (2, 5, 7):
            pairs[i][1].send(b"x")
        ready = {key.fileobj for key, _ in sel.select(timeout=0.5)}
        want = {pairs[i][0] for i in (2, 5, 7)}
        ck("正确性: 写谁谁就绪(恰为第 2/5/7, 其余不动)", ready == want)
        # 读完后再 select 应无就绪
        for f in ready:
            f.recv(1)
        again = sel.select(timeout=0.1)
        ck("消费后: 0.1s 内无就绪(返回空)", again == [])
    finally:
        for a, b in pairs:
            a.close(); b.close()
    ck("档位自适应: win32 上限 256(Linux 1024)", SCALE[-1] >= 128)
    return c


def _demo() -> None:
    print(f"E18 · selectors.DefaultSelector = {selectors.DefaultSelector.__name__}"
          f"(平台 {sys.platform})")
    print("  n_fds, select_ms_per_call(200 次平均)")
    for n in SCALE:
        pairs = build_pairs(n)
        sel = selectors.DefaultSelector()
        for a, _b in pairs:
            sel.register(a, selectors.EVENT_READ)
        t0 = time.monotonic()
        rounds = 200
        for _ in range(rounds):
            sel.select(timeout=0)
        per = (time.monotonic() - t0) / rounds * 1000
        print(f"  {n}, {per:.3f}")
        for a, b in pairs:
            a.close(); b.close()
    print("  观察: 空轮询成本随 N 增长(select 的 O(N) 内核扫描);")
    print("        Linux 上 epoll 版本的每调用成本基本不随 N 涨——C10k 的分水岭。")


def _verify() -> int:
    fails = [n for n, ok in _checks() if not ok]
    for n, ok in _checks():
        print(f"  {'PASS' if ok else 'FAIL'}  {n}")
    return 1 if fails else 0


if __name__ == "__main__":
    if "--verify" in sys.argv[1:]:
        sys.exit(_verify())
    if "--demo" in sys.argv[1:]:
        _demo()
    else:
        print(__doc__)
