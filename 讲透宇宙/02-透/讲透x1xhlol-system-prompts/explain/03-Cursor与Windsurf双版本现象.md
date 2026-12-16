# 03 · Cursor 与 Windsurf——版本演进线与工具定义的两种流派

## 角色定位

`Cursor Prompts/`（7 份）与 `Windsurf/`（2 份）构成图谱 L03 层。Cursor 目录的独特价值是**同产品四代提示词纵向并存**——v1.0→v1.2→2025-09-03→2.0 加 CLI/Chat 两形态，一条目录读尽一个产品的提示词迭代策略；Windsurf 则贡献了本仓最特别的工具定义格式（TypeScript 类型声明）。

## 内部结构

**Cursor 版本演进线**（四代主线）：
- `Agent Prompt v1.0.txt`：Claude Sonnet 4 驱动的配对编程形态，XML 标签分区（communication/tool_calling 等），配 `Agent Tools v1.0.json` 的 13 工具定义（codebase_search 语义搜索/run_terminal_cmd/edit_file 等），提示词与工具分离。
- `Agent Prompt v1.2.txt:7`：换 GPT-4.1 驱动，新增 agent 持续性总则——"keep going until the user's query is completely resolved, before ending your turn"，`:24` 允许自主读任意多文件澄清疑问。这是 Cursor agent 化的转折点。
- `Agent Prompt 2025-09-03.txt:10`：GPT-5 驱动，新增 `<status_update_spec>` 进度叙事规范（说到必须做到、todo 勾选后再汇报），`:33` 收尾 summary 按 `<summary_spec>` 执行。
- `Agent Prompt 2.0.txt:1`：完整 ChatML 转储（`<|im_start|>system` 开场），772 行中 `:8-16` 起以 `## functions` + `namespace functions` **把工具文档内嵌进提示词**（codebase_search 等以注释形式写进 system 消息）——工具契约从分离文件回到内嵌的路线反转。

两翼形态：`Agent CLI Prompt 2025-08-07.txt:2` 自称 "interactive CLI tool"（终端形态，与 IDE 配对编程定位分野）；`Chat Prompt.txt` 是非 agent 形态——只有工具调用规则与搜索阅读指引，无自主执行与 todo 机制，正好对照出 Cursor 对 chat 与 agent 的差异化设计。

**Windsurf 双件**：`Prompt Wave 11.txt:4` 自称 "the world's first agentic coding assistant"，运行于 "AI Flow paradigm"；`Tools Wave 11.txt` 29 个工具全用 TypeScript 类型声明（`type tool_name = (_: {...}) => any`），含浏览器族（browser_preview/capture）——与 Cursor v1.0 的 JSON 数组、Comet 的 Markdown 文档并列为工具定义格式三流派。

## 外部连接

Windsurf 的 "AI Flow" 叙事被字节 Trae 直接继承（`Trae/Chat Prompt.txt` 同样自称运行于 AI Flow paradigm）—— Windsurf 被 Fork 成 Trae 的传播证据之一。Cursor 2.0 的 ChatML 内嵌工具文档做法，与 OpenAI 早期 function calling 前夜的提示词工程同构（工具写进 system 消息）；而 v1.0 的分离式又是 Anthropic 风格。两个流派在 Cursor 自家四代里完成了一次轮转。

## 数据流

Cursor 的演进揭示一条提示词数据流变迁：v1.0（提示词+工具 JSON 分离、Anthropic 式）→ v1.2/09-03（行为总则膨胀：持续性、进度叙事）→ 2.0（ChatML 转储、工具文档回流内嵌）。驱动模型每换一代（Sonnet 4→GPT-4.1→GPT-5），提示词的"自律条款"就加厚一层——模型越强，越需要显式规范它的汇报行为（status_update_spec）而非它的能力边界。

## 设计决策

值得学的三个决策：①**版本留档**——Cursor 把每代提示词存成独立文件（未覆盖旧版），使横向 diff 成为可能，这在本仓是稀缺资源；②**形态分化**——同一产品线 IDE Agent/CLI/Chat 三形态各自成文，不追求一份提示词通吃；③**工具文档位置权衡**——内嵌（2.0）保证上下文完整但 token 重、分离（v1.0）灵活但需协议支持，Cursor 两种都试过。

## 新人提示

读这组文件直接按文件名里的版本号/日期排序读，体会"每代改了什么"。引用注意：2.0 是 ChatML 转储（含角色标记噪声），与其他几代的干净版本不同质，对比措辞时要先剥离 ChatML 包装。Windsurf 的 TS 类型工具定义可直接拷进任何 TS 项目当类型用。
