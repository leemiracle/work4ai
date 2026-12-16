# 06 · candle-nn/src/var_builder.rs —— 权重加载的万能适配器（VarBuilder 体系）

## ① 角色定位

var_builder.rs（906 行）定义 candle 的"取权重"抽象。文件头注释（:1-5）一句话定调：变量"要么来自预训练 checkpoint（from_mmaped_safetensors），要么为训练而初始化（from_varmap）"。它的战略价值在于解耦：**模型结构代码只写 `vb.pp("model.layers.0").get((h, h), "weight")?`，不关心权重在磁盘哪个文件、什么格式、是否要切 shard**——同一份 llama.rs 既能吃 HF safetensors 又能吃 npz/pth，量化模型则由旁系 quantized_var_builder.rs 提供平行实现。这是 candle "同一结构跑多格式权重"复用模式的枢纽。图谱 L07 层，tour 步 9；ONBOARDING 第 5 节明确它是数据流第一环。

## ② 内部结构

1. **双层 trait（:50-107）**：泛型 `Backend`（带 `type Hints` 关联类型，可携带初始化提示）与对象安全的 `SimpleBackend`（:69-84，get/get_unchecked/contains_tensor 三方法，Hints 退化为 crate::Init）。`SimpleBackend` 是日常形态，`Backend` 给 VarMap 这类需要Hints 的场景。
2. **VarBuilderArgs 结构（:16-23）**：`Arc<TensorData<B>>`（backend+device+dtype 共享核）+ `path: Vec<String>`（前缀栈，Clone 时只拷路径——`pp()` 派生零成本）+ PhantomData 生命周期。`pub type VarBuilder<'a> = VarBuilderArgs<'a, Box<dyn SimpleBackend>>`（:35-36）是类型别名简化。
3. **路径操作（:124-165）**：prefix/root/set_prefix/push_prefix/pp——`pp` 即 push_prefix 的糖，每次返回新值（不可变风格）。
4. **取值 API（:197-243）**：get_with_hints→get→get_unchecked 阶梯；get_with_hints_dtype（:231-243）是终点：拼全路径后调 backend.get，shape/dtype 转换由各 backend 自理。
5. **七个 SimpleBackend 实现 + 构造器（:267-707）**：Zeros、HashMap tensors、VarMap、NpzTensors（:406）、PthTensors（:439）、MmapedSafetensors（:498）、BufferedSafetensors（:531）、SliceSafetensors（:561）、ShardedSafeTensors（多分片路由，:357 的 SafeTensorWithRouting 配套）。对应构造器 from_zeros/from_tensors/from_varmap（:632）/from_mmaped_safetensors（:649，unsafe）/from_buffered（:662）/from_slice（:671）/from_npz/from_pth（:681）。
6. **Rename 机制（:701-718）**：`rename_f` 用闭包改写张量名——处理 checkpoint 命名差异（:701 doc 示例把 "bar" 映射成 "foo"）， adapter 模式的又一应用。

## ③ 外部连接（图谱查证）

出边 16 条：类 9 个（VarBuilderArgs/TensorData/Backend/SimpleBackend/Zeros/SafeTensorWithRouting/ShardedSafeTensors/Shard/Renamer/Rename）+ 函数 4 个，文件依赖仅 candle-core/src/lib.rs 与 candle-nn/src/lib.rs。入边 2 条：lib.rs 与 candle-examples/examples/llama_multiprocess/model.rs——图谱这里明显低记（实际全部 candle-transformers 模型与 examples 都 import 它，因为模型函数签名统一是 `vb: VarBuilder`），反映了"高频被 use 但静态边采集按声明聚合"的图谱口径，阅读时应按"全仓模型层的公共参数类型"理解其真实入度。

## ④ 数据流：GGUF/HF 权重如何进入前向

标准 HF 路线全链：

