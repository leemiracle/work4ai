# prompts.chat 技能候选（自评 9/10 直列）

> 用户令 2026-11-19：单仓完成即写技能候选节，自评 9/10 的模式直接列。CAPABILITY.md 是完整五类 25 条底账，本文件只收可落地为 skill/流水线条款的头部候选。
> 全部锚 2026-11-21 现场复核（commit ba34d090，工作树干净）。

## 9/10 直列

### 1. LLM 幻觉清洗管线：编译期白名单+括号计数剪枝（源自 a4）
- **完整配方**：LLM 产出结构化产物后不重试不重新提示，走三步确定性后处理——①围栏剥离（双正则剥 ```` ```typescript ```` 头尾）；②**合法面提取**：从编译期已知资产（本仓是 TYPE_DEFINITIONS 类型源码）用类体正则抠出合法方法名集合，再用探针字符串（`code.includes("video()")`）判定产物属于哪个面；③**配平剪枝**：逐行匹配 `^\s*\.(\w+)\s*\(`，不在白名单就用单计数器同时数 `(`/`{`/`[` 开与闭，数到配平即整段跳过。核心转化：**"模型不可信"→"白名单差集"→"确定性删除"**。
- **为什么 9/10**：适用一切 LLM 生成结构化输出的场景（agent 工具调用参数/SQL/代码补全落库）；与 hermes 仓 HallucinatedCardsError（拒绝式）互为正反面——剪掉 vs 拒绝，本仓证明了"剪"的可行性（用户拿到的代码永远是合法 API 面）；259 行路由文件里全套实现可当参考实现读（generate-example/route.ts:19-118/:238-243）。
- **落点**：新 skill 或并入 prompt-engineering/agent-development 的"输出清洗"节；与 mcp-builder 的工具参数校验互引。

### 2. 可选依赖三层化（双 Map 注册表+env 门控懒注册+webpackIgnore）（源自 a1）
- **完整配方**：重依赖（如 AWS SDK）做成三层可选——①注册层：模块级单例 `{ auth: Map, storage: Map }` 类型分域注册表，`initialized` 标志幂等；②加载层：按 env（`ENABLED_STORAGE=url|s3|do-spaces`）只动态 import 被选中的后端模块，未选中者永不加载；③打包层：最内层 `import(/* webpackIgnore: true */ "@aws-sdk/client-s3")` 把依赖排除出 bundle+catch 降级提示安装命令。三层各自独立决策：注册≠加载≠打包。
- **为什么 9/10**：TS/Next 生态同位解（对照 AutoGPT 的 SDKAwareHandlersDict 是 Python 侧同位解，双仓互证）；serverless 冷启动与 bundle 体积同时受益；本仓 auth 7 插件静态注册+storage 3 插件 env 门控的双形态本身就是"何时静态何时懒"的活教材（认证必用→静态；存储可选→门控）。
- **落点**：repo-scan skill 或新"依赖治理"节；讲透UCCL a5 GPU kernel 可插拔（dlopen+CPU 回退）的 TS 对应物，可互引成跨生态模式对。

### 3. 时间量化缓存键（分钟下取整+查询对象 JSON.stringify）（源自 a2）
- **完整配方**：带时间过滤的查询进缓存两件套——①`Math.floor(now / 60_000) * 60_000` 把时间基准下取整到分钟，让"最近 N 天"类过滤共享每分钟一个缓存条目（而非每请求一个全 miss）；②参数化缓存把 where/orderBy/perPage 整个查询对象 `JSON.stringify` 成稳定键挂进 cache key 数组+tags 数组。trending.ts:17-23 的注释把意图钉版得清清楚楚，是"注释即设计文档"的好样本。
- **为什么 9/10**：一句话可执行、违反即缓存雪崩、适用一切"时间窗+服务端缓存"组合（trending/排行榜/最近活跃）；本仓 (list)/page.tsx 四个 unstable_cache 工厂+flow 路由同型复用三处实证；JSON.stringify 查询键可平移到 React `useMemo`/`cache()`/任何 memoize 依赖数组。
- **落点**：武器库卡（Next.js 缓存设计首则）；ai-deployment skill 的缓存节可引。

### 4. 声明-消费差集审计法（接口字段/yml 配置/文档宣称三用）（源自 d4+e1+d1）
- **完整配方**：对任何"契约面"（接口字段/配置文件声明/文档宣称）跑一次差集审计——①列声明集（接口定义+yml 字段 grep）；②列消费集（`grep -rn "\.字段名\b"` 排除相邻字段名的读点）；③差集=摆设集（声明了没人读）或幽灵集（宣称了不存在）。本仓一次跑出三层成果：PromptFile.model 零消费（六个 yml 的 model 字段全是摆设）、三级文档三个错误数字（AGENTS.md 11 语言/taste.md 61 路由+死路径/ONBOARDING 29 平台——真相 17/75/33）、GA hasConsent 死状态。
- **为什么 9/10**：这是组级索引"计数口径差家族"（3 仓升格）+"文档宣称 vs 实现差集审计法"（2 仓）的**方法学统一**——把散装的口径审计收敛成一个通用动作（列两个集做差集）；本仓贡献了最完整的实例链（一仓四个差集全中，含"检查了但没用上"的合规变体）；成本极低（两次 grep）收益极高（摆设配置/表演合规/幽灵宣称一次全暴露）。
- **落点**：蒸馏为新 skill"契约差集审计"或并入 repo-scan；CAPABILITY-INDEX 的两族（计数口径+宣称差集）在此合并升格。

### 5. provider 进度模型分界：空串=模式信号（源自 a6）
- **完整配方**：异构 provider（轮询型 vs 推送型）共享同一接口不分裂——`getWebSocketUrl` 返回空串即声明轮询模式（非空即 wss 推送）；`socketAccessToken` 字段超载为数据通道（打包 `statusUrl|responseUrl` 双 URL，轮询侧 checkStatus 按 `|` 拆解）；`checkStatus` 天然只在轮询型被调用。接口面零膨胀，能力差异全部编码进返回值语义。
- **为什么 9/10**：一切"异步任务进度查询"的 provider 抽象（转码/训练任务/CI 状态/media 生成）都会遇到这个分叉；比双接口或 isPolling 布尔都轻；本仓 fal（轮询）vs wiro（WebSocket）双实现同接口共存是完整对照组（fal.ts:280-299 vs wiro.ts:220-224）；批判面随身——token 字段语义超载是债，抄时须在接口注释里钉版。
- **落点**：agent-development 或 api skill 的 provider 设计节；与 a5 SSRF 白名单（同文件 fal.ts:38-48）配套成"外部服务集成两件套"。

## 8/10 观察（未达直列，留档）

- **SSRF 白名单断言**（a5）：协议+主机 Set 双检是最小完备防线，但属 web 安全常识层，OWASP 覆盖充分；价值在与其消费场景（fal 回调 URL）的绑定关系，留仓内参考。
- **手写 CSV 状态机对**（a3）：逐字符引号状态机是教科书内容；真正的增量只有"首尾空白触发引号"（`field !== field.trim()`）一个边角——不足以扛独立 skill，进 CSV 边角清单即可（c1 已吸收 field_size_limit 件）。
- **LCS 列表 diff**（b2）：按身份键做 LCS 消灭 remove+add churn 的洞察好，但 diff 库（diff/json-diff）成熟度高，自写仅在有强定制语义（本仓的 detail 级 changed 判定）时才值。
- **lockfile 版本考古**（c3）：三源对账（根依赖声明/子包 version/lock resolved URL）是读 monorepo 第一步的好配方，但 npm workspaces 与 caret 语义属包管理器文档覆盖面；e5 的"本地 SDK 永不进主站"实例比配方本身更有教学价值。
- **远程自举 seed**（c4）：从自家公开 API `?full_content=true` 回灌冷启动数据，形态优雅但适用面窄（SaaS 自托管且 API 代际兼容）；SELF-HOSTING.md 文档场景特化。
- **widgets 赞助位插件化**（b5）："赞助也是插件"是产品架构洞察（商业注入无法绕过插件治理层），但无操作配方可蒸馏——once/repeat+maxCount 是信息流插入的最小参数集，进纯认知。
- **MCP 入口防线三件套**（b1 锚证内：1MB 上限+流式读体超限 cancel+批量 body 的 tools/call 预检过滤）：实现干净，但 MCP server 加固属 mcp-builder skill 既有覆盖域，增量是"stateless 服务器不发 listChanged"（server.ts:51）这类边角认知。
- **GA consent 死状态审计**（e2）："检查了但没用上"的合规审计招数已被 4 号候选（声明-消费差集）吸收为变体实例，独立成条会重复。

## 汇报线

五条 9/10 候选的落地动作已列（输出清洗节/依赖治理节/缓存首则/契约差集审计 skill/provider 设计节）；CAPABILITY.md 是完整五类 25 条底账（skill 候选 4 / 武器库 13 / 纯认知 8）。
