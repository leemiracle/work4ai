# 04 · 代码沙箱执行层：E2B/Morph 双后端的 Provider-Router 架构

（锚约定：每文件首次出现用全路径行号锚，此后用文件名短式，均经源码逐条核实。）

## 一、角色定位

open-r1 的代码类奖励必须"真跑真测"：模型生成的程序塞进一次性沙箱执行，stdout 里的浮点数即 reward。`src/open_r1/utils/code_providers.py` 是判分管线的后端抽象层；`scripts/e2b_router.py` 与 `scripts/morph_router.py` 把并发的沙箱生命周期集中到常驻 FastAPI 服务；`src/open_r1/utils/routed_sandbox.py` 与 `routed_morph.py` 是 HTTP 批量客户端；`scripts/benchmark_e2b.py` 用 CodeForces 金标准解标定吞吐与超时。它是 GRPO 循环中延迟最高、失败模式最杂的一环。

## 二、内部结构

抽象层极简：`CodeExecutionProvider`（src/open_r1/utils/code_providers.py:46）只有一个抽象方法 `execute_scripts(scripts, languages) -> List[float]`；实现 `E2BProvider`（:63）与 `MorphProvider`（:169），由 `get_provider` 工厂（:339）实例化。依赖用条件 import 守门（:25-43）：`is_e2b_available`/`is_morph_available` 探针在 utils/import_utils.py:22/:29，缺包时 `AsyncSandbox = None` 不炸 import，实例化才 raise ImportError（:73-77/:179-183）。

E2B 直连核心是三段超时（:141-144）：`SANDBOX_TIMEOUT = 30`、`MARGIN = 2`、`REQUEST_TIMEOUT = 30-2`（28）、`ASYNCIO_TIMEOUT = 30+2`（32）。:136-139 注释直言 AsyncSandbox 自带超时不可靠，数值来自 256 个 gold solution 实测。执行链：semaphore 限并发（:126）→ `AsyncSandbox.create`（:148）→ `asyncio.wait_for(sandbox.run_code(...), 32)`（:149-152）→ `float(execution.text)`（:153），finally 里 kill（:164）。Morph 直连对应 90/96（:284-286，MARGIN=6），同步 SDK 用 `asyncio.to_thread` 包装（:291-299），结果先取 text 末行 float 再退 stdout（:305-320）。

Router 侧：`create_app` 把 semaphore 挂到 `app.state.sandbox_semaphore`（scripts/e2b_router.py:96），`POST /execute_batch`（:102）内 `asyncio_timeout = batch.timeout + 1`（:108），finally kill（:129），`--max_num_sandboxes` 默认 20（:154）。morph_router.py 端口默认 8001（scripts/morph_router.py:158），`MorphCloudClient` 建在 app.state（:76），超时换算毫秒 `timeout * 1000`（:115）。客户端：`RoutedSandbox.run_code`（src/open_r1/utils/routed_sandbox.py:41）POST 到 `/execute_batch`（:79），execution 为 None 时造空 `Execution()` 兜底（:90）；`RoutedMorphSandbox`（src/open_r1/utils/routed_morph.py:21）用 `type("obj", (object,), {...})` 动态造 duck-type 对象（:101-108）。

## 三、外部连接

上游唯一消费者是 rewards.py：`code_reward`/`binary_code_reward` 在 src/open_r1/rewards.py:586 调 `get_provider` 后 `execute_scripts`（:592）。参数来自 GRPOScriptArguments：`parallel_code_exec_per_proc` 默认 2（src/open_r1/configs.py:286-291，help 自述适配 E2B 免费层配 8 GPU）、`e2b_router_url`/`morph_router_url`（:298-306）、`code_provider`（:308-314）。下游是 e2b/morphcloud SDK 与 FastAPI+uvicorn。benchmark_e2b.py:31 import `code_reward`，:54 装载 `open-r1/verifiable-coding-problems-python_decontaminated`——超时常数的标定来源与受益方是同一数据集。

## 四、数据流

训练步内：completions → `extract_code` 抽代码块 → harness 模板注入 code 与 test_cases（rewards.py:575）→ `execute_scripts`。直连模式 `_run_async` 用 semaphore+gather 逐脚本新建沙箱（code_providers.py:128-130），任何异常落到 except 返回 0.0（:154-161）；整批失败由 :111 的 `rewards = [0.0] * len(scripts)` 兜底。Router 模式整批一次 POST，返回后逐个 `float(execution.text)`（:98-105）。benchmark_e2b.py 是独立小环：gold_standard_solution → `code_reward`（:37/:61）→ 记录 execution_time 与奖励统计（:60-77）；:44-48 的 parallel_dict 并发封顶 96（PRO 账户上限 100）。

## 五、设计决策

超时三段式是经验主义产物：SDK 超时不可信就外包一层 `asyncio.wait_for` 硬闸，HTTP 层再提前 2 秒掐断。"失败即 0 分而非异常"贯穿全层（:111/:155-161/:249）——RL 要稳定 reward 向量，单脚本崩不炸训练步。semaphore 挂 app.state 是跨请求共享并发上限的干净做法。E2B 30 秒 vs Morph 90+6 秒反映形态差异：前者预热容器，后者完整微 VM。morph_router.py:115 的 `timeout * 1000` 即毫秒/秒协议归一。

勘误（必写）：configs.py:312 的 `code_provider` choices 是 `["e2b", "local", "morph"]`，但 `get_provider` 只实现两支（code_providers.py:351-364），选 "local" 直接落入 :365-366 的 `raise ValueError`——"local" 是无实现的占位选项，本地执行代码评测只能走 Piston 线（见 05 篇）。怪味：router 模式解析失败 `rewards.append(None)`（:104），直连模式同位置却是 0.0——None 会混进奖励向量，依赖下游转 NaN（compute_pass_rate.py:146 有此转换，GRPO 主路径没有兜底）。

## 六、新人提示

跑代码奖励前先用 `is_e2b_available()` 探环境。不要被 "local" 选项误导（见勘误）。调 router 用 routed_sandbox.py:103-109 的 `__main__` 自测块验证。并发上不去查两侧：训练侧 `parallel_code_exec_per_proc` 与 router 侧 `--max_num_sandboxes` 是否匹配，E2B 免费层超发只换来排队。换数据集建议重跑 benchmark_e2b.py 标定超时：30/28/32 绑定原数据集负载画像，盲搬会假超时。
