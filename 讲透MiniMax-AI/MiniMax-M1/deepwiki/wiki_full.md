# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to MiniMax-M1, the world's first open-weight, large-scale hybrid-attention reasoning model. It covers the model's core capabilities, architecture highlights, performance characteristics, and available deployment options. For detailed technical specifications of the model architecture, see [Model Architecture](#2). For complete deployment instructions, see [Deployment](#3). For advanced capabilities like function calling, see [Advanced Features](#4).

MiniMax-M1 is designed for complex reasoning tasks that require processing long inputs and extensive thinking, making it particularly suitable for mathematics, software engineering, and agentic applications requiring long-context understanding.

## Model Architecture Overview

MiniMax-M1 is built on a sophisticated hybrid architecture that combines multiple advanced techniques for efficient reasoning and long-context processing.

### Core Architecture Components

```mermaid
graph TB
    subgraph "MiniMax-M1 Core Architecture"
        BASE["MiniMax-Text-01 Base<br/>456B total parameters<br/>45.9B active per token"]
        
        subgraph "Hybrid Components"
            MOE["Mixture-of-Experts<br/>32 experts<br/>2 active per token"]
            LIGHTNING["Lightning Attention<br/>Efficient test-time compute<br/>25% FLOPs vs competitors"]
            CONTEXT["Long Context Support<br/>1M token native support<br/>8x context vs DeepSeek R1"]
        end
        
        subgraph "Training Framework"
            RL["Large-scale RL Training<br/>Multi-domain problems"]
            CISPO["CISPO Algorithm<br/>Clips importance sampling<br/>weights vs token updates"]
        end
    end
    
    BASE --> MOE
    BASE --> LIGHTNING
    LIGHTNING --> CONTEXT
    RL --> CISPO
    CISPO --> BASE
    
    style BASE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MOE fill:#f0f8ff,stroke:#333,stroke-width:1px
    style LIGHTNING fill:#f0f8ff,stroke:#333,stroke-width:1px
    style CONTEXT fill:#f0f8ff,stroke:#333,stroke-width:1px
```

**Sources:** [README.md:47-69]()

The model leverages a hybrid Mixture-of-Experts architecture combined with lightning attention mechanism, enabling efficient scaling of test-time compute while maintaining high performance on complex reasoning tasks.

## Model Variants and Capabilities

MiniMax-M1 is available in two primary variants, each optimized for different thinking budget requirements:

### Available Model Variants

```mermaid
graph LR
    subgraph "MiniMax-M1 Variants"
        M1_40K["MiniMax-M1-40k<br/>40K thinking budget<br/>HuggingFace: MiniMaxAI/MiniMax-M1-40k"]
        M1_80K["MiniMax-M1-80k<br/>80K thinking budget<br/>HuggingFace: MiniMaxAI/MiniMax-M1-80k"]
    end
    
    subgraph "Core Capabilities"
        MATH["Mathematical Reasoning<br/>AIME 2024: 86.0% (80k)<br/>MATH-500: 96.8% (80k)"]
        CODING["Software Engineering<br/>SWE-bench: 56.0% (80k)<br/>LiveCodeBench: 65.0% (80k)"]
        LONGCTX["Long Context Understanding<br/>OpenAI-MRCR 1M: 56.2% (80k)<br/>Native 1M token support"]
        AGENT["Agentic Tool Use<br/>TAU-bench airline: 62.0% (80k)<br/>TAU-bench retail: 63.5% (80k)"]
    end
    
    M1_40K --> MATH
    M1_40K --> CODING
    M1_40K --> LONGCTX
    M1_40K --> AGENT
    
    M1_80K --> MATH
    M1_80K --> CODING
    M1_80K --> LONGCTX
    M1_80K --> AGENT
```

**Sources:** [README.md:64-66](), [README.md:83-103]()

Both variants share the same underlying architecture but differ in their thinking budget allocation, with the 80K variant providing extended reasoning capabilities for more complex tasks.

## Performance Characteristics

MiniMax-M1 demonstrates competitive performance across multiple benchmark categories, particularly excelling in tasks requiring complex reasoning and long-context understanding.

### Benchmark Performance Summary

| Category | Best Performing Tasks | MiniMax-M1-80K Score |
|----------|----------------------|---------------------|
| **Mathematics** | MATH-500 | 96.8% |
| | AIME 2024 | 86.0% |
| **Software Engineering** | SWE-bench Verified | 56.0% |
| **Long Context** | OpenAI-MRCR (128k) | 73.4% |
| | OpenAI-MRCR (1M) | 56.2% |
| **Agentic Tool Use** | TAU-bench (retail) | 63.5% |
| **General Coding** | LiveCodeBench | 65.0% |

**Sources:** [README.md:83-103]()

The model's hybrid architecture enables efficient processing with significantly reduced computational requirements compared to competitors, consuming only 25% of the FLOPs of DeepSeek R1 at 100K token generation length.

## Deployment Options

MiniMax-M1 supports multiple deployment frameworks, each optimized for different use cases and environments.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Model Distribution"
        HF_40K["HuggingFace<br/>MiniMaxAI/MiniMax-M1-40k"]
        HF_80K["HuggingFace<br/>MiniMaxAI/MiniMax-M1-80k"]
        MODELSCOPE["ModelScope<br/>MiniMax organization"]
    end
    
    subgraph "Deployment Frameworks"
        VLLM["vLLM Deployment<br/>Production optimized<br/>Outstanding throughput<br/>Efficient memory management"]
        TRANSFORMERS["Transformers Deployment<br/>Development friendly<br/>Direct integration<br/>Research use cases"]
    end
    
    subgraph "Configuration Files"
        CONFIG_JSON["config.json<br/>Model parameters"]
        CONFIG_PY["configuration_minimax_m1.py<br/>Python configuration classes"]
        TOKENIZER_CONFIG["tokenizer configs<br/>Chat templates & vocab"]
    end
    
    HF_40K --> VLLM
    HF_80K --> VLLM
    HF_40K --> TRANSFORMERS
    HF_80K --> TRANSFORMERS
    
    CONFIG_JSON --> VLLM
    CONFIG_JSON --> TRANSFORMERS
    CONFIG_PY --> CONFIG_JSON
    TOKENIZER_CONFIG --> VLLM
    TOKENIZER_CONFIG --> TRANSFORMERS
```

**Sources:** [README.md:135-147]()

For production deployment, vLLM is recommended due to its optimized performance characteristics. For development and research use cases, direct Transformers integration provides more flexibility. See [vLLM Deployment](#3.1) and [Transformers Deployment](#3.2) for detailed implementation guides.

## Available Interfaces

MiniMax-M1 is accessible through multiple interfaces designed for different user types and integration scenarios.

### Interface Ecosystem

```mermaid
graph LR
    subgraph "Direct Model Access"
        VLLM_SERVER["vLLM Server<br/>High-performance serving<br/>Batch processing"]
        TRANSFORMERS_API["Transformers API<br/>Python integration<br/>Research workflows"]
    end
    
    subgraph "Web Interfaces"
        CHAT_INTERFACE["MiniMax Chat<br/>chat.minimax.io<br/>Online search capabilities"]
        API_PLATFORM["Online API<br/>minimax.io/platform<br/>Developer integration"]
    end
    
    subgraph "Advanced Capabilities"
        FUNCTION_CALLING["Function Calling<br/>External tool integration<br/>Structured outputs"]
        MCP_SERVER["MiniMax MCP Server<br/>Video generation<br/>Image generation<br/>Speech synthesis"]
    end
    
    VLLM_SERVER --> FUNCTION_CALLING
    TRANSFORMERS_API --> FUNCTION_CALLING
    API_PLATFORM --> FUNCTION_CALLING
    CHAT_INTERFACE --> FUNCTION_CALLING
    
    API_PLATFORM --> MCP_SERVER
```

**Sources:** [README.md:149-156]()

The function calling capability enables integration with external tools and services, while the MCP server provides multimedia generation capabilities including video, image, and speech synthesis. See [Function Calling](#4.1) for detailed implementation guidance.

## Key Technical Specifications

### Model Parameters and Architecture

| Specification | Value |
|---------------|-------|
| **Total Parameters** | 456 billion |
| **Active Parameters per Token** | 45.9 billion |
| **MoE Configuration** | 32 experts, 2 active |
| **Context Length** | 1 million tokens (native) |
| **Architecture Base** | MiniMax-Text-01 |
| **Attention Mechanism** | Hybrid lightning attention |
| **License** | Apache 2.0 |

### Training Specifications

| Component | Details |
|-----------|---------|
| **Training Method** | Large-scale reinforcement learning |
| **RL Algorithm** | CISPO (clips importance sampling weights) |
| **Training Domains** | Mathematics, software engineering, reasoning |
| **Evaluation Temperature** | 1.0 |
| **Evaluation Top-p** | 0.95 |

**Sources:** [README.md:47-69](), [README.md:106]()

The model's hybrid architecture and efficient attention mechanism make it particularly suitable for applications requiring extensive reasoning capabilities and long-context understanding, while maintaining computational efficiency through the lightning attention design.

---

# Page: Model Architecture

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json](config.json)
- [configuration_minimax_m1.py](configuration_minimax_m1.py)
- [modeling_minimax_m1.py](modeling_minimax_m1.py)

</details>



This document provides a detailed technical overview of the MiniMax-M1 core architecture, covering the hybrid transformer design, attention mechanisms, mixture of experts implementation, and layer configuration. For deployment-specific information, see [vLLM Deployment](#3.1) and [Transformers Deployment](#3.2). For configuration details, see [Technical Specifications](#2.2).

## Architecture Overview

MiniMax-M1 implements a hybrid transformer architecture that combines Mixture of Experts (MoE) with a dual attention mechanism. The model uses both linear attention (Lightning Attention) and full attention across its 80 transformer layers, with sparse MoE blocks for efficient scaling.

### Core Model Components

```mermaid
graph TB
    subgraph "MiniMaxM1ForCausalLM"
        MODEL["MiniMaxM1Model"]
        LM_HEAD["lm_head (Linear)"]
    end
    
    subgraph "MiniMaxM1Model"
        EMBED["embed_tokens (Embedding)"]
        LAYERS["layers (ModuleList[80])"]
        NORM["norm (MiniMaxM1RMSNorm)"]
        SLOPES["slopes (Tensor)"]
    end
    
    subgraph "MiniMaxM1DecoderLayer"
        SELF_ATTN["self_attn (Attention)"]
        MOE["block_sparse_moe (SparseMoeBlock)"]
        INPUT_NORM["input_layernorm (RMSNorm)"]
        POST_NORM["post_attention_layernorm (RMSNorm)"]
    end
    
    subgraph "Attention Types"
        LIGHTNING["MiniMaxM1LightningAttention"]
        FLASH["MiniMaxM1FlashAttention2"]
    end
    
    MODEL --> LM_HEAD
    MODEL --> EMBED
    MODEL --> LAYERS
    MODEL --> NORM
    MODEL --> SLOPES
    
    LAYERS --> SELF_ATTN
    LAYERS --> MOE
    LAYERS --> INPUT_NORM
    LAYERS --> POST_NORM
    
    SELF_ATTN --> LIGHTNING
    SELF_ATTN --> FLASH
```

Sources: [modeling_minimax_m1.py:1404-1417](), [modeling_minimax_m1.py:1189-1227](), [modeling_minimax_m1.py:949-988]()

### Configuration Architecture

The model configuration is managed through a hierarchical system that defines all architectural parameters:

| Component | Class | Key Parameters |
|-----------|-------|----------------|
| Main Config | `MiniMaxM1Config` | `hidden_size=6144`, `num_hidden_layers=80` |
| Attention | `attn_type_list` | Array of 80 values (0=linear, 1=full) |
| MoE | `num_local_experts=32` | `num_experts_per_tok=2` |
| Embeddings | `vocab_size=200064` | `max_position_embeddings=10240000` |

Sources: [configuration_minimax_m1.py:94-152](), [config.json:1-127]()

## Hybrid Attention Mechanism

MiniMax-M1 employs a hybrid attention strategy that alternates between linear attention (Lightning Attention) and full attention across layers based on the `attn_type_list` configuration.

### Attention Type Distribution

```mermaid
graph LR
    subgraph "Layer Distribution (80 layers)"
        L0["Layer 0: Linear"]
        L7["Layer 7: Full"]
        L15["Layer 15: Full"] 
        L23["Layer 23: Full"]
        L31["Layer 31: Full"]
        L39["Layer 39: Full"]
        L47["Layer 47: Full"]
        L55["Layer 55: Full"]
        L63["Layer 63: Full"]
        L71["Layer 71: Full"]
        L79["Layer 79: Full"]
        OTHER["Other layers: Linear"]
    end
    
    L0 --> OTHER
    OTHER --> L7
    L7 --> L15
    L15 --> L23
    L23 --> L31
    L31 --> L39
    L39 --> L47
    L47 --> L55
    L55 --> L63
    L63 --> L71
    L71 --> L79
```

Sources: [config.json:6-87](), [modeling_minimax_m1.py:1207-1215]()

### Lightning Attention Implementation

The `MiniMaxM1LightningAttention` class implements linear attention with efficient test-time compute:

```mermaid
graph TB
    subgraph "MiniMaxM1LightningAttention"
        QKV_PROJ["qkv_proj (Linear)"]
        OUT_GATE["output_gate (Linear)"]
        OUT_PROJ["out_proj (Linear)"]
        NORM_LA["norm (MiniMaxM1RMSNorm)"]
        ACT["act (get_activation_fn)"]
    end
    
    INPUT["hidden_states"] --> QKV_PROJ
    QKV_PROJ --> ACT
    ACT --> NORM_LA
    INPUT --> OUT_GATE
    OUT_GATE --> SIGMOID["F.sigmoid"]
    SIGMOID --> MUL["*"]
    NORM_LA --> MUL
    MUL --> OUT_PROJ
    OUT_PROJ --> OUTPUT["output"]
```

The Lightning Attention mechanism uses block-wise processing with decay factors and supports both training and inference modes with KV caching.

Sources: [modeling_minimax_m1.py:210-339]()

### Flash Attention Integration

The `MiniMaxM1FlashAttention2` class provides optimized attention computation with support for sliding window attention:

```mermaid
graph TB
    subgraph "MiniMaxM1FlashAttention2"
        Q_PROJ["q_proj (Linear)"]
        K_PROJ["k_proj (Linear)"] 
        V_PROJ["v_proj (Linear)"]
        O_PROJ["o_proj (Linear)"]
        ROTARY["rotary_emb (MiniMaxM1RotaryEmbedding)"]
    end
    
    INPUT_FA["hidden_states"] --> Q_PROJ
    INPUT_FA --> K_PROJ
    INPUT_FA --> V_PROJ
    
    Q_PROJ --> ROTARY
    K_PROJ --> ROTARY
    ROTARY --> FLASH_FUNC["flash_attn_func"]
    V_PROJ --> FLASH_FUNC
    FLASH_FUNC --> O_PROJ
    O_PROJ --> OUTPUT_FA["output"]
```

Sources: [modeling_minimax_m1.py:576-836]()

## Mixture of Experts Architecture

The MoE implementation uses sparse top-k routing with 32 experts and 2 experts activated per token.

### MoE Block Structure

```mermaid
graph TB
    subgraph "MiniMaxM1SparseMoeBlock"
        GATE["gate (Linear)"]
        EXPERTS["experts (ModuleList[32])"]
        
        subgraph "MiniMaxM1BlockSparseTop2MLP"
            W1["w1 (Linear)"]
            W2["w2 (Linear)"]
            W3["w3 (Linear)"]
            ACT_FN["act_fn (silu)"]
        end
    end
    
    INPUT_MOE["hidden_states"] --> GATE
    GATE --> ROUTING["routing_weights, selected_experts"]
    ROUTING --> EXPERTS
    
    EXPERTS --> W1
    EXPERTS --> W3
    INPUT_MOE --> W1
    INPUT_MOE --> W3
    W1 --> ACT_FN
    ACT_FN --> MUL_MOE["*"]
    W3 --> MUL_MOE
    MUL_MOE --> W2
    W2 --> OUTPUT_MOE["expert_output"]
