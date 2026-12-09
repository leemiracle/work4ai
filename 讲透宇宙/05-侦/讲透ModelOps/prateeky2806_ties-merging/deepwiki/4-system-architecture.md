<!-- source: DeepWiki mcp.deepwiki.com · repo prateeky2806/ties-merging · page 4 System Architecture · fetched 2026-11-28 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the TIES-Merging system architecture, focusing on the three core subsystems and their interactions. The TIES-Merging framework consists of three main components: the Training System, Model Merging System, and Evaluation System, which work together to enable multi-task model merging using the TIES algorithm.

For detailed information about individual subsystems, see [Training System](#4.1), [Model Merging System](#4.2), and [Evaluation System](#4.3). For data pipeline specifics, see [Data Pipeline](#5). For configuration details, see [Configuration Reference](#6).

## System Overview

The TIES-Merging architecture follows a three-tier design where each major system operates independently but shares common infrastructure components for configuration, data management, and model state handling.

### Core System Components

| System | Entry Point | Primary Function | Key Dependencies |
|--------|------------|------------------|------------------|
| Training System | `src/training.py` | Fine-tune models on individual tasks | `src/model/`, `src/data/` |
| Model Merging System | `src/ties_merging.py` | Merge multiple task-specific models | `utils/merge_utils.py` |
| Evaluation System | `src/inference.py` | Evaluate merged and individual models | `src/eval/` |

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigT5["configs/t5_base.json"]
        ConfigIA3["configs/ia3_base.json"]
        ConfigLarge["configs/t5_large.json"]
    end
    
    subgraph "Training System"
        TrainingPy["src/training.py"]
        ModelConfig["src/model/ModelConfig.py"]
        Checkpointer["src/model/Checkpointer.py"]
    end
    
    subgraph "Data Management"
        DataReaders["src/data/dataset_readers.py"]
        Batcher["src/data/Batcher.py"]
        PytorchDataset["src/data/PytorchDataset.py"]
    end
    
    subgraph "Model Merging System"
        TiesMerging["src/ties_merging.py"]
        MergeUtils["utils/merge_utils.py"]
        TiesMinimal["src/ties_minimal.ipynb"]
    end
    
    subgraph "Evaluation System"
        InferencePy["src/inference.py"]
        Evaluator["src/eval/Evaluator.py"]
        Scorer["src/eval/Scorer.py"]
    end
    
    subgraph "Storage"
        Checkpoints["Finetuned Checkpoints"]
        MergedModels["Merged Models"]
    end
    
    ConfigT5 --> TrainingPy
    ConfigIA3 --> TiesMerging
    ConfigLarge --> InferencePy
    
    TrainingPy --> ModelConfig
    TrainingPy --> Checkpointer
    TrainingPy --> Checkpoints
    
    DataReaders --> Batcher
    Batcher --> PytorchDataset
    PytorchDataset --> TrainingPy
    PytorchDataset --> InferencePy
    
    Checkpoints --> TiesMerging
    TiesMerging --> MergeUtils
    TiesMerging --> MergedModels
    
    MergedModels --> InferencePy
    InferencePy --> Evaluator
    Evaluator --> Scorer
```

Sources: [README.md:1-131](), [src/training.py](), [src/ties_merging.py](), [src/inference.py]()

## System Interactions and Data Flow

The three main systems interact through a shared model checkpoint format and common configuration schema. The typical workflow involves sequential execution of systems, though each can operate independently.

### Workflow Data Flow

```mermaid
graph LR
    subgraph "Input Data"
        RawData["Dataset Mixtures"]
        PretrainedModel["Base Model<br/>(T5/IA3)"]
    end
    
    subgraph "Training System Flow"
        TrainingLoop["training.py main()"]
        ModelConfigClass["ModelConfig.from_params()"]
        CheckpointerSave["Checkpointer.save()"]
        TaskCheckpoints["Task-Specific<br/>Checkpoints"]
    end
    
    subgraph "Merging System Flow"
        MergingMain["ties_merging.py main()"]
        LoadCheckpoints["load_checkpoints()"]
        TiesAlgorithm["TIES Algorithm<br/>Implementation"]
        MergedCheckpoint["Merged Model<br/>Checkpoint"]
    end
    
    subgraph "Evaluation System Flow"
        InferenceMain["inference.py main()"]
        EvaluatorRun["Evaluator.run()"]
        ScorerCompute["Scorer.compute_metrics()"]
        Results["Evaluation Results"]
    end
    
    RawData --> TrainingLoop
    PretrainedModel --> TrainingLoop
    TrainingLoop --> ModelConfigClass
    ModelConfigClass --> CheckpointerSave
    CheckpointerSave --> TaskCheckpoints
    
    TaskCheckpoints --> MergingMain
    PretrainedModel --> LoadCheckpoints
    MergingMain --> LoadCheckpoints
    LoadCheckpoints --> TiesAlgorithm
    TiesAlgorithm --> MergedCheckpoint
    
    MergedCheckpoint --> InferenceMain
    TaskCheckpoints --> InferenceMain
    InferenceMain --> EvaluatorRun
    EvaluatorRun --> ScorerCompute
    ScorerCompute --> Results
```

Sources: [src/training.py](), [src/ties_merging.py](), [src/inference.py](), [utils/merge_utils.py]()

## Key Architectural Patterns

### Shared Infrastructure Components

The systems share several key infrastructure components that provide consistency across the framework:

| Component | Location | Purpose | Used By |
|-----------|----------|---------|---------|
| `ModelConfig` | `src/model/ModelConfig.py` | Model parameter management | All systems |
| `Checkpointer` | `src/model/Checkpointer.py` | State persistence | Training, Merging |
| Dataset Readers | `src/data/dataset_readers.py` | Data format abstraction | Training, Evaluation |
| Configuration System | `configs/*.json` | Runtime parameter management | All systems |

### Command-Line Interface Pattern

Each main system follows a consistent CLI pattern using configuration files and keyword argument overrides:

```bash
# Training System
python src/training.py -c configs/t5_base.json -k train_batch_size=8

# Merging System  
python src/ties_merging.py -c configs/t5_large.json -i t5_mixture -m t5_mixture -f basic_mean

# Evaluation System
python src/inference.py -c configs/ia3_base.json --multiple_prompts -i dataset_name
```

### Configuration Hierarchy

The configuration system supports a three-level hierarchy:
1. **Base Configuration**: JSON files in `configs/` directory
2. **CLI Overrides**: `--kwargs` parameter for runtime modifications  
3. **System Defaults**: Hardcoded fallbacks in each system

### Model State Management

All systems use a consistent model state format through the `Checkpointer` class, enabling seamless transitions between training, merging, and evaluation phases. The state includes:

- Model parameters and architecture configuration
- Optimizer state (training only)
- Training metadata and hyperparameters
- Task-specific information for merging operations

Sources: [README.md:27-116](), [src/model/ModelConfig.py](), [src/model/Checkpointer.py](), [configs/]()

## System Dependencies

The three main systems have minimal direct coupling but share common dependencies:

### Inter-System Dependencies
- **Training → Merging**: Checkpoint files produced by training are consumed by merging
- **Merging → Evaluation**: Merged models are evaluated using the evaluation system
- **Training → Evaluation**: Individual task models can be directly evaluated

### Shared Dependencies
- **Configuration System**: All systems use JSON configuration files with consistent schema
- **Data Pipeline**: Training and evaluation share dataset readers and preprocessing
- **Model Management**: Common model loading, saving, and state management utilities

This loose coupling enables independent development and testing of each system while maintaining integration capabilities for end-to-end workflows.

Sources: [README.md:1-131](), [src/training.py](), [src/ties_merging.py](), [src/inference.py]()

---

