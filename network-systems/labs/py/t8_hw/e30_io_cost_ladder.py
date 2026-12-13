"""E30 · I/O 成本阶梯与中断/轮询/NAPI 策略
书锚: knowledge/books/15-computer-architecture-2024.md(存储层次与延迟数量级)+ 11-linux-hp-server(中断/NAPI 域)
知识点: T8 硬件视角;数值为数量级教学值(非实测)

机制:程序跑得快慢,先看你等的东西贵不贵:L1 ~1ns、DRAM ~100ns、SSD ~100µs、HDD
~10ms、LAN RTT ~1ms、WAN ~50ms——每差一级就是 10-1000 倍,"优化"常等于把访问挪上
阶梯。收包路径同理:低流量时每包一次中断(3µs 级)不算什么;高流量时中断风暴会吃满
CPU,NAPI 的思路是"先中断一次,然后切轮询攒批"(50µs 处理一批 64 个,摊薄到
~0.78µs/包)——低速省切换、高速省中断,两头都占。

用法: python e30_io_cost_ladder.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 数量级教学值(来源: 书笔记存储层次域;数量级而非精确)
LADDER_NS = {
    "L1": 1, "DRAM": 100, "SSD": 100_000, "HDD": 10_000_000,
    "LAN_RTT": 1_000_000, "WAN_RTT": 50_000_000,
}
INTERRUPT_US = 3.0          # 每包中断成本
POLL_BATCH_US = 50.0        # NAPI 轮询一批的成本
POLL_BATCH_N = 64           # 批大小
NAPI_THRESHOLD_PPS = 50_000  # 高于该速率切轮询(教学阈值)


def per_packet_us(mode: str, rate_pps: int) -> float:
    """每包成本: interrupt 恒 3µs;NAPI 低速同中断, 高速摊批。"""
    if mode == "interrupt":
        return INTERRUPT_US
    if mode == "napi":
        if rate_pps >= NAPI_THRESHOLD_PPS:
            return POLL_BATCH_US / POLL_BATCH_N      # ≈ 0.78µs
        return INTERRUPT_US                          # 低速: 仍走中断
    raise ValueError(mode)


def cpu_fraction(mode: str, rate_pps: int) -> float:
    """1 秒内收 rate_pps 个包占用的 CPU 比例。"""
    return per_packet_us(mode, rate_pps) * rate_pps / 1e6


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    ck("阶梯倍率: DRAM=100×L1, SSD=1000×DRAM, HDD=100×SSD",
       LADDER_NS["DRAM"] // LADDER_NS["L1"] == 100
       and LADDER_NS["SSD"] // LADDER_NS["DRAM"] == 1000
       and LADDER_NS["HDD"] // LADDER_NS["SSD"] == 100)
    ck("一次 WAN RTT ≈ 5×10⁷ 次命中 L1(优化先问: 在等谁?)",
       LADDER_NS["WAN_RTT"] // LADDER_NS["L1"] == 50_000_000)
    ck("低速(10kpps): 中断与 NAPI 同为 3µs/包(NAPI 尚未切轮询)",
       per_packet_us("interrupt", 10_000) == per_packet_us("napi", 10_000) == 3.0)
    ck("高速(100kpps): NAPI 摊批 ≈ 0.781µs/包 < 中断 3µs",
       abs(per_packet_us("napi", 100_000) - 0.78125) < 1e-9
       and per_packet_us("napi", 100_000) < per_packet_us("interrupt", 100_000))
    ck("100kpps CPU 占比: 中断 30% vs NAPI 7.8%",
       abs(cpu_fraction("interrupt", 100_000) - 0.30) < 1e-9
       and abs(cpu_fraction("napi", 100_000) - 0.078125) < 1e-9)
    ck("1Mpps: 中断独占 3 个核(300%), NAPI 78% —— NAPI 是活下来的前提",
       cpu_fraction("interrupt", 1_000_000) == 3.0
       and abs(cpu_fraction("napi", 1_000_000) - 0.78125) < 1e-9)
    ck("未知模式抛 ValueError", _raises(lambda: per_packet_us("magic", 1)))
    return c


def _raises(fn) -> bool:
    try:
        fn()
        return False
    except ValueError:
        return True


def _demo() -> None:
    print("E30 · 成本阶梯(数量级教学值)")
    unit = 1
    for name in ("L1", "DRAM", "SSD", "HDD", "LAN_RTT", "WAN_RTT"):
        ns = LADDER_NS[name]
        bar = "#" * max(1, int(ns).bit_length())
        print(f"  {name:<8} ~{ns:>10,} ns {bar}")
    print()
    print("  收包策略 CPU 占比(1 秒维度):")
    for rate in (1_000, 10_000, 100_000, 1_000_000):
        print(f"    {rate:>9,} pps: 中断 {cpu_fraction('interrupt', rate):6.1%}"
              f"  NAPI {cpu_fraction('napi', rate):6.1%}")
    print("  要点: 优化第一问「在等谁」;高流量下省中断比省任何别的都值钱。")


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
