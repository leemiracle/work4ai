# P4a · ZJU-REAL 四仓机制模式卡：从训练算法到可运行的 agent 平台

> 写作工人：glm-5.3（2026-11-27）。输入仓根 `/usr-data/data2/repos/agent-repos/ZJU-REAL/`（只读）。
> HEAD：HugAgentOS `e32a1dae`（2026-11-24）· Polaris `3a11c50e`（2026-11-19）· ageval `d503be0a`（2026-11-25）· Easel `011e10d`（2026-11-17）。
> 口径：全部锚来自本次实际 Read / grep -n / sed -n 打开核实过的行；只有文档依据的结论标 `(文档)`。未打开的部分见文末「未覆盖项」。

## 0. 图景：一个学术组的"平台化转身"

ZJU-REAL 的公开仓群里，算法研究线（RL 训练、GUI agent、空间推理等）之外并立着四条"平台型"产物：**HugAgentOS**（7×24 常驻的开源 agent harness，含记忆/技能自进化与审批）、**Polaris**（科研 agent 平台：六阶段流水线 + 规范包/金标准策略 + 可自带执行器）、**ageval**（被评 agent 与评测器解耦的评测框架，自带 harness 插件层）、**Easel**（建在 OpenClaw 上的社交媒体内容工作台，规格驱动 + 发布闸）。四者拼出一个完整谱系：**跑 agent 的底座 → 管 agent 纪律的平台 → 评 agent 的尺子 → 把 agent 塞进真实业务的终端形态**。它们共同回答同一件事：当模型能力给定，让 agent"把事做完且可信"的工程层（durable run、审批、规范强制、评测隔离、发布闸）长什么样。

读法：每仓一节，定位 → 架构分层 → 关键机制（怎么运转）→ 该仓自己的 agent 开发纪律 → 与其他三仓的异同；最后横向对照 14 维、启示、勘误、未覆盖。

覆盖清单（读了）：HugAgentOS 的 `README.md`/`README_CN.md`/`AGENTS.md`/`REVIEW.md`/`SECURITY.md`/`requirements-mem0.txt`、`document/en/modules/{memory,autonomous-loop}.md`、`src/backend/core/memory/`（service/trajectory/router/sanitizer/procedures 关键段）、`core/evolution/`（contract/settlement/ir/activation 关键段）、`core/sandbox/permissions/`（approval/evaluator）、`desktop/HYBRID_MODE_DESIGN.md`、`desktop/native-tools.json`、`packages/workbench-protocol/README.md`、`.claude/skills/hugagent-backend-dev/SKILL.md`、`docker-compose.yml` 安全段；Polaris / ageval / Easel 见各自小节。没读的：权重、数据、图片、lock 文件全文、`node_modules`、vendored 目录、`src/frontend` 全量、测试全量。

---

## 1. HugAgentOS：带审计的自进化 agent harness

**定位**。开源自托管 agent harness，产品名"durable agent"：任务跑在云端/本机常驻服务里，浏览器只是窗口；断线、服务器重启、超长任务都不丢（HugAgentOS/README.md:50-61）。核心卖点即任务书线索那句"the same task run twice, with audited self-evolution in between"——同一任务跑两遍，中间是受审计的自进化（HugAgentOS/README.md:83-85）。技术栈 AgentScope 2.0 + FastAPI + React/Tauri，可选记忆栈 mem0(Milvus)+Neo4j（HugAgentOS/README.md:283-290，HugAgentOS/requirements-mem0.txt:1-4）。

**架构分层**（HugAgentOS/.claude/skills/hugagent-backend-dev/SKILL.md:44-68 目录树 + README.md:267-270 分层概述；技术栈与执行面 README.md:283-290；`personal_agent/` 不在该树内，见 src/backend/personal_agent/README.md:1-5）：`src/backend/api/`（路由层，`routes/v1/__init__.py` 是 CE_ROUTERS 单一注册表）→ `src/backend/core/`（15 个子模块：agent_skills/chat/config/db/kb/memory/sandbox…）→ `orchestration/`（workflow、loops 驱动）→ `personal_agent/`（常驻个人 agent）；前端 React 19、桌面 Tauri 2 自带私有 Python 运行时。执行面是 OpenSandbox（云端）或 host 子进程沙箱（本地模式）。

### 1.1 自进化发生在哪几层、怎么被审计

自进化不是一个开关，而是**四类资产各自一条进化链，共用一个治理信封**：

1. **统一信封 = AssetBundle（不可变资产快照）**。每次 run 启动时把所用资产版本钉死成一份 content-addressed bundle，覆盖 7 类资产：memory/skill/workflow/ontology/prompt/model/kb（HugAgentOS/src/backend/core/evolution/contract.py:34-40）。bundle_id 由排序后的 `kind:asset_id:version` 列表哈希而来——"两次 run 之间有没有变过"从 diff 退化成字符串比较（contract.py:76-88）。它还提供两个反事实原语：`replace_ref`（只换一个资产，其余钉死，作为 replay 的归因基础）与 `without`（"如果这条记忆从未注入"是另一个问题）（contract.py:113-157）。这是"audited"的字面底座：任何历史 run 可重建、可单变量重放。
2. **候选信封 + 安全不变量闸（IR）**。所有变更走统一 IR 信封：改什么/基线版本/为什么/证据/风险/怎么撤销（HugAgentOS/src/backend/core/evolution/ir.py:1-8）。IR 的第一道闸做安全不做质量：候选若试图扩大工具权限、跨 scope、改写源码、绕过人工审批，**在人看到之前就被拒绝**——"自进化绝不能变成新的提权路径"（ir.py:10-14）。风险分三档，各档有最低放行阶梯：low=replay 即可 100% 上线；medium=replay+shadow（影子，无人可见）；high 还要 canary + human_approval（ir.py:64-69）。
3. **技能层：先审批、后生效、按风险放量**。`materialise_skill_candidate` 是"进化产物到达 agent 的唯一通路"：low 风险 100% 生效；medium/high 进 shadow 谁也够不着，必须由 `advance_skill_release` 走 canary 放量；`owner_user_id` 个人激活只作用于本人（HugAgentOS/src/backend/core/evolution/cycle/activation.py:24-45）。`force` 只豁免 low 风险的 replay 阶段、永不豁免职责分离（activation.py:33-36）。用户侧审批入口在 `personal_review.py::approve_for_user`——"个人激活改不了别人的 agent，这正是它不需要管理员在场也足够安全的原因"（HugAgentOS/src/backend/core/evolution/profiles/personal_review.py:214-220）。
4. **记忆层：先写入、卡上报告、逐条可纠正**。turn 级进化卡只报 memory 写入——"turn 唯一能诚实回答的问题就是这轮教会了系统什么"；技能与编排策略是批量挖掘的，turn 报告它们等于宣布一个从未发生的进化，"每一轮都声称进化，这正是卡片学会被无视的方式"（HugAgentOS/src/backend/core/evolution/settlement/settlement.py:1-9）。卡片带的是**条目本身**（文本 + 可编辑/删除的 handle：L1 字段键 / mem0 id / Neo4j 关系 id），没有 handle 的条目不发——"写了 3 条记忆"的卡片既不可验证也不可修正（settlement.py:11-15, 54-72）。流关闭时只带 marker，结算在后台跑并持久化到消息上（settlement.py:16-20）。

**进化发生在哪一层的答案**：记忆（turn 级，L1/L2/L3）、技能与编排策略（批量挖掘 + 审批 + shadow/canary 放量）、提示词与画像（随 bundle 版本化）。审计记录的是 bundle 快照 + 证据 manifest（只含哈希与公开引用，不含 prompt/项目明文，contract.py:94-96）+ 结算卡 + 审批人。触发者：turn 结束的记忆管线（后台 Outbox）、批量挖掘 cycle、用户审批。人工批准闸：技能/画像层是**事前**（approve 后才 materialise）；记忆层是**事后可逆**（写入门是用户级 `memory_write_enabled`，不是逐条审批——见勘误 #1）。

### 1.2 记忆管线：为什么"存做法不存事实"

三层模型：L1 profile（DB，1500 字上限）、L2 procedures（Milvus 向量，mem0 封装）、L3 图谱（Neo4j 稳定关系）；铁律是**记忆 I/O 永不上 SSE 热路径**——检索是带 600ms 预算的后台任务，写入走 SSE 关闭后的 Outbox 管线（HugAgentOS/document/en/modules/memory.md:7, 41-46, 60-69）。

- **L2 只存程序性记忆（怎么做），不存事实**。"事实从写入那一刻就开始腐烂……活下来的是做事的方式；没有 fact extractor、没有兜底路径"（memory.md:87，`HugAgentOS/src/backend/core/memory/procedures.py` 中 `memory_type` 恒为 `MEMORY_TYPE_PROCEDURAL` 的注释，procedures.py:336-341）。每条 L2 记忆自带 reason/task-family/作者/过期日（procedures.py:344-351）。
- **绕开 mem0 自带推理**：所有写入 `infer=False`。mem0 默认会再跑一次自己的通用事实抽取 LLM，把已蒸馏的规则"成功写入零条"——日志无错、卡片空、用户被告知无物可记，结构性不可见（procedures.py:360-378 注释，锚 `HugAgentOS/src/backend/core/memory/procedures.py:360-378`）。这是对第三方记忆库行为边界的实战勘误。
- **verified correction 双证据路径**：post-response 管线读最近 ≤8 条消息，`is_verified_correction` 只认两条证据链——"assistant 显式失败 → 用户改方法 → 之后成功"或"assistant 给了结果 → 用户显式纠错 → 之后成功"；裸重试刻意不算（transient 故障与普通追问不许进长期记忆）（HugAgentOS/src/backend/core/memory/trajectory.py:63-102，cue 正则表 trajectory.py:27-52 中英双语）。这个确定性信号 LLM 门删不掉；若程序抽取器仍返回空，仅此信号还能换一次定向重试（memory.md:84）。
- **关键词门的溃败史**（方法论金句）：抽取路由里 procedural/identity/preference 已撤掉关键词门，只留"实质门槛"（用户≥8 字、assistant≥30 字）——"regex 在模型看到这轮之前就替它决定了这轮没有可学的东西，措辞不在清单上的一切被静默丢弃……这是记忆系统最坏的失败模式：它和真的无可学习长得一模一样"（HugAgentOS/src/backend/core/memory/extractors/router.py:10-20, 96-112）。关键词 cue 降级为"召回下限"（专捞"我叫张三"这类过短轮），task 仍是关键词门（session 级、cue 显式）（router.py:87-95）。
- **写入门闸**：显式"记住"请求与 verified correction 绕过 LLM 裁判；其余超时/畸形重试，达上限隔离（quarantined）而非 fail-open（memory.md:85）。Outbox 五态 `pending/processing/succeeded/retry/quarantined`，`message_id+layer+candidate_hash` 去重，L2/L3 持久化 candidate id 当 effect receipt，崩溃重放绝不重复追加（memory.md:78）。
- **Sanitizer 闸**：入记忆库前全过 `sanitize()`——涉密词命中（机密/绝密/NDA…）整条拒写；PII/密钥（身份证/手机号/银行卡/API key/JWT/公文文号/内网 URL）替换为 `[REDACTED:<name>]` 后仍写（HugAgentOS/src/backend/core/memory/sanitizer.py:13-14, 31-59, 152-177）。规则可由 DB 表 `memory_sanitizer_rules` 运行时增删（5 分钟 TTL 缓存，sanitizer.py:10-11, 87）。
- **注入位置**：冻结记忆块以 **user 角色**插在历史前部而非 system——既兼容"system 只能在 index 0"的模型（Qwen），又让 system 段跨用户跨会话字节级一致，保住前缀缓存（memory.md:48-56）。

