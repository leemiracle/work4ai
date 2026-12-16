# explain 03 · responses_api：FastAPI 版 Responses API 服务器与六后端适配器

## 角色定位

`gpt_oss/responses_api/` 把 gpt-oss 包成 OpenAI Responses API 兼容服务：任何说这个协议的客户端（OpenAI SDK、Agents SDK、Gradio demo）都能直连本地权重。13 文件分两半——服务器核心 6 件 + `inference/` 适配器 7 件。

## 内部结构

`api_server.py:100` 的 `create_api_server(infer_next_token, encoding)` 是工厂：推理能力以**逐 token 回调**注入，格式能力以 harmony encoding 注入。`@app.post("/v1/responses")`(:1135) 同步返回 ResponseObject；stream=true 时 `StreamingResponse`(:1344) 走 SSE。`events.py` 22 个事件模型全部继承 `ResponseEvent`(:21)：生命周期（Created:25/InProgress:94/Completed:30）、文本（OutputTextDelta:35/Done:107）、推理摘要（ReasoningSummaryTextDelta:44）、工具三族（WebSearchCall* :135-151/CodeInterpreterCall* :159-199）。`types.py` 24 个请求/响应模型。`serve.py:31` 的 `--inference-backend` 参数触发对应 import：stub/ollama/vllm/transformers/triton/metal 六选一。

## 外部连接

上游客户端：`examples/agents-sdk-python`（AsyncOpenAI 指本地端点）、Gradio/Streamlit demo、`evals/responses_sampler.py`（默认打本地 server）。下游推理：六后端的 `setup_model()` 返回同签名回调。测试侧 `tests/conftest.py` 用 stub 回调注入起 TestClient；`tests-data/` 两条金样例锁 SSE 事件序列。

## 数据流

一次流式请求：POST /v1/responses→pydantic 校验（types.py）→encoding 渲染 input 为 Harmony token→循环 `infer_next_token(tokens, temperature)` 逐 token→边生成边发 `response.output_text.delta` 事件→遇 stop token 发 `response.completed`（含 usage）。工具调用走 web_search/code_interpreter 事件族，与 OpenAI 线上语义对齐。

## 设计决策

- **回调注入而非类继承**：create_api_server 收函数不收对象——stub 后端零依赖可测（conftest 的 mock_infer_token 就是一个闭包）；
- **六后端一个契约**：setup_model→逐 token 回调，把"引擎差异"压在适配器内。vllm 适配器为对齐逐 token 语义绕开了 vLLM 的批量 server 模式直接驱 LLMEngine；
- **ollama 适配器管运维**：校验可执行、自动 pull、keep_alive——把"外部引擎的脏活"收进适配层，服务器保持纯净；
- **推理事件与工具事件分族**：`events.py` 里 reasoning 摘要有独立 Delta/Done 对（`ResponseReasoningSummaryTextDelta:44`），web_search 与 code_interpreter 各三到六个事件——对齐 OpenAI 线上语义让客户端零改动迁移，这是"参考实现"的真正含义。

## 新人提示

最快路径是 stub：`python -m gpt_oss.responses_api.serve --inference-backend stub` 不要 GPU 即可起服务。读代码从 conftest.py 的夹具链（harmony_encoding→mock_infer_token→api_client）入手，它就是 create_api_server 的最小用法示例。SSE 排查对着 `tests-data/basic-event-stream.txt`（60 行完整序列）逐事件比对；带工具调用的完整流在 `tests-data/web-search-event-stream.txt`（560 行，含 web_search_call 事件族）。接真实引擎时先看该后端适配器的 setup_model 前置条件——ollama 要本地可执行与模型 tag、metal 要先跑 `create-local-model.py` 出单文件模型、vllm/transformers 按 GPU 显存挑 20b/120b。usage 统计与性能断言在 `test_api_endpoints.py` 第六组，服务化改造前先跑一遍守住回归。
