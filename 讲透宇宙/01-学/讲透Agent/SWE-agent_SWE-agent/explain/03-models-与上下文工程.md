# 03 · models 层：LiteLLM 统一网关与上下文工程管线

## 一、角色定位

`sweagent/agent/models.py` 和 `history_processors.py` 合起来回答两个问题："怎么跟任何一家模型供应商对话"与"怎么让长任务的对话不撑爆上下文"。前者把 litellm 包装成带成本熔断、重试策略、多 key 轮换的统一网关 `LiteLLMModel`（`models.py:578`）；后者提供七种可自由串接的 history processor，是公开代码库里少见的"上下文工程"（context engineering）完整实战范本——压缩、标记、缓存控制、多模态解析各成一器，用 pydantic 判别联合（`history_processors.py:390-399`）串成管线。两个文件在图谱里都是高度数节点：models.py 是 agent 主循环唯一的查询出口，history_processors.py 则被 DefaultAgentConfig 与每个变体配置引用。

## 二、内部结构

**配置五态 + 工厂**。`ModelConfig` 联合类型（`models.py:263-270`）：`GenericAPIModelConfig`（真模型）/`ReplayModelConfig`（回放）/`InstantEmptySubmitModelConfig`（秒交空补丁）/`HumanModelConfig`/`HumanThoughtModelConfig`。`get_model` 工厂（`models.py:875-903`）先做"名字改宗"——用户写 `name: human` 时把通用配置转成对应专用配置（`models.py:881-888`），再按类型实例化。`GenericAPIModelConfig`（`models.py:66`）的字段密度就是一份生产级清单：`per_instance_cost_limit=3.0`（`models.py:73-76`）、`temperature=0.0`、`api_key` 支持 `key1:::key2` 多 key 拼接与 `$ENV_VAR` 引用（`models.py:85-91`）、`completion_kwargs` 透传任意 litellm 参数（`models.py:95-96`）、`fallbacks` 故障转移（`models.py:113-117`）、`custom_tokenizer` 本地模型成本核算（`models.py:146-150`）。

**统计双层账本**。`GLOBAL_STATS`（`models.py:283`）+ `GLOBAL_STATS_LOCK`（`models.py:288`）跨实例累计总成本；`InstanceStats`（`models.py:292`）记单实例四元组（cost/tokens_sent/tokens_received/api_calls），还实现了 `__add__`/`__sub__`（`models.py:300-308`），RetryAgent 直接把子 agent 账本相加。

**LiteLLMModel 构造期**（`models.py:579-625`）：deepcopy 配置隔离实例；function calling 能力探测（`models.py:587-594`）；`litellm_model_cost` 查表拿 max_input/output_tokens，查不到有本地模型提示（`models.py:699-700`）；Claude 3.7/4 系列特判——没挂 128k beta header 就强制 64k 输出（`models.py:608-620`，注释直接指向 PR #1016）。

**HumanModel 全家**。`HumanModel`（`models.py:344`）把人当模型：readline 历史持久化（`models.py:355-370`）、多行命令续读（`models.py:395-404`）、`start_multiline_command` 任意多行（`models.py:405-412`）、反转义 `\n`（`models.py:414-415`）。三个测试彩蛋通道：`spend_money` 手动记账（`models.py:416-419`）、`_handle_raise_commands` 用文本命令触发任意异常（`models.py:328-341`，`raise_cost`/`raise_context` 等——端到端测试错误路径不用真烧钱）、`HumanThoughtModel` 用 `END_THOUGHT` 分隔思想与行动（`models.py:446-461`）。

**七种处理器**（全部 pydantic 模型、以 `type` 判别）：`DefaultHistoryProcessor` 恒等（`history_processors.py:74-82`）；`LastNObservations` 经典压缩（`history_processors.py:85`）；`TagToolCallObservations` 打标（`history_processors.py:179`）；`ClosedWindowHistoryProcessor` 窗口去重（`history_processors.py:215`）；`CacheControlHistoryProcessor` 缓存控制（`history_processors.py:261`）；`RemoveRegex` 正则删除（`history_processors.py:305`）；`ImageParsingHistoryProcessor` 内嵌图片升级（`history_processors.py:340`）。

