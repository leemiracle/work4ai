# 讲透基础模型 (Foundation Models, 透) · 完整版

<!-- L2-MANIFEST:START (l2_manifest.py 2026-12-01) -->
> **智能体清单 L2**：🔥 先读 本 README 篇目表 + [00-为什么预测下一个词能产生智能.md](00-为什么预测下一个词能产生智能.md)。
> 🌤 正文 15 篇 md（目录共 23 文件），任务命中才读 · ❄️ 勿默认读：`experiments/` 7 个 py / 五幕「直觉」节。
<!-- L2-MANIFEST:END -->

> 用「直觉 → 数学 → 代码跑通 → 不足 → 应用」的方式，把 Foundation Model 从第一性原理讲透。不写广度综述（那到处都是），只往**底层和本质**钻。每一篇配一个能跑出反直觉结论的 Python 实验。

**7 篇主线 + 1 篇数学地基，全部完成**（另有 advanced/ 博士层 4 篇 + 枢纽笔记，见下）。从"为什么预测下一个词能产生智能"一路讲到"怎么又快又省地部署"。

---

## 阅读顺序（有依赖，建议按序）

```
            math/信息论地基 (先夯实, 无前置)
                      │
                      ▼
        00-为什么预测下一个词能产生智能 (第一性原理)
                      │
                      ▼
        01-Transformer与注意力 (怎么"看全部上下文")
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
   02-ScalingLaw  03-涌现能力   04-位置编码
   (越大越准)     (相变/幻觉)   (补01缺口)
        └─────────────┴─────────────┘
                      ▼
        05-从基座到助手 (SFT→RLHF→DPO) → 06-推理优化 (KV Cache/量化/蒸馏)
```

---

## 全部章节

### 数学地基
| 文件 | 核心问题 | 实验关键数字 |
|---|---|---|
| `math/信息论地基-熵交叉熵KL.md` | 自信息/熵/CE/KL 从公理推导；Gibbs 不等式 Jensen 证明；最大似然=最小CE=最小KL | 10万组 KL 最小 0.000064 ≥ 0 |
| `math/entropy_demo.py` ✅ | 自信息/熵/CE/KL/最大似然/算术编码 | 抛币 N=1000 时 CE 0.8818≈熵 0.8813 |

### 主线 7 篇
| # | 文件 | 核心问题 | 实验关键数字 |
|---|---|---|---|
| 00 | `00-为什么预测下一个词能产生智能.md` | 自动补全般的目标，凭什么练出智能？ | CE 收敛 0.539 bit（逼近理论 0.441）；MSE 把 P(a) 学成 0.23（应 0）；压缩省 69% |
| | `experiments/00_why_ntp.py` ✅ | NTP=压缩=理解；CE vs MSE | |
| 01 | `01-Transformer与注意力.md` | 怎么"一眼看全部上下文"？softmax(QKᵀ/√d)V 每项为何如此 | bigram 51% 瞎猜 vs attention loss→0；d=512 不除√d→权重 0.995 饱和 |
| | `experiments/01_attention.py` ✅ | 手写 attention；√d 作用 | |
| 02 | `02-ScalingLaw.md` | 为什么越大越准？幂律的数学 | 教学版 α=−1.78（真实 −0.076）；Chinchilla 最优 D≈20N |
| | `experiments/02_scaling_law.py` ✅ | 拟合 loss~参数量 幂律 | |
| 03 | `03-涌现能力.md` | 平滑的 loss，为什么能力突然出现？相变还是幻觉？ | 准确率 d=4→6 突变 75→100%，但正确概率 0.87→0.999 连续（mirage 铁证） |
| | `experiments/03_emergence.py` ✅ | 4-XOR 扫宽度；连续 vs 突变度量 | |
| 04 | `04-位置编码.md` | attention 没位置感，怎么注入顺序？RoPE 为何成标配 | 置换等变差 2.98e-08≈0；无 vs 有位置编码 46% vs 82%；RoPE 点积只依赖相对距离 |
| | `experiments/04_positional.py` ✅ | 置换等变；无 vs 正弦 vs RoPE | |
| 05 | `05-从基座到助手.md` | 基座怎么变成听话助手？损失函数怎么演化 | SFT P(好)→0.996（激进）；DPO 偏好对比+KL 约束 |
| | `experiments/05_sft_dpo.py` ✅ | SFT vs DPO 偏好优化 | |
| 06 | `06-推理优化.md` | 大模型怎么又快又省地跑？ | KV Cache FLOPs 减 51x；INT8 误差 1%（省4x显存），INT4 17.5%（省8x） |
| | `experiments/06_inference.py` ✅ | KV Cache FLOPs；量化；蒸馏 | |

### 进阶与辅助（博士层）

| 文件 | 核心问题 |
|---|---|
| [`advanced/00-论文阅读清单.md`](advanced/00-论文阅读清单.md) | 这条线的关键论文与阅读顺序 |
| [`advanced/01-ScalingLaw-严格证明.md`](advanced/01-ScalingLaw-严格证明.md) | 幂律从哪来？（02 的博士版） |
| [`advanced/02-涌现的争论.md`](advanced/02-涌现的争论.md) | Wei vs Schaeffer：涌现是真相变还是度量幻觉？（03 的博士版对辩） |
| [`advanced/03-开放问题与研究方向.md`](advanced/03-开放问题与研究方向.md) | 这条线的未解之谜 |
| [`01-讲透笔记-算法经验版.md`](01-讲透笔记-算法经验版.md) | 本系列算法经验索引 |
| [`HISTORY.md`](HISTORY.md) | 领域编年与系列复盘 |

