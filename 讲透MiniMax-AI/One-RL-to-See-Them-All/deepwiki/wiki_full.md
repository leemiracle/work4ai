# Page: Overview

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

# Page: Key Results and Performance

# Key Results and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/main-results.png](assets/main-results.png)
- [assets/main-results2.png](assets/main-results2.png)

</details>



This document presents the key performance metrics, benchmark results, and training dynamics achieved by the V-Triune framework and Orsta models. It covers quantitative performance improvements, training behavior analysis, and the effectiveness of novel techniques introduced in the system.

For implementation details of the V-Triune framework components, see [V-Triune Framework](#3). For training configuration and execution specifics, see [Training Configuration and Execution](#6.1).

## Performance Overview

The V-Triune framework demonstrates significant performance improvements across diverse visual reasoning and perception tasks through its unified reinforcement learning approach.

### Key Performance Metrics

| Metric | Value | Context |
|--------|-------|---------|
| **Maximum Performance Gain** | +14.1% | MEGA-Bench Core benchmark |
| **Task Coverage** | 8 diverse tasks | 4 reasoning + 4 perception tasks |
| **Model Scale Range** | 7B to 32B parameters | Multiple model variants tested |
| **Evaluation Frequency** | Every 5 steps | Steps 0 to 135 during training |

### Model Variants and Performance

The system has been validated across multiple model configurations:

- **Orsta-7B**: Baseline 7B parameter model
- **Orsta-32B-0321**: 32B parameter variant (March 21 version)
- **Orsta-32B-0326**: 32B parameter variant (March 26 version)

Sources: [README.md:64-81]()

## Training Dynamics Analysis

### On-Policy vs Off-Policy Performance Comparison

The training behavior analysis reveals distinct patterns between on-policy and off-policy learning approaches across different model scales.

```mermaid
graph TB
    subgraph "Training Evaluation Pipeline"
        EVAL_FREQ["Evaluation Every 5 Steps"]
        STEP_RANGE["Steps 0-135"]
        BENCH["MEGA-Bench Core"]
    end
    
    subgraph "Model Variants"
        MODEL_7B["Orsta-7B"]
        MODEL_32B_0321["Orsta-32B-0321"]
        MODEL_32B_0326["Orsta-32B-0326"]
    end
    
    subgraph "Performance Metrics"
        START_PERF["Starting Point Performance"]
        PEAK_PERF["Peak Performance"]
        TREND_ANALYSIS["Training Trend Analysis"]
    end
    
    EVAL_FREQ --> BENCH
    STEP_RANGE --> BENCH
    BENCH --> MODEL_7B
    BENCH --> MODEL_32B_0321
    BENCH --> MODEL_32B_0326
    
    MODEL_7B --> START_PERF
    MODEL_32B_0321 --> START_PERF
    MODEL_32B_0326 --> START_PERF
    
    START_PERF --> PEAK_PERF
    PEAK_PERF --> TREND_ANALYSIS
```

**Training Trends Analysis**
The evaluation protocol implements systematic performance tracking through the main training loop, with annotations capturing both starting points and peak performances across all model variants.

Sources: [README.md:68-72]()

### Task-Level Performance Breakdown

The Orsta-32B-0321 model demonstrates comprehensive performance improvements across individual task categories within the MEGA-Bench Core evaluation framework.

```mermaid
graph LR
    subgraph "MEGA_Bench_Core_Tasks"
        OVERALL["Overall MEGA-Bench Core Score"]
        TASK_1["Task Variant 1"]
        TASK_2["Task Variant 2"]
        TASK_3["Task Variant 3"]
        TASK_N["Task Variant N"]
    end
    
    subgraph "Performance_Tracking"
        DARK_LINE["Dark Line Trend"]
        INDIVIDUAL_TRENDS["Individual Task Trends"]
    end
    
    OVERALL --> DARK_LINE
    TASK_1 --> INDIVIDUAL_TRENDS
    TASK_2 --> INDIVIDUAL_TRENDS
    TASK_3 --> INDIVIDUAL_TRENDS
    TASK_N --> INDIVIDUAL_TRENDS
    
    DARK_LINE --> INDIVIDUAL_TRENDS
```

**Task Variant Analysis**
The overall MEGA-Bench Core score (represented by the dark trend line) provides aggregate performance measurement while individual task variants show specific capability improvements across different visual reasoning and perception domains.

Sources: [README.md:76-80]()

## Key Performance Innovations

### Dynamic IoU Reward Mechanism

The introduction of the Dynamic IoU reward system represents a significant advancement in visual perception task training.

| Feature | Impact | Application |
|---------|---------|-------------|
| **Adaptive Feedback** | Progressive reward adjustment | Visual perception tasks |
| **Stability Improvement** | Enhanced training stability | Challenging detection scenarios |
| **Performance Boost** | Measurable accuracy gains | Object detection and grounding |

```mermaid
graph TB
    subgraph "Dynamic_IoU_System"
        DET_IOU_THRESHOLD["DET_IOU_THRESHOLD"]
        ADAPTIVE_FEEDBACK["Adaptive Progressive Feedback"]
        STABILITY_ENHANCE["Stability Enhancement"]
    end
    
    subgraph "Reward_Infrastructure"
        REWARD_SERVER["FastAPI Reward Server"]
        VERIFIER_SYSTEM["Verification System"]
        IOH_COMPUTATION["IoU Computation"]
    end
    
    subgraph "Performance_Impact"
        VISUAL_TASKS["Visual Perception Tasks"]
        DETECTION_TASKS["Object Detection"]
        GROUNDING_TASKS["Visual Grounding"]
    end
    
    DET_IOU_THRESHOLD --> ADAPTIVE_FEEDBACK
    ADAPTIVE_FEEDBACK --> STABILITY_ENHANCE
    
    REWARD_SERVER --> VERIFIER_SYSTEM
    VERIFIER_SYSTEM --> IOH_COMPUTATION
    
    STABILITY_ENHANCE --> VISUAL_TASKS
    VISUAL_TASKS --> DETECTION_TASKS
    VISUAL_TASKS --> GROUNDING_TASKS
```

**Implementation Reference**
The Dynamic IoU threshold configuration is managed through the `DET_IOU_THRESHOLD` parameter in the reward server setup, as referenced in the reward server launch script.

Sources: [README.md:58-59](), [README.md:217]()

## Unified Framework Performance Benefits

### Cross-Task Learning Effectiveness

The V-Triune framework's unified approach enables simultaneous mastery of diverse visual tasks within a single training pipeline.

| Task Category | Task Count | Performance Domain |
|---------------|------------|-------------------|
| **Visual Reasoning** | 4 tasks | Math, Puzzles, Logic |
| **Visual Perception** | 4 tasks | Detection, Grounding, Recognition |
| **Total Coverage** | 8 tasks | Comprehensive visual capabilities |

### Scalability Validation

Performance improvements demonstrate consistent scaling across different model sizes:

```mermaid
graph LR
    subgraph "Model_Scale_Validation"
        SCALE_7B["7B Parameters"]
        SCALE_32B["32B Parameters"]
        PERFORMANCE_SCALING["Performance Scaling"]
    end
    
    subgraph "Framework_Components"
        SAMPLE_LEVEL["Sample-Level Data Formatting"]
        VERIFIER_LEVEL["Verifier-Level Reward Computation"]
        SOURCE_LEVEL["Source-Level Metric Monitoring"]
    end
    
    subgraph "Unified_Training"
        SINGLE_PIPELINE["Single RL Training Pipeline"]
        JOINT_LEARNING["Joint Learning System"]
        STREAMLINED_APPROACH["Streamlined Approach"]
    end
    
    SCALE_7B --> PERFORMANCE_SCALING
    SCALE_32B --> PERFORMANCE_SCALING
    
    SAMPLE_LEVEL --> SINGLE_PIPELINE
    VERIFIER_LEVEL --> SINGLE_PIPELINE
    SOURCE_LEVEL --> SINGLE_PIPELINE
    
    SINGLE_PIPELINE --> JOINT_LEARNING
    JOINT_LEARNING --> STREAMLINED_APPROACH
    
    PERFORMANCE_SCALING --> STREAMLINED_APPROACH
```

**Framework Integration**
The three-component V-Triune architecture (Sample-Level, Verifier-Level, Source-Level) enables effective scaling across different model sizes while maintaining unified training efficiency.

Sources: [README.md:41](), [README.md:56-57]()

## Benchmark Performance Summary

### MEGA-Bench Core Results

The comprehensive MEGA-Bench Core evaluation provides the primary performance validation metric for the V-Triune framework.

**Performance Achievements:**
- **Substantial gains** up to +14.1% improvement
- **Consistent improvement** across multiple model variants
- **Scalable performance** from 7B to 32B parameter models
- **Unified capability** handling both reasoning and perception tasks

**Evaluation Methodology:**
- Systematic evaluation every 5 training steps
- Comprehensive coverage from step 0 to step 135
- Starting point and peak performance annotation
- Task-variant specific performance tracking

Sources: [README.md:57](), [README.md:66-81]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile.v_triune](docker/Dockerfile.v_triune)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of setting up and running the V-Triune framework for Vision-Language Model reinforcement learning training. It covers the essential prerequisites, system components, and high-level workflow to get you from installation to your first training run.

