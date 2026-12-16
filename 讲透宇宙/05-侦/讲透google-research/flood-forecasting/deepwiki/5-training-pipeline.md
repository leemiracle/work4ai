<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 5 Training Pipeline · fetched 2026-11-24 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.training.rst](docs/source/api/googlehydrology.training.rst)
- [googlehydrology/evaluation/tester.py](googlehydrology/evaluation/tester.py)
- [googlehydrology/training/basetrainer.py](googlehydrology/training/basetrainer.py)
- [googlehydrology/training/train.py](googlehydrology/training/train.py)
- [googlehydrology/utils/errors.py](googlehydrology/utils/errors.py)

</details>



The training pipeline in OpenHydroNet orchestrates the transformation of raw hydrological data into optimized neural network weights. It manages the lifecycle of an experiment, including model initialization, data loading, iterative optimization via backpropagation, validation monitoring, and checkpointing.

The entry point for training is typically the `start_training` function [googlehydrology/training/train.py:19-35](), which instantiates a `BaseTrainer` and executes the training loop.

## Training Lifecycle Overview

The training process follows a structured sequence from CLI invocation to the final model checkpoint.

### 1. Initialization
The `BaseTrainer` is initialized with a `Config` object. During `initialize_training()`, the system sets up the execution environment:
*   **Hardware Selection**: Detects and assigns the `device` (CUDA, MPS, or CPU) [googlehydrology/training/basetrainer.py:104]().
*   **Data Preparation**: Initializes the `Dataset` and `MultimetDataLoader` [googlehydrology/training/basetrainer.py:190-193]().
*   **Model & Optimizer**: Loads the architecture via `get_model` and sets up the optimizer (e.g., Adam) and learning rate schedulers [googlehydrology/training/basetrainer.py:114-121]().
*   **Loss & Regularization**: Configures the primary loss function (e.g., `CMALLoss`) and any additional regularization terms like `ForecastOverlapMSERegularization` [googlehydrology/training/basetrainer.py:122-129]().

### 2. The Training Loop
The core logic resides in `train_and_validate()`. For each epoch, the trainer:
*   Iterates through batches provided by the `MultimetDataLoader`.
*   Performs a forward pass, often using `torch.amp.autocast` for mixed-precision efficiency [googlehydrology/training/basetrainer.py:26]().
*   Computes loss and applies gradient clipping to prevent exploding gradients.
*   Updates model weights via the optimizer.

### 3. Validation and Checkpointing
At the end of each epoch (or a specified frequency), the trainer:
*   Invokes a `BaseTester` to evaluate the model on the validation period [googlehydrology/training/basetrainer.py:130-136]().
*   Logs metrics (NSE, KGE, etc.) and hydrograph plots to TensorBoard via the `Logger` [googlehydrology/training/logger.py:41]().
*   Saves a model checkpoint (`.pt` file) to the run directory.

### Training System Architecture

The diagram below illustrates the relationship between the high-level training components and the specific code entities that implement them.

**Training Component Mapping**
```mermaid
graph TD
    subgraph "CLI / Orchestration"
        RUN["run.py"] -- calls --> START["train.py: start_training()"]
    end

    subgraph "Core Training Logic"
        START -- instantiates --> BT["BaseTrainer (basetrainer.py)"]
        BT -- manages --> LOOP["train_and_validate() loop"]
    end

    subgraph "Optimization & Loss"
        BT -- uses --> LOSS["BaseLoss (loss.py)"]
        BT -- uses --> REG["BaseRegularization (regularization.py)"]
        BT -- uses --> OPT["torch.optim.Optimizer"]
    end

    subgraph "Data & Evaluation"
        BT -- owns --> MDL["MultimetDataLoader"]
        BT -- owns --> VAL["BaseTester (tester.py)"]
        VAL -- logs to --> LOG["Logger (logger.py)"]
    end

    LOOP --> MDL
    LOOP --> LOSS
    LOOP --> REG
    LOOP --> VAL
```
Sources: [googlehydrology/training/train.py:19-35](), [googlehydrology/training/basetrainer.py:49-73](), [googlehydrology/evaluation/tester.py:60-76]()

## Key Subsystems

### BaseTrainer and Training Loop
The `BaseTrainer` is the central coordinator. It handles complex logic such as **Target Noise Augmentation**, where Gaussian noise is added to training targets to improve robustness, and **Fine-tuning**, where specific `module_parts` of a pre-trained model are unfrozen while others remain locked.

For details, see [BaseTrainer and Training Loop](#5.1).

### Loss Functions and Regularization
OpenHydroNet supports both deterministic (MSE) and probabilistic (CMAL) loss functions. The system allows for multi-frequency loss computation and the composition of "Regularization Terms" that are added to the primary loss to enforce physical or structural constraints (e.g., consistency between overlapping forecast windows).

For details, see [Loss Functions and Regularization](#5.2).

### Logging and Experiment Tracking
Reproducibility is managed by the `Logger` class. It captures the full `Config`, the current `git hash`, and any uncommitted `git diff`. During training, it streams scalars to TensorBoard and generates hydrograph visualizations to help researchers monitor model performance in real-time.

For details, see [Logging and Experiment Tracking](#5.3).

## Training Data Flow

This diagram traces how data and gradients flow through the code entities during a single training step.

**Step Execution Data Flow**
```mermaid
graph LR
    subgraph "Data Input"
        BATCH["Batch Tensor"] -- from --> MDL["MultimetDataLoader"]
    end

    subgraph "Forward & Backward"
        MDL -- input --> MODEL["BaseModel.forward()"]
        MODEL -- "pred_y" --> LOSS_OBJ["BaseLoss.calculate_loss()"]
        LOSS_OBJ -- "total_loss" --> BACK["loss.backward()"]
    end

    subgraph "State Update"
        BACK -- gradients --> CLIP["torch.nn.utils.clip_grad_norm_"]
        CLIP --> STEP["Optimizer.step()"]
    end

    subgraph "Monitoring"
        LOSS_OBJ -- "scalars" --> TB["Logger.log_step()"]
    end
```
Sources: [googlehydrology/training/basetrainer.py:138-147](), [googlehydrology/training/basetrainer.py:25-26](), [googlehydrology/training/loss.py:40-51]()

---

