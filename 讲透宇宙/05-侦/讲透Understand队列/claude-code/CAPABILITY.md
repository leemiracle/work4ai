# claude-code 仓能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令 2026-11-19）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓行号锚证（cat -n/grep -n 现场核实，commit 2282079d）+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（1486n/2851e/16 层/15 步@2282079d，fingerprints 1095）+ ONBOARDING 112 锚 + explain 12 篇 523 锚 + 流水线实录（台账 .understand-queue-PROGRESS.md）。
> 口径修正两条（本次能力卡重核发现，explain 原文口径微偏）：register.ts:46-73 闭包状态槽精确计数 **19 let + 5 const**（原 18/6 把 `let model` 误归 const 组）；hookify config_loader.py 实 **297 行**（原 298）。

## a) 工程模式

### a1. 极粒度纯函数层×barrel 三件套（一常量一文件）
- **本质**：diff mod 的词汇层拆成 8-30 行一个的纯函数文件——array-of 9 行 / count-of 10 行 / kept-of 9 行 / is-record 8 行 / map-limited 30 行（wc -l 现场计数）；目录规约三件套：`X/X.ts` 本体 + `index.ts` barrel（`export * from './array-of.js'`，array-of/index.ts:1）+ 目录自引用默认桶（`export * as default from '.'`，array-of/index.ts:3）。hooks/ 顶层 26 个子域中 13 个走完整三件套（for 循环现场计数）。
- **锚证**：`mods/diff/hooks/array-of/{array-of.ts(9行), index.ts(1-3行)}`；全 mod 同构复现（count-of/is-record/map-limited 等抽查全中）。
- **可迁移**：给 LLM/静态分析重度消费的代码库组织法——grep 命中即完整语义单元，微谓词=全仓统一词汇（大文件里几乎不出现裸判定）；代价是文件数爆炸，**小模块不必跟**（agents-md mod 就用平铺 `modes/legacy-mode-of.ts` 单文件，非三件套）。
- **去向**：**武器库**（规模判断：diff 766 .ts 级别才值得）。

### a2. BackendProbe「null 不治理」扩展点协议
- **本质**：VCS 扩展点=一组探针函数 Set，按插入序先于 git 被问询；**null 的语义是"我不治理，请 git 接手"，不是失败**——探针永不许 throw 表达"这不是我的仓库"。
- **锚证**：`mods/diff/hooks/backend/types/backend-probe/backend-probe.ts:10` 类型定义（JSDoc :8 "Null too where git should govern it instead"）；`installed-backend-probes.ts:12` `INSTALLED_BACKEND_PROBES = new Set<BackendProbe>()` 发行时空 Set（:5 "Empty as shipped"）、:11 `// module-state-allow:` 可变模块状态豁免声明（一次写入、不删不改绑、测试直传 backendOf）；`backend-of.ts:17-30` 问询序（全 null 才轮到 `Git.gitBackendOf`）。
- **可迁移**：一切"宿主编译期注入能力"的扩展点设计（dlopen 探测链的 TS 对应物）；错误语义三分法：null=不认领 / FAILED_RUN=失败兜底 / throw=程序错误。
- **去向**：**武器库**。

### a3. 千行闭包状态机（单文件总接线）
- **本质**：跨事件的生命周期状态机锁进 `register()` 一个闭包：19 个 `let` + 5 个 `const` 状态槽（register.ts:46-73 现场精确计数），7 处 `on()` 挂点（:644 session.start / :688 + :710 ui.render×2 / :744 + :878 command.run×2 / :947-948 tool.call / :965 prompt.submit），1012 行零跨文件可变全局。头部注释自答为何不拆：面板生命周期天然跨事件，散到多文件要发明状态传递协议。
- **锚证**：`mods/diff/hooks/register.ts:45` 入口、:46-73 状态槽、六类事件挂点行号如上；:947-948 是 `on(` 换行 `'tool.call',` 的多行写法——`grep "on('tool"` 零命中是正常现象。
- **可迁移**：面板/会话生命周期类插件的总装层；**与 harness"反巨型文件"规则的有意例外**——集中状态机与拆散发明协议的成本裁决，判据=状态是否天然跨事件。
- **去向**：**武器库**（反巨型文件规则的豁免判据样本）。

