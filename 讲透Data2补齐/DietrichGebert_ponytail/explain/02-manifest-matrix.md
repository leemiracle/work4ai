# 02 manifest 矩阵：四份清单的深浅悬殊

> 锚说明：本文四主角为仓根 `plugin.yaml`、`opencode.json`、`gemini-extension.json`、`plugin.json`（根），辅以 `package.json`、`skills/plugin.json`、`.grok-plugin/marketplace.json` 及各 dotfile manifest。行号锚以各文件自身计，JSON 键名以原文为准。

## 角色定位

一个 npm 包装了**至少十份 manifest**，每一份面向一个（或一族）宿主的发现机制。这个仓的核心工程约束是：宿主清单格式没有公约数——Hermes 要 YAML 全量声明、Gemini 只要一个上下文文件名、Grok 的技能系统读子目录 manifest、OpenCode 靠约定目录自动加载。于是仓根摆开四份深浅悬殊的清单：`plugin.yaml` 17 行全量声明、`opencode.json` 一行 schema 空壳、`gemini-extension.json` 五键薄适配、`plugin.json` 一键占位。它们共同回答"这个宿主怎么发现 ponytail"，而**真正的功能接线（入口、钩子、命令）一份都不在 manifest 里**——全在目录约定与共享内核中。

manifest 矩阵是多宿主策略的最外层：每个宿主一条最小适配，规则正本只有一份（AGENTS.md/SKILL.md），manifest 只负责"指路"。

## 内部结构

**plugin.yaml（Hermes Agent，全量声明）**。四份中最重：`name`/`version: 5.3.3`/`description`/`author` 四个元信息字段，加三个 provides 列表——`provides_hooks` 两项 `pre_llm_call`、`pre_gateway_dispatch`，`provides_commands` 与 `provides_skills` 各六项（ponytail、review、audit、debt、gain、help）。这是唯一把能力**枚举**出来的 manifest：Hermes 的插件系统按清单调度钩子与命令。tests/hermes-plugin.test.js:50 用 `assert.deepEqual` 把清单与运行时实际注册的技能/钩子/命令、package.json 版本逐一对表——清单漂移直接红。INSTALL.md:129 还记录了 Hermes 安装检查的已知缺陷（"plugin.json declares an unsupported or missing Agent Plugins schema"，上游 NousResearch/hermes-agent#125937 修复中，届时手 clone 到 `~/.hermes/plugins/` 照常从 plugin.yaml 加载）。

**opencode.json（schema 空壳）**。全文只有 `{"$schema": "https://opencode.ai/config.json"}` 一个键。OpenCode 的插件发现**不走这份文件**：本地开发时 OpenCode 2 自动加载 `.opencode/plugins/index.js`（见 01 篇），npm 安装时用户自己的 opencode.json 写 `{"plugins": ["@dietrichgebert/ponytail"]}`，宿主经 package.json 出口找到插件定义。这份空壳的价值只剩给编辑器/宿主一个 schema 锚——四份 manifest 中"最浅"的极端样本：**注册职责完全让渡**，文件存在的意义近乎仪式。

**gemini-extension.json（单字段薄适配）**。五个键里四个是元信息（name/version/description），唯一的**功能**键是 `"contextFileName": "AGENTS.md"`——把仓根 AGENTS.md 指为 Gemini 每会话常开上下文。tests/gemini-extension.test.js 头注释（L2-6）把这叫 "a single thin manifest that reuses the repo's existing files"：命令复用 `commands/*.toml`、技能复用 `skills/`，manifest 一行不重复。测试做四件事：manifest 存在且版本 pin 死（L11-12 注释 "Floating refs are a supply-chain footgun"，正则 `^\d+\.\d+\.\d+$`）；复用文件真实存在；AGENTS.md 里三条规则金丝雀（`lazy senior`、`validation at trust boundaries`、`shortcut: <the limit>, <when to upgrade>`）——"contextFileName 指的文件必须真带规则，不能只是存在"（L35-38）；以及**故意不发** `hooks/hooks.json`——Gemini 会自动加载该路径，而 ponytail 的生命周期钩子用的是 Claude/Codex 事件名，上了也白上还可能出错（L24-27 注释，INSTALL.md:105 同口径）。

**plugin.json（根，一键占位名）**。全文 `{"name": "ponytail"}`。消费者是 **Grok Build** 的原生技能系统：tests/grok-plugin.test.js:12-18 断言它没有 hooks、没有 mcpServers，且仓内不存在 `hooks/hooks.json`——头注释（L2-3）说明原因："Lifecycle-hook stdout is passive in Grok"，所以这个适配器**必须不注册任何钩子**，纯技能驱动。它的兄弟是 `skills/plugin.json`（三键：name/description/`"skills": "."`）——`.grok-plugin/marketplace.json` 的插件条目 `source: "./skills"` 指向它，tests/grok-plugin.test.js:29-32 断言 marketplace source 不能是 "./"（Grok 拒绝仓根，直装可以、市场不行），子目录里的 plugin.json 与之配对。**同一个 Grok，两种安装路径，两份 manifest 配合**——根占位管直装、子目录版管市场。

**package.json（双出口）**。`main` 与 `exports` 的两个出口（`.` 与 `./plugin`）全部指向 `./.opencode/plugins/ponytail.mjs`（01 篇入口）。双出口的意义：`main` 服务老式 require/工具链，`exports` 的具名出口 `@dietrichgebert/ponytail/plugin` 给显式按名引入的宿主。`files` 白名单 11 项精确圈定发布物（AGENTS.md、hooks/、skills/、.opencode/、.qoder/、.qoder-plugin/、pi-extension/ 排除其 test/、scripts 三件、LICENSE）——manifest 群里的 dotfile 目录随之进入 npm 包。`pi` 节（extensions/skills 两键）是 pi 宿主的声明内嵌，keywords 里 `opencode-plugin`/`pi-package`/`qoder` 直接标注目标生态。

