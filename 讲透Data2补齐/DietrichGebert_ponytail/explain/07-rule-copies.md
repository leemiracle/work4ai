# 07 · 规则拷贝族与防漂移守卫：一份提示词的七次物理分身

> 锚定范围：`AGENTS.md`、`.agents/rules/ponytail.md`、`.clinerules/ponytail.md`、`.cursor/rules/ponytail.mdc`、`.github/copilot-instructions.md`、`.kiro/steering/ponytail.md`、`.qoder/rules/ponytail.md`、`.windsurf/rules/ponytail.md`、`scripts/check-rule-copies.js`、`scripts/check-versions.js`、`.github/workflows/test.yml`

## 一、角色定位

ponytail 的核心资产是一份「懒资深开发者模式」规则文本（人设+六档最小变更阶梯+永不削减清单，合计 30 行）。但 AI 编码宿主没有统一的规则入口标准：Cursor 读 `.cursor/rules/*.mdc`，Windsurf 读 `.windsurf/rules/*.md`，Cline 读 `.clinerules/`，Kiro 读 `.kiro/steering/`，Copilot 读 `.github/copilot-instructions.md`，Qoder 读 `.qoder/rules/`，通用生态读 `.agents/rules/`。规则拷贝族就是这份文本在七个 instruction-only 宿主的物理分身——「一份提示词装进不同 agent」哲学的物理体现。

这个族的最小化版本是裸拷贝：五份文件（`.agents/rules/`、`.clinerules/`、`.github/copilot-instructions.md`、`.qoder/rules/`、`.windsurf/rules/` 下的 ponytail.md）md5 完全一致（实测 `a7bdf895265a52f294512e548d70a80c`，均 30 行）——不是"内容相同"，是逐字节相同。另两份（`.cursor/rules/ponytail.mdc` 36 行、`.kiro/steering/ponytail.md` 35 行）因宿主要求 YAML frontmatter 多出头部，剥壳后正文与五份裸拷贝完全一致。七份拷贝构成图谱「宿主规则拷贝族」层的全部 7 个 document 节点。

配套两件防漂移守卫：`scripts/check-rule-copies.js`（75 行）防拷贝随时间漂移，`scripts/check-versions.js`（78 行）防七个版本承载文件发版漏 bump。两者都守「多副本一致性」，一个守文本、一个守版本号。

## 二、内部结构

**正本 `AGENTS.md`（32 行）**：L1-3 人设宣告加回复尾注协议（末尾一两行说明跳过了什么、有什么风险）；L5-7「Before you write」定义 scope（列出变更必须到达的每一处）；L9-18 六档「最小完整变更」阶梯（不需要存在→codebase 已有→标准库/平台特性→已装依赖→一行可读→最少可写代码）；L20-28 八条硬规则（对 solution 懒、对 change 不懒；禁 abstraction/wrapper/"for later"；`shortcut: <the limit>, <when to upgrade>` 注释协议；bug fix 前 grep every caller 等）；L30「Never cut」永不削减清单（信任边界校验、防数据丢失的错误处理、安全、无障碍、硬件校准、用户明确要求的）；L32 自指尾注——"(Yes, this file also applies to agents working on the ponytail repo itself...)"，猪尾吃自己的狗粮。

**七份拷贝**：五份裸拷贝即正本去掉 L32 尾注后的 30 行正文（md5 `a7bdf895` 一致实证）。`.cursor/rules/ponytail.mdc` 头部是 `description`/`globs`/`alwaysApply: true` 三键 frontmatter（保证规则无条件注入每次会话）；`.kiro/steering/ponytail.md` 头部是 `title`/`inclusion: always` 两键。剥壳后正文与裸拷贝相同。

**`scripts/check-rule-copies.js`**：L7-9 `read()` 统一 CRLF→LF 并 trim；L11-13 `stripFrontmatter()` 剥头部；L16 从 AGENTS.md 生成 canonical——正则把 L32 自指尾注剥掉（这段只该出现在仓根正本）；L19-27 七份拷贝清单各配归一化函数（`.mdc`/`.kiro` 用 stripFrontmatter，其余裸 trim）；L31-37 逐份与 canonical 严格相等比对，不等即报 "drifted from AGENTS.md"。

**`scripts/check-versions.js`**：L21-29 `VERSION_FILES` 七文件——五份 plugin.json（.claude-plugin/.codex-plugin/.devin-plugin/.github/plugin/.qoder-plugin）、`gemini-extension.json`、仓根 `package.json`，每行注释标明读取方；L17 `PINNED_SEMVER` 强制锁定 X.Y.Z；L31-39 `readVersion()` 剥 UTF-8 BOM 再 JSON.parse（L34 注释：Windows 编辑器会前置 BOM）；L51-57 全部文件必须共享同一版本；L60-70 发版 tag 场景（`GITHUB_REF_TYPE=tag`）下共享版本必须等于 tag 名。

## 三、外部连接

图谱给出两条清晰的守卫依赖扇形：

