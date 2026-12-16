<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deeplab2 · page 5 Training System · fetched 2026-11-24 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/loss/loss_builder.py](model/loss/loss_builder.py)
- [model/loss/loss_builder_test.py](model/loss/loss_builder_test.py)
- [trainer.proto](trainer.proto)
- [trainer/evaluator_test.py](trainer/evaluator_test.py)
- [trainer/train_lib.py](trainer/train_lib.py)
- [trainer/trainer.py](trainer/trainer.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This document provides a detailed overview of the training system in DeepLab2. It covers the core components involved in model training, including the trainer implementation, loss functions, optimization strategies, and training workflow. For information about dataset preparation and data pipeline, see [Data Pipeline](#4). For details about evaluation, see [Evaluation System](#6).

## Training System Overview

The DeepLab2 training system is built on TensorFlow and the Orbit framework, providing a flexible and efficient way to train different DeepLab model variants. The training system handles all aspects of model training, from data consumption to gradient computation, optimization, and checkpoint management.

```mermaid
flowchart TD
    subgraph "Training System Components"
        Config["ExperimentOptions<br>Configuration"]
        Dataset["Input Dataset<br>TFRecords"]
        Trainer["Trainer Class<br>Training Loop"]
        LossFunctions["DeepLabFamilyLoss<br>Loss Functions"]
        Optimizers["Optimizers<br>AdamWeightDecay, SGD, Adam"]
        CheckpointManager["Checkpoint<br>Management"]
        Model["DeepLab Model<br>Variants"]
    end

    Config --> |"Configures"| Trainer
    Config --> |"Configures"| LossFunctions
    Config --> |"Configures"| Optimizers
    Dataset --> |"Provides data"| Trainer
    Trainer --> |"Computes gradients"| Model
    Model --> |"Produces predictions"| LossFunctions
    LossFunctions --> |"Computes loss"| Trainer
    Trainer --> |"Updates weights"| Optimizers
    Optimizers --> |"Applies updates"| Model
    Trainer --> |"Saves/restores"| CheckpointManager
    CheckpointManager --> |"Preserves"| Model
```

Sources: [trainer/train_lib.py:84-225](), [trainer/trainer.py:88-268]()

## Training Configuration

The training system is configured through the `TrainerOptions` and `SolverOptions` protocol buffers, which specify parameters such as learning rates, optimization strategies, loss configurations, and checkpoint settings.

### Trainer Options

The `TrainerOptions` message defines high-level training configurations:

```mermaid
classDiagram
    class TrainerOptions {
        +int32 num_checkpoints_to_keep
        +int32 save_checkpoints_steps
        +int32 save_summaries_steps
        +int32 steps_per_loop
        +LossOptions loss_options
        +SolverOptions solver_options
    }
    class SolverOptions {
        +bool use_sync_batchnorm
        +float batchnorm_momentum
        +float batchnorm_epsilon
        +string learning_policy
        +float base_learning_rate
        +float poly_learning_power
        +float poly_end_learning_rate
        +int32 warmup_steps
        +string optimizer
        +float weight_decay
        +float adamw_weight_decay
        +bool use_gradient_clipping
        +float clip_gradient_norm
        +int32 training_number_of_steps
        +float backbone_learning_rate_multiplier
    }
    class LossOptions {
        +SingleLossOptions semantic_loss
        +SingleLossOptions center_loss
        +SingleLossOptions regression_loss
        +SingleLossOptions motion_loss
        +SingleLossOptions next_regression_loss
        +SingleLossOptions pq_style_loss
        +SingleLossOptions mask_id_cross_entropy_loss
        +SingleLossOptions instance_discrimination_loss
        +SingleLossOptions depth_loss
    }
    TrainerOptions --> SolverOptions
    TrainerOptions --> LossOptions
```

Sources: [trainer.proto:93-110](), [trainer.proto:23-59](), [trainer.proto:63-91]()

## Trainer Implementation

The core of the training system is the `Trainer` class, which inherits from `orbit.StandardTrainer` and implements the training loop. The trainer handles dataset creation, gradient computation, loss calculation, and metric tracking.

```mermaid
flowchart TD
    subgraph "Trainer Class Workflow"
        TrainLoopBegin["train_loop_begin()<br>Reset metrics"]
        TrainStep["train_step()<br>Process batches"]
        TrainStepInner["_train_step()<br>Forward/backward pass"]
        ApplyGradients["_apply_gradients_to_optimizers()<br>Update weights"]
        TrainLoopEnd["train_loop_end()<br>Return metrics"]
    end

    TrainLoopBegin --> TrainStep
    TrainStep --> TrainStepInner
    TrainStepInner --> ApplyGradients
    ApplyGradients --> TrainStep
    TrainStep --> TrainLoopEnd
```

The `Trainer` class is responsible for:
- Initializing the model, loss functions, and optimizers
- Creating and managing the training dataset
- Executing the training loop
- Computing gradients and updating model weights
- Tracking and reporting training metrics

Sources: [trainer/trainer.py:88-268]()

### Training Loop

The training loop consists of the following key steps:

1. **Initialization**: Set up the model, loss functions, optimizers, and dataset.
2. **Forward Pass**: Pass input data through the model to get predictions.
3. **Loss Computation**: Calculate loss using the `DeepLabFamilyLoss`.
4. **Backward Pass**: Compute gradients of the loss with respect to model parameters.
5. **Parameter Updates**: Apply gradients to update model weights using optimizers.
6. **Metrics**: Update training metrics.

```mermaid
sequenceDiagram
    participant Dataset
    participant Trainer
    participant Model
    participant Loss
    participant Optimizer

    Trainer->>Dataset: Get batch of data
    Dataset-->>Trainer: Return images and labels
    Trainer->>Model: Forward pass (inputs)
    Model-->>Trainer: Return predictions
    Trainer->>Loss: Compute loss (labels, predictions)
    Loss-->>Trainer: Return loss value
    Trainer->>Trainer: Compute gradients
    Trainer->>Optimizer: Apply gradients
    Optimizer->>Model: Update weights
    Trainer->>Trainer: Update metrics
```

Sources: [trainer/trainer.py:173-227]()

## Loss Functions

DeepLab2 uses a modular loss system through the `DeepLabFamilyLoss` class, which can combine multiple loss functions based on the configuration. The loss functions are tailored to the specific tasks and model architectures used in DeepLab2.

```mermaid
flowchart TD
    subgraph "DeepLabFamilyLoss Components"
        MainLoss["DeepLabFamilyLoss"]
        
        subgraph "Single-Term Losses"
            SemanticLoss["Semantic Loss<br>softmax_cross_entropy"]
            CenterLoss["Center Loss<br>mse"]
            RegressionLoss["Regression Loss<br>l1"]
            MotionLoss["Motion Loss<br>l1"]
            NextRegressionLoss["Next Regression Loss<br>l1"]
            DepthLoss["Depth Loss<br>depth_loss"]
        end
        
        subgraph "Multi-Term Losses"
            PQStyleLoss["PQ-Style Loss"]
            MaskIdLoss["Mask ID Cross Entropy Loss"]
            InstanceDiscriminationLoss["Instance Discrimination Loss"]
        end
        
        MainLoss --> SemanticLoss
        MainLoss --> CenterLoss
        MainLoss --> RegressionLoss
        MainLoss --> MotionLoss
        MainLoss --> NextRegressionLoss
        MainLoss --> DepthLoss
        MainLoss --> PQStyleLoss
        MainLoss --> MaskIdLoss
        MainLoss --> InstanceDiscriminationLoss
    end
```

The loss functions are configured through the `LossOptions` protocol buffer, which allows selecting which losses to use and their relative weights.

### Loss Types

DeepLab2 supports several loss functions:

| Loss Type | Purpose | Options |
|-----------|---------|---------|
| Semantic Loss | Pixel-wise classification | softmax_cross_entropy |
| Center Loss | Instance center prediction | mse |
| Regression Loss | Offset regression | l1 |
| Motion Loss | Frame-to-frame motion | l1 |
| Next Regression Loss | Next frame prediction | l1 |
| PQ-Style Loss | Panoptic quality optimization | - |
| Mask ID Cross Entropy Loss | Mask assignment | - |
| Instance Discrimination Loss | Instance feature learning | - |
| Depth Loss | Depth estimation | depth_loss |

Sources: [model/loss/loss_builder.py:81-262]()

## Optimizers

DeepLab2 supports various optimizers with configurable learning rate schedules. The primary optimizers available are:

1. **Adam**: Default optimizer with configurable learning rate.
2. **SGD**: With momentum (default 0.9).
3. **AdamWeightDecay**: Adam with L2 weight decay that correctly handles Adam's m and v parameters.

```mermaid
flowchart TD
    subgraph "Optimizer Creation and Configuration"
        Config["SolverOptions"]
        LRScheduler["Learning Rate Scheduler<br>(Poly, Cosine)"]
        Warmup["Warmup Scheduler<br>(Linear)"]
        OptimizerFactory["_create_optimizer()"]
        
        subgraph "Optimizers"
            Adam["Adam"]
            SGD["SGD"]
            AdamW["AdamWeightDecay"]
        end
        
        Config --> OptimizerFactory
        OptimizerFactory --> LRScheduler
        LRScheduler --> Warmup
        OptimizerFactory --> Adam
        OptimizerFactory --> SGD
        OptimizerFactory --> AdamW
    end
```

### Learning Rate Schedules

DeepLab2 supports the following learning rate schedules:

1. **Polynomial Decay**: Gradually decreases the learning rate according to a polynomial function.
2. **Cosine Decay**: Decreases the learning rate following a cosine function.
3. **Warmup**: Linearly increases the learning rate from 0 to the initial value over a specified number of steps.

Sources: [trainer/trainer.py:29-85](), [trainer/trainer_utils.py:23-57](), [trainer/trainer_utils.py:60-180]()

## Distributed Training

DeepLab2 supports distributed training across multiple GPUs or TPUs using TensorFlow's distribution strategies. The training system automatically handles data sharding, gradient aggregation, and synchronization.

```mermaid
flowchart TD
    subgraph "Distributed Training"
        Strategy["Distribution Strategy<br>(TPU, MirroredStrategy)"]
        Dataset["Distributed Dataset"]
        Trainer["Trainer"]
        ReplicaExecution["Replica Execution"]
        GradientAggregation["Gradient Aggregation"]
        
        Strategy --> Dataset
        Strategy --> Trainer
        Trainer --> ReplicaExecution
        ReplicaExecution --> GradientAggregation
        GradientAggregation --> Trainer
    end
```

The training system scales the loss by the number of replicas to ensure gradient consistency across different distribution setups.

Sources: [trainer/train_lib.py:107-108](), [trainer/trainer.py:212-216]()

## Checkpoint Management

DeepLab2 uses TensorFlow's checkpoint system to save and restore model states during training. The checkpoint manager handles:

1. Saving model weights at regular intervals
2. Restoring from previous checkpoints
3. Managing the number of checkpoints to keep
4. Loading pre-trained weights for initialization

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        CheckpointDict["Checkpoint Dictionary<br>(Model, Optimizers, Global Step)"]
        InitDict["Initialization Dictionary<br>(Pre-trained Weights)"]
        CheckpointManager["CheckpointManager"]
        ModelDir["Model Directory"]
        
        CheckpointDict --> CheckpointManager
        InitDict --> CheckpointManager
        CheckpointManager --> ModelDir
        ModelDir --> CheckpointManager
    end
```

The training system allows fine-grained control over which parts of a pre-trained model to restore, such as separately controlling whether to restore the semantic and instance segmentation heads.

Sources: [trainer/train_lib.py:157-184]()

## Training Execution

The training execution is handled by the `run_experiment` function, which sets up the distribution strategy, creates the dataset, initializes the model and trainer, and starts the training process according to the specified mode (train, train_and_eval, eval, continuous_eval).

```mermaid
flowchart TD
    subgraph "Training Execution Flow"
        Config["ExperimentOptions"]
        RunExperiment["run_experiment()"]
        Strategy["Distribution Strategy"]
        DeeplabModel["create_deeplab_model()"]
        LossLayer["DeepLabFamilyLoss"]
        TrainerObj["Trainer"]
        Controller["orbit.Controller"]
        CheckpointMgr["CheckpointManager"]
        
        Config --> RunExperiment
        RunExperiment --> Strategy
        RunExperiment --> DeeplabModel
        RunExperiment --> LossLayer
        Strategy --> TrainerObj
        DeeplabModel --> TrainerObj
        LossLayer --> TrainerObj
        TrainerObj --> Controller
        CheckpointMgr --> Controller
        Controller --> |"Execute Training"| TrainerObj
    end
```

Sources: [trainer/train_lib.py:84-225]()

## Customizing Training

To customize training in DeepLab2, you can modify the following aspects:

1. **Loss Functions**: Configure different loss combinations via `LossOptions`.
2. **Optimization Strategy**: Choose different optimizers, learning rates, and schedules via `SolverOptions`.
3. **Training Loop**: Adjust the training steps, checkpointing frequency, and other parameters via `TrainerOptions`.
4. **Model Architecture**: Select different model architectures via `ModelOptions`.

These customizations are made through the configuration protobuf, allowing for flexible training setups without code modifications.

Sources: [trainer.proto:23-110]()

---

