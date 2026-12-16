# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Gemma PyTorch repository, a comprehensive implementation of the Gemma family of large language models. The repository includes model architectures, inference scripts, and deployment configurations for running Gemma models on various hardware platforms.

## What is Gemma?

Gemma is a family of lightweight, state-of-the-art open models built from research and technology used to create Google Gemini models. The implementation includes both text-only and multimodal decoder-only large language models, with open weights, pre-trained variants, and instruction-tuned variants.

The repository supports multiple versions and sizes of Gemma models:

- **Gemma 3**: 
  - Text-only: 1B
  - Multimodal: 4B, 12B, 27B_v3
- **Gemma 2**: 
  - Text-only: 2B-v2, 9B, 27B
- **Gemma 1**: 
  - Text-only: 2B, 7B

```mermaid
graph TD
    subgraph "Gemma Model Family"
        Gemma1["Gemma 1\n2B, 7B"]
        Gemma2["Gemma 2\n2B-v2, 9B, 27B"]
        Gemma3Text["Gemma 3 Text\n1B"]
        Gemma3MM["Gemma 3 Multimodal\n4B, 12B, 27B_v3"]
    end
    
    subgraph "Repository Features"
        PyTorch["PyTorch Implementation"]
        XLA["PyTorch/XLA Support"]
        MM["Multimodal Capabilities"]
        Hardware["Multi-hardware Support\nCPU, GPU, TPU"]
    end
    
    Gemma1 --> PyTorch
    Gemma2 --> PyTorch
    Gemma3Text --> PyTorch
    Gemma3MM --> PyTorch
    Gemma3MM --> MM
    
    PyTorch --> Hardware
    XLA --> Hardware
```

Sources: [README.md:1-46]()

## System Architecture

The Gemma PyTorch implementation is organized into several core components that work together to provide a complete system for model inference:

```mermaid
graph TD
    subgraph "Core Components"
        Config["GemmaConfig\n(config.py)"]
        Model["GemmaForCausalLM\n(model.py)"]
        ModelXLA["GemmaForCausalLM XLA\n(model_xla.py)"]
        Tokenizer["Tokenizer\n(tokenizer.py)"]
    end
    
    subgraph "Runtime Scripts"
        RunScript["run.py\n(PyTorch)"]
        RunXLA["run_xla.py\n(PyTorch/XLA)"]
        RunMultimodal["run_multimodal.py"]
    end
    
    subgraph "Deployment"
        DockerCPUGPU["Dockerfile\n(CPU/GPU)"]
        DockerXLA["xla.Dockerfile\n(TPU)"]
        DockerXLAGPU["xla_gpu.Dockerfile\n(XLA on GPU)"]
    end
    
    Config --> Model
    Config --> ModelXLA
    Tokenizer --> Model
    Tokenizer --> ModelXLA
    
    Model --> RunScript
    ModelXLA --> RunXLA
    Model --> RunMultimodal
    
    RunScript -.-> DockerCPUGPU
    RunXLA -.-> DockerXLA
    RunXLA -.-> DockerXLAGPU
    RunMultimodal -.-> DockerCPUGPU
```

Sources: [README.md:9-10]()

The system provides both standard PyTorch implementations and optimized PyTorch/XLA implementations for different hardware targets:

- Standard PyTorch implementation for CPU and GPU inference
- PyTorch/XLA implementation for TPU and optimized GPU inference
- Multimodal capability for processing both text and images (Gemma 3)

