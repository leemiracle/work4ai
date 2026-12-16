<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/dLLM-RL · page 7 Tools & Utilities · fetched 2026-12-07 -->

# Tools & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/readme.md](data/readme.md)
- [eval.py](eval.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_rl.py](multinode_rl.py)
- [rl.py](rl.py)

</details>



This document provides a reference for utility scripts and tools in the dLLM-RL framework. These utilities orchestrate training, evaluation, data processing, and distributed execution workflows. The framework provides both single-node and multi-node variants of orchestration scripts, along with data management tools for dataset acquisition and preprocessing.

For detailed information on orchestration script internals, see [Orchestration Scripts](#7.1). For data processing and dataset management, see [Data Processing Scripts](#7.2).

## Utility Script Landscape

The framework provides five primary categories of utility scripts that coordinate different aspects of the training and evaluation pipeline:

```mermaid
graph TB
    subgraph "Single-Node Orchestration"
        RL_PY["rl.py<br/>RL training orchestration<br/>subprocess.run execution"]
        EVAL_PY["eval.py<br/>Evaluation orchestration<br/>sample → execute → reward"]
    end
    
    subgraph "Multi-Node Orchestration"
        MN_RL["multinode_rl.py<br/>Distributed RL training<br/>SSH coordination"]
        MN_EVAL["multinode_eval.py<br/>Distributed evaluation<br/>run_remote_async"]
    end
    
    subgraph "Data Management"
        DOWNLOAD["download_data.py<br/>Dataset acquisition<br/>--dataset parameter"]
        PREPROCESS["preprocess_sft.ipynb<br/>SFT data transformation<br/>JSON formatting"]
    end
    
    subgraph "Execution Targets"
        SAMPLE_DIR["sample/<br/>*_sample.py<br/>*_rl_rollout.py"]
        REWARD_DIR["reward/<br/>reward.py, execute.py<br/>rl_reward.py, rl_execute.py"]
        TRAIN_DIR["train/<br/>rl_*.py<br/>train_*_policy.py<br/>train_*_value.py"]
    end
    
    subgraph "Configuration System"
        YAML["configs/*.yaml<br/>OmegaConf.load<br/>OmegaConf.merge"]
    end
    
    RL_PY --> YAML
    EVAL_PY --> YAML
    MN_RL --> YAML
    MN_EVAL --> YAML
    
    RL_PY --> SAMPLE_DIR
    RL_PY --> REWARD_DIR
    RL_PY --> TRAIN_DIR
    
    EVAL_PY --> SAMPLE_DIR
    EVAL_PY --> REWARD_DIR
    
    MN_RL --> SAMPLE_DIR
    MN_RL --> REWARD_DIR
    MN_RL --> TRAIN_DIR
    
    MN_EVAL --> SAMPLE_DIR
    MN_EVAL --> REWARD_DIR
    
    DOWNLOAD -.provides.-> PREPROCESS
```

**Utility Script Categories**

| Category | Single-Node | Multi-Node | Purpose |
|----------|-------------|------------|---------|
| RL Training | `rl.py` | `multinode_rl.py` | Orchestrate sample→execute→reward→train pipeline |
| Evaluation | `eval.py` | `multinode_eval.py` | Orchestrate sample→execute→reward for benchmarks |
| Data Acquisition | `download_data.py` | N/A | Download training/evaluation datasets |
| Data Preprocessing | `preprocess_sft.ipynb` | N/A | Transform SFT data to required JSON format |

Sources: [rl.py:1-214](), [multinode_rl.py:1-400](), [eval.py:1-92](), [multinode_eval.py:1-198](), [data/readme.md:1-84]()

## Configuration Loading Pattern

All orchestration scripts follow a consistent pattern for loading and merging configuration from YAML files and command-line arguments using OmegaConf:

```mermaid
graph LR
    CLI["CLI Arguments<br/>OmegaConf.from_cli"]
    YAML_FILE["YAML Config File<br/>OmegaConf.load"]
    MERGE["OmegaConf.merge<br/>yaml_conf, cli_conf"]
    CONFIG["Merged Config<br/>DictConfig object"]
    
    CLI --> MERGE
    YAML_FILE --> MERGE
    MERGE --> CONFIG
    
    subgraph "Config Access Patterns"
        DIRECT["config.model.model_base<br/>config.experiment.project"]
        SELECT["OmegaConf.select<br/>default=MISSING<br/>optional parameter detection"]
    end
    
    CONFIG --> DIRECT
    CONFIG --> SELECT
```

**Common Configuration Loading Function**

All scripts implement the same `get_config()` pattern:

```python
def get_config():
    cli_conf = OmegaConf.from_cli()              # Parse CLI args
    yaml_conf = OmegaConf.load(cli_conf.config)  # Load YAML file
    conf = OmegaConf.merge(yaml_conf, cli_conf)  # CLI overrides YAML
    return conf
```

This pattern appears in:
- [rl.py:7-11]() - Single-node RL orchestration
- [multinode_rl.py:22-25]() - Multi-node RL orchestration
- [eval.py:7-11]() - Single-node evaluation
- [multinode_eval.py:26-29]() - Multi-node evaluation

**Optional Parameter Detection**

Scripts check for optional configuration parameters using `OmegaConf.select()` with `MISSING` default:

```python
from omegaconf import MISSING

# Check if value model is configured
if OmegaConf.select(config, "model.value_base_model", default=MISSING) is not MISSING:
    have_value_model = True

# Check if process reward model is configured
if OmegaConf.select(config, "model.process_reward_model", default=MISSING) is not MISSING:
    is_process_reward = True
```

This pattern enables conditional execution paths based on optional configuration parameters.

Sources: [rl.py:7-11, 20-24, 155-158](), [multinode_rl.py:22-25, 294-298, 342-345](), [eval.py:7-11](), [multinode_eval.py:26-29]()

## Subprocess Execution Patterns

Orchestration scripts use `subprocess.run()` to execute pipeline components. The framework implements distinct patterns for single-node and multi-node execution:

```mermaid
graph TB
    subgraph "Single-Node Pattern"
        SINGLE_RUN["subprocess.run<br/>shell=True, check=True<br/>cwd parameter for directory"]
    end
    
    subgraph "Multi-Node Pattern"
        LOCAL_ASYNC["run_local_async<br/>subprocess.Popen<br/>bash -lc command"]
        REMOTE_ASYNC["run_remote_async<br/>ssh root@host<br/>subprocess.Popen"]
        WAIT["process.wait<br/>synchronize all nodes"]
        
        LOCAL_ASYNC --> WAIT
        REMOTE_ASYNC --> WAIT
    end
    
    subgraph "Command Structure"
        PYTHON_CMD["python script.py<br/>config=../configs/project.yaml<br/>experiment.param=value"]
        ACCEL_CMD["accelerate launch<br/>--num_machines, --machine_rank<br/>--main_process_ip, --main_process_port<br/>--config_file deepspeed.yaml"]
    end
    
    SINGLE_RUN --> PYTHON_CMD
    LOCAL_ASYNC --> PYTHON_CMD
    LOCAL_ASYNC --> ACCEL_CMD
    REMOTE_ASYNC --> PYTHON_CMD
    REMOTE_ASYNC --> ACCEL_CMD
```

**Single-Node Execution**

The [rl.py]() script uses `subprocess.run()` with working directory changes:

```python
subprocess.run(
    f'python {script_name} '
    f'config=../configs/{project_name}.yaml '
    f'experiment.current_epoch={i} ',
    shell=True,
    cwd='sample',  # Execute in sample/ directory
    check=True,     # Raise exception on failure
)
```

Examples:
- [rl.py:60-71]() - Sample phase execution
- [rl.py:78-89]() - Reward phase execution
- [rl.py:136-148]() - Training phase with accelerate launch

**Multi-Node Execution**

The [multinode_rl.py]() script implements async SSH coordination:

```python
def run_local_async(cmd: str) -> subprocess.Popen:
    return subprocess.Popen(f"bash -lc {shlex.quote(cmd)}", shell=True)

def run_remote_async(host: str, cmd: str) -> subprocess.Popen:
    ssh_cmd = f'ssh root@{host} "bash -lc {shlex.quote(cmd)}"'
    return subprocess.Popen(ssh_cmd, shell=True)

# Execute on all nodes in parallel
procs = []
for idx, host in enumerate(worker_hosts):
    if idx == 0:
        procs.append(run_local_async(command))
    else:
        procs.append(run_remote_async(host, command))
for p in procs:
    p.wait()  # Synchronize completion
```

This pattern enables parallel execution across multiple nodes with synchronization barriers.

Sources: [rl.py:60-71, 78-89, 136-148](), [multinode_rl.py:7-19, 84-113]()

## Model-Specific Script Routing

Orchestration scripts dynamically select execution targets based on the `model_base` configuration parameter:

```mermaid
graph TB
    MODEL_BASE["config.model.model_base<br/>dream | llada | mmada | sdar | trado"]
    
    subgraph "Sample/Rollout Scripts"
        DREAM_ROLL["dream_rl_rollout.py"]
        LLADA_ROLL["llada_rl_rollout.py"]
        SDAR_ROLL["sdar_rl_rollout.py"]
        TRADO_ROLL["trado_rl_rollout.py"]
    end
    
    subgraph "Training Scripts"
        DREAM_TRAIN["rl_dream.py"]
        LLADA_TRAIN["rl_llada.py<br/>rl_mmada.py"]
        SDAR_TRAIN["rl_sdar.py<br/>train_sdar_policy.py<br/>train_sdar_value.py"]
        TRADO_TRAIN["rl_trado.py<br/>train_trado_policy.py<br/>train_trado_value.py"]
    end
    
    subgraph "Evaluation Scripts"
        DREAM_EVAL["dream_sample.py"]
        LLADA_EVAL["llada_sample.py"]
        SDAR_EVAL["sdar_sample.py"]
        TRADO_EVAL["trado_sample.py"]
    end
    
    MODEL_BASE -->|"dream"| DREAM_ROLL
    MODEL_BASE -->|"llada/mmada"| LLADA_ROLL
    MODEL_BASE -->|"sdar"| SDAR_ROLL
    MODEL_BASE -->|"trado"| TRADO_ROLL
    
    MODEL_BASE -->|"dream"| DREAM_TRAIN
    MODEL_BASE -->|"llada/mmada"| LLADA_TRAIN
    MODEL_BASE -->|"sdar"| SDAR_TRAIN
    MODEL_BASE -->|"trado"| TRADO_TRAIN
    
    MODEL_BASE -->|"dream"| DREAM_EVAL
    MODEL_BASE -->|"llada"| LLADA_EVAL
    MODEL_BASE -->|"sdar"| SDAR_EVAL
    MODEL_BASE -->|"trado"| TRADO_EVAL
```

**Script Selection Logic**

The orchestration scripts implement conditional routing:

```python
model_base = config.model.model_base

# Sample phase routing
if model_base == "dream":
    script_name = "dream_rl_rollout.py"
elif model_base == "llada" or model_base == "mmada":
    script_name = "llada_rl_rollout.py"
elif model_base == "sdar":
    script_name = "sdar_rl_rollout.py"
elif model_base == "trado":
    script_name = "trado_rl_rollout.py"

# Training phase routing with target specification
if target == "policy":
    if model_base == "sdar":
        script_name = "train_sdar_policy.py"
    elif model_base == "trado":
        script_name = "train_trado_policy.py"
elif target == "value":
    if model_base == "sdar":
        script_name = "train_sdar_value.py"
    elif model_base == "trado":
        script_name = "train_trado_value.py"
```

This routing pattern appears in:
- [rl.py:51-71]() - Sample phase
- [rl.py:114-148]() - Training phase
- [eval.py:23-56]() - Evaluation
- [multinode_rl.py:84-113, 167-217]() - Multi-node variants

Sources: [rl.py:18, 51-71, 114-148](), [eval.py:23-56](), [multinode_rl.py:84-113, 167-217]()

## Pipeline Orchestration Flow

The RL training and evaluation orchestration follows a consistent multi-stage pipeline:

```mermaid
graph TB
    START["Start Orchestration<br/>load config<br/>detect optional features"]
    
    INIT_CHECK{"start_from_scratch?"}
    INIT["Initialize Project<br/>create results directory<br/>begin_with result files<br/>init_value_model if needed"]
    
    EPOCH_LOOP["Epoch Loop<br/>while i <= total_step"]
    
    SAMPLE["Sample Phase<br/>call sample function<br/>node_index parameter<br/>for multi-node"]
    
    CODE_CHECK{"is_code_task?"}
    EXECUTE["Execute Phase<br/>call execute function<br/>validate code outputs"]
    
    PROC_CHECK{"is_process_reward?"}
    PROC_REWARD["Process Reward Pipeline<br/>rl_process_divide_data.py<br/>llm_process_reward.py<br/>rl_process_reward.py"]
    REWARD["Reward Phase<br/>rl_reward.py or<br/>rl_code_reward.py"]
    
    AGG_CHECK{"Multi-node?"}
    AGGREGATE["Aggregate Phase<br/>rl_aggregate_data.py<br/>collect from all nodes"]
    
    VALUE_CHECK{"have_value_model?"}
    TRAIN_VALUE["Train Value Model<br/>train_*_value.py<br/>GAE computation"]
    TRAIN_POLICY["Train Policy<br/>train_*_policy.py or<br/>rl_*.py"]
    
    EVAL_CHECK{"i % eval_every == 0?"}
    EVAL_LOOP["Evaluation Loop<br/>multiple strategies<br/>remasking_strategy list"]
    
    NEXT_EPOCH["i += 1"]
    
    START --> INIT_CHECK
    INIT_CHECK -->|"yes"| INIT
    INIT_CHECK -->|"no"| EPOCH_LOOP
    INIT --> EPOCH_LOOP
    
    EPOCH_LOOP --> SAMPLE
    SAMPLE --> CODE_CHECK
    CODE_CHECK -->|"yes"| EXECUTE
    CODE_CHECK -->|"no"| AGG_CHECK
    EXECUTE --> AGG_CHECK
    
    AGG_CHECK -->|"yes"| AGGREGATE
    AGG_CHECK -->|"no"| PROC_CHECK
    AGGREGATE --> PROC_CHECK
    
    PROC_CHECK -->|"yes"| PROC_REWARD
    PROC_CHECK -->|"no"| REWARD
    PROC_REWARD --> VALUE_CHECK
    REWARD --> VALUE_CHECK
    
    VALUE_CHECK -->|"yes"| TRAIN_VALUE
    VALUE_CHECK -->|"no"| TRAIN_POLICY
    TRAIN_VALUE --> TRAIN_POLICY
    
    TRAIN_POLICY --> EVAL_CHECK
    EVAL_CHECK -->|"yes"| EVAL_LOOP
    EVAL_CHECK -->|"no"| NEXT_EPOCH
    EVAL_LOOP --> NEXT_EPOCH
    
    NEXT_EPOCH --> EPOCH_LOOP
```

**Key Pipeline Components**

| Phase | Function | Executed Scripts | Purpose |
|-------|----------|-----------------|---------|
| Sample | `sample(i, type)` | `*_rl_rollout.py` | Generate model responses |
| Execute | `execute(i, type)` | `rl_execute.py` | Validate code outputs |
| Aggregate | `aggregate(i, type)` | `rl_aggregate_data.py` | Collect multi-node results |
| Reward | `reward(i, type, is_code_task)` | `rl_reward.py`, `rl_code_reward.py` | Calculate outcome rewards |
| Process Reward | `process_reward(i)` | `rl_process_divide_data.py`, `llm_process_reward.py`, `rl_process_reward.py` | Fine-grained step rewards |
| Train | `train(i, target)` | `rl_*.py`, `train_*_policy.py`, `train_*_value.py` | Update model weights |

**Conditional Execution Logic**

The orchestration implements several conditional paths:

1. **Code Task Execution**: [rl.py:150-153, 166-167]()
   ```python
   if config.dataset.data_type == "code":
       is_code_task = True
       execute(i, "train")  # Run after sampling
   ```

2. **Process Reward Pipeline**: [rl.py:155-172]()
   ```python
   if OmegaConf.select(config, "model.process_reward_model", default=MISSING) is not MISSING:
       process_reward(i)  # Fine-grained rewards
   else:
       reward(i, "train", is_code_task)  # Outcome rewards
   ```

3. **Value Model Training**: [rl.py:174-178]()
   ```python
   if have_value_model:
       train(i, target="value")   # Train critic first
       train(i, target="policy")  # Then train actor
   else:
       train(i, target=None)  # Direct policy optimization
   ```

4. **Periodic Evaluation**: [rl.py:180-209]()
   ```python
   if i % config.experiment.eval_every == 0:
       # Run evaluation with multiple strategies
       for remasking_strategy in remasking_strategy_list:
           sample(i, "evaluation", ...)
           reward(i, "evaluation", ...)
   ```

Sources: [rl.py:41-49, 51-89, 92-111, 114-148, 150-210](), [multinode_rl.py:84-146, 167-272, 347-399]()

## Multi-Node Coordination Utilities

Multi-node orchestration scripts implement distributed coordination using SSH and environment-based node discovery:

```mermaid
graph TB
    subgraph "Node Discovery"
        ENV_VARS["Environment Variables<br/>MLP_WORKER_0_HOST<br/>MLP_WORKER_1_HOST<br/>...<br/>MLP_WORKER_N_HOST"]
        WORKER_HOSTS["worker_hosts list<br/>extracted from env<br/>indexed 0 to num_node-1"]
        ENV_VARS --> WORKER_HOSTS
    end
    
    subgraph "Initialization"
        INIT_BASH["make_init_bash<br/>HTTP_PROXY setup<br/>HF_HOME setup<br/>conda envs_dirs"]
        INIT_HOSTS["init_hosts<br/>run_remote for each host<br/>execute init script"]
        SLEEP["time.sleep<br/>30s initial<br/>10s after init"]
        INIT_BASH --> INIT_HOSTS
        INIT_HOSTS --> SLEEP
    end
    
    subgraph "Parallel Execution"
        ENV_PREFIX["env_prefix<br/>source ~/.bashrc<br/>source activate env_name"]
        
        MAIN_NODE["Main Node idx=0<br/>run_local_async<br/>MLP_ROLE_INDEX=0"]
        WORKER_NODES["Worker Nodes idx>0<br/>run_remote_async<br/>SSH to host"]
        
        PROCS["procs list<br/>collect Popen objects"]
        WAIT["for p in procs:<br/>p.wait()<br/>synchronization barrier"]
        
        ENV_PREFIX --> MAIN_NODE
        ENV_PREFIX --> WORKER_NODES
        MAIN_NODE --> PROCS
        WORKER_NODES --> PROCS
        PROCS --> WAIT
    end
    
    subgraph "Aggregation"
        AGGREGATE_FUNC["aggregate function<br/>run on main node only<br/>rl_aggregate_data.py"]
    end
    
    WORKER_HOSTS --> INIT_HOSTS
    WORKER_HOSTS --> MAIN_NODE
    WORKER_HOSTS --> WORKER_NODES
    WAIT --> AGGREGATE_FUNC
```

**Node Initialization Script Generation**

The [multinode_rl.py:33-57]() function generates bash initialization commands:

```python
def make_init_bash(cfg) -> str:
    sc = cfg.system 
    http_proxy  = sc.HTTP_PROXY
    https_proxy = sc.HTTP_PROXY
    hf_home     = sc.HF_HOME
    envs_dir    = sc.envs_dir

    lines = []
    lines.append("set -e")
    if http_proxy is not None:
        lines.append(f"echo 'export HTTP_PROXY={http_proxy}' >> ~/.bashrc")
    if https_proxy is not None:
        lines.append(f"echo 'export HTTPS_PROXY={https_proxy}' >> ~/.bashrc")
    if hf_home is not None:
        lines.append(f"echo 'export HF_HOME={hf_home}' >> ~/.bashrc")
    if envs_dir is not None:
        lines.append(f"conda config --append envs_dirs {envs_dir} || true")
    lines.append("echo 'source ~/.bashrc' >> ~/.bash_profile")
    
    return "\n".join(lines)
```

**Environment Prefix for Remote Execution**

All remote commands are prefixed with environment activation:

```python
def env_prefix() -> str:
    return (
        "source ~/.bashrc && "
        f"source activate {env_name} && "
    )
```

This ensures that each remote command executes in the correct conda environment with proper environment variables.

**Parallel Execution with Synchronization**

The standard pattern for parallel execution across nodes:

```python
procs = []
for idx, host in enumerate(worker_hosts):
    full_cmd = env_prefix() + command_body
    if idx == 0:
        procs.append(run_local_async(full_cmd))
    else:
        procs.append(run_remote_async(host, full_cmd))
for p in procs:
    p.wait()  # Block until all complete
```

This pattern appears in:
- [multinode_rl.py:84-113]() - Sample phase
- [multinode_rl.py:116-133]() - Execute phase
- [multinode_rl.py:167-217]() - Training phase
- [multinode_eval.py:88-113]() - Evaluation sampling

**Node-Specific Parameters**

Scripts pass `experiment.node_index={idx}` to enable data partitioning:

```python
body = (
    f"cd {BASE_DIR}/sample && "
    f"python {script_name} "
    f"config=../configs/{project}.yaml "
    f"experiment.node_index={idx}"  # Partition data by node
)
```

This allows each node to process a different subset of the data in parallel.

Sources: [multinode_rl.py:7-19, 33-57, 69-113, 116-133, 136-145, 167-217, 285-332](), [multinode_eval.py:11-29, 36-60, 74-113, 116-140]()

## Data Management Utilities

The framework provides utilities for dataset acquisition and preprocessing:

**Dataset Download**

The [download_data.py]() script supports multiple datasets:

```bash
# Evaluation datasets
python download_data.py --dataset MATH500
python download_data.py --dataset GSM8K
python download_data.py --dataset AIME2024
python download_data.py --dataset LiveCodeBench
python download_data.py --dataset LiveBench
python download_data.py --dataset MBPP
python download_data.py --dataset HumanEval

# RL training datasets
python download_data.py --dataset MATH_train
python download_data.py --dataset PrimeIntellect

# SFT datasets
python download_data.py --dataset demon_openr1math
```

**Dataset Categories**

| Dataset Type | Examples | Processing Required | Usage |
|--------------|----------|---------------------|-------|
| Evaluation | MATH500, GSM8K, LiveCodeBench | None | Direct usage in eval |
| RL Training | MATH_train, PrimeIntellect | None | Direct usage in RL |
| SFT Training | demon_openr1math | Yes - `preprocess_sft.ipynb` | Transform to required format |

**Required JSON Fields**

All datasets must contain specific fields based on task type:

**Math/General Tasks**:
- `question`: Task description
- `ground_truth_answer`: Final ground-truth answer

**Coding Tasks**:
- `question`: Coding task description
- `test_time_limit`: Execution time limit (typically 1)
- `test_method`: `"function"` or `"stdio"`

For `function` test method:
- `test_list`: List of assert statements
- `Prefix`: Function prefix (for MBPP/HumanEval)

For `stdio` test method:
- `test_input`: List of input strings
- `test_output`: List of expected output strings (same length as `test_input`)

**Multimodal Data**

Multimodal datasets require additional configuration:
- Store images in unified directory (e.g., `data/images/`)
- Set `image_root` in YAML config to image directory path
- System automatically joins `image_root` with image paths from JSON

Example datasets:
- `data/sft_test_v.json` - SFT data example
- `data/SEEDBench_IMG_32.json` - RL/Eval data example

Sources: [data/readme.md:1-84]()

## Result File Management

Orchestration scripts create and manage result files for tracking training and evaluation metrics:

```python
def begin_with(file_name):
    with open(file_name, "w") as f:
        f.write("")  # Create empty file

# Initialize result files at start
if start_from_scratch:
    os.makedirs(f"{project_name}/results", exist_ok=True)
    optimized_model = "../" + project_name + "/ckpt/" + config.model.optimized_name
    
    # Create result files
    begin_with(f"{project_name}/results/results-rl-" + 
               optimized_model.replace("/", ".") + "-" + 
               config.dataset.train_dataset + ".txt")
    
    begin_with(f"{project_name}/results/results-eval-" + 
               optimized_model.replace("/", ".") + "-" + 
               config.dataset.train_dataset + ".txt")
    
    # Create value model result file if applicable
    if have_value_model:
        optimized_value_model = "../" + project_name + "/ckpt/" + config.model.optimized_value_name
        begin_with(f"{project_name}/results/results-rl-" + 
                   optimized_value_model.replace("/", ".") + "-" + 
                   config.dataset.train_dataset + ".txt")
```

Result files follow the naming pattern:
- `results-rl-<model_path>-<dataset>.txt` - Training results
- `results-eval-<model_path>-<dataset>.txt` - Evaluation results

The `optimized_model.replace("/", ".")` converts path separators to dots for filesystem compatibility.

Sources: [rl.py:26-49](), [multinode_rl.py:27-331]()

---

