<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/open-unlearning · page 3 Core Components · fetched 2026-11-28 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [docs/components.md](docs/components.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/links.md](docs/links.md)
- [setup.py](setup.py)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



The open-unlearning framework is built around a modular, registry-based architecture that enables easy extension and composition of components. This page documents the main system components and their interactions, focusing on the technical implementation details and code structure.

For specific configuration details, see [Configuration System](#3.1). For implementation guides on adding new components, see the contributing documentation.

## Registry-Based Architecture

The framework uses a centralized registry system to manage components dynamically. Four primary registries coordinate the loading and instantiation of different component types:

```mermaid
graph TD
    subgraph "Core Registries"
        TR["TRAINER_REGISTRY<br/>Dict[str, Any]"]
        DR["DATASET_REGISTRY<br/>Dict[str, Any]"]
        MR["MODEL_REGISTRY<br/>Dict[str, Any]"]
        METR["METRICS_REGISTRY<br/>Dict[str, Any]"]
    end
    
    subgraph "Registration Functions"
        RTF["_register_trainer()"]
        RDF["_register_data()"]
        RMF["_register_model()"]
        RMEF["_register_metric()"]
    end
    
    subgraph "Component Classes"
        TC["GradAscent<br/>NPO<br/>DPO<br/>RMU<br/>..."]
        DC["QADataset<br/>PretrainingDataset<br/>..."]
        MC["AutoModelForCausalLM<br/>ProbedLlamaForCausalLM<br/>..."]
        MEC["TOFUEvaluator<br/>MUSEEvaluator<br/>..."]
    end
    
    RTF --> TR
    RDF --> DR
    RMF --> MR
    RMEF --> METR
    
    TC --> RTF
    DC --> RDF
    MC --> RMF
    MEC --> RMEF
```

**Component Registration System**

Sources: [src/trainer/__init__.py:24-29](), [src/trainer/__init__.py:87-101](), [docs/components.md:46-55]()

Each component type follows a consistent registration pattern where classes are registered with their class name as the key. The `load_trainer()` function at [src/trainer/__init__.py:48-83]() demonstrates this pattern for trainers, using `TRAINER_REGISTRY.get(trainer_handler_name)` to dynamically load the appropriate class.

## Component Loading and Instantiation

The framework implements a unified component loading system that integrates with Hydra configuration management:

```mermaid
flowchart TD
    subgraph "Configuration Layer"
        HC["Hydra Config System"]
        TC["Trainer Configs<br/>configs/trainer/"]
        MC["Model Configs<br/>configs/model/"]
        DC["Data Configs<br/>configs/data/"]
        EC["Eval Configs<br/>configs/eval/"]
    end
    
    subgraph "Loading Functions"
        LT["load_trainer()"]
        LM["load_model()"]
        LD["load_data()"]
        LE["load_evaluators()"]
    end
    
    subgraph "Registry Lookup"
        TR["TRAINER_REGISTRY"]
        MR["MODEL_REGISTRY"]
        DR["DATASET_REGISTRY"]
        METR["METRICS_REGISTRY"]
    end
    
    subgraph "Instantiated Components"
        TI["Trainer Instance"]
        MI["Model Instance"]
        DI["Dataset Instance"]
        EI["Evaluator Instance"]
    end
    
    HC --> TC
    HC --> MC
    HC --> DC
    HC --> EC
    
    TC --> LT
    MC --> LM
    DC --> LD
    EC --> LE
    
    LT --> TR
    LM --> MR
    LD --> DR
    LE --> METR
    
    TR --> TI
    MR --> MI
    DR --> DI
    METR --> EI
```

**Component Loading Pipeline**

Sources: [src/trainer/__init__.py:48-83](), [docs/components.md:1-8]()

The loading process follows three steps: 1) Configuration specification via Hydra, 2) Registry lookup using the `handler` field, and 3) Component instantiation with provided arguments. The `load_trainer()` function exemplifies this pattern, extracting `trainer_args` and `method_args` from configuration before instantiating the appropriate trainer class.

## Trainer Architecture Hierarchy

The unlearning methods implement a hierarchical trainer architecture built on HuggingFace's `Trainer` class:

| Base Class | Derived Classes | Purpose |
|------------|----------------|---------|
| `Trainer` | `FinetuneTrainer` | Standard HuggingFace training |
| `UnlearnTrainer` | `GradAscent`, `DPO`, `CEU`, `PDU` | Base unlearning functionality |
| `GradDiff` | `NPO`, `SimNPO`, `RMU`, `WGA`, `UNDIAL` | Gradient-based unlearning methods |

