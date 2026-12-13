"""E09 · TCP 连接管理状态机(RFC793 状态图)
书锚: knowledge/books/04-tcpip-vol1-protocols.md + 07-unp-vol1-sockets.md(TCP 连接建立与终止、状态迁移域)
知识点: T1 TCP 连接管理;RFC: 793(§3.2 状态图), 1122(主机要求修正)

机制:TCP 把连接生命周期建成显式状态机:状态 × 事件(收 SYN/ACK/FIN/RST、应用
open/close、超时)→ (新状态, 要发的段)。三次握手解决"双方确认初始序号";四次挥手
因为 TCP 全双工——各自方向独立关。同时打开/同时关闭展示状态机的对称性:SYN_SENT
也能被 SYN 带进 SYN_RCVD,连接照样建立。RST 是万能逃生门:任何状态收到即回 CLOSED。

用法: python e09_handshake_fsm.py --demo | --verify
"""
import random
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CLOSED, LISTEN, SYN_SENT, SYN_RCVD = "CLOSED", "LISTEN", "SYN_SENT", "SYN_RCVD"
ESTABLISHED, FIN_WAIT_1, FIN_WAIT_2 = "ESTABLISHED", "FIN_WAIT_1", "FIN_WAIT_2"
CLOSE_WAIT, LAST_ACK, CLOSING = "CLOSE_WAIT", "LAST_ACK", "CLOSING"
TIME_WAIT = "TIME_WAIT"

# (状态, 事件) → (新状态, 发送什么)
TABLE: dict[tuple[str, str], tuple[str, str]] = {
    # --- 被动/主动打开 ---
    (CLOSED, "active_open"): (SYN_SENT, "SYN"),
    (CLOSED, "passive_open"): (LISTEN, "-"),
    (LISTEN, "rcv_SYN"): (SYN_RCVD, "SYN+ACK"),
    (LISTEN, "close"): (CLOSED, "-"),
    (SYN_SENT, "rcv_SYN"): (SYN_RCVD, "SYN+ACK"),          # 同时打开!
    (SYN_SENT, "rcv_SYN_ACK"): (ESTABLISHED, "ACK"),
    (SYN_SENT, "close"): (CLOSED, "-"),
    (SYN_RCVD, "rcv_ACK"): (ESTABLISHED, "-"),
    (SYN_RCVD, "close"): (FIN_WAIT_1, "FIN"),
    (SYN_RCVD, "rcv_RST"): (LISTEN, "-"),
    # --- 主动关闭 ---
    (ESTABLISHED, "close"): (FIN_WAIT_1, "FIN"),
    (FIN_WAIT_1, "rcv_ACK"): (FIN_WAIT_2, "-"),
    (FIN_WAIT_1, "rcv_FIN"): (CLOSING, "ACK"),             # 同时关闭!
    (FIN_WAIT_1, "rcv_FIN_ACK"): (TIME_WAIT, "ACK"),
    (FIN_WAIT_2, "rcv_FIN"): (TIME_WAIT, "ACK"),
    (TIME_WAIT, "2MSL_timeout"): (CLOSED, "-"),
    (TIME_WAIT, "rcv_FIN"): (TIME_WAIT, "ACK"),            # 对端重传 FIN → 重发 ACK
    # --- 被动关闭 ---
    (ESTABLISHED, "rcv_FIN"): (CLOSE_WAIT, "ACK"),
    (CLOSE_WAIT, "close"): (LAST_ACK, "FIN"),
    (LAST_ACK, "rcv_ACK"): (CLOSED, "-"),
    (CLOSING, "rcv_ACK"): (TIME_WAIT, "-"),
}

RST_STATES = {ESTABLISHED, FIN_WAIT_1, FIN_WAIT_2, CLOSE_WAIT, CLOSING,
              LAST_ACK, TIME_WAIT, SYN_RCVD}


def step(state: str, event: str) -> tuple[str, str]:
    """返回 (新状态, 发送段)。RST 在大多数状态下直达 CLOSED(模拟中的简化:RST 前先看表)。"""
    if (state, event) in TABLE:
        return TABLE[(state, event)]
    if event == "rcv_RST" and state in RST_STATES:
        return (CLOSED, "-")
    return (state, "-")            # 未定义事件: 忽略(真实栈多回 ACK 或 RST,此处标注为忽略)


