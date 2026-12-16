<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/dLLM-RL · page 5 Training & Fine-tuning · fetched 2026-12-07 -->

# Training & Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [eval.py](eval.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_rl.py](multinode_rl.py)
- [rl.py](rl.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the training and fine-tuning infrastructure in the dLLM-RL framework. It covers the orchestration mechanisms, configuration-driven workflows, and model-specific routing that enable three training paradigms: Supervised Fine-Tuning (SFT), Reinforcement Learning (RL), and Reinforcement Learning with Human Feedback (RLHF) using process rewards.

For detailed information on:
- Specific SFT training procedures and methods, see [Supervised Fine-tuning (SFT)](#5.1)
- RL pipeline phases and reward calculation, see [Reinforcement Learning Training](#5.2)
- Multi-node distributed training setup, see [Multi-node Training](#5.3)
- Actor-critic training with value models, see [Policy & Value Model Training](#5.4)
- Fine-grained RLHF with step-level rewards, see [Process Reward RLHF](#5.5)

## Training Paradigms

The framework supports three primary training paradigms, each designed for specific optimization objectives:

| Paradigm | Methods | Use Case | Value Model Support |
|----------|---------|----------|---------------------|
| **Supervised Fine-Tuning** | Semi-AR, Trace, Random-Masking | Initial instruction tuning from pretrained models | No |
| **Reinforcement Learning** | TraceRL, Coupled RL, Random Masking RL | Outcome-based optimization for math/code tasks | Optional (TraceRL) |
| **Process Reward RLHF** | Fine-grained TraceRL with step-level rewards | Fine-grained supervision with credit assignment | Required |

**Sources:** [README.md:38-45](), [README.md:48-58](), [README.md:102]()

### Training Method Characteristics

**SFT Methods:**
- **Semi-Autoregressive**: Block-by-block training with partial masking, efficient for block attention models
- **Trace**: Training on specific generation trajectories (requires pre-computed traces)
- **Random-Masking**: Random token masking for full-attention models

**RL Methods:**
- **TraceRL**: Trajectory-aware optimization that trains the policy based on how sequences are generated, with optional diffusion-based value model for variance reduction
- **Coupled RL**: Augments each random masking setting with its complement for additional training samples
- **Random Masking RL**: PPO-like objective with randomly masked sampled data

**Sources:** [README.md:194-201](), [README.md:239-246]()

## Configuration-Driven Workflow

All training operations are driven by YAML configuration files located in the `configs/` directory. The configuration system controls:

- Model selection and routing (`model.model_base`)
- Training hyperparameters (`training.*`, `optimizer.*`, `scheduler.*`)
- Dataset and task specification (`dataset.*`)
- Execution parameters (`experiment.*`, `rollout.*`)
- Optional components (value models, process reward models)

The configuration is loaded and merged with CLI arguments using OmegaConf:

```python
# Pattern used in rl.py and multinode_rl.py
cli_conf = OmegaConf.from_cli()
yaml_conf = OmegaConf.load(cli_conf.config)
conf = OmegaConf.merge(yaml_conf, cli_conf)
```

**Sources:** [rl.py:6-11](), [multinode_rl.py:22-25]()

## Training Orchestration Architecture

### Single-Node Orchestration

**Diagram: Single-Node Training Orchestration (rl.py)**

```mermaid
graph TB
    subgraph "rl.py Main Loop"
        START["config = get_config()<br/>while i <= total_step"]
        CHECK_VALUE{"have_value_model?<br/>OmegaConf.select<br/>value_base_model"}
        CHECK_PROCESS{"is_process_reward?<br/>OmegaConf.select<br/>process_reward_model"}
        CHECK_CODE{"is_code_task?<br/>dataset.data_type == 'code'"}
    end
    
    subgraph "Training Phase Functions"
        SAMPLE["sample(i, 'train')<br/>Calls model-specific<br/>*_rl_rollout.py"]
        EXECUTE["execute(i, 'train')<br/>rl_execute.py<br/>Code validation"]
        REWARD["reward(i, 'train', is_code_task)<br/>rl_reward.py or<br/>rl_code_reward.py"]
        PROC_REWARD["process_reward(i)<br/>rl_process_divide_data.py<br/>llm_process_reward.py<br/>rl_process_reward.py"]
        TRAIN_VALUE["train(i, target='value')<br/>train_*_value.py"]
        TRAIN_POLICY["train(i, target='policy')<br/>train_*_policy.py"]
        TRAIN_NORMAL["train(i, target=None)<br/>rl_*.py"]
    end
    
    subgraph "Model Routing in Functions"
        MODEL_ROUTE{"model_base parameter"}
        DREAM_SCRIPTS["dream:<br/>dream_rl_rollout.py<br/>rl_dream.py"]
        LLADA_SCRIPTS["llada/mmada:<br/>llada_rl_rollout.py<br/>rl_llada.py/rl_mmada.py"]
        SDAR_SCRIPTS["sdar:<br/>sdar_rl_rollout.py<br/>train_sdar_policy/value.py"]
        TRADO_SCRIPTS["trado:<br/>trado_rl_rollout.py<br/>train_trado_policy/value.py"]
    end
    
    subgraph "Accelerate Launch"
        ACCEL["accelerate launch<br/>--num_machines 1<br/>--config_file deepspeed_file.yaml<br/>train/script.py"]
    end
    
    START --> SAMPLE
    SAMPLE --> CHECK_CODE
    CHECK_CODE -->|"Yes"| EXECUTE
    CHECK_CODE -->|"No"| CHECK_PROCESS
    EXECUTE --> CHECK_PROCESS
    CHECK_PROCESS -->|"Yes"| PROC_REWARD
    CHECK_PROCESS -->|"No"| REWARD
    PROC_REWARD --> CHECK_VALUE
    REWARD --> CHECK_VALUE
    CHECK_VALUE -->|"Yes"| TRAIN_VALUE
    CHECK_VALUE -->|"No"| TRAIN_NORMAL
    TRAIN_VALUE --> TRAIN_POLICY
    TRAIN_POLICY --> START
    TRAIN_NORMAL --> START
    
    SAMPLE --> MODEL_ROUTE
    TRAIN_VALUE --> MODEL_ROUTE
    TRAIN_POLICY --> MODEL_ROUTE
    TRAIN_NORMAL --> MODEL_ROUTE
    MODEL_ROUTE --> DREAM_SCRIPTS
    MODEL_ROUTE --> LLADA_SCRIPTS
    MODEL_ROUTE --> SDAR_SCRIPTS
    MODEL_ROUTE --> TRADO_SCRIPTS
    
    TRAIN_VALUE --> ACCEL
    TRAIN_POLICY --> ACCEL
    TRAIN_NORMAL --> ACCEL
```

**Sources:** [rl.py:51-148](), [rl.py:160-211]()

### Multi-Node Orchestration

**Diagram: Multi-Node Training Orchestration (multinode_rl.py)**

```mermaid
graph TB
    subgraph "Initialization"
        GET_HOSTS["worker_hosts = [<br/>MLP_WORKER_0_HOST,<br/>MLP_WORKER_1_HOST,<br/>...<br/>]"]
        INIT_BASH["make_init_bash(cfg)<br/>HTTP_PROXY, HF_HOME<br/>envs_dir setup"]
        INIT_HOSTS["init_hosts(worker_hosts)<br/>SSH to all nodes<br/>Environment setup"]
    end
    
    subgraph "Parallel Execution Functions"
        SAMPLE_FUNC["sample(worker_hosts, epoch)<br/>For each node:<br/>*_rl_rollout.py<br/>node_index={idx}"]
        EXECUTE_FUNC["execute(worker_hosts, epoch)<br/>For each node:<br/>rl_execute.py<br/>node_index={idx}"]
        AGGREGATE_FUNC["aggregate(epoch, cfg)<br/>Main node only:<br/>rl_aggregate_data.py"]
    end
    
    subgraph "Process Reward Multi-Node"
        PROC_DIV["Main node:<br/>rl_process_divide_data.py"]
        PROC_LLM["All nodes parallel:<br/>llm_process_reward.py<br/>node_index={idx}"]
        PROC_AGG["Main node:<br/>rl_aggregate_data.py"]
        PROC_FIN["Main node:<br/>rl_process_reward.py"]
    end
    
    subgraph "Distributed Training"
        TRAIN_FUNC["train(worker_hosts, epoch)<br/>For each node:<br/>accelerate launch<br/>--num_machines={num_nodes}<br/>--machine_rank={idx}<br/>--main_process_ip=MLP_WORKER_0_HOST"]
    end
    
    subgraph "SSH Execution Primitives"
        RUN_LOCAL["run_local_async()<br/>subprocess.Popen<br/>bash -lc"]
        RUN_REMOTE["run_remote_async(host)<br/>subprocess.Popen<br/>ssh root@{host} bash -lc"]
    end
    
    GET_HOSTS --> INIT_BASH
    INIT_BASH --> INIT_HOSTS
    INIT_HOSTS --> SAMPLE_FUNC
    SAMPLE_FUNC --> EXECUTE_FUNC
    EXECUTE_FUNC --> AGGREGATE_FUNC
    AGGREGATE_FUNC --> PROC_DIV
    
    PROC_DIV --> PROC_LLM
    PROC_LLM --> PROC_AGG
    PROC_AGG --> PROC_FIN
    PROC_FIN --> TRAIN_FUNC
    
    SAMPLE_FUNC --> RUN_LOCAL
    SAMPLE_FUNC --> RUN_REMOTE
    EXECUTE_FUNC --> RUN_LOCAL
    EXECUTE_FUNC --> RUN_REMOTE
    PROC_LLM --> RUN_LOCAL
    PROC_LLM --> RUN_REMOTE
    TRAIN_FUNC --> RUN_LOCAL
    TRAIN_FUNC --> RUN_REMOTE
```

**Sources:** [multinode_rl.py:7-19](), [multinode_rl.py:33-57](), [multinode_rl.py:84-217](), [multinode_rl.py:224-272]()

### Key Orchestration Differences

| Aspect | Single-Node (rl.py) | Multi-Node (multinode_rl.py) |
|--------|-------------------|------------------------------|
| Execution | `subprocess.run()` local | `ssh root@{host}` remote + async |
| Data Partitioning | Single process | `node_index` parameter per node |
| Aggregation | Not needed | `rl_aggregate_data.py` after parallel phases |
| Environment | Direct conda activate | `make_init_bash()` SSH setup |
| Main Process | Single control flow | Main node (MLP_ROLE_INDEX=0) coordinates |

**Sources:** [rl.py:60-71](), [multinode_rl.py:84-113]()

## Model-Specific Training Routes

The `model_base` configuration parameter routes training to model-specific implementation scripts. This routing occurs in multiple orchestration functions.

**Diagram: Model-Specific Script Routing**

```mermaid
graph LR
    subgraph "Configuration"
        MODEL_BASE["config.model.model_base"]
    end
    
    subgraph "Sampling Scripts (sample/)"
        DREAM_ROLL["dream_rl_rollout.py"]
        LLADA_ROLL["llada_rl_rollout.py<br/>(llada/mmada)"]
        SDAR_ROLL["sdar_rl_rollout.py"]
        TRADO_ROLL["trado_rl_rollout.py"]
    end
    
    subgraph "Training Scripts (train/)"
        DREAM_TRAIN["rl_dream.py"]
        LLADA_TRAIN["rl_llada.py<br/>rl_mmada.py"]
        SDAR_TRAIN["rl_sdar.py<br/>OR<br/>train_sdar_policy.py<br/>train_sdar_value.py"]
        TRADO_TRAIN["rl_trado.py<br/>OR<br/>train_trado_policy.py<br/>train_trado_value.py"]
    end
    
    MODEL_BASE -->|"dream"| DREAM_ROLL
    MODEL_BASE -->|"llada/mmada"| LLADA_ROLL
    MODEL_BASE -->|"sdar"| SDAR_ROLL
    MODEL_BASE -->|"trado"| TRADO_ROLL
    
    MODEL_BASE -->|"dream"| DREAM_TRAIN
    MODEL_BASE -->|"llada/mmada"| LLADA_TRAIN
    MODEL_BASE -->|"sdar"| SDAR_TRAIN
    MODEL_BASE -->|"trado"| TRADO_TRAIN
    
    subgraph "Value Model Training"
        VALUE_NOTE["target='value'<br/>Only for sdar/trado<br/>with value_base_model"]
    end
    
    subgraph "Policy Training"
        POLICY_NOTE["target='policy'<br/>Only for sdar/trado<br/>with value_base_model"]
    end
    
    VALUE_NOTE -.-> SDAR_TRAIN
    VALUE_NOTE -.-> TRADO_TRAIN
    POLICY_NOTE -.-> SDAR_TRAIN
    POLICY_NOTE -.-> TRADO_TRAIN
```

**Sources:** [rl.py:51-71](), [rl.py:114-148](), [multinode_rl.py:84-94](), [multinode_rl.py:167-217]()

### Training Script Selection Logic

The routing logic in both `rl.py` and `multinode_rl.py` follows this pattern:

```python
# Sampling phase routing (rl.py:52-59)
if model_base == "dream":
    script_name = "dream_rl_rollout.py"
elif model_base == "llada" or model_base == "mmada":
    script_name = "llada_rl_rollout.py"
elif model_base == "sdar":
    script_name = "sdar_rl_rollout.py"
elif model_base == "trado":
    script_name = "trado_rl_rollout.py"

# Training phase routing (rl.py:116-135)
if target is None:  # Unified training (no value model)
    if model_base == "dream": script_name = "rl_dream.py"
    elif model_base == "llada": script_name = "rl_llada.py"
    elif model_base == "mmada": script_name = "rl_mmada.py"
    elif model_base == "sdar": script_name = "rl_sdar.py"
    elif model_base == "trado": script_name = "rl_trado.py"
elif target == "policy":  # Separate policy training
    if model_base == "sdar": script_name = "train_sdar_policy.py"
    elif model_base == "trado": script_name = "train_trado_policy.py"
elif target == "value":  # Separate value training
    if model_base == "sdar": script_name = "train_sdar_value.py"
    elif model_base == "trado": script_name = "train_trado_value.py"
```

**Sources:** [rl.py:52-59](), [rl.py:116-135]()

## Training Pipeline Phases

The RL training pipeline consists of four sequential phases executed in each iteration.

**Diagram: Training Pipeline Execution Flow**

```mermaid
graph TB
    subgraph "Phase 1: Sample Generation"
        SAMPLE_INPUT["Input:<br/>- Current policy checkpoint<br/>- Training dataset<br/>- Rollout config"]
        SAMPLE_EXEC["Execute:<br/>*_rl_rollout.py<br/>block_diffusion_generate<br/>mask_id, gen_length"]
        SAMPLE_OUTPUT["Output:<br/>optimization_data/rl_data_train_*.json<br/>trajectories, masks, tokens"]
    end
    
    subgraph "Phase 2: Code Execution (if is_code_task)"
        EXECUTE_INPUT["Input:<br/>rl_data_train_*.json<br/>code samples"]
        EXECUTE_EXEC["Execute:<br/>rl_execute.py<br/>validate_code()"]
        EXECUTE_OUTPUT["Output:<br/>rl_data_train_*_executed.json<br/>execution results"]
    end
    
    subgraph "Phase 3: Reward Calculation"
        REWARD_ROUTE{"Reward Type?"}
        
        OUTCOME_REWARD["Outcome Rewards:<br/>rl_reward.py<br/>rl_code_reward.py<br/>is_equal() / execution"]
        
        PROCESS_REWARD["Process Rewards:<br/>rl_process_divide_data.py<br/>llm_process_reward.py<br/>rl_process_reward.py"]
        
        REWARD_OUTPUT["Output:<br/>optimization_data/rl_data.json<br/>with rewards field"]
    end
    
    subgraph "Phase 4: Model Training"
        TRAIN_ROUTE{"Value Model?"}
        
        TRAIN_VALUE_EXEC["Train Value Model:<br/>train_*_value.py<br/>accelerate launch<br/>DeepSpeed ZeRO"]
        
        TRAIN_POLICY_EXEC["Train Policy Model:<br/>train_*_policy.py<br/>accelerate launch<br/>DeepSpeed ZeRO"]
        
        TRAIN_UNIFIED["Unified Training:<br/>rl_*.py<br/>accelerate launch<br/>DeepSpeed ZeRO"]
        
        TRAIN_OUTPUT["Output:<br/>Updated checkpoints<br/>project/ckpt/optimized_name"]
    end
    
    SAMPLE_INPUT --> SAMPLE_EXEC
    SAMPLE_EXEC --> SAMPLE_OUTPUT
    SAMPLE_OUTPUT --> EXECUTE_INPUT
    
    EXECUTE_INPUT --> EXECUTE_EXEC
    EXECUTE_EXEC --> EXECUTE_OUTPUT
    EXECUTE_OUTPUT --> REWARD_ROUTE
    SAMPLE_OUTPUT -.->|"not code"| REWARD_ROUTE
    
    REWARD_ROUTE -->|"outcome"| OUTCOME_REWARD
    REWARD_ROUTE -->|"process"| PROCESS_REWARD
    OUTCOME_REWARD --> REWARD_OUTPUT
    PROCESS_REWARD --> REWARD_OUTPUT
    
    REWARD_OUTPUT --> TRAIN_ROUTE
    TRAIN_ROUTE -->|"Yes"| TRAIN_VALUE_EXEC
    TRAIN_ROUTE -->|"No"| TRAIN_UNIFIED
    TRAIN_VALUE_EXEC --> TRAIN_POLICY_EXEC
    TRAIN_POLICY_EXEC --> TRAIN_OUTPUT
    TRAIN_UNIFIED --> TRAIN_OUTPUT
```

**Sources:** [rl.py:165-179](), [multinode_rl.py:347-365]()

### Phase Details

**Phase 1: Sample Generation**
- Invokes model-specific `*_rl_rollout.py` scripts in the `sample/` directory
- Uses `block_diffusion_generate()` with configured parameters
- Stores trajectories as JSON files in `optimization_data/rl_data_train_*.json`
- Multi-node: Parallel execution with `node_index` parameter for data partitioning

**Phase 2: Code Execution (Conditional)**
- Only executes when `dataset.data_type == "code"`
- Calls `rl_execute.py` in the `reward/` directory
- Validates code samples and captures execution results
- Multi-node: Parallel execution, then aggregation with `rl_aggregate_data.py`

**Phase 3: Reward Calculation**
- **Outcome Rewards**: 
  - Math tasks: `rl_reward.py` with `is_equal()` symbolic checking
  - Code tasks: `rl_code_reward.py` with execution results
- **Process Rewards** (if `process_reward_model` configured):
  - `rl_process_divide_data.py`: Splits data into chunks
  - `llm_process_reward.py`: Generates step-level rewards (multi-node parallel)
  - `rl_process_reward.py`: Aggregates and processes rewards
- Outputs final `rl_data.json` with reward signals

**Phase 4: Model Training**
- **With Value Model** (`value_base_model` configured):
  - First: `train_*_value.py` updates value model
  - Second: `train_*_policy.py` updates policy with value baseline
  - Only supported for `sdar` and `trado` models
- **Without Value Model**:
  - Single training script `rl_*.py` updates policy directly
- All training uses `accelerate launch` with DeepSpeed configurations
- Saves checkpoints to `{project}/ckpt/{optimized_name}` directory

**Sources:** [rl.py:51-90](), [rl.py:92-111](), [rl.py:114-148](), [rl.py:165-179]()

## Evaluation During Training

The orchestration scripts automatically perform evaluation at regular intervals controlled by `experiment.eval_every`.

**Evaluation Configuration:**

```python
# Evaluation triggered every N steps (rl.py:180-209)
if i % config.experiment.eval_every == 0:
    # Generate samples with evaluation parameters
    sample(i, "evaluation", block_size=..., top_k=..., remasking_strategy=...)
    
    # Execute code if code task
    if is_code_task:
        execute(i, "evaluation")
    
    # Calculate rewards on evaluation set
    reward(i, "evaluation", is_code_task, block_size=..., top_k=..., remasking_strategy=...)
```

**Model-Specific Evaluation Parameters:**

| Model | Parameters Tested | Configuration Source |
|-------|-------------------|---------------------|
| `sdar` | Fixed `block_size`, multiple `top_k` + `remasking_strategy` pairs | `evaluation.remasking_strategy`, `evaluation.top_k` (lists) |
| `trado` | Same as `sdar` | Same as `sdar` |
| `dream` | Multiple `block_size` + `remasking_strategy` pairs | `evaluation.block_size`, `evaluation.remasking_strategy` (lists) |
| `llada`/`mmada` | Fixed `block_size`, multiple `remasking_strategy` | `evaluation.block_size`, `evaluation.remasking_strategy` (list) |

The evaluation results are appended to `{project}/results/results-eval-*.txt` for tracking progress.

**Sources:** [rl.py:180-209](), [multinode_rl.py:367-398]()

## Supervised Fine-Tuning Execution

While this page focuses on orchestration, SFT training follows a simpler pattern without the multi-phase pipeline:

```bash
# Single-node SFT
accelerate launch \
  --num_machines 1 \
  --machine_rank 0 \
  --main_process_ip 127.0.0.1 \
  --main_process_port 8888 \
  --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_trado.py \
  config=configs/sft_trado.yaml

# Multi-node SFT
accelerate launch \
  --num_machines $MLP_WORKER_NUM \
  --machine_rank $MLP_ROLE_INDEX \
  --main_process_ip $MLP_WORKER_0_HOST \
  --main_process_port $MLP_WORKER_0_PORT \
  --config_file accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_dream.py \
  config=configs/sft_dream.yaml
```

SFT scripts are invoked directly with `accelerate launch` and do not require the multi-phase orchestration of RL training. See [Supervised Fine-tuning (SFT)](#5.1) for detailed information.

**Sources:** [README.md:220-262]()

## Key Configuration Parameters

Training behavior is controlled by these critical configuration sections:

| Section | Key Parameters | Purpose |
|---------|---------------|---------|
| `experiment` | `project`, `current_epoch`, `total_step`, `eval_every`, `start_from_scratch` | Training loop control |
| `model` | `model_base`, `optimized_name`, `value_base_model`, `process_reward_model` | Model selection and outputs |
| `dataset` | `train_dataset`, `eval_dataset`, `data_type` | Data sources and task type |
| `rollout` | `num_task`, `num_chunk`, `num_responses` | Sampling parameters |
| `training` | `learning_rate`, `epochs`, `batch_size`, `gradient_accumulation_steps` | Optimization settings |
| `evaluation` | `block_size`, `remasking_strategy`, `top_k`, `confidence_threshold` | Generation parameters |
| `system` | `base_dir`, `env_name`, `HTTP_PROXY`, `HF_HOME`, `envs_dir` | Multi-node environment |

**Sources:** Configuration parameters referenced throughout orchestration scripts

## Next Steps

For detailed information on specific training paradigms and advanced techniques:
- [Supervised Fine-tuning (SFT)](#5.1) - SFT methods and model-specific strategies
- [Reinforcement Learning Training](#5.2) - RL pipeline phases and reward systems
- [Multi-node Training](#5.3) - Distributed training setup and coordination
- [Policy & Value Model Training](#5.4) - Actor-critic architecture and GAE
- [Process Reward RLHF](#5.5) - Fine-grained reward calculation and training

For configuration details, see [Training Configurations](#4.2).

---

