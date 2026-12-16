<!-- source: DeepWiki mcp.deepwiki.com · repo RUCAIBox/RecBole · page 4 Training Module · fetched 2026-11-13 -->

# Training Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/quick_start/quick_start.py](recbole/quick_start/quick_start.py)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/hyper_tuning.py](recbole/trainer/hyper_tuning.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [recbole/utils/__init__.py](recbole/utils/__init__.py)
- [recbole/utils/logger.py](recbole/utils/logger.py)
- [recbole/utils/utils.py](recbole/utils/utils.py)

</details>



This document explains RecBole's Training Module, which is responsible for defining and managing the training process of recommendation models. It covers trainer class hierarchy, training workflow, configuration options, and evaluation during training. For information about specific model implementations, see [Model Module](#3), and for evaluation details, see [Evaluation Module](#5).

## Overview

The Training Module orchestrates the training process for recommendation models. It interfaces with the Data Module to obtain batches of training data, updates model parameters through optimization, performs validation at specified intervals, and handles early stopping and model checkpointing.

```mermaid
flowchart TD
    subgraph "Training Module Core Components"
        A["AbstractTrainer"] --> B["Trainer"]
        B --> C1["KGTrainer"]
        B --> C2["KGATTrainer"]
        B --> C3["PretrainTrainer"]
        B --> C4["TraditionalTrainer"]
        C3 --> D["S3RecTrainer"]
    end

    subgraph "External Components"
        E["Config"] --> B
        F["Dataset/DataLoader"] --> B
        G["Model"] --> B
        B --> H["Evaluator"]
        B --> I["Checkpoint Files"]
    end
```

Sources: [recbole/trainer/trainer.py:50-95](). [recbole/trainer/trainer.py:96-673](). [recbole/trainer/trainer.py:674-742](). [recbole/trainer/trainer.py:743-805](). [recbole/trainer/trainer.py:806-836](). [recbole/trainer/trainer.py:871-879]().

## Trainer Classes Hierarchy

The trainer classes follow a clear hierarchy, with each specialized trainer extending the base functionality for specific recommendation model types:

- **AbstractTrainer**: The base abstract class defining the core interface methods `fit()` and `evaluate()`.
- **Trainer**: The main implementation for general recommendation models.
- **Specialized Trainers**:
  - **KGTrainer**: For knowledge graph-based recommendation models.
  - **KGATTrainer**: Specifically for the KGAT (Knowledge Graph Attention Network) model.
  - **PretrainTrainer**: For models requiring pre-training and fine-tuning.
  - **S3RecTrainer**: For S3Rec (Self-Supervised Learning for Sequential Recommendation).
  - **TraditionalTrainer**: For traditional models like Pop, ItemKNN.
  - **DecisionTreeTrainer**: For decision tree models.

Sources: [recbole/trainer/trainer.py:51-93](). [recbole/trainer/trainer.py:96-673](). [recbole/trainer/trainer.py:674-742](). [recbole/trainer/trainer.py:743-805](). [recbole/trainer/trainer.py:806-835](). [recbole/trainer/trainer.py:871-879](). [recbole/trainer/trainer.py:880-918]().

## Training Process

The training process in RecBole follows a standard workflow which includes initialization, epoch-level training, validation, and early stopping:

```mermaid
sequenceDiagram
    participant User
    participant QuickStart
    participant Config
    participant Trainer
    participant Model
    participant DataLoader
    participant Evaluator
    
    User->>QuickStart: run()
    QuickStart->>Config: initialize
    QuickStart->>DataLoader: load train_data, valid_data
    QuickStart->>Model: initialize
    QuickStart->>Trainer: get_trainer(model_type, model)(config, model)
    QuickStart->>Trainer: fit(train_data, valid_data)
    
    loop For each epoch until early stopping
        Trainer->>DataLoader: Get batch
        DataLoader->>Trainer: batch data
        Trainer->>Model: calculate_loss(batch)
        Model->>Trainer: loss
        Trainer->>Model: Update parameters
        
        alt Evaluation step (every eval_step epochs)
            Trainer->>Evaluator: evaluate on validation data
            Evaluator->>Trainer: validation metrics
            Trainer->>Trainer: early_stopping check
        end
    end
    
    Trainer->>QuickStart: best_valid_score, best_valid_result
    QuickStart->>Trainer: evaluate(test_data)
    Trainer->>Evaluator: evaluate test data
    Evaluator->>Trainer: test metrics
    Trainer->>QuickStart: test_result
    QuickStart->>User: final results
```

Sources: [recbole/trainer/trainer.py:203-270](). [recbole/trainer/trainer.py:404-519](). [recbole/quick_start/quick_start.py:145-171]().

### Initialization

When a trainer is initialized, it sets up the following components:

1. Configuration parameters (learning rate, optimizer, batch size, etc.)
2. TensorBoard and WandB loggers for tracking experiments
3. Device configuration (CPU/GPU)
4. Evaluation metrics and collectors
5. Optimization setup (optimizer, learning rate, weight decay)

