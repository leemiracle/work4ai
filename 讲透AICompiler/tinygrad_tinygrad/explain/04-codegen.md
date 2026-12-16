# 04 · codegen：pattern 路由表流水线、线性化与寄存器分配

> 锚点基于 commit `8e4d972b` 核实；路径省略 `tinygrad/` 前缀。

## 一、角色定位

`codegen/` 目录是编译器主体：把 02 篇送来的 kernel 级 AST 降级成渲染器可吃的线性指令流。图谱 L06 层 22 个文件是最大层，其中 `codegen/__init__.py` 以 57 条扇出位居全图第一——它既是降级表序的编排者（`full_rewrite_to_sink:278`），又是编译入口（`do_to_program:500`）和调度器宿舍（02 篇 `create_schedule:565`）。

本层最重要的架构事实：**没有 Pass 对象树**。一切图变换都是 03 篇的 PatternMatcher 表 + graph_rewrite，本层的工作是"造表 + 排表序"。表的来源横跨 `uop/`（symbolic、weak）与 `codegen/`（decomp 三件套、simplify、prepare、multi、late 四件套、opt 三件套），在 `codegen/__init__.py:10-41` 的 import 块一次性收编——读这 32 行 import 就是读全仓 pass 的目录页。

## 二、内部结构

**主编排 `full_rewrite_to_sink`（:278-415）**，按注释分四幕（行号为 graph_rewrite 调用行）：

1. **预处理**：`SPEC` 开时先 `type_verify(ast, spec_tensor)`（:280）把好入口关；`multi_pm`（:283）解析 UNSHARD 多设备；`pm_mops+pm_expand_value_bitcast`（:286，bottom_up）规整 movement。
2. **优化幕**（`optimize` 分支 :289-306）：load collapse（:292）→ split ranges（:295）→ initial symbolic（:298，注释钉死这是 simplify_ranges 的正确性前提）→ simplify ranges（:301）→ `apply_opts`（:304，BEAM 或手写启发式，见下）。**符号化简与调度交替**，不是先化简后调度的一锤子流。
3. **展开与降维**：expander（:312，ctx 是 `build_range_map`）→ remove reduces（:317）→ add local buffers（:320）→ group gpudims（:323，walk 模式让 GPU 维度提前进入常规降级）。
4. **真降级 + late 表**：add loads（:329）→ devectorize2（:332）→ early symbolic → **memory coalescing**（:338 `memory_coalescing(sink, ren)`）→ add images（:340）→ extra symbolic（:347）→ lower all index dtypes（:354，`pm_lower_weak+indexing_simplify`）→ final symbolic → cast float alu → **decomp 幕**（:359-372）：`pm_decomp` 由 `get_simplifying_rewrite_patterns(supported_ops)` 组装（:360，supported_ops 取自 `ren.code_for_op.keys()`——**渲染器能力决定分解路径**）；`pm_dtype_decomps+pm_commit_weak`（:367）处理 Payne-Hanek 等引入的 uint64（注释）；move gates（:368）；终局 `pm_final_rewrite = pm_commit_weak+pm_decomp+extra_matcher+pm_split_ends`（:371-372，任务书所说"372 组装"即此）——extra_matcher 来自渲染器（05 篇）。收尾 cast consts（:375，walk）与 implicit barriers（:378）。

**weak 三表**（`uop/weak.py`，106 行）：`pm_commit_weak:36`（把"可弱可强"的 const 定型，注释 :35 "must reach fixpoint before pm_lower_weak below defaults one"——**表间有显式定序契约**，顺序错了弱类型会提前固化）、`pm_lower_weak:72`（把剩余 weak const 落到默认 dtype）、`pm_uncast_const:97`/`pm_cast_const:106`（const 的去 cast/再 cast 一对，后者被 :375 全图走查）。weakint 机制让索引运算能携带"还没定宽"的类型流过整个优化幕，到 :354 边界才定型。

**编译入口 `do_to_program`（:500）**：`@rewrite_group(replay="process_replay")` + `@Context(ALLOW_DEVICE_USAGE=0)` 双装饰——**降级过程禁止碰设备**（BEAM 例外在 apply_opts 内局部放开）；命中 `to_program_cache`（:541）直接返回。四个动作组成 `pm_to_program` 表（:502-507）：`do_linearize:457`（调 late/linearizer 的 linearize）→ `do_assemble:474`（有 ASM 走汇编器）→ `do_render:481`（渲染源码）→ `do_compile`（`compiler.compile_cached`，:489-491，产物以 `Ops.BINARY` 挂回 PROGRAM）。**编译本身也是 PatternMatcher 路由**——与图变换同构。

