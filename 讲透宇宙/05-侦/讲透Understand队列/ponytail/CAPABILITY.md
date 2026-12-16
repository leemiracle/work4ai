# ponytail 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（**184n/307e/12 层/12 步@96608e0**，现场 python 重计）+ ONBOARDING 124 锚 + explain 六篇 128 锚。
> **锚证纪律**：全部行号 2026-11-21 现场 `cat -n`/`awk NR`/`grep -n` 重核，数字口径现场计数——顺带勘误自家旧口径两处（band CSV"15 列"实 16 列、INSTALL"22 节"实 21 个 `## ` 节），见 e1。

## a) 工程模式

### a1. canonical 真源+三档锁分级（副本同步的机器保证）
- **本质**：同一内容 N 处副本不靠纪律靠机器锁，且锁强度匹配副本耦合度——全等副本逐字节锁、结构性不同副本金丝雀不变量抽查、生成型副本生成器+新鲜度测试，三档各就各位。
- **锚证**：`scripts/check-rule-copies.js:15-16` 剥 AGENTS.md 尾部自指段得 canonical；`:19-27` 七副本差异化 normalize（.cursor/.kiro 走 `stripFrontmatter` 剥宿主专有头 `:11-13`，其余五副本裸 markdown 只 trim）；`:31-37` 逐字节比对（`:33` `actual !== canonical` 即爆红）；`:39-43` 头注释自认升级路径"金丝雀漏过真实漂移就改为从 SKILL.md 生成副本"；`:44-56` 十条 INVARIANTS（'grep every caller' #245、'validation at trust boundaries' 等逐字短语）；`:58-67` 双源都必须逐字含全部十条。生成档：`scripts/build-openclaw-skills.js:2-8` 头注释钉版"body is copied verbatim ... so the ruleset never drifts; only the frontmatter is rewritten"，`:19-26` 六条手写短描述（ClawHub <160 字符硬约束），`:11` 提交副本过期即 tests/openclaw-skills.test.js 报错。
- **可迁移**：任何"一份资产多处副本"的仓——多 manifest、多镜像规则文件、多宿主 README；把 review 纪律换成 CI 前置的机器闸（本仓 test.yml:29-33 两道守卫排在 npm test 之前——最便宜的检查先跑）。
- **去向**：**skill 候选**（多副本资产机器锁配方核心件）。

### a2. 版本七文件锁+release tag 外锚
- **本质**：N 份 manifest 互检一致只能证明"彼此相同"证不了"跟上发布"——补一个副本之外的外部锚点（release tag），集体 stale 才防得住。
- **锚证**：`scripts/check-versions.js:2-11` 头注释即事故报告（v4.8.0 四 manifest 集体停 4.7.0 互相仍一致、旧测试全绿 #260/#262）；`:17` PINNED_SEMVER 正则拒浮动写法；`:19-20` "Add new host manifests here so a future ecosystem can't drift unnoticed"；`:21-29` VERSION_FILES 七文件（五宿主 plugin.json+gemini-extension.json+package.json）；`:52-57` distinct>1 失败；`:60-70` tag push 时共享版本必须等于 GITHUB_REF_NAME 剥 v 前缀（`:63` `GITHUB_REF_TYPE === 'tag'`）。发布链同哲学：publish.yml:13 复用 test.yml、:20 `id-token: write`、:30 裸 `npm publish`——OIDC trusted publishing 零 token。
- **可迁移**：一切多 manifest 仓（monorepo 多 package.json/多插件市场清单/多镜像 tag）——互检之外必须有外部真值锚；OIDC 发布对被广泛安装的包是供应链卫生标配。
- **去向**：**武器库**（与 d1 方法论互引）。

