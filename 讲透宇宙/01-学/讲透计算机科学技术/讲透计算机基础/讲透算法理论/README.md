# 讲透算法理论 · 资源的科学（GB/T 52010 三级）

> **定位**：可判定之后的第一问——**多快、多省**：复杂度分析、算法设计范式
> （分治/贪心/动态规划/流）、NP 完全性与近似/参数化出路。
> 一句话：把"能解"变成"解得起"。
>
> 家族：[讲透计算机基础](../README.md)｜宇宙：[讲透计算机科学技术](../../README.md)

## 诞生

Knuth《TAOCP》(1968-) 立科；Cook–Levin (1971-72) NP 完全；Karp 21 问题 (1972)
把 NP 完全从 curios 变成地图；20 世纪算法设计范式黄金期（FFT/Dijkstra/simplex）。

## 核心问题（3-5 条）

| 问题 | 状态 | 一句意义 |
|------|------|---------|
| 主定理/均摊分析（分治与动态表） | ✅ | 资源账本的记账学 |
| NP 完全理论 | ✅ | "一难俱难"的归约地图 |
| 近似比（TSP 不可近似 123/120 除非 P=NP 等） | ✅ | 难解问题的理论折扣券 |
| P vs NP | ⧜ 千禧 | 正主：[讲透计算复杂度](讲透宇宙/01-学/讲透数学//讲透计算复杂度) |
| 条件下界网络（SETH/APSP 猜想） | 🔄 前线 | 家族 01 章方向三 |

## 假设与依赖

字 RAM 模型；最坏情形为默认视角（均摊/平滑分析为修正）。

## 教材锚

CLRS《算法导论》｜Kleinberg–Tardos｜Knuth TAOCP

<!-- csdiy-bridge -->
- csdiy 对应课程：MIT 6.006: Introduction to Algorithms · MIT 6.046: Design and Analysis of Algorithms · Coursera: Algorithms I & II · CS170: Efficient Algorithms and Intractable Problems → [bridge/数据结构与算法](../../../../../code领域/01-学习路线/csdiy/bridge/数据结构与算法.md)
- 在哪学：[MIT OCW](https://ocw.mit.edu/) · [Coursera](https://www.coursera.org/)
<!-- /csdiy-bridge -->

## 五问章目宪法（待产）

| # | 章 | 状态 |
|---|----|------|
| 00-04 | 五问（体系结构/近五年/语言特征/可构造/转代码） | 📝 |

## 上下游

上游：[讲透可计算性理论](../讲透可计算性理论)；下游：[讲透数据结构](../讲透数据结构)（兑现承诺）、
[top-cs-projects](../../top-cs-projects)·[algorithms](../../algorithms)（实战轨）、
[讲透数学/讲透优化](讲透宇宙/01-学/讲透数学//讲透优化)（连续优化侧的姊妹）。
