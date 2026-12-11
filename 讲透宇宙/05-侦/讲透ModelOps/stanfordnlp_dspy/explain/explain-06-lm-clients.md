# explain-06 · 模型客户端与缓存（图谱层 6，13 文件）

## 1. 角色定位

`dspy/clients/` 是 DSPy 与外部模型世界之间的全部边界：`dspy/clients/base_lm.py`（572 行）定义 LM 协议基类——调用链、历史记录、状态序列化都在这层定型；`dspy/clients/lm.py`（832 行）是主力实现，把一切请求委托给 LiteLLM 并把异常翻译成类型化错误；`dspy/clients/openai_format.py`（943 行）是纯格式转换库（文件头明言 does not call any provider APIs directly，`dspy/clients/openai_format.py:1-20`）；`dspy/clients/cache.py`＋`dspy/clients/__init__.py`＋`dspy/clients/disk_serialization.py` 构成双层缓存；`dspy/clients/provider.py` 加 openai.py／lm_local.py／databricks.py 三个实现撑起微调的 Provider 体系；`dspy/clients/embedding.py` 的 Embedder 是向量侧的对应物。包门面 `dspy/__init__.py:8` 星号导入这层的九个名字（`dspy/clients/__init__.py:113-123`），`dspy/__init__.py:64` 的全局 `dspy.cache` 也来自这里（`dspy/__init__.py:52` 导入 DSPY_CACHE）。用户写 `dspy.LM(...)` 时摸到的每个行为几乎都能在本层找到出处。

## 2. 内部结构

**BaseLM（dspy/clients/base_lm.py）**：模块级常量三件——历史上限 `MAX_HISTORY_SIZE=10_000`、全局历史列表 `GLOBAL_HISTORY`、序列化类标记 `LM_CLASS_STATE_KEY`（`dspy/clients/base_lm.py:14-16`）。类属性 `forward_contract: ForwardContract = "legacy"`（`dspy/clients/base_lm.py:102`，取值 Literal 两种，`dspy/clients/base_lm.py:18`）标记新旧两种响应契约。`__call__` 与 `acall` 都被 `@with_callbacks` 包住（`dspy/clients/base_lm.py:260-261`、`dspy/clients/base_lm.py:272-273`），forward 本体抛 NotImplementedError（`dspy/clients/base_lm.py:306`）。三个能力探针 property 默认 False（`dspy/clients/base_lm.py:206-216`），由子类覆写。历史三层：`update_history` 先记 `GLOBAL_HISTORY`（超上限 pop(0)，`dspy/clients/base_lm.py:448-452`），再记实例自身与 `settings.caller_modules` 里的每个模块（`dspy/clients/base_lm.py:455-466`）；`settings.disable_history` 全关（`dspy/clients/base_lm.py:444-445`），`max_history_size==0` 只记全局。响应后处理 `_process_completion` 从 choice 抽 text／reasoning_content／logprobs／tool_calls／citations 五通道（`dspy/clients/base_lm.py:469-503`），全部输出只有 text 单键时摊平成 `list[str]`（`dspy/clients/base_lm.py:500-502`）。序列化：`dump_state` 从 kwargs 剔除且仅剔除 api_key 与 LM_CLASS_STATE_KEY 两键再回填类路径（`dspy/clients/base_lm.py:344-346`）；`load_state` 对自定义 LM 类默认拒绝——类路径非内置且未开 `allow_custom_lm_class` 时 ValueError（`dspy/clients/base_lm.py:387-391`）。

