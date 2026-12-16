# hermes-agent 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（4329n/7720e/16 层/15 步@69b74c1）+ ONBOARDING 51 锚 + explain 12 篇 468 锚。
> **锚证纪律**：全部行号 2026-11-19 现场 `grep -n`/`sed -n`/`awk NR`/AST 脚本重核，数字口径现场计数不沿用旧口径（与 ONBOARDING/explain 不一致处以现场为准，见 e5 勘误注）。

## a) 工程模式

### a1. 懒发现注册表 + last-writer-wins 用户覆盖
- **本质**：注册表不预先扫描——首次 `get_provider_profile()` 才触发发现，按"内置插件 → 用户插件 → legacy 单文件"三步导入，后写的同名注册覆盖先写的，用户无需改仓就能换掉任何内置供应商。
- **锚证**：`providers/__init__.py:140` `_discover_providers()`；`:14` 与 `:164-165` 两处注释明写 "plugins override bundled plugins on name collision (last-writer-wins)"；`:157-166` 用户目录 `$HERMES_HOME/plugins/model-providers/` 覆盖语义。
- **可迁移**：任何插件化系统（工具注册/模型供应商/主题系统）——"用户目录覆盖内置"零配置实现，比 overlay FS 轻一个量级。
- **去向**：**skill 候选**（插件化平台配方核心件）。

### a2. `_ra()` 两行回环：解循环导入且兼容测试 patch
- **本质**：从巨型类抽方法到独立模块时，函数体内 `import run_agent; return run_agent`——运行期才解析父模块，既解开 A↔B 循环依赖，又让 `tests` 里 `patch("run_agent._set_interrupt")` 继续生效（patch 打在模块属性上，回环引用永远读到最新值）。
- **锚证**：`agent/tool_executor.py:59-63` `def _ra(): """Lazy reference to run_agent so patches like run_agent._set_interrupt work."""`；模块头 docstring `:1-10` 明说 "tests that patch run_agent._set_interrupt are honored because the extracted functions reach back through the run_agent module via _ra()"；同模式三处复现：`agent/conversation_loop.py:120`、`agent/chat_completion_helpers.py:68`。
- **可迁移**：一切"巨石模块拆分但测试用模块属性 patch"的 Python 重构——回环引用是保 patch 兼容的标准姿势。
- **去向**：**武器库**（Python 巨石拆分配方）。

### a3. 402 自动降级链 + "recently-402'd" 不健康缓存
- **本质**：辅助任务（压缩/标题/搜索/视觉）共用一条多 provider 降级链（主 provider→OpenRouter→Nous Portal→custom→原生 Anthropic→api-key 家族）；任何调用者观察到付款错误就把该 provider 标记不健康 10 分钟，长会话不再每个辅助调用都烧一次 doomed 402 RTT。
- **锚证**：`agent/auxiliary_client.py:2120` "recently 402'd" 注释块（"On a long Discord/LCM session that adds up to dozens of doomed 402s"）；`:2140` `_AUX_UNHEALTHY_TTL_SECONDS = 600`；`:2227` `_is_payment_error()`；`:2240` `if status == 402: return True`；`:2243-2232` 关键词全家桶（"credits"/"insufficient funds"/"can only afford"/"billing"——OpenRouter 把 402 包进 429 也要识别）；头部 docstring `:1-21` 链序。
- **可迁移**：任何多供应商 LLM 应用的容错骨架——**失败模式要按语义归类（付款耗尽）而不是按 HTTP 码归类**，且失败信息要有 TTL 缓存。
- **去向**：**skill 候选**（LLM 降级链配方）。

