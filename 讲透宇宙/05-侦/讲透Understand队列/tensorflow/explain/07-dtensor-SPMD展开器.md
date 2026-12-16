# 07 · dtensor SPMD 展开器：46 个头文件、273 条注册与一个不存在的 v1 pass

## 角色定位

DTensor 是 TF 的"逻辑张量/物理切分"分离层：用户在 Mesh 上声明 Layout，编译器把全局视角的图改写成每设备本地视角的 SPMD 图。这条改写的核心引擎不在 `dtensor/cc` 的运行时，而在 `tensorflow/dtensor/mlir/` 的 **SPMD 展开器族**——46 个 `*_spmd_expander.h` 头文件（现场 `find tensorflow/dtensor/mlir/expansions -name '*expander*.h' | wc -l`），由 `spmd_expanders.cc`（554 行）集中注册。任务简报里"22 派生族"的口径经现场复核不成立：expansions 目录 46 头文件共 **68 个类声明**直接继承 `SPMDExpanderBase`（`grep -rh 'public SPMDExpanderBase'` 计数），另有 2 个类（`ResourceGatherSPMDExpander`/`GatherV2SPMDExpander`）经中间层 `GatherCommonSPMDExpander` 间接挂到基类——按"注册表中出现的展开器类名"去重恰为 **46 个族**，与头文件一一对应。本篇按实测口径叙述。

## 内部结构

**三层骨架**：

1. **抽象基类** `SPMDExpanderBase`（spmd_expander.h:39）。两个职责捆在一起：`ExpandOp` 纯虚函数做 SPMD 改写（spmd_expander.h:46），`ComputeLayoutForward/Backward` 四个重载做布局双向传播（spmd_expander.h:81-107）——注释写明合并算法要求 Forward 不准看当前输出布局（spmd_expander.h:64-66），这是整个布局求解不动点迭代的契约。便捷入口 `ExpandOpAndSetLayout`（spmd_expander.h:119）= 展开 + 把原 op 算出的布局设回新 op。
2. **注册表** `SPMDExpanderRegistry`（spmd_expander.h:131）。`absl::flat_hash_map<std::string, std::unique_ptr<SPMDExpanderBase>> op_to_propagate_fn_map_`（spmd_expander.h:158-159）以 MLIR op 全名（带 `tf.` 前缀）为键；查询走 `GetPropagateFnForFullOpName`（spmd_expander.h:150），注册走 `RegisterPropagateFn`（spmd_expander.h:154）。注册机制是静态初始化器：`REGISTER_SPMD` 宏（spmd_expander.h:162-168）展开成 `static InitOnStartupMarker` 逗号表达式，进程启动时把 `std::make_unique<prop>(__VA_ARGS__)` 灌进全局注册表——所以注册只有一次、运行期零锁。自定义非 MLIR op 用 `REGISTER_SPMD_BY_OP_NAME`（spmd_expander.h:173-178）按字符串名注册。
3. **注册总表** spmd_expanders.cc。现场口径：文件内 `REGISTER_SPMD` 出现 **280 处**（`grep -c 'REGISTER_SPMD'`），其中 **7 处是注释掉的死注册**（`grep -c '^// REGISTER_SPMD'`，如 spmd_expanders.cc:199 的 `// REGISTER_SPMD(TridiagonalSolve, ...)`——被注释说明 Cholesky 旁的 TridiagonalSolve 曾支持过），**活跃注册 273 条**。分布极度长尾：`ElementwiseSPMDExpander` 一家占 **123 条**（现场 `uniq -c` 计数），次为 FFT 12、Reduce 10、Resource 8、Conv 6；其余 40 个族多则 3 条少则 1 条。宏还支持第四可变参：`REGISTER_SPMD(AvgPool, TF::AvgPoolOp, DataparallelSPMDExpander, /*unary_layout_spec=*/true)` 这类（spmd_expanders.cc:431）。派发入口 `RunSPMDExpansion`（spmd_expander.cc:300）：查表命中就 `expander->ExpandOpAndSetLayout`（spmd_expander.cc:304），查不到只 `VLOG(1)` 记一句然后原样返回（spmd_expander.cc:305-307）——未注册 op 静默通过，错误留到布局校验阶段才爆。

## 外部连接

