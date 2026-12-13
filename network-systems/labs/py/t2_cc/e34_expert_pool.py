"""E34 · 专家池规模的探索-利用拐点:Mutant 倒 U 的机制分解(含负结果)
书锚: knowledge/frontier/papers/mutant-nsdi25.md(实验扩展设计 E-MU1) + topics/T2
知识点: T2 拥塞控制;论文: Mutant(NSDI'25)Fig.8——k=6 峰 70.65%, k=11 跌 43.42%

机制:MUTANT 用在线 RL 在 k 个内核 CC 协议间"变形"。池扩大的两个反向力:
- 覆盖收益(升):6 类场景各有最适协议,oracle 性能随 k 凹增长,k≈6(场景数)后饱和;
- 估计损失(降):固定预算 T 下每(协议×场景)格样本 ∝ T/k,噪声下 Q 估计变糙,
  生态位间隙小到噪声量级时错选开始出现。

本实验的双机制分解结论(H9 修订版,负结果入账):
- 清晰生态位(主场间隙 0.30 ≫ 噪声):性能呈"平台型弱 U"——升到 k≈5 盖满生态位
  后**近乎免费**(perf(11) ≥ 0.95·峰)。论文的剧烈倒 U(−39%)**不能**由
  "覆盖收益×估计损失"两力独立复现;
- 模糊生态位(主场间隙 0.06 ≈ 噪声量级):反噬出现且可见(perf(11) < 峰),但幅度
  温和(<10%)——剧烈倒 U 需要模型外机制(切换瞬态/非平稳 trace/有害专家组合),
  记为模型边界,与 Mutant 笔记批判第 1 条(切换瞬态未量化)互为印证。

模型(种子化确定性):11 协议 × 6 场景,协议 i 在 (i mod 6) 有主场加成;场景均匀
抽取,ε-greedy(ε=0.15) 按(协议,场景)格 Q 增量均值选择,乐观初始化 Q0=1.0,
奖励噪声 σ=0.12,T=800,测末 300 轮。oracle 对照用真值 Q(完美估计)。

用法: python e34_expert_pool.py --demo | --verify
"""
import random
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

N_SCEN = 6          # 场景数(Mutant Fig.1 六场景族)
POOL = 11           # 协议池(论文 11 个内核 CC)
BASE_LOW, BASE_HIGH = 0.30, 0.70   # 非主场得分区间
EPS = 0.15          # ε-greedy 探索率
Q_INIT = 1.0        # 乐观初始化(没试够的协议显得好)
NOISE = 0.12        # 奖励高斯噪声(测量粗糙度)
T_ROUNDS = 800      # 学习预算(样本/格 ∝ T/k)
MEASURE = 300       # 末段测量窗
SEED = 20261031
GAP_CLEAR = 0.30    # 清晰生态位: 间隙 ≫ 噪声
GAP_BLURRY = 0.06   # 模糊生态位: 间隙 ≈ 噪声量级


def build_scores(rng: random.Random, home_bonus: float) -> list[list[float]]:
    """score[协议][场景]:主场加成 + 种子化底分(确定性)。"""
    scores = []
    for p in range(POOL):
        row = []
        for s in range(N_SCEN):
            v = rng.uniform(BASE_LOW, BASE_HIGH)
            if s == p % N_SCEN:
                v += home_bonus
            row.append(min(v, 1.0))
        scores.append(row)
    return scores


def run(scores: list[list[float]], team: list[int], oracle: bool = False,
        rng: random.Random | None = None) -> float:
    """固定预算下 ε-greedy 团队表现;oracle=True 时按真值选(完美估计对照)。"""
    rng = rng or random.Random(SEED)
    q = [[Q_INIT] * N_SCEN for _ in team]        # Q[成员][场景]
    cnt = [[0] * N_SCEN for _ in team]
    reward_window = 0.0
    for t in range(T_ROUNDS):
        s = rng.randrange(N_SCEN)
        if oracle:
            pick = max(range(len(team)), key=lambda m: scores[team[m]][s])
        elif rng.random() < EPS:
            pick = rng.randrange(len(team))
        else:
            pick = max(range(len(team)), key=lambda m: q[m][s])
        r = min(1.0, max(0.0, scores[team[pick]][s] + rng.gauss(0, NOISE)))
        cnt[pick][s] += 1
        q[pick][s] += (r - q[pick][s]) / cnt[pick][s]   # 增量均值
        if t >= T_ROUNDS - MEASURE:
            reward_window += r
    return reward_window / MEASURE