## 三、外部连接

- **agent 主循环**：`DefaultAgent.forward` 调 `model.query(history)`；`messages` property 串联 processors（`agents.py:547-549`）；HumanModel/HumanThoughtModel 还反向决定解析器选择（`agents.py:467-470`）。
- **litellm 生态**：`litellm.completion`（`models.py:722`）、`token_counter`（`models.py:690`）、`completion_cost`（`models.py:744`）、`register_model`（`models.py:598`）——成本与限额全部依赖 litellm 的模型注册表，本地/新模型必须手动补登记。
- **exceptions 字典**：本文件是 `sweagent/exceptions.py` 的最大消费者——`ContextWindowExceededError`/`TotalCostLimitExceededError`/`InstanceCostLimitExceededError`/`InstanceCallLimitExceededError` 都在这里抛出，主循环按类分流处置。
- **tenacity 重试**：`Retrying` 装配随机指数退避（`models.py:809-833`）。
- **tools 配置**：构造时读 `tools.use_function_calling`（`models.py:587`）决定是否带 `tools` 参数（`models.py:708-709`）；`_history_to_messages` 处理 tool_call 消息结构（`models.py:854-860`）。

## 四、数据流

一次 `LiteLLMModel.query()`（`models.py:794-838`）的数据流：

1. **history → messages**：`_history_to_messages`（`models.py:840-872`）deepcopy 后逐条转换：`convert_system_to_user` 兼容 o1 类模型（`models.py:846-849`）；tool 消息只取第一个 tool_call_id（`models.py:858-859` 注释"Only one tool call per observations"）；`cache_control` 与 `thinking_blocks` 透传（`models.py:863-868`）。
2. **预检**：`_single_query`（`models.py:679-781`）先 `_sleep` 节流（`models.py:672-677`，按 `delay` 匀速防止共享 API 打爆）；token 计数前先剥 `cache_control`/`thinking_blocks`（`models.py:683-689`，litellm bug #1109 的 workaround）；输入超限**在发请求前**抛 `ContextWindowExceededError`（`models.py:701-703`）——省一次注定失败的 API 调用。
3. **调用**：`litellm.completion`（`models.py:722-733`），anthropic 供应商强制 `max_tokens`（`models.py:712-713`）；User-Agent 统一带 `swe-agent/{version}`（`models.py:716-719`）；litellm 的三类异常翻译成自家异常（`models.py:734-741`）。
4. **记账与熔断**：`completion_cost` 失败且配了正数限额 → `ModelConfigurationError` 硬错（`models.py:747-754`，防"算不出钱=不限额"的静默失控）；`_update_stats`（`models.py:632-670`）持锁更新全局账本后三连检：总成本→单实例成本→单实例调用次数，任一超限抛对应异常。
5. **重试包裹**：`Retrying` 默认 20 次、10-120s 随机指数退避（`RetryConfig`，`models.py:55-63`）；排除清单（`models.py:813-830`）语义是"重试也没用的不重试"——上下文超限、成本超限、认证失败、参数不支持等 15 类直接穿透。

