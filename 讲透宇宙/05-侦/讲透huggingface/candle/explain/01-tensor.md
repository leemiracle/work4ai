# 01 · candle-core/src/tensor.rs —— 中心抽象 Tensor 的全部家当

## ① 角色定位

tensor.rs（实测 3152 行，ONBOARDING 已纠正"近万行"的图谱口径）是整个 candle 的心脏：全仓唯一一处定义 `Tensor` 类型的地方。candle 没有 Python 那种"张量对象 + C++ 后端对象"的双层世界，`Tensor` 一个 struct 就同时承担了值语义（shape/dtype/layout 三元组）、计算图节点（op 记录）与自动求导入口（is_variable）三种角色。上层 candle-nn 的所有层、candle-transformers 的 200 个模型、pyo3 绑定，最终都落到这里的 API 上。它位于图谱 L02 层（Tensor 与 CPU），tour 步 2 的头号节点，38 条出边指向 shape.rs/op.rs/storage.rs/backend.rs 等地基文件——是图谱中入度出度都最高的文件之一。

## ② 内部结构

文件骨架分四段：

**私有内核 `Tensor_`（:25-45）**：五个字段——`id: TensorId`（全局原子计数器生成的唯一标识，:14-23，`AtomicUsize` 从 1 起自增）、`storage: Arc<RwLock<Storage>>`（:39）、`layout: Layout`（shape+stride+offset 视图）、`op: BackpropOp`（反传标签）、`is_variable: bool`（:42）。公开的 `Tensor(Arc<Tensor_>)`（:70）只是 Arc 包装，Clone 即引用计数加一（:53-55 注释明说"构建 op 图时克隆必须廉价"），并通过 `Deref`（:72-78）把 Tensor_ 的方法透出来。

**四大宏消除样板（:80-158）**：`unary_op!`/`binary_op!`/`binary_op_scalar!`/`broadcast_binary_op!` 四个宏把"查形状→调 storage 层实现→打 BackpropOp 标签→from_storage 组装"的重复流程压成一行。注意 `binary_op_scalar!`（:114）对标量走"to_dtype→to_device→broadcast_as"三步先物化成张量再算——标量与张量的统一是在这里做的，不在 kernel 层。

**构造函数群（:181-576）**：ones/zeros/empty/rand/randn/full/arange/from_vec/from_slice 全家桶，内部统一走 `from_storage`（:161-179）收口。`empty_impl` 是 `unsafe fn`（:277）——未初始化内存直出，安全责任交给调用方。

**运算与视图 API（:577 之后约 2400 行）**：same_shape_binary_op（:577）形状闸门、reduce_impl（:943）归约分派、matmul（:1499）、embedding（:1626）、to_vec1/to_vec2（:1958/:1983）回读、narrow（:882）/reshape（:2551）/transpose（:2293）/contiguous（:2494）视图族，以及 apply/storage 访问器（:2751-2780）。

## ③ 外部连接（图谱查证）

图谱出边 38 条：类节点 Tensor/Tensor_/TensorId 三件套，函数节点 28 个（from_storage、matmul、broadcast_matmul、embedding、where_cond、cumsum、to_device、contiguous 等）；文件级依赖指向 backend.rs、op.rs、scalar.rs、shape.rs、storage.rs、lib.rs 六个地基。入边 3 条：lib.rs（模块声明）、custom_op.rs（CustomOp 前向的宿主类型）、safetensors.rs（反序列化终点产出 Tensor）。这个边集印证了 tensor.rs 是"汇聚点"而非"分发点"——它 import 地基，被所有人 import。

## ④ 数据流：一次 matmul 的生命周期

以 `a.matmul(&b)`（:1499）为例：

1. **形状校验**（:1501-1521）：rank≥2、尾二维满足 `[m,k]×[k,n]`、batch 维乘积相等，任一不符即 `Error::ShapeMismatchBinaryOp` 带 backtrace（`.bt()`）；`c_shape` 与 batching 在 :1519-1521 定型。
2. **空张量快路径**（:1531-1545）：输出元素数为 0 时跳过计算直接 zeros——还顺手做 same_device/same_dtype 检查，错误不静默。
3. **真计算**：`self.storage().matmul(...)`（:1555）——`storage()`（:2762）拿的是 `read_recursive` 读锁，随后按 Storage 枚举分派到 Cpu/Cuda/Metal 后端的 matmul 实现（CPU 走 gemm crate 或手写，CUDA 走 cuBLAS/自定义 kernel）。
4. **打标签**：`BackpropOp::new2(self, rhs, Op::Matmul)`（:1563）——不存数据只存枚举引用，反向传播时 backprop.rs 按标签静态查梯度公式。
5. **from_storage 组装**（:161）新 Tensor，dtype/device 从 storage 反推（:167-168），杜绝三元组不一致。

设备迁移走 `to_device`（:2396）：match 六臂覆盖 Cpu↔Cuda/Metal 全组合（:2408-2422），同设备时浅拷返回（:2398）；值得注意的是 layout 原样带走——跨设备也不强制 contiguous。

## ⑤ 设计决策（Rust 惯用法权衡）

**Arc<RwLock<Storage>> 的三选一论证**：:27-38 留下了一段罕见的架构注释——mutex（并发安全但同张量自用两次会死锁）、RefCell（动态借用但失去 Send/Sync）、裸 UnsafeCell（最快但并发 UB）。最终选 RwLock：读多写少场景 `read_recursive` 允许共享读，写路径只在 in-place op（scatter_set:1700/scatter_add:1739）短暂持锁。代价是每次 storage() 都有锁开销，这是 candle 为"单 Tensor 类型通吃可变/不可变"付出的税。

**无数据 Op 枚举**：BackpropOp 只存 `Op::Matmul` 这类标签（:1563），不是闭包对象——梯度公式在 backprop.rs 静态 match，零堆分配零虚表，代价是加新算子要同时改 op.rs/backprop.rs/后端三处（"枚举税"换"静态分派"）。

**broadcast_matmul 的 lm_head 优化**（:1576-1586）：rhs 为 rank-2 时把 lhs batch 维折叠进行维做单次 2D matmul，避免把整个词表矩阵按 batch 复制——注释自述与 `candle_nn::Linear::forward` 同一技巧，这是"注释即设计文档"的范本。

**storage_key 指纹**（:2796-2805）：用 `Arc` 指针地址判断两张量是否共享同一块分配——给上层数据流分析（如重复计算消除）留的钩子，不需要遍历。

## ⑥ 新人提示

- **坑：RwLock 非重入**。`storage_mut()` 拿写锁期间再调任何会触 storage 的方法（包括打印 debug）会死锁——注释 :27-29 明说 mutex 方案下同张量用两次就会锁死，写 in-place 代码要一次锁内做完。
- **坑：Deref 语义**。`Tensor` deref 到 `Tensor_`，文档里看到的方法可能定义在任一层；IDE 跳转注意。
- **入口读法**：先 :25-70（结构）→ :80-158（宏）→ :1499（matmul）→ :2762-2780（storage 访问器），四段读懂全文件 80%。
- **勘误钉版**：任何资料说 tensor.rs"近万行"都是旧口径，当前工作树 3152 行；`TensorId` 从 1 起而非 0（:20）。
- 找某个 API 先 grep `pub fn`，本文件公开方法约 200 个，是 candle 的"PyTorch 对照表"本体。
