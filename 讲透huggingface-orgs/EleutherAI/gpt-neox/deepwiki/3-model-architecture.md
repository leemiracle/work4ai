<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/gpt-neox · page 3 Model Architecture · fetched 2026-11-18 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/llama/13B.yml](configs/llama/13B.yml)
- [configs/llama/30B.yml](configs/llama/30B.yml)
- [configs/llama/65B.yml](configs/llama/65B.yml)
- [configs/llama/7B.yml](configs/llama/7B.yml)
- [configs/llama/train_config.yml](configs/llama/train_config.yml)
- [configs/llama2/13B.yml](configs/llama2/13B.yml)
- [configs/llama2/70B.yml](configs/llama2/70B.yml)
- [configs/llama2/7B.yml](configs/llama2/7B.yml)
- [megatron/model/__init__.py](megatron/model/__init__.py)
- [megatron/model/activations.py](megatron/model/activations.py)
- [megatron/model/gmlp.py](megatron/model/gmlp.py)
- [megatron/model/gpt2_model.py](megatron/model/gpt2_model.py)
- [megatron/model/transformer.py](megatron/model/transformer.py)
- [megatron/model/utils.py](megatron/model/utils.py)
- [megatron/mpu/__init__.py](megatron/mpu/__init__.py)
- [megatron/mpu/layers.py](megatron/mpu/layers.py)

</details>



