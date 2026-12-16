<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · extra page Llama-based Eagle Models · fetched 2026-11-22 -->

# Llama-based Eagle Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/config/Eagle-Llama-3-8B-Instruct.json](eagle-train/config/Eagle-Llama-3-8B-Instruct.json)
- [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json](eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json)
- [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json](eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json)

</details>



## Purpose and Scope

This page documents the configuration and architecture of Eagle draft models based on the Llama family (Llama 3, Llama 3.1, and Llama 3.3). These configurations define the lightweight speculative decoding models that accelerate inference during FastRL training.

For Qwen-based Eagle models, see [Qwen-based Eagle Models](#4.4.2). For the training process, see [Eagle-2 Training](#4.2) and [Eagle-3 Training](#4.3). For general Eagle system overview, see [Eagle Model Training System](#4).

## Overview

The FastRL repository provides three pre-configured Llama-based Eagle models, each corresponding to a different base model generation. All three share the same fundamental architectural pattern: they are single-layer transformer models that serve as draft heads for speculative decoding, predicting continuation tokens based on the base model's hidden states.

```mermaid
graph TB
    subgraph "Base Models"
        B1["meta-llama/Meta-Llama-3-8B-Instruct<br/>32 layers, 8K context"]
        B2["meta-llama/Meta-Llama-3.1-8B-Instruct<br/>32 layers, 131K context"]
        B3["meta-llama/Llama-3.3-70B-Instruct<br/>80 layers, 131K context"]
    end
    
    subgraph "Eagle Draft Models"
        E1["Eagle-Llama-3-8B-Instruct<br/>1 layer, 8K context"]
        E2["Eagle-Llama-3.1-8B-Instruct<br/>1 layer, 131K context"]
        E3["Eagle-Llama-3.3-70B-Instruct<br/>1 layer, 131K context"]
    end
    
    subgraph "Configuration Files"
        C1["eagle-train/config/<br/>Eagle-Llama-3-8B-Instruct.json"]
        C2["eagle-train/config/<br/>Eagle-Llama-3.1-8B-Instruct.json"]
        C3["eagle-train/config/<br/>Eagle-Llama-3.3-70B-Instruct.json"]
    end
    
    B1 -.derives.-> E1
    B2 -.derives.-> E2
    B3 -.derives.-> E3
    
    E1 --> C1
    E2 --> C2
    E3 --> C3
    
    C1 -.loaded by.-> T["LlamaForCausalLM<br/>LlamaForCausalLMEagle<br/>LlamaModelEagle3"]
    C2 -.loaded by.-> T
    C3 -.loaded by.-> T
```

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json]()

## Configuration Comparison

The following table summarizes the key architectural parameters across all three Llama-based Eagle models:

| Parameter | Eagle-Llama-3-8B | Eagle-Llama-3.1-8B | Eagle-Llama-3.3-70B |
|-----------|------------------|--------------------|--------------------|
| **Architecture** | `LlamaForCausalLM` | `LlamaForCausalLM` | `LlamaForCausalLM` |
| **Hidden Size** | 4096 | 4096 | 8192 |
| **Intermediate Size** | 14336 | 14336 | 28672 |
| **Num Hidden Layers** | 1 | 1 | 1 |
| **Num Attention Heads** | 32 | 32 | 64 |
| **Num KV Heads** | 8 | 8 | 8 |
| **Head Dim** | 128 (implicit) | 128 (implicit) | 128 (explicit) |
| **GQA Ratio** | 4:1 | 4:1 | 8:1 |
| **Vocab Size** | 128256 | 128256 | 128256 |
| **Max Position Embeddings** | 8192 | 131072 | 131072 |
| **RoPE Scaling** | null | llama3 (8.0x) | llama3 (8.0x) |
| **RoPE Theta** | 500000.0 | 500000.0 | 500000.0 |
| **BOS Token ID** | 128000 | 128000 | 128000 |
| **EOS Token ID** | 128001 | [128001, 128008, 128009] | [128001, 128008, 128009] |
| **Hidden Act** | silu | silu | silu |
| **Attention Bias** | false | false | false |
| **MLP Bias** | N/A | false | false |

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:1-27](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:1-38](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:1-39]()

## Architecture Deep Dive

### Single-Layer Design

All Llama-based Eagle models use `num_hidden_layers: 1`, making them extremely lightweight compared to their base models (which have 32 or 80 layers). This single-layer architecture is intentional:

```mermaid
graph LR
    subgraph "Base Model Forward Pass"
        I1["Input Tokens"] --> L1["Layers 1-N"]
        L1 --> H1["Hidden States<br/>from Strategic Layers"]
    end
    
    subgraph "Eagle Draft Model"
        H1 --> E1["Single Eagle Layer"]
        E1 --> V1["Vocab Projection"]
        V1 --> D1["Draft Tokens"]
    end
    
    subgraph "Speculative Decoding"
        D1 --> V2["Verification by<br/>Base Model"]
        V2 --> A1["Accept/Reject<br/>Draft Tokens"]
    end
```

