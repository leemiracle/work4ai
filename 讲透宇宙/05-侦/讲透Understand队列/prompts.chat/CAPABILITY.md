# prompts.chat 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令 2026-11-19）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（**2176n/5025e/16 层@ba34d090**）+ ONBOARDING 45 锚 + explain 12 篇 879 锚。
> 本卡所有行号锚于 2026-11-21 用 cat -n / grep -n / sed -n 现场重验（工作树=HEAD 干净，commit ba34d090）；计数数字（7/3、33/32/29、2960/2925、75、17/11）全部本会话现场重跑。
> 仓库源码根：`/usr-data/data2/repos/agent-repos/prompt/prompts.chat/`（下文相对路径皆以此为根）。

## a) 工程模式

### a1. 插件三层可选依赖（双 Map 注册表+env 门控懒注册+webpackIgnore 动态加载）
- **本质**：可选重依赖的三层防御——①模块级单例 `registry = { auth: new Map(), storage: new Map() }` 做类型分域注册表；②存储侧按 `ENABLED_STORAGE` env 只 import 被选中的那一个后端模块（默认 url，s3/do-spaces 分支动态 import）；③最内层 `import(/* webpackIgnore: true */ "@aws-sdk/client-s3")` 把 AWS SDK 同时变成运行时可选与打包排除件——注册不等于加载，加载不等于进 bundle。
- **锚证**：`src/lib/plugins/registry.ts:4-7`（双 Map）；`src/lib/plugins/auth/index.ts:11-19`（7 插件静态注册）；`src/lib/plugins/storage/index.ts:4-31`（env 门控三分支：url :8 / s3 :13-19 / do-spaces :22-29，未命中 :31 警告）；`src/lib/plugins/storage/s3.ts:22-23` 与 `do-spaces.ts:24-25`（webpackIgnore+catch 提示安装命令）；`src/lib/plugins/index.ts:12-21`（`initialized` 标志幂等）。
- **可迁移**：任何"多后端可选基础设施"场景（存储/认证/支付/邮件）——把"是否注册、是否加载、是否打包"拆成三层独立决策，serverless 冷启动与 bundle 体积同时受益；对照 AutoGPT a3 SDKAwareHandlersDict（dict 子类惰性 import），本仓是 TS/Next 生态的同位解。
- **去向**：**skill 候选**（可选依赖三层化配方）。

### a2. 时间量化缓存键（分钟下取整+查询对象 JSON.stringify）
- **本质**：带时间过滤的列表查询要进缓存，时间每秒都变会让缓存全 miss——解法是 `trendingCutoff` 把当前时间**向下取整到分钟**（`Math.floor(now / 60_000) * 60_000`），让"最近 N 天 trending"这类查询共享"每分钟一个缓存条目"；参数化缓存则把 where/orderBy/perPage 整个查询对象 `JSON.stringify` 成稳定键。
- **锚证**：`src/lib/trending.ts:17-23`（trendingCutoff+注释钉版意图"one cache entry per minute instead of one per request"）、`:25-27`（trendingWhere）；`src/app/prompts/(list)/page.tsx:78`（`const cacheKey = JSON.stringify({ where, orderBy, perPage })`）、`:157`（`["prompts", cacheKey]` 键数组+tags）；同页四个 `unstable_cache` 工厂 :25/:42/:60/:80；flow 路由同型 `src/app/api/prompts/[id]/flow/route.ts:33`。
- **可迁移**：一切"时间窗过滤+服务端缓存"组合（trending/排行榜/最近活跃列表）——把时间粒度量化成缓存粒度是通用解；JSON.stringify 查询键适用于任何 memoize/`cache()`/React `useMemo` 依赖数组场景。
- **去向**：**武器库**（Next.js 缓存设计首则）。

