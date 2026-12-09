<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · page 5 Training Framework · fetched 2026-12-09 -->

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/engine/schedulers.py](asteroid/engine/schedulers.py)
- [asteroid/engine/system.py](asteroid/engine/system.py)
- [asteroid/utils/test_utils.py](asteroid/utils/test_utils.py)
- [egs/librimix/ConvTasNet/train.py](egs/librimix/ConvTasNet/train.py)
- [egs/wham/ConvTasNet/train.py](egs/wham/ConvTasNet/train.py)
- [egs/wham/DPRNN/train.py](egs/wham/DPRNN/train.py)
- [egs/wham/DPTNet/train.py](egs/wham/DPTNet/train.py)
- [egs/wham/DynamicMixing/train.py](egs/wham/DynamicMixing/train.py)
- [egs/wham/FilterbankDesign/train.py](egs/wham/FilterbankDesign/train.py)
- [egs/wham/TwoStep/train.py](egs/wham/TwoStep/train.py)
- [egs/whamr/TasNet/train.py](egs/whamr/TasNet/train.py)
- [tests/engine/scheduler_test.py](tests/engine/scheduler_test.py)
- [tests/engine/system_test.py](tests/engine/system_test.py)

</details>



The Asteroid Training Framework provides a standardized way to train audio source separation models using PyTorch Lightning. It offers abstractions that simplify the training process while providing flexibility for customization. This page documents the core components and usage of the training framework.

