# 12 · MCP 与浏览器工具链：纯分发中枢与三层浏览器抽象

## 一、角色定位

这一篇覆盖 agent 手里两件最重的对外武器。**MCP 侧**（`tools/mcp_tool.py` 3711 行、56 个顶层函数/类）是"纯分发中枢"形态：自己不实现任何工具能力，只负责连接外部 MCP server（stdio/HTTP/SSE 三传输）、发现其工具、把它们注册进 hermes 的 tools/registry——docstring 第一段（`tools/mcp_tool.py:6-8`）写明"registers them into the hermes-agent tool registry so the agent can call them like any built-in tool"。**浏览器侧**是三层栈：`tools/browser_tool.py`（3817 行、75 个顶层函数）做会话与命令分发，`tools/browser_supervisor.py`（1457 行）做 CDP 对话框监督，`tools/browser_camofox.py`（699 行）做反检测后端；云端供应商经 `agent/browser_provider.py` 的 ABC 插件化（BrowserUse/Browserbase/Firecrawl 三家）。配套 `optional-mcps/` 目录是 Nous 官方 MCP 目录，两个 manifest 各自示范 OAuth 型与 api_key 型安装契约。

## 二、内部结构

### 2.1 mcp_tool：后台事件环 + 五类 handler 工厂

架构注释（L59-67）定义线程模型：专用后台事件环 `_mcp_loop` 跑在 daemon 线程，每个 MCP server 是环上的**长寿命 asyncio Task**（保活 transport context），工具调用协程经 `run_coroutine_threadsafe` 投递；关闭时每个 Task 自行退出 async with 块，保证 anyio cancel-scope 在**同一个 Task** 里清理（L69-71 注释强调这是 anyio 硬要求）。`MCPServerTask`（L1096）承载单个 server 全部状态。

对 agent 暴露的能力由五个 handler 工厂生成：`_make_tool_handler`（L2417，符合 registry 的 `handler(args) -> str` 分发接口）与 resources/prompts 四件（L2561/L2619/L2679/L2742）。工具 handler 内置**熔断器**（L2427-2440 注释，#10447）：连续失败超阈值直接短路让模型改道，冷却后半开放一个探测调用，成功才复位——配套 `_bump_server_error`/`_reset_server_error`（L1861/L1874）。

**401 OAuth 恢复链**是本模块最精细的部分：`_get_auth_error_types`（L1893）收集四类异常（SDK 的 OAuthFlowError/OAuthTokenError、老 SDK 的 UnauthorizedError、本仓 `tools.mcp_oauth` 的 OAuthNonInteractiveError、httpx.HTTPStatusError）；`_is_auth_error`（L1935）对 HTTPStatusError 额外判 `status_code == 401`（L1948）；`_handle_auth_error_and_retry`（L1954）四步走——问 `MCPOAuthManager.handle_401` 能否就地恢复 → 置 `_reconnect_event` 让 server Task 拆掉当前会话带新凭证重建 → 重试一次 → 仍败返回 `needs_reauth` 字典让模型停止幻觉"手动刷新"（L1965-1975 注释）。会话过期另有平行通道 `_handle_session_expired_and_retry`（L2110）。注册面：`_register_server_tools`（L3177）处理名字冲突，`register_mcp_servers`（L3316）/`discover_mcp_tools`（L3411）是外部入口，`probe_mcp_server_tools`（L3518）供 picker；关停线 `shutdown_mcp_servers`（L3584）+ `_kill_orphaned_mcp_children`（L3630）扫孤儿。

### 2.2 optional-mcps：manifest 定向安装契约

`hermes_cli/mcp_catalog.py:5-19` 写明目录政策：**"Presence in the optional-mcps/ directory = Nous approval"**，只经 PR 合入、无社区层；manifest 钉死 transport 细节、永不自动更新。两个样板：`optional-mcps/linear/manifest.yaml` 是原生 OAuth 型——Linear 远端 server 自带 OAuth 2.1 + Dynamic Client Registration，注释明说"auth.type: oauth 无 provider 字段 = native MCP OAuth（case 1）"；`optional-mcps/n8n/manifest.yaml` 是 stdio 型——git 安装（ref 钉死 + bootstrap 两条命令），`${INSTALL_DIR}` 变量安装时替换（`hermes_cli/mcp_catalog.py:49` 定义），api_key 认证两个 env，`tools.default_enabled` 列 8 个只读工具——注释解释 11 件里把 activate/deactivate 类突变操作剪掉，"casual install 得到 read-mostly safe surface"。目录定位走 `hermes_constants.py:177-193` 的 `get_optional_mcps_dir`。

### 2.3 browser_tool：会话生命周期 + 引擎分派

docstring（L1-53）定义三后端等价面：Browser Use（云、Nous 订阅默认）、Browserbase（云、直连凭证）、本地 Chromium；页面表示用 **accessibility tree（ariaSnapshot）**而非截图，天然适配无视觉 LLM。会话层：`_create_local_session`（L1625）/`_create_cdp_session`（L1638）建会话，`_get_session_info`（L1652）按 task_id 取，`_find_agent_browser`（L1752）跨平台找二进制。命令层 `_run_browser_command`（L1876）是总执行器。清理四重奏：紧急 L1195、闲置 L1246、孤儿收割 L1292（按 owner pid 判死活）、后台清理线程 L1406-1449。

