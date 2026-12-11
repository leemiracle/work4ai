# explain-02 · 包门面、配置中心与 dsp（图谱层 2，11 文件）

## 1. 角色定位

这一层回答两件事：**用户 `import dspy` 时拿到什么**，与**全库的运行时旋钮放在哪**。`dspy/__init__.py`（64 行）是门面；`dspy/dsp/utils/settings.py`（323 行）是配置中心，模块级 `settings = Settings()` 单例（`dspy/dsp/utils/settings.py:323`）被全仓直接引用；`dspy/core/types.py`（2032 行）是 typed LM 层的类型中枢；`dspy/dsp/` 其余文件是沿旧项目名（DSP）留下的活遗存。`dspy/experimental/__init__.py` 只转发两个实验类型（`dspy/experimental/__init__.py:1-2`：Citations／Document）。

## 2. 内部结构

**门面 `dspy/__init__.py`**：六行星号导入展开六大子包——`dspy/__init__.py:1-5` 是 predict／primitives／retrievers／signatures／teleprompt 五个，`dspy/__init__.py:8` 补 clients；`dspy/__init__.py:9` 具名导入 adapters 的 15 个类型（Adapter、ChatAdapter、Image、Tool 等）；`dspy/__init__.py:10-21` 具名导入 core 的 10 个类型（Assistant、Developer、LMConfig、LMMessage、LMRequest、LMResponse、System、ToolCall、ToolResult、User）；`dspy/__init__.py:23-42` 是 17 个异常类＋`is_retryable_lm_error`；`dspy/__init__.py:50` 起导入 settings 单例、ColBERTv2、DSPY_CACHE，`dspy/__init__.py:53` 从 `dspy/__metadata__.py` 取六个元数据字段。文件尾是单例别名段：`configure`／`load_settings`／`context` 直挂 settings 方法（`dspy/__init__.py:58-60`）、`BootstrapRS` 是 BootstrapFewShotWithRandomSearch 的短名（`dspy/__init__.py:62`）、`cache` 即 DSPY_CACHE（`dspy/__init__.py:64`）。

**配置中心 `dspy/dsp/utils/settings.py`**：`DEFAULT_CONFIG` 是二十一键的 dotdict（`dspy/dsp/utils/settings.py:15-38`）——lm／adapter／rm 三个资源位，trace／callbacks／stream_listeners 三个观测位，num_threads=8／max_errors=10／async_max_workers=8 等运行参数位。线程模型：`main_thread_config` 是全局真值（`dspy/dsp/utils/settings.py:41`），`configure`（`dspy/dsp/utils/settings.py:165`）先过属主校验再逐键写入；`context`（`dspy/dsp/utils/settings.py:216`）走 `thread_local_overrides` 这个 ContextVar（`dspy/dsp/utils/settings.py:48`），with 块结束 reset token 还原（`dspy/dsp/utils/settings.py:255-257`）。`Settings` 本身是 `__new__` 单例（`dspy/dsp/utils/settings.py:67-72`）。持久化用 cloudpickle：`save`（`dspy/dsp/utils/settings.py:264`）先打「反序列化可执行任意代码」的警告，`load`（`dspy/dsp/utils/settings.py:299`）在 `allow_pickle=False`（默认）时直接抛 ValueError 拒绝加载（`dspy/dsp/utils/settings.py:311-315`）。