For information about specific model implementations, see [Model Implementations](#2.2). For details on evaluation and metrics, see [Evaluation and Metrics](#6).

## Core Components

The training framework is built around the `System` class, which wraps a model and provides standardized interfaces for training and evaluation. It integrates with PyTorch Lightning to enable efficient GPU training, distributed computing, and other advanced features.

```mermaid
flowchart TD
    A["PyTorch Lightning Trainer"] --> B["System Class"]
    
    B --> C["Model"]
    B --> D["Loss Function"]
    B --> E["Optimizer"]
    B --> F["Scheduler"]
    B --> G["DataLoaders"]
    
    C --> C1["Separation Model<br>(ConvTasNet, DPRNNTasNet, etc.)"]
    D --> D1["PITLossWrapper"]
    E --> E1["Adam, SGD, etc."]
    F --> F1["ReduceLROnPlateau, NoamScheduler, etc."]
    G --> G1["Train Loader"]
    G --> G2["Validation Loader"]
    
    style B stroke-width:3px
```

Sources: [asteroid/engine/system.py:1-204](), [egs/wham/ConvTasNet/train.py:1-142]()

## System Class

The `System` class serves as the core of the training framework. It inherits from PyTorch Lightning's `LightningModule` and provides the necessary methods for training and validation.

### Class Structure

```mermaid
classDiagram
    class System {
        +model
        +optimizer
        +loss_func
        +train_loader
        +val_loader
        +scheduler
        +config
        +forward()
        +common_step()
        +training_step()
        +validation_step()
        +configure_optimizers()
        +train_dataloader()
        +val_dataloader()
    }
    
    System --|> LightningModule
```

Sources: [asteroid/engine/system.py:8-204]()

### Key Methods

The `System` class provides several key methods that control the training process:

- `forward()`: Passes inputs through the model
- `common_step()`: Common logic between training and validation steps
- `training_step()`: Defines what happens in a training step
- `validation_step()`: Defines what happens in a validation step
- `configure_optimizers()`: Sets up optimizers and schedulers
- `train_dataloader()` and `val_dataloader()`: Return the appropriate dataloaders

Sources: [asteroid/engine/system.py:67-178]()

## Training Pipeline

The typical training pipeline in Asteroid involves:

1. Creating a dataset and dataloader
2. Instantiating a model
3. Creating an optimizer and scheduler
4. Configuring a loss function
5. Creating a `System` instance
6. Setting up callbacks for checkpointing and early stopping
7. Training with PyTorch Lightning's `Trainer`

```mermaid
flowchart TB
    A["Dataset Definition"] --> B["DataLoader Creation"]
    B --> C["Model Instantiation"]
    C --> D["Optimizer & Scheduler Setup"]
    D --> E["Loss Function Configuration"]
    E --> F["System Instantiation"]
    F --> G["Callback Setup<br>(Checkpointing, Early Stopping)"]
    G --> H["Training with Lightning Trainer"]
    H --> I["Model Saving & Publishing"]
    
    subgraph "System Class Scope"
        F
        H
    end
```

Sources: [egs/wham/ConvTasNet/train.py:28-119](), [egs/wham/DPRNN/train.py:27-118]()

### Example Training Flow

Here's how a typical training script in Asteroid is structured:

1. Define datasets and dataloaders:
```python
train_set = WhamDataset(
    conf["data"]["train_dir"],
    conf["data"]["task"],
    sample_rate=conf["data"]["sample_rate"],
    nondefault_nsrc=conf["data"]["nondefault_nsrc"],
)
train_loader = DataLoader(
    train_set,
    shuffle=True,
    batch_size=conf["training"]["batch_size"],
    num_workers=conf["training"]["num_workers"],
    drop_last=True,
)
```

2. Create model and optimizer:
```python
model = ConvTasNet(
    **conf["filterbank"], **conf["masknet"], sample_rate=conf["data"]["sample_rate"]
)
optimizer = make_optimizer(model.parameters(), **conf["optim"])
```

3. Configure loss function:
```python
loss_func = PITLossWrapper(pairwise_neg_sisdr, pit_from="pw_mtx")
```

4. Create System instance:
```python
system = System(
    model=model,
    loss_func=loss_func,
    optimizer=optimizer,
    train_loader=train_loader,
    val_loader=val_loader,
    scheduler=scheduler,
    config=conf,
)
```

5. Set up callbacks and train:
```python
callbacks = []
checkpoint = ModelCheckpoint(
    checkpoint_dir, monitor="val_loss", mode="min", save_top_k=5, verbose=True
)
callbacks.append(checkpoint)
if conf["training"]["early_stop"]:
    callbacks.append(EarlyStopping(monitor="val_loss", mode="min", patience=30, verbose=True))

trainer = pl.Trainer(
    max_epochs=conf["training"]["epochs"],
    callbacks=callbacks,
    default_root_dir=exp_dir,
    accelerator="gpu" if torch.cuda.is_available() else "cpu",
    strategy="ddp",
    devices="auto",
    limit_train_batches=1.0,
    gradient_clip_val=5.0,
)
trainer.fit(system)
```

Sources: [egs/wham/ConvTasNet/train.py:28-119](), [egs/librimix/ConvTasNet/train.py:27-108]()

## Schedulers

Asteroid provides several learning rate schedulers in addition to those available in PyTorch:

### Available Schedulers

| Scheduler | Description |
|-----------|-------------|
| `NoamScheduler` | Implements the scheduler from "Attention is All You Need" with warmup steps and inverse square root decay |
| `DPTNetScheduler` | Scheduler used in Dual-Path Transformer Network with warmup and exponential decay |
| `SinkPITBetaScheduler` | Scheduler for the beta parameter in SinkPIT loss function |

```mermaid
flowchart TD
    A["BaseScheduler"] --> B["NoamScheduler"]
    A --> C["DPTNetScheduler"]
    D["pytorch_lightning.callbacks.Callback"] --> E["SinkPITBetaScheduler"]
    
    B --> F["step()"]
    C --> G["step()"]
    E --> H["on_train_epoch_start()"]
```

Sources: [asteroid/engine/schedulers.py:8-61](), [asteroid/engine/schedulers.py:61-151](), [asteroid/engine/schedulers.py:159-189]()

### Integration with System Class

The `System` class handles schedulers in the `configure_optimizers` method. It supports:

- Single schedulers
- Multiple schedulers
- Dictionary configurations with monitoring metrics
- Step-based and epoch-based schedulers

```python
def configure_optimizers(self):
    if self.scheduler is None:
        return self.optimizer
    
    # Support for multiple schedulers
    if not isinstance(self.scheduler, (list, tuple)):
        self.scheduler = [self.scheduler]
        
    # Configure scheduler parameters
    epoch_schedulers = []
    for sched in self.scheduler:
        # Handle plain schedulers
        if not isinstance(sched, dict):
            if isinstance(sched, ReduceLROnPlateau):
                sched = {"scheduler": sched, "monitor": self.default_monitor}
            epoch_schedulers.append(sched)
        # Handle dict-configured schedulers
        else:
            sched.setdefault("monitor", self.default_monitor)
            sched.setdefault("frequency", 1)
            # Backward compatibility
            if sched["interval"] == "batch":
                sched["interval"] = "step"
            epoch_schedulers.append(sched)
            
    return [self.optimizer], epoch_schedulers
```

Sources: [asteroid/engine/system.py:139-164]()

## Custom Training Logic

### Extending the System Class

To customize training behavior, you can subclass the `System` class and override methods:

```python
class CustomSystem(System):
    def common_step(self, batch, batch_nb, train=True):
        # Custom processing logic
        inputs, targets = batch
        est_targets = self(inputs)
        
        # Custom loss computation
        loss = self.loss_func(est_targets, targets)
        
        # Additional metrics or logging
        if train:
            self.log("train_metric", some_metric(est_targets, targets))
        else:
            self.log("val_metric", some_metric(est_targets, targets))
            
        return loss
```

For handling Lightning hooks, you can pass them to the model:

```python
class MySystem(System):
    def on_train_batch_start(self, batch, batch_idx, dataloader_idx):
        return self.model.on_train_batch_start(batch, batch_idx, dataloader_idx)
```

Sources: [asteroid/engine/system.py:9-42](), [asteroid/engine/system.py:75-103]()

## Performance Considerations

The training framework leverages PyTorch Lightning's features for efficient training:

- Distributed data-parallel training (DDP)
- Mixed-precision training
- Gradient accumulation
- Gradient clipping

These features can be configured through the PyTorch Lightning `Trainer`:

```python
trainer = pl.Trainer(
    max_epochs=conf["training"]["epochs"],
    accelerator="gpu" if torch.cuda.is_available() else "cpu",
    strategy="ddp",  # Distributed training
    devices="auto",  # Use all available GPUs
    gradient_clip_val=5.0,  # Clip gradients
    precision=16,  # Mixed precision (16-bit)
    accumulate_grad_batches=2,  # Gradient accumulation
)
```

Sources: [egs/wham/ConvTasNet/train.py:97-106](), [egs/wham/DPRNN/train.py:96-105]()

## Checkpoint Management

The training framework integrates with PyTorch Lightning's checkpoint system to save and load models:

```mermaid
flowchart LR
    A["ModelCheckpoint Callback"] --> B["monitor: 'val_loss'"]
    A --> C["save_top_k: 5"]
    A --> D["mode: 'min'"]
    
    E["System.on_save_checkpoint()"] --> F["Save training config"]
    
    G["Load state_dict"] --> H["system.load_state_dict()"]
    H --> I["Model serialization"]
    I --> J["Save best_model.pth"]
```

Sources: [egs/wham/ConvTasNet/train.py:87-119](), [asteroid/engine/system.py:180-183]()

## Common Training Patterns

### Training with Half LR

A common pattern in Asteroid recipes is to use `ReduceLROnPlateau` with a factor of 0.5:

```python
scheduler = None
if conf["training"]["half_lr"]:
    scheduler = ReduceLROnPlateau(optimizer=optimizer, factor=0.5, patience=5)
```

Sources: [egs/wham/ConvTasNet/train.py:65-67](), [egs/wham/DPRNN/train.py:64-66]()

### Early Stopping

Early stopping is commonly used to prevent overfitting:

```python
if conf["training"]["early_stop"]:
    callbacks.append(EarlyStopping(monitor="val_loss", mode="min", patience=30, verbose=True))
```

Sources: [egs/wham/ConvTasNet/train.py:94-95](), [egs/wham/DPRNN/train.py:93-94]()

## Testing the Training Framework

Asteroid includes unit tests for the training framework to ensure its reliability:

```python
def test_system():
    model = nn.Sequential(nn.Linear(10, 10), nn.ReLU())
    optimizer = optim.Adam(model.parameters(), lr=1e-3)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer)
    dataset = DummyDataset()
    loader = data.DataLoader(dataset, batch_size=2, num_workers=4)
    system = System(
        model,
        optimizer,
        loss_func=nn.MSELoss(),
        train_loader=loader,
        val_loader=loader,
        scheduler=scheduler,
    )
    trainer = Trainer(
        max_epochs=1, fast_dev_run=True, accelerator="cpu", strategy="ddp", devices="auto"
    )
    trainer.fit(system)
```

Sources: [tests/engine/system_test.py:9-26](), [tests/engine/scheduler_test.py:32-50]()

## Summary

Asteroid's Training Framework provides a clean, standardized way to train audio source separation models. By leveraging PyTorch Lightning, it offers advanced features like distributed training and mixed precision while keeping the training code concise and readable.

The `System` class serves as the central component, integrating the model, loss function, optimizer, and data loaders. Custom training logic can be implemented by subclassing `System` and overriding specific methods.

The framework also includes specialized schedulers for audio source separation tasks, such as `NoamScheduler` and `DPTNetScheduler`.

---

