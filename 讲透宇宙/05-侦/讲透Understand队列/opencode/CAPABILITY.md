# opencode 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令 2026-11-19）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+file:line 锚证（全部 2026-11-21 现场 `cat -n`/`grep -n` 重核）+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（2473n/6501e/15 层@031f82a）+ ONBOARDING.md（105 锚）+ explain 01-12（501 锚）。
> 口径纪律：所有计数为本轮现场数，与 ONBOARDING/图谱摘要不一致处以现场为准（见 e4）。

## a) 工程模式

### a1. 四轴 Route 分解 + profile 表免 fork（含「不符就写专用构造器」宪章）
- **本质**：把「连一家 LLM 厂商」分解为四个正交轴——Protocol（说什么 API）/Endpoint（发到哪）/Auth（怎么认证）/Framing（怎么切帧），`route.with(patch)` 不可变补丁让新厂商只写一行 profile、协议代码零 fork；且立宪章：新 route 不符合四轴模型就写专用构造器，不提前加宽公共面。
- **锚证**：`packages/llm/src/route/client.ts:304-316`（Route.make 文档四轴+宪章原文 "add a purpose-built constructor rather than widening the public surface preemptively"）；`client.ts:38-55`（Route 接口，`:47` with(patch)）；`providers/openai-compatible-profile.ts:6-16`（9 家 profile 表：baseten/cerebras/deepinfra/deepseek/fireworks/groq/openrouter/togetherai/xai，每条仅 provider+baseURL 两字段）；`providers/openai-compatible.ts:38-52`（define 工厂）+`:59-65`（7 家一行接入，openrouter/xai 因额外逻辑走独立文件）。
- **可迁移**：任何多厂商/多租户适配层（LLM 网关、支付渠道、云厂商 SDK 封装）——**先找正交轴再写适配器**，轴对了新增一家=加一行数据。
- **去向**：**skill 候选**（llm-provider-adapter 配方主骨架）。

### a2. cache-policy 三断点经济学（把成本账写进注释）
- **本质**：默认 `"auto"` 恰在三个位置打 prompt-cache 断点——最后一个工具定义、最后一个 system part、最后一条 user message；经济学论证直接写在代码注释里（写 1.25x、读 0.1x，5 分钟内复用一次即回本），且只对尊重 inline cache 标记的协议生效。
- **锚证**：`packages/llm/src/cache-policy.ts:18-22`（AUTO={tools:true, system:true, messages:"latest-user-message"}）；`:27-29`（undefined→auto 的算账注释 "a single reuse within 5 minutes already wins"）；`:42`（RESPECTS_INLINE_HINTS=["anthropic-messages","bedrock-converse"]，OpenAI/Gemini 隐式缓存跳过整趟 pass）。
- **可迁移**：一切 agent harness 的缓存策略设计——回合内多轮 tool 往返共享稳定前缀，断点打在「回合内不变的最后一样东西」上；隐式缓存协议白名单避免无效标注。
- **去向**：**skill 候选**（一句话可执行的缓存首则）。

### a3. doom-loop 检测：阈值 3 + 同名工具 + JSON.stringify 相等输入
- **本质**：死循环检测只需要三个原子条件——最近 N=3 个 part 全是工具调用、工具名相同、输入经 `JSON.stringify` 后逐字相等；命中即走权限系统 ask（permission: "doom_loop"，可 always 记忆豁免）。
- **锚证**：`packages/opencode/src/session/processor.ts:32`（DOOM_LOOP_THRESHOLD=3）；`:425-438`（slice(-3)+every 判定：part.type==="tool" && part.tool===value.name && 状态非 pending && `JSON.stringify(part.state.input)===JSON.stringify(input)`）；`:441-448`（permission.ask 挂起等人）；`agent/agent.ts:108`（默认 doom_loop:"ask"）。
- **可迁移**：任何 agent loop 的防呆底线——比「计数器+冷却」精确（同名同参才触发），误报率低；阈值 3 是「两次可能是合理重试，三次必是循环」的经验值。
- **去向**：**skill 候选**（agent-harness 三行防线，今天就能抄）。

