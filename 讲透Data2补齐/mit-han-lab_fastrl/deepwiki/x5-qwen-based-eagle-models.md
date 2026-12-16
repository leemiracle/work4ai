<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · extra page Qwen-based Eagle Models · fetched 2026-11-22 -->

# Qwen-based Eagle Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/config/Eagle-DS-Qwen-7B.json](eagle-train/config/Eagle-DS-Qwen-7B.json)
- [eagle-train/config/Eagle-Qwen2.5-32B.json](eagle-train/config/Eagle-Qwen2.5-32B.json)

</details>



## Purpose and Scope

This document describes the configuration and architecture of Eagle draft models based on the Qwen2 and Qwen2.5 model families. These lightweight models serve as draft heads for speculative decoding during FastRL training and inference. For Llama-based Eagle models, see [Llama-based Eagle Models](#4.4.1). For the general training process, see [Eagle-3 Training](#4.3).

The Qwen-based Eagle models documented here are:
- **Eagle-DS-Qwen-7B**: Based on Qwen2-7B architecture
- **Eagle-Qwen2.5-32B**: Based on Qwen2.5-32B architecture

Both models support Eagle-3 training mode with multi-layer prediction and frequency mapping.

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Model Architecture Overview

```mermaid
graph TB
    subgraph "Base Models"
        Q2_7B["Qwen2-7B<br/>28 layers<br/>3584 hidden size"]
        Q25_32B["Qwen2.5-32B<br/>64 layers<br/>5120 hidden size"]
    end
    
    subgraph "Eagle Draft Models"
        E_Q7B["Eagle-DS-Qwen-7B<br/>1 layer<br/>3584 hidden size<br/>28 attn heads<br/>4 KV heads"]
        E_Q32B["Eagle-Qwen2.5-32B<br/>1 layer<br/>5120 hidden size<br/>40 attn heads<br/>8 KV heads"]
    end
    
    subgraph "Training Mode"
        EAGLE3["Eagle-3 Mode<br/>Multi-layer prediction<br/>Frequency mapping<br/>d2t & t2d vocabs"]
    end
    
    Q2_7B -->|"derives architecture"| E_Q7B
    Q25_32B -->|"derives architecture"| E_Q32B
    
    E_Q7B -->|"supports"| EAGLE3
    E_Q32B -->|"supports"| EAGLE3
    
    subgraph "Configuration Files"
        CFG1["Eagle-DS-Qwen-7B.json"]
        CFG2["Eagle-Qwen2.5-32B.json"]
    end
    
    E_Q7B -.defined by.- CFG1
    E_Q32B -.defined by.- CFG2
```

**Diagram: Qwen-based Eagle Model Derivation**

Both Eagle models inherit their base architecture from their respective Qwen parent models but use only a **single hidden layer** (`num_hidden_layers: 1`). This design choice creates lightweight draft heads optimized for fast token prediction in speculative decoding.

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Eagle-DS-Qwen-7B Configuration

The Eagle-DS-Qwen-7B model is based on the Qwen2-7B architecture and is configured for Eagle-3 training with multi-layer hidden state prediction.

### Architectural Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `architectures` | `["Qwen2ForCausalLM"]` | Model class identifier |
| `hidden_size` | 3584 | Dimension of hidden representations |
| `intermediate_size` | 18944 | FFN intermediate dimension |
| `num_hidden_layers` | 1 | Single-layer draft head |
| `num_attention_heads` | 28 | Number of attention heads |
| `num_key_value_heads` | 4 | GQA with 7:1 ratio |
| `max_position_embeddings` | 131072 | Maximum sequence length |
| `vocab_size` | 152064 | Qwen2 vocabulary size |
| `rope_theta` | 10000 | RoPE base frequency |

### Grouped Query Attention

Eagle-DS-Qwen-7B uses Grouped Query Attention (GQA) with 28 attention heads and 4 key-value heads, resulting in a 7:1 ratio. This architecture reduces memory requirements during inference while maintaining model quality.

```mermaid
graph LR
    subgraph "GQA Configuration: 7:1 Ratio"
        H1["Head 1"]
        H2["Head 2"]
        H3["Head 3"]
        H4["Head 4"]
        H5["Head 5"]
        H6["Head 6"]
        H7["Head 7"]
        H_DOT["..."]
        H28["Head 28"]
        
        KV1["KV Head 1"]
        KV2["KV Head 2"]
        KV3["KV Head 3"]
        KV4["KV Head 4"]
    end
    
    H1 --> KV1
    H2 --> KV1
    H3 --> KV1
    H4 --> KV1
    H5 --> KV1
    H6 --> KV1
    H7 --> KV1
    
    H28 --> KV4
```

**Diagram: Eagle-DS-Qwen-7B Grouped Query Attention Structure**

### Context Window and Sliding Window

The model supports up to 131,072 tokens (`max_position_embeddings`) but has `use_sliding_window: false`, meaning it does not employ sliding window attention despite having `sliding_window: 4096` defined. The `max_window_layers: 28` parameter references the parent model's layer count.

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28]()