### a4. gitBackendOf 闭包 DI 三段式（无 class 的依赖注入）
- **本质**：装配函数三段式——runOf 工厂（:26，catch 一律吞成冻结常量 FAILED_RUN）→ 单条 rev-parse 钉仓库 → depsOf 组装（:53）返回 Backend 六面；`baseline ??=`（:68）惰性单飞只在首次 fetchDiff 读一次脏路径集。class 字段表达可变状态，这里恰恰要表达"装配完即冻结"，所以用闭包。
- **锚证**：`mods/diff/hooks/git/git-backend-of.ts` 全文 79 行（runOf :26 / depsOf :53 / baseline :68）；配套两常量：`git/argv/git-child-env/git-child-env.ts:8` `{ LC_ALL: 'C', LANGUAGE: '' }`（C locale 让 git 输出在任何机器同构可解析）、`git/failed-run/failed-run.ts:7-8` FAILED_RUN（exitCode -1 冻结，:5 "a runner never rejects"——下游解析永远拿到 RunResult 形状，不存在异常路径分叉）。
- **可迁移**：子进程包装层的稳定解析三件套（locale 钉死+冻结失败常量+`--git-dir` 钉仓库前导），任何 wrap 外部 CLI 的代码直接抄。
- **去向**：**武器库**。

### a5. Stop 钩子 decision:block 实现会话内 while-true
- **本质**：把外部 `while true` 每轮喂 prompt 的循环搬进会话内部：Stop 钩子在模型每次试图收笔时被调，jq 输出 `{"decision": "block", "reason": <原始 prompt>}`，宿主把 reason 喂回作下一轮输入——prompt 永不变、工作留在文件里、每轮读到上轮改过的盘上状态。
- **锚证**：`plugins/ralph-wiggum/hooks/stop-hook.sh:171` `"decision": "block"`（:167-174 jq 输出块）、:13 状态文件路径、:160 诚实合同 systemMessage；`commands/ralph-loop.md:18` CRITICAL RULE——"Do not output false promises to escape the loop"（防模型撒谎逃循环）。
- **可迁移**：一切"做到完成才许停"的无人值守任务；用户侧同构物=429-watchdog/freeze-window 的会话内版本（SIGSTOP/SIGCONT 是进程级，本模式是协议级）。
- **去向**：**skill 候选**（9/10 直列）。

### a6. OIDC Workload Identity 四 vars 零静态凭据
- **本质**：CI 里不存任何 API key：`id-token: write` 令牌换短期访问令牌，四个 anthropic_* 配置全走 `vars.*` 而非 `secrets.*`——语义区分：它们是路由参数不是凭据，真秘密在 Anthropic 侧按 token 换发，泄漏面从"静态密钥永续"压缩到"单次运行窗口"。
- **锚证**：`.github/workflows/claude.yml:25` `id-token: write`、:39-42 `anthropic_federation_rule_id/organization_id/service_account_id/workspace_id` 四变量全 `${{ vars.* }}`。
- **可迁移**：一切 LLM agent CI 工作流（claude.yml + claude-issue-triage.yml 两份同构）。
- **去向**：**武器库**。

## b) 领域心智模型

### b1. mod 生态组成学（双轨并存：四 mod + 13 插件）
- **本质**：本仓不是 Claude Code 本体源码，是官方插件生态样本仓——函数钩子世代（mods/ 四件：diff/telemetry/agents-md/sec-default，`register(on, options)` 单入口，"These four ship inside Claude Code"，mods/README.md:3-6）与命令钩子世代（plugins/ 13 件 marketplace.json 登记）双轨并存；mod 不进 marketplace，本地跑 `claude --plugin-dir mods/diff`（mods/README.md:20）。
- **锚证**：marketplace.json 现场 python 计数：13 条目=development 6 / productivity 4 / learning 2 / security 1；plugins/README.md:81 `tsc -p mods/tsconfig.json` 是全 mods 的编译契约。
- **可迁移**：读任何插件生态仓先分世代再读代码；产品迁移期"两套体系并存"的组织样本。
- **去向**：**纯认知**。

