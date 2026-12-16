# 10 · tinygrad/llm：原生推理栈——TransformerConfig 全变体表达与 GGUF 直载

> 锚点基于 commit `8e4d972b` 逐行核实；路径省略 `tinygrad/` 前缀。tinygrad/llm 是编译栈最大客户：1076 行的 model.py 要装下 2024-2026 全部主流 LLM 架构变体，靠的是**一份字段极多的 config + 按字段分派的 block 工厂**。

## 一、角色定位

`tinygrad/llm/` 七文件 2876 行构成零依赖推理栈：model.py Transformer 全家（标准/MLA/压缩注意力/SSM 混合）、gguf.py 量化反量化、hf.py HF 直载（仅 glm-dsa）、tokenizer/serve/cli。它是 dogfooding 极致：`python -m tinygrad.llm` 一条命令从 GGUF 直链拉模型到出 token，全程不经 PyTorch。

变体全集在 `TransformerConfig`（model.py:153-211，约 60 字段）：MLA、MoE（专家/门控/分组/hash 层）、SSM 混合、DSA 式稀疏（`indexer/compress_ratios`）、长上下文（sliding_window/yarn）、新型残差（`hc/attn_res`）、PLE 层内词表。`from_gguf` 的全部工作就是把十几种厂商命名空间翻译成这一份 config。

## 二、内部结构

### block 工厂与残差容器

`Transformer.__init__`（:765）逐层组装（:773-781）：MLA 走 `MLATransformerBlock`（:773）、压缩注意力走 `CompressedAttentionBlock`（:780）、`ssm_layers[i]` 为真的层换 `GatedDeltaNetBlock`（:781）；同卡内还按 `sliding_window_pattern`（:776）、`indexer_shared`（:777）、`ple.layer`（:779）、`hash_layers`（:780）逐层 `replace(config, ...)`——**每层局部配置**是"一份 config 表达异构层序列"的关键手法。残差容器三种：`HyperConnection`（:226，双随机矩阵混合多条残差流）、`AttentionResidual`（:213）、`GatedResidual`（:250），子层包成闭包传入——残差策略与子层正交；`FFNBlock.__call__`（:351）内嵌 `@function(precompile=True)` 的 `_run`（:355）。

### 四种注意力实现

`TransformerBlock._attention`（:387-424）标准款：RoPE（:49）+ KV cache（:61）+ causal mask（:76）。`MLATransformerBlock._attention`（:573-606）实现权重吸收：`q_nope @ attn_k_b^T`（:583）与输出侧 `attn @ attn_v_b`（:602）——两个吸收等式就是两行矩阵乘。`CompressedAttentionBlock`（:619-657）是最新代：滑窗 KV 走 `rolling_window`（:635），池化 key 由 `Compressor`（:526）cat 进窗口（:637，:627 注释 CSA=4 倍/HCA=128 倍）；sinks 作额外一列 key（:640）；输出投影分组 LoRA（:642-643）；`Indexer`（:471-524）按 kpool 挂载（:628）算 top-k 分数（:512）。它的 `_reusable_prefix_len`（:629）比标准块苛刻：前缀必须完全等于缓存才可复用（池化状态无法部分复用）。

### GatedDeltaNetBlock：SSM 混合层（:664-762）

kda 分支（:673-679：q/k/v 独立短卷积，`full_rank` 决定 g/f 满秩或低秩）与普通 GDN 分支（:680-685）。`_attention`（:694-760）是全文件最精巧的函数：`start_pos` 绑成**运行时变量**使"位置 0 重置状态"成为同一 JIT 图内的运行时开关（:701-702 注释）；符号 T 时 pad 到 max——"one graph serves every size"（:704-705），pad 步是精确 no-op（:712 注释）；衰减支持 `gate_lower_bound` 有界变体（:716-717）；递推双路径——AMD 调 `gated_delta_prefill` fused kernel（:738-742），否则纯张量 for 循环（:743-754）；conv/recurrent 状态原地写经 `uop.after` 缝进图（:756-758）。

### Transformer 主体：双 JIT 与生成循环

`:791` 注释直说 "we specialize the JIT for prefill and rollout"——两个 `TinyJit` 包同一个 forward，`__call__`（:807-814）按 `resolve(tokens.shape[1] != 1)` 分派（:813）。采样不用 softmax+multinomial，而是 **Gumbel-max**：`(logits/temp - log(-log(uniform))).argmax()`（:805 注释给出等价性证明）——argmax 可融合可 JIT。输出投影只算最后 token（:806）。

`generate`（:1054-1075）是 chunked prefill 生成器：`v_toks` 符号变量绑 chunk 长度（:1057，与 :704 配套）；所有 token 预装进 max_context 长的 buffer 再切（:1061-1069）；`get_start_pos`（:1046-1053）定前缀复用——含 recurrent 块的模型只认"缓存是 prompt 严格前缀"（:1047-1049：递归状态分歧后不可部分复用）；`warmup`（:1043）跑两轮把两张图都编译掉。

