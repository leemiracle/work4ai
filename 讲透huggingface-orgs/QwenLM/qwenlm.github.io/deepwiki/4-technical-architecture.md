<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwenlm.github.io · page 4 Technical Architecture · fetched 2026-11-18 -->

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/codeqwen1.5/index.md](content/blog/codeqwen1.5/index.md)
- [content/blog/codeqwen1.5/index.zh.md](content/blog/codeqwen1.5/index.zh.md)
- [content/blog/global-load-balance/index.md](content/blog/global-load-balance/index.md)
- [content/blog/global-load-balance/index.zh.md](content/blog/global-load-balance/index.zh.md)
- [content/blog/qwen-moe/index.md](content/blog/qwen-moe/index.md)
- [content/blog/qwen-moe/index.zh.md](content/blog/qwen-moe/index.zh.md)
- [content/blog/qwen/index.md](content/blog/qwen/index.md)
- [content/blog/qwen/index.zh.md](content/blog/qwen/index.zh.md)
- [content/blog/qwen1.5-110b/index.md](content/blog/qwen1.5-110b/index.md)
- [content/blog/qwen1.5-110b/index.zh.md](content/blog/qwen1.5-110b/index.zh.md)
- [content/blog/qwen2/index.md](content/blog/qwen2/index.md)
- [content/blog/qwen2/index.zh.md](content/blog/qwen2/index.zh.md)
- [content/publication/index.md](content/publication/index.md)

</details>



This document covers the core technical innovations and architectural decisions underlying the Qwen model family. It focuses on the transformer architecture improvements, Mixture of Experts (MoE) implementations, training methodologies, and optimization techniques that enable the Qwen models' performance and efficiency characteristics.

