<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/detectron2 · page 4 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_ZOO.md](MODEL_ZOO.md)
- [configs/Detectron1-Comparisons/README.md](configs/Detectron1-Comparisons/README.md)
- [detectron2/config/defaults.py](detectron2/config/defaults.py)
- [detectron2/engine/defaults.py](detectron2/engine/defaults.py)
- [detectron2/engine/hooks.py](detectron2/engine/hooks.py)
- [detectron2/engine/train_loop.py](detectron2/engine/train_loop.py)
- [detectron2/utils/events.py](detectron2/utils/events.py)
- [docs/modules/config.rst](docs/modules/config.rst)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/index.rst](docs/tutorials/index.rst)
- [docs/tutorials/lazyconfigs.md](docs/tutorials/lazyconfigs.md)
- [docs/tutorials/models.md](docs/tutorials/models.md)
- [docs/tutorials/training.md](docs/tutorials/training.md)
- [docs/tutorials/write-models.md](docs/tutorials/write-models.md)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/utils/test_tensorboardx.py](tests/utils/test_tensorboardx.py)

</details>



The training system in Detectron2 provides a comprehensive infrastructure for training computer vision models. It encompasses trainer classes, configuration management, hook-based extensibility, event logging, and distributed training capabilities. The system is designed to handle the complete training lifecycle from initialization through checkpointing and evaluation.

## Overview

Detectron2's training infrastructure is built around several key components that work together to provide a flexible and extensible training framework:

### Core Components

| Component | Key Classes | Purpose |
|-----------|-------------|---------|
| **Trainer Classes** | `TrainerBase`, `SimpleTrainer`, `AMPTrainer`, `DefaultTrainer` | Core training loop execution |
| **Configuration** | `CfgNode`, config defaults in `defaults.py` | Training parameter management |
| **Hook System** | `HookBase`, specific hooks in `hooks.py` | Extensible training behaviors |
| **Event System** | `EventStorage`, `EventWriter` classes | Metric storage and logging |
| **Utilities** | `default_setup`, `default_writers`, `create_ddp_model` | Common training utilities |

### Training Infrastructure Architecture

```mermaid
flowchart TB
    subgraph cfg["Configuration Layer"]
        CfgNode["CfgNode<br>(config/defaults.py)"]
        LazyConfig["LazyConfig"]
    end
    
    subgraph trainers["Trainer Classes"]
        TrainerBase["TrainerBase<br>(train_loop.py:94)"]
        SimpleTrainer["SimpleTrainer<br>(train_loop.py:226)"] 
        AMPTrainer["AMPTrainer<br>(train_loop.py:437)"]
        DefaultTrainer["DefaultTrainer<br>(defaults.py:355)"]
    end
    
    subgraph hooks["Hook System"]
        HookBase["HookBase<br>(train_loop.py:19)"]
        IterationTimer["IterationTimer"]
        LRScheduler["LRScheduler"]
        EvalHook["EvalHook"]
        PeriodicCheckpointer["PeriodicCheckpointer"]
    end
    
    subgraph events["Event System"]
        EventStorage["EventStorage<br>(events.py:321)"]
        CommonMetricPrinter["CommonMetricPrinter"]
        JSONWriter["JSONWriter"]
        TensorboardXWriter["TensorboardXWriter"]
    end
    
    CfgNode --> DefaultTrainer
    TrainerBase --> SimpleTrainer
    SimpleTrainer --> AMPTrainer
    TrainerBase --> DefaultTrainer
    DefaultTrainer --> hooks
    TrainerBase --> HookBase
    HookBase --> hooks
    hooks --> EventStorage
    EventStorage --> events
```

The training system separates concerns into distinct layers, allowing for modular customization while providing sensible defaults for common use cases.

Sources:
- [detectron2/engine/train_loop.py:16-531](detectron2/engine/train_loop.py:16-531)
- [detectron2/engine/defaults.py:50-738](detectron2/engine/defaults.py:50-738)
- [detectron2/utils/events.py:16-557](detectron2/utils/events.py:16-557)
- [detectron2/config/defaults.py:1-657](detectron2/config/defaults.py:1-657)

## Trainer Classes

The training system provides a hierarchy of trainer classes, each building upon the previous to add functionality while maintaining flexibility.

### Trainer Class Hierarchy

