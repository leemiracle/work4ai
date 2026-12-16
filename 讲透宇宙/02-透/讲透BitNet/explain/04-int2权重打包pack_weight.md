# 04 · int2 权重打包：pack_weight.py 的三步曲与 GPU 数据排布

## 角色定位

`gpu/pack_weight.py`（98 行）回答一个问题：**三值权重 {-1,0,1} 如何排布成 CUDA 内核一次就能吃下的字节流**。它是 GPU 线量化 checkpoint 的最后一道工序——`convert_checkpoint.py` 量化，`pack_weight.py` 排布；内核 `ladder_int8xint2_kernel` 的 B_reshape_local 寻址公式（bitnet_kernels.h:60-67）就是照着这里的排布写的。理解本文件 = 理解 GPU 线「权重布局即 ABI」。

## 内部结构

三步曲串联在 `convert_weight_int8_to_int2`（pack_weight.py:76-98）：

1. **符号平移**：`weight = weight+2`（:80）把 {-1,0,1} 映到无符号 {1,2,3}（0 留空），为 2-bit 打包做准备。
2. **WMMA 排布**：`permutate_weight_fastest`（:17-43）按 `B_global_16x32_to_shared_load_16x32_layout`（:5-14）的查表映射重排——该函数就是 ldmatrix 指令从 shared memory 加载 16×32 B 片段时的线程-地址对应关系（thread_id = i*2 + j//16，行 = (tid//16)*8 + tid%8，列 = j%16 + 16*((tid%16)//8)）。用 numpy 高级索引一次性完成（:33-41），比注释掉的 slow 版本（:87-89）快。
3. **位打包 + 交错**：`compress_int2_to_int8`（:46-53）把每 4 个 2-bit 值塞进一字节（`<< (k*2)`）；`interleave_weight_int8`（:56-72）再按 int32 视图重排位序——shift 序列 `[0,8,16,24, 2,10,18,26, ...]`（注释 :58-59）让解码端 `i2s >> (2*i)` 取出的 4 个值恰是线程向量的连续通道。最终 reshape 成 (N, K//4)（:96），即 model.py:65 的 `weight` 形状。

## 外部连接

- **上游**：`convert_checkpoint.py` 的 `convert_int8_to_int2`（:34-35）直接调 `convert_weight_int8_to_int2`；量化在先——`quant_weight_int8` 用 absmean 尺度（s = 1/absmean，:23-27）把 fp16 权重 round 到 {-1,0,1}。wqkv/w13 要先拆子矩阵（q/k/v、w1/w3）分别量化再拼回（:42-58/:59-72），因为尺度 per-子矩阵。
- **下游**：model_state_int2.pt 被 FastGen 的 decode 模型加载（generate.py:68-71）；内核端寻址公式必须与排布一致——bitnet_kernels.h:60-67 的六级偏移加法对应这里的 WMMA tile 嵌套（blockIdx×N_block → k_0×K_block → threadIdx.y 的 wmma_N/wmma_K 组合）。
- **验证**：`gpu/test.py` 独立 import pack_weight（imports 边）做打包正确性回测——不依赖整个模型链。

## 数据流

fp16 权重 (N,K) → +2 平移 → WMMA 排布（tile 16×32 内按 ldmatrix 线索引重排）→ 4 值/字节压缩 → 位交错（int32 视图按 8bit 通道重排）→ (N, K//4) int8 → torch.save。解码端（bitnet_kernels.h:24-44）严格逆序：lop3 取每 2-bit → -2 修回有符号 → dp4a 点积。

## 设计决策

1. **排布服务于 ldmatrix/dp4a 而非存储密度**：三步里只有第 3 步省空间（4×），第 2 步纯粹为了让 shared memory 加载零冲突、线程拿到的 4 字节恰好是 16 个连续逻辑权——典型的「以打包复杂度换访存效率」。
2. **numpy 向量化而非 Python 循环**：高级索引一次成形（:33-41），转换 30 层模型在秒级。
3. **scale 结构镜像内核分组**：weight_scale 固定 4 槽（model.py:66），q/k/v 用 3 槽、w13 用 2 槽、w2/wo 用 1 槽，剩余补零（convert_checkpoint.py:50/:65/:75）——与内核模板 ws_num 一一对应，避免独立元数据文件。

## 新人提示

1. 调试排布错位时，对照三处必须同步的「布局契约」：pack_weight.py:5-14 的映射函数、bitnet_kernels.h:60-67 的寻址、interleave 注释 :58-59 的 shift 表——改任何一处都要重转 checkpoint。
2. `interleave_weight_int8` 的 def 行尾有个反斜杠接注释（:56），是合法 Python（AST 验证过），不是坏文件。
3. pack_weight 不含量化——量化在 convert_checkpoint；搞混会导致权重值域错（{0..3} vs {-1..1}）。
4. CPU 线的 i2_s/TL1/TL2 打包完全另一套（gguf 侧，convert.py/lut 头 transform_tensor），别把两套排布混着记。