### b2. hooks.json 三代 schema 谱系
- **本质**：同名 hooks.json 三代 schema 并存一仓——①mods 式 `{"description", "modules": ["./register.ts"]}`（mods/diff/hooks/hooks.json 全文 4 行，事件挂载由模块内代码完成）；②plugins 式 `{"hooks": {<Event>: [{matcher?, hooks: [{type: "command", command, timeout}]}]}}`（hookify/hooks/hooks.json）；③条件执行+异步唤醒纪（security-guidance：`"if": "Bash(git commit:*)"` :40、`asyncRewake: true` :41——耗时 LLM 评审后台跑完再唤醒会话）。
- **锚证**：`plugins/hookify/hooks/hooks.json:4-14`（朴素②代）、`plugins/security-guidance/hooks/hooks.json:40-50`（③代双钩子 git commit/push）。
- **可迁移**：协议分代识别是读混代仓的第一课——同名字段不同 schema 是文档混乱的根源，读代码先判 schema 代。
- **去向**：**纯认知**。

### b3. 「读代理写主线」工具白名单隔离
- **本质**：并行探索/设计/审查三代理的 tools 白名单收窄到只读+任务管理（十工具 Glob/Grep/LS/Read/NotebookRead/WebFetch/TodoWrite/WebSearch/KillShell/BashOutput——**无 Edit/Write**），写盘只在主线获用户批准后发生——物理堵死"探索阶段顺手改代码"。
- **锚证**：`plugins/feature-dev/agents/code-explorer.md:4` tools 行（code-architect/code-reviewer 各自 :4 同列表，现场 grep）；`commands/feature-dev.md:89` `DO NOT START WITHOUT USER APPROVAL`（Phase 5 写码关）、:61 Phase 3 CRITICAL 等用户回答。
- **可迁移**：一切多代理 fleet 的权限设计——白名单是最廉价的失控防线。
- **去向**：**skill 候选**（9/10 直列）。

### b4. 五色语义系统（agent color 轻约定）
- **本质**：agent frontmatter 的 color 字段有全生态统一的语义约定：blue/cyan=分析评审、green=生成创建、yellow=验证警示、red=安全关键、magenta=转化创意；feature-dev 三代理即实例（explorer yellow / architect green / reviewer red）。
- **锚证**：`plugins/plugin-dev/agents/agent-creator.md:104-109` 五色表；`plugins/feature-dev/agents/code-explorer.md:6` color: yellow、code-architect.md:6 green、code-reviewer.md:6 red。
- **可迁移**：多代理 UI 的低成本可视化区分；抄走零成本。
- **去向**：**纯认知**。

### b5. 并行波次编排三派谱系（纯 markdown 编排多代理）
- **本质**：126 行 feature-dev.md 表达完整多代理系统零调度代码，三波并行（:41 "Launch 2-3 code-explorer agents in parallel"、:78 architect 2-3 并行各带不同价值观、:106 reviewer 3 并行分工固定）夹两次人工闸门；跨代理整合全由主线完成。谱系三派：静态分工（feature-dev 三 agent 文件+剧本点名）、动态成军（code-review.md:30 运行时 "Launch 4 agents in parallel"）、常备军+点名（pr-review-toolkit 六 agent 各管垂直切面）。
- **锚证**：`plugins/feature-dev/commands/feature-dev.md:41/:78/:106` 三波；`plugins/code-review/commands/code-review.md:30` 动态派。
- **可迁移**：写 agent 编排剧本的直接范文——波次内并行、波次间串行、主线只在波次边界出现。
- **去向**：**武器库**。

## c) 工具配方

### c1. grep 一行复现 NodeNext 双盲区（882+425）
- **配方**：`grep -rhoE "from '\.[^']*\.js'" mods --include="*.ts" | wc -l` → **882**（.js 后缀导入实指同目录 .ts 源，字面文件不存在）；`grep -rhoE "from '\.'" mods --include="*.ts" | wc -l` → **425**（目录自引用是 TS 特有语义，无文件对应）。两条 grep 现场重跑与 explain 口径逐字吻合。
- **为什么重要**：任何按字面路径解析 import 的静态工具（含 understand 流水线 scanner）在这两类边上一头栽——本仓 1307 条盲区输入，图谱靠批次子代理按源码语义手工补 301 条 depends_on。
- **可迁移**：understand 流水线每个 TS 仓的必过关卡（派发模板 SPECIAL 条款）；与 CAPABILITY-INDEX "TS workspace 包名 scanner 全盲"（3 仓升格）同族——本仓是 `.js` 后缀+自引用变体，TS 静态解析盲区家族再添一员。
- **去向**：**skill 候选**（TS 仓静态解析盲区清单条目）。

