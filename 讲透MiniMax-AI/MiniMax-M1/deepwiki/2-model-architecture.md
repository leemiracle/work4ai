<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M1 · page 2 Model Architecture · fetched 2026-12-14 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json](config.json)
- [configuration_minimax_m1.py](configuration_minimax_m1.py)
- [modeling_minimax_m1.py](modeling_minimax_m1.py)

</details>



This document provides a comprehensive technical overview of the MiniMax-M1 model architecture, including its hybrid transformer design, configuration system, and implementation details. The MiniMax-M1 is a large-scale language model featuring a unique combination of Mixture-of-Experts (MoE) and Lightning Attention mechanisms.

For deployment-specific information, see [Deployment](#3). For advanced features like function calling, see [Advanced Features](#4).

## Architecture Overview

The MiniMax-M1 implements a hybrid transformer architecture that combines traditional attention mechanisms with Lightning Attention for efficient processing. The model uses a sparse Mixture-of-Experts approach with 32 experts per layer, activating only 2 experts per token to maintain computational efficiency while scaling model capacity.

### High-Level Architecture

```mermaid
graph TB
    subgraph "MiniMax-M1 Architecture"
        CONFIG["MiniMaxM1Config<br/>Configuration Management"]
        MODEL["MiniMaxM1Model<br/>Core Transformer"]
        CAUSAL_LM["MiniMaxM1ForCausalLM<br/>Language Modeling Head"]
        
        subgraph "Layer Components"
            EMBED["Embedding Layer<br/>vocab_size: 200064<br/>hidden_size: 6144"]
            LAYERS["80 Decoder Layers<br/>MiniMaxM1DecoderLayer"]
            NORM["Final RMS Norm<br/>MiniMaxM1RMSNorm"]
        end
        
        subgraph "Decoder Layer Structure"
            ATTN["Self Attention<br/>Lightning/Flash Attention"]
            MOE["Sparse MoE Block<br/>32 experts, 2 active"]
            LAYER_NORM1["Input LayerNorm"]
            LAYER_NORM2["Post Attention LayerNorm"]
        end
    end
    
    CONFIG --> MODEL
    MODEL --> CAUSAL_LM
    MODEL --> EMBED
    EMBED --> LAYERS
    LAYERS --> NORM
    
    LAYERS --> LAYER_NORM1
    LAYER_NORM1 --> ATTN
    ATTN --> LAYER_NORM2
    LAYER_NORM2 --> MOE
```

**Sources:** [config.json:1-126](), [configuration_minimax_m1.py:10-152](), [modeling_minimax_m1.py:1189-1226]()

## Core Model Components

The model architecture consists of several key components implemented as PyTorch modules, each serving a specific role in the transformer pipeline.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Core Classes"
        PreTrained["MiniMaxM1PreTrainedModel<br/>Base class with weight init"]
        Model["MiniMaxM1Model<br/>Main transformer model"]
        CausalLM["MiniMaxM1ForCausalLM<br/>Language modeling wrapper"]
        Config["MiniMaxM1Config<br/>Configuration management"]
    end
    
    subgraph "Layer Components"
        DecoderLayer["MiniMaxM1DecoderLayer<br/>Single transformer layer"]
        
        subgraph "Attention Variants"
            LightningAttn["MiniMaxM1LightningAttention<br/>Linear attention mechanism"]
            FlashAttn["MiniMaxM1FlashAttention2<br/>Flash Attention 2 implementation"]
        end
        
        subgraph "MoE Components"
            SparseMoE["MiniMaxM1SparseMoeBlock<br/>Top-2 routing MoE"]
            Expert["MiniMaxM1BlockSparseTop2MLP<br/>Individual expert network"]
        end
        
        subgraph "Supporting Modules"
            RMSNorm["MiniMaxM1RMSNorm<br/>Root Mean Square normalization"]
            RotaryEmb["MiniMaxM1RotaryEmbedding<br/>Rotary position embeddings"]
            MLP["MiniMaxM1MLP<br/>Standard feed-forward network"]
        end
    end
    
    PreTrained --> Model
    PreTrained --> CausalLM
    Config --> Model
    Model --> DecoderLayer
    DecoderLayer --> LightningAttn
    DecoderLayer --> FlashAttn
    DecoderLayer --> SparseMoE
    SparseMoE --> Expert
    DecoderLayer --> RMSNorm
    FlashAttn --> RotaryEmb
```

**Sources:** [modeling_minimax_m1.py:1096-1115](), [modeling_minimax_m1.py:1189-1401](), [modeling_minimax_m1.py:1404-1577]()

## Configuration System

The model configuration is managed through the `MiniMaxM1Config` class, which inherits from Hugging Face's `PretrainedConfig`. Key architectural parameters are defined both in the Python configuration class and the JSON configuration file.

### Key Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `vocab_size` | 200064 | Vocabulary size |
| `hidden_size` | 6144 | Hidden dimension size |
| `intermediate_size` | 9216 | MLP intermediate dimension |
| `num_hidden_layers` | 80 | Number of transformer layers |
| `num_attention_heads` | 64 | Number of attention heads |
| `num_key_value_heads` | 8 | Number of key-value heads (GQA) |
| `num_local_experts` | 32 | Number of experts per MoE layer |
| `num_experts_per_tok` | 2 | Active experts per token |
| `max_position_embeddings` | 10240000 | Maximum sequence length |
| `rope_theta` | 10000000 | RoPE base frequency |

**Sources:** [config.json:1-126](), [configuration_minimax_m1.py:94-152]()

### Attention Type Configuration

The model uses a hybrid attention approach, specified by the `attn_type_list` configuration parameter. This list determines which layers use Lightning Attention (0) versus Flash Attention (1):

```mermaid
graph LR
    subgraph "Layer Attention Types"
        L0["Layer 0-6: Lightning"]
        L7["Layer 7: Flash"]
        L8_14["Layer 8-14: Lightning"]
        L15["Layer 15: Flash"]
        L16_22["Layer 16-22: Lightning"]
        L23["Layer 23: Flash"]
        L24_79["Layer 24-79: Pattern continues..."]
    end
    
    L0 --> L7
    L7 --> L8_14
    L8_14 --> L15
    L15 --> L16_22
    L16_22 --> L23
    L23 --> L24_79
```

**Sources:** [config.json:6-87](), [modeling_minimax_m1.py:1206-1215]()

## Attention Mechanisms

The MiniMax-M1 implements two distinct attention mechanisms that are dynamically selected based on the layer configuration.

### Lightning Attention

The `MiniMaxM1LightningAttention` class implements a linear attention mechanism optimized for long sequences with efficient test-time compute.

```mermaid
graph TB
    subgraph "Lightning Attention Flow"
        INPUT["Input: hidden_states<br/>(b, n, d)"]
        QKV_PROJ["QKV Projection<br/>qkv_proj: Linear(d, 3*head_dim*num_heads)"]
        QKV_SPLIT["Split Q, K, V<br/>q, k, v: (b, h, n, head_dim)"]
        
        subgraph "Linear Attention Computation"
            SLOPE["Slope Rate Calculation<br/>exponential decay parameters"]
            BLOCK_PROC["Block Processing<br/>BLOCK_SIZE = 256"]
            KV_STATE["KV State Update<br/>Recurrent state maintenance"]
        end
        
        NORM["RMS Normalization<br/>MiniMaxM1RMSNorm"]
        GATE["Output Gate<br/>Sigmoid gating mechanism"]
        OUT_PROJ["Output Projection<br/>out_proj: Linear"]
    end
    
    INPUT --> QKV_PROJ
    QKV_PROJ --> QKV_SPLIT
    QKV_SPLIT --> SLOPE
    SLOPE --> BLOCK_PROC
    BLOCK_PROC --> KV_STATE
    KV_STATE --> NORM
    NORM --> GATE
    GATE --> OUT_PROJ
```

**Sources:** [modeling_minimax_m1.py:210-338]()

### Flash Attention 2

The `MiniMaxM1FlashAttention2` class provides a standard transformer attention implementation with Flash Attention 2 optimizations for memory efficiency.

**Sources:** [modeling_minimax_m1.py:576-836]()

## Mixture of Experts

The MoE implementation uses a top-2 routing strategy with 32 experts per layer, where each token is processed by exactly 2 experts with learned routing weights.

### MoE Architecture

```mermaid
graph TB
    subgraph "MiniMaxM1SparseMoeBlock"
        INPUT["Input Tokens<br/>(batch_size, seq_len, hidden_dim)"]
        GATE["Routing Gate<br/>Linear(hidden_dim, num_experts)"]
        ROUTING["Top-K Routing<br/>k=2, softmax normalization"]
        
        subgraph "Expert Networks"
            E0["Expert 0<br/>MiniMaxM1BlockSparseTop2MLP"]
            E1["Expert 1<br/>MiniMaxM1BlockSparseTop2MLP"]
            E2["Expert 2<br/>..."]
            E31["Expert 31<br/>MiniMaxM1BlockSparseTop2MLP"]
        end
        
        COMBINE["Weighted Combination<br/>routing_weights * expert_outputs"]
        OUTPUT["Final Output<br/>(batch_size, seq_len, hidden_dim)"]
    end
    
    INPUT --> GATE
    GATE --> ROUTING
    ROUTING --> E0
    ROUTING --> E1
    ROUTING --> E2
    ROUTING --> E31
    E0 --> COMBINE
    E1 --> COMBINE
    E2 --> COMBINE
    E31 --> COMBINE
    COMBINE --> OUTPUT
```

**Sources:** [modeling_minimax_m1.py:881-946]()

### Expert Network Structure

Each expert is implemented as a `MiniMaxM1BlockSparseTop2MLP` with the standard transformer MLP structure:

```mermaid
graph TB
    subgraph "Expert MLP Structure"
        IN["Input<br/>(hidden_dim)"]
        W1["w1: Linear<br/>(hidden_dim → ffn_dim)"]
        W3["w3: Linear<br/>(hidden_dim → ffn_dim)"]
        ACT["Activation Function<br/>SiLU (Swish)"]
        MUL["Element-wise Multiply<br/>w1_out * w3_out"]
        W2["w2: Linear<br/>(ffn_dim → hidden_dim)"]
        OUT["Output<br/>(hidden_dim)"]
    end
    
    IN --> W1
    IN --> W3
    W1 --> ACT
    ACT --> MUL
    W3 --> MUL
    MUL --> W2
    W2 --> OUT
```

**Sources:** [modeling_minimax_m1.py:855-870]()

## Layer Structure

Each transformer layer (`MiniMaxM1DecoderLayer`) follows a standard pre-norm architecture with residual connections and configurable layer normalization scaling.

### Decoder Layer Flow

```mermaid
graph TB
    subgraph "MiniMaxM1DecoderLayer"
        INPUT["Input Hidden States"]
        
        subgraph "Attention Block"
            IN_NORM["Input LayerNorm<br/>MiniMaxM1RMSNorm"]
            SELF_ATTN["Self Attention<br/>Lightning or Flash"]
            ATTN_RESIDUAL["Residual Connection<br/>α * residual + β * attention_out"]
        end
        
        subgraph "MLP Block"
            POST_NORM["Post Attention LayerNorm<br/>MiniMaxM1RMSNorm"]
            MOE_BLOCK["Sparse MoE Block<br/>32 experts, top-2 routing"]
            SHARED_MLP["Optional Shared MLP<br/>Sigmoid-gated combination"]
            MLP_RESIDUAL["Residual Connection<br/>α * residual + β * mlp_out"]
        end
        
        OUTPUT["Output Hidden States"]
    end
    
    INPUT --> IN_NORM
    IN_NORM --> SELF_ATTN
    SELF_ATTN --> ATTN_RESIDUAL
    ATTN_RESIDUAL --> POST_NORM
    POST_NORM --> MOE_BLOCK
    MOE_BLOCK --> SHARED_MLP
    SHARED_MLP --> MLP_RESIDUAL
    MLP_RESIDUAL --> OUTPUT
```

**Sources:** [modeling_minimax_m1.py:949-1071]()

### Layer Normalization Scaling

The model implements configurable layer normalization scaling with separate alpha and beta parameters for attention and MLP blocks:

- `layernorm_attention_alpha` / `layernorm_attention_beta`: Scaling for attention residual connections
- `layernorm_mlp_alpha` / `layernorm_mlp_beta`: Scaling for MLP residual connections

**Sources:** [modeling_minimax_m1.py:963-969](), [config.json:99-104]()

## Model Variants

The architecture supports multiple model variants through the same codebase:

| Model Variant | Key Difference | Configuration |
|---------------|----------------|---------------|
| MiniMax-M1-40k | 40K thinking budget | Standard configuration |
| MiniMax-M1-80k | 80K thinking budget | Extended context configuration |

Both variants share the same core architecture but differ in their training objectives and context handling capabilities.

**Sources:** [config.json:1-126](), [configuration_minimax_m1.py:10-152]()

---