- `file:scripts/check-rule-copies.js` 发出 9 条 depends_on 边——指向 7 份拷贝 document 节点 + `document:AGENTS.md` + `document:skills/ponytail/SKILL.md`。这正是「九目标」：七份拷贝逐字节比对，加上 SKILL.md 与 AGENTS.md 两个正本的规则不变量比对。
- `file:scripts/check-versions.js` 发出 7 条 depends_on 边，指向七个版本承载 config 节点。
- `.github/workflows/test.yml` contains 两个 step 节点（check-rule-copies / check-versions），并 triggers 两个脚本文件——CI 在每次 push main 与 PR 时先跑两守卫再跑 `npm test`（test.yml L29-36）。

上游连接上，规则拷贝族的文本源头是 `skills/ponytail/SKILL.md` 运行时正本（更长、含六级阶梯细节），拷贝族是它的紧凑投影；下游则面向各宿主的规则加载器——`.mdc` 的 `alwaysApply: true` 让 Cursor 无条件注入，`docs/cursor-hooks.md` 记载了工作区内有此规则时 hooks 退化为只注入提示的联动契约。

## 四、数据流

一次规则文本变更的传播：改 SKILL.md 或 AGENTS.md → 手工同步七份拷贝（或按守卫 L70 报错提示）→ CI test.yml L29-30 跑守卫 → 从 AGENTS.md 重算 canonical 与七份拷贝严格比对，同时检查九条不变量短语 → 任一不等/缺失即 exit 1。发版数据流：手工 bump 七个版本文件 → `git tag vX.Y.Z` 推送 → check-versions.js L63 检测 `GITHUB_REF_TYPE=tag` 校验共享版本等于 tag → 不一致报错。两条数据流都是「多点冗余+事后审计」：写入端不设自动同步，靠守卫在 CI 出口强制收敛。

## 五、设计决策

**为什么逐字节拷贝而不做软链或生成？** 五份裸拷贝 md5 一致是刻意保持物理独立——软链会被 Windows checkout 破坏，生成脚本要求贡献者先装工具链。拷贝+守卫让「改一处漏六处」在 CI 必然被抓，代价只是每份 30 行重复。L43 留有升级路径注释「Upgrade path: generate the copies from SKILL.md if this ever misses a real drift」——够用即可不过度工程，本身就是 ponytail 哲学的自证。

**SKILL.md 为什么不做逐字节比对？** L39-43 注释说透：SKILL.md 是运行时正本、比紧凑体长得多，无法逐字节比较，于是降级为「金丝雀」策略——L44-56 九条 INVARIANTS 短语（`grep every caller` 对应 #245、`in this codebase` 对应 #217、`shortcut: <the limit>, <when to upgrade>`、`Lazy code without its check is unfinished`、四条 never-cut 切割项）必须在 SKILL.md 和 AGENTS.md 两个源里逐字存在。改措辞即触发守卫，提醒全量重拷。用存在性断言代替全文相等，是「不同长度同源文本」一致性校验的标准手法。

**check-versions 的诞生即事故复盘**：L6-8 注释钉死 v4.8.0 翻车模式——当时 tests/gemini-extension.test.js 只校验四份 manifest「互相一致」，发版时所有 manifest 集体停在 4.7.0，互相仍一致、测试照过（#260、#262）。互恰性检查抓不住「一起错」，新守卫改为对齐外部锚（tag 名）并纳入两份 package.json。教训：审计基准必须是族外的不可变参照物。

**`.mdc` 的类型甄别**：understand scanner 按扩展名把 `.cursor/rules/ponytail.mdc` 归为 code，但按内容它是带 frontmatter 的 markdown 规则文档——图谱以 document: 前缀改判（节点 languageNotes 记载此甄别）。这是 scanner 扩展名启发式与内容语义冲突时「以内容为准」的典型案例。

## 六、新人提示

1. **改规则文本的完整清单是九个文件**：SKILL.md、AGENTS.md、七份拷贝。漏任何一份，`node scripts/check-rule-copies.js` 本地即可复现 CI 失败，不必等推送。
2. AGENTS.md L32 的自指尾注是刻意保留的「狗粮标记」，只在正本存在；不要把它拷进宿主副本（守卫 L16 的正则会剥掉它再比对，但反向多出来一定报 drift）。
3. 发版前本地跑 `node scripts/check-versions.js` 并确认七个文件同版本，再打 tag；tag 名必须 `vX.Y.Z` 精确格式（L66 正则校验）。
4. 新增宿主适配时：规则副本加进 check-rule-copies.js L19-27 的 copies 数组、版本 manifest 加进 check-versions.js L21-29 的 VERSION_FILES——两处注释都明示「Add new host manifests here」，漏加守卫等于裸奔。
5. 看 `.cursor/rules/ponytail.mdc` 别被扩展名骗了：它是文档不是代码，frontmatter 的 `alwaysApply: true` 是它作为规则的激活开关，误删该键会让 Cursor 静默不加载规则且守卫不报错（守卫只比对正文）。