### c2. Unicode 不可见字符防护（三属性正则+三表宽度）
- **配方**：`.replace(/[\p{Cc}\p{Cf}\p{Default_Ignorable_Code_Point}]/gu, '')`（sanitize-line.ts:17）一行删光控制字符（Cc）、格式字符（Cf，含 bidi 覆盖与软连字符）、默认可忽略字符（变体选择符、零宽连接符）——"nothing invisible can reorder, hide or pad a line"（:9 JSDoc）。宽度测量配三表：FIRST_WIDE_POINT=0x0300（first-wide-point.ts:5，ASCII diff 行零查表快路径）+ WIDE_RANGES 14 段（wide-ranges.ts，grep -c '0x' 现场计数）+ ZERO_WIDTH_RANGES 4 段（zero-width-ranges.ts）。
- **可迁移**：一切终端渲染/文本对齐/diff 面板——bidi 覆盖（U+202E）重排攻击、零宽字符填充攻击的源头防护；删除而非转义是终端场景的唯一正确解（可见转义串破坏字符对齐）。
- **去向**：**武器库**。

### c3. 手写 YAML 子集解析器（零依赖 frontmatter）
- **配方**：`extract_frontmatter`（config_loader.py:87 起，全文件 297 行）缩进状态机支持顶层键/列表项/内联逗号字典/多行字典四形态，不引 PyYAML；配套三级异常分类（:228 IOError/OSError → :232 ValueError/KeyError → :236 Exception 兜底）保证单个坏文件不拖垮整批规则；正则 `@lru_cache(maxsize=128)`（rule_engine.py:14）+ 恒 IGNORECASE（:24）。
- **可迁移**："有 python3 就能跑"的钩子/插件（规则文件即唯一事实源，每次事件重新 glob 热加载）；代价锚点：引号嵌套/锚点/多行字符串不支持。
- **去向**：**武器库**（零依赖场景才启用）。

### c4. LLM agent 工作流注入防护四手法
- **配方**：①环境变量隔离——攻击者可控文本（issue 标题）经 env 注入而非 `${{ }}` 模板进 shell（log-issue-events.yml:18 `ISSUE_TITLE: ${{ github.event.issue.title }}`，:23 注释 "No direct templating in the shell script to prevent injection attacks"），进 JSON 再 sed 双引号转义（:34）；②命令白名单包装器——gh.sh:23 `ALLOWED_FLAGS` + :29-36 case 只放行 issue view/issue list/search issues/label list 四子命令，强制 GH_REPO owner/repo（:16-18）；③脚本调用上限 SCRIPT_CAPS 给写操作设上限；④PR 哨卡 non-write-users-check。合计不到 140 行覆盖四手法。
- **可迁移**：一切让 LLM 触发 shell/gh CLI 的场景——模型被 issue 文本诱导也调不出白名单外能力；用户 fleet 里 agent 持 bash 的场景直接可抄。
- **去向**：**skill 候选**（agent 工作流注入防护迷你范本）。

## d) 方法论

### d1. 两说必有一错真值仲裁（写读消三方对账）
- **本质**：同一事实多处声明且互斥时，找"写方+读方+消费方"三方一致的链条定真值：setup 写（setup-ralph-loop.sh:140 `cat > .claude/ralph-loop.local.md`）+ Stop 钩子读（stop-hook.sh:13 同名）+ cancel 命令消费（cancel-ralph.md:3/:11/:16/:17 四处同名）三方一致=真值；help.md:49/:69 两处写 `.claude/.ralph-loop.local.md`（多一个点）出局——照 help 手动找状态文件一无所获，循环照跑。
- **可迁移**：一切文档与代码分头演化的仲裁——**运行时事实以脚本为准，文档只是考古素材**；写读消三方比"少数服从多数"强在每一方都是执行路径（文档不是）。
- **去向**：**skill 候选**（文档宣称 vs 实现差集审计家族——CAPABILITY-INDEX 已 2 仓复现待升格，本仓第 3 仓实证）。

