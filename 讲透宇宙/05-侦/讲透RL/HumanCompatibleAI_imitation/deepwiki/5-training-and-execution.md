<!-- source: DeepWiki mcp.deepwiki.com · repo HumanCompatibleAI/imitation · page 5 Training and Execution · fetched 2026-11-13 -->

# Training and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/imitation/scripts/analyze.py](src/imitation/scripts/analyze.py)
- [src/imitation/scripts/config/analyze.py](src/imitation/scripts/config/analyze.py)
- [src/imitation/scripts/config/parallel.py](src/imitation/scripts/config/parallel.py)
- [src/imitation/scripts/config/train_imitation.py](src/imitation/scripts/config/train_imitation.py)
- [src/imitation/scripts/config/train_rl.py](src/imitation/scripts/config/train_rl.py)
- [src/imitation/scripts/parallel.py](src/imitation/scripts/parallel.py)
- [src/imitation/scripts/train_imitation.py](src/imitation/scripts/train_imitation.py)
- [src/imitation/scripts/train_rl.py](src/imitation/scripts/train_rl.py)
- [src/imitation/util/sacred.py](src/imitation/util/sacred.py)
- [tests/scripts/test_scripts.py](tests/scripts/test_scripts.py)

</details>



This document covers the training orchestration and execution infrastructure that coordinates experiments across all imitation learning algorithms in the library. The system provides standardized interfaces for running single experiments, parallel hyperparameter searches, and analyzing results at scale.

