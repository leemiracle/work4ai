<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/dLLM-RL · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [configs/readme.md](configs/readme.md)

</details>



This page provides a practical walkthrough for setting up and running your first experiments with the dLLM-RL framework. It covers the essential steps from installation to executing evaluation, SFT, and RL tasks. For detailed installation instructions, see [Installation & Dependencies](#2.1). For comprehensive data management information, see [Data Management](#2.2).

## Overview of the Getting Started Process

The dLLM-RL framework follows a configuration-driven architecture where all experiments are controlled through YAML files located in the `configs/` directory. The typical workflow involves: (1) environment setup, (2) data acquisition, (3) configuration selection, and (4) task execution using model-specific Python scripts.

```mermaid
graph TB
    subgraph "Setup Phase"
        ENV["conda create dllm-rl<br/>Install dependencies<br/>requirements.txt or requirements_v.txt"]
        DATA["python download_data.py<br/>Acquire datasets<br/>MATH500, MATH_train, etc."]
    end
    
    subgraph "Configuration Phase"
        SELECT["Select config from configs/<br/>*_eval.yaml for evaluation<br/>sft_*.yaml for SFT<br/>rl_*.yaml for RL"]
        MODIFY["Modify required fields:<br/>model_name, dataset_name<br/>num_gpus, optimized_name"]
    end
    
    subgraph "Execution Phase"
        EVAL["eval.py or multinode_eval.py<br/>config=configs/CONFIG.yaml"]
        SFT["accelerate launch train/sft_*.py<br/>config=configs/CONFIG.yaml"]
        RL["rl.py or multinode_rl.py<br/>config=configs/CONFIG.yaml"]
    end
    
    ENV --> DATA
    DATA --> SELECT
    SELECT --> MODIFY
    MODIFY --> EVAL
    MODIFY --> SFT
    MODIFY --> RL
```

**Sources:** [README.md:107-148](), [configs/readme.md:1-120]()

## Installation Quick Reference

The framework requires Python 3.10, PyTorch 2.6.0, and Flash Attention. A basic installation involves:

```bash
conda create --name dllm-rl python=3.10
source activate dllm-rl
pip install torch==2.6.0
pip install --no-cache-dir \
  https://github.com/Dao-AILab/flash-attention/releases/download/v2.7.4.post1/\
flash_attn-2.7.4.post1+cu12torch2.6cxx11abiFALSE-cp310-cp310-linux_x86_64.whl
pip install -r requirements.txt
```

For multimodal models (LLaDA-V, MMaDA-V), use `requirements_v.txt` instead and set up a separate vLLM environment. See [Installation & Dependencies](#2.1) for complete details.

**Sources:** [README.md:110-119](), [configs/readme.md:134-155]()

## Data Acquisition

The `download_data.py` script in the `data/` directory handles dataset acquisition. Navigate to the data directory and download required datasets:

```bash
cd data
python download_data.py --dataset MATH500      # Evaluation dataset
python download_data.py --dataset MATH_train   # RL training dataset
python download_data.py --dataset GSM8K        # Additional evaluation
cd ..
```

Available datasets include:
- **Evaluation:** MATH500, GSM8K, LiveCodeBench
- **RL Training:** MATH_train, PrimeIntellect
- **SFT:** demon_openr1math (requires preprocessing via `preprocess_sft.ipynb`)

For multimodal tasks, place images in a unified directory (e.g., `data/images/`) and set the `image_root` parameter in your configuration. See [Data Management](#2.2) for detailed dataset structure requirements.

**Sources:** [README.md:122-133](), [configs/readme.md:169-182]()

## Configuration File Selection

All experiments are controlled by YAML configuration files in the `configs/` directory. The framework provides pre-configured templates organized by task type and model architecture.

### Configuration Selection Matrix

| Task Type | Model Family | Single-Node Config | Multi-Node Config |
|-----------|-------------|-------------------|-------------------|
| **Evaluation** | TraDo | `trado_eval.yaml` | `trado_multinode_eval.yaml` |
| | SDAR | `sdar_eval.yaml` | `sdar_multinode_eval.yaml` |
| | Dream/Diffu-Coder | `dream_eval.yaml` | `dream_multinode_eval.yaml` |
| | LLaDA/MMaDA | `llada_eval.yaml` | `llada_multinode_eval.yaml` |
| | LLaDA-V | `lladav_eval.yaml` | `lladav_eval.yaml` |
| | MMaDA-V | `mmada_v_eval.yaml` | `mmada_v_eval.yaml` |
| **SFT** | TraDo | `sft_trado.yaml` | (use accelerate multi-node) |
| | SDAR | `sft_sdar.yaml` | (use accelerate multi-node) |
| | Dream/Diffu-Coder | `sft_dream.yaml` | (use accelerate multi-node) |
| | LLaDA/MMaDA | `sft_llada.yaml` | (use accelerate multi-node) |
| **RL** | TraDo | `rl_trado.yaml` | `multinode_rl_trado.yaml` |
| | TraDo (w/ value) | `rl_trado_with_value.yaml` | `multinode_rl_trado_with_value.yaml` |
| | SDAR | `rl_sdar.yaml` | `multinode_rl_sdar.yaml` |
| | Dream/Diffu-Coder | `rl_dream.yaml` | `multinode_rl_dream.yaml` |
| | LLaDA/MMaDA | `rl_llada.yaml` | `multinode_rl_llada.yaml` |

**Sources:** [configs/readme.md:7-48](), [configs/readme.md:129-249]()

### Required Configuration Fields

Before running any experiment, you must modify at minimum:
- `model.model_name` - Path or identifier for the model
- `dataset.dataset_name` - Dataset to use (e.g., "MATH500", "MATH_train")
- `experiment.optimized_name` - Output directory for results/checkpoints
- DeepSpeed config path - Corresponding to your node count (1-16 nodes)

Detailed parameter descriptions are embedded in each configuration file. See [Configuration System](#4) for comprehensive documentation.

**Sources:** [configs/readme.md:51-53]()

## Running Your First Evaluation

Evaluation uses the `eval.py` script (single-node) or `multinode_eval.py` (multi-node) with model-specific configuration files.

```mermaid
graph LR
    subgraph "Evaluation Scripts"
        EVAL_PY["eval.py<br/>Single-node execution"]
        MULTI_EVAL["multinode_eval.py<br/>Multi-node execution"]
        EVAL_V["eval_v.py<br/>Multimodal single-node"]
        MULTI_EVAL_V["multinode_eval_v.py<br/>Multimodal multi-node"]
    end
    
    subgraph "Configuration Files"
        TRADO_EVAL["trado_eval.yaml<br/>TraDo models"]
        SDAR_EVAL["sdar_eval.yaml<br/>SDAR models"]
        DREAM_EVAL["dream_eval.yaml<br/>Dream/Diffu-Coder"]
        LLADA_EVAL["llada_eval.yaml<br/>LLaDA/MMaDA"]
        LLADAV_EVAL["lladav_eval.yaml<br/>LLaDA-V models"]
    end
    
    EVAL_PY --> TRADO_EVAL
    EVAL_PY --> SDAR_EVAL
    EVAL_PY --> DREAM_EVAL
    EVAL_PY --> LLADA_EVAL
    
    EVAL_V --> LLADAV_EVAL
    
    MULTI_EVAL --> TRADO_EVAL
    MULTI_EVAL --> SDAR_EVAL
```

**Single-node evaluation example:**
```bash
python eval.py config=configs/trado_eval.yaml
```

**Multi-node evaluation example:**
```bash
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_eval.py config=configs/dream_multinode_eval.yaml
else
    exec tail -f /dev/null
fi
```

The evaluation pipeline supports two sampling strategies:
- **Static Sampling:** Unmasks a fixed number of tokens at each denoising step
- **Dynamic Sampling:** Unmasks tokens based on a confidence threshold (faster)

Configure sampling via `remasking_strategy` parameter in the YAML file. See [Generation & Sampling Strategies](#6.2) for details.

**Sources:** [README.md:135-176](), [configs/readme.md:58-75]()

## Running Your First SFT

Supervised fine-tuning uses the `accelerate` launcher with model-specific training scripts and DeepSpeed configurations.

```mermaid
graph TB
    subgraph "SFT Training Scripts"
        SFT_TRADO["train/sft_trado.py<br/>TraDo models<br/>Semi-AR or Trace SFT"]
        SFT_SDAR["train/sft_sdar.py<br/>SDAR models<br/>Semi-AR SFT"]
        SFT_DREAM["train/sft_dream.py<br/>Dream/Diffu-Coder<br/>Semi-AR/Random-Mask/AR"]
        SFT_LLADA["train/sft_llada.py<br/>LLaDA models<br/>Semi-AR/Random-Mask"]
        SFT_MMADA["train/sft_mmada.py<br/>MMaDA models<br/>Semi-AR/Random-Mask"]
    end
    
    subgraph "DeepSpeed Configs"
        DS1["accelerate_configs/<br/>1_node_8_gpus_deepspeed_zero3.yaml"]
        DS4["accelerate_configs/<br/>4_node_8_gpus_deepspeed_zero3.yaml"]
    end
    
    subgraph "SFT Configs"
        CFG_TRADO["configs/sft_trado.yaml"]
        CFG_SDAR["configs/sft_sdar.yaml"]
        CFG_DREAM["configs/sft_dream.yaml"]
    end
    
    SFT_TRADO --> DS1
    SFT_TRADO --> DS4
    SFT_TRADO --> CFG_TRADO
    
    SFT_SDAR --> DS1
    SFT_SDAR --> CFG_SDAR
```

**Single-node SFT example:**
```bash
accelerate launch \
  --num_machines 1 \
  --machine_rank 0 \
  --main_process_ip 127.0.0.1 \
  --main_process_port 8888 \
  --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_trado.py \
  config=configs/sft_trado.yaml
```

**Multi-node SFT example:**
```bash
accelerate launch \
  --num_machines $MLP_WORKER_NUM \
  --machine_rank $MLP_ROLE_INDEX \
  --main_process_ip $MLP_WORKER_0_HOST \
  --main_process_port $MLP_WORKER_0_PORT \
  --config_file accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_dream.py \
  config=configs/sft_dream.yaml
```

The framework supports different SFT methods depending on model architecture:
- **Block diffusion models** (TraDo, SDAR): Semi-AR or Trace fine-tuning
- **Adapted full-attention models** (Dream, Diffu-Coder): Semi-AR, Random-Mask, or AR training
- **Pretrained full-attention models** (LLaDA, MMaDA): Semi-AR or Random-Mask

See [Supervised Fine-tuning (SFT)](#5.1) for method-specific details.

**Sources:** [README.md:218-262](), [configs/readme.md:78-101]()

## Running Your First RL

Reinforcement learning uses the `rl.py` orchestrator (single-node) or `multinode_rl.py` (multi-node), which coordinates the five-stage RL pipeline: sample, execute, reward, and train.

```mermaid
graph TB
    subgraph "RL Orchestrators"
        RL_PY["rl.py<br/>Single-node orchestration<br/>Calls rollout/execute/reward/train"]
        MULTI_RL["multinode_rl.py<br/>Multi-node orchestration<br/>SSH coordination"]
        RL_V["rl_v.py<br/>Multimodal RL orchestration"]
    end
    
    subgraph "RL Pipeline Stages"
        ROLLOUT["*_rl_rollout.py<br/>trado_rl_rollout.py<br/>sdar_rl_rollout.py<br/>dream_rl_rollout.py"]
        EXECUTE["rl_execute.py<br/>Code execution validation"]
        REWARD["rl_reward.py<br/>Math/code reward calculation"]
        TRAIN_POL["train_*_policy.py<br/>train_trado_policy.py<br/>train_sdar_policy.py"]
        TRAIN_VAL["train_*_value.py<br/>(optional)<br/>Value model training"]
    end
    
    subgraph "RL Configurations"
        RL_TRADO["rl_trado.yaml<br/>TraceRL without value"]
        RL_TRADO_VAL["rl_trado_with_value.yaml<br/>TraceRL with value model"]
        RL_SDAR["rl_sdar.yaml<br/>RL for SDAR"]
        RL_DREAM["rl_dream.yaml<br/>RL for Dream"]
    end
    
    RL_PY --> ROLLOUT
    RL_PY --> EXECUTE
    RL_PY --> REWARD
    RL_PY --> TRAIN_POL
    RL_PY --> TRAIN_VAL
    
    RL_PY --> RL_TRADO
    RL_PY --> RL_TRADO_VAL
```

**Single-node RL example:**
```bash
python rl.py config=configs/rl_trado.yaml
```

**Multi-node RL example:**
```bash
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_rl.py config=configs/multinode_rl_trado.yaml
else
    exec tail -f /dev/null
fi
```

The framework supports three RL methods:
- **TraceRL:** Trajectory-aware RL optimizing based on generation trajectory (supports optional value model)
- **Coupled RL:** Adds complementary random masking patterns for each sample
- **Random Masking RL:** PPO-like objective with randomly masked training data

For process reward RLHF with fine-grained step-level signals, use configuration files ending in `_process_reward_rlhf_with_value.yaml`. See [Reinforcement Learning Training](#5.2) for pipeline details.

**Sources:** [README.md:178-216](), [configs/readme.md:34-48](), [configs/readme.md:103-120]()

## Single-Node vs Multi-Node Execution

The framework provides seamless scaling from single-node (8 GPUs) to multi-node (up to 16 nodes, 128 GPUs) execution.

| Aspect | Single-Node | Multi-Node |
|--------|------------|------------|
| **Evaluation** | `eval.py` with local execution | `multinode_eval.py` with SSH coordination |
| **SFT** | `accelerate launch` with `num_machines=1` | `accelerate launch` with `$MLP_WORKER_NUM` |
| **RL** | `rl.py` with subprocess execution | `multinode_rl.py` with distributed sampling |
| **Environment Variables** | Not required | `MLP_ROLE_INDEX`, `MLP_WORKER_X_HOST`, `MLP_WORKER_0_PORT` |
| **DeepSpeed Config** | `1_node_8_gpus_deepspeed_zero3.yaml` | `2/4/8/16_node_8_gpus_deepspeed_zero3.yaml` |
| **Entry Command** | Direct script execution | Conditional execution based on `MLP_ROLE_INDEX` |

**Multi-node execution pattern:**
```bash
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_<task>.py config=configs/<multinode_config>.yaml
else
    exec tail -f /dev/null  # Worker nodes wait
fi
```

The main node (`MLP_ROLE_INDEX=0`) controls orchestration while worker nodes execute distributed tasks. See [Multi-node Training](#5.3) and [Distributed Deployment](#8.2) for setup details.

**Sources:** [README.md:160-176](), [README.md:203-216](), [README.md:249-261]()

## Model-Specific Script Mapping

Each model architecture requires specific training and rollout scripts. The `model_base` parameter in configuration files determines script routing.

```mermaid
graph LR
    subgraph "Configuration model_base Values"
        TRADO_BASE["model_base: trado"]
        SDAR_BASE["model_base: sdar"]
        DREAM_BASE["model_base: dream"]
        LLADA_BASE["model_base: llada"]
        MMADA_BASE["model_base: mmada"]
    end
    
    subgraph "RL Rollout Scripts"
        TRADO_ROLL["trado_rl_rollout.py"]
        SDAR_ROLL["sdar_rl_rollout.py"]
        DREAM_ROLL["dream_rl_rollout.py"]
        LLADA_ROLL["mmada_v_rl_rollout.py"]
    end
    
    subgraph "Training Scripts"
        TRADO_TRAIN["train_trado_policy.py<br/>train_trado_value.py"]
        SDAR_TRAIN["train_sdar_policy.py<br/>train_sdar_value.py"]
        DREAM_TRAIN["rl_dream.py"]
        LLADA_TRAIN["rl_llada.py<br/>rl_mmada.py"]
    end
    
    TRADO_BASE --> TRADO_ROLL
    TRADO_BASE --> TRADO_TRAIN
    
    SDAR_BASE --> SDAR_ROLL
    SDAR_BASE --> SDAR_TRAIN
    
    DREAM_BASE --> DREAM_ROLL
    DREAM_BASE --> DREAM_TRAIN
    
    LLADA_BASE --> LLADA_ROLL
    LLADA_BASE --> LLADA_TRAIN
```

The orchestrator scripts (`rl.py`, `multinode_rl.py`) automatically route to the correct implementation based on the `model_base` configuration field. This abstraction allows uniform execution commands across different model types.

**Sources:** [configs/readme.md:7-48](), [configs/readme.md:78-101]()

## Next Steps

After completing your first evaluation, SFT, or RL run:

1. **Explore Model Architectures** - Learn about the six supported model families in [Model Architectures](#3.1)
2. **Understand Training Methods** - Deep dive into TraceRL, Coupled RL, and SFT strategies in [Training Methods](#3.2)
3. **Optimize Configuration** - Review all available parameters in [Configuration System](#4)
4. **Scale to Multi-Node** - Set up distributed training with [Multi-node Training](#5.3)
5. **Advanced Techniques** - Explore KV-cache, jetengine, and process rewards in [Advanced Topics](#8)

For troubleshooting and tips, refer to the configuration documentation at [configs/readme.md:300-313](). Common issues include:
- Resume training by setting `experiment.start_from_scratch = False` and `experiment.current_epoch`
- For models with large block size, reduce `max_active` (e.g., 16 for block_size=64)
- If inference stagnates, decrease `max_active`
- For unstable RL training, increase `gradient_accumulation_steps`, `num_task_per_step`, and `num_response_per_task`

**Sources:** [configs/readme.md:300-313]()

---

