# hermes-agent 新手入门（ONBOARDING）

> 基于仓库 git commit `69b74c15a324fcac460b5a143e5662036dae6387`（2026-05 快照）的 understand 图谱（4329 节点 / 7720 边 / 16 层 / 15 步 tour）写成。所有行号锚均经 `grep -n` / `wc -l` 实证。

## 一、一页总览

**hermes-agent 是 Nous Research 出品的"自我改进"本地 agent 平台**（README.md:14 "The self-improving AI agent built by Nous Research"）：Python 单体本体 + Node 前端，跑在 $5 VPS 或 GPU 集群上，通过 Telegram/Discord/Slack/WhatsApp 等消息平台远程对话（README.md:23）。三大卖点：闭环学习（从经验造技能、技能在使用中自我改进）、内置 cron 定时任务投递到任意平台（README.md:25）、六种终端后端从本地 Docker 到 Serverless（README.md:27，代码层实际七种执行环境，见第八节勘误）。

**代码形态**：根目录平铺巨型模块——`cli.py` 15308 行、`run_agent.py` 4616 行（`AIAgent` 类本体约 4072 行，run_agent.py:327 起至 4400 行 `main()` 之前）、`hermes_state.py` 3314 行；子系统进目录：`agent/`（会话引擎+传输层）、`tools/`（工具面）、`gateway/`（消息网关）、`hermes_cli/`（CLI 骨架）、`tui_gateway/`（TUI RPC 服务）、`plugins/`（插件四大家族）、`providers/`（供应商注册表）。三个 console scripts 入口定义在 pyproject.toml:214-217：`hermes`（hermes_cli.main:main）、`hermes-agent`（run_agent:main）、`hermes-acp`（acp_adapter.entry:main）。

**图谱裁剪说明**（.understandignore）：本图谱聚焦 Python agent 核心。`ui-tui/`（335 个 TS 文件的 Ink TUI 前端）、`web/`、`website/`（营销站）、`skills/`+`optional-skills/`（865 个技能文档文件，SKILL.md 形态与代码图谱正交）、`tests/`（1314 个测试文件，裁掉才进 40 批预算）均已裁除。TUI/Web 前端行为只能从 `tui_gateway/server.py` 的 RPC 契约反推。

## 二、架构分层（16 层层序）

图谱 16 层从外到内构成五带：

| 带 | 层 | 内容 |
|---|---|---|
| 交付带 | L01-L02 | 工程配置打包（pyproject/Dockerfile/s6-overlay/Nix flake）与安装 CI（install.sh/install.ps1 + .github 14 条 workflow） |
| 引擎带 | L03 | 会话心脏：cli.py/run_agent.py 入口、conversation_loop 4606 行主循环、system_prompt/prompt_builder、agent/lsp 子系统 |
| 数据面带 | L04-L05 | Provider 传输（transports 四协议+九家专有适配器+凭据池限流）与上下文记忆（压缩引擎/Curator 自改进/八类能力 ABC 契约） |
| 工具带 | L06-L07 | 工具中枢（tools/registry + 3711 行 mcp_tool + terminal_tool 七执行环境 + 文件/浏览器自动化）与技能媒体集成工具面 |
| 服务与生态带 | L08-L16 | gateway 网关（18913 行 run.py + 15+ 平台适配器）、TUI/ACP 接入、插件四大家族（model-providers 28 份档案/memory 8 家/web 9 家/能力后端）、CLI 配置认证（config.py 5860 行/auth.py 7988 行）、30+ 子命令运维面、i18n 与文档 |

分层有一条清晰的主线：**L03 引擎把"模型调用"委托给 L04 传输、把"工具执行"委托给 L06-L07 工具带、把"常驻多平台"委托给 L08 网关；L10-L13 插件全部经 L05 的注册表契约装配**——改任何一层前先确认它在契约的哪一侧。

## 三、核心链路：一次 agent 回合