### d2. 生成残留三连甄别（AI 生成资产收编终审）
- **本质**：收编 AI 生成文件必查三处：①**围栏配平**——`grep -n '^```'` 每文件恰 1 行命中=悬空围栏（agent-creator.md:174 / plugin-validator.md:182 / skill-reviewer.md:182，三文件现场 grep 各只一行）；②**尾句泄漏**——生成会话的告别语被原样写进文件（plugin-validator.md:184 "Excellent work! ... all 6 skills are documented ... Would you like me to create more agents"）；③**计数陈旧**——泄漏句里 "6 skills" 现已是 7，互证残留是历史层非现行态。读这些文件时尾部的"对话腔"不是代理指令的一部分。
- **可迁移**：一切"AI 生成+快速收编"流水线的终审条款——用户 fleet 大量子代理写文件场景，收编前 grep 一条围栏+瞄一眼尾行，成本两秒收益巨大。
- **去向**：**skill 候选**（harness-engineering 收编终审条款互引）。

### d3. 同名异文两世代变体（演化切片读法）
- **本质**：同一份"agent 生成系统提示词"的两世代并存仓内=工具链演化切片：旧世代 JSON 输出契约（agent-creation-system-prompt.md:8 "You are an elite AI agent architect"、:39 第六步 "Example agent descriptions...In the 'whenToUse' field of the JSON object"、:57-59 identifier/whenToUse/systemPrompt 三字段）→ 新世代直接写盘（agent-creator.md:37 同开头逐字相同、:68 第六步变 "Craft Triggering Examples...`<example>` blocks"、:112 "Use Write tool to create `agents/[identifier].md`"）。差集=从"提示词产 JSON 人转文件"到"agent 直接落盘"。同名两份 code-reviewer.md（feature-dev sonnet/red vs pr-review-toolkit opus/green）同病。
- **可迁移**：读任何有内部工具演化史的仓——同名文件先 diff 开头句与输出契约分代，别当重复浪费；引用时必须带全路径防撞名。
- **去向**：**纯认知**+武器库。

### d4. 配置迁移三方正确性（LEGACY 保守读）
- **本质**：旧键迁移表的三方正确：新键显式赢（register.ts:46 legacy 只在 named 恰为默认值时生效——"用户显式设了默认"与"根本没设"不可区分的位置让位）；旧键已知值保义映射（legacy-mode-of.ts:7 四条 none→managed-only / claude→claude-md / agents-fallback→claude-md-or-agents-md / both→claude-md-and-agents-md）；旧键未知值读最保守值——`?? 'claude-md'`（:31），宁可不加载也不为存量用户凭空引入新文件（:16 JSDoc "adds nothing, never as the default, which loads AGENTS.md"）。COMPAT_BREAK 标记（:19）是迁移债的退场票据。
- **可迁移**：一切带存量用户的配置改名/语义迁移——未知值的保守读法是防"迁移即行为变化"的关键一步。
- **去向**：**武器库**。

## e) 反模式坑

### e1. README "5 agents" vs 实 4 双重勘误
- **本质**：plugins/README.md:17 宣称 code-review 用 "5 parallel Sonnet agents"，commands/code-review.md:30 实际是 "Launch 4 agents in parallel"（:35/:38 两 个 Opus bug agent）——**数量与模型构成都错**的双重勘误；README 描述的 historical context/PR history/code comments 三职能在现行剧本里已不存在。
- **锚证**：plugins/README.md:17 vs plugins/code-review/commands/code-review.md:30/:35/:38（grep 现场对照）。
- **可迁移**：宣传文案计数是最大重灾区——双重错（数+构成）比单错更隐蔽；审计 README 表格时逐格对命令文件。
- **去向**：**纯认知**（计数口径现场计数家族——CAPABILITY-INDEX 已 3 仓升格）。

### e2. plugin-dev 无清单违反自家 Contributing
- **本质**：plugins/README.md:69 Contributing 第 3 条明文 "Add plugin metadata in `.claude-plugin/plugin.json`"，13 件中唯独 plugin-dev 没有（find 现场实测 12 份清单，plugin-dev 无 .claude-plugin 目录）——最懂插件结构的元插件恰恰唯一不合规；marketplace.json 条目自带完整元数据直接登记，不阻断加载。
- **锚证**：`find plugins -name plugin.json | wc -l` = 12；`ls plugins/plugin-dev/.claude-plugin` 不存在；marketplace.json plugin-dev 条目经 source 字段登记（现场 python 读出）。
- **可迁移**：清单与磁盘一致性没有守门——"必有清单"的惯性会踩空；校验器不查 source 目录 manifest 存在性是普遍缺口。
- **去向**：**纯认知**。