```mermaid
classDiagram
    class TrainerBase {
        +iter: int
        +max_iter: int  
        +storage: EventStorage
        +register_hooks(hooks)
        +train(start_iter, max_iter)
        +run_step()
    }
    
    class SimpleTrainer {
        +model: nn.Module
        +data_loader: DataLoader
        +optimizer: Optimizer
        +run_step()
    }
    
    class AMPTrainer {
        +grad_scaler: GradScaler
        +precision: torch.dtype
        +run_step()
    }
    
    class DefaultTrainer {
        +cfg: CfgNode
        +checkpointer: DetectionCheckpointer
        +scheduler: LRScheduler
        +build_model()
        +build_optimizer()
        +build_hooks()
    }
    
    TrainerBase <|-- SimpleTrainer
    SimpleTrainer <|-- AMPTrainer
    TrainerBase <|-- DefaultTrainer
    DefaultTrainer --> SimpleTrainer : uses internally
```

### Key Trainer Responsibilities

| Trainer | File Location | Primary Purpose |
|---------|---------------|-----------------|
| `TrainerBase` | [train_loop.py:94-224](detectron2/engine/train_loop.py:94-224) | Base training loop with hook management |
| `SimpleTrainer` | [train_loop.py:226-435](detectron2/engine/train_loop.py:226-435) | Standard SGD training with loss computation |
| `AMPTrainer` | [train_loop.py:437-531](detectron2/engine/train_loop.py:437-531) | Mixed precision training with `autocast` |
| `DefaultTrainer` | [defaults.py:355-738](detectron2/engine/defaults.py:355-738) | Config-driven training with standard hooks |

### DefaultTrainer Construction Flow

```mermaid
flowchart TD
    cfg["CfgNode Config"] --> auto_scale["auto_scale_workers()"]
    auto_scale --> build_model["build_model(cfg)"]
    auto_scale --> build_optimizer["build_optimizer(cfg, model)"]
    auto_scale --> build_train_loader["build_train_loader(cfg)"]
    auto_scale --> build_lr_scheduler["build_lr_scheduler(cfg, optimizer)"]
    
    build_model --> create_ddp["create_ddp_model(model)"]
    create_ddp --> trainer_choice{"AMP Enabled?"}
    build_train_loader --> trainer_choice
    build_optimizer --> trainer_choice
    
    trainer_choice -->|Yes| AMPTrainer
    trainer_choice -->|No| SimpleTrainer
    
    build_lr_scheduler --> build_hooks["build_hooks()"]
    AMPTrainer --> build_hooks
    SimpleTrainer --> build_hooks
    
    build_hooks --> register_hooks["register_hooks()"]
```

Sources:
- [detectron2/engine/defaults.py:398-430](detectron2/engine/defaults.py:398-430)
- [detectron2/engine/defaults.py:452-500](detectron2/engine/defaults.py:452-500)
- [detectron2/engine/defaults.py:60-79](detectron2/engine/defaults.py:60-79)

## Hook System

The hook system provides extensibility by allowing custom behaviors to be injected at specific points in the training loop. Hooks follow a well-defined interface and execution order.

### Hook Interface and Execution

```mermaid
sequenceDiagram
    participant TrainerBase
    participant HookBase
    participant EventStorage
    
    TrainerBase->>HookBase: before_train()
    loop "for iter in range(start_iter, max_iter)"
        TrainerBase->>EventStorage: storage.iter = iter
        TrainerBase->>HookBase: before_step()
        TrainerBase->>TrainerBase: run_step()
        TrainerBase->>HookBase: after_backward()
        TrainerBase->>HookBase: after_step()
    end
    TrainerBase->>HookBase: after_train()
```

### Standard Hook Implementations

| Hook Class | File Location | Execution Point | Purpose |
|------------|---------------|-----------------|---------|
| `IterationTimer` | [hooks.py:85-155](detectron2/engine/hooks.py:85-155) | `before_step`, `after_step` | Time tracking |
| `LRScheduler` | [hooks.py:307-375](detectron2/engine/hooks.py:307-375) | `after_step` | Learning rate updates |
| `PeriodicCheckpointer` | [hooks.py:191-208](detectron2/engine/hooks.py:191-208) | `after_step` | Model checkpointing |
| `EvalHook` | [hooks.py:502-565](detectron2/engine/hooks.py:502-565) | `after_step`, `after_train` | Periodic evaluation |
| `PeriodicWriter` | [hooks.py:157-189](detectron2/engine/hooks.py:157-189) | `after_step`, `after_train` | Metric writing |
| `PreciseBN` | [hooks.py:567-637](detectron2/engine/hooks.py:567-637) | `after_step` | BatchNorm statistics |

