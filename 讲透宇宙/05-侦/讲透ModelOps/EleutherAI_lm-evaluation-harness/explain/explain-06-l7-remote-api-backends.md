# explain-06 · 远端 API 后端与模型注册（图谱层 7，8 文件）

## 角色定位

这一层是「远端 HTTP API 侧」：`TemplateAPI`（776 行）提供 aiohttp 异步并发＋tenacity 重试的公共基座；OpenAI 系五个注册类两层继承覆盖 OpenAI/Azure/local 端点；anthropic/litellm/textsynth/watsonx 各走自家协议；`dummy` 假后端供端到端冒烟。同层还有全仓模型注册的枢纽 `lm_eval/models/__init__.py`（83 行）——`MODEL_MAPPING` 惰性路径表让 37 个后端在不 import 任何重依赖的情况下完成注册。

## 内部结构

- **`lm_eval/models/__init__.py`（83 行）**：`MODEL_MAPPING` 37 条「注册名→"module:Class"」字符串表（`lm_eval/models/__init__.py:26`-`lm_eval/models/__init__.py:62`）；`_register_all_models`（`lm_eval/models/__init__.py:66`）遍历它把占位塞进注册表，真正的类解析延迟到取用时（`lm_eval/api/registry.py:95` 的 `_materialise_placeholder`）；`load_plugins`（`lm_eval/models/__init__.py:77`）扫 entry-point 组 `lm_eval.models` 加载外部后端；`lm_eval/models/__init__.py:81` 在包导入尾巴完成全部注册。
- **`lm_eval/models/api_models.py`（880 行）**：`TemplateAPI(TemplateLM)`（`lm_eval/models/api_models.py:105`），类属性 `MULTIMODAL = True`（`lm_eval/models/api_models.py:106`）；`__init__`（`lm_eval/models/api_models.py:108`）收 token/environment/base_url/超时/并发参数，`lm_eval/models/api_models.py:148` 检查 aiohttp/tqdm/tenacity/requests 可用性；重试与超时基建在文件头（`lm_eval/models/api_models.py:20`-`lm_eval/models/api_models.py:21` 的 aiohttp/tenacity 导入）；`JsonChatStr`（`lm_eval/models/api_models.py:55`）处理聊天字符串与结构化消息的混排序列化。
- **`lm_eval/models/openai_completions.py`（402 行）**：两层继承五注册类——`LocalCompletionsAPI`（`lm_eval/models/openai_completions.py:16`，注册名 `local-completions`）是基座；`LocalChatCompletion`（`lm_eval/models/openai_completions.py:144`，`local-chat-completions`）切 `/chat/completions` 端点；`OpenAICompletionsAPI`（`lm_eval/models/openai_completions.py:259`）、`OpenAIChatCompletion`（`lm_eval/models/openai_completions.py:294`）改 base_url 与鉴权；`AzureOpenaiChatCompletionsLM`（`lm_eval/models/openai_completions.py:371`，装饰器在 `lm_eval/models/openai_completions.py:370`）再叠 Azure 的 deployment/api-version 语义。
- **其余四家＋dummy**：`AnthropicLM`（`lm_eval/models/anthropic_llms.py:145`，直接继承 `LM`）与 `AnthropicChat`（`lm_eval/models/anthropic_llms.py:277`，继承 `LocalCompletionsAPI`）；`LiteLLMChatCompletion`（`lm_eval/models/litellm_llms.py:34`，经 litellm 代理到任意供应商）；`TextSynthLM`（`lm_eval/models/textsynth.py:51`）；`WatsonxLLM`（`lm_eval/models/ibm_watsonx_ai.py:120`，附 `LogLikelihoodResult` NamedTuple `lm_eval/models/ibm_watsonx_ai.py:21`）；`DummyLM`（`lm_eval/models/dummy.py:11`，固定返回假 loglikelihood，用于管线冒烟）。

## 外部连接

