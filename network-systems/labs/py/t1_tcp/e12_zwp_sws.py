"""E12 · 零窗口探测与 Nagle×延迟ACK 的交互(RFC896/RFC1122)
书锚: knowledge/books/04-tcpip-vol1-protocols.md(流量控制/糊涂窗口综合症域)+ 07-unp-vol1(Nagle)
知识点: T1 TCP 流量控制;RFC: 896(Nagle), 1122(§4.2.3.1 SWS 避免/§4.2.2.17 持久定时器思想), 5681(相关)

机制:接收方窗口为 0 时,发送方不能发数据,也不能死等——启动**持久定时器**(persist
timer)周期发 1 字节探测,间隔指数退避,直到窗口重开。另一头,"小包们"会造成糊涂窗口
综合症(SWS):Nagle 算法说"还有未确认数据时,新的小写入先攒着"。它与**延迟 ACK**(接收
方攒 2 段或 40ms 才 ACK)相乘,产生经典 ~40ms 级的写停顿——两个各自合理的优化,
组合成一条肉眼可见的卡顿。

用法: python e12_zwp_sws.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PROBE_INIT, PROBE_MAX, DELAYED_ACK_MS = 5, 60, 40


def zero_window_probe(window_open_at: float) -> dict:
    """窗口为 0 → 探测序列 5,10,20,40,60,60…(教学参数, 上限 60s 量级)。"""
    probes: list[float] = []
    interval, t = PROBE_INIT, 0.0
    sent_at = None
    while True:
        nxt = t + interval
        if nxt >= window_open_at:
            sent_at = window_open_at            # 窗口一开立即发数据, 不等下一个探测点
            break
        probes.append(nxt)
        t = nxt
        interval = min(interval * 2, PROBE_MAX)
    return {"probes": probes, "data_sent_at": sent_at}


def nagle_trace(writes: int, nagle: bool) -> dict:
    """n 次 1 字节写(t=0 附近连发)。
    - 无 Nagle: 每次写立即成段发送, 发送方不等 ACK —— 10 写 10 发 0 停顿。
    - 有 Nagle: 只有首字节能立即发; 之后任一时刻仅有 1 个未确认小段在外,
      对端的延迟 ACK 永远攒不满 2 段, 只能靠 40ms 定时器触发 ——
      第 i 个字节的发送时刻 = i×40ms, 共 (n-1) 次停顿。(闭式推演, 动态是确定性的)
    """
    if not nagle:
        return {"sends": [0.0] * writes, "stall_ms": 0.0, "n_sends": writes}
    sends = [0.0] + [i * DELAYED_ACK_MS for i in range(1, writes)]
    return {"sends": sends, "stall_ms": (writes - 1) * DELAYED_ACK_MS,
            "n_sends": writes}


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    r = zero_window_probe(window_open_at=25)
    ck("探测时刻: t=5, 15(间隔 5,10 退避; 窗口 t=25 重开)",
       r["probes"] == [5, 15])
    ck("窗口重开立即发数据(t=25), 不等下一个探测点 t=35", r["data_sent_at"] == 25)
    r2 = zero_window_probe(window_open_at=200)
    intervals = [round(b - a) for a, b in zip(r2["probes"], r2["probes"][1:])]
    ck("长窗口关闭: 间隔退避 5,10,20,40,60,60…(上限 60)",
       intervals[:5] == [10, 20, 40, 60, 60] and r2["probes"][0] == 5)
    nn = nagle_trace(10, nagle=False)
    ck("无 Nagle: 10 字节 10 次发送, 零停顿",
       nn["n_sends"] == 10 and nn["stall_ms"] == 0)
    ck("无 Nagle: 全部在 t=0 发完(发送方不看 ACK 脸色)",
       all(t == 0 for t in nn["sends"]))
    wg = nagle_trace(10, nagle=True)
    ck("有 Nagle: 同样 10 次发送, 但每次都要先等 ACK(9 次停顿)",
       wg["n_sends"] == 10 and wg["stall_ms"] == 9 * DELAYED_ACK_MS)
    ck("有 Nagle: 总额外延迟 360ms(经典 Nagle×延迟ACK 卡顿的放大版)",
       wg["stall_ms"] == 360)
    ck("两策略发送数相同——差别在等待, 不在数量",
       nn["n_sends"] == wg["n_sends"])
    return c


def _demo() -> None:
    print("E12 · 同样 10 次单字节写, 两种命运")
    nn = nagle_trace(10, nagle=False)
    wg = nagle_trace(10, nagle=True)
    print(f"  无 Nagle: 发送时刻 全部≈0(10 段连发)")
    print(f"            停顿 {int(nn['stall_ms'])}ms")
    print(f"  有 Nagle: 发送时刻 {[int(x) for x in wg['sends']]}")
    print(f"            停顿 {int(wg['stall_ms'])}ms——每字节都要先等 40ms 的 ACK")
    print("  要点: Nagle(发送方攒小包)×延迟 ACK(接收方攒确认)= 各自合理, 相乘成灾;")
    print("        解法: TCP_NODELAY 或一次 write 写完整消息。")
    print()
    r = zero_window_probe(25)
    print(f"  零窗口: 探测时刻 {r['probes']}, 窗口 t={r['data_sent_at']} 重开即发")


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