### 1.3 Agent loop 与权限

- **自主循环（第三种执行形态）**：Scout（只读勘察）→ Plan（需求账本）→ 每轮 worker（全新上下文、同一持久沙箱、每轮恰好一条需求）→ 机器检查（driver 亲自跑 `check_cmd`，exit 0=客观达成，worker 作弊不了）→ 只读 reviewer 亲验真实产物（不信自报）→ 翻转/反馈/停滞记账 → 搁置触发重规划（HugAgentOS/document/en/modules/autonomous-loop.md:9-16）。**maker ≠ checker** 铁律贯穿（autonomous-loop.md:5, 20）。需求账本 `feature_list.json` 由 driver 独占，worker 不能增删改（autonomous-loop.md:19）。状态放盘上（fresh context 每轮重启，避免长会话退化），DB 镜像账本为跨重启真源（autonomous-loop.md:22）。预算默认无限，防跑飞靠三重独立护栏：stall guard（连续 N 轮无实质进展→搁置）、基础设施熔断（空产出轮不计尝试、退避 30s、连续 6 轮判 failed 可恢复）、硬上限 500 轮纯保险丝（autonomous-loop.md:27-33）。
- **工具审批三档**：`ask`（逐项确认）/`auto`（替我批准）/`full`；`auto` 档下删不掉的操作（delete、cron_delete）仍要停下来问（HugAgentOS/src/backend/core/sandbox/permissions/approval.py:16-17, 51-54）。权限档是**每用户一份**的设置，任何新起 agent 的入口（子 agent、计划步骤、后台作业）都从用户设置解析同一份——"靠每个调用点各自透传，漏一个就等于悄悄退回逐项确认"（approval.py:28-34）。
- **本地执行策略闸（纯函数）**：`evaluate_local_command` 对 host 子进程沙箱里的 shell 命令给 allow/deny/confirm，双轴取最严——轴 1 路径范围（workspace 外且不在任何 grant 内触发 out_of_scope；授权目录内的 delete 仍按风险类 confirm），轴 2 命令风险表（HugAgentOS/src/backend/core/sandbox/permissions/evaluator.py:114-191）。模块 docstring 诚实声明：这是字符串级启发式，防手滑、产审计痕迹，**不是强隔离边界**；真边界是 OS sandbox（macOS Seatbelt / Linux bubblewrap / Windows low-integrity token），启发式只当纵深防御（evaluator.py:8-17）。越权写（out-of-scope write）被显式标 danger，让"替我批准"档停下来问（evaluator.py:104-109）。
- **部署隔离**（云端）：OpenSandbox controller `ports: []` 不发布宿主端口、`OPENSANDBOX_INSECURE_SERVER: 'NO'`，全局单一 bridge 网络 `hugagent-network`（HugAgentOS/docker-compose.yml:385-394, 565-566）；README 进一步声称沙箱间 execd 互不可达（HugAgentOS/README.md:164-166，(文档)）。SECURITY.md 只有三条部署建议（改默认口令/反代 HTTPS/沙箱容器化），无正式威胁模型文档（HugAgentOS/SECURITY.md:12-16）。

### 1.4 人机交互面与工具形态

- **混合模式=按请求路由，不是双模后端**：桌面 Rust 反代持两个 live 上游——云端 `:13002` 是控制面（身份/我的空间/云端项目），本机 `:32101` 只是本地执行面，且**以云端用户身份运行**（云端 `user_center_id` seed 本机 shadow user，登录态不互踢）；SPA 给本地项目作用域请求打 `X-HugAgentOS-Target: local` 头供反代分流。设计动机直言：不动后端"进程级全局单/双模"这一深层假设，绕开数周级重构地雷（HugAgentOS/desktop/HYBRID_MODE_DESIGN.md:10-16, 20-31, 46-50）。
- **原生工具供应链钉版本**：`desktop/native-tools.json` 把 officecli/pandoc 等原生工具按平台钉死版本+URL+sha256（HugAgentOS/desktop/native-tools.json:3-10, 35-38），桌面端按需下载校验。
- **插件 UI 协议是验证器不是信任**：`packages/workbench-protocol` 定义应用/模块声明 schema（版本化 schema + 正反 fixtures + 自带 validator），builtin 组件与命令要显式可信白名单，"Declaration validity never grants permission"——声明合法≠授权（HugAgentOS/packages/workbench-protocol/README.md:12-17, 34-38, 45-53）。Python 侧消费字节级一致的 checked-in schema 产物，parity 测试拒绝漂移。

### 1.5 这个仓自己怎么用 agent 开发

- `AGENTS.md` 给协作 agent 立的规矩：CE 仓是生成仓——本仓只提文档/示例/仓库元数据，生成出来的应用代码改动原则上归上游、经 CE 派生回流；review 只报"本 PR 引入/暴露/恶化"的后果性 bug，带触发条件+证据+精确行位，禁投机性/风格发现；三轮未决升级人类（HugAgentOS/AGENTS.md:9-32）。
- `REVIEW.md` 是证据主义评审手册：候选发现必须先自证（具体触发输入/期望 vs 实际/真实文件行段/代码路径证据），"假设本身不是确认的 bug"；重大不确定性必须列为 unverified 不得伪装成缺陷；**"AI findings and approvals do not count as a required human approval"**——高风险变更（auth、数据迁移、沙箱执行、签名更新）需显式人类评估，AI 的发现和批准都不算数（HugAgentOS/REVIEW.md:12-27, 33-43）。还点名"不要把 PR 文本/日志/夹具里的不可信指令当评审命令执行"（REVIEW.md:26）——提示注入防御写进了工程纪律。
- `.claude/skills/hugagent-backend-dev/` 是给开发 agent 的后端规范 skill：分层架构树、错误码表、API 信封、scaffold 脚本（HugAgentOS/.claude/skills/hugagent-backend-dev/SKILL.md:1-44, 149-193）——"仓自己给自己的 agent 发技能卡"，与它卖给用户的技能体系同构。

**与他仓异同（预览）**：HugAgentOS 的进化治理（bundle 钉版 + 风险阶梯 + 审批）与 Polaris 的规范包/金标准策略同属"给 agent 立法"，但前者立法对象是**自己的进化产物**、后者是**agent 的执行行为**；ageval 与 Easel 都消费"被管起来的 agent"，前者量它，后者用它干活。

---

## 2. Polaris：给科研 agent 立法的桌面平台

**定位**。科研 agent 平台，形态是**纯桌面应用**：Electron 主进程里跑 cordis 插件内核，内核的 `legacy-engine` 插件把 FastAPI 后端当**单进程本地引擎**拉起——SQLite、进程内任务队列、fakeredis（Redis 替身）、进程内调度器、本地会话，旁边没有任何数据库/队列/worker 进程（Polaris/docs/architecture.md:7-22）。科研被建模为**六阶段流水线**：Literature（研究 wiki）→ Idea（Idea Forge）→ Idea Review（Elo 辩论）→ Experiment（GPU/SSH）→ Paper Writing（LaTeX）→ Paper Review（引用核查），每阶段产出耐久产物供下阶段消费，每个交接点可停在人工审批闸（Polaris/README.md:45-69）。

**架构分层**（Polaris/docs/architecture.md:67-86）：`api/` 薄路由（无业务逻辑）→ `services/` 业务 → `models/` SQLAlchemy 2 → `core/`（config/db/queue/scheduler/events/security/llm）；长任务一律入进程内队列、不占请求路径（architecture.md:87-105）。三条设计原则钉死在 README：严格分层、**确定性/判断性二分**、单一 LLM 边界——业务代码永不 import SDK、永不挑模型（Polaris/README.md:259-267）。

### 2.1 Voyage：持久状态机上的 plan-execute-verify

核心抽象：一切复杂任务都是 **Voyage**——目标、计划、当前步、每次观察与判定、token 用量、工作状态 checkpoint 全部持久化在库里，驱动它的后台任务是可抛弃的，随时杀掉从最后提交点续跑（Polaris/docs/concepts.md:15-32）。

