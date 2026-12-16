# gpt-oss 导览（ONBOARDING）

> 仓库：openai/gpt-oss @7b58334（152 文件 / 图谱 481 节点 870 边 / 16 层 16 步）
> 定位：OpenAI 开放权重模型（gpt-oss-20b / 120b，MXFP4 量化 MoE）的官方推理 cookbook——一个仓给出从纯 Python 参考实现到 Apple Silicon 原生 Metal C 运行时的完整推理光谱。

## 1. 这个仓库是什么

gpt-oss 不是模型权重仓，而是**开放权重模型的官方推理实现集**：README 列出六种推理路径（Transformers/vLLM/PyTorch/Triton/Metal/Ollama/LM Studio，`README.md`），每条路径都有可跑代码。仓库三块构成：

1. **Python 推理栈**（`gpt_oss/` 包）：tokenizer→generate/chat 入口→torch/triton/vllm 三后端→Responses API 参考服务器→参考工具与评测 harness；
2. **Metal C 运行时**（`gpt_oss/metal/`，67 文件占全仓 44%）：完整的 C API+ObjC 桥接+14 件 Metal kernel，Apple Silicon 端到端推理不依赖 Python；
3. **外围生态**：examples（Agents SDK/Web UI/RL 微调）、compatibility-test（TS 工具调用兼容性套件）、gpt-oss-mcp-server（工具挂 MCP）。

一个文件即可感知这个仓的克制：`gpt_oss/tokenizer.py` 全文 30 行——取 tiktoken `o200k_base` 的 pat_str/mergeable_ranks，重定义特殊 token 表（200002 `<|return|>`、200005 `<|channel|>`、200006 `<|start|>`、200007 `<|end|>`、200008 `<|message|>`、200012 `<|call|>`，reserved 补到 201087）。Harmony 协议在 token 层的锚点就这么大。

## 2. 怎么装：PEP 517 双模构建后端

`pyproject.toml:35-36` 声明 `build-backend = "gpt_oss_build_backend.backend"`、`backend-path = ["_build"]`——不走 setuptools 直配，而是自定义后端 `_build/gpt_oss_build_backend/backend.py` 按环境双模切换：

- **默认模式**：委托 `setuptools.build_meta`，出 `py3-none-any` 纯 wheel。原因写在 backend.py 头注释：PyPI 拒收 `linux_x86_64` tag 的 wheel，manylinux 才收二进制；
- **Metal 模式**：环境变量 `GPTOSS_BUILD_METAL=1` 时切 `scikit_build_core.build`，动态注入 cmake/ninja/pybind11 构建依赖，起 CMake 编 Metal C 扩展（仅本地开发用）。

根 `CMakeLists.txt` 在 Apple Silicon（arm64）自动开 `GPTOSS_BUILD_METAL` 并 add_subdirectory 进 metal 子构建。`MANIFEST.in` 把 `_build/` 带进 sdist，保证源码发行包自含构建后端。发布走 CI Trusted Publishing（见第 8 节）。

## 3. Python 推理主干

入口极简。`gpt_oss/generate.py`（95 行）是 torchrun 演示脚本，核心是 match-case 内的**三后端延迟导入**：`case "torch"` 才 `from gpt_oss.torch.model import TokenGenerator`，triton/vllm 同理（`generate.py:12-25`）——用户只装自己用的那栈。`gpt_oss/chat.py`（373 行）是生产级终端聊天：`load_harmony_encoding(HARMONY_GPT_OSS)`（`chat.py:79`）渲染对话格式，`generator.generate(tokens, encoding.stop_tokens_for_assistant_actions())`（`chat.py:252`）循环产出。

三后端一层比一层快：

- **torch 参考实现**（`gpt_oss/torch/model.py`）：纯 PyTorch 复刻架构——`ModelConfig`(:13)/`RMSNorm`(:32)/`RotaryEmbedding`(:63)/`AttentionBlock`(:176)/`MLPBlock`(:259)/`TransformerBlock`(:339)。配套 `weights.py` 的 `Checkpoint`(:28) 建张量名→safetensors 文件索引，`get()`(:52) 惰性读取；
- **Triton 加速**（`gpt_oss/triton/`）：`attention.py` 手写 `_attn_fwd` 内核（GQA 滑动窗口+attention sinks），`moe.py` 用 triton_kernels 库串 topk 路由→matmul_ogs 分组 GEMM→SwiGLU；model.py 复用 torch 版配置只换注意力与 MoE 两块；
- **vLLM**（`gpt_oss/vllm/token_generator.py`）：LLMEngine 直驱，TP 可配。

