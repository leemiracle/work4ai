<!-- source: DeepWiki mcp.deepwiki.com · repo google/trax · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/notebooks/layers_intro.ipynb](docs/source/notebooks/layers_intro.ipynb)
- [docs/source/notebooks/trax_intro.ipynb](docs/source/notebooks/trax_intro.ipynb)
- [pylintrc](pylintrc)
- [trax/intro.ipynb](trax/intro.ipynb)
- [trax/layers/acceleration.py](trax/layers/acceleration.py)
- [trax/layers/attention.py](trax/layers/attention.py)
- [trax/layers/base.py](trax/layers/base.py)
- [trax/layers/base_test.py](trax/layers/base_test.py)
- [trax/layers/combinators.py](trax/layers/combinators.py)
- [trax/layers/combinators_test.py](trax/layers/combinators_test.py)
- [trax/layers/core.py](trax/layers/core.py)
- [trax/layers/core_test.py](trax/layers/core_test.py)
- [trax/layers/intro.ipynb](trax/layers/intro.ipynb)
- [trax/layers/research/rel_attention.py](trax/layers/research/rel_attention.py)
- [trax/layers/research/rel_attention_test.py](trax/layers/research/rel_attention_test.py)
- [trax/layers/research/resampling.py](trax/layers/research/resampling.py)
- [trax/layers/reversible.py](trax/layers/reversible.py)
- [trax/models/__init__.py](trax/models/__init__.py)
- [trax/optimizers/trainer.py](trax/optimizers/trainer.py)
- [trax/optimizers/trainer_test.py](trax/optimizers/trainer_test.py)
- [trax/supervised/mnist_test.py](trax/supervised/mnist_test.py)
- [trax/supervised/trainer_lib.py](trax/supervised/trainer_lib.py)
- [trax/supervised/trainer_lib_test.py](trax/supervised/trainer_lib_test.py)
- [trax/supervised/training.py](trax/supervised/training.py)
- [trax/supervised/training_test.py](trax/supervised/training_test.py)

</details>



This page provides an overview of Trax's core architecture, detailing the main components and how they interact to form the complete system. For information about specific models, see [Models](#3), and for training details, see the [Training System](#2.2) page.

Trax is designed for clarity and speed in deep learning research and applications. Its architecture emphasizes composability, with simple components that can be combined to create complex models while maintaining memory efficiency and computational performance.

## System Overview

Trax is built around a layered architecture where the core components work together to support the creation, training, and evaluation of neural network models.

```mermaid
graph TD
    subgraph "Core Components"
        Layers["Layer System"] --> Models["Models"]
        FastMath["FastMath Operations"] --> Layers
        FastMath --> Models
        Optimizers --> TrainingSystem["Training System"]
        Layers --> TrainingSystem
        Models --> TrainingSystem
        Data["Data Pipeline"] --> TrainingSystem
    end

    subgraph "Layer Types"
        Layers --> BaseLayers["Base Layer"]
        Layers --> Combinators["Combinators (Serial, Parallel, Branch)"]
        Layers --> CoreLayers["Core Layers (Dense, Embedding, etc.)"]
        Layers --> AttentionLayers["Attention Layers"]
        Layers --> ReversibleLayers["Reversible Layers"]
    end

    subgraph "Training Components"
        TrainingSystem --> Trainer
        TrainingSystem --> Loop
        TrainingSystem --> TrainTask
        TrainingSystem --> EvalTask
    end
```

Sources: [trax/layers/base.py:45-167](). [trax/supervised/trainer_lib.py:85-180](). [trax/supervised/training.py:70-120]().

## The Layer System

At the heart of Trax is the Layer abstraction - the fundamental building block for constructing models. Layers transform inputs to outputs and can be composed to create complex neural network architectures.

### Base Layer

The `Layer` class is the foundation of Trax's architecture:

