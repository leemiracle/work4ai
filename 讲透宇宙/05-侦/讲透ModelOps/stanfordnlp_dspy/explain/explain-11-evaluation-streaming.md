# explain-11 · 评测与流式：Evaluate 管线与 token 级输出（图谱层 11＋层 12，4＋4 文件）

## 1. 角色定位

`dspy/evaluate/`（884 行）回答「程序好不好」：`dspy/evaluate/evaluate.py`（399 行）的 Evaluate 是全仓优化器共用的评测后端，`dspy/evaluate/metrics.py`（348 行）12 个模块级度量函数，`dspy/evaluate/auto_evaluation.py`（123 行）是 LLM 当裁判的语义度量。`dspy/streaming/`（900 行）回答「怎么逐 token 吐给用户」：`dspy/streaming/streamify.py`（288 行）是把任意 program 变流式生成器的总入口，`dspy/streaming/streaming_listener.py`（415 行）按适配器方言切字段边界，`dspy/streaming/messages.py`（184 行）定义两件消息类型＋回调桥。门面口径：evaluate 的 `__all__` 恰 8 项（`dspy/evaluate/__init__.py:5-14`），F1／HotPotF1 定义了但不在其中；streaming 在主门面只出 streamify 一名（`dspy/__init__.py:47`）。

## 2. 内部结构

**Evaluate（evaluate.py）**：十具名参数全 keyword-only（`*` 在 `dspy/evaluate/evaluate.py:73`，清单 `dspy/evaluate/evaluate.py:71-84`，其后还有 `**kwargs`）；旧参数 return_outputs 显式拒绝（`dspy/evaluate/evaluate.py:113-114`）。`__call__` 挂 @with_callbacks（`dspy/evaluate/evaluate.py:116`），核心三步：ParallelExecutor 并行跑 devset，max_errors 未设则继承 `dspy.settings.max_errors`（`dspy/evaluate/evaluate.py:165`）；每条例子 `program(**example.inputs())` 后 `metric(example, prediction)`（`dspy/evaluate/evaluate.py:171-172`）；异常结果整体替换为 `(dspy.Prediction(), self.failure_score)`（`dspy/evaluate/evaluate.py:178`）。汇总分母是全 devset（`dspy/evaluate/evaluate.py:180`），最终 `EvaluationResult(score=round(100 * ncorrect / ntotal, 2))`（`dspy/evaluate/evaluate.py:224`）——EvaluationResult 继承 Prediction（`dspy/evaluate/evaluate.py:48`）；`_construct_result_table` 方法名有注释钉死不许改——外部 tracing 工具 monkey patch 它（`dspy/evaluate/evaluate.py:246`）。

**手工度量（metrics.py）**：12 个模块级函数（grep 实证）。EM／F1／HotPotF1 同款检查——answers_list 非 list 即 ValueError（`dspy/evaluate/metrics.py:34`、`dspy/evaluate/metrics.py:58`、`dspy/evaluate/metrics.py:82`）。normalize_text 管线终态 `white_space_fix(remove_articles(remove_punc(lower(s))))`（`dspy/evaluate/metrics.py:123`），先过 NFD（`dspy/evaluate/metrics.py:108`）。f1_score 双空 edge 打印诊断后仍返 0（`dspy/evaluate/metrics.py:169-174`）；HotPotF1 的 yes/no/noanswer 与真值不一致直接 0 分（`dspy/evaluate/metrics.py:204-207`）。answer_exact_match 按 str／list 两分支走，其余 raise ValueError（`dspy/evaluate/metrics.py:317`）；answer_passage_match 对 pred.context 调 _passage_match，后者从旧世界 dsp 借 DPR 归一（`dspy/evaluate/metrics.py:261`）。

**LLM 裁判（auto_evaluation.py）**：SemanticRecallPrecision 签名三输入两输出（`dspy/evaluate/auto_evaluation.py:7`），可分解版加 key ideas／discussion（`dspy/evaluate/auto_evaluation.py:20`）；f1_score 合成 precision／recall 并 clamp 到 [0,1]（`dspy/evaluate/auto_evaluation.py:36-39`）。SemanticF1 的 threshold 默认 0.66（`dspy/evaluate/auto_evaluation.py:50`），forward 返回是全仓「metric 双态协议」的样板：`Prediction(score=score if trace is None else score >= self.threshold)`（`dspy/evaluate/auto_evaluation.py:62`）——Evaluate 直评拿浮点、优化器标注拿布尔。CompleteAndGrounded 持两个 ChainOfThought 评 groundedness 与 completeness 再 f1 合成（`dspy/evaluate/auto_evaluation.py:121`）。

