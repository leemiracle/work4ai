# Hermes Agent（NousResearch）ONBOARDING

> 图谱 8708 节点 / 15581 边 / 16 层 / 16 步 tour · commit `7df3aa34`（v0.16.0）· 行号锚均经源码核实

## 1. 仓库定位与一句话本质

一句话：**自我改进的个人助理 agent——从经验造技能、使用中改进技能、跨会话建模用户，跑在任何消息平台上**（pyproject.toml L11 description 原文即此意）。Nous Research 出品（264k★），形态是"类 Claude Code 终端 + 常驻多平台消息网关 + 桌面/Web 控制台"三位一体。

三个辨识特征：**双入口共享一引擎**——终端 `hermes` 与 7×24 网关 `hermes gateway` 用同一个会话引擎 AIAgent；**技能即资产**——内置 170 张 SKILL.md（skills/ 75 + optional-skills/ 95），curator 空闲时自动审查归并自建技能；**模型即换即用**——28 个供应商插件，认证/目录/怪癖全声明式。

## 2. 架构总览：五块拼图

| 块 | 位置 | 职责 |
|---|---|---|
| Python agent 核心 | run_agent.py + agent/ + tools/ + providers/ | 会话引擎、循环、工具、模型接入 |
| 消息网关 | gateway/ + cron/ + tui_gateway/ | 25+ 平台常驻接入、定时调度、TUI JSON-RPC |
| CLI 层 | cli.py + hermes_cli/ + acp_adapter/ | 命令行、配置认证、ACP 适配 |
| 三域 TS 前端 | ui-tui/、apps/desktop、web/ | 独立 npm 域，`@/` 别名互不相同 |
| hermes-ink | ui-tui/packages/hermes-ink/ | Ink 深度改造：Yoga 纯 TS 移植 + 自有 reconciler |

体量大头是四个 god-file：gateway/run.py 15948 行、cli.py 13595 行、hermes_cli/web_server.py 10167 行、hermes_cli/auth.py 7780 行（"god-file 分解战役"进行中，§6）。

## 3. 目录地图（对照图谱 L01-L16）

