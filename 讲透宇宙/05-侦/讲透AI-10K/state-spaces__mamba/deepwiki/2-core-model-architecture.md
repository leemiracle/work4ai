<!-- source: DeepWiki mcp.deepwiki.com · repo state-spaces/mamba · page 2 Core Model Architecture · fetched 2026-11-19 -->

# Core Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/distributed/__init__.py](mamba_ssm/distributed/__init__.py)
- [mamba_ssm/distributed/distributed_utils.py](mamba_ssm/distributed/distributed_utils.py)
- [mamba_ssm/models/config_mamba.py](mamba_ssm/models/config_mamba.py)
- [mamba_ssm/models/mixer_seq_simple.py](mamba_ssm/models/mixer_seq_simple.py)
- [mamba_ssm/modules/block.py](mamba_ssm/modules/block.py)
- [mamba_ssm/modules/mamba2_simple.py](mamba_ssm/modules/mamba2_simple.py)

</details>



## Purpose and Scope

This page describes the overall architecture of Mamba models, focusing on the hierarchical composition of components from the top-level `MambaLMHeadModel` down through the `MixerModel` backbone and individual `Block` layers. It covers how these components are instantiated, configured, and connected together to form complete models.

For details on specific block implementations, see:
- [Mamba1 and Mamba2 Blocks](#2.1) — Covers `Mamba`, `Mamba2`, and the SSD concept.
- [Mamba3 Block](#2.2) — Covers the inference-first architecture and RoPE integration.
- [Language Model Implementation](#2.3) — Covers `MambaLMHeadModel`, Hugging Face integration, and `MHA` hybrid layers.

## Architecture Hierarchy

The Mamba model architecture is organized in a hierarchical structure with clear separation of concerns:

```mermaid
graph TB
    subgraph "Top Level - Language Model"
        LM["MambaLMHeadModel<br/>(mixer_seq_simple.py:215)"]
        CONFIG["MambaConfig<br/>(config_mamba.py:5)"]
    end
    
    subgraph "Backbone - Sequence Model"
        MIXER["MixerModel<br/>(mixer_seq_simple.py:118)"]
        EMBED["nn.Embedding<br/>vocab_size → d_model"]
        NORM_F["Final Normalization<br/>LayerNorm/RMSNorm"]
    end
    
    subgraph "Layer Components"
        BLOCK["Block<br/>(block.py:10)"]
        CREATE["create_block()<br/>(mixer_seq_simple.py:29)"]
    end
    
    subgraph "Mixer Options"
        MAMBA1["Mamba<br/>(mamba_simple.py)"]
        MAMBA2["Mamba2<br/>(mamba2.py)"]
        MAMBA3["Mamba3<br/>(mamba3.py)"]
        MHA["MHA<br/>(mha.py)"]
    end
    
    subgraph "Additional Components"
        MLP["GatedMLP<br/>(mlp.py)"]
        NORM["LayerNorm/RMSNorm<br/>Pre-normalization"]
    end
    
    CONFIG --> LM
    LM --> MIXER
    LM --> HEAD["lm_head<br/>nn.Linear<br/>d_model → vocab_size"]
    
    MIXER --> EMBED
    MIXER --> LAYERS["layers: nn.ModuleList"]
    MIXER --> NORM_F
    
    LAYERS --> CREATE
    CREATE --> BLOCK
    
    BLOCK --> MIXER_CLS["mixer_cls"]
    BLOCK --> MLP_CLS["mlp_cls"]
    BLOCK --> NORM_CLS["norm_cls"]
    
    MIXER_CLS --> MAMBA1
    MIXER_CLS --> MAMBA2
    MIXER_CLS --> MAMBA3
    MIXER_CLS --> MHA
    
    MLP_CLS --> MLP
    NORM_CLS --> NORM
```

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:1-310](), [mamba_ssm/models/config_mamba.py:1-19](), [mamba_ssm/modules/block.py:10-41]()

## Component Breakdown

### MambaLMHeadModel

`MambaLMHeadModel` is the top-level class that represents a complete language model. It combines a `MixerModel` backbone with an embedding layer and language modeling head. For more details on LM-specific features like weight loading, see [Language Model Implementation](#2.3).

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `backbone` | `MixerModel` | Processes embedded sequences through blocks [mamba_ssm/models/mixer_seq_simple.py:254]() |
| `lm_head` | `nn.Linear` | Projects hidden states to vocabulary logits [mamba_ssm/models/mixer_seq_simple.py:257]() |
| `config` | `MambaConfig` | Configuration dataclass [mamba_ssm/models/config_mamba.py:5]() |

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:215-310]()

### MixerModel

`MixerModel` is the core backbone that processes sequences through a stack of mixer blocks. It implements a pre-normalization architecture where the residual connection precedes layer normalization [mamba_ssm/models/mixer_seq_simple.py:142-146]().

**Architecture Pattern:**

The model uses a residual-first pattern: `Add → LN → Mixer/MLP`. This enables fused operations for better performance.

```mermaid
graph LR
    INPUT["input_ids"] --> EMBED["embedding"]
    EMBED --> HIDDEN["hidden_states"]
    
    HIDDEN --> LAYER1["Layer 0"]
    LAYER1 --> LAYER2["Layer 1"]
    LAYER2 --> DOTS["..."]
    DOTS --> LAYERN["Layer n-1"]
    
    LAYERN --> NORM["norm_f<br/>(final normalization)"]
    NORM --> OUTPUT["output"]
    
    subgraph "Each Layer (Block)"
        direction TB
        RES["residual"] --> ADD["Add"]
        HS["hidden_states"] --> ADD
        ADD --> PRENORM["Pre-norm"]
        PRENORM --> MIXER["Mixer<br/>(Mamba/Mamba2/Mamba3/MHA)"]
        MIXER --> POSTNORM["Post-norm"]
        POSTNORM --> MLP_COMP["MLP (optional)"]
        MLP_COMP --> OUT["output"]
    end
```

**Key Features:**

- **Fused Add+Norm**: When `fused_add_norm=True`, the addition of residual and layer normalization are fused into a single Triton kernel [mamba_ssm/modules/block.py:57-66]().
- **FP32 Residuals**: When `residual_in_fp32=True`, residual connections are maintained in float32 for numerical stability [mamba_ssm/modules/block.py:54-55]().

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:118-212](), [mamba_ssm/modules/block.py:42-88]()

### Block Creation

The `create_block()` function instantiates individual layers with appropriate mixer and MLP components based on configuration. It supports selecting between "Mamba1" and "Mamba2" via the `ssm_cfg` [mamba_ssm/models/mixer_seq_simple.py:53-61](). Note that Mamba3 blocks use a specialized parameterization covered in [Mamba3 Block](#2.2).

**Configuration Parameters:**

| Parameter | Purpose |
|-----------|---------|
| `d_model` | Hidden dimension size [mamba_ssm/models/mixer_seq_simple.py:30]() |
| `d_intermediate` | MLP intermediate dimension (0 disables MLP) [mamba_ssm/models/mixer_seq_simple.py:67-72]() |
| `attn_layer_idx` | Layer indices that use MHA instead of SSM [mamba_ssm/models/mixer_seq_simple.py:33]() |
| `rms_norm` | Use RMSNorm instead of LayerNorm [mamba_ssm/models/mixer_seq_simple.py:64-66]() |

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:29-82]()

## Configuration Structure

The `MambaConfig` dataclass centralizes all model hyperparameters.

```mermaid
classDiagram
    class MambaConfig {
        +int d_model
        +int d_intermediate
        +int n_layer
        +int vocab_size
        +dict ssm_cfg
        +list attn_layer_idx
        +dict attn_cfg
        +bool rms_norm
        +bool residual_in_fp32
        +bool fused_add_norm
    }
    
    class MixerModel {
        +nn.Embedding embedding
        +nn.ModuleList layers
        +nn.Module norm_f
    }
    
    class MambaLMHeadModel {
        +MambaConfig config
        +MixerModel backbone
        +nn.Linear lm_head
    }
    
    MambaConfig --> MambaLMHeadModel
    MambaLMHeadModel --> MixerModel
```

**Sources:** [mamba_ssm/models/config_mamba.py:1-19]()

## Forward Pass Flow

The forward pass follows a clear data flow from token IDs to logits.

1. **`MambaLMHeadModel.forward`**: Calls the backbone to process the sequence and then projects to logits [mamba_ssm/models/mixer_seq_simple.py:274-284]().
2. **`MixerModel.forward`**: Embeds tokens and iterates through `Block` layers, passing `(hidden_states, residual)` [mamba_ssm/models/mixer_seq_simple.py:190-205]().
3. **`Block.forward`**: Handles residual addition, pre-normalization, the mixer operation (Mamba/MHA), and optional MLP [mamba_ssm/modules/block.py:42-88]().

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:190-212](), [mamba_ssm/modules/block.py:42-88]()

## Weight Initialization

The model uses a specialized initialization scheme adapted from GPT-2 [mamba_ssm/models/mixer_seq_simple.py:85-116]().

- **Embeddings**: Normal initialization with `initializer_range` [mamba_ssm/models/mixer_seq_simple.py:97-98]().
- **Residual Projections**: Weights for `out_proj.weight` and `fc2.weight` are scaled by $1/\sqrt{N_{residuals} \times N_{layers}}$ to account for accumulation on the residual path [mamba_ssm/models/mixer_seq_simple.py:107-115]().

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:86-116]()

## Inference Cache Allocation

For efficient autoregressive generation, models pre-allocate inference caches via `allocate_inference_cache`. This recursively calls the allocation method down to the mixer blocks [mamba_ssm/models/mixer_seq_simple.py:184-188]().

- **MixerModel**: Maps layer indices to their respective block caches [mamba_ssm/models/mixer_seq_simple.py:185-188]().
- **Block**: Delegates cache allocation to the underlying mixer (e.g., Mamba2) [mamba_ssm/modules/block.py:90-91]().

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:184-188](), [mamba_ssm/modules/block.py:90-91]()

---

