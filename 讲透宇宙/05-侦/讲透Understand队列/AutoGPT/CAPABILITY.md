# AutoGPT 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令 2026-11-19）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（**6285n/14331e/16 层@ef477ae4**，meta.json 1464 文件，2026-11-21 现场复核）+ ONBOARDING 68 锚 + explain 12 篇 566 锚。
> 本卡所有行号锚于 2026-11-21 用 grep -n / sed -n+cat -n / git show 重验（工作树=HEAD+161 WIP；涉 WIP 的锚注明口径）。
> 仓库源码根：`/usr-data/data2/repos/agent-repos/repo/AutoGPT/`（下文相对路径皆以此为根）。

## a) 工程模式

### a1. AgentMeta 元类自动装配（声明即注册的组件拓扑）
- **本质**：组件系统零配置装配——开发者只写 `self.todo = TodoComponent()`，元类在实例化后自动反射 `dir(self)` 收集组件属性，再按 `_run_after` 偏序做 DFS 拓扑排序，注册与排序全自动；组件间依赖用链式 `.run_after(X).run_after(Y)` 声明在赋值现场。
- **锚证**：`classic/forge/forge/agent/base.py:113-120`（AgentMeta 实例化后调 `_collect_components()`）、`:324-331`（反射扫 dir 收集）、`:362`（按 `_run_after` DFS 排序）；使用例 `classic/original_autogpt/autogpt/agents/agent.py:177-178`（`history.run_after(WatchdogComponent).run_after(SystemComponent)`）与 `:214`（watchdog run_after 声明）。
- **可迁移**：任何插件/中间件/agent 能力组合系统——比 decorator 注册更彻底（连注册调用都省掉），代价是"装配逻辑藏在元类里"的黑盒感；适合组件数量多、接入频繁的场景。
- **去向**：**skill 候选**（agent 组件系统范式，与 deepseek-agent-design 的 router-worker 编排互引）。

### a2. run_pipeline 双层重试+选择性参数回滚（错误即恢复策略分级）
- **本质**：错误分级驱动恢复——`ComponentEndpointError` 原地重试同组件、`EndpointPipelineError` 回滚到 `original_args` 整管重启；参数经 `_selective_copy` 按类型拷贝，保证"组件改写只向后传、失败可回滚到管首"；重试上限 3 次，**耗尽后静默 return 已收集结果**（无 re-raise）。
- **锚证**：`classic/forge/forge/agent/base.py:208-294`（三重载+实现体）；`:239` 管道重试循环 / `:263` 组件重试循环 / `:289` `args = self._selective_copy(original_args)` 回滚 / `:294` `return method_result` 静默收尾；`_selective_copy` 定义 `:375`。watchdog 借 `raise ComponentSystemError`（`components/watchdog/watchdog.py:63`）触发整管重启+`event_history.rewind()`（`:59`）回卷半截 episode，是这套机制的活用法。
- **可迁移**：一切"多阶段管线+阶段可重试"骨架（数据管道/agent 循环/编译 pass）；**抄结构别抄静默**——耗尽吞错只留 trace 是反面设计（见 e 批判意识）。
- **去向**：**武器库**（管线容错骨架）+ a1 合并进 skill 候选。

### a3. SDKAwareHandlersDict 开放注册表（dict 子类+惰性 import 的插件面）
- **本质**：不引入插件框架，用 dict 子类把"内置表 miss 时惰性 import SDK 注册表"做成可扩展查询面——平台自身的 OAuth handler 集合可被外部 SDK 安装无侵入扩展，`__getitem__`/`__contains__` 都走"先内置后 SDK"两级查找。
- **锚证**：`autogpt_platform/backend/backend/integrations/oauth/__init__.py:75`（`class SDKAwareHandlersDict(dict)`）、`:94`（miss 时 `AutoRegistry.get_oauth_handlers()` 惰性 import）、`:252`（`HANDLERS_BY_NAME = SDKAwareHandlersDict()` 实例化）；配套 `SDKAwareCredentialsDict`（`:155`）同构。
- **可迁移**：任何"核心内置+第三方可注入"的注册表场景（handler/serializer/provider）——比插件框架轻一个量级；坑是 `keys()`/迭代语义与真实可见集合可能不一致（需手写合并，`:115-148` 五处重载就是这笔税）。
- **去向**：**武器库**（轻量扩展点模式）。