**类型中枢 `dspy/core/types.py`**：分四段。①消息与 part 族——`LMMessage`（`dspy/core/types.py:247`）挂 text／image／audio／video／tool_call／tool_result／thinking／citation／refusal 各 part 类（如 `dspy/core/types.py:142` 的 LMToolCallPart、`dspy/core/types.py:200` 的 LMThinkingPart）；②请求——`LMRequest`（`dspy/core/types.py:623`）五字段（model／messages／tools／config／metadata，`dspy/core/types.py:626-630`），工厂 `from_call`（`dspy/core/types.py:635`）与 `with_config_overrides`（`dspy/core/types.py:674`，不带参数返回原对象、带参数深拷贝派生，`dspy/core/types.py:682-685`）；③响应——`LMResponse`（`dspy/core/types.py:808`，outputs 至少一条 `dspy/core/types.py:812`）、usage 双口径字段（DSPy 命名与 provider 命名并存，`dspy/core/types.py:695-700`）；④流式——`LMStreamEvent` 基类加五个子类（`dspy/core/types.py:1086-1118`）、`LMOutputBuilder`（`dspy/core/types.py:1125`）把事件流攒回 LMResponse、`LMStream`（`dspy/core/types.py:1227`）边迭代边构建、`result()` 未完成时抛 RuntimeError（`dspy/core/types.py:1250-1253`）。顶层还有五个消息构造函数 `System`／`Developer`／`User`／`Assistant`／`ToolResult`（`dspy/core/types.py:1285`／`dspy/core/types.py:1323`／`dspy/core/types.py:1362`／`dspy/core/types.py:1442`／`dspy/core/types.py:1491`），以及 OpenAI 形态的历史导出族（`dspy/core/types.py:1573` 起）。

**dsp 遗存**：`dspy/dsp/__init__.py` 是 0 字节空文件；`dspy/dsp/utils/__init__.py` 三行把 dpr／settings／utils 星号导出（`dspy/dsp/utils/__init__.py:1-3`）。`dspy/dsp/utils/utils.py`（262 行）是老工具箱——`dotdict`（`dspy/dsp/utils/utils.py:101`）让配置可以属性访问，`deduplicate`（`dspy/dsp/utils/utils.py:72`）保序去重，`create_directory`（`dspy/dsp/utils/utils.py:62`）等。`dspy/dsp/colbertv2.py`（232 行）三件：`ColBERTv2` 远程检索客户端（`dspy/dsp/colbertv2.py:11`，`__call__` 按 post_requests 选 GET／POST，`dspy/dsp/colbertv2.py:29-32`）、`ColBERTv2RetrieverLocal`（`dspy/dsp/colbertv2.py:93`）与 `ColBERTv2RerankerLocal`（`dspy/dsp/colbertv2.py:189`）本地建索引版。`dspy/dsp/utils/dpr.py`（249 行）整文件抄自 Facebook Research 的 DPR 实现（来源与许可证写在模块 docstring，`dspy/dsp/utils/dpr.py:1-5`），提供 `SimpleTokenizer`（`dspy/dsp/utils/dpr.py:151`）与 `has_answer`（`dspy/dsp/utils/dpr.py:198`）这类检索评测工具。

## 3. 外部连接

- `dspy/__init__.py` 的星号导入决定了「什么是公共 API」——每个子包 `__init__.py` 的 `__all__` 就是门面的真源；`dspy/core/__init__.py` 用 `from dspy.core.types import __all__ as __all__` 直接转发（`dspy/core/__init__.py:3-4`）。
- `settings` 的消费遍布全仓：`dspy/predict/predict.py:149` 取 lm、`dspy/predict/predict.py:253` 取 adapter、trace 记录（`dspy/predict/predict.py:235-239`）都读它。
- `dspy/core/types.py` 被适配器与 LM 客户端夹在中间使用：`dspy/adapters/base.py` 的 `_render_request` 把 dict 消息桥成 LMRequest，`LMResponse` 与 legacy 输出的双向转换函数在 `dspy/clients/openai_format.py:898`／`dspy/clients/openai_format.py:905`（`lm_response_from_legacy_outputs`／`legacy_outputs_from_lm_response`）。
- `dspy/dsp/colbertv2.py:5` import 的是 `dspy.clients.cache.request_cache`——旧代码反向依赖新子系统做请求缓存。
- `dspy/__metadata__.py:1` 与 `dspy/__metadata__.py:3` 的替换标记和 `pyproject.toml:6-8` 的发布约定配套。

## 4. 数据流