### e3. create-plugin "all 7 phases" 口径错
- **本质**：create-plugin.md:29 "Create todo list with all 7 phases" 但文档自身有 Phase 1-8（:24/:44/:79/:116/:153/:233/:273/:308 八个标题行现场 grep）——七改八时漏改中间步骤的 todo 指令。
- **可迁移**：计数文案在结构迭代中最易陈旧；与 plugin-validator 泄漏句 "all 6 skills"（现为 7）互证是系统性弱点评非孤例——**结构性改动后 grep 全文旧计数**。
- **去向**：**纯认知**。

### e4. docstring 陈旧一个版本代（two Haiku→单 opus-4-7）
- **本质**：security_reminder_hook.py:19 docstring 写 "Runs two Haiku analyses"，实际 :49 SECURITY_REVIEW_MODEL 默认 claude-opus-4-7、llm.py:64 fallback 同值——第二分析已 disabled（伪阳性过多）、dual_or 双采样默认关（2× API 成本），今天实际跑的是"单次 opus-4-7 具体漏洞分析"。
- **锚证**：security_reminder_hook.py:19 vs :49；llm.py:64（grep 现场对照，同仓内自相矛盾双锚）。
- **可迁移**：架构描述以代码默认值 grep 为准，docstring 是历史层——**同文件内 docstring 与默认值声明打架就是勘误信号**。
- **去向**：**纯认知**。

### e5. cat -n 跨文件连续编号陷阱（9 错锚先例）
- **本质**：`cat -n A B` 的 B 文件行号带 A 的累计偏移——本仓 explain 组 1 实录：二次校准抓出 **9 处错锚+4 处差行**（偏移 9-20 行），全部源自多文件 cat -n 输出被当单文件行号引用。
- **锚证**：台账 .understand-queue-PROGRESS.md explain 组 1 行（"grep 二次校准 9 处错锚+4 差行——cat -n 跨文件连续编号陷阱先例"）。
- **可迁移**：一切行号锚验证工艺——**多文件核锚必须单文件 grep -n 重核**，cat -n 只许单文件用；understand 流水线 explain 阶段标准动作。
- **去向**：**武器库**（工艺条款，DISPATCH-TEMPLATE 补条目）。

### e6. 路径双坑：Write 含 .. 报成功未落盘+示意路径零实体
- **本质**：①本仓流水线实录——Write 传含 `..` 的相对路径**返回成功但盘上未落**（batch-62 首写丢失，台账钉版"一律规范绝对路径"）；同源守卫可见 plugin-dev/skills/hook-development/examples/validate-write.sh:20 `if [[ "$file_path" == *".."* ]]` 一律按路径穿越 deny——写插件时给 Write 传上级相对路径会被这类守卫拦下。②plugin-structure/SKILL.md:410/:421/:438 的 `my-plugin/` 目录树是教学示意，plugins/ 下零同名目录（ls 现场验证）——按示意路径找实体必然扑空。
- **可迁移**：一切"路径已写入/已存在"断言都要盘上 ls 验证——**字面路径≠落盘实体**（与 repo-docs 兜底轮"产物判据必须非空+内容校验"钉版同族）。
- **去向**：**武器库**。

## 去向汇总（终版）

| 去向 | 条目 |
|---|---|
| skill 候选 | a5（Stop 钩子 while-true）、b3（读代理写主线）、c1（NodeNext 双盲区 grep）、c4（注入防护四手法）、d1（两说真值仲裁）、d2（生成残留三连） |
| 武器库 | a1、a2、a3、a4、a6、b2、b5、c2、c3、d3、d4、e5、e6 |
| 纯认知 | b1、b4、d3（双计）、e1、e2、e3、e4 |

> 终版 **25 条**（a6/b5/c4/d4/e6），全部锚证经 cat -n/grep -n 现场回源核实（commit 2282079d）；两处 explain 口径修正已回写本卡头部。skill 候选展开见同目录 CAPABILITY-SKILL-CANDIDATES.md。