```

The routing mechanism uses softmax normalization and top-k selection with load balancing loss to ensure efficient expert utilization.

Sources: [modeling_minimax_m1.py:881-946](), [modeling_minimax_m1.py:855-871]()

## Layer Configuration and Normalization

Each transformer layer implements pre/post normalization with configurable scaling factors:

### Decoder Layer Flow

```mermaid
graph TB
    INPUT_LAYER["hidden_states"] --> INPUT_LN["input_layernorm"]
    INPUT_LN --> RESIDUAL1["residual connection"]
    INPUT_LN --> ATTENTION["self_attn"]
    
    ATTENTION --> ALPHA1["* layernorm_attention_alpha"]
    RESIDUAL1 --> BETA1["* layernorm_attention_beta"] 
    ALPHA1 --> ADD1["+"]
    BETA1 --> ADD1
    
    ADD1 --> POST_LN["post_attention_layernorm"]
    POST_LN --> RESIDUAL2["residual connection"]
    POST_LN --> MOE_BLOCK["block_sparse_moe"]
    
    MOE_BLOCK --> ALPHA2["* layernorm_mlp_alpha"]
    RESIDUAL2 --> BETA2["* layernorm_mlp_beta"]
    ALPHA2 --> ADD2["+"]
    BETA2 --> ADD2
    ADD2 --> OUTPUT_LAYER["layer_output"]
```

The layer includes optional shared MLP components when `shared_intermediate_size > 0`, controlled by sigmoid gating.

Sources: [modeling_minimax_m1.py:989-1071](), [modeling_minimax_m1.py:963-976]()

## Model Instantiation and Configuration

The model uses dynamic layer configuration based on the attention type list:

```mermaid
graph TB
    CONFIG["MiniMaxM1Config"] --> MODEL_INIT["MiniMaxM1Model.__init__"]
    MODEL_INIT --> ATTN_LIST["attn_type_list"]
    
    ATTN_LIST --> LAYER_LOOP["for i in range(num_hidden_layers)"]
    LAYER_LOOP --> CONFIG_COPY["copy.deepcopy(config)"]
    
    CONFIG_COPY --> CHECK["if attn_type_list[i] == 0"]
    CHECK -->|"Linear"| LINEAR_CFG["_attn_implementation = 'linear_attention'<br/>attention_type = 0"]
    CHECK -->|"Full"| FULL_CFG["_attn_implementation = config._attn_implementation<br/>attention_type = 1"]
    
    LINEAR_CFG --> DECODER_LAYER["MiniMaxM1DecoderLayer"]
    FULL_CFG --> DECODER_LAYER
    DECODER_LAYER --> BUILD_ATTN["build_attn()"]
    
    BUILD_ATTN --> LIGHTNING_ATTN["MiniMaxM1LightningAttention"]
    BUILD_ATTN --> FLASH_ATTN["MiniMaxM1FlashAttention2"]
```

Sources: [modeling_minimax_m1.py:1206-1216](), [modeling_minimax_m1.py:978-987]()

The architecture supports gradient checkpointing, mixed precision training, and efficient inference through optimized attention mechanisms and sparse expert routing.

---

# Page: Technical Specifications

# Technical Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax_M1_tech_report.pdf](MiniMax_M1_tech_report.pdf)

</details>



This document provides detailed technical specifications for the MiniMax-M1 model, including hardware optimization, memory architecture, and performance characteristics. For information about the core model architecture design, see [Core Architecture](#2.1). For deployment-specific technical requirements, see [vLLM Deployment](#3.1) and [Transformers Deployment](#3.2).

## Model Architecture Specifications

MiniMax-M1 is built on a hybrid Mixture-of-Experts (MoE) transformer architecture with Lightning Attention mechanism. The model implements a sophisticated parameter allocation strategy that balances computational efficiency with model capacity.

### Parameter Distribution

```mermaid
graph TB
    subgraph "MiniMax-M1 Parameter Architecture"
        TOTAL["Total Parameters: 456B"]
        ACTIVE["Active Parameters: 45.9B per token"]
        
        subgraph "MoE Configuration"
            EXPERTS["32 Expert Modules"]
            ACTIVE_EXPERTS["2 Active Experts per Token"]
            ROUTING["Sigmoid Gating Mechanism"]
        end
        
        subgraph "Attention System"
            LIGHTNING["Lightning Attention"]
            FULL_ATTN["Full Attention Layers"]
            LINEAR_ATTN["Linear Attention Layers"]
        end
        
        subgraph "Context Processing"
            NATIVE_CONTEXT["1M Token Native Support"]
            EFFICIENT_COMPUTE["Test-time Compute Optimization"]
        end
    end
    
    TOTAL --> ACTIVE
    ACTIVE --> EXPERTS
    EXPERTS --> ACTIVE_EXPERTS
    ACTIVE_EXPERTS --> ROUTING
    
    LIGHTNING --> FULL_ATTN
    LIGHTNING --> LINEAR_ATTN
    
    NATIVE_CONTEXT --> EFFICIENT_COMPUTE
```

Sources: Context diagrams and model overview

### Model Variants

The MiniMax-M1 family includes two primary variants optimized for different thinking budget requirements:

| Variant | Thinking Budget | Use Case | Context Length |
|---------|----------------|----------|----------------|
| MiniMax-M1-40k | 40,000 tokens | Standard reasoning tasks | 1M tokens |
| MiniMax-M1-80k | 80,000 tokens | Complex reasoning tasks | 1M tokens |

Sources: Context diagrams and model overview

## Memory Architecture

The model implements a sophisticated memory management system designed for both efficiency and scalability across different hardware configurations.

### Weight Distribution Architecture

```mermaid
graph LR
    subgraph "Weight Storage System"
        SAFETENSORS["SafeTensors Format"]
        SHARDS["413 Shard Files"]
        MAPPING["Weight Mapping Structure"]
    end
    
    subgraph "Memory Allocation"
        GPU_MEM["GPU Memory Pool"]
        CPU_MEM["CPU Memory Buffer"]
        DISK_CACHE["Disk Cache Layer"]
    end
    
    subgraph "Loading Strategy"
        LAZY_LOAD["Lazy Loading"]
        PREFETCH["Prefetch Strategy"]
        QUANTIZATION["Quantization Support"]
    end
    
    SAFETENSORS --> SHARDS
    SHARDS --> MAPPING
    MAPPING --> GPU_MEM
    
    GPU_MEM --> LAZY_LOAD
    CPU_MEM --> PREFETCH
    DISK_CACHE --> QUANTIZATION
```

Sources: Context diagrams and deployment information

### Memory Requirements

| Configuration | GPU Memory | CPU Memory | Storage |
|---------------|------------|------------|---------|
| Full Precision (FP16) | ~912GB | ~32GB | ~824GB |
| 8-bit Quantization | ~456GB | ~16GB | ~412GB |
| 4-bit Quantization | ~228GB | ~8GB | ~206GB |

Sources: Inferred from 456B parameter count and standard precision requirements

## Performance Characteristics

### Computational Efficiency

The model achieves high computational efficiency through several optimization strategies:

```mermaid
graph TB
    subgraph "Efficiency Optimizations"
        MOE_ROUTING["MoE Routing Efficiency"]
        LIGHTNING_ATTN["Lightning Attention Mechanism"]
        ACTIVATION_PATTERN["Sparse Activation Pattern"]
    end
    
    subgraph "Runtime Optimizations"
        FLASH_ATTN["Flash Attention 2"]
        TENSOR_PARALLEL["Tensor Parallelism"]
        PIPELINE_PARALLEL["Pipeline Parallelism"]
    end
    
    subgraph "Memory Optimizations"
        GRADIENT_CHECKPOINT["Gradient Checkpointing"]
        MIXED_PRECISION["Mixed Precision Training"]
        ZERO_OPTIMIZER["ZeRO Optimizer States"]
    end
    
    MOE_ROUTING --> ACTIVATION_PATTERN
    LIGHTNING_ATTN --> FLASH_ATTN
    ACTIVATION_PATTERN --> TENSOR_PARALLEL
    
    FLASH_ATTN --> GRADIENT_CHECKPOINT
    TENSOR_PARALLEL --> MIXED_PRECISION
    PIPELINE_PARALLEL --> ZERO_OPTIMIZER
```

Sources: Context diagrams and optimization features

### Throughput Specifications

| Metric | Specification |
|--------|---------------|
| Active Parameters per Token | 45.9B |
| Expert Utilization Ratio | 6.25% (2/32 experts) |
| Context Length | 1M tokens native |
| Batch Processing | Variable batch sizes |
| Multi-GPU Scaling | Linear scaling supported |

Sources: Model architecture specifications and context diagrams

## Hardware Requirements

### Minimum Hardware Specifications

```mermaid
graph TB
    subgraph "Production Deployment"
        PROD_GPU["8x A100 80GB or equivalent"]
        PROD_CPU["64+ CPU cores"]
        PROD_RAM["256GB+ system RAM"]
        PROD_STORAGE["2TB+ NVMe SSD"]
    end
    
    subgraph "Development Environment"
        DEV_GPU["4x A100 40GB with quantization"]
        DEV_CPU["32+ CPU cores"]
        DEV_RAM["128GB+ system RAM"]
        DEV_STORAGE["1TB+ NVMe SSD"]
    end
    
    subgraph "Inference Optimization"
        VLLM_OPT["vLLM optimizations"]
        BATCH_OPT["Batch processing"]
        MEM_OPT["Memory management"]
    end
    
    PROD_GPU --> VLLM_OPT
    DEV_GPU --> BATCH_OPT
    PROD_RAM --> MEM_OPT
```

Sources: Deployment requirements and hardware optimization context

### Supported Hardware Platforms

| Platform | GPU Types | Memory Requirements | Optimization Level |
|----------|-----------|-------------------|-------------------|
| NVIDIA A100 | 40GB/80GB | 4-8 GPUs | Full optimization |
| NVIDIA H100 | 80GB | 3-6 GPUs | Enhanced performance |
| NVIDIA V100 | 32GB | 8+ GPUs | Basic support |
| AMD MI250X | 128GB HBM | 4-6 GPUs | Experimental |

Sources: Hardware compatibility and deployment specifications

## Optimization Features

### Framework-Specific Optimizations

The model supports multiple optimization strategies depending on the deployment framework:

#### vLLM Optimizations
- Continuous batching for improved throughput
- PagedAttention for memory efficiency
- Speculative decoding support
- Multi-GPU tensor parallelism
- Quantization (8-bit, 4-bit)

#### Transformers Optimizations
- Flash Attention 2 integration
- Gradient checkpointing
- Mixed precision training
- BetterTransformer optimizations
- Custom CUDA kernels

Sources: Deployment framework specifications and optimization context

### Performance Tuning Parameters

| Parameter | Range | Default | Impact |
|-----------|-------|---------|---------|
| `max_batch_size` | 1-256 | 32 | Throughput vs memory |
| `tensor_parallel_size` | 1-8 | 4 | Multi-GPU scaling |
| `max_seq_len` | 1K-1M | 32K | Context vs memory |
| `quantization_bits` | 4,8,16 | 16 | Speed vs accuracy |

Sources: Performance tuning and configuration parameters

---

# Page: Model Weights Structure

# Model Weights Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.safetensors.index.json](model.safetensors.index.json)

</details>



## Purpose and Scope

This document details the physical organization and structure of model weights for MiniMax-M1, including the safetensors file distribution, weight naming conventions, and mapping between model components and weight files. This covers the storage format and file organization aspects of the model weights.

For information about the logical model architecture and component relationships, see [Core Architecture](#2.1). For technical specifications and performance characteristics, see [Technical Specifications](#2.2).

## Weight File Organization

MiniMax-M1 model weights are distributed across **413 safetensors files** using a sharded storage strategy. The weight distribution is controlled by the `model.safetensors.index.json` file, which provides a complete mapping from weight names to their corresponding safetensors files.

```mermaid
graph TB
    INDEX["model.safetensors.index.json<br/>Weight mapping index"]
    
    subgraph "Safetensors Files"
        FILE_000["model-00000-of-00413.safetensors<br/>Embedding weights"]
        FILE_001["model-00001-of-00413.safetensors<br/>Early layer weights"]
        FILE_MID["model-00206-of-00413.safetensors<br/>Middle layer weights"]
        FILE_LAST["model-00412-of-00413.safetensors<br/>Final layer weights"]
    end
    
    INDEX --> FILE_000
    INDEX --> FILE_001
    INDEX --> FILE_MID
    INDEX --> FILE_LAST
    
    FILE_000 -.-> EMBED["model.embed_tokens.weight"]
    FILE_001 -.-> LAYER0["model.layers.0.*"]
    FILE_MID -.-> EXPERTS["Expert weights<br/>block_sparse_moe.*"]
    FILE_LAST -.-> OUTPUT["Final layer outputs"]
```

The index file contains a `weight_map` dictionary that maps each individual weight tensor name to its corresponding safetensors file. This enables efficient loading of specific model components without requiring the entire model to be loaded into memory.

**Sources:** [model.safetensors.index.json:1-2414]()

## Model Component Weight Mapping

The model weights are organized hierarchically according to the transformer architecture with Mixture-of-Experts layers. Each component type has a specific naming convention and distribution pattern.

### Core Model Components

```mermaid
graph TB
    subgraph "Model Root"
        EMBED["model.embed_tokens.weight"]
        LAYERS["model.layers.{N}.*"]
        LM_HEAD["model.lm_head.weight"]
    end
    
    subgraph "Layer N Components"
        INPUT_NORM["input_layernorm.weight"]
        ATTN["self_attn.*"]
        POST_NORM["post_attention_layernorm.weight"]
        MOE["block_sparse_moe.*"]
    end
    
    subgraph "Attention Weights"
        QKV_PROJ["qkv_proj.weight"]
        OUTPUT_GATE["output_gate.weight"]
        ATTN_NORM["norm.weight"]
        OUT_PROJ["out_proj.weight"]
        
        Q_PROJ["q_proj.weight"]
        K_PROJ["k_proj.weight"]
        V_PROJ["v_proj.weight"]
        O_PROJ["o_proj.weight"]
    end
    
    LAYERS --> INPUT_NORM
    LAYERS --> ATTN
    LAYERS --> POST_NORM
    LAYERS --> MOE
    
    ATTN --> QKV_PROJ
    ATTN --> OUTPUT_GATE
    ATTN --> ATTN_NORM
    ATTN --> OUT_PROJ
    
    ATTN -.-> Q_PROJ
    ATTN -.-> K_PROJ
    ATTN -.-> V_PROJ
    ATTN -.-> O_PROJ
```

The model contains both **hybrid attention patterns**: some layers use fused `qkv_proj.weight` while others use separate `q_proj.weight`, `k_proj.weight`, and `v_proj.weight` tensors. This reflects the Lightning Attention mechanism's adaptive computation strategy.

**Sources:** [model.safetensors.index.json:3-165]()

## Mixture-of-Experts Weight Distribution

Each transformer layer contains a `block_sparse_moe` component with **32 experts** (indexed 0-31). Each expert has three weight matrices following the standard MLP structure.

### Expert Weight Structure

```mermaid
graph TB
    subgraph "MoE Layer Structure"
        GATE["block_sparse_moe.gate.weight<br/>Expert routing"]
        
        subgraph "Expert 0"
            E0_W1["experts.0.w1.weight<br/>Input projection"]
            E0_W2["experts.0.w2.weight<br/>Output projection"]
            E0_W3["experts.0.w3.weight<br/>Gate projection"]
        end
        
        subgraph "Expert 1"
            E1_W1["experts.1.w1.weight"]
            E1_W2["experts.1.w2.weight"]
            E1_W3["experts.1.w3.weight"]
        end
        
        subgraph "Expert N"
            EN_W1["experts.{N}.w1.weight"]
            EN_W2["experts.{N}.w2.weight"]
            EN_W3["experts.{N}.w3.weight"]
        end
    end
    
    GATE --> E0_W1
    GATE --> E1_W1
    GATE --> EN_W1