### a4. edit.ts 九级 Replacer 渐进回退链（模糊意图→可靠编辑）
- **本质**：模型给的 oldString 与磁盘内容常有空白/缩进/转义偏差，解法是九个 Replacer 从「完全精确」到「锚点+Levenshtein 相似度」逐级放松、任一级唯一命中即止；全 miss 报精确错误、多命中要更多上下文——用渐进链换成功率。
- **锚证**：`packages/opencode/src/tool/edit.ts:681-691`（九级数组：SimpleReplacer→LineTrimmedReplacer→BlockAnchorReplacer→WhitespaceNormalizedReplacer→IndentationFlexibleReplacer→EscapeNormalizedReplacer→TrimmedBoundaryReplacer→ContextAwareReplacer→MultiOccurrenceReplacer）；配套细节：BlockAnchor 相似度阈值单候选 0.0/多候选 0.3（`:216-217`）、BOM 保留（`:92-96`）、行尾风格检测（`:125-127`）、Effect Semaphore 文件锁内写入（`:35-45`）。姊妹模式——builtin 之首的 `invalid` 伪工具（`tool/invalid.ts:9-21`）：模型调了参数非法的工具时，系统用一个 description="Do not use" 的伪工具把错误文案作为工具输出回灌，让模型重写——**错误通道即模型反馈通道**。
- **可迁移**：一切「LLM 输出不可靠但目标可验证」的场景（文件编辑/SQL 生成/JSON 修复）——链序即语义优先级，精确永远最先；InvalidArgumentsError 是协议不是异常。
- **去向**：**skill 候选**（edit-tool-fuzzy-match 九级算法群完整可抄）。

### a5. 工具面三层门控：无条件 + flag 门控 + 模型级互斥
- **本质**：工具暴露面分三层收敛——13 个无条件工具常驻、5 个实验工具按配置 flag 门控（question/scout×2/lsp/plan）、edit/write 与 apply_patch 按模型家族互斥二选一（GPT 系偏爱 search-replace 补丁、其余用旧式 edit），满配 18。
- **锚证**：`packages/opencode/src/tool/registry.ts:248-266`（builtin 数组现场清点：invalid/shell/read/glob/grep/edit/write/task/fetch/todo/search/skill/patch 共 13 无条件；question 需 questionEnabled、repo_clone+repo_overview 需 experimentalScout、lsp 需 experimentalLspTool、plan 需 experimentalPlanMode 且 client==="cli"）；`:322-325`（usePatch = modelID 含 "gpt-" 且非 oss 非 gpt-4 → 保留 patch 隐藏 edit/write，反之亦然）。
- **可迁移**：agent 工具注册器设计——**实验功能用 flag 而非分支，模型差异用注册期过滤而非运行时 if**，模型看到的工具面永远干净。
- **去向**：**武器库**。

### a6. executor 单一词源三通道脱敏 + 指数抖动重试
- **本质**：敏感名词源（authorization|api-key|token|secret|signature|...）一份正则同时供 headers/URL query/body field 三通道脱敏，避免三处各自维护漂移；重试是指数退避±20% 抖动（500ms 起、10s 封顶、仅 429/503/504/529），retry-after 解析三格式（ms/秒/HTTP-date）。
- **锚证**：`packages/llm/src/route/executor.ts:40-53`（"One source of truth for what counts as a sensitive name across headers, URL query keys, and field names" 注释+SENSITIVE_NAME_SOURCE/REDACT_JSON_FIELD/REDACT_QUERY_FIELD 三正则同源）；`:59-74`（redactHeaders/redactUrl）；`:90`（retryableStatus）；`:334-341`（retryDelay=Random.nextBetween(min(BASE×2^attempt×0.8,MAX), min(×1.2,MAX))）；`:34-37`（BODY_LIMIT=16384/MAX_RETRIES=2/BASE=500/MAX=10000）。
- **可迁移**：一切要打错误日志/遥测的 HTTP 客户端——**脱敏词源单一化**是防泄漏漂移的关键；抖动重试三常量可直接抄。
- **去向**：**武器库**。

