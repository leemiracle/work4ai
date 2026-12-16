# 02 · 调度与执行引擎：从 realize 到命令缓冲

> 锚点基于 commit `8e4d972b` 核实；路径省略 `tinygrad/` 前缀。

## 一、角色定位

如果说 01 篇的 Tensor 塔负责"造图"，这一层负责"把图变成跑在硬件上的命令序列"。它横跨三个文件：`engine/realize.py`（292 行执行器）、`engine/jit.py`（捕获重放）、`engine/worker.py`（49 行并行编译池），加上调度算法本体 `create_schedule`——后者放在 `codegen/__init__.py:565`，是该文件成为全图扇出第一（57 条边）的原因之一：一个文件同时装着"逐 kernel 的编译降级"和"跨 kernel 的调度排序"两套逻辑。

本层的输入是前端产出的惰性 UOp 图（经 `tensor.py:294` realize 触发），输出是一条 `Ops.LINEAR`：拓扑排好的 kernel/拷贝/同步命令流，其中每个 kernel 已完成编译。图谱上它就是 L04 调度执行层，向上接 L03 Tensor DSL，向下同时拉 L06 codegen（编译）与 L09/L10 运行时（执行）。

## 二、内部结构

**`create_schedule`（codegen/__init__.py:565-620）** 是教科书级的 Kahn 拓扑排序加读写依赖分析，两段 `cpu_profile` 计时块对应两个阶段：

1. **建依赖图**（:568-603）：对 `sched_sink.toposort(gate_kernel_sink)` 里每个 `Ops.AFTER`（assign 状态屏障）拆出 kernels 与 after_deps；`writes` 记录"被取代状态 → (AFTER, 新 kernels)"的链，`reads` 收集 (读者 AFTER, kernel, 被读状态)。同缓冲区两次写会命中 `:585` 的 `"sibling AFTERs detected in assign graph"` RuntimeError——这是对 `a += 1; a += 2` 这类就地写冲突的显式拒绝。
2. **RAW/WAR 边**（:605-611）：kernel 读了某状态 → 必须排在该状态的写者之后（RAW，:600-603）；kernel 读旧状态 → 必须排在未来覆盖它的写者之前（WAR，:605-611，注释明确 "an AFTER only supersedes its immediate prior state"）。
3. **线性化**（:614-625）：in_degree 归零入队，弹出时把 kernel 的 src 重绑到具体 `buf_uops`（`:621` `k.replace(src=(k.body, *buf_uops))`），最终 `return UOp(Ops.LINEAR, src=tuple(linearized))`。若还有剩余入度则 `"cycle detected in assign graph"`。

同一文件的 `resolve_linear_call`（:633 起）是调度的"参数实例化"半场：LINEAR 调用共享函数体，所以每次调用要给 ALLOC 换新身份（`slot=next(UOp.unique_num)`，:635）、用 `pm_resolve_params` 把位置 PARAM 映射到实参、嵌套 LINEAR 作为词法作用域逐层绑定标量。

**`engine/realize.py`** 是执行器全家桶：`runtime_cache`（:106，dict 按 `(ast.key, device)` 缓存已构造 runtime）与递归的 `get_runtime`（:107-113，先递归解析 links 再 `Device[device].runtime(TinyELF.from_program(ast))`）；四种 exec 分派 `exec_copy:144 / exec_kernel:154 / exec_validate:169 / exec_hcq:184`；`lower_and_compile:229` 与 `run_linear:275` 两个入口。

**`engine/jit.py`** 的 `_TinyJit`（:101）三态机：`cnt==0` 直跑（BEAM 可被 `IGNORE_JIT_FIRST_BEAM` 归零，:127）；`cnt==1` 捕获（:131 起，禁止嵌套捕获）；`cnt>=2` 重放缓存 linear。`prune_linear`（:14）把与输入无关的 kernel 剥成 onetime。`TinyJit` 本体（:181-183）是三层 `@overload` 的函数工厂，同时支持 `@TinyJit` 与 `@TinyJit(prune=True)` 两种装饰语法。

## 三、外部连接