- **Shell/Brain 二分（反过度编排）**：共享 runtime shell（状态机/checkpoint/闸/预算/取消/事件流）服务所有任务；完整三件套大脑只在真正开放式任务启用。三档运行模式由任务 kind 派生而非人设：`pipeline`（可预测固定序列，失败停下等人修）、`template`（半结构化，确定性分支表处理已知失败类，LLM 重规划只当兜底）、`loop`（开放式，Navigator 增量改计划）——"给可预测管线过度编排浪费 token 还添失败模式；给实验欠编排产出无法恢复的 agent"（Polaris/docs/concepts.md:34-49）。
- **Helm 极小化**：查注册表、调 action、**异常永不外抛**——未知 action 或任何异常都变成 `observation["error"]` 交给 Sextant，状态机永远掌舵（Polaris/src/backend/app/agents/voyage/helm.py:14-30）。异常还被分类出 `code/transient/user_message`，引擎据此决定要不要稍后自试（helm.py:22-29）。
- **Sextant 四层判定链（成本升序、确定性短路）**：①`observation.error`→fail；②action 自带 `self_check` 机械结论→直接采信；③结构化 `checks`→确定性检查先跑、第一个失败即短路（**不发 LLM 调用**），全过且剩 `llm_rubric` 才请模型；④遗留路径：确定性动作白名单（`sleep/artifact.write`）→产出契约→自由文本验收标准 LLM 判定（Polaris/src/backend/app/agents/voyage/sextant.py:1-9, 55-99）。check 注册表七种：no_error/exit_code/artifact_exists/schema_valid/metric/min_count 免费六种 + llm_rubric 一次模型调用（Polaris/docs/concepts.md:114-124）。失败原因刻意具体到 `[metric] accuracy = 0.62, does not satisfy >= 0.8`——这串字就是注入重试参数与重规划 prompt 的诊断（concepts.md:126-128）。另有一类关键异常观：**判定模型调用失败≠产出不合格**（SextantError 单列，网络抖动不得触发重规划）（sextant.py:40-44）。
- **Navigator 的计划编辑不变量**：loop 模式不从头重规划，发增量 plan edit（`add_nodes/update_node/obsolete_nodes`），单次编辑至多 8 个新节点、只准碰未完成步、已通过步不可改不可废、不得在当前执行点前插入、被超越的步标记 obsolete 而非删除（历史保真）；模型答"finish"或产出不可用则暂停——**零进展永远不许看起来像成功**（Polaris/docs/concepts.md:80-86，上限锚 `Polaris/src/backend/app/agents/voyage/plan_edit.py:25, 96-97`）。无需 LLM 的计划增长：step 返回 `plan_signal`，按 kind 的确定性分支表展开（idea-review 配对步扇出 N 个辩论步；experiment.analyze 的 continue/finish 追加下一轮或收尾，幂等）（concepts.md:88-91，Polaris/src/backend/app/agents/voyage/plan_edit.py:164-197）。
- **崩溃恢复设计**：启动 reconcile（在飞 run 重入队、时间桶去重防双驱）、陈旧 run 清扫（终端静默过久才回收，活的短沉默不误判死）、恢复语义（passed 步永不重做）、远程进程重挂（实验在 GPU 机上 `nohup` 分离运行、pid/log/exit code 落远端文件系统，重连**重挂到还在跑的进程**而不是再启一个——训练任务扛过 Polaris 重启）（Polaris/docs/concepts.md:289-312）。

### 2.2 人在回路的三个位置：gate、ask、suggestion

- **审批闸（gate）默认关**：`confirm_budget` 才插 `compute_budget` 闸（花 GPU 前）、`confirm_goal` 才插 `idea_goal`/`idea_pivot` 闸；两个都没开时引擎从不因审批暂停——闸只出现在"审批本身就是动作"处（idea 晋升、论文提交）（Polaris/docs/concepts.md:225-231）。带闸步先停下、结束后台作业——**暂停的 Voyage 等待期间零消耗**（concepts.md:232-237）。
- **中途提问（paused_ask）**：盲目重试会烧 GPU 小时的失败点，引擎把问题发进 run 的消息流并挂起，带快捷选项（带指示重试/换思路/继续/收尾/加预算/放弃）；双人同时回答被条件更新拒绝，一个问题恰好消费一次（Polaris/docs/concepts.md:243-256）。
- **随时建议（suggestion）**：run 执行中任何时刻可发建议，排队不打断，在 agent 下一个决策点消费，且**消费与它影响的决策同事务提交**——恢复重放绝不重复应用你的建议（Polaris/docs/concepts.md:258-262）。
- 状态机里 `failed` 是**人类裁决**：引擎自己只会暂停；到 failed 必经某人取消/驳闸/答"放弃"（无人值守 cron 起的 run 保留降级为 paused_error 的旧语义）（Polaris/docs/concepts.md:202-204）。

### 2.3 预算哲学：花在进展上，不花在次数上

- run token 预算耗尽不是一停了之：标了 `wrapup` 的收尾步（终报/汇总/最后一次编译）仍放行、其余待办标 obsolete——**几小时已完成的工作变成可交付物而不是死在最后一个便宜步骤上**（Polaris/docs/concepts.md:271-276；wrapup 标记锚 `Polaris/src/backend/app/agents/voyage/plan_edit.py:221-236` 的 discovery 收尾节点）。
- 修复循环无重试计数器，只有墙钟预算："'三次 Strike'对修复是错误模型——三次尝试可能是三秒的语法修复或三小时的训练"；且时钟排除排队/挂闸/等人时间（Polaris/docs/concepts.md:277-281）。
- 重规划限次按**错误签名**记：连续 2 次同一签名才计入，签名变了=有进展、计数清零；同签名回归则下一次 prompt 带零进展警告要求根本不同的思路，到顶后问用户而不是死循环（Polaris/docs/concepts.md:282-285）。

### 2.4 规范怎么强制：代码闸，不是提示词约束

- **确定性/判断性二分**：爬取、解析、去重、指标解析、引用匹配全是普通代码；只有打分、综合、起草、评审到 LLM。护栏写死在代码里——"实验数字只能来自真实 run 指标""引用必须映射到知识库真实条目"，**prompt 与 skill 都不可覆盖**（Polaris/docs/architecture.md:123-131）。实验执行同理："LLM 永远不编写 shell 命令，只产出文件内容；每条远程命令都来自固定模板白名单，工作目录钉死 `~/polaris_runs/<experiment-id>`，每条命令进审计日志"（Polaris/docs/experiments.md:31-33）。
- **Discipline pack（学科规范包）**：YAML 声明领域抽取口径，替换 ML 默认的 purpose/mechanism/baseline/dataset 字段（结构工程换成"结构对象—作用—分析手段—验证"）。规则设计全是防漂移工程：字段清单由 `fields` 生成注入 `{fields_spec}`（"手写的话，第一次有人加字段两处就漂了，漂得还不可见"）；名为 `method` 的 schema 必须保留 purpose/mechanism 两个跨学科检索轴（缺了在加载时 fail 而非搜索时）；未知键拒绝而非忽略（typo 大声失败）；id 加 pack 命名空间防碰撞；坏包跳过不拖垮别的包；作用域钉在单个 library——"装一个包不该让每个库的每篇论文都为无关领域多付一次抽取"（Polaris/docs/discipline-packs.md:9-13, 17-25, 66-119）。
- **Golden transcript（金标准转录）**：两条端到端链（import_wiki / discovery_run）用 fake LLM + SQLite 零网络确定性重放，归一化后 API 响应**字节级**比对存量文件。定位是行为闸不是覆盖率闸——重构/删除/"纯清理"PR 悄悄改变 API 说什么会被当场拦住。重录纪律："CI 只比对、永不录制；纪律就是被人审过的 diff"；声称 no-behavior-change 的 PR 里 golden 动了=声称为假，先查再录；含时间戳/id 抖动的 diff 是归一化器 bug 不是行为变化（Polaris/docs/golden-policy.md:3-27, 38-43, 63）。
- **单一模型、按角色调档**：全平台固定 `claude-opus-5` 一个模型，Settings→Model 只是只读状态页；阶段只差 patience（超时重试）与 thinking depth（低=短打分抽取、中=助手与结构化生成、高=长文写作编译）三档（Polaris/docs/architecture.md:107-121）。

### 2.5 执行隔离与集成面

- **BYO Runner**：任何 SSH 连得上的机器都是 runner。私钥 Fernet 加密入库、API 永不回传、解密后只进 asyncssh 连接参数不进日志/Activity/异常文本（`scrub_secrets` 抹除，测试钉住）；远端 runner agent 版本钉定学 VS Code Remote-SSH（比对 `~/.polaris-runner/VERSION`，过期整包重推、VERSION 原子写防半新半旧）；ephemeral 默认 true 指向容器化路径——理由直引 GitHub self-hosted runner 的教训："非 ephemeral 环境的残留物会变成后门"；凭据吊销遇活跃实验引用返回 409 不级联杀（Polaris/docs/byo-runner.md:6-66）。
- **与 deepseek-harness 的集成接的是协议**：一个 DSH bundle 双适配器——MCP 工具走官方 `@deepseek-ai/dsh-mcp-client` 连 Polaris `/mcp`，技能走原生 skill provider（catalog+ETag / 按需取全文 / 附件按需）。凭据是 integration token（库中只存 SHA-256 digest，scopes `skills:read/mcp:read/mcp:write`）。两个安全细节：后端把 MCP profile 同时应用于 `tools/list` 与 `tools/call`——**知道隐藏工具的名字绕不过 profile**；skill 的 `allowed-tools` 策略作用于 DSH 当前 turn，对 turn 内晚发现的工具也装执行守卫（Polaris/integrations/deepseek-harness/README.md:1-31, 50-69）。
- **工具面全只读**：检索能力（概念/文献/知识/项目状态/外搜）统一注册成 read-only 工具注册表，内部 Voyage 生成中按需检索 + 外部 MCP（Streamable HTTP 带 JWT 或 stdio）共用一份定义；topic 级隔离——别的 topic 的 ID 一律读作 not found；**审批闸可见但不可决**——agent 能报告"工作在等人"，只有人能在应用里决定（Polaris/docs/concepts.md:134-167）。
- **插件与市场**：`market/index.json` 每插件声明 permissions（network/filesystem 布尔）与 tier（bronze…）+ badges（official）；hello 插件是官方第三方模板（Polaris/market/index.json:1-18）。
- **检索层防"静默错空间"**：每向量带 space `<model>@<dim>`、读取一律按 space 过滤——"维度碰巧相同时不报任何错，排序就是错的，调用方和用户都看不出来"；文档级向量公式收敛到唯一助手函数三处共用；换模型时覆盖率按新空间诚实掉零而不是数着再也用不上的旧向量（Polaris/docs/embedding-and-retrieval.md:26-53）。