---

## Eagle-Qwen2.5-32B Configuration

The Eagle-Qwen2.5-32B model is based on the larger Qwen2.5-32B architecture, providing increased capacity for draft token prediction.

### Architectural Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `architectures` | `["Qwen2ForCausalLM"]` | Model class identifier |
| `hidden_size` | 5120 | Dimension of hidden representations |
| `intermediate_size` | 27648 | FFN intermediate dimension |
| `num_hidden_layers` | 1 | Single-layer draft head |
| `num_attention_heads` | 40 | Number of attention heads |
| `num_key_value_heads` | 8 | GQA with 5:1 ratio |
| `max_position_embeddings` | 131072 | Maximum sequence length |
| `vocab_size` | 152064 | Qwen2 vocabulary size |
| `rope_theta` | 1000000.0 | Extended RoPE base frequency |

### Key Differences from 7B Model

1. **Larger Hidden Size**: 5120 vs. 3584, providing 43% more representational capacity
2. **More Attention Heads**: 40 total heads with 8 KV heads (5:1 ratio) vs. 28 heads with 4 KV heads (7:1 ratio)
3. **Higher RoPE Theta**: 1,000,000 vs. 10,000, enabling better long-context handling
4. **Larger FFN**: 27,648 intermediate size vs. 18,944

### RoPE Configuration

The significantly higher `rope_theta: 1000000.0` (1M) compared to the standard 10K in the 7B model indicates this configuration is optimized for extended context understanding, aligning with Qwen2.5's improvements in long-context capabilities.

