# 05 · Renderer：Compiler 基座、CStyle 家族与六路渲染器矩阵

> 锚点基于 commit `8e4d972b` 核实；路径省略 `tinygrad/` 前缀。

## 一、角色定位

`renderer/` 是编译器与硬件的交界层：吃 04 篇线性化后的 INS 指令流，吐目标语言源码（C/PTX/LLVM IR/WGSL/x86/NIR），再交 Compiler 编译成字节码。图谱 L07 层 13 文件，扇入 30——`renderer/__init__.py` 的两个契约类是全层枢纽：`Compiler`（:12）管"源码→二进制"，`Renderer`（:106）管"UOp→源码"，其中 Compiler 类扇入 16（每家编译器封装都继承它）。

与 TVM/Triton 的 codegen 层相比，tinygrad 的特色是**渲染器极度薄**：不做指令选择（x86 例外），只做格式翻译与能力声明；所有优化决策在 04 篇已经按渲染器能力（`code_for_op`、`supported_dtypes`）裁剪完毕。

## 二、内部结构

**Compiler 基座**（renderer/__init__.py:12-21）：`compile()` 默认实现就是 `return src.encode()`——源码注释直言 "empty compiler is the default"，即"不编译"是合法编译（DISK 等后端直接存文本）。`compile_cached`（:15）走 diskcache（`cachekey` 由 `CCACHE` 开关决定是否启用，`ASSERT_COMPILE` 环境变量可断言"谁也别想真编译"，用于缓存回归测试）。子类不住在本层，而在 `runtime/support/compiler_*.py`（CPU/CUDA/AMD/QCOM 各一），另有 PythonCompiler（runtime/ops_python.py:162）。

**Renderer 基类**（:106-135）：一排类属性就是"后端能力表"——`supports_float4`、`has_local`、`has_shared`、`global_max/local_max`（默认 `(0x8FFFFFFF,)*3`，注释提醒应与 get_grouped_dims 的 max_sizes 参数 (x,y,z) 对齐）、`shared_max = 32768`、`tensor_cores: list[TensorCore]`、`extra_matcher`（04 篇 final rewrite 注入的每后端附加表）、`packed_args`、`code_for_op: dict[Ops, Callable]`（04 篇 decomp 幕的能力开关来源），外加默认实例 `compiler: Compiler = Compiler()`。`render`（:128）与 `asm` 是 NotImplementedError 抽象点；`supported_dtypes`（:130）默认全集减去 long 缺席时的 double。

**渲染器家族树**（类定义行号）：

| 家族 | 类 | 派生 |
|---|---|---|
| CStyleLanguage（cstyle.py:125） | Clang:284 → TCC:329；OpenCL:339 → QCOMCL:620；Metal:373；CUDA:424 → NVCC:501；HIP:509 → HIPCC:617；WGSL（wgsl.py:56） | 10 个后端 |
| LLVM 系（llvmir.py） | LLVMRenderer:163 → CPULLVMRenderer:224 / AMDLLVMRenderer:251 | 3 个 |
| 汇编系 | PTXRenderer（ptx.py:137）；ISARenderer（x86.py:42）→ X86Renderer:743；NIRRenderer（nir.py:115） | 4 个 |

支撑件：`tc.py:7` TensorCore 数据类（"D = A * B + C, A is (M x K)…"——张量核的形状契约单点定义）；`amd/` 子目录（dsl/elf/generate/sqtt），其中 `amd/elf.py` 的 `assemble_linear` 被 cstyle.py:558 用于 AMD 直出机器码。

**cstyle 延迟 import 解环**：CStyle 家族的每个 `__init__` 都在方法体内才 import 编译器——ClangRenderer.__init__ 的 :326 `from tinygrad.runtime.support.compiler_cpu import ClangCompiler`、TCC :335、Metal :376、CUDA :431（NVRTCCompiler/NVCCCompiler）、HIP :520、QCOM :623。模块加载期 renderer 不触碰 runtime，运行期才成环。

## 三、外部连接

**两处双向循环依赖**是本层最值得记录的结构事实：

