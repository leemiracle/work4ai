# explain 02 · torch/model.py 与 weights.py：纯 PyTorch 参考实现与惰性权重加载

## 角色定位

`gpt_oss/torch/` 四文件是 gpt-oss 架构的**纯 PyTorch 参考实现**——正确性基准而非性能工具，`generate.py:15-18` 与 `chat.py` 的 torch 后端都落到这里。Triton 版（`triton/model.py`）直接复用本层的 ModelConfig/RMSNorm/Checkpoint，只替换注意力与 MoE 两个热点。

## 内部结构

`model.py` 自顶向下：`ModelConfig`(:13) 数据类装全部超参（num_blocks/num_heads/num_kv_heads/head_dim/sliding_window_context 等）；`RMSNorm`(:32)；`RotaryEmbedding`(:63) 支持 concentration（浓度可加的 RoPE 变体）；`AttentionBlock`(:176) 实现滑动窗口注意力；`MLPBlock`(:259) 与 `TransformerBlock`(:339) 组装层级。`weights.py` 的 `Checkpoint`(:28) 扫描目录内全部 `.safetensors` 文件（:37-41）建张量名→文件索引，`get(name)`(:52) 按 `PARAM_NAME_MAP` 分派：MoE 权重命中二元组走 `_get_mxfp4_tensor`(:71) 做 block-based MXFP4 解包（rows_per_chunk=16384*512），其余走 `_get_tensor` 直接 `safe_open` 读。

## 外部连接

上游是 HF 格式的 safetensors checkpoint（MoE 权重按 blocks+scales 双张量存）。下游：`triton/model.py` import 本层类；`responses_api/inference/transformers.py` 是平行的 HF Transformers 路线（不走本层）。`utils.py` 的 `init_distributed` 按 WORLD_SIZE 起 torchrun 分布式、`suppress_output` 屏蔽非零 rank 输出。

## 数据流

推理一次：`Checkpoint.get()` 惰性读权重（首次访问才 mmap 对应文件，MoE 张量现场从 MXFP4 blocks+scales 重排成 bf16 专家矩阵）→Model.forward 按 config 逐层：RMSNorm→RotaryEmbedding→滑窗注意力（KV Cache 复用）→RMSNorm→MLPBlock（active experts top-k 路由）→末层 unembedding→采样。

## 设计决策

- **惰性加载**：全量 120B 权重数百 GB，Checkpoint 只建索引不读数据，显存友好；
- **MXFP4 在 get() 里解包**而非单独预处理步骤——checkpoint 保持 HF 原格式，转换成本为零，代价是每次 get 重排（参考实现可接受）；
- **包名撞车的空标记**：`gpt_oss/torch/__init__.py` 全空，靠路径引入规避与外部 torch 包的同名冲突——一个 Python 包命名边界案例；
- **Triton 版只换热点**：`gpt_oss/triton/model.py` 复用本层全部配置与权重加载，替换面集中在 `attention.py`（手写 `_attn_fwd`：GQA 分组+滑动窗口掩码+attention sinks 三特性一个内核内解决）与 `moe.py`（triton_kernels 的 matmul_ogs 分组 GEMM 接管专家路由计算）——参考实现与加速实现的边界划得极干净。

## 新人提示

先读 `ModelConfig` 字段对照 gpt-oss 论文的架构表（36 层/128 专家激活 4 个那套数字来自 checkpoint 的 config.json）。要盯量化语义就进 `_get_mxfp4_tensor`：MXFP4 是 block 量化（每 32 值一组共享 scale），解包循环的索引算术是全文件最绕处。性能问题别在这层修——去 `gpt_oss/triton/` 或 `gpt_oss/vllm/token_generator.py`。分布式排查记住一条铁律：torchrun 下所有 rank 都会执行到 `generate.py` 的打印，`utils.py` 的 suppress_output 只压 stdout/stderr 不改变语义；WORLD_SIZE=1 时 init_distributed 退化为单进程直跑，行为与多卡一致，可用它先在笔记本上验证前向正确性再上多卡。
