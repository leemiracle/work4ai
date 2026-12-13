"""E14 · RTO 估计(RFC6298)与 Karn 算法
书锚: knowledge/books/04-tcpip-vol1-protocols.md(RTT 估计与 RTO 计算;审计域:首次 RTO 应为 3R' 非 2R')
知识点: T2 拥塞控制;RFC: 6298(RTO 算法全文), 1122(§4.2.3.1 Karn/退避要求)

机制:SRTT 是 RTT 的指数加权滑动平均(α=7/8),RTTVAR 是波动(β=3/4),RTO =
SRTT + max(G, K·RTTVAR),K=4——放大 4 倍波动,宁可早发不可久等。首样本特殊:
SRTT=R、RTTVAR=R/2,故首次 RTO = 3R。Karn 算法:重传过的段不采样(它的 RTT 分不清
量的是哪次发送),每次重传超时 RTO 指数退避(×2),成功确认后才复位。RTO 有上限 60s
与工程下限(实现常取 1s,本实验取 1.0 并在 docstring 说明)。

用法: python e14_rto_karn.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

K, ALPHA, BETA = 4.0, 0.875, 0.75
RTO_MAX = 60.0


class RTOEstimator:
    def __init__(self, g: float = 0.001, min_rto: float = 1.0):
        self.g = g                    # 时钟粒度
        self.min_rto = min_rto        # 工程下限(Linux TCP_RTO_MIN 类思想)
        self.srtt: float | None = None
        self.rttvar: float | None = None
        self.backoff = 1.0

    def on_sample(self, r: float) -> float:
        """首发段的 RTT 样本(Karn: 重传段不得喂进来)。"""
        if self.srtt is None:
            self.srtt = r
            self.rttvar = r / 2
        else:
            self.rttvar = BETA * self.rttvar + (1 - BETA) * abs(self.srtt - r)
            self.srtt = ALPHA * self.srtt + (1 - ALPHA) * r
        return self.rto()

    def rto(self) -> float:
        assert self.srtt is not None
        v = self.srtt + max(self.g, K * self.rttvar)
        v = max(v, self.min_rto) * self.backoff
        return min(v, RTO_MAX)

    def on_retransmit_timeout(self) -> float:
        """超时: 退避 ×2(RFC6298 §5.7), 直到确认成功。"""
        self.backoff = min(self.backoff * 2, RTO_MAX)
        return self.rto()

    def on_confirm(self) -> None:
        """确认到达: 退避复位。"""
        self.backoff = 1.0


def _close(a: float, b: float) -> bool:
    return abs(a - b) < 1e-9


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    e = RTOEstimator()
    r1 = e.on_sample(1.0)
    ck("首样本 R=1.0: SRTT=1.0 RTTVAR=0.5 → RTO=3.0(=3R, 审计修正过的坑)",
       _close(r1, 3.0) and _close(e.srtt, 1.0) and _close(e.rttvar, 0.5))
    r2 = e.on_sample(1.2)
    ck("第二样本 R=1.2: SRTT=1.025, RTTVAR=0.75×0.5+0.25×|1.0-1.2|=0.425 → RTO=2.725",
       _close(e.srtt, 1.025) and _close(e.rttvar, 0.425) and _close(r2, 2.725))
    r3 = e.on_sample(0.9)
    ck("第三样本 R=0.9: RTTVAR 用旧 SRTT(1.025): 0.31875+0.03125=0.35 → RTO=2.409375",
       _close(e.rttvar, 0.35) and _close(e.srtt, 1.009375) and _close(r3, 2.409375))
    # 小样本被下限截断
    s = RTOEstimator()
    v = s.on_sample(0.05)
    ck("小 RTT 例: 首样本 0.05 → 原始 0.15 被工程下限截为 1.0", _close(v, 1.0))
    # Karn 退避
    e2 = RTOEstimator()
    e2.on_sample(1.0)
    ck("退避序列: 3.0 → 超时6.0 → 超时12.0 → 超时24.0",
       _close(e2.on_retransmit_timeout(), 6.0) and _close(e2.on_retransmit_timeout(), 12.0)
       and _close(e2.on_retransmit_timeout(), 24.0))
    e2.on_confirm()
    ck("确认成功后退避复位: RTO 回 3.0", _close(e2.rto(), 3.0))
    e3 = RTOEstimator()
    e3.on_sample(1.0)
    for _ in range(10):
        e3.on_retransmit_timeout()
    ck("RTO 上限 60s(RFC6298)", _close(e3.rto(), 60.0))
    # Karn 采样排除: 重传段不进 SRTT
    e4 = RTOEstimator()
    e4.on_sample(1.0)                     # 首发
    e4.on_retransmit_timeout()
    # 重传段返回 R=0.4 —— 按 Karn 丢弃, 不调用 on_sample
    e4.on_sample(1.2)                     # 下一个首发段
    ck("Karn: 重传段的 RTT 不进估计(SRTT 仍=1.025)",
       _close(e4.srtt, 1.025))
    return c


def _demo() -> None:
    print("E14 · 三个样本走一遍 RFC6298")
    e = RTOEstimator()
    for r in (1.0, 1.2, 0.9, 1.1, 1.3):
        rto = e.on_sample(r)
        print(f"  R={r:.1f}  SRTT={e.srtt:.4f}  RTTVAR={e.rttvar:.4f}  RTO={rto:.3f}")
    print("  要点: RTO 随波动放大(K=4); 首样本 RTO=3R;")
    print("        重传的段不采样(Karn), 否则歧义 RTT 会拉低估计造成恶性循环。")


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
