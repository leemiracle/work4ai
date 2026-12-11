# explain-03 · 基础工具 utils（图谱层 3，20 文件）

## 1. 角色定位

`dspy/utils/` 是全仓共享的支撑层：异常分类、回调协议、并行执行、测试替身、模块保存与用量统计都住在这里，20 个文件合计 2298 行，最大单件 callback.py 也只有 392 行。它不定义任何 AI 概念（签名、模块、优化器都不在此），但三条主动脉都从这层借料：异常体系是 `dspy/__init__.py:23-42` 导出的 17 个异常类的真源；`BaseCallback` 协议被适配器、评测器、LM 客户端、工具四线消费；`ParallelExecutor` 撑起评测与优化器的多线程数据并行。另有三件「桥」——LangChain 工具转换、MCP 工具转换、可选依赖懒加载——把外部生态接进 DSPy 的 Tool 体系。

## 2. 内部结构

**异常体系（dspy/utils/exceptions.py，261 行）**：两级主干——`DSPyError(Exception)`（`dspy/utils/exceptions.py:8`）与 `LMError(DSPyError)`（`dspy/utils/exceptions.py:49`）。LMError 下五个直接子类：Transport／Configuration／UnsupportedFeature／Provider／Unexpected（`dspy/utils/exceptions.py:61`／`dspy/utils/exceptions.py:71`／`dspy/utils/exceptions.py:83`／`dspy/utils/exceptions.py:110`／`dspy/utils/exceptions.py:121`）；Provider 再分出 Auth／Billing／RateLimit／InvalidRequest／Timeout／Server 六类（`dspy/utils/exceptions.py:134` 起），InvalidRequest 又派生 ContextWindowExceeded 与 UnsupportedModel（`dspy/utils/exceptions.py:162`／`dspy/utils/exceptions.py:189`）。模块级常量 `_RETRYABLE_LM_ERRORS` 是四元组：RateLimit、Timeout、Server、Transport（`dspy/utils/exceptions.py:207`），`is_retryable_lm_error` 用 isinstance 判它（`dspy/utils/exceptions.py:210`）。另一个根下的是 `AdapterParseError(DSPyError)`（`dspy/utils/exceptions.py:224`）——注意它的 `parsed_result` 字段注解是 `str | None`（`dspy/utils/exceptions.py:243`），但 `__str__` 里直接调 `parsed_result.keys()`（`dspy/utils/exceptions.py:259`），为 None 时打印异常自身会再抛 AttributeError。

**回调协议（dspy/utils/callback.py，392 行）**：`BaseCallback` 定义六对 start／end 钩子——module、lm、adapter_format、adapter_parse、tool、evaluate（`dspy/utils/callback.py:65` 到 `dspy/utils/callback.py:241`，`grep -n 'def on_'` 共 12 个方法）。`with_callbacks` 装饰器（`dspy/utils/callback.py:258`）按事件名拼回调方法名逐个触发；`_get_active_callbacks`（`dspy/utils/callback.py:286`）把全局 `settings.callbacks` 与实例自带的 `instance.callbacks` 合并成一条链。

**并行执行（dspy/utils/parallelizer.py，262 行）**：`ParallelExecutor`（`dspy/utils/parallelizer.py:16`）七个构造参数里与并发行为直接相关的三个——num_threads=None（空则回退 `settings.num_threads`，`dspy/utils/parallelizer.py:33`）、timeout=120（`dspy/utils/parallelizer.py:24`）、straggler_limit=3（`dspy/utils/parallelizer.py:25`）。串行分支在 num_threads==1 时直接 for 循环（`dspy/utils/parallelizer.py:50`）；并行分支用 ThreadPoolExecutor（`dspy/utils/parallelizer.py:156`），每个 worker 先注入父线程的 settings 覆盖（`dspy/utils/parallelizer.py:115`），主循环每秒 wait 一轮（`dspy/utils/parallelizer.py:186`）。straggler 逻辑：只剩不超过 straggler_limit 个未完成任务时逐一查表（`dspy/utils/parallelizer.py:203`），已启动且超过 timeout 的直接标记超时（`dspy/utils/parallelizer.py:210` 的 `st` 来自 start_time_map）——还没轮到启动的任务不在超时管辖内。

**测试替身（dspy/utils/dummies.py，214 行）**：`DummyLM(BaseLM)` 三种喂法（docstring 写明三种模式：list[dict] 依次返回、dict 按输入键查、`follow_examples` 按示例复述，`dspy/utils/dummies.py:17-59`）；forward 入口在 `dspy/utils/dummies.py:127`——列表耗尽或字典没命中时返回占位答案「No more responses」（`dspy/utils/dummies.py:136-141`），不抛错；follow_examples 模式走 `_use_example`（`dspy/utils/dummies.py:94`）从消息里反查字段头。`dummy_rm`（`dspy/utils/dummies.py:162`）返回闭包检索器，打分靠 `DummyVectorizer`——它基于 n-gram 多项式哈希（`dspy/utils/dummies.py:194`），构造函数里 `random.seed(123)` 重置的是**全局**随机源（`dspy/utils/dummies.py:191`），测试里若依赖随机性会被它悄悄归零。