### a3. 手写 CSV 解析/序列化对（引号状态机+首尾空白触发引号）
- **本质**：导入侧是逐字符状态机——`inQuotes` 标志处理多行单元格，`""` 双引号转义（吃掉一个 i），`\r\n` 归一（吃掉 `\r`），空行跳过；导出侧双层检测——内容正则 `/[,"\n\r]/` **之外**还检查 `field !== field.trim()`，首尾有空白也强制加引号（裸写会被解析器吞掉）。
- **锚证**：导入 `src/app/api/admin/import-prompts/route.ts:24-90`（parseCSV 状态机：进引号 :36-37、转义 :38-45、逗号分界 :46-48、行界 :49-69、尾行兜底 :76-87）；导出 `src/app/prompts.csv/route.ts:5-16`（escapeCSVField：needsQuoting :8、`replace(/"/g, '""')` :11）。
- **可迁移**：一切"CSV 是唯一交换格式"的运营管线（无 papaparse 依赖约束下）；首尾空白触发引号是常被漏的边角——两端必须对称实现否则往返丢信息。
- **去向**：**武器库**（CSV 边角清单）。

### a4. LLM 幻觉清洗管线（编译期白名单+括号计数剪枝）
- **本质**：对 LLM 生成的代码不重试、不重新提示，而是**用编译期已知的事实做确定性后处理**——①围栏剥离；②从 TYPE_DEFINITIONS（IDE 注入的真实类型源码）用类体正则抠出各 builder 的合法方法名集合；③逐行匹配 `^\s*\.(\w+)\s*\(`，不在白名单的方法调用用一个计数器同时数三种括号开闭，数到配平即整段跳过——"模型不可信"被转化为结构化剪枝。
- **锚证**：`src/app/api/prompt-builder/generate-example/route.ts`——extractValidMethods :19-45（五条类体正则如 :24）、detectBuilderType :48-55（`code.includes("video()")` 探针）、removeInvalidMethods :58-102（方法匹配 :69、括号计数 :81-87、配平即断 :89、跳段 :92-93）、validateAndCleanCode :105-118（白名单补 `build` :115）、围栏剥离 :238-243。
- **可迁移**：一切 LLM 生成结构化输出的场景（agent 工具调用参数、SQL 生成、代码补全落库）——先问"我有什么编译期/运行期已知的合法面"，把幻觉约束成白名单差集；配平计数剪枝对"删掉一段配平代码"普适。
- **去向**：**skill 候选**（LLM 输出确定性清洗，与 hermes 的 HallucinatedCardsError 拒绝式互为正反两面——这里剪掉而非拒绝）。

### a5. SSRF 白名单断言（协议+主机集合双检）
- **本质**：外部服务（fal 队列）返回的 status/response URL 不可信——任何 fetch 前先 `new URL` 解析，协议必须 https 且 hostname 必须在两个主机的 Set 里，否则抛错；不靠黑名单、不做后缀匹配。
- **锚证**：`src/lib/plugins/media-generators/fal.ts:27-28`（`ALLOWED_FAL_HOSTS = new Set(["queue.fal.run", "fal.run"])`）、`:38-48`（assertFalOrigin：URL 解析 try/catch :39-44、双条件拒绝 :45-47）。
- **可迁移**：一切"消费第三方回调 URL"的集成（支付回跳/OAuth callback/webhook 目标）——白名单是最小完备防线；注意这是唯一消费面，与其配套的 MCP 入口限流见 b1。
- **去向**：**武器库**（SSRF 防线最小配方）。

### a6. provider 进度模型分界（空串=模式信号+token 携带双 URL）
- **本质**：同一 `MediaGeneratorPlugin` 接口下让轮询型与推送型 provider 共存——`getWebSocketUrl` 返回**空串**即声明"本 provider 走轮询"，`socketAccessToken` 字段被挪用为数据通道（打包 `statusUrl|responseUrl` 双 URL），`checkStatus` 只在轮询型上被调用；接口不分裂，能力差异藏在返回值语义里。
- **锚证**：`src/lib/plugins/media-generators/fal.ts:286-289`（`getWebSocketUrl: () => ""` 注释明示 polling mode）、`:280-283`（socketAccessToken 打包双 URL）、`:293-299`（checkStatus 按 `|` 拆解）；对照 `wiro.ts:220-224`（返回 `wss://socket.wiro.ai/v1` 真 WebSocket+webSocketHandler）。
- **可迁移**：一切"异步任务进度查询"的 provider 抽象（转码/训练任务/CI 状态）——比定义两套接口或加 isPolling 布尔更轻；代价是 token 字段语义超载，读代码时接口注释是唯一线索。
- **去向**：**武器库**（异构 provider 同接口共存配方）。