The Eagle model operates as a **draft head** rather than a standalone language model. It takes hidden states from the base model and produces draft continuations. Since verification is always performed by the base model, the Eagle model only needs to be "good enough" to produce plausible candidates, not perfect predictions.

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:16](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:21](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:22]()

### Grouped Query Attention (GQA)

All configurations use Grouped Query Attention with different ratios:

- **Eagle-Llama-3-8B and 3.1-8B**: 32 attention heads, 8 KV heads (4:1 ratio)
- **Eagle-Llama-3.3-70B**: 64 attention heads, 8 KV heads (8:1 ratio)

```mermaid
graph TB
    subgraph "Eagle-Llama-3-8B / 3.1-8B GQA"
        Q1["32 Query Heads"] --> G1["Group 1<br/>4 Q heads"]
        Q1 --> G2["Group 2<br/>4 Q heads"]
        Q1 --> G3["..."]
        Q1 --> G8["Group 8<br/>4 Q heads"]
        
        K1["8 KV Heads"] --> KV1["KV Head 1"]
        K1 --> KV2["KV Head 2"]
        K1 --> KV3["..."]
        K1 --> KV8["KV Head 8"]
        
        G1 -.shares.-> KV1
        G2 -.shares.-> KV2
        G8 -.shares.-> KV8
    end
    
    subgraph "Eagle-Llama-3.3-70B GQA"
        Q2["64 Query Heads"] --> GG1["Group 1<br/>8 Q heads"]
        Q2 --> GG2["Group 2<br/>8 Q heads"]
        Q2 --> GG3["..."]
        Q2 --> GG8["Group 8<br/>8 Q heads"]
        
        K2["8 KV Heads"] --> KKV1["KV Head 1"]
        K2 --> KKV2["KV Head 2"]
        K2 --> KKV3["..."]
        K2 --> KKV8["KV Head 8"]
        
        GG1 -.shares.-> KKV1
        GG2 -.shares.-> KKV2
        GG8 -.shares.-> KKV8
    end
```

The use of GQA reduces the KV cache size while maintaining model capacity. For Eagle models, this is particularly important since they must fit in memory alongside the much larger base model during speculative decoding.

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:15-17](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:20-22](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:21-23]()

## Model-Specific Details

### Eagle-Llama-3-8B-Instruct

This is the base Eagle configuration for the original Llama 3 8B Instruct model.

**Key Characteristics:**
- `max_position_embeddings: 8192` - Standard 8K context window
- `rope_scaling: null` - No RoPE scaling applied
- Single `eos_token_id: 128001` - Simple end-of-sequence handling
- Configuration file: [eagle-train/config/Eagle-Llama-3-8B-Instruct.json]()

**Use Case:** Training on datasets with short to medium-length conversations (up to 8K tokens). This is the most memory-efficient configuration.

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:1-27]()

### Eagle-Llama-3.1-8B-Instruct

This configuration extends Eagle support to Llama 3.1, which introduced significantly longer context windows.

**Key Characteristics:**
- `max_position_embeddings: 131072` - Extended 128K context window
- `rope_scaling` with `llama3` type and `factor: 8.0` - Enables long context through RoPE scaling
- Multiple EOS tokens: `[128001, 128008, 128009]` - Enhanced conversation termination handling
- `mlp_bias: false` - Explicit MLP bias configuration
- Configuration file: [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json]()

**RoPE Scaling Configuration:**
```json
"rope_scaling": {
    "factor": 8.0,
    "low_freq_factor": 1.0,
    "high_freq_factor": 4.0,
    "original_max_position_embeddings": 8192,
    "rope_type": "llama3"
}
```

This scaling scheme interpolates rotary position embeddings to support 16x longer sequences (8192 → 131072) with an effective factor of 8.0x. The `low_freq_factor` and `high_freq_factor` provide frequency-dependent scaling for better long-range modeling.

**Use Case:** Training on long-form conversations, multi-turn dialogues, or documents requiring extended context.

**Sources:** [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:1-38]()

### Eagle-Llama-3.3-70B-Instruct

This configuration supports the largest Llama-based Eagle model, designed for the 70B parameter base model.

**Key Characteristics:**
- `hidden_size: 8192` - Doubled from 8B models to match 70B base model
- `intermediate_size: 28672` - Proportionally scaled MLP dimension
- `num_attention_heads: 64` - Increased attention heads (8:1 GQA ratio)
- `head_dim: 128` - Explicitly specified head dimension
- Same 131K context with RoPE scaling as Llama 3.1
- Configuration file: [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json]()