一次 `dspy.configure(lm=...)` 的数据流：kwargs 经 `configure` 属主校验后逐键写入 `main_thread_config`（`dspy/dsp/utils/settings.py:212-213`）；此后任何线程读 `settings.lm` 都会命中全局值，除非处于某个 `context(lm=...)` 块内——后者经 ContextVar 覆盖且只对当前上下文可见。typed LM 数据流：适配器产出 dict 消息 → `LMRequest.from_call` 归一（消息用 `_coerce_message`，`dspy/core/types.py:650`）→ LM 返回 → 包成 `LMResponse`；流式路径上事件先被 `LMOutputBuilder.apply` 按 Start／Delta／OutputEnd／End／Error 五类分派（`dspy/core/types.py:1134-1151`），工具调用的参数在流结束时由 `_finalize_stream_part` 用严格解析器重解析（`dspy/core/types.py:1994-1997`）——增量阶段用的是容错版 `_parse_json_object`（`dspy/core/types.py:2013`），坏了不报错；收尾版 `_parse_json_object_strict`（`dspy/core/types.py:2023`）对非 JSON 对象抛 ValueError（`dspy/core/types.py:2028-2031`）。注意 `_messages_from_items` 的返回第二个值（positional tools）在两个 return 分支里都是空列表（`dspy/core/types.py:1747`／`dspy/core/types.py:1750`）——位置参数里夹带的工具当前不会被收集。

## 5. 设计决策

- **配置中心的属主制**：configure 改的是全局真值，因此限制「只有第一个调用 configure 的线程／async 任务能再调」；跨线程改配置必须走 context（`dspy/dsp/utils/settings.py:60-64` 的三条规则）。这是把「全局可变状态」的footprint压到最小的折中。
- **新旧两套 LM 形态并存**：`LMRequest`／`LMResponse` 是目标形态，`dspy/adapters/base.py` 里仍有 TODO 说明当前先转回 legacy dict 再解析——`_messages_from_items` 的恒空返回值就是迁移期的痕迹。
- **usage 双口径**：`LMUsage` 同时填 DSPy 命名与 provider 命名（`dspy/core/types.py:691-693` 的 docstring 说明这是为了兼容两套既有用户接口）。
- **旧名 dsp 保留**：`dspy/dsp/` 不改名的原因是它仍是活代码——settings 在 `dspy/dsp/utils/` 下，移动会破坏所有 import；代价是新人容易误以为它是死代码。
- **已知的坑**：`ColBERTv2RetrieverLocal.__init__` 里 `self.passages = passages` 写了两遍（`dspy/dsp/colbertv2.py:110` 与 `dspy/dsp/colbertv2.py:115`）；`dotdict.__getattr__` 对双下划线键调 `super().__getattr__`（`dspy/dsp/utils/utils.py:103-104`），dict 没有这个方法，异常类型碰巧对但路径不是设计的；`timestamp` 的 daydir 实际格式串是 `%Y-%m/%d/%H.%M.%S`（`dspy/dsp/utils/utils.py:43`），与 docstring 例子「2026/03/03_10.30.00」（`dspy/dsp/utils/utils.py:37`）不符——年月之间仍是连字符。

## 6. 新人提示

- 查「某个名字是不是公共 API」：先看 `dspy/__init__.py` 有没有具名导入，再看子包 `__init__.py` 的 `__all__`；七个一级子包的 `__init__.py` 都定义了 `__all__`，星号导入拿到的就是 `__all__` 里的名字（没定义 `__all__` 的模块才拿全部不带下划线的名字）。
- 改全局配置只在主线程做一次；多线程／ async 里临时换模型用 `with dspy.context(lm=...)`（`dspy/dsp/utils/settings.py:216`）。
- 读 `dspy/core/types.py` 别按行号顺序硬啃：先读 LMMessage／LMRequest／LMResponse／LMStream 四个类，其余是 part 族与转换函数，用 grep 按类名定位。
- `dspy/dsp/` 不是弃土：settings 在这里（`dspy/dsp/utils/settings.py:51`），ColBERTv2 仍由包门面导出（`dspy/__init__.py:51`）。
- 序列化 settings 有安全代价：cloudpickle 反序列化可执行任意代码，`dspy/dsp/utils/settings.py:278-282` 的警告与 load 的默认拒绝（`dspy/dsp/utils/settings.py:311`）都要当真。
