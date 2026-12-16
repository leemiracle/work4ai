<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 12 Text Generation and Inference · fetched 2026-11-19 -->

# Text Generation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_attn/models/baichuan.py](flash_attn/models/baichuan.py)
- [flash_attn/models/falcon.py](flash_attn/models/falcon.py)
- [flash_attn/models/llama.py](flash_attn/models/llama.py)
- [flash_attn/utils/generation.py](flash_attn/utils/generation.py)
- [flash_attn/utils/pretrained.py](flash_attn/utils/pretrained.py)
- [tests/models/test_baichuan.py](tests/models/test_baichuan.py)
- [tests/models/test_falcon.py](tests/models/test_falcon.py)
- [tests/models/test_gpt.py](tests/models/test_gpt.py)
- [tests/models/test_gpt_generation_parallel.py](tests/models/test_gpt_generation_parallel.py)
- [tests/models/test_gptj.py](tests/models/test_gptj.py)
- [tests/models/test_llama.py](tests/models/test_llama.py)
- [tests/models/test_opt.py](tests/models/test_opt.py)

</details>



This page covers the text generation utilities in `flash_attn/utils/generation.py`, including the autoregressive decode loop, sampling strategies, KV cache state management, CUDA graph optimization, and speculative decoding. For the KV caching mechanism used inside the attention kernel itself, see [KV Caching Systems](#5.4). For the MHA module and how `InferenceParams` is consumed per layer, see [MHA Module](#7.1).

---

## Overview

The generation system is a self-contained stack in `flash_attn/utils/generation.py` that provides:

- A token-by-token autoregressive decoding loop (`decode`)
- Pluggable sampling strategies (greedy, top-k, top-p)
- A stateful KV cache object (`InferenceParams`) that accumulates key/value tensors across steps
- Optional CUDA graph capture to eliminate Python overhead during the decode phase
- A speculative decoding implementation (`decode_speculative`) using a draft model

Models that want to use this stack inherit from `GenerationMixin` (defined in `generation.py`) and implement `allocate_inference_cache`. The `GPTLMHeadModel` in `flash_attn/models/gpt.py` is the primary model that does this.

```
flash_attn/utils/generation.py   ← all generation primitives live here
flash_attn/modules/mha.py        ← consumes InferenceParams per layer
flash_attn/models/gpt.py         ← GPTLMHeadModel uses GenerationMixin
```

---

## Key Data Structures

### `InferenceParams`

[flash_attn/utils/generation.py:23-41]()

`InferenceParams` is a plain dataclass that holds all mutable state shared across a single generation run.

| Field | Type | Purpose |
|---|---|---|
| `max_seqlen` | `int` | Maximum sequence length allocated for KV cache |
| `max_batch_size` | `int` | Maximum batch size allocated |
| `seqlen_offset` | `int` | Number of tokens already processed; advances each step |
| `batch_size_offset` | `int` | Start index in the batch dimension; used for beam search |
| `key_value_memory_dict` | `dict[int, Tensor]` | Maps layer index → KV cache tensor `(B, max_seqlen, 2, nheads, headdim)` |
| `lengths_per_sample` | `Optional[Tensor]` | Per-sample KV lengths for variable-length batches |

The `reset(max_seqlen, max_batch_size)` method zeroes `seqlen_offset` and `lengths_per_sample` so the same allocated buffers can be reused for a new request (important for CUDA graph replay).

### `DecodingCGCache`

[flash_attn/utils/generation.py:605-614]()

Holds the CUDA graph state for the decode step.

| Field | Purpose |
|---|---|
| `callables` | `dict` mapping `(batch_size, seqlen)` → captured graph callable |
| `mempool` | Shared memory pool across all captured graphs |
| `inference_params` | The `InferenceParams` object whose buffers are baked into the graph |
| `run` | A callable that dispatches to the right graph based on current input shape |

---

## Architecture Diagram

**Generation system components and their relationships**

```mermaid
flowchart TD
    GM["GenerationMixin\n(generation.py)"]
    GLM["GPTLMHeadModel\n(models/gpt.py)"]
    decode["decode()\n(generation.py)"]
    decode_spec["decode_speculative()\n(generation.py)"]
    sample["sample()\n(generation.py)"]
    IP["InferenceParams\n(generation.py)"]
    CGCACHE["DecodingCGCache\n(generation.py)"]
    ugc["update_graph_cache()\n(generation.py)"]
    MHA["MHA._update_kv_cache()\n(modules/mha.py)"]
    FA["flash_attn_with_kvcache()\n(flash_attn_interface.py)"]

    GLM -->|"inherits"| GM
    GM -->|"calls"| decode
    decode -->|"creates/resets"| IP
    decode -->|"calls on each step"| sample
    decode -->|"cg=True: calls"| ugc
    ugc -->|"populates"| CGCACHE
    CGCACHE -->|"holds"| IP
    decode_spec -->|"uses two"| IP
    IP -->|"passed to"| MHA
    MHA -->|"fast path: calls"| FA
```

Sources: [flash_attn/utils/generation.py:98-206](), [flash_attn/utils/generation.py:566-587](), [flash_attn/modules/mha.py:502-540]()

---

## Generation API and Strategies

### `sample`

[flash_attn/utils/generation.py:69-95]()

The `sample` function takes a logits tensor of shape `(batch_size, vocab_size)` and returns a token index tensor of shape `(batch_size,)`.

| `top_k` value | Behavior |
|---|---|
| `1` | Greedy decoding: returns `logits.argmax(dim=-1)` directly |
| `> 1` | Samples from top-k candidates; applies top-p filter if `top_p > 0` |
| `0` | Pure sampling over the full vocabulary (after optional top-p filter) |

Top-k and top-p can be combined: top-k is applied first, then top-p within the top-k set.

Helper functions applied in-place on logits:
- `modify_logits_for_top_k_filtering(logits, top_k)` — sets non-top-k logits to `-inf`
- `modify_logits_for_top_p_filtering(logits, top_p)` — sets cumulative-probability-tail logits to `-inf`

### `decode`

[flash_attn/utils/generation.py:98-206]()

The main generation loop. Decorated with `@torch.inference_mode()`.

**Signature:**
```python
decode(input_ids, model, max_length, top_k=1, top_p=0.0, temperature=1.0,
       eos_token_id=None, teacher_outputs=None, vocab_size=None,
       tensor_parallel=1, cg=False, enable_timing=False)
```

**Parameters:**

| Parameter | Purpose |
|---|---|
| `input_ids` | `(batch, seq_len)` — the prompt tokens |
| `model` | Any model with a `forward(input_ids, position_ids, inference_params, num_last_tokens)` interface |
| `max_length` | Total sequence length to generate (prompt + new tokens) |
| `cg` | If `True`, use CUDA graphs for the decode steps |
| `teacher_outputs` | If provided, forces next tokens from this tensor (for testing) |
| `vocab_size` | Truncates logits to this size (useful when vocab is padded) |
| `tensor_parallel` | Number of tensor-parallel ranks; used to synchronize timing barriers |

**Return value:** `GreedySearchDecoderOnlyOutput` or `SampleDecoderOnlyOutput` with fields:
- `sequences`: `(batch, max_length)` generated token ids
- `scores`: tuple of per-step logits `(batch, vocab_size)`

### `GenerationMixin`

[flash_attn/utils/generation.py:566-586]()

A mixin providing a `generate` method that delegates to `decode`. Subclasses must implement `allocate_inference_cache(batch_size, max_seqlen, dtype)`.

`GPTLMHeadModel` in `flash_attn/models/gpt.py` inherits both `GPTPreTrainedModel` and `GenerationMixin`, and forwards `allocate_inference_cache` calls to each transformer layer.

---

## Decode Loop Internals

**Token-by-token autoregressive decode flow**

```mermaid
sequenceDiagram
    participant C as "caller"
    participant D as "decode()"
    participant M as "model.forward()"
    participant IP as "InferenceParams"
    participant S as "sample()"

    C->>D: "input_ids, max_length"
    D->>IP: "create / reset"
    loop "while not should_stop()"
        D->>M: "forward(tokens, position_ids, inference_params, num_last_tokens=1)"
        M-->>D: "logits (batch, vocab_size)"
        D->>IP: "seqlen_offset += seqlen"
        D->>S: "sample(logits, top_k, top_p, temperature)"
        S-->>D: "next_token (batch,)"
    end
    D-->>C: "sequences, scores"
```

Sources: [flash_attn/utils/generation.py:145-206]()

Key observations:
- On the first step (`seqlen_offset == 0`), the full prompt is processed; subsequent steps process a single new token.
- `position_ids` is set to `seqlen_offset` during decoding steps so the model knows its absolute position.
- The `model.forward` is called with `num_last_tokens=1`, so only the logit for the final token position is computed and returned.
- Stopping conditions: `eos_token_id` encountered in all sequences, or `seqlen_offset >= max_length - 1`.

---

## InferenceParams and KV Cache State

[flash_attn/utils/generation.py:23-41](), [flash_attn/modules/mha.py:344-370]()

Each `MHA` layer reads and writes `InferenceParams.key_value_memory_dict[layer_idx]` to persist KV activations across generation steps.

### Cache allocation

Two allocation paths exist:

1. **Per-model allocation** — `GPTModel.allocate_inference_cache` delegates to each layer's `MHA.allocate_inference_cache`, which allocates a tensor of shape `(batch_size, max_seqlen, 2, num_heads_kv, head_dim)` and stores it in `inference_params.key_value_memory_dict`.

2. **Standalone utility** — `allocate_inference_cache(max_batch_size, max_seqlen, nheads, headdim, layers, device, dtype)` at [flash_attn/utils/generation.py:589-602]() creates the same structure without requiring a model instance.

### KV cache update in MHA

[flash_attn/modules/mha.py:344-370]()

The module-level `_update_kv_cache(kv, inference_params, layer_idx)` writes new KV tensors into the pre-allocated buffer using `seqlen_offset` as the write position and returns a slice up to the current position for use in attention.

For the fast path when `seqlen_offset > 0` and `use_flash_attn` is enabled, `MHA._apply_rotary_update_kvcache_attention` [flash_attn/modules/mha.py:502-540]() fuses rotary application, KV cache write, and attention into a single `flash_attn_with_kvcache` call.

---

## CUDA Graph Optimization

[flash_attn/utils/generation.py:617-700]()

CUDA graphs allow the GPU work for a fixed-shape decode step to be recorded once and replayed with zero Python overhead.

### `update_graph_cache`

**Signature:**
```python
update_graph_cache(model, cache, batch_size, seqlen_og, max_seqlen,
                   decoding_seqlens=(1,), tensor_parallel=1,
                   dtype=None, n_warmups=2)
```

The function:
1. Allocates `InferenceParams` with `max_seqlen` and `max_batch_size = batch_size`.
2. Calls `model.allocate_inference_cache` so the KV buffers are created and baked into the graph.
3. For each `seqlen` in `decoding_seqlens`, performs `n_warmups` warmup runs, then captures a CUDA graph using `torch.cuda.CUDAGraph`.
4. Returns a populated `DecodingCGCache` whose `run` method selects the correct graph by `(batch_size, seqlen)` and replays it.

**When to call it:** Call `update_graph_cache` before the generation loop starts. Pass `cg=True` to `decode` or `decode_speculative` to activate graph replay.

**Constraints for CUDA graph compatibility:**
- Tensor shapes must be static (same batch size and sequence length per replay).
- Input/output tensors must remain at fixed memory addresses (the graph captures pointer values).
- The model must not branch on dynamic conditions inside the captured region.

**Diagram: CUDA graph capture and replay**

```mermaid
flowchart LR
    subgraph "Capture phase (update_graph_cache)"
        W["warmup runs\n(n_warmups=2)"]
        CAP["torch.cuda.CUDAGraph.capture_begin/end"]
        STORE["DecodingCGCache.callables[batch,seqlen]"]
        W --> CAP --> STORE
    end
    subgraph "Replay phase (decode loop)"
        RUN["DecodingCGCache.run(input_ids, position_ids, seqlen_offset)"]
        REPLAY["graph.replay()"]
        OUT["static output buffer"]
        RUN --> REPLAY --> OUT
    end
    STORE --> RUN
```

Sources: [flash_attn/utils/generation.py:617-700]()

---

## Speculative Decoding

[flash_attn/utils/generation.py:268-563]()

Speculative decoding uses a small *draft model* to propose `speculative_lookahead` candidate tokens, which are then verified in a single forward pass of the larger *main model*.

### `decode_speculative`

**Signature:**
```python
decode_speculative(input_ids, model, model_draft, max_length,
                   speculative_lookahead=3, top_k=1, top_p=0.0,
                   temperature=1.0, eos_token_id=None, vocab_size=None,
                   tensor_parallel=1, cg=False, enable_timing=False, debug=False)
```

**Limitations (current implementation):**
- `batch_size` must be 1
- `eos_token_id` is not supported

### `sample_speculative`

[flash_attn/utils/generation.py:209-265]()

Implements Algorithm 1 from the speculative decoding paper (Leviathan et al., 2022).

**Inputs:**

| Argument | Shape | Description |
|---|---|---|
| `logits` | `(batch, seqlen+1, vocab)` | Main model logits for all draft + 1 bonus position |
| `logits_draft` | `(batch, seqlen, vocab)` | Draft model logits for draft tokens |
| `tokens_draft` | `(batch, seqlen)` | Tokens proposed by the draft model |

**Output:**
- `tokens`: `(batch, seqlen+1)` — the accepted tokens plus one resampled token
- `num_generated_tokens`: `(batch,)` — number of valid tokens per sequence (in `[1, seqlen+1]`)

The acceptance criterion per draft token `t`: accept with probability `min(1, p_main(t) / p_draft(t))`. If a token is rejected, resample from the residual distribution `max(0, p_main - p_draft)`.

### Speculative decode loop

```mermaid
sequenceDiagram
    participant L as "decode_speculative()"
    participant D as "model_draft"
    participant M as "model"
    participant SS as "sample_speculative()"

    L->>D: "sample n_spec_tokens tokens autoregressively"
    D-->>L: "tokens_draft, scores_draft"
    L->>M: "forward(concat(last_token, tokens_draft), num_last_tokens=n+1)"
    M-->>L: "logits (batch, n+1, vocab)"
    L->>SS: "sample_speculative(logits, scores_draft, tokens_draft)"
    SS-->>L: "accepted_tokens, num_generated"
    L->>L: "advance seqlen_offset by num_generated"
    L->>L: "repeat until max_length"
```

Sources: [flash_attn/utils/generation.py:373-563]()

---

## Model Integration

### `GPTLMHeadModel` and `GenerationMixin`

[flash_attn/models/gpt.py:577-633]()

`GPTLMHeadModel` inherits from both `GPTPreTrainedModel` and `GenerationMixin`. Its `generate` method is provided by `GenerationMixin` and calls `decode`.

**Code entities involved in generation:**

```mermaid
flowchart LR
    subgraph "flash_attn/models/gpt.py"
        GLHM["GPTLMHeadModel"]
        GPTM["GPTModel"]
        AIC["allocate_inference_cache()"]
    end
    subgraph "flash_attn/utils/generation.py"
        GM["GenerationMixin"]
        GEN["generate()"]
        DEC["decode()"]
        IP["InferenceParams"]
        CGCACHE["DecodingCGCache"]
        UGC["update_graph_cache()"]
    end
    subgraph "flash_attn/modules/mha.py"
        MHA["MHA"]
        UKVCA["_apply_rotary_update_kvcache_attention()"]
        UKVA["_update_kvcache_attention()"]
        UKVC["_update_kv_cache()"]
    end

    GLHM -->|"inherits"| GM
    GM -->|"provides"| GEN
    GEN -->|"calls"| DEC
    DEC -->|"creates"| IP
    DEC -->|"cg=True"| UGC
    UGC -->|"fills"| CGCACHE
    GLHM -->|"contains"| GPTM
    GLHM -->|"implements"| AIC
    GPTM -->|"delegates to layers"| AIC
    IP -->|"passed to each layer"| MHA
    MHA -->|"seqlen_offset>0 + flash_attn"| UKVCA
    MHA -->|"seqlen_offset==0 or no flash_attn"| UKVA
    UKVA -->|"seqlen_offset==0"| UKVC
```

Sources: [flash_attn/models/gpt.py:577-633](), [flash_attn/utils/generation.py:566-602](), [flash_attn/modules/mha.py:496-571]()

### `forward` with `inference_params`

[flash_attn/models/gpt.py:635-669]()

`GPTLMHeadModel.forward` accepts `inference_params` and `num_last_tokens`. When `num_last_tokens > 0`, only the last `num_last_tokens` hidden states are projected to logits, which avoids recomputing logits for tokens already committed to the KV cache.

During tensor-parallel inference, `all_gather_raw` collects partial logits from all ranks before returning.

---

## Summary of Entry Points

| Function / Class | File | Purpose |
|---|---|---|
| `InferenceParams` | `generation.py` | Mutable state bag for a generation run |
| `decode` | `generation.py` | Main autoregressive generation loop |
| `decode_speculative` | `generation.py` | Speculative decoding with draft model |
| `sample` | `generation.py` | Token sampling (greedy / top-k / top-p) |
| `allocate_inference_cache` | `generation.py` | Standalone KV buffer allocation |
| `update_graph_cache` | `generation.py` | CUDA graph capture for decode steps |
| `DecodingCGCache` | `generation.py` | Container for captured CUDA graphs |
| `GenerationMixin` | `generation.py` | Mixin that provides `generate()` to model classes |
| `MHA._update_kv_cache` | `modules/mha.py` | Writes new KV into cache buffer |
| `MHA._apply_rotary_update_kvcache_attention` | `modules/mha.py` | Fused rotary + KV write + attention fast path |

---

