<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page DeepSeek R1 Reproduction and Open Math Reasoning · fetched 2026-11-22 -->

# DeepSeek R1 Reproduction and Open Math Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [char_count/REQUIRED_VERL.txt](char_count/REQUIRED_VERL.txt)
- [collabllm/README.md](collabllm/README.md)
- [collabllm/REQUIRED_VERL.txt](collabllm/REQUIRED_VERL.txt)
- [dapo/README.md](dapo/README.md)
- [dapo/REQUIRED_VERL.txt](dapo/REQUIRED_VERL.txt)
- [deepeyes/README.md](deepeyes/README.md)
- [deepeyes/REQUIRED_VERL.txt](deepeyes/REQUIRED_VERL.txt)
- [entropy/README.md](entropy/README.md)
- [entropy/REQUIRED_VERL.txt](entropy/REQUIRED_VERL.txt)

</details>



This page details the implementation and workflows for reproducing the DeepSeek R1 distillation process and the Open Math Reasoning (OMR) supervised fine-tuning (SFT) recipe. These recipes leverage the `verl` framework's distributed training capabilities to scale mathematical reasoning capabilities in large language models.

## DeepSeek R1 Distillation and Evaluation

The DeepSeek R1 reproduction recipe focuses on distilling reasoning capabilities from high-quality reasoning trajectories (Chain-of-Thought) into student models. The workflow encompasses data preparation, reinforcement learning (RL) training using GRPO, and a robust evaluation pipeline.

### Task Configuration and Evaluation
The reproduction effort includes specific configurations for various mathematical and reasoning benchmarks. For instance, the recipe supports evaluation on AIME24, AIME25, AMC, and OMNI-MATH [entropy/README.md:77-88]().

The evaluation pipeline typically involves:
1.  **Response Generation**: Using the `vLLM` rollout system to generate long-form reasoning traces.
2.  **Answer Extraction**: Extracting the final answer, often enclosed in `\boxed{}` tags.
3.  **Reward Calculation**: Comparing the extracted answer against ground truth labels using task-specific reward functions.

### R1 Training Workflow
The R1 recipe utilizes the Group Relative Policy Optimization (GRPO) algorithm to optimize the model based on these reasoning rewards. The training process is designed to prevent "entropy collapse," a common issue where models become overconfident and stop exploring [entropy/README.md:61-62]().

#### Natural Language to Code Entity Mapping: R1 Reproduction
The following diagram illustrates how high-level R1 training concepts map to specific code entities within the recipe structure.

**DeepSeek R1 Training Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Reasoning Trajectory"
        "Entropy Control"
        "Math Evaluation"
    end

    subgraph "Code Entity Space"
        "run_grpo.sh"["run_grpo.sh"]
        "KL_Cov"["KL-Cov / Clip-Cov"]
        "RewardFunc"["reward_functions.py"]
        "DAPO_Config"["dapo/run_dapo_qwen2.5_32b.sh"]
    end

    "Reasoning Trajectory" --> "run_grpo.sh"
    "Entropy Control" --> "KL_Cov"
    "Math Evaluation" --> "RewardFunc"
    "DAPO_Config" -- "Reproduces R1-Zero Performance" --> "run_grpo.sh"
```
**Sources:** [entropy/README.md:39-53](), [dapo/README.md:18-20]()

## Open Math Reasoning (OMR) SFT Recipe

The Open Math Reasoning recipe provides a comprehensive pipeline for Supervised Fine-Tuning (SFT) on large-scale mathematical datasets. It supports both FSDP and Megatron backends for maximum hardware flexibility.

### Dataset Preprocessing
Before training, datasets must be preprocessed into a format compatible with `verl`. This typically involves:
*   **Format Conversion**: Converting raw Hugging Face datasets into `.parquet` or `.jsonl` formats.
*   **Role Mapping**: Ensuring conversation roles (e.g., `user`, `assistant`) are correctly mapped for SFT objectives.
*   **Tokenization**: Pre-calculating token lengths to optimize batching and prevent OOM errors during training.

For example, the `collabllm` variant of this reasoning recipe uses a dedicated `process_dataset.py` script to handle multi-turn math data [collabllm/README.md:19-23]().

### Distributed Backends
The OMR recipe is designed to run across diverse hardware setups:
*   **FSDP (Fully Sharded Data Parallel)**: Ideal for single-node or smaller multi-node setups where simplicity is preferred.
*   **Megatron-LM**: Used for large-scale multi-node training (e.g., 32B+ models) requiring Tensor Parallelism (TP) and Pipeline Parallelism (PP) [entropy/README.md:47-53]().

### Training Execution
The recipe provides standardized shell scripts for launching SFT. These scripts handle the environment setup and Hydra configuration overrides.

| Feature | FSDP Backend | Megatron Backend |
| :--- | :--- | :--- |
| **Scaling** | Good for < 7B models | Excellent for 32B - 671B |
| **Memory** | Shards parameters/gradients | TP/PP/Optimizer Sharding |
| **Config** | `fsdp_sft.yaml` | `megatron_sft.yaml` |

#### Data Flow: OMR SFT Pipeline
The diagram below traces the data flow from raw mathematical datasets through the distributed training backend.

**OMR SFT Data Flow**
```mermaid
graph LR
    subgraph "Data Preparation"
        "Raw_HF_Data"["HuggingFace Dataset"]
        "Process_Script"["process_dataset.py"]
        "Parquet_File"["train.parquet"]
    end

    subgraph "Distributed Training"
        "FSDP_Actor"["FSDP Strategy"]
        "Megatron_Actor"["Megatron Strategy"]
        "SFT_Trainer"["verl.trainer.sft.trainer"]
    end

    "Raw_HF_Data" --> "Process_Script"
    "Process_Script" --> "Parquet_File"
    "Parquet_File" --> "SFT_Trainer"
    "SFT_Trainer" --> "FSDP_Actor"
    "SFT_Trainer" --> "Megatron_Actor"
```
**Sources:** [collabllm/README.md:19-38](), [entropy/README.md:39-53]()

## Key Implementation Details

### Entropy Mechanism for Reasoning
A critical component of the R1 reproduction is the implementation of strategies to alleviate entropy collapse. The recipe implements two primary methods:
*   **Clip-Cov**: Restricts updates for high-covariance tokens to maintain exploration [entropy/README.md:67-68]().
*   **KL-Cov**: A KL-divergence based constraint that effectively prevents the policy from becoming too narrow during RL [entropy/README.md:83-88]().

### Configuration Parameters
Key configuration overrides for these recipes include:
*   `actor_rollout_ref.actor.clip_ratio_low`: Sets the lower bound for PPO/DAPO clipping [dapo/README.md:64-65]().
*   `actor_rollout_ref.actor.clip_ratio_high`: Sets the upper bound, crucial for the "Decoupled Clip" strategy [dapo/README.md:65-68]().
*   `algorithm.filter_groups.enable`: Enables dynamic sampling to filter out non-informative groups (e.g., groups where all samples are correct or all are wrong) [dapo/README.md:87-93]().

**Sources:**
*   [entropy/README.md:61-68]()
*   [dapo/README.md:55-76]()
*   [dapo/README.md:80-97]()
*   [collabllm/README.md:40-62]()

---

