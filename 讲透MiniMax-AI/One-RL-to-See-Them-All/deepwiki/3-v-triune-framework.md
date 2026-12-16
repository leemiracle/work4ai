<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/One-RL-to-See-Them-All · page 3 V-Triune Framework · fetched 2026-12-14 -->

# V-Triune Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/train.sh](scripts/train.sh)
- [verl/__init__.py](verl/__init__.py)

</details>



This document provides a comprehensive overview of the V-Triune (**V**isual **Tri**ple **U**nified Rei**n**forcement L**e**arning) framework, which serves as the core unified reinforcement learning system for training Vision-Language Models (VLMs). The framework enables VLMs to jointly master both visual reasoning and perception tasks within a single training pipeline through its three-component architecture.

For specific implementation details of data formatting, see [Sample-Level Data Formatting](#3.1). For reward computation mechanics, see [Verifier-Level Reward Computation](#3.2). For monitoring and diagnostics, see [Source-Level Metric Monitoring](#3.3). For training execution details, see [Training Configuration and Execution](#6.1).

## Framework Overview

The V-Triune framework represents a unified approach to training Vision-Language Models using reinforcement learning across diverse visual tasks including mathematical reasoning, object detection, chart analysis, and puzzle solving. The system unifies these disparate task types through a three-component architecture that operates at different levels of the training pipeline.

### Core Design Principles

The framework addresses the challenge of training a single model on multiple visual task types by implementing:

| Component | Level | Purpose | Implementation |
|-----------|-------|---------|----------------|
| Sample-Level Data Formatting | Input Processing | Unifies diverse task inputs into consistent format | Data pipeline normalization |
| Verifier-Level Reward Computation | Reward Calculation | Delivers task-specific rewards via specialized verifiers | Pluggable reward system |
| Source-Level Metric Monitoring | Performance Tracking | Diagnoses performance at data-source granularity | Metrics and logging system |

**V-Triune Three-Component Architecture**
```mermaid
graph TB
    subgraph "Sample-Level Data Formatting"
        MATH_DATA["Math Tasks<br/>(equations, proofs)"]
        DET_DATA["Detection Tasks<br/>(bounding boxes)"]
        CHART_DATA["Chart Tasks<br/>(visual analysis)"]
        PUZZLE_DATA["Puzzle Tasks<br/>(reasoning)"]
        
        UNIFIED_FORMAT["Unified Data Format<br/>DataProto structure"]
        
        MATH_DATA --> UNIFIED_FORMAT
        DET_DATA --> UNIFIED_FORMAT
        CHART_DATA --> UNIFIED_FORMAT
        PUZZLE_DATA --> UNIFIED_FORMAT
    end
    
    subgraph "Verifier-Level Reward Computation"
        VERIFIER_REGISTRY["VerifierRegistry<br/>Dynamic loading"]
        MATH_VERIFIER["MathVerifyVerifier<br/>LaTeX + symbolic"]
        DET_VERIFIER["DetectionVerifier<br/>IoU + mAP"]
        BASE_VERIFIER["BaseVerifier<br/>Abstract interface"]
        
        VERIFIER_REGISTRY --> MATH_VERIFIER
        VERIFIER_REGISTRY --> DET_VERIFIER
        MATH_VERIFIER --> BASE_VERIFIER
        DET_VERIFIER --> BASE_VERIFIER
    end
    
    subgraph "Source-Level Metric Monitoring"
        SOURCE_METRICS["Source-specific metrics<br/>(per dataset/task)"]
        WANDB_LOGGING["wandb logging<br/>experiment tracking"]
        CONSOLE_LOGGING["console logging<br/>real-time monitoring"]
        
        SOURCE_METRICS --> WANDB_LOGGING
        SOURCE_METRICS --> CONSOLE_LOGGING
    end
    
    UNIFIED_FORMAT --> VERIFIER_REGISTRY
    BASE_VERIFIER --> SOURCE_METRICS
    
    style UNIFIED_FORMAT fill:#e1f5fe
    style VERIFIER_REGISTRY fill:#fff3e0
    style SOURCE_METRICS fill:#e8f5e8
```

Sources: [README.md:41-50](), [README.md:56-59]()

## Training Pipeline Integration

The V-Triune framework integrates with the VERL training system through the `main_ppo` trainer, which orchestrates the reinforcement learning process using the three-component architecture.

**V-Triune Training Pipeline Integration**
```mermaid
graph LR
    subgraph "Data Input Layer"
        TRAIN_FILES["DATA_TRAIN_FILE<br/>parquet datasets"]
        TEST_FILES["DATA_TEST_FILE<br/>evaluation datasets"]
    end
    
    subgraph "V-Triune Processing"
        SAMPLE_PROC["Sample-Level<br/>data.train_files processing"]
        VERIFIER_PROC["Verifier-Level<br/>reward_model.remote_reward"]
        SOURCE_PROC["Source-Level<br/>trainer.logger monitoring"]
    end
    
    subgraph "VERL Training Core"
        MAIN_PPO["verl.trainer.main_ppo<br/>PPO algorithm"]
        ACTOR_MODEL["actor_rollout_ref.model<br/>VLM policy"]
        ROLLOUT_ENGINE["actor_rollout_ref.rollout<br/>vllm generation"]
    end
    
    subgraph "Reward Infrastructure"
        REMOTE_REWARD["REMOTE_REWARD_JOB_ID<br/>FastAPI reward server"]
        REWARD_MANAGER["reward_model.reward_manager<br/>remote coordination"]
    end
    
    TRAIN_FILES --> SAMPLE_PROC
    TEST_FILES --> SAMPLE_PROC
    SAMPLE_PROC --> MAIN_PPO
    
    MAIN_PPO --> ACTOR_MODEL
    ACTOR_MODEL --> ROLLOUT_ENGINE
    ROLLOUT_ENGINE --> VERIFIER_PROC
    
    VERIFIER_PROC --> REMOTE_REWARD
    REMOTE_REWARD --> REWARD_MANAGER
    REWARD_MANAGER --> MAIN_PPO
    
    MAIN_PPO --> SOURCE_PROC
    
    style SAMPLE_PROC fill:#e1f5fe
    style VERIFIER_PROC fill:#fff3e0
    style SOURCE_PROC fill:#e8f5e8
```

Sources: [scripts/train.sh:90-162](), [scripts/train.sh:13-14](), [scripts/train.sh:161-162]()

## Configuration Architecture

The V-Triune framework operates through a comprehensive configuration system that manages the interaction between its three components and the underlying VERL training infrastructure.

### Data Configuration

The framework processes diverse input formats through standardized configuration parameters:

```bash
# Sample-Level Data Formatting Configuration
DATA_TRAIN_FILE="[/path/to/train_math_mmmath_3539.parquet, /path/to/train_detection_v3det_4000.parquet]"
DATA_TEST_FILE="[/path/to/test_math_megabench_237.parquet, /path/to/test_detection_coco_test_multi_2000.parquet]"
DATA_TRAIN_BATCH_SIZE="1024"
DATA_MAX_RES_LENGTH="2048"
```

### Reward System Configuration

The Verifier-Level Reward Computation integrates through remote reward server configuration:

```bash
# Verifier-Level Reward Configuration
REMOTE_REWARD_JOB_ID="j-xxxxxxxxxx|j-yyyyyyyyyy"
reward_model.reward_manager=remote
```

### Monitoring Configuration

Source-Level Metric Monitoring operates through trainer logging configuration:

```bash
# Source-Level Monitoring Configuration
TRAIN_PROJECT_NAME="v_triune"
trainer.logger=['console','wandb']
WANDB_API_KEY="your_api_key"
```

**V-Triune Configuration Flow**
```mermaid
graph TB
    subgraph "Environment Variables"
        ENV_DATA["DATA_TRAIN_FILE<br/>DATA_TEST_FILE<br/>DATA_TRAIN_BATCH_SIZE"]
        ENV_REWARD["REMOTE_REWARD_JOB_ID<br/>reward_model.reward_manager"]
        ENV_MONITOR["TRAIN_PROJECT_NAME<br/>trainer.logger<br/>WANDB_API_KEY"]
    end
    
    subgraph "Hydra Configuration"
        HYDRA_DATA["data.train_files<br/>data.test_files<br/>data.train_batch_size"]
        HYDRA_REWARD["reward_model.remote_reward_job_id<br/>reward_model.reward_manager"]
        HYDRA_MONITOR["trainer.project_name<br/>trainer.logger<br/>trainer.experiment_name"]
    end
    
    subgraph "V-Triune Components"
        COMP_SAMPLE["Sample-Level<br/>Data Formatting"]
        COMP_VERIFIER["Verifier-Level<br/>Reward Computation"]
        COMP_SOURCE["Source-Level<br/>Metric Monitoring"]
    end
    
    ENV_DATA --> HYDRA_DATA
    ENV_REWARD --> HYDRA_REWARD
    ENV_MONITOR --> HYDRA_MONITOR
    
    HYDRA_DATA --> COMP_SAMPLE
    HYDRA_REWARD --> COMP_VERIFIER
    HYDRA_MONITOR --> COMP_SOURCE
    
    style COMP_SAMPLE fill:#e1f5fe
    style COMP_VERIFIER fill:#fff3e0
    style COMP_SOURCE fill:#e8f5e8
```

Sources: [scripts/train.sh:13-14](), [scripts/train.sh:161-162](), [scripts/train.sh:150-152]()

## Component Interaction Model

The three components of V-Triune operate in a coordinated manner throughout the training process, with each component handling specific aspects of the unified training pipeline.

### Data Flow Architecture

The framework processes multi-modal inputs through a unified data flow that maintains task-specific information while enabling joint training:

**V-Triune Data Flow and Component Interaction**
```mermaid
sequenceDiagram
    participant DataLoader as "Data Loader<br/>(Sample-Level)"
    participant MainPPO as "main_ppo trainer<br/>(Training Loop)"
    participant ActorModel as "actor_rollout_ref.model<br/>(VLM Policy)"
    participant RewardServer as "Remote Reward Server<br/>(Verifier-Level)"
    participant MetricLogger as "trainer.logger<br/>(Source-Level)"
    
    DataLoader->>MainPPO: "Load unified data format<br/>from DATA_TRAIN_FILE"
    MainPPO->>ActorModel: "Generate rollouts for batch"
    ActorModel->>RewardServer: "Send responses for verification<br/>via REMOTE_REWARD_JOB_ID"
    
    Note over RewardServer: "Task-specific verification<br/>(Math, Detection, etc.)"
    
    RewardServer->>MainPPO: "Return computed rewards<br/>per task type"
    MainPPO->>ActorModel: "Update policy using PPO<br/>with task-specific rewards"
    MainPPO->>MetricLogger: "Log source-level metrics<br/>to wandb and console"
    
    Note over MetricLogger: "Track performance by<br/>data source and task type"
```

### Training Loop Integration

The V-Triune components integrate seamlessly with the PPO training algorithm through the `verl.trainer.main_ppo` module:

| Training Phase | Sample-Level | Verifier-Level | Source-Level |
|----------------|--------------|----------------|--------------|
| Data Loading | Unified format parsing | N/A | N/A |
| Rollout Generation | Batch processing | N/A | N/A |
| Reward Computation | N/A | Task-specific verification | N/A |
| Policy Update | N/A | Reward integration | N/A |
| Metric Logging | N/A | N/A | Source-specific tracking |

Sources: [scripts/train.sh:90-162](), [verl/__init__.py:22]()

## Implementation Architecture

The V-Triune framework is implemented as part of the VERL package, with core functionality distributed across the training pipeline and reward infrastructure.

### Core Module Structure

The framework leverages the VERL protocol and training infrastructure:

```python
# Core VERL imports that support V-Triune
from verl.protocol import DataProto           # Sample-Level data formatting
from verl.trainer.main_ppo import main_ppo    # Training orchestration
```

### Distributed Training Support

V-Triune operates in distributed environments using Ray for orchestration and FSDP for model parallelism:

```bash
# Distributed configuration for V-Triune
NUM_NODES=2
GPUS_PER_NODE=8
trainer.n_gpus_per_node=$GPUS_PER_NODE
trainer.nnodes=$NUM_NODES
```

**V-Triune Distributed Architecture**
```mermaid
graph TB
    subgraph "Ray Cluster"
        RAY_HEAD["Ray Head Node<br/>Orchestration"]
        RAY_WORKER1["Ray Worker 1<br/>GPU compute"]
        RAY_WORKER2["Ray Worker N<br/>GPU compute"]
    end
    
    subgraph "V-Triune Components per Node"
        SAMPLE_DIST["Sample-Level<br/>Distributed data loading"]
        VERIFIER_DIST["Verifier-Level<br/>Remote reward calls"]
        SOURCE_DIST["Source-Level<br/>Distributed metrics"]
    end
    
    subgraph "Model Parallelism"
        FSDP_ACTOR["FSDP Actor Model<br/>Sharded across GPUs"]
        VLLM_ROLLOUT["vLLM Rollout Engine<br/>Tensor parallelism"]
    end
    
    RAY_HEAD --> RAY_WORKER1
    RAY_HEAD --> RAY_WORKER2
    
    RAY_WORKER1 --> SAMPLE_DIST
    RAY_WORKER2 --> SAMPLE_DIST
    
    SAMPLE_DIST --> FSDP_ACTOR
    FSDP_ACTOR --> VLLM_ROLLOUT
    VLLM_ROLLOUT --> VERIFIER_DIST
    VERIFIER_DIST --> SOURCE_DIST
    
    style SAMPLE_DIST fill:#e1f5fe
    style VERIFIER_DIST fill:#fff3e0
    style SOURCE_DIST fill:#e8f5e8
```

Sources: [scripts/train.sh:5-8](), [scripts/train.sh:153-154](), [verl/__init__.py:22]()

---

