<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/models · page 2 Core Training Framework · fetched 2026-11-19 -->

# Core Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/core/base_task.py](official/core/base_task.py)
- [official/core/base_trainer.py](official/core/base_trainer.py)
- [official/core/base_trainer_test.py](official/core/base_trainer_test.py)
- [official/core/config_definitions.py](official/core/config_definitions.py)
- [official/core/exp_factory.py](official/core/exp_factory.py)
- [official/core/input_reader.py](official/core/input_reader.py)
- [official/core/registry.py](official/core/registry.py)
- [official/core/registry_test.py](official/core/registry_test.py)
- [official/core/task_factory.py](official/core/task_factory.py)
- [official/core/train_lib.py](official/core/train_lib.py)
- [official/core/train_lib_test.py](official/core/train_lib_test.py)
- [official/core/train_utils.py](official/core/train_utils.py)
- [official/core/train_utils_test.py](official/core/train_utils_test.py)
- [official/modeling/hyperparams/base_config.py](official/modeling/hyperparams/base_config.py)
- [official/modeling/hyperparams/base_config_test.py](official/modeling/hyperparams/base_config_test.py)
- [official/projects/basnet/configs/basnet.py](official/projects/basnet/configs/basnet.py)
- [official/projects/deepmac_maskrcnn/configs/deep_mask_head_rcnn.py](official/projects/deepmac_maskrcnn/configs/deep_mask_head_rcnn.py)
- [official/projects/labse/config_labse.py](official/projects/labse/config_labse.py)
- [official/utils/testing/mock_task.py](official/utils/testing/mock_task.py)
- [official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml](official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml)
- [official/vision/dataloaders/input_reader.py](official/vision/dataloaders/input_reader.py)

</details>



The Core Training Framework provides the foundational training infrastructure used across all official models in the TensorFlow Model Garden. It defines standardized abstractions for tasks, trainers, data pipelines, and configuration management that enable consistent experiment setup and execution across NLP, computer vision, and recommendation domains.

The framework consists of four main subsystems documented in the following sections:
- **Task and Trainer Architecture** (page 2.1): The `Task` and `Trainer` abstractions that define model building, training steps, and evaluation procedures
- **Data Input Pipeline** (page 2.2): The `InputReader` class and data loading infrastructure
- **Orbit Training Library** (page 2.3): Integration with the Orbit training loop framework
- **Configuration System** (page 2.4): The hierarchical configuration framework for experiment definition

## Architecture Overview

The Core Training Framework consists of five primary components that work together to enable distributed model training:

**High-Level Component Architecture**

```mermaid
graph TB
    subgraph "Experiment Orchestration"
        OrbitExperimentRunner["OrbitExperimentRunner<br/>(train_lib.py)"]
        OrbitController["orbit.Controller"]
    end
    
    subgraph "Training Execution"
        Trainer["Trainer<br/>(base_trainer.py)"]
        Task["Task<br/>(base_task.py)"]
    end
    
    subgraph "Model & Data"
        Model["tf_keras.Model"]
        InputReader["InputReader<br/>(input_reader.py)"]
        Dataset["tf.data.Dataset"]
    end
    
    subgraph "Configuration"
        ExperimentConfig["ExperimentConfig"]
        TaskConfig["TaskConfig"]
        TrainerConfig["TrainerConfig"]
        DataConfig["DataConfig"]
    end
    
    ExperimentConfig --> TaskConfig
    ExperimentConfig --> TrainerConfig
    TaskConfig --> DataConfig
    
    OrbitExperimentRunner --> OrbitController
    OrbitExperimentRunner --> Trainer
    OrbitExperimentRunner --> ExperimentConfig
    
    OrbitController --> Trainer
    Trainer --> Task
    
    Task --> Model
    Task --> InputReader
    InputReader --> Dataset
    InputReader --> DataConfig
    
    Dataset --> Trainer
```

Sources: [official/core/train_lib.py:34-305](), [official/core/base_trainer.py:137-499](), [official/core/base_task.py:34-361](), [official/core/input_reader.py:214-600]()

## Core Components

### Task Abstraction

The `Task` class [official/core/base_task.py:34-361]() defines the interface for model training and evaluation. Each domain-specific task (NLP, vision, recommendation) implements this base class to provide:

- `build_inputs()`: Creates tf.data.Dataset for training/validation
- `build_model()`: Constructs the model architecture
- `build_losses()`: Computes total loss from model outputs
- `train_step()` / `validation_step()`: Defines forward/backward pass logic
- `build_metrics()`: Specifies metrics for tracking

See **Task and Trainer Architecture** (page 2.1) for detailed information on the task interface and training procedures.

Sources: [official/core/base_task.py:34-361]()

### Trainer

The `Trainer` class [official/core/base_trainer.py:137-499]() manages the training loop execution and integrates with the Orbit library. It handles:

- Distributed training across multiple devices/workers
- Checkpoint management and model state persistence  
- Metrics aggregation and logging
- Exponential moving average (EMA) of model weights
- Mixed precision training support

