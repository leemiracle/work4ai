# explain-03 · 采集器家族（图谱层 6，11 文件）

## 1. 角色定位

`verl/utils/profiler/` 是全仓统一的性能采集层：一个门面（`profile.py`）、一份统一配置（`config.py` 七个 dataclass）、五个工具后端（torch/nsys/mstx/torch_memory/precision_debugger）、三个支撑件（FLOPs 估算、计时内核、显存工具）。它解决的问题是：verl 的训练进程可能跑在 NVIDIA、昇腾或 ROCm 上，各硬件的性能采集工具完全不同，而这层把「按训练角色与步号开窗采集」的调度逻辑统一成一套，工具差异收进门面的延迟装载里。层内互引 22 条（各后端共享 config 与工具），向下取图谱层 5 设备与分布式工具 10 条。

## 2. 内部结构

**门面**：`DistProfiler`（`verl/utils/profiler/profile.py:112`）按配置延迟导入五个后端实现之一建 `_impl`，后端建立失败回落 `_NoOpProfiler`（赋值点 `verl/utils/profiler/profile.py:202`，类定义在 `verl/utils/profiler/profile.py:444`，start/stop/step 三空方法）；其余方法经 `getattr` 宽容转发。`step`（`verl/utils/profiler/profile.py:341`）带三重闸：`check_enable` 与 `check_this_rank` 都过才转发，且经 `getattr(self._impl, "step", lambda: None)()` 兜底——底层无 step 也不炸。单控广播由 `DistProfilerExtension`（`verl/utils/profiler/profile.py:455`）承担，`start_profile`（`verl/utils/profiler/profile.py:473`）以 `@register(dispatch_mode=Dispatch.ONE_TO_ALL)` 把开窗指令扇出到 WorkerGroup。收尾的 finish hook＝每步搬迁 trace＋最后一步执行一条 shell 命令（docstring 示例即 `mlx asset upload "$VERL_PROFILE_SAVE_PATH"`，`verl/utils/profiler/profile.py:296` 起）并导出 6 个 `VERL_PROFILE_*` 变量（`verl/utils/profiler/profile.py:301` 起列出 SAVE_PATH/TOOL/RANK/PID/ROLE/RAY_NSIGHT_DIR）——上传整个 save_path 只在最后一步发一次，而不是每步重传累计目录；命令失败仅 warning 不 crash 训练（`verl/utils/profiler/profile.py:331` 的 except 分支）。包入口的标记器解析 `_resolve_markers`（`verl/utils/profiler/__init__.py:33`）惰性四选一：平台优先→nvtx→国产加速卡 mstx→性能兜底。

**五后端**：torch 侧 `Profiler`（`verl/utils/profiler/torch_profile.py:272`）按 mini-batch 调度窗口开窗（`verl/utils/profiler/torch_profile.py:170` 的 `_scheduled_mini_batch_range`），`_flush_partial_window`（`verl/utils/profiler/torch_profile.py:425`）把 RECORD 态提升为 RECORD_AND_SAVE 防 torch 丢弃不足一个窗口的数据；nsys 侧 `NsightSystemsProfiler`（`verl/utils/profiler/nvtx_profile.py:129`）按本进程 pid 从 Ray 硬编码目录搬报告，目标文件名以主机名（必要时加角色）做前缀（`verl/utils/profiler/nvtx_profile.py:206`，hostname 取值在 `verl/utils/profiler/nvtx_profile.py:202`）——跨节点 pid 重用不会互相覆盖；昇腾侧 `NPUProfiler`（`verl/utils/profiler/mstx_profile.py:174`）用类级 `_active_prof`（`verl/utils/profiler/mstx_profile.py:184`）让内层训练 worker 推进外层 worker 起的采集器，其 `step`（`verl/utils/profiler/mstx_profile.py:241`）在有调度且类级活动句柄非空时推进采集器一个 mini-batch、否则空操作——这个方法必须显式定义（不定义会经分发器的 getattr 解析到继承的基类 `step` 而抛 AttributeError）；显存侧 `TorchMemoryProfiler`（`verl/utils/profiler/torch_memory_profile.py:29`）做步边界快照；精度调试器 `PrecisionDebuggerProfiler`（`verl/utils/profiler/precision_debugger_profile.py:68`）八道闸逐级降级、strict 贯穿全部失败路径。

**配置**：`config.py` 七个 dataclass（六个工具配置＋主配置 `ProfilerConfig`，`verl/utils/profiler/config.py:268`），含 torch 调度（`verl/utils/profiler/config.py:56`）、torch 工具（`verl/utils/profiler/config.py:111`）、nsys 工具（`verl/utils/profiler/config.py:44` 的 `NsightToolConfig`）、显存工具（`verl/utils/profiler/config.py:161` 的 `TorchMemoryToolConfig`）、精度调试器（`verl/utils/profiler/config.py:195`）与昇腾工具 `NPUToolConfig`（`verl/utils/profiler/config.py:220`，继承 NsightToolConfig 只加自己的参数）；另覆盖 rollout 引擎 trace 的秩集合/秩推断/搬迁与两推理引擎的采集参数适配。

