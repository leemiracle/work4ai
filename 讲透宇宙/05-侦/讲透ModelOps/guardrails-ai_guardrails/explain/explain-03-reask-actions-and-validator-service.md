# explain-03 · ReAsk 三动作与校验服务

覆盖：`guardrails/actions/`×4（`reask.py`、`filter.py`、`refrain.py`、`__init__.py`）＋`guardrails/validator_service/`×4（`__init__.py`、`validator_service_base.py`、`sequential_validator_service.py`、`async_validator_service.py`）。对应图谱层 6（校验器核心与执行服务）的服务半边。

## 1. 角色定位

校验器判定「不合格」之后，谁决定怎么处置？这一组就是答案：`OnFailAction` 的八种动作里，REFRAIN / FILTER 是轻动作（直接替换输出），REASK / FIX_REASK 是重动作（带着错误信息再问一轮 LLM），它们的数据结构与组装逻辑全在 `actions/`；而「跑哪些校验器、按什么顺序、失败后调哪个方法」的分派引擎在 `validator_service/`。前者是名词（失败长什么样），后者是动词（失败怎么办）。

三个失败载体（`guardrails/actions/reask.py`）：`FieldReAsk`（`guardrails/actions/reask.py:19`，字段级重问）、`SkeletonReAsk`（`guardrails/actions/reask.py:33`，结构骨架级）、`NonParseableReAsk`（`guardrails/actions/reask.py:43`，输出完全不可解析时兜底）。**注意三者都继承自外部包 `guardrails_ai.types` 的 `ReAsk` 基类**（`guardrails/actions/reask.py:5`）——与 `ProcessedSchema` 的 `Validator` 一样，协议真身已挪到独立类型包（`pyproject.toml:45` 的 `guardrails-ai-types` 依赖）。

## 2. 内部结构

**reask.py（639 行，本组最大）**：`get_reask_subschema`（`guardrails/actions/reask.py:69-127`）从原 schema 裁出待重问子树——末尾的 FIXME PUNT（`guardrails/actions/reask.py:126-127`）明说这块有已知缺陷被搁置；`prune_obj_for_reasking`（`guardrails/actions/reask.py:130`）对称地在值一侧剪枝；`get_reask_setup_for_json`（`guardrails/actions/reask.py:293-447`）组装 JSON 场景下一轮重问需要的全部材料（其中 `guardrails/actions/reask.py:350` 有拼写 `happend`）；`gather_reasks`（`guardrails/actions/reask.py:489-552`）遍历校验结果收集全部 ReAsk 节点；`merge_reask_output`（`guardrails/actions/reask.py:584-639`）把新一轮的修正值合并回上一轮结构。

**filter.py / refrain.py（轻动作）**：`Filter` 是空标记类（`guardrails/actions/filter.py:4-5`），`apply_filters`（`guardrails/actions/filter.py:8`）递归地把 Filter 实例从 List/Dict 结构里剔除（键去留之问的注释在 `guardrails/actions/filter.py:31`）；`Refrain` 同为标记类（`guardrails/actions/refrain.py:6-7`），`check_for_refrain`（`guardrails/actions/refrain.py:10`）递归探测、`apply_refrain`（`guardrails/actions/refrain.py:26`）按输出类型替换成空值/空串。`actions/__init__.py` 再导出九名（`guardrails/actions/__init__.py:1-16`）。

**validator_service/__init__.py（入口分派层，150 行）**：`should_run_sync`（`guardrails/validator_service/__init__.py:28`）读环境变量 `GUARDRAILS_RUN_SYNC`（`guardrails/validator_service/__init__.py:29`，非法值告警回退 false）；`get_loop`（`guardrails/validator_service/__init__.py:38`）管理事件循环；同步 `validate`（`guardrails/validator_service/__init__.py:61`）、流式 `validate_stream`（`guardrails/validator_service/__init__.py:99`）、异步 `async_validate`（`guardrails/validator_service/__init__.py:117`）三个入口按输入形态选服务；`post_process_validation`（`guardrails/validator_service/__init__.py:135`）做收尾整形。