## b) 领域心智模型

### b1. 提示词平台组成学（数据重力×运行时分发×MCP 分发三位一体）
- **本质**：一个提示词库长成平台靠三条分发轴——①**数据重力**：PROMPTS.md/csv 双形态数据集+Prisma 33 model 治理（版本/连接/团队）；②**运行时分发**：run 按钮把提示词一键送进 33 个目标平台（含 vscode://、cursor://、windsurf:// deep link，媒体平台带 subOptions 模型子菜单）；③**MCP 分发**：无状态 JSON-RPC 服务把 prompts/skills/bots/teams 四组工具暴露给 9 个 agent 客户端——内容、工具、协议三层各自成生态。
- **锚证**：运行时分发 `src/lib/run-platforms.ts`——五组数组 imagePlatforms :14（1）/videoPlatforms :30（1）/codePlatforms :46（12）/chatPlatforms :70（17）/agentPlatforms :101（2），共 33 条目 32 唯一 id（goose 双现 :52/:77，本会话 python 正则计数）；deep link :48-51；MCP 注册 `src/lib/mcp/server.ts:44-49`（四组工具+资源，:51 明示 stateless 不发 listChanged）；客户端矩阵 `src/lib/mcp/client-config.ts:1-10`（九客户端联合类型）；入口防线 `src/lib/mcp/http.ts:11`（MAX_BODY_BYTES=1MB）、`:23-42`（流式读体超限 cancel）、`:49-60`（批量 body 过滤 tools/call 预检）。
- **可迁移**：设计任何"内容平台 SDK 化"的路线图——三轴各需要不同工程（数据治理/URL 构造器矩阵/协议服务器），缺一轴就只是清单不是平台。
- **去向**：**纯认知**（平台化组成学）。

### b2. 版本治理三线（CR 工作流+快照回放+列表 LCS diff）
- **本质**：协作编辑分三层各司其职——变更走 change request 工作流（提案-审批-落地）；版本对比走快照回放（snapshot-version-history）；**列表型字段**（平台/标签/技能/routine）的 diff 专用 `diffItemLists`：按键匹配做标准 LCS 动态规划，保证两边共存的条目**绝不显示为"删除又新增"**，只报 changed/added/removed——diff 的 churn 噪声被算法语义消灭。
- **锚证**：`prisma/schema.prisma:191`（model ChangeRequest；:37/:124/:546 三处关系反指）；`src/lib/list-diff.ts:22`（diffItemLists）、`:25-30`（LCS dp 表）、`:36-43`（相等键→unchanged/changed 分派，:40 text+detail 双比对）。
- **可迁移**：任何审批流+版本对比系统（配置变更/wiki 协作/技能库治理）——"按身份键 LCS"是列表 diff 的正确默认，乱序/重排场景尤甚。
- **去向**：**武器库**（LCS 列表 diff 配方）。

### b3. 数据集双形态漂移（md 折叠块 vs csv 五列，35 条差）
- **本质**：同一数据集两种物理形态并行维护且**无生成器互链**——PROMPTS.md 2960 个 `<details>` 折叠块 vs prompts.csv 2925 条记录（prompt 列内嵌换行，物理行 200,647），差 35 条无任何机制解释；引用总数必须注明口径与形态。
- **锚证**：`grep -c "<details>" PROMPTS.md` → 2960；python csv.DictReader（先 `csv.field_size_limit(sys.maxsize)`）→ 2925（本会话双计数重跑）；csv 五列头 `prompts.csv:1`（act,prompt,for_devs,type,contributor）。
- **可迁移**：读任何"README 即数据库"的明星仓——双形态是历史演化痕迹（Awesome ChatGPT Prompts 前身），不是设计；做迁移/清洗前先定哪个形态是 canonical。
- **去向**：**纯认知**（+c1 配套）。