## b) 领域心智模型

### b1. Effect Service/Layer 组合学（54 层 mergeAll + 全局 memoMap）
- **本质**：整个应用=54 个 defaultLayer 的 Layer.mergeAll 平铺合并（依赖图由 provideMerge 收口），ManagedRuntime 只建一次、memoMap 全局共享让同一 Layer 处处注入同一实例；纪律是「一服务一模块：扁平顶层导出+traced Effect 方法+显式 layer+底部自重导出」。
- **锚证**：`packages/opencode/src/effect/app-runtime.ts:62-117`（AppLayer 现场逐层数=54：Npm→AppFileSystem→...→DataMigration）；`:117-119`（provideMerge(InstanceLayer/Observability)+ManagedRuntime.make(AppLayer,{memoMap})）；`specs/effect/guide.md:11`（"Use one module per service" 宪章）；现场计数 Context.Service 出现 101 处（core+opencode+llm 三包 grep）。对照物：`core/effect/memo-map.ts` 全文 3 行、核心一句 `Layer.makeMemoMapUnsafe()`——全应用共享记忆化的最小实现。
- **可迁移**：读懂一切 Effect 生态代码的前置地图；自建 TS 服务化系统时「Layer 平铺合并+单一 memoMap」是防重复实例的标准姿势。
- **去向**：**纯认知**（Effect 生态阅读钥匙）。

### b2. TS monorepo 平铺契约 + 版本锁定共同体
- **本质**：核心包不走构建——exports 就是 `{"./*": "./src/*.ts"}` 子路径直映射源码、无 index barrel（消费 427 条 import）；7 个发布包版本全锁 1.15.12 步调一致；跨包依赖版本用 **bun workspaces catalog**（根 package.json workspaces.catalog，如 effect: 4.0.0-beta.66）统一钉死——一处改版全仓生效。
- **锚证**：`packages/core/package.json` 与 `packages/opencode/package.json` exports 字段（现场 python 读出均为 `{"./*":"./src/*.ts"}`）；`packages/core/src/index.ts` 不存在（现场 ls 验证）；427 条消费者（grep `from "@opencode-ai/core/` 含 ts+tsx 现场计数）；7 包 version 全 1.15.12（opencode/core/llm/sdk/js/plugin/http-recorder/function 逐包 grep）；根 package.json workspaces.catalog（**勘误：ONBOARDING 称 pnpm catalog，现场实为 bun workspaces catalog，本仓 packageManager=bun@1.3.14，见 e4**）。注意 llm 包例外：exports 是 named 键清单（./route/./provider/...）——公共 API 包才需要边界。
- **可迁移**：TS monorepo 治理三板斧——内部包平铺直映源码（省构建+类型直通）、对外包 named 键划边界、catalog 锁版本共同体。
- **去向**：**武器库**（monorepo 决策卡）。

### b3. bun 双后端条件导入（#db/#pty 内部通道）
- **本质**：package.json imports 字段声明 `#db`/`#pty` 私有通道，按运行时条件解析到 `.bun.ts`/`.node.ts` 双实现（default 落 bun）——同构 SQLite/PTY 能力在两个运行时各有一份后端，业务代码只 import 通道名。
- **锚证**：`packages/opencode/package.json` imports 字段（现场读出：`#db`→bun:`src/storage/db.bun.ts`/node:`db.node.ts`/default: bun；`#pty` 同构映射 `src/pty/pty.{bun,node}.ts`）；消费端 `storage/db.ts` 经 `#db` 取驱动后做 WAL/busy_timeout/cache_size PRAGMA 调优。
- **可迁移**：任何「一套代码跑多运行时/多平台」的 TS 项目（bun/node/Electron/浏览器）——**用 imports 通道名隔离平台差异，别让条件 import 散落业务代码**。
- **去向**：**武器库**。

