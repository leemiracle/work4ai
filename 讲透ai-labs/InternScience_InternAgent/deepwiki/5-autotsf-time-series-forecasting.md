<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · page 5 AutoTSF: Time Series Forecasting · fetched 2026-11-19 -->

# AutoTSF: Time Series Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [tasks/AutoTSF/prompt.json](tasks/AutoTSF/prompt.json)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the **AutoTSF** (Automated Time Series Forecasting) task implementation within InternAgent. AutoTSF demonstrates how InternAgent's closed-loop research system can be applied to time series forecasting problems, implementing a methodology based on Patching and Channel-Independence principles.

This page covers:
- High-level overview of the AutoTSF task and its role within InternAgent
- Task architecture and key components
- Entry points and execution workflow
- Performance benchmarks and results

For detailed information about specific components, see:
- Methodology details: [5.1 AutoTSF Methodology](#5.1)
- Model implementation: [5.2 Model Architecture](#5.2)
- Data handling: [5.3 Data Pipeline](#5.3)
- Running experiments: [5.4 Experiment Management](#5.4)
- Evaluation metrics: [5.6 Evaluation and Metrics](#5.6)

For general InternAgent system concepts, see [1 InternAgent Overview](#1) and [3 System Architecture](#3).

**Sources:** [README.md:23](), [README.md:64](), [tasks/AutoTSF/prompt.json:1-6]()

---

## Overview

AutoTSF is one of 12 research tasks supported by InternAgent, specifically focused on **multivariate time series forecasting**. The task addresses the challenge of predicting future values in temporal data by leveraging a novel methodology that treats time series as sequences of semantic patches rather than individual time points.

### Task Objectives

The AutoTSF task aims to:
1. **Forecast future time series values** given historical observations across multiple horizons (e.g., 96, 192, 336, 720 steps)
2. **Handle multivariate data** with multiple independent channels (features)
3. **Improve upon baseline models** through automated methodology exploration and experimental execution
4. **Demonstrate InternAgent's capability** to conduct end-to-end research from idea generation to validation

### Position in InternAgent Ecosystem

```mermaid
graph TB
    subgraph "InternAgent System"
        Core["InternAgent Core Platform"]
        Pipeline["run_pipeline.sh<br/>Full Research Pipeline"]
        SkipIdea["run_skip-idea.sh<br/>Direct Execution"]
    end
    
    subgraph "AutoTSF Task Domain"
        TaskEntry["tasks/AutoTSF/<br/>Task Root Directory"]
        PromptSpec["prompt.json<br/>Methodology Specification"]
        Launcher["launcher.sh<br/>Experiment Launcher"]
        ExperimentPy["experiment.py<br/>Main Orchestrator"]
    end
    
    subgraph "Execution Flow"
        ExpMain["exp/exp_main.py<br/>Exp_Main Class<br/>Training & Testing"]
        DataPipeline["data_provider/<br/>Dataset Loading"]
        ModelImpl["models/<br/>Decomposition-Linear Model"]
        Utils["utils/<br/>Metrics, Tools, Features"]
    end
    
    subgraph "Outputs"
        Results["results/<br/>Predictions & Plots"]
        Logs["logs/<br/>Training Logs"]
        Checkpoints["checkpoints/<br/>Model States"]
        FinalInfo["final_info.json<br/>Aggregated Metrics"]
    end
    
    Core --> Pipeline
    Core --> SkipIdea
    Pipeline --> TaskEntry
    SkipIdea --> TaskEntry
    
    TaskEntry --> PromptSpec
    TaskEntry --> Launcher
    Launcher --> ExperimentPy
    
    ExperimentPy --> ExpMain
    ExperimentPy --> PromptSpec
    ExpMain --> DataPipeline
    ExpMain --> ModelImpl
    ExpMain --> Utils
    
    ExpMain --> Results
    ExpMain --> Logs
    ExpMain --> Checkpoints
    ExperimentPy --> FinalInfo
    
    style TaskEntry fill:#f9f,stroke:#333,stroke-width:2px
    style ExperimentPy fill:#bbf,stroke:#333,stroke-width:2px
    style ExpMain fill:#bfb,stroke:#333,stroke-width:2px
```

**Diagram: AutoTSF Task Position and Entry Points**

This diagram shows how InternAgent orchestrates AutoTSF execution, starting from system-level entry points (`run_pipeline.sh`, `run_skip-idea.sh`) down to task-specific components. The `experiment.py` script serves as the main orchestrator, coordinating training via `Exp_Main`, data loading, model implementation, and output generation.

**Sources:** [README.md:146-178](), [tasks/AutoTSF/]()

---

## Task Architecture

### Core Components

AutoTSF consists of five primary subsystems:

| Component | Location | Responsibility |
|-----------|----------|----------------|
| **Methodology Specification** | `prompt.json` | Defines the research approach (Patching + Channel-Independence) |
| **Experiment Orchestration** | `experiment.py` | Multi-horizon evaluation loop, argument parsing, metrics aggregation |
| **Training Management** | `exp/exp_main.py` | Training/validation/testing loops, model lifecycle |
| **Data Pipeline** | `data_provider/` | Dataset loading, preprocessing, time feature extraction |
| **Model Implementation** | `models/` | Decomposition-Linear architecture with patching support |
| **Utilities** | `utils/` | Metrics, masking, time features, training tools |

**Sources:** [tasks/AutoTSF/]()

### Component Interaction Diagram

```mermaid
graph TB
    subgraph "Configuration Layer"
        CLIArgs["Command-Line Arguments<br/>--data, --seq_len, --pred_len, etc."]
        PromptJSON["prompt.json<br/>Patching methodology<br/>Channel-independence specification"]
    end
    
    subgraph "Orchestration Layer"
        ExperimentPy["experiment.py<br/>main() function<br/>Multi-horizon loop"]
        ArgParser["argparse.ArgumentParser<br/>Parse CLI arguments"]
    end
    
    subgraph "Experiment Execution"
        ExpMainClass["Exp_Main class<br/>_build_model()<br/>_get_data()<br/>train()<br/>test()"]
        ModelClass["Model class<br/>Decomposition-Linear<br/>series_decomp module<br/>Linear layers"]
    end
    
    subgraph "Data Processing"
        DataFactory["data_provider()<br/>Dataset routing"]
        DatasetClasses["Dataset_ETT_hour<br/>Dataset_ETT_minute<br/>Dataset_Custom<br/>Dataset_Pred"]
        StandardScaler["StandardScaler<br/>fit_transform()<br/>inverse_transform()"]
    end
    
    subgraph "Training Infrastructure"
        Optimizer["torch.optim.Adam"]
        Criterion["nn.MSELoss()"]
        LRScheduler["adjust_learning_rate()"]
        EarlyStopping["EarlyStopping class<br/>patience tracking"]
    end
    
    subgraph "Evaluation"
        MetricsFn["metrics.py<br/>metric()<br/>MAE, MSE, RMSE, MAPE, MSPE"]
        VisualFn["tools.py<br/>visual()<br/>Prediction plots"]
    end
    
    CLIArgs --> ArgParser
    PromptJSON -.->|"Methodology context"| ExperimentPy
    ArgParser --> ExperimentPy
    
    ExperimentPy --> ExpMainClass
    ExpMainClass --> ModelClass
    ExpMainClass --> DataFactory
    DataFactory --> DatasetClasses
    DatasetClasses --> StandardScaler
    
    ExpMainClass --> Optimizer
    ExpMainClass --> Criterion
    ExpMainClass --> LRScheduler
    ExpMainClass --> EarlyStopping
    
    ExpMainClass --> MetricsFn
    ExpMainClass --> VisualFn
    
    style ExperimentPy fill:#f9f,stroke:#333,stroke-width:2px
    style ExpMainClass fill:#bbf,stroke:#333,stroke-width:2px
    style ModelClass fill:#bfb,stroke:#333,stroke-width:2px
```

**Diagram: AutoTSF Component Interactions and Code Entities**

This diagram maps the natural language component descriptions to actual code entities (classes, functions, modules) in the AutoTSF implementation. Key entry points are highlighted to show how configuration flows through the system.

**Sources:** [tasks/AutoTSF/experiment.py](), [tasks/AutoTSF/exp/exp_main.py](), [tasks/AutoTSF/data_provider/data_factory.py](), [tasks/AutoTSF/utils/]()

---

## Methodology Specification

AutoTSF's research methodology is explicitly defined in `prompt.json`, which serves as the bridge between InternAgent's idea generation phase and the concrete implementation. This "methodology-first" design enables InternAgent to reason about and modify research approaches independently of code.

### Key Methodology Principles

The methodology specified in `prompt.json` is based on three core principles:

1. **Patching Transformation**: Convert time series from point-wise sequences to subseries-level patches, reducing token count from `L` to approximately `L/S` (where `S` is stride), lowering attention complexity from O(L²) to O((L/S)²).

2. **Channel-Independence**: Process each time series channel independently through shared Transformer weights, avoiding noise from cross-channel mixing while enabling weight sharing for generalization.

3. **Series Decomposition**: Split time series into seasonal and trend components before applying linear transformations for forecasting.

**Sources:** [tasks/AutoTSF/prompt.json:1-6]()

---

## Entry Points and Execution

### Launching AutoTSF

AutoTSF can be launched through three methods:

```mermaid
graph LR
    subgraph "InternAgent Entry Points"
        FullPipeline["./scripts/run_pipeline.sh<br/>Full research cycle:<br/>Idea → Methodology → Execution"]
        SkipIdea["./scripts/run_skip-idea.sh<br/>Direct execution with<br/>predefined methodology"]
    end
    
    subgraph "Task-Specific Entry"
        LauncherSh["tasks/AutoTSF/launcher.sh<br/>Direct task execution<br/>with custom parameters"]
    end
    
    subgraph "AutoTSF Execution"
        ExperimentScript["python experiment.py<br/>--data ETTh1<br/>--seq_len 336<br/>--pred_len 96<br/>..."]
    end
    
    FullPipeline --> ExperimentScript
    SkipIdea --> ExperimentScript
    LauncherSh --> ExperimentScript
    
    style ExperimentScript fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram: AutoTSF Entry Points**

**Sources:** [README.md:172-178](), [tasks/AutoTSF/launcher.sh](), [tasks/AutoTSF/experiment.py]()

### Execution Workflow

The typical execution workflow follows this sequence:

1. **Configuration**: Parse command-line arguments and load methodology specification
2. **Multi-Horizon Loop**: Iterate over prediction horizons (96, 192, 336, 720)
3. **Data Preparation**: Load dataset, apply preprocessing, create train/validation/test splits
4. **Model Training**: Initialize model, train with early stopping, save checkpoints
5. **Evaluation**: Test on held-out data, compute metrics, generate visualizations
6. **Result Aggregation**: Save `final_info.json` with averaged metrics across horizons

**Sources:** [tasks/AutoTSF/experiment.py](), [tasks/AutoTSF/exp/exp_main.py]()

---

## Performance and Benchmarks

### AutoTSF Results on InternAgent

InternAgent's automated research process achieved significant improvements over baseline methods on time series forecasting tasks:

| Metric Type | Baseline | Dolphin | InternAgent (Max) | InternAgent (Avg) |
|-------------|----------|---------|-------------------|-------------------|
| MAE (↓) | 0.4382 | 0.4627 | **0.4331** | **0.4346** |

**Performance Improvements:**
- **Maximum Performance**: 1.16% improvement (0.4382 → 0.4331 MAE)
- **Average Performance**: 0.82% improvement over baseline
- **Consistency**: InternAgent outperformed competing automated research systems

### Evaluation Metrics

AutoTSF reports seven standard time series forecasting metrics:

| Metric | Formula | Description |
|--------|---------|-------------|
| **MAE** | `mean(abs(y_true - y_pred))` | Mean Absolute Error |
| **MSE** | `mean((y_true - y_pred)²)` | Mean Squared Error |
| **RMSE** | `sqrt(MSE)` | Root Mean Squared Error |
| **MAPE** | `mean(abs((y_true - y_pred) / y_true))` | Mean Absolute Percentage Error |
| **MSPE** | `mean(((y_true - y_pred) / y_true)²)` | Mean Squared Percentage Error |
| **RSE** | `sqrt(sum((y_true - y_pred)²) / sum((y_true - mean(y_true))²))` | Root Squared Error |
| **CORR** | Pearson correlation | Correlation coefficient |

**Sources:** [README.md:86](), [README.md:103](), [tasks/AutoTSF/utils/metrics.py]()

---

## Dataset Support

AutoTSF supports multiple time series datasets commonly used in forecasting research:

| Dataset Type | Class Name | Description |
|--------------|------------|-------------|
| **ETT Hourly** | `Dataset_ETT_hour` | Electricity Transformer Temperature (hourly) |
| **ETT Minute** | `Dataset_ETT_minute` | Electricity Transformer Temperature (15-min intervals) |
| **Custom** | `Dataset_Custom` | Generic CSV format for arbitrary time series |
| **Prediction** | `Dataset_Pred` | Inference-only mode without ground truth |

All datasets support:
- Configurable look-back window (`seq_len`)
- Variable prediction horizon (`pred_len`)
- Train/validation/test splits
- StandardScaler normalization
- Time feature extraction (hour, day, week, month)

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py](), [tasks/AutoTSF/data_provider/data_factory.py]()

---

## Output Artifacts

AutoTSF generates multiple output artifacts for analysis and reproducibility:

```mermaid
graph TB
    subgraph "Execution"
        ExpMain["Exp_Main.train()<br/>Exp_Main.test()"]
    end
    
    subgraph "Output Artifacts"
        Checkpoints["checkpoints/<br/>checkpoint.pth<br/>Model state_dict<br/>Optimizer state"]
        Logs["logs/<br/>Training logs<br/>Loss curves<br/>Validation metrics"]
        Predictions["results/<br/>real_prediction.npy<br/>Ground truth values"]
        Plots["results/<br/>Prediction plots<br/>PNG visualizations"]
        FinalJSON["final_info.json<br/>Aggregated metrics<br/>Averaged over horizons"]
    end
    
    ExpMain --> Checkpoints
    ExpMain --> Logs
    ExpMain --> Predictions
    ExpMain --> Plots
    ExpMain --> FinalJSON
    
    style FinalJSON fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram: AutoTSF Output Artifacts**

### Output File Structure

```
tasks/AutoTSF/
├── checkpoints/           # Model checkpoints
│   └── checkpoint.pth
├── results/              # Predictions and visualizations
│   ├── real_prediction.npy
│   └── *.png
├── logs/                 # Training logs
└── final_info.json       # Aggregated metrics
```

**Sources:** [tasks/AutoTSF/exp/exp_main.py](), [tasks/AutoTSF/experiment.py]()

---

## Integration with InternAgent

AutoTSF demonstrates how InternAgent's three-phase closed-loop system operates:

### Phase 1: Self-Evolving Idea Generation
InternAgent can generate and refine ideas for time series forecasting by:
- Surveying literature on Transformer-based forecasting methods
- Identifying limitations (point-wise attention ineffectiveness, high complexity)
- Proposing innovations (patching, channel-independence)
- Incorporating human feedback for refinement

### Phase 2: Idea-to-Methodology Construction
The system transforms abstract ideas into concrete methodologies:
- Generates the methodology specification in `prompt.json`
- Defines architectural choices (decomposition, linear layers)
- Specifies hyperparameters (patch length, stride, hidden dimensions)

### Phase 3: Evolutionary Experimental Execution
InternAgent automates the experimental workflow:
- Implements the model in `models/` based on methodology specification
- Executes training with early stopping and learning rate scheduling
- Debugs exceptions and adapts experimental plans
- Evaluates performance and decides whether to refine ideas, methodology, or experiments

**Sources:** [README.md:33-46](), [tasks/AutoTSF/prompt.json](), [tasks/AutoTSF/experiment.py]()

---

## Next Steps

For detailed information about AutoTSF components, proceed to:

- **[5.1 AutoTSF Methodology](#5.1)**: Deep dive into Patching and Channel-Independence principles
- **[5.2 Model Architecture](#5.2)**: Technical details of the Decomposition-Linear implementation
- **[5.3 Data Pipeline](#5.3)**: Dataset loading, preprocessing, and feature engineering
- **[5.4 Experiment Management](#5.4)**: Running and configuring experiments
- **[5.5 Training Utilities](#5.5)**: Learning rate adjustment, early stopping, scaling
- **[5.6 Evaluation and Metrics](#5.6)**: Metric definitions and result interpretation
- **[5.7 Advanced Components](#5.7)**: Attention masking and time feature engineering

**Sources:** [README.md:1-211](), [tasks/AutoTSF/]()

---