**流式装配（streamify.py）**：streamify(program) 顺序——传了 stream_listeners 才用 find_predictor_for_stream_listeners 把它们映射到 predict_id，缺省空列表则不挂监听器（`dspy/streaming/streamify.py:157-161`），异步程序走 acall 否则 asyncify（`dspy/streaming/streamify.py:163-166`），callbacks 里补 StatusStreamingCallback（`dspy/streaming/streamify.py:168-171`）；运行时 `settings.context(send_stream=stream, ...)` 包住程序调用（`dspy/streaming/streamify.py:173-177`），事件经 anyio 内存流（缓冲 16，`dspy/streaming/streamify.py:180`）进消费循环，按值分路：litellm chunk 按 predict_id 分发给 listener.receive（`dspy/streaming/streamify.py:192-196`），没有 listener 时直通保兼容（`dspy/streaming/streamify.py:186-188`）；StatusMessage 直吐（`dspy/streaming/streamify.py:197`）；Prediction 触发 listener.finalize，缓存命中或字段从未 stream_start 的仍整体吐出（`dspy/streaming/streamify.py:199-212`）。同步需求走 apply_sync_streaming——contextvars.copy_context 保上下文（`dspy/streaming/streamify.py:237`）、守护线程跑生产者。streaming_response 把流翻成 SSE：Prediction 序列化成 `{"prediction": dict(value.items(include_dspy=False))}`（`dspy/streaming/streamify.py:276-277`）、litellm chunk 走 `{"chunk": value.json()}`（`dspy/streaming/streamify.py:278-280`）、未知类型 ValueError（`dspy/streaming/streamify.py:287`）、尾包 [DONE]（`dspy/streaming/streamify.py:288`）。

**字段切分（streaming_listener.py）**：支持面 ADAPTER_SUPPORT_STREAMING 恰三家 Chat／XML／JSON（`dspy/streaming/streaming_listener.py:23`）；ChatAdapter 的字段结束符是 `\[\[ ## (\w+) ## \]\]` 正则（`dspy/streaming/streaming_listener.py:62`）。receive 主路：不认识的适配器 ValueError（`dspy/streaming/streaming_listener.py:120-124`）；自定义类型只要 is_streamable／parse_stream_chunk 两钩子齐全即接管（`dspy/streaming/streaming_listener.py:141-148`）；token 从 chunk.choices[0].delta.content 取（`dspy/streaming/streaming_listener.py:158`）；缓存命中快路——单 chunk 已含完整字段就整体吐（`dspy/streaming/streaming_listener.py:164-175`）。流中段 field_start_queue 缓冲到起始符完整（JSONAdapter 要拼 "{" 前缀，`dspy/streaming/streaming_listener.py:198-203`），field_end_queue 超 10 个 token 强制吐——注释自认「10 is a heuristic number」（`dspy/streaming/streaming_listener.py:224`）。JSON 分支最特殊：jiter.from_json 完整解析判字段结束（`dspy/streaming/streaming_listener.py:250`），再用 partial_mode="trailing-strings" 探测第二键名（`dspy/streaming/streaming_listener.py:263-284`）；flush 按方言找边界（XML `</field>` 在 `dspy/streaming/streaming_listener.py:324`、Chat 在 `dspy/streaming/streaming_listener.py:328`）。find_predictor 两个 ValueError：字段名多模块重名（`dspy/streaming/streaming_listener.py:395-399`）、字段不存在（`dspy/streaming/streaming_listener.py:407-412`）。

**消息与回调（messages.py）**：StreamResponse 四字段 dataclass（is_last_chunk 在 `dspy/streaming/messages.py:17`），StatusMessage 包装进度文本（`dspy/streaming/messages.py:20`）；sync_send_to_stream 解「同步回调里发异步流」——已有事件循环就开新 loop 跑（`dspy/streaming/messages.py:45`）。StatusMessageProvider 六钩子只有 tool 两钩子有默认文案——"Calling tool {name}..."（`dspy/streaming/messages.py:75`）与 "Tool calling finished!..."（`dspy/streaming/messages.py:79`），module／lm 四钩子默认 pass（`dspy/streaming/messages.py:81-95`）；StatusStreamingCallback 六个 on_* 处理器统一读 settings.send_stream，on_tool_start 跳过 finish 工具（`dspy/streaming/messages.py:109`）、on_tool_end 跳过 "Completed."（`dspy/streaming/messages.py:123`）——不漏 ReAct 心跳噪声。

## 3. 外部连接