### b4. cassette 录制回放测试学（record/replay 自动切+拒写密钥+CI 静默 skip）
- **本质**：LLM 协议测试不联网——本地 RECORD=true 录磁带（含 secret 扫描，命中拒写 UnsafeCassetteError）、CI 无磁带自动 test.skip 而非 fail、回放时请求不匹配磁带即 transportError（"Fixture does not match the current request"）；磁带名三态派生：显式 cassette 名 > `{prefix}/{kebab(target)-scenarioId}` > kebab(测试名)。
- **锚证**：`packages/http-recorder/src/cassette.ts:58-59`（failIfUnsafe→UnsafeCassetteError 拒写）；`:41-42`（hasCassetteSync=fs.existsSync）；`packages/llm/test/recorded-runner.ts:68-75`（RECORD 环境变量切模式+无磁带 skip）；`recorded-utils.ts:52-57`（cassetteName= options.cassette ?? `${prefix}/${options.id ?? kebab(name)}`）；`recorded-golden.ts:40-41`（defaultPrefix=`{provider}-{protocol}[-websocket]`）+`:77`（id=`{kebab(targetName)}-{scenarioId}`）；`http-recorder/src/effect.ts:119/125`（不匹配即报错的两道闸）。
- **可迁移**：一切外部依赖重的集成测试（LLM/支付/地图 API）——录制一次、CI 永久回放、密钥防泄漏、缺口静默跳过不挡 CI。
- **去向**：**skill 候选**（与 c2 合并成完整配方）。

### b5. 厂商碎片化翻译层：19+1 条溢出正则 × Usage 双口径代数
- **本质**：同一事实（上下文超限/token 用量）每家厂商表达不同，需要两层翻译——①溢出报错：19 条正则逐条标注厂商（Anthropic/Bedrock/OpenAI/Gemini/xAI/Groq/Copilot/llama.cpp/LM Studio/MiniMax/Kimi/vLLM×3/Ollama/Mistral/z.ai...）+1 条「400/413 (no body)」空响应体兜底；②Usage 口径：OpenAI 系报「包含式总量+cached 子集」而 Anthropic 报「non-cached only」，统一契约是总量直传、派生差值**只做减法方消费**（subtractTokens 带 Math.max(0,...) 防负）。
- **锚证**：`packages/opencode/src/provider/error.ts:24-44`（OVERFLOW_PATTERNS 19 条逐条厂商注释）+`:55-62`（no-body 兜底，注释点名 Cerebras/Mistral）+`:22-23`（出处：改编自 badlogic/pi-mono）；`packages/llm/src/protocols/openai-chat.ts:295-314`（"inclusive total with cached subset" 注释+mapUsage：inputTokens 直传 prompt_tokens、nonCachedInputTokens=subtractTokens 派生）；`protocols/shared.ts:68-72`（subtractTokens：undefined 短路+Math.max(0,...)）+`:74-82`（sumTokens 注释点明 Anthropic 反向口径）。
- **可迁移**：一切多 LLM 厂商聚合层（网关/评测框架/成本看板）——**错误文案正则库可直接抄**，Usage 换算记住「总量直传、差值派生、消费方永不减法」。
- **去向**：**武器库**（正则库+口径代数两件套）。

## c) 工具配方

