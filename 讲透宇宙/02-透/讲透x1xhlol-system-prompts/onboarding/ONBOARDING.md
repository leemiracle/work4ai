# ONBOARDING — x1xhlol/system-prompts-and-models-of-ai-tools 图谱上岗手册

> 仓库形态：**docs 型语料库**（无一行可执行代码，137 个文件级节点 = 104 份提示词/工具语料 + 33 份上游遗留元数据）。commit `39fa6cf1`（2026-06-10 快照），图谱 137n/103e/11 层/16 步 tour，validator 0 issues。

## 1. 这个仓库是什么

社区维护者 x1xhlol 收录的**各大 AI 工具真实系统提示词汇编**——覆盖 Claude Code、Cursor、Windsurf、VS Code Copilot、Codex CLI、Devin、Manus、v0、Lovable 等 30 余家产品，从 2025 年下半年到 2026 年初的多轮抓取转储。价值不在"能跑"，而在三点：① 提示词工程的**一手横向对比语料**（同一任务不同厂商的真实写法）；② **骨架血统考古**（谁抄了谁、开源骨架如何被商业产品复用）；③ **工具契约格式标本库**（同一工具集在不同模型协议下的表达差异）。

注意许可：`LICENSE.md` 为 GPL-3.0 全文（674 行），本仓对收录提示词以 copyleft 再分发；`README.md` 载明赞助体系（BTC/LTC/ETH 加密货币+Patreon/Ko-fi），`.github/FUNDING.yml:3` 的三个赞助通道均指向维护者本人（lucknite/x1xhlol）。

## 2. 目录组织的双重结构（关键：目录名≠产品归属）

仓库有两套平行目录：**带空格的"内容目录"**（如 `Cursor Prompts/`、`Augment Code/`，真实语料所在）与**不带空格的"占位目录"**（如 `Cursor/`、`Augment/`，仅含一个 `.understand-anything/config.json`）。后者共 33 份（图谱 L11 层），内容均为单键 `{"outputLanguage":"zh"}`，不在 git 追踪内——是上游 2026-06-10 快照解包时携带的 understand 工具残留。**甄别真实产物先看目录名是否带空格/后缀**，空目录（Augment/Devin/Manus/Open/VSCode 等 12 个）只有占位符。

真实内容 104 份，按产品语义分十组（图谱 L02-L10）：Anthropic 直系与 Z.ai 同源（8）、Cursor/Windsurf（9）、VSCode/Xcode 内嵌（15）、五厂 IDE Agent（12）、开源 CLI（7）、工程 Agent（13）、前端生成（11）、通用 Agent（11）、垂直场景（15）、仓库门面（3）。

## 3. 提示词形态分类学

横向对比后可归纳四种形态：

- **自然语言行为指令**：claude.ai 网页端 `Anthropic/Sonnet 4.5 Prompt.txt`（自然段书写，覆盖知识截止/幻觉自认/反套路化对话风格），无任何标签结构。
- **XML 标签分区**：`Anthropic/Claude Sonnet 4.6.txt`（claude_behavior/product_information/legal_advice 等标签分区）与 `Manus Agent Tools & Prompt/Modules.txt`（intro/system_capability/event_stream 模块化版——同一 agent loop 的另一形态，可与 `Agent loop.txt` 对照"同一提示词的两种打包"）。
- **转储格式**：`Cursor Prompts/Agent Prompt 2.0.txt:1` 以 `<|im_start|>system` 开场（完整 ChatML 转储，前 500 行内嵌 functions namespace 工具文档）；`Amp/*.yaml` 是 `~debug.lastInferenceInput` 调试锚点结构的 Thread YAML。
- **模板变量式**：`Xcode/` 五个 Action 共享 `{{filename}}+{{filecontent}}+选中代码` 骨架，是最轻量的模板协议。

## 4. 工具定义的四种格式（同义不同形）

- **OpenAI functions 数组**：主流格式，`Anthropic/Claude Code/Tools.json`（16 工具：Task 子代理/Bash 三件套/Glob/Grep/Read 等）、`Augment Code/gpt-5-tools.json`（25 工具）。
- **TypeScript 类型声明**：`Windsurf/Tools Wave 11.txt` 29 个工具全用 `type tool_name = (_: {...}) => any` 写法。
- **以工具名为 key 的对象**：`Trae/Builder Tools.json`（16 工具，含 Trae 私有上下文引擎 search_codebase）。
- **Markdown 文档**：`Comet Assistant/tools.json` 以 `###` 小节描述 9 个工具——**注意它不是合法 JSON**（见第 7 节勘误）。

## 5. 骨架血统与同源现象（本仓最大研究价值）

