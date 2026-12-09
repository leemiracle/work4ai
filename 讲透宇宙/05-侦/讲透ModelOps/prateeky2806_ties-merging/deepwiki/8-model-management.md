<!-- source: DeepWiki mcp.deepwiki.com · repo prateeky2806/ties-merging · page 8 Model Management · fetched 2026-11-28 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/Checkpointer.py](src/model/Checkpointer.py)
- [src/model/ModelConfig.py](src/model/ModelConfig.py)

</details>



This document covers the model configuration, checkpointing, and state management systems used throughout the TIES-Merging framework. These systems handle model initialization, parameter tracking, checkpoint persistence, and training state management across training and evaluation phases.

For information about the overall training pipeline, see [Training System](#4.1). For details about model merging operations, see [Model Merging System](#4.2).

## Overview

The model management system consists of two primary components that work together to handle model lifecycle operations:

- **ModelConfig**: Centralized configuration management for model parameters, PEFT settings, and merging configurations
- **Checkpointer**: Handles model state persistence, metrics tracking, and checkpoint management during training

## Model Management Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        MC["ModelConfig<br/>src/model/ModelConfig.py"]
        BC["Base Config<br/>src/utils/Config.py"]
        CF["Config Files<br/>configs/*.json"]
    end
    
    subgraph "State Management Layer"
        CP["Checkpointer<br/>src/model/Checkpointer.py"]
        MT["Metrics Tracking<br/>runningSum_ofMetrics"]
        BT["Best Model Tracking<br/>current_bestScore"]
    end
    
    subgraph "Storage Layer"
        MS["Model Storage<br/>*.pt files"]
        TS["Training State<br/>training_state.dict"]
        LG["Logging<br/>log.json"]
        MW["Mixing Weights<br/>mixing_weights.json"]
    end
    
    subgraph "Integration Points"
        TR["Training Loop<br/>src/training.py"]
        MM["Model Merging<br/>src/ties_merging.py"]
        EV["Evaluation<br/>src/inference.py"]
    end
    
    BC --> MC
    CF --> MC
    MC --> CP
    
    CP --> MT
    CP --> BT
    CP --> MS
    CP --> TS
    CP --> LG
    CP --> MW
    
    TR --> MC
    TR --> CP
    MM --> MC
    EV --> MC
    
    style MC fill:#e1f5fe
    style CP fill:#e1f5fe
    style MS fill:#fff3e0
    style TS fill:#fff3e0
```

Sources: [src/model/ModelConfig.py:1-52](), [src/model/Checkpointer.py:1-270]()

## Model Configuration System

The `ModelConfig` class extends the base `Config` class to provide centralized management of model-related parameters and settings.

### Core Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `pretrained_model` | `"bigscience/T0_3B"` | Base model identifier |
| `max_seq_len` | `512` | Maximum sequence length |
| `peft_method` | `None` | Parameter-efficient fine-tuning method |
| `model_lambda` | `1` | Scaling factor for task vectors |
| `temperature` | `1` | Temperature for mixing weight computation |

### Model Merging Configuration

```mermaid
graph LR
    subgraph "ModelConfig Parameters"
        FMC["function_to_merge_checkpoints<br/>Merging Strategy"]
        MCK["model_checkpoints<br/>List of Checkpoint Paths"]
        TPR["trainable_param_regex<br/>Parameter Filter"]
        MLM["model_lambda<br/>Scaling Factor"]
    end
    
    subgraph "Lambda Configuration"
        LT["lambda_type<br/>vector-shared"]
        LI["lambda_init<br/>0.2"]
        SL["search_lambda<br/>none"]
        PLT["pretrained_lambda_type<br/>scalar-shared"]
    end
    
    subgraph "Usage Context"
        TM["TIES Merging<br/>ties_merging.py"]
        TV["Task Vectors<br/>Model Arithmetic"]
        BA["Basic Averaging<br/>Mean Strategy"]
    end
    
    FMC --> TM
    MCK --> TM
    TPR --> TM
    MLM --> TV
    
    LT --> TV
    LI --> TV
    SL --> TV
    PLT --> BA
```

Sources: [src/model/ModelConfig.py:17-38]()

## Checkpointing System

The `Checkpointer` class manages model state persistence, metrics tracking, and checkpoint selection throughout training.

### Checkpointer Initialization

The checkpointer is configured with several key parameters that control its behavior:

```mermaid
graph TB
    subgraph "Checkpointer.__init__ Parameters"
        TPR["trainableParameter_regex<br/>Parameter Filter"]
        ED["experiment_dir<br/>Storage Directory"]
        SMR["should_saveMostRecentCheckpoint<br/>Save Strategy"]
        SEC["should_saveEveryCheckpoint<br/>Save All Flag"]
        WS["world_size<br/>Distributed Training"]
        GCP["should_saveToGCP<br/>Cloud Storage"]
        GAF["gradient_accumulation_factor<br/>Metric Scaling"]
        CBS["current_bestScore<br/>Best Score Tracking"]
    end
    
    subgraph "Internal State"
        RSM["runningSum_ofMetrics<br/>Metric Accumulation"]
        NMU["number_ofMetricUpdates<br/>Update Counter"]
        NSB["numCheckpoints_sinceBestCheckpoint<br/>Early Stopping"]
        BMW["best_task_mixing_weights<br/>Optimal Weights"]
    end
    
    TPR --> RSM
    ED --> RSM
    SMR --> RSM
    SEC --> RSM
    CBS --> NSB
    GAF --> RSM
    RSM --> BMW
```

Sources: [src/model/Checkpointer.py:18-46]()

### Checkpoint Management Workflow

The checkpointing process involves multiple coordinated steps that handle metrics, model saving, and state management:

```mermaid
graph TD
    subgraph "Checkpoint Workflow"
        CP["checkpoint()<br/>Entry Point"]
        LMS["_log_metricAndScores()<br/>Metrics Logging"]
        GAM["_get_averageMetrics()<br/>Metric Computation"]
        IBC["_is_bestCheckpoint()<br/>Score Comparison"]
        UBC["_update_bestCheckpoint()<br/>Best Score Update"]
    end
    
    subgraph "Model Persistence"
        SC["_save_checkpoint()<br/>Model Parameters"]
        STS["_save_trainingState()<br/>Optimizer State"]
        GTP["_get_trainableParameters()<br/>Parameter Extraction"]
        CDD["_convertDistributedDict_toNonDistributedDict()<br/>Distributed Cleanup"]
    end
    
    subgraph "Storage Operations"
        BM["best_model.pt<br/>Best Checkpoint"]
        TS["training_state.dict<br/>Training State"]
        LJ["log.json<br/>Metrics Log"]
        MW["mixing_weights.json<br/>Weight History"]
    end
    
    CP --> LMS
    LMS --> GAM
    CP --> IBC
    IBC --> UBC
    CP --> SC
    CP --> STS
    SC --> GTP
    GTP --> CDD
    
    SC --> BM
    STS --> TS
    LMS --> LJ
    UBC --> MW
    
    style CP fill:#e1f5fe
    style SC fill:#c8e6c9
    style STS fill:#c8e6c9
```

Sources: [src/model/Checkpointer.py:190-237](), [src/model/Checkpointer.py:98-121]()

## Metrics Tracking and Aggregation

The checkpointer maintains running averages of training metrics and handles metric prioritization for checkpoint selection.

### Metric Priority System

The system uses a priority-based approach for determining the best checkpoint:

```python
METRICS_PRIORITY = ["score_to_select_checkpoint", "loss", "batch_idx"]
```

### Metric Update Process

```mermaid
graph LR
    subgraph "Metric Collection"
        CM["current_metrics<br/>Batch Metrics"]
        GAF["gradient_accumulation_factor<br/>Scaling Factor"]
        SM["scaled_metric<br/>Per-Example Metric"]
    end
    
    subgraph "Aggregation"
        RSM["runningSum_ofMetrics<br/>Cumulative Sum"]
        NMU["number_ofMetricUpdates<br/>Update Count"]
        AM["average_metric<br/>Final Average"]
    end
    
    subgraph "Reset Cycle"
        RC["Reset Counter<br/>number_ofMetricUpdates = 0"]
        RD["Reset Dict<br/>runningSum_ofMetrics = {}"]
    end
    
    CM --> SM
    GAF --> SM
    SM --> RSM
    RSM --> AM
    NMU --> AM
    AM --> RC
    AM --> RD
```

Sources: [src/model/Checkpointer.py:123-162]()

## State Management Integration

The model management system integrates with the broader training and evaluation pipeline through well-defined interfaces.

### Training Integration

```mermaid
graph TB
    subgraph "Training Loop Integration"
        TL["Training Loop<br/>training.py"]
        MC["ModelConfig<br/>Model Setup"]
        CP["Checkpointer<br/>State Management"]
    end
    
    subgraph "Checkpoint Triggers"
        EB["End of Batch<br/>Periodic Saving"]
        EE["End of Epoch<br/>Full Evaluation"]
        ES["Early Stopping<br/>Best Score Tracking"]
    end
    
    subgraph "State Persistence"
        MP["Model Parameters<br/>Trainable Weights"]
        OS["Optimizer State<br/>Adam/SGD State"]
        SS["Scheduler State<br/>Learning Rate"]
        MS["Metrics State<br/>Running Averages"]
    end
    
    TL --> MC
    TL --> CP
    CP --> EB
    CP --> EE
    CP --> ES
    
    EB --> MP
    EE --> OS
    EE --> SS
    EB --> MS
    
    style TL fill:#e1f5fe
    style CP fill:#c8e6c9
```

Sources: [src/model/Checkpointer.py:102-121](), [src/model/Checkpointer.py:190-237]()

## Distributed Training Support

The checkpointer handles distributed training scenarios by converting distributed model state dictionaries to non-distributed format for consistent checkpoint saving.

### Distributed State Dictionary Conversion

The `_convertDistributedDict_toNonDistributedDict` method removes the `module.` prefix that PyTorch's DistributedDataParallel adds to parameter names:

```mermaid
graph LR
    subgraph "Distributed Model"
        DS["Distributed State Dict<br/>module.encoder.weight"]
        WS["world_size > 1<br/>Multi-GPU Setup"]
    end
    
    subgraph "Conversion Process"
        PC["Pattern Compilation<br/>re.compile('module.')"]
        RS["Regex Substitution<br/>re.sub(pattern, '', k)"]
        OD["OrderedDict<br/>Clean Parameter Names"]
    end
    
    subgraph "Clean State Dict"
        CS["Clean State Dict<br/>encoder.weight"]
        TP["Trainable Parameters<br/>Filtered Subset"]
    end
    
    DS --> PC
    WS --> PC
    PC --> RS
    RS --> OD
    OD --> CS
    CS --> TP
```

Sources: [src/model/Checkpointer.py:49-62]()

## Parameter Management

The system provides flexible parameter filtering and extraction capabilities for different model architectures and training strategies.

### Trainable Parameter Extraction

The checkpointer extracts only trainable parameters based on configurable regex patterns, supporting various fine-tuning approaches like LoRA, IA3, and full fine-tuning:

```mermaid
graph TD
    subgraph "Parameter Extraction Pipeline"
        MS["model.state_dict()<br/>Full Model State"]
        CDD["Convert Distributed Dict<br/>Remove module. prefix"]
        GMP["get_modelParameters_stateDict<br/>Apply Regex Filter"]
        TPR["trainableParameter_regex<br/>Filter Pattern"]
    end
    
    subgraph "Filter Examples"
        FF["Full Fine-tuning<br/>.*"]
        LR["LoRA Adapters<br/>.*lora.*"]
        IA["IA3 Parameters<br/>.*ia3.*"]
    end
    
    subgraph "Output"
        TP["Trainable Parameters<br/>Filtered State Dict"]
        SC["Saved Checkpoint<br/>*.pt file"]
    end
    
    MS --> CDD
    CDD --> GMP
    TPR --> GMP
    GMP --> TP
    TP --> SC
    
    FF --> TPR
    LR --> TPR
    IA --> TPR
```

Sources: [src/model/Checkpointer.py:64-71](), [src/model/Checkpointer.py:98-100]()

---

