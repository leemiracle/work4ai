# 08 · dtensor MLIR pass 线：表驱动 43 pass 与五处文件名错位

## 角色定位

上一篇讲展开器"细胞"，本篇讲把它们串成器官的 **pass 流水线**。DTensor 的编译全程在一个 MLIR module 上完成：`tensorflow/dtensor/mlir/Passes.td`（507 行）用 TableGen 声明全部 **43 个 pass**（现场 `grep -c '^def '` 计数），`dtensor_mlir_passes.cc`（417 行）的 `CreateDTensorMLIRPass`（dtensor_mlir_passes.cc:117）按序挂载，现场统计管线体内 `addPass/addNestedPass` 调用共 **75 处**——含大量借来的通用 pass（SCCP/Canonicalizer/Inliner/CSE）。这条线是"TF 图进、SPMD 图出"的工厂总装车间。

## 内部结构

**表驱动内核**：BUILD 里 `gentbl_cc_library(name = "dtensor_passes_inc_gen")` 以 `td_file = "Passes.td"`（BUILD:65）、`-gen-pass-decls -name=DTensor`（BUILD:60-62）生成 `dtensor_passes.h.inc`。每个 pass 的 td 条目三要素：助记名（`Pass<"dtensor-layout-propagation-v2">`，Passes.td:150）、summary、constructor 字符串（如 Passes.td:151 的 `CreateDTensorLayoutPropagationPassV2()`）。`.h.inc` 被 `create_dtensor_mlir_passes.h:164` 兜底 include，也被各实现文件分别 include（constant_folding.cc:35、cluster_function_conversion.cc:53、utils/collective_lowering.cc:82、utils/update_tpu_metadata.cc:57 等）——`impl::DTensorXxxBase<...>` 模板基类就来自这里。方言侧另有 `ir/tf_dtensor.td`（BUILD:43）生成 `tf_dtensor_dialect` 目标的 op 定义（BUILD:69-71）。

**主管线七段式**（按 dtensor_mlir_passes.cc 源序）：①净化段 :120-134——executor 图剪枝、executor→functional 方言转换、shape 推断；②mesh 段 :169-185——`CreateDTensorOpToDeviceClusterPass` 聚簇（:176）+ `CreateDTensorMeshPropagationPass`（:177）+ VarHandleOp 钉回默认设备（:184）；③控制流段 :188-192——`CreateDTensorDecomposeControlflowPass()`（:188）克隆控制流，`CreateDTensorHandleCrossClusterDependencies`（:192）把跨 mesh 传输规范成 DTensorLayout op 并降成 send/recv；④布局+SPMD 段 :211-225——V2 布局传播（:211）紧接 `CreateDTensorSPMDExpansion()`（:215），随后稀疏展开（:225）与 CSE（:230）；⑤集合通信优化段 :234-262——AllGather 降低（:234）、ReduceScatter 融合（`!DoNotFuseReduceScatter()` 门控，:237）、AllReduce+Add 重排、混合精度升型（`EnableMixedPrecisionReduce()` 环境变量门控，:260，函数体在 dtensor_utils.cc:85-89）；⑥TF2XLA 段 :295-399——TPU 集群整形（:319）、`CreateDTensorSetHloShardingPass(/*check_layout_use_xla_spmd=*/true)`（:338）分流 XLA SPMD、TPURewrite、multi-device 展开（:397）；⑦回程段 :400-415——functional→executor 回转（:400）+ BreakUpIslands，导出 GraphDef。

**五处文件名错位**（现场逐 pass 对账 43/43 全量核实，错位清单如下）：

1. **dtensor-decompose-controlflow 实在 merge_clusters.cc**——struct `DTensorDecomposeControlflow` 在 merge_clusters.cc:633，工厂 `CreateDTensorDecomposeControlflowPass()` 在 merge_clusters.cc:659，与 `dtensor-merge-clusters` 的工厂（:654）同居一室（文件共 663 行）。按文件名找 pass 实现会扑空。
2. **一个文件装两个 pass**：undo_merge_const_across_mesh.cc 同时住着 `CreateDTensorUndoMergeConstAcrossMesh()`（:63）与 `CreateDTensorElideIdentityBeforeCopyToMesh()`（:68）。
3. **五个 collective lowering 工厂挤在 utils/ 子目录**：`dtensor-all-reduce-lowering`/`reduce-scatter-lowering`/`all-gather-lowering`/`all-scatter-lowering`/`all-to-all-lowering` 的工厂在 `mlir/utils/collective_lowering.cc:1362/1367/1372/1377/1382`（文件 1387 行）——不在 mlir/ 根目录 ls 的视野里。
4. **语义名 ≠ 文件名**：`dtensor-sparse-tensor-to-dense-tensor` 在 handle_sparsetensors.cc:262；`dtensor-infer-shapes-for-restorev2-op` 在 restore_shape_inference.cc:208；`dtensor-mixed-precision-reduce` 在 dtensor_mixed_precision_reduce.cc:166。
5. **命名前缀失守**：`dtensor-function-renaming` 的工厂叫 `CreateFunctionRenamingPass`（function_renaming.cc:71，无 DTensor 前缀）；`dtensor-layout-propagation-v2` 的实现类叫 `DLayoutPropagationPassV2`（layout_propagation_v2.cc:1420-1421，D 缩写），工厂在 :1622。

