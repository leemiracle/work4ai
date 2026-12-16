# explain 06 · tools 参考工具集与 tests 夹具链：模型的双手与服务器的安检门

## 角色定位

两块互补的支撑层：`gpt_oss/tools/`（9 文件）给模型可调用的参考工具——simple_browser/apply_patch/python_docker；`tests/`（4 文件）+`tests-data/`（2 金样例）用夹具链把 Responses API 服务器架进 pytest。MCP 服务器（`gpt-oss-mcp-server/`）是 tools 的直接消费者。

## 内部结构

工具侧抽象在 `tool.py:28` 的 `Tool(ABC)`：name 属性、`_process(message)` 异步生成器（:70）、instruction 提示词。`SimpleBrowserTool`（`simple_browser_tool.py:319`）实现三动作：`search`(:456)/`open`(:481)/`find`(:538)，配 `SimpleBrowserState`(:277) pydantic 状态与 `Tokens`(:90) 预算；检索后端在 `backend.py` 抽象 `Backend` 基类下有 Exa/YouCom 两实现；`page_contents.py` 做 BeautifulSoup→清洗→Markdown 正文抽取（含 ar5iv 换源救数学）。`apply_patch.py` 是自包含伪 diff 补丁器（配 `apply_patch.md` 提示词规范：最小改动/禁版权头/禁桩实现）。`python_docker/docker_tool.py` 默认 python:3.11 容器无状态执行。测试侧 `conftest.py` 三级夹具：`harmony_encoding`（session 级）→`mock_infer_token`（脚本化假 token 队列，产出 `<|channel|>final<|message|>Test response<|return|>`）→`api_client`（create_api_server 注入 mock 后包 TestClient）。

## 外部连接

工具上游：aiohttp（YouCom/Exa HTTP）、BeautifulSoup、Docker CLI。工具下游：模型在 `<|channel|>commentary` 里发工具调用、MCP 服务器（browser_server.py 把 SimpleBrowserTool 包成 search/open/find 三 MCP 工具）与 harmony 系统提示词生成（reference-system-prompt.py）。测试上游：fastapi TestClient+unittest.mock；下游被 `test_api_endpoints.py` 六组（基础/reasoning 档/续跑/错误/工具/性能阈值）与 `test_responses_api.py` 冒烟消费；simple_browser 的单测在 `tests/gpt_oss/tools/simple_browser/test_backend.py`（MockAiohttpResponse 伪造会话）。

## 数据流

一次工具调用：模型输出 `<|call|>` 结构→Agent 框架解析成工具名+参数→SimpleBrowserTool._process(:590) 分发到 search/open/find→Backend 发 HTTP→page_contents 抽正文→结果渲染回 commentary 通道。一次 API 测试：pytest 起夹具链→TestClient POST /v1/responses→mock_infer_token 按队列吐假 token→断言响应结构与 SSE 事件序列。

## 设计决策

- **工具即协议**：Tool ABC 把"名字+提示词+消息处理"定为最小契约，新工具（如 MCP 包装）零改动接入；
- **双检索后端**：Exa/YouCom 同接口可换，YouCom 的 api_key 构造参数是 2026-11 最新 commit（7b58334）补的——缺 key 报错从模糊变明确；
- **夹具全收 conftest**：test_api_endpoints.py 六组测试不自带夹具，全部依赖 conftest.py 全局链（工人实证）——改 mock 行为一处生效；
- **金样例锁协议**：tests-data 两条 60/560 行完整 SSE 流是最硬的回归锚，事件顺序变化一眼可见。

## 新人提示

写新工具从 `tool.py` 的 ABC 起步，instruction 写得好坏直接决定模型调用质量（参考 apply_patch.md 的规范密度）。测试环境零依赖：stub+mock 夹具链不要 GPU 不要网络，CI 里秒级跑完。调试 SSE 断流先 diff 金样例，再进 api_server.py 的 event_stream。
