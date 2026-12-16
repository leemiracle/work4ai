# 讲透 spinningup

> openai/spinningup —— OpenAI 深度 RL 教育库：六算法（VPG/TRPO/PPO/SAC/TD3/DDPG）×双后端（PyTorch/TF1）+ rl_intro 教程 + 练习体系。
> 本地仓：/usr-data/data2/repos/agent-repos/openai/spinningup（commit 038665d6）

## 状态（2026-11-13 ✅ understand 全链完成）

| 步骤 | 状态 | 产物 |
|---|---|---|
| understand 中文图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`（**278 节点/555 边/15 层/14 步 tour**，validator 0 issues 0 warnings，fingerprints 115 基线@038665d6） |
| onboarding | ✅ | [onboarding/ONBOARDING.md](onboarding/ONBOARDING.md)（5905 字 8 节 55 锚） |
| explain 系列 | ✅ | [explain/](explain) 6 篇（2445-3527 字/篇，六节结构，110 个带行号锚全量界内验证通过） |

## explain 索引（6 篇）

| # | 篇 | 对象 |
|---|---|---|
| 01 | [库全景与教育定位](explain/01-库全景与教育定位.md) | readme/setup/门面导出/run CLI 链路/user_config |
| 02 | [PyTorch 算法栈共同骨架](explain/02-PyTorch算法栈共同骨架.md) | core.py+主文件二分模式、Actor 继承链、squeeze 约定、log_std 两流派 |
| 03 | [TF1 老栈双后端对照](explain/03-TF1老栈双后端对照.md) | placeholder/session 范式、get_vars/MpiAdamOptimizer、TRPO 独占实现 |
| 04 | [ppo 深潜：GAE 与 clip](explain/04-ppo深潜-GAE与clip.md) | GAEBuffer/compute_loss_pi/mini-batch 多 epoch、vpg→ppo 增量 |
| 05 | [docs 教程体系](explain/05-docs教程体系.md) | rl_intro 四讲真相、方法论主线、extra 补遗、keypapers 路线 |
| 06 | [练习体系与勘误](explain/06-练习体系与勘误.md) | problem sets 三位一体、exercise2_2 静默 bug 案例、勘误表 |

## 本轮沉淀的勘误（均源码实证）

- **TRPO 占位桩方向**：`pytorch/trpo/trpo.py` 全文 3 行 `NotImplementedError`；完整实现（共轭梯度+回溯线搜索+`algo='trpo'/'npg'` 双模式）只在 `tf1/trpo/trpo.py`（:263 cg、:298-311 分叉）
- **exercise2_2 是教学设计非解答失误**：题面 docstring 即 "Silent Bug in DDPG"，`BuggedMLPQFunction.forward` 故意不带 `squeeze(-1)`（正品 `spinup/algos/pytorch/ddpg/core.py:43` 有，全库四处 "Critical to ensure q has right shape" 注释）
- **SAC alpha 双后端都固定 0.2**：`sac.py` 签名默认值（pytorch:47/tf1:44），均无原论文 v2 的自动温度调节——"TF1 固定而 PyTorch 自动"是误传
- **ppo/core.py 与 vpg/core.py 逐行相同**（diff 零输出），变奏全在主文件
- **rl_intro 是"三讲成文+第四讲残页"**：rl_intro4.rst 仅 14 行、只有三节标题零正文，且无 toctree 引用（孤儿草稿）——"教程四讲"的说法第四讲只能当提纲
- **tf1 六个 `__init__.py` 全是 0 字节空文件**（Python 2 时代包标记）；pytorch 目录连空文件都没有（命名空间包）
- **DEFAULT_BACKEND 表**（`spinup/user_config.py:6-13`）：六算法五个默认 pytorch，唯 `'trpo': 'tf1'`——CLI 裸名调用的真实分派依据

## 工程信息

- 流水线：understand 批分析 15/15（278n/555e，前会话产物）→ merge（零丢失）→ phase4 → 主会话手写 layers/tour（115 file 级节点全集断言）→ finalize 一次过 → ONBOARDING+explain（3 写作代理 + 主会话补写 02/03，写作代理死于限额但死前落盘 5/8 件全部验收采纳）
- 台账：仓内 `.understand-anything/PROGRESS.md`；锚终验 110 带行号锚全量界内通过+18 锚内容抽验 18/18 命中