## 4. Responses API 服务器与六后端适配器

`gpt_oss/responses_api/` 是 OpenAI Responses API 的 FastAPI 参考实现。`api_server.py:100` 的 `create_api_server` 工厂接收两个注入点：`infer_next_token` 回调与 harmony encoding——**服务器不关心谁在推理**。`@app.post("/v1/responses")`(:1135) 同步返回与 SSE 流式（`StreamingResponse` :1344）双路径；`events.py` 22 个 pydantic 事件模型（response.created→output_text.delta→completed），`types.py` 24 个请求/响应模型。

`serve.py:31` 的 `--inference-backend` 延迟加载六种实现（`inference/` 子包），统一 setup_model→逐 token 回调契约：stub（假 token，CI 联调）、ollama（校验可执行+自动 pull+keep_alive）、vllm（TP+prefix caching）、transformers（AutoModelForCausalLM）、triton（每层 KV Cache）、metal（Context C API 直驱）。换引擎不改服务器一行。

## 5. Metal C 运行时（本仓最深的层）

67 文件的 `gpt_oss/metal/` 是自研推理引擎，五层结构：

1. **公共 C API**（`include/gpt-oss/`）：伞头 `gpt-oss.h` 拉入 `functions.h`（123 个函数声明：model create_from_file/retain/release、context append/process/sample/reset、tokenizer 编解码族）、`types.h`（九值 `gptoss_status` 错误码+特殊 token 枚举）、`macros.h`（GPTOSS_ABI 可见性宏）；
2. **运行时 C 核心**（`source/`）：`context.c` 1106 行管理 token 缓冲与 KV Cache，其核心 `process_tokens`（`context.c:199-773`，约 575 行）单函数覆盖 prefill/sampling/perplexity 三模式——三参数注释钉版在 :194-197；`model.c` 的 `gptoss_model_create_from_file` 以页对齐 mmap 直读单文件模型（词表区 :247、权重区 :275，PROT_READ MAP_PRIVATE），:115-122 逐字节校验 `GPT-OSS ` 魔数；
3. **kernel 调度与 ObjC 桥接**：`metal-kernels.c`（1581 行）实现 27 个 `gptoss_metal_command_buffer_encode_launch_*` 函数，把 C 参数打包成 kernel-args 结构、算好 threadgroup 网格再发射；`metal.m`（482 行）包装 MTLDevice/MTLLibrary/MTLFunction/MTLBuffer/MTLCommandQueue/MTLCommandBuffer 六族 ObjC 资源（19 个生命周期函数，含经 IORegistry 读 gpu-core-count 定核数）；
4. **GPU kernel 源**（`source/*.metal` 14 件）：完整前向链 embeddings→rmsnorm→rope→sdpa（q8_d64：head_dim 64、Q 8bit 量化滑窗注意力）→topk（e128/e32 双档 top-4+softmax 路由）→scatter→moematmul（MXFP4 专家分组 GEMM，SwiGLU 融合版）→gather_and_accumulate；旁路 matmul 密集 GEMM 族（QKV 融合/unembedding）、convert（MXFP4→f32 解包）、sample（softmax+top-p）、random 三件套（Squares RNG）；
5. **CPython 绑定**（`python/`）：`module.c` 的 `PyInit__metal` 注册 Model/Tokenizer/Context 三个 PyTypeObject；`metal/__init__.py` 用 importlib 动态加载编译产物 `_metal`。单文件模型由 `scripts/create-local-model.py` 从 HF safetensors+词表序列化而来，格式定义在 `internal/storage.h`（gptoss_gptoss_model_header：context_length/num_blocks/num_experts/num_active_experts/embedding_dim/mlp_dim/head_dim/num_heads/num_kv_heads…）。

质量闸：`test/` 六个 `*kernel-tester.hpp` 驱动统一"随机输入→发射 kernel→CPU 端逐元素对拍"模式，配 7 个 gtest 入口；`benchmark/` 六件 Google Benchmark（end-to-end decode/prefill+threadgroup 尺寸扫描调参+微基准）。

## 6. 参考工具与评测