### b4. 扩展生态四形态（Claude 插件/SDK/ink CLI/Raycast+MCP 九客户端）
- **本质**：平台能力向客户端溢出走四条不同形态——**Claude Code 插件**（plugin.json 声明 commands+agents+skills+mcpServers 四资产，agent 里直接搜/存平台提示词）；**SDK 包**（PromptBuilder 链式 DSL，tsup 独立产物，React 18 代际刻意不随主站）；**ink CLI**（终端 React TUI 双命令名）；**Raycast 扩展**（5 命令+LocalStorage 全量缓存离线搜索）——同一 API 面四种包装，各形态面向不同入口习惯。
- **锚证**：`plugins/claude/prompts.chat/.claude-plugin/plugin.json`（commands/agents/skills/mcpServers 四字段全量，本会话 cat 全文）；SDK `packages/prompts.chat/package.json:3`（0.1.1）；Raycast `packages/raycast-extension/package.json:18-45`（search/browse/random/download/browse-categories）。
- **可迁移**：平台型产品的分发矩阵设计——四形态开发成本递减但覆盖人群互补；Claude 插件形态尤值得抄（把平台变成 coding agent 的技能源）。
- **去向**：**纯认知**（+e5 caret 陷阱是该形态的维护代价）。

### b5. 商业化走插件面（赞助位=插件+声明式定位）
- **本质**：广告/赞助位不用 ad-hoc 代码而走同一插件注册表——5 个赞助方各是一个 WidgetPlugin，按 placement 注入 prompts/bots/teams 三个列表面，定位模式声明式二选一："once"（指定位置出现一次）/"repeat"（每 N 项插入+maxCount 上限）；商业注入点与功能插件同构，可被同一套注册/过滤机制治理。
- **锚证**：`src/lib/plugins/widgets/index.ts:18-24`（coderabbit/book/textream/commandcode/spacefast 五插件数组）；`src/lib/plugins/widgets/types.ts:38-41`（WidgetPositionMode="once"|"repeat"）、`:48-51`（repeatEvery/maxCount 语义注释）。
- **可迁移**：任何内容平台接商业位——"赞助也是插件"让广告逻辑无法绕过插件层的过滤/审计；repeat+maxCount 是信息流插入的最小完备参数。
- **去向**：**纯认知**。

## c) 工具配方

### c1. 巨型字段 CSV 解析（field_size_limit+wc -l 假计数修正）
- **本质**：python 标准库 csv 读含巨型单元格的 CSV 有两道坎——①`csv.field_size_limit` 默认 131,072 字符，超限直接报错，须先 `csv.field_size_limit(sys.maxsize)`；②`wc -l` 数的是物理行（prompt 列内嵌换行），得不出记录数——正确姿势是 DictReader 数行数+Counter 数列分布。
- **锚证**（本仓实测命令与结果，2026-11-21）：`python3 -c "import csv,sys; csv.field_size_limit(sys.maxsize); print(len(list(csv.DictReader(open('prompts.csv')))))"` → **2925**；type 列分布 TEXT 2,526 / STRUCTURED 378 / IMAGE 21（合计 2,925）；物理行 `wc -l prompts.csv` → 200,647。
- **可迁移**：一切"数据集文件用 CSV 长文本列"的场合（LLM 训练数据/语料库）；先 field_size_limit 再解析是第一条件，物理行数永远不是记录数。
- **去向**：**武器库**（csv 巨字段三件套：limit/DictReader/物理行警告）。

