# 讲透 tinygrad

> tinygrad/tinygrad —— George Hotz（tiny corp）的"既小又快"深度学习框架兼编译器：
> Tensor DSL（惰性 UOp 图）→ PatternMatcher 重写引擎 → 线性化 codegen → 多目标渲染器
> → 用户态 GPU 驱动直驱（AMD/NV/高通等），外加原生 LLM 推理栈与 tinyspec 形式化规范。
> 分析基线 commit `8e4d972b`（2026-11-17），148 文件（裁 `/extra/ /test/ /docs/ /examples/ /tinygrad/runtime/autogen/` 后）。

## 全链状态（2026-11-18 收官，compiler 集群首个完整仓）

| 阶段 | 状态 | 产出 |
|---|---|---|
| prepare | ✅ | 原始 86 批 → .understandignore 裁剪后重扫 **8 批 / 148 文件** |
| 批分析（8 批） | ✅ | 8/8；AST 重扫补 scanner 漏边（b1 20 / b2 37 / b3 46 条…），autogen 引用 32 条不发边防悬空 |
| merge | ✅ | **802 节点 / 1902 边**（function 343 · class 311 · file 138 · config 6 · document 4） |
| layers / tour | ✅ | **13 层**（148/148 file 节点全覆盖）/ **15 步 tour**（93 锚全存在） |
| finalize | ✅ | `knowledge-graph.json` 802n/1902e/13L/15T，validator **0 issues 0 warnings**，fingerprints 148 文件 @ 8e4d972b |
| ONBOARDING | ✅ | `onboarding/ONBOARDING.md`（6546 字符不计空格，8 节，38 锚） |
| explain | ✅ | `explain/` **12 篇**（7352-8533 字节/篇，锚 32-90/篇，全界内验证） |
| DeepWiki | ✅ | `deepwiki/` 55 页 TRUE_100 |

图谱本体：仓内 `/usr-data/data2/repos/compiler-projects/tinygrad_tinygrad/.understand-anything/knowledge-graph.json`
（`--keep-intermediate` 保留了 8 批批产物供追溯；scan-result.json 在 intermediate/）。

## 13 层地图（自底向上读）

| 层 | 名称 | 节点 | 一句话 |
|---|---|---|---|
| L11 | 零依赖共享基础 | 2 | `helpers.py` 明言禁止 import tinygrad 其他模块；~50 个 ContextVar 全局开关 |
| L08 | 设备抽象与包门面 | 3 | `Device` 按名惰性打开 `runtime/ops_*`；Buffer/Allocator/Compiled 对象模型 |
| L03 | Tensor DSL 与算子 mixin 族 | 11 | `tensor.py` + `mixin/` 七层塔；`@function` 把 Python 函数追踪为 CALL 节点 |
| L02 | 神经网络层库 | 6 | PyTorch 兼容层 + fused 优化器族（SGD/AdamW/Muon/LARS/LAMB） |
| L04 | 调度与执行引擎 | 4 | `realize.lower_and_compile`、TinyJit 按调用次数三态切换 |
| L05 | UOp 中间表示 | 11 | `uop/ops.py` 全仓扇入之王；UPat 模式语言 + PatternMatcher |
| L06 | 图变换与 codegen | 22 | decomp 三件套 → late → linearizer → 寄存器分配/BEAM |
| L07 | 目标渲染器 | 13 | `CStyleLanguage` 基类派生 Clang/OpenCL/Metal/CUDA；另有 LLVM IR/PTX/WGSL/NIR 与手写机器码的 x86 渲染器 |
| L10 | 运行时支撑基座 | 25 | ctypes/ELF loader 重定位、TLSF 裸金属内存、HCQ v2 命令队列基座 |
| L09 | 运行时设备后端 | 17 | 每设备一文件：`ops_nv`（RM/GPFifo 直驱 838 行）、`ops_amd`、CUDA/HIP/…
| L12 | 可视化与剖析 | 8 | `python -m tinygrad.viz.serve`：重写步骤树 / UOp DAG / profiler 时间线 |
| L01 | LLM 推理应用栈 | 12 | `llm/model.py` 用 `TransformerConfig` 表达 MLA/KDA/DSA/HyperConnection 全变体 |
| L13 | 工程规范与辅助 | 14 | ruff/mypy/pre-commit/pylint 配置、mkdocs、AGENTS.md、tinyspec |

## explain 索引（六节结构，每篇锚均源码核实）

