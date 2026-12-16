# BitNet（microsoft/BitNet）上手指南

> 仓库：/usr-data/data2/repos/agent-repos/microsoft/BitNet @0b341e58 · 图谱：265 节点/457 边/14 层/14 步 tour（validator 0 issues，fingerprints 62 文件基线）
> 本文档所有行号锚均自主会话源码核实（2026-11-12）。

## 一、项目定位：寄生在 llama.cpp fork 上的 1-bit 内核层

microsoft/BitNet 是微软官方 BitNet b1.58（1.58-bit 三值 LLM）推理框架 bitnet.cpp 的宿主仓。它**不是独立推理引擎**：CPU 侧宿主能力（ggml 调度、gguf 加载、llama-cli）全来自 `3rdparty/llama.cpp` 子模块——`.gitmodules` 钉在 `isHuangXin/llama.cpp` fork 的 `release-bitnet-embedding-0.6b-270m` 分支（本地未检出）。本仓三层资产：**CPU 内核层**（mad 乘加 i2_s + LUT 查表 TL1/TL2 双路线）；**内核生成器**（codegen_tl1/tl2.py + preset_kernels/ 预调优库，把 GEMM 切块参数"编译"成特化 C++ 头）；**GPU 参考线**（gpu/，xformers 风格 int8×int2 前向 + FastGen，Facebook 版权头，gpt-fast 系谱）。另有 16 模型白名单（setup_env.py:13-65，含 Falcon3/Falcon-E 与嵌入模型）。

## 二、总体架构：三条并行的执行路线

```
setup_env.py (main: setup_gguf→gen_code→compile→prepare_model, setup_env.py:224-228)
   ├─ CPU·mad 路线   ggml-bitnet-mad.cpp（i2_s，默认编译）
   ├─ CPU·LUT 路线   ggml-bitnet-lut.cpp 调度层 + include/bitnet-lut-kernels.h 生成头
   │      ├─ ARM → TL1（NEON vqtbl 查表，15 档，限 batch=1）
   │      └─ X86 → TL2（AVX2，11 档，K 拆 threeK/twoK 双路）
   └─ GPU 参考线     gpu/model.py → ctypes → libbitnet.so（ladder dp4a 内核）
```

路线开关是编译宏：根 `CMakeLists.txt:15-16` 定义 `BITNET_ARM_TL1`/`BITNET_X86_TL2`（转 `GGML_BITNET_*` 宏 :28-33）；`src/ggml-bitnet-lut.cpp:16-18` 只有宏打开才 include 生成头。`src/CMakeLists.txt:2-3` 的 `GGML_SOURCES_BITNET` 被 set 两次（mad.cpp 被 lut.cpp 覆盖）是路线切换痕迹，实际消费方在 fork 内（本地不可验）。

## 三、CPU 双内核路线对照（本仓技术核心）

**mad 路线（i2_s）**：`src/ggml-bitnet-mad.cpp` 自带量化器 `quantize_i2_s`（:51，块 QK_I2_S=128 on x86 / 64 on ARM，:12-14）；点积入口 `ggml_vec_dot_i2_i8_s`（:1043）按 `nrc % PARALLEL_SIZE` 分发到 1x1/1x4_32W/1xN/Nx1 四内核（:198/:414/:512/:791）。三架构内联：AVX2、NEON、**LoongArch ASX/LSX**（hsum_i32_8 的 `__loongarch_asx` 分支 :27-48）。块大小旋钮在 `include/gemm-config.h`（ACT_PARALLEL + ROW/COL/PARALLEL，AVX 4/128/4，ARM DOTPROD 8/256/8）。

**LUT 路线（TL1/TL2）**：`src/ggml-bitnet-lut.cpp` 只做 ggml 适配。TL1 分支（:20-135）全实现：mul_mat（:88）三段式 `task_init → ggml_barrier → task_compute`（:111-125）、LUT 15 档 int8/激活（:69）、can_mul_mat 硬限 batch=1（:56）。TL2 分支（:136-192）只有外壳（11 档，:173），重活在生成头里。`include/ggml-bitnet.h` 是契约：`bitnet_tensor_extra`（:19-25）+ 按宏导出的 qgemm_lut/preprocessor 签名（:41-48）。生成头 `include/bitnet-lut-kernels.h` 当前是 TL2 形态：three/two_lut_ctor 建表（:101/:187）→ 形状特化 tbl_impl（:276 起）→ `ggml_qgemm_lut` 分发（:1027）→ transform_tensor 权重入座（:1126）。

## 四、codegen 与 preset 产物谱系