The trainer delegates the actual training logic to the task while managing infrastructure concerns.

See **Task and Trainer Architecture** (page 2.1) for implementation details.

Sources: [official/core/base_trainer.py:137-499]()

### Data Input Pipeline

The `InputReader` class [official/core/input_reader.py:214-600]() provides a unified interface for constructing tf.data pipelines from various sources:

- File-based inputs (TFRecord, CSV, etc.)
- TensorFlow Datasets (TFDS)
- tf.data service for distributed data loading
- Custom data mixing and sampling strategies

The input reader handles file matching, sharding, decoding, parsing, batching, and prefetching based on `DataConfig` settings.

See **Data Input Pipeline** (page 2.2) for the complete data loading infrastructure.

Sources: [official/core/input_reader.py:214-600]()

### Configuration System

The configuration system uses dataclass-based hierarchical configs built on `base_config.Config` [official/modeling/hyperparams/base_config.py:71-359](). The top-level `ExperimentConfig` [official/core/config_definitions.py:308-313]() contains:

- `TaskConfig`: Model architecture, data paths, losses, task parameters
- `TrainerConfig`: Training steps, validation intervals, optimization settings
- `RuntimeConfig`: Distribution strategy, mixed precision, hardware settings

Configurations can be defined in Python, loaded from YAML files, and overridden via command-line parameters.

See **Configuration System** (page 2.4) for the configuration framework details.

Sources: [official/core/config_definitions.py:27-313](), [official/modeling/hyperparams/base_config.py:71-359]()

### Orbit Integration  

The framework integrates with the Orbit training library through the `OrbitExperimentRunner` [official/core/train_lib.py:34-305]() and `orbit.Controller`. Orbit provides:

- Standardized training/evaluation loop execution
- Checkpoint management and recovery
- Summary writing and metrics tracking
- Support for custom training actions

The `Trainer` class implements Orbit's `StandardTrainer` and `StandardEvaluator` interfaces to enable this integration.

See **Orbit Training Library** (page 2.3) for Orbit integration details.

Sources: [official/core/train_lib.py:34-305]()

## Training Workflow

The typical training workflow involves several stages from configuration to model checkpointing:

**Experiment Execution Flow**

```mermaid
graph TB
    subgraph "1. Configuration"
        ParseConfig["parse_configuration()<br/>(train_utils.py)"]
        ExpConfig["ExperimentConfig"]
    end
    
    subgraph "2. Setup"
        CreateTask["task_factory.get_task()"]
        Task["Task instance"]
        CreateTrainer["train_utils.create_trainer()"]
        Trainer["Trainer instance"]
    end
    
    subgraph "3. Orchestration"
        CreateRunner["OrbitExperimentRunner()"]
        BuildController["_build_controller()"]
        Controller["orbit.Controller"]
    end
    
    subgraph "4. Execution"
        TrainLoop["controller.train()"]
        EvalLoop["controller.evaluate()"]
        TrainSteps["Trainer.train_step()"]
        EvalSteps["Trainer.eval_step()"]
    end
    
    subgraph "5. Persistence"
        Checkpoints["CheckpointManager.save()"]
        BestExport["BestCheckpointExporter"]
        Summaries["SummaryWriter"]
    end
    
    ParseConfig --> ExpConfig
    ExpConfig --> CreateTask
    CreateTask --> Task
    Task --> CreateTrainer
    CreateTrainer --> Trainer
    
    Trainer --> CreateRunner
    CreateRunner --> BuildController
    BuildController --> Controller
    
    Controller --> TrainLoop
    Controller --> EvalLoop
    TrainLoop --> TrainSteps
    EvalLoop --> EvalSteps
    
    TrainLoop --> Checkpoints
    EvalLoop --> BestExport
    TrainSteps --> Summaries
    EvalSteps --> Summaries
```

Sources: [official/core/train_lib.py:307-371](), [official/core/train_utils.py:266-284](), [official/core/base_trainer.py:383-499]()

### Execution Modes

The `OrbitExperimentRunner.run()` method [official/core/train_lib.py:253-304]() supports multiple execution modes:

| Mode | Description | Controller Method |
|------|-------------|------------------|
| `train` | Training only, no evaluation | `controller.train(steps)` |
| `eval` | Evaluation only on existing checkpoint | `controller.evaluate(steps)` |
| `train_and_eval` | Interleaved training and validation | `controller.train_and_evaluate()` |
| `continuous_eval` | Continuous evaluation of new checkpoints | `controller.evaluate_continuously()` |
| `train_and_post_eval` | Training followed by final evaluation | `controller.train()` + `controller.evaluate()` |

### Checkpoint Management

Checkpoints are managed through two mechanisms:

1. **Regular Checkpoints**: `tf.train.CheckpointManager` [official/core/train_lib.py:182-191]() saves periodic checkpoints based on `checkpoint_interval`
2. **Best Checkpoints**: `BestCheckpointExporter` [official/core/train_utils.py:133-242]() tracks the best model based on validation metrics and exports it separately

