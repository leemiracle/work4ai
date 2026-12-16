<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · extra page Model Module and Decoding (2.5 torch) · fetched 2026-11-24 -->

# Model Module and Decoding (2.5 torch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py](src/timesfm/timesfm_2p5/timesfm_2p5_flax.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py](src/timesfm/timesfm_2p5/timesfm_2p5_torch.py)
- [tests/test_force_flip_invariance.py](tests/test_force_flip_invariance.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)

</details>



## Purpose and Scope

This document details the internal architecture and operational mechanics of the `TimesFM_2p5_200M_torch_module` class and its compiled decode wrapper (`_compiled_decode`) within the TimesFM 2.5 PyTorch backend. It covers the core neural network forward pass, prefill phase, autoregressive decoding loop, checkpoint loading, and post-processing features including force flip invariance, continuous quantile head handling, and quantile crossing fixes.

For architectural details on transformer components, see [src/timesfm/torch/transformer.py]() and [src/timesfm/torch/dense.py](). For configuration schemas, see [src/timesfm/configs.py]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:36-464]()

---

## Module Architecture Overview

The `TimesFM_2p5_200M_torch_module` is a PyTorch `nn.Module` defining the 200M parameter model layers, structural constants, stateful checkpoint loading, and step-level tensor transformations.

### System to Code Entity Mapping: Module Structure

```mermaid
graph TB
    subgraph "Natural Language: Module Definition"
        INIT["__init__ Method"]
        TOK["Tokenizer Block"]
        STACK["Transformer Stack"]
        PROJ["Output Projections"]
    end

    subgraph "Code Entity Space: src/timesfm/timesfm_2p5/timesfm_2p5_torch.py"
        C_INIT["TimesFM_2p5_200M_torch_module.__init__()"]
        C_TOK["self.tokenizer = dense.ResidualBlock()"]
        C_STACK["self.stacked_xf = nn.ModuleList()"]
        C_PROJ1["self.output_projection_point = dense.ResidualBlock()"]
        C_PROJ2["self.output_projection_quantiles = dense.ResidualBlock()"]
    end

    INIT --> C_INIT
    TOK --> C_TOK
    STACK --> C_STACK
    PROJ --> C_PROJ1
    PROJ --> C_PROJ2
```

**Key Structural Attributes:**
- `self.p`: Input patch length (`32`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:45]()
- `self.o`: Output patch length (`128`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:46]()
- `self.os`: Output quantile length (`1024`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:47]()
- `self.m`: Number of output patches per decode step (`o // p = 4`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:48]()
- `self.x`: Number of stacked layers (`20`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:49]()
- `self.h`: Number of attention heads (`16`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:50]()
- `self.md`: Model dimensions (`1280`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:51]()
- `self.hd`: Head dimensionality (`80`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:52]()
- `self.q`: Quantile outputs (`9 + 1 = 10`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:53]()
- `self.aridx`: Autoregressive index (`5`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:54]()

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:36-78]()

---

## Forward Pass Mechanics

The `forward()` method evaluates a batch of input patches and masks through the tokenization block, the stacked transformer layers, and the output projection heads.

```mermaid
graph LR
    subgraph "Inputs"
        IN["inputs"]
        MASK["masks"]
    end

    subgraph "Code Execution"
        CAT["torch.cat(dim=-1)<br/>tokenizer_inputs"]
        TOK["self.tokenizer()<br/>ResidualBlock"]
        XF["for i, layer in enumerate(self.stacked_xf)<br/>layer(output_embeddings, ...)<br/>util.DecodeCache"]
        PROJ_TS["self.output_projection_point()"]
        PROJ_QS["self.output_projection_quantiles()"]
    end

    IN --> CAT
    MASK --> CAT
    CAT --> TOK
    TOK --> XF
    XF --> PROJ_TS
    XF --> PROJ_QS
```

**Implementation Steps:**
1. Concatenates `inputs` and `masks` along the last dimension to create a tokenization tensor [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:92]().
2. Projects the tokenized input via `self.tokenizer` into `input_embeddings` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:93]().
3. Iterates through each transformer block in `self.stacked_xf`, updating cache states if `decode_caches` are provided [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:100-104]().
4. Projects final embeddings into point forecasts (`output_ts`) and quantile spreads (`output_quantile_spread`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:105-106]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:86-113]()