### c2. 对象字面量计数口径（inline grep vs 解析器，29/33/32 三数并存）
- **本质**：数源码里的对象字面量，`grep -c '{ id: "'` 这种 inline 模式只命中单行写法——多行对象（`{` 换行后 `id:` 独占一行）全部漏掉；本仓 run-platforms.ts 的 inline grep 得 29、结构化正则 `\{\s*id:\s*"..."` 得 33、去重后 32（goose 双现于 code/chat 两组）——**三个数都对，模式是分母**；要真计数须用容忍多行的正则或 AST。
- **锚证**（本会话三法并跑）：`grep -c '{ id: "' src/lib/run-platforms.ts` → 29；python `re.findall(r'\{\s*id:\s*"([^"]+)"')` → 33 条目；set 去重 → 32 唯一 id；多行漏网四例 `run-platforms.ts:15-16`（mitte-image）、`:31-32`（mitte-video）、`:53-54`（github-copilot）、grok（多行同型）。
- **可迁移**：一切"数配置对象/数枚举/数路由"的读仓动作——prettier 格式化过的仓多行对象极常见；本条是组级索引"计数口径差家族"（3 仓升格）的 TS 对象字面量新形态。
- **去向**：**skill 候选**（并入数字口径现场计数审计法的 TS 条目）。

### c3. lockfile 版本考古（^0.0.7 caret 陷阱实证链）
- **本质**：判断"本地包还是 registry 包"不看目录只看三件——根 package.json 依赖声明、子包 version、**package-lock 里实际 resolved 的 tarball URL**；semver 语义 `^0.0.7` 只允许 >=0.0.7 <0.0.8（0.0.x 的 caret 只锁 patch），永远够不到 0.1.1。
- **锚证**（本会话三源对跑）：根 `package.json:80` `"prompts.chat": "^0.0.7"`；本地 `packages/prompts.chat/package.json:3` `"version": "0.1.1"`；`package-lock.json` packages 键 `node_modules/prompts.chat` → version 0.0.7 + resolved `https://registry.npmjs.org/prompts.chat/-/prompts.chat-0.0.7.tgz`；根 package.json 无 `workspaces` 字段（grep 0 命中）——并排开发但从未链接。
- **可迁移**：读任何"仓里有 packages/ 目录"的 monorepo 第一步——三源对账立判链接形态；发 SDK 的仓必检 caret 语义（0.0.x 时代发 0.1.0 等于强制所有消费者手动 bump）。
- **去向**：**武器库**（+e5 是本条的反面故事）。

### c4. 远程自举 seed（自家 API full_content 回灌）
- **本质**：新部署的冷启动数据从**自己的线上公开 API** 拉——`prompts.json?full_content=true` 一次取全量回灌数据库，seed 脚本与业务 API 互为鸡生蛋的解法是"部署第二实例时第一实例已在服务"。
- **锚证**：`prisma/seed.ts:8`（`const PROMPTS_JSON_URL = "https://prompts.chat/prompts.json?full_content=true"`）、`:74`（`await fetch(PROMPTS_JSON_URL)`）、`:106`（fetchPrompts 消费点）。
- **可迁移**：SaaS 自托管场景的标准 seed 形态（SELF-HOSTING.md 配套）——比 SQL dump 轻比硬编码数据全；前提是公开 API 与数据模型代际兼容。
- **去向**：**武器库**（自托管冷启动配方）。

## d) 方法论

### d1. 文档口径分级审计（宪法>学习快照>衍生文档三级可信度+对账链）
- **本质**：同一个"支持多少语言/多少路由"的问题，仓里三种文档三个答案且**都错**——治理宪法 AGENTS.md（最权威）写 11 locales、赞助商工具的学习快照 taste.md 写 61 routes+已死的 v1 路径、自己产出的 ONBOARDING 写 29 平台（inline grep 口径）——真相全部在配置与磁盘上：prompts.config.ts 声明 17、find 实测 75 个 route.ts、结构化计数 33/32 平台；审计链=宣称→config/磁盘真相→带方法重数。
- **锚证**（本会话全链重跑）：`AGENTS.md:17` "next-intl with 11 supported locales" vs `prompts.config.ts:45` 17 元素数组（en/tr/es/zh/ja/ar/pt/fr/it/de/nl/ko/ru/he/el/az/fa）；`.commandcode/taste/taste.md:28` "61 API routes plus the MCP server at `src/pages/api/mcp.ts`"——`src/pages` 目录不存在（App Router 仓），`find src/app/api -name "route.ts" | wc -l` → **75**；ONBOARDING "29 个目标平台" vs c2 的 33/32。
- **可迁移**：读任何仓的数字宣称——文档层级越高错得越离谱的错觉要打破（宪法也会滞后）；引用数字的唯一口径是"现场重数+附方法"；与组级索引"文档宣称 vs 实现差集审计法"（2 仓）互证升格。
- **去向**：**skill 候选**（并入宣称-实现差集审计/数字口径审计法，本仓贡献三级文档梯度结构）。