### a4. keysmith Scrypt 双轨验证（安全升级不破坏存量）
- **本质**：API 密钥存储的渐进迁移——新密钥立即 Scrypt 加盐哈希（`length=32, n=2**14, r=8, p=1`），旧密钥走无盐 SHA256 兼容验证，两路都用 `secrets.compare_digest` 恒时比较防时序攻击；锻造层显式拒绝无 `agpt_` 前缀密钥，把"什么形态算合法"卡在入口。
- **锚证**：`autogpt_platform/autogpt_libs/autogpt_libs/api_key/keysmith.py:46`（`"agpt_" + secrets.token_urlsafe(32)` 生成）、`:81-83`（旧版 SHA256 双行+compare_digest）、`:92`（Scrypt 路恒时比较）、`:112`（`if not raw_key.startswith(self.PREFIX)` 拒绝）、`:146-151`（Scrypt 参数块）。
- **可迁移**：一切"哈希算法升级+存量用户不能强制重置"的凭据系统（密码/token/API key）——双轨验证通过后可渐进重哈希；代价是旧记录永久弱安全，需要迁移触发点。
- **去向**：**武器库**（凭据迁移标准解法）。

### a5. Redis zset 滑动窗口限流（四连发 pipeline 原子执行）
- **本质**：精确限流用 Redis sorted set 当时间账本——单次 pipeline 原子执行四命令：`zremrangebyscore` 清窗外旧记录 → `zadd` 记本次 → `zcount` 数窗内 → `expire` 兜底，返回（放行/剩余/重置时刻）三元组，对比固定窗口无边界突变。
- **锚证**：`autogpt_platform/autogpt_libs/autogpt_libs/rate_limit/limiter.py:24`（class RateLimiter）、`:57`（`self.window = 60`）、`:82`（键名 `ratelimit:{api_key_id}:1min`）、`:85-89`（四连发逐行）、`:92`（`pipe.execute()`）。
- **可迁移**：API 网关/多租户配额/防刷场景的标准件；注意内存与 QPS 正比（每请求一个成员）与本仓的 async 壳同步 Redis 坑（见 e6）。
- **去向**：**武器库**。

### a6. 子代理资源预算三件套（并发槽+展开预算+压缩阶梯）
- **本质**：治理目标选"同时跑几个"而非"嵌套多深"——①并发槽位 `max_subtasks=3`，Task/Agent 工具超限直接 deny、槽位预约/释放成对；②file-ref 展开预算单引用 20 万字符、总量 100 万字符，耗尽注入占位文本；③上下文压缩阶梯：首次失败 LLM 摘要压缩 transcript、再失败整个丢弃仅从 DB 重建。
- **锚证**：`autogpt_platform/backend/backend/copilot/sdk/security_hooks.py:161`（`max_subtasks: int = 3`）、`:218-227`（超限 deny "Sub-agent limit reached"）、`:255`（`_release_subagent_slot` 释放）；`sdk/file_ref.py:82`（`_MAX_EXPAND_CHARS = 200_000`）/`:84`（`_MAX_TOTAL_EXPAND_CHARS = 1_000_000`）；`sdk/service.py:305-332`（`_reduce_context` 两段式）；classic 侧同型预算 `classic/forge/forge/agent/execution_context.py:50-57`（`max_depth=5`/`max_sub_agents=25`/`max_cycles_per_agent=50`，子代理克隆预算时 depth−1，`:71`）。
- **可迁移**：一切会自我繁殖的 agent 系统（子代理/工具调用/递归编排）——三件套是"防失控"的最小完备集：并发闸、上下文闸、降级闸各管一个资源维度。
- **去向**：**skill 候选**（agent 资源治理配方，与 aib-agent-runtime-capacity 互引）。

## b) 领域心智模型

