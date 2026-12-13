"""E13 · 拥塞控制离散模拟:慢启动/拥塞避免/快重传快恢复(RFC5681)与 NewReno(RFC6582)
书锚: knowledge/books/04-tcpip-vol1-protocols.md(拥塞控制域:SS/CA/FR/FR-R)+ 02-kurose(AIMD 直觉)
知识点: T2 拥塞控制;RFC: 5681(TCP 拥塞控制), 6582(NewReno 部分确认)

机制:TCP 用 AIMD(加性增/乘性减)探测网络容量。慢启动:每 RTT cwnd 翻倍(指数),直到
ssthresh;拥塞避免:每 RTT +1 MSS(线性)。丢包有两级响应:3 个重复 ACK → 快重传+快恢复
(ssthresh=max(FlightSize/2, 2·MSS),cwnd=ssthresh+3 后续 dup 再膨胀,新 ACK 结束恢复);
RTO 超时 → ssthresh 同上,cwnd 归 1 重走慢启动。Reno 与 NewReno 的分岔在"恢复期收到
部分确认":Reno 视为恢复结束(第二个洞要重新攒 3 个 dup),NewReno 留在恢复里直接补洞。

用法: python e13_reno_sim.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class CC:
    """RTT 级离散模型(教学参数: 无延迟 ACK, 每轮全确认)。"""

    def __init__(self, iw: int = 1, issthresh: int = 8, mss: int = 1):
        self.cwnd, self.ssthresh, self.mss = iw, issthresh, mss
        self.mode = "slow_start"

    def rtt_all_acked(self) -> None:
        """一轮 RTT 内发送的数据全部被确认。"""
        if self.cwnd < self.ssthresh:
            self.cwnd = min(2 * self.cwnd, self.ssthresh)   # 慢启动: 翻倍, 封顶 ssthresh
        else:
            self.cwnd += self.mss                            # 拥塞避免: +1 MSS/RTT

    def on_triple_dup(self, flight: int) -> None:
        """第 3 个重复 ACK: 快重传 + 进入快恢复(RFC5681)。"""
        self.ssthresh = max(flight // 2, 2 * self.mss)
        self.cwnd = self.ssthresh + 3 * self.mss
        self.mode = "recovery"

    def on_dup(self) -> None:
        """恢复期后续 dup ACK: cwnd 再膨胀 1 MSS。"""
        if self.mode == "recovery":
            self.cwnd += self.mss

    def on_recovery_ack(self) -> None:
        """新(累积)ACK 结束快恢复: 砍回 ssthresh 进拥塞避免。"""
        self.cwnd = self.ssthresh
        self.mode = "ca"

    def on_timeout(self, flight: int) -> None:
        """RTO: 乘性减 + 归 1 重走慢启动。"""
        self.ssthresh = max(flight // 2, 2 * self.mss)
        self.cwnd = self.mss
        self.mode = "slow_start"


def fast_retransmit_divergence(newreno: bool, n: int = 8,
                               holes: tuple = (2, 5)) -> dict:
    """窗口 8 段(0..7), 丢 2 与 5: 数一数 3-dup 触发的快重传次数与恢复 RTT。
    Reno: 第二个洞要重新攒 3 个 dup;NewReno: 部分确认时就地补洞。"""
    lost = set(holes)
    ack = 0                       # 连续确认到的最大序号
    fast_rt = 0
    retransmits: list[int] = []
    rtts = 0
    while ack < n - 1:
        rtts += 1
        if rtts > 20:
            raise RuntimeError("死循环防护")
        hole = ack + 1
        if hole in lost:          # 3 dup 触发快重传
            fast_rt += 1
            retransmits.append(hole)
            lost.discard(hole)
        nxt = ack + 1
        while nxt <= n - 1 and nxt not in lost:
            ack = nxt
            nxt += 1
        if newreno and ack < n - 1 and (ack + 1) in lost:
            # NewReno: 部分确认, 同一恢复期直接补下一个洞
            retransmits.append(ack + 1)
            lost.discard(ack + 1)
            nxt = ack + 1
            while nxt <= n - 1 and nxt not in lost:
                ack = nxt
                nxt += 1
    return {"fast_rt": fast_rt, "retransmits": retransmits, "rtts": rtts}


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    cc = CC()
    seq = [cc.cwnd]
    for _ in range(6):
        cc.rtt_all_acked()
        seq.append(cc.cwnd)
    ck("慢启动→拥塞避免: cwnd 序列 [1,2,4,8,9,10,11](ssthresh=8 封顶)",
       seq == [1, 2, 4, 8, 9, 10, 11])
    cc.on_triple_dup(flight=11)
    ck("3×dup: ssthresh=max(11//2,2)=5, cwnd=5+3=8 进入恢复",
       cc.ssthresh == 5 and cc.cwnd == 8 and cc.mode == "recovery")
    cc.on_dup(); cc.on_dup()
    ck("恢复期 2 个后续 dup: cwnd 膨胀到 10", cc.cwnd == 10)
    cc.on_recovery_ack()
    ck("新 ACK 结束恢复: cwnd 砍回 ssthresh=5 进 CA",
       cc.cwnd == 5 and cc.ssthresh == 5 and cc.mode == "ca")
    t = CC()
    for _ in range(6):
        t.rtt_all_acked()
    t.on_timeout(flight=11)
    ck("RTO 分支(同在 cwnd=11): ssthresh=5, cwnd=1 重走慢启动",
       t.ssthresh == 5 and t.cwnd == 1 and t.mode == "slow_start")
    reno = fast_retransmit_divergence(newreno=False)
    nrn = fast_retransmit_divergence(newreno=True)
    ck("双丢{2,5}: Reno 触发 2 次快重传, NewReno 只 1 次",
       reno["fast_rt"] == 2 and nrn["fast_rt"] == 1)
    ck("两者重传的段相同 [2,5]——差别在触发方式与等待",
       reno["retransmits"] == [2, 5] and nrn["retransmits"] == [2, 5])
    ck("NewReno 恢复耗时更短(部分确认就地补洞)", nrn["rtts"] < reno["rtts"])
    # 不变量: 200 轮随机操作
    import random
    rng = random.Random(42)
    m = CC()
    ok_inv = True
    for _ in range(200):
        op = rng.choice(["ack", "ack", "ack", "dup3", "timeout"])
        if op == "ack":
            m.rtt_all_acked()
        elif op == "dup3":
            m.on_triple_dup(flight=max(m.cwnd, 2))
        else:
            m.on_timeout(flight=max(m.cwnd, 2))
        ok_inv = ok_inv and m.cwnd >= 1 and m.ssthresh >= 2 * m.mss
    ck("不变量(200 随机操作): cwnd≥1 且 ssthresh≥2·MSS 恒成立", ok_inv)
    return c


def _demo() -> None:
    print("E13 · cwnd 一生: 慢启动→拥塞避免→快恢复(cwnd, MSS 单位)")
    cc = CC()
    rows = [("RTT", "cwnd", "事件")]
    rows.append((0, cc.cwnd, "IW"))
    for i in range(1, 7):
        cc.rtt_all_acked()
        rows.append((i, cc.cwnd, "SS 翻倍" if cc.cwnd <= 8 else "CA +1"))
    cc.on_triple_dup(flight=11)
    rows.append((7, cc.cwnd, "3×dup: ssthresh=5, cwnd=5+3"))
    cc.on_recovery_ack()
    rows.append((8, cc.cwnd, "新 ACK: cwnd=ssthresh"))
    for i in range(9, 13):
        cc.rtt_all_acked()
        rows.append((i, cc.cwnd, "CA +1"))
    for r in rows:
        print(f"  {r[0]:>3}  {r[1]:>4}  {r[2]}")
    reno = fast_retransmit_divergence(False)
    nrn = fast_retransmit_divergence(True)
    print(f"  双丢比较: Reno 快重传×{reno['fast_rt']}/{reno['rtts']}RTT, "
          f"NewReno×{nrn['fast_rt']}/{nrn['rtts']}RTT")
    # 可选画图: matplotlib 缺失则输出 CSV
    try:
        import matplotlib  # noqa
        print("  (检测到 matplotlib: 曲线数据如下, 可自行绘制)")
    except ImportError:
        pass
    print("  rtt,cwnd")
    cc2 = CC()
    print(f"  0,{cc2.cwnd}")
    for i in range(1, 20):
        cc2.rtt_all_acked()
        if i == 7:
            cc2.on_triple_dup(cc2.cwnd)
            cc2.on_recovery_ack()
        print(f"  {i},{cc2.cwnd}")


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