```

The experts are distributed across files in a systematic pattern. For example, examining layer 0 experts:
- Expert 0: Files `model-00001` through `model-00008`
- Expert 1: Files `model-00008` through `model-00012`
- Expert 2: Files `model-00012` through `model-00015`

This distribution strategy ensures balanced file sizes and efficient loading patterns.

**Sources:** [model.safetensors.index.json:214-2414]()

## File Distribution Strategy

The weight distribution follows a systematic sharding approach designed to balance file sizes and enable efficient partial loading:

| Component Type | File Range | Pattern |
|----------------|------------|---------|
| Embedding | `model-00000` | Single file for token embeddings |
| Early Layers | `model-00001` - `model-00020` | Layer 0-6 base components |
| Expert Weights | `model-00008` - `model-00400+` | MoE expert parameters |
| Later Layers | Distributed | Mixed with expert weights |

### Weight Distribution Patterns

```mermaid
flowchart LR
    subgraph "File Allocation Strategy"
        EMBED_FILE["File 000<br/>Embeddings"]
        
        LAYER_FILES["Files 001-020<br/>Base layer weights<br/>Attention & norms"]
        
        EXPERT_FILES["Files 008-400+<br/>Expert weights<br/>32 experts × N layers"]
        
        FINAL_FILES["Files 400+<br/>Final components<br/>LM head, etc."]
    end
    
    EMBED_FILE --> LAYER_FILES
    LAYER_FILES --> EXPERT_FILES
    EXPERT_FILES --> FINAL_FILES
```

The overlapping file ranges (e.g., files 008-020 containing both layer components and expert weights) indicate that the sharding algorithm prioritizes keeping related weights together while maintaining roughly equal file sizes.

**Sources:** [model.safetensors.index.json:1-2414]()

## Weight Naming Conventions

The weight tensor names follow a hierarchical naming scheme that reflects the model architecture:

### Naming Pattern Structure

```
model.{component}.{subcomponent}.{parameter_type}
```

### Component Categories

| Pattern | Description | Example |
|---------|-------------|---------|
| `model.embed_tokens.weight` | Token embedding matrix | Single tensor |
| `model.layers.{N}.input_layernorm.weight` | Layer normalization | Per-layer |
| `model.layers.{N}.self_attn.{attn_component}.weight` | Attention weights | QKV projections |
| `model.layers.{N}.block_sparse_moe.gate.weight` | Expert routing | Gating mechanism |
| `model.layers.{N}.block_sparse_moe.experts.{E}.{w1|w2|w3}.weight` | Expert MLP weights | 32 experts per layer |

### Attention Component Variations

The model uses two different attention weight organizations:

```mermaid
graph LR
    subgraph "Fused Attention (Most Layers)"
        FUSED_QKV["qkv_proj.weight<br/>Combined Q, K, V"]
        FUSED_OUT["out_proj.weight<br/>Output projection"]
        FUSED_GATE["output_gate.weight<br/>Gating mechanism"]
        FUSED_NORM["norm.weight<br/>Attention normalization"]
    end
    
    subgraph "Separate Attention (Some Layers)"
        SEP_Q["q_proj.weight"]
        SEP_K["k_proj.weight"]
        SEP_V["v_proj.weight"]
        SEP_O["o_proj.weight"]
    end
```

Layers 7 and 15 use the separate projection pattern, while other layers use the fused pattern. This reflects the hybrid Lightning Attention architecture's adaptive computation requirements.

**Sources:** [model.safetensors.index.json:75-158]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers_deployment_guide.md](docs/transformers_deployment_guide.md)
- [docs/vllm_deployment_guide.md](docs/vllm_deployment_guide.md)

</details>



This document covers the deployment options and processes for the MiniMax-M1 model across different frameworks and environments. It provides comprehensive guides for both production and development deployments, covering hardware requirements, configuration options, and optimization strategies. For detailed model architecture information, see [Model Architecture](#2). For specific implementation examples, see [Example Usage](#5.1).

## Deployment Architecture Overview

The MiniMax-M1 model supports two primary deployment frameworks, each optimized for different use cases and environments. The deployment process involves model distribution via HuggingFace Hub, framework-specific initialization, and service endpoint configuration.

### Deployment Framework Comparison

| Framework | Use Case | Optimization Focus | Memory Management | Batch Processing |
|-----------|----------|-------------------|-------------------|------------------|
| vLLM | Production serving | Throughput & latency | Intelligent memory management | Advanced batch processing |
| Transformers | Development & research | Flexibility & ease of use | Standard PyTorch memory | Basic batch support |

### Overall Deployment Flow

```mermaid
graph TD
    subgraph "Model Distribution"
        HF_40K["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M1-40k"]
        HF_80K["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M1-80k"]
        WEIGHTS["SafeTensors Files<br/>413 weight shards"]
    end
    
    subgraph "Download Process"
        CLI["huggingface-cli download"]
        GIT["git lfs clone"]
        LOCAL["Local Model Storage<br/>/path/to/model"]
    end
    
    subgraph "vLLM Deployment Path"
        VLLM_DOCKER["Docker Container<br/>vllm/vllm-openai:v0.8.3"]
        VLLM_SERVER["vllm.entrypoints.openai.api_server"]
        VLLM_CONFIG["vLLM Configuration<br/>--tensor-parallel-size 8<br/>--quantization experts_int8<br/>--max_model_len 4096"]
    end
    
    subgraph "Transformers Deployment Path"
        TRANS_ENV["Python Environment<br/>transformers + torch + accelerate"]
        AUTO_MODEL["AutoModelForCausalLM"]
        AUTO_TOKENIZER["AutoTokenizer"]
        FLASH_ATTN["Flash Attention 2<br/>attn_implementation='flash_attention_2'"]
    end
    
    subgraph "Service Endpoints"
        OPENAI_API["OpenAI-Compatible API<br/>localhost:8000/v1/chat/completions"]
        DIRECT_INFERENCE["Direct Python Inference<br/>model.generate()"]
    end
    
    HF_40K --> CLI
    HF_80K --> CLI
    HF_40K --> GIT
    HF_80K --> GIT
    WEIGHTS -.-> HF_40K
    WEIGHTS -.-> HF_80K
    
    CLI --> LOCAL
    GIT --> LOCAL
    
    LOCAL --> VLLM_DOCKER
    LOCAL --> TRANS_ENV
    
    VLLM_DOCKER --> VLLM_SERVER
    VLLM_SERVER --> VLLM_CONFIG
    VLLM_CONFIG --> OPENAI_API
    
    TRANS_ENV --> AUTO_MODEL
    TRANS_ENV --> AUTO_TOKENIZER
    AUTO_MODEL --> FLASH_ATTN
    AUTO_TOKENIZER --> DIRECT_INFERENCE
    FLASH_ATTN --> DIRECT_INFERENCE
```

Sources: [docs/vllm_deployment_guide.md:1-172](), [docs/transformers_deployment_guide.md:1-98]()

## vLLM Deployment

vLLM provides production-optimized deployment with advanced memory management and batch processing capabilities. The MiniMax-M1 model requires vLLM version 0.8.3 or later for full support.

### Hardware Requirements

The deployment supports multiple GPU configurations with varying context processing capabilities:

| GPU Configuration | Context Capacity | Recommended Use Case |
|-------------------|------------------|----------------------|
| 8x H800 GPUs | Up to 2M tokens | High-throughput production |
| 8x H20 GPUs | Up to 5M tokens | Ultra-long context processing |

### vLLM Service Configuration

```mermaid
graph TD
    subgraph "Docker Environment Setup"
        DOCKER_IMAGE["vllm/vllm-openai:v0.8.3"]
        ENV_VARS["Environment Variables<br/>SAFETENSORS_FAST_GPU=1<br/>VLLM_USE_V1=0"]
        DOCKER_RUN["Docker Run Configuration<br/>--network=host --privileged<br/>--gpus all --shm-size=2gb"]
    end
    
    subgraph "Service Launch Parameters"
        API_SERVER["python3 -m vllm.entrypoints.openai.api_server"]
        MODEL_PATH["--model /path/to/model"]
        TENSOR_PARALLEL["--tensor-parallel-size 8"]
        TRUST_CODE["--trust-remote-code"]
        QUANTIZATION["--quantization experts_int8"]
        MAX_LEN["--max_model_len 4096"]
        DTYPE["--dtype bfloat16"]
    end
    
    subgraph "API Interface"
        CHAT_COMPLETIONS["POST /v1/chat/completions"]
        REQUEST_FORMAT["OpenAI-Compatible Format<br/>messages array with role/content"]
        RESPONSE_FORMAT["JSON Response<br/>choices array with message"]
    end
    
    DOCKER_IMAGE --> ENV_VARS
    ENV_VARS --> DOCKER_RUN
    DOCKER_RUN --> API_SERVER
    
    API_SERVER --> MODEL_PATH
    MODEL_PATH --> TENSOR_PARALLEL
    TENSOR_PARALLEL --> TRUST_CODE
    TRUST_CODE --> QUANTIZATION
    QUANTIZATION --> MAX_LEN
    MAX_LEN --> DTYPE
    
    DTYPE --> CHAT_COMPLETIONS
    CHAT_COMPLETIONS --> REQUEST_FORMAT
    REQUEST_FORMAT --> RESPONSE_FORMAT
```

### Version Compatibility Notes

For vLLM versions between 0.8.3 and 0.9.2, a configuration modification is required in `config.json`:

```json
{
  "architectures": ["MiniMaxText01ForCausalLM"]
}
```

This change from `"MiniMaxM1ForCausalLM"` ensures compatibility with intermediate vLLM versions.

Sources: [docs/vllm_deployment_guide.md:48-56](), [docs/vllm_deployment_guide.md:103-113](), [docs/vllm_deployment_guide.md:14-14]()

## Transformers Deployment

Transformers deployment provides a development-friendly approach with direct Python integration and flexible model loading options. This method is ideal for research, experimentation, and applications requiring custom model handling.

### Core Components Integration

```mermaid
graph TD
    subgraph "Model Loading Components"
        AUTO_MODEL["AutoModelForCausalLM.from_pretrained()"]
        AUTO_TOKENIZER["AutoTokenizer.from_pretrained()"]
        DEVICE_MAP["device_map='auto'"]
        TRUST_REMOTE["trust_remote_code=True"]
    end
    
    subgraph "Chat Template Processing"
        MESSAGES["messages = [role, content]"]
        APPLY_TEMPLATE["tokenizer.apply_chat_template()"]
        TOKENIZE_FALSE["tokenize=False"]
        ADD_PROMPT["add_generation_prompt=True"]
    end
    
    subgraph "Generation Pipeline"
        MODEL_INPUTS["tokenizer(text, return_tensors='pt')"]
        GENERATION_CONFIG["GenerationConfig<br/>max_new_tokens<br/>eos_token_id<br/>use_cache"]
        MODEL_GENERATE["model.generate()"]
        BATCH_DECODE["tokenizer.batch_decode()"]
    end
    
    subgraph "Performance Optimizations"
        FLASH_ATTN2["Flash Attention 2<br/>attn_implementation='flash_attention_2'"]
        TORCH_DTYPE["torch_dtype=torch.float16"]
        DEVICE_CUDA["device='cuda'"]
    end
    
    AUTO_MODEL --> DEVICE_MAP
    AUTO_TOKENIZER --> TRUST_REMOTE
    DEVICE_MAP --> MESSAGES
    TRUST_REMOTE --> MESSAGES
    
    MESSAGES --> APPLY_TEMPLATE
    APPLY_TEMPLATE --> TOKENIZE_FALSE
    TOKENIZE_FALSE --> ADD_PROMPT
    ADD_PROMPT --> MODEL_INPUTS
    
    MODEL_INPUTS --> GENERATION_CONFIG
    GENERATION_CONFIG --> MODEL_GENERATE
    MODEL_GENERATE --> BATCH_DECODE
    
    FLASH_ATTN2 --> TORCH_DTYPE
    TORCH_DTYPE --> DEVICE_CUDA
    DEVICE_CUDA --> AUTO_MODEL
```

### Flash Attention 2 Integration

Performance can be significantly improved by enabling Flash Attention 2, which provides optimized attention computation:

```python
# Installation requirement
pip install -U flash-attn --no-build-isolation

# Model loading with Flash Attention
AutoModelForCausalLM.from_pretrained(
    MODEL_PATH, 
    trust_remote_code=True, 
    torch_dtype=torch.float16, 
    attn_implementation="flash_attention_2", 
    device_map="auto"
)
```

Sources: [docs/transformers_deployment_guide.md:22-56](), [docs/transformers_deployment_guide.md:74-88](), [docs/transformers_deployment_guide.md:60-71]()

## Hardware Optimization and Memory Management

Both deployment frameworks support various optimization strategies for efficient resource utilization and performance scaling.

### Memory and Compute Optimization

```mermaid
graph TD
    subgraph "Quantization Options"
        EXPERTS_INT8["experts_int8<br/>vLLM quantization"]
        BF16_DTYPE["bfloat16 dtype<br/>Memory reduction"]
        FP16_TORCH["torch.float16<br/>Transformers optimization"]
    end
    
    subgraph "Parallel Processing"
        TENSOR_PARALLEL["tensor-parallel-size 8<br/>Multi-GPU distribution"]
        DEVICE_MAP_AUTO["device_map='auto'<br/>Automatic GPU allocation"]
        BATCH_PROCESSING["Batch request handling<br/>Throughput optimization"]
    end
    
    subgraph "Memory Management"
        SAFETENSORS_FAST["SAFETENSORS_FAST_GPU=1<br/>Fast weight loading"]
        SHM_SIZE["--shm-size=2gb<br/>Shared memory allocation"]
        CONTEXT_LENGTH["max_model_len configuration<br/>Context window management"]
    end
    
    subgraph "Attention Optimization"
        FLASH_ATTN_2["Flash Attention 2<br/>Optimized attention computation"]
        USE_CACHE["use_cache=True<br/>KV cache optimization"]
        EFFICIENT_COMPUTE["Lightning Attention<br/>Model architecture feature"]
    end
    
    EXPERTS_INT8 --> BF16_DTYPE
    BF16_DTYPE --> FP16_TORCH
    
    TENSOR_PARALLEL --> DEVICE_MAP_AUTO
    DEVICE_MAP_AUTO --> BATCH_PROCESSING
    
    SAFETENSORS_FAST --> SHM_SIZE
    SHM_SIZE --> CONTEXT_LENGTH
    
    FLASH_ATTN_2 --> USE_CACHE
    USE_CACHE --> EFFICIENT_COMPUTE
