# 03 hooks 共享内核：config / instructions / runtime / map 四模块

> 锚说明：`config.js` = `hooks/ponytail-config.js`（175 行）、`instructions.js` = `hooks/ponytail-instructions.js`（98 行）、`runtime.js` = `hooks/ponytail-runtime.js`（182 行）、`map.js` = `hooks/ponytail-map.js`（111 行），均以文件自身行号计。

## 角色定位

hooks/ 目录下有 8 个 JS 生命周期脚本（见 04/05 篇），但真正的架构脊柱是其中四个**无宿主副作用**的库模块：config（配置与模式词表）、instructions（规则正本→提示文本）、runtime（宿主嗅探与输出方言）、map（代码库地图）。它们是"写一次、全宿主跑"的公共底座——Claude/Codex 的 activate、mode-tracker、subagent 三个钩子，OpenCode 插件（01 篇）、pi 扩展、band 导入器（05 篇）全部 require 这同一组模块。多宿主战略之所以不失控，就是因为**宿主差异被压缩到 runtime.js 的输出方言层，其余逻辑共享**。

四模块的分工可以用一句话说清：config 告诉你"现在该是什么档"，instructions 给你"这个档的规则文本"，runtime 决定"用什么口音说给哪个宿主听"，map 补一句"这个仓里已有什么"。

## 内部结构

**config.js（175 行，16 导出符号）**。模式词表三个常量（config.js:16-18）：`VALID_MODES` 五档含 review，`RUNTIME_MODES` 四档不含——review 是一次性技能永不当默认/档位（#377），这个二分贯穿全仓。`normalizeMode` 只认运行档（config.js:20-24），`normalizeConfigMode` 放宽到五档，`normalizePersistedMode` 是两者之或（config.js:32-34）——读历史持久化值时容忍 review，写新值时拒绝。`isDeactivationCommand`（config.js:40-43）只匹配整条消息 "stop ponytail"/"normal mode"，注释解释了为何不子串匹配：曾有 "add a normal mode toggle" 这类普通请求把 ponytail 关掉。`isShellSafe`（config.js:50-52）是路径白名单 `^[A-Za-z0-9 _.\-:/\\~]+$`——把安装路径嵌进 shell 命令前的闸，敌意 clone 路径（引号/&/$/反引号）回落手工配置。默认档三级瀑布 env→config.json→'full'（config.js:80-105），三次文件读全部剥 BOM（config.js:94）。`getClaudeDir` 尊重 `CLAUDE_CONFIG_DIR`（config.js:71-74），`getQoderDir` 同理——状态目录按宿主可重定位。

**instructions.js（98 行，规则单源的守门人）**。`SKILL_PATH` 硬指 `skills/ponytail/SKILL.md`（instructions.js:9），`INDEPENDENT_MODES = new Set(['review'])`（instructions.js:8）。核心是 `filterSkillBodyForMode`（instructions.js:11-41）：剥 frontmatter 后逐行过滤——表格行按 `| **lite** |` 标签匹配档位；worked example 行要求 `- lite: "..."` **带引号值**才当档位专属，instructions.js:28-31 的注释解释了这个反直觉设计：不带引号检查的话，一条恰好以 "Full:" 开头的普通规则会在其他档被静默丢弃。`getPonytailInstructions`（instructions.js:77-92）：review 走独立分支只发一行指针（"Behavior defined by /ponytail-review skill"，instructions.js:80-82）；其余档拼 "PONYTAIL MODE ACTIVE — level: X" 头 + 过滤后的 SKILL 正文；SKILL.md 读不到时 `getFallbackInstructions`（instructions.js:43-75）回退到与 AGENTS.md 同文的硬编码规则——注释明说 "the same rules as AGENTS.md"，回退版与正本的同步由 tests 守护。

