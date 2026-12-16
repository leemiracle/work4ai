<!-- source: DeepWiki mcp.deepwiki.com · repo wdndev/llm_interview_note · page 5 Training Methodologies · fetched 2026-11-19 -->

# Training Methodologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_sidebar.md](_sidebar.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the methodologies used to train Large Language Models (LLMs). It covers the entire training pipeline, including pre-training, supervised fine-tuning (SFT), reinforcement learning from human feedback (RLHF), and the distributed training techniques needed to efficiently train these massive models. For specific implementation details on distributed training systems, see [Distributed Training](#5.1). For detailed fine-tuning techniques, see [Fine-tuning Techniques](#5.2).

## LLM Training Pipeline Overview

The training of modern LLMs typically follows a multi-stage pipeline, with each stage serving a specific purpose in developing increasingly capable and aligned models.

```mermaid
flowchart LR
    Data["Training Data Collection"] --> PreTraining["Pre-training"]
    PreTraining --> SFT["Supervised Fine-Tuning (SFT)"]
    SFT --> RLHF["Reinforcement Learning from Human Feedback (RLHF)"]
    
    subgraph "Pre-training Components"
        PT_Data["Massive Text Corpus"]
        PT_Obj["Self-supervised Learning"]
        PT_Arch["Model Architecture Selection"]
        PT_Dist["Distributed Training Systems"]
    end
    
    subgraph "SFT Components"
        SFT_Data["Human-annotated Examples"]
        SFT_Method["PEFT Techniques"]
        SFT_Prompt["Prompt Engineering"]
    end
    
    subgraph "RLHF Components"
        RM["Reward Modeling"]
        PPO["Proximal Policy Optimization"]
        DPO["Direct Preference Optimization"]
    end
    
    PreTraining --- Pre-training Components
    SFT --- SFT Components
    RLHF --- RLHF Components
```

Sources:
- README.md
- 05.有监督微调/1.基本概念/1.基本概念.md
- 07.强化学习/大模型RLHF：PPO原理与源码解读/大模型RLHF：PPO原理与源码解读.md

## Pre-training

Pre-training is the first and most computationally intensive phase in LLM development. During this phase, the model learns general language understanding and generation capabilities from massive text corpora.

### Objectives and Methods

- **Self-supervised learning**: Models are trained to predict the next token in a sequence using objectives like:
  - Next token prediction (autoregressive learning)
  - Masked language modeling (for encoder models like BERT)
- **Scale factors**:
  - Model size (parameters)
  - Dataset size (tokens)
  - Compute resources
  - Training time

### Pre-training Data Requirements

| Requirement | Description |
|-------------|-------------|
| Volume | Typically trillions of tokens |
| Quality | High-quality, diverse texts |
| Diversity | Multiple languages, domains, and formats |
| Cleaning | Deduplication, filtering for quality |

Sources:
- 05.有监督微调/2.预训练/2.预训练.md

## Supervised Fine-tuning (SFT)

After pre-training, models typically undergo supervised fine-tuning to improve their performance on specific tasks or to align them with human intent and preferences.

```mermaid
flowchart TD
    PreTrained["Pre-trained Model"] --> SFT["Supervised Fine-tuning"]
    SFT --> Application["Domain-specific Application"]
    
    subgraph "Fine-tuning Approaches"
        Full["Full Fine-tuning"]
        PEFT["Parameter-Efficient Fine-Tuning"]
    end
    
    subgraph "PEFT Methods"
        LoRA["Low-Rank Adaptation (LoRA)"]
        QLoRA["Quantized LoRA (QLoRA)"]
        Adapter["Adapter Tuning"]
        Prompt["Prompt Tuning"]
    end
    
    PEFT --> PEFT Methods
    SFT --- Fine-tuning Approaches
    Fine-tuning Approaches --> Full
    Fine-tuning Approaches --> PEFT
```

### Full Fine-tuning vs. Parameter-Efficient Fine-tuning

| Approach | Description | Resource Requirements | Use Cases |
|----------|-------------|------------------------|-----------|
| **Full Fine-tuning** | Updates all model parameters | High memory, compute | When resources permit and maximum performance is needed |
| **LoRA** | Adds low-rank adaptation matrices | Lower memory, faster training | Domain adaptation, instruction tuning |
| **QLoRA** | LoRA with quantized backbone model | Much lower memory | Consumer hardware fine-tuning |
| **Adapter Tuning** | Adds small adapter modules | Moderate memory | Task-specific adaptation |
| **Prompt Tuning** | Learns continuous prompt vectors | Lowest parameter count | Multiple tasks with one model |

Sources:
- 05.有监督微调/1.基本概念/1.基本概念.md
- 05.有监督微调/3.adapter-tuning/3.adapter-tuning.md
- 05.有监督微调/4.lora/4.lora.md
- 05.有监督微调/llama2微调/llama2微调.md
- 05.有监督微调/ChatGLM3微调/ChatGLM3微调.md

## Reinforcement Learning from Human Feedback (RLHF)

RLHF is used to further align language models with human preferences, especially for dialogue agents. It typically follows SFT and involves training a reward model based on human preferences.

