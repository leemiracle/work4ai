"""E10 · 滑动窗口重传:Go-Back-N vs 选择性重传(RFC793 可靠性 + RFC6675 SACK 思想)
书锚: knowledge/books/02-kurose-top-down.md(可靠传输:GBN/SR 对比域)+ 04-tcpip-vol1(超时与快速重传)
知识点: T1 TCP 可靠性;RFC: 793(序号/确认), 5681(快速重传), 6675(SACK 重传策略)

机制:可靠传输 = 序号 + 确认 + 超时重传。GBN:接收窗口为 1,乱序段一律丢弃,发送方超时
后把窗口内全部重传——简单但浪费。SR:接收方缓存乱序段并逐块选择性确认,发送方只重传
真正丢失的。真实 TCP 折中:累积确认(类 GBN)+ SACK 选项告知乱序块(类 SR)+ 快速重传
(3 个重复 ACK 即重传,不等超时)。丢一包的代价:GBN 重传一窗口,SR 只重传一段。

用法: python e10_retransmit.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class GBN:
    """回退 N 步:窗口 W,base 起;ACK 累积;超时重传 [base, next_seq)。"""

    def __init__(self, window: int, n_pkts: int, lost: set[int]):
        self.w, self.n, self.lost = window, n_pkts, set(lost)
        self.base = 0
        self.next = 0
        self.sent: list[int] = []
        self.win_log: list[int] = []            # 每次发送时的在途段数

    def _send(self, seq: int) -> None:
        ok = seq not in self.lost
        self.sent.append(seq)
        return None if ok else None

    def run(self) -> dict:
        ack = 0
        while ack < self.n:
            while self.next < self.base + self.w and self.next < self.n:
                self.win_log.append(self.next - self.base)
                self._send(self.next)
                self.next += 1
            # 网络按序到达;GBN 接收窗口=1:只有 ==ack 的段被收下
            if ack in self.lost:
                self.lost.discard(ack)             # 重传(假定)送达
                self.next = self.base              # 超时: 回退,重传整个窗口
                continue
            ack += 1
            self.base = ack
        return {"total_sends": len(self.sent), "trace": list(self.sent)}


class SR:
    """选择性重传:接收方缓存乱序;发送方只重传未确认的丢失段。"""

    def __init__(self, window: int, n_pkts: int, lost: set[int]):
        self.w, self.n, self.lost = window, n_pkts, set(lost)
        self.next = 0
        self.rcvd: set[int] = set()
        self.sent: list[int] = []

    def _in_flight(self) -> int:
        return self.next - self._base()

    def _base(self) -> int:
        b = 0
        while b in self.rcvd:
            b += 1
        return b

    def run(self) -> dict:
        resent: set[int] = set()
        while len(self.rcvd) < self.n:
            while self.next < self._base() + self.w and self.next < self.n:
                self.sent.append(self.next)
                self.next += 1
            delivered = {s for s in range(self._base(), self.next)
                         if s not in self.lost}
            newly = delivered - self.rcvd
            if not newly:
                # 超时触发: 只重传窗口内未确认且丢失的最小序号
                cand = [s for s in range(self._base(), self.next)
                        if s not in delivered and s not in resent]
                if not cand:
                    cand = [s for s in range(self._base(), self.next)
                            if s not in delivered]
                self.sent.append(cand[0])
                resent.add(cand[0])
                self.lost.discard(cand[0])         # 重传假定送达(SR 逐段重传)
            else:
                self.rcvd |= newly
        return {"total_sends": len(self.sent), "trace": list(self.sent)}


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    gbn = GBN(4, 8, {3}).run()
    sr = SR(4, 8, {3}).run()
    ck("丢 seq3: GBN 总发送 = 12(8 首发 + 重传 3,4,5,6)", gbn["total_sends"] == 12)
    ck("丢 seq3: SR 总发送 = 9(8 首发 + 仅重传 3)", sr["total_sends"] == 9)
    ck("GBN 超时回退: 重传段恰为 [3,4,5,6](此后才轮到新段 7)",
       gbn["trace"][7:11] == [3, 4, 5, 6] and gbn["trace"][11] == 7)
    ck("SR 选择性重传: 只有 3 被发了两次,其余各一次",
       sr["trace"].count(3) == 2
       and set(sr["trace"]) == set(range(8)) and len(sr["trace"]) == 9)
    base_gbn = GBN(4, 8, set()).run()
    base_sr = SR(4, 8, set()).run()
    ck("无丢包基线: 两法都恰好 8 段",
       base_gbn["total_sends"] == 8 and base_sr["total_sends"] == 8)
    g2 = GBN(4, 8, {3, 4}).run()
    s2 = SR(4, 8, {3, 4}).run()
    ck("丢 {3,4}: GBN 比 SR 多付的段数 ≥ 2",
       g2["total_sends"] - s2["total_sends"] >= 2)
    ck("窗口不变量: GBN 每次发送时在途段数 ≤ 窗口 4(win_log 全程记录)",
       all(x <= 4 for x in GBN(4, 8, {3}).win_log))
    ck("丢包越多差距越大: 丢{3,4}的 GBN 发送数 > 丢{3}的 GBN",
       g2["total_sends"] > gbn["total_sends"])
    return c


def _demo() -> None:
    print("E10 · 窗口=4, 序号 0-7, 丢 seq=3")
    gbn = GBN(4, 8, {3}).run()
    sr = SR(4, 8, {3}).run()
    print(f"  GBN 发送序列: {gbn['trace']}")
    print(f"      总计 {gbn['total_sends']} 段——seq3 丢失后 4,5,6 白发,超时回退重传 3,4,5,6")
    print(f"  SR  发送序列: {sr['trace']}")
    print(f"      总计 {sr['total_sends']} 段——接收方缓存了 4,5,6,只补 3 一段")
    print("  要点: TCP = 累积确认(GBN 骨架) + SACK(告诉对端收到了哪些乱序块,SR 精神)")
    print("        + 快速重传(3 个重复 ACK 就动手,不等超时)。")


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