**入口分叉**。装好后 `hermes` 命令进 hermes_cli/main.py:11286 的 `main()`（全文件 14309 行，argparse 子命令树 174 个 `add_parser` 调用，分发 chat/gateway/kanban 等 30+ 命令）；开发态直接跑 `hermes-agent` 即 run_agent.py:4400 的 `main()`；根目录 `hermes` 壳脚本（#!/usr/bin/env python3）只是转发到 `hermes_cli.main:main`。配置由 hermes_cli/config.py（5860 行）加载 `~/.hermes` 下的 config.yaml，认证状态在 hermes_cli/auth.py（7988 行）。

**会话主循环**（run_agent.py:327 `class AIAgent:`，约 4072 行的巨型类）：

1. `agent_init` 完成 60+ 参数初始化（agent/agent_init.py）；
2. `system_prompt` + `prompt_builder`（agent/system_prompt.py、agent/prompt_builder.py:263 的 `TOOL_USE_ENFORCEMENT_MODELS` 按模型家族强制工具调用格式）组装提示词；
3. `conversation_loop`（agent/conversation_loop.py，4606 行）驱动流式回合：调 LLM → 解析工具调用 → `tool_executor` 并发执行 → 结果回灌；
4. 模型调用走 `agent/transports/` 四协议自注册环：`chat_completions`（默认）/`anthropic`/`bedrock`/`codex` 各占一个 api_mode，注册表在 agent/transports/__init__.py:21 `register_transport()`——这是"换模型不改代码"的机制底座；
5. 长会话由 `context_compressor`（agent/context_compressor.py:1977 行）用辅助模型摘要中部轮次保护头尾上下文。

**两个常驻形态**与 CLI 并列：消息网关 gateway/run.py:18417 `async def start_gateway()`（18913 行全仓最大文件，起全部平台适配器）；TUI 服务 tui_gateway/server.py:119 `_methods` 字典 + :437 `def method(name)` 装饰器注册 **70 个 JSON-RPC 方法**（session.*/tools.*/skills.*/voice.* 等命名空间，grep 实证 70 个 `@method(`），Ink TUI 前端经 stdio JSON-RPC 消费。阻塞超过秒级的长操作（browser.manage、cli.exec、session.compress 等 8 个）经 server.py:477 `dispatch()` 调度到线程池，避免卡死分发循环（server.py:147 `_LONG_HANDLERS`）。

## 四、关键子系统

**auxiliary_client——辅助 LLM 路由器（agent/auxiliary_client.py，5587 行）**。头部 docstring（:1-47）写明设计：上下文压缩、会话搜索、网页抽取、视觉分析等"边角任务"共用一条解析链（主 provider → OpenRouter → Nous Portal → 自定义端点 → 原生 Anthropic → 直连 API key 家族），避免每个消费者重复 fallback 逻辑。**402 降级是核心资产**：provider 余额耗尽返回 HTTP 402 时自动换链上下家重试；:2120 起维护 "recently-402'd" 不健康 provider 缓存（:2240 `if status == 402:` 判定 + :2243 识别 OpenRouter 402 body 里的 "credits"/"afford" 字样），长会话不再反复烧 doomed 402 RTT。

**providers——声明式供应商注册表（providers/__init__.py:191 行）**。懒发现：首次调 `get_provider_profile()`/`list_providers()`（:65-79）才触发 :140 `_discover_providers()`，扫描仓库 `plugins/model-providers/` 与 `$HERMES_HOME/plugins/model-providers/`（用户插件同名覆盖内置，last-writer-wins）。档案本体 `ProviderProfile` 定义在 providers/base.py:39。

**mcp_tool——纯分发中枢（tools/mcp_tool.py，3711 行）**。MCP 服务器发现、schema 转换与分发：:3232/:3269 向工具注册表注册 mcp 系工具，:3411 `discover_mcp_tools()` 枚举可用工具。特征是"零顶层项目内 import"——config/env_loader/oauth/registry/osv_check 全部函数级延迟导入（分析期 scanner 实证顶层 import 为 0 条），典型的分发中枢形态。

