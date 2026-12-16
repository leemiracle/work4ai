# 02 · candle-core/src/device.rs + backend.rs —— 设备路由中枢与后端契约

## ① 角色定位

这对组合是 candle"单代码树、三后端"的机制核心。`Device` 枚举（device.rs:16-20）只有三个变体 Cpu/Cuda/Metal——没有 ROCm、没有 WebGPU，这是刻意的小口径；`backend.rs` 则用两个 trait（`BackendStorage` :6-139、`BackendDevice` :141-174）定义"一个后端必须会什么"。Tensor 层的一切运算最终都经 `Storage` 枚举（storage.rs:12-16，同样三变体）路由到实现了这两个 trait 的具体后端。图谱 L03 层，tour 步 4。理解它们就理解了 candle 为什么能在不装 CUDA 工具链的机器上照常编译——dummy 后端占位（dummy_cuda_backend.rs:1 注释明言"Cuda support has not been compiled in"）。

## ② 内部结构

**device.rs（518 行）三段**：

1. **DeviceLocation 枚举（:8-12）**：物理设备身份（Cpu/Cuda{gpu_id}/Metal{gpu_id}）——注释强调"多个 Device 可对应同一 location"，为 CUDA 多 stream 留了语义空间。
2. **NdArray trait 及其 11 个 impl（:22-234）**：把 Rust 原生嵌套数组（标量、`&[S;N]`、`&[S]`、2/3/4 维数组、Vec 直到 `Vec<Vec<Vec<Vec<S>>>>`）统一成"能报 shape、能转 CpuStorage"的抽象——这是 `Tensor::new(&[[1.,2.],[3.,4.]])` 语法糖的底层。每个高维 impl 都是"逐层展平+等长校验"（如 :116-135 对 Vec<&[S]> 逐行验长度，不等长即 bail）。
3. **Device 的 impl 块（:236-518）**：构造（new_cuda:237/new_metal:258/cuda_if_available:339）、判定（same_device:294/location:303/is_cuda:315/supports_bf16:323）、以及一批 `pub(crate)` 工厂方法（zeros:431/alloc_uninit:448/storage_from_slice:465/storage_owned:495）——每个都是对三变体的 match 三臂转发。

**backend.rs（174 行）双 trait**：`BackendStorage` 定义数据运算（affine/powf/unary_impl:30/binary_impl:32/conv1d-2d:36-66/matmul:115-121/gather/scatter_set/copy2d:127 等 30 余方法）；`BackendDevice` 定义内存生命周期（zeros_impl:151/alloc_uninit:157/storage_from_cpu_storage:161/rand_uniform:165/set_seed:169/synchronize:173）。签名里 Layout 与设备指针分离贯穿始终——视图运算不进后端，后端只认"数据+布局"。

## ③ 外部连接（图谱查证）

device.rs 出边 18 条：类节点 Device/DeviceLocation/NdArray 三件套 + 函数节点 9 个（zeros/alloc_uninit/storage 等），文件依赖指向 backend.rs、cpu_backend/mod.rs、lib.rs。backend.rs 出边仅 4 条（两 trait + lib.rs + op.rs），但**入边 21 条**——cuda_backend、metal_backend、cpu_backend、storage.rs、quantized/{mod,cuda,metal,fast_mmq,fast_mmvq}.rs、sort.rs、dtype.rs 全部指向它，甚至跨 crate（candle-nn benches、custom_op 测试、custom-ops 示例）。入边远大于出边，典型的"契约层"形状：被实现，不被依赖。

## ④ 数据流：算子从 Tensor 到 kernel 的路由

以 VarBuilder 加载一个 GPU 权重为例：

1. safetensors 读出 CPU 字节 → `Device::storage_owned`（device.rs:522）→ match 到 Cuda 臂：先 `to_cpu_storage_owned` 再 `device.storage_from_cpu_storage_owned` 上卡。
2. 前向里 `tensor.matmul` → `Tensor::storage()` 拿 `Storage::Cuda` → storage.rs 按 enum 分派到 `CudaStorage::matmul`（backend.rs:115 契约的实现）→ cuBLAS/PTX kernel。
3. 计算完 `device.synchronize()`（:511）阻塞等卡——backend.rs:172-173 注释明确定义语义"block until all operations completed"。
4. 回读时 `to_cpu_storage`（backend.rs:16，注释自省"maybe should return Cow"——CPU 情形下当前有拷贝）。

CustomOp 路线同样绕经这里：ops.rs 的七个算子按设备选 `cuda_fwd`/`metal_fwd`，拿到的就是 BackendDevice::type Storage。设备不匹配的错误在 Tensor 层就被 `same_device`（:305-314，跨类型直接 false）拦下。

## ⑤ 设计决策（Rust 惯用法权衡）

**枚举分发 vs trait object**：PyTorch 用虚表分发设备，candle 用 `enum Device` + match——分支可预测、无动态派发开销，且模式匹配强制穷尽（加新后端编译器会点名所有漏改的 match）。代价是每加一个后端要动 device.rs 的十几处 match 三臂——本文件 :465-536 的 zeros/alloc_uninit/storage_from_slice/storage/storage_owned 五个方法结构完全相同，就是"穷尽性税"的具象。

**关联类型而非泛型参数**：`BackendStorage::type Device: BackendDevice`（backend.rs:7）双向绑死 Storage↔Device 一一对应，编译期防错配，但杜绝了"混合后端 Storage"的可能。

**dummy 后端编译闸**：feature 关闭时 CudaDevice 退化为空 struct（dummy_cuda_backend.rs:19-22），所有方法返回 `Error::NotCompiledWithCudaSupport` 或 `unimplemented!`（:30-33 的 fail! 宏）——API 面不变、二进制照编，运行时才报错。这比条件编译整段代码可控得多。

**with_context 的线程池预热**（device.rs:267-279）：CPU 臂在跑 f 前安装 candle 私有 rayon 池，注释自述"keeping worker threads warm across many short parallel sections"——针对模型前向大量细粒度并行段的唤醒延迟优化，GPU 臂是 noop。

**supports_bf16 的诚实口径**（:323-335）：CPU 直接 false，bf16_default_to_f32 给出降级链——不假装支持，配对 helper 帮调用方选 dtype。

## ⑥ 新人提示

- **坑：same_device 不是 eq**。两个 Cuda 变体要比内部 gpu_id/上下文，`Device::Cuda(a) == Device::Cuda(b)` 语义全靠 :297 的 `lhs.same_device(rhs)`；跨 Metal/Cuda 恒 false，别指望错误信息友好——tensor.rs 的 to_device 对未实现组合直接 bail "not implemented yet"。
- **坑：NdArray 只到 4 维**。`Vec<Vec<Vec<Vec<S>>>>`（:196）是上限，5 维嵌套数组请走 from_vec+reshape。
- **坑：alloc_uninit 是 unsafe**（backend.rs:153-157 注释），Tensor::empty 的 UB 风险由调用方背；新手优先 zeros。
- 入口读法：device.rs:14-20（枚举）→ backend.rs 全文（174 行一次读完，它就是后端 API 清单）→ 再看 cuda_backend/device.rs 怎么实现这份契约。
- 勘误口径：图谱写 backend trait 是"路由中枢"准确，但路由的执行点在 storage.rs 的 enum 分派；backend.rs 本身只是契约，不含任何逻辑——找 bug 别从这文件开始。
