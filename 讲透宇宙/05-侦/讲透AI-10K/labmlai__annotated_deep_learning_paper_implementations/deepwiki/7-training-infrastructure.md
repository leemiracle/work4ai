<!-- source: DeepWiki mcp.deepwiki.com · repo labmlai/annotated_deep_learning_paper_implementations · page 7 Training Infrastructure · fetched 2026-11-19 -->

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/experiments/mnist.html](docs/experiments/mnist.html)
- [docs/normalization/batch_norm/index.html](docs/normalization/batch_norm/index.html)
- [docs/normalization/batch_norm/readme.html](docs/normalization/batch_norm/readme.html)
- [docs/normalization/layer_norm/index.html](docs/normalization/layer_norm/index.html)
- [docs/normalization/layer_norm/readme.html](docs/normalization/layer_norm/readme.html)
- [labml_nn/experiments/mnist.py](labml_nn/experiments/mnist.py)
- [labml_nn/experiments/nlp_autoregression.py](labml_nn/experiments/nlp_autoregression.py)
- [labml_nn/normalization/batch_norm/__init__.py](labml_nn/normalization/batch_norm/__init__.py)
- [labml_nn/normalization/layer_norm/__init__.py](labml_nn/normalization/layer_norm/__init__.py)
- [labml_nn/normalization/layer_norm/readme.md](labml_nn/normalization/layer_norm/readme.md)
- [labml_nn/optimizers/__init__.py](labml_nn/optimizers/__init__.py)
- [labml_nn/optimizers/ada_belief.py](labml_nn/optimizers/ada_belief.py)
- [labml_nn/optimizers/adam.py](labml_nn/optimizers/adam.py)
- [labml_nn/optimizers/adam_warmup.py](labml_nn/optimizers/adam_warmup.py)
- [labml_nn/optimizers/adam_warmup_cosine_decay.py](labml_nn/optimizers/adam_warmup_cosine_decay.py)
- [labml_nn/optimizers/amsgrad.py](labml_nn/optimizers/amsgrad.py)
- [labml_nn/optimizers/mnist_experiment.py](labml_nn/optimizers/mnist_experiment.py)
- [labml_nn/optimizers/noam.py](labml_nn/optimizers/noam.py)
- [labml_nn/optimizers/performance_test.py](labml_nn/optimizers/performance_test.py)
- [labml_nn/optimizers/radam.py](labml_nn/optimizers/radam.py)
- [labml_nn/transformers/configs.py](labml_nn/transformers/configs.py)
- [labml_nn/transformers/gpt/__init__.py](labml_nn/transformers/gpt/__init__.py)

</details>



This page describes the core training infrastructure used across different models in the labml_nn repository. The infrastructure provides modular and configurable components for training deep learning models, including:

1. Training configurations for different tasks
2. Optimizer implementations
3. Normalization techniques
4. Training loops and utilities

