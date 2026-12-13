"""E11 · TIME_WAIT 语义与 2MSL(RFC793)
书锚: knowledge/books/07-unp-vol1-sockets.md(TIME_WAIT 与端口重用陷阱域;审计修正过:TIME_WAIT 重发的是 ACK 非 FIN+ACK)
知识点: T1 TCP 连接管理;RFC: 793(§3.9 TIME_WAIT 定义), 1122(§4.2.2.13 等)

机制:主动关闭方进入 TIME_WAIT,停留 2×MSL。三个使命:①让最后的 ACK 能重传——对端
没收到 ACK 会重发 FIN,我必须还能应答;②让本连接的旧重复分_segment在网络中自然死亡,
不污染使用相同四元组的新连接;③给对端留出"收到 ACK"的时间。本实验用缩放时钟(MSL=30
时间单位)演示:重传 FIN 会再次触发 ACK、迟到分段被静默丢弃、2MSL 到期必然释放。

用法: python e11_timewait.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MSL = 30                  # 缩放: 1 MSL = 30 时间单位(ms 级仿真)
TWO_MSL = 2 * MSL


class TimeWaitSim:
    def __init__(self):
        self.state = "TIME_WAIT"
        self.remaining = TWO_MSL
        self.ack_sent = 0
        self.dropped_old = 0
        self.acks = []                        # (时刻, 原因)

    def tick(self, dt: int) -> None:
        self.remaining = max(0, self.remaining - dt)
        if self.remaining == 0 and self.state == "TIME_WAIT":
            self.state = "CLOSED"
            self.closed_at = TWO_MSL

    def on_fin(self, t: int) -> None:
        """2MSL 内收到重传 FIN → 重发 ACK(计时器不重置,Linux 行为;RFC793 未强制)。"""
        if self.state == "TIME_WAIT":
            self.ack_sent += 1
            self.acks.append((t, "重传FIN→重发ACK"))

    def on_old_segment(self) -> None:
        """迟到旧分段: 静默丢弃,不上交应用,不换状态。"""
        if self.state == "TIME_WAIT":
            self.dropped_old += 1


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    s = TimeWaitSim()
    ck("初始: 2MSL = 2×30 = 60 单位", s.remaining == 60)
    s.tick(10)
    s.on_fin(10)
    ck("t=10 收重传 FIN: 重发 ACK 且仍 TIME_WAIT",
       s.ack_sent == 1 and s.state == "TIME_WAIT")
    ck("计时器不因重传 FIN 重置(剩 50,非 60)", s.remaining == 50)
    s.on_old_segment()
    ck("迟到旧分段: 静默丢弃, 状态不变", s.dropped_old == 1 and s.state == "TIME_WAIT")
    s.tick(50)
    ck("2MSL 到期(t=60): 释放为 CLOSED", s.state == "CLOSED")
    ck("到期后 FIN 不再应答(连接已释放)", (s.on_fin(61), s.ack_sent == 1)[1])
    leaks = 0
    for _ in range(1000):
        m = TimeWaitSim()
        m.tick(TWO_MSL)
        leaks += (m.state != "CLOSED")
    ck("老化统计: 1000 次关闭全部按期释放, 0 泄漏", leaks == 0)
    ck("重传 ACK 次数可累计: 3 次 FIN → 3 次 ACK",
       (lambda m: (m.on_fin(5), m.on_fin(15), m.on_fin(25), m.ack_sent)[3]
       )(TimeWaitSim()) == 3)
    return c


def _demo() -> None:
    print("E11 · TIME_WAIT 的 60 个时间单位里发生了什么(MSL=30)")
    s = TimeWaitSim()
    for t in range(0, 70, 10):
        ev = ""
        if t == 20:
            s.on_fin(t)
            ev = "对端重传 FIN → 我方重发 ACK"
        if t == 30:
            s.on_old_segment()
            ev = "旧重复分段到达 → 静默丢弃"
        s.tick(10)
        print(f"  t={t:3d}  剩余 {s.remaining:3d}  状态 {s.state:<10} {ev}")
    print("  要点: 最后的 ACK 没有对端确认兜底——只能靠 TIME_WAIT 里重发;")
    print("        2MSL = ACK 到对端(1 MSL)+ 旧分段死亡(1 MSL)。")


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
