<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/MobileLLM · page 5 Configuration System · fetched 2026-11-26 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/1.5B/config.json](configs/1.5B/config.json)
- [configs/125M/config.json](configs/125M/config.json)

</details>



The Configuration System in MobileLLM defines the parameters that control model architecture, tokenization behavior, and generation settings. This page explains how configuration files are organized and used to define model variants from 125M to 1.5B parameters.

For detailed information about specific configuration components, see:
- [Model Configuration](#5.1)
- [Tokenizer System](#5.2)
- [Generation Configuration](#5.3)

## Configuration Directory Structure

MobileLLM organizes configuration files by model size, with each variant having its own directory containing a complete set of configuration files.

### Configuration Directory Organization

```mermaid
graph TD
    Configs["configs/"] --> C125M["125M/"]
    Configs --> C350M["350M/"]
    Configs --> C600M["600M/"]
    Configs --> C1B["1B/"]
    Configs --> C1_5B["1.5B/"]
    
    C125M --> MC125["config.json"]
    C125M --> TC125["tokenizer_config.json"]
    C125M --> TM125["tokenizer.model"]
    C125M --> GC125["generation_config.json"]
    C125M --> ST125["special_tokens_map.json"]
```

Sources: Repository structure shown in repository overview diagram

Each model size directory contains five key files:

| File | Purpose |
|------|---------|
| `config.json` | Defines model architecture parameters |
| `tokenizer_config.json` | Configures tokenizer settings |
| `tokenizer.model` | Contains the trained tokenizer model |
| `generation_config.json` | Controls text generation parameters |
| `special_tokens_map.json` | Maps special tokens to their IDs |

## Model Configuration

The `config.json` file defines the core architecture of each model. This configuration follows the Hugging Face Transformers format for LLaMA-style models. Below is an example from the 125M model:

```json
{
  "architectures": ["LlamaForCausalLM"],
  "hidden_size": 576,
  "intermediate_size": 1536,
  "num_attention_heads": 9,
  "num_key_value_heads": 3,
  "num_hidden_layers": 30,
  "hidden_act": "silu",
  "max_position_embeddings": 2048,
  "vocab_size": 32000
}
```

Sources: [configs/125M/config.json:1-26]()

### Key Model Configuration Parameters

The following diagram illustrates the key parameters in the model configuration:

```mermaid
graph TD
    Config["config.json"] --> Arch["architectures: LlamaForCausalLM"]
    Config --> HS["hidden_size: Controls embedding dimensions"]
    Config --> IS["intermediate_size: FFN layer dimension"]
    Config --> Heads["num_attention_heads: Number of query heads"]
    Config --> KVHeads["num_key_value_heads: Number of key/value heads"]
    Config --> Layers["num_hidden_layers: Transformer stack depth"]
    Config --> Act["hidden_act: Activation function"]
    Config --> Pos["max_position_embeddings: Max sequence length"]
    Config --> Vocab["vocab_size: Tokenizer vocabulary size"]
```

Sources: [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

### Model Scaling Through Configuration

MobileLLM scales from 125M to 1.5B parameters by adjusting these configuration values. The following table shows how key parameters change across model sizes:

| Parameter | 125M | 350M | 600M | 1B | 1.5B |
|-----------|------|------|------|-----|------|
| `hidden_size` | 576 | 768 | 1024 | 1280 | 1600 |
| `intermediate_size` | 1536 | 2048 | 2816 | 3584 | 4352 |
| `num_attention_heads` | 9 | 12 | 16 | 20 | 25 |
| `num_key_value_heads` | 3 | 4 | 4 | 5 | 5 |
| `num_hidden_layers` | 30 | 36 | 42 | 48 | 54 |

Sources: [configs/125M/config.json:9-16](), [configs/1.5B/config.json:9-16]()

## Configuration Loading and Usage

The following diagram illustrates how configuration files are used throughout the model lifecycle:

### Configuration Flow in Model Pipeline

```mermaid
flowchart LR
    subgraph "ConfigFiles"
        MC["config.json"]
        TC["tokenizer_config.json"]
        TM["tokenizer.model"]
        ST["special_tokens_map.json"]
        GC["generation_config.json"]
    end
    
    subgraph "ModelPipeline"
        MI["Model Initialization"]
        TI["Tokenizer Initialization"]
        TD["Text Data"]
        TK["Tokenization"]
        FP["Forward Pass"]
        GEN["Text Generation"]
    end
    
    MC --> MI
    TC --> TI
    TM --> TI
    ST --> TI
    
    TD --> TK
    TI --> TK
    TK --> FP
    MI --> FP
    FP --> GEN
    GC --> GEN
```

Sources: Configuration usage inferred from repository structure and standard Hugging Face Transformers practices

## Configuration to Architecture Mapping

This diagram illustrates how specific configuration parameters map to model components in the LlamaForCausalLM architecture:

### Parameter to Component Mapping

```mermaid
flowchart TD
    subgraph "ConfigParameters"
        VS["vocab_size: 32000"]
        HS["hidden_size: (varies by model)"]
        IS["intermediate_size: (varies by model)"]
        NAH["num_attention_heads: (varies by model)"]
        NKVH["num_key_value_heads: (varies by model)"]
        NHL["num_hidden_layers: (varies by model)"]
        ACT["hidden_act: silu"]
        MPE["max_position_embeddings: 2048"]
    end
    
    subgraph "LlamaForCausalLM"
        EMB["Token Embeddings Layer"]
        ATTN["Multi-head Attention"]
        GQA["Grouped-Query Attention"]
        FFN["Feed-Forward Network"]
        ROPE["Rotary Position Encoding"]
        NORM["RMSNorm Layers"]
        LMH["Language Model Head"]
    end
    
    VS --> EMB
    HS --> EMB
    HS --> ATTN
    HS --> FFN
    HS --> LMH
    IS --> FFN
    NAH --> ATTN
    NAH --> GQA
    NKVH --> GQA
    NHL --> ATTN
    NHL --> FFN
    NHL --> NORM
    ACT --> FFN
    MPE --> ROPE
```

Sources: [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

## Special Configuration Features

### Grouped-Query Attention

MobileLLM uses Grouped-Query Attention (GQA), defined by the ratio between `num_attention_heads` and `num_key_value_heads`:
- 125M model: 9:3 ratio (3 query heads share 1 key/value head)
- 1.5B model: 25:5 ratio (5 query heads share 1 key/value head)

This approach reduces computation and memory requirements during inference while maintaining model quality.

Sources: [configs/125M/config.json:14-16](), [configs/1.5B/config.json:14-16]()

### Deep and Thin Architecture

The configuration parameters reveal MobileLLM's "deep and thin" architectural approach:
- More transformer layers (`num_hidden_layers`)
- Smaller hidden dimensions (`hidden_size`)

This design choice differs from typical architectures at the same parameter count and contributes to MobileLLM's efficiency.

Sources: [configs/125M/config.json:9-15](), [configs/1.5B/config.json:9-15]()

---

