# 07 · candle-transformers/src/models/qwen2.rs —— 模型库范本：402 行写完一个 LLM

## ① 角色定位

qwen2.rs 是 candle 模型库的"教科书样本"：结构典型（GQA + RoPE + RMSNorm + SwiGLU MLP）、体量克制（402 行）、依赖最薄（with_tracing 六件套 + VarBuilder）。它是新人抄模型的推荐起点之一（ONBOARDING 第 7 节路径），也是观察"candle 如何把 PyTorch 模型翻译成 Rust"的最佳切片——每个 HF 模型类对应一个 struct + new(vb) + forward 三件套。图谱 L08 层（模型库 200 文件），tour 步 10。兄弟文件谱系：qwen3.rs（改用 ConcatKvCache）、qwen2_moe.rs、quantized_qwen2.rs（GGUF 量化平行实现）、quantized_qwen3.rs/quantized_qwen3_moe.rs——一个家族覆盖 f32/GGUF × dense/MoE 四象限。

## ② 内部结构

自底向上六个 struct，每个都是 new/forward 对：

- **Config（:22-38）**：`#[derive(serde::Deserialize)]` 直接吃 HF config.json——candle-nn 无 serde 但模型层破例用（模型层依赖 tokenizers/serde 属可接受代价，core 的零 serde 红线不破）。
- **RotaryEmbedding（:40-79）**：new 预计算 max_position_embeddings 长度的 sin/cos 表（:50-63，inv_freq 按 rope_theta 指数衰减）；apply_rotary_emb_qkv（:66）按 seqlen_offset narrow 出当前段再调 candle_nn::rotary_emb::rope——解码增量时偏移是 KV 复用的关键参数。
- **MLP（:81-112）**：gate/up/down 三 Linear + act_fn，forward 是标准 SwiGLU：`(xs·gate→act) * (xs·up) → down`（:108-110）。
- **Attention（:114-215）**：q/k/v/o 四投影；**kv_cache 是 `Option<(Tensor, Tensor)>` 原始形态**（:126）——不是 kv_cache.rs 的 KvCache 结构体！forward（:155-210）完整注意力七步：投影→reshape/transpose（:167-175）→rope→KV cat 追加（:181-189）→repeat_kv 广播 GQA（:191-193）→scale matmul+mask+softmax（:195-205）→o_proj。
- **DecoderLayer（:217-262）**：pre-Norm residual 双分支（:250-256），标准 Llama 系形状。
- **Model / ModelForCausalLM（:264-402）**：embed→layers→norm（:357-361）；CausalLM 处理 lm_head 的 tie_word_embeddings 分支（:380-384：checkpoint 无 lm_head.weight 就复用 embedding 权重）；forward 末尾 `narrow(1, seq_len-1, 1)`（:395）只取最后 token 过 lm_head——生成循环省词表维大矩阵乘。

## ③ 外部连接（图谱查证）

出边 9 条：Config/Model/ModelForCausalLM 三类节点 + 依赖 candle-core/lib.rs、candle-nn/lib.rs、with_tracing.rs——qwen2.rs 自己不 import 其他模型文件，是叶子。入边 3 条：models/mod.rs（注册）+ 两个 example（gte-qwen 与 qwen 的 main.rs）。with_tracing（:17 的 linear/linear_no_bias/Linear/RmsNorm）是模型间共享的层工厂——名字带 tracing 但本文件并未用其 trace 功能，只是取标准层构造。utils::repeat_kv（:191）来自 crate::utils，GQA 广播的共享实现。

## ④ 数据流：一次 generate 的全链路