**late 四件套**：`linearizer.py:8` `linearize` 是"带优先级的 toposort"（文件头注释），产出 INS 指令流；`coalesce.py` 供 `indexing_simplify` 与 `memory_coalescing`（访存合并）；`gater.py` 的 `pm_move_gates_from_index`；`regalloc.py:9` `LinearScanRegallocContext` 对 `REGALLOC_OPS = {INS, BUFFER, RANGE, END}`（:7）做线性扫描分配（为 x86 后端服务，import 自 renderer.x86）。

**opt 三件套**：`apply_opts`（opt/postrange.py:247）分四路——已优化跳过 / `opts_to_apply` 显式重放 / `beam>=1` 进 `beam_search`（`Context(ALLOW_DEVICE_USAGE=1)` 因为要真跑计时，search.py:34 `_time_program` 带 SIGALRM 超时）/ 否则 `hand_coded_optimizations`（heuristic.py:8）。

**内存规划** `codegen/memory.py:19` `memory_plan_rewrite`：对 LINEAR 收集活跃区间，按 LaneKey 建 `TLSFAllocator`（:46，来自 runtime/support/memory.py）做 good-fit 分配——调度层的"内存规划"落点在这，不在 runtime。

## 三、外部连接

- 上游：02 篇 `lower_and_compile` 经 `to_program`/缓存进 `do_to_program`；`full_rewrite_to_sink` 的入口校验用 03 篇 spec_tensor。
- 下游渲染：supported_ops、extra_matcher、tc.py 张量核描述全部来自 05 篇 Renderer；x86 的 Register/rdef 被 regalloc 反向 import（05 篇讲这条双向环）。
- 横向：`decomp/transcendental.py` 的超越函数分解受 `TRANSCENDENTAL>=2` 档位控制（:363）；`DISABLE_FAST_IDIV` 决定快速整除分解是否启用（:361）——环境开关在表组装期生效，而非运行期。
- worker 池：02 篇 `_compile_kernel` 并行调用的就是本层 `to_program`。

## 四、数据流

单 kernel 全程：SINK(KernelInfo) → full_rewrite_to_sink 四幕（BEAM 幕内每个候选都要走完整表序 + 真编译 + 计时，故 BEAM 只能在父进程）→ `ProgramInfo.from_sink`（:513）→ estimates 估算（:514）→ pack_args（:516）→ pm_to_program 路由：linearize 出 LINEAR → do_render 出 SOURCE → do_compile 出 BINARY，PROGRAM 节点四段 src 齐活 → 回填 02 篇的 to_program_cache。JIT 重放时 estimates 还会反过来指导调度（prune_linear 的 onetime 判定）。

## 五、设计决策

- **表序即编译器**：几十张表按语义阶段串接，注释里大量 "crashes without this?"（:335）式的经验定序——灵活性换来的是顺序脆弱性，插新表必须想清楚站在哪个不动点之后。
- **能力驱动分解**：decomp 按渲染器 supported_ops 现场组装，同一个 ADD 在 CUDA 与 CPU 走不同分解——后端差异尽量晚暴露，让 symbolic 幕吃掉公共部分。
- **降级禁碰设备 + BEAM 局部豁免**：`ALLOW_DEVICE_USAGE=0` 的 Context 边界（:499）保证编译可离线可缓存；唯一要摸设备的搜索被圈在 apply_opts 的小笼子里。
- **process replay**：do_to_program 的 rewrite_group 装饰记录表序与参数，CI 对拍旧产物——表序改动的回归网，"重构须过 process replay"（ONBOARDING §1 工程纪律）的机制载体。
- **寄存器分配只在 x86 线**：GPU 后端寄存器由硬件调度器管，regalloc 挂在 late 层但消费 ISARenderer——"同一流水线按目标裁剪下游"的实例。

## 六、新人提示

1. 读 `full_rewrite_to_sink` 按四幕注释切分，先抓 :304（apply_opts）与 :359（decomp 幕）两个分水岭；每一幕问自己"这幕的不动点承诺是什么"。
2. 改 weak 相关表先读 weak.py:35 那行注释——commit/lower 的定序契约是隐性全局约束，CI 有专门测试盯着。
3. 调 BEAM 用 `BEAM=2` 起步、`BEAM_ESTIMATE=0` 关估算；搜索炸超时是 SIGALRM（search.py:50），不是死锁。
4. debug 单个 kernel：`DEBUG=5` 打印 UIR（:279 `render_uir`）、`DEBUG=6` 打印渲染后源码——从表序哪一幕开始变形错，比盯最终代码快得多。
5. `codegen/__init__.py` 头部 32 行 import 是全仓 pass 目录页，新增 pass 记得在此登记，否则 graph_rewrite 找不到你的表。

---
*understand 流水线 explain 工人 · 核心链路组 4/6 · 2026-11-17*