This document provides a detailed overview of the model architecture used in GPT-NeoX. It covers the core transformer design, component implementations, and architectural variations supported by the framework. For information about configuring the model, see [Configuration System](#2), and for details on parallelism strategies, see [Parallelism and Distributed Training](#5).

## High-Level Architecture Overview

GPT-NeoX implements a transformer-based language model architecture inspired by the GPT family of models. The architecture is designed to be flexible, supporting various model sizes, attention mechanisms, and architectural variants while being optimized for distributed training across multiple GPUs.

```mermaid
graph TD
    subgraph "GPT-NeoX Model Architecture"
        Input["Input Tokens"] --> Embed["Embedding Layer"]
        Embed --> TransStack["Transformer Layer Stack"]
        TransStack --> FinalNorm["Final LayerNorm"]
        FinalNorm --> Output["Output Layer"]
        Output --> Logits["Output Logits"]
        
        subgraph "Transformer Layer Stack Details"
            Layer1["Transformer Layer 1"]
            Layer2["Transformer Layer 2"]
            LayerN["Transformer Layer N"]
            
            Layer1 --> Layer2
            Layer2 --> |"..."| LayerN
        end
    end
```

Sources:
- [megatron/model/gpt2_model.py:96-414]()
- [megatron/model/transformer.py:962-984]()

## Main Model Class

The main model class is `GPT2ModelPipe`, which inherits from DeepSpeed's `PipelineModule` to support pipeline parallelism. This class constructs the model as a sequence of layers and manages the flow of data through the model during training and inference.

```mermaid
flowchart TD
    subgraph "GPT2ModelPipe Construction"
        Init["__init__()"] --> InitSpecs["init_specs()"]
        InitSpecs --> CreateEmbed["Create Embedding Layer"]
        CreateEmbed --> CreateTransformers["Create Transformer Layers"]
        CreateTransformers --> CreateNorm["Create Final Norm"]
        CreateNorm --> CreateOutput["Create Output Layer"]
    end

    subgraph "Layer Types"
        TransformerLayer["ParallelTransformerLayerPipe"]
        GMLPBlock["GMLPBlock"]
        RWKVLayer["RWKVResidualLayerPipe"]
        MambaLayer["ParallelMambaResidualLayerPipe"]
    end
    
    CreateTransformers --> TransformerLayer
    CreateTransformers --> GMLPBlock
    CreateTransformers --> RWKVLayer
    CreateTransformers --> MambaLayer
```

The `GPT2ModelPipe` class:
- Creates layer specifications for the model components
- Supports multiple layer types (transformer, GMLP, RWKV, Mamba)
- Manages weight tying between embedding and output layers
- Provides methods for switching between training and inference modes

Sources:
- [megatron/model/gpt2_model.py:96-183]()
- [megatron/model/gpt2_model.py:183-344]()
- [megatron/model/gpt2_model.py:345-380]()

## Transformer Layer Implementation

The core building block of the model is the `ParallelTransformerLayer` class, which implements a single transformer layer with support for model parallelism.

```mermaid
graph TD
    subgraph "ParallelTransformerLayer"
        Input["Layer Input"] --> InputNorm["Input LayerNorm"]
        InputNorm --> Attention["Self-Attention"]
        Attention --> |"output, bias"| BiasDropout1["Bias Dropout Add"]
        Input --> |"residual connection"| BiasDropout1
        BiasDropout1 --> MLPNorm["MLP LayerNorm"]
        MLPNorm --> MLP["MLP Block"]
        MLP --> |"output, bias"| BiasDropout2["Bias Dropout Add"]
        BiasDropout1 --> |"residual connection"| BiasDropout2
        BiasDropout2 --> Output["Layer Output"]
    end
```

Key components of the transformer layer:
- Input layer normalization (RMSNorm, LayerNorm)
- Self-attention mechanism with bias dropout
- MLP (feed-forward network) with bias dropout
- Residual connections around both attention and MLP blocks

The layer supports various features:
- Activation checkpointing for memory efficiency
- Different normalization types (LayerNorm, RMSNorm)
- Optional bias in different components
- Pre-layer normalization architecture
- Support for caching key/value states during inference

Sources:
- [megatron/model/transformer.py:962-1096]()
- [megatron/model/norms.py]() (not shown in file list but referenced)

## Self-Attention Implementation

The self-attention mechanism is implemented in the `ParallelSelfAttention` class, which supports various attention types and optimizations.

```mermaid
flowchart TD
    subgraph "ParallelSelfAttention Forward Flow"
        Input["Hidden States"] --> QKV["Query Key Value Projection"]
        QKV --> |"split"| Q["Query Layer"]
        QKV --> |"split"| K["Key Layer"]
        QKV --> |"split"| V["Value Layer"]

        Q --> |"optional"| QKNorm["QK LayerNorm"]
        K --> |"optional"| QKNorm
        
        Q --> |"optional"| RoPE["Rotary Positional Encoding"]
        K --> |"optional"| RoPE
        
        subgraph "Attention Computation"
            direction TB
            Q2["Query"] --> |"matrix multiply"| AS["Attention Scores"]
            K2["Key"] --> |"matrix multiply"| AS
            AS --> |"+ optional alibi"| AM["Apply Attention Mask"]
            AM --> |"softmax"| AW["Attention Weights"]
            AW --> |"dropout"| AWD["Attention Weights with Dropout"]
            AWD --> |"matrix multiply"| C["Context Layer"]
            V2["Value"] --> C
        end
        
        C --> OutputProj["Output Projection"]
        OutputProj --> Output["Output, Bias"]
    end
```

The self-attention implementation includes:
- Support for various attention types:
  - Standard attention with optimized kernels
  - Flash Attention for performance
  - Sparse attention patterns (fixed, variable, local, BigBird, BSLongformer)
- Support for different positional embedding schemes:
  - Rotary Position Embeddings (RoPE)
  - ALiBi (Attention with Linear Biases)
  - Relative positional encoding
- Grouped-Query Attention (GQA) implementation for efficient inference
- Key-value caching for faster generation
- Optimized implementations with fused kernels

Sources:
- [megatron/model/transformer.py:322-959]()
- [megatron/model/positional_embeddings.py]() (not shown in file list but referenced)
- [megatron/model/utils.py:261-361]()

## MLP Implementation

The feed-forward network is implemented in the `ParallelMLP` class, which supports various activation functions and model parallel training.

```mermaid
graph TD
    subgraph "ParallelMLP"
        Input["Hidden States"] --> Linear1["ColumnParallelLinear"]
        Linear1 --> |"output, bias"| Activation["Activation Function"]
        Activation --> Linear2["RowParallelLinear"]
        Linear2 --> Output["Output, Bias"]
    end
```

Key components of the MLP:
- First linear layer (expands dimension)
- Activation function
- Second linear layer (contracts dimension)
- Support for various activation functions:
  - GELU (with optional bias fusion)
  - SwiGLU
  - Gated variants (GeGLU, ReGLU)
- Support for model parallelism through specialized parallel linear layers

The MLP size is typically 4x the hidden size, though this can be configured through `intermediate_size` or `expansion_factor` parameters.

Sources:
- [megatron/model/transformer.py:90-187]()
- [megatron/model/activations.py:27-67]()

## Parallel Linear Layers

GPT-NeoX uses specialized parallel linear layers to distribute model parameters across multiple GPUs. These are fundamental to enabling model parallelism.

```mermaid
graph LR
    subgraph "Parallel Linear Layers"
        CPL["ColumnParallelLinear"]
        RPL["RowParallelLinear"]
    end
    
    subgraph "ColumnParallelLinear"
        CInput["Input [s, b, h]"] --> CSplit["Split Output Dimension"]
        CSplit --> CCompute["Compute on Each GPU"]
        CCompute --> COut["Output [s, b, h/p]"]
    end
    
    subgraph "RowParallelLinear"
        RInput["Input [s, b, h/p]"] --> RCompute["Compute on Each GPU"]
        RCompute --> RAll["All-Reduce across GPUs"]
        RAll --> ROut["Output [s, b, h]"]
    end
```

These specialized layers enable tensor parallelism:
- `ColumnParallelLinear`: Splits the output dimension across GPUs
- `RowParallelLinear`: Splits the input dimension across GPUs
- Each performs a portion of the computation and handles the necessary communication

Sources:
- [megatron/mpu/layers.py:383-589]() (ColumnParallelLinear)
- [megatron/mpu/layers.py:591-879]() (RowParallelLinear)
- [megatron/model/utils.py:415-429]()

## Positional Embedding Schemes

GPT-NeoX supports multiple positional embedding schemes to provide the model with position information.

```mermaid
graph TD
    subgraph "Positional Embedding Options"
        RoPE["Rotary Position Embedding (RoPE)"]
        ALiBi["Attention with Linear Biases (ALiBi)"]
        RPE["Relative Position Encoding (RPE)"]
    end
    
    RoPE --> |"applies to"| QueryKey["Query and Key Vectors"]
    ALiBi --> |"adds bias to"| AttScores["Attention Scores Matrix"]
    RPE --> |"adds bias to"| AttScores
```

### Rotary Position Embeddings (RoPE)
- Rotates query and key vectors based on their positions
- Enables the model to have relative positional awareness
- Can be applied to all or a fraction of the hidden dimensions (controlled by `rotary_pct`)
- Base frequency can be controlled via `rotary_emb_base`

### ALiBi
- Adds a learned bias to attention scores based on the distance between tokens
- Bias decreases linearly with distance
- Enables better extrapolation to longer sequences than seen during training

### Relative Position Encoding (RPE)
- Uses a learned bias for each relative position
- Applied to attention scores

Sources:
- [megatron/model/transformer.py:428-457]() (RoPE configuration)
- [megatron/model/transformer.py:580-586]() (ALiBi application)
- [megatron/model/positional_embeddings.py]() (not shown in file list but referenced)
- [megatron/mpu/layers.py:215-321]() (ParallelRelativePositionBias)

## Alternative Architecture Blocks

GPT-NeoX supports alternative architecture blocks that can replace the standard transformer layers in certain positions.

```mermaid
graph TD
    subgraph "Alternative Architecture Blocks"
        GMLP["GMLP Block"]
        RWKV["RWKV Residual Layer"]
        Mamba["Mamba Residual Layer"]
    end
    
    subgraph "GMLP Architecture"
        GInput["Input"] --> GNorm["LayerNorm"]
        GNorm --> GLinear["Linear Projection"]
        GLinear --> GActivation["Activation"]
        GActivation --> GSGU["Spatial Gating Unit"]
        GSGU --> GOutput["Output"]
    end
```

### GMLP Block
- Gated MLP architecture that replaces attention with a gating mechanism
- Uses a Spatial Gating Unit (SGU) for token interaction
- Can optionally include a small attention component (aMLP variant)

### RWKV Block
- Receptance Weighted Key Value architecture
- Linear attention alternative with recurrent formulation
- Enables efficient training and inference

### Mamba Block
- State space model architecture
- Selective state space model with fast inference
- Alternative to attention that scales linearly with sequence length

These blocks can be specified in the `attention_config` parameter to replace standard transformer layers at specific positions.

Sources:
- [megatron/model/gpt2_model.py:243-287]() (Alternative layer specifications)
- [megatron/model/gmlp.py:28-141]() (GMLP implementation)

## Model Configuration Examples

GPT-NeoX includes configuration files for various model sizes and architectures. Here are examples of key configurations:

### LLaMA Architecture

The LLaMA architecture uses:
- RMSNorm instead of LayerNorm
- SwiGLU activation functions
- Rotary position embeddings
- No bias terms in attention and norm layers

```
# LLaMA 7B Configuration Example
{
  "num_layers": 32,
  "hidden_size": 4096,
  "intermediate_size": 32768,
  "num_attention_heads": 32,
  "pos_emb": "rotary",
  "rotary_pct": 1,
  "norm": "rmsnorm",
  "activation": "swiglu",
  "use_bias_in_norms": false,
  "use_bias_in_attn_linear": false
}
```

### LLaMA 2 Architecture

LLaMA 2 builds on LLaMA with:
- Grouped-Query Attention (GQA) for efficiency
- Longer context lengths (up to 4096 tokens)
- Flash Attention for performance

```
# LLaMA 2 70B Configuration Example
{
  "num_layers": 80,
  "hidden_size": 8192,
  "intermediate_size": 86016,
  "num_attention_heads": 64,
  "num_kv_heads": 8,
  "seq_length": 4096,
  "pos_emb": "rotary",
  "attention_config": [[["flash"], 80]]
}
```

Sources:
- [configs/llama/7B.yml:1-28]()
- [configs/llama2/70B.yml:1-31]()

## Model Initialization and Forward Pass

The model initialization process involves:
1. Creating the embedding layer
2. Building the transformer layers based on the configuration
3. Creating the final layernorm and output layer
4. Setting up pipeline stages for distributed training

During the forward pass:
1. Input tokens are processed by the embedding layer
2. Each transformer layer processes the tokens sequentially
3. The final layernorm is applied
4. The output layer projects to vocabulary logits

```mermaid
sequenceDiagram
    participant input as "Input Tokens"
    participant embed as "Embedding Layer"
    participant trans as "Transformer Layers"
    participant norm as "Final LayerNorm"
    participant output as "Output Layer"
    participant loss as "Loss Function"
    
    input->>embed: token_ids
    embed->>trans: hidden_states
    trans->>norm: hidden_states
    norm->>output: normalized_states
    output->>loss: logits
    
    note over trans: Cache key/values during inference
```

The model supports different modes:
- **Training mode**: Disables KV caching, enables parallel output for efficient loss computation
- **Inference mode**: Enables KV caching for faster generation, disables parallel output to gather logits

Sources:
- [megatron/model/gpt2_model.py:183-344]() (Layer initialization)
- [megatron/model/gpt2_model.py:351-373]() (Inference/training mode)

## Memory Optimizations

GPT-NeoX implements several memory optimizations to enable training of large models:

1. **Activation Checkpointing**: Saves memory by recomputing activations during the backward pass
2. **Mixed Precision Training**: Uses lower precision (FP16/BF16) for computation while maintaining FP32 for certain operations
3. **Model Parallelism**: Splits the model across multiple GPUs
4. **Bias Dropout Fusion**: Fuses bias addition and dropout operations for efficiency
5. **Fused Kernel Optimizations**: Uses optimized CUDA kernels for common operations

```mermaid
graph TD
    subgraph "Memory Optimization Techniques"
        AC["Activation Checkpointing"]
        MP["Model Parallelism"]
        FK["Fused Kernels"]
        BF["Bias Fusion"]
    end
    
    AC --> |"controls via"| CInterval["checkpoint_num_layers"]
    MP --> TD["Tensor Distribution"]
    FK --> FA["Flash Attention"]
    FK --> |"includes"| FRoPE["Fused RoPE"]
    FK --> |"includes"| FBD["Fused Bias Dropout"]
```

Sources:
- [megatron/model/transformer.py:45-49]() (Fused operations)
- [megatron/model/transformer.py:1047-1096]() (Bias dropout fusion)
- [megatron/model/fused_rope.py]() (not shown in file list but referenced)

---

