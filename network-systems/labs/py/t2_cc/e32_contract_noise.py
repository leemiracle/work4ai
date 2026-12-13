"""E32 · 契约误差放大数值实验:速率型契约 vs 分数契约(FRCC)的噪声敏感度
书锚: knowledge/frontier/papers/frcc-nsdi26.md(实验扩展设计 e16(labs 编号 e32)) + topics/T2 拥塞控制
知识点: T2 拥塞控制;论文: FRCC(NSDI'26)Fig.4 的桌面复现——契约理论透镜

机制:拥塞控制契约 = "可观测信号 → 目标速率"的映射。固定绝对噪声 Δ 打在信号上时:
- 速率型契约(Vegas r=α/d / Swift r=(c/d)² / Reno r=c/√l)的均衡信号 d*(C) 随容量 C
  增大而缩小(高容量→低排队→信号弱),乘性推断误差 E=Δ/(d*+Δ) → 1,即固定噪声在高
  容量下足以把流压到饿死边缘(Arun&Alizadeh 饿死定理的数值影子);
- FRCC 分数契约(流数 NT=d/θ)的均衡排队 d*=θ·NT 只随流数增长、与 C 无关——同样
  的噪声只造成加性误差 Δ/θ,容量再大也不放大。

金标准(手算+实测校准, N=4, Δ=1ms, Vegas α=20, Swift c=5, Reno c=20/ε=0.1, FRCC θ=5ms):
  Vegas  E: C=10→0.1111, 100→0.5556, 1000→0.9259(单调上升,逼近 1)
  Swift  E: C=10→0.2403, 100→0.5000, 1000→0.7598
  Reno   E: C=10→0.0153, 100→0.5076, 1000→0.9435(丢包信号 ∝1/C², 缩得最快)
  FRCC   E: 恒 = 1/(20+1) = 0.047619(与 C 完全无关)
  〔实测纠正手算 1 处: Reno l*(100)=0.032 而非 0.32——金标准先行纪律的战果〕

用法: python e32_contract_noise.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

N_FLOWS = 4          # 对称流数
VEGAS_ALPHA = 20.0   # Mbps·ms  → 均衡排队 d* = α·N/C
SWIFT_C = 5.0        # Mbps^0.5·ms → d* = c·√(N/C)
RENO_C = 20.0        # 均衡丢包 l* = c·N²/C²(C=10/100/1000 → 3.2/0.32/0.032)
RENO_EPS = 0.1       # 丢包信号的绝对噪声
FRCC_THETA = 5.0     # ms/流 → 均衡排队 d* = θ·N(与 C 无关)


def vegas_error(c_mbps: float, delta_ms: float, n: int = N_FLOWS,
                alpha: float = VEGAS_ALPHA) -> float:
    """Vegas 契约 r=α/d:均衡 d*=αN/C,噪声 Δ 后速率乘性误差 Δ/(d*+Δ)。"""
    d_star = alpha * n / c_mbps
    return delta_ms / (d_star + delta_ms)


def swift_error(c_mbps: float, delta_ms: float, n: int = N_FLOWS,
                c: float = SWIFT_C) -> float:
    """Swift 契约 r=(c/d)²:均衡 d*=c·√(N/C),误差同型。"""
    d_star = c * (n / c_mbps) ** 0.5
    return delta_ms / (d_star + delta_ms)


def reno_error(c_mbps: float, eps: float = RENO_EPS, n: int = N_FLOWS,
               c: float = RENO_C) -> float:
    """Reno 契约 r=c/√l:均衡丢包 l*=cN²/C²,噪声 ε 后 E=1-√(l*/(l*+ε))。"""
    l_star = c * n * n / (c_mbps * c_mbps)
    return 1.0 - (l_star / (l_star + eps)) ** 0.5


def frcc_error(delta_ms: float, n: int = N_FLOWS,
               theta: float = FRCC_THETA) -> float:
    """FRCC 分数契约 NT=d/θ:均衡 d*=θN 与 C 无关 → 误差恒为 Δ/(θN+Δ)。"""
    d_star = theta * n
    return delta_ms / (d_star + delta_ms)


def sweep(delta_ms: float = 1.0, capacities=None) -> dict:
    """输出四类契约随容量 C 的速率推断乘性误差表。"""
    caps = capacities or [10.0, 100.0, 1000.0]
    return {
        "C": caps,
        "vegas": [vegas_error(c, delta_ms) for c in caps],
        "swift": [swift_error(c, delta_ms) for c in caps],
        "reno": [reno_error(c) for c in caps],
        "frcc": [frcc_error(delta_ms) for _ in caps],
    }


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    def close(a: float, b: float, tol: float = 1e-4) -> bool:
        return abs(a - b) <= tol

    # 金标准: Vegas (手算 0.1111/0.5556/0.9259)
    ck("Vegas 金标准: E(10)=1/9, E(100)=1/1.8, E(1000)=1/1.08",
       close(vegas_error(10.0, 1.0), 1 / 9)
       and close(vegas_error(100.0, 1.0), 5 / 9)
       and close(vegas_error(1000.0, 1.0), 1 / 1.08))
    # 金标准: Swift (d*=10/√C → E(100)=1/(1+1)=0.5 精确)
    ck("Swift 金标准: E(100)=0.5 精确; E(10)≈0.2403; E(1000)≈0.7598",
       close(swift_error(100.0, 1.0), 0.5)
       and close(swift_error(10.0, 1.0), 1 / (1 + 10 / 3.16227766))
       and close(swift_error(1000.0, 1.0), 1 / (1 + 10 / 31.6227766)))
    # 金标准: Reno (l*=3.2/0.032/0.00032, ε=0.1)
    ck("Reno 金标准: E(10)≈0.0153, E(100)≈0.5076, E(1000)≈0.9435",
       close(reno_error(10.0), 1 - (3.2 / 3.3) ** 0.5, 1e-3)
       and close(reno_error(100.0), 1 - (0.032 / 0.132) ** 0.5, 1e-3)
       and close(reno_error(1000.0), 1 - (0.00032 / 0.10032) ** 0.5, 1e-3))
    # 金标准: FRCC 恒等 (θN=20ms, Δ=1 → 1/21)
    ck("FRCC 金标准: E = 1/21 ≈ 0.047619 且逐点完全相等",
       close(frcc_error(1.0), 1 / 21)
       and frcc_error(1.0) == frcc_error(1.0)  # 纯函数确定性
       and all(frcc_error(1.0) == frcc_error(1.0) for _ in range(3)))
    # H1 主判据: 速率契约误差随 C 单调上升; FRCC 与 C 无关
    for fn, name in ((vegas_error, "Vegas"), (swift_error, "Swift"),
                     (reno_error, "Reno")):
        if name == "Reno":
            es = [fn(x) for x in (10.0, 100.0, 1000.0)]
        else:
            es = [fn(x, 1.0) for x in (10.0, 100.0, 1000.0)]
        ck(f"H1({name}): 误差随 C 单调上升", es[0] < es[1] < es[2])
    tbl = sweep(1.0)
    ck("H1(FRCC): 三个容量点误差逐位相同(容量不进误差式)",
       tbl["frcc"][0] == tbl["frcc"][1] == tbl["frcc"][2])
    # 高容量区分度: Vegas 在 C=1000 已近饿死, FRCC 仍 <5%
    ck("C=1000 处分化: Vegas E>0.9 而 FRCC E<0.05",
       vegas_error(1000.0, 1.0) > 0.9 and frcc_error(1.0) < 0.05)
    # 噪声扫描: Δ∈{1,5,10}ms 下 FRCC 误差仍限于加性包络
    ck("噪声扫描 Δ∈{1,5,10}: FRCC 误差 = Δ/(20+Δ) 恒等式",
       all(close(frcc_error(d), d / (20.0 + d)) for d in (1.0, 5.0, 10.0)))
    ck("噪声扫描 Δ=10: Vegas 在 C=100 已达 0.926(噪声×10 → 饿死前移一个量级)",
       close(vegas_error(100.0, 10.0), 10 / 10.8, 1e-3)
       and vegas_error(100.0, 10.0) > 0.92)
    return c


def _demo() -> None:
    print("E32 · 契约误差放大: 速率推断乘性误差 E vs 容量 C (N=4, Δ=1ms)")
    for delta in (1.0, 5.0, 10.0):
        tbl = sweep(delta)
        print(f"\n  Δ = {delta:g} ms")
        print("  C(Mbps)   Vegas    Swift    Reno     FRCC")
        for i, cap in enumerate(tbl["C"]):
            print(f"  {cap:>7.0f}  {tbl['vegas'][i]:7.4f}  {tbl['swift'][i]:7.4f}"
                  f"  {tbl['reno'][i]:7.4f}  {tbl['frcc'][i]:7.4f}")
    print("\n  读法: 速率契约三列随 C 一路走高(均衡信号被容量稀释);"
          " FRCC 列三行全等——契约读的是流数,不是速率。")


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