**terminal_tool——七种执行后端（tools/terminal_tool.py:1127 `_create_environment()`）**。docstring 列 "local"/"docker"/"singularity"/"modal"/"daytona"/"ssh" 六类，但 modal 有 direct/managed 两种形态（:2357-2390 分支），`tools/environments/` 下实际七个后端模块（local.py/docker.py/ssh.py/modal.py/managed_modal.py/singularity.py/daytona.py）——README.md:25 说 "Six terminal backends" 是营销口径，代码是七模块。

**gateway——15+ 平台适配器（gateway/platforms/）**。base.py:888 `InboundContext` + :944 `InboundMiddleware(ABC)` + :972 `InboundPipeline` 组成洋葱模型入站管线（对标 Express/Koa pipeline/engine.ts，base.py:975 注释自证）；`BasePlatformAdapter` 基类约 97 个方法（grep 实证），Telegram/飞书/微信/企微/QQ/Slack/Signal/Matrix/邮件/SMS/whatsapp/dingtalk/bluebubbles/homeassistant/webhook 等 19 个文件继承它（gateway/platforms/ 下 grep `BasePlatformAdapter`）。腾讯元宝适配器 gateway/platforms/yuanbao.py 把入站管线用到极致：:1065-2501 之间 **18 个中间件类**（Decode/ExtractFields/Dedup/RecallGuard/SkipSelf/ChatRouting/AccessGuard/AutoSetHome/ExtractContent/PlaceholderFilter/OwnerCommand/BuildSource/GroupAtGuard/GroupAttribution/ClassifyMessageType/QuoteContext/MediaResolve/Dispatch）逐层处理 protobuf 解码到分发。

## 五、插件生态

插件加载机制在 hermes_cli/plugins.py（`PluginManifest` + 各 `register_*` 系列，20+ 个注册目标全部函数级延迟 import）。四大家族 + 独立功能插件：

- **model-providers 28 份声明式档案**（plugins/model-providers/，每家一个 `ProviderProfile` + plugin.yaml 清单，find 实证 28 个 plugin.yaml）：OpenAI 系（openai-codex/copilot/copilot-acp）、Anthropic、Gemini（gemini/qwen-oauth）、云厂（bedrock/azure-foundry/alibaba/alibaba-coding-plan/minimax/stepfun/xiaomi/nvidia）、聚合器（openrouter/novita/arcee/gmi/huggingface/kilocode/opencode-zen/ollama-cloud/xai）与国产直连（zai=智谱、kimi-coding=Kimi、deepseek、custom）。发现机制见第四节 providers 条目。
- **memory 8 家记忆后端**（plugins/memory/：mem0/honcho/hindsight/holographic/byterover/openviking/retaindb/supermemory），经 agent/memory_provider.py 契约接入 memory_manager（agent/memory_manager.py:640 行编排内置+外部 provider）。
- **web 8 家搜索供应商**（plugins/web/：brave_free/ddgs/exa/firecrawl/parallel/searxng/tavily/xai），tools/web_tools.py 分发到插件注册的供应商。
- **能力后端**：plugins/browser 三家云浏览器、plugins/image_gen 五家图像生成、plugins/video_gen 两家视频生成、plugins/context_engine 上下文引擎插件发现——全部由 L05 的注册表装配。
- **独立功能插件**：plugins/google_meet 实时语音会议、plugins/teams_pipeline 会议摘要管线、plugins/spotify、plugins/disk-cleanup、plugins/security-guidance、plugins/observability（Langfuse）、plugins/hermes-achievements 成就系统、plugins/kanban+example-dashboard 看板、plugins/dashboard_auth。

平台插件另有 8 家（plugins/platforms/：discord/google_chat/irc/line/mattermost/ntfy/simplex/teams），与 gateway/platforms 内置适配器共用 `PlatformAdapter` 契约——内置走 Python 继承，插件走 manifest 注册，两轨并行。

## 六、数据与契约

理解 hermes 的四类"隐形契约"，改动才不踩空：