```mermaid
classDiagram
    class Layer {
        +n_in: int
        +n_out: int
        +weights: tuple
        +state: tuple
        +sublayers: tuple
        +rng: PRNG
        +forward(inputs)
        +init_weights_and_state(input_signature)
        +init(input_signature)
        +pure_fn(x, weights, state, rng)
    }
```

The `Layer` class contains several key attributes and methods:

- **n_in/n_out**: Number of inputs/outputs a layer expects/produces
- **weights**: Trainable parameters (can be empty)
- **state**: Non-trainable state (e.g., batch statistics in BatchNorm)
- **sublayers**: Any contained layers (for combinators like Serial)
- **forward()**: Core computation method to be implemented by subclasses
- **init_weights_and_state()**: Initializes layer weights and state
- **pure_fn()**: Pure function version of forward computation

Each layer processes inputs according to its `n_in` value and produces outputs according to its `n_out` value. For example, a layer with `n_in=1` and `n_out=1` takes a single tensor as input and returns a single tensor as output.

Sources: [trax/layers/base.py:45-707](). [trax/layers/base.py:709-744]().

### Combinators

Combinators are special layers that compose other layers in various patterns:

#### Serial

`Serial` is the most common combinator, applying layers in sequence:

```mermaid
graph LR
    Input --> L1["Layer 1"] --> L2["Layer 2"] --> L3["Layer 3"] --> Output
    
    subgraph "Serial Layer"
        L1
        L2
        L3
    end
```

Serial layers manage a data stack, where each sublayer consumes inputs from the top of the stack and pushes its outputs back onto the stack.

#### Parallel

`Parallel` applies layers to different parts of the input:

```mermaid
graph LR
    subgraph "Parallel Layer"
        Input --> Split
        Split --> L1["Layer 1"]
        Split --> L2["Layer 2"]
        Split --> L3["Layer 3"]
        L1 --> Merge
        L2 --> Merge
        L3 --> Merge
        Merge --> Output
    end
```

#### Branch

`Branch` applies different layers to copies of the same inputs:

```mermaid
graph LR
    subgraph "Branch Layer"
        Input --> Copy1["Copy"]
        Input --> Copy2["Copy"]
        Input --> Copy3["Copy"]
        Copy1 --> L1["Layer 1"]
        Copy2 --> L2["Layer 2"]
        Copy3 --> L3["Layer 3"]
        L1 --> Outputs
        L2 --> Outputs
        L3 --> Outputs
    end
```

Sources: [trax/layers/combinators.py:27-136](). [trax/layers/combinators.py:138-273](). [trax/layers/combinators.py:665-697]().

### Core Layers

Trax provides several fundamental layer types:

- **Dense**: Fully-connected layer with trainable weights and bias
- **Embedding**: Maps discrete tokens/IDs to vectors
- **Dropout**: Stochastically zeroes a fraction of inputs during training
- **Activation functions**: ReLU, Sigmoid, Tanh, etc.

Dense layers are a prototypical example of a trainable layer:

```python
# Dense layer maps from R^m -> R^n where n is the specified number of units
layer = tl.Dense(n_units=64)  # Initialize a dense layer with 64 output units
```

Sources: [trax/layers/core.py:33-123](). [trax/layers/core.py:129-195](). [trax/layers/core.py:198-259]().

### Attention Mechanism

Attention layers are a critical component for many state-of-the-art models. The key attention-related layers include:

- **Attention**: Maps (vectors, mask) to (new_vectors, mask)
- **AttentionQKV**: Computes attention with separate query, key, and value inputs
- **CausalAttention**: Attention with causal masking for sequence generation

```mermaid
graph TD
    subgraph "Attention Mechanism"
        Input --> QLayer["Query Transform"]
        Input --> KLayer["Key Transform"]
        Input --> VLayer["Value Transform"]
        QLayer --> DotProduct["Scaled Dot Product"]
        KLayer --> DotProduct
        DotProduct --> Softmax["Softmax"]
        Softmax --> Weights["Attention Weights"]
        Weights --> WeightedSum["Weighted Sum"]
        VLayer --> WeightedSum
        WeightedSum --> Output
    end
```