- **上游消费者**是 `dtensor-spmd-expansion` pass：`DTensorSPMDExpansion` 结构体（spmd_expansion.cc:382）在 `runOnOperation` 里 `ConductSPMDExpansion(module)` 后调 `RemoveDTensorLayoutOps` 清掉布局注解 op（spmd_expansion.cc:392-394）。工厂 `CreateDTensorSPMDExpansion` 在 spmd_expansion.cc:401，被主管线在 dtensor_mlir_passes.cc:215 挂载，紧跟 `CreateDTensorLayoutPropagationPassV2()`（dtensor_mlir_passes.cc:211）。
- **幽灵 v1 flag**：全仓 grep `dtensor-layout-propagation`（不带 -v2 后缀）**零命中**——OSS 树里只存在 `Pass<"dtensor-layout-propagation-v2">`（Passes.td:150）。若在旧文档/issue 里看到 `-dtensor-layout-propagation`，那是 Google 内部 v1 算法的 pass 名，开源侧从未落地；v1 的遗迹只剩环境变量 `DTENSOR_LAYOUT_PROPAGATION_MAX_STEPS`（`LayoutPropagationMaxSteps` 在 dtensor_utils.cc:72 起，getenv 于 :73，默认返回 500 于 :75）这个防不动点死循环的保险丝。
- **XLA SPMD 分流**：`cc/xla_spmd/` 目录只有一个文件对 `layout_to_xla_sharding.{h,cc}`——DTensor 自研展开器之外的第二条路是把 Layout 翻成 XLA sharding attribute 交给编译器，入口在管线 TF2XLA 段：`CreateDTensorSetHloShardingPass(/*check_layout_use_xla_spmd=*/true)`（dtensor_mlir_passes.cc:338-339）。
- 稀疏支线 `mlir/sparse_expansions/` 另有 3 个头（dynamic_enqueue/matmul）+ 公共基 `sparse_expander.h`，服务 `tf.SparseTensor` 的三组件表示。

## 数据流

op-by-op 模式下一次展开的完整路径：Python `dtensor.run` → C++ `dtensor_device_util.cc` 把带 `kLayoutAttr`/`kMeshAttr`（dtensor_device_util.cc:836-837）的图 export 成 MLIR → 主管线先跑 mesh/layout 传播给每个 op 盖上布局章 → `dtensor-spmd-expansion` walk 全图（spmd_expansion.cc:371 的 `module.walk`），逐 op 查注册表 → 命中的展开器 `ExpandOpAndSetLayout`：按目标 layout 插 `DTensorLayout`（Relayout）op、按需生成 AllReduce/AllGather 集合通信、改写输出 shape 为本地 shard shape → `UpdateReturnValueShapes` 修正 terminator（spmd_expansion.cc:363）→ 事后 CSE 合并复制出来的 Const（dtensor_mlir_passes.cc:227 注释明说布局传播期曾复制 Const 便于分析）。小常量在图构建期就被折进 Const 节点而非参数传入，注释直言这是"provides more information to the SPMD and layout propagation passes"（dtensor_device_util.cc:851）。

## 设计决策

- **一 op 一类而非一大 switch**：273 条注册对应 46 个族，长尾族各管一个语义难点（Einsum 的收缩轴切分、StridedSlice 的掩码推理、Resource 的变量聚合）。代价是**注册表不可逆**——静态初始化后无法卸载单条，测试只能全进程共享。
- **Expand 与 LayoutPropagate 同居一个基类**是有意的：改写逻辑与布局推导必须对每个 op 语义保持一致理解，拆开两套类图必然漂移。`ComputeLayoutBackward` 基类默认 `UnimplementedError`（spmd_expander.cc:279），逼子类按需实现——123 个 elementwise op 共享一套前向复制/反向全 reduce 的推导，这就是长尾压平的手法。
- **未注册 op 静默放行**（spmd_expander.cc:305-307）是双刃剑：容错强，但错误布局会延迟到运行期数据 shape 对不上才暴露；调试时先开 `DTENSOR_LOG_OP_BY_OP`（dtensor_utils.cc:62）圈定 op。
- v1 → v2 换代的动机写在管线上方注释：V2 把布局显式表达为 `DTensorLayout` op，"Canonicalize and Inliner passes will not lose layout information"（dtensor_mlir_passes.cc:130-131）——v1 用属性携带布局，一旦通用优化 pass 重写 op 属性就丢信息，这是用 IR 结构换正确性的教科书案例。

## 新人提示

找某 op 的切分实现，路径是 `spmd_expanders.cc` 里 grep `REGISTER_SPMD(<OpName>` 找到第三列的类名，再跳 `expansions/` 对应头——文件名与类名严格对应（`matmul_spmd_expander.h` ⇄ `MatMulSPMDExpander`）。读 `matmul_spmd_expander.cc`（在 mlir/ 根不在 expansions/）+ `einsum` 系是理解收缩类切分的最短路径；`conv_spmd_expander.cc` 则是"内存布局与切分互锁"的难点样本。两个易踩坑：① 273 vs 280——引用注册数必须说明是否含 7 条注释死注册；② 别给 `-dtensor-layout-propagation` 写流水线配置，OSS 里这个 flag 不存在，只有 `-v2`。
