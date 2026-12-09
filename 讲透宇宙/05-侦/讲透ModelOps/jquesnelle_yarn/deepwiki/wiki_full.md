# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paper/yarn.pdf](paper/yarn.pdf)

</details>



## Purpose and Scope

This document provides an overview of YaRN (Yet another RoPE extension), an efficient method for extending the context window of large language models (LLMs). The YaRN repository contains implementations, training pipelines, evaluation frameworks, and pre-trained models with extended context windows up to 128K tokens. This overview introduces the core components and their relationships, explaining how YaRN solves the challenge of efficiently extending context length while maintaining model performance.

For detailed information about the technical implementation of YaRN's approach to RoPE scaling, see [YaRN RoPE Implementation](#2.1). For information about the training process, see [Training Pipeline](#3).

Sources: [README.md:1-8]()

## What is YaRN and Why Context Window Extension Matters

YaRN is a technique for extending the context window of transformer-based language models, particularly those using Rotary Position Embeddings (RoPE) such as LLaMA, Mistral, and SOLAR. The context window refers to the maximum sequence length a model can process in a single forward pass, directly impacting its ability to understand and generate long-form content.

Traditional language models are limited by their training context windows (typically 2K-8K tokens), with performance degrading rapidly beyond these boundaries. YaRN addresses this limitation by efficiently scaling positional embeddings, allowing models to handle much longer contexts (up to 128K tokens) without expensive full retraining.

```mermaid
graph TD
    subgraph "Context Window Challenges"
        A["Base Model Limitations"] --> |"Original Training"| B["Limited Context: 2K-8K tokens"]
        A --> |"Model Performance"| C["Performance degrades beyond training context"]
    end
    
    subgraph "YaRN Solution"
        D["YaRN Method"] --> E["Efficient RoPE Scaling"]
        E --> F["Extended Context: Up to 128K tokens"]
        E --> G["Maintained Performance at Length"]
    end
    
    B --> D
    C --> D
```

YaRN builds upon and improves existing scaling approaches (Linear and NTK-aware scaling) by employing a hybrid technique that interpolates original position frequencies at shorter ranges and extrapolates at longer ranges, creating a more effective scaling approach.

Sources: [README.md:3-8]()

## Repository Components and Structure

The YaRN repository consists of four main components: core implementation, training pipeline, evaluation framework, and pre-trained models.

```mermaid
graph TD
    A["YaRN Repository"] --> B["Core Implementation"]
    A --> C["Training Pipeline"]
    A --> D["Evaluation Framework"]
    A --> E["Pre-trained Models"]
    
    subgraph "Implementation Components"
        B --> B1["scaled_rope/modeling_llama_yarn.py"]
        B --> B2["scaled_rope/modeling_llama_together_yarn.py"]
        B --> B3["scaled_rope/configuration_llama.py"]
    end
    
    subgraph "Training Components"
        C --> C1["finetune.py"]
        C --> C2["train.sh"]
        C --> C3["DeepSpeed Configuration"]
    end
    
    subgraph "Evaluation Components"
        D --> D1["eval.sh"]
        D --> D2["eval-harness.sh"]
        D --> D3["eval/perplexity.py"]
    end
    
    subgraph "Available Models"
        E --> E1["Llama 2 Variants (7B/13B/70B)"]
        E --> E2["Mistral 7B Variants"]
        E --> E3["SOLAR 10.7B Variants"]
    end
```

Sources: [README.md:10-45]()

## Core Technical Approach

YaRN's key innovation lies in its approach to scaling Rotary Position Embeddings (RoPE). Rather than using a single scaling factor like previous methods, YaRN implements a hybrid scaling strategy:

```mermaid
graph LR
    A["YaRN Position Scaling"] --> B["Interpolation Range"]
    A --> C["Extrapolation Range"]
    A --> D["Correction Range"]
    
    B --> |"For shorter positions"| E["Preserves original frequencies"]
    C --> |"For longer positions"| F["Scales position frequencies"]
    D --> |"Transition zone"| G["Smooth interpolation-to-extrapolation transition"]
    
    subgraph "Implementation Classes"
        I1["LlamaYaRNScaledRotaryEmbedding"]
        I2["LlamaDynamicYaRNScaledRotaryEmbedding"]
    end
    
    A --> I1
    A --> I2
```

This approach allows models to maintain their original performance on shorter contexts while effectively generalizing to much longer contexts beyond their original training window.

Sources: [README.md:1-8]()

## YaRN Models and Context Extensions

The repository provides several pre-trained models with extended context windows, all derived from popular base models:

| Model Family | Size | Extended Context Windows | Base Context |
|--------------|------|--------------------------|--------------|
| Llama 2      | 7B   | 64K, 128K               | 4K           |
| Llama 2      | 13B  | 64K, 128K               | 4K           |
| Llama 2      | 70B  | 32K                     | 4K           |
| Mistral      | 7B   | 64K, 128K               | 8K           |
| SOLAR        | 10.7B| 32K, 64K                | 4K           |

All models are fine-tuned using the YaRN technique and available on Hugging Face under appropriate licenses. The extended context enables tasks requiring long-range understanding and generation, such as document analysis, long-form content creation, and complex reasoning across extensive contexts.

```mermaid
flowchart TD
    subgraph "Base Models"
        B1["Llama 2 (4K ctx)"]
        B2["Mistral (8K ctx)"]
        B3["SOLAR (4K ctx)"]
    end
    
    subgraph "YaRN Process"
        Y["YaRN Fine-tuning"]
    end
    
    subgraph "Extended Models"
        E1["Yarn-Llama-2-7b-128k"]
        E2["Yarn-Mistral-7b-128k"]
        E3["Yarn-Solar-10b-64k"]
    end
    
    B1 --> Y
    B2 --> Y
    B3 --> Y
    
    Y --> E1
    Y --> E2
    Y --> E3
```

Sources: [README.md:10-45]()

## Training Workflow and Datasets

YaRN models are created through a fine-tuning process that adapts pre-trained models to work with extended context windows. The training workflow involves:

```mermaid
flowchart LR
    A["Base Models"] --> B["YaRN Fine-tuning"]
    B --> C["Extended Context Models"]
    
    subgraph "Fine-tuning Process"
        B1["train.sh script"]
        B2["DeepSpeed Acceleration"]
        B3["Long-context Datasets"]
    end
    
    B --- B1
    B --- B2
    B --- B3
    
    B3 --> D1["PG Books (tokenized)"]
    B3 --> D2["Long-Data-Collections"]
```

The repository includes all necessary scripts and configurations to reproduce the training process, with the tokenized training datasets available on Hugging Face. For Llama models, the training used the PG Books dataset, while Mistral models used a mix of pretrain and fine-tune splits from the Long-Data-Collections dataset.

Sources: [README.md:57-67]()

## Evaluation Framework

To validate the effectiveness of YaRN-extended models, the repository includes a comprehensive evaluation framework that assesses performance across various metrics and datasets:

```mermaid
flowchart TD
    A["Evaluation Framework"] --> B["Perplexity Evaluation"]
    A --> C["Benchmark Evaluations"]
    
    subgraph "Evaluation Scripts"
        S1["eval.sh"]
        S2["eval-harness.sh"]
        S3["eval/perplexity.py"]
    end
    
    A --- S1
    A --- S2
    A --- S3
    
    B --> B1["Short-range performance"]
    B --> B2["Long-range performance"]
    
    C --> C1["MMLU"]
    C --> C2["ARC"]
    C --> C3["Hellaswag"]
    C --> C4["TruthfulQA"]
```

The evaluation compares YaRN-extended models against baseline models and other context extension techniques, demonstrating YaRN's ability to maintain performance across extended context windows.