**runtime.js（182 行，宿主嗅探与五方言输出）**。宿主判定是**有序级联**（runtime.js:20-33）：`isCopilot`（`COPILOT_PLUGIN_DATA` 或 VS Code 的 `.vscode/agent-plugins` 路径特征，#528）→ `isCodex`（`PLUGIN_DATA`，排 Copilot 后）→ `isQoder`（`QODER_SESSION_ID`）→ `isCodeBuddy`（`CODEBUDDY_PLUGIN_ROOT`，#854）→ `isCursor`（`CURSOR_VERSION`，#817；runtime.js:27-33 注释解释它必须排最后：Cursor 只在 hook 进程环境设此变量，且同时会给 Claude 格式插件设 `CLAUDE_PLUGIN_ROOT`）。状态目录随之分派（runtime.js:35-42）。**双状态文件**（runtime.js:44-66）：共享 flag `statePath`（statusline 与无项目宿主读）+ 按项目 flag `projectStatePath`——项目路径 `path.normalize` 后 sha256 成文件名（runtime.js:51-57），隔离同机多仓并发（#662/#809），注释同时坦承局限：同仓两会话仍共享一档、分隔符替换 `_` 会把 `/work/a_b` 与 `/work/a/b` 撞名。`setMode` 双写两文件（runtime.js:60-66），`readMode` 项目 flag 优先（runtime.js:75-81）。Cursor 特例（runtime.js:83-102）：工作区存在 `.cursor/rules/ponytail.mdc` 常开规则时，钩子全部让位，只发 `cursorRuleNotice` 告知模型"规则已在规则文件里，档位切换不可用"——因为没有任何钩子能关掉常开规则，注入第二份会自相矛盾（#817）。`writeOut` 用 `fs.writeSync` 直写 fd 1（runtime.js:104-108），注释记录 #1043：macOS 管道写是异步的，钩子随即 `process.exit` 会带走未落盘的写。**`writeHookOutput`（runtime.js:110-168）是五宿主输出方言表**：Copilot 只在 SessionStart 读 `additionalContext`；Codex 拒绝 `systemMessage`（映射成黄色 warning 误读为错误，#605），改用 `hookSpecificOutput.additionalContext`，注释还留了 openai/codex#16933 的展望；Qoder/CodeBuddy 同 Codex 形状；Cursor 要 `additional_context`（下划线）且 UserPromptSubmit 需 `continue: true`；原生 Claude 裸 stdout，但 SubagentStart 例外必须 JSON（runtime.js:160-167）。

**map.js（111 行，零依赖代码库地图）**。头注释即其自白（map.js:9-10）："ponytail: regex, not a parser. Misses nested or dynamic definitions; a tree-sitter index is the upgrade if the map ever needs to be exact."——这行自标 shortcut 注释正是规则集自己规定的 `shortcut: <limit>, <when to upgrade>` 格式的自我实践。预算 `BUDGET` 默认 2000 字符（env `PONYTAIL_MAP_CHARS` 可调，map.js:16），`MAX_FILES` 4000（map.js:17）。文件清单优先 `git ls-files`（maxBuffer 提到 64MiB，map.js:40-43 注释：大仓会溢出 Node 1MiB 默认值且被误判"非 git 仓"），无 git 回退深度 6 的目录 walk（map.js:46-59）。六语言定义正则 PATTERNS（py/js/go/rs/rb/jvm，map.js:25-33），js 只认 `export` 开头的顶层定义。buildMap（map.js:75-107）三步：文件按 SHARED 正则（util/helper/lib/…）优先排序（map.js:79）保证预算紧张时共享代码先上；逐文件读前 64KiB 抽名字；**每目录一行**输出，目录内文件多于 8 个时每文件只留 1 个名字（map.js:98），单行 30 名截断、超预算整目录跳过并尾注 "(N more folders not listed)"（map.js:99-106）。

## 外部连接

四模块的消费方构成全仓依赖图的枢纽：

- config.js：activate（activate.js:13）、mode-tracker（mode-tracker.js:8）、instructions（instructions.js:6）、runtime（runtime.js:5）、band-import（band-import.js:11）、pi-extension（pi-extension/index.js:4-14）、ponytail.mjs（ponytail.mjs:26）——七处消费，模式词表单源。
- instructions.js：activate、mode-tracker、subagent（subagent.js:13）、ponytail.mjs、pi-extension 五处——**规则文本的唯一生产者**。
- runtime.js：activate、mode-tracker、subagent 三个钩子共用——宿主方言只写一遍。
- map.js：activate.js:67 以 `execFileSync` 子进程调用（3 秒超时、64KiB maxBuffer，超时静默放弃保规则注入，activate.js:66-71）；map.js:111 的 `require.main` 分支让它也能独立 CLI 运行（`node ponytail-map.js [root]`）。