模型可用的工具在 `gpt_oss/tools/`：`Tool(ABC)`（`tool.py:28`）定义 name/_process/instruction 接口；`SimpleBrowserTool`（`simple_browser_tool.py:319`）实现 search(:456)/open(:481)/find(:538) 三动作，检索后端抽象 `backend.py` 有 Exa/YouCom 两实现（YouCom 的 api_key 构造参数是 2026-11 最新 commit 加的），`page_contents.py` 做 BeautifulSoup 正文抽取→Markdown 化；`apply_patch.py` 是自包含纯 Python 伪 diff 补丁器（配 `apply_patch.md` 提示词规范）；`python_docker/docker_tool.py` 把模型代码打进 python:3.11 容器无状态执行。

`gpt_oss/evals/` 是评测 harness：`types.py` 定义 SamplerBase/Eval 抽象，四套 eval——AIME（\boxed{} 抽取+数值归一）、GPQA（`abcd_grader.py` 四选一判分）、HealthBench（LLM-as-grader 逐条 RubricItem）、basic 冒烟；双采样器（chat_completions/responses API）；`__main__.py` 按 model × reasoning_effort × eval 笛卡尔积跑，`report.py` 线程池并发+jinja 报告。

## 7. 测试体系

`tests/conftest.py` 是夹具链核心（工人实证：test_api_endpoints 的夹具全在这里，不在测试文件里）：`harmony_encoding`（session 级加载 openai_harmony 编码）→ `mock_infer_token`（脚本化假 token 队列，产出 `<|channel|>final<|message|>Test response<|return|>`）→ `api_client`（`create_api_server(infer_next_token=mock, encoding=...)` 包 TestClient）。`test_api_endpoints.py` 六组测试覆盖基础创建/reasoning 档位/会话续跑/错误处理/工具集成/性能阈值；`tests-data/` 两条完整 SSE 金样例（basic 60 行+web_search 560 行）锁事件序列。

## 8. 治理、发布与生态

发布走 `.github/workflows/CI.yml`：publish job（:18 "Build & Publish to PyPI (Trusted Publishing)"）在 release environment 审批门控下构建，经 OIDC Trusted Publishing 直发 PyPI——:56-58 注明**无 pypi_token/username/password**，attestations 默认开。代码所有权归 @openai/developer-experience（`CODEOWNERS`）。生态面：`awesome-gpt-oss.md` 收社区项目；`examples/` 五件（Agents SDK Python/JS+Gradio/Streamlit+RL 微调 Colab）；`compatibility-test/` 是 TS 套件，用 @openai/agents SDK 驱动 30 条用例（`cases.jsonl`）测各 provider 的工具调用兼容性；`gpt-oss-mcp-server/` 把浏览器/Python 工具挂成 FastMCP 服务器接入 MCP 生态。

## 新人三步上手

1. 读 `README.md` 挑推理路径；pip 装包（纯 wheel）或 `GPTOSS_BUILD_METAL=1 pip install -e ".[metal]"` 走 Metal；
2. 跑 `gpt_oss/chat.py`（torch 后端）或 `python -m gpt_oss.responses_api.serve --inference-backend stub` 摸 API 服务器（stub 不要 GPU）；
3. 深水区从 tour S10-S14 进 Metal：先 `include/gpt-oss/functions.h` 看 API 面，再啃 `context.c:199` 的 process_tokens，最后对着 `test/*kernel-tester.hpp` 理解每个 kernel 的语义。

## 勘误与甄别（源码实证）

- 任务书说"三后端"指 `generate.py` 的 torch/triton/vllm；`responses_api/inference/` 实际是**六后端**（多 stub/ollama/transformers）；
- "18 ObjC 桥接"实测 `metal.m` 定义 **19** 个 `gptoss_metal_*` 函数（buffer 3+command_buffer 6+command_queue 2+device 3+function 2+library 2+get_core_count 1）；
- "16 metal kernel"实为 **14 个 .metal 源文件**、metal-kernels.c **27 个 encode_launch 调度函数**（kernel-args.h 25 个参数结构）——按口径区分文件数/调度数/参数块数；
- process_tokens 在 `context.c:199`（不在 generate.c——同名文件是 C 命令行 demo）；函数体 199-773 行约 575 行；
- `gpt_oss/torch` 与外部 PyTorch 包名相撞：包内 `__init__.py` 全是空标记，子模块按路径引入不受影响。
