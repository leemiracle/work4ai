# opencode（anomalyco fork）能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令 2026-11-19）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+file:line 锚证（全部 2026-11-21 现场 `cat -n`/`grep -n`/python 计数重核）+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（3688n/8395e/16 层@1ec6bdc8）+ ONBOARDING.md（51 锚）+ explain 01-12（579 锚）。
> **萃取边界**：上游 sst/opencode 同源资产已在上游仓 CAPABILITY.md 萃取（四轴 Route/doom-loop/九级 Replacer/cassette/口径计数纪律等 22 条），本卡专注 **fork 十周分化增量**；同源条目只标注血缘不重复展开。
> 口径纪律：fork 对比数字全部基于两仓真 diff 现场计数（comm/find/python 三法），与 ONBOARDING 不一致处以现场为准（见 e2，本轮修正 ONBOARDING 三处）。

## a) 工程模式

### a1. LayerNode：把 DI 组合升为类型级 DAG（编译期报"Missing dependencies"）
- **本质**：Effect Layer 的运行时组合之上再造一层节点抽象——Node{kind: layer/unbound/group, dependencies[], tag}，依赖完备性用条件类型在**编译期**校验：缺依赖时产出一个 `{ readonly "Missing dependencies": ... }` 类型的字面量对象，错误信息直接是类型名；输出/错误类型经 `$OutputType/$ErrorType` unique symbol 携带，tag 用 `Brand.nominal` 名牌化防串。
- **锚证**：`packages/core/src/effect/layer-node.ts:9-14`（CheckDependencies→Missing dependencies 编译期报错对象）；`:15-16`（$OutputType/$ErrorType unique symbol）；`:18-20`（Brand.nominal Tag）；`:22-31`（Node 接口三 kind+dependencies）；`:41-45`（CheckTags→"Invalid tag dependencies" 同法校验标签依赖合法性）；`:211`（hoist）/`:250`（compile）；`:135-150`（replacementNode：L144-145 name 不符 throw、L147-148 tag 不符 throw——运行时替换也要过名牌关）。全文 333 行（wc 现场）。
- **可迁移**：任何 TS 大型系统的装配层设计——**把"依赖图正确性"从运行时异常提前到编译期类型错误**，是 Effect Layer 之上值得抄的一层；做法可移植到 Zod/TypeScript 任意 schema 组合场景。
- **去向**：**skill 候选**（type-level-dag 装配模式，与上游 b1 Effect 组合学形成"运行时组合→类型级推理"两代对照）。

### a2. 两级作用域拓扑 + 位置级服务全集（location 依赖 global 的标签代数）
- **本质**：用 `LayerNode.tags({location: ["global"], global: []})` 一行声明两级拓扑约束——location 节点只能依赖 global 节点（反向禁），编译期由 CheckTags 卡死；36 个服务 node 组成 locationServices 组，`buildLocationServiceMap` 为每个 Location.Ref **实例化整套服务**，实现多位置工作区的服务隔离；最深的一句注释钉版：replacement 必须在 hoist 期间应用——"replacements 可引入新的带标签依赖，hoist walk 是唯一能把它们切回来的通道"。
- **锚证**：`packages/core/src/effect/app-node.ts:3-6`（tags 两级配置）`:11-12`（makeGlobalNode/makeLocationNode 工厂）`:14`（自重导出）；`packages/core/src/location-services.ts:42-79`（36 项现场逐行计数：34 个 `X.node`+ProjectCopy.refreshNode/ToolRegistry.toolsNode 两个非 .node 条目）；`:84-95`（buildLocationServiceMap：L91 `replacements.concat([[Location.node, Location.boundNode(ref)]])` 把"当前位置"本身做成可替换节点注入；L92-95 hoist 期应用 replacement 的机理注释）。
- **可迁移**：多租户/多工作区/多会话的服务隔离设计——**作用域规则写成类型配置而非运行时 if**；"replacement 必须在 hoist 期应用"是任何"依赖注入+后期替换"系统的通用洞见（晚了就切不回来）。
- **去向**：**武器库**（作用域拓扑代数；与 a1 同 skill 的第二章）。

