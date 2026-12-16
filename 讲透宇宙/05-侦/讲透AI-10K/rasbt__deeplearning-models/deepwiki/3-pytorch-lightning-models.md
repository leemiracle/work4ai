<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/deeplearning-models · page 3 PyTorch Lightning Models · fetched 2026-11-19 -->

# PyTorch Lightning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_ipynb/lightning/lightning-mlp.ipynb](pytorch_ipynb/lightning/lightning-mlp.ipynb)
- [pytorch_ipynb/lightning/lightning-mlp_images/1.png](pytorch_ipynb/lightning/lightning-mlp_images/1.png)
- [pytorch_ipynb/lightning/lightning-mlp_images/2.png](pytorch_ipynb/lightning/lightning-mlp_images/2.png)
- [templates/pytorch_lightning/submit_command.sh](templates/pytorch_lightning/submit_command.sh)
- [templates/pytorch_lightning/template_classification_basic.ipynb](templates/pytorch_lightning/template_classification_basic.ipynb)
- [templates/pytorch_lightning/tune_classification_basic.py](templates/pytorch_lightning/tune_classification_basic.py)

</details>



This page documents the PyTorch Lightning implementation patterns used in the deeplearning-models repository. PyTorch Lightning provides a higher-level, structured API built on top of PyTorch that reduces boilerplate code and standardizes the training workflow while providing many features like automatic device management, logging, and checkpointing out of the box.

For information about standard PyTorch implementations in this repository, see [PyTorch Models](#2).

## Implementation Pattern Overview

The repository follows a consistent pattern when implementing models with PyTorch Lightning, where standard PyTorch models are either wrapped by or converted into Lightning modules.

```mermaid
graph TD
    subgraph "Implementation Pattern"
        PTM["PyTorchModel (nn.Module)"] --> LM["LightningModel (pl.LightningModule)"]
        DM["DataModule (pl.LightningDataModule)"] --> TR["pl.Trainer"]
        LM --> TR
        CB["Callbacks"] --> TR
        LG["Logger"] --> TR
        TR --> FIT["trainer.fit()"]
        TR --> TEST["trainer.test()"]
    end
```

The primary advantage of this approach is the clear separation between:
- Model architecture (research code)
- Training logic (engineering code)

Sources: [templates/pytorch_lightning/tune_classification_basic.py:46-70](). [templates/pytorch_lightning/tune_classification_basic.py:76-146]().

## Core Components

### LightningModule

The `LightningModule` class is the central component that encapsulates a PyTorch model and defines the training procedures:

```mermaid
graph TD
    subgraph "LightningModule Structure"
        LM["LightningModule"]
        LM --> F["forward() - Model inference"]
        LM --> TS["training_step() - Training loop logic"]
        LM --> VS["validation_step() - Validation logic"]
        LM --> TE["test_step() - Testing logic"]
        LM --> CO["configure_optimizers() - Set up optimizers"]
        
        MTR["Metrics Tracking"]
        MTR --> TA["train_acc (Accuracy metric)"]
        MTR --> VA["valid_acc (Accuracy metric)"]
        MTR --> TestA["test_acc (Accuracy metric)"]
        
        LM --> MTR
        LM --> SS["_shared_step() - Common computation"]
    end
```

The repository typically implements one of two patterns:

1. **Wrapper Pattern**: A PyTorch model is passed to the Lightning module constructor
2. **Inheritance Pattern**: A model directly inherits from `LightningModule`

Sources: [templates/pytorch_lightning/tune_classification_basic.py:76-146](). [pytorch_ipynb/lightning/lightning-mlp.ipynb:78-143]().

### DataModule

The `DataModule` class standardizes how data is:
- Downloaded
- Processed
- Split
- Loaded during training, validation, and testing

```mermaid
graph TD
    subgraph "DataModule Structure"
        DM["DataModule"]
        DM --> PD["prepare_data() - Download once"]
        DM --> S["setup() - Split data"]
        DM --> TDL["train_dataloader() - Create training loader"]
        DM --> VDL["val_dataloader() - Create validation loader"]
        DM --> TestDL["test_dataloader() - Create test loader"]
        
        DS["MNIST Dataset"] --> S
        S --> TR["Training Split"]
        S --> VA["Validation Split"] 
        S --> TE["Test Split"]
        
        TR --> TDL
        VA --> VDL
        TE --> TestDL
    end
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:154-210]().

### Trainer

The `Trainer` class handles the execution of the training, validation, and testing loops:

- Manages device placement (CPU/GPU/TPU)
- Handles distributed training
- Provides callbacks for checkpointing, early stopping, etc.
- Logs metrics and progress

```python
trainer = pl.Trainer(
    max_epochs=NUM_EPOCHS,
    callbacks=callbacks,
    accelerator="auto",  # Uses GPUs or TPUs if available
    devices="auto",      # Uses all available devices
    logger=logger,
    deterministic=True,
    log_every_n_steps=10,
)
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:229-238]().

## Implementation Patterns in Detail

### Wrapper Approach Example

In this pattern, a standard PyTorch model is wrapped inside a `LightningModule`:

```python
# Regular PyTorch Module
class PyTorchModel(torch.nn.Module):
    def __init__(self, input_size, hidden_units, num_classes):
        super().__init__()
        # Model architecture definition...
        
    def forward(self, x):
        # Forward pass implementation...
        return x

# LightningModule that receives a PyTorch model as input
class LightningModel(pl.LightningModule):
    def __init__(self, model, learning_rate):
        super().__init__()
        self.learning_rate = learning_rate
        self.model = model  # The inherited PyTorch module
        
        # Set up metrics
        self.train_acc = torchmetrics.Accuracy()
        self.valid_acc = torchmetrics.Accuracy()
        self.test_acc = torchmetrics.Accuracy()
        
    def forward(self, x):
        return self.model(x)
        
    # Training, validation, test steps, etc.
```