The `HookBase` class defines the interface that all hooks must follow, with optional method implementations for different training events.

Sources:
- [detectron2/engine/train_loop.py:19-91](detectron2/engine/train_loop.py:19-91)
- [detectron2/engine/hooks.py:30-690](detectron2/engine/hooks.py:30-690)

## Event System

The event system manages metric collection, storage, and output during training through a centralized `EventStorage` and pluggable writer system.

### Event Storage Architecture

```mermaid
flowchart TD
    subgraph sources["Metric Sources"]
        SimpleTrainer_write["SimpleTrainer._write_metrics()"]
        LRScheduler_put["LRScheduler: storage.put_scalar('lr')"]
        IterationTimer_put["IterationTimer: storage.put_scalars(time=sec)"]
    end
    
    subgraph storage["EventStorage<br>(events.py:321)"]
        put_scalar["put_scalar(name, value)"]
        put_scalars["put_scalars(**kwargs)"] 
        put_image["put_image(name, tensor)"]
        history_buffer["HistoryBuffer<br>(per metric)"]
    end
    
    subgraph writers["EventWriter Implementations"]
        CommonMetricPrinter["CommonMetricPrinter<br>(events.py:195)"]
        JSONWriter["JSONWriter<br>(events.py:60)"]
        TensorboardXWriter["TensorboardXWriter<br>(events.py:141)"]
    end
    
    subgraph outputs["Output Destinations"]
        terminal["Terminal/Console"]
        json_file["metrics.json"]
        tensorboard["TensorBoard Events"]
    end
    
    sources --> put_scalar
    sources --> put_scalars
    put_scalar --> history_buffer
    put_scalars --> history_buffer
    
    history_buffer --> CommonMetricPrinter
    history_buffer --> JSONWriter
    history_buffer --> TensorboardXWriter
    
    CommonMetricPrinter --> terminal
    JSONWriter --> json_file
    TensorboardXWriter --> tensorboard
```

### Default Writers Setup

The `default_writers()` function in [defaults.py:262-281](detectron2/engine/defaults.py:262-281) creates the standard writer configuration used by `DefaultTrainer`:

- `CommonMetricPrinter`: Terminal output with ETA and memory usage
- `JSONWriter`: Line-delimited JSON for metrics history  
- `TensorboardXWriter`: TensorBoard event files for visualization

Sources:
- [detectron2/utils/events.py:321-557](detectron2/utils/events.py:321-557)
- [detectron2/utils/events.py:48-320](detectron2/utils/events.py:48-320)
- [detectron2/engine/defaults.py:262-281](detectron2/engine/defaults.py:262-281)

## Configuration System

The training system relies heavily on configuration to control training parameters, model architecture, and system behavior. The configuration system provides both traditional YACS configs and modern LazyConfig support.

### Core Training Configuration Sections

```mermaid
flowchart TD
    subgraph config["Configuration Structure"]
        SOLVER["SOLVER<br>(defaults.py:522-596)"]
        DATASETS["DATASETS<br>(defaults.py:93-108)"]
        DATALOADER["DATALOADER<br>(defaults.py:113-128)"]
        MODEL["MODEL<br>(defaults.py:28-46)"]
        TEST["TEST<br>(defaults.py:600-622)"]
        OUTPUT_DIR["OUTPUT_DIR<br>(defaults.py:628)"]
    end
    
    subgraph trainer_methods["DefaultTrainer Methods"]
        build_model["build_model()"]
        build_optimizer["build_optimizer()"]
        build_train_loader["build_train_loader()"]
        build_lr_scheduler["build_lr_scheduler()"]
        build_hooks["build_hooks()"]
    end
    
    MODEL --> build_model
    SOLVER --> build_optimizer
    SOLVER --> build_lr_scheduler
    DATASETS --> build_train_loader
    DATALOADER --> build_train_loader
    SOLVER --> build_hooks
    TEST --> build_hooks
    OUTPUT_DIR --> build_hooks
```