def run(events: list[str], start: str = CLOSED) -> list[str]:
    s = start
    trace = [s]
    for e in events:
        s, _ = step(s, e)
        trace.append(s)
    return trace


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    passive = run(["passive_open", "rcv_SYN", "rcv_ACK", "rcv_FIN", "close", "rcv_ACK"])
    ck("被动打开+被动关闭: LISTEN→SYN_RCVD→ESTABLISHED→CLOSE_WAIT→LAST_ACK→CLOSED",
       passive == [CLOSED, LISTEN, SYN_RCVD, ESTABLISHED, CLOSE_WAIT, LAST_ACK, CLOSED])
    active = run(["active_open", "rcv_SYN_ACK", "close", "rcv_ACK", "rcv_FIN",
                  "2MSL_timeout"])
    ck("主动打开+主动关闭: SYN_SENT→ESTABLISHED→FIN_WAIT_1→FIN_WAIT_2→TIME_WAIT→CLOSED",
       active == [CLOSED, SYN_SENT, ESTABLISHED, FIN_WAIT_1, FIN_WAIT_2, TIME_WAIT,
                  CLOSED])
    a = run(["active_open", "rcv_SYN", "rcv_ACK"])
    b = run(["active_open", "rcv_SYN", "rcv_ACK"])
    ck("同时打开: 双方都走 SYN_SENT→SYN_RCVD→ESTABLISHED(不需要三次握手的角色分工)",
       a == [CLOSED, SYN_SENT, SYN_RCVD, ESTABLISHED] and a == b)
    sim = run(["active_open", "rcv_SYN_ACK", "close", "rcv_FIN", "rcv_ACK",
               "2MSL_timeout"])
    ck("同时关闭: FIN_WAIT_1→CLOSING→TIME_WAIT(各自收到对方的 FIN 而非 FIN+ACK)",
       sim == [CLOSED, SYN_SENT, ESTABLISHED, FIN_WAIT_1, CLOSING, TIME_WAIT, CLOSED])
    ck("RST 在 ESTABLISHED 直达 CLOSED",
       run(["active_open", "rcv_SYN_ACK", "rcv_RST"])[-1] == CLOSED)
    ck("握手各步发送段: SYN / SYN+ACK / ACK(三次握手)",
       step(CLOSED, "active_open")[1] == "SYN"
       and step(LISTEN, "rcv_SYN")[1] == "SYN+ACK"
       and step(SYN_RCVD, "rcv_ACK")[1] == "-")
    ck("挥手需要四次: CLOSE→FIN, rcv_FIN→ACK, close→FIN, rcv_ACK→CLOSE(全双工各自关)",
       step(ESTABLISHED, "close")[1] == "FIN"
       and step(ESTABLISHED, "rcv_FIN")[1] == "ACK"
       and step(CLOSE_WAIT, "close")[1] == "FIN"
       and step(LAST_ACK, "rcv_ACK")[0] == CLOSED)
    # 状态图一致性: 所有转移的状态都来自合法集合
    legal = set()
    for (s, _e), (ns, _t) in TABLE.items():
        legal |= {s, ns}
    ck("转移表覆盖 11 个标准状态", legal == {CLOSED, LISTEN, SYN_SENT, SYN_RCVD,
       ESTABLISHED, FIN_WAIT_1, FIN_WAIT_2, CLOSE_WAIT, LAST_ACK, CLOSING, TIME_WAIT})
    # 鲁棒性: 随机 1000 事件序列不产生非法状态名
    rng = random.Random(7)
    events = list({e for _s, e in TABLE}) + ["rcv_RST", "bogus_event"]
    s, ok = CLOSED, True
    for _ in range(1000):
        s, _ = step(s, rng.choice(events))
        ok = ok and (s in legal)
    ck("随机 1000 事件序列: 状态始终合法", ok)
    return c


def _demo() -> None:
    print("E09 · 一条连接的一生(左边客户端/右边服务端,中列为线上的段)")
    log = [
        ("C", "active_open", "SYN →"),
        ("S", "rcv_SYN", "← SYN+ACK"),
        ("C", "rcv_SYN_ACK", "ACK →"),
        ("C", "rcv_ACK(并入 ACK,不单独画)", ""),
    ]
    cs, ss = CLOSED, LISTEN
    who, ev, wire = log[0]
    cs, send = step(cs, ev)
    print(f"  {who}: {ev:<28} 线上: {wire:<12} → {cs}")
    for who, ev, wire in log[1:3]:
        if who == "S":
            ss, send = step(ss, ev)
            print(f"  {who}: {ev:<28} 线上: {wire:<12} → {ss}")
        else:
            cs, send = step(cs, ev)
            print(f"  {who}: {ev:<28} 线上: {wire:<12} → {cs}")
    print("  双方 ESTABLISHED。关闭时(FIN/ACK 交错四次)与 TIME_WAIT 的 2MSL 见 E11。")
    print("  要点: 三次握手各自确认对方 ISN;同时打开证明状态机是对称的;")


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