**LM（dspy/clients/lm.py）**：`__init__` 十二参（`dspy/clients/lm.py:62-88`），provider 未显式给时走 `infer_provider`（`dspy/clients/lm.py:114`）——但后者只认 OpenAI：命中 `OpenAIProvider.is_provider_model` 返回它，否则返回不可微调的基类 Provider（`dspy/clients/lm.py:398-401`）。OpenAI 推理模型有硬约束：temperature 必须 1.0 或 None、max_tokens 必须 ≥16000 或 None，违者 LMConfigurationError，且参数名换成 max_completion_tokens（`dspy/clients/lm.py:122-135`）。forward 按 model_type 三分发到 litellm_completion／litellm_text_completion／litellm_responses_completion（`dspy/clients/lm.py:243-248`），异常已经是 LMError 就直抛，否则 `_wrap_litellm_exception` 包装（`dspy/clients/lm.py:257-260`）。包装的映射有严格优先级（`dspy/clients/lm.py:716-748`）：先做三个启发式——无 HTTP 状态且消息含 api key／apikey／credentials／environment variable 判 NotConfigured（`dspy/clients/lm.py:719-723`），类名或消息带 timeout 判 Timeout，带 connection／network 判 Transport；再查 14 条 litellm 异常类到 DSPy 异常的 isinstance 表（`dspy/clients/lm.py:728-743`）；都不中才按状态码兜底（`dspy/clients/lm.py:751-766`：401／403→Auth，402→Billing，404→UnsupportedModel，408→Timeout，429→RateLimit，其余 4xx→InvalidRequest，5xx→Server）。metadata 从异常上抠出 model／provider／request_id（四种请求头变体都试，`dspy/clients/lm.py:807-813`）等字段。微调走 `finetune`：provider 不可微调先抛错并教用户显式传 provider（`dspy/clients/lm.py:335-343`），然后开线程跑 TrainingJob（`dspy/clients/lm.py:347-359`）。发请求时 litellm_completion 会剔掉 rollout_id（只影响 DSPy 缓存键，不进 provider 请求，`dspy/clients/lm.py:497`），User-Agent 则带 `DSPy/`＋版本号（`dspy/clients/lm.py:700-705`）。

**openai_format.py**：八项导出全是「消息 dict → OpenAI 请求／响应」的纯函数。chat 请求转换里 assistant 的 tool_calls 要拆成独立 item（`dspy/clients/openai_format.py:93-99`）；文本提示拼接在非文本消息处 ValueError、用 "BEGIN RESPONSE:" 分隔（`dspy/clients/openai_format.py:218-228`）；推理模型的温度校验抛 LMUnsupportedFeatureError（`dspy/clients/openai_format.py:465-485`）。文件里还有**第二个** `_is_openai_reasoning_model`（`dspy/clients/openai_format.py:492-498`，前缀匹配实现），与 `dspy/clients/lm.py:47-52` 的正则实现不同源——两处判定口径可能漂移。文件尾部三件 legacy 兼容函数负责旧 outputs 列表与新 LMResponse 的互转（`dspy/clients/openai_format.py:888-943`）。

**缓存三件**：`configure_cache` 重建 Cache 后直接重绑全局 `dspy.cache`（`dspy/clients/__init__.py:55`）；磁盘目录默认 `~/.dspy_cache`、上限 30GB，都可用 `DSPY_CACHEDIR`／`DSPY_CACHE_LIMIT` 环境变量改（`dspy/clients/__init__.py:15-16`）。`Cache`（`dspy/clients/cache.py:40-98`）内存侧是 cachetools LRU、磁盘侧是 diskcache FanoutCache（shards=16、timeout=10，`dspy/clients/cache.py:82-87`），键为 orjson 规范化后取 sha256（`dspy/clients/cache.py:104-113`）；命中磁盘会回填内存（promote，`dspy/clients/cache.py:115-147`），且缓存响应做 deepcopy、usage 置空并打 `cache_hit=True`（`dspy/clients/cache.py:149-155`）——命中不再计费也不污染用量统计。函数级 `request_cache` 装饰器把函数标识编进键（`dspy/clients/cache.py:246-259`）。`disk_serialization.py` 提供受限 unpickler：只放行 litellm.types／openai.types 前缀与七组 numpy 重建助手（含 `_codecs.encode`），白名单外抛自定义的 DeserializationError（不是 pickle 的 UnpicklingError，`dspy/clients/disk_serialization.py:23-54`），由 `configure_cache(restrict_pickle=True)` 启用（`dspy/clients/cache.py:88-93`）。