**支撑件**：FLOPs 估算 `FlopsCounter`（`verl/utils/profiler/flops_counter.py:714`）按设备峰值算 MFU，`get_device_flops`（`verl/utils/profiler/flops_counter.py:54`）查 28 条目设备表、未知返 `inf`；计时内核 `_timer`（`verl/utils/profiler/performance.py:140`，codetiming 累计）配简版/标记版两个上下文入口（`verl/utils/profiler/performance.py:155`、`verl/utils/profiler/performance.py:172`）；显存工具 `MemorySnapshotSampler`（`verl/utils/profiler/memory_utils.py:260`）与激进清缓存。

## 3. 外部连接

- 配置由训练配置层驱动：`profiler/profiler.yaml`、`ppo_trainer.yaml`、四份 `_generated_ppo_*_trainer.yaml` 快照与 actor/critic/ref/rollout 四角色变体共 10 条 configures 边配置本层 config.py（`npu_profile/npu_profile.yaml` 是 torch_npu 采集器的 `options:` 直配项、不带 `_target_`，不落本层数据类）。训练主配置另有 `global_profiler:` 块（`verl/trainer/config/ppo_trainer.yaml:362`），`_target_` 直指包入口再导出的 `verl.utils.profiler.ProfilerConfig`（`verl/trainer/config/ppo_trainer.yaml:365`），finish 命令等字段由各角色 profiler 继承——在 global 块设一次即覆盖 actor/rollout/ref/critic 全角色。
- 训练线（图谱层 8）6 条、引擎线（图谱层 10）4 条 import 挂接采集；三家异步 rollout 服务器（vLLM/SGLang/TRT-LLM）消费参数构建与秩集合、搬迁函数。
- 计时内核是显卡侧/昇腾侧两个后端模块同名入口的共同转发目标；标记器（`mark_*` 与 `marked_timer`）在全仓 11 个文件 76 行被使用——trainer 基类与三个 trainer 变体、训练常量表、平台基类，其余是 profiler 包自身的定义与转发件。

## 4. 数据流

训练启动时各角色 worker 从自己的配置块实例化 profiler → 按步号与 rank 闸决定是否开窗 → torch 后端在调度窗口内收集 kernel 事件 → step 推进（NPU 后端靠类级指针跨 worker 推进）→ 训练结束时 finish hook 把 trace 从 worker 目录搬到统一保存路径并执行上传命令（`mlx asset upload` 等），环境变量告诉外部脚本保存在哪。FLOPs 流独立：`estimate_flops`（`verl/utils/profiler/flops_counter.py:735`）用 `inspect.signature` 检测 `VAR_KEYWORD` 自适应透传引擎配置，按模型估算 FLOPs 除以实测时间得 MFU 写进训练指标。

## 5. 设计决策

- **降级契约**：`annotate`（`verl/utils/profiler/profile.py:358`）只在「建立后端采集」失败时回退原函数，绝不把函数调用本身包进 try——防止函数副作用（训练步本身）被 try 块吞掉重复执行。这是全层最重要的一条契约。
- **懒装载一切**：门面到后端、标记器实现、设备表全延迟——profiler 不该在 import 期拖入 nsys/mstx 等重依赖。
- **秩推断宁可不猜**：rollout trace 的 tp 秩两条正则之外，命中 DP、PP、EP 任一多维并行维度直接放弃秩推断（trace 不署名好过署错名）。
- **FLOPs 表的坑**：`unit_convert` 的单位表 `["B","K","M","G","T","P"]`（`verl/utils/profiler/flops_counter.py:72`）首档 `"B"` 除 0 次返回裸原值，而 docstring（`verl/utils/profiler/flops_counter.py:59`）标 `"B" - Billion (1e9)`——用 B 档换算会原样通过。
- **估算口径注意**：MoE 估算公式注释提及 shared experts 但未计入共享专家；qk_norm 参数每层无条件计入、不查 `config.qk_norm`——对 verl 的 FLOPs 数字要按公式口径引用。

## 6. 新人提示

1. 排查性能问题从 `verl/utils/profiler/profile.py:112` 的门面读起，先弄清当前配置解析到哪个后端、rank 闸是否放行。
2. `MemorySnapshotSampler` 构造保存的 `out_dir`/`tag`（`verl/utils/profiler/memory_utils.py:272`）从不被转储方法（`verl/utils/profiler/memory_utils.py:276` 起，自带同名参数、默认 `tag="snapshot"`）读取——改构造参数没有效果，要改转储调用点。
3. `TorchMemoryProfiler.stop` 的早返分支不清本步旗标，连续 stop/start 可能漏一窗。
4. 精度调试器 strict 模式下任何一道闸失败都硬失败，排查昇腾精度问题先看是哪道闸（八道闸逐级降级顺序在文件头）。
5. 写新采集后端必须继承 `DistProfiler` 并显式定义自己的 `step`（无调度时只做空操作）——漏定义会经 getattr 解析到基类方法而抛 AttributeError。
