<!-- source: DeepWiki mcp.deepwiki.com · repo hyunwoongko/nanoRLHF · page 8 Complete Training Workflows · fetched 2026-12-07 -->

# Complete Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)

</details>



## Purpose and Scope

This page provides an overview of the complete RLHF training pipeline, explaining how all modules compose into end-to-end workflows. It covers the overall pipeline architecture, script organization, data transformations, and common execution patterns that apply to both SFT and RL training phases.

For detailed step-by-step instructions on running the SFT training phase, see [SFT Training Workflow](#8.1). For the RL training phase, see [RL Training Workflow](#8.2). For information about individual training components, see [nanoverl: RLHF Training Framework](#7).

## Pipeline Architecture

The complete RLHF training pipeline consists of two major phases, each with its own data preparation, training, checkpoint merging, and evaluation stages. The pipeline transforms a base pretrained model into an RLHF-trained model through supervised fine-tuning followed by reinforcement learning.

### Pipeline Stages Overview

```mermaid
graph TB
    subgraph Phase1["Phase 1: Supervised Fine-Tuning"]
        SFT_Data["prepare_sft_data.sh<br/>NuminaMath-CoT → .nano"]
        SFT_Train["train_sft.sh<br/>SFTTrainer + SFTWorker<br/>3D Parallelism"]
        SFT_Merge["merge_sft_model.sh<br/>from_parallelized()"]
        SFT_Eval["eval_sft_model.sh<br/>MATH-500 benchmark"]
        
        SFT_Data --> SFT_Train
        SFT_Train --> SFT_Merge
        SFT_Merge --> SFT_Eval
    end
    
    subgraph Phase2["Phase 2: Reinforcement Learning"]
        RL_Data["prepare_rl_data.sh<br/>DeepMath-103K → .nano"]
        RL_Train["train_rl.sh<br/>RLTrainer + ActorCriticRefWorker<br/>+ RolloutWorkerGroup"]
        RL_Merge["merge_rl_model.sh<br/>from_parallelized()"]
        RL_Eval["eval_rl_model.sh<br/>MATH-500 benchmark"]
        
        RL_Data --> RL_Train
        RL_Train --> RL_Merge
        RL_Merge --> RL_Eval
    end
    
    Base["Qwen3-0.6B-base<br/>HuggingFace model"] --> SFT_Train
    SFT_Merge --> RL_Train
    
    RefEval["eval_ref_model.sh<br/>Qwen3-0.6B reference"]
```

**Sources:** [README.md:89-189]()

### Script-to-Code Entity Mapping

Each shell script in the pipeline invokes specific Python classes and functions. Understanding this mapping helps trace execution flow and debug issues.

```mermaid
graph LR
    subgraph Scripts["Shell Scripts (scripts/)"]
        PrepSFT["prepare_sft_data.sh"]
        TrainSFT["train_sft.sh"]
        MergeSFT["merge_sft_model.sh"]
        EvalSFT["eval_sft_model.sh"]
        PrepRL["prepare_rl_data.sh"]
        TrainRL["train_rl.sh"]
        MergeRL["merge_rl_model.sh"]
        EvalRL["eval_rl_model.sh"]
    end
    
    subgraph DataPrep["Data Preparation Code"]
        FromList["Table.from_list()"]
        WriteTable["write_table()"]
        Tokenizer["transformers.AutoTokenizer"]
    end
    
    subgraph Training["Training Code"]
        SFTTrainer["SFTTrainer class"]
        SFTWorker["SFTWorker class"]
        RLTrainer["RLTrainer class"]
        ACRWorker["ActorCriticRefWorker class"]
        RolloutGroup["RolloutWorkerGroup class"]
    end
    
    subgraph Checkpoint["Checkpoint Management"]
        SavePara["save_parallelized()"]
        FromPara["from_parallelized()"]
        Merge["merge_model utility"]
    end
    
    subgraph Eval["Evaluation"]
        MathVerify["math-verify parser"]
        MATH500["MATH-500 dataset"]
    end
    
    PrepSFT --> FromList
    PrepSFT --> WriteTable
    PrepSFT --> Tokenizer
    
    TrainSFT --> SFTTrainer
    SFTTrainer --> SFTWorker
    
    MergeSFT --> FromPara
    MergeSFT --> Merge
    
    EvalSFT --> MathVerify
    EvalSFT --> MATH500
    
    PrepRL --> FromList
    PrepRL --> WriteTable
    
    TrainRL --> RLTrainer
    RLTrainer --> ACRWorker
    RLTrainer --> RolloutGroup
    
    MergeRL --> FromPara
    MergeRL --> Merge
    
    EvalRL --> MathVerify
    EvalRL --> MATH500
```

**Sources:** [README.md:89-189]()

## Prerequisites

Before running the complete training workflows, ensure the following prerequisites are met:

### Hardware Requirements

| Resource | Requirement | Notes |
|----------|-------------|-------|
| GPUs | 8 × H200 or A100 80GB | Required for 3D parallelism experiments |
| Node Configuration | Single node only | Multi-node training not supported |
| GPU Memory | 80GB per GPU | Sufficient for Qwen3-0.6B with 3D parallelism |

### Software Environment

The training workflows require:

1. **Python Environment**: Python 3.10 with conda isolation recommended
2. **PyTorch**: CUDA-enabled PyTorch installation (e.g., cu126)
3. **nanoRLHF Installation**: `pip install -e .` from repository root
4. **HuggingFace Access**: For downloading base models and datasets
5. **Wandb Account** (optional): For training monitoring and visualization

**Sources:** [README.md:14-35]()

### Configuration Files

The workflows use YAML configuration files that control hyperparameters and system settings:

| Configuration File | Purpose | Editable Parameters |
|-------------------|---------|---------------------|
| `configs/train_sft.yaml` | SFT training settings | Batch size, learning rate, parallelism degrees, checkpoint intervals |
| `configs/train_rl.yaml` | RL training settings | PPO parameters, rollout batch size, KL penalty, advantage computation |

Users can modify these files to experiment with different hyperparameters without editing code.

**Sources:** [README.md:103-104](), [README.md:150-151]()

## Data Transformation Pipeline

The training workflows transform data through multiple formats, each optimized for different stages of the pipeline. Understanding these transformations helps debug data-related issues and optimize performance.

### Data Format Evolution

```mermaid
graph LR
    Raw["Raw JSONL<br/>HuggingFace format<br/>messages structure"]
    
    Tokenized["Tokenized Sequences<br/>List[Dict]<br/>input_ids + labels"]
    
    Nano["'.nano' Files<br/>Columnar format<br/>mmap-able<br/>zero-copy"]
    
    Batches["RecordBatch<br/>PyTorch tensors<br/>padded + masked"]
    
    Training["Training Loop<br/>input_ids<br/>attention_mask<br/>position_ids<br/>loss_mask"]
    
    Raw -->|"transformers.AutoTokenizer<br/>apply_chat_template"| Tokenized
    Tokenized -->|"Table.from_list()<br/>write_table()"| Nano
    Nano -->|"load_dataset()<br/>SFTDataset/RLDataset"| Batches
    Batches -->|"DataLoader<br/>collate_fn"| Training
```

**Sources:** [README.md:92-99](), [README.md:137-145]()

### Dataset Statistics

The training pipeline uses specific datasets with carefully chosen sizes:

| Dataset | Source | Split | Size | Purpose |
|---------|--------|-------|------|---------|
| NuminaMath-CoT-Small-Hard-200k | HuggingFace | train | 180,000 samples | SFT training |
| NuminaMath-CoT-Small-Hard-200k | HuggingFace | validation | 1,000 samples | SFT validation |
| DeepMath-103K | HuggingFace | train | ~84,000 samples | RL training (filtered) |
| MATH-500 | HuggingFace | test | 500 samples | Final evaluation |

**Note:** DeepMath-103K is filtered to remove samples with simple yes/no/true/false answers, reducing the dataset from 103K to approximately 84K samples.

**Sources:** [README.md:93-94](), [README.md:138-140]()

## Checkpoint Management

The training workflows produce parallelized checkpoints that must be managed carefully to support distributed training and downstream inference.

### Checkpoint Types and Formats

```mermaid
graph TB
    subgraph Training["During Training"]
        TP0PP0["pytorch_model_tp0_pp0.bin"]
        TP0PP1["pytorch_model_tp0_pp1.bin"]
        TP1PP0["pytorch_model_tp1_pp0.bin"]
        TP1PP1["pytorch_model_tp1_pp1.bin"]
        Config["config.json"]
        
        SavePara["save_parallelized()"] --> TP0PP0
        SavePara --> TP0PP1
        SavePara --> TP1PP0
        SavePara --> TP1PP1
        SavePara --> Config
    end
    
    subgraph Merging["After Merging"]
        Merged["pytorch_model.bin<br/>(single file)"]
        MergedConfig["config.json"]
        
        FromPara["from_parallelized()"] --> Merge["Merge Logic"]
        Merge --> Merged
        Config --> MergedConfig
    end
    
    TP0PP0 --> FromPara
    TP0PP1 --> FromPara
    TP1PP0 --> FromPara
    TP1PP1 --> FromPara
    
    Merged --> Inference["Inference/Evaluation<br/>Standard HF format"]
    Merged --> NextPhase["Next Training Phase<br/>(RL from SFT)"]
```

**Sources:** [README.md:112-119](), [README.md:161-168]()

### Checkpoint Lifecycle

The checkpoint lifecycle follows a standard pattern across both SFT and RL phases:

1. **Training**: `save_parallelized()` saves sharded checkpoints at regular intervals
   - File pattern: `pytorch_model_tp{tp_rank}_pp{pp_rank}.bin`
   - Includes ZeRO-3 optimizer states when applicable
   - Saves to `$CHECKPOINT_PATH/step_$STEP/`

2. **Merging**: `from_parallelized()` and merge utilities combine shards
   - Reconstructs full model weights from tensor/pipeline parallel shards
   - Output: `$CHECKPOINT_PATH/step_$STEP/merged/`
   - Compatible with standard HuggingFace format

3. **Usage**: Merged checkpoints can be loaded for:
   - Evaluation scripts (MATH-500 benchmark)
   - Next training phase initialization (SFT → RL)
   - Standard inference via HuggingFace transformers

**Sources:** [README.md:112-168]()

## Performance Expectations

The training workflows produce specific performance improvements that can be used to validate correct execution.

### Benchmark Results

The following table shows expected MATH-500 scores at different stages:

| Stage | Checkpoint | MATH-500 Score | Notes |
|-------|-----------|----------------|-------|
| SFT | step 500 | 40.8% | Early SFT checkpoint |
| SFT | step 1000 | 39.4% | Mid SFT training |
| SFT | step 1500 | 41.2% | Late SFT training |
| SFT | step 2000 | 43.4% | Best SFT checkpoint (used for RL init) |
| SFT | step 2109 | 41.8% | Final SFT checkpoint |
| RL | step 50 | 40.8% | Early RL checkpoint |
| RL | step 100 | 43.8% | Mid RL training |
| RL | step 150 | 46.6% | Best RL checkpoint |
| RL | step 200 | 43.8% | Final RL checkpoint |
| Reference | Qwen3-0.6B | 49.8% | Non-thinking baseline |

**Sources:** [README.md:125-131](), [README.md:175-181]()

### Training Characteristics

The training exhibits specific patterns:

- **SFT Phase**: Scores range from 39-43%, with best performance around step 2000
- **RL Phase**: Scores improve from 40.8% to peak at 46.6% (step 150)
- **Gap to Reference**: Final RL model (46.6%) remains below reference (49.8%)
- **One-step Off-policy**: RL training uses asynchronous generation for efficiency

The gap between the RL-trained model and reference indicates the educational nature of this implementation, prioritizing clarity over state-of-the-art performance.

**Sources:** [README.md:148-155](), [README.md:175-189]()

## Common Execution Patterns

Both SFT and RL workflows follow similar execution patterns that leverage the modular architecture.

### Distributed Execution Pattern

```mermaid
sequenceDiagram
    participant Script as "Shell Script"
    participant Config as "YAML Config"
    participant Trainer as "SFTTrainer/RLTrainer"
    participant Ray as "nanoray.Session"
    participant Worker as "Remote Workers"
    participant Checkpoint as "Checkpoint Dir"
    
    Script->>Config: Load configuration
    Script->>Trainer: Initialize with config
    Trainer->>Ray: nanoray.init(NodeConfig)
    Trainer->>Ray: Create PlacementGroup
    Ray->>Worker: Spawn remote actors
    Worker->>Worker: Initialize 3D parallelism
    
    loop Training Loop
        Trainer->>Worker: Submit training tasks
        Worker->>Worker: Forward/backward passes
        Worker->>Checkpoint: save_parallelized(step)
    end
    
    Trainer->>Ray: Shutdown workers
    Script->>Checkpoint: Trigger merge script
```

**Sources:** README.md and overall system architecture

### Error Handling and Monitoring

The workflows include several mechanisms for monitoring and debugging:

1. **Wandb Integration**: Real-time training metrics visualization
   - Loss curves, learning rate schedules
   - Validation scores, KL divergence (RL)
   - Advantage statistics, reward distributions (RL)

2. **Checkpoint Intervals**: Regular checkpoint saving allows recovery
   - Default: Every N steps (configurable in YAML)
   - Enables resuming from failures
   - Facilitates checkpoint selection based on validation

3. **Validation Splits**: Regular evaluation on held-out data
   - SFT: 1,000 samples from NuminaMath-CoT
   - RL: MATH-500 samples
   - Tracks overfitting and convergence

**Sources:** [README.md:104-106](), [README.md:151-155]()

## Next Steps

After understanding the overall pipeline architecture, proceed to the detailed workflow guides:

- [SFT Training Workflow](#8.1): Complete walkthrough of supervised fine-tuning
- [RL Training Workflow](#8.2): Complete walkthrough of reinforcement learning with PPO

For understanding individual components in depth, refer to the module-specific documentation:

- [nanoverl: RLHF Training Framework](#7): SFT and RL training infrastructure
- [nanovllm: High-Performance Inference Engine](#6): Rollout generation for RL
- [nanotron: 3D Parallelism Engine](#4): Model parallelization
- [nanosets: Zero-Copy Data Handling](#2): Data preparation and loading

---