**Provider 体系与其余**：`Provider` 基类暴露 finetunable／reinforceable 探针与 is_provider_model 判定（`dspy/clients/provider.py:213-232`），TrainingJob 是 concurrent.futures.Future 的子类、后台线程驱动（`dspy/clients/provider.py:12-78`）。三个实现：OpenAIProvider 认 `openai/` 与 `ft:` 前缀（`dspy/clients/openai.py:48-55`）并 20 秒轮询等任务（`dspy/clients/openai.py:185-215`）；LocalProvider 启动 sglang 服务、缺包时 ImportError 提示安装（`dspy/clients/lm_local.py:29-40`）；DatabricksProvider 的 is_provider_model 恒 False（`dspy/clients/databricks.py:46-49`）。Embedder 接受字符串或函数双形态（`dspy/clients/embedding.py:16`），批量 200 一批（`dspy/clients/embedding.py:86`）；`get_litellm` 用 functools.cache 缓存导入且默认关遥测（`dspy/clients/_litellm.py:29-35`、`dspy/clients/_litellm.py:11-18`）。

## 3. 外部连接

- `to_openai_chat_request` 的仓内唯一调用方是 `dspy/adapters/base.py:254`（ChatAdapter 造 chat 请求的入口）；同文件导出的 `to_openai_responses_request`、`to_openai_text_request`、`completion_to_lm_response`、`responses_to_lm_response` 四件**仓内零调用方**——纯导出，供外部与未来 typed LM 路径使用（grep 实证）。
- legacy 兼容三件由适配器消费：`lm_response_from_legacy_outputs` 在 `dspy/adapters/base.py:312`，`legacy_outputs_from_lm_response` 在 `dspy/adapters/base.py:346` 与 `dspy/adapters/base.py:363`——新旧契约并存的桥就架在这两个方向上。
- `request_cache` 的仓内消费者：ColBERTv2 检索四处装饰（`dspy/dsp/colbertv2.py:40`、`dspy/dsp/colbertv2.py:60`、`dspy/dsp/colbertv2.py:68`、`dspy/dsp/colbertv2.py:85`——两对各包了两层）、Embedder 两处（`dspy/clients/embedding.py:168`、`dspy/clients/embedding.py:184`）、LM 自身一处（`dspy/clients/lm.py:175`）；Embedder 的下游是 KNN 模块与 KNNFewShot 优化器（`dspy/predict/knn.py:33`、`dspy/teleprompt/knn_fewshot.py:42`）。
- `dspy.cache` 全局量的真源在 `dspy/clients/__init__.py:84`（DSPY_CACHE 单例），`dspy/__init__.py:52` 导入、`dspy/__init__.py:64` 挂名 cache；`is_litellm_context_window_error` 全仓唯一消费在 `dspy/clients/lm.py:202` 的异常包装里。
- LocalProvider／DatabricksProvider 仓内没有自动注册点（grep 实证，仅 `dspy/teleprompt/bettertogether.py:136` 的 docstring 提及 LocalProvider），要用必须显式 `provider=dspy.LocalProvider(...)`——与 infer_provider 只认 OpenAI 互为因果。
- 上游侧：`DummyLM` 继承 BaseLM（见 explain-03），因此测试替身与真 LM 走同一条 `__call__`／历史／回调链；`update_history` 的第三层依赖 `dspy/primitives/module.py` 维护的 caller_modules 链。

## 4. 数据流

