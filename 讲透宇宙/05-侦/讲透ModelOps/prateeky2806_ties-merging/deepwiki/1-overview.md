<!-- source: DeepWiki mcp.deepwiki.com · repo prateeky2806/ties-merging · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the TIES-Merging repository, which implements a research system for resolving parameter interference when merging multiple finetuned language models. The system enables training individual task-specific models and then combining them into a single multi-task model using the novel TIES (Trim, Elect Sign) algorithm.

This overview covers the research problem, core algorithm concepts, and system architecture. For detailed implementation guides, see [Getting Started](#2). For in-depth algorithm explanations, see [TIES Algorithm Deep Dive](#3). For specific component documentation, see [System Architecture](#4).

## Research Problem and Solution

The TIES-Merging system addresses a fundamental challenge in multi-task learning: how to combine multiple task-specific finetuned models without degrading performance due to parameter interference. Traditional model averaging approaches often fail because parameters from different tasks may conflict or cancel each other out.

**The Problem**: When multiple models finetuned on different tasks are averaged together, conflicting parameter updates can reduce the effectiveness of the merged model.

**The Solution**: TIES-Merging implements a four-step algorithm:
1. **Trim**: Remove redundant parameters using top-k selection
2. **Elect**: Resolve sign conflicts through majority voting  
3. **Sign**: Apply consistent parameter directions
4. **Merge**: Aggregate parameters using disjoint mean

The system supports both T5-Large and IA3 model architectures and provides comprehensive evaluation across multiple datasets and prompts.

Sources: [README.md:1-131]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "Core Systems"
        training["src/training.py<br/>Training System"]
        inference["src/inference.py<br/>Evaluation System"] 
        ties_merging["src/ties_merging.py<br/>Model Merging System"]
    end
    
    subgraph "Configuration Layer"
        t5_base["configs/t5_base.json"]
        t5_large["configs/t5_large.json"]
        ia3_base["configs/ia3_base.json"]
    end
    
    subgraph "Data Pipeline"
        dataset_readers["src/data/dataset_readers.py"]
        batcher["src/data/Batcher.py"]
        pytorch_dataset["src/data/PytorchDataset.py"]
    end
    
    subgraph "Model Management"
        model_config["src/model/ModelConfig.py"]
        checkpointer["src/model/Checkpointer.py"]
    end
    
    subgraph "Evaluation Framework"
        scorer["src/eval/Scorer.py"]
        evaluator["src/eval/Evaluator.py"]
    end
    
    subgraph "Storage"
        checkpoints["Finetuned Models"]
        merged_models["Merged Models"]
    end
    
    t5_base --> training
    t5_large --> inference
    t5_large --> ties_merging
    ia3_base --> ties_merging
    
    dataset_readers --> batcher
    batcher --> pytorch_dataset
    pytorch_dataset --> training
    pytorch_dataset --> inference
    
    model_config --> training
    model_config --> inference  
    model_config --> ties_merging
    checkpointer --> training
    
    training --> checkpoints
    checkpoints --> ties_merging
    ties_merging --> merged_models
    
    inference --> scorer
    scorer --> evaluator
    
    checkpoints --> inference
    merged_models --> inference
```

The architecture consists of three main processing systems that share common configuration, data pipeline, and model management components. Each system operates independently but uses shared infrastructure for consistency and efficiency.

Sources: [README.md:27-116](), [src/training.py](), [src/inference.py](), [src/ties_merging.py]()

## Core System Components

```mermaid
graph LR
    subgraph "Training Pipeline"
        train_data["Training Data<br/>(T5 Mixtures)"]
        training_py["training.py<br/>- Main training loop<br/>- Gradient accumulation<br/>- Checkpointing"]
        finetuned_models["Finetuned Models<br/>(Task-specific)"]
    end
    
    subgraph "Merging Pipeline"
        multiple_checkpoints["Multiple Checkpoints<br/>(Different Tasks)"]
        ties_merging_py["ties_merging.py<br/>- Basic averaging<br/>- Task vectors<br/>- TIES algorithm"]
        merged_model["Merged Model<br/>(Multi-task)"]
    end
    
    subgraph "Evaluation Pipeline"
        eval_data["Evaluation Data<br/>(Validation sets)"]
        inference_py["inference.py<br/>- Multiple prompts<br/>- Metric computation<br/>- Result logging"]
        results["Evaluation Results<br/>(Scores & Metrics)"]
    end
    
    train_data --> training_py
    training_py --> finetuned_models
    
    finetuned_models --> multiple_checkpoints
    multiple_checkpoints --> ties_merging_py
    ties_merging_py --> merged_model
    
    eval_data --> inference_py
    finetuned_models --> inference_py
    merged_model --> inference_py
    inference_py --> results
```

### Training System
The training system ([src/training.py]()) handles model finetuning on individual tasks. It supports distributed training, gradient accumulation, and automatic checkpointing through the `Checkpointer` class.

### Model Merging System  
The merging system ([src/ties_merging.py]()) implements three merging strategies:
- **Basic Averaging**: Simple parameter averaging across models
- **Task Vectors**: Linear scaling of task-specific parameter differences  
- **TIES-Merging**: Advanced algorithm with trim, elect, sign, and merge steps

### Evaluation System
The evaluation system ([src/inference.py]()) provides comprehensive model assessment with support for multiple prompts, various metrics, and result aggregation through the `Scorer` and `Evaluator` classes.

Sources: [README.md:27-116](), [src/training.py](), [src/inference.py](), [src/ties_merging.py]()

## TIES Algorithm Overview

The TIES algorithm addresses parameter interference through a structured four-step process:

| Step | Purpose | Implementation |
|------|---------|----------------|
| **Trim** | Remove redundant parameters | Top-k selection (`topk20`) |
| **Elect** | Resolve sign conflicts | Majority voting (`mass`) |  
| **Sign** | Apply consistent directions | Parameter sign alignment |
| **Merge** | Aggregate parameters | Disjoint mean (`dis-mean`) |

The algorithm parameters are configurable through function strings like `topk20_mass_dis-mean_linear+0.8+2.51+0.1`, where:
- `topk20`: Keep top 20% of parameters by magnitude
- `mass`: Use majority voting for sign conflicts
- `dis-mean`: Apply disjoint mean aggregation  
- `linear+0.8+2.51+0.1`: Linear scaling from 0.8 to 2.51 in 0.1 increments

Sources: [README.md:78-87](), [README.md:107-116]()

## Model Architecture Support

The system supports two primary model architectures with specialized configurations:

### T5-Large Architecture
- Configuration: [configs/t5_large.json]()
- Evaluation dataset: `t5_mixture`
- Full model parameter merging
- Usage examples in [README.md:60-88]()

### IA3 Architecture  
- Configuration: [configs/ia3_base.json]()
- Evaluation dataset: `T0_held_out` 
- Adapter parameter merging only
- Multiple prompt evaluation support
- Usage examples in [README.md:90-116]()

Both architectures share the same core merging algorithms but differ in their parameter scope and evaluation procedures. The IA3 approach focuses on merging only the adapter parameters while keeping the base model frozen.

Sources: [README.md:37-55](), [README.md:90-116](), [configs/t5_large.json](), [configs/ia3_base.json]()

---