**validator_service_base.py（198 行）**：`ValidatorRun`（`guardrails/validator_service/validator_service_base.py:27-31`）记录单次执行；`ValidatorServiceBase`（`guardrails/validator_service/validator_service_base.py:34`）的 `execute_validator`（`:47-71`）单跑一个校验器；核心是 `perform_correction`（`guardrails/validator_service/validator_service_base.py:73-120`）——八种 on_fail 的分派中枢：FIX `:84`（调校验器自己的 fix 方法）、FIX_REASK `:85-95`（先修再验、不过再重问）、CUSTOM `:96-99`（用户回调）、REASK `:100-104`（返回 FieldReAsk）、EXCEPTION `:105-109`（抛 ValidationError）、FILTER `:110`、REFRAIN `:112`、NOOP `:114`（原样放行）。合并工具：`multi_merge`（`guardrails/validator_service/validator_service_base.py:171-178`）与 `merge_results`（`:180-198`，内嵌未决 QUESTION 注释块 `:189-197`），两者都依赖 `from guardrails.merge import merge`（`guardrails/validator_service/validator_service_base.py:14`——**merge 模块在包根**，不在 schema/ 目录）。

**sequential_validator_service.py（495 行）**：`SequentialValidatorService`（`guardrails/validator_service/sequential_validator_service.py:21`）。`run_validator_sync`（`:22-50`）遇到只实现了 async 的校验器直接抛 UserFacingException（`guardrails/validator_service/sequential_validator_service.py:41-47`）。流式三兄弟：`run_validators_stream`（`:78-108`）检测流式能力、`run_validators_stream_fix`（`:110-256`，边流边修，其中 `:198` 是 `multi_merge` 活跃调用、`:199` 是同句注释残留）、`run_validators_stream_noop`（`:259-313`，无法流式修正时空跑）。同步主力 `run_validators`（`:315-401`）与 `validate`（`:403-470`）——后者头部的 DFS 注释（`guardrails/validator_service/sequential_validator_service.py:414-427`）讲清了按 schema 深度优先遍历、父节点等子节点的顺序约束。`validate_stream`（`:472-495`）收口。

**async_validator_service.py（357 行）**：`AsyncValidatorService`（`guardrails/validator_service/async_validator_service.py:26`）；`run_validator`（`:79-142`）支持 async 或 sync 校验器统一 await；`validate_children`（`:210-259`）并发跑兄弟节点；`async_partial_validate`（`:261-292`）用 `asyncio.gather`（`guardrails/validator_service/async_validator_service.py:290`）扇出；`async_validate`（`:294-331`）顶层入口。

## 3. 外部连接

- **上游**：`guardrails/run/runner.py` 的 `validate` 步骤调 `validator_service.validate`（`guardrails/validator_service/__init__.py:61`）；流式路径由 `guardrails/run/stream_runner.py` 消费 `validate_stream`；异步链（`guardrails/run/async_runner.py`）消费 `async_validate`。`guardrails/run/async_stream_runner.py:233`、`:269` 还以模块函数形式调 `validator_service.multi_merge`。
- **协议依赖**：失败动作语义来自 `guardrails/types/on_fail.py` 的 `OnFailAction`；结果对象 `PassResult`/`FailResult` 来自 `guardrails/classes/validation/validation_result.py`；`UserFacingException`（`guardrails/validator_service/sequential_validator_service.py:41` 抛出）在 runner 里被解包成用户可见错误。
- **重问闭环的对端**：`gather_reasks` 的产物被 `guardrails/run/runner.py` 的 `introspect` 消费；`get_reask_setup_for_json` 的产物变成下一轮 `prepare` 的输入；`merge_reask_output` 被 `guardrails/classes/history/call.py` 的 `validation_response` 属性间接使用。
- **Guard 服务器路径**：客户端模式与服务器模式下这套服务同样在客户端跑（校验仍在本地），`guardrails/api_client.py` 只传原始输出。

## 4. 数据流

