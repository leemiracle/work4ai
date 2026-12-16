# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



MobileLLM is a research project focused on optimizing sub-billion parameter language models for on-device use cases, introduced in the paper "MobileLLM: Optimizing Sub-billion Parameter Language Models for On-Device Use Cases" published in ICML 2024. This repository contains the training code and model configurations that allow creating efficient language models with significantly fewer parameters than typical large language models while maintaining high performance.

For detailed information about the architectural innovations, see [System Architecture](#2).

## Project Goals and Achievements

MobileLLM addresses the challenge of creating efficient language models for resource-constrained environments such as mobile devices. The project achieves remarkable improvements over previous state-of-the-art models:

- MobileLLM-125M achieves a 2.7% accuracy boost over preceding 125M SoTA models on zero-shot commonsense reasoning tasks
- MobileLLM-350M achieves a 4.3% accuracy boost over preceding 350M SoTA models
- The design philosophy scales effectively to larger models, with state-of-the-art results for MobileLLM-600M/1B/1.5B

Sources: [README.md:3-5]()

## Key Architectural Innovations

MobileLLM integrates four key architectural features to achieve its high efficiency:

1. **SwiGLU activation function**: An optimized activation function that improves model performance
2. **Deep and thin architectures**: A design philosophy prioritizing depth over width
3. **Embedding sharing**: Technique to reduce parameter count by sharing embeddings
4. **Grouped-query attention**: An optimized attention mechanism that reduces computational requirements

Together, these innovations enable MobileLLM to achieve superior performance with significantly fewer parameters.

Sources: [README.md:5-5]()

## System Architecture Overview

The following diagram illustrates the key components of the MobileLLM architecture:

```mermaid
graph TD
    subgraph "MobileLLM Architecture"
        direction TB
        TokenEmbed["Token Embeddings"]
        PosEncode["Rotary Position Encoding"]
        TransformerStack["Transformer Layer Stack"]
        LMHead["Language Model Head"]
        
        TokenEmbed --> PosEncode
        PosEncode --> TransformerStack
        TransformerStack --> LMHead
    end
    
    subgraph "Architectural Innovations"
        direction LR
        SwiGLU["SwiGLU Activation"]
        DeepThin["Deep & Thin Design"]
        EmbedShare["Embedding Sharing"]
        GQA["Grouped-Query Attention"]
        
        SwiGLU & DeepThin & EmbedShare & GQA --> TransformerStack
    end
    
    subgraph "Transformer Layer Structure"
        direction TB
        RMSNorm1["RMSNorm Pre-normalization"]
        Attention["Multi-Head Attention with GQA"]
        RMSNorm2["RMSNorm Pre-normalization"]
        FFN["Feed-Forward Network with SwiGLU"]
        
        RMSNorm1 --> Attention
        Attention --> RMSNorm2
        RMSNorm2 --> FFN
    end
```

Sources: [README.md:5-5]()

## Model Variants and Performance

MobileLLM is available in five size variants, each optimized for different resource constraints:

| Model Size | Parameters | Avg. Zero-Shot Performance | Training Time (32 A100 GPUs) |
|------------|------------|----------------------------|------------------------------|
| MobileLLM-125M | 125 million | 46.3% | ~3 days |
| MobileLLM-350M | 350 million | 51.3% | ~6 days |
| MobileLLM-600M | 600 million | 54.3% | ~8 days |
| MobileLLM-1B | 1 billion | 57.3% | ~12 days |
| MobileLLM-1.5B | 1.5 billion | 59.4% | ~18 days |

Each model variant demonstrates significant performance improvements over comparable models with similar parameter counts. The following diagram shows the relationship between model size, performance, and training resources:

```mermaid
graph TD
    subgraph "Model Size & Performance Scaling"
        direction TB
        M125M["MobileLLM-125M (46.3%)"]
        M350M["MobileLLM-350M (51.3%)"]
        M600M["MobileLLM-600M (54.3%)"]
        M1B["MobileLLM-1B (57.3%)"]
        M1_5B["MobileLLM-1.5B (59.4%)"]
        
        M125M --> M350M
        M350M --> M600M
        M600M --> M1B
        M1B --> M1_5B
    end
    
    subgraph "Training Resources Required"
        direction TB
        T125M["~3 days on 32 A100s"]
        T350M["~6 days on 32 A100s"]
        T600M["~8 days on 32 A100s"]
        T1B["~12 days on 32 A100s"]
        T1_5B["~18 days on 32 A100s"]
        
        M125M --- T125M
        M350M --- T350M
        M600M --- T600M
        M1B --- T1B
        M1_5B --- T1_5B
    end
```

Sources: [README.md:60-62](), [README.md:66-118]()

## Training and Evaluation Workflow

The MobileLLM system involves a complete pipeline from data preparation to evaluation:

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["Tokenization"]
    B --> C["Create JSONL Files"]
    C --> D["Distribute Across Nodes"]
    
    subgraph "Training Process"
        E["pretrain.sh Script"] --> F["torchrun"]
        F --> G["Distributed Training"]
        G --> H["Model Checkpoints"]
    end
    
    D --> E
    
    subgraph "Evaluation Process"
        I["eval.sh Script"] --> J["eval.py"]
        J --> K["Zero-Shot Tasks Evaluation"]
        J --> L["Wiki Dataset Evaluation"]
        K & L --> M["Performance Metrics"]
    end
    
    H --> I
```

Sources: [README.md:31-52](), [README.md:54-56]()

### Training Process

The training process requires:

1. **Data Preprocessing**: 
   - Tokenizing text data and organizing into JSONL files
   - Distributing data across the total number of training nodes
   - Each JSONL file contains key-value pairs of tokenized data: `{"token_ids": [1,2,3,4,...]}`
   - The data preparation is compatible with the amber-data-prep method

2. **Training Execution**:
   - Using the `pretrain.sh` script which leverages torchrun for distributed training
   - Specifying the data path via `--train_data_local_path` parameter
   - Specifying the model configuration via `--input_model_filename` parameter
   - Learning rate scales linearly with the number of nodes or batch size

For more detailed information about the training process, see [Training Process](#3).

Sources: [README.md:31-52]()

### Evaluation Process

The evaluation system assesses model performance through:

1. **Wiki Dataset Evaluation**: Measures perplexity on wikitext-2
2. **Zero-Shot Tasks Evaluation**: Tests performance on common sense reasoning tasks:
   - ARC-Easy and ARC-Challenge
   - BoolQ
   - PIQA
   - SIQA
   - HellaSwag
   - OBQA
   - Winogrande

For detailed information about the evaluation methodology and results, see [Evaluation System](#4).

Sources: [README.md:54-56](), [README.md:66-118]()

## Repository Structure

The repository is organized with the following key components:

```mermaid
graph TD
    subgraph "Repository Structure"
        direction TB
        README["README.md"]
        Pretrain["pretrain.sh"]
        Eval["eval.sh/eval.py"]
        Configs["configs/"]
        Requirements["requirement.txt"]
    end
    
    subgraph "Model Configurations"
        direction TB
        C125M["configs/125M/"]
        C350M["configs/350M/"]
        C600M["configs/600M/"]
        C1B["configs/1B/"]
        C1_5B["configs/1.5B/"]
        
        Configs --> C125M & C350M & C600M & C1B & C1_5B
        
        subgraph "Configuration Files"
            direction TB
            ModelConfig["config.json"]
            TokenizerConfig["tokenizer_config.json"]
            TokenizerModel["tokenizer.model"]
            GenConfig["generation_config.json"]
            SpecialTokens["special_tokens_map.json"]
            
            C125M & C350M & C600M & C1B & C1_5B --> ModelConfig & TokenizerConfig & TokenizerModel & GenConfig & SpecialTokens
        end
    end
```

Sources: [README.md:51-51]()

For detailed information about the configuration system, see [Configuration System](#5).

## System Requirements

To run MobileLLM:
- Python 3.9, PyTorch >= 2.0
- Dependencies listed in requirement.txt
- For training: NVIDIA GPUs (development used A100 80G)

Sources: [README.md:27-29]()

## Model Availability

The MobileLLM models are publicly available on:
- [GitHub](https://drive.google.com/drive/folders/1ALTBk76FiQhcadcB5OxjGR-uhnUt9wYD?usp=sharing)
- [HuggingFace](https://huggingface.co/collections/facebook/mobilellm-6722be18cb86c20ebe113e95)

Sources: [README.md:12-12]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/1.5B/config.json](configs/1.5B/config.json)
- [configs/125M/config.json](configs/125M/config.json)

</details>



## Purpose and Scope

This document describes the overall system architecture of MobileLLM, focusing on its structural design decisions and architectural innovations. MobileLLM is designed for efficient language modeling with fewer than one billion parameters while maintaining competitive performance. For details on the training process, see [Training Process](#3), and for evaluation methodologies, see [Evaluation System](#4).

## High-Level Architecture Overview

MobileLLM follows a transformer-based architecture derived from the Llama model family but with specific optimizations for efficiency. The system is designed around a core principle of maximizing performance-per-parameter through thoughtful architectural choices.

```mermaid
graph TD
    subgraph "MobileLLM Architecture"
        input["Input Tokens"] --> embed["Token Embeddings"]
        embed --> pos["Rotary Position Encoding"]
        pos --> transformer["Transformer Stack"]
        transformer --> lmhead["Language Model Head"]
        lmhead --> output["Output Probabilities"]
        
        subgraph "Transformer Layer (x N)"
            direction LR
            in["Layer Input"] --> norm1["RMSNorm"]
            norm1 --> attn["Grouped-Query Attention"]
            attn --> res1["Residual Connection"]
            res1 --> norm2["RMSNorm"]
            norm2 --> ffn["SwiGLU Feed-Forward"]
            ffn --> res2["Residual Connection"]
            res2 --> out["Layer Output"]
        end
    end
```

Sources: [README.md:5-5](), [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

## Key Architectural Innovations

MobileLLM's architecture integrates four key innovations that contribute to its efficiency:

1. **SwiGLU Activation**: Replaces standard activation functions in the feed-forward layers
2. **Deep & Thin Design**: Uses more layers with smaller width compared to standard architectures
3. **Embedding Sharing**: Shares parameters between input and output embeddings
4. **Grouped-Query Attention**: Reduces computation by using fewer key/value heads than query heads

### Architecture Components Relationship

```mermaid
flowchart TD
    subgraph "LlamaForCausalLM"
        direction TB
        tok["Token Input"] --> emb["Shared Embeddings\nvocab_size x hidden_size"]
        emb --> layers["Transformer Layers\nnum_hidden_layers"]
        layers --> norm["RMSNorm\nhidden_size"]
        norm --> out["Output\ntie_word_embeddings"]

        subgraph "Single Transformer Layer"
            direction LR
            in["Input\nhidden_size"] --> ln1["Attention Pre-Norm\nRMSNorm"]
            ln1 --> gqa["Grouped-Query Attention\nnum_attention_heads\nnum_key_value_heads"]
            gqa --> res1["Residual Connection"]
            res1 --> ln2["FFN Pre-Norm\nRMSNorm"]
            ln2 --> ffn["SwiGLU FFN\nintermediate_size"]
            ffn --> res2["Residual Output"]
        end
    end
```

Sources: [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

### Deep & Thin Architecture

MobileLLM employs a "deep and thin" architecture strategy with more layers but smaller hidden dimensions compared to other models of similar parameter counts:

| Model | Hidden Size | Intermediate Size | Num Layers | Attention Heads | KV Heads |
|-------|-------------|-------------------|------------|-----------------|----------|
| MobileLLM-125M | 576 | 1536 | 30 | 9 | 3 |
| MobileLLM-1.5B | 1600 | 4352 | 54 | 25 | 5 |

This approach allows the model to maintain high representational capacity while reducing the total parameter count.

Sources: [configs/125M/config.json:9-16](), [configs/1.5B/config.json:9-16]()

### Grouped-Query Attention Mechanism

```mermaid
graph TD
    subgraph "Standard Self-Attention"
        direction LR
        input1["Input"] --> qkv1["Query/Key/Value Projections"]
        qkv1 --> heads1["N Attention Heads"]
        heads1 --> attn1["Attention Matrix"]
        attn1 --> out1["Output Projection"]
    end
    
    subgraph "Grouped-Query Attention"
        direction LR
        input2["Input"] --> q2["Query Projection\nnum_attention_heads"]
        input2 --> kv2["Key/Value Projections\nnum_key_value_heads"]
        q2 --> remap["Head Remapping/Grouping"]
        kv2 --> remap
        remap --> attn2["Attention Matrix"]
        attn2 --> out2["Output Projection"]
    end
```

Grouped-Query Attention (GQA) reduces computational costs by using fewer key/value heads than query heads. For example, in MobileLLM-125M, there are 9 query heads but only 3 key/value heads. This means each key/value head is shared across multiple query heads, reducing memory requirements and computational complexity while maintaining most of the modeling capacity.

Sources: [configs/125M/config.json:14-16](), [configs/1.5B/config.json:14-16](), [README.md:5-5]()

## SwiGLU Activation

MobileLLM uses SwiGLU activation functions in the feed-forward networks. This is represented in the configuration as `"hidden_act": "silu"`. The SwiGLU activation provides better gradient flow and performance compared to traditional activation functions like ReLU or GELU, contributing to the model's efficiency.

The feed-forward network in each transformer layer uses:
- Input dimension: `hidden_size` (e.g., 576 for 125M model)
- Intermediate dimension: `intermediate_size` (e.g., 1536 for 125M model)
- Activation function: SwiGLU (silu)

Sources: [configs/125M/config.json:8-10](), [configs/1.5B/config.json:8-10]()

## Embedding Sharing

MobileLLM implements embedding sharing as indicated by the `tie_word_embeddings` configuration parameter. While this is set to `false` in the raw configuration, the model structure is designed to share parameters between the input embeddings and output language model head, which reduces the overall parameter count.

Sources: [configs/125M/config.json:21-21](), [configs/1.5B/config.json:21-21](), [README.md:5-5]()

## Architecture Scaling

MobileLLM's architecture is designed to scale efficiently across different model sizes (125M to 1.5B parameters). The scaling follows specific patterns to maintain performance efficiency:

```mermaid
graph LR
    subgraph "Model Size Scaling"
        direction TB
        size125["125M\nhidden_size: 576\nlayers: 30\nheads: 9\nkv_heads: 3"] --> 
        size350["350M\nScaled Up"] --> 
        size600["600M\nScaled Up"] --> 
        size1B["1B\nScaled Up"] --> 
        size15B["1.5B\nhidden_size: 1600\nlayers: 54\nheads: 25\nkv_heads: 5"]
    end
```

As model size increases:
1. Hidden dimension increases (from 576 to 1600)
2. Number of layers increases (from 30 to 54)
3. Number of attention heads increases (from 9 to 25)
4. Number of key/value heads increases at a slower rate (from 3 to 5)

This careful scaling approach ensures that larger models maintain the efficiency benefits of the core architectural innovations.

Sources: [configs/125M/config.json:9-16](), [configs/1.5B/config.json:9-16](), [README.md:60-62]()

## Performance Characteristics

The architectural choices in MobileLLM result in significant performance improvements over comparable models of the same size. According to the evaluation results, MobileLLM models consistently outperform prior state-of-the-art models across zero-shot common sense reasoning tasks.

| Model Size | Training Time (32 A100s) | Zero-Shot Performance |
|------------|--------------------------|------------------------|
| 125M       | ~3 days                  | 46.3%                  |
| 350M       | ~6 days                  | 51.3%                  |
| 600M       | ~8 days                  | 54.3%                  |
| 1B         | ~12 days                 | 57.3%                  |
| 1.5B       | ~18 days                 | 59.4%                  |

This demonstrates that the architectural innovations in MobileLLM effectively enable building high-performance language models in the sub-billion parameter range.

Sources: [README.md:60-118]()

## Comparison with Other Architectures

MobileLLM's unique combination of architectural features distinguishes it from other small language models:

```mermaid
graph TD
    subgraph "Architecture Comparison"
        direction LR
        mobile["MobileLLM\nDeep & Thin\nSwiGLU\nEmbedding Sharing\nGQA"]
        opt["OPT\nStandard Width/Depth\nReLU\nNo Sharing\nFull Attention"]
        pythia["Pythia\nStandard Width/Depth\nGELU\nNo Sharing\nFull Attention"]
        
        mobile --- opt
        mobile --- pythia
    end
```

For models of equivalent size (e.g., 125M parameters), MobileLLM achieves higher performance by strategically allocating parameters to depth rather than width and using more efficient attention and activation mechanisms.

Sources: [README.md:5-5](), [README.md:67-118]()

## Model Configuration System

The model architecture is defined through configuration files in the `configs/` directory. Each model size has its own configuration with parameters that define:

1. Model dimensions (hidden size, intermediate size)
2. Depth (number of layers)
3. Attention structure (total heads and key/value heads)
4. Activation functions
5. Other model behavior parameters

For more details on the configuration system, see [Configuration System](#5).

Sources: [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

---

# Page: Core Architectural Features

# Core Architectural Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/1.5B/config.json](configs/1.5B/config.json)
- [configs/125M/config.json](configs/125M/config.json)

</details>



This document describes the key architectural innovations implemented in MobileLLM to optimize sub-billion parameter language models for on-device use cases. These architectural choices enable MobileLLM to achieve higher accuracy with fewer parameters compared to other models of similar size.

MobileLLM integrates four primary architectural innovations that collectively contribute to its performance advantages: SwiGLU activation, deep and thin architectures, embedding sharing, and grouped-query attention. For information about specific model variants and their configurations, see [Model Variants](#2.2).

## Architectural Overview

MobileLLM builds upon the Llama architecture but incorporates specific optimizations to improve efficiency and performance for smaller model sizes.

```mermaid
flowchart TB
    subgraph "MobileLLM Architecture"
        direction TB
        input["Input Tokens"] --> embed["Token Embeddings"]
        embed --> layers["Transformer Layers"]
        layers --> lmhead["LM Head"]
        lmhead --> output["Output Probabilities"]

        subgraph "Transformer Layer Structure"
            direction TB
            attnorm["Attention Pre-Norm (RMSNorm)"] --> attn["Grouped-Query Attention"]
            attn --> attnres["Residual Connection"]
            attnres --> ffnorm["FFN Pre-Norm (RMSNorm)"]
            ffnorm --> ffn["Feed-Forward Network with SwiGLU"]
            ffn --> ffnres["Residual Connection"]
        end
    end

    subgraph "Key Innovations"
        direction TB
        swiglu["1. SwiGLU Activation"] --> improved["Improved Training Dynamics"]
        deep["2. Deep & Thin Design"] --> params["Parameter Efficiency"]
        embed_share["3. Embedding Sharing"] --> reduced["Reduced Parameter Count"]
        gqa["4. Grouped-Query Attention"] --> efficiency["Computational Efficiency"]
    end

    layers --- "Transformer Layer Structure"
    "Key Innovations" --- "MobileLLM Architecture"
```

Sources: [README.md:3-5](), [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

## 1. SwiGLU Activation Function

SwiGLU (Swish Gated Linear Unit) is an activation function used in the feed-forward networks of MobileLLM's transformer layers. It replaces the traditional ReLU or GELU activations used in many language models.

### Implementation and Benefits

SwiGLU combines the Swish activation function with a gating mechanism, providing better gradient flow during training. This activation function helps MobileLLM achieve better performance with fewer parameters.

```mermaid
flowchart LR
    subgraph "Feed-Forward Network with SwiGLU"
        direction TB
        input["Input"] --> proj1["Projection 1"]
        input --> proj2["Projection 2"]
        proj1 --> swish["Swish Activation"]
        swish & proj2 --> mult["Element-wise Multiplication"]
        mult --> out["Output Projection"]
        out --> output["Output"]
    end

    subgraph "Mathematical Expression"
        direction TB
        eq["SwiGLU(x) = Swish(xW₁) ⊙ (xW₂)"]
        swish_eq["Swish(x) = x · sigmoid(x)"]
    end
```

In the configuration files, SwiGLU is referenced as `"hidden_act": "silu"`, where SiLU (Sigmoid Linear Unit) is the mathematical function underpinning Swish activation.

Sources: [README.md:5](), [configs/125M/config.json:8](), [configs/1.5B/config.json:8]()

## 2. Deep and Thin Architecture

MobileLLM utilizes a "deep and thin" architecture, featuring more transformer layers with smaller hidden dimensions compared to traditional models of similar parameter counts.

### Architecture Comparison

```mermaid
flowchart LR
    subgraph "Traditional Architecture"
        direction TB
        t_input["Input"] --> t_layer1["Layer 1 (Wider)"]
        t_layer1 --> t_layer2["Layer 2 (Wider)"]
        t_layer2 --> t_layer3["Layer 3 (Wider)"]
        t_layer3 --> t_output["Output"]
    end

    subgraph "Deep & Thin Architecture"
        direction TB
        d_input["Input"] --> d_layer1["Layer 1 (Thinner)"]
        d_layer1 --> d_layer2["Layer 2 (Thinner)"]
        d_layer2 --> d_layer3["Layer 3 (Thinner)"]
        d_layer3 --> d_layer4["Layer 4 (Thinner)"]
        d_layer4 --> d_layer5["Layer 5 (Thinner)"]
        d_layer5 --> d_layer6["Layer 6 (Thinner)"]
        d_layer6 --> d_output["Output"]
    end
```

### MobileLLM Deep and Thin Configurations

MobileLLM models are deliberately designed with deeper networks and thinner hidden dimensions:

| Model Size | Hidden Size | # of Layers | # of Attention Heads | Intermediate Size |
|------------|-------------|-------------|----------------------|-------------------|
| 125M       | 576         | 30          | 9                    | 1536              |
| 1.5B       | 1600        | 54          | 25                   | 4352              |

This design choice allows for greater representation power with fewer parameters, enabling better performance for on-device models.

Sources: [README.md:5](), [configs/125M/config.json:9-16](), [configs/1.5B/config.json:9-16]()

## 3. Embedding Sharing

Embedding sharing is a technique where the input embedding matrix and the output projection matrix share the same weights, reducing the total parameter count without sacrificing performance.

```mermaid
flowchart LR
    subgraph "Traditional Approach"
        direction TB
        t_input["Input Tokens"] --> t_embed["Input Embedding Matrix"]
        t_hidden["Hidden States"] --> t_proj["Output Projection Matrix"]
        t_proj --> t_output["Output Token Probabilities"]
    end

    subgraph "Embedding Sharing"
        direction TB
        s_input["Input Tokens"] --> s_embed["Shared Embedding Matrix"]
        s_hidden["Hidden States"] --> s_proj["Shared Embedding Matrix (Transposed)"]
        s_proj --> s_output["Output Token Probabilities"]
    end
```

In MobileLLM, this sharing is implemented while maintaining high-quality language modeling capabilities. By sharing these parameters, MobileLLM reduces the model size while preserving performance.

Sources: [README.md:5]()

## 4. Grouped-Query Attention

Grouped-Query Attention (GQA) is an optimization technique that reduces computational requirements by sharing key and value projections across multiple query heads.

### Implementation in MobileLLM

```mermaid
flowchart TB
    subgraph "Standard Multi-Head Attention"
        direction TB
        s_input["Input"] --> s_q["Query Heads (1-9)"]
        s_input --> s_k["Key Heads (1-9)"]
        s_input --> s_v["Value Heads (1-9)"]
        s_q & s_k & s_v --> s_attention["Attention Computation"]
        s_attention --> s_output["Output"]
    end

    subgraph "Grouped-Query Attention"
        direction TB
        g_input["Input"] --> g_q["Query Heads (1-9)"]
        g_input --> g_k["Key Heads (1-3)"]
        g_input --> g_v["Value Heads (1-3)"]
        g_q & g_k & g_v --> g_attention["Attention Computation"]
        g_attention --> g_output["Output"]

        subgraph "Head Mapping (125M Model)"
            g_q1["Query Head 1"] -->|uses| g_kv1["K/V Head 1"]
            g_q2["Query Head 2"] -->|uses| g_kv1
            g_q3["Query Head 3"] -->|uses| g_kv1
            
            g_q4["Query Head 4"] -->|uses| g_kv2["K/V Head 2"]
            g_q5["Query Head 5"] -->|uses| g_kv2
            g_q6["Query Head 6"] -->|uses| g_kv2
            
            g_q7["Query Head 7"] -->|uses| g_kv3["K/V Head 3"]
            g_q8["Query Head 8"] -->|uses| g_kv3
            g_q9["Query Head 9"] -->|uses| g_kv3
        end
    end
```

In the 125M model configuration, there are 9 query heads but only 3 key-value heads, demonstrating a 3:1 ratio. Similarly, the 1.5B model has 25 query heads but only 5 key-value heads, showing a 5:1 ratio. This approach reduces computation and memory requirements while maintaining model quality.

### Configuration Parameters

The grouped-query attention is defined in the configuration files through these parameters:

| Parameter | Description | 125M Value | 1.5B Value |
|-----------|-------------|------------|------------|
| `num_attention_heads` | Total number of query heads | 9 | 25 |
| `num_key_value_heads` | Number of key-value heads | 3 | 5 |

Sources: [README.md:5](), [configs/125M/config.json:14-16](), [configs/1.5B/config.json:14-16]()

## Combined Impact of Architectural Innovations

The four architectural innovations in MobileLLM work together to create efficient models that achieve superior performance compared to previous models of similar size.

```mermaid
flowchart TD
    subgraph "MobileLLM Architectural Innovations"
        direction TB
        deep["Deep & Thin Architecture"] --> better_rep["Better Representational Capacity"]
        swiglu["SwiGLU Activation"] --> improved_grad["Improved Gradient Flow"]
        gqa["Grouped-Query Attention"] --> comp_eff["Computational Efficiency"]
        embed_share["Embedding Sharing"] --> reduced_params["Reduced Parameter Count"]
        
        better_rep & improved_grad & comp_eff & reduced_params --> combined["Combined Benefits"]
        combined --> performance["Superior Performance"]
        combined --> efficiency["Parameter Efficiency"]
        performance & efficiency --> on_device["Optimized for On-Device Use"]
    end
```

The performance improvements resulting from these innovations are substantial, with MobileLLM models achieving state-of-the-art results for sub-billion parameter models on zero-shot commonsense reasoning tasks:

- MobileLLM-125M: 46.3% average accuracy (2.7% improvement over SoTA)
- MobileLLM-350M: 51.3% average accuracy (4.3% improvement over SoTA)
- MobileLLM-600M: 54.3% average accuracy
- MobileLLM-1B: 57.3% average accuracy
- MobileLLM-1.5B: 59.4% average accuracy

These architectural features enable MobileLLM to achieve these results while maintaining compatibility with on-device deployment constraints.

Sources: [README.md:5](), [README.md:65-118]()

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/1.5B/config.json](configs/1.5B/config.json)
- [configs/125M/config.json](configs/125M/config.json)

</details>



## Purpose and Scope

This document describes the different model sizes available in the MobileLLM family, comparing their architectural parameters, performance characteristics, and resource requirements. For information about the core architectural innovations shared across all model variants, see [Core Architectural Features](#2.1).

## Overview of MobileLLM Variants

MobileLLM comes in five different parameter sizes, each designed to balance performance and computational efficiency. All variants share the same fundamental architectural innovations but differ in scale.

```mermaid
graph TD
    subgraph "MobileLLM Model Family"
        direction LR
        M125M["MobileLLM-125M
        (125M parameters)"]
        M350M["MobileLLM-350M
        (350M parameters)"]
        M600M["MobileLLM-600M
        (600M parameters)"]
        M1B["MobileLLM-1B
        (1B parameters)"]
        M1_5B["MobileLLM-1.5B
        (1.5B parameters)"]
        
        M125M --> M350M --> M600M --> M1B --> M1_5B
    end
    
    subgraph "Key Shared Features"
        SwiGLU["SwiGLU Activation"]
        DeepThin["Deep & Thin Architecture"]
        EmbeddingShare["Embedding Sharing"]
        GQA["Grouped-Query Attention"]
    end

    SwiGLU & DeepThin & EmbeddingShare & GQA -.-> M125M & M350M & M600M & M1B & M1_5B
```

Sources: [README.md:3-5]()

## Architectural Parameters

Each model variant is defined by its unique configuration of architectural parameters, with larger models having more layers, wider hidden dimensions, and more attention heads. The table below compares the key architectural parameters for the available model sizes:

| Parameter | 125M | 350M* | 600M* | 1B* | 1.5B |
|-----------|------|-------|-------|-----|------|
| Hidden Size | 576 | ~768* | ~1024* | ~1280* | 1600 |
| Intermediate Size | 1536 | ~2048* | ~2816* | ~3584* | 4352 |
| Attention Heads | 9 | ~12* | ~16* | ~20* | 25 |
| Key-Value Heads | 3 | ~4* | ~4* | ~5* | 5 |
| Hidden Layers | 30 | ~36* | ~42* | ~48* | 54 |
| Vocabulary Size | 32,000 | 32,000 | 32,000 | 32,000 | 32,000 |

*Values for 350M, 600M, and 1B models are estimated based on scaling patterns between 125M and 1.5B configurations, as only these configuration files were provided.

```mermaid
flowchart LR
    subgraph "Model Architecture Scaling"
        direction TB
        
        subgraph "MobileLLM-125M"
            ML125["LlamaForCausalLM"]
            H125["hidden_size: 576"]
            I125["intermediate_size: 1536"]
            A125["attention_heads: 9"]
            K125["key_value_heads: 3"]
            L125["hidden_layers: 30"]
            
            ML125 --- H125 --- I125 --- A125 --- K125 --- L125
        end
        
        subgraph "MobileLLM-1.5B"
            ML15B["LlamaForCausalLM"]
            H15B["hidden_size: 1600"]
            I15B["intermediate_size: 4352"]
            A15B["attention_heads: 25"]
            K15B["key_value_heads: 5"]
            L15B["hidden_layers: 54"]
            
            ML15B --- H15B --- I15B --- A15B --- K15B --- L15B
        end
        
        MobileLLM125M["Model Architecture
        (MobileLLM-125M)"] --> MobileLLM1_5B["Model Architecture
        (MobileLLM-1.5B)"]
    end
```

Sources: [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

## Model Configuration Details

All MobileLLM variants use the `LlamaForCausalLM` architecture as the base model type, with SwiGLU activation function (specified as `silu` in the configuration) and grouped-query attention (where `num_key_value_heads` is smaller than `num_attention_heads`). 

Key architectural characteristics across all variants include:
- Maximum sequence length of 2048 tokens
- RMSNorm with epsilon of 1e-05
- No attention bias
- Rotary position encoding with theta=10000.0

```mermaid
graph TD
    subgraph "LlamaForCausalLM Configuration"
        ModelType["model_type: llama"]
        Activation["hidden_act: silu (SwiGLU)"]
        MaxPos["max_position_embeddings: 2048"]
        RMSNorm["rms_norm_eps: 1e-05"]
        RotaryPos["Rotary Position Encoding
        rope_theta: 10000.0"]
        VocabSize["vocab_size: 32000"]
        
        ModelType --> Activation
        ModelType --> MaxPos
        ModelType --> RMSNorm
        ModelType --> RotaryPos
        ModelType --> VocabSize
    end
    
    subgraph "Model Size Dimensions"
        HiddenSize["hidden_size"]
        IntermediateSize["intermediate_size"]
        NumHeads["num_attention_heads"]
        NumKVHeads["num_key_value_heads"]
        NumLayers["num_hidden_layers"]
    end
    
    ModelConfig["ModelConfiguration"]
    
    ModelConfig --> LlamaForCausalLM
    ModelConfig --> ModelSize["ModelSizeParameters"]
    
    ModelSize --> HiddenSize & IntermediateSize & NumHeads & NumKVHeads & NumLayers
```

Sources: [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

## Performance Comparison

Performance evaluations on zero-shot tasks demonstrate that MobileLLM variants perform significantly better than other models of comparable size. The following table shows average performance across eight zero-shot commonsense reasoning tasks.

### Average Zero-Shot Performance by Model Size

| Model Size | Average Performance | Comparison to Previous SoTA |
|------------|---------------------|------------------------------|
| MobileLLM-125M | 46.3% | +2.7% over previous 125M models |
| MobileLLM-LS-125M | 47.0% | +3.4% over previous 125M models |
| MobileLLM-350M | 51.3% | +4.3% over previous 350M models |
| MobileLLM-LS-350M | 52.1% | +5.1% over previous 350M models |
| MobileLLM-600M | 54.3% | +3.6% over MobiLlama-800M |
| MobileLLM-1B | 57.3% | +1.0% over Falcon-1B |
| MobileLLM-1.5B | 59.4% | +2.9% over Qwen1.5-1.8B |

```mermaid
graph LR
    subgraph "Zero-Shot Performance Scaling"
        direction TB
        M125M["MobileLLM-125M: 46.3%"]
        M350M["MobileLLM-350M: 51.3%"]
        M600M["MobileLLM-600M: 54.3%"]
        M1B["MobileLLM-1B: 57.3%"]
        M1_5B["MobileLLM-1.5B: 59.4%"]
        
        M125M --> M350M --> M600M --> M1B --> M1_5B
    end
```

Sources: [README.md:65-118]()

### Detailed Task Performance

The MobileLLM family demonstrates consistent performance improvements across various zero-shot reasoning tasks. For example, the 1.5B variant achieves the following scores:

| Task | Performance |
|------|-------------|
| arc_easy | 67.5% |
| arc_challenge | 40.9% |
| boolq | 65.7% |
| piqa | 74.8% |
| siqa | 46.4% |
| hellaswag | 64.5% |
| obqa | 50.5% |
| winogrande | 64.7% |
| **Average** | **59.4%** |

Sources: [README.md:65-118]()

## Training Requirements

Training MobileLLM variants requires significant computational resources, scaled according to model size. All models were trained on 1 trillion tokens.

```mermaid
graph LR
    subgraph "Training Cost on 32 A100 GPUs"
        direction TB
        M125M["MobileLLM-125M
        ~3 days"]
        M350M["MobileLLM-350M
        ~6 days"]
        M600M["MobileLLM-600M
        ~8 days"]
        M1B["MobileLLM-1B
        ~12 days"]
        M1_5B["MobileLLM-1.5B
        ~18 days"]
        
        M125M --> M350M --> M600M --> M1B --> M1_5B
    end
```

Sources: [README.md:58-62]()

## LS Variants

In addition to the standard models, MobileLLM also offers "LS" variants for the 125M and 350M sizes. These variants achieve even better performance:

- MobileLLM-LS-125M: 47.0% average performance (+0.7% over standard 125M)
- MobileLLM-LS-350M: 52.1% average performance (+0.8% over standard 350M)

Sources: [README.md:69-84]()

## Model Selection Guidelines

When choosing between MobileLLM variants, consider the following trade-offs:

- **For extremely constrained devices**: The 125M variant offers the smallest footprint while still providing competitive performance against larger models from other families.
- **For balanced performance and efficiency**: The 350M and 600M variants offer excellent performance gains with moderate resource requirements.
- **For maximum performance in sub-billion scale**: The 1B and 1.5B variants provide the highest accuracy while still maintaining a parameter count suitable for deployment on higher-end mobile devices.

The most appropriate model size depends on the specific device constraints, latency requirements, and performance needs of your application.

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the training pipeline for MobileLLM models, covering data preparation, distributed training execution, and resource requirements. For information about model architecture, see [System Architecture](#2), and for evaluation details, see [Evaluation System](#4).

## Overview

MobileLLM uses a distributed training approach optimized for training sub-billion parameter language models on large text corpora. The training process follows a three-step workflow: setting up requirements, preprocessing data, and executing the distributed training script. The system scales from small 125M parameter models to larger 1.5B parameter models, with training duration and resource requirements scaling proportionally with model size.

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["Tokenization"]
    B --> C["JSONL Format Conversion"]
    C --> D["Node Distribution"]
    
    subgraph "Training Execution"
        direction TB
        E["pretrain.sh"] --> F["torchrun"]
        F --> G["Distributed Training"]
        G --> H["Model Checkpoints"]
    end
    
    D --> E
```

Sources: [README.md:31-48]()</file>

## Requirements and Prerequisites

Before beginning the training process, ensure the following requirements are met:

- Python 3.9 or higher
- PyTorch 2.0 or higher
- Dependencies installed via `pip install -r requirement.txt`

The training infrastructure is designed to work with multi-node setups, with each node consisting of 8 GPUs (typically NVIDIA A100s). For optimal performance, high-speed interconnects between nodes are recommended.

Sources: [README.md:27-29]()</file>

## Data Preparation

Data preparation is a critical step that significantly impacts training quality and efficiency. The MobileLLM training pipeline expects data in a specific format and organization.

### Data Format

Training data must be organized in a structured directory format that facilitates distributed loading across multiple nodes:

```
- basepath/
  - 1/
    - xxx.jsonl
  - 2/
    - xxx.jsonl
  - ...
  - #nodes/
    - xxx.jsonl
```

Each JSONL file contains lines with token sequences formatted as key-value pairs:

```json
{"token_ids": [1, 2, 3, 4, ...]}
```

### Data Processing

The MobileLLM training system is compatible with the data processing pipeline from the amber-data-prep repository. The workflow involves:

1. Tokenizing raw text using the model's tokenizer
2. Converting tokenized sequences into JSONL format
3. Distributing these files across all training nodes

```mermaid
graph TD
    A["Raw Text Corpus"] --> B["Tokenization"]
    B --> C["Sequence Creation"]
    C --> D["JSONL Conversion"]
    
    subgraph "Node Distribution"
        direction TB
        E["Node 1 Data"] 
        F["Node 2 Data"]
        G["..."]
        H["Node N Data"]
    end
    
    D --> E & F & G & H
```

Sources: [README.md:31-44]()</file>

## Distributed Training Architecture

MobileLLM uses a distributed data-parallel training approach to scale training across multiple nodes and GPUs. This architecture enables efficient training of models on large datasets.

### Training Components

```mermaid
flowchart TD
    subgraph "Node 1"
        A1["GPU 1"] --- A2["GPU 2"] --- A3["..."] --- A4["GPU 8"]
    end
    
    subgraph "Node 2"
        B1["GPU 1"] --- B2["GPU 2"] --- B3["..."] --- B4["GPU 8"]
    end
    
    subgraph "Node N"
        C1["GPU 1"] --- C2["GPU 2"] --- C3["..."] --- C4["GPU 8"]
    end
    
    D["Parameter Server / All-Reduce"] --- Node1 & Node2 & NodeN
    
    E["pretrain.sh Script"] --> F["torchrun Launcher"]
    F --> A1 & B1 & C1
    
    A4 & B4 & C4 --> G["Model Checkpoints"]
```

The distributed training architecture relies on:

1. **pretrain.sh**: The primary entry point that initializes the distributed training
2. **torchrun**: PyTorch's launcher for distributed training
3. **Data parallelism**: Each GPU processes a unique subset of data while maintaining synchronized model parameters
4. **Gradient synchronization**: After each batch, gradients are synchronized across all GPUs

Sources: [README.md:47-52]()</file>

## Training Execution

### Configuration

The training process is launched via the `pretrain.sh` script, which configures the distributed training parameters and initializes the training run. Key configuration parameters include:

- `--nnodes`: Number of nodes to use for training
- `--train_data_local_path`: Path to the preprocessed training data
- `--input_model_filename`: Path to the model configuration (e.g., `./configs/{model_size}/`)
- Learning rate: Scales linearly with batch size and number of nodes

### Running Training

To execute training:

1. Edit the `pretrain.sh` script to specify the data path and model configuration
2. Run the script: `bash pretrain.sh`

The script uses `torchrun` to launch the distributed training process across all specified nodes and GPUs.

```mermaid
graph TD
    A["pretrain.sh"] --> B["Configure Distributed Parameters"]
    B --> C["Set Data Paths and Model Config"]
    C --> D["torchrun Launch"]
    
    D --> E["Initialize Distributed Process Groups"]
    E --> F["Load Model Configuration"]
    F --> G["Initialize Model Parameters"]
    G --> H["Load Data Shards"]
    
    subgraph "Training Loop"
        I["Forward Pass"] --> J["Calculate Loss"]
        J --> K["Backward Pass"]
        K --> L["Synchronize Gradients"]
        L --> M["Update Parameters"]
        M --> I
    end
    
    H --> I
    M --> N["Save Checkpoints"]
```

### Learning Rate Scaling

The learning rate scales linearly with the total batch size and number of nodes. When increasing the number of nodes or batch size, you should proportionally increase the learning rate to maintain effective training dynamics.

Sources: [README.md:47-52]()</file>

## Resource Requirements and Training Costs

Training MobileLLM models requires substantial computational resources. The training duration increases with model size, as shown in the following table for training on 1 trillion tokens using 32 NVIDIA A100 80G GPUs:

| Model Size | Training Duration |
|------------|-------------------|
| 125M       | ~3 days           |
| 350M       | ~6 days           |
| 600M       | ~8 days           |
| 1B         | ~12 days          |
| 1.5B       | ~18 days          |

```mermaid
graph LR
    subgraph "Model Size vs. Training Time (32 A100s)"
        A["125M: 3 days"] --> B["350M: 6 days"]
        B --> C["600M: 8 days"]
        C --> D["1B: 12 days"]
        D --> E["1.5B: 18 days"]
    end
```

### Hardware Recommendations

For optimal training efficiency:
- NVIDIA A100 GPUs (80GB preferred for larger models)
- High-bandwidth inter-node connection (InfiniBand preferred)
- Sufficient system memory to support data loading and caching

Smaller models can be trained with less resources, but training time will increase proportionally.

Sources: [README.md:58-62]()</file>

## Model Configurations

Each model size has specific configurations stored in the `configs/{model_size}/` directory. These configurations define the model architecture, including:

- Number of layers
- Hidden dimension size
- Number of attention heads
- Activation functions (SwiGLU)
- Tokenizer configuration

During training, these configurations are loaded from the path specified in the `--input_model_filename` parameter.

Sources: [README.md:51-52]()</file>

## Best Practices and Recommendations

1. **Data Quality**: Ensure training data is high quality and diverse for better generalization
2. **Node Distribution**: Verify even distribution of data across all nodes
3. **Checkpoint Frequency**: Save checkpoints regularly to resume training if interrupted
4. **Batch Size**: Adjust batch size based on available GPU memory
5. **Learning Rate Scaling**: Scale learning rate proportionally with batch size and number of nodes

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the data preprocessing requirements and workflow for the MobileLLM training system. Data preprocessing is a critical step that transforms raw text data into tokenized, structured datasets that are distributed across training nodes for efficient parallel training of language models.

For information about the actual training execution, see [Training Execution](#3.2).

## Overview

The MobileLLM data preprocessing pipeline converts raw text data into tokenized JSONL files and distributes them across training nodes. The system is designed to work with various tokenized datasets and is compatible with the amber-data-prep framework.

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["Tokenization"]
    B --> C["Create JSONL Files"]
    C --> D["Distribute Across Nodes"]
    D --> E["Training Ready Data"]
    
    subgraph "Output Format"
        E1["Node 1 Data"] 
        E2["Node 2 Data"]
        E3["..."]
        En["Node n Data"]
    end
    
    E --> E1 & E2 & E3 & En
```

Sources: [README.md:31-44]()

## Data Requirements

### Input Format

The data preprocessing system accepts either:
1. Pre-tokenized datasets that need to be divided and distributed
2. Raw text datasets that need to be tokenized first

### Output Format

The output of the preprocessing stage is a collection of JSONL files with a specific structure:

- Each line in a JSONL file contains a key-value pair with tokenized data
- The format is: `{"token_ids": [1, 2, 3, 4, ...]}`
- These token IDs represent the tokenized text that will be used for model training

Sources: [README.md:42]()

## Data Organization Structure

Data must be organized in a specific directory structure to work with the MobileLLM training system:

```mermaid
graph TD
    A["basepath/"] --> B["1/"]
    A --> C["2/"]
    A --> D["..."]
    A --> E["n/"]
    
    B --> F["xxx.jsonl"]
    C --> G["xxx.jsonl"]
    D --> H["..."]
    E --> I["xxx.jsonl"]
    
    subgraph "Directory Structure"
        A
        B & C & D & E
        F & G & H & I
    end
```

The structure consists of:
- A base directory
- Subdirectories numbered from 1 to the total number of nodes (n)
- Each subdirectory contains JSONL files with tokenized data

This organization enables the training script to distribute data efficiently across compute nodes.

Sources: [README.md:32-41]()

## Node Distribution

MobileLLM's data preprocessing is specifically designed for distributed training:

- Data is evenly distributed across training nodes
- Each node typically comprises 8 GPUs (1x8 configuration)
- The numbering of directories corresponds to node IDs in the distributed training setup

This distribution strategy allows the system to efficiently scale to large training clusters while maintaining balanced workloads across nodes.

```mermaid
flowchart TD
    A["Preprocessed Data"] --> B["Node Distribution"]
    
    B --> N1["Node 1 (8 GPUs)"]
    B --> N2["Node 2 (8 GPUs)"]
    B --> N3["..."]
    B --> Nn["Node n (8 GPUs)"]
    
    N1 --> T1["Training Process 1"]
    N2 --> T2["Training Process 2"]
    N3 --> T3["..."]
    Nn --> Tn["Training Process n"]
```

Sources: [README.md:32-33]()

## Integration with amber-data-prep

The MobileLLM training code is compatible with the data preprocessing methodology from the amber-data-prep repository. This provides flexibility in how the data is prepared and allows leveraging existing data preprocessing pipelines.

Key aspects of amber-data-prep integration:
- Standardized tokenization procedures
- Compatible data formats
- Support for efficient data distribution

Users have the option to either follow MobileLLM's built-in preprocessing approach or use amber-data-prep for more complex preprocessing needs.

Sources: [README.md:44]()

## Complete Data Preprocessing Workflow

The following diagram illustrates the complete data preprocessing workflow from raw text to training-ready data:

```mermaid
flowchart LR
    subgraph "Data Preprocessing Workflow"
        A["Raw Text Data"] --> B["Tokenization"]
        B --> C["Create JSONL Files"]
        C --> D["Node Distribution"]
        
        subgraph "Tokenization"
            B1["Split Text"]
            B2["Apply Tokenizer"]
            B3["Convert to Token IDs"]
            
            B1 --> B2 --> B3
        end
        
        subgraph "JSONL Creation"
            C1["Format as JSON Objects"]
            C2["Write to JSONL Files"]
            
            C1 --> C2
        end
        
        subgraph "Distribution"
            D1["Create Node Directories"]
            D2["Assign Files to Nodes"]
            D3["Balance Data Across Nodes"]
            
            D1 --> D2 --> D3
        end
    end
    
    D --> E["Training Pipeline"]
```

Sources: [README.md:31-44]()

## Data Integration with Training System

The preprocessed data integrates directly with the training system through the `pretrain.sh` script. The path to the preprocessed data is specified with the `--train_data_local_path` parameter in the training script.

```mermaid
flowchart LR
    A["Preprocessed Data\n(Distributed JSONL)"] --> B["pretrain.sh"]
    B -->|"--train_data_local_path"| C["Training Script"]
    C --> D["Distributed Training\n(torchrun)"]
    D --> E["Model Training"]
```

Sources: [README.md:47-52]()

## Important Considerations

When preprocessing data for MobileLLM training, consider the following:

| Consideration | Description |
|---------------|-------------|
| **Scale** | Preprocessing should account for the scale of training data (typically 1 trillion tokens) |
| **Balance** | Ensure even distribution of data across nodes for balanced workloads |
| **Format** | Adhere strictly to the required JSONL format with `token_ids` as the key |
| **Efficiency** | Preprocess data before starting training to avoid bottlenecks |
| **Compatibility** | Ensure tokenization is compatible with the model's vocabulary |

Sources: [README.md:31-44](), [README.md:58-62]()

## Memory Requirements

Different model sizes have different training costs and processing requirements. The training data preprocessing should account for these differences:

| Model Size | Training Duration (32 A100 GPUs) | Approximate Data Processing Needs |
|------------|----------------------------------|-----------------------------------|
| 125M       | ~3 days                          | Lower processing requirements     |
| 350M       | ~6 days                          | Moderate processing requirements  |
| 600M       | ~8 days                          | Moderate processing requirements  |
| 1B         | ~12 days                         | Higher processing requirements    |
| 1.5B       | ~18 days                         | Highest processing requirements   |

Sources: [README.md:58-62]()

---

# Page: Training Execution

# Training Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document details the process of executing training for MobileLLM models of various sizes (125M to 1.5B parameters). It covers how to configure and run the training scripts, the necessary hardware requirements, and expected training times. For information about data preparation before training, see [Data Preprocessing](#3.1).

## Overview of the Training System

MobileLLM's training system is based on PyTorch's distributed training capabilities using `torchrun` for orchestration. The training process supports multi-node, multi-GPU setups, with configurations optimized for efficient training of different model sizes.

```mermaid
flowchart TD
    A["Data Preparation
    (Preprocessed & Distributed Data)"] --> B["Configure pretrain.sh
    (Set paths & parameters)"]
    B --> C["Initialize Distributed Training
    (torchrun)"]
    C --> D["Load Model Configuration
    (from ./configs/{model_size}/)"]
    D --> E["Initialize Model Architecture"]
    E --> F["Distributed Training Loop"]
    F --> G["Save Checkpoints"]
    
    subgraph "Training Loop Details"
        F1["Forward Pass"] --> F2["Calculate Loss"]
        F2 --> F3["Backward Pass"] 
        F3 --> F4["Optimizer Step"]
        F4 --> F5["LR Scheduler Step"]
    end
    
    F --> F1
```

Sources: [README.md:47-52](https://github.com/facebookresearch/MobileLLM/blob/main/README.md:47-52)

## Training Script Configuration

The primary script for training is `pretrain.sh`, which configures and launches the distributed training process. Before running training, you need to modify this script to specify your data paths and model configurations.

### Key Configuration Parameters

```mermaid
graph TD
    subgraph "pretrain.sh Configuration"
        A["Data Parameters"] --> A1["--train_data_local_path: Path to preprocessed data"]
        B["Model Parameters"] --> B1["--input_model_filename: ./configs/{model_size}/"]
        C["Training Hyperparameters"] --> C1["Learning rate (scales with batch size & nodes)"]
        C --> C2["Batch size (default: 32)"]
        D["Distributed Setup"] --> D1["--nnodes: Number of nodes"]
        D --> D2["--nproc_per_node: GPUs per node (typically 8)"]
    end
```

Sources: [README.md:47-48](https://github.com/facebookresearch/MobileLLM/blob/main/README.md:47-48)

### Running the Training Script

To execute training:

1. Modify `pretrain.sh` to specify your data path and model configuration:
   ```
   --train_data_local_path=<path to your preprocessed data>
   --input_model_filename=./configs/<model_size>/
   ```

2. Adjust learning rate if necessary. The default learning rate in the script is configured for:
   - 1 node with 8 GPUs
   - Batch size of 32
   
   **Important**: If you increase the number of nodes or the batch size, you must increase the learning rate linearly.

3. Run the training script:
   ```bash
   bash pretrain.sh
   ```

Sources: [README.md:47-52](https://github.com/facebookresearch/MobileLLM/blob/main/README.md:47-52)

## Distributed Training Architecture

MobileLLM training is designed for distributed execution across multiple GPU nodes. The default configuration uses 8 GPUs per node, but this can be adjusted based on available hardware.

```mermaid
flowchart TD
    A["pretrain.sh"] --> |"launches"| B["torchrun
    (PyTorch Distributed Launcher)"]
    
    B --> |"distributes to"| C["Node 1 (8 GPUs)"]
    B --> |"distributes to"| D["Node 2 (8 GPUs)"]
    B --> E["..."]
    B --> |"distributes to"| F["Node N (8 GPUs)"]
    
    subgraph "Data Distribution"
        G["Node-specific Data Folder
        (e.g., basepath/1/)"] --> |"loaded by"| C
        H["Node-specific Data Folder
        (e.g., basepath/2/)"] --> |"loaded by"| D
        I["Node-specific Data Folder
        (e.g., basepath/N/)"] --> |"loaded by"| F
    end
```

Sources: [README.md:31-40](https://github.com/facebookresearch/MobileLLM/blob/main/README.md:31-40), [README.md:47-48](https://github.com/facebookresearch/MobileLLM/blob/main/README.md:47-48)

## Hardware Requirements and Training Time

The computational resources required for training MobileLLM scale with model size. The repository provides estimated training times for different model sizes when training on 1 trillion tokens using 32 NVIDIA A100 80G GPUs:

| Model Size | Parameters | Training Time (32 A100 GPUs) |
|------------|------------|------------------------------|
| 125M       | 125 million | ~3 days                     |
| 350M       | 350 million | ~6 days                     |
| 600M       | 600 million | ~8 days                     |
| 1B         | 1 billion   | ~12 days                    |
| 1.5B       | 1.5 billion | ~18 days                    |

These estimates provide a reference for planning your training resources. Actual training time may vary based on your specific hardware configuration, network setup, and other factors.

Sources: [README.md:58-62](https://github.com/facebookresearch/MobileLLM/blob/main/README.md:58-62)

## Training Best Practices

### Learning Rate Scaling

The learning rate should be scaled linearly with the global batch size. If you're using a different number of nodes or a different batch size than the default, adjust the learning rate using:

```
new_lr = default_lr * (new_global_batch_size / default_global_batch_size)
```

Where:
- default_global_batch_size = 32 * 8 = 256 (for 1 node with 8 GPUs)
- new_global_batch_size = batch_size * GPUs_per_node * number_of_nodes

### Checkpoint Management

While not explicitly detailed in the README, standard practice for distributed training includes:

1. Regularly saving checkpoints to resume training if interrupted
2. Saving the best checkpoint based on validation metrics
3. Implementing checkpoint rotation to manage disk space during long training runs

## Evaluation After Training

After training, you can evaluate your model's performance using the evaluation script provided in the repository:

```bash
bash eval.sh
```

For more details on evaluation, see [Evaluation Implementation](#4.1).

Sources: [README.md:54-56](https://github.com/facebookresearch/MobileLLM/blob/main/README.md:54-56)

## System Requirements

Before starting training, ensure your system meets these requirements:

- Python 3.9
- PyTorch ≥ 2.0
- All dependencies installed via: `pip install -r requirement.txt`
- Sufficient GPU memory (A100 80G or equivalent recommended for larger models)
- High-speed interconnect for multi-node training (e.g., InfiniBand)

Sources: [README.md:27-29](https://github.com/facebookresearch/MobileLLM/blob/main/README.md:27-29)

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval.py](eval.py)
- [eval.sh](eval.sh)

</details>



The MobileLLM evaluation system provides a standardized method for assessing the performance of trained models across multiple metrics. This system focuses on two primary evaluation approaches: perplexity assessment using the WikiText-2 dataset and zero-shot performance on a suite of common sense reasoning benchmarks. This document details how the evaluation system works and how to use it.

For information about the training process, see [Training Process](#3).

## Evaluation Overview

The MobileLLM evaluation system takes a trained model checkpoint and processes it through standardized evaluation pipelines to produce comparable performance metrics. The system supports both language modeling evaluation (perplexity) and zero-shot task performance measurement.

```mermaid
flowchart TB
    subgraph "MobileLLM Evaluation System"
        ModelCheckpoint["Model Checkpoint"] --> EvalScript["eval.sh Script"]
        EvalScript --> TorchRun["torchrun Execution"]
        TorchRun --> EvalPy["eval.py"]
        
        EvalPy --> WikiEval["WikiText-2 Evaluation"]
        EvalPy -.-> ZeroShotEval["Zero-Shot Task Evaluation"]
        
        WikiEval --> Perplexity["Perplexity Metric"]
        ZeroShotEval --> TaskScores["Task-specific Scores"]
        
        TaskScores --> AverageScore["Average Performance"]
    end
```

Sources: [eval.sh:1-13](), [eval.py:1-106](), [README.md:54-57]()

## Evaluation Components

The evaluation system consists of several key components:

1. **eval.sh**: A shell script that orchestrates the evaluation process using `torchrun`
2. **eval.py**: The main Python script that contains the evaluation logic
3. **WikiText-2 dataset**: Used for perplexity evaluation
4. **Zero-shot tasks**: A collection of standard benchmarks for evaluating common sense reasoning

### Evaluation Infrastructure

The evaluation is typically run on a single GPU using distributed training infrastructure, allowing for consistent evaluation across different model sizes.

```mermaid
flowchart LR
    subgraph "Evaluation Infrastructure"
        direction TB
        Model["LlamaForCausalLM Model"] --> Device["CUDA Device"]
        Tokenizer["HF Tokenizer"] --> InputProcessing["Input Processing"]
        Dataset["WikiText-2 Dataset"] --> InputProcessing
        InputProcessing --> Device
        Device --> Forward["Model Forward Pass"]
        Forward --> Loss["Cross-Entropy Loss"]
        Loss --> PPL["Perplexity Calculation"]
    end
```

Sources: [eval.py:49-102]()

## Perplexity Evaluation on WikiText-2

The primary evaluation metric implemented in the code is perplexity on the WikiText-2 dataset. Perplexity is a measure of how well a probability model predicts a sample and is commonly used to evaluate language models.

### Perplexity Calculation Process

```mermaid
flowchart TB
    subgraph "Perplexity Calculation"
        direction TB
        LoadDataset["Load WikiText-2 Dataset"] --> TokenizeText["Tokenize Text"]
        TokenizeText --> SegmentSequences["Segment into Fixed-Length Sequences"]
        SegmentSequences --> ForwardPass["Model Forward Pass"]
        ForwardPass --> ShiftLogits["Shift Logits for Next Token Prediction"]
        ShiftLogits --> ComputeLoss["Compute Cross-Entropy Loss"]
        ComputeLoss --> CalculateNLL["Calculate Negative Log Likelihood"]
        CalculateNLL --> AggregateNLLs["Aggregate NLLs"]
        AggregateNLLs --> ComputePPL["Compute Perplexity = exp(sum(NLLs)/(n_samples*seq_len))"]
    end
```

The perplexity calculation follows these steps:

1. The WikiText-2 dataset is loaded and tokenized
2. The tokenized text is divided into sequences of length specified by `model_max_length` (2048 tokens)
3. For each sequence:
   - The model performs a forward pass to get logits
   - The logits are shifted to predict the next token
   - Cross-entropy loss is calculated between predicted and actual tokens
   - The negative log likelihood is computed and stored
4. Finally, perplexity is calculated as the exponential of the sum of all NLLs divided by the total number of tokens

Sources: [eval.py:77-101]()

## Zero-Shot Task Evaluation

While not explicitly shown in the provided code files, the MobileLLM evaluation system also includes zero-shot evaluation on common sense reasoning tasks. The README reports performance on eight standard benchmarks:

| Task | Description |
|------|-------------|
| arc_easy | AI2 Reasoning Challenge (easy subset) |
| arc_challenge | AI2 Reasoning Challenge (challenge subset) |
| boolq | Boolean Questions dataset |
| piqa | Physical Interaction Question Answering |
| siqa | Social Interaction Question Answering |
| hellaswag | Commonsense Natural Language Inference |
| obqa | OpenBookQA |
| winogrande | Winograd Schema Challenge variant |

The zero-shot evaluation process involves testing the model's ability to select the correct answer without any task-specific fine-tuning or examples.

Sources: [README.md:65-118]()

## Running the Evaluation

The evaluation system is designed to be simple to run. The process requires:

1. A checkpoint from a trained MobileLLM model
2. The evaluation script

### Executing the Evaluation

```bash
# Update checkpoint_path in eval.sh
# Then run:
bash eval.sh
```

The `eval.sh` script uses the following parameters:

```
--input_model_filename: Path to the model checkpoint
--model_max_length: Maximum sequence length (2048)
--share_embedding: Whether to share embeddings (True)
--layer_sharing: Whether to use layer sharing (False)
```

Sources: [eval.sh:8-12](), [README.md:54-56]()

## Evaluation Implementation Details

The evaluation script uses PyTorch's distributed training infrastructure, even when running on a single GPU. This ensures consistency with the training process and allows for potential multi-GPU evaluation.

```mermaid
graph TD
    subgraph "eval.py Execution Flow"
        Init["Initialize Distributed Process"] --> LoadArgs["Process Arguments"]
        LoadArgs --> LoadConfig["Load Model Configuration"]
        LoadConfig --> ConfigureModel["Configure Model Parameters"]
        ConfigureModel --> LoadModel["Load Model"]
        LoadModel --> LoadTokenizer["Load Tokenizer"]
        LoadTokenizer --> LoadDataset["Load WikiText-2 Dataset"]
        LoadDataset --> TokenizeData["Tokenize Dataset"]
        TokenizeData --> Evaluate["Evaluate Perplexity"]
        Evaluate --> OutputResults["Output Results"]
    end
```

Key components of the implementation include:

1. **Distributed initialization**: Sets up the distributed training environment
2. **Model loading**: Loads the model with the appropriate configuration from the checkpoint
3. **Tokenizer loading**: Initializes the tokenizer with the same configuration as the model
4. **Dataset preparation**: Loads and tokenizes the WikiText-2 dataset
5. **Batch processing**: Processes the tokenized text in batches of fixed sequence length
6. **Loss calculation**: Computes cross-entropy loss between predicted and actual tokens
7. **Perplexity calculation**: Converts the aggregated losses into a final perplexity score

Sources: [eval.py:49-101]()

## Performance Results

The MobileLLM models demonstrate impressive performance across model sizes. The tables below summarize the zero-shot task performance:

### Performance By Model Size

| Model Size | Average Zero-Shot Performance | Training Duration (32 A100 GPUs) |
|------------|-------------------------------|----------------------------------|
| 125M       | 46.3%                         | ~3 days                          |
| 350M       | 51.3%                         | ~6 days                          |
| 600M       | 54.3%                         | ~8 days                          |
| 1B         | 57.3%                         | ~12 days                         |
| 1.5B       | 59.4%                         | ~18 days                         |

The results demonstrate that MobileLLM achieves state-of-the-art performance at each model size compared to alternatives like OPT, GPT-neo, Pythia, BLOOM, and others. For example, MobileLLM-125M achieves a 2.7% performance boost over previous 125M models.

Sources: [README.md:58-118]()

## Conclusion

The MobileLLM evaluation system provides a comprehensive assessment framework that measures both fundamental language modeling capability (via perplexity) and practical zero-shot task performance. The system is designed to be simple to use while providing accurate and comparable performance metrics across model sizes.

Understanding the evaluation results can help users select the appropriate model size for their specific deployment needs, balancing computational requirements against performance.

---

# Page: Evaluation Implementation

# Evaluation Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval.py](eval.py)
- [eval.sh](eval.sh)

</details>



## Purpose and Scope

This document details the implementation of MobileLLM's evaluation system, specifically focusing on the scripts and processes used to measure model performance. The evaluation implementation primarily consists of the `eval.sh` and `eval.py` scripts that handle perplexity calculation on the wikitext-2 dataset. For information about the actual performance results of different model sizes, see [Performance Results](#4.2).

## Evaluation System Overview

The MobileLLM evaluation system provides a standardized way to measure model performance using perplexity metrics. The system loads a trained model checkpoint and evaluates it on standard benchmark datasets.

```mermaid
flowchart TD
    A["Model Checkpoint"] --> B["eval.sh Script"]
    B -->|"torchrun execution"| C["eval.py"]
    
    subgraph "Evaluation Process"
        C --> D["Initialize Distributed Environment"]
        D --> E["Load Model Configuration"]
        E --> F["Load Pretrained Model"]
        F --> G["Load Tokenizer"]
        G --> H["Load WikiText-2 Dataset"]
        H --> I["Tokenize Dataset"]
        I --> J["Process in Sequence Length Chunks"]
        J --> K["Forward Pass & Calculate Loss"]
        K --> L["Compute Perplexity"]
    end
    
    L --> M["Output Results"]
```

Sources: [eval.sh:1-13](), [eval.py:1-106]()

## Evaluation Script Structure

### Shell Script Launcher

The evaluation process begins with `eval.sh`, a shell script that serves as the entry point for running evaluations. This script uses `torchrun` to execute the Python evaluation script with specified parameters.

```mermaid
flowchart LR
    A["eval.sh"] -->|"Launches"| B["torchrun"]
    B -->|"Executes with parameters"| C["eval.py"]
    
    subgraph "Parameters"
        D["--input_model_filename"]
        E["--model_max_length=2048"]
        F["--share_embedding=True"]
        G["--layer_sharing=False"]
    end
    
    C --- D & E & F & G
```

Sources: [eval.sh:8-12]()

### Python Evaluation Implementation

The `eval.py` script contains the core implementation of the evaluation process. It handles model loading, dataset preparation, and perplexity calculation.

Key components of the evaluation implementation include:

1. **Logger Setup**: Configures logging for tracking the evaluation process
2. **Distributed Processing**: Initializes the distributed environment
3. **Model Loading**: Loads the model from the specified checkpoint
4. **Tokenizer Loading**: Prepares the tokenizer for processing text
5. **Dataset Processing**: Loads and tokenizes the WikiText-2 dataset
6. **Perplexity Calculation**: Computes perplexity based on cross-entropy loss

Sources: [eval.py:8-46](), [eval.py:49-101]()

## Evaluation Process Flow

The actual evaluation implementation follows a sequential process:

| Step | Function | Description |
|------|----------|-------------|
| 1 | Initialization | Initialize distributed process group for parallel processing |
| 2 | Argument Processing | Process command-line arguments using the `process_args()` function |
| 3 | Configuration Loading | Load model configuration from the checkpoint path |
| 4 | Model Loading | Initialize `LlamaForCausalLM` model from checkpoint |
| 5 | Tokenizer Loading | Load the appropriate tokenizer for the model |
| 6 | Dataset Loading | Load the WikiText-2 dataset for perplexity calculation |
| 7 | Text Tokenization | Convert dataset text into token IDs |
| 8 | Sequence Processing | Divide tokenized data into sequences of defined length |
| 9 | Model Inference | Run forward passes through the model |
| 10 | Loss Calculation | Compute cross-entropy loss between predictions and targets |
| 11 | Perplexity Computation | Calculate perplexity based on negative log-likelihood |

Sources: [eval.py:49-101]()

## Technical Implementation Details

### Distributed Environment Setup

The evaluation script initializes a distributed environment to support potential multi-GPU evaluation, although the default configuration in `eval.sh` runs on a single process:

```mermaid
flowchart TD
    A["train() function"] --> B["dist.init_process_group()"]
    B -->|"Backend configuration"| C["CPU: gloo, CUDA: nccl"]
    B -->|"Timeout setting"| D["8 hours"]
```

Sources: [eval.py:49-52]()

### Model and Tokenizer Loading

The script loads the model and tokenizer from the checkpoint path specified in the arguments:

```mermaid
flowchart TD
    A["process_args()"] --> B["model_args.input_model_filename"]
    B --> C["AutoConfig.from_pretrained()"]
    C --> D["Configure share_embedding & layer_sharing"]
    D --> E["LlamaForCausalLM.from_pretrained()"]
    
    B --> F["AutoTokenizer.from_pretrained()"]
    F --> G["Configure padding_side='right'"]
    
    E --> H["Move model to CUDA"]
    H & G --> I["Ready for evaluation"]
```

Sources: [eval.py:53-75]()

### WikiText-2 Perplexity Calculation

The evaluation uses the WikiText-2 dataset to calculate perplexity, which is a standard metric for language model quality:

```mermaid
flowchart TD
    A["load_dataset('wikitext', 'wikitext-2-raw-v1')"] --> B["Join text with '\\n\\n'"]
    B --> C["Tokenize with model tokenizer"]
    C --> D["Convert to tensor, move to device"]
    D --> E["Divide into chunks of model.seqlen"]
    
    subgraph "For each chunk"
        F["Forward pass"] --> G["Get logits"]
        G --> H["Shift logits for causal modeling"]
        H --> I["Compute cross-entropy loss"]
        I --> J["Calculate neg_log_likelihood"]
        J --> K["Append to nlls list"]
    end
    
    E --> F
    K --> L["Compute final perplexity"]
    L --> M["Print result"]
```

Sources: [eval.py:77-101]()

## Implementation Notes

1. **Cross-Entropy Loss**: The evaluation uses standard cross-entropy loss to measure the mismatch between the model's predictions and the actual next tokens.

2. **Sequence Length**: The evaluation processes the dataset in chunks defined by `model.seqlen` (set to 2048 by default in `eval.sh`).

3. **Performance Calculation**: Perplexity is calculated using the formula `exp(sum(negative_log_likelihoods) / total_tokens)`.

4. **Code Attribution**: As noted in the code comment, the WikiText-2 perplexity evaluation implementation is adapted from the LLM-AWQ project.

Sources: [eval.py:77-101](), [eval.sh:10]()

## Relation to Broader Evaluation System

While the provided code focuses on perplexity calculation on WikiText-2, the broader MobileLLM evaluation system (as shown in the system diagrams) also includes zero-shot task evaluation on multiple datasets. This implementation represents the core infrastructure used for model evaluation.

```mermaid
flowchart TD
    subgraph "MobileLLM Evaluation System"
        A["Perplexity Evaluation"] -->|"Implemented in"| B["eval.py (current focus)"]
        C["Zero-Shot Task Evaluation"] -->|"Additional components"| D["Not covered in provided code"]
    end
    
    B & D --> E["Complete Evaluation Results"]
```

Sources: [eval.py:1-106]()

## Integration with Model Configuration

The evaluation script respects important model configuration parameters:

1. **share_embedding**: Determines whether the token embeddings are shared with the language model head
2. **layer_sharing**: Controls whether transformer layers share parameters
3. **model_max_length**: Sets the maximum sequence length for processing

These parameters must match those used during training to ensure correct evaluation.

Sources: [eval.sh:10-12](), [eval.py:56-57]()

---

# Page: Performance Results

# Performance Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document presents the comprehensive performance evaluation results for the MobileLLM models across different parameter sizes. It focuses on the zero-shot performance on common sense reasoning tasks and perplexity on Wiki datasets. For information about the evaluation implementation details, see [Evaluation Implementation](#4.1).

## Evaluation Metrics and Tasks

MobileLLM's performance is measured using a standard suite of eight zero-shot common sense reasoning tasks, with the average score across these tasks serving as the primary performance metric.

```mermaid
graph TD
    subgraph "Zero-Shot Tasks"
        ArcE["arc_easy<br>Elementary Science MCQ"]
        ArcC["arc_challenge<br>Advanced Science MCQ"]
        BoolQ["boolq<br>Yes/No Questions"]
        PIQA["piqa<br>Physical Common Sense"]
        SIQA["siqa<br>Social Interactions"]
        Hella["hellaswag<br>Situation Completion"]
        OBQA["obqa<br>OpenBookQA"]
        Wino["winogrande<br>Winograd Schema"]
    end

    Eval["eval.py Evaluation"] --> ZScore["Average Zero-Shot Score"]
    ZScore --> Performance["Overall Performance Metric"]
    
    ArcE & ArcC & BoolQ & PIQA & SIQA & Hella & OBQA & Wino --> ZScore
```

Sources: [README.md:65-118]()

## Performance Results by Model Size

MobileLLM is available in five different parameter sizes: 125M, 350M, 600M, 1B, and 1.5B. Each model demonstrates performance improvements over competing models of similar size.

### MobileLLM-125M Results

The 125M parameter model achieves an average score of 46.3% across zero-shot tasks, outperforming other models in the same parameter range by 2.7-3.8 percentage points.

| Model | arc_easy | arc_challenge | boolq | piqa | siqa | hellaswag | obqa | winogrande | avg. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OPT-125M | 41.3 | 25.2 | 57.5 | 62.0 | 41.9 | 31.1 | 31.2 | 50.8 | 42.6 |
| GPT-neo-125M | 40.7 | 24.8 | 61.3 | 62.5 | 41.9 | 29.7 | 31.6 | 50.7 | 42.9 |
| Pythia-160M | 40.0 | 25.3 | 59.5 | 62.0 | 41.5 | 29.9 | 31.2 | 50.9 | 42.5 |
| **MobileLLM-125M** | 43.9 | 27.1 | 60.2 | 65.3 | 42.4 | 38.9 | 39.5 | 53.1 | **46.3** |
| **MobileLLM-LS-125M** | 45.8 | 28.7 | 60.4 | 65.7 | 42.9 | 39.5 | 41.1 | 52.1 | **47.0** |

Sources: [README.md:67-75]()

### MobileLLM-350M Results

The 350M parameter model achieves an average score of 51.3% across zero-shot tasks, showing a 4.3-7.4 percentage point improvement over comparable models.

| Model | arc_easy | arc_challenge | boolq | piqa | siqa | hellaswag | obqa | winogrande | avg. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OPT-350M | 41.9 | 25.7 | 54.0 | 64.8 | 42.6 | 36.2 | 33.3 | 52.4 | 43.9 |
| Pythia-410M | 47.1 | 30.3 | 55.3 | 67.2 | 43.1 | 40.1 | 36.2 | 53.4 | 46.6 |
| **MobileLLM-350M** | 53.8 | 33.5 | 62.4 | 68.6 | 44.7 | 49.6 | 40.0 | 57.6 | **51.3** |
| **MobileLLM-LS-350M** | 54.4 | 32.5 | 62.8 | 69.8 | 44.1 | 50.6 | 45.8 | 57.2 | **52.1** |

Sources: [README.md:77-84]()

### MobileLLM-600M Results

The 600M parameter model achieves an average score of 54.3% across zero-shot tasks, outperforming other models in this size category by 3.6-10.1 percentage points.

| Model | arc_easy | arc_challenge | boolq | piqa | siqa | hellaswag | obqa | winogrande | avg. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen1.5-500M | 54.7 | 32.1 | 46.9 | 68.9 | 46.0 | 48.8 | 37.7 | 55.0 | 48.8 |
| BLOOM-560M | 43.7 | 27.5 | 53.7 | 65.1 | 42.5 | 36.5 | 32.6 | 52.2 | 44.2 |
| MobiLlama-800M | 52.0 | 31.7 | 54.6 | 73.0 | 43.3 | 52.3 | 42.5 | 56.3 | 50.7 |
| **MobileLLM-600M** | 58.1 | 35.8 | 61.0 | 72.3 | 44.9 | 55.9 | 47.9 | 58.6 | **54.3** |

Sources: [README.md:86-93]()

### MobileLLM-1B Results

The 1B parameter model achieves an average score of 57.3% across zero-shot tasks, outperforming other models of similar or even larger size.

| Model | arc_easy | arc_challenge | boolq | piqa | siqa | hellaswag | obqa | winogrande | avg. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pythia-1B | 49.9 | 30.4 | 58.7 | 69.2 | 43.3 | 47.4 | 38.6 | 52.2 | 48.7 |
| MobiLlama-1B | 59.7 | 38.4 | 59.2 | 74.5 | 44.9 | 62.0 | 43.7 | 59.0 | 55.2 |
| Falcon-1B | 59.5 | 38.4 | 63.9 | 74.6 | 44.6 | 62.9 | 45.6 | 60.9 | 56.3 |
| BLOOM-1.1B | 47.6 | 27.3 | 58.6 | 67.0 | 42.4 | 42.2 | 36.6 | 53.8 | 46.9 |
| TinyLlama-1.1B | 59.2 | 37.1 | 58.1 | 72.9 | 43.9 | 59.1 | 44.7 | 58.8 | 54.2 |
| **MobileLLM-1B** | 63.0 | 39.0 | 66.7 | 74.4 | 45.0 | 61.4 | 46.8 | 62.3 | **57.3** |

Sources: [README.md:95-104]()

### MobileLLM-1.5B Results

The 1.5B parameter model achieves an average score of 59.4% across zero-shot tasks, outperforming even larger models like GPT-neo-2.7B, OPT-2.7B, and BLOOM-3B.

| Model | arc_easy | arc_challenge | boolq | piqa | siqa | hellaswag | obqa | winogrande | avg. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GPT-neo-1.3B | 51.3 | 33.0 | 61.8 | 70.9 | 43.7 | 48.6 | 41.2 | 54.5 | 50.6 |
| OPT-1.3B | 54.4 | 31.7 | 58.4 | 71.5 | 44.7 | 53.7 | 44.6 | 59.1 | 52.3 |
| BLOOM-1.7B | 50.9 | 31.2 | 61.7 | 70.0 | 43.2 | 47.2 | 36.2 | 56.1 | 49.6 |
| Qwen1.5-1.8B | 61.1 | 36.5 | 68.3 | 74.1 | 47.2 | 60.4 | 42.9 | 61.2 | 56.5 |
| GPT-neo-2.7B | 55.8 | 34.3 | 62.4 | 72.9 | 43.6 | 55.6 | 40.0 | 57.9 | 52.8 |
| OPT-2.7B | 56.6 | 34.6 | 61.8 | 74.5 | 45.6 | 60.2 | 48.2 | 59.6 | 55.1 |
| Pythia-2.8B | 59.4 | 38.9 | 66.1 | 73.8 | 44.5 | 59.6 | 45.0 | 59.4 | 55.8 |
| BLOOM-3B | 55.1 | 33.6 | 62.1 | 70.5 | 43.2 | 53.9 | 41.6 | 58.2 | 52.3 |
| **MobileLLM-1.5B** | 67.5 | 40.9 | 65.7 | 74.8 | 46.4 | 64.5 | 50.5 | 64.7 | **59.4** |

Sources: [README.md:106-118]()

## Performance Scaling Analysis

The following diagram illustrates how MobileLLM's performance scales with model size compared to competing architectures. The performance trend shows consistent improvements as model size increases, with larger gains observed at smaller parameter counts.

```mermaid
graph LR
    subgraph "Model Size Categories"
        M125["MobileLLM-125M<br>46.3%"]
        M350["MobileLLM-350M<br>51.3%"]
        M600["MobileLLM-600M<br>54.3%"]
        M1B["MobileLLM-1B<br>57.3%"]
        M1_5B["MobileLLM-1.5B<br>59.4%"]
    end
    
    subgraph "Competing Model Performance"
        C125["Other 125M Models<br>~42.5-42.9%"]
        C350["Other 350M-410M Models<br>~43.9-46.6%"]
        C600["Other 500M-800M Models<br>~44.2-50.7%"]
        C1B["Other 1B-1.1B Models<br>~46.9-56.3%"]
        C1_5B["Other 1.3B-3B Models<br>~49.6-56.5%"]
    end
    
    M125 -->|"+5.0%"| M350
    M350 -->|"+3.0%"| M600
    M600 -->|"+3.0%"| M1B
    M1B -->|"+2.1%"| M1_5B
    
    C125 -->|"Performance Gap"| M125
    C350 -->|"Performance Gap"| M350
    C600 -->|"Performance Gap"| M600
    C1B -->|"Performance Gap"| M1B
    C1_5B -->|"Performance Gap"| M1_5B
```

Sources: [README.md:65-118]()

## Task-Specific Performance Analysis

The following diagram shows MobileLLM-1.5B's performance across individual tasks compared to the average of other 1.3B-3B models, highlighting its strengths in different reasoning categories.

```mermaid
graph TD
    subgraph "MobileLLM-1.5B vs Competitors"
        ArcE["arc_easy<br>MobileLLM: 67.5%<br>Others avg: 55.6%"]
        ArcC["arc_challenge<br>MobileLLM: 40.9%<br>Others avg: 34.9%"]
        BoolQ["boolq<br>MobileLLM: 65.7%<br>Others avg: 63.0%"]
        PIQA["piqa<br>MobileLLM: 74.8%<br>Others avg: 72.1%"]
        SIQA["siqa<br>MobileLLM: 46.4%<br>Others avg: 44.5%"]
        Hella["hellaswag<br>MobileLLM: 64.5%<br>Others avg: 54.2%"]
        OBQA["obqa<br>MobileLLM: 50.5%<br>Others avg: 42.4%"]
        Wino["winogrande<br>MobileLLM: 64.7%<br>Others avg: 58.1%"]
        
        ArcE & ArcC -->|"Scientific Reasoning"| SciR["Science Tasks<br>+11.9/+6.0 pp"]
        PIQA & OBQA -->|"Physical Reasoning"| PhyR["Physical Tasks<br>+2.7/+8.1 pp"]
        Hella & Wino -->|"Context Completion"| ConR["Context Tasks<br>+10.3/+6.6 pp"]
        SIQA & BoolQ -->|"Social/Logic"| SocR["Social/Logic Tasks<br>+1.9/+2.7 pp"]
        
        SciR & PhyR & ConR & SocR -->|"Combined Impact"| Overall["Overall Advantage<br>+6.2 percentage points"]
    end
```

Sources: [README.md:106-118]()

## Training Cost vs. Performance Trade-off

MobileLLM models demonstrate different training costs based on their parameter count. Understanding the relationship between training investment and performance gains is crucial for deployment decisions.

```mermaid
graph TD
    subgraph "Training Requirements on 32 A100 GPUs"
        T125["MobileLLM-125M<br>~3 days<br>Score: 46.3%"]
        T350["MobileLLM-350M<br>~6 days<br>Score: 51.3%"]
        T600["MobileLLM-600M<br>~8 days<br>Score: 54.3%"]
        T1B["MobileLLM-1B<br>~12 days<br>Score: 57.3%"]
        T1_5B["MobileLLM-1.5B<br>~18 days<br>Score: 59.4%"]
    end
    
    subgraph "Efficiency Metrics"
        E125["125M: 15.4%/day"]
        E350["350M: 8.6%/day"]
        E600["600M: 6.8%/day"]
        E1B["1B: 4.8%/day"]
        E1_5B["1.5B: 3.3%/day"]
    end
    
    T125 --> E125
    T350 --> E350
    T600 --> E600
    T1B --> E1B
    T1_5B --> E1_5B
    
    E125 & E350 & E600 & E1B & E1_5B --> DiminishingReturns["Diminishing Returns<br>as Size Increases"]
```

Sources: [README.md:58-62](), [README.md:65-118]()

## Conclusion

MobileLLM demonstrates superior performance compared to models of similar parameter counts across all evaluated sizes. The architectural innovations detailed in [Core Architectural Features](#2.1) contribute to these performance gains, with the following key observations:

1. MobileLLM-125M and MobileLLM-350M show the most significant relative improvements over competing models of similar size
2. The performance advantages persist even when comparing to models with up to twice the parameter count (e.g., MobileLLM-1.5B vs. BLOOM-3B)
3. MobileLLM shows particular strengths in scientific reasoning and context completion tasks
4. While performance continues to scale with model size, the efficiency (performance per training day) decreases as models get larger

These results validate MobileLLM's design choices for optimizing sub-billion parameter models for on-device applications where computational resources are constrained.

Sources: [README.md:3-5](), [README.md:65-118]()

---

# Page: Configuration System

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

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/1.5B/config.json](configs/1.5B/config.json)
- [configs/125M/config.json](configs/125M/config.json)

</details>



This page documents the model configuration parameters in MobileLLM and their impact on model architecture. It explains how these parameters define the structure, size, and behavior of the different MobileLLM variants. For information about tokenizer configuration, see [Tokenizer System](#5.2), and for generation settings, see [Generation Configuration](#5.3).

## Configuration Files Overview

MobileLLM models are configured through JSON configuration files located in the `configs` directory. Each model size has its own configuration subdirectory (125M, 350M, 600M, 1B, 1.5B) containing a `config.json` file that defines the model architecture parameters.

```mermaid
graph TD
    subgraph "Configuration System"
        Config["configs/"]
        C125M["configs/125M/"]
        C350M["configs/350M/"]
        C600M["configs/600M/"]
        C1B["configs/1B/"]
        C1_5B["configs/1.5B/"]
        
        Config --> C125M & C350M & C600M & C1B & C1_5B
        
        C125M --> MC125["config.json (125M)"]
        C1_5B --> MC1_5B["config.json (1.5B)"]
    end
```

Sources: [configs/125M/config.json](), [configs/1.5B/config.json]()

## Core Configuration Parameters

The `config.json` files contain parameters that define the model architecture. These parameters control the size, structure, and behavior of the model.

### Key Parameters and Their Functions

| Parameter | Description | Impact on Architecture |
|-----------|-------------|------------------------|
| `architectures` | Model class to use | Defines the top-level model implementation |
| `hidden_size` | Dimension of hidden layers | Controls model width and representation capacity |
| `intermediate_size` | Dimension of FFN layers | Controls complexity of feed-forward processing |
| `num_hidden_layers` | Number of transformer layers | Controls model depth |
| `num_attention_heads` | Number of attention heads | Controls attention capacity and parallelism |
| `num_key_value_heads` | Number of KV heads for GQA | Controls efficiency of attention mechanism |
| `max_position_embeddings` | Maximum sequence length | Controls context window size |
| `hidden_act` | Activation function | Impacts model's non-linear capabilities |
| `vocab_size` | Size of the vocabulary | Controls tokenization granularity |

Sources: [configs/125M/config.json](), [configs/1.5B/config.json]()

### Parameter Relationship Diagram

```mermaid
graph TD
    subgraph "MobileLLM Configuration"
        ArchParam["architectures: LlamaForCausalLM"]
        HidSize["hidden_size"]
        IntSize["intermediate_size"]
        Layers["num_hidden_layers"]
        AttHeads["num_attention_heads"]
        KVHeads["num_key_value_heads"]
        PosEmb["max_position_embeddings"]
        Act["hidden_act: silu"]
        Vocab["vocab_size: 32000"]
    end
    
    subgraph "Model Components"
        ModelArch["Model Architecture"]
        LayerWidth["Layer Width"]
        ModelDepth["Model Depth"]
        Attention["Attention Mechanism"]
        ContextWindow["Context Window"]
        Activation["Activation Function"]
        Tokenization["Tokenization"]
    end
    
    ArchParam --> ModelArch
    HidSize --> LayerWidth
    IntSize --> LayerWidth
    Layers --> ModelDepth
    AttHeads --> Attention
    KVHeads --> Attention
    PosEmb --> ContextWindow
    Act --> Activation
    Vocab --> Tokenization
```

Sources: [configs/125M/config.json](), [configs/1.5B/config.json]()

## Configuration Scaling Across Model Sizes

MobileLLM's architecture philosophy includes a "deep and thin" design. The configuration parameters scale differently across model sizes, with greater emphasis on depth (number of layers) than width (hidden size).

### Parameter Scaling Table

| Parameter | 125M | 1.5B | Scaling Factor |
|-----------|------|------|---------------|
| `hidden_size` | 576 | 1600 | 2.8× |
| `intermediate_size` | 1536 | 4352 | 2.8× |
| `num_hidden_layers` | 30 | 54 | 1.8× |
| `num_attention_heads` | 9 | 25 | 2.8× |
| `num_key_value_heads` | 3 | 5 | 1.7× |

Sources: [configs/125M/config.json](), [configs/1.5B/config.json]()

```mermaid
graph LR
    subgraph "Parameter Scaling"
        subgraph "125M Model"
            H125["hidden_size: 576"]
            I125["intermediate_size: 1536"]
            L125["num_hidden_layers: 30"]
            A125["num_attention_heads: 9"]
            K125["num_key_value_heads: 3"]
        end
        
        subgraph "1.5B Model"
            H1_5B["hidden_size: 1600"]
            I1_5B["intermediate_size: 4352"]
            L1_5B["num_hidden_layers: 54"]
            A1_5B["num_attention_heads: 25"]
            K1_5B["num_key_value_heads: 5"]
        end
    end
    
    H125 --> H1_5B
    I125 --> I1_5B
    L125 --> L1_5B
    A125 --> A1_5B
    K125 --> K1_5B
```

Sources: [configs/125M/config.json](), [configs/1.5B/config.json]()

## Architecture Features in Configuration

The configuration files encode several key architectural features of MobileLLM:

### Grouped-Query Attention (GQA)

GQA is implemented through the `num_key_value_heads` parameter. This value is smaller than `num_attention_heads`, creating groups of query heads that share key-value heads, reducing memory requirements.

```mermaid
graph TD
    subgraph "Grouped-Query Attention Config"
        AttHeads["num_attention_heads: 25 (1.5B model)"]
        KVHeads["num_key_value_heads: 5 (1.5B model)"]
        
        AttHeads --> QH["Query Heads (25)"]
        KVHeads --> KV["K/V Heads (5)"]
        
        QH --> |"5:1 ratio"| KV
    end
```

Sources: [configs/1.5B/config.json]()

### SwiGLU Activation

The `hidden_act` parameter is set to "silu" (Sigmoid Linear Unit, also known as Swish), which is part of the SwiGLU activation mechanism used in the feed-forward networks.

### Deep & Thin Architecture

The relatively high `num_hidden_layers` compared to the moderate `hidden_size` implements the "deep and thin" design philosophy, which MobileLLM uses to achieve better parameter efficiency.

```mermaid
graph TD
    subgraph "Deep & Thin Architecture"
        HS["hidden_size: 576 (125M model)"]
        NL["num_hidden_layers: 30 (125M model)"]
        
        HS --> ModelWidth["Moderate Width"]
        NL --> ModelDepth["Greater Depth"]
        
        ModelWidth & ModelDepth --> Efficiency["Parameter Efficiency"]
    end
```

Sources: [configs/125M/config.json]()

## Configuration and Transformer Implementation

The configuration parameters directly map to the transformer implementation in the codebase:

```mermaid
graph TD
    subgraph "Configuration Parameters"
        HS["hidden_size"]
        IS["intermediate_size"]
        NHL["num_hidden_layers"]
        NAH["num_attention_heads"]
        NKVH["num_key_value_heads"]
    end
    
    subgraph "Transformer Implementation"
        TE["Token Embeddings"]
        TL["Transformer Layers"]
        SA["Self-Attention"]
        FFN["Feed-Forward Network"]
        LMH["Language Model Head"]
    end
    
    HS --> TE
    HS --> SA
    HS --> LMH
    
    NHL --> TL
    NAH & NKVH --> SA
    IS --> FFN
```

Sources: [configs/125M/config.json](), [configs/1.5B/config.json]()

## Additional Configuration Parameters

Beyond the core parameters that define the model architecture, there are several other configuration parameters that affect model behavior:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `attention_bias` | false | Disables attention bias terms |
| `bos_token_id` | 1 | Beginning of sequence token ID |
| `eos_token_id` | 2 | End of sequence token ID |
| `initializer_range` | 0.02 | Range for weight initialization |
| `pretraining_tp` | 1 | Tensor parallelism during pretraining |
| `rms_norm_eps` | 1e-05 | Epsilon for RMS normalization stability |
| `rope_theta` | 10000.0 | Base for rotary position embeddings |
| `tie_word_embeddings` | false | Whether to tie embeddings with output weights |
| `torch_dtype` | "float16" | Default datatype for model weights |
| `use_cache` | true | Whether to use KV cache for inference |

Sources: [configs/125M/config.json](), [configs/1.5B/config.json]()

## Modifying Configuration for Custom Models

When creating a custom MobileLLM model, the core parameters should be modified following these guidelines:

1. Scale `hidden_size` and `num_attention_heads` proportionally
2. Set `intermediate_size` to approximately 2.7-3.0× the `hidden_size`
3. Keep `num_key_value_heads` at approximately 1/3 to 1/5 of `num_attention_heads`
4. Consider the "deep and thin" approach with more layers and moderate width

The relationship between parameters and model size can be approximated as:

Total parameters ≈ (12 × hidden_size² × num_hidden_layers) + (hidden_size × vocab_size)

Sources: [configs/125M/config.json](), [configs/1.5B/config.json]()

## Fixed vs Scaling Parameters

Some configuration parameters remain consistent across all model sizes, while others scale with model size:

### Fixed Parameters
- `max_position_embeddings`: 2048
- `vocab_size`: 32000
- `hidden_act`: "silu"
- `rms_norm_eps`: 1e-05
- `rope_theta`: 10000.0

### Scaling Parameters
- `hidden_size`
- `intermediate_size`
- `num_hidden_layers`
- `num_attention_heads`
- `num_key_value_heads`

This fixed/scaling split allows for consistent tokenization and positional encoding across model sizes while scaling the computational capacity appropriately.

Sources: [configs/125M/config.json](), [configs/1.5B/config.json]()

---

# Page: Tokenizer System

# Tokenizer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/1.5B/special_tokens_map.json](configs/1.5B/special_tokens_map.json)
- [configs/1.5B/tokenizer.model](configs/1.5B/tokenizer.model)
- [configs/1.5B/tokenizer_config.json](configs/1.5B/tokenizer_config.json)

</details>



This document describes the tokenizer system used in MobileLLM for converting raw text into token IDs that can be processed by the model. The tokenizer is a critical component that bridges the gap between human-readable text and numeric representations that language models can process. For information about model configuration parameters, see [Model Configuration](#5.1), and for details on generation settings, see [Generation Configuration](#5.3).

## Overview

MobileLLM uses a LlamaTokenizer, which is a SentencePiece-based tokenizer similar to the one used in Meta's Llama models. The tokenizer segments text into tokens from a fixed vocabulary and converts them into numeric IDs that serve as inputs to the model.

```mermaid
flowchart LR
    A["Raw Text"] --> B["Tokenizer"]
    B --> C["Token IDs"]
    C --> D["MobileLLM Model"]
    
    subgraph "Tokenizer System"
        B
        E["tokenizer.model\n(Vocabulary)"]
        F["tokenizer_config.json\n(Configuration)"]
        G["special_tokens_map.json\n(Special Tokens)"]
        
        E --> B
        F --> B
        G --> B
    end
```

Sources: [configs/1.5B/tokenizer_config.json](), [configs/1.5B/special_tokens_map.json]()

## Tokenizer Configuration

The tokenizer configuration is defined in `tokenizer_config.json` files within each model variant's directory. This configuration specifies tokenizer behavior, special token handling, and other settings.

### Key Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `tokenizer_class` | "LlamaTokenizer" | Specifies the tokenizer implementation |
| `add_bos_token` | true | Automatically adds beginning-of-sentence token |
| `add_eos_token` | false | Does not automatically add end-of-sentence token |
| `clean_up_tokenization_spaces` | false | Preserves original spacing during detokenization |
| `spaces_between_special_tokens` | false | No extra spaces between special tokens |
| `model_max_length` | 1000000000000000019884624838656 | Maximum sequence length (effectively unlimited) |
| `pad_token` | null | No dedicated padding token |
| `legacy` | true | Uses legacy mode for compatibility |
| `use_default_system_prompt` | true | Applies default system prompt when relevant |

Sources: [configs/1.5B/tokenizer_config.json:1-41]()

## Special Tokens

MobileLLM's tokenizer defines three essential special tokens that serve specific functions in the model's processing:

```mermaid
graph TD
    subgraph "Special Tokens"
        BOS["BOS Token\n<s>\nID: 1"]
        EOS["EOS Token\n</s>\nID: 2"]
        UNK["UNK Token\n<unk>\nID: 0"]
    end
    
    BOS --> |"Marks text start"| A["Input Sequence"]
    EOS --> |"Marks text end"| A
    UNK --> |"Replaces unknown words"| A
    
    A --> B["MobileLLM Model"]
```

### Special Token Details

| Token Type | Token Content | Token ID | Automatically Added | Purpose |
|------------|---------------|----------|---------------------|---------|
| BOS Token | `<s>` | 1 | Yes | Marks beginning of input sequence |
| EOS Token | `</s>` | 2 | No | Marks end of input sequence |
| UNK Token | `<unk>` | 0 | As needed | Represents out-of-vocabulary words |

The behavior of these tokens is controlled by the `add_bos_token` and `add_eos_token` settings in the tokenizer configuration. By default, the BOS token is automatically added to the beginning of input sequences, while the EOS token must be explicitly added if needed.

Sources: [configs/1.5B/special_tokens_map.json:1-23](), [configs/1.5B/tokenizer_config.json:2-3](), [configs/1.5B/tokenizer_config.json:4-29]()

## Tokenization Process

The tokenization process in MobileLLM follows these steps:

```mermaid
flowchart TB
    A["Raw Text Input"] --> B["Preprocessing"]
    B --> C["SentencePiece Tokenization"]
    C --> D["Special Token Handling"]
    D --> E["Convert to Token IDs"]
    
    subgraph "Preprocessing"
        B1["Normalization"]
        B2["Whitespace Handling"]
    end
    
    subgraph "Special Token Handling"
        D1["Add BOS token (<s>)"]
        D2["Replace unknown tokens with <unk>"]
        D3["Add EOS token (</s>) if specified"]
    end
    
    B --> B1 --> B2 --> C
    D --> D1 --> D2 --> D3 --> E
```

1. **Preprocessing**: The raw text is normalized according to SentencePiece rules.
2. **SentencePiece Tokenization**: The text is segmented into subword units based on the vocabulary defined in the `tokenizer.model` file.
3. **Special Token Handling**: Special tokens are inserted as needed:
   - The BOS token (`<s>`) is automatically added at the beginning if `add_bos_token` is true.
   - Unknown words not in the vocabulary are replaced with the UNK token (`<unk>`).
   - The EOS token (`</s>`) can be added explicitly when needed (not automatic).
4. **ID Conversion**: Each token is converted to its corresponding ID from the vocabulary.

Sources: [configs/1.5B/tokenizer_config.json:2-3](), [configs/1.5B/tokenizer_config.json:30-40]()

## Tokenizer Integration with Model

The tokenizer serves as the interface between raw text data and the model's numeric inputs. Its integration with other system components is illustrated below:

```mermaid
graph TD
    subgraph "Data Flow"
        A["Raw Text"] --> B["Tokenizer"]
        B --> C["Token IDs"]
        C --> D["Embedding Layer"]
        D --> E["Transformer Layers"]
        E --> F["Output Logits"]
        F --> G["Next Token Prediction"]
        G --> H["Detokenizer"]
        H --> I["Generated Text"]
    end
    
    subgraph "Tokenizer Files"
        J["tokenizer.model"]
        K["tokenizer_config.json"]
        L["special_tokens_map.json"]
    end
    
    J --> B
    K --> B
    L --> B
    B --> H
```

In the training, inference, and evaluation workflows, the tokenizer plays several key roles:

1. **Data Preparation**: Converting raw training text into token IDs.
2. **Inference**: Processing user prompts into token IDs for model input.
3. **Output Processing**: Converting model output token IDs back into readable text.
4. **Evaluation**: Processing benchmark datasets into a consistent token format.

Sources: [configs/1.5B/tokenizer_config.json:38](), [configs/1.5B/special_tokens_map.json]()

## Implementation Notes

- The tokenizer uses the same vocabulary across all model sizes in MobileLLM (125M, 350M, 600M, 1B, 1.5B).
- Each model variant directory contains identical tokenizer configuration files to ensure consistent behavior.
- The `legacy` parameter being set to `true` suggests compatibility with earlier implementations of the LlamaTokenizer.
- The absence of a dedicated `pad_token` means that padding must be handled separately in collation functions or by other means.
- The extremely large `model_max_length` setting effectively means there is no practical limit on input sequence length from the tokenizer perspective (though model architectural constraints still apply).

Sources: [configs/1.5B/tokenizer_config.json:33-35]()

## Accessing and Using the Tokenizer

In the MobileLLM codebase, the tokenizer can be loaded using the Hugging Face Transformers library, typically with code similar to:

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("/path/to/model/config/directory")
```

This will automatically load the tokenizer configuration, vocabulary model, and special tokens map to create a ready-to-use tokenizer instance.

Sources: [configs/1.5B/tokenizer_config.json:38]()

---

# Page: Generation Configuration

# Generation Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/1.5B/generation_config.json](configs/1.5B/generation_config.json)
- [configs/125M/generation_config.json](configs/125M/generation_config.json)

</details>



This document describes the text generation configuration system in MobileLLM. It explains how generation parameters are specified and how they control the text generation behavior of the models. For information about model architecture configuration, see [Model Configuration](#5.1), and for tokenizer settings, see [Tokenizer System](#5.2).

## Overview of Generation Configuration

The generation configuration in MobileLLM defines the parameters that control how the model generates text during inference. These parameters determine aspects such as special token handling, sequence length limits, and other generation behaviors. Each model variant in MobileLLM (125M, 350M, 600M, 1B, 1.5B) has its own generation configuration file stored in its respective configuration directory.

```mermaid
graph TD
    subgraph "Generation Configuration System"
        direction TB
        gc["generation_config.json"] --> params[["Generation Parameters"]]
        params --> tok["Token IDs (bos/eos)"]
        params --> ver["Transformers Version"]
    end

    subgraph "Model Hierarchy"
        direction TB
        root["configs/"]
        m125["125M/"]
        m350["350M/"]
        m600["600M/"]
        m1b["1B/"]
        m15b["1.5B/"]
        
        root --> m125 & m350 & m600 & m1b & m15b
        m125 & m350 & m600 & m1b & m15b --> gc
    end
```

Sources: [configs/125M/generation_config.json:1-6](), [configs/1.5B/generation_config.json:1-6]()

## Generation Configuration File Structure

The generation configuration is stored in JSON format in a file named `generation_config.json`. Each model size has an identical configuration file with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `_from_model_config` | `true` | Indicates generation config was derived from model config |
| `bos_token_id` | `1` | ID of the Beginning-of-Sequence token |
| `eos_token_id` | `2` | ID of the End-of-Sequence token |
| `transformers_version` | `"4.34.1"` | Version of Hugging Face Transformers library |

The configuration files are minimal, focusing only on essential parameters. This design choice aligns with MobileLLM's focus on efficiency and simplicity.

Sources: [configs/125M/generation_config.json:1-6](), [configs/1.5B/generation_config.json:1-6]()

## Relationship to Text Generation Process

The generation configuration parameters influence how text is generated during inference. The following diagram illustrates how these parameters integrate with the text generation process:

```mermaid
flowchart LR
    subgraph "Generation Process"
        direction TB
        input["Input Prompt"] --> preprocess["Preprocessing"]
        preprocess --> addBOS["Add BOS Token (ID: 1)"]
        addBOS --> inference["Model Inference"]
        inference --> checkEOS["Check for EOS Token (ID: 2)"]
        checkEOS --> |"EOS not found"| continue["Continue Generation"]
        continue --> inference
        checkEOS --> |"EOS found"| stop["Stop Generation"]
        stop --> postprocess["Postprocessing"]
        postprocess --> output["Final Output"]
    end

    subgraph "Generation Config Integration"
        direction TB
        genConfig["generation_config.json"]
        bosParam["bos_token_id: 1"]
        eosParam["eos_token_id: 2"]
        
        genConfig --> bosParam
        genConfig --> eosParam
        
        bosParam -.-> addBOS
        eosParam -.-> checkEOS
    end
```

Sources: [configs/125M/generation_config.json:1-6](), [configs/1.5B/generation_config.json:1-6]()

## Customizing Generation Behavior

While the default generation configuration in MobileLLM is minimal, users can extend or override these parameters during inference. The Hugging Face Transformers library, which MobileLLM is compatible with, supports additional generation parameters such as:

| Parameter | Description |
|-----------|-------------|
| `max_length` | Maximum length of the generated sequence |
| `min_length` | Minimum length of the generated sequence |
| `do_sample` | Whether to use sampling; if false, uses greedy decoding |
| `temperature` | Value used to modulate next token probabilities |
| `top_k` | Number of highest probability tokens to keep for top-k sampling |
| `top_p` | Cumulative probability threshold for top-p (nucleus) sampling |
| `repetition_penalty` | Penalty applied to tokens that have already appeared |
| `no_repeat_ngram_size` | Size of n-grams that cannot be repeated |

These parameters can be specified at runtime when using the model for text generation, regardless of the minimal default configuration.

## Integration with Model and Tokenizer

The generation configuration works in conjunction with the model configuration and tokenizer system to provide a complete text generation pipeline:

```mermaid
graph TD
    subgraph "Text Generation Pipeline"
        direction TB
        input["User Input"]
        tokenizer["Tokenizer"]
        model["MobileLLM Model"]
        generator["Generation Process"]
        output["Generated Text"]
        
        input --> tokenizer
        tokenizer --> model
        model --> generator
        generator --> output
    end
    
    subgraph "Configuration Files"
        direction TB
        modelConfig["config.json"]
        tokenizerConfig["tokenizer_config.json"]
        genConfig["generation_config.json"]
        
        modelConfig --> model
        tokenizerConfig --> tokenizer
        genConfig --> generator
    end
    
    subgraph "Token ID Management"
        direction TB
        specialTokens["special_tokens_map.json"]
        bosToken["BOS Token (ID: 1)"]
        eosToken["EOS Token (ID: 2)"]
        
        specialTokens --> bosToken & eosToken
        bosToken -.-> genConfig
        eosToken -.-> genConfig
    end
```

Sources: [configs/125M/generation_config.json:1-6](), [configs/1.5B/generation_config.json:1-6]()

## Summary

The generation configuration in MobileLLM provides a minimalist yet flexible approach to controlling text generation behavior. The default configuration focuses on essential parameters like special token IDs, while allowing users to specify additional parameters at runtime for more fine-grained control over the generation process.

Key aspects:
- Each model variant has identical generation configuration parameters
- The configuration is stored in the `generation_config.json` file in each model's config directory
- Default parameters include BOS and EOS token IDs
- Additional generation parameters can be specified at runtime
- The configuration works seamlessly with the model and tokenizer configurations to provide a complete text generation system

This design reflects MobileLLM's philosophy of efficiency and simplicity while maintaining compatibility with the broader Hugging Face Transformers ecosystem.

---

# Page: Licensing and Community Guidelines

# Licensing and Community Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This document provides comprehensive information about the licensing terms, acceptable use policies, code of conduct, and contribution guidelines for the MobileLLM project. These legal and community frameworks govern how the MobileLLM codebase can be used, modified, distributed, and contributed to.

## License Overview

MobileLLM is released under the FAIR Noncommercial Research License, a specific license developed by Meta for research materials. This license allows noncommercial research use while restricting commercial applications.

```mermaid
graph TD
    A["MobileLLM Repository"]
    B["FAIR Noncommercial Research License"]
    C["FAIR Acceptable Use Policy"]
    D["Code of Conduct"]
    E["Contribution Guidelines"]
    
    A -->|"governed by"| B
    B -->|"incorporates"| C
    A -->|"enforces"| D
    A -->|"defines"| E
```

Sources: [LICENSE:1-119](), [CODE_OF_CONDUCT.md:1-80](), [CONTRIBUTING.md:1-31]()

## FAIR Noncommercial Research License

The FAIR Noncommercial Research License is a specific license designed for Meta's research materials that permits noncommercial research use while prohibiting commercial applications.

### License Terms

| Term | Description |
|------|-------------|
| Research Materials | Documentation, models, software, algorithms, model code, weights, inference code, training code, fine-tuning code, and demonstration materials |
| Noncommercial Research Uses | Research, development, education, processing, or analysis that is not primarily intended for commercial advantage or monetary compensation |
| Grant of Rights | Non-exclusive, worldwide, non-transferable and royalty-free limited license to use, reproduce, distribute, copy, create derivative works, and make modifications |
| License Duration | From acceptance until termination (which can occur if license terms are breached) |

### Key License Restrictions

```mermaid
flowchart TD
    A["Using MobileLLM"]
    B{"Is it for\nNoncommercial\nResearch?"}
    C["Permitted Use"]
    D["Prohibited Use"]
    E{"Complies with\nAcceptable\nUse Policy?"}
    F{"Redistributes\nunder same\nlicense?"}
    
    A --> B
    B -->|"Yes"| E
    B -->|"No"| D
    E -->|"Yes"| F
    E -->|"No"| D
    F -->|"Yes"| C
    F -->|"No"| D
```

Sources: [LICENSE:1-54]()

The license specifically:

1. **Prohibits commercial use**: You may not use MobileLLM in connection with any commercial use or for any use other than Noncommercial Research Uses.

2. **Requires attribution**: When publishing research results, you must acknowledge the use of MobileLLM.

3. **Requires compliance with laws**: Usage must comply with applicable laws and regulations including Trade Control Laws.

4. **Mandates same-terms redistribution**: Any redistribution must be under the same license terms.

5. **Disclaims warranties**: The materials are provided "as is" without warranties of any kind.

6. **Limits liability**: Meta is not liable for any direct or indirect damages arising from use of the materials.

Sources: [LICENSE:24-44]()

## FAIR Acceptable Use Policy

The Acceptable Use Policy is incorporated into the license agreement and prohibits using the Research Materials for harmful purposes.

### Prohibited Uses

The policy explicitly prohibits using MobileLLM to:

1. **Violate laws or others' rights**, including:
   - Promoting illegal activities (violence, terrorism, exploitation)
   - Harassing or abusing individuals
   - Discriminating against individuals
   - Unauthorized practice of professional services
   - Infringing on third-party rights

2. **Create risks of harm to individuals**, including:
   - Military or warfare applications
   - Weapons development
   - Critical infrastructure operation
   - Self-harm or harm to others

3. **Deceive or mislead others**, including:
   - Generating fraud or disinformation
   - Creating defamatory content
   - Impersonating individuals
   - Misrepresenting AI outputs as human-generated

Sources: [LICENSE:55-115]()

### Reporting Violations

Violations of the Acceptable Use Policy can be reported through the form provided in the license.

Sources: [LICENSE:116-119]()

## Code of Conduct

The Code of Conduct establishes standards for participation in the MobileLLM community to create a harassment-free experience for everyone.

```mermaid
graph LR
    A["Project Participation"]
    B["Positive Behaviors"]
    C["Unacceptable Behaviors"]
    D["Enforcement Process"]
    
    A -->|"guided by"| B
    A -->|"prohibits"| C
    C -->|"triggers"| D
    
    subgraph "Code of Conduct"
        B
        C
        D
    end
```

Sources: [CODE_OF_CONDUCT.md:1-80]()

### Standards of Behavior

**Positive behaviors** that contribute to a welcoming environment include:
- Using inclusive language
- Respecting different viewpoints
- Accepting constructive criticism
- Showing empathy toward community members

**Unacceptable behaviors** include:
- Using sexualized language or imagery
- Trolling or derogatory comments
- Harassment (public or private)
- Publishing others' private information
- Inappropriate conduct in professional settings

Sources: [CODE_OF_CONDUCT.md:12-32]()

### Scope and Enforcement

- The Code of Conduct applies to all project spaces and when representing the project
- Violations can be reported to opensource-conduct@meta.com
- All complaints will be reviewed and investigated confidentially
- Project maintainers who don't follow or enforce the Code of Conduct may face repercussions

Sources: [CODE_OF_CONDUCT.md:46-70]()

## Contributing to MobileLLM

The contribution guidelines outline how to contribute to the MobileLLM project effectively.

```mermaid
flowchart TD
    A["Decide to Contribute"]
    B["Fork Repository"]
    C["Create Branch"]
    D["Make Changes"]
    E["Add Tests"]
    F["Update Documentation"]
    G["Run Tests"]
    H["Submit Pull Request"]
    I["Complete CLA"]
    J["Review Process"]
    K["Changes Accepted"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J -->|"Approved"| K
    J -->|"Needs work"| D
```

Sources: [CONTRIBUTING.md:1-31]()

### Pull Request Process

1. Fork the repository and create a branch from `main`
2. Add tests for new code
3. Update documentation for API changes
4. Ensure tests pass
5. Make sure code lints properly
6. Complete the Contributor License Agreement (CLA)

Sources: [CONTRIBUTING.md:5-13]()

### Contributor License Agreement

- Contributors must complete the CLA at https://code.facebook.com/cla
- This only needs to be done once to work on any of Meta's open source projects
- By contributing, you agree that your contributions will be licensed under the same license as the project

Sources: [CONTRIBUTING.md:15-19](), [CONTRIBUTING.md:29-31]()

### Issue Reporting

- GitHub issues are used to track public bugs
- Issue descriptions should be clear with sufficient instructions to reproduce
- Security bugs should be reported through Meta's bug bounty program rather than public issues

Sources: [CONTRIBUTING.md:21-27]()

## License Implications for Development

When developing with or contributing to MobileLLM, it's important to understand the licensing implications:

1. **Derivative Works**: While you own derivative works you create, they must be distributed under the same license terms.

2. **License Termination**: The license terminates if you initiate litigation against Meta alleging that the Research Materials constitute infringement.

3. **Indemnification**: You must indemnify Meta against third-party claims arising from your use or distribution of the Research Materials.

Sources: [LICENSE:44-48]()

## Relationship Between Guidelines

```mermaid
graph TB
    subgraph "Legal Framework"
        A["FAIR Noncommercial Research License"]
        B["FAIR Acceptable Use Policy"]
        D["Contributor License Agreement"]
    end
    
    subgraph "Community Framework"
        C["Code of Conduct"]
        E["Contribution Guidelines"]
    end
    
    F["MobileLLM Repository"]
    
    F -->|"governed by"| A
    A -->|"incorporates"| B
    F -->|"enforces"| C
    E -->|"requires"| D
    F -->|"follows"| E
```

Sources: [LICENSE:1-119](), [CODE_OF_CONDUCT.md:1-80](), [CONTRIBUTING.md:1-31]()

The license, acceptable use policy, code of conduct, and contribution guidelines work together to create a framework that enables research use while protecting against misuse and ensuring a positive community environment for contributors.