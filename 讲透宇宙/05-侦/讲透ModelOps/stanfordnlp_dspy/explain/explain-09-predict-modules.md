# explain-09 · 预测模块：从 Predict 到各类 agent 形态（图谱层 10，20 文件）

## 1. 角色定位

`dspy/predict/` 是用户摸得最多的一层：`dspy/predict/predict.py`（420 行）的 Predict 是全仓一切模块的基座——签名进、Prediction 出、中间把 LM／适配器／trace 全部接通；`dspy/predict/rlm.py`（740 行）是最重的单体（REPL 式长上下文 agent，沙箱细节见 explain-05）；`dspy/predict/react.py` 与 `dspy/predict/react_v2.py` 是两代 ReAct（v2 原生函数调用＋@experimental）；`dspy/predict/program_of_thought.py`＋`dspy/predict/code_act.py` 走「写代码解题」线；`dspy/predict/refine.py`／`best_of_n.py`／`multi_chain_comparison.py` 是三种自改进包装；`dspy/predict/parallel.py` 并行执行器、`dspy/predict/knn.py` 向量近邻取例、`dspy/predict/aggregation.py` 的 majority 收票；`dspy/predict/chain_of_thought.py`（41 行）小而核心。子包 avatar/ 四件是独立的「角色扮演 agent」实现。`dspy/predict/parameter.py` 只有两行——`class Parameter: pass` 标记类（`dspy/predict/parameter.py:1-2`），却是 Predict 双继承的一角与参数遍历的依据。包门面 `__all__` 14 项（`dspy/predict/__init__.py:15-30`），Avatar 不在其中。

## 2. 内部结构

**Predict（dspy/predict/predict.py）**：双继承 Module＋Parameter（`dspy/predict/predict.py:42`），`__init__` 里 stage 取随机八字节十六进制（`dspy/predict/predict.py:59`）。调用链三段式：`_forward_preprocess`（`dspy/predict/predict.py:141-231`）——三个特权参数 signature／demos／config 先 pop；LM 解析顺序 kwargs 传入 → self.lm → settings.lm，None 与字符串两种错误各有手把手文案（`dspy/predict/predict.py:149-163`）；temperature ≤0.15 且 n>1 时强制 0.7 保随机性（`dspy/predict/predict.py:167-172`）；输入字段默认值回填、多余字段与缺字段都打 warning（`dspy/predict/predict.py:185-230`），类型不匹配检查由 `settings.warn_on_type_mismatch` 开关控制（`dspy/predict/predict.py:201`）。forward 本体取 `settings.adapter or ChatAdapter()`（`dspy/predict/predict.py:253`）跑适配器，流式场景包 `caller_predict` 上下文、非流式显式 `send_stream=None`（`dspy/predict/predict.py:255-260`）；`_forward_postprocess` 把 completions 包成 Prediction 并把 (self, kwargs, pred) 三元组写进 settings.trace（`dspy/predict/predict.py:233-240`）。状态侧：dump_state 逐字段 serialize_object（`dspy/predict/predict.py:70-89`）；load_state 剥 `UNSAFE_LM_STATE_KEYS` 三键（api_base／base_url／model_list，`dspy/predict/predict.py:21`）并联动 BaseLM 的自定义类闸（`dspy/predict/predict.py:109-111`）；≤2.5 的 extended_signature 直接 NotImplementedError（`dspy/predict/predict.py:116-117`）。文件尾还留着一段 TODO：context／init／forward 三方谁主导待定（`dspy/predict/predict.py:417-420`）。类型检查是手写的 typeguard 替代品 `_check_type`，Union／Literal／list／dict／tuple／set 全分支（`dspy/predict/predict.py:339-396`），另放行「str 注解给 list[str]」特例（`dspy/predict/predict.py:331-335`）。

**两代 ReAct**：v1（`dspy/predict/react.py`）文本协议——Literal[tuple(tools)] 约束 next_tool_name（`dspy/predict/react.py:77`），自动注入 finish 工具（`dspy/predict/react.py:62-67`），轨迹是字符串字段拼进签名（`dspy/predict/react.py:73-79`）；上下文爆了就 truncate_trajectory 丢最老一轮（四键）重试三次（`dspy/predict/react.py:145-155`），只剩一轮可丢时 ValueError（`dspy/predict/react.py:175-180`）；收尾用 ChainOfThought extract（`dspy/predict/react.py:88`）。v2（`dspy/predict/react_v2.py`）换原生函数调用——签名字段是 `history: dspy.History`＋`tools: list[dspy.Tool]` 输入、`next_thought: Reasoning`＋`tool_calls: ToolCalls` 输出（`dspy/predict/react_v2.py:68-71`）；submit 是保留名，撞名即 ValueError（`dspy/predict/react_v2.py:31-32`），其 schema 从输出字段注解现生成（`dspy/predict/react_v2.py:47-51`）；主循环三种异常分类退出（parse_error／context_window_exceeded），拿不到 final_outputs 时 `_forced_submit` 用 tool_choice 强制调 submit 再试一把（`dspy/predict/react_v2.py:178-181`），返回的 Prediction 带 history 与 termination_reason（`dspy/predict/react_v2.py:124`）。