1. **registry 自动发现**：tools/registry.py:151 `ToolRegistry` 中央注册表，每个工具文件在模块级调 :234 `register()` 声明 schema/handler/toolset 归属与可用性检查；registry.py 头注释（:1-13）画出环形 import 安全链 `tools/registry.py ← tools/*.py ← model_tools.py ← run_agent.py/cli.py`。新增工具=写文件+模块级注册，零中央清单改动。
2. **延迟 import 分发中枢形态**：hermes 大量巨型模块（cli.py、gateway/run.py、hermes_cli/auth.py、tools/mcp_tool.py、tui_gateway/server.py）把项目内依赖全部下沉到函数级 import——AST 实证 gateway/run.py 顶层仅 35 条、函数级 302 条。这是启动速度与可选依赖解耦的手段，但也意味着静态阅读 import 块会严重低估真实依赖面（见第八节坑 1）。
3. **console scripts 三入口**（pyproject.toml:214-217）对应三种运行形态：CLI（hermes）、裸 agent（hermes-agent）、编辑器 ACP（hermes-acp→acp_adapter/entry.py，其中 hermes_bootstrap 必须第一个 import 以先行 UTF-8 stdio）。
4. **Nix 交付**：flake.nix 采用 pyproject-nix + uv2nix + pyproject-build-systems 全家桶（flake.nix:9-26），nix/ 下 hermes-agent.nix/tui.nix/web.nix 拆包，overlays.nix+nixosModules.nix 支持系统级部署——Docker（Dockerfile+s6-overlay）之外的第二条可复现交付线。

## 七、新人路线（按 15 步 tour 分三档）

**第一档·建立地图（tour 1-3）**：读 README.md 双语与 AGENTS.md 认识定位 → pyproject.toml:214 三入口 + 根目录 `hermes` 壳 → install.sh/install.ps1 两条安装线与 Dockerfile/Nix 交付 → 从 cli.py 与 hermes_cli/main.py:11286 `main()` 走 argparse 子命令树 → hermes_cli/config.py 配置加载。此档目标：能回答"命令从哪进、配置从哪读"。

**第二档·打通心脏（tour 4-10）**：run_agent.py:327 `AIAgent` → agent/conversation_loop.py 主循环 → agent/transports/__init__.py:21 四协议注册环 → agent/auxiliary_client.py 辅助链与 402 降级 → agent/context_compressor.py 压缩与 agent/curator.py:1800 行自改进 → tools/registry.py:151 注册表 → tools/mcp_tool.py MCP 分发 → tools/terminal_tool.py:1127 七执行环境 → tools/file_tools.py+fuzzy_match.py:860 行编辑面与 checkpoint 回滚 → tools/browser_tool.py:3817 行浏览器自动化 → tools/skills_hub.py:360 `SkillSource` 十类技能源与 skills_guard 安全扫描。此档目标：能追踪"一条消息如何变成一次工具调用"。

**第三档·服务与生态（tour 11-15）**：gateway/run.py:18417 `start_gateway()` 会话管理/投递路由/钩子 → gateway/platforms/base.py 洋葱管线与 97 方法基类 → tui_gateway/server.py 70 RPC 与 acp_adapter 会话 CRUD/fork → hermes_cli/plugins.py 插件加载与四大家族 → hermes_cli/kanban_db.py:7012 行 SQLite 看板内核 + proxy 本地 OpenAI 兼容代理 + hermes_cli/web_server.py:4957 行仪表盘 → scripts/release.py CalVer 发版与 run_tests_parallel.py。此档目标：能定位"常驻服务与插件各自装配在哪"。

## 八、坑与勘误（分析期实证）

