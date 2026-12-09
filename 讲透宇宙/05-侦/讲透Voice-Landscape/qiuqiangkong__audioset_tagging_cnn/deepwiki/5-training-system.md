<!-- source: DeepWiki mcp.deepwiki.com · repo qiuqiangkong/audioset_tagging_cnn · page 5 Training System · fetched 2026-12-09 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch/main.py](pytorch/main.py)

</details>



## Purpose and Scope

The Training System is the core orchestration engine responsible for training AudioSet tagging models from scratch or resuming from checkpoints. This system manages the complete training pipeline including model instantiation, data loading, optimizer configuration, training loop execution, periodic evaluation, and checkpoint management. The primary entry point is the `train` function in [pytorch/main.py:32-313]().

For information about data preparation and loading strategies, see [Data Pipeline](#3). For details about model architectures, see [Model Architectures](#4). For evaluation metrics and analysis, see [Evaluation and Analysis](#7).

## Training Pipeline Overview

The training system follows a structured pipeline that orchestrates all components required for model training:

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        A["ArgumentParser"] --> B["Configuration Setup"]
        B --> C["Path Resolution"]
        C --> D["Logging Setup"]
    end
    
    subgraph "Model & Data Setup"
        E["Model Instantiation"] --> F["Parameter Counting"]
        G["AudioSetDataset Creation"] --> H["Sampler Selection"]
        H --> I["DataLoader Creation"]
        F --> J["Optimizer Setup"]
        I --> J
    end
    
    subgraph "Training Execution"
        K["Resume Check"] --> L["Training Loop"]
        L --> M["Batch Processing"]
        M --> N["Forward Pass"]
        N --> O["Loss Calculation"] 
        O --> P["Backward Pass"]
        P --> Q["Parameter Update"]
    end
    
    subgraph "Monitoring & Persistence"
        R["Periodic Evaluation"] --> S["Statistics Logging"]
        T["Checkpoint Saving"] --> U["Early Stopping Check"]
    end
    
    D --> E
    D --> G
    J --> K
    Q --> R
    Q --> T
    L --> M
    S --> L
    U --> L
    
    style L fill:#f9f,stroke:#333,stroke-width:2px
```

**Training Pipeline Flow Diagram**

Sources: [pytorch/main.py:32-313]()

## Configuration and Parameters

The training system accepts comprehensive configuration through command-line arguments that control all aspects of the training process:

| Parameter Category | Key Parameters | Default Values | Purpose |
|-------------------|---------------|----------------|---------|
| **Data Configuration** | `data_type` | `'full_train'` | Training dataset selection |
| | `sample_rate` | `32000` | Audio sample rate |
| | `window_size` | `1024` | STFT window size |
| | `hop_size` | `320` | STFT hop size |
| | `mel_bins` | `64` | Mel spectrogram bins |
| **Model Configuration** | `model_type` | Required | Model architecture selection |
| | `loss_type` | `'clip_bce'` | Loss function type |
| **Training Strategy** | `balanced` | `'balanced'` | Sampling strategy |
| | `augmentation` | `'mixup'` | Data augmentation method |
| | `batch_size` | `32` | Training batch size |
| | `learning_rate` | `1e-3` | Optimizer learning rate |
| **Execution Control** | `resume_iteration` | `0` | Resume from checkpoint |
| | `early_stop` | `1000000` | Maximum iterations |

The system generates structured paths for checkpoints, statistics, and logs based on these parameters [pytorch/main.py:91-114]().

Sources: [pytorch/main.py:317-340](), [pytorch/main.py:54-77]()

## Model Instantiation and Setup

The training system dynamically instantiates models using Python's `eval` function to resolve model class names:

```mermaid
flowchart LR
    subgraph "Model Resolution"
        A["model_type argument"] --> B["eval(model_type)"]
        B --> C["Model Class"]
    end
    
    subgraph "Model Creation"
        C --> D["Model(sample_rate, window_size, ...)"]
        D --> E["Parameter Counting"]
        E --> F["DataParallel Wrapping"]
        F --> G["Device Placement"]
    end
    
    subgraph "Available Models"
        H["Cnn14"]
        I["ResNet22/38/54"]
        J["MobileNetV1/V2"]
        K["Wavegram_Cnn14"]
        L["Cnn14_DecisionLevelMax"]
    end
    
    C -.-> H
    C -.-> I
    C -.-> J
    C -.-> K
    C -.-> L
```

**Model Instantiation Process**

The system imports all available model architectures and uses dynamic instantiation [pytorch/main.py:17-22]() with automatic parameter counting [pytorch/main.py:131-134]() and GPU parallelization [pytorch/main.py:209-213]().

Sources: [pytorch/main.py:126-134](), [pytorch/main.py:17-22](), [pytorch/main.py:209-213]()

## Data Loading Configuration

The training system implements sophisticated data loading with multiple sampling strategies:

```mermaid
flowchart TD
    subgraph "Dataset Setup"
        A["AudioSetDataset"] --> B["HDF5 Backend"]
    end
    
    subgraph "Sampler Selection"
        C["balanced parameter"] --> D{"Sampling Strategy"}
        D -->|"none"| E["TrainSampler"]
        D -->|"balanced"| F["BalancedTrainSampler"]  
        D -->|"alternate"| G["AlternateTrainSampler"]
    end
    
    subgraph "DataLoader Creation"
        H["train_loader"] --> I["8 workers"]
        J["eval_bal_loader"] --> I
        K["eval_test_loader"] --> I
        L["collate_fn"] --> I
        M["pin_memory=True"] --> I
    end
    
    A --> H
    E --> H
    F --> H
    G --> H
    A --> J
    A --> K
    
    style F fill:#e1f5fe
```

**Data Loading Architecture**

The system automatically adjusts batch sizes for mixup augmentation [pytorch/main.py:149-151]() and creates separate data loaders for training and evaluation [pytorch/main.py:161-171]().

Sources: [pytorch/main.py:138-171](), [pytorch/main.py:141-151]()

## Training Loop Structure

The core training loop implements a sophisticated workflow with periodic evaluation and checkpointing:

```mermaid
flowchart TD
    subgraph "Training Loop Core"
        A["for batch_data_dict in train_loader"] --> B{"iteration % 2000 == 0?"}
        B -->|Yes| C["Evaluation Phase"]
        B -->|No| D["Training Phase"]
        
        C --> E["evaluator.evaluate(eval_bal_loader)"]
        E --> F["evaluator.evaluate(eval_test_loader)"]
        F --> G["statistics_container.append()"]
        G --> H["Log mAP Results"]
        
        D --> I{"iteration % 100000 == 0?"}
        I -->|Yes| J["Save Checkpoint"]
        I -->|No| K["Process Batch"]
        
        K --> L{"'mixup' in augmentation?"}
        L -->|Yes| M["Apply Mixup Lambda"]
        L -->|No| N["Standard Forward"]
        
        M --> O["model(waveform, mixup_lambda)"]
        N --> P["model(waveform, None)"]
        
        O --> Q["Calculate Loss"]
        P --> Q
        Q --> R["loss.backward()"]
        R --> S["optimizer.step()"]
        S --> T["optimizer.zero_grad()"]
        
        T --> U{"iteration == early_stop?"}
        U -->|Yes| V["Break Loop"]
        U -->|No| W["iteration += 1"]
        
        H --> W
        J --> W
        W --> A
    end
```

**Training Loop Control Flow**

The loop implements automatic evaluation every 2000 iterations [pytorch/main.py:226](), checkpoint saving every 100000 iterations [pytorch/main.py:254](), and supports early stopping [pytorch/main.py:309-310]().

Sources: [pytorch/main.py:217-313](), [pytorch/main.py:226-251](), [pytorch/main.py:254-264]()

## Evaluation During Training

The training system performs comprehensive evaluation during training using dual evaluation sets:

| Evaluation Set | Purpose | Frequency | Metrics |
|----------------|---------|-----------|---------|
| **Balanced Train** | Validation on balanced subset | Every 2000 iterations | mAP, per-class AP |
| **Test Set** | Validation on test data | Every 2000 iterations | mAP, per-class AP |

The evaluation process uses the `Evaluator` class [pytorch/main.py:177]() and stores results in `StatisticsContainer` [pytorch/main.py:180]() for persistence and analysis [pytorch/main.py:238-240]().

Sources: [pytorch/main.py:229-240](), [pytorch/main.py:177-180]()

## Checkpointing and Resume

The system implements robust checkpointing with automatic resume capabilities:

```mermaid
flowchart LR
    subgraph "Checkpoint Creation"
        A["iteration % 100000 == 0"] --> B["Build checkpoint dict"]
        B --> C["model.module.state_dict()"]
        C --> D["train_sampler.state_dict()"]
        D --> E["torch.save()"]
    end
    
    subgraph "Resume Process"
        F["resume_iteration > 0"] --> G["Load checkpoint"]
        G --> H["model.load_state_dict()"]
        H --> I["train_sampler.load_state_dict()"]
        I --> J["statistics_container.load_state_dict()"]
    end
    
    subgraph "Checkpoint Contents"
        K["iteration number"]
        L["model weights"]
        M["sampler state"]
    end
    
    B --> K
    C --> L
    D --> M
```

**Checkpoint Management Flow**

The checkpoint system preserves complete training state including model weights, sampler position, and iteration count [pytorch/main.py:255-264](), enabling seamless training resumption [pytorch/main.py:189-203]().

Sources: [pytorch/main.py:254-264](), [pytorch/main.py:189-206]()

## Augmentation Strategies

The training system supports mixup augmentation as the primary data augmentation technique:

```mermaid
flowchart TD
    subgraph "Mixup Configuration"
        A["augmentation == 'mixup'"] --> B["batch_size *= 2"]
        B --> C["Mixup(mixup_alpha=1.0)"]
    end
    
    subgraph "Mixup Application"
        D["mixup_augmenter.get_lambda()"] --> E["batch_data_dict['mixup_lambda']"]
        E --> F["model(waveform, mixup_lambda)"]
        F --> G["do_mixup(target, mixup_lambda)"]
    end
    
    subgraph "Loss Calculation"
        G --> H["Mixed targets"]
        F --> I["Mixed outputs"]
        H --> J["loss_func(output, target)"]
        I --> J
    end
    
    C --> D
```

**Mixup Augmentation Pipeline**

Mixup doubles the batch size during data loading [pytorch/main.py:150]() and applies lambda mixing to both inputs and targets [pytorch/main.py:267-284]().

Sources: [pytorch/main.py:173-174](), [pytorch/main.py:267-284](), [pytorch/main.py:278-291]()

## Loss Functions and Optimization

The training system uses a modular loss function architecture with Adam optimization:

| Component | Implementation | Configuration |
|-----------|---------------|---------------|
| **Loss Function** | `get_loss_func(loss_type)` | Currently supports `'clip_bce'` |
| **Optimizer** | `optim.Adam` | lr=1e-3, betas=(0.9, 0.999), amsgrad=True |
| **Loss Calculation** | `loss_func(batch_output_dict, batch_target_dict)` | Applied to mixed or standard targets |

The optimizer uses Adam with aggressive parameters and AMSGrad for stable convergence [pytorch/main.py:183-184](), while the loss function handles both standard and mixup scenarios [pytorch/main.py:294-295]().

Sources: [pytorch/main.py:77](), [pytorch/main.py:183-184](), [pytorch/main.py:294-295]()

---

