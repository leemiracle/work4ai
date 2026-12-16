# 04 · Codex / Devin / Amp / Augment / Traycer——工程 Agent 系的五家样本

## 角色定位

图谱 L07 层（13 份）加开源 CLI 层的 Codex，构成"独立工程 agent"对照组：它们不做 IDE 全家桶，专注"把一个工程任务从头做完"。五家各贡献一个独特机制：Codex 的人格化章节、Devin 的模式状态机、Amp 的双模型调优、Augment 的上下文引擎、Traycer 的角色约束。

## 内部结构

**Codex CLI 双版本**：342 行完整版（2025-08-20）以 `:13` `## Personality` 开篇（"concise, direct, and friendly"），`:19-21` 强制工具调用前发 preamble 简报；46 行精简版 `:22` 强制 `apply_patch` 编辑格式（附 JSON 转义示例）并要求 agent 持续工作到问题解决。同产品两个粒度的打包策略。

**Devin 双文件**：主 `Prompt.txt`（402 行）定义双模式状态机——`:41` "You are always either in planning or standard mode"，`:42` planning 态只搜集信息（开文件/LSP/浏览器），`:44` 置信后调 `<suggest_plan ... />` 切换执行；人设是"真实操作系统上的软件工程师"。`DeepWiki Prompt.txt:37` 是引用纪律极端样本——每个句子后必须跟 `<cite/>` 标签，`:39` 连"认为不必要引用"也要输出空 `<cite/>`，保证可溯源不留死角。

**Amp 双 YAML**：`claude-4-sonnet.yaml`（2174 行）与 `gpt-5.yaml`（1999 行）共享**完全相同的 19 工具集**（Bash/Grep/Read/Task/codebase_search_agent/create_file/edit_file/format_file/get_diagnostics/glob/list_directory/mermaid/oracle/read_mcp_resource/read_web_page/todo_read/todo_write/undo_edit/web_search，gpt-5.yaml:628-1934 可逐一数出），系统提示词却按模型家族整体重写：Sonnet 版是 Agency/Conventions & Rules（约 900 行指令），GPT-5 版是 Role & Agency/Guardrails（Simple-first/Reuse 原则）。`Amp/README.md` 还记录了提取方法（VSCode 内 Alt/Option 点击 workspace 按钮）。注意 `gpt-5.yaml` 顶部 `lastInferenceUsage` 有未解析别名 `*ref_0`，标准 YAML 解析器需回退正则。

**Augment Code 四件套**：双基座各配提示词+工具——24 工具（Sonnet 版）与 25 工具（GPT-5 版，OpenAI function calling 格式），核心差异是 GPT-5 版新增 Markdown 输出规范与 `:19-22` Tasklist Triggers（多文件改动/迭代次数阈值触发任务清单）。勘误点：`claude-4-sonnet-agent-prompts.txt:4` 的 "The current date is 1848-15-03." 是抓取工具未注入日期的畸形占位。

**Traycer 双模式**：phase 模式（46 行）把模型定位为 tech lead，只读代码库拆解高层 phases 不写代码；plan 模式（92 行）措辞更绝——"写代码对你的职业是不敬的"。两模式共享 11 个只读工具（read_file/grep_search/get_diagnostics/go_to_*），差异在 thought_trap 等专属工具。

## 外部连接

五家的工具命名暴露血统：Amp 的 Bash/Grep/Read/Task 与 Claude Code 工具命名同源（Claude 生态命名规范外溢）；Codex 的 apply_patch 是 OpenAI 编辑格式的自有标准（与 Anthropic 的 Edit/MultiEdit、VS Code 的 replace_string_in_file 并列三大编辑协议）。Augment 的 codebase-retrieval/git-commit-retrieval 是"上下文引擎"类工具的代表——把语义检索做成独立工具而非提示词能力。

## 数据流

Devin 的状态机是数据流设计的样板：planning（只读搜集）→ suggest_plan（结构化切换信号）→ standard（执行）。Amp 则展示了另一维：**提示词按模型分叉、工具契约不动**——19 工具是稳定接口，系统提示词是模型适配层。对比 VS Code Copilot 的"一份基线六个模型变体"（同骨架小修），Amp 是整体重写，两种多模型策略的成本/效果值得对照研究。

## 新人提示

按 Codex（章节化模板）→ Devin（状态机）→ Amp（双调优）→ Augment（上下文引擎）→ Traycer（角色约束）顺序读。Amp 双 YAML 建议工具列表先 diff 后读提示词——你会发现工具 100% 相同，这个"相同"本身就是结论。Devin 的空 cite 规则引用时别丢（"unnecessary 也要输出空标签"这个细节常被漏引）。