1. **入口**：example 里 `unsafe { VarBuilder::from_mmaped_safetensors(&files, dtype, &dev)? }`（:649-659）——MmapedSafetensors::multi 打开多个分片文件（mmap 不读入内存）。
2. **进模型**：`Qwen2ForCausalLM::load(vb, &config)` → 内部 `let vb = vb.pp("model")` → 层循环 `vb.pp("layers").pp(i)` → Linear 构造时 `vb.get((out, in), "weight")`。
3. **命中 get_with_hints_dtype**（:231）：path 栈 join 出 "model.layers.0.self_attn.q_proj.weight" → MmapedSafetensors::get（:498-517）：`load(name, dev)` 按需把该张量字节搬上设备、`to_dtype` 统一精度、shape 不符即 UnexpectedShape 错误（.bt() 带栈）。
4. **多文件分片**：ShardedSafeTensors 预读 index json 建 routing 表（HashMap<张量名, 分片号>），SafeTensorWithRouting::get（:363-385）查表后在对应 SafeTensors 取——HF hub 多文件大模型的关键。
5. **训练路线**：from_varmap（:632-639）→ VarMap 首次遇到路径就按 Init hints 新建张量登记（同一 path 重复取返回同一张量），loss.backward 后 VarMap::save 反向落盘。量化路线不经过本文件：quantized_var_builder.rs 从 GGUF mmap 构造 QTensor 流水线，但 API 形状刻意与 VarBuilder 同构。

## ⑤ 设计决策（Rust 惯用法权衡）

**Arc 共享核 + 值语义路径栈**：TensorData（backend/device/dtype）Arc 共享，`pp()` 只 push 路径返回新值（:150-165）——模型递归下钻时无锁、无借用纠缠、可随意存进 struct。这比"可变 builder"更适合层构造期的树状展开。

**dyn SimpleBackend 而非泛型穿透**：类型别名把 `Box<dyn SimpleBackend>` 固化进 VarBuilder，模型 API 因此不用泛型参数（qwen2.rs 的函数签名干净）；代价是每次 get 虚表一跳——加载期一次性成本，换全仓签名简洁，值。

**unsafe 收缩在 mmap 一处**：from_mmaped_safetensors 是唯一 unsafe 构造器（:649，doc 注明继承自 memmap2），buffered/slice 版本全安全——不依赖 mmap 的部署（wasm）有安全退路。

**错误带 backtrace**：所有 CannotFindTensor/UnexpectedShape 都 `.bt()`（:367-370/:505-508）——错名张量是移植模型最高频事故，错误信息里路径+期望/实际 shape 直接指向笔误处。

**Rename 而非 fork 代码**：处理 checkpoint 命名差异用装饰器（:709-718 Rename::new 包一层 backend），不改模型代码——与 PyTorch 的 key remap 惯用法同构但零运行时开销。

## ⑥ 新人提示

- **坑：pp 拼出的名字必须与 checkpoint 完全一致**。报 CannotFindTensor 时先打印完整路径比对 HF config.json / GGUF 的 tensor 名；多了 `model.` 前缀或少 `.weight` 后缀是两大高频笔误。
- **坑：get 会校验 shape**（:506），get_unchecked 不校验（:521）——模型代码基本只用前者；拿不准张量形状时 get 的报错就是免费文档。
- **坑：from_mmaped_safetensors 是 unsafe** 且 mmap 文件在 VarBuilder 存活期不可删改。
- **VarMap 同路径同张量**：from_varmap 的"重复取同 path 返回同一 Tensor"（:626-629 doc）是训练权重共享的基础，也让 save 能完整回写。
- 入口读法：:50-107（双 trait）→ :124-243（路径+get 阶梯）→ :498-560（三个 safetensors backend 对照）→ :632-707（构造器全家福）。关联阅读：candle-nn/src/var_map.rs（121 行）、candle-transformers/src/quantized_var_builder.rs（GGUF 旁系）、任一模型的 load 函数。