**Scaling Relationship:**
```mermaid
graph LR
    subgraph "Hidden Size Scaling"
        H1["8B Model:<br/>hidden_size=4096"] --> H2["70B Model:<br/>hidden_size=8192"]
        I1["intermediate_size=14336<br/>ratio: 3.5x"] --> I2["intermediate_size=28672<br/>ratio: 3.5x"]
    end
    
    subgraph "Attention Scaling"
        A1["8B: 32 heads<br/>8 KV heads<br/>4:1 ratio"] --> A2["70B: 64 heads<br/>8 KV heads<br/>8:1 ratio"]
    end
```

Despite the larger hidden size, the model maintains `num_hidden_layers: 1` and the same 8 KV heads, making it significantly more efficient than a naive scaling would suggest.

**Use Case:** Serving as draft model for Llama 3.3 70B during RL training, particularly for tasks requiring the higher capacity base model.

**Sources:** [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:1-39]()

## RoPE Scaling for Extended Context

Llama 3.1 and 3.3 Eagle models use the `llama3` RoPE scaling type to support 131K token contexts:

```mermaid
graph TB
    subgraph "RoPE Scaling Pipeline"
        P1["Position Index<br/>0 to 131071"] --> C1{"Position < 8192?"}
        C1 -->|Yes| N1["No Scaling<br/>Original RoPE"]
        C1 -->|No| F1["Frequency-Dependent<br/>Scaling"]
        
        F1 --> L1["Low Frequencies<br/>factor: 1.0"]
        F1 --> M1["Medium Frequencies<br/>interpolated"]
        F1 --> H1["High Frequencies<br/>factor: 4.0"]
        
        L1 --> O1["Scaled Position<br/>Embeddings"]
        M1 --> O1
        H1 --> O1
        N1 --> O1
    end
```

**Configuration Parameters:**
- `factor: 8.0` - Overall scaling factor (8192 × 8 = 65536, but max is 131072)
- `low_freq_factor: 1.0` - Minimal scaling for low-frequency components
- `high_freq_factor: 4.0` - Stronger scaling for high-frequency components
- `original_max_position_embeddings: 8192` - Base model's original context window

This frequency-dependent approach preserves the model's learned position encodings for short sequences while extending capability to 131K tokens.

**Sources:** [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:25-31](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:26-32]()

## Token Configuration

### Vocabulary and Special Tokens

All Llama-based Eagle models share the same vocabulary:
- `vocab_size: 128256` - Llama 3 vocabulary (128K tokens)
- `bos_token_id: 128000` - Beginning of sequence
- `eos_token_id`: Varies by model generation

**EOS Token Evolution:**

| Model | EOS Tokens | Purpose |
|-------|-----------|----------|
| Llama 3 | `128001` | Single EOS token |
| Llama 3.1/3.3 | `[128001, 128008, 128009]` | Multiple EOS variants for different conversation endings |

The addition of multiple EOS tokens in Llama 3.1+ enables more nuanced conversation termination, with different tokens potentially signaling different types of endings (e.g., user turn, assistant turn, system message).

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:7-8](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:7-12](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:7-12]()

## Usage in FastRL

These configuration files define the architecture used during Eagle model training and inference:

```mermaid
graph TB
    subgraph "Training Phase"
        C1["Config JSON"] --> T1["eagle_trainer.py<br/>or eagle3_trainer.py"]
        D1["Training Data<br/>.pt files"] --> T1
        T1 --> M1["Trained Eagle Model"]
    end
    
    subgraph "RL Training Phase"
        M1 --> S1["SGLang Inference Engine"]
        B1["Base Model<br/>Llama 3/3.1/3.3"] --> S1
        S1 --> SD["Speculative Decoding<br/>with Eagle Drafter"]
        SD --> R1["Faster Rollouts"]
        R1 --> RL["VeRL RL Training"]
    end
    
    subgraph "Adaptive Training"
        RL --> A1["Adaptive Drafter<br/>Training"]
        A1 -.updates.-> M1
    end
```

During inference, the Eagle model's architecture must exactly match the hidden state dimensions of the base model it drafts for. The `hidden_size` parameter ensures this alignment:
- Eagle-Llama-3/3.1-8B: `hidden_size: 4096` matches 8B base models
- Eagle-Llama-3.3-70B: `hidden_size: 8192` matches 70B base models

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:10](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:14](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:15]()

## Configuration File Locations

All Llama-based Eagle configuration files are located in the `eagle-train/config/` directory:

- [eagle-train/config/Eagle-Llama-3-8B-Instruct.json]() - Llama 3 8B configuration
- [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json]() - Llama 3.1 8B configuration  
- [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json]() - Llama 3.3 70B configuration

These JSON files follow the Hugging Face `transformers` configuration format and can be loaded directly using the `AutoConfig.from_pretrained()` API or referenced during training via the `--model_config` argument to training scripts.

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json]()

---

