# 讲透统计学习理论（Statistical Learning Theory）

<!-- L2-MANIFEST:START (l2_manifest.py 2026-12-01) -->
> **智能体清单 L2**：🔥 先读 本 README 篇目表 + [00-统计学习理论是什么.md](00-统计学习理论是什么.md) / [00-讲透笔记-算法经验枢纽.md](00-讲透笔记-算法经验枢纽.md)。
> 🌤 正文 7 篇 md（目录共 7 文件），任务命中才读 · ❄️ 勿默认读：五幕「直觉」节。
<!-- L2-MANIFEST:END -->

> **博士级地基**——所有 ML 理论的最深底层。Scaling law 物理解释、双层下降、过参数化为什么泛化、VC 维、Rademacher 复杂度——都从这里开始。
>
> 一句话定位：[`讲透泛化`](讲透宇宙/01-学/讲透模型//讲透泛化) 给现象（过参数化不崩），本系列给**严格数学**（为什么）。
>
> **博士级标准**：数学密集（概率论 + 测度论 + 凸分析）。比基础模型 advanced 更硬核。
>
> 配套：[`讲透泛化`](讲透宇宙/01-学/讲透模型//讲透泛化)（应用现象）+ [`讲透优化理论`](讲透宇宙/03-查/讲透优化)（优化-泛化联系）+ [`讲透基础模型/advanced/01 ScalingLaw`](讲透宇宙/01-学/讲透模型//讲透基础模型/advanced/01-ScalingLaw-严格证明.md)

---

## 为什么单独开

- **理论根基**：scaling law 物理解释的唯一桥梁（[`讲透基础模型/advanced/01`](讲透宇宙/01-学/讲透模型//讲透基础模型/advanced/01-ScalingLaw-严格证明.md) 的开放问题 #1）
- **博士必修**：任何 ML 博士资格考都考
- **被深度学习圈忽视**——但理解它才能看懂深度学习为什么 work

---

## 篇目

### 基础层（00-06）

| # | 标题 | 核心 |
|---|------|------|
| **00** | [统计学习理论是什么](./00-统计学习理论是什么.md) | PAC 学习 + 经验风险最小化 + 偏差-方差 |
| 01 | VC 维与生长函数 | Vapnik-Chervonenkis / Sauer 引理 / 线性分类器 VC=N+1 |
| 02 | Rademacher 复杂度 | 比 VC 维更紧的 capacity measure |
| 03 | 一致性收敛 | 强/弱大数律 + McDiarmid 不等式 |
| 04 | 正则化理论 | Tikhonov / weight decay 的理论 |
| 05 | 在线学习与遗憾 | regret bound / Hedge 算法 |
| 06 | 深度学习的理论挑战 | 过参数化为什么泛化？双层下降的解释 |

### advanced 层（博士级，4 篇）

| # | 标题 | 核心 |
|---|------|------|
| A00 | 经典论文清单 | Vapnik 1995 / Bartlett 2002 / Neyshabur 2017 等 |
| A01 | PAC-Bayes 泛化界 | 比 VC/Rademacher 更紧，深度学习的现代工具 |
| A02 | 双层下降的理论解释 | Belkin 2019 / Hastie 2019 |
| A03 | 开放问题 | scaling law 物理解释 / 涌现的统计基础 |

---

## 怎么用

- **想懂泛化**：[`讲透泛化`](讲透宇宙/01-学/讲透模型//讲透泛化) → 本系列 00-03
- **想懂 scaling law**：[`讲透基础模型/advanced/01`](讲透宇宙/01-学/讲透模型//讲透基础模型/advanced/01-ScalingLaw-严格证明.md) → 本系列 A01-A03
- **想跟前沿**：A00 + arXiv stat.ML / cs.LG

---

## 配套

- 应用：[`讲透泛化`](讲透宇宙/01-学/讲透模型//讲透泛化)
- 优化：[`讲透优化理论`](讲透宇宙/03-查/讲透优化)
- 信息论：[`讲透信息论`](../讲透信息论)
- 反思：[`../../../../讲透宇宙/01-学/讲透科学的现代性//03`](讲透宇宙/01-学/讲透科学的现代性//03-AI时代的科学哲学.md)

---

## 🔗 理论锚点（§12-15 横向打通）

> 本系列讲"可学性 / 复杂度 / 收敛"的统计学习理论；这门课是它的**英语世界圣地**：
> 枢纽：`§12-15 整合` §21

| 课程 | 产物 | 公理化的内容 |
|---|---|---|
| §12.1 Princeton COS 511/512（Elad Hazan）| [`theory.py`](../../top-cs-projects/princeton-cs-projects/topic9-ml-theory/theory.py) | PAC + VC 维 + Rademacher + Multiplicative Weights（regret ≤ O(√(T·ln N))）+ SGD 收敛速率（凸 vs 强凸）—— Hazan 是《Introduction to Online Convex Optimization》作者 |

---

---

## 🎭 欺骗动力学视角：显著性欺骗

> 承接 [`欺骗动力学-社会进步的隐秘引擎.md`](../../欺骗动力学-社会进步的隐秘引擎.md) §5。

### 三问

1. **讲透统计学习理论 防的是什么欺骗？** → p-hacking / 多重比较冒充显著性。
2. **被什么攻破？** → VC 维估计过松 / Rademacher 依赖分布。
3. **沉淀进哪条主链？** → 验证主链——PAC/Rademacher/PAC-Bayes 给学习以可证明保证。

### 一句话

> 统计学习理论是反「实验碰巧显著」的数学装置。

## 🔗 与其他宇宙的连接

- **`讲透因果推断/`**：i.i.d. 假设崩塌之后：因果结构是 SLT 的出口

<!-- csdiy-bridge -->
- csdiy 对应课程：CS189: Introduction to Machine Learning · CS229: Machine Learning · Coursera: Machine Learning · STATS214 / CS229M: Machine Learning Theory · 机器学习进阶学习路线 → [bridge/机器学习](../../../../code领域/01-学习路线/csdiy/bridge/机器学习.md) · [bridge/机器学习进阶](../../../../code领域/01-学习路线/csdiy/bridge/机器学习进阶.md)
- 在哪学：[Stanford CS229 官网](https://cs229.stanford.edu/) · [Stanford Online](https://online.stanford.edu/) · [Coursera](https://www.coursera.org/) · [网易云课堂](https://study.163.com/) · [哔哩哔哩知识区](https://www.bilibili.com/v/knowledge)
<!-- /csdiy-bridge -->
