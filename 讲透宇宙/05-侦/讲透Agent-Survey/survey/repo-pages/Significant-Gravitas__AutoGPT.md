# Significant-Gravitas/AutoGPT（仓一页）

> ★ 187819 · 深度 A · 图谱 6285 节点／14331 边 · 知识层 62 页 · 克隆 full
> **一句话定位**：自主 agent 品类始祖仓的双代并存形态——2023 年 `while True` 自主循环的 classic 一代与新一代可视化 block 图平台同仓共治，本机 Understand 队列迄今最大图谱的持有着。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **双代并存的组织学样本**：同一命题两代答案——classic 把智能放策略层（7 种 prompt 策略可插拔+组件 watchdog 兜底），platform 把智能放结构层（block 图编排+AutoMod 双审核+credits 计费），两代代码零耦合（onboarding/ONBOARDING.md L78）
- **双 LICENSE 红线**：`autogpt_platform/` 目录内一切走 Polyform Shield（限制性商业保护），目录外一切走 MIT——「既要历史遗产又要商业重启」的折中形态，抄代码前必须先过这条线（onboarding/ONBOARDING.md L10；explain/01-双代架构总览.md L19）
- **队列最大图谱**：6285 节点/14331 边/16 层/16 步 tour，1464 分析文件，是本机 understand 队列迄今最大图谱（README.md L13）
- **prompt 工程博物馆**：classic 层保留 7 种 prompt 策略——one_shot/lats/plan_execute/reflexion/rewoo/tree_of_thoughts/multi_agent_debate，2023-2024 prompt 思潮的完整采样（onboarding/ONBOARDING.md L76；CAPABILITY.md L75）
## 2 · 关键机制
- **图执行五段链路**：REST API 收图落库入队 → RabbitMQ（路由键 `graph_execution.run`）→ executor 拿 ClusterLock 按拓扑调度节点 → 逐节点执行 Block → 节点输出经 Redis 事件总线推回 WebSocket（onboarding/ONBOARDING.md L43-51；explain/03-执行编排引擎.md L9-L19）
- **进程壳+线程核的并发模型**：`ExecutionManager(AppProcess)` 只管进程级事务（线程池+双消费循环），真正的图执行逻辑在 `ExecutionProcessor`，以线程本地存储为每个工作线程持有一份实例；图级线程池/节点级 asyncio/输出处理级专用循环三层原语（explain/03-执行编排引擎.md L7、L29）
- **Blocks 注册表**：根类型是 `blocks/_base.py:456` 的 `class Block(ABC, Generic[...])`（所在文件 `_base.py` 799 行——12-10 回源码核：类占 :456–:795，:799 是模块级别名，源件的 799 指文件不指类），注册靠 `load_all_blocks()` 扫目录+`importlib.import_module` 触发类定义再收集子类，全仓 484 个 Block 子类由此进表；注意 `blocks/block.py` 不是基类所在地（onboarding/ONBOARDING.md L49）
- **队列与总线职责分离**：执行请求要可靠投递/手动 ack/独立取消通道走 RabbitMQ，执行进度是「最新即可、丢一条无碍」的广播流走 Redis Pub/Sub——按丢失容忍度选中间件（explain/03-执行编排引擎.md L35；CAPABILITY.md L68-70）
- **AgentMeta 元类自动装配**：开发者只写 `self.todo = TodoComponent()`，元类反射 `dir(self)` 收集组件属性再按 `_run_after` 偏序 DFS 拓扑排序，注册与排序全自动（CAPABILITY.md L12-13）
- **子代理资源预算三件套**：并发槽位 `max_subtasks=3` 超限直接 deny、file-ref 展开预算单引用 20 万字符/总量 100 万字符、上下文压缩阶梯（首次失败 LLM 摘要压缩，再失败整个丢弃从 DB 重建）——「防失控」的最小完备集（CAPABILITY.md L42-44）
- **credits FOR UPDATE 计费**：余额-扣费-退款原子性靠 PostgreSQL 行级锁 `(SELECT balance ... FOR UPDATE)`，代码里有一段罕见的长篇设计论证把架构决策写成注释（CAPABILITY.md L62-63）；dry-run 不真调外部服务，改用 LLM 模拟器 `simulate_block` 假装是 Block（explain/03-执行编排引擎.md L17）

## 3 · 已知问题与边界
- **本地工作树 161 个文件未提交修改（最高优先级警示）**：`git diff --shortstat` 实测 9674 插入/3794 删除，显著成分是中文注释增补（HEAD 同文件 CJK 行数为 0）；AST 终审三分=138 纯注释/23 实差/14 个 import 被删不可导入——对照上游或提 PR 前必须 `git show HEAD:<path>` 对齐（onboarding/ONBOARDING.md L80、L109；explain/01-双代架构总览.md L31；README.md L22）
- **watchdog.py 上游真 bug**：`:60 self.big_brain = True` 设错对象（组件属性非 config），「切 SMART_LLM 重想」上游从未生效，`:34` 有正确写法同文件对照（README.md L23）
- **僵尸与死件**：twitter DM 两文件整文件被注释禁用、零活代码（禁用原因是 DM API 需 Pro/Enterprise 计划）；forge Dockerfile 双重损坏（COPY 不存在的 pyproject+CMD 错路径）实际不可构建（onboarding/ONBOARDING.md L113、L115）
- **口径修正族（引用任何数字前先重数）**：compose 服务 19 非 20、Copilot 工具 38 个 Tool 类非 76、OAuth 枚举 44/落地 8 非 27 家、Google Sheets Block 36 非 41、frontend 1343 非 991（onboarding/ONBOARDING.md L123-132；README.md L27）
- **scanner 跨包根盲区**：Python import 根三个互不可见（autogpt/forge/backend），跨包根 import 200 条；自写静态分析会撞五型假边（SDK 自环/TYPE_CHECKING/stdlib 撞名/外部包同名/init 双解析）（onboarding/ONBOARDING.md L87、L111）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（16 层分层表+核心链路） | onboarding/ONBOARDING.md |
| 双代与 LICENSE 红线 | explain/01-双代架构总览.md |
| 图执行引擎五段链路 | explain/03-执行编排引擎.md |
| Blocks 生态与 484 子类注册表 | explain/04-Blocks积木生态.md |
| 质量防线与全部勘误 | explain/12-质量防线与勘误全录.md |
| 可复用工程模式（25 条能力卡） | CAPABILITY.md（a 工程模式/b 领域心智/c 工具配方等五类） |
| 状态表与勘误精选 | README.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`README.md`；`onboarding/ONBOARDING.md`；`explain/01-双代架构总览.md`；`explain/03-执行编排引擎.md`；`CAPABILITY.md`；图谱元信息 `/usr-data/data2/repos/agent-repos/repo/AutoGPT/.understand-anything/meta.json`（1464 文件@ef477ae4）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
