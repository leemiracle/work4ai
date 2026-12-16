<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/t5x · page 3 Training System · fetched 2026-11-24 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/metrics.py](t5x/metrics.py)
- [t5x/metrics_test.py](t5x/metrics_test.py)
- [t5x/trainer.py](t5x/trainer.py)
- [t5x/trainer_test.py](t5x/trainer_test.py)

</details>



The T5X Training System provides the infrastructure for training and evaluating transformer models efficiently on accelerator hardware (TPUs/GPUs). It manages the training loop, evaluation, metrics collection, checkpointing coordination, and partitioning of computation across devices.

For information about models, see [Models](#4), and for details about partitioning, see [Partitioning](#6.1).

## System Overview

The training system in T5X consists of several cooperating components that work together to enable efficient model training.

```mermaid
graph TD
    subgraph "Core Components"
        BT["BaseTrainer<br>Abstract trainer interface"]
        T["Trainer<br>Implementation with microbatching"]
        MM["MetricsManager<br>Metrics collection/reporting"]
        WMC["WeightMetricsComputer<br>Weight statistics tracking"]
    end
    
    subgraph "Training Functions"
        AGM["accumulate_grads_microbatched<br>Computes/accumulates gradients"]
        AG["apply_grads<br>Updates model weights"]
        ES["eval_step<br>Evaluates model on batch"]
        TWL["train_with_lr<br>Main training function"]
    end
    
    subgraph "Training Actions"
        BA["BaseAction<br>Action interface"]
        ESA["EarlyStoppingAction<br>Stops on plateau"]
        TON["TerminateOnNanAction<br>Stops on NaN"]
    end
    
    subgraph "External Components"
        Model["BaseModel<br>Model implementation"]
        TS["TrainState<br>Parameters & optimizer state"]
        Part["Partitioner<br>Computation distribution"]
        Data["Dataset Iterator<br>Training data"]
    end
    
    BT --> T
    T --> AGM
    T --> AG
    T --> ES
    T --> TWL
    T --> MM
    T --> WMC
    
    BA --> ESA
    BA --> TON
    
    Model --> T
    TS --> T
    Part --> T
    Data --> T
```

Sources: [t5x/trainer.py:15-18](), [t5x/trainer.py:450-480](), [t5x/trainer.py:969-1003]()

## Trainer Classes

The training system is built around two main trainer classes:

1. **BaseTrainer** - An abstract base class that defines the training interface
2. **Trainer** - Concrete implementation supporting microbatching and learning rate schedules

```mermaid
classDiagram
    class BaseTrainer {
        <<abstract>>
        +train_state
        +train_metrics_manager: MetricsManager
        +eval_metrics_managers: Dict[str, MetricsManager]
        +train(batch_iter, num_steps, start_step): ArrayMapFuture
        +eval(batch_iters): Mapping[str, Array]
        +compile_train(batch): None
        +compile_eval(batches): None
        #_partitioned_train_step(): PartitionedTrainCallable
        #_partitioned_eval_step(): PartitionedEvalCallable
    }
    
    class Trainer {
        -_learning_rate_fn: LearningRateCallable
        -_num_microbatches: Optional[int]
        -_weight_metrics_computer: Optional[WeightMetricsComputer]
        +_partitioned_train_step(): PartitionedTrainCallable
        +_partitioned_eval_step(): PartitionedEvalCallable
    }
    
    BaseTrainer <|-- Trainer
```

Sources: [t5x/trainer.py:450-523](), [t5x/trainer.py:969-1050]()

### BaseTrainer

`BaseTrainer` is an abstract base class that defines the interface for trainers in T5X. It provides:

- Tracking of train state (model parameters and optimizer state)
- Creation and management of metrics managers
- Common logic for training loop and evaluation
- Abstract methods that subclasses must implement

Key methods:
- `train()`: Runs the training loop for a specified number of steps
- `eval()`: Runs evaluation on provided datasets
- `compile_train()`: Pre-compiles the training step for improved performance
- `compile_eval()`: Pre-compiles the evaluation step
- Abstract methods `_partitioned_train_step` and `_partitioned_eval_step`

Sources: [t5x/trainer.py:450-702]()

### Trainer

`Trainer` is a concrete implementation of `BaseTrainer` that adds:

- Support for gradient accumulation with microbatching
- Learning rate scheduling
- Weight metrics computation

The `Trainer` class implements the abstract methods from `BaseTrainer`:
- `_partitioned_train_step`: Uses `train_with_lr` to execute the training step
- `_partitioned_eval_step`: Uses `eval_step` to execute the evaluation step

Sources: [t5x/trainer.py:969-1052]()

## Training Process

The training process in T5X follows this flow:

```mermaid
flowchart TD
    Start([Begin Training]) --> Init["Initialize Trainer"]
    Init --> CompileOpt["Optionally pre-compile<br>train_step"]
    CompileOpt --> TrainLoop["Start training loop"]
    
    TrainLoop --> GetBatch["Get next batch"]
    GetBatch --> TrainStep["Execute train step:<br>1. Accumulate gradients<br>2. Apply gradients<br>3. Update metrics"]
    
    TrainStep --> CheckDone{"Completed<br>all steps?"}
    CheckDone -->|No| GetBatch
    CheckDone -->|Yes| WriteSummary["Write metrics summary"]
    
    WriteSummary --> End([End Training])
```

Sources: [t5x/trainer.py:537-579](), [t5x/trainer.py:1018-1040]()

### Training Loop

The main training loop is implemented in the `train` method of `BaseTrainer`. For each step, it:

1. Gets the next batch from the data iterator
2. Calls the partitioned train step function
3. Accumulates metrics
4. Writes metric summaries at the end

```python
# Simplified version of the training loop
def train(self, batch_iter, num_steps, start_step=None):
    # Initialize state
    train_state = self.train_state
    metrics = None
    
    # Start timer for metrics
    self.train_metrics_manager.start_duration_timer()
    
    # Main training loop
    for step_num in range(start_step, start_step + num_steps):
        # Get next batch
        batch = next(batch_iter)
        
        # Execute training step
        train_state, metrics_update = train_step_fn(train_state, batch)
        
        # Merge metrics
        metrics = merge_metrics(metrics, metrics_update) if metrics else metrics_update
    
    # Update train state
    self.train_state = train_state
    
    # Write metrics summary
    return self.train_metrics_manager.write_metrics_summary(metrics, step_num, num_steps)
```

Sources: [t5x/trainer.py:537-579]()

### Gradient Accumulation and Application

Training in T5X happens in two main phases:

1. **Gradient Accumulation** - Computes loss and gradients, optionally with microbatching
2. **Gradient Application** - Applies the accumulated gradients to update model weights

#### Gradient Accumulation with Microbatching

T5X supports gradient accumulation with microbatching to efficiently train with larger batches than would fit in memory. This is implemented in `accumulate_grads_microbatched`:

```mermaid
flowchart TD
    Start([Start]) --> CheckMicro{"Using<br>microbatches?"}
    
    CheckMicro -->|No| SingleBatch["Compute gradients<br>on full batch"]
    CheckMicro -->|Yes| SplitBatch["Split batch into<br>microbatches"]
    
    SplitBatch --> InitAccum["Initialize gradient<br>accumulator with zeros"]
    InitAccum --> LoopMicro["For each microbatch"]
    
    LoopMicro --> GetSlice["Get microbatch slice"]
    GetSlice --> ComputeGrad["Compute gradients"]
    ComputeGrad --> AddGrad["Add to accumulator"]
    AddGrad --> MergeMetrics["Merge metrics"]
    MergeMetrics --> NextMicro{"More<br>microbatches?"}
    
    NextMicro -->|Yes| GetSlice
    NextMicro -->|No| EndLoop([Return accumulated<br>gradients and metrics])
    
    SingleBatch --> EndLoop
```

Sources: [t5x/trainer.py:704-852]()

#### Gradient Application

After gradients are accumulated, they are applied to update the model parameters using the `apply_grads` function:

```mermaid
flowchart TD
    Start([Start]) --> ApplyGrad["Apply gradients to<br>optimizer state"]
    ApplyGrad --> AddLR["Add learning rate<br>to metrics"]
    AddLR --> CheckWMC{"Using Weight<br>Metrics Computer?"}
    
    CheckWMC -->|Yes| ComputeWM["Compute weight metrics<br>(RMS, max values, etc.)"]
    CheckWMC -->|No| Skip["Skip weight metrics"]
    
    ComputeWM --> Return([Return updated<br>train state and metrics])
    Skip --> Return
```

Sources: [t5x/trainer.py:855-896]()

## Metrics Management

T5X has a comprehensive metrics system built on top of CLU (Common Loop Utils) metrics.

### MetricsManager

The `MetricsManager` class handles metrics collection, aggregation, and reporting. It:

1. Collects metrics during training and evaluation
2. Aggregates metrics across devices and steps
3. Writes metrics to TensorBoard and logs
4. Tracks timing information for performance metrics

```mermaid
flowchart TD
    subgraph "MetricsManager"
        direction TB
        Timer["_AsyncTimer<br>Tracks durations"] 
        Writer["MetricWriter<br>Writes to TensorBoard"]
        Pool["Thread Pool<br>Async processing"]
    end
    
    MetricIn["Raw metrics<br>from model/trainer"] --> Fetch["Fetch metrics<br>to host"]
    Fetch --> Process["Process metrics:<br>1. Set duration<br>2. Set num_steps"]
    Process --> Compute["Compute final values"]
    Compute --> Write["Write to TensorBoard"]
    
    Timer --> Process
```

Sources: [t5x/trainer.py:290-444]()

### Metric Types

T5X defines several metric types in `metrics.py`:

| Metric Type | Purpose |
|-------------|---------|
| `Sum` | Computes the sum of values |
| `AveragePerStep` | Computes the average per step |
| `Time` | Tracks time-related metrics |
| `TimeRate` | Computes values per unit of time |
| `StepsPerTime` | Computes steps per unit of time |

Sources: [t5x/metrics.py:52-246]()

### Weight Metrics

The `WeightMetricsComputer` class calculates statistics about model weights during training:

- `weight_rms/{param}` - Root mean square of weights
- `weight_gradient_rms/{param}` - RMS of weight gradients
- `weight_update_rms/{param}` - RMS of weight updates
- `weight_max/{param}` - Maximum absolute weight values

These metrics provide insights into model behavior during training.

Sources: [t5x/trainer.py:151-232]()

## Training Actions

T5X supports actions for monitoring and controlling the training process:

```mermaid
classDiagram
    class BaseAction {
        <<abstract>>
        +run(train_state, metrics_by_task): bool
    }
    
    class EarlyStoppingAction {
        -_task: str
        -_metric: str
        -_mode: str
        -_patience: int
        -_atol: float
        -_rtol: float
        -_metric_history: List
        +run(train_state, metrics_by_task): bool
    }
    
    class TerminateOnNanAction {
        -_task: str
        -_metric: str
        +run(train_state, metrics_by_task): bool
    }
    
    BaseAction <|-- EarlyStoppingAction
    BaseAction <|-- TerminateOnNanAction
```

### Action Types

- **EarlyStoppingAction**: Terminates training when a specified metric stops improving
- **TerminateOnNanAction**: Stops training when NaN values are detected in metrics

Sources: [t5x/trainer.py:1076-1284]()

## Usage Example

Here's a simplified example of using the training system:

```python
# Create trainer
trainer = Trainer(
    model=model,
    train_state=train_state,
    partitioner=partitioner,
    eval_names=['validation'],
    summary_dir='/path/to/summaries',
    train_state_axes=train_state_axes,
    rng=jax.random.PRNGKey(seed),
    learning_rate_fn=lr_schedule,
    num_microbatches=8,  # Optional gradient accumulation
)

# Optionally pre-compile for performance
trainer.compile_train(next(train_iter))
trainer.compile_eval({
    'validation': next(validation_iter)
})

# Train
metrics = trainer.train(train_iter, num_steps=1000)

# Evaluate
eval_metrics = trainer.eval({'validation': validation_iter})
```

## Customization

To customize the training process, you can:

1. Subclass `BaseTrainer` and implement your own `_partitioned_train_step` and `_partitioned_eval_step` methods
2. Create custom training actions by subclassing `BaseAction`
3. Implement custom metrics by extending CLU metrics classes

Sources: [t5x/trainer.py:15-20](), [t5x/trainer.py:1076-1095]()

## Integration with Other T5X Components

The training system integrates with other T5X components:

```mermaid
flowchart TD
    subgraph "Training System"
        Trainer["Trainer"]
        MetricsManager["MetricsManager"]
    end
    
    subgraph "Core Components"
        Models["models.BaseModel<br>Model implementation"]
        TrainState["train_state.TrainState<br>Parameters & optimizer"]
        Partitioner["partitioning.Partitioner<br>Device distribution"]
    end
    
    subgraph "Infrastructure"
        Checkpoints["checkpoints.py<br>Model saving/loading"]
        Config["config_utils.py<br>Configuration"]
    end
    
    Trainer --> Models
    Trainer --> TrainState
    Trainer --> Partitioner
    Trainer --> Checkpoints
    Config --> Trainer
    
    MetricsManager --> TensorBoard["TensorBoard<br>Metrics visualization"]
```

Sources: [t5x/trainer.py:458-495]()

---