| 篇 | 主题 |
|---|---|
| 01 | Tensor DSL：七层 mixin 塔与双塔结构（UOp/UPat 都混入 RandMixin） |
| 02 | 调度与执行引擎：从 realize 到命令缓冲 |
| 03 | UOp IR：单节点方言、同文件重写引擎与形式规范 |
| 04 | codegen：pattern 路由表流水线、线性化与寄存器分配 |
| 05 | Renderer：Compiler 基座、CStyle 家族与六路渲染器矩阵 |
| 06 | Runtime：ops_* 后端、HCQ 命令队列与 am/nv 裸金属栈 |
| 07 | Device/Allocator：设备对象模型与 ops_disk 磁盘趣例 |
| 08 | HCQ 命令队列协议：hcq2.py 基座与 NV/QCOM 实现 |
| 09 | 裸金属栈：userspace 直驱、自研 ELF loader、PCI 基座与 comgr3 重绑 |
| 10 | tinygrad/llm：原生推理栈——TransformerConfig 全变体表达与 GGUF 直读 |
| 11 | nn 层库与 optim 训练算子：薄层之道与优化器特例树 |
| 12 | viz 工具链与工程收尾：离线前端、双剖析链、tinyspec 与零依赖 |

## 关键勘误（外层资料 / 批回执 / ONBOARDING 初版 vs 源码实证）

1. **"UOp 四元组"口径错误（ONBOARDING 初版，explain 层自纠）**：`UOp`（`ops.py:232`，`@dataclass(eq=False, slots=True)`）本体只有三字段 `op/src/arg`，tag 字段在当前 commit 不存在；真正的四元组是 `ucache` 的缓存键。**图谱 L05 摘要仍残留"UOp 四元组节点"字样**，以 `explain/03-uop-ir.md` 为准。
2. **UPat 与 UOp 同为 RandMixin 后代**（"双塔"第三成员，`ops.py:1427`）；hash-consing 靠 `UOpMetaClass`（`:185`）+ `ucache` 的 weakref 字典。
3. **手写/生成比例悬殊**：27.2 万行 Python 中 23.7 万行在 `runtime/autogen/`（87% 生成代码）——统计、检索、图谱都须先排除 autogen；本图谱即裁掉 autogen 后 148 文件。
4. **`uop/__init__.py` vs `uop/ops.py` 易混**：操作码词表在前者、重写引擎在后者。
5. **`ops_python.py` 是 IR 语义的"活定义"**：拿不准 UOp 语义时比文档权威。
6. **mkdocs palette 死配置**：`mkdocs.yml:93` 第一段 `palette:` 被 `:97` 起的第二段按 YAML 后键覆盖——前段从不生效。
7. **llm 对 viz 的隐式资源依赖**：`llm/chat.html` 从 `./assets/cdn.jsdelivr.net/...` 加载 markdown-it，镜像实际在 `viz/assets/`，靠 `llm/serve.py:5` 复用 viz Handler、`:113` 借 viz assets 路由（`viz/serve.py:705`）才命中；单抽 llm 子包会破。
8. **comma.ai lint 血统**：`indent-width=2`、`line-length=150`、`[tool.ruff.format] exclude=["*"]`（只查不改）+ 极小规则集。
9. **`cli.py` models 实数 18 条直链**（非批回执初报的 19）。
10. **`ops_disk.py` 是 `pm_encode` "类属性即插件总线"的第三类用户**（另两类见 explain 04/07）。
11. **nn 层库里唯一的手写 kernel**：`nn/__init__.py:305-363` 的 `_embedding_bwd`（Embedding 反向 scatter-add，纯张量展开会按词表大小爆炸，故下沉到 UOp 层手写）。
12. **双向循环依赖**：渲染器层两处（其一 = codegen ↔ renderer，`codegen/__init__.py:12` ↔ `renderer/llvmir.py:5`；cstyle 家族用方法体内延迟 import 解环）+ runtime ↔ engine（`hcq2.py` 反向 import `realize.lower_and_compile`）。

## 流水线一图

```
Tensor 表达式（tensor.py + mixin 七层塔）
   │  惰性建图
   ▼
UOp 图（uop/ops.py：Ops 词表 + PatternMatcher 重写引擎；tinyspec 形式规范）
   │  decomp 三件套 → late → codegen/__init__.py:278 表序 → linearizer → 寄存器分配/BEAM
   ▼
线性 UIR ──▶ Renderer（CStyleLanguage → Clang/OpenCL/Metal/PTX/LLVMIR/x86）──▶ 设备代码
   │                                                              │
   │                                              runtime/ops_*（CUDA/HIP/NV 直驱/AMD 直驱…）
   ▼                                                              ▼
Device[ "CUDA" ].buffer / Allocator（TLSF、HCQ v2 命令队列、自研 ELF loader）──▶ 执行
   ▲
   │ 最大客户
tinygrad/llm（model.py TransformerConfig 全变体 / gguf.py / serve.py）
```

## 关联单元

- 组级索引：`讲透AICompiler/README.md`（171 仓状态表 + understand 进度节）
- 相邻项目（已有图谱/DeepWiki）：讲透Triton、讲透vLLM、讲透TVM、讲透SGLang（均在讲透宇宙分区）
- onboarding 工人落款 2026-11-17；本 README 由主线会话 2026-11-23 按盘上产物补记。