- **向上**：全部类经 `@register_model`（`lm_eval/api/registry.py:587`）或 `MODEL_MAPPING` 进入注册表，由 `get_model`（`lm_eval/api/registry.py:613`）取用；OpenAI 系的本地变体（`local-completions`）同时也是层 6 `sglang_generate_API.py:9` 的基类——进程内引擎的服务化对接复用同一协议栈。
- **触发链**：CLI 的 `import_plugins`（`lm_eval/_cli/run.py:378`）在任务发现前拉起插件注册；`--model openai-completions` 等名字最终落到本层类。
- **文档对接**：Model APIs 快速开始在 `README.md:589`。
- **打分限制**：`AnthropicLM` 不实现 `loglikelihood`（调即抛 `NotImplementedError`）——远端 API 普遍不给续写概率，多选/打分类任务在这些后端上不可评测（这是四请求类型腰身在 API 侧的自然截断，`lm_eval/api/instance.py:5`）。

## 数据流

以 `--model openai-chat-completions` 为例：注册名 → `MODEL_MAPPING` 占位 → `_materialise_placeholder`（`lm_eval/api/registry.py:95`）import 模块取类 → `create_from_arg_string`（`lm_eval/api/model.py:131`）注入 `model_args` → `TemplateAPI.__init__`（`lm_eval/models/api_models.py:108`）建 aiohttp 会话池与 tenacity 重试策略 → 评测循环的 Instance 批被切成异步任务（并发上限来自参数）→ 逐请求 POST `/chat/completions` → 响应文本回填 `req.resps` → 过滤与打分照常。`DummyLM`（`lm_eval/models/dummy.py:11`）走同一条管线但跳过网络——CI 里验证「任务装载→执行→聚合→落盘」全链不耗 token。

## 设计决策

- **惰性映射表**（`lm_eval/models/__init__.py:26`）：37 条字符串让 `import lm_eval.models` 零成本，重依赖只在真正实例化某个后端时才进内存——与包门面 `__getattr__`（`lm_eval/__init__.py:17`）同一条哲学。
- **两层继承网**：`LocalCompletionsAPI`→`OpenAI*`→`Azure*` 的链（`lm_eval/models/openai_completions.py:16`/`lm_eval/models/openai_completions.py:259`/`lm_eval/models/openai_completions.py:371`）把「端点差异」压成构造参数差异，新供应商常是几十行子类。
- **异步＋重试默认开**：远端评测的两大痛点（吞吐、429）在基座解决（`lm_eval/models/api_models.py:20`），子类不用管。
- **打分式任务在 API 后端的缺席是设计而非疏漏**：`MULTIMODAL = True`（`lm_eval/models/api_models.py:106`）与 NotImplementedError 组合划清能力边界，评测者从任务类型自然分流到本地后端。
- **占位注册的代价**：类名字符串没有静态检查，本仓就有三条失配（`lm_eval/models/__init__.py:33` 的 hf-audiolm-qwen、`lm_eval/models/__init__.py:38` 的 ipex 实例化即 `AttributeError`；`lm_eval/models/__init__.py:47` 的 neuronx 解析到上游 optimum 类而非 `NEURON_HF` 包装，`lm_eval/models/neuron_optimum.py:126`）。

## 新人提示

接自定义端点先试 `local-completions`（`lm_eval/models/openai_completions.py:16`）——vLLM/SGLang/llama.cpp 都暴露 OpenAI 兼容层，不必写新后端。调限流看 `TemplateAPI` 的并发与重试参数（`lm_eval/models/api_models.py:108` 起的构造器签名），tenacity 的指数退避对 429 有效但对配额耗尽无效。打分类任务（multiple_choice/loglikelihood）换到 API 后端前先确认它实现打分——`AnthropicLM`（`lm_eval/models/anthropic_llms.py:145`）会直接抛错。写新映射条目时类名要与模块实际定义逐字核对（对照 `lm_eval/models/hf_audiolm.py:22` 的 `HFAUDIOLMQWEN` 教训——映射写的 `HFAudioLM` 与实际类名差一层大小写缩写，惰性解析时直接 `AttributeError`）。冒烟测试用 `dummy`（`lm_eval/models/dummy.py:11`），它对每个 `loglikelihood` 请求返回常数，能在不花一分钱 API 费用的情况下把「任务装载→请求构建→过滤→聚合→`EvaluationTracker` 落盘（`lm_eval/loggers/evaluation_tracker.py:123`）」整条链路走通，适合新任务 YAML 的首轮验证与 CI 回归。调试远端响应格式时，把 `--log_samples` 打开再看 `filtered_resps` 与原始 `resps` 的差异——九成「远端后端分数异常」其实是响应文本格式（JSON 围栏、前后缀）没被过滤管道剥干净，先查层 8 的 extraction 过滤器再怀疑网络。