引擎分派藏着降级链：`_get_browser_engine`（L637）读配置，**lightpanda 无图形渲染器**——截图前预路由到 Chrome（L3079-3086 注释），失败带警告回落（L698-795 fallback 家族）。`browser_vision`（L3048）是 vision 管线：截图落盘 → base64 → `call_llm` → 尺寸被拒时调 `tools/vision_tools` 的 `_is_image_size_error`/`_resize_image_for_vision` 缩图重试（L3244-3258）。camofox 分支在 `_is_camofox_mode()`（`tools/browser_camofox.py:1-20`：CAMOFOX_URL 指向自托管 Node 服务器包装 Camoufox——带 C++ 指纹伪造的 Firefox fork，REST API 与工具接口 1:1 映射）时整体换轨，连 eval 都有专道 `_camofox_eval`（L2904）。CDP 会话挂接 supervisor：`_ensure_cdp_supervisor`（L347）从 `tools/browser_supervisor.py` 的 SUPERVISOR_REGISTRY（L378 导入）起监督，管对话框策略（L311）与快照（CDPSupervisor L259）。

### 2.4 browser_provider：三家的 ABC

`agent/browser_provider.py:49` 的 `BrowserProvider` ABC 与第 07 篇 WebSearchProvider 严格镜像（docstring L17-20 自认 PR #25182/#25214 迁移，legacy in-tree ABC 删除、契约 bit-for-bit 保留）：抽象方法 name（L72）、is_available（L85，禁止网络调用）、三生命周期 create_session/close_session/emergency_cleanup（L90/L113/L121）。会话元数据契约（L29-37）四键：session_name（agent-browser --session 用）、bb_session_id（**legacy 键名保留**，无论哪家都存 provider 会话 ID）、cdp_url、features。三家插件各一行注册：`plugins/browser/browser_use/__init__.py:14`、browserbase L15、firecrawl L16；`browser.cloud_provider` 配置键选家。分发器因此是"纯注册表查表，无 per-provider 条件分支、无形状翻译"（L66-68 注释）。

## 三、外部连接

mcp_tool 上游消费 config.yaml 的 `mcp_servers` 块（L10-47 示例含 timeout/sampling/parallel 三类高级键），下游把工具注入 `tools/registry`；OAuth 管理双模块 `tools/mcp_oauth.py` + `tools/mcp_oauth_manager.py` 提供 PKCE 流与 token 持久化。browser_tool 上游是 toolsets 组装（browser_* 十一件工具），下游依赖 agent-browser CLI 外部二进制与 `agent/auxiliary_client.call_llm`（vision 模型调用，`_get_vision_model` L224）。两条线在部署面交汇：nix 线把 nodejs 塞进 wrapper PATH 正为 browser 工具（第 11 篇）；Windows 线 Stage-Node 软跳过时提示"browser tools will be unavailable"（install.ps1 L2112-2116）。

## 四、数据流

一次 MCP 工具调用：agent 发工具名 → registry 命中 `_make_tool_handler` 闭包 → 熔断检查 → `run_coroutine_threadsafe` 投后台环 → server Task 在长寿命 session 上 `call_tool` → 401 触发恢复链（刷新→重连→单次重试）→ 结果 JSON 回主线。一次 browser 调用：`browser_navigate` → `_get_session_info` 取/建会话（本地 Chromium 或云 provider 的 cdp_url）→ `_run_browser_command` 调 agent-browser CLI → supervisor 拦对话框 → ariaSnapshot 文本回模型；要视觉时 `browser_vision` 截图→vision LLM→缩图重试兜底。

## 五、设计决策

1. **分发中枢不造轮子**：mcp_tool 的价值全在连接/恢复/熔断这三层横切面，工具语义留给 server——这是"agent 兼容生态"与"agent 实现生态"的路线选择。
2. **401 恢复的克制**：只重试一次、失败即 needs_reauth 明示模型，避免在凭证死循环里烧 token——错误文案本身就是给 LLM 的指令。
3. **目录即审批**：optional-mcps 用文件系统存在性表达信任，比中心化 registry 简单且天然可审计；n8n 默认剪掉突变工具体现"安装面即攻击面"意识。
4. **browser 三层各自可独立演进**：supervisor 只管 CDP 会话质量、camofox 只管反检测、provider 只管云会话——换任何一层不动其余两层；ariaSnapshot 优先截图则把成本从视觉模型降到文本。

## 六、新人提示

- 加 MCP server 直接改 config.yaml 的 `mcp_servers` 块即可热发现；调超时先分清 timeout（工具调用）与 connect_timeout（连接）两个键（L14-15）。
- 排查"MCP 工具不出现"顺序：`probe_mcp_server_tools` 探测 → 看 server Task 的连接错误格式化（`_format_connect_error` L646）→ 查名字冲突被 `_register_server_tools` 改名。
- browser 排查先 `_is_local_mode`（L613）分清本地/云，再看 engine 配置——lightpanda 的截图预路由日志是常见困惑源。
- 新增云 browser 供应商照 browserbase 样板继承 ABC 四方法 + 一行注册；bb_session_id 键名是兼容包袱，别"修正"它。
- camofox 与本地 Chromium 是互斥轨道（CAMOFOX_URL 一设全走 REST），测试环境二选一，别混跑。
