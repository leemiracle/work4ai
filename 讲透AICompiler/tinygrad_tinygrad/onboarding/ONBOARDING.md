# tinygrad 源码导览（ONBOARDING）

> commit `8e4d972b`（2026-11-17）；图谱 802 节点/1902 边/13 层/15 步 tour；行号锚均核实。本地仓：`/usr-data/data2/repos/compiler-projects/tinygrad_tinygrad`。

## 一、这个项目是什么，为什么值得读

tinygrad 自我定位"介于 PyTorch 与 micrograd 之间"（README.md）：端到端深度学习栈——Tensor 自动微分 + IR 编译器 + JIT + nn/optim，"intentionally tiny and hackable"。它用**约 3.5 万行手写 Python**（另 23.7 万行 autogen 寄存器定义）做成五件事：PyTorch 级前端、XLA 级惰性融合、TVM 级调度与 BEAM 搜索、CUDA Graph 级命令队列，以及 sysfs/BAR/RM-GPFifo 直驱的**用户态 GPU 驱动**（`tinygrad/runtime/ops_nv.py` 838 行）。

值得读：①**全栈纵贯**——从 `llm/chat.html` 到 AMD 指令位域编码，一仓读完整个深度学习系统；②**单一方言**——`spec/tinyspec.tex`（473 行）标题即宣言 "a single dialect from Tensor programs to Command Buffers"；③**工程极端主义**——零运行时依赖（`pyproject.toml:12`）、禁 code golf、speedup 必须 benchmark、重构须过 process replay。

## 二、总体架构：13 层地图

图谱 13 层覆盖 148 个核心文件（编号是主题序非依赖序）：

- **L01 LLM 推理栈**（12）：`llm/` Transformer 变体（MLA/KDA/DSA indexer）、`gguf.py` 24 种量化格式、OpenAI 兼容服务——编译栈最大客户。
- **L02 nn 层库**（6）：`nn/__init__.py` PyTorch 兼容层、`optim.py` fused 优化器、`state.py` safetensors/torch_load IO、零依赖 ONNX 运行时。
- **L03 Tensor DSL**（11）：`tensor.py:101` Tensor=UOp 惰性包装、`mixin/` 八文件方法塔、`function.py` @function 追踪成 CALL。
- **L04 调度执行**（4）：`engine/realize.py:229` lower_and_compile、`engine/jit.py` TinyJit 三态重放、`engine/worker.py` 并行编译池。
- **L05 UOp 中间表示**（11，扇入 75 心脏层）：`uop/ops.py`（1920 行）UOp/UPat/PatternMatcher/graph_rewrite + `uop/__init__.py` 操作码词表 + spec/validate/symbolic。
- **L06 图变换 codegen**（22，最大层）：`codegen/__init__.py:278` 主降级、decomp 三件套、`opt/` BEAM、`late/` 线性化+regalloc、`memory.py` TLSF。
- **L07 渲染器**（13）：`renderer/__init__.py:106` Renderer 与 `:12` Compiler 契约、`cstyle.py` 派生九个 C 风格后端、ptx/llvmir/x86、`tc.py` 张量核。
- **L08 设备抽象**（3）：`device.py:24` _Device 按文件名惰性开后端、Buffer/Allocator、Compiled 组装点（扇入 17）。
- **L09 运行时后端**（17）：每设备一文件：cuda/metal/amd/nv（直驱）/qcom/webgpu/cpu/python（模拟器）/disk/nvme/rdma。
- **L10 支撑基座**（25）：`hcq2.py` 命令队列、`memory.py` TLSF+页表、`elf.py:16` 装载、编译器封装、裸金属 IP 栈。
- **L11 零依赖基础**（2）：`helpers.py`（扇入 100，`:16` 禁 import 项目内模块）+ `dtype.py`（69）。
- **L12 viz**（8）：`viz/serve.py` 三视图（重写树/UOp DAG/profiler）、`cli.py` SQTT 解码。
- **L13 工程**（14）：pyproject/ruff/mypy/pre-commit、mkdocs、`spec/tinyspec.tex`。

真实依赖链 **L11→L05→L06→L07→L09/L10**，L01-L04 在上消费，L12 横切；改 IR 语义先看 L11+L05 扇入面。

## 三、核心链路走读（沿 15 步 tour）