---

## 怎么跑

```bash
cd 讲透基础模型
python3 -u experiments/00_why_ntp.py        # 第一性原理
python3 -u experiments/01_attention.py      # 手写 attention
python3 -u experiments/02_scaling_law.py    # 幂律
python3 -u experiments/03_emergence.py      # 涌现 vs mirage
python3 -u experiments/04_positional.py     # 位置编码
python3 -u experiments/05_sft_dpo.py        # SFT/DPO
python3 -u experiments/06_inference.py      # 推理优化
python3 -u math/entropy_demo.py             # 信息论地基
```

每个脚本自包含、几秒内跑完、打印结论性数字。改参数做练习见各 `.md` 末尾「✍️ 练习」。

---

## 核心方法论（"讲透"标准）

1. **原理优先于 API**：先讲为什么，再讲怎么调库。
2. **每个结论都有可运行代码佐证**：不凭记忆下断言，数字都是跑出来的。
3. **批判性**：每篇结尾有「局限与争议」，不把漂亮理论当教条。
4. **离散 vs 连续分水岭始终强调**：从 MSE/回归跨到 CE/分类必须翻的坎。

---

## 贯穿全系列的七个核心洞见

1. **预测下一个词 = 压缩 = 理解**（00）：NTP 损失即编码长度，训练即找最优压缩机，压到最短逼出"理解"。
2. **交叉熵是分类的唯一正确目标**（信息论+00）：=最大似然=最小KL，有信息论根基；MSE 对离散 token 被 softmax 扭曲。
3. **attention 用点积衡量相关度，一步看全部上下文**（01）：淘汰 RNN 的根本，除√d 防饱和，代价是 O(n²)。
4. **loss 随规模幂律下降，可外推预测**（02）：α≈−0.076 极平缓但永不停；Chinchilla 最优 D≈20N。
5. **涌现一半是相变一半是度量幻觉**（03）：换连续度量突变就消失（mirage），但 CoT 等部分能力是真相变。
6. **RoPE 把绝对位置旋转成相对位置**（04）：兼顾表达力与长度外推，现代 LLM 标配。
7. **SFT→DPO 把"模仿好回答"升级为"理解为何好"**（05）；**KV Cache+量化+蒸馏**把大模型变成可部署产品（06）。

---

## 前置要求

- **数学**：求和、对数、期望、矩阵乘、softmax。KL 的 Jensen 证明是最高难度，可先跳证明用结论。从公理推起，数学自评 0 也能跟。
- **代码**：能读懂 PyTorch 的 `nn.Linear`/`cross_entropy`/`softmax`。
- **背景**：知道"神经网络要训练、有损失函数"即可。

姊妹项目：`../讲透激活函数/`（同范式，从"为什么需要非线性"到"SwiGLU kernel"）。

---

---

## 🎭 欺骗动力学视角：scaling law 可预测性

> 承接 [`欺骗动力学-社会进步的隐秘引擎.md`](../../../欺骗动力学-社会进步的隐秘引擎.md) §5。

### 三问

1. **讲透基础模型 防的是什么欺骗？** → 模型表面能力与真实能力的伪装。
2. **被什么攻破？** → 涌现的不可预测性 / scaling law 在新模态失效。
3. **沉淀进哪条主链？** → 验证主链——scaling law 让模型能力首次成为可预测、可复核的工程量。

### 一句话

> scaling law 之所以是基础模型研究的基石，因为它把「模型会不会骗我们」变成了可量化预测。

---

🔗 **交叉链接**：Stanford CS336 论文精读 · Scaling Laws 三代演进（Kaplan/Chinchilla/过训练，10 篇），见 [`../../../../讲透宇宙/01-学/讲透公开课//06-CS336论文精读/D-Scaling-Laws.md`](讲透宇宙/01-学/讲透公开课//06-CS336论文精读/D-Scaling-Laws.md)；配套可运行验证实验见 [`其 experiments/`](讲透宇宙/01-学/讲透公开课//06-CS336论文精读/experiments)。

## 🔗 与其他宇宙的连接

- **[`讲透模型可能性/`](../讲透模型可能性)**：基础模型讲 Transformer 为什么赢，模型可能性讲谁可能赢下一个十年
- **[`讲透LLM/`](../讲透LLM/README.md)**：本系列是 LLM 的"训练侧地基"；LLM 整合枢纽把 00-06 放进完整生命周期（pretrain→SFT→RL→deploy）
- **[`../../../../讲透宇宙/01-学/讲透Prompt//`](讲透宇宙/01-学/讲透Prompt//README.md)**：03 涌现（ICL/CoT）的"使用侧"在讲透Prompt——能力如何被激活（总纲：[`激活LLM能力-5W3H`](../../../../讲透宇宙/01-学/讲透Prompt//激活LLM能力-5W3H分析.md)）
- **[`讲透多模态/`](../讲透多模态/README.md)**：HISTORY 的跨模态同质化叙事 ↔ 多模态四代演化（CLIP→LLaVA→原生多模态）
