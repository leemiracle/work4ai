# 讲透人工智能理论 · 学科的数学系

> 这支负责：**智能的形式骨架**——搜索、推理、规划、学习理论；AI 的"什么可被算出来"的边界部门。
> 家族：[讲透人工智能](../README.md)（GB/T 52020·10）。

## 诞生

1950 图灵之问给出可操作定义；1956 Logic Theorist 用搜索证明定理——
搜索即智能的第一数学化；1970s A* 与可采纳性证明（Hart-Nilsson-Raphael）让
"找得快"成为定理而非运气。

## 核心问题

| 问题 | 状态 |
|------|------|
| A* 可采纳性（最优解保证） | ✅ 已解（1968） |
| P vs NP 对启发式搜索的意味 | ❌ 未解（继承千禧问题，正主[计算复杂度](讲透宇宙/01-学/讲透数学//讲透计算复杂度)） |
| RL 收敛性（表格情形） | ✅ 已解（Watkins Q-learning 1992） |
| 深度 RL 全局最优保证 | 🔄 部分（仅特定条件） |
| 通用智能的形式定义 | ❌ 未解（学科至今无"能量守恒"级定律） |

**这支最美的一个事实**：A* 的最优性证明只用一行不等式——f(n)=g(n)+h(n)
只要 h 不高估，第一个扩展到的目标就是全局最优；"聪明的乐观"被数学豁免。

## 假设与依赖

问题可被状态空间+转移刻画（符号方言宪法）；启发函数可设计。
依赖：[数理逻辑](讲透宇宙/01-学/讲透数学//讲透数理逻辑)、[优化](讲透宇宙/01-学/讲透数学//讲透优化)。

## 教材锚

- Russell & Norvig《AIMA》第 3-6 章（搜索）与 17-21 章（规划）
- Sutton & Barto《Reinforcement Learning》（学习理论侧；正主[讲透MRL](讲透宇宙/01-学/讲透MRL)）

<!-- csdiy-bridge -->
- csdiy 对应课程：CS188: Introduction to Artificial Intelligence · CS50’s Introduction to AI with Python · CS189: Introduction to Machine Learning · CS229: Machine Learning · Coursera: Machine Learning → [bridge/人工智能](../../../../../code领域/01-学习路线/csdiy/bridge/人工智能.md) · [bridge/机器学习](../../../../../code领域/01-学习路线/csdiy/bridge/机器学习.md)
- 在哪学：[Harvard Online](https://www.harvardonline.harvard.edu/) · [edX](https://www.edx.org/) · [Stanford CS229 官网](https://cs229.stanford.edu/) · [Stanford Online](https://online.stanford.edu/) · [Coursera](https://www.coursera.org/) · [网易云课堂](https://study.163.com/) · [哔哩哔哩知识区](https://www.bilibili.com/v/knowledge)
<!-- /csdiy-bridge -->

## 五问章目宪法

| # | 章 | 状态 |
|---|----|------|
| 00-04 | 体系结构/近五年/语言特征/可构造/转代码 | 📝 |

## 上下游

上游：[数理逻辑](讲透宇宙/01-学/讲透数学//讲透数理逻辑)（推理的母语）、[优化](讲透宇宙/01-学/讲透数学//讲透优化)（搜索=优化的一种几何）。
下游：[计算机神经网络](../讲透计算机神经网络)（学习理论的消费者）、[讲透Agent](讲透宇宙/01-学/讲透Agent)（规划的行动化）。