### a4. 401 OAuth 四步恢复 + needs_reauth 防幻觉
- **本质**：MCP 工具调用 401 时走结构化恢复（①盘上 token 变了吗→②SDK 能原地刷新吗→③...→④无路可走），四步全败才返回 `needs_reauth: True` 给模型——让模型停止幻觉"手动刷新"动作；并发多调用同 token 401 时 thundering-herd 保护只触发一次恢复。
- **锚证**：`tools/mcp_oauth_manager.py:506` `async def handle_401`；`:520-521` Thundering-herd 去重（"if N concurrent tool calls hit 401... only one recovery attempt fires"）；Step1 `:539-540` `invalidate_if_disk_changed`（捡外部刷新）；Step2 `:548` `can_refresh_token`；`tools/mcp_tool.py:2059` `"needs_reauth": True`；docstring "so it stops hallucinating manual refresh attempts"。
- **可迁移**：一切 OAuth/token 型集成（MCP 服务器/API 网关/CLI 工具）——**恢复阶梯+终态信号**比无限重试或直接报错都好：终态错误信息是写给 LLM 看的，要能终止其幻觉行为。
- **去向**：**skill 候选**（与 a3 合并成 LLM 容错骨架两件套）。

### a5. spawn-per-call + session snapshot（进程快照持久化执行环境）
- **本质**：每条命令都 spawn 全新 bash 进程（无状态残留、崩溃隔离），但用一次 login shell 把 `export -p`+`declare -f`+`alias -p` 灌进快照文件，每条命令前 source 快照——env 变量与函数定义跨调用存活而进程不存活；cd 失败用 `exit 126` 显式标记而非在错误目录继续执行。
- **锚证**：`tools/environments/local.py:1` 模块 docstring "Local execution environment — spawn-per-call with session snapshot"；`:416-417` "Spawn-per-call: every execute() spawns a fresh bash process. Session snapshot preserves env vars across calls."；`:351` init_session 登录 shell 采样（nvm/asdf/pyenv 落进 PATH，`:480-483`）；`tools/environments/base.py:446` `parts.append(f"builtin cd -- {quoted_cwd} || exit 126")`（**勘误：explain/10 记作 local.py L426，实为 base.py:446**）。
- **可迁移**：agent 沙箱/REPL/远程执行器设计——"进程一次性+状态文件快照"是常驻 shell 与无状态 exec 之间的第三条路，天然规避僵尸进程与 env 漂移。
- **去向**：**武器库**（agent 执行环境设计范式）。

### a6. s6 exit-125 永久失败协议 + 0 字节依赖标记
- **本质**：容器里"声明了但条件性不跑"的服务：run 脚本干净 exit 0 + finish 脚本 exit 125（s6-supervise 的"永久失败勿重启"标记）——s6-svstat 如实报告 down，比 `exec sleep infinity` 占位诚实，比动态增删服务目录简单；依赖声明用 0 字节文件（文件名即依赖，内容无用）。
- **锚证**：`docker/s6-rc.d/dashboard/run:9-20`（HERMES_DASHBOARD 非真值 exit 0，注释引用 PR #30136 review item I3）；`dashboard/finish:19-29`（启用时 exit 0 放行重启/禁用时 exit 125 钉死）；`ls -la` 现场实证 `main-hermes/dependencies.d/base` 与 `dashboard/dependencies.d/base` 均 **0 字节**。
- **可迁移**：s6/runit/supervisord 类进程监督树的"合法不运行"表达——退出码当协议用，一个码省掉一套动态服务管理。
- **去向**：**武器库**（容器进程监督条目；与 a5 的 exit 126 同族：**退出码语义化**）。

### a7. mtime 信任信号（prompt-injection 的会话级防御）
- **本质**：判断"文件是 agent 刚产出的交付物还是注入路径指向的宿主机存量文件"——只看 mtime 是否在窗口内：agent 发送产物的间隔是秒级，注入路径（/etc/passwd、~/.ssh/id_rsa）的 mtime 是天/月级。
- **锚证**：`gateway/platforms/base.py:968-981` `_file_is_recently_produced()`，docstring 明写 "agents almost always produce delivery artifacts within seconds of asking to send them, while prompt-injection paths... have mtimes measured in days or months"。
- **可迁移**：一切消息平台 agent 的文件外发闸门——不依赖内容审查的时间侧信道，成本为零。
- **去向**：**武器库**（agent 安全清单条目）。

