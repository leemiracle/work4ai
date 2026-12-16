<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/One-RL-to-See-Them-All · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [MiniMax-One-RL-to-See-Them-All-v250531.pdf](MiniMax-One-RL-to-See-Them-All-v250531.pdf)
- [README.md](README.md)
- [assets/main-figure.png](assets/main-figure.png)
- [assets/main-framework.png](assets/main-framework.png)

</details>



This document provides a comprehensive overview of the **V-Triune** (Visual Triple Unified Reinforcement Learning) framework - a unified RL system designed to advance Vision-Language Models (VLMs) by enabling them to jointly learn visual reasoning and perception tasks within a single training pipeline.

V-Triune addresses the challenge of training VLMs across diverse visual tasks by providing three complementary components: Sample-Level Data Formatting, Verifier-Level Reward Computation, and Source-Level Metric Monitoring. The system produces Orsta models that demonstrate significant performance improvements across multiple visual reasoning and perception benchmarks.

For specific installation and setup instructions, see [Getting Started](#2). For detailed technical implementation of individual components, see [V-Triune Framework](#3), [Reward System](#4), and [Model Infrastructure](#5).

## System Architecture Overview

The V-Triune framework operates as a distributed system with multiple interconnected components working together to train high-performance vision-language models.

**V-Triune System Architecture**
```mermaid
graph TB
    subgraph "Core Framework"
        VTriune[V-Triune Core<br/>"Sample + Verifier + Source Level"]
        DataFormat["Sample-Level Data Formatting<br/>Unified Multi-Task Input"]
        RewardComp["Verifier-Level Reward Computation<br/>Specialized Task Verifiers"]
        MetricMon["Source-Level Metric Monitoring<br/>Data Source Diagnostics"]
    end
    
    subgraph "Training Infrastructure"
        PPO["PPO Training Pipeline<br/>verl.trainer.main_ppo"]
        RayCluster["Ray Distributed Cluster<br/>Multi-Node GPU Training"]
        DataLoader["Data Processing<br/>Orsta-Data-47k Parquet Files"]
    end
    
    subgraph "Reward Infrastructure"
        RewardServer["Reward Server<br/>FastAPI Service"]
        MathVerifier["MathVerifyVerifier<br/>LaTeX + Symbolic Verification"]
        DetVerifier["DetectionVerifier<br/>IoU + COCO Evaluation"]
        BaseVerifier["BaseVerifier<br/>Abstract Interface"]
    end
    
    subgraph "Model System"
        VERLModels["VERL Model System<br/>Distributed LLM Framework"]
        QwenVL["Qwen2.5-VL Models<br/>7B to 32B Parameters"]
        ModelMerger["Model Conversion<br/>FSDP/Megatron → HuggingFace"]
    end
    
    VTriune --> DataFormat
    VTriune --> RewardComp
    VTriune --> MetricMon
    
    DataFormat --> PPO
    PPO --> RayCluster
    PPO --> DataLoader
    
    RewardComp --> RewardServer
    RewardServer --> MathVerifier
    RewardServer --> DetVerifier
    MathVerifier --> BaseVerifier
    DetVerifier --> BaseVerifier
    
    PPO --> VERLModels
    VERLModels --> QwenVL
    VERLModels --> ModelMerger
    
    RayCluster --> RewardServer
```

Sources: [README.md:30-50](), [README.md:52-60]()

## Core Components

V-Triune consists of three primary architectural layers that work together to enable unified training across diverse visual tasks.

**V-Triune Component Integration**
```mermaid
graph LR
    subgraph "Input Layer"
        MathData["Math Tasks<br/>train_math_mmmath_3539.parquet"]
        DetData["Detection Tasks<br/>train_detection_v3det_4000.parquet"]
        ChartData["Chart Tasks<br/>train_chart_chartqapro_498.parquet"]
        SciData["Science Tasks<br/>train_science_*.parquet"]
    end
    
    subgraph "Sample Level"
        Formatter["Data Formatter<br/>Unified Input Structure"]
        Tokenizer["Multi-Modal Tokenization<br/>Text + Vision Encoding"]
    end
    
    subgraph "Verifier Level"
        Registry["Verifier Registry<br/>Dynamic Verifier Loading"]
        MathVer["MathVerifyVerifier<br/>Symbolic Math Checking"]
        DetVer["DetectionVerifier<br/>Bounding Box IoU"]
        FormatVer["Format Verifiers<br/>Structure Validation"]
    end
    
    subgraph "Source Level"
        SourceMetrics["Source-Level Monitoring<br/>Per-Dataset Performance"]
        TaskMetrics["Task-Level Tracking<br/>Reasoning vs Perception"]
        ProgressDiag["Progress Diagnostics<br/>Learning Curve Analysis"]
    end
    
    MathData --> Formatter
    DetData --> Formatter
    ChartData --> Formatter
    SciData --> Formatter
    
    Formatter --> Tokenizer
    
    Tokenizer --> Registry
    Registry --> MathVer
    Registry --> DetVer
    Registry --> FormatVer
    
    MathVer --> SourceMetrics
    DetVer --> TaskMetrics
    FormatVer --> ProgressDiag
```

Sources: [README.md:41](), [README.md:147-173]()

### Sample-Level Data Formatting

The Sample-Level component unifies diverse task inputs into a consistent format that enables multi-task training. It processes data from different visual reasoning and perception tasks into standardized conversation formats.

| Component | Function | Data Types |
|-----------|----------|------------|
| **Data Loader** | Parquet file processing | Math, Detection, Chart, Science |
| **Format Unifier** | Conversation structure | Question-Answer pairs |
| **Multi-Modal Encoder** | Vision-Language integration | Images + Text prompts |

### Verifier-Level Reward Computation

The Verifier-Level component provides specialized reward computation through task-specific verifiers. Each verifier implements custom logic for evaluating model outputs against ground truth.

| Verifier Type | Purpose | Evaluation Method |
|---------------|---------|-------------------|
| **MathVerifyVerifier** | Mathematical reasoning | Symbolic computation + LaTeX parsing |
| **DetectionVerifier** | Object detection | IoU computation + COCO metrics |
| **BaseVerifier** | Common interface | Abstract verification framework |

### Source-Level Metric Monitoring

The Source-Level component provides diagnostic capabilities to monitor training progress across different data sources and task types, enabling fine-grained analysis of model performance.

## Training Pipeline Integration

The V-Triune framework integrates with a distributed PPO training pipeline that coordinates across multiple system components.

**Training Pipeline Data Flow**
```mermaid
sequenceDiagram
    participant TrainScript as "scripts/train.sh"
    participant PPOTrainer as "verl.trainer.main_ppo"
    participant RayCluster as "Ray Distributed Cluster"
    participant RewardAPI as "FastAPI Reward Server"
    participant DataFiles as "Orsta-Data-47k/*.parquet"
    participant ModelSys as "VERL Model System"
    
    TrainScript->>PPOTrainer: "Launch Training with Config"
    PPOTrainer->>RayCluster: "Initialize Distributed Workers"
    PPOTrainer->>DataFiles: "Load Training Data"
    PPOTrainer->>ModelSys: "Initialize Actor/Critic Models"
    
    loop Training Loop
        PPOTrainer->>ModelSys: "Generate Response Rollouts"
        PPOTrainer->>RewardAPI: "POST /judge with responses"
        RewardAPI->>RewardAPI: "Run Task-Specific Verifiers"
        RewardAPI-->>PPOTrainer: "Return Computed Rewards"
        PPOTrainer->>ModelSys: "Update Policy via PPO"
        PPOTrainer->>PPOTrainer: "Log Metrics to WandB"
    end
    
    PPOTrainer->>ModelSys: "Save Model Checkpoints"
```

Sources: [README.md:233-296](), [README.md:204-226]()

## Key Technical Capabilities

V-Triune provides several innovative technical capabilities that enable unified training across diverse visual tasks:

### Dynamic IoU Reward Mechanism
The system implements an adaptive IoU reward mechanism for visual perception tasks that provides progressive feedback during training. This mechanism dynamically adjusts reward thresholds based on training progress.

### Distributed Model Parallelism
Integration with the VERL model system enables distributed training across multiple GPUs and nodes using techniques like FSDP (Fully Sharded Data Parallel) and tensor parallelism.

### Multi-Task Reward Aggregation
The reward system supports simultaneous evaluation across multiple task types within single training batches, enabling joint optimization across reasoning and perception objectives.

### Containerized Deployment
The entire system is containerized using Docker, with separate containers for training (`v_triune`) and reward computation (`reward_server`), enabling scalable deployment across different infrastructure environments.

## Performance and Results

The Orsta models trained using V-Triune demonstrate substantial performance improvements across diverse visual tasks. Key results include up to +14.1% improvement on MEGA-Bench Core benchmark, with models ranging from 7B to 32B parameters showing consistent gains across both visual reasoning and perception tasks.

Sources: [README.md:64-80](), [README.md:54-59]()

---