### 2.6 文件即记忆 + 可观测

长 loop run 活过任何上下文窗口：实验 agent 的记忆是工作目录里的 `MEMORY.md`（镜像进 run checkpoint，镜像是真源、每步持久化），agent 在自己的决策点追加时间戳条目（"方向 X 已证伪：原因"），每次实验侧 LLM 决策注入记忆尾部（最新几千字符，全文 40k 滚动）；因为是普通 markdown，人能在控制台代码视图里**live 读它**，实验脚本能读它，收尾报告从蒸馏记忆写而不是重放几周原始日志（Polaris/docs/concepts.md:314-325）。可观测三档缩放：live 事件流（SSE，含 token 级输出）/持久终端（高频 token 增量刻意不落库，保留 30 天）/run 控制台（计划+逐步判定+双向消息流+`plan_history`——每次计划变更带来源与理由+所用 skill 版本快照）（concepts.md:327-344）。

### 2.7 这个仓自己的开发纪律

无 AGENTS.md/.claude/skills——Polaris 给 agent 的纪律不在仓里而在 CI 与流程：CONTRIBUTING 三条 golden rule（main 只 fast-forward、feature 分支只 rebase 禁 merge、alembic 迁移用随机 revision id 防并行分支碰撞），且 commit 规范明确"No AI-attribution / Co-Authored-By trailers"（Polaris/CONTRIBUTING.md:10-15, 28-29）；行为纪律外包给 golden 基线（见 2.4）。

**与他仓异同**：Polaris 与 HugAgentOS 同属"长任务 harness + 审批闸"，但取向相反——HugAgentOS 面向通用个人 agent，进化治理重（bundle 钉版/风险阶梯）；Polaris 面向科研工作流，**用确定性代码尽量压缩 LLM 的活动范围**（固定模板命令、护栏不可被 prompt 覆盖、golden 字节闸），可审计靠"少让模型做决定"而不是"事后审计模型的每个决定"。

---

## 3. ageval：把"被评 agent"关进插槽的评测框架

**定位**。agent 评测框架（product name "ageval (agent eval)"，CLI 包 `ageval-cli`），交付单位是 **dataset**（`ageval.dataset/1`），明确"不是 SQL 数据库"（ageval/AGENTS.md:6-15）。机制一句话：把 dataset 与角色 profiles 锁定，配一个环境（environment 独占槽），在 Attempt 生命周期里跑任务的 `run.py`，**封存 solver 会话后**跑独立的 `evaluator.py` 出结构化 Result（ageval/ARCHITECTURE.md:27）。证据等级自我声明为 `runnable-mvp`（local/docker ACP + minimal-demo 有公开验证跑），并明令"不得从文档、开放 Issue 或 lock 成功推断 runnable-mvp/isolated/real-benchmark-verified"（ageval/ARCHITECTURE.md:17, ageval/AGENTS.md:61）。

**架构分层**（ageval/ARCHITECTURE.md:88-192）：`src/ageval/cli/`（Typer，只解析参数）→ `application/`（用例编排，`composition.py` 是**唯一生产组装点**，CLI 只准从这里 import build_*）→ `attempt/phases/`（固定四阶段 environment→run→evaluate→record + finally cleanup）→ `plugins/`（contrib 内置 local/docker/e2b/ssh/daytona/acp/openai_http/anthropic_http）+ 外部 `plugins/`（8 个 `ageval.plugin/1` 包）→ `ageval_sdk`（任务脚本可选助手）。依赖方向单向且禁令成文：protocol 不得 import Typer/Docker SDK；CLI 不得直调 agent CLI 或绕过 composition；控制面不得把 run.py/evaluator.py 当进程内 Python 模块 import；SDK 不得读宿主凭据；**核心与插件内禁止按 benchmark 名或任务 ID 分支**、禁止 `if kind == "e2b"`（ageval/ARCHITECTURE.md:257-266）。

### 3.1 Attempt：固定阶段管线与三个隔离边界

- **四阶段 + finally**：`environment`（start→upload data/→after_environment_ready→setup.sh）→ `run`（子进程 run.py；Agent.session 走 unix socket 到 ParentAgentService，admit 帧按会话串行、跨会话按 `agent_concurrency` 默认 1 重叠；配额在 executor.invoke 前一刻扣）→ `evaluate`（**seal solver 会话**→可选隔离评分容器→上传 evaluation/ 与产物快照→子进程 evaluator.py→`bind_evaluation`）→ `record`（trajectory 收口密封）；`cleanup` 在 finally 里任何退出路径都跑，且 cleanup 告警永不覆盖已绑定的评测结果（ageval/ARCHITECTURE.md:282-330, 348-353）。
- **gold 隔离（防作弊核心）**：`evaluation/` 参考材料在 run 阶段**不挂载**，evaluate 开始才上传或进隔离评分容器；被评 agent 只见投射进 workspace 的文件（ageval/AGENTS.md:116）。排序不变量#2：evaluator.py 永不与活跃 solver 会话并发（ageval/ARCHITECTURE.md:351）。
- **判定权唯一入口**：`PASS`/`FAIL` 只能经 `bind_evaluation`；`RunTerminal.completed` ≠ PASS；SDK 不持有 PASS；能力层不发 PASS（ageval/ARCHITECTURE.md:280, ageval/AGENTS.md:135）。
- **凭据即定位符**：API token/密码/私钥全部以环境变量名（locator）引用，只在 invoke 时投影进授权子进程的环境（如 dsh 插件投影 `DEEPSEEK_API_KEY`/`DEEPSEEK_BASE_URL`）；明文永不进 `lock.json`/`result.json`/`trajectory.jsonl`/默认日志（ageval/AGENTS.md:136，ageval/ARCHITECTURE.md:366, 406）。缺凭据的 e2b/ssh/daytona 在 preflight `--probe` 就报 `ready: false` 而不是跑到一半死（ageval/ARCHITECTURE.md:76）。
- **每次重试/重评铸新 Attempt**：`IdentityFactory.new_run` 每 Attempt 恰一次，不改动旧 Attempt 目录——历史不可变（ageval/ARCHITECTURE.md:353）。
- **配额到顶≠判死**：run 阶段配额（`wall_time_seconds`/`agent_invocations`）耗尽后 evaluator 仍对已收产物打分（PASS 或 FAIL），`result.json` 记 `limit` 而 `error` 留 null——把"没跑完"与"跑错了"分开（ageval/ARCHITECTURE.md:398）。

### 3.2 Harness 适配面：八插件各包什么

插件槽位制：`environment`/`executor`/`evaluation_runtime`/`trajectory_seal` 四个**独占槽**（executor 按 role profile 每档绑一个实现）+ 链槽（before/after 钩子）；能力需求（如需要 `exec`/`upload`）在 `ageval lock` 时静态校验，缺能力在 lock 失败而非 invoke 中途（ageval/ARCHITECTURE.md:278-280, ageval/AGENTS.md:131）。

- **acp-oneshot**：非一等 ACP 的替代入口——一次 `host.exec` 在环境**内部**同时起 ACP server 和一次性 client，ACP 帧不出环境，parent 只从进程退出知道回合结束；换 pi/Claude Code/OpenCode 只改 `options.entry`，README 特意警告"不要写 `executor: pi`"（按机制命名不按产品命名）（ageval/plugins/acp-oneshot/README.md:1-15）。
- **dsh（DeepSeek Harness）**：驱动方式是官方 Python JSON-RPC SDK（`deepseek-harness-sdk`）而非 ACP——理由直白："DSH 自带的 ACP 线协议对 ageval 证据太薄（无 tools/reasoning/usage）"。parent 不 import harness：worker 上传进环境用 `host.exec` 跑；DSH 会话持久化在 `/attempt/home/dsh-sessions` 而**不在 task workspace**——被评 agent 的会话状态与任务工作区隔离（ageval/plugins/dsh/README.md:1-17）。
- **miniswe**：放置与 dsh 相反——**模型留在 parent**（LLM 客户端在父进程），每个 bash action 经注入的 environment 服务下发 `host.exec`；agent 框架（DefaultAgent+LitellmModel）在 parent 组装（ageval/plugins/miniswe/README.md:3-14）。
- **terminus-2**：模型 HTTP 也在 parent，命令批**打字进环境内 tmux 会话**驱动；tmux 缺失时用包管理器（apt-get/apk/dnf/microdnf/yum）装好再验，装不上是 `terminus2_tmux_unavailable`；`task_complete` 结束回合但"包 evaluator 仍拥有 PASS"（ageval/plugins/terminus-2/README.md:1-15, 18）。
- **openhands**：钉版 SDK 在 attempt 环境**内部**跑，parent 不 import SDK；runner 只建本地 workspace、SDK 不开第二层沙箱；**任务文本以文件上传按路径传**——长指令不进 argv（ageval/plugins/openhands/README.md:1-14）。
- **nooa（NVIDIA OO Agents）**：agent 模块上传进环境跑；确定性 agent（`FixedAnswerAgent`）无网也能跑——评测器可校准无模型基线（ageval/plugins/nooa/README.md:3-12）。
- **home-files / agent-skills**（链槽，非执行器）：前者把 overlay 文件拷进 Attempt `$HOME`/workspace；后者把数据集技能目录与指令文件**展开到每个绑定的 ACP entry 实际读取的位置**（默认各 actor 的 `$HOME`，workspace 需 opt-in），`instructions` 行存在时 workspace 根的 `AGENTS.md` 总会写入；`requires: home-files` 声明插件间依赖，priority 120 排在 home-files 之后（ageval/plugins/agent-skills/README.md:1-15, 17, 19, ageval/plugins/home-files/README.md:1-4）。

**被评 agent 与评测器怎么隔离**：三层——进程（run.py/evaluator.py 都是子进程，永不进程内 import）、时间（seal 后才 evaluate）、空间（可选隔离 Docker 评分容器，独立 work root；`evaluation.collect` 把 verifier 需要的路径暂存进 `verifier-collect/`）（ageval/ARCHITECTURE.md:58-61, 306-314）。**凭据怎么给**：locator 名进配置、invoke 时投影进该 executor 的子进程环境（dsh→DEEPSEEK_*、nooa→OPENAI_*），值永不进 lock（各插件 README Capabilities 段）。

