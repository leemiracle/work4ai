# 讲透 LLM（大语言模型）

<!-- L2-MANIFEST:START (l2_manifest.py 2026-12-01) -->
> **智能体清单 L2**：🔥 先读 本 README 篇目表 + [00-LLM是什么.md](00-LLM是什么.md)。
> 🌤 正文 8 篇 md（目录共 8 文件），任务命中才读 · ❄️ 勿默认读：五幕「直觉」节。
<!-- L2-MANIFEST:END -->

> **LLM 是 2024-2026 AI 的绝对中心**——ChatGPT/Claude/Gemini/DeepSeek 都是 LLM。但"LLM"这个词承载太多：架构（Transformer）、训练（预训练+对齐）、能力（推理/Agent/多模态）、工程（推理优化/部署）。
>
> **本系列是 LLM 方向的整合枢纽**——不是单点深挖（那些已有专题目录），而是把 LLM 的**完整生命周期 + 能力地图 + 工程全栈**串成一条线，让你看清 LLM 的全貌，单点深入时知道去哪。
>
> 🆕 **2026-08-13 新建**：整合 [`讲透Transformer`](../讲透Transformer)（架构）+ [`讲透NLP`](../讲透NLP)（任务）+ [`讲透微调`](../讲透微调)（PEFT）+ [`讲透Agent`](讲透宇宙/01-学/讲透Agent)（应用）+ [`讲透RL`](../讲透RL)（RLHF）+ [`讲透数据`](讲透宇宙/01-学/讲透数据) 的 LLM 相关内容。
>
> 🌐 **生态观测锚点（2026-08-15）**：[`透视GitHub-LLM高星仓库全景.md`](../../../透视GitHub-LLM高星仓库全景.md)——topic:llm 240 个 10K+ 星仓恰好与本系列 00-05 篇目同构（模型→训练→推理→编排→应用全链），每层的教学价值都有 10K+ 星的生态证据。
> 🛠 **选型实操入口（2026-08-15）**：该 240 仓已集成为 opencode 技能 `llm-landscape`（14 赛道决策矩阵）+ `/stack` 选型命令——学完理论后可直接用它做工程选型（本机 opencode 内 `/stack 我要本地跑70B模型` 即可）。

---

## 本系列与其他目录的边界（重要，避免内容搬家）

```
            讲透 LLM（整合枢纽，本目录）
            ──────────────────────────
            把 LLM 当整体看：生命周期 + 能力地图 + 工程全栈
                        │
        ┌───────┬───────┼───────┬───────┐
        ▼       ▼       ▼       ▼       ▼
   架构机制  NLP任务  PEFT微调  RL对齐  Agent应用
   ────────  ──────  ────────  ──────  ─────────
   讲透       讲透    讲透      讲透    讲透
   Transformer NLP   微调      RL     Agent
   (self-attn)(BERT) (LoRA)  (RLHF)  (工具调用)
```

| 你想学 | 去哪 |
|--------|------|
| Self-Attention / 位置编码 / MoE 怎么工作 | [`讲透Transformer/`](../讲透Transformer) |
| BERT / 分词 / 文本分类 / RAG 的 NLP 视角 | [`讲透NLP/`](../讲透NLP) |
| LoRA / QLoRA / PEFT 全家桶 | [`讲透微调/`](../讲透微调) |
| RLHF / DPO / GRPO 算法 | [`讲透RL/03`](../讲透RL/03-RLHF-DPO-GRPO.md) |
| Agent 工具调用 / 规划 / 记忆 | [`../../../../讲透宇宙/01-学/讲透Agent//`](讲透宇宙/01-学/讲透Agent) |
| **LLM 整体怎么看 + 完整生命周期 + 能力地图** | **本目录（讲透LLM）** |

**讲透LLM 自己讲什么**：单点专题目录不讲的"整合视角"——①LLM 从 token 到智能的统一叙事；②pretrain→SFT→RL→deploy 的完整生命周期；③能力地图（推理/Agent/多模态/长上下文）；④工程全栈（infra/serving/monitor）；⑤2026 前沿与开放问题。

---

## 篇目（6 篇，全部 ✅）

| # | 标题 | 核心 |
|---|------|------|
| **00** | [LLM 是什么](./00-LLM是什么.md) | **统一视角**：从 token 到智能，LLM 的本质与边界 |
| **⭐ 01** | [LLM 完整生命周期](./01-完整生命周期.md) | **整合叙事**：pretrain → SFT → RL → deploy → eval，每个阶段指向专题 |
| **02** | [能力地图](./02-能力地图.md) | reasoning / Agent / 多模态 / 长上下文 / 工具使用 |
| **03** | [工程全栈](./03-工程全栈.md) | infra（FSDP/ZeRO）+ serving（vLLM/SGLang）+ monitor |
| **04** | [训练数据全景](./04-训练数据全景.md) | pretrain 数据 / SFT 数据 / RLHF 偏好数据 / 合成数据 |
| **⭐ 05** | [2026 前沿与开放问题](./05-2026前沿与开放问题.md) | reasoning scaling / test-time compute / world model 集成 / 效率 |

