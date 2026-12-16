# candle 新人导览（ONBOARDING）

> 基于知识图谱（3237 节点/5290 边/16 层/16 步 tour，commit `5ba5d5b4`，workspace 0.11.0）与源码逐项核实。

## 1. 一句话定位与全仓鸟瞰

candle 是 HuggingFace 出品的**极简主义纯 Rust 深度学习框架**：最少依赖、单代码树覆盖 CPU（AVX/NEON/SIMD128 + Accelerate/MKL）、CUDA、Metal 三后端，让 Serverless/Wasm/笔记本都能跑推理；定位"够用的 PyTorch 子集"——自动求导、nn 层积木、GGUF 量化、模型库俱全，训练刻意轻量。

workspace（根 `Cargo.toml`）members 九条目：candle-core、candle-nn、candle-transformers、candle-examples（111 入口）、candle-datasets、candle-pyo3、candle-wasm-examples/*（11 子仓）、candle-wasm-tests、tensor-tools；exclude 六 crate（kernels/metal-kernels/flash-attn(-v3)/onnx/book）隔离 CUDA/Metal 工具链；构建辅助在根 Makefile 与 `.cargo/config.toml`。

命名陷阱：**仓库叫 candle，crates.io crate 名是 `candle-core`**，workspace 以 `candle = { path="./candle-core", package="candle-core" }` 别名回 candle。

## 2. 架构分层总览

| 层 | 主题 | 代表（实测行数） |
|---|---|---|
| L02 | Tensor 与 CPU | tensor.rs 3152、op.rs 1204、cpu_backend 3415 |
| L03 | 设备与 GPU 后端 | device.rs（三变体 Device）、backend.rs trait、cuda_backend 2752、metal_backend 2377 |
| L04 | 量化与权重 | k_quants.rs 2817（12 种块布局）、gguf_file.rs 638 |
| L05 | CUDA PTX | quantized.cu 4845、mmq_gguf/、moe/ |
| L06 | Metal | quantized.metal 7741（全仓最大）、sdpa.metal 2401 |
| L07 | candle-nn | ops.rs 1327、kv_cache.rs 1142、optim/VarMap |
| L08 | 模型库 | models/ 200 个 .rs、mod.rs 124 pub mod |
| L09 | examples | 109 目录+2 单文件；hub.rs 等共用 |
| L10 | wasm | 11 子仓（bert/llama2-c/whisper…） |
| L11 | flash-attn sm80 | 53 个 .cu 自动展开，11 pub fn |
| L12 | flash-attn v3 sm90 | 手写 TMA+WGMMA，8 pub fn |
| L13 | pyo3/onnx | lib.rs 1653；onnx 用 prost |
| L14 | 数据工具 | candle-datasets、tensor-tools |
| L15 | 测试 | core/tests 23 文件、wasm-tests（webdriver 真浏览器） |
| L16 | candle-book | guide/training 实文；apps/cuda 占位（第 8 节） |

L02-L03 是地基；L04-L06 是量化/CUDA/Metal 特化分支；L07-L09 是框架面；L10-L16 是外延。

## 3. 核心链路走读（16 步 tour 主线）

**抽象与求导（步 1-3）**：一切围绕 `Tensor`——shape/dtype/layout 三元组 + storage 持数据（图谱摘要曾写"近万行"，实测 3152，以源码为准）。`op.rs` 以无数据 `Op` 枚举（约 120 变体）给运算打标签，`backprop.rs` 的 `Tape` 串图反推梯度，`Var` 是训练入口；CPU 侧 `Vec<T>` + strided 迭代，SIMD 与 BLAS 在此接入。

**设备路由（步 4）**：`Device` 枚举 + `backend.rs` 的 Backend trait 是路由中枢——同一套 Tensor API 落到 cuda_backend（cudarc + cuDNN/cuBLAS）或 metal_backend；feature 关闭时用 dummy 后端占位编译——"单代码树多目标"的关键技巧。

**量化（步 5）**：`quantized/` 把 llama.cpp 量化格式搬进 Rust——k_quants.rs 定义 Q4_0..Q8_0 块布局，gguf_file/ggml_file 解析权重容器（注释锚定 llama.cpp commit，如 ggml_file.rs:8），fast_mmq/fast_mmvq 是 CPU 量化矩阵乘快路径。

**GPU 算子（步 6-7）**：CUDA 侧 build.rs:19 编译期 nvcc 生成 PTX 嵌库，`moe_*.cu`/`mmq_*.cu` 被 exclude 走静态编译；moe/ 提供专家分发对齐内核。Metal 侧 MSL 源码内嵌，quantized.metal 独扛量化 GEMM。

**nn 与训练（步 8-9）**：candle-nn 提供 Linear/Conv/LayerNorm/Embedding、rotary_emb、kv_cache 两级（普通 + 滑窗 RotatingKvCache:336）；ops.rs 七个 CustomOp 各实现三前向。VarMap + optim.rs（SGD/AdamW）支撑 mnist-training 与 RL 示例。

**模型库与示例（步 10-11）**：transformers 200 个模型文件——llama/qwen2/qwen3/glm4/gemma 是 LLM 主线，mixtral 是 MoE，whisper/bert/t5 覆盖语音编码器；quantized_nn.rs 让同一结构跑 GGUF 权重，LogitsProcessor 统一采样。examples 按主题分目录（文本/扩散/RL），hub.rs 与 token_output_stream.rs 共用。

**外延（步 12-16）**：wasm 双轨（llama2-c 的 app.rs 走 yew+Trunk、bin/m.rs 走 Vanilla JS）；flash-attn/pyo3 见第 4 节；tensor-tools（safetensors 转换 CLI）体现自举边界；wasm-tests 真浏览器验证。

## 4. 关键子系统深潜

**Tensor/Device 抽象**。Tensor 是 Arc 包装，op 记录走枚举而非对象，反向传播按标签静态分派；cuda_backend 以 enum 管 13 种 dtype 缓冲。扩展点 `custom_op.rs`：`CustomOp1/2/3` 只需实现 `cpu_fwd`（:14），可选 `cuda_fwd`/`metal_fwd` 与 `_bwd`。

**量化：llama.cpp 三代血统**。k_quants.rs 以 `GgmlType` trait 定契约，BlockQ4_0..BlockQ8K 共 12 种布局各实现标量参考版；`QTensor` 统一 API、`QStorage` 按三后端分派。GPU 两线：CUDA `mmq_gguf/`（mmq_gguf.cuh 3957 + 9 个按量化类型实例化的 instance .cu）与 Metal quantized.metal 7741；MoE 特化在 quantized/mod.rs:906/:1053。

**flash-attn 两代断代**。sm80 版：宏模板自动展开 53 个 .cu，lib.rs **11 个 pub fn**（定长五族 + varlen 六变体，含 paged:991 与三处 softcap）；sm90 v3 版：手写 TMA+WGMMA（cutlass 3.5/3.6），只 **8 个 pub fn**——**缺 paged 与 softcap 两族**，API 收窄是刻意断代，依赖者无法平移。

**pyo3 绑定（1653 行）**。导出 Tensor/Device/nn 层为 Python 包 candle（py_src 带 .pyi 存根与 Windows CUDA DLL 回退）；附 onnx.rs（212 行）直接跑 ONNX 图。

## 5. 数据流与控制流

**权重加载（VarBuilder 体系）**：`candle-nn/src/var_builder.rs`（906 行）的 `SimpleBackend` 抽象——同一套 `pp("model.layers.0")` 取参 API，可接 Mmaped/Buffered/Slice 三种 Safetensors（:501/:531/:561）或 from_varmap（:632）；量化路线由 `quantized_var_builder.rs` 从 GGUF 构造。这层间接层是**同一结构既跑 HF 权重又跑 GGUF 量化权重**的关键。

**前向与 kernel 路由**：算子执行三路分派——CPU 进 cpu_backend；GPU 张量经 Backend trait 路由进预编译 kernel（CUDA 为嵌入 PTX，Metal 为内嵌 MSL + 运行时缓存）；`Tensor::apply_op` 走 CustomOp 按设备选前向——ops.rs 七算子即官方写法模板。

**训练控制流**：`Var` 前向产出 loss，`backward()` 沿 Tape 反推，VarMap 集中登记由 optim 迭代更新——全程静态分派无 runtime。

## 6. 设计决策与权衡

**零 serde（实证）**：candle-core 依赖表 26 项（byteorder/gemm/half/rayon/safetensors/thiserror/zip/tokenizers 等），**无 serde**——safetensors 头与 GGUF KV 树全是手写 reader，避开 serde derive 链的编译时间代价。

**PTX vs cuFFT（按源码）**：cudarc feature 列表**不含 cufft**，cuda_backend 无 cuFFT 调用，仓库亦无 GPU FFT 算子；频域需求（whisper mel 谱）由 `whisper/audio.rs` 纯 Rust `fn fft`（whisper.cpp 移植、CPU 多线程）承担——弃 cuFFT 依赖而取 CPU 自写。

**依赖重命名**：仓库 candle、crate 发布名 candle-core、代码内别名 candle；三方引用须 `candle-core = "0.11"`。exclude 的另一面：flash-attn 绑 SM 版本、kernel crate 需 nvcc——剥离让无 CUDA 环境的构建不被工具链拖垮。

**PTX/静态双轨**：build.rs:19 把 moe/mmq/mmvq 排除出 PTX（静态链接保重核优化），其余嵌 ptx.rs 由 nvrtc 按需加载；gemm crate 是可移植矩阵乘基线，accelerate/mkl 只是可选加速。

## 7. 新人上手路径

1. **跑通示例**：examples/quantized（Hub→VarBuilder→GGUF→生成）与 mnist-training（训练环）。
2. **读地基**：tensor.rs → op.rs → backprop.rs，顺序读不迷路。
3. **抄一个模型**：models/llama.rs（旗舰参考）+ with_tracing.rs 六件套，对比 quantized_llama.rs 看"同一结构换量化 VarBuilder"——本仓最核心复用模式。
4. **加自定义算子**：以 ops.rs 为模板；CUDA 参考 candle-kernels/src/unary.cu（315 行最小范式）。
5. **查支持面**：models/mod.rs 的 124 个 pub mod 即模型清单，对应 example 见 candle-examples/README.md。
6. **进阶**：book 的 guide/training 是实文；wasm 需 `cargo install trunk`。

## 8. 已知坑与勘误

八条均经当前工作树核实：

1. **死副本：book 的 inference/cuda ≡ cuda**。`candle-book/src/inference/cuda/` 与 `src/cuda/` 两目录 `diff -rq` **完全相同**——改 CUDA 文档只改 src/cuda/。
2. **encodec 与 mimi 是分叉非拷贝**。`models/mimi/encodec.rs` 仅 229 行（Kyutai 流式版，mimi/mod.rs:45 re-export 为 Model），与 794 行的 `models/encodec.rs` 同名不同实现。
3. **voxtral 音频前端借 whisper**。`models/voxtral/audio.rs:3` 直接 use `whisper::audio::{log_mel_spectrogram_, Float}`——67 行薄壳复用 whisper.cpp 血统 mel 谱，改 whisper/audio.rs 会波及 voxtral。
4. **CHANGELOG 停更 8 个版本**。最后内容停在 `v0.3.0 - 2023-10-01`（v0.3.1-Unreleased 空节），workspace 已 0.11.0——0.4.0~0.11.0 零记载。
5. **mmdit 的 BLIP 僵尸注释**。models/mmdit/mod.rs:10-12 链接 BLIP Image Captioning，但 mmdit 是 SD3 扩散主干——拷模板忘改。
6. **t5 的 wasm README 写着跑 Bert**。candle-wasm-examples/t5/README.md:3 原文 "how to run Bert"——从 bert 拷来未改名。
7. **flash-attn API 断代**。sm80 版 11 pub fn（含 paged 与三处 softcap），sm90 v3 仅 8——两族在 v3 缺位，依赖者无法平移升级。
8. **candle-book 完成度分层 + ANCHOR 机制**。`src/apps/` 与 `src/cuda/` 六文件**全部 1 行占位**；书中代码宿主是 `src/lib.rs` 的 `// ANCHOR: book_hub_1` 注释块与 simplified.rs，mdBook 按锚抽取。

口径提醒：模型数按 .rs 文件计 200、按 pub mod 计 124；examples 按目录 109、按入口 111——引用先说口径。