### Key Solver Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `SOLVER.MAX_ITER` | 40000 | Training iterations |
| `SOLVER.BASE_LR` | 0.001 | Base learning rate |
| `SOLVER.IMS_PER_BATCH` | 16 | Total batch size |
| `SOLVER.LR_SCHEDULER_NAME` | "WarmupMultiStepLR" | LR schedule type |
| `SOLVER.STEPS` | (30000,) | LR decay steps |
| `SOLVER.CHECKPOINT_PERIOD` | 5000 | Checkpoint frequency |
| `SOLVER.AMP.ENABLED` | False | Mixed precision training |

The configuration system integrates with distributed training through automatic scaling via `auto_scale_workers()` in [defaults.py:669-737](detectron2/engine/defaults.py:669-737).

Sources:
- [detectron2/config/defaults.py:522-596](detectron2/config/defaults.py:522-596)
- [detectron2/engine/defaults.py:198-260](detectron2/engine/defaults.py:198-260)
- [detectron2/engine/defaults.py:669-737](detectron2/engine/defaults.py:669-737)

## System Integration

The training system integrates multiple components to provide a complete training infrastructure. Understanding these integrations helps when customizing or extending the system.

### Component Integration Flow

```mermaid
flowchart TD
    subgraph setup["Training Setup"]
        default_argument_parser["default_argument_parser()"]
        default_setup["default_setup(cfg, args)"]
    end
    
    subgraph initialization["Trainer Initialization"]
        auto_scale_workers["auto_scale_workers()"]
        build_model["build_model()"]
        build_optimizer["build_optimizer()"]
        build_train_loader["build_train_loader()"]
        create_ddp_model["create_ddp_model()"]
    end
    
    subgraph execution["Training Execution"]
        register_hooks["register_hooks()"]
        resume_or_load["resume_or_load()"]
        train["train()"]
    end
    
    subgraph outputs["Training Outputs"]
        default_writers["default_writers()"]
        checkpoints["Checkpoints"]
        metrics["Metrics"]
    end
    
    setup --> initialization
    initialization --> execution
    execution --> outputs
```

### Key Utility Functions

| Function | File Location | Purpose |
|----------|---------------|---------|
| `default_setup()` | [defaults.py:198-260](detectron2/engine/defaults.py:198-260) | Logger setup, environment info, config backup |
| `default_argument_parser()` | [defaults.py:82-143](detectron2/engine/defaults.py:82-143) | Standard CLI argument parsing |
| `create_ddp_model()` | [defaults.py:60-79](detectron2/engine/defaults.py:60-79) | DistributedDataParallel model creation |
| `default_writers()` | [defaults.py:262-281](detectron2/engine/defaults.py:262-281) | Standard event writer setup |

### Customization Points

The training system provides several extension points for customization:

1. **Custom Trainers**: Extend `TrainerBase` or override `DefaultTrainer` methods
2. **Custom Hooks**: Implement `HookBase` for additional training behaviors  
3. **Custom Evaluators**: Override `build_evaluator()` for domain-specific evaluation
4. **Custom Configuration**: Extend config with new parameters and logic

This modular design allows the training system to support diverse training scenarios while maintaining consistency and reusability across different projects.

Sources:
- [detectron2/engine/defaults.py:50-738](detectron2/engine/defaults.py:50-738)
- [detectron2/engine/train_loop.py:16-531](detectron2/engine/train_loop.py:16-531)

## Evaluation During Training

Evaluation during training is handled through the `EvalHook`, which:
- Runs periodically during training based on `TEST.EVAL_PERIOD`
- Uses dataset evaluators appropriate for the dataset
- Can save the best model based on evaluation metrics

```mermaid
sequenceDiagram
    participant Trainer
    participant EvalHook
    participant Evaluator
    participant Checkpointer
    
    Trainer->>EvalHook: after_step()
    alt is evaluation iteration
        EvalHook->>Trainer: test()
        Trainer->>Evaluator: process(inputs, outputs)
        Evaluator->>Evaluator: evaluate()
        Evaluator->>EvalHook: return metrics
        
        alt using BestCheckpointer
            EvalHook->>Checkpointer: save if metrics improved
        end
    end
```

The evaluation results are:
1. Stored in the event storage system
2. Written to the log by event writers
3. Used for model selection (if using `BestCheckpointer`)

The `DefaultTrainer` requires implementing `build_evaluator()` to use the evaluation hook:

```python
class MyTrainer(DefaultTrainer):
    @classmethod
    def build_evaluator(cls, cfg, dataset_name):
        return COCOEvaluator(dataset_name, cfg, False, output_dir=output_folder)
```