1. **scanner Python 深盲区——延迟 import 让静态依赖严重失真**。分析期 scanner 对 gateway/run.py 顶层只采到个位数边；AST 重扫实证顶层 35 条 + **函数级 302 条**；tools/mcp_tool.py 顶层项目内 import 为 **0 条**（全部函数级）；tools/approval.py 顶层仅 2 条、7 个依赖全延迟；tui_gateway/server.py 约 48 个模块经函数级惰性 import（顶段只见 5 条）。**读任何巨型模块先跑 AST 函数级 import 清单，别信文件头**。
2. **README 六后端 vs 代码七模块**：README.md:25 "Six terminal backends"，但 tools/environments/ 实际七后端文件（modal 拆 modal.py+managed_modal.py）；terminal_tool.py:1131 docstring 也只列六类 env_type，managed 形态藏在 TERMINAL_MODAL_MODE 分支（:2357-2390）。
3. **文档状态标签滞后于实现**：plugins/hermes-achievements/docs/achievements-performance-spec.md 头部自称 "Status: Draft (no code changes yet)"，但 dashboard/plugin_api.py L149-262 已落地 snapshot/checkpoint 全套——评论文档先对代码，别信状态标签。
4. **allowlist 空名单=全部拒绝**：agent/plugin_llm.py:183 `_coerce_allowlist()` 语义三分——`["*"]` = 放行全部；缺省/非列表 = (None) 不设限；**空列表或仅含无效项 = frozenset() 且 allow_any=False = 拒绝一切**（:197 返回空集），且 _resolve_trust_policy 缺 config 时默认 default-deny（:205）。给插件配 LLM 信任面时，漏写与写空语义相反。
5. **DeepSeek V4 兼容修复散落四处**：agent/agent_runtime_helpers.py:1959 "DeepSeek V4 Pro rejects empty-string reasoning_content"（用空格代替空串，:1984）、agent/chat_completion_helpers.py:893 "V4 Pro tightened validation and rejects empty content"、agent/auxiliary_client.py:3976（V4 按 text-only 处理视觉旁路）、agent/model_metadata.py:183-185（V4 家族 1M 上下文窗口、旧名映射到 deepseek-v4-flash 双模式）、agent/nous_rate_guard.py:212（V4 Pro 429 bug 修复场景）、agent/usage_pricing.py:403（deepseek-v4-pro 计价条目）。V4 适配是一等公民而非边缘 patch。
6. **kanban daemon 已弃用但留壳**：hermes_cli/kanban.py:2196 `def _cmd_daemon` "Deprecated — the dispatcher now runs inside the gateway"，保留 stub 是为了让 systemd 单元里的旧命令拿到迁移提示而非 "no such command"；`--force` 逃生舱故意不写进 --help，防止双 dispatcher 打同一 kanban.db。新部署一律走 gateway 内嵌 dispatcher。
7. **CWD 语义按后端分裂**：tools/terminal_tool.py:1027-1057——local 后端用宿主 `os.getcwd()`，ssh 用 `~`，其余容器后端默认 `/root`；容器后端会**静默忽略** host 路径或相对路径的 TERMINAL_CWD（:1058 "Ignoring TERMINAL_CWD=... host/relative path won't work in sandbox"），除非显式开 TERMINAL_DOCKER_MOUNT_CWD_TO_WORKSPACE 把宿主路径重映射到 /workspace。排查"容器里找不到文件"先看这条日志。
8. **stdilb 名字碰撞假边两例**：gateway/platforms/whatsapp.py 的 `import signal` 被静态分析误解析为同目录 signal.py（SIGTERM 用法证实是 stdlib）；gateway/platforms/email.py:19 不得不 `import email as email_lib` 避开与自身同名。做依赖分析时这两个名字必须人工甄别。
9. **扩展名欺骗**：根目录 `hermes` 无扩展名实为 Python 壳脚本；cli-config.yaml.example 被 scanner 标为 example 语言实为 YAML；.envrc 是 direnv DSL。文件类型判定看内容首行别看后缀。
10. **tui_gateway RPC 方法数口径**：`@method(` 装饰器注册实证 **70 个** JSON-RPC 方法（tui_gateway/server.py 全文 grep），另加 event 通知通道（:390）。若见到"87 RPC"说法，是把长操作池化清单或事件混计的口径。

---

### 附：裁剪边界备忘

本图谱不含：ui-tui/（335 TS 文件前端本体）、web/、website/、skills/ 与 optional-skills/（技能内容域）、tests/（1314 文件）。讨论前端组件实现、技能提示词内容、测试覆盖时需回原仓；图谱中 tui_gateway/server.py 的 70 个 RPC 方法名是前端契约的最权威侧写。