### d2. 冻结资产再生验证法（DO NOT EDIT 的诚实性检查）
- **本质**：自动生成文件头部的 "DO NOT EDIT - run X to regenerate" 是一个**可验证的合同**——再生命令存在吗？在哪个 package.json 里？跑得通吗？三问全过才算诚实冻结；本仓两个生成资产一个命令错位（在子包不在根）、一个命令必炸（引用已删文件）——冻结是真的，再生是死的。
- **锚证**：`src/data/api-docs.ts:4` "run `npm run docs:generate`"——根 package.json 无此 script（grep 0 命中），真身在 `packages/prompts.chat/package.json:81`；`src/components/ide/examples/generated.ts:18` "Run: npm run generate:examples"——根 `package.json:23` 有此 script，但 `scripts/generate-examples.ts:12` 声明读 `openai-chat.ts`，`ls src/components/ide/examples/` 仅 audio/chat/default/generated/image/index/video 七文件（本会话 ls 实证）→ 必 ENOENT。
- **可迁移**：读任何含生成文件的仓（api-docs/类型定义/i18n 词条）——先验再生链再信内容；自家仓写 DO NOT EDIT 时把再生命令放进同一 package.json 并 CI 跑一次。
- **去向**：**武器库**（生成资产三问审计）。

### d3. 真相源选择律（单源 schema vs 双数据集 vs 生成文件三层资产）
- **本质**：本仓三类数据资产三种真相形态——Prisma schema 是**唯一活真相源**（33 model+12 enum，一切查询从这里出发）；PROMPTS.md/prompts.csv 是**双形态历史资产**（无互链、有 35 条漂移、平台运行时不读它们）；api-docs 三件套是**冻结衍生层**（从 SDK 反射生成、再生链断）；回答"改哪/信哪个"先归类资产层。
- **锚证**：schema `prisma/schema.prisma`（33 model：`grep -c "^model " schema.prisma` → 33，本会话）；双形态见 b3；冻结层见 d2；运行时与 PROMPTS.md 零依赖（seed 走远程 API 不走本地 md，seed.ts:8）。
- **可迁移**：任何"数据集起家做成平台"的仓——历史数据集的荣耀（star 数）与运行时真相源（数据库）必须切开认知；迁移决策只对活真相源负责。
- **去向**：**纯认知**（资产三层分类法）。

### d4. 接口契约半消费审计（声明字段 vs 消费字段差集）
- **本质**：一个数据契约（PromptFile 接口+yml 文件）声明了 model 与 modelParameters 两个字段，消费者只读后者——**声明集减消费集=摆设集**；这类差集用一次 grep 就能暴露（搜 `.字段名` 的读点），是文档漂移的最廉价探测器。
- **锚证**：`src/lib/ai/load-prompt.ts:16-20`（PromptFile 声明 `model?` 与 `modelParameters?`）；唯一消费点 `src/lib/ai/improve-prompt.ts:175-176`（只取 modelParameters?.temperature/maxTokens）；`grep -rn "\.model\b" src/ --include="*.ts"` 排除 modelParameters 后**零命中**（本会话）；六个 yml 全部声明 model 字段（`src/lib/ai/improve-prompt.prompt.yml:4` 等，见 e1）。
- **可迁移**：一切"接口/schema 声明面 vs 实际读点"的审计（API 响应字段/环境变量/配置项）——差集即死重或未完成功能；比 doc 一致性检查更硬（代码不会撒谎说读了）。
- **去向**：**武器库**（+e1 是本方法在本仓的成果）。