### b1. 双代平台组成学（智能在结构层 vs 策略层的分野）
- **本质**：同一个"自主 agent"命题的两代答案——classic 把智能放**策略层**（7 种 prompt 策略可插拔+组件 watchdog 兜底+fast/smart 双模型分级思考），platform 把智能放**结构层**（可视化 block 图编排+Block 组合递归+AutoMod 输入输出双审核+credits 计费约束）；两代代码零耦合（platform 引用 classic 两 import 根为 0，现场 grep 实测），只共享 git 仓与治理文档。
- **锚证**：classic 策略面 `classic/original_autogpt/autogpt/agents/prompt_strategies/base.py:43-52`（`PromptStrategyType` 七成员枚举：one_shot/rewoo/plan_execute/reflexion/tree_of_thoughts/lats/multi_agent_debate）；platform 结构面 `autogpt_platform/backend/backend/blocks/_base.py:456`（`class Block(ABC, Generic[...])` 万物之根）+ `blocks/agent.py:33`（`AgentExecutorBlock` 把整个智能体封装成块，递归组合极致）；依赖切割实测：original→forge raw import 197 行（grep 本仓现场），platform→classic 0 行。
- **可迁移**：读任何"agent 框架二代重写"仓的地基判断力——第一代沉淀在 prompt 工程与运行时兜底，第二代沉淀在数据模型与编排结构；选代即选"智能放哪层"。
- **去向**：**纯认知**（agent 框架演化史的地层学）。

### b2. 双 LICENSE 血统治理（monorepo 商业切割的物理实现）
- **本质**：同仓双许可——`autogpt_platform/` 目录内一切走 Polyform Shield（限制性商业保护），目录外一切走 MIT（classic 一代+Forge+benchmark 历史口碑资产）；同仓让两代共享 issue/CI/治理文档但法律身份互不传染，是"既要历史遗产又要商业重启"的折中形态。
- **锚证**：`LICENSE:1-4`（白纸黑字双许可边界，:3 platform=Polyform Shield、:4 其余=MIT）；`LICENSE:9` 平台化官方博客链接；独立许可文件 `autogpt_platform/LICENSE.md`（PolyForm Shield 1.0.0 全文）。
- **可迁移**：开源项目商业化的许可架构判断——目录即边界、双文件各自成文；抄代码/二次分发前先过这条线（往 platform 抄 MIT 仓代码或反向搬运都构成许可冲突）。
- **去向**：**纯认知**（+LICENSE 勘误：`LICENSE:16-17` 引用的 `classic/benchmark`/`classic/frontend` 路径已不存在，以磁盘为准）。

### b3. 积分 FOR UPDATE 计费（正确性优先的金融语义选择）
- **本质**：余额-扣费-退款事务的原子性靠 PostgreSQL 行级锁——子查询 `(SELECT balance ... FOR UPDATE)` 锁行后再比较/计算/更新，防"并发扣费超余额/丢更新/退款造负余额"三类竞态；代码里有一段罕见的长篇设计论证，把架构决策写成代码注释。
- **锚证**：`autogpt_platform/backend/backend/data/credit.py:294`（扣费路径 FOR UPDATE）、`:447`（充值路径同型）；设计论证段 `:376-392`（"WHY FOR UPDATE LOCKING IS REQUIRED"逐条列 ACID/可串行化/`Correctness Over Performance`——`:391` 明言 10-50ms 行锁延迟对金融语义可接受）。
- **可迁移**：任何计费/余额/库存类强一致场景的方法论姿态——低延迟让位于绝对正确，且**论证写进代码**（后人不敢乱改也不敢照抄到非金融场景）。
- **去向**：**武器库**（决策注释化示范+锁选型依据）。

