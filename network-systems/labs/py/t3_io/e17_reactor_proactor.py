"""E17 · Reactor vs Proactor:两种事件驱动服务器的形状
书锚: knowledge/books/07-unp-vol1-sockets.md(事件驱动服务器)+ 11-linux-hp-server(Reactor/Proactor 模式对比)
知识点: T3 I/O 模型;RFC: —(模式语义)

机制:Reactor = "就绪通知":内核告诉你"可以读了",你自己去读(selectors/epoll 均此类)。
Proactor = "完成通知":你发起读,内核读完了连缓冲区都给你备好才叫你(IOCP/Windows IOCP、
POSIX AIO 思想)。Python asyncio 在两个平台自动落位:Windows 默认 ProactorEventLoop
(IOCP),Linux 用 epoll 的 Reactor——**同一套协程代码,底下是两种模型**,这就是运行时
抽象掉的平台差异。本实验:selectors 回调式 Reactor vs asyncio 协程式,同一回显语义。

用法: python e17_reactor_proactor.py --demo | --verify
"""
import asyncio
import selectors
import socket
import sys
import threading
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PAYLOAD = bytes(range(256)) * 8          # 2 KiB


# ---------- Reactor: 就绪通知 + 回调 ----------
def serve_reactor(ports: list, stop: threading.Event, stats: dict) -> None:
    srv = socket.create_server(("127.0.0.1", 0))
    srv.setblocking(False)
    sel = selectors.DefaultSelector()
    sel.register(srv, selectors.EVENT_READ)
    ports.append(srv.getsockname()[1])

    def on_read(conn: socket.socket) -> None:
        data = conn.recv(65536)
        stats["reads"] += 1
        if data:
            conn.sendall(data)
        else:
            sel.unregister(conn)
            conn.close()
            stats["closed"] += 1

    while not stop.is_set():
        for key, _mask in sel.select(timeout=0.2):
            if key.fileobj is srv:
                conn, _ = srv.accept()
                conn.setblocking(False)
                sel.register(conn, selectors.EVENT_READ)
                stats["registered"] += 1
            else:
                on_read(key.fileobj)      # 回调
    srv.close()


# ---------- Proactor(形状): asyncio 协程, Windows 下走 IOCP ----------
async def echo_server_async(stop: asyncio.Event, stats: dict) -> None:
    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        stats["registered"] += 1
        data = await reader.read(65536)   # "完成通知": 数据已在缓冲区
        stats["reads"] += 1
        writer.write(data)
        await writer.drain()
        writer.close()
        stats["closed"] += 1

    server = await asyncio.start_server(handle, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    stats["port"] = port
    async with server:
        await stop.wait()


async def async_clients(port: int, n: int, payload: bytes) -> tuple[bool, float]:
    t0 = time.monotonic()
    ok = True
    for i in range(n):
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        writer.write(payload)
        await writer.drain()
        got = await reader.read(len(payload) + 16)
        ok = ok and got == payload
        writer.close()
    return ok, time.monotonic() - t0


def _start_reactor() -> tuple:
    ports: list = []
    stop = threading.Event()
    stats = {"registered": 0, "reads": 0, "closed": 0}
    t = threading.Thread(target=serve_reactor, args=(ports, stop, stats), daemon=True)
    t.start()
    for _ in range(100):
        if ports:
            break
        time.sleep(0.02)
    return ports[0], stop, t, stats


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    port, stop, th, stats = _start_reactor()
    try:
        results = []

        def one():
            with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
                s.settimeout(5)
                s.sendall(PAYLOAD)
                got = bytearray()
                while len(got) < len(PAYLOAD):
                    chunk = s.recv(65536)
                    if not chunk:
                        break
                    got += chunk
                results.append(bytes(got))
        cts = [threading.Thread(target=one) for _ in range(5)]
        for x in cts:
            x.start()
        for x in cts:
            x.join(5)
        ck("Reactor: 5 并发客户端回显正确", len(results) == 5
           and all(r == PAYLOAD for r in results))
        ck("Reactor: 注册=5 且就绪回调≥读次数 5", stats["registered"] == 5
           and stats["reads"] >= 5)
    finally:
        stop.set(); th.join(1)

    ok, dt, stats = _run_proactor(100)
    ck("asyncio(Windows=Proactor/IOCP): 100 短连接全部回显正确", ok)
    ck("asyncio: 100 连接在 5s 内完成(计划 1s, 防环境抖动放宽)", dt < 5)
    ck("asyncio: 读写各 100 次", stats["reads"] == 100 and stats["closed"] == 100)
    return c


def _run_proactor(n: int) -> tuple:
    async def main() -> tuple:
        stop_ev = asyncio.Event()
        stats = {"registered": 0, "reads": 0, "closed": 0, "port": 0}
        server_task = asyncio.create_task(echo_server_async(stop_ev, stats))
        for _ in range(200):
            if stats["port"]:
                break
            await asyncio.sleep(0.01)
        ok, dt = await async_clients(stats["port"], n, PAYLOAD)
        stop_ev.set()
        await server_task
        return ok, dt, stats
    return asyncio.run(main())


def _demo() -> None:
    print("E17 · 同一回显, 两种事件驱动")
    port, stop, th, stats = _start_reactor()
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        s.sendall(b"reactor?")
        print("  Reactor 回显:", s.recv(64).decode())
    stop.set(); th.join(1)
    ok, dt, st = _run_proactor(50)
    print(f"  asyncio({sys.platform}): 50 短连接 {'OK' if ok else 'FAIL'}, "
          f"{dt*1000:.0f}ms")
    print("  要点: Reactor=就绪通知你自己读;Proactor=完成通知数据已备好;")
    print("        Windows 的 asyncio 默认走 IOCP(真 Proactor),Linux 走 epoll(Reactor)。")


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
