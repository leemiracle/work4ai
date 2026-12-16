<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · page 4 Research Tasks · fetched 2026-11-19 -->

# Research Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the 12 research tasks supported by InternAgent, spanning both AI and scientific domains. Each task represents a complete research problem that can be automated end-to-end through InternAgent's closed-loop system. This page explains the task taxonomy, common structural patterns, integration mechanisms, and performance characteristics.

For detailed system architecture and agent orchestration, see [System Architecture](#3). For an in-depth case study of a specific task implementation, see [AutoTSF: Time Series Forecasting](#5).

**Sources:** [README.md:23-23](), [README.md:57-71]()

---

## Task Taxonomy

InternAgent's 12 research tasks are organized into two primary domains, each presenting distinct methodological challenges and validation requirements.

### AI Domain Tasks

These tasks focus on computer vision, natural language processing, and multimodal learning problems where the primary innovation lies in model architectures, training strategies, and data preprocessing techniques.

| Task ID | Task Name | Domain | Primary Challenge |
|---------|-----------|--------|-------------------|
| AutoSenCls | Sentiment Classification | NLP | Text representation and classification |
| Auto2DCls | 2D Image Classification | Computer Vision | Image feature extraction |
| Auto3DCls | 3D Point Cloud Classification | 3D Vision | Geometric structure understanding |
| Auto2DSeg | 2D Semantic Segmentation | Computer Vision | Dense pixel-wise prediction |
| AutoPCDet | Point Cloud Detection | 3D Vision | 3D object localization in autonomous driving |
| AutoVLM | Vision-Language Model Fine-tuning | Multimodal Learning | Cross-modal alignment and reasoning |

**Sources:** [README.md:23-23](), [README.md:65-70]()

### Scientific Domain Tasks

These tasks address domain-specific scientific problems requiring specialized domain knowledge, physics-based constraints, or biochemical understanding.

| Task ID | Task Name | Domain | Primary Challenge |
|---------|-----------|--------|-------------------|
| AutoRYP | Suzuki Yield Prediction | Chemistry | Reaction outcome prediction |
| AutoMD | Molecular Dynamics | Computational Chemistry | Force field modeling |
| AutoPower | Power Flow Estimation | Electrical Engineering | Grid state estimation |
| AutoTSF | Time Series Forecasting | Statistical Modeling | Temporal pattern prediction |
| AutoTPPR | Transcription Prediction | Genomics | Gene expression response modeling |
| AutoEAP | Enhancer Activity Prediction | Genomics | Regulatory element function prediction |

**Sources:** [README.md:23-23](), [README.md:59-64]()

---

## Task Repository Structure

Each research task is implemented as a self-contained module in the `tasks/` directory, following a standardized structure that enables InternAgent's automated execution framework.

```mermaid
graph TB
    TasksRoot["tasks/"]
    
    AutoRYP["AutoRYP/<br/>(Suzuki Yield Prediction)"]
    AutoMD["AutoMD/<br/>(Molecular Dynamics)"]
    AutoPower["AutoPower/<br/>(Power Flow)"]
    AutoTSF["AutoTSF/<br/>(Time Series)"]
    AutoTPPR["AutoTPPR/<br/>(Transcription)"]
    AutoEAP["AutoEAP/<br/>(Enhancer Activity)"]
    AutoSenCls["AutoSenCls/<br/>(Sentiment)"]
    Auto2DCls["Auto2DCls/<br/>(2D Classification)"]
    Auto3DCls["Auto3DCls/<br/>(3D Classification)"]
    Auto2DSeg["Auto2DSeg/<br/>(Segmentation)"]
    AutoPCDet["AutoPCDet/<br/>(Point Cloud)"]
    AutoVLM["AutoVLM/<br/>(VLM Fine-tuning)"]
    
    TasksRoot --> AutoRYP
    TasksRoot --> AutoMD
    TasksRoot --> AutoPower
    TasksRoot --> AutoTSF
    TasksRoot --> AutoTPPR
    TasksRoot --> AutoEAP
    TasksRoot --> AutoSenCls
    TasksRoot --> Auto2DCls
    TasksRoot --> Auto3DCls
    TasksRoot --> Auto2DSeg
    TasksRoot --> AutoPCDet
    TasksRoot --> AutoVLM
    
    subgraph "Common Task Components"
        PromptJSON["prompt.json<br/>(Methodology Specification)"]
        ExperimentPy["experiment.py<br/>(Execution Entry Point)"]
        LauncherSh["launcher.sh<br/>(Shell Script Entry)"]
        DataProvider["data_provider/<br/>(Dataset Management)"]
        ExpModule["exp/<br/>(Training & Evaluation)"]
        UtilsModule["utils/<br/>(Metrics & Tools)"]
    end
    
    AutoTSF --> PromptJSON
    AutoTSF --> ExperimentPy
    AutoTSF --> LauncherSh
    AutoTSF --> DataProvider
    AutoTSF --> ExpModule
    AutoTSF --> UtilsModule
```

**Sources:** [README.md:181-182]()

---

## Standard Task Component Pattern

While each task addresses a different research problem, they share common architectural components that enable integration with InternAgent's automation pipeline.

```mermaid
graph TB
    subgraph "InternAgent Core"
        Pipeline["run_pipeline.sh"]
        SkipIdea["run_skip-idea.sh"]
        ConfigYAML["configs/config.yaml"]
    end
    
    subgraph "Task Module: tasks/{TaskName}/"
        PromptJSON["prompt.json<br/>(Research Methodology)"]
        
        subgraph "Entry Points"
            LauncherSh["launcher.sh"]
            ExperimentPy["experiment.py"]
        end
        
        subgraph "Data Management"
            DataFactory["data_provider/data_factory.py"]
            DataLoader["data_provider/data_loader.py"]
            DataInit["data_provider/__init__.py"]
        end
        
        subgraph "Model Implementation"
            Model["models/<br/>(Architecture Definitions)"]
        end
        
        subgraph "Experiment Orchestration"
            ExpMain["exp/exp_main.py<br/>(Exp_Main class)"]
        end
        
        subgraph "Utilities"
            Metrics["utils/metrics.py"]
            Tools["utils/tools.py"]
        end
        
        subgraph "Outputs"
            Results["results/<br/>(Predictions)"]
            Logs["logs/<br/>(Training Logs)"]
            Checkpoints["checkpoints/<br/>(Model Weights)"]
            FinalInfo["final_info.json<br/>(Aggregated Metrics)"]
        end
    end
    
    Pipeline --> ConfigYAML
    SkipIdea --> ConfigYAML
    ConfigYAML --> LauncherSh
    
    LauncherSh --> ExperimentPy
    ExperimentPy --> PromptJSON
    ExperimentPy --> ExpMain
    
    ExpMain --> DataFactory
    ExpMain --> Model
    ExpMain --> Metrics
    ExpMain --> Tools
    
    DataFactory --> DataLoader
    DataFactory --> DataInit
    
    ExpMain --> Results
    ExpMain --> Logs
    ExpMain --> Checkpoints
    ExperimentPy --> FinalInfo
```

**Sources:** [README.md:172-179]()

### Key Components

#### 1. `prompt.json` - Methodology Specification
The `prompt.json` file encapsulates the research idea and methodology in a structured format that InternAgent's Idea Innovation Agent can generate or modify. This separation of methodology from implementation enables autonomous idea evolution.

**Typical Structure:**
- Research hypothesis
- Methodological approach
- Key innovations (e.g., "Patching", "Channel-Independence")
- Expected improvements over baseline

#### 2. `experiment.py` - Execution Entry Point
The main orchestration script that:
- Parses command-line arguments
- Instantiates the `Exp_Main` class
- Executes training/validation/testing loops
- Aggregates results into `final_info.json`

#### 3. `data_provider/` - Dataset Management
A factory pattern implementation providing:
- `data_factory.py`: Routes to appropriate dataset class
- `data_loader.py`: Dataset-specific implementations (e.g., `Dataset_ETT_hour`, `Dataset_Custom`)
- `__init__.py`: Package interface

#### 4. `exp/exp_main.py` - Training Orchestration
Contains the `Exp_Main` class with methods:
- `_build_model()`: Model initialization
- `_get_data()`: DataLoader construction
- `train()`: Training loop with validation
- `test()`: Evaluation on test set
- `predict()`: Inference mode

#### 5. `utils/` - Shared Utilities
Common tools across tasks:
- `metrics.py`: Evaluation metrics (MAE, MSE, RMSE, etc.)
- `tools.py`: Training utilities (StandardScaler, EarlyStopping, learning rate adjustment)
- Task-specific utilities (e.g., `timefeatures.py` for AutoTSF)

**Sources:** [README.md:181-182]()

---

## Task Integration with InternAgent Pipeline

The following diagram illustrates how InternAgent's core agents interact with a research task throughout the closed-loop cycle.

```mermaid
graph TB
    subgraph "Phase 1: Idea Generation"
        Survey["Survey Agent"]
        IdeaInnovation["Idea Innovation Agent"]
        Literature["Literature & Code<br/>Repository"]
        
        Survey --> Literature
        Literature --> IdeaInnovation
        IdeaInnovation --> PromptJSON["Generate/Modify<br/>prompt.json"]
    end
    
    subgraph "Phase 2: Methodology Construction"
        Coding["Coding Agent"]
        BaselineCode["Baseline Code<br/>(tasks/{TaskName}/)"]
        
        PromptJSON --> Coding
        BaselineCode --> Coding
        Coding --> ModifyCode["Implement Methodology<br/>in experiment.py & models/"]
    end
    
    subgraph "Phase 3: Experimental Execution"
        AutoMLGen["AutoMLGen<br/>(Advanced Coding)"]
        
        ModifyCode --> LauncherSh["launcher.sh"]
        LauncherSh --> ExperimentPy["experiment.py"]
        ExperimentPy --> ExpMain["Exp_Main.train()"]
        ExpMain --> Testing["Exp_Main.test()"]
        
        Testing --> Debugging{Exceptions?}
        Debugging -->|Yes| AutoMLGen
        AutoMLGen --> ModifyCode
    end
    
    subgraph "Phase 4: Assessment"
        Assessment["Assessment Agent"]
        FinalInfo["final_info.json"]
        
        Testing --> FinalInfo
        FinalInfo --> Assessment
        
        Assessment --> Decision{Performance<br/>Satisfactory?}
        Decision -->|No - New Idea| IdeaInnovation
        Decision -->|No - Refine Method| PromptJSON
        Decision -->|No - Debug Code| AutoMLGen
        Decision -->|Yes| Complete["Research Complete"]
    end
```

**Sources:** [README.md:33-46](), [README.md:48-51]()

---

## Performance Metrics Across Tasks

InternAgent demonstrates consistent improvements over baselines across all 12 tasks. The following tables summarize maximum and average performance gains.

### Maximum Performance (Best Run per Task)

| Task | Metric | Baseline | Dolphin | InternAgent | Absolute Gain | Relative Gain |
|------|--------|----------|---------|-------------|---------------|---------------|
| AutoRYP | R² ↑ | 27.6 | 31.8 | **35.4** | +7.8 | +28.3% |
| AutoMD | Forces-MAE ↓ | 0.158 | 0.152 | **0.148** | -0.010 | -6.3% |
| AutoPower | RMSE ↓ | 0.00473 | 0.00455 | **0.00426** | -0.00047 | -9.9% |
| AutoTSF | MAE ↓ | 0.4382 | 0.4627 | **0.4331** | -0.0051 | -1.2% |
| AutoTPPR | MSE ↓ | 0.197 | 0.173 | **0.146** | -0.051 | -25.9% |
| AutoEAP | HK-PCC ↑ | 0.65 | 0.76 | **0.79** | +0.14 | +21.5% |
| AutoSenCls | Acc ↑ | 91.0 | 92.5 | **93.5** | +2.5 | +2.7% |
| Auto2DCls | Top-1 Acc ↑ | 81.2 | 82.0 | **83.3** | +2.1 | +2.6% |
| Auto3DCls | OA ↑ | 91.0 | 93.9 | **95.5** | +4.5 | +4.9% |
| Auto2DSeg | mIoU ↑ | 78.8 | - | **81.0** | +2.2 | +2.8% |
| AutoPCDet | mAP ↑ | 65.0 | - | **65.9** | +0.9 | +1.4% |
| AutoVLM | QA ↑ | 67.1 | - | **67.6** | +0.5 | +0.7% |

**Sources:** [README.md:79-94]()

### Average Performance (Mean Across Positive Runs)

| Task | Metric | Baseline | Dolphin | InternAgent | Absolute Gain | Relative Gain |
|------|--------|----------|---------|-------------|---------------|---------------|
| AutoRYP | R² ↑ | 27.6 | 31.3 | **33.5** | +5.9 | +21.4% |
| AutoMD | Forces-MAE ↓ | 0.158 | 0.155 | **0.152** | -0.006 | -3.8% |
| AutoPower | RMSE ↓ | 0.00473 | 0.00459 | **0.00447** | -0.00026 | -5.5% |
| AutoTSF | MAE ↓ | 0.4382 | - | **0.4346** | -0.0036 | -0.8% |
| AutoTPPR | MSE ↓ | 0.197 | 0.179 | **0.170** | -0.027 | -13.7% |
| AutoEAP | HK-PCC ↑ | 0.65 | 0.73 | **0.77** | +0.12 | +18.5% |
| AutoSenCls | Acc ↑ | 91.0 | 91.8 | **92.5** | +1.5 | +1.6% |
| Auto2DCls | Top-1 Acc ↑ | 81.2 | 81.8 | **82.2** | +1.0 | +1.2% |
| Auto3DCls | OA ↑ | 91.0 | 92.0 | **93.4** | +2.4 | +2.6% |
| Auto2DSeg | mIoU ↑ | 78.8 | - | **80.1** | +1.3 | +1.6% |
| AutoPCDet | mAP ↑ | 65.0 | - | **65.7** | +0.7 | +1.1% |
| AutoVLM | QA ↑ | 67.1 | - | **67.6** | +0.5 | +0.7% |

**Sources:** [README.md:96-111]()

### Performance Insights

1. **Scientific Tasks Show Larger Gains:** AutoRYP (+28.3%), AutoTPPR (-25.9%), and AutoEAP (+21.5%) demonstrate that InternAgent's domain knowledge integration is particularly effective for specialized scientific problems.

2. **Consistent AI Task Improvements:** All six AI tasks show positive gains, with Auto3DCls (+4.9%) leading, suggesting that InternAgent's methodology generation works well for geometric reasoning problems.

3. **Robustness Across Metrics:** Average performance remains close to maximum performance (e.g., AutoRYP: 33.5 vs 35.4), indicating consistent idea quality rather than lucky outliers.

**Sources:** [README.md:75-112]()

---

## Task-Specific Execution Patterns

### Entry Point Variations

Different tasks use different entry mechanisms based on their computational requirements and execution environments:

```mermaid
graph LR
    subgraph "Lightweight Tasks"
        LW_Entry["experiment.py<br/>(Direct Python)"]
        LW_Tasks["AutoTSF<br/>AutoSenCls<br/>Auto2DCls"]
    end
    
    subgraph "Compute-Intensive Tasks"
        CI_Entry["launcher.sh<br/>(Shell Script with SLURM)"]
        CI_Tasks["AutoPCDet<br/>Auto2DSeg<br/>AutoVLM"]
    end
    
    subgraph "Scientific Simulations"
        SS_Entry["Custom Simulators<br/>(Domain-Specific Tools)"]
        SS_Tasks["AutoMD<br/>AutoRYP<br/>AutoPower"]
    end
    
    InternAgent["InternAgent<br/>run_pipeline.sh"]
    
    InternAgent --> LW_Entry
    InternAgent --> CI_Entry
    InternAgent --> SS_Entry
    
    LW_Entry --> LW_Tasks
    CI_Entry --> CI_Tasks
    SS_Entry --> SS_Tasks
```

**Sources:** [README.md:181-182]()

### Dataset Requirements

Each task has unique data requirements and preprocessing pipelines:

| Task Category | Data Type | Typical Size | Special Requirements |
|--------------|-----------|--------------|---------------------|
| Time Series (AutoTSF) | Tabular CSV | 100K-1M rows | Temporal ordering, multi-variate |
| NLP (AutoSenCls) | Text | 10K-100K samples | Tokenization, vocabulary building |
| 2D Vision (Auto2DCls, Auto2DSeg) | Images | 10K-1M images | Augmentation, normalization |
| 3D Vision (Auto3DCls, AutoPCDet) | Point Clouds | 1K-100K scenes | Geometric transformations, sampling |
| Chemistry (AutoRYP, AutoMD) | Molecular Structures | 1K-100K molecules | SMILES/SDF parsing, feature extraction |
| Genomics (AutoTPPR, AutoEAP) | Sequences | 10K-1M sequences | One-hot encoding, motif extraction |
| Power Systems (AutoPower) | Grid Topology + Measurements | 1K-10K samples | Physical constraints, graph structure |
| Multimodal (AutoVLM) | Image-Text Pairs | 100K-10M pairs | Cross-modal alignment |

**Sources:** [README.md:181-182]()

---

## Extending InternAgent with New Tasks

To add a new research task to InternAgent, follow this standard template structure:

```
tasks/AutoNewTask/
├── prompt.json                 # Research methodology specification
├── experiment.py              # Main execution script
├── launcher.sh                # Optional: cluster job launcher
├── data_provider/
│   ├── __init__.py
│   ├── data_factory.py       # Dataset routing logic
│   └── data_loader.py        # Dataset implementations
├── models/
│   └── NewModel.py           # Model architecture
├── exp/
│   └── exp_main.py           # Exp_Main class with train/test methods
├── utils/
│   ├── metrics.py            # Task-specific metrics
│   └── tools.py              # Training utilities
├── results/                   # Generated during runtime
├── logs/                      # Generated during runtime
└── checkpoints/               # Generated during runtime
```

For detailed guidance on task extension, see [Adding New Research Tasks](#7.1).

**Sources:** [README.md:181-182]()

---

## Integration with Advanced Agents

Two specialized agents extend InternAgent's capabilities for complex task scenarios:

### FlowSearch: Deep Research Tasks
- **Purpose:** Handle tasks requiring extensive literature search, multi-step reasoning, and complex hypothesis validation
- **Benchmarks:** GAIA (76.96%), GPQA (87.37%), HLE (30.80%)
- **Use Cases:** Scientific tasks with unclear methodologies (AutoRYP, AutoMD, AutoEAP)

### AutoMLGen: ML Coding Tasks
- **Purpose:** Optimize code implementation, debug complex training loops, and fine-tune hyperparameters
- **Benchmarks:** MLE-Bench (36.44% medal rate, #1 ranking)
- **Use Cases:** Tasks with large codebases or intricate training pipelines (AutoVLM, AutoPCDet, Auto2DSeg)

**Sources:** [README.md:8-13](), [README.md:114-149]()

---

## Summary

InternAgent's 12 research tasks demonstrate the platform's versatility across AI and scientific domains. Each task follows a standardized structure enabling:

1. **Automated Idea Generation:** `prompt.json` specifications can be generated/modified by the Idea Innovation Agent
2. **Methodology Construction:** Coding Agent implements methodologies in `experiment.py` and `models/`
3. **Execution & Debugging:** AutoMLGen handles complex training and debugging scenarios
4. **Assessment & Iteration:** Assessment Agent evaluates `final_info.json` and triggers refinement

The consistent performance improvements (ranging from +0.7% to +28.3%) across diverse domains validate InternAgent's closed-loop automation approach. For a detailed implementation walkthrough, see the [AutoTSF case study](#5).

**Sources:** [README.md:23-23](), [README.md:57-112](), [README.md:181-182]()

---

