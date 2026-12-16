#!/usr/bin/env python3
"""E7 - 上下文污染传播模拟：直接堆积 / 滑窗截断 / 子代理隔离（完美/有损）

讲透Context 第 07 章。纯本地模拟，无 LLM：
- "注意力"建模为 词面检索 + 末次命中偏置（recency）+ 稀释噪声——刻意的简化，
  只用于展示污染传播的【数量关系】，不是真实注意力的替代品。
- 每轮产生 ~320 token 的原始观测（40 行日志），其中 1 行是 needle（本轮关键事实），
  随机概率出现 1 行指向其他轮 setting 的交叉引用行（干扰）。
- 四策略同场跑 20 轮，每轮结束对全部已发生轮的 needle 各问一题。

跑法：python3 e7_pollution_propagation.py [seeds]
"""
import random
import sys

N_ROUNDS = 20
N_LINES = 40
CROSSREF_P = 0.5        # 每条观测携带一条跨轮交叉引用行的概率
EXTRACT_P = 0.8         # 有损子代理的 needle 提取成功率
TRUNC_KEEP = 6          # 滑窗截断保留的观测条数
NOISE_A, NOISE_B = 0.002, 0.30    # 稀释噪声：p = min(NOISE_B, NOISE_A * 块数)
SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 50

FILLER = ("kernel warn latency rpc retry queue cache miss gpu sync fault timer "
          "thread mutex alloc free drop packet jitter".split())


def make_observation(rnd, i):
    """返回该轮的日志行列表；needle 行含 value-i（唯一正确答案载体）。"""
    lines = []
    for _ in range(N_LINES):
        if rnd.random() < 0.5:
            lines.append(rnd.sample(FILLER, 6))
        else:
            lines.append(f"setting-{i} status nominal flags set".split()
                         if rnd.random() < 0.08 else rnd.sample(FILLER, 6))
    needle_at = rnd.randrange(N_LINES)
    lines[needle_at] = f"setting-{i} was changed to value-{i}".split()
    if rnd.random() < CROSSREF_P:
        k = rnd.choice([x for x in range(N_ROUNDS) if x != i])
        pos = rnd.choice([j for j in range(N_LINES) if j != needle_at])
        lines[pos] = f"setting-{k} value check default".split()
    return lines


def retrieve(blocks, term, rnd):
    """词面检索 + 末次命中偏置 + 稀释噪声。blocks: [(round, line)]"""
    noise = min(NOISE_B, NOISE_A * len(blocks))
    if rnd.random() < noise:
        return rnd.choice(blocks)
    hits = [b for b in blocks if term in b[1]]
    return hits[-1] if hits else None


def run(strategy, seed):
    rnd = random.Random(seed)
    window, receipts = [], []          # window: [(round, line)] 展平后的主上下文
    billed = 0
    correct_at = [0] * N_ROUNDS        # 每轮时点的累计正确数
    for t in range(N_ROUNDS):
        obs = make_observation(rnd, t)
        if strategy in ("pile", "trunc"):
            window.extend((t, ln) for ln in obs)
            if strategy == "trunc":
                window = window[-TRUNC_KEEP * N_LINES:]
        elif strategy == "iso-perfect":
            needle = next(ln for ln in obs if f"value-{t}" in ln)
            receipts.append((t, needle))
            window = receipts[:]
        elif strategy == "iso-lossy":
            needle = next(ln for ln in obs if f"value-{t}" in ln)
            if rnd.random() < EXTRACT_P:
                receipts.append((t, needle))
            window = receipts[:]
        billed += sum(len(ln) for _, ln in window)  # 前缀重算的成本代理
        ok = 0
        for i in range(t + 1):
            hit = retrieve(window, f"setting-{i}", rnd)
            if hit is not None and f"value-{i}" in hit[1]:
                ok += 1
        correct_at[t] = ok
    return correct_at, sum(len(ln) for _, ln in window), billed


def main():
    print(f"N_ROUNDS={N_ROUNDS}, seeds={SEEDS}, "
          f"crossref_p={CROSSREF_P}, extract_p={EXTRACT_P}, trunc_keep={TRUNC_KEEP}\n")
    print(f"{'策略':<14}{'终局Acc':>8}{'第5轮Acc':>9}{'峰值窗口tok':>12}{'累计计费tok':>12}")
    for name, label in [("pile", "直接堆积"), ("trunc", "滑窗截断"),
                        ("iso-perfect", "隔离-完美"), ("iso-lossy", "隔离-有损")]:
        accs, peaks, bills = [], [], []
        for s in range(SEEDS):
            ca, peak, billed = run(name, s)
            accs.append(ca)
            peaks.append(peak)
            bills.append(billed)
        n = SEEDS
        final = sum(a[-1] for a in accs) / (n * N_ROUNDS)
        r5 = sum(a[4] for a in accs) / (n * 5)
        print(f"{label:<14}{final:>7.1%}{r5:>9.1%}"
              f"{sum(peaks)/n:>12,.0f}{sum(bills)/n:>12,.0f}")
    print("\n注：'第5轮Acc'＝第 5 轮结束时对已发生 5 轮的即时回忆率；"
          "'累计计费tok'＝各轮窗口大小之和（每轮前缀重算的成本代理）。")


if __name__ == "__main__":
    main()
