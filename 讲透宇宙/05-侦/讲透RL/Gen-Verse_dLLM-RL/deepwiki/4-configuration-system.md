<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/dLLM-RL · page 4 Configuration System · fetched 2026-12-07 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/readme.md](configs/readme.md)

</details>



The dLLM-RL framework uses a YAML-based configuration system to control all aspects of training, evaluation, and inference. Each configuration file governs a single project or job, specifying the model architecture, dataset, resource allocation, training hyperparameters, and execution mode (single-node or multi-node).

The configuration system is read by orchestration scripts (`rl.py`, `multinode_rl.py`, `eval.py`, `multinode_eval.py`) and SFT training scripts (`sft_*.py`) which load parameters and route execution to architecture-specific implementations. All configurations reside in the `configs/` directory with comprehensive documentation in [configs/readme.md:1-319]().

This page provides an overview of the configuration architecture. For detailed parameter specifications, see:
- [Configuration Overview](#4.1) - File structure and parameter categories
- [Training Configurations](#4.2) - SFT and RL parameters
- [Evaluation Configurations](#4.3) - Inference and benchmark settings
- [DeepSpeed & Distributed Configurations](#4.4) - Multi-node setup

## Configuration File Organization

The `configs/` directory contains YAML files organized by task type (evaluation, SFT, RL) and deployment mode (single-node vs multi-node). Configuration files are selected based on the target model architecture and training paradigm.

### Configuration Directory Structure

```mermaid
graph TB
    configs["configs/"]
    
    subgraph "Single-Node Configs"
        eval_single["Evaluation<br/>*_eval.yaml"]
        sft_single["SFT<br/>sft_*.yaml"]
        rl_single["RL<br/>rl_*.yaml"]
    end
    
    subgraph "Multi-Node Configs"
        eval_multi["Evaluation<br/>*_multinode_eval.yaml"]
        rl_multi["RL<br/>multinode_rl_*.yaml"]
    end
    
    subgraph "Model-Specific Configs"
        trado["TraDo/SDAR<br/>rl_trado.yaml<br/>sft_trado.yaml<br/>trado_eval.yaml"]
        dream["Dream/DiffuCoder<br/>rl_dream.yaml<br/>sft_dream.yaml<br/>dream_eval.yaml"]
        llada["LLaDA/MMaDA<br/>rl_llada.yaml<br/>sft_llada.yaml<br/>llada_eval.yaml"]
        multimodal["Multimodal<br/>rl_lladav.yaml<br/>sft_lladav.yaml<br/>lladav_eval.yaml<br/>mmada_v_eval.yaml"]
    end
    
    subgraph "Specialized Configs"
        value["With Value Model<br/>*_with_value.yaml"]
        process["Process Reward<br/>*_process_reward_rlhf_with_value.yaml"]
        code["Code Tasks<br/>*_code.yaml"]
    end
    
    configs --> eval_single
    configs --> sft_single
    configs --> rl_single
    configs --> eval_multi
    configs --> rl_multi
    
    eval_single --> trado
    eval_single --> dream
    eval_single --> llada
    eval_single --> multimodal
    
    sft_single --> trado
    sft_single --> dream
    sft_single --> llada
    sft_single --> multimodal
    
    rl_single --> trado
    rl_single --> dream
    rl_single --> llada
    rl_single --> multimodal
    
    rl_single --> value
    rl_single --> process
    rl_single --> code
```

**Configuration File Naming Convention:**
- Base configs: `{model}_{task}.yaml` (e.g., `rl_sdar.yaml`, `sft_dream.yaml`)
- Multi-node: `multinode_{task}_{model}.yaml` or `{model}_multinode_{task}.yaml`
- With value model: `{task}_{model}_with_value.yaml`
- Process reward: `{task}_{model}_process_reward_rlhf_with_value.yaml`

Sources: [configs/readme.md:1-55](), [configs/readme.md:129-293]()

## Configuration Execution Flow

Configuration files are loaded by orchestration scripts which parse the YAML, validate parameters, and route execution to model-specific implementations.

### Configuration to Script Mapping

```mermaid
graph LR
    subgraph "Configuration Files"
        eval_cfg["*_eval.yaml"]
        sft_cfg["sft_*.yaml"]
        rl_cfg["rl_*.yaml"]
        multinode_rl_cfg["multinode_rl_*.yaml"]
        multinode_eval_cfg["*_multinode_eval.yaml"]
    end
    
    subgraph "Orchestration Scripts"
        eval_py["eval.py"]
        multinode_eval_py["multinode_eval.py"]
        rl_py["rl.py"]
        multinode_rl_py["multinode_rl.py"]
    end
    
    subgraph "Training Scripts"
        sft_trado["train/sft_trado.py"]
        sft_sdar["train/sft_sdar.py"]
        sft_dream["train/sft_dream.py"]
        sft_llada["train/sft_llada.py"]
        sft_mmada["train/sft_mmada.py"]
    end
    
    subgraph "Pipeline Scripts"
        rollout["*_rl_rollout.py"]
        execute["rl_execute.py"]
        reward["rl_reward.py"]
        train_policy["train_*_policy.py"]
        train_value["train_*_value.py"]
    end
    
    eval_cfg -->|"config=configs/CONFIG"| eval_py
    multinode_eval_cfg -->|"config=configs/CONFIG"| multinode_eval_py
    
    sft_cfg -->|"accelerate launch<br/>config=configs/CONFIG"| sft_trado
    sft_cfg -->|"accelerate launch<br/>config=configs/CONFIG"| sft_sdar
    sft_cfg -->|"accelerate launch<br/>config=configs/CONFIG"| sft_dream
    sft_cfg -->|"accelerate launch<br/>config=configs/CONFIG"| sft_llada
    sft_cfg -->|"accelerate launch<br/>config=configs/CONFIG"| sft_mmada
    
    rl_cfg -->|"config=configs/CONFIG"| rl_py
    multinode_rl_cfg -->|"config=configs/CONFIG"| multinode_rl_py
    
    rl_py --> rollout
    rl_py --> execute
    rl_py --> reward
    rl_py --> train_policy
    rl_py --> train_value
    
    multinode_rl_py --> rollout
    multinode_rl_py --> execute
    multinode_rl_py --> reward
    multinode_rl_py --> train_policy
    multinode_rl_py --> train_value
```

**Command Line Usage:**
- Evaluation: `python eval.py config=configs/trado_eval.yaml`
- SFT: `accelerate launch --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml train/sft_trado.py config=configs/sft_trado.yaml`
- RL: `python rl.py config=configs/rl_trado.yaml`

Sources: [configs/readme.md:56-121]()

### Model Architecture to Configuration Mapping

The framework supports six model architectures across four main families. Each model requires architecture-specific configuration files for different training paradigms.

| Model Family | Architecture | Evaluation Config | SFT Config | RL Config | Multi-node RL | Script |
|-------------|-------------|------------------|------------|-----------|---------------|---------|
| **Block Diffusion** | TraDo | `trado_eval.yaml` | `sft_trado.yaml` | `rl_trado.yaml` | `multinode_rl_trado.yaml` | `sft_trado.py` |
| | SDAR | `sdar_eval.yaml` | `sft_sdar.yaml` | `rl_sdar.yaml` | `multinode_rl_sdar.yaml` | `sft_sdar.py` |
| **Adapted Full-Attention** | Dream | `dream_eval.yaml` | `sft_dream.yaml` | `rl_dream.yaml` | `multinode_rl_dream.yaml` | `sft_dream.py` |
| **Pretrained Full-Attention** | LLaDA/MMaDA | `llada_eval.yaml` | `sft_llada.yaml` | `rl_llada.yaml` | `multinode_rl_llada.yaml` | `sft_llada.py`/`sft_mmada.py` |
| **Multimodal** | LLaDA-V | `lladav_eval.yaml` | `sft_lladav.yaml` | `rl_lladav.yaml` | `multinode_rl_lladav.yaml` | `sft_lladav.py` |
| | MMaDA-V | `mmada_v_eval.yaml` | `sft_mmada_v.yaml` | `rl_mmada_v.yaml` | `multinode_rl_mmada_v.yaml` | `sft_mmada_v.py` |
| **Long-CoT** | TraDo-8B-Thinking | `trado_longcot_eval.yaml` | N/A | N/A | `trado_longcot_multinode_eval.yaml` | N/A |

**Value Model Variants:**
- `rl_trado_with_value.yaml`, `rl_sdar_with_value.yaml`: Actor-critic training with separate value model
- `multinode_rl_trado_with_value.yaml`, `multinode_rl_sdar_with_value.yaml`: Multi-node actor-critic

**Process Reward Variants:**
- `rl_trado_process_reward_rlhf_with_value.yaml`: Fine-grained RLHF with step-level rewards
- `multinode_rl_trado_process_reward_rlhf_with_value.yaml`: Multi-node process reward training

**Task-Specific Variants:**
- `rl_sdar_code.yaml`: Coding-specific RL training with execution validation

Sources: [configs/readme.md:10-46](), [configs/readme.md:129-293]()

## Configuration Categories

### Evaluation Configurations

Evaluation configurations specify the model checkpoint, target datasets, inference parameters, and sampling strategies for benchmark testing. These are consumed by `eval.py` (single-node) or `multinode_eval.py` (multi-node).

**Key Parameters:**
- `model.checkpoint_path`: Path to model checkpoint
- `dataset.eval_datasets`: List of benchmarks (e.g., MATH500, GSM8K, LiveCodeBench)
- `dataset.is_code_task`: Boolean flag for math vs code tasks
- `eval.sampling_strategy`: Static or dynamic remasking
- `eval.confidence_threshold`: Threshold for low-confidence remasking (0.9-0.95)

Sources: [configs/readme.md:10-22]()

### SFT Training Configurations

SFT configurations define supervised fine-tuning parameters including training method (semi-AR, trace, random-masking), learning rate schedules, and dataset specifications. These are passed to `accelerate launch` with the appropriate `train/sft_*.py` script.

**Key Parameters:**
- `training.method`: Semi-AR, trace, or random-masking
- `training.learning_rate`: Base learning rate (typical: 1e-5 to 5e-5)
- `training.num_epochs`: Training epochs
- `dataset.sft_dataset`: Path to SFT training data
- `model.block_size`: Block size for block diffusion models

**Required Script Selection by Model:**
- TraDo: `train/sft_trado.py` with `configs/sft_trado.yaml`
- SDAR: `train/sft_sdar.py` with `configs/sft_sdar.yaml`
- Dream: `train/sft_dream.py` with `configs/sft_dream.yaml`
- LLaDA: `train/sft_llada.py` with `configs/sft_llada.yaml`
- MMaDA: `train/sft_mmada.py` with `configs/sft_mmada.yaml`

Sources: [configs/readme.md:24-32](), [configs/readme.md:78-100]()

### RL Training Configurations

RL configurations control the reinforcement learning pipeline including rollout generation, reward calculation, and policy optimization. These are loaded by `rl.py` or `multinode_rl.py` which orchestrate the RL loop.

**Key Parameters:**
- `training.method`: TraceRL, coupled, or random masking
- `rollout.num_task_per_step`: Number of tasks sampled per RL step
- `rollout.num_response_per_task`: Number of responses per task
- `training.gradient_accumulation_steps`: Gradient accumulation steps
- `training.use_value_model`: Boolean for actor-critic training
- `dataset.rl_dataset`: Training dataset path
- `dataset.is_code_task`: Boolean for code vs math tasks

**RL Config Variants:**
- Base: `rl_trado.yaml`, `rl_sdar.yaml`, `rl_dream.yaml`, `rl_llada.yaml`
- With value model: `rl_trado_with_value.yaml`, `rl_sdar_with_value.yaml`
- Process reward: `rl_trado_process_reward_rlhf_with_value.yaml`
- Code tasks: `rl_sdar_code.yaml`
- Multi-node: `multinode_rl_*.yaml`

Sources: [configs/readme.md:34-48](), [configs/readme.md:103-121]()

## Multimodal Configuration Support

The framework provides specialized configurations for multimodal models (LLaDA-V, MMaDA-V) that integrate vision and language capabilities. These require additional environment setup and parameters.

### Multimodal-Specific Parameters

**Vision Model Configuration:**
- `model.vq_model_path`: Path to VQ-VAE model (required for MMaDA, e.g., `showlab/magvitv2`)
- `dataset.image_root`: Root directory for image files referenced in dataset JSON

**Environment Requirements:**
- Main environment: Install via `requirements_v.txt`
- vLLM environment: Separate environment for accelerated inference (requires Qwen3-VL-MoE support)

**Multimodal Dataset Structure:**
- SFT data: `data/sft_test_v.json`
- RL/Eval data: `data/SEEDBench_IMG_32.json`
- Images stored in unified directory (e.g., `data/images/`)

### Multimodal Configuration Files

| Model | Evaluation | SFT | RL | Multi-node RL | Scripts |
|-------|-----------|-----|----|--------------|---------| 
| LLaDA-V | `lladav_eval.yaml` | `sft_lladav.yaml` | `rl_lladav.yaml` | `multinode_rl_lladav.yaml` | `eval_v.py`, `rl_v.py`, `multinode_rl_v.py` |
| MMaDA-V | `mmada_v_eval.yaml` | `sft_mmada_v.yaml` | `rl_mmada_v.yaml` | `multinode_rl_mmada_v.yaml` | `eval_v.py`, `rl_v.py`, `multinode_rl_v.py` |

**Execution Commands:**
- Evaluation: `python eval_v.py config=configs/lladav_eval.yaml`
- RL Training: `python rl_v.py config=configs/rl_lladav.yaml`
- Multi-node RL: `python multinode_rl_v.py config=configs/multinode_rl_lladav.yaml` (on main node)
- SFT: `accelerate launch --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml train/sft_lladav.py config=configs/sft_lladav.yaml`

**Process Reward for Multimodal:**
For fine-grained RLHF with process rewards:
- `rl_lladav_process_reward_rlhf_with_value.yaml`
- `rl_mmada_v_process_reward_rlhf_with_value.yaml`

Sources: [configs/readme.md:129-293]()

## Configuration Selection Workflow

```mermaid
flowchart TD
    start["Select Configuration"] --> model_arch{"Model<br/>Architecture"}
    
    model_arch -->|"TraDo/SDAR"| trado_family["Block Diffusion<br/>Models"]
    model_arch -->|"Dream/DiffuCoder"| dream_family["Adapted Full-Attention<br/>Models"]
    model_arch -->|"LLaDA/MMaDA"| llada_family["Pretrained Full-Attention<br/>Models"]
    model_arch -->|"LLaDA-V/MMaDA-V"| multimodal_family["Multimodal<br/>Models"]
    
    trado_family --> task_type1{"Task Type"}
    dream_family --> task_type2{"Task Type"}
    llada_family --> task_type3{"Task Type"}
    multimodal_family --> task_type4{"Task Type"}
    
    task_type1 -->|"Evaluation"| eval_trado["trado_eval.yaml<br/>sdar_eval.yaml"]
    task_type1 -->|"SFT"| sft_trado["sft_trado.yaml<br/>sft_sdar.yaml"]
    task_type1 -->|"RL"| rl_choice1{"Training<br/>Variant"}
    
    task_type2 -->|"Evaluation"| eval_dream["dream_eval.yaml"]
    task_type2 -->|"SFT"| sft_dream["sft_dream.yaml"]
    task_type2 -->|"RL"| rl_dream["rl_dream.yaml"]
    
    task_type3 -->|"Evaluation"| eval_llada["llada_eval.yaml"]
    task_type3 -->|"SFT"| sft_llada["sft_llada.yaml<br/>sft_mmada.yaml"]
    task_type3 -->|"RL"| rl_llada["rl_llada.yaml<br/>rl_mmada.yaml"]
    
    task_type4 -->|"Evaluation"| eval_multi["lladav_eval.yaml<br/>mmada_v_eval.yaml"]
    task_type4 -->|"SFT"| sft_multi["sft_lladav.yaml<br/>sft_mmada_v.yaml"]
    task_type4 -->|"RL"| rl_choice2{"Training<br/>Variant"}
    
    rl_choice1 -->|"Base"| rl_base1["rl_trado.yaml<br/>rl_sdar.yaml"]
    rl_choice1 -->|"With Value"| rl_value1["rl_trado_with_value.yaml"]
    rl_choice1 -->|"Process Reward"| rl_process1["rl_trado_process_reward_rlhf_with_value.yaml"]
    rl_choice1 -->|"Code Task"| rl_code["rl_sdar_code.yaml"]
    
    rl_choice2 -->|"Base"| rl_base2["rl_lladav.yaml<br/>rl_mmada_v.yaml"]
    rl_choice2 -->|"With Value"| rl_value2["rl_lladav_with_value.yaml"]
    rl_choice2 -->|"Process Reward"| rl_process2["rl_lladav_process_reward_rlhf_with_value.yaml"]
    
    eval_trado --> deployment1{"Deployment"}
    eval_dream --> deployment2{"Deployment"}
    eval_llada --> deployment3{"Deployment"}
    eval_multi --> deployment4{"Deployment"}
    sft_trado --> sft_exec["accelerate launch"]
    sft_dream --> sft_exec
    sft_llada --> sft_exec
    sft_multi --> sft_exec
    rl_base1 --> deployment5{"Deployment"}
    rl_value1 --> deployment5
    rl_process1 --> deployment5
    rl_code --> deployment5
    rl_dream --> deployment6{"Deployment"}
    rl_llada --> deployment7{"Deployment"}
    rl_base2 --> deployment8{"Deployment"}
    rl_value2 --> deployment8
    rl_process2 --> deployment8
    
    deployment1 -->|"Single-Node"| exec_eval1["python eval.py"]
    deployment1 -->|"Multi-Node"| exec_eval1_multi["python multinode_eval.py"]
    deployment2 -->|"Single-Node"| exec_eval2["python eval.py"]
    deployment2 -->|"Multi-Node"| exec_eval2_multi["python multinode_eval.py"]
    deployment3 -->|"Single-Node"| exec_eval3["python eval.py"]
    deployment3 -->|"Multi-Node"| exec_eval3_multi["python multinode_eval.py"]
    deployment4 -->|"Single-Node"| exec_eval4["python eval_v.py"]
    deployment4 -->|"Multi-Node"| exec_eval4_multi["python multinode_eval_v.py"]
    
    deployment5 -->|"Single-Node"| exec_rl1["python rl.py"]
    deployment5 -->|"Multi-Node"| exec_rl1_multi["python multinode_rl.py"]
    deployment6 -->|"Single-Node"| exec_rl2["python rl.py"]
    deployment6 -->|"Multi-Node"| exec_rl2_multi["python multinode_rl.py"]
    deployment7 -->|"Single-Node"| exec_rl3["python rl.py"]
    deployment7 -->|"Multi-Node"| exec_rl3_multi["python multinode_rl.py"]
    deployment8 -->|"Single-Node"| exec_rl4["python rl_v.py"]
    deployment8 -->|"Multi-Node"| exec_rl4_multi["python multinode_rl_v.py"]
```

Sources: [configs/readme.md:7-121](), [configs/readme.md:186-249]()

## Required Configuration Parameters

All configuration files must specify these essential parameters:

### Core Required Fields
- **Model name**: Identifier for the specific model checkpoint or architecture
- **Dataset name**: Target dataset for training or evaluation
- **Data type**: Either "math" or "code" to specify the task domain
- **Number of nodes/GPUs**: Resource allocation specification
- **DeepSpeed configuration**: Corresponding to the node count for distributed training

### Project Configuration
Each configuration file must maintain consistency in the `experiment.project` field, which should match the configuration filename for proper organization and tracking.

Sources: [configs/readme.md:45-53]()

## Creating Custom Configurations

To create custom configuration files:

1. **Choose a base template**: Select an existing configuration file that matches your target model architecture and task type
2. **Set project name**: Ensure `experiment.project` matches your new configuration filename
3. **Modify required fields**: Update model name, dataset, and resource specifications
4. **Test incrementally**: Start with related example configurations to understand parameter interactions

The configuration system is designed for experimentation flexibility while maintaining consistency across the framework's various training and evaluation pipelines.

Sources: [configs/readme.md:51-55]()

---