For a detailed explanation of the model architecture, see [Model Architecture](#2).

## Multimodal Capabilities

The Gemma 3 multimodal variants can process both text and image inputs, enabling tasks such as image captioning, visual question answering, and reasoning about visual content.

```mermaid
graph TD
    subgraph "Multimodal Pipeline"
        TextInput["Text Input"]
        ImageInput["Image Input"]
        Preprocessor["gemma3_preprocessor.py"]
        SiglipVision["SiglipVisionModel"]
        GemmaModel["GemmaModel"]
        Output["Generated Text"]
    end
    
    TextInput --> Preprocessor
    ImageInput --> Preprocessor
    Preprocessor --> |"tokenized text"| GemmaModel
    Preprocessor --> |"image data"| SiglipVision
    SiglipVision --> |"image embeddings"| GemmaModel
    GemmaModel --> Output
```

Sources: [README.md:77-87](), [README.md:91-103]()

For more details on the multimodal capabilities, see [Multimodal Capabilities](#3).

## Deployment Options

The repository provides several deployment options to run Gemma models on different hardware platforms:

| Hardware | Docker Image | Runtime Script |
|----------|--------------|---------------|
| CPU | Dockerfile | run.py / run_xla.py / run_multimodal.py |
| GPU | Dockerfile | run.py / run_multimodal.py |
| GPU with XLA | xla_gpu.Dockerfile | run_xla.py |
| TPU | xla.Dockerfile | run_xla.py |

The deployment process typically involves:
1. Building the appropriate Docker image
2. Running inference with the corresponding script
3. Passing the appropriate model checkpoint path and variant

For detailed deployment instructions, see [Deployment](#5).

Sources: [README.md:59-170]()

## Inference Workflow

The typical inference workflow with Gemma models follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.py/run_xla.py/run_multimodal.py"
    participant GemmaModel as "GemmaForCausalLM"
    participant Tokenizer
    
    User->>RunScript: Execute with arguments<br>(variant, checkpoint, device)
    RunScript->>GemmaModel: Initialize model
    RunScript->>GemmaModel: Load weights
    RunScript->>Tokenizer: Initialize tokenizer
    
    User->>RunScript: Provide input prompt<br>(+ image for multimodal)
    RunScript->>Tokenizer: Tokenize input
    RunScript->>GemmaModel: Forward pass with tokens
    
    loop Generation Process
        GemmaModel->>GemmaModel: Generate next token
        GemmaModel->>RunScript: Return token
        RunScript->>RunScript: Add to sequence
    end
    
    RunScript->>Tokenizer: Decode output tokens
    RunScript->>User: Return generated text
```

Sources: [README.md:84-87](), [README.md:98-103](), [README.md:133-137](), [README.md:148-153](), [README.md:166-170]()

For more detailed information on running inference, see [Usage & Inference](#4).

## Additional Resources

The repository includes several advanced features and optimizations:

- **Model Parallelism**: For running large models across multiple devices
- **Quantization**: Support for int8 quantized models with the `--quant` flag
- **Tokenizer Customization**: Including 99 unused tokens reserved for fine-tuning

For more information about these advanced features, refer to the specific wiki pages:
- [Model Parallelism](#2.4)
- [XLA Inference](#4.2)
- [Tokenization](#2.5)

Sources: [README.md:172-182]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/config.py](gemma/config.py)
- [gemma/model.py](gemma/model.py)
- [gemma/model_xla.py](gemma/model_xla.py)

</details>



This document provides a technical overview of the Gemma model architecture and its variants. It explains the core components, architectural differences between model generations, and how different model sizes are structured. For information about multimodal capabilities, see [Multimodal Capabilities](#3), and for implementation details of model parallelism, see [Model Parallelism](#2.4).

## High-Level Architecture Overview

Gemma is a decoder-only transformer language model that follows a similar architecture to other modern LLMs. The model processes token IDs through an embedding layer, passes the embeddings through a series of transformer decoder layers, and finally projects the output representations to the vocabulary space for next-token prediction.

```mermaid
flowchart TD
    subgraph "GemmaForCausalLM"
        InputTokens[/"Input Token IDs"/]
        Embedder["Embedder\n(Embedding Layer)"]
        TransformerStack["GemmaModel\n(Stack of Decoder Layers)"]
        Sampler["Sampler\n(Output Distribution)"]
        OutputTokens[/"Output Token IDs"/]
        
        InputTokens --> Embedder
        Embedder --> TransformerStack
        TransformerStack --> Sampler
        Sampler --> OutputTokens
    end
    
    subgraph "Decoder Layer (GEMMA_1)" 
        Self_Attn1["GemmaAttention"]
        MLP1["GemmaMLP"]
        LN1["RMSNorm\n(input_layernorm)"]
        LN2["RMSNorm\n(post_attention_layernorm)"]
        
        LN1 --> Self_Attn1
        Self_Attn1 ---> Add1["+"]
        Add1 --> LN2
        LN2 --> MLP1
        MLP1 ---> Add2["+"]
    end
    
    subgraph "Decoder Layer (GEMMA_2/3)"
        Self_Attn2["GemmaAttention\n(Global or Local)"]
        MLP2["GemmaMLP"]
        LN3["RMSNorm\n(input_layernorm)"]
        LN4["RMSNorm\n(post_attention_layernorm)"]
        LN5["RMSNorm\n(pre_feedforward_layernorm)"]
        LN6["RMSNorm\n(post_feedforward_layernorm)"]
        
        LN3 --> Self_Attn2
        Self_Attn2 --> LN4
        LN4 ----> Add3["+"]
        Add3 --> |"Optional"| LN5
        LN5 ---> MLP2
        MLP2 --> |"Optional"| LN6
        LN6 ----> Add4["+"]
    end
    
    TransformerStack -.-> |"GEMMA_1"| Self_Attn1
    TransformerStack -.-> |"GEMMA_2/3"| Self_Attn2
```

Sources: [gemma/model.py:509-736](), [gemma/model.py:461-506](), [gemma/model.py:342-390](), [gemma/model.py:394-457]()

## Core Components

### Embedding Layer

The embedding layer converts input token IDs to dense vector representations. Gemma normalizes these embeddings by dividing by the square root of the hidden size.

```python
hidden_states = self.embedder(input_token_ids)
normalizer = torch.tensor(self.config.hidden_size**0.5, dtype=hidden_states.dtype)
hidden_states = hidden_states * normalizer
```

Sources: [gemma/model.py:142-163](), [gemma/model.py:593-598]()

### Attention Mechanism

Gemma's attention mechanism follows the standard multi-head attention pattern with several optimizations:

1. **Rotary Position Embeddings (RoPE)**: Applied to queries and keys to encode positional information
2. **KV Caching**: Maintains previously computed key and value tensors to speed up autoregressive generation
3. **Key-Value Grouping**: Supports grouped-query attention where multiple query heads can share a single key-value head
4. **Softcapping**: Optional attention logit clamping through a tanh function to stabilize training

The model supports two types of attention:
- **Global Attention**: Standard attention that attends to all tokens in the context
- **Local Sliding Window Attention**: Attention mechanism that only attends to nearby tokens within a sliding window

```mermaid
flowchart TD
    subgraph "GemmaAttention"
        Input["Hidden States"]
        QKV["QKV Projection"]
        RoPE["Rotary Position Embedding"]
        MatMul["Matrix Multiplication\nQ × K^T"]
        Scale["Scaling × 1/√(head_dim)"]
        Softcap["Optional Softcapping"]
        Softmax["Softmax"]
        AttentionOutput["Attention Output"]
        OutputProj["Output Projection"]
        
        Input --> QKV
        QKV --> Split["Split into Q, K, V"]
        Split --> |"Q"| RoPE
        Split --> |"K"| RoPE
        Split --> |"V"| V["Value Tensor"]
        
        RoPE --> |"Q"| Scale
        RoPE --> |"K"| K["Key Tensor"]
        
        Scale --> MatMul
        K --> MatMul
        
        MatMul --> Mask["Apply attention mask"]
        Mask --> Softcap
        Softcap --> Softmax
        
        Softmax --> WeightedSum["Weighted Sum"]
        V --> WeightedSum
        
        WeightedSum --> AttentionOutput
        AttentionOutput --> OutputProj
    end
    
    subgraph "KV Cache Management"
        KVCache["KV Cache\n(k_cache, v_cache)"]
        KVWrite["Write new KV values"]
        InputPositions["Input positions tensor"]
        
        KVWrite --> KVCache
        InputPositions --> KVWrite
    end
    
    Split -.-> KVWrite
```

Sources: [gemma/model.py:215-338](), [gemma/model.py:103-113](), [gemma/model.py:91-101]()

### Feed-Forward Network (GemmaMLP)

The feed-forward network in Gemma follows the typical structure with SwiGLU activation:

1. Two parallel projections (gate and up)
2. GELU activation on the gate branch
3. Element-wise multiplication with the up branch
4. Projection back to the original dimension

```mermaid
flowchart LR
    Input["Hidden States"]
    
    Input --> GateProj["Gate Projection"]
    Input --> UpProj["Up Projection"]
    
    GateProj --> GELU["GELU Activation"]
    
    GELU --> Multiply["×"]
    UpProj --> Multiply
    
    Multiply --> DownProj["Down Projection"]
    DownProj --> Output["Output"]
```

Sources: [gemma/model.py:193-211]()

### Normalization Layer (RMSNorm)

Gemma uses RMSNorm for layer normalization, which normalizes by the root mean square of the inputs:

```python
def _norm(self, x):
    return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + self.eps)
```

Gemma can optionally add a unit offset to the weight parameter (1 + weight) versus just using the weight directly.

Sources: [gemma/model.py:166-190]()

### Sampling Module

The Sampler module handles the conversion of hidden states to output token probabilities and implements:

1. Projection to vocabulary logits using the embedding matrix (weight tying)
2. Optional temperature scaling
3. Top-p (nucleus) and top-k sampling
4. Multinomial sampling for generating diverse outputs

Sources: [gemma/model.py:28-88]()

## Architecture Variants

Gemma has three primary architecture variants, each with different internal structures and capabilities.

### GEMMA_1 Architecture

The original Gemma architecture follows a standard transformer decoder structure:

1. Pre-norm design with RMSNorm before attention and MLP blocks
2. Residual connections around each block
3. Global attention mechanism only

### GEMMA_2 Architecture

The second generation introduced several architectural changes:

1. Modified residual connections and normalization flow
2. Added additional pre-FFW and post-FFW layer normalizations
3. Introduced local sliding window attention
4. Added attention and logit softcapping
5. Alternating global and local attention layers for different depths

### GEMMA_3 Architecture

The third generation extends GEMMA_2 with:

1. Support for larger context lengths (up to 131,072 tokens)
2. Different rotary embedding wave lengths for local and global attention layers
3. Query-key normalization
4. Enhanced multimodal capabilities with support for vision inputs
5. A specific pattern of attention types through the network

```mermaid
flowchart TD
    subgraph "Comparison of Architecture Variants"
        GEMMA1[/"GEMMA_1 (7B, 2B)"/]
        GEMMA2[/"GEMMA_2 (2B-v2, 9B, 27B)"/]
        GEMMA3[/"GEMMA_3 (1B, 4B, 12B, 27B-v3)"/]
        
        GEMMA1 --> G1_Residual["Residual: Input + Attn\nInput + MLP"]
        GEMMA1 --> G1_Norm["Pre-Norm Only"]
        GEMMA1 --> G1_Attn["Global Attention Only"]
        
        GEMMA2 --> G2_Residual["Residual: Input + (Attn+Norm)\nInput + (MLP+Norm)"]
        GEMMA2 --> G2_Norm["Pre+Post Norm"]
        GEMMA2 --> G2_Attn["Alternating Global and\nLocal Sliding Window"]
        
        GEMMA3 --> G3_Residual["Same as GEMMA_2"]
        GEMMA3 --> G3_Norm["Additional QK Norm"]
        GEMMA3 --> G3_Attn["Pattern: 5× Local + 1× Global"]
        GEMMA3 --> G3_RoPE["Different RoPE Parameters\nfor Global/Local Layers"]
    end
```

Sources: [gemma/config.py:39-42](), [gemma/model.py:470-482](), [gemma/config.py:155-174](), [gemma/config.py:211-240](), [gemma/config.py:277-309]()

## Model Sizes and Configurations

Gemma provides configurations for multiple model sizes across all three architecture variants:

| Architecture | Model Size | Layers | Heads | KV Heads | Hidden Size | Intermediate Size | Attention Types |
|--------------|------------|--------|-------|----------|-------------|-------------------|-----------------|
| GEMMA_1      | 2B         | 18     | 8     | 1        | 2048        | 16384             | Global Only     |
| GEMMA_1      | 7B         | 28     | 16    | 16       | 3072        | 24576             | Global Only     |
| GEMMA_2      | 2B-v2      | 26     | 8     | 4        | 2304        | 9216              | Alternating G/L |
| GEMMA_2      | 9B         | 42     | 16    | 8        | 3584        | 14336             | Alternating G/L |
| GEMMA_2      | 27B        | 46     | 32    | 16       | 4608        | 36864             | Alternating G/L |
| GEMMA_3      | 1B         | 26     | 4     | 1        | 1152        | 6912              | 5L+1G Pattern   |
| GEMMA_3      | 4B         | 34     | 8     | 4        | 2560        | 10240             | 5L+1G Pattern   |
| GEMMA_3      | 12B        | 48     | 16    | 8        | 3840        | 15360             | 5L+1G Pattern   |
| GEMMA_3      | 27B-v3     | 62     | 32    | 16       | 5376        | 21504             | 5L+1G Pattern   |

The "5L+1G Pattern" refers to a repeating pattern of 5 Local Attention layers followed by 1 Global Attention layer.

Sources: [gemma/config.py:104-340]()

## Implementation Details

### Rotary Position Embeddings

Gemma implements Rotary Position Embeddings (RoPE) to encode positional information into the queries and keys:

```python
def precompute_freqs_cis(dim: int, end: int, theta: float = 10000.0):
    """Precomputes the frequency cis."""
    freqs = 1.0 / (theta**(torch.arange(0, dim, 2)[:(dim // 2)].float() / dim))
    t = torch.arange(end, device=freqs.device)
    freqs = torch.outer(t, freqs).float()
    freqs_cis = torch.polar(torch.ones_like(freqs), freqs)  # complex64
    return freqs_cis
```

Gemma 3 uses different RoPE wave lengths for global attention (1,000,000) and local attention (10,000), allowing it to better model both local and global dependencies.

Sources: [gemma/model.py:91-113](), [gemma/config.py:231-234](), [gemma/config.py:298-302]()

### Key-Value Caching

For efficient autoregressive generation, Gemma implements key-value caching:

```python
# Write new kv cache.
k_cache, v_cache = kv_cache
k_cache.index_copy_(1, kv_write_indices, xk)
v_cache.index_copy_(1, kv_write_indices, xv)
```

This allows reusing previously computed key and value tensors during text generation, significantly speeding up inference.

Sources: [gemma/model.py:295-297](), [gemma/model.py:645-652]()

## Model Initialization and Loading

The Gemma implementation supports loading pre-trained weights from either a single checkpoint file or from multiple sharded files:

```mermaid
flowchart TD
    GemmaForCausalLM["GemmaForCausalLM"]
    LoadWeights["load_weights(model_path)"]
    GemmaForCausalLM --> LoadWeights
    
    LoadWeights --> CheckPath{"Check if\nfile or dir"}
    CheckPath --> |"File"| LoadFile["Load .bin file"]
    CheckPath --> |"Directory"| LoadIndex["Load index.json"]
    
    LoadIndex --> IterateShards["Iterate through shard files"]
    IterateShards --> LoadShard["Load each shard"]
    LoadShard --> MergeWeights["Apply weights to model"]
    
    LoadFile --> MergeWeights
```

Sources: [gemma/model.py:737-755]()

## Relationship to XLA Model Implementation

The standard PyTorch implementation (`model.py`) and the XLA-optimized implementation (`model_xla.py`) share the same architectural design but differ in how linear layers and embeddings are implemented to support model parallelism:

```mermaid
graph TD
    subgraph "Standard Implementation (model.py)"
        LinearStd["Linear"]
        EmbeddingStd["Embedding"]
    end
    
    subgraph "XLA Implementation (model_xla.py)"
        LinearCol["ColumnParallelLinear"]
        LinearRow["RowParallelLinear"]
        EmbeddingPar["ParallelEmbedding"]
        
        Comm["Communication Primitives"]
        
        LinearCol --> Comm
        LinearRow --> Comm
        EmbeddingPar --> Comm
    end
    
    GemmaModel["GemmaModel"] -.-> StandardModel["GemmaForCausalLM\n(model.py)"]
    GemmaModel -.-> XLAModel["GemmaForCausalLM\n(model_xla.py)"]
    
    StandardModel --> LinearStd
    StandardModel --> EmbeddingStd
    
    XLAModel --> LinearCol
    XLAModel --> LinearRow
    XLAModel --> EmbeddingPar
```

For more detailed information about the XLA implementation and model parallelism, see [Model Parallelism](#2.4).

Sources: [gemma/model.py:116-163](), [gemma/model_xla.py:28-33](), [gemma/model_xla.py:170-213]()

---

# Page: Core Model

# Core Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/config.py](gemma/config.py)
- [gemma/model.py](gemma/model.py)

</details>



This page documents the standard PyTorch implementation of the Gemma model, providing details on the architecture, components, and generation process. The core model provides the foundation for inference capabilities without specialized optimizations. For XLA-optimized implementations, see [XLA Model](#2.2), and for model configuration details, see [Configuration System](#2.3).

## 1. Architecture Overview

The Gemma model follows a decoder-only transformer architecture optimized for generative tasks. The implementation supports multiple model variants (Gemma 1, Gemma 2, and Gemma 3) with different sizes (1B to 27B parameters) and architectural improvements.

```mermaid
graph TD
    subgraph "GemmaForCausalLM"
        Embedder["Embedder\n(Token Embedding)"]
        GemmaModel["GemmaModel\n(Transformer Stack)"]
        Sampler["Sampler\n(Token Generation)"]
        
        Embedder --> GemmaModel
        GemmaModel --> Sampler
    end
    
    subgraph "GemmaModel"
        DecoderLayers["Decoder Layers\n(Stack of N layers)"]
        FinalNorm["RMSNorm\n(Final Layer Norm)"]
        
        DecoderLayers --> FinalNorm
    end
    
    subgraph "DecoderLayer"
        Attention["GemmaAttention"]
        MLP["GemmaMLP"]
        LayerNorm1["RMSNorm"]
        LayerNorm2["RMSNorm"]
        OptionalNorms["Optional Pre/Post FFW Norms\n(for Gemma 2/3)"]
        
        LayerNorm1 --> Attention
        Attention --> LayerNorm2
        LayerNorm2 --> MLP
        MLP --> OptionalNorms
    end
    
    GemmaModel --> DecoderLayers
```

Sources: [gemma/model.py:509-621](), [gemma/model.py:461-506](), [gemma/model.py:342-390](), [gemma/model.py:394-458]()

## 2. Main Components

### 2.1 GemmaForCausalLM

The `GemmaForCausalLM` class is the main entry point for using the Gemma model. It encapsulates:

1. Token embedding layer
2. The core transformer model
3. Rotary position embeddings 
4. Tokenizer integration
5. Generation logic

This class handles model initialization, weight loading, and provides the primary inference API including the user-facing `generate()` method.

```mermaid
classDiagram
    class GemmaForCausalLM {
        +config: GemmaConfig
        +tokenizer: Tokenizer
        +embedder: Embedding
        +model: GemmaModel
        +sampler: Sampler
        +freqs_cis: Tensor
        +forward()
        +generate()
        +load_weights()
    }
    
    GemmaForCausalLM --> GemmaModel: contains
    GemmaForCausalLM --> Embedding: contains
    GemmaForCausalLM --> Sampler: contains
```

Sources: [gemma/model.py:509-756]()

### 2.2 GemmaModel

The `GemmaModel` class implements the core transformer architecture consisting of:

1. A stack of decoder layers (either `GemmaDecoderLayer` or `Gemma2DecoderLayer` depending on architecture)
2. A final RMSNorm layer

This class is architecture-aware and instantiates the appropriate decoder layer type based on the provided configuration.

```python
# Key attributes and methods of GemmaModel
layers: nn.ModuleList  # Stack of decoder layers
norm: RMSNorm          # Final layer normalization
forward()              # Processes input through all layers
```

Sources: [gemma/model.py:461-506]()

### 2.3 Decoder Layers

The implementation supports two types of decoder layers:

1. `GemmaDecoderLayer` - Used for Gemma 1 architecture
2. `Gemma2DecoderLayer` - Used for Gemma 2 and Gemma 3 architectures

Both layers follow a similar structure with self-attention, MLP, and residual connections, but `Gemma2DecoderLayer` adds optional pre/post feedforward normalization layers and supports different attention types.

```mermaid
graph TD
    subgraph "GemmaDecoderLayer (Gemma 1)"
        GL_Input["Input"] --> GL_LN1["input_layernorm"]
        GL_LN1 --> GL_Attn["self_attn"]
        GL_Attn --> GL_Add1["+ Residual"]
        GL_Add1 --> GL_LN2["post_attention_layernorm"] 
        GL_LN2 --> GL_MLP["mlp"]
        GL_MLP --> GL_Add2["+ Residual"]
        GL_Add2 --> GL_Output["Output"]
    end
    
    subgraph "Gemma2DecoderLayer (Gemma 2/3)"
        G2_Input["Input"] --> G2_LN1["input_layernorm"]
        G2_LN1 --> G2_Attn["self_attn"]
        G2_Attn --> G2_PostAttnLN["post_attention_layernorm"]
        G2_PostAttnLN --> G2_Add1["+ Residual"]
        G2_Add1 --> G2_PreFFWLN["pre_feedforward_layernorm (optional)"]
        G2_PreFFWLN --> G2_MLP["mlp"]
        G2_MLP --> G2_PostFFWLN["post_feedforward_layernorm (optional)"]
        G2_PostFFWLN --> G2_Add2["+ Residual"]
        G2_Add2 --> G2_Output["Output"]
    end
```

Sources: [gemma/model.py:342-390](), [gemma/model.py:394-458]()

### 2.4 Attention Mechanism

The `GemmaAttention` class implements a multi-head attention mechanism with several advanced features:

- Multi-query attention support (different number of key/value heads vs. query heads)
- Rotary position embeddings (RoPE)
- Optional query and key normalization
- Support for different attention types (global or local sliding window)
- KV-caching for efficient autoregressive generation
- Optional attention logit softcapping

```mermaid
graph TD
    subgraph "GemmaAttention"
        Input["Input Hidden States"] --> QKV["QKV Projection"]
        QKV --> Split["Split into Q, K, V"]
        Split --> QNorm["Query Norm (optional)"]
        Split --> KNorm["Key Norm (optional)"]
        
        QNorm --> QRoPE["Apply Rotary Embeddings"]
        KNorm --> KRoPE["Apply Rotary Embeddings"]
        
        QRoPE --> QScaling["Scale Query"]
        
        QScaling --> Attention["QK Attention"]
        KRoPE --> Attention
        
        Attention --> SoftCap["Logit Softcapping (optional)"]
        SoftCap --> Mask["Apply Attention Mask"]
        Mask --> Softmax["Softmax"]
        Softmax --> AttOut["Attention * Value"]
        
        AttOut --> OutProj["Output Projection"]
        OutProj --> Output["Output"]
    end
```

Sources: [gemma/model.py:215-339]()

### 2.5 MLP Block

The `GemmaMLP` class implements the feed-forward network in each decoder layer with a SwiGLU-like activation:

1. Two parallel projections: gate projection and up projection
2. GELU activation on the gate projection
3. Element-wise multiplication of gate and up projections
4. Final down projection to restore the original dimension

```mermaid
graph LR
    Input["Input"] --> GateProj["gate_proj"]
    Input --> UpProj["up_proj"]
    GateProj --> GELU["GELU Activation"]
    GELU --> Mul["Multiply"]
    UpProj --> Mul
    Mul --> DownProj["down_proj"] 
    DownProj --> Output["Output"]
```

Sources: [gemma/model.py:193-212]()

### 2.6 Normalization

The model uses `RMSNorm` (Root Mean Square Normalization) throughout, which normalizes by the root mean square of the activations:

```mermaid
graph LR
    Input["Input"] --> RMS["Root Mean Square"]
    Input --> Div["Divide"]
    RMS --> Inv["Inverse + Epsilon"]
    Inv --> Div
    Div --> Scale["Scale with Weights"]
    Scale --> Output["Output"]
```

Sources: [gemma/model.py:166-190]()

### 2.7 Sampler

The `Sampler` class handles token generation during inference:

1. Computes logits by multiplying hidden states with the embedding matrix
2. Applies optional softcapping to the logits
3. Supports different sampling strategies:
   - Greedy decoding (temperature=0)
   - Temperature sampling
   - Top-p (nucleus) sampling
   - Top-k sampling

Sources: [gemma/model.py:28-88]()

## 3. Model Variants

The implementation supports three architectural variants of Gemma models:

### 3.1 Gemma 1 Architecture

Original architecture with simpler decoder layers. Available in 2B and 7B parameter sizes.

Key characteristics:
- Standard transformer block with pre-normalization
- Single attention type (global attention)
- Simple residual connections

### 3.2 Gemma 2 Architecture

Improved architecture with advanced normalization and mixed attention types. Available in 2B-v2, 9B, and 27B parameter sizes.

Key characteristics:
- Post-attention normalization
- Optional pre and post feedforward normalization
- Alternating global and local sliding window attention
- Logit softcapping

### 3.3 Gemma 3 Architecture

Latest architecture with multimodal capabilities and further architectural improvements. Available in 1B, 4B, 12B, and 27B-v3 parameter sizes.

Key characteristics:
- Different rotary embedding wavelengths for local and global attention
- Query-key normalization
- Support for vision model integration
- Extended context length support

Sources: [gemma/config.py:39-42](), [gemma/config.py:104-340](), [gemma/model.py:461-484]()

## 4. Inference Process

The inference process is primarily handled by the `generate` method in `GemmaForCausalLM`, which:

1. Tokenizes input prompt(s)
2. Initializes KV-caches for all layers
3. Processes the prompt through the model (prefill phase)
4. Iteratively generates new tokens (decode phase)
5. Detokenizes and returns the generated text

```mermaid
sequenceDiagram
    participant User
    participant GFC as "GemmaForCausalLM"
    participant TKN as "Tokenizer"
    participant EMB as "Embedder"
    participant MDL as "GemmaModel"
    participant SMP as "Sampler"
    
    User->>GFC: generate(prompt, output_len, ...)
    GFC->>TKN: encode(prompt)
    TKN-->>GFC: token_ids
    
    Note over GFC: Initialize KV caches
    
    loop For each position in max_seq_len
        GFC->>EMB: forward(input_token_ids)
        EMB-->>GFC: embeddings
        
        GFC->>MDL: forward(hidden_states, freqs_cis, kv_caches, ...)
        MDL-->>GFC: hidden_states
        
        GFC->>SMP: forward(embedding, hidden_states, ...)
        SMP-->>GFC: next_token_id
        
        Note over GFC: Check for prompt or generation phase
        Note over GFC: Update token_ids and position
    end
    
    GFC->>TKN: decode(generated_tokens)
    TKN-->>GFC: output_text
    GFC->>User: Return generated text
```

Sources: [gemma/model.py:622-735]()

## 5. Key Implementation Details

### 5.1 Rotary Position Embeddings

Position information is encoded using Rotary Position Embeddings (RoPE) which:

1. Pre-computes frequency cis terms based on position and dimension
2. Applies complex-valued rotation to query and key vectors
3. Supports different wavelengths for different attention types in Gemma 3

```python
# Precompute frequency tables for RoPE
precompute_freqs_cis(dim, end, theta, rope_scaling_factor) 

# Apply rotary embeddings during forward pass
apply_rotary_emb(x, freqs_cis)
```

Sources: [gemma/model.py:91-113](), [gemma/model.py:530-547](), [gemma/model.py:574-588]()

### 5.2 KV Caching

To avoid recomputing key and value projections for previously processed tokens:

1. Initialize key-value caches for each layer
2. Update caches with new keys and values during processing
3. Reuse cached keys and values for subsequent generation steps

This optimization significantly speeds up autoregressive generation.

Sources: [gemma/model.py:293-306](), [gemma/model.py:644-652]()

### 5.3 Weight Quantization Support

The implementation supports loading quantized weights for more efficient deployment:

1. Supports int8 weight quantization
2. Uses weight scalers to dequantize weights during computation
3. Modified `Linear` and `Embedding` modules to handle quantized weights

Sources: [gemma/model.py:116-163](), [gemma/config.py:68-70]()

## 6. Loading and Initialization

The `load_weights` method supports loading model weights from:
1. A single checkpoint file
2. A sharded checkpoint directory with an index file

```python
# Load from single file
model.load_weights("path/to/model.pt")

# Load from sharded directory
model.load_weights("path/to/model_dir")
```

Sources: [gemma/model.py:737-755]()

---

# Page: XLA Model

# XLA Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/config.py](gemma/config.py)
- [gemma/model_xla.py](gemma/model_xla.py)

</details>



This document details the XLA-optimized version of the Gemma model designed for efficient inference on TPUs and GPUs via XLA (Accelerated Linear Algebra). The XLA model implements the same architecture as the standard PyTorch model described in [Core Model](#2.1), but with specialized components for distributed execution and hardware acceleration.

## 1. Introduction to XLA for Gemma

The XLA model implementation provides an optimized version of Gemma for deployment on TPU (Tensor Processing Units) hardware and XLA-enabled GPU environments. XLA is Google's domain-specific compiler for linear algebra that optimizes TensorFlow and PyTorch computations for high-performance machine learning.

Key advantages of the XLA implementation include:

- Efficient model parallelism across multiple accelerator devices
- Optimized memory usage for large models
- Specialized linear algebra operations for better throughput
- Support for tensor sharding across devices

Sources: [gemma/model_xla.py:15-35]()

## 2. Model Architecture and Parallelism

### 2.1 High-Level Architecture

The XLA model implements the same transformer-based architecture as the standard Gemma model, with specialized components for distributed execution.

```mermaid
graph TD
    subgraph "GemmaForCausalLM"
        Embedder["ParallelEmbedding"]
        GModel["GemmaModel"]
        TokenSampler["Sampler"]
        
        subgraph "GemmaModel Components"
            Layers["Decoder Layers\n(GemmaDecoderLayer or\nGemma2DecoderLayer)"]
            Norm["RMSNorm"]
        end
        
        subgraph "Decoder Layer Components"
            Attn["GemmaAttention"]
            FFN["GemmaMLP"]
            LN["RMSNorm\n(multiple instances)"]
        end
    end
    
    Embedder --> GModel
    GModel --> TokenSampler
    GModel --> Layers
    Layers --> Norm
    Layers --> Attn
    Layers --> FFN
    Layers --> LN
    
    subgraph "Parallel Operations"
        PE["ParallelEmbedding"]
        CPL["ColumnParallelLinear"]
        RPL["RowParallelLinear"]
        Reduce["reduce_from_model_parallel_region"]
        Scatter["scatter_to_model_parallel_region"]
    end
    
    Embedder --> PE
    Attn --> CPL
    Attn --> RPL
    FFN --> CPL
    FFN --> RPL
    PE --> Scatter
    PE --> Reduce
    CPL --> Scatter
    RPL --> Reduce
```

Sources: [gemma/model_xla.py:564-606](), [gemma/model_xla.py:514-561]()

### 2.2 Model Parallelism Implementation

The XLA model uses model parallelism to distribute computation across multiple devices. This approach splits the model's parameters along tensor dimensions rather than replicating the entire model (as in data parallelism).

```mermaid
graph TD
    subgraph "Model Parallelism"
        direction LR
        
        subgraph "Device 0"
            E0["Embedding Shard 0"]
            A0["Attention Shard 0"]
            M0["MLP Shard 0"]
        end
        
        subgraph "Device 1"
            E1["Embedding Shard 1"]
            A1["Attention Shard 1"]
            M1["MLP Shard 1"]
        end
        
        subgraph "Device N"
            EN["Embedding Shard N"]
            AN["Attention Shard N"]
            MN["MLP Shard N"]
        end
    end
    
    subgraph "Communication Primitives"
        Scatter["scatter_to_model_parallel_region"]
        Reduce["reduce_from_model_parallel_region"]
    end
    
    Input["Input Tokens"] --> Scatter
    Scatter --> E0
    Scatter --> E1
    Scatter --> EN
    
    E0 --> A0 --> M0
    E1 --> A1 --> M1
    EN --> AN --> MN
    
    M0 --> Reduce
    M1 --> Reduce
    MN --> Reduce
    
    Reduce --> Output["Output Tokens"]
```

The model uses specialized parallel layer implementations:

1. **ParallelEmbedding**: Splits the embedding matrix across devices
2. **ColumnParallelLinear**: Splits weight matrices along the output dimension
3. **RowParallelLinear**: Splits weight matrices along the input dimension

Sources: [gemma/model_xla.py:589-596](), [gemma/model_xla.py:27-33]()

## 3. Key Components

### 3.1 Parallel Linear and Embedding Layers

The model uses specialized parallel implementations of linear and embedding layers:

| Component | Description | Model Parallel Behavior |
|-----------|-------------|-------------------------|
| `ParallelEmbedding` | Splits embedding table across devices | Each device holds a subset of the vocabulary embeddings |
| `ColumnParallelLinear` | Splits linear layer along output dimension | Each device computes a portion of the output dimension |
| `RowParallelLinear` | Splits linear layer along input dimension | Each device handles a portion of the input dimension |

These components rely on communication primitives:
- `scatter_to_model_parallel_region`: Distributes tensors across devices
- `reduce_from_model_parallel_region`: Combines results from all devices (usually with summation)

Sources: [gemma/model_xla.py:177-211](), [gemma/model_xla.py:27-33]()

### 3.2 Sampler for Token Generation

The XLA model includes a `Sampler` class that handles generating the next token during inference:

```mermaid
sequenceDiagram
    participant HS as Hidden States
    participant S as Sampler
    participant E as Embedding Weight
    
    HS->>S: Pass hidden states
    E->>S: Pass embedding weights
    S->>S: Scatter hidden states to model parallel region
    S->>S: Calculate logits with matrix multiply
    S->>S: Reduce results from model parallel region
    alt Temperature is None
        S->>S: Argmax to select token
    else Temperature sampling
        S->>S: Apply temperature scaling
        S->>S: Apply top-p filtering
        S->>S: Apply top-k filtering
        S->>S: Sample from distribution
    end
    S->>NextToken: Return next token
```

The sampler supports:
- Greedy decoding (argmax)
- Temperature-based sampling
- Top-p (nucleus) sampling
- Top-k sampling

Sources: [gemma/model_xla.py:36-112]()

### 3.3 Attention Implementation

The attention mechanism in the XLA model is implemented in the `GemmaAttention` class, which supports both global attention and sliding window attention.

Key features:
- Optimized for model parallelism with sharded query, key, and value projections
- Multi-query attention (can have fewer key-value heads than query heads)
- Rotary position embeddings for handling sequence position information
- Optional attention logit softcapping to improve numerical stability

```mermaid
flowchart TD
    Input["Hidden States"] --> QKV["QKV Projection\n(ColumnParallelLinear)"]
    QKV --> Split["Split into Q, K, V"]
    Split --> |Q| RoPE_Q["Apply Rotary\nPosition Embedding"]
    Split --> |K| RoPE_K["Apply Rotary\nPosition Embedding"]
    Split --> |V| V["Value"]
    RoPE_Q --> |Q| Scale["Scale Q\n(by head_dim^-0.5)"]
    RoPE_K --> |K| KCache["Update K Cache"]
    V --> VCache["Update V Cache"]
    KCache --> KeyValue["Get K from Cache"]
    VCache --> KeyValue
    Scale --> Attention["Attention Scores\n(Q*K.transpose)"]
    KeyValue --> Attention
    Attention --> SoftCap["Optional Softcapping"]
    SoftCap --> Mask["Apply Attention Mask"]
    Mask --> Softmax["Softmax"]
    Softmax --> MatMul["MatMul with V"]
    MatMul --> Reshape["Reshape Output"]
    Reshape --> Proj["Output Projection\n(RowParallelLinear)"]
    Proj --> Output["Output"]
```

Sources: [gemma/model_xla.py:222-369]()

### 3.4 Decoder Layer Architecture

The XLA model supports two decoder layer implementations based on the model architecture:

1. **GemmaDecoderLayer**: Used for GEMMA_1 architecture models
2. **Gemma2DecoderLayer**: Used for GEMMA_2 architecture models, with additional features

```mermaid
graph TD
    subgraph "GemmaDecoderLayer (GEMMA_1)"
        Input1["Input"] --> LN1["Input LayerNorm"]
        LN1 --> Attn1["Self-Attention"]
        Attn1 --> Add1["Add & Residual"]
        Add1 --> LN2["Post-Attention LayerNorm"]
        LN2 --> MLP1["MLP"]
        MLP1 --> Add2["Add & Residual"]
        Add2 --> Output1["Output"]
    end
    
    subgraph "Gemma2DecoderLayer (GEMMA_2)"
        Input2["Input"] --> LN3["Input LayerNorm"]
        LN3 --> Attn2["Self-Attention"]
        Attn2 --> LN4["Post-Attention LayerNorm"]
        LN4 --> Add3["Add & Residual"]
        Add3 --> LN5["Optional Pre-FFW LayerNorm"]
        LN5 --> MLP2["MLP"]
        MLP2 --> LN6["Optional Post-FFW LayerNorm"]
        LN6 --> Add4["Add & Residual"]
        Add4 --> Output2["Output"]
    end
```

The primary differences in the Gemma2DecoderLayer are:
- Post-attention normalization before the residual connection
- Optional pre-feedforward and post-feedforward layer normalization
- Support for different attention types, including sliding window attention

Sources: [gemma/model_xla.py:372-433](), [gemma/model_xla.py:435-511]()

## 4. Supported Model Variants

The XLA model implementation supports all Gemma model variants through configuration. The architecture and parameters are determined by the `GemmaConfig` class.

| Architecture | Variants | Key Features |
|--------------|----------|--------------|
| GEMMA_1 | 2B, 7B | Basic architecture with global attention |
| GEMMA_2 | 2B-v2, 9B, 27B | Enhanced architecture with optional local sliding attention |
| GEMMA_3 | 1B, 4B, 12B, 27B-v3 | Latest architecture with multimodal capabilities |

Each variant has different parameter counts and configurations:

```mermaid
graph TD
    Config["GemmaConfig"] --> Arch{"Architecture"}
    Arch -->|GEMMA_1| G1["- Global attention only\n- Pre-norm architecture"]
    Arch -->|GEMMA_2| G2["- Global and sliding window attention\n- Additional layer normalization"]
    Arch -->|GEMMA_3| G3["- Multimodal capabilities\n- Enhanced attention patterns"]
    
    Config --> Size{"Model Size"}
    Size -->|Small| S1["1B-4B params\n- Fewer layers\n- Smaller hidden dims"]
    Size -->|Medium| S2["7B-12B params\n- Medium layer count\n- Medium hidden dims"]
    Size -->|Large| S3["27B+ params\n- Many layers\n- Large hidden dims"]
```

To create specific model configurations, use the `get_model_config()` function with the appropriate variant name.

Sources: [gemma/config.py:25-340]()

## 5. Weight Loading and Initialization

The XLA model includes specialized logic for loading weights in a distributed manner. The `load_weights` method handles loading model weights from checkpoint files and distributing them across devices.

Key features:
- Support for both single-file and sharded checkpoints
- Weight tensor splitting based on model parallelism
- Special handling for attention weights to support multi-query attention

For multi-query attention, the key and value weights are replicated as needed across devices to ensure each query head has access to the appropriate key-value pairs.

Sources: [gemma/model_xla.py:653-724]()

## 6. Using the XLA Model

To use the XLA model for inference, you'll typically:

1. Initialize the model with appropriate configuration and world size
2. Load weights from a checkpoint
3. Set up KV caches for efficient generation
4. Generate tokens using the model's forward method

For more detailed information on inference using the XLA model, see [XLA Inference](#4.2).

Sources: [gemma/model_xla.py:607-650]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/config.py](gemma/config.py)

</details>



## Purpose and Scope

The Configuration System in Gemma PyTorch provides a unified framework for defining, customizing, and instantiating different Gemma model variants. It serves as the foundation for configuring model architectures, attention mechanisms, and multimodal capabilities across all Gemma versions. This page explains the configuration components, their relationships, and how they control model behavior.

For information about the core model architecture itself, see [Core Model](#2.1). For model parallelism configuration details, see [Model Parallelism](#2.4).

## Configuration Architecture

The configuration system is centered around the `GemmaConfig` dataclass, which defines all model parameters. The system includes architecture enums, helper functions for predefined model variants, and utilities to manage model types.

```mermaid
classDiagram
    class GemmaConfig {
        +Architecture architecture
        +int vocab_size
        +int max_position_embeddings
        +int num_hidden_layers
        +int num_attention_heads
        +int num_key_value_heads
        +int hidden_size
        +int intermediate_size
        +int head_dim
        +float rms_norm_eps
        +str dtype
        +bool quant
        +str tokenizer
        +Sequence[AttentionType] attn_types
        +int sliding_window_size
        +get_dtype() torch.dtype
    }

    class Architecture {
        <<enum>>
        GEMMA_1
        GEMMA_2
        GEMMA_3
    }

    class AttentionType {
        <<enum>>
        GLOBAL
        LOCAL_SLIDING
    }

    class ConfigurationFunctions {
        +get_model_config(variant, dtype)
        +get_config_for_1b(dtype)
        +get_config_for_2b(dtype)
        +get_config_for_4b(dtype)
        +get_config_for_7b(dtype)
        +get_config_for_9b(dtype)
        +get_config_for_12b(dtype)
        +get_config_for_27b(dtype)
        +get_config_for_27b_v3(dtype)
    }

    Architecture -- GemmaConfig: defines
    AttentionType -- GemmaConfig: configures
    GemmaConfig <-- ConfigurationFunctions: creates
```

Sources: [gemma/config.py:44-101](), [gemma/config.py:34-42]()

## GemmaConfig Dataclass

The `GemmaConfig` dataclass is the core component of the configuration system, containing all parameters needed to define a Gemma model instance. It includes model size parameters, architecture settings, attention configurations, and normalization options.

Key parameters include:

| Parameter | Type | Description |
|-----------|------|-------------|
| `architecture` | `Architecture` | Defines the model version (GEMMA_1, GEMMA_2, GEMMA_3) |
| `vocab_size` | `int` | Size of the tokenizer vocabulary |
| `max_position_embeddings` | `int` | Maximum sequence length supported |
| `num_hidden_layers` | `int` | Number of transformer layers |
| `num_attention_heads` | `int` | Number of attention heads |
| `num_key_value_heads` | `int` | Number of key-value heads (for grouped-query attention) |
| `hidden_size` | `int` | Model's hidden dimension size |
| `intermediate_size` | `int` | Dimension of MLP intermediate representations |
| `head_dim` | `int` | Dimension of each attention head |
| `attn_types` | `Sequence[AttentionType]` | Pattern of attention types across layers |
| `sliding_window_size` | `int` | Window size for local sliding attention |
| `vision_config` | `SiglipVisionModelConfig` | Configuration for vision model (multimodal) |

Sources: [gemma/config.py:45-97]()

## Model Variants and Architectures

The Gemma implementation supports multiple architecture versions and size variants through the `Architecture` enum and factory functions that create pre-configured instances.

```mermaid
graph TD
    subgraph "get_model_config(variant, dtype)"
        ConfigSelector["Get Model Config"]
    end
    
    subgraph "Architecture Versions"
        GEMMA1["Architecture.GEMMA_1"]
        GEMMA2["Architecture.GEMMA_2"]
        GEMMA3["Architecture.GEMMA_3"]
    end
    
    subgraph "GEMMA_1 Variants"
        G1_2B["2b"]
        G1_7B["7b"]
    end
    
    subgraph "GEMMA_2 Variants"
        G2_2B["2b-v2"]
        G2_9B["9b"]
        G2_27B["27b"]
    end
    
    subgraph "GEMMA_3 Variants"
        G3_1B["1b"]
        G3_4B["4b"]
        G3_12B["12b"]
        G3_27B["27b_v3"]
    end
    
    ConfigSelector --> GEMMA1
    ConfigSelector --> GEMMA2
    ConfigSelector --> GEMMA3
    
    GEMMA1 --> G1_2B
    GEMMA1 --> G1_7B
    
    GEMMA2 --> G2_2B
    GEMMA2 --> G2_9B
    GEMMA2 --> G2_27B
    
    GEMMA3 --> G3_1B
    GEMMA3 --> G3_4B
    GEMMA3 --> G3_12B
    GEMMA3 --> G3_27B
```

Sources: [gemma/config.py:39-42](), [gemma/config.py:312-340]()

### Architecture Versions

The `Architecture` enum defines three model architectures:

1. **GEMMA_1**: First generation architecture used in original Gemma models
2. **GEMMA_2**: Second generation architecture with improvements like attention logit softcapping and mixed attention types
3. **GEMMA_3**: Third generation architecture with additional multimodal capabilities

Each architecture has different defaults and capabilities, with GEMMA_3 being the most advanced with multimodal support.

Sources: [gemma/config.py:39-42](), [gemma/config.py:178-309]()

### Predefined Model Variants

The configuration system provides factory functions for all supported model variants:

| Function | Model Size | Architecture | Multimodal Support |
|----------|------------|--------------|-------------------|
| `get_config_for_1b()` | 1 billion parameters | GEMMA_3 | No |
| `get_config_for_2b()` | 2 billion parameters | GEMMA_1 | No |
| `get_config_for_2b_v2()` | 2 billion parameters | GEMMA_2 | No |
| `get_config_for_4b()` | 4 billion parameters | GEMMA_3 | Yes |
| `get_config_for_7b()` | 7 billion parameters | GEMMA_1 | No |
| `get_config_for_9b()` | 9 billion parameters | GEMMA_2 | No |
| `get_config_for_12b()` | 12 billion parameters | GEMMA_3 | Yes |
| `get_config_for_27b()` | 27 billion parameters | GEMMA_2 | No |
| `get_config_for_27b_v3()` | 27 billion parameters | GEMMA_3 | Yes |

The main entry point for obtaining configurations is `get_model_config(variant, dtype)`, which maps a variant string to the appropriate configuration function.

Sources: [gemma/config.py:104-310](), [gemma/config.py:312-340]()

## Attention Configuration

Gemma models use a mixture of attention mechanisms, configured through the `AttentionType` enum and related parameters.

```mermaid
graph TD
    subgraph "Attention Configuration"
        ATConfig["GemmaConfig.attn_types"]
    end
    
    subgraph "Attention Types"
        Global["AttentionType.GLOBAL"]
        Local["AttentionType.LOCAL_SLIDING"]
    end
    
    subgraph "Local Attention Parameters"
        SlidingWindow["sliding_window_size"]
    end
    
    subgraph "Attention Enhancement"
        QKNorm["use_qk_norm"]
        LogitCap["attn_logit_softcapping"]
        PreScalar["query_pre_attn_scalar"]
    end
    
    ATConfig --> Global
    ATConfig --> Local
    
    Local --> SlidingWindow
    
    ATConfig --> QKNorm
    ATConfig --> LogitCap
    ATConfig --> PreScalar
```

Sources: [gemma/config.py:34-37](), [gemma/config.py:77-85]()

### Attention Types

The `AttentionType` enum defines two types of attention mechanisms:

1. **GLOBAL**: Standard attention that attends to all tokens in the sequence
2. **LOCAL_SLIDING**: Sliding window attention that only attends to tokens within a defined window

GEMMA_2 and GEMMA_3 models typically use a mixture of these attention types to balance efficiency and performance. For example, GEMMA_3 models use a repeating pattern of local attention layers followed by a global attention layer.

### Configuring Attention Patterns

The attention pattern is configured using the `attn_types` parameter, which can be:
- A sequence of `AttentionType` values defining the attention type for each layer
- A tuple pattern that gets repeated across layers

For models with mixed attention, additional parameters control behavior:
- `sliding_window_size`: Window size for local sliding attention (typically 1024 or 4096)
- `rope_wave_length`: Custom RoPE wavelengths for different attention types
- `rope_scaling_factor`: Scaling factor for RoPE wavelength in global layers

Sources: [gemma/config.py:133-134](), [gemma/config.py:189-201](), [gemma/config.py:290-302]()

## Multimodal Configuration

GEMMA_3 models can support multimodal capabilities through the integration of a vision model.

```mermaid
graph TD
    subgraph "Multimodal Configuration"
        VisionConfig["GemmaConfig.vision_config"]
    end
    
    subgraph "Gemma3 Factory Functions"
        G3_4B["get_config_for_4b()"]
        G3_12B["get_config_for_12b()"]
        G3_27B["get_config_for_27b_v3()"]
    end
    
    subgraph "Vision Model"
        SiglipConfig["SiglipVisionModelConfig"]
    end
    
    G3_4B --> VisionConfig
    G3_12B --> VisionConfig
    G3_27B --> VisionConfig
    
    VisionConfig --> SiglipConfig
```

Sources: [gemma/config.py:95](), [gemma/config.py:238](), [gemma/config.py:272](), [gemma/config.py:307]()

Multimodal support is enabled through the `vision_config` parameter, which is set to a `SiglipVisionModelConfig` instance for models that support image processing. Currently, the GEMMA_3 variants (4B, 12B, and 27B_v3) support multimodal capabilities.

The `vision_config` parameter connects the text model configuration with the vision model configuration, allowing for integrated multimodal processing. When this parameter is set, the model can process both text and image inputs.

## Using the Configuration System

The typical usage pattern for the configuration system is to obtain a configuration using the `get_model_config()` function and then pass it to a model constructor.

### Basic Usage

To get a configuration for a specific model variant:

```python
from gemma.config import get_model_config

# Get configuration for 7B model with bfloat16 precision
config = get_model_config(variant="7b", dtype="bfloat16")

# Get configuration for 12B model with float16 precision
config = get_model_config(variant="12b", dtype="float16")
```

### Configuration Customization

The returned configuration can be modified before being passed to the model constructor:

```python
# Get base configuration
config = get_model_config(variant="4b")

# Customize parameters
config.max_position_embeddings = 16384  # Increase context length
config.quant = True  # Enable quantization
```

Sources: [gemma/config.py:312-340]()

## Relationship with Other Systems

The configuration system interacts with multiple components in the Gemma PyTorch implementation.

```mermaid
graph TD
    subgraph "Configuration System"
        Config["GemmaConfig"]
        GetConfig["get_model_config()"]
    end
    
    subgraph "Model Instantiation"
        CoreModel["GemmaForCausalLM"]
        XLAModel["GemmaForCausalLM (XLA)"]
        MultimodalModel["Gemma3ForMultimodalLM"]
    end
    
    subgraph "Runtime Systems"
        RunPy["run.py"]
        RunXLA["run_xla.py"]
        RunMultimodal["run_multimodal.py"]
    end
    
    GetConfig --> Config
    Config --> CoreModel
    Config --> XLAModel
    Config --> MultimodalModel
    
    CoreModel --> RunPy
    XLAModel --> RunXLA
    MultimodalModel --> RunMultimodal
```

The configuration system defines model architecture, which determines model behavior and capabilities. When instantiating a model, the configuration is passed to the model constructor, which uses it to determine the model's structure, parameters, and capabilities.

Sources: [gemma/config.py:312-340]()

---

# Page: Model Parallelism

# Model Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/model_xla.py](gemma/model_xla.py)
- [gemma/xla_model_parallel.py](gemma/xla_model_parallel.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document explains the model parallelism implementation in the Gemma PyTorch repository, specifically how large language models are distributed across multiple devices (GPUs or TPUs) to handle models that would be too large for a single device's memory. This page focuses on the tensor parallelism approach used in Gemma and its implementation details. 

For information about the XLA model implementation that uses this parallelism, see [XLA Model](#2.2).

Sources: [gemma/xla_model_parallel.py:1-774]()

## Overview of Model Parallelism in Gemma

Model parallelism in Gemma splits the model parameters across multiple devices, allowing each device to hold only a portion of the full model. This is achieved through tensor parallelism, where specific tensors (weights and activations) are partitioned across devices, with communication primitives handling the necessary data movement.

The implementation supports both TPUs (via XLA) and GPUs (via CUDA), with specialized code paths for each hardware type.

```mermaid
flowchart TD
    subgraph "Model Parallelism Strategy"
        direction TB
        TensorParallel["Tensor Parallelism"]
        RowParallel["Row Parallelism"]
        ColumnParallel["Column Parallelism"]
        EmbeddingParallel["Embedding Parallelism"]
        
        TensorParallel --> RowParallel
        TensorParallel --> ColumnParallel
        TensorParallel --> EmbeddingParallel
    end
    
    subgraph "Hardware Backends"
        XLA["XLA Backend\n(TPUs)"]
        CUDA["CUDA Backend\n(GPUs)"]
    end
    
    TensorParallel --> XLA
    TensorParallel --> CUDA
```

**Diagram: Model Parallelism Architecture in Gemma**

Sources: [gemma/xla_model_parallel.py:15-35](), [gemma/model_xla.py:15-35]()

## Core Parallel Layers

Gemma implements three types of parallel layers that serve as the building blocks for tensor parallelism:

1. **ParallelEmbedding**: Embedding layer parallelized in the embedding dimension
2. **ColumnParallelLinear**: Linear layer with column parallelism
3. **RowParallelLinear**: Linear layer with row parallelism

The choice of parallelism strategy for each component is based on the structure of the transformer architecture and the data flow patterns.

```mermaid
flowchart LR
    subgraph "Model Components"
        direction TB
        Embed["Embedding Layer"]
        SelfAttn["Self Attention"]
        QKV["QKV Projection"]
        OutProj["Output Projection"]
        MLP["MLP Block"]
        FFN1["Gate & Up Projections"]
        FFN2["Down Projection"]
    end
    
    subgraph "Parallel Implementations"
        direction TB
        PE["ParallelEmbedding"]
        CPL["ColumnParallelLinear"]
        RPL["RowParallelLinear"]
    end
    
    Embed --> PE
    QKV --> CPL
    OutProj --> RPL
    FFN1 --> CPL
    FFN2 --> RPL
```

**Diagram: Mapping of Model Components to Parallel Layers**

Sources: [gemma/xla_model_parallel.py:358-772](), [gemma/model_xla.py:579-650]()

### ParallelEmbedding

`ParallelEmbedding` splits the embedding matrix along the embedding dimension (hidden size). Each device holds a subset of the embedding features for all vocabulary tokens.

Key implementation details:
- Divides embedding dimension evenly across devices
- Handles weight initialization separately for each device
- Supports int8 quantization for reduced memory footprint

In the forward pass:
1. Input token IDs are copied to all devices
2. Each device performs an embedding lookup on its portion of the embedding table
3. Results are gathered from all devices and concatenated along the embedding dimension

Sources: [gemma/xla_model_parallel.py:358-464](), [gemma/model_xla.py:589-596]()

### ColumnParallelLinear

`ColumnParallelLinear` splits a linear layer along its output dimension. This is used for expanding dimensions, such as in the attention's query-key-value projections and the first stage of MLP blocks.

```mermaid
flowchart TD
    subgraph "ColumnParallelLinear Operation"
        direction LR
        Input["Input Tensor\n[batch, seq_len, hidden_size]"]
        
        subgraph "Device 0"
            W0["Weight Shard 0\n[out_features/N, in_features]"]
            Out0["Output Shard 0\n[batch, seq_len, out_features/N]"]
        end
        
        subgraph "Device 1"
            W1["Weight Shard 1\n[out_features/N, in_features]"]
            Out1["Output Shard 1\n[batch, seq_len, out_features/N]"]
        end
        
        subgraph "Device N-1"
            WN["Weight Shard N-1\n[out_features/N, in_features]"]
            OutN["Output Shard N-1\n[batch, seq_len, out_features/N]"]
        end
        
        Input --> W0
        Input --> W1
        Input --> WN
        
        W0 --> Out0
        W1 --> Out1
        WN --> OutN
        
        Gather["Gather (Optional)"]
        Out0 --> Gather
        Out1 --> Gather
        OutN --> Gather
        
        FullOutput["Full Output\n[batch, seq_len, out_features]"]
        Gather --> FullOutput
    end
```

**Diagram: Column Parallel Linear Operation**

Key implementation details:
- Each device holds a portion of the weight matrix: `[output_size_per_partition, in_features]`
- Input is copied to all devices (using `copy_to_model_parallel_region`)
- Matrix multiplication happens independently on each device
- Results can either be gathered (if `gather_output=True`) or left split across devices

Sources: [gemma/xla_model_parallel.py:467-618](), [gemma/model_xla.py:176-200](), [gemma/model_xla.py:191-211]()

### RowParallelLinear

`RowParallelLinear` splits a linear layer along its input dimension. This is used for reducing dimensions, such as in the attention's output projection and the second stage of MLP blocks.

```mermaid
flowchart TD
    subgraph "RowParallelLinear Operation"
        direction LR
        
        subgraph "Device 0"
            Input0["Input Shard 0\n[batch, seq_len, in_features/N]"]
            W0["Weight Shard 0\n[out_features, in_features/N]"]
            Out0["Output Partial 0\n[batch, seq_len, out_features]"]
        end
        
        subgraph "Device 1"
            Input1["Input Shard 1\n[batch, seq_len, in_features/N]"]
            W1["Weight Shard 1\n[out_features, in_features/N]"]
            Out1["Output Partial 1\n[batch, seq_len, out_features]"]
        end
        
        subgraph "Device N-1"
            InputN["Input Shard N-1\n[batch, seq_len, in_features/N]"]
            WN["Weight Shard N-1\n[out_features, in_features/N]"]
            OutN["Output Partial N-1\n[batch, seq_len, out_features]"]
        end
        
        Input0 --> W0
        Input1 --> W1
        InputN --> WN
        
        W0 --> Out0
        W1 --> Out1
        WN --> OutN
        
        AllReduce["All-Reduce"]
        Out0 --> AllReduce
        Out1 --> AllReduce
        OutN --> AllReduce
        
        FullOutput["Full Output\n[batch, seq_len, out_features]"]
        AllReduce --> FullOutput
    end
```

**Diagram: Row Parallel Linear Operation**

Key implementation details:
- Each device holds a portion of the weight matrix: `[out_features, input_size_per_partition]`
- Input is scattered across devices (or already assumed to be split if `input_is_parallel=True`)
- Matrix multiplication happens independently on each device
- Results are reduced (summed) across all devices using `reduce_from_model_parallel_region`

Sources: [gemma/xla_model_parallel.py:621-773](), [gemma/model_xla.py:202-219]()

## Communication Primitives

The model parallelism implementation relies on four key communication primitives that handle data movement between devices:

| Primitive | Function | Usage in Forward Pass | Usage in Backward Pass |
|-----------|----------|----------------------|------------------------|
| `copy_to_model_parallel_region` | Copies input tensor to all devices | Input to ColumnParallelLinear | Reduces gradients |
| `reduce_from_model_parallel_region` | All-reduces (sums) input from all devices | Output from RowParallelLinear | Passes gradients |
| `scatter_to_model_parallel_region` | Splits input along last dimension | Input to RowParallelLinear | Gathers gradients |
| `gather_from_model_parallel_region` | Gathers and concatenates from all devices | Output from ParallelEmbedding and ColumnParallelLinear | Splits gradients |

These primitives are implemented using PyTorch's distributed communication backend, with different implementations for XLA (TPUs) and CUDA (GPUs).

```mermaid
flowchart TD
    subgraph "Communication Primitives"
        CopyRegion["copy_to_model_parallel_region"]
        ReduceRegion["reduce_from_model_parallel_region"]
        ScatterRegion["scatter_to_model_parallel_region"]
        GatherRegion["gather_from_model_parallel_region"]
    end
    
    subgraph "Implementation Backend"
        XLAImpl["XLA Implementation\nxm.all_reduce/xm.all_gather"]
        CUDAImpl["CUDA Implementation\ntorch.ops.c10d_functional"]
    end
    
    subgraph "Helper Functions"
        MyReduce["my_reduce"]
        MySplit["my_split"]
        MyGather["my_gather"]
    end
    
    CopyRegion --> MyReduce
    ReduceRegion --> MyReduce
    ScatterRegion --> MySplit
    GatherRegion --> MyGather
    
    MyReduce --> XLAImpl
    MyReduce --> CUDAImpl
    MySplit --> XLAImpl
    MySplit --> CUDAImpl
    MyGather --> XLAImpl
    MyGather --> CUDAImpl
```

**Diagram: Communication Primitives and Backends**

Sources: [gemma/xla_model_parallel.py:132-211](), [gemma/xla_model_parallel.py:250-308]()

## Implementation in the Gemma Model

The model parallelism implementation is tightly integrated with the Gemma model architecture. Each transformer component is wrapped with the appropriate parallel layer:

1. **Token Embeddings**: Uses `ParallelEmbedding` to distribute the embedding table
2. **Attention Mechanism**:
   - QKV projection: Uses `ColumnParallelLinear` to split attention heads across devices
   - Output projection: Uses `RowParallelLinear` to gather results from split attention heads
3. **MLP Block**:
   - Gate and Up projections: Use `ColumnParallelLinear` to expand to intermediate dimension
   - Down projection: Uses `RowParallelLinear` to reduce back to hidden dimension
4. **Sampler**: Handles parallel logit computation and token generation

```mermaid
flowchart TB
    subgraph "GemmaForCausalLM"
        direction TB
        Embed["Embedder\n(ParallelEmbedding)"]
        Model["GemmaModel"]
        Sampler["Sampler"]
        
        subgraph "GemmaDecoderLayer"
            Attn["Self Attention"]
            MLP["MLP Block"]
            
            subgraph "Attention Components"
                QKVProj["QKV Projection\n(ColumnParallelLinear)"]
                OProj["Output Projection\n(RowParallelLinear)"]
            end
            
            subgraph "MLP Components"
                GateProj["Gate Projection\n(ColumnParallelLinear)"]
                UpProj["Up Projection\n(ColumnParallelLinear)"]
                DownProj["Down Projection\n(RowParallelLinear)"]
            end
            
            Attn --> QKVProj
            Attn --> OProj
            MLP --> GateProj
            MLP --> UpProj
            MLP --> DownProj
        end
        
        Embed --> Model
        Model --> Sampler
    end
```

**Diagram: Model Parallelism in Gemma Architecture**

Sources: [gemma/model_xla.py:564-651](), [gemma/model_xla.py:163-219](), [gemma/model_xla.py:222-312]()

### Weight Loading and Initialization

The model parallelism implementation includes specialized logic for loading pre-trained weights. The `_load_weights` method in `GemmaForCausalLM` handles splitting the full model weights across devices.

Key aspects of weight loading:
- Embedding weights are split along the embedding dimension
- Attention QKV projection weights are carefully split to ensure proper head distribution
- MLP weights are split according to their parallelism strategy
- Special handling for quantized weights (int8) with separate weight scalers

The initialization process ensures that each device holds the correct portion of the model weights, maintaining the model's behavior while distributing the memory footprint.

Sources: [gemma/model_xla.py:653-724]()

## Quantization Support

The model parallelism implementation includes support for int8 quantization, which can further reduce memory usage:

- Each parallel layer has a `quant` option and methods for quantization
- Quantized weights are stored as int8 values with float scaling factors
- Special handling for mixed-precision computation on different hardware types
- Per-channel quantization scaling for better accuracy

This allows large models to run on devices with even more limited memory.

Sources: [gemma/xla_model_parallel.py:48-113](), [gemma/xla_model_parallel.py:567-593](), [gemma/xla_model_parallel.py:722-746]()

## Inference Workflow with Model Parallelism

Using model parallelism for inference involves several steps:

1. Initialize the model with the correct world size and rank
2. Load weights, which are automatically split across devices
3. Set up KV caches for each device
4. Run the forward pass, which handles the necessary communication between devices

The model parallelism is largely transparent to users, as it's integrated into the XLA model implementation. The main configuration required is setting up the distributed environment correctly.

```mermaid
sequenceDiagram
    participant Script as run_xla.py
    participant ModelXLA as GemmaForCausalLM
    participant Parallel as Model Parallel Layers
    participant Comm as Communication Primitives
    
    Script->>ModelXLA: Initialize(world_size, rank)
    ModelXLA->>Parallel: Create parallel layers
    Script->>ModelXLA: load_weights(ckpt_path)
    ModelXLA->>Parallel: Split weights across devices
    
    Script->>ModelXLA: forward(input_tokens, kv_cache)
    ModelXLA->>Parallel: Process inputs in parallel
    Parallel->>Comm: Exchange data between devices
    Comm->>Parallel: Return combined results
    Parallel->>ModelXLA: Return output
    ModelXLA->>Script: next_token_id, updated_kv_cache
```

**Diagram: Inference Workflow with Model Parallelism**

Sources: [gemma/model_xla.py:607-651]()

## XLA vs. CUDA Implementation

The model parallelism code supports two different backends:

1. **XLA Backend** (for TPUs):
   - Uses `torch_xla.core.xla_model` for communication
   - Functions: `xm.all_reduce`, `xm.all_gather`
   - Default implementation when `USE_CUDA` is not set

2. **CUDA Backend** (for GPUs):
   - Uses PyTorch's distributed communication primitives
   - Functions: `torch.ops.c10d_functional.all_reduce`, `F.pad` for gather operations
   - Used when `USE_CUDA` environment variable is set

The implementation automatically selects the appropriate backend based on the environment.

Sources: [gemma/xla_model_parallel.py:31-46](), [gemma/xla_model_parallel.py:250-308]()

## Summary

Model parallelism in Gemma PyTorch enables running large language models across multiple devices through tensor parallelism. The implementation provides:

1. Parallel versions of core transformer components
2. Efficient communication primitives
3. Support for both TPUs and GPUs
4. Integration with int8 quantization
5. Automatic weight splitting and initialization

This approach allows Gemma models to scale to multiple devices while maintaining model quality and minimizing communication overhead.

Sources: [gemma/xla_model_parallel.py:1-774](), [gemma/model_xla.py:15-724]()

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/tokenizer.py](gemma/tokenizer.py)

</details>



## Purpose and Scope

This document explains the tokenization system used in the Gemma PyTorch implementation. Tokenization is the process of converting natural language text into numerical token IDs that can be processed by the model, and vice versa. The document covers the `Tokenizer` class implementation, special tokens, encoding/decoding processes, and how the tokenizer integrates with various model components.

For information about how the tokenizer is used during inference, see [Usage & Inference](#4).

## Tokenizer Implementation

The Gemma implementation uses a tokenizer based on [SentencePiece](https://github.com/google/sentencepiece), a language-agnostic text tokenizer and detokenizer primarily designed for Neural Network-based text generation systems.

### Core Components

The tokenizer is implemented in the `Tokenizer` class:

```mermaid
classDiagram
    class Tokenizer {
        +sp_model: SentencePieceProcessor
        +n_words: int
        +bos_id: int
        +eos_id: int
        +pad_id: int
        +boi_id: int
        +eoi_id: int
        +image_token_placeholder_id: int
        +__init__(model_path)
        +encode(s, bos, eos) List[int]
        +decode(t) str
    }
```

Sources: [gemma/tokenizer.py:25-53]()

### Initialization

The tokenizer is initialized with a path to a pre-trained SentencePiece model file:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer
    participant SentencePiece
    
    User->>Tokenizer: __init__(model_path)
    Tokenizer->>Tokenizer: _assert_file_exists(model_path)
    Tokenizer->>SentencePiece: SentencePieceProcessor()
    Tokenizer->>SentencePiece: Load(model_path)
    Tokenizer->>SentencePiece: GetPieceSize()
    Tokenizer->>SentencePiece: bos_id()
    Tokenizer->>SentencePiece: eos_id()
    Tokenizer->>SentencePiece: pad_id()
    Tokenizer->>Tokenizer: Set multimodal token IDs
```

Sources: [gemma/tokenizer.py:27-39]()

### Special Tokens

The tokenizer manages several special tokens:

| Token Type | Description | Source |
|------------|-------------|--------|
| BOS | Beginning of Sequence - marks the start of input text | SentencePiece model |
| EOS | End of Sequence - marks the end of generated text | SentencePiece model |
| PAD | Padding - used to make sequences uniform length | SentencePiece model |
| BOI | Beginning of Image - marks start of image token section (multimodal) | Predefined constant (255999) |
| EOI | End of Image - marks end of image token section (multimodal) | Predefined constant (256000) |

Sources: [gemma/tokenizer.py:22-39]()

## Tokenization Process

### Text Encoding

The encoding process converts raw text into token IDs:

```mermaid
flowchart TD
    A["Input Text"] --> B["SentencePiece Encoding"]
    B --> C["Raw Token IDs"]
    C --> D{"Add BOS token?"}
    D -->|Yes| E["Add BOS to beginning"]
    D -->|No| F{"Add EOS token?"}
    E --> F
    F -->|Yes| G["Add EOS to end"]
    F -->|No| H["Final Token IDs"]
    G --> H
```

The `encode` method handles this process, with options to prepend the BOS token (default: `True`) and append the EOS token (default: `False`):

Sources: [gemma/tokenizer.py:41-49]()

### Text Decoding

The decoding process converts token IDs back to text:

```mermaid
flowchart LR
    A["Token IDs"] --> B["SentencePiece DecodeIds"]
    B --> C["Output Text"]
```

The `decode` method directly passes token IDs to the SentencePiece processor for decoding:

Sources: [gemma/tokenizer.py:51-53]()

## Integration with Model Architecture

The tokenizer serves as the interface between natural language and the model's numerical representation:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Text Input"]
        Output["Generated Text"]
    end
    
    subgraph "Tokenizer"
        Encode["Tokenizer.encode()"]
        Decode["Tokenizer.decode()"]
    end
    
    subgraph "Model Space"
        TokenIDs["Token IDs"]
        GemmaModel["GemmaForCausalLM / GemmaModel"]
        GeneratedIDs["Generated Token IDs"]
    end
    
    Input --> Encode
    Encode --> TokenIDs
    TokenIDs --> GemmaModel
    GemmaModel --> GeneratedIDs
    GeneratedIDs --> Decode
    Decode --> Output
```

Sources: [gemma/tokenizer.py:25-53]()

### Role in Model Variants

The tokenizer interfaces with all model variants in the Gemma ecosystem:

```mermaid
graph TD
    subgraph "Tokenization Component"
        Tokenizer["Tokenizer (tokenizer.py)"]
    end
    
    subgraph "Model Variants"
        Core["GemmaForCausalLM (model.py)"]
        XLA["GemmaForCausalLM XLA (model_xla.py)"]
        Multimodal["Gemma3ForMultimodalLM (gemma3_model.py)"]
    end
    
    Tokenizer -->|"encode/decode text"| Core
    Tokenizer -->|"encode/decode text"| XLA
    Tokenizer -->|"encode/decode text + image tokens"| Multimodal
```

Sources: [gemma/tokenizer.py:25-53]()

## Multimodal Tokenization

For multimodal models (Gemma 3), the tokenizer includes support for image tokens through special BOI (Beginning of Image) and EOI (End of Image) tokens. These tokens mark the boundaries of image embeddings within the token sequence:

```mermaid
graph LR
    subgraph "Token Sequence for Multimodal Input"
        BOS["BOS Token"] -->|start| TextTokens["Text Tokens"]
        TextTokens --> BOI["BOI Token (255999)"]
        BOI -->|start| ImageTokens["Image Embedding Tokens"]
        ImageTokens --> EOI["EOI Token (256000)"]
        EOI -->|continue| MoreText["More Text Tokens"]
        MoreText -->|optional| EOS["EOS Token"]
    end
```

Sources: [gemma/tokenizer.py:22-23, 37-38]()

## Conclusion

The tokenization system in the Gemma PyTorch implementation provides a clean interface between natural language text and the numerical representations required by the model. It leverages SentencePiece for efficient tokenization while adding special handling for sequence markers and multimodal content.

The tokenizer is designed to be consistent across different model variants and deployment scenarios, ensuring that the same text will be encoded consistently regardless of whether it's used with the standard PyTorch implementation, the XLA-optimized version, or the multimodal extension.

---

# Page: Multimodal Capabilities

# Multimodal Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/gemma3_model.py](gemma/gemma3_model.py)
- [scripts/run_multimodal.py](scripts/run_multimodal.py)

</details>



This document provides a technical overview of the multimodal capabilities in the Gemma PyTorch implementation. These capabilities allow Gemma models (specifically Gemma 3) to process both text and images as input and generate appropriate textual responses.

For detailed information about the underlying model architecture, see [Model Architecture](#2). For specifics about using multimodal capabilities for inference, see [Multimodal Inference](#4.3).

## Overview

Gemma 3 extends the base language model architecture to handle multimodal inputs through integration with a vision encoder model. The implementation allows for:

- Processing inputs containing a mix of text and images
- Understanding the visual content in images
- Generating text responses that reference or describe image content
- Handling multiple images in a single prompt

The multimodal capabilities are implemented in the `Gemma3ForMultimodalLM` class, which integrates a Siglip vision model with the core Gemma language model architecture.

Sources: [gemma/gemma3_model.py:30-56]()

## Multimodal Architecture

The multimodal architecture combines a vision encoder with the text encoder-decoder, connecting them through projection layers and specialized attention mechanisms.

```mermaid
graph TD
    subgraph "Multimodal Input Handling"
        Input["Multimodal Input\n(Text + Images)"]
        Tokenizer["Tokenizer"]
        ImagePreproc["gemma3_preprocessor"]
        
        Input --> Tokenizer
        Input --> ImagePreproc
    end
    
    subgraph "Gemma3ForMultimodalLM"
        TokenEmbed["text_token_embedder\n(Embedding)"]
        VisionModel["siglip_vision_model\n(SiglipVisionModel)"]
        EmbNorm["mm_soft_embedding_norm\n(RMSNorm)"]
        ImgProj["mm_input_projection\n(Linear)"]
        PopulateEmb["populate_image_embeddings()"]
        GemmaModel["model\n(GemmaModel)"]
        Sampler["sampler\n(Sampler)"]
        
        VisionModel --> EmbNorm
        EmbNorm --> ImgProj
        TokenEmbed --> PopulateEmb
        ImgProj --> PopulateEmb
        PopulateEmb --> GemmaModel
        GemmaModel --> Sampler
    end
    
    Tokenizer --> TokenEmbed
    ImagePreproc --> VisionModel
    
    Sampler --> Output["Generated Text Response"]
```

The main components involved in multimodal processing are:

- **Text Token Embedder**: Transforms text tokens into embeddings 
- **SiglipVisionModel**: Encodes images into embeddings
- **Embedding Norm and Projection**: Normalizes and projects image embeddings to match text embedding dimensions
- **Image Embedding Population**: Replaces image placeholder tokens with actual image embeddings
- **GemmaModel**: Processes the combined text and image embeddings
- **Sampler**: Generates output tokens based on the model's representations

Sources: [gemma/gemma3_model.py:30-56](), [gemma/gemma3_model.py:142-161]()

## Key Components

### Vision Encoder

The vision encoder is implemented using the SiglipVisionModel, which processes images into embeddings that can be integrated with text embeddings:

```mermaid
flowchart LR
    subgraph "Vision Processing"
        Image["Image Input\n(PIL.Image)"] --> Preproc["Image Preprocessing\n(pan_and_scan)"]
        Preproc --> Patches["Image Patches\n(BxNxCxHxW)"]
        Patches --> Flatten["Flatten\n(B*N)xCxHxW"]
        Flatten --> SiglipVision["SiglipVisionModel"]
        SiglipVision --> RawEmb["Image Embeddings"]
        RawEmb --> Norm["mm_soft_embedding_norm"]
        Norm --> Project["mm_input_projection"]
        Project --> ProcessedEmb["Processed Image Embeddings"]
    end
```

The SiglipVisionModel processes images through several steps:
1. Images are preprocessed and converted to tensors
2. The model extracts visual features from the images
3. The output embeddings are normalized and projected to the text dimension space

Sources: [gemma/gemma3_model.py:102-109]()

### Text-Image Integration

The integration of text and image embeddings happens through a specialized mechanism that replaces placeholder tokens with image embeddings:

```mermaid
flowchart LR
    subgraph "Text-Image Integration"
        TextEmb["Text Embeddings"] --> FindPlaceholders["Identify Image\nPlaceholder Tokens"]
        ImgEmb["Image Embeddings"] --> FilterValid["Filter Valid\nImage Embeddings"]
        
        FindPlaceholders --> Replace["Replace Placeholders\nwith Image Embeddings"]
        FilterValid --> Replace
        
        Replace --> CombinedEmb["Combined Text-Image\nEmbeddings"]
    end
```

The integration process:
1. Identifies valid image embeddings using the image presence mask
2. Locates image placeholder tokens in the text sequence
3. Replaces the embeddings at placeholder positions with the corresponding image embeddings

Sources: [gemma/gemma3_model.py:142-161]()

### Specialized Attention Masks

For multimodal inputs, the model creates specialized attention masks to support proper attention patterns between text and image tokens:

```mermaid
flowchart TD
    InputIds["Input Tokens"] --> ImageMask["Identify Image Tokens"]
    InputIds --> CausalMask["Create Causal Mask"]
    
    ImageMask --> Boundary["Detect Image\nBoundaries"]
    Boundary --> NumberBoundary["Number Image\nPatches"]
    
    NumberBoundary --> BiMask["Create Bidirectional\nAttention for Image Tokens"]
    CausalMask --> CombineMask["Combine with\nCausal Mask"]
    BiMask --> CombineMask
    
    CombineMask --> LocalMask["Apply Sliding\nWindow Constraints"]
    
    LocalMask --> FinalMask["Final Attention Mask"]
```

The attention mask creation:
1. Identifies image token positions in the input sequence
2. Creates boundaries for image token patches
3. Establishes bidirectional attention within image patches (allowing tokens within an image to attend to each other)
4. Combines this with the standard causal mask for text generation
5. Applies sliding window constraints for local attention

Sources: [gemma/gemma3_model.py:163-207]()

## Usage and Inference

### Input Format

Multimodal inputs are provided as sequences containing a mix of strings and PIL Image objects. The model processes these inputs through tokenization and image preprocessing:

```python
prompts = [
    [
        "<start_of_turn>user\n",
        image_object,  # A PIL.Image instance
        "Caption this image. <end_of_turn>\n<start_of_turn>model"
    ]
]
```

The input can contain:
- Text segments as strings
- Image objects (PIL.Image instances)
- Multiple images interleaved with text

Sources: [scripts/run_multimodal.py:143-156](), [scripts/run_multimodal.py:178-193]()

### Inference Process

The inference process for multimodal inputs follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Preprocessor as gemma3_preprocessor
    participant Model as Gemma3ForMultimodalLM
    participant VisionModel as SiglipVisionModel
    participant TextModel as GemmaModel
    
    User->>Preprocessor: Provide text+image prompt
    Preprocessor->>Preprocessor: tokenize_raw_input()
    Preprocessor->>Model: tokenized text, processed images
    
    loop Generation Loop
        Model->>VisionModel: Process image patches
        VisionModel-->>Model: Image embeddings
        Model->>Model: Normalize & project embeddings
        Model->>Model: populate_image_embeddings()
        Model->>TextModel: Forward pass with combined embeddings
        TextModel-->>Model: Next token prediction
        Model->>Model: Update token sequence
    end
    
    Model-->>User: Generated text response
```

During inference:
1. The tokenizer processes text and identifies image placeholder positions
2. Images are processed into patches suitable for the vision model
3. The SiglipVisionModel extracts features from images
4. Image embeddings are normalized and projected to match text dimensions
5. The model integrates image embeddings with text embeddings
6. Generation proceeds through the standard autoregressive process

Sources: [gemma/gemma3_model.py:209-313]()

## Example Use Cases

The `run_multimodal.py` script demonstrates several key use cases for the multimodal capabilities:

| Use Case | Example Input | Description |
|----------|---------------|-------------|
| Text-only generation | Regular text prompt | Standard text generation without images |
| Image captioning | Image + "Caption this image" | Generating descriptions for images |
| Visual question answering | Image + "The name of the animal in the image is" | Answering specific questions about image content |
| Multi-image reasoning | Multiple images + "are similar because?" | Reasoning about relationships between multiple images |

Sources: [scripts/run_multimodal.py:122-193]()

## Implementation Details

### Model Variants

The multimodal capabilities are available in specific Gemma model variants:

| Variant | Description |
|---------|-------------|
| 4b | 4 billion parameter multimodal model |
| 12b | 12 billion parameter multimodal model |
| 27b_v3 | 27 billion parameter Gemma 3 model |

Sources: [scripts/run_multimodal.py:43]()

### Performance Considerations

- Image processing adds computational overhead compared to text-only inference
- The SiglipVisionModel requires additional memory for processing images
- The multimodal model supports the same optimizations as the text-only model, including quantization (through the `quant` flag)

Sources: [scripts/run_multimodal.py:40](), [gemma/gemma3_model.py:44]()

### Code Structure

The multimodal implementation involves several key files:

| File | Purpose |
|------|---------|
| `gemma/gemma3_model.py` | Core implementation of the multimodal model |
| `gemma/siglip_vision_model.py` | Implementation of the vision encoder |
| `gemma/gemma3_preprocessor.py` | Preprocessing for multimodal inputs |
| `scripts/run_multimodal.py` | Script for running multimodal inference |

Sources: [gemma/gemma3_model.py](), [scripts/run_multimodal.py]()

## Limitations

- Multimodal capabilities are currently limited to the Gemma 3 architecture
- The model requires a sliding window size to be specified for proper attention handling
- When processing multiple images, the model has a fixed context length that limits the total number of images and text tokens

Sources: [gemma/gemma3_model.py:38](), [gemma/gemma3_model.py:234-235]()

---

# Page: Gemma 3 Multimodal Model

# Gemma 3 Multimodal Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/config.py](gemma/config.py)
- [gemma/gemma3_model.py](gemma/gemma3_model.py)

</details>



## Purpose and Scope

This document covers the architecture and implementation of the Gemma 3 Multimodal Model in the Gemma PyTorch codebase. The Gemma 3 Multimodal Model extends the Gemma text-only language model to handle both text and image inputs, allowing it to understand and generate text based on visual context. For information about text-only models, see [Core Model](#2.1). For details about the vision model integration, see [Vision Model Integration](#3.2), and for the multimodal preprocessing pipeline, see [Multimodal Preprocessing](#3.3).

## Architecture Overview

The Gemma 3 Multimodal Model extends the base Gemma architecture to process both text and images. It consists of a text language model (Gemma) and a vision encoder (Siglip), with projection layers that connect the two modalities.

```mermaid
graph TD
    subgraph "Gemma3ForMultimodalLM"
        Text["Text Input"] --> Tokenizer["Tokenizer"]
        Image["Image Input"] --> ImgPrep["Image Preprocessing"]
        
        Tokenizer --> TextEmb["Text Token Embedder"]
        ImgPrep --> SiglipVM["SiglipVisionModel"]
        
        SiglipVM --> EmbNorm["mm_soft_embedding_norm"]
        EmbNorm --> ImgProj["mm_input_projection"]
        
        TextEmb --> Combine["populate_image_embeddings"]
        ImgProj --> Combine
        
        Combine --> GemmaM["GemmaModel"]
        GemmaM --> Sampler["Sampler"]
        Sampler --> Output["Text Output"]
    end
```

Sources: [gemma/gemma3_model.py:30-56](), [gemma/gemma3_model.py:142-161]()

## Key Components

### Gemma3ForMultimodalLM

The main class `Gemma3ForMultimodalLM` is the core component that brings together the text and vision models:

```mermaid
classDiagram
    class Gemma3ForMultimodalLM {
        +text_token_embedder: Embedding
        +model: GemmaModel
        +sampler: Sampler
        +siglip_vision_model: SiglipVisionModel
        +mm_soft_embedding_norm: RMSNorm
        +mm_input_projection: Linear
        +forward()
        +generate()
        +populate_image_embeddings()
        +create_attention_mask()
    }
```

Sources: [gemma/gemma3_model.py:30-161]()

### Model Configuration

Gemma 3 Multimodal Models require specific configuration parameters, defined in the `GemmaConfig` class. There are three main variants:

| Variant | Hidden Size | Layers | Attention Heads | KV Heads | Parameters |
|---------|-------------|--------|----------------|----------|------------|
| 4b      | 2560        | 34     | 8              | 4        | ~4 billion |
| 12b     | 3840        | 48     | 16             | 8        | ~12 billion |
| 27b_v3  | 5376        | 62     | 32             | 16       | ~27 billion |

All Gemma 3 Multimodal variants have:
- Architecture: `GEMMA_3`
- Mixed sliding window and global attention pattern
- QK normalization enabled
- Sliding window size of 1024
- Separate rope wave lengths for local and global attention
- Vision configuration for the Siglip model

Sources: [gemma/config.py:212-309]()

## Input Processing Flow

### Text Processing

Text inputs are tokenized and embedded through the following process:

1. Tokenize input text using the tokenizer
2. Convert tokens to embeddings via `text_token_embedder`
3. Scale embeddings by square root of hidden size

### Image Processing

Images are processed through:

1. Image patches are extracted and preprocessed
2. Siglip vision model generates image embeddings
3. Embeddings are normalized with `mm_soft_embedding_norm`
4. Projection to model dimension via `mm_input_projection`

### Multimodal Integration

The core of multimodal integration happens in the `populate_image_embeddings` method:

```mermaid
flowchart TD
    A["hidden_states (text embeddings)"] --> C
    B["image_embeddings"] --> D["Select valid image embeddings"]
    D --> C["Replace image placeholder tokens\n with image embeddings"]
    C --> E["Final integrated embeddings"]
```

The model identifies image placeholder tokens in the input sequence and replaces them with the corresponding image embeddings, creating a unified sequence that contains both text and image information.

Sources: [gemma/gemma3_model.py:142-161]()

## Attention Masking

A key aspect of the multimodal model is its specialized attention masking that enables bidirectional attention within image patches:

```mermaid
graph LR
    subgraph "Attention Mask Creation"
        CM["Create causal mask"] --> BM["Add bidirectional mask\nfor image tokens"]
        BM --> LM["Apply sliding window\nfor local attention"]
    end
```

The masking process:
1. Creates a causal mask (triangle) for standard autoregressive generation
2. Identifies image token patches in the sequence
3. Creates bidirectional attention within each image patch
4. Applies sliding window constraints for local attention layers

This allows tokens within an image patch to attend to each other bidirectionally, while maintaining causal attention for the text.

Sources: [gemma/gemma3_model.py:163-207]()

## Generation Process

The generation process for the Gemma 3 Multimodal model follows these steps:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Model as "Gemma3ForMultimodalLM"
    participant Prep as "Preprocessor"
    participant Attn as "Attention System"
    
    User->>Model: generate(prompts, images)
    Model->>Prep: tokenize_raw_input()
    Note over Prep: Convert text+images to tokens
    Model->>Attn: create_attention_mask()
    Note over Attn: Create masked attention
    loop For each generation step
        Model->>Model: forward()
        Note over Model: Process inputs and predict next token
    end
    Model->>User: Return generated text
```

The `generate` method:
1. Preprocesses the input prompt and images
2. Creates KV caches for efficient generation
3. Creates appropriate attention masks for the sequence
4. Performs autoregressive generation one token at a time
5. Handles the initial prefill phase for efficient processing
6. Decodes the generated token IDs back to text

Sources: [gemma/gemma3_model.py:209-313]()

## Implementation Details

### Vision Model Integration

The Gemma 3 Multimodal model integrates with the Siglip vision model through:

1. The `siglip_vision_model` component processes image patches
2. Output embeddings are normalized with `mm_soft_embedding_norm`
3. A projection layer `mm_input_projection` maps vision embedding dimensions to text embedding dimensions
4. The `populate_image_embeddings` method combines text and image embeddings

Vision processing:
- Each image is split into patches by the preprocessor
- Patches are passed through the Siglip model
- Image presence is tracked through a mask tensor
- Image token placeholders in the text are replaced with image embeddings

Sources: [gemma/gemma3_model.py:97-115]()

### Positional Encoding

Gemma 3 uses Rotary Position Embedding (RoPE) with different wave lengths for local and global attention:

| Attention Type | Wave Length | Purpose |
|----------------|-------------|---------|
| LOCAL_SLIDING  | 10,000      | Local context understanding |
| GLOBAL         | 1,000,000   | Long-range dependencies |

The model also uses a rope scaling factor (defaults to 8) for global attention, which helps with handling long sequences.

Sources: [gemma/gemma3_model.py:57-69](), [gemma/config.py:230-240]()

### Attention Pattern

The Gemma 3 Multimodal model uses a mixed attention pattern:

```mermaid
graph TD
    subgraph "Layer Pattern Repeats"
        L1["Local Sliding Attention"] --> L2["Local Sliding Attention"]
        L2 --> L3["Local Sliding Attention"]
        L3 --> L4["Local Sliding Attention"]
        L4 --> L5["Local Sliding Attention"]
        L5 --> G["Global Attention"]
        G --> L1
    end
```

This 5-local + 1-global pattern repeats throughout the model layers, balancing efficiency with the ability to capture long-range dependencies.

Sources: [gemma/config.py:222-229]()

## Model Loading

The model supports loading weights from single files or sharded weights:

```mermaid
flowchart TD
    A["load_weights(model_path)"] --> B{"Is model_path a file?"}
    B -->|Yes| C["Load single weights file"]
    B -->|No| D["Load index.json"]
    D --> E["Iterate through shards"]
    E --> F["Load each shard"]
    F --> G["Apply weights to model"]
```

For sharded weights, the model:
1. Loads an index file that maps parameters to shards
2. Iteratively loads each shard
3. Applies weights to the model components
4. Cleans up memory after each shard

Sources: [gemma/gemma3_model.py:315-334]()

## Key Classes and Their Relationships

```mermaid
graph TD
    GC["GemmaConfig"] --> G3MM["Gemma3ForMultimodalLM"]
    SVC["SiglipVisionModelConfig"] --> GC
    
    G3MM --> SVM["SiglipVisionModel"]
    G3MM --> GM["GemmaModel"]
    G3MM --> Tok["Tokenizer"]
    G3MM --> Emb["Embedding (text_token_embedder)"]
    G3MM --> Samp["Sampler"]
    G3MM --> RMS["RMSNorm (mm_soft_embedding_norm)"]
    G3MM --> Lin["Linear (mm_input_projection)"]
    
    G3PP["gemma3_preprocessor"] --> G3MM
```

Sources: [gemma/gemma3_model.py:30-56](), [gemma/config.py:95]()

## Usage Example

To use the Gemma 3 Multimodal model, you would typically:

1. Initialize the model with the appropriate configuration
2. Load the pre-trained weights
3. Prepare text and image inputs
4. Call the `generate` method to get responses

For detailed usage instructions, see [Multimodal Inference](#4.3).

## Conclusion

The Gemma 3 Multimodal Model extends the base Gemma architecture to process both text and image inputs. It uses the Siglip vision model for image encoding and integrates these encodings with text embeddings through specialized projection layers and attention mechanisms. The model supports multiple variants with different parameter sizes and uses a mix of local sliding and global attention to efficiently process multimodal inputs.

---

# Page: Vision Model Integration

# Vision Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/gemma3_model.py](gemma/gemma3_model.py)
- [gemma/siglip_vision/config.py](gemma/siglip_vision/config.py)
- [gemma/siglip_vision/siglip_vision_model.py](gemma/siglip_vision/siglip_vision_model.py)

</details>



This document explains how the Siglip vision model is integrated with the Gemma language model to create the multimodal capabilities in Gemma 3. It covers the architecture of the vision encoder, the integration mechanisms between vision and language components, and how image embeddings are processed and combined with text embeddings during inference.

For information about the overall Gemma 3 multimodal model architecture, see [Gemma 3 Multimodal Model](#3.1). For details on preprocessing multimodal inputs, see [Multimodal Preprocessing](#3.3).

## 1. Architecture Overview

The vision model integration in Gemma 3 connects the SiglipVision encoder with the Gemma language model through a series of projection and normalization layers. The architecture enables the model to process images alongside text and generate contextually relevant responses that incorporate visual information.

```mermaid
flowchart TD
    subgraph "Vision Processing"
        ImageInput["Image Input"] --> SiglipVision["SiglipVisionModel"]
        SiglipVision --> EmbNorm["mm_soft_embedding_norm"]
        EmbNorm --> Projection["mm_input_projection"]
    end

    subgraph "Text Processing"
        TextInput["Text Input"] --> Tokenizer["Tokenizer"]
        Tokenizer --> TextEmbedder["text_token_embedder"]
    end

    subgraph "Integration"
        Projection --> PopulateEmb["populate_image_embeddings()"]
        TextEmbedder --> PopulateEmb
        PopulateEmb --> GemmaModel["GemmaModel"]
    end

    GemmaModel --> Sampler["Sampler"]
    Sampler --> Output["Generated Text"]
```

Sources: [gemma/gemma3_model.py:30-56](), [gemma/gemma3_model.py:102-115]()

## 2. Siglip Vision Model Architecture

The Siglip vision model is a transformer-based encoder that processes images into embeddings that can be integrated with text representations. It follows a design similar to Vision Transformers (ViT) but with architecture specifics optimized for multimodal integration.

```mermaid
flowchart TD
    Input["Pixel Values\n(Bx3x896x896)"] --> PatchEmb["patch_embedding\n(Conv2D with 14x14 patches)"]
    PatchEmb --> Flatten["Flatten to Sequence"]
    Flatten --> AddPos["Add Position Embeddings"]
    
    AddPos --> EncoderBlocks["Encoder Blocks (x27)"]
    
    subgraph "Encoder Block"
        LN1["Layer Norm"] --> Attn["SiglipAttention"]
        Attn --> ResConn1["Residual Connection"]
        ResConn1 --> LN2["Layer Norm"]
        LN2 --> MLP["SiglipMLP"]
        MLP --> ResConn2["Residual Connection"]
    end
    
    EncoderBlocks --> FinalNorm["Final Layer Norm"]
    FinalNorm --> AvgPool["Average Pooling\n(4x4 -> 16x16 grid)"]
    AvgPool --> Output["Image Embeddings\n(Bx256x1152)"]
```

Sources: [gemma/siglip_vision/siglip_vision_model.py:150-203](), [gemma/siglip_vision/siglip_vision_model.py:23-43]()

### 2.1 Key Components of Siglip Vision Model

The Siglip vision model consists of the following key components:

1. **Patch Embedding**: Converts the input image into a sequence of patch embeddings using a convolutional layer
2. **Position Embedding**: Adds position information to the patch embeddings
3. **Encoder Blocks**: 27 transformer encoder blocks with self-attention and MLP layers
4. **Final Layer Norm**: Normalizes the encoder output
5. **Average Pooling**: Reduces the spatial dimensions to create a more compact representation

| Component | Configuration | Description |
|-----------|---------------|-------------|
| Input Image | 896×896 pixels, 3 channels | Standard RGB image input |
| Patch Size | 14×14 | Size of image patches processed by the vision model |
| Embedding Dimension | 1152 | Dimension of the embedding vectors |
| Number of Encoder Layers | 27 | Depth of the transformer encoder |
| Number of Attention Heads | 16 | Number of attention heads in each encoder block |
| Intermediate MLP Size | 4304 | Dimension of the MLP hidden layer |
| Output Sequence Length | 256 | Number of output embedding vectors |

Sources: [gemma/siglip_vision/config.py:22-59](), [gemma/siglip_vision/siglip_vision_model.py:157-182]()

## 3. Integration Mechanism

The integration between the vision and language models occurs through several specialized components in the `Gemma3ForMultimodalLM` class:

### 3.1 Embedding Normalization and Projection

After the vision model processes images into embeddings, these embeddings undergo:

1. **Normalization**: The `mm_soft_embedding_norm` applies RMS normalization to the image embeddings.
2. **Projection**: The `mm_input_projection` projects the normalized image embeddings into the same dimension as the text embeddings.

```python
# Apply normalization and projection to image embeddings
image_embeddings = self.siglip_vision_model(flattened_input)  # (B*N) x U x D
image_embeddings = self.mm_soft_embedding_norm(image_embeddings)  # (B*N) x U x D
image_embeddings = self.mm_input_projection(image_embeddings)  # (B*N) x U x model_dim
```

Sources: [gemma/gemma3_model.py:51-55](), [gemma/gemma3_model.py:107-109]()

### 3.2 Image Embedding Population

The `populate_image_embeddings` method replaces text token embeddings with image embeddings at positions marked by special image placeholder tokens:

```mermaid
flowchart TD
    Hidden["hidden_states\n(Text Embeddings)"] --> FindPlaceholders["Find Image Placeholder Tokens"]
    ImageEmb["image_embeddings"] --> FilterValid["Filter Valid Images"]
    
    FindPlaceholders --> Replace["Replace Placeholders\nwith Image Embeddings"]
    FilterValid --> Replace
    
    Replace --> Output["Combined Embeddings"]
```

Sources: [gemma/gemma3_model.py:142-161]()

The implementation involves:
1. Identifying valid image embeddings using `image_presence_mask`
2. Locating placeholder tokens in the input sequence (tokens with ID equal to `tokenizer.image_token_placeholder_id`)
3. Replacing the placeholder token embeddings with the corresponding image embeddings

## 4. Attention Mask Creation for Vision-Language Integration

A critical aspect of the integration is the creation of specialized attention masks that enable image tokens to attend to each other bidirectionally while maintaining the causal attention pattern for text tokens.

```mermaid
flowchart TD
    Inputs["Input IDs"] --> CreateCausal["Create Causal Mask"]
    Inputs --> FindImage["Find Image Token Positions"]
    
    FindImage --> NumberPatches["Number Image Patches"]
    NumberPatches --> CreateBi["Create Bidirectional\nMask for Image Tokens"]
    
    CreateCausal --> CombineMasks["Combine Masks\n(OR operation)"]
    CreateBi --> CombineMasks
    
    CombineMasks --> FinalMask["Final Attention Mask"]
    CombineMasks --> CreateLocal["Create Local\nAttention Mask"]
```

Sources: [gemma/gemma3_model.py:163-207]()

The process involves:
1. Creating a standard causal mask where each token can only attend to itself and previous tokens
2. Identifying image token positions and grouping them into patches
3. Creating a bidirectional mask for tokens within the same image patch
4. Combining these masks to allow bidirectional attention within image patches while maintaining causal attention elsewhere
5. Creating a local attention mask for the sliding window attention mechanism

## 5. Inference Flow

During inference, the integrated model processes both text prompts and images to generate text responses. The process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Preprocessor as gemma3_preprocessor
    participant VisionModel as SiglipVisionModel
    participant Tokenizer
    participant MultimodalModel as Gemma3ForMultimodalLM
    
    User->>Preprocessor: prompts (text + images)
    Preprocessor->>Tokenizer: Process text
    Preprocessor->>VisionModel: Process images
    
    Tokenizer->>MultimodalModel: token_ids
    VisionModel->>MultimodalModel: image_embeddings
    
    loop For each generation step
        MultimodalModel->>MultimodalModel: Forward pass with text and image inputs
        MultimodalModel->>MultimodalModel: Generate next token
    end
    
    MultimodalModel->>Tokenizer: Generated token IDs
    Tokenizer->>User: Decoded text response
```

Sources: [gemma/gemma3_model.py:209-313]()

Key steps in the inference process:
1. **Preprocessing**: Text and images are processed using the appropriate preprocessors
2. **Initial Forward Pass**: The model performs a forward pass with both text token embeddings and image embeddings
3. **Embedding Integration**: Image embeddings are integrated with text embeddings using the `populate_image_embeddings` method
4. **Token Generation**: The model generates the next token based on both the text and image context
5. **Subsequent Steps**: After the first step, image embeddings are no longer needed as they are already stored in the KV cache

## 6. Implementation Details

### 6.1 Model Construction

The vision components are initialized as part of the `Gemma3ForMultimodalLM` constructor:

```python
# Initialize the vision model
self.siglip_vision_model = siglip_vision_model.SiglipVisionModel(config.vision_config)
# Initialize normalization and projection layers
self.mm_soft_embedding_norm = gemma_model.RMSNorm(config.vision_config.embedding_dim, 
                                                 eps=config.rms_norm_eps)
self.mm_input_projection = gemma_model.Linear(config.vision_config.embedding_dim, 
                                             config.hidden_size, config.quant)
```

Sources: [gemma/gemma3_model.py:47-55]()

### 6.2 Configuration Requirements

For the vision model integration to work properly, the Gemma configuration must include:

1. A `vision_config` field specifying the SiglipVisionModelConfig
2. The `architecture` must be set to `gemma_config.Architecture.GEMMA_3`
3. A `rope_wave_length` must be provided for the RoPE positional encoding
4. A `sliding_window_size` must be defined for local attention

Sources: [gemma/gemma3_model.py:38-58](), [gemma/gemma3_model.py:232-234]()

This integration enables Gemma 3 to process images and text together, creating a powerful multimodal language model capable of understanding and generating text based on both textual and visual inputs.

---

# Page: Multimodal Preprocessing

# Multimodal Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/gemma3_preprocessor.py](gemma/gemma3_preprocessor.py)
- [gemma/siglip_vision/pan_and_scan.py](gemma/siglip_vision/pan_and_scan.py)
- [gemma/siglip_vision/preprocessor.py](gemma/siglip_vision/preprocessor.py)

</details>



## Purpose and Scope

This document details the preprocessing pipeline for multimodal inputs in the Gemma PyTorch implementation, focusing specifically on preparing mixed text and image inputs for the Gemma3 multimodal model. The preprocessing system transforms raw user inputs (text strings and images) into token sequences and tensor representations suitable for model consumption.

For information about the Gemma3 multimodal model architecture, see [Gemma 3 Multimodal Model](#3.1). For details on the vision model integration, see [Vision Model Integration](#3.2).

## Preprocessing Pipeline Overview

The multimodal preprocessing pipeline in Gemma PyTorch consists of several key stages that transform raw user inputs into structured data ready for model inference.

```mermaid
flowchart TD
    subgraph "Input Layer"
        RawInput["Raw User Input"]
        TextInput["Text Input"] 
        ImageInput["Image Input"]
    end

    subgraph "Preprocessing Layer"
        PanScan["pan_and_scan()"]
        SiglipPreproc["siglip_vision_preprocessor()"]
        Tokenization["Tokenizer"]
    end

    subgraph "Integration Layer"
        TokenIDs["Token IDs"]
        ImageTensors["Image Tensors"]
        TokenizeRawInput["tokenize_raw_input()"]
    end

    subgraph "Output"
        ProcessedBatch["Processed Batch"]
    end

    RawInput --> gemma3_input_preprocessor
    gemma3_input_preprocessor --> TextInput
    gemma3_input_preprocessor --> ImageInput
    
    ImageInput --> PanScan
    PanScan --> SiglipPreproc
    TextInput --> Tokenization
    
    SiglipPreproc --> ImageTensors
    Tokenization --> TokenIDs
    
    TokenIDs --> TokenizeRawInput
    ImageTensors --> TokenizeRawInput
    
    TokenizeRawInput --> ProcessedBatch
```

Sources: [gemma/gemma3_preprocessor.py:31-60](), [gemma/gemma3_preprocessor.py:72-206]()

## Input Preprocessing System

### Raw Input Handling

The `gemma3_input_preprocessor` function serves as the entry point for processing user inputs. It accepts a sequence of mixed content (text strings and PIL.Image objects) and processes each element based on its type.

```mermaid
flowchart TD
    Input["raw_user_prompt\n(mix of text and images)"] --> Preprocessor["gemma3_input_preprocessor()"]
    
    Preprocessor --> IsImage{"Is element\nan image?"}
    
    IsImage -- "Yes" --> ImageProcessing["Process image"]
    IsImage -- "No" --> TextProcessing["Keep text as-is"]
    
    ImageProcessing --> PanScan["Apply pan_and_scan()\nfor potential crops"]
    PanScan --> MultipleImages{"Multiple\ncrops?"}
    
    MultipleImages -- "Yes" --> AddCropPrefix["Add crop prefix text"]
    MultipleImages -- "No" --> SingleImage["Include single image"]
    
    AddCropPrefix --> AddOriginal["Add original image"]
    AddOriginal --> AddFillerText["Add crop filler text"]
    AddFillerText --> AddCrops["Add cropped images"]
    
    SingleImage --> Output["preprocessed_input"]
    AddCrops --> Output
    TextProcessing --> Output
```

Sources: [gemma/gemma3_preprocessor.py:31-60]()

### Image Preprocessing

Image preprocessing involves two primary components:

1. **Pan and Scan Image Cropping**: For large or high-aspect-ratio images, the system creates multiple crops to help the model focus on different regions of the image.

2. **Siglip Vision Preprocessing**: Converts images to tensors with proper normalization for the vision model.

#### Pan and Scan Algorithm

The pan and scan algorithm creates crops of images based on their aspect ratio:

```mermaid
flowchart TD
    Input["Input Image"] --> AspectRatio{"Aspect Ratio Check"}
    
    AspectRatio -- "Square or near-square\n(ratio < 1.5)" --> Return["Return original image"]
    AspectRatio -- "Landscape\n(width > height)" --> HorizontalCrops["Calculate horizontal crops"]
    AspectRatio -- "Portrait\n(height > width)" --> VerticalCrops["Calculate vertical crops"]
    
    HorizontalCrops --> SizeTooSmall1{"Crop size\n< min_crop_size?"}
    VerticalCrops --> SizeTooSmall2{"Crop size\n< min_crop_size?"}
    
    SizeTooSmall1 -- "Yes" --> Return
    SizeTooSmall1 -- "No" --> GenerateHCrops["Generate horizontal crops"]
    
    SizeTooSmall2 -- "Yes" --> Return
    SizeTooSmall2 -- "No" --> GenerateVCrops["Generate vertical crops"]
    
    GenerateHCrops --> Output["Cropped Images"]
    GenerateVCrops --> Output
```

Sources: [gemma/siglip_vision/pan_and_scan.py:22-126]()

#### Siglip Vision Preprocessing

This component handles image normalization and conversion to tensors for the vision model:

```mermaid
flowchart LR
    Input["PIL Image"] --> Resize["Resize to target\nimage_size"]
    Resize --> Convert["Convert to\nnumpy array"]
    Convert --> Normalize["Normalize pixels\n(0-1 range)"]
    Normalize --> Tensor["Convert to\nPyTorch tensor"]
    Tensor --> Permute["Permute channels\n(C,H,W format)"]
    Permute --> StandardNormalize["Standardize with\nmean & std values"]
    StandardNormalize --> Clamp["Clamp values\nto [-1,1]"]
    Clamp --> Output["Processed\nImage Tensor"]
```

Sources: [gemma/siglip_vision/preprocessor.py:30-65]()

## Tokenization and Input Preparation

The `tokenize_raw_input` function is the core component that:
1. Preprocesses a batch of raw inputs
2. Tokenizes text elements
3. Inserts special tokens for image placeholders
4. Pads sequences to consistent lengths
5. Creates properly formatted tensors for model input

The process includes handling of special tokens:
- `boi_id`: Beginning of image token
- `eoi_id`: End of image token
- `image_token_placeholder_id`: Placeholder for image tokens

```mermaid
flowchart TD
    subgraph "Input Processing"
        RawInput["raw_input"]
        Preprocess["gemma3_batch_input_preprocessor"]
        RawInput --> Preprocess
        Preprocess --> ProcessedBatch["preprocessed_batch"]
    end
    
    subgraph "Tokenization Process"
        ProcessedBatch --> ForEachPrompt["For each prompt in batch"]
        ForEachPrompt --> AddBOS["Add BOS token"]
        AddBOS --> ForEachElement["For each element"]
        
        ForEachElement --> ElementType{"Element type?"}
        ElementType -- "Text" --> TokenizeText["Tokenize text"]
        ElementType -- "Image" --> HandleImage["Handle image"]
        
        HandleImage --> AddNewlines["Add newline tokens"]
        AddNewlines --> AddBOI["Add BOI token"]
        AddBOI --> AddPlaceholders["Add image placeholder tokens"]
        AddPlaceholders --> AddEOI["Add EOI token"]
        AddEOI --> AddEndNewlines["Add ending newlines"]
        
        TokenizeText --> CollectTokens["Collect token IDs"]
        AddEndNewlines --> CollectTokens
        
        CollectTokens --> StoreImages["Store image tensors"]
    end
    
    subgraph "Padding and Batching"
        StoreImages --> PadTokens["Pad token sequences"]
        PadTokens --> PadImages["Pad image batches"]
        PadImages --> CreateTensors["Create tensor batches"]
    end
    
    CreateTensors --> OutputDict["Output dictionary\n- user_input_token_ids\n- image_batch\n- batch_size\n- metadata"]
```

Sources: [gemma/gemma3_preprocessor.py:72-206]()

## Usage Example

The multimodal preprocessing pipeline is typically used as follows:

1. Create a list of mixed text and image inputs
2. Pass this list to the tokenization function along with the model configuration
3. Use the resulting tensor dictionary as input to the Gemma3 model

```
Input: [text_1, image_1, text_2, image_2, ...]
Output: {
    "user_input_token_ids": tensor of shape [batch_size, max_seq_len],
    "image_batch": tensor of shape [batch_size, max_num_images, C, H, W],
    "image_presence_mask": tensor of shape [batch_size, max_num_images],
    "batch_size": integer,
    "min_prompt_len": integer,
    "max_prompt_len": integer,
    "max_seq_len": integer
}
```

Sources: [gemma/gemma3_preprocessor.py:63-69](), [gemma/gemma3_preprocessor.py:195-206]()

## Key Components and Parameters

### Preprocessor Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `gemma3_input_preprocessor` | Processes individual inputs (text/images) | `raw_user_prompt`: List of strings and images |
| `gemma3_batch_input_preprocessor` | Processes batches of inputs | `raw_input`: Batch of mixed inputs |
| `tokenize_raw_input` | Converts preprocessed inputs to token IDs and tensors | `tokenizer_obj`, `raw_input`, `config`, `output_len`, `device` |
| `pan_and_scan` | Creates image crops for better vision understanding | `img`, `min_crop_size`, `max_num_crops` |
| `preprocess_images_for_siglip_vision` | Converts images to normalized tensors | `images`, `image_size` |

Sources: [gemma/gemma3_preprocessor.py:31-206](), [gemma/siglip_vision/pan_and_scan.py:22-33](), [gemma/siglip_vision/preprocessor.py:30-65]()

### Important Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `CROPPED_IMAGE_PREFIX` | "here is the original image" | Text prefix for cropped images |
| `CROPPED_IMAGE_FILLER` | "and here are some crops to help you see better" | Text separator between original and crops |
| `DEFAULT_IMAGE_SIZE` | 896 | Default size for image processing |
| `_IMAGE_MEAN` | [0.5, 0.5, 0.5] | Mean values for image normalization |
| `_IMAGE_STD` | [0.5, 0.5, 0.5] | Standard deviation values for normalization |

Sources: [gemma/gemma3_preprocessor.py:27-28](), [gemma/siglip_vision/preprocessor.py:25-26]()

---

# Page: Usage & Inference

# Usage & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run.py](scripts/run.py)
- [scripts/run_multimodal.py](scripts/run_multimodal.py)
- [scripts/run_xla.py](scripts/run_xla.py)

</details>



This document provides technical guidance on using the Gemma PyTorch models for inference across different hardware targets and model capabilities. It covers text generation with standard PyTorch, accelerated inference with PyTorch/XLA, and multimodal inference with both text and image inputs.

For details about the model architecture itself, see [Model Architecture](#2). For deployment options, see [Deployment](#5).

## General Inference Workflow

All inference methods in the Gemma PyTorch implementation follow a similar overall pattern, with specific optimizations for different hardware targets and capabilities.

```mermaid
sequenceDiagram
    participant User
    participant Script as "Run Script"
    participant Config as "GemmaConfig"
    participant Model as "GemmaModel"
    participant Tokenizer
    
    User->>Script: Execute with arguments
    Script->>Config: get_model_config(variant)
    Config-->>Script: model_config
    
    Script->>Model: Initialize(model_config)
    Script->>Model: load_weights(ckpt_path)
    
    Script->>Tokenizer: Create tokenizer
    
    Script->>Tokenizer: encode(prompt)
    Tokenizer-->>Script: token_ids
    
    loop For each position in output_len
        Script->>Model: forward(input_tokens, kv_cache, etc.)
        Model-->>Script: next_token_id, updated_kv_cache
        Script->>Script: Update token_ids with next_token
    end
    
    Script->>Tokenizer: decode(generated_tokens)
    Tokenizer-->>Script: output_text
    Script->>User: Display generated text
```

Sources: [scripts/run.py:68-94](), [scripts/run_xla.py:52-202]()

## Text Generation with PyTorch

The standard PyTorch implementation provides inference capabilities for text-only models on both CPU and CUDA-enabled GPUs. This implementation is contained in the `scripts/run.py` file.

### PyTorch Inference Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Text Prompt"]
        GeneratedText["Generated Text Output"]
    end
    
    subgraph "Code Entity Space"
        RunPy["run.py"]
        Tokenizer["Tokenizer.encode()/.decode()"]
        GemmaConfig["config.get_model_config()"]
        ModelClass["GemmaForCausalLM"]
        GenerateMethod["model.generate()"]
        
        RunPy --> GemmaConfig
        RunPy --> ModelClass
        RunPy --> Tokenizer
        ModelClass --> GenerateMethod
    end
    
    Prompt --> RunPy
    RunPy --> GeneratedText
```

Sources: [scripts/run.py:68-94]()

### Usage Example

```bash
python scripts/run.py \
  --device=cpu \  # or cuda for GPU
  --ckpt=/path/to/checkpoint \
  --variant=7b \  # model size variant
  --output_len=20 \
  --prompt="The meaning of life is"
```

### Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--ckpt` | str | Path to the checkpoint file | Required |
| `--variant` | str | Model variant (e.g., "1b", "2b", "7b", "9b", "27b") | "4b" |
| `--device` | str | Device to run on ("cpu" or "cuda") | "cpu" |
| `--output_len` | int | Length of generated output in tokens | 10 |
| `--seed` | int | Random seed for reproducibility | 12345 |
| `--quant` | bool | Whether to use int8 quantization | False |
| `--prompt` | str | Input prompt for generation | "What are large language models?" |

Sources: [scripts/run.py:26-35]()

### Implementation Details

The PyTorch implementation follows these key steps:

1. **Configuration Loading**: Loads model configuration using `config.get_model_config(variant)`
2. **Model Initialization**: Creates the model with `GemmaForCausalLM(model_config)`
3. **Weight Loading**: Loads the weights using `model.load_weights(ckpt_path)`
4. **Generation**: Calls the model's `generate` method which handles tokenization, inference, and detokenization

Sources: [scripts/run.py:68-94]()

## XLA Inference

The XLA implementation (`scripts/run_xla.py`) provides optimized inference for TPUs and XLA-compatible GPUs. It leverages PyTorch/XLA and model parallelism for efficient execution on these accelerators.

### XLA Inference Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Text Prompt"]
        GeneratedText["Generated Text Output"]
    end
    
    subgraph "Code Entity Space"
        RunXLA["run_xla.py"]
        Tokenizer["Tokenizer"]
        GemmaConfig["GemmaConfig"]
        XLAModel["GemmaForCausalLM"]
        ModelParallel["xla_model_parallel"]
        KVCache["Key-Value Cache"]
        
        RunXLA --> GemmaConfig
        RunXLA --> XLAModel
        RunXLA --> Tokenizer
        RunXLA --> ModelParallel
        RunXLA --> KVCache
        
        subgraph "Model Parallelism"
            ParallelEmbed["ParallelEmbedding"]
            ColumnLinear["ColumnParallelLinear"]
            RowLinear["RowParallelLinear"]
            CommPrimitives["Communication Primitives"]
            
            ParallelEmbed --> CommPrimitives
            ColumnLinear --> CommPrimitives
            RowLinear --> CommPrimitives
        end
        
        ModelParallel --> ParallelEmbed
        ModelParallel --> ColumnLinear
        ModelParallel --> RowLinear
    end
    
    Prompt --> RunXLA
    RunXLA --> GeneratedText
```

Sources: [scripts/run_xla.py]()

### Usage Examples

**For TPU:**
```bash
docker run -t --rm \
    --shm-size 4gb \
    -e PJRT_DEVICE=TPU \
    -v ${CKPT_PATH}:/tmp/ckpt \
    ${DOCKER_URI} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

**For GPU with XLA:**
```bash
docker run -t --rm --privileged \
    --shm-size=16g --net=host --gpus all \
    -e USE_CUDA=1 \
    -e PJRT_DEVICE=CUDA \
    -v ${CKPT_PATH}:/tmp/ckpt \
    ${DOCKER_URI} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

### Parameters

The XLA script supports the same parameters as the standard PyTorch script:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--ckpt` | str | Path to the checkpoint file | Required |
| `--variant` | str | Model variant | "2b" |
| `--output_len` | int | Length of generated output | 4 |
| `--seed` | int | Random seed for reproducibility | 12345 |
| `--quant` | bool | Whether to use quantization | False |
| `--prompt` | str | Input prompt for generation | "The meaning of life is" |

Sources: [scripts/run_xla.py:255-264]()

### Key XLA Implementation Details

The XLA implementation has several important distinctions:

1. **Model Parallelism**: Uses the `xla_model_parallel` module to distribute model computation across multiple devices:
   ```python
   rank = xla_model_parallel.get_model_parallel_rank()
   world_size = xla_model_parallel.get_model_parallel_world_size()
   ```

2. **Explicit KV Cache Management**: Manually creates and manages the key-value caches:
   ```python
   kv_caches = []
   for _ in range(model_config.num_hidden_layers):
       k_cache = torch.zeros(...)
       v_cache = torch.zeros(...)
       kv_caches.append((k_cache, v_cache))
   ```

3. **XLA Computation Boundaries**: For TPU, explicitly marks computational steps:
   ```python
   if not USE_CUDA:
       xm.mark_step()
   ```

Sources: [scripts/run_xla.py:73-186]()

## Multimodal Inference

The multimodal implementation (`scripts/run_multimodal.py`) supports both text and image inputs for Gemma 3 multimodal models. This allows for tasks like image captioning, visual question answering, and multi-image reasoning.

### Multimodal Inference Architecture

```mermaid
graph TD
    subgraph "Natural Language & Visual Space"
        TextInput["Text Input"]
        ImageInput["Image Input"]
        GeneratedOutput["Generated Text Output"]
    end
    
    subgraph "Code Entity Space"
        RunMultimodal["run_multimodal.py"]
        GemmaConfig["config.get_model_config()"]
        Gemma3Model["Gemma3ForMultimodalLM"]
        ImageProcessing["Image Preprocessing"]
        SiglipVision["SiglipVisionModel"]
        
        RunMultimodal --> GemmaConfig
        RunMultimodal --> Gemma3Model
        
        subgraph "Multimodal Processing"
            ImageProcessing --> PanAndScan["pan_and_scan()"]
            PanAndScan --> SiglipPreproc["siglip_vision_preprocessor()"]
            SiglipPreproc --> SiglipVision
            SiglipVision --> ImageProjection["mm_input_projection"]
            ImageProjection --> EmbeddingNorm["mm_soft_embedding_norm"]
            EmbeddingNorm --> PopulateEmb["populate_image_embeddings"]
        end
        
        Gemma3Model --> ImageProcessing
    end
    
    TextInput --> RunMultimodal
    ImageInput --> RunMultimodal
    RunMultimodal --> GeneratedOutput
```

Sources: [scripts/run_multimodal.py]()

### Usage Example

```bash
python scripts/run_multimodal.py \
  --device=cuda \
  --ckpt=/path/to/checkpoint \
  --variant=4b \
  --output_len=20
```

### Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--ckpt` | str | Path to the checkpoint file | Required |
| `--variant` | str | Model variant (e.g., "4b", "12b", "27b_v3") | "4b" |
| `--device` | str | Device to run on ("cpu" or "cuda") | "cpu" |
| `--output_len` | int | Length of generated output | 10 |
| `--seed` | int | Random seed for reproducibility | 12345 |
| `--quant` | bool | Whether to use quantization | False |

Sources: [scripts/run_multimodal.py:31-40]()

### Multimodal Input Examples

The multimodal script supports several input patterns:

1. **Text-only generation**:
   ```python
   result = model.generate(
       [
           [
               '<start_of_turn>user The capital of Italy is?<end_of_turn>\n<start_of_turn>model'
           ],
           # Multiple prompts can be batched
       ],
       device,
       output_len=_OUTPUT_LEN.value,
   )
   ```

2. **Single image with text**:
   ```python
   result = model.generate(
       [[
           '<start_of_turn>user\n',
           image['cow_in_beach'],  # PIL Image object
           'The name of the animal in the image is <end_of_turn>\n<start_of_turn>model',
       ]],
       device,
       output_len=_OUTPUT_LEN.value,
   )
   ```

3. **Multiple images with interleaved text**:
   ```python
   result = model.generate(
       [[
           '<start_of_turn>user\nThis image',
           image['lilly'],  # First PIL Image object
           'and this image',
           image['sunflower'],  # Second PIL Image object
           'are similar because? <end_of_turn>\n<start_of_turn>model',
       ]],
       device,
       output_len=_OUTPUT_LEN.value,
   )
   ```

Sources: [scripts/run_multimodal.py:122-193]()

## Available Model Variants

Gemma offers various model sizes and capabilities across three model families:

| Family | Variant | Parameters | Type | Supported Hardware |
|--------|---------|------------|------|-------------------|
| Gemma 3 | 1b | 1 billion | Text only | CPU, GPU, TPU |
| Gemma 3 | 4b | 4 billion | Multimodal | CPU, GPU, TPU |
| Gemma 3 | 12b | 12 billion | Multimodal | CPU, GPU, TPU |
| Gemma 3 | 27b_v3 | 27 billion | Multimodal | CPU, GPU, TPU |
| Gemma 2 | 2b-v2 | 2 billion | Text only | CPU, GPU, TPU |
| Gemma 2 | 9b | 9 billion | Text only | CPU, GPU, TPU |
| Gemma 2 | 27b | 27 billion | Text only | CPU, GPU, TPU |
| Gemma | 2b | 2 billion | Text only | CPU, GPU, TPU |
| Gemma | 7b | 7 billion | Text only | CPU, GPU, TPU |

Sources: [README.md:37-44]()

## Checkpoint Loading

All inference methods require a path to the model checkpoint. Checkpoints can be downloaded from:

- [Kaggle](https://www.kaggle.com/models/google/gemma-3/pyTorch)
- [Hugging Face Hub](https://huggingface.co/models?other=gemma_torch)

For programmatic downloading from Hugging Face:

```bash
huggingface-cli download google/gemma-3-4b-it-pytorch
```

Sources: [README.md:21-34]()

## Additional Options

### Quantization

All inference scripts support quantization with the `--quant` flag, which enables int8 quantization for reduced memory usage:

```bash
python scripts/run.py --quant --ckpt=/path/to/checkpoint
```

Sources: [scripts/run.py:34](), [scripts/run_xla.py:263](), [scripts/run_multimodal.py:40]()

---

# Page: Text Generation with PyTorch

# Text Generation with PyTorch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/model.py](gemma/model.py)
- [scripts/run.py](scripts/run.py)

</details>



This document describes how to perform text generation using the Gemma PyTorch implementation. It focuses on using the standard PyTorch API for text-only inference. For XLA acceleration, refer to [XLA Inference](#4.2), and for handling text and image inputs, see [Multimodal Inference](#4.3).

## Overview of Text Generation Process

Text generation with Gemma follows a standard autoregressive process where the model predicts the next token based on all previously generated tokens. The implementation has two main interfaces:

1. A command-line interface through `scripts/run.py`
2. A programmatic interface via the `generate` method in the `GemmaForCausalLM` class

```mermaid
flowchart TD
    User["User"]
    CLI["Command Line Interface\n(scripts/run.py)"]
    API["Python API\n(model.generate())"]
    Model["GemmaForCausalLM"]
    Tokenizer["Tokenizer"]
    Sampler["Sampler"]
    
    User -->|"Prompt + Parameters"| CLI
    User -->|"Prompt + Parameters"| API
    CLI -->|"Initializes"| Model
    API -->|"Calls"| Model
    Model -->|"Encodes prompt"| Tokenizer
    Model -->|"Processes tokens"| Model
    Model -->|"Samples next token"| Sampler
    Model -->|"Decodes tokens"| Tokenizer
    Model -->|"Generated text"| User
```

Sources: [gemma/model.py:622-735](), [scripts/run.py:68-95]()

## Setting Up for Text Generation

### Model Initialization

To generate text with Gemma, you need to:

1. Initialize the model configuration
2. Create the model instance
3. Load pre-trained weights
4. Move the model to the appropriate device

```mermaid
sequenceDiagram
    participant User
    participant Config as "GemmaConfig"
    participant Model as "GemmaForCausalLM"
    
    User->>Config: get_model_config(variant)
    Config-->>User: model_config
    User->>Model: GemmaForCausalLM(model_config)
    User->>Model: load_weights(ckpt_path)
    User->>Model: to(device).eval()
    Note over Model: Model ready for inference
```

Sources: [scripts/run.py:69-85]()

## Command Line Interface

The simplest way to run text generation is using the provided command-line script:

```
python scripts/run.py --ckpt=/path/to/checkpoint --variant=2b --device=cpu --output_len=100 --prompt="Your prompt here"
```

### Command Line Arguments

| Argument | Description | Default | Example |
|----------|-------------|---------|---------|
| `--ckpt` | Path to model checkpoint | Required | `--ckpt=/path/to/checkpoint` |
| `--variant` | Model variant/size | `4b` | `--variant=2b` |
| `--device` | Device to run on | `cpu` | `--device=cuda` |
| `--output_len` | Generation length | `10` | `--output_len=100` |
| `--seed` | Random seed | `12345` | `--seed=42` |
| `--quant` | Use quantization | `False` | `--quant=True` |
| `--prompt` | Input prompt | `"What are large language models?"` | `--prompt="Tell me about Paris"` |

Sources: [scripts/run.py:27-35](), [scripts/run.py:38-39](), [scripts/run.py:41-42]()

## Programmatic Text Generation

For more control over the generation process, you can use the model's `generate` method directly in your code:

```python
import torch
from gemma import config
from gemma import model as gemma_model

# Initialize model configuration
model_config = config.get_model_config("2b")

# Create model and load weights
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = gemma_model.GemmaForCausalLM(model_config)
model.load_weights("/path/to/checkpoint")
model = model.to(device).eval()

# Generate text
output = model.generate(
    "Your prompt here",
    device,
    output_len=100,
    temperature=0.8,
    top_p=0.95,
    top_k=50
)
print(output)
```

Sources: [gemma/model.py:622-735](), [scripts/run.py:69-85](), [scripts/run.py:88]()

## Generation Process Details

The text generation process consists of several key steps that are executed in sequence:

```mermaid
flowchart TD
    subgraph "Initialization"
        A["Load Model"]
        B["Set up KV Cache"]
    end
    
    subgraph "Generation Loop"
        C["Tokenize Input"]
        D["Prepare Input Tensors"]
        E["Forward Pass"]
        F["Token Sampling"]
        G["Update KV Cache"]
        H["Append New Token"]
    end
    
    subgraph "Post-processing"
        I["Detokenize Output"]
        J["Handle EOS Token"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -->|"Not finished"| E
    H -->|"Finished"| I
    I --> J
```

Sources: [gemma/model.py:622-735]()

### Key Generation Components

The generation process involves several key components working together:

1. **Tokenizer** - Converts text to token IDs and back
2. **Transformer Model** - Processes token embeddings through layers of attention and feed-forward networks
3. **KV Cache** - Stores key-value pairs from previous steps to avoid recomputation
4. **Sampler** - Selects the next token based on model logits and sampling parameters

### Sampler Implementation

The `Sampler` class is responsible for:
1. Computing logits from the model's hidden states
2. Applying temperature scaling to control randomness
3. Implementing top-p (nucleus) and top-k sampling
4. Returning the sampled next token

Sources: [gemma/model.py:28-88]()

## Generation Parameters

The generation quality and diversity can be controlled through several parameters:

| Parameter | Description | Typical Values | Effect on Generation |
|-----------|-------------|----------------|---------------------|
| `output_len` | Maximum number of tokens to generate | 100-1000 | Determines response length |
| `temperature` | Controls randomness | 0-1.0 | 0: deterministic, 1.0: more random |
| `top_p` | Nucleus sampling threshold | 0.9-0.95 | Lower: more focused, Higher: more diverse |
| `top_k` | Limits vocabulary for sampling | 20-100 | Lower: more predictable, Higher: more creative |

Sources: [gemma/model.py:35-62](), [scripts/run.py:88]()

## Model Variants and Memory Requirements

Gemma supports several model sizes with different parameter counts and memory requirements:

| Variant | Parameters | Description | Approximate Memory Requirements |
|---------|------------|-------------|--------------------------------|
| `1b` | 1 billion | Smallest model | 2GB |
| `2b` | 2 billion | Small model | 4GB |
| `2b-v2` | 2 billion | Improved 2B model | 4GB |
| `7b` | 7 billion | Medium model | 14GB |
| `9b` | 9 billion | Medium-large model | 18GB |
| `27b` | 27 billion | Largest model | 54GB+ |

Sources: [scripts/run.py:38]()

## Implementation Architecture

The text generation capability is implemented through a stack of classes and methods:

```mermaid
classDiagram
    class GemmaForCausalLM {
        +generate(prompts, device, output_len, temperature, top_p, top_k)
        +forward(input_token_ids, input_positions, kv_caches, mask, etc)
        +load_weights(model_path)
    }
    
    class GemmaModel {
        +forward(hidden_states, freqs_cis, kv_write_indices, kv_caches, mask)
    }
    
    class Sampler {
        +forward(embedding, hidden_states, temperatures, top_ps, top_ks)
    }
    
    class Tokenizer {
        +encode(text)
        +decode(tokens)
    }
    
    GemmaForCausalLM --> GemmaModel: contains
    GemmaForCausalLM --> Sampler: contains
    GemmaForCausalLM --> Tokenizer: contains
    GemmaForCausalLM ..> generate: implements
```

Sources: [gemma/model.py:509-756](), [gemma/model.py:461-506](), [gemma/model.py:28-88]()

## Performance Optimization Tips

When running text generation with PyTorch, consider these optimizations:

1. **Device Selection**:
   - For faster inference, use GPU with `--device=cuda` when available
   - For systems without GPU, CPU is supported with `--device=cpu`

2. **Batch Processing**:
   - Pass multiple prompts as a list to process them in a single batch
   - Batching is more efficient than sequential processing

3. **KV Cache Management**:
   - The implementation automatically handles KV caching to speed up generation
   - Longer generations benefit more from KV caching

4. **Quantization**:
   - Enable quantization with `--quant=True` for reduced memory usage
   - Quantization may slightly reduce model quality but can enable larger models on limited hardware

Sources: [scripts/run.py:34](), [gemma/model.py:644-652](), [gemma/model.py:118-138]()

## Example Generation Session

Here's a visualization of the complete generation workflow from prompt to output:

```mermaid
sequenceDiagram
    participant User
    participant Script as "run.py"
    participant Config as "GemmaConfig"
    participant Model as "GemmaForCausalLM"
    participant Tokenizer
    participant Generator as "generate() method"
    
    User->>Script: Run with prompt and parameters
    Script->>Config: get_model_config(variant)
    Config-->>Script: model_config
    
    Script->>Model: Initialize(model_config)
    Script->>Model: load_weights(ckpt_path)
    
    Script->>Model: generate(prompt, device, output_len, temperature, top_p, top_k)
    
    Model->>Tokenizer: encode(prompt)
    Tokenizer-->>Model: token_ids
    
    Model->>Generator: Internal processing
    
    loop For each position in output_len
        Generator->>Model: forward(input_tokens)
        Model-->>Generator: next_token_logits
        Generator->>Generator: sample next token
    end
    
    Model->>Tokenizer: decode(generated_tokens)
    Tokenizer-->>Model: output_text
    Model-->>Script: completed_text
    Script-->>User: Display generated text
```

Sources: [scripts/run.py:88-94](), [gemma/model.py:622-735]()

---

# Page: XLA Inference

# XLA Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/model_xla.py](gemma/model_xla.py)
- [gemma/xla_model_parallel.py](gemma/xla_model_parallel.py)
- [requirements.txt](requirements.txt)
- [scripts/run_xla.py](scripts/run_xla.py)

</details>



This page documents how to run inference with Gemma models using XLA (Accelerated Linear Algebra) acceleration on TPUs or GPUs. It covers the XLA-optimized model implementation, model parallelism architecture, and usage patterns for high-performance inference. For standard PyTorch inference without XLA, see [Text Generation with PyTorch](#4.1).

## 1. XLA-Optimized Model Architecture

The Gemma implementation includes a specialized XLA-optimized version of the model designed for high-performance inference on accelerators like TPUs and GPUs. This implementation leverages model parallelism to distribute computations across multiple devices.

```mermaid
flowchart TB
    subgraph "GemmaForCausalLM XLA"
        Config["GemmaConfig"]
        Embed["ParallelEmbedding"]
        Model["GemmaModel"]
        Sampler["Sampler"]
        
        Config --> Model
        Config --> Embed
        Config --> Sampler
        
        subgraph "GemmaModel"
            Layers["Decoder Layers"]
            Norm["RMSNorm"]
            
            Layers --> Norm
        end
        
        subgraph "Decoder Layer"
            Attn["GemmaAttention"]
            MLP["GemmaMLP"]
            LN1["RMSNorm"]
            LN2["RMSNorm"]
            
            LN1 --> Attn
            Attn --> |"Residual"| LN2
            LN2 --> MLP
        end
        
        Embed --> Model
        Model --> Sampler
    end
```

Sources: [gemma/model_xla.py:564-651]()

The XLA-optimized model follows a similar structure to the standard PyTorch model but includes specialized components for parallelism:

| Component | Purpose |
|-----------|---------|
| `GemmaForCausalLM` | Main model class optimized for XLA |
| `GemmaModel` | Core transformer model implementation |
| `GemmaDecoderLayer`/`Gemma2DecoderLayer` | Transformer decoder layers for different architectures |
| `GemmaAttention` | Self-attention mechanism with KV caching |
| `GemmaMLP` | Feed-forward network component |
| `Sampler` | Handles token generation and sampling |

Sources: [gemma/model_xla.py:36-112](), [gemma/model_xla.py:163-212](), [gemma/model_xla.py:222-369](), [gemma/model_xla.py:372-511](), [gemma/model_xla.py:514-561]()

## 2. Model Parallelism Architecture

The model parallelism implementation divides the model weights across multiple devices (TPU cores or GPUs) to enable efficient processing of larger models. It uses specialized parallel layers and communication primitives.

```mermaid
flowchart LR
    subgraph "Parallel Layers"
        PE["ParallelEmbedding"]
        CPL["ColumnParallelLinear"]
        RPL["RowParallelLinear"]
    end
    
    subgraph "Communication Primitives"
        Copy["copy_to_model_parallel_region"]
        Reduce["reduce_from_model_parallel_region"]
        Scatter["scatter_to_model_parallel_region"]
        Gather["gather_from_model_parallel_region"]
    end
    
    subgraph "Device 0"
        D0[["Shard 0"]]
    end
    
    subgraph "Device 1"
        D1[["Shard 1"]]
    end
    
    subgraph "Device N"
        DN[["Shard N"]]
    end
    
    PE --> Copy
    PE --> Gather
    CPL --> Copy
    CPL --> Gather
    RPL --> Scatter
    RPL --> Reduce
    
    Copy <--> D0
    Copy <--> D1
    Copy <--> DN
    
    Reduce <--> D0
    Reduce <--> D1
    Reduce <--> DN
    
    Scatter <--> D0
    Scatter <--> D1
    Scatter <--> DN
    
    Gather <--> D0
    Gather <--> D1
    Gather <--> DN
```

Sources: [gemma/xla_model_parallel.py:358-773]()

Key parallel components include:

| Component | Purpose |
|-----------|---------|
| `ParallelEmbedding` | Embedding layer parallelized along the embedding dimension |
| `ColumnParallelLinear` | Linear layer with column parallelism |
| `RowParallelLinear` | Linear layer with row parallelism |
| Communication primitives | Functions for data movement across devices |

Communication primitives enable the exchange of data between model parallel regions:

- `copy_to_model_parallel_region` - Passes input to the model parallel region
- `reduce_from_model_parallel_region` - All-reduces input from model parallel region
- `scatter_to_model_parallel_region` - Splits input and keeps only the corresponding chunk
- `gather_from_model_parallel_region` - Gathers tensors and concatenates them

Sources: [gemma/xla_model_parallel.py:132-211]()

## 3. Inference Workflow

The XLA inference workflow follows these key steps:

```mermaid
sequenceDiagram
    participant User
    participant RunXLA as "run_xla.py"
    participant Config as "GemmaConfig"
    participant Model as "GemmaForCausalLM"
    participant Tokenizer
    participant Hardware as "TPU/GPU"
    
    User->>RunXLA: Execute with arguments
    RunXLA->>Config: get_model_config(variant)
    RunXLA->>RunXLA: Initialize device (TPU/GPU)
    
    RunXLA->>Model: Initialize(model_config, world_size, rank, device)
    RunXLA->>Model: load_weights(ckpt_path)
    
    RunXLA->>Tokenizer: Create tokenizer
    RunXLA->>Tokenizer: encode(prompt)
    
    RunXLA->>RunXLA: Initialize KV cache
    
    loop For each position
        RunXLA->>Model: forward(input_tokens, kv_cache, etc.)
        Model->>Hardware: Execute forward pass
        Hardware->>Model: Return output
        Model->>RunXLA: next_token_id, logits
        RunXLA->>RunXLA: Update input with next token
    end
    
    RunXLA->>Tokenizer: decode(generated_tokens)
    RunXLA->>User: Display generated text
```

Sources: [scripts/run_xla.py:52-203]()

Key steps in the inference process:

1. Initialize the model and device
2. Load model weights
3. Set up tokenizer and tokenize input prompts
4. Initialize KV caches for efficient autoregressive generation
5. Run the generation loop, processing tokens and updating KV cache
6. Post-process and output the generated text

Sources: [scripts/run_xla.py:85-196]()

## 4. Hardware Support

The XLA inference implementation supports both TPUs and GPUs:

| Hardware | Backend | Environment Variable |
|----------|---------|----------------------|
| TPU | PyTorch/XLA | `USE_CUDA=False` (default) |
| GPU | CUDA | `USE_CUDA=True` |

The code automatically detects the appropriate backend based on the `USE_CUDA` environment variable. For TPUs, it uses `torch_xla` functionality, while for GPUs it uses PyTorch's CUDA support with distributed communication primitives.

Sources: [scripts/run_xla.py:31-41](), [gemma/xla_model_parallel.py:31-46]()

## 5. Running XLA Inference

To run inference with XLA acceleration, use the `run_xla.py` script with appropriate parameters.

### Basic Usage

```bash
python scripts/run_xla.py --ckpt /path/to/model/checkpoint --variant 2b --prompt "Your prompt here"
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--ckpt` | Path to model checkpoint | Required |
| `--variant` | Model variant (2b, 2b-v2, 7b, 9b, 27b) | "2b" |
| `--output_len` | Maximum number of tokens to generate | 4 |
| `--seed` | Random seed for generation | 12345 |
| `--quant` | Enable quantization for reduced memory usage | False |
| `--prompt` | The input prompt for generation | "The meaning of life is" |

Sources: [scripts/run_xla.py:253-267]()

### Example for TPU

```bash
python scripts/run_xla.py --ckpt /path/to/model/checkpoint --variant 7b --output_len 128 --prompt "Write a story about a robot who dreams."
```

### Example for GPU

```bash
USE_CUDA=True python scripts/run_xla.py --ckpt /path/to/model/checkpoint --variant 7b --output_len 128 --prompt "Write a story about a robot who dreams."
```

## 6. Quantization Support

The XLA model implementation supports quantization to reduce memory usage and potentially improve performance. When the `--quant` flag is used, model weights are quantized to INT8 format.

Key quantization components:

| Component | Purpose |
|-----------|---------|
| `TensorQConfig` | Configuration for tensor quantization |
| `quantize_tensor` | Function to quantize tensors |
| Parallelized layers with quantization | Model layers with quantization support |

Sources: [gemma/xla_model_parallel.py:49-113]()

## 7. Implementation Details

### XLA Model Initialization and Weight Loading

The XLA model initialization process:

1. Create the model instance with the appropriate configuration
2. Load weights from checkpoint
3. Shard weights across devices based on the model parallelism strategy
4. Compile the model for the target hardware

The weight loading process handles the sharding of weights across devices:

```python
# Example of weight loading process (simplified)
def _load_weights(self, model_state_dict: Mapping[str, torch.Tensor]):
    # Load weights and shard them appropriately across devices
    for k, v in model_state_dict.items():
        # Different handling for different parameter types
        if k == 'embedder.weight':
            v = split(v, 1)  # Split embedding weights
        elif re.fullmatch(r'model.layers.\d+.self_attn.qkv_proj.weight', k):
            # Split attention weights across devices
            v = v.reshape(...)
            # Complex reshaping and distribution logic
        # More cases...
        self.state_dict()[k].copy_(v)
```

Sources: [gemma/model_xla.py:653-724]()

---

# Page: Multimodal Inference

# Multimodal Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/gemma3_model.py](gemma/gemma3_model.py)
- [gemma/gemma3_preprocessor.py](gemma/gemma3_preprocessor.py)
- [scripts/run_multimodal.py](scripts/run_multimodal.py)

</details>



This page documents how to perform inference with the Gemma 3 multimodal model, which can process both text and image inputs together. For text-only inference, refer to [Text Generation with PyTorch](#4.1), and for accelerated inference, see [XLA Inference](#4.2).

## Input Structure and Processing Flow

Multimodal inference allows for interleaving text and images in the input prompt. The system processes these combined inputs through a specialized pipeline before generating text responses that incorporate understanding of both modalities.

```mermaid
flowchart TD
    subgraph "Input"
        text["Text Input"]
        image["Image Input"]
    end
    
    subgraph "Preprocessing"
        tokenizer["tokenize_raw_input()"]
        panAndScan["pan_and_scan()"]
        siglipPreprocessor["siglip_vision_preprocessor()"]
    end
    
    subgraph "Model"
        siglipVision["SiglipVisionModel"]
        gemmaModel["GemmaModel"]
        embedder["Text Token Embedder"]
        sampler["Sampler"]
    end
    
    subgraph "Output"
        generatedText["Generated Response"]
    end
    
    text --> tokenizer
    image --> tokenizer
    tokenizer --> panAndScan
    panAndScan --> siglipPreprocessor
    siglipPreprocessor --> siglipVision
    tokenizer --> embedder
    
    siglipVision --> embedProject["mm_input_projection()"]
    embedProject --> populateEmbed["populate_image_embeddings()"]
    embedder --> populateEmbed
    
    populateEmbed --> gemmaModel
    gemmaModel --> sampler
    sampler --> generatedText
```

Sources: [gemma/gemma3_model.py:30-160](). [gemma/gemma3_preprocessor.py:31-70]()

## Multimodal Inference Architecture

The multimodal inference system combines a text model (Gemma) with a vision model (Siglip) to process interleaved text and image inputs.

```mermaid
classDiagram
    class Gemma3ForMultimodalLM {
        +text_token_embedder
        +model: GemmaModel
        +sampler: Sampler
        +siglip_vision_model: SiglipVisionModel
        +mm_soft_embedding_norm: RMSNorm
        +mm_input_projection: Linear
        +forward()
        +generate()
        +create_attention_mask()
        +populate_image_embeddings()
    }
    
    class tokenize_raw_input {
        +convert raw inputs to tokens and images
        +handle image placeholders
        +create masks
    }
    
    class SiglipVisionModel {
        +process images to embeddings
    }
    
    class GemmaModel {
        +process text with transformer
    }
    
    Gemma3ForMultimodalLM --> SiglipVisionModel: uses
    Gemma3ForMultimodalLM --> GemmaModel: uses
    tokenize_raw_input --> Gemma3ForMultimodalLM: prepares input for
```

Sources: [gemma/gemma3_model.py:30-56]()

## Input Preprocessing

The system processes raw input (text strings and images) through several preprocessing steps:

1. **Text Tokenization**: Text is tokenized using the Gemma tokenizer
2. **Image Processing**:
   - Images are processed using the pan_and_scan method to create multiple crops
   - The SiglipVision preprocessor prepares the image tensors
3. **Interleaving**: Text and image components are interleaved with special tokens
   - Beginning of Image (`boi_id`)
   - Image Token Placeholders (`image_token_placeholder_id`)
   - End of Image (`eoi_id`)

### Image Processing Details

```mermaid
flowchart LR
    originalImage["Original Image"] --> panAndScan["pan_and_scan()"]
    panAndScan --> croppedImages["Cropped Images"]
    croppedImages --> siglipPreprocessor["siglip_vision_preprocessor()"]
    originalImage --> siglipPreprocessor
    siglipPreprocessor --> processedTensors["Processed Image Tensors"]
```

Sources: [gemma/gemma3_preprocessor.py:63-70](), [gemma/gemma3_preprocessor.py:31-60]()

### Input Tokenization Process

The `tokenize_raw_input` function handles the conversion of raw inputs to tokens and tensor representations:

| Step | Description |
|------|-------------|
| 1. Preprocess Input | Convert raw input to processed format using `gemma3_batch_input_preprocessor` |
| 2. Initialize Lists | Prepare storage for tokens and images |
| 3. Process Elements | For each element: If text, tokenize; if image, add placeholder tokens and store image |
| 4. Create Batches | Pad token sequences and images to uniform lengths |
| 5. Create Masks | Generate attention masks for processing |

Sources: [gemma/gemma3_preprocessor.py:72-206]()

## Special Attention Mechanisms

The multimodal model requires special attention masks to handle image tokens differently from text tokens:

1. **Standard Causal Mask**: Text tokens can only attend to themselves and previous tokens
2. **Bidirectional Image Mask**: Image tokens from the same image can attend to each other bidirectionally
3. **Local Sliding Window**: Determines which tokens can attend to which other tokens within a window

```mermaid
flowchart TD
    inputTokens["Input Token IDs"] --> createMask["create_attention_mask()"]
    createMask --> causalMask["Causal Mask (text)"]
    createMask --> bidirectionalMask["Bidirectional Mask (image tokens)"]
    causalMask --> combinedMask["Combined Attention Mask"]
    bidirectionalMask --> combinedMask
    combinedMask --> localMask["Apply Sliding Window"]
    localMask --> finalMasks["Final Attention Masks"]
```

Sources: [gemma/gemma3_model.py:163-207]()

## Running Multimodal Inference

### Basic Usage Pattern

```python
# Configuration and model loading
model_config = config.get_model_config(variant)
model = gemma3_model.Gemma3ForMultimodalLM(model_config)
model.load_weights(checkpoint_path)
model = model.to(device).eval()

# Load images
image = Image.open(image_path)

# Prepare prompts with interleaved text and images
prompts = [[
    '<start_of_turn>user\n',
    image,
    'Caption this image. <end_of_turn>\n<start_of_turn>model',
]]

# Generate response
result = model.generate(
    prompts,
    device,
    output_len=output_length,
    temperature=temperature,
    top_p=top_p,
    top_k=top_k,
)
```

Sources: [scripts/run_multimodal.py:85-193]()

### Key Parameters for Inference

| Parameter | Description | Default |
|-----------|-------------|---------|
| `prompts` | List of lists containing interleaved text and images | Required |
| `device` | Device to run inference on (cpu/cuda) | Required |
| `output_len` | Maximum number of tokens to generate | 100 |
| `temperature` | Controls randomness (lower = more deterministic) | 1.0 |
| `top_p` | Nucleus sampling parameter | 0.95 |
| `top_k` | Top-k sampling parameter | 64 |

Sources: [gemma/gemma3_model.py:209-313]()

## Generation Process

The generation process for multimodal inference follows these steps:

1. **Tokenize and Preprocess**: Convert input text and images to token IDs and tensors
2. **Create Attention Masks**: Generate appropriate masks for text and image tokens
3. **Initialize KV Cache**: Prepare storage for key-value caches to speed up generation
4. **Forward Pass**: Run the model with the prepared inputs
5. **Token Generation**: Generate one token at a time using the configured sampling parameters
6. **Detokenization**: Convert the generated token IDs back to text

```mermaid
sequenceDiagram
    participant User
    participant Preprocessor as tokenize_raw_input()
    participant Model as Gemma3ForMultimodalLM
    participant Vision as SiglipVisionModel
    participant Generator as generate()
    
    User->>Generator: prompts, device, params
    Generator->>Preprocessor: Process inputs
    Preprocessor->>Generator: tokens, images, masks
    
    loop For each position
        Generator->>Model: forward(input_tokens, image_patches, ...)
        Model->>Vision: process images
        Vision->>Model: image embeddings
        Model->>Generator: next_token_id
    end
    
    Generator->>User: generated text
```

Sources: [gemma/gemma3_model.py:209-313]()

## Example Input Patterns

The system supports several input patterns for multimodal inference:

### Single Image with Text

```
[
    '<start_of_turn>user\n',
    image_object,
    'Caption this image. <end_of_turn>\n<start_of_turn>model'
]
```

### Multiple Images in a Prompt

```
[
    '<start_of_turn>user\nThis image',
    image_object_1,
    'and this image',
    image_object_2,
    'are similar because? <end_of_turn>\n<start_of_turn>model'
]
```

### Text-Only Input (for comparison)

```
[
    '<start_of_turn>user What is your purpose?<end_of_turn>\n<start_of_turn>model'
]
```

Sources: [scripts/run_multimodal.py:122-193]()

## Technical Implementation Details

### Image Embedding Integration

The `populate_image_embeddings` method is responsible for integrating image embeddings into the text token sequence:

1. Identify valid image embeddings using the image presence mask
2. Find image placeholder token positions in the input sequence
3. Replace placeholder tokens with the actual image embeddings
4. Return the combined hidden states for further processing

This ensures that image information is properly incorporated into the sequence for the model to utilize during generation.

Sources: [gemma/gemma3_model.py:142-161]()

### Model Loading

The model supports loading weights from two formats:
1. Single checkpoint file
2. Sharded checkpoint files with an index

```python
def load_weights(self, model_path: str):
    if os.path.isfile(model_path):
        # Single file loading
        self.load_state_dict(torch.load(model_path, mmap=True, weights_only=True)['model_state_dict'], strict=False)
    else:
        # Sharded loading
        # Load index file
        index_path = os.path.join(model_path, 'pytorch_model.bin.index.json')
        with open(index_path, "r", encoding="utf-8") as f:
            index = json.load(f)
        # Load shards
        shard_files = list(set(index["weight_map"].values()))
        for shard_file in shard_files:
            shard_path = os.path.join(model_path, shard_file)
            state_dict = torch.load(shard_path, map_location="cpu", weights_only=True)
            self.load_state_dict(state_dict, strict=False)
            del state_dict  # Save memory
            gc.collect()
```

Sources: [gemma/gemma3_model.py:315-333]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/xla.Dockerfile](docker/xla.Dockerfile)
- [docker/xla_gpu.Dockerfile](docker/xla_gpu.Dockerfile)

</details>



This page documents the deployment options for Gemma PyTorch models across different hardware platforms (CPU, GPU, and TPU). It covers Docker-based deployment methods and configuration options to efficiently run Gemma models in various environments.

For information about running inference with specific model variants, see [Usage & Inference](#4).

## Deployment Overview

Gemma PyTorch supports deployment on three primary hardware platforms using Docker containers optimized for each environment:

```mermaid
flowchart TD
    subgraph "Hardware Platforms"
        CPU["CPU"]
        GPU["GPU"]
        TPU["TPU"]
    end
    
    subgraph "Docker Environments"
        Standard["docker/Dockerfile<br>Standard PyTorch"]
        XLA_CPU_TPU["docker/xla.Dockerfile<br>PyTorch/XLA for CPU/TPU"]
        XLA_GPU["docker/xla_gpu.Dockerfile<br>PyTorch/XLA for GPU"]
    end
    
    subgraph "Runtime Scripts"
        Standard_Run["scripts/run.py<br>scripts/run_multimodal.py"]
        XLA_Run["scripts/run_xla.py"]
    end
    
    CPU --> Standard
    CPU --> XLA_CPU_TPU
    GPU --> Standard
    GPU --> XLA_GPU
    TPU --> XLA_CPU_TPU
    
    Standard --> Standard_Run
    XLA_CPU_TPU --> XLA_Run
    XLA_GPU --> XLA_Run
```

Sources: [README.md:58-170](), [docker/Dockerfile:1-38](), [docker/xla.Dockerfile:1-38](), [docker/xla_gpu.Dockerfile:1-41]()

## Docker Containers

The repository provides three specialized Docker containers for different deployment scenarios:

### Standard PyTorch Container

This container supports CPU and GPU deployment using standard PyTorch.

```mermaid
graph TD
    subgraph "Standard PyTorch Container"
        BaseImage["pytorch/pytorch:2.1.2-cuda11.8-cudnn8-runtime"]
        Dependencies["Dependencies:<br>- numpy<br>- sentencepiece"]
        GemmaPackage["Gemma PyTorch Package"]
    end
    
    BaseImage --> Dependencies
    Dependencies --> GemmaPackage
```

**Build Command:**
```bash
docker build -f docker/Dockerfile ./ -t gemma:${USER}
```

Sources: [docker/Dockerfile:1-38](), [README.md:67-73]()

### PyTorch/XLA Container for TPU

This container is optimized for TPU deployment using PyTorch/XLA.

```mermaid
graph TD
    subgraph "PyTorch/XLA Container (TPU)"
        BaseImage["us-central1-docker.pkg.dev/tpu-pytorch-releases/docker/xla:nightly_3.8_tpuvm_20231128"]
        Dependencies["Dependencies:<br>- numpy<br>- sentencepiece"]
        GemmaPackage["Gemma PyTorch Package"]
    end
    
    BaseImage --> Dependencies
    Dependencies --> GemmaPackage
```

**Build Command:**
```bash
docker build -f docker/xla.Dockerfile ./ -t gemma_xla:${USER}
```

Sources: [docker/xla.Dockerfile:1-38](), [README.md:107-113]()

### PyTorch/XLA Container for GPU

This container enables XLA acceleration on GPU hardware.

```mermaid
graph TD
    subgraph "PyTorch/XLA Container (GPU)"
        BaseImage["us-central1-docker.pkg.dev/tpu-pytorch-releases/docker/xla:nightly_3.8_cuda_11.8_20231128"]
        TorchReplacement["Replace torch with:<br>- torch 2.1.1<br>- torch_xla 2.2.0rc1 (CUDA 11.8)"]
        Dependencies["Dependencies:<br>- numpy<br>- sentencepiece"]
        GemmaPackage["Gemma PyTorch Package"]
    end
    
    BaseImage --> TorchReplacement
    TorchReplacement --> Dependencies
    Dependencies --> GemmaPackage
```

**Build Command:**
```bash
docker build -f docker/xla_gpu.Dockerfile ./ -t gemma_xla_gpu:${USER}
```

Sources: [docker/xla_gpu.Dockerfile:1-41](), [README.md:116-121]()

## Runtime Environments and Configuration

Each deployment option requires specific runtime configurations:

### Standard PyTorch (CPU/GPU)

Standard PyTorch deployment supports both CPU and GPU environments with direct hardware access.

```mermaid
sequenceDiagram
    participant User
    participant Docker as "Docker Container"
    participant Runtime as "run.py/run_multimodal.py"
    participant Model as "GemmaForCausalLM"
    
    User->>Docker: Run container with:<br>- Volume mounts for model checkpoints<br>- GPU access (if using GPU)
    Docker->>Runtime: Execute with variant and device arguments
    Runtime->>Model: Load model with appropriate device placement
    Model-->>User: Inference results
```

**Key Configuration Parameters:**
- `--device`: Specify `cpu` or `cuda` for device placement
- `--variant`: Model variant (e.g., `1b`, `4b`, `27b_v3`)
- `--quant`: Optional flag to use int8 quantized model

Sources: [README.md:75-103]()

### PyTorch/XLA (CPU, TPU, GPU)

PyTorch/XLA deployment leverages the XLA compiler for optimized execution on TPUs or GPUs.

```mermaid
sequenceDiagram
    participant User
    participant Docker as "Docker Container"
    participant Runtime as "run_xla.py"
    participant XLA as "PyTorch/XLA"
    participant Model as "GemmaForCausalLM"
    
    User->>Docker: Run container with:<br>- Volume mounts for model checkpoints<br>- Hardware-specific environment variables<br>- Hardware access
    Docker->>Runtime: Execute with variant and device arguments
    Runtime->>XLA: Initialize XLA device
    XLA->>Model: Set up model with XLA placement
    Model-->>User: Inference results
```

**Key Configuration Parameters:**
- Environment variables:
  - `PJRT_DEVICE`: Set to `CPU`, `TPU`, or `CUDA` based on target hardware
  - `USE_CUDA`: Set to `1` when using CUDA with XLA
- Command arguments:
  - `--variant`: Model variant (e.g., `1b`, `4b`, `27b_v3`)
  - `--quant`: Optional flag to use int8 quantized model

Sources: [README.md:124-170]()

## Deployment Examples

### Standard PyTorch on CPU

```bash
docker run -t --rm \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma:${USER} \
    python scripts/run.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

### Standard PyTorch on GPU

```bash
docker run -t --rm \
    --gpus all \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma:${USER} \
    python scripts/run.py \
    --device=cuda \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

### PyTorch/XLA on CPU

```bash
docker run -t --rm \
    --shm-size 4gb \
    -e PJRT_DEVICE=CPU \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma_xla:${USER} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

### PyTorch/XLA on TPU

```bash
docker run -t --rm \
    --shm-size 4gb \
    -e PJRT_DEVICE=TPU \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma_xla:${USER} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

### PyTorch/XLA on GPU

```bash
docker run -t --rm --privileged \
    --shm-size=16g --net=host --gpus all \
    -e USE_CUDA=1 \
    -e PJRT_DEVICE=CUDA \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma_xla_gpu:${USER} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

Sources: [README.md:75-170]()

## Multimodal Deployment

For running multimodal models (Gemma 3 with image processing capabilities), use the `run_multimodal.py` script:

```bash
docker run -t --rm \
    --gpus all \  # for GPU deployment
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma:${USER} \
    python scripts/run_multimodal.py \
    --device=cuda \  # or "cpu"
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"  # use a multimodal variant
```

Sources: [README.md:76-103]()

## Hardware Requirements and Considerations

The hardware requirements depend on the model size:

| Model Variant | Minimum RAM (CPU) | GPU Memory | Recommended Deployment |
|---------------|-------------------|------------|------------------------|
| 1b            | 4GB               | 2GB        | CPU, GPU              |
| 4b            | 16GB              | 8GB        | GPU                   |
| 12b           | 48GB              | 24GB       | GPU, TPU              |
| 27b_v3        | 108GB             | 54GB       | GPU (multi), TPU      |

For optimal performance:
- Use GPU or TPU for larger models (4B+)
- XLA acceleration can improve throughput on both GPU and TPU
- Quantization (`--quant` flag) reduces memory requirements at the cost of some accuracy

Sources: [README.md:45-51](), [README.md:75-170]()

---

# Page: Docker Containers

# Docker Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/xla.Dockerfile](docker/xla.Dockerfile)
- [docker/xla_gpu.Dockerfile](docker/xla_gpu.Dockerfile)

</details>



This page documents the Docker container infrastructure for deploying Gemma models on different hardware platforms. The repository provides specialized Docker environments for running Gemma on CPU, GPU, and TPU devices, enabling flexible deployment across various hardware configurations.

For information about installing the package without Docker, see [Package Installation](#5.2).

## Overview

The Gemma PyTorch implementation offers three different Docker configurations to accommodate different hardware targets and runtime environments:

1. **Standard PyTorch Container** - For CPU and GPU deployments using native PyTorch
2. **PyTorch/XLA Container for TPU** - For TPU and CPU deployments using PyTorch/XLA
3. **PyTorch/XLA Container for GPU** - For GPU deployments using PyTorch/XLA

These containers provide pre-configured environments with all necessary dependencies for running Gemma models.

```mermaid
flowchart TD
    subgraph "Docker Configurations"
        StandardContainer["Standard PyTorch Container\n(Dockerfile)"]
        XLAContainer["PyTorch/XLA Container\n(xla.Dockerfile)"]
        XLAGPUContainer["PyTorch/XLA GPU Container\n(xla_gpu.Dockerfile)"]
    end

    subgraph "Hardware Targets"
        CPU["CPU"]
        GPU["GPU"]
        TPU["TPU"]
    end

    StandardContainer --> CPU
    StandardContainer --> GPU
    XLAContainer --> CPU
    XLAContainer --> TPU
    XLAGPUContainer --> GPU
```

Sources: [docker/Dockerfile](), [docker/xla.Dockerfile](), [docker/xla_gpu.Dockerfile](), [README.md:67-121]()

## Container Specifications

Each Docker container is configured with specific base images and dependencies tailored to its target hardware platform.

### Standard PyTorch Container

The standard PyTorch container is based on the PyTorch CUDA runtime image and supports both CPU and GPU inference.

**Base Image:** `pytorch/pytorch:2.1.2-cuda11.8-cudnn8-runtime`

**Key Components:**
- PyTorch 2.1.2 with CUDA 11.8 support
- Standard Python dependencies (numpy, sentencepiece)
- The Gemma PyTorch package installed in development mode

This container is suitable for most standard deployments where native PyTorch performance is sufficient.

Sources: [docker/Dockerfile:16-37]()

### PyTorch/XLA Container for TPU

The PyTorch/XLA container for TPU is designed specifically for TPU acceleration with Google's TPU hardware.

**Base Image:** `us-central1-docker.pkg.dev/tpu-pytorch-releases/docker/xla:nightly_3.8_tpuvm_20231128`

**Key Components:**
- PyTorch/XLA integration for TPU support
- TPUVM-specific optimizations
- Python 3.8 environment

This container is optimized for running models on Google Cloud TPUs and provides the necessary XLA compilation infrastructure.

Sources: [docker/xla.Dockerfile:16-37]()

### PyTorch/XLA Container for GPU

The PyTorch/XLA GPU container extends XLA acceleration to NVIDIA GPUs for potentially improved performance.

**Base Image:** `us-central1-docker.pkg.dev/tpu-pytorch-releases/docker/xla:nightly_3.8_cuda_11.8_20231128`

**Key Components:**
- PyTorch 2.1.1
- PyTorch/XLA with CUDA 11.8 support
- NVIDIA CUDA optimizations

This container allows running Gemma models on GPUs with XLA acceleration, which can provide performance benefits for certain workloads.

Sources: [docker/xla_gpu.Dockerfile:16-40]()

## Container Architecture

The following diagram illustrates the internal architecture of the Docker containers and how they interact with the Gemma codebase and hardware:

```mermaid
flowchart TD
    subgraph "Container Components"
        subgraph "Standard PyTorch Container"
            PyTorch["PyTorch 2.1.2\nCUDA 11.8"]
            GemmaStd["Gemma PyTorch Package"]
            PyTorch --> GemmaStd
        end
        
        subgraph "PyTorch/XLA TPU Container"
            PyTorchXLA["PyTorch/XLA\nTPU Optimized"]
            GemmaXLA["Gemma PyTorch Package\nwith XLA Support"]
            PyTorchXLA --> GemmaXLA
        end
        
        subgraph "PyTorch/XLA GPU Container"
            PyTorchXLAGPU["PyTorch/XLA\nCUDA 11.8"]
            GemmaXLAGPU["Gemma PyTorch Package\nwith XLA Support"]
            PyTorchXLAGPU --> GemmaXLAGPU
        end
    end
    
    subgraph "Runtime Scripts"
        RunPyTorch["run.py\n(Standard PyTorch)"]
        RunXLA["run_xla.py\n(PyTorch/XLA)"]
        RunMultimodal["run_multimodal.py\n(Multimodal Models)"]
    end
    
    GemmaStd --> RunPyTorch
    GemmaStd --> RunMultimodal
    GemmaXLA --> RunXLA
    GemmaXLAGPU --> RunXLA
```

Sources: [README.md:58-170](), [docker/Dockerfile](), [docker/xla.Dockerfile](), [docker/xla_gpu.Dockerfile]()

## Building Docker Images

Before running inference, you need to build the appropriate Docker image for your target hardware. The repository provides build commands for each container type.

### Standard PyTorch Container

```bash
docker build -f docker/Dockerfile ./ -t gemma:${USER}
```

Sources: [README.md:69-72]()

### PyTorch/XLA Container for TPU/CPU

```bash
docker build -f docker/xla.Dockerfile ./ -t gemma_xla:${USER}
```

Sources: [README.md:109-112]()

### PyTorch/XLA Container for GPU

```bash
docker build -f docker/xla_gpu.Dockerfile ./ -t gemma_xla_gpu:${USER}
```

Sources: [README.md:116-120]()

## Running Inference

The repository supports different run commands based on the target hardware and model type. Here is how to use each container for inference.

### Workflow Overview

```mermaid
sequenceDiagram
    participant User
    participant Docker as Docker Container
    participant Script as Run Script
    participant Model as Gemma Model
    
    User->>Docker: Build container
    User->>Docker: Run container with model checkpoint
    Docker->>Script: Execute run script with parameters
    Script->>Model: Load model
    Script->>Model: Run inference
    Model->>Script: Return generated text
    Script->>Docker: Display output
    Docker->>User: Show results
```

Sources: [README.md:75-170]()

### Running on CPU

#### With Standard PyTorch

```bash
docker run -t --rm \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma:${USER} \
    python scripts/run_multimodal.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

For text-only models, you can use `scripts/run.py` instead of `scripts/run_multimodal.py`.

Sources: [README.md:77-87]()

#### With PyTorch/XLA

```bash
docker run -t --rm \
    --shm-size 4gb \
    -e PJRT_DEVICE=CPU \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma_xla:${USER} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

Sources: [README.md:127-137]()

### Running on GPU

#### With Standard PyTorch

```bash
docker run -t --rm \
    --gpus all \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma:${USER} \
    python scripts/run_multimodal.py \
    --device=cuda \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

Sources: [README.md:91-103]()

#### With PyTorch/XLA

```bash
docker run -t --rm --privileged \
    --shm-size=16g --net=host --gpus all \
    -e USE_CUDA=1 \
    -e PJRT_DEVICE=CUDA \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma_xla_gpu:${USER} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

Sources: [README.md:159-170]()

### Running on TPU

TPU support is available only through the PyTorch/XLA container:

```bash
docker run -t --rm \
    --shm-size 4gb \
    -e PJRT_DEVICE=TPU \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma_xla:${USER} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

Sources: [README.md:143-153]()

## Environment Variables and Options

The Docker containers support various environment variables and command-line options that control behavior:

| Option/Variable | Container | Description |
|----------------|-----------|-------------|
| `--device=cuda` | Standard PyTorch | Specifies to use CUDA device for inference |
| `--variant` | All | Specifies the model variant (e.g., 1b, 2b, 4b, 7b, etc.) |
| `--quant` | All | Enables int8 quantization for reduced memory usage |
| `--ckpt` | All | Path to model checkpoint within the container |
| `PJRT_DEVICE` | XLA containers | Sets the XLA device type (CPU, TPU, or CUDA) |
| `USE_CUDA` | XLA GPU container | Enables CUDA support in XLA |
| `--shm-size` | XLA containers | Sets shared memory size for XLA operations |

Sources: [README.md:77-170]()

## Container Customization

All Docker images install the Gemma package in development mode (`pip install -e .`), making it possible to modify the codebase for custom deployments. The containers share a similar structure:

1. Start from a base image (PyTorch or PyTorch/XLA)
2. Install system dependencies (curl, wget, git)
3. Install Python dependencies (numpy, sentencepiece)
4. Copy the Gemma codebase into the container
5. Install the Gemma package in development mode

If you need to customize the containers, you can modify the Dockerfiles to add additional dependencies or change the configuration.

Sources: [docker/Dockerfile:15-37](), [docker/xla.Dockerfile:15-37](), [docker/xla_gpu.Dockerfile:15-40]()

## Best Practices and Considerations

When using the Docker containers for Gemma, consider the following best practices:

1. **Memory Requirements**: 
   - Larger models (27B parameters) require substantial RAM/VRAM
   - Consider enabling quantization (`--quant` flag) for reduced memory usage
   
2. **Volume Mounting**:
   - Always mount the checkpoint directory using `-v ${CKPT_PATH}:/tmp/ckpt`
   - This prevents copying large model files into the container

3. **GPU Allocation**:
   - The `--gpus all` flag allocates all available GPUs
   - For selective GPU allocation, use `--gpus '"device=0,1"'` syntax

4. **XLA Considerations**:
   - XLA containers require larger shared memory (`--shm-size`)
   - XLA compilation may cause longer startup times but faster inference

Sources: [README.md:77-170]()

## Container Selection Guide

Use this guide to select the appropriate container for your deployment:

| Deployment Scenario | Recommended Container | Notes |
|---------------------|----------------------|-------|
| CPU inference (quick setup) | Standard PyTorch | Simplest setup for CPU inference |
| GPU inference (standard) | Standard PyTorch | Native PyTorch CUDA support |
| GPU inference (optimized) | PyTorch/XLA GPU | May provide better performance through XLA |
| TPU inference | PyTorch/XLA TPU | Required for TPU support |
| Multimodal models | Any container | Use `run_multimodal.py` script |
| Low-memory deployment | Any container | Add `--quant` for int8 quantization |

Sources: [README.md:58-170](), [docker/Dockerfile](), [docker/xla.Dockerfile](), [docker/xla_gpu.Dockerfile]()

---

# Page: Package Installation

# Package Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document details how to install and set up the Gemma PyTorch package on different hardware platforms. It covers installation methods, system requirements, and environment configuration needed to run Gemma models. For Docker-based deployment information, see [Docker Containers](#5.1).

## System Requirements

Before installing the Gemma PyTorch package, ensure your system meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Python version | 3.11 or higher |
| PyTorch | 2.0.0 or higher |
| Storage | At least 10GB for code and dependencies (excluding model weights) |
| Memory | Varies by model size (see table below) |

**Memory requirements by model variant:**

| Model Variant | Minimum RAM (CPU/GPU) | Recommended RAM |
|---------------|-------------------|---------------|
| 1B            | 4GB              | 8GB           |
| 2B/2B-v2      | 8GB              | 16GB          |
| 4B            | 16GB             | 32GB          |
| 7B/9B         | 32GB             | 64GB          |
| 12B           | 48GB             | 96GB          |
| 27B/27B_v3    | 96GB             | 128GB+        |

Sources: [setup.py:37-60](), [README.md:45-51]()

## Installation Methods

Gemma PyTorch can be installed using several methods depending on your needs and environment:

```mermaid
flowchart TB
    subgraph "Installation Methods"
        pip["Installation via pip"]
        source["Installation from source"]
        docker["Docker-based Installation"]
    end
    
    pip --> |"For most users"| standalone["Standalone Usage"]
    source --> |"For developers"| development["Development & Customization"]
    docker --> |"For isolated environments"| deployment["Deployment"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
    class pip,source,docker,standalone,development,deployment default
```

Sources: [setup.py:40-60](), [README.md:59-103]()

### 1. Installation via pip

Install Gemma directly from PyPI:

```bash
pip install gemma
```

Or install the latest version from GitHub:

```bash
pip install git+https://github.com/google/gemma_pytorch.git
```

This will install the Gemma package with its required dependencies as specified in requirements.txt.

Sources: [setup.py:33-37]()

### 2. Installation from source

For development or customization, install from source:

```bash
git clone https://github.com/google/gemma_pytorch.git
cd gemma_pytorch
pip install -e .
```

Sources: [setup.py:40-60]()

## Hardware-Specific Configuration

Gemma supports various hardware platforms, each requiring specific setup steps:

```mermaid
flowchart TD
    start["Gemma Installation"]
    
    subgraph "Hardware Targets"
        cpu["CPU"]
        gpu["GPU (CUDA)"]
        tpu["TPU (PyTorch/XLA)"]
    end
    
    subgraph "Required Packages"
        stdPyTorch["Standard PyTorch"]
        torchXLA["PyTorch/XLA"]
    end
    
    start --> cpu
    start --> gpu
    start --> tpu
    
    cpu --> stdPyTorch
    gpu --> stdPyTorch
    tpu --> torchXLA
    
    stdPyTorch --> runPyTorch["run.py / run_multimodal.py"]
    torchXLA --> runXLA["run_xla.py"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
    class start,cpu,gpu,tpu,stdPyTorch,torchXLA,runPyTorch,runXLA default
```

Sources: [README.md:59-170]()

### CPU Setup

For CPU-only environments:

1. Install PyTorch with CPU support:
   ```bash
   pip install torch torchvision
   ```

2. Verify the installation:
   ```bash
   python -c "import torch; print(torch.__version__)"
   ```

Sources: [README.md:75-87]()

### GPU (CUDA) Setup

For environments with NVIDIA GPUs:

1. Install PyTorch with CUDA support (example for CUDA 11.8):
   ```bash
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```

2. Verify GPU availability:
   ```bash
   python -c "import torch; print(torch.cuda.is_available(), torch.cuda.device_count())"
   ```

Sources: [README.md:89-103]()

### TPU Setup

For TPU environments:

1. Install PyTorch/XLA:
   ```bash
   pip install torch_xla
   ```

2. Configure environment variables:
   ```bash
   export PJRT_DEVICE=TPU
   ```

3. Verify XLA installation:
   ```bash
   python -c "import torch_xla; print(torch_xla.__version__)"
   ```

Sources: [README.md:143-153]()

## Dependency Structure

The Gemma package has the following core dependencies:

```mermaid
graph TD
    gemma["gemma package"]
    pytorch["PyTorch (>=2.0.0)"]
    sentencepiece["sentencepiece"]
    numpy["NumPy"]
    typingext["typing_extensions"]
    
    subgraph "Optional Dependencies"
        torchxla["torch_xla (for TPU)"]
        pillow["Pillow (for Multimodal)"]
        transformers["transformers (for Multimodal)"]
    end
    
    gemma --> pytorch
    gemma --> sentencepiece
    gemma --> numpy
    gemma --> typingext
    
    gemma -.-> torchxla
    gemma -.-> pillow
    gemma -.-> transformers
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
    class gemma,pytorch,sentencepiece,numpy,typingext,torchxla,pillow,transformers default
```

Sources: [setup.py:33-37]()

## Model Checkpoints

After installing the package, you'll need to download the model checkpoints separately:

1. Download from Kaggle:
   - [Gemma 3](https://www.kaggle.com/models/google/gemma-3/pyTorch)
   - [Gemma 2](https://www.kaggle.com/models/google/gemma-2/pyTorch)
   - [Gemma](https://www.kaggle.com/models/google/gemma/pyTorch)

2. Or from Hugging Face:
   ```bash
   pip install huggingface_hub
   huggingface-cli download google/gemma-3-4b-it-pytorch
   ```

Sources: [README.md:21-46]()

## Verification and Testing

After installation, verify that Gemma is working correctly:

### Basic verification

```python
import gemma
print(gemma.__version__)
```

### Testing with a simple example

For text-only models, create a simple script:

```python
import torch
from gemma import config, model, tokenizer

# Load configuration
cfg = config.get_model_config("2b")  # Or another variant
model = model.GemmaForCausalLM(cfg)

# Load weights (replace with your checkpoint path)
model.load_weights("/path/to/checkpoint")

# Create tokenizer
tokenizer = tokenizer.Tokenizer("/path/to/tokenizer.spm")

# Run a simple inference
input_text = "Hello, my name is"
input_ids = tokenizer.encode(input_text)
input_ids_tensor = torch.tensor([input_ids], dtype=torch.long)

# Generate text
with torch.no_grad():
    output = model.generate(input_ids_tensor, max_length=50)
    
print(tokenizer.decode(output[0].tolist()))
```

## Troubleshooting

Common installation issues:

| Issue | Solution |
|-------|----------|
| ImportError: No module named 'gemma' | Verify installation with `pip list \| grep gemma` |
| CUDA not available | Check CUDA installation with `nvidia-smi` and ensure PyTorch CUDA version matches |
| Out of memory errors | Reduce batch size or use a smaller model variant |
| XLA device not found | Ensure PyTorch/XLA is properly installed and PJRT_DEVICE is set correctly |

Sources: [README.md:59-170]()

## Next Steps

After successfully installing the Gemma package, refer to:
- [Text Generation with PyTorch](#4.1) for running basic inference
- [XLA Inference](#4.2) for running on TPUs or with XLA
- [Multimodal Inference](#4.3) for using models with images

Sources: [README.md:53-170]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides guidelines and instructions for contributing to the Gemma PyTorch repository. It outlines the process for submitting changes, code standards, and legal requirements that contributors must follow. For information about using the Gemma models for inference, see [Usage & Inference](#4).

## Contributing Overview

The Gemma PyTorch repository welcomes contributions from the community to help improve the implementation of Gemma models. Contributions can include:

- Bug fixes
- Feature enhancements
- Documentation improvements
- Performance optimizations
- Test improvements

The project is licensed under the Apache License 2.0, and all contributions must adhere to this license.

Sources: [CONTRIBUTING.md:1-4](), [LICENSE:1-201]()

## Before You Begin

### Sign the Contributor License Agreement

All contributions to the Gemma PyTorch repository must be accompanied by a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project while you retain the copyright to your contribution.

To sign the CLA:
1. Visit https://cla.developers.google.com/
2. If you or your current employer have already signed the Google CLA, you may not need to do it again
3. Sign the appropriate CLA (individual or corporate)

### Review Community Guidelines

The project follows Google's Open Source Community Guidelines. Make sure to familiarize yourself with these guidelines before contributing.

Sources: [CONTRIBUTING.md:8-24]()

## Contribution Workflow

The following diagram illustrates the typical workflow for contributing to the Gemma PyTorch repository:

```mermaid
flowchart TD
    A["Find an issue or feature to work on"] --> B["Fork the repository"]
    B --> C["Set up development environment"]
    C --> D["Make changes on a new branch"]
    D --> E["Test your changes"]
    E --> F["Submit a pull request"]
    F --> G["Address review feedback"]
    G --> H["Pull request is merged"]
    
    style A stroke-width:2px
    style H stroke-width:2px
```

### Finding Issues to Work On

Check the GitHub Issues page for:
- Bugs labeled with "good first issue"
- Feature requests
- Documentation improvements
- Performance optimizations

### Development Setup

To set up your development environment:

1. Fork the repository on GitHub
2. Clone your fork locally
3. Set up the development environment using one of the Docker configurations:

| Docker Configuration | Use Case | Command |
|-------------|----------|---------|
| docker/Dockerfile | CPU/GPU development | `docker build -f docker/Dockerfile ./ -t gemma:dev` |
| docker/xla.Dockerfile | TPU development | `docker build -f docker/xla.Dockerfile ./ -t gemma_xla:dev` |
| docker/xla_gpu.Dockerfile | XLA on GPU | `docker build -f docker/xla_gpu.Dockerfile ./ -t gemma_xla_gpu:dev` |

Sources: [README.md:67-73](), [README.md:108-121]()

### Making Changes

1. Create a new branch for your changes from the main branch
2. Make your code changes following the project's code style
3. Add or update tests to cover your changes
4. Update documentation as necessary

### Testing Your Changes

Make sure to test your changes thoroughly before submitting a pull request. Test with different hardware configurations if possible (CPU, GPU, TPU).

Basic testing can be done using the scripts in the `scripts/` directory:
- `run.py` for PyTorch CPU/GPU
- `run_xla.py` for XLA (TPU/GPU)
- `run_multimodal.py` for multimodal models

Sources: [README.md:83-103](), [README.md:123-170]()

### Submitting Pull Requests

1. Push your changes to your fork
2. Create a pull request to the main repository
3. Provide a clear description of the changes and reference any related issues
4. Wait for review feedback

### Code Review Process

All submissions require review through GitHub pull requests:

1. Your pull request will be reviewed by project maintainers
2. Address any feedback or requested changes
3. Once approved, your pull request will be merged

Sources: [CONTRIBUTING.md:27-34]()

## Project Structure

This diagram illustrates the main components of the Gemma PyTorch implementation that contributors might work on:

```mermaid
graph TD
    subgraph "Core Model Components"
        Config["GemmaConfig\n(config.py)"]
        Model["GemmaForCausalLM\n(model.py)"]
        ModelXLA["GemmaForCausalLM XLA\n(model_xla.py)"]
        Tokenizer["Tokenizer\n(tokenizer.py)"]
    end
    
    subgraph "Runtime Scripts"
        RunScript["run.py"]
        RunXLA["run_xla.py"]
        RunMultimodal["run_multimodal.py"]
    end
    
    subgraph "Multimodal Extensions"
        Gemma3["Gemma3ForMultimodalLM\n(gemma3_model.py)"]
        Preprocessor["Image Preprocessing\n(gemma3_preprocessor.py)"]
    end
    
    subgraph "Deployment"
        Docker["Dockerfile"]
        DockerXLA["xla.Dockerfile"]
        DockerXLAGPU["xla_gpu.Dockerfile"]
    end
    
    Config --> |configures| Model
    Config --> |configures| ModelXLA
    Config --> |configures| Gemma3
    
    Model --> |used by| RunScript
    ModelXLA --> |used by| RunXLA
    Gemma3 --> |used by| RunMultimodal
    
    RunScript -.-> |deployed via| Docker
    RunXLA -.-> |deployed via| DockerXLA
    RunXLA -.-> |deployed via| DockerXLAGPU
    RunMultimodal -.-> |deployed via| Docker
```

Understanding how these components interact is crucial for effective contributions. Each color-coded section represents a different aspect of the codebase that you might work on.

## Contribution Focus Areas

The following diagram shows specific areas where contributions are particularly valuable:

```mermaid
graph TD
    subgraph "Performance Optimizations"
        XLAOptimizations["XLA Implementation\n(model_xla.py)"]
        ModelParallelism["Model Parallelism\n(xla_model_parallel.py)"]
        Quantization["Model Quantization"]
    end
    
    subgraph "Feature Enhancements"
        MultimodalImprovements["Multimodal Capabilities\n(gemma3_model.py)"]
        SamplingMethods["Sampling Methods\n(model.py)"]
        NewArchitectures["New Architecture Variants\n(config.py)"]
    end
    
    subgraph "Documentation & Examples"
        UsageExamples["Inference Examples\n(scripts/)"]
        APIDocumentation["API Documentation"]
        Tutorials["Tutorials and Guides"]
    end
    
    subgraph "Testing & Validation"
        UnitTests["Unit Tests"]
        ModelValidation["Model Validation"]
        PerformanceBenchmarks["Performance Benchmarks"]
    end
    
    Performance["Performance"]
    Features["Features"]
    Docs["Documentation"]
    Testing["Testing"]
    
    XLAOptimizations --> Performance
    ModelParallelism --> Performance
    Quantization --> Performance
    
    MultimodalImprovements --> Features
    SamplingMethods --> Features
    NewArchitectures --> Features
    
    UsageExamples --> Docs
    APIDocumentation --> Docs
    Tutorials --> Docs
    
    UnitTests --> Testing
    ModelValidation --> Testing
    PerformanceBenchmarks --> Testing
```

## Coding Standards

When contributing code to the Gemma PyTorch repository, please adhere to the following standards:

1. **Python Style**: Follow the [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
2. **Documentation**: Include docstrings for all public functions, classes, and methods
3. **Type Hints**: Use type hints throughout the codebase
4. **Testing**: Add tests for new functionality and ensure existing tests pass
5. **Backward Compatibility**: Maintain backward compatibility where possible

## Legal Requirements

### License

The Gemma PyTorch repository is licensed under the Apache License 2.0. All contributions must comply with this license.

Key points from the license:
- You are free to use, modify, and distribute the code
- You must include the original copyright notice
- You must indicate significant changes made to the code
- The code is provided "as is" without warranties

### Contribution Terms

Unless explicitly stated otherwise, any contribution intentionally submitted for inclusion in the Gemma PyTorch repository shall be under the terms and conditions of the Apache License 2.0, without any additional terms or conditions.

Sources: [LICENSE:1-201](), [CONTRIBUTING.md:30-34]()

## Summary

Contributing to the Gemma PyTorch repository involves following established open-source practices while adhering to specific legal requirements. By following the guidelines outlined in this document, you can help improve the PyTorch implementation of Gemma models and extend their capabilities.

For more information about the specific components of the repository that you might want to contribute to, see:
- [Model Architecture](#2) for details on how the model is structured
- [Multimodal Capabilities](#3) for information about image+text capabilities
- [Usage & Inference](#4) for insight into how the models are used
- [Deployment](#5) for deployment-related aspects

Sources: [CONTRIBUTING.md:1-34](), [README.md:1-187]()