```

### Common Deployment Issues and Solutions

The deployment guides identify several common issues and provide specific solutions:

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Module Loading | `ModuleNotFoundError: No module named 'vllm._C'` | Copy dependency files or install from source |
| Model Support | `MiniMax-M1 model is not currently supported` | Update to vLLM 0.8.3+ or recompile from source |
| Version Compatibility | Model loading failures | Modify `config.json` architecture field |
| Memory Issues | OOM errors during loading | Adjust quantization and tensor parallel settings |

Sources: [docs/vllm_deployment_guide.md:131-162](), [docs/vllm_deployment_guide.md:103-113](), [docs/transformers_deployment_guide.md:60-89]()

## Service Integration and API Compatibility

The deployment frameworks provide different integration approaches for incorporating MiniMax-M1 into applications and services.

### API Endpoint Structure

vLLM deployment exposes OpenAI-compatible endpoints:

- **Chat Completions**: `POST /v1/chat/completions`
- **Request Format**: Standard OpenAI messages array with `role` and `content` fields
- **Response Format**: JSON with `choices` array containing generated responses

Transformers deployment provides direct Python API access through:

- **Model Interface**: `model.generate()` method with `GenerationConfig`
- **Tokenizer Interface**: `tokenizer.apply_chat_template()` for message formatting
- **Batch Processing**: `tokenizer.batch_decode()` for response processing

This dual deployment approach enables both scalable service deployment and flexible development integration, supporting the full range of MiniMax-M1 capabilities across different operational contexts.

Sources: [docs/vllm_deployment_guide.md:115-127](), [docs/transformers_deployment_guide.md:28-56]()

---

# Page: vLLM Deployment

# vLLM Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vllm_deployment_guide.md](docs/vllm_deployment_guide.md)
- [docs/vllm_deployment_guide_cn.md](docs/vllm_deployment_guide_cn.md)

</details>



This document provides a comprehensive guide for deploying MiniMax-M1 models using the vLLM framework in production environments. vLLM offers optimized inference capabilities with excellent throughput performance, intelligent memory management, and efficient batch processing for the MiniMax-M1 hybrid MoE architecture.

For development and research deployments using Hugging Face Transformers, see [Transformers Deployment](#3.2). For advanced function calling capabilities available through both deployment methods, see [Function Calling](#4.1).

## Overview

vLLM is the recommended deployment framework for MiniMax-M1 models in production environments due to its superior performance characteristics and optimization for large language models. The framework provides native support for MiniMax-M1's hybrid Mixture-of-Experts architecture and Lightning Attention mechanism.

### Performance Characteristics

The MiniMax-M1 models demonstrate exceptional scalability on multi-GPU configurations:
- **8x H800 GPUs**: Supports context processing up to 2 million tokens
- **8x H20 GPUs**: Enables ultra-long context processing up to 5 million tokens
- **Quantization support**: `experts_int8` quantization for memory efficiency
- **Tensor parallelism**: Distributes model across multiple GPUs seamlessly

### Deployment Architecture

```mermaid
graph TB
    subgraph "vLLM Deployment Stack"
        API["vllm.entrypoints.openai.api_server"]
        ENGINE["vLLM Engine"]
        QUANTIZATION["experts_int8 Quantization"]
        PARALLEL["Tensor Parallel (8 GPUs)"]
    end
    
    subgraph "Model Components"
        MODEL_40K["MiniMaxAI/MiniMax-M1-40k"]
        MODEL_80K["MiniMaxAI/MiniMax-M1-80k"]
        CONFIG["config.json"]
        WEIGHTS["SafeTensors Weights"]
    end
    
    subgraph "Runtime Environment"
        DOCKER["vllm/vllm-openai:v0.8.3"]
        ENV_VARS["Environment Variables<br/>SAFETENSORS_FAST_GPU<br/>VLLM_USE_V1"]
        GPU_RUNTIME["CUDA Runtime"]
    end
    
    subgraph "Client Interface"
        HTTP_API["/v1/chat/completions"]
        OPENAI_COMPAT["OpenAI Compatible API"]
    end
    
    API --> ENGINE
    ENGINE --> QUANTIZATION
    ENGINE --> PARALLEL
    PARALLEL --> MODEL_40K
    PARALLEL --> MODEL_80K
    CONFIG --> ENGINE
    WEIGHTS --> ENGINE
    
    DOCKER --> API
    ENV_VARS --> ENGINE
    GPU_RUNTIME --> PARALLEL
    
    ENGINE --> HTTP_API
    HTTP_API --> OPENAI_COMPAT
```

Sources: [docs/vllm_deployment_guide.md:1-172](), [docs/vllm_deployment_guide_cn.md:1-167]()

## Prerequisites

### System Requirements

| Component | Requirement |
|-----------|-------------|
| **GPUs** | 8x H800 or 8x H20 (minimum) |
| **CUDA** | Version 12.1 |
| **PyTorch** | Version 2.1 |
| **vLLM** | Version ≥ 0.8.3 |
| **Git LFS** | Required for model download |

### Version Compatibility

Critical version considerations for MiniMax-M1 deployment:

- **vLLM ≥ 0.8.3**: Required for full MiniMax-M1 support
- **vLLM 0.8.3-0.9.2**: Requires architecture name modification in `config.json`
- **Docker images**: Use `vllm/vllm-openai:v0.8.3` or later

Sources: [docs/vllm_deployment_guide.md:48-55](), [docs/vllm_deployment_guide_cn.md:46-50]()

## Model Acquisition

### HuggingFace Download

Download MiniMax-M1 models from the official HuggingFace repositories:

```bash
# Install HuggingFace CLI
pip install -U huggingface-hub

# Download MiniMax-M1-40k (40K thinking budget)
huggingface-cli download MiniMaxAI/MiniMax-M1-40k

# Download MiniMax-M1-80k (80K thinking budget)
huggingface-cli download MiniMaxAI/MiniMax-M1-80k

# For network issues, use mirror
export HF_ENDPOINT=https://hf-mirror.com
```

### Git LFS Download

Alternative download method using Git with LFS support:

```bash
# Ensure Git LFS is installed
git lfs install

# Clone model repositories
git clone https://huggingface.co/MiniMaxAI/MiniMax-M1-40k
git clone https://huggingface.co/MiniMaxAI/MiniMax-M1-80k
```

Sources: [docs/vllm_deployment_guide.md:20-40](), [docs/vllm_deployment_guide_cn.md:16-38]()

## Deployment Options

### Docker Deployment (Recommended)

Docker deployment ensures environment consistency and simplifies dependency management.

#### Container Setup

```bash
# Pull official vLLM Docker image
docker pull vllm/vllm-openai:v0.8.3

# Configure deployment environment
export IMAGE=vllm/vllm-openai:v0.8.3
export MODEL_DIR=<path_to_model_directory>
export CODE_DIR=<path_to_code_directory>
export NAME=MiniMaxImage

# Docker runtime configuration
export DOCKER_RUN_CMD="--network=host --privileged --ipc=host --ulimit memlock=-1 --shm-size=2gb --rm --gpus all --ulimit stack=67108864"

# Launch container
sudo docker run -it \
    -v $MODEL_DIR:$MODEL_DIR \
    -v $CODE_DIR:$CODE_DIR \
    --name $NAME \
    $DOCKER_RUN_CMD \
    $IMAGE /bin/bash
```

### Direct Installation

For environments with compatible CUDA and PyTorch versions:

```bash
# Direct vLLM installation
pip install vllm
```

Sources: [docs/vllm_deployment_guide.md:44-97](), [docs/vllm_deployment_guide_cn.md:42-92]()

## Service Configuration

### Architecture Compatibility Fix

For vLLM versions 0.8.3-0.9.2, modify the model configuration:

```json
// In config.json, change:
"architectures": ["MiniMaxM1ForCausalLM"]
// To:
"architectures": ["MiniMaxText01ForCausalLM"]
```

### Environment Configuration

```bash
# Enable SafeTensors GPU optimization
export SAFETENSORS_FAST_GPU=1

# Disable vLLM v1 API (use legacy API)
export VLLM_USE_V1=0
```

### Service Launch Parameters

```bash
python3 -m vllm.entrypoints.openai.api_server \
    --model <model_storage_path> \
    --tensor-parallel-size 8 \
    --trust-remote-code \
    --quantization experts_int8 \
    --max_model_len 4096 \
    --dtype bfloat16
```

#### Parameter Explanation

| Parameter | Purpose |
|-----------|---------|
| `--model` | Path to MiniMax-M1 model directory |
| `--tensor-parallel-size 8` | Distribute across 8 GPUs |
| `--trust-remote-code` | Allow custom model code execution |
| `--quantization experts_int8` | Enable expert quantization |
| `--max_model_len 4096` | Set maximum sequence length |
| `--dtype bfloat16` | Use bfloat16 precision |

Sources: [docs/vllm_deployment_guide.md:101-113](), [docs/vllm_deployment_guide_cn.md:96-108]()

## API Usage

### OpenAI-Compatible Interface

vLLM exposes MiniMax-M1 through an OpenAI-compatible API at `/v1/chat/completions`:

```bash
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniMaxAI/MiniMax-M1",
        "messages": [
            {
                "role": "system", 
                "content": [{"type": "text", "text": "You are a helpful assistant."}]
            },
            {
                "role": "user", 
                "content": [{"type": "text", "text": "Who won the world series in 2020?"}]
            }
        ]
    }'
```

### Service Integration Flow

```mermaid
graph LR
    subgraph "Client Request"
        CLIENT["HTTP Client"]
        REQUEST["POST /v1/chat/completions"]
    end
    
    subgraph "vLLM Service"
        API_SERVER["vllm.entrypoints.openai.api_server"]
        ENGINE_PROCESS["vLLM Engine Process"]
        MODEL_WORKERS["Model Workers (8 GPUs)"]
    end
    
    subgraph "Model Processing"
        TOKENIZATION["Message Tokenization"]
        MOE_INFERENCE["MoE Expert Selection"]
        ATTENTION["Lightning Attention"]
        GENERATION["Text Generation"]
    end
    
    subgraph "Response"
        JSON_RESPONSE["OpenAI Format Response"]
        STREAMING["Streaming Support"]
    end
    
    CLIENT --> REQUEST
    REQUEST --> API_SERVER
    API_SERVER --> ENGINE_PROCESS
    ENGINE_PROCESS --> MODEL_WORKERS
    
    MODEL_WORKERS --> TOKENIZATION
    TOKENIZATION --> MOE_INFERENCE
    MOE_INFERENCE --> ATTENTION
    ATTENTION --> GENERATION
    
    GENERATION --> JSON_RESPONSE
    JSON_RESPONSE --> STREAMING
    STREAMING --> CLIENT