For specific model implementations, see [Transformer Architectures](#2), [Fine-tuning Techniques](#3), or [Generative Models](#4).

## Overview of Training Infrastructure

The training infrastructure in this codebase follows a modular design pattern where components can be mixed and matched for different tasks. At its core are configurable experiment classes, optimizers, and utilities for managing training workflows.

```mermaid
flowchart TD
    A["TrainValidConfigs"] --> B["NLPAutoRegressionConfigs"]
    A --> C["MNISTConfigs"]
    
    D["GenericAdaptiveOptimizer"] --> E["Adam"]
    E --> F["AMSGrad"]
    F --> G["RAdam"]
    G --> H["AdaBelief"]
    
    I["OptimizerConfigs"] --> D
    
    J["WeightDecay"] --> D
    
    K["Normalization"] --> L["BatchNorm"]
    K --> M["LayerNorm"]
    
    B -.-> N["Experiment"]
    C -.-> N
    I -.-> N
    L -.-> N
    M -.-> N
```

Sources: [labml_nn/experiments/nlp_autoregression.py](), [labml_nn/optimizers/__init__.py](), [labml_nn/normalization/batch_norm/__init__.py](), [labml_nn/normalization/layer_norm/__init__.py]()

## Training Configurations

The codebase uses a configuration system to define and customize training workflows for different tasks.

### Base Training Configuration

The base class for training configurations is `TrainValidConfigs`, which provides shared functionality for training and validation loops, metric tracking, and model management.

Task-specific configurations extend this base class to customize the training process for different scenarios.

### NLP Autoregression Configuration

```mermaid
classDiagram
    class TrainValidConfigs {
        +run()
        +init()
        +step(batch, batch_idx)
    }
    
    class NLPAutoRegressionConfigs {
        +model: Module
        +optimizer: torch.optim.Adam
        +device: torch.device
        +text: TextDataset
        +batch_size: int
        +seq_len: int
        +n_tokens: int
        +tokenizer: Callable
        +prompt: str
        +d_model: int
        +train_loader: DataLoader
        +valid_loader: DataLoader
        +init()
        +step(batch, batch_idx)
        +sample()
    }
    
    TrainValidConfigs <|-- NLPAutoRegressionConfigs
```

`NLPAutoRegressionConfigs` is designed for autoregressive text generation tasks, with:

- Text dataset with tokenization
- Sequence modeling
- Optional sampling functionality for text generation
- Configurable data loaders with shuffling options
- Gradient clipping

Key components:
- `step()`: Handles a training or validation step
- `sample()`: Generates text samples during training
- Various data loader options (sequential or shuffled)

Sources: [labml_nn/experiments/nlp_autoregression.py:41-104]()

Example configuration options:
```python
# Text dataset options
'text': 'tiny_shakespeare'
# Tokenizer options
'tokenizer': 'character' or 'basic_english'
# Optimizer options through OptimizerConfigs
'optimizer.optimizer': 'Adam'
'optimizer.learning_rate': 1.5e-4
```

## Optimizers

The codebase implements a range of optimization algorithms as extensions of PyTorch's `Optimizer` class.

### Optimizer Architecture

```mermaid
classDiagram
    class Optimizer {
        +step(closure)
        +zero_grad()
    }
    
    class GenericAdaptiveOptimizer {
        +init_state(state, group, param)
        +step_param(state, group, grad, param)
        +step(closure)
    }
    
    class WeightDecay {
        +weight_decay: float
        +weight_decouple: bool
        +absolute: bool
        +defaults()
        +__call__(param, grad, group)
    }
    
    class Adam {
        +get_mv(state, group, grad)
        +get_lr(state, group)
        +adam_update(state, group, param, m, v)
        +step_param(state, group, grad, param)
    }
    
    Optimizer <|-- GenericAdaptiveOptimizer
    GenericAdaptiveOptimizer <|-- Adam
    WeightDecay -- Adam : uses
```

Sources: [labml_nn/optimizers/__init__.py:70-164](), [labml_nn/optimizers/adam.py:50-214]()

### Generic Adaptive Optimizer

The `GenericAdaptiveOptimizer` serves as a base class for adaptive optimization algorithms like Adam and its variants. It provides common functionality:

- Parameter group management
- State initialization
- Template method for optimization steps
- Handling sparse gradients

Sources: [labml_nn/optimizers/__init__.py:70-164]()

### Weight Decay

Weight decay is implemented as a separate class to allow for:
- Decoupled weight decay (applied directly to parameters)
- Regular weight decay (added to gradients)
- Absolute or learning-rate-dependent scaling

Sources: [labml_nn/optimizers/__init__.py:167-218]()

### Optimizer Implementations

The repository includes several optimizer implementations:

| Optimizer | Key Features | Source |
|-----------|--------------|--------|
| Adam | Basic Adam implementation | [labml_nn/optimizers/adam.py]() |
| AMSGrad | Maintains maximum of second moments | [labml_nn/optimizers/amsgrad.py]() |
| RAdam | Rectified Adam with variance correction | [labml_nn/optimizers/radam.py]() |
| AdaBelief | Uses variance of gradients for adaptive learning | [labml_nn/optimizers/ada_belief.py]() |
| Noam | Warmup period with exponential decay | [labml_nn/optimizers/noam.py]() |
| AdamWarmup | Linear warmup for learning rate | [labml_nn/optimizers/adam_warmup.py]() |
| AdamWarmupCosineDecay | Warmup + cosine decay schedule | [labml_nn/optimizers/adam_warmup_cosine_decay.py]() |

Each extends the optimization process in different ways, primarily by modifying:
1. How adaptive learning rates are calculated
2. How learning rates are scheduled
3. How momentum and variance are tracked and used

## Normalization Techniques

The codebase implements two primary normalization techniques: Batch Normalization and Layer Normalization.

### Batch Normalization

Batch Normalization normalizes activations across the batch dimension, which helps stabilize training by reducing internal covariate shift.

Key characteristics:
- Normalizes each feature independently across the batch
- Tracks running statistics during training for inference
- Applies scaling and shifting through learnable parameters
- Has different behavior during training and inference

Implementation details:
```python
# During training:
mean = x.mean(dim=[0, 2])
var = (x ** 2).mean(dim=[0, 2]) - mean ** 2

# Update moving averages
self.exp_mean = (1 - momentum) * self.exp_mean + momentum * mean
self.exp_var = (1 - momentum) * self.exp_var + momentum * var

# Normalize
x_norm = (x - mean) / torch.sqrt(var + eps)

# Scale and shift
x_norm = self.scale * x_norm + self.shift
```

Sources: [labml_nn/normalization/batch_norm/__init__.py:103-206]()

### Layer Normalization

Layer Normalization normalizes across feature dimensions, making it more suitable for sequence models and when batch sizes are small.

Key characteristics:
- Normalizes across feature dimensions for each sample independently
- Does not require running statistics for inference
- Particularly effective for NLP tasks and transformers
- Works well with variable sequence lengths and small batches

Implementation details:
```python
# Calculate mean and variance across feature dimensions
dims = [-(i + 1) for i in range(len(self.normalized_shape))]
mean = x.mean(dim=dims, keepdim=True)
var = (x ** 2).mean(dim=dims, keepdim=True) - mean ** 2

# Normalize
x_norm = (x - mean) / torch.sqrt(var + self.eps)

# Scale and shift
x_norm = self.gain * x_norm + self.bias
```

Sources: [labml_nn/normalization/layer_norm/__init__.py:43-131]()

## Training Loop Workflow

The training infrastructure implements a standardized training workflow with customization points for different tasks.

```mermaid
flowchart TB
    A["Start Training"] --> B["Initialize Models & Optimizers"]
    B --> C["Initialize Tracking"]
    C --> D["For each epoch"]
    D --> E["For each batch"]
    E --> F["Process Batch (step)"]
    
    F --> G{"Is Training?"}
    G -->|Yes| H["Forward pass & Calculate loss"]
    G -->|No| I["Forward pass & Calculate loss"]
    
    H --> J["Calculate gradients"]
    J --> K["Apply gradient clipping"]
    K --> L["Optimizer step"]
    L --> M["Log metrics"]
    
    I --> M
    
    M --> N{"More batches?"}
    N -->|Yes| E
    N -->|No| O{"More epochs?"}
    O -->|Yes| D
    O -->|No| P["End Training"]
```

Sources: [labml_nn/experiments/nlp_autoregression.py:124-172](), [labml_nn/optimizers/mnist_experiment.py:64-105]()

### Step Function Workflow

The core of the training loop is the `step` function, which:

1. Sets the model to train or eval mode
2. Transfers data to the correct device
3. Runs a forward pass through the model
4. Calculates loss and additional metrics
5. If training:
   - Calculates gradients
   - Clips gradients if configured
   - Updates parameters with optimizer
   - Clears gradients
6. Logs metrics

Example from NLPAutoRegressionConfigs:
```python
def step(self, batch: any, batch_idx: BatchIndex):
    # Set training/eval mode
    self.model.train(self.mode.is_train)
    
    # Move data to the device
    data, target = batch[0].to(self.device), batch[1].to(self.device)
    
    # Update global step when in training mode
    if self.mode.is_train:
        tracker.add_global_step(data.shape[0] * data.shape[1])
    
    # Forward pass
    with self.mode.update(is_log_activations=batch_idx.is_last and self.is_log_model_activations):
        output, *_ = self.model(data)
    
    # Calculate and log loss
    loss = self.loss_func(output, target)
    tracker.add("loss.", loss)
    
    # Calculate and log accuracy
    self.accuracy(output, target)
    self.accuracy.track()
    
    # Train the model
    if self.mode.is_train:
        # Calculate gradients
        loss.backward()
        # Clip gradients
        torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=self.grad_norm_clip)
        # Take optimizer step
        self.optimizer.step()
        # Log parameters and gradients
        if batch_idx.is_last and self.is_log_model_params_grads:
            tracker.add('model', self.model)
        # Clear gradients
        self.optimizer.zero_grad()
    
    # Save metrics
    tracker.save()
```

Sources: [labml_nn/experiments/nlp_autoregression.py:124-172]()

## Putting It All Together

The training infrastructure components work together to create a flexible and modular system. Here's an example of how they might be used for an NLP task:

```mermaid
sequenceDiagram
    participant Config as NLPAutoRegressionConfigs
    participant Model as TransformerModel
    participant Optimizer as Adam
    participant DataLoader as ShuffledLoader
    participant Tracker as MetricsTracker
    
    Config->>Model: Initialize
    Config->>Optimizer: Initialize(model.parameters())
    Config->>DataLoader: Initialize(text, batch_size, seq_len)
    Config->>Tracker: Configure metrics
    
    loop For each epoch
        loop For each batch
            DataLoader->>Config: Get batch
            Config->>Model: Forward pass
            Model->>Config: Return outputs
            Config->>Config: Calculate loss
            Config->>Optimizer: Backward & step
            Config->>Tracker: Log metrics
        end
        Config->>Config: Sample generation
    end
```

Sources: [labml_nn/experiments/nlp_autoregression.py](), [labml_nn/transformers/gpt/__init__.py:221-260]()

## Summary

The training infrastructure provides a comprehensive framework for implementing and training deep learning models:

1. **Configurations**: Flexible configuration classes for different tasks
2. **Optimizers**: A range of optimization algorithms with consistent interfaces
3. **Normalization**: Batch and layer normalization implementations
4. **Training Loop**: Standardized training workflow with customization points
5. **Utilities**: Metrics tracking, device management, checkpointing

This infrastructure enables the implementation of various model architectures while reusing common training components and patterns.

---