### b4. 队列与总线职责分离（RabbitMQ 可靠投递 vs Redis Pub/Sub 广播）
- **本质**：执行请求需要可靠投递/手动 ack/独立取消通道（RabbitMQ 强项），执行进度是"最新即可、丢一条无碍"的广播流（Redis Pub/Sub 强项）——两条消息链路按语义分家，取消走独立交换机与队列不排在执行尾部。
- **锚证**：路由键 `GRAPH_EXECUTION_ROUTING_KEY = "graph_execution.run"`（`autogpt_platform/backend/backend/executor/utils.py:733`）；取消独立通道 `utils.py:737/:742`（FANOUT 交换机+专用队列）+消费方法 `executor/manager.py:1809`（`_consume_execution_cancel`，线程启动 `:1751`）；事件总线三层 `data/event_bus.py:21`（Base）→`:100`（RedisEventBus 同步）→`:135`（AsyncRedisEventBus），双栈分别喂线程池与 asyncio 侧，工厂 `@thread_cached` 防重复建连（`util/clients.py:74/:82/:93`，2026-11-21 现场复核）。
- **可迁移**：任何"命令流+进度流"双通道系统（任务编排/长任务监控/CDC）——按丢失容忍度选中间件，而非一套 MQ 包打天下。
- **去向**：**武器库**。

### b5. prompt 策略博物馆（7 种思考组织法的完整采样）
- **本质**：同一 Agent 骨架换 7 种"思考组织法"——one_shot（单步 JSON 思考）→ rewoo（三阶段预规划，EXECUTING 期用 `UseCachedActionException` 携提案上抛跳过 LLM 调用）→ plan_execute → reflexion（失败反思入记忆复用）→ tree_of_thoughts → lats（树搜索+子代理）→ multi_agent_debate（多代理辩论 proposal→critique→revision）；这是 2023-2024 prompt 工程思潮的完整采样，也是今天 test-time compute 路线的前史。
- **锚证**：枚举 `prompt_strategies/base.py:43-52`；策略类工厂惰性 import 防循环依赖 `base.py:668-711`；环境变量切换 `autogpt/app/config.py:91-94`（`PROMPT_STRATEGY` 7 选 1，默认 one_shot）；rewoo 跳过 LLM 机制 `prompt_strategies/rewoo.py:61`（`UseCachedActionException` 类）+`:340`（raise 上抛携提案）；lats 子代理参数 `lats.py:119/:130/:131`（`max_depth=5`/`max_sub_agents=10`/`sub_agent_timeout_seconds=120`）。
- **可迁移**：设计 agent 思考模式时的选项清单与命名法——七策略覆盖"单步/规划-执行/反思/搜索/辩论"五个家族，选型先对号入座再谈创新。
- **去向**：**纯认知**（agent 思维法谱系）。

## c) 工具配方

### c1. poetry 包映射依赖发现法（packages.include 反推 import 根）
- **本质**：遇到"import 的包在目录树里找不到"时，读 poetry `packages = [{include = X, from = Y}]` 映射表反推——`forge` 根在 `classic/forge/forge/`、`autogpt` 根在 `classic/original_autogpt/`，一个工程双发行单元；import 根与目录根的错位全靠这张表对齐。
- **锚证**：`classic/pyproject.toml:2-3`（`name = "autogpt-classic"` / `version = "0.5.0"`）+`:21-24`（packages 三条 include 映射：forge/autogpt/direct_benchmark）；实测推论：original→forge raw import 197 行（`grep -rE "^\s*(from forge|import forge)" classic/original_autogpt --include="*.py" | wc -l`）。
- **可迁移**：任何 poetry/setup.cfg 多包工程读仓第一步——**先读包映射再读代码**，否则 import 解析全盘错位（本仓 e3 盲区的根源即此）。
- **去向**：**武器库**（repo 考古起手式）。

### c2. WIP 定量定性双指标（shortstat+CJK 行计数）
- **本质**：判断"工作树 vs HEAD"的漂移性质，两条命令出定量+定性——`git diff --shortstat` 出总量，`grep -c` 数工作树与 HEAD 版的 CJK 行数对比出"是否汉化注释 pass"。
- **锚证**（本仓实测命令与结果，2026-11-21 复跑）：`git status --porcelain | awk '{print $1}' | sort | uniq -c` → `161 M + 2 ??`；`git diff --shortstat` → `161 files changed, 9674 insertions(+), 3794 deletions(-)`；`git show HEAD:autogpt_platform/backend/backend/executor/manager.py | grep -c "^import asyncio"` → 1，工作树同命令 → 0（import 被删铁证）；`git status --porcelain | grep -c copilot` → 0（copilot 目录零 WIP，可放心引工作树）。
- **可迁移**：接手任何"别人留下的本地修改"仓——先跑这套双指标定分寸：哪些区可读工作树、哪些区必须读 HEAD。
- **去向**：**武器库**（+skill 候选 c3 的外层）。

