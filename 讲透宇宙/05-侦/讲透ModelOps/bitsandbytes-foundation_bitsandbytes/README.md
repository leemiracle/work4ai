# bitsandbytes-foundation/bitsandbytes 知识单元（2026-11-28，commit a616886c，0.50.3.dev0）

多后端量化库：8-bit / 4-bit（NF4·FP4）量化与反量化、`Linear8bitLt` / `Linear4bit` / `Params4bit` 等 nn 层、8-bit 与 paged 优化器，经 ctypes 调 C 扩展（`csrc/`），后端按 CUDA → ROCm/HIP → Intel XPU（SYCL）→ CPU → Apple Silicon（MPS）→ HPU/GAUDI → Triton 自动探测与降级。本地克隆 `/usr-data/data2/repos/compiler-projects/bitsandbytes-foundation_bitsandbytes`（S 档「量化」代表仓）。

| 层 | 状态 | 位置 |
|---|---|---|
| DeepWiki | ✅ 34 页（B 阶段抓取 2026-11-28，上游快照） | `deepwiki/`（`INDEX.md` ＋ `_structure.txt` ＋ `_coverage-check.md` ＋ `wiki_full.md`） |
| understand 图谱 | ✅ 487 节点 / 678 边 / 15 层 / 16 步 tour（2026-11-29 calls 假边更正后；收官时 682 边），validator 0 issues 0 warnings，fingerprints 82 文件 | 本地克隆 `.understand-anything/knowledge-graph.json`（同目录 `validate-report.json` / `fingerprints.json` / `onboard-input.json` / `NOTES-DIGEST.md`（58 条）；intermediate 已清，只留 `scan-result.json`） |
| ONBOARDING | ✅ 8 节（不计空格 24336 字符，超 10–15KB 目标，锚密度所致，按实入册） | `onboarding/ONBOARDING.md` |
| explain | ✅ 9 篇（7508–11049 不计空格字符，各 6 节） | `explain/explain-0N-*.md`：01 总览·构建打包 · 02 包入口·原生库装载·诊断 · 03 functional 与 autograd · 04 nn 模块与 parametrize · 05 优化器 · 06 Python 后端（default/CPU/CUDA）· 07 Triton 与加速器 · 08 C ABI 与 CUDA 内核 · 09 gemm4bit 与 CPU/XPU 原生内核 |

节点构成：function 329 / class 76 / file 74 / config 5 / document 3（入图 82 个文件级节点＝file 74＋config 5＋document 3）；边构成：contains 405 / imports 123 / calls 75（2026-11-29 更正删 4 条假边，原 79）/ inherits 48 / configures 16 / depends_on 6 / documents 5；悬空边 0。**图谱覆盖缺口（如实入册）**：`csrc/pythonInterface.cpp` 只建了 18 个 function 节点（12 个 `c*` 名），`extern "C"` 块内其余 52 个显式定义与 37 个宏生成函数（`MAKE_CFUNC32` 15 / `MAKE_CBLOCKWISE8` 18 / `CMAKE_ELEMENTWISE_FUNC` 4）未入图——扫描器对多行签名、宏生成、条件编译块的盲区；csrc 的调用关系只能靠 explain-08/09 的源码级叙述。**同名 kernel `def _` 因 id 冲突每文件只建一个节点**（2026-11-29 12:4x 主会话 AST 全量复核更正，此前只记了两个文件）：7 个文件共 66 个 `def _` 注册实现——`bitsandbytes/_ops.py` 20（`@register_fake` 19、`@register_kernel` 1）、`backends/cuda/ops.py` 14、`backends/default/ops.py` 12、`backends/mps/ops.py` 7、`backends/xpu/ops.py` 7、`backends/cpu/ops.py` 5、`backends/hpu/ops.py` 1——图里 7 个 `function:…/ops.py:_` 节点，行段取各文件首个 ≥10 行的实现，**摘要在文字里列了「注册点全集」**（算子名＋装饰器行，如 cpu 节点 [38,92] 的摘要列了 int8_linear_matmul L28／quantize_blockwise L38／dequantize_blockwise L94／dequantize_4bit L140／gemv_4bit L257）；**其余 59 个实现没有自己的节点**（40 个 ≥10 行；最大的几个是 `cpu/ops.py` 的 `_` L140-240 即 dequantize_4bit@cpu、`default/ops.py` 的 `_` L553-632、`cpu/ops.py` 的 `_` L258-321 即 gemv_4bit@cpu），它们调用的仓内辅助函数也不构成图上的 calls 边（11-29 删掉的 4 条假 calls 边正是把这类调用记在了首节点名下）。覆盖闸 `py_symbol_coverage.py` 按 id 找节点，同名定义查不出缺口。另：`nn/modules.py` 的 `Params4bit.to`／`Int8Params.to` 各带 3 个 `@overload` 桩，节点是真实现（[424,444]／[785,809]），属约定非缺口。