**小件与胶水**：`dspy/utils/__init__.py:14` 的 `download` 只比对 HEAD 拿到的远端大小与本地文件大小（`dspy/utils/__init__.py:16-19`），没有校验和；`__all__` 列了 11 个名字（`dspy/utils/__init__.py:26-38`），但 `syncify` 虽在 `dspy/utils/__init__.py:11` 导入却不在 `__all__` 里——星号导入拿不到它（包门面 `dspy/__init__.py:44` 是具名导入，不受影响）。`syncify.run_async`（`dspy/utils/syncify.py:9`）在已有事件循环的场合（Jupyter）引入 nest_asyncio 补丁（`dspy/utils/syncify.py:18-21`），否则直接 `asyncio.run`（`dspy/utils/syncify.py:23`）。`saving.load`（`dspy/utils/saving.py:27`）默认拒绝 pickle——`allow_pickle=False` 时抛 ValueError（`dspy/utils/saving.py:39-40`），与 settings 的持久化同一安全姿态；`get_dependency_versions`（`dspy/utils/saving.py:15`）记录 python／dspy／cloudpickle 三版本供加载时比对。`usage_tracker.py` 的 `track_usage` 上下文管理器（`dspy/utils/usage_tracker.py:68`）把 `UsageTracker`（`dspy/utils/usage_tracker.py:12`）塞进 `settings.context(usage_tracker=...)`，按 LM 名累计 usage 条目（`dspy/utils/usage_tracker.py:52`）。

**生态桥与懒加载**：`convert_langchain_tool`（`dspy/utils/langchain_tool.py:10`）把 LangChain BaseTool 转成 DSPy Tool（`dspy/utils/langchain_tool.py:40-47`）；`dspy/utils/mcp.py:9` 起做 MCP 工具结果到 str／list 的归一（单条文本直接降为 str，`dspy/utils/mcp.py:21`）。`lazy_import.py` 的 `require`（`dspy/utils/lazy_import.py:140`）：已安装返回带每模块锁的 `_LazyModule` 代理（`dspy/utils/lazy_import.py:51-52` 定义模块级双锁），未安装返回 stub、首次属性访问才抛带 `pip install dspy[extra]` 提示的 ImportError；`is_available`（`dspy/utils/lazy_import.py:132`）用 find_spec 探测而不真导入。`_INSTALL_HINTS` 七项把模块名映射到安装组（`dspy/utils/lazy_import.py:40-48`，如 langchain_core→langchain）。

**其余杂项**：constants.py 两行定义哨兵 `IS_TYPE_UNDEFINED`（`dspy/utils/constants.py:1-2`）；hasher.py 提供 few-shot 演示哈希，类属性 `dispatch: dict = {}` 无人使用（`dspy/utils/hasher.py:19`）；magicattr.py 支持嵌套路径 get／set（`dspy/utils/magicattr.py:18`）；annotation.py 的 `experimental` 装饰器给 docstring 加实验期声明，可带版本号（`dspy/utils/annotation.py:16`）；logging_utils.py 的 `DSPyLoggingStream` 包装 stderr 且可整体静音（`dspy/utils/logging_utils.py:9`，开关在 `dspy/utils/logging_utils.py:40` 与 `dspy/utils/logging_utils.py:48`）；inspect_history.py 的 `pretty_print_history`（`dspy/utils/inspect_history.py:27`）是 `dspy.inspect_history` 的打印引擎；caching.py 定义 `DSPY_CACHEDIR`（env 覆盖，默认 `~/.dspy_cache`，`dspy/utils/caching.py:4-5`）；Unbatchify（`dspy/utils/unbatchify.py:8`）把批量函数拆成逐条异步接口。

## 3. 外部连接

