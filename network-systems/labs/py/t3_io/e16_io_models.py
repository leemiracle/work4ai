"""E16 · 五种 I/O 模型中的三种:阻塞多线程 / 非阻塞轮询 / 多路复用(selectors)
书锚: knowledge/books/07-unp-vol1-sockets.md(I/O 模型:阻塞/非阻塞/I/O 复用/信号驱动/异步)+ 11-linux-hp-server(五种模型对比)
知识点: T3 I/O 模型;RFC: —(操作系统语义, 无 RFC)

机制:同一个"回显服务器",三种等待数据的方式:①阻塞 recv——线程挂起等内核,一连接一
线程;②非阻塞 recv——问内核"有了吗",没有就立刻返回 EWOULDBLOCK(Windows 同样抛
BlockingIOError),应用自己轮询烧 CPU;③I/O 复用(selectors)——把一批 fd 交给内核,
"任何一个就绪再叫我",一个线程管所有连接。信号驱动/异步 I/O(Windows IOCP)留 E17 的
proactor 叙事。全部 loopback + 5s 超时,--verify 不挂死。

用法: python e16_io_models.py --demo | --verify
"""
import socket
import sys
import threading
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PAYLOAD = bytes(range(256)) * 32          # 8 KiB


def _client_echo(port: int, payload: bytes = PAYLOAD) -> bytes:
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        s.settimeout(5)
        s.sendall(payload)
        got = bytearray()
        while len(got) < len(payload):
            chunk = s.recv(65536)
            if not chunk:
                break
            got += chunk
        return bytes(got)


def serve_blocking(ports: list, stop: threading.Event) -> None:
    """① 阻塞: 一连接一线程。"""
    srv = socket.create_server(("127.0.0.1", 0))
    srv.settimeout(0.2)
    ports.append(srv.getsockname()[1])

    def handle(conn: socket.socket) -> None:
        with conn:
            conn.settimeout(5)
            while True:
                data = conn.recv(65536)
                if not data:
                    return
                conn.sendall(data)

    while not stop.is_set():
        try:
            conn, _ = srv.accept()
        except socket.timeout:
            continue
        threading.Thread(target=handle, args=(conn,), daemon=True).start()
    srv.close()


def serve_nonblocking(ports: list, stop: threading.Event) -> None:
    """② 非阻塞轮询: 应用层忙轮询。"""
    srv = socket.create_server(("127.0.0.1", 0))
    srv.setblocking(False)
    ports.append(srv.getsockname()[1])
    conns: list[socket.socket] = []
    while not stop.is_set():
        try:
            conn, _ = srv.accept()
            conn.setblocking(False)
            conns.append(conn)
        except BlockingIOError:
            pass
        for conn in list(conns):
            try:
                data = conn.recv(65536)
            except BlockingIOError:
                continue
            if not data:
                conns.remove(conn)
                conn.close()
                continue
            out = memoryview(data)
            while out:
                try:
                    n = conn.send(out)
                    out = out[n:]
                except BlockingIOError:
                    time.sleep(0.001)
        time.sleep(0.002)                  # 让出 CPU(纯忙轮询会吃满一个核)
    srv.close()


def serve_selectors(ports: list, stop: threading.Event, stats: dict) -> None:
    """③ I/O 复用: 一个线程看住所有 fd。"""
    import selectors
    srv = socket.create_server(("127.0.0.1", 0))
    srv.setblocking(False)
    sel = selectors.DefaultSelector()
    sel.register(srv, selectors.EVENT_READ)
    ports.append(srv.getsockname()[1])
    while not stop.is_set():
        for key, _mask in sel.select(timeout=0.2):
            if key.fileobj is srv:
                conn, _ = srv.accept()
                conn.setblocking(False)
                sel.register(conn, selectors.EVENT_READ)
                stats["registered"] += 1
            else:
                data = key.fileobj.recv(65536)
                if data:
                    key.fileobj.sendall(data)
                else:
                    sel.unregister(key.fileobj)
                    key.fileobj.close()
                    stats["closed"] += 1
    srv.close()


def _start(target, *args) -> tuple:
    ports: list = []
    stop = threading.Event()
    t = threading.Thread(target=target, args=(ports, stop, *args), daemon=True)
    t.start()
    for _ in range(100):
        if ports:
            break
        time.sleep(0.02)
    return ports[0], stop, t


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    # 非阻塞 recv 无数据 → BlockingIOError(第②种模型的标志)
    a, b = socket.socketpair()
    a.setblocking(False)
    try:
        a.recv(1024)
        ck("非阻塞 recv 无数据抛 BlockingIOError", False)
    except BlockingIOError:
        ck("非阻塞 recv 无数据抛 BlockingIOError", True)
    finally:
        a.close(); b.close()

    for name, server in (("阻塞多线程", serve_blocking),
                         ("非阻塞轮询", serve_nonblocking),
                         ("多路复用", serve_selectors)):
        stats = {"registered": 0, "closed": 0}
        args = (stats,) if server is serve_selectors else ()
        port, stop, th = _start(server, *args)
        try:
            results = []
            def one():
                results.append(_client_echo(port))
            t0 = time.monotonic()
            cts = [threading.Thread(target=one) for _ in range(3)]
            for x in cts: x.start()
            for x in cts: x.join(5)
            dt = time.monotonic() - t0
            ck(f"{name}: 3 并发客户端 8KiB 回显逐字节相等且在 5s 内",
               len(results) == 3 and all(r == PAYLOAD for r in results) and dt < 5)
        finally:
            stop.set(); th.join(1)
        if server is serve_selectors:
            ck("多路复用: 注册数=连接数 3", stats["registered"] == 3)
    return c


def _demo() -> None:
    print("E16 · 三种等待方式的现场对比(各开 1 个客户端, 观察完成)")
    for name, server in (("①阻塞(一连接一线程)", serve_blocking),
                         ("②非阻塞(应用轮询)", serve_nonblocking),
                         ("③selectors(内核代等)", serve_selectors)):
        stats = {"registered": 0, "closed": 0}
        args = (stats,) if server is serve_selectors else ()
        port, stop, th = _start(server, *args)
        t0 = time.monotonic()
        got = _client_echo(port, b"ping")
        dt = (time.monotonic() - t0) * 1000
        print(f"  {name}: 回显 {got.decode()} 耗时 {dt:.1f}ms")
        stop.set(); th.join(1)
    print("  要点: ②的轮询空转烧 CPU;③一个线程一队列看住全部 fd——这就是 reactor 的地基。")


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
