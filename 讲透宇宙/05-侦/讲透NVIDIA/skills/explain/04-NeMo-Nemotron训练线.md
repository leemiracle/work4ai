# 04 NeMo + Nemotron 训练线：Megatron 工程与语音/联邦两翼

## 角色定位

图谱把训练线拆两层：L07 NeMo 49 技能（nemo- 42 + mcore- 5 + nemoclaw 1 + launch-nemo-rl 1）与 L08 Nemotron 语音+NVFlare 15 技能（nemotron- 6 + nvflare- 9）。这条线不训练视觉，专攻**LLM/语音的工程化**：并行策略选型、配方开发、可观测插桩、检索、RL、联邦学习。

## 内部结构

L07 主力是 **nemo-mbridge 20 技能**（ls 实测），即 Megatron Bridge 性能工程箱：perf-parallelism-strategies（并行选型总纲）、perf-moe-comm-overlap / perf-tp-dp-comm-overlap / perf-expert-parallel-overlap（通信重叠三式）、perf-hierarchical-context-parallel、perf-sequence-packing、perf-cuda-graphs、perf-activation-recompute、perf-memory-tuning、perf-cpu-offloading、perf-moe-long-context / moe-vlm-training / moe-dispatcher-selection / moe-hardware-configs / moe-optimization-workflow（MoE 五式）、megatron-fsdp、resiliency、recipe-recommender、multi-node-slurm、mlm-bridge-training。总纲技能自述："Operational guide for choosing and combining parallelism strategies in Megatron Bridge, including sizing rules, hardware topology mapping…"（`skills/nemo-mbridge-perf-parallelism-strategies/SKILL.md:3`）。配套：automodel 配方开发四件（`skills/nemo-automodel-recipe-development/SKILL.md:3`）、relay 可观测十件（`skills/nemo-relay-get-started/SKILL.md:3`）、retriever 两件（`skills/nemo-retriever-mcp/SKILL.md:3`）、rl 四件、fabric 适配器两件、mcore 贡献流程五件（create-issue/linting/run-on-slurm（`skills/mcore-run-on-slurm/SKILL.md:3`）/split-pr/testing）与 launch-nemo-rl（`skills/launch-nemo-rl/SKILL.md:4`）。

L08 语音侧：`nemotron-speech` 路由"Formerly Riva"的 ASR/TTS/NMT NIM（`skills/nemotron-speech/SKILL.md:3-4`）；`nemotron-voice-agent-builder` 用 Pipecat/LiveKit 组装 Cascaded/Omni 语音 agent（`skills/nemotron-voice-agent-builder/SKILL.md:3`）；`nemotron-policy-generator` 为 Nemotron 内容安全护栏生成 BYO 安全策略（`skills/nemotron-policy-generator/SKILL.md:5`）；`nemotron-asr-finetune` 做域/语言适配。联邦侧九件：`nvflare-orient` 做咨询路由与所有权判定（`skills/nvflare-orient/SKILL.md:3`）、`nvflare-autofl` 优化既有联邦作业（`skills/nvflare-autofl/SKILL.md:3`）、convert-huggingface/lightning/pytorch 三转换器（`skills/nvflare-convert-huggingface/SKILL.md:3`：flare.patch(trainer) 打补丁即联邦）。

## 外部连接

`nemo-retriever` 用 NeMo Retriever 26.8.1 CLI 做文档摄入与查询（本地 LanceDB 索引，`skills/nemo-retriever/SKILL.md:3`），retriever-mcp 再包一层 MCP。mcore 五件是**向 Megatron-Core 上游贡献**的流程技能——这个仓库不只教"用"NVIDIA 栈，还教"回馈"栈。launch-nemo-rl 与 nemo-rl-* 四件接 RL 训练；nemoclaw-user-guide 是 agent 运行时指南。Brev 云实例在 nemo-rl-brev-etiquette 里再现（与 TAO 的 run-on-brev 同源异用）。

## 数据流

性能调优主线：症状（OOM/回归）→ perf-parallelism-strategies 按规格规则+拓扑映射选 TP/DP/PP/CP/EP 度数（`skills/nemo-mbridge-perf-parallelism-strategies/SKILL.md:3` 的 when_to_use 节）→ 逐项加载对应 perf 技能（comm-overlap/sequence-packing/cuda-graphs…）→ automodel-recipe-development 落成 YAML 配方 → multi-node-slurm 上集群。可观测线：relay-get-started 入门（`skills/nemo-relay-get-started/SKILL.md:3`）→ instrument-calls/typed-wrappers/context-isolation 插桩 → plugin-observability 出口。联邦线：orient 判定 → convert-* 转作业 → autofl 优化 → fed-stats/diagnose-job 监控。

## 设计决策

①**症状驱动组织**：mbridge 不按 API 而按"OOM/回归/慢"等性能症状组织技能，when_to_use 写在 frontmatter——发现效率优先；②**流程技能化**：mcore 五件把开源贡献礼仪（lint/测试/拆 PR）做成技能，工程文化显式化；③**命名继承**：nemotron-speech 明写 "Formerly Riva"，产品改名不改技能边界；④**转换器三件套对称**：HF/Lightning/PyTorch 三转换器同构，nvflare 的联邦化入口统一为 flare.patch——一个 API 名词统一三种框架的接入心智。

## 新人提示

训练线水深：先读总纲 perf-parallelism-strategies 再碰其余 19 个 mbridge；语音线从 nemotron-speech 路由进，不要直接跳 NIM 细节。注意 mcore 五件与 nemoclaw/launch-nemo-rl 都在 19 个 skills_without_results 清单里（benchmarks.json），它们是"无评测结果"重灾区——工程流程类技能难做 Tier-3 双跑测评，属结构性限制而非质量否决。