Sources: [trax/layers/attention.py:67-104](). [trax/layers/attention.py:108-168](). [trax/layers/attention.py:174-295](). [trax/layers/attention.py:435-482]().

### Reversible Layers

Reversible layers are a memory-efficient innovation that allows reconstructing inputs from outputs, reducing memory requirements during training:

```mermaid
graph LR
    subgraph "Standard Layer"
        X1["Input X"] --> F["Forward Computation"] --> Y1["Output Y"]
        Y1 --> G["Backward Pass"] --> X1
        note["Must store X for backward pass"]
    end
    
    subgraph "Reversible Layer"
        X2["Input X"] --> F2["Forward Computation"] --> Y2["Output Y"]
        Y2 --> R["Reverse Computation"] --> X2_["Reconstructed X"]
        X2_ --> G2["Backward Pass"]
        note2["No need to store X"]
    end
```

The `ReversibleLayer` class extends `Layer` with a `reverse` method that computes inputs from outputs. This is used in components like `ReversibleSerial` and `ReversibleHalfResidual`.

Sources: [trax/layers/reversible.py:38-44](). [trax/layers/reversible.py:64-159](). [trax/layers/reversible.py:162-257]().

## Training System

The training system coordinates the process of training models on data. It consists of:

```mermaid
graph TD
    subgraph "Training System"
        Loop["Loop"] --> TrainTask["TrainTask"]
        Loop --> EvalTask["EvalTask"]
        TrainTask --> ModelWithLoss["Model with Loss"]
        TrainTask --> Optimizer
        TrainTask --> DataStream["Training Data Stream"]
        EvalTask --> ModelWithMetrics["Model with Metrics"]
        EvalTask --> EvalDataStream["Evaluation Data Stream"]
    end
    
    Trainer["Trainer"] --> ModelWithLoss
    Trainer --> Optimizer
    Trainer --> TrainerState["TrainerState (step, weights, state)"]
```

### Trainer

The `Trainer` class manages the training process for a model. It:
- Combines a model with a loss function
- Applies an optimizer to update weights
- Tracks progress through steps and checkpoints
- Handles device parallelism for accelerated training

```python
# Example Trainer creation
trainer = Trainer(
    model_with_loss=model_with_loss,  # Combined model and loss
    optimizer=optimizer,              # Optimizer instance
    n_devices=8                       # Train on 8 devices in parallel
)
```

Sources: [trax/supervised/trainer_lib.py:85-520](). [trax/optimizers/trainer.py:35-162]().

### Loop

The `Loop` class represents a complete training workflow:
- Manages training tasks and evaluation tasks
- Runs for a specified number of steps
- Handles checkpointing and metrics reporting
- Coordinates multiple training tasks if needed

```python
# Training loop example
loop = Loop(
    model=model,                  # Model to train
    tasks=[train_task],           # Training tasks
    eval_tasks=[eval_task],       # Evaluation tasks
    output_dir='./output',        # Where to save checkpoints
    eval_at=lambda step: step % 100 == 0  # Evaluate every 100 steps
)
loop.run(n_steps=10000)  # Run training for 10,000 steps
```

Sources: [trax/supervised/training.py:70-411](). [trax/supervised/training.py:412-720]().

### Tasks

Training is organized around tasks:

- **TrainTask**: Defines the training data, loss function, and optimizer
- **EvalTask**: Defines the evaluation data and metrics

These task objects encapsulate everything needed for training and evaluation, making it easy to configure and run experiments.

Sources: [trax/supervised/training.py:723-834](). [trax/supervised/training.py:837-920]().

## Optimization

Optimization in Trax is handled by optimizers like SGD, Adam, and Adafactor. The optimization process uses the `fastmath` module which provides a common interface to backends like JAX and TensorFlow.