另有一处**助记名手误**：`Pass<"dtensor-handle_cross_cluster_dependences">`（Passes.td:134）——下划线混进连字符串，还把 dependencies 拼成 dependences。命令行引用该 pass 时必须原样照抄。

## 外部连接

- **独立调优工具**：`mlir/tests/dtensor_mlir_opt_main.cc` 是 mlir-opt 形态的 main，注册全方言后调 `tensorflow::dtensor::registerDTensorPasses()`（dtensor_mlir_opt_main.cc:32）。这个函数在源码树里**零定义**——它由 `-gen-pass-decls` 生成的 `dtensor_passes.h.inc` 以 inline 形式发出，grep 仓库找不到属正常。
- **上游入口**：C++ 侧 `cc/dtensor_graph_to_mlir_pass.{h,cc}` 把 GraphDef 转 MLIR module 后调本管线；Python 侧 dtensor API（`dtensor/python/`）最终都汇到这条链。
- **测试基座**：`mlir/tests/` 下每个 pass 有同名 `.mlir` 文件（spmd_expansion.mlir 等），配合 opt main 做 file-check 式回归。
- 与第 7 篇的接缝：管线 :215 挂的 SPMDExpansion pass 内部 walk 时查的正是 spmd_expanders.cc 那张 273 条注册表。

## 数据流

一次 `dtensor.run` 的 IR 旅程：GraphDef import（带 `_layout`/`_mesh` 属性）→ 净化段统一到 functional 形态并补全 shape → mesh 段把同 mesh op 包进 `tf_device.cluster`，VarHandleOp 被钉回默认设备（`CreateDTensorDesignateResourceHandleMesh`，管线 :180）→ 控制流克隆保证每个 mesh 分支独立 → 布局传播 V2 以 DTensorLayout op 为载体做不动点合并 → SPMD 展开逐 op 改写并拔掉所有 DTensorLayout op（spmd_expansion.cc:392）→ 集合通信优化把逻辑 AllReduce 降成物理 CollectiveOp 并做算术重排 → XLA 段给 TPU 集群盖 sharding/编译属性 → 回程段重新岛化导出。全程 VLOG/打印被 `kDoNotLog` 模块属性约束（dtensor_mlir_passes.cc:76 的 printAfterIfEnabled 覆写），大 pass 的 dump 还被显式跳过防日志爆炸（:65-68 注释指向 b/284312504）。

## 设计决策

- **为什么表驱动**：43 个 pass 的注册/依赖方言/命令行解析全是模板代码，ODS 一行 `def` 顶手写 80 行；代价是**阅读链路被劈成三处**——Passes.td 看名字、create_dtensor_mlir_passes.h 看签名、各 .cc 看实现，且第三处与第一处无命名约束（五处错位因此滋生）。
- **错位是演化痕迹**：decompose-controlflow 当年大概率与 merge-clusters 同属"簇手术"逻辑一起开发；五个 lowering 工厂同文件是因为共享 `collective_lowering.cc` 里 1300 行的公共下降基建。
- **顺序即契约**：管线里大量注释解释"为什么必须在 X 之后"（如 :253 说明 ReduceScatter 融合须在 AllReduce 优化前、:343-346 说明 Relayout 降 Identity 不能太早否则 canonicalizer 会造出 DTensorLayout 链）。改动插入位置前先读邻接注释，这是本模块的隐藏 API 文档。
- `registerDTensorPasses` 只在生成头里 inline 定义——刻意让测试工具与正式管线共用同一份 ODS 真相源，避免手写注册漂移。

## 新人提示

排生图问题时用 `mlir/tests/dtensor_mlir_opt_main` 可单跑任意 pass 做差分。检索某 pass 实现的正确姿势：先 grep Passes.td 拿 constructor 字符串，再全仓 grep 该函数名的**定义**（`^CreateXxx` 或带返回类型前缀），**不要**按 `pass 名.cc` 找文件——本篇五处错位会让你至少扑空三次。布局相关的疑难先读 layout_propagation_v2.cc 头部注释与 :1420 起的 pass struct，再看 spmd_expansion.cc 的 walk 驱动，最后才轮到具体展开器。