1. **renderer ↔ runtime.support（编译器契约环）**：renderer/__init__.py 的 Compiler 被所有 `compiler_*.py` 继承（compiler_cpu.py:2、compiler_cuda.py:5 均 `from tinygrad.renderer import Compiler, CompileError`），而 renderer/cstyle.py 反过来要用这些编译器——上节的方法体内延迟 import 就是解法。若把 import 提到模块顶层，import tinygrad.renderer 即拖起半个 runtime。
2. **codegen ↔ renderer（降级与后端互识环）**：codegen/__init__.py:12 顶层 import `renderer.x86` 的 ISARenderer/IselContext，codegen/late/regalloc.py:4 再拉 Register/rdef/regs；反向 renderer/llvmir.py:5 顶层 import `codegen.decomp.transcendental` 的 xexp2/xlog2（LLVM 有内建超越函数，复用 tinygrad 的分解表）。包级双向、模块级单向错开——Python 循环 import 的惯用破法，但意味着**这两个包不能真正独立拆分**。

其余连接：上游 04 篇（supported_ops/extra_matcher/tc.py 三通道注入）；下游 `device.py:334` Compiled 组装（Renderer 选择发生在 `_select_renderer`，02 篇 `_get_call_to_compile` 调用）；`TinyELF` 也从本层导出（realize.py:112 消费）。

## 四、数据流

`do_render`（04 篇 :481）拿到 LINEAR 后：`ren.render(uops)` 遍历 INS 流——CStyle 路线按 Ops 查 `code_for_op` 拼字符串，缓存表达式到变量（cstyle.py 内部有成熟的变量去重逻辑）；PTX/x86 路线各自编码指令结构（x86 的 ISARenderer 先走一段指令选择 IselContext）；WGSL/NIR 输出中间格式。产物 SOURCE 节点 → `do_compile` 的 `compiler.compile_cached`（磁盘缓存命中即零编译）→ BINARY 挂回 PROGRAM。AMD 特殊线：HIPRenderer 可不经过编译器，`assemble_linear`（cstyle.py:558）直接从 LINEAR 装配 ELF 机器码，配合 06 篇的 elf_loader 装载。

## 五、设计决策

- **能力声明式后端**：新后端=继承 Renderer+填属性表+可选挂 extra_matcher，04 篇流水线自动按能力裁剪——"加后端"的成本被压到渲染语法层。
- **CStyle 一个类吃掉 10 后端**：Clang/OpenCL/Metal/CUDA/HIP/WGSL 的差异用类属性+少量覆盖方法吸收，代价是 cstyle.py 635 行里散落着各家 quirk（bf16 排除、fp8 限制等，:322 supported_dtypes 覆盖可见一斑）。
- **编译器封装住 runtime.support 而非 renderer**：Compiler 子类贴近它调用的外部工具链（NVRTC/clang），renderer 保持零进程外依赖——依赖方向跟着资源走。
- **"不编译"是合法 Compiler**：默认 `src.encode()` 让 DISK 后端、缓存测试、Python 模拟器共享同一条 PROGRAM/SOURCE/BINARY 管线，无需特判。
- **两处环都不肯拆**：宁可延迟 import 与包级错开，也不引入 interface 包——保持"目录=功能"的直白性，代价是 renderer/codegen/runtime 三包耦合度事实上高于目录边界给人的印象。

## 六、新人提示

1. 加新 GPU 后端从抄 MetalRenderer（373-423，最薄）开始，先填能力属性再写 render；编译器放 `runtime/support/compiler_new.py` 并记得在渲染器 `__init__` 内延迟 import（对齐 :376 模式）。
2. 判断"某优化在我后端生效没有"，先看 `code_for_op` 有没有该 Ops、`extra_matcher` 是否覆盖——decomp 幕按这里分流，不用翻 codegen。
3. 读 cstyle.py 时记住它是十家后端的并集，任何一行 quirk 都有对应类属性开关，别把 CUDA 的限制当成 CStyle 通则。
4. x86.py（814 行）是唯一带指令选择的渲染器，`flake8: noqa: E702` 的密集单行风格来自 comma.ai lint 血统（ONBOARDING §7：indent-width=2、line-length=150、禁 formatter）。
5. 缓存回归调试三件套：`CCACHE=0` 强制重编译、`ASSERT_COMPILE=1` 断言全部命中缓存、process replay 对拍 SOURCE——渲染器改动最怕的是"看着对、文本漂了"。

---
*understand 流水线 explain 工人 · 核心链路组 5/6 · 2026-11-17*
