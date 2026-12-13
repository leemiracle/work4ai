"""E33 · FRCC-lite 离散仿真:分数契约在对抗性 jitter 下的吞吐比(与速率契约/AIMD 对照)
书锚: knowledge/frontier/papers/frcc-nsdi26.md(实验扩展设计 e17(labs 编号 e33)) + e13(RTT 级模型范式)
知识点: T2 拥塞控制;论文: FRCC(NSDI'26)Fig.1/2 的桌面复现

机制:dumbbell 链路上挂一个非确定 jitter box——对 1 号流的测量排队时延最多加 D ms
(取最坏情形恒 +D,即 Arun&Alizadeh 对手模型)。三个控制器同台:
- Vegas-lite(速率契约 r·d=α):均衡排队 q*≈αN/C 随容量缩小 → 流 1 的可推速率
  α/(q*+D) 趋于常数,而公平份额随 C 线性增长 → 吞吐比随 C 增长(饿死趋势);
- FRCC-lite(分数契约 NT=d/θ, clamp [1,Kmax=20], r=ĉ/NT̂):均衡 q* 解
  (N-1)θ/q + θ/(q+D)=1,与 C 无关 → 吞吐比恒定有界(流体解 N=4/θ=5/D=2:
  q*=19.536, 比值=21.536/19.536=1.102);
- AIMD(丢包契约):jitter 只打时延不打丢包 → 不受影响(负结果:该对手模型
  打不中丢包契约,饿死定理对 AIMD 需换 ACK 乱序模型——范围注记,非缺陷)。

金标准(流体解手算, N=4, α=5, θ=5ms, D=2ms, G=4ms/步, 平滑 0.9/0.1):
  Vegas-lite 比值: C=10 → ≈2.0×, C=100 → ≈10×, C=1000 → ≈100×(随 C 增长)
  FRCC-lite 比值: 恒 ≈1.10×,与 C 无关(判 |r(1000)/r(100)−1|<0.1)
  AIMD 比值: <1.2(时延 jitter 打不中丢包契约)
  Kmax 不公平模式: D=500ms → NT̂₁ 被 clamp 到 20 → 比值≈NT̂₁/NT̂_其余=20/4=5×

用法: python e33_frcc_lite.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

N = 4            # 流数
ALPHA = 5.0      # Vegas-lite 目标(Mbps·ms): r·d = α
THETA = 5.0      # FRCC-lite 每流排队量子(ms)
KMAX = 20        # FRCC-lite 流数估计 clamp 上限(论文附录 E)
GAIN = 4.0       # 排队积分器增益(ms/步, 按 Σr/C−1 积分)
SMOOTH = 0.1     # 速率平滑系数: r ← (1−s)·r + s·目标
STEPS = 3000     # 总步数
WINDOW = 1000    # 末段测量窗


class Dumbbell:
    """单瓶颈:排队时延按过载比积分,对 1 号流的测量值恒加 D(最坏 jitter box)。"""

    def __init__(self, cap: float, jitter_ms: float):
        self.cap, self.jitter = cap, jitter_ms
        self.q = 1.0                      # 初始排队(ms)

    def step(self, rates: list[float]) -> list[float]:
        overload = sum(rates) / self.cap - 1.0
        self.q = max(0.0, self.q + GAIN * overload)
        # 各流观测到的排队: 1 号流被 jitter box 污染
        return [self.q + self.jitter if i == 0 else self.q
                for i in range(len(rates))]


def run_vegas_lite(cap: float, jitter_ms: float) -> list[float]:
    """Vegas-lite: r·d < α 则增速,否则减速(每步 ±2%)。返回末窗平均速率。"""
    link = Dumbbell(cap, jitter_ms)
    rates = [cap / N] * N
    acc = [0.0] * N
    eps = 0.02
    for t in range(STEPS):
        ds = link.step(rates)
        for i in range(N):
            rates[i] *= (1 + eps) if rates[i] * ds[i] < ALPHA else (1 - eps)
            rates[i] = max(rates[i], 1e-3)
            if t >= STEPS - WINDOW:
                acc[i] += rates[i]
    return [a / WINDOW for a in acc]


def run_frcc_lite(cap: float, jitter_ms: float) -> list[float]:
    """FRCC-lite: NT̂=clamp(d/θ,1,Kmax), r 平滑趋近 ĉ/NT̂(探测理想 ĉ=C)。"""
    link = Dumbbell(cap, jitter_ms)
    rates = [cap / N] * N
    acc = [0.0] * N
    for t in range(STEPS):
        ds = link.step(rates)
        for i in range(N):
            nt = min(max(ds[i] / THETA, 1.0), float(KMAX))
            rates[i] = (1 - SMOOTH) * rates[i] + SMOOTH * (cap / nt)
            if t >= STEPS - WINDOW:
                acc[i] += rates[i]
    return [a / WINDOW for a in acc]


def run_aimd(cap: float, jitter_ms: float) -> list[float]:
    """AIMD(丢包契约): Σr>C 同步 MD ×0.5,否则各 +1 Mbps;不看时延。"""
    link = Dumbbell(cap, jitter_ms)
    rates = [1.0] * N
    acc = [0.0] * N
    for t in range(STEPS):
        link.step(rates)                  # 时延照常演化但控制器不读它
        if sum(rates) > cap:
            rates = [r * 0.5 for r in rates]
        else:
            rates = [r + 1.0 for r in rates]
        if t >= STEPS - WINDOW:
            for i in range(N):
                acc[i] += rates[i]
    return [a / WINDOW for a in acc]


def ratio(rates: list[float]) -> float:
    """吞吐比 = 最大/最小(1 号流为被压制方时即 max/min)。"""
    return max(rates) / min(rates)


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    # H2 主判据 ①: Vegas-lite 吞吐比随容量增长(饿死趋势)
    v10 = run_vegas_lite(10.0, 2.0)
    v1000 = run_vegas_lite(1000.0, 2.0)
    rv10, rv1000 = ratio(v10), ratio(v1000)
    ck(f"Vegas-lite 比值随 C 增长: r(10)={rv10:.2f} → r(1000)={rv1000:.2f}, 增幅>5×",
       rv1000 > 5 * rv10)
    ck("Vegas-lite 流 1 份额被容量稀释: share(1000) < 0.4×share(10)",
       v1000[0] / sum(v1000) < 0.4 * v10[0] / sum(v10))

    # H2 主判据 ②: FRCC-lite 比值与容量无关且有界(流体解 1.10)
    f10 = run_frcc_lite(10.0, 2.0)
    f100 = run_frcc_lite(100.0, 2.0)
    f1000 = run_frcc_lite(1000.0, 2.0)
    rf10, rf100, rf1000 = ratio(f10), ratio(f100), ratio(f1000)
    ck(f"FRCC-lite 比值恒有界: r(10)={rf10:.3f}, r(100)={rf100:.3f}, "
       f"r(1000)={rf1000:.3f} 全部 ∈[1.0,1.3](流体解 1.102)",
       all(1.0 <= r <= 1.3 for r in (rf10, rf100, rf1000)))
    ck("FRCC-lite 与 C 无关: |r(1000)/r(10) − 1| < 0.1",
       abs(rf1000 / rf10 - 1.0) < 0.1)
    ck("FRCC-lite 远低于论文 6.6× 理论界(2 流最坏界, 4 流更松)",
       rf1000 < 6.6)
    ck("C=1000 分化: Vegas-lite 比值 ≫ FRCC-lite 比值(饿死 vs 有界)",
       rv1000 > 10 * rf1000)

    # H2 主判据 ③: AIMD 不受时延 jitter 影响(负结果: 模型范围注记)
    a10 = run_aimd(10.0, 2.0)
    a1000 = run_aimd(1000.0, 2.0)
    ck(f"AIMD(丢包契约)对时延 jitter 免疫: r(10)={ratio(a10):.3f}, "
       f"r(1000)={ratio(a1000):.3f} 均 <1.2",
       ratio(a10) < 1.2 and ratio(a1000) < 1.2)

    # H2 主判据 ④: Kmax clamp 的不公平模式(D 大到把 NT̂ 顶到上限)
    fbig = run_frcc_lite(100.0, 500.0)
    rbig = ratio(fbig)
    ck(f"Kmax 不公平模式: D=500ms → 比值≈{rbig:.2f} ∈[3.5,6.5]"
       "(NT̂₁ 被 clamp 到 20, 与其余流 NT̂=4 之比=5)",
       3.5 <= rbig <= 6.5)

    # 无 jitter 对照: 三控制器公平(模型自检, 排除实现性偏置)
    v0 = run_vegas_lite(100.0, 0.0)
    f0 = run_frcc_lite(100.0, 0.0)
    ck(f"无 jitter 对照: Vegas-lite 与 FRCC-lite 均近似公平"
       f"(r={ratio(v0):.3f}/{ratio(f0):.3f} <1.1)——不公平来自 jitter 而非实现",
       ratio(v0) < 1.1 and ratio(f0) < 1.1)
    return c


def _demo() -> None:
    print("E33 · FRCC-lite vs Vegas-lite vs AIMD · 吞吐比 vs 容量 (N=4, D=2ms)")
    print("  C(Mbps) | Vegas-lite      FRCC-lite       AIMD")
    print("          | 比值    流1份额  比值    流1份额  比值")
    for cap in (10.0, 100.0, 1000.0):
        v, f, a = (run_vegas_lite(cap, 2.0), run_frcc_lite(cap, 2.0),
                   run_aimd(cap, 2.0))
        sv = v[0] / sum(v)
        sf = f[0] / sum(f)
        print(f"  {cap:>7.0f} | {ratio(v):6.2f}  {sv:6.1%}   "
              f"{ratio(f):6.3f}  {sf:6.1%}   {ratio(a):6.3f}")
    print("\n  Kmax 模式: D=500ms 时 FRCC-lite 比值 =",
          f"{ratio(run_frcc_lite(100.0, 500.0)):.2f}(NT̂₁ clamp 到 20)")
    print("  读法: 速率契约的比值列随 C 一路恶化;分数契约列恒 ≈1.1;"
          " AIMD 列不动——时延 jitter 这个对手只打时延契约。")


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
