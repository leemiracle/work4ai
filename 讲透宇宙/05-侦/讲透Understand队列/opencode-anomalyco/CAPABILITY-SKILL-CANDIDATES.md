# opencode（anomalyco fork）技能候选（自评 9/10 直列）

> 用户令 2026-11-19：单仓完成即写技能候选节，自评 9/10 的模式直接列。
> 边界：上游 sst/opencode 仓已直列 5 条（四轴 Route/cache-policy/doom-loop/九级 Replacer/cassette 测试学），本卡只列 **fork 十周分化增量**；同源候选不重复。

## 9/10 直列

### 1. fork 增量审计法（源自 c1+b1，本仓实操全流程验证）
- **完整配方**：①两仓 `find packages -name package.json -not -path "*/node_modules/*" | sort` 出清单；②`comm -23 fork upstream` 得 fork-only 新包；③新包逐个 `ls -d <上游>/packages/<name>` 验"上游真没有"（防清单误报——本轮抓出 2 误列 1 漏报）；④ts/tsx 两仓 find 计数差=文件增量；⑤分化窗三指标定调（时间差/包差/文件差）；⑥双轨标本定位（`export * as` 计数/迁移树/双日记/双后端日志键）判断换代进度；⑦继承债对账（上游死资产名单逐枚复核）。
- **为什么 9/10**：本仓七步全程实操零猜测（11 新包/+1139 文件/十周窗全部现场数出，还顺带修正了 ONBOARDING 三处口径）；understand 队列 openclaw/claw-code 等一串 fork 仓都是直接客户；CAPABILITY-INDEX 已把"fork 双轨五活标本"记为待复现模式。
- **落点**：新 skill `fork-audit`（或并入 repo-scan 的 fork 分支）；CAPABILITY-INDEX 跨仓表 fork 条目引用本配方。

### 2. 上游 bug 本地补丁识别法（源自 c2）
- **完整配方**：①`grep -rn "TODO: upstream\|upstream a fix"` 全仓定位；②读三件套注释（机理→上游文件~行号→最小本地修复）；③升级上游依赖前把这类补丁当回归点清单重验；④补丁写法守恒：幂等（已在则跳过）+最小体量（一个 middleware/一个 patch 函数）。
- **为什么 9/10**：一句话命令可执行；本仓两枚标本质量极高（cors-vary：Vary 头覆盖导致共享缓存跨 origin 污染的安全语义；SseFn 泛型错槽）；一切用 effect/@hey-api 这类上游框架的仓通用。
- **落点**：武器库卡+repo-scan skill 的"框架债地雷图"小节。

### 3. 生成后补丁 throw 防漂移（源自 a4）
- **完整配方**：codegen 产物不合意→生成后正则补丁；每道补丁双保险——①前置探测正则守卫（检出已知坏形态直接 throw）；②补丁后与原文 `===` 比对，相等即 throw "patch did not apply"（生成器输出变了，补丁静默失效=最危险的漂移）。
- **为什么 9/10**：一句话纪律、违反即静默产出错误 SDK、适用一切 codegen 仓（OpenAPI/protobuf/gRPC stub）；本仓三道补丁全带守卫是完整参照实现。
- **落点**：武器库卡（codegen 治理首则）+mcp-builder/SDK 生成场景互引。

### 4. LayerNode 类型级 DAG 装配（源自 a1+a2）
- **完整配方**：节点={kind, dependencies[], tag}；①依赖完备性→条件类型产出 `{ readonly "Missing dependencies": ... }` 字面量类型（错误信息即类型名，编译期报）；②输出/错误类型经 unique symbol 携带；③tag 用 Brand.nominal 名牌化；④作用域拓扑一行配置 `tags({location:["global"], global:[]})`（location 只许依赖 global，CheckTags 编译期卡死）；⑤replacement 在 hoist 期应用（晚了切不回）；⑥运行时替换再过 name+tag 双校验。
- **为什么 9/10**：把"依赖图正确性"从运行时异常前移到编译期的完整可抄实现（333 行源文件即全部）；与上游"54 层 Layer.mergeAll 平铺"构成两代对照，演化动机明确。
- **落点**：新 skill `type-level-dag`（或 ai-mentor Effect 教学线的高级篇素材）。