- 上游消费者：Evaluate 被 teleprompt 九个文件共十一处构造（grep 实证）——bettertogether（`dspy/teleprompt/bettertogether.py:621`）、bootstrap_trace（`dspy/teleprompt/bootstrap_trace.py:44`）、gepa（`dspy/teleprompt/gepa/gepa_utils.py:182`）、grpo（`dspy/teleprompt/grpo.py:125`）、optuna（`dspy/teleprompt/teleprompt_optuna.py:57`）、copro（`dspy/teleprompt/copro_optimizer.py:137`）等；另有 `dspy/utils/callback.py:355` 的 isinstance 分支识别它。
- metrics 的包内唯一消费者是 majority 聚合：aggregation.py 导 normalize_text 当默认归一（`dspy/predict/aggregation.py:6`）；answer_exact_match／answer_passage_match／EM／F1／SemanticF1／CompleteAndGrounded 包内零调用方（tests only），全是面向用户的公开面。
- streaming 包内接线极薄：主门面只导 streamify（`dspy/__init__.py:47`）；StatusMessage／StatusMessageProvider 又经 `dspy/utils/__init__.py:5` 再导出进 dspy.utils 命名空间。
- 与 predict 层的握手点：settings.send_stream 默认 None（`dspy/dsp/utils/settings.py:23`）、stream_listeners 默认 []（`dspy/dsp/utils/settings.py:29`）；Predict._should_stream 读这两项判断是否流式（`dspy/predict/predict.py:244-246`），非流式路径显式 `send_stream=None` 抑制（`dspy/predict/predict.py:259`）；LM 侧在 `dspy/clients/lm.py:453` 把 chunk 转发进流。StreamListener 的自定义类型钩子（is_streamable／parse_stream_chunk）直通 explain-08 的 Type 基类。

## 4. 数据流

一次 `streamify(program)(question=...)` 的全程：streamify 装配 listeners＋callback → settings.context 注入 send_stream → Predict._should_stream 命中 → LM 每 token 的 litellm chunk 经 `dspy/clients/lm.py:453` 送进流 → 消费循环按 predict_id 找 listener → receive 跨 chunk 攒字段 → 每段完整字段包 StreamResponse 吐出 → Prediction 到达时 finalize 补尾段 → 同步场景 apply_sync_streaming 线程＋Queue 桥接 → 上 HTTP 时 streaming_response 逐段裹 `data: {...}\n\n`、以 [DONE] 收尾。评测侧短得多：Evaluate 拿 devset＋metric，ParallelExecutor 并行调 program→metric，None 结果替换成 failure_score，求和取百分制两位小数包 EvaluationResult——异常例子不炸全局但吃掉分母份额。

## 5. 设计决策

- **metric 双态协议是全仓约定**：同一个 metric 在 Evaluate 直评时（trace=None）返 float、在优化器标注时返 bool——SemanticF1（`dspy/evaluate/auto_evaluation.py:62`）与 CompleteAndGrounded（`dspy/evaluate/auto_evaluation.py:122-123`）都按此写；自写 metric 忘了这层会在优化器里拿到不可用的分数。
- **失败语义显式化**：failure_score 默认 0，坏例子统一替换不中断（`dspy/evaluate/evaluate.py:178`）——大 devset 不被单例炸停，代价是错误混进分数不显眼。
- **流式边界按方言分治**：Chat 靠 `[[ ## field ## ]]`、XML 靠闭合标签、JSON 靠 jiter 增量解析——三种识别器全塞在 listener 一个类里，TODO 自认要拆进各 Adapter（`dspy/streaming/streaming_listener.py:230-232`）；无 listener 时 litellm chunk 原样吐（`dspy/streaming/streamify.py:186-188`）——退化路径有兜底。
- **已知毛边**：metrics 三处重复的 answers_list 检查；10-token 缓冲是经验值无自适应（`dspy/streaming/streaming_listener.py:224`）。

## 6. 新人提示

- Evaluate 的分数是百分制两位小数（`dspy/evaluate/evaluate.py:224`），别按 0-1 口径解读；metric 崩掉的例子归零计——查 EvaluationResult.results 定位。
- 用 F1／HotPotF1 记得从模块路径导入：`dspy/evaluate/metrics.py:39` 与 `dspy/evaluate/metrics.py:63` 定义了它们但不在 `__all__`（`dspy/evaluate/__init__.py:5-14` 只列 8 名）。
- 写自定义 metric 先想清楚消费方：只给 Evaluate 用就返 float；要给优化器当标注就实现 trace 非 None 返 bool 的分支（照抄 `dspy/evaluate/auto_evaluation.py:62`）。
- streamify 默认 async_streaming=True；同步代码直接拿迭代器即可，但生产者线程是 daemon，主进程退出时流可能截断。
- StreamListener 报「字段名不唯一」是 find_predictor 的防呆（`dspy/streaming/streaming_listener.py:395-399`）：多模块同名字段时须自己构造 listeners 明确指派，别用自动发现。
- on_tool_start 的 finish 过滤（`dspy/streaming/messages.py:109`）是给 ReAct 静音心跳工具的——自定义工具叫 "finish" 会被无声吞掉状态消息，换名字即可。想加进度提示就继承 StatusMessageProvider 覆写 lm_start 等四钩子（`dspy/streaming/messages.py:81-95` 默认全 pass）。