### from_gguf：十余架构翻译器（:815-964）

流程是"厂商命名空间 → 统一 config"：`kimi-k31` 改键名并入 `kimi-k3`（:821）；shard>1 按**逐权重规则表**切分（:830-836），KV 头不够切就重复（:828-830）；专家并行按 `ffn_down_exps` 末维整除性自动判定（:843）；kda 系 `ssm_layers` 从 `n_kv_heads` 数组解码（:879-881——每层 KV 头数为 0 即 SSM 层）；RoPE 权重从 interleaved permute 到 half-split（:899-905）；indexer 四套厂商方言特判（:857-868）；`indexer_shared` 在 GLM-5.2+ 1M 上下文时硬编码"0-2 层全量、之后每 4 层一次"（:924-926）。加载 `consume=True, realize=False`（:939）——**权重加载也走惰性图**，REALIZE=1 才 contiguous（:940-942 注释自嘲 "we shouldn't need this, but for now it's faster"）；`from_hf`（:965）只支持 glm-dsa（:969），处理 FP8 块量化 scale 对齐（:998-1003）。

### 周边件

`gguf.py`：`_GGML_QUANT` 类型表（:25 起）+ `ggml_data_to_tensor`（:30）——**量化反量化写在张量算子里**；`GGUFPackedTable`（:251）给 PLE 直映 GGUF entry。`serve.py` 的 `Handler(VizHandler)`（:108）继承 viz 的 Handler——chat 资源借 viz assets 路由（ONBOARDING 勘误钉过的跨包耦合，12 篇展开）。`cli.py:12-32` models 字典 18 条 GGUF 直链（:28 pin 了 revision 防上游改混合量化），`fetch` 兜底本地路径（:88）。

## 三、外部连接

- **向下**：全部计算是 Tensor/UOp——`scaled_dot_product_attention`（:641）、rmsnorm、topk 都进 04-05 篇编译管线；kernels/amd.py 是 AMD 手写 kernel 补丁（`amd_custom_kernels_supported` :1055，无 kernel 时 chunk 退化 1）。
- **向 02 篇**：`generate` 每轮 `realize()`（:1070）触发调度；双 JIT 靠 engine/jit.py 三态重放，`resolve()` 是"值已知"断言。
- **横向**：`nn/state.py` 的 load_state_dict 承担权重装配（:939）。

## 四、数据流

`python -m tinygrad.llm -m qwen3.5:4b`：cli:88 fetch 直链 → :89 from_gguf（qwen3.5 走 SSM 支路 :875-877）→ config → block 组装 → 惰性装载。cli:97 tokenizer；:100-111 jinja2 可用则用模型 chat template，否则 FallbackTemplate（:34-67）。输入 → encode → `generate`：首 chunk 触发 `prefill_jit`，出首 token 后每步 `rollout_jit`——**两张图各编译一次，之后全重放**。`--serve` 时 StreamRouter（:64）分流 reasoning 段；`--benchmark` 打印 tok/s（:129）。

## 五、设计决策

- **一份 config 吞所有架构**：对比 vLLM/SGLang 每架构一文件，tinygrad 选"字段爆炸+工厂分派"。代价是 60 字段认知负担与 from_gguf 越来越多 `if arch ==`；收益是新增架构大多只加翻译规则。
- **Gumbel-max 替代采样**（:805）与**符号 T + pad-to-max 单图全尺寸**（:704）：先问算子能否进图再选数学等价形式——编译器思维反哺模型设计，与双 JIT 构成两级形状特化。
- **recurrent 状态原地写**（:756-758）：SSM 状态缝进图而非拷出拷入——01 篇 UOp 不可变哲学的必要例外。
## 六、新人提示

1. 读模型先读 TransformerConfig（:153-211）再读工厂循环（:765-793），最后按需下钻某一种 block；从 `_attention` 起读会被四种变体淹没。
2. 加新 GGUF 架构先 grep `arch ==` 特判区（:821-868），多数是命名映射；要新 block 类的只有结构性创新（如 PLE）。
3. 前缀复用看 `get_start_pos`（:1046）：SSM 模型 prompt 与缓存一处分歧就整段重算；压缩注意力只认全匹配（:629）。
4. cli 的 models 表数下来 18 条（:13-31），不是传闻的 19——以源码为准；`--model` 也可传本地 GGUF 路径或 HF 目录（glm-dsa only，:969）。
5. serve.py 每连接一线程（:202）、单模型实例串行 generate——并发请求排队而非并行。

---
*understand 流水线 explain 工人 · 外围与工具链组 4/6 · 2026-11-18*
