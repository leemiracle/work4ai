<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 6 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/nemotron-3-ultra.md](docs/guides/nemotron-3-ultra.md)
- [examples/configs/distillation_math.yaml](examples/configs/distillation_math.yaml)
- [examples/configs/distillation_math_megatron.yaml](examples/configs/distillation_math_megatron.yaml)
- [examples/configs/dpo.yaml](examples/configs/dpo.yaml)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [examples/configs/grpo_math_1B_megatron.yaml](examples/configs/grpo_math_1B_megatron.yaml)
- [examples/configs/rm.yaml](examples/configs/rm.yaml)
- [examples/configs/sft.yaml](examples/configs/sft.yaml)
- [examples/configs/sft_openmathinstruct2_megatron.yaml](examples/configs/sft_openmathinstruct2_megatron.yaml)
- [examples/configs/vlm_grpo_3B.yaml](examples/configs/vlm_grpo_3B.yaml)
- [examples/configs/vlm_grpo_3B_megatron.yaml](examples/configs/vlm_grpo_3B_megatron.yaml)
- [examples/nemo_gym/nemotron-3-ultra/ifbench_teacher.yaml](examples/nemo_gym/nemotron-3-ultra/ifbench_teacher.yaml)
- [examples/nemo_gym/nemotron-3-ultra/mopd.yaml](examples/nemo_gym/nemotron-3-ultra/mopd.yaml)
- [examples/nemo_gym/nemotron-3-ultra/reasoning_teacher.yaml](examples/nemo_gym/nemotron-3-ultra/reasoning_teacher.yaml)
- [examples/nemo_gym/nemotron-3-ultra/rlhf_teacher.yaml](examples/nemo_gym/nemotron-3-ultra/rlhf_teacher.yaml)
- [examples/nemo_gym/nemotron-3-ultra/student_rlvr1.yaml](examples/nemo_gym/nemotron-3-ultra/student_rlvr1.yaml)
- [examples/nemo_gym/nemotron-3-ultra/student_rlvr2.yaml](examples/nemo_gym/nemotron-3-ultra/student_rlvr2.yaml)
- [examples/nemo_gym/nemotron-3-ultra/swe_teacher.yaml](examples/nemo_gym/nemotron-3-ultra/swe_teacher.yaml)
- [examples/nemo_gym/nemotron-3-ultra/ultra_launch.sh](examples/nemo_gym/nemotron-3-ultra/ultra_launch.sh)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/utils/config.py](nemo_rl/utils/config.py)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)

</details>



## Purpose and Scope