一次 `lm(messages=..., **kwargs)` 的全程：`__call__`（with_callbacks，触发 on_lm 钩子）→ forward 按 model_type 选 completion 函数 → `_get_cached_completion_fn`（`dspy/clients/lm.py:172-182`）三态分流：cache=False 关 litellm 缓存直发；cache=True 且函数被 request_cache 包过则走进程内缓存；其余传 litellm 自带缓存参数并忽略 api_key／api_base／base_url 三个键 → litellm 发真请求（User-Agent 带 DSPy 版本号）。异常路径：litellm 抛原始异常 → 上下文窗口错最先特判 → 五步映射成某个 LMError 子类并附 metadata。成功路径：`_check_truncation` 对 finish_reason=="length" 打警告（`dspy/clients/lm.py:436-444`）→ `_process_lm_response` 记 usage（tracker 开启时）、写三层历史、从 kwargs 剥 `api_` 前缀的敏感项 → `_process_completion` 摊平输出 → 调用方拿到 `list[str]` 或 `list[dict]`。磁盘缓存命中时这一切短路：deepcopy 响应、usage 清零、直接返回。

## 5. 设计决策

- **单后端策略**：全部推理走 LiteLLM 一个库（懒加载＋记忆化导入，`dspy/clients/lm.py:43`），换来的是一份错误翻译表管所有 provider——启发式短语判 NotConfigured 是因为各家的「没配 key」报错五花八门，没有统一异常类。
- **两级缓存分工**：request_cache 是函数级、进程内（含 rollout_id 维度，支持实验隔离）；Cache 是响应级、跨进程（30GB 磁盘）。命中清 usage 的设计让「重跑实验不重复烧钱」与「token 统计不虚高」同时成立。
- **安全默认值成体系**：dump_state 剔 key、load_state 拒自定义类、磁盘缓存可选受限 unpickler——同一个「反序列化即执行」威胁模型在三处各设一道闸（与 explain-03 的 settings／saving 同姿态）。
- **微调抽象的代价**：Provider 换芯设计干净，但自动推断只认 OpenAI 一家，Local／Databricks 都要用户显式点名——错误文案干脆把示例代码写进异常消息（`dspy/clients/lm.py:338-343`）。
- **已知毛边**：`load_state` 的拒绝消息让用户传 `allow_unsafe_lm_state=True`，实际参数名是 `allow_custom_lm_class`（`dspy/clients/base_lm.py:390`，消息腐化）；`_is_openai_reasoning_model` 双实现（§2）；缓存目录「env 或 ~/.dspy_cache」在 `dspy/clients/__init__.py:15` 与 `dspy/utils/caching.py:4` 写了两遍。

## 6. 新人提示

- 报「reasoning models require temperature=1.0」先看 `dspy/clients/lm.py:126-133`——是构造期校验不是运行期，改参数即可，不用查网络问题。
- 查「模型到底收到了什么」用 `dspy.inspect_history()`（全局，`dspy/clients/base_lm.py:563`）；只想看某模块的用实例版 `module.inspect_history()`，三层历史各自独立裁剪。
- 挪缓存目录设 `DSPY_CACHEDIR`；但 `configure_cache(...)` 必须在 `import dspy` 之后调用——它靠重绑 `dspy.cache` 生效（`dspy/clients/__init__.py:55`），先建缓存后 import 会被门面覆盖回单例。
- 本地模型微调记得显式传 `provider=dspy.LocalProvider()`，且机器上要有 sglang（`dspy/clients/lm_local.py:29-40` 的 ImportError 提示里有安装命令）。
- 判断响应是否命中缓存看结果的 cache_hit 标记（仅磁盘路径有，`dspy/clients/cache.py:154`）；想做同参数多轮实验用 `rollout_id` 区分缓存键，它不会进 provider 请求（`dspy/clients/lm.py:497`）。
- 想知道某个错误会不会被自动重试，查 `is_retryable_lm_error`（explain-03）——但那读的是映射后的 DSPy 异常，所以先确认 `_wrap_litellm_exception` 把它归到哪一类再看。