```mermaid
flowchart TD
    SFT["SFT Model"] --> RM["Reward Model Training"]
    RM --> PolicyOpt["Policy Optimization"]
    PolicyOpt --> FinalModel["Aligned Model"]
    
    subgraph "Reward Model Training"
        PrefData["Preference Data Collection"]
        PrefModel["Preference Model Training"]
    end
    
    subgraph "Policy Optimization Methods"
        PPO["Proximal Policy Optimization (PPO)"]
        DPO["Direct Preference Optimization (DPO)"]
        ORPO["Offline Reinforcement Learning"]
    end
    
    RM --- Reward Model Training
    PolicyOpt --- Policy Optimization Methods
```

### RLHF Process

1. **Train a reward model**:
   - Collect human preference data (comparisons between model outputs)
   - Train a reward model to predict human preferences

2. **Policy optimization**:
   - Use the reward model to guide further model training
   - Common approaches:
     - **PPO (Proximal Policy Optimization)**: Traditional RL approach with KL penalty
     - **DPO (Direct Preference Optimization)**: Simplifies RLHF by avoiding explicit reward modeling

### RLHF vs. Direct Preference Optimization

| Approach | Advantages | Disadvantages |
|----------|------------|---------------|
| **PPO** | Well-established, flexible | Complex implementation, unstable training |
| **DPO** | Simpler implementation, more stable | May not handle complex preferences well |

Sources:
- 07.强化学习/近端策略优化(ppo)/近端策略优化(ppo).md
- 07.强化学习/大模型RLHF：PPO原理与源码解读/大模型RLHF：PPO原理与源码解读.md
- 07.强化学习/DPO/DPO.md

## Distributed Training Approaches

Training large language models requires sophisticated distributed training techniques to manage memory constraints and accelerate training.

```mermaid
flowchart TD
    DTechniques["Distributed Training Techniques"]
    
    DTechniques --> DP["Data Parallelism"]
    DTechniques --> MP["Model Parallelism"]
    
    MP --> TP["Tensor Parallelism"]
    MP --> PP["Pipeline Parallelism"]
    MP --> SP["Sequence Parallelism"]
    
    subgraph "Data Parallelism Methods"
        DDP["Distributed Data Parallel (DDP)"]
        ZeRO["Zero Redundancy Optimizer (ZeRO)"]
    end
    
    subgraph "Frameworks"
        DS["DeepSpeed"]
        MG["Megatron-LM"]
        FSDP["Fully Sharded Data Parallel (FSDP)"]
    end
    
    subgraph "Hybrid Approaches"
        HybridDP["3D Parallelism"]
        MoEP["MoE Parallelism"]
    end
    
    DP --- Data Parallelism Methods
    TP --> HybridDP
    PP --> HybridDP
    DP --> HybridDP
    DTechniques --> Frameworks
    DTechniques --> HybridDP
```

### Parallelism Techniques

| Technique | Description | Benefits | Challenges |
|-----------|-------------|----------|------------|
| **Data Parallelism** | Same model replicated across devices, different data batches | Simple implementation, good scaling for smaller models | Memory bottlenecks for large models |
| **Tensor Parallelism** | Individual tensors split across devices | Reduces memory per device | Communication overhead |
| **Pipeline Parallelism** | Model layers distributed across devices | Good for very deep models | Potential pipeline bubbles |
| **Sequence Parallelism** | Sequence dimension distributed | Complements tensor parallelism | Implementation complexity |
| **ZeRO (Zero Redundancy Optimizer)** | Shards optimizer states, gradients, and parameters | Memory efficiency | Communication costs |

### Training Frameworks

Major frameworks for distributed LLM training include:

- **DeepSpeed**: Implements ZeRO optimizer stages and other optimizations
- **Megatron-LM**: Specializes in tensor and pipeline parallelism
- **PyTorch FSDP**: Fully Sharded Data Parallel for memory efficiency

Sources:
- 04.分布式训练/1.概述/1.概述.md
- 04.分布式训练/2.数据并行/2.数据并行.md
- 04.分布式训练/3.流水线并行/3.流水线并行.md
- 04.分布式训练/4.张量并行/4.张量并行.md
- 04.分布式训练/5.序列并行/5.序列并行.md
- 04.分布式训练/6.多维度混合并行/6.多维度混合并行.md
- 04.分布式训练/deepspeed介绍/deepspeed介绍.md

## Training Optimization Techniques

Various techniques are employed to optimize the training process for large language models:

### Memory Optimization

| Technique | Description |
|-----------|-------------|
| **Gradient Checkpointing** | Trade computation for memory by recomputing activations during backward pass |
| **Mixed Precision Training** | Using lower precision formats (FP16/BF16) with FP32 master weights |
| **CPU Offloading** | Temporarily storing model parts in CPU memory |
| **Flash Attention** | Efficient attention implementation with better memory scaling |

### Computational Optimization

| Technique | Description |
|-----------|-------------|
| **Efficient Optimizers** | AdamW, Lion, Adafactor with memory savings |
| **Gradient Accumulation** | Accumulate gradients over multiple forward passes before updating |
| **Curriculum Learning** | Gradually increasing task difficulty |
| **Efficient Activation Functions** | SwiGLU, GeGLU for better performance/compute tradeoff |

Sources:
- 04.分布式训练/9.总结/9.总结.md
- 05.有监督微调/5.总结/5.总结.md

## Conclusion

The training of modern LLMs involves multiple stages and sophisticated techniques. Starting with pre-training on massive datasets, followed by supervised fine-tuning to adapt to specific tasks or improve instruction-following capabilities, and finally RLHF to align with human preferences. Each stage requires careful consideration of data, compute resources, and optimization techniques to achieve the desired model capabilities while managing computational constraints.

---

