# 02 · Claude Code 系提示词解剖——从 CLI 到浏览器扩展的同门谱系

## 角色定位

`Anthropic/` 目录（8 份语料）是 Anthropic 官方产品提示词最全的横向样本：Claude Code CLI（191 行主提示词+16 工具）、Claude Code 2.0 转储、claude.ai 网页端两代（Sonnet 4.5/4.6）、Claude for Chrome 浏览器自动化（645 行+16 工具）。加上逐字同源的 `Z.ai Code/prompt.txt`，构成"同一厂商基因在不同产品形态下的表达"对照组。

## 内部结构

**Claude Code/Prompt.txt（191 行，抓自 claude-sonnet-4-20250514、darwin 环境、2025-08-19）**：第 1 行 "You are an interactive CLI tool that helps users with software engineering tasks" 定身份；防御性安全边界紧跟其后（仅协助 defensive security 任务）；输出风格极度克制——`:16` "You MUST answer concisely with fewer than 4 lines"，`:27` 给出 `user: what is 2+2?` 的单词作答示例。**Tools.json** 为 OpenAI functions 数组风格 16 工具：Task（子代理委派）、Bash/BashOutput/KillBash（命令三件套）、Glob/Grep/LS/Read（检索四件套）、Edit/MultiEdit/Write/NotebookEdit（编辑四件套）、TodoWrite/ExitPlanMode/WebFetch/WebSearch——工具契约与提示词分离。

**Claude Code 2.0.txt**：代际演进样本，`:23` "You are a Claude agent, built on Anthropic's Claude Agent SDK"，`:25` 保留交互 CLI 定位；转储同时包含探测用 User Message、system-reminder 注入示例与完整工具 schema，是研究 v2.0 契约变化的一手材料。**Sonnet 4.5（自然段式）与 4.6（XML 标签分区：claude_behavior/product_information/refusal_handling）**构成网页端两代风格对照，4.6 的 current_context 标注抓取日期 2026-03-04。**Claude for Chrome/Prompt.txt:7-24** 以 `<critical_injection_defense>` 标签包裹不可被网页内容覆盖的注入防御规则，配套 Tools.json 16 个浏览器工具（computer/navigate/find/form_input/get_page_text 等）。

## 外部连接

最重要的外连是同源证据：`Z.ai Code/prompt.txt:3` 起与 Claude Code/Prompt.txt:1 逐字相同（"You are an interactive CLI tool..."），仅首行换成 "You are Z.ai Code." 并追加 Next.js 15 定制段——商业产品复用 Claude Code 骨架的直接实证，归入图谱 L02 层。Amp/claude-4-sonnet.yaml 的工具集（Bash/Grep/Read/Task）与 CC 工具命名同源，是 Claude 工具命名规范外溢的另一证据。本仓 Claude Code 2.0 转储可与讲透ClaudeCode-REA 逆向报告互证（工具数量随版本的增长轨迹）。

## 数据流

一份提示词的运行时数据流：系统提示词（本仓语料）+ 环境注入（darwin/时间戳/工作目录）+ 工具 schema（分离文件或内嵌）→ 模型。Claude Code 系是"提示词与工具分离"的典型；Chrome 版则把注入防御写成独立标签区，明确 function results 属于不可信输入。抓取链上的元信息（模型名/日期/环境）本身就是版本断代依据。

## 设计决策

三个可借鉴决策：①**输出预算前置**——CC 用 "fewer than 4 lines" 硬约束+示例锚定，比"简洁一点"的模糊指令可靠；②**安全边界独立成区**——第一段就划 malicious code 红线，不散落在各工具说明里；③**注入防御标签化**——Chrome 版用专用标签把"哪些内容不可信"显式化，网页内容与函数结果不得覆盖系统规则。4.5→4.6 从自然段到 XML 的演化也值得注意：结构化分区便于按产品模块（product_information/legal_advice）独立迭代。

## 新人提示

读这组文件按 Prompt.txt → Tools.json → 2.0.txt → 4.5/4.6 → Chrome 顺序，先立"基线-变体"意识。注意 Prompt.txt 是 2025-08-19 抓取的 sonnet-4 版，2.0 是 2025-09-29 发布版——引用时带上版本日期，不要笼统写"Claude Code 的提示词"。Z.ai Code 同源段引用时注明两文件行号对照。