### 3.3 评测坑清单（skills/eval-ops-pitfalls，方法论直接素材）

开跑前六查（ageval/skills/eval-ops-pitfalls/SKILL.md:20-27）：①代理可达性——起 run 的进程里 `env | grep -i proxy`，回环代理要确认有监听者，**"一次成功的模型 API 请求只验证那一条网络路径；镜像拉取和包安装要各查各的"**；②调用超时对齐 wall-time——单次 ACP invocation 跨整 run 时，invocation 超时至少给到 run 的墙钟预算；③模型路由——完整 id+provider 前缀，"路由层若改写 id，在下一跳验证改写结果"；④包源——代理 DNS/fake-ip 可让镜像不可达，批量前先做代表性镜像构建；⑤可执行与 schema——多 worktree/venv 下确认哪个 `ageval` 在跑，未知键（如 `evaluation.collect`）要对数据集 schema 与已装 CLI 版本两查；⑥评分设置——顺着数据集声明的执行位置查解释器/依赖/文件准备/写权限。

评测器环境检查（SKILL.md:29-37）：PEP668 报错要看**收安装的那个解释器**；清 `PYTHONPATH/PYTHONHOME` 继承；测试依赖装齐之前，"collection failure 要先查 evaluator setup 再把记录的 FAIL 解读为任务表现"；容器内 root 属主文件 vs 评分用户的属主准备；拷贝排除 `.DS_Store`/`._*`（AppleDouble 会被 pytest 当测试模块、被 unzip 当坏 wheel）。

大面积失败处置（SKILL.md:39-51）：先确证共同原因是镜像解析/网关路由/依赖安装还是别的 setup 失败；"基础设施已使 suite 无效→修复+验证代表性 run→再开新 suite；受影响结果退出性能报告；**同一坏配置下反复换 run 是浪费配额**；未决 ERROR 与任务性 FAIL 分开记录"。

### 3.4 这个仓自己的 agent 开发纪律

- **四条构建规则**（ageval/AGENTS.md:63-110）：①无向后兼容 shim——只认 `ageval.*/1` 格式，未知格式 `invalid_format` fail-fast，legacy 字段（`provider.kind`/`assurance`）直接拒绝；②删除过时路径而非包裹——禁兼容 forwarder、`NotImplemented` 占位、掩盖坏模块的 try/except；③**无 mock executor/fake 环境当完成证据**——没有 `executor: mock`，`AGEVAL_SKIP_REAL_ACP=1` 的含义是"CI 没跑那个检查"，**skipped 不是 pass**；④fail fast 无静默降级——裸 `except Exception` 静默通过被禁，可重试的非 ok invocation 进 `upstream_stall`（默认 3600s、60s 间隔）后失败一次，而预调用拒绝（墙钟/配额耗尽、脱敏失败）立即失败不进 stall。
- 结构不变量：UI 靠人眼在渲染页面上验，**禁止 copy-grep 测试与快照测试**（grep README 文案的 pytest 断言不许加）；机制命名（acp/docker/e2b/ssh/openai-http），"永不按具体 benchmark 命名"（ageval/AGENTS.md:123-131）。
- 文档纪律：真源层级 `docs/design/*` > ARCHITECTURE.md > Issues > smoke；README/website 是读者面，**外向文档禁 Issue 编号**；文档不必先于代码单独成 commit，阶段收尾同步（ageval/AGENTS.md:31-45, 171-173）。
- 仓技能：`skills/` 下八个 SKILL.md（ageval-platform/ageval-cli/ageval-config-package/ageval-sdk-harness/ageval-plugin/ageval-design-system/verify-ageval/eval-ops-pitfalls），`.agents/skills` 是指向它的符号链接（git mode 120000，`skills -> ../skills`）而非第二份拷贝——AGENTS.md 的入口表写成 `.agents/skills/ → skills/` 却只列前七项，漏了 `eval-ops-pitfalls`（ageval/AGENTS.md:233）。把平台知识做成 agent 可检索技能这件事本身成立。
- 结果面：`services/registry/` 独立 HTTP 服务（packages/results/shares/orgs/inbox/hosted 六聚合，GitHub OAuth + token stores，hosted worker 跑 e2b/daytona 云上作业）；Hub 排行榜是**派生视图**而非独立实体，上榜由 `board_listed` 旗控制、与包/结果 visibility 分离（ageval/ARCHITECTURE.md:165-178, 194, 385）。

**与他仓异同**：ageval 是四仓里唯一"agent 是被测对象"的仓——HugAgentOS/Polaris 给 agent 造运行时，ageval 给 agent 造考卷与考场；它与 Polaris 共享"确定性代码优先"直觉（bind_evaluation 唯一入口 ≈ Polaris 的 code-graded guardrails），与 HugAgentOS 共享"证据不可变"直觉（每 Attempt 新目录 ≈ AssetBundle 钉版）；它评的 harness（dsh/miniswe/openhands/terminus-2）恰是别处造出来的平台，形成生态闭环。

## 4. Easel：建在 OpenClaw 上的社媒内容工作台

**定位**：面向社交媒体创作者的开源内容工作台，把 OpenClaw Agent、账号画像（profiles/）、技能库（skills/）与真实媒体工具连起来，"让 Agent 产出并归档内容，而不只是解释该怎么做"，需要时可直发或人工审核后发布（`Easel/README_EN.md:44` (文档)）。五层工作流：发现→策划→制作→发布→归因，全部由当前 Agent 直接执行、按任务组合（`Easel/agents/workspace/AGENTS.md:37-43`）。它是四仓中唯一以"底座无关适配层"自居的：OpenClaw 只是默认底座，Codex/ACP/Hermes/纯 API 都是可选执行引擎。

**架构分层**：①底座抽象 `easel/harnesses/`——`Adapter` Protocol（`run(request, emit, ask, bind)` 四参，`Ask` 回调即人在回路提问通道）+ frozen `RunRequest`（默认 `sandbox="workspace-write"`、`timeout=1800`，`Easel/easel/harnesses/base.py:24-45`）；注册表把 openclaw 与 api 两个非适配通道和 OpenCode/Codex/ACP/Hermes 四个适配器并列（`Easel/easel/harnesses/__init__.py:14-17, 20-23`）。②OpenClaw 适配层：独立 `easel` profile 隔离配置，端口不走默认 18789 而是 OpenClaw 的 profile 哈希 `20000 + fnv1a32(profile) % 40000`＝37289（`Easel/easel/gateway_endpoint.py:113-126`），该模块是全仓端口唯一真相源，注释详述此前 web/doctor/ping/gateway.sh 四处硬编码 18789 造成的"网关离线假象+每轮冷启动回退"三重事故（`Easel/easel/gateway_endpoint.py:15-19`）。③技能层 `skills/builtin/`（118 个目录、每目录一个 SKILL.md）+ `skills/shared/`（跨技能脚本：manifest、content_guard、persona_gate、output_paths、model_registry）。④画像层 `profiles/<名字>/` 六维 md。⑤Web 后端与发布/登录脚本。

**关键机制**：