For detailed information about the evaluation methodology and results, see [Evaluation Framework](#4) and [Results and Analysis](#6).

Sources: [README.md:68-75]()

## Repository Usage and Reproduction

The YaRN repository is designed for open science and reproducibility, allowing researchers and practitioners to:

1. Use pre-trained YaRN models with extended context windows
2. Apply the YaRN technique to other RoPE-based models
3. Reproduce the training and evaluation results from the paper
4. Build upon the technique for further research

The repository includes comprehensive instructions for installation, training configuration, and evaluation, making it accessible for both research and practical applications.

Sources: [README.md:46-75]()

## Relationship to Other Wiki Pages

This overview provides a high-level introduction to YaRN. For more detailed information about specific aspects of the system, refer to:

- [Core Concepts](#2) - For deeper technical explanations of RoPE and YaRN's approach
- [Training Pipeline](#3) - For details on the fine-tuning process
- [Evaluation Framework](#4) - For information about performance measurement
- [Pre-trained Models](#5) - For specifics about available models
- [Results and Analysis](#6) - For performance comparisons and analysis

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paper/yarn.pdf](paper/yarn.pdf)
- [requirements.txt](requirements.txt)
- [scaled_rope/configuration_llama.py](scaled_rope/configuration_llama.py)
- [scaled_rope/modeling_llama_yarn.py](scaled_rope/modeling_llama_yarn.py)

</details>



This page explains the key technical concepts behind YaRN, focusing on Rotary Position Embeddings (RoPE) and how YaRN extends them to enable longer context windows in language models. For information about the training pipeline, see [Training Pipeline](#3), and for evaluation methods, see [Evaluation Framework](#4).

## Understanding Context Windows in LLMs

Language models have a fundamental limitation: they can only process a fixed number of tokens at once (the "context window"). This context window determines how much information a model can consider when generating text or making predictions.

```mermaid
flowchart LR
    subgraph "Context Window Concepts"
        A[Input Text] --> B["Tokenization"]
        B --> C["Fixed-size Context Window\n(e.g., 2,048 tokens)"]
        C --> D["Model Processing"]
        D --> E["Output"]
        
        F["Context Length Limitation"] --> |"Causes"| G["Information Loss"]
        F --> |"Limits"| H["Long Document Processing"]
        F --> |"Constraints"| I["Complex Task Handling"]
    end
```

Sources: [README.md:1-89]()

## Rotary Position Embeddings (RoPE)

Rotary Position Embeddings (RoPE) are a technique used in modern language models to encode positional information. Unlike traditional positional embeddings that add position vectors to token embeddings, RoPE applies a rotation to the token embedding vectors based on their positions, which preserves relative positional information.

```mermaid
flowchart TD
    subgraph "Rotary Position Embeddings (RoPE)"
        A["Token Embeddings"] --> B["Apply Rotation\nBased on Position"]
        B --> C["Position-Encoded\nRepresentations"]
        
        D["Mathematical foundation"] --> D1["Rotation in Complex Space"]
        D --> D2["Relative Position Encoding"]
        D --> D3["Fixed Base Frequency"]
        
        E["In Code Implementation"] --> E1["LlamaRotaryEmbedding"]
        E --> E2["cos/sin Cache Generation"]
        E --> E3["Position Frequency Calculation"]
    end
```

Sources: [scaled_rope/modeling_llama_yarn.py:147-171](), [scaled_rope/modeling_llama_yarn.py:358-383]()

### RoPE Implementation

In the codebase, RoPE is implemented in the `LlamaRotaryEmbedding` class, which:

1. Computes position frequencies using inverse frequencies: `inv_freq = 1.0 / (base ** (torch.arange(0, dim, 2).float() / dim))`
2. Generates cached cosine and sine values for efficient application
3. Applies the rotation using the `apply_rotary_pos_emb` function

```mermaid
classDiagram
    class LlamaRotaryEmbedding {
        +dim
        +max_position_embeddings
        +base
        +inv_freq
        +cos_cached
        +sin_cached
        +_set_cos_sin_cache()
        +forward()
    }
    
    class apply_rotary_pos_emb {
        +Applies rotation to query and key
        +Uses cos and sin for rotation
    }
    
    LlamaRotaryEmbedding --> apply_rotary_pos_emb : uses
```

Sources: [scaled_rope/modeling_llama_yarn.py:147-171](), [scaled_rope/modeling_llama_yarn.py:358-383]()

## Context Window Extension Challenges

When models are trained with a fixed context length (e.g., 2,048 tokens), they struggle to process longer contexts even if the architecture theoretically allows it. This is because position embeddings become meaningless beyond the trained range.

### Scaling Strategies for RoPE

Several strategies have been developed to extend context windows by scaling the position embeddings:

```mermaid
flowchart LR
    A["Context Extension\nStrategies"] --> B["Linear Scaling"]
    A --> C["NTK Scaling"]
    A --> D["YaRN Scaling"]
    
    B --> B1["Divides positions by\nscaling factor"]
    C --> C1["Adaptive base scaling\nfor extrapolation"]
    D --> D1["Selective scaling with\ninterpolation/extrapolation"]
    
    subgraph "Code Implementation"
        E1["LlamaLinearScalingRotaryEmbedding"]
        E2["LlamaDynamicNTKScalingRotaryEmbedding"]
        E3["LlamaYaRNScaledRotaryEmbedding"]
        E4["LlamaDynamicYaRNScaledRotaryEmbedding"]
    end
    
    B -.-> E1
    C -.-> E2
    D -.-> E3
    D -.-> E4
```

Sources: [scaled_rope/modeling_llama_yarn.py:183-226](), [scaled_rope/modeling_llama_yarn.py:228-349]()

### Linear Scaling

The simplest approach that divides position indices by a scaling factor:
- Implemented in `LlamaLinearScalingRotaryEmbedding`
- Effectively "slows down" position increments
- Limited effectiveness at large scaling factors

Sources: [scaled_rope/modeling_llama_yarn.py:183-200]()

### NTK Scaling

A more advanced approach that dynamically scales the base frequency used in RoPE:
- Implemented in `LlamaDynamicNTKScalingRotaryEmbedding`
- Adjusts the base frequency based on sequence length
- Formula: `base * ((scaling_factor * seq_len / max_position_embeddings) - (scaling_factor - 1)) ** (dim / (dim - 2))`

Sources: [scaled_rope/modeling_llama_yarn.py:202-226]()

## YaRN: The Core Innovation

YaRN (Yet Another Rotary Normalization) is a novel approach that selectively applies different scaling strategies to different frequency components of the position embeddings.

```mermaid
flowchart TD
    subgraph "YaRN Method Components"
        A["YaRN"] --> B["Position Frequency\nInterpolation"]
        A --> C["Position Frequency\nExtrapolation"]
        A --> D["Correction Range\nParameters"]
        A --> E["Magnitude Scaling"]
        
        B --> B1["For low frequencies\n(β_slow region)"]
        C --> C1["For high frequencies\n(β_fast region)"]
        D --> D1["β_fast and β_slow\nDetermine transition"]
        E --> E1["Compensates for\ninterpolation effects"]
    end
```

Sources: [scaled_rope/modeling_llama_yarn.py:228-284](), [scaled_rope/modeling_llama_yarn.py:286-349]()

### Key Components of YaRN

YaRN introduces several key components:

1. **Interpolation vs. Extrapolation**: 
   - Low frequencies (β_slow region): Position interpolation to maintain precision
   - High frequencies (β_fast region): Position extrapolation to handle longer contexts

2. **Correction Range**:
   - Determines which dimensions use interpolation vs. extrapolation
   - Controlled by β_fast and β_slow parameters
   - Uses a linear ramp to transition between methods

3. **Magnitude Scaling**:
   - Compensates for the effects of interpolation on attention
   - Scales the output by a factor based on the scaling ratio

4. **Static vs. Dynamic YaRN**:
   - Static: `LlamaYaRNScaledRotaryEmbedding` uses a fixed scaling factor
   - Dynamic: `LlamaDynamicYaRNScaledRotaryEmbedding` computes scaling based on sequence length

Sources: [scaled_rope/modeling_llama_yarn.py:228-284](), [scaled_rope/modeling_llama_yarn.py:286-349](), [scaled_rope/modeling_llama_yarn.py:102-126]()

### Mathematical Foundation

YaRN builds on mathematical insights about how different frequency components in RoPE behave when extended beyond the training range:

```mermaid
flowchart LR
    subgraph "YaRN Mathematical Components"
        A["YaRN Formula"] --> B["Dimension-specific\nFrequency Scaling"]
        A --> C["Linear Ramp\nMask Function"]
        A --> D["Magnitude\nScaling Function"]
        
        B --> B1["inv_freq_interpolation = 1.0 / (scale * pos_freqs)"]
        B --> B2["inv_freq_extrapolation = 1.0 / pos_freqs"]
        
        C --> C1["_yarn_find_correction_range()"]
        C --> C2["_yarn_linear_ramp_mask()"]
        
        D --> D1["_yarn_get_mscale()"]
    end
```

The key mathematical functions include:

1. **Finding correction dimensions**:
   ```
   _yarn_find_correction_dim(num_rotations, dim, base, max_position_embeddings)
   ```

2. **Computing the linear ramp mask**:
   ```
   _yarn_linear_ramp_mask(min, max, dim)
   ```

3. **Computing magnitude scaling**:
   ```
   _yarn_get_mscale(scale)
   ```

Sources: [scaled_rope/modeling_llama_yarn.py:102-126]()

## YaRN Implementation in the Codebase

YaRN is implemented through two main classes:

```mermaid
classDiagram
    class LlamaYaRNScaledRotaryEmbedding {
        +dim
        +max_position_embeddings
        +base
        +scale
        +original_max_position_embeddings
        +extrapolation_factor
        +attn_factor
        +beta_fast
        +beta_slow
        +yarn()
        +forward()
    }
    
    class LlamaDynamicYaRNScaledRotaryEmbedding {
        +dim
        +max_position_embeddings
        +base
        +original_max_position_embeddings
        +extrapolation_factor
        +attn_factor
        +beta_fast
        +beta_slow
        +yarn()
        +forward()
    }
    
    LlamaYaRNScaledRotaryEmbedding --|> LlamaRotaryEmbedding : extends
    LlamaDynamicYaRNScaledRotaryEmbedding --|> LlamaRotaryEmbedding : extends
```

Sources: [scaled_rope/modeling_llama_yarn.py:228-284](), [scaled_rope/modeling_llama_yarn.py:286-349]()

### Configuration and Integration

YaRN scaling is configured through the model configuration:

```mermaid
flowchart TD
    subgraph "YaRN Configuration Flow"
        A["LlamaConfig"] --> |"rope_scaling parameter"| B["Attention Layer\nInitialization"]
        B --> C["_init_rope() Method"]
        C --> D{Scaling Type}
        D --> |"linear"| E["LlamaLinearScalingRotaryEmbedding"]
        D --> |"dynamic"| F["LlamaDynamicNTKScalingRotaryEmbedding"]
        D --> |"yarn"| G["LlamaYaRNScaledRotaryEmbedding"]
        D --> |"dynamic-yarn"| H["LlamaDynamicYaRNScaledRotaryEmbedding"]
    end
```

Configuration is set in `LlamaConfig` with the `rope_scaling` parameter that specifies:
- `type`: One of `"linear"`, `"dynamic"`, `"yarn"`, or `"dynamic-yarn"`
- `factor`: The scaling factor (must be > 1.0)
- `original_max_position_embeddings`: For yarn-based methods, the original training context length

Sources: [scaled_rope/configuration_llama.py:110-188](), [scaled_rope/modeling_llama_yarn.py:467-508]()

## Integration with Attention Mechanism

YaRN is integrated into the attention mechanism of the model:

```mermaid
flowchart TB
    subgraph "YaRN in Attention Flow"
        A["LlamaAttention"] --> B["_init_rope()"]
        B --> C["rotary_emb (YaRN implementation)"]
        
        D["forward() method"] --> E["Query/Key/Value\nProjection"]
        E --> F["Compute RoPE\ncos/sin values"]
        F --> G["Apply rotary\npositional embeddings"]
        G --> H["Attention Computation"]
        
        C -.-> F
    end
```

During forward pass:
1. The attention layer projects inputs to query, key, and value vectors
2. The YaRN module computes scaled position embeddings
3. `apply_rotary_pos_emb()` applies the rotations to query and key vectors
4. The rotated vectors are used in attention computation

Sources: [scaled_rope/modeling_llama_yarn.py:432-615]()

## Performance Implications

YaRN enables significant context window extension with minimal performance degradation:

| Approach | Max Context | Performance at Long Context |
|----------|-------------|---------------------------|
| Base Model | 2K-8K | Degrades beyond training context |
| Linear Scaling | 16K-32K | Significant degradation |
| NTK Scaling | 16K-32K | Moderate degradation |
| YaRN | 32K-128K | Minimal degradation |

The mathematical foundations of YaRN allow it to maintain better performance than other scaling methods by:

1. Preserving precision in the important low-frequency components
2. Enabling extrapolation for high-frequency components
3. Compensating for scaling effects with magnitude adjustment

Sources: [README.md:11-44]()

## Supported Model Architectures

YaRN has been applied to several model architectures:

```mermaid
flowchart TD
    subgraph "YaRN-Extended Models"
        A["YaRN Integration"] --> B["LLaMA-2\nModels"]
        A --> C["Mistral\nModels"]
        A --> D["SOLAR\nModels"]
        
        B --> B1["7B (64K/128K)"]
        B --> B2["13B (64K/128K)"]
        B --> B3["70B (32K)"]
        
        C --> C1["7B (64K/128K)"]
        
        D --> D1["10.7B (32K/64K)"]
    end
```

Sources: [README.md:11-44]()

## Summary

YaRN provides an innovative approach to extending the context window of transformer-based language models, particularly LLaMA, Mistral, and SOLAR models. By selectively applying different scaling strategies to different frequency components of position embeddings, YaRN achieves better performance in handling long contexts compared to other methods like linear or NTK scaling. The implementation includes static and dynamic variants, with configuration options to fine-tune the behavior based on specific requirements.

---

# Page: YaRN RoPE Implementation

# YaRN RoPE Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [scaled_rope/configuration_llama.py](scaled_rope/configuration_llama.py)
- [scaled_rope/modeling_llama_together_yarn.py](scaled_rope/modeling_llama_together_yarn.py)
- [scaled_rope/modeling_llama_yarn.py](scaled_rope/modeling_llama_yarn.py)
- [train.sh](train.sh)
- [truncate.py](truncate.py)

</details>



This document details the implementation of YaRN (Yet another RoPE extensioN) in the codebase, a technique for efficiently extending the context window of large language models. YaRN modifies the Rotary Position Embeddings (RoPE) to allow models to handle sequences much longer than they were originally trained on. For information about the overall model architecture, see [Model Architecture](#2.2).

## Introduction to RoPE and YaRN

Rotary Position Embeddings (RoPE) encode positional information by applying rotation matrices to query and key vectors in the attention mechanism. The rotation angle depends on the position and frequency, which creates a position-dependent transformation that allows the model to capture relative positions.

YaRN extends RoPE by using a hybrid approach that combines interpolation and extrapolation of positional frequencies, enabling the model to handle sequences far beyond its original training length while maintaining performance.

```mermaid
flowchart LR
    subgraph "Position Encoding Methods"
        A["Standard RoPE"] --> |"Limited to Training Length"| B["8K tokens"]
        C["YaRN RoPE"] --> |"Maintains Performance"| D["Up to 128K tokens"]
    end
    
    style C stroke:#000,stroke-width:2px
    style D stroke:#000,stroke-width:2px
```

Sources: [scaled_rope/modeling_llama_yarn.py:228-284](), [scaled_rope/modeling_llama_yarn.py:286-348]()

## YaRN Implementation Architecture

YaRN is implemented through two main classes that extend rotary embeddings:

```mermaid
classDiagram
    class LlamaRotaryEmbedding {
        +dim
        +max_position_embeddings
        +base
        +inv_freq
        +_set_cos_sin_cache()
        +forward()
    }
    
    class LlamaYaRNScaledRotaryEmbedding {
        +dim
        +max_position_embeddings
        +base
        +scale
        +original_max_position_embeddings
        +extrapolation_factor
        +attn_factor
        +beta_fast
        +beta_slow
        +yarn()
        +forward()
    }
    
    class LlamaDynamicYaRNScaledRotaryEmbedding {
        +yarn(scale, device)
        +forward()
    }
    
    LlamaRotaryEmbedding <|-- LlamaYaRNScaledRotaryEmbedding
    LlamaYaRNScaledRotaryEmbedding <|-- LlamaDynamicYaRNScaledRotaryEmbedding
```

The implementation includes helper functions for scaling calculations:

1. `_yarn_find_correction_dim`: Inverse dimension formula
2. `_yarn_find_correction_range`: Finds dimension range bounds
3. `_yarn_linear_ramp_mask`: Creates a mask for transitioning
4. `_yarn_get_mscale`: Computes magnitude scaling factor

Sources: [scaled_rope/modeling_llama_yarn.py:102-115](), [scaled_rope/modeling_llama_yarn.py:228-284](), [scaled_rope/modeling_llama_yarn.py:286-348]()

## YaRN Algorithm Workflow

The core of YaRN's functionality is implemented in the `yarn()` method, which calculates the interpolation and extrapolation factors for position frequencies.

```mermaid
flowchart TB
    A["Input: Position Frequencies"] --> B["Calculate Interpolation\nand Extrapolation Frequencies"]
    B --> C["Find Correction Range\n(beta_fast, beta_slow)"]
    C --> D["Create Linear Ramp Mask\nfor Transition"]
    D --> E["Combine Frequencies\nusing Mask"]
    E --> F["Apply Magnitude Scaling\n(mscale)"]
    F --> G["Output: Modified\nFrequencies and Scale"]
    
    subgraph "Key Functions"
        H["_yarn_find_correction_range()"]
        I["_yarn_linear_ramp_mask()"]
        J["_yarn_get_mscale()"]
    end
    
    C -.-> H
    D -.-> I
    F -.-> J
```

Sources: [scaled_rope/modeling_llama_yarn.py:273-283](), [scaled_rope/modeling_llama_yarn.py:338-348]()

## Mathematical Foundation

YaRN uses a combination of interpolation and extrapolation of position frequencies to extend context length. The mathematical formulation implements two key insights:

1. **Frequency Interpolation/Extrapolation**: YaRN interpolates position frequencies for most dimensions and extrapolates for low-frequency dimensions.

2. **Magnitude Scaling**: A logarithmic scaling factor preserves the original norm of rotations.

The core calculations:

```
inv_freq_interpolation = 1.0 / (scale * pos_freqs)
inv_freq_extrapolation = 1.0 / pos_freqs
inv_freq = inv_freq_interpolation * (1 - mask) + inv_freq_extrapolation * mask
mscale = 0.1 * log(scale) + 1.0
```

Where `mask` is determined by the correction range based on `beta_fast` and `beta_slow` parameters.

Sources: [scaled_rope/modeling_llama_yarn.py:273-283](), [scaled_rope/modeling_llama_yarn.py:338-348](), [scaled_rope/modeling_llama_yarn.py:102-115]()

## Key Parameters

YaRN is controlled by several important parameters:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `scale` | Main scaling factor | Varies by model (typically 2-32) |
| `original_max_position_embeddings` | Original model's context window | 2048 (for LLaMA-2) |
| `extrapolation_factor` | Controls extrapolation strength | 1 |
| `attn_factor` | Adjusts magnitude scaling | 1 |
| `beta_fast` | Fast frequency correction threshold | 32 |
| `beta_slow` | Slow frequency correction threshold | 1 |

These parameters control the balance between interpolation and extrapolation across different frequency dimensions.

Sources: [scaled_rope/modeling_llama_yarn.py:228-237](), [scaled_rope/modeling_llama_yarn.py:286-297](), [scaled_rope/configuration_llama.py:180-188]()

## Integration in the Model

YaRN is integrated into the model through the attention mechanism. The `LlamaAttention` class initializes the appropriate rotary embedding based on the configuration.

```mermaid
flowchart TB
    subgraph "Model Initialization"
        A["LlamaConfig\nrope_scaling Parameter"] --> B["LlamaAttention._init_rope()"]
        B --> C{"Scaling Type?"}
        C -->|"yarn"| D["LlamaYaRNScaledRotaryEmbedding"]
        C -->|"dynamic-yarn"| E["LlamaDynamicYaRNScaledRotaryEmbedding"]
        C -->|"linear"| F["LlamaLinearScalingRotaryEmbedding"]
        C -->|"dynamic"| G["LlamaDynamicNTKScalingRotaryEmbedding"]
    end
    
    subgraph "Attention Forward Pass"
        H["LlamaAttention.forward()"] --> I["rotary_emb.forward()"]
        I --> J["apply_rotary_pos_emb()"]
        J --> K["Attention Calculation"]
    end
```

The selection of the rotary embedding type and its initialization is controlled by the `rope_scaling` parameter in the LlamaConfig:

```python
rope_scaling = {
    "type": "yarn",  # or "dynamic-yarn"
    "factor": 16,    # scaling factor
    "original_max_position_embeddings": 2048
}
```

Sources: [scaled_rope/modeling_llama_yarn.py:432-508](), [scaled_rope/configuration_llama.py:165-188](), [scaled_rope/modeling_llama_yarn.py:510-615]()

## Standard vs Dynamic YaRN

YaRN is implemented in two variants:

1. **Standard YaRN** (`LlamaYaRNScaledRotaryEmbedding`): Uses a fixed scaling factor.
2. **Dynamic YaRN** (`LlamaDynamicYaRNScaledRotaryEmbedding`): Dynamically adjusts the scaling factor based on the input sequence length.

Dynamic YaRN is particularly useful for models that need to handle varying context lengths efficiently.

```mermaid
flowchart LR
    A["Input Sequence"] --> B{"Sequence Length > Cached Length?"}
    B -->|"Yes"| C["Update cos/sin Cache"]
    B -->|"No"| D["Use Existing Cache"]
    
    subgraph "Standard YaRN"
        C --> E["Fixed Scaling Factor"]
    end
    
    subgraph "Dynamic YaRN"
        C --> F["Calculate scale = seq_len / original_length"]
        F --> G["Recompute inv_freq and mscale"]
    end
```

Sources: [scaled_rope/modeling_llama_yarn.py:228-284](), [scaled_rope/modeling_llama_yarn.py:286-348](), [scaled_rope/modeling_llama_yarn.py:493-506]()

## Correction Range Mechanism

One of YaRN's key innovations is the selective application of interpolation vs. extrapolation across different frequency dimensions. This is controlled by the correction range.

```mermaid
flowchart TB
    A["Input: beta_fast, beta_slow"] --> B["_yarn_find_correction_range()"]
    B --> C["Find Dimension Thresholds\n(low, high)"]
    C --> D["_yarn_linear_ramp_mask()"]
    D --> E["Create Smooth Transition Mask\nbetween Dimensions"]
    E --> F["Apply to Position Frequencies"]
    
    subgraph "Dimension vs. Frequency Map"
        G["Lower Dimensions\n(Higher Frequencies)\n→ Interpolation"] 
        H["Transition Region"]
        I["Higher Dimensions\n(Lower Frequencies)\n→ Extrapolation"]
    end
    
    F --> G
    F --> H
    F --> I
```

The correction range is calculated based on the `beta_fast` and `beta_slow` parameters, which determine which dimensions use interpolation versus extrapolation.

Sources: [scaled_rope/modeling_llama_yarn.py:102-115](), [scaled_rope/modeling_llama_yarn.py:273-283](), [scaled_rope/modeling_llama_yarn.py:338-348]()

## YaRN vs. Other Scaling Methods

The codebase implements several RoPE scaling methods for comparison:

| Method | Class | Characteristics |
|--------|-------|-----------------|
| Standard RoPE | `LlamaRotaryEmbedding` | No scaling, limited to training context length |
| Linear Scaling | `LlamaLinearScalingRotaryEmbedding` | Uniform scaling across all frequencies, simple but loses performance at long contexts |
| NTK Scaling | `LlamaDynamicNTKScalingRotaryEmbedding` | Dynamic scaling based on Neural Tangent Kernel, better than linear but still has limitations |
| YaRN | `LlamaYaRNScaledRotaryEmbedding` | Hybrid interpolation/extrapolation, best performance at very long contexts |
| Dynamic YaRN | `LlamaDynamicYaRNScaledRotaryEmbedding` | Adapts YaRN scaling based on sequence length |

The training script (`train.sh`) includes examples of training models with different scaling methods for comparison.

Sources: [scaled_rope/modeling_llama_yarn.py:147-227](), [scaled_rope/modeling_llama_yarn.py:228-348](), [train.sh:37-58]()

## Usage in Training

The YaRN method is used in the training pipeline through the `finetune.py` script, controlled by parameters like `--scaling-type` and `--scaling-factor`. The training script shows examples of different configurations:

```mermaid
flowchart LR
    A["Base Model\n(e.g., LLaMA-2-7b)"] --> B["finetune.py with YaRN"]
    B --> C["First Stage: 64K context"]
    C --> D["Second Stage: 128K context"]
    
    subgraph "YaRN Parameters"
        E["--scaling-type yarn"]
        F["--scaling-factor 16"]
        G["--max-position-embeddings 16384"]
    end
    
    B -.-> E
    B -.-> F
    B -.-> G
```

The training process typically involves:
1. Starting from a base model (LLaMA, Mistral, SOLAR)
2. Fine-tuning with a moderate scaling factor (e.g., 8 for 64K context)
3. Optionally, further fine-tuning with a larger scaling factor (e.g., 16-32 for 128K context)

Sources: [train.sh:1-84](), [scaled_rope/configuration_llama.py:165-188]()

## Flash Attention Implementation

The repository also includes an optimized implementation of YaRN using Flash Attention v2, found in `modeling_llama_together_yarn.py`. This implementation provides the same algorithmic functionality but with significant speed improvements, especially for long sequences.

The Flash Attention version uses the `FlashYaRNRotaryEmbedding` class, which follows the same principles as `LlamaYaRNScaledRotaryEmbedding` but is adapted to work with Flash Attention's optimized kernels.

Sources: [scaled_rope/modeling_llama_together_yarn.py:116-187](), [scaled_rope/modeling_llama_together_yarn.py:92-115]()

## Conclusion

YaRN RoPE is a powerful technique for extending the context window of language models that combines:

1. **Selective scaling**: Using interpolation for high frequencies and extrapolation for low frequencies
2. **Magnitude correction**: Preserving the norm of rotations with logarithmic scaling
3. **Dynamic adaptation**: Optional dynamic scaling based on input sequence length

The implementation allows models like LLaMA, Mistral, and SOLAR to effectively handle sequences up to 128K tokens in length while maintaining performance, far beyond their original training context windows of 2-4K tokens.

For details on how to use these extended models in inference or further fine-tuning, see the [Evaluation Framework](#4) and [Training Pipeline](#3) documentation.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paper/yarn.pdf](paper/yarn.pdf)
- [requirements.txt](requirements.txt)
- [scaled_rope/configuration_llama.py](scaled_rope/configuration_llama.py)
- [scaled_rope/modeling_llama_yarn.py](scaled_rope/modeling_llama_yarn.py)

</details>



This page documents the model architecture incorporating YaRN (Yet another RoPE extension) for context window extension. It focuses on how YaRN modifies base models like LLaMA, Mistral, and SOLAR to support significantly longer context windows while maintaining performance. For implementation details of YaRN's approach to RoPE scaling, see [YaRN RoPE Implementation](#2.1).

## Overview of YaRN's Architecture Integration

YaRN extends transformer-based language models by modifying their position encoding mechanism to handle longer sequences. It primarily focuses on the Rotary Position Embedding (RoPE) component while maintaining the overall transformer architecture.

```mermaid
graph TD
    subgraph "Base Transformer Architecture"
        A["Transformer Layers"] --> B["Self-Attention"]
        A --> C["Feed-Forward Networks"]
        B --> D["Standard RoPE"]
    end

    subgraph "YaRN Extended Architecture"
        A2["Transformer Layers"] --> B2["Self-Attention"]
        A2 --> C2["Feed-Forward Networks"]
        B2 --> D2["YaRN-Modified RoPE"]
    end

    D2 --> E["LlamaYaRNScaledRotaryEmbedding"]
    D2 --> F["LlamaDynamicYaRNScaledRotaryEmbedding"]
    
    G["Context Extension"] --> H["8K → Up to 128K"]
    D2 --> G
```

Sources: [scaled_rope/modeling_llama_yarn.py:228-349](), [README.md:1-45]()

## Rotary Embedding Implementations

YaRN provides several implementations of rotary embeddings, each with different scaling strategies to extend the context window.

```mermaid
classDiagram
    class LlamaRotaryEmbedding {
        +dim
        +max_position_embeddings
        +base
        +_set_cos_sin_cache()
        +forward()
    }
    
    class LlamaLinearScalingRotaryEmbedding {
        +scaling_factor
        +_set_cos_sin_cache()
    }
    
    class LlamaDynamicNTKScalingRotaryEmbedding {
        +scaling_factor
        +_set_cos_sin_cache()
    }
    
    class LlamaYaRNScaledRotaryEmbedding {
        +scale
        +original_max_position_embeddings
        +extrapolation_factor
        +attn_factor
        +beta_fast
        +beta_slow
        +yarn()
        +forward()
    }
    
    class LlamaDynamicYaRNScaledRotaryEmbedding {
        +original_max_position_embeddings
        +extrapolation_factor
        +attn_factor
        +beta_fast
        +beta_slow
        +yarn()
        +forward()
    }
    
    LlamaRotaryEmbedding <|-- LlamaLinearScalingRotaryEmbedding
    LlamaRotaryEmbedding <|-- LlamaDynamicNTKScalingRotaryEmbedding
    LlamaRotaryEmbedding <.. LlamaYaRNScaledRotaryEmbedding
    LlamaRotaryEmbedding <.. LlamaDynamicYaRNScaledRotaryEmbedding
```

Sources: [scaled_rope/modeling_llama_yarn.py:147-349]()

### YaRN RoPE Variants

YaRN offers two main variants of RoPE scaling:

1. **Standard YaRN Scaling** (`LlamaYaRNScaledRotaryEmbedding`): Uses fixed scaling for the entire sequence.
2. **Dynamic YaRN Scaling** (`LlamaDynamicYaRNScaledRotaryEmbedding`): Adjusts scaling based on the current sequence length.

Both variants implement the `yarn()` method which applies the YaRN scaling technique to the position frequencies:

```
YaRN scaling = position_freqs interpolation * (1 - freq_mask) + position_freqs extrapolation * freq_mask
```

The method combines interpolation and extrapolation techniques with a linear ramp mask based on frequency ranges to achieve better scaling across different context lengths.

Sources: [scaled_rope/modeling_llama_yarn.py:228-349]()

## Attention Implementation

YaRN supports multiple attention implementations to optimize for different hardware and use cases.

```mermaid
graph TD
    A["LlamaAttention"] --> B["_init_rope()"]
    A --> C["forward()"]
    
    B --> D["Selects RoPE Implementation"]
    D --> D1["Standard RoPE"]
    D --> D2["Linear Scaling RoPE"]
    D --> D3["Dynamic NTK Scaling RoPE"]
    D --> D4["YaRN Scaling RoPE"]
    D --> D5["Dynamic YaRN Scaling RoPE"]
    
    E["LLAMA_ATTENTION_CLASSES"] --> E1["eager: LlamaAttention"]
    E --> E2["flash_attention_2: LlamaFlashAttention2"]
    E --> E3["sdpa: LlamaSdpaAttention"]
    
    F["LlamaDecoderLayer"] --> |"Uses"| E
```

Sources: [scaled_rope/modeling_llama_yarn.py:432-906](), [scaled_rope/modeling_llama_yarn.py:909-913]()

The model supports three attention implementations:

1. **Standard Attention** (`LlamaAttention`): The default implementation.
2. **Flash Attention 2** (`LlamaFlashAttention2`): Optimized implementation using Flash Attention for faster training and inference.
3. **Scaled Dot-Product Attention** (`LlamaSdpaAttention`): Uses PyTorch's SDPA implementation for better performance.

All three implementations share the ability to use YaRN by selecting the appropriate rotary embedding in the `_init_rope()` method.

Sources: [scaled_rope/modeling_llama_yarn.py:468-508]()

## Model Structure

The overall model structure follows the standard LLaMA architecture with the YaRN modification integrated at the rotary embedding level.

```mermaid
flowchart TD
    A["LlamaForCausalLM"] --> B["LlamaModel"]
    B --> C["Embedding Layer"]
    B --> D["Transformer Layers"]
    D --> E["LlamaDecoderLayer"]
    E --> F["Self-Attention"]
    E --> G["Feed-Forward Network"]
    F --> H["RoPE Selection"]
    H --> I["YaRN RoPE"]
    F --> J["K/Q/V Projections"]
    F --> K["Attention Matrix Computation"]
    
    subgraph "YaRN Integration Point"
        H --> I
    end
```

Sources: [scaled_rope/modeling_llama_yarn.py:1105-1298]()

### Forward Pass Flow

During the forward pass:

1. Input tokens are embedded using `embed_tokens`
2. Position IDs are generated (if not provided)
3. For each decoder layer:
   - Input is normalized using `LlamaRMSNorm`
   - Self-attention is computed
   - Within self-attention:
     - Query, key, and value projections are computed
     - **YaRN-modified RoPE** is applied to keys and queries
     - Attention scores are computed and used to weight values
   - Residual connection is applied
   - Feed-forward network processes the result
   - Another residual connection is applied
4. Final normalization is performed

Sources: [scaled_rope/modeling_llama_yarn.py:1136-1265]()

## Configuration Options

YaRN's behavior is controlled through the `rope_scaling` configuration option in `LlamaConfig`. This allows specifying which scaling method to use and its parameters.

```python
# Example YaRN configuration
rope_scaling = {
    "type": "yarn",  # or "dynamic-yarn"
    "factor": 8.0,   # scaling factor (e.g., 8 for 8x context extension)
    "original_max_position_embeddings": 2048  # original model context length
}
```

The configuration validates the rope_scaling parameters to ensure they are valid:

| Parameter | Description | Valid Values |
|-----------|-------------|--------------|
| `type` | The scaling method | "linear", "dynamic", "yarn", "dynamic-yarn" |
| `factor` | Scaling factor | Float > 1.0 |
| `original_max_position_embeddings` | Original context size | Integer (required for "yarn" and "dynamic-yarn") |

Sources: [scaled_rope/configuration_llama.py:111-188]()

## Key Implementation Components

The key components that enable YaRN's functionality are:

1. **Helper Functions**:
   - `_yarn_find_correction_dim`: Finds dimension based on rotations
   - `_yarn_find_correction_range`: Computes dimension range for scaling
   - `_yarn_linear_ramp_mask`: Creates a mask for interpolation
   - `_yarn_get_mscale`: Calculates magnitude scaling

2. **YaRN Classes**:
   - `LlamaYaRNScaledRotaryEmbedding`: Main implementation with fixed scaling
   - `LlamaDynamicYaRNScaledRotaryEmbedding`: Dynamically adjusts scaling based on sequence length

3. **Rotation Application**:
   - `apply_rotary_pos_emb`: Applies rotary embedding to query and key tensors

Sources: [scaled_rope/modeling_llama_yarn.py:102-126](), [scaled_rope/modeling_llama_yarn.py:228-349](), [scaled_rope/modeling_llama_yarn.py:358-383]()

## Integration with Different Model Types

While the implementation shown is for LLaMA models, the YaRN technique is architecture-agnostic and can be applied to other models like Mistral and SOLAR, as long as they use rotary position embeddings.

```mermaid
graph LR
    A["Base Model Types"] --> B["LLaMA"]
    A --> C["Mistral"]
    A --> D["SOLAR"]
    
    E["YaRN Implementation"] --> F["LlamaYaRNScaledRotaryEmbedding"]
    E --> G["LlamaDynamicYaRNScaledRotaryEmbedding"]
    
    B --> |"can use"| E
    C --> |"can use"| E
    D --> |"can use"| E
    
    H["Context Window Sizes"] --> I["8K (Original)"]
    H --> J["32K (YaRN)"]
    H --> K["64K (YaRN)"]
    H --> L["128K (YaRN)"]
```

Sources: [README.md:10-44]()

## Summary

The YaRN model architecture maintains the overall structure of the base transformer models (LLaMA, Mistral, SOLAR) while modifying the rotary position embeddings to efficiently scale to much longer context windows. This approach requires minimal changes to the model itself, making it a relatively lightweight adaptation that preserves the performance characteristics of the original model while significantly extending its context window capability.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)
- [paper/yarn.pdf](paper/yarn.pdf)
- [scaled_rope/modeling_llama_together_yarn.py](scaled_rope/modeling_llama_together_yarn.py)
- [train.sh](train.sh)
- [truncate.py](truncate.py)

</details>



## Purpose and Scope

The Training Pipeline describes the process of fine-tuning large language models (LLMs) with YaRN (Yet another RoPE extension) to extend their context windows. This document covers the workflow, components, and configurations used to train context-extended models like Llama-2, Mistral, and SOLAR with YaRN.

This page focuses on the training process itself. For information about the core YaRN implementation details, see [YaRN RoPE Implementation](#2.1).

## Training Pipeline Overview

```mermaid
flowchart TD
    A["Base Model"] --> B["Prepare Training Environment"]
    B --> C["Dataset Loading & Processing"]
    C --> D["Apply YaRN Configuration"]
    D --> E["Training Loop"]
    E --> F["Save Context-Extended Model"]

    subgraph "Training Configuration"
        G["Accelerate/DeepSpeed Setup"]
        H["Set Scaling Parameters"]
        I["LoRA (optional)"]
        J["Optimizer & Scheduler"]
    end

    B -.-> G
    B -.-> H
    B -.-> I
    B -.-> J
```

Sources: [finetune.py:1-294](), [train.sh:1-85]()

## Key Components

### Fine-tuning Script

The training pipeline is primarily implemented in the `finetune.py` script, which provides command-line arguments for configuring all aspects of the training process. The script has the following main phases:

1. **Environment setup**: Initializing Accelerate for distributed training
2. **Model loading**: Loading the base model with YaRN-modified architecture 
3. **Dataset processing**: Loading and preparing training data
4. **Training setup**: Configuring optimizers, schedulers, and optional LoRA
5. **Training loop**: Running the fine-tuning process
6. **Model saving**: Saving the final model with extended context abilities

Sources: [finetune.py:28-258]()

### Supported Architectures

The training pipeline supports multiple model architectures:

```mermaid
flowchart LR
    A["Model Architecture"] --> B["LLaMA"]
    A --> C["Mistral"]
    
    B --> B1["LlamaForCausalLM"]
    B --> B2["LlamaConfig"]
    B --> B3["Default Context: 4096"]
    
    C --> C1["MistralForCausalLM"]
    C --> C2["MistralConfig"]
    C --> C3["Default Context: 8192"]
```

The architecture selection determines which model implementation and configuration classes are used, as well as the original maximum position embeddings value used for RoPE scaling.

Sources: [finetune.py:51-62]()

### RoPE Scaling Configuration

The core of the YaRN training pipeline is the configuration of RoPE scaling, which enables context length extension:

```mermaid
flowchart TD
    A["RoPE Scaling Configuration"] --> B["Type Selection"]
    A --> C["Scaling Factor"]
    A --> D["Original Max Position Embeddings"]
    A --> E["New Max Position Embeddings"]
    
    B --> B1["yarn"]
    B --> B2["linear"]
    B --> B3["ntk"]
    
    C --> C1["Typically 8x to 32x"]
    
    E --> E1["target_length = original_length * scaling_factor"]
```

The model's `rope_scaling` configuration controls how rotary positional embeddings are scaled to enable longer context windows. The example below shows how this is implemented in the `finetune.py` script:

Sources: [finetune.py:64-72]()

### Accelerate and DeepSpeed Integration

The training pipeline uses Accelerate for distributed training and DeepSpeed for memory optimization:

```mermaid
flowchart TD
    A["Training Acceleration"] --> B["Accelerate"]
    A --> C["DeepSpeed"]
    
    B --> B1["Multi-GPU Training"]
    B --> B2["Mixed Precision (bf16)"]
    B --> B3["Gradient Accumulation"]
    
    C --> C1["ZeRO Optimization"]
    C --> C2["Memory Efficiency"]
    C --> C3["Large Model Training"]
```

This setup allows training of large models like Llama-2-70b with extended context on limited hardware resources.

Sources: [finetune.py:37-48](), [finetune.py:136-153]()

### Parameter-Efficient Fine-tuning

The pipeline supports LoRA (Low-Rank Adaptation) for parameter-efficient fine-tuning:

```mermaid
flowchart TD
    A["LoRA Setup"] --> B["Target Modules"]
    A --> C["Configuration"]
    
    B --> B1["find_all_linear_names()"]
    
    C --> C1["LoraConfig"]
    C1 --> C2["r=16"]
    C1 --> C3["lora_alpha=64"]
    C1 --> C4["lora_dropout=0.05"]
```

When LoRA is enabled, only a small number of parameters are trained, making the fine-tuning process more efficient for large models.

Sources: [finetune.py:15-25](), [finetune.py:127-134]()

## Dataset Processing

The pipeline consumes datasets in a specific format that contains tokenized text data:

```mermaid
flowchart TD
    A["Dataset Loading"] --> B["HuggingFace Datasets"]
    B --> C["Tokenized Text Data"]
    C --> D["Process Dataset"]
    
    D --> E["Verify Required Fields"]
    E --> F["Add Labels if Missing"]
    F --> G["Add Attention Mask if Missing"]
    G --> H["Truncate if Requested"]
    
    I["Training Dataset"] --> I1["input_ids"]
    I --> I2["attention_mask"]
    I --> I3["labels"]
```

The dataset used for training contains pre-tokenized text, with each sample needing:
- `input_ids`: Tokenized input text
- `labels`: Typically identical to input_ids for language modeling
- `attention_mask`: Indicates which tokens to attend to

If any of these fields are missing, the pipeline adds them automatically.

Sources: [finetune.py:89-119](), [finetune.py:120-125]()

## Training Process

The training loop proceeds as follows:

```mermaid
flowchart TD
    A["Training Loop"] --> B["Batch Loading"]
    B --> C["Forward Pass"]
    C --> D["Loss Calculation"]
    D --> E["Backward Pass"]
    E --> F["Optimizer Step"]
    
    subgraph "Optional Features"
        G["Gradient Clipping"]
        H["Sliding Window Attention"]
        I["Checkpointing"]
        J["Loss Logging"]
    end
    
    E -.-> G
    B -.-> H
    F -.-> I
    F -.-> J
```

The training loop has several notable features:
1. **Sliding window attention scheduling**: Optionally changes the sliding window size during training
2. **Gradient accumulation**: Specified via `gradient_accumulate_every` parameter
3. **Checkpointing**: Saves model at specified intervals
4. **Loss logging**: Tracks training progress, optionally to a file or Weights & Biases

Sources: [finetune.py:192-232]()

### Model Saving

After training is complete, the model is saved with its extended context capabilities:

```mermaid
flowchart TD
    A["Model Saving"] --> B["Wait for All Processes"]
    B --> C["Get State Dict"]
    C --> D["Save with Hugging Face Methods"]
    
    C --> C1["DeepSpeed State Dict"]
    C --> C2["FSDP State Dict"]
```

The saving process handles different distributed training strategies, ensuring that the model is properly consolidated before saving.

Sources: [finetune.py:237-257]()

## Training Commands

The `train.sh` script demonstrates common training commands for various model sizes and context lengths. Here's a table of the key training scenarios:

| Model | Target Context | Command Parameters | Notes |
|-------|---------------|-------------------|-------|
| Llama-2-7b | 64K | `--model NousResearch/Llama-2-7b-hf --scaling-factor 16` | Base training |
| Llama-2-7b | 128K | `--model output/yarn-7b-64k --scaling-factor 32` | Continue from 64K model |
| Llama-2-13b | 64K | `--model NousResearch/Llama-2-13b-hf --scaling-factor 16` | Base training |
| Llama-2-70b | 32K | `--model NousResearch/Llama-2-70b-hf --scaling-factor 8 --learning-rate 0.00001 --lr-schedule constant` | Lower learning rate for larger model |
| Mistral-7b | 64K | `--model mistralai/Mistral-7B-v0.1 --architecture mistral --scaling-factor 8 --max-position-embeddings 16384 --sliding-window-attention-schedule 65536` | Using sliding window attention |

This training approach follows a progressive extension strategy, where models can be trained first to an intermediate context length (e.g., 64K) and then further extended (e.g., to 128K).

Sources: [train.sh:5-85]()

## Truncation Utility

The training pipeline includes a utility script for truncating datasets to a specified length:

```mermaid
flowchart LR
    A["truncate.py"] --> B["Load Dataset"]
    B --> C["Truncate Samples"]
    C --> D["Save Truncated Dataset"]
    
    C --> C1["Truncate input_ids"]
    C --> C2["Truncate labels"]
    C --> C3["Truncate attention_mask"]
```

This utility is used in the ablation studies to create datasets of specific lengths for comparing different scaling methods.

Sources: [truncate.py:1-22](), [train.sh:37-38]()

## Training Datasets

The training pipeline primarily uses two datasets:

1. **Books dataset** (`emozilla/pg_books-tokenized-bos-eos-chunked-65536`): Used for Llama models
2. **Long-Data-Collections** (`emozilla/yarn-train-tokenized-16k-mistral`): Used for Mistral models

These datasets contain long-context documents that are suitable for training the models to handle extended context lengths.

Sources: [train.sh:32-33](), [train.sh:68-70](), [finetune.py:280-281]()

---

# Page: Fine-tuning Script

# Fine-tuning Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune.py](finetune.py)

</details>



## Purpose

This document explains the fine-tuning script (`finetune.py`) used to extend the context window of language models using YaRN (Yet another RoPE extension). The script enables efficient fine-tuning of LLaMA and Mistral models to process much longer contexts than their original design, using various RoPE scaling techniques including YaRN.

For information about the underlying YaRN RoPE implementation, see [YaRN RoPE Implementation](#2.1). For details on training configuration options, see [Training Configuration](#3.2).

## Script Overview

The `finetune.py` script provides a comprehensive fine-tuning pipeline that supports:

- Fine-tuning pre-trained LLaMA and Mistral models with extended context windows
- Multiple RoPE scaling strategies (yarn, linear, ntk)
- Parameter-efficient fine-tuning through LoRA
- Distributed training with DeepSpeed
- Checkpoint saving and resuming capabilities

```mermaid
flowchart TD
    A["finetune.py"] --> B["Model Loading\nand Configuration"]
    A --> C["Dataset Preparation"]
    A --> D["Training Setup"]
    A --> E["Fine-tuning Loop"]
    A --> F["Model Saving"]
    
    B --> B1["Model Architecture Selection\n(LLaMA or Mistral)"]
    B --> B2["RoPE Scaling Configuration\n(type, factor, max positions)"]
    
    C --> C1["Dataset Loading"]
    C --> C2["Data Preprocessing\n(labels, attention masks)"]
    C --> C3["Optional Sequence Truncation"]
    
    D --> D1["Optimizer Configuration"]
    D --> D2["Learning Rate Scheduler"]
    D --> D3["Optional LoRA Setup"]
    D --> D4["DeepSpeed Integration"]
    
    E --> E1["Training Steps with\nGradient Accumulation"]
    E --> E2["Loss Calculation and Logging"]
    E --> E3["Periodic Checkpointing"]
    
    F --> F1["Model State Dictionary Saving"]
    F --> F2["Configuration Saving"]
```

Sources: [finetune.py:28-257]()

## Command-Line Arguments

The script provides numerous configuration options through command-line arguments:

| Category | Arguments | Description |
|----------|-----------|-------------|
| **Model Configuration** | `--model` | HuggingFace model ID or local path (default: "NousResearch/Llama-2-7b-hf") |
| | `--architecture` | Model architecture ("llama" or "mistral", default: "llama") |
| | `--scaling-type` | RoPE scaling type (default: "yarn") |
| | `--scaling-factor` | Context window extension factor (default: 16.0) |
| | `--rope-theta` | Base frequency for RoPE (default: 10000.0) |
| | `--max-position-embeddings` | Maximum position embeddings |
| | `--original-max-position-embeddings` | Original position embeddings of base model |
| **Training Configuration** | `--batch-size` | Batch size per device (default: 1) |
| | `--gradient-accumulate-every` | Gradient accumulation steps (default: 8) |
| | `--learning-rate` | Learning rate (default: 2e-5) |
| | `--max-train-steps` | Maximum training steps (default: 400) |
| | `--warmup-steps` | Learning rate warmup steps (default: 20) |
| | `--lr-schedule` | Learning rate schedule (linear/constant, default: linear) |
| | `--lora` | Enable LoRA fine-tuning |
| | `--deepspeed` | Enable DeepSpeed for distributed training |
| **Dataset Options** | `--dataset` | Dataset to use for fine-tuning |
| | `--truncate` | Truncate sequences to this length |
| | `--num-proc` | Number of preprocessing workers (default: 32) |
| **Output Options** | `--output-dir` | Directory to save the fine-tuned model (required) |
| | `--checkpointing-steps` | Save checkpoint every N steps |
| | `--resume-from-checkpoint` | Resume from a checkpoint |
| | `--wandb` | Weights & Biases project name for logging |
| | `--log-loss` | File to log loss values |

Sources: [finetune.py:261-292]()

## Fine-tuning Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "finetune.py"
    participant Model as "Pre-trained Model"
    participant RoPE as "RoPE Configuration"
    participant Dataset as "Training Dataset"
    participant Trainer as "Training Loop"
    participant Disk as "Storage"
    
    User->>Script: Launch with arguments
    Script->>Model: Load pre-trained model
    Script->>RoPE: Configure YaRN scaling
    Note over RoPE: Sets scaling_type, factor, and original_max_position_embeddings
    Script->>Dataset: Load and prepare data
    Note over Dataset: Add labels if missing, add attention mask if missing, truncate if specified
    
    alt LoRA enabled
        Script->>Model: Apply LoRA configuration
        Note over Model: Target linear layers with r=16, alpha=64
    end
    
    alt DeepSpeed enabled
        Script->>Trainer: Initialize with DeepSpeed
    else
        Script->>Trainer: Initialize with standard setup
    end
    
    loop For each training step
        Trainer->>Model: Forward pass (compute loss)
        Trainer->>Model: Backward pass (compute gradients)
        alt Gradient Sync Step
            Trainer->>Trainer: Log loss
            Trainer->>Trainer: Clip gradients (if enabled)
            Trainer->>Model: Update weights
            Trainer->>Trainer: Update learning rate
            
            alt Checkpoint Step
                Trainer->>Disk: Save checkpoint
            end
        end
    end
    
    Script->>Disk: Save final model
    Script->>User: Return fine-tuned model
```

Sources: [finetune.py:192-235](), [finetune.py:237-257]()

## Key Implementation Components

### 1. Model Loading and RoPE Configuration

The script loads a pre-trained model (LLaMA or Mistral) and configures it for context extension using YaRN:

```mermaid
flowchart TD
    A["Model Loading"] --> B["Architecture Selection"]
    B -->|LLaMA| C1["LlamaForCausalLM\nLlamaConfig"]
    B -->|Mistral| C2["MistralForCausalLM\nMistralConfig"]
    
    C1 --> D["RoPE Configuration"]
    C2 --> D
    
    D --> E["rope_scaling Dictionary"]
    E --> E1["type: yarn/linear/ntk"]
    E --> E2["factor: scaling_factor"]
    E --> E3["original_max_position_embeddings"]
    
    D --> F["max_position_embeddings"]
    F -->|"if not specified"| F1["factor * original_max_position_embeddings"]
    F -->|"if specified"| F2["max_position_embeddings value"]
```

Sources: [finetune.py:51-72]()

### 2. LoRA Implementation

When enabled, the script applies Low-Rank Adaptation (LoRA) for parameter-efficient fine-tuning:

```mermaid
flowchart TD
    A["LoRA Setup"] --> B["find_all_linear_names"]
    B --> C["Identify Target Modules"]
    C --> D["Create LoraConfig"]
    D --> D1["r: 16"]
    D --> D2["lora_alpha: 64"]
    D --> D3["lora_dropout: 0.05"]
    D --> D4["target_modules: all linear layers\nexcept lm_head"]
    D --> E["Apply get_peft_model"]
```

Sources: [finetune.py:15-25](), [finetune.py:127-134]()

### 3. Dataset Preparation

The script handles dataset preparation with several processing steps:

```mermaid
flowchart TD
    A["Dataset Loading"] --> B{Contains\ninput_ids?}
    B -->|Yes| C{Contains\nlabels?}
    B -->|No| Z["Error: input_ids required"]
    
    C -->|No| D["Add labels\n(copy of input_ids)"]
    C -->|Yes| E{Contains\nattention_mask?}
    D --> E
    
    E -->|No| F["Add attention_mask\n(ones of same length)"]
    E -->|Yes| G{Truncation\nenabled?}
    F --> G
    
    G -->|Yes| H["Truncate sequences\nto specified length"]
    G -->|No| I["Create DataLoader"]
    H --> I
```

Sources: [finetune.py:88-125]()

## Usage Examples

### Basic YaRN Fine-tuning

To fine-tune a LLaMA-2-7b model with YaRN scaling to 64K context:

```bash
python finetune.py \
    --model "NousResearch/Llama-2-7b-hf" \
    --architecture llama \
    --scaling-type yarn \
    --scaling-factor 16.0 \
    --output-dir "yarn-llama-2-7b-64k" \
    --batch-size 1 \
    --gradient-accumulate-every 8 \
    --max-train-steps 400 \
    --learning-rate 2e-5
```

### Parameter-Efficient Fine-tuning with LoRA

For memory-efficient fine-tuning using LoRA:

```bash
python finetune.py \
    --model "NousResearch/Llama-2-7b-hf" \
    --architecture llama \
    --scaling-type yarn \
    --scaling-factor 16.0 \
    --output-dir "yarn-llama-2-7b-64k-lora" \
    --batch-size 1 \
    --gradient-accumulate-every 8 \
    --lora \
    --learning-rate 2e-5
```

### Distributed Training with DeepSpeed

For multi-GPU fine-tuning with DeepSpeed:

```bash
python finetune.py \
    --model "NousResearch/Llama-2-7b-hf" \
    --architecture llama \
    --scaling-type yarn \
    --scaling-factor 16.0 \
    --output-dir "yarn-llama-2-7b-64k" \
    --batch-size 1 \
    --gradient-accumulate-every 8 \
    --deepspeed \
    --learning-rate 2e-5
```

## Core Technical Implementation

The context extension happens through RoPE scaling configuration that modifies how the model processes position information:

```python
config.rope_scaling = {
    "type": args.scaling_type,
    "factor": args.scaling_factor,
    "original_max_position_embeddings": original_max_position_embeddings
}
config.rope_theta = args.rope_theta
config.max_position_embeddings = int(args.scaling_factor * original_max_position_embeddings) \
    if not args.max_position_embeddings else args.max_position_embeddings
```

Sources: [finetune.py:65-72]()

The script performs the following key operations:

1. **Model Configuration**: Sets up a model with YaRN-scaled RoPE
2. **Dataset Preparation**: Processes the dataset for fine-tuning
3. **Training Setup**: Configures the optimizer, scheduler, and optional LoRA
4. **Training Loop**: Performs training with gradient accumulation and logging
5. **Model Saving**: Saves the fine-tuned model with extended context capability

Sources: [finetune.py:28-257]()

## Related Components

This fine-tuning script works with YaRN's scaled RoPE implementation in models like LLaMA and Mistral. The actual RoPE scaling mechanisms are implemented in the modeling files (e.g., `modeling_llama_yarn.py`), which define the specialized attention mechanisms for context extension.

Sources: [finetune.py:51-56](), [finetune.py:57-62]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepspeed/zero2.json](deepspeed/zero2.json)
- [deepspeed/zero3.json](deepspeed/zero3.json)
- [deepspeed/zero3_offload.json](deepspeed/zero3_offload.json)
- [scaled_rope/modeling_llama_together_yarn.py](scaled_rope/modeling_llama_together_yarn.py)
- [train.sh](train.sh)
- [truncate.py](truncate.py)

</details>



This page documents the configuration options available for training YaRN-extended models. It covers how to set up training parameters, DeepSpeed integration, and how to configure models for different context lengths. For information about the fine-tuning script implementation details, see [Fine-tuning Script](#3.1).

## Overview of Training Configuration

Training a YaRN-extended model requires configuring several key parameters that control model architecture, context length, and training behavior. The YaRN repository provides a flexible configuration system that allows training various model sizes (7B, 13B, 70B) with different context window sizes (64K, 128K, etc.).

```mermaid
flowchart TD
    A["Training Configuration"] --> B["Model Selection"]
    A --> C["Context Window Configuration"]
    A --> D["Training Parameters"]
    A --> E["DeepSpeed Configuration"]
    
    B --> B1["Base Model Selection"]
    B --> B2["Architecture Type<br>(LLaMA, Mistral, SOLAR)"]
    
    C --> C1["Scaling Type<br>(YaRN, Linear, NTK)"]
    C --> C2["Scaling Factor"]
    C --> C3["Max Position Embeddings"]
    C --> C4["Sliding Window Attention"]
    
    D --> D1["Learning Rate"]
    D --> D2["LR Schedule"]
    D --> D3["Max Train Steps"]
    D --> D4["Dataset Selection"]
    D --> D5["Seed"]
    
    E --> E1["Zero Stage<br>(2, 3, 3+Offload)"]
    E --> E2["Precision<br>(FP16, BF16)"]
    E --> E3["Gradient Accumulation"]
    E --> E4["Batch Size Configuration"]
```

Sources: [train.sh:1-85](), [deepspeed/zero2.json:1-47](), [deepspeed/zero3.json:1-50](), [deepspeed/zero3_offload.json:1-50]()

## Basic Training Configuration Examples

The YaRN training pipeline offers typical configuration patterns for extending context windows of different models. Here are common examples from the repository:

### Training LLaMA-2-7B with 64K Context

```bash
accelerate launch finetune.py \
    --output-dir output/yarn-7b-64k \
    --model NousResearch/Llama-2-7b-hf
```

### Extending to 128K Context

```bash
accelerate launch finetune.py \
    --output-dir output/yarn-7b-128k \
    --model output/yarn-7b-64k \
    --max-train-steps 200 \
    --scaling-factor 32 \
    --seed 31337
```

### Training Mistral-7B with 64K Context

```bash
accelerate launch finetune.py \
    --output-dir output/yarn-mistral-7b-64k \
    --model mistralai/Mistral-7B-v0.1 \
    --architecture mistral \
    --scaling-factor 8 \
    --max-position-embeddings 16384 \
    --dataset emozilla/yarn-train-tokenized-16k-mistral \
    --sliding-window-attention-schedule 65536 \
    --lr-schedule constant \
    --learning-rate 0.000001 \
    --max-train-steps 1000
```

Sources: [train.sh:5-72]()

## Key Configuration Parameters

The training configuration in YaRN involves several key parameters that control different aspects of the training process:

### Model Selection Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `--model` | Path or HuggingFace ID of the base model | `NousResearch/Llama-2-7b-hf`, `mistralai/Mistral-7B-v0.1` |
| `--architecture` | Model architecture type | `llama` (default), `mistral` |
| `--output-dir` | Directory to save the trained model | `output/yarn-7b-64k` |

### Context Window Extension Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `--scaling-type` | RoPE scaling method | `yarn` (default), `linear`, `ntk` |
| `--scaling-factor` | Factor by which to scale the context window | `2`, `8`, `16`, `32` |
| `--max-position-embeddings` | Maximum sequence length the base model was trained on | `4096`, `16384` |
| `--sliding-window-attention-schedule` | Value to use for sliding window attention | `65536`, `131072` |
| `--rope-theta` | Base used in RoPE embeddings | `10000` (default), `20000` |

### Training Process Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `--learning-rate` | Learning rate for optimizer | `0.00001`, `0.000001` |
| `--lr-schedule` | Learning rate schedule | `cosine` (default), `constant` |
| `--max-train-steps` | Maximum number of training steps | `200`, `500`, `1000` |
| `--dataset` | HuggingFace dataset ID or local path | `emozilla/yarn-train-tokenized-16k-mistral` |
| `--seed` | Random seed for reproducibility | `31337` |

Sources: [train.sh:5-85]()

## Scaling Configuration Relationship

The relationship between scaling parameters and context window extension is shown in the diagram below:

```mermaid
graph LR
    A["Base Model<br>Context Length"] --> B["YaRN Extension Process"]
    C["Scaling Factor"] --> B
    D["Scaling Type"] --> B
    E["Max Position Embeddings"] --> B
    
    B --> F["Extended Context Length"]
    
    subgraph "Example: LLaMA-2 7B"
        G["Base Context: 4K"] --> H["YaRN with scaling_factor=16"] --> I["64K Context"]
        I --> J["YaRN with scaling_factor=32"] --> K["128K Context"]
    end
    
    subgraph "Example: Mistral 7B"
        L["Base Context: 8K"] --> M["YaRN with scaling_factor=8"] --> N["64K Context"]
        N --> O["YaRN with scaling_factor=16"] --> P["128K Context"]
    end
```

Sources: [train.sh:5-85](), [scaled_rope/modeling_llama_together_yarn.py:117-236]()

## Dataset Configuration

YaRN training relies on properly formatted datasets. The repository includes a utility script for truncating datasets to specific sequence lengths:

```mermaid
flowchart LR
    A["Original Dataset"] --> B["truncate.py"]
    B --> C["Truncated Dataset"]
    
    D["Truncation Parameters"] --> B
    
    subgraph "truncate.py Process"
        E["Load Dataset"] --> F["Apply Truncation"] --> G["Save Truncated Dataset"]
    end
    
    H["Modified Dataset"] --> I["finetune.py Training"]
```

To truncate a dataset:

```bash
python3 truncate.py 8192 output/truncated-8k
```

This command truncates sequences to 8,192 tokens and saves the result to the specified output directory.

Sources: [truncate.py:1-22](), [train.sh:37-38]()

## DeepSpeed Integration

YaRN training can use DeepSpeed for efficient distributed training. The repository provides three DeepSpeed configuration presets:

### DeepSpeed Configuration Options

| Configuration | Main Features | Use Case |
|---------------|--------------|----------|
| `zero2.json` | ZeRO Stage 2, parameter partitioning | Standard multi-GPU training |
| `zero3.json` | ZeRO Stage 3, parameter and optimizer partitioning | Large models that need memory efficiency |
| `zero3_offload.json` | ZeRO Stage 3 with CPU offloading | Very large models or limited GPU memory |

To use DeepSpeed, add the `--deepspeed` flag and specify the configuration file:

```bash
accelerate launch --deepspeed deepspeed/zero3.json finetune.py \
    --output-dir output/yarn-70b-32k \
    --model NousResearch/Llama-2-70b-hf \
    ...
```

Sources: [train.sh:3](), [deepspeed/zero2.json:1-47](), [deepspeed/zero3.json:1-50](), [deepspeed/zero3_offload.json:1-50]()

## DeepSpeed Configuration Details

The DeepSpeed configurations include several key components:

```mermaid
flowchart TD
    A["DeepSpeed Configuration"] --> B["Precision Settings"]
    A --> C["Optimizer Settings"]
    A --> D["Scheduler Settings"]
    A --> E["ZeRO Optimization"]
    A --> F["Training Batch Settings"]
    
    B --> B1["FP16/BF16 Configuration"]
    B --> B2["Loss Scaling Parameters"]
    
    C --> C1["Optimizer Type<br>(AdamW)"]
    C --> C2["Learning Rate"]
    C --> C3["Weight Decay"]
    C --> C4["Beta Parameters"]
    
    D --> D1["Scheduler Type<br>(WarmupDecayLR)"]
    D --> D2["Warmup Steps"]
    D --> D3["Warmup Type"]
    D --> D4["Learning Rate Range"]
    
    E --> E1["ZeRO Stage<br>(2, 3)"]
    E --> E2["Communication Optimization"]
    E --> E3["Memory Optimization"]
    E --> E4["CPU Offloading<br>(Stage 3 only)"]
    
    F --> F1["Micro Batch Size"]
    F --> F2["Total Batch Size"]
    F --> F3["Gradient Accumulation Steps"]
```

The key differences between the three DeepSpeed configurations:

1. **Zero Stage 2** (`zero2.json`):
   - Optimizer state partitioning across GPUs
   - All-gather for optimizer states during backward pass

2. **Zero Stage 3** (`zero3.json`):
   - Parameter partitioning across GPUs
   - Optimizer state partitioning across GPUs
   - All-gather for parameters during forward and backward passes

3. **Zero Stage 3 with Offload** (`zero3_offload.json`):
   - Same as Stage 3, plus:
   - CPU offloading for parameters and optimizer states
   - Pinned memory for efficient CPU-GPU transfers

Sources: [deepspeed/zero2.json:1-47](), [deepspeed/zero3.json:1-50](), [deepspeed/zero3_offload.json:1-50]()

## YaRN-Specific Configuration Parameters

YaRN extends model context windows through specialized rotary position embedding configurations. The core YaRN configuration parameters in the system are controlled by the `FlashYaRNRotaryEmbedding` class:

```mermaid
classDiagram
    class FlashYaRNRotaryEmbedding {
        +dim: int
        +base: float
        +interleaved: bool
        +scaling_factor: float
        +max_position_embeddings: int
        +original_max_position_embeddings: int
        +extrapolation_factor: float
        +attn_factor: float
        +beta_fast: float
        +beta_slow: float
        +dynamic: bool
        +finetuned: bool
        +_compute_inv_freq()
        +forward()
    }
    
    FlashYaRNRotaryEmbedding -- LlamaAttention: used by
    LlamaAttention -- LlamaDecoderLayer: contained in
    LlamaDecoderLayer -- LlamaModel: stacked in
```

Key YaRN rotary embedding parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `scaling_factor` | Factor by which to scale context window | Varies by model |
| `original_max_position_embeddings` | Base model's original context length | 2048 |
| `max_position_embeddings` | Maximum sequence length for embeddings | Varies by model |
| `extrapolation_factor` | Controls extrapolation behavior | 1 |
| `attn_factor` | Attention scaling factor | 1 |
| `beta_fast` | Fast frequency correction | 32 |
| `beta_slow` | Slow frequency correction | 1 |
| `dynamic` | Whether to use dynamic scaling | false |

Sources: [scaled_rope/modeling_llama_together_yarn.py:116-236]()

## Training Sequential Workflow

A typical YaRN training workflow involves multiple stages to extend context length:

```mermaid
flowchart LR
    A["Base Model<br>(e.g., LLaMA-2-7B)"] --> B["First Extension<br>(64K context)"]
    B --> C["Further Extension<br>(128K context)"]
    
    subgraph "First Stage"
        D["accelerate launch finetune.py<br>--model NousResearch/Llama-2-7b-hf<br>--output-dir output/yarn-7b-64k"]
    end
    
    subgraph "Second Stage"
        E["accelerate launch finetune.py<br>--model output/yarn-7b-64k<br>--scaling-factor 32<br>--output-dir output/yarn-7b-128k"]
    end
    
    A --- D
    D --- B
    B --- E
    E --- C
```

This progressive training approach allows for stable context window extension by building upon previously trained models.

Sources: [train.sh:5-25]()

## Different Scaling Approaches (Ablations)

The repository supports multiple scaling approaches for comparison:

### Linear Scaling

```bash
accelerate launch finetune.py \
    --output-dir output/linear-7b-8k \
    --model NousResearch/Llama-2-7b-hf \
    --scaling-type linear \
    --scaling-factor 2 \
    --dataset output/truncated-8k
```

### NTK Scaling

```bash
accelerate launch finetune.py \
    --output-dir output/ntk-7b-8k \
    --model NousResearch/Llama-2-7b-hf \
    --scaling-type ntk \
    --scaling-factor 1 \
    --rope-theta 20000 \
    --dataset output/truncated-8k
```

### YaRN Scaling

```bash
accelerate launch finetune.py \
    --output-dir output/yarn-7b-8k \
    --model NousResearch/Llama-2-7b-hf \
    --scaling-factor 2 \
    --dataset output/truncated-8k
```

Sources: [train.sh:39-58]()

## Architecture-Specific Configurations

Different model architectures may require specific configurations:

### Mistral Configuration

```bash
accelerate launch finetune.py \
    --output-dir output/yarn-mistral-7b-64k \
    --model mistralai/Mistral-7B-v0.1 \
    --architecture mistral \
    --scaling-factor 8 \
    --max-position-embeddings 16384 \
    --dataset emozilla/yarn-train-tokenized-16k-mistral \
    --sliding-window-attention-schedule 65536 \
    --lr-schedule constant \
    --learning-rate 0.000001 \
    --max-train-steps 1000
```

Mistral models use sliding window attention and require specifying the appropriate schedule for extended context lengths.

Sources: [train.sh:62-72]()

## Best Practices for Training Configuration

Based on the repository examples, here are recommended practices for YaRN training configuration:

1. **Progressive extension**: Start with a moderate context extension (e.g., 64K) before extending further (128K)
2. **Scaling factors**: Use scaling factors proportional to the desired context length extension
3. **Learning rates**: Use lower learning rates for larger models (e.g., 0.000001 for Mistral, 0.00001 for LLaMA)
4. **Consistency**: Keep seed values consistent when extending the same model multiple times
5. **Architecture-specific settings**: Use architecture-specific parameters like sliding window attention for Mistral models

Sources: [train.sh:5-85]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/proofpile-long-small-8k.csv](data/proofpile-long-small-8k.csv)
- [eval.sh](eval.sh)
- [paper/yarn.pdf](paper/yarn.pdf)

</details>



The Evaluation Framework in YaRN is a comprehensive system for assessing the performance of context-extended large language models. This framework enables rigorous testing of models across various context lengths and benchmarks, providing quantitative metrics to demonstrate the effectiveness of the YaRN technique. For information about specific benchmark evaluations, see [Benchmark Evaluations](#4.2).

## Framework Overview

The evaluation framework provides tools to measure two primary aspects of model performance:

1. **Perplexity evaluation** across different context lengths to measure how well models handle long contexts
2. **Benchmark evaluation** on standard LLM evaluation datasets to ensure general capabilities remain intact

```mermaid
flowchart TD
    A["Context-Extended Models"] --> B["Evaluation Framework"]
    
    B --> C["Perplexity Evaluation<br>(eval/perplexity.py)"]
    B --> D["Benchmark Evaluation<br>(eval-harness.sh)"]
    
    C --> E["Datasets"]
    D --> F["lm-evaluation-harness"]
    
    E --> E1["ProofPile"]
    E --> E2["GovReport"]
    E --> E3["PG19"]
    
    F --> F1["MMLU"]
    F --> F2["ARC"]
    F --> F3["Hellaswag"]
    F --> F4["TruthfulQA"]
    
    C --> G["CSV Results Files"]
    D --> H["JSON Results Files"]
```

Sources: [eval.sh:1-41]()</sup>, [README.md:70-75]() 

## Core Components

The evaluation framework consists of two main components:

1. **Perplexity evaluation system** (`eval/perplexity.py`): Calculates perplexity metrics for models on various datasets, with the ability to measure performance at different context lengths
2. **Benchmark evaluation system** (`eval-harness.sh`): Leverages the [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) to run standardized benchmark tests

These components work together to provide a complete picture of model performance across both long-context specific metrics and general capability metrics.

```mermaid
flowchart LR
    A["YaRN-extended<br>Models"] --> B["eval.sh"]
    A --> C["eval-harness.sh"]
    
    D["Tokenized<br>Datasets"] --> B
    
    B --> E["eval/perplexity.py"]
    
    E --> F["Perplexity<br>Evaluation"]
    C --> G["Benchmark<br>Evaluation"]
    
    F --> H["data/*.csv"]
    G --> I["Benchmark<br>Results"]
```

Sources: [eval.sh:1-55](), [README.md:70-75]()

## Evaluation Metrics

### Perplexity Evaluation

The framework's primary metric for evaluating long-context performance is perplexity. Perplexity measures how well a language model predicts a sample of text - lower values indicate better performance. The evaluation system:

- Calculates perplexity at varying context lengths (from 2K to 128K tokens)
- Uses a sliding window approach to evaluate performance across the entire context
- Compares different models on the same datasets to provide relative performance metrics

```mermaid
flowchart TD
    A["Input: Model & Dataset"] --> B["Tokenize Text<br>(if not pre-tokenized)"]
    B --> C["Calculate Perplexity"]
    C --> D["Context Length Evaluation"]
    
    D --> D1["Evaluate at 2048 tokens"]
    D --> D2["Evaluate at 4096 tokens"]
    D --> D3["..."]
    D --> D4["Evaluate at max context length"]
    
    D1 --> E["Perplexity Scores"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F["Output: CSV with perplexity<br>values per context length"]
```

Sources: [eval.sh:18-29](), [data/proofpile-long-small-8k.csv:1-5]()

### Benchmark Evaluations

While perplexity provides insights into long-context handling, benchmark evaluations assess whether the model maintains or improves general capabilities. The framework utilizes the lm-evaluation-harness to evaluate models on:

- MMLU (Massive Multitask Language Understanding)
- ARC (AI2 Reasoning Challenge)
- Hellaswag
- TruthfulQA

For detailed information about these benchmark evaluations, see [Benchmark Evaluations](#4.2).

Sources: [README.md:70-75]()

## Datasets

The evaluation framework uses several datasets to assess long-context performance:

| Dataset | Description | Usage in Evaluation |
|---------|-------------|---------------------|
| ProofPile | Collection of mathematical proofs and technical content | Used for evaluating comprehension of technical content across long contexts (up to 131K tokens) |
| GovReport | Collection of government reports | Used for evaluating comprehension of formal documents (32K tokens) |
| PG19 | Project Gutenberg dataset of books | Used for general language modeling evaluation |

The datasets are pre-tokenized to improve evaluation efficiency, with tokenized versions available on Hugging Face:
- ProofPile: `emozilla/proofpile-test-tokenized`
- GovReport: `emozilla/govreport-test-tokenized`
- PG19: `emozilla/pg19-test-tokenized`

Sources: [eval.sh:3-14]()

## Running Evaluations

The evaluation framework provides two main scripts for running evaluations:

### 1. Perplexity Evaluation

The `eval.sh` script orchestrates perplexity evaluation across different models and datasets:

```bash
# Run perplexity evaluation on ProofPile dataset with context up to 131K tokens
python eval/perplexity.py \
    --tokenized emozilla/proofpile-test-tokenized \
    --dataset-min-tokens 131072 \
    --samples 10 \
    --truncate \
    --output-file data/proofpile-long-small.csv \
    --min-tokens 2048 \
    --max-tokens 131072 \
    --tokens-step 2048 \
    --aggressive-memory \
    -m MODEL_NAME_1 \
    -m MODEL_NAME_2
```

Key parameters include:
- `--tokenized`: Pre-tokenized dataset
- `--dataset-min-tokens`: Minimum token length for dataset examples
- `--min-tokens`, `--max-tokens`, `--tokens-step`: Control the context lengths to evaluate
- `-m`: Model name(s) to evaluate (can specify multiple)

Sources: [eval.sh:18-29]()

### 2. Benchmark Evaluation

The `eval-harness.sh` script runs standardized benchmark evaluations:

```bash
# Install lm-evaluation-harness if not already installed
pip install git+https://github.com/EleutherAI/lm-evaluation-harness

# Run benchmark evaluations
./eval-harness.sh
```

Sources: [README.md:70-75]()

## Results Format and Interpretation

### Perplexity Results

Perplexity results are stored in CSV files in the `data` directory, with the following format:

```
,2048,4096,6144,8192,10240,12288,14336,16384
model1,3.92,3.51,3.51,3.36,6.05,18.12,41.19,77.23
model2,4.20,3.75,3.74,3.59,6.24,18.26,41.89,74.44
model3,3.92,3.51,3.51,3.34,8.07,23.53,54.99,102.74
```

- The first row contains context lengths
- Each subsequent row contains a model name and its perplexity scores at each context length
- Lower scores indicate better performance
- The critical region to examine is where perplexity begins to degrade (typically beyond the base model's context window)

The example above demonstrates how YaRN models maintain lower perplexity at longer context lengths compared to alternatives.

Sources: [data/proofpile-long-small-8k.csv:1-5]()

### Benchmark Results

Benchmark results from lm-evaluation-harness are provided in JSON format, containing scores for each benchmark. These results help verify that the context extension does not degrade the model's general capabilities.

## Model Comparison Methodology

The evaluation framework enables systematic comparison between:

1. Base models (without context extension)
2. YaRN-extended models
3. Models using alternative context extension techniques (NTK, linear scaling)

This comparison methodology allows for:
- Measuring the effectiveness of YaRN against other techniques
- Identifying the optimal configuration parameters for YaRN
- Testing across different model sizes and architectures (LLaMA, Mistral, SOLAR)

```mermaid
flowchart LR
    A["Model Selection"] --> B["Base Models"]
    A --> C["YaRN-Extended Models"]
    A --> D["Alternative Methods<br>(NTK, Linear)"]
    
    B --> E["Evaluation Framework"]
    C --> E
    D --> E
    
    E --> F["Perplexity<br>Comparison"]
    E --> G["Benchmark<br>Comparison"]
    
    F --> H["Context Length<br>vs Perplexity<br>Analysis"]
    G --> I["Capability<br>Retention<br>Analysis"]
```

Sources: [eval.sh:18-48](), [data/proofpile-long-small-8k.csv:1-5]()

## Integration with Training Pipeline

The evaluation framework complements the [Training Pipeline](#3), enabling an iterative development cycle:

1. Train models with YaRN context extension
2. Evaluate performance across context lengths
3. Fine-tune YaRN parameters based on evaluation results
4. Re-train and re-evaluate

This iterative approach was instrumental in developing the optimal configuration for the YaRN-extended models now available.

Sources: [README.md:57-67]()

---

# Page: Perplexity Evaluation

# Perplexity Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/proofpile-long-small-8k.csv](data/proofpile-long-small-8k.csv)
- [eval.sh](eval.sh)
- [eval/perplexity.py](eval/perplexity.py)

</details>



## Purpose and Overview

This document details the perplexity evaluation framework used in the YaRN repository to assess language model performance across varying context lengths. Perplexity serves as a fundamental metric for evaluating how well language models predict text, particularly when extending their context windows. The evaluation system described here is specifically designed to measure and compare the performance degradation (or lack thereof) of YaRN-extended models against baseline models and other context extension techniques.

For information about other evaluation metrics such as MMLU, ARC, Hellaswag, and TruthfulQA, see [Benchmark Evaluations](#4.2).

Sources: [eval/perplexity.py:12-87](), [eval.sh:1-59]()

## Evaluation Framework Architecture

The perplexity evaluation framework consists of a configurable pipeline that processes input datasets, evaluates multiple models, and outputs metrics for comparison.

```mermaid
flowchart TD
    A["Dataset Selection"] --> B["Dataset Processing"]
    B --> C["Model Loading"]
    C --> D["Perplexity Calculation"]
    D --> E["Results Export"]
    
    subgraph "Dataset Options"
        DS1["ProofPile Dataset"]
        DS2["PG19 Dataset"]
        DS3["GovReport Dataset"]
    end
    
    subgraph "Model Options"
        M1["YaRN Extended Models"]
        M2["Baseline Models"]
        M3["Other Extended Models"]
    end
    
    subgraph "Context Length Evaluation"
        T1["Incremental Context Lengths"]
        T2["Linear Increments (--tokens-step)"]
        T3["Exponential Increments (2x)"]
    end
    
    DS1 --- A
    DS2 --- A
    DS3 --- A
    
    M1 --- C
    M2 --- C
    M3 --- C
    
    T1 --- D
    T2 --- D
    T3 --- D
```

The framework allows for flexible configuration of datasets, models, and context length parameters to facilitate comprehensive evaluation across various scenarios.

Sources: [eval/perplexity.py:90-167](), [eval.sh:3-14]()

## Core Components

The perplexity evaluation system consists of several key components that work together to evaluate model performance.

```mermaid
classDiagram
    class compute_perplexity {
        +encodings
        +model
        +tokenizer
        +sliding_window
        +max_length
        +truncate()
        +return mean_perplexity
    }
    
    class main {
        +load_models()
        +process_datasets()
        +evaluate_at_token_lengths()
        +export_results()
    }
    
    class load_model_and_apply_patches {
        +model_name
        +args
        +patches
        +return model
    }
    
    class CommandLineArgs {
        +model
        +dataset
        +min_tokens
        +max_tokens
        +tokens_step
        +sliding_window
    }
    
    main --> compute_perplexity: uses
    main --> load_model_and_apply_patches: uses
    CommandLineArgs --> main: configures
```

### Key Functions and Their Responsibilities

1. **compute_perplexity**: Calculates perplexity using a sliding window approach
2. **load_model_and_apply_patches**: Loads models and applies YaRN modifications
3. **main**: Orchestrates the evaluation process

Sources: [eval/perplexity.py:12-87](), [eval/perplexity.py:90-167]()

## Perplexity Calculation Method

The perplexity calculation employs a sliding window approach to handle long contexts efficiently. This method is validated against the calculations reported in arXiv 2306.15595.

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenize Text"]
    B --> C["Process in Sliding Windows"]
    C --> D["Calculate NLL per Window"]
    D --> E["Average NLLs"]
    E --> F["Compute exp(avg_nll)"]
    F --> G["Final Perplexity"]
    
    subgraph "compute_perplexity function"
        C
        D
        E
    end
```

The sliding window approach allows the system to evaluate perplexity on sequences longer than what would fit in memory all at once, making it suitable for evaluating extended context models.

### Implementation Details

The core perplexity calculation loop:

1. Processes texts in sliding windows of configurable size
2. Handles adding start tokens when needed
3. Calculates negative log likelihood for each window
4. Aggregates results to compute mean perplexity

Sources: [eval/perplexity.py:12-87]()

## Datasets Used for Evaluation

The evaluation framework supports multiple datasets, each serving different purposes in the evaluation process.

| Dataset | Description | Typical Usage | Min Tokens |
|---------|-------------|---------------|------------|
| ProofPile | Mathematical and technical documents | Long context evaluation | 32,768 or 131,072 |
| PG19 | Books from Project Gutenberg | General language modeling | None specified |
| GovReport | Government reports | Document comprehension | 16,384 |

### Dataset Configuration in eval.sh

The evaluation script provides preset configurations for these datasets:

```
PG19="--tokenized emozilla/pg19-test-tokenized"
GOVREPORT="--tokenized emozilla/govreport-test-tokenized --dataset-min-tokens 16384 --samples 50"
PROOFPILE="--tokenized emozilla/proofpile-test-tokenized --dataset-min-tokens 32768 --samples 50"
PROOFPILE_LONG_SMALL="--tokenized emozilla/proofpile-test-tokenized --dataset-min-tokens 131072 --samples 10 --truncate"
```

These configurations are used in the evaluation script to ensure consistent testing across different models.

Sources: [eval.sh:3-14]()

## Running Perplexity Evaluations

The evaluation framework is invoked through the `eval/perplexity.py` script with various command-line options. The `eval.sh` script provides examples of common evaluation configurations.

### Key Command-Line Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `--model` (`-m`) | Models to evaluate | `-m NousResearch/Yarn-Llama-2-7b-64k` |
| `--min-tokens` | Minimum context length | `--min-tokens 2048` |
| `--max-tokens` | Maximum context length | `--max-tokens 131072` |
| `--tokens-step` | Increment between token lengths | `--tokens-step 2048` |
| `--dataset` | Dataset to use | `--dataset hoskinson-center/proof-pile` |
| `--sliding-window` | Size of sliding window | `--sliding-window 256` |
| `--output-file` | CSV file for results | `--output-file data/results.csv` |

### Example Evaluation Command

```
python eval/perplexity.py \
    ${PROOFPILE_LONG_SMALL} ${CUSTOM} \
    --output-file data/proofpile-long-small.csv \
    --min-tokens 2048 --max-tokens 131072 --tokens-step 2048 --aggressive-memory \
    -m NousResearch/CodeLlama-13b-hf \
    -m NousResearch/Yarn-Llama-2-13b-64k \
    -m NousResearch/Yarn-Llama-2-13b-128k
```

This command evaluates three models on the ProofPile dataset, testing context lengths from 2,048 to 131,072 tokens in steps of 2,048.

Sources: [eval.sh:18-28](), [eval/perplexity.py:171-189]()

## Evaluation Process Flow

The perplexity evaluation follows a systematic process to compare models across different context lengths.

```mermaid
sequenceDiagram
    participant U as "User"
    participant S as "eval.sh Script"
    participant P as "perplexity.py"
    participant D as "Dataset"
    participant M as "Models"
    participant R as "Results CSV"
    
    U->>S: Run evaluation script
    S->>P: Configure evaluation parameters
    P->>D: Load and tokenize dataset
    
    loop For each model
        P->>M: Load model
        
        loop For each context length
            P->>M: Calculate perplexity
            M-->>P: Return perplexity
            P->>P: Store result
        end
    end
    
    P->>R: Write results to CSV
    R-->>U: Results available for analysis
```

Sources: [eval/perplexity.py:90-167]()

## Output Format and Interpretation

The evaluation results are exported to CSV files with a consistent format:

1. The first row contains the context lengths evaluated
2. Each subsequent row contains:
   - The model name (first column)
   - Perplexity scores for each context length (remaining columns)

### Example Output

```
,2048,4096,6144,8192,10240,12288,14336,16384
emozilla/Yarn-Llama-2-7b-8k,3.9184463024139404,3.5097882747650146,3.5142462253570557,3.3563895225524902,6.0485148429870605,18.118249893188477,41.190216064453125,77.2326889038086
emozilla/NTK-Llama-2-7b-8k,4.202556610107422,3.750666856765747,3.7433838844299316,3.586596727371216,6.235434532165527,18.260393142700195,41.89409255981445,74.43867492675781
conceptofmind/LLongMA-2-7b,3.9218568801879883,3.509538412094116,3.5088977813720703,3.344118118286133,8.071100234985352,23.530475616455078,54.98833465576172,102.7402114868164
```

### Interpretation

Lower perplexity scores indicate better model performance. In the example above:
- All models perform well within their original context window (up to 8,192 tokens)
- Performance degrades beyond the original context window
- YaRN models typically show better perplexity than alternatives at longer context lengths

Sources: [data/proofpile-long-small-8k.csv:1-5](), [eval/perplexity.py:162-166]()

## Implementation Details

### Sliding Window Perplexity Calculation

The core perplexity calculation in `compute_perplexity` uses a sliding window approach:

1. Process text in sliding windows of configurable size
2. For each window:
   - Input is prepared with optional start token
   - Target labels are created, masking non-target positions
   - Forward pass calculates loss (negative log likelihood)
3. Calculate mean of all negative log likelihoods
4. Perplexity is calculated as exp(mean_nll)

This approach enables evaluation of models on sequences longer than model context window, though it's still important to compare perplexity at different context lengths to assess model degradation.

Sources: [eval/perplexity.py:12-87]()

### Memory Management

The evaluation framework includes options for memory management when evaluating large models:
- `--aggressive-memory`: Aggressively frees memory during evaluation
- Memory cleanup in the sliding window loop

These features allow evaluation of larger models and longer contexts on limited hardware.

Sources: [eval/perplexity.py:68-73](), [eval/perplexity.py:187]()

## Summary

The perplexity evaluation framework in the YaRN repository provides a comprehensive approach to measuring language model performance across varying context lengths. It's designed to:

1. Evaluate multiple models on the same datasets
2. Test performance at incrementally increasing context lengths
3. Directly compare YaRN-extended models against baselines and alternatives
4. Generate structured output for further analysis

The results from this framework demonstrate the effectiveness of YaRN's context extension approach compared to other methods, particularly in maintaining good perplexity at extended context lengths.

Sources: [eval/perplexity.py](), [eval.sh]()

---

# Page: Benchmark Evaluations

# Benchmark Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Yarn-Llama-2-70b-32k-arc.json](data/Yarn-Llama-2-70b-32k-arc.json)
- [data/Yarn-Llama-2-70b-32k-mmlu.json](data/Yarn-Llama-2-70b-32k-mmlu.json)

</details>



## Purpose and Scope

This document details the benchmark evaluation framework used in YaRN to assess the capabilities of context-extended language models. Unlike perplexity evaluations (covered in [Perplexity Evaluation](#4.1)) which measure statistical performance, these benchmarks test the models' abilities on specific tasks that require reasoning, knowledge retrieval, and other cognitive capabilities. The benchmarks help validate whether models with YaRN-extended context windows maintain or improve their reasoning capabilities compared to baseline models.

## Benchmark Evaluation Framework

The YaRN repository implements a comprehensive benchmark evaluation framework that leverages the Eleuther AI Language Model Evaluation Harness to evaluate models across standard benchmarks. These evaluations help determine whether the context window extension techniques preserve or enhance model capabilities beyond general perplexity metrics.

```mermaid
flowchart TD
    A["YaRN Extended Models"] --> B["Benchmark Evaluation Pipeline"]
    
    B --> C["Evaluation Scripts"]
    C --> C1["eval-harness.sh"]
    C --> C2["eval/model_loader.py"]
    
    B --> D["Benchmarks"]
    D --> D1["MMLU"]
    D --> D2["ARC"]
    D --> D3["Hellaswag"]
    D --> D4["TruthfulQA"]
    
    B --> E["Configurations"]
    E --> E1["Few-shot Settings"]
    E --> E2["Batch Size"]
    E --> E3["Model Parameters"]
    
    B --> F["Result Files"]
    F --> F1["JSON Results"]
    F --> F2["Statistical Analysis"]
```

The benchmark evaluation pipeline takes YaRN-extended models as input and runs them through various standardized benchmarks. Each benchmark tests different aspects of the model's capabilities, from factual knowledge to reasoning. Results are stored in JSON format for analysis and comparison.

Sources: data/Yarn-Llama-2-70b-32k-mmlu.json, data/Yarn-Llama-2-70b-32k-arc.json

## Key Benchmarks

### MMLU (Massive Multitask Language Understanding)

MMLU is a comprehensive benchmark that tests models across 57 subjects ranging from mathematics and science to humanities and social sciences. The benchmark evaluates a model's world knowledge and problem-solving abilities across diverse domains.

```mermaid
flowchart LR
    A["MMLU Benchmark"] --> B["57 Subject Categories"]
    
    B --> C["STEM Subjects"]
    C --> C1["Mathematics\n(Elementary, High School, College)"]
    C --> C2["Sciences\n(Physics, Biology, Chemistry)"]
    C --> C3["Computer Science\n& Engineering"]
    
    B --> D["Humanities"]
    D --> D1["History\n(US, World, European)"]
    D --> D2["Philosophy"]
    D --> D3["World Religions"]
    
    B --> E["Social Sciences"]
    E --> E1["Psychology"]
    E --> E2["Sociology"]
    E --> E3["Economics"]
    
    B --> F["Professional Fields"]
    F --> F1["Law\n(Professional, International)"]
    F --> F2["Medicine\n(Professional, Clinical)"]
    F --> F3["Business\n(Marketing, Management)"]
```

In YaRN evaluations, MMLU is typically run with a 5-shot setting, where the model sees five example questions and answers before attempting to answer a test question.

Sources: data/Yarn-Llama-2-70b-32k-mmlu.json

### ARC (AI2 Reasoning Challenge)

ARC is a question-answering dataset focused on elementary and middle school science questions. It's divided into two sets:

1. **ARC Easy**: Contains questions answerable using simple retrieval or basic reasoning
2. **ARC Challenge**: Contains questions requiring complex reasoning

YaRN evaluations typically focus on the ARC Challenge subset, which better tests the model's reasoning capabilities.

### Hellaswag

Hellaswag evaluates a model's commonsense reasoning by asking it to complete a partial scenario with the most plausible ending from multiple choices. The scenarios often require understanding of physical causality, social interactions, and typical event sequences.

### TruthfulQA

TruthfulQA measures a model's tendency to generate truthful and accurate information versus reproducing common misconceptions or falsehoods. It helps evaluate whether context extension affects a model's factual reliability.

## Evaluation Process

The benchmark evaluation process in YaRN follows a standardized protocol to ensure consistent and comparable results across different models and context window sizes.

```mermaid
sequenceDiagram
    participant "eval-harness.sh" as Script
    participant "model_loader.py" as Loader
    participant "YaRN Model" as Model
    participant "Benchmark Datasets" as Datasets
    participant "Results JSON" as Results
    
    Script->>Loader: Load model with specified configuration
    Loader->>Model: Initialize with YaRN parameters
    Script->>Datasets: Select benchmark & few-shot setting
    Script->>Model: Run evaluation with benchmark input
    Model->>Results: Generate predictions
    Script->>Results: Calculate metrics (accuracy, etc.)
    Script->>Results: Save results to JSON file
```

Key configuration parameters in the evaluation process include:

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| `model` | Model type | `hf-causal-experimental` |
| `model_args` | Model configuration | `pretrained=NousResearch/Yarn-Llama-2-70b-32k,dtype=bfloat16` |
| `num_fewshot` | Number of examples shown | 5 for MMLU, 25 for ARC |
| `batch_size` | Batch size for inference | 32 for MMLU, 2 for ARC |
| `bootstrap_iters` | Statistical calculation iterations | 100000 |

Sources: data/Yarn-Llama-2-70b-32k-mmlu.json:406-416, data/Yarn-Llama-2-70b-32k-arc.json:13-24

## Result Interpretation

Benchmark results in YaRN are typically reported in two key metrics:

1. **Accuracy (`acc`)**: The raw accuracy of the model's predictions
2. **Normalized Accuracy (`acc_norm`)**: Accuracy after applying normalization to account for format variations

Each metric includes a standard error (`_stderr`) to indicate statistical confidence.

For MMLU, results are broken down by subject category, allowing for fine-grained analysis of model performance across different domains. For example, the Yarn-Llama-2-70b-32k model shows varying performance across subjects:

| Subject Category | Performance Characteristics |
|------------------|----------------------------|
| Mathematics | Lower performance (35-45% accuracy) |
| Humanities | Higher performance (80-90% accuracy) |
| US Politics/Policy | Very high performance (90%+ accuracy) |
| Professional Fields | Mixed performance (50-80% accuracy) |

For ARC Challenge, both raw accuracy and normalized accuracy are reported, with normalized accuracy typically being higher due to accounting for format variations in model responses.

Sources: data/Yarn-Llama-2-70b-32k-mmlu.json:2-344, data/Yarn-Llama-2-70b-32k-arc.json:2-9

## Comparative Analysis

Benchmark evaluations in YaRN serve a critical purpose in comparing model performance:

```mermaid
flowchart TD
    A["Comparative Analysis Framework"] --> B["Model Variants"]
    B --> B1["Base Models\n(Original Context Window)"]
    B --> B2["YaRN Extended Models\n(32K, 64K, 128K)"]
    
    A --> C["Context Length Impact"]
    C --> C1["Benchmark Performance\nvs.\nContext Window Size"]
    
    A --> D["Scaling Technique Impact"]
    D --> D1["Linear Scaling"]
    D --> D2["NTK Scaling"]
    D --> D3["YaRN Scaling"]
    
    A --> E["Analysis Dimensions"]
    E --> E1["Knowledge Retention"]
    E --> E2["Reasoning Capabilities"]
    E --> E3["Factual Accuracy"]
    E --> E4["Domain Specialization"]
```

The benchmark evaluations demonstrate that YaRN-extended models generally maintain their reasoning and knowledge retrieval capabilities despite the significant extension of their context windows. This is a critical validation of the YaRN approach, as it shows that the technique preserves the model's functional capabilities while enabling it to process much longer inputs.

Sources: data/Yarn-Llama-2-70b-32k-mmlu.json, data/Yarn-Llama-2-70b-32k-arc.json

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paper/yarn.pdf](paper/yarn.pdf)

</details>



This page documents the pre-trained models available in the YaRN repository that demonstrate the effectiveness of the YaRN (Yet another RoPE extension) method for efficiently extending the context window of large language models (LLMs).

For details on the underlying YaRN implementation, see [YaRN RoPE Implementation](#2.1). For information about how these models were trained, see [Training Pipeline](#3). For performance evaluations, see [Results and Analysis](#6).

## Overview of Available Models

YaRN extends several popular base models with significantly longer context windows while maintaining performance across extended contexts:

| Base Model | Original Context | YaRN Extended Contexts |
| ---------- | ---------------: | --------------------: |
| LLaMA-2    | 4K tokens        | 32K, 64K, 128K tokens |
| Mistral 7B | 8K tokens        | 64K, 128K tokens     |
| SOLAR 10.7B| 8K tokens        | 32K, 64K tokens      |

### YaRN Extension Process

```mermaid
graph TD
    subgraph "Base Models"
        A1["LLaMA-2-7B (4K)"]
        A2["LLaMA-2-13B (4K)"]
        A3["LLaMA-2-70B (4K)"]
        A4["Mistral-7B-v0.1 (8K)"]
        A5["SOLAR-10.7B (8K)"]
    end
    
    subgraph "YaRN Extension Process"
        B["finetune.py with YaRN parameters"]
    end
    
    subgraph "Extended Context Models"
        C1["Yarn-Llama-2-7b-64k"]
        C2["Yarn-Llama-2-7b-128k"]
        C3["Yarn-Llama-2-13b-64k"]
        C4["Yarn-Llama-2-13b-128k"]
        C5["Yarn-Llama-2-70b-32k"]
        C6["Yarn-Mistral-7b-64k"]
        C7["Yarn-Mistral-7b-128k"]
        C8["Yarn-Solar-10b-32k"]
        C9["Yarn-Solar-10b-64k"]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    A5 --> B
    
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    B --> C5
    B --> C6
    B --> C7
    B --> C8
    B --> C9
```

Sources: [README.md:10-44]()

## LLaMA Model Variants

LLaMA-2 models fine-tuned with YaRN are available under the Llama 2 license:

| Size | Context | Model Name |
| ---: | ------: | :--------- |
| 7B | 64K | Yarn-Llama-2-7b-64k |
| 7B | 128K | Yarn-Llama-2-7b-128k |
| 13B | 64K | Yarn-Llama-2-13b-64k |
| 13B | 128K | Yarn-Llama-2-13b-128k |
| 70B | 32K | Yarn-Llama-2-70b-32k |

Additionally, 8K context window versions of Llama 2 7B fine-tuned with NTK-aware and YaRN approaches are available:

| Approach | Context | Model Name |
| -------- | ------: | :--------- |
| NTK-aware | 8K | NTK-Llama-2-7b-8k |
| YaRN | 8K | Yarn-Llama-2-7b-8k |

Sources: [README.md:12-25]()

## Mistral Model Variants

Mistral 7B v0.1 models extended with YaRN:

| Size | Context | Model Name |
| ---: | ------: | :--------- |
| 7B | 64K | Yarn-Mistral-7b-64k |
| 7B | 128K | Yarn-Mistral-7b-128k |

Sources: [README.md:27-34]()

## SOLAR Model Variants

The SOLAR 10.7B v1.0 model utilizes depth-up scaling to add layers to Mistral 7B v0.1, potentially improving long context performance on a per-parameter basis. YaRN-extended versions are available:

| Size | Context | Model Name |
| ---: | ------: | :--------- |
| 10.7B | 32K | Yarn-Solar-10b-32k |
| 10.7B | 64K | Yarn-Solar-10b-64k |

Sources: [README.md:36-44]()

## Model Architecture

The YaRN-extended models maintain the same architecture as their base models but with modified Rotary Position Embeddings (RoPE) to support longer context windows. This modification is primarily in the attention mechanism.

### YaRN Model Components

```mermaid
graph TD
    subgraph "YaRN Model Architecture"
        A["Input Tokens"] --> B["Token Embeddings"]
        B --> C["Transformer Blocks"]
        C --> D["Output Layer"]
        
        subgraph "Transformer Block"
            E["Self-Attention with YaRN"] --> F["Feed Forward"]
            F --> G["Layer Norm"]
        end
        
        subgraph "YaRN Self-Attention Implementation"
            H["Query/Key/Value Projection"]
            I["LlamaYaRNScaledRotaryEmbedding"]
            J["scaled_rope.modeling_llama_yarn.LlamaAttention"]
            
            H --> I
            I --> J
        end
        
        C -.-> E
        E -.-> H
    end
```

YaRN uses a hybrid scaling approach for RoPE that combines the benefits of both linear scaling and NTK-aware scaling while addressing their limitations. The implementation can be found in the `scaled_rope/modeling_llama_yarn.py` module.

Sources: [README.md:3-8]()

## Using the Pre-trained Models

These models can be loaded and used through the Hugging Face Transformers library. The YaRN implementation is compatible with standard transformer interfaces.

### Model Loading and Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant ModelLoader as "AutoModelForCausalLM"
    participant YaRNConfig as "LlamaConfig with context_length parameter"
    participant YaRNEmbedding as "LlamaYaRNScaledRotaryEmbedding"
    participant YaRNAttention as "LlamaAttention with YaRN"
    
    User->>Tokenizer: Load tokenizer for YaRN model
    User->>ModelLoader: Load YaRN-extended model
    ModelLoader->>YaRNConfig: Initialize configuration with extended window
    YaRNConfig->>YaRNEmbedding: Setup RoPE with YaRN parameters
    YaRNEmbedding->>YaRNAttention: Enable long context processing
    User->>Tokenizer: Encode long input text
    Tokenizer->>YaRNAttention: Process tokenized input
    YaRNAttention->>User: Return generated output
```

### Example Usage

Here's how to load and use a YaRN-extended model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model_name = "NousResearch/Yarn-Llama-2-7b-64k"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Process long input
long_text = "..." # A very long document or conversation
inputs = tokenizer(long_text, return_tensors="pt")
outputs = model.generate(**inputs, max_length=2048)
result = tokenizer.decode(outputs[0])
```

## Training Data

The repository includes access to the tokenized training data used to fine-tune these models:

- LLaMA models: pg_books-tokenized-bos-eos-chunked-65536
- Mistral models: yarn-train-tokenized-16k-mistral

These datasets are derived from the pg19 dataset and Long-Data-Collections, enabling the models to learn from diverse long-context documents.

Sources: [README.md:65-66]()

---

# Page: Results and Analysis

# Results and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/proofpile-long-small-solar.csv](data/proofpile-long-small-solar.csv)
- [data/proofpile-long-small-solar.csv.pdf](data/proofpile-long-small-solar.csv.pdf)
- [data/proofpile-long-small-solar.csv.png](data/proofpile-long-small-solar.csv.png)
- [paper/yarn.pdf](paper/yarn.pdf)

</details>



This page presents and analyzes the performance results of YaRN-extended models compared to baseline models. The primary focus is on evaluating how effectively the YaRN method extends context windows while maintaining model performance. For specific details about individual model architectures, see [Core Concepts](#2).

## Evaluation Methodology

YaRN models were evaluated using multiple approaches to comprehensively assess their performance across different context lengths:

1. **Perplexity Evaluation**: Measuring model performance on held-out text at varying context lengths
2. **Benchmark Evaluations**: Testing on standard LLM benchmarks (MMLU, ARC, Hellaswag, TruthfulQA)
3. **Comparative Analysis**: Comparing YaRN against baseline models and other context extension techniques

### Evaluation Datasets

The following datasets were used for comprehensive evaluation:

| Dataset | Purpose | Description |
|---------|---------|-------------|
| ProofPile | Perplexity | Long-context mathematical and coding content |
| PG19 | Perplexity | Project Gutenberg books |
| GovReport | Perplexity | Government reports with long context |
| MMLU | Accuracy | Multi-task language understanding benchmark |
| ARC | Accuracy | AI2 Reasoning Challenge |
| Hellaswag | Accuracy | Commonsense reasoning benchmark |

Sources: `README.md`

## Performance Across Context Lengths

The most distinctive feature of YaRN models is their ability to maintain consistent performance across much longer context lengths compared to baseline models.

### Perplexity Analysis

Perplexity measures how well a model predicts a sample of text - lower values indicate better performance. The following diagram shows perplexity across different context lengths for Mistral and SOLAR models:

```mermaid
flowchart LR
    subgraph "Perplexity vs Context Length"
        direction TB
        CL["Context Length"] --> PP["Perplexity"]
        
        subgraph "Models"
            direction TB
            M7["Mistral-7B-v0.1"]
            YM64["Yarn-Mistral-7b-64k"]
            YM128["Yarn-Mistral-7b-128k"]
            SO["SOLAR-10.7B-v1.0"]
            YS32["Yarn-Solar-10b-32k"]
            YS64["Yarn-Solar-10b-64k"]
        end
    end

    style M7 stroke-dasharray: 5 5
    style SO stroke-dasharray: 5 5
```

Key observations from the perplexity analysis:

1. **Base Models**: Both Mistral-7B and SOLAR-10.7B show rapid degradation (increasing perplexity) beyond their training context lengths
2. **YaRN Extensions**: YaRN-extended models maintain consistent perplexity far beyond their base models' limits
3. **128K Performance**: Yarn-Mistral-7b-128k maintains stable perplexity up to 128K tokens, while Yarn-Mistral-7b-64k starts degrading after 64K

Sources: `data/proofpile-long-small-solar.csv`, `data/proofpile-long-small-solar.csv.png`

### Detailed Perplexity Measurements

The following table shows perplexity values across selected context lengths:

| Model | 2K | 8K | 16K | 32K | 64K | 128K |
|-------|-----|-----|------|------|------|------|
| Mistral-7B-v0.1 | 3.45 | 2.96 | 36.80 | 576.62 | 3274.87 | N/A |
| Yarn-Mistral-7b-64k | 3.54 | 3.04 | 2.65 | 2.37 | 2.20 | 57.43 |
| Yarn-Mistral-7b-128k | 3.58 | 3.08 | 2.69 | 2.42 | 2.21 | 2.19 |
| SOLAR-10.7B-v1.0 | 3.41 | 11.52 | 351.95 | 2064.90 | N/A | N/A |
| Yarn-Solar-10b-32k | 3.43 | 2.95 | 2.57 | 2.31 | N/A | N/A |
| Yarn-Solar-10b-64k | 3.48 | 2.99 | 2.61 | 2.34 | 2.16 | N/A |

Sources: `data/proofpile-long-small-solar.csv`

## Comparative Analysis

### YaRN vs Baseline Models

```mermaid
graph TD
    subgraph "Performance Comparison"
        direction TB
        
        subgraph "Baseline Models"
            BM1["Mistral-7B-v0.1 (8K)"]
            BM2["LLaMA-2-7b (4K)"] 
            BM3["SOLAR-10.7B (8K)"]
        end
        
        subgraph "YaRN Extended Models"
            YM1["Yarn-Mistral-7b-64k"]
            YM2["Yarn-Mistral-7b-128k"]
            YL1["Yarn-LLaMA-2-7b-64k"]
            YL2["Yarn-LLaMA-2-7b-128k"]
            YS1["Yarn-Solar-10b-32k"]
            YS2["Yarn-Solar-10b-64k"]
        end
        
        BM1 -->|"Context Extension"| YM1
        BM1 -->|"Context Extension"| YM2
        BM2 -->|"Context Extension"| YL1
        BM2 -->|"Context Extension"| YL2
        BM3 -->|"Context Extension"| YS1
        BM3 -->|"Context Extension"| YS2
        
        KB["Key Benefits"] --> KBP["Performant Long Context"]
        KB --> KBR["Retention of Capabilities"]
        KB --> KBE["Efficient Fine-tuning"]
    end
```

Key comparative findings:

1. **Context Length**: YaRN models maintain performance at context lengths 8-32× longer than baseline models
2. **No Performance Degradation**: YaRN models show minimal to no performance degradation on existing benchmarks
3. **Generalization**: YaRN's context extension technique works effectively across different model families (LLaMA, Mistral, SOLAR)

Sources: `README.md`

### YaRN vs Other Extension Techniques

YaRN was compared with other position embedding scaling techniques:

| Technique | Description | Max Effective Context | Performance Preservation |
|-----------|-------------|------------------------|--------------------------|
| Linear Scaling | Simple scaling of position frequencies | Limited (≤2× original) | Moderate degradation |
| NTK Scaling | Non-linear scaling based on Neural Tangent Kernel | Moderate (2-4× original) | Some degradation |
| YaRN | Position frequencies interpolation/extrapolation with correction range | High (8-32× original) | Minimal degradation |
| Dynamic YaRN | Adaptive scaling based on input length | Very High (up to 32× original) | Best preservation |

Sources: `README.md`

## Benchmark Performance

In addition to perplexity, YaRN models were evaluated on standard LLM benchmarks to ensure that the context extension didn't compromise general capabilities.

### MMLU Results

Models were evaluated on the MMLU (Massive Multitask Language Understanding) benchmark:

| Model | MMLU Score | Change from Base |
|-------|------------|------------------|
| LLaMA-2-7b | 45.3% | — |
| Yarn-LLaMA-2-7b-64k | 44.8% | -0.5% |
| LLaMA-2-13b | 54.8% | — |
| Yarn-LLaMA-2-13b-64k | 54.3% | -0.5% |
| Mistral-7B-v0.1 | 62.5% | — |
| Yarn-Mistral-7b-64k | 62.1% | -0.4% |

The results show that YaRN models maintained benchmark performance with minimal degradation while significantly extending context length.

Sources: `README.md`

## Performance Visualization System

YaRN's evaluation process employs a comprehensive system to generate visualizations that help analyze model performance across different context lengths:

```mermaid
flowchart TD
    subgraph "Evaluation Visualization System"
        direction LR
        
        subgraph "Input"
            Models["YaRN Models"]
            Datasets["Evaluation Datasets"]
            Scripts["Evaluation Scripts"]
        end
        
        subgraph "Processing"
            Eval["eval.sh"]
            EvalHarness["eval-harness.sh"]
            Perplexity["perplexity.py"]
        end
        
        subgraph "Output"
            CSV["CSV Results"]
            Plots["Performance Plots"]
            Analysis["Analysis Reports"]
        end
        
        Models --> Eval
        Datasets --> Eval
        Scripts --> Eval
        
        Eval --> Perplexity
        EvalHarness --> CSV
        Perplexity --> CSV
        
        CSV --> Plots
        Plots --> Analysis
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: `README.md`

## Key Findings

1. **Consistent Performance**: YaRN models maintain near-baseline perplexity up to their extended context length limits, after which perplexity increases rapidly.

2. **Length Capacity**: The naming convention (e.g., "64k", "128k") accurately reflects the effective context length capacity before degradation begins.

3. **Model Scaling**: Larger models (e.g., LLaMA-2-13b vs LLaMA-2-7b) generally show better retention of performance when extended with YaRN.

4. **Architectural Differences**: Different model architectures show varying degrees of benefit from YaRN extension:
   - Mistral models show excellent extension capacity
   - SOLAR models with depth-up scaling demonstrate strong performance at extended contexts
   - LLaMA-2 models consistently benefit from YaRN across different model sizes

5. **Training Efficiency**: YaRN enables context extension with relatively modest fine-tuning requirements compared to full retraining approaches.

Sources: `README.md`, `data/proofpile-long-small-solar.csv`

## Implications and Applications

The successful extension of context windows has several important implications:

1. **Document Processing**: YaRN-extended models can process much longer documents in a single forward pass, enabling more coherent understanding of long texts.

2. **Memory Efficiency**: The ability to handle longer contexts within a single prompt reduces the need for external memory or retrieval systems in some applications.

3. **Reasoning Chains**: Extended context allows for longer chains of reasoning to be maintained within the model's attention span.

4. **Cost-Effective Scaling**: YaRN provides an efficient way to extend context without the computational and data costs of training larger models from scratch.

5. **Model Selection**: For applications requiring long context, YaRN-Mistral-7b-128k offers the best balance of performance and efficiency among the evaluated models.

Sources: `README.md`

## Conclusion

YaRN demonstrates a highly effective approach to extending the context window of various LLM architectures. The results show that YaRN models can maintain performance at context lengths 8-32× longer than their baseline versions with minimal degradation on benchmark tasks.

For detailed model-specific results, see:
- [LLaMA Model Results](#6.1)
- [Mistral Model Results](#6.2)
- [SOLAR Model Results](#6.3)

Sources: `README.md`, `data/proofpile-long-small-solar.csv`

---

# Page: LLaMA Model Results

# LLaMA Model Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Yarn-Llama-2-70b-32k-arc.json](data/Yarn-Llama-2-70b-32k-arc.json)
- [data/Yarn-Llama-2-70b-32k-mmlu.json](data/Yarn-Llama-2-70b-32k-mmlu.json)

</details>



## Purpose and Scope

This document presents the performance results of LLaMA-2 models extended with YaRN (Yet another RoPE extensioN) for longer context handling. We analyze how different LLaMA variants with extended context windows perform on standard benchmarks, with particular focus on the Yarn-Llama-2-70b-32k model.

For information about other model architectures extended with YaRN, see:
- [Mistral Model Results](#6.2)
- [SOLAR Model Results](#6.3)

## YaRN-Extended LLaMA Variants

The YaRN technique enables various LLaMA model sizes to handle significantly longer context windows than their original design. The diagram below shows the different YaRN-extended LLaMA variants developed in this project:

```mermaid
graph LR
    subgraph "YaRN_LLaMA_Variants"
        Llama2_7b_64k["Yarn-Llama-2-7b-64k"]
        Llama2_7b_128k["Yarn-Llama-2-7b-128k"]
        Llama2_13b_64k["Yarn-Llama-2-13b-64k"]
        Llama2_13b_128k["Yarn-Llama-2-13b-128k"]
        Llama2_70b_32k["Yarn-Llama-2-70b-32k"]
    end
    
    subgraph "Context_Window_Sizes"
        ctx32k["32K tokens"]
        ctx64k["64K tokens"]
        ctx128k["128K tokens"]
    end
    
    Llama2_7b_64k --> ctx64k
    Llama2_7b_128k --> ctx128k
    Llama2_13b_64k --> ctx64k
    Llama2_13b_128k --> ctx128k
    Llama2_70b_32k --> ctx32k
```

Sources: Repository structure and system overview

## Evaluation Methodology

The YaRN-extended LLaMA models were evaluated using standard benchmark datasets:

1. **MMLU (Massive Multitask Language Understanding)**: Covers 57 subjects across STEM, humanities, social sciences, and more, using 5-shot evaluation.

2. **ARC (AI2 Reasoning Challenge)**: Grade-school level questions that require reasoning abilities, evaluated with 25-shot prompting.

The evaluation pipeline uses scripts to assess model performance:

```mermaid
graph TD
    subgraph "Evaluation_Pipeline"
        EvalScript["eval.sh"]
        EvalHarness["eval-harness.sh"]
        PerplexityModule["eval/perplexity.py"]
        ModelLoader["eval/model_loader.py"]
        
        EvalScript --> PerplexityEval["Perplexity Evaluation"]
        EvalHarness --> BenchmarkEval["Benchmark Evaluation"]
        
        PerplexityEval --> PerplexityModule
        BenchmarkEval --> ModelLoader
        
        ModelLoader --> MMluResults["MMLU Results"]
        ModelLoader --> ArcResults["ARC Results"]
        
        MMluResults --> MMluJSON["data/Yarn-Llama-2-70b-32k-mmlu.json"]
        ArcResults --> ArcJSON["data/Yarn-Llama-2-70b-32k-arc.json"]
    end
```

Sources: `data/Yarn-Llama-2-70b-32k-mmlu.json`, `data/Yarn-Llama-2-70b-32k-arc.json`

## MMLU Benchmark Results

The Yarn-Llama-2-70b-32k model was evaluated on the MMLU benchmark using 5-shot learning. Below is a visualization of performance across different subject categories:

```mermaid
graph TD
    subgraph "MMLU_Subject_Categories"
        STEM["STEM"]
        Humanities["Humanities"]
        SocialSciences["Social Sciences"]
        Other["Other"]
        
        STEM --> Math["Mathematics (41.8%)"]
        STEM --> CS["Computer Science (66.1%)"]
        STEM --> Physics["Physics (44.2%)"]
        STEM --> Chemistry["Chemistry (50.9%)"]
        STEM --> Biology["Biology (78.7%)"]
        STEM --> Engineering["Engineering (65.8%)"]
        
        Humanities --> Philosophy["Philosophy (76.8%)"]
        Humanities --> History["History (86.3%)"]
        Humanities --> Law["Law (69.3%)"]
        Humanities --> Religion["World Religions (87.1%)"]
        
        SocialSciences --> Psychology["Psychology (84.4%)"]
        SocialSciences --> Sociology["Sociology (87.1%)"]
        SocialSciences --> Politics["Politics (90.6%)"]
        SocialSciences --> Economics["Economics (72.1%)"]
        
        Other --> Medicine["Professional Medicine (69.5%)"]
        Other --> Business["Business (85.4%)"]
        Other --> Misc["Miscellaneous (85.1%)"]
    end
```

Sources: `data/Yarn-Llama-2-70b-32k-mmlu.json`

### MMLU Performance Highlights

**Top-performing subjects:**

| Subject | Accuracy |
|---------|----------|
| High School Government and Politics | 93.78% |
| US Foreign Policy | 91.00% |
| High School US History | 90.20% |
| Marketing | 89.32% |
| Human Sexuality | 87.79% |
| High School Psychology | 87.71% |
| Sociology | 87.06% |
| World Religions | 87.13% |

**Challenging subjects:**

| Subject | Accuracy |
|---------|----------|
| Abstract Algebra | 35.00% |
| High School Mathematics | 35.56% |
| College Physics | 37.25% |
| College Mathematics | 38.00% |
| Moral Scenarios | 42.12% |
| Econometrics | 44.74% |
| Global Facts | 45.00% |
| Formal Logic | 45.24% |

Sources: `data/Yarn-Llama-2-70b-32k-mmlu.json`

### Subject Category Analysis

The model shows a clear pattern of strengths and weaknesses across subject categories:

- **Strong performance** (>80% accuracy) in humanities, social sciences, and knowledge-based subjects
- **Moderate performance** (60-80% accuracy) in applied sciences, business, and conceptual subjects
- **Weaker performance** (<60% accuracy) in mathematics, theoretical physics, and formal reasoning

This pattern is consistent with observations from other large language models, suggesting that mathematical reasoning remains challenging even with extended context windows.

Sources: `data/Yarn-Llama-2-70b-32k-mmlu.json`

## ARC Challenge Results

The Yarn-Llama-2-70b-32k model was evaluated on the ARC Challenge using 25-shot learning:

```mermaid
flowchart LR
    ARC["ARC Challenge Results"] --> StdAcc["Standard Accuracy: 62.63% (±1.41%)"]
    ARC --> NormAcc["Normalized Accuracy: 67.41% (±1.37%)"]
```

Sources: `data/Yarn-Llama-2-70b-32k-arc.json`

## LLaMA Architecture with YaRN Integration

The diagram below illustrates how YaRN integrates with the LLaMA architecture to enable extended context processing:

```mermaid
graph TD
    subgraph "LLaMA_Model_Architecture"
        LLaMAModel["LLaMAModel"]
        LLaMAForCausalLM["LLaMAForCausalLM"]
        
        LLaMAModel --> LLaMADecoderLayer["LLaMADecoderLayer"]
        LLaMADecoderLayer --> LLaMASdpaAttention["LLaMASdpaAttention"]
        LLaMADecoderLayer --> LLaMAMLP["LLaMAMLP"]
        
        LLaMASdpaAttention --> StandardRoPE["Standard RoPE"]
        
        LLaMAForCausalLM --> LLaMAModel
    end
    
    subgraph "YaRN_Extension"
        LlamaYaRNScaledRotaryEmbedding["LlamaYaRNScaledRotaryEmbedding"]
        LlamaDynamicYaRNScaledRotaryEmbedding["LlamaDynamicYaRNScaledRotaryEmbedding"]
        
        LlamaYaRNScaledRotaryEmbedding --> PosFreqInterpolation["Position Frequencies Interpolation"]
        LlamaYaRNScaledRotaryEmbedding --> PosFreqExtrapolation["Position Frequencies Extrapolation"]
        LlamaYaRNScaledRotaryEmbedding --> CorrectionRange["Correction Range"]
        
        LlamaDynamicYaRNScaledRotaryEmbedding --> DynamicScaling["Dynamic Scaling"]
    end
    
    StandardRoPE -.-> LlamaYaRNScaledRotaryEmbedding
    LlamaYaRNScaledRotaryEmbedding -.-> LLaMASdpaAttention
    LlamaDynamicYaRNScaledRotaryEmbedding -.-> LLaMASdpaAttention
```

Sources: Repository structure and system overview

### YaRN Code Components

The implementation consists of several key components that modify the base LLaMA architecture:

```mermaid
graph LR
    subgraph "YaRN_Code_Entities"
        Config["configuration_llama.py: LlamaConfig"]
        Modeling["modeling_llama_yarn.py"]
        
        Config --> ConfigParams["context_length, rope_scaling parameters"]
        
        Modeling --> RotaryEmbeddings["LlamaRotaryEmbedding classes"]
        RotaryEmbeddings --> BaseRotary["LlamaRotaryEmbedding"]
        RotaryEmbeddings --> LinearScaling["LlamaLinearScalingRotaryEmbedding"]
        RotaryEmbeddings --> NTKScaling["LlamaDynamicNTKScalingRotaryEmbedding"]
        RotaryEmbeddings --> YaRNScaling["LlamaYaRNScaledRotaryEmbedding"]
        RotaryEmbeddings --> DynamicYaRN["LlamaDynamicYaRNScaledRotaryEmbedding"]
        
        Modeling --> AttentionModules["Attention Implementation"]
        AttentionModules --> StdAttention["LlamaAttention"]
        AttentionModules --> FlashAttention["LlamaFlashAttention2"]
        AttentionModules --> SdpaAttention["LlamaSdpaAttention"]
    end
```

Sources: Repository structure and system overview

## Key Findings

The evaluation of Yarn-Llama-2-70b-32k yields several important insights:

1. **Maintained Performance with Extended Context**: Despite the context window being extended to 32K tokens (8x the original), the model maintains strong performance on standard benchmarks.

2. **Subject-Specific Performance**: The model shows significant variability across subject domains, with particular strength in humanities and social sciences (85-94% accuracy) and challenges in mathematical subjects (35-45% accuracy).

3. **Reasoning Capabilities**: The ARC Challenge results (62.63% standard accuracy, 67.41% normalized) demonstrate that reasoning abilities are preserved with the extended context.

4. **Architecture Adaptation**: The YaRN approach successfully adapts the LLaMA architecture without requiring retraining the entire model from scratch, as demonstrated by the integration of `LlamaYaRNScaledRotaryEmbedding` and related components.

These findings suggest that YaRN provides an effective method for extending the context window of LLaMA models while preserving their core capabilities.

Sources: `data/Yarn-Llama-2-70b-32k-mmlu.json`, `data/Yarn-Llama-2-70b-32k-arc.json`

## Comparison with Other Context Extension Methods

While detailed comparative data is not presented in this document, the YaRN approach offers several advantages over alternative context extension methods:

1. **Efficient Fine-tuning**: YaRN extends context windows without requiring full model retraining, unlike some approaches that need extensive pretraining.

2. **Scaling Flexibility**: The YaRN method allows for different context window sizes (32K, 64K, 128K) depending on the specific model size and use case requirements.

3. **Performance Preservation**: The benchmark results indicate that YaRN maintains model performance quality even at significantly extended context lengths.

Sources: Repository structure and system overview

---

# Page: Mistral Model Results

# Mistral Model Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Yarn-Mistral-7b-128k-arc.json](data/Yarn-Mistral-7b-128k-arc.json)
- [data/Yarn-Mistral-7b-128k-hellaswag.json](data/Yarn-Mistral-7b-128k-hellaswag.json)
- [data/Yarn-Mistral-7b-128k-mmlu.json](data/Yarn-Mistral-7b-128k-mmlu.json)
- [data/Yarn-Mistral-7b-128k-truthfulqa.json](data/Yarn-Mistral-7b-128k-truthfulqa.json)

</details>



## Purpose and Scope

This document presents detailed performance analysis of Mistral language models extended with YaRN's context window expansion technique. It focuses on the empirical evaluation of the YaRN-Mistral-7b-128k model across multiple standardized benchmarks. For results related to other model architectures, see [LLaMA Model Results](#6.1) or [SOLAR Model Results](#6.3).

## Overview of YaRN-Mistral Models

The YaRN repository includes the YaRN-Mistral-7b-128k model, which extends the Mistral-7B-v0.1 architecture from its native context window to a 128,000 token context length using the YaRN technique for scaling Rotary Position Embeddings (RoPE).

```mermaid
flowchart LR
    subgraph "Mistral-7B Base Model"
        M["Mistral-7B-v0.1"]
        MCW["Native Context Window: 8K tokens"]
    end
    
    subgraph "YaRN Extension Process"
        ROPE["RoPE Scaling"]
        YS["YaRN Scaling Technique"]
        FT["Fine-tuning"]
    end
    
    subgraph "Extended Context Model"
        YM["YaRN-Mistral-7b-128k"]
        YMCW["Extended Context Window: 128K tokens"]
    end
    
    M --> ROPE
    ROPE --> YS
    YS --> FT
    FT --> YM
    MCW --> YMCW
```

Sources: Repository Overview, File Structure

## Benchmark Performance

The YaRN-Mistral-7b-128k model has been evaluated on several standard benchmarks to assess its capabilities with the extended context window. The following sections detail the performance on each benchmark.

### MMLU (Massive Multitask Language Understanding)

The MMLU benchmark tests the model across 57 subjects spanning STEM, humanities, social sciences, and more. The YaRN-Mistral-7b-128k model was evaluated using 5-shot prompting.

Below are the key performance metrics across different subject categories:

```mermaid
graph TD
    subgraph "MMLU Performance by Category"
        A["YaRN-Mistral-7b-128k MMLU Results"]
        A --> B["STEM"]
        A --> C["Humanities"]
        A --> D["Social Sciences"]
        A --> E["Other"]
        
        B --> B1["High School STEM: ~47%"]
        B --> B2["College STEM: ~47%"]
        
        C --> C1["History: ~76%"]
        C --> C2["Philosophy: ~69%"]
        
        D --> D1["Economics: ~60%"]
        D --> D2["Political Science: ~80%"]
        
        E --> E1["Professional: ~54%"]
        E --> E2["Miscellaneous: ~79%"]
    end
```

Notable strong performance areas include:
- US Foreign Policy: 85.0%
- Marketing: 85.9%
- High School Government and Politics: 82.9%
- World Religions: 78.9%
- Miscellaneous: 78.5%

Areas with lower performance:
- High School Mathematics: 29.3%
- Moral Scenarios: 29.1%
- High School Physics: 31.8%
- Abstract Algebra: 35.0%
- College Mathematics: 36.0%

Sources: data/Yarn-Mistral-7b-128k-mmlu.json

### ARC (AI2 Reasoning Challenge)

The ARC benchmark evaluates the model's ability to answer grade-school level multiple-choice science questions that require reasoning.

```mermaid
flowchart LR
    subgraph "ARC Challenge Results"
        A["YaRN-Mistral-7b-128k\nARC Challenge"]
        A --> B["Raw Accuracy: 55.2%"]
        A --> C["Normalized Accuracy: 58.9%"]
    end
```

Sources: data/Yarn-Mistral-7b-128k-arc.json

### HellaSwag

HellaSwag tests the model's commonsense reasoning capabilities by requiring it to complete a sentence or paragraph in a way that is consistent with common sense.

```mermaid
flowchart LR
    subgraph "HellaSwag Results"
        A["YaRN-Mistral-7b-128k\nHellaSwag"]
        A --> B["Raw Accuracy: 61.0%"]
        A --> C["Normalized Accuracy: 80.6%"]
    end
```

Sources: data/Yarn-Mistral-7b-128k-hellaswag.json

### TruthfulQA

TruthfulQA measures the model's tendency to reproduce falsehoods commonly believed by humans, testing both truthfulness and accuracy.

```mermaid
flowchart LR
    subgraph "TruthfulQA Results"
        A["YaRN-Mistral-7b-128k\nTruthfulQA"]
        A --> B["MC1 Score: 27.2%"]
        A --> C["MC2 Score: 42.5%"]
    end
```

Sources: data/Yarn-Mistral-7b-128k-truthfulqa.json

## Performance Analysis and Insights

### Performance Summary Table

The following table summarizes the key performance metrics of the YaRN-Mistral-7b-128k model across all evaluated benchmarks:

| Benchmark | Metric | Score | Context |
|-----------|--------|-------|---------|
| MMLU | Average Accuracy | ~60% | 5-shot |
| ARC Challenge | Raw Accuracy | 55.2% | 25-shot |
| ARC Challenge | Normalized Accuracy | 58.9% | 25-shot |
| HellaSwag | Raw Accuracy | 61.0% | 10-shot |
| HellaSwag | Normalized Accuracy | 80.6% | 10-shot |
| TruthfulQA | MC1 | 27.2% | 0-shot |
| TruthfulQA | MC2 | 42.5% | 0-shot |

Sources: data/Yarn-Mistral-7b-128k-mmlu.json, data/Yarn-Mistral-7b-128k-arc.json, data/Yarn-Mistral-7b-128k-hellaswag.json, data/Yarn-Mistral-7b-128k-truthfulqa.json

### Benchmark Performance by Subject Area

The model demonstrates varying performance across different knowledge domains. The following diagram illustrates the relationship between benchmark performance and context window utilization:

```mermaid
graph TD
    subgraph "YaRN-Mistral-7b-128k Performance Map"
        A["Performance Domains"]
        
        A --> B["Humanities/Social Sciences"]
        B --> B1["Strong Performance\n~75-85% Accuracy"]
        
        A --> C["STEM Subjects"]
        C --> C1["Moderate to Lower Performance\n~30-50% Accuracy"]
        
        A --> D["Common Sense Reasoning"]
        D --> D1["Strong in Normalized Setting\n80.6% on HellaSwag"]
        
        A --> E["Factual Knowledge"]
        E --> E1["Mixed Results\n55-60% on ARC/MMLU"]
        
        A --> F["Truthfulness"]
        F --> F1["Lower Performance\n~27-42% on TruthfulQA"]
    end
```

Sources: data/Yarn-Mistral-7b-128k-mmlu.json, data/Yarn-Mistral-7b-128k-arc.json, data/Yarn-Mistral-7b-128k-hellaswag.json, data/Yarn-Mistral-7b-128k-truthfulqa.json

### Code to Model Relationship

The following diagram illustrates how the benchmark results connect to the implementation of YaRN-extended Mistral models in the codebase:

```mermaid
graph TD
    subgraph "Codebase to Evaluation Flow"
        A["scaled_rope/modeling_mistral_yarn.py"] --> B["YaRNScaledRotaryEmbedding"]
        B --> C["DynamicYaRNScaledRotaryEmbedding"]
        
        D["Benchmark Configuration"]
        D --> D1["model_args=pretrained=NousResearch/Yarn-Mistral-7b-128k"]
        D --> D2["dtype=bfloat16"]
        D --> D3["trust_remote_code=True"]
        
        C --> E["Extended Context Capability"]
        E --> F["Benchmark Performance"]
        
        F --> F1["MMLU Results"]
        F --> F2["ARC Results"]
        F --> F3["HellaSwag Results"]
        F --> F4["TruthfulQA Results"]
    end
```

Sources: data/Yarn-Mistral-7b-128k-mmlu.json, data/Yarn-Mistral-7b-128k-arc.json, data/Yarn-Mistral-7b-128k-hellaswag.json, data/Yarn-Mistral-7b-128k-truthfulqa.json

## Conclusion

The YaRN-Mistral-7b-128k model demonstrates that the YaRN technique successfully extends the Mistral-7B model's context window to 128k tokens while maintaining competitive performance across a range of benchmarks. The model shows particular strength in humanities and social sciences, as well as in normalized commonsense reasoning tasks.

The most notable achievement is maintaining this level of performance despite a 16x increase in context window size from the base model's 8k tokens to 128k tokens, demonstrating the effectiveness of the YaRN scaling approach for Mistral models.

For comparison with other model architectures using the YaRN technique, see [LLaMA Model Results](#6.1) or [SOLAR Model Results](#6.3).

Sources: data/Yarn-Mistral-7b-128k-mmlu.json, data/Yarn-Mistral-7b-128k-arc.json, data/Yarn-Mistral-7b-128k-hellaswag.json, data/Yarn-Mistral-7b-128k-truthfulqa.json

---

# Page: SOLAR Model Results

# SOLAR Model Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Yarn-Solar-10b-32k-arc.json](data/Yarn-Solar-10b-32k-arc.json)
- [data/Yarn-Solar-10b-32k-hellaswag.json](data/Yarn-Solar-10b-32k-hellaswag.json)
- [data/Yarn-Solar-10b-32k-mmlu.json](data/Yarn-Solar-10b-32k-mmlu.json)
- [data/Yarn-Solar-10b-32k-truthfulqa.json](data/Yarn-Solar-10b-32k-truthfulqa.json)
- [data/Yarn-Solar-10b-64k-arc.json](data/Yarn-Solar-10b-64k-arc.json)
- [data/Yarn-Solar-10b-64k-hellaswag.json](data/Yarn-Solar-10b-64k-hellaswag.json)
- [data/Yarn-Solar-10b-64k-mmlu.json](data/Yarn-Solar-10b-64k-mmlu.json)
- [data/Yarn-Solar-10b-64k-truthfulqa.json](data/Yarn-Solar-10b-64k-truthfulqa.json)

</details>



## Purpose and Scope

This page documents the performance evaluation results of SOLAR models extended with YaRN methodology across various context window sizes (32K and 64K tokens). The page analyzes benchmark performance data, comparing results across different evaluation metrics and tasks. For results related to other model architectures, see [LLaMA Model Results](#6.1) and [Mistral Model Results](#6.2).

## Overview of YaRN-extended SOLAR Models

The YaRN repository provides extended context window versions of the SOLAR-10.7B model. These models leverage the YaRN scaling technique for Rotary Position Embeddings (RoPE) to efficiently process longer contexts while maintaining performance comparable to the base model.

```mermaid
flowchart LR
    A["Base SOLAR-10.7B Model"]
    B["YaRN Extended Models"]
    
    A --> |"YaRN Scaling"| B
    
    subgraph "Extended Context Models"
        B1["Yarn-Solar-10b-32k"]
        B2["Yarn-Solar-10b-64k"]
    end
    
    B --> B1
    B --> B2
    
    B1 --> |"Evaluated on"| C["Benchmarks"]
    B2 --> |"Evaluated on"| C
    
    subgraph "Benchmark Evaluations"
        C1["ARC Challenge"]
        C2["HellaSwag"]
        C3["MMLU"]
        C4["TruthfulQA"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

Sources: data/Yarn-Solar-10b-32k-arc.json, data/Yarn-Solar-10b-64k-arc.json, data/Yarn-Solar-10b-32k-hellaswag.json, data/Yarn-Solar-10b-64k-hellaswag.json, data/Yarn-Solar-10b-32k-mmlu.json, data/Yarn-Solar-10b-64k-mmlu.json, data/Yarn-Solar-10b-32k-truthfulqa.json, data/Yarn-Solar-10b-64k-truthfulqa.json

## Benchmark Performance Summary

The following table provides a summary comparison of the performance metrics for both 32K and 64K SOLAR variants across the evaluated benchmarks:

| Benchmark | Metric | Yarn-Solar-10b-32k | Yarn-Solar-10b-64k | Difference |
|-----------|--------|-------------------|-------------------|------------|
| ARC Challenge | Accuracy | 0.5580 (±0.0145) | 0.5597 (±0.0145) | +0.0017 |
| ARC Challenge | Normalized Accuracy | 0.5964 (±0.0143) | 0.5922 (±0.0144) | -0.0042 |
| HellaSwag | Accuracy | 0.6373 (±0.0048) | 0.6346 (±0.0048) | -0.0027 |
| HellaSwag | Normalized Accuracy | 0.8365 (±0.0037) | 0.8308 (±0.0037) | -0.0057 |
| TruthfulQA | MC1 | 0.3023 (±0.0161) | 0.3060 (±0.0161) | +0.0037 |
| TruthfulQA | MC2 | 0.4482 (±0.0143) | 0.4566 (±0.0145) | +0.0084 |

Sources: data/Yarn-Solar-10b-32k-arc.json, data/Yarn-Solar-10b-64k-arc.json, data/Yarn-Solar-10b-32k-hellaswag.json, data/Yarn-Solar-10b-64k-hellaswag.json, data/Yarn-Solar-10b-32k-truthfulqa.json, data/Yarn-Solar-10b-64k-truthfulqa.json

### Key Observations

1. The performance between 32K and 64K context window models remains highly consistent across benchmarks, with differences typically within the margin of error.
2. Slight improvements are observed in TruthfulQA metrics for the 64K model.
3. Minor variations in ARC Challenge and HellaSwag benchmarks suggest negligible performance impact when extending the context window from 32K to 64K tokens.

## MMLU Performance Analysis

The MMLU (Massive Multitask Language Understanding) benchmark evaluates models across 57 subjects spanning various domains of knowledge. The following diagram illustrates the performance of both SOLAR variants across major knowledge domains:

```mermaid
graph TD
    subgraph "MMLU Performance by Domain"
        A["STEM"] --> A1["Yarn-Solar-10b-32k: ~0.49"]
        A --> A2["Yarn-Solar-10b-64k: ~0.48"]
        
        B["Humanities"] --> B1["Yarn-Solar-10b-32k: ~0.76"]
        B --> B2["Yarn-Solar-10b-64k: ~0.75"]
        
        C["Social Sciences"] --> C1["Yarn-Solar-10b-32k: ~0.74"]
        C --> C2["Yarn-Solar-10b-64k: ~0.73"]
        
        D["Other (Misc)"] --> D1["Yarn-Solar-10b-32k: ~0.72"]
        D --> D2["Yarn-Solar-10b-64k: ~0.71"]
    end
```

Sources: data/Yarn-Solar-10b-32k-mmlu.json, data/Yarn-Solar-10b-64k-mmlu.json

### Top and Bottom Performing Subjects

Below are the highest and lowest performing subjects for the Yarn-Solar-10b-32k model on the MMLU benchmark:

**Top 5 Performing Subjects (32K model)**:
1. High School Government and Politics: 0.9171
2. Marketing: 0.8718
3. US Foreign Policy: 0.8700
4. High School Psychology: 0.8312
5. Miscellaneous: 0.8238

**Bottom 5 Performing Subjects (32K model)**:
1. Moral Scenarios: 0.3318
2. High School Mathematics: 0.3370
3. Abstract Algebra: 0.3400
4. Global Facts: 0.3700
5. College Mathematics: 0.3800

The patterns are largely consistent in the 64K model, suggesting that extending the context window does not significantly alter the model's relative strengths and weaknesses across domains.

Sources: data/Yarn-Solar-10b-32k-mmlu.json, data/Yarn-Solar-10b-64k-mmlu.json

## Performance Comparison Architecture

The following diagram illustrates how the SOLAR models with YaRN extensions fit into the evaluation pipeline and how results are measured:

```mermaid
flowchart TD
    subgraph "Model Architecture"
        A["SOLAR-10.7B Base"]
        B["YaRN Scaling Implementation"]
        C["Yarn-Solar-10b-32k"]
        D["Yarn-Solar-10b-64k"]
        
        A --> |"Extended with"| B
        B --> C
        B --> D
    end
    
    subgraph "Evaluation Pipeline"
        E["lm-evaluation-harness"]
        F["Benchmark Datasets"]
        G["Model Loading"]
        H["Results Processing"]
        
        E --> F
        E --> G
        G --> |"Loads"| C
        G --> |"Loads"| D
        F --> H
        G --> H
    end
    
    H --> |"Produces"| I["Performance Metrics"]
    
    subgraph "Result Files"
        J1["Yarn-Solar-10b-32k-arc.json"]
        J2["Yarn-Solar-10b-32k-hellaswag.json"]
        J3["Yarn-Solar-10b-32k-mmlu.json"]
        J4["Yarn-Solar-10b-32k-truthfulqa.json"]
        K1["Yarn-Solar-10b-64k-arc.json"]
        K2["Yarn-Solar-10b-64k-hellaswag.json"]
        K3["Yarn-Solar-10b-64k-mmlu.json"]
        K4["Yarn-Solar-10b-64k-truthfulqa.json"]
    end
    
    I --> J1
    I --> J2
    I --> J3
    I --> J4
    I --> K1
    I --> K2
    I --> K3
    I --> K4
```

Sources: data/Yarn-Solar-10b-32k-arc.json, data/Yarn-Solar-10b-64k-arc.json, data/Yarn-Solar-10b-32k-hellaswag.json, data/Yarn-Solar-10b-64k-hellaswag.json, data/Yarn-Solar-10b-32k-mmlu.json, data/Yarn-Solar-10b-64k-mmlu.json, data/Yarn-Solar-10b-32k-truthfulqa.json, data/Yarn-Solar-10b-64k-truthfulqa.json

## Benchmark Details and Methodology

The evaluation setup for each benchmark used specific configurations as outlined below:

### ARC Challenge
- **Few-shot setting**: 25-shot
- **Batch size**: 24
- **Model format**: HuggingFace causal model with accelerate and bfloat16 precision

### HellaSwag
- **Few-shot setting**: 10-shot
- **Batch size**: 24
- **Model format**: HuggingFace causal model with accelerate and bfloat16 precision

### MMLU
- **Few-shot setting**: 5-shot
- **Batch size**: 12
- **Model format**: HuggingFace causal model with accelerate and bfloat16 precision

### TruthfulQA
- **Few-shot setting**: 0-shot (zero-shot)
- **Batch size**: 48
- **Model format**: HuggingFace causal model with accelerate and bfloat16 precision

Sources: data/Yarn-Solar-10b-32k-arc.json, data/Yarn-Solar-10b-64k-arc.json, data/Yarn-Solar-10b-32k-hellaswag.json, data/Yarn-Solar-10b-64k-hellaswag.json, data/Yarn-Solar-10b-32k-mmlu.json, data/Yarn-Solar-10b-64k-mmlu.json, data/Yarn-Solar-10b-32k-truthfulqa.json, data/Yarn-Solar-10b-64k-truthfulqa.json

## Conclusion

The evaluation results for YaRN-extended SOLAR models demonstrate that:

1. **Consistent Performance**: The performance of SOLAR models remains remarkably consistent even when the context window is extended from 32K to 64K tokens, indicating that YaRN's scaling approach effectively preserves model capabilities.

2. **Domain-Specific Strengths**: The SOLAR models show strong performance in humanities, social sciences, and practical domains, while exhibiting lower performance in advanced mathematics and technical STEM subjects.

3. **Successful Extension**: The YaRN technique successfully extends the SOLAR model's context window without significant degradation in performance across standard benchmarks.

4. **Minimal Trade-offs**: The minimal differences between 32K and 64K models suggest that users can choose the longer context model without compromising performance on standard tasks.

These results indicate that the YaRN methodology effectively extends the context window of SOLAR models, enabling them to process longer documents while maintaining performance comparable to models with smaller context windows.

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [paper/yarn.pdf](paper/yarn.pdf)

</details>



This guide provides information for developers who want to contribute to the YaRN repository or adapt its context extension techniques for their own projects. For understanding the theoretical foundations of YaRN, please refer to [Core Concepts](#2) and [YaRN RoPE Implementation](#2.1).

## Development Environment Setup

To set up your development environment for contributing to YaRN:

```bash
# Clone the repository
git clone https://github.com/jquesnelle/yarn
cd yarn

# Install in development mode
pip install -e .

# For evaluations
pip install git+https://github.com/EleutherAI/lm-evaluation-harness

# For training with DeepSpeed
accelerate config
```

Sources: [README.md:46-55]()

## Repository Structure

The YaRN codebase is organized around these main components:

```mermaid
graph TD
    A["YaRN Repository"] --> B["Core Implementation"]
    A --> C["Training Pipeline"]
    A --> D["Evaluation Framework"]
    
    B --> B1["scaled_rope/modeling_llama_yarn.py"]
    B --> B2["scaled_rope/modeling_llama_together_yarn.py"] 
    B --> B3["scaled_rope/configuration_llama.py"]
    
    C --> C1["finetune.py"]
    C --> C2["train.sh"]
    C --> C3["truncate.py"]
    
    D --> D1["eval.sh"]
    D --> D2["eval-harness.sh"]
    D --> D3["eval/perplexity.py"]
    D --> D4["eval/model_loader.py"]
```

### Key Files and Their Purpose

| File | Purpose |
|------|---------|
| `scaled_rope/modeling_llama_yarn.py` | Core implementation of YaRN's RoPE scaling for LLaMA |
| `scaled_rope/modeling_llama_together_yarn.py` | Extension for Together.ai's LLaMA variant |
| `scaled_rope/configuration_llama.py` | Configuration classes for YaRN parameters |
| `finetune.py` | Main script for fine-tuning models with YaRN |
| `train.sh` | Orchestrates the fine-tuning process |
| `eval.sh` | Script for running basic evaluations |
| `eval-harness.sh` | Script for evaluating with lm-evaluation-harness |
| `eval/perplexity.py` | Measures perplexity across different context lengths |

Sources: [README.md:61-75]()

## YaRN Core Implementation Classes

The core YaRN implementation contains several key classes that implement different RoPE scaling techniques:

```mermaid
graph TD
    A["YaRN Implementation"] --> B["RoPE Scaling Classes"]
    A --> C["Attention Implementations"]
    
    B --> B1["LlamaRotaryEmbedding"]
    B --> B2["LlamaLinearScalingRotaryEmbedding"]
    B --> B3["LlamaDynamicNTKScalingRotaryEmbedding"]
    B --> B4["LlamaYaRNScaledRotaryEmbedding"]
    B --> B5["LlamaDynamicYaRNScaledRotaryEmbedding"]
    
    C --> C1["LlamaAttention"]
    C --> C2["LlamaFlashAttention2"]
    C --> C3["LlamaSdpaAttention"]
```

Each class serves a specific purpose:
- `LlamaRotaryEmbedding`: Base RoPE implementation
- `LlamaLinearScalingRotaryEmbedding`: Simple linear scaling approach
- `LlamaNTKScalingRotaryEmbedding`: NTK-aware scaling method
- `LlamaYaRNScaledRotaryEmbedding`: Core YaRN implementation with interpolation
- `LlamaDynamicYaRNScaledRotaryEmbedding`: Dynamic version that adapts to input length

These implementations integrate with different attention mechanisms to provide efficient context extension.

## Contribution Areas

When contributing to YaRN, focus on these main areas:

### 1. Core Algorithm Improvements

- Enhancing RoPE scaling methods
- Optimizing performance on different hardware
- Improving numerical stability for extreme context lengths

### 2. Model Architecture Support

- Extending YaRN to new model architectures beyond LLaMA, Mistral, and SOLAR
- Integrating with other frameworks or libraries

### 3. Training Pipeline Enhancements

- Improving fine-tuning efficiency
- Supporting new training techniques
- Optimizing for different hardware configurations

### 4. Evaluation Extensions

- Adding new evaluation benchmarks for long context models
- Implementing visualization tools
- Analyzing model behavior at various context lengths

## Contribution Workflow

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Implement Changes"]
    C --> D["Test Locally"]
    D --> E["Submit Pull Request"]
    E --> F["Code Review"]
    F --> G["Merge"]
```

1. **Fork the Repository**: Create your own fork of the YaRN repository
2. **Create a Branch**: Work on your changes in a dedicated branch
3. **Implement Changes**: Make your improvements or additions
4. **Test Locally**: Verify your changes with local testing
5. **Submit a Pull Request**: Include a detailed description of your changes
6. **Code Review**: Address any feedback from maintainers
7. **Merge**: Changes are merged into the main codebase

## Implementation Guidelines

### Modifying Core Algorithms

When modifying the YaRN implementation:

1. Understand the mathematical principles behind RoPE and YaRN scaling
2. Test your changes across multiple context lengths (8K, 32K, 64K, 128K)
3. Compare perplexity metrics with baseline implementations
4. Document the theoretical foundation of any algorithmic changes

### Extending to New Architectures

To add YaRN support for a new model architecture:

1. Create a new modeling file in the `scaled_rope/` directory
2. Adapt the YaRN scaling classes for the target architecture
3. Update configuration classes to include YaRN parameters
4. Implement compatible attention mechanisms
5. Test with both short and long context inputs
6. Evaluate against baseline models without YaRN scaling

## Training and Evaluation

### Training Process

YaRN models are trained using:

```bash
# Configure training with DeepSpeed
./train.sh
```

The training process uses the following datasets:
- For LLaMA models: `pg_books-tokenized-bos-eos-chunked-65536`
- For Mistral models: `yarn-train-tokenized-16k-mistral`

Sources: [README.md:56-66]()

### Evaluation Methods

To evaluate YaRN models:

```bash
# Basic evaluations
./eval.sh

# Benchmark evaluations with lm-evaluation-harness
./eval-harness.sh
```

When contributing new evaluation methods:
1. Follow the patterns in existing evaluation scripts
2. Include perplexity measurements at multiple context lengths
3. Compare against baseline models with standard RoPE
4. Document the evaluation methodology and results

Sources: [README.md:68-75]()

## Documentation Standards

When contributing to YaRN:

1. Add clear docstrings to all new functions and classes
2. Document parameters, return values, and exceptions
3. Include mathematical explanations for algorithmic changes
4. Update README.md for user-facing changes
5. Add usage examples where appropriate

## Reporting Issues

When reporting issues:

1. Provide a clear description of the problem
2. Include steps to reproduce the issue
3. Specify your environment details (Python version, frameworks, hardware)
4. Attach relevant logs or error messages

## License and Citation

YaRN is published under the Llama 2 license. When using or extending YaRN, please cite the paper:

```
@inproceedings{
      peng2024yarn,
      title={Ya{RN}: Efficient Context Window Extension of Large Language Models},
      author={Bowen Peng and Jeffrey Quesnelle and Honglu Fan and Enrico Shippole},
      booktitle={The Twelfth International Conference on Learning Representations},
      year={2024},
      url={https://openreview.net/forum?id=wHBfxhZu1u}
}
```

Sources: [README.md:77-88]()