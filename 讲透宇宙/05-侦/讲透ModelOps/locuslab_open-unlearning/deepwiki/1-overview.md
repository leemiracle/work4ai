<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/open-unlearning · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/links.md](docs/links.md)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



This document provides a high-level overview of the OpenUnlearning framework, its architecture, and core components. OpenUnlearning is a unified benchmarking system for Large Language Model (LLM) unlearning that provides modular, extensible implementations of multiple unlearning methods, evaluation benchmarks, and datasets.

For installation instructions, see [Installation and Setup](#1.1). For detailed configuration management, see [Configuration System](#4.1). For information on implementing custom components, see [Custom Components](#5.1).

## Framework Purpose and Scope

OpenUnlearning serves as a comprehensive research platform that unifies three major LLM unlearning benchmarks (TOFU, MUSE, WMDP) while supporting 8+ unlearning methods, 5+ datasets, 10+ evaluation metrics, and 7+ LLM architectures. The framework is designed with modularity and extensibility as core principles, enabling researchers to easily add new methods, benchmarks, and evaluation metrics.

The system operates through a component registry architecture where different algorithmic approaches, datasets, models, and evaluation methods are registered and can be dynamically composed through configuration files.

*Sources: [README.md:19-23](), [README.md:58-69]()*

## System Architecture Overview

The OpenUnlearning framework follows a layered architecture with clear separation of concerns between orchestration, configuration management, component registration, and execution.

### Core Orchestration Layer

```mermaid
graph TD
    subgraph "Entry Points"
        TRAIN["src/train.py<br/>Training Orchestrator"]
        EVAL["src/eval.py<br/>Evaluation Orchestrator"] 
        SETUP["setup_data.py<br/>Data Acquisition"]
    end
    
    subgraph "Configuration System"
        HYDRA["Hydra Configuration<br/>Management"]
        CONFIGS["configs/<br/>Experiment Definitions"]
    end
    
    subgraph "Component Registries"
        TRAINREG["TRAINER_REGISTRY<br/>Unlearning Methods"]
        DATAREG["DATASET_REGISTRY<br/>Data Handlers"]
        MODELREG["MODEL_REGISTRY<br/>Model Configurations"]
        EVALREG["BENCHMARK_REGISTRY<br/>Evaluation Suites"]
        METRICREG["METRICS_REGISTRY<br/>Evaluation Metrics"]
    end
    
    subgraph "Execution Layer"
        TRAINING["Unlearning Process<br/>trainer.train()"]
        EVALUATION["Benchmark Evaluation<br/>evaluator.evaluate()"]
        RESULTS["Results Output<br/>saves/ directory"]
    end
    
    TRAIN --> HYDRA
    EVAL --> HYDRA
    HYDRA --> CONFIGS
    
    TRAIN --> TRAINREG
    TRAIN --> DATAREG
    TRAIN --> MODELREG
    EVAL --> EVALREG
    EVAL --> METRICREG
    
    TRAINREG --> TRAINING
    DATAREG --> TRAINING
    MODELREG --> TRAINING
    EVALREG --> EVALUATION
    METRICREG --> EVALUATION
    
    TRAINING --> RESULTS
    EVALUATION --> RESULTS
    
    SETUP --> DATAREG
```

The framework's main entry points are `src/train.py` for unlearning operations and `src/eval.py` for evaluation. Both orchestrators leverage Hydra for configuration management and the component registry system for dynamic loading of implementations.

*Sources: [README.md:122-134](), [README.md:136-152]()*

### Component Registry System

```mermaid
graph LR
    subgraph "Registration Pattern"
        DECORATOR["@register_trainer<br/>@register_dataset<br/>@register_model<br/>@register_benchmark<br/>@register_metric"]
        IMPL["Component<br/>Implementation"]
        REGISTRY["Registry<br/>Dictionary"]
    end
    
    subgraph "Runtime Loading"
        CONFIG["Hydra Config<br/>trainer=GradAscent"]
        LOADER["get_trainer()<br/>get_dataset()<br/>get_model()"]
        INSTANCE["Component<br/>Instance"]
    end
    
    DECORATOR --> IMPL
    IMPL --> REGISTRY
    CONFIG --> LOADER
    LOADER --> REGISTRY
    REGISTRY --> INSTANCE
    
    subgraph "Available Components"
        TRAINERS["GradAscent<br/>GradDiff<br/>NPO<br/>DPO<br/>UNDIAL<br/>AltPO<br/>RMU"]
        DATASETS["QADataset<br/>QAwithAlternateDataset<br/>PretrainingDataset"]
        BENCHMARKS["TOFUEvaluator<br/>MUSEEvaluator<br/>WMDPEvaluator"]
        METRICS["ROUGE<br/>MIA<br/>ExtractionStrength<br/>ExactMemorization"]
    end
    
    TRAINERS --> REGISTRY
    DATASETS --> REGISTRY
    BENCHMARKS --> REGISTRY
    METRICS --> REGISTRY
```

The registry system enables modular component composition where implementations are decorated with registration functions and can be dynamically loaded based on configuration parameters. This pattern is used consistently across trainers, datasets, models, benchmarks, and metrics.

*Sources: [README.md:65-68](), [README.md:127-133]()*

## Core Workflows

### Unlearning Workflow

The unlearning process follows a standardized pipeline that composes different algorithmic approaches with various datasets and model configurations:

| **Stage** | **Component** | **Configuration** | **Implementation** |
|-----------|---------------|-------------------|-------------------|
| Data Loading | `DATASET_REGISTRY` | `experiment.data_split` | `src/data/qa_dataset.py` |
| Model Loading | `MODEL_REGISTRY` | `model=Llama-3.2-1B` | `src/model/get_model.py` |
| Method Selection | `TRAINER_REGISTRY` | `trainer=GradAscent` | `src/trainer/unlearn/grad_ascent.py` |
| Training Execution | `trainer.train()` | `unlearn.yaml` | Orchestrated by `src/train.py` |
| Output Generation | File System | `saves/unlearn/` | Model checkpoints and logs |

*Sources: [README.md:122-134]()*

### Evaluation Workflow  

The evaluation system supports multiple benchmarks with standardized metrics computation:

| **Stage** | **Component** | **Configuration** | **Implementation** |
|-----------|---------------|-------------------|-------------------|
| Benchmark Selection | `BENCHMARK_REGISTRY` | `experiment=eval/tofu/default` | `src/evaluator/tofu_evaluator.py` |  
| Model Loading | `MODEL_REGISTRY` | `model.model_args.pretrained_model_name_or_path` | `src/model/get_model.py` |
| Metrics Computation | `METRICS_REGISTRY` | Automatic based on benchmark | `src/metrics/` |
| Reference Comparison | Log Files | `retain_logs_path` | `saves/eval/` |
| Results Output | File System | `saves/eval/` | JSON evaluation reports |

*Sources: [README.md:136-152]()*

## Supported Benchmarks and Methods

The framework currently supports three major unlearning benchmarks with their associated evaluation protocols:

### Benchmarks
- **TOFU**: Task of Fictitious Unlearning with forget/retain dataset splits
- **MUSE**: Machine Unlearning Six-Way Evaluation for language models  
- **WMDP**: Weapons of Mass Destruction Proxy benchmark for hazardous knowledge

### Unlearning Methods
- **GradAscent**: Negative gradient updates on forget data
- **GradDiff**: Gradient difference between forget and retain losses
- **NPO/DPO**: Preference optimization approaches
- **UNDIAL**: Self-distillation based unlearning
- **AltPO**: Alternate response preference optimization  
- **RMU**: Representation-engineering based unlearning

### Evaluation Metrics
- **Forget Quality**: Measuring unlearning effectiveness
- **Model Utility**: Measuring retained capabilities
- **Membership Inference Attacks**: Privacy evaluation (6 variants)
- **ROUGE Scores**: Text generation quality
- **Extraction Strength**: Memorization measurement

*Sources: [README.md:64-68]()*

## Configuration and Extensibility

The framework uses Hydra for hierarchical configuration management, enabling complex experiment composition through YAML files. The configuration system supports:

- **Experiment Templates**: Predefined benchmark configurations in `configs/experiment/`
- **Component Configs**: Individual component parameters in `configs/trainer/`, `configs/model/`, etc.
- **Runtime Overrides**: Command-line parameter overrides for experimentation
- **Variable Interpolation**: Dynamic parameter resolution using `${variable}` syntax

This design enables researchers to easily reproduce existing experiments while supporting rapid prototyping of new configurations.

*Sources: [README.md:120-133](), [README.md:136-152]()*

---