### a3. V2 自命名空间重导出迁移术（`export * as XV2 from "./self"`，零破坏渐进换代的脚手架）
- **本质**：模块在自己的文件里把自己的全部导出再以新名字转出一次（`export * as AgentV2 from "./agent"`），旧名新名并存于同一 import 面——拆包/换代期间消费者不必一次性改 import，迁移可以逐文件推进；极致样本是全文 2 行的纯转发模块（自命名空间+schema 包 re-export，零自有逻辑）。
- **锚证**：core 内 `export * as` **166 处**、core+opencode **291 处**（grep 现场计数）；`packages/core/src/agent.ts:1`（AgentV2）/`event.ts:1`（EventV2）/`model.ts:41`（ModelV2）/`project.ts:1-2`（ProjectV2+Project **双名并存**）；`packages/core/src/session/message.ts` 全文 2 行（L1 `export * as SessionMessage from "./message"`+L2 `export * from "@opencode-ai/schema/session-message"`）。
- **可迁移**：任何大型 TS 仓的包结构调整/大版本 API 换代——**改名不改址**：地址（文件路径）稳定、名字（namespace）翻新，git 历史与 import 兼容双保。
- **去向**：**武器库**（渐进迁移三板斧之一：新名转出→双名并存→旧名下线）。

### a4. 生成后补丁 throw 防漂移（codegen 产物的三道手术+守卫）
- **本质**：代码生成器输出不合意时不 fork 生成器——生成完毕后对产物打正则补丁，且每道补丁配双保险：先用探测正则守卫（检出重复变体直接 throw），再验补丁是否真的改了文件（replace 结果与原文相等即 throw"patch did not apply"）——**生成器输出一变、补丁静默失效是最大风险，用 throw 把漂移变成显式失败**。
- **锚证**：`packages/sdk/js/script/build.ts:74-85`（L75-76 正则探重 `SessionNext\w+1` → throw"duplicate Session event variants"；L78-84 historyTypesPatched：query limit/after string→number，不变即 throw）；`:87-95`（sdk.gen.ts 同型第二道）；`:97-113`（第三道 SSE patch：L97-102 注释完整论证 @hey-api/openapi-ts 的 bug——TError 错传进 ServerSentEventsResult 第二泛型=AsyncGenerator 的 TReturn 槽；L106-113 删掉该泛型实参让 TReturn 归 void，不应用即 throw L111）；入口 `script/generate.ts:5-9`（sdk build→`dev generate > openapi.json`→format 三步管线）。
- **可迁移**：一切依赖 codegen 的仓（OpenAPI 客户端/protobuf/gRPC stub/SQL 生成）——**补丁必须带"没打上就死"的守卫**，静默漂移比不补丁更危险。
- **去向**：**skill 候选**（codegen 补丁纪律，一句话可执行："replace 后 === 原文即 throw"）。

### a5. 刻意复制防依赖环（注释钉版的"不许 import 理由"）
- **本质**：SDK 包需要 opencode 主包的一个工具函数，但 opencode 依赖 SDK——反向 import 成环；解法是**复制那 31 行并在注释里写明这是刻意为之及原因**，复制从此不是坏味道而是架构决策的书面记录。
- **锚证**：`packages/sdk/js/src/process.ts:2-3` 注释原文："Duplicated from `packages/opencode/src/util/process.ts` because the SDK cannot import `opencode` without creating a cycle (`opencode` depends on `@opencode-ai/sdk`)."（31 行 vs 源 177 行，wc 现场）。
- **可迁移**：一切分层依赖系统（sdk↔主程序/plugin↔host/公共库↔上层）——遇到"想 import 但会成环"时：小件复制+注释钉版理由，大件下沉公共层；**无注释的复制才是债，有注释的复制是文档**。
- **去向**：**武器库**（依赖方向治理条目）。