背景全景：除这四份外还有 `.claude-plugin/plugin.json`（Claude Code，hooks 指向两个 JSON、types 指向 band 类型、userConfig 四项——见 05 篇）、`.codex-plugin/plugin.json`（复用 claude-codex-hooks.json，另有 interface 节带 displayName/defaultPrompt/brandColor 等 GUI 元数据）、`.qoder-plugin/plugin.json`（skills/rules/hooks 三指针）、`.devin-plugin/plugin.json`（纯元信息）、`.kimi-plugin/plugin.json`（systemPromptPath 指 AGENTS.md + skills，无钩子——tests/kimi-plugin.test.js:5-7 注释 "Kimi turns skills into slash commands itself"，且 AGENTS.md 必须 <32KB 否则 Kimi 不读）、`.grok-plugin/marketplace.json`、`.github/plugin/plugin.json`。深浅光谱从 17 行全量到 1 键占位，正是宿主发现机制差异的化石层。

## 外部连接

- **plugin.yaml → Hermes**：`pre_llm_call`/`pre_gateway_dispatch` 两个钩子名是 Hermes 事件词汇表；commands/skills 六项与 pi-extension 注册名严格同集（tests/hermes-plugin.test.js:62）。
- **gemini-extension.json → AGENTS.md + commands/*.toml + skills/**：Gemini 按目录自动发现命令与技能，manifest 只补 contextFileName；Qwen Code 复用同一扩展（INSTALL.md:107），但档位不跨会话持久（无生命周期钩子）。
- **plugin.json + skills/plugin.json + .grok-plugin/marketplace.json → Grok**：三件套闭环——市场清单指子目录，子目录 manifest 声明 `"skills": "."` 技能即本体。
- **package.json → OpenCode/pi/npm**：双出口供插件加载器；`pi` 节供 pi 宿主；files 白名单决定哪些 dotfile manifest 能到用户机器。
- **各 manifest → tests/\*-plugin.test.js**：每份 manifest 配一份冒烟测试，manifest 的真实消费者之一是 CI。

## 数据流

以 Gemini 安装为例的发现流：`gemini extensions install <repo-url>` → 宿主读 gemini-extension.json → version pin 校验 → `contextFileName` 指向 AGENTS.md → 每会话把 AGENTS.md 常开注入 → 目录扫描发现 commands/*.toml 注册命令、skills/ 注册技能 → 规则注入路径与 hooks 宿主完全不同（无钩子、无档位切换、无 statusline）。

以 Grok 市场安装为例：宿主读 .grok-plugin/marketplace.json → `source: "./skills"` 收敛到子目录 → 读 skills/plugin.json → `"skills": "."` 即技能目录 → 六个 SKILL.md 成为 Grok 原生技能，靠 description 里的触发词（"Use on any coding task…"）自动唤起。全链没有一行 JS 运行时代码参与发现。

Hermes 流则相反：plugin.yaml 的 provides_* 被宿主解析后，`pre_llm_call` 钩子在每次 LLM 调用前触发宿主侧约定入口，规则注入由宿主回调完成——manifest 即调度表。

## 设计决策

- **深浅各按宿主语义，不追求统一格式**：Hermes 枚举能力因为它的调度器需要；Gemini/Grok 极简因为它们靠目录自动发现；OpenCode 空壳因为发现机制在约定目录。统一反而要造中间层，违背 ponytail 自己的 YAGNI 教义。
- **manifest 只指路不载规则**：唯一例外倾向是 Kimi 的 systemPromptPath，但它也只指向 AGENTS.md 而非内嵌文本。规则单源铁律贯穿到 manifest 层。
- **版本 pin 是安全决策**：gemini-extension.test.js:11-12 把浮动引用定性为 supply-chain 隐患，四个版本化 manifest（gemini/.claude-plugin/.codex-plugin/.github/plugin）都锁 `^\d+\.\d+\.\d+$`；Kimi 不读版本字段就干脆不写（kimi-plugin.test.js:5-7），避免卷入发版流程。
- **负面能力也要声明**：Grok 适配器的测试断言的是**没有** hooks——"必须不注册钩子"与"必须注册钩子"同等重要，被动 stdout 语义下钩子是负资产。
- **测试即 manifest 文档**：每份 manifest 的消费契约写在对偶测试的注释里（为什么薄、为什么 pin、为什么不发钩子），后来者读测试胜过读 INSTALL。

## 新人提示

- 新增宿主时的判断顺序：先查宿主是否有**目录自动发现**（有 → manifest 只补差异键）；再查钩子事件名是否兼容 Claude/Codex 词表（不兼容 → 学 Gemini 明确不发 hooks.json）；最后才考虑写全量清单（仅当宿主按 manifest 调度）。
- 改 `provides_*` 列表必须同步 pi-extension 的 registerCommand 集合与 commands/.opencode/command 双载体（tests/hermes-plugin.test.js、tests/commands.test.js 两道闸）。
- 发版时版本号要同步的 manifest：package.json、plugin.yaml、gemini-extension.json、.claude-plugin、.codex-plugin、.qoder-plugin、.devin-plugin 等——scripts/check-versions.js 专门核对，漏一个测试就红。
- opencode.json 空壳别"顺手补全"——它不承载注册，加键只会制造第二事实源。
- Grok 双 manifest（根占位 + skills 子目录）是同一个宿主的两条安装路径，动 skills/plugin.json 前先读 grok-plugin.test.js 的 marketplace 断言。