**Sources:** [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Architectural Comparison

```mermaid
graph TB
    subgraph "Eagle-DS-Qwen-7B"
        Q7_H["hidden_size: 3584"]
        Q7_A["num_attention_heads: 28"]
        Q7_K["num_key_value_heads: 4"]
        Q7_I["intermediate_size: 18944"]
        Q7_R["rope_theta: 10000"]
        Q7_L["num_hidden_layers: 1"]
    end
    
    subgraph "Eagle-Qwen2.5-32B"
        Q32_H["hidden_size: 5120"]
        Q32_A["num_attention_heads: 40"]
        Q32_K["num_key_value_heads: 8"]
        Q32_I["intermediate_size: 27648"]
        Q32_R["rope_theta: 1000000.0"]
        Q32_L["num_hidden_layers: 1"]
    end
    
    subgraph "Common Parameters"
        C1["max_position_embeddings: 131072"]
        C2["vocab_size: 152064"]
        C3["hidden_act: silu"]
        C4["attention_dropout: 0.0"]
        C5["torch_dtype: float16"]
        C6["use_sliding_window: false"]
    end
```

**Diagram: Parameter Comparison Between Qwen Eagle Models**

### Comparison Table

| Feature | Eagle-DS-Qwen-7B | Eagle-Qwen2.5-32B | Notes |
|---------|------------------|-------------------|-------|
| Hidden Size | 3584 | 5120 | 32B model has 43% more capacity |
| Attention Heads | 28 | 40 | More parallelism in 32B |
| KV Heads | 4 | 8 | Both use GQA, different ratios |
| GQA Ratio | 7:1 | 5:1 | 32B has more KV capacity |
| FFN Size | 18944 | 27648 | Proportional to hidden size |
| RoPE Theta | 10,000 | 1,000,000 | 32B optimized for long context |
| Context Length | 131,072 | 131,072 | Both support extended context |
| Vocabulary | 152,064 | 152,064 | Shared Qwen2 vocabulary |
| Layers | 1 | 1 | Both single-layer draft heads |

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Configuration File Usage

```mermaid
graph LR
    subgraph "Configuration Files"
        CFG_Q7["eagle-train/config/<br/>Eagle-DS-Qwen-7B.json"]
        CFG_Q32["eagle-train/config/<br/>Eagle-Qwen2.5-32B.json"]
    end
    
    subgraph "Training Scripts"
        DG["eagle_datagen.py<br/>mode=eagle3"]
        TR["eagle3_trainer.py"]
        FREQ["generate_freq.py"]
    end
    
    subgraph "Model Artifacts"
        Q7_MODEL["Eagle-DS-Qwen-7B<br/>Qwen2ForCausalLMEagle"]
        Q32_MODEL["Eagle-Qwen2.5-32B<br/>Qwen2ForCausalLMEagle"]
    end
    
    subgraph "Inference Integration"
        SGLANG["SGLang<br/>Adaptive SD"]
        VERL["VeRL<br/>RL Training"]
    end
    
    CFG_Q7 -->|"--model_config"| DG
    CFG_Q32 -->|"--model_config"| DG
    CFG_Q7 -->|"defines arch"| TR
    CFG_Q32 -->|"defines arch"| TR
    
    FREQ -->|"d2t & t2d maps"| TR
    DG -->|"hidden states"| TR
    
    TR --> Q7_MODEL
    TR --> Q32_MODEL
    
    Q7_MODEL --> SGLANG
    Q32_MODEL --> SGLANG
    SGLANG --> VERL
```

**Diagram: Configuration File Integration in Eagle-3 Pipeline**

### Configuration Loading

The JSON configuration files are loaded by:

1. **Data Generation**: `eagle_datagen.py` reads the model config to understand the architecture when extracting hidden states from the base Qwen model
2. **Training**: `eagle3_trainer.py` uses the config to instantiate the single-layer `Qwen2ForCausalLMEagle` model architecture
3. **Inference**: SGLang loads the config to initialize the draft model for speculative decoding during RL rollouts

### Key Configuration Fields

Both models share critical configuration parameters:

- `model_type: "qwen2"`: Identifies the base architecture family
- `bos_token_id: 151643` and `eos_token_id: 151643`: Qwen2-specific tokenizer IDs
- `rms_norm_eps`: 1e-06 (7B) vs. 1e-05 (32B) for RMSNorm stability
- `torch_dtype: "float16"`: Mixed precision training
- `use_cache: true`: Enables KV cache during inference
- `tie_word_embeddings: false`: Separate input and output embeddings

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Eagle-3 Training Mode Support

Both Qwen-based Eagle models are designed for Eagle-3 training, which differs from Eagle-2 by using multi-layer hidden state prediction and frequency mapping.

### Eagle-3 Specific Features

```mermaid
graph TD
    subgraph "Eagle-3 Training Requirements"
        ML["Multi-layer Hidden States<br/>layer 2, middle, n-2, final"]
        FM["Frequency Mapping<br/>d2t & t2d vocabularies"]
        SL["Single-layer Draft Head<br/>num_hidden_layers: 1"]
    end
    
    subgraph "Data Generation"
        BASE["Base Qwen Model<br/>28 or 64 layers"]
        EXTRACT["Extract 4 layers<br/>eagle_datagen.py"]
    end
    
    subgraph "Frequency Generation"
        TRAIN_DATA["Training Dataset"]
        GEN_FREQ["generate_freq.py"]
        FREQ_MAPS["d2t.pt & t2d.pt"]
    end
    
    subgraph "Model Training"
        EAGLE_ARCH["Qwen2ForCausalLMEagle<br/>single layer"]
        TRAINED["Eagle-DS-Qwen-7B or<br/>Eagle-Qwen2.5-32B"]
    end
    
    BASE --> EXTRACT
    EXTRACT --> ML
    
    TRAIN_DATA --> GEN_FREQ
    GEN_FREQ --> FM
    
    ML --> EAGLE_ARCH
    FM --> EAGLE_ARCH
    SL --> EAGLE_ARCH
    
    EAGLE_ARCH --> TRAINED
```

**Diagram: Eagle-3 Training Pipeline for Qwen Models**

### Multi-layer Hidden State Extraction

For Eagle-DS-Qwen-7B (base has 28 layers):
- Layer 2
- Layer 14 (middle)
- Layer 26 (n-2)
- Layer 27 (final)

For Eagle-Qwen2.5-32B (base has 64 layers):
- Layer 2
- Layer 32 (middle)
- Layer 62 (n-2)
- Layer 63 (final)

The single-layer Eagle model learns to predict the next token by aggregating information from these strategically selected layers of the base model.

### Frequency Mapping Purpose

The `d2t` (drafter-to-target) and `t2d` (target-to-drafter) vocabularies optimize the drafter's token space for better alignment with the target model. See [Frequency Mapping for Eagle-3](#4.3.1) for detailed generation instructions.

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:16-16](), [eagle-train/config/Eagle-Qwen2.5-32B.json:16-16]()

