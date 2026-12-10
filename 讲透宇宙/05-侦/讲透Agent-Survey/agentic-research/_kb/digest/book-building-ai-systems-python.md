---
unit: book-building-ai-systems-python
title: Building AI Systems with Python
type: book
source: books/building-ai-systems-python.md
level: 进阶
topics: [AI 全栈工程, RAG 工程化, tool calling 沙箱, agent 记忆三分类, 多 agent 失败模式, 幂等与 Saga, agent 评测 AL0-AL3, 漂移监控, 成本路由 small-first]
related: [book-building-agentic-ai-systems, book-agentic-ai-theories-practices, book-ai-security-engineering, book-mastering-langchain-langgraph]
---
# 面向「要上线」的 AI 工程全书拆解（NumPy 基线→agent 整机→MLOps→六个行业 playbook）
Martin Hander（Apress 2026）447 页七部 38 章详解＋批判评估＋20 条 agent 启示，核心信条 "boring is beautiful"（L8）。给要判断「哪章纪律可抄、哪段代码不可信」的 agent 当导航；页码＝PDF 物理页（L26）。

## 根本价值
解决「AI 系统从 notebook 到生产的完整纪律链」。独特之处：①agent 线（Ch18-25）把架构/记忆/工具/多 agent/可靠性/评测逐件写成可验证工程；②四份书件中唯一带独立验收记录（L689-700，要点见局限节）；③每章批判性评估钉版原书缺陷。

## 关键结论
- 五件事契约：契约（schema 化输入输出）＋训练/评估/运营/安全四故事，缺一不成系统（L12）。
- prompt 是版本化接口：「system prompt is a configuration file, not a poem」；解析失败走 repair，绝不静默 coerce（L212-213、L219）。
- RAG 反营销钉版：检索质量「由 embeddings、chunking、reranking 决定，远多于选哪家向量库」；三视图评测 retrieval/grounding/answer＋约 50 条 golden questions 进 CI（L226、L229）。
- 工具调用：plan→validate→execute→synthesize，错误回喂 planner 重规划；子进程沙箱「not a security boundary」，真边界要容器/microVM/WASM（L241-244）。
- 安全立场句：「Treat user content as untrusted and tools as capability boundaries」；PII 用 HMAC 假名化；DSR 删除要日志＋向量索引两边删（L269、L274-276）。
- agent＝三角色＋四策略：Planner/Executor/Controller，ReAct/Reflexion/ToT/GoT 可插拔；LLM 抽象成 `llm_plan()` 纯函数可换桩；controller 五职责（硬预算/打分/加固/trace/可恢复）；信任杀手＝独白泄漏＋循环失控（L289-299）。
- 记忆三分类：episodic/semantic/procedural 各配处理与 TTL；rank_score＝sim×时间衰减×weight；「Compress or Die」保最近 K 轮原文；换 embedder 后全量重嵌入（L310-315）。
- RL 铁律：硬约束放 reward 之外（软惩罚会被学会绕过），编成程序化检查硬停机（L164、L169）。
- 确定性四件套：幂等键（凡改外部状态的工具必收）；约束解码三档 Tier A/B/C「No schema → no call」；Saga＋Outbox；decorrelated jitter 重试（L367-370）。
- agent 评测按自主度分层：AL0-AL3；晋级门禁＝目标 slice 上 AL2+ 成功率而非总体准确率；宣称胜利前过五查（L386、L391）。
- 运维两支柱：漂移五类监控（PSI 阈值、prompt-hash 哨兵）；成本 small-first 路由（小模型胜 ≥80% 且不伤安全就收缩大模型份额，门禁＝success@budget）（L460-463、L480、L484）。
- playbook 精髓：分析 copilot 让模型只在声明式清单里选择、SQL 由自有代码编译——结构不可幻觉；autonomous ops＝runbook 状态机内置刹车，LLM 只挂计划与叙述、拿不到钥匙（L605-612、L638）。
- 文末 20 条启示：聪明关进纯函数、生产线钉版本 never "latest"、成本可路由等（L663-684）。

## 去哪查
- L1-26 文首约定＋全书脉络：五件事契约、七部结构
- L30-111 Part I（Ch1-5）地基：基线与 leakage、数据管道、评测五层、工程底盘与薄 CLI、优化四杠杆
- L113-173 Part II（Ch6-10）架构：Transformer/KV cache、diffusion 护栏、CLIP/音频、经典双塔/面板/异常检测、RL/RLHF
- L175-281 Part III（Ch11-17）LLM 工程：LLM 心智模型、量化/QLoRA/蒸馏、prompt 即接口、RAG、tool using、评测可观测、负责任 AI
- L283-430 Part IV（Ch18-25）agent 整机：架构三角色、记忆、工具环境与安全闸、多 agent＋失败模式表、可靠性、评测、上生产、serving
- L432-506 Part V（Ch26-29）运维：性能、漂移五类＋OTEL、成本、合规五件套（Evidence Pack/红队/model card）
- L508-562 Part VI（Ch30-32）边缘与企业：ExecuTorch/ONNX/TensorRT、企业双源 RAG、GenAI 安全（Ed25519 验签/C2PA）
- L564-659 Part VII（Ch33-38）行业 playbook：helpdesk、代码助手（永不写 main）、分析 copilot、电商、autonomous ops、企业搜索
- L663-684 对 Agent 设计的启示：20 条带页锚
- L689-700 验收记录：16 处更正＋Early Release 痕迹

## 何时来查
- 问「agent 记忆/工具沙箱/多 agent/可靠性怎么做」→ 先读本 digest，再读 L283-430
- 问「agent 评测与自主度分级、上线门禁」→ L378-395
- 问「prompt/输出解析/评测纪律」→ L207-265
- 问「这本书可信度、哪些代码能抄」→ 先读 L689-700，再看各章批判性评估

## 局限与勘误
- PDF 文本层代码大面积空洞化，不可直接复跑、须依赖 GitHub 源码仓（L43、L301、L374）。
- 原书 Early Release 痕迹：Ch25 标题 "(Rewrite with Code)"、Ch32 残留改写口吻、Ch6 审稿人意见缝进正文、Ch1 段落重复（L43、L125、L700）。
- 内容时滞：VLM 缺席停在 CLIP 时代（L145）；无 plan-and-execute/computer-use（L301）；serving 章无 KV cache 量化/prefix caching（L428）；torchdata DataPipes 已弃仍主推（L60）。
- Ch37 allow-list 按首 token 判断可被 `python -c` 绕过、审批 API 无鉴权——源件自认演示骨架边界（L641）。
- 验收记录（L689-700）：验收通过；177 锚全扫描＋约 110 处抽验、更正 16 处（删 ReAct「覆盖 80%」等无出处数字）。