This approach is particularly useful for adapting existing PyTorch models to the Lightning framework without modifying their architecture.

Sources: [templates/pytorch_lightning/tune_classification_basic.py:46-70](). [templates/pytorch_lightning/tune_classification_basic.py:76-146]().

### Inheritance Approach Example

In this pattern, the model directly inherits from `LightningModule`:

```python
class MultiLayerPerceptron(pl.LightningModule):
    def __init__(self, image_shape=(1, 28, 28), hidden_units=(32, 16)):
        super().__init__()
        
        # Set up metrics
        self.train_acc = Accuracy()
        self.valid_acc = Accuracy()
        self.test_acc = Accuracy()
        
        # Model architecture definition directly in the LightningModule
        input_size = image_shape[0] * image_shape[1] * image_shape[2] 
        all_layers = [nn.Flatten()]
        for hidden_unit in hidden_units: 
            layer = nn.Linear(input_size, hidden_unit) 
            all_layers.append(layer) 
            all_layers.append(nn.ReLU()) 
            input_size = hidden_unit 
        
        all_layers.append(nn.Linear(hidden_units[-1], 10)) 
        all_layers.append(nn.Softmax(dim=1)) 
        self.model = nn.Sequential(*all_layers)
        
    def forward(self, x):
        x = self.model(x)
        return x
        
    # Training, validation, test steps, etc.
```

This approach is cleaner when developing new models from scratch specifically for Lightning.

Sources: [pytorch_ipynb/lightning/lightning-mlp.ipynb:78-143]().

## Training Process

The complete training process combines all the components:

```mermaid
graph TD
    subgraph "Training Setup"
        PTM["PyTorchModel"] --> LM["LightningModel"]
        DM["DataModule"] --> TR["Trainer"]
        LM --> TR
        CB["Callbacks"] --> TR
    end
    
    subgraph "Training Execution"
        TR --> FIT["trainer.fit(model, datamodule)"]
        FIT --> Train["Training Loop"]
        FIT --> Valid["Validation Loop"]
        TR --> TEST["trainer.test(model, datamodule)"]
    end
    
    subgraph "Outputs"
        Train --> Log["Logs"]
        Valid --> CP["Checkpoints"]
        TEST --> Results["Test Results"]
    end
```

Example training setup:

```python
# Create PyTorch model
pytorch_model = PyTorchModel(input_size=28*28, hidden_units=(128, 256), num_classes=10)

# Wrap in Lightning module
lightning_model = LightningModel(pytorch_model, learning_rate=LEARNING_RATE)

# Set up callbacks
callbacks = [
    ModelCheckpoint(save_top_k=1, mode="max", monitor="valid_acc")
]
logger = CSVLogger(save_dir="logs/", name="my-model")

# Initialize data module
data_module = DataModule(data_path="./data")

# Create trainer
trainer = pl.Trainer(
    max_epochs=NUM_EPOCHS,
    callbacks=callbacks,
    accelerator="auto",
    devices="auto",
    logger=logger,
    deterministic=True,
)

# Train and evaluate
trainer.fit(model=lightning_model, datamodule=data_module)
trainer.test(model=lightning_model, datamodule=data_module, ckpt_path="best")
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:217-250]().

## Advanced Features

### Callbacks

Callbacks provide hooks to customize the training procedure:

```python
callbacks = [
    ModelCheckpoint(save_top_k=1, mode="max", monitor="valid_acc"),
    # More callbacks as needed
]
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:221-223]().

### Metrics Tracking

The repository uses `torchmetrics` for standardized metrics calculation:

```python
# Setup in __init__
self.train_acc = torchmetrics.Accuracy()
self.valid_acc = torchmetrics.Accuracy()
self.test_acc = torchmetrics.Accuracy()

# In validation_step:
self.valid_acc(predicted_labels, true_labels)
self.log("valid_acc", self.valid_acc, on_epoch=True, on_step=False, prog_bar=True)
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:92-94](). [templates/pytorch_lightning/tune_classification_basic.py:129-137]().

### Hyperparameter Tuning

The repository includes examples of hyperparameter tuning with Lightning:

```bash
grid run \
--instance_type 2_m60_8gb \
--framework lightning \
--gpus 2 \
tune_classification_basic.py \
--learning_rate "[0.0001, 0.0005, 0.001, 0.005, 0.01, 0.05]" \
--batch_size "[64, 128, 256]" \
--epochs 20
```

Sources: [templates/pytorch_lightning/submit_command.sh:1-8]().

## Key Benefits of PyTorch Lightning

The repository's use of PyTorch Lightning demonstrates several advantages:

1. **Reduced Boilerplate**: Common training code is standardized and reused
2. **Device Agnostic**: Code runs on CPU/GPU/TPU without changes
3. **Separation of Concerns**: Model architecture is isolated from training mechanics
4. **Reproducibility**: The `deterministic=True` flag ensures reproducible results
5. **Built-in Features**: Logging, checkpointing, and early stopping are handled automatically
6. **Modularity**: Models and data pipelines are easily swappable

Sources: [templates/pytorch_lightning/tune_classification_basic.py:76-146](). [templates/pytorch_lightning/tune_classification_basic.py:229-238]().

## Conclusion

PyTorch Lightning implementations in this repository showcase how to convert standard PyTorch models to a more structured framework, making the code more maintainable and easier to understand. The pattern consistently used throughout the repository provides a template for implementing new models with PyTorch Lightning.

For examples of specific model implementations using Lightning, see the related sections on [MLP with PyTorch Lightning](#3.1) and [CNN with PyTorch Lightning](#3.2).

---