```python
def __init__(self, config, model):
    # Initialize config and model
    # Set up loggers, optimizers, and evaluation components
    # Configure training parameters
```

Sources: [recbole/trainer/trainer.py:111-146]().

### Training Loop

The `fit()` method is the main entry point for training. It:

1. Iterates through the specified number of epochs
2. Calls `_train_epoch()` to train the model for one epoch
3. Periodically evaluates on the validation set using `_valid_epoch()`
4. Applies early stopping based on validation metrics
5. Saves checkpoints of the best model

```python
def fit(self, train_data, valid_data, verbose=True, saved=True, show_progress=False):
    # Training loop over epochs
    # Periodic validation and early stopping
    # Model checkpointing
```

Sources: [recbole/trainer/trainer.py:404-519]().

### Epoch Training

The `_train_epoch()` method handles the training process for a single epoch:

1. Sets the model to training mode
2. Iterates through batches from the dataloader
3. Performs forward pass to calculate loss
4. Applies backward pass to compute gradients
5. Updates model parameters via optimizer
6. Optional gradient clipping

```python
def _train_epoch(self, train_data, epoch_idx, loss_func=None, show_progress=False):
    # Set model to training mode
    # Iterate through batches
    # Calculate loss, backpropagate, and update parameters
```

Sources: [recbole/trainer/trainer.py:203-270]().

### Evaluation During Training

At specified intervals (`eval_step`), the model is evaluated on the validation set:

1. `_valid_epoch()` is called to evaluate on validation data
2. Metrics are calculated and logged
3. Early stopping is checked based on the validation metric
4. If performance improves, the best model is saved

Sources: [recbole/trainer/trainer.py:272-287](). [recbole/trainer/trainer.py:462-516]().

## Configuration Options

The Training Module is highly configurable with the following key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `learner` | Optimizer type (adam, sgd, etc.) | adam |
| `learning_rate` | Learning rate for optimization | 0.001 |
| `epochs` | Maximum number of training epochs | 300 |
| `train_batch_size` | Batch size for training | 2048 |
| `eval_step` | Number of epochs between evaluations | 1 |
| `stopping_step` | Patience for early stopping | 10 |
| `clip_grad_norm` | Settings for gradient clipping | None |
| `weight_decay` | L2 regularization weight | 0.0 |
| `valid_metric` | Metric used for validation | MRR@10 |
| `enable_amp` | Enable automatic mixed precision | False |
| `checkpoint_dir` | Directory to save model checkpoints | saved/ |

Sources: [recbole/properties/overall.yaml:19-38](). [recbole/trainer/trainer.py:111-146]().

## Optimization

The Training Module supports various optimizers through the `_build_optimizer()` method:

- **Adam**: Standard adaptive optimizer
- **AdamW**: Adam with correct weight decay
- **SGD**: Stochastic Gradient Descent
- **Adagrad**: Adaptive gradient optimizer
- **RMSprop**: Root Mean Square Propagation
- **SparseAdam**: Adam variant for sparse gradients

```python
def _build_optimizer(self, **kwargs):
    # Build optimizer based on configuration
    # Handle different optimizer types
```

Sources: [recbole/trainer/trainer.py:148-201]().

## Evaluation

The `evaluate()` method is used to evaluate the model on test data after training:

1. Loads the best model checkpoint if specified
2. Sets the model to evaluation mode
3. Handles both full-sort evaluation and negative sampling evaluation
4. Collects metrics through the evaluator
5. Returns a dictionary of evaluation results

```python
def evaluate(self, eval_data, load_best_model=True, model_file=None, show_progress=False):
    # Load best model if specified
    # Evaluate model on provided data
    # Return evaluation metrics
```

Sources: [recbole/trainer/trainer.py:561-629]().

## Specialized Trainers

RecBole provides specialized trainers for different types of recommendation models:

### KGTrainer

Designed for knowledge-aware recommendation methods, which need to train both recommendation and knowledge graph tasks.

```python
def _train_epoch(self, train_data, epoch_idx, loss_func=None, show_progress=False):
    # Alternates between recommendation and knowledge graph training
```

Sources: [recbole/trainer/trainer.py:674-710]().

### PretrainTrainer

For models requiring pre-training followed by fine-tuning (like S3Rec).

```python
def pretrain(self, train_data, verbose=True, show_progress=False):
    # Pre-training process
    # Save pre-trained checkpoints
```

Sources: [recbole/trainer/trainer.py:773-805]().

### TraditionalTrainer

For traditional models like popularity-based and item-KNN methods, which may not require iterative training.

```python
def __init__(self, config, model):
    # Set epochs to 1 for memory-based models
```

Sources: [recbole/trainer/trainer.py:872-877]().

## Training Output and Visualization

RecBole supports various methods for tracking training progress:

1. **Console Logging**: Detailed logs of training loss and evaluation metrics
2. **TensorBoard**: Integration for visualizing training curves
3. **Weights & Biases**: Optional integration for experiment tracking
4. **Checkpoint Files**: Saved model states for later use

```python
def _add_train_loss_to_tensorboard(self, epoch_idx, losses, tag="Loss/Train"):
    # Log training losses to TensorBoard
```

Sources: [recbole/trainer/trainer.py:366-371](). [recbole/trainer/trainer.py:348-364](). [recbole/trainer/trainer.py:400-402]().

## Checkpoint Management

The Training Module provides functions for saving and loading model checkpoints:

```python
def _save_checkpoint(self, epoch, verbose=True, **kwargs):
    # Save model state, optimizer state, and training progress
```

```python
def resume_checkpoint(self, resume_file):
    # Load model from checkpoint and resume training
```

Sources: [recbole/trainer/trainer.py:289-313](). [recbole/trainer/trainer.py:314-342]().

## Early Stopping

Early stopping is implemented to prevent overfitting:

```mermaid
flowchart TD
    A["Evaluate model on validation data"] --> B["Calculate validation metric"]
    B --> C{"Is metric better than best?"}
    C -->|Yes| D["Update best metric"]
    C -->|No| E["Increment patience counter"]
    D --> F["Reset patience counter"]
    D --> G["Save best model"]
    E --> H{"Patience > stopping_step?"}
    H -->|Yes| I["Stop training"]
    H -->|No| J["Continue training"]
    F --> J
    G --> J
```

The early stopping mechanism is implemented in the `early_stopping()` function, which tracks:
- Current validation score
- Best validation score
- Number of epochs without improvement
- Whether to stop training based on patience

Sources: [recbole/utils/utils.py:113-154](). [recbole/trainer/trainer.py:462-516]().

## Integration with Hyperparameter Tuning

The Training Module integrates with hyperparameter tuning through the `HyperTuning` class:

```python
def objective_function(config_dict=None, config_file_list=None, saved=True):
    # Initialize config, dataset, model, trainer
    # Train and evaluate model
    # Return metrics for optimization
```

Sources: [recbole/trainer/hyper_tuning.py:158-230](). [recbole/quick_start/quick_start.py:196-230]().

## Usage Example

The Training Module is typically used through the `run_recbole()` function in the Quick Start module:

```python
def run_recbole(model=None, dataset=None, config_file_list=None, config_dict=None, saved=True):
    # Initialize config, dataset, model
    # Get appropriate trainer for model type
    # Train and evaluate model
    # Return results
```

Sources: [recbole/quick_start/quick_start.py:95-179]().

## Integration with Other Modules

The Training Module is a central component in RecBole that connects with several other modules:

```mermaid
flowchart LR
    subgraph "Data Module"
        A1["Dataset"]
        A2["DataLoader"]
    end
    
    subgraph "Configuration Module"
        B["Config"]
    end
    
    subgraph "Model Module"
        C["Recommendation Models"]
    end
    
    subgraph "Training Module"
        D1["AbstractTrainer"]
        D2["Trainer"]
        D3["Specialized Trainers"]
    end
    
    subgraph "Evaluation Module"
        E1["Evaluator"]
        E2["Metrics"]
    end
    
    A1 --> A2
    A2 --> D2
    B --> D2
    C --> D2
    D2 --> E1
    D1 --> D2
    D2 --> D3
```

Sources: [recbole/quick_start/quick_start.py:95-179](). [recbole/utils/utils.py:88-111]().

### Data Module Integration

The Training Module receives data through DataLoader instances:

- `TrainDataLoader`: Provides batches for training with negative sampling
- `FullSortEvalDataLoader` or `NegSampleEvalDataLoader`: For evaluation

Sources: [recbole/data/dataloader/general_dataloader.py:26-71](). [recbole/data/dataloader/general_dataloader.py:184-289]().

### Model Module Integration

The Training Module works with models through a common interface:
- Calls `calculate_loss()` for forward pass during training
- Calls `predict()` or `full_sort_predict()` during evaluation

Sources: [recbole/trainer/trainer.py:203-270](). [recbole/trainer/trainer.py:521-540]().

### Evaluation Module Integration

The Training Module uses the Evaluation Module to compute metrics:
- Uses `Evaluator` to compute evaluation metrics
- Uses `Collector` to gather necessary data for evaluation

Sources: [recbole/trainer/trainer.py:143-146](). [recbole/trainer/trainer.py:561-629]().

## Summary

The Training Module is a critical component in RecBole that provides:

1. A flexible framework for training various recommendation models
2. Support for different optimization algorithms and techniques
3. Periodic evaluation and early stopping mechanism
4. Checkpointing for saving and resuming training
5. Integration with logging and visualization tools
6. Specialized trainers for different types of recommendation models

By understanding this module, you can effectively train and tune recommendation models in RecBole.

Sources: [recbole/trainer/trainer.py:96-673](). [recbole/quick_start/quick_start.py:95-179]().

---