## b) 领域心智模型

### b1. 自我改进 agent 平台组成学（五带分层）
- **本质**：本地 agent 平台=引擎带（会话循环+提示词组装）→数据面带（provider 传输×四协议+上下文记忆压缩）→工具带（registry+MCP+执行环境+浏览器）→服务与生态带（gateway 网关+插件四大家族+CLI 运维面）——引擎把模型调用委托传输、工具执行委托工具带、常驻多平台委托网关，插件全部经注册表契约装配。
- **锚证**：图谱 16 层五带（L01-L02 交付/L03 引擎/L04-L05 数据面/L06-L07 工具/L08-L16 服务生态）；`run_agent.py:327` `class AIAgent`（4072 行巨型类本体）；`agent/transports/__init__.py:21` `register_transport()` 四协议自注册环（chat_completions/anthropic/bedrock/codex 各占一 api_mode）；`tools/registry.py:151` ToolRegistry；`gateway/run.py:18417` `start_gateway()`。
- **可迁移**：评估/设计任何 agent 框架的第一张地图——先找"引擎-传输-工具-网关-插件"五个委托点，改任何模块前先确认在契约哪一侧。
- **去向**：**纯认知**（agent 平台 anatomy，与 deepseek-agent-design skill 互证：hermes 是"委托式单体"，dsh 是"Router-Worker 分离式"，两极对照）。

