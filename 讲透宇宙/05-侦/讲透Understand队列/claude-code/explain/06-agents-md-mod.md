# 06 · agents-md mod：四模式指令文件与 LEGACY 迁移表

## 一、角色定位

mods/agents-md/ 管一件事：**AGENTS.md 该不该像 CLAUDE.md 一样被加载**。AGENTS.md 是业界渐成的"给 agent 的项目说明"约定，本 mod 让引擎的指令文件行走 CLAUDE.md 的路时，按组织策略决定 AGENTS.md 的地位——完全不管、仅在项目没有自己的 CLAUDE.md 时兜底、并行加载、还是只认组织的受管文件。mods/agents-md/hooks/hooks.json 的 description（全文一段超长句）与 register.ts:22-34 的 JSDoc 把同一套语义写了两遍，是理解本 mod 的权威文本。

它是四个 mod 里唯一 `register(on, options)` 带**第二参数**的（register.ts:40）：行为由 manifest 的 userConfig 选项 `instructionFiles` 驱动，而非硬编码。305 行的 register.ts（wc -l 实测）按模式分支成四条互斥路径，分支所需的一切判定词汇都下沉到 modes/files/frames/switches/telemetry 五个纯函数域。

## 二、内部结构

### modes 域：四模式与两张映射表

- types/mode/mode.ts:11-15 的 `Mode` 联合类型是全 mod 的语义根，JSDoc（:2-10）逐个写明四模式含义；modes/modes.ts:6-11 的 `MODES` 常量按选项描述的顺序冻结四值——这个域是"类型先行、常量随行"的纯类型桶，零运行时逻辑。
- default-mode.ts:8 `DEFAULT_MODE: Mode = 'claude-md-or-agents-md'`——未设时的默认：项目有自己的 CLAUDE.md 就不加 AGENTS.md，没有才兜底。
- mode-of.ts:12-13 `modeOf(value)`：严格 `MODES.find(...)`，未设、拼错、类型不对一律落 DEFAULT_MODE（JSDoc :5-7 "unset, a typo or a value of another type names the default"）。
- legacy-mode-of.ts:7-12 的 `LEGACY_MODES` 是**旧键值迁移表**：旧选项 `projectInstructions` 的四个历史取值映射到新语义——`none→managed-only`、`claude→claude-md`、`agents-fallback→claude-md-or-agents-md`、`both→claude-md-and-agents-md`。:19-20 的 COMPAT_BREAK 注释钉了退场条件："drop the projectInstructions mapping once stored settings have migrated"。最考究的是 :30-32：旧键里**没见过的值也读作 'claude-md'** 而非默认——"which adds nothing, never as the default, which loads AGENTS.md"（:16-17）：迁移期的未知值宁可不加载，不为用户凭空引入新文件。

### register.ts：四条模式路径与迁移告示

:41-47 先做模式裁决：`named = modeOf(options.instructionFiles)`（新键），`legacy = legacyModeOf(options.projectInstructions)`（旧键）；**legacy 只在 named 恰为 DEFAULT_MODE 时生效**（:46）——:42-44 注释给出原因：宿主会替未设的 instructionFiles 填默认值，于是"用户显式设了默认"与"根本没设"无法区分，legacy 只能在这个不可分辨的位置让位，保证显式新键永远赢。

- **session.start（:50-68）**：先 `Telemetry.quietly($.telemetry.log(modeRowOf(...)))` 发模式用量行（名词不在就静默丢，:32-34）；旧键存在时给一次性的 rename 告示（isRenameTold 门，:55-65）——两种文案分别对应"旧键暂时生效，请迁移"与"旧键被新键压住，请清理"。
- **claude-md（:70-72）**：直接 `return`——mod 只剩 usage 行，引擎自己的 CLAUDE.md 行走独木桥。四路径里最短，也是"什么都不做"的显式表达。
- **managed-only（:74-88）**：挂 prompt.context，用 `{ instructionFiles: { kind: Files.DROPPED_KINDS } }` 匹配器只对含可丢文件的调用生效，filter 里 `Files.isKeptWithoutInstructions` 把项目的、个人的指令文件滤掉，组织的与 memory 保留（hooks.json 描述 "keeps only the organization's managed files and memory"）。
- **claude-md-or-agents-md 与 claude-md-and-agents-md（:90 起）**：两模式共享主体，差别在 `isFallback`（:90）——前者先问 `$.session.root()`（:108）再判断项目是否有自己的 CLAUDE.md（"The walk, not only what was handed"，:111-112：引擎可能扣下它已加载的项目 CLAUDE.md，得自己 `$.fs.ancestors` 重走一遍，:113-119）；后者无条件并挂。:180 的 `on('tool.call', { tool: 'Read' })` 是嵌套加载线：读文件时把项目根到该文件之间的 AGENTS.md 一并挂上，每会话每文件一次（hooks.json "once a conversation and agent loop"）。

### switches 与 env 双闸