### a3. 双形态注册：CJS 命令钩子 vs 引擎模块
- **本质**：同一插件体系里"起子进程的事件钩子"与"常驻引擎内的模块注册"两种形态并存不合并——钩子是跨宿主通用机制（宿主只需起进程），模块 API 吃宿主独有能力；宁可双形态也不把深功能削成最小公分母。
- **锚证**：`hooks/claude-codex-hooks.json:3-5/:16/:28` 三事件（SessionStart/SubagentStart/UserPromptSubmit）全走 `node -e "require(...)"` 子进程（`:9` 连 Windows 路径反斜杠都用 `String.fromCharCode(92)` 编码——JSON 里写转义反斜杠的移植法）；`hooks/claude-band.json:2` hooks 段为空、`:3-4` modules 段声明 `./band/register.tsx`；`hooks/band/register.tsx:216` `export const register: Register` 官方签名、`:75` `atom({ plugin: 'ponytail', key: 'band' })`、`:220-:354` 七事件订阅（session.start/command.run/session.end/prompt.submit/tool.call/turn.complete/ui.render）；宿主变奏：`hooks/qoder-hooks.json:4` 无 SessionStart 只挂 UserPromptSubmit+`:14-16` PreToolUse(task|Task) 兼任子代理注入。
- **可迁移**：插件平台设计——能力形态跟着宿主接口走；排查行为先分形态（查 band 翻 claude-codex-hooks.json 必扑空，explain 02 钉版坑 3）。
- **去向**：**武器库**。

### a4. env 指纹互斥判定+输出方言矩阵+状态分域
- **本质**：一份代码跑六个宿主——宿主判定用排他的 env 指纹链而非配置声明（一个 env 组合只命中一个宿主），输出差异收口在单一 writeHookOutput 写六种形状，状态按宿主分目录+按项目分键。
- **锚证**：`hooks/ponytail-runtime.js:20-33` 五布尔互斥链（isCopilot `:20` 含 `:9-18` VS Code Copilot 路径指纹兜底——不设 COPILOT_PLUGIN_DATA 只注入 `.vscode/agent-plugins` 路径的 CLAUDE_PLUGIN_ROOT #528；isCodeBuddy `:24-26` 靠追加的 CODEBUDDY_PLUGIN_ROOT 区分同设 CLAUDE_PLUGIN_ROOT 的宿主 #854；isCursor `:27-33` CURSOR_VERSION 只在 hook 进程 env 出现）；`:110-168` writeHookOutput 六形状：Copilot 只认 SessionStart additionalContext（`:111-116`）、Codex 禁 systemMessage 因渲染成黄色 warning 改 hookSpecificOutput（`:117-133` #605）、Cursor 要 snake_case `additional_context`+UserPromptSubmit 补 `continue:true`（`:148-159`）、原生 Claude SubagentStart 必须 JSON 形否则上下文被丢（`:160-167`）；状态面 `:35-42` stateDir 按宿主分支、`:46-57` 双轨（共享旗标+按项目路径 sha256 键 `ponytail-modes/<hash>` 防多仓并发互覆 #662/#809）、`:49-50` "last write wins"文档化取舍。
- **可迁移**：一切"一份代码多宿主"适配层（CLI 多终端/SDK 多运行时/插件多平台）——判定靠指纹链、每个宿主怪癖注释带 issue 号存档、状态按宿主分域。
- **去向**：**武器库**。

### a5. 钩子进程生存三契约（stdin/writeSync/fail-open）
- **本质**：事件钩子是短命子进程，三条硬契约：stdin 永不阻塞（1s ref'd 兜底+error 恢复）、stdout 必须 `fs.writeSync` 同步写、一切解析失败 fail-open 注入——任何一条回退都是付过学费的事故。
- **锚证**：`hooks/ponytail-mode-tracker.js:198-216`（`:205-214` 长注释存档两个叠加事故——#443 Windows PowerShell `if {}` 包装吞管道 JSON 致 stdin 'end' 永不触发；#790 **unref'd 定时器在被卡死的 ref'd stdin 边永不排程=兜底成死代码**，钩子挂到宿主外部 5s watchdog 才被杀；`:216` `setTimeout(..., 1000)` 必须 ref'd）；`ponytail-runtime.js:104-108` writeOut 用 fs.writeSync（macOS 管道写异步，process.exit 杀掉 pending write #1043）；`ponytail-subagent.js:32-40` 坏正则当无 matcher 照样注入、`:63-67` 坏 stdin 照样注入、`:68-75` 用户正则包在 `vm.runInNewContext(..., { timeout: 100 })` 防回溯炸弹 #658（"a timeout fails open like every other doubt"）。同族配套：statusline 脚本 temp+rename 原子拷贝防并发会话跑到半写脚本（`ponytail-activate.js:118-131` COPYFILE_EXCL+chmod+renameSync）。
- **可迁移**：一切宿主钩子/CI step/事件处理器——"永不挂起宿主"优先级高于"处理完整性"；unref'd 兜底配 ref'd 卡死句柄=死代码是 Node 事件循环通用课。
- **去向**：**skill 候选**（Claude Code/宿主钩子工程配方）。