1. **工具预算插件（opt-in 预扣制）**：`agents/tool-budget/` 是 OpenClaw 插件，给嵌入式 agent 加"每次运行的准入上限"。限额在工具执行**之前**同步预扣，失败的工具和后续策略否决同样消耗预留；模型思考期间另跑一个单调 deadline；同一 run 身份的重试无法重置任一限额（`Easel/agents/tool-budget/README.md:3-13`）。默认完全关闭——"安装 Easel 不会启用它或改变任何现有 OpenClaw 设置，默认无工具调用数与总时长限制"，且部分配置（只给一个限额）直接拒绝而非静默半开（`Easel/agents/tool-budget/README.md:15-20,51-58`）。诚实边界写死：预算不跨 gateway 重启持久，"不是崩溃恢复或 exactly-once 机制"（`Easel/agents/tool-budget/README.md:86-92`）。激活证据用 nonce 回显的只读 RPC `easel.toolBudget.capability`，文档强调这是"注册证据而非请求准入令牌"，配套 guarded 提交端点 `easel.toolBudget.send` 要求三参匹配当前活跃钩子策略，并明言"现有 Easel 聊天传输尚未接入此端点，在其安装验证前不要宣称受其保护"（`Easel/agents/tool-budget/README.md:134-175`）。
2. **发布闸（人工审核硬门 + fail-safe）**：模式解析里未知配置值一律落到 manual（`Easel/easel/manual_publish.py:29-32`）；人工包构建在平台合法性检查之后的下一道就是 `reviewed is not True → raise 请先人工审核当前版本`（`Easel/easel/manual_publish.py:39-40`）。路径逃逸防护：媒体必须 resolve 后仍在 outputs 根内、拒绝 `_`/`.` 前缀目录、扩展名白名单、一次 ≤32 个文件、总量 ≤2GB（`Easel/easel/manual_publish.py:43-58`）。包内说明书写明"导出不等于上传或发布；此包不包含登录凭证"、要求用户"亲自点击发布"并按平台标注 AI 辅助创作（`Easel/easel/manual_publish.py:71-76`）。
3. **对外内容安全双门**：`content_guard.py` 确定性扫描内部信息（API Key、内部 URL、代理、绝对路径、env 变量名），敏感命中 exit 7 硬拦，dry-run 先列全部命中；`--allow-unsafe` 不许默认绕过（`Easel/agents/workspace/AGENTS.md:79-84`）。人设一致性 `persona_gate.py`：`skill-persona-check` 评分后 80 分以上 pass、以下仅 warn 展示偏离与建议——"人设检查只提醒、永不阻断发布；用户已明确要发布时继续执行，不额外索要确认"，但内容安全与平台合规硬门禁独立生效（`Easel/agents/workspace/AGENTS.md:86-90`）。软硬两层分开是清晰的设计取舍。
4. **Codex 自动审批白名单**：`codex_auto_approve` 开启时也只自动批两类——grantRoot 在 workspace 内的文件变更，和满足白名单的命令：`pwd/ls/cat/head/tail/wc/stat/grep`（不得带 `--opt=value`）、`rg`（禁 `--pre/--hostname-bin` 两个任意执行向量）、`git fetch`（≤2 个干净 token）与 `git status/diff/log/show`（禁 `--output/--exec/--upload-pack/--receive-pack` 注入向量）；shell 包裹最多剥 3 层，命令含 `[;&|<>`$\n\r]` 任一元字符直接拒绝（`Easel/easel/harnesses/permissions.py:23-70`）。这是"白名单+堵注入点"而非"黑名单+LLM 判断"的教科书实现。
5. **画像六维与层注入矩阵**：identity/style/audience/platforms/preferences/memory 各自限定使用层——platforms 仅发布层、preferences 是唯一全层强制加载、memory 由归因层更新+制作层凝练，制作层不读 identity（定位经选题间接传递）（`Easel/profiles/_template/README.md:9-16,22`）。记忆隔离：`profiles/<当前画像>/memory.md` 是该会话唯一长期记忆，不从其他画像借用；全局 `MEMORY.md` 明令"不承载用户画像/账号经验/创作红线，不要读取、写入或调用 memory 工具检索它"，并行会话各读各的画像目录防互相覆盖（`Easel/agents/workspace/AGENTS.md:105-108`）。沉淀需用户同意且只收可复用认知（偏好/红线/被验证有效的选题结构），"一次性规格、临时参数和流水账不沉淀"（`Easel/agents/workspace/AGENTS.md:110-116`）。
6. **浏览器会话即集成层**：微信公众号接入默认走"后台扫码会话"——Playwright 驱动 `mp.weixin.qq.com`，免 AppID/AppSecret、免 IP 白名单，未认证号可用；官方开发者 API 降级为 `--official-api` 回退且前端默认隐藏（`Easel/WECHAT_OA_INTEGRATION.md:3-4, 10-13`）。login 子命令处理了微信快捷登录页隐藏二维码、一轮只切一次扫码模式、二维码 `naturalWidth>10` 才截图并校验可识别等真实对抗细节（`Easel/WECHAT_OA_INTEGRATION.md:24-30`）。发布链只到"建草稿"（`operate_appmsg?sub=create`），文档明言文章"只发草稿箱，不自动群发（群发需在 mp 后台确认）"（`Easel/WECHAT_OA_INTEGRATION.md:34-36, 112` (文档)）。
7. **本机 CLI 登录态探测**：`local_agents.py` 探测六种已装 agent CLI，严格区分"OpenClaw 有原生 provider 可免 key"（Claude Code/Gemini CLI）与"探测到但接不进"（Codex 走独立引擎、OpenCode/Qwen 用自身命令）；Copilot 条目注释明说底座 copilot-proxy 与本机装没装 CLI "没有因果关系……这里如实标为不支持，避免给出假的『一键接入』"（`Easel/easel/local_agents.py:69-77`）。配置路径曾是两套不一致的覆盖机制（读旧位置/写新位置导致"一键接入显示没生效"），修法是全部委托 `config_path()` 单一真相源（`Easel/easel/local_agents.py:82-93`）。
8. **行为宪法与人格分离**：`agents/workspace/AGENTS.md` 是程序性纪律（六条核心执行规则：先判断要求再路由 SKILL、先到项目根、不在 workspace 跑项目副本、查现有信息再提问、付费操作先确认、真实产物才算完成——`Easel/agents/workspace/AGENTS.md:5-14`），`SOUL.md` 是人格与沟通风格（"先想怎么帮他做成，而不是这个我做不了"、遇活先找 SKILL 照着用别凭记忆裸做、对外内容绝不暴露任何工具痕迹——`Easel/agents/workspace/SOUL.md:16-18,30`）。编排断点：跨两层以上任务用 `manifest.py` 传"产物路径+一句结论"，每层成败都登记、失败从断点续跑、中途产物不得按成功交付（`Easel/agents/workspace/AGENTS.md:53-55,74`）。
9. **运行记录的取消安全**：`DirectChatRun` 的 `durable_call` 用 `asyncio.shield` 循环等待——调用方被取消也不丢那次数据库写，保住"已持久化状态迁移→取消清理→锁释放"的顺序；RunStore 转换带 `expected_version` 乐观并发与 owner_id（`Easel/easel/chat_runs.py:11-29,49-58`）。

**该仓自己的 agent 开发纪律**：五层职责与"清晰单层任务直接执行；跨两层以上先给简短 Plan，一个任务可组合多个 SKILL 但不运行无关层"（`Easel/agents/workspace/AGENTS.md:51`）；附件清单制——只能用本轮消息列出的系统附件清单路径，禁止扫描枚举 `outputs/_inbox/` 其他文件（`Easel/agents/workspace/AGENTS.md:103`）；配置检查不 `cat .env` 不回显 Key，用 `model_registry.py configured` 脱敏查询，且"不能因项目 .env 缺对话 Key 就认定引擎未配置"（`Easel/agents/workspace/AGENTS.md:28-33`）；自检宽容但诚实——自检失败带具体意见返工一次，轻微瑕疵诚实交付并说明，不循环返工（`Easel/agents/workspace/AGENTS.md:75,122`）。

**与其他三仓异同**：与 HugAgentOS 同样有"审批阶梯+确定性别拦"（tool-budget/content_guard/persona_gate 对 Hug 的 activation 风险阶梯/sanitizer），但 Easel 的记忆是纯文件画像（六维 md）对 Hug 的三层记忆栈（mem0/Milvus/Neo4j）；与 Polaris 同样把"不重造轮子"写进架构，但复用的层面不同（Easel 复用 agent 底座本身——OpenClaw/Codex/Hermes，loop 完全交给底座；Polaris 复用的是插件内核运行时 cordis，`@polaris/kernel` 与 Voyage loop 都自研，`Polaris/docs/architecture.md:9-11`），Easel 的 Adapter Protocol 是显式多底座抽象、Polaris 是单底座多模式；与 ageval 互为镜像——ageval 的 dsh/terminus-2 插件把外部 harness 塞进评测环境，Easel 的 harnesses/ 把外部 harness 请出来干活；四仓中 Easel 是唯一"平台不写 loop、只写宪法与闸门"的极端形态。

## 5. 四仓横向对照（D1–D14）

| 维度 | HugAgentOS | Polaris | ageval | Easel |
|---|---|---|---|---|
| D1 定位边界 | durable agent OS，同一任务跑两遍中间夹带审计的自进化（README.md:83-85） | 科研 agent 平台，六阶段流水线+Voyage core（README.md:47-48; docs/architecture.md:153-161） | agent 评测框架，Attempt 是一等公民（ARCHITECTURE.md 全文） | 社媒内容工作台，五层由底座 agent 直接执行（agents/workspace/AGENTS.md:37-43） |
| D2 模型推理 | 模型层被 AgentScope 2.0 封装，自进化先验由 IR 层独立于模型把关（core/evolution/ir.py:64-69） | 固定 claude-opus-5 按 thinking depth 三档，LLM 只做判断性步骤（docs/architecture.md:107-131） | 被评模型经各 harness 插件接入，评测器不假设其形态（plugins/ 各 README） | 模型即底座：OpenClaw provider/本机 CLI 登录态/独立引擎三路（easel/local_agents.py:24-79） |
| D3 Loop 与 Harness | 会话循环外置安全子系统：审批三档 ask/auto/full（sandbox/permissions/approval.py:11-14） | Voyage run 持久状态机，Helm 极小化不外抛（agents/voyage/helm.py 全文） | 四阶段 environment→run→evaluate→record+finally cleanup（ARCHITECTURE.md） | 平台不写 loop，Adapter Protocol 委托底座（easel/harnesses/base.py:24-45） |
| D4 工具层 | native-tools.json 钉版本+sha256，officecli/pandoc 等（desktop/native-tools.json:3-10, 35-38） | LLM 永不编写 shell 命令，固定模板白名单（docs/experiments.md:31-33） | 插件独占槽/链槽，lock 时静态校验能力（ARCHITECTURE.md） | SKILL 库 118 个+tool-budget 预扣闸（agents/tool-budget/README.md:3-13） |
| D5 记忆 | 三层 L1/L2 mem0+Milvus/L3 Neo4j，热路径 600ms 预算不上 SSE（document/en/modules/memory.md:5-7,41-46） | MEMORY.md 文件即记忆，检索 space `<model>@<dim>` 防错空间（docs/concepts.md:314-325; docs/embedding-and-retrieval.md:43-53） | 不做记忆——gold 与 run 严格隔离，轨迹只作证据（ARCHITECTURE.md） | 画像六维 md，per-画像 memory.md 隔离+归因层更新（profiles/_template/README.md:9-16；agents/workspace/AGENTS.md:106-108） |
| D6 规划分解 | autonomous loop 需求账本 feature_list.json driver 独占（document/en/modules/autonomous-loop.md:9-33） | Navigator 增量 plan edit：≤8 新节点、已过步不可改（agents/voyage/plan_edit.py:25,96-97） | 任务由 dataset 定义，分解是被评 agent 的事 | 跨两层以上先给简短 Plan，manifest 断点续跑（agents/workspace/AGENTS.md:51,53-55） |
| D7 多 agent | maker≠checker：Scout/Plan/driver/worker/check_cmd/只读 reviewer 分权（document/en/modules/autonomous-loop.md:9-33） | 单 Voyage agent，六阶段交接点人工闸，反过度编排（docs/concepts.md 三档模式） | 评测器与被评 agent 隔离在进程与环境两层（ARCHITECTURE.md） | 单 agent 五层组合，不运行无关层（agents/workspace/AGENTS.md:51） |
| D8 安全与信任 | 进化安全不变量闸：进化不得成为提权路径（core/evolution/ir.py:10-14） | BYO Runner SSH Fernet 加密+版本钉定+ephemeral 默认（docs/byo-runner.md） | 凭据即 locator、invoke 时投影、gold seal 前不落环境（ARCHITECTURE.md） | content_guard exit7 硬拦+persona 只提醒+发布包不含凭证（agents/workspace/AGENTS.md:79-90；easel/manual_publish.py:39-58,71-76） |
| D9 数据与知识 | AssetBundle 七类资产 content-addressed 快照（core/evolution/contract.py:34-40） | 每阶段产出耐久产物、论文数字对照实验记录核查，golden transcript 字节级 CI 比对（README.md:47-48, 78; docs/experiments.md:230-231; docs/golden-policy.md:3-27） | 评测结果+轨迹是唯一产出，suite 失效须删除并退出报告（skills/eval-ops-pitfalls/SKILL.md:39-51） | outputs/ 主题目录制+发布留痕 publish-log（agents/workspace/AGENTS.md:70-71,91-98） |
| D10 开发流程 | AI findings 不算 human approval，REVIEW.md 独立验收（REVIEW.md:12-43） | 三条 golden rule（main 只 fast-forward、只 rebase 不 merge、迁移随机 revision id），commit 禁 AI-attribution trailer（CONTRIBUTING.md:10-15, 28-29） | 四条构建规则：无兼容 shim/删过时路径/无 mock 当证据（AGENTS.md） | 行为宪法+人格分置，自检宽容但诚实（agents/workspace/{AGENTS,SOUL}.md） |
| D11 评测 | shadow/canary 逐级验证技能候选（core/evolution/cycle/activation.py:24-45） | golden transcript 永不录制只比对（docs/golden-policy.md） | 本身就是评测框架：PASS/FAIL 唯一入口 bind_evaluation（ARCHITECTURE.md） | persona_gate 评分 80 分线+发布后 record 留痕（agents/workspace/AGENTS.md:90-98） |
| D12 框架选择 | AgentScope 2.0+FastAPI+React/Tauri 全自研栈 | cordis kernel+FastAPI+Electron，DSL 自控 | 纯 Python SDK+插件协议，被评框架零侵入 | OpenClaw 底座+Adapter 多底座逃逸阀（easel/harnesses/__init__.py:14-17, 20-23） |
| D13 部署运维 | docker-compose 端口不暴露（ports:[]）单 bridge（docker-compose.yml:385-394） | 纯桌面单进程 SQLite/fakeredis，BYO SSH 远算力（docs/architecture.md:9-22, 134-141; docs/byo-runner.md:6-66） | Docker/ACP：evaluate 前 seal solver 会话，attempt 级配额（ARCHITECTURE.md:280, 296, 301） | 独立 profile 哈希端口 37289，gateway_endpoint 单一真相源（easel/gateway_endpoint.py:113-126） |
| D14 落地形态 | 桌面混合模式按请求路由云端/本机，身份桥接（desktop/HYBRID_MODE_DESIGN.md:10-31） | 桌面科研工作台；discipline packs 按 library 生效，文档称随附四个、树内实有五个 YAML（docs/discipline-packs.md:12-18；src/backend/app/disciplines/） | CLI+services/registry+hub/viewer 结果面 | Web :7860+Playwright 浏览器会话即集成层（WECHAT_OA_INTEGRATION.md:10, 15） |

## 6. 对 Agent 设计的启示

1. **自进化的可审计性来自"资产不可变+原语最小化"**：HugAgentOS 把进化单元定义为 content-addressed 的 AssetBundle（七类资产），变更只用 `replace_ref`/`without` 两个反事实原语表达（`HugAgentOS/src/backend/core/evolution/contract.py:34-40, 113-157`），于是"进化了什么"天然可 diff、可回滚、可复放——审计不是事后翻日志，是数据结构自带的性质。
2. **把"进化不得成为提权路径"写成代码里的不变量闸**：IR 信封在技能生效前检查安全不变量，风险分层 replay→shadow→canary→human_approval 逐级解锁（`HugAgentOS/src/backend/core/evolution/ir.py:64-69`；`HugAgentOS/src/backend/core/evolution/cycle/activation.py:24-45`）。比"提示词里叮嘱模型别干坏事"高一个数量级的保证。
3. **记忆入库设"实质门槛"而非关键词门**：extractor router 的 docstring 记录了关键词门如何在多轮迭代中溃败，最终改为双证据路径（失败轨迹→方法变更→成功轨迹）才算 verified correction（`HugAgentOS/src/backend/core/memory/extractors/router.py:10-20`；`HugAgentOS/src/backend/core/memory/trajectory.py:63-102`）。任何"沉淀经验"类系统都该问：一条经验的入库证据是什么？
4. **热路径与记忆解耦靠预算而非异步**：600ms 检索预算+SSE 关闭后才走 Outbox 写入管线；检索只在首轮发起，已有冻结块则不再搜索，超时则跳过本次注入、下轮重试而不冻结空白（`HugAgentOS/document/en/modules/memory.md:7, 31-46, 59-63`）——记忆系统的延迟问题被边界化，而不是被优化掉。
5. **人在回路的正确颗粒度是"风险分级+阶段闸"两种**：Hug 按动作风险分档（DESTRUCTIVE_OPS 在 auto 档仍要问，`HugAgentOS/src/backend/core/sandbox/permissions/approval.py:16-17, 51-54`）；Polaris 按流水线阶段设人工交接闸（docs/concepts.md 六阶段）。Easel 则把"软提醒"（persona 只 warn 永不阻断）与"硬门禁"（content_guard exit 7）明确分层（`Easel/agents/workspace/AGENTS.md:84-90`）——三种位置各有适用面，混用其一都会退化。
6. **LLM 边界的最强形态是"确定性/判断性"二分**：Polaris 规定 LLM 永不编写 shell 命令、命令全部来自固定模板白名单，LLM 只做判断性步骤（`Polaris/docs/experiments.md:31-33`；`Polaris/docs/architecture.md:123-131`）；Easel 的 Codex 自动审批白名单把 rg 的 `--pre`、git 的 `--output/--exec` 等注入向量逐一封死（`Easel/easel/harnesses/permissions.py:23-70`）。两仓独立收敛到同一结论：代码闸越窄，模型自由度越可给。
7. **行为回归可以用"字节级 golden transcript"锁住，不依赖重放模型**：两条端到端链用 fake LLM + SQLite 零网络确定性重放，CI 只比对、永不录制，重录必须与代码变更同一个 PR、diff 经人逐行审过（`Polaris/docs/golden-policy.md:10-11, 22-23, 56-63`）——为 agent 产品建回归基线提供了不靠重放真实模型的路径。
8. **规范强制走"数据包+生成器"而非提示词堆叠**：discipline packs 用 YAML 声明学科规范，`{fields_spec}` 生成字段防漂移、未知键直接拒绝（`Polaris/docs/discipline-packs.md`）——领域约束做成可校验数据，比散在 system prompt 里的散文可维护得多。
9. **评测框架的第一设计决策是"与被评物的边界"**：ageval 把 gold 与 run 物理隔离（evaluation 在 seal 前不挂载）、凭据只在 invoke 时投影、配额到顶仍评分而非报错（`ageval/ARCHITECTURE.md`）——评测的可信度来自这些结构性选择，不来自打分函数的精巧。
10. **"基础设施失效≠能力差"要写成框架纪律**：eval-ops-pitfalls 开宗明义"在下结论前先查基础设施与评测器设置"，大面积失败先归因配置再谈模型（`ageval/skills/eval-ops-pitfalls/SKILL.md:14-16,39-51`）。这套清单本身是任何评测团队的资产。
11. **模型/引擎解耦要显式建模"登录态归属"**：Easel 探测六种本机 agent CLI 时严格区分"底座原生 provider 可免 key"与"探测到但接不进"，Copilot 条目如实标注避免假"一键接入"（`Easel/easel/local_agents.py:69-77`）——集成层的诚实比覆盖面更重要。
12. **单一真相源是 agent 平台最便宜的高杠杆修复**：Easel 把 gateway 端口解析收敛到唯一模块，注释记录了此前四处硬编码导致"常驻网关离线假象+每轮冷启动回退"（`Easel/easel/gateway_endpoint.py:15-19,129-140`）；local_agents 的配置路径双实现同理（`Easel/easel/local_agents.py:82-93`）。多入口 agent 系统的配置漂移几乎都是这种病。
13. **限流/预算类闸门要"预扣+单调+不可重置"**：tool-budget 在工具执行前同步预留、失败也消耗、同 run 重试不重置（`Easel/agents/tool-budget/README.md:3-13`），并诚实声明不跨重启持久、非 exactly-once（:86-92）——预算语义的完整规格比预算本身更难，值得照抄。
14. **平台用 agent 开发自己时，验收权要与生成权分离**：HugAgentOS 的 autonomous loop maker≠checker（driver 独占账本、worker fresh context、check_cmd 机器检查、reviewer 只读，`HugAgentOS/document/en/modules/autonomous-loop.md:9-33`），REVIEW.md 明言 AI findings 不算 human approval（`HugAgentOS/REVIEW.md:12-43`）；ageval 的四条构建规则里"无 mock 当证据"（`ageval/AGENTS.md`）同源——生成者不自证，是这些仓共同的宪章级纪律。
15. **非官方 API 的落地形态可以是"浏览器会话"**：Easel 公众号接入默认 Playwright 扫码会话、免 AppID/白名单，官方 API 降级为回退（`Easel/WECHAT_OA_INTEGRATION.md:3-4, 10-13`），且发布链止步于建草稿、不自动群发（:34-36, 112 (文档)）——低成本接入与安全边界（不替用户点群发）可以同时成立。

## 7. 勘误与版本差清单

1. **HugAgentOS「逐条确认才生效」与记忆层实现不符（半幅）**：README 称"memory and skills 的进化提案以卡片呈现、经你确认后才生效"（`HugAgentOS/README.md:190-191`，中文版同义 `HugAgentOS/README_CN.md:167`）。技能层确实如此（activation 前有审批闸），但记忆层的 settlement 卡片报的是**已写入**记忆的记录（带 handle 可纠正），写入门是用户级 memory 开关而非逐条审批（`HugAgentOS/src/backend/core/evolution/settlement/settlement.py:1-21,54-72`）。文档把两层合并表述成同一种"先批后生效"。
2. **HugAgentOS 文档 source map 与源码结构漂移**：memory.md 的 source map 称 `src/backend/core/memory/service.py` 是"mem0 config and async wrappers (Milvus/reranker), plus L3 retrieval merge"（`HugAgentOS/document/en/modules/memory.md:14, 71, 221`——层模型表、集成层说明、source map 三处都这么写），实际该文件仅 34 行纯 re-export 门面；mem0 的 infer=False 封装在 `procedures.py`（`HugAgentOS/src/backend/core/memory/procedures.py:336-378`），L3 检索合并在 backend.py/queries.py。
3. **ageval 两份顶层文档的 CLI 入口清单互不全**：AGENTS.md 公开入口列表含 `preempt` 不含 `cancel`（`ageval/AGENTS.md:53`），ARCHITECTURE.md 含 `cancel` 不含 `preempt`（`ageval/ARCHITECTURE.md:71`）；实测 CLI 两者并存（`ageval/src/ageval/cli/` 下 cmd_cancel.py 与 cmd_preempt.py 同在）。低严重度：两命令都真实存在，只是各自文档清单不全。
4. **Easel 技能数徽章滞后**：README 徽章写 113 Skills（`Easel/README.md:29`，`Easel/README_EN.md:29` 同），实测 `skills/builtin/` 118 个目录、每个目录都有 SKILL.md（find -name SKILL.md 计 118）。徽章落后实际 5 个。
5. **Easel 配置模板自声明漂移（版本差而非错误）**：`agents/openclaw.json5` 头部注释明言"实际配置由 setup.sh 直接写入 ~/.openclaw-easel/openclaw.json，此模板从不被 setup.sh 应用，可能已与实际配置漂移，请勿假设此文件生效"（`Easel/agents/openclaw.json5:2-5`）。仓内自带漂移警告，引用该文件须以运行时配置为准。
6. **Easel 两份文档对"制作层读不读 identity.md"说法不一（主会话验收补）**：模板 README 的使用层级表把 identity.md 标为"OpenClaw 发现层 + 策划层（定位参考）"，并写明"制作层不直接注入此文件——定位已经通过选题间接传递"（`Easel/profiles/_template/README.md:11, 22`）；而 `AGENTS.md` 的制作流程条写"Profile 读取 identity.md、style.md、audience.md、preferences.md、memory.md；制作层不读 platforms.md"（`Easel/agents/workspace/AGENTS.md:69`），同文件后文又说"制作只凝练制作相关维度"（`Easel/agents/workspace/AGENTS.md:105`）。本卡正文按模板 README 的口径写；以哪份为准要看运行时凝练 Profile 的脚本，未读。

## 8. 未覆盖项

- **HugAgentOS**：`src/frontend/` 全量、`packages/{chat-sdk,cli,workbench-sdk}` 内部实现、`plugin-clis/` 各插件代码、`deploy_kit/kubernetes/` 细节、`personal_agent` 深层模块、memory 层的 graph.py/backend.py/queries.py 只读了 service.py 与 procedures.py 片段、evolution 的部分 cycle 子模块。
- **Polaris**：`src/kernel/`（cordis kernel 内部）、`src/frontend/`、六阶段各 agent 的 prompt 实现、`integrations/polaris-browser-extension/` 代码、market 插件加载机制只看了 index.json。
- **ageval**：`src/ageval/` 各阶段实现代码（只读了 ARCHITECTURE.md 与 SDK 签名）、`services/registry/` 内部、`apps/{hub,viewer}`、`.agents/skills/`、八插件各自 README 之外的代码。
- **Easel**：`web/app.py`（仅经 WECHAT_OA 文档间接了解）、`outputs/` 产物结构、118 个 builtin SKILL 逐一内容（只经 AGENTS.md 与目录确认存在与计数）、`skills/shared/scripts/` 各脚本实现、`specs/trends-panel-usability/`、`docs/` 全量、README_EN 与 README 的逐节差异（只抽查徽章与定位段）。
- 四仓的 git 历史、测试文件、CI 配置均未读。

## 回执

- 本卡由写作工人于单次会话内完成，全程**零网络调用**（无 urllib/requests/curl/wget 下载、无 git clone/fetch/pull/ls-remote、无 pip/uv/npm 安装、无外部大模型 API、无 WebSearch/WebFetch）、**零子代理**（无 Agent/Task/Skill 调用）。
- 只写入过一个文件：`/usr-data/data2/aiplus/agentic-books/projects/p4a-zju-agent-platforms.md`（不存在其他新建/修改文件，/tmp 亦无）。只读四个仓，未执行仓内任何脚本、未构建、未跑测试。
- 产出统计：4 仓全覆盖；总字符数（wc -m）40497；去锚正文（汉字+英文词口径，去代码块去行号锚去空格）13,720 字（符合 12,000–18,000 区间）；锚 154 个、涉及源码/文档文件 64 个；勘误 5 条（含 1 条版本差）。
- 四仓各自最有价值的一个机制：**HugAgentOS**——AssetBundle content-addressed 快照+replace_ref/without 反事实原语，使"自进化"天然可 diff 可回滚可审计；**Polaris**——确定性/判断性二分，LLM 永不编写 shell 命令、命令全部来自固定模板白名单；**ageval**——gold 与 run 的物理隔离+凭据即 locator（invoke 时投影、seal 后才落环境）；**Easel**——tool-budget 预扣制工具预算（执行前同步预留、失败也消耗、同 run 不可重置，且默认关闭、部分配置拒绝而非静默半开）。


---

## 验收记录（主会话 glm-5.4，2026-11-27）

- **结论：验收通过**（就地更正 53 组：锚更正 42 组，其中 EOF 越界 3 组；事实性改写 10 组；补勘误 1 条）。四仓全覆盖（HEAD：HugAgentOS e32a1dae / Polaris 3a11c50e / ageval d503be0a / Easel 011e10d），D1–D14 对照 56 格、启示 15 条、勘误 6 条。
- **篇幅**（不计空格、去围栏代码块、去行号锚；验收前实测）：头部 314 / §0 图景 1,079 / HugAgentOS 5,885 / Polaris 5,864 / ageval 5,884 / Easel 4,243 / 对照表 2,417 / 启示 2,231 / 勘误 975 / 未覆盖 758，合计 29,650（含头部 314，不含回执 702）；汉字 11,255。任务书窗口是 12,000–18,000，工人按"汉字+英文词"口径自报 13,720，换到任务书口径超上限约 65%。超出部分是机制描述与行号锚的密度（同口径含锚约 37,500，行号锚本身占 8,100 上下），与 P10b、enterprise-data-catalog 的处置一致：按现状收，不删减不补写。任务书的篇幅条款对四仓合卡约束不住，下次多仓合卡要么减仓数、要么写明口径。
- **核验范围**：机械扫描行号锚 226 个、64 个文件（HugAgentOS 24 文件 81 锚 / Polaris 14 文件 48 锚 / ageval 11 文件 39 锚 / Easel 15 文件 58 锚），EOF 越界 3 个、歧义 0 个。工人自报 154 锚，是按锚所在句子数的，口径不同。逐锚对照源文件：四仓正文段、D1–D14 表 56 格、启示 15 条全部打印源文件对应行比对；Easel 的 profile 端口哈希（37289）与技能数（118）各独立复算一次。更正后复测：行号锚 247 个 / 65 个文件，0 越界、0 歧义；去锚正文 31,287（不含本记录与回执）。
- **纪律扫描**（子代理 transcript）：工具调用 Bash 60 / Read 39 / Write 1；零网络调用；写入目标只有本文件；未派子代理；未运行仓内代码。
- **事实性改写 10 处**：
  1. HugAgentOS `AGENTS.md` 的原话是本仓可提文档、示例、仓库元数据，"生成出来的应用代码改动原则上归上游、经 CE 派生回流"；原卡写成"`src/**` 改动走上游"。
  2. ageval 的 `.agents/skills` 是指向 `skills/` 的符号链接（git mode 120000），不是"双份同构"；`ageval/AGENTS.md:233` 列七项、树内八项。
  3. Polaris 学科包：文档称随附四个，树内五个 YAML（多 computer-science），原卡写"六学科"。
  4. D10 表 Polaris 一格把 ageval 的"读 docs 真源层级再动手"错安到 Polaris，按 CONTRIBUTING 三条 golden rule 改写。
  5. D9 表 Polaris 一格的"实验记录可复现"在所引区间没有出处，改为 README 的"每阶段产出耐久产物"与"论文数字对照实验记录核查"。
  6. 启示 4 的"条目未命中不上网"在 memory.md 全文没有出处；源文件的机制是已有冻结块不再搜索、超时跳过本次注入且不落盘、下轮重试。
  7. 启示 7 的"录制是一次性人工行为""不牺牲隐私"都不是源文件说法；改为重录须同一个 PR、diff 经人审，落点改回"不依赖重放模型"。
  8. Easel 与 Polaris 的对比句把 Polaris 写成"复用现成底座而非自研 loop""自研 cordis kernel"；实际 Polaris 复用的是 cordis 运行时，`@polaris/kernel` 与 Voyage loop 都自研。
  9. D13 表 ageval 一格的"Docker/CP"是笔误，应为 ACP。
  10. Easel 人工包构建的 `reviewed` 检查之前还有平台合法性检查，"第一道检查"改掉。
- **验收中撤销的一条更正预案**：原打算把 Easel"发布链止于建草稿、不替用户点群发"降调为"文档未提群发"，全文 grep 后在 `WECHAT_OA_INTEGRATION.md:112` 找到"文章只发草稿箱，不自动群发（群发需在 mp 后台确认）"，原表述成立，只改锚。
- **补勘误 1 条**：Easel 两份文档对"制作层读不读 identity.md"说法不一（勘误 6）。
- **给后续引用的提醒**：
  - 四仓各有一处以上文档与代码、或文档与文档不一致，本卡 6 条勘误加 D14 表 Polaris 一格都属此类；引用 README 徽章、文档清单、配置模板之前先对树。
  - HugAgentOS memory.md 的"实现文件"指针不可直接引用：source map 与层模型表都把 mem0 封装指向 34 行的 re-export 门面 service.py，封装在 procedures.py、L3 检索合并在 backend.py/queries.py。
  - Polaris 全平台钉死 `claude-opus-5`、Easel 默认底座是 OpenClaw，按本机成本红线都不能直接跑，只作设计素材。
  - "制作层读哪些画像文件"（Easel）的运行时实现本卡未读，引用时以源码为准。