**链路 1·主编译线**：Tensor 运算符重载直接产 UOp 惰性图 → `.realize()`（`tensor.py:294`）经 `schedule_linear`（`:279`）进 `create_schedule`（`codegen/__init__.py:565`）→ `full_rewrite_to_sink`（`:278`）按序过十余张表（multi_pm→load collapse→symbolic→apply_opts 即 BEAM 或手写启发式→expander→…→memory coalescing）降级到可线性化 sink → `do_to_program`（`:500`）→ `late/linearizer.py:8` DFS 展开为 INS 指令 → regalloc → renderer 渲染 → Compiler 落缓存 → `realize.py:229` 取程序、`:184` exec_hcq 编码进命令缓冲。README `DEBUG=3` demo 演示把 `(a*b).sum` 融合成单 kernel。

**链路 2·JIT 捕获重放**：`engine/jit.py:101` _TinyJit 三态机——第 0 次直跑、第 1 次捕获 linear（BUFFER 参数化为 PARAM+内存规划+编译）、第 2 次起重放；`prune_linear`（`jit.py:14`）把与输入无关 kernel 分离为 onetime；`TinyJit` 为函数工厂（`jit.py:181`）。

**链路 3·设备打开**：`Device["CUDA"]` 触发 `_Device`（`device.py:24`）扫描 `runtime/ops_*.py` 文件名惰性 import；后端 Device 继承 Compiled——**加后端=加一个文件**。

**链路 4·LLM 推理**：`llm/model.py:765` Transformer，`from_gguf`（`:816`）解析十余种架构+张量并行；`__call__` 按 token 数在 prefill/rollout 双 JIT 间切换（`:791-793`）；`llm/serve.py` OpenAI 兼容 HTTP，默认页回落 `chat.html`（`serve.py:114`）。

## 四、关键子系统深潜

**UOp/UPat 与 mixin 七层塔**。IR 只有一种节点：UOp 四元组 (op,src,arg,tag)（`spec/tinyspec.tex` 定义、`uop/ops.py:232` 实现），不可变+hash-consed，五个派生属性（dtype/shape/device/addrspace/min_max）由规范表推导——spec 校验（`uop/spec.py:34`）与 z3 证明（`uop/validate.py`）逐节点可做。重写三件套：UPat（`ops.py:1427`）模式语言、PatternMatcher（`:1570`）路由、graph_rewrite（`:1875`）入口、exec_alu（`:1408`）折叠。前端方法塔七层：DTypeMixin（`mixin/dtype.py:8`）+MovementMixin（`movement.py:12`）→CreationMixin（`creation.py:10`）→Elementwise/Reduce（`elementwise.py:23`/`reduce.py:9`）→OpMixin（`op.py:19`）→RandMixin（`rand.py:9`）→Tensor（`tensor.py:101`）。关键设计：**UOp 也继承 RandMixin**（`ops.py:227`）——Tensor 与 UOp 共享同一座塔，惰性求值零转发。

**pattern 路由表**。没有 pass 对象树：一切图变换=PatternMatcher 表+graph_rewrite——symbolic（`uop/symbolic.py`）、codegen 十余张表、HCQ 的 q_rewrite 全是同一机制，一套 API 读全仓 pass。

**HCQ 命令队列**。`runtime/support/hcq2.py` 是"绕过 GPU 驱动"的落点：HWQueue（`:374`）类级 q_rewrite 把 CALL 分派到 exec/copy/wait/signal/encdec 等语义方法，QCOM/NV/AMD 子类按硬件实现；DepsTracker（`:215`）做缓冲区依赖追踪。配合 ops_nv，kernel 启动不经过厂商 runtime。

**LLM 推理栈**。`llm/gguf.py` 用 Tensor 表达式解码 24 种 ggml 量化格式；`llm/kernels/amd.py` 手写 fp8_matmul/flash attention（RDNA4/CDNA 双路径）；`from_hf`（`model.py:966`）只支持 GlmMoeDsaForCausalLM（`:970` assert）——HF 单模型特化，通用路线走 GGUF。

## 五、设计决策与取舍

- **单一方言 vs 多级 IR**：一套 UOp 从张量图直通命令缓冲。代价是 Ops 枚举覆盖极宽语义域（`uop/__init__.py:13` 分七节、`:100` GroupOp 分组），收益是每个 pass 复用同一重写引擎、同一 VIZ、同一份形式规范。
- **单文件心脏 vs pass 框架**：`uop/ops.py` 1920 行装下全部重写引擎——宁要可整读的心脏；`tinyspec.tex` 形式化背书。
- **零依赖地基**：`helpers.py:16` 明文 "not allowed to import from anything else in tinygrad"（扇入 100），`dtype.py` 次之（69）。解环三件套：两个地基文件+延迟 import（`cstyle.py` 编译器延迟 import、`device.py` 惰性开后端）。
- **深度换广度**：BEAM、worker 池、用户态驱动、z3 都做了，但不做完整 vmap/pmap 与分布式训练——火力集中在"单机编译质量+驱动绕过"。