```mermaid
graph LR
    subgraph "Optimization Process"
        FwdPass["Forward Pass"] --> Loss["Loss Computation"]
        Loss --> Gradients["Gradient Computation"]
        Gradients --> Optimizer["Optimizer Update"]
        Optimizer --> Weights["Updated Weights"]
        Weights --> FwdPass
    end
    
    subgraph "Accelerated Training"
        Trainer --> DeviceBatch1["Batch Shard 1"]
        Trainer --> DeviceBatch2["Batch Shard 2"]
        Trainer --> DeviceBatch3["..."]
        DeviceBatch1 --> GradientSum["Gradient Averaging"]
        DeviceBatch2 --> GradientSum
        DeviceBatch3 --> GradientSum
        GradientSum --> GlobalOptimizer["Global Weight Update"]
    end
```

The optimizer is responsible for:
- Computing gradients using `fastmath.grad`
- Updating weights based on these gradients
- Maintaining optimizer state (momentum, adaptive learning rates, etc.)

Trax supports multi-device training where:
1. The batch is split across devices
2. Each device computes gradients on its slice
3. Gradients are averaged across devices
4. Weights are updated once with the averaged gradient

Sources: [trax/optimizers/trainer.py:164-220](). [trax/optimizers/trainer.py:205-277]().

## Hardware Acceleration

Trax provides several mechanisms for hardware acceleration:

### Accelerate Layer

The `Accelerate` layer automatically distributes computation across available accelerators:

```python
# Run model in data-parallel way across available accelerators
accelerated_model = tl.Accelerate(model)
```

When multiple devices are available, it splits inputs on the batch dimension and runs computations in parallel.

### JIT Compilation

Trax uses Just-In-Time compilation to speed up computations:

```python
# The _jit_update_fn function creates a JIT-compiled function for model updates
jit_update_fn = _jit_update_fn(predict_fn, loss_fn, optimizer, n_devices)
```

JIT compilation analyzes and optimizes functions before they're executed, significantly improving performance.

### Memory-Efficient Training

Reversible layers and chunking techniques help reduce memory usage during training:

```python
# Chunk a layer to process large inputs in smaller chunks
chunked_layer = tl.Chunk(layer, chunk_size=128)

# Use reversible layers to save memory
reversible_model = tl.ReversibleSerial(layers)
```

Sources: [trax/layers/acceleration.py:25-107](). [trax/supervised/trainer_lib.py:730-771](). [trax/layers/reversible.py:162-257]().

## Integration of Components

The complete Trax architecture integrates all these components to provide an end-to-end system for deep learning:

```mermaid
graph TD
    subgraph "Complete Trax System"
        DataSource["Data Sources"] --> InputPipeline["Input Pipeline"]
        InputPipeline --> Batching["Batching/Shuffling"]
        
        Batching --> TrainingLoop["Training Loop"]
        
        LayerSystem["Layer System"] --> ModelDefinition["Model Definition"]
        CoreLayers["Core Layers"] --> LayerSystem
        AttentionLayers["Attention Layers"] --> LayerSystem
        Combinators["Combinators"] --> LayerSystem
        
        ModelDefinition --> TrainingLoop
        
        Optimizers["Optimizers"] --> TrainingLoop
        LRSchedules["Learning Rate Schedules"] --> Optimizers
        
        TrainingLoop --> Metrics["Metrics & Evaluation"]
        TrainingLoop --> Checkpoints["Checkpoints"]
        
        Acceleration["Hardware Acceleration"] --> TrainingLoop
    end
```

In summary, Trax's core architecture is built on a flexible layer system that makes it easy to compose complex models, coupled with an efficient training system that leverages hardware acceleration for speed and memory efficiency.

Sources: [trax/supervised/training.py:70-411](). [trax/layers/base.py:45-167](). [trax/supervised/trainer_lib.py:85-180]().

---

