# 05 · FastGen + CUDA Graph 采样链：双模型捕获与免重捕推进

## 角色定位

`gpu/generate.py`（358 行）的 `FastGen`（:37）是 GPU 线的生成引擎：同时持有 **fp16 prefill 模型**与 **int2 decode 模型**两份权重，各自捕获成 CUDA Graph，用「静态输入 buffer + 原位改序列长」的技巧让 graph 全程免重捕。它承自 Facebook gpt-fast 的 CUDA Graph 范式（版权头 :1-4），叠加 BitNet 特有的「prefill 走模拟路线、decode 走 int2 内核」分工——根因是 CUDA 分发器只认 M==1（bitnet_kernels.cu:4-33）。

## 内部结构

1. **build/装载**（:41-77）：`ModelArgs(use_kernel=False)` 与 `use_kernel=True` 各建一个 Transformer（:56-57），分别 load `model_state_fp16.pt` 与 `model_state_int2.pt`（:66-71）；tokenizer 固定读 `./tokenizer.model`（:58，Llama3 sentencepiece）。
2. **compile_prefill**（:102-157）：AttnBias 按 prompt_length 构造并 `.to("cuda")`（:112-118，q/k seqinfo 必须显式搬上 GPU）→ 侧流 warmup 一遍（:123-132，CUDA Graph 捕获前的内存池稳定手法）→ `torch.cuda.CUDAGraph()` 捕获 forward_with_attn_bias（:134-145，capture_error_mode=thread_local 是 PyTorch 2.1+ 防 watchdog 崩溃的可选参数）→ 返回 replay 闭包：拷 token 进静态 buffer、可选改 k_seqinfo.seqlen、`graph.replay()` + synchronize（:147-157）。
3. **compile_generate**（:159-213）：同构，但 q_seqlen=1、kv_seqlen=prompt_length；replay 不做 synchronize（decode 循环里靠采样处的隐式同步）。
4. **generate_all**（:216-304）：prefill replay → `logits[kv_seqlen-1, :]` 取每序列末位（:249）→ 首 token → decode 循环（:267-285）：**`kv_seqlen.add_(kv_seqlen < max_seq_length)`（:268）对图捕获时同一个 seqlen 张量做布尔增量**——KV 位置每步 +1 而 graph 引用的指针不变，这是免重捕的核心；采样走 `sample_utils.top_p`（probs_sum - probs_sort > p 掩码 + multinomial，sample_utils.py:21-40）或 argmax；EOS 任意命中即 break（:284）；`trim_answer` 按 eot_id 截断（:290-298）。

## 外部连接

- model.py 提供 Transformer/make_cache（generate.py:16 `import model as fast`，相对导入——必须在 gpu/ 目录下运行）；stats.py 的 Stats 分 prefill/decode 两相计时（:244/:264，`stats.end_phase(tokens=niter*bs)` :288）。
- xformers 的 `BlockDiagonalCausalWithOffsetPaddedKeysMask`（:21-23）：变长序列的 causal 偏置由它一次性表达，rope 与 fmha 都吃这个 bias 对象——graph 捕获期间 bias 内部的 seqinfo 张量地址被固化，所以 :150/:207 只 copy_ 它的 k_seqinfo.seqlen 而不是换对象。
- CLI：fire.Fire(main)（:359），`NO_CUDA_GRAPHS` 环境变量可关 graph（:343）。

## 数据流

prompts → tokenize → 补齐到 prompt_length（:238，pad token=1）→ prefill graph replay → 末位 logits → 首 token → 循环 {kv_seqlen 原位 +1 → decode graph replay → logits.view(bs,vocab) → top_p/argmax → out_tokens 记录} → EOS 或 gen_length 停 → trim → detokenize。两图共享同一个 `make_cache` 的 KV cache（:104-108/:161-165，prefill 写入、decode 追加，靠 kv_padding=max_seq_length 对齐）。

## 设计决策

1. **双模型而非单模型双精度**：int2 内核形状受限（M==1）且 prefill 想吃 fp16 吞吐，干脆两套权重各捕一图；代价是显存翻倍与两次装载（build 打印 loaded/compiled 两段耗时 :74/:100）。
2. **seqlen 张量原位推进**：比「重捕 graph 每 N 步」或「每次构造新 bias」都便宜；配合 padded KV（make_cache 一次性分配 max_batch×max_seq），把动态性压缩到一个 int 张量的 add_ 上。
3. **固定 prompt_length 的取舍**：graph 按 prompt_length 定形，变长 prompt 靠 pad 到定长（:222/:238）——简单但对短 prompt 浪费算力，这是参考实现的边界。

## 新人提示

1. 采样温度是写死的 0.7/0.95（:253-254/:274-275），GenArgs 里的 temperature/top_p（:33-34）是死参数——调温度直接改这两处。
2. build 的 num_layers=13（:47）从未被使用，别被它误导层深配置。
3. 想换模型形状：除 convert_checkpoint 重转外，还要过 bitnet_kernels.cu 形状档这一关（见 explain-03），否则 decode 图 replay 出来全零且无异常。
4. 排查「速度不对」先看 stats.phases 输出：prefill/decode 分相计时直接暴露是哪一图拖慢。