### c3. AST 级 WIP 终审三分法（纯注释/实差/不可导入）
- **本质**：对每个 WIP 文件做 AST 级判定——剥 docstring 后对比 HEAD 与工作树的 AST dump：**零语义变化**（纯注释增补，可读）/**有 AST 差异**（要看是什么）/**import 被删但仍在用**（`import` 即 NameError，不可导入）；再加顶层双同名定义检测（Python 静默后者覆盖前者，零告警）。
- **锚证**（本仓三桶结果，explain 12 篇 AST 实测+本会话抽验）：161 个 .py → **138 个纯注释 / 23 个 AST 差异 / 14 个 import 被删不可导入**；双同名检测抓出 `integrations/creds_manager.py` 顶层 6 符号成对重复（`:98` 死副本类 / `:606` 生效原版；`grep -n "^class IntegrationCredentialsManager\|^def register_creds_changed_hook\|^def _get_provider_oauth_handler\|^def create_mcp_oauth_handler"` 本会话复跑全中：`:43/:562`、`:453/:839`、`:511/:879`）；import 抽验 `api/rest_api.py` 工作树 `:99/:116` 用 `@contextlib.contextmanager` 但 HEAD `:1` 的 `import contextlib` 已被删（grep 实测 0 命中）。
- **可迁移**：一切"批量注释工具/AI 汉化 pass/格式化机器人"改过的仓——三分法是跑测试前的安检门（第三桶会 collect 阶段即崩）。
- **去向**：**skill 候选**（repo-scan/understand 流水线的 WIP 检测步）。

### c4. 快照全名对账+git 考古孤儿检测
- **本质**：snapshot/基线类资产的死引用检测——把全部基线名与全部测试源做字符串对账找零引用者，再用 `git log --oneline -- <file>` 追到出生提交定代（出生即孤儿=测试重命名后基线未删；中途失引=功能删除遗留）。
- **锚证**（本仓实测）：`autogpt_platform/backend/snapshots/` 57 个基线，13 个零引用；考古 `git log --oneline -1 a3d082a5f` → `feat(backend): snapshot test responses (#10039)`（4 个 `log_*`+`adm_add_cred_ok` 出生即孤儿）；`2f12e8d73` → #10215（8 个 analytics 系，现存测试引用的是改名后的 `analytics_log_metric_success`）。消费方定位法：`ws_api_test.py:118`（`sub`=WS 订阅）vs `features/store/routes_test.py:577/:605`（`sub_success`/`sub_pagination`=商店提审）——同前缀两语义靠消费文件分辨。
- **可迁移**：任何"名字即文件"的测试基线体系（pytest-snapshot/录回放 fixture/golden file）。
- **去向**：**武器库**。

## d) 方法论

### d1. WIP 三层现实定性法（HEAD/工作树/图谱快照互有出入）
- **本质**：读仓前先声明"自己站在哪一层"——上游 HEAD（真基线）、本地工作树（HEAD+161 WIP，含汉化注释与死代码注入）、图谱快照（工作树口径的分析产物）；三层各有适用场景：对照上游/提 PR 用 HEAD，看本地行为用工作树，查依赖关系用图谱；**任何引用不声明层即失效**。
- **锚证**（本仓三层实测）：HEAD `git show HEAD:...watchdog.py` 与工作树同错（`self.big_brain = True` 在 HEAD :60 亦然）→ 判"上游真 bug"；`creds_manager.py` 双同名类 HEAD 版干净（原版仅 372 行单类，explain 09 篇 git show 实测）→ 判"WIP 注入死代码"；图谱 6285n/14331e 基线 commit `ef477ae4` 但分析的是工作树（meta.json 1464 文件）→ 图谱节点 languageNotes 里的中文摘要即 WIP 层产物。
- **可迁移**：接手任何带未提交修改的仓（fork 研读/遗留工作区/AI 辅助开发中间态）——三层定性是引用可信度的前置过滤器；与多会话共享账户的"断点续跑"纪律同构（先查盘再动手）。
- **去向**：**武器库**（+practice-methodology"失败四义先归因"的仓级版本：引用异常先归因到层）。

### d2. git 考古定代法（孤儿资产按出生提交分类）
- **本质**：对"在树不在码"的资产做谱系鉴定——`git log -- <path>` 追出生提交与关联合并 PR，区分"出生即孤儿"（测试改名基线未删）/"中途失引"（功能删除遗留）/"有意保留"（文档样本）；处置动作随代别不同（前两类可删，第三类勿动）。
- **锚证**：孤儿快照两代 `a3d082a5f`（#10039，2025-06-06）与 `2f12e8d73`（#10215，2025-06-26），本会话 `git log --oneline -1` 复跑双中；forge Dockerfile 双损件定性同理——#8113 目录重组后的半更新残件（COPY 目标不存在+CMD 路径错，见 e5）。
- **可迁移**：一切"清理死资产"PR 的前置研究——先定代再动手，避免误删有意保留物；与"跨实例恢复铁律：读 RUNBOOK→重跑同命令"同构（历史即文档）。
- **去向**：**武器库**（c4 的方法论上层）。

### d3. 死代码定性 HEAD 对照法（区分上游真 bug 与本地注入）
- **本质**：发现可疑代码先做 HEAD 对照再定罪——工作树与 HEAD 同错=上游真 bug（值得记入勘误清单/提 PR）；仅工作树有=本地 WIP 注入（读 HEAD 版绕过，别据它写引用）；判据一条命令 `git show HEAD:<path> | grep -n <pattern>`。
- **锚证**（本仓双例对照，2026-11-21 复跑）：①`classic/forge/forge/components/watchdog/watchdog.py:60` `self.big_brain = True`——HEAD 同位置一字不差（`git show HEAD:...| grep -n "big_brain = True"` → `:60`）→ **上游真 bug**；同文件 `:34` 却有正确写法 `self.config.big_brain = False`（revert 路径）——同文件正误对照是 bug 铁证。②`creds_manager.py:98` 死副本类——HEAD 干净 → **WIP 注入**。
- **可迁移**：任何"读仓发现疑似 bug"的报告纪律——不声明 HEAD 对照结论的勘误都是嫌疑犯；与"1308 查盘验收死代理产物"同构（先验尸再定责）。
- **去向**：**武器库**（勘误产出规范）。

### d4. 数字口径现场计数纪律（引用前先重数+附方法）
- **本质**：图谱/任务书/文档的数字全是"某时刻某方法的快照"——引用任何计数前现场重跑并附方法（grep 模式/ls 范围/AST vs 正则）；同一事物多口径并存时（类定义 grep vs 注册表收集 vs 图谱节点）必须声明口径。
- **锚证**（本仓勘误表实测）：Block 数三口径——类定义 grep 546 / 注册表收集 484 / 图谱口径各异；OAuth——枚举 44 / 落地 8（`integrations/providers.py:15` 起）；compose 服务——旧文档 20 / 实测 19；跨根边——explain 01 记 183 行（其 grep 模式）/图谱净边 191/本会话 `^\s*(from forge|import forge)` 模式 197 行——**三个数都对，方法是分母**。
- **可迁移**：一切读仓写作（ONBOARDING/explain/论文引用工程数字）——与 practice-methodology"对照六查"的数字查同构；UCCL 轮 a16"头注口径污染"同病。
- **去向**：**武器库**（写作纪律，paper-writing-discipline 互引）。

## e) 反模式坑

### e1. watchdog big_brain 设错对象（上游从未生效 bug）
- **本质**：组件想切换"聪明模型"重想，却把标志写到**组件自身属性**（`self.big_brain = True`）而非配置对象（`self.config.big_brain`）——消费方 `BaseAgent.llm` property 读的是 config（`base.py:156-161`），所以 docstring 宣称的"切 SMART_LLM 重想"**从未发生过**；同文件 :34 的 revert 路径倒是写对了（`self.config.big_brain = False`），同文件正误对照坐实这是笔误不是设计。
- **锚证**：`classic/forge/forge/components/watchdog/watchdog.py:60`（错）vs `:34`（对）vs `:59`（rewind 回卷）vs `:63`（raise ComponentSystemError）；消费方 `classic/forge/forge/agent/base.py:156-161`；HEAD 同错（`git show HEAD:...watchdog.py | grep -n "big_brain = True"` → `:60`，本会话复跑）——**上游真 bug 非本地 WIP**。
- **可迁移**：一切"组件持有配置副本"的框架——写配置必须穿透到 config 对象；读此类代码时"意图注释 vs 生效路径"要分开验证（注释会说谎，d3 HEAD 对照法）。
- **去向**：**武器库**（组件框架配置穿透坑）。

### e2. WIP 注入死代码双型（双同名类+静默丢 import）
- **本质**：批量注释工具/汉化 pass 的两类静默破坏——①顶层符号成对重复：Python 后定义覆盖前者零告警，前 560 行整段变死代码（`creds_manager.py` 6 个顶层符号成对：类 `:98` 死副本/`:606` 生效、`register_creds_changed_hook :43/:562`、`_get_provider_oauth_handler :453/:839`、`create_mcp_oauth_handler :511/:879`，本会话 grep 复跑全中）；②import 块重写时静默丢行：14 个文件 import 被删但函数体仍在用（`api/rest_api.py` 丢 `import contextlib` 但 `:99/:116` 用 `@contextlib.contextmanager`——HEAD `:1` 有 import、工作树 0 命中；`executor/manager.py` 丢 `import asyncio` 但 11 处 `asyncio.` 调用、`:911-912` 直接 `asyncio.new_event_loop()`，本会话双命令复跑坐实）——这些文件 **import 即 NameError**，跑测试 collect 阶段即崩。
- **可迁移**：任何用 AI/脚本批量改注释的仓——Python 对顶层重复定义零告警是放大器；改完必须过 AST 三分终审（c3）；CI 应加 AST 级查重与 import 使用对账。
- **去向**：**skill 候选**（c3 的动机故事，进 understand 流水线"工作树安检"步）。

### e3. 跨包根三映射盲区（import 根≠目录根）
- **本质**：一个仓里 Python import 根有多个互不可见的"根"——`autogpt`→`classic/original_autogpt/autogpt/`、`forge`→`classic/forge/forge/`、`backend`→`autogpt_platform/backend/backend/`（+`autogpt_libs` 第四根）；tree-sitter/朴素字符串解析对"import forge 但当前根是 autogpt"天然失明，本仓跨根边 200 条（original→forge 净边 191 + backend→libs 9）全靠批产物补扫甄别回补。
- **锚证**：包映射定义 `classic/pyproject.toml:21-24`；跨根量实测——图谱边口径 191、raw grep 口径 197 行（`grep -rE "^\s*(from forge|import forge)" classic/original_autogpt --include="*.py" | wc -l`，本会话）；platform→classic 0 行（`grep -rE "^\s*(from (autogpt|forge)[. ]|import (autogpt|forge)[. ])" autogpt_platform/backend/backend --include="*.py" | grep -v autogpt_libs | wc -l` → 0）。
- **可迁移**：understand 流水线每个 poetry 多包仓必踩；自写依赖分析工具的第一道关——**先解析 packages 映射建根表，再做 import 归属**。
- **去向**：**skill 候选**（DISPATCH-TEMPLATE Python 特例条款）。

### e4. 假边五型谱系（字符串匹配 import 的系统性误报）
- **本质**：朴素"import 名→本地文件"匹配在真实仓的五型假边——①外部 SDK 同名自环（`from anthropic import` 误连本地 `anthropic.py`）；②`TYPE_CHECKING` 导入（运行时不存在，建实边即假）；③stdlib 同名碰撞（`forge/json/`、`forge/logging/`、`backend/util/json.py` 四处自有模块撞 stdlib）；④外部包名=本地文件名（`import gtts`、elevenlabs 同病）；⑤包 init 双重解析（`from backend.util import json` 既可指包又可指子模块）。
- **锚证**（五型全中，本会话复跑）：`classic/forge/forge/llm/providers/anthropic.py:14`+`:259`；`components/watchdog/watchdog.py:4/:11`；目录实存 `classic/forge/forge/json`、`classic/forge/forge/logging`、`autogpt_platform/backend/backend/util/json.py`（ls 复核）；`forge/speech/gtts.py:7`；`backend/util/prompt.py:10`。
- **可迁移**：一切基于 import 字符串匹配的静态分析（依赖图/迁移工具/覆盖率映射）——五关不过，产出的依赖图不可信；TYPE_CHECKING 与 externals 同名是最高频两型。
- **去向**：**skill 候选**（与 e3 合并进流水线资产；与 UCCL e1 C/C++ 盲区清单并列为"tree-sitter 盲区"系列 Python 版）。

### e5. 僵尸代码三型（在树不在码）
- **本质**：三种"文件在目录里、代码不在运行时"的僵尸形态——①**整文件注释**：twitter DM 两文件非注释非空行数为 0（`grep -vE "^\s*#|^\s*$" | wc -l` → 0/0，本会话复跑），头注挂着 "Todo: Add new Type support"（`direct_message_lookup.py:1`），禁用原因是 DM API 需 Pro/Enterprise；②**死模板拖活依赖**：forge 下 6 个 .j2 模板全仓 py 零引用（grep 复跑 0），但 `classic/pyproject.toml:100` 的 `jinja2 = "^3.1.2"` 依赖仍在装；③**构建残件**：`classic/forge/Dockerfile:23` COPY 不存在的 `classic/forge/pyproject.toml`（ls 复核无此文件，真身在上层 `classic/pyproject.toml`）+`:40` CMD 指向不存在路径——两次触及两次必炸的历史遗物。
- **可迁移**：读仓时"目录里有的≠活代码"——grep 消费方、查构建矩阵、验依赖使用，三步定性后才可引用；清理 PR 要单独开并注明动机（上游已知状态）。
- **去向**：**武器库**（僵尸定性三步法）。

### e6. 命名漂移与语义错位双例（名字会说谎）
- **本质**：两型"名字与语义脱钩"——①**常量名漂移**：`GPT_3_MODEL = OpenAIModelName.GPT4_O_MINI`（`classic/original_autogpt/autogpt/app/config.py:35-36`，:34 的 `GPT_4_MODEL = GPT4_O` 同文件）——名叫 GPT_3 的常量实际指向 gpt-4o-mini，引用模型默认值必须看现场值不能信常量名；②**async 壳同步芯**：`check_rate_limit` 是 `async def`（`autogpt_libs/autogpt_libs/rate_limit/limiter.py:60`）却用同步 `redis.Redis` 客户端与同步 `pipe.execute()`（`:92`）——异步外壳里的阻塞调用，高并发卡事件循环，正确姿势 `redis.asyncio`；同病家族：快照 `sub` 前缀双语义（`sub`=WS 订阅响应 vs `sub_success`/`sub_pagination`=商店提审，靠消费文件分辨，`ws_api_test.py:118` vs `store/routes_test.py:577/:605`）。
- **可迁移**：读一切高演化仓的名词纪律——常量名/函数签名/文件前缀都只是线索不是事实；引用前 grep 现场值与消费方。
- **去向**：**纯认知**（+UCCL e11 注释-代码漂移家族互引）。

## 去向汇总（终版）

| 去向 | 条目 |
|---|---|
| skill 候选 | a1（agent 组件系统范式，含 a2）、a6（子代理资源预算三件套）、c3（AST 级 WIP 终审三分法，e2 是其动机故事）、e3（跨包根三映射盲区）、e4（假边五型谱系） |
| 武器库 | a2、a3、a4、a5、b3、b4、c1、c2、c4、d1、d2、d3、d4、e1、e5 |
| 纯认知 | b1、b2、b5、e6 |

> 终版 **25 条**（a=6 / b=5 / c=4 / d=4 / e=6）。全部行号锚 2026-11-21 用 grep -n / sed -n / git show 现场复核（涉 WIP 的锚注明 HEAD 对照口径）；计数数字（161/9674+/3794−、197/191/200、138/23/14、57/13、6/0）全部本会话复跑。

