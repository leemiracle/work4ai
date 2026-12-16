# 05 docs 教程体系：四讲、方法论与论文路线

## 角色定位

`docs/spinningup/` 下 18 个 rst 文件才是 Spinning Up 的主体——算法代码是骨架，这套文档是课程本体，其著名定位是"写给想入行深度 RL 研究的人的第一课"。体系分五层：核心导论系列（rl_intro×4）、研究者方法论（spinningup.rst）、推导补遗（extra_pg_proof×2）、手写实现教程（extra_tf_pg_implementation）、进阶与验证（keypapers.rst + bench 系列）。

## 内部结构

**rl_intro 系列是"四讲"不是三讲，但第四讲有名无实。** Part 1 `rl_intro.rst`（451 行，:2 "Key Concepts in RL"）：What Can RL Do?（:18）→ Key Concepts and Terminology（:46）→ States and Observations（:69）→ Action Spaces（:87）→ Policies（:95，Deterministic :122 / Stochastic :149 两小节）→ Trajectories（:216）→ Reward and Return（:250）→ The RL Problem（:284）→ Value Functions（:314）→ Optimal Q-Function（:368）→ Bellman Equations（:382）→ Advantage Functions（:419）→ (Optional) Formalism（:436）。Part 2 `rl_intro2.rst`（137 行）：著名算法分类树 A Taxonomy of RL Algorithms（:10），Model-Free vs Model-Based（:24）、What to Learn（:36，Q-learning 与 policy optimization 两大分支）、Model-Based 内部细分（:89）、分类树到具体算法的映射表（:118）。Part 3 `rl_intro3.rst`（476 行）是推导主线：Deriving the Simplest Policy Gradient（:22）→ 配套实现走读（:100）→ Expected Grad-Log-Prob Lemma（:272）→ Don't Let the Past Distract You（:308）→ Reward-to-Go 实现（:345）→ Baselines（:389）→ Other Forms of the Policy Gradient（:422）→ Recap（:468）。

**rl_intro4.rst 的真相（读文件本体核实）**：仅 14 行。标题 "Limitations and Frontiers"（:1-3），下面三个小节 Reward Design（:6）、Sample Complexity（:10）、Long-Horizon Tasks（:14）**全部只有标题、零正文**。且 grep 整个 docs/ 目录没有任何 toctree 引用 rl_intro4——它是未挂进导航树的孤儿草稿。结论：导论实质是已成文的三部曲，外加一个只写了目录的第四讲残页；网上"Spinning Up 教程四讲"的说法，第四讲拿来当阅读提纲可以，当教程读会瞬间读空。

**spinningup.rst**（249 行）："Spinning Up as a Deep RL Researcher"，Joshua Achiam 2018-10-13（:4）。七节：The Right Background（:13）→ Learn by Doing（:24）→ Developing a Research Project（:51，三类课题框架的收益/风险分析）→ Doing Rigorous Research in RL（:76，如何对齐最强基线）→ Closing Thoughts（:89）→ PS: Other Resources（:97）→ References（:106）。这是全站方法论主线，exercises 体系直接回链它的 #learn-by-doing 锚点。

**extra_pg_proof1.rst**（116 行）给 "Don't Let the Past Distract You" 的正式证明（展开 R(τ) 分离 t'<t 项，证过去奖励不应强化当前动作）；**extra_pg_proof2.rst**（46 行）证策略梯度的 Q-函数形式；**extra_tf_pg_implementation.rst**（181 行）逐段走读 `spinup/examples/tf1/pg_math/1_simple_pg.py`（文中注明 122 行），从零手写最简策略梯度——"先手写再读库"路线的落点。

**keypapers.rst**（310 行）：六大类深 RL 论文路线——1. Model-Free（:11，含 8 小类：Deep Q-Learning :14 / Policy Gradients :31 / DPG :51 / Distributional :62 / Action-Dependent Baselines :73 / Path-Consistency :83 / 组合方向 :90 / Evolutionary :102）；2. Exploration（:109，Intrinsic Motivation :112 / Unsupervised RL :132）；3. Transfer and Multitask（:142）；4. Hierarchy（:161）；5. Memory（:170）；6. Model-Based（:184，learned :187 / given :204）。

**bench 系列**：`bench.rst`（152 行）汇总五环境（HalfCheetah/Hopper/Walker2d/Swimmer/Ant）× PyTorch/TF1 双后端的 3M 步性能曲线；`bench_{vpg,ppo,ddpg,td3,sac}.rst` 各 34 行是单算法 Head-to-Head 页（bench_ppo.rst:1），逐环境贴图、纯图无正文。另有 exercises.rst 与 exercise2_1_soln.rst / exercise2_2_soln.rst（篇 6 专述）。

## 外部连接

rl_intro3 的代码块（:100 起）与 `spinup/examples/tf1/pg_math/` 示例互指；keypapers 的分类与 `docs/algorithms/` 各算法页（伪代码+提炼思想）一一呼应；exercises.rst 回链 spinningup.html#learn-by-doing；rl_intro 的 Stochastic Policies 节（rl_intro.rst:149）被 exercise 1.1 当前置公式引用。文档不挂 autodoc——代码引用全部手写，教程与代码松耦合。

## 数据流（推荐阅读动线）

spinningup.rst 定方法（先补背景、边做边学）→ rl_intro Part 1 打术语地基 → Part 2 拿算法地图 → Part 3 推导+实现 →（可选）两个 proof 补遗与 TF 手写教程 → 跑 bench 对齐预期 → keypapers 按类选读进研究。rl_intro4 是这条动线上未完工的终点站。

## 设计决策

Part 2 只有 137 行而 Part 3 有 476 行，是"地图薄、路标厚"的刻意安排；证明拆到 extra 而非内联 Part 3，保主线可读；rl_intro4 保留 14 行残页在仓里，是这套 2018 年教育产品诚实的未完成痕迹；bench 全部基于 MuJoCo v2/v3 时代环境，作为"实现对不对"的参照系而非 SOTA 榜单。

## 新人提示

不要按文件名顺序读（rl_intro4 会骗你）；Part 3 配 extra_tf_pg_implementation 同步开编辑器对照跑；keypapers 别线性通读，按自己课题类别挑两三篇精读；bench 曲线复现时注意 Gym 版本差异（代码默认 -v2 环境）。rl_intro4 的三个空节标题（奖励设计/样本复杂度/长时程任务）本身是一份不错的"开题方向清单"——这可能是它唯一的现实用途。