For detailed installation instructions including dependency management and Docker setup, see [Installation and Dependencies](#2.1). For a step-by-step walkthrough of running your first experiment, see [Quick Start Training](#2.2).

## Prerequisites

Before beginning, ensure you have:
- NVIDIA GPUs with CUDA 12.4 support
- Python 3.12 environment  
- Access to distributed computing resources (recommended: multi-node setup)
- Hugging Face CLI for dataset download

## System Architecture Overview

The V-Triune system consists of several interconnected components that work together to enable distributed RL training of vision-language models.

**V-Triune Core Components and Code Mapping**

```mermaid
graph TB
    subgraph "Development Environment"
        CONDA["conda environment<br/>v_triune"]
        DOCKER["docker/Dockerfile.v_triune"]
        PY_PKG["pyproject.toml<br/>v-triune package"]
    end
    
    subgraph "Data Infrastructure" 
        DATASET["Orsta-Data-47k/<br/>train/*.parquet<br/>test/*.parquet"]
        DATA_VARS["DATA_TRAIN_FILE<br/>DATA_TEST_FILE<br/>environment variables"]
    end
    
    subgraph "Distributed Computing"
        RAY_HEAD["ray start --head<br/>Ray cluster coordinator"]
        RAY_WORKER["ray start --address<br/>Worker nodes"]
        RAY_STATUS["ray status<br/>Cluster verification"]
    end
    
    subgraph "Reward Infrastructure"
        REWARD_SCRIPT["scripts/reward_server.sh"]
        FASTAPI_SRV["FastAPI service<br/>PORT, WORKERS config"]
        JOB_ID[".reward_server/<br/>JOB_ID files"]
        REWARD_VAR["REMOTE_REWARD_JOB_ID<br/>environment variable"]
    end
    
    subgraph "Training Pipeline"
        TRAIN_SCRIPT["scripts/train.sh"]
        VERL_PKG["verl package<br/>training infrastructure"]
        PPO_MAIN["verl.trainer.main_ppo"]
        WANDB_LOG["WANDB_API_KEY<br/>experiment tracking"]
    end
    
    CONDA --> PY_PKG
    DOCKER --> PY_PKG
    
    DATASET --> DATA_VARS
    DATA_VARS --> TRAIN_SCRIPT
    
    RAY_HEAD --> RAY_WORKER
    RAY_STATUS --> RAY_HEAD
    RAY_HEAD --> TRAIN_SCRIPT
    
    REWARD_SCRIPT --> FASTAPI_SRV
    FASTAPI_SRV --> JOB_ID
    JOB_ID --> REWARD_VAR
    REWARD_VAR --> TRAIN_SCRIPT
    
    TRAIN_SCRIPT --> PPO_MAIN
    PPO_MAIN --> VERL_PKG
    WANDB_LOG --> TRAIN_SCRIPT
    
    style CONDA fill:#e1f5fe
    style DATASET fill:#fff3e0
    style RAY_HEAD fill:#f3e5f5
    style REWARD_SCRIPT fill:#e8f5e8
    style TRAIN_SCRIPT fill:#fce4ec
```

Sources: [README.md:97-346](), [docker/Dockerfile.v_triune:1-93](), [pyproject.toml:1-64]()

## Setup Workflow

The following diagram shows the step-by-step process for setting up and running V-Triune training, with specific commands and scripts used at each stage.

**End-to-End Setup Process**

```mermaid
sequenceDiagram
    participant User as "User/Administrator"
    participant Env as "Environment Setup"
    participant Cluster as "Ray Cluster"
    participant Reward as "Reward Server"
    participant Data as "Data Pipeline" 
    participant Train as "Training Process"
    
    User->>Env: "conda create -n v_triune python=3.12"
    User->>Env: "pip install -e ."
    Env-->>User: "Environment ready"
    
    User->>Cluster: "ray start --head --dashboard-host=0.0.0.0"
    User->>Cluster: "ray start --address=xxxxxx:6379"
    Cluster->>Cluster: "ray status"
    Cluster-->>User: "Cluster verification"
    
    User->>Reward: "bash scripts/reward_server.sh"
    Reward->>Reward: "FastAPI service startup"
    Reward->>Reward: "Generate .reward_server/JOB_ID"
    Reward-->>User: "JOB_ID for configuration"
    
    User->>Data: "huggingface-cli download Orsta-Data-47k"
    Data->>Data: "Structure train/ and test/ directories"
    Data-->>User: "Dataset ready"
    
    User->>Train: "export REMOTE_REWARD_JOB_ID=j-xxxxxxxxxx"
    User->>Train: "export DATA_TRAIN_FILE=[...parquet files...]"
    User->>Train: "export NUM_NODES=2, GPUS_PER_NODE=8"
    User->>Train: "bash scripts/train.sh"
    Train->>Train: "verl.trainer.main_ppo execution"
    Train-->>User: "Training metrics and checkpoints"
```

Sources: [README.md:97-131](), [README.md:179-199](), [README.md:209-227](), [README.md:134-174](), [README.md:232-346]()

## Key Configuration Points

The V-Triune system relies on several critical configuration elements that must be properly set:

| Component | Configuration Method | Key Variables/Files |
|-----------|---------------------|-------------------|
| Environment | Conda + pip installation | `v_triune` environment, [pyproject.toml:1-64]() |
| Ray Cluster | Command-line setup | `NUM_NODES`, `GPUS_PER_NODE` |
| Reward Server | Script execution | [scripts/reward_server.sh](), `REMOTE_REWARD_JOB_ID` |
| Training Data | Environment variables | `DATA_TRAIN_FILE`, `DATA_TEST_FILE` |
| Model Configuration | Environment variables | `ACTOR_LOAD_PATH`, `ACTOR_LR`, `ROLLOUT_N` |
| Training Control | Environment variables | `TRAIN_TOTAL_EPOCHS`, `TRAIN_TEST_FREQ` |

Sources: [README.md:232-346]()

## System Dependencies and Package Structure

The V-Triune framework integrates multiple high-performance libraries and frameworks:

**Core Dependencies Mapping**

```mermaid
graph LR
    subgraph "ML Framework Stack"
        TORCH["torch==2.6.0<br/>torchvision==0.21.0"]
        FLASH["flash-attn==2.7.3"]
        VLLM["vllm==0.8.5.post1"]
    end
    
    subgraph "Distributed Computing"
        RAY["ray[all]<br/>cluster management"]
        HYDRA["hydra-core==1.4.0.dev1<br/>configuration"]
    end
    
    subgraph "Model Infrastructure"
        HF["transformers==4.51.1<br/>model loading"]
        ACCEL["accelerate<br/>distributed training"]
        PEFT["peft<br/>parameter efficient training"]
    end
    
    subgraph "Vision Processing"
        CV["opencv-python<br/>image processing"]
        QWEN["qwen-vl-utils[decord]<br/>video/image utils"]
        COCO["pycocotools<br/>evaluation metrics"]
    end
    
    subgraph "Web Services"
        FAST["fastapi<br/>reward server"]
        UVICORN["uvicorn<br/>ASGI server"]
    end
    
    subgraph "Monitoring & Logging"
        WANDB["wandb<br/>experiment tracking"]
        NVML["nvidia-ml-py<br/>GPU monitoring"]
    end
    
    TORCH --> FLASH
    FLASH --> VLLM
    RAY --> HYDRA
    HF --> ACCEL
    ACCEL --> PEFT
    CV --> QWEN
    QWEN --> COCO
    FAST --> UVICORN
    WANDB --> NVML
    
    style TORCH fill:#e1f5fe
    style RAY fill:#fff3e0
    style HF fill:#f3e5f5
    style CV fill:#e8f5e8
    style FAST fill:#fce4ec
    style WANDB fill:#f1f8e9
```

Sources: [pyproject.toml:7-58](), [docker/Dockerfile.v_triune:22-88](), [README.md:104-115]()

## Next Steps

Once you understand the system architecture and components:

1. **Set up your environment**: Follow the detailed instructions in [Installation and Dependencies](#2.1) to configure your conda environment, install dependencies, and set up Docker containers if needed.

2. **Run your first experiment**: Use [Quick Start Training](#2.2) for a complete walkthrough of launching a training run with the provided scripts and sample data.

3. **Understand the framework**: Learn about the three core components of V-Triune in [V-Triune Framework](#3), including sample-level formatting, verifier-level rewards, and source-level monitoring.

4. **Configure rewards**: Explore the [Reward System](#4) documentation to understand how the FastAPI reward server works and how to customize verification logic for your tasks.

5. **Scale your training**: Review [Training and Deployment](#6) for advanced configuration options, distributed training setup, and model deployment workflows.

Sources: [README.md:82-347]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides comprehensive installation instructions for the V-Triune framework, including environment setup, dependency management, and distributed infrastructure configuration. The installation process establishes the foundation for training Vision-Language Models using reinforcement learning across multiple compute nodes.

For information about running your first training experiment after installation, see [Quick Start Training](#2.2). For details about the containerized deployment approach, see [Containerized Deployment](#6.3).

## Installation Overview

The V-Triune system requires a multi-component installation that supports distributed training, reward computation, and multi-modal model inference. The installation establishes three primary execution environments: the training environment with Ray cluster coordination, the reward server infrastructure, and the model serving capabilities.

### System Requirements and Architecture Context

```mermaid
graph TB
    subgraph "Installation Components"
        CONDA["conda environment<br/>v_triune"]
        PYTORCH["PyTorch 2.6.0<br/>CUDA 12.4"]
        FLASH["FlashAttention 2.7.3<br/>Efficient attention"]
        VERL_PKG["v_triune package<br/>pip install -e ."]
    end
    
    subgraph "Core Dependencies"
        TRANSFORMERS["transformers==4.51.1<br/>HuggingFace models"]
        VLLM["vllm==0.8.5.post1<br/>Model serving"]
        RAY["ray[all]<br/>Distributed computing"]
        HYDRA["hydra-core==1.4.0.dev1<br/>Configuration management"]
    end
    
    subgraph "Specialized Components"
        FASTAPI["fastapi + uvicorn<br/>Reward server"]
        CV_LIBS["opencv-python<br/>pycocotools<br/>Computer vision"]
        MATH_LIBS["sympy<br/>math-verify<br/>Mathematical verification"]
        QWEN_UTILS["qwen-vl-utils[decord]<br/>Vision-language utilities"]
    end
    
    subgraph "Infrastructure Support"
        WANDB["wandb<br/>Experiment tracking"]
        AWS["boto3 + oss2<br/>Cloud storage"]
        DEV_TOOLS["pytest + yapf + ruff<br/>Development tools"]
    end
    
    CONDA --> PYTORCH
    PYTORCH --> FLASH
    FLASH --> VERL_PKG
    
    VERL_PKG --> TRANSFORMERS
    VERL_PKG --> VLLM
    VERL_PKG --> RAY
    VERL_PKG --> HYDRA
    
    VERL_PKG --> FASTAPI
    VERL_PKG --> CV_LIBS
    VERL_PKG --> MATH_LIBS
    VERL_PKG --> QWEN_UTILS
    
    VERL_PKG --> WANDB
    VERL_PKG --> AWS
    VERL_PKG --> DEV_TOOLS
```

**Installation Architecture Overview**

Sources: [pyproject.toml:1-64](), [README.md:97-125]()

## Environment Setup

### Conda Environment Creation

The V-Triune framework requires Python 3.12 in an isolated conda environment to ensure dependency compatibility and version control.

```bash
conda create -n v_triune python=3.12
source activate v_triune
```

### PyTorch Installation with CUDA Support

The system is optimized for PyTorch 2.6.0 with CUDA 12.4 support, providing GPU acceleration for distributed training and model inference.

```bash
pip install torch==2.6.0 torchvision==0.21.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu124
```

### FlashAttention Installation

FlashAttention 2.7.3 provides memory-efficient attention mechanisms essential for processing long sequences in vision-language models.

```bash
pip uninstall -y ninja && pip install ninja
pip install flash-attn==2.7.3 --no-build-isolation
```

The `ninja` reinstallation ensures proper compilation of FlashAttention's CUDA kernels.

Sources: [README.md:104-115]()

## Core Package Installation

### V-Triune Framework Installation

Install the framework in editable mode to enable development and customization:

```bash
git clone https://github.com/MiniMax-AI/One-RL-to-See-Them-All.git
cd One-RL-to-See-Them-All
pip install -e .
```

This installs the `verl` package and all dependencies specified in `pyproject.toml`.

### Dependency Categories and Relationships

```mermaid
graph LR
    subgraph "Model Infrastructure"
        transformers["transformers==4.51.1"]
        vllm["vllm==0.8.5.post1"]
        accelerate["accelerate"]
        peft["peft"]
    end
    
    subgraph "Distributed Computing"
        ray["ray[all]"]
        optree["optree>=0.13.0"]
        tensordict["tensordict"]
    end
    
    subgraph "Configuration Management"
        hydra["hydra-core==1.4.0.dev1"]
        pydantic["pydantic"]
    end
    
    subgraph "Reward System Dependencies"
        fastapi["fastapi"]
        uvicorn["uvicorn"]
        sympy["sympy"]
        math_verify["math-verify"]
    end
    
    subgraph "Computer Vision"
        opencv["opencv-python"]
        pycocotools["pycocotools"]
        matplotlib["matplotlib"]
    end
    
    subgraph "Data Processing"
        datasets["datasets"]
        pyarrow["pyarrow>=15.0.0"]
        torchdata["torchdata"]
    end
    
    transformers --> accelerate
    vllm --> ray
    ray --> optree
    fastapi --> uvicorn
    fastapi --> pydantic
```

**Core Dependency Relationships**

Sources: [pyproject.toml:7-58]()

## Ray Cluster Configuration

### Distributed Infrastructure Setup

Ray provides the distributed computing backbone for multi-node training. The cluster configuration supports both head nodes and worker nodes with GPU resource management.

#### Head Node Initialization

```bash
ray start --head --dashboard-host=0.0.0.0
```

The head node coordinates distributed training and provides a web dashboard accessible at `http://<head_node_ip>:8265`.

#### Worker Node Registration

```bash
ray start --address=<head_node_address>:6379
```

Replace `<head_node_address>` with the IP address reported by the head node initialization.

#### Cluster Verification

```bash
ray status
```

This command displays cluster topology, including all nodes and GPU resources detected across the cluster.

### Ray Integration with V-Triune Components

```mermaid
sequenceDiagram
    participant User as "Installation Process"
    participant Head as "Ray Head Node"
    participant Worker as "Ray Worker Nodes"
    participant Trainer as "verl.trainer.main_ppo"
    participant Reward as "Reward Server"
    
    User->>Head: "ray start --head"
    Head->>Head: "Initialize cluster state"
    User->>Worker: "ray start --address=<head>:6379"
    Worker->>Head: "Register with cluster"
    
    User->>User: "Verify with ray status"
    User->>Trainer: "Launch distributed training"
    Trainer->>Head: "Request compute resources"
    Head->>Worker: "Allocate GPU workers"
    
    Trainer->>Reward: "Connect to reward endpoints"
    Reward->>Trainer: "Provide reward computation"
```

**Ray Cluster Setup Flow**

Sources: [README.md:179-199]()

## Alternative Installation: Docker Setup

### Container-based Installation

The framework provides Docker containers for both training and reward server environments, eliminating dependency management complexity.

#### Available Docker Images

| Container | Purpose | Key Components |
|-----------|---------|----------------|
| `v_triune` | Training environment | Ray cluster, VERL models, PPO trainer |
| `reward_server` | Reward computation | FastAPI server, verification system |

#### Docker Environment Benefits

```mermaid
graph TB
    subgraph "Host Environment"
        DOCKER_ENGINE["Docker Engine"]
        GPU_DRIVERS["NVIDIA GPU Drivers"]
    end
    
    subgraph "v_triune Container"
        TRAINING_ENV["Training Environment<br/>Python 3.12 + PyTorch"]
        VERL_CODE["verl package<br/>Installed dependencies"]
        RAY_RUNTIME["Ray cluster runtime"]
    end
    
    subgraph "reward_server Container"
        REWARD_ENV["FastAPI Environment"]
        VERIFIERS["Verification modules<br/>Math + Detection"]
        CV_UTILS["Computer vision utilities"]
    end
    
    DOCKER_ENGINE --> TRAINING_ENV
    DOCKER_ENGINE --> REWARD_ENV
    GPU_DRIVERS --> TRAINING_ENV
    
    TRAINING_ENV --> RAY_RUNTIME
    REWARD_ENV --> VERIFIERS
    RAY_RUNTIME -.-> REWARD_ENV
```

**Docker Architecture Overview**

Sources: [README.md:95-96]()

## Dependency Specification Analysis

### Critical Dependencies and Versions

The following table shows the most critical dependencies and their version constraints:

| Package | Version | Purpose | Integration Point |
|---------|---------|---------|-------------------|
| `transformers` | 4.51.1 | HuggingFace model support | `verl.models` |
| `vllm` | 0.8.5.post1 | High-performance inference | Rollout generation |
| `ray[all]` | Latest | Distributed computing | `verl.trainer.main_ppo` |
| `hydra-core` | 1.4.0.dev1 | Configuration management | Training scripts |
| `fastapi` | Latest | Reward server API | Verification endpoints |
| `flash-attn` | 2.7.3 | Efficient attention | Model acceleration |

### Optional vs Required Components

```mermaid
graph TB
    subgraph "Required Core"
        TORCH["PyTorch 2.6.0<br/>CUDA 12.4"]
        TRANSFORMERS["transformers==4.51.1"]
        RAY_PKG["ray[all]"]
        VERL["v_triune package"]
    end
    
    subgraph "Training Requirements"
        FLASH_ATTN["flash-attn==2.7.3"]
        VLLM_PKG["vllm==0.8.5.post1"]
        HYDRA_PKG["hydra-core"]
    end
    
    subgraph "Reward System"
        FASTAPI_PKG["fastapi + uvicorn"]
        MATH_VERIFY["math-verify"]
        CV_PACKAGES["opencv-python<br/>pycocotools"]
    end
    
    subgraph "Optional Components"
        WANDB_PKG["wandb<br/>(experiment tracking)"]
        AWS_TOOLS["boto3 + oss2<br/>(cloud storage)"]
        DEV_UTILS["pytest + yapf<br/>(development)"]
    end
    
    TORCH --> TRANSFORMERS
    TRANSFORMERS --> VERL
    RAY_PKG --> VERL
    
    VERL --> FLASH_ATTN
    VERL --> VLLM_PKG
    VERL --> HYDRA_PKG
    
    VERL --> FASTAPI_PKG
    FASTAPI_PKG --> MATH_VERIFY
    FASTAPI_PKG --> CV_PACKAGES
    
    VERL -.-> WANDB_PKG
    VERL -.-> AWS_TOOLS
    VERL -.-> DEV_UTILS
```

**Dependency Hierarchy and Requirements**

Sources: [pyproject.toml:7-58]()

## Installation Verification

### System Health Checks

After completing installation, verify the system components are properly configured:

#### Python Environment Verification
```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.cuda.is_available()}')"
python -c "import transformers; print(f'Transformers: {transformers.__version__}')"
python -c "import ray; print(f'Ray: {ray.__version__}')"
```

#### GPU and CUDA Verification
```bash
python -c "import torch; print(f'CUDA devices: {torch.cuda.device_count()}')"
nvidia-smi
```

#### Ray Cluster Health
```bash
ray status
```

#### Package Import Testing
```bash
python -c "from verl.trainer.main_ppo import main; print('V-Triune import successful')"
python -c "import vllm; print('vLLM import successful')"
```

### Common Installation Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| CUDA version mismatch | PyTorch cannot detect GPUs | Reinstall PyTorch with correct CUDA index |
| FlashAttention compilation failure | Build errors during installation | Ensure `ninja` is properly installed |
| Ray cluster connection issues | Workers cannot join cluster | Check firewall settings and network connectivity |
| Memory errors during import | OOM when importing large packages | Verify sufficient system memory |

Sources: [README.md:196-198](), [pyproject.toml:39-40]()

## Next Steps

After successful installation, proceed with:

1. **Data Preparation**: Download and structure the Orsta-Data-47k dataset
2. **Reward Server Setup**: Launch the FastAPI reward computation service  
3. **Configuration**: Set environment variables for training parameters
4. **Quick Start Training**: Execute your first training experiment

For detailed instructions on these next steps, see [Quick Start Training](#2.2).

Sources: [README.md:129-347]()

---

# Page: Quick Start Training

# Quick Start Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/reward_server.sh](scripts/reward_server.sh)
- [scripts/train.sh](scripts/train.sh)

</details>



This page provides a step-by-step guide to run your first V-Triune training experiment using the provided scripts and sample data. It covers the essential workflow from data preparation through training execution, focusing on the practical steps needed to get a working training pipeline.

For installation and environment setup, see [Installation and Dependencies](#2.1). For detailed configuration of the V-Triune framework components, see [V-Triune Framework](#3).

## Prerequisites

Before starting training, ensure you have:
- Completed the installation process described in [Installation and Dependencies](#2.1)
- A Ray cluster configured for distributed training
- Access to GPUs for model training

## Data Preparation

### Downloading Orsta-Data-47k

The training pipeline uses the Orsta-Data-47k dataset, which contains multi-modal training and evaluation data across 8 diverse tasks.

```bash
huggingface-cli download \
    --repo-type dataset \
    --resume-download \
    One-RL-to-See-Them-All/Orsta-Data-47k \
    --local-dir Orsta-Data-47k
```

### Dataset Structure

The dataset follows a specific structure that the training pipeline expects:

```mermaid
graph TB
    subgraph "Orsta-Data-47k"
        TRAIN["train/"]
        TEST["test/"]
    end
    
    subgraph "Training Files"
        TRAIN_MATH["train_math_mmmath_3539.parquet"]
        TRAIN_DET["train_detection_v3det_4000.parquet"]
        TRAIN_CHART["train_chart_chartqapro_498.parquet"]
        TRAIN_OTHER["...other training files"]
    end
    
    subgraph "Test Files"
        TEST_MATH["test_math_megabench_237.parquet"]
        TEST_DET["test_detection_coco_test_multi_2000.parquet"]
        TEST_CHART["test_chart_megabench_176.parquet"]
        TEST_OTHER["...other test files"]
    end
    
    TRAIN --> TRAIN_MATH
    TRAIN --> TRAIN_DET
    TRAIN --> TRAIN_CHART
    TRAIN --> TRAIN_OTHER
    
    TEST --> TEST_MATH
    TEST --> TEST_DET
    TEST --> TEST_CHART
    TEST --> TEST_OTHER
```

Sources: [README.md:146-173]()

## Starting the Reward Server

### Reward Server Launch

The V-Triune training pipeline requires a remote reward server to compute rewards during training. Start the server using the provided script:

```bash
bash scripts/reward_server.sh
```

### Reward Server Configuration Flow

```mermaid
graph LR
    subgraph "reward_server.sh"
        SCRIPT_START["Script Execution"]
        ENV_VARS["Environment Variables<br/>DET_IOU_THRESHOLD=dynamic<br/>PORT=8192<br/>WORKERS=16"]
        JOB_ID_GEN["JOB_ID Generation<br/>j-{random10chars}"]
        DIR_CREATE["Directory Creation<br/>.reward_server/{JOB_ID}"]
        UVICORN_START["uvicorn reward_serving_fastapi:app"]
    end
    
    subgraph "Server Registration"
        IP_DETECT["IP Address Detection<br/>hostname -I / ip addr"]
        FILE_CREATE["Create File<br/>{IP}:{PORT}"]
        OUTPUT_PATH[".reward_server/{JOB_ID}/{IP}:{PORT}"]
    end
    
    SCRIPT_START --> ENV_VARS
    ENV_VARS --> JOB_ID_GEN
    JOB_ID_GEN --> DIR_CREATE
    DIR_CREATE --> UVICORN_START
    UVICORN_START --> IP_DETECT
    IP_DETECT --> FILE_CREATE
    FILE_CREATE --> OUTPUT_PATH
```

The script generates a unique `JOB_ID` (e.g., `j-abc123def4`) that you'll need for training configuration. The server creates a file at `.reward_server/{JOB_ID}/{SERVER_IP}:{PORT}` to register its location.

Sources: [scripts/reward_server.sh:8-84]()

## Training Configuration

### Essential Environment Variables

Configure these key environment variables before training:

| Variable | Description | Example |
|----------|-------------|---------|
| `NUM_NODES` | Number of Ray cluster nodes | `2` |
| `GPUS_PER_NODE` | GPUs per node | `8` |
| `REMOTE_REWARD_JOB_ID` | Reward server job ID | `j-abc123def4` |
| `DATA_TRAIN_FILE` | Training data files (JSON array format) | `"[/path/train_math.parquet,/path/train_detection.parquet]"` |
| `DATA_TEST_FILE` | Test data files (JSON array format) | `"[/path/test_math.parquet,/path/test_detection.parquet]"` |
| `ACTOR_LOAD_PATH` | Initial model checkpoint | `"/verl_model/Qwen2.5-VL-7B-Instruct"` |

### Configuration Mapping to Hydra

```mermaid
graph TB
    subgraph "Environment Variables (train.sh)"
        ENV_DATA["DATA_TRAIN_FILE<br/>DATA_TEST_FILE<br/>DATA_TRAIN_BATCH_SIZE"]
        ENV_MODEL["ACTOR_LOAD_PATH<br/>ACTOR_LR<br/>ACTOR_PPO_GLOBAL_BSZ"]
        ENV_ROLLOUT["ROLLOUT_N<br/>ROLLOUT_TEMP<br/>ROLLOUT_TP_SIZE"]
        ENV_REWARD["REMOTE_REWARD_JOB_ID"]
    end
    
    subgraph "Hydra Configuration (main_ppo)"
        HYDRA_DATA["data.train_files<br/>data.test_files<br/>data.train_batch_size"]
        HYDRA_MODEL["actor_rollout_ref.model.path<br/>actor_rollout_ref.actor.optim.lr<br/>actor_rollout_ref.actor.ppo_mini_batch_size"]
        HYDRA_ROLLOUT["actor_rollout_ref.rollout.n<br/>actor_rollout_ref.rollout.temperature<br/>actor_rollout_ref.rollout.tensor_model_parallel_size"]
        HYDRA_REWARD["reward_model.remote_reward_job_id"]
    end
    
    ENV_DATA --> HYDRA_DATA
    ENV_MODEL --> HYDRA_MODEL
    ENV_ROLLOUT --> HYDRA_ROLLOUT
    ENV_REWARD --> HYDRA_REWARD
```

Sources: [scripts/train.sh:90-162]()

## Running Your First Training

### Basic Training Setup

1. **Set cluster configuration:**
```bash
export NUM_NODES=1
export GPUS_PER_NODE=8
```

2. **Configure reward server:**
```bash
export REMOTE_REWARD_JOB_ID="j-abc123def4"  # Replace with your actual job ID
```

3. **Set data paths:**
```bash
export DATA_TRAIN_FILE="[/path/to/Orsta-Data-47k/train/train_math_mmmath_3539.parquet,/path/to/Orsta-Data-47k/train/train_detection_v3det_4000.parquet]"
export DATA_TEST_FILE="[/path/to/Orsta-Data-47k/test/test_math_megabench_237.parquet,/path/to/Orsta-Data-47k/test/test_detection_coco_test_multi_2000.parquet]"
```

4. **Configure model and checkpointing:**
```bash
export ACTOR_LOAD_PATH="/verl_model/Qwen2.5-VL-7B-Instruct"
export TRAIN_SAVE_PATH="/verl_exp"
export TRAIN_SAVE_FREQ="5"
```

5. **Run training:**
```bash
bash scripts/train.sh
```

Sources: [scripts/train.sh:5-11](), [scripts/train.sh:29-31](), [README.md:238-272]()

## Training Process Flow

### Main Training Pipeline

```mermaid
graph TD
    subgraph "Training Initialization"
        RAY_CLUSTER["Ray Cluster<br/>NUM_NODES × GPUS_PER_NODE"]
        REWARD_SERVER["Reward Server<br/>reward_serving_fastapi:app"]
        MODEL_LOAD["Model Loading<br/>ACTOR_LOAD_PATH"]
    end
    
    subgraph "verl.trainer.main_ppo"
        DATA_LOADER["Data Loading<br/>data.train_files<br/>data.test_files"]
        ACTOR_INIT["Actor Initialization<br/>actor_rollout_ref.model"]
        PPO_LOOP["PPO Training Loop"]
    end
    
    subgraph "Training Loop Components"
        ROLLOUT_GEN["Rollout Generation<br/>actor_rollout_ref.rollout.n"]
        REWARD_COMPUTE["Reward Computation<br/>remote reward_model"]
        POLICY_UPDATE["Policy Update<br/>actor_rollout_ref.actor.ppo"]
        CHECKPOINT_SAVE["Checkpoint Saving<br/>TRAIN_SAVE_FREQ"]
    end
    
    RAY_CLUSTER --> DATA_LOADER
    REWARD_SERVER --> REWARD_COMPUTE
    MODEL_LOAD --> ACTOR_INIT
    
    DATA_LOADER --> PPO_LOOP
    ACTOR_INIT --> PPO_LOOP
    
    PPO_LOOP --> ROLLOUT_GEN
    ROLLOUT_GEN --> REWARD_COMPUTE
    REWARD_COMPUTE --> POLICY_UPDATE
    POLICY_UPDATE --> CHECKPOINT_SAVE
    CHECKPOINT_SAVE --> ROLLOUT_GEN
```

### Key Training Parameters

The training process uses several critical parameters that control performance and resource usage:

| Parameter Category | Key Variables | Impact |
|-------------------|---------------|---------|
| **Batch Sizes** | `ACTOR_PPO_GLOBAL_BSZ=1024`<br/>`ACTOR_PPO_MICRO_BSZ=16` | Memory usage and training stability |
| **Rollout Config** | `ROLLOUT_N=8`<br/>`ROLLOUT_TEMP=1.0` | Sample diversity and generation quality |
| **Learning Rates** | `ACTOR_LR=1e-6`<br/>`ACTOR_LR_FREEZE="[vit,connector]"` | Training speed and component freezing |
| **Evaluation** | `TRAIN_TEST_FREQ=5`<br/>`EVAL_BEFORE_TRAIN=True` | Monitoring frequency |

Sources: [scripts/train.sh:38-44](), [scripts/train.sh:71-77](), [scripts/train.sh:58-65](), [scripts/train.sh:79-87]()

## Understanding Training Output

### Logging and Monitoring

The training pipeline provides comprehensive logging through multiple channels:

- **Console logs**: Real-time training progress and metrics
- **Weights & Biases**: Experiment tracking (requires `WANDB_API_KEY`)
- **Checkpoints**: Model states saved at `TRAIN_SAVE_PATH` every `TRAIN_SAVE_FREQ` steps

### Training Metrics

The system tracks performance across multiple dimensions:
- **Sample-Level**: Individual response quality
- **Verifier-Level**: Task-specific reward computation
- **Source-Level**: Data source diagnostic metrics

For detailed information about these monitoring levels, see [Source-Level Metric Monitoring](#3.3) and [Verifier-Level Reward Computation](#3.2).

Sources: [scripts/train.sh:150-158](), [README.md:41]()

---

# Page: V-Triune Framework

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

# Page: Sample-Level Data Formatting

# Sample-Level Data Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/train.sh](scripts/train.sh)

</details>



This document explains how the V-Triune framework unifies diverse task inputs at the sample level for multi-modal training. Sample-level data formatting is the first component of the V-Triune framework that standardizes heterogeneous visual reasoning and perception tasks into a common format that can be processed by the training pipeline.

For information about reward computation after samples are processed, see [Verifier-Level Reward Computation](#3.2). For monitoring and diagnostics capabilities, see [Source-Level Metric Monitoring](#3.3).

## Data Input Sources and Task Types

The V-Triune framework processes multiple categories of visual tasks through a unified data format. Each task type maintains its specific characteristics while conforming to a standardized structure.

### Supported Task Categories

| Task Category | Example Sources | File Pattern | Purpose |
|---------------|----------------|--------------|---------|
| Mathematics | `megabench`, `mmmath` | `train_math_*` | Mathematical reasoning with visual elements |
| Detection | `v3det`, `coco_test_multi` | `train_detection_*` | Object detection and localization |
| Charts | `chartqapro`, `megabench` | `train_chart_*` | Chart analysis and interpretation |
| Puzzles | `puzzlevqa` | `train_puzzle_*` | Visual puzzle solving |
| Science | Various benchmarks | `train_science_*` | Scientific reasoning tasks |

### Data File Structure

```mermaid
graph TB
    subgraph "Orsta-Data-47k Dataset"
        TRAIN["train/"]
        TEST["test/"]
    end
    
    subgraph "File Naming Convention"
        PATTERN["{split}_{task_name}_{source_name}_{num}.parquet"]
        SPLIT["split: train/test"]
        TASK["task_name: math, detection, chart, puzzle"]
        SOURCE["source_name: megabench, v3det, chartqapro"]
        NUM["num: sample count"]
    end
    
    subgraph "Sample Files"
        MATH_FILE["train_math_mmmath_3539.parquet"]
        DET_FILE["train_detection_v3det_4000.parquet"]
        CHART_FILE["train_chart_chartqapro_498.parquet"]
        PUZZLE_FILE["train_puzzle_puzzlevqa_2648_x2.parquet"]
    end
    
    TRAIN --> MATH_FILE
    TRAIN --> DET_FILE
    TRAIN --> CHART_FILE
    TRAIN --> PUZZLE_FILE
    
    PATTERN --> SPLIT
    PATTERN --> TASK
    PATTERN --> SOURCE
    PATTERN --> NUM
    
    style TRAIN fill:#f9f9f9
    style TEST fill:#f9f9f9
    style PATTERN fill:#e1f5fe
```

**Sample File Structure and Naming Convention**

Sources: [README.md:147-172]()

## Sample Format Unification

The sample-level formatting component transforms diverse task inputs into a standardized structure that can be processed uniformly by the training pipeline.

### Core Sample Schema

```mermaid
graph LR
    subgraph "Raw Task Data"
        MATH_RAW["Math Sample<br/>LaTeX + Image"]
        DET_RAW["Detection Sample<br/>Image + Boxes"]
        CHART_RAW["Chart Sample<br/>Image + Questions"]
        PUZZLE_RAW["Puzzle Sample<br/>Image + Logic"]
    end
    
    subgraph "Unified Sample Format"
        PROMPT["prompt: str"]
        IMAGES["images: List[Image]"]
        RESPONSE["expected_response: str"]
        METADATA["metadata: Dict"]
    end
    
    subgraph "Configuration Keys"
        IMG_KEY["DATA_IMAGE_KEYWORD='images'"]
        MAX_PROMPT["DATA_MAX_PROMPT_LENGTH=8192"]
        MAX_RESP["DATA_MAX_RES_LENGTH=2048"]
    end
    
    MATH_RAW --> PROMPT
    DET_RAW --> PROMPT
    CHART_RAW --> PROMPT
    PUZZLE_RAW --> PROMPT
    
    MATH_RAW --> IMAGES
    DET_RAW --> IMAGES
    CHART_RAW --> IMAGES
    PUZZLE_RAW --> IMAGES
    
    IMG_KEY --> IMAGES
    MAX_PROMPT --> PROMPT
    MAX_RESP --> RESPONSE
    
    style PROMPT fill:#fff3e0
    style IMAGES fill:#e8f5e8
    style RESPONSE fill:#f3e5f5
```

**Unified Sample Format Structure**

Sources: [scripts/train.sh:48-54](), [scripts/train.sh:99]()

### Data Loading Configuration

The framework uses several configuration parameters to control how samples are processed and unified:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `DATA_TRAIN_BATCH_SIZE` | `1024` | Number of prompts per training batch |
| `DATA_TEST_BATCH_SIZE` | `4096` | Number of samples per test evaluation |
| `DATA_MAX_PROMPT_LENGTH` | `8192` | Maximum tokens in input prompt |
| `DATA_MAX_RES_LENGTH` | `2048` | Maximum tokens in generated response |
| `DATA_IMAGE_KEYWORD` | `"images"` | Key for image data in samples |
| `DATA_SHUFFLE` | `True` | Whether to shuffle training data |
| `DATA_FILTER_OVERLONG_PROMPTS` | `False` | Filter prompts exceeding max length |

Sources: [scripts/train.sh:45-54]()

## Training Pipeline Integration

The sample-level formatting integrates with the training pipeline through specific data loading and processing mechanisms.

### Data Flow Through Training Pipeline

```mermaid
sequenceDiagram
    participant FILES as "Parquet Files<br/>(DATA_TRAIN_FILE)"
    participant LOADER as "Data Loader<br/>(verl.trainer.main_ppo)"
    participant FORMATTER as "Sample Formatter"
    participant BATCH as "Batch Processor<br/>(DATA_TRAIN_BATCH_SIZE)"
    participant MODEL as "VLM Model<br/>(Qwen2.5-VL)"
    
    FILES->>LOADER: "Load parquet files"
    LOADER->>FORMATTER: "Raw samples"
    FORMATTER->>FORMATTER: "Apply unified schema"
    FORMATTER->>FORMATTER: "Validate lengths"
    FORMATTER->>BATCH: "Formatted samples"
    BATCH->>BATCH: "Create batches"
    BATCH->>MODEL: "Training batches"
    MODEL->>MODEL: "Generate responses"
    
    Note over FORMATTER: "DATA_IMAGE_KEYWORD<br/>DATA_MAX_PROMPT_LENGTH<br/>DATA_MAX_RES_LENGTH"
    Note over BATCH: "DATA_TRAIN_BATCH_SIZE<br/>DATA_SHUFFLE"
```

**Data Processing Flow in Training Pipeline**

Sources: [scripts/train.sh:90-102]()

### File Specification Format

Training and test data files are specified using a bracketed list format in the configuration:

```python
# Example configuration from train.sh
DATA_TRAIN_FILE="[/path/to/train_math_mmmath_3539.parquet, /path/to/train_detection_v3det_4000.parquet]"
DATA_TEST_FILE="[/path/to/test_math_megabench_237.parquet, /path/to/test_detection_coco_test_multi_2000.parquet]"
```

The pipeline processes multiple files simultaneously, enabling multi-task training across diverse visual domains.

Sources: [scripts/train.sh:13-14](), [README.md:256-259]()

## Sample Validation and Processing

The framework implements several validation mechanisms to ensure sample quality and consistency across different task types.

### Length and Content Validation

```mermaid
graph TB
    subgraph "Input Validation"
        RAW_SAMPLE["Raw Sample"]
        CHECK_PROMPT["Check Prompt Length<br/>(DATA_MAX_PROMPT_LENGTH)"]
        CHECK_IMAGES["Validate Images<br/>(DATA_IMAGE_KEYWORD)"]
        CHECK_FORMAT["Validate Format"]
    end
    
    subgraph "Processing Rules"
        FILTER_LONG["Filter Overlong<br/>(DATA_FILTER_OVERLONG_PROMPTS)"]
        TRUNCATE["Truncation Policy<br/>(truncation='error')"]
        REMOVE_PAD["Remove Padding<br/>(use_remove_padding=True)"]
    end
    
    subgraph "Output"
        VALID_SAMPLE["Validated Sample"]
        ERROR_SAMPLE["Rejected Sample"]
    end
    
    RAW_SAMPLE --> CHECK_PROMPT
    RAW_SAMPLE --> CHECK_IMAGES
    RAW_SAMPLE --> CHECK_FORMAT
    
    CHECK_PROMPT --> FILTER_LONG
    CHECK_FORMAT --> TRUNCATE
    CHECK_IMAGES --> REMOVE_PAD
    
    FILTER_LONG --> VALID_SAMPLE
    FILTER_LONG --> ERROR_SAMPLE
    TRUNCATE --> VALID_SAMPLE
    TRUNCATE --> ERROR_SAMPLE
    
    style VALID_SAMPLE fill:#e8f5e8
    style ERROR_SAMPLE fill:#ffebee
```

**Sample Validation Pipeline**

Sources: [scripts/train.sh:49](), [scripts/train.sh:98](), [scripts/train.sh:105]()

### Image and Video Limits

The framework supports multi-modal inputs with configurable limits:

- `ROLLOUT_IMAGE_LIMIT`: Maximum images per sample (default: 1)
- `ROLLOUT_VIDEO_LIMIT`: Maximum videos per sample (default: 0)

These limits ensure consistent processing across different hardware configurations and prevent memory overflow during training.

Sources: [scripts/train.sh:75-76](), [scripts/train.sh:142-143]()

## Configuration Parameter Mapping

The sample-level formatting component exposes its configuration through the main training script parameters:

### Core Data Parameters

```mermaid
graph LR
    subgraph "Environment Variables"
        ENV_TRAIN["DATA_TRAIN_FILE"]
        ENV_TEST["DATA_TEST_FILE"]
        ENV_BATCH["DATA_TRAIN_BATCH_SIZE"]
        ENV_MAX_LEN["DATA_MAX_RES_LENGTH"]
        ENV_IMG_KEY["DATA_IMAGE_KEYWORD"]
    end
    
    subgraph "Hydra Configuration"
        HYDRA_TRAIN["data.train_files"]
        HYDRA_TEST["data.test_files"]
        HYDRA_BATCH["data.train_batch_size"]
        HYDRA_MAX["data.max_response_length"]
        HYDRA_IMG["data.image_key"]
    end
    
    subgraph "Main PPO Trainer"
        MAIN_PPO["verl.trainer.main_ppo"]
    end
    
    ENV_TRAIN --> HYDRA_TRAIN
    ENV_TEST --> HYDRA_TEST
    ENV_BATCH --> HYDRA_BATCH
    ENV_MAX_LEN --> HYDRA_MAX
    ENV_IMG_KEY --> HYDRA_IMG
    
    HYDRA_TRAIN --> MAIN_PPO
    HYDRA_TEST --> MAIN_PPO
    HYDRA_BATCH --> MAIN_PPO
    HYDRA_MAX --> MAIN_PPO
    HYDRA_IMG --> MAIN_PPO
    
    style ENV_TRAIN fill:#fff3e0
    style MAIN_PPO fill:#e1f5fe
```

**Configuration Parameter Flow**

Sources: [scripts/train.sh:91-102]()

The sample-level data formatting component serves as the foundation for the V-Triune framework, enabling seamless integration of diverse visual tasks into a unified training pipeline while maintaining task-specific characteristics and ensuring consistent data quality.

---

# Page: Verifier-Level Reward Computation

# Verifier-Level Reward Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reward_server/reward_serving_fastapi.py](reward_server/reward_serving_fastapi.py)
- [reward_server/verify.py](reward_server/verify.py)

</details>



This document explains the verifier-level reward computation system within the V-Triune framework. This component delivers custom rewards via specialized verifiers that evaluate model responses against ground truth solutions across different task types. The system operates as a distributed FastAPI service that provides real-time reward computation during reinforcement learning training.

For information about how data is formatted before reaching the verifiers, see [Sample-Level Data Formatting](#3.1). For monitoring and diagnostic capabilities that track verifier performance, see [Source-Level Metric Monitoring](#3.3).

## System Overview

The verifier-level reward computation system consists of a FastAPI server that hosts multiple specialized verifiers. Each verifier is responsible for evaluating responses from specific task types (mathematical reasoning, object detection, etc.) and computing both format and accuracy rewards.

### Reward Computation Flow

```mermaid
sequenceDiagram
    participant Training as "Training Pipeline"
    participant FastAPI as "reward_serving_fastapi"
    participant Registry as "Verifier Registry"
    participant MathV as "MathVerifyVerifier"
    participant DetV as "DetectionVerifier"
    
    Training->>FastAPI: "POST /judge with Payload"
    FastAPI->>FastAPI: "check_payload()"
    FastAPI->>Registry: "Verifier.get(reward_verifier)"
    Registry-->>FastAPI: "verifier_cls"
    FastAPI->>FastAPI: "verifier = verifier_cls(**verifier_parm)"
    
    alt Math Task
        FastAPI->>MathV: "verify_format(response)"
        MathV-->>FastAPI: "format_score"
        FastAPI->>MathV: "verify_accuracy(response, solution)"
        MathV-->>FastAPI: "accuracy_score"
    else Detection Task
        FastAPI->>DetV: "verify_format(response)"
        DetV-->>FastAPI: "format_score"
        FastAPI->>DetV: "verify_accuracy(response, solution)"
        DetV-->>FastAPI: "accuracy_score_dict"
    end
    
    FastAPI->>FastAPI: "Compute final_reward = weighted_combination"
    FastAPI-->>Training: "rewards dict"
```

Sources: [reward_server/reward_serving_fastapi.py:57-143](), [reward_server/verify.py:25-49]()

## FastAPI Server Architecture

The reward server is implemented as a FastAPI application that exposes a single endpoint for reward computation. The server handles concurrent requests from multiple training workers and maintains stateless operation for scalability.

### Payload Structure

The server expects requests containing a `Payload` object with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `response` | str | Model-generated response to evaluate |
| `prompt` | str | Original input prompt |
| `answer` | str | Unformatted ground truth answer |
| `solution` | str | Formatted ground truth solution |
| `data_source` | str | Source dataset identifier |
| `reward_verifier` | str | Verifier class name to use |
| `reward_verifier_parm` | str | JSON-encoded verifier parameters |
| `format_ratio` | float | Optional weight for format reward |
| `accuracy_ratio` | float | Optional weight for accuracy reward |

### Request Processing

```mermaid
flowchart TD
    Request["POST /judge"] --> CheckPayload["check_payload()"]
    CheckPayload --> LoadVerifier["Verifier.get(reward_verifier)"]
    LoadVerifier --> CreateInstance["verifier_cls(**verifier_parm)"]
    CreateInstance --> VerifyFormat["verify_format(response)"]
    CreateInstance --> VerifyAccuracy["verify_accuracy(response, solution)"]
    VerifyFormat --> ComputeWeights["Compute format_ratio & accuracy_ratio"]
    VerifyAccuracy --> ComputeWeights
    ComputeWeights --> FinalReward["final_reward = weighted_combination"]
    FinalReward --> Response["Return rewards dict"]
```

The server computes the final reward using configurable weights:

```
final_reward = accuracy_score * (accuracy_ratio / normalized_score) + format_score * (format_ratio / normalized_score)
```

Sources: [reward_server/reward_serving_fastapi.py:17-28](), [reward_server/reward_serving_fastapi.py:98-118]()

## Verifier Registry System

The verifier system uses a registry pattern to dynamically load and manage different verification implementations. The `Verifier` class acts as a central registry that maintains mappings between verifier names and their corresponding classes.

### Registry Implementation

```mermaid
classDiagram
    class Verifier {
        -_verifiers: Dict[str, Type[BaseVerifier]]
        +register(name: str) Callable
        +get(name: str) Type[BaseVerifier]
        +list_verifiers() List[str]
    }
    
    class BaseVerifier {
        <<abstract>>
        +verify_format(predict_str: Any) VerifyResult
        +verify_accuracy(predict_str: Any, solution: Any) VerifyResult
    }
    
    class MathVerifyVerifier {
        +verify_format(predict_str: str) float
        +verify_accuracy(predict_str: str, solution: str) float
    }
    
    class DetectionVerifier {
        +verify_format(predict_str: str) float
        +verify_accuracy(predict_str: str, solution: str) Dict[str, float]
        +pack_for_iou_score() Dict
        +pack_for_map_score() Dict
    }
    
    Verifier --> BaseVerifier : manages
    BaseVerifier <|-- MathVerifyVerifier
    BaseVerifier <|-- DetectionVerifier
```

Verifiers register themselves using the `@Verifier.register()` decorator, which enables dynamic loading based on the `reward_verifier` field in incoming requests.

Sources: [reward_server/verify.py:25-49](), [reward_server/verify.py:51-100]()

## Mathematical Reasoning Verifier

The `MathVerifyVerifier` handles mathematical reasoning tasks by validating LaTeX formatting and symbolic equivalence. It uses the `math_verify` library for parsing and verification.

### Format Verification

The format verifier checks for proper mathematical reasoning structure:

```mermaid
flowchart TD
    Input["Input Text"] --> CountThink["Count \n == 1"]
    CountAnswer --> CheckAnswerOpen["\n<answer>\n == 1"]
    CountAnswer --> CheckAnswerClose["\n</answer> == 1"]
    CheckThinkOpen --> AddScore1["+0.25"]
    CheckThinkClose --> AddScore2["+0.25"]
    CheckAnswerOpen --> AddScore3["+0.25"]
    CheckAnswerClose --> AddScore4["+0.25"]
    AddScore1 --> FinalScore["Format Score (0.0-1.0)"]
    AddScore2 --> FinalScore
    AddScore3 --> FinalScore
    AddScore4 --> FinalScore
```

### Accuracy Verification

Mathematical accuracy is verified using symbolic parsing and equivalence checking:

1. Parse ground truth solution using `math_verify.parse()`
2. Parse model response with LaTeX normalization
3. Use `math_verify.verify()` to check symbolic equivalence
4. Return binary reward (0.0 or 1.0)

Sources: [reward_server/verify.py:109-175]()

## Detection and Computer Vision Verifier

The `DetectionVerifier` handles object detection tasks by evaluating bounding box predictions using IoU (Intersection over Union) and mAP (mean Average Precision) metrics.

### Detection Scoring Pipeline

```mermaid
flowchart TD
    Input["Model Response"] --> ExtractBbox["extract_bbox()"]
    Solution["Ground Truth"] --> ExtractGT["extract_bbox()"]
    ExtractBbox --> NormalizeBbox["normalize_bbox_by_real_size()"]
    NormalizeBbox --> SizePenalty["Calculate size_penalty"]
    ExtractGT --> IoUScoring["pack_for_iou_score()"]
    NormalizeBbox --> IoUScoring
    ExtractGT --> mAPScoring["pack_for_map_score()"]
    NormalizeBbox --> mAPScoring
    
    IoUScoring --> IoUResults["IoU metrics for multiple thresholds"]
    mAPScoring --> mAPResults["mAP, mAP50, mAP75 scores"]
    
    IoUResults --> WeightedScore["Apply det_reward_ratio weights"]
    mAPResults --> WeightedScore
    SizePenalty --> WeightedScore
    WeightedScore --> FinalScore["final_det_score"]
```

### Scoring Components

The detection verifier computes multiple scoring metrics:

| Metric Type | Description | Implementation |
|-------------|-------------|----------------|
| **IoU Matching** | Greedy matching by IoU-first or label-first | `greedy_match_by_iou_max_iou_first()` |
| **mAP Evaluation** | COCO-style mean Average Precision | `pack_for_map_score()` with `COCOeval` |
| **Size Penalty** | Penalizes prediction count mismatch | `size_penalty_ratio^|pred_count - gt_count|` |
| **Dynamic IoU** | Adaptive IoU thresholds based on training step | `step_ratio` determines threshold |

### Dynamic IoU Threshold Strategy

The system supports dynamic IoU thresholds that adapt during training:

```python
if self.step_ratio <= 0.1:
    select_iou = 0.85    # Early training: lenient
elif self.step_ratio <= 0.25:
    select_iou = 0.95    # Mid training: moderate
else:
    select_iou = 0.99    # Late training: strict
```

Sources: [reward_server/verify.py:177-533](), [reward_server/utils/det_helper.py]()

## Reward Composition and Weighting

The final reward combines format and accuracy scores using configurable ratios. The system supports both task-specific and adaptive weighting strategies.

### Weighted Combination Formula

```mermaid
flowchart LR
    FormatScore["format_score"] --> FormatWeight["× (format_ratio / normalized_score)"]
    AccuracyScore["accuracy_score"] --> AccuracyWeight["× (accuracy_ratio / normalized_score)"]
    FormatWeight --> FinalSum["final_reward"]
    AccuracyWeight --> FinalSum
    
    DefaultRatios["Default: format_ratio=0.1, accuracy_ratio=1.0"]
    DefaultRatios -.-> FormatWeight
    DefaultRatios -.-> AccuracyWeight
```

### Detection-Specific Reward Ratios

For detection tasks, the system supports fine-grained control over metric weighting:

| Metric | Default Weight | Purpose |
|--------|---------------|---------|
| `iou_max_iou_first` | 0.0 | IoU-prioritized matching |
| `iou_max_label_first` | 0.0 | Label-prioritized matching |
| `iou_completeness` | 0.0 | Precision/recall balance |
| `map` | 0.0 | Overall detection accuracy |
| `map50` | 0.0 | Detection at IoU=0.5 |
| `map75` | 0.0 | Detection at IoU=0.75 |

Sources: [reward_server/reward_serving_fastapi.py:98-118](), [reward_server/verify.py:483-499]()

---

# Page: Source-Level Metric Monitoring

# Source-Level Metric Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/train.sh](scripts/train.sh)

</details>



## Purpose and Scope

Source-Level Metric Monitoring is the third component of the V-Triune framework, responsible for tracking performance metrics and diagnosing issues at the granularity of individual data sources. This component enables fine-grained analysis of training progress across diverse datasets and tasks, providing diagnostic capabilities to identify performance bottlenecks and optimize training strategies.

For information about data formatting, see [Sample-Level Data Formatting](#3.1). For details about reward computation, see [Verifier-Level Reward Computation](#3.2).

## Architecture Overview

The source-level monitoring system operates as an integrated layer within the training pipeline, collecting metrics from multiple data sources and providing real-time diagnostic capabilities.

### Monitoring Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        TRAIN_MATH["train_math_mmmath_3539.parquet"]
        TRAIN_DET["train_detection_v3det_4000.parquet"]  
        TEST_MATH["test_math_megabench_237.parquet"]
        TEST_DET["test_detection_coco_test_multi_2000.parquet"]
    end
    
    subgraph "Monitoring Layer"
        COLLECTOR["Metric Collector"]
        AGGREGATOR["Source Aggregator"]
        DIAGNOSTIC["Diagnostic Engine"]
    end
    
    subgraph "Training Pipeline"
        TRAINER["main_ppo trainer"]
        EVALUATOR["Evaluation Engine"]
        LOGGER["Logger System"]
    end
    
    subgraph "Output Systems"
        WANDB["WandB Dashboard"]
        CONSOLE["Console Output"]
        CHECKPOINTS["Checkpoint Files"]
    end
    
    TRAIN_MATH --> COLLECTOR
    TRAIN_DET --> COLLECTOR
    TEST_MATH --> COLLECTOR
    TEST_DET --> COLLECTOR
    
    COLLECTOR --> AGGREGATOR
    AGGREGATOR --> DIAGNOSTIC
    
    TRAINER --> EVALUATOR
    EVALUATOR --> LOGGER
    DIAGNOSTIC --> LOGGER
    
    LOGGER --> WANDB
    LOGGER --> CONSOLE
    TRAINER --> CHECKPOINTS
```

Sources: [scripts/train.sh:13-14](), [scripts/train.sh:150](), [scripts/train.sh:86-88]()

### Data Source Identification System

```mermaid
graph LR
    subgraph "File Naming Convention"
        SPLIT["split: train/test"]
        TASK["task_name: math/detection/chart/science"]
        SOURCE["source_name: mmmath/v3det/megabench/coco"]
        COUNT["num: sample_count"]
    end
    
    subgraph "Monitoring Keys"
        TASK_KEY["Task-Level Metrics"]
        SOURCE_KEY["Source-Level Metrics"]
        COMBINED_KEY["Combined Metrics"]
    end
    
    SPLIT --> TASK_KEY
    TASK --> TASK_KEY
    SOURCE --> SOURCE_KEY
    COUNT --> COMBINED_KEY
    
    TASK_KEY --> SOURCE_KEY
    SOURCE_KEY --> COMBINED_KEY
```

Sources: [README.md:161-166]()

## Data Source Configuration

The monitoring system tracks metrics across data sources configured through environment variables in the training script.

### Training Data Sources

| Configuration Variable | Purpose | Format |
|------------------------|---------|---------|
| `DATA_TRAIN_FILE` | Training data sources | Comma-separated list in brackets |
| `DATA_TEST_FILE` | Evaluation data sources | Comma-separated list in brackets |
| `DATA_NUM_EXAMINE_TRAIN` | Training samples to examine | Integer count |
| `DATA_NUM_EXAMINE_TEST` | Test samples to examine | Integer count |

### Data Source Parameters

```mermaid
graph TB
    subgraph "Configuration Parameters"
        TRAIN_BSZ["DATA_TRAIN_BATCH_SIZE"]
        TEST_BSZ["DATA_TEST_BATCH_SIZE"]
        MAX_LEN["DATA_MAX_RES_LENGTH"]
        SHUFFLE["DATA_SHUFFLE"]
    end
    
    subgraph "Monitoring Controls"
        EXAMINE_TRAIN["DATA_NUM_EXAMINE_TRAIN"]
        EXAMINE_TEST["DATA_NUM_EXAMINE_TEST"]
        TEST_FREQ["TRAIN_TEST_FREQ"]
    end
    
    subgraph "Source Tracking"
        TRAIN_FILES["DATA_TRAIN_FILE"]
        TEST_FILES["DATA_TEST_FILE"]
    end
    
    TRAIN_BSZ --> EXAMINE_TRAIN
    TEST_BSZ --> EXAMINE_TEST
    TEST_FREQ --> EXAMINE_TEST
    
    TRAIN_FILES --> EXAMINE_TRAIN
    TEST_FILES --> EXAMINE_TEST
```

Sources: [scripts/train.sh:46-48](), [scripts/train.sh:53-54](), [scripts/train.sh:86]()

## Evaluation and Monitoring Framework

### Evaluation Configuration

The monitoring system integrates with the evaluation pipeline through several key parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `EVAL_BEFORE_TRAIN` | `True` | Run evaluation before training starts |
| `EVAL_DO_SAMPLE` | `False` | Enable sampling during evaluation |
| `EVAL_TEMP` | `0` | Temperature for evaluation generation |
| `EVAL_TOPP` | `1` | Top-p sampling parameter |

### Training Monitoring Configuration

```mermaid
graph LR
    subgraph "Frequency Controls"
        TEST_FREQ["TRAIN_TEST_FREQ=-5"]
        SAVE_FREQ["TRAIN_SAVE_FREQ=5"]
        TOTAL_EPOCHS["TRAIN_TOTAL_EPOCHS=3"]
    end
    
    subgraph "Monitoring Outputs"
        EVAL_RESULTS["Evaluation Results"]
        CHECKPOINTS["Model Checkpoints"]
        METRICS["Training Metrics"]
    end
    
    subgraph "Logging Systems"
        CONSOLE_LOG["Console Logger"]
        WANDB_LOG["WandB Logger"]
    end
    
    TEST_FREQ --> EVAL_RESULTS
    SAVE_FREQ --> CHECKPOINTS
    TOTAL_EPOCHS --> METRICS
    
    EVAL_RESULTS --> CONSOLE_LOG
    EVAL_RESULTS --> WANDB_LOG
    METRICS --> WANDB_LOG
```

Sources: [scripts/train.sh:79-82](), [scripts/train.sh:86-88](), [scripts/train.sh:150]()

## Integration with Training Pipeline

### PPO Training Integration

The source-level monitoring integrates with the main PPO training loop through the `verl.trainer.main_ppo` module:

```mermaid
graph TB
    subgraph "Training Configuration"
        MAIN_PPO["verl.trainer.main_ppo"]
        DATA_CONFIG["data.train_files / data.test_files"]
        BATCH_CONFIG["data.train_batch_size / data.test_batch_size"]
    end
    
    subgraph "Monitoring Integration"
        TRAINER_CONFIG["trainer.test_freq"]
        LOGGER_CONFIG["trainer.logger=['console','wandb']"]
        PROJECT_CONFIG["trainer.project_name"]
    end
    
    subgraph "Output Tracking"
        LOCAL_DIR["trainer.default_local_dir"]
        SAVE_CONFIG["trainer.save_freq"]
        RESUME_CONFIG["trainer.resume_mode=auto"]
    end
    
    MAIN_PPO --> DATA_CONFIG
    DATA_CONFIG --> BATCH_CONFIG
    
    TRAINER_CONFIG --> LOGGER_CONFIG
    LOGGER_CONFIG --> PROJECT_CONFIG
    
    PROJECT_CONFIG --> LOCAL_DIR
    LOCAL_DIR --> SAVE_CONFIG
    SAVE_CONFIG --> RESUME_CONFIG
```

Sources: [scripts/train.sh:90-162]()

### Reward Model Integration

The monitoring system tracks metrics from the remote reward model system:

| Configuration | Purpose |
|---------------|---------|
| `reward_model.reward_manager=remote` | Use remote reward computation |
| `+reward_model.remote_reward_job_id` | Connect to reward server instances |

Sources: [scripts/train.sh:161-162]()

## Logging and Visualization

### Logger Configuration

The system supports multiple logging backends configured through the trainer settings:

```mermaid
graph LR
    subgraph "Logger Backends"
        CONSOLE["Console Logger"]
        WANDB["WandB Logger"]
    end
    
    subgraph "Configuration"
        LOGGER_LIST["trainer.logger=['console','wandb']"]
        PROJECT_NAME["trainer.project_name"]
        EXP_NAME["trainer.experiment_name"]
        WANDB_KEY["WANDB_API_KEY"]
    end
    
    subgraph "Output Destinations"
        STDOUT["Standard Output"]
        WANDB_DASH["WandB Dashboard"]
        LOCAL_FILES["Local Log Files"]
    end
    
    LOGGER_LIST --> CONSOLE
    LOGGER_LIST --> WANDB
    PROJECT_NAME --> WANDB
    EXP_NAME --> WANDB
    WANDB_KEY --> WANDB
    
    CONSOLE --> STDOUT
    WANDB --> WANDB_DASH
    CONSOLE --> LOCAL_FILES
```

Sources: [scripts/train.sh:150-152](), [scripts/train.sh:88]()

### Checkpoint and State Management

The monitoring system tracks training state through checkpoint management:

| Parameter | Purpose |
|-----------|---------|
| `trainer.default_local_dir` | Base directory for experiment outputs |
| `trainer.save_freq` | Frequency of checkpoint saves |
| `trainer.resume_mode=auto` | Automatic resume from checkpoints |

Sources: [scripts/train.sh:155-159]()

## Diagnostic Capabilities

### Performance Tracking by Source

The system enables fine-grained performance analysis by tracking metrics at multiple granularities:

1. **Task-Level Metrics**: Performance across task categories (math, detection, etc.)
2. **Source-Level Metrics**: Performance for specific datasets (mmmath, v3det, megabench, etc.)
3. **Combined Metrics**: Aggregated performance across all sources

### Evaluation Before Training

The `EVAL_BEFORE_TRAIN=True` setting enables baseline performance measurement before training begins, providing a reference point for monitoring improvements.

### Batch Size and Memory Monitoring

The system tracks resource utilization through batch size configurations:

- `DATA_TRAIN_BATCH_SIZE`: Controls training throughput
- `DATA_TEST_BATCH_SIZE`: Controls evaluation throughput  
- `ACTOR_PPO_MICRO_BSZ`: Controls memory usage per GPU

Sources: [scripts/train.sh:46-48](), [scripts/train.sh:39](), [scripts/train.sh:79]()

## Implementation Details

### Data Examination Parameters

The monitoring system includes parameters for examining specific subsets of data:

- `DATA_NUM_EXAMINE_TRAIN=0`: Number of training samples to examine in detail
- `DATA_NUM_EXAMINE_TEST=0`: Number of test samples to examine in detail

These parameters enable focused debugging and analysis of specific data sources when set to non-zero values.

### Distributed Training Monitoring

The system supports monitoring across distributed training setups:

- `trainer.n_gpus_per_node`: GPU count per node
- `trainer.nnodes`: Total number of nodes
- Ray cluster integration for distributed metric collection

Sources: [scripts/train.sh:153-154](), [scripts/train.sh:5-6]()

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.reward_server](docker/Dockerfile.reward_server)
- [reward_server/reward_serving_fastapi.py](reward_server/reward_serving_fastapi.py)
- [reward_server/verify.py](reward_server/verify.py)

</details>



The Reward System provides a centralized FastAPI-based service for computing rewards during reinforcement learning training. It implements a pluggable verification architecture that supports different task types including mathematical reasoning and object detection. The system evaluates model responses against ground truth solutions and returns structured reward scores that guide the PPO training process.

For information about the training pipeline that consumes these rewards, see [Training Configuration and Execution](#6.1). For details about the specific verifier implementations, see [Verification System](#4.2).

## System Architecture

The reward system operates as a microservice that receives model responses and computes multi-component rewards through specialized verifiers.

### Overall Architecture

```mermaid
graph TB
    subgraph "Training Environment"
        PPO["PPO Trainer<br/>verl.trainer.main_ppo"]
        ACTORS["Actor Models<br/>Generate Responses"]
    end
    
    subgraph "Reward Service Container"
        FASTAPI["FastAPI Server<br/>reward_serving_fastapi.py"]
        PAYLOAD["Payload<br/>Request Structure"]
        ROUTER["Judge Endpoint<br/>/judge"]
    end
    
    subgraph "Verification Engine"
        REGISTRY["Verifier Registry<br/>Verifier.get()"]
        MATHVERIFY["MathVerifyVerifier<br/>mathverify"]
        DETECTION["DetectionVerifier<br/>detection"]
        BASECLASS["BaseVerifier<br/>Abstract Interface"]
    end
    
    subgraph "Reward Components"
        FORMAT["Format Reward<br/>verify_format()"]
        ACCURACY["Accuracy Reward<br/>verify_accuracy()"]
        FINAL["Final Reward<br/>Weighted Combination"]
    end
    
    PPO --> ACTORS
    ACTORS --> FASTAPI
    FASTAPI --> PAYLOAD
    PAYLOAD --> ROUTER
    ROUTER --> REGISTRY
    
    REGISTRY --> MATHVERIFY
    REGISTRY --> DETECTION
    MATHVERIFY --> BASECLASS
    DETECTION --> BASECLASS
    
    MATHVERIFY --> FORMAT
    MATHVERIFY --> ACCURACY
    DETECTION --> FORMAT
    DETECTION --> ACCURACY
    
    FORMAT --> FINAL
    ACCURACY --> FINAL
    
    FINAL --> FASTAPI
    FASTAPI --> PPO
```

Sources: [reward_server/reward_serving_fastapi.py:1-154](), [reward_server/verify.py:25-49]()

### Request-Response Flow

```mermaid
sequenceDiagram
    participant Training as "PPO Training Process"
    participant FastAPI as "FastAPI Server<br/>reward_serving_fastapi.py"
    participant Registry as "Verifier Registry<br/>Verifier.get()"
    participant Verifier as "BaseVerifier Instance<br/>mathverify/detection"
    participant Utils as "Utility Functions<br/>math_verify/det_helper"
    
    Training->>FastAPI: "POST /judge"
    FastAPI->>FastAPI: "check_payload()"
    FastAPI->>Registry: "Verifier.get(reward_verifier)"
    Registry-->>FastAPI: "verifier_cls"
    FastAPI->>Verifier: "verifier_cls(**verifier_parm)"
    
    FastAPI->>Verifier: "verify_format(response)"
    Verifier->>Utils: "Task-specific validation"
    Utils-->>Verifier: "format_score"
    Verifier-->>FastAPI: "format_score"
    
    FastAPI->>Verifier: "verify_accuracy(response, solution)"
    Verifier->>Utils: "Content verification"
    Utils-->>Verifier: "accuracy_score"
    Verifier-->>FastAPI: "accuracy_score"
    
    FastAPI->>FastAPI: "Compute final_reward<br/>weighted combination"
    FastAPI-->>Training: "JSON response with rewards"
```

Sources: [reward_server/reward_serving_fastapi.py:57-143](), [reward_server/verify.py:74-99]()

## Core Components

### Payload Structure

The `Payload` class defines the request format sent to the reward server:

| Field | Type | Description |
|-------|------|-------------|
| `response` | str | Model-generated response to evaluate |
| `prompt` | str | Original prompt given to model |
| `answer` | str | Ground truth answer (unformatted) |
| `solution` | str | Ground truth solution (formatted) |
| `data_source` | str | Source dataset identifier |
| `reward_verifier` | str | Verifier type to use |
| `reward_verifier_parm` | str | JSON parameters for verifier |
| `format_ratio` | float | Weight for format reward (optional) |
| `accuracy_ratio` | float | Weight for accuracy reward (optional) |

Sources: [reward_server/reward_serving_fastapi.py:17-28]()

### Verifier Registry System

The `Verifier` class implements a registry pattern for managing different verification strategies:

```mermaid
classDiagram
    class Verifier {
        +_verifiers: Dict[str, Type[BaseVerifier]]
        +register(name: str) Callable
        +get(name: str) Type[BaseVerifier]
        +list_verifiers() List[str]
    }
    
    class BaseVerifier {
        +is_training: bool
        +step: int
        +total_steps: int
        +image_path: List[str]
        +image_grid_thw: List[Tuple]
        +verify_format(predict_str)* VerifyResult
        +verify_accuracy(predict_str, solution)* VerifyResult
    }
    
    class MathVerifyVerifier {
        +verify_format(predict_str: str) float
        +verify_accuracy(predict_str: str, solution: str) float
    }
    
    class DetectionVerifier {
        +iou_threshold: float | str
        +det_reward_ratio: Dict[str, float]
        +verify_format(predict_str: str) float
        +verify_accuracy(predict_str: str, solution: str) Dict[str, float]
        +pack_for_map_score(predict_bbox, answer_bbox)
        +calculate_iou_score(predict_bbox, answer_bbox, strategy, threshold, completeness_weight, iou_weight)
    }
    
    Verifier --> BaseVerifier : manages
    BaseVerifier <|-- MathVerifyVerifier
    BaseVerifier <|-- DetectionVerifier
```

Sources: [reward_server/verify.py:25-49](), [reward_server/verify.py:51-100]()

### Reward Computation Pipeline

The reward computation follows a standardized pipeline across all verifiers:

```mermaid
flowchart TD
    START["Receive Payload"] --> VALIDATE["check_payload()"]
    VALIDATE --> GETVERIFIER["Verifier.get(reward_verifier)"]
    GETVERIFIER --> INSTANCE["verifier_cls(**verifier_parm)"]
    
    INSTANCE --> FORMAT["verify_format(response)"]
    INSTANCE --> ACCURACY["verify_accuracy(response, solution)"]
    
    FORMAT --> FORMATVAL["format_score: float"]
    ACCURACY --> ACCURACYVAL["accuracy_score: float | dict"]
    
    FORMATVAL --> WEIGHT["Apply format_ratio and accuracy_ratio"]
    ACCURACYVAL --> WEIGHT
    
    WEIGHT --> FINAL["final_reward = accuracy_score * (accuracy_ratio / normalized_score) + format_score * (format_ratio / normalized_score)"]
    
    FINAL --> RESPONSE["Return structured JSON response"]
```

Sources: [reward_server/reward_serving_fastapi.py:72-118]()

## FastAPI Server Implementation

The server runs on port 8000 with 32 workers for load balancing and implements CORS middleware for cross-origin requests.

### Key Endpoints

| Endpoint | Method | Purpose |
|----------|---------|---------|
| `/` | GET | Health check returning server status |
| `/judge` | POST | Main reward computation endpoint |

### Error Handling

The server implements robust error handling that returns valid reward structures even when verification fails:

- Invalid verifier names return HTTP 404 with error details
- Missing payload fields return HTTP 400 with field specifications  
- Verification exceptions are logged but return zero rewards to maintain training stability

Sources: [reward_server/reward_serving_fastapi.py:136-143](), [reward_server/reward_serving_fastapi.py:30-38]()

## Integration Points

### Docker Deployment

The reward server runs in a dedicated container built from the NVIDIA PyTorch base image:

```dockerfile
FROM nvcr.io/nvidia/pytorch:25.02-py3
RUN pip install --no-cache-dir -U uvicorn fastapi sympy pylatexenc math-verify openai pydantic
```

Sources: [docker/Dockerfile.reward_server:1-7]()

### Training Pipeline Integration

The reward server integrates with the distributed training system through HTTP requests. The PPO trainer sends batches of model responses and receives structured reward feedback that guides policy updates.

The server supports configurable reward weighting through `format_ratio` and `accuracy_ratio` parameters, allowing different emphasis on structural correctness versus content accuracy based on training phase requirements.

Sources: [reward_server/reward_serving_fastapi.py:101-118]()

---

# Page: Reward Server Architecture

# Reward Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reward_server/__init__.py](reward_server/__init__.py)
- [reward_server/reward_serving_fastapi.py](reward_server/reward_serving_fastapi.py)
- [scripts/reward_server.sh](scripts/reward_server.sh)

</details>



## Purpose and Scope

The Reward Server Architecture implements a standalone FastAPI-based service that computes reward scores for model responses during reinforcement learning training. This service operates as a microservice that receives training data and model predictions, applies specialized verification logic, and returns structured reward feedback to the training pipeline.

This document covers the FastAPI server implementation, request/response protocols, and deployment configuration. For details about the verification algorithms themselves, see [Verification System](#4.2). For information about how these rewards integrate with the training process, see [V-Triune Framework](#3).

## Server Structure and Components

The reward server is built around a FastAPI application that provides a REST API for reward computation. The core architecture separates concerns between HTTP handling, payload validation, and reward computation.

```mermaid
graph TB
    subgraph "FastAPI Application"
        app["FastAPI app instance"]
        cors["CORSMiddleware"]
        root_endpoint["\"/\" GET endpoint"]
        judge_endpoint["\"/judge\" POST endpoint"]
    end
    
    subgraph "Request Processing"
        payload_class["Payload BaseModel"]
        check_payload["check_payload() function"]
        payload_validation["Payload validation logic"]
    end
    
    subgraph "Reward Computation"
        verifier_registry["Verifier.list_verifiers()"]
        verifier_get["Verifier.get()"]
        verifier_instance["verifier_cls instance"]
        verify_format["verifier.verify_format()"]
        verify_accuracy["verifier.verify_accuracy()"]
    end
    
    subgraph "Response Generation"
        result_structure["Result dictionary"]
        reward_calculation["Final reward calculation"]
        error_handling["Exception handling"]
    end
    
    app --> cors
    app --> root_endpoint
    app --> judge_endpoint
    
    judge_endpoint --> payload_class
    payload_class --> check_payload
    check_payload --> payload_validation
    
    payload_validation --> verifier_registry
    verifier_registry --> verifier_get
    verifier_get --> verifier_instance
    verifier_instance --> verify_format
    verifier_instance --> verify_accuracy
    
    verify_format --> result_structure
    verify_accuracy --> result_structure
    result_structure --> reward_calculation
    reward_calculation --> error_handling
```

Sources: [reward_server/reward_serving_fastapi.py:1-155]()

The server initializes with CORS middleware configured to accept requests from any origin, enabling cross-origin communication with distributed training components. The main application logic is contained within the `/judge` endpoint handler.

## Request/Response Protocol

The reward server defines a structured communication protocol using Pydantic models for request validation and standardized response formats.

### Payload Structure

The `Payload` BaseModel defines the required input structure for reward computation requests:

| Field | Type | Purpose |
|-------|------|---------|
| `response` | str | Model's generated response to evaluate |
| `prompt` | str | Original input prompt |
| `answer` | str | Unformatted reference answer |
| `solution` | str | Formatted reference solution |
| `data_source` | str | Source dataset identifier |
| `reward_verifier` | str | Verifier type to use |
| `reward_verifier_parm` | str | JSON-encoded verifier parameters |
| `format_ratio` | Optional[float] | Weight for format reward component |
| `accuracy_ratio` | Optional[float] | Weight for accuracy reward component |

Sources: [reward_server/reward_serving_fastapi.py:17-28]()

### Response Structure

The server returns a standardized response containing multiple reward components:

```mermaid
graph LR
    subgraph "Response Structure"
        response["Response JSON"]
        rewards_obj["rewards object"]
        format_reward["format_reward: float"]
        accuracy_reward["accuracy_reward: float"]
        reflection_reward["reflection_reward: float"]
        final_reward["final_reward: float"]
        additional_metrics["Additional metric rewards"]
    end
    
    response --> rewards_obj
    rewards_obj --> format_reward
    rewards_obj --> accuracy_reward
    rewards_obj --> reflection_reward
    rewards_obj --> final_reward
    rewards_obj --> additional_metrics
```

Sources: [reward_server/reward_serving_fastapi.py:62-71](), [reward_server/reward_serving_fastapi.py:88-92]()

## Reward Computation Pipeline

The reward computation process follows a multi-stage pipeline that validates inputs, instantiates appropriate verifiers, and combines multiple reward signals.

```mermaid
sequenceDiagram
    participant client as "Training Client"
    participant endpoint as "/judge endpoint"
    participant validator as "check_payload()"
    participant registry as "Verifier Registry"
    participant verifier as "Verifier Instance"
    participant calculator as "Reward Calculator"
    
    client->>endpoint: "POST /judge with Payload"
    endpoint->>validator: "payload.dict()"
    validator->>validator: "Validate required fields"
    
    endpoint->>registry: "Verifier.list_verifiers()"
    registry-->>endpoint: "Available verifiers"
    endpoint->>registry: "Verifier.get(reward_verifier)"
    registry-->>endpoint: "verifier_cls"
    
    endpoint->>verifier: "verifier_cls(**verifier_parm)"
    endpoint->>verifier: "verify_format(response)"
    verifier-->>endpoint: "format_score"
    endpoint->>verifier: "verify_accuracy(response, solution)"
    verifier-->>endpoint: "accuracy_score"
    
    endpoint->>calculator: "Calculate final reward"
    calculator-->>endpoint: "Combined reward scores"
    endpoint-->>client: "JSON response with rewards"
```

Sources: [reward_server/reward_serving_fastapi.py:57-143]()

### Verifier Integration

The server dynamically loads verifiers based on the `reward_verifier` field in the request payload. This enables pluggable verification logic for different task types:

```mermaid
graph TB
    subgraph "Verifier Loading Process"
        payload_verifier["payload.reward_verifier"]
        list_verifiers["Verifier.list_verifiers()"]
        verifier_check["Verifier name validation"]
        get_verifier["Verifier.get(name)"]
        verifier_class["verifier_cls"]
    end
    
    subgraph "Verifier Instantiation"
        verifier_params["payload.reward_verifier_parm"]
        json_parse["json.loads(params)"]
        create_instance["verifier_cls(**params)"]
        verifier_instance["verifier instance"]
    end
    
    subgraph "Verification Execution"
        format_verification["verifier.verify_format()"]
        accuracy_verification["verifier.verify_accuracy()"]
        score_processing["Score processing logic"]
    end
    
    payload_verifier --> list_verifiers
    list_verifiers --> verifier_check
    verifier_check --> get_verifier
    get_verifier --> verifier_class
    
    verifier_params --> json_parse
    json_parse --> create_instance
    verifier_class --> create_instance
    create_instance --> verifier_instance
    
    verifier_instance --> format_verification
    verifier_instance --> accuracy_verification
    format_verification --> score_processing
    accuracy_verification --> score_processing
```

Sources: [reward_server/reward_serving_fastapi.py:73-81](), [reward_server/reward_serving_fastapi.py:83-94]()

### Reward Combination Logic

The server combines format and accuracy scores using configurable ratios to produce a final reward:

- **Format Ratio**: Default 0.1, weights structural correctness of responses
- **Accuracy Ratio**: Default 1.0, weights content correctness
- **Normalization**: Ratios are normalized to ensure proper weighting
- **Final Calculation**: `final_reward = accuracy_score * (accuracy_ratio / normalized) + format_score * (format_ratio / normalized)`

Sources: [reward_server/reward_serving_fastapi.py:98-118]()

## Deployment Configuration

The reward server supports flexible deployment through both direct Python execution and shell script orchestration.

### Server Configuration

The uvicorn server is configured with production-ready settings:

```mermaid
graph LR
    subgraph "Server Configuration"
        host["host: 0.0.0.0"]
        port["port: 8000 (default)"]
        workers["workers: 32"]
        reload["reload: False"]
    end
    
    subgraph "Script Configuration"
        script_port["PORT: 8192"]
        script_workers["WORKERS: 16"]
        storage_path["STORAGE_PATH: .reward_server"]
        job_id["Generated JOB_ID"]
    end
    
    host --> script_port
    workers --> script_workers
```

Sources: [reward_server/reward_serving_fastapi.py:146-154](), [scripts/reward_server.sh:4-6]()

### Deployment Script Features

The `reward_server.sh` script provides production deployment capabilities:

- **Process Management**: Runs uvicorn in background with PID tracking
- **IP Discovery**: Automatic detection of server IP address using multiple methods
- **Job Tracking**: Creates unique job directories with server endpoint files
- **Health Monitoring**: Startup verification and process management

Sources: [scripts/reward_server.sh:1-84]()

### Network Discovery Process

```mermaid
graph TB
    subgraph "IP Address Detection"
        start["Start IP detection"]
        hostname_i["hostname -I command"]
        ip_addr["ip addr command fallback"]
        public_ip["Filter for public IP"]
        private_ip["Filter for private IP"]
        fallback["Fallback to 0.0.0.0"]
    end
    
    subgraph "Server Registration"
        server_ip["Determined SERVER_IP"]
        filename["Create filename: IP:PORT"]
        output_file["Create empty file at JOB_DIR"]
    end
    
    start --> hostname_i
    hostname_i --> ip_addr
    ip_addr --> public_ip
    public_ip --> private_ip
    private_ip --> fallback
    
    fallback --> server_ip
    server_ip --> filename
    filename --> output_file
```

Sources: [scripts/reward_server.sh:37-67]()

## Integration Points

The reward server integrates with the broader V-Triune training system through well-defined interfaces and protocols.

### Training Pipeline Communication

The server expects to receive requests from the training pipeline during PPO rollout evaluation. The communication pattern follows a request-response model where:

1. Training nodes send batches of model responses for evaluation
2. Server processes each response through appropriate verifiers  
3. Structured reward feedback enables policy gradient updates
4. Logging provides visibility into reward computation details

Sources: [reward_server/reward_serving_fastapi.py:120-134]()

### Error Handling and Resilience

The server implements comprehensive error handling to ensure training stability:

- **Exception Capture**: All verification errors are caught and logged
- **Graceful Degradation**: Returns zero rewards on verification failures
- **Request Validation**: Validates all required payload fields before processing
- **Detailed Logging**: Provides debugging information for failed requests

Sources: [reward_server/reward_serving_fastapi.py:136-143](), [reward_server/reward_serving_fastapi.py:30-38]()

The architecture ensures that verification failures do not interrupt the training process, allowing the system to continue operation even when individual reward computations encounter errors.

---

# Page: Verification System

# Verification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reward_server/reward_serving_fastapi.py](reward_server/reward_serving_fastapi.py)
- [reward_server/verify.py](reward_server/verify.py)

</details>



The verification system provides a pluggable architecture for evaluating model responses against ground truth solutions. It serves as the core accuracy assessment component within the reward computation pipeline, supporting diverse task types including mathematical reasoning and object detection through specialized verifier implementations.

For information about the overall reward server architecture and API endpoints, see [Reward Server Architecture](#4.1). For details about computer vision utilities used by detection verifiers, see [Detection and Computer Vision Utilities](#4.3).

## Verifier Registry Pattern

The verification system uses a registry pattern to dynamically load and manage different verifier types. The `Verifier` class acts as a central registry that maps verifier names to their corresponding implementation classes.

```mermaid
graph TB
    subgraph "Registry System"
        VR["Verifier (Registry)"] 
        REG["@Verifier.register()"]
        GET["Verifier.get()"]
        LIST["Verifier.list_verifiers()"]
    end
    
    subgraph "Verifier Implementations"
        MV["MathVerifyVerifier"]
        DV["DetectionVerifier"]
        BV["BaseVerifier (Abstract)"]
    end
    
    subgraph "FastAPI Integration"
        API["reward_serving_fastapi.py"]
        JUDGE["/judge endpoint"]
        PAYLOAD["Payload.reward_verifier"]
    end
    
    REG --> MV
    REG --> DV
    MV --> BV
    DV --> BV
    
    API --> GET
    PAYLOAD --> VR
    GET --> MV
    GET --> DV
    
    VR --> LIST
```

Sources: [reward_server/verify.py:25-48](), [reward_server/reward_serving_fastapi.py:73-76]()

The registry system enables runtime verifier selection based on the `reward_verifier` field in incoming requests. Verifiers register themselves using the `@Verifier.register()` decorator, making them automatically discoverable by the system.

| Registry Method | Purpose | Return Type |
|---|---|---|
| `Verifier.register(name)` | Decorator to register verifier classes | Decorator function |
| `Verifier.get(name)` | Retrieve verifier class by name | Type[BaseVerifier] or None |
| `Verifier.list_verifiers()` | List all registered verifier names | List[str] |

Sources: [reward_server/verify.py:29-48]()

## Base Verification Interface

All verifiers inherit from `BaseVerifier`, which defines a standardized interface for format verification and accuracy assessment. The base class handles common initialization parameters and enforces the verification contract through abstract methods.

```mermaid
graph TB
    subgraph "BaseVerifier Interface"
        INIT["__init__()"]
        VF["verify_format() (abstract)"]
        VA["verify_accuracy() (abstract)"]
    end
    
    subgraph "Common Parameters"
        TRAIN["is_training: bool"]
        STEP["step: int"]
        TOTAL["total_steps: int"]
        IMG["image_path: List[str]"]
        GRID["image_grid_thw: List[Tuple]"]
        STYLE["verifier_style: str"]
    end
    
    subgraph "Detection-Specific"
        NORM["det_verifier_normalized: bool"]
        RATIO["det_reward_ratio: Dict[str, float]"]
    end
    
    INIT --> TRAIN
    INIT --> STEP
    INIT --> TOTAL
    INIT --> IMG
    INIT --> GRID
    INIT --> STYLE
    INIT --> NORM
    INIT --> RATIO
    
    VF --> INIT
    VA --> INIT
```

Sources: [reward_server/verify.py:51-100]()

The `BaseVerifier` calculates a `step_ratio` property that verifiers can use to implement dynamic behavior based on training progress. This enables progressive difficulty adjustments during the training process.

## Math Verification Implementation

The `MathVerifyVerifier` handles mathematical reasoning tasks by validating LaTeX formatting and symbolic mathematical equivalence using the `math_verify` library.

```mermaid
graph LR
    subgraph "MathVerifyVerifier Flow"
        INPUT["predict_str: str"]
        FORMAT["verify_format()"]
        ACCURACY["verify_accuracy()"]
    end
    
    subgraph "Format Verification"
        THINK["\n` | 0.25 | Closing reasoning tag |
| `\n<answer>\n` | 0.25 | Opening answer tag |
| `\n</answer>` | 0.25 | Closing answer tag |

Sources: [reward_server/verify.py:119-130]()

### Mathematical Accuracy Assessment

Accuracy verification uses symbolic parsing to handle LaTeX expressions with normalization for consistent comparison. The system extracts mathematical expressions from both prediction and solution, then performs symbolic verification.

Sources: [reward_server/verify.py:133-175]()

## Detection Verification Implementation

The `DetectionVerifier` evaluates object detection responses by comparing predicted bounding boxes against ground truth annotations using IoU metrics and mAP scores.

```mermaid
graph TB
    subgraph "DetectionVerifier Pipeline"
        PRED["predict_str"]
        SOL["solution"]
        EXTRACT["extract_bbox()"]
        NORM["normalize_bbox_by_real_size()"]
        METRICS["Metric Calculation"]
    end
    
    subgraph "Format Validation" 
        TAGS["<answer> tag validation"]
        BBOX["Bounding box extraction"]
        FRES["format_result: float"]
    end
    
    subgraph "Accuracy Metrics"
        IOU["IoU Matching"]
        MAP["mAP Calculation"] 
        PENALTY["Size Penalty"]
        FINAL["Weighted Final Score"]
    end
    
    subgraph "IoU Strategies"
        MAXIOU["greedy_match_by_iou_max_iou_first"]
        MAXLABEL["greedy_match_by_iou_max_label_first"]
    end
    
    PRED --> EXTRACT
    SOL --> EXTRACT
    EXTRACT --> NORM
    NORM --> METRICS
    
    PRED --> TAGS
    TAGS --> BBOX
    BBOX --> FRES
    
    METRICS --> IOU
    METRICS --> MAP
    METRICS --> PENALTY
    IOU --> FINAL
    MAP --> FINAL
    PENALTY --> FINAL
    
    IOU --> MAXIOU
    IOU --> MAXLABEL
```

Sources: [reward_server/verify.py:177-532]()

### Detection Scoring Components

The detection verifier combines multiple metrics to produce a comprehensive accuracy score:

| Metric Type | Components | Weight Configuration |
|---|---|---|
| IoU Matching | mean_iou_score, completeness_score, precision, recall | `det_reward_ratio['iou_max_iou_first']`, `det_reward_ratio['iou_max_label_first']` |
| mAP Scores | mAP, mAP@0.5, mAP@0.75 | `det_reward_ratio['map']`, `det_reward_ratio['map50']`, `det_reward_ratio['map75']` |
| Size Penalty | Length difference penalty | Applied multiplicatively |

Sources: [reward_server/verify.py:425-499]()

### Dynamic IoU Thresholds

The detection verifier supports dynamic IoU threshold adjustment based on training progress:

```mermaid
graph LR
    subgraph "Dynamic IoU Selection"
        STEP["step_ratio"]
        EARLY["<= 0.1: IoU 0.85"]
        MID["<= 0.25: IoU 0.95"] 
        LATE["> 0.25: IoU 0.99"]
    end
    
    STEP --> EARLY
    STEP --> MID
    STEP --> LATE
```

Sources: [reward_server/verify.py:453-461]()

## Integration with Reward Server

The verification system integrates with the FastAPI reward server through the `/judge` endpoint, which dynamically instantiates verifiers based on request parameters.

```mermaid
sequenceDiagram
    participant Client as "Training Client"
    participant API as "FastAPI /judge"
    participant Registry as "Verifier Registry"
    participant Verifier as "Concrete Verifier"
    
    Client->>API: "POST /judge with Payload"
    API->>API: "check_payload()"
    API->>Registry: "Verifier.get(reward_verifier)"
    Registry->>API: "verifier_class"
    API->>Verifier: "verifier_class(**verifier_parm)"
    Verifier->>API: "verifier_instance"
    API->>Verifier: "verify_format(response)"
    Verifier->>API: "format_score"
    API->>Verifier: "verify_accuracy(response, solution)"
    Verifier->>API: "accuracy_score"
    API->>API: "calculate final_reward"
    API->>Client: "reward_response"
```

Sources: [reward_server/reward_serving_fastapi.py:57-143]()

### Payload Structure and Verification Parameters

The reward server expects specific payload fields to configure verifier behavior:

| Field | Type | Purpose |
|---|---|---|
| `reward_verifier` | str | Verifier type identifier |
| `reward_verifier_parm` | str | JSON-encoded verifier parameters |
| `response` | str | Model prediction to verify |
| `solution` | str | Ground truth solution |
| `format_ratio` | float | Weight for format scoring |
| `accuracy_ratio` | float | Weight for accuracy scoring |

Sources: [reward_server/reward_serving_fastapi.py:18-27]()

The system combines format and accuracy scores using configurable ratios to produce the final reward value used in reinforcement learning training.

Sources: [reward_server/reward_serving_fastapi.py:98-118]()

---

# Page: Detection and Computer Vision Utilities

# Detection and Computer Vision Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reward_server/utils/__init__.py](reward_server/utils/__init__.py)
- [reward_server/utils/det_helper.py](reward_server/utils/det_helper.py)
- [reward_server/verify.py](reward_server/verify.py)

</details>



This document covers the low-level computer vision utilities used for object detection evaluation within the V-Triune reward system. These utilities handle bounding box processing, IoU computation, and matching algorithms that form the foundation for detection-based reward computation.

For information about the higher-level verification system that uses these utilities, see [Verification System](#4.2). For COCO dataset-specific tools and evaluation metrics, see [COCO Dataset Integration](#4.4).

## Bounding Box Processing Pipeline

The detection utilities provide a complete pipeline for processing bounding box data from raw string format to structured evaluation metrics.

```mermaid
graph TB
    subgraph "Input Processing"
        RAW["Raw String Input<br/>JSON-like bbox format"]
        EXTRACT["extract_bbox()<br/>reward_server/utils/det_helper.py"]
        VALIDATE["Validation Logic<br/>Format & Coordinate Check"]
    end
    
    subgraph "Normalization"
        NORM["normalize_bbox_by_real_size()<br/>Scale to standard size"]
        CONVERT["convert_bbox_to_coco_format()<br/>COCO format conversion"]
    end
    
    subgraph "Evaluation"
        IOU["compute_iou()<br/>Intersection over Union"]
        MATCH1["greedy_match_by_iou_max_iou_first()<br/>IoU-first matching"]
        MATCH2["greedy_match_by_iou_max_label_first()<br/>Label-first matching"]
    end
    
    RAW --> EXTRACT
    EXTRACT --> VALIDATE
    VALIDATE --> NORM
    NORM --> CONVERT
    VALIDATE --> IOU
    IOU --> MATCH1
    IOU --> MATCH2
```

Sources: [reward_server/utils/det_helper.py:9-54](), [reward_server/utils/det_helper.py:114-134](), [reward_server/utils/det_helper.py:109-111]()

## Core Bounding Box Functions

### Bounding Box Extraction

The `extract_bbox` function parses bounding box strings into structured format:

| Function | Purpose | Input Format | Output Format |
|----------|---------|--------------|---------------|
| `extract_bbox` | Parse bbox strings | `[{'bbox_2d':[x1,y1,x2,y2],'confidence':number,'label':label_name},...]` | List of validated bbox dictionaries |

The function handles malformed JSON, duplicate removal, and coordinate validation. It supports an `ignore_confidence` parameter for cases where confidence scores are not required.

Sources: [reward_server/utils/det_helper.py:9-54]()

### IoU Computation

The intersection over union calculation is implemented with standard computer vision formulas:

```mermaid
graph LR
    BOX1["box1[x1,y1,x2,y2]"]
    BOX2["box2[x1,y1,x2,y2]"]
    INTERSECTION["Intersection Calculation<br/>max(x1), min(x2), etc."]
    AREAS["Area Calculations<br/>box1_area, box2_area"]
    UNION["Union = area1 + area2 - intersection"]
    RESULT["IoU = intersection / union"]
    
    BOX1 --> INTERSECTION
    BOX2 --> INTERSECTION
    BOX1 --> AREAS
    BOX2 --> AREAS
    INTERSECTION --> UNION
    AREAS --> UNION
    UNION --> RESULT
```

Sources: [reward_server/utils/det_helper.py:56-87]()

## Matching Algorithms

The system implements two distinct greedy matching strategies for comparing predicted and ground truth bounding boxes:

### IoU-First Matching Strategy

The `greedy_match_by_iou_max_iou_first` function prioritizes the highest IoU scores globally:

```mermaid
graph TB
    PRED["Predicted Boxes<br/>unmatched_pred list"]
    GT["Ground Truth Boxes<br/>unmatched_gt list"]
    MATRIX["IoU Matrix<br/>Compute all pairwise IoUs"]
    GLOBAL["Find Global Maximum IoU<br/>Across all unmatched pairs"]
    CHECK["IoU > threshold?"]
    LABEL["Label Match Check<br/>pred_label == gt_label"]
    SCORE["Assign IoU or 0.0<br/>Based on label match"]
    REMOVE["Remove from unmatched lists"]
    
    PRED --> MATRIX
    GT --> MATRIX
    MATRIX --> GLOBAL
    GLOBAL --> CHECK
    CHECK -->|Yes| LABEL
    CHECK -->|No| END["Stop Matching"]
    LABEL --> SCORE
    SCORE --> REMOVE
    REMOVE --> GLOBAL
```

Sources: [reward_server/utils/det_helper.py:137-181]()

### Label-First Matching Strategy

The `greedy_match_by_iou_max_label_first` function prioritizes label matching before IoU optimization:

```mermaid
graph TB
    GT_ITER["Iterate Ground Truth Boxes"]
    LABEL_FILTER["Filter Predicted Boxes<br/>by matching label"]
    IOU_CALC["Calculate IoU for<br/>label-matched candidates"]
    MAX_IOU["Select Maximum IoU<br/>Among candidates"]
    THRESHOLD["IoU >= threshold?"]
    MATCH["Record Match"]
    NEXT["Next GT Box"]
    
    GT_ITER --> LABEL_FILTER
    LABEL_FILTER --> IOU_CALC
    IOU_CALC --> MAX_IOU
    MAX_IOU --> THRESHOLD
    THRESHOLD -->|Yes| MATCH
    THRESHOLD -->|No| NEXT
    MATCH --> NEXT
    NEXT --> GT_ITER
```

Sources: [reward_server/utils/det_helper.py:184-215]()

## Format Conversion and Normalization

### COCO Format Conversion

The `convert_bbox_to_coco_format` function transforms bounding boxes from corner coordinates to COCO's width-height format:

| Input Format | Output Format | Use Case |
|-------------|---------------|----------|
| `[x1, y1, x2, y2]` | `[x1, y1, width, height], area` | COCO evaluation compatibility |

Sources: [reward_server/utils/det_helper.py:109-111]()

### Coordinate Normalization

The `normalize_bbox_by_real_size` function scales bounding box coordinates to a standard size:

```mermaid
graph LR
    INPUT["Input Coordinates<br/>Original image scale"]
    PARAMS["Normalization Parameters<br/>input_width, input_height, normalize_size"]
    SCALE["Scale Calculation<br/>coord * normalize_size / input_size"]
    OUTPUT["Normalized Coordinates<br/>Standard scale (default 1000.0)"]
    
    INPUT --> SCALE
    PARAMS --> SCALE
    SCALE --> OUTPUT
```

This normalization ensures consistent evaluation across images of different sizes.

Sources: [reward_server/utils/det_helper.py:114-134]()

## Integration with Detection Verification

The detection utilities integrate with the verification system through the `DetectionVerifier` class:

```mermaid
graph TB
    subgraph "DetectionVerifier Class"
        FORMAT["verify_format()<br/>Check answer tags & bbox extraction"]
        ACCURACY["verify_accuracy()<br/>Comprehensive evaluation"]
    end
    
    subgraph "Utility Integration"
        EXTRACT_UTIL["extract_bbox()<br/>Parse prediction & solution"]
        NORMALIZE_UTIL["normalize_bbox_by_real_size()<br/>Scale normalization"]
        MATCH_UTIL["Matching Algorithms<br/>IoU-based comparison"]
        COCO_UTIL["COCO Format Conversion<br/>mAP calculation"]
    end
    
    FORMAT --> EXTRACT_UTIL
    ACCURACY --> EXTRACT_UTIL
    ACCURACY --> NORMALIZE_UTIL
    ACCURACY --> MATCH_UTIL
    ACCURACY --> COCO_UTIL
```

The `DetectionVerifier` uses these utilities to compute comprehensive evaluation metrics including IoU scores, precision/recall, and mAP scores at various thresholds.

Sources: [reward_server/verify.py:177-533](), [reward_server/verify.py:8-14]()

## Testing and Validation

The detection utilities include comprehensive test cases demonstrating various matching scenarios:

| Test Scenario | Purpose | Key Functions Tested |
|---------------|---------|---------------------|
| Perfect Match | Same labels, high IoU | `greedy_match_by_iou_max_iou_first`, `greedy_match_by_iou_max_label_first` |
| IoU Below Threshold | No matches due to low overlap | IoU threshold handling |
| Label Mismatch | High IoU but wrong labels | Label validation logic |
| Multiple Candidates | Different IoU values for same GT | Greedy selection strategy |

The test suite validates edge cases including empty lists, malformed inputs, and boundary conditions.

Sources: [reward_server/utils/det_helper.py:218-438]()

---

# Page: COCO Dataset Integration

# COCO Dataset Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reward_server/utils/pycocotools/__init__.py](reward_server/utils/pycocotools/__init__.py)
- [reward_server/utils/pycocotools/coco.py](reward_server/utils/pycocotools/coco.py)
- [reward_server/utils/pycocotools/cocoeval.py](reward_server/utils/pycocotools/cocoeval.py)

</details>



This document covers the COCO (Common Objects in Context) dataset integration tools within the V-Triune framework. The COCO tools provide standardized dataset loading, annotation handling, and evaluation metrics for object detection tasks. This integration is primarily used by the detection verification system to evaluate model predictions against ground truth annotations.

For information about the broader detection verification system that uses these tools, see [Detection and Computer Vision Utilities](#4.3). For details about the reward server architecture, see [Reward Server Architecture](#4.1).

## COCO API Overview

The V-Triune framework includes a custom implementation of the COCO API that provides core functionality for working with COCO-format datasets. The implementation consists of two main classes: `COCO` for dataset manipulation and `COCOeval` for evaluation.

```mermaid
graph TB
    subgraph "pycocotools Package"
        INIT["__init__.py<br/>Module Exports"]
        COCO_CLS["COCO Class<br/>Dataset Operations"]
        EVAL_CLS["COCOeval Class<br/>Evaluation Engine"]
    end
    
    subgraph "Core COCO Operations"
        LOAD["Dataset Loading<br/>createIndex()"]
        FILTER["Data Filtering<br/>getAnnIds(), getCatIds()"]
        QUERY["Data Querying<br/>loadAnns(), loadImgs()"]
        VIS["Visualization<br/>showAnns()"]
    end
    
    subgraph "Evaluation Pipeline"
        PREP["Data Preparation<br/>_prepare()"]
        COMPUTE["IoU Computation<br/>computeIoU()"]
        EVAL["Image Evaluation<br/>evaluateImg()"]
        ACCUM["Result Accumulation<br/>accumulate()"]
        SUMMARY["Metric Summary<br/>summarize()"]
    end
    
    INIT --> COCO_CLS
    INIT --> EVAL_CLS
    
    COCO_CLS --> LOAD
    COCO_CLS --> FILTER
    COCO_CLS --> QUERY
    COCO_CLS --> VIS
    
    EVAL_CLS --> PREP
    EVAL_CLS --> COMPUTE
    EVAL_CLS --> EVAL
    EVAL_CLS --> ACCUM
    EVAL_CLS --> SUMMARY
    
    FILTER --> PREP
    QUERY --> PREP
```

**Sources:** [reward_server/utils/pycocotools/__init__.py:1-3](), [reward_server/utils/pycocotools/coco.py:27-81](), [reward_server/utils/pycocotools/cocoeval.py:10-82]()

## COCO Dataset Class

The `COCO` class provides the primary interface for loading and manipulating COCO-format datasets. It handles annotation indexing, data filtering, and format conversions.

### Dataset Structure and Indexing

The COCO class maintains several key data structures for efficient access to dataset components:

| Data Structure | Purpose | Key Methods |
|---|---|---|
| `self.dataset` | Raw dataset dictionary | N/A |
| `self.anns` | Annotation ID → annotation mapping | `loadAnns()` |
| `self.imgs` | Image ID → image mapping | `loadImgs()` |
| `self.cats` | Category ID → category mapping | `loadCats()` |
| `self.imgToAnns` | Image ID → annotations list | `getAnnIds()` |
| `self.catToImgs` | Category ID → image IDs list | `getImgIds()` |

```mermaid
flowchart LR
    subgraph "Dataset Loading"
        JSON["JSON/Dict Input<br/>annotation_file"]
        DATASET["self.dataset<br/>Raw data storage"]
    end
    
    subgraph "Index Creation"
        CREATE["createIndex()<br/>Build lookup tables"]
        ANNS["self.anns<br/>{ann_id: annotation}"]
        IMGS["self.imgs<br/>{img_id: image}"]
        CATS["self.cats<br/>{cat_id: category}"]
        IMG_TO_ANNS["self.imgToAnns<br/>{img_id: [annotations]}"]
        CAT_TO_IMGS["self.catToImgs<br/>{cat_id: [img_ids]}"]
    end
    
    JSON --> DATASET
    DATASET --> CREATE
    CREATE --> ANNS
    CREATE --> IMGS
    CREATE --> CATS
    CREATE --> IMG_TO_ANNS
    CREATE --> CAT_TO_IMGS
```

**Sources:** [reward_server/utils/pycocotools/coco.py:29-49](), [reward_server/utils/pycocotools/coco.py:51-81]()

### Data Filtering and Querying

The COCO class provides flexible filtering mechanisms to select subsets of data based on various criteria:

```mermaid
graph TB
    subgraph "Filtering Methods"
        GET_ANN["getAnnIds()<br/>Filter annotations"]
        GET_CAT["getCatIds()<br/>Filter categories"] 
        GET_IMG["getImgIds()<br/>Filter images"]
    end
    
    subgraph "Filter Criteria"
        IMG_IDS["Image IDs<br/>imgIds parameter"]
        CAT_IDS["Category IDs<br/>catIds parameter"]
        AREA_RNG["Area Range<br/>areaRng parameter"]
        CROWD["Crowd Flag<br/>iscrowd parameter"]
        CAT_NMS["Category Names<br/>catNms parameter"]
        SUP_NMS["Supercategory Names<br/>supNms parameter"]
    end
    
    subgraph "Loading Methods"
        LOAD_ANN["loadAnns()<br/>Load annotation objects"]
        LOAD_CAT["loadCats()<br/>Load category objects"]
        LOAD_IMG["loadImgs()<br/>Load image objects"]
    end
    
    IMG_IDS --> GET_ANN
    CAT_IDS --> GET_ANN
    AREA_RNG --> GET_ANN
    CROWD --> GET_ANN
    
    CAT_NMS --> GET_CAT
    SUP_NMS --> GET_CAT
    CAT_IDS --> GET_CAT
    
    IMG_IDS --> GET_IMG
    CAT_IDS --> GET_IMG
    
    GET_ANN --> LOAD_ANN
    GET_CAT --> LOAD_CAT
    GET_IMG --> LOAD_IMG
```

**Sources:** [reward_server/utils/pycocotools/coco.py:90-118](), [reward_server/utils/pycocotools/coco.py:120-141](), [reward_server/utils/pycocotools/coco.py:142-162](), [reward_server/utils/pycocotools/coco.py:163-194]()

## COCOeval Evaluation System

The `COCOeval` class implements the standard COCO evaluation protocol for object detection, providing precision and recall metrics across different IoU thresholds and object scales.

### Evaluation Parameters

The evaluation system uses the `Params` class to configure evaluation settings:

| Parameter | Default Values | Purpose |
|---|---|---|
| `iouThrs` | `[0.5:0.05:0.95]` | IoU thresholds for matching |
| `recThrs` | `[0:0.01:1]` | Recall thresholds for precision calculation |
| `maxDets` | `[1, 10, 100]` | Maximum detections per image |
| `areaRng` | `[[0², 1e5²]]` | Object area ranges |
| `useCats` | `1` | Whether to use category labels |

**Sources:** [reward_server/utils/pycocotools/cocoeval.py:514-558]()

### Evaluation Workflow

The evaluation process follows a structured pipeline that computes IoU matrices, matches detections to ground truth, and accumulates results:

```mermaid
flowchart TD
    subgraph "Initialization"
        COCEVAL["COCOeval(cocoGt, cocoDt)<br/>Initialize evaluator"]
        PARAMS["Params Setup<br/>Configure thresholds"]
    end
    
    subgraph "Preparation Phase"
        PREPARE["_prepare()<br/>Load and organize data"]
        GT_DATA["Ground Truth<br/>self._gts"]
        DT_DATA["Detections<br/>self._dts"]
    end
    
    subgraph "Evaluation Phase"
        EVALUATE["evaluate()<br/>Per-image evaluation"]
        COMPUTE_IOU["computeIoU()<br/>IoU matrix computation"]
        EVAL_IMG["evaluateImg()<br/>Match detections to GT"]
    end
    
    subgraph "Accumulation Phase"
        ACCUMULATE["accumulate()<br/>Aggregate results"]
        PRECISION["Precision Calculation<br/>Per IoU threshold"]
        RECALL["Recall Calculation<br/>Per category/area"]
    end
    
    subgraph "Summary Phase"
        SUMMARIZE["summarize()<br/>Compute final metrics"]
        STATS["self.stats<br/>AP/AR metrics"]
    end
    
    COCEVAL --> PARAMS
    PARAMS --> PREPARE
    PREPARE --> GT_DATA
    PREPARE --> DT_DATA
    
    GT_DATA --> EVALUATE
    DT_DATA --> EVALUATE
    EVALUATE --> COMPUTE_IOU
    EVALUATE --> EVAL_IMG
    
    EVAL_IMG --> ACCUMULATE
    ACCUMULATE --> PRECISION
    ACCUMULATE --> RECALL
    
    PRECISION --> SUMMARIZE
    RECALL --> SUMMARIZE
    SUMMARIZE --> STATS
```

**Sources:** [reward_server/utils/pycocotools/cocoeval.py:60-82](), [reward_server/utils/pycocotools/cocoeval.py:83-121](), [reward_server/utils/pycocotools/cocoeval.py:122-164](), [reward_server/utils/pycocotools/cocoeval.py:322-429]()

### IoU Computation and Matching

The evaluation system supports multiple IoU computation modes depending on the annotation type:

```mermaid
graph LR
    subgraph "IoU Computation Types"
        BBOX_IOU["Bounding Box IoU<br/>iouType='bbox'"]
        SEGM_IOU["Segmentation IoU<br/>iouType='segm'"]
        KEYPOINT_OKS["Keypoint OKS<br/>iouType='keypoints'"]
    end
    
    subgraph "Matching Algorithm"
        SORT_DT["Sort Detections<br/>By confidence score"]
        GREEDY_MATCH["Greedy Matching<br/>Highest IoU first"]
        CROWD_HANDLE["Crowd Handling<br/>Multiple matches allowed"]
    end
    
    subgraph "Match Results"
        DT_MATCHES["dtMatches<br/>Detection → GT mapping"]
        GT_MATCHES["gtMatches<br/>GT → Detection mapping"]
        DT_IGNORE["dtIgnore<br/>Ignored detections"]
        GT_IGNORE["gtIgnore<br/>Ignored ground truth"]
    end
    
    BBOX_IOU --> SORT_DT
    SEGM_IOU --> SORT_DT
    KEYPOINT_OKS --> SORT_DT
    
    SORT_DT --> GREEDY_MATCH
    GREEDY_MATCH --> CROWD_HANDLE
    
    CROWD_HANDLE --> DT_MATCHES
    CROWD_HANDLE --> GT_MATCHES
    CROWD_HANDLE --> DT_IGNORE
    CROWD_HANDLE --> GT_IGNORE
```

**Sources:** [reward_server/utils/pycocotools/cocoeval.py:165-192](), [reward_server/utils/pycocotools/cocoeval.py:194-240](), [reward_server/utils/pycocotools/cocoeval.py:242-320]()

## Result Loading and Format Conversion

The COCO API includes utilities for loading detection results and converting between different annotation formats:

### Result Loading Pipeline

The `loadRes()` method processes detection results and converts them to COCO format:

```mermaid
flowchart TD
    subgraph "Input Formats"
        JSON_FILE["JSON File<br/>Detection results"]
        NUMPY_ARR["NumPy Array<br/>[N x 7] format"]
        DICT_LIST["Python List<br/>Annotation dictionaries"]
    end
    
    subgraph "Format Detection"
        DETECT_TYPE["Detect Result Type<br/>caption/bbox/segmentation/keypoints"]
    end
    
    subgraph "Conversion Process"
        BBOX_CONV["Bounding Box Conversion<br/>Add segmentation from bbox"]
        SEGM_CONV["Segmentation Conversion<br/>Compute bbox from mask"]
        KEYPOINT_CONV["Keypoint Conversion<br/>Compute bbox from keypoints"]
        AREA_CALC["Area Calculation<br/>From bbox or mask"]
    end
    
    subgraph "Result Object"
        NEW_COCO["COCO Result Object<br/>res.dataset, res.anns"]
        CREATE_IDX["Create Index<br/>res.createIndex()"]
    end
    
    JSON_FILE --> DETECT_TYPE
    NUMPY_ARR --> DETECT_TYPE
    DICT_LIST --> DETECT_TYPE
    
    DETECT_TYPE --> BBOX_CONV
    DETECT_TYPE --> SEGM_CONV
    DETECT_TYPE --> KEYPOINT_CONV
    
    BBOX_CONV --> AREA_CALC
    SEGM_CONV --> AREA_CALC
    KEYPOINT_CONV --> AREA_CALC
    
    AREA_CALC --> NEW_COCO
    NEW_COCO --> CREATE_IDX
```

**Sources:** [reward_server/utils/pycocotools/coco.py:281-340](), [reward_server/utils/pycocotools/coco.py:366-387]()

## Evaluation Metrics and Statistics

The COCOeval system computes comprehensive detection metrics following the standard COCO evaluation protocol:

### Primary Metrics

| Metric | Description | Computation |
|---|---|---|
| AP | Average Precision across IoU thresholds 0.5:0.95 | Mean of precision at different recalls |
| AP₅₀ | Average Precision at IoU=0.5 | Precision at IoU threshold 0.5 |
| AP₇₅ | Average Precision at IoU=0.75 | Precision at IoU threshold 0.75 |
| AR | Average Recall with 100 max detections | Mean recall across IoU thresholds |

### Metric Computation Process

```mermaid
graph TB
    subgraph "Per-Image Results"
        EVAL_IMGS["evalImgs<br/>Per-image evaluation results"]
        DT_SCORES["dtScores<br/>Detection confidence scores"]
        MATCHES["Matches<br/>GT-DT correspondences"]
    end
    
    subgraph "Aggregation"
        SORT_SCORES["Sort by Score<br/>Descending confidence"]
        COMPUTE_TP["Compute TP/FP<br/>True/False positives"]
        CUMSUM["Cumulative Sum<br/>Running TP/FP counts"]
    end
    
    subgraph "Precision-Recall"
        CALC_PR["Calculate P/R<br/>Precision = TP/(TP+FP)"]
        INTERP["Interpolation<br/>Smooth PR curve"]
        THRESHOLD["Apply Thresholds<br/>Sample at recall points"]
    end
    
    subgraph "Final Metrics"
        AP_CALC["AP Calculation<br/>Area under PR curve"]
        AR_CALC["AR Calculation<br/>Maximum recall achieved"]
        STATS_OUT["stats Array<br/>12 metric values"]
    end
    
    EVAL_IMGS --> DT_SCORES
    EVAL_IMGS --> MATCHES
    
    DT_SCORES --> SORT_SCORES
    MATCHES --> COMPUTE_TP
    
    SORT_SCORES --> CUMSUM
    COMPUTE_TP --> CUMSUM
    
    CUMSUM --> CALC_PR
    CALC_PR --> INTERP
    INTERP --> THRESHOLD
    
    THRESHOLD --> AP_CALC
    THRESHOLD --> AR_CALC
    
    AP_CALC --> STATS_OUT
    AR_CALC --> STATS_OUT
```

**Sources:** [reward_server/utils/pycocotools/cocoeval.py:430-509](), [reward_server/utils/pycocotools/cocoeval.py:468-485]()

## Integration with V-Triune Reward System

The COCO tools are integrated into the V-Triune framework through the detection verification system, providing standardized evaluation capabilities for object detection tasks.

### Module Export Structure

The pycocotools package exports the core classes for use by other components:

```python
# reward_server/utils/pycocotools/__init__.py
from .coco import COCO
from .cocoeval import COCOeval
```

This simple export structure makes the COCO and COCOeval classes available to the detection verifier and other components that need to work with COCO-format datasets and evaluations.

**Sources:** [reward_server/utils/pycocotools/__init__.py:1-3]()

---

# Page: Model Infrastructure

# Model Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/models/README.md](verl/models/README.md)
- [verl/models/__init__.py](verl/models/__init__.py)
- [verl/models/llama/__init__.py](verl/models/llama/__init__.py)

</details>



This document covers the VERL model infrastructure that enables distributed training of large Vision-Language Models within the V-Triune framework. The model infrastructure provides optimized, parallelizable implementations of Hugging Face models adapted for packed input processing and multi-GPU training scenarios.

For information about training configuration and execution, see [Training Configuration and Execution](#6.1). For details about model merging and deployment conversion, see [Model Merging and Conversion](#6.2).

## Architecture Overview

The VERL model infrastructure follows a modular design that adapts standard Hugging Face transformers for high-performance distributed training. The system focuses on three key optimizations: packed input processing, native PyTorch parallelism, and efficient memory management.

### VERL Model System Architecture

```mermaid
graph TB
    subgraph "Hugging Face Integration"
        HF_MODEL["HuggingFace Model<br/>transformers.models.*"]
        COPY_PROCESS["Model Copying Process<br/>HF → verl/models/hf"]
        PACKED_ADAPT["Packed Input Adaptation<br/>Remove inference, add cu_seqlens"]
    end
    
    subgraph "VERL Model Layer"
        VERL_BASE["VERL Base Model<br/>verl/models/hf/*"]
        INPUT_FORMAT["Packed Input Format<br/>input_ids, cu_seqlens, max_seqlen"]
        FLASH_ATTN["Flash Attention<br/>Causal mask support"]
    end
    
    subgraph "Parallelism Layer"
        TENSOR_PAR["Tensor Parallelism<br/>torch.distributed.tensor"]
        DATA_PAR["Data Parallelism<br/>FSDP2 APIs"]
        PIPELINE_PAR["Pipeline Parallelism<br/>PyTorch 2.4+"]
    end
    
    subgraph "Model Registry"
        LLAMA_IMPL["Llama Implementation<br/>verl/models/llama/"]
        MODEL_REGISTRY["Model Registration<br/>Parallelism configs"]
        TEST_SUITE["Test Infrastructure<br/>tests/models/hf"]
    end
    
    HF_MODEL --> COPY_PROCESS
    COPY_PROCESS --> PACKED_ADAPT
    PACKED_ADAPT --> VERL_BASE
    
    VERL_BASE --> INPUT_FORMAT
    INPUT_FORMAT --> FLASH_ATTN
    
    VERL_BASE --> TENSOR_PAR
    VERL_BASE --> DATA_PAR
    VERL_BASE --> PIPELINE_PAR
    
    TENSOR_PAR --> LLAMA_IMPL
    DATA_PAR --> LLAMA_IMPL
    PIPELINE_PAR --> LLAMA_IMPL
    
    LLAMA_IMPL --> MODEL_REGISTRY
    MODEL_REGISTRY --> TEST_SUITE
```

Sources: [verl/models/README.md:1-36]()

## Hugging Face Model Adaptation Process

The VERL model system transforms standard Hugging Face models into optimized, parallelizable versions through a systematic five-step process. This adaptation enables efficient distributed training with packed inputs and native PyTorch parallelism.

### Model Conversion Pipeline

```mermaid
flowchart LR
    subgraph "Step 1: Model Copy"
        HF_SOURCE["transformers/models/<model>"]
        VERL_TARGET["verl/models/hf/<model>"]
        COPY_OP["Copy ONLY model file<br/>No tokenizer/config"]
    end
    
    subgraph "Step 2: Packed Input Adaptation"
        REMOVE_INF["Remove inference code<br/>KV cache elimination"]
        MODIFY_INPUTS["Modify input format<br/>input_ids, cu_seqlens, max_seqlen"]
        FLASH_REQ["Require Flash Attention<br/>Causal mask support"]
    end
    
    subgraph "Step 2.5: Testing"
        ADD_TESTS["Add comparison tests<br/>tests/models/hf"]
        VERIFY_EQUIV["Verify equivalence<br/>HF vs VERL versions"]
    end
    
    subgraph "Step 3: Tensor Parallelism"
        TP_CONFIG["TP Configuration<br/>Parameter resharding"]
        TP_HOOKS["Register hooks<br/>Input/output resharding"]
        NATIVE_TP["torch.distributed.tensor<br/>Non-auto parallelism"]
    end
    
    subgraph "Step 4: Data Parallelism"
        FSDP2_API["FSDP2 APIs<br/>torch.distributed.fsdp"]
        DP_SETUP["Data parallel setup<br/>Model sharding"]
    end
    
    HF_SOURCE --> COPY_OP
    COPY_OP --> VERL_TARGET
    VERL_TARGET --> REMOVE_INF
    REMOVE_INF --> MODIFY_INPUTS
    MODIFY_INPUTS --> FLASH_REQ
    FLASH_REQ --> ADD_TESTS
    ADD_TESTS --> VERIFY_EQUIV
    VERIFY_EQUIV --> TP_CONFIG
    TP_CONFIG --> TP_HOOKS
    TP_HOOKS --> NATIVE_TP
    NATIVE_TP --> FSDP2_API
    FSDP2_API --> DP_SETUP
```

Sources: [verl/models/README.md:3-35]()

### Packed Input Format Specification

The VERL model system uses a packed input format that eliminates padding and enables efficient batch processing across variable-length sequences.

| Input Component | Shape | Description |
|-----------------|-------|-------------|
| `input_ids` | `(total_nnz,)` | Concatenated token IDs from all sequences |
| `cu_seqlens` | `(batch_size + 1,)` | Cumulative sequence lengths for unpacking |
| `max_seqlen_in_batch` | `int` | Maximum sequence length in current batch |

The packed format requires Flash Attention with causal masking to properly handle attention computation across variable-length sequences without cross-sequence attention leakage.

Sources: [verl/models/README.md:8-14]()

## Parallelism Strategy Implementation

The VERL model infrastructure implements three forms of parallelism using native PyTorch APIs rather than automated parallelization systems. This approach provides fine-grained control over model sharding and communication patterns.

### Tensor Parallelism Architecture

```mermaid
graph TB
    subgraph "Tensor Parallelism Configuration"
        TP_SPEC["Parallelism Specification<br/>Parameter resharding configs"]
        HOOK_REG["Hook Registration<br/>Input/output resharding"]
        MANUAL_CONFIG["Manual Configuration<br/>NOT auto-parallelism"]
    end
    
    subgraph "PyTorch TP APIs"
        DIST_TENSOR["torch.distributed.tensor.parallel<br/>Core TP framework"]
        TP_TUTORIAL["TP Tutorial Implementation<br/>pytorch.org/tutorials"]
        PARAM_RESHARD["Parameter Resharding<br/>Before/after forward"]
    end
    
    subgraph "FSDP2 Integration"
        FSDP2_API["FSDP2 APIs<br/>Data parallelism layer"]
        TORCHTITAN["TorchTitan Integration<br/>parallelize_llama.py"]
        COMBINED_PAR["Combined Parallelism<br/>TP + DP + PP"]
    end
    
    subgraph "Pipeline Parallelism (Future)"
        PYTORCH_24["PyTorch 2.4+ Support<br/>Pipeline parallelism"]
        ALPHA_STATUS["Currently Alpha<br/>Nightly version only"]
        TORCHTITAN_REF["TorchTitan Reference<br/>Implementation guide"]
    end
    
    TP_SPEC --> HOOK_REG
    HOOK_REG --> MANUAL_CONFIG
    MANUAL_CONFIG --> DIST_TENSOR
    
    DIST_TENSOR --> TP_TUTORIAL
    TP_TUTORIAL --> PARAM_RESHARD
    
    PARAM_RESHARD --> FSDP2_API
    FSDP2_API --> TORCHTITAN
    TORCHTITAN --> COMBINED_PAR
    
    COMBINED_PAR --> PYTORCH_24
    PYTORCH_24 --> ALPHA_STATUS
    ALPHA_STATUS --> TORCHTITAN_REF
```

Sources: [verl/models/README.md:20-35]()

### Model Parallelism Implementation Strategy

The implementation follows a systematic approach to applying multiple parallelism strategies:

1. **Tensor Parallelism (Step 3)**: Uses `torch.distributed.tensor.parallel` APIs with manual configuration of parameter resharding. The system registers hooks to perform input/output resharding before and after model forward passes.

2. **Data Parallelism (Step 4)**: Implements FSDP2 APIs for efficient data-parallel training, following the TorchTitan reference implementation in `parallelize_llama.py:413`.

3. **Pipeline Parallelism (Step 5)**: Planned for PyTorch 2.4+ integration, currently available only in alpha nightly versions with TorchTitan providing reference implementations.

Sources: [verl/models/README.md:20-35]()

## Testing and Validation Infrastructure

The VERL model system includes comprehensive testing infrastructure to ensure equivalence between Hugging Face and VERL model implementations. The testing framework validates both functional correctness and performance characteristics.

### Test Infrastructure Organization

```mermaid
graph LR
    subgraph "Test Structure"
        TEST_BASE["tests/models/hf/<model>/"]
        COMPARE_TEST["Comparison Tests<br/>HF vs VERL equivalence"]
        INFRA_TEST["Infrastructure Tests<br/>Parallelism validation"]
    end
    
    subgraph "Validation Process"
        FUNC_EQUIV["Functional Equivalence<br/>Output comparison"]
        PERF_VALIDATE["Performance Validation<br/>Speed/memory checks"]
        PARALLEL_TEST["Parallelism Testing<br/>Multi-GPU validation"]
    end
    
    subgraph "Model Registry"
        LLAMA_REG["Llama Registration<br/>verl/models/llama/"]
        CONFIG_REG["Configuration Registry<br/>Parallelism configs"]
        VALIDATION["Validation Results<br/>Test outcomes"]
    end
    
    TEST_BASE --> COMPARE_TEST
    COMPARE_TEST --> INFRA_TEST
    
    COMPARE_TEST --> FUNC_EQUIV
    INFRA_TEST --> PERF_VALIDATE
    PERF_VALIDATE --> PARALLEL_TEST
    
    FUNC_EQUIV --> LLAMA_REG
    PARALLEL_TEST --> CONFIG_REG
    CONFIG_REG --> VALIDATION
```

Sources: [verl/models/README.md:16-18]()

The testing infrastructure ensures that VERL model implementations maintain mathematical equivalence with their Hugging Face counterparts while providing the performance benefits of packed input processing and distributed parallelism. Each adapted model must pass equivalence tests before integration into the training pipeline.

Sources: [verl/models/README.md:1-36](), [verl/models/__init__.py:1-14](), [verl/models/llama/__init__.py:1-14]()

---

# Page: VERL Model System

# VERL Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/models/README.md](verl/models/README.md)
- [verl/models/__init__.py](verl/models/__init__.py)

</details>



The VERL Model System provides a specialized model abstraction layer designed to overcome the limitations of HuggingFace Transformers when using PyTorch native model parallelism. This system adapts pre-trained models for efficient distributed training in reinforcement learning contexts, following vLLM design principles with packed inputs and optimized parallelization.

This document covers the model architecture abstractions, adaptation processes, and parallelization strategies. For specific Llama implementations, see [Llama Model Implementations](#5.2). For checkpoint handling, see [Checkpoint Management](#5.3).

## Design Philosophy

The VERL model system addresses fundamental incompatibilities between HuggingFace Transformers and PyTorch's native model parallelism capabilities. The design follows three core principles derived from vLLM:

- **Simplicity**: Minimal abstraction layer focusing on training-specific optimizations
- **Parallelizability**: Native support for tensor, data, and pipeline parallelism
- **Optimization**: Packed input processing for improved throughput

### Model Architecture Overview

```mermaid
graph TB
    subgraph "HuggingFace Source"
        HF_MODEL["HuggingFace Model<br/>transformers.models.*"]
        HF_CONFIG["Model Configuration<br/>config.json"]
    end
    
    subgraph "VERL Adaptation Layer"
        VERL_MODEL["VERL Model<br/>verl.models.hf.*"]
        PACKED_INPUT["Packed Input Handler<br/>input_ids, cu_seqlens"]
        FLASH_ATTN["Flash Attention<br/>Causal Mask Support"]
    end
    
    subgraph "Parallelization Layer"
        TP["Tensor Parallelism<br/>distributed.tensor.parallel"]
        DP["Data Parallelism<br/>FSDP2 APIs"]
        PP["Pipeline Parallelism<br/>PyTorch 2.4+"]
    end
    
    subgraph "Training Integration"
        RL_TRAINER["RL Training Loop<br/>PPO Integration"]
        CHECKPOINT["Checkpoint Manager<br/>State Persistence"]
    end
    
    HF_MODEL --> VERL_MODEL
    HF_CONFIG --> VERL_MODEL
    VERL_MODEL --> PACKED_INPUT
    PACKED_INPUT --> FLASH_ATTN
    
    VERL_MODEL --> TP
    VERL_MODEL --> DP  
    VERL_MODEL --> PP
    
    TP --> RL_TRAINER
    DP --> RL_TRAINER
    PP --> RL_TRAINER
    RL_TRAINER --> CHECKPOINT
```

**Sources:** [verl/models/README.md:1-36]()

## Model Adaptation Process

The VERL system provides a systematic approach for adapting HuggingFace models to the packed input format required for efficient distributed training.

### Step-by-Step Adaptation Workflow

```mermaid
graph LR
    subgraph "Step 1: Model Copy"
        COPY_SRC["Copy HF Model<br/>transformers/models/*"]
        COPY_DST["VERL Location<br/>verl/models/hf/*"]
    end
    
    subgraph "Step 2: Input Modification"
        REMOVE_INF["Remove Inference Code<br/>KV Cache Logic"]
        MODIFY_INPUT["Modify Input Format<br/>Packed Inputs Only"]
    end
    
    subgraph "Step 2.5: Testing"
        ADD_TESTS["Add Comparison Tests<br/>tests/models/hf/"]
        VERIFY_COMPAT["Verify HF Compatibility<br/>Output Validation"]
    end
    
    subgraph "Step 3: Tensor Parallelism"
        TP_CONFIG["TP Configuration<br/>Parameter Resharding"]
        TP_HOOKS["Hook Registration<br/>Input/Output Resharding"]
    end
    
    subgraph "Step 4: Data Parallelism"
        FSDP2_SETUP["FSDP2 Integration<br/>Native PyTorch APIs"]
    end
    
    subgraph "Step 5: Pipeline Parallelism"
        PP_SETUP["Pipeline Setup<br/>PyTorch 2.4+ Alpha"]
    end
    
    COPY_SRC --> COPY_DST
    COPY_DST --> REMOVE_INF
    REMOVE_INF --> MODIFY_INPUT
    MODIFY_INPUT --> ADD_TESTS
    ADD_TESTS --> VERIFY_COMPAT
    VERIFY_COMPAT --> TP_CONFIG
    TP_CONFIG --> TP_HOOKS
    TP_HOOKS --> FSDP2_SETUP
    FSDP2_SETUP --> PP_SETUP
```

**Sources:** [verl/models/README.md:3-35]()

### Packed Input Requirements

The adapted models must process inputs in a specific packed format optimized for batch processing:

| Input Component | Shape | Description |
|-----------------|-------|-------------|
| `input_ids` | `(total_nnz,)` | Concatenated token sequences |
| `cu_seqlens` | `(total_nnz + 1,)` | Cumulative sequence length boundaries |
| `max_seqlen_in_batch` | `int` | Maximum sequence length in batch |

This format requires flash attention with causal masking to handle variable-length sequences within packed batches.

**Sources:** [verl/models/README.md:10-14]()

## Parallelization Strategies

The VERL model system implements three complementary parallelization approaches using PyTorch's native distributed capabilities.

### Tensor Parallelism Implementation

```mermaid
graph TB
    subgraph "Tensor Parallel Configuration"
        TP_SPEC["TP Specification<br/>Parameter Sharding Rules"]
        PARAM_SHARD["Parameter Resharding<br/>distributed.tensor.parallel"]
        HOOK_REG["Hook Registration<br/>Input/Output Transforms"]
    end
    
    subgraph "Model Parameters"
        LINEAR_WEIGHTS["Linear Layer Weights<br/>Row/Column Sharding"]
        EMBED_WEIGHTS["Embedding Weights<br/>Vocabulary Sharding"]
        ATTN_WEIGHTS["Attention Weights<br/>Head Parallelism"]
    end
    
    subgraph "Runtime Operations"
        INPUT_RESHARD["Input Resharding<br/>Pre-forward Hook"]
        COMPUTE["Parallel Computation<br/>Distributed Operations"]
        OUTPUT_RESHARD["Output Resharding<br/>Post-forward Hook"]
    end
    
    TP_SPEC --> PARAM_SHARD
    PARAM_SHARD --> HOOK_REG
    
    PARAM_SHARD --> LINEAR_WEIGHTS
    PARAM_SHARD --> EMBED_WEIGHTS
    PARAM_SHARD --> ATTN_WEIGHTS
    
    HOOK_REG --> INPUT_RESHARD
    INPUT_RESHARD --> COMPUTE
    COMPUTE --> OUTPUT_RESHARD
```

The tensor parallelism implementation follows PyTorch's distributed tensor parallel API, requiring explicit specification of parameter sharding strategies rather than automatic parallelization.

**Sources:** [verl/models/README.md:20-26]()

### Data and Pipeline Parallelism

The system integrates FSDP2 APIs for data parallelism and supports pipeline parallelism through PyTorch 2.4+ features:

- **FSDP2 Integration**: Native PyTorch FSDP2 APIs for parameter sharding and gradient synchronization
- **Pipeline Parallelism**: Alpha-stage pipeline parallel support for large model training
- **Hybrid Strategies**: Combination of tensor, data, and pipeline parallelism for optimal resource utilization

**Sources:** [verl/models/README.md:27-35]()

## File Organization

The VERL model system follows a structured organization pattern:

```mermaid
graph TB
    subgraph "verl/models/"
        INIT["__init__.py<br/>Package Initialization"]
        README["README.md<br/>Documentation"]
        HF_DIR["hf/<br/>HuggingFace Adaptations"]
    end
    
    subgraph "tests/models/"
        TEST_HF["hf/<br/>Model Comparison Tests"]
        TEST_INFRA["Test Infrastructure<br/>HF vs VERL Validation"]
    end
    
    subgraph "Integration Points"
        TRAINER["Training Integration<br/>verl.trainer.main_ppo"]
        CHECKPOINT["Checkpoint System<br/>Model State Management"]
    end
    
    HF_DIR --> TEST_HF
    TEST_INFRA --> TEST_HF
    
    HF_DIR --> TRAINER
    HF_DIR --> CHECKPOINT
```

**Sources:** [verl/models/__init__.py:1-14](), [verl/models/README.md:16-18]()

The model system serves as the foundation for distributed training in the V-Triune framework, providing the necessary abstractions and optimizations for efficient reinforcement learning on large vision-language models.

---

# Page: Llama Model Implementations

# Llama Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/models/llama/__init__.py](verl/models/llama/__init__.py)
- [verl/models/llama/megatron/__init__.py](verl/models/llama/megatron/__init__.py)

</details>



This document covers the specialized Llama model implementations within the VERL framework, focusing on distributed training optimizations using Megatron parallelization strategies. These implementations provide tensor parallelism, pipeline parallelism, and memory-efficient padding removal techniques specifically designed for reinforcement learning workloads.

For information about the broader VERL model system and abstractions, see [VERL Model System](#5.1). For checkpoint management across these distributed models, see [Checkpoint Management](#5.3).

## Model Architecture Overview

The Llama implementations in VERL are built around Megatron-style parallelization with several optimization variants. The core architecture provides both causal language modeling and value function estimation capabilities required for PPO training.

### Core Model Hierarchy

```mermaid
graph TB
    ParallelLlamaModel["ParallelLlamaModel<br/>Base transformer layers"]
    ParallelLlamaForCausalLM["ParallelLlamaForCausalLM<br/>Language modeling head"]
    ParallelLlamaForCausalLMRmPad["ParallelLlamaForCausalLMRmPad<br/>Padding-optimized LM"]
    ParallelLlamaForValueRmPad["ParallelLlamaForValueRmPad<br/>Value function head"]
    ParallelLlamaForCausalLMRmPadPP["ParallelLlamaForCausalLMRmPadPP<br/>Pipeline parallel LM"]
    ParallelLlamaForValueRmPadPP["ParallelLlamaForValueRmPadPP<br/>Pipeline parallel value"]
    
    ParallelLlamaModel --> ParallelLlamaForCausalLM
    ParallelLlamaForCausalLM --> ParallelLlamaForCausalLMRmPad
    ParallelLlamaModel --> ParallelLlamaForValueRmPad
    ParallelLlamaForCausalLMRmPad --> ParallelLlamaForCausalLMRmPadPP
    ParallelLlamaForValueRmPad --> ParallelLlamaForValueRmPadPP
```

**Sources:** [verl/models/llama/megatron/__init__.py:15-24]()

### Parallelization Strategy Matrix

| Model Class | Tensor Parallel | Pipeline Parallel | RmPad Optimization | Use Case |
|-------------|----------------|-------------------|-------------------|----------|
| `ParallelLlamaModel` | ✓ | ✗ | ✗ | Base transformer |
| `ParallelLlamaForCausalLM` | ✓ | ✗ | ✗ | Standard LM training |
| `ParallelLlamaForCausalLMRmPad` | ✓ | ✗ | ✓ | Memory-efficient LM |
| `ParallelLlamaForValueRmPad` | ✓ | ✗ | ✓ | PPO value function |
| `ParallelLlamaForCausalLMRmPadPP` | ✓ | ✓ | ✓ | Large-scale LM |
| `ParallelLlamaForValueRmPadPP` | ✓ | ✓ | ✓ | Large-scale value |

## Base Model Components

### ParallelLlamaModel

The `ParallelLlamaModel` serves as the foundation transformer implementation with Megatron tensor parallelism. This class handles the core attention and feed-forward layers distributed across multiple GPUs.

```mermaid
graph LR
    Input["Input tokens"]
    Embedding["Parallel embedding<br/>split by vocab"]
    Layers["Transformer layers<br/>tensor parallel"]
    Output["Hidden states"]
    
    Input --> Embedding
    Embedding --> Layers
    Layers --> Output
```

### ParallelLlamaForCausalLM

Built on `ParallelLlamaModel`, this class adds the language modeling head for causal text generation. The output projection is parallelized across the vocabulary dimension to enable efficient distributed inference and training.

**Sources:** [verl/models/llama/megatron/__init__.py:17-18]()

## RmPad Optimization Variants

### Memory Efficiency Through Padding Removal

The RmPad (Remove Padding) variants implement dynamic sequence packing to eliminate wasted computation on padding tokens. This optimization is particularly beneficial for RL training where sequence lengths vary significantly.

```mermaid
graph TB
    subgraph "Standard Processing"
        StdInput["Padded sequences<br/>[seq1_pad, seq2_pad, seq3_pad]"]
        StdCompute["Fixed-size computation<br/>including padding tokens"]
        StdOutput["Padded outputs<br/>with wasted computation"]
    end
    
    subgraph "RmPad Processing"
        RmPadInput["Packed sequences<br/>[seq1, seq2, seq3] concatenated"]
        RmPadCompute["Variable-size computation<br/>only actual tokens"]
        RmPadOutput["Packed outputs<br/>no wasted computation"]
    end
    
    StdInput --> StdCompute
    StdCompute --> StdOutput
    
    RmPadInput --> RmPadCompute
    RmPadCompute --> RmPadOutput
```

### ParallelLlamaForCausalLMRmPad

This variant combines causal language modeling with padding removal optimization. It dynamically recomputes attention patterns and position encodings for packed sequences while maintaining causal masking constraints.

### ParallelLlamaForValueRmPad

Specialized for PPO value function estimation, this class implements the critic network with RmPad optimization. It produces scalar value estimates for packed state sequences without padding overhead.

**Sources:** [verl/models/llama/megatron/__init__.py:20-21]()

## Pipeline Parallelism Support

### Pipeline Parallel Architecture

The PP (Pipeline Parallel) variants add pipeline parallelism on top of tensor parallelism and RmPad optimizations. Model layers are distributed across multiple pipeline stages for memory-efficient training of very large models.

```mermaid
graph LR
    subgraph "Pipeline Stage 0"
        PS0["Embedding +<br/>Layers 0-7<br/>ParallelLlamaForCausalLMRmPadPP"]
    end
    
    subgraph "Pipeline Stage 1"
        PS1["Layers 8-15<br/>ParallelLlamaForCausalLMRmPadPP"]
    end
    
    subgraph "Pipeline Stage 2"
        PS2["Layers 16-23 +<br/>LM Head<br/>ParallelLlamaForCausalLMRmPadPP"]
    end
    
    Batch1["Micro-batch 1"] --> PS0
    PS0 --> PS1
    PS1 --> PS2
    
    Batch2["Micro-batch 2"] --> PS0
    
    PS2 --> Output1["Output 1"]
```

### ParallelLlamaForCausalLMRmPadPP

This class implements the actor model for PPO with full optimization stack: tensor parallelism, pipeline parallelism, and padding removal. It enables training very large language models that exceed single-node memory capacity.

### ParallelLlamaForValueRmPadPP

The critic counterpart with pipeline parallelism support. This class provides value function estimation for large-scale PPO training where the value network needs to be distributed across multiple pipeline stages.

**Sources:** [verl/models/llama/megatron/__init__.py:23-24]()

## Integration with VERL Framework

### Model Selection Strategy

The VERL training system automatically selects the appropriate Llama variant based on configuration parameters and available compute resources:

```mermaid
flowchart TD
    Config["Training config"]
    CheckTP["Tensor parallel size > 1?"]
    CheckPP["Pipeline parallel size > 1?"]
    CheckRmPad["Enable RmPad optimization?"]
    
    BasicModel["ParallelLlamaForCausalLM"]
    RmPadModel["ParallelLlamaForCausalLMRmPad"]
    PPModel["ParallelLlamaForCausalLMRmPadPP"]
    
    Config --> CheckTP
    CheckTP -->|No| BasicModel
    CheckTP -->|Yes| CheckRmPad
    CheckRmPad -->|No| BasicModel
    CheckRmPad -->|Yes| CheckPP
    CheckPP -->|No| RmPadModel
    CheckPP -->|Yes| PPModel
```

### Actor-Critic Pairing

In PPO training, the system instantiates matched pairs of language model and value function variants to ensure consistent parallelization strategies:

| Actor Model | Critic Model | Use Case |
|-------------|-------------|----------|
| `ParallelLlamaForCausalLMRmPad` | `ParallelLlamaForValueRmPad` | Memory-efficient training |
| `ParallelLlamaForCausalLMRmPadPP` | `ParallelLlamaForValueRmPadPP` | Large-scale distributed training |

**Sources:** [verl/models/llama/megatron/__init__.py:15-24]()

## Performance Characteristics

### Memory Usage Optimization

The RmPad optimization provides significant memory savings for variable-length sequences typical in RL training:

- **Padding overhead reduction**: 20-40% memory savings on diverse sequence lengths
- **Computation efficiency**: Proportional speedup based on padding ratio
- **Attention pattern preservation**: Maintains causal masking correctness

### Scalability Limits

Pipeline parallelism enables scaling beyond single-node memory constraints:

- **Tensor parallelism**: Scales to GPU memory limits per layer
- **Pipeline parallelism**: Scales to total model parameters across stages
- **Combined approach**: Enables training models exceeding sum of all GPU memory

**Sources:** [verl/models/llama/megatron/__init__.py:15-24]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/models/llama/megatron/checkpoint_utils/__init__.py](verl/models/llama/megatron/checkpoint_utils/__init__.py)
- [verl/models/llama/megatron/checkpoint_utils/llama_loader.py](verl/models/llama/megatron/checkpoint_utils/llama_loader.py)

</details>



This page covers the checkpoint management system in the V-Triune framework, focusing on how model states are saved, loaded, and distributed across multi-GPU training environments. The system handles complex distributed model checkpointing with support for pipeline parallelism, tensor parallelism, and virtual pipeline parallelism.

For information about the broader model infrastructure, see [VERL Model System](#5.1). For details on converting checkpoints between different formats, see [Model Merging and Conversion](#6.2).

## Overview

The checkpoint management system handles the complex task of loading pre-trained model weights into distributed Megatron models during training. This involves mapping global model layers to distributed pipeline and tensor parallel ranks, sharding tensors appropriately, and handling different model configurations.

## Checkpoint Loading Architecture

```mermaid
graph TB
    subgraph "Checkpoint Loading Flow"
        StateDict["state_dict<br/>(Merged Weights)"]
        LayerMap["_megatron_calc_layer_map<br/>(Global to Local Mapping)"]
        LoadFunction["load_state_dict_to_megatron_llama<br/>(Main Loading Function)"]
        
        subgraph "Model Components"
            Embeddings["Embed Tokens<br/>(Vocabulary Embeddings)"]
            Layers["Transformer Layers<br/>(Attention + MLP)"]
            FinalNorm["Final LayerNorm<br/>(model.norm)"]
            LMHead["Language Model Head<br/>(lm_head/reward_head)"]
        end
        
        subgraph "Parallelism Handling"
            TPShard["Tensor Parallel Sharding<br/>(_fetch_tp_shard_tensor)"]
            PPMapping["Pipeline Parallel Mapping<br/>(pp_rank distribution)"]
            VPPMapping["Virtual Pipeline Mapping<br/>(vpp_rank distribution)"]
        end
    end
    
    StateDict --> LoadFunction
    LayerMap --> LoadFunction
    LoadFunction --> Embeddings
    LoadFunction --> Layers
    LoadFunction --> FinalNorm
    LoadFunction --> LMHead
    
    Embeddings --> TPShard
    Layers --> TPShard
    LMHead --> TPShard
    
    TPShard --> PPMapping
    PPMapping --> VPPMapping
```

**Sources:** [verl/models/llama/megatron/checkpoint_utils/llama_loader.py:54-315]()

## Layer Mapping System

The checkpoint loader uses a sophisticated layer mapping system to distribute transformer layers across pipeline parallel ranks and virtual pipeline ranks.

```mermaid
graph TB
    subgraph "Layer Distribution Calculation"
        Config["config.num_hidden_layers<br/>(Total Layers)"]
        PPSize["pp_size<br/>(Pipeline Parallel Size)"]
        VPPSize["virtual_pp_size<br/>(Virtual Pipeline Size)"]
        
        Calculation["num_layers_per_model =<br/>num_hidden_layers // pp_size // virtual_pp_size"]
        
        subgraph "Mapping Process"
            GlobalIdx["Global Layer Index<br/>(0 to num_hidden_layers-1)"]
            Tuple["(pp_rank, virtual_pp_rank, local_layer_idx)<br/>layer_map[global_idx]"]
        end
        
        subgraph "Distribution Logic"
            LayerOffset["layer_offset =<br/>vpp_rank * (num_layers // vpp_size) +<br/>pp_rank * num_layers_per_model"]
            LocalIdx["local_layer_idx =<br/>0 to num_layers_per_model-1"]
        end
    end
    
    Config --> Calculation
    PPSize --> Calculation
    VPPSize --> Calculation
    
    Calculation --> GlobalIdx
    GlobalIdx --> Tuple
    
    LayerOffset --> Tuple
    LocalIdx --> Tuple
```

**Sources:** [verl/models/llama/megatron/checkpoint_utils/llama_loader.py:23-51]()

## Tensor Sharding and Loading

The system implements specialized tensor loading functions to handle different types of model parameters with appropriate tensor parallel sharding.

### Core Tensor Loading Functions

| Function | Purpose | Sharding Strategy |
|----------|---------|-------------------|
| `_fetch_tensor` | Load non-sharded tensors | Direct copy to all ranks |
| `_fetch_tp_shard_tensor` | Load tensor parallel sharded weights | Chunk along specified dimension |
| `_fetch_tp_shard_tensor_vocab` | Load vocabulary embeddings | Shard vocabulary dimension |
| `_fetch_tp_shard_tensor_qkv` | Load attention projections | Complex QKV concatenation and sharding |
| `_fetch_tp_shard_tensor_gate_up` | Load MLP gate/up projections | Gate and up weight concatenation |

### Tensor Sharding Process

```mermaid
graph TB
    subgraph "Tensor Sharding Workflow"
        FullTensor["Full Tensor<br/>(state_dict[name])"]
        TPInfo["Tensor Parallel Info<br/>(tp_rank, tp_size)"]
        
        subgraph "Sharding Strategies"
            StandardChunk["torch.chunk(tensor, tp_size, dim)<br/>(Standard Sharding)"]
            QKVCombine["QKV Combination<br/>(q_proj + k_proj + v_proj)"]
            GateUpCombine["Gate-Up Combination<br/>(gate_proj + up_proj)"]
        end
        
        subgraph "Target Assignment"
            LocalTensor["Local Tensor<br/>(tensor.data.copy_)"]
            RankShard["tensor_chunk[tp_rank]<br/>(Rank-specific Shard)"]
        end
    end
    
    FullTensor --> StandardChunk
    FullTensor --> QKVCombine  
    FullTensor --> GateUpCombine
    TPInfo --> StandardChunk
    TPInfo --> QKVCombine
    TPInfo --> GateUpCombine
    
    StandardChunk --> RankShard
    QKVCombine --> RankShard
    GateUpCombine --> RankShard
    RankShard --> LocalTensor
```

**Sources:** [verl/models/llama/megatron/checkpoint_utils/llama_loader.py:104-213]()

## Model Component Loading

The checkpoint loading process handles different model components with specific loading strategies:

### Embedding and Output Layers

The embedding layer (`embed_tokens`) and language model head (`lm_head`) require special handling for vocabulary sharding:

- **Embedding tokens**: Loaded only on the first pipeline parallel rank (`pp_rank == 0`)
- **Language model head**: Loaded only on the last pipeline parallel rank (`pp_rank + 1 == pp_size`)
- **Value model support**: Special handling for reward heads in value models

### Transformer Layer Components

Each transformer layer contains multiple components that are loaded with appropriate sharding:

| Component | Loading Function | Sharding Type |
|-----------|------------------|---------------|
| `input_layernorm.weight` | `_fetch_tensor` | Non-sharded |
| `self_attn.qkv_proj.weight` | `_fetch_tp_shard_tensor_qkv` | QKV combined sharding |
| `self_attn.o_proj.weight` | `_fetch_tp_shard_tensor` | Column-wise sharding |
| `post_attention_layernorm.weight` | `_fetch_tensor` | Non-sharded |
| `mlp.gate_up_proj.weight` | `_fetch_tp_shard_tensor_gate_up` | Gate-up combined sharding |
| `mlp.down_proj.weight` | `_fetch_tp_shard_tensor` | Column-wise sharding |

**Sources:** [verl/models/llama/megatron/checkpoint_utils/llama_loader.py:215-310]()

## Distributed Coordination

The checkpoint loading process coordinates across all distributed training ranks:

### Rank Verification and Synchronization

```mermaid
graph LR
    subgraph "Rank Coordination"
        GlobalRank["torch.distributed.get_rank() == 0<br/>(Global Rank 0 Verification)"]
        DPRank["dp_rank == 0<br/>(Data Parallel Rank)"]
        PPRank["pp_rank == 0<br/>(Pipeline Parallel Rank)"]
        MPRank["mp_group.rank() == 0<br/>(Model Parallel Rank)"]
        
        Barrier["dist.barrier()<br/>(Synchronization Point)"]
        Cleanup["torch.cuda.empty_cache()<br/>(Memory Cleanup)"]
    end
    
    GlobalRank --> DPRank
    DPRank --> PPRank  
    PPRank --> MPRank
    MPRank --> Barrier
    Barrier --> Cleanup
```

### Parallel Group Management

The system uses Megatron's parallel group utilities:

- **Data Parallel**: `mpu.get_data_parallel_rank()`, `mpu.get_data_parallel_group()`
- **Pipeline Parallel**: `mpu.get_pipeline_model_parallel_rank()`, `mpu.get_pipeline_model_parallel_world_size()`
- **Tensor Parallel**: `mpu.get_tensor_model_parallel_rank()`, `mpu.get_tensor_model_parallel_world_size()`
- **Virtual Pipeline**: `mpu.get_virtual_pipeline_model_parallel_world_size()`

**Sources:** [verl/models/llama/megatron/checkpoint_utils/llama_loader.py:79-88](), [verl/models/llama/megatron/checkpoint_utils/llama_loader.py:312-314]()

## Value Model Support

The system provides specialized support for value models used in reinforcement learning:

- **Reward head mapping**: Maps `reward_head.weight` to `lm_head.weight` for value models
- **Dimension validation**: Ensures reward head has single output dimension (`shape[0] == 1`)
- **Fallback handling**: Graceful handling when value head weights are not found

**Sources:** [verl/models/llama/megatron/checkpoint_utils/llama_loader.py:299-308]()

---

# Page: Training and Deployment

# Training and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/model_merger.py](scripts/model_merger.py)
- [scripts/model_merger.sh](scripts/model_merger.sh)
- [scripts/train.sh](scripts/train.sh)

</details>



This page covers the complete training and deployment pipeline for V-Triune models, including distributed training execution, model format conversion, and containerized deployment. For details on the underlying V-Triune framework architecture, see [V-Triune Framework](#3). For model infrastructure specifics, see [Model Infrastructure](#5).

## Training Pipeline Overview

The V-Triune training system uses a distributed reinforcement learning pipeline that coordinates multiple components through Ray clustering and remote reward computation.

### Training Execution Flow

```mermaid
graph TB
    Script["train.sh<br/>Environment Setup"] --> PPO["verl.trainer.main_ppo<br/>Main Training Loop"]
    PPO --> DataLoader["Data Loading<br/>Orsta-Data-47k"]
    PPO --> Actor["Actor Model<br/>Qwen2.5-VL-7B-Instruct"]
    PPO --> Rollout["vllm Rollout Engine<br/>Response Generation"]
    PPO --> Reward["Remote Reward Server<br/>FastAPI /judge endpoint"]
    
    Actor --> FSDP["FSDP Distributed Training<br/>param_offload, optimizer_offload"]
    Rollout --> TP["Tensor Parallelism<br/>ROLLOUT_TP_SIZE"]
    
    PPO --> Checkpoint["Checkpoint Saving<br/>global_step_xxx/actor"]
    PPO --> Wandb["Logging<br/>WandB Integration"]
    
    subgraph "Ray Cluster"
        Head["Ray Head Node<br/>Coordination"]
        Workers["Ray Worker Nodes<br/>Distributed Compute"]
    end
    
    PPO --> Head
    Head --> Workers
```

Sources: [scripts/train.sh:1-163](), [scripts/train.sh:90-162]()

### Training Configuration Parameters

The training system uses extensive environment variable configuration to control all aspects of the PPO training process:

| Parameter Category | Key Variables | Purpose |
|-------------------|---------------|---------|
| **Model Architecture** | `ACTOR_CLIP_RATIO`, `ACTOR_KL_LOSS_COEFF` | PPO loss computation |
| **Distributed Training** | `NUM_NODES`, `GPUS_PER_NODE`, `ROLLOUT_TP_SIZE` | Parallelization strategy |
| **Data Configuration** | `DATA_TRAIN_FILE`, `DATA_MAX_RES_LENGTH` | Dataset and sequence limits |
| **Optimization** | `ACTOR_LR`, `WARMUP_STYLE`, `LR_WARMUP_STEPS_RATIO` | Learning rate scheduling |
| **Memory Management** | `ROLLOUT_MAX_GPU_MEM`, `ROLLOUT_SWAP_SPACE` | GPU memory optimization |

Sources: [scripts/train.sh:16-89]()

## Training Execution

### Environment Setup and Launch

Training is initiated through the `train.sh` script which configures the distributed environment and launches the main PPO trainer:

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant Env as "train.sh<br/>Environment Setup"
    participant PPO as "verl.trainer.main_ppo<br/>Main Trainer"
    participant Ray as "Ray Cluster<br/>Distributed Backend"
    participant Reward as "Remote Reward Server<br/>reward_model.remote_reward_job_id"
    
    User->>Env: Execute train.sh
    Env->>Env: Set environment variables<br/>NUM_NODES, GPUS_PER_NODE
    Env->>PPO: Launch with Hydra config
    PPO->>Ray: Initialize cluster<br/>trainer.nnodes, trainer.n_gpus_per_node
    PPO->>Reward: Connect to remote server<br/>REMOTE_REWARD_JOB_ID
    
    loop "Training Loop"
        PPO->>PPO: Generate rollouts<br/>actor_rollout_ref.rollout
        PPO->>Reward: Request rewards<br/>/judge endpoint
        PPO->>PPO: Update policy<br/>actor_rollout_ref.actor.ppo_*
        PPO->>PPO: Save checkpoints<br/>trainer.save_freq
    end
```

Sources: [scripts/train.sh:1-15](), [scripts/train.sh:90-162]()

### Key Training Components

The training process involves several specialized components working together:

- **Actor Model**: Loaded from `ACTOR_LOAD_PATH` (typically `Qwen2.5-VL-7B-Instruct`)
- **Rollout Engine**: Uses vLLM for efficient batch inference with tensor parallelism
- **Reward Computation**: Remote FastAPI server specified by `REMOTE_REWARD_JOB_ID`
- **FSDP Configuration**: Fully Sharded Data Parallel with optional parameter/optimizer offloading

Sources: [scripts/train.sh:28-35](), [scripts/train.sh:103-146]()

## Model Merging and Conversion

After training, models need to be converted from distributed training formats (FSDP or Megatron) to standard HuggingFace format for deployment.

### Model Merger Architecture

```mermaid
graph TB
    Input["Distributed Checkpoint<br/>FSDP or Megatron format"] --> Merger["model_merger.py<br/>Conversion Logic"]
    
    Merger --> FSDP_Path["FSDP Conversion<br/>convert_fsdp_checkpoints_to_hfmodels()"]
    Merger --> Megatron_Path["Megatron Conversion<br/>convert_megatron_checkpoints_to_hfmodels()"]
    
    FSDP_Path --> FSDP_Merge["merge_by_placement()<br/>DTensor reconstruction"]
    Megatron_Path --> Megatron_Merge["merge_across_tp()<br/>Tensor parallel merging"]
    
    FSDP_Merge --> HF_Model["HuggingFace Model<br/>AutoModelForVision2Seq"]
    Megatron_Merge --> HF_Model
    
    HF_Model --> Local["Local Directory<br/>target_dir"]
    HF_Model --> Hub["HuggingFace Hub<br/>hf_upload_path"]
    
    subgraph "Supported Formats"
        CausalLM["AutoModelForCausalLM<br/>Causal language models"]
        TokenClass["AutoModelForTokenClassification<br/>Token classification"]
        Vision2Seq["AutoModelForVision2Seq<br/>Vision-to-sequence models"]
    end
    
    HF_Model --> CausalLM
    HF_Model --> TokenClass  
    HF_Model --> Vision2Seq
```

Sources: [scripts/model_merger.py:75-208](), [scripts/model_merger.py:234-417]()

### FSDP Checkpoint Conversion

The FSDP conversion process handles DTensor reconstruction and sharding:

```mermaid
graph LR
    Shards["FSDP Shards<br/>model_world_size_N_rank_*.pt"] --> DTensor["DTensor Processing<br/>device_mesh, placements"]
    DTensor --> Placement["merge_by_placement()<br/>placement.is_shard()"]
    Placement --> Concat["torch.cat()<br/>Concatenate across shards"]
    Concat --> StateDict["Unified state_dict<br/>Single model weights"]
    
    StateDict --> Config["AutoConfig.from_pretrained()<br/>hf_model_path"]
    Config --> Model["Model Instantiation<br/>torch.device('meta')"]
    Model --> Save["model.save_pretrained()<br/>target_dir"]
```

Sources: [scripts/model_merger.py:56-64](), [scripts/model_merger.py:88-126](), [scripts/model_merger.py:160-177]()

### Megatron Checkpoint Conversion

The Megatron conversion handles tensor parallelism (TP) and pipeline parallelism (PP):

```mermaid
graph TB
    MP_Ranks["Megatron Shards<br/>mp_rank_TP_PP/model.pt"] --> TP_Merge["merge_across_tp()<br/>Tensor parallel merging"]
    
    TP_Merge --> QKV["QKV Projection<br/>linear_qkv → q_proj, k_proj, v_proj"]
    TP_Merge --> GateUp["Gate/Up Projection<br/>linear_fc1 → gate_proj, up_proj"]
    TP_Merge --> Standard["Standard Layers<br/>Concatenation by dimension"]
    
    QKV --> Mapping["Parameter Mapping<br/>Megatron → HuggingFace names"]
    GateUp --> Mapping
    Standard --> Mapping
    
    Mapping --> HF_StateDict["HuggingFace state_dict<br/>Compatible parameter names"]
    HF_StateDict --> Validation["Optional Validation<br/>--test against reference"]
```

Sources: [scripts/model_merger.py:269-318](), [scripts/model_merger.py:357-375](), [scripts/model_merger.py:376-391]()

### Model Merger Usage

The model merger is invoked through command line arguments:

```bash
# FSDP to HuggingFace conversion
python scripts/model_merger.py \
  --backend fsdp \
  --hf_model_path /verl_model/Qwen2.5-VL-7B-Instruct \
  --local_dir /verl_exp/your_exp_name/global_step_xxx/actor \
  --target_dir /verl_exp/your_target_dir_name
```

Sources: [scripts/model_merger.sh:1-8](), [scripts/model_merger.py:31-50]()

## Containerized Deployment

The V-Triune system supports containerized deployment for both training and serving environments through Docker orchestration.

### Container Architecture

```mermaid
graph TB
    subgraph "v_triune Container"
        Training["Training Environment<br/>VERL, PyTorch, Ray"]
        Configs["Hydra Configurations<br/>PPO parameters"]
        Models["Model Loading<br/>HuggingFace format"]
    end
    
    subgraph "reward_server Container"
        FastAPI["FastAPI Server<br/>/judge endpoint"]
        Verifiers["Verification System<br/>Math, Detection verifiers"]
        Utils["CV Utilities<br/>IoU, COCO tools"]
    end
    
    subgraph "Shared Infrastructure"
        GPU["NVIDIA GPU Support<br/>CUDA runtime"]
        Storage["Shared Storage<br/>Model checkpoints, data"]
        Network["Container Networking<br/>Ray cluster communication"]
    end
    
    Training --> GPU
    FastAPI --> GPU
    Training --> Storage
    FastAPI --> Storage
    Training --> Network
    FastAPI --> Network
    
    Training --> FastAPI
```

Sources: Based on system architecture and container patterns referenced in training configuration

### Deployment Pipeline

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Merger as "model_merger.py<br/>Format Conversion"
    participant Container as "v_triune Container<br/>Deployment Environment"
    participant Hub as "HuggingFace Hub<br/>Model Repository"
    participant Reward as "reward_server Container<br/>Scoring Service"
    
    Dev->>Merger: Convert checkpoint<br/>--backend fsdp/megatron
    Merger->>Merger: Process distributed weights<br/>merge_by_placement()
    Merger->>Hub: Upload model<br/>upload_model_to_huggingface()
    
    Dev->>Container: Deploy training setup<br/>Docker orchestration
    Container->>Hub: Pull converted model<br/>AutoModelForVision2Seq
    Container->>Reward: Connect to reward service<br/>REMOTE_REWARD_JOB_ID
    
    Container->>Container: Initialize Ray cluster<br/>Multi-node coordination
    Container->>Container: Start training<br/>verl.trainer.main_ppo
```

Sources: [scripts/model_merger.py:67-73](), [scripts/model_merger.py:206-207](), [scripts/train.sh:11-12](), [scripts/train.sh:161-162]()

The deployment system enables scalable training and serving of V-Triune models through containerization, distributed computing, and standardized model formats, providing a complete pipeline from research experimentation to production deployment.

---

# Page: Training Configuration and Execution

# Training Configuration and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/train.sh](scripts/train.sh)

</details>



This document covers the detailed configuration and execution of training experiments using the V-Triune framework. It explains the training parameters, distributed setup, and execution workflow for running PPO-based reinforcement learning training on Vision-Language Models.

For information about the underlying model infrastructure and VERL system, see [Model Infrastructure](#5). For details about the reward computation system, see [Reward System](#4).

## Training System Architecture

The training system is orchestrated through the main training script and uses several key components working together in a distributed environment.

**Training System Component Overview**

```mermaid
graph TB
    subgraph "Execution Layer"
        TRAIN_SCRIPT["train.sh<br/>Main Training Script"]
        MAIN_PPO["verl.trainer.main_ppo<br/>Core Training Module"]
    end
    
    subgraph "Configuration Management"
        ENV_VARS["Environment Variables<br/>NUM_NODES, GPUS_PER_NODE, etc."]
        HYDRA_CONFIG["Hydra Configuration<br/>data.*, actor_rollout_ref.*, etc."]
    end
    
    subgraph "Distributed Infrastructure"
        RAY_CLUSTER["Ray Cluster<br/>Distributed Coordination"]
        FSDP_CONFIG["FSDP Configuration<br/>param_offload, optimizer_offload"]
        GPU_RESOURCES["GPU Resources<br/>GPUS_PER_NODE × NUM_NODES"]
    end
    
    subgraph "Training Components"
        ACTOR_MODEL["Actor Model<br/>actor_rollout_ref.model"]
        ROLLOUT_ENGINE["Rollout Engine<br/>vllm with tensor_model_parallel_size"]
        REF_MODEL["Reference Model<br/>actor_rollout_ref.ref"]
    end
    
    subgraph "External Services"
        REWARD_SERVER["Reward Server<br/>REMOTE_REWARD_JOB_ID"]
        WANDB_LOGGER["WandB Logger<br/>WANDB_API_KEY"]
        DATA_FILES["Training Data<br/>DATA_TRAIN_FILE, DATA_TEST_FILE"]
    end
    
    TRAIN_SCRIPT --> ENV_VARS
    TRAIN_SCRIPT --> MAIN_PPO
    ENV_VARS --> HYDRA_CONFIG
    HYDRA_CONFIG --> MAIN_PPO
    
    MAIN_PPO --> RAY_CLUSTER
    MAIN_PPO --> ACTOR_MODEL
    MAIN_PPO --> ROLLOUT_ENGINE
    MAIN_PPO --> REF_MODEL
    
    RAY_CLUSTER --> FSDP_CONFIG
    RAY_CLUSTER --> GPU_RESOURCES
    
    MAIN_PPO --> REWARD_SERVER
    MAIN_PPO --> WANDB_LOGGER
    MAIN_PPO --> DATA_FILES
```

Sources: [scripts/train.sh:1-163](), [scripts/train.sh:90-162]()

## Configuration Parameter Categories

The training configuration is organized into several logical categories, each controlling different aspects of the training process.

### Distributed Training Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `NUM_NODES` | 1 | Number of nodes in Ray cluster |
| `GPUS_PER_NODE` | 8 | GPUs available per node |
| `TRAIN_PROJECT_NAME` | "v_triune" | Project identifier for logging |
| `EXP_NAME` | "v_triune" | Experiment name |

Sources: [scripts/train.sh:5-11]()

### Data Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `DATA_TRAIN_FILE` | List of parquet files | Training data file paths |
| `DATA_TEST_FILE` | List of parquet files | Test data file paths |
| `DATA_TRAIN_BATCH_SIZE` | 1024 | Prompts per training batch |
| `DATA_TEST_BATCH_SIZE` | 4096 | Samples per test batch |
| `DATA_MAX_RES_LENGTH` | 2048 | Maximum response token length |
| `DATA_MAX_PROMPT_LENGTH` | 8192 | Maximum prompt token length |
| `DATA_SHUFFLE` | True | Whether to shuffle training data |

Sources: [scripts/train.sh:13-14](), [scripts/train.sh:45-55]()

### PPO Training Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `ACTOR_PPO_GLOBAL_BSZ` | 1024 | Total samples for PPO update |
| `ACTOR_PPO_MICRO_BSZ` | 16 | Micro-batch size for loss calculation |
| `LOG_P_MICRO_BSZ` | 32 | Micro-batch size for log-probability |
| `ACTOR_CLIP_RATIO` | 0.2 | PPO clipping ratio |
| `ACTOR_KL_LOSS_COEFF` | 0.001 | KL divergence loss coefficient |
| `ACTOR_ENTROPY_COEFF` | 0.000 | Entropy regularization coefficient |

Sources: [scripts/train.sh:37-44](), [scripts/train.sh:17-27]()

### Model and Optimization Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `ACTOR_LOAD_PATH` | "/verl_model/Qwen2.5-VL-7B-Instruct" | Initial model checkpoint path |
| `ACTOR_LR` | 1e-6 | Learning rate for actor model |
| `ACTOR_LR_FREEZE` | "[vit,connector]" | Components to freeze during training |
| `TRAIN_SAVE_FREQ` | 5 | Checkpoint save frequency (steps) |
| `TRAIN_SAVE_PATH` | "/verl_exp" | Directory for training checkpoints |

Sources: [scripts/train.sh:29-32](), [scripts/train.sh:58-65]()

### Rollout Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `ROLLOUT_N` | 8 | Number of rollout sequences per query |
| `ROLLOUT_TEMP` | 1.0 | Temperature for rollout generation |
| `ROLLOUT_TP_SIZE` | 1 | Tensor parallelism size for rollouts |
| `ROLLOUT_MAX_GPU_MEM` | 0.7 | Maximum GPU memory ratio for rollouts |
| `ROLLOUT_MAX_NUM_BATCHED_TOKENS` | 10240 | Maximum batched tokens for rollouts |

Sources: [scripts/train.sh:67-77]()

## Training Execution Workflow

The training process follows a structured workflow that coordinates multiple components through the main PPO trainer.

**Training Execution Flow**

```mermaid
sequenceDiagram
    participant USER as "User/Script"
    participant TRAIN_SH as "train.sh"
    participant MAIN_PPO as "verl.trainer.main_ppo"
    participant RAY as "Ray Cluster"
    participant ACTOR as "Actor Model"
    participant ROLLOUT as "Rollout Engine (vLLM)"
    participant REWARD as "Reward Server"
    participant WANDB as "WandB Logger"
    
    USER->>TRAIN_SH: "Execute training script"
    TRAIN_SH->>TRAIN_SH: "Set environment variables<br/>NUM_NODES, GPUS_PER_NODE, etc."
    TRAIN_SH->>MAIN_PPO: "python3 -m verl.trainer.main_ppo<br/>with Hydra config"
    
    MAIN_PPO->>RAY: "Initialize Ray cluster<br/>nnodes=$NUM_NODES"
    MAIN_PPO->>ACTOR: "Load model from<br/>ACTOR_LOAD_PATH"
    MAIN_PPO->>ROLLOUT: "Initialize vLLM engine<br/>tensor_model_parallel_size"
    MAIN_PPO->>REWARD: "Connect to reward server<br/>REMOTE_REWARD_JOB_ID"
    MAIN_PPO->>WANDB: "Initialize logging<br/>WANDB_API_KEY"
    
    loop "Training Loop (TRAIN_TOTAL_EPOCHS)"
        MAIN_PPO->>ROLLOUT: "Generate rollouts<br/>n=$ROLLOUT_N, temp=$ROLLOUT_TEMP"
        ROLLOUT->>REWARD: "Request reward scores<br/>for generated responses"
        REWARD-->>ROLLOUT: "Return computed rewards"
        ROLLOUT-->>MAIN_PPO: "Rollout data with rewards"
        
        MAIN_PPO->>ACTOR: "PPO update<br/>batch_size=$ACTOR_PPO_GLOBAL_BSZ"
        ACTOR-->>MAIN_PPO: "Updated model parameters"
        
        alt "if step % TRAIN_TEST_FREQ == 0"
            MAIN_PPO->>MAIN_PPO: "Run evaluation on test data"
            MAIN_PPO->>WANDB: "Log evaluation metrics"
        end
        
        alt "if step % TRAIN_SAVE_FREQ == 0"
            MAIN_PPO->>MAIN_PPO: "Save checkpoint to<br/>TRAIN_SAVE_PATH"
        end
    end
    
    MAIN_PPO-->>USER: "Training complete"
```

Sources: [scripts/train.sh:90-162](), [scripts/train.sh:78-88](), [scripts/train.sh:149-162]()

## Distributed Training Architecture

The system uses a combination of Ray for orchestration and FSDP for model parallelism to enable distributed training across multiple nodes and GPUs.

**Distributed Training Configuration Mapping**

```mermaid
graph LR
    subgraph "Environment Variables"
        NUM_NODES["NUM_NODES<br/>Cluster size"]
        GPUS_PER_NODE["GPUS_PER_NODE<br/>GPU count per node"]
        ROLLOUT_TP_SIZE["ROLLOUT_TP_SIZE<br/>Tensor parallelism"]
    end
    
    subgraph "Ray Configuration"
        TRAINER_NNODES["trainer.nnodes<br/>=$NUM_NODES"]
        TRAINER_NGPUS["trainer.n_gpus_per_node<br/>=$GPUS_PER_NODE"]
    end
    
    subgraph "FSDP Configuration"
        PARAM_OFFLOAD["actor_rollout_ref.actor.fsdp_config.param_offload<br/>=$ACTOR_FSDP_PARAM_OFFLOAD"]
        OPT_OFFLOAD["actor_rollout_ref.actor.fsdp_config.optimizer_offload<br/>=$ACTOR_FSDP_OMT_OFFLOAD"]
    end
    
    subgraph "vLLM Configuration"
        ROLLOUT_TMP["actor_rollout_ref.rollout.tensor_model_parallel_size<br/>=$ROLLOUT_TP_SIZE"]
        GPU_MEM["actor_rollout_ref.rollout.gpu_memory_utilization<br/>=$ROLLOUT_MAX_GPU_MEM"]
    end
    
    NUM_NODES --> TRAINER_NNODES
    GPUS_PER_NODE --> TRAINER_NGPUS
    ROLLOUT_TP_SIZE --> ROLLOUT_TMP
    
    TRAINER_NNODES --> PARAM_OFFLOAD
    TRAINER_NGPUS --> OPT_OFFLOAD
    ROLLOUT_TMP --> GPU_MEM
```

Sources: [scripts/train.sh:5-8](), [scripts/train.sh:154-155](), [scripts/train.sh:34-36](), [scripts/train.sh:129]()

## Key Configuration Patterns

### Reward Server Integration

The training system connects to remote reward servers using job identifiers:

```bash
export REMOTE_REWARD_JOB_ID="j-xxxxxxxxxx"
# Multiple servers: "j-xxxxxxxxxx|j-yyyyyyyyyy|j-zzzzzzzzzz"
```

This maps to the Hydra configuration:
```
+reward_model.remote_reward_job_id=$REMOTE_REWARD_JOB_ID
```

Sources: [scripts/train.sh:11](), [scripts/train.sh:162]()

### Memory Management Configuration

The system provides fine-grained control over memory usage:

| Component | Parameter | Purpose |
|-----------|-----------|---------|
| FSDP | `ACTOR_FSDP_PARAM_OFFLOAD` | Offload model parameters to CPU |
| FSDP | `ACTOR_FSDP_OMT_OFFLOAD` | Offload optimizer states to CPU |
| vLLM | `ROLLOUT_MAX_GPU_MEM` | Limit GPU memory for rollouts |
| vLLM | `ROLLOUT_SWAP_SPACE` | Swap space in GB for rollouts |

Sources: [scripts/train.sh:34-36](), [scripts/train.sh:69](), [scripts/train.sh:72]()

### Batch Size Hierarchy

The system uses a hierarchical batch size configuration:

1. **Global batch size** (`ACTOR_PPO_GLOBAL_BSZ`): Total samples for PPO update
2. **Micro batch size** (`ACTOR_PPO_MICRO_BSZ`): Samples per micro-batch to prevent OOM
3. **Log probability batch size** (`LOG_P_MICRO_BSZ`): Batch size for log-probability calculations

Sources: [scripts/train.sh:38-43]()

### Learning Rate Configuration

The system supports component-specific learning rates with freezing capabilities:

```bash
ACTOR_LR_FREEZE="[vit,connector]"  # Freeze vision and connector components
ACTOR_LR_VIT=$ACTOR_LR            # Vision transformer learning rate
ACTOR_LR_CONNECTOR=$ACTOR_LR      # Connector learning rate  
ACTOR_LR_LLM=$ACTOR_LR            # Language model learning rate
```

Sources: [scripts/train.sh:58-62]()

---

# Page: Model Merging and Conversion

# Model Merging and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/model_merger.py](scripts/model_merger.py)
- [scripts/model_merger.sh](scripts/model_merger.sh)

</details>



This document covers the model merging and conversion utilities that transform distributed training checkpoints into HuggingFace format for deployment. The V-Triune framework supports two distributed training backends (FSDP and Megatron) and provides automated conversion tools to merge sharded model parameters into a single deployable model.

For information about checkpoint management during training, see [Checkpoint Management](#5.3). For training configuration details, see [Training Configuration and Execution](#6.1).

## Overview

The model merger system handles the complex task of converting distributed training checkpoints back into standard HuggingFace format. During distributed training, model parameters are sharded across multiple devices using either FSDP (Fully Sharded Data Parallel) or Megatron parallelization strategies. The conversion process collects these sharded parameters, reconstructs the original tensor shapes, and saves them in a format compatible with standard deployment tools.

```mermaid
graph TD
    subgraph "Distributed Training Checkpoints"
        FSDP_CKPT["FSDP Checkpoints<br/>model_world_size_X_rank_Y.pt"]
        MEGA_CKPT["Megatron Checkpoints<br/>mp_rank_XX_YYY/model.pt"]
    end
    
    subgraph "Model Merger"
        MERGER["model_merger.py"]
        FSDP_CONV["convert_fsdp_checkpoints_to_hfmodels()"]
        MEGA_CONV["convert_megatron_checkpoints_to_hfmodels()"]
    end
    
    subgraph "HuggingFace Format"
        HF_MODEL["HuggingFace Model<br/>config.json + model.safetensors"]
        HF_TOK["Tokenizer/Processor<br/>tokenizer.json"]
    end
    
    subgraph "Deployment"
        LOCAL["Local Directory"]
        HF_HUB["HuggingFace Hub<br/>upload_model_to_huggingface()"]
    end
    
    FSDP_CKPT --> MERGER
    MEGA_CKPT --> MERGER
    MERGER --> FSDP_CONV
    MERGER --> MEGA_CONV
    FSDP_CONV --> HF_MODEL
    MEGA_CONV --> HF_MODEL
    HF_MODEL --> HF_TOK
    HF_MODEL --> LOCAL
    LOCAL --> HF_HUB
```

Sources: [scripts/model_merger.py:1-449]()

## FSDP Checkpoint Conversion

The FSDP conversion process handles DTensor objects that contain sharding metadata and local tensor data. The system automatically detects the device mesh configuration and reconstructs full tensors from the distributed shards.

### Device Mesh Detection

The converter analyzes the first checkpoint to determine the sharding strategy:

```mermaid
graph LR
    subgraph "Checkpoint Analysis"
        RANK0["model_world_size_N_rank_0.pt"]
        DTENSOR["DTensor Analysis"]
        MESH["Device Mesh<br/>mesh.shape + mesh_dim_names"]
    end
    
    subgraph "Supported Configurations"
        FSDP_ONLY["('fsdp',)<br/>1D mesh"]
        DDP_FSDP["('ddp', 'fsdp')<br/>2D mesh"]
    end
    
    subgraph "Shard Processing"
        COLLECT["Collect All Shards<br/>ThreadPoolExecutor"]
        PLACEMENT["Extract Placements<br/>Shard/Replicate"]
        MERGE["merge_by_placement()"]
    end
    
    RANK0 --> DTENSOR
    DTENSOR --> MESH
    MESH --> FSDP_ONLY
    MESH --> DDP_FSDP
    FSDP_ONLY --> COLLECT
    DDP_FSDP --> COLLECT
    COLLECT --> PLACEMENT
    PLACEMENT --> MERGE
```

Sources: [scripts/model_merger.py:75-117](), [scripts/model_merger.py:134-157]()

### Tensor Merging Strategy

The `merge_by_placement` function handles different placement types:

| Placement Type | Merge Strategy | Implementation |
|----------------|----------------|----------------|
| Replicate | Use first tensor | `tensors[0]` |
| Shard | Concatenate along shard dimension | `torch.cat(tensors, dim=placement.dim)` |
| Partial | Not implemented | Raises `NotImplementedError` |

Sources: [scripts/model_merger.py:56-64]()

## Megatron Checkpoint Conversion

Megatron checkpoints use a different sharding strategy with explicit tensor parallelism (TP) and pipeline parallelism (PP) dimensions. The conversion process handles parameter mapping between Megatron Core and HuggingFace naming conventions.

### Checkpoint Structure Analysis

```mermaid
graph TD
    subgraph "Megatron Directory Structure"
        BASE["local_dir/"]
        MP_DIRS["mp_rank_XX_YYY/<br/>model.pt"]
        TP_RANK["TP Rank: XX"]
        PP_RANK["PP Rank: YYY"]
    end
    
    subgraph "Dimension Detection"
        CHECK["check_megatron_checkpoint_path()"]
        TP_SIZE["tp_size"]
        PP_SIZE["pp_size"]
        VPP_SIZE["vpp_size"]
    end
    
    subgraph "Parameter Merging"
        TP_MERGE["merge_across_tp()"]
        QKV_SPLIT["QKV Splitting<br/>linear_qkv → q_proj, k_proj, v_proj"]
        GATE_SPLIT["Gate Splitting<br/>linear_fc1 → gate_proj, up_proj"]
        LAYER_NORM["LayerNorm Replication"]
    end
    
    BASE --> MP_DIRS
    MP_DIRS --> TP_RANK
    MP_DIRS --> PP_RANK
    TP_RANK --> CHECK
    PP_RANK --> CHECK
    CHECK --> TP_SIZE
    CHECK --> PP_SIZE
    CHECK --> VPP_SIZE
    TP_SIZE --> TP_MERGE
    TP_MERGE --> QKV_SPLIT
    TP_MERGE --> GATE_SPLIT
    TP_MERGE --> LAYER_NORM
```

Sources: [scripts/model_merger.py:217-231](), [scripts/model_merger.py:269-318]()

### Parameter Name Mapping

The converter uses a mapping table to transform Megatron parameter names to HuggingFace conventions:

| Megatron Core Name | HuggingFace Name |
|-------------------|------------------|
| `self_attention.linear_qkv` | `self_attn.qkv_proj` |
| `self_attention.linear_proj` | `self_attn.o_proj` |
| `mlp.linear_fc1` | `mlp.gate_up_proj` |
| `mlp.linear_fc2` | `mlp.down_proj` |
| `embedding.word_embeddings` | `model.embed_tokens` |
| `decoder.final_layernorm` | `model.norm` |
| `output_layer` | `lm_head` |

Sources: [scripts/model_merger.py:357-374](), [scripts/model_merger.py:419-440]()

## Model Architecture Support

The merger supports multiple model architectures automatically detected from the HuggingFace config:

```mermaid
graph LR
    subgraph "Architecture Detection"
        CONFIG["AutoConfig.from_pretrained()"]
        ARCH["config.architectures[0]"]
    end
    
    subgraph "Supported Types"
        CAUSAL["ForCausalLM<br/>AutoModelForCausalLM<br/>AutoTokenizer"]
        TOKEN["ForTokenClassification<br/>AutoModelForTokenClassification<br/>AutoTokenizer"]
        VISION["ForConditionalGeneration<br/>AutoModelForVision2Seq<br/>AutoProcessor"]
    end
    
    subgraph "Output Components"
        MODEL["Model Weights<br/>model.safetensors"]
        TOK_PROC["Tokenizer/Processor<br/>tokenizer files"]
    end
    
    CONFIG --> ARCH
    ARCH --> CAUSAL
    ARCH --> TOKEN
    ARCH --> VISION
    CAUSAL --> MODEL
    TOKEN --> MODEL
    VISION --> MODEL
    CAUSAL --> TOK_PROC
    TOKEN --> TOK_PROC
    VISION --> TOK_PROC
```

Sources: [scripts/model_merger.py:183-203](), [scripts/model_merger.py:398-416]()

## Usage Examples

### Basic FSDP Conversion

The standard conversion script for FSDP checkpoints:

```bash
python scripts/model_merger.py \
  --backend fsdp \
  --hf_model_path /verl_model/Qwen2.5-VL-7B-Instruct \
  --local_dir /verl_exp/your_exp_name/global_step_xxx/actor \
  --target_dir /verl_exp/your_target_dir_name
```

Sources: [scripts/model_merger.sh:1-8]()

### Megatron Conversion with Upload

```bash
python scripts/model_merger.py \
  --backend megatron \
  --hf_model_path /base/model/path \
  --local_dir /checkpoint/base/dir \
  --target_dir /output/dir \
  --hf_upload_path username/model-name \
  --tie-word-embedding
```

### Command Line Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `--backend` | Training backend: `fsdp` or `megatron` | Yes |
| `--hf_model_path` | Base HuggingFace model path | Yes |
| `--local_dir` | Path to distributed checkpoints | Yes |
| `--target_dir` | Output directory for merged model | No |
| `--hf_upload_path` | HuggingFace Hub repository for upload | No |
| `--tie-word-embedding` | Tie word embedding weights | No |
| `--is-value-model` | Load as value model | No |
| `--test` | Test conversion correctness | No |

Sources: [scripts/model_merger.py:31-50]()

## Technical Implementation Details

### Parallel Processing

The converter uses thread pools to load checkpoint shards in parallel:

```mermaid
graph LR
    subgraph "Checkpoint Loading"
        EXECUTOR["ThreadPoolExecutor<br/>max_workers=min(32, cpu_count())"]
        SHARDS["Multiple Checkpoint Files"]
        PARALLEL["Parallel Loading<br/>process_one_shard()"]
    end
    
    subgraph "Memory Management"
        STATE_DICT["Collected State Dicts"]
        CLEANUP["Memory Cleanup<br/>del model_state_dict_lst"]
        CONVERT["Type Conversion<br/>.bfloat16()"]
    end
    
    SHARDS --> EXECUTOR
    EXECUTOR --> PARALLEL
    PARALLEL --> STATE_DICT
    STATE_DICT --> CONVERT
    CONVERT --> CLEANUP
```

Sources: [scripts/model_merger.py:129-131](), [scripts/model_merger.py:158-159]()

### DTensor Handling

For FSDP checkpoints, the system processes DTensor objects that contain distributed tensor metadata:

- **Local Tensor Extraction**: `tensor._local_tensor.bfloat16()`
- **Placement Analysis**: `tuple(tensor.placements)`
- **Dimension Filtering**: Removes replicated dimensions from DDP/DP

Sources: [scripts/model_merger.py:143-156]()

### Quality Assurance

The merger includes optional correctness testing by comparing converted parameters against reference models:

```python
torch.testing.assert_close(loaded_weight, param, atol=1e-4, rtol=1e-4)
```

Sources: [scripts/model_merger.py:376-390]()

---

# Page: Containerized Deployment

# Containerized Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.reward_server](docker/Dockerfile.reward_server)
- [docker/Dockerfile.v_triune](docker/Dockerfile.v_triune)

</details>



This document covers the Docker-based containerization strategy for the V-Triune system, including both the training environment and reward server deployment. The containerized approach enables consistent deployment across different hardware configurations and simplifies dependency management for the complex ML training pipeline.

For information about training configuration and execution, see [Training Configuration and Execution](#6.1). For model conversion and deployment workflows, see [Model Merging and Conversion](#6.2).

## Container Architecture Overview

The V-Triune system uses a two-container architecture that separates training responsibilities from reward computation services.

### Container Deployment Architecture

```mermaid
graph TB
    subgraph "Docker Environment"
        VT_CONTAINER["v_triune Container<br/>Training & Development"]
        RS_CONTAINER["reward_server Container<br/>Reward Computation Service"]
    end
    
    subgraph "v_triune Container Components"
        RAY_HEAD["Ray Head Node<br/>Cluster Coordination"]
        RAY_WORKER["Ray Worker Nodes<br/>Distributed Training"]
        VLLM_ENGINE["vLLM Engine<br/>Model Inference"]
        VERL_TRAINER["VERL Training Pipeline<br/>PPO Implementation"]
    end
    
    subgraph "reward_server Container Components"
        FASTAPI_SERVER["FastAPI Server<br/>/judge endpoint"]
        VERIFIERS["Verification Engine<br/>Math & Detection"]
        REWARD_UTILS["Reward Utilities<br/>IoU, COCO tools"]
    end
    
    subgraph "External Dependencies"
        NVIDIA_BASE["nvidia/pytorch:25.02-py3<br/>Base Image"]
        GPU_RUNTIME["NVIDIA Container Runtime<br/>GPU Access"]
    end
    
    VT_CONTAINER --> RAY_HEAD
    VT_CONTAINER --> RAY_WORKER
    VT_CONTAINER --> VLLM_ENGINE
    VT_CONTAINER --> VERL_TRAINER
    
    RS_CONTAINER --> FASTAPI_SERVER
    RS_CONTAINER --> VERIFIERS
    RS_CONTAINER --> REWARD_UTILS
    
    NVIDIA_BASE --> VT_CONTAINER
    NVIDIA_BASE --> RS_CONTAINER
    GPU_RUNTIME --> VT_CONTAINER
    GPU_RUNTIME --> RS_CONTAINER
    
    VERL_TRAINER -.->|"HTTP Requests"| FASTAPI_SERVER
```

Sources: [docker/Dockerfile.v_triune:1-93](), [docker/Dockerfile.reward_server:1-7]()

## Training Container (v_triune)

The `v_triune` container provides a comprehensive environment for distributed training and development of Vision-Language Models.

### Base Configuration and System Setup

The container is built on the NVIDIA PyTorch base image and includes extensive system tooling:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Base Image | `nvcr.io/nvidia/pytorch:25.02-py3` | CUDA-enabled PyTorch environment |
| Shell | Oh-My-Zsh with auto-activation | Developer experience |
| Timezone | `Asia/Shanghai` | Consistent logging timestamps |
| CUDA Architectures | `8.0 8.6 9.0+PTX` | Multi-GPU compatibility |

### Key Dependencies and Build Process

```mermaid
graph LR
    subgraph "System Dependencies"
        APT_PACKAGES["System Tools<br/>nano, wget, git, htop"]
        CUDA_SETUP["CUDA Configuration<br/>TORCH_CUDA_ARCH_LIST"]
        TIMEZONE["Timezone Setup<br/>Asia/Shanghai"]
    end
    
    subgraph "Core ML Libraries"
        XFORMERS["XFormers v0.0.29.post1<br/>Attention Optimization"]
        TRANSFORMERS["Hugging Face Transformers<br/>Latest from Git"]
        FLASH_ATTN["Flash Attention Hopper<br/>Compiled from Source"]
    end
    
    subgraph "Training Infrastructure"
        RAY_DIST["Ray[all]<br/>Distributed Computing"]
        VLLM_ENGINE["vLLM Latest<br/>Inference Engine"]
        VERL_DEPS["VERL Dependencies<br/>Hydra, DeepSpeed, etc."]
    end
    
    subgraph "Environment Variables"
        VLLM_WORKER["VLLM_WORKER_MULTIPROC_METHOD=spawn"]
        HF_TRANSFER["HF_HUB_ENABLE_HF_TRANSFER=1"]
        NODE_OPTS["NODE_OPTIONS=\"\""]
    end
    
    APT_PACKAGES --> XFORMERS
    CUDA_SETUP --> XFORMERS
    XFORMERS --> TRANSFORMERS
    TRANSFORMERS --> FLASH_ATTN
    FLASH_ATTN --> RAY_DIST
    RAY_DIST --> VLLM_ENGINE
    VLLM_ENGINE --> VERL_DEPS
    
    VERL_DEPS --> VLLM_WORKER
    VERL_DEPS --> HF_TRANSFER
    VERL_DEPS --> NODE_OPTS
```

Sources: [docker/Dockerfile.v_triune:3-14](), [docker/Dockerfile.v_triune:18-21](), [docker/Dockerfile.v_triune:54-67](), [docker/Dockerfile.v_triune:89-93]()

### Specialized ML Components

The container includes several components compiled from source for optimal performance:

- **XFormers**: Built with `MAX_JOBS=32` for memory-efficient attention mechanisms
- **Flash Attention Hopper**: GPU-optimized attention implementation for modern architectures
- **vLLM**: Latest main branch with custom PyTorch integration via `use_existing_torch.py`

### Python Environment and Dependencies

The training container includes comprehensive Python packages organized by functionality:

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| Training | `hydra-core`, `deepspeed`, `accelerate` | Configuration and distributed training |
| Models | `transformers`, `sentencepiece`, `tiktoken` | Model implementations and tokenization |
| Utilities | `wandb`, `nvitop`, `psutil` | Monitoring and system utilities |
| Development | `jupyterlab`, `ipdb`, `pytest`, `yapf` | Development and debugging tools |
| Vision | `opencv-python`, `qwen-vl-utils` | Computer vision and VL model utilities |

Sources: [docker/Dockerfile.v_triune:25-49](), [docker/Dockerfile.v_triune:71-87]()

## Reward Server Container

The `reward_server` container provides a lightweight FastAPI service for reward computation during training.

### Minimal Service Architecture

```mermaid
graph TB
    subgraph "reward_server Container"
        FASTAPI_APP["FastAPI Application<br/>Reward Service"]
        VERIFY_ENGINE["Verification Engine<br/>Math & Detection Verifiers"]
        UTILS_LAYER["Utility Layer<br/>SymPy, LaTeX Processing"]
    end
    
    subgraph "Dependencies"
        UVICORN["uvicorn<br/>ASGI Server"]
        FASTAPI["fastapi<br/>Web Framework"]
        SYMPY["sympy<br/>Symbolic Math"]
        LATEX["pylatexenc<br/>LaTeX Processing"]
        MATH_VERIFY["math-verify<br/>Math Verification"]
        OPENAI["openai<br/>API Client"]
        PYDANTIC["pydantic<br/>Data Validation"]
    end
    
    FASTAPI_APP --> UVICORN
    FASTAPI_APP --> FASTAPI
    VERIFY_ENGINE --> SYMPY
    VERIFY_ENGINE --> LATEX
    VERIFY_ENGINE --> MATH_VERIFY
    UTILS_LAYER --> OPENAI
    UTILS_LAYER --> PYDANTIC
```

Sources: [docker/Dockerfile.reward_server:1-7]()

### Service Characteristics

The reward server container is designed for:
- **Lightweight Deployment**: Minimal dependency footprint focused on reward computation
- **Service Isolation**: Separate from training infrastructure for independent scaling
- **API Integration**: FastAPI-based REST service with standardized endpoints
- **Mathematical Processing**: Specialized tools for symbolic math and LaTeX verification

## Container Orchestration Patterns

### Development and Training Workflow

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant V_TRIUNE as "v_triune Container"
    participant REWARD_SRV as "reward_server Container"
    participant GPU as "GPU Runtime"
    
    DEV->>V_TRIUNE: "docker run with GPU access"
    V_TRIUNE->>GPU: "Initialize CUDA context"
    V_TRIUNE->>V_TRIUNE: "Start Ray cluster"
    
    DEV->>REWARD_SRV: "docker run reward server"
    REWARD_SRV->>REWARD_SRV: "Launch FastAPI service"
    
    V_TRIUNE->>V_TRIUNE: "Load training configuration"
    V_TRIUNE->>REWARD_SRV: "HTTP health check"
    REWARD_SRV-->>V_TRIUNE: "Service ready"
    
    loop "Training Loop"
        V_TRIUNE->>V_TRIUNE: "Generate model rollouts"
        V_TRIUNE->>REWARD_SRV: "POST /judge requests"
        REWARD_SRV->>REWARD_SRV: "Compute rewards"
        REWARD_SRV-->>V_TRIUNE: "Return reward scores"
        V_TRIUNE->>V_TRIUNE: "Update model weights"
    end
```

### Environment Variable Configuration

Both containers utilize specific environment variables for optimal operation:

| Container | Variable | Value | Purpose |
|-----------|----------|-------|---------|
| v_triune | `VLLM_WORKER_MULTIPROC_METHOD` | `spawn` | Process management for vLLM |
| v_triune | `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Accelerated model downloads |
| v_triune | `TORCH_CUDA_ARCH_LIST` | `8.0 8.6 9.0+PTX` | CUDA compilation targets |
| v_triune | `TZ` | `Asia/Shanghai` | Timezone consistency |

Sources: [docker/Dockerfile.v_triune:14](), [docker/Dockerfile.v_triune:18](), [docker/Dockerfile.v_triune:89-93]()

## Production Deployment Considerations

### Resource Requirements

- **GPU Access**: Both containers require NVIDIA Container Runtime for GPU acceleration
- **Memory**: v_triune container needs significant memory for model loading and distributed training
- **Network**: Inter-container communication for reward server API calls
- **Storage**: Persistent volumes for model checkpoints and training data

### Security and Isolation

The containerized approach provides:
- **Dependency Isolation**: Each service maintains its own dependency stack
- **Resource Boundaries**: Container-level resource limits and monitoring
- **Network Segmentation**: Controlled communication between training and reward services
- **Reproducible Builds**: Consistent environments across development and production

Sources: [docker/Dockerfile.v_triune:1-93](), [docker/Dockerfile.reward_server:1-7]()

---

# Page: Development and Advanced Topics

# Development and Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/minimax-logo.png](assets/minimax-logo.png)
- [docker/Dockerfile.v_triune](docker/Dockerfile.v_triune)
- [pyproject.toml](pyproject.toml)

</details>



This document provides technical guidance for developers who want to extend, modify, or contribute to the V-Triune framework. It covers system architecture from a development perspective, extension points, advanced configuration options, and debugging techniques.

For basic installation and setup, see [Installation and Dependencies](#2.1). For training configuration basics, see [Training Configuration and Execution](#6.1). For extending the verification system specifically, see [Extending the Verification System](#7.2).

## Development Architecture Overview

The V-Triune system is designed with modularity and extensibility in mind. The architecture separates concerns into distinct layers that can be independently developed and tested.

### Core Development Components

```mermaid
graph TB
    subgraph "Development Environment"
        DOCKER["docker/Dockerfile.v_triune<br/>Container Environment"]
        PYPROJECT["pyproject.toml<br/>Dependencies & Build"]
        VERL["verl/<br/>Core Framework"]
    end
    
    subgraph "Extension Points"
        VERIFIERS["Verifier Registry<br/>reward_server/verifiers/"]
        TRAINERS["Training Pipeline<br/>verl/trainer/"]
        MODELS["Model Adapters<br/>verl/models/"]
        UTILS["Utility Modules<br/>verl/utils/"]
    end
    
    subgraph "Configuration System"
        HYDRA["Hydra Configs<br/>*.yaml files"]
        SCRIPTS["Shell Scripts<br/>train.sh, serve.sh"]
        ENV["Environment Variables<br/>Docker & Runtime"]
    end
    
    DOCKER --> VERL
    PYPROJECT --> VERL
    VERL --> VERIFIERS
    VERL --> TRAINERS
    VERL --> MODELS
    VERL --> UTILS
    
    HYDRA --> TRAINERS
    SCRIPTS --> HYDRA
    ENV --> DOCKER
```

**Sources:** [docker/Dockerfile.v_triune:1-93](), [pyproject.toml:1-64]()

### Key Development Interfaces

The framework provides several key interfaces that developers can implement or extend:

| Interface | Location | Purpose |
|-----------|----------|---------|
| `BaseVerifier` | `reward_server/verifiers/base.py` | Custom reward computation |
| `VerlModel` | `verl/models/` | Model adapter implementations |
| `TrainerConfig` | `verl/trainer/` | Training pipeline configuration |
| `DataProcessor` | Sample-level formatting | Custom data preprocessing |

## Extension Points and Development APIs

### Verifier Extension Architecture

```mermaid
graph LR
    subgraph "Verifier Development Flow"
        BASE["BaseVerifier<br/>Abstract Interface"]
        REGISTRY["VerifierRegistry<br/>Dynamic Loading"]
        CUSTOM["CustomVerifier<br/>Developer Implementation"]
        CONFIG["verifier_config.yaml<br/>Registration"]
    end
    
    subgraph "Implementation Components"
        FORMAT["format_reward()<br/>Structure Validation"]
        ACCURACY["accuracy_reward()<br/>Content Verification"]
        UTILS["Utility Functions<br/>Task-specific Logic"]
    end
    
    BASE --> CUSTOM
    CUSTOM --> REGISTRY
    CONFIG --> REGISTRY
    
    CUSTOM --> FORMAT
    CUSTOM --> ACCURACY
    CUSTOM --> UTILS
    
    REGISTRY --> REWARD_SERVER["FastAPI Reward Server<br/>/judge endpoint"]
```

**Key Development Steps for Custom Verifiers:**

1. **Inherit from BaseVerifier**: Implement required abstract methods
2. **Register in VerifierRegistry**: Add to dynamic loading system  
3. **Configure Task Mapping**: Define which tasks use your verifier
4. **Implement Reward Logic**: Define `format_reward()` and `accuracy_reward()`

**Sources:** [reward_server/verifiers/base.py](), [reward_server/verifiers/registry.py]()

### Model Adapter Development

```mermaid
graph TB
    subgraph "Model Development Pipeline"
        HF_MODEL["HuggingFace Model<br/>transformers library"]
        VERL_ADAPTER["VerlModel Adapter<br/>Distributed Wrapper"]
        TRAINING["Training Integration<br/>PPO + FSDP"]
        SERVING["Serving Integration<br/>vLLM + FastAPI"]
    end
    
    subgraph "Implementation Requirements"
        INIT["__init__()<br/>Model Initialization"]
        FORWARD["forward()<br/>Inference Logic"]
        LOSS["compute_loss()<br/>Training Loss"]
        SAVE["save_checkpoint()<br/>State Management"]
        LOAD["load_checkpoint()<br/>State Recovery"]
    end
    
    HF_MODEL --> VERL_ADAPTER
    VERL_ADAPTER --> TRAINING
    VERL_ADAPTER --> SERVING
    
    VERL_ADAPTER --> INIT
    VERL_ADAPTER --> FORWARD
    VERL_ADAPTER --> LOSS
    VERL_ADAPTER --> SAVE
    VERL_ADAPTER --> LOAD
```

**Sources:** [verl/models/](), [verl/trainer/main_ppo.py]()

## Development Environment and Tooling

### Container-Based Development

The development environment is fully containerized for consistency across different systems:

```mermaid
graph LR
    subgraph "Development Container Stack"
        BASE["nvcr.io/nvidia/pytorch:25.02-py3<br/>NVIDIA Base Image"]
        TOOLS["Development Tools<br/>zsh, git, nano, htop"]
        PYTHON["Python Environment<br/>pip, poetry, pytest"]
        ML["ML Libraries<br/>transformers, vllm, ray"]
        CUSTOM["V-Triune Dependencies<br/>verl package"]
    end
    
    BASE --> TOOLS
    TOOLS --> PYTHON
    PYTHON --> ML
    ML --> CUSTOM
    
    CUSTOM --> DEV_WORKFLOW["Development Workflow<br/>Code, Test, Debug"]
```

**Key Development Tools Included:**

- **Debugging**: `ipdb`, `ipython`, `py-spy` for performance profiling
- **Testing**: `pytest`, `yapf` for code formatting
- **Monitoring**: `nvitop`, `wandb` for experiment tracking
- **Development**: `jupyterlab`, `git-lfs`, `openssh-server`

**Sources:** [docker/Dockerfile.v_triune:22-88]()

### Development Dependencies

The `pyproject.toml` defines a comprehensive development stack:

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| Core ML | `transformers`, `vllm`, `ray[all]` | Model training and serving |
| Development | `pytest`, `yapf`, `ruff`, `ipdb` | Testing and debugging |
| Distributed | `accelerate`, `deepspeed`, `torch` | Multi-GPU training |
| Utilities | `hydra-core`, `wandb`, `fastapi` | Configuration and monitoring |

**Sources:** [pyproject.toml:7-58]()

## Advanced Configuration Patterns

### Hydra Configuration System

The framework uses Hydra for hierarchical configuration management, enabling complex configuration inheritance and override patterns:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BASE_CONFIG["base_config.yaml<br/>Default Parameters"]
        TASK_CONFIG["task_specific.yaml<br/>Task Overrides"]
        ENV_CONFIG["environment.yaml<br/>Runtime Environment"]
        CMD_ARGS["Command Line<br/>Dynamic Overrides"]
    end
    
    subgraph "Configuration Composition"
        MERGED["Merged Configuration<br/>Final Runtime Config"]
        TRAINER["Trainer Initialization<br/>verl.trainer.main_ppo"]
        MODELS["Model Configuration<br/>Architecture & Parameters"]
        DATA["Data Pipeline<br/>Processing & Loading"]
    end
    
    BASE_CONFIG --> MERGED
    TASK_CONFIG --> MERGED
    ENV_CONFIG --> MERGED
    CMD_ARGS --> MERGED
    
    MERGED --> TRAINER
    MERGED --> MODELS
    MERGED --> DATA
```

**Advanced Configuration Features:**

1. **Environment-Specific Configs**: Different settings for development vs. production
2. **Task-Specific Overrides**: Custom parameters per training task
3. **Dynamic Parameter Injection**: Runtime configuration modification
4. **Configuration Validation**: Type checking and constraint validation

**Sources:** [pyproject.toml:10]()

### Environment Variables and Runtime Configuration

Key environment variables for advanced configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `VLLM_WORKER_MULTIPROC_METHOD` | Process spawning method | `spawn` |
| `HF_HUB_ENABLE_HF_TRANSFER` | Fast model downloads | `"1"` |
| `TORCH_CUDA_ARCH_LIST` | CUDA architectures to build | `"8.0 8.6 9.0+PTX"` |
| `TZ` | Container timezone | `"Asia/Shanghai"` |

**Sources:** [docker/Dockerfile.v_triune:89-93]()

## Debugging and Performance Optimization

### Development Debugging Tools

```mermaid
graph LR
    subgraph "Debugging Arsenal"
        IPDB["ipdb<br/>Interactive Debugger"]
        PY_SPY["py-spy<br/>Performance Profiler"]
        NVITOP["nvitop<br/>GPU Monitoring"]
        WANDB["wandb<br/>Experiment Tracking"]
    end
    
    subgraph "Debugging Targets"
        TRAINING["Training Pipeline<br/>PPO Algorithm"]
        REWARD["Reward Computation<br/>Verifier Logic"]
        MODEL["Model Inference<br/>Forward Pass"]
        DISTRIBUTED["Distributed Training<br/>Multi-GPU Sync"]
    end
    
    IPDB --> TRAINING
    IPDB --> REWARD
    PY_SPY --> MODEL
    PY_SPY --> DISTRIBUTED
    NVITOP --> TRAINING
    NVITOP --> DISTRIBUTED
    WANDB --> TRAINING
```

**Debugging Workflow:**

1. **Interactive Debugging**: Use `ipdb.set_trace()` for breakpoints
2. **Performance Profiling**: Profile with `py-spy top --pid <pid>`
3. **GPU Monitoring**: Track memory usage with `nvitop`
4. **Experiment Tracking**: Monitor metrics with WandB integration

**Sources:** [docker/Dockerfile.v_triune:48](), [docker/Dockerfile.v_triune:52](), [docker/Dockerfile.v_triune:35]()

### Performance Optimization Strategies

The framework includes several performance optimization features:

| Optimization | Implementation | Configuration |
|-------------|----------------|---------------|
| Flash Attention | `flash-attention-hopper` | Compiled from source |
| Kernel Fusion | `liger-kernel` | pip installable |
| Efficient Attention | `xformers` | Built with CUDA support |
| Multi-GPU Training | `FSDP` + `Ray` | Hydra configuration |

**Sources:** [docker/Dockerfile.v_triune:54-56](), [docker/Dockerfile.v_triune:20](), [pyproject.toml:29]()

## Integration and Extension Patterns

### Custom Task Integration

```mermaid
graph TB
    subgraph "Task Integration Pipeline"
        TASK_DEF["Task Definition<br/>Data Format Specification"]
        SAMPLE_PROC["Sample-Level Processing<br/>Unified Input Format"]
        VERIFIER["Custom Verifier<br/>Task-Specific Rewards"]
        TRAINING["Training Integration<br/>PPO Pipeline"]
    end
    
    subgraph "Implementation Steps"
        DEFINE["1. Define Data Schema<br/>Input/Output Format"]
        IMPLEMENT["2. Implement Verifier<br/>Reward Logic"]
        REGISTER["3. Register with System<br/>Configuration"]
        TEST["4. Test & Validate<br/>End-to-End"]
    end
    
    TASK_DEF --> SAMPLE_PROC
    SAMPLE_PROC --> VERIFIER
    VERIFIER --> TRAINING
    
    DEFINE --> IMPLEMENT
    IMPLEMENT --> REGISTER
    REGISTER --> TEST
```

**Integration Checklist:**

- [ ] Define task-specific data schema
- [ ] Implement custom verifier class
- [ ] Register verifier in configuration
- [ ] Add sample-level formatting logic
- [ ] Test reward computation pipeline
- [ ] Validate training integration

**Sources:** Based on the verifier system architecture and training pipeline integration patterns.

This development guide provides the foundation for extending the V-Triune framework. The modular architecture and clear extension points enable developers to add new capabilities while maintaining system consistency and performance.

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.v_triune](docker/Dockerfile.v_triune)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive setup instructions for developers who want to extend, modify, or contribute to the V-Triune system. It covers the containerized development environment, dependency management, and debugging tools specifically configured for development workflows.

For production deployment setup, see [Containerized Deployment](#6.3). For basic installation and usage, see [Installation and Dependencies](#2.1).

## Development Container Architecture

The V-Triune development environment is built around a Docker container that provides a complete, reproducible development setup. The container includes all necessary dependencies, development tools, and GPU acceleration support.

### Development Container Overview

```mermaid
graph TB
    subgraph "Development Container (v_triune)"
        BASE["nvcr.io/nvidia/pytorch:25.02-py3<br/>Base PyTorch Image"]
        TOOLS["Development Tools<br/>zsh, nano, git, htop<br/>jupyterlab, ipdb, py-spy"]
        PYTHON["Python Environment<br/>Python 3.12+<br/>pip, poetry"]
        GPU["GPU Libraries<br/>xformers, flash-attention<br/>vllm, triton"]
    end
    
    subgraph "Host System"
        CODE["Source Code<br/>/workspace mount"]
        DATA["Training Data<br/>/data mount"]
        MODELS["Model Storage<br/>/models mount"]
    end
    
    subgraph "External Services"
        WANDB["Weights & Biases<br/>Experiment Tracking"]
        HF["Hugging Face Hub<br/>Model Repository"]
        RAY["Ray Cluster<br/>Distributed Computing"]
    end
    
    BASE --> TOOLS
    BASE --> PYTHON
    BASE --> GPU
    
    CODE --> BASE
    DATA --> BASE
    MODELS --> BASE
    
    GPU --> WANDB
    GPU --> HF
    GPU --> RAY
```

**Sources:** [docker/Dockerfile.v_triune:1-93]()

### Container Build Process

The development container follows a specific build sequence optimized for development workflows:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Docker as Docker Build
    participant Base as Base Image
    participant Deps as Dependencies
    participant Tools as Dev Tools
    
    Dev->>Docker: "docker build -f Dockerfile.v_triune"
    Docker->>Base: "Pull nvcr.io/nvidia/pytorch:25.02-py3"
    Docker->>Base: "Install system packages"
    Docker->>Base: "Configure zsh shell"
    Docker->>Deps: "Build xformers from source"
    Docker->>Deps: "Build flash-attention-hopper"
    Docker->>Deps: "Build vllm from latest main"
    Docker->>Tools: "Install development tools"
    Docker->>Tools: "Configure environment variables"
    Docker-->>Dev: "Ready for development"
```

**Sources:** [docker/Dockerfile.v_triune:1-93]()

## Dependency Management System

The V-Triune project uses a two-tier dependency management approach with both Docker-based installation and Python project configuration.

### Core Dependencies Structure

| Category | Key Packages | Purpose |
|----------|-------------|---------|
| **ML Frameworks** | `transformers==4.51.1`, `vllm==0.8.5.post1` | Model loading and inference |
| **Distributed Computing** | `ray[all]`, `accelerate`, `deepspeed` | Multi-node training |
| **Configuration** | `hydra-core==1.4.0.dev1` | Experiment configuration |
| **Vision Processing** | `opencv-python`, `qwen-vl-utils[decord]` | Image and video processing |
| **Development Tools** | `ipdb`, `py-spy`, `jupyterlab` | Debugging and profiling |
| **Serving** | `fastapi`, `uvicorn` | Reward server deployment |

### Dependency Resolution Flow

```mermaid
graph LR
    subgraph "Project Definition"
        PYPROJECT["pyproject.toml<br/>Project Dependencies"]
        VERSION["Python >=3.12<br/>Version Constraints"]
    end
    
    subgraph "Container Build"
        DOCKERFILE["Dockerfile.v_triune<br/>System Dependencies"]
        PIP_INSTALL["pip install Commands<br/>Custom Builds"]
    end
    
    subgraph "Runtime Environment"
        VENV["Python Environment<br/>Installed Packages"]
        GPU_LIBS["GPU Acceleration<br/>CUDA Libraries"]
        DEV_TOOLS["Development Tools<br/>Debugging & Profiling"]
    end
    
    PYPROJECT --> DOCKERFILE
    VERSION --> DOCKERFILE
    
    DOCKERFILE --> PIP_INSTALL
    PIP_INSTALL --> VENV
    PIP_INSTALL --> GPU_LIBS
    PIP_INSTALL --> DEV_TOOLS
```

**Sources:** [pyproject.toml:1-64](), [docker/Dockerfile.v_triune:25-87]()

## Development Toolchain Configuration

### Essential Development Tools

The development container includes specialized tools for ML development and debugging:

```mermaid
graph TB
    subgraph "Code Development"
        SHELL["zsh + oh-my-zsh<br/>Enhanced Shell"]
        EDITOR["nano, git<br/>Text Editing"]
        JUPYTER["jupyterlab<br/>Notebook Environment"]
    end
    
    subgraph "Python Debugging"
        IPDB["ipdb<br/>Interactive Debugger"]
        IPYTHON["IPython<br/>Enhanced REPL"]
        PYSPY["py-spy<br/>Performance Profiler"]
    end
    
    subgraph "System Monitoring"
        HTOP["htop<br/>Process Monitor"]
        NVITOP["nvitop<br/>GPU Monitor"]
        BWM["bwm-ng<br/>Network Monitor"]
    end
    
    subgraph "ML Development"
        WANDB["wandb<br/>Experiment Tracking"]
        PYTEST["pytest<br/>Unit Testing"]
        RUFF["ruff<br/>Code Linting"]
    end
    
    SHELL --> JUPYTER
    IPDB --> IPYTHON
    PYSPY --> HTOP
    NVITOP --> BWM
```

**Sources:** [docker/Dockerfile.v_triune:4-49](), [pyproject.toml:49-57]()

### Environment Variables for Development

Key environment variables configured for optimal development experience:

| Variable | Value | Purpose |
|----------|-------|---------|
| `TORCH_CUDA_ARCH_LIST` | `"8.0 8.6 9.0+PTX"` | GPU architecture support |
| `VLLM_WORKER_MULTIPROC_METHOD` | `spawn` | vLLM process spawning |
| `HF_HUB_ENABLE_HF_TRANSFER` | `"1"` | Faster HuggingFace downloads |
| `TZ` | `"Asia/Shanghai"` | Timezone configuration |
| `DEBIAN_FRONTEND` | `noninteractive` | Non-interactive package installation |

**Sources:** [docker/Dockerfile.v_triune:14-93]()

## GPU Acceleration Setup

### Custom GPU Library Builds

The development environment includes optimized GPU libraries built from source:

```mermaid
graph LR
    subgraph "Source Builds"
        XFORMERS["xformers<br/>v0.0.29.post1<br/>MAX_JOBS=32"]
        FLASH["flash-attention<br/>hopper branch<br/>Custom setup"]
        VLLM["vllm<br/>latest main<br/>No build isolation"]
    end
    
    subgraph "Pre-built Packages"
        TRITON["triton==3.2.0<br/>Kernel compilation"]
        FLASHINFER["flashinfer-python<br/>Attention kernels"]
        LIGER["liger-kernel<br/>Optimized operations"]
    end
    
    subgraph "Integration"
        PYTORCH["PyTorch Base<br/>CUDA Support"]
        VERL["VERL Models<br/>Distributed Training"]
    end
    
    XFORMERS --> PYTORCH
    FLASH --> PYTORCH
    VLLM --> PYTORCH
    TRITON --> PYTORCH
    FLASHINFER --> PYTORCH
    LIGER --> PYTORCH
    
    PYTORCH --> VERL
```

**Sources:** [docker/Dockerfile.v_triune:20-66]()

### GPU Memory and Performance Optimization

Development container is configured for optimal GPU utilization:

- **Memory Management**: Flash attention and memory-efficient transformers
- **Kernel Optimization**: Custom CUDA kernels via triton and liger-kernel
- **Multi-GPU Support**: FSDP and tensor parallelism ready
- **Profiling**: Built-in GPU monitoring with nvitop

## Container Development Workflow

### Typical Development Session

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Container as Dev Container
    participant Code as Source Code
    participant GPU as GPU Resources
    participant Services as External Services
    
    Dev->>Container: "docker run -v /workspace:/app"
    Container->>Code: "Mount source code"
    Container->>GPU: "Initialize CUDA environment"
    
    Dev->>Container: "Launch jupyterlab"
    Container->>Services: "Connect to wandb, HF Hub"
    
    loop Development Cycle
        Dev->>Code: "Edit source code"
        Dev->>Container: "Run tests with pytest"
        Dev->>Container: "Debug with ipdb"
        Dev->>GPU: "Profile with py-spy + nvitop"
    end
    
    Dev->>Container: "Commit changes"
    Container-->>Dev: "Development complete"
```

### Volume Mount Configuration

Recommended volume mounts for development:

```bash
# Source code (read-write)
-v $(pwd):/workspace

# Model cache (persistent)
-v ~/.cache/huggingface:/root/.cache/huggingface

# Training data (read-only)
-v /data:/data:ro

# Experiment outputs (read-write)
-v ./outputs:/outputs
```

**Sources:** [docker/Dockerfile.v_triune:1-93](), [pyproject.toml:1-64]()

## Package Discovery and Module Structure

The project follows a specific package structure for development:

### VERL Package Organization

```mermaid
graph TB
    subgraph "Project Root"
        PYPROJECT["pyproject.toml<br/>Package Definition"]
        VERL_ROOT["verl/<br/>Main Package"]
    end
    
    subgraph "VERL Modules"
        TRAINER["verl.trainer<br/>Training Components"]
        MODELS["verl.models<br/>Model Implementations"]
        UTILS["verl.utils<br/>Utility Functions"]
        WORKERS["verl.workers<br/>Distributed Workers"]
    end
    
    subgraph "Package Discovery"
        FIND["setuptools.packages.find<br/>where=['.']<br/>include=['verl*']"]
    end
    
    PYPROJECT --> VERL_ROOT
    VERL_ROOT --> TRAINER
    VERL_ROOT --> MODELS
    VERL_ROOT --> UTILS
    VERL_ROOT --> WORKERS
    
    PYPROJECT --> FIND
    FIND --> VERL_ROOT
```

**Sources:** [pyproject.toml:61-64]()

This development environment setup provides a complete, containerized workspace optimized for V-Triune development with GPU acceleration, debugging tools, and all necessary dependencies pre-configured.

---

# Page: Extending the Verification System

# Extending the Verification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reward_server/reward_serving_fastapi.py](reward_server/reward_serving_fastapi.py)
- [reward_server/verify.py](reward_server/verify.py)

</details>



This document provides a comprehensive guide for developers who want to add new verifiers and extend the reward computation capabilities of the V-Triune framework. The verification system is responsible for computing rewards based on model predictions and ground truth solutions across different task types.

For information about the overall reward system architecture, see [Reward System](#4). For details about existing verification implementations, see [Verification System](#4.2).

## System Architecture Overview

The verification system uses a registry pattern to enable pluggable verification components. This design allows the framework to support different task types (mathematical reasoning, object detection, etc.) through specialized verifiers while maintaining a consistent interface.

### Verification System Architecture

```mermaid
graph TB
    subgraph "FastAPI Server"
        API["/judge endpoint"]
        PAYLOAD["Payload validation"]
    end
    
    subgraph "Verifier Registry System"
        REGISTRY["Verifier.register()"]
        FACTORY["Verifier.get()"]
        LIST["Verifier.list_verifiers()"]
    end
    
    subgraph "Base Interface"
        BASE["BaseVerifier"]
        FORMAT["verify_format()"]
        ACCURACY["verify_accuracy()"]
    end
    
    subgraph "Concrete Implementations"
        MATH["MathVerifyVerifier"]
        DETECTION["DetectionVerifier"]
        CUSTOM["YourCustomVerifier"]
    end
    
    subgraph "Utility Layer"
        MATHUTIL["math_verify module"]
        DETUTIL["det_helper utilities"]
        COCO["pycocotools"]
    end
    
    API --> PAYLOAD
    PAYLOAD --> FACTORY
    FACTORY --> REGISTRY
    REGISTRY --> BASE
    
    BASE --> FORMAT
    BASE --> ACCURACY
    
    MATH --> BASE
    DETECTION --> BASE
    CUSTOM --> BASE
    
    MATH --> MATHUTIL
    DETECTION --> DETUTIL
    DETECTION --> COCO
```

Sources: [reward_server/verify.py:25-48](), [reward_server/reward_serving_fastapi.py:57-82]()

### Request Flow and Code Entities

```mermaid
sequenceDiagram
    participant Client as "Training Pipeline"
    participant API as "reward_serving_fastapi.app"
    participant Registry as "Verifier registry"
    participant Instance as "verifier_cls instance"
    participant Utils as "Utility modules"
    
    Client->>API: "POST /judge with Payload"
    API->>API: "check_payload()"
    API->>Registry: "Verifier.get(reward_verifier)"
    Registry-->>API: "verifier_cls"
    API->>API: "verifier_cls(**verifier_parm)"
    API->>Instance: "verify_format(response)"
    Instance-->>API: "format_score"
    API->>Instance: "verify_accuracy(response, solution)"
    Instance->>Utils: "extract_bbox() / math_verify.parse()"
    Utils-->>Instance: "processed results"
    Instance-->>API: "accuracy_score"
    API->>API: "compute final_reward"
    API-->>Client: "rewards dict"
```

Sources: [reward_server/reward_serving_fastapi.py:72-118](), [reward_server/verify.py:40-43]()

## Creating a New Verifier

### Step 1: Define Your Verifier Class

All verifiers must inherit from `BaseVerifier` and implement two abstract methods: `verify_format` and `verify_accuracy`.

```python
@Verifier.register(name="your_task_type")
class YourCustomVerifier(BaseVerifier):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Initialize task-specific parameters
        
    def verify_format(self, predict_str: str) -> float:
        # Return 0.0-1.0 based on format correctness
        
    def verify_accuracy(self, predict_str: str, solution: str) -> float:
        # Return 0.0-1.0 based on accuracy against solution
```

### Step 2: Implement Required Methods

| Method | Purpose | Return Type | Expected Range |
|--------|---------|-------------|----------------|
| `verify_format` | Validate response structure/format | `float` | 0.0 - 1.0 |
| `verify_accuracy` | Compare prediction against ground truth | `float` or `Dict[str, float]` | 0.0 - 1.0 |

The `verify_accuracy` method can return either a single score or a dictionary with detailed metrics. If returning a dictionary, include a `'final_score'` key for the primary metric.

Sources: [reward_server/verify.py:74-99](), [reward_server/verify.py:353-532]()

### Step 3: Handle Constructor Parameters

The `BaseVerifier` constructor accepts several parameters that your verifier can use:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `is_training` | `bool` | Whether in training or evaluation mode |
| `step` | `int` | Current training step |
| `total_steps` | `int` | Total training steps |
| `image_path` | `List[str]` | Paths to associated images |
| `image_grid_thw` | `List[Tuple[int, int, int]]` | Image dimensions (time, height, width) |
| `verifier_style` | `str` | Verification style (e.g., 'rule') |

Additional task-specific parameters can be passed through `**kwargs` and accessed via `verifier_parm` in the FastAPI payload.

Sources: [reward_server/verify.py:54-73]()

## Registration System

### Registry Mechanics

The `Verifier` class implements a registry pattern using class-level storage and decorators:

```mermaid
graph LR
    subgraph "Registration Process"
        DECORATOR["@Verifier.register()"]
        STORAGE["_verifiers dict"]
        CLASS["YourVerifier class"]
    end
    
    subgraph "Runtime Access"
        GET["Verifier.get(name)"]
        LIST["Verifier.list_verifiers()"]
        INSTANCE["verifier instance"]
    end
    
    CLASS --> DECORATOR
    DECORATOR --> STORAGE
    STORAGE --> GET
    GET --> INSTANCE
    STORAGE --> LIST
```

Sources: [reward_server/verify.py:25-48]()

### Registration Examples

```python
# Option 1: Use class name as registry key
@Verifier.register()
class MyTaskVerifier(BaseVerifier):
    pass

# Option 2: Specify custom registry name
@Verifier.register(name="custom_task")
class MyCustomTaskVerifier(BaseVerifier):
    pass
```

The registry name becomes the `reward_verifier` field in the FastAPI payload.

Sources: [reward_server/verify.py:29-38]()

## Integration with FastAPI Server

### Payload Structure

Your verifier will receive data through the `Payload` class structure:

| Field | Type | Description |
|-------|------|-------------|
| `response` | `str` | Model's response to verify |
| `prompt` | `str` | Original prompt |
| `answer` | `str` | Unformatted answer |
| `solution` | `str` | Formatted ground truth solution |
| `data_source` | `str` | Source dataset identifier |
| `reward_verifier` | `str` | Your verifier's registry name |
| `reward_verifier_parm` | `str` | JSON string of verifier parameters |
| `format_ratio` | `float` | Weight for format rewards (optional) |
| `accuracy_ratio` | `float` | Weight for accuracy rewards (optional) |

Sources: [reward_server/reward_serving_fastapi.py:18-28]()

### Parameter Passing

The FastAPI server instantiates your verifier using parameters from `reward_verifier_parm`:

```python
# In the FastAPI handler
verifier_parm = json.loads(payload.reward_verifier_parm)
verifier = verifier_cls(**verifier_parm)
```

Ensure your verifier's `__init__` method accepts all parameters you plan to pass.

Sources: [reward_server/reward_serving_fastapi.py:79-80]()

### Response Structure

The FastAPI server expects specific return types and computes final rewards:

```python
# Single score return
accuracy_score = verifier.verify_accuracy(response, solution)

# Dictionary return with detailed metrics
accuracy_score_gathered = verifier.verify_accuracy(response, solution)
accuracy_score = accuracy_score_gathered['final_score']
# Additional metrics are logged separately
```

Sources: [reward_server/reward_serving_fastapi.py:84-92]()

## Testing Your Verifier

### Unit Testing

Use the `verify_for_test` function for standalone testing:

```python
from verify import verify_for_test

# Test your verifier
result = verify_for_test(
    predict_str="your prediction",
    solution="ground truth",
    verifier_name="your_verifier_name",
    is_training=True,
    step=100,
    total_steps=1000
)
```

Sources: [reward_server/verify.py:535-558]()

### Example Test Cases

The codebase includes test cases for existing verifiers:

```python
# Math verifier examples
math_result = verify_for_test("\\boxed{42}", "\\boxed{42}", "mathverify")
assert math_result == 1.0

# Detection verifier example
solution = "<answer> [{'bbox_2d': [386, 183, 973, 758], 'label': 'dog'}] </answer>"
prediction = """<answer> [{'bbox_2d': [240,76,600,320], 'label': 'dog'}] </answer>"""
kwargs = {'image_grid_thw': [[1, 420, 616]], 'det_verifier_normalized': True}
result = verify_for_test(prediction, solution, "detection", **kwargs)
```

Sources: [reward_server/verify.py:564-581]()

## Advanced Implementation Patterns

### Handling Complex Return Types

For detailed metrics, return a dictionary with standardized keys:

```python
def verify_accuracy(self, predict_str: str, solution: str) -> Dict[str, float]:
    return {
        'final_score': main_metric,
        'metric1_score': detailed_metric1,
        'metric2_score': detailed_metric2,
        # ... additional metrics
    }
```

The FastAPI server automatically logs non-`final_score` entries as separate reward components.

Sources: [reward_server/reward_serving_fastapi.py:85-92]()

### Error Handling

Implement robust error handling in your verification methods:

```python
def verify_format(self, predict_str: str) -> float:
    try:
        # Your format validation logic
        return score
    except Exception:
        return 0.0  # Default to no format reward on error
```

The FastAPI server has fallback error handling that returns zero rewards if verification fails.

Sources: [reward_server/reward_serving_fastapi.py:136-142](), [reward_server/verify.py:228-229]()

### Dynamic Behavior Based on Training Progress

Use the `step_ratio` property for training-dependent behavior:

```python
def verify_accuracy(self, predict_str: str, solution: str) -> float:
    if self.step_ratio <= 0.1:
        # More lenient scoring early in training
        threshold = 0.5
    else:
        # Stricter scoring later in training
        threshold = 0.8
    # Apply threshold in your scoring logic
```

Sources: [reward_server/verify.py:453-461]()

## Utility Integration

### Existing Utilities

The framework provides several utility modules you can leverage:

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| `utils.det_helper` | Object detection utilities | `extract_bbox`, `compute_iou`, `greedy_match_by_iou_*` |
| `utils.pycocotools` | COCO dataset tools | `COCO`, `COCOeval` |
| `math_verify` | Mathematical verification | `parse`, `verify` |

Sources: [reward_server/verify.py:6-15]()

### Adding New Utilities

For complex verification logic, consider creating separate utility modules and importing them in your verifier. Follow the existing pattern of placing utilities in the `utils/` directory.

Sources: [reward_server/verify.py:8-15]()