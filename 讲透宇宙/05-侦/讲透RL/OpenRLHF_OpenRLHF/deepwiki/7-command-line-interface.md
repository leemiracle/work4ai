<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 7 Command Line Interface · fetched 2026-11-13 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/cli/__init__.py](openrlhf/cli/__init__.py)
- [openrlhf/cli/serve_rm.py](openrlhf/cli/serve_rm.py)
- [openrlhf/cli/train_rm.py](openrlhf/cli/train_rm.py)
- [openrlhf/cli/train_sft.py](openrlhf/cli/train_sft.py)

</details>



This page documents all command-line entry points for training, inference, and utility operations in OpenRLHF. For detailed parameter configurations and training workflows, see [Training Script Arguments and Configuration](#7.1). For LoRA-specific options, see [LoRA and Parameter-Efficient Fine-Tuning](#7.2). For checkpoint handling, see [Checkpoint Management and Model Saving](#7.3).

---

## Command Categories

OpenRLHF provides three categories of CLI commands, each with distinct execution patterns and purposes. Typical CLI commands map to specific trainer implementations and execution environments:

**CLI to Implementation Mapping**
```mermaid
graph TB
    subgraph "Training_Commands"
        RayBased["Ray-Based_Training<br/>train_ppo_ray.py"]
        DeepSpeedBased["DeepSpeed-Based_Training<br/>train_sft.py<br/>train_rm.py<br/>train_dpo.py"]
    end
    
    subgraph "Inference_and_Serving"
        ServeRM["serve_rm.py<br/>FastAPI_Reward_Service"]
    end
    
    subgraph "Utility_Commands"
        LoraCombiner["lora_combiner.py<br/>Merge_LoRA_adapters"]
    end
    
    RayBased -->|"ray job submit"| Execution1["Distributed_RL<br/>PPOTrainer"]
    DeepSpeedBased -->|"deepspeed --module"| Execution2["Single-objective<br/>SFT/RM/DPO_Trainer"]
    
    ServeRM -->|"python -m"| Output3["HTTP_API<br/>RewardModelProxy"]
    LoraCombiner -->|"python -m"| Output4["Merged_model<br/>PeftModel.merge_and_unload"]
```

**Sources:** [openrlhf/cli/train_sft.py:128-142](), [openrlhf/cli/train_rm.py:134-147]()

---

## Invocation Patterns

### Ray-Based Training (PPO/REINFORCE)

Ray-based training requires a Ray cluster and uses `ray job submit` for distributed orchestration. It manages multiple `RayActorGroup` instances for the different models involved in RL.

```bash
# Start Ray cluster
ray start --head --node-ip-address 0.0.0.0 --num-gpus 8

# Submit training job
ray job submit --address="http://127.0.0.1:8265" \
   --runtime-env-json='{"working_dir": "/openrlhf"}' \
   -- python3 -m openrlhf.cli.train_ppo_ray \
   --actor_num_nodes 1 \
   --actor_num_gpus_per_node 8 \
   --actor_model_name_or_path meta-llama/Meta-Llama-3-8B \
   ... # additional arguments
```

**Key characteristics:**
- Orchestrates multiple model groups: `PolicyModelActor`, `CriticModelActor`, `RewardModelActor`, and `ReferenceModelActor` using `RayActorGroup`.
- Integrates `vLLM` engines for high-throughput generation via `create_vllm_engines`.
- Supports complex colocation strategies like `colocate_all` or `colocate_actor_ref` to share GPU memory via `placement_group`.

**Sources:** No direct code citations from the provided snippets for `train_ppo_ray.py` were available.

---

### DeepSpeed-Based Training (SFT/RM/DPO)

DeepSpeed-based training uses the `deepspeed` launcher for tasks that typically involve one or two models (e.g., Actor and Reference).

```bash
deepspeed --module openrlhf.cli.train_sft \
   --model.model_name_or_path meta-llama/Meta-Llama-3-8B \
   --data.dataset Open-Orca/OpenOrca \
   --ds.zero_stage 2 \
   --train.max_epochs 1 \
   ... # additional arguments
```

**Applicable commands:**
- `openrlhf.cli.train_sft` - Initializes `Actor` and uses `SFTTrainer` [openrlhf/cli/train_sft.py:19-142]().
- `openrlhf.cli.train_rm` - Initializes regression model via `get_llm_for_sequence_regression` and uses `RewardModelTrainer` [openrlhf/cli/train_rm.py:20-147]().
- `openrlhf.cli.train_dpo` - Initializes `Actor` and `ref_model` and uses `DPOTrainer`.

**Key characteristics:**
- Relies on `strategy.setup_distributed()` for backend initialization [openrlhf/cli/train_sft.py:15-16]().
- Uses `DeepspeedStrategy` (via `get_strategy`) to manage ZeRO stages, optimizers, and gradient clipping [openrlhf/cli/train_sft.py:15-115]().
- Directly saves models via `strategy.save_model` after training [openrlhf/cli/train_sft.py:147]().

**Sources:** [openrlhf/cli/train_sft.py:1-150](), [openrlhf/cli/train_rm.py:1-160]()

---

## Command Reference Map

The following diagram maps CLI entry points to their internal components and data structures:

**CLI Architecture and Data Flow**
```mermaid
graph LR
    subgraph "CLI_Entry_Points"
        TrainPPO["train_ppo_ray.py"]
        TrainSFT["train_sft.py"]
        TrainRM["train_rm.py"]
        TrainDPO["train_dpo.py"]
    end
    
    subgraph "Internal_Logic"
        PPOT["PPOTrainer (Ray_Remote)"]
        SFTT["SFTTrainer"]
        RMT["RewardModelTrainer"]
        DPOT["DPOTrainer"]
    end
    
    subgraph "Data_Structures"
        SFTD["SFTDataset"]
        RWD["RewardDataset"]
    end
    
    subgraph "Inference_Engine"
        vLLM["vLLM_Engines"]
    end
    
    TrainPPO --> PPOT
    TrainSFT --> SFTT
    TrainRM --> RMT
    TrainDPO --> DPOT
    
    PPOT --> vLLM
    
    SFTT --> SFTD
    RMT --> RWD
    DPOT --> RWD
```

**Sources:** [openrlhf/cli/train_sft.py:56-64](), [openrlhf/cli/train_rm.py:55-61]()

---

## Common Argument Patterns

All training commands share several functional argument categories. For a comprehensive reference of all arguments, see [Training Script Arguments and Configuration](#7.1).

### Model and Checkpoint Arguments
Arguments for loading and saving models.
- `--model.model_name_or_path`: Path to pretrained model or HF model ID.
- `--ckpt.load_enable`: Resume training from a specific state [openrlhf/cli/train_sft.py:119]().
- `--ckpt.output_dir`: Output directory for final models and checkpoints [openrlhf/cli/train_sft.py:125]().
- `--ckpt.save_hf`: Save in HuggingFace format for easy deployment [openrlhf/cli/train_sft.py:140]().

### DeepSpeed and Optimization
Arguments for memory efficiency and speed.
- `--ds.zero_stage`: DeepSpeed ZeRO stage [openrlhf/cli/train_sft.py:178]().
- `--model.gradient_checkpointing_enable`: Enable to reduce VRAM usage during training [openrlhf/cli/train_sft.py:41]().
- `--ds.attn_implementation`: Select attention backend, e.g., `flash_attention_2` [openrlhf/cli/train_sft.py:22]().
- `--ds.packing_samples`: Enable sample packing to increase training throughput [openrlhf/cli/train_sft.py:31]().

### LoRA and PEFT
Arguments for Parameter-Efficient Fine-Tuning. For detailed configuration options and interactions with DeepSpeed, see [LoRA and Parameter-Efficient Fine-Tuning](#7.2).
- `--ds.lora.rank`: Rank of LoRA adapters [openrlhf/cli/train_sft.py:26]().
- `--ds.lora.target_modules`: Specific modules to apply LoRA adapters to [openrlhf/cli/train_sft.py:28]().
- `--ds.load_in_4bit`: Enable 4-bit quantization (QLoRA) [openrlhf/cli/train_sft.py:25]().

**Sources:** [openrlhf/cli/train_sft.py:22-178]()

---

## PPO-Specific Arguments

`train_ppo_ray.py` includes unique arguments for distributed RL coordination and multi-model resource management.

### Distributed Resource Allocation
- `--actor.num_nodes` / `--actor.num_gpus_per_node`: GPU resources for the policy model.
- `--vllm.num_engines` / `--vllm.tensor_parallel_size`: Resources for vLLM inference acceleration.
- `--train.colocate_all`: Flag to pack all RL models onto the same GPUs to maximize resource utilization.

### RL Algorithm Configuration
- `--algo.kl.init_coef`: Initial KL divergence penalty coefficient.
- `--algo.advantage.is_correction_enable`: Enable Importance Sampling correction for vLLM rollouts.

**Sources:** No direct code citations from the provided snippets for `train_ppo_ray.py` were available.

---

## Reward Model Serving

The `serve_rm.py` script provides a FastAPI-based proxy for reward modeling. It allows external components to query reward scores via HTTP.

**Serving Architecture**
```mermaid
graph LR
    subgraph "Reward_Service"
        RMProxy["RewardModelProxy"]
        FastAPI["FastAPI_Server"]
    end
    
    subgraph "Model_Components"
        Model["Reward_Model<br/>get_llm_for_sequence_regression"]
        Tok["Tokenizer"]
    end
    
    Client["HTTP_Client"] -->|"/get_reward"| FastAPI
    FastAPI --> RMProxy
    RMProxy --> Model
    RMProxy --> Tok
```

- **Entrypoint**: `python -m openrlhf.cli.serve_rm` [openrlhf/cli/serve_rm.py:74-137]().
- **Implementation**: Uses `RewardModelProxy` to wrap the sequence regression model [openrlhf/cli/serve_rm.py:16-30]().
- **Interface**: Exposes a `/get_reward` POST endpoint accepting queries and prompts [openrlhf/cli/serve_rm.py:128-136]().

**Sources:** [openrlhf/cli/serve_rm.py:1-137]()

---

## Checkpoint Management

OpenRLHF handles both DeepSpeed optimization states and standard HuggingFace weights through unified configuration options.

- **Loading**: Use `--ckpt.path` combined with `--ckpt.load_enable` to restore `consumed_samples` and resume training states [openrlhf/cli/train_sft.py:119-123]().
- **Saving**: Controlled by `--ckpt.save_steps` and rotation policies managed by the underlying strategy [openrlhf/cli/train_sft.py:147]().
- **Merging**: Use the `lora_combiner` utility to merge LoRA adapters back into base models for standard deployment.

For detailed documentation on checkpoint formats, policies, and the LoRA combiner utility, see [Checkpoint Management and Model Saving](#7.3).

**Sources:** [openrlhf/cli/train_sft.py:119-125](), [openrlhf/cli/train_sft.py:147]()

---

