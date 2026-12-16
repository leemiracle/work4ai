<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/Online-RLHF · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Online RLHF repository, which implements an online iterative reinforcement learning from human feedback (RLHF) system for aligning large language models. The system enables iterative improvement of language models through repeated cycles of data generation, reward annotation, and preference optimization training.

For detailed information about the individual components, see [System Architecture](#2), [Iterative RLHF Process](#5), and [Configuration Management](#6). For setup instructions, see [Installation and Environment Setup](#3).

## Purpose and Key Innovation

Online RLHF represents a significant advancement over traditional offline RLHF approaches. While offline methods train on static preference datasets, online RLHF continuously generates new training data from the evolving model, creating a feedback loop that leads to superior performance. This repository provides the first comprehensive open-source implementation of online iterative RLHF.

The system achieves comparable or better results than `meta-llama/Meta-Llama-3-8B-Instruct` using only open-source data and models, as demonstrated in the benchmark results where the final model (`RLHFlow/Llama3-v2-iterative-DPO-iter3`) outperforms the original LLaMA3-8B-Instruct across multiple evaluation metrics.

## System Architecture Overview

The Online RLHF system follows a three-phase architecture:

```mermaid
graph TD
    subgraph "Phase 1: Supervised Fine-Tuning"
        BaseModel["meta-llama/Meta-Llama-3-8B"] --> SFTScript["axolotl.cli.train"]
        SFTData["RLHFlow/RLHFlow-SFT-Dataset-ver2"] --> SFTScript
        SFTConfig["llama3-8b-it.yaml"] --> SFTScript
        SFTScript --> SFTModel["RLHFlow/LLaMA3-SFT"]
    end
    
    subgraph "Phase 2: Reward Model Training"
        RMTraining["External RM Training"] --> RM1["sfairXC/FsfairX-LLaMA3-RM-v0.1"]
        RMTraining --> RM2["RLHFlow/pair-preference-model-LLaMA3-8B"]
        RMTraining --> RM3["RLHFlow/ArmoRM-Llama3-8B-v0.1"]
    end
    
    subgraph "Phase 3: Iterative RLHF Loop"
        Orchestrator["run_loop2.sh"] --> DataGen["gen_hf2.py"]
        Orchestrator --> RewardAnnot["get_rewards.py"]
        Orchestrator --> DPOTrain["run_dpo.py"]
        
        DataGen --> ResponseGen["vLLM Parallel Generation"]
        ResponseGen --> DataMerge["merge_data.py"]
        DataMerge --> RewardAnnot
        RewardAnnot --> DPOTrain
        DPOTrain --> UpdatedModel["Updated Model"]
        UpdatedModel --> DataGen
    end
    
    SFTModel --> DataGen
    RM1 --> RewardAnnot
    RM2 --> RewardAnnot
    RM3 --> RewardAnnot
```

Sources: [README.md:1-243]()

## Core Components and Code Entities

The system consists of several key components, each implemented in specific Python scripts and configuration files:

### Data Generation Pipeline
```mermaid
graph LR
    subgraph "Parallel Generation"
        PromptData["RLHFlow/ultrafeedback_iter{i}"] --> GenScript["gen_hf2.py"]
        CurrentModel["Model from Previous Iteration"] --> GenScript
        GenScript --> GPU0["CUDA_VISIBLE_DEVICES=0<br/>local_index=0"]
        GenScript --> GPU1["CUDA_VISIBLE_DEVICES=1<br/>local_index=1"]
        GenScript --> GPU7["CUDA_VISIBLE_DEVICES=7<br/>local_index=7"]
        GPU0 --> JSONFiles["Individual .jsonl Files"]
        GPU1 --> JSONFiles
        GPU7 --> JSONFiles
    end
    
    subgraph "Data Consolidation"
        JSONFiles --> MergeScript["merge_data.py"]
        MergeScript --> UnifiedData["gen_data.json"]
        UnifiedData --> RewardScript["get_rewards.py"]
        RewardScript --> AnnotatedData["data_with_rewards.jsonl"]
        AnnotatedData --> TrainingScript["run_dpo.py"]
    end
```

Sources: [README.md:151-183](), [README.md:198-203]()

### Environment and Dependency Management

The system requires three distinct conda environments, each optimized for specific tasks:

| Environment | Purpose | Key Dependencies | Primary Scripts |
|-------------|---------|------------------|-----------------|
| `sft` | Supervised Fine-Tuning | `axolotl`, `torch==2.1.2`, `flash-attn` | `axolotl.cli.train` |
| `vllm` | High-throughput Inference | `vllm==0.5.4`, `accelerate==0.33.0` | `gen_hf2.py`, `merge_data.py` |
| `rlhflow` | DPO Training | `alignment-handbook`, `flash-attn==2.6.3` | `run_dpo.py`, `get_rewards.py` |

Sources: [README.md:48-129]()

## Iterative Training Process

The core innovation lies in the iterative training loop managed by the `run_loop2.sh` orchestration script. Each iteration follows this sequence:

1. **Data Generation**: The `gen_hf2.py` script generates K=4 responses per prompt using parallel vLLM inference across 8 GPUs
2. **Data Merging**: The `merge_data.py` script consolidates parallel generation outputs into a unified dataset
3. **Reward Annotation**: The `get_rewards.py` script scores responses using multiple reward models to create preference pairs
4. **DPO Training**: The `run_dpo.py` script performs Direct Preference Optimization training with custom loss functions
5. **Model Update**: The updated model becomes the input for the next iteration

The system typically runs for 3 iterations, with each iteration improving upon the previous model's performance.

Sources: [README.md:214-219]()

## Key Benefits and Results

The online iterative approach delivers several advantages over offline RLHF:

- **Dynamic Data Generation**: Each iteration generates new training data from the current model, avoiding distribution shift issues
- **Continuous Improvement**: Performance metrics improve across iterations, as demonstrated in the benchmark results
- **Resource Efficiency**: Parallel processing across multiple GPUs optimizes computational resources
- **Modularity**: Each component can be run independently, enabling flexible experimentation

The final model (`RLHFlow/Llama3-v2-iterative-DPO-iter3`) demonstrates significant improvements over the base LLaMA3-8B-Instruct model, achieving 31.31 on LC AlpacaEval compared to 22.9 for the original model.

Sources: [README.md:27-36]()

## Configuration and Orchestration

The system uses multiple configuration files to manage different aspects of training:

- **`llama3-8b-it.yaml`**: SFT training configuration
- **`training.yaml`**: DPO training parameters and hyperparameters
- **`zero2.yaml`**: Distributed training configuration for accelerate
- **`deepspeed_stage*.json`**: Memory optimization settings

The main orchestration script `run_loop2.sh` coordinates environment switching, script execution, and parameter passing across the entire pipeline.

Sources: [README.md:137-219]()

This overview provides the foundation for understanding the Online RLHF system. For detailed implementation details, configuration options, and step-by-step instructions, refer to the subsequent sections of this documentation.

---

