# 03 · BitLinearKernel + ctypes 绑定：GPU 线的跨界调用设计

## 角色定位

GPU 线的「粘合层」：`gpu/model.py` 用 PyTorch 搭前向（xformers 骨架），但把最热的矩阵乘下放给自写 CUDA 内核——不走 torch extension 的正规编译链，而是 `ctypes.CDLL('bitnet_kernels/libbitnet.so')`（gpu/model.py:19）+ 手工指针传参。这套「Python 模型 + ctypes + extern C 内核」的组合让内核可以独立用 nvcc 迭代（compile.sh 一行命令），代价是失去 torch 的 shape/dtype 检查。

## 内部结构

**Python 侧**三层：

1. `bitnet_int8xint2_linear`（model.py:21-37）：把 input0 指针、int2 权重指针、输出指针、尺度指针、M/N/K、CUDA 流指针全部转 `c_void_p/c_int` 调 `bitlinear_int8xint2`；K = 权重列数×4（打包后每字节 4 权）；输出预分配 bfloat16 零张量（:33——这个 zeros 在内核不命中形状时就是最终输出，静默陷阱的另一半）。
2. `BitLinearKernel`（:54-75）：权重 `torch.zeros(out_features, in_features//4, dtype=torch.int8)`（:65，pack_weight 的产物形状）+ 4 槽 bf16 `weight_scale`（:66，对应内核 ws_num 分组）；`quant_input` 被 `@torch.compile` 包裹（:68-71）：s = 127/absmax（clamp 1e-5 防除零），激活 round+clamp 到 int8。
3. `BitLinear`（:77-85）：同款量化后**除回 s** 再 F.linear——量化-反量化模拟对照，供 prefill 或无内核环境用。两者由 `ModelArgs.use_kernel` 在 Attention/FeedForward 构造时切换（:106/:178）。

**CUDA 侧**（bitnet_kernels/）：`bitnet_kernels.cu` 的 `bitlinear_int8xint2` 是 extern C 分发器，10 个 `M==1 && N && K` 硬编码档位（:4-33），模板参数 (M,N,K,ws_num,K_block,N_block) 如 `<1, 3840, 2560, 3, 8, 16>`——3840=wqkv 输出（(20头+2×5kv)×128），ws_num=3 对应 q/k/v 三段尺度；未命中形状只 `std::cout` 一行（:34-36）。内核 `ladder_int8xint2_kernel`（bitnet_kernels.h:46-83）每线程：int4 向量读 16 个 int8 激活 → 读 4 字节 packed int2 → `decode_i2s_to_i8s` 用 `lop3.b32`（immLut=0xEA，:32）+ `__vsubss4(i8s, 0x02020202)`（:42）把 {0,1,2,3} 解成 {-2,-1,0,1} → 4×`__dp4a`（:71）→ `__shfl_down_sync` 按 K_block_size 归约（:76-78）→ `red/(s[0])*ws[ws_idx]` 双尺度还原写 bf16（:80-82）。头文件里 `TVM_ENABLE_L2_PREFETCH`/`TVM_ENBALE_EFFICIENT_SMEM_PTR_CAST` 宏（:11-21，后者拼写 ENBALE）暴露其 TVM 生成代码血统，"ladder" 命名同源。

## 外部连接

- 上游：model.py 的 Transformer/Attention/FeedForward 全部基于 xformers（RMSNorm、fmha、rope_padded，:13-16）；整体结构承自 Facebook gpt-fast 系（版权头 :1-4）。
- 下游：FastGen（generate.py）decode 模型 use_kernel=True 走本内核，prefill 模型 use_kernel=False 走 BitLinear 模拟（generate.py:56-57）——因为分发器只认 M==1。
- 构建：compile.sh 一行 nvcc（compute_80/A100，出 libbitnet.so）与 setup.py（torch CUDAExtension，产物名 bitlinear_cuda）双入口，**只有前者被 CDLL 加载**。
- 转换链：convert_checkpoint.py import model（:11）会连带触发 CDLL——纯 CPU 的权重转换也需要 .so 在位且 cwd=gpu/。

## 数据流

decode step（M=1）：embedding→norm 出 bf16 激活 → `quant_input` int8 化（s 保留 bf16）→ ctypes 进内核：dp4a 点积累加 int32 → 除 s[0]（激活尺度）乘 ws[ws_idx]（权重组尺度）→ bf16 logits → top_p/argmax 采样（generate.py:271-279）。

## 设计决策

1. **ctypes 而非 extension**：内核形状高度特化（10 档），无需 autograd/调度；ctypes 让 .so 可独立重编（改内核 30 秒见效），与 FastGen 的 CUDA Graph 捕获兼容（图捕的是 Python 侧，内核是图里的一个原生调用）。
2. **尺度分两级**：激活 per-tensor（s[0]）+ 权重 per-子矩阵（ws，最多 4 组），精度与 2-bit 权重表示力匹配——wqkv/w13 的 4 槽 scale 有 1-2 槽是零填充（convert_checkpoint.py:50/:65）。
3. **M==1 限制是刻意取舍**：decode 是吞吐瓶颈且形状固定；prefill 交给 fp16 模拟路线，省去泛化内核的开发成本。

## 新人提示

1. 新模型形状必须手改 bitnet_kernels.cu 加分发档（模板参数里的 ws_num 要与 weight_scale 槽数一致），否则只会在 stdout 看到一行 "required ladder gemm kernel" 而输出全零。
2. 排查 GPU 线问题先确认 libbitnet.so 存在（model.py:19 无 try，import 即崩）且是 compile.sh 产的版本。
3. `ModelArgs` 默认 2560/30 层/20 头/5 kv/ffn 6912（model.py:41-47）是 2B4T 族；跑 3B 族要显式传 args。
4. decode_i2s_to_i8s 的 -2 修正只对无符号打包 {0,1,2,3} 有效——若上游打包改符号约定，这里要同步。
