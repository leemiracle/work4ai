<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ibc · page 5 Training and Evaluation · fetched 2026-11-24 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/policy_eval.py](data/policy_eval.py)
- [docs/particle_langevin_10000.gif](docs/particle_langevin_10000.gif)
- [docs/particle_mse_10000.gif](docs/particle_mse_10000.gif)
- [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh](ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh)
- [ibc/configs/particle/collect_data.sh](ibc/configs/particle/collect_data.sh)
- [ibc/configs/particle/run_mlp_ebm_langevin.sh](ibc/configs/particle/run_mlp_ebm_langevin.sh)

</details>



This document describes the training and evaluation workflows in the IBC system, covering how to run experiments, collect training data, and evaluate trained policies. This includes the orchestration scripts, data collection pipelines, and evaluation metrics used throughout the system.

For detailed information about specific training scripts and entry points, see [Training Scripts and Entry Points](#5.1). For data collection and policy evaluation specifics, see [Data Collection and Policy Evaluation](#5.2). For data processing and normalization details, see [Data Processing Pipeline](#5.3).

## Training and Evaluation Overview

The IBC training and evaluation system follows a three-phase workflow: data collection using oracle policies, model training with various behavioral cloning approaches, and policy evaluation in the target environments.

```mermaid
flowchart TD
    subgraph "Phase 1: Data Collection"
        A["`**Oracle Policies**
        OrientedPushOracle
        ReachOracle
        ParticleOracle`"] --> B["`**policy_eval.py**
        Episode Collection`"]
        B --> C["`**TFRecord Storage**
        *.tfrecord files`"]
    end
    
    subgraph "Phase 2: Training"
        D["`**Shell Scripts**
        run_*.sh`"] --> E["`**train_eval.py**
        Training Orchestrator`"]
        F["`**Gin Configs**
        *.gin files`"] --> E
        C --> E
        E --> G["`**Agent Training**
        ImplicitBCAgent
        MseBehavioralCloningAgent
        MdnBehavioralCloningAgent`"]
    end
    
    subgraph "Phase 3: Evaluation"
        G --> H["`**Trained Policy**
        SavedModelPyTFEagerPolicy`"]
        H --> I["`**policy_eval.py**
        Policy Evaluation`"]
        I --> J["`**Metrics & Videos**
        Success Rate, MP4s`"]
    end
```

Sources: [data/policy_eval.py:1-254](), [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:1-17](), [ibc/configs/particle/run_mlp_ebm_langevin.sh:1-14]()

## Training Execution Flow

Training experiments are typically launched through shell scripts that invoke `train_eval.py` with appropriate gin configuration files. The system supports multiple environments and agent types through a unified interface.

```mermaid
flowchart LR
    subgraph "Entry Points"
        A["`**run_mlp_ebm_langevin.sh**
        Particle Environment`"]
        B["`**run_mlp_ebm_langevin_best.sh**
        D4RL Environment`"]
    end
    
    subgraph "Configuration System"
        C["`**Gin Files**
        mlp_ebm_langevin.gin
        mlp_ebm_langevin_best.gin`"]
        D["`**CLI Parameters**
        --task, --tag, --gin_bindings`"]
    end
    
    subgraph "Training Core"
        E["`**train_eval.py**
        Main Training Loop`"]
        F["`**Agent Selection**
        Based on gin config`"]
        G["`**Dataset Loading**
        TFRecord parsing`"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    E --> G
```

Sources: [ibc/configs/particle/run_mlp_ebm_langevin.sh:5-13](), [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:5-15]()

## Policy Evaluation System

The `policy_eval.py` script serves as the central evaluation engine, supporting both oracle policy data collection and trained policy assessment. It provides a unified interface for different policy types and evaluation scenarios.

### Evaluation Workflow

```mermaid
graph TD
    subgraph "Policy Types"
        A["`**SavedModelPyTFEagerPolicy**
        Trained IBC models`"]
        B["`**RandomPyPolicy**
        Baseline comparison`"]
        C["`**Oracle Policies**
        Expert demonstrations`"]
    end
    
    subgraph "Environment Setup"
        D["`**suite_gym.load()**
        Environment loading`"]
        E["`**Wrappers**
        FlattenObservationsWrapper
        HistoryWrapper`"]
    end
    
    subgraph "Evaluation Loop"
        F["`**PyDriver**
        Episode execution`"]
        G["`**Metrics Collection**
        AverageReturnMetric
        AverageEpisodeLengthMetric
        Environment-specific metrics`"]
        H["`**Observers**
        TFRecordObserver
        Video recording`"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    F --> G
    F --> H
```

Sources: [data/policy_eval.py:84-197](), [data/policy_eval.py:142-163](), [data/policy_eval.py:164-197]()

### Policy Evaluation Parameters

The evaluation system supports comprehensive configuration through command-line flags:

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `task` | enum | Environment task to evaluate | `REACH`, `PUSH`, `PARTICLE` |
| `num_episodes` | int | Number of evaluation episodes | `5` (default) |
| `policy` | enum | Static policy type | `oracle_push`, `random` |
| `saved_model_path` | string | Path to trained model | `/path/to/saved_model` |
| `checkpoint_path` | string | Model checkpoint path | `/path/to/checkpoint` |
| `dataset_path` | string | Output TFRecord path | `/path/to/dataset.tfrecord` |
| `video` | bool | Enable video recording | `True`/`False` |
| `replicas` | int | Parallel evaluation workers | `10` |

Sources: [data/policy_eval.py:45-82]()

## Data Collection for Training

Data collection uses oracle policies to generate expert demonstrations. The system supports parallel data collection through multiple replicas for efficient dataset generation.

### Oracle Policy Data Collection

```mermaid
flowchart TD
    subgraph "Oracle Policy Selection"
        A["`**Task Type**
        PARTICLE, REACH, PUSH`"] --> B{"`**Policy Mapping**`"}
        B -->|PARTICLE| C["`**ParticleOracle**
        particle_green_then_blue`"]
        B -->|REACH/PUSH| D["`**get_oracle_module.get_oracle()**
        Task-specific oracle`"]
    end
    
    subgraph "Parallel Collection"
        E["`**Replicas Configuration**
        --replicas=10`"] --> F["`**multiprocessing.Process**
        Parallel workers`"]
        F --> G["`**TFRecordObserver**
        Dataset writing`"]
    end
    
    subgraph "Output"
        H["`**Split Datasets**
        dataset_0.tfrecord
        dataset_1.tfrecord
        ...`"]
    end
    
    C --> F
    D --> F
    G --> H
```

Sources: [data/policy_eval.py:149-162](), [data/policy_eval.py:205-232](), [ibc/configs/particle/collect_data.sh:3-11]()

## Evaluation Metrics and Monitoring

The evaluation system collects comprehensive metrics including environment-specific success criteria and general performance indicators.

### Metrics Collection System

```mermaid
graph LR
    subgraph "Standard Metrics"
        A["`**AverageReturnMetric**
        Episode rewards`"]
        B["`**AverageEpisodeLengthMetric**
        Episode duration`"]
    end
    
    subgraph "Environment Metrics"
        C["`**env.get_metrics()**
        Task-specific metrics`"]
        D["`**Success Rate**
        Task completion`"]
    end
    
    subgraph "Output Formats"
        E["`**Console Logging**
        Real-time feedback`"]
        F["`**Video Recording**
        MP4 visualization`"]
        G["`**Image Saving**
        Trajectory plots`"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    C --> F
    C --> G
```

Sources: [data/policy_eval.py:164-177](), [data/policy_eval.py:125-137](), [data/policy_eval.py:173-177]()

## Video and Visualization

The system supports comprehensive visualization capabilities for policy analysis and debugging.

### Video Recording Configuration

The evaluation script automatically generates videos when the `--video` flag is enabled, with intelligent path generation based on policy type:

- **Trained models**: `{policy_name}_{checkpoint_ref}vid.mp4`
- **Static policies**: `{policy_name}/vid.mp4`
- **Particle visualization**: Special image saving for trajectory analysis

Sources: [data/policy_eval.py:125-137](), [data/policy_eval.py:173-177]()

## Integration with Training Pipeline

The evaluation system integrates seamlessly with the training pipeline, supporting both data collection for training and evaluation of trained models.

### End-to-End Workflow

```mermaid
sequenceDiagram
    participant S as "Shell Script"
    participant T as "train_eval.py"
    participant P as "policy_eval.py"
    participant E as "Environment"
    
    Note over S,E: Data Collection Phase
    S->>P: Execute with oracle policy
    P->>E: Run episodes with oracle
    E-->>P: Episode data
    P-->>S: TFRecord dataset
    
    Note over S,E: Training Phase
    S->>T: Execute with dataset path
    T->>T: Load TFRecord data
    T->>T: Train IBC agent
    T-->>S: Saved model + checkpoint
    
    Note over S,E: Evaluation Phase
    S->>P: Execute with saved model
    P->>E: Run episodes with trained policy
    E-->>P: Episode data + metrics
    P-->>S: Evaluation results + videos
```

Sources: [ibc/configs/particle/collect_data.sh:3-11](), [ibc/configs/particle/run_mlp_ebm_langevin.sh:5-13](), [data/policy_eval.py:234-249]()

---

