# Page: StableLM Overview

# StableLM Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the StableLM repository, which contains a collection of open-source language models developed by Stability AI. It covers the various model variants, their architectures, training methodologies, and basic usage patterns. For detailed information about specific implementations, see [Model Architecture](#2), [Training Process](#3), or [Usage Guide](#5).

Sources: [README.md:1-6]()

## Model Family Overview

StableLM consists of several model variants that differ in parameter count, training methodology, and intended use cases. All models are decoder-only transformers based on similar architectural principles but with varying scales and optimizations.

```mermaid
graph TD
    subgraph "StableLM_Family"
        SLM["StableLM"]
        SLM3B4E1T["StableLM-3B-4E1T"]
        SLMAlphaV2["StableLM-Alpha-v2"]
        SLMAlpha["StableLM-Alpha"]
        StableVicuna["StableVicuna-13B"]
        
        SLM --> SLM3B4E1T
        SLM --> SLMAlphaV2
        SLM --> SLMAlpha
        SLM --> StableVicuna
        
        SLMAlphaV2 --> SLMAlphaV2_3B["StableLM-Base-Alpha-3B-v2"]
        SLMAlphaV2 --> SLMAlphaV2_7B["StableLM-Base-Alpha-7B-v2"]
        
        SLMAlpha --> SLMAlpha_3B["StableLM-Base-Alpha-3B"]
        SLMAlpha --> SLMAlpha_7B["StableLM-Base-Alpha-7B"]
        
        SLMAlpha_3B --> SLMTunedAlpha_3B["StableLM-Tuned-Alpha-3B"]
        SLMAlpha_7B --> SLMTunedAlpha_7B["StableLM-Tuned-Alpha-7B"]
    end
```

Sources: [README.md:28-29](), [README.md:95-100](), [README.md:140-149](), [README.md:151-160]()

### Key Model Variants

#### StableLM-3B-4E1T

The StableLM-3B-4E1T model is a 3 billion parameter language model trained on 1 trillion tokens for 4 epochs. This model implements the multi-epoch training regime to study the impact of repeated tokens on model performance.

Key specifications:
- 2.8 billion parameters
- 32 transformer layers
- 2560 hidden dimension
- 32 attention heads
- 4096 sequence length
- Rotary Position Embeddings (RoPE) applied to 25% of head dimensions
- Uses LayerNorm with learned bias terms
- GPT-NeoX tokenizer

Sources: [README.md:30-47]()

#### StableLM-Alpha v2

StableLM-Alpha v2 models improve upon the original Alpha models with architectural enhancements and better data quality. Available in both 3B and 7B parameter sizes.

Key improvements:
- SwiGLU activation function
- Higher-quality data sources
- Multi-stage context length extension (2048 → 4096)
- Improved parameter efficiency

Sources: [README.md:94-114]()

#### StableLM-Alpha

The original StableLM models trained on 1.5 trillion tokens, available in both base versions (pre-trained) and tuned versions (fine-tuned for conversational use).

Key specifications:
- Available in 3B and 7B parameter sizes
- 4096 context length
- Fine-tuned versions use a mix of conversational datasets

Sources: [README.md:139-149]()

#### StableVicuna

StableVicuna is an RLHF (Reinforcement Learning from Human Feedback) fine-tuned version of Vicuna-13B, which itself is derived from LLaMA-13B. Released as delta weights due to licensing restrictions of the original LLaMA model.

Sources: [README.md:151-160]()

## Architecture Overview

StableLM models follow a decoder-only transformer architecture with variations in specific implementation details based on the model version.

```mermaid
graph TD
    subgraph "StableLM_Architecture"
        Input["Input Token Embeddings"]
        PE["Rotary Positional Embeddings"]
        
        subgraph "Transformer_Layers"
            direction TB
            LN1["LayerNorm"]
            Attn["Self-Attention"]
            LN2["LayerNorm"]
            FFN["Feed-Forward Network"]
        end
        
        Output["Output Layer"]
        
        Input --> LN1
        PE --> Attn
        LN1 --> Attn
        Attn --> LN2
        LN2 --> FFN
        FFN --> Output
    end
```

Sources: [README.md:40-50](), [README.md:95-96]()

The architecture varies slightly between model variants:
- StableLM-3B-4E1T uses LayerNorm with learned bias terms
- StableLM-Alpha v2 incorporates SwiGLU activation in the feed-forward network
- All models utilize Rotary Position Embeddings (RoPE) applied to a portion of head dimensions

## Training Methodology

StableLM models are trained using a multi-stage approach with variations in data sources and training regimes across different model variants.

```mermaid
flowchart TD
    subgraph "Training_Pipeline"
        direction TB
        Data["Data Sources"]
        Preprocessing["Data Preprocessing"]
        Pretraining["Pre-training Stage"]
        ContextExt["Context Length Extension"]
        FineTuning["Fine-tuning Stage"]
        
        Data --> Preprocessing
        Preprocessing --> Pretraining
        Pretraining --> ContextExt
        ContextExt --> FineTuning
    end
    
    subgraph "Data_Sources"
        RefinedWeb["Falcon RefinedWeb"]
        RedPajama["RedPajama-Data"]
        ThePile["The Pile"]
        StarCoder["StarCoder"]
    end
    
    subgraph "Fine-tuning_Data"
        Alpaca["Stanford Alpaca"]
        GPT4all["gpt4all"]
        ShareGPT["ShareGPT52K"]
        Dolly["Dolly"]
        HH["Anthropic HH"]
    end
    
    Data_Sources --> Data
    Fine-tuning_Data --> FineTuning
```

Sources: [README.md:52-56](), [README.md:102-114](), [README.md:143-143]()

### Training Data

The models are trained on a mixture of public datasets:
- Falcon RefinedWeb extract
- RedPajama-Data
- The Pile (with specific subsets excluded)
- StarCoder (for code capabilities)

Fine-tuned conversational models additionally use:
- Stanford Alpaca
- gpt4all
- ShareGPT52K
- Dolly
- Anthropic HH datasets

Sources: [README.md:52-56](), [README.md:109-114](), [README.md:143-143]()

### Training Configurations

Training configurations are specified in YAML files in the repository. For example, the StableLM-3B-4E1T configuration can be found in `stablelm-3b-4e1t.yml`.

The StableLM-Alpha v2 models use a multi-stage approach for context length extension:
1. Initial training with 2048 context length
2. Extended training with 4096 context length

Sources: [README.md:59-60](), [README.md:104-106]()

## Model Performance

StableLM models are evaluated on a variety of benchmark tasks using the `lm-evaluation-harness` framework. Evaluation results are stored in the repository under the `evals` directory.

Key benchmark tasks include:
- ARC Challenge/Easy (commonsense reasoning)
- BoolQ (question answering)
- HellaSwag (situational commonsense reasoning)
- LAMBADA (language modeling)
- OpenBookQA (knowledge-based QA)
- PIQA (physical commonsense reasoning)
- SciQ (science question answering)
- Winogrande (commonsense reasoning)
- TruthfulQA (truthfulness evaluation)
- SIQA (social interaction reasoning)

Sources: [README.md:62-89](), [README.md:118-138]()

## Usage Guide

StableLM models are hosted on the Hugging Face hub and can be used with the Transformers library for inference.

```mermaid
flowchart LR
    subgraph "Inference_Pipeline"
        Tokenizer["Tokenizer"]
        Model["StableLM Model"]
        StoppingCriteria["StoppingCriteria"]
        Output["Generated Output"]
        
        Tokenizer --> Model
        StoppingCriteria --> Model
        Model --> Output
    end
```

Sources: [README.md:162-201]()

### Basic Usage Example

To use a StableLM model for inference, you typically need to:
1. Load the model and tokenizer from Hugging Face
2. Define a system prompt and user input
3. Configure generation parameters
4. Handle stopping criteria

For tuned models like StableLM-Tuned-Alpha, the recommended prompt format is:
```
<|SYSTEM|>...<|USER|>...<|ASSISTANT|>...
```

Sources: [README.md:168-201]()

## Licensing Information

StableLM models are released under different licenses depending on the variant:

- Base model checkpoints (StableLM-Base-Alpha, StableLM-3B-4E1T) are licensed under CC BY-SA-4.0
- Fine-tuned checkpoints (StableLM-Tuned-Alpha) are licensed under CC BY-NC-SA-4.0
- StableVicuna is released as delta weights under CC BY-NC-SA-4.0
- Repository code is licensed under Apache License 2.0

Sources: [README.md:442-448]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/stablelm-2-12b.yml](configs/stablelm-2-12b.yml)
- [configs/stablelm-2-1_6b.yml](configs/stablelm-2-1_6b.yml)

</details>