The Configuration System in NeMo RL provides a YAML-based, type-safe interface for defining all aspects of training runs. This page documents the configuration architecture, schema definitions, and how configurations are loaded and validated. For information about specific algorithm parameters, see their respective pages: [GRPO (Group Relative Policy Optimization)](#4.1), [SFT (Supervised Fine-Tuning)](#4.3), [DPO (Direct Preference Optimization)](#4.4), [Reward Model Training](#4.5), and [Distillation](#4.6). For backend-specific settings, see [Training Backends](#3.5) and [Generation Backends](#3.6).

## Configuration Architecture

### High-Level Structure

```mermaid
graph TB
    subgraph "User Interface"
        YAML["YAML Configuration Files<br/>examples/configs/*.yaml"]
    end
    
    subgraph "OmegaConf Layer"
        OMEGA["OmegaConf DictConfig<br/>Variable Resolution"]
        INHERIT["defaults Inheritance"]
        INTERP["Variable Interpolation<br/>${...} syntax"]
    end
    
    subgraph "Schema Layer"
        MASTER["MasterConfig TypedDict<br/>e.g. GRPOMasterConfig"]
        POLICY["PolicyConfig TypedDict<br/>nemo_rl.models.policy"]
        LOSS["Loss Function Config<br/>nemo_rl.algorithms.loss"]
        DATA["DataConfig TypedDict<br/>nemo_rl.data"]
        ALGO["Algorithm-Specific Config<br/>GRPOConfig, SFTConfig, etc."]
    end
    
    subgraph "Validation Layer"
        PYD["Pydantic TypeAdapter<br/>test_config_validation.py:58"]
        VAL["validate_config_section<br/>test_config_validation.py:45"]
    end
    
    subgraph "Runtime"
        LOAD["load_config_with_inheritance<br/>nemo_rl.utils.config:34"]
        RESOLVE["register_omegaconf_resolvers<br/>nemo_rl.utils.config:42"]
    end
    
    YAML --> OMEGA
    OMEGA --> INHERIT
    OMEGA --> INTERP
    INHERIT --> MASTER
    INTERP --> MASTER
    MASTER --> POLICY
    MASTER --> LOSS
    MASTER --> DATA
    MASTER --> ALGO
    MASTER --> VAL
    VAL --> PYD
    OMEGA --> LOAD
    LOAD --> RESOLVE
    
    style MASTER fill:#f9f9f9
```

**Sources:** [examples/configs/grpo_math_1B.yaml:1-115](), [tests/unit/algorithms/test_grpo.py:33-36](), [nemo_rl/utils/config.py:34-42]()

### MasterConfig Schema

The top-level configuration schema for each algorithm is defined using `TypedDict`. Each entrypoint (e.g., GRPO, SFT) uses a specific `MasterConfig` to ensure all required blocks are present.

```mermaid
graph LR
    subgraph "MasterConfig Entity Mapping"
        MC["MasterConfig (TypedDict)"]
        
        MC --> PC["policy: PolicyConfig"]
        MC --> LC["loss_fn: Algorithm Loss Config"]
        MC --> EC["env: dict[str, Any]"]
        MC --> DC["data: DataConfig"]
        MC --> AC["Algorithm Block<br/>(grpo, sft, dpo, rm, distillation)"]
        MC --> LOG["logger: LoggerConfig"]
        MC --> CC["cluster: ClusterConfig"]
        MC --> CHK["checkpointing: CheckpointingConfig"]
    end
    
    PC --> DTCFG["dtensor_cfg: DTensorConfig"]
    PC --> MCFG["megatron_cfg: MegatronConfig"]
    PC --> GENCFG["generation: GenerationConfig"]
    PC --> OPTCFG["optimizer: OptimizerConfig"]
    
    AC --> GRPOC["GRPOConfig"]
    AC --> SFTC["SFTConfig"]
    AC --> RMOC["RMConfig"]
    
    style MC fill:#f9f9f9
```

**Sources:** [tests/unit/algorithms/test_grpo.py:33-36](), [examples/configs/grpo_math_1B.yaml:2-115]()

## Core Configuration Sections

### Algorithm Configuration

Each algorithm defines its own configuration TypedDict with algorithm-specific parameters. For details, see [Algorithm Configuration](#6.3).

| Algorithm | Key Parameters | File Reference |
|-----------|----------------|----------------|
| GRPO | `num_prompts_per_step`, `num_generations_per_prompt`, `adv_estimator` | [examples/configs/grpo_math_1B.yaml:2-47]() |
| SFT | `max_num_epochs`, `max_num_steps`, `val_period` | [examples/configs/sft.yaml:2-15]() |
| DPO | `reference_policy_kl_penalty`, `preference_loss_weight`, `sft_loss_weight` | [examples/configs/dpo.yaml:2-21]() |
| Distillation | `topk_logits_k`, `num_prompts_per_step`, `kl_type` | [examples/configs/distillation_math.yaml:2-20]() |
| RM | `max_num_epochs`, `val_period`, `reward_model_type` | [examples/configs/rm.yaml:2-14]() |

**Sources:** [examples/configs/grpo_math_1B.yaml:2-47](), [examples/configs/sft.yaml:2-15](), [examples/configs/dpo.yaml:2-21](), [examples/configs/distillation_math.yaml:2-20](), [examples/configs/rm.yaml:2-14]()

### Policy Configuration

The `policy` section is central to NeMo RL, controlling model architecture and backend selection. For details, see [Policy Configuration](#6.2).

```mermaid
graph TB
    subgraph "Policy Entity Configuration"
        PC["policy block"]
        
        PC --> MODEL["model_name: str"]
        PC --> PREC["precision: str (e.g. bfloat16)"]
        PC --> BATCH["train_global_batch_size: int<br/>train_micro_batch_size: int"]
        PC --> BACKEND["Backend Selection"]
        PC --> OPT["optimizer: TypedDict"]
        
        BACKEND --> DT["dtensor_cfg: enabled=true"]
        BACKEND --> MG["megatron_cfg: enabled=true"]
    end
    
    style PC fill:#f9f9f9
```

**Sources:** [examples/configs/grpo_math_1B.yaml:125-144](), [examples/configs/sft.yaml:32-42]()

### Backend Configuration Schemas

#### DTensor Configuration
The `dtensor_cfg` enables the FSDP2-based backend. It includes settings for parallelism and LoRA.

```yaml
dtensor_cfg:
  _v2: true
  enabled: true
  tensor_parallel_size: 1
  context_parallel_size: 1
  lora_cfg:
    enabled: false
    dim: 8
```
**Sources:** [examples/configs/grpo_math_1B.yaml:146-167](), [examples/configs/sft.yaml:46-78]()

#### Megatron Configuration
The `megatron_cfg` handles large-scale 6D parallelism and advanced memory optimizations like activation checkpointing granularity.

```yaml
megatron_cfg:
  enabled: true
  tensor_model_parallel_size: 1
  pipeline_model_parallel_size: 1
  recompute_granularity: "full"
  optimizer:
    use_distributed_optimizer: true
```
**Sources:** [examples/configs/grpo_math_1B_megatron.yaml:87-154](), [examples/configs/sft.yaml:109-151]()

### Generation Configuration

Generation settings control the rollout phase. For details, see [Generation Backends](#3.6).

```yaml
generation:
  backend: "vllm"
  max_new_tokens: 512
  vllm_cfg:
    gpu_memory_utilization: 0.6
    tensor_parallel_size: 1
  colocated:
    enabled: true
```
**Sources:** [examples/configs/grpo_math_1B_megatron.yaml:175-185](), [examples/configs/distillation_math.yaml:33-34]()

## Variable Interpolation and Resolution

NeMo RL uses OmegaConf for dynamic resolution:

- **Global References**: `${policy.model_name}` [examples/configs/grpo_math_1B.yaml:127]().
- **Relative References**: `${..max_total_sequence_length}` [examples/configs/distillation_math.yaml:60]().
- **Custom Resolvers**: `${mul: ...}` for arithmetic in batch size calculations [examples/configs/sft.yaml:82]().

## Configuration Inheritance

The `defaults` key allows child configurations to override specific keys while inheriting the rest from a parent. This is used extensively to switch between DTensor and Megatron backends.

```yaml
# grpo_math_1B_megatron.yaml
defaults: "grpo_math_1B.yaml"
policy:
  dtensor_cfg:
    enabled: false
  megatron_cfg:
    enabled: true
```
**Sources:** [examples/configs/grpo_math_1B_megatron.yaml:1-57](), [examples/configs/vlm_grpo_3B_megatron.yaml:1-9]()

## Loading and Validation

The system enforces strict validation via Pydantic and unit tests:
- **Type Safety**: `test_config_validation.py` uses `TypeAdapter` to validate YAML against `MasterConfig` TypedDicts [tests/unit/algorithms/test_grpo.py:33-36]().
- **Accuracy Checks**: Validates that configurations do not use problematic TP sizes without explicit overrides [tests/unit/algorithms/test_grpo.py:33-36]().
- **Minimization**: A pre-commit hook ensures configurations are minimized relative to their parents [ .pre-commit-config.yaml:69-80]().

## Training Recipes and Test Suites

Configurations in `examples/configs/` serve as the source of truth for training recipes. These YAML files are directly associated with shell scripts in `tests/test_suites/` that launch the training jobs. For details, see [Training Recipes and Test Suites](#6.4).

**Sources:** [examples/configs/grpo_math_1B.yaml:1-115](), [examples/configs/sft.yaml:1-15](), [examples/configs/dpo.yaml:1-21](), [examples/configs/rm.yaml:1-15](), [examples/configs/distillation_math.yaml:1-15]()

---