---

## Two-Phase Decode Mechanism (Prefill and Autoregressive Loop)

The `decode()` method handles generation via a parallel context prefill phase followed by an iterative autoregressive generation loop.

```mermaid
graph TB
    subgraph "Prefill Phase"
        P1["Reshape inputs/masks into patches"]
        P2["Compute running stats: util.update_running_stats()"]
        P3["Normalize with RevIN (reverse=False)"]
        P4["Initialize util.DecodeCache objects for x layers"]
        P5["Run model forward pass on context"]
        P6["Denormalize outputs via RevIN (reverse=True)"]
    end

    subgraph "Autoregressive Phase"
        AR1["Extract median output at self.aridx"]
        AR2["Reshape and update running stats"]
        AR3["Normalize new patch via RevIN"]
        AR4["Execute forward pass with cached keys/values"]
        AR5["Denormalize and append step output"]
    end

    P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> AR1
    AR1 --> AR2 --> AR3 --> AR4 --> AR5
    AR5 --> AR1
```

### Prefill Phase
- Computes running mean (`mu`) and standard deviation (`sigma`) patch-by-patch using `util.update_running_stats` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:135-140]().
- Allocates `util.DecodeCache` structures for all layers to store key/value states [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:144-164]().
- Normalizes inputs using RevIN (`reverse=False`) and runs the forward pass [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:166-170]().
- Denormalizes outputs using `revin(..., reverse=True)` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:171-178]().

### Autoregressive Loop
- Runs for `num_decode_steps` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:184]().
- Feeds the model the median point forecast from the previous step (`self.aridx`), tracking running statistics incrementally [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:182-197]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:115-225]()

---

## Checkpoint Loading

The `load_checkpoint()` function loads safetensors model weights into the module [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:79-85]().

```mermaid
graph LR
    PATH["Checkpoint Path"] --> LOAD["safetensors.torch.load_file()"]
    LOAD --> STATE["self.load_state_dict(strict=True)"]
    STATE --> TO_DEV["self.to(self.device)"]
    TO_DEV --> EVAL["self.eval()"]
```

1. Reads tensor dict from `path` using `load_file` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:81]().
2. Applies state dictionary to the PyTorch module [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:82]().
3. Moves module to target device and sets `eval()` mode [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:83-84]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:79-85]()

---

## Compiled Decode Wrapper and Post-Processing Fixes

The wrapper class `TimesFM_2p5_200M_torch` compiles `_compiled_decode` to apply various post-processing configurations, such as force flip invariance, continuous quantile heads, and quantile crossing fixes.

### System to Code Entity Mapping: Post-Processing

```mermaid
graph TB
    subgraph "Natural Language: Post-Processing Flags"
        F_INVARIANT["Force Flip Invariance"]
        C_QUANT["Continuous Quantile Head"]
        Q_CROSS["Quantile Crossing Fixes"]
        POS_CLIP["Positive Value Inference"]
    end

    subgraph "Code Entity Space: _compiled_decode"
        I_FLIP["forecast(-inputs) & -_flip_quantile(forecast(inputs)) averaging"]
        I_QUANT["Interpolation over self.os outputs"]
        I_CROSS["Monotonic sorting clamp along quantile dimension"]
        I_POS["torch.clamp(min=0.0) when infer_is_positive=True"]
    end

    F_INVARIANT --> I_FLIP
    C_QUANT --> I_QUANT
    Q_CROSS --> I_CROSS
    POS_CLIP --> I_POS
```

### Force Flip Invariance
When `force_flip_invariance=True`, the wrapper executes inference on both `inputs` and `-inputs`, averaging the negated negative forecast with the positive forecast to ensure symmetry [tests/test_force_flip_invariance.py:32-73]() [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:408-420]().

### Continuous Quantile Head & Quantile Crossing Fixes
- **Continuous Quantile Head**: Uses the expanded quantile spread head (`self.os = 1024`) when `use_continuous_quantile_head=True` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:422-428]().
- **Quantile Crossing Fix**: When `fix_quantile_crossing=True`, quantile outputs are sorted along the quantile dimension to enforce monotonicity ($q_1 \le q_2 \le \dots \le q_9$) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:437-449]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:329-464](), [tests/test_force_flip_invariance.py:32-73]()

---

