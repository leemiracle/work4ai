<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 11 Model Integration Layer · fetched 2026-11-19 -->

# Model Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_attn/models/gpt.py](flash_attn/models/gpt.py)
- [flash_attn/modules/block.py](flash_attn/modules/block.py)
- [flash_attn/modules/mha.py](flash_attn/modules/mha.py)
- [flash_attn/modules/mlp.py](flash_attn/modules/mlp.py)
- [flash_attn/ops/fused_dense.py](flash_attn/ops/fused_dense.py)
- [tests/modules/test_mlp_parallel.py](tests/modules/test_mlp_parallel.py)

</details>



## Purpose and Scope

The Model Integration Layer provides PyTorch modules that integrate FlashAttention into complete transformer model architectures. It bridges the gap between raw FlashAttention kernels and production-ready models compatible with HuggingFace pretrained weights. This layer handles model construction, configuration management, state dict remapping, and tensor parallelism.

For the underlying FlashAttention APIs, see [FlashAttention-2 Python Interface](#3.1) and [FlashAttention-4 Python Interface](#3.2). For text generation built on these models, see [Text Generation and Inference](#12).

---

## Architecture Overview

The Model Integration Layer consists of three primary subsystems: a **factory system** that constructs components from configurations, **building blocks** that compose attention and MLP layers, and **model classes** that assemble complete transformer architectures.

```mermaid
graph TB
    subgraph "HuggingFace Ecosystem"
        HFConfig["GPT2Config<br/>(HuggingFace)"]
        HFWeights["Pretrained State Dict<br/>(gpt2, meta-llama/*, etc.)"]
    end
    
    subgraph "Configuration Layer"
        ConfigConv["Config Converters:<br/>llama_config_to_gpt2_config<br/>falcon_config_to_gpt2_config<br/>baichuan_config_to_gpt2_config"]
        ExtConfig["Extended Config:<br/>use_flash_attn<br/>rotary_emb_dim<br/>n_head_kv<br/>parallel_block"]
    end
    
    subgraph "Factory System"
        CreateMixer["create_mixer_cls()<br/>gpt.py:62-120"]
        CreateMLP["create_mlp_cls()<br/>gpt.py:123-259"]
        CreateBlock["create_block()<br/>gpt.py:262-308"]
    end
    
    subgraph "Building Blocks"
        MHAModule["MHA / ParallelMHA<br/>mha.py:373-704"]
        MLPModule["Mlp / FusedMLP / GatedMlp<br/>mlp.py:25-136"]
        BlockModule["Block / ParallelBlock<br/>block.py:21-397"]
    end
    
    subgraph "Model Classes"
        GPTModel["GPTModel<br/>gpt.py:409-574"]
        GPTLMHead["GPTLMHeadModel<br/>gpt.py:577-695"]
        Embeddings["GPT2Embeddings<br/>ParallelGPT2Embeddings"]
    end
    
    subgraph "State Dict Remapping"
        RemapGPT["remap_state_dict_hf_gpt2"]
        RemapLlama["remap_state_dict_hf_llama"]
        RemapFalcon["remap_state_dict_hf_falcon"]
        FromPretrained["from_pretrained()<br/>gpt.py:329-376"]
    end
    
    HFConfig --> ConfigConv
    ConfigConv --> ExtConfig
    ExtConfig --> CreateMixer
    ExtConfig --> CreateMLP
    CreateMixer --> MHAModule
    CreateMLP --> MLPModule
    MHAModule --> CreateBlock
    MLPModule --> CreateBlock
    CreateBlock --> BlockModule
    BlockModule --> GPTModel
    GPTModel --> GPTLMHead
    Embeddings --> GPTModel
    
    HFWeights --> FromPretrained
    FromPretrained --> RemapGPT
    FromPretrained --> RemapLlama
    FromPretrained --> RemapFalcon
    RemapLlama --> GPTModel
    
    style ExtConfig fill:#f9f9f9
    style CreateMixer fill:#e8e8e8
    style MHAModule fill:#d4d4d4
    style GPTModel fill:#c0c0c0
```

**Sources**: [flash_attn/models/gpt.py:1-811](), [flash_attn/modules/mha.py:1-900](), [flash_attn/modules/block.py:1-398]()

---

## Core Model Classes

### GPTPreTrainedModel

Base class for all model implementations. Provides the `from_pretrained` class method that handles downloading, state dict remapping, and loading pretrained weights.

```mermaid
graph LR
    subgraph "GPTPreTrainedModel"
        Init["__init__(config)<br/>gpt.py:316-326"]
        FromPretrained["from_pretrained(model_name, config)<br/>gpt.py:329-376"]
    end
    
    subgraph "Model Name Dispatch"
        CheckName{"model_name<br/>prefix?"}
        GPT2Path["gpt2*:<br/>remap_state_dict_hf_gpt2"]
        LlamaPath["meta-llama/*:<br/>remap_state_dict_hf_llama"]
        FalconPath["tiiuae/falcon-*:<br/>remap_state_dict_hf_falcon"]
        GPTJPath["EleutherAI/gpt-j-*:<br/>remap_state_dict_hf_gptj"]
        OPTPath["facebook/opt*:<br/>remap_state_dict_hf_opt"]
        BigCodePath["bigcode/*:<br/>remap_state_dict_hf_bigcode"]
    end
    
    subgraph "Tensor Parallel Sharding"
        ShardCheck{"world_size > 1?"}
        ShardTP["shard_state_dict_tp()<br/>gpt.py:698-811"]
    end
    
    FromPretrained --> CheckName
    CheckName --> GPT2Path
    CheckName --> LlamaPath
    CheckName --> FalconPath
    CheckName --> GPTJPath
    CheckName --> OPTPath
    CheckName --> BigCodePath
    
    GPT2Path --> ShardCheck
    LlamaPath --> ShardCheck
    FalconPath --> ShardCheck
    
    ShardCheck -->|Yes| ShardTP
    ShardCheck -->|No| LoadStateDict["load_state_dict()"]
    ShardTP --> LoadStateDict
```

**Key responsibilities**:
- Validate config is `GPT2Config` instance [gpt.py:318-325]()
- Download pretrained weights via `state_dict_from_pretrained` [gpt.py:349]()
- Dispatch to model-specific state dict remapping based on `model_name` prefix [gpt.py:350-371]()
- Shard state dict for tensor parallelism if `world_size > 1` [gpt.py:372-373]()

**Sources**: [flash_attn/models/gpt.py:311-376]()

### GPTModel

The core transformer model consisting of embeddings, stacked transformer blocks, and final layer norm. Does not include the language modeling head.

**Constructor parameters** [gpt.py:410-485]():
- `config`: `GPT2Config` with extended attributes
- `process_group`: Optional distributed process group for tensor parallelism
- `device`, `dtype`: Factory kwargs for module initialization

**Architecture**:
- `embeddings`: `GPT2Embeddings` or `ParallelGPT2Embeddings` [gpt.py:442-457]()
- `layers`: `nn.ModuleList` of `Block` or `ParallelBlock` created by `create_block` [gpt.py:465-470]()
- `ln_f`: Final LayerNorm or RMSNorm (prenorm only) [gpt.py:483-485]()

**Forward pass** [gpt.py:514-574]():
```
Input: input_ids [batch, seqlen]
1. Embed tokens → hidden_states
2. For each layer:
   - prenorm: Dropout → Add → LN → Mixer/MLP → residual
   - postnorm: Mixer/MLP → Dropout → Add → LN
3. Final LN (if prenorm)
Output: hidden_states [batch, seqlen, hidden_size]
```

**Special features**:
- Residual in fp32 support for mixed precision training [gpt.py:433, 524]()
- Fused dropout + add + LayerNorm operations [gpt.py:476-479]()
- Parallel block mode for GPT-J/GPT-NeoX where attention and MLP run in parallel [gpt.py:439, 526-545]()
- Rotary embedding sharing across layers [gpt.py:472-474]()

**Sources**: [flash_attn/models/gpt.py:409-574]()

### GPTLMHeadModel

Extends `GPTModel` with a language modeling head that projects hidden states to vocabulary logits.

**Components** [gpt.py:578-622]():
- `transformer`: `GPTModel` instance
- `project_out`: Optional projection for OPT-350m architecture [gpt.py:592-595]()
- `lm_head`: `nn.Linear` or `ColumnParallelLinear` [gpt.py:599-611]()

**Weight tying** [gpt.py:624-628]():
- If `tie_word_embeddings=True`, shares `lm_head.weight` with `transformer.embeddings.word_embeddings.weight`

**Forward pass** [gpt.py:635-669]():
- Pass `input_ids` through `transformer`
- Optionally slice last `num_last_tokens` for efficiency during generation
- Apply output projection and scaling for muP [gpt.py:653-656]()
- Project to vocabulary logits
- Handle tensor parallel all-gather during inference [gpt.py:665-667]()

**Sources**: [flash_attn/models/gpt.py:577-695]()

---

## Component Factory System

The factory functions instantiate attention (mixer) and MLP components from configuration, enabling flexible model construction without hardcoded module choices.

### create_mixer_cls

Creates a partial function that instantiates `MHA` or `ParallelMHA` with config-driven parameters.

```mermaid
graph TD
    Config["GPT2Config + Extensions"]
    
    subgraph "Configuration Extraction"
        HeadDim["head_dim = hidden_size // num_attention_heads"]
        SoftmaxScale["softmax_scale = head_dim ** -0.5<br/>(or muP adjusted)"]
        RotaryDim["rotary_emb_dim = rotary_emb_fraction * head_dim"]
        WindowSize["window_size for local attention"]
        NumHeadsKV["num_heads_kv for GQA/MQA"]
    end
    
    subgraph "Module Selection"
        TPCheck{"process_group?"}
        SerialMHA["MHA<br/>mha.py:373"]
        ParallelMHA["ParallelMHA<br/>mha.py:707"]
    end
    
    subgraph "Returned Partial"
        PartialMixer["partial(mha_cls,<br/>num_heads=...,<br/>rotary_emb_dim=...,<br/>use_flash_attn=...,<br/>...)<br/>gpt.py:99-119"]
    end
    
    Config --> HeadDim
    Config --> SoftmaxScale
    Config --> RotaryDim
    Config --> WindowSize
    Config --> NumHeadsKV
    
    HeadDim --> TPCheck
    SoftmaxScale --> TPCheck
    RotaryDim --> TPCheck
    
    TPCheck -->|None| SerialMHA
    TPCheck -->|Not None| ParallelMHA
    
    SerialMHA --> PartialMixer
    ParallelMHA --> PartialMixer
```

**Configuration attributes** [gpt.py:62-119]():

| Attribute | Purpose | Default |
|-----------|---------|---------|
| `head_dim` | Dimension per attention head | `hidden_size // num_attention_heads` |
| `scale_attn_weights` | Enable softmax scaling | True |
| `mup_scale_qk_dot_by_d` | muP QK scaling exponent | False (0.5) |
| `scale_attn_by_inverse_layer_idx` | Layer-wise scale adjustment | False |
| `rotary_emb_fraction` | Fraction of head_dim for rotary | 0.0 |
| `rotary_emb_base` | RoPE theta base | 10000.0 |
| `rotary_emb_interleaved` | Interleaved vs contiguous RoPE | False |
| `use_alibi` | ALiBi positional bias | False |
| `window_size` | Sliding window size | (-1, -1) |
| `use_flash_attn` | Use FlashAttention kernels | False |
| `n_head_kv` | Number of KV heads (GQA/MQA) | None (MHA) |

**Sources**: [flash_attn/models/gpt.py:62-120]()

### create_mlp_cls

Creates a partial function that instantiates MLP modules: `Mlp`, `GatedMlp`, `FusedMLP`, or their parallel variants.

```mermaid
graph TD
    Config["GPT2Config"]
    
    subgraph "Activation Routing"
        ActCheck{"activation_function"}
        Gated["glu / swiglu / geglu"]
        Standard["gelu* / relu / sqrelu"]
    end
    
    subgraph "Fusion Check"
        FusedCheck{"fused_mlp?"}
        FusedDenseCheck{"fused_dense_sqrelu_dense?"}
    end
    
    subgraph "Module Selection"
        GatedMlp["GatedMlp / ParallelGatedMlp<br/>mlp.py:99-191"]
        Mlp["Mlp / ParallelMLP<br/>mlp.py:25-96"]
        FusedMLP["FusedMLP / ParallelFusedMLP<br/>fused_dense.py:531-688"]
        FusedDenseSqrelu["FusedDenseSqreluDense<br/>triton kernel"]
    end
    
    Config --> ActCheck
    ActCheck -->|gated| Gated
    ActCheck -->|standard| Standard
    
    Gated --> GatedMlp
    
    Standard --> FusedCheck
    FusedCheck -->|True| FusedMLP
    FusedCheck -->|False| FusedDenseCheck
    FusedDenseCheck -->|True| FusedDenseSqrelu
    FusedDenseCheck -->|False| Mlp
```

**Module selection logic** [gpt.py:123-259]():

1. **Gated activations** (`glu`, `swiglu`, `geglu`): Use `GatedMlp` or `ParallelGatedMlp` [gpt.py:156-181]()
   - `fc1` has `2 * hidden_features` outputs for gate and value
   - `hidden_features` rounded to `mlp_multiple_of` (default 128)
   - Activation applied to gate, multiplied with value

2. **Fused MLP** (`fused_mlp=True`): Use `FusedMLP` or `ParallelFusedMLP` [gpt.py:219-246]()
   - Fuses `fc1 @ weight1 + bias1`, activation, and `fc2 @ weight2 + bias2` into optimized kernels
   - Supports checkpoint levels 0/1/2 for memory-compute tradeoff
   - Heuristic auto-selection for cuBLASLt algorithm

3. **Fused squared ReLU** (`fused_dense_sqrelu_dense=True`): Use Triton kernel [gpt.py:247-256]()

4. **Standard MLP**: Use `Mlp` or `ParallelMLP` [gpt.py:183-212]()

**Sources**: [flash_attn/models/gpt.py:123-259](), [flash_attn/modules/mlp.py:1-192](), [flash_attn/ops/fused_dense.py:531-688]()

### create_block

Combines mixer and MLP into a `Block` or `ParallelBlock` with normalization and residual connections.

**Block structure**:
```
prenorm=True:
  Dropout → Add → LN → Mixer → Dropout → Add → LN → MLP
  
prenorm=False (postnorm):
  Mixer → Dropout → Add → LN → MLP → Dropout → Add → LN

parallel_block=True (GPT-J, GPT-NeoX):
  Dropout → Add → LN1/LN2 → [Mixer || MLP] → (outputs combined later)
```

**Configuration** [gpt.py:262-308]():
- Instantiates `mixer_cls` and `mlp_cls` from factory functions
- Creates `norm_cls` (LayerNorm or RMSNorm)
- Sets dropout rates: `resid_dropout1` for first layer uses `embd_pdrop`, others use `resid_pdrop`
- Configures `fused_dropout_add_ln` for kernel fusion
- Marks norm parameters for `sequence_parallel` and `shared_params` synchronization

**Sources**: [flash_attn/models/gpt.py:262-308](), [flash_attn/modules/block.py:1-398]()

---

## Transformer Building Blocks

### Block Module

Standard transformer block with sequential mixer (attention) and MLP layers.

```mermaid
graph LR
    subgraph "Prenorm Forward Path"
        Input1["hidden_states, residual"]
        Drop1["dropout1"]
        Add1["residual += dropped"]
        Norm1["norm1(residual)"]
        Mixer["mixer(normed)"]
        Drop2["dropout2"]
        Add2["residual += dropped"]
        Norm2["norm2(residual)"]
        MLP["mlp(normed)"]
        Output1["hidden_states, residual"]
    end
    
    subgraph "Postnorm Forward Path"
        Input2["hidden_states"]
        MixerPost["mixer(hidden_states)"]
        DropPost1["dropout1"]
        AddPost1["add + hidden_states"]
        NormPost1["norm1"]
        MLPPost["mlp"]
        DropPost2["dropout2"]
        AddPost2["add"]
        NormPost2["norm2"]
        Output2["hidden_states"]
    end
    
    Input1 --> Drop1 --> Add1 --> Norm1 --> Mixer
    Mixer --> Drop2 --> Add2 --> Norm2 --> MLP --> Output1
    
    Input2 --> MixerPost --> DropPost1 --> AddPost1 --> NormPost1
    NormPost1 --> MLPPost --> DropPost2 --> AddPost2 --> NormPost2 --> Output2
    
    style Add1 fill:#e8e8e8
    style Add2 fill:#e8e8e8
```

**Fused operations** [block.py:78-82, 132-153]():
When `fused_dropout_add_ln=True`, the sequence `Dropout → Add → LayerNorm` executes in a single Triton kernel, reducing memory bandwidth.

**DropPath** [block.py:70, 75, 132-141]():
Stochastic depth via `StochasticDepth` applied with per-row scaling masks.

**Sources**: [flash_attn/modules/block.py:21-257]()

### ParallelBlock Module

Executes mixer and MLP in parallel, as used in GPT-J, GPT-NeoX, and PaLM architectures.

```mermaid
graph LR
    subgraph "ParallelBlock Forward"
        Input["hidden_states1, hidden_states2, residual"]
        
        subgraph "Fusion"
            Fused["layer_norm_fn:<br/>Dropout → Add → LN1 + LN2<br/>block.py:375-388"]
        end
        
        Normed1["normed1"]
        Normed2["normed2 (or tied to normed1)"]
        
        Mixer["mixer(normed1)"]
        MLP["mlp(normed2)"]
        
        Output["hidden_states1, hidden_states2, residual"]
    end
    
    Input --> Fused
    Fused --> Normed1
    Fused --> Normed2
    Normed1 --> Mixer
    Normed2 --> MLP
    Mixer --> Output
    MLP --> Output
```

**Tied norm** [block.py:290, 365-367, 389-392]():
If `tied_norm=True`, uses a single LayerNorm for both branches, reducing parameters.

**Key difference from standard Block**:
- Mixer and MLP run concurrently on normalized inputs
- Outputs (`hidden_states1`, `hidden_states2`) returned separately
- Next layer adds both outputs to residual before normalizing again

**Sources**: [flash_attn/modules/block.py:259-397]()

### MHA Module

Multi-head attention with optional rotary embeddings, ALiBi, and local/causal masking.

**Initialization parameters** [mha.py:376-401]():

| Parameter | Type | Purpose |
|-----------|------|---------|
| `embed_dim` | int | Total embedding dimension |
| `num_heads` | int | Number of query heads |
| `num_heads_kv` | int | Number of KV heads (for GQA/MQA) |
| `cross_attn` | bool | Cross-attention vs self-attention |
| `rotary_emb_dim` | int | Rotary embedding dimension |
| `use_alibi` | bool | Enable ALiBi positional bias |
| `window_size` | tuple | Sliding window (left, right) |
| `use_flash_attn` | bool | Use FlashAttention kernels |
| `fused_bias_fc` | bool | Fuse QKV projection bias |
| `dwconv` | bool | Depthwise convolution on QKV |

**Architecture** [mha.py:458-481]():
```
Self-attention: Wqkv(x) → QKV [B, S, 3, H, D]
Cross-attention: Wq(x), Wkv(x_kv) → Q, KV
Rotary: Apply rotary embeddings to Q, K
Attention: FlashSelfAttention or SelfAttention (reference)
Output: out_proj(context)
```

**Inference optimizations** [mha.py:502-571]():
- KV cache management via `InferenceParams`
- Fast path `flash_attn_with_kvcache` combining rotary + KV update + attention [mha.py:526-539]()
- Fallback to separate rotary, update, attention steps

**Sources**: [flash_attn/modules/mha.py:373-704]()

### ParallelMHA Module

Tensor parallel variant of MHA with sequence parallelism support.

**Tensor parallel sharding**:
- QKV weights split across `world_size` ranks by head dimension
- Each rank computes attention over its local heads
- Output projection performs reduce-scatter (or all-reduce if not sequence parallel)

**Local head calculation** [mha.py:746-764]():
```python
num_heads_per_rank = get_dim_for_local_rank(num_heads, world_size, rank)
num_heads_kv_per_rank = get_dim_for_local_rank(num_heads_kv, world_size, rank)
qkv_dim = head_dim * (num_heads_per_rank + 2 * num_heads_kv_per_rank)
```

**Sources**: [flash_attn/modules/mha.py:707-900]()

---

## HuggingFace Model Loading

### State Dict Remapping

Each model family (LLaMA, Falcon, GPT-J, etc.) stores weights in different formats. Remapping functions translate HuggingFace state dicts to the internal FlashAttention format.

**Common transformations**:

| HuggingFace Format | FlashAttention Format | Transformation |
|-------------------|----------------------|----------------|
| Separate `q_proj`, `k_proj`, `v_proj` | Fused `Wqkv` | Concatenate along dim 0 |
| `self_attn.o_proj` | `mixer.out_proj` | Rename |
| `mlp.gate_proj`, `mlp.up_proj` | `mlp.fc1` (fused) | Interleave for gated MLP |
| `mlp.down_proj` | `mlp.fc2` | Rename |
| `input_layernorm` | `norm1` | Rename |
| `post_attention_layernorm` | `norm2` | Rename |

**LLaMA example** (simplified from actual implementation):
```python
def remap_state_dict_hf_llama(state_dict, config):
    # Fuse Q, K, V projections
    for l in range(config.num_hidden_layers):
        Wq = state_dict.pop(f"model.layers.{l}.self_attn.q_proj.weight")
        Wk = state_dict.pop(f"model.layers.{l}.self_attn.k_proj.weight")
        Wv = state_dict.pop(f"model.layers.{l}.self_attn.v_proj.weight")
        state_dict[f"transformer.layers.{l}.mixer.Wqkv.weight"] = \
            torch.cat([Wq, Wk, Wv], dim=0)
    
    # Fuse gate and up projections for SwiGLU
    for l in range(config.num_hidden_layers):
        W_gate = state_dict.pop(f"model.layers.{l}.mlp.gate_proj.weight")
        W_up = state_dict.pop(f"model.layers.{l}.mlp.up_proj.weight")
        state_dict[f"transformer.layers.{l}.mlp.fc1.weight"] = \
            rearrange([W_gate, W_up], "two ... -> (two ...)")
```

**Vocab padding** [gpt.py:427-430]():
Models pad vocabulary to multiples of `pad_vocab_size_multiple` (default 1) for efficiency:
```python
vocab_size = math.ceil(config.vocab_size / pad_vocab_size_multiple) * pad_vocab_size_multiple
```

**Sources**: [flash_attn/models/llama.py](), [flash_attn/models/falcon.py](), [flash_attn/models/gptj.py]()

### Configuration Conversion

Converter functions translate model-specific configs to extended `GPT2Config`.

**LLaMA config conversion**:
```python
def llama_config_to_gpt2_config(llama_config):
    return GPT2Config(
        vocab_size=llama_config.vocab_size,
        n_positions=llama_config.max_position_embeddings,
        n_embd=llama_config.hidden_size,
        n_layer=llama_config.num_hidden_layers,
        n_head=llama_config.num_attention_heads,
        n_inner=llama_config.intermediate_size,
        activation_function="swiglu",  # LLaMA uses SwiGLU
        # Extended attributes
        rms_norm=True,
        rotary_emb_fraction=1.0,
        rotary_emb_base=llama_config.rope_theta,
        tie_word_embeddings=False,
        n_head_kv=llama_config.num_key_value_heads,  # GQA
    )
```

**Sources**: [flash_attn/models/llama.py](), [flash_attn/models/falcon.py]()

---

## Tensor Parallelism Support

Tensor parallelism splits model parameters across GPUs to enable training models larger than single-GPU memory.

### Parallelism Strategies

```mermaid
graph TB
    subgraph "Column Parallel (fc1, Wqkv)"
        Input1["x [B, S, D]"]
        AllGather1["all_gather if sequence_parallel<br/>→ [B*world_size, S/world_size, D]"]
        Linear1["Local Linear: [D, D_local]<br/>Each rank has slice of output dim"]
        Output1["y_local [B, S, D_local]"]
    end
    
    subgraph "Row Parallel (fc2, out_proj)"
        Input2["x [B, S, D_local]"]
        Linear2["Local Linear: [D_local, D]"]
        ReduceScatter["reduce_scatter if sequence_parallel<br/>or all_reduce"]
        Output2["y [B, S/world_size, D] or [B, S, D]"]
    end
    
    Input1 --> AllGather1 --> Linear1 --> Output1
    Input2 --> Linear2 --> ReduceScatter --> Output2
    
    style AllGather1 fill:#e8e8e8
    style ReduceScatter fill:#e8e8e8
```

**Sources**: [flash_attn/ops/fused_dense.py:166-247]()

### ColumnParallelLinear

Splits output dimension across ranks. Used for QKV projection and MLP fc1.

**Sharding** [fused_dense.py:178-189]():
```python
world_size = torch.distributed.get_world_size(process_group)
# Split out_features across ranks, handling uneven division
multiple = out_features // multiple_of
div = multiple // world_size
mod = multiple % world_size
# Ranks < mod get (div+1), others get div
local_multiple = div + int(rank < mod)
local_out_features = local_multiple * multiple_of
```

**Forward** [fused_dense.py:193-203]():
1. If `sequence_parallel=True`: all-gather input across sequence dimension
2. Local matmul: `F.linear(x, weight_local, bias_local)`
3. Return local output (no reduction)

**Sources**: [flash_attn/ops/fused_dense.py:166-204]()

### RowParallelLinear

Splits input dimension across ranks. Used for output projection and MLP fc2.

**Sharding** [fused_dense.py:218-235]():
- Similar to `ColumnParallelLinear` but splits `in_features`
- Only rank 0 has bias (avoids redundant bias additions across ranks)

**Forward** [fused_dense.py:239-246]():
1. Local matmul: `F.linear(x_local, weight_local, bias if rank==0 else None)`
2. If `sequence_parallel=True`: reduce-scatter output
3. Else: all-reduce output

**Sources**: [flash_attn/ops/fused_dense.py:206-247]()

### Sequence Parallelism

When `sequence_parallel=True`, the sequence dimension is sharded across ranks:
- Each rank processes `seqlen / world_size` tokens
- `ColumnParallelLinear` does all-gather before computation
- `RowParallelLinear` does reduce-scatter after computation
- Reduces activation memory by `world_size` factor

**Norm parameter synchronization** [gpt.py:486-492, block.py:91-103]():
LayerNorm parameters are marked with special attributes:
- `._shared_params = True`: Synchronize values at initialization
- `._sequence_parallel = True`: All-reduce gradients during backward

**Sources**: [flash_attn/models/gpt.py:414, 486-492](), [flash_attn/modules/block.py:84-103]()

### State Dict Sharding for Tensor Parallel

The `shard_state_dict_tp` function splits a standard state dict into per-rank shards for distributed loading.

```mermaid
graph TB
    subgraph "Vocab Sharding"
        WordEmbed["word_embeddings.weight<br/>[vocab_size, embed_dim]"]
        ShardVocab["Shard dim 0<br/>→ [vocab_size/world_size, embed_dim]"]
        LMHead["lm_head.weight<br/>Same sharding"]
    end
    
    subgraph "QKV Sharding"
        WqkvFull["Wqkv.weight<br/>[3*n_head*head_dim, embed_dim]"]
        RearrangeQKV["Rearrange by heads:<br/>[3, n_head, head_dim, embed_dim]"]
        SliceHeads["Slice heads for rank:<br/>[3, n_head/world_size, head_dim, embed_dim]"]
        MergeQKV["Merge back:<br/>[3*n_head_local*head_dim, embed_dim]"]
    end
    
    subgraph "MLP Sharding"
        FC1["fc1.weight [inner_dim, embed_dim]"]
        ShardFC1["Shard dim 0<br/>→ [inner_dim/world_size, embed_dim]<br/>(or interleaved for gated)"]
        FC2["fc2.weight [embed_dim, inner_dim]"]
        ShardFC2["Shard dim 1<br/>→ [embed_dim, inner_dim/world_size]"]
    end
    
    WordEmbed --> ShardVocab
    ShardVocab --> LMHead
    
    WqkvFull --> RearrangeQKV --> SliceHeads --> MergeQKV
    
    FC1 --> ShardFC1
    FC2 --> ShardFC2
```

**Gated MLP special case** [gpt.py:733-740]():
For `swiglu`/`geglu`, `fc1.weight` is `[2*inner_dim, embed_dim]` (gate and value stacked). Sharding must preserve the interleaving:
```python
x = rearrange(fc1_weight, "(two o) i -> two o i", two=2)
x_shard = x[:, rank*dim:(rank+1)*dim]  # Shard within each of gate/value
fc1_weight_shard = rearrange(x_shard, "two o i -> (two o) i")
```

**GQA/MQA sharding** [gpt.py:742-787]():
When `n_head_kv != n_head`, Wqkv is `[n_head + 2*n_head_kv, head_dim, embed_dim]`. Must shard Q heads and KV heads separately:
```python
n_head_local = get_dim_for_local_rank(n_head, world_size, rank)
n_head_kv_local = get_dim_for_local_rank(n_head_kv, world_size, rank)
Wqkv_shard = torch.cat([
    Wqkv[rank_Q_start:rank_Q_end],      # Q heads
    Wqkv[n_head + rank_KV_start:n_head + rank_KV_end],  # K heads
    Wqkv[n_head+n_head_kv + rank_KV_start:...],         # V heads
])
```

**Sources**: [flash_attn/models/gpt.py:698-811]()

---

## Usage Examples

### Loading a Pretrained LLaMA Model

```python
from transformers import AutoConfig
from flash_attn.models.gpt import GPTLMHeadModel
from flash_attn.models.llama import llama_config_to_gpt2_config

# Convert config
hf_config = AutoConfig.from_pretrained("meta-llama/Llama-2-7b-hf")
config = llama_config_to_gpt2_config(hf_config)
config.use_flash_attn = True
config.fused_mlp = True

# Load pretrained weights
model = GPTLMHeadModel.from_pretrained(
    "meta-llama/Llama-2-7b-hf",
    config,
    device="cuda",
    dtype=torch.bfloat16
)
```

**Sources**: [flash_attn/models/gpt.py:329-376]()

### Building a Custom Model from Config

```python
from transformers import GPT2Config
from flash_attn.models.gpt import GPTLMHeadModel

config = GPT2Config(
    vocab_size=50304,
    n_positions=2048,
    n_embd=768,
    n_layer=12,
    n_head=12,
    n_inner=3072,
    activation_function="gelu_new",
)

# Add FlashAttention extensions
config.use_flash_attn = True
config.fused_mlp = True
config.rotary_emb_fraction = 0.25
config.fused_dropout_add_ln = True
config.residual_in_fp32 = True

model = GPTLMHeadModel(config, device="cuda", dtype=torch.float16)
```

**Sources**: [flash_attn/models/gpt.py:577-622]()

### Tensor Parallel Training

```python
import torch.distributed as dist
from flash_attn.models.gpt import GPTLMHeadModel

dist.init_process_group(backend="nccl")
process_group = dist.new_group()

config.use_flash_attn = True
config.fused_mlp = True
config.sequence_parallel = True

# Load with sharding
model = GPTLMHeadModel.from_pretrained(
    "meta-llama/Llama-2-7b-hf",
    config,
    device="cuda",
    dtype=torch.bfloat16,
    world_size=dist.get_world_size(),
    rank=dist.get_rank(),
    process_group=process_group,
)
```

**Sources**: [flash_attn/models/gpt.py:329-376, 372-373]()

---

## Configuration Reference

### Extended GPT2Config Attributes

These attributes extend the standard HuggingFace `GPT2Config`:

| Attribute | Type | Default | Purpose |
|-----------|------|---------|---------|
| `use_flash_attn` | bool | False | Enable FlashAttention kernels |
| `fused_mlp` | bool | False | Use fused MLP operations |
| `fused_bias_fc` | bool | False | Fuse bias into linear layers |
| `fused_dropout_add_ln` | bool | False | Fuse dropout+add+LN |
| `residual_in_fp32` | bool | False | Accumulate residuals in fp32 |
| `rotary_emb_fraction` | float | 0.0 | Fraction of head_dim for RoPE |
| `rotary_emb_base` | float | 10000.0 | RoPE theta base |
| `rotary_emb_scale_base` | float | None | RoPE scale (for xPos) |
| `rotary_emb_interleaved` | bool | False | Interleaved vs contiguous RoPE |
| `use_alibi` | bool | False | Enable ALiBi biases |
| `window_size` | tuple | (-1, -1) | Sliding window attention |
| `n_head_kv` | int | None | KV heads (None = MHA) |
| `rms_norm` | bool | False | Use RMSNorm instead of LayerNorm |
| `prenorm` | bool | True | Pre-norm vs post-norm |
| `parallel_block` | bool | False | Parallel attention+MLP (GPT-J style) |
| `sequence_parallel` | bool | True | Sequence parallelism for TP |
| `pad_vocab_size_multiple` | int | 1 | Round vocab to multiple |
| `tie_word_embeddings` | bool | True | Share embedding/LM head weights |
| `mup_*` | various | - | muP hyperparameters |

**Sources**: [flash_attn/models/gpt.py:62-119, 410-501]()

---