**上下文管线**（DefaultAgent 每步组装 messages 时）：`LastNObservations.__call__`（`history_processors.py:157-176`）把旧观察替换为 `Old environment output: (n lines omitted)`；关键细节是 `_get_omit_indices`（`history_processors.py:147-155`）永不删第一条观察（instance template），且 `polling` 参数让删除动作每 N 步才对齐一次——用"保留 n 到 n+polling 条"的模糊窗口换取缓存命中（`history_processors.py:117-122`）；`always_keep_output_for_tags`/`always_remove_output_for_tags`（`history_processors.py:124-132`）给工具层留了"这条观察必须保留/必须删"的细粒度豁免，与 `TagToolCallObservations`（按 function 名打标，`history_processors.py:199-206`）配合形成标记→豁免的闭环。`ClosedWindowHistoryProcessor`（`history_processors.py:230-258`）倒序扫历史，每个文件只留最后一扇窗口，旧窗口压成 `Outdated window with N lines omitted`。`CacheControlHistoryProcessor`（`history_processors.py:288-302`）倒序清标再给最后 n 条 user/tool 消息打 ephemeral 标记；tool 角色有专门的 workaround 分支（`history_processors.py:64-67`）。

## 五、设计决策

**决策一：API key 按线程亲和**。`choose_api_key_by_thread=True`（`models.py:119-123`）+ `_THREADS_THAT_USED_API_KEYS` 顺序表（`models.py:51`、`models.py:182-190`）：同一 worker 线程永远拿同一把 key，只为让 prompt caching 生效——批处理省钱的关键不是多 key 本身，而是"同 key 同缓存前缀"。

**决策二：压缩与缓存的对立统一**。`LastNObservations` 的 docstring 直言它会毁掉 prompt caching（`history_processors.py:106-107`），于是有了 polling 参数的折中（`history_processors.py:108-111`）；更进一步，`CacheControlHistoryProcessor` 干脆反向操作——不改内容只打缓存标记。这套"压缩省 token vs 缓存省费用"的权衡被做成了可组合的旋钮，是上下文工程的核心张力最干净的代码表达。

**决策三：预测性熔断优于事后补救**。输入 token 预检（`models.py:701-703`）、成本算不出就拒绝跑（`models.py:747-754`）、RetryAgent 预算下沉（见第 2 篇），三个层次都是"在错误发生前掐灭"。

**决策四：测试模型与生产模型同构**。`PredeterminedTestModel`（`models.py:529`）、`InstantEmptySubmitTestModel`（`models.py:551`）、`ReplayModel`（`models.py:464`）与 `HumanModel` 全部实现同一个 `query` 接口，`_handle_raise_commands` 让测试脚本用 `raise_context` 一个字符串就能注入任意故障路径（`models.py:328-341`）——CI 不花一分钱也能全覆盖错误分支。

**决策五：n>1 采样逐次调用**。`_query` 对 n 个样本循环 `_single_query`（`models.py:788-792`，注释自嘲"not needed for openai, but oh well"）——牺牲批量折扣换供应商兼容性，是 action_sampler（详见第 2 篇）多臂采样的支撑。

## 六、新人提示

1. 换本地/自部署模型的三件套：`api_base` + `max_input_tokens`/`max_output_tokens` 显式给值 + 两个 cost limit 置 0（`models.py:695-700`、`models.py:747-754` 的报错信息就是权威指南）。
2. 自定义 processor 记住三件事：必须可序列化（进配置 YAML）、`__call__` 必须幂等（每步都重跑）、别动 `is_demo` 与首条 instance observation（`LastNObservations` 特意保护它们）。
3. 排查"为什么费用异常"看 debug 日志四元组（`models.py:641-652`）；`GLOBAL_STATS` 是进程级单例，多 RunBatch 同进程跑会共享总账。
4. `RemoveRegex` 默认删 `<diff>.*</diff>`（`history_processors.py:308`）——想让模型记住历史 diff 时记得覆盖它；它对 content 为多模态列表的情况单独处理（`history_processors.py:327-331`）。
5. Claude 用户优先加 `CacheControlHistoryProcessor`（`last_n_messages: 2`），并发/重采样场景降为 1（`history_processors.py:269-274` 的 docstring 是最准的用法说明）。
6. `ImageParsingHistoryProcessor` 只认 png/jpeg/webp（`history_processors.py:344`）且仅处理 user/tool 消息（`history_processors.py:353-354`）；`image/jpg` 会被纠成 `image/jpeg`（`history_processors.py:377`）。
