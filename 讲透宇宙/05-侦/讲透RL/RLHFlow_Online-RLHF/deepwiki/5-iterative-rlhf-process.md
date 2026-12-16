<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/Online-RLHF · page 5 Iterative RLHF Process · fetched 2026-12-07 -->

# Iterative RLHF Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_loop.sh](run_loop.sh)
- [run_loop2.sh](run_loop2.sh)

</details>



## Purpose and Scope

This document describes the core iterative RLHF training loop that forms the heart of the Online-RLHF system. The iterative process automatically orchestrates multiple rounds of response generation, reward annotation, and DPO training to progressively improve model performance through reinforcement learning from human feedback.

For information about the individual components within each iteration, see:
- Data Generation: [Data Generation](#5.2)
- Reward Annotation: [Reward Annotation](#5.4) 
- DPO Training: [DPO Training](#5.5)

For configuration details, see [Configuration Management](#6).

## Overview

The iterative RLHF process implements the core training loop where each iteration improves upon the previous model through three sequential phases: data generation, reward annotation, and DPO training. The process typically runs for 3 iterations, with each iteration producing a refined model that serves as the starting point for the next iteration.

### High-Level Iteration Flow

```mermaid
graph TD
    A[Initial_SFT_Model] --> B["Iteration 1"]
    B --> C["LLaMA3_iter1"]
    C --> D["Iteration 2"]
    D --> E["LLaMA3_iter2"]
    E --> F["Iteration 3"]
    F --> G["LLaMA3_iter3"]
    
    subgraph "Single Iteration Process"
        H["gen_hf2.py"] --> I["merge_data.py"]
        I --> J["get_rewards.py"]
        J --> K["run_dpo.py"]
    end
    
    B --> H
    D --> H
    F --> H
```

Sources: [run_loop2.sh:79-96](), [README.md:151-219]()

## Main Orchestration Script

The primary orchestration is handled by `run_loop2.sh`, which manages the complete iterative training pipeline. This script coordinates environment switching, parameter passing, and sequential execution of each iteration.

### Script Structure

```mermaid
graph TD
    A["run_loop2.sh"] --> B["Bash Environment Setup"]
    B --> C["Initial Configuration"]
    C --> D["For Loop: i=1 to 3"]
    D --> E["run_iteration() Function"]
    
    subgraph "run_iteration Function"
        F["conda activate vllm"]
        G["Parallel gen_hf2.py (8 GPUs)"]
        H["merge_data.py"]
        I["get_rewards.py"]
        J["conda activate rlhflow"]
        K["Generate dpo_config.yaml"]
        L["run_dpo.py"]
    end
    
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

Sources: [run_loop2.sh:1-98]()

### Key Configuration Parameters

The script defines several critical parameters that control the iterative process:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `initial_model` | `RLHFlow/LLaMA3-SFT-v2` | Starting model for first iteration |
| `base_path` | `./iter_dpo` | Output directory for all iterations |
| `iteration_prefix` | `Test` | Prefix for naming iteration outputs |
| `my_world_size` | 8 | Number of parallel GPU processes |

Sources: [run_loop2.sh:8-13](), [run_loop2.sh:31]()

## Individual Iteration Workflow

Each iteration follows a consistent pattern implemented in the `run_iteration()` function, which takes five parameters and executes the complete generation-annotation-training pipeline.

### Iteration Parameters

```mermaid
graph LR
    A["run_iteration()"] --> B["iteration: LLaMA3_iter1"]
    A --> C["model_path: RLHFlow/LLaMA3-SFT-v2"]
    A --> D["jsonl_input: RLHFlow/ultrafeedback_iter1"]
    A --> E["json_output: ./iter_dpo/Test1_LLaMA3_iter1"]
    A --> F["model_output: ./iter_dpo/Test1_LLaMA3_iter1_reward.json"]
```

Sources: [run_loop2.sh:19-25]()

### Environment Management

The iteration process requires switching between two conda environments:

1. **vllm environment**: Used for data generation and reward annotation
2. **rlhflow environment**: Used for DPO training

```mermaid
graph TD
    A["conda activate vllm"] --> B["Data Generation Phase"]
    B --> C["8x gen_hf2.py processes"]
    C --> D["merge_data.py"]
    D --> E["get_rewards.py"]
    E --> F["conda activate rlhflow"]
    F --> G["DPO Training Phase"]
    G --> H["run_dpo.py"]
```

Sources: [run_loop2.sh:26](), [run_loop2.sh:46]()

## Parallel Data Generation

The data generation phase launches 8 parallel processes using `gen_hf2.py`, each assigned to a specific GPU and processing a subset of the input data.

### GPU Allocation Pattern

```mermaid
graph TD
    A["CUDA_VISIBLE_DEVICES=0"] --> B["gen_hf2.py --local_index 0"]
    C["CUDA_VISIBLE_DEVICES=1"] --> D["gen_hf2.py --local_index 1"]
    E["CUDA_VISIBLE_DEVICES=2"] --> F["gen_hf2.py --local_index 2"]
    G["..."] --> H["..."]
    I["CUDA_VISIBLE_DEVICES=7"] --> J["gen_hf2.py --local_index 7"]
    
    B --> K["wait command"]
    D --> K
    F --> K
    H --> K
    J --> K
    
    K --> L["merge_data.py"]
```

Sources: [run_loop2.sh:35-44]()

### Generation Parameters

Each parallel process uses consistent parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--K` | 4 | Number of responses per prompt |
| `--temperature` | 1.0 | Sampling temperature |
| `--my_world_size` | 8 | Total number of parallel processes |
| `--eos_ids` | 128009 | End-of-sequence token ID |

Sources: [run_loop2.sh:35-42]()

## Dynamic Configuration Generation

Each iteration dynamically generates a `dpo_config.yaml` file with iteration-specific parameters using a heredoc in the shell script.

### Configuration Template

```mermaid
graph TD
    A["run_iteration variables"] --> B["cat <<EOT > dpo_config.yaml"]
    B --> C["run_name: $iteration"]
    B --> D["output_dir: $iteration"]
    B --> E["model_name_or_path: $model_path"]
    B --> F["train_dir: $model_output"]
    B --> G["Static hyperparameters"]
    
    G --> H["learning_rate: 5.0e-7"]
    G --> I["num_train_epochs: 2"]
    G --> J["batch_size: 1"]
    G --> K["gradient_accumulation_steps: 16"]
```

Sources: [run_loop2.sh:47-73]()

## Iteration Chain Management

The script implements logic to chain iterations together by using the output model from each iteration as the input for the next iteration.

### Model Path Resolution

```mermaid
graph TD
    A["Loop iteration i"] --> B{"i == 1?"}
    B -->|Yes| C["model_path = initial_model"]
    B -->|No| D["previous_iteration = i-1"]
    D --> E["model_path = LLaMA3_iter{previous_iteration}"]
    
    C --> F["run_iteration()"]
    E --> F
```

Sources: [run_loop2.sh:88-93]()

## Dataset Progression

The system uses different prompt datasets for each iteration, following a naming convention that ensures appropriate data distribution across iterations.

### Dataset Naming Pattern

```mermaid
graph LR
    A["Iteration 1"] --> B["RLHFlow/ultrafeedback_iter1"]
    C["Iteration 2"] --> D["RLHFlow/ultrafeedback_iter2"]
    E["Iteration 3"] --> F["RLHFlow/ultrafeedback_iter3"]
```

Sources: [run_loop2.sh:83]()

## Process Synchronization

The script uses bash `wait` commands to ensure proper synchronization between parallel processes and sequential phases.

### Synchronization Points

```mermaid
graph TD
    A["8 Parallel gen_hf2.py processes"] --> B["wait command"]
    B --> C["merge_data.py"]
    C --> D["get_rewards.py"]
    D --> E["run_dpo.py"]
    E --> F["Next iteration"]
```

Sources: [run_loop2.sh:43]()

---