## e) 反模式坑

### e1. yml model 字段是摆设（声明零消费+env 兜底）
- **本质**：六个 `*.prompt.yml` 模板全部声明 `model:` 字段（load-prompt 接口也声明了 `model?: string`），但**全仓零消费者**——实际模型全部来自 `process.env.OPENAI_*_MODEL || 默认值` 硬编码在 ts 里；yml 契约被消费了一半（modelParameters 有人读，model 无人读）——改 yml 的 model 字段对运行时**零效果**，是"看着像配置中心的摆设"。
- **锚证**：声明面 `src/lib/ai/load-prompt.ts:16`（`model?: string`）+ 六 yml（`src/lib/ai/improve-prompt.prompt.yml:4` `model: gpt-5.1-codex-max`、quality-check :3、generate-example :3、translate :3、sql-generation :3、`src/app/api/prompt-builder/chat/prompt-builder-agent.prompt.yml:3`，grep "^model:" 六中）；真源 `src/lib/ai/improve-prompt.ts:8`（`const IMPROVE_MODEL = process.env.OPENAI_IMPROVE_MODEL || "gpt-4o"`）+:170/:196 双调用点、`quality-check.ts:25`、`slug.ts:19`、`generation.ts:24`、chat route :210；消费差集 `grep -rn "\.model\b" src/ --include="*.ts"` 排除 modelParameters 后零命中（本会话）。
- **可迁移**：读任何"yml/json 配置+代码常量"双轨仓——先跑声明集与消费集的差集（d4），再决定改哪边；写配置时要么消费要么删声明，半消费契约最误导人。
- **去向**：**武器库**（d4 方法的本仓成果实例）。

### e2. GA 无视 consent（hasConsent 死状态）
- **本质**：组件读了 cookie 同意状态存进 `hasConsent`，但两个 `<Script>` 标签的渲染**无条件**——gtag.js 加载与 `gtag('config')` 初始化在用户拒绝后照常发生；consent 检查算出来了却没接进渲染条件，隐私横幅成了纯表演。
- **锚证**：`src/components/layout/analytics.tsx:12-16`（useState+useEffect 读 `getCookieConsent() === "accepted"`）、`:20-31`（两个 Script 无任何条件包裹，hasConsent 在 JSX 中零使用——本会话全文核实 34 行文件）；对照 `cookie-consent.tsx:8-14`（consent 值 localStorage 持久化）、`src/app/layout.tsx:200`（横幅挂载）。
- **可迁移**：一切合规相关代码审查——"检查了但没用上"是最隐蔽的违规形态（比不检查更糟：代码看起来合规）；审计法=搜状态变量的全部读点。
- **去向**：**武器库**（合规代码审计第一招）。

### e3. generate-examples ENOENT 死链（再生路径断裂的冻结资产）
- **本质**：生成脚本声明读六个示例文件，其中 `openai-chat.ts` 已从目录里删除（历史重构遗留），脚本却还在根 package.json 注册着——`npm run generate:examples` 一跑必 ENOENT；它生成的 `generated.ts` 头部还挂着"Run to regenerate"提示，形成"冻结资产+死再生命令"的双重过时。
- **锚证**：`scripts/generate-examples.ts:12`（`{ file: 'openai-chat.ts', ... }`）、`:23`（readFileSync 消费点）；`ls src/components/ide/examples/` → audio/chat/default/generated/image/index/video 七文件无 openai-chat（本会话）；`package.json:23`（script 注册）；`src/components/ide/examples/generated.ts:17-18`（DO NOT EDIT+regenerate 提示）。
- **可迁移**：删源文件时 grep 同名引用（脚本/文档/清单三处都要搜）；"生成器引用被删输入"是重构最常见的死链形态（与 d2 三问审计配套）。
- **去向**：**纯认知**（d2 的实例故事）。

