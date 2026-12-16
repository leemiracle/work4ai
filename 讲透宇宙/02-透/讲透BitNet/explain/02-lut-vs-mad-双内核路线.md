# 02 · lut.cpp 查表内核 vs mad.cpp 乘加内核：CPU 双路线深对比

## 角色定位

`src/ggml-bitnet-mad.cpp`（1055 行）与 `src/ggml-bitnet-lut.cpp`（192 行）+ 生成头构成 bitnet.cpp CPU 推理的两条互斥路线：**mad = 乘加（Multiply-Add）直算**，激活与三值权重逐元素 int8 点积；**LUT = 查表（Look-Up Table）**，先把激活向量化编码成表索引，再用 SIMD shuffle/tbl 指令一次查出一组部分和。BitNet 论文的 I2_S 对应 mad，TL1/TL2 对应 LUT（TL = Table Lookup，1/2 代）。

## 内部结构

**mad 路线**是自足闭环：`quantize_i2_s`（ggml-bitnet-mad.cpp:51）在加载时把权重按块（QK_I2_S=128 on x86 / 64 on ARM，:12-14）量化成 2-bit + 每块尺度；推理时 `ggml_vec_dot_i2_i8_s`（:1043）按 `nrc % PARALLEL_SIZE` 分发：整除走 Nx1（ACT_PARALLEL）或 1xN，否则 1x1 兜底（:1044-1055）。四个内核（1x1@:198、1x4_32W@:414、1xN@:512、Nx1@:791）全是 AVX2/NEON 手排内联，LoongArch 有 `__loongarch_asx` 的 hsum_i32_8 适配（:27-48）。调优面板是 `include/gemm-config.h`：ACT_PARALLEL 开关 + ROW_BLOCK_SIZE/COL_BLOCK_SIZE/PARALLEL_SIZE（AVX 下 4/128/4，ARM DOTPROD 下 8/256/8）。

**LUT 路线**是两层分离：`ggml-bitnet-lut.cpp` 只做 ggml 适配（init/free/can_mul_mat/get_wsize/mul_mat），计算全在 `include/bitnet-lut-kernels.h`（codegen 产物，1170 行）。mul_mat 三段式：线程 0 跑 `ggml_bitnet_mul_mat_task_init`（建 LUT）→ `ggml_barrier`（ggml-bitnet-lut.cpp:121-123）→ 全线程 `task_compute`（查表累加）。两平台分支语义不同：TL1 分支（:20-135）wsize 给 15 档 int8/激活（:69）、can_mul_mat 硬限 batch=1（:56）、TL1 权重不做 permutate（do_permutate 返回 false，:44-50）；TL2 分支（:136-192）11 档 LUT（:173）、无 batch 限制，但只剩外壳——计算函数在生成头里按宏导出（ggml-bitnet.h:45-48 的两套 qgemm_lut/preprocessor 签名）。

## 外部连接

- 两条路线共用 `include/ggml-bitnet.h` 的 `bitnet_tensor_extra`（qweights/scales/BK/n_tile_num，:19-25）——加载时 `ggml_bitnet_transform_tensor` 把量化权重指针装进 tensor->extra。
- mad 消费 `gemm-config.h`（imports 边）；LUT 消费 codegen 生成的头。`utils/tune_gemm_config.py` 调前者，`utils/codegen_tl*.py` 生成后者——调优工具链与路线一一对应。
- CMake 侧 `GGML_SOURCES_BITNET` 双 set（src/CMakeLists.txt:2-3，mad 被 lut 覆盖）说明 lut.cpp 是当前编译进 ggml 的适配层；mad.cpp 没被丢弃是因为 i2_s 量化类型仍走它的 vec_dot。

## 数据流

mad：F32 激活 × i2_s 权重 → 解包 2-bit → int8 点积（dp 指令）→ 块尺度乘回 → F32。LUT：F32 激活 → per_tensor_quant（per-tensor absmax 定 127 缩放）→ lut_ctor 把每 16 个激活编码成 16 通道 int8 表（TL1）或 three/two 双表（TL2）→ 权重 2-bit 作 tbl/shuffle 索引 → int16/int32 累加 → `red/(s[0])*scale` 还原。TL2 的 K 拆分由 `get_three_k_two_k`（codegen_tl2.py:676-680）决定：threeK 段查 3-bit 索引表，twoK 余量走 2-bit 表。

## 设计决策

1. **为什么查表更快**：三值权重只有 3 种取值，16 个激活的任意符号组合可预计算成表，GEMM 退化成「索引+加法」，消掉乘法；代价是 LUT 构建开销摊到每 token 的每次 matmul，故 TL1 限 batch=1（batch 大了 LUT 复用率崩）。
2. **两层分离**：ggml 接口稳定但抽象（compute_params/wdata），SIMD 代码形状相关且多变——把易变部分塞进生成头，适配层保持 192 行不变，是典型的稳定/易变切分。
3. **量化与内核同文件**（mad）：i2_s 的块结构只有点积内核关心，就近放置避免跨头契约。

## 新人提示

1. 对照读：TL1 的完整三段式（lut.cpp:88-133）vs TL2 的空壳（:136-192），再翻生成头的 `ggml_qgemm_lut` 分发（bitnet-lut-kernels.h:1027），就能看懂「谁在真正干活」。
2. 15 档 vs 11 档不是笔误：TL1 表 16 通道取 15（避免全零通道），TL2 拆 three/two 后每段更小（wsize 公式 :69 vs :173）。
3. 改 mad 性能先动 gemm-config.h 三个宏再重编（tune_gemm_config.py 就是自动干这个的）；改 LUT 性能必须回到 codegen 改 BM/BK/bm——直接改生成头会被下次生成覆盖。
4. mad.cpp:1033 有中文注释「合并结果并写回」，多源贡献痕迹，不必惊讶。