## 六、新人上手路径（按 tour 顺序）

按 tour 顺序：①门面=README+`tinygrad/__init__.py`+`device.py`；②地基=`helpers.py`/`dtype.py`，跑 README laziness demo（`DEBUG=3` 看融合、`DEBUG=4` 看生成代码）；③前端=`tensor.py`+`mixin/` 七层塔；④nn 层=`nn/__init__.py`/`optim.py`/`state.py` 对照 `examples/beautiful_mnist.py`；⑤执行=`engine/realize.py`+`jit.py`；⑥心脏=`uop/ops.py` 精读（配 `docs/developer/uop.md`），再看 `spec.py`/`validate.py`；⑦规范=`spec/tinyspec.tex` 全文；⑧codegen=`codegen/__init__.py:278` 表序→decomp→late→opt（BEAM）；⑨-⑪渲染器=`renderer/__init__.py` 契约→`cstyle.py` 九后端→ptx/llvmir/x86/tc.py；⑫裸金属=`support/elf.py`/`memory.py`/`nv/nvdev.py`；⑬运行时=`ops_nv.py`/`ops_cuda.py`+`hcq2.py`；⑭LLM=`llm/model.py`/`gguf.py`/`serve.py`，用最大客户反向验证全栈；⑮工具=`python -m tinygrad.viz.serve` 实跑看重写树。规约见 `AGENTS.md`（测试 `-n12`、禁 amend、别插内核模块）。

## 七、已知坑与勘误（批回执发现汇总）

- **mkdocs palette 死配置**：`mkdocs.yml:93` 第一段 `palette:`（slate/black/lime）被 `:97` 起的第二段（带明暗切换）按 YAML 后键覆盖整个顶掉——前段从不生效，改主题色只动后段。
- **chat.html 跨包隐式资产耦合**：`llm/chat.html` 唯一外部脚本从 `./assets/cdn.jsdelivr.net/npm/markdown-it@15.0.1/...` 加载，而镜像实际在 `tinygrad/viz/assets/` 下，经 `serve.py:5` 复用 viz Handler、`:113` 借道 viz 的 assets 路由（`viz/serve.py:705`）才命中；pyproject 里 viz 打包 `assets/**/*` 而 llm 只打包 `chat.html`——llm 对 viz 有**隐式资源依赖**，单抽 llm 子包会破。
- **comma.ai lint 血统**：ruff 配置 `indent-width = 2`、`line-length = 150`、`[tool.ruff.format] exclude = ["*"]`（禁 formatter 只查不改）加极小规则集——comma.ai 系（tiny corp 与 comma.ai 同为 George Hotz 创办）的 lint-only 风格；`.pre-commit-config.yaml` 五钩子提交前全跑。
- **两文件易混**：Ops 操作码词表在 `uop/__init__.py`，引擎在 `uop/ops.py`——按名找"ops 定义"会找错。
- **ops_python.py 是 IR 语义"活定义"**：拿不准 UOp 语义时比文档权威。
- **手写/生成比例**：27.2 万行 Python 中 23.7 万行是 `runtime/autogen/` 生成——统计与检索须先排除 autogen。

## 八、与相邻项目对比

**vs TVM**：同样多 pass 降级+调度+BEAM，但 TVM 只做编译器（Relay/TIR、C++ pass infra），tinygrad 连 tensor/nn/optim 前端一起发，且全 pass 同一 PatternMatcher 表机制。**vs Triton**：Triton 是 kernel DSL（用户手写 block 级 kernel）；tinygrad 只写张量表达式、kernel 全自动生成，经 custom_kernel/Tensor.call 留手写核出口（`llm/kernels/amd.py` 即内部手写核用户）。**vs PyTorch/JAX**（README 对比表）：赢在 IR 全透明可 hack 与可读性，输在函数变换完备度。生态位独特：**唯一把用户态 GPU 驱动、形式化 IR 规范与 LLM 推理栈装进同一方言的仓库**。

---

*understand 流水线 onboarding 工人，2026-11-17；数据源 onboard-input.json + 源码逐锚核实。*