### c1. workspace exports AST 重扫 + named 键陷阱（TS 仓 scanner 盲区补偿）
- **完整配方**：understand/scanner 解析不了 `{"./*":"./src/*.ts"}` 平铺桶导出（无 barrel 无相对路径），补偿法=①读双 package.json 的 exports 建「包名→源码根」映射表；②对 `from "@opencode-ai/core/xxx"` 类 import 按 `包名+子路径→packages/core/src/xxx.ts` 重写端点再 AST 重扫补边；③**陷阱**：exports 可能是 `./*` 通配（core/opencode）也可能是 named 键清单（llm 的 ./route/./provider/...）——映射表必须先判键形态，通配键走拼接、named 键走精确查表，混用会把 named 键当路径拼出幽灵文件。
- **锚证**：双形态并存现场实证（core/opencode `{"./*"}` vs llm named 键清单）；427 条 core 消费边全靠重扫（ONBOARDING 第八节）；图谱批回执佐证 `intermediate/batch-21-part-1.json`（"scanner 漏边已由 AST 重扫补齐"）、`batch-50.json`（"scanner 未捕获的 7 条内部 import 已按 AST 重扫补齐"）。
- **可迁移**：一切基于静态分析的 TS monorepo 工具（图谱/依赖审计/迁移扫描）；判据一句话——**exports 键形态先于路径解析**。
- **去向**：**武器库**（understand 流水线 TS 仓派发模板条款）。