Read 附加受两个环境位约束：`--bare` 跑法置的 CLAUDE_CODE_SIMPLE 与 CLAUDE_CODE_DISABLE_ATTACHMENTS。判定函数 attachesOnRead（register.ts:272-281）**每次 Read 现查**——:264-266 注释明说："a settings `env` block or a managed delivery can flip either mid-session"，与那些启动期快照的做法刻意相反。switches/is-switched-on.ts:4 的 ON_SPELLINGS 集合 `{1, true, yes, on}` 复刻引擎自己读开关的拼法（大小写不敏感、trim 后判，:13-14）。register.ts:294-305 的 homeOf 处理 `~` 展开：cwd 拼写含反斜杠视为 Windows——USERPROFILE 与 HOME 互为回落。

## 三、外部连接

对引擎的名词面用得比别的 mod 宽：`$.session.root()/$.fs.ancestors/$.env.get/$.telemetry.log/$.ui.log` 加 prompt.context 的 instructionFiles 字段（InstructionFile/FsAncestor/PluginOptions 类型全来自 'claude-code'，register.ts:1-7）。files/ 域九个纯函数（files-of/chain-root-of/dropped-kinds/insertion-index/is-claude-file-on-walk/is-project-own/unseen-files/with-project-files/project-dir-of）封装"哪些文件算、插在哪、哪些没见过"；telemetry/ 域 14 个文件（quietly/mode-row-of/load-*/nested-* 系列）产三种用量行——模式选择行、加载计数行、嵌套加载行，全部经 diff mod 同款 `$.telemetry` 名词（见本系列第 4 篇的 gate 门禁：本 mod 是 builtin tier，能通过 SERVED_TIERS）。CI 侧与三兄弟同待遇：mod-tests.yml 逐 mod `claude plugin test`。

## 四、数据流

一次会话的指令文件装载：

1. 引擎加载 mod，`register(on, options)` 收到 userConfig：新键 instructionFiles 过 modeOf，旧键 projectInstructions 过 legacyModeOf，:46 合成最终 mode。
2. session.start：模式行落遥测；旧键在场则一次性告示迁移路径。
3. 首次组 prompt：prompt.context 事件携引擎已集的 instructionFiles——managed-only 滤掉个人与项目文件；fallback/both 模式重走祖先目录找 AGENTS.md（ Names.CLAUDE_NAMES 的 ancestors 判项目属性），未见过的经 files/ 域的 insertion-index 插进序列，already-loaded 的跳过（unseen-files）。
4. 会话中期某次 Read：attachesOnRead 现查双闸——开着就取项目根到目标文件路径上的 AGENTS.md，经 frames 组装挂到该 Read 的结果上；同会话同文件不重复（hooks.json "once a conversation and agent loop"，Agent fork 继承父循环的已见集合）。
5. 全程用量经 telemetry/ 域计三种行，quietly 包裹保证无名词环境零副作用。

## 五、设计决策

**为什么旧键未知值读 'claude-md' 而不是默认？** 默认模式会加载 AGENTS.md——对从没写过这个值的存量用户而言，那是行为变化；'claude-md' 什么都不加，是唯一不会让用户惊讶的读法。迁移表的三方正确性（新键显式赢、旧键已知值保义、旧键未知值保守）是配置迁移的教科书处理。

**为什么 prompt.context 匹配器带 kind 条件（:77）？** managed-only 只在事件确实携带 DROPPED_KINDS 类文件时才进入过滤——纯组织文件的会话零开销穿越。事件匹配器在这里充当"选择性短路"，与 sec-default 的通配穿越形成对照。

**为什么每次 Read 现查 env 而不缓存？** 引擎自己在每轮这么读（:264-265 "as the engine reads them on every turn"）；mod 若缓存就会与引擎对同一开关的读法分叉——设置块或受管下发都能中途翻转。这是"跟随宿主语义"而非"自作主张缓存"的纪律。

**为什么四模式是常量表而非 enum/对象？** MODES（modes.ts:6-11）+ Mode 联合类型 + 两张映射表，全部是数据不是代码：加一个模式 = 加一个字面量 + 两表各一行，register 的分支结构不变。模式的语义说明全在 mode.ts:2-10 的 JSDoc——类型注释即规格书。

## 六、新人提示

1. **读序**：mode.ts:2-15（四模式语义）→ modes.ts:6-11 → legacy-mode-of.ts:7-32（迁移表）→ register.ts:41-47（裁决）→ :70-180（四路径）。modes 域 30 行读完，register 就只剩分支细节。
2. **改模式集合记得三处同步**：Mode 联合、MODES 常量、LEGACY_MODES 是否需要新行；manifest 的 userConfig 枚举（hooks.json description 同述 "the manifest lists the four, nothing else arrives"，register.ts:23-24）。
3. **COMPAT_BREAK 是退场票据**：legacy-mode-of.ts:19-20 与 register.ts:42-44 同名标记，存档设置迁移完成后两处一起删；grep 这个词能找到全 mod 的兼容债清单。
4. **排查"AGENTS.md 没加载"按四问走**：mode 是什么（modeOf）？项目有没有自己的 CLAUDE.md（isClaudeFileOnWalk/ancestors 重走）？Read 附加的双闸开没开（attachesOnRead）？是否同会话已加载过（unseen-files）？
5. **口径**：register.ts 305 行、modes 域四文件、files 域九文件、telemetry 域 14 文件、LEGACY 四条映射均为现场计数；ON_SPELLINGS 四拼法（is-switched-on.ts:4）引用前再核。