## b) 领域心智模型

### b1. agent 行为注入产品学：一份提示词即产品
- **本质**：产品本体是 52 行 SKILL.md+32 行 AGENTS.md，其余全部代码只是"把这份人格装进不同 agent"的门面——行为注入（规则进系统提示改变模型行为）与工具调用（给模型新能力）是插件两大家族，本仓是前者的极致样本。
- **锚证**：`README.md:146` "Ponytail is one prompt... Everything else in this repo loads that prompt into different agents"；`skills/ponytail/SKILL.md` 52 行（`:1-11` frontmatter 含触发词 ponytail/be lazy/yagni；`:48-52` Levels 强度表——lite/full/ultra 三档差异全在这张表，按档过滤注入因此可行）；`AGENTS.md:11-18` 六级决策梯（不需要→仓内已有→标准库→已装依赖→一行→最小实现）+`:30` never cut 红线+`:32` 自指段（规则约束本仓自身——现场 grep 仓内 `ponytail:` 注释 26 处+`shortcut:` 13 处即其产物）；成效口径 README.md:81（相对无技能基线：代码行 47%/输出 token 55%/成本 74%/耗时 59%）、`:88` 盲测 110:67+安全六任务 30/30、`:90` "The rule was never 'fewest tokens'"——规则是写最少必要代码，成本下降是副作用。
- **可迁移**：设计/评估 agent 插件的第一问——这个插件改变的是行为（提示词侧）还是能力面（工具侧）？前者测行为基准（本仓 benchmarks/agentic 三臂），后者测功能测试；混着做两头都测不好。
- **去向**：**纯认知**（与 deepseek-agent-design skill 互证）。

### b2. 宿主适配四档光谱+INSTALL 兜底节模式
- **本质**：多宿主覆盖不追求全员深适配——铺一条"完整钩子生命周期（六宿主）→常驻扩展（三宿主）→纯 skills→规则文件拷贝"的四档成本光谱，长尾用 INSTALL 兜底节一张表收口，"装得上"永远不是障碍。
- **锚证**：INSTALL.md 现场计数 21 个 `## ` 节（17 宿主专节 :7-183+Settings :192/Skills CLI :198/兜底 :208/Uninstall :224）；`:208` "Other agents (rules file only)" 兜底节再列 Windsurf/Cline/Aider/Kiro/Zed 等+散文 Junie(:218)/Amp(:220)/Jules(:222)——**全仓点名宿主/入口实数 29**（17 专节+3 节内嵌套 CodeBuddy/Kilo/Qwen+兜底新增 9，重复不计）；README.md:189 给分层判据（命令需要 skill-capable 宿主，instruction-only 适配器只加载常驻规则）；接入成本下限样本：gemini-extension.json:5 一行 `"contextFileName": "AGENTS.md"`、.kimi-plugin/plugin.json `"systemPromptPath": "./AGENTS.md"`。
- **可迁移**：任何跨平台/跨宿主分发的工具——接入深度分层后长尾宿主一张兜底表+一份可拷贝资产即覆盖；对照 UCCL/KCCL 的多厂商三层库名回退链，是同一思想在硬件栈与 agent 宿主栈的两个版本。
- **去向**：**武器库**。

### b3. 常驻规则的 prompt cache 经济学
- **本质**：常驻系统提示最大的敌人是缓存失效——三个宿主三种策略殊途同归：Hermes diff 注入（档位没变就零注入）、Pi 结构化 sections（各插件改自己的段保住公共前缀）、OpenCode compaction 重挂（摘要请求也带规则集）；Claude 系则在 compact 重放 SessionStart 时保档不重置。
- **锚证**：`__init__.py:122-123` "Hermes persists hook context in api_content for cache-stable replay"+`:124-132` 倒序扫 conversation_history 里最后一条 `PONYTAIL MODE (ACTIVE — level: x|OFF)` 标记——等于当前档返回 None（零成本轮）；`pi-extension/index.js:237-241` "Prefer structured sections so Pi can keep the cached prefix when other extensions edit their own"+`:233` off 档删除残留段；`.opencode/plugins/ponytail.mjs:155-156` "without it the compaction request misses the ruleset and the provider prompt cache"+`:162-163` context/compaction 双挂同一 addRuleset；`ponytail-activate.js:176-193` compact 重跑 SessionStart 读 stdin source 保当前档（用户状态不被宿主重放推翻）。
- **可迁移**：一切给 LLM 会话做常驻注入的中间件（RAG 前缀/合规声明/人格规则）——注入策略的评估指标不只是"进没进上下文"，还有"每轮付多少缓存重建费"。
- **去向**：**skill 候选**（常驻注入配方节）。