### c2. cassette 消费链静态推导法（期望名规则判活跃/遗留磁带）
- **完整配方**：判定「哪些录像磁带还活着」不用跑测试——①从 recorded-golden.ts 抽 defaultPrefix 规则（`{provider}-{protocol}[-websocket]`）与 id 规则（`{kebab(targetName)}-{scenarioId}`）；②对全部 recorded 测试文件静态求期望磁带名集合；③与盘上 fixtures/recordings/*.json 对照——不在期望集=遗留磁带（两代命名断代的死数据）。
- **锚证**：规则源 `packages/llm/test/recorded-golden.ts:40-41/77` + `recorded-utils.ts:52-57`；现场对照：recordings 共 40 枚（11 子目录），`openai-chat/` 下 4 枚全是旧代标题式命名（continues-after-tool-result/drives-a-tool-loop-end-to-end/streams-text/streams-tool-call），而 `openai-responses/` 内新旧并存（gpt-5-5-streams-text.json 旧式 vs openai-responses-gpt-5-5-image-tool-result.json 新式=协议前缀+模型+场景）——旧式不满足期望名规则即不被回放。
- **可迁移**：一切 fixture/快照资产的活性审计（金数据/黄金文件/mock 库）——**消费规则静态可推，死活判定不必执行**。
- **去向**：**武器库**（与 b4 合并为 cassette 测试学 skill）。

### c3. drizzle 迁移表生命周期审计二连命令
- **完整配方**：①`ls packages/opencode/migration/ | sort`——目录名前缀即时间戳，按序排出 schema 演化时间线；②`grep -rn "表名" migration/*/migration.sql`——一个表的 CREATE/ALTER/DROP 全生涯一目了然。两命令合用可回答「这张表几岁、改过几次、还活着吗」。
- **锚证**：现场 20 个迁移目录（20260127222353_familiar_lady_ursula 初始建七表 → 20260511000411_data_migration_state）；session_entry 全生涯：`20260413175956_chief_energizer/migration.sql:1`（CREATE TABLE session_entry）→ `20260427172553_slow_nightmare/migration.sql:11-13`（DROP INDEX×3）+`:17`（DROP TABLE session_entry）——创建到删除恰好两周（04-13→04-27）。
- **可迁移**：任何 drizzle/prisma/rails-migration 系仓的 schema 考古；目录名随机 slug（Slug.create 产物）不影响时间线——**前缀时间戳才是排序键**。
- **去向**：**武器库**。

## d) 方法论

### d1. 迁移链叙事审计：改名=弃旧建新（无数据搬运的工程决策）
- **本质**：读迁移链不能只看 DDL 还要看「数据去哪了」——session_entry→session_message 改名走的是「建新表+DROP 旧表」而非 INSERT 搬运，说明两周生命期内该表尚无必须保留的生产数据；迁移目录名是随机 slug，真相在前缀时间戳排序的时间线里。
- **锚证**：`packages/opencode/migration/20260427172553_slow_nightmare/migration.sql`（:1-8 建新表 session_message、:17 DROP 旧表，全程零 INSERT INTO SELECT）；对照 `20260413175956_chief_energizer/migration.sql:1`（两周前才创建）；配套活标本：`session/processor.ts:215/251/309/364` 四处 `TODO(v2): Temporary dual-write`——v2 事件与旧表双写期，读代码时双写点=真实数据路径所在。
- **可迁移**：接手任何有迁移史的数据库——**表的生命周期叙事（创建/改列/改名/删除）是理解数据模型的捷径，双写 TODO 是迁移期代码的路标**。
- **去向**：**纯认知**（+c3 命令配对的解读框架）。

### d2. 死资产三重判定法（零 import + 权限名残留 + 硬编码外部路径）
- **本质**：判定「工具/提示词资产已死」用三重独立证据——①源码零 import（grep 全 src 无消费）；②它的权限名/事件名还在别处硬残留（活代码引用死概念，最易误导）；③文件内容含开发者本机路径（拷贝未清理的化石特征）。三者齐备可判死。
- **锚证**（本仓三枚全实证）：`session/prompt/copilot-gpt-5.txt` 与 `session/prompt/plan-reminder-anthropic.txt` 为目录里仅有的两个零 import 文件；plan-enter.txt 孤儿（`tool/plan.ts:10` 只 import plan-exit.txt、`:14` 只定义 PlanExitTool）**但 plan_enter 权限名残留 4 处**（`agent/agent.ts:114/138`、`cli/cmd/run.ts:379`、TUI `routes/session/index.tsx:302` 还在按 part.tool==="plan_enter" 切 agent）；plan-reminder-anthropic.txt:10 硬编码 `/Users/aidencline/.claude/plans/happy-waddling-feigenbaum.md`（上游作者本机路径）。
- **可迁移**：一切提示词资产/工具面/配置键的考古清理——**第二重（名字残留）单独出现时要警惕：别误以为功能还在**。
- **去向**：**武器库**（死代码审计规程）。

### d3. 口径现场计数纪律（图谱摘要/文档数字一律重数）
- **本质**：图谱摘要、ONBOARDING、README 里的计数是「生成时刻的快照」，引用前必须现场重数——且要写明口径（含不含 tsx/哪个目录/哪种正则），同仓两个口径差 21 条（406 vs 427）都「对」。
- **锚证**：本轮重核差异五处——Context.Service 98（ONBOARDING）→101（现场三包 grep）；AppLayer「52 层」→54（现场逐行数 app-runtime.ts:62-117）；core 消费 427（含 tsx）vs 406（仅 ts）；edit.ts Replacer 链=9（数组权威）而 `grep -c "Replacer"`=10（含一个非链内匹配——**计数命令与计数目标要对齐**）；主题 34→33、route 文件 64→63（ONBOARDING 已记录）。
- **可迁移**：一切引用数字的场合（技术写作/评审/汇报）——**数字带口径，口径带命令**；「grep -c 计数」与「语义计数」错位是最常见假数据源。
- **去向**：**纯认知**（写作纪律，与 practice-methodology 数字归属先问全量口径互证）。

## e) 反模式坑

### e1. 死资产三枚：零引用提示词×2 + 孤儿工具描述（拷贝化石）
- **本质**：提示词目录里躺着三具尸体——两枚零 import 的 .txt、一枚配套工具已删的孤儿描述；最阴险的是其中一枚还带着上游作者的本机绝对路径，证明它是「从别的仓拷来忘了删」的化石而非本仓资产。
- **锚证**：`packages/opencode/src/session/prompt/copilot-gpt-5.txt`（全 src 零 import；system.ts 的 provider() 对 copilot-gpt-5 类 id 走通用 gpt 分支永不选中）；`session/prompt/plan-reminder-anthropic.txt:10`（`/Users/aidencline/...` 硬编码路径）；`tool/plan-enter.txt`（plan.ts:10 只导 plan-exit.txt）。
- **可迁移**：拷贝借鉴提示词/配置进自己仓时**必删本机路径**；提示词资产要像代码一样有消费链可查。
- **去向**：**纯认知**（d2 的案例集）。

### e2. 硬编码开发者路径两处（工具脚本不可移植）
- **本质**：drizzle.config.ts 与 trace-imports.ts 把开发者本机绝对路径写死——在这台机器上能跑，换机器即炸；这类文件最擅长在「没人跑的脚本」里潜伏。
- **锚证**：`packages/opencode/drizzle.config.ts:8`（url:"/home/thdxr/.local/share/opencode/opencode.db"）；`packages/opencode/script/trace-imports.ts:5`（BASE_DIR="/home/thdxr/dev/projects/anomalyco/opencode/packages/opencode"）。
- **可迁移**：生成迁移/分析脚本一律走环境变量或相对仓根解析；接手新仓先 grep `/home/\|/Users/` 清点地雷。
- **去向**：**纯认知**。

### e3. nix 文件名连字符/下划线不匹配（默认实参指向不存在的文件）
- **本质**：nix/opencode.nix 的默认参数 `node_modules ? callPackage ./node-modules.nix` 用连字符，磁盘实际是 node_modules.nix 下划线——默认求值路径错误，nix 构建在「改这个参数」之前起不来。
- **锚证**：`nix/opencode.nix:14`（callPackage ./node-modules.nix）vs `ls nix/`（node_modules.nix，现场验证 node-modules.nix 不存在）。
- **可迁移**：nix/构建脚本里路径参数必须现场验存在；连字符-下划线是最常见的一字符级漂移。
- **去向**：**纯认知**。

### e4. 口径漂移族（文档↔代码↔图谱摘要三级失真）
- **本质**：同一数字在文档/图谱/现场三处各说各话——Replacer「十个」（图谱）vs 9（数组）；Context.Service 98 vs 101；AppLayer 52 vs 54；ONBOARDING 称「pnpm catalog」而现场是 bun workspaces catalog（本仓 packageManager=bun@1.3.14，catalog 就在 workspaces 字段里——本轮新勘误）；主题 34 vs 33。失真方向不定，**唯一可靠的是现场重数**。
- **锚证**：各条见 d3 锚账；catalog 勘误锚=根 package.json `packageManager:"bun@1.3.14"` + workspaces.catalog 字段（现场 python 读出，effect:"4.0.0-beta.66" 等 50+ 条目）。
- **可迁移**：读任何高演化速度的仓——文档口径只作考古素材，工程决策前一律重数（UCCL e11 同族，跨仓再证）。
- **去向**：**纯认知**。

### e5. specs 陈旧引用族（文档引用不存在的文件）
- **本质**：specs 蓝图引用 `src/session/event-error.ts`（不存在）；facades.md 记录的「仅剩两处 runtime 门面」需对照源码现状读——specs 是某个历史时刻的快照，与 HEAD 有时间差。
- **锚证**：`packages/opencode/specs/effect/error-boundaries-plan.md:142`（引用 event-error.ts，现场 ls 不存在）；`specs/effect/facades.md:9/196-197`（现存门面清单 src/npm/index.ts 的 Npm + src/cli/cmd/tui/config/tui.ts 的 TuiConfig）。
- **可迁移**：读设计文档先验引用目标存在性（UCCL e4/e8 同族第三例）；**specs 的价值是理解演化意图，不是现状**。
- **去向**：**纯认知**。

---

## 去向汇总

| 去向 | 条目 |
|---|---|
| skill 候选 | a1（llm-provider-adapter）、a2（cache-policy）、a3（doom-loop）、a4（九级 Replacer）、b4+c2（cassette 测试学） |
| 武器库 | a5、a6、b2、b3、b5、c1、c2、c3、d2 |
| 纯认知 | b1、d1、d3、e1、e2、e3、e4、e5 |

> 终版 **22 条**（a6/b5/c3/d3/e4 五类齐全；每条锚证 2026-11-21 现场 grep -n/cat -n 重核，含两处对 ONBOARDING 的勘误升级：catalog 归属 bun、AppLayer 54 层）。