### b2. registry 自动发现契约 + kind 五分法路由
- **本质**：每个工具文件在模块级调 `register()` 声明 schema/handler/toolset，零中央清单；插件按 kind 五值走不同加载策略——standalone（import 执行）/backend（bundled 自动加载）/exclusive（只登记不 import，等 config 激活）/platform/model-provider（各走专属发现）；漏写 kind 时 8KB 源码前缀文本扫描自动纠偏。
- **锚证**：`tools/registry.py:151` ToolRegistry + `:234` register()；头注释 `:1-13` 环形 import 安全链（registry←tools/*.py←model_tools.py←run_agent/cli）；`hermes_cli/plugins.py:230` `_VALID_PLUGIN_KINDS = {"standalone","backend","exclusive","platform","model-provider"}`；`:1317-1335` 8KB 扫描升格（含 "register_memory_provider" 字样→exclusive）；`:1336-1347` 含 "register_provider"+"ProviderProfile"→model-provider。
- **可迁移**：插件系统加载策略设计——**kind 分岔的本质是"谁负责 import"**（通用扫描器/类目专属发现/配置键激活），文本扫描纠偏优于报错是宽容设计的一课。
- **去向**：**纯认知**（插件契约设计判断力）。

### b3. exclusive 类目双专属通道（memory 单活 + 只登记不加载）
- **本质**：memory 类目同一时刻只允许一家供应商存活（互斥语义），通用扫描器对 exclusive 插件**只登记 manifest 不 import 模块**——因为类目有自己的发现系统按 `memory.provider` config key 激活；model-provider 同理不 import（二次 import 会造出两个 ProviderProfile 实例、破坏 last-writer-wins 覆盖语义）。
- **锚证**：`plugins/memory/__init__.py:12-13` "Only ONE provider can be active at a time, selected via memory.provider in config.yaml"；`hermes_cli/plugins.py:1143-1150` 注释明写 "do not import the module — a second import would create two ProviderProfile instances and break the 'last writer wins' override semantics"；`agent/agent_init.py:1094` 起惰性加载走 memory 专属通道。
- **可迁移**：多实现单激活类目（存储引擎/渲染器/日志后端）——**通用扫描器与类目专属发现器的管辖权划分**，以及"登记"与"加载"分离为什么必要。
- **去向**：**纯认知**。

### b4. 洋葱管线移植（yuanbao 18 中间件 + OpenClaw 血统自认）
- **本质**：平台适配器入站处理是洋葱模型中间件管线（对标 Express/Koa），命名中间件+条件守卫（when）+动态插拔（use_before/use_after/remove）；腾讯元宝适配器把管线用到极致——18 个中间件类从 protobuf 解码逐层处理到分发。
- **锚证**：`gateway/platforms/yuanbao.py:971-977` InboundPipeline docstring **自认移植**："Inspired by OpenClaw's MessagePipeline (extensions/yuanbao/src/business/pipeline/engine.ts). Supports named middlewares, conditional guards (when), and use_before/use_after/remove"（**勘误：ONBOARDING 记作 base.py:972，InboundPipeline 类实定义在 yuanbao.py:971，base.py 只有 :944 InboundMiddleware(ABC) 与 :1549 BasePlatformAdapter**）；18 中间件抽验 6/6 命中：Decode `:1065`、RecallGuard `:1254`、SkipSelf `:1463`、QuoteContext `:2175`、MediaResolve `:2228`、Dispatch `:2501`。
- **可迁移**：消息平台适配器的标准形态——中间件栈让"防自环/去重/权限/群聊归属"这类横切关注点各自成层；**开源血统自认注释是跨仓技术迁徙的活标本**（OpenClaw→hermes）。
- **去向**：**纯认知**（+mcp-builder/agent-development skill 交叉）。

## c) 工具配方

### c1. Python AST 全深度 import 重扫（延迟 import 补盲）
- **本质**：`ast.walk` 遍历所有 FunctionDef/AsyncFunctionDef 收集函数体内 import——单遍脚本同时统计"顶层 vs 函数级出现次数 vs 函数级唯一目标"，把巨型分发中枢的真实依赖面从静态头 15 条还原到 300+ 条。
- **锚证**（2026-11-19 现场 AST 计数）：`tools/mcp_tool.py` 顶层 15 条**全部 stdlib**（项目内 0 条），函数级项目内唯一目标 13 个；`gateway/run.py` 顶层 35 / 函数级出现 334 次（唯一项目内目标 100）；`hermes_cli/main.py` 顶层 15 / 函数级 321 次；`cli.py` 顶层 51 / 函数级 308 次；`tui_gateway/server.py` 顶层 21 / 函数级 160 次；`run_agent.py` 顶层 55 / 函数级 100 次。
- **可迁移**：understand 流水线 Python 仓派发模板必备步；任何依赖分析/死代码扫描/IPO 优化的前置——**读巨型模块先跑 AST 函数级清单，别信文件头**。
- **去向**：**skill 候选**（流水线资产，配方即上面一行 AST 描述）。

### c2. manifest 消费方定向 + 注释背书法
- **本质**：插件 manifest 是"半机器半文档"契约——字段分三类：机器消费的（requires_env→插件体检）、向导消费的（pip_dependencies→setup 向导）、纯给人看的（provides_web_providers 全仓 Python 零消费者）；kind 的行为契约不在代码而在 dataclass 字段注释块里，改 kind 语义必须同步改注释（那是全组理解 kind 的唯一权威文本）。
- **锚证**：`hermes_cli/plugins.py:249-266` kind 四段语义注释；`hermes_cli/plugins_cmd.py:215` `_missing_requires_env_names()` 读 requires_env；`hermes_cli/memory_setup.py:73` 读 pip_dependencies；`plugins/web/tavily/plugin.yaml:6` provides_web_providers（grep 全仓 Python 消费=0 处现场实证）。
- **可迁移**：设计任何 manifest/plugin.yaml 时的字段分类法——**每个字段写明谁消费**，否则半年后没人知道它是机器读的还是装饰。
- **去向**：**武器库**（插件契约设计条目）。

### c3. 巨型文件代表节点收口法（图谱budget 分配）
- **本质**：4072 行的 AIAgent 类在知识图谱里收口为 1 个 class 节点，summary 承载全量口径（"193 方法/4072 行：会话循环、工具执行、流式处理、压缩、凭证池…"）——巨型文件只建 file+顶层类+3-4 个代表函数节点，方法级细节沉进 summary，图谱预算留给真实结构。
- **锚证**：图谱 `run_agent.py` 全量节点现场枚举=**7 个**（file:run_agent.py、class AIAgent、class _StreamErrorEvent、function _routermint_headers/_pool_may_recover_from_rate_limit/_qwen_portal_headers/main），4616 行文件对 7 节点；对照 cli.py 80 节点/gateway/run.py 41/mcp_tool 28。
- **可迁移**：understand 流水线大文件批派发的分片策略；一切有 token 预算的代码摘要场景——**代表节点+全量口径 summary** 比逐方法建节点省一个量级且不丢信息定位能力。
- **去向**：**skill 候选**（流水线资产）。

## d) 方法论

### d1. 模块级副作用改显式调用（#16856 防 120s 冻结）
- **本质**：MCP 发现原来是 import 时的模块级副作用，而 gateway 在 asyncio 事件循环内惰性 import 该模块——慢 MCP 服务器把 `future.result(timeout=120)` 的阻塞等待直接冻进事件循环，Discord/Telegram 心跳停 120s；修法=副作用撤出模块级，每个入口点在**自己的启动阶段**用适合自己的方式显式发现（gateway 用 run_in_executor、CLI/TUI 无循环直接 inline、ACP 用 to_thread）。
- **锚证**：`model_tools.py:182-193` 注释块完整记录事故与四入口各自方案（引用 #16856）；`gateway/run.py:18784-18789` `await _loop.run_in_executor(None, discover_mcp_tools)`；同注释散布 `hermes_cli/main.py:11139`、`tui_gateway/entry.py:194`、`acp_adapter/entry.py:248`。
- **可迁移**：一切 asyncio 服务的惰性 import 审计——**模块级副作用 × 事件循环内 import = 冻结炸弹**；每个入口点按"有没有循环"选同步/线程池/executor 三态。
- **去向**：**skill 候选**（asyncio 工程红线条目）。

### d2. 弃用留壳 + 隐藏逃生舱（防双 dispatcher 竞速）
- **本质**：命令弃用不删除——保留 stub 让 systemd 单元/脚本里的旧命令拿到清晰迁移提示而非 "no such command"；`--force` 逃生舱故意不写进 `--help`，防止用户随手发现又把旧 daemon 跑起来——两个 dispatcher 打同一个 SQLite 会竞速。
- **锚证**：`hermes_cli/kanban.py:2196` `def _cmd_daemon` docstring："Left in as a stub so users with the old command in scripts/systemd units get a clear migration message"；"Undocumented in `--help` so nobody discovers it casually — intentional"；"nobody accidentally keeps running two dispatchers against the same kanban.db"。
- **可迁移**：一切 CLI/服务命令的弃用周期管理——**留壳迁移提示+隐藏逃生舱+竞态说明**三件套，比直接删命令或永久保留都好。
- **去向**：**武器库**（API/命令弃用配方）。

### d3. HallucinatedCardsError：持久层自防 LLM 捏造
- **本质**：kanban worker（LLM agent）complete_task 时声称"我创建了卡 X"——持久层在写入事务**前**核验 created_cards 每个 id 是否存在且确由该 worker 创建，幻影卡直接抛 HallucinatedCardsError 阻断完成，且在独立小事务里落审计事件；异常刻意继承 ValueError 让既有工具错误处理链当"可恢复用户错误"消化；另有一级 advisory 扫描（summary/result 里的散文引用 t_xxx 不解析只记录不阻断）。
- **锚证**：`hermes_cli/kanban_db.py:3058` class 定义（"Kept as ValueError subclass so existing tool-error handlers treat it as a recoverable user error"）；`:3098-3100` "Gate: verify created_cards BEFORE the main write txn... emit it in a tiny dedicated txn, then raise"；`:3121` `completion_blocked_hallucination` 审计事件；`:3139` raise；`:3103-3105` advisory 二级扫描（suspected_hallucinated_references，"This pass is advisory and never blocks"）；消费侧 `tools/kanban_tools.py:479`。
- **可迁移**：一切"LLM agent 写数据库"场景——**硬阻断（声称的产出核验）+软告警（散文引用扫描）双级**，审计事件让被拒的捏造可追溯；这是 agent 数据面防幻觉的持久层范式。
- **去向**：**skill 候选**（LLM agent 数据库写防捏造配方，独特且完整）。

### d4. 请求-响应两侧协同的 provider 兼容修复（DeepSeek V4 案例）
- **本质**：一个 provider 的怪癖（V4 Pro 拒绝空 reasoning_content）要在请求构造侧与响应回放侧同时修：发请求时空串替成单空格（不泄漏伪造推理链），历史消息回放时把 reasoning 字段提升为 reasoning_content 并垫空格；配 model_metadata 侧的 1M 窗口+旧名映射、auxiliary 侧的 text-only 视觉旁路——**兼容修复是散弹枪不是点射**，同一个 provider 怪癖会打在四个文件。
- **锚证**：`agent/agent_runtime_helpers.py:1959`（"DeepSeek V4 Pro rejects empty-string reasoning_content"）+ `:1984`（"Space (not "") because DeepSeek V4..."）；`agent/chat_completion_helpers.py:893-896`（"V4 Pro tightened validation and rejects empty string... A space satisfies non-empty checks everywhere without leaking fabricated reasoning"）；`agent/model_metadata.py:183-190`（V4 家族 1M 窗口、deepseek-chat/reasoner 服务端映射到 v4-flash 双模式）；`agent/auxiliary_client.py:3974-3984`（text-only 主模型跳过、落聚合器链，引用 #31179 cryptic error 预防）。
- **可迁移**：接入任何新 provider 时的修复面清单——请求构造/响应解析/元数据/降级链四侧排查，单侧修复=半修复。
- **去向**：**武器库**（provider 适配 checklist）。

## e) 反模式坑

### e1. scanner 深盲区：延迟 import 让静态依赖严重失真
- **本质**：静态扫描只看文件头——而本仓巨型分发中枢把项目内依赖全部下沉函数级，头部只见 stdlib；mcp_tool 顶层项目内 import 为 **0 条**（纯分发中枢极端形态），gateway/run.py 函数级项目内目标 100 个（334 次出现）全部对静态分析隐身。
- **锚证**（现场 AST，同 c1）：mcp_tool 顶层 15 条全 stdlib；gateway/run.py 顶层 35/函数级 334 次；hermes_cli/main.py 321 次、cli.py 308 次、tui_gateway/server.py 160 次函数级。
- **可迁移**：读任何 Python 巨型模块/import 分析/code review——文件头 import 块严重低估真实依赖面；understand 流水线 Python 仓必须跑 c1 配方补盲。
- **去向**：**纯认知**（+c1 skill 候选的动机面）。

### e2. CWD 语义按后端分裂 + 容器静默降级
- **本质**：同一个 TERMINAL_CWD 变量七后端三套语义：local=宿主 os.getcwd()、ssh=~、容器后端=/root；容器后端对宿主路径（/Users//home//C:\）与相对路径**静默忽略**打 INFO 日志换默认值，除非显式开 TERMINAL_DOCKER_MOUNT_CWD_TO_WORKSPACE 重映射到 /workspace。
- **锚证**：`tools/terminal_tool.py:1028-1033` 三分支默认（local `default_cwd = os.getcwd()` / ssh `"~"` / else `"/root"`）；`:1058` `logger.info("Ignoring TERMINAL_CWD=%r for %s backend (host/relative path won't work in sandbox)...")`；`:1049-1056` mount_docker_cwd 重映射分支。
- **可迁移**：排查"容器里找不到文件"类问题的第一反应——**同配置名跨后端语义分裂+静默降级**是多后端系统的通病；设计侧教训=降级必须打日志并给显式逃生舱。
- **去向**：**纯认知**。

### e3. 文档状态标签滞后（Draft vs 已实现）
- **本质**：spec 文档头部自称 "Status: Draft (no code changes yet)"，但所指代码 snapshot/checkpoint 全套早已落地——评论文档先对代码，别信状态标签。
- **锚证**：`plugins/hermes-achievements/docs/achievements-performance-spec.md` 头部（现场 head -8 实证 "Status: Draft (no code changes yet)"）vs `plugins/hermes-achievements/dashboard/plugin_api.py:149-150` `snapshot_path()`/`:153-154` `checkpoint_path()`/`:183/:196` load/save_snapshot 已实现。
- **可迁移**：读任何 fast-moving 仓的 spec/plan 文档——状态字段是写作时刻的快照，永远滞后于代码。
- **去向**：**纯认知**（与 UCCL e3/e11 注释-代码漂移家族同族，本条是其"文档状态"变体）。

### e4. allowlist 空名单=拒绝一切（语义三分陷阱）
- **本质**：`["*"]`=放行全部；缺省/非列表=(None) 不设限；**空列表或仅含无效项=frozenset() 且 allow_any=False=拒绝一切**——"漏写"与"写空"语义相反；且无 config 时 trust policy 默认 default-deny。
- **锚证**：`agent/plugin_llm.py:183` `_coerce_allowlist()` docstring 三分语义；`:197` `return frozenset(), allow_any`（空集+False 路径）；`:202` `_resolve_trust_policy`（"Missing config → fully restrictive policy (default deny on every override)"）。
- **可迁移**：一切安全配置的 coerce 设计——三态语义必须在 docstring 写明并用测试钉死；用户视角"我没配"和"我配了空"是两个意图，系统不能替用户合并。
- **去向**：**武器库**（配置语义设计清单条目）。

### e5. 命名混用 + 计数口径漂移（文档数字必须现场重数）
- **本质**：同仓插件目录命名两制并存（连字符目录 disk-cleanup/hermes-achievements/security-guidance/example-dashboard vs 下划线目录 image_gen/video_gen/google_meet/teams_pipeline）；文档计数口径（README "Six terminal backends" 实为七模块、旧产物"87 RPC"）与现场 grep 全部有偏差。
- **锚证**（现场计数 2026-11-19）：`ls plugins/` 混用实证；`grep -c "@method(" tui_gateway/server.py` = **70**；`grep -c "^function " scripts/install.ps1` = **48**；`grep -l BasePlatformAdapter gateway/platforms/*.py | wc -l` = 20（含 base.py 自身定义，继承者 **19**）；tools/environments/ 七后端文件；explain/10 的 exit 126 锚错文件（记 local.py L426，实为 base.py:446）。
- **可迁移**：引用任何仓的数字前现场重数（grep -c 现场口径）；目录命名混用提示**路径匹配要用两套通配或先 ls 实名**。
- **去向**：**纯认知**（口径纪律：数字归属先问现场口径——与 AI-Trader 轮"任务书引用数字前先问全量口径"第 3 次实证互证）。

---

## 去向汇总

| 去向 | 条目 |
|---|---|
| skill 候选 | a1（插件化覆盖）、a3+a4（LLM 容错两件套）、c1（AST import 重扫）、c3（巨型文件收口）、d1（asyncio 冻结红线）、d3（持久层防捏造） |
| 武器库 | a2、a5、a6、a7、c2、d2、d4、e4 |
| 纯认知 | b1、b2、b3、b4、e1、e2、e3、e5 |

> 终版 **23 条**（a7/b4/c3/d4/e5）。锚证全部 2026-11-19 现场重核；ONBOARDING/explain 三处锚偏差已勘误（InboundPipeline 定义位置、exit 126 所在文件、RPC 计数口径）。