## c) 工具配方

### c1. 跨语言共享层桥接：createRequire+Python 镜像钉
- **本质**：ESM 宿主复用 CJS 共享库用 `createRequire(import.meta.url)` 桥接保持单一事实源；无法 require 的 Python 宿主做行为镜像——同一逻辑两份实现，用"镜像注释"互相钉死，修复必须双写。
- **锚证**：`.opencode/plugins/ponytail.mjs:6-7` "Reuses the shared instruction builder so Claude Code, Codex, pi, and OpenCode all read one source of truth"+`:15/:24` createRequire（pi-extension/index.js:1-3 同法）；`__init__.py:61` `_filter_skill_body_for_mode` 是 JS `filterSkillBodyForMode`（ponytail-instructions.js:11-41）的 Python 镜像，`:78` 注释逐字 "Mirrors the fix in hooks/ponytail-instructions.js (#571)"——连 `re.split(r"\r?\n")` 保尾部换行的行为都对齐。
- **可迁移**：多语言多运行时适配层组织——能桥接就桥接（零重复）；必须重实现时镜像注释是双写纪律的锚（改一处 grep 另一处），无镜像注释的双实现是漂移温床。
- **去向**：**武器库**。

### c2. 预算制代码地图（names-only 索引）
- **本质**：给"复用优先"规则配 2000 字符现成索引——每目录一行只列顶层定义名，"知道存在即可，细节留给 grep"；SHARED 正则让共享代码目录在预算紧张时优先保住。
- **锚证**：`hooks/ponytail-map.js:2` 定位自白 "what already exists, so 'reuse first' costs no search"；`:16` BUDGET=2000（PONYTAIL_MAP_CHARS 可调）+`:17` MAX_FILES=4000；`:23` SHARED 正则+`:79` 排序优先；`:80` "names are enough to know something exists; grep finds the file"；`:86` 单文件只读前 65536 字符；`:97-99` 大目录每文件只取 1 名/每行至多 30 名；`:9-10` 自白 "regex, not a parser... a tree-sitter index is the upgrade"——预留升级路径不过度设计；调用侧给 3 秒预算：`ponytail-activate.js:63-70` execFileSync timeout 3000+maxBuffer 64K，卡死的 map 不值得牺牲规则注入（#1079/#1157）。
- **可迁移**：给 agent 的便宜上下文注入（codebase overview/复用提示）——名字级粗索引+grep 兜底两级设计，比精确索引便宜两个数量级。
- **去向**：**武器库**。

### c3. transcript 挖矿回灌+空值哲学
- **本质**：扫 `~/.claude/projects` 历史 transcript 估算成本/时长回灌台账；定价表内嵌且与真实 transcript 对过账，查无定价或 fast-mode 回复一律留空——"an empty cost beats a guessed one"。
- **锚证**：`hooks/ponytail-band-import.js:14` CSV_HEADER **16 列**（现场 tr 计数）硬编码、由测试与 metrics.ts 锁相等；`:16-19` 定价表注释（来源 URL+核对日期 2026-10-17+Opus 5.5/Fable 5.1 与 Claude Code 自报总额对过）+`:20` OPUS 单价；调用侧 `ponytail-mode-tracker.js:86` detached spawn+stdio ignore 后台跑（`:82-84` detached 让导入进程在钩子 process.exit 后存活），用户立刻收到确认不阻塞对话。
- **可迁移**：一切从历史会话/日志回填度量的工具——宁可空值不可猜值（猜出来的数字会被当真数据消费）；长任务后台化三件套 detached/stdio ignore/即时确认。
- **去向**：**武器库**。

## d) 方法论

