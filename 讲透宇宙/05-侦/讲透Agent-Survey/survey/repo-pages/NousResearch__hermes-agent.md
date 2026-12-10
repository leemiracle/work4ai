# NousResearch/hermes-agent（仓一页）

> ★ 258554 · 深度 A · 图谱 4329 节点／7720 边 · 知识层 74 页 · 克隆 shallow
> **一句话定位**："The self-improving AI agent built by Nous Research"——本地自我改进 agent 平台，跑 $5 VPS 或 GPU 集群，经 Telegram/Discord/Slack 等消息平台远程对话（onboarding/ONBOARDING.md L7）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **队列第二大图谱**：4329n/7720e/16 层/15 步 tour（786 白名单文件@69b74c15），Python 密批 17/批——批预算效率样本（README.md L11、L15）。
- **自我改进闭环实装**：从经验造技能、技能在使用中自我改进+内置 cron 定时任务投递到任意平台（onboarding/ONBOARDING.md L7）；agent/curator.py 1800 行自改进引擎（onboarding/ONBOARDING.md L78）。
- **插件四大家族**：model-providers 28 份声明式档案（含 zai=智谱、kimi-coding、deepseek 国产直连）+memory 8 家+web 8 家+能力后端（onboarding/ONBOARDING.md L57-L61）。
- **402 自动降级链**：辅助 LLM 路由器维护 "recently-402'd" 不健康 provider 缓存，余额耗尽自动换链上下家——多供应商韧性设计样本（README.md L42；onboarding/ONBOARDING.md L43）。
- **DeepSeek V4 兼容修复散落四处**：空串 reasoning_content 用空格代替、1M 上下文窗口、429 bug 修复等——V4 适配是一等公民（onboarding/ONBOARDING.md #5 L88）。

## 2 · 关键机制
- **四协议传输自注册环**：agent/transports/ 四协议（chat_completions 默认/anthropic/bedrock/codex）各占一个 api_mode，注册表在 agent/transports/__init__.py:21 `register_transport()`——"换模型不改代码"的机制底座（onboarding/ONBOARDING.md L36）。
- **auxiliary_client 辅助路由器**（5587 行）：上下文压缩/会话搜索/网页抽取/视觉分析共用一条解析链（主 provider→OpenRouter→Nous Portal→自定义端点→原生 Anthropic→直连 API key 家族）；HTTP 402 判定+识别 OpenRouter body 里 "credits"/"afford" 字样（onboarding/ONBOARDING.md L43）。
- **洋葱模型入站管线**：gateway/platforms/base.py 的 InboundMiddleware(ABC)+InboundPipeline（base.py:975 注释自证对标 Express/Koa）；腾讯元宝适配器用到极致——yuanbao.py:1065-2501 之间 18 个中间件类（Decode/ExtractFields/Dedup/RecallGuard/SkipSelf/ChatRouting 等）逐层处理 protobuf 解码到分发（onboarding/ONBOARDING.md L51）。
- **TUI RPC 面**：tui_gateway/server.py:437 `def method(name)` 装饰器注册 70 个 JSON-RPC 方法（session.*/tools.*/skills.*/voice.* 命名空间）；8 个长操作经 dispatch() 调度线程池（onboarding/ONBOARDING.md L39）。
- **terminal_tool 七种执行后端**：tools/environments/ 实际七模块（local/docker/ssh/modal/managed_modal/singularity/daytona）——README.md:25 "Six terminal backends" 是营销口径（onboarding/ONBOARDING.md L49）。
- **registry 自动发现契约**：tools/registry.py:151 中央注册表，每个工具文件模块级调 :234 `register()` 声明 schema/handler——新增工具零中央清单改动（onboarding/ONBOARDING.md L69）。
- **两条跨仓血缘级勘误**：HallucinatedCardsError（kanban_db.py:3058）防持久层捏造卡片；yuanbao.py L973-974 自认移植 OpenClaw pipeline——与本清单首仓 openclaw 血缘相通（README.md L40-L41）。

## 3 · 已知问题与边界
- **延迟 import 让静态依赖严重失真**：gateway/run.py 顶层仅 35 条、函数级 302 条；tools/mcp_tool.py 顶层项目内 import 为 0 条——读巨型模块先跑 AST 函数级清单，别信文件头（README.md #1 L26；onboarding/ONBOARDING.md #1 L84）。
- **图谱两轮基线**：onboarding/ONBOARDING.md 的锚基于 786 文件@69b74c15；meta.json 现值 2233 文件@7df3aa34（2026-11-23 重分析）——引锚前先对基线（README.md L15；图谱 meta.json）。
- **裁剪边界**：ui-tui（335 TS 前端）/web/website/skills+optional-skills（865 技能文档）/tests（1314）已裁除，前端行为只能从 tui_gateway/server.py 的 70 个 RPC 契约反推（onboarding/ONBOARDING.md L11、L99）。
- **allowlist 空名单=全部拒绝**：`["*"]` 放行全部；空列表或仅含无效项=拒绝一切；漏写与写空语义相反（onboarding/ONBOARDING.md #4 L87）。
- **计数与页数口径**：run_agent 延迟 import 实 99 处（非 82）/平台适配器 19（非 15）/RPC 70（非 87）等；DeepWiki 页数 INDEX「73 页」vs REPOS.tsv 74，引言块采后者（README.md #4 L29；onboarding/ONBOARDING.md #10 L93；讲透宇宙/05-侦/讲透AI-10K/NousResearch__hermes-agent/deepwiki/INDEX.md L4）。
- **CWD 语义按后端分裂**：local 用宿主 os.getcwd()、ssh 用 `~`、容器后端默认 /root 且静默忽略 host 路径的 TERMINAL_CWD（onboarding/ONBOARDING.md #7 L90）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透Understand队列/hermes-agent/onboarding/ONBOARDING.md（8 节 51 锚，15 步 tour 三档） |
| 回合循环/路由 | 同目录 explain/01-agent核心与回合循环.md、02-供应商路由层.md |
| 网关与平台适配 | 同目录 explain/04-网关与平台适配.md、09-qqbot与yuanbao深读.md |
| 记忆/执行环境 | 同目录 explain/08-memory八家记忆后端.md、10-执行环境七后端.md |
| 可复用模式 | 同目录 CAPABILITY.md（23 条 a7/b4/c3/d4/e5） |
| 章节全貌 | 讲透宇宙/05-侦/讲透AI-10K/NousResearch__hermes-agent/deepwiki/INDEX.md |
| 图谱元信息 | /usr-data/data2/repos/ai-trending/hermes-agent/.understand-anything/meta.json |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：讲透宇宙/05-侦/讲透Understand队列/hermes-agent/{README.md、onboarding/ONBOARDING.md、CAPABILITY.md}；讲透宇宙/05-侦/讲透AI-10K/NousResearch__hermes-agent/deepwiki/INDEX.md；图谱 meta.json。共 5 件。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）；源件内嵌的仓内源码锚（如 `transports/__init__.py:21`）系原写手逐条回源核实，本页照抄未重验。转述声明：未重跑任何基准。