---

## Integration with FastRL Training

### Speculative Decoding Pipeline

```mermaid
graph LR
    subgraph "RL Training"
        VERL["VeRL Core<br/>On-policy RL"]
        ROLLOUT["Request Rollout"]
    end
    
    subgraph "SGLang Inference"
        TARGET["Target Model<br/>Qwen2.5-32B-RL"]
        DRAFTER["Eagle-Qwen2.5-32B<br/>Draft Model"]
        SD_LOGIC["Adaptive SD<br/>Enable/Disable"]
    end
    
    subgraph "Configuration"
        EAGLE_CFG["Eagle-Qwen2.5-32B.json<br/>Architecture"]
    end
    
    VERL --> ROLLOUT
    ROLLOUT --> SD_LOGIC
    
    SD_LOGIC -->|"if enabled"| DRAFTER
    DRAFTER -->|"draft tokens"| TARGET
    TARGET -->|"verify & generate"| VERL
    
    SD_LOGIC -->|"if disabled"| TARGET
    TARGET -->|"direct generation"| VERL
    
    EAGLE_CFG -.loads.- DRAFTER
```

**Diagram: Eagle-Qwen Integration in FastRL Inference**

### Model Loading

During FastRL training with Qwen-based models:

1. The target model (e.g., `Qwen2.5-32B-Instruct`) undergoes RL training
2. The corresponding Eagle draft model is loaded using its JSON configuration
3. SGLang's adaptive engine dynamically enables speculative decoding when beneficial
4. The drafter proposes tokens based on its single-layer architecture
5. The target model verifies and continues generation

### Performance Characteristics

The architectural differences between Eagle-DS-Qwen-7B and Eagle-Qwen2.5-32B affect their performance profiles:

- **7B Model**: Lower memory footprint, faster draft generation, suitable for 7B-class targets
- **32B Model**: Higher quality drafts, better acceptance rates with 32B-class targets, more compute required

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Summary

Qwen-based Eagle models provide lightweight draft heads optimized for speculative decoding with Qwen2 and Qwen2.5 base models. Key characteristics:

1. **Single-layer Architecture**: Both models use `num_hidden_layers: 1` for fast inference
2. **Grouped Query Attention**: 7:1 ratio (7B) and 5:1 ratio (32B) reduce KV cache memory
3. **Extended Context**: 131,072 token support with appropriate RoPE configurations
4. **Eagle-3 Support**: Multi-layer hidden state prediction with frequency mapping
5. **Shared Vocabulary**: 152,064 tokens matching Qwen2 tokenizer

These configurations enable efficient speculative decoding during FastRL training, providing up to 3.5x speedup while maintaining lossless on-policy RL guarantees.

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

