# AGENT-DESIGN.md — Agent 设计：逐项选择（全量档·骨架 v0.1）

> 状态：**骨架阶段**。维度框架已立；「选定方案/理由/书页出处/项目参照」四列待 15 本逐章详解（books/*.md）完成后回填并定稿。
> 用户裁决：逐项选择各配一句话理由（2026-11-26 确认）+ 必须结合各 agent 实际项目参考（2026-11-26 补充令）。
> 出处格式：「书名 p.N」（text/<id>.md 页锚）；项目参照格式：仓/文件路径。

## 设计维度清单（v0.1，从 15 本目录归纳，详解期可增补）

| # | 维度 | 关键决策点 | 主要来源书 |
|---|------|-----------|-----------|
| D1 | 定位与任务边界 | agent 解决什么 job-to-be-done；开放域 vs 封闭流程 | Dummies / Roadmap / Mesh |
| D2 | 模型与推理层 | 模型档位/路由；ReAct vs CoT vs 规划式推理；推理预算控制 | Building / Theories |
| D3 | Agent Loop 与 Harness | 循环结构；上下文窗口管理；系统提示词；压缩与断点 | Codex CLI / Claude Code / Building(harness engineering) |
| D4 | 工具层 | MCP vs 原生工具；工具 Schema 设计；工具数量与组合 | Building / LangChain / Enterprise Catalog |
| D5 | 记忆层 | 会话内状态；跨会话记忆；企业知识接入 | LangChain / Catalog / Data Engineering |
| D6 | 规划与任务分解 | 单 agent 深度优先 vs 计划-执行分离；动态重规划 | Theories / SDLC |
| D7 | 多 agent 协作 | A2A 协议；mesh 拓扑；团队角色分工；编排 vs 自组织 | Mesh / Building / Theories |
| D8 | 安全与信任 | 提示注入防御；权限模型；审计溯源；生产加固 | AI Security Engineering（整本） |
| D9 | 数据与知识底座 | RAG vs 微调；数据质量管线；元数据/catalog | Data Architectures / Data Engineering AWS / Catalog |
| D10 | 开发流程 | vibe coding 边界；spec 驱动；测试与 CI 纪律 | New SDLC / Claude Code / Codex CLI |
| D11 | 评测 | 离线 evals；在线监控；基准选择 | Theories / Codex CLI |
| D12 | 框架选择 | 自研 harness vs LangChain/CrewAI/AutoGen/SK/Strands/ADK | Building(框架对比章) |
| D13 | 部署与运维 | 云/边缘；可观测性；成本控制 | Building(cloud) / Data Engineering |
| D14 | 落地形态 | 个人助手/企业级/行业垂直（retail 先例） | Retail / Mesh(enterprise-grade) |

## 逐项选择表（回填区）

_待 15 本详解完成后逐行填写：每项 = **选定方案** ｜ 一句话理由 ｜ 书页出处 ｜ 实际项目参照（agent-repos/讲透AgentEco/ClaudeCode-REA 等本机资产实证）_

## 实际项目参照系（候选资产池）

- **Claude Code 逆向**（work4ai/讲透ClaudeCode-REA/）：agent-loop/tools 80/权限/hooks/subagent/skills 一手机制
- **agent-repos 2554 仓知识库**：DeepWiki 1325 + repo-docs 1198（openclaw/superpowers/skills 生态等）
- **讲透AgentEco 114 仓**：AgentEco 生态横切
- **本机 understand 图谱线**：agentscope/camel/MetaGPT/AgentScope 等全链产物
- **ZJU-REAL 30 仓**（2026-11-26 新克隆）：Easel/ClawGUI/HugAgentOS 等 GUI-Agent 研究实现
- **cs-ai-agent / dsh-superagent-prototype**：本机 agent 系统实践