### a6. 组级 middleware 顺序语义（API 组装树上按域挂中间件）
- **本质**：HTTP 面是三层组装树——顶层 OpenCodeHttpApi 收 Root/Event/Instance/Server 四支，中间层按**域**挂 middleware：RootHttpApi（control/control-plane/global 三组，跨实例面）挂 SchemaError+Authorization 两道，InstanceHttpApi（15 个业务组）只挂 SchemaError——鉴权只在 Root 出现就是"顺序语义"：instance 面的路由天然活在已鉴权的上下文里；location 级中间件经 makeApi 参数注入（LocationMiddleware/SessionLocationMiddleware 从 server 包来），路由组内还有四档写法规范（正常 group/SSE 仍走 group/handleRaw 走声明面/raw HttpRouter 只给声明面外的兜底）。
- **锚证**：`packages/opencode/src/server/routes/instance/httpapi/api.ts:54-59`（RootHttpApi.addHttpApi×3+.middleware(SchemaErrorMiddleware)+.middleware(Authorization)）`:61-77`（InstanceHttpApi 15 组+仅 SchemaError）`:48-52`（makeApi 注入 location 双中间件）；`middleware/` 目录 9 件（authorization/compression/cors-vary/error/fence/instance-context/proxy/schema-error/workspace-routing，ls 现场）；`httpapi/AGENTS.md:3/15/17/29`（group 四档写法规范）。
- **可迁移**：任何分层 HTTP API（网关/BFF/多租户服务面）——**中间件挂的位置本身就是授权语义**，"哪层挂什么"要当架构决策写进 AGENTS.md。
- **去向**：**武器库**。

## b) 领域心智模型

### b1. 产品 fork 工程学：十周分化窗的解剖标本
- **本质**：fork 与上游差十周（031f82a 2026-05-29 → 1ec6bdc8 2026-08-07），这十周里长出：+11 个新包（client/cli/codemode/effect-sqlite-node/httpapi-codegen/protocol/schema/sdk-next/server/session-ui/tui）、+1139 个 ts/tsx 文件（2109→3248）、版本 1.15.12→1.18.15、LLM 栈反转（自研优先 ai-sdk 兜底）、schema/protocol/server 三包独立、V1/V2 双轨五处活标本（V2 重导出 166 处/v1 config 迁移层 17 文件/SDK v1+v2/迁移树双日记/auth 双通道）——**fork 不是复制，是带债加速分叉**：上游死资产原样继承（见 d1），同时新架构语言（LayerNode）十周内长到 3688 节点主体。
- **锚证**：两仓真 diff 现场：package.json 数 25→36（comm -23 恰 11 新包，effect-drizzle-sqlite/script 上游已有属误报、tui 漏报）；ts/tsx 计数 2109→3248（find 现场）；`packages/opencode/package.json:3`（1.18.15）；双轨五标本锚详见 ONBOARDING 第五节（core/src/v1/config/ 17 文件、session/sql.ts:68/:82/:119 双代表存、server/auth.ts:18/:37 双通道——本轮抽验 :18 EffectConfig/:37 Flag 回退均中）。
- **可迁移**：评估/接手任何产品 fork（openclaw/claw-code 同类）——先量分化窗（时间差/包差/文件差三指标），再查双轨标本（换代进行到哪一步），最后审继承债（上游死资产清没清）。
- **去向**：**skill 候选**（fork 解剖三步法，与 CAPABILITY-INDEX 跨仓表 fork 条目互引）。

