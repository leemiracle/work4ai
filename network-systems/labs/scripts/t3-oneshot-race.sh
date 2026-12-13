#!/usr/bin/env bash
# E3.4 脚本化：EPOLLONESHOT 开/关对照——两 worker 线程共享 epfd，统计"同一消息被两线程分读"的竞争。
set -euo pipefail
python3 - <<'EOF'
import select, socket, threading, time

ROUNDS, FRAG = 300, 4096

def run(oneshot):
    a, b = socket.socketpair(); a.setblocking(False); b.setblocking(False)
    ep = select.epoll()
    base = select.EPOLLIN | (select.EPOLLONESHOT if oneshot else 0)
    ep.register(a.fileno(), base)
    state = {"round": 0, "total": 0, "stop": False}
    readers, timeouts = {}, [0]                 # readers: 轮号 -> [线程名...]（两个名字=竞争轮）
    lock = threading.Lock()

    def worker(name):
        while not state["stop"]:
            for fd, _ in ep.poll(0.2):
                if oneshot:                     # ONESHOT：本线程独占，循环读空后再 MOD 重挂（B1#11）
                    while True:
                        try:
                            n = len(a.recv(65536))
                        except BlockingIOError:
                            break
                        with lock: state["total"] += n
                else:                           # 无 ONESHOT：读一次就走，另一线程可并行抢同一 fd
                    try:
                        got = len(a.recv(65536))
                    except BlockingIOError:
                        got = 0
                    with lock: state["total"] += got
                with lock: readers.setdefault(state["round"], []).append(name)
                if oneshot: ep.modify(a.fileno(), base)

    ts = [threading.Thread(target=worker, args=(f"w{i}",), daemon=True) for i in range(2)]
    for t in ts: t.start()
    for r in range(ROUNDS):
        with lock: state["round"] = r
        target = (r + 1) * 2 * FRAG
        b.send(b'A' * FRAG); time.sleep(0.001); b.send(b'B' * FRAG)   # 两片拉开 1ms 窗口
        deadline = time.time() + 2
        while time.time() < deadline:
            with lock:
                if state["total"] >= target: break
            time.sleep(0.0002)
        else:
            timeouts[0] += 1
    state["stop"] = True
    for t in ts: t.join(timeout=1)
    races = sum(1 for v in readers.values() if len(set(v)) > 1)
    tag = "ONESHOT+MOD" if oneshot else "无 ONESHOT "
    print(f"[{tag}] 轮数={ROUNDS} 竞争轮={races} 读毕={state['total']}/{ROUNDS*2*FRAG} 超时轮={timeouts[0]}")
    ep.close(); a.close(); b.close()

run(oneshot=False)
run(oneshot=True)
print("=== 判读：无 ONESHOT 竞争轮>0（同一消息被两线程分读）；ONESHOT 恒 0。")
print("    若对照组=0：GIL 掩盖——增大 FRAG 或两片间隔，以'0 vs >0'定性差异为结论（C 下更剧烈）===")
EOF