- 异常体系：LM 客户端在 `dspy/clients/lm.py:730` 起把 litellm 抛出的原始错误按字符串映射成这组类型化异常；`is_retryable_lm_error` 除包门面导出外仓内无消费者——它是给**用户侧重试逻辑**用的公共判定器。
- `with_callbacks` 的消费者六处：`dspy/primitives/module.py`（`__call__`／`acall`）、`dspy/clients/base_lm.py`（`__call__`／`acall`）、`dspy/adapters/types/tool.py`、`dspy/evaluate/evaluate.py`、`dspy/retrievers/retrieve.py`，以及 `dspy/adapters/base.py`——它在 `__init_subclass__` 里给每个适配器子类的 `format`／`parse` 打上装饰（`dspy/adapters/base.py:79-81`），对应 adapter_format／adapter_parse 两对钩子。六对钩子都有触发点。
- `ParallelExecutor` 两个消费者：`dspy/evaluate/evaluate.py`（评测并行）与 `dspy/predict/parallel.py`。
- `track_usage` 开关被 `dspy/clients/lm.py` 读、同名上下文管理器被 `dspy/primitives/module.py` 用；`magicattr` 被 `dspy/primitives/module.py` 用于嵌套属性读写；`get_dependency_versions` 被 `dspy/primitives/base_module.py` 的保存路径调用。
- `IS_TYPE_UNDEFINED` 哨兵在 `dspy/signatures/field.py`、`dspy/signatures/signature.py`、`dspy/predict/predict.py` 三处流通——字段默认值「未定义」与用户显式 None 的区分靠它。
- 缓存目录有两处独立实现：`dspy/utils/caching.py:5` 与 `dspy/clients/__init__.py:15` 各写了一遍「env 覆盖或 `~/.dspy_cache`」；`dspy/clients/utils_finetune.py:8` 导入的是 utils 版。`create_subdir_in_cachedir` 仓内无消费者，属预留 API。
- `DummyLM` 继承自 `dspy/clients/base_lm.py:49` 的 BaseLM，因此能直接 `dspy.configure(lm=DummyLM(...))` 进预测链路；`Unbatchify` 的唯一消费者是 `dspy/retrievers/embeddings.py`。

## 4. 数据流

以一次评测并行调用为例：`Evaluate` 构造 `ParallelExecutor`，每个 worker 先复制调用线程的 settings 覆盖（`dspy/utils/parallelizer.py:115`）再执行用户函数——这保证 `dspy.context(lm=...)` 设的临时模型在子线程不丢。函数内部的 LM 调用若失败，litellm 原始异常先经 `dspy/clients/lm.py` 的映射表转成类型化异常，向上穿过 `with_callbacks` 包住的调用链——每次异常都会触发对应 end 钩子的 exception 参数（如 `dspy/utils/callback.py:113` 的 on_lm_end）。用户想按类型重试时调 `is_retryable_lm_error`（判定就是 `dspy/utils/exceptions.py:221` 的一次 isinstance）。若调用发生在 `track_usage` 块内，LM 完成时的 usage 条目被 append 进 tracker（`dspy/utils/usage_tracker.py:52-55`，空条目丢弃），退出块后 `get_total_tokens` 按 LM 名归并（`dspy/utils/usage_tracker.py:57`）。

## 5. 设计决策

- **异常分类学先于重试策略**：先按「谁的错」分层（transport／provider／配置／不支持），再在模块级用四元组圈出可重试集合（`dspy/utils/exceptions.py:207`）——新增可重试类型只改一处，不改判定逻辑。
- **懒加载把可选依赖挡在 import 之外**：`require` 返回代理而非真导入（`dspy/utils/lazy_import.py:147-148` 的 docstring 说明了并发首次访问的锁保护），使 `pip install dspy` 的最小安装不因缺 weaviate／optuna 而失败。
- **并行执行不偷换配置**：worker 注入父线程 overrides（`dspy/utils/parallelizer.py:115`）而不是共享全局——与 settings 属主制（configure 只许属主线程）配套，多线程下配置可见性可预期。
- **pickle 默认拒绝**：saving.load 与 settings.load 同一姿态——反序列化即执行代码，宁可让用户显式写 `allow_pickle=True`（`dspy/utils/saving.py:34` 的 docstring 直说 dangerous）。
- **已知毛边**：AdapterParseError 的 `parsed_result=None` 路径会二次爆炸（见 §2）；`DummyVectorizer` 重置全局随机种子（`dspy/utils/dummies.py:191`）会让同进程其他随机行为失去随机性；`Unbatchify` 的 zip 用 `strict=False`（`dspy/utils/unbatchify.py:70`），batch_fn 返回短列表时尾部 future 无人 complete。

## 6. 新人提示

- 找「某错误该不该重试」：看 `dspy/utils/exceptions.py:207` 的四元组，别背类名——映射关系可能随版本变。
- 写回调只继承 `BaseCallback` 覆写需要的钩子，全局挂 `dspy.configure(callbacks=[...])`、单实例挂构造参数，两路会自动合并（`dspy/utils/callback.py:286`）。
- 单测里配 `DummyLM` 先读 `dspy/utils/dummies.py:17` 起的三模式 docstring，喂错形态最常见的症状是拿到占位答案「No more responses」（`dspy/utils/dummies.py:136-141`）而不是断言失败。
- 静音 DSPy 的事件日志用 `dspy.utils.logging_utils.disable_logging`（`dspy/utils/logging_utils.py:40`），别去改 logger 等级——事件日志走的是这条独立流。
- 统计 token 消耗把业务包进 `with dspy.track_usage() as tracker`，退出后 `tracker.get_total_tokens()` 按 LM 名给总量（`dspy/utils/usage_tracker.py:57`）。
- 环境变量 `DSPY_CACHEDIR` 能挪缓存目录，但要记得它同时影响 utils 版与 clients 版两处定义（§3 的双实现）。