---

## 怎么用（按目标分流）

### 🛤 第一次系统了解 LLM
→ [00 LLM 是什么](./00-LLM是什么.md) → [01 完整生命周期](./01-完整生命周期.md) → [02 能力地图](./02-能力地图.md)

### 🛤 想训自己的 LLM（全流程）
→ [01 生命周期](./01-完整生命周期.md) → [04 数据](./04-训练数据全景.md) → [`讲透Transformer/07 预训练`](../讲透Transformer/07-预训练与ScalingLaws.md) + [`讲透微调/`](../讲透微调) + [`讲透RL/03`](../讲透RL/03-RLHF-DPO-GRPO.md)

### 🛤 想搞推理优化 / 部署
→ [03 工程全栈](./03-工程全栈.md) → [`讲透Transformer/09 推理优化`](../讲透Transformer/09-推理优化.md) + [`讲透KV Cache/`](../讲透KV Cache)

### 🛤 想了解 2026 LLM 前沿
→ [05 前沿](./05-2026前沿与开放问题.md) → [`讲透RL/07 全景地图`](../讲透RL/07-2026最新研究全景.md) + [`高效AI前沿`](../../../高效AI前沿-全行业热点地图.md)

### 🛤 想搞 LLM Agent
→ [02 能力地图 §Agent](./02-能力地图.md) → [`../../../../讲透宇宙/01-学/讲透Agent//`](讲透宇宙/01-学/讲透Agent)

### 🛤 想做 LLM 方向能力自评
→ [`讲透RL/09 §5.1`](../讲透RL/09-工业实践与能力建设.md) LLM 方向入门路径 + 项目

---

## 配套（项目内 LLM 完整生态）

- **架构**：[`讲透Transformer/`](../讲透Transformer)（13 篇，机制全解）
- **NLP 任务**：[`讲透NLP/`](../讲透NLP)（11+ 篇）
- **微调**：[`讲透微调/`](../讲透微调)（LoRA/QLoRA/PEFT）
- **Prompt 激活**：[`../../../../讲透宇宙/01-学/讲透Prompt//`](讲透宇宙/01-学/讲透Prompt)（ICL/CoT/结构化输出 + [激活LLM能力 5W3H 总纲](../../../../讲透宇宙/01-学/讲透Prompt//激活LLM能力-5W3H分析.md)；机制总结见 [激活大语言模型能力-总结](../../../激活大语言模型能力-总结.md)）
- **对齐 RL**：[`讲透RL/`](../讲透RL)（尤其 [03 RLHF/DPO/GRPO](../讲透RL/03-RLHF-DPO-GRPO.md) + [05 RLVR 极限](../讲透RL/05-RLVR的极限.md)）
- **Agent 应用**：[`../../../../讲透宇宙/01-学/讲透Agent//`](讲透宇宙/01-学/讲透Agent)
- **推理加速**：[`讲透KV Cache/`](../讲透KV Cache) + [`讲透Transformer/09`](../讲透Transformer/09-推理优化.md)
- **分布式训练**：[`../../../../讲透宇宙/01-学/讲透分布式AI系统//`](讲透宇宙/01-学/讲透分布式AI系统)
- **数据**：[`../../../../讲透宇宙/01-学/讲透数据//`](讲透宇宙/01-学/讲透数据)
- **公开课**：[`../../../../讲透宇宙/01-学/讲透公开课//06-CS336 语言建模从零造`](讲透宇宙/01-学/讲透公开课//06-CS336语言建模从零造·全解.md)（从零训 LLM 的最佳课程）
- **前沿追踪**：[`高效AI前沿`](../../../高效AI前沿-全行业热点地图.md) + [`前沿与媒体/02-后训练`](../../../前沿与媒体/02-后训练信息源专题.md)

---

## 更新日志

- **2026-08-13**：新建本目录作为 LLM 方向整合枢纽——00 LLM 是什么 / 01 完整生命周期 / 02 能力地图 / 03 工程全栈 / 04 训练数据 / 05 前沿。明确与 Transformer/NLP/微调/Agent 的边界，做"整合叙事 + 导航 + 补空白"。

<!-- csdiy-bridge -->
- csdiy 对应课程：CSE234: Data Systems for Machine Learning · 神经网络：从零到英雄 · 深度生成模型学习路线 · CMU11-667: Large Language Models: Methods and Applications · CMU 11-868: Large Language Model Systems · CMU 15-779: Advanced Topics in Machine Learning Systems (LLM Edition) → [bridge/人工智能](../../../../code领域/01-学习路线/csdiy/bridge/人工智能.md) · [bridge/机器学习系统](../../../../code领域/01-学习路线/csdiy/bridge/机器学习系统.md) · [bridge/深度生成模型](../../../../code领域/01-学习路线/csdiy/bridge/深度生成模型.md)
- 在哪学：[Andrej Karpathy（YouTube）](https://www.youtube.com/@AndrejKarpathy)
<!-- /csdiy-bridge -->