Sources: [official/core/train_lib.py:162-252](), [official/core/train_utils.py:113-242]()

## Task and Model Registration

The framework provides registration patterns for experiments and tasks to enable command-line experiment selection and automatic task instantiation.

### Experiment Registration

Experiments are registered through the factory system using the `@exp_factory.register_config_factory()` decorator [official/core/exp_factory.py:24-32]():

```python
@exp_factory.register_config_factory('my_experiment')
def my_experiment() -> cfg.ExperimentConfig:
    return cfg.ExperimentConfig(
        task=MyTaskConfig(),
        trainer=cfg.TrainerConfig()
    )
```

This enables experiments to be specified via command-line: `--experiment=my_experiment`

### Task Registration

Tasks are bound to their configuration classes using the `@base_config.bind()` decorator [official/core/task_factory.py:23-55]():

```python
@dataclasses.dataclass
class MyTaskConfig(cfg.TaskConfig):
    # Task-specific fields
    pass

@base_config.bind(MyTaskConfig)
class MyTask(base_task.Task):
    # Task implementation
    pass
```

The task factory [official/core/task_factory.py:58-70]() uses this binding to automatically instantiate the correct task class from a config instance.

Sources: [official/core/exp_factory.py:24-32](), [official/core/task_factory.py:23-70](), [official/projects/basnet/configs/basnet.py:80-90]()

## Usage Example

A typical training script follows this pattern:

**Configuration and Parsing**

```python
# Parse configuration from command-line flags
params = train_utils.parse_configuration(FLAGS)

# Or build configuration programmatically
params = exp_factory.get_exp_config('my_experiment')
params.override({'task.train_data.input_path': 'gs://...'})
```

**Task and Training Setup**

```python
# Create distribution strategy
strategy = tf.distribute.MirroredStrategy()

with strategy.scope():
    # Instantiate task from configuration
    task = task_factory.get_task(params.task, logging_dir=model_dir)
    
    # Run experiment
    model, eval_logs = train_lib.run_experiment(
        distribution_strategy=strategy,
        task=task,
        mode='train_and_eval',
        params=params,
        model_dir=model_dir
    )
```

The `run_experiment()` function [official/core/train_lib.py:307-371]() creates the `OrbitExperimentRunner` and executes the specified training mode.

Sources: [official/core/train_lib.py:307-371](), [official/core/train_utils.py:377-391](), [official/core/task_factory.py:58-63]()

## Configuration Management

Configurations support multiple override mechanisms:

**YAML Configuration Files**

```yaml
# config.yaml
task:
  model:
    num_layers: 12
  train_data:
    global_batch_size: 256
trainer:
  train_steps: 100000
```

**Command-Line Overrides**

```bash
python train.py \
  --experiment=my_experiment \
  --config_file=config.yaml \
  --params_override="task.train_data.input_path=gs://my-data,trainer.train_steps=50000"
```

The `ExperimentParser` [official/core/train_utils.py:300-375]() handles the configuration parsing and override precedence.

Sources: [official/core/train_utils.py:300-391]()

## Integration Patterns

The core framework provides several integration patterns that enable domain-specific customization while maintaining consistency across the codebase.

| Pattern | Purpose | Implementation | Examples |
|---------|---------|----------------|----------|
| Configuration Factory | Register experiment configs | `@exp_factory.register_config_factory()` | [official/projects/basnet/configs/basnet.py:80-90]() |
| Task Registration | Bind tasks to config classes | `@base_config.bind(ConfigClass)` | [official/utils/testing/mock_task.py:45-46]() |
| Custom Input Readers | Domain-specific data processing | Inherit from `InputReader` | [official/vision/dataloaders/input_reader.py:124-252]() |
| Trainer Customization | Override training behavior | Subclass `Trainer` or use `trainer_cls` parameter | [official/core/train_utils.py:272]() |

**Configuration Extension Pattern**

Domain-specific configurations extend the base configuration classes:

```python
@dataclasses.dataclass
class CustomDataConfig(cfg.DataConfig):
    custom_field: int = 42
    
@dataclasses.dataclass  
class CustomTaskConfig(cfg.TaskConfig):
    train_data: CustomDataConfig = dataclasses.field(default_factory=CustomDataConfig)
```

**Experiment Registration Pattern**

Experiments are registered through the factory system:

```python
@exp_factory.register_config_factory('custom_experiment')
def custom_experiment() -> cfg.ExperimentConfig:
    return cfg.ExperimentConfig(
        task=CustomTaskConfig(),
        trainer=cfg.TrainerConfig()
    )
```

This enables command-line experiment selection via `--experiment=custom_experiment`.

Sources: [official/core/exp_factory.py:24-32](), [official/core/task_factory.py:23-70](), [official/projects/basnet/configs/basnet.py:80-161]()

---