### d1. 一致性测试防不住集体漂移（外部锚点方法论）
- **本质**：#260/#262 事故的普适教训——N 份副本互检只能证明彼此相同，证不了跟上事实；解法是给一致性找副本之外的参照物：release tag（发布事实）、金丝雀不变量（语义事实）、生成器（结构事实），三种锚各封一种漂移。
- **锚证**：`check-versions.js:5-8` "every manifest stayed stale at 4.7.0 *together* while the release moved on, so they 'agreed' and the test passed"（头注释即完整事故存档）；`:60-70` tag 外锚；`check-rule-copies.js:44-56` 金丝雀语义锚；`build-openclaw-skills.js` 生成器锚（副本从真源生成，漂移在提交时爆）。
- **可迁移**：一切多副本一致性守卫设计——互检是必要不充分；守卫评审必问"所有副本一起错时谁报警？"。
- **去向**：**纯认知**（与 a1/a2 互引；CAPABILITY-INDEX 数字口径审计法同族）。

### d2. fail-open 与 fail-closed 的方向按错误代价选
- **本质**：同一仓两个相反默认值并存——人格注入链一切失败 fail-open（宁多注入一份规则，不可静默丢人格），网关权限检查 fail-closed（检查器异常即拒绝）；方向判据是错的代价不对称性。
- **锚证**：`ponytail-subagent.js:32-40` 坏正则当无 matcher 注入、`:63-67` 坏 stdin 照样注入、`:68-70` vm 超时 "fails open like every other doubt"；`__init__.py:147-157` `_slash_access_denied` 的 `:156-157` `except Exception: return True`（检查器异常→拒绝，因为这是权限边界）。
- **可迁移**：任何既有注入又有鉴权的系统——写代码前先给每条错误路径定方向：漏注入损失体验，漏拦截损失安全；同仓双方向并存不是不一致，是代价分区的成熟标志。
- **去向**：**武器库**。

### d3. SKILL.md 三路消费单真源（一源多形态）
- **本质**：一份规则真源按消费方能力出三种形态——JS 钩子按档动态过滤注入（强度表行级裁剪）、静态宿主全量常驻、第三方市场生成副本只改 frontmatter；markdown 可被程序安全裁剪靠"引号限定"这类轻量语法约定。
- **锚证**：`ponytail-instructions.js:11-41` filterSkillBodyForMode（`:22` 强度表行 `| **label** |` 匹配、`:28-32` worked example 必须带引号值 `- lite: "..."` 才当档位行——注释明言防普通 bullet 恰以模式词开头被误杀 #571）；`:43-75` 文件缺失回退内置精简版（宁给旧版规则不给空人格，#1032 变体）；静态线 gemini-extension.json:5 一行接入=成本下限；生成线 build-openclaw-skills.js 只重写 frontmatter。图谱佐证：imports 23+related 42+configures 35+depends_on 27 边型分布（现场 Counter 计数）里 configures/documents/triggers 三类边全是工人为"非 import 依赖"补的（见 e4）。
- **可迁移**：内容资产多消费方设计——一个真源+按消费方裁剪，比 N 份成品好维护；"引号限定"是让 markdown 变成可安全程序化处理格式的最小语法投资。
- **去向**：**武器库**。

## e) 反模式坑

### e1. 口径漂移家族（宣传/注释/文档/自家产物四层）
- **本质**：同一事实四个口径层各自漂移——徽章数、代码头注释名单、文档计数、甚至自家分析产物，全部需要现场重数。
- **锚证**：①README.md:22 徽章 "works with 20 agents" vs INSTALL.md 现场计数 **29** 个点名宿主/入口（21 个 `## ` 节=17 专节+3 节内嵌套+兜底新增 9）；②`ponytail-activate.js:2-3` 头注释六宿主名单含 Grok 不含 Qoder vs `ponytail-runtime.js:20-33` 判定链含 Qoder 不含 Grok（Grok 无自有 env 指纹落入 skills 档——读代码以判定链为准）；③自家产物两处：ONBOARDING §6"15 列表头"实为 **16 列**（band-import.js:14 现场 tr 计数）、§1"22 个 ## 节"实为 **21 个 `## `**（22 是 `^#` 计数混入 H1）。
- **可迁移**：引用任何仓的数字前现场重数（grep -c/tr/wc）；徽章/注释/文档三层口径只信代码与现场计数——CAPABILITY-INDEX"数字口径现场计数审计法"第 4 仓实证，**本仓连自家 ONBOARDING 都中招两处**（本卡即勘误载体）。
- **去向**：**纯认知**（口径纪律再实证+自家产物纠偏）。