For information about specific model variants and their capabilities, see [Core Model Families](#2). For deployment and integration details, see [Deployment and Integration](#5).

## Core Transformer Architecture

The Qwen model family is built on a Transformer decoder architecture with several key innovations that improve performance and efficiency. The base architecture has evolved significantly from the original Qwen to Qwen2, incorporating modern techniques for better scaling and inference efficiency.

### Architecture Components

```mermaid
graph TB
    subgraph "Transformer Block"
        A["Input Embeddings"] --> B["Positional Encoding (RoPE)"]
        B --> C["Multi-Head Attention / GQA"]
        C --> D["LayerNorm + Residual"]
        D --> E["Feed Forward Network / MoE Layer"]
        E --> F["LayerNorm + Residual"]
        F --> G["Output"]
    end
    
    subgraph "Attention Mechanism"
        C --> H["Query Projection"]
        C --> I["Key Projection"]  
        C --> J["Value Projection"]
        H --> K["Attention Computation"]
        I --> K
        J --> K
        K --> L["Output Projection"]
    end
    
    subgraph "Feed Forward Options"
        E --> M["Dense FFN"]
        E --> N["MoE Layer"]
        N --> O["Router Network"]
        N --> P["Expert Networks"]
        O --> P
    end
```

**Key Architectural Features:**

- **Group Query Attention (GQA)**: Adopted across all Qwen2 model sizes for improved inference efficiency
- **RoPE Positional Encoding**: Enables context length scaling and extrapolation capabilities  
- **Tie Embedding**: Used in smaller models to increase non-embedding parameter ratio
- **Context Length Scaling**: Base models trained on 32K tokens with extrapolation to 128K

Sources: [content/blog/qwen2/index.md:61-78](), [content/blog/qwen2/index.zh.md:65-76]()

### Model Size Configurations

The Qwen family spans multiple parameter scales with different architectural choices optimized for each size:

| Model | Total Params | Non-Emb Params | GQA | Tie Embedding | Context Length |
|-------|-------------|----------------|-----|---------------|----------------|
| Qwen2-0.5B | 0.49B | 0.35B | True | True | 32K |
| Qwen2-1.5B | 1.54B | 1.31B | True | True | 32K |
| Qwen2-7B | 7.07B | 5.98B | True | False | 128K |
| Qwen2-57B-A14B | 57.41B | 56.32B | True | False | 64K |
| Qwen2-72B | 72.71B | 70.21B | True | False | 128K |

Sources: [content/blog/qwen2/index.md:62-72]()

## Mixture of Experts Innovations

The Qwen1.5-MoE models introduce several architectural innovations that improve upon traditional MoE designs, achieving 7B-level performance with only 2.7B activated parameters.

### MoE Architecture Design

```mermaid
graph LR
    subgraph "Input Processing"
        A["Input Tokens"] --> B["Router Network"]
    end
    
    subgraph "Expert Selection"
        B --> C["Shared Experts (4)"]
        B --> D["Routing Experts (60)"]
        D --> E["Top-K Selection (K=4)"]
    end
    
    subgraph "Expert Networks"
        C --> F["Always Activated"]
        E --> G["Expert_1"]
        E --> H["Expert_2"] 
        E --> I["Expert_3"]
        E --> J["Expert_4"]
        F --> K["Output Aggregation"]
        G --> K
        H --> K
        I --> K
        J --> K
    end
    
    subgraph "Fine-grained Design"
        L["Traditional FFN"] --> M["Split into Segments"]
        M --> N["64 Total Experts"]
        N --> O["More Experts, Same Params"]
    end
```

**Key MoE Innovations:**

1. **Fine-grained Experts**: 64 experts total instead of traditional 8, achieved by splitting FFN layers into segments
2. **Shared + Routing Expert Design**: 4 always-activated shared experts + 60 routing experts with top-4 selection
3. **Upcycling Initialization**: Converting pre-trained dense models (Qwen-1.8B) to MoE architecture
4. **Global Load Balancing**: Training-time load balancing across global batch instead of micro-batch level

Sources: [content/blog/qwen-moe/index.md:54-66](), [content/blog/qwen-moe/index.zh.md:51-62]()

### Load Balancing Architecture

The load balancing system addresses a critical limitation in MoE training where micro-batch level balancing prevents expert specialization:

```mermaid
graph TB
    subgraph "Traditional Micro-batch Balance"
        A["Micro-batch 1"] --> B["Local Expert Frequency f_i"]
        C["Micro-batch 2"] --> D["Local Expert Frequency f_i"]
        E["Micro-batch N"] --> F["Local Expert Frequency f_i"]
        B --> G["Local Balance Loss"]
        D --> G
        F --> G
        G --> H["Forces Uniform Distribution"]
    end
    
    subgraph "Global Balance Innovation"
        I["All Micro-batches"] --> J["Global Expert Frequency f_i_global"]
        J --> K["Sync Across Nodes"]
        K --> L["Global Balance Loss"]
        L --> M["Enables Expert Specialization"]
    end
    
    subgraph "Load Balance Formula"
        N["L_balance = N_E * Σ(f_i * p_i)"]
        O["f_i: Expert activation frequency"]
        P["p_i: Average gating score"]
        Q["N_E: Number of experts"]
    end
```

**Load Balance Loss Calculation:**
- **Micro-batch**: `L_balance = N_E * Σ(f_i * p_i)` computed per micro-batch
- **Global**: `L_global = N_E * Σ(f_i_global * p_i_global)` computed across entire global batch
- **Expert frequency vector**: Only requires syncing a single vector of size `N_E`, minimal communication overhead

Sources: [content/blog/global-load-balance/index.md:74-84](), [content/blog/global-load-balance/index.zh.md:56-61]()

## Training and Optimization Techniques

### Multi-stage Training Pipeline

The Qwen models use a sophisticated training pipeline that progresses from pre-training through specialized post-training stages:

```mermaid
graph LR
    subgraph "Pre-training Stage"
        A["Raw Data Collection"] --> B["Data Processing & Filtering"]
        B --> C["Tokenization"]
        C --> D["Next Token Prediction Training"]
        D --> E["Base Language Model"]
    end
    
    subgraph "Post-training Stage"
        E --> F["Supervised Fine-tuning (SFT)"]
        F --> G["Reward Model Training"]
        G --> H["Reinforcement Learning (RLHF/DPO)"]
        H --> I["Instruction-tuned Model"]
    end
    
    subgraph "Specialized Training"
        I --> J["Domain-specific SFT"]
        J --> K["Code Models"]
        J --> L["Math Models"]
        J --> M["Multimodal Models"]
    end
    
    subgraph "MoE Specific"
        N["Dense Model Checkpoint"] --> O["MoE Conversion (Upcycling)"]
        O --> P["MoE Pre-training"]
        P --> Q["Global Load Balancing"]
    end
```

**Training Innovations:**

1. **Scalable Alignment**: Minimal human annotation with automated alignment strategies
2. **Rejection Sampling**: For mathematical reasoning improvement
3. **Execution Feedback**: For code generation and instruction following
4. **Online Merging Optimizer**: Reduces alignment tax during post-training
5. **MoE Upcycling**: Efficient conversion from dense to sparse models

Sources: [content/blog/qwen2/index.md:104](), [content/blog/qwen-moe/index.md:62-63]()

### Context Length Scaling

The models implement advanced techniques for extending context length beyond training limits:

```mermaid
graph TB
    subgraph "Context Length Techniques"
        A["Base Training (32K)"] --> B["RoPE Base Scaling"]
        B --> C["YARN Extension"]
        C --> D["Dual Chunk Attention"]
        D --> E["128K Context Support"]
    end
    
    subgraph "Evaluation Methods"
        F["Perplexity Evaluation"] --> G["128K Extrapolation"]
        H["Needle in Haystack"] --> I["Information Retrieval"]
        J["Long Context Tasks"] --> K["Practical Applications"]
    end
    
    subgraph "Model Capabilities"
        L["Qwen2-7B-Instruct: 128K"]
        M["Qwen2-72B-Instruct: 128K"]
        N["Qwen2-57B-A14B-Instruct: 64K"]
        O["Smaller Models: 32K"]
    end
```

Sources: [content/blog/qwen2/index.md:75-77](), [content/blog/qwen2/index.md:132-137]()

## Model Architecture Evolution

### Qwen Family Progression

The architectural improvements across generations demonstrate clear scaling and efficiency gains:

```mermaid
graph LR
    subgraph "Qwen (Original)"
        A["Standard Transformer"]
        B["Limited Context (8K/32K)"]
        C["Dense Architecture Only"]
    end
    
    subgraph "Qwen1.5"
        D["Hugging Face Native"]
        E["Extended Context (32K)"]
        F["MoE Introduction"]
        G["GQA (32B/110B only)"]
    end
    
    subgraph "Qwen2"
        H["Universal GQA Adoption"]
        I["Extended Context (128K)"]
        J["Improved MoE (57B-A14B)"]
        K["Enhanced Multilingual"]
        L["Apache 2.0 License"]
    end
    
    A --> D
    D --> H
    F --> J
    E --> I
```

**Key Evolution Points:**

1. **GQA Adoption**: From select models (Qwen1.5-32B/110B) to universal implementation (all Qwen2)
2. **Context Scaling**: Progressive increase from 8K → 32K → 128K tokens
3. **MoE Refinement**: From experimental (Qwen1.5-MoE) to production-ready (Qwen2-57B-A14B)
4. **Efficiency Improvements**: Better parameter utilization and inference speed

Sources: [content/blog/qwen2/index.md:73](), [content/blog/qwen1.5-110b/index.md:51-52]()

### Performance Scaling Characteristics

```mermaid
graph LR
    subgraph "Parameter Efficiency"
        A["Qwen1.5-MoE-A2.7B"] --> B["2.7B Activated"]
        B --> C["7B Performance"]
        D["Qwen2-57B-A14B"] --> E["14B Activated"] 
        E --> F["34B+ Performance"]
    end
    
    subgraph "Training Efficiency"
        G["75% Cost Reduction"] --> H["MoE vs Dense"]
        I["1.74x Inference Speed"] --> J["Sparse Activation"]
        K["Global Load Balance"] --> L["Expert Specialization"]
    end
    
    subgraph "Quality Scaling"
        M["Dense Model Baseline"] --> N["Parameter Scaling"]
        N --> O["MoE Efficiency Gains"]
        O --> P["Specialized Performance"]
    end
```

Sources: [content/blog/qwen-moe/index.md:94-95](), [content/blog/global-load-balance/index.md:88-91]()

## Specialized Architectures

### Multimodal Extensions

The Qwen architecture serves as a foundation for multimodal capabilities through modality alignment techniques:

```mermaid
graph TB
    subgraph "Base LLM"
        A["Qwen Language Model"] --> B["Text Understanding"]
    end
    
    subgraph "Vision Extension"
        C["Image Encoder"] --> D["Vision-Language Alignment"]
        D --> E["Qwen-VL"]
        A --> D
    end
    
    subgraph "Audio Extension"  
        F["Audio Encoder"] --> G["Audio-Language Alignment"]
        G --> H["Qwen-Audio"]
        A --> G
    end
    
    subgraph "Multimodal Fusion"
        I["Vision + Audio + Text"] --> J["Qwen2.5-Omni"]
        E --> I
        H --> I
    end
    
    subgraph "Specialized Models"
        K["Code Training Data"] --> L["CodeQwen"]
        M["Math Training Data"] --> N["Qwen-Math"]
        O["TTS Training Data"] --> P["Qwen-TTS"]
        A --> L
        A --> N  
        A --> P
    end
```

**Architecture Adaptations:**

1. **Modality Alignment**: Cross-modal attention mechanisms for vision and audio integration
2. **Domain Specialization**: Targeted training data and architectural modifications for specific tasks
3. **Unified Framework**: Consistent transformer backbone across all modalities

Sources: [content/blog/qwen/index.md:60-64](), [content/blog/codeqwen1.5/index.md:53]()

### Code-Specific Optimizations

CodeQwen models incorporate several architectural optimizations for programming tasks:

```mermaid
graph LR
    subgraph "Code Architecture"
        A["Base Qwen Model"] --> B["Code-specific Tokenizer"]
        B --> C["Programming Language Support (92)"]
        C --> D["Long Context Code (64K)"]
        D --> E["Repository-level Understanding"]
    end
    
    subgraph "Training Adaptations"
        F["Code Data Preprocessing"] --> G["Syntax-aware Training"]
        G --> H["Execution Feedback"]
        H --> I["Code Generation + Debugging"]
    end
    
    subgraph "Evaluation Framework"
        J["HumanEval/MBPP"] --> K["Multi-language Support"]
        L["LiveCodeBench"] --> M["Dynamic Evaluation"]
        N["SWE-Bench"] --> O["Real-world Tasks"]
    end
```

Sources: [content/blog/codeqwen1.5/index.md:185-187](), [content/blog/codeqwen1.5/index.zh.md:185-187]()

---

