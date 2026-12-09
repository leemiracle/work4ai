# 讲透证明 · 从天书到 Gentzen（证明的科学与美学）

<!-- L2-MANIFEST:START (l2_manifest.py 2026-12-01) -->
> **智能体清单 L2**：🔥 先读 本 README 篇目表 + [00-体系结构.md](00-体系结构.md)。
> 🌤 正文 7 篇 md（目录共 11 文件），任务命中才读 · ❄️ 勿默认读：`experiments/` 4 个 py / 五幕「直觉」节。
<!-- L2-MANIFEST:END -->

> 证明是什么？数学家有两种回答。
> **美学回答**（Erdős）：存在一本"天书"，里面记着每个定理最美的证明——
> Aigner–Ziegler《数学天书中的证明》就是人类对天书的临摹。
> **理论回答**（Hilbert–Gentzen–Curry–Howard）：证明本身是数学对象，
> 可以被写成树、被消解、被赋序数、被当作程序运行——**证明论**研究这门学问。
>
> 本系列两个灵魂一起讲透，五问骨架（分支X光五问第二例）：

## 〇、这个系列回答什么

- 为什么同一个定理有"美"与"不美"的证明？美感能被形式化吗？
- Gentzen 的切割消去为什么被称为"证明论的中心定理"？
- 证明 = 程序（Curry–Howard）——这条对应为什么养出了 Lean/Coq 整个产业？
- 2024-2025：LLM 证明器把 miniF2F 打到饱和——"证明的自动化"到哪一步了？
- 哪些证明任务**原则上**不可自动化？（与讲透集合 04 章的边界清单对照）

## 一、章目宪法（五问 → 五章）

| # | 文件 | 对应五问 | 状态 |
|---|------|---------|------|
| 00 | [`00-体系结构.md`](00-体系结构.md) | Q1 体系结构：三大证明系统（Hilbert/自然演绎/矢列演算）→ 两大元定理（完备/不完备）→ 切割消去 → 序数分析 → 证明论版图 | ✅ |
| 01 | [`01-近五年创新.md`](01-近五年创新.md) | Q2 2021-2026：Z₂ 序数分析破冰（Towsner 2024）、逆向数学活跃带、LLM 证明器竞赛（miniF2F 饱和史）、基准科学化 | ✅ |
| 02 | [`02-语言特征.md`](02-语言特征.md) | Q3 表达（矢列/判断/规则作为语法）、逻辑（切割消去=证明论的中心定理、谐和性）、规范化（证明的范式+形式化双关） | ✅ |
| 03 | [`03-可构造与结构.md`](03-可构造与结构.md) | Q4 证明作为对象：Curry–Howard、ε₀ 序数分析、次结构规则与线性逻辑、聚焦演算 | ✅ |
| 04 | [`04-证明转代码.md`](04-证明转代码.md) | Q5 证明助手解剖（kernel/tactic/de Bruijn 判据）、SAT/CDCL=证明搜索、LLM+形式化闭环、不可自动化边界 | ✅ |

## 二、实验脚本（experiments/）

| 文件 | 用途 | 状态 |
|------|------|------|
| `experiments/00_nd_checker.py` | 自然演绎证明检查器：规则引擎判证明树真伪（含故意混入的坏证明被拦截） | ✅ |
| `experiments/02_beta_normalization.py` | Curry–Howard 可执行版：证明项 β-归约到范式 = 切割消去，逐台机器对照 | ✅ |
| `experiments/03_epsilon0_fgh.py` | ε₀ 以下序数记法 + 快速增长层级竞赛——Gentzen 一致性证明的账本 | ✅ |
| `experiments/04_resolution_cdl.py` | 矢列消解反驳检查器 + 迷你 DPLL——SAT 求解器 = 命题证明搜索器 | ✅ |

## 三、前置要求

| 维度 | 要求 |
|------|------|
| 数学 | 讲透集合 00-02（公理体系、不完备性初识）有帮助但非必需；命题逻辑符号即可起步 |
| Python | 标准库（递归/树结构） |
| Lean | 03-04 章配 讲透Lean4数学；00-02 不需要 |

## 四、教材锚点

- **美学线**：Aigner–Ziegler《数学天书中的证明》（Proofs from THE BOOK）——每章至少一件天书展品
- **理论线**：Arai《Ordinal Analysis with an Introduction to Proof Theory》（Springer）；
  Takeuti《Proof Theory》经典；Negri–von Plato《Structural Proof Theory》
- **前沿线**：Towsner 2024（Z₂ 序数分析）+ AI 证明器论文群（01 章文献表）

## 五、与其他系列的关系

| 系列 | 关系 |
|------|------|
| [`../README.md`](../README.md) | 宇宙总目录（本系列在"基础"书架：集合给存在论，证明给认识论） |
| [`../讲透集合/`](../讲透集合) | 强耦合：不完备性/对角论证在集合论地基上展开；证明论给其"证明侧"分析 |
| [`../讲透Lean4数学/`](../讲透Lean4数学) | 工程落地：本系列讲证明的理论，它讲证明的实操 |
| `../../../../讲透宇宙/01-学/讲透形式化验证//` |（宇宙外）软件侧形式化：kernel/TLA+ 工程学 |
| `../../../../讲透宇宙/01-学/讲透神经符号//` |（宇宙外）AlphaProof 式闭环的范式分析 |

## 六、怎么用

```bash
cd 讲透数学/讲透证明
code 00-体系结构.md
python3 -u experiments/00_nd_checker.py          # 证明检查器
python3 -u experiments/02_beta_normalization.py  # Curry-Howard 跑起来
python3 -u experiments/03_epsilon0_fgh.py        # ε₀ 账本
python3 -u experiments/04_resolution_cdl.py      # SAT=证明搜索
```

📌 **下一步**：读完 00 章建立版图 → 02 章吃透"规范化"双关 → 04 章看证明如何变成产业。

<!-- csdiy-bridge -->
- csdiy 对应课程：MIT 6.042J: Mathematics for Computer Science → [bridge/数学进阶](../../../../code领域/01-学习路线/csdiy/bridge/数学进阶.md)
- 在哪学：[MIT OCW 数学](https://ocw.mit.edu/search/?d=Mathematics) · [Brilliant](https://brilliant.org/)
<!-- /csdiy-bridge -->