**Trainer Class Hierarchy and Loss Functions**

```mermaid
classDiagram
    class Trainer {
        +train()
        +compute_loss()
    }
    
    class FinetuneTrainer {
        +compute_loss()
    }
    
    class UnlearnTrainer {
        +compute_loss()
        +evaluators
        +template_args
    }
    
    class GradDiff {
        +compute_loss()
        +gamma: float
        +alpha: float
        +retain_loss_type: str
    }
    
    class GradAscent {
        +compute_loss()
    }
    
    class NPO {
        +compute_loss()
        +beta: float
    }
    
    class DPO {
        +compute_loss()
        +beta: float
        +ref_model
    }
    
    Trainer <|-- FinetuneTrainer
    Trainer <|-- UnlearnTrainer
    UnlearnTrainer <|-- GradDiff
    UnlearnTrainer <|-- GradAscent
    UnlearnTrainer <|-- DPO
    GradDiff <|-- NPO
```

Sources: [src/trainer/__init__.py:6-17](), [src/trainer/__init__.py:91-101](), [trainer/utils.py:48-68]()

The `compute_loss()` method is the primary extension point where each trainer implements its specific unlearning algorithm. Loss computation utilities in [src/trainer/utils.py:48-136]() provide common functions like `compute_dpo_loss()`, `compute_undial_loss()`, and `compute_wga_loss()`.

## Data Processing Pipeline

The data pipeline handles multiple dataset formats and provides flexible preprocessing through registered dataset handlers:

```mermaid
graph LR
    subgraph "Data Sources"
        HF["HuggingFace Hub"]
        LOCAL["Local Files"]
    end
    
    subgraph "Dataset Handlers"
        QA["QADataset"]
        PT["PretrainingDataset"] 
        CUSTOM["Custom Handlers"]
    end
    
    subgraph "Data Splits"
        FORGET["Forget Data"]
        RETAIN["Retain Data"]
        HOLDOUT["Holdout Data"]
    end
    
    subgraph "Collators"
        SUP["DataCollatorForSupervisedDataset"]
        OTHER["Other Collators"]
    end
    
    subgraph "Training Pipeline"
        BATCH["Batched Data"]
    end
    
    HF --> QA
    LOCAL --> QA
    HF --> PT
    
    QA --> FORGET
    QA --> RETAIN
    PT --> FORGET
    PT --> RETAIN
    
    FORGET --> SUP
    RETAIN --> SUP
    HOLDOUT --> SUP
    
    SUP --> BATCH
    OTHER --> BATCH
```

**Data Processing Architecture**

Sources: [docs/components.md:83-95](), [docs/components.md:108-131]()

Dataset handlers extend `torch.utils.data.Dataset` and are registered in `DATASET_REGISTRY`. The configuration system in [configs/data/datasets/]() specifies dataset instances with their respective handlers and parameters.

## Evaluation System Integration

The evaluation system coordinates multiple benchmarks and metrics through a unified interface:

| Component | Registry Key | Configuration Path | Purpose |
|-----------|--------------|-------------------|---------|
| `TOFUEvaluator` | `METRICS_REGISTRY["tofu"]` | `configs/eval/tofu.yaml` | TOFU benchmark evaluation |
| `MUSEEvaluator` | `METRICS_REGISTRY["muse"]` | `configs/eval/muse.yaml` | MUSE benchmark evaluation |
| `LMEvalEvaluator` | `METRICS_REGISTRY["lm_eval"]` | `configs/eval/lm_eval.yaml` | External benchmark integration |

The evaluation pipeline supports both individual metrics and benchmark suites that aggregate multiple evaluation criteria.

Sources: [docs/components.md:134-141](), [README.md:85-86]()

## Extension Mechanisms

The framework provides multiple extension points for adding new components:

1. **Handler Implementation**: Create new classes extending base interfaces
2. **Registry Registration**: Add classes to appropriate registries using registration functions
3. **Configuration**: Define Hydra configs specifying handlers and parameters
4. **Integration**: Use standard loading functions to instantiate components

This three-step process (implement, register, configure) enables seamless integration of new unlearning methods, datasets, evaluation metrics, and model architectures without modifying core framework code.

Sources: [docs/components.md:5-8](), [docs/contributing.md:54-68]()

---

