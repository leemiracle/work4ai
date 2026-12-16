<!-- source: DeepWiki mcp.deepwiki.com · repo ludwig-ai/ludwig · page 6 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/models/gbm.py](ludwig/models/gbm.py)
- [ludwig/schema/trainer.py](ludwig/schema/trainer.py)
- [ludwig/trainers/trainer.py](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py](ludwig/trainers/trainer_lightgbm.py)
- [ludwig/utils/trainer_utils.py](ludwig/utils/trainer_utils.py)
- [tests/integration_tests/test_gbm.py](tests/integration_tests/test_gbm.py)
- [tests/integration_tests/test_model_save_and_load.py](tests/integration_tests/test_model_save_and_load.py)
- [tests/integration_tests/test_trainer.py](tests/integration_tests/test_trainer.py)
- [tests/ludwig/utils/test_trainer_utils.py](tests/ludwig/utils/test_trainer_utils.py)

</details>



The Training System in Ludwig is responsible for orchestrating the model training process, managing optimization, evaluation, checkpointing, and various training-related features. This page documents the architecture and components of Ludwig's training infrastructure, how they interact, and the configurable training options available to users.

For information about the distributed training capabilities, see [Distributed Training](#7). For hyperparameter optimization, see [Hyperparameter Optimization](#6.2).

## Training System Architecture

Ludwig's training system is designed to support multiple model architectures through a flexible and extensible trainer framework. The system consists of several key components that work together to provide a comprehensive training experience.

```mermaid
graph TD
    subgraph "Training System Components"
        TrainerConfig["Trainer Configuration"]
        ProgressTracker["Progress Tracker"]
        BaseTrainer["BaseTrainer"]
        
        Trainer["Trainer (ECD)"]
        LightGBMTrainer["LightGBMTrainer (GBM)"]
        
        Checkpointing["Checkpoint Management"]
        Evaluation["Evaluation"]
        Optimization["Optimization\n(Optimizers, LR Schedulers)"]
        MetricsTracking["Metrics Tracking"]
    end
    
    TrainerConfig --> |"configures"| BaseTrainer
    BaseTrainer --> |"extended by"| Trainer
    BaseTrainer --> |"extended by"| LightGBMTrainer
    
    Trainer --> |"uses"| Checkpointing
    Trainer --> |"performs"| Evaluation
    Trainer --> |"manages"| Optimization
    Trainer --> |"updates"| MetricsTracking
    Trainer --> |"updates"| ProgressTracker
    
    LightGBMTrainer --> |"uses"| Checkpointing
    LightGBMTrainer --> |"performs"| Evaluation
    LightGBMTrainer --> |"updates"| MetricsTracking
    LightGBMTrainer --> |"updates"| ProgressTracker
    
    Evaluation --> |"provides metrics to"| ProgressTracker
```

### Trainer Class Hierarchy

Ludwig provides specialized trainers for different model types, all inheriting from a common `BaseTrainer` class:

```mermaid
classDiagram
    class BaseTrainer {
        +train()
        +evaluation()
        +run_evaluation()
        +check_progress_on_validation()
        +save_checkpoint()
    }
    
    class Trainer {
        +train_step()
        +clip_grads()
        +tune_batch_size()
        +write_eval_summary()
        +write_step_summary()
    }
    
    class LightGBMTrainer {
        +train_step()
        +_train_loop()
        +_construct_lgb_datasets()
        +_construct_lgb_params()
    }
    
    BaseTrainer <|-- Trainer
    BaseTrainer <|-- LightGBMTrainer
```

Sources: [ludwig/trainers/trainer.py:100-102](). [ludwig/trainers/trainer_lightgbm.py:64-66]().

## Training Configuration System

Ludwig's training system is highly configurable through a structured configuration system. This allows users to specify various training parameters like batch sizes, learning rates, optimization strategies, and more.

```mermaid
graph TD
    subgraph "Configuration Components"
        BaseTrainerConfig["BaseTrainerConfig (Abstract)"]
        ECDTrainerConfig["ECDTrainerConfig"]
        GBMTrainerConfig["GBMTrainerConfig"]
        
        OptimizerConfig["OptimizerConfig"]
        LRSchedulerConfig["LRSchedulerConfig"]
        GradientClippingConfig["GradientClippingConfig"]
        ProfilerConfig["ProfilerConfig"]
    end
    
    BaseTrainerConfig --> |"extended by"| ECDTrainerConfig
    BaseTrainerConfig --> |"extended by"| GBMTrainerConfig
    
    ECDTrainerConfig --> |"contains"| OptimizerConfig
    ECDTrainerConfig --> |"contains"| LRSchedulerConfig
    ECDTrainerConfig --> |"contains"| GradientClippingConfig
    ECDTrainerConfig --> |"contains"| ProfilerConfig
```

### Key Configuration Parameters

Below are the key parameters you can configure for the training process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `batch_size` | Number of samples per batch | "auto" (auto-tuned) |
| `effective_batch_size` | Total samples used to compute a gradient update | "auto" |
| `gradient_accumulation_steps` | Number of steps for gradient accumulation | "auto" |
| `learning_rate` | Learning rate for optimization | 0.001 for ECD, 0.03 for GBM |
| `epochs` | Number of training epochs | 100 |
| `train_steps` | Maximum number of training steps | None (use epochs) |
| `early_stop` | Number of evaluations with no improvement before stopping | 5 |
| `steps_per_checkpoint` | Steps between checkpoints | 0 (checkpoint every epoch) |
| `checkpoints_per_epoch` | Number of checkpoints per epoch | 0 |
| `regularization_type` | Type of regularization | "l2" |
| `regularization_lambda` | Regularization strength | 0.0 |
| `validation_metric` | Metric used for validation | Feature-dependent |
| `validation_field` | Field used for validation metric | First output feature |
| `use_mixed_precision` | Enable automatic mixed precision | False |
| `compile` | Enable PyTorch 2.0 model compilation | False |
| `enable_gradient_checkpointing` | Enable gradient checkpointing | False |

Sources: [ludwig/schema/trainer.py:125-126](). [ludwig/schema/trainer.py:174-466]().

## Training Process

The training process in Ludwig follows a well-defined flow, handling batch processing, optimization, evaluation, and checkpointing.

```mermaid
flowchart TD
    Start([Start Training]) --> InitModel["Initialize model, optimizer, scheduler"]
    InitModel --> DatasetSetup["Setup datasets and batching"]
    DatasetSetup --> TuneBatchSize["Auto-tune batch size (if enabled)"]
    TuneBatchSize --> TrainingLoop["Training Loop"]
    
    subgraph "Training Loop"
        EpochStart["Start epoch"] --> BatchStart["Get batch"]
        BatchStart --> TrainStep["Execute train_step (forward + backward)"]
        TrainStep --> StepsCheck{"Checkpoint\ninterval?"}
        StepsCheck -->|"Yes"| Checkpoint["Save checkpoint"]
        StepsCheck -->|"No"| NextBatch["Next batch"]
        Checkpoint --> Evaluate["Evaluate model"]
        Evaluate --> EarlyStopCheck{"Early\nstop?"}
        EarlyStopCheck -->|"Yes"| EndTraining["End training"]
        EarlyStopCheck -->|"No"| NextBatch
        NextBatch --> EpochCheck{"End of\nepoch?"}
        EpochCheck -->|"No"| BatchStart
        EpochCheck -->|"Yes"| EpochEnd["End epoch"]
        EpochEnd --> EpochsCheck{"All epochs\ncomplete?"}
        EpochsCheck -->|"No"| EpochStart
        EpochsCheck -->|"Yes"| EndTraining
    end
    
    EndTraining --> Finalize["Finalize training (save best model)"]
    Finalize --> End([End Training])
```

### Training Step Details

The core of the training process is the `train_step` method in the `Trainer` class, which performs a single training step:

1. Zero gradients
2. Forward pass through the model
3. Compute loss
4. Backward pass (compute gradients)
5. Clip gradients (if configured)
6. Update model parameters
7. Update metrics

For the Encoder-Combiner-Decoder (ECD) model type, the `train_step` method handles automatic mixed precision (AMP) training if enabled, gradient accumulation, and distributed training operations.

Sources: [ludwig/trainers/trainer.py:292-404]().

### Gradient Accumulation

Gradient accumulation allows training with a larger effective batch size than what can fit in memory by accumulating gradients over multiple batches before updating the model parameters. This is particularly useful for large models or when working with limited GPU memory.

```mermaid
sequenceDiagram
    participant Model
    participant Optimizer
    
    loop Gradient Accumulation Steps
        Model->>Model: Forward pass
        Model->>Model: Compute loss
        Model->>Model: Loss = Loss / gradient_accumulation_steps
        Model->>Model: Backward pass (accumulate gradients)
    end
    
    Model->>Optimizer: Apply gradients
    Optimizer->>Model: Update model parameters
    Model->>Model: Zero gradients
```

Sources: [ludwig/trainers/trainer.py:350-351](). [ludwig/schema/trainer.py:280-289]().

## Progress Tracking and Metrics

The training system uses a `ProgressTracker` to monitor and record training progress, metrics, and various statistics throughout the training process.

```mermaid
graph TD
    subgraph "Progress Tracking Components"
        ProgressTracker["ProgressTracker"]
        TrainMetrics["Training Metrics"]
        ValidationMetrics["Validation Metrics"]
        TestMetrics["Test Metrics"]
        Checkpoints["Checkpoint Tracking"]
        TokenUsage["Token Usage Tracking"]
        BestMetrics["Best Metrics"]
    end
    
    ProgressTracker --> |"contains"| TrainMetrics
    ProgressTracker --> |"contains"| ValidationMetrics
    ProgressTracker --> |"contains"| TestMetrics
    ProgressTracker --> |"manages"| Checkpoints
    ProgressTracker --> |"tracks"| TokenUsage
    ProgressTracker --> |"records"| BestMetrics
```

### Key Tracked Information

The `ProgressTracker` maintains a comprehensive record of training progress, including:

- Current training state (epoch, steps, batch size)
- Metrics for train, validation, and test sets
- Best metrics achieved during training
- Checkpointing history
- Learning rate and batch size adaptation history
- Token usage statistics (for LLMs)

Sources: [ludwig/utils/trainer_utils.py:97-358]().

## Evaluation and Checkpointing

Ludwig's training system performs periodic evaluation on train, validation, and test sets to monitor model performance and save checkpoints of the model.

```mermaid
flowchart TD
    StartEval([Start Evaluation]) --> TrainEval["Evaluate Training Set"]
    TrainEval --> ValidationCheck{"Validation\nSet Exists?"}
    ValidationCheck -->|"Yes"| ValidationEval["Evaluate Validation Set"]
    ValidationCheck -->|"No"| TestCheck
    ValidationEval --> TestCheck{"Test Set\nExists?"}
    TestCheck -->|"Yes"| TestEval["Evaluate Test Set"]
    TestCheck -->|"No"| MetricsOutput
    TestEval --> MetricsOutput["Print Metrics Table"]
    
    MetricsOutput --> ValidationCheck2{"Validation\nSet Exists?"}
    ValidationCheck2 -->|"Yes"| CheckBestMetric["Check If Best Validation Metric"]
    ValidationCheck2 -->|"No"| SaveModel["Save Model (no validation)"]
    
    CheckBestMetric --> IsImproved{"Improved\nMetric?"}
    IsImproved -->|"Yes"| UpdateBest["Update Best Metric Records"]
    IsImproved -->|"No"| CheckEarlyStop["Check Early Stopping Criteria"]
    
    UpdateBest --> SaveBestModel["Save Best Model"]
    SaveBestModel --> CheckEarlyStop
    CheckEarlyStop --> ShouldStop{"Should\nStop?"}
    ShouldStop -->|"Yes"| StopTraining["Signal Early Stop"]
    ShouldStop -->|"No"| ContinueTraining["Continue Training"]
    
    SaveModel --> EndEval([End Evaluation])
    StopTraining --> EndEval
    ContinueTraining --> EndEval
```

The training system uses the validation metric to determine if the model is improving and whether to save a checkpoint. It also implements early stopping based on the validation performance.

Sources: [ludwig/trainers/trainer.py:693-818]().

## Advanced Training Features

Ludwig's training system includes several advanced features to optimize the training process:

### Automatic Mixed Precision (AMP)

When enabled, AMP automatically converts certain operations to use lower precision (typically fp16) to speed up training while maintaining numerical stability.

```mermaid
flowchart TD
    Start([Start Training Step]) --> AMPCheck{"AMP\nEnabled?"}
    AMPCheck -->|"Yes"| AMPContext["Enable torch.cuda.amp.autocast()"]
    AMPCheck -->|"No"| NormalContext["Use normal precision"]
    
    AMPContext --> ForwardPass["Forward Pass"]
    NormalContext --> ForwardPass
    
    ForwardPass --> LossCalc["Calculate Loss"]
    LossCalc --> AMPCheck2{"AMP\nEnabled?"}
    
    AMPCheck2 -->|"Yes"| ScaleBackward["Scale Loss with GradScaler"]
    AMPCheck2 -->|"No"| NormalBackward["Normal Backward Pass"]
    
    ScaleBackward --> Wait["Wait for Gradient Sync"]
    NormalBackward --> Wait
    
    Wait --> AMPCheck3{"AMP\nEnabled?"}
    AMPCheck3 -->|"Yes"| Unscale["Unscale Gradients"]
    AMPCheck3 -->|"No"| ClipCheck
    
    Unscale --> ClipCheck{"Clip\nGradients?"}
    ClipCheck -->|"Yes"| ClipGrads["Clip Gradients"]
    ClipCheck -->|"No"| OptStep
    
    ClipGrads --> OptStep["Optimizer Step"]
    OptStep --> AMPCheck4{"AMP\nEnabled?"}
    
    AMPCheck4 -->|"Yes"| UpdateScaler["Update Scaler"]
    AMPCheck4 -->|"No"| ZeroGrad["Zero Gradients"]
    
    UpdateScaler --> ZeroGrad
    ZeroGrad --> End([End Training Step])
```

Sources: [ludwig/trainers/trainer.py:343-403]().

### Batch Size Tuning

Ludwig can automatically determine the optimal batch size for training based on hardware capabilities and dataset characteristics:

```mermaid
flowchart TD
    Start([Begin Batch Size Tuning]) --> SaveState["Save Current Model State"]
    SaveState --> InitEval["Initialize Batch Size Evaluator"]
    InitEval --> StartSearch["Start Binary Search"]
    
    StartSearch --> FindMax["Find Maximum Possible Batch Size"]
    FindMax --> TestBatch["Test Maximum Batch Size"]
    TestBatch --> FitMemory{"Fits in\nMemory?"}
    
    FitMemory -->|"No"| ReduceSize["Reduce Batch Size"]
    ReduceSize --> TestBatch
    
    FitMemory -->|"Yes"| SetBatchSize["Set Optimal Batch Size"]
    SetBatchSize --> RestoreState["Restore Model State"]
    RestoreState --> End([End Batch Size Tuning])
```

Sources: [ludwig/trainers/trainer.py:554-630]().

### Learning Rate Scheduling

Ludwig supports various learning rate scheduling strategies to dynamically adjust the learning rate during training:

```mermaid
graph TD
    subgraph "Learning Rate Schedulers"
        Constant["Constant"]
        StepDecay["Step Decay"]
        CosineAnnealing["Cosine Annealing"]
        LinearWarmup["Linear Warmup"]
        ReduceOnPlateau["Reduce on Plateau"]
        NoamDecay["Noam Decay"]
    end
    
    LRScheduler["LRScheduler"] --> |"implements"| Constant
    LRScheduler --> |"implements"| StepDecay
    LRScheduler --> |"implements"| CosineAnnealing
    LRScheduler --> |"implements"| LinearWarmup
    LRScheduler --> |"implements"| ReduceOnPlateau
    LRScheduler --> |"implements"| NoamDecay
```

Sources: [ludwig/trainers/trainer.py:290-291]().

## Supported Model Types and Their Trainers

Ludwig provides specialized trainers for different model architectures:

### ECD (Encoder-Combiner-Decoder) Trainer

The default trainer for neural network models in Ludwig, supporting various neural network architectures, optimizers, and training features.

### GBM (Gradient Boosted Machines) Trainer

A specialized trainer for gradient boosted tree models using LightGBM, with support for various boosting algorithms and tree learning methods.

```mermaid
graph TD
    subgraph "Trainer Registry System"
        Registry["Trainer Registry"]
        RegisterTrainer["register_trainer"]
        
        ModelECD["MODEL_ECD (Default)"]
        ModelGBM["MODEL_GBM"]
        ModelLLM["MODEL_LLM"]
        
        TrainerCls["Trainer"]
        LightGBMTrainerCls["LightGBMTrainer"]
        LLMTrainerCls["LLM Trainer"]
    end
    
    RegisterTrainer --> |"registers"| Registry
    Registry --> |"maps"| ModelECD
    Registry --> |"maps"| ModelGBM
    Registry --> |"maps"| ModelLLM
    
    ModelECD --> |"uses"| TrainerCls
    ModelGBM --> |"uses"| LightGBMTrainerCls
    ModelLLM --> |"uses"| LLMTrainerCls
```

Sources: [ludwig/trainers/registry.py](). [ludwig/trainers/trainer.py:100](). [ludwig/trainers/trainer_lightgbm.py:64]().

## Training API Usage

Using the training system involves configuring the appropriate trainer for your model type and dataset. Here's a high-level overview of how the training system is used:

```mermaid
sequenceDiagram
    participant User
    participant LudwigModel
    participant TrainerConfig
    participant Trainer
    participant Model
    
    User->>LudwigModel: Initialize with config
    LudwigModel->>TrainerConfig: Create trainer config
    LudwigModel->>Trainer: Initialize trainer
    
    User->>LudwigModel: train(dataset)
    LudwigModel->>Trainer: train(dataset)
    
    Trainer->>Trainer: maybe tune_batch_size()
    Trainer->>Model: prepare_for_training()
    
    loop For each epoch
        Trainer->>Model: train_step()
        Model->>Model: forward pass
        Model->>Model: backward pass
        Trainer->>Trainer: update parameters
        
        Note over Trainer: At checkpoint intervals
        Trainer->>Trainer: run_evaluation()
        Trainer->>Trainer: save_checkpoint()
        Trainer->>Trainer: check_early_stopping()
    end
    
    Trainer->>LudwigModel: Return training stats
    LudwigModel->>User: Return results
```

Sources: [ludwig/trainers/trainer.py](). [ludwig/trainers/trainer_lightgbm.py]().

## Summary

Ludwig's training system provides a flexible and powerful framework for training various types of models. The system supports a wide range of training configurations and features, from basic settings like batch size and learning rate to advanced capabilities like automatic mixed precision and gradient accumulation.

The modular design allows for specialized trainers for different model architectures while maintaining a consistent interface. The progress tracking, evaluation, and checkpointing systems ensure that training progress is monitored and the best model is saved.

Through its configuration system, Ludwig makes it easy to customize training behavior to suit different requirements and hardware capabilities, while providing sensible defaults for most use cases.

---

