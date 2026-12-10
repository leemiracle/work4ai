# browser-use/web-ui（仓一页）

> ★ 16650 · 深度 B · 图谱 117 节点／279 边 · 知识层 35 页 · 克隆 symlink
> **一句话定位**：browser-use 官方 Gradio 网页控制台——把框架（requirements 锁 `browser-use==0.1.48`）的浏览器 agent 能力包装成网页应用：网页里配置 LLM 与浏览器、下发任务、观看回放；另附 DeepResearchAgent 研究产品线。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **与主框架纯消费关系的干净分层**：28 个 py 文件不含任何 DOM 提取/推理实现，全部继承 browser-use 类（`CustomBrowser(Browser)`、`BrowserUseAgent(Agent)`），只做封装配置、注册扩展动作、搭界面（onboarding/ONBOARDING.md L7）
- **Gradio 大型应用的架构样本**：WebuiManager 状态中枢→五 Tab 组件→interface.py `create_ui` 总装→默认 7788 启动；run 按钮 inputs 传全部注册组件——设置值被运行时读取的机制即此（onboarding/ONBOARDING.md L14、L21）
- **pydantic v1/v2 同名覆盖的求生技巧**：browser-use 0.1.48 的 ActionModel 是 v1 系，`create_model` 必须配 v1 才能注册进动作表——误「清理」此导入会把 v1 悄悄变 v2 致注册失败（onboarding/ONBOARDING.md L46）
- **双引擎产品线并存的隔离样本**：BrowserUseAgent 与 DeepResearchAgent（1261 行自包含，StateGraph 三节点）复制而非抽象，update_mcp_server 双 Tab 重复实现仅差异关哪个连接（onboarding/ONBOARDING.md L30、L48）

## 2 · 关键机制
- **DeepResearchAgent 三节点图**：`plan_research/execute_research/synthesize_report`；`asyncio.Semaphore` 限流并行开多浏览器；`_load_previous_state`+恢复 plan 支持断点续跑；`_stop_lingering_browsers` 清残留实例（onboarding/ONBOARDING.md L30）
- **mcp_client Schema→pydantic 重建**：`create_tool_param_model` 把工具 JSON Schema 递归转 pydantic 模型，resolve_type 覆盖 enum/嵌套对象/联合类型；无 schema 按 `_run` 签名兜底（onboarding/ONBOARDING.md L31）
- **llm_provider 唯一工厂**：先校验 `{PROVIDER}_API_KEY`（ollama/bedrock 豁免）再按 14 个显式分支构造 LangChain Chat 实例；DeepSeek-R1 双子类——OpenAI 版绕过 LangChain 直连提取 reasoning_content、Ollama 版切 `<think>`（onboarding/ONBOARDING.md L32）
- **startswith("mcp") 分发**：注册名统一 `mcp.{server_name}.{tool.name}`，CustomController.act 里 `mcp` 前缀动作直接 ainvoke、其余走父类 registry——简单但自定义动作以 mcp 开头会被误路由（onboarding/ONBOARDING.md L24、L47）
- **协议按模型库选择**：`_set_tool_calling_method` 无工具支持模型走 raw、ChatOpenAI/Azure 走 function_calling、Gemini 走 None；run 用 SignalHandler 实现 Ctrl+C 暂停/恢复（onboarding/ONBOARDING.md L29）
- **产物全落 ./tmp/ 无数据库**：UI 设置时间戳 JSON、browser-use 四类产物（录屏 .webm/trace/历史/下载）、deep research 三件（research_plan.md+search_info.json+报告）；tmp/data/results 均在 .dockerignore，容器重启即失（onboarding/ONBOARDING.md L37-42）
- **求助回路**：`ask_for_assistant`→`bu_response_event`→等用户作答后继续（onboarding/ONBOARDING.md L25）

## 3 · 已知问题与边界
- **distutils 已废弃**：`from distutils.util import strtobool`——PEP 632，Python 3.12+ ImportError（onboarding/ONBOARDING.md L70）
- **源码自曝的组件 ID 错位**：deep_research_agent_tab.py:66 注释直言 component ID seems misnamed——变量 `max_query` 的 label 实为 "Research Save Dir"，按 ID 语义查代码必被误导（onboarding/ONBOARDING.md L72）
- **stop 死引用**：引用 `deep_research_agent.max_iteration` 但注册字典无此 ID，无任务时点 Stop 抛 KeyError；tests/ 四文件 0 个 assert（冒烟脚本非自动化测试）（onboarding/ONBOARDING.md L73-74）
- **计数勘误三处**：agent_settings_tab 实注册 22 控件非 20；供应商 14 个显式分支非 15；动作分发在 custom_controller.py L126 非 L127（L127 是注释行）（onboarding/ONBOARDING.md L78-80）
- **namespace package 打包陷阱**：src/agent 两目录无 `__init__.py` 靠隐式命名空间包——仓根启动可 import，setuptools find_packages 抓不到（onboarding/ONBOARDING.md L49）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（12 层五段+核心链路） | onboarding/ONBOARDING.md |
| BrowserUseAgent 主循环与信号处理 | explain/browser-use-agent.md |
| 主 Tab 全生命周期 | explain/browser_use_agent_tab.md |
| 自定义动作与 MCP 注册 | explain/custom-controller.md＋explain/mcp-client.md |
| LLM 工厂 14 分支 | explain/llm-provider.md |
| 状态中枢与五 Tab 总装 | explain/webui_manager.md＋explain/webui.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`onboarding/ONBOARDING.md`；图谱元信息 `/usr-data/data2/repos/browser-use/web-ui/.understand-anything/meta.json`（37 文件@61962296）。本仓深资产目录无 README.md，深读走 explain 系列。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