For information about specific algorithm implementations, see [Core Algorithms](#3). For data flow and storage mechanisms, see [Data Management](#4). For build and testing infrastructure, see [Infrastructure and Development](#6).

## System Overview

The training and execution system is built around the Sacred experimental framework, providing reproducible experiment management with automatic logging, configuration management, and result tracking. The system supports single-run training scripts, parallel execution via Ray Tune, and comprehensive result analysis.

**Training and Execution Architecture**

```mermaid
graph TB
    subgraph "Sacred Framework Core"
        SE["Sacred Experiments<br/>train_*_ex"]
        SC["Sacred Configuration<br/>Ingredients System"]
        SL["Sacred Logging<br/>FileStorageObserver"]
    end
    
    subgraph "Training Scripts"
        TRL["train_rl.py<br/>RL from scratch"]
        TIM["train_imitation.py<br/>BC/DAgger/SQIL"]
        TAD["train_adversarial.py<br/>GAIL/AIRL"]
        TPC["train_preference_comparisons.py<br/>Preference Learning"]
        EP["eval_policy.py<br/>Policy Evaluation"]
    end
    
    subgraph "Parallel Execution"
        PAR["parallel.py<br/>Ray Tune Integration"]
        RAY["Ray Framework<br/>Distributed Computing"]
        TUNE["Hyperparameter Search<br/>Optuna/GridSearch"]
    end
    
    subgraph "Analysis & Results"
        ANA["analyze.py<br/>Result Aggregation"]
        TB["TensorBoard<br/>Logging Integration"]
        CSV["CSV/LaTeX Export<br/>Statistical Analysis"]
    end
    
    SC --> TRL
    SC --> TIM
    SC --> TAD
    SC --> TPC
    SC --> EP
    
    SE --> TRL
    SE --> TIM
    SE --> TAD
    SE --> TPC
    SE --> EP
    
    TRL --> SL
    TIM --> SL
    TAD --> SL
    TPC --> SL
    EP --> SL
    
    PAR --> RAY
    PAR --> TUNE
    PAR --> TRL
    PAR --> TIM
    PAR --> TAD
    PAR --> TPC
    
    SL --> ANA
    ANA --> TB
    ANA --> CSV
    
    style SE fill:#e8f5e8
    style PAR fill:#f3e5f5
    style ANA fill:#e3f2fd
```

Sources: [src/imitation/scripts/parallel.py:1-262](), [src/imitation/scripts/train_rl.py:1-176](), [src/imitation/scripts/train_imitation.py:1-197](), [src/imitation/scripts/analyze.py:1-325]()

## Core Training Scripts

The library provides five main training scripts, each implemented as Sacred experiments with standardized interfaces and configuration management.

### Training Script Architecture

```mermaid
graph LR
    subgraph "Script Components"
        MAIN["@*_ex.main<br/>Main Function"]
        CONFIG["@*_ex.config<br/>Default Config"]
        NAMED["@*_ex.named_config<br/>Environment Presets"]
        CMD["@*_ex.command<br/>Algorithm Variants"]
    end
    
    subgraph "Sacred Ingredients"
        ENV["environment_ingredient<br/>Gym Environment Setup"]
        DEMO["demonstrations_ingredient<br/>Expert Data Loading"]
        RL_ING["rl_ingredient<br/>RL Algorithm Config"]
        BC_ING["bc_ingredient<br/>BC Training Config"]
        LOG["logging_ingredient<br/>Output Management"]
    end
    
    subgraph "Core Functionality"
        VENV["VecEnv Creation<br/>environment.make_venv()"]
        ALGO["Algorithm Training<br/>*.train() or *.learn()"]
        EVAL["Policy Evaluation<br/>policy_evaluation.eval_policy()"]
        SAVE["Artifact Saving<br/>Policies/Rollouts/Metrics"]
    end
    
    CONFIG --> MAIN
    NAMED --> CONFIG
    CMD --> MAIN
    
    ENV --> VENV
    DEMO --> ALGO
    RL_ING --> ALGO
    BC_ING --> ALGO
    LOG --> SAVE
    
    MAIN --> VENV
    MAIN --> ALGO
    MAIN --> EVAL
    MAIN --> SAVE
```

Sources: [src/imitation/scripts/train_rl.py:32-165](), [src/imitation/scripts/train_imitation.py:57-186](), [src/imitation/scripts/config/train_rl.py:16-24](), [src/imitation/scripts/config/train_imitation.py:13-24]()

### Individual Training Scripts

| Script | Purpose | Key Commands | Configuration |
|--------|---------|--------------|---------------|
| `train_rl.py` | RL from scratch for expert generation | `train_rl` | Environment, RL algorithm, reward type |
| `train_imitation.py` | Imitation learning algorithms | `bc`, `dagger`, `sqil` | Demonstrations, BC config, expert policy |
| `train_adversarial.py` | Adversarial methods | `gail`, `airl` | Discriminator config, generator training |
| `train_preference_comparisons.py` | Preference-based learning | `train_preference_comparisons` | Preference gathering, reward training |
| `eval_policy.py` | Policy evaluation and rollout generation | `eval_policy` | Policy path, evaluation metrics |

**Key Training Functions:**

- [`train_rl.train_rl()`][src/imitation/scripts/train_rl.py:33-165]() - Main RL training with reward wrapping and checkpointing
- [`train_imitation.bc()`][src/imitation/scripts/train_imitation.py:58-92]() - Behavioral Cloning training
- [`train_imitation.dagger()`][src/imitation/scripts/train_imitation.py:95-152]() - DAgger interactive training
- [`train_imitation.sqil()`][src/imitation/scripts/train_imitation.py:155-186]() - SQIL reinforcement learning from demonstrations

Sources: [src/imitation/scripts/train_rl.py:32-165](), [src/imitation/scripts/train_imitation.py:57-186](), [tests/scripts/test_scripts.py:46-54]()

## Sacred Configuration System

The library uses Sacred's ingredient system to provide modular, composable configuration management across all training scripts.

### Configuration Ingredient Architecture

```mermaid
graph TB
    subgraph "Core Ingredients"
        ENV_ING["environment_ingredient<br/>Gym environment setup"]
        DEMO_ING["demonstrations_ingredient<br/>Expert data loading"]
        RL_ING["rl_ingredient<br/>RL algorithm configuration"] 
        LOG_ING["logging_ingredient<br/>Output directory setup"]
        EVAL_ING["policy_evaluation_ingredient<br/>Evaluation configuration"]
    end
    
    subgraph "Algorithm-Specific Ingredients"
        BC_ING["bc_ingredient<br/>Behavioral Cloning config"]
        SQIL_ING["sqil_ingredient<br/>SQIL configuration"]
        EXPERT_ING["expert_ingredient<br/>Expert policy loading"]
        REWARD_ING["reward_ingredient<br/>Reward network config"]
    end
    
    subgraph "Named Configs"
        ENV_CONFIGS["Environment Presets<br/>cartpole, pendulum, ant"]
        FAST_CONFIGS["Fast Configs<br/>Reduced training for testing"]
        TUNED_CONFIGS["Tuned Hyperparameters<br/>Optimized settings per env"]
    end
    
    subgraph "Experiment Assembly"
        TRAIN_RL_EX["train_rl_ex<br/>Sacred.Experiment"]
        TRAIN_IM_EX["train_imitation_ex<br/>Sacred.Experiment"]
        PARALLEL_EX["parallel_ex<br/>Sacred.Experiment"]
    end
    
    ENV_ING --> TRAIN_RL_EX
    RL_ING --> TRAIN_RL_EX
    LOG_ING --> TRAIN_RL_EX
    EVAL_ING --> TRAIN_RL_EX
    
    ENV_ING --> TRAIN_IM_EX
    DEMO_ING --> TRAIN_IM_EX
    BC_ING --> TRAIN_IM_EX
    SQIL_ING --> TRAIN_IM_EX
    EXPERT_ING --> TRAIN_IM_EX
    LOG_ING --> TRAIN_IM_EX
    EVAL_ING --> TRAIN_IM_EX
    
    ENV_CONFIGS --> TRAIN_RL_EX
    FAST_CONFIGS --> TRAIN_RL_EX
    TUNED_CONFIGS --> TRAIN_IM_EX
    
    TRAIN_RL_EX --> PARALLEL_EX
    TRAIN_IM_EX --> PARALLEL_EX
```

Sources: [src/imitation/scripts/config/train_rl.py:16-24](), [src/imitation/scripts/config/train_imitation.py:13-24](), [src/imitation/scripts/config/parallel.py:20-41]()

### Configuration Pattern

Each training script follows a consistent pattern:

1. **Base Configuration**: Default parameters via `@*_ex.config`
2. **Named Configs**: Environment-specific presets via `@*_ex.named_config`  
3. **Fast Configs**: Reduced parameters for testing via `fast` named configs
4. **Ingredient Assembly**: Modular configuration via Sacred ingredients

**Example Configuration Usage:**
```bash
# Basic training
python -m imitation.scripts.train_rl with cartpole

# Fast testing  
python -m imitation.scripts.train_imitation with bc cartpole fast

# Custom config updates
python -m imitation.scripts.train_adversarial with gail seals_cartpole \
    total_timesteps=50000 demonstrations.path=/path/to/demos.npz
```

Sources: [tests/scripts/test_scripts.py:99-121](), [src/imitation/scripts/config/train_rl.py:60-76](), [src/imitation/scripts/config/train_imitation.py:36-61]()

## Parallel Execution Framework

The `parallel.py` script provides Ray Tune integration for hyperparameter optimization and large-scale experimentation.

### Parallel Execution Architecture

```mermaid
graph TB
    subgraph "Ray Tune Integration"
        TUNE_RUN["ray.tune.run()<br/>Experiment orchestration"]
        SEARCH_ALG["Search Algorithms<br/>Optuna/GridSearch/Random"]
        SCHEDULER["Schedulers<br/>ASHA/Population Based"]
    end
    
    subgraph "Sacred Wrapper"
        WRAPPER["_ray_tune_sacred_wrapper()<br/>Trainable function factory"]
        CONFIG_MERGE["Config Merging<br/>base_* + search_space"]
        SACRED_RUN["Sacred Experiment Run<br/>ex.run(**run_kwargs)"]
    end
    
    subgraph "Experiment Management"
        BASE_CONFIG["base_named_configs<br/>base_config_updates"]
        SEARCH_SPACE["search_space<br/>Ray Tune distributions"]
        REPEAT["Repeat Logic<br/>Multiple seeds per config"]
    end
    
    subgraph "Result Collection"
        METRICS["Performance Metrics<br/>return_mean extraction"]
        SACRED_LOGS["Sacred File Storage<br/>Automatic logging"]
        RAY_RESULTS["Ray Results<br/>ExperimentAnalysis"]
    end
    
    TUNE_RUN --> WRAPPER
    SEARCH_ALG --> TUNE_RUN
    SCHEDULER --> TUNE_RUN
    
    WRAPPER --> CONFIG_MERGE
    CONFIG_MERGE --> SACRED_RUN
    
    BASE_CONFIG --> CONFIG_MERGE
    SEARCH_SPACE --> CONFIG_MERGE
    REPEAT --> SEARCH_ALG
    
    SACRED_RUN --> METRICS
    SACRED_RUN --> SACRED_LOGS
    TUNE_RUN --> RAY_RESULTS
```

Sources: [src/imitation/scripts/parallel.py:18-149](), [src/imitation/scripts/parallel.py:151-251]()

### Parallel Configuration

The parallel system supports several key configuration patterns:

**Search Space Definition:**
- `search_space["named_configs"]` - Named config variations
- `search_space["config_updates"]` - Parameter distributions
- `base_named_configs` - Common settings across all trials
- `base_config_updates` - Common parameter overrides

**Key Functions:**
- [`parallel.parallel()`][src/imitation/scripts/parallel.py:19-149]() - Main parallel execution function
- [`_ray_tune_sacred_wrapper()`][src/imitation/scripts/parallel.py:151-251]() - Sacred-to-Ray adapter
- Ray Tune distributions for hyperparameter search

**Example Parallel Config:**
```python
search_space = {
    "config_updates": {
        "rl": {"rl_kwargs": {"learning_rate": tune.choice([3e-4, 1e-4])}}
    }
}
```

Sources: [src/imitation/scripts/parallel.py:19-149](), [tests/scripts/test_scripts.py:823-847](), [src/imitation/scripts/config/parallel.py:32-41]()

## Result Analysis and Evaluation

The analysis system provides tools for aggregating results from multiple experiments and generating statistical summaries.

### Analysis System Components

```mermaid
graph LR
    subgraph "Data Sources"
        SACRED_DIRS["Sacred Directories<br/>FileStorageObserver output"]
        TB_DIRS["TensorBoard Logs<br/>Training metrics"]
        CONFIG_JSON["config.json<br/>Experiment parameters"]
        RUN_JSON["run.json<br/>Results and metadata"]
    end
    
    subgraph "Analysis Functions"
        GATHER["_gather_sacred_dicts()<br/>Log file collection"]
        FILTER["Filter Functions<br/>run_name, env_name, status"]
        PARSE["SacredDicts.load_from_dir()<br/>JSON parsing"]
    end
    
    subgraph "Analysis Commands"
        ANALYZE_IMIT["analyze_imitation<br/>Statistical aggregation"]
        GATHER_TB["gather_tb_directories<br/>TensorBoard collection"]
    end
    
    subgraph "Output Formats"
        PANDAS["pd.DataFrame<br/>Structured results"]
        CSV_OUT["CSV Export<br/>Tabular data"]
        LATEX_OUT["LaTeX Export<br/>Publication tables"]
        TB_SYMLINKS["TensorBoard Symlinks<br/>Visualization"]
    end
    
    SACRED_DIRS --> GATHER
    TB_DIRS --> GATHER_TB
    CONFIG_JSON --> PARSE
    RUN_JSON --> PARSE
    
    GATHER --> FILTER
    FILTER --> PARSE
    PARSE --> ANALYZE_IMIT
    TB_DIRS --> GATHER_TB
    
    ANALYZE_IMIT --> PANDAS
    PANDAS --> CSV_OUT
    PANDAS --> LATEX_OUT
    GATHER_TB --> TB_SYMLINKS
```

Sources: [src/imitation/scripts/analyze.py:22-80](), [src/imitation/scripts/analyze.py:248-306](), [src/imitation/scripts/analyze.py:82-146]()

### Analysis Functions

**Core Analysis Functions:**
- [`analyze_imitation()`][src/imitation/scripts/analyze.py:249-306]() - Main result aggregation function
- [`_gather_sacred_dicts()`][src/imitation/scripts/analyze.py:22-80]() - Collect and filter Sacred logs
- [`gather_tb_directories()`][src/imitation/scripts/analyze.py:83-146]() - TensorBoard log collection

**Analysis Table Columns:**
| Column | Function | Description |
|--------|----------|-------------|
| `algo` | `_get_algo_name()` | Algorithm identifier (BC, GAIL, etc.) |
| `env_name` | Environment from config | Gym environment ID |
| `expert_return_summary` | `_return_summaries()` | Expert performance statistics |
| `imit_return_summary` | `_return_summaries()` | Imitation performance statistics |
| `imit_expert_ratio` | Performance ratio | Relative performance metric |

**Usage Example:**
```bash
# Analyze all results 
python -m imitation.scripts.analyze with analyze_imitation \
    source_dirs=["/path/to/sacred/logs"] \
    csv_output_path="results.csv"

# Collect TensorBoard logs
python -m imitation.scripts.analyze with gather_tb_directories \
    source_dirs=["/path/to/ray/results"]
```

Sources: [src/imitation/scripts/analyze.py:201-211](), [src/imitation/scripts/analyze.py:167-195](), [tests/scripts/test_scripts.py:975-1006]()

## Integration Patterns

The training system integrates with core algorithm components through standardized interfaces and dependency injection patterns.

### Algorithm Integration Pattern

```mermaid
graph TB
    subgraph "Training Script Layer"
        SCRIPT["Training Script<br/>train_*.py"]
        CONFIG["Sacred Configuration<br/>Ingredients + Named Configs"]
    end
    
    subgraph "Algorithm Factory Layer"
        BC_MAKE["bc_ingredient.make_bc()<br/>BC trainer factory"]
        RL_MAKE["rl.make_rl_algo()<br/>RL algorithm factory"]  
        EXPERT_GET["expert.get_expert_policy()<br/>Expert policy loading"]
        DEMO_GET["demonstrations.get_expert_trajectories()<br/>Demo loading"]
    end
    
    subgraph "Core Algorithm Layer"
        BC_TRAINER["bc.BC<br/>Behavioral Cloning trainer"]
        DAGGER_TRAINER["dagger.SimpleDAggerTrainer<br/>Interactive training"]
        SQIL_TRAINER["sqil.SQIL<br/>RL from demonstrations"]
        RL_ALGO["SB3 Algorithms<br/>PPO, SAC, etc."]
    end
    
    subgraph "Infrastructure Layer"
        VENV["VecEnv<br/>Vectorized environments"]
        LOGGER["Custom Logger<br/>TensorBoard + file logging"]
        SAVE["Serialization<br/>Policy + rollout saving"]
    end
    
    SCRIPT --> CONFIG
    CONFIG --> BC_MAKE
    CONFIG --> RL_MAKE
    CONFIG --> EXPERT_GET
    CONFIG --> DEMO_GET
    
    BC_MAKE --> BC_TRAINER
    RL_MAKE --> RL_ALGO
    DEMO_GET --> DAGGER_TRAINER
    EXPERT_GET --> DAGGER_TRAINER
    BC_TRAINER --> DAGGER_TRAINER
    RL_ALGO --> SQIL_TRAINER
    
    BC_TRAINER --> VENV
    RL_ALGO --> VENV
    BC_TRAINER --> LOGGER
    RL_ALGO --> LOGGER
    
    BC_TRAINER --> SAVE
    RL_ALGO --> SAVE
```

Sources: [src/imitation/scripts/train_imitation.py:75-88](), [src/imitation/scripts/train_imitation.py:118-142](), [src/imitation/scripts/train_rl.py:140-145]()

The training and execution system provides a comprehensive framework for reproducible experimentation with standardized interfaces, parallel execution capabilities, and systematic result analysis across all imitation learning algorithms in the library.

---