def niche_team(scores: list[list[float]], k: int) -> list[int]:
    """生态位选队:每场景取主场协议,补满到 k(近似 MPTS 的覆盖逻辑)。"""
    team, seen = [], set()
    for s in range(N_SCEN):
        p = max(range(POOL), key=lambda p: scores[p][s])
        if p not in seen:
            team.append(p)
            seen.add(p)
    for p in range(POOL):
        if len(team) >= k:
            break
        if p not in seen:
            team.append(p)
            seen.add(p)
    return team[:k]


def perf_curve(scores: list[list[float]], ks=(2, 4, 5, 6, 8, POOL),
               oracle: bool = False) -> list[float]:
    return [run(scores, niche_team(scores, k), oracle, random.Random(SEED))
            for k in ks]


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    ks = (2, 4, 5, 6, 8, POOL)
    clear = build_scores(random.Random(SEED), GAP_CLEAR)
    blurry = build_scores(random.Random(SEED), GAP_BLURRY)

    # ① 覆盖收益: 清晰机制可学出;模糊机制结构增益存在但学不出来(被噪声淹没)
    pc = perf_curve(clear, ks)
    pb = perf_curve(blurry, ks)
    ob = perf_curve(blurry, ks, oracle=True)
    ck(f"覆盖收益(清晰): perf(6)={pc[3]:.3f} > perf(2)={pc[0]:.3f}",
       pc[3] > pc[0])
    ck(f"覆盖收益(模糊): oracle 有增益({ob[0]:.3f}→{ob[3]:.3f})但学习版实现不了"
       f"(perf {pb[0]:.3f}→{pb[3]:.3f}, 增益 < 估计损失)——结构收益被噪声淹没",
       ob[3] > ob[0] + 0.01 and pb[3] < ob[3] - 0.02)

    # ② 峰位: 两机制峰均落在 k∈{4,5,6}(生态位覆盖区)
    for name, perf in (("清晰", pc), ("模糊", pb)):
        peak_i = max(range(len(ks)), key=lambda i: perf[i])
        ck(f"峰位({name}): k={ks[peak_i]} ∈{{4,5,6}}", ks[peak_i] in (4, 5, 6))

    # ③ 负结果核心(清晰): 大池近乎免费——perf(11) ≥ 0.95×峰
    peak_c = max(pc)
    ck(f"负结果(清晰生态位): perf(11)={pc[-1]:.3f} ≥ 0.95×峰{peak_c:.3f}"
       "——剧烈倒 U 不可由两力独立复现", pc[-1] >= 0.95 * peak_c)

    # ④ 模糊机制: 反噬出现且温和(<10%)——边界入账
    peak_b = max(pb)
    ck(f"反噬可见(模糊): perf(11)={pb[-1]:.3f} < 峰{peak_b:.3f}(间隙≈噪声时错选出现)",
       pb[-1] < peak_b)
    ck(f"反噬幅度温和(模糊): 跌幅 {(1-pb[-1]/peak_b):.1%} < 10%——"
       "剧烈倒 U(论文 −39%)需模型外机制(切换瞬态/非平稳), 记模型边界",
       (1 - pb[-1] / peak_b) < 0.10)

    # ⑤ oracle 归因: 完美估计下单调不降(两机制)——下降来自估计损失而非池有害
    for name, sc in (("清晰", clear), ("模糊", blurry)):
        op = perf_curve(sc, ks, oracle=True)
        mono = all(op[i] <= op[i + 1] + 1e-9 for i in range(len(op) - 1))
        ck(f"oracle 归因({name}): 完美估计单调不降", mono)

    # ⑥ 确定性: 同种子重跑逐位一致
    ck("确定性: 同种子两次曲线完全一致", perf_curve(clear, ks) == pc)
    return c


def _demo() -> None:
    ks = (2, 4, 5, 6, 8, POOL)
    print("E34 · 专家池规模 k vs 团队性能 (ε=0.15, σ=0.12, T=800, 乐观初始化)")
    for name, gap in (("清晰生态位(间隙0.30)", GAP_CLEAR),
                      ("模糊生态位(间隙0.06)", GAP_BLURRY)):
        sc = build_scores(random.Random(SEED), gap)
        perf = perf_curve(sc, ks)
        operf = perf_curve(sc, ks, oracle=True)
        print(f"\n  {name}")
        print("  k      学习版    oracle   估计损失")
        for i, k in enumerate(ks):
            print(f"  {k:>2}   {perf[i]:7.4f}  {operf[i]:7.4f}   "
                  f"{operf[i]-perf[i]:6.4f}")
    print("\n  读法: 两机制都呈'升-平台'型;模糊机制平台略降(估计损失咬人)但幅度 <10%"
          "——论文的剧烈倒 U 需切换瞬态/非平稳等模型外机制(见笔记批判第 1 条)。")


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