Sources:
- [detectron2/engine/hooks.py:210-304](detectron2/engine/hooks.py:210-304)
- [detectron2/evaluation/evaluator.py](detectron2/evaluation/evaluator.py)

## Advanced Training Options

### Automatic Mixed Precision (AMP)

Enable mixed precision training by setting `SOLVER.AMP.ENABLED = True` in your config.

The `AMPTrainer` is used automatically when AMP is enabled and handles:
- FP16/BF16 computation for better performance
- Loss scaling to prevent numerical underflow
- Automatic handling of the PyTorch AMP context manager

### Gradient Clipping

Enable gradient clipping through the config:
```python
cfg.SOLVER.CLIP_GRADIENTS.ENABLED = True
cfg.SOLVER.CLIP_GRADIENTS.CLIP_TYPE = "norm"  # or "value"
cfg.SOLVER.CLIP_GRADIENTS.CLIP_VALUE = 1.0
```

This helps with training stability for certain models.

### Precise BatchNorm

For models that use BatchNorm, you can enable precise BatchNorm calculation:
```python
cfg.TEST.PRECISE_BN.ENABLED = True
cfg.TEST.PRECISE_BN.NUM_ITER = 200
```

This hook runs forward passes through the model to compute more accurate BatchNorm statistics before evaluation.

Sources:
- [detectron2/config/defaults.py:520-596](detectron2/config/defaults.py:520-596)
- [detectron2/engine/hooks.py:617-689](detectron2/engine/hooks.py:617-689)

## Common Patterns for Customization

### Custom Training Logic

For custom training logic, there are several options:

1. **Custom hooks**: Implement custom hooks to add behavior at specific points in the training loop
2. **Extend DefaultTrainer**: Override methods in DefaultTrainer to customize behavior
3. **Write a custom training loop**: Create a new training loop from scratch using the lower-level components

### Example: Custom Validation Logic

```python
class MyTrainer(DefaultTrainer):
    @classmethod
    def build_evaluator(cls, cfg, dataset_name):
        # Custom evaluator
        return MyCustomEvaluator(dataset_name, output_dir=cfg.OUTPUT_DIR)
    
    @classmethod
    def test(cls, cfg, model, evaluators=None):
        # Custom evaluation logic
        results = super().test(cfg, model, evaluators)
        # Post-process results
        return results
```

Sources:
- [detectron2/engine/defaults.py:450-610](detectron2/engine/defaults.py:450-610)
- [docs/tutorials/training.md](docs/tutorials/training.md)

## Integration with Other Systems

The training system integrates with other components in Detectron2:

```mermaid
flowchart TD
    subgraph "Detectron2 Integration"
        Training["Training System"]
        Models["Model Zoo<br>Pre-trained models"]
        DataPipeline["Data Pipeline<br>Loaders & Augmentation"]
        Evaluation["Evaluation System"]
        Config["Configuration System"]
        
        Config --> Training
        Config --> Models
        Config --> DataPipeline
        
        DataPipeline --> Training
        Models --> Training
        Training --> Evaluation
        Evaluation --> Training
    end
```

### Creating a Simple End-to-End Training Script

A minimal training script using Detectron2's training system:

```python
from detectron2.config import get_cfg
from detectron2.engine import DefaultTrainer
from detectron2.data import build_detection_train_loader
from detectron2.evaluation import COCOEvaluator

# Configure training
cfg = get_cfg()
cfg.merge_from_file("config.yaml")
cfg.DATASETS.TRAIN = ("my_dataset_train",)
cfg.DATASETS.TEST = ("my_dataset_val",)
cfg.SOLVER.IMS_PER_BATCH = 4
cfg.SOLVER.BASE_LR = 0.001
cfg.SOLVER.MAX_ITER = 10000
cfg.MODEL.ROI_HEADS.NUM_CLASSES = 80
cfg.OUTPUT_DIR = "./output"

# Create a custom trainer with evaluation
class MyTrainer(DefaultTrainer):
    @classmethod
    def build_evaluator(cls, cfg, dataset_name):
        return COCOEvaluator(dataset_name, output_dir=cfg.OUTPUT_DIR)

# Train the model
trainer = MyTrainer(cfg)
trainer.resume_or_load(resume=False)
trainer.train()
```

Sources:
- [docs/tutorials/training.md](docs/tutorials/training.md)

---