### e4. getTypeColor 双胞胎漂移（method 分支单边添加）
- **本质**：两个组件各自复制了一份同名帮助函数，后来其中一份单独加了 `"method"` 分支——同名 API 条目在弹窗里显示蓝色、在侧栏里落到 default 灰色；复制粘贴产物各自演化，没有单一真相源约束。
- **锚证**：`src/components/ide/api-details-popup.tsx:15-24`（六分支，:17 多出 `case "method": return "text-blue-500..."`）vs `src/components/ide/api-docs-sidebar.tsx:31-40`（五分支无 method）；同签名 `(type: ApiItem["type"])` 同名函数（本会话双 sed 对照）。
- **可迁移**：UI 帮助函数（颜色映射/图标映射/格式化）必须单点导出——双胞胎漂移是组级索引"复制粘贴适配器漂移维护债"（2 仓）的前端同族；审查法=对同名函数做 diff。
- **去向**：**纯认知**（跨仓家族第 3 例证据）。

### e5. caret ^0.0.7+无 workspaces（本地 SDK 永不进主站）
- **本质**：根 package.json 依赖 `"prompts.chat": "^0.0.7"`，仓内 `packages/prompts.chat` 已开发到 0.1.1，但根**没有 workspaces 字段**、lockfile 实际安装的是 npm 上的 0.0.7 tarball——并排开发给人"本地链接"的错觉，实际主站跑的永远是旧发布版；且 `^0.0.7` 语义上就够不到 0.1.1（0.0.x 的 caret 只锁 patch），SDK 的任何改动不重新发布就永远到不了主站。
- **锚证**：`package.json:80`（^0.0.7；grep workspaces 0 命中）；`packages/prompts.chat/package.json:3`（0.1.1）；`package-lock.json` → `node_modules/prompts.chat` version 0.0.7 + resolved registry tarball URL（本会话 python 读 lock 实证）。
- **可迁移**：读任何"主站+SDK 同仓"的 monorepo——三源对账（c3）一步识破链接形态；发 0.0.x 版本号的 SDK 仓，主站依赖必须写精确版本或尽快跨过 0.1.0。
- **去向**：**武器库**（c3 的动机故事）。

### e6. 双 React 代际+图谱快照滞后（19.2/18.3 与 1074/1024）
- **本质**：同一仓两种"故意漂移"与一种"无意漂移"并存——主站 React 19.2 vs SDK ^18.3.1 是**刻意的**（SDK 面向更广消费者环境，tsup 独立产物不随主站升级）；prompt-ide.tsx 磁盘 1,074 行 vs 图谱记 1,024 行是**无意的**（构建时点滞后）——同样是数字不一致，归因完全不同，处置也不同。
- **锚证**：`package.json:81`（`"react": "19.2.0"`）vs `packages/prompts.chat/package.json:88`（`"react": "^18.3.1"`）；`wc -l src/components/ide/prompt-ide.tsx` → 1074（本会话）。
- **可迁移**：读多包仓的版本表——先分"刻意分裂/无意漂移"再评价；引用图谱/文档里的行数字数前现场 wc 重数（快照是构建时刻的）。
- **去向**：**纯认知**（+d1 数字口径纪律的版本表变体）。

## 去向汇总（终版）

| 去向 | 条目 |
|---|---|
| skill 候选 | a1（可选依赖三层化）、a4（LLM 幻觉清洗管线）、c2（对象计数口径 TS 条目，并入数字口径审计法）、d1（三级文档梯度，并入宣称-实现差集审计） |
| 武器库 | a2、a3、a5、a6、b2、c1、c3、c4、d2、d4、e1、e2、e5 |
| 纯认知 | b1、b3、b4、b5、d3、e3、e4、e6 |

> 终版 **25 条**（a=6 / b=5 / c=4 / d=4 / e=6）。全部行号锚 2026-11-21 用 cat -n / grep -n / sed -n 现场复核（工作树=HEAD 干净@ba34d090）；计数数字（7/3 插件、33/32/29 平台、2960/2925 数据集、75 路由、17/11 语言、六 yml、零 .model 消费、lock 0.0.7）全部本会话重跑。