同步一轮：runner 把 parsed_output 与 validator_map 交给 `validate`（`guardrails/validator_service/__init__.py:61`）→ 选 `SequentialValidatorService.validate`（`guardrails/validator_service/sequential_validator_service.py:403`）→ DFS 进入 `run_validators`（`:315`）→ 每个字段每个校验器经 `execute_validator`（`guardrails/validator_service/validator_service_base.py:47`）拿到 Pass/FailResult → 失败进 `perform_correction`（`:73`）分派 → REASK 产出 FieldReAsk 进入返回值 → runner 的 `introspect` 调 `gather_reasks`（`guardrails/actions/reask.py:489`）汇总 → `do_loop` 判断是否再来一轮 → 下一轮 `prepare` 用 `get_reask_setup_for_json`（`:293`）生成的重问提示 → 新输出经 `merge_reask_output`（`:584`）与旧结构合并。

流式一轮：chunk 到达 → `run_validators_stream_fix`（`:110`）对片段跑校验器 → 能修的当场修（fix 后值经 `:198` 的 `multi_merge` 合并）→ 流结束（`guardrails/run/stream_runner.py:241` 的 `is_last_chunk` 判定）→ 不可片段化的校验器在 `run_validators_stream_noop`（`guardrails/validator_service/sequential_validator_service.py:259`）里空跑、留到最终整体校验。

异步一轮：`async_validate`（`guardrails/validator_service/async_validator_service.py:294`）→ `validate_children`（`:210`）递归 → 每层 `async_partial_validate`（`:261`）gather 并发——与同步版语义等价、耗时近似取最慢路径。

## 5. 设计决策

- **FIX_REASK 两段式**（`guardrails/validator_service/validator_service_base.py:85-95`）：先便宜后昂贵——静态修复零成本先试，失败才花一轮 LLM。这是整个 on_fail 谱系里性价比设计最明显的一档。
- **流式双路 fix/noop**（`guardrails/validator_service/sequential_validator_service.py:110`、`:259`）：不是所有校验器都能在半成品文本上工作，空跑保底而不是强制全部实现流式接口——降低 Hub 生态适配成本。
- **sync 服务对 async 校验器抛错而非自动包线程**（`guardrails/validator_service/sequential_validator_service.py:41-47`）：把选择权上交（用户换 AsyncGuard 或设 `GUARDRAILS_RUN_SYNC`，`guardrails/validator_service/__init__.py:28`）——推断：避免隐式事件循环带来的死锁复杂度。
- **ReAsk 协议外置**（`guardrails/actions/reask.py:5`）：失败载体作为跨包契约放进 `guardrails_ai.types`，让不依赖本仓的工具也能消费重问结构。
- **Filter/Refrain 用空标记类＋递归清扫**（`guardrails/actions/filter.py:8`、`guardrails/actions/refrain.py:10`）：不做 AST、直接 isinstance 递归——简单输出结构下最省事，深层嵌套的取舍在注释里自认（`guardrails/actions/filter.py:13-14`）。
- **`:199` 注释残留**（`guardrails/validator_service/sequential_validator_service.py:199`）：调试期对比写法留在生产代码里，改动此处先弄清 `:198` 活跃调用语义。

## 6. 新人提示

- 调「校验没触发」问题：先看 `should_run_sync`（`guardrails/validator_service/__init__.py:28`）——在异步上下文里同步 Guard 会走不同分支；再看校验器是否只实现了 async（`guardrails/validator_service/sequential_validator_service.py:41` 会抛明确错误）。
- 重问提示拼不出预期：检查 `get_reask_subschema`（`guardrails/actions/reask.py:69`）裁剪结果——FIXME PUNT（`:126-127`）标记的边界情况（嵌套 choice 等）是已知坑。
- 改流式校验器行为时，三个入口（`run_validators_stream` / `_fix` / `_noop`，`:78`/`:110`/`:259`）都要过一遍——能力检测在第一个、真正行为在后两个。
- `merge_reask_output`（`:584`）只认 FieldReAsk；SkeletonReAsk 与 NonParseableReAsk 走整体重问，别在字段合并逻辑里等它们。
- `GUARDRAILS_RUN_SYNC` 只接受布尔字面量（`guardrails/validator_service/__init__.py:29-33`），拼错静默回退 false。
- 读 DFS 注释（`guardrails/validator_service/sequential_validator_service.py:414-427`）是理解「为什么父字段校验在子字段之后跑」的最快途径。
