# OpenHands/OpenHands（仓一页）

> ★ 93366 · 深度 B · 图谱 1590 节点／4310 边 · 知识层 78 页 · 克隆 symlink
> **一句话定位**：开源「AI 软件工程师数字代理」平台，正处 Legacy-V0→V1 大重构代际中途——V0 事件流架构（EventStream 兼发布订阅总线与持久化仓库）与 V1 Injector DI 应用服务器双栈同进程并存，是研究「大型 agent 平台怎么换引擎」的活体样本。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **V0/V1 双代并存是全仓主线**：V0 统一头注释 `# IMPORTANT: LEGACY V0 CODE - Deprecated since 1.0.0, scheduled for removal April 1, 2026`（`openhands/server/app.py:1`）覆盖 server/controller/core 等，但弃用≠死代码——V0 仍是 stable 主线；V1 活跃线 `openhands/app_server/` + 外部仓 software-agent-sdk，新功能一律进此（onboarding/ONBOARDING.md L15-16）
- **双栈物证链四条可复核**：`openhands/server/app.py:102` 把 v1_router 挂进 V0 app 双代同进程；`openhands/server/routes/conversation.py:42` 的 `_is_v1_conversation` 运行时按会话 ID 是否 UUID 判代分流；docker-compose 主容器跑 V0、`:11-12` AGENT_SERVER_IMAGE_* 注入 V1 agent-server 侧车；`openhands/storage/settings/file_settings_store.py:27` 硬编码 `v1_enabled = True`（onboarding/ONBOARDING.md L21-24）
- **事件溯源作为一等架构**：决策=Action、反馈=Observation，EventStream（`openhands/events/stream.py:43`）上挂步进/回放/审查/成本统计；跨代际共享层 events/io/storage/memory/microagent/llm 无 V0 头注释——「拆的是编排，留的是数据格式」（onboarding/ONBOARDING.md L9、L17）
- **安全发现密度罕见**：安全十处含反馈轨迹外传硬编码网关、secrets.json 明文序列化、沙箱镜像双空密码+NOPASSWD、docker.sock 直挂（onboarding/ONBOARDING.md L62-68）

## 2 · 关键机制
- **事件宇宙三枚举即词汇表**：ActionType 27 值（会话/文件/执行/浏览器/MCP/协作/生命周期/Git/记忆/管理十族）、ObservationType 21 值、AgentState 12 态（`openhands/core/schema/`，explain/04-eventstream-core.md L8、L12）
- **add_event 是全仓最热写路径**：拒绝已有 ID（防 handler 回灌死循环的 ValueError 错误消息即架构文档）→锁内分配递增 ID→写前脱敏（`<secret_hidden>` 递归替换，顶层系统字段豁免）→超 1MB 告警→落 FileStore→按订阅者字典序分发（explain/04-eventstream-core.md L16、L35）
- **per-callback 单工作线程池**：subscribe() 为每回调建 max_workers=1 专属线程池+专属事件循环——订阅者内天然串行、彼此并行，免锁消解「controller 慢不能阻塞 memory」（explain/04-eventstream-core.md L16、L34）
- **V1 组合根 11 类注入器**：`openhands/app_server/config.py:109` 起 event/sandbox/sandbox_spec/app_conversation 三件套/user/jwt/httpx/db_session 等，config_from_env 按环境装配，端点经 FastAPI Depends 消费；与 V0 全局单例（shared.py 模块级副作用）相反（onboarding/ONBOARDING.md L34-36）
- **condenser 家族恰 10 实现**：`openhands/memory/condenser/impl/` 的 conversation_window 双游标双口径/llm_summarizing/llm_attention/structured_summary/amortized_forgetting/observation_masking/browser_output/recent_events/pipeline/no_op，mypy.ini 专为它开 override 豁免（onboarding/ONBOARDING.md L56）
- **V1 编排心脏是巨石服务**：`live_status_app_conversation_service.py` 1714 行 37 方法，`:103` 内嵌 PLANNING_AGENT_INSTRUCTION 提示词（onboarding/ONBOARDING.md L38）；V0/V1 共享的 `conversation_memory.py` 898 行单类 12 方法承载事件→消息转换，压缩经 CondensationAction 表达（ID 列表与区间 XOR 互斥多态）（onboarding/ONBOARDING.md L57）

## 3 · 已知问题与边界
- **feedback 轨迹外传**：`openhands/server/routes/feedback.py:56` 收全轨迹，httpx.post 直发 `:29` 硬编码 `share-od-trajectory-...gateway.dev`——点反馈即全对话出境（onboarding/ONBOARDING.md L62）
- **secrets.json 明文**：`openhands/storage/secrets/file_secrets_store.py:35` 以 `expose_secrets: True` 绕掩码序列化真实令牌（onboarding/ONBOARDING.md L63）
- **沙箱提权零阻力**：Dockerfile.j2 `:88` NOPASSWD:ALL、`:90`/`:92` openhands 与 root 双双 `passwd -d`、`:94` 改 PAM；`docker-compose.yml:23` docker.sock 直挂可控制宿主 Docker（onboarding/ONBOARDING.md L66、L68）
- **agent-server 镜像版本两处不同步**：compose 默认 `1.12.0-python` vs `openhands/app_server/sandbox/sandbox_spec_service.py:16` 钉死 `1.14.0-python`（onboarding/ONBOARDING.md L23）
- **Linear 模板逐字拷贝 Jira**：连首句没改（md5 相同）；resolver 22 模板生产消费方全在被裁 enterprise/；图谱 scanner 盲区账另见 stdlib 同名假边+PEP420（README.md L17-18）
- **上手红线**：仓根 `.env.zhipu`（367 字节）是用户本地凭据残留，勿读勿改勿删；勿扩 V0 文件（头注释明示 avoid extending）；同一批 markdown 文件 V0 称 microagents、V1 称 skills（onboarding/ONBOARDING.md L89、L92、L26）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（双代主线+16 层排布） | onboarding/ONBOARDING.md |
| V0/V1 双栈逐文件物证 | explain/01-v0-v1-dual-stack.md |
| 事件流核心（三枚举+add_event） | explain/04-eventstream-core.md |
| V1 Injector DI 与组合根 | explain/02-app-server-injector.md |
| 记忆与 condenser 十实现 | explain/07-memory-condenser.md |
| 安全分析器与十处发现 | explain/10-security-analyzers.md |
| 章节全貌（78 页 wiki） | deepwiki/INDEX.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`README.md`；`onboarding/ONBOARDING.md`；`explain/04-eventstream-core.md`；图谱元信息 `/usr-data/data2/repos/agent-projects/OpenHands/.understand-anything/meta.json`（638 文件@4dfcd681）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