### b2. 自研协议层的切换点判断：native 优先+ai-sdk 兜底的双后端
- **本质**：fork 把 Vercel AI SDK 从"唯一天"降为"回退后端"——stream 入口先试自研 LLMNativeRuntime，不可用自动回退 ai-sdk 适配器，两路都打日志键 `llm.runtime: native|ai-sdk` 留痕；自研 @opencode-ai/llm 包 dependencies 仅 5 项（@smithy/eventstream-codec/@smithy/util-utf8/@opencode-ai/schema/aws4fetch/effect），**零 @ai-sdk 依赖**——替换借力件的边界判断：协议层自有（六种线协议+四轴 Route），生态兼容层留兜底。
- **锚证**：`packages/opencode/src/session/llm.ts:227`（LLMNativeRuntime.stream）`:244-245`（"llm.runtime": "native"）`:260`（"native runtime unavailable; falling back to ai-sdk"）`:271-272`（ai-sdk 分支日志键）；`packages/llm/package.json` dependencies 5 项（python 读出现场，无任何 @ai-sdk/*）；上游对照：上游 ai-sdk 是唯一后端（上游 CAPABILITY 已萃取）。
- **可迁移**：任何"要不要自研替换第三方依赖"的决策——**双后端灰度期是必经形态**：新后端优先+旧的兜底+日志键区分，让迁移可观测可回退；自研面收敛在协议层（稳定正交轴），兼容面留在适配器（多变体）。
- **去向**：**武器库**（自研替换三原则：双后端/日志留痕/依赖极简）。

### b3. schema 事件内核四 API：define/inventory/latest/durable（事件溯源最小面）
- **本质**：整个事件系统只有四个导出函数——define 造品牌化事件（`evt_` 前缀+ascending 创建器）、inventory 冻结清单、latest 按 type 投影**当前版**（durable.version 高者胜）、durable 按 `type.version` 键注册**全版本史**（重复即 throw）——同一批定义两种索引：latest 给运行时总线消费，durable 给持久层重放；重复定义在两个视图各自有显式 throw。
- **锚证**：`packages/schema/src/event.ts:42-70`（define：Schema.Struct 组装+statics 挂 type/durable/data）`:9-12`（evt_ 品牌+ascending）`:72-74`（inventory=Object.freeze）`:76-92`（latest：L84-86 版本高胜、L88 `Duplicate latest event definition` throw）`:94-96`（versionedType=`${type}.${version}`）`:98-108`（durable：L103 `Duplicate durable event definition` throw）；聚合面 `event-manifest.ts` import 28 个域事件源（30 import 行-Event-Durable，现场计数）。
- **可迁移**：任何事件驱动系统（agent 事件总线/领域事件/CDC）——**"当前视图+全版本史"双索引是事件溯源的最小完整 API**，四个函数撑起 29 域事件契约。
- **去向**：**武器库**（事件内核设计卡）。

### b4. SDK 双代冻结与再生成（v1/v2 并存+13.6k 行生成物的治理）
- **本质**：SDK 包 v1 面与 v2/ 目录并存换代；v2 的 types.gen.ts **13622 行全仓最大单文件**（wc 现场）是 V2 全部 API schema 的生成投影——治理术=生成管线脚本化（generate.ts 三步）+生成物进 git+三道补丁守卫（a4）+v2/client.ts 只在 v1 基础上加 x-opencode-workspace 头与 /api/ 双 query 键（增量薄层而非重写）；另有 sdk-next 包作下一代试验田。
- **锚证**：`packages/sdk/js/src/v2/gen/types.gen.ts`（13622 行 wc 现场）；`script/generate.ts:5-9`（三步管线）；`packages/sdk/js/script/build.ts` 全文（生成+补丁+tsc 冒烟 L118）；v2/client.ts 差异面（ONBOARDING 第五节第 3 条，本轮抽验 types.gen 行数命中）。
- **可迁移**：SDK/API 客户端仓的代际管理——**生成物可再生的判据是"一条命令能重建"**（generate.ts），冻结的是补丁与薄层（手写部分），双代并存期新功能只进新代。
- **去向**：**纯认知**（+a4 补丁纪律配对使用）。

## c) 工具配方

### c1. fork 增量审计法（comm manifest 对比+窄口径多测+真 diff 计数）
- **完整配方**：①`find packages -name package.json | sort` 两仓各出清单→`comm -23 fork upstream` 得 fork-only 新包（本轮=11 个）；②`find -name "*.ts" -o -name "*.tsx"` 两仓计数差=文件增量（本轮 +1139）；③**窄口径多测**：同一"包数"至少测三个口径（全部 package.json=36/workspace 真包/fork-only=11），互相印证防清单误报——本轮就抓出 ONBOARDING 12 新包清单的两处错（effect-drizzle-sqlite/script 上游已有）一处漏（tui）；④文件名级检索防漏：新包名逐个 `ls -d 上仓/packages/<name>` 验证"上游真没有"。
- **锚证**：本轮实操全记录：/tmp/fk_pkgs.txt 36 行 vs /tmp/up_pkgs.txt 25 行、comm -12=25（上游全被包含）、comm -23=11 新包；上游现场 `ls packages/effect-drizzle-sqlite packages/script` 存在而 `packages/tui` 不存在（三验齐）。
- **可迁移**：任何 fork/镜像仓的增量盘点（openclaw/DeepSeek 生态仓群），也适用于"我方分支比上游多了什么"的例行审计。
- **去向**：**skill 候选**（fork-audit 配方，b1 三步法的工具化）。

### c2. 上游 bug 本地补丁识别法（TODO 钉版模式：机理+上游路径+行号）
- **完整配方**：fork 里"上游 bug 的本地修复"有三件套特征——①注释先讲**机理**（为什么是 bug、影响面是什么）；②再写 **TODO: upstream a fix**+上游仓的精确文件与行号；③本地修复体量最小化（一个 middleware/一个 patch 函数）。识别法=grep "TODO: upstream\|upstream a fix" 直接定位全部此类债；这类补丁是 fork→上游回馈的候选清单，也是升级上游版本时的必查回归点。
- **锚证**：`packages/opencode/src/server/routes/instance/httpapi/middleware/cors-vary.ts:4-12`（L4-9 机理：effect-smol 的 HttpMiddleware.cors 把 allowOrigin() 和 allowHeaders() spread 进同一 record，两者都设 `vary` 键后者覆盖前者，丢 `Vary: Origin`→**共享缓存把 A origin 的 preflight 给 B origin 用**；L11-12 `TODO: upstream a fix that merges Vary values in headersFromRequestOptions (packages/effect/src/unstable/http/HttpMiddleware.ts ~line 332)`）`:13-27`（本地修复：动态 origin 时补/追加 Vary: Origin，幂等防重）`:28`（{global: true}）；第二枚同型：`packages/sdk/js/script/build.ts:97-102`（@hey-api/openapi-ts SseFn 泛型错槽 bug 的机理注释）。
- **可迁移**：一切依赖上游框架的仓（effect/@hey-api 这类）——上游 bug 本地补丁要**留回馈线索**；读 fork 代码时先扫这类 TODO，它们是"此处上游有坑"的地雷图。
- **去向**：**武器库**（+9/10 候选，见 SKILL-CANDIDATES）。

### c3. 身份锚点群审计（fork 身份完整性的五点检查单）
- **完整配方**：判定一个 fork"身份换干净没有"查五处锚点——①安装入口（brew tap 行）；②二进制下载源（install 脚本 releases URL）；③包管理生态（AUR/npm registry 名）；④文档域名（usage 示例与 docs 链接）；⑤CI 凭据（APP_ID/SECRET 指向哪个 GitHub App）。五锚不同家=身份分裂，用户可能装到上游版或下载失败。
- **锚证**：本仓五点现场——①`README.md:56`（`brew install anomalyco/tap/opencode` 已换家）/`:57`（`brew install opencode` 官方 formula=**上游的**，同页并存）；②`install:184-201`（下载源全指 github.com/anomalyco/opencode/releases：L184 latest、L185 API tag 查询、L194 指定版、L198 tag 探测）；③`README.md:59`（`paru -S opencode-bin` AUR=上游生态包）；④`install:23-24`（usage 示例仍 `curl ... https://opencode.ai/install`）`:458`（尾部文档链接 opencode.ai）——**文案域与二进制源不同家**（3 处 opencode.ai 残留，grep 现场计数）；⑤`.github/workflows/beta.yml`（OPENCODE_APP_ID/SECRET fork 自有）。
- **可迁移**：接手/审计任何产品 fork 的第一课——身份锚点群先于代码审计（装错了仓一切白搭）；也适用于自己 fork 别人项目时 的 rebrand checklist。
- **去向**：**武器库**（fork rebrand 检查单）。

## d) 方法论

### d1. 死资产继承链追踪（上游→fork 跨仓血缘：fork 不清债，债就渡海）
- **本质**：fork 时上游的死资产（零引用提示词/孤儿工具描述/硬编码个人路径）会原样搬进 fork 并继续潜伏——判定要用三重证据（零消费 grep+权限名残留+路径化石），且**要跨仓对账血缘**：同一死资产在上游 CAPABILITY 已立案（上游 e1），fork 里逐枚验证是否仍在、是否扩散——fork 的死资产清单=上游清单的子集复核+fork 新增扫描。
- **锚证**（本仓四枚全为中，现场重验）：`packages/opencode/src/session/prompt/` 14 个 txt（ls）；①copilot-gpt-5.txt 全 src grep **0 命中**；②plan-reminder-anthropic.txt:10 硬编码 `/Users/aidencline/.claude/plans/happy-waddling-feigenbaum.md`（sed -n '10p' 现场）——**上游作者的个人路径渡了十周海还在**；③plan-enter.txt 零消费但 `plan_enter` 权限名三处残留：`agent/agent.ts:127`（deny）`:149`（allow）/`cli/cmd/run.ts:439`（permission: "plan_enter"）——文件死了权限名没死；④对照活资产：新提示词 build-switch/meta/trinity 都有真实消费者（上游仓已证，fork 同型）。
- **可迁移**：fork 接手第一周就该跑的死资产清点（上游死名单+全仓零消费扫描+`/Users/\|/home/` 路径化石 grep 三合一）。
- **去向**：**武器库**（上游 d2 死资产三重判定法的跨仓扩展版）。

### d2. 设计清单驱动重写（单体重构的"勾选框护栏"）
- **本质**：重写 V1 单体（SessionPrompt）时，把设计决策写成文件头部的**带勾选框清单**——`[x]` 已实现项与 `[ ]` 待办项并列，并用一句话立宪章："保持编排角色、与更小的协作者协作，而不是重建 legacy 单巨石"——重写进程可审计、防走回头路（巨石复发），且 parity 基准显式指向 specs 文档（V1 行为的权威快照在 specs/v2/session.md，现场 ls 确认存在）。
- **锚证**：`packages/core/src/session/runner/llm.ts:43-60+`（注释原文 "Keep this as orchestration over smaller collaborators rather than rebuilding the legacy `SessionPrompt` monolith. Implement the unchecked items in small reviewed slices:"；清单样本：`[x]` Coordinate one local active drain per Session / `[ ]` Replace local ownership with durable multi-node ownership when clustered / `[ ]` Bound provider retries and repeated identical tool calls）；`:58`（"Track V1 runtime-context parity canonically in `specs/v2/session.md`"）。
- **可迁移**：任何单体重构/模块重写工程——**设计清单进文件头而非 wiki**（跟代码走、review 时可见、"small reviewed slices"本身是切片纪律）；与上游 processor.ts 的 DOOM_LOOP_THRESHOLD=3（fork 内 `processor.ts:29` 现场核）构成 V2 重构的防呆配套。
- **去向**：**武器库**（重构护栏模式，harness-engineering"完成判定外部化"的代码内变体）。

### d3. 迁移树可重写设计（三路线分诊+旧日记一次性播种）
- **本质**：数据库迁移引擎对任意历史库状态可安全接管——apply 三分诊：有 session 表（老安装）→applyOnly 增量；非空无 session 表→die（拒接不明库）；空库→schema.gen 全量基线+把全部迁移标记已应用；关键在 applyOnly 里**旧 Drizzle SQL 日记一次性播种进新 TS 日记表**（INSERT OR IGNORE 从 __drizzle_migrations 搬运），此后 TS 迁移不会重放旧 SQL——换迁移框架/换日记格式不断档；迁移全程 Semaphore(1) 单飞。
- **锚证**：`packages/core/src/database/migration.ts:18-41`（apply 三路线：L24 session→applyOnly/L25 die/L26-38 空库基线+全量播种）`:51-67`（L52-53 注释原文 "Existing installs used Drizzle's migration journal. Seed the new journal once so TypeScript migrations don't replay old SQL"；L54-66 __drizzle_migrations 探测+播种）`:11`（Semaphore.makeUnsafe(1)）；`migration/` 目录 **38 个**（ls 现场）+migration.gen.ts 动态 import 全量。
- **可迁移**：任何要"换迁移工具/换日记格式"的存量系统（drizzle→prisma/flyway→自研等）——**新日记播种旧日记一次**是零停机切换的标准姿势。
- **去向**：**武器库**（迁移框架切换配方）。

### d4. beta.ts 自举管线：产品用自己的 agent 修自己的冲突
- **本质**：beta 分支自动合流器=拉取带 beta 标签的 PR 逐个 merge，冲突时不找人——构造结构化 prompt 调 `opencode run -m opencode/gpt-5.3-codex` 让 opencode 自己解冲突（prompt 含冲突文件清单/与已合并 PR 保持一致/bun.lock 不许手并删了重装/typecheck 失败可继续修/非冲突改动最小化五条纪律），typecheck 失败也交给 opencode 修，解不了的在 PR 上留 ⚠️ Blocking Beta Release 评论，最终 force push；CI 每小时跑（beta.yml cron `0 * * * *`）。
- **锚证**：`script/beta.ts:6`（const model = "opencode/gpt-5.3-codex"）`:22-26`（commentOnPR 文案）`:145-171`（冲突解 prompt 五条纪律+L171 `opencode run -m ${model}`）`:209`（typecheck 修复第二处 opencode run）`:134`（bun.lock rm+重装）；`.github/workflows/beta.yml`（schedule cron 每小时+Setup Git Committer+Install OpenCode 步骤=CI 装自己给自己用）；360 行（wc 现场）。
- **可迁移**：agent 产品的 dogfooding 终极形态——**把自家 agent 嵌进自家交付管线**（合流/修 CI/解冲突）；prompt 工程五条纪律（范围/优先级/特例/验证/最小改动）可直接抄给任何"LLM 修构建"场景。
- **去向**：**skill 候选**（agent 自举管线模式，openclaw 同类自举互引）。

## e) 反模式坑

### e1. scanner @opencode-ai/* 全盲的极端实证（相对 import 通、包名 import 零）
- **本质**：understand scanner 对 TS workspace 的**包名 import（@opencode-ai/*）完全失明**而相对 import（./xxx）正常——本仓极端值：importMap 1286 文件中 691 个非空、共 3093 条边目，**@opencode-ai 条目=0**（python 遍历现场）；上游同盲（1119 文件 579 非空、ai 条目=0）——两仓对照证明这是 scanner 的系统性盲区不是本仓特例；图谱全部跨包 imports 边只能靠 worker 源码重扫补齐。
- **锚证**：fork `.understand-anything/intermediate/scan-result.json`（python 现场遍历：1286/691/3093/0）；upstream 同文件（1119/579/0）；消费侧印证：仅 opencode+core 两包源码 773 条 @opencode-ai import 语句（ONBOARDING grep 计数）全在 scanner 视野外。
- **可迁移**：understand 流水线 TS monorepo 仓的预期管理——**scanner importMap 非空≠跨包边存在**，审计口径要单列"包名 import 解析数"；上游仓 CAPABILITY c1（exports 键形态先于路径解析）是同族补偿配方。
- **去向**：**skill 候选**（TS 仓 scanner 盲区条款升级：包名 import 零解析两仓实证）。

### e2. 口径漂移八处（本轮现场重数修正 ONBOARDING 三处）
- **本质**：同一数字在任务书/ONBOARDING/图谱摘要/现场四层各说各话——本轮逐个现场重数的完整账：①新包 **11**（comm 现场：client/cli/codemode/effect-sqlite-node/httpapi-codegen/protocol/schema/sdk-next/server/session-ui/tui）vs ONBOARDING 12（误列 effect-drizzle-sqlite/script——上游已有；漏 tui）；②ts/tsx 差 **+1139**（3248-2109，任务口径现场验真）；③schema 域词汇表 index.ts `from "./` **28 行**（26 具名域+prompt/schema 基建）vs event-manifest 28 域事件源（30 import-2）vs ONBOARDING"27 域/29 域"两说并存；④httpapi groups/ **21 文件**（ls|wc 现场）vs ONBOARDING"17 路由组"vs 任务"18 组"三口径；⑤cache_control：**43-99 区间恰 6 处** `Schema.optional`（ONBOARDING 六处 ✓）vs 全文件 grep 16 行（8 定义位+L234 注释+7 消费位）——L234 注释另含"Anthropic 至多 4 断点/请求"上限语义；⑥ONBOARDING"importMap 全空"不实：691/1286 非空，真盲区是 @opencode-ai=0（e1）；⑦acp 12 文件（现场 ✓）；⑧"location-services 37"实为 36（上游 ONBOARDING 已勘误、本轮逐行再证 36 项）。
- **锚证**：各条命令与输出见本轮核锚记录；上游仓 d3"口径现场计数纪律"（同源已萃取）在本仓的八条新实例。
- **可迁移**：读任何 fork 仓/接手别人盘点产物时——**每个数字至少换一种口径重测一次**，两种口径打架处往往藏着真发现（tui 新包就是这样抓出来的）。
- **去向**：**纯认知**（CAPABILITY-INDEX"计数口径差家族"第 4 仓证，频次升格素材）。

### e3. #db 死 imports 配置（映射目标不存在的搬运遗留）
- **本质**：package.json 的 imports 通道 `#db` 声明映射到 src/storage/db.bun.ts 与 db.node.ts，但 storage/ 目录实际只有 schema.ts 和 storage.ts——**两个映射目标都不存在**，且 `from "#db"` 全 src 零消费；对照同机制的 #sqlite/#pty/#fff 三通道是活的（core 包，bun/node/default 三态映射齐全）——#db 是从上游搬包时清单改了、文件没跟上的遗留（上游 #db 是活的，fork 拆包后死）。
- **锚证**：`packages/opencode/package.json` imports 字段（python 读出现场）；`ls packages/opencode/src/storage/`（仅 schema.ts/storage.ts）；`grep -rn '"#db"' packages/opencode/src` 0 命中；活对照 `packages/core/package.json` imports（#sqlite/#pty/#fff 三通道，python 现场）。
- **可迁移**：imports/exports/alias 类配置的审计法——**每条映射验目标存在+验消费非零**两关（与 repo-docs 兜底轮"产物判据非空"同族：存在性断言必须内容校验）。
- **去向**：**纯认知**（上游 b3 双后端条件导入的反面标本：机制同型、生死两态）。

### e4. specs 双树分裂+源与渲染产物分家（同一仓两处 specs，读者先找对树）
- **本质**：根 specs/（14 文件：V2 领域+storage+tui-package）与 packages/opencode/specs/（17 文件：effect 架构 12 md+openapi/tui+v2/）两棵树并存、内容不重叠——找一份设计文档必须先知道它长在哪棵树；且存在跨树配对：packages/opencode/specs/v2/api.ts（.ts 源）对应根 specs/v2/api.html（渲染产物）——**源与产物分家两棵树**；另 specs 引用有活有死：runner/llm.ts:58 引 specs/v2/session.md 是活的（现场存在），读 specs 前先验引用目标。
- **锚证**：`find specs packages/opencode/specs -type f`（31 文件全清单现场）；跨树配对 `packages/opencode/specs/v2/api.ts` vs `specs/v2/api.html`；活引用 `packages/core/src/session/runner/llm.ts:58`→`specs/v2/session.md`（ls 确认存在）。
- **可迁移**：多目录同名资产（specs/docs/design）的导航纪律——**引用先验树**；本轮核锚实操还踩了一枚新坑：`ls A B | head` 多目录连续输出+截断会把 B 的清单误读成 A 的延续（差点误判 session.md 缺失）——**多目录盘点要么 find 一把梭要么逐目录单 ls**。
- **去向**：**纯认知**（+工具截断假缺失坑，上游 e5 specs 陈旧引用族的 fork 变体）。

### e5. fork 身份混用（二进制源已换家、文案域名还是上游的）
- **本质**：install 脚本的下载源全部指向 anomalyco/opencode releases（L184-201 四处），但脚本自己的 usage 示例（L23-24）与尾部文档链接（L458）仍是上游域名 opencode.ai——**装的是 fork、文档说的是上游站**；README 同页并存自家 tap（anomalyco/tap）与上游官方 formula/AUR 包（opencode-bin）三个安装入口，用户按 README 第二行装就会装到上游版。
- **锚证**：`install:184/:185/:194/:198/:201`（anomalyco releases 五锚）vs `:23/:24/:458`（opencode.ai 三处，grep -c=3 现场）；`README.md:56/57/59`（tap/官方 formula/AUR 三入口并存）。
- **可迁移**：fork rebrand 的收尾检查——文案域、示例命令、docs 链接要与二进制源同家；c3 身份锚点群审计的实例教训（五锚中②已换④没换=半吊子 rebrand）。
- **去向**：**纯认知**（c3 的反面案例集）。

---

## 去向汇总

| 去向 | 条目 |
|---|---|
| skill 候选 | a1（type-level DAG）、a4（codegen 补丁纪律）、b1（fork 解剖三步法）、c1（fork 增量审计）、c2（上游 bug 本地补丁）、d4（agent 自举管线）、e1（TS scanner 包名盲区） |
| 武器库 | a2、a3、a5、a6、b2、b3、c3、d1、d2、d3 |
| 纯认知 | b4、e2、e3、e4、e5 |

> 终版 **22 条**（a6/b4/c3/d4/e5 五类齐全）。上游同源 22 条见 讲透Understand队列/opencode/CAPABILITY.md，两卡合计覆盖 fork 全谱；上游已萃取模式在本仓的复现不再单列（doom-loop 阈值 processor.ts:29、Effect Service 等 101 处等均已现场抽验命中，血缘成立）。