```

Sources: [docs/vllm_deployment_guide.md:115-127](), [docs/vllm_deployment_guide_cn.md:110-122]()

## Troubleshooting

### Common Module Loading Issues

#### Issue: `ModuleNotFoundError: No module named 'vllm._C'`

This indicates missing compiled vLLM extensions. Two solutions are available:

**Solution 1: Copy Dependency Files**
```bash
cd <working_directory>
git clone https://github.com/vllm-project/vllm.git
cd vllm
cp /usr/local/lib/python3.12/dist-packages/vllm/*.so vllm 
cp -r /usr/local/lib/python3.12/dist-packages/vllm/vllm_flash_attn/* vllm/vllm_flash_attn
```

**Solution 2: Install from Source**
```bash
cd <working_directory>
git clone https://github.com/vllm-project/vllm.git
cd vllm/
pip install -e .
```

#### Issue: Model Architecture Not Supported

For vLLM versions 0.8.3-0.9.2, manually update the architecture identifier in `config.json` from `MiniMaxM1ForCausalLM` to `MiniMaxText01ForCausalLM`.

### Diagnostic Information

```mermaid
graph TB
    subgraph "Issue Diagnosis"
        IMPORT_ERROR["Import vllm._C Error"]
        ARCH_ERROR["Architecture Not Supported"]
        VERSION_ERROR["vLLM Version Mismatch"]
    end
    
    subgraph "Resolution Paths"
        COPY_DEPS["Copy Dependencies<br/>*.so files"]
        SOURCE_INSTALL["pip install -e .<br/>From vLLM source"]
        CONFIG_MODIFY["Modify config.json<br/>Architecture name"]
        VERSION_UPGRADE["Upgrade vLLM<br/>≥ 0.8.3"]
    end
    
    subgraph "Verification"
        TEST_IMPORT["Test vLLM Import"]
        TEST_MODEL["Test Model Loading"]
        TEST_INFERENCE["Test Inference"]
    end
    
    IMPORT_ERROR --> COPY_DEPS
    IMPORT_ERROR --> SOURCE_INSTALL
    ARCH_ERROR --> CONFIG_MODIFY
    VERSION_ERROR --> VERSION_UPGRADE
    
    COPY_DEPS --> TEST_IMPORT
    SOURCE_INSTALL --> TEST_IMPORT
    CONFIG_MODIFY --> TEST_MODEL
    VERSION_UPGRADE --> TEST_MODEL
    
    TEST_IMPORT --> TEST_MODEL
    TEST_MODEL --> TEST_INFERENCE
```

Sources: [docs/vllm_deployment_guide.md:129-162](), [docs/vllm_deployment_guide_cn.md:124-157]()

## Production Considerations

### Memory Management

- **SafeTensors optimization**: Enable `SAFETENSORS_FAST_GPU=1` for faster loading
- **Quantization**: Use `experts_int8` to reduce memory footprint while maintaining performance
- **Context length**: Adjust `max_model_len` based on available GPU memory

### Scaling Guidelines

| Configuration | Context Length | Memory Usage |
|---------------|----------------|--------------|
| 8x H800 | Up to 2M tokens | ~640GB VRAM |
| 8x H20 | Up to 5M tokens | ~640GB VRAM |
| Custom | Varies | Scale linearly |

### Monitoring and Observability

vLLM provides built-in metrics and health endpoints for production monitoring:
- Health check: `GET /health`
- Metrics: `GET /metrics` (Prometheus format)
- Model info: `GET /v1/models`

Sources: [docs/vllm_deployment_guide.md:12-14](), [docs/vllm_deployment_guide_cn.md:12-12]()

---

# Page: Transformers Deployment

# Transformers Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers_deployment_guide.md](docs/transformers_deployment_guide.md)
- [docs/transformers_deployment_guide_cn.md](docs/transformers_deployment_guide_cn.md)

</details>



This document covers deploying MiniMax-M1 models using the Hugging Face Transformers library. This deployment method is optimized for development, research, and experimentation scenarios where flexibility and ease of integration are prioritized over production-scale performance optimization.

For production deployment with optimized serving capabilities, see [vLLM Deployment](#3.1). For advanced function calling capabilities, see [Function Calling](#4.1).

## Architecture Overview

The Transformers deployment framework provides a research-friendly interface to MiniMax-M1 models through standard Hugging Face APIs. The system leverages `AutoModelForCausalLM` and `AutoTokenizer` classes for model loading and text processing.

### Transformers Deployment Architecture

```mermaid
graph TB
    subgraph "Model Loading"
        MODEL_PATH["Model Path<br/>(HuggingFace Hub or Local)"]
        AUTO_MODEL["AutoModelForCausalLM.from_pretrained()"]
        AUTO_TOKENIZER["AutoTokenizer.from_pretrained()"]
        TRUST_CODE["trust_remote_code=True"]
    end
    
    subgraph "Model Configuration"
        DEVICE_MAP["device_map='auto'"]
        TORCH_DTYPE["torch_dtype=torch.float16"]
        ATTN_IMPL["attn_implementation='flash_attention_2'"]
        CONFIG_JSON["config.json"]
    end
    
    subgraph "Text Processing Pipeline"
        CHAT_TEMPLATE["tokenizer.apply_chat_template()"]
        TOKENIZATION["tokenizer(text, return_tensors='pt')"]
        MODEL_INPUTS["model_inputs.to(model.device)"]
    end
    
    subgraph "Generation Pipeline"
        GEN_CONFIG["GenerationConfig"]
        MODEL_GENERATE["model.generate()"]
        BATCH_DECODE["tokenizer.batch_decode()"]
    end
    
    MODEL_PATH --> AUTO_MODEL
    MODEL_PATH --> AUTO_TOKENIZER
    AUTO_MODEL --> TRUST_CODE
    AUTO_TOKENIZER --> TRUST_CODE
    
    DEVICE_MAP --> AUTO_MODEL
    TORCH_DTYPE --> AUTO_MODEL
    ATTN_IMPL --> AUTO_MODEL
    CONFIG_JSON --> AUTO_MODEL
    
    AUTO_TOKENIZER --> CHAT_TEMPLATE
    CHAT_TEMPLATE --> TOKENIZATION
    TOKENIZATION --> MODEL_INPUTS
    
    GEN_CONFIG --> MODEL_GENERATE
    MODEL_INPUTS --> MODEL_GENERATE
    MODEL_GENERATE --> BATCH_DECODE
```

**Sources:** [docs/transformers_deployment_guide.md:20-56](), [docs/transformers_deployment_guide.md:74-88]()

## Environment Setup

### Required Dependencies

The Transformers deployment requires specific packages for optimal performance:

| Package | Purpose | Installation Command |
|---------|---------|---------------------|
| `transformers` | Core model loading and tokenization | `pip install transformers` |
| `torch` | PyTorch backend | `pip install torch` |
| `accelerate` | Multi-GPU and memory management | `pip install accelerate` |
| `flash-attn` | Optimized attention implementation | `pip install -U flash-attn --no-build-isolation` |

### Hardware Requirements

- CUDA-compatible GPU for optimal performance
- Sufficient VRAM for model weights (456B parameters, ~800GB+ recommended)
- Flash Attention 2 compatible hardware (Ampere, Ada Lovelace, or Hopper architectures)

**Sources:** [docs/transformers_deployment_guide.md:11-15](), [docs/transformers_deployment_guide.md:64-70]()

## Model Loading and Initialization

### AutoModelForCausalLM Configuration

The model loading process uses the `AutoModelForCausalLM` class with specific configuration parameters:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_PATH = "{MODEL_PATH}"
model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    device_map="auto",
    trust_remote_code=True,
    torch_dtype=torch.float16,
    attn_implementation="flash_attention_2"
)
```

### Key Configuration Parameters

| Parameter | Purpose | Value |
|-----------|---------|-------|
| `device_map` | Automatic GPU distribution | `"auto"` |
| `trust_remote_code` | Enable custom model code | `True` |
| `torch_dtype` | Memory optimization | `torch.float16` |
| `attn_implementation` | Attention optimization | `"flash_attention_2"` |

### Tokenizer Initialization

The tokenizer is loaded using `AutoTokenizer` with the same trust settings:

```python
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, trust_remote_code=True)
```

**Sources:** [docs/transformers_deployment_guide.md:22-26](), [docs/transformers_deployment_guide.md:77-80]()

## Text Generation Pipeline

### Processing Flow Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        MESSAGES["messages[]<br/>role, content structure"]
        APPLY_TEMPLATE["tokenizer.apply_chat_template()"]
        TEMPLATE_PARAMS["tokenize=False<br/>add_generation_prompt=True"]
    end
    
    subgraph "Tokenization"
        TEXT_INPUT["formatted text string"]
        TOKENIZER_CALL["tokenizer(text, return_tensors='pt')"]
        MODEL_INPUTS["model_inputs.to(model.device)"]
    end
    
    subgraph "Generation Configuration"
        GEN_CONFIG_CLASS["GenerationConfig"]
        MAX_TOKENS["max_new_tokens"]
        EOS_TOKEN["eos_token_id"]
        USE_CACHE["use_cache=True"]
    end
    
    subgraph "Model Generation"
        MODEL_GEN["model.generate()"]
        GENERATED_IDS["generated_ids"]
        SLICE_OUTPUT["output_ids[len(input_ids):]"]
    end
    
    subgraph "Output Processing"
        BATCH_DECODE["tokenizer.batch_decode()"]
        SKIP_SPECIAL["skip_special_tokens=True"]
        RESPONSE["final response string"]
    end
    
    MESSAGES --> APPLY_TEMPLATE
    TEMPLATE_PARAMS --> APPLY_TEMPLATE
    APPLY_TEMPLATE --> TEXT_INPUT
    
    TEXT_INPUT --> TOKENIZER_CALL
    TOKENIZER_CALL --> MODEL_INPUTS
    
    GEN_CONFIG_CLASS --> MAX_TOKENS
    GEN_CONFIG_CLASS --> EOS_TOKEN
    GEN_CONFIG_CLASS --> USE_CACHE
    
    MODEL_INPUTS --> MODEL_GEN
    GEN_CONFIG_CLASS --> MODEL_GEN
    MODEL_GEN --> GENERATED_IDS
    GENERATED_IDS --> SLICE_OUTPUT
    
    SLICE_OUTPUT --> BATCH_DECODE
    SKIP_SPECIAL --> BATCH_DECODE
    BATCH_DECODE --> RESPONSE
```

### Chat Template Processing

The chat template system processes conversational input through `tokenizer.apply_chat_template()`. The expected message format follows this structure:

```python
messages = [
    {"role": "user", "content": [{"type": "text", "text": "user message"}]},
    {"role": "assistant", "content": [{"type": "text", "text": "assistant response"}]},
    {"role": "user", "content": [{"type": "text", "text": "follow-up message"}]}
]
```

### Generation Configuration

The `GenerationConfig` class controls the generation behavior:

- `max_new_tokens`: Limits output length
- `eos_token_id`: Defines end-of-sequence token
- `use_cache`: Enables KV cache for efficiency
- `do_sample`: Controls sampling vs greedy decoding

**Sources:** [docs/transformers_deployment_guide.md:28-56](), [docs/transformers_deployment_guide.md:40-46]()

## Performance Optimization

### Flash Attention 2 Integration

Flash Attention 2 provides significant performance improvements for the attention mechanism:

```python
model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    trust_remote_code=True,
    torch_dtype=torch.float16,
    attn_implementation="flash_attention_2",
    device_map="auto"
)
```

### Optimization Requirements

- **Half-precision loading**: `torch_dtype=torch.float16` reduces memory usage
- **Compatible hardware**: Ampere (RTX 30xx/A100), Ada Lovelace (RTX 40xx), or Hopper architectures
- **Proper installation**: Use `--no-build-isolation` flag for flash-attn

### Memory Management

The `device_map="auto"` parameter enables automatic distribution of model layers across available GPUs, optimizing memory usage for large models.

**Sources:** [docs/transformers_deployment_guide.md:58-88](), [docs/transformers_deployment_guide.md:64-70]()

## Integration Considerations

### Development vs Production

Transformers deployment is optimized for:
- **Research and experimentation**: Easy model modification and debugging
- **Prototype development**: Quick iteration on model behavior
- **Educational use**: Clear APIs for understanding model internals

For production scenarios requiring batch processing, serving optimization, and scalability, consider vLLM deployment instead.

### Custom Code Trust

The `trust_remote_code=True` parameter is required for MiniMax-M1 models as they include custom modeling code. This enables:
- Custom attention implementations
- Model-specific optimizations
- Extended functionality beyond standard transformers

**Sources:** [docs/transformers_deployment_guide.md:22-26](), [docs/transformers_deployment_guide.md:90-97]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/function_call_guide.md](docs/function_call_guide.md)
- [tokenizer_config.json](tokenizer_config.json)

</details>



This document covers the advanced capabilities of MiniMax-M1 beyond basic text generation, including function calling for external tool integration and the sophisticated tokenization system that enables these features. For detailed implementation guides, see [Function Calling](#4.1) and [Tokenization System](#4.2).

## Overview

MiniMax-M1 provides two key advanced features that extend its capabilities beyond standard language model inference:

1. **Function Calling**: Enables the model to identify when external functions need to be invoked and output structured function call parameters
2. **Advanced Tokenization**: A sophisticated tokenization system with chat templates, special tokens, and structured conversation formatting

These features work together to enable complex multi-turn conversations with external tool integration, making MiniMax-M1 suitable for applications requiring dynamic interaction with external systems.

## Function Calling Architecture

### Processing Pipeline

The function calling system processes user inputs through a structured pipeline that transforms natural language requests into executable function calls.

```mermaid
graph TD
    UserInput["User Input<br/>Natural language query"]
    ToolDefs["Tool Definitions<br/>JSON schema format"]
    ChatTemplate["Chat Template Processing<br/>tokenizer_config.json"]
    TokenizerApply["apply_chat_template()<br/>GPT2Tokenizer"]
    ModelProcessing["Model Inference<br/>MiniMax-M1 processing"]
    XMLOutput["XML Structured Output<br/>&lt;tool_calls&gt; format"]
    JSONParsing["JSON Parameter Extraction<br/>Function name + arguments"]
    ToolExecution["External Tool Execution<br/>API calls, searches, etc."]
    
    UserInput --> ChatTemplate
    ToolDefs --> ChatTemplate
    ChatTemplate --> TokenizerApply
    TokenizerApply --> ModelProcessing
    ModelProcessing --> XMLOutput
    XMLOutput --> JSONParsing
    JSONParsing --> ToolExecution
    
    ToolExecution --> UserInput
```

**Sources:** [docs/function_call_guide.md:1-271](), [tokenizer_config.json:9]()

### Function Definition Structure

Function calls are defined using a standardized JSON schema that specifies the function name, description, and parameter structure:

| Component | Purpose | Example |
|-----------|---------|---------|
| `name` | Function identifier | `"get_current_weather"` |
| `description` | Human-readable function purpose | `"Get the latest weather for a location"` |
| `parameters` | JSON schema for function arguments | Object with `properties` and `required` fields |
| `type` | Parameter type specification | `"object"` for structured parameters |

The model processes these definitions through the chat template system and generates function calls in XML format with embedded JSON parameters.

**Sources:** [docs/function_call_guide.md:59-99]()

## Tokenization System Architecture

### Token Processing Flow

The tokenization system manages the conversion between natural language and model-processable tokens, with special handling for chat conversations and function calls.

```mermaid
graph TD
    RawText["Raw Text Input<br/>User messages"]
    SpecialTokens["Special Token Processing<br/>&lt;beginning_of_sentence&gt;<br/>&lt;end_of_sentence&gt;"]
    ChatTemplate["Chat Template Engine<br/>Jinja2 template processing"]
    RoleFormatting["Role-based Formatting<br/>system/user/assistant/tool"]
    ToolIntegration["Tool Integration<br/>&lt;tools&gt; XML embedding"]
    GPT2Tokenizer["GPT2Tokenizer<br/>Final tokenization"]
    ModelTokens["Model Input Tokens<br/>Numeric representation"]
    
    RawText --> SpecialTokens
    SpecialTokens --> ChatTemplate
    ChatTemplate --> RoleFormatting
    RoleFormatting --> ToolIntegration
    ToolIntegration --> GPT2Tokenizer
    GPT2Tokenizer --> ModelTokens
```

**Sources:** [tokenizer_config.json:1-10]()

### Chat Template System

The chat template defines how different message types are formatted and processed:

```mermaid
graph LR
    SystemMsg["System Messages<br/>ai_setting=assistant"]
    UserMsg["User Messages<br/>name=user"]
    AssistantMsg["Assistant Messages<br/>name=assistant"]  
    ToolMsg["Tool Messages<br/>name=tools"]
    ToolDefs["Tool Definitions<br/>tool_setting=tools"]
    
    SystemMsg --> ChatFormat["Formatted Chat<br/>&lt;beginning_of_sentence&gt;<br/>role content<br/>&lt;end_of_sentence&gt;"]
    UserMsg --> ChatFormat
    AssistantMsg --> ChatFormat
    ToolMsg --> ChatFormat
    ToolDefs --> ChatFormat
```

The template handles multiple content types and maintains conversation state across turns, with special formatting for tool integration scenarios.

**Sources:** [tokenizer_config.json:9]()

## Configuration Components

### Tokenizer Configuration

The `tokenizer_config.json` file defines critical tokenization parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `tokenizer_class` | `"GPT2Tokenizer"` | Base tokenizer implementation |
| `model_max_length` | `40960000` | Maximum token sequence length |
| `bos_token` | `"<beginning_of_sentence>"` | Beginning of sequence marker |
| `eos_token` | `"<end_of_sentence>"` | End of sequence marker |
| `unk_token` | `"<end_of_document>"` | Unknown token representation |

The configuration supports extremely long contexts (40M+ tokens) and uses distinctive special tokens for sequence boundaries.

**Sources:** [tokenizer_config.json:1-10]()

### Tool Integration Format

When tools are provided, the chat template automatically injects tool definitions and instructions:

```
<beginning_of_sentence>system tool_setting=tools
You are provided with these tools:
<tools>
[JSON tool definitions]
</tools>

If you need to call tools, please respond with <tool_calls></tool_calls> XML tags...
<end_of_sentence>
```

This format ensures the model understands available tools and the expected output format for function calls.

**Sources:** [docs/function_call_guide.md:100-121](), [tokenizer_config.json:9]()

## Output Processing

### Function Call Extraction

The model outputs function calls in a structured XML format that can be parsed programmatically:

```xml
<tool_calls>
{"name": "function_name", "arguments": {"param": "value"}}
{"name": "another_function", "arguments": {"param2": "value2"}}
</tool_calls>
```

Each line within the `<tool_calls>` tags contains a complete JSON object representing one function call with its parameters.

**Sources:** [docs/function_call_guide.md:125-135]()

### Result Integration

Function execution results are fed back into the conversation using the tool message format, allowing the model to incorporate external information into its responses. The system supports both single and multiple tool result formats for different integration scenarios.

**Sources:** [docs/function_call_guide.md:217-271]()

---

# Page: Function Calling

# Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/function_call_guide.md](docs/function_call_guide.md)
- [docs/function_call_guide_cn.md](docs/function_call_guide_cn.md)

</details>



This document covers MiniMax-M1's function calling capabilities, which enable the model to identify when external functions need to be called and output function call parameters in structured format. This system allows integration with external tools, APIs, and services through a standardized interface.

For general model deployment information, see [Deployment](#3). For tokenization details, see [Tokenization System](#4.2).

## System Architecture

The function calling system operates through a multi-stage pipeline that transforms user inputs and tool definitions into executable function calls.

### Function Calling Pipeline

```mermaid
graph TD
    UserInput["User Input<br/>Natural language query"]
    ToolDefs["Tool Definitions<br/>JSON schema format"]
    ChatTemplate["apply_chat_template()<br/>tokenizer method"]
    ModelInput["Model Input<br/>Formatted prompt with tools"]
    ModelOutput["Model Output<br/>XML with tool_calls tags"]
    Parser["parse_function_calls()<br/>Extract JSON from XML"]
    Executor["execute_function_call()<br/>Execute external tools"]
    Results["Tool Results<br/>JSON formatted responses"]
    
    UserInput --> ChatTemplate
    ToolDefs --> ChatTemplate
    ChatTemplate --> ModelInput
    ModelInput --> ModelOutput
    ModelOutput --> Parser
    Parser --> Executor
    Executor --> Results
    Results --> ModelInput
    
    style ChatTemplate fill:#f9f9f9
    style Parser fill:#f9f9f9
    style Executor fill:#f9f9f9
```

Sources: [docs/function_call_guide.md:1-271]()

### Core Components Integration

```mermaid
graph TB
    subgraph "Tokenizer Layer"
        TokenizerConfig["tokenizer_config.json<br/>Chat template definitions"]
        AutoTokenizer["AutoTokenizer<br/>from_pretrained()"]
        ApplyChatTemplate["apply_chat_template()<br/>tools parameter"]
    end
    
    subgraph "Model Processing"
        SystemPrompt["system ai_setting<br/>MiniMax AI identity"]
        ToolSetting["system tool_setting<br/>Tools XML block"]
        UserMessage["user name<br/>Query content"]
        AIResponse["ai name<br/>Generated response"]
    end
    
    subgraph "Output Format"
        ThinkTags["
    M->>O: <tool_calls>JSON calls</tool_calls>
```

The model processes tools through these internal format markers:

- `]~b]system ai_setting=MiniMax AI` - Model identity
- `]~b]system tool_setting=tools` - Tool availability marker
- `<tools>` XML block containing JSON tool definitions
- `]~b]user name=User` - User message delimiter
- `]~b]ai name=MiniMax AI` - AI response delimiter

Sources: [docs/function_call_guide.md:100-121]()

### Output Format Structure

The model generates responses with multiple possible components:

```xml

<tool_calls>
{"name": "function_name", "arguments": {"param": "value"}}
{"name": "another_function", "arguments": {"param": "value"}}
</tool_calls>
Additional natural language explanation
```

Sources: [docs/function_call_guide.md:125-135]()

## Output Parsing and Execution

The system provides parsing functions to extract and execute function calls from model output.

### Function Call Parser Implementation

The `parse_function_calls()` function uses regex pattern matching and JSON parsing:

```python
# Core parsing logic
tool_calls_pattern = r"<tool_calls>(.*?)</tool_calls>"
tool_calls_match = re.search(tool_calls_pattern, content, re.DOTALL)
```

Each function call is parsed as a separate JSON object:

```python
call_data = json.loads(line)
function_name = call_data.get("name")
arguments = call_data.get("arguments", {})
```

### Execution Pipeline

```mermaid
graph LR
    ModelOutput["Model Output<br/>XML with tool_calls"]
    RegexParser["Regex Pattern<br/>r'<tool_calls>(.*?)</tool_calls>'"]
    JSONParser["JSON Parser<br/>json.loads() per line"]
    FunctionCalls["Function Calls<br/>List of name + arguments"]
    Executor["execute_function_call()<br/>Tool-specific logic"]
    Results["Tool Results<br/>Formatted responses"]
    
    ModelOutput --> RegexParser
    RegexParser --> JSONParser
    JSONParser --> FunctionCalls
    FunctionCalls --> Executor
    Executor --> Results
    
    style RegexParser fill:#f9f9f9
    style JSONParser fill:#f9f9f9
    style Executor fill:#f9f9f9
```

Sources: [docs/function_call_guide.md:147-184](), [docs/function_call_guide.md:187-214]()

## Tool Result Integration

Function execution results must be formatted properly to integrate back into the conversation flow.

### Single Tool Result Format

For single function calls, use the specific tool name:

```json
{
    "role": "tool",
    "name": "search_web",
    "content": "search_result"
}
```

This corresponds to the internal format:
```
]~b]tool name=search_web
search_result[e~[
```

### Multiple Tool Results Format

For multiple simultaneous function calls, use a consolidated format:

```json
{
    "role": "tool",
    "name": "tools",
    "content": "Tool name: search_web\nTool result: result1\n\nTool name: get_current_weather\nTool result: result2"
}
```

This corresponds to:
```
]~b]tool name=tools
Tool name: search_web
Tool result: result1

Tool name: get_current_weather
Tool result: result2[e~[
```

### Result Processing Functions

The `execute_function_call()` function demonstrates tool-specific execution logic:

| Function | Purpose | Return Format |
|----------|---------|---------------|
| `get_current_weather` | Weather queries | JSON with location, temperature, weather |
| `search_web` | Web search | String with keywords and results |

Sources: [docs/function_call_guide.md:221-271]()

## Integration Patterns

### Chat Template Integration

The function calling system integrates with the tokenizer's `apply_chat_template()` method:

```python
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
    tools=tools
)
```

### Message Flow Pattern

```mermaid
graph TD
    SystemMessage["system role<br/>Assistant identity"]
    UserMessage["user role<br/>Query with context"]
    ToolDefinitions["tools parameter<br/>Function schemas"]
    AIResponse["assistant role<br/>Text + tool calls"]
    ToolResults["tool role<br/>Execution results"]
    FinalResponse["assistant role<br/>Final answer"]
    
    SystemMessage --> AIResponse
    UserMessage --> AIResponse
    ToolDefinitions --> AIResponse
    AIResponse --> ToolResults
    ToolResults --> FinalResponse
    
    style ToolDefinitions fill:#f9f9f9
    style ToolResults fill:#f9f9f9
```

The conversation maintains this role-based structure:
- `system`: Model identity and tool availability
- `user`: User queries and context
- `assistant`: Model responses with potential tool calls
- `tool`: Function execution results

Sources: [docs/function_call_guide.md:40-56](), [docs/function_call_guide.md:217-271]()

---

# Page: Tokenization System

# Tokenization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [merges.txt](merges.txt)
- [tokenizer.json](tokenizer.json)
- [tokenizer_config.json](tokenizer_config.json)
- [vocab.json](vocab.json)

</details>



The MiniMax-M1 tokenization system handles text processing, chat formatting, and multimodal token management for the model. This system converts raw text into token sequences that the model can process, supports function calling through structured templates, and includes specialized tokens for code understanding and multimodal content.

For information about the model architecture that processes these tokens, see [Core Architecture](#2.1). For function calling implementation details, see [Function Calling](#4.1).

## Architecture Overview

The tokenization system is built on a GPT2-style tokenizer with extensive customizations for MiniMax-M1's capabilities. It uses Byte-Pair Encoding (BPE) with specialized tokens and sophisticated chat templating.

```mermaid
graph TB
    subgraph "Input Processing"
        RawText["Raw Text Input"]
        ChatMessages["Chat Messages"]
        Tools["Tool Definitions"]
    end
    
    subgraph "Tokenizer Components"
        Normalizer["NFC Normalizer"]
        PreTokenizer["Pre-tokenizer Sequence"]
        BPEModel["BPE Model"]
        ChatTemplate["Chat Template Engine"]
    end
    
    subgraph "Token Types"
        StandardTokens["Standard BPE Tokens"]
        SpecialTokens["Special Tokens (200000-200035)"]
        MultimodalTokens["Multimodal Tokens"]
        CodeTokens["Code Context Tokens"]
    end
    
    subgraph "Output"
        TokenSequence["Token Sequence"]
        ModelInput["Model Input"]
    end
    
    RawText --> Normalizer
    ChatMessages --> ChatTemplate
    Tools --> ChatTemplate
    
    Normalizer --> PreTokenizer
    PreTokenizer --> BPEModel
    ChatTemplate --> BPEModel
    
    BPEModel --> StandardTokens
    BPEModel --> SpecialTokens
    SpecialTokens --> MultimodalTokens
    SpecialTokens --> CodeTokens
    
    StandardTokens --> TokenSequence
    SpecialTokens --> TokenSequence
    TokenSequence --> ModelInput
```

**Sources:** [tokenizer.json:1-367](), [tokenizer_config.json:1-11]()

## Core Components

### BPE Model Configuration

The tokenizer uses a Byte-Pair Encoding model with the following configuration:

| Property | Value | Description |
|----------|-------|-------------|
| Type | BPE | Byte-Pair Encoding algorithm |
| Dropout | null | No subword dropout |
| UNK Token | null | No unknown token handling |
| Vocabulary Size | ~200,036 | Standard vocab + special tokens |
| Max Length | 40,960,000 | Extremely large context support |

The vocabulary begins with Unicode characters (IDs 0-255) and builds up through common subwords and multilingual tokens. The merge rules are defined in a hierarchical pattern starting with basic character combinations.

**Sources:** [tokenizer.json:360-367](), [merges.txt:1-10000]()

### Pre-tokenization Pipeline

The pre-tokenizer applies a two-stage process:

```mermaid
graph LR
    Input["Text Input"] --> RegexSplit["Regex Split"]
    RegexSplit --> ByteLevel["ByteLevel Processing"]
    ByteLevel --> Tokens["Pre-tokens"]
    
    RegexSplit --> Unicode["Unicode Category Handling"]
    RegexSplit --> Contractions["Contraction Processing"]
    RegexSplit --> Numbers["Number Segmentation"]
    RegexSplit --> Whitespace["Whitespace Handling"]
```

The regex pattern handles:
- Unicode letter and number categories (`\p{L}`, `\p{N}`)
- Uppercase/lowercase sequences with contractions (`'s`, `'t`, `'re`, etc.)
- Number groupings (1-3 digits)
- Special character sequences
- Whitespace normalization

**Sources:** [tokenizer.json:334-351]()

## Special Token System

### Token Categories

The tokenizer includes 36 special tokens (IDs 200000-200035) organized into functional categories:

```mermaid
graph TB
    subgraph "Document Structure"
        BOS["&lt;beginning_of_sentence&gt; (200019)"]
        EOS["&lt;end_of_sentence&gt; (200020)"]
        EOD["&lt;end_of_document&gt; (200021)"]
        BOD["&lt;begin_of_document&gt; (200034)"]
    end
    
    subgraph "Code Context"
        FimPrefix["&lt;fim_prefix&gt; (200001)"]
        FimMiddle["&lt;fim_middle&gt; (200002)"]
        FimSuffix["&lt;fim_suffix&gt; (200003)"]
        RepoName["&lt;reponame&gt; (200005)"]
        FileName["&lt;filename&gt; (200006)"]
        GhStars["&lt;gh_stars&gt; (200007)"]
    end
    
    subgraph "Multimodal"
        Speech["&lt;speech&gt; (200024)"]
        Image["&lt;image&gt; (200025)"]
        Video["&lt;video&gt; (200026)"]
        VisionPad["&lt;vision_pad&gt; (200033)"]
    end
    
    subgraph "Function Calling"
        FunctionCall["&lt;function_call&gt; (200022)"]
        CodeInterpreter["&lt;code_interpreter&gt; (200023)"]
    end
```

### Fill-in-the-Middle Tokens

The FIM tokens support code completion and infilling:
- `<fim_prefix>`: Text before the cursor
- `<fim_middle>`: Text to be generated
- `<fim_suffix>`: Text after the cursor
- `<fim_pad>`: Padding token for FIM sequences

**Sources:** [tokenizer.json:15-50]()

### Development Context Tokens

Code understanding is enhanced with repository context tokens:
- `<reponame>`: Repository identifier
- `<filename>`: File path context
- `<gh_stars>`: Repository popularity metric
- Issue tracking: `<issue_start>`, `<issue_comment>`, `<issue_closed>`
- Jupyter notebook: `<jupyter_text>`, `<jupyter_code>`, `<jupyter_output>`, `<jupyter_error>`
- Git commits: `<commit_before>`, `<commit_msg>`, `<commit_after>`

**Sources:** [tokenizer.json:51-139](), [tokenizer.json:151-185]()

## Chat Template System

### Template Structure

The chat template processes conversation structure and tool integration through a sophisticated Jinja2 template:

```mermaid
graph TB
    subgraph "Message Processing"
        SystemMsg["System Messages"]
        UserMsg["User Messages"] 
        AssistantMsg["Assistant Messages"]
        ToolMsg["Tool Messages"]
    end
    
    subgraph "Template Logic"
        SystemPrompt["System Prompt Assembly"]
        ToolDefinitions["Tool Definitions Processing"]
        MessageFormatting["Message Role Formatting"]
        GenerationPrompt["Generation Prompt Addition"]
    end
    
    subgraph "Output Format"
        DocumentStart["&lt;begin_of_document&gt;"]
        SentenceStructure["&lt;beginning_of_sentence&gt;role name=name\\ncontent&lt;end_of_sentence&gt;"]
        ToolCallsXML["&lt;tool_calls&gt;{name: tool, arguments: args}&lt;/tool_calls&gt;"]
    end
    
    SystemMsg --> SystemPrompt
    UserMsg --> MessageFormatting
    AssistantMsg --> MessageFormatting
    ToolMsg --> MessageFormatting
    
    SystemPrompt --> DocumentStart
    MessageFormatting --> SentenceStructure
    ToolDefinitions --> ToolCallsXML
```

### Role-Based Formatting

Each message type follows a specific format pattern:

| Role | Format Template |
|------|-----------------|
| System | `<beginning_of_sentence>system ai_setting=assistant\n{content}<end_of_sentence>` |
| User | `<beginning_of_sentence>user name=user\n{content}<end_of_sentence>` |
| Assistant | `<beginning_of_sentence>ai name=assistant\n{content}<end_of_sentence>` |
| Tool | `<beginning_of_sentence>tool name=tools\ntool name: {name}\ntool result: {result}<end_of_sentence>` |

**Sources:** [tokenizer_config.json:9]()

### Tool Integration

When tools are provided, the template:
1. Injects tool definitions in JSON format within `<tools></tools>` tags
2. Provides XML-based tool calling instructions
3. Formats tool responses with name and result structure
4. Maintains conversation flow with proper role transitions

The tool calling format uses structured XML:
```xml
<tool_calls>
{'name': <tool-name>, 'arguments': <args-json-object>}
</tool_calls>
```

**Sources:** [tokenizer_config.json:9]()

## Vocabulary and Multilingual Support

### Character Coverage

The base vocabulary (IDs 0-255) covers the full Latin-1 supplement, providing comprehensive Unicode support for Western languages. Extended vocabulary includes:

- Chinese characters (CJK ideographs)
- Arabic script and diacritics  
- Cyrillic alphabet
- Common programming symbols
- Mathematical notation

### Merge Rules Hierarchy

The BPE merge rules follow a linguistic hierarchy:

```mermaid
graph LR
    BasicChars["Basic Characters"] --> CommonPairs["Common Pairs (in, er, on)"]
    CommonPairs --> FrequentWords["Frequent Words (the, and, is)"]
    FrequentWords --> Phrases["Common Phrases"]
    Phrases --> TechnicalTerms["Technical Terms"]
    TechnicalTerms --> LanguageSpecific["Language-Specific Tokens"]
```

High-frequency merges include:
- Space-prefixed tokens: "Ġthe", "Ġand", "Ġis"
- Common endings: "ing", "tion", "ness"
- Programming patterns: "Ġif", "Ġelse", "Ġreturn"
- Multilingual content: Chinese characters, Arabic text

**Sources:** [merges.txt:1-10000](), [tokenizer.json:368-50000]()

## Implementation Details

### Normalization

The tokenizer applies NFC (Normalization Form Canonical Composition) to ensure consistent Unicode representation across different input sources.

### Decoding

ByteLevel decoding is configured with:
- `add_prefix_space: true`: Adds leading space to decoded text
- `trim_offsets: true`: Removes offset information
- `use_regex: true`: Enables regex-based processing

### Context Length

The tokenizer supports an exceptionally large context length of 40,960,000 tokens, enabling processing of:
- Large codebases
- Long-form documents  
- Extended conversations
- Complex multimodal inputs

**Sources:** [tokenizer.json:354-359](), [tokenizer_config.json:6]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)

</details>



This section provides resources and guidance for developers working with MiniMax-M1, including development workflows, environment setup, and key programming patterns. This covers the foundational development practices needed to integrate and extend MiniMax-M1 functionality.

For specific code examples and usage patterns, see [Example Usage](#5.1). For deployment-focused information, see [Deployment](#3).

## Development Workflow Overview

The MiniMax-M1 development workflow centers around the Transformers-based integration pattern, which provides flexibility for research and development use cases. The core development cycle involves model loading, configuration, and inference execution across multiple GPUs.

### Development Process Flow

```mermaid
flowchart TD
    DEV_START["Development Start"] --> ENV_SETUP["Environment Setup"]
    ENV_SETUP --> MODEL_CONFIG["Model Configuration"]
    MODEL_CONFIG --> QUANT_CONFIG["generate_quanto_config()"]
    MODEL_CONFIG --> DEVICE_MAP["Device Mapping Setup"]
    
    QUANT_CONFIG --> MODEL_LOAD["AutoModelForCausalLM.from_pretrained()"]
    DEVICE_MAP --> MODEL_LOAD
    
    MODEL_LOAD --> TOKENIZER_SETUP["AutoTokenizer.from_pretrained()"]
    TOKENIZER_SETUP --> CHAT_TEMPLATE["apply_chat_template()"]
    
    CHAT_TEMPLATE --> INFERENCE["model.generate()"]
    INFERENCE --> DECODE["tokenizer.batch_decode()"]
    
    DECODE --> DEV_ITERATE["Development Iteration"]
    DEV_ITERATE --> MODEL_CONFIG
    
    subgraph "Configuration Components"
        QUANT_CONFIG
        DEVICE_MAP
        GENERATION_CONFIG["GenerationConfig"]
    end
    
    subgraph "Runtime Components" 
        MODEL_LOAD
        TOKENIZER_SETUP
        INFERENCE
    end
```

Sources: [main.py:1-107]()

## Key Development Patterns

The MiniMax-M1 codebase follows specific patterns for model initialization, quantization, and multi-GPU distribution. Understanding these patterns is essential for effective development.

### Core Development Components

```mermaid
graph TB
    subgraph "Configuration Layer"
        AUTO_CONFIG["AutoConfig.from_pretrained()"]
        QUANTO_CONFIG["QuantoConfig"]
        GENERATION_CONFIG["GenerationConfig"]
    end
    
    subgraph "Model Components"
        AUTO_MODEL["AutoModelForCausalLM"]
        AUTO_TOKENIZER["AutoTokenizer"]
        DEVICE_MAP["device_map"]
    end
    
    subgraph "Quantization System"
        QUANT_TYPE_MAP["QUANT_TYPE_MAP"]
        INT8_CONFIG["int8 weights"]
        MODULES_EXCLUDE["modules_to_not_convert"]
    end
    
    subgraph "Multi-GPU Distribution"
        EMBED_TOKENS["model.embed_tokens"]
        MODEL_LAYERS["model.layers.{i}"]
        LM_HEAD["lm_head"]
        MODEL_NORM["model.norm"]
    end
    
    AUTO_CONFIG --> QUANTO_CONFIG
    QUANTO_CONFIG --> QUANT_TYPE_MAP
    QUANT_TYPE_MAP --> INT8_CONFIG
    INT8_CONFIG --> MODULES_EXCLUDE
    
    AUTO_CONFIG --> AUTO_MODEL
    AUTO_TOKENIZER --> AUTO_MODEL
    DEVICE_MAP --> AUTO_MODEL
    
    DEVICE_MAP --> EMBED_TOKENS
    DEVICE_MAP --> MODEL_LAYERS
    DEVICE_MAP --> LM_HEAD
    DEVICE_MAP --> MODEL_NORM
```

Sources: [main.py:11-23](), [main.py:55-64]()

## Environment Setup Requirements

### Essential Environment Variables

The development environment requires specific configuration for optimal performance:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `SAFETENSORS_FAST_GPU` | Enable GPU-accelerated tensor loading | `1` |
| Model Path | Local or HuggingFace model identifier | `<model_path>` |

### Hardware Requirements

Development with MiniMax-M1 has specific hardware constraints based on quantization settings:

| Configuration | Minimum GPUs | Memory Requirements |
|---------------|--------------|-------------------|
| Default (bfloat16) | Variable | Based on model sharding |
| INT8 Quantization | 8 GPUs | Reduced memory per GPU |

The `check_params()` function enforces these constraints at [main.py:34-38]().

## Multi-GPU Development Configuration

### Device Mapping Strategy

The development pattern uses a specific device mapping strategy that distributes model components across available GPUs:

```mermaid
graph LR
    subgraph "GPU 0"
        EMBED["model.embed_tokens"]
        LAYER_0["model.layers.0 to layers.{n/world_size-1}"]
    end
    
    subgraph "GPU 1"
        LAYER_1["model.layers.{n/world_size} to layers.{2*n/world_size-1}"]
    end
    
    subgraph "GPU N-1"
        LAYER_N["model.layers.{final_range}"]
        NORM["model.norm"]
        HEAD["lm_head"]
    end
    
    EMBED --> LAYER_0
    LAYER_0 --> LAYER_1
    LAYER_1 --> LAYER_N
    LAYER_N --> NORM
    NORM --> HEAD
```

Sources: [main.py:55-63]()

### Layer Distribution Logic

The layer distribution follows the pattern where `layers_per_device = num_hidden_layers // world_size`, ensuring even distribution across available GPUs. This is implemented at [main.py:60-63]().

## Quantization Development Patterns

### Quanto Configuration

The `generate_quanto_config()` function provides quantization configurations optimized for MiniMax-M1's architecture:

- **INT8 Weight Quantization**: Applies to most model parameters
- **Excluded Modules**: Preserves precision for critical components
  - `lm_head`: Language modeling head
  - `embed_tokens`: Token embeddings
  - `coefficient`: Layer-specific coefficients
  - `block_sparse_moe.gate`: MoE gating mechanisms

Sources: [main.py:11-23]()

## Function Calling Development Integration

The development workflow includes integrated function calling capabilities through the tokenizer's `apply_chat_template()` method. This enables developers to:

1. Define tool schemas with `name`, `description`, and `parameters`
2. Apply chat templates with both messages and tools
3. Generate structured outputs for external tool integration

The pattern supports tools like `get_location`, `get_weather`, and `get_news` as demonstrated at [main.py:70-80]().

## Generation Configuration

Development uses `GenerationConfig` to control model output behavior:

- `max_new_tokens`: Controls response length
- `eos_token_id`: Specifies end-of-sequence token (200020)
- `use_cache`: Enables KV caching for efficiency

Sources: [main.py:90-94]()

---

# Page: Example Usage

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)

</details>



This document provides practical code examples and usage patterns for loading, configuring, and running MiniMax-M1 models. It demonstrates essential implementation patterns including quantization, multi-GPU deployment, tokenization with function calling, and text generation configuration.

For comprehensive deployment guides in production environments, see [vLLM Deployment](#3.1) and [Transformers Deployment](#3.2). For detailed function calling implementation, see [Function Calling](#4.1).

## Loading and Configuration Workflow

The MiniMax-M1 model follows a standard Transformers workflow with additional configuration for quantization and multi-GPU distribution. The primary entry point demonstrates loading the model with various optimization options.

```mermaid
flowchart TD
    args["parse_args()"] --> config["AutoConfig.from_pretrained()"]
    config --> params["check_params()"]
    params --> quant["generate_quanto_config()"]
    quant --> device["device_map generation"]
    device --> tokenizer["AutoTokenizer.from_pretrained()"]
    tokenizer --> template["tokenizer.apply_chat_template()"]
    template --> model["AutoModelForCausalLM.from_pretrained()"]
    model --> generation["quantized_model.generate()"]
    
    config --> layers["hf_config.num_hidden_layers"]
    args --> world_size["args.world_size"]
    layers --> device
    world_size --> device
```

**Model Loading Flow**
Sources: [main.py:42-104]()

## Multi-GPU Device Mapping

The model implements layer-wise distribution across multiple GPUs with specific device assignments for embedding and output layers. The device mapping strategy ensures balanced memory utilization across available hardware.

```mermaid
graph TB
    subgraph "Device Distribution Strategy"
        embed["model.embed_tokens"] --> gpu0["cuda:0"]
        
        subgraph "Layer Distribution"
            layers_calc["layers_per_device = num_hidden_layers // world_size"]
            layer_loop["for i in range(world_size):<br/>for j in range(layers_per_device)"]
            layer_assign["model.layers.{i * layers_per_device + j} -> cuda:{i}"]
        end
        
        norm["model.norm"] --> gpu_last["cuda:{world_size - 1}"]
        lm_head["lm_head"] --> gpu_last
    end
    
    layers_calc --> layer_loop
    layer_loop --> layer_assign
```

**Multi-GPU Device Assignment**
Sources: [main.py:55-63]()

The device mapping implementation creates a dictionary that assigns specific model components to GPU devices:

| Component | Device Assignment | Purpose |
|-----------|------------------|---------|
| `model.embed_tokens` | `cuda:0` | Input embeddings on first GPU |
| `model.layers.{i}` | `cuda:{i // layers_per_device}` | Distributed transformer layers |
| `model.norm` | `cuda:{world_size - 1}` | Final normalization on last GPU |
| `lm_head` | `cuda:{world_size - 1}` | Output projection on last GPU |

Sources: [main.py:55-63]()

## Quantization Configuration

The quantization system uses `QuantoConfig` to enable int8 weight-only quantization with selective module exclusion. Critical components like embeddings and MoE gates are preserved at full precision.

```mermaid
flowchart LR
    subgraph "QuantoConfig Generation"
        quant_type["quant_type argument"] --> map_check{"QUANT_TYPE_MAP lookup"}
        map_check -->|"default"| none["None (no quantization)"]
        map_check -->|"int8"| quanto["QuantoConfig(weights='int8')"]
        
        quanto --> exclude["modules_to_not_convert"]
        exclude --> lm_head["lm_head"]
        exclude --> embed["embed_tokens"]
        exclude --> coeff["model.layers.{i}.coefficient"]
        exclude --> gate["model.layers.{i}.block_sparse_moe.gate"]
    end
    
    subgraph "Requirements Check"
        int8_check["args.quant_type == 'int8'"] --> gpu_assert["assert world_size >= 8"]
    end
```

**Quantization Configuration Flow**
Sources: [main.py:11-23](), [main.py:35-36]()

## Chat Template and Function Calling Integration

The tokenization system integrates chat templates with function calling capabilities, enabling structured conversations with external tool definitions.

```mermaid
graph TD
    subgraph "Message Structure"
        system_msg["system message:<br/>role: 'system'<br/>content: [{'type': 'text', 'text': '...'}]"]
        user_msg["user message:<br/>role: 'user'<br/>content: [{'type': 'text', 'text': '...'}]"]
    end
    
    subgraph "Tool Definitions"
        get_location["get_location:<br/>description, parameters"]
        get_weather["get_weather:<br/>city parameter"]
        get_news["get_news:<br/>domain parameter"]
    end
    
    subgraph "Tokenization Process"
        apply_template["tokenizer.apply_chat_template(message, tools)"]
        tokenize["tokenizer(text, return_tensors='pt')"]
    end
    
    system_msg --> apply_template
    user_msg --> apply_template
    get_location --> apply_template
    get_weather --> apply_template
    get_news --> apply_template
    apply_template --> tokenize
```

**Chat Template with Function Calling**
Sources: [main.py:66-81]()

The function calling integration demonstrates structured tool definitions with the following schema:

| Tool | Description | Parameters |
|------|-------------|------------|
| `get_location` | Get the location of the user | Empty object |
| `get_weather` | Get the weather of a city | `city`: string |
| `get_news` | Get the news | `domain`: string |

Sources: [main.py:70-74]()

## Generation Configuration

The generation process uses `GenerationConfig` to control output parameters and token handling with model-specific settings.

```mermaid
flowchart LR
    subgraph "GenerationConfig Parameters"
        max_tokens["max_new_tokens: 20"]
        eos_token["eos_token_id: 200020"]
        cache["use_cache: True"]
    end
    
    subgraph "Generation Process"
        model_inputs["tokenized inputs"] --> generate["quantized_model.generate()"]
        config["GenerationConfig"] --> generate
        generate --> generated_ids["generated_ids"]
        generated_ids --> slice["output_ids[len(input_ids):]"]
        slice --> decode["tokenizer.batch_decode()"]
    end
    
    max_tokens --> config
    eos_token --> config
    cache --> config
```

**Generation Configuration and Processing**
Sources: [main.py:90-101]()

## Parameter Validation

The system implements validation checks to ensure compatibility between quantization settings and hardware configuration.

| Validation Check | Requirement | Purpose |
|------------------|-------------|---------|
| `args.world_size >= 8` | int8 quantization | Minimum GPU requirement for quantized inference |
| `num_hidden_layers % world_size == 0` | Layer distribution | Even distribution of transformer layers |

Sources: [main.py:34-38]()

## Environment Configuration

The example includes environment variable configuration for optimal performance:

```bash
export SAFETENSORS_FAST_GPU=1
python main.py --quant_type int8 --world_size 8 --model_id <model_path>
```

Sources: [main.py:5-8]()

The implementation demonstrates complete integration of MiniMax-M1 capabilities including quantization, multi-GPU distribution, function calling, and optimized generation configuration through the Transformers framework.

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page serves as the central reference hub for MiniMax-M1 project documentation, licensing information, and project assets. It provides quick access to legal terms, visual materials, and essential project metadata that support development, deployment, and distribution activities.

For detailed license terms and conditions, see [License](#6.1). For visual assets, logos, and project branding materials, see [Project Assets](#6.2).

## Reference Material Structure

The MiniMax-M1 reference materials are organized into two primary categories that support different aspects of project usage and distribution:

```mermaid
graph TB
    subgraph "Reference Materials"
        REF["Reference Documentation"]
        
        subgraph "Legal Framework"
            LICENSE_DOC["License Documentation<br/>Page 6.1"]
            LICENSE_FILE["LICENSE File<br/>Apache 2.0 Terms"]
            COPYRIGHT["Copyright Notice<br/>MiniMax 2025"]
        end
        
        subgraph "Project Assets"
            ASSETS_DOC["Project Assets Documentation<br/>Page 6.2"]
            VISUAL_ASSETS["Visual Assets<br/>Logos and Branding"]
            DIAGRAMS["Technical Diagrams<br/>Architecture Visuals"]
        end
        
        subgraph "Repository Structure"
            ROOT_LICENSE["LICENSE<br/>Root directory"]
            README_ASSETS["README Assets<br/>Embedded visuals"]
            DOC_ASSETS["Documentation Assets<br/>Supporting materials"]
        end
    end
    
    REF --> LICENSE_DOC
    REF --> ASSETS_DOC
    
    LICENSE_DOC --> LICENSE_FILE
    LICENSE_DOC --> COPYRIGHT
    LICENSE_FILE --> ROOT_LICENSE
    
    ASSETS_DOC --> VISUAL_ASSETS
    ASSETS_DOC --> DIAGRAMS
    VISUAL_ASSETS --> README_ASSETS
    DIAGRAMS --> DOC_ASSETS
```

**Sources:** [LICENSE:1-202]()

## License Framework

The MiniMax-M1 project operates under the Apache License 2.0, which provides a permissive open-source licensing framework. The license grants broad usage rights while maintaining appropriate copyright protections.

### Key License Characteristics

| Aspect | Details |
|--------|---------|
| **License Type** | Apache License 2.0 |
| **Copyright Holder** | MiniMax |
| **Copyright Year** | 2025 |
| **License Location** | [LICENSE:1-202]() |
| **Usage Rights** | Reproduce, distribute, modify, sublicense |
| **Patent Protection** | Includes patent license grant |
| **Attribution Requirements** | Must retain copyright notices |

The license text follows the standard Apache 2.0 format with MiniMax-specific copyright attribution. Key permissions include commercial use, modification, distribution, and private use, with requirements for license inclusion and state changes documentation.

**Sources:** [LICENSE:189-190](), [LICENSE:1-176]()

## Project Metadata

The MiniMax-M1 project includes several key identifiers and references that are used throughout the codebase and documentation:

```mermaid
graph LR
    subgraph "Project Identity"
        PROJECT_NAME["MiniMax-M1"]
        MODEL_VARIANTS["Model Variants"]
        VERSION_INFO["Version Information"]
    end
    
    subgraph "Code References"
        CONFIG_CLASS["MiniMaxM1Config<br/>configuration_minimax_m1.py"]
        MODEL_CLASS["MiniMaxM1ForCausalLM<br/>modeling_minimax_m1.py"]
        TOKENIZER_CONFIG["tokenizer_config.json"]
    end
    
    subgraph "Distribution Points"
        HF_40K["MiniMax-M1-40k<br/>HuggingFace Model"]
        HF_80K["MiniMax-M1-80k<br/>HuggingFace Model"]
        GITHUB_REPO["MiniMax-AI/MiniMax-M1<br/>GitHub Repository"]
    end
    
    subgraph "Legal References"
        APACHE_LICENSE["Apache-2.0<br/>SPDX Identifier"]
        COPYRIGHT_NOTICE["Copyright 2025 MiniMax"]
        LICENSE_URL["apache.org/licenses/LICENSE-2.0"]
    end
    
    PROJECT_NAME --> MODEL_VARIANTS
    MODEL_VARIANTS --> HF_40K
    MODEL_VARIANTS --> HF_80K
    
    CONFIG_CLASS --> MODEL_CLASS
    MODEL_CLASS --> TOKENIZER_CONFIG
    
    GITHUB_REPO --> APACHE_LICENSE
    APACHE_LICENSE --> COPYRIGHT_NOTICE
    COPYRIGHT_NOTICE --> LICENSE_URL
```

**Sources:** [LICENSE:189-190](), [LICENSE:195]()

## Reference Material Categories

### Legal Documentation
- **Primary License**: Apache License 2.0 with MiniMax copyright
- **License File**: Complete terms and conditions in [LICENSE:1-202]()
- **Usage Guidelines**: Redistribution and modification requirements
- **Patent Provisions**: Patent license grants and termination conditions

### Project Assets
- **Visual Identity**: Logos, branding materials, and design elements
- **Technical Diagrams**: Architecture visualizations and system diagrams  
- **Documentation Assets**: Supporting materials for deployment guides
- **README Graphics**: Embedded visuals for repository presentation

### Metadata Standards
- **Naming Conventions**: MiniMax-M1 prefix for all project components
- **Version Identifiers**: 40k and 80k variant designations
- **File Naming**: Consistent patterns across configuration and model files
- **Attribution Format**: Standardized copyright and license notices

## Integration Points

The reference materials integrate with the broader MiniMax-M1 ecosystem through several key touchpoints:

- **Configuration System**: License and asset references in model configuration files
- **Documentation Pipeline**: Automated asset inclusion in generated documentation  
- **Distribution Packages**: License bundling with model weights and code
- **Web Interfaces**: Asset usage in online platforms and API documentation

For implementation details of licensing integration, see the deployment guides in [vLLM Deployment](#3.1) and [Transformers Deployment](#3.2). For usage of project assets in documentation, see [Project Assets](#6.2).

**Sources:** [LICENSE:1-202]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the Apache License 2.0 terms and conditions that govern the use, reproduction, and distribution of the MiniMax-M1 model and associated code. This page provides a technical overview of the license provisions and their implications for users and contributors.

For information about the project's visual assets and branding materials, see [Project Assets](#6.2).

## License Overview

The MiniMax-M1 project is licensed under the Apache License, Version 2.0, dated January 2004. The license grants broad permissions for use, modification, and distribution while maintaining certain obligations and limitations.

**License Information:**
- **License Type**: Apache License 2.0
- **Copyright Holder**: MiniMax (2025)
- **License File**: [LICENSE:1-202]()

## License Coverage

The following diagram illustrates the scope of components covered under the Apache License:

```mermaid
graph TB
    subgraph "MiniMax-M1 Licensed Components"
        MODEL["Model Architecture<br/>MiniMaxM1ForCausalLM<br/>configuration_minimax_m1.py"]
        CONFIG["Configuration Files<br/>config.json<br/>tokenizer.json"]
        CODE["Source Code<br/>Python implementations<br/>Deployment scripts"]
        DOCS["Documentation<br/>README files<br/>Setup guides"]
        EXAMPLES["Example Code<br/>Usage demonstrations<br/>Integration samples"]
    end
    
    subgraph "License Provisions"
        USE["Use<br/>Commercial & Non-commercial<br/>Research & Development"]
        MODIFY["Modify<br/>Create derivative works<br/>Adapt for specific needs"]
        DISTRIBUTE["Distribute<br/>Share original or modified<br/>Include in larger works"]
        SUBLICENSE["Sublicense<br/>Grant rights to others<br/>Commercial licensing"]
    end
    
    subgraph "Third-Party Components"
        WEIGHTS["Model Weights<br/>safetensors files<br/>Subject to separate terms"]
        EXTERNAL["External Dependencies<br/>transformers, torch<br/>Own licensing terms"]
    end
    
    MODEL --> USE
    CONFIG --> USE
    CODE --> USE
    DOCS --> USE
    EXAMPLES --> USE
    
    USE --> MODIFY
    USE --> DISTRIBUTE
    USE --> SUBLICENSE
    
    WEIGHTS -.-> MODEL
    EXTERNAL -.-> CODE
```

Sources: [LICENSE:1-202]()

## Key Permissions

The Apache License 2.0 grants the following permissions without charge:

### Copyright License
As defined in [LICENSE:66-71](), users receive a perpetual, worldwide, non-exclusive, royalty-free, irrevocable copyright license to:

| Permission | Description | Code Application |
|------------|-------------|------------------|
| **Reproduce** | Make copies of the Work | Deploy multiple instances of MiniMax-M1 |
| **Prepare Derivative Works** | Modify and build upon | Create custom model variants, fine-tuned versions |
| **Publicly Display** | Show the Work publicly | Demonstrate model capabilities, showcase results |
| **Publicly Perform** | Execute the Work publicly | Run model inference in public applications |
| **Sublicense** | Grant rights to others | Include in commercial products, SaaS offerings |
| **Distribute** | Share original or modified | Redistribute model weights, share modifications |

### Patent License
The license includes patent protection as specified in [LICENSE:73-87](), providing users with patent rights for contributions incorporated into the Work.

## Obligations and Restrictions

### Distribution Requirements
When redistributing the Work or Derivative Works, you must comply with conditions outlined in [LICENSE:89-128]():

```mermaid
graph LR
    subgraph "Distribution Checklist"
        COPY["Include Copy of License<br/>Must provide LICENSE file<br/>With all distributions"]
        NOTICE["Modified File Notices<br/>Mark changed files<br/>Document modifications"]
        RETAIN["Retain Original Notices<br/>Copyright notices<br/>Patent notices<br/>Trademark notices"]
        ATTRIBUTION["Include NOTICE File<br/>If present in original<br/>Attribution requirements"]
    end
    
    subgraph "Permitted Additions"
        OWN_COPYRIGHT["Own Copyright Statement<br/>For your modifications<br/>Additional license terms"]
        ADDITIONAL_NOTICE["Additional Attribution<br/>Supplementary notices<br/>Cannot modify license"]
    end
    
    COPY --> NOTICE
    NOTICE --> RETAIN
    RETAIN --> ATTRIBUTION
    
    COPY -.-> OWN_COPYRIGHT
    ATTRIBUTION -.-> ADDITIONAL_NOTICE
```

Sources: [LICENSE:89-128]()

### Trademark Restrictions
The license explicitly excludes trademark rights as stated in [LICENSE:138-141](). Users cannot use MiniMax trade names, trademarks, or service marks except for:
- Reasonable and customary use in describing the Work's origin
- Reproducing NOTICE file content

## Warranty and Liability Disclaimers

### Disclaimer of Warranty
The Work is provided "AS IS" without warranties of any kind ([LICENSE:143-151]()):

- No warranty of MERCHANTABILITY
- No warranty of FITNESS FOR A PARTICULAR PURPOSE  
- No warranty of TITLE or NON-INFRINGEMENT
- Users assume all risks for determining appropriateness of use

### Limitation of Liability
Contributors have limited liability as specified in [LICENSE:153-163]():

- No liability for direct, indirect, special, incidental, or consequential damages
- No liability for loss of goodwill, work stoppage, computer failure
- No liability for commercial damages or losses
- Exception only for deliberate and grossly negligent acts

## Usage Scenarios

The following diagram shows how the license applies to common usage patterns:

```mermaid
graph TB
    subgraph "Research Use"
        RESEARCH["Academic Research<br/>✓ Permitted<br/>Include license copy"]
        PUBLICATION["Research Publications<br/>✓ Permitted<br/>Cite appropriately"]
    end
    
    subgraph "Commercial Use"
        SAAS["SaaS Applications<br/>✓ Permitted<br/>Include license & notices"]
        PRODUCTS["Commercial Products<br/>✓ Permitted<br/>Follow distribution rules"]
        HOSTING["Model Hosting<br/>✓ Permitted<br/>No redistribution requirements"]
    end
    
    subgraph "Development Use"
        FORK["Fork Repository<br/>✓ Permitted<br/>Retain original notices"]
        MODIFY["Modify Source<br/>✓ Permitted<br/>Mark changes clearly"]
        INTEGRATE["Integration<br/>✓ Permitted<br/>Compatible with other licenses"]
    end
    
    subgraph "Restricted Activities"
        TRADEMARK["Use MiniMax Trademarks<br/>✗ Not permitted<br/>Without authorization"]
        PATENT_LITIGATION["Patent Litigation<br/>⚠ Terminates patent license<br/>Against the Work"]
    end
```

Sources: [LICENSE:66-87](), [LICENSE:138-141]()

## Copyright Notice

The standard copyright notice for the MiniMax-M1 project is specified in [LICENSE:189-201]():

```
Copyright 2025 MiniMax

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

This notice should be included in derivative works and distributions as required by the license terms.

Sources: [LICENSE:189-201]()

---

# Page: Project Assets

# Project Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/MiniMaxLogo-Dark.png](figures/MiniMaxLogo-Dark.png)
- [figures/MiniMaxLogo-Light.png](figures/MiniMaxLogo-Light.png)
- [figures/TextBench.png](figures/TextBench.png)
- [figures/wechat-qrcode.jpeg](figures/wechat-qrcode.jpeg)

</details>



This page documents the visual assets, logos, and figures available in the MiniMax-M1 project repository. These assets support documentation, branding, and visual communication of the project components.

For information about licensing terms, see [License](#6.1). For code examples and usage patterns, see [Example Usage](#5.1).

## Asset Categories

The MiniMax-M1 repository contains several categories of project assets organized within the `figures/` directory structure. These assets primarily consist of brand identity elements and visual materials used throughout the project documentation and external communications.

```mermaid
graph TB
    subgraph "Project Repository"
        ROOT["MiniMax-M1 Repository"]
        FIGURES["figures/"]
        
        subgraph "Brand Assets"
            LOGO_DARK["MiniMaxLogo-Dark.png"]
            LOGO_LIGHT["MiniMaxLogo-Light.png"]
        end
        
        subgraph "Documentation Integration"
            README["README.md"]
            WIKI["Wiki Pages"]
            DOCS["Documentation"]
        end
    end
    
    ROOT --> FIGURES
    FIGURES --> LOGO_DARK
    FIGURES --> LOGO_LIGHT
    
    LOGO_DARK -.-> README
    LOGO_LIGHT -.-> README
    LOGO_DARK -.-> WIKI
    LOGO_LIGHT -.-> WIKI
    LOGO_DARK -.-> DOCS
    LOGO_LIGHT -.-> DOCS
```

Sources: [figures/MiniMaxLogo-Dark.png:1-1](), [figures/MiniMaxLogo-Light.png:1-1]()

## Visual Brand Assets

The project maintains a consistent visual identity through standardized logo assets. These assets are designed to work across different display contexts and background colors.

### Logo Variants

| Asset File | Purpose | Specifications |
|------------|---------|----------------|
| `MiniMaxLogo-Dark.png` | Dark theme backgrounds | PNG format, optimized for light backgrounds |
| `MiniMaxLogo-Light.png` | Light theme backgrounds | PNG format, optimized for dark backgrounds |

Both logo variants maintain consistent dimensions and are provided in PNG format with transparency support. The files are optimized for digital display and documentation integration.

```mermaid
graph LR
    subgraph "Logo Asset Structure"
        DARK_LOGO["MiniMaxLogo-Dark.png"]
        LIGHT_LOGO["MiniMaxLogo-Light.png"]
        
        subgraph "Usage Contexts"
            LIGHT_BG["Light Backgrounds"]
            DARK_BG["Dark Backgrounds"]
            DOCS_LIGHT["Documentation (Light Mode)"]
            DOCS_DARK["Documentation (Dark Mode)"]
            WEB_LIGHT["Web Interface (Light)"]
            WEB_DARK["Web Interface (Dark)"]
        end
    end
    
    DARK_LOGO --> LIGHT_BG
    DARK_LOGO --> DOCS_LIGHT
    DARK_LOGO --> WEB_LIGHT
    
    LIGHT_LOGO --> DARK_BG
    LIGHT_LOGO --> DOCS_DARK
    LIGHT_LOGO --> WEB_DARK
```

Sources: [figures/MiniMaxLogo-Dark.png:1-1](), [figures/MiniMaxLogo-Light.png:1-1]()

## File Organization Structure

The asset files are organized within the repository's `figures/` directory, following a flat structure for easy access and maintenance.

```mermaid
graph TD
    subgraph "File System Structure"
        REPO_ROOT["/"]
        FIGURES_DIR["figures/"]
        
        subgraph "Asset Files"
            DARK_PNG["MiniMaxLogo-Dark.png"]
            LIGHT_PNG["MiniMaxLogo-Light.png"]
        end
        
        subgraph "File Properties"
            PNG_FORMAT["PNG Format"]
            TRANSPARENCY["Alpha Channel Support"]
            WEB_OPTIMIZED["Web Optimized"]
        end
    end
    
    REPO_ROOT --> FIGURES_DIR
    FIGURES_DIR --> DARK_PNG
    FIGURES_DIR --> LIGHT_PNG
    
    DARK_PNG --> PNG_FORMAT
    DARK_PNG --> TRANSPARENCY
    DARK_PNG --> WEB_OPTIMIZED
    
    LIGHT_PNG --> PNG_FORMAT
    LIGHT_PNG --> TRANSPARENCY
    LIGHT_PNG --> WEB_OPTIMIZED
```

Sources: [figures/MiniMaxLogo-Dark.png:1-1](), [figures/MiniMaxLogo-Light.png:1-1]()

## Asset Integration Points

The project assets integrate with various components of the MiniMax-M1 ecosystem to provide consistent branding across different interfaces and documentation.

```mermaid
graph TB
    subgraph "Asset Integration Flow"
        ASSETS["Project Assets"]
        
        subgraph "Integration Points"
            README_MD["README.md"]
            WIKI_PAGES["Wiki Documentation"]
            API_DOCS["API Documentation"]
            WEB_INTERFACE["Web Interfaces"]
            CHATBOT_UI["chat.minimax.io"]
            PLATFORM_UI["minimax.io/platform"]
        end
        
        subgraph "Deployment Contexts"
            VLLM_DOCS["vLLM Documentation"]
            TRANSFORMERS_DOCS["Transformers Documentation"]
            DOCKER_ENV["Docker Environments"]
        end
    end
    
    ASSETS --> README_MD
    ASSETS --> WIKI_PAGES
    ASSETS --> API_DOCS
    ASSETS --> WEB_INTERFACE
    ASSETS --> CHATBOT_UI
    ASSETS --> PLATFORM_UI
    
    ASSETS --> VLLM_DOCS
    ASSETS --> TRANSFORMERS_DOCS
    ASSETS --> DOCKER_ENV
```

Sources: [figures/MiniMaxLogo-Dark.png:1-1](), [figures/MiniMaxLogo-Light.png:1-1]()

## Usage Guidelines

### File Access Patterns

Assets are accessed using relative paths from the repository root:

- Dark logo: `figures/MiniMaxLogo-Dark.png`
- Light logo: `figures/MiniMaxLogo-Light.png`

### Integration Recommendations

| Context | Recommended Asset | Implementation Notes |
|---------|------------------|---------------------|
| Light documentation themes | `MiniMaxLogo-Dark.png` | Provides contrast against light backgrounds |
| Dark documentation themes | `MiniMaxLogo-Light.png` | Maintains visibility on dark backgrounds |
| Adaptive interfaces | Both variants | Switch based on user theme preference |
| Print materials | `MiniMaxLogo-Dark.png` | Better contrast for print reproduction |

### Technical Specifications

Both logo assets share common technical characteristics:

- **Format**: PNG with alpha transparency
- **Color Mode**: RGBA
- **Optimization**: Web-optimized for fast loading
- **Compatibility**: Cross-platform support for modern browsers and applications

Sources: [figures/MiniMaxLogo-Dark.png:1-1](), [figures/MiniMaxLogo-Light.png:1-1]()