`utils/codegen_tl1.py`/`codegen_tl2.py` 同构：`ModelShapeDict` 内置三模型形状（tl1.py:371-382；Llama3-8B 的 `1024_4096` 即 GQA kv 投影）；断言 M%BM==0、K%BK==0、bm∈[32,64]（:404-406）后写出 `include/bitnet-lut-kernels.h` + `kernel_config.ini`（:421-441，ini 键 M/K/BM/BK/**bmm**）。TL2 特有 `get_three_k_two_k`（tl2.py:676-680）把 K 拆 threeK（查表）/twoK（TL1 式），约束 docs/codegen.md:43。preset_kernels/ 6 头 6 ini，`--use-pretuned` 直接拷进 include/（setup_env.py:174-178）。

**谱系关键差异**：preset tl2 头比根头多 `backend==CPU` 检查（preset:1125 vs 根:1127）、`vec_lut` 一为 `__m256`（preset:101）一为 `__m256i`（根:103）、qweights 尺寸一为 `k*m/4`（preset:1155）一为混合公式（根:1157-1159）——根头与 preset 不同代。

## 五、GPU 参考线（FastGen）

`gpu/model.py:19` import 即 `ctypes.CDLL('bitnet_kernels/libbitnet.so')`（无护栏）；`BitLinearKernel`（:54-75）权重 int8 (out, in//4) + 4 槽 bf16 scale（:65-66），forward 先 absmax 量化激活（:68-71）再 ctypes 调 `bitnet_int8xint2_linear`（:21-37）；`BitLinear`（:77-85）是量化-反量化模拟对照。模型签名：squared_relu 门控（:164-166）、attn/ffn_sub_norm（:119/:190）、输出头保持普通 nn.Linear。

CUDA 侧 `bitnet_kernels.cu` 的 `bitlinear_int8xint2` 是 **extern C 形状分发器**：10 个 `M==1` 硬编码档（2560/3200/5120 三形状族，:4-33），**未命中只打印就返回**（:34-36）——输出恒零静默陷阱。内核 `bitnet_kernels.h` ladder_int8xint2_kernel（:46-83）：lop3.b32(immLut=0xEA)+`__vsubss4(-2)` 解包 int2（:24-44，TVM 血统宏残留），4×`__dp4a`（:71）+ shuffle 归约（:76-78）+ `s[0]`/`ws[ws_idx]` 双尺度（:80-82）。

`gpu/generate.py` 的 FastGen（:37）双模型：fp16 prefill + int2 decode 各载一份 checkpoint（:63-71）；两图各自 warmup→CUDAGraph 捕获→replay 闭包（:134-157/:192-213）；decode 循环 `kv_seqlen.add_(kv_seqlen < max_seq_length)` 原位推进序列长（:268），graph 免重捕——全文件最值得学的技巧。

## 六、模型转换：两条燃料线

CPU 线：`utils/convert-hf-to-gguf-bitnet.py`（`--outtype i2_s/tl1/tl2 --quant-embd`）+ convert.py 系改造版 llama.cpp 转换器；setup_env.py:135-152 展示 tl* 直转而 i2_s 要先 f32 再 `llama-quantize I2_S`。GPU 线：`gpu/convert_checkpoint.py` 把 TorchScale checkpoint 按子矩阵量化（wqkv 拆 q/k/v、w13 拆 w1/w3，absmean 尺度 :23-27，拼 4 槽 weight_scale 与内核 ws_num 对应），落 int2/fp16 双 checkpoint（:85-90）；打包在 `gpu/pack_weight.py`（见 explain-04）。

## 七、坑与勘误（源码级实证，务必先读）

1. **tl1 preset 头不是合法 C++**：codegen_tl1.py 的 `gen_ctor_code` 模板串（tl1.py:5-188）从未被 `.format()`，`{{`/`}}` 转义直漏产物——三个 preset tl1 头各带 14 处双花括号（7 函数 × 开合）。tl2 生成器用单花括号故干净。选 `--use-pretuned` + tl1 会把不可编译文件拷进 include/。
2. **quant_type 与编译开关断链**：setup_env.py:72-75 的 `COMPILER_EXTRA_ARGS` 恒传 `-DBITNET_ARM_TL1=OFF`/`-DX86_TL2=OFF`（:220 直接展开），`--quant-type tl1/tl2` 只影响 GGUF 产出，不联动内核编译；要跑 LUT 路线需手动 cmake 打开宏。
3. **2B-4T 复用 3B 形状**：setup_env.py:185-186/:203-204 把 `BitNet-b1.58-2B-4T` 映到 `bitnet_b1_58-3B` 的 codegen 形状表（2560 维模型用 3200 维形状）。
4. **kernel_config.ini 的键名是 bmm 不是 bm**（tl1.py:439）；调参数时读错键会静默用默认值。
5. **generate.py 死参数**：GenArgs.temperature/top_p（:33-34）未被消费，generate_all 内写死 temp=0.7/top_p=0.95（:253/:274）；build 的 num_layers=13（:47）未用。
6. **CUDA 形状不匹配 = 静默零输出**（bitnet_kernels.cu:34-36）；分发器只认 M==1，prefill 必走 fp16 模拟路线——FastGen 双模型的根因。
7. **双构建入口分叉**：compile.sh 产 `libbitnet.so`（与 model.py:19 CDLL 匹配）；setup.py 产 `bitlinear_cuda`（无人加载）。
8. `src/CMakeLists.txt:5` include_directories 指向不存在的 src/3rdparty（静默死路径）；`run_inference.py:28` 恒 `-ngl 0`；mad.cpp:1033 有中文注释「合并结果并写回」。

## 八、上手路径（建议顺序）

1. 跑 `python setup_env.py --hf-repo 1bitLLM/bitnet_b1_58-3B -q i2_s`（默认 mad 路线最稳）→ 对照 tour T04-T07 读两套 CPU 内核（先 mad 后 LUT）。
2. 读 codegen_tl1.py 与任一 preset 头对照，理解「形状特化即编译」，复核第七节坑 1 的 `{{`。
3. GPU 线按 model.py → bitnet_kernels.h → generate.py 顺序读，重点看 FastGen 的 graph 捕获与 kv_seqlen 技巧。
4. 深入主题直接看 explain/ 六篇。

> 变更向导：新增模型 = 两个 codegen 的 ModelShapeDict 加形状 +（可选）preset 目录 + setup_env 白名单；新增架构 = mad.cpp 加内联分支；GPU 新形状 = bitnet_kernels.cu 加分发档（ws_num 与 weight_scale 槽数一致）。