1. **加载**：example 里 HF api 下载 → `VarBuilder::from_mmaped_safetensors` → `ModelForCausalLM::new(cfg, vb)`（:378）：vb.pp("model") 进主干（:276），layers 循环 `vb_l.pp(layer_idx)`（:283，usize 下标被 pp 接受）逐层下沉，每个 linear_no_bias 内部 `vb.get((o,i),"weight")` 命中 var_builder 的 MmapedSafetensors。
2. **prefill**：整句 input_ids → `forward(ids, seqlen_offset=0, None)`（:391→:340）：seq_len>1 且无外部 mask → prepare_causal_attention_mask（:297）手工构造下三角+滑窗 mask（:307 `j + sliding_window < i` 判负无穷）；逐层 forward，每层 Attention 把 k/v 存进 kv_cache（:189）。
3. **decode**：单 token 循环，seqlen_offset 递增——rope narrow 到对应段（:73-74），mask 因 seq_len≤1 直接 None（:350-351），KV 经 cat 增长（:184-185）。
4. **采样出口**：logits → LogitsProcessor（generation/mod.rs，不在本文件）→ 下一 token。
5. **量化平行线**：quantized_qwen2.rs 同结构但 Linear→QMatMul（:26-48 feed_forward_w1/w2/w3、attention_wq/wk/wv/wo），权重来自 gguf_file::Content + quantized_var_builder——"同一结构换 VarBuilder"复用模式的另一半。

## ⑤ 设计决策（Rust 惯用法权衡）

**per-layer struct + Vec 而非动态图**：DecoderLayer 持具体字段（self_attn/mlp/两个 norm），forward 手写调用序——没有 PyTorch nn.Sequential 的动态容器，换来编译期结构检查与零开销遍历。代价是每个模型都要手写整套结构（无自动注册），这正是 200 个模型文件存在的原因。

**Option<(Tensor,Tensor)> 当 KV cache**：最原始的可满足式实现——比 kv_cache.rs 的 KvCache/RotatingKvCache 简单，每步 cat 全量复制（O(n²) 累计）。长上下文性能敏感场景应参照 qwen3.rs 的 ConcatKvCache（qwen3.rs:117/:168/:223）。这是"教学清晰度优先于性能"的显式取舍，抄模板时要意识到。

**Arc<RotaryEmbedding> 共享**（:125/:279/:283）：全层共享一份 sin/cos 表，clone 只加引用计数——大 max_position_embeddings 下表可观，Arc 避免每层复制。

**mask 手工构造**：prepare_causal_attention_mask（:297-324）用 Vec<f32> 双循环生成再 from_slice——没有 FlashAttention 融合 mask 路线；candle 的 flash-attn3 在 separate crate，模型文件默认走朴素路径，example 层可换。

**seqlen_offset 显式传参**：不做内部状态记账，forward 无副作用于位置编码——函数式风格让生成循环的控制权留在调用方。

## ⑥ 新人提示

- **坑：文件头 doc 有陈旧表述**。":7 Streaming decode support" 与 ":11 Support for 8-bit quantization" 均名不副实——流式解码靠 StreamingModule（另见 streaming.rs），8-bit 量化在同目录 quantized_qwen2.rs（其文件头 :1-4 原样复制了这套说辞，两处 doc 互相拷贝）。读模型别信 doc 注释，看 struct 字段。
- **坑：滑窗 mask 只在 prefill 生效**。:307 的 sliding_window 判定在 causal mask 里，decode 单步（mask=None）不裁 KV——长序列滑窗模型用本文件会内存涨；要 RotatingKvCache 请看 qwen3/llama 的实现。
- **抄模型入口**：本文件 → with_tracing.rs（linear/RmsNorm 构造）→ candle-nn/ops.rs（softmax_last_dim 等）→ 再对比 llama.rs 看 KvCache 版写法。三步就能独立移植新模型。
- lm_head 分支（:380-384）是 tie_word_embeddings 模型（Qwen2-0.5B/1.5B）跑通的关键，漏写即 CannotFindTensor。
- 生成循环样板在 candle-examples/examples/qwen/main.rs 与 candle-transformers/src/generation/mod.rs（LogitsProcessor）。
