"""E15 · bufferbloat:缓冲区越大,排队时延越长,吞吐不变
书锚: knowledge/books/04-tcpip-vol1-protocols.md(队列管理与 AQM 域;Kleinrock 排队直觉)
知识点: T2 拥塞控制;对齐 labs/RUN-LOG.md 用户态变体(512KB vs 64KB 实测 1037ms vs 124ms)

机制:链路容量 C(字节/秒)前的缓冲队列 B(字节)在饱和时总是满的——多出来的缓冲不
提高吞吐(吞吐早已被 C 封顶),只把时延抬高 B/C。这就是 bufferbloat:路由器内存越做
越大,TCP 又偏偏把任何缓冲填满(丢包才退让),结果是 RTT 从毫秒级膨胀到秒级,交互
流量在队列里排队等死。解法不在"更大缓冲"而在主动队列管理(AQM,如 CoDel/FQ)。

用法: python e15_bufferbloat.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CAP_BPS = 8_000_000          # 8 Mbps = 1 MB/s
RTT0_MS = 20.0


def effective_rtt(buffer_bytes: int, capacity_bps: int = CAP_BPS,
                  rtt0_ms: float = RTT0_MS) -> float:
    """饱和流的往返时延: 传播 RTT + 排队时延(满队列 B 字节按 C 排空)。"""
    drain_ms = buffer_bytes * 8 / capacity_bps * 1000
    return rtt0_ms + drain_ms


def throughput(source_bps: int, capacity_bps: int = CAP_BPS) -> int:
    """吞吐 = min(源速率, 容量)——与 B 无关。"""
    return min(source_bps, capacity_bps)


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    ck("B=512KB(=512000B), C=8Mbps: 有效 RTT = 20 + 512 = 532ms",
       abs(effective_rtt(512_000) - 532.0) < 1e-9)
    ck("B=64KB: 有效 RTT = 84ms(比例 6.33×, 与 RUN-LOG 实测 1037/124≈8.4× 同趋势)",
       abs(effective_rtt(64_000) - 84.0) < 1e-9)
    ck("吞吐与缓冲无关: min(源, C) 恒等于 C(源超发时)",
       throughput(10_000_000) == 8_000_000 and throughput(4_000_000) == 4_000_000)
    sizes = [16, 64, 256, 512, 1024]
    rtts = [effective_rtt(k * 1000) for k in sizes]
    ck("单调性: B 越大 RTT 严格越大", all(a < b for a, b in zip(rtts, rtts[1:])))
    ck("外推: 8MB 缓冲 → RTT 超 8 秒(交互已死)",
       effective_rtt(8_000_000) > 8000)
    zero = effective_rtt(0)
    ck("B=0 基线: RTT 即传播时延 20ms", abs(zero - 20.0) < 1e-9)
    return c


def _demo() -> None:
    print("E15 · 缓冲扫描(C=8Mbps, RTT0=20ms, 源 10Mbps 恒超发;KB=1000B 十进制)")
    print("  buffer_bytes, rtt_ms, throughput_bps")
    for k in (16, 64, 256, 512, 1024, 4096, 8192):
        b = k * 1000
        print(f"  {b}, {effective_rtt(b):.0f}, {throughput(10_000_000)}")
    print("  要点: 吞吐一行不变;RTT 随 B 线性涨。TCP 把队列填满才退让,")
    print("        所以「加缓冲」买到的是延迟, 不是带宽——治它要 AQM(FQ-CoDel)。")
    print("  (与 labs/scripts/t2-userspace-netem.py 用户态实测同模型;实测值含协议开销与非稳态)")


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