验收（2026-11-29 主会话独立复核）：
- **行号锚三格式全查**。`文件:行` 锚 454 个（ONBOARDING 121 ＋ explain 333）`anchor_verify.py` 全界内 0 坏；「引用行段里有没有句中标识符」漂移审查 64 条可疑→ 5 条真可疑整行回源全对（锚指日志行/方法行/列表推导，标识符在邻句）；`标识符 :行` 内联锚 1131 个、裸 `:行` 15 个（工人写作时逐条看整行），主会话抽 24 条 `csrc/` 内联锚（pythonInterface.cpp / gemm_4bit*.cu / cpu_ops.* / xpu_*）＋ 12 条随机 A 格式锚 ＋ 6 条基名锚整行核对：**39 条逐字吻合，纠正 1 处引文**（explain-09 把 `cpu_ops.cpp:493` 的 `#pragma GCC target("avx2,fma,no-avx512f")` 漏写成 `avx2,no-avx512f`，已改）。`grep '\bL[0-9]'` 4 处命中全是 `COMPILE_H100_L40.md` 的 GPU 名，伪阳性。
- 语义门：批阶段 `imports_truth.py` MISSING 0、AST 复核全支撑；calls 边收官时的审计记真错 0、事后看漏了 4 条假边，2026-11-29 已更正（见下条）；LT 15 层/16 步 82/82/82（tour 覆盖 51/82，其余靠层浏览）；`community_layers` 6 社区 vs 15 层（optim / nn 自成簇、csrc 两簇，无跨层切割）。
- **calls 假边更正（2026-11-29 12:1x，主会话跑 `calls_check.py` 体检后逐条回源）**：删 4 条，源头都是 `def _` 同名 kernel——`backends/cpu/ops.py:_` [38,92] → `functional.has_avx512bf16`（调用点 L242 在模块级）、→ `backends/utils._get_4bit_code` 与 → `backends/default/ops._dequantize_4bit_compute`（调用点 L161-162 在没建节点的 kernel `_` [140,240] 里）；`backends/default/ops.py:_` [38,61] → `backends/utils._get_4bit_code`（调用点 L227 在 `_get_4bit_quantize_bounds`、L299 在没建节点的 kernel `_` [289,300]）。真实调用方都没有节点，所以只删不补；边 682→678，节点／层／tour 没动，validator 复跑 0/0；改前快照在 `/usr-data/data2/aiplus/model-ops/_raw/finalized-audit-20261129/snap/`。
- 字节超标如实记录：ONBOARDING 24.3KB；explain-03/04/06 超 10KB 上限 3–10%。

## 精讲里钉下的源码级坑（择要，均 `nl -ba` 口径）
- **8-bit blockwise 优化器的 LION 分支疑似打错目标**（静态核实，未运行）：`bitsandbytes/backends/triton/kernels_optim.py:920` 注释写 `# LION`，下一行 `:921` 条件却是 `OPTIMIZER_ID == 2`，而枚举 `:19 ADAGRAD = 2`、`:22 LION = 4`；同文件 32-bit 路径 `:273-277` 明确把 LION（id 4）排除在耦合衰减之外并写明 LION 要用解耦衰减——两处口径相反。
- **CPU 侧两棵解码树是死代码**：`csrc/cpu_ops.h:236 dDequantizeFP4` / `:278 dDequantizeNF4` inline 定义却在 cpu 侧零调用，`csrc/xpu_kernels.cpp:8` / `:50` 自带副本（Triton 侧 `kernels_4bit.py:211` / `:251` 又是第三份镜像）。
- **XPU 三处工程痕迹**：`csrc/pythonInterface.cpp:739 cfill_uint8` 用宿主 `memset`（`:743`），`:740-742` 注释写 `sycl::queue::fill` 在 Intel Max 1550 上段错误；`kernels_optim.py:1053-1055` 注释写 torch 2.7 XPU 的 `libdevice.pow` 有问题、改为宿主端预算偏差修正；`kernels_optim.py:1173-1177` 是五级性能实验阶梯注释，`:1177` 为自赋值占位（`optimizer_update_8bit_blockwise_impl = optimizer_update_8bit_blockwise_impl`）。
- **`AdEMAMix32bit` 直接继承 `Optimizer2State`**（`bitsandbytes/optim/ademamix.py:355`），`t_alpha` / `t_beta3` 参数失效。
- **包入口绕过空文件**：`bitsandbytes/autograd/__init__.py` 0 字节，`bitsandbytes/__init__.py:13` 直接 `from .autograd._functions import …`。
- **CPU 后端 int8 门槛**：`bitsandbytes/backends/cpu/ops.py:26` 仅 `torch>=2.6 and _has_avx512` 才注册 `int8_linear_matmul`（走 `torch._int_mm`）。
- **文档滞后**：`COMPILE_H100_L40.md:8` 写 Python >= 3.9，`pyproject.toml:14` 要求 `>=3.10`。
- **逃生门**：`setup.py:22-23` 尊重 `BNB_SKIP_CMAKE` 跳过原生构建；`.clang-format:15-33` 的 19 个 `StatementMacros` 可当 csrc 内核工厂宏索引。
