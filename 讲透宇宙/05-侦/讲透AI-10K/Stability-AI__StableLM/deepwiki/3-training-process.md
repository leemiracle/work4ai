<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/StableLM · page 3 Training Process · fetched 2026-11-19 -->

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