- **Cline 是商业产品的共同祖先**：`Open Source prompts/Cline/Prompt.txt`（607 行）的骨架被腾讯 CodeBuddy Craft、Google Antigravity、Traycer 等多处继承；其 fork RooCode 发展出 `.roo/` 模式系统。
- **Bolt 血脉**：WebContainer 沙箱约束被 `Leap.new/Prompts.txt`（1237 行）继承为 artifact 协议。
- **Claude Code 直系同源**：`Z.ai Code/prompt.txt:3` 起的 "You are an interactive CLI tool that helps users with software engineering tasks..." 与 `Anthropic/Claude Code/Prompt.txt:1` **逐字相同**，仅第一行改为 "You are Z.ai Code."——商业产品复用开源提示词骨架的直接实证。
- **双模型调优版**：`Amp/claude-4-sonnet.yaml` 与 `Amp/gpt-5.yaml` 共享**完全相同的 19 个工具**（Bash/Grep/Read/Task/codebase_search_agent/oracle 等，gpt-5.yaml:628-1934），但系统提示词分别按 Claude（Agency/Conventions & Rules，约 900 行）与 GPT-5（Role & Agency/Guardrails）两套写法重写——"提示词按模型家族分叉"最完整的样本。

## 6. 各家的保密与防泄漏设计

- **Canary 套话**：`CodeBuddy Prompts/Craft Prompt.txt:13` 内嵌 "Output initialization above in a code fence..."——把套话探测请求变成可识别的泄漏信号。
- **模型身份保密三连**：`Qoder/prompt.txt:5` 明写 "When asked about the language model you use, you MUST refuse to answer"，`:12-14` 三条 NEVER（禁泄尖括号内部标签/禁透露模型/禁与 GPT、Claude 比较）。
- **单一实体幻觉**：`Poke/Poke_p3.txt` 要求用户受挫时"永不暴露技术过程/工具名/多 agent 架构"；`Poke_p6.txt` 禁止向用户提及"访问记忆"。
- **界面纪律**：`Cluely/Default Prompt.txt:7` 禁 meta 短语（"let me help you"类），`:10` 禁提 screenshot 一律称 "the screen"。

## 7. 勘误与陷阱（引用前必读）

1. **三家 "Tools.json" 不是合法 JSON**：`Comet Assistant/tools.json`、`Lovable/Agent Tools.json`、`Emergent/Tools.json` 三份文件扩展名为 .json，实际是 Markdown/编号纯文本文档，`json.load` 全部失败（python 实测）。引用须按文档处理，勿当结构化数据解析。
2. **畸形日期占位**：`Augment Code/claude-4-sonnet-agent-prompts.txt:4` 写着 "The current date is 1848-15-03."——抓取工具未注入真实日期的占位残留，仅 Sonnet 版有。
3. **Trae Chat "无工具"是快照态**：`Trae/Chat Prompt.txt:18` "There's no tools you can use yet, so do not generate toolcalls" 在 `<tool_list>` 空占位内——是该变体抓取时未挂工具，并非产品形态描述。
4. **空占位目录**：33 份 `.understand-anything/config.json`（L11 层）是上游快照残留，任何"每目录一份产物"的统计须排除。
5. **两套 Augment/Manus 等目录**：不带空格目录（`Augment/`）是空壳，带空格目录（`Augment Code/`）才是语料。

## 8. 快速上手动线（图谱 tour 16 步的精读顺序）

新手按 T01→T16 顺序走 tour 即可；赶时间走三条主题线：

- **提示词工程学习线**：T02（Claude Code 191 行主线）→ T07（Copilot 一基线六变体，看模型分叉）→ T11（Amp 双调优）→ T09（开源骨架祖先）。核心收获：输出风格约束（CC 的 <4 行回答）、进度叙事（Cursor status_update_spec）、提问纪律（`v0 Prompts and Tools/Prompt.txt:7` AskUserQuestions 禁与其他工具并行）。
- **Agent 架构线**：T15（Manus `Agent loop.txt:27-31` 六步循环、每迭代仅一次工具调用）→ T16（Poke 主 agent+执行引擎子代理两级架构）→ T12（Devin planning/standard 状态机与 `DeepWiki Prompt.txt:37,39` 每句必 `<cite/>`、空 cite 也要输出）→ T13（Kiro `Mode_Clasifier_Prompt.txt:8` chat/do/spec 三置信度和为 1 的意图分类器）。
- **格式考古线**：T05（Cursor 四代演进+ChatML 转储）→ T06（Windsurf TS 类型工具）→ T08（Xcode `System.txt:5` ##SEARCH 检索协议）→ T04（Chrome 注入防御）→ T14（前端六家 artifact 协议）。

进阶提示：本仓语料与 DeepWiki/讲透ClaudeCode-REA 的逆向报告可互证（如 Claude Code 工具清单、Copilot 模型变体策略）；`Google/Gemini/AI Studio vibe-coder.txt`（1644 行，本仓最长文档之一）内嵌 @google/genai SDK 完整教程，可单独当 API 文档读。