**代码线三件**：ProgramOfThought 三条 ChainOfThought 子链 generate→regenerate→answer（`dspy/predict/program_of_thought.py:44-61`），`_parse_code` 老练地剥围栏、截 `---`、给末行未闭合赋值补变量名（`dspy/predict/program_of_thought.py:126-138`），错误循环到 max_iters 抛 RuntimeError 并 shutdown 解释器（`dspy/predict/program_of_thought.py:168-170`）。CodeAct 双继承 ReAct＋ProgramOfThought（`dspy/predict/code_act.py:14`），只收纯函数（isfunction 校验，`dspy/predict/code_act.py:45-48`），forward 开头先用 inspect.getsource 把每个工具的源码定义进解释器（`dspy/predict/code_act.py:91-93`），靠模型回 `finished` 布尔跳出循环（`dspy/predict/code_act.py:113-115`）。RLM 是「LLM 在沙箱里编程」的最完整形态：八参构造（max_iterations=20／max_llm_calls=50／max_output_chars=10_000 等，`dspy/predict/rlm.py:127-137`），内置 llm_query／llm_query_batched 工具名保留（`dspy/predict/rlm.py:173` 的 frozenset 含 SUBMIT 与 print），action／extract 双 Predict 签名现造（`dspy/predict/rlm.py:165-166`）——沙箱与执行细节归 explain-05。

**包装器与工具件**：Refine 在 BestOfN 的 rollout 连号＋temperature=1.0＋deepcopy 骨架上加了反馈回路——每轮失败后用 OfferFeedback 签名（九输入两输出，`dspy/predict/refine.py:15-38`）生成 advice，下一轮动态造 WrapperAdapter 给对应模块注入 hint_ 输入字段（`dspy/predict/refine.py:121-127`），非序列化对象用 recursive_mask 占位（`dspy/predict/refine.py:200-219`）。Parallel 不是 Module——独立类包 ParallelExecutor（`dspy/utils/parallelizer.py:16`），exec_pairs 支持 Example／dict／list／tuple 四形态（`dspy/predict/parallel.py:89-108`）。KNN 懒加载 numpy、训练集与查询都拍成 " | " 连接的键值串再点积取 top-k（`dspy/predict/knn.py:43-52`）。majority 默认取最后一个输出字段、normalize 掉 None、平局先到先得（`dspy/predict/aggregation.py:17-54`）。MultiChainComparison 把 M 条 completions 压成 «I'm trying to…» 句式再 prepend rationale 字段（`dspy/predict/multi_chain_comparison.py:36-48`）。

**avatar/ 子包**：Avatar 用独立小模型体系（models.py 的 Tool 包原生对象、Action／ActionOutput；signatures.py 的 Actor 签名），每轮动态 append action_idx／result_idx 字段（`dspy/predict/avatar/avatar.py:68-100`），actor_clone deepcopy 保底每轮复位（`dspy/predict/avatar/avatar.py:54`、`dspy/predict/avatar/avatar.py:158`）。**但这条线在本提交是断的**：`dspy/predict/avatar/avatar.py:52` 与 `dspy/teleprompt/avatar_optimizer.py:90` 都调 `dspy.TypedPredictor(...)`——TypedPredictor 在 dspy 包内零定义零导入（全仓 grep 只有这两处活调用加 retry.py 的一处注释），运行时必 AttributeError，Avatar 与 AvatarOptimizer 构造即崩。

## 3. 外部连接