### 5. agent 自举管线五纪律（源自 d4）
- **完整配方**：把自家 coding agent 嵌进交付管线——beta 合流器调 `opencode run -m <model>` 解 merge 冲突；prompt 五条纪律可移植：①列明冲突文件清单（范围）；②与已合并 PR 保持一致、base 分支靠后（优先级）；③锁文件不许手并、删了跑 install（特例处理）；④typecheck 失败可继续修到绿（验证闭环）；⑤非冲突改动最小化（防越界）；解不了的在 PR 留 blocking 评论+CI 每小时重试。
- **为什么 9/10**：agent 产品 dogfooding 的完整生产级参照（360 行+配套 beta.yml CI）；五纪律直接抄给任何"LLM 修构建/修冲突"场景；与 openclaw 自举同类（跨仓复现候选）。
- **落点**：并入 agent 开发线 skill（agent-development 新增"自举管线"节）。

### 6. TS workspace 包名 import 的 scanner 全盲（源自 e1，流水线资产）
- **完整配方**：understand scanner 对 `@scope/*` 包名 import 零解析（相对 import 正常）——①审计口径单列"包名 import 解析数"（python 遍历 importMap 统计 @opencode-ai 条目）；②TS monorepo 仓派发模板预置"跨包边全靠 worker 源码重扫"预期；③非空 importMap≠跨包边存在（本仓 691/1286 非空但 ai=0 的陷阱口径）。
- **为什么 9/10**：两仓对照实证（fork+upstream 双零）证明系统性而非个案；是 understand 流水线 TS 仓吞吐质量的决定性条款；上游仓 c1（exports 键形态）+本条=TS 盲区补偿配方的完整两面。
- **落点**：pipeline-bin DISPATCH-TEMPLATE.md TS 仓 SPECIAL 条款升级（与 C/C++ 七类盲区条目并列）。

## 8/10 观察（未达直列，留档）

- **V2 自命名空间重导出迁移术**（a3）：三招配方（新名转出→双名并存→旧名下线）+166 处实证完整，但适用面限于大型 TS 仓换代场景；先留武器库，等第二个仓复现（DeepSeek 系/queue 内双轨仓）再升格。
- **身份锚点群审计五点检查单**（c3）：配方完整（安装入口/下载源/生态包名/文档域名/CI 凭据），但本质是清单型检查，颗粒度偏细；openclaw/claw-code 审计时若复现可并入 fork-audit skill 作第⑧步。
- **死资产继承链追踪**（d1）：上游仓 d2"三重判定法"已直列，本条是其跨仓扩展（血缘对账）；建议在上游 skill 条目里加"fork 场景加跑上游死名单复核"一句，不单列。
- **迁移树日记播种**（d3）："新日记一次性播种旧日记"配方清晰，但触发场景低频（换迁移框架时才用）；留武器库待第二例。
- **事件内核四 API**（b3）：define/inventory/latest/durable 是事件溯源最小面的优秀设计参照，认知密度高但不是可操作配方；作 ai-mentor 教学素材更合适。
- **双后端自研边界三原则**（b2）：双后端灰度+日志键留痕+自研面收敛，原则正确但需要更多"自研替换"案例支撑边界判断的颗粒度；观察 openclaw/DeepSeek 生态同类决策。

## 汇报线

六条 9/10 候选的落地动作已列（fork-audit 新 skill/type-level-dag 新 skill/agent 自举节/三条武器库卡+一条流水线条款）；CAPABILITY.md 是完整五类 22 条底账，上游同源 22 条见 讲透Understand队列/opencode/CAPABILITY.md，两卡合计 44 条覆盖 fork 全谱。
