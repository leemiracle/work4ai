<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/dLLM-RL · page 9 Reference · fetched 2026-12-07 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



This section provides reference material and supplementary information for the dLLM-RL framework. It includes quick-lookup tables, model specifications, script references, and common constants used throughout the codebase. 

For detailed training procedures, see [Training & Fine-tuning](#5). For comprehensive configuration documentation, see [Configuration System](#4). For architecture concepts, see [Architecture & Core Concepts](#3).

---

## Script Entry Points

The framework provides multiple entry point scripts for different operations. The following table lists all primary execution scripts:

| Script | Purpose | Multi-Node Variant | Model Support |
|--------|---------|-------------------|---------------|
| `eval.py` | Single-node evaluation orchestration | `multinode_eval.py` | TraDo, SDAR, Dream, LLaDA, MMaDA |
| `eval_v.py` | Multimodal evaluation orchestration | `multinode_eval_v.py` | LLaDA-V, MMaDA-V |
| `rl.py` | Single-node RL training orchestration | `multinode_rl.py` | TraDo, SDAR, Dream, LLaDA, MMaDA |
| `rl_v.py` | Multimodal RL training orchestration | `multinode_rl_v.py` | LLaDA-V, MMaDA-V |
| `train/sft_trado.py` | TraDo supervised fine-tuning | N/A (use accelerate) | TraDo |
| `train/sft_sdar.py` | SDAR supervised fine-tuning | N/A (use accelerate) | SDAR |
| `train/sft_dream.py` | Dream/Diffu-Coder supervised fine-tuning | N/A (use accelerate) | Dream, Diffu-Coder |
| `train/sft_llada.py` | LLaDA supervised fine-tuning | N/A (use accelerate) | LLaDA |
| `train/sft_mmada.py` | MMaDA supervised fine-tuning | N/A (use accelerate) | MMaDA |
| `train/sft_lladav.py` | LLaDA-V supervised fine-tuning | N/A (use accelerate) | LLaDA-V |
| `train/sft_mmada_v.py` | MMaDA-V supervised fine-tuning | N/A (use accelerate) | MMaDA-V |
| `data/download_data.py` | Dataset acquisition utility | N/A | All |

**Sources:** [README.md:135-261]()

---

## Model-to-Script Routing

The following diagram shows how the `model_base` configuration parameter routes execution to model-specific implementation scripts:

```mermaid
graph TB
    subgraph "Orchestration Layer"
        eval["eval.py / multinode_eval.py"]
        eval_v["eval_v.py / multinode_eval_v.py"]
        rl["rl.py / multinode_rl.py"]
        rl_v["rl_v.py / multinode_rl_v.py"]
    end
    
    subgraph "Configuration"
        config["config.experiment.model_base"]
    end
    
    subgraph "TraDo/SDAR Scripts"
        trado_eval["eval/trado_eval.py"]
        sdar_eval["eval/sdar_eval.py"]
        trado_rollout["train/trado_rl_rollout.py"]
        sdar_rollout["train/sdar_rl_rollout.py"]
        trado_policy["train/train_trado_policy.py"]
        sdar_policy["train/train_sdar_policy.py"]
        trado_value["train/train_trado_value.py"]
        sdar_value["train/train_sdar_value.py"]
    end
    
    subgraph "Dream Scripts"
        dream_eval["eval/dream_eval.py"]
        dream_rollout["train/dream_rl_rollout.py"]
        dream_policy["train/train_dream_policy.py"]
    end
    
    subgraph "LLaDA/MMaDA Scripts"
        llada_eval["eval/llada_eval.py"]
        mmada_eval["eval/mmada_eval.py"]
        llada_rollout["train/llada_rl_rollout.py"]
        mmada_rollout["train/mmada_rl_rollout.py"]
        llada_policy["train/train_llada_policy.py"]
        mmada_policy["train/train_mmada_policy.py"]
    end
    
    subgraph "Multimodal Scripts"
        lladav_rollout["train/lladav_rl_rollout.py"]
        mmadav_rollout["train/mmada_v_rl_rollout.py"]
        lladav_policy["train/train_lladav_policy.py"]
        mmadav_policy["train/train_mmada_v_policy.py"]
    end
    
    config -->|"'trado'"| trado_eval
    config -->|"'trado'"| trado_rollout
    config -->|"'trado'"| trado_policy
    config -->|"'trado'"| trado_value
    
    config -->|"'sdar'"| sdar_eval
    config -->|"'sdar'"| sdar_rollout
    config -->|"'sdar'"| sdar_policy
    config -->|"'sdar'"| sdar_value
    
    config -->|"'dream'"| dream_eval
    config -->|"'dream'"| dream_rollout
    config -->|"'dream'"| dream_policy
    
    config -->|"'llada'"| llada_eval
    config -->|"'llada'"| llada_rollout
    config -->|"'llada'"| llada_policy
    
    config -->|"'mmada'"| mmada_eval
    config -->|"'mmada'"| mmada_rollout
    config -->|"'mmada'"| mmada_policy
    
    config -->|"'lladav'"| lladav_rollout
    config -->|"'lladav'"| lladav_policy
    
    config -->|"'mmada_v'"| mmadav_rollout
    config -->|"'mmada_v'"| mmadav_policy
    
    eval --> config
    rl --> config
    eval_v --> config
    rl_v --> config
```

**Sources:** [README.md:135-261]()

---

## Core Generation Function Reference

The `block_diffusion_generate` function is the central generation primitive used across all model architectures. This function is invoked by all evaluation and rollout scripts.

### Function Signature

```python
block_diffusion_generate(
    model,
    prompt,
    mask_id,
    gen_length,
    block_length,
    denoising_steps,
    temperature,
    top_k,
    top_p,
    remasking_strategy,
    confidence_threshold
)
```

### Key Parameters

| Parameter | Type | Description | Common Values |
|-----------|------|-------------|---------------|
| `mask_id` | int | Token ID for mask token | `151669` (TraDo/SDAR), `151643` (others) |
| `gen_length` | int | Maximum tokens to generate | `200-2048` |
| `block_length` | int | Tokens per denoising block | `4` (TraDo/SDAR), `32` (LLaDA/MMaDA) |
| `denoising_steps` | int | Iterations per block | `4` (TraDo/SDAR), `512-1600` (others) |
| `temperature` | float | Sampling temperature | `0.1-1.0` |
| `top_k` | int | Top-k sampling (0=disabled) | `0`, `50` |
| `top_p` | float | Nucleus sampling | `0.9-1.0` |
| `remasking_strategy` | str | Token remasking method | `"low_confidence_static"`, `"low_confidence_dynamic"` |
| `confidence_threshold` | float | Threshold for dynamic remasking | `0.9`, `0.95` |

**Sources:** [README.md:83-92]()

---

## Special Token Identifiers

Different models use different special token IDs. The following table provides a reference:

| Token Type | TraDo/SDAR | Dream/Diffu-Coder | LLaDA/MMaDA | Purpose |
|------------|------------|-------------------|-------------|---------|
| Mask Token | `151669` | `151643` | `151643` | Represents masked positions |
| EOS Token | `151643` | `151643` | `151643` | End of sequence |
| PAD Token | `151643` | `151643` | `151643` | Padding |
| BOS Token | `151644` | `151644` | `151644` | Beginning of sequence |

These identifiers are referenced throughout the codebase in generation, training, and evaluation scripts.

**Sources:** [README.md:86]()

---

## Dataset Reference

### Evaluation Datasets

| Dataset | Download Command | Purpose | Size |
|---------|-----------------|---------|------|
| MATH500 | `python download_data.py --dataset MATH500` | Math evaluation | 500 problems |
| GSM8K | `python download_data.py --dataset GSM8K` | Grade school math | 1,319 problems |
| LiveCodeBench | `python download_data.py --dataset LiveCodeBench` | Coding evaluation | Varies |
| AIME2024 | `python download_data.py --dataset AIME2024` | Advanced math | 30 problems |

### Training Datasets

| Dataset | Download Command | Purpose | Format |
|---------|-----------------|---------|--------|
| MATH_train | `python download_data.py --dataset MATH_train` | RL training (math) | JSONL |
| PrimeIntellect | `python download_data.py --dataset PrimeIntellect` | RL training (code) | JSONL |
| demon_openr1math | `python download_data.py --dataset demon_openr1math` | SFT training | JSONL |

### Dataset Structure

All datasets follow a standard JSONL format with the following keys:

```json
{
  "problem": "string (input prompt)",
  "solution": "string (expected output)",
  "answer": "string (final answer)",
  "is_code_task": "boolean (for code tasks)"
}
```

**Sources:** [README.md:124-131]()

---

## Configuration File Organization

The following diagram maps configuration categories to their corresponding YAML files:

```mermaid
graph TB
    subgraph "Configuration Directory"
        configs["configs/"]
    end
    
    subgraph "Evaluation Configs"
        trado_eval["trado_eval.yaml"]
        sdar_eval["sdar_eval.yaml"]
        dream_eval["dream_eval.yaml"]
        llada_eval["llada_eval.yaml"]
        lladav_eval["lladav_eval.yaml"]
        mmada_v_eval["mmada_v_eval.yaml"]
        multinode_variants["*_multinode_eval.yaml"]
    end
    
    subgraph "RL Configs"
        rl_trado["rl_trado.yaml"]
        rl_sdar["rl_sdar.yaml"]
        rl_dream["rl_dream.yaml"]
        rl_llada["rl_llada.yaml"]
        rl_mmada["rl_mmada.yaml"]
        rl_lladav["rl_lladav.yaml"]
        rl_mmada_v["rl_mmada_v.yaml"]
        multinode_rl["multinode_rl_*.yaml"]
    end
    
    subgraph "SFT Configs"
        sft_trado["sft_trado.yaml"]
        sft_sdar["sft_sdar.yaml"]
        sft_dream["sft_dream.yaml"]
        sft_llada["sft_llada.yaml"]
        sft_mmada["sft_mmada.yaml"]
        sft_lladav["sft_lladav.yaml"]
        sft_mmada_v["sft_mmada_v.yaml"]
    end
    
    subgraph "Process Reward Configs"
        pr_configs["*_process_reward_rlhf_with_value.yaml"]
    end
    
    subgraph "DeepSpeed Configs"
        ds_configs["accelerate_configs/"]
        ds_1node["1_node_8_gpus_deepspeed_zero*.yaml"]
        ds_2node["2_node_8_gpus_deepspeed_zero*.yaml"]
        ds_4node["4_node_8_gpus_deepspeed_zero*.yaml"]
        ds_8node["8_node_8_gpus_deepspeed_zero*.yaml"]
        ds_16node["16_node_8_gpus_deepspeed_zero*.yaml"]
    end
    
    configs --> trado_eval
    configs --> sdar_eval
    configs --> dream_eval
    configs --> llada_eval
    configs --> lladav_eval
    configs --> mmada_v_eval
    configs --> multinode_variants
    
    configs --> rl_trado
    configs --> rl_sdar
    configs --> rl_dream
    configs --> rl_llada
    configs --> rl_mmada
    configs --> rl_lladav
    configs --> rl_mmada_v
    configs --> multinode_rl
    
    configs --> sft_trado
    configs --> sft_sdar
    configs --> sft_dream
    configs --> sft_llada
    configs --> sft_mmada
    configs --> sft_lladav
    configs --> sft_mmada_v
    
    configs --> pr_configs
    
    ds_configs --> ds_1node
    ds_configs --> ds_2node
    ds_configs --> ds_4node
    ds_configs --> ds_8node
    ds_configs --> ds_16node
```

**Sources:** [README.md:137-261]()

---

## Command Invocation Patterns

### Single-Node Evaluation

```bash
python eval.py config=configs/{model}_eval.yaml
python eval_v.py config=configs/{model}v_eval.yaml  # for multimodal
```

### Multi-Node Evaluation

```bash
# On main node (MLP_ROLE_INDEX=0):
python multinode_eval.py config=configs/{model}_multinode_eval.yaml

# Or as job entry command:
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then
    python multinode_eval.py config=configs/{model}_multinode_eval.yaml
else
    exec tail -f /dev/null
fi
```

### Single-Node RL Training

```bash
python rl.py config=configs/rl_{model}.yaml
python rl_v.py config=configs/rl_{model}v.yaml  # for multimodal
```

### Multi-Node RL Training

```bash
# As job entry command:
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then
    python multinode_rl.py config=configs/multinode_rl_{model}.yaml
else
    exec tail -f /dev/null
fi
```

### SFT Training (Single-Node)

```bash
accelerate launch \
  --num_machines 1 \
  --machine_rank 0 \
  --main_process_ip 127.0.0.1 \
  --main_process_port 8888 \
  --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_{model}.py \
  config=configs/sft_{model}.yaml
```

### SFT Training (Multi-Node)

```bash
accelerate launch \
  --num_machines $MLP_WORKER_NUM \
  --machine_rank $MLP_ROLE_INDEX \
  --main_process_ip $MLP_WORKER_0_HOST \
  --main_process_port $MLP_WORKER_0_PORT \
  --config_file accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_{model}.py \
  config=configs/sft_{model}.yaml
```

**Sources:** [README.md:135-261]()

---

## Environment Variables Reference

The following environment variables control multi-node execution:

| Variable | Description | Example Value | Required For |
|----------|-------------|---------------|--------------|
| `MLP_ROLE_INDEX` | Node rank (0=main, 1+=workers) | `0`, `1`, `2`, ... | Multi-node |
| `MLP_WORKER_NUM` | Total number of nodes | `2`, `4`, `8`, `16` | Multi-node |
| `MLP_WORKER_0_HOST` | Main node hostname/IP | `node1.cluster.local` | Multi-node |
| `MLP_WORKER_0_PORT` | Main node port | `8888` | Multi-node |
| `MLP_WORKER_1_HOST` | Worker 1 hostname/IP | `node2.cluster.local` | Multi-node |
| `MLP_WORKER_N_HOST` | Worker N hostname/IP | `nodeN.cluster.local` | Multi-node |
| `HTTP_PROXY` | HTTP proxy for downloads | `http://proxy:8080` | Optional |
| `HF_HOME` | Hugging Face cache directory | `/path/to/cache` | Optional |

These variables are set up via the `make_init_bash` function in multi-node orchestration scripts.

**Sources:** [README.md:162-175](), [README.md:204-216](), [README.md:249-261]()

---

## Model Architecture Comparison

The following table summarizes key architectural differences between supported models:

| Model | Attention | Block Size | Mask ID | Training Methods | Value Model |
|-------|-----------|-----------|---------|------------------|-------------|
| TraDo | Block | 4 | 151669 | Semi-AR, Trace, TraceRL | ✓ |
| SDAR | Block | 4 | 151669 | Semi-AR, TraceRL | ✓ |
| Dream | Full (adapted) | 32 | 151643 | Semi-AR, Random-Mask, AR, Coupled RL | ✗ |
| Diffu-Coder | Full (adapted) | 32 | 151643 | Semi-AR, Random-Mask, AR, Coupled RL | ✗ |
| LLaDA | Full (pretrained) | 32 | 151643 | Semi-AR, Random-Mask, Random-Mask RL | ✗ |
| MMaDA | Full (pretrained) | 32 | 151643 | Semi-AR, Random-Mask, Random-Mask RL | ✗ |
| LLaDA-V | Full (pretrained) | 32 | 151643 | Semi-AR, Random-Mask, Random-Mask RL | ✗ |
| MMaDA-V | Full (pretrained) | 32 | 151643 | Semi-AR, Random-Mask, Random-Mask RL | ✗ |

**Sources:** [README.md:40-44](), [README.md:240-246]()

---

## RL Pipeline Component Scripts

The RL training pipeline consists of multiple specialized scripts executed in sequence:

### Rollout Scripts (Sample Phase)

| Script | Model | Purpose |
|--------|-------|---------|
| `train/trado_rl_rollout.py` | TraDo | Generate responses for RL training |
| `train/sdar_rl_rollout.py` | SDAR | Generate responses for RL training |
| `train/dream_rl_rollout.py` | Dream/Diffu-Coder | Generate responses for RL training |
| `train/llada_rl_rollout.py` | LLaDA | Generate responses for RL training |
| `train/mmada_rl_rollout.py` | MMaDA | Generate responses for RL training |
| `train/lladav_rl_rollout.py` | LLaDA-V | Generate multimodal responses |
| `train/mmada_v_rl_rollout.py` | MMaDA-V | Generate multimodal responses |

### Reward Scripts

| Script | Purpose |
|--------|---------|
| `train/rl_execute.py` | Execute code and validate outputs |
| `train/rl_reward.py` | Calculate outcome rewards (math/code) |
| `train/rl_vprocess_divide_data.py` | Divide data for process rewards |
| `train/vlm_process_reward.py` | VLM-based process reward model |
| `train/rl_vprocess_reward.py` | Calculate fine-grained process rewards |

### Training Scripts (Policy)

| Script | Model | Purpose |
|--------|-------|---------|
| `train/train_trado_policy.py` | TraDo | Update policy with TraceRL |
| `train/train_sdar_policy.py` | SDAR | Update policy with TraceRL |
| `train/train_dream_policy.py` | Dream | Update policy with Coupled RL |
| `train/train_llada_policy.py` | LLaDA | Update policy with Random-Mask RL |
| `train/train_mmada_policy.py` | MMaDA | Update policy with Random-Mask RL |
| `train/train_lladav_policy.py` | LLaDA-V | Update multimodal policy |
| `train/train_mmada_v_policy.py` | MMaDA-V | Update multimodal policy |

### Training Scripts (Value)

| Script | Model | Purpose |
|--------|-------|---------|
| `train/train_trado_value.py` | TraDo | Train diffusion value model |
| `train/train_sdar_value.py` | SDAR | Train diffusion value model |

**Sources:** [README.md:178-216]()

---

## Utility Modules

Key utility modules used across the framework:

| Module | Purpose | Key Functions/Classes |
|--------|---------|----------------------|
| `generate.py` | Core generation logic | `block_diffusion_generate` |
| `train/math_utils_v.py` | Math evaluation utilities | `is_equal`, `is_latex_equal` |
| `train/rl_aggregate_data_v.py` | Multi-node data aggregation | Merge and cleanup functions |
| `data/download_data.py` | Dataset acquisition | Download and structure datasets |
| `preprocess_sft.ipynb` | SFT data preprocessing | Transform raw data to training format |

**Sources:** [README.md:66-97](), [README.md:124-133]()

---

## Directory Structure

```
dLLM-RL/
├── configs/                    # YAML configuration files
│   ├── readme.md              # Configuration documentation
│   ├── *_eval.yaml            # Evaluation configs
│   ├── *_multinode_eval.yaml  # Multi-node eval configs
│   ├── rl_*.yaml              # RL training configs
│   ├── multinode_rl_*.yaml    # Multi-node RL configs
│   └── sft_*.yaml             # SFT configs
├── accelerate_configs/         # DeepSpeed configurations
│   ├── 1_node_8_gpus_*.yaml   # Single-node setups
│   ├── 2_node_8_gpus_*.yaml   # 2-node setups
│   ├── 4_node_8_gpus_*.yaml   # 4-node setups
│   ├── 8_node_8_gpus_*.yaml   # 8-node setups
│   └── 16_node_8_gpus_*.yaml  # 16-node setups
├── train/                      # Training and RL scripts
│   ├── sft_*.py               # SFT training scripts
│   ├── *_rl_rollout.py        # RL rollout scripts
│   ├── train_*_policy.py      # Policy training scripts
│   ├── train_*_value.py       # Value training scripts
│   ├── rl_execute.py          # Code execution
│   ├── rl_reward.py           # Reward calculation
│   └── math_utils_v.py        # Math utilities
├── eval/                       # Evaluation scripts
│   ├── trado_eval.py          # TraDo evaluation
│   ├── sdar_eval.py           # SDAR evaluation
│   ├── dream_eval.py          # Dream evaluation
│   ├── llada_eval.py          # LLaDA evaluation
│   └── mmada_eval.py          # MMaDA evaluation
├── data/                       # Data management
│   └── download_data.py       # Dataset acquisition
├── sample/                     # Trace visualization
│   ├── trace.viewer.html      # Trajectory viewer
│   └── get_trace_viewer.py    # Generate traces
├── eval.py                     # Single-node eval orchestration
├── multinode_eval.py           # Multi-node eval orchestration
├── eval_v.py                   # Multimodal eval orchestration
├── multinode_eval_v.py         # Multi-node multimodal eval
├── rl.py                       # Single-node RL orchestration
├── multinode_rl.py             # Multi-node RL orchestration
├── rl_v.py                     # Multimodal RL orchestration
├── multinode_rl_v.py           # Multi-node multimodal RL
├── generate.py                 # Core generation function
└── README.md                   # Main documentation
```

**Sources:** [README.md:1-294]()

---

## Common Hyperparameter Ranges

The following table provides typical hyperparameter ranges used across the framework:

| Parameter | Range | Default | Purpose |
|-----------|-------|---------|---------|
| Learning Rate (Policy) | 1e-6 to 5e-6 | 3e-6 | Policy gradient step size |
| Learning Rate (Value) | 1e-5 to 1e-4 | 5e-5 | Value function step size |
| Batch Size | 32 to 256 | 128 | Effective batch size (per device × accum) |
| Gradient Accumulation | 8 to 128 | 32 (1 node) | Steps before optimizer update |
| Num Epochs | 1 to 5 | 1 | Training epochs per RL iteration |
| GAE Lambda | 0.9 to 0.99 | 0.95 | Generalized advantage estimation |
| Clip Range | 0.1 to 0.3 | 0.2 | PPO clipping parameter |
| Value Loss Coeff | 0.5 to 1.5 | 1.0 | Value loss weight |
| KL Target | 0.1 to 0.5 | 0.3 | Target KL divergence |
| Denoising Steps | 4 to 1600 | Model-dependent | Diffusion iterations |
| Temperature | 0.1 to 1.0 | 1.0 | Sampling temperature |
| Confidence Threshold | 0.85 to 0.95 | 0.9 | Dynamic remasking cutoff |

These ranges are derived from configuration files and represent proven values across different model architectures and tasks.

**Sources:** [README.md:83-92]()

---