- 上游：Predict 的三特权参数与 trace 协议被 teleprompt 全家消费（优化器读 settings.trace 收示例）；`dspy/__init__.py:1` 星号导入本包 14 名。
- 模块继承网：ChainOfThought 持一个 Predict（`dspy/predict/chain_of_thought.py:34`）；ReAct 持 Predict＋ChainOfThought（`dspy/predict/react.py:87-88`）；ReActV2 持 Predict；CodeAct 双继承复用 ReAct 的轨迹截断与 ProgramOfThought 的解释器；BestOfN 是 Refine 的无反馈子集同款骨架。
- Parameter 标记类的消费恰四文件：Predict 双继承（`dspy/predict/predict.py:12`）、Retrieve 继承（`dspy/retrievers/retrieve.py:18`）、propose 工具的 isinstance 过滤（`dspy/propose/utils.py:174`）、base_module 的 named_parameters 递归收集（`dspy/primitives/base_module.py:29`）。
- KNN 的唯一仓内消费者是 KNNFewShot（`dspy/teleprompt/knn_fewshot.py:52`）；majority／BestOfN／Refine／MultiChainComparison 零仓内调用方——全是面向用户的公开面；Parallel 有一处仓内消费者 `dspy/teleprompt/simba.py:169`（grep 实证）。
- Tool 经 `dspy/predict/__init__.py:10` 从 react 再导出（源头在 adapters/types，见 explain-08）；ReActV2 的类型件（History／Tool／ToolCalls／ToolCallResults／Reasoning）全部来自 adapters 层——两代 ReAct 正是 explain-07／08 那套类型 vocabulary 的最大消费者。
- AvatarOptimizer（teleprompt 层）只 import ActionOutput（`dspy/teleprompt/avatar_optimizer.py:10`），Avatar 实例由用户当参数传入（`dspy/teleprompt/avatar_optimizer.py:93`）。

## 4. 数据流

一次 Predict(question=...) 的全程：`__call__` 先拒位置参数 → Module 基类走 named_predictors 上下文与回调 → `_forward_preprocess` pop 特权参数、解析 LM、回填默认值、三路 warning → forward 取适配器（settings.adapter 或 ChatAdapter）→ 适配器五步管线（explain-07）format→LM→parse 得 completions → `_forward_postprocess` 包 Prediction、trace 三元组进 settings.trace（供优化器与 Refine 类回放）→ 返回。包装器的数据流在 Predict 之外再叠一层：Refine 每轮 copy LM 改 rollout_id＋deepcopy 模块跑一遍，reward_fn 打分决定 break 或生成 advice 注入下一轮，best_trace 最后整体回填 settings.trace（`dspy/predict/refine.py:175-176`）——保证优化器视角只看到最优那条轨迹。

## 5. 设计决策

- **签名多态是统一抽象**：ReAct 把任意用户签名扩成 agent 签名、ProgramOfThought 拆三模式签名、RLM 造 action／extract 双签名——全部靠 Signature.append／prepend 现场造，不引入第二套提示词系统。
- **rollout_id 是实验隔离键**：Refine／BestOfN 靠它让同参数多轮不共享缓存（缓存键含 rollout_id，见 explain-06），配套 temperature=1.0 强制探索。
- **失败预算显式化**：Refine／BestOfN 的 fail_count 从 N 起扣、扣完直接 raise（`dspy/predict/best_of_n.py:82-84`）；ReAct 的截断重试上限三次——都有清晰的终止语义。
- **已知毛边（本层重灾区）**：retry.py 74 行全是注释、零活代码（grep 实证）；Avatar／AvatarOptimizer 因 TypedPredictor 断链在 HEAD 不可用；predict.py 文件尾 TODO 自认 config 主导权未定；refine 的 advice 注入要动态造适配器子类，属重手法。

## 6. 新人提示

- 所有模块调用只收关键字参数——位置参数直接 ValueError，报错文案会列出你的签名输入字段名（`dspy/predict/predict.py:121-127`）。
- 「No LM is loaded」与「LM must be an instance」两种报错都有教学文案：前者教 dspy.configure(lm=dspy.LM(...))，后者专治把模型名字符串直接给 lm 的写法（`dspy/predict/predict.py:149-163`）。
- 配了 n>1 采样但没调 temperature 时会被强制 0.7（`dspy/predict/predict.py:171-172`）——想要确定性输出就别依赖 n>1。
- ReAct v1 与 v2 选型：v1 纯文本协议对任何模型可用；v2 要模型支持原生函数调用（工具走 litellm 定义），且 submit 名字不可占用。v2 的失败路径有 termination_reason 字段可查（submit／forced_submit／parse_error／context_window_exceeded 等）。
- 想看某次调用进了 trace 什么：`dspy.settings.trace` 是 (module, inputs, prediction) 三元组列表；Refine 类包装器最终只回填最优轨迹，别指望在 trace 里看到失败轮。
- 别用 avatar 线：TypedPredictor 断链意味着 Avatar 与 AvatarOptimizer 当前一构造就崩（`dspy/predict/avatar/avatar.py:52`）；要用 agent 形态选 ReAct v2 或 CodeAct。