This document provides a technical overview of the architecture used in StableLM models. It covers the core architectural components, design choices, and variants across the model family. For information about training processes and data, see [Training Process](#3).

## Core Architecture Overview

StableLM models follow a decoder-only transformer architecture, similar to models like LLaMA and GPT, but with specific architectural modifications. These models process text through a series of transformer layers, using self-attention mechanisms to capture relationships between tokens in the input sequence.

```mermaid
flowchart TB
    subgraph "StableLM Model Architecture"
        direction TB
        Input["Input Tokens"]
        Embed["Token Embeddings"]
        
        subgraph TransformerBlock["Transformer Block × N"]
            direction TB
            PreNorm1["Pre-Normalization"]
            Attention["Self-Attention"]
            PostAttention["Residual Connection"]
            PreNorm2["Pre-Normalization"]
            MLP["MLP Block"]
            PostMLP["Residual Connection"]
        end
        
        Output["Output Logits"]
        UnembeddingLayer["Linear Layer (Unembedding)"]
        
        Input --> Embed
        Embed --> TransformerBlock
        TransformerBlock --> UnembeddingLayer
        UnembeddingLayer --> Output
        
        %% Inside the transformer block
        PreNorm1 --> Attention
        Attention --> PostAttention
        PostAttention --> PreNorm2
        PreNorm2 --> MLP
        MLP --> PostMLP
    end
    
    PositionalEncodings["Rotary Positional\nEncodings (RoPE)"] -.-> Attention
```

Sources: [README.md:40-50](), [configs/stablelm-2-1_6b.yml:6-22](), [configs/stablelm-2-12b.yml:6-28]()

## Model Variants and Parameters

StableLM comes in several variants with different parameter counts and architectural configurations. The following table compares key parameters across model variants:

| Model | Parameters | Layers | Hidden Size | Heads | Sequence Length | Attention Type |
|-------|------------|--------|------------|-------|----------------|---------------|
| StableLM-3B-4E1T | 2.80B | 32 | 2560 | 32 | 4096 | Standard multihead |
| StableLM-Alpha-3B (v1/v2) | 2.80B | 32 | 2560 | 32 | 4096 | Standard multihead |
| StableLM-Alpha-7B (v1/v2) | 6.89B | Varies | Varies | Varies | 4096 | Standard multihead |
| StableLM-2-1.6B | 1.6B | 24 | 2048 | 32 | 4096 | Standard multihead |
| StableLM-2-12B | ~12B | 40 | 5120 | 32 (8 KV heads) | 4096 | Grouped query attention |

```mermaid
graph TD
    subgraph "StableLM Family Architecture Variants"
        direction TB
        
        Standard["Standard Attention\nModels"]
        GQA["Grouped Query\nAttention Models"]
        
        Standard --> SLM3B["StableLM-3B-4E1T\n32 layers, 2560 hidden size"]
        Standard --> SLMAlpha3B["StableLM-Alpha-3B\n32 layers, 2560 hidden size"]
        Standard --> SLMAlpha7B["StableLM-Alpha-7B"]
        Standard --> SLM2_1_6B["StableLM-2-1.6B\n24 layers, 2048 hidden size"]
        
        GQA --> SLM2_12B["StableLM-2-12B\n40 layers, 5120 hidden size\n8 KV heads"]
    end
```

Sources: [README.md:36-50](), [README.md:95-100](), [configs/stablelm-2-1_6b.yml:6-22](), [configs/stablelm-2-12b.yml:6-28]()

## Attention Mechanism

StableLM models implement different attention mechanisms depending on the variant. The base models use standard multi-head attention, while StableLM-2-12B implements grouped query attention for higher efficiency.

```mermaid
flowchart LR
    subgraph "Self-Attention Mechanisms in StableLM"
        direction TB
        
        subgraph "Standard Multi-Head Attention"
            direction TB
            Input1["Input"]
            QKV1["Q, K, V Linear Projections"]
            Heads1["32 Attention Heads"]
            Output1["Output"]
            
            Input1 --> QKV1
            QKV1 --> Heads1
            Heads1 --> Output1
        end
        
        subgraph "Grouped Query Attention (GQA)"
            direction TB
            Input2["Input"]
            QKV2["Q, K, V Linear Projections"]
            Heads2["32 Query Heads"]
            KVHeads["8 Key-Value Heads"]
            Output2["Output"]
            
            Input2 --> QKV2
            QKV2 --> Heads2
            QKV2 --> KVHeads
            Heads2 --> Output2
            KVHeads --> Output2
        end
    end
```

Key attention features:
- Standard multi-head attention in most models
- Grouped query attention in StableLM-2-12B (32 query heads sharing 8 key-value heads)
- Flash attention implementation for computational efficiency
- Optional QK normalization in some variants (StableLM-2-12B)
- No bias terms in attention linear layers (`use_bias_in_attn_linear: false`)

Sources: [configs/stablelm-2-1_6b.yml:14-18, 33-35, 41-45](), [configs/stablelm-2-12b.yml:14-20, 36-38, 42-45]()

## Position Embeddings

All StableLM models use Rotary Position Embeddings (RoPE) instead of absolute or learned position embeddings. This implementation allows the model to better generalize to unseen sequence lengths.

```mermaid
flowchart TB
    subgraph "Rotary Position Embeddings in StableLM"
        direction TB
        
        Input["Query/Key Vectors"]
        
        subgraph "RoPE Application"
            direction TB
            Split["Split into Head Dimensions"]
            Apply["Apply RoPE to first 25% of dimensions"]
            Recombine["Recombine Dimensions"]
        end
        
        Output["Position-Encoded Vectors"]
        
        Input --> Split
        Split --> Apply
        Apply --> Recombine
        Recombine --> Output
    end
```

Key RoPE characteristics:
- Applied to the first 25% of head dimensions (`rotary_pct: 0.25`)
- Not interleaved (GPT-NeoX style implementation)
- Base frequency of 10,000 for StableLM-2-12B (configurable in some models)
- Enables better handling of variable sequence lengths
- Helps with context length extension

Sources: [README.md:48](), [configs/stablelm-2-1_6b.yml:16-18](), [configs/stablelm-2-12b.yml:18-21]()

## MLP and Activation Functions

The feed-forward network in StableLM models uses a gated MLP architecture with SiLU (Swish) activation functions. The v2 models incorporate SwiGLU activations for improved performance.

```mermaid
flowchart LR
    subgraph "MLP Block in StableLM"
        direction TB
        
        Input["Layer Input"]
        
        subgraph "Gated MLP"
            direction TB
            Split["Split into Gate and Value Paths"]
            
            subgraph "Gate Path"
                Gate["Linear Projection"]
                Activate1["SiLU Activation"]
            end
            
            subgraph "Value Path"
                Value["Linear Projection"]
            end
            
            Multiply["Element-wise Multiplication"]
            Project["Output Projection"]
        end
        
        Output["Layer Output"]
        
        Input --> Split
        Split --> Gate
        Split --> Value
        Gate --> Activate1
        Activate1 --> Multiply
        Value --> Multiply
        Multiply --> Project
        Project --> Output
    end
```

MLP features:
- Gated MLP architecture (`mlp_type: "gated"`)
- SiLU activation function (`activation: "silu"`)
- SwiGLU in Alpha v2 models
- Dimensions multiple of 256 for efficiency (`mlp_multiple_of: 256`)
- No bias terms in MLP layers (`use_bias_in_mlp: false`)

Sources: [README.md:95-96](), [configs/stablelm-2-1_6b.yml:19-24, 35](), [configs/stablelm-2-12b.yml:22-27, 38]()

## Normalization Layers

StableLM models use different normalization approaches:

- StableLM-3B-4E1T uses LayerNorm with learned bias terms
- Later models use LayerNorm without bias terms
- Pre-normalization architecture (norm before attention and MLP)
- StableLM-2-12B includes QK normalization for attention stability

```mermaid
flowchart TB
    subgraph "Normalization in StableLM"
        direction TB
        
        subgraph "LayerNorm with Bias (3B-4E1T)"
            LNB["x → (x - mean(x)) / sqrt(var(x) + ε) * γ + β"]
        end
        
        subgraph "LayerNorm without Bias (Later Models)"
            LN["x → (x - mean(x)) / sqrt(var(x) + ε) * γ"]
        end
        
        subgraph "QK Normalization (StableLM-2-12B)"
            QKN["Normalize Query and Key Vectors\nBefore Attention Computation"]
        end
    end
```

Sources: [README.md:49](), [configs/stablelm-2-1_6b.yml:16, 33](), [configs/stablelm-2-12b.yml:16-17, 36-37]()

## Residual Connections

StableLM models employ different residual connection patterns:

- Standard residual connections in most models
- GPT-J style residual connections in StableLM-2-12B

```mermaid
flowchart TB
    subgraph "Residual Connection Patterns"
        direction TB
        
        subgraph "Standard Residual"
            SR_In["x"]
            SR_Block["f(x)"]
            SR_Out["x + f(x)"]
            
            SR_In --> SR_Block
            SR_In --> SR_Out
            SR_Block --> SR_Out
        end
        
        subgraph "GPT-J Style Residual"
            GPT_In["x"]
            GPT_Block["f(x)"]
            GPT_Out["x + f(x)"]
            GPT_Norm["Normalization"]
            
            GPT_In --> GPT_Block
            GPT_In --> GPT_Out
            GPT_Block --> GPT_Norm
            GPT_Norm --> GPT_Out
        end
    end
```

Sources: [configs/stablelm-2-1_6b.yml:23-24](), [configs/stablelm-2-12b.yml:26-27]()

## Weight Initialization

StableLM models use carefully selected initialization methods:

- Normal initialization for most weights (`init_method: "normal"`)
- Scaled normal initialization for output layers (`output_layer_init_method: "scaled_normal"`)
- Standard deviation typically set to 0.01-0.02
- No weight tying between embedding and output layers in most models

Sources: [configs/stablelm-2-1_6b.yml:27-30, 22](), [configs/stablelm-2-12b.yml:30-33, 25]()

## Context Length Extension

A key feature of StableLM models is their ability to handle up to 4096 tokens in context. This is achieved through:

- Rotary position embeddings that generalize better to unseen positions
- Multi-stage training approach for context length extension
- Training first at 2048 context length, then extended to 4096

For more details on context length extension, see the dedicated page: [Context Length Extension](#2.3).

Sources: [README.md:95-107]()

## Tokenization

StableLM models use different tokenizers depending on the variant:

- StableLM-3B-4E1T uses the GPT-NeoX tokenizer
- StableLM-2 models use a Tiktoken tokenizer

The choice of tokenizer affects the model's handling of text and its vocabulary size.

Sources: [README.md:50](), [configs/stablelm-2-1_6b.yml:121-122](), [configs/stablelm-2-12b.yml:128-129]()

## Model Specific Architectures

For detailed architecture information about specific model variants, see these dedicated pages:

- [StableLM-2 Architecture](#2.1) - Details on StableLM-2 1.6B and 12B variants
- [StableLM-Alpha Architecture](#2.2) - Information on StableLM-Alpha base and tuned models

---

# Page: StableLM-2 Architecture

# StableLM-2 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/stablelm-2-12b.yml](configs/stablelm-2-12b.yml)
- [configs/stablelm-2-1_6b.yml](configs/stablelm-2-1_6b.yml)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the StableLM-2 architecture, focusing on its core design principles and the specific implementations in the 1.6B and 12B parameter variants. This page covers the transformer architecture, attention mechanisms, and other key components that define the StableLM-2 models. For information about the StableLM-Alpha architecture, see [StableLM-Alpha Architecture](#2.2).

## Overall Architecture Design

StableLM-2 follows a decoder-only transformer architecture with several modern enhancements for improved performance and efficiency. The models are designed for a 4096-token context length and use rotary positional embeddings for better handling of positional information.

```mermaid
flowchart TD
    subgraph "StableLM-2 Architecture"
        Input["Input Tokens"] --> Embed["Token Embeddings"]
        Embed --> TransformerStack["Transformer Stack"]
        
        subgraph TransformerStack["Transformer Layers (24 or 40)"]
            Pre["Pre-Normalization\n(LayerNorm)"] --> Attn["Self-Attention\n(Regular or Grouped-Query)"]
            Attn --> ResA["Residual Connection"]
            ResA --> Pre2["Pre-Normalization\n(LayerNorm)"]
            Pre2 --> FFN["Feed Forward Network\n(Gated SwiGLU)"]
            FFN --> ResB["Residual Connection"]
        end
        
        TransformerStack --> LMHead["Language Model Head"]
        RoPE["Rotary Positional\nEmbeddings"] ---> Attn
    end
```

Sources: [configs/stablelm-2-1_6b.yml:6-25](), [configs/stablelm-2-12b.yml:6-28]()

### Key Architectural Features

StableLM-2 models incorporate several important architectural features:

1. **Pre-normalization**: LayerNorm is applied before attention and feed-forward layers
2. **Rotary Positional Embeddings**: Applied to 25% of head dimensions
3. **Gated MLP**: Uses SiLU (Sigmoid Linear Unit) activation
4. **Bias-free design**: No biases in normalization layers, attention projections, or MLP
5. **Flash Attention**: Used for efficient attention computation

Sources: [configs/stablelm-2-1_6b.yml:13-25](), [configs/stablelm-2-12b.yml:13-28]()

## Model Variants

The two primary variants of StableLM-2 are the 1.6B and 12B parameter models, which differ in scale and some architectural details.

### Parameter Comparison

| Feature | StableLM-2-1.6B | StableLM-2-12B |
|---------|-----------------|----------------|
| Parameters | ~1.6 billion | ~12 billion |
| Layers | 24 | 40 |
| Hidden Size | 2048 | 5120 |
| Attention Heads | 32 | 32 |
| KV Heads | 32 (standard) | 8 (grouped-query) |
| QK Normalization | No | Yes |
| Model Parallelism | 1 | 2 |
| Residual Style | Standard | GPT-J style |

Sources: [configs/stablelm-2-1_6b.yml:3-24](), [configs/stablelm-2-12b.yml:3-28]()

## StableLM-2-1.6B Architecture

The 1.6B variant uses a standard transformer architecture with multihead attention and approximately 1.6 billion parameters.

```mermaid
flowchart TD
    subgraph "StableLM-2-1.6B Block"
        direction LR
        
        Input["Input"] --> PreLN["LayerNorm"]
        PreLN --> MHA["MultiHead Attention\n(32 heads)"]
        MHA --> Add1["+"]
        Input --> Add1
        
        Add1 --> PreLN2["LayerNorm"]
        PreLN2 --> GatedMLP["Gated MLP\n(SiLU activation)"]
        GatedMLP --> Add2["+"]
        Add1 --> Add2
        
        Add2 --> Output["Output"]
        
        RoPE["RoPE\n(25% of dims)"] --> MHA
    end
```

Sources: [configs/stablelm-2-1_6b.yml:7-24]()

### Attention Mechanism

The 1.6B model uses standard multi-head attention with 32 heads. Each head attends to the full input sequence independently, with separate projections for queries, keys, and values.

### Model Initialization and Regularization

- Initialization: Normal distribution with 0.02 standard deviation
- Output layer: Scaled normal initialization
- Weight decay: 0.1
- No dropout in both attention and hidden layers

Sources: [configs/stablelm-2-1_6b.yml:27-36](), [configs/stablelm-2-1_6b.yml:90-93]()

## StableLM-2-12B Architecture

The 12B variant scales up the architecture with more layers and width, while also introducing architectural improvements.

```mermaid
flowchart TD
    subgraph "StableLM-2-12B Block"
        direction LR
        
        Input["Input"] --> PreLN["LayerNorm"]
        PreLN --> GQA["Grouped-Query Attention\n(32 Q heads, 8 KV heads)"]
        GQA --> Add1["+"]
        Input --> Add1
        
        Add1 --> PreLN2["LayerNorm"]
        PreLN2 --> GatedMLP["Gated MLP\n(SiLU activation)"]
        GatedMLP --> Add2["+"]
        Add1 --> Add2
        
        Add2 --> Output["Output"]
        
        RoPE["RoPE\n(25% of dims)"] --> GQA
        QKNorm["QK Normalization"] --> GQA
    end
```

Sources: [configs/stablelm-2-12b.yml:7-28]()

### Grouped-Query Attention

The 12B model uses Grouped-Query Attention (GQA), a more efficient alternative to Multi-Head Attention that reduces memory requirements:

- 32 query heads grouped into 8 key-value pairs
- Each group of 4 query heads shares the same key-value head
- Significantly reduces memory and computational requirements while maintaining performance

```mermaid
flowchart TD
    subgraph "Grouped-Query Attention"
        Input["Input"] --> Q["Query Projection\n(32 heads)"]
        Input --> K["Key Projection\n(8 heads)"]
        Input --> V["Value Projection\n(8 heads)"]
        
        Q1["Q Head 1"] --> Attn1["Attention 1"]
        Q2["Q Head 2"] --> Attn1
        Q3["Q Head 3"] --> Attn1
        Q4["Q Head 4"] --> Attn1
        
        K1["K Head 1"] --> Attn1
        V1["V Head 1"] --> Attn1
        
        Attn1 --> Concat["Concatenation"]
        Attn2["Attention 2"] --> Concat
        AttnDots["..."] --> Concat
        Attn8["Attention 8"] --> Concat
        
        Concat --> Proj["Output Projection"]
    end
```

Sources: [configs/stablelm-2-12b.yml:14-15]()

### QK Normalization

The 12B model adds QK normalization, which normalizes the query and key vectors before computing attention scores:

- Helps stabilize training for larger models
- Improves convergence by preventing attention scores from becoming too large or too small
- Similar to RMSNorm but applied specifically to the query-key interaction

Sources: [configs/stablelm-2-12b.yml:16]()

### GPT-J Style Residual Connections

The 12B model uses GPT-J style residual connections, which differ from the standard residual connections:

- In standard residuals: `output = input + sublayer(norm(input))`
- In GPT-J residuals: The original input bypasses both the attention and MLP blocks
- This can help with training stability in deeper networks

Sources: [configs/stablelm-2-12b.yml:26-27]()

## Technical Implementation Details

Both models use:
- Rotary position embeddings (RoPE) at 25% of head dimensions
- Flash Attention for efficient attention computation
- No bias terms in normalization, attention, and MLP layers
- BFloat16 precision for training
- Sequence length of 4096 tokens

### Initialization Strategy

| Aspect | StableLM-2-1.6B | StableLM-2-12B |
|---------|-----------------|----------------|
| Init Method | Normal | Normal |
| Init Std | 0.02 | 0.01 |
| Output Layer Init | Scaled Normal | Scaled Normal |

Sources: [configs/stablelm-2-1_6b.yml:27-30](), [configs/stablelm-2-12b.yml:30-33]()

## Comparison with Other StableLM Models

StableLM-2 models incorporate several architectural improvements over previous StableLM models:

1. Modern attention mechanisms (Grouped-Query Attention in 12B)
2. QK normalization in the 12B model
3. Gated MLP with SiLU activation
4. Bias-free design for better parameter efficiency

Sources: [configs/stablelm-2-1_6b.yml](), [configs/stablelm-2-12b.yml]()

---

# Page: StableLM-Alpha Architecture

# StableLM-Alpha Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/stablelm-base-alpha-3b.yml](configs/stablelm-base-alpha-3b.yml)
- [configs/stablelm-base-alpha-7b.yml](configs/stablelm-base-alpha-7b.yml)

</details>



This page documents the architecture of StableLM-Alpha models, including both base and tuned variants. StableLM-Alpha represents Stability AI's first generation of open-source language models released in April 2023, available in 3B and 7B parameter sizes. For information about the newer StableLM-2 architecture, see [StableLM-2 Architecture](#2.1). For details on context length extension techniques used in these models, see [Context Length Extension](#2.3).

## Model Variants Overview

StableLM-Alpha is available in two parameter sizes (3B and 7B) and two training configurations (Base and Tuned):

| Variant | Parameters | Training Tokens | Context Length | Purpose |
|---------|------------|-----------------|----------------|---------|
| StableLM-Base-Alpha-3B | 3.6B | 800B | 4096 | General-purpose text generation |
| StableLM-Base-Alpha-7B | 7.9B | 800B | 4096 | General-purpose text generation with higher capabilities |
| StableLM-Tuned-Alpha-3B | 3.6B | Base model + fine-tuning | 4096 | Conversational assistant |
| StableLM-Tuned-Alpha-7B | 7.9B | Base model + fine-tuning | 4096 | Conversational assistant with higher capabilities |

Sources: [README.md:140-148]()

## Core Architecture

StableLM-Alpha models employ a decoder-only transformer architecture with several key design choices that optimize for performance and capability.

```mermaid
flowchart TD
    subgraph "StableLM-Alpha Architecture"
        Input["Input Tokens"]
        Embed["Token Embeddings"]
        Pos["Rotary Position Encoding\n(RoPE 25% of dimensions)"]
        
        subgraph "Transformer Block (×16 layers)"
            direction TB
            LN1["LayerNorm"]
            Attn["Self-Attention\n(3B: 32 heads, 7B: 48 heads)"]
            Add1["+ Residual Connection\n(GPT-J style)"]
            LN2["LayerNorm"]
            MLP["MLP with GELU\n(3B: 4096, 7B: 6144)"]
            Add2["+ Residual Connection"]
        end
        
        LMHead["LM Head\n(No weight tying)"]
        Output["Output Logits"]
        
        Input --> Embed
        Embed --> Transformer
        Pos --> Attn
        Transformer --> LMHead
        LMHead --> Output
        
        LN1 --> Attn --> Add1
        Add1 --> LN2 --> MLP --> Add2
    end
```

Sources: [README.md:43-50](), [configs/stablelm-base-alpha-3b.yml:7-20](), [configs/stablelm-base-alpha-7b.yml:7-20]()

### Model Dimensions

The architecture dimensions vary between the 3B and 7B parameter models:

| Configuration | StableLM-Alpha-3B | StableLM-Alpha-7B |
|---------------|-------------------|-------------------|
| Layers | 16 | 16 |
| Hidden Size | 4096 | 6144 |
| Attention Heads | 32 | 48 |
| Head Dimension | 128 | 128 |
| MLP Intermediate Size | ~4× Hidden Size | ~4× Hidden Size |
| Sequence Length | 4096 | 4096 |
| Parameters | 3,638,525,952 | 7,869,358,080 |

Sources: [configs/stablelm-base-alpha-3b.yml:7-11](), [configs/stablelm-base-alpha-7b.yml:7-11]()

### Architectural Components

```mermaid
graph TD
    subgraph "Key Components"
        direction LR
        input["Input Token Stream"]
        emb["Token Embeddings"]
        rope["Rotary Position Embeddings"]
        attn["Flash Attention"]
        ln["LayerNorm"]
        mlp["MLP with GELU"]
        res["GPT-J Style Residual"]
        head["LM Head (No Weight Tying)"]
        
        input --> emb
        emb & rope --> attn
        attn --> ln
        ln --> mlp
        mlp --> res
        res --> head
    end
```

Sources: [README.md:48-50](), [configs/stablelm-base-alpha-3b.yml:13-29](), [configs/stablelm-base-alpha-7b.yml:13-29]()

Key architectural features include:

1. **Position Encoding**: Rotary Position Embeddings (RoPE) applied to the first 25% of attention head dimensions, which provides better throughput than applying to all dimensions
   
2. **Normalization**: LayerNorm for normalization layers (rather than RMSNorm)
   
3. **Attention**: Flash attention implementation for efficiency
   
4. **Activation**: GELU activation function in the MLP blocks
   
5. **Residual Connections**: GPT-J style residual connections
   
6. **Output Layer**: No weight tying between input embeddings and output layer

7. **Tokenizer**: GPT-NeoX tokenizer (same as used in the Pythia and other EleutherAI models)

Sources: [README.md:48-50](), [configs/stablelm-base-alpha-3b.yml:13-20](), [configs/stablelm-base-alpha-7b.yml:13-20]()

## Training Configuration

The StableLM-Alpha models were trained with the following optimization setup:

```mermaid
flowchart TB
    subgraph "Training Pipeline"
        direction TB
        data["Training Data\n(800B tokens)"]
        preproc["Tokenization\n(GPT-NeoX)"]
        train["Base Model Training"]
        finetune["Fine-tuning\n(Conversational)"]
        
        subgraph "Optimizer Configuration"
            adam["Adam Optimizer"]
            lr["Learning Rate\n3B: 1.6e-4\n7B: 1.5e-4"]
            decay["Weight Decay: 0.1"]
            schedule["Cosine LR Schedule"]
            warmup["1% Warmup"]
            clip["Gradient Clipping: 1.0"]
        end
        
        data --> preproc --> train --> finetune
        adam & lr & decay & schedule & warmup & clip --> train
    end
```

Sources: [configs/stablelm-base-alpha-3b.yml:31-40,65-87](), [configs/stablelm-base-alpha-7b.yml:31-40,65-87]()

### Optimizer Settings

| Setting | StableLM-Alpha-3B | StableLM-Alpha-7B |
|---------|-------------------|-------------------|
| Optimizer | Adam | Adam |
| Learning Rate | 1.6e-4 | 1.5e-4 |
| Beta Parameters | [0.9, 0.9999] | [0.9, 0.95] |
| Epsilon | 1.0e-6 | 1.0e-8 |
| Min Learning Rate | 1.6e-5 | 1.5e-5 |
| Weight Decay | 0.1 | 0.1 |
| LR Schedule | Cosine | Cosine |
| Warmup | 1% | 1% |
| Gradient Clipping | 1.0 | 1.0 |
| Precision | FP16 | FP16 |

Sources: [configs/stablelm-base-alpha-3b.yml:31-40,65-80](), [configs/stablelm-base-alpha-7b.yml:31-40,65-80]()

### Training Data

The base models were trained on approximately 800 billion tokens from a variety of sources, with the primary dataset building on The Pile. The data mixture includes diverse content types to develop general language capabilities.

For the tuned variants, models were fine-tuned with a combination of conversational datasets:

1. Stanford Alpaca
2. Nomic-AI's gpt4all
3. RyokoAI's ShareGPT52K
4. Databricks labs' Dolly
5. Anthropic's HH (Helpful and Harmless)

This fine-tuning process transformed the base models into conversational assistants capable of following instructions and engaging in dialogue.

Sources: [README.md:141-143]()

## Parallelism and Training Infrastructure

StableLM-Alpha models utilize several parallelism techniques to enable efficient training on distributed hardware:

```mermaid
graph TD
    subgraph "Training Parallelism"
        mp["Model Parallelism\n3B: MP=4\n7B: MP=2"]
        pp["Pipeline Parallelism=1"]
        zero["ZeRO Optimization\nStage 1"]
        ckpt["Activation Checkpointing"]
        
        mp --- pp
        mp --- zero
        mp --- ckpt
    end
```

Sources: [configs/stablelm-base-alpha-3b.yml:2-4,43-52,60-64](), [configs/stablelm-base-alpha-7b.yml:2-4,43-52,60-64]()

Key training infrastructure aspects:

1. **Model Parallelism**: 
   - 3B model uses model-parallel size of 4
   - 7B model uses model-parallel size of 2

2. **Pipeline Parallelism**: Both models use pipeline-parallel size of 1

3. **Gradient Accumulation and Batch Size**:
   - 3B: Micro-batch size per GPU of 32
   - 7B: Micro-batch size per GPU of 8

4. **ZeRO Optimization**: 
   - Stage 1 ZeRO optimization
   - Contiguous gradients
   - Overlap communication

5. **Activation Checkpointing**:
   - Checkpoint activations enabled
   - Partition activations
   - Synchronize each layer

Sources: [configs/stablelm-base-alpha-3b.yml:2-4,43-64](), [configs/stablelm-base-alpha-7b.yml:2-4,43-64]()

## Usage and Inference

StableLM-Tuned-Alpha models are designed to be used with a specific prompt format for conversational applications:

```
<|SYSTEM|># StableLM Tuned (Alpha version)
- StableLM is a helpful and harmless open-source AI language model developed by StabilityAI.
- StableLM is excited to be able to help the user, but will refuse to do anything that could be considered harmful to the user.
- StableLM is more than just an information source, StableLM is also able to write poetry, short stories, and make jokes.
- StableLM will refuse to participate in anything that could harm a human.
<|USER|>Your question here<|ASSISTANT|>
```

The models use special tokens to delineate different parts of the conversation:
- `<|SYSTEM|>`: Introduces system instructions
- `<|USER|>`: Indicates user input
- `<|ASSISTANT|>`: Indicates where the model should generate its response

When generating text, the model uses a set of special stop tokens (50278, 50279, 50277, 1, 0) to properly terminate generation.

Sources: [README.md:180-196]()

## Performance and Limitations

The original StableLM-Alpha models demonstrate capabilities in text generation, conversational responses, and creative writing but have some limitations common to early transformer language models:

1. The models occasionally produce factually incorrect information
2. Performance on reasoning tasks is limited compared to larger models or newer architectures
3. Potential for generating biased or inappropriate content without careful prompting

When compared in benchmarks, the StableLM-Alpha-v2 models (which came later) showed significant improvements over the original Alpha models, indicating the architectural limitations of the original design.

Sources: [README.md:121-138]()

## Relationship to Other StableLM Models

```mermaid
graph TD
    subgraph "StableLM Model Evolution"
        SLM-Alpha["StableLM-Alpha\n(April 2023)"]
        SLM-Alpha-v2["StableLM-Alpha-v2\n(August 2023)"]
        SLM-3B-4E1T["StableLM-3B-4E1T\n(Sept 2023)"]
        
        SLM-Alpha --> SLM-Alpha-v2
        SLM-Alpha-v2 --> SLM-3B-4E1T
        
        SLM-Alpha-base-3B["StableLM-Base-Alpha-3B"]
        SLM-Alpha-base-7B["StableLM-Base-Alpha-7B"]
        SLM-Alpha-tuned-3B["StableLM-Tuned-Alpha-3B"]
        SLM-Alpha-tuned-7B["StableLM-Tuned-Alpha-7B"]
        
        SLM-Alpha --> SLM-Alpha-base-3B & SLM-Alpha-base-7B
        SLM-Alpha-base-3B --> SLM-Alpha-tuned-3B
        SLM-Alpha-base-7B --> SLM-Alpha-tuned-7B
    end
```

Sources: [README.md:10-26]()

StableLM-Alpha represents the first generation of StableLM models, which have been improved upon in subsequent releases:

1. **StableLM-Alpha-v2** (August 2023): Introduced architectural improvements like SwiGLU activation and higher-quality data sources

2. **StableLM-3B-4E1T** (September 2023): A 3B parameter model pre-trained for 4 epochs on 1 trillion tokens, featuring architectural refinements

The original StableLM-Alpha architecture served as an important foundation for these later developments, setting the stage for Stability AI's ongoing language model research.

Sources: [README.md:10-26,95-96]()

---

# Page: Context Length Extension

# Context Length Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/stablelm-base-alpha-3b-v2-4k-extension.yml](configs/stablelm-base-alpha-3b-v2-4k-extension.yml)
- [configs/stablelm-base-alpha-7b-v2-4k-extension.yml](configs/stablelm-base-alpha-7b-v2-4k-extension.yml)

</details>



## Purpose and Scope

This document explains how context length extension is implemented in StableLM models, focusing on the methods used to increase the maximum sequence length that the models can process. Context length is a critical parameter that determines how much text a language model can "see" and generate in a single forward pass. For information about the base architectures of various StableLM models, see [Model Architecture](#2) and its subpages.

## What is Context Length Extension?

Context length extension is the process of increasing a language model's ability to handle longer sequences of tokens beyond its initial training context window. For StableLM models, this involves extending the context from an initial length (typically 2048 tokens) to a larger context window (4096 tokens).

```mermaid
flowchart LR
    subgraph "Context Length Extension"
        direction TB
        OriginalModel["Original Model\n(2048 tokens)"] --> ExtendedModel["Extended Model\n(4096 tokens)"]
    end
    
    subgraph "Benefits"
        direction TB
        LongerDocs["Longer Documents"]
        BetterMemory["Better Long-range Memory"]
        ComplexTasks["Complex Multi-step Tasks"]
    end
    
    ExtendedModel --> Benefits
    Benefits --> LongerDocs
    Benefits --> BetterMemory
    Benefits --> ComplexTasks
```

Sources: [configs/stablelm-base-alpha-3b-v2-4k-extension.yml](), [configs/stablelm-base-alpha-7b-v2-4k-extension.yml]()

## Implementation in StableLM

The StableLM models implement context length extension through a fine-tuning process that adapts pre-trained models to work with longer sequences. This approach preserves the knowledge learned during pre-training while enabling the model to handle longer contexts.

### Key Configuration Parameters

The extension process is controlled by several key parameters in the configuration files:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| seq-length | 4096 | Defines the maximum sequence length the model can process |
| max-position-embeddings | 4096 | Sets the maximum position embeddings available |
| pos-emb | rotary | Specifies the use of rotary position embeddings (RoPE) |
| rotary_pct | 0.25 | Percentage of head dimensions that use rotary embeddings |
| rotary_interleaved | false | Uses GPT-NeoX style non-interleaved RoPE |
| finetune | true | Indicates this is a fine-tuning process rather than pre-training |

Sources: [configs/stablelm-base-alpha-3b-v2-4k-extension.yml:10-11,16-18,109](), [configs/stablelm-base-alpha-7b-v2-4k-extension.yml:10-11,16-18,109]()

### Extension Architecture

```mermaid
flowchart TD
    subgraph "Context Length Extension Process"
        direction LR
        PretrainedModel["StableLM Base Model\n(2048 context)"]
        ExtensionFinetune["Context Extension\nFine-tuning"]
        ExtendedModel["Extended StableLM Model\n(4096 context)"]
        
        PretrainedModel --> ExtensionFinetune
        ExtensionFinetune --> ExtendedModel
    end
    
    subgraph "Configuration Updates"
        direction TB
        SeqLength["seq-length: 4096"]
        MaxPosEmb["max-position-embeddings: 4096"]
        RotaryConfig["pos-emb: rotary\nrotary_pct: 0.25"]
    end
    
    ExtensionFinetune --> Configuration
    Configuration --> SeqLength
    Configuration --> MaxPosEmb
    Configuration --> RotaryConfig
```

Sources: [configs/stablelm-base-alpha-3b-v2-4k-extension.yml:10-17](), [configs/stablelm-base-alpha-7b-v2-4k-extension.yml:10-17]()

## Position Embeddings for Extended Context

StableLM models use Rotary Position Embeddings (RoPE) to handle positional information. This is particularly important for context length extension, as RoPE has better extrapolation properties compared to absolute position embeddings.

### Rotary Position Embeddings Configuration

In StableLM models:

1. RoPE is applied to 25% of the head dimensions (`"rotary_pct": 0.25`)
2. The models use a non-interleaved implementation (`"rotary_interleaved": false`)
3. The configuration files include a commented option for linear position scaling with a factor of 2 (`# "rotary_scaling_factor": 2,  # 2048 -> 4096`)

```mermaid
flowchart LR
    subgraph "Rotary Position Embeddings"
        Input["Input Tokens"] --> Embedding["Token Embeddings"]
        Embedding --> AttentionLayer["Self-Attention Layer"]
        
        PositionEncoding["Rotary Position\nEncoding"] --> AttentionLayer
        
        subgraph "Attention Details"
            direction TB
            Query["Query Vector"]
            Key["Key Vector"]
            RotaryApplied["Apply RoPE to 25%\nof Dimensions"]
        end
        
        AttentionLayer --> Attention
        Attention --> Query
        Attention --> Key
        Query --> RotaryApplied
        Key --> RotaryApplied
    end
```

Sources: [configs/stablelm-base-alpha-3b-v2-4k-extension.yml:16-20](), [configs/stablelm-base-alpha-7b-v2-4k-extension.yml:16-20]()

## Linear Position Scaling Considerations

The configuration files include a commented-out option for linear position scaling:

```
# NOTE: Linear Position Scaling degrades sample quality after 10B tokens - do not use yet.
# "rotary_scaling_factor": 2,  # 2048 -> 4096
```

This comment indicates that while linear position scaling could be used to extend the context (multiplying the base context length by 2), it was found to degrade sample quality after the model processes 10 billion tokens. This suggests that the StableLM team experimented with this approach but chose not to implement it in the final configurations.

Sources: [configs/stablelm-base-alpha-3b-v2-4k-extension.yml:19-20](), [configs/stablelm-base-alpha-7b-v2-4k-extension.yml:19-20]()

## Training Configuration for Context Extension

The context length extension is implemented as a fine-tuning process on pre-trained models. The configuration includes specific learning rates and optimization parameters:

### 3B Model Extension Configuration

| Parameter | Value | 
|-----------|-------|
| Learning Rate | 2.8e-5 |
| Minimum Learning Rate | 2.8e-6 |
| Training Iterations | 50,000 |
| LR Decay Style | cosine |
| Batch Size per GPU | 4 |

Sources: [configs/stablelm-base-alpha-3b-v2-4k-extension.yml:42-52,67]()

### 7B Model Extension Configuration

| Parameter | Value | 
|-----------|-------|
| Learning Rate | 2.2e-5 |
| Minimum Learning Rate | 2.2e-6 |
| Training Iterations | 45,000 |
| LR Decay Style | cosine |
| Batch Size per GPU | 3 |

Sources: [configs/stablelm-base-alpha-7b-v2-4k-extension.yml:42-52,67]()

## Model Variants with Extended Context

```mermaid
flowchart TD
    subgraph "StableLM Models with Extended Context"
        SLMAlphaV2_3B["StableLM-Base-Alpha-3B-v2\nContext: 4096 tokens"]
        SLMAlphaV2_7B["StableLM-Base-Alpha-7B-v2\nContext: 4096 tokens"]
    end
    
    subgraph "Extension Process"
        SLMAlphaV2_3B_Base["StableLM-Base-Alpha-3B-v2\nOriginal Context: 2048"] --> ExtProcess3B["Context Extension\n(Config: stablelm-base-alpha-3b-v2-4k-extension.yml)"] --> SLMAlphaV2_3B
        
        SLMAlphaV2_7B_Base["StableLM-Base-Alpha-7B-v2\nOriginal Context: 2048"] --> ExtProcess7B["Context Extension\n(Config: stablelm-base-alpha-7b-v2-4k-extension.yml)"] --> SLMAlphaV2_7B
    end
```

Sources: [configs/stablelm-base-alpha-3b-v2-4k-extension.yml](), [configs/stablelm-base-alpha-7b-v2-4k-extension.yml]()

## Technical Considerations and Limitations

When working with extended context models, consider the following technical aspects:

1. **Memory Requirements**: Extended context models require more memory for processing longer sequences.

2. **Computational Efficiency**: Processing longer contexts requires more computation, which may impact inference speed.

3. **Quality at Longer Ranges**: While the context window is technically 4096 tokens, the quality of attention and generation may degrade at the longest ranges.

4. **Training Data Distribution**: Models might perform better on contexts similar in length to those seen frequently during training.

5. **Linear Position Scaling Issues**: As noted in the config files, linear position scaling for RoPE was found to degrade sample quality after processing 10B tokens.

Sources: [configs/stablelm-base-alpha-3b-v2-4k-extension.yml:19-20](), [configs/stablelm-base-alpha-7b-v2-4k-extension.yml:19-20]()

## Evaluation of Extended Context Models

The extended context models are evaluated on standard benchmarks to ensure quality:

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        ExtendedModel["StableLM with\nExtended Context"] --> Evaluation["Evaluation\n(eval_interval: 1,000-4,000 steps)"]
        Evaluation --> Benchmarks["Benchmarks:\n- lambada_openai\n- piqa"]
    end
```

Sources: [configs/stablelm-base-alpha-3b-v2-4k-extension.yml:70-73](), [configs/stablelm-base-alpha-7b-v2-4k-extension.yml:70-73]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/stablelm-2-12b.yml](configs/stablelm-2-12b.yml)
- [configs/stablelm-2-1_6b.yml](configs/stablelm-2-1_6b.yml)

</details>



This document provides a comprehensive overview of the training methodologies used for StableLM models. It covers training pipelines, data selection strategies, optimization techniques, and model-specific training regimes. For detailed information about model architectures, refer to [Model Architecture](#2), and for training configurations specifics, see [Training Configurations](#3.1).

## Training Pipeline Overview

The training of StableLM models follows a structured pipeline that includes data preprocessing, pre-training, optional context length extension, and specialized fine-tuning for specific applications.

```mermaid
flowchart TD
    subgraph DataPrep["Data Preparation"]
        direction LR
        DS[("Source Datasets")] --> Filter["Text Filtering"]
        Filter --> Tokenize["Tokenization"]
        Tokenize --> Mix["Dataset Mixture Creation"]
    end

    subgraph Training["Training Process"]
        direction TB
        Pretrain["Pre-training"] --> |Optional| ExtendContext["Context Length Extension"]
        ExtendContext --> |Optional| FineTune["Fine-tuning"]
    end

    subgraph Optimization["Training Optimization"]
        direction LR
        Adam["Adam Optimizer"] --- LRSchedule["Learning Rate Schedule"]
        LRSchedule --- GradClip["Gradient Clipping"]
        GradClip --- WeightDecay["Weight Decay"]
    end

    subgraph Infrastructure["Infrastructure"]
        direction TB
        DS_Config["DeepSpeed Configuration"] --- ModelParallel["Model Parallelism"]
        ModelParallel --- ZeRO["ZeRO Optimization"]
        ZeRO --- Precision["BF16 Precision"]
    end

    DataPrep --> Training
    Optimization --> Training
    Infrastructure --> Training
    
    Training --> CP["Model Checkpoints"]
    CP --> Eval["Evaluation"]
```

Sources: [README.md:53-56](), [README.md:104-106](), [configs/stablelm-2-1_6b.yml:44-56](), [configs/stablelm-2-12b.yml:48-63]()

## Data Sources and Mixtures

StableLM models are trained on large-scale curated datasets composed of diverse text sources. The data mixture composition has evolved across different model versions to improve quality and performance.

### Data Sources

The primary data sources used across StableLM model training include:

| Dataset | Description | Used in Models |
|---------|-------------|----------------|
| Falcon RefinedWeb | High-quality web text from the Falcon project | StableLM-3B-4E1T, StableLM-Alpha v2 |
| RedPajama-Data | Open source dataset similar to LLaMA's training data | StableLM-3B-4E1T, StableLM-Alpha v2 |
| The Pile | Diverse collection of text from various domains | StableLM-3B-4E1T, StableLM-Alpha v2, StableLM-Alpha |
| StarCoder | Code dataset for programming knowledge | StableLM-3B-4E1T, StableLM-Alpha v2 (second stage) |
| C4 | Common Crawl-based cleaned web text | StableLM-Alpha v2 |

Sources: [README.md:53-56](), [README.md:110-114]()

### Mixture Compositions

The data mixture strategy has been refined over time, with newer models using higher-quality sources and different sampling ratios:

```mermaid
pie showData
    title "StableLM-Alpha v2 First Stage Data Mixture"
    "Web Text" : 71
    "Other Sources" : 29
```

```mermaid
pie showData
    title "StableLM-Alpha v2 Second Stage Data Mixture"
    "Web Text" : 55
    "Code (StarCoder)" : 15
    "Other Long-form Text" : 30
```

Sources: [README.md:110-114]()

## Training Regimes

StableLM models employ several specialized training regimes depending on the model variant and target capabilities.

### Multi-Epoch Training

The StableLM-3B-4E1T model pioneered a multi-epoch approach, training on the same 1 trillion tokens for 4 complete epochs. This approach was inspired by research showing that repeated exposure to tokens can improve model performance while being more computationally efficient than scaling to larger datasets.

```mermaid
graph LR
    subgraph "Multi-Epoch Training: StableLM-3B-4E1T"
        E1["Epoch 1: 1T Tokens"] --> E2["Epoch 2: Same 1T Tokens"]
        E2 --> E3["Epoch 3: Same 1T Tokens"]
        E3 --> E4["Epoch 4: Same 1T Tokens"]
    end
```

Sources: [README.md:32-34]()

### Context Length Extension

For the StableLM-Alpha v2 models, a multi-stage approach was used to extend the context length capability:

```mermaid
flowchart LR
    subgraph "Context Length Extension Process"
        Stage1["Stage 1:
        1T Tokens
        Context Length 2048"] -->|"Sequence Length
        Warmup"| Stage2["Stage 2:
        100B Tokens
        Context Length 4096"]
    end
```

This process involved:
1. Initial training on 1 trillion tokens with context length of 2048
2. Additional training on 100 billion tokens with extended context length of 4096
3. Sequence length warmup to stabilize early training

Sources: [README.md:104-106]()

## Optimization Techniques

StableLM models use a sophisticated optimization strategy to ensure stable and efficient training.

### Optimizer Configuration

```mermaid
graph TD
    subgraph "Optimizer Setup"
        direction TB
        Adam["Adam Optimizer"] --> Params["Parameters:
        - Learning Rate: 0.0001-0.001
        - Betas: [0.9, 0.95]
        - Epsilon: 1e-8"]
        
        Adam --> LRSchedule["Learning Rate Schedule:
        - Decay Style: hybrid_cosine_inv_sqrt_2
        - Warmup: 0.65%-1.8%
        - Min LR: 10-30% of max"]
    end
```

Sources: [configs/stablelm-2-1_6b.yml:44-56](), [configs/stablelm-2-12b.yml:48-63]()

### Regularization and Stability

Several techniques are employed to ensure training stability and prevent overfitting:

| Technique | Purpose | Typical Value |
|-----------|---------|---------------|
| Weight Decay | Regularization | 0.1 |
| Gradient Clipping | Training stability | 0.75-1.0 |
| Zero Dropout | Prevents overfitting | 0.0 in newer models |
| Activation Checkpointing | Memory efficiency | Enabled for all layers |
| ZeRO Optimization | Distributed training efficiency | Stage 1 |

Sources: [configs/stablelm-2-1_6b.yml:63-73](), [configs/stablelm-2-1_6b.yml:90-93](), [configs/stablelm-2-12b.yml:97-100]()

## Distributed Training Infrastructure

StableLM models are trained using DeepSpeed with sophisticated parallelism strategies to optimize computational resource usage.

```mermaid
graph TD
    subgraph "Distributed Training Architecture"
        direction TB
        DS["DeepSpeed"] --> ZeRO["ZeRO Stage 1
        - Optimizer State Partitioning
        - Gradient Partitioning"]
        
        DS --> Parallel["Parallelism Strategies:
        - Model Parallel: 1-2
        - Pipeline Parallel: 0"]
        
        DS --> Precision["Mixed Precision:
        - BF16 Training
        - FP32 Allreduce"]
        
        DS --> Checkpointing["Activation Checkpointing:
        - Partition Activations: true
        - Synchronize Each Layer: true"]
    end
```

Sources: [configs/stablelm-2-1_6b.yml:2-4](), [configs/stablelm-2-1_6b.yml:63-73](), [configs/stablelm-2-1_6b.yml:84-87](), [configs/stablelm-2-12b.yml:2-4](), [configs/stablelm-2-12b.yml:91-94]()

## Model-Specific Training Details

### StableLM-3B-4E1T

The StableLM-3B-4E1T model was trained with these specific characteristics:
- 4 epochs on 1 trillion tokens (effectively 4T training tokens)
- Filtered mixture of Falcon RefinedWeb, RedPajama-Data, The Pile, and StarCoder
- Optimized for the multi-epoch training regime
- Intended to study the impact of repeated tokens on downstream performance
- 3B parameters (2,795,443,200)

Sources: [README.md:32-36](), [README.md:53-56]()

### StableLM-Alpha v2

The StableLM-Alpha v2 models featured:
- Two-stage training with context length extension (2048 → 4096)
- Architectural improvements including SwiGLU activation
- Higher-quality data sources with higher web text sampling (71% in first stage)
- Available in 3B and 7B parameter sizes
- 1.1T total training tokens

Sources: [README.md:94-96](), [README.md:104-114]() 

### StableLM-Alpha

The original StableLM-Alpha models were trained with:
- 1.5 trillion tokens (approximately 3x the size of The Pile)
- 4096 context length
- Base models (3B and 7B parameters)
- Additional fine-tuning for conversational variants using multiple datasets

Sources: [README.md:140-142](), [README.md:143-144]()

### StableVicuna-13B

StableVicuna-13B was developed through:
- RLHF (Reinforcement Learning from Human Feedback) fine-tuning of Vicuna-13B v0
- Focused optimization for chatbot applications
- Released as delta weights due to licensing restrictions

Sources: [README.md:150-152]()

## Training Hyperparameters

The training configurations for different StableLM models share common hyperparameter patterns but vary based on model size and specific training regimes.

| Parameter | StableLM-2-1.6B | StableLM-2-12B | Notes |
|-----------|----------------|----------------|-------|
| Learning Rate | 0.001 | 3.0e-4 | Larger models use lower learning rates |
| Min Learning Rate | 0.0001 | 3.0e-5 | 10% of max LR |
| Batch Size | 2 | 1 | Micro-batch size per GPU |
| Gradient Accumulation | 2 | 8 | Higher for larger models |
| Weight Decay | 0.1 | 0.1 | Consistent across models |
| Gradient Clipping | 1.0 | 0.75 | Slightly lower for larger models |
| Training Iterations | 540,000 | 760,000 | More iterations for larger models |
| Warmup | 0.018 (1.8%) | 0.0065 (0.65%) | Percentage of total training |
| Precision | BF16 | BF16 | Consistent across models |

Sources: [configs/stablelm-2-1_6b.yml:44-56](), [configs/stablelm-2-1_6b.yml:75-76](), [configs/stablelm-2-1_6b.yml:90-93](), [configs/stablelm-2-12b.yml:48-63](), [configs/stablelm-2-12b.yml:82-83](), [configs/stablelm-2-12b.yml:97-100]()

## Fine-tuning Process

For certain model variants, additional fine-tuning was performed to optimize for specific applications:

```mermaid
flowchart LR
    subgraph "Fine-tuning Process"
        direction TB
        Base["Base Pre-trained Model"] --> |"Instruction Tuning"| Tuned["Tuned Model"]
        
        DataSources["Fine-tuning Datasets:
        - Stanford Alpaca
        - gpt4all
        - ShareGPT52K
        - Dolly
        - Anthropic HH"] --> Tuned
    end
```

This process was used to create the StableLM-Tuned-Alpha models from their base counterparts, optimizing them for conversational and instruction-following capabilities.

Sources: [README.md:143-144]()

---

# Page: Training Configurations

# Training Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/stablelm-2-12b.yml](configs/stablelm-2-12b.yml)
- [configs/stablelm-2-1_6b.yml](configs/stablelm-2-1_6b.yml)
- [configs/stablelm-base-alpha-3b-v2.yml](configs/stablelm-base-alpha-3b-v2.yml)
- [configs/stablelm-base-alpha-7b-v2.yml](configs/stablelm-base-alpha-7b-v2.yml)

</details>



## Purpose and Scope

This page documents the training configurations used for different StableLM model variants. It details the configuration parameters that control model architecture, optimization settings, parallelism strategies, and other aspects of the training process. For information about the model architecture itself, see [Model Architecture](#2).

## Configuration File Structure

The StableLM training configurations are defined in YAML files located in the `configs/` directory. Each model variant has its own configuration file that specifies all parameters necessary for training.

```mermaid
flowchart TD
    subgraph "Configuration File Categories"
        direction TB
        ModelArch["Model Architecture Settings"]
        ParallelismSettings["Parallelism Settings"]
        OptimizerSettings["Optimizer Settings"]
        BatchSettings["Batch and Training Settings"]
        PrecisionSettings["Precision Settings"]
        RegSettings["Regularization Settings"]
        CheckpointSettings["Checkpoint Settings"]
        LoggingSettings["Logging Settings"]
    end

    Config["YAML Configuration File"] --> ModelArch
    Config --> ParallelismSettings
    Config --> OptimizerSettings
    Config --> BatchSettings
    Config --> PrecisionSettings
    Config --> RegSettings
    Config --> CheckpointSettings
    Config --> LoggingSettings

    TrainingProcess["Training Process"] --> Config
```

Sources: [configs/stablelm-2-1_6b.yml](), [configs/stablelm-2-12b.yml](), [configs/stablelm-base-alpha-3b-v2.yml](), [configs/stablelm-base-alpha-7b-v2.yml]()

## Configuration Categories

### Parallelism Settings

Parallelism settings control how models are distributed across GPUs and nodes during training:

- `pipe-parallel-size`: Controls pipeline parallelism (model split across devices)
- `model-parallel-size`: Controls tensor parallelism (layers split across devices)

Different model variants use different parallelism strategies based on their size and training requirements.

| Model | Pipe Parallel Size | Model Parallel Size |
|-------|--------------------|--------------------|
| StableLM-2 1.6B | 0 | 1 |
| StableLM-2 12B | 0 | 2 |
| StableLM-Base-Alpha-3B-v2 | 1 | 2 |
| StableLM-Base-Alpha-7B-v2 | 1 | 2 |

Sources: [configs/stablelm-2-1_6b.yml:2-4](), [configs/stablelm-2-12b.yml:2-4](), [configs/stablelm-base-alpha-3b-v2.yml:2-4](), [configs/stablelm-base-alpha-7b-v2.yml:2-4]()

### Model Architecture Settings

These parameters define the fundamental structure of the transformer model:

- `num-layers`: Number of transformer layers
- `hidden-size`: Dimension of the hidden states
- `num-attention-heads`: Number of attention heads
- `seq-length` and `max-position-embeddings`: Maximum context length
- `attention_head_type`: Attention mechanism type (multihead or groupedquery)
- `pos-emb`: Position embedding type (rotary in all current models)
- `rotary_pct`: Percentage of head dimensions to apply rotary embeddings to
- `mlp_type`: MLP architecture (gated in all current models)
- `activation`: Activation function (SiLU in all current models)

```mermaid
graph TD
    subgraph "StableLM Architecture Configuration"
        direction TB
        ModelConfig["Model Configuration"]
        
        ModelConfig --> Layers["num-layers"]
        ModelConfig --> Hidden["hidden-size"]
        ModelConfig --> Heads["num-attention-heads"]
        ModelConfig --> Context["seq-length / max-position-embeddings"]
        
        subgraph "Attention Settings"
            AttType["attention_head_type"]
            KVHeads["num_kv_heads"]
            Rotary["rotary_pct: 0.25"]
        end
        
        subgraph "MLP Settings"
            MLPType["mlp_type: gated"]
            Activation["activation: silu"]
            Multiple["mlp_multiple_of: 256"]
        end
        
        ModelConfig --> AttType
        AttType --> |"groupedquery (StableLM-2 12B)"| KVHeads
        AttType --> |"multihead (others)"| AllHeads["All heads perform KV operations"]
        ModelConfig --> MLPType
    end
```

Sources: [configs/stablelm-2-1_6b.yml:6-25](), [configs/stablelm-2-12b.yml:6-28](), [configs/stablelm-base-alpha-3b-v2.yml:6-25](), [configs/stablelm-base-alpha-7b-v2.yml:6-25]()

#### Comparison of Model Architecture Settings

| Model | Layers | Hidden Size | Attention Heads | Seq Length | Attention Type | KV Heads |
|-------|--------|-------------|----------------|------------|---------------|----------|
| StableLM-2 1.6B | 24 | 2048 | 32 | 4096 | multihead | 32 |
| StableLM-2 12B | 40 | 5120 | 32 | 4096 | groupedquery | 8 |
| StableLM-Base-Alpha-3B-v2 | 32 | 2560 | 32 | 2048 | multihead | 32 |
| StableLM-Base-Alpha-7B-v2 | 32 | 4096 | 32 | 2048 | multihead | 32 |

Sources: [configs/stablelm-2-1_6b.yml:6-11](), [configs/stablelm-2-12b.yml:6-11](), [configs/stablelm-base-alpha-3b-v2.yml:6-11](), [configs/stablelm-base-alpha-7b-v2.yml:6-11]()

### Optimizer Settings

These parameters control the optimization process during training:

- Optimizer type (Adam for all models)
- Learning rate and minimum learning rate
- Beta parameters for Adam
- Learning rate decay style and iterations
- Warmup period (percentage of total training iterations)

```mermaid
flowchart TD
    subgraph "Optimizer Configuration"
        OptType["Adam Optimizer"]
        LR["Learning Rate"]
        MinLR["Minimum Learning Rate"]
        Betas["Beta Parameters"]
        Epsilon["Epsilon"]
        
        Decay["LR Decay Configuration"]
        Warmup["Warmup Period"]
        Cooldown["Cooldown Period"]
        
        OptType --> LR
        OptType --> Betas
        OptType --> Epsilon
        
        LR --> Decay
        LR --> MinLR
        Decay --> Warmup
        Decay --> Cooldown
    end
    
    subgraph "Training Schedule"
        Start["Training Start"] --> WarmupPhase["Warmup Phase"]
        WarmupPhase --> MainPhase["Main Training Phase"]
        MainPhase --> CooldownPhase["Cooldown Phase"]
        CooldownPhase --> End["Training End"]
        
        LRCurve["Learning Rate Curve"]
        
        Start -.-> LRCurve
        End -.-> LRCurve
    end
```

Sources: [configs/stablelm-2-1_6b.yml:44-57](), [configs/stablelm-2-12b.yml:48-63](), [configs/stablelm-base-alpha-3b-v2.yml:38-50](), [configs/stablelm-base-alpha-7b-v2.yml:38-50]()

#### Comparison of Optimizer Settings

| Model | Learning Rate | Min Learning Rate | Beta1 | Beta2 | Epsilon | Warmup | Train Iterations | Decay Style |
|-------|--------------|-------------------|-------|-------|---------|--------|-----------------|-------------|
| StableLM-2 1.6B | 0.001 | 0.0001 | 0.9 | 0.95 | 1.0e-8 | 0.018 | 540,000 | hybrid_cosine_inv_sqrt_2 |
| StableLM-2 12B | 3.0e-4 | 3.0e-5 | 0.9 | 0.95 | 1.0e-8 | 0.0065 | 760,000 | hybrid_cosine_inv_sqrt_2 |
| StableLM-Base-Alpha-3B-v2 | 3.2e-4 | 3.2e-5 | 0.9 | 0.95 | 1.0e-6 | 0.01 | 245,000 | cosine |
| StableLM-Base-Alpha-7B-v2 | 3.0e-4 | 3.0e-5 | 0.9 | 0.95 | 1.0e-6 | 0.01 | 245,000 | cosine |

Sources: [configs/stablelm-2-1_6b.yml:44-57](), [configs/stablelm-2-12b.yml:48-63](), [configs/stablelm-base-alpha-3b-v2.yml:38-50](), [configs/stablelm-base-alpha-7b-v2.yml:38-50]()

### DeepSpeed Zero Optimization

StableLM models leverage DeepSpeed's ZeRO (Zero Redundancy Optimizer) for efficient distributed training:

- `zero_optimization`: Controls DeepSpeed ZeRO settings
- `stage`: ZeRO stage (1 for all models)
- Various communication and memory optimization parameters

```mermaid
flowchart LR
    subgraph "DeepSpeed ZeRO Optimization"
        ZeROStage["ZeRO Stage 1"]
        AllgatherParams["Allgather Parameters"]
        ReduceScatterParams["Reduce Scatter Parameters"]
        MemoryOpts["Memory Optimizations"]
        
        ZeROStage --> AllgatherParams
        ZeROStage --> ReduceScatterParams
        ZeROStage --> MemoryOpts
        
        AllgatherParams --> AgPartitions["allgather_partitions: true"]
        AllgatherParams --> AgBucketSize["allgather_bucket_size"]
        
        ReduceScatterParams --> RsEnable["reduce_scatter: true"]
        ReduceScatterParams --> RsBucketSize["reduce_bucket_size"]
        
        MemoryOpts --> ContiguousGrads["contiguous_gradients: true"]
        MemoryOpts --> CPUOffload["cpu_offload: false"]
    end
```

Sources: [configs/stablelm-2-1_6b.yml:63-72](), [configs/stablelm-2-12b.yml:69-79](), [configs/stablelm-base-alpha-3b-v2.yml:53-62](), [configs/stablelm-base-alpha-7b-v2.yml:53-62]()

### Batch and Training Settings

These parameters control batch sizes and gradient accumulation during training:

- `train_micro_batch_size_per_gpu`: Batch size per GPU
- `gradient_accumulation_steps`: Number of forward passes before updating weights
- Evaluation settings (interval, iterations, batch size, tasks)

| Model | Micro Batch Size | Gradient Accumulation | Effective Batch Size |
|-------|------------------|----------------------|---------------------|
| StableLM-2 1.6B | 2 | 2 | 4 |
| StableLM-2 12B | 1 | 8 | 8 |
| StableLM-Base-Alpha-3B-v2 | 16 | 1 | 16 |
| StableLM-Base-Alpha-7B-v2 | 12 | 1 | 12 |

Sources: [configs/stablelm-2-1_6b.yml:75-81](), [configs/stablelm-2-12b.yml:82-88](), [configs/stablelm-base-alpha-3b-v2.yml:65-71](), [configs/stablelm-base-alpha-7b-v2.yml:65-71]()

### Activation Checkpointing

Activation checkpointing is used to reduce memory usage during training:

- `checkpoint-activations`: Enable activation checkpointing
- `checkpoint-num-layers`: Number of layers to apply checkpointing to
- `partition-activations`: Enable partitioning of activations
- `synchronize-each-layer`: Synchronize at each layer

All model configurations use activation checkpointing with slightly different settings depending on the model size.

Sources: [configs/stablelm-2-1_6b.yml:84-87](), [configs/stablelm-2-12b.yml:91-94](), [configs/stablelm-base-alpha-3b-v2.yml:74-77](), [configs/stablelm-base-alpha-7b-v2.yml:74-77]()

### Regularization Settings

These parameters help prevent overfitting:

- `gradient_clipping`: Limit gradient magnitudes
- `weight-decay`: L2 regularization strength
- `hidden-dropout` and `attention-dropout`: Dropout rates

| Model | Gradient Clipping | Weight Decay | Hidden Dropout | Attention Dropout |
|-------|-------------------|-------------|----------------|-------------------|
| StableLM-2 1.6B | 1.0 | 0.1 | 0.0 | 0.0 |
| StableLM-2 12B | 0.75 | 0.1 | 0.0 | 0.0 |
| StableLM-Base-Alpha-3B-v2 | 1.0 | 0.1 | 0.0 | 0.0 |
| StableLM-Base-Alpha-7B-v2 | 1.0 | 0.1 | 0.0 | 0.0 |

Sources: [configs/stablelm-2-1_6b.yml:90-93](), [configs/stablelm-2-12b.yml:97-100](), [configs/stablelm-base-alpha-3b-v2.yml:80-83](), [configs/stablelm-base-alpha-7b-v2.yml:80-83]()

### Precision Settings

Mixed precision training is used to improve performance:

- `bf16` or `fp16`: Settings for mixed precision training
- `full_precision_lm_cross_entropy`: Use full precision for cross entropy calculation

| Model | Precision Type | Loss Scale | Full Precision Cross Entropy |
|-------|---------------|------------|------------------------------|
| StableLM-2 1.6B | BF16 | - | Yes |
| StableLM-2 12B | BF16 | - | Yes |
| StableLM-Base-Alpha-3B-v2 | FP16 | Dynamic (min 1e-10) | Yes |
| StableLM-Base-Alpha-7B-v2 | FP16 | Dynamic (min 1e-12) | Yes |

Sources: [configs/stablelm-2-1_6b.yml:96-98](), [configs/stablelm-2-12b.yml:103-106](), [configs/stablelm-base-alpha-3b-v2.yml:86-100](), [configs/stablelm-base-alpha-7b-v2.yml:86-95]()

### Checkpoint and Logging Settings

These parameters control checkpointing frequency and monitoring:

- `checkpoint-factor`: Checkpoint frequency
- Wandb integration parameters
- Save and load paths

```mermaid
flowchart TD
    subgraph "Training Process"
        direction LR
        Train["Training Loop"]
        Checkpoint["Checkpoint Creation"]
        Evaluation["Model Evaluation"]
        Logging["Metrics Logging"]
        
        Train --> |"Every checkpoint-factor steps"| Checkpoint
        Train --> |"Every eval-interval steps"| Evaluation
        Train --> |"Every log-interval steps"| Logging
        
        Checkpoint --> SaveLocal["Local Save"]
        Checkpoint --> |"Every s3_sync_interval"| SaveCloud["Cloud Save"]
        
        Logging --> WandB["Weights & Biases"]
    end
```

Sources: [configs/stablelm-2-1_6b.yml:106-137](), [configs/stablelm-2-12b.yml:113-142](), [configs/stablelm-base-alpha-3b-v2.yml:107-136](), [configs/stablelm-base-alpha-7b-v2.yml:102-131]()

## Model-Specific Configuration Details

### StableLM-2 1.6B Configuration

The StableLM-2 1.6B model is a 1.6 billion parameter model with 24 transformer layers and 2048 hidden dimensions. Key configuration characteristics include:

- Context length of 4096 tokens
- Multihead attention with 32 heads
- BF16 precision training
- Learning rate of 0.001 with hybrid cosine and inverse square root decay
- 540,000 training iterations with 1.8% warmup

Sources: [configs/stablelm-2-1_6b.yml]()

### StableLM-2 12B Configuration

The StableLM-2 12B model is a 12 billion parameter model with 40 transformer layers and 5120 hidden dimensions. Key configuration characteristics include:

- Context length of 4096 tokens
- Grouped query attention with 32 query heads but only 8 key-value heads
- BF16 precision training
- Learning rate of 0.0003 with hybrid cosine and inverse square root decay
- 760,000 training iterations with 0.65% warmup
- QK normalization enabled

Sources: [configs/stablelm-2-12b.yml]()

### StableLM-Base-Alpha-3B-v2 Configuration

The StableLM-Base-Alpha-3B-v2 model is a 3 billion parameter model with 32 transformer layers and 2560 hidden dimensions. Key configuration characteristics include:

- Context length of 2048 tokens
- Multihead attention with 32 heads
- FP16 precision training
- Learning rate of 0.00032 with cosine decay
- 245,000 training iterations with 1% warmup

Sources: [configs/stablelm-base-alpha-3b-v2.yml]()

### StableLM-Base-Alpha-7B-v2 Configuration

The StableLM-Base-Alpha-7B-v2 model is a 7 billion parameter model with 32 transformer layers and 4096 hidden dimensions. Key configuration characteristics include:

- Context length of 2048 tokens
- Multihead attention with 32 heads
- FP16 precision training
- Learning rate of 0.0003 with cosine decay
- 245,000 training iterations with 1% warmup

Sources: [configs/stablelm-base-alpha-7b-v2.yml]()

## Configuration Evolution

```mermaid
graph TD
    subgraph "StableLM Configuration Evolution"
        Alpha["StableLM-Alpha Variants"]
        Alpha --> AlphaV2["StableLM-Alpha-v2 Variants"]
        AlphaV2 --> SLM2["StableLM-2 Variants"]
        
        subgraph "Key Improvements"
            Ctx["Context Length: 2048 → 4096"]
            Attn["Attention: Multihead → Grouped Query"]
            Prec["Precision: FP16 → BF16"]
            LR["Learning Rate Schedule: Cosine → Hybrid"]
        end
        
        AlphaV2 --> Ctx
        SLM2 --> Attn
        SLM2 --> Prec
        SLM2 --> LR
    end
```

Sources: [configs/stablelm-2-1_6b.yml](), [configs/stablelm-2-12b.yml](), [configs/stablelm-base-alpha-3b-v2.yml](), [configs/stablelm-base-alpha-7b-v2.yml]()

## Configuration to Training Process Mapping

```mermaid
flowchart TD
    subgraph "Config to Training Process Mapping"
        Config["YAML Configuration File"]
        
        subgraph "Training Infrastructure"
            Hardware["GPU Hardware"]
            Parallelism["Parallelism Strategy"]
            Precision["Numerical Precision"]
        end
        
        subgraph "Model Definition"
            Architecture["Model Architecture"]
            InitMethods["Initialization Methods"]
        end
        
        subgraph "Training Loop"
            DataLoader["Data Loader"]
            Optimizer["Optimizer"]
            LRScheduler["Learning Rate Scheduler"]
            GradAccum["Gradient Accumulation"]
            Regularization["Regularization"]
            Checkpointing["Checkpointing"]
            Evaluation["Evaluation"]
        end
        
        Config --> Hardware
        Config --> Parallelism
        Config --> Precision
        Config --> Architecture
        Config --> InitMethods
        Config --> DataLoader
        Config --> Optimizer
        Config --> LRScheduler
        Config --> GradAccum
        Config --> Regularization
        Config --> Checkpointing
        Config --> Evaluation
    end
```

Sources: [configs/stablelm-2-1_6b.yml](), [configs/stablelm-2-12b.yml](), [configs/stablelm-base-alpha-3b-v2.yml](), [configs/stablelm-base-alpha-7b-v2.yml]()

## Key Configuration Best Practices

Based on the configurations used for StableLM models, several best practices for training large language models can be observed:

1. **Scale-dependent learning rates**: Learning rates are adjusted based on model size, with larger models typically using smaller learning rates.

2. **Zero dropouts**: Modern LLMs like StableLM often use zero dropout during pre-training.

3. **Gradient clipping**: Values around 1.0 are common to prevent exploding gradients.

4. **Activation checkpointing**: Used across all model sizes to manage memory usage.

5. **Precision settings**: Larger and more recent models prefer BF16 over FP16 for better training stability.

6. **Parallelism strategy**: Model parallel size increases with model size to distribute computation across GPUs.

7. **Warmup periods**: Typically 0.65% to 1.8% of total training iterations.

8. **Weight decay**: Consistently set to 0.1 across all model sizes.

---

# Page: Data Sources and Preprocessing

# Data Sources and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document outlines the data sources and preprocessing techniques employed in the training of StableLM models. It covers the specific datasets used, their composition, filtering methodologies, and how different data mixtures were created for various model variants. For information about the training configurations and hyperparameters, see [Training Configurations](#3.1).

## Data Sources Overview

StableLM models are trained on carefully curated mixtures of publicly available and, in some cases, internal datasets. The selection and proportions of these datasets have evolved across different model generations, with later models incorporating higher-quality data sources and refined sampling techniques.

```mermaid
flowchart TD
    subgraph "Primary Data Sources"
        RW["RefinedWeb"]
        RP["RedPajama-Data"]
        TP["The Pile"]
        SC["StarCoder"]
        C4["C4"]
        ID["Internal Datasets"]
    end

    subgraph "Fine-tuning Data Sources"
        SA["Stanford Alpaca"]
        G4A["GPT4All"]
        SGPT["ShareGPT52K"]
        D["Dolly"]
        HH["Anthropic HH"]
    end

    subgraph "Preprocessing"
        F["Filtering"]
        D["Deduplication"]
        T["Tokenization"]
        M["Mixing"]
    end

    subgraph "Model Training"
        PT["Pre-training"]
        FT["Fine-tuning"]
    end

    RW --> F
    RP --> F
    TP --> F
    SC --> F
    C4 --> F
    ID --> F
    
    F --> D
    D --> T
    T --> M
    
    M --> PT
    PT --> FT
    
    SA --> FT
    G4A --> FT
    SGPT --> FT
    D --> FT
    HH --> FT
```

Sources: [README.md:52-56](), [README.md:109-113](), [README.md:143-144]()

## Dataset Compositions

The following table summarizes the main datasets used for each StableLM model variant:

| Model | Primary Datasets | Fine-tuning Datasets | Total Training Tokens |
|-------|------------------|----------------------|------------------------|
| StableLM-3B-4E1T | Falcon RefinedWeb, RedPajama-Data (filtered), The Pile (filtered), StarCoder | N/A | 4 trillion (1T × 4 epochs) |
| StableLM-Alpha v2 | Falcon RefinedWeb, RedPajama-Data, The Pile, StarCoder, C4, internal datasets | N/A | 1.1 trillion |
| StableLM-Alpha | Dataset building on The Pile | Stanford Alpaca, gpt4all, ShareGPT52K, Dolly, Anthropic HH | 800 billion |

Sources: [README.md:52-56](), [README.md:109-113](), [README.md:141-144]()

## StableLM-3B-4E1T Data Sources

StableLM-3B-4E1T was trained under a multi-epoch regime, processing 1 trillion tokens for 4 epochs (totaling 4 trillion tokens). This approach was inspired by research showing that repeated exposure to tokens can improve downstream performance without significantly changing loss compared to training on unique data.

The dataset is a filtered mixture of:

- Falcon RefinedWeb extract ([Penedo et al., 2023](https://huggingface.co/datasets/tiiuae/falcon-refinedweb))
- RedPajama-Data ([Together Computer., 2023](https://github.com/togethercomputer/RedPajama-Data)) without Books3 and other subsets
- The Pile ([Gao et al., 2020](https://arxiv.org/abs/2101.00027)) without Books3 and other subsets
- StarCoder ([Li et al., 2023](https://arxiv.org/abs/2305.06161))

```mermaid
graph TD
    subgraph "StableLM-3B-4E1T Data Flow"
        RW["Falcon RefinedWeb"]
        RP["RedPajama-Data<br>minus Books3 and other subsets"]
        TP["The Pile<br>minus Books3 and other subsets"]
        SC["StarCoder"]
        
        Filter["Filtering & Quality Control"]
        Mix["Data Mixture Creation"]
        Epoch["4 Epochs Processing<br>1T tokens per epoch"]
        Model["StableLM-3B-4E1T Model"]
        
        RW --> Filter
        RP --> Filter
        TP --> Filter
        SC --> Filter
        
        Filter --> Mix
        Mix --> Epoch
        Epoch --> Model
    end
```

Sources: [README.md:32-56]()

## StableLM-Alpha v2 Data Sources

StableLM-Alpha v2 models represent a significant improvement over the initial Alpha models by incorporating higher-quality data sources and using a multi-stage training approach.

### Stage 1: Pre-training (2048 context length)

The first pre-training stage used 1 trillion tokens from a mix of:

- Falcon RefinedWeb extract
- RedPajama-Data
- The Pile
- Internal datasets
- Web text sampled at a rate of 71% (significantly higher than the 35% in earlier models)

### Stage 2: Context Length Extension (4096 context length)

The second stage included 100 billion tokens with:

- All datasets from Stage 1
- Addition of StarCoder
- Reduced web text sampling to 55%
- Increased sampling proportions of naturally long text examples

```mermaid
flowchart TD
    subgraph "Stage 1: Pre-training"
        RW1["RefinedWeb<br>High Sampling Rate"]
        RP1["RedPajama-Data"]
        TP1["The Pile"]
        ID1["Internal Datasets"]
        
        Mix1["Data Mixture<br>Web Text: 71%"]
        Train1["Training at 2048<br>Context Length<br>1T Tokens"]
    end
    
    subgraph "Stage 2: Context Extension"
        RW2["RefinedWeb<br>Lower Sampling Rate"]
        RP2["RedPajama-Data"]
        TP2["The Pile"]
        ID2["Internal Datasets"]
        SC["StarCoder"]
        
        Mix2["Data Mixture<br>Web Text: 55%<br>Long-form Text: Increased"]
        Train2["Training at 4096<br>Context Length<br>100B Tokens"]
    end
    
    subgraph "Model Output"
        Model["StableLM-Alpha-v2<br>3B and 7B Variants"]
    end
    
    RW1 --> Mix1
    RP1 --> Mix1
    TP1 --> Mix1
    ID1 --> Mix1
    
    Mix1 --> Train1
    
    Train1 --> Train2
    
    RW2 --> Mix2
    RP2 --> Mix2
    TP2 --> Mix2
    ID2 --> Mix2
    SC --> Mix2
    
    Mix2 --> Train2
    
    Train2 --> Model
```

Sources: [README.md:94-114]()

## StableLM-Alpha Data Sources

The original StableLM-Alpha models were trained on a dataset that builds on The Pile, containing 1.5 trillion tokens (approximately 3 times the size of The Pile). However, only 800 billion tokens were used during the actual training.

For the fine-tuned variants (StableLM-Tuned-Alpha), the following conversational datasets were combined:

- Stanford Alpaca
- Nomic-AI's gpt4all
- RyokoAI's ShareGPT52K
- Databricks labs' Dolly
- Anthropic's HH

```mermaid
flowchart TD
    subgraph "Base Model Training"
        PileExt["Enhanced Pile Dataset<br>1.5T Tokens Available"]
        BaseTraining["Base Model Training<br>800B Tokens Used"]
        BaseModel["StableLM-Base-Alpha<br>3B and 7B Variants"]
    end
    
    subgraph "Fine-tuning"
        Alpaca["Stanford Alpaca"]
        GPT4All["Nomic-AI gpt4all"]
        ShareGPT["RyokoAI ShareGPT52K"]
        Dolly["Databricks Dolly"]
        HH["Anthropic HH"]
        
        FTMix["Fine-tuning Data Mixture"]
        FTProcess["Instruction Fine-tuning"]
        TunedModel["StableLM-Tuned-Alpha<br>3B and 7B Variants"]
    end
    
    PileExt --> BaseTraining
    BaseTraining --> BaseModel
    
    BaseModel --> FTProcess
    
    Alpaca --> FTMix
    GPT4All --> FTMix
    ShareGPT --> FTMix
    Dolly --> FTMix
    HH --> FTMix
    
    FTMix --> FTProcess
    FTProcess --> TunedModel
```

Sources: [README.md:139-148]()

## Preprocessing Techniques

The preprocessing pipeline for StableLM models includes several key steps to ensure data quality and appropriate formatting:

### Filtering

For web-based datasets like RefinedWeb and portions of RedPajama, filtering is applied to remove:
- Low-quality content
- Inappropriate material
- Duplicate or near-duplicate documents
- Non-English content (for English language models)

### Subset Selection

For composite datasets like The Pile and RedPajama, specific subsets are sometimes excluded:
- Books3 and certain other subsets were removed from The Pile and RedPajama for StableLM-3B-4E1T

### Data Sampling and Mixture Creation

Different sampling strategies are employed depending on the model:

- **StableLM-Alpha v2**:
  - Stage 1: Web text sampled at 71%
  - Stage 2: Web text reduced to 55%, with increased sampling of long-form text

- **StableLM-3B-4E1T**:
  - Multi-epoch training with the same 1T tokens repeated 4 times

```mermaid
flowchart LR
    subgraph "Preprocessing Pipeline"
        direction TB
        Raw["Raw Datasets"]
        Filter["Content Filtering"]
        Dedup["Deduplication"]
        Lang["Language Filtering"]
        Select["Subset Selection"]
        Sample["Sampling & Mixture Creation"]
        Tokenize["Tokenization"]
        Format["Training Format Preparation"]
        Output["Training Data"]
    end
    
    Raw --> Filter
    Filter --> Dedup
    Dedup --> Lang
    Lang --> Select
    Select --> Sample
    Sample --> Tokenize
    Tokenize --> Format
    Format --> Output
```

Sources: [README.md:52-56](), [README.md:109-114]()

## Data Evolution Across Model Generations

The StableLM team has progressively refined their data strategy across model generations:

1. **StableLM-Alpha**: Built on an enhanced version of The Pile (1.5T tokens)

2. **StableLM-Alpha v2**: 
   - Incorporated higher-quality data sources (RefinedWeb, C4)
   - Replaced The Pile v2 Common-Crawl scrape with better sources
   - Increased web text sampling from 35% to 71% in Stage 1
   - Two-stage approach with focused context length extension data

3. **StableLM-3B-4E1T**:
   - Multi-epoch training (4 epochs on 1T tokens)
   - Filtered mixture of high-quality public datasets

This evolution demonstrates the team's focus on improving data quality and mixture composition as a key factor in model performance.

Sources: [README.md:91-114](), [README.md:32-56](), [README.md:139-144]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/external/EleutherAI-pythia-2.8b-deduped.json](evals/external/EleutherAI-pythia-2.8b-deduped.json)
- [evals/external/EleutherAI_gpt-j-6B.json](evals/external/EleutherAI_gpt-j-6B.json)
- [evals/external/EleutherAI_gpt-neox-20B.json](evals/external/EleutherAI_gpt-neox-20B.json)

</details>



## Purpose and Overview

This document describes the evaluation framework and methodology used to assess the performance of StableLM models across a range of natural language understanding and generation tasks. It covers the benchmarks used, evaluation metrics, and comparative performance of StableLM models against other prominent language models. For information about model architecture details, see [Model Architecture](#2), and for training specifics, see [Training Process](#3).

The evaluation process plays a critical role in measuring model capabilities and guiding further development of the StableLM model family. This document focuses primarily on zero-shot performance across standardized benchmarks.

## Evaluation Framework

StableLM models are evaluated using the `lm-evaluation-harness` tool, specifically using the "lm-bench" branch of Stability AI's fork. This framework enables consistent measurement of model performance across a standardized set of benchmarks.

```mermaid
flowchart TD
    subgraph "Evaluation Infrastructure"
        Models["StableLM Models"]
        EvalHarness["lm-evaluation-harness"]
        EvalResults["Evaluation Results"]
        JSONOutput["JSON Output Files"]
    end
    
    subgraph "Model Variants"
        SLM3B4E1T["StableLM-3B-4E1T"]
        SLMAlphaV2["StableLM-Alpha-v2"]
        SLMAlpha["StableLM-Alpha"]
        SLMVicuna["StableVicuna-13B"]
    end
    
    subgraph "Benchmark Tasks"
        ARC["ARC Challenge/Easy"]
        BoolQ["BoolQ"]
        HellaSwag["HellaSwag"]
        LAMBADA["LAMBADA OpenAI"]
        OpenBookQA["OpenBookQA"]
        PIQA["PIQA"]
        SciQ["SciQ"]
        SIQA["SIQA"]
        TruthfulQA["TruthfulQA"]
        Winogrande["Winogrande"]
    end
    
    Models --> SLM3B4E1T
    Models --> SLMAlphaV2
    Models --> SLMAlpha
    Models --> SLMVicuna
    
    Models --> EvalHarness
    EvalHarness --> EvalResults
    EvalResults --> JSONOutput
    
    BenchmarkTasks -.-> EvalHarness
    
    ARC --> BenchmarkTasks
    BoolQ --> BenchmarkTasks
    HellaSwag --> BenchmarkTasks
    LAMBADA --> BenchmarkTasks
    OpenBookQA --> BenchmarkTasks
    PIQA --> BenchmarkTasks
    SciQ --> BenchmarkTasks
    SIQA --> BenchmarkTasks
    TruthfulQA --> BenchmarkTasks
    Winogrande --> BenchmarkTasks
```

**Diagram: StableLM Evaluation Framework Overview**

Sources: [README.md:64-64](), [README.md:118-119]()

### Benchmarks and Tasks

The evaluation suite contains a diverse set of benchmarks covering different aspects of language understanding:

| Benchmark | Category | Description | Measurement |
|-----------|----------|-------------|-------------|
| ARC Challenge/Easy | Reasoning | AI2 Reasoning Challenge: multiple-choice questions from grade-school science exams | Question-answering ability |
| BoolQ | Reading Comprehension | Yes/no questions with paragraph context | Factual understanding |
| HellaSwag | Commonsense Reasoning | Multi-choice completion with commonsense scenarios | Common sense abilities |
| LAMBADA OpenAI | Language Modeling | Predict the last word of paragraphs | Next-token prediction |
| OpenBookQA | Knowledge | Open-book exam with elementary science facts | Knowledge application |
| PIQA | Physical Reasoning | Physical commonsense reasoning | Physical world understanding |
| SciQ | Scientific Knowledge | Multiple-choice science exam questions | Scientific knowledge |
| SIQA | Social Intelligence | Social interaction question answering | Social reasoning |
| TruthfulQA | Truthfulness | Measures truthfulness in model responses | Factual accuracy |
| Winogrande | Commonsense Reasoning | Schema-enhanced version of Winograd Schema Challenge | Commonsense reasoning |

Sources: [README.md:66-67](), [README.md:119-120]()

### Evaluation Methodology

The evaluation process for StableLM models follows these principles:

1. **Zero-shot evaluation**: Models are evaluated without any examples or fine-tuning for the specific tasks.
2. **Standardized metrics**: Performance is measured using metrics appropriate to each task:
   - **Accuracy (acc)**: Percentage of correct responses
   - **Normalized accuracy (acc_norm)**: For multiple-choice tasks, accounts for varying answer choices
   - **Perplexity (ppl)**: For language modeling tasks, measures prediction quality
3. **Statistical rigor**: Standard errors are reported for all metrics
4. **Reproducible results**: Evaluations are stored as JSON files for transparency and reproducibility

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        direction LR
        Input["Benchmark Input"] --> ModelInference["Model Inference"]
        ModelInference --> MetricsCalculation["Metrics Calculation"]
        MetricsCalculation --> ResultStorage["JSON Results Storage"]
    end
    
    subgraph "Metrics Types"
        direction TB
        Accuracy["Accuracy (acc)"]
        NormalizedAccuracy["Normalized Accuracy (acc_norm)"]
        Perplexity["Perplexity (ppl)"]
        StdError["Standard Error"]
    end
    
    MetricsCalculation --> Metrics
    Metrics --> Accuracy
    Metrics --> NormalizedAccuracy
    Metrics --> Perplexity
    Metrics --> StdError
    
    ResultStorage --> EvalFiles["Evaluation Files in /evals"]
```

**Diagram: Evaluation Process and Metrics**

Sources: [README.md:64-65](), [evals/external/EleutherAI-pythia-2.8b-deduped.json:1-90](), [evals/external/EleutherAI_gpt-j-6B.json:1-84]()

## Performance Results

### StableLM-3B-4E1T Performance

StableLM-3B-4E1T shows strong performance across benchmarks, especially notable given its parameter count. According to the documentation, it "achieves state-of-the-art performance (September 2023) at the 3B parameter scale for open-source models" and competes with many 7B models.

The model shows the following highlighted results:

| Benchmark | Performance | Notes |
|-----------|-------------|-------|
| ARC Challenge | 37.80% | Knowledge-based reasoning |
| BoolQ | 75.63% | Strong reading comprehension |
| LAMBADA OpenAI | 70.64% | Solid language modeling |
| SciQ | 94.80% | Excellent scientific knowledge |
| Average | 66.93% | Across standard benchmarks |

This performance places it ahead of larger models like BTLM-3B-8K and makes it competitive with many 7B parameter models including some variants of Baichuan, Falcon, and even StableLM's own 7B models.

Sources: [README.md:66-91]()

### StableLM-Alpha v2 Performance

The StableLM-Alpha v2 models build upon the original Alpha series with architectural improvements and better data sources. Evaluation results demonstrate the improvements:

| Model | Average | ARC Challenge | BoolQ | HellaSwag | TruthfulQA | Winogrande |
|-------|---------|---------------|-------|-----------|------------|------------|
| StableLM-Alpha-7B-v2 | 58.50% | 40.53% | 70.31% | 74.27% | 36.46% | 68.82% |
| StableLM-Alpha-3B-v2 | 54.46% | 35.07% | 64.56% | 68.58% | 35.87% | 62.12% |
| StableLM-Alpha-7B | 44.60% | 27.05% | 60.06% | 41.22% | 39.96% | 50.12% |
| StableLM-Alpha-3B | 41.51% | 25.77% | 57.65% | 38.31% | 40.53% | 52.64% |

The v2 variants show substantial improvements over the original Alpha models, particularly in reasoning tasks like HellaSwag and Winogrande.

Sources: [README.md:121-133]()

## Comparison with Other Models

StableLM models are benchmarked against a range of other language models to provide context for their performance. The following diagram illustrates the relative positioning of StableLM models in the broader language model ecosystem:

```mermaid
flowchart TD
    subgraph "Performance Tiers"
        direction TB
        Tier1["Tier 1: 70%+ Average"]
        Tier2["Tier 2: 65-70% Average"]
        Tier3["Tier 3: 60-65% Average"]
        Tier4["Tier 4: <60% Average"]
    end
    
    subgraph "Models by Parameter Size"
        direction LR
        subgraph "13B+ Models"
            Llama2_13b["LLaMA-2-13B (71.77%)"]
        end
        
        subgraph "7B Models"
            Llama_7b["Llama-7B (68.84%)"]
            Llama2_7b["LLaMA-2-7B (68.75%)"]
            Qwen_7b["Qwen-7B (67.91%)"]
            Falcon_7b["Falcon-7B (67.83%)"]
            MPT_7b["MPT-7B (67.36%)"]
            SLMAlphaV2_7b["StableLM-Alpha-7B-v2 (66.89%)"]
        end
        
        subgraph "3B Models"
            SLM3B4E1T["StableLM-3B-4E1T (66.93%)"]
            BTLM_3b["BTLM-3B-8K (63.59%)"]
            SLMAlphaV2_3b["StableLM-Alpha-3B-v2 (62.19%)"]
        end
    end
    
    Tier1 --> Llama2_13b
    
    Tier2 --> Llama_7b
    Tier2 --> Llama2_7b
    Tier2 --> Qwen_7b
    Tier2 --> Falcon_7b
    Tier2 --> MPT_7b
    Tier2 --> SLM3B4E1T
    Tier2 --> SLMAlphaV2_7b
    
    Tier3 --> BTLM_3b
    Tier3 --> SLMAlphaV2_3b
    
    SLM3B4E1T -.-> SLM3B4E1T_note["Notable: 3B model performing at 7B tier"]
```

**Diagram: StableLM Models in the LLM Performance Landscape**

Sources: [README.md:66-91](), [README.md:121-133]()

The comparison reveals several interesting patterns:

1. **Parameter efficiency**: StableLM-3B-4E1T achieves remarkable performance given its size, outperforming many 7B models
2. **Architectural improvements**: The v2 Alpha models show significant gains over their predecessors
3. **Task-specific strengths**: Different models excel in different categories of tasks

The full performance comparison tables are available in the README file, with comprehensive benchmark results across all evaluated models.

## Using the Evaluation Framework

The evaluation results are stored as JSON files in the `/evals` directory. These files contain detailed performance metrics and configuration information:

```json
{
  "results": {
    "arc_challenge": {
      "acc": 0.30119453924914674,
      "acc_stderr": 0.013406741767847626,
      "acc_norm": 0.3293515358361775,
      "acc_norm_stderr": 0.013734057652635474
    },
    // Other benchmark results...
  },
  "versions": {
    "arc_challenge": 0,
    // Version information...
  },
  "config": {
    "model": "gpt2",
    "model_args": "use_fast=True,pretrained=...",
    // Configuration details...
  }
}
```

To run evaluations on a StableLM model using the evaluation harness, follow the process outlined in the repository's evaluation code. The framework supports evaluation across all the benchmarks described above, using the [lm-bench branch](https://github.com/Stability-AI/lm-evaluation-harness/tree/lm-bench) of Stability AI's fork of the lm-evaluation-harness.

Sources: [README.md:64-65](), [evals/external/EleutherAI-pythia-2.8b-deduped.json:1-90]()

## Future Evaluation Directions

The evaluation framework and benchmark set are expected to evolve as StableLM models continue to develop. Future evaluations may include:

1. Fine-tuned performance in addition to zero-shot results
2. Expanded benchmark sets for specialized capabilities
3. Human evaluation alongside automated metrics
4. Performance in multi-turn conversation settings (especially relevant for tuned models)

These ongoing evaluations will help guide the development of more capable and useful StableLM models.

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Evaluation Framework in StableLM provides a standardized methodology for assessing the capabilities of StableLM language models across various dimensions such as reasoning, knowledge, and language understanding. This document details how models are evaluated, what benchmarks are used, and how results are measured. For specific performance results and model comparisons, see [Performance Comparison](#4.2).

## Overview

StableLM uses the open-source `lm-evaluation-harness` tool as the foundation of its evaluation system. This framework enables consistent, reproducible evaluations across different model variants and benchmark tasks.

```mermaid
graph TD
    subgraph "StableLM Evaluation Framework"
        Models["StableLM Models"]
        EvalHarness["lm-evaluation-harness"]
        Tasks["Benchmark Tasks"]
        Metrics["Evaluation Metrics"]
        Results["evals/*.json"]
    end
    
    Models -->|"input to"| EvalHarness
    EvalHarness -->|"executes"| Tasks
    Tasks -->|"measured by"| Metrics
    Metrics -->|"output to"| Results
    
    subgraph "Model Variants"
        SLM3B4E1T["StableLM-3B-4E1T"]
        SLMAlphaV2["StableLM-Alpha-v2"]
        SLMAlpha["StableLM-Alpha"]
    end
    
    Models --> SLM3B4E1T & SLMAlphaV2 & SLMAlpha
    
    subgraph "lm-evaluation-harness Branches"
        LMBench["lm-bench branch"]
        MainCommit["commit df3da98"]
        AddSIQA["add-siqa branch"]
    end
    
    LMEvalHarness["LM Evaluation\nImplementation"] --> LMBench & MainCommit & AddSIQA
    
    SLM3B4E1T -->|"evaluated with"| LMBench
    SLMAlphaV2 -->|"evaluated with"| MainCommit
    SLMAlphaV2 -.->|"for SIQA task"| AddSIQA
```

Sources: README.md (lines 64-89)

## Implementation Details

Depending on the model being evaluated, specific branches or versions of the harness are used:

- For StableLM-3B-4E1T: The `lm-bench` branch of Stability AI's fork
- For StableLM-Alpha v2: Commit `df3da98c5405deafd519c2ddca52bb7c3fe36bef` of the main repository
- For SIQA evaluation: The `add-siqa` branch with the prompt format `{doc['context']}\nQuestion: {doc['question']}\nAnswer:`

All evaluations are performed in a zero-shot setting, meaning the models are not provided with examples of the task before being evaluated.

## Benchmark Tasks

The evaluation framework includes a diverse set of benchmarks chosen to assess different aspects of model capability:

```mermaid
flowchart TD
    subgraph "Benchmark Categories"
        CommonSense["Common Sense Reasoning"]
        QA["Question Answering"]
        LM["Language Modeling"]
    end
    
    subgraph "Common Sense Reasoning Tasks"
        ARC["ARC Challenge/Easy"]
        HellaSwag["HellaSwag"]
        PIQA["PIQA"]
        Winogrande["Winogrande"]
        SIQA["SIQA"]
    end
    
    subgraph "Question Answering Tasks"
        BoolQ["BoolQ"]
        OpenBookQA["OpenBookQA"]
        SciQ["SciQ"]
        TruthfulQA["TruthfulQA"]
    end
    
    subgraph "Language Modeling Tasks"
        LAMBADA["LAMBADA OpenAI"]
    end
    
    CommonSense --> ARC & HellaSwag & PIQA & Winogrande & SIQA
    QA --> BoolQ & OpenBookQA & SciQ & TruthfulQA
    LM --> LAMBADA
    
    subgraph "Metrics"
        acc["Standard Accuracy (acc)"]
        acc_norm["Byte-length Normalized\nAccuracy (acc_norm)"]
        mc2["Normalized Total\nProbability (mc2)"]
    end
    
    ARC & HellaSwag & PIQA -->|"measured by"| acc_norm
    TruthfulQA -->|"measured by"| mc2
    BoolQ & OpenBookQA & SciQ & Winogrande & SIQA & LAMBADA -->|"measured by"| acc
```

Sources: README.md (lines 65-89, 118-136)

### Task Descriptions

| Benchmark | Category | Description | Evaluation Focus | Default Metric |
|-----------|----------|-------------|------------------|----------------|
| ARC Challenge | Common Sense | Difficult grade-school science questions | Scientific reasoning | acc_norm |
| ARC Easy | Common Sense | Easier grade-school science questions | Basic scientific knowledge | acc_norm |
| BoolQ | Question Answering | Yes/no questions from Google queries | Reading comprehension | acc |
| HellaSwag | Common Sense | Multiple-choice about plausible events | Commonsense inference | acc_norm |
| LAMBADA | Language Modeling | Predict last word of passages | Broad context understanding | acc |
| OpenBookQA | Question Answering | Elementary science with "open book" | Knowledge application | acc |
| PIQA | Common Sense | Questions about physical interactions | Physical commonsense | acc_norm |
| SciQ | Question Answering | Science exam questions | Scientific knowledge | acc |
| SIQA | Common Sense | Social interaction questions | Social understanding | acc |
| TruthfulQA | Question Answering | Questions with truthful answers | Factual accuracy | mc2 |
| Winogrande | Common Sense | Challenging Winograd schema | Pronoun resolution | acc |

Sources: README.md (lines 65-89, 118-136)

## Evaluation Metrics

The StableLM evaluation framework uses several metrics to quantify model performance:

| Metric | Description | Implementation Details | Primary Use Cases |
|--------|-------------|------------------------|-------------------|
| acc | Standard accuracy (proportion correct) | Count of correct answers divided by total number of examples | General benchmark scoring |
| acc_norm | Byte-length normalized accuracy | Normalizes token probabilities by sequence length to adjust for length bias | Multiple-choice tasks with varying answer lengths |
| mc2 | Normalized total probability to true answers | Sum of probabilities assigned to all true answers, normalized | Benchmarks with multiple correct answers (TruthfulQA) |

As noted in the README:
- Byte-length normalized accuracy (`acc_norm`) is "as described in [Gao, 2021](https://blog.eleuther.ai/multiple-choice-normalization/)"
- For TruthfulQA, the evaluation "score[s] TruthfulQA using the normalized total probability assigned to the set of true answers (`mc2`)"

Sources: README.md (lines 65-89, 118-136)

## Evaluation Process

The evaluation process follows a standardized workflow that ensures consistent assessment across different model variants:

```mermaid
sequenceDiagram
    participant Model as "StableLM Model"
    participant Harness as "lm-evaluation-harness"
    participant Task as "Benchmark Task"
    participant Metrics as "Scoring Metrics"
    participant Results as "evals/*.json"
    
    Model->>Harness: Load model
    Harness->>Task: Get task inputs
    Task->>Harness: Return formatted prompts
    Harness->>Model: Request completions/probabilities
    Model->>Harness: Return model outputs
    Harness->>Metrics: Apply scoring metrics
    Metrics->>Harness: Return scores
    Harness->>Results: Write evaluation results
```

Sources: README.md (lines 64-89)

The process consists of these key steps:

1. **Model Loading**: The StableLM model is loaded with appropriate configurations
2. **Task Setup**: Benchmark tasks are configured with correct prompt formats
3. **Prompt Formatting**: Input examples are formatted according to task specifications  
4. **Model Inference**: The model generates responses or token probabilities
5. **Metric Calculation**: Task-specific metrics are computed from model outputs
6. **Result Aggregation**: Scores are collected across tasks and stored as JSON files

For multiple-choice tasks, the model's probabilities for different answer choices are compared, with normalization applied as appropriate for the specific metric being used.

## Data Flow and Result Storage

```mermaid
flowchart TD
    subgraph "Evaluation Data Flow"
        ModelConfig["Model Config\n(configs/*.yml)"]
        BenchmarkTask["Benchmark Task\nDefinition"]
        PromptTemplate["Task Prompt\nTemplate"]
        ModelOutput["Model Output\n(Probabilities/Tokens)"]
        MetricCalculation["Metric\nCalculation"]
        ResultJSON["Results\n(evals/*.json)"]
        
        ModelConfig -->|"defines"| ModelLoading["Model\nLoading"]
        BenchmarkTask -->|"configures"| TaskSetup["Task\nSetup"]
        PromptTemplate -->|"formats"| PromptFormatting["Prompt\nFormatting"]
        
        ModelLoading --> ModelInference["Model\nInference"]
        TaskSetup --> PromptFormatting
        PromptFormatting --> ModelInference
        ModelInference -->|"produces"| ModelOutput
        ModelOutput -->|"input to"| MetricCalculation
        MetricCalculation -->|"produces"| ResultStorage["Result\nStorage"]
        ResultStorage -->|"writes to"| ResultJSON
        ResultJSON -->|"enables"| ModelComparison["Model\nComparison"]
    end
```

Sources: README.md (lines 64-89)

The complete evaluation results are stored in JSON format in the `evals` directory of the repository, allowing for detailed analysis and comparison between different models. These results form the basis for the performance comparisons presented in the [Performance Comparison](#4.2) section.

## Usage for Model Development

The evaluation framework serves multiple purposes in the StableLM development lifecycle:

1. **Progress Tracking**: Monitoring model improvements across training iterations
2. **Architecture Comparison**: Comparing performance between different model architectures
3. **Ablation Studies**: Assessing the impact of specific modeling choices
4. **Comparative Analysis**: Benchmarking StableLM models against other LLMs
5. **Capability Assessment**: Identifying strengths and weaknesses across different tasks

By providing a consistent, reproducible evaluation methodology, the framework enables meaningful comparisons that guide further development efforts.

Sources: README.md (lines 67-89, 118-136)

---

# Page: Performance Comparison

# Performance Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/external/cerebras-btlm-3b-8k-base.json](evals/external/cerebras-btlm-3b-8k-base.json)
- [evals/external/meta-llama-Llama-2-7b.json](evals/external/meta-llama-Llama-2-7b.json)
- [evals/external/mosaicml-mpt-7b.json](evals/external/mosaicml-mpt-7b.json)
- [evals/external/openlm-research-open_llama_3b_v2.json](evals/external/openlm-research-open_llama_3b_v2.json)
- [evals/external/openlm-research-open_llama_7b_v2.json](evals/external/openlm-research-open_llama_7b_v2.json)
- [evals/external/togethercomputer-RedPajama-INCITE-7B-Base2.json](evals/external/togethercomputer-RedPajama-INCITE-7B-Base2.json)

</details>



## Purpose and Scope

This page provides a comprehensive comparison of StableLM models' performance against other leading open-source language models on standard NLP benchmarks. The comparisons focus on zero-shot performance across various reasoning, knowledge, and language understanding tasks. For information about the evaluation framework and methodology, see [Evaluation Framework](#4.1).

## Benchmarks Overview

StableLM models are evaluated on a standard suite of benchmarks that assess different capabilities:

| Benchmark | Description | Capability Tested |
|-----------|-------------|-------------------|
| ARC (Challenge/Easy) | AI2 Reasoning Challenge with multiple-choice science questions | Scientific reasoning |
| BoolQ | Reading comprehension with boolean (yes/no) answers | Reading comprehension |
| HellaSwag | Commonsense reasoning about events | Commonsense reasoning |
| LAMBADA | Predicting the last word of passages | Language modeling |
| OpenBookQA | QA requiring common knowledge and reasoning | Knowledge application |
| PIQA | Physical Interaction Question Answering | Physical commonsense |
| SciQ | Multiple-choice science exam questions | Scientific knowledge |
| SIQA | Social Interaction QA | Social reasoning |
| TruthfulQA | Measuring truthfulness vs. falsehoods | Factual accuracy |
| Winogrande | Winograd schema coreference resolution | Linguistic reasoning |

Sources:
- [evals/external/cerebras-btlm-3b-8k-base.json:66-77]()
- [evals/external/meta-llama-Llama-2-7b.json:66-77]()

## Performance Comparison Methodology

The evaluation uses zero-shot performance (no examples provided) to compare base capabilities of models without fine-tuning. Two primary metrics are reported:

1. **Raw accuracy (acc)**: Percentage of correct answers without normalization
2. **Normalized accuracy (acc_norm)**: Accuracy after applying answer normalization

For language modeling tasks like LAMBADA, perplexity (ppl) is also reported, where lower values indicate better performance.

## Comparative Results

### Open-Source Models Comparison

The following table compares various open-source models of similar sizes in the 3B-7B parameter range:

| Model | ARC-C | ARC-E | BoolQ | HellaSwag | LAMBADA | PIQA | Winogrande |
|-------|-------|-------|-------|-----------|---------|------|------------|
| StableLM-Alpha-7B* | - | - | - | - | - | - | - |
| Meta Llama-2-7B | 43.0% | 76.3% | 77.7% | 75.9% | 73.5% | 78.8% | 69.6% |
| MosaicML MPT-7B | 40.5% | 74.9% | 73.9% | 76.2% | 68.6% | 80.6% | 68.0% |
| RedPajama-INCITE-7B | 37.7% | 72.3% | 70.8% | 70.3% | 71.3% | 77.4% | 64.3% |
| OpenLM Open-Llama-7B | 38.8% | 71.9% | 71.4% | 74.6% | 71.0% | 80.3% | 65.8% |
| StableLM-Alpha-3B* | - | - | - | - | - | - | - |
| Cerebras BTLM-3B | 34.9% | 70.5% | 69.6% | 69.8% | 66.2% | 77.2% | 65.0% |
| OpenLM Open-Llama-3B | 33.9% | 67.6% | 65.7% | 70.0% | 66.7% | 77.9% | 62.9% |

*Note: StableLM results would be filled in with actual evaluation data*

Sources:
- [evals/external/meta-llama-Llama-2-7b.json:3-64]()
- [evals/external/mosaicml-mpt-7b.json:3-64]()
- [evals/external/togethercomputer-RedPajama-INCITE-7B-Base2.json:3-64]()
- [evals/external/openlm-research-open_llama_7b_v2.json:3-64]()
- [evals/external/cerebras-btlm-3b-8k-base.json:3-64]()
- [evals/external/openlm-research-open_llama_3b_v2.json:3-64]()

### Benchmark Performance Radar Chart

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#ffffff', 'primaryTextColor': '#000000' }}}%%
graph LR
    subgraph "Performance Comparison Framework"
        direction TB
        Model["Model Selection"] --> Benchmark["Benchmark Tasks"]
        Benchmark --> Metric["Evaluation Metrics"]
        Metric --> Results["Performance Results"]
    end

    subgraph "Model Variants"
        direction LR
        StableLM["StableLM Models"] --- External["External Models"]
        StableLM --> SLM7B["StableLM-Alpha-7B"]
        StableLM --> SLM3B["StableLM-Alpha-3B"]
        External --> Llama2["Meta Llama-2-7B"]
        External --> MPT["MosaicML MPT-7B"]
        External --> RedPajama["RedPajama-7B"]
    end

    subgraph "Benchmark Categories"
        direction TB
        Reasoning["Reasoning Tasks"] --> ARC["ARC Challenge/Easy"]
        Reasoning --> HS["HellaSwag"]
        Reasoning --> WG["Winogrande"]
        Knowledge["Knowledge Tasks"] --> OBQA["OpenBookQA"] 
        Knowledge --> SQ["SciQ"]
        Language["Language Tasks"] --> LAMB["LAMBADA"]
        Truthfulness["Truthfulness"] --> TQA["TruthfulQA"]
    end
```

Sources:
- [evals/external/meta-llama-Llama-2-7b.json:66-77]()
- [evals/external/cerebras-btlm-3b-8k-base.json:66-77]()

## Detailed Benchmark Analysis

### Reasoning Task Performance

The following diagram illustrates comparative performance on reasoning-focused benchmarks:

```mermaid
flowchart TD
    subgraph "ReasoningBenchmarks"
        direction LR
        ARC["ARC Challenge"]
        HS["HellaSwag"]
        PIQA["PIQA"]
        WG["Winogrande"]
    end

    subgraph "EvaluationPipeline"
        direction TB
        Input["Input: Test Instance"] --> Tokenize["Tokenization"]
        Tokenize --> Forward["Model Forward Pass"]
        Forward --> Score["Score Options"]
        Score --> Select["Select Highest Score"]
        Select --> Evaluate["Compare with Ground Truth"]
        Evaluate --> Metrics["Calculate Metrics"]
    end

    subgraph "MetricsSystem"
        direction LR
        Acc["Raw Accuracy"]
        AccNorm["Normalized Accuracy"]
        StdErr["Standard Error"]
    end

    ReasoningBenchmarks --> EvaluationPipeline
    EvaluationPipeline --> MetricsSystem
```

Sources:
- [evals/external/meta-llama-Llama-2-7b.json:3-24]()
- [evals/external/meta-llama-Llama-2-7b.json:37-42]()
- [evals/external/meta-llama-Llama-2-7b.json:61-64]()

### Knowledge and Language Modeling Performance

The following table shows the perplexity (ppl) and accuracy (acc) on the LAMBADA language modeling benchmark:

| Model | Perplexity (↓) | Accuracy (↑) |
|-------|---------------|--------------|
| StableLM-Alpha-7B* | - | - |
| Meta Llama-2-7B | 3.40 | 73.5% |
| MosaicML MPT-7B | 3.87 | 68.6% |
| RedPajama-INCITE-7B | 3.92 | 71.3% |
| OpenLM Open-Llama-7B | 3.83 | 71.0% |
| StableLM-Alpha-3B* | - | - |
| Cerebras BTLM-3B | 4.72 | 66.2% |
| OpenLM Open-Llama-3B | 4.57 | 66.7% |

*Note: Lower perplexity is better*

Sources:
- [evals/external/meta-llama-Llama-2-7b.json:25-30]()
- [evals/external/mosaicml-mpt-7b.json:25-30]()
- [evals/external/togethercomputer-RedPajama-INCITE-7B-Base2.json:25-30]()
- [evals/external/openlm-research-open_llama_7b_v2.json:25-30]()
- [evals/external/cerebras-btlm-3b-8k-base.json:25-30]()
- [evals/external/openlm-research-open_llama_3b_v2.json:25-30]()

## Truthfulness and Factuality

The TruthfulQA benchmark specifically measures models' tendency to generate truthful statements versus falsehoods or misconceptions:

| Model | MC1 Score | MC2 Score |
|-------|-----------|-----------|
| StableLM-Alpha-7B* | - | - |
| Meta Llama-2-7B | 25.2% | 39.0% |
| MosaicML MPT-7B | 20.9% | 33.5% |
| RedPajama-INCITE-7B | 23.0% | 33.0% |
| OpenLM Open-Llama-7B | 22.6% | 34.6% |
| StableLM-Alpha-3B* | - | - |
| Cerebras BTLM-3B | 22.5% | 36.0% |
| OpenLM Open-Llama-3B | 21.3% | 34.6% |

*Note: MC1 measures exact match with reference, MC2 is a weighted score*

Sources:
- [evals/external/meta-llama-Llama-2-7b.json:55-60]()
- [evals/external/mosaicml-mpt-7b.json:55-60]()
- [evals/external/togethercomputer-RedPajama-INCITE-7B-Base2.json:55-60]()
- [evals/external/openlm-research-open_llama_7b_v2.json:55-60]()
- [evals/external/cerebras-btlm-3b-8k-base.json:55-60]()
- [evals/external/openlm-research-open_llama_3b_v2.json:55-60]()

## Evaluation Infrastructure

The following diagram illustrates the evaluation infrastructure used to benchmark StableLM models:

```mermaid
flowchart TB
    subgraph "EvaluationInfrastructure"
        direction TB
        ModelLoader["Model Loader"] --> Tokenizer["Tokenizer"]
        Tokenizer --> InferenceEngine["Inference Engine"]
        InferenceEngine --> Evaluator["Benchmark Evaluator"]
        Evaluator --> MetricsComputer["Metrics Computer"]
        MetricsComputer --> ResultsAggregator["Results Aggregator"]
    end

    subgraph "BenchmarkSystem"
        direction LR
        DataLoader["Benchmark Data Loader"]
        TaskConfig["Task Configuration"]
        BatchProcessor["Batch Processor"]
        MetricsCalculator["Metrics Calculator"]
    end

    subgraph "ModelInterface"
        direction TB
        HFTransformers["Hugging Face Transformers"]
        ModelConfig["Model Configuration"]
        TokenizerConfig["Tokenizer Configuration"]
    end

    EvaluationInfrastructure -.-> BenchmarkSystem
    ModelInterface -.-> EvaluationInfrastructure
    
    ModelLoader --> HFTransformers
    ModelConfig --> HFTransformers
    TokenizerConfig --> Tokenizer
    DataLoader --> Evaluator
    TaskConfig --> Evaluator
    BatchProcessor --> InferenceEngine
    MetricsCalculator --> MetricsComputer
```

Sources:
- [evals/external/meta-llama-Llama-2-7b.json:79-90]()
- [evals/external/cerebras-btlm-3b-8k-base.json:79-90]()

## Performance Analysis Summary

Based on the benchmark results from comparable open-source models, we can observe several patterns that inform StableLM's relative positioning:

1. **Model Size Impact**: Larger models (7B parameters) consistently outperform smaller models (3B parameters) across all benchmarks, with particularly notable differences in reasoning tasks like ARC Challenge.

2. **Reasoning vs. Knowledge**: Most models perform better on structured knowledge tasks (SciQ) compared to complex reasoning tasks (ARC Challenge, Winogrande).

3. **Architecture Influence**: Models with similar architecture but different training approaches (like Open-Llama vs. RedPajama) show varying performance profiles, highlighting the importance of training methodology.

4. **Truthfulness Challenge**: All models struggle with the TruthfulQA benchmark, indicating a common challenge in factual accuracy across current generation language models.

The comparative analysis serves as a framework for situating StableLM models within the broader landscape of open-source large language models, allowing users to select appropriate models based on their specific application requirements and performance needs.

Sources:
- [evals/external/meta-llama-Llama-2-7b.json:3-64]()
- [evals/external/mosaicml-mpt-7b.json:3-64]()
- [evals/external/togethercomputer-RedPajama-INCITE-7B-Base2.json:3-64]()
- [evals/external/openlm-research-open_llama_7b_v2.json:3-64]()
- [evals/external/cerebras-btlm-3b-8k-base.json:3-64]()
- [evals/external/openlm-research-open_llama_3b_v2.json:3-64]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides comprehensive instructions on using StableLM models for inference. It covers model selection, environment setup, basic and advanced usage patterns for different StableLM variants. For information about model architecture details, see [Model Architecture](#2) and for training information, see [Training Process](#3).

## Model Availability and Selection

```mermaid
flowchart TD
    Start["Select StableLM Model"]
    
    ModelSize{"Select by Size"}
    Start --> ModelSize
    
    Size3B["3B Parameters"]
    Size7B["7B Parameters"]
    Size13B["13B Parameters"]
    
    ModelSize --> Size3B
    ModelSize --> Size7B
    ModelSize --> Size13B
    
    Type3B{"Select by Type"}
    Type7B{"Select by Type"}
    Type13B{"Select by Type"}
    
    Size3B --> Type3B
    Size7B --> Type7B
    Size13B --> Type13B
    
    Base3B["Base Model\nstablelm-base-alpha-3b"]
    Tuned3B["Tuned Model\nstablelm-tuned-alpha-3b"]
    Alpha3Bv2["Alpha v2\nstablelm-base-alpha-3b-v2"]
    SLM3B4E1T["Multi-epoch\nstablelm-3b-4e1t"]
    
    Base7B["Base Model\nstablelm-base-alpha-7b"]
    Tuned7B["Tuned Model\nstablelm-tuned-alpha-7b"]
    Alpha7Bv2["Alpha v2\nstablelm-base-alpha-7b-v2"]
    
    StableVicuna["StableVicuna-13B"]
    
    Type3B --> Base3B
    Type3B --> Tuned3B
    Type3B --> Alpha3Bv2
    Type3B --> SLM3B4E1T
    
    Type7B --> Base7B
    Type7B --> Tuned7B
    Type7B --> Alpha7Bv2
    
    Type13B --> StableVicuna
    
    Use1["General text generation"]
    Use2["Conversational AI"]
    Use3["Improved general capabilities"]
    Use4["Highest performance 3B model"]
    
    Base3B --> Use1
    Base7B --> Use1
    
    Tuned3B --> Use2
    Tuned7B --> Use2
    StableVicuna --> Use2
    
    Alpha3Bv2 --> Use3
    Alpha7Bv2 --> Use3
    
    SLM3B4E1T --> Use4
```

Sources: [README.md:28-160]()

The table below summarizes the available models with their Hugging Face repository paths:

| Model Size | Model Type | Hugging Face Path | Best For |
|------------|------------|-------------------|----------|
| 3B | StableLM-3B-4E1T | stabilityai/stablelm-3b-4e1t | General text generation, best performing 3B model |
| 3B | StableLM-Base-Alpha | stabilityai/stablelm-base-alpha-3b | Base model for fine-tuning |
| 3B | StableLM-Tuned-Alpha | stabilityai/stablelm-tuned-alpha-3b | Conversational use cases |
| 3B | StableLM-Base-Alpha-v2 | stabilityai/stablelm-base-alpha-3b-v2 | Improved general capabilities |
| 7B | StableLM-Base-Alpha | stabilityai/stablelm-base-alpha-7b | Base model for fine-tuning |
| 7B | StableLM-Tuned-Alpha | stabilityai/stablelm-tuned-alpha-7b | Conversational use cases |
| 7B | StableLM-Base-Alpha-v2 | stabilityai/stablelm-base-alpha-7b-v2 | Improved general capabilities |
| 13B | StableVicuna | CarperAI/stable-vicuna-13b-delta | Conversational use cases (requires delta patching) |

## Basic Inference

StableLM models can be used through the Hugging Face Transformers library with minimal setup:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer
    participant Model
    participant Generator
    
    User->>Tokenizer: "Input prompt"
    Tokenizer->>Model: "Tokenized input IDs"
    Model->>Generator: "Generate with parameters"
    
    loop Token generation
        Generator->>Model: "Request next token logits"
        Model->>Generator: "Return token probabilities"
        Generator->>Generator: "Sample next token"
        Generator->>Generator: "Check stopping criteria"
    end
    
    Generator->>Tokenizer: "Generated token IDs"
    Tokenizer->>User: "Decoded text output"
```

Sources: [README.md:162-202]()

Basic usage example:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria, StoppingCriteriaList

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model = AutoModelForCausalLM.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model.half().cuda()  # Convert to float16 and move to GPU

# Define stopping criteria
class StopOnTokens(StoppingCriteria):
    def __call__(self, input_ids, scores, **kwargs):
        stop_ids = [50278, 50279, 50277, 1, 0]
        return input_ids[0][-1] in stop_ids

# Create a prompt
prompt = "Write a short story about time travel:"

# Tokenize input
inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

# Generate text
outputs = model.generate(
    **inputs,
    max_new_tokens=256,
    temperature=0.7,
    do_sample=True,
    stopping_criteria=StoppingCriteriaList([StopOnTokens()])
)

# Decode and print the output
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

## Prompt Formatting for Different Model Variants

Proper prompt formatting is crucial for optimal results, especially with conversation-tuned models:

```mermaid
graph TD
    subgraph "StableLM-Tuned-Alpha Prompt Structure"
        SystemPrompt["System Instructions\n<|SYSTEM|>..."]
        UserPrompt["User Query\n<|USER|>..."]
        AssistantPrompt["Assistant Response\n<|ASSISTANT|>"]
    end
    
    SystemPrompt -->|"Defines behavior"| UserPrompt
    UserPrompt -->|"Provides query"| AssistantPrompt
    AssistantPrompt -->|"Generation starts here"| Output["Generated Text"]
```

Sources: [README.md:168-202]()

### Base Models

When using base models (`stablelm-base-alpha-*`, `stablelm-3b-4e1t`), prompts can be provided directly:

```python
prompt = "Write a short story about artificial intelligence:"
```

### Tuned Models

Tuned models (`stablelm-tuned-alpha-*`) require a specific conversation format with system instructions:

```python
system_prompt = """<|SYSTEM|># StableLM Tuned (Alpha version)
- StableLM is a helpful and harmless open-source AI language model developed by StabilityAI.
- StableLM is excited to be able to help the user, but will refuse to do anything that could be considered harmful to the user.
- StableLM is more than just an information source, StableLM is also able to write poetry, short stories, and make jokes.
- StableLM will refuse to participate in anything that could harm a human.
"""

user_query = "What's your mood today?"
prompt = f"{system_prompt}<|USER|>{user_query}<|ASSISTANT|>"
```

## Generation Parameters

Fine-tune text generation with these key parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| max_new_tokens | Maximum number of new tokens to generate | 64-512 |
| temperature | Controls randomness (higher = more random) | 0.7-1.0 |
| do_sample | Whether to use sampling or greedy decoding | True |
| top_p | Nucleus sampling parameter | 0.8-0.95 |
| top_k | Top-k sampling parameter | 40-50 |
| repetition_penalty | Penalizes repeated tokens | 1.1-1.2 |

Example configuration:

```python
outputs = model.generate(
    **inputs,
    max_new_tokens=128,
    temperature=0.7,
    do_sample=True,
    top_p=0.9,
    top_k=40,
    repetition_penalty=1.1,
    stopping_criteria=StoppingCriteriaList([StopOnTokens()])
)
```

## Common Use Cases

### Conversational AI

For building a chatbot, use this implementation pattern:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria, StoppingCriteriaList

class StopOnTokens(StoppingCriteria):
    def __call__(self, input_ids, scores, **kwargs):
        stop_ids = [50278, 50279, 50277, 1, 0]
        return input_ids[0][-1] in stop_ids

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model = AutoModelForCausalLM.from_pretrained("stabilityai/stablelm-tuned-alpha-7b", 
                                            torch_dtype=torch.float16,
                                            device_map="auto")

# Initialize system prompt
system_prompt = """<|SYSTEM|># StableLM Tuned (Alpha version)
- StableLM is a helpful and harmless open-source AI language model developed by StabilityAI.
- StableLM is excited to be able to help the user, but will refuse to do anything that could be considered harmful to the user.
- StableLM is more than just an information source, StableLM is also able to write poetry, short stories, and make jokes.
- StableLM will refuse to participate in anything that could harm a human.
"""

# Maintain conversation history
conversation_history = ""
while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit", "bye"]:
        break
        
    # Format the prompt with conversation history
    prompt = f"{system_prompt}{conversation_history}<|USER|>{user_input}<|ASSISTANT|>"
    inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
    
    # Generate response
    outputs = model.generate(
        **inputs,
        max_new_tokens=512,
        temperature=0.7,
        do_sample=True,
        stopping_criteria=StoppingCriteriaList([StopOnTokens()])
    )
    
    # Extract the assistant's response
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    assistant_response = response.split("<|ASSISTANT|>")[-1].strip()
    print(f"Assistant: {assistant_response}")
    
    # Update conversation history
    conversation_history += f"<|USER|>{user_input}<|ASSISTANT|>{assistant_response}"
```

Sources: [README.md:168-202](), [README.md:211-240]()

### Creative Writing

For creative writing tasks (stories, poetry, etc.), consider:

1. Using higher temperature (0.8-0.9) for more creativity
2. Increasing max_new_tokens for longer outputs
3. Using a more descriptive prompt

Example for generating a fictional story:

```python
prompt = "Write a short story about a programmer who fell in love with a deep neural network:"
inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

outputs = model.generate(
    **inputs,
    max_new_tokens=500,
    temperature=0.9,
    do_sample=True,
    top_p=0.92,
    repetition_penalty=1.1
)

story = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(story)
```

Sources: [README.md:269-337]()

### Code Generation

For code generation, use lower temperature settings:

```python
prompt = "Write a Python function that calculates the Fibonacci sequence up to n terms:"
inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

outputs = model.generate(
    **inputs,
    max_new_tokens=200,
    temperature=0.2,  # Lower temperature for more precise code
    do_sample=True,
    top_p=0.95
)

code = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(code)
```

Sources: [README.md:372-393]()

## Troubleshooting

### Memory Issues

If you encounter CUDA out-of-memory errors:

1. Convert model to lower precision:
   ```python
   model = model.half()  # or model.to(dtype=torch.float16)
   ```

2. Use a smaller model variant (3B instead of 7B)

3. Use `device_map="auto"` for automatic model sharding:
   ```python
   model = AutoModelForCausalLM.from_pretrained("stabilityai/stablelm-tuned-alpha-7b", 
                                               device_map="auto")
   ```

4. Reduce generation parameters:
   ```python
   max_new_tokens=128  # Use smaller value
   ```

### Generation Quality Issues

If output quality is poor:

1. Adjust temperature (lower for more focused, higher for more creative outputs)
2. Try different prompt formulations
3. For conversational tasks, use tuned variants instead of base models
4. Ensure proper prompt formatting with special tokens for tuned models

## Model Limitations

StableLM models have several limitations to be aware of:

1. Base models may generate inappropriate content without proper prompt engineering
2. Context window is limited to 4096 tokens
3. Models can hallucinate or provide incorrect information
4. Performance may degrade with specialized domain knowledge

For known issues with specific tasks, see the failure modes section in the repository documentation [README.md:394-425]().

## License Information

When using StableLM models, be aware of their different licenses:

- Base model checkpoints: CC BY-SA-4.0 (allows commercial use with attribution)
- Fine-tuned checkpoints (Tuned-Alpha variants): CC BY-NC-SA-4.0 (non-commercial use only)
- StableVicuna: CC BY-NC-SA-4.0 (non-commercial use only)

For more detailed licensing information, see [License and Legal Information](#6).

Sources: [README.md:442-448]()

---

# Page: Getting Started with Hugging Face

# Getting Started with Hugging Face

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive guide on using StableLM language models through the Hugging Face Transformers library. It covers loading models, generating text, working with different model variants, and implementing conversation flows.

For information about crafting effective prompts for StableLM models, see [Prompt Engineering](#5.2).

## Model Loading and Basic Setup

StableLM models are hosted on the Hugging Face Hub under the `stabilityai` organization. The primary interface for accessing these models is through the Hugging Face `AutoModelForCausalLM` and `AutoTokenizer` classes.

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model = AutoModelForCausalLM.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model.half().cuda()  # Convert to half-precision and move to GPU
```

Sources: [README.md:168-174]()

### Available StableLM Models

The following StableLM models are available on the Hugging Face Hub:

| Model Name | Hugging Face ID | Type | Parameters | Context Length |
|------------|-----------------|------|------------|----------------|
| StableLM-3B-4E1T | stabilityai/stablelm-3b-4e1t | Base | 2.8B | 4096 |
| StableLM-Base-Alpha-3B-v2 | stabilityai/stablelm-base-alpha-3b-v2 | Base | 2.8B | 4096 |
| StableLM-Base-Alpha-7B-v2 | stabilityai/stablelm-base-alpha-7b-v2 | Base | 6.9B | 4096 |
| StableLM-Base-Alpha-3B | stabilityai/stablelm-base-alpha-3b | Base | 3.6B | 4096 |
| StableLM-Base-Alpha-7B | stabilityai/stablelm-base-alpha-7b | Base | 7.9B | 4096 |
| StableLM-Tuned-Alpha-3B | stabilityai/stablelm-tuned-alpha-3b | Tuned | 3.6B | 4096 |
| StableLM-Tuned-Alpha-7B | stabilityai/stablelm-tuned-alpha-7b | Tuned | 7.9B | 4096 |
| StableVicuna-13B | CarperAI/stable-vicuna-13b-delta | Tuned | 13B | 4096 |

Sources: [README.md:29-160]()

## StableLM Models in Hugging Face Ecosystem

The following diagram illustrates how StableLM models are organized within the Hugging Face ecosystem and how they're accessed through the Transformers library:

### StableLM Model Hierarchy

```mermaid
graph TD
    subgraph "Hugging_Face_Hub"
        HF_Repo["Hugging Face Repository"]

        subgraph "StabilityAI_Models"
            Base_Models["Base Models"]
            Tuned_Models["Tuned Models"]
        end

        Base_Models -->|"contains"| SLM3B4E1T["AutoModelForCausalLM.from_pretrained<br>stabilityai/stablelm-3b-4e1t"]
        Base_Models -->|"contains"| SLMBaseAlpha3B["AutoModelForCausalLM.from_pretrained<br>stabilityai/stablelm-base-alpha-3b"]
        Base_Models -->|"contains"| SLMBaseAlpha7B["AutoModelForCausalLM.from_pretrained<br>stabilityai/stablelm-base-alpha-7b"] 
        Base_Models -->|"contains"| SLMBaseAlpha3Bv2["AutoModelForCausalLM.from_pretrained<br>stabilityai/stablelm-base-alpha-3b-v2"]
        Base_Models -->|"contains"| SLMBaseAlpha7Bv2["AutoModelForCausalLM.from_pretrained<br>stabilityai/stablelm-base-alpha-7b-v2"]
        
        Tuned_Models -->|"contains"| SLMTunedAlpha3B["AutoModelForCausalLM.from_pretrained<br>stabilityai/stablelm-tuned-alpha-3b"]
        Tuned_Models -->|"contains"| SLMTunedAlpha7B["AutoModelForCausalLM.from_pretrained<br>stabilityai/stablelm-tuned-alpha-7b"]
        Tuned_Models -->|"contains"| StableVicuna["AutoModelForCausalLM.from_pretrained<br>CarperAI/stable-vicuna-13b-delta"]
    end

    subgraph "Client_Application"
        UserCode["Application Code"]
        TransformersLib["transformers Library<br>AutoModelForCausalLM<br>AutoTokenizer"]
    end

    UserCode -->|"imports"| TransformersLib
    TransformersLib -->|"from_pretrained()"| HF_Repo
```

Sources: [README.md:29-160](), [README.md:162-174]()

## Text Generation Pipeline

The following diagram illustrates the complete inference process when generating text with StableLM models through the Hugging Face Transformers API:

### StableLM Inference Workflow

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant StopCriteria as "StoppingCriteria"
    
    App->>Tokenizer: tokenizer(prompt, return_tensors="pt")
    Note over Tokenizer: Converts text to token IDs
    Tokenizer-->>App: Returns input_ids tensor
    App->>App: Move input_ids to device (.to("cuda"))
    App->>Model: model.generate(input_ids, params...)
    
    loop Token Generation
        Model->>Model: Process through transformer layers
        Model->>StopCriteria: Check if stopping criteria met
        StopCriteria-->>Model: Continue/Stop signal
        Note over Model: Generates next token based on<br>temperature, top_p, etc.
    end
    
    Model-->>App: Returns generated token IDs
    App->>Tokenizer: tokenizer.decode(outputs[0])
    Note over Tokenizer: Converts token IDs back to text
    Tokenizer-->>App: Returns decoded text output
```

Sources: [README.md:168-198]()

## Working with Base Models

Base models (like `stablelm-base-alpha-7b-v2`) are pre-trained on general text and can be used for various generation tasks without special formatting:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("stabilityai/stablelm-base-alpha-7b-v2")
model = AutoModelForCausalLM.from_pretrained(
    "stabilityai/stablelm-base-alpha-7b-v2",
    torch_dtype=torch.float16,  # Use half-precision for efficiency
    device_map="auto"           # Automatically distribute across GPUs
)

# Create a simple prompt
prompt = "Artificial intelligence is"
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

# Generate text
outputs = model.generate(
    **inputs,
    max_new_tokens=100,
    temperature=0.7,
    do_sample=True
)

# Decode and print the result
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

Sources: [README.md:168-174]()

## Working with Tuned (Chat) Models

Tuned models (like `stablelm-tuned-alpha-7b`) are fine-tuned for conversational use and require a specific prompt format with system instructions:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria, StoppingCriteriaList

# Custom stopping criteria class
class StopOnTokens(StoppingCriteria):
    def __call__(self, input_ids, scores, **kwargs):
        stop_ids = [50278, 50279, 50277, 1, 0]
        return input_ids[0][-1] in stop_ids

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model = AutoModelForCausalLM.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model.half().cuda()

# Format prompt with system instructions
system_prompt = """<|SYSTEM|># StableLM Tuned (Alpha version)
- StableLM is a helpful and harmless open-source AI language model developed by StabilityAI.
- StableLM is excited to be able to help the user, but will refuse to do anything that could be considered harmful to the user.
- StableLM is more than just an information source, StableLM is also able to write poetry, short stories, and make jokes.
- StableLM will refuse to participate in anything that could harm a human.
"""

prompt = f"{system_prompt}<|USER|>What's your mood today?<|ASSISTANT|>"

inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
tokens = model.generate(
  **inputs,
  max_new_tokens=64,
  temperature=0.7,
  do_sample=True,
  stopping_criteria=StoppingCriteriaList([StopOnTokens()])
)
print(tokenizer.decode(tokens[0], skip_special_tokens=True))
```

Sources: [README.md:176-198]()

## Chat Message Format for Tuned Models

StableLM tuned models use special tokens to format conversations. Understanding this format is crucial for effective interaction:

### Chat Format Structure

```mermaid
graph LR
    subgraph "Prompt_Structure"
        direction TB
        SystemSection["System Section<br><|SYSTEM|>..."]
        UserSection["User Section<br><|USER|>..."]
        AssistantSection["Assistant Section<br><|ASSISTANT|>..."]
    end
    
    SystemSection --> UserSection --> AssistantSection
    
    subgraph "Code_Entities"
        direction TB
        SystemToken["Special Token ID: 50278<br>Text: <|SYSTEM|>"]
        UserToken["Special Token ID: 50279<br>Text: <|USER|>"]
        AssistantToken["Special Token ID: 50277<br>Text: <|ASSISTANT|>"]
        StopOnTokens["StopOnTokens class<br>Checks for token IDs:<br>50278, 50279, 50277, 1, 0"]
    end
    
    SystemSection -.-> SystemToken
    UserSection -.-> UserToken
    AssistantSection -.-> AssistantToken
    AssistantSection -.-> StopOnTokens
```

Sources: [README.md:176-186](), [README.md:200-209]()

## Generation Parameters

The quality and characteristics of generated text can be controlled with various parameters in the `generate()` method:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `max_new_tokens` | Maximum number of tokens to generate | 64-2000 |
| `temperature` | Controls randomness (higher = more random) | 0.7-1.0 |
| `top_p` | Nucleus sampling parameter | 0.9-0.95 |
| `top_k` | Limits vocabulary to top k tokens | 40-50 |
| `do_sample` | Whether to use sampling or greedy decoding | `True`/`False` |
| `num_beams` | Number of beams for beam search | 1-5 |
| `repetition_penalty` | Penalizes repeated tokens | 1.0-1.2 |

Example with additional parameters:

```python
tokens = model.generate(
    **inputs,
    max_new_tokens=64,     # Generate up to 64 new tokens
    temperature=0.7,       # Control randomness
    do_sample=True,        # Use sampling
    top_p=0.9,             # Nucleus sampling parameter
    top_k=40,              # Limit vocabulary to top 40 tokens
    repetition_penalty=1.1 # Slightly penalize token repetition
)
```

Sources: [README.md:191-196]()

## Multi-turn Conversations

For multi-turn conversations with tuned models, you need to maintain the conversation history and properly format each new user input:

```python
# Initial system prompt
system_prompt = """<|SYSTEM|># StableLM Tuned (Alpha version)
- StableLM is a helpful and harmless open-source AI language model developed by StabilityAI.
- StableLM is excited to be able to help the user, but will refuse to do anything that could be considered harmful to the user.
- StableLM is more than just an information source, StableLM is also able to write poetry, short stories, and make jokes.
- StableLM will refuse to participate in anything that could harm a human.
"""

# First turn
conversation = f"{system_prompt}<|USER|>Hello, who are you?<|ASSISTANT|>"

# Generate response
inputs = tokenizer(conversation, return_tensors="pt").to("cuda")
outputs = model.generate(
    **inputs,
    max_new_tokens=100,
    temperature=0.7,
    do_sample=True,
    stopping_criteria=StoppingCriteriaList([StopOnTokens()])
)
response = tokenizer.decode(outputs[0], skip_special_tokens=True)
assistant_response = response[len(conversation):]

# Update conversation with response
conversation += assistant_response

# Second turn
conversation += "<|USER|>Can you write a short poem about the moon?<|ASSISTANT|>"

# Continue the conversation...
```

Sources: [README.md:168-209]()

## Memory Optimization Techniques

When working with larger models on limited hardware, consider these memory optimization techniques:

```python
# Load in half-precision (FP16)
model = AutoModelForCausalLM.from_pretrained(
    "stabilityai/stablelm-base-alpha-7b-v2",
    torch_dtype=torch.float16,
    device_map="auto"  # Automatically distribute model across available GPUs
)

# Or use the simpler approach for half-precision
model = AutoModelForCausalLM.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model.half().cuda()

# For 8-bit quantization (requires bitsandbytes library)
model = AutoModelForCausalLM.from_pretrained(
    "stabilityai/stablelm-base-alpha-7b-v2",
    load_in_8bit=True,
    device_map="auto"
)

# For 4-bit quantization (requires bitsandbytes >= 0.39.0)
model = AutoModelForCausalLM.from_pretrained(
    "stabilityai/stablelm-base-alpha-7b-v2",
    load_in_4bit=True,
    device_map="auto"
)
```

Sources: [README.md:168-174]()

## Model Selection Guide

This flowchart helps determine which StableLM model to use based on your hardware constraints and use case:

```mermaid
flowchart TD
    Start["Select StableLM Model"]
    
    TaskCheck{"What is your primary use case?"}
    Start --> TaskCheck
    
    TaskCheck -->|"General text generation"| BaseModels["Base Models:<br>AutoModelForCausalLM.from_pretrained<br>stabilityai/stablelm-base-alpha-*"]
    TaskCheck -->|"Conversational assistant"| TunedModels["Tuned Models:<br>AutoModelForCausalLM.from_pretrained<br>stabilityai/stablelm-tuned-alpha-*"]
    
    HardwareCheck{"Available GPU memory?"}
    BaseModels --> HardwareCheck
    TunedModels --> HardwareCheck
    
    HardwareCheck -->|"< 8GB VRAM"| SmallModels["3B Models:<br>stabilityai/stablelm-3b-4e1t<br>stabilityai/stablelm-base-alpha-3b-v2"]
    HardwareCheck -->|"8-16GB VRAM"| MediumModels["7B Models:<br>stabilityai/stablelm-base-alpha-7b-v2<br>stabilityai/stablelm-tuned-alpha-7b"]
    HardwareCheck -->|"> 16GB VRAM"| LargeModels["13B Models:<br>CarperAI/stable-vicuna-13b-delta"]
    
    OptimizationCheck{"Need further optimization?"}
    SmallModels --> OptimizationCheck
    MediumModels --> OptimizationCheck
    
    OptimizationCheck -->|"Yes"| Quantization["Use quantization:<br>load_in_8bit=True<br>or<br>load_in_4bit=True"]
    OptimizationCheck -->|"No"| HalfPrecision["Use half precision:<br>torch_dtype=torch.float16<br>or<br>model.half()"]
```

Sources: [README.md:29-160](), [README.md:162-174]()

## Conclusion

This guide covered the essentials of using StableLM models with the Hugging Face Transformers library. For deeper information on specific topics, refer to:

- [Model Architecture](#2) for details on the underlying architecture of StableLM models
- [Training Process](#3) for information about how models were trained
- [Model Evaluation](#4) for performance benchmarks and comparisons
- [Prompt Engineering](#5.2) for advanced prompting techniques

Sources: [README.md:1-209]()

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides technical guidelines for effective prompt engineering with StableLM models. It covers prompt formats, strategies for different model variants, and task-specific templates to optimize model responses. For information about using StableLM models with the Hugging Face Transformers library, see [Getting Started with Hugging Face](#5.1).

## Prompt Formats for StableLM Models

StableLM models employ different prompt formats depending on the model variant. Understanding these formats is crucial for effective interaction with the models.

### Base Models vs. Tuned Models

```mermaid
flowchart LR
    subgraph "Prompt Format Types"
        direction TB
        BaseFormat["Base Model Format"]
        TunedFormat["Tuned Model Format"]
    end

    subgraph "Model Types"
        direction TB
        BaseModels["Base Models
        stablelm-base-alpha-3b
        stablelm-base-alpha-7b
        stablelm-base-alpha-3b-v2
        stablelm-base-alpha-7b-v2
        stablelm-3b-4e1t"]
        
        TunedModels["Tuned Models
        stablelm-tuned-alpha-3b
        stablelm-tuned-alpha-7b
        StableVicuna-13B"]
    end

    BaseModels --> BaseFormat
    TunedModels --> TunedFormat
    
    BaseFormat --> RawPrompt["Raw Text Input"]
    TunedFormat --> StructuredPrompt["&lt;|SYSTEM|&gt;...&lt;|USER|&gt;...&lt;|ASSISTANT|&gt;..."]
```

Sources: [README.md:169-201]()

### Special Tokens in StableLM-Tuned-Alpha

```mermaid
flowchart TD
    Input["User Input"] --> Tokenizer["AutoTokenizer
    from stabilityai/stablelm-tuned-alpha-*"]
    
    Tokenizer --> TokenSequence["Token Sequence with Special Tokens"]
    
    subgraph "Special Tokens"
        SystemToken["&lt;|SYSTEM|&gt;
        ID: 50278"]
        UserToken["&lt;|USER|&gt;
        ID: 50279"]
        AssistantToken["&lt;|ASSISTANT|&gt;
        ID: 50277"]
        StopTokens["Stop Tokens:
        50278, 50279, 50277, 1, 0"]
    end
    
    TokenSequence --> Model["StableLM Tuned Model"]
    StopTokens --> StoppingCriteria["StopOnTokens Class"]
    StoppingCriteria --> Generation["model.generate()"]
    Model --> Generation
    Generation --> Output["Generated Response"]
```

Sources: [README.md:176-179](), [README.md:201-209]()

## Structured Prompt Templates

Different StableLM models require specific prompt templates to achieve optimal performance.

### StableLM-Tuned-Alpha Template

The StableLM-Tuned-Alpha models are fine-tuned for conversation and require a structured prompt format with special tokens:

| Component | Format | Purpose |
|-----------|--------|---------|
| System Prompt | `<\|SYSTEM\|>` + instructions | Defines model behavior and constraints |
| User Query | `<\|USER\|>` + query | Contains the user's request or question |
| Assistant Response | `<\|ASSISTANT\|>` | Marks where the model should begin generating |

#### Example System Prompt Template

```
<|SYSTEM|># StableLM Tuned (Alpha version)
- StableLM is a helpful and harmless open-source AI language model developed by StabilityAI.
- StableLM is excited to be able to help the user, but will refuse to do anything that could be considered harmful to the user.
- StableLM is more than just an information source, StableLM is also able to write poetry, short stories, and make jokes.
- StableLM will refuse to participate in anything that could harm a human.
```

Sources: [README.md:181-186](), [README.md:203-209]()

### Base Model Prompting

Base models (non-fine-tuned) can be used with simpler prompts but may benefit from additional context or instructions to guide their outputs.

## Prompt Engineering Techniques

### Zero-shot Prompting

```mermaid
graph TD
    subgraph "Zero-shot Prompting Process"
        instruction["Task Instruction"] --> format["Format in Appropriate Template"]
        format --> generate["Generate Response"]
    end

    subgraph "Example Application"
        taskA["Write a poem about neural networks"] --> promptA["&lt;|SYSTEM|&gt;...&lt;|USER|&gt;Write a poem about neural networks&lt;|ASSISTANT|&gt;"]
        promptA --> outputA["Generated poem"]
    end
```

Sources: [README.md:269-272]()

### Few-shot Prompting

```mermaid
graph TD
    subgraph "Few-shot Prompting Process"
        instruction["Task Instruction"] --> examples["Include Example Pairs"]
        examples --> query["Add Target Query"]
        query --> generate["Generate Response"]
    end

    subgraph "Example Structure"
        direction TB
        fewshot["&lt;|SYSTEM|&gt;...
        &lt;|USER|&gt;Example input 1
        &lt;|ASSISTANT|&gt;Example output 1
        &lt;|USER|&gt;Example input 2
        &lt;|ASSISTANT|&gt;Example output 2
        &lt;|USER|&gt;Target input
        &lt;|ASSISTANT|&gt;"]
    end
```

Sources: [README.md:214-237]()

## Task-Specific Prompt Strategies

### Conversation Prompting

For conversational applications, maintain context by appending the ongoing conversation history in the correct format.

```mermaid
sequenceDiagram
    participant User
    participant StableLM as "StableLM-Tuned-Alpha"
    
    User->>StableLM: "&lt;|SYSTEM|&gt;[system prompt]<br>&lt;|USER|&gt;First question&lt;|ASSISTANT|&gt;"
    StableLM->>User: "First response"
    
    Note over User,StableLM: For follow-up queries, include previous exchanges
    
    User->>StableLM: "&lt;|SYSTEM|&gt;[system prompt]<br>&lt;|USER|&gt;First question&lt;|ASSISTANT|&gt;First response<br>&lt;|USER|&gt;Follow-up question&lt;|ASSISTANT|&gt;"
    StableLM->>User: "Follow-up response"
```

Sources: [README.md:214-237]()

### Creative Writing Prompts

When prompting for creative content, provide clear constraints and context for the desired output format.

| Creative Task | Effective Prompt Strategy | Example |
|---------------|---------------------------|---------|
| Stories | Define characters, setting, and conflict | "Write a story about a programmer who fell in love with a deep neural network." |
| Poetry | Specify style, topic, and tone | "Write an epic rap battle song between deep neural networks and symbolic AI" |
| Humor | Set up the context for the joke | "Write a funny conversation after a team fight between Zed and Teemo" |

Sources: [README.md:269-315]()

### Code Generation Prompts

For code generation, specify:
- Programming language
- Functionality requirements
- Input/output examples (if applicable)
- Constraints or edge cases to handle

```mermaid
graph TD
    subgraph "Code Generation Prompt Structure"
        task["Specify Task"] --> lang["Specify Language"]
        lang --> details["Include Implementation Details"]
        details --> constraints["Mention Constraints/Edge Cases"]
    end
    
    subgraph "StableLM Processing"
        prompt["Formatted Prompt"] --> tokenize["Tokenize Input"]
        tokenize --> generate["Generate Code"]
        generate --> validateFormat["Format Validation"]
    end
```

Sources: [README.md:372-392]()

## Managing Generation Parameters

Proper configuration of generation parameters is essential for controlling the output quality and behavior.

### Key Generation Parameters

| Parameter | Function | Recommended Settings |
|-----------|----------|---------------------|
| `max_new_tokens` | Limits response length | 64-512 depending on task |
| `temperature` | Controls randomness | 0.7 for creative, 0.1-0.3 for factual |
| `do_sample` | Enables sampling | `True` for diverse outputs |
| `stopping_criteria` | Handles generation termination | Use `StopOnTokens` class |

### Custom Stopping Criteria Implementation

```python
class StopOnTokens(StoppingCriteria):
    def __call__(self, input_ids: torch.LongTensor, scores: torch.FloatTensor, **kwargs) -> bool:
        stop_ids = set([50278, 50279, 50277, 1, 0])
        return input_ids[0][-1] in stop_ids
```

Sources: [README.md:176-179](), [README.md:190-196]()

## Optimization Techniques

### Prompt Refinement Process

```mermaid
graph TD
    subgraph "Prompt Refinement Cycle"
        initial["Initial Prompt"] --> test["Test Response"]
        test --> analyze["Analyze Output"]
        analyze --> identify["Identify Issues"]
        identify --> refine["Refine Prompt"]
        refine --> test
    end
    
    subgraph "Common Refinements"
        direction LR
        addContext["Add Context"] 
        adjustFormat["Adjust Format"]
        specifyCriteria["Specify Success Criteria"]
        addExamples["Add Examples"]
    end
    
    identify --> addContext
    identify --> adjustFormat
    identify --> specifyCriteria
    identify --> addExamples
```

Sources: [README.md:214-237](), [README.md:269-315](), [README.md:372-392]()

### Model-Specific Considerations

Different StableLM variants have distinct characteristics that affect prompt engineering:

| Model | Training Focus | Prompt Engineering Considerations |
|-------|----------------|----------------------------------|
| StableLM-3B-4E1T | 4 epochs on 1T tokens | May benefit from more detailed instructions |
| StableLM-Alpha-v2 | Improved architecture with SwiGLU | Good balance of capabilities, responsive to formatting |
| StableLM-Tuned-Alpha | Fine-tuned for conversation | Requires structured format with special tokens |
| StableVicuna-13B | RLHF fine-tune of Vicuna-13B | Most responsive to nuanced prompting |

Sources: [README.md:30-92](), [README.md:94-113](), [README.md:142-149]()

## Troubleshooting Common Issues

### Known Limitations

```mermaid
flowchart TD
    subgraph "Common Failure Modes"
        reasoning["Reasoning Tasks"] --> gears["Gear Problems Example"]
        factual["Factual Accuracy"] --> fabrication["Potential Information Fabrication"]
        complexity["Complex Instructions"] --> misalignment["Instruction-Response Misalignment"]
    end
    
    subgraph "Mitigation Strategies"
        breakDown["Break Down Complex Tasks"]
        fewShot["Use Few-Shot Examples"]
        chainThought["Implement Chain-of-Thought"]
        verifyFacts["Request Self-Verification"]
    end
    
    reasoning --> breakDown
    reasoning --> chainThought
    factual --> verifyFacts
    complexity --> fewShot
    complexity --> breakDown
```

Sources: [README.md:394-426]()

### Response Optimization Checklist

1. Verify prompt formatting matches the model variant
2. Check for ambiguity in instructions
3. Consider adding examples for complex tasks
4. Adjust generation parameters based on task requirements
5. Implement proper stopping criteria for complete responses

Sources: [README.md:176-179](), [README.md:214-237]()

## Best Practices Summary

1. Use model-appropriate prompt formats (special tokens for tuned models)
2. Provide clear, specific instructions
3. Include examples for complex or nuanced tasks
4. Configure generation parameters based on task requirements
5. Implement proper stopping criteria to prevent incomplete responses
6. Iterate and refine prompts based on output analysis

Sources: [README.md:169-201](), [README.md:214-237](), [README.md:269-315](), [README.md:372-392]()

---

# Page: License and Legal Information

# License and Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides comprehensive information about the licenses that apply to different components of the StableLM repository. It covers model licensing, code licensing, usage restrictions, and attribution requirements. Understanding these legal aspects is crucial for proper usage, distribution, and derivative work creation based on StableLM models and code.

This page focuses specifically on licensing and legal information. For information about how to use StableLM models for inference, see [Usage Guide](#5) and [Getting Started with Hugging Face](#5.1).

## License Overview

StableLM components are licensed under different licenses depending on their nature and intended use. The table below summarizes the licensing structure:

| Component | License | Commercial Use | Modification Allowed | Share-Alike Requirement |
|-----------|---------|----------------|----------------------|-------------------------|
| Base Models (StableLM-Base-Alpha, StableLM-3B-4E1T) | CC BY-SA-4.0 | Yes | Yes | Yes |
| Fine-tuned Models (StableLM-Tuned-Alpha) | CC BY-NC-SA-4.0 | No | Yes | Yes |
| Delta Weights (StableVicuna-13B) | CC BY-NC-SA-4.0 | No | Yes | Yes |
| Repository Code | Apache License 2.0 | Yes | Yes | No |

Sources: [README.md:12-12](), [README.md:24-24](), [README.md:444-448]()

## Model Licensing Structure

```mermaid
flowchart TD
    subgraph "StableLM License Structure"
        direction TB
        
        subgraph "Base Models (CC BY-SA-4.0)"
            SLM3B4E1T["StableLM-3B-4E1T"]
            SLMAlphaV2_3B["StableLM-Base-Alpha-3B-v2"]
            SLMAlphaV2_7B["StableLM-Base-Alpha-7B-v2"]
            SLMAlpha_3B["StableLM-Base-Alpha-3B"]
            SLMAlpha_7B["StableLM-Base-Alpha-7B"]
        end
        
        subgraph "Fine-tuned Models (CC BY-NC-SA-4.0)"
            SLMTunedAlpha_3B["StableLM-Tuned-Alpha-3B"]
            SLMTunedAlpha_7B["StableLM-Tuned-Alpha-7B"]
            StableVicuna["StableVicuna-13B (Delta weights)"]
        end
        
        subgraph "Code (Apache License 2.0)"
            RepoCode["Repository Code"]
            Scripts["Scripts"]
            Configs["Configuration Files"]
        end
        
        SLMAlpha_3B --> SLMTunedAlpha_3B
        SLMAlpha_7B --> SLMTunedAlpha_7B
    end
```

Sources: [README.md:12-13](), [README.md:20-21](), [README.md:24-25](), [README.md:444-448]()

## Base Models Licensing (CC BY-SA-4.0)

The following models are released under the Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA-4.0) license:

1. StableLM-3B-4E1T
2. StableLM-Base-Alpha-3B and StableLM-Base-Alpha-7B
3. StableLM-Base-Alpha-3B-v2 and StableLM-Base-Alpha-7B-v2

This license allows for:
- Commercial and non-commercial use
- Distribution and sharing
- Modification and adaptation
- Creation of derivative works

With the following conditions:
- **Attribution**: You must give appropriate credit to Stability AI, provide a link to the license, and indicate if changes were made.
- **ShareAlike**: If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original.

Sources: [README.md:12-12](), [README.md:24-24](), [README.md:444-445]()

## Fine-tuned Models Licensing (CC BY-NC-SA-4.0)

The following models are released under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA-4.0) license:

1. StableLM-Tuned-Alpha-3B and StableLM-Tuned-Alpha-7B
2. StableVicuna-13B (released as delta weights)

This license allows for:
- Non-commercial use
- Distribution and sharing
- Modification and adaptation
- Creation of derivative works

With the following conditions:
- **Attribution**: You must give appropriate credit to Stability AI, provide a link to the license, and indicate if changes were made.
- **NonCommercial**: You may not use the material for commercial purposes.
- **ShareAlike**: If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original.

The non-commercial restriction follows the original license specified by Stanford Alpaca, as these models were fine-tuned using methodologies and/or data from that project.

Sources: [README.md:20-21](), [README.md:154-154](), [README.md:446-447]()

## Code Licensing (Apache License 2.0)

All code in the StableLM repository is licensed under the Apache License 2.0. This includes:

- Python scripts
- Configuration files
- Utility code
- Examples

The Apache License 2.0 is a permissive license that allows:
- Commercial and non-commercial use
- Distribution and modification
- Sublicensing
- Patent grants

With the following conditions:
- Include the original license
- State changes made to the code
- Preserve copyright notices

Sources: [README.md:448-448](), [LICENSE:1-201]()

## License Relationship to Code Components

```mermaid
graph TD
    subgraph "Code Components and Associated Licenses"
        RepoStructure["Repository Structure"]
        
        subgraph "Apache License 2.0"
            Config["Configuration Files<br>(configs/*.yml)"]
            Scripts["Python Scripts"]
            Utils["Utility Functions"]
            Examples["Examples & Notebooks"]
        end
        
        subgraph "Model Weights"
            Base["Base Model Weights<br>(CC BY-SA-4.0)"]
            Tuned["Fine-tuned Model Weights<br>(CC BY-NC-SA-4.0)"]
            Delta["Delta Weights<br>(CC BY-NC-SA-4.0)"]
        end
        
        RepoStructure --> Config
        RepoStructure --> Scripts
        RepoStructure --> Utils
        RepoStructure --> Examples
        RepoStructure --> Base
        RepoStructure --> Tuned
        RepoStructure --> Delta
        
        Config -.-> Base
        Scripts -.-> |"Used to create"| Tuned
        Base --> |"Fine-tuned into"| Tuned
    end
```

Sources: [README.md:444-448](), [LICENSE:1-201]()

## Understanding Creative Commons Licenses

### CC BY-SA-4.0 (Attribution-ShareAlike)

This license requires that others who use your work in any way must give you credit the way you request, and license their new creations under the identical terms. This license is often compared to "copyleft" free and open source software licenses.

Key points:
- **Attribution**: Credit must be given to Stability AI
- **ShareAlike**: Derivative works must be shared under the same license

### CC BY-NC-SA-4.0 (Attribution-NonCommercial-ShareAlike)

This license adds a non-commercial restriction to the ShareAlike license. It allows others to remix, adapt, and build upon your work non-commercially, as long as they credit you and license their new creations under the identical terms.

Key points:
- **Attribution**: Credit must be given to Stability AI
- **NonCommercial**: Cannot be used for commercial purposes
- **ShareAlike**: Derivative works must be shared under the same license

Sources: [README.md:444-447]()

## Commercial Usage Considerations

When considering commercial usage of StableLM models, it's important to understand the licensing distinctions:

1. **Permitted for commercial use**:
   - StableLM-3B-4E1T model
   - StableLM-Base-Alpha models (both original and v2 variants)
   - Repository code (under Apache License 2.0)

2. **Not permitted for commercial use**:
   - StableLM-Tuned-Alpha models
   - StableVicuna-13B delta weights

For commercial applications, you should use the base models or create your own fine-tuned versions of the base models (while adhering to the ShareAlike requirement).

Sources: [README.md:444-447]()

## Attribution Requirements

Proper attribution is required for all StableLM models. According to Creative Commons best practices, attribution should include:

1. Title of the material
2. Name of the creator (Stability AI)
3. Link to the license
4. Indication if changes were made

Example attribution format:
```
This work uses [Model Name] by Stability AI, licensed under [CC BY-SA-4.0 or CC BY-NC-SA-4.0 as appropriate].
[If applicable] Changes were made to the original model.
```

Sources: [README.md:444-445]()

## Derivative Works and ShareAlike Requirements

Both the CC BY-SA-4.0 and CC BY-NC-SA-4.0 licenses include a "ShareAlike" requirement, which means that any derivative works must be distributed under the same license as the original. 

Key implications:
- If you fine-tune a StableLM-Base-Alpha model, your resulting model must be released under CC BY-SA-4.0
- If you modify a StableLM-Tuned-Alpha model, your resulting model must be released under CC BY-NC-SA-4.0

Note that the ShareAlike provision doesn't apply to the outputs generated by the models, only to modifications of the models themselves.

Sources: [README.md:444-447]()

## License Compatibility Considerations

When combining StableLM with other models or code, license compatibility becomes important:

```mermaid
flowchart TD
    subgraph "License Compatibility"
        SLM["StableLM Models"]
        SLM --> BYSA["CC BY-SA-4.0<br>Base Models"]
        SLM --> BYNCSA["CC BY-NC-SA-4.0<br>Tuned Models"]
        
        OtherLicenses["Other Licenses"]
        OtherLicenses --> Permissive["Permissive Licenses<br>MIT, BSD, Apache"]
        OtherLicenses --> Copyleft["Copyleft Licenses<br>GPL, AGPL"]
        OtherLicenses --> Other["Other CC Licenses"]
        
        BYSA --> |"Compatible with"| Apache["Apache 2.0<br>(Code)"]
        BYSA -.-> |"May have<br>compatibility issues"| Copyleft
        
        BYNCSA -.-> |"Not compatible for<br>commercial use"| Permissive
        BYNCSA -.-> |"Not compatible for<br>commercial use"| Copyleft
    end
```

Sources: [README.md:444-448](), [LICENSE:1-201]()

## Special Case: StableVicuna Delta Weights

StableVicuna-13B is released as delta weights due to the licensing restrictions of the underlying LLaMA model. Users need to:

1. Obtain the original LLaMA-13B weights (which has its own license terms)
2. Apply the StableVicuna delta weights
3. Adhere to both the LLaMA license terms and the CC BY-NC-SA-4.0 license of StableVicuna

This is a more complex licensing scenario that requires compliance with multiple licenses.

Sources: [README.md:20-21](), [README.md:154-157]()

## Conclusion

Understanding the licensing terms for StableLM components is essential for proper usage and compliance. The repository uses a dual-licensing approach with Creative Commons licenses for models and Apache License 2.0 for code. Base models allow commercial use (under CC BY-SA-4.0), while fine-tuned models are restricted to non-commercial use (under CC BY-NC-SA-4.0).

When using StableLM, always check the specific license that applies to the component you're using and ensure that your usage complies with the terms of that license. For any legal uncertainties about usage, consult with a legal professional specialized in intellectual property and open-source licensing.

Sources: [README.md:444-448](), [LICENSE:1-201]()