### e2. i18n 无 CI 锁纯约定（治理配比的清醒取舍）
- **本质**：规则副本七处机器锁死、翻译四语零 CI——不是疏忽是排序：翻译过期代价（措辞略旧）与规则漂移代价（行为分叉）不同量级；机器锁预算花在行为资产上，翻译用"英文版唯一权威+免责声明"兜底。
- **锚证**：grep tests/ scripts/ .github/workflows/ 零 i18n 引用（现场计数 0）vs check-rule-copies.js 全套机器锁；`i18n/README.zh-CN.md:45` 固定声明"本文译自英文 README。如有出入，以英文版为准"+`:44` 五语互链导航；package.json:24-36 files 白名单不含 i18n/——四语消费终止于 GitHub 页面，npm 安装者永远拿不到翻译。
- **可迁移**：治理预算分配——上锁清单的准入判据=漂移代价量级（会改变行为的上机器锁，只影响观感的用声明兜底）；"不锁"要像本仓一样是写下来的排序决策而非遗忘。
- **去向**：**纯认知**。

### e3. tour 字段名坑：onboard_prep 的 title 硬索引（流水线侧）
- **本质**：消费子代理产物的工具 schema 容差不彻底——layers 的 id 缺席早有容差（zoo 轮钉版），tour 的 title 仍是硬索引 `s["title"]`；本仓 understand 轮子代理 tour 产物用 name 字段，onboard_prep 当场 KeyError 崩。
- **锚证**：`~/ai/pipeline-bin/understand/onboard_prep.py:54` `tour_out.append({"order": s.get("order") or s.get("id", ""), "title": s["title"], ...})` 硬索引 vs `:43-45` layers 侧 `l.get("id") or f"L{li+1:02d}"` 容差先例（同文件一容忍一硬 index 的不对称）；本仓最终图谱 tour 字段=title/id/nodeIds/description（现场 python 读 knowledge-graph.json 验证——崩后按 title 重产才落地）。
- **可迁移**：一切消费 LLM/子代理产物的工具——schema 容差要么全覆盖要么写进派发模板硬条款；修一处容差必须排查同文件同族硬索引（layers 修了 tour 没修=补丁不彻底的实例）。
- **去向**：**武器库**（pipeline-bin 修复项：onboard_prep.py:54 改 `s.get("title") or s.get("name", "")`）。

### e4. scanner importMap 深盲区四类（JS/混合仓实证）
- **本质**：静态 import 扫描对"非 import 语义的依赖"系统性失明——本仓 92 文件只有 13 文件 23 边入 importMap，最终 307 边中 related 42/configures 35/depends_on 27 大半靠工人源码重扫补：Python pathlib 文件读、TS type-only import、JSON 清单→脚本挂载、脚本对文档的文件 I/O 四类全盲。
- **锚证**：`.understand-anything/intermediate/import-map.json` stats 现场读取=filesScanned 92/filesWithImports 13/totalEdges 23（与最终图 imports 边 23 精确相等——scanner 只贡献了这一种边型）；四类实例：`__init__.py:61` 读 SKILL.md 是 pathlib 文件读非 import（Python 零覆盖）、band/*.tsx→types.d.ts type-only、hooks JSON→JS 挂载（claude-codex-hooks.json:9）、check-rule-copies.js:19-27 读七副本文件 I/O。
- **可迁移**：understand 流水线 JS/混合仓派发模板必备条款；任何静态依赖分析——依赖不止 import 一种语义，配置挂载与文件读写同样是依赖边。与 CAPABILITY-INDEX 已升格的"TS workspace 包名盲区""tree-sitter 导出盲区"同家族第三形态。
- **去向**：**skill 候选**（并入 scanner 盲区家族清单）。

---

## 去向汇总

| 去向 | 条目 |
|---|---|
| skill 候选 | a1（多副本机器锁）、a5（钩子生存契约）、b3（常驻注入 cache 经济学）、e4（scanner 盲区四类） |
| 武器库 | a2、a3、a4、b2、c1、c2、c3、d2、d3、e3 |
| 纯认知 | b1、d1、e1、e2 |

> 终版 **18 条**（a5/b3/c3/d3/e4）。锚证全部 2026-11-21 现场重核（cat -n/awk NR/grep -n/tr 计数/json stats 直读）；自家 ONBOARDING 两处口径漂移勘误在 e1。