- 上游：`tensor.py:279` `schedule_linear` / `:284` `Tensor.run` / `:294` `realize` 三个方法就是本层的公钥；`run` 里 `capturing and CAPTURING` 分流（:287）是 JIT 与非 JIT 的汇合点。
- 下游编译：`lower_and_compile`（realize.py:229）扫描 LINEAR 里待编译 CALL（`_get_call_to_compile:221`），未命中 `to_program_cache`（写入点 codegen/__init__.py:541）的走 `to_program` 降级（04 篇）。
- 下游执行：`exec_hcq`（realize.py:184）按 `call.arg.hcq` 的 info.kernels/slots 编码进命令缓冲，同步走 `Device[d].synchronize`（06 篇 HCQ）。
- 横向：`pm_validate`（realize.py:202，CPU shadow 缓冲对照）与 `pm_beam`（:206，注入 beam 强度）两张 PatternMatcher 表挂在这层——引擎配置也是图重写。
- `engine/worker.py:39` `get_worker_pool`：SpawnProcess 池（文件头注释 "shared by kernel lowering and BEAM search"），被 `lower_and_compile` 消费。

## 四、数据流

一次 `Tensor.realize()` 的全流程：

1. realize（tensor.py:294）→ `Tensor.export` + `create_linear(plan=...)`（内存规划在 JIT 捕获期合并）→ `Tensor.run` → `run_linear`（realize.py:275）。
2. `lower_and_compile`（:229）：先按 `to_program_key` 去重出 todo 集；**BEAM kernel 必须留在父进程**（:237 注释 "beam needs device access to time candidates"）；其余经 worker 池并行调 `to_program`（`_compile_kernel:218` 带 Context 快照 `Context(**x[2])`）。
3. 编译产物回填 LINEAR，`run_linear` 对每个 CALL 分派：普通设备走 `exec_kernel`，HCQ 设备走 `exec_hcq`（:184）——后者把 var_vals 合并、slots 映射到 Buffer、PROFILE 模式记录 `ProfileGraphEntry`，`ctx.wait` 时逐设备 `synchronize` 并回读时间戳（:199 `_prof_tm`）。
4. JIT 场景：第一次捕获期 `Tensor.run` 不直接执行而是 `capturing[0].add_linear(linear, var_vals)`（tensor.py:287-288），JIT 攒齐后供第二态起整体重放。

## 五、设计决策

- **调度器住在 codegen 而非 engine**：`create_schedule` 与 `full_rewrite_to_sink` 同文件，使"单 kernel 编译"与"kernel 间排序"共享 UOp 工具箱；代价是 `codegen/__init__.py` 扇出 57、职责密度全图最高，读它要有心理准备。
- **显式拒绝而非静默排序**：sibling AFTERs / cycle 两处 RuntimeError（:585/:625）说明设计者宁可让 assign 冲突炸出来，也不猜一个语义可疑的顺序——语义模糊的图重写会污染所有下游缓存。
- **缓存的三个层级**：`runtime_cache`（设备对象级）→ `to_program_cache`（编译级，:541）→ JIT 捕获的 linear（函数级）。三层都按结构 key（`ast.key`）命中，惰性图的不可变性是整套缓存正确性的地基。
- **BEAM 不进子进程**：worker 池并行的是纯编译；搜索型负载要计时设备，被刻意留在父进程串行段（:237），这是并行度与计时正确性的显式取舍。

## 六、新人提示

1. 读 `create_schedule` 前先弄清三个数据结构各自的角色：`writes` 管"谁覆盖了谁"，`reads` 管"谁看过旧值"，`children/in_degree` 才是排序用的 DAG——混着读必晕。
2. 调试调度问题用 `DEBUG` 环境变量分层：调度顺序看 realize 侧打印，单 kernel 内部看 codegen（README demo：`DEBUG=3` 融合、`DEBUG=4` 生成代码）。
3. `exec_hcq` 的 `info.kernels` 元组解包（:193 `for d, name, _, prof, pkey, *_ in info.kernels`）字段多且前缀下划线，改 HCQInfo 结构时这里最易碎。
4. 测试提速靠 `-n12`（AGENTS.md 规约），worker 池与 pytest-xdist 叠加时注意 `PARALLEL` 开关（worker.py:4 import）。
5. JIT 二次调用仍慢时，先查是不是 `prune_linear` 把你的 kernel 判成 onetime（jit.py:14 的 needed 集合是判据），再怀疑编译缓存。

---
*understand 流水线 explain 工人 · 核心链路组 2/6 · 2026-11-17*