反向依赖：map.js 不依赖任何兄弟模块（零依赖纯函数）；runtime 依赖 config 的 getClaudeDir/getQoderDir；instructions 依赖 config 的三常量/两函数——内核内部只有 config→无、instructions→config、runtime→config 的单向边，无环。

## 数据流

一次 Claude Code SessionStart 的内核协作流：宿主按 claude-codex-hooks.json 起 `node ponytail-activate.js` 子进程 → activate 先问 config（`getDefaultMode` 三级瀑布）拿到应开档位 → 交给 runtime（`setMode` 双写共享+项目 flag；`writeHookOutput` 按嗅探出的宿主选方言）→ 规则文本由 instructions 生产（`getPonytailInstructions` 读 SKILL.md 过滤档位行）→ map 以独立子进程生成 ≤2000 字符地图追加在规则后（activate.js:66-71）→ 全部内容经 `writeHookOutput` 一次写出。

档位切换流（UserPromptSubmit）：mode-tracker 解析提示词 → config 的 `normalizeMode` 判合法性 → runtime `setMode` 落盘 → instructions 产新档规则 → 按宿主方言回写。statusline 双脚本（05 篇）则只读 runtime 写下的共享 flag，与内核解耦。

## 设计决策

- **宿主差异集中在 runtime 一处**：五方言 if-链（runtime.js:110-168）看似土，但它把"每个宿主怎么说话"变成一张可读的表；新增宿主改一个文件加一个分支，其余内核零改动。
- **嗅探用环境变量级联而非配置声明**：钩子进程环境是宿主唯一可靠的自我暴露（Cursor 的 CURSOR_VERSION 只在 hook env builder 一处赋值，runtime.js:29-33）；顺序即优先级，注释把每步为什么排这里写满。
- **map 用正则自标 shortcut**：不上 tree-sitter 是明确的成本决策——地图只要"知道有什么存在，grep 自会找到文件"（map.js:80 注释），精确解析的收益不抵依赖与解析失败的复杂度；升级路径写在自标注释里，与 /ponytail-debt 的台账语义闭环。
- **同步 IO 走到底**：writeOut 的 fs.writeSync（#1043）、activate 的 execFileSync——钩子生命周期以 exit 收尾，异步写等于丢数据，这是被 issue 教训出来的铁律。
- **回退文本硬编码而非引用**：getFallbackInstructions 内嵌规则全文（instructions.js:43-75），SKILL.md 缺失（npm files 白名单裁剪、安装残缺）时兜底仍可用——代价是双份文本，由测试守护一致性。
- **每目录一行的信息密度设计**：map 的预算单位是"行"不是"文件"，目录名+名字列表正好喂给 LLM 做"reuse first"检索起点，名字够了，细节留给 grep。

## 新人提示

- 改模式词表只在 config.js:16-18 一处动手；加第六档要同步 RUNTIME_MODES、SKILL.md 的 Levels 表、instructions 的过滤、mode-tracker 的分支、pi 的补全列表——漏一处某宿主就静默不认。
- writeHookOutput 新增宿主分支时，先在该宿主真实会话验证 stdout 协议（Copilot 的"只在 SessionStart 读"这类语义只能实测），注释里的 issue 号就是实测记录。
- map 的输出预算是提示工程参数：调大前先想清楚每轮 SessionStart 都要付这笔 token；`PONYTAIL_MAP=0` 可整体关闭（activate.js:66）。
- runtime 的双 flag（共享+项目）写的时候永远双写（setMode），读的时候按需选——只读共享 flag 的 statusline 和读项目 flag 的 readMode 并存是有意的。
- instructions 的过滤规则改任何一条（比如表格正则），先跑 tests/hooks.test.js 里的 filterSkillBodyForMode 用例；"- Full: ..." 不带引号被当普通规则保留是特性不是 bug（instructions.js:28-31）。