- **根级**：`hermes` 262B wrapper（真身 hermes_cli.main:main）；hermes_constants.py fan-in 全仓第一（156 入边）；AGENTS.md 1172 行开发地图。
- **agent/ + tools/**：conversation_loop.py 4221 行（run_conversation L371）、curator、lsp/、providers/ 与 transports/；registry + 70+ 工具 + environments/ 六种执行环境（local/docker/modal/ssh/singularity/daytona）。
- **skills/**：19 域技能——creative（Manim/ComfyUI/信息图）、research（7 大会议 LaTeX 模板）、red-teaming、kanban 编排等。
- **gateway/**：run.py（GatewayRunner）、platforms/（29 平台文件+qqbot 包）、session.py、cron/、tui_gateway/server.py 9405 行。
- **plugins/**：模型 28 家/记忆 10 家/搜索 8 家/平台（iMessage、discord）/google_meet。
- **hermes_cli/**：main.py 11689 行、kanban_db.py 7713 行、subcommands/ 37 模块；**前端**：ui-tui、desktop 385 文件、web 17 页 + locales 16 语言 YAML。

## 4. 核心子系统

**网关**。GatewayRunner（run.py L1895）编排一切，且已是 mixin 组装体：GatewayAuthorizationMixin（authz_mixin.py L31）+ GatewayKanbanWatchersMixin（kanban_watchers.py L26）+ GatewaySlashCommandsMixin（slash_commands.py L47）。平台侧 BasePlatformAdapter（platforms/base.py L1785，handle_message 契约 L3819）统一收发与审批；FeishuAdapter L1409-4880（3471 行巨类）与 telegram.py 6096 行是复杂度极端；yuanbao.py 走中间件管线：InboundMiddleware ABC（L964）+ 19 个子类（L1085 DecodeMiddleware … L2773 DispatchMiddleware）。cron 每 60 秒 tick（scheduler.py L5、L2016）。

**runtime agent 循环**。AIAgent（run_agent.py L320，214 方法）被网关、CLI、桌面共享；主循环已抽出 conversation_loop.py：run_conversation（L371）= 模型调用→工具分发→重试回退→压缩→post-turn 钩子。工具分发入口 _execute_tool_calls（run_agent.py L4991）分 sequential/concurrent 两路，concurrent 版（L5077-5080）已是纯前向——真身在 agent/tool_executor，分解战役活化石。长对话两段式压缩；system_prompt 每会话只构建一次保前缀缓存热。

**tools**。registry.py 中央注册表（ToolRegistry L151 / register L234 / 单例 L544），工具模块级自注册。approval.py 是危险命令单一事实源（docstring L3-4）：12 条 HARDLINE + 47 条 DANGEROUS 模式（L281），detect_hardline_command L326；L195 注释注明灵感来自 Claude Code 2.1.113。code_execution_tool.py 是 PTC（L3）：写 Python 经 RPC 折叠多步工具链为单次推理。

**model-providers**。ProviderProfile（providers/base.py L39）声明式描述认证/端点/怪癖；register_provider（providers/__init__.py L53）后写覆盖前写，用户插件可热替换内置。minimax 是"一插件多实例"先例：45 行注册 3 个 profile（L10/L20/L30）。传输层四步契约 convert→build→normalize，chat_completions 是共用默认传输。

**CLI**。HermesCLI（cli.py L3083）双 mixin：CLIAgentSetupMixin（cli_agent_setup_mixin.py L22）+ CLICommandsMixin（cli_commands_mixin.py L38，import 在 cli.py L55-56）。subcommands/ 37 模块刻意只许 4 个 import _shared（cron.py L12 / mcp.py L11 / acp.py L11 / gateway.py L14）。kanban_db.py 7713 行是跨 profile 共享 SQLite 协作板（orchestrator/worker 同板认领任务）。

## 5. 关键数据流：一条消息的生命周期

以 WhatsApp 消息为例：

1. **平台入站**：adapter 收事件，经中间件链（yuanbao 型管线）或直入 handle_message（base.py L3819）；WhatsApp 先过桥接脚本 allowlist.js：空名单=拒绝所有人（L67-71 注释，issue #8389）、显式 `*` 才放所有人（L75-76）。
2. **会话路由**：GatewayRunner 按平台+发送者算统一 session_key（session.py L175/L431）；_run_agent（run.py L12758）实例化 AIAgent（L13737）。
3. **循环起转**：run_conversation（conversation_loop.py L371）接 user_message + 历史；system_prompt 已缓存复用；stream_callback 传到平台 sink（L388：TTS 可在全文生成前起音）。
4. **模型与工具**：请求经 ProviderProfile + transport 出站；assistant 带工具调用时 _execute_tool_calls（run_agent.py L4991）查 registry 分发；危险命令过 12+47 模式库。
5. **回流与后处理**：文本 delta 边生成边流回平台；工具结果回填 messages 循环直到模型不再要工具；会话落 SQLite；空闲时 curator 策展技能、memory_manager 写记忆；cron tick（scheduler.py L2016）的定时任务走同一条链。

## 6. 设计决策与取舍

- **供应链 exact-pin**：pyproject L22-27 注释写明动因——2026-05-12 "Mini Shai-Hulud" 蠕虫事件后直接依赖全 `==X.Y.Z` 锁死；requires-python 上界 `<3.14` 亦为 load-bearing。
- **god-file 与 mixin 化并行演进**：边抽边跑不大爆炸——GatewayRunner 主体 15948 行但鉴权/看板/斜杠命令已独立 mixin；run_agent 工具执行已前向 tool_executor。新功能应落新模块。
- **注册表单源真理 + 后写覆盖**：工具、provider、平台全走注册表，同名后写覆盖（register_provider L53）——热替换优先于配置开关。
- **冷启动最小化**：`hermes` 仅 262B；main.py 顶层 import 极少、大量依赖函数内延迟导入。
- **产品向取舍**：API-key 路径故意不预校验（曾拦截太多真实用户）；whatsapp 默认拒绝一切而非放行一切；desktop 的 onboarding.ts 866 行 store 巨石是已知欠债。
- **双 i18n 独立体系**：locales/*.yaml 16 语言（277 叶子键）服务 Python 侧；web/desktop 各自手写 TS（4 vs 16 语种）。

## 7. 新人上手路径（16 步 tour 择要）

- **第 1 天（步 1-2）**：README 双入口速查 → AGENTS.md（开篇即警告行数常变、以文件系统为准）→ 跑通 `hermes` setup 向导。
- **第 2-3 天（步 3-5）**：精读 run_conversation（L371）——全系统心脏；再读 registry.register（L234）与 approval 模式库。
- **第 4-6 天（步 8-12）**：通读一个平台 adapter——从 signal/whatsapp 起步，勿先啃 telegram 6096 行或 Feishu 巨类；对照 BasePlatformAdapter（base.py L1785）；skills_hub 五源安装（tools/skills_hub.py L74）。
- **前端方向（步 13-16）**：useMainApp（1123 行 god-hook）→ hermes-ink 的 yoga Node（L389）/ layoutNode（L942，绵延 731 行）→ desktop main.cjs → web 17 页。
- 铁律：依赖必须 exact-pin；提交前跑 scripts/run_tests.sh。

## 8. 常见坑与勘误

1. **`hermes` 不是包**：根文件 `hermes` 是 262B wrapper；"222 条 hermes 引用"全是 hermes_* 文件名子串噪声。三个 console 入口见 pyproject L272-275：hermes / hermes-agent / hermes-acp。
2. **AGENTS.md 行数口径过期**：标注 run_agent "~12k LOC"、cli "~11k" 是 conversation_loop 抽出前旧数（现 5348/13595）。以 `wc -l` 为准。
3. **三域 `@/` 别名互不相同**：web `@/*`→web/src/*、desktop `@/*`→apps/desktop/src/*、bootstrap-installer `@/*`→apps/bootstrap-installer/src/*——跨域复制组件须改 import。
4. **hermes-ink 是编译产物渲染库**：组件里 `_c(N)` memo 槽（Box.tsx L59 `_c(48)`、Newline.tsx L16）是 React Compiler 输出；yoga 是 Facebook Yoga 纯 TS 移植（Node L389、layoutNode L942-1673），非 WASM binding。
5. **Windows compose 安全收口与 linux 相反**：docker-compose.windows.yml L35-38 默认 `0.0.0.0`+`--insecure`，linux 版 L76 绑 `127.0.0.1` 且 L14-17 有警告——勿照抄去生产。
6. **systemd 部署已弃用**：网关内嵌调度取代；run.py L4277-4294 仅存 best-effort systemd-run 重启助手。
7. **gateway/memory_monitor.py 生产零接线**：全仓仅 tests/gateway/test_memory_monitor.py 引用，未进生产链路。
8. **powerpoint 技能是专有资产**：skills/productivity/powerpoint/SKILL.md L4 `license: Proprietary`，LICENSE.txt L1 "© 2025 Anthropic, PBC."——禁止再分发。
9. **技能卡数量口径**：内置 170 张 SKILL.md；"400+"含 skills_hub 五源（L74）在线可装扩展。
10. **scripts/hermes-gateway 是无扩展名脚本**；API-key 故意不预校验，缺 key 运行时才报错，别当 bug。
