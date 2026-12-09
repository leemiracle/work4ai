<!-- source: DeepWiki mcp.deepwiki.com · repo goombalab/hnet · page 4 Configuration System · fetched 2026-11-28 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/hnet_2stage_XL.json](configs/hnet_2stage_XL.json)
- [hnet/models/config_hnet.py](hnet/models/config_hnet.py)

</details>



This document explains how H-Net models are configured and parameterized through the configuration system. The configuration system defines the architectural parameters, model dimensions, and component-specific settings that control how H-Net models are constructed and behave.

For detailed information about the configuration classes themselves, see [Configuration Classes](#4.1). For information about specific model variants and their configurations, see [Model Variants](#4.2). For understanding how these configurations are used in the core architecture, see [Architecture](#3).

## Configuration Architecture

H-Net uses a hierarchical configuration system built on Python dataclasses that define model architecture, attention mechanisms, and state space model parameters.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        HNetConfig["HNetConfig<br/>Main Configuration"]
        AttnConfig["AttnConfig<br/>Attention Parameters"]
        SSMConfig["SSMConfig<br/>State Space Model Parameters"]
    end
    
    subgraph "Core Parameters"
        arch_layout["arch_layout<br/>Architecture Definition"]
        d_model["d_model<br/>Model Dimensions"]
        d_intermediate["d_intermediate<br/>FFN Dimensions"]
        vocab_size["vocab_size<br/>Vocabulary Size"]
        tie_embeddings["tie_embeddings<br/>Embedding Tying"]
    end
    
    subgraph "Attention Parameters"
        num_heads["num_heads<br/>Multi-Head Attention"]
        rotary_emb_dim["rotary_emb_dim<br/>Rotary Embedding Dims"]
        window_size["window_size<br/>Attention Window"]
    end
    
    subgraph "SSM Parameters"
        d_conv["d_conv<br/>Convolution Dimension"]
        expand["expand<br/>Expansion Factor"]
        d_state["d_state<br/>State Dimension"]
        chunk_size["chunk_size<br/>Chunking Size"]
    end
    
    HNetConfig --> arch_layout
    HNetConfig --> d_model
    HNetConfig --> d_intermediate
    HNetConfig --> vocab_size
    HNetConfig --> tie_embeddings
    HNetConfig --> AttnConfig
    HNetConfig --> SSMConfig
    
    AttnConfig --> num_heads
    AttnConfig --> rotary_emb_dim
    AttnConfig --> window_size
    
    SSMConfig --> d_conv
    SSMConfig --> expand
    SSMConfig --> d_state
    SSMConfig --> chunk_size
```

Sources: [hnet/models/config_hnet.py:5-32]()

## Configuration Flow

The configuration system flows from JSON configuration files to model instantiation through the configuration classes. The `arch_layout` field is particularly important as it defines the recursive nesting of the model.

```mermaid
graph LR
    subgraph "JSON Configuration"
        JSON["hnet_2stage_XL.json"]
    end
    
    subgraph "Code Entity Space"
        HNetConfig["HNetConfig"]
        AttnConfig["AttnConfig"]
        SSMConfig["SSMConfig"]
    end
    
    subgraph "Model Space"
        HNet["HNet Class"]
        HNetForCausalLM["HNetForCausalLM Class"]
    end
    
    JSON -- "parsed into" --> HNetConfig
    HNetConfig -- "contains" --> AttnConfig
    HNetConfig -- "contains" --> SSMConfig
    HNetConfig -- "initializes" --> HNet
    HNet -- "wrapped by" --> HNetForCausalLM
```

Sources: [configs/hnet_2stage_XL.json:1-18](), [hnet/models/config_hnet.py:6-31]()

## Configuration Parameters

### Core Model Parameters
The `HNetConfig` class serves as the primary entry point for model definition.

| Parameter | Type | Description |
|-----------|------|-------------|
| `arch_layout` | `List[Union[str, List]]` | Defines the hierarchical architecture layout (e.g., `["m4", ["T1m4", ["T27"], "m4T1"], "m4"]`) |
| `d_model` | `List[int]` | Model dimensions for each hierarchy stage |
| `d_intermediate` | `List[int]` | Intermediate dimensions for FFNs; `0` indicates no FFN is used |
| `vocab_size` | `int` | Vocabulary size (default: 256 for ByteTokenizer) |
| `tie_embeddings` | `bool` | Whether to tie input and output embeddings |

Sources: [hnet/models/config_hnet.py:23-31](), [configs/hnet_2stage_XL.json:2-5]()

### Attention Configuration
Defined in the `AttnConfig` dataclass, these parameters control the behavior of `CausalMHA` layers.

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_heads` | `List` | Number of attention heads per stage |
| `rotary_emb_dim` | `List` | Rotary embedding dimensions per stage |
| `window_size` | `List` | Attention window sizes; `-1` indicates global attention |

Sources: [hnet/models/config_hnet.py:6-11](), [configs/hnet_2stage_XL.json:12-16]()

### State Space Model Configuration
Defined in the `SSMConfig` dataclass, these parameters are passed to the `Mamba2Wrapper` and underlying kernels.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `d_conv` | `int` | 4 | Convolution dimension |
| `expand` | `int` | 2 | Expansion factor |
| `d_state` | `int` | 128 | State dimension |
| `chunk_size` | `int` | 256 | Internal chunking size for Mamba kernels |

Sources: [hnet/models/config_hnet.py:14-20](), [configs/hnet_2stage_XL.json:6-11]()

## Model Variants

H-Net supports multiple model variants defined through different configuration files. The variants differ primarily in their `arch_layout` and scaling parameters.

- **1-stage**: A single hierarchical stage (e.g., one level of chunking/dechunking).
- **2-stage**: Dual hierarchical stages for deeper temporal abstraction (e.g., `hnet_2stage_XL`).
- **L (Large)**: Compute-matched to GPT-3 Large architectures.
- **XL (Extra Large)**: Compute-matched to GPT-3 XL architectures.
- **Specialized**: Variants for Chinese language and Code (GitHub) data.

For a complete list of variants and their specific `arch_layout` structures, see [Model Variants](#4.2).

Sources: [configs/hnet_2stage_XL.json:2-4]()

---

