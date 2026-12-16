# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/notebooks/layers_intro.ipynb](docs/source/notebooks/layers_intro.ipynb)
- [docs/source/notebooks/trax_intro.ipynb](docs/source/notebooks/trax_intro.ipynb)
- [oss_scripts/oss_release.sh](oss_scripts/oss_release.sh)
- [pylintrc](pylintrc)
- [setup.py](setup.py)
- [trax/data/testdata/bert_uncased_vocab.txt](trax/data/testdata/bert_uncased_vocab.txt)
- [trax/data/text_encoder.py](trax/data/text_encoder.py)
- [trax/intro.ipynb](trax/intro.ipynb)
- [trax/layers/intro.ipynb](trax/layers/intro.ipynb)
- [trax/supervised/lr_schedules.py](trax/supervised/lr_schedules.py)
- [trax/supervised/pretrain_finetune.py](trax/supervised/pretrain_finetune.py)

</details>



Trax is an end-to-end deep learning library focused on clear code and speed. This document provides a high-level overview of the Trax library, its architecture, and main components. For detailed information about specific subsystems, refer to their respective wiki pages.

Trax helps you understand deep learning from basic mathematics through complex models. It provides implementations of common models (like [Transformer Architecture](#3.1) and [Reformer Architecture](#3.2)), supports both supervised learning and [Reinforcement Learning](#4), and runs efficiently on CPUs, GPUs, and TPUs.

Sources: [README.md:14-20](), [setup.py:22-31]()

## System Architecture

Trax is organized into several core systems that work together to provide a complete deep learning framework:

```mermaid
graph TD
    subgraph "Core Components"
        LayerSystem["Layer System"] --> Models
        FastMath["Fast Math"] --> LayerSystem
        FastMath --> Models
        FastMath --> Optimizers
    end
    
    subgraph "Training System"
        SL["Supervised Learning"] --> TrainingLoop["Training Loop"]
        TrainingLoop --> Trainer
        Optimizers --> Trainer
        DataPipeline["Data Pipeline"] --> TrainingLoop
    end
    
    subgraph "Model Library"
        Models --> Transformer
        Models --> Reformer
        Models --> RNNModels["RNN Models"]
        Models --> ResNet
        Models --> RL["Reinforcement Learning"]
    end
    
    LayerSystem --> SL
    Models --> SL
```

The architecture of Trax emphasizes composability and clean abstractions. The Layer system forms the foundation, with FastMath providing accelerated numerical operations. Models are built from layers, and the Training system ties everything together.

Sources: [README.md:92-98](), [setup.py:37-52]()

## Core Components

### Layer System

The Layer system is the fundamental building block of Trax. Layers compute functions from inputs to outputs, can be composed to create complex networks, and manage weights and training.

```mermaid
graph TD
    subgraph "Layer System"
        Base["Layer Base Class"] --> PL["Pure Layers"]
        Base --> CL["Combinators"]
        Base --> SL["Specialized Layers"]
        Base --> NL["Neural Network Layers"]
        Base --> RL["Reversible Layers"]
        
        CL --> Serial["Serial Combinator"]
        CL --> Parallel["Parallel Combinator"]
        CL --> Branch["Branch Combinator"]
        
        NL --> Dense["Dense Layer"]
        NL --> Attention["Attention Layer"]
        NL --> Embedding["Embedding Layer"]
        NL --> Conv["Convolution Layer"]
        
        SL --> Dropout["Dropout"]
        SL --> Normalization["LayerNorm/BatchNorm"]
        SL --> Activation["Activation Functions"]
        
        RL --> RevSerial["ReversibleSerial"]
    end
```

Key concepts in the Layer system:
- **Layer Base Class**: All layers inherit from this class, providing consistent API
- **Combinators**: Allow layers to be composed (Serial for sequential operations, Parallel for multiple streams, Branch for splitting computation paths)
- **Neural Network Layers**: Standard layers like Dense, Attention, and Embedding
- **Reversible Layers**: Memory-efficient layers that enable training very deep networks

Sources: [trax/layers/intro.ipynb:131-146](), [trax/intro.ipynb:334-338]()

### FastMath

FastMath provides accelerated numerical operations using either JAX or TensorFlow as backends. It enables:

1. GPU/TPU acceleration for tensor operations
2. Automatic computation of gradients
3. Consistent API regardless of backend

```mermaid
graph LR
    subgraph "FastMath"
        API["NumPy-compatible API"] --> JAX["JAX Backend"]
        API --> TFNumpy["TensorFlow-NumPy Backend"]
        Grad["Gradient Computation"] --> JAX
        Grad --> TFNumpy
    end
    
    JAX --> HW["Hardware Acceleration"]
    TFNumpy --> HW
```

Example operations include matrix multiplication, activation functions, and gradient computation, all with hardware acceleration.

Sources: [trax/intro.ipynb:227-232](), [trax/intro.ipynb:268-279]()

### Models

Trax includes implementations of various model architectures. Models are constructed using the Layer system, typically with the Serial combinator:

```mermaid
graph TD
    subgraph "Model Types"
        Models["Trax Models"] --> SeqModels["Sequence Models"]
        Models --> VisionModels["Vision Models"]
        Models --> RLModels["Reinforcement Learning"]
        
        SeqModels --> Trans["Transformer"]
        SeqModels --> RNN["RNN Models"]
        SeqModels --> Ref["Reformer"]
        
        Trans --> TransLM["TransformerLM"]
        Trans --> TransEncoder["TransformerEncoder"]
        Trans --> TransDecoder["TransformerDecoder"]
        
        Ref --> RefLM["ReformerLM"]
        
        VisionModels --> ResNet
        VisionModels --> AtariCNN["AtariCNN"]
        
        RLModels --> PolicyGradient
        RLModels --> ActorCritic
    end
```

The model library covers:
- **Sequence Models**: For natural language processing and sequence tasks
- **Vision Models**: For image recognition and processing
- **Reinforcement Learning Models**: For agent-based learning

Sources: [README.md:193-196](), [trax/intro.ipynb:432-436]()

### Training System

The Training system in Trax coordinates the training process:

```mermaid
graph TD
    subgraph "Training Pipeline"
        DataSource["Data Sources"] --> Tokenize["Tokenization"]
        Tokenize --> Batch["Batching"]
        Batch --> Shuffle["Shuffling"]
        Shuffle --> DataStream["Data Stream"]
        
        TrainLoop["Training Loop"] --> TrainTask
        TrainLoop --> EvalTask
        TrainTask --> Loss["Loss Function"]
        EvalTask --> Metrics
        Optimizer --> TrainTask
        LRSchedule["Learning Rate Schedule"] --> Optimizer
        
        ModelDef["Model Definition"] --> LayerStack["Layer Stack"]
        LayerStack --> Forward["Forward Pass"]
        Forward --> LossComp["Loss Computation"]
    end
    
    DataStream --> TrainTask
    DataStream --> EvalTask
    LossComp --> Loss
    ModelDef --> TrainLoop
```

Key components:
- **Data Pipeline**: Prepares data for training (tokenization, batching, shuffling)
- **Training Loop**: Coordinates training and evaluation tasks
- **Optimizer**: Updates model weights based on gradients
- **Learning Rate Schedule**: Controls learning rate over time

Sources: [trax/intro.ipynb:582-593](), [trax/supervised/lr_schedules.py:16-25]()

## Unique Features

### Clarity and Composability

Trax emphasizes clear, readable code with a consistent architecture. Layers can be composed to create complex models without nested syntax:

```python
# Example of composing layers to create a sentiment classification model
model = tl.Serial(
    tl.Embedding(vocab_size=8192, d_feature=256),
    tl.Mean(axis=1),  # Average on axis 1 (length of sentence)
    tl.Dense(2),      # Classify 2 classes
    tl.LogSoftmax()   # Produce log-probabilities
)
```

The Serial combinator allows expressing function composition as a sequence of operations, making model definitions clean and readable.

Sources: [trax/intro.ipynb:470-477](), [trax/layers/intro.ipynb:580-587]()

### Memory-Efficient Models

Trax implements memory-efficient architectures like the Reformer, which uses techniques such as:

- **Reversible Layers**: Enables memory-efficient backpropagation
- **LSH Self-Attention**: Uses locality-sensitive hashing to approximate attention
- **Chunked Feed-Forward Layers**: Processes input in chunks to reduce memory usage

These techniques allow training very deep transformer models on longer sequences than would otherwise be possible.

Sources: [README.md:196-196]()

### Reinforcement Learning Integration

Trax integrates reinforcement learning capabilities directly into the framework:

```mermaid
graph TD
    subgraph "RL System"
        RLTraining["RL Training"] --> Agent
        RLTraining --> RLTask
        
        Agent --> PolicyAgent
        Agent --> ValueAgent
        Agent --> ActorCriticAgent
        
        PolicyAgent --> PPO
        PolicyAgent --> A2C
        
        ActorCriticAgent --> PPOJoint
        ActorCriticAgent --> A2CJoint
        ActorCriticAgent --> AWRJoint
        
        RLTask --> EnvInterface["Environment Interface"]
        RLTask --> TrajCollection["Trajectory Collection"]
        RLTask --> DataProcessing["Data Processing"]
    end
    
    Models --> Agent
    TrainingLoop["Training Loop"] --> RLTraining
```

The RL system offers implementations of common algorithms such as:
- PPO (Proximal Policy Optimization)
- A2C (Advantage Actor-Critic)
- AWR (Advantage-Weighted Regression)

It uses the same Layer system as supervised learning, enabling seamless integration of neural networks into RL algorithms.

Sources: [README.md:96-97]()

## Development Status

Trax is actively maintained by the Google Brain team. It is designed to be:

- **Readable**: Emphasizing clear code and understandable implementations
- **Extensible**: Easy to add new models, layers, and training algorithms
- **Fast**: Optimized for performance on various hardware (CPU, GPU, TPU)
- **Comprehensive**: Supporting both research and production use cases

The library welcomes contributions, particularly for new models, layers, and educational notebooks.

Sources: [README.md:14-20](), [README.md:20-21]()

## Getting Started

For a quick start, you can install Trax via pip:

```
pip install trax
```

The main entry points to the library are:
- `trax.layers`: Core layer system
- `trax.models`: Predefined model architectures
- `trax.data`: Data processing utilities
- `trax.supervised`: Supervised learning components
- `trax.rl`: Reinforcement learning components
- `trax.fastmath`: Accelerated numerical operations

For detailed examples and tutorials, refer to the notebooks in the repository.

Sources: [README.md:40-42](), [README.md:104-105]()

---

# Page: Core Architecture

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

# Page: Layer System

# Layer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/__init__.py](trax/layers/__init__.py)
- [trax/layers/attention.py](trax/layers/attention.py)
- [trax/layers/base.py](trax/layers/base.py)
- [trax/layers/base_test.py](trax/layers/base_test.py)
- [trax/layers/combinators.py](trax/layers/combinators.py)
- [trax/layers/combinators_test.py](trax/layers/combinators_test.py)
- [trax/layers/core.py](trax/layers/core.py)
- [trax/layers/core_test.py](trax/layers/core_test.py)
- [trax/layers/metrics.py](trax/layers/metrics.py)
- [trax/layers/metrics_test.py](trax/layers/metrics_test.py)
- [trax/layers/reversible.py](trax/layers/reversible.py)

</details>



The Layer System is the foundational building block of the Trax deep learning framework. It provides the core abstractions and implementations for creating neural network components that can be composed together to form complex architectures. This page describes the Layer class hierarchy, the different types of layers available, their lifecycle, and how they interact during model computation.

For information about how layers fit into the broader training system, see [Training System](#2.2).

## Core Layer Abstraction

At the heart of Trax's design is the `Layer` class, which encapsulates computation with a uniform interface. Layers are composable functions that can have trainable weights, carry state, and transform inputs to outputs in a neural network.

```mermaid
classDiagram
    class Layer {
        +weights
        +state
        +rng
        +forward(inputs)
        +init_weights_and_state(input_signature)
        +__call__(x, weights, state, rng)
        +pure_fn(x, weights, state, rng)
    }
    Layer <|-- PureLayer
    Layer <|-- ReversibleLayer
    PureLayer : +_forward_fn
    PureLayer : +forward(inputs)
    ReversibleLayer : +reverse(output, weights, state, new_state, rng)
    ReversibleLayer : +reverse_and_grad(output, grad, weights, state, new_state, rng)
```

Sources: [trax/layers/base.py:45-706](). [trax/layers/base.py:709-744](). [trax/layers/reversible.py:38-89]().

### Layer Base Class

The `Layer` class defines the interface all layers must implement:

- `forward(inputs)`: Computes the layer's output during a forward pass
- `init_weights_and_state(input_signature)`: Initializes weights and state for inputs with given signature
- `has_backward`: Indicates if the layer provides custom backward pass logic
- `backward(inputs, output, grad, weights, state, new_state, rng)`: Custom gradient computation

Additionally, the `Layer` class provides:
- `__call__`: Convenient method for testing and interactive use
- `pure_fn`: Pure function interface used by the training system and JIT compilers
- Properties for accessing and modifying `weights` and `state`

```python
class Layer:
  """Base class for composable layers in a deep learning network."""

  def forward(self, inputs):
    """Computes this layer's output as part of a forward pass through the model."""
    raise NotImplementedError
    
  def init_weights_and_state(self, input_signature):
    """Initializes weights and state for inputs with the given signature."""
    pass  # By default, no weights or state
```

Sources: [trax/layers/base.py:45-262](). [trax/layers/base.py:200-231]().

### Layer Sub-Classes

Trax provides specialized layer base classes for specific use cases:

1. **PureLayer**: Implements layers with no trainable weights or state, wrapping pure functions
2. **Fn**: Factory function that creates a PureLayer from a Python function
3. **ReversibleLayer**: Base class for layers that support running computations in reverse, enabling memory-efficient backpropagation

Sources: [trax/layers/base.py:709-744](). [trax/layers/base.py:747-787](). [trax/layers/reversible.py:38-89]().

## Layer Communication Model

Layers communicate with each other through a stack-based data flow model, inspired by concatenative programming languages.

```mermaid
flowchart TD
    Input["Input Stack"] --> Layer1["Layer 1 (n_in=2, n_out=1)"]
    Layer1 --> Layer2["Layer 2 (n_in=1, n_out=3)"]
    Layer2 --> Layer3["Layer 3 (n_in=2, n_out=1)"]
    Layer3 --> Output["Output Stack"]
    
    subgraph "Stack Communication"
        Stack1["[a, b, c]"] --> Pop1["Pop 2 items"]
        Pop1 --> Compute1["Compute f(a, b)"]
        Compute1 --> Push1["Push result d"]
        Push1 --> Stack2["[d, c]"]
    end
```

Sources: [trax/layers/base.py:76-94](). [trax/layers/combinators.py:40-52]().

Key concepts in the layer communication model:

1. **Stack Semantics**: Layers take inputs from the top of the stack and push outputs back onto the stack
2. **n_in and n_out**: Each layer specifies how many items it takes from the stack and how many it returns
3. **Input Handling**:
   - `n_in = 0`: Layer takes no inputs from the stack
   - `n_in = 1`: Layer gets a single tensor (not wrapped in a tuple)
   - `n_in > 1`: Layer gets a tuple of tensors
4. **Output Handling**:
   - `n_out = 0`: Layer returns no outputs
   - `n_out = 1`: Layer returns a single tensor (not wrapped in a tuple)
   - `n_out > 1`: Layer returns a tuple of tensors

Sources: [trax/layers/base.py:76-94](). [trax/layers/combinators.py:68-93]().

## Layer Lifecycle

### Initialization

Layers go through an initialization process before they can be used for computation:

1. **Creation**: Layers are instantiated with configuration parameters
2. **Shape/Type Initialization**: The `init` method is called with an input signature to determine shapes and types
3. **Weight/State Initialization**: The `init_weights_and_state` method initializes weights and state

```mermaid
sequenceDiagram
    participant App as Application
    participant Layer as Layer
    participant Sublayers as Sublayers
    
    App->>Layer: Create layer(config_params)
    App->>Layer: layer.init(input_signature)
    Layer->>Sublayers: init each sublayer
    Sublayers-->>Layer: Return (weights, state)
    Layer->>Layer: init_weights_and_state(input_signature)
    Layer-->>App: Return (weights, state)
```

Sources: [trax/layers/base.py:265-310](). [trax/layers/combinators.py:96-114]().

### Forward Pass

The computation flow during a forward pass:

1. **Input Preparation**: Inputs are passed to the layer
2. **Forward Computation**: The layer computes outputs using `forward` method
3. **Sublayer Delegation**: For composite layers, computation is delegated to sublayers
4. **Output Return**: Results are returned according to `n_out` specification

For composite layers like `Serial`, the forward pass also manages the stack-based data flow between sublayers.

Sources: [trax/layers/base.py:200-217](). [trax/layers/combinators.py:67-93]().

### Weight and State Management

Trax makes a clear distinction between weights and state:

- **Weights**: Trainable parameters that are updated by optimization algorithms
- **State**: Non-trainable values that persist between batches (e.g., running mean in batch normalization)

```python
# Default empty weights and state
EMPTY_WEIGHTS = ()
EMPTY_STATE = ()
```

For layers with sublayers, weights and state are structured as tuples matching the sublayer structure, enabling efficient parameter sharing.

Sources: [trax/layers/base.py:38-41](). [trax/layers/base.py:407-501]().

## Layer Combinators

Layer combinators are special layer types that compose multiple sublayers into more complex architectures.

### Serial

The `Serial` combinator applies layers in sequence, with each layer taking inputs from the outputs of the previous layer.

```mermaid
flowchart LR
    Input["Inputs"] --> L1["Layer 1"]
    L1 --> L2["Layer 2"]
    L2 --> L3["Layer 3"] 
    L3 --> Output["Outputs"]
    
    subgraph "Serial Example"
        Code["mlp = tl.Serial(
  tl.Dense(128),
  tl.Relu(),
  tl.Dense(10)
)"]
    end
```

Sources: [trax/layers/combinators.py:27-135](). [trax/layers/combinators.py:40-52]().

### Parallel

The `Parallel` combinator applies multiple layers to different slices of the input, then concatenates their outputs.

```mermaid
flowchart LR
    Input["Inputs [a,b,c,d,e,f]"] --> Split["Split Inputs"]
    Split --> L1["Layer 1 (n_in=1)"]
    Split --> L2["Layer 2 (n_in=3)"]
    Split --> L3["Layer 3 (n_in=2)"]
    L1 --> Concat["Concatenate"]
    L2 --> Concat
    L3 --> Concat
    Concat --> Output["Outputs"]
```

Example usage:
```python
# Apply F to first input, G to next three inputs, H to last two
combinator = tl.Parallel(F, G, H)
# If inputs are [a,b,c,d,e,f], outputs will be [F(a), G(b,c,d), H(e,f)]
```

Sources: [trax/layers/combinators.py:138-273](). [trax/layers/combinators.py:151-155]().

### Branch

The `Branch` combinator applies a list of layers to copies of the same inputs.

```mermaid
flowchart LR
    Input["Inputs"] --> Copy1["Copy"]
    Input --> Copy2["Copy"]
    Input --> Copy3["Copy"]
    Copy1 --> L1["Layer 1"]
    Copy2 --> L2["Layer 2"]
    Copy3 --> L3["Layer 3"]
    L1 --> Concat["Outputs"]
    L2 --> Concat
    L3 --> Concat
```

Sources: [trax/layers/combinators.py:665-697](). [trax/layers/combinators.py:676-681]().

### Residual

The `Residual` combinator implements a residual connection, enabling shortcuts in the network.

```mermaid
flowchart LR
    Input["x"] --> Branch["Branch"]
    Branch --> Identity["Identity"]
    Branch --> F["Layer(s)"]
    Identity --> Add["Add"]
    F --> Add
    Add --> Output["x + F(x)"]
```

Sources: [trax/layers/combinators.py:700-720](). [trax/layers/combinators.py:716-719]().

## Common Layer Types

Trax provides a rich collection of built-in layer types:

### Basic Network Layers

| Layer | Description | Key Parameters |
|-------|-------------|----------------|
| `Dense` | Fully-connected layer | `n_units`, `kernel_initializer`, `bias_initializer` |
| `Embedding` | Maps token IDs to vectors | `vocab_size`, `d_feature` |
| `Dropout` | Randomly drops activations during training | `rate`, `shared_axes`, `mode` |
| `LayerNorm` | Layer normalization | `epsilon` |
| `BatchNorm` | Batch normalization | `axis`, `epsilon`, `momentum` |
| `Activation` | Various activation functions | `Relu`, `Sigmoid`, `Tanh`, etc. |

Sources: [trax/layers/core.py:33-124](). [trax/layers/core.py:129-194](). [trax/layers/core.py:198-260]().

### Attention Layers

| Layer | Description | Key Parameters |
|-------|-------------|----------------|
| `Attention` | Multi-head self-attention | `d_feature`, `n_heads`, `dropout` |
| `CausalAttention` | Self-attention with causal masking | `d_feature`, `n_heads`, `dropout` |
| `LSHSelfAttention` | Locality-sensitive hashing attention | `d_feature`, `n_heads`, `dropout` |

Sources: [trax/layers/attention.py:67-104](). [trax/layers/attention.py:435-464]().

### Metrics and Loss Layers

| Layer | Description | Key Parameters |
|-------|-------------|----------------|
| `CategoryAccuracy` | Computes prediction accuracy | |
| `CategoryCrossEntropy` | Cross-entropy loss for classification | `label_smoothing` |
| `L2Loss` | L2 (squared error) loss | |

Sources: [trax/layers/metrics.py:55-80](). [trax/layers/metrics.py:201-243](). [trax/layers/metrics.py:342-389]().

## Reversible Layers

Reversible layers form a special category that can reconstruct their inputs from their outputs, enabling memory-efficient backpropagation in deep networks.

```mermaid
flowchart LR
    Input["Inputs"] -->|"Forward Pass"| R1["ReversibleLayer"]
    R1 -->|"Forward Pass"| R2["ReversibleLayer"]
    R2 -->|"Forward Pass"| Output["Outputs"]
    Output -->|"Backward Pass"| R2
    R2 -->|"reverse(outputs)"| R1
    R1 -->|"reverse(outputs)"| Input
```

The key classes in the reversible layer system:

1. **ReversibleLayer**: Base class with the `reverse` method to reconstruct inputs
2. **ReversibleSerial**: Applies a series of reversible layers with efficient backpropagation
3. **ReversibleHalfResidual**: Building block for reversible residual networks

Key benefits:
- Lower memory usage during backpropagation
- Enables training deeper networks
- Used in architectures like Reformer

Sources: [trax/layers/reversible.py:38-89](). [trax/layers/reversible.py:200-249](). [trax/layers/reversible.py:252-412]().

## Creating Custom Layers

To create a custom layer, you need to subclass `Layer` and implement at least the `forward` method and optionally the `init_weights_and_state` method.

```python
class MyCustomLayer(tl.Layer):
    def __init__(self, n_units, **kwargs):
        super().__init__(**kwargs)
        self._n_units = n_units
        
    def forward(self, x):
        # Implement your layer computation here
        return transformed_x
        
    def init_weights_and_state(self, input_signature):
        # Initialize weights based on input shape
        shape_w = (input_signature.shape[-1], self._n_units)
        self.weights = self._random_initializer(shape_w, self.rng)
```

For layers with no trainable parameters, you can use the simpler `PureLayer` class or the `Fn` factory function:

```python
# Using PureLayer
layer = tl.PureLayer(lambda x: x * 2)

# Using Fn
layer = tl.Fn('Double', lambda x: x * 2)
```

Sources: [trax/layers/base.py:45-262](). [trax/layers/base.py:709-744](). [trax/layers/base.py:747-787]().

## Weight Sharing

Trax automatically detects and handles weight sharing when the same layer instance is used in multiple places:

```python
# Create a shared layer
shared_layer = tl.Dense(128)

# Use it in multiple places
model = tl.Serial(
    shared_layer,
    tl.Relu(),
    shared_layer  # Same instance -> shared weights
)
```

During initialization, the shared layer's weights are computed once and then reused.

Sources: [trax/layers/base.py:407-456](). [trax/layers/combinators.py:96-114]().

## Summary

The Layer System forms the foundation of Trax's neural network architecture, providing:

1. A uniform interface for all neural network components
2. A stack-based communication model for layer composition
3. Efficient weight and state management
4. Support for reversible computation for memory efficiency
5. A rich library of layer types and combinators

This design enables the construction of complex neural network architectures from simple, reusable components with clean abstractions and efficient computation.

Sources: [trax/layers/base.py:45-94](). [trax/layers/combinators.py:27-52](). [trax/layers/core.py:33-124]().

---

# Page: Layer Combinators

# Layer Combinators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/attention.py](trax/layers/attention.py)
- [trax/layers/base.py](trax/layers/base.py)
- [trax/layers/base_test.py](trax/layers/base_test.py)
- [trax/layers/combinators.py](trax/layers/combinators.py)
- [trax/layers/combinators_test.py](trax/layers/combinators_test.py)
- [trax/layers/core.py](trax/layers/core.py)
- [trax/layers/core_test.py](trax/layers/core_test.py)
- [trax/layers/reversible.py](trax/layers/reversible.py)

</details>



Layer combinators are fundamental building blocks in Trax that allow the composition of neural network layers into complex architectures. They enable developers to construct sophisticated models using a clear, functional approach by assembling simpler components. This page explains the various layer combinators available in Trax and how they can be used to create efficient neural network architectures.

For information about basic layers that can be combined using these combinators, see [Core Architecture](#2) and [Layer System](#2.1).

## Overview of Layer Combinators

Layer combinators in Trax serve as the "glue" that connects individual layers into cohesive neural networks. They follow a functional programming paradigm and manage the flow of data between layers, allowing models to be composed in a modular, readable way.

```mermaid
graph TD
    subgraph "Layer System"
        LC["Layer Combinators"] --> L["Layers"]
        LC --> M["Models"]
        
        subgraph "Combinators"
            S["Serial"] 
            P["Parallel"]
            B["Branch"]
            R["Residual"]
            SC["Scan"]
            CD["Cond"]
            SM["Stack Manipulators<br/>Select/Dup/Swap/etc."]
        end
        
        LC --> S
        LC --> P
        LC --> B
        LC --> R
        LC --> SC
        LC --> CD
        LC --> SM
    end
```

Sources: [trax/layers/combinators.py:1-28](trax/layers/combinators.py:1-28)

## Core Stack-Based Computation Model

Trax layers operate with a stack-based computation model. Each layer takes a certain number of inputs from the top of the stack and pushes a certain number of outputs back onto the stack. This stack-based approach is particularly important to understand when working with combinators.

```mermaid
graph TD
    subgraph "Stack-Based Computation"
        I1["Input 1"] --> |"Push"| S["Stack"]
        I2["Input 2"] --> |"Push"| S
        I3["Input 3"] --> |"Push"| S
        
        S --> |"Pop"| L["Layer"]
        L --> |"Push Result"| S
        
        S --> |"Pop"| O["Output"]
    end
```

Sources: [trax/layers/base.py:47-95](trax/layers/base.py:47-95)

## Serial Combinator

The `Serial` combinator is the most commonly used combinator in Trax. It applies layers sequentially, connecting the outputs of one layer to the inputs of the next layer. It uses a stack semantics model to manage data flowing between layers.

```mermaid
flowchart LR
    subgraph "Serial Combinator"
        direction LR
        input["Input Data"] --> layer1["Layer 1"]
        layer1 --> layer2["Layer 2"]
        layer2 --> layerN["Layer N"]
        layerN --> output["Output Data"]
    end
```

### Serial Stack Operations

Each sublayer in a `Serial` combinator:
1. Takes `n_in` elements from the top of the stack
2. Processes these inputs and produces `n_out` results
3. Pushes the results back onto the stack

### Example of Serial Combinator

```mermaid
graph LR
    subgraph "MLP Example"
        Input --> Dense128["Dense(128)"]
        Dense128 --> Relu["Relu()"]
        Relu --> Dense10["Dense(10)"]
        Dense10 --> Output
    end
```

### Serial Code Usage

```python
mlp = tl.Serial(
  tl.Dense(128),
  tl.Relu(),
  tl.Dense(10),
)
```

Sources: [trax/layers/combinators.py:27-136](trax/layers/combinators.py:27-136)

## Parallel Combinator

The `Parallel` combinator applies multiple layers to different subsets of inputs, then concatenates the results. It divides inputs among its sublayers based on how many inputs each sublayer requires.

```mermaid
flowchart LR
    subgraph "Parallel Combinator"
        direction TB
        input["Inputs: a,b,c,d,e,f"] --> split["Split inputs"]
        split --> layerF["Layer F<br/>(takes 1 input)"]
        split --> layerG["Layer G<br/>(takes 3 inputs)"]
        split --> layerH["Layer H<br/>(takes 2 inputs)"]
        layerF --> output["Outputs: F(a), G(b,c,d), H(e,f)"]
        layerG --> output
        layerH --> output
    end
```

### Parallel Input Distribution

If you have sublayers with input requirements [1, 3, 2]:
- First input goes to first sublayer
- Next three inputs go to second sublayer
- Next two inputs go to third sublayer

Sources: [trax/layers/combinators.py:138-273](trax/layers/combinators.py:138-273)

## Branch Combinator

The `Branch` combinator applies multiple layers to copies of the same input(s), then concatenates their outputs. This is useful for creating multi-headed architectures or implementing multiple transformations on the same data.

```mermaid
flowchart LR
    subgraph "Branch Combinator"
        input["Input: a,b,c"] --> copy1["Copy"]
        input --> copy2["Copy"]
        input --> copy3["Copy"]
        
        copy1 --> layerF["Layer F"]
        copy2 --> layerG["Layer G"]
        copy3 --> layerH["Layer H"]
        
        layerF --> output["Outputs: F(a,b,c), G(a,b,c), H(a,b,c)"]
        layerG --> output
        layerH --> output
    end
```

### Branch vs Parallel

- `Parallel`: Different sublayers process different inputs
- `Branch`: All sublayers process copies of the same inputs

Sources: [trax/layers/combinators.py:665-697](trax/layers/combinators.py:665-697)

## Residual Connections

The `Residual` combinator implements skip connections (or residual connections) between layers, which are crucial for training very deep networks. It wraps layers with a residual connection that adds the input to the output of the layers.

```mermaid
flowchart LR
    subgraph "Residual Connection"
        input["Input x"] --> layer["Layer(s)"]
        input --> add
        layer --> add["Add"]
        add --> output["Output"]
    end
```

### Residual Implementation

```python
def Residual(*layers, shortcut=None):
  """Wraps a series of layers with a residual connection."""
  layer = layers[0] if len(layers) == 1 else Serial(layers)
  return Serial(
      Branch(shortcut, layer),
      Add(),
  )
```

Sources: [trax/layers/combinators.py:700-720](trax/layers/combinators.py:700-720)

## Stack Manipulation Combinators

These combinators help manipulate the stack to control data flow between layers.

### Select

The `Select` combinator copies, reorders, or deletes stack elements according to indices. It's useful for rearranging inputs to match the expectations of subsequent layers.

```mermaid
flowchart LR
    subgraph "Select Combinator Example: Select([1, 0])"
        input["Input: a, b"] --> select["Select([1, 0])"]
        select --> output["Output: b, a"]
    end
```

Sources: [trax/layers/combinators.py:723-753](trax/layers/combinators.py:723-753)

### Other Stack Manipulators

- **Drop**: Removes the top element from the stack
- **Dup**: Duplicates the top element on the stack
- **Swap**: Exchanges the top two elements on the stack
- **Concatenate**: Joins tensors along a specified axis
- **Split**: Divides a tensor into multiple parts along a specified axis

Sources: 
- [trax/layers/combinators.py:756-767](trax/layers/combinators.py:756-767)
- [trax/layers/combinators.py:276-313](trax/layers/combinators.py:276-313)

## Advanced Combinators

### Scan

The `Scan` combinator applies a layer repeatedly over a sequence, similar to a `fold` or `reduce` operation in functional programming. It's particularly useful for recurrent neural networks and processing sequential data.

```mermaid
flowchart LR
    subgraph "Scan Example: Cumulative Sum"
        direction TB
        input["[1, 2, 3]"] --> scan["Scan(add)"]
        scan --> output["[1, 3, 6]"]
        carry["Initial Carry Value: 0"] --> scan
    end
```

### Cond

The `Cond` combinator applies layers conditionally based on the output of a condition layer. It's similar to an if-then-else statement in programming.

```mermaid
flowchart TD
    subgraph "Conditional Processing"
        input["Input"] --> cond{"Condition Layer"}
        cond -- "True" --> trueLayer["True Layer"]
        cond -- "False" --> falseLayer["False Layer"]
        trueLayer --> output["Output"]
        falseLayer --> output
    end
```

### SerialWithSideOutputs

The `SerialWithSideOutputs` combinator makes it easier to manage the stack when layers have side outputs. It collects side outputs from each layer and returns them alongside the main output.

Sources:
- [trax/layers/combinators.py:357-473](trax/layers/combinators.py:357-473)
- [trax/layers/combinators.py:474-629](trax/layers/combinators.py:474-629)
- [trax/layers/combinators.py:771-834](trax/layers/combinators.py:771-834)

## Putting It All Together

Layer combinators can be nested to create complex model architectures. Here's an example of how different combinators can work together to create a sophisticated neural network:

```mermaid
graph TD
    subgraph "Complex Neural Network Using Combinators"
        input["Input"] --> serial["Serial"]
        
        subgraph "Serial Main Path"
            embedding["Embedding Layer"] --> parallel["Parallel"]
            
            subgraph "Parallel Branches"
                cnn["CNN Branch"] --> cnnOut["CNN Features"]
                rnn["RNN Branch"] --> rnnOut["RNN Features"]
            end
            
            parallel --> concat["Concatenate"]
            concat --> residual["Residual Block"]
            residual --> output["Output Layer"]
        end
    end
```

### Code Example

```python
model = tl.Serial(
    tl.Embedding(vocab_size, d_model),
    tl.Parallel(
        tl.Serial(  # CNN branch
            tl.Conv(filters=32, kernel_size=3),
            tl.MaxPool(pool_size=2),
            tl.Flatten()
        ),
        tl.Serial(  # RNN branch
            tl.LSTM(n_units=64),
            tl.Select([0])  # Select the output, drop the state
        )
    ),
    tl.Concatenate(),
    tl.Residual(
        tl.Dense(d_model),
        tl.Dropout(rate=0.1)
    ),
    tl.Dense(n_classes)
)
```

Sources: 
- [trax/layers/combinators.py:27-136](trax/layers/combinators.py:27-136)
- [trax/layers/combinators.py:138-273](trax/layers/combinators.py:138-273)
- [trax/layers/combinators.py:665-697](trax/layers/combinators.py:665-697)
- [trax/layers/combinators.py:700-720](trax/layers/combinators.py:700-720)

## Debugging and Visualization

When building complex models with many combinators, debugging can be challenging. Trax provides several utilities for this purpose:

- **PrintShape**: Prints the shape of tensors passing through
- **Chunk**: Executes a layer using batch chunks to save memory
- **FlattenList**: Flattens nested lists of tensors

```mermaid
flowchart TD
    subgraph "Debugging Flow"
        input["Input"] --> print1["PrintShape()"]
        print1 --> layers["Model Layers"]
        layers --> print2["PrintShape()"]
        print2 --> output["Output"]
    end
```

Sources: [trax/layers/core.py:310-323](trax/layers/core.py:310-323)

## Relationship with Reversible Layers

Layer combinators can be used with reversible layers to create memory-efficient models. The `ReversibleSerial` combinator, for example, enables training very deep networks with constant memory requirements.

```mermaid
flowchart LR
    subgraph "Reversible Architecture"
        direction LR
        input["Input"] --> revSerial["ReversibleSerial"]
        
        subgraph "ReversibleSerial"
            rev1["ReversibleLayer 1"] --> rev2["ReversibleLayer 2"]
            rev2 --> revN["ReversibleLayer N"]
        end
        
        revSerial --> output["Output"]
        
        note["Note: Can reconstruct<br/>activations during backward<br/>pass, saving memory"]
    end
```

Sources: [trax/layers/reversible.py:200-249](trax/layers/reversible.py:200-249)

## Summary

Layer combinators in Trax provide a powerful, flexible way to build neural networks by composing layers. The stack-based computation model, combined with combinators like `Serial`, `Parallel`, and `Branch`, enables the creation of complex architectures with clean, readable code.

Key benefits of using layer combinators:
- **Modularity**: Build complex models from simple components
- **Readability**: Express network architecture in a clear, functional style
- **Flexibility**: Combine layers in countless ways to implement creative architectures
- **Testability**: Test individual components independently
- **Efficiency**: Create memory-efficient models with reversible combinators

Understanding how to effectively use layer combinators is essential for building sophisticated models in Trax.

Sources: 
- [trax/layers/combinators.py:16-26](trax/layers/combinators.py:16-26)
- [trax/layers/base.py:45-95](trax/layers/base.py:45-95)

---

# Page: Metrics and Loss Layers

# Metrics and Loss Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/__init__.py](trax/layers/__init__.py)
- [trax/layers/metrics.py](trax/layers/metrics.py)
- [trax/layers/metrics_test.py](trax/layers/metrics_test.py)

</details>



Metrics and Loss Layers in Trax provide functionality for measuring model performance and computing loss functions for training. These layers serve as the bridge between model predictions and target values, enabling both evaluation of model accuracy and calculation of gradients for optimization during training.

## Core Concepts

Metric layers in Trax compute scalar values from two or three ndarray inputs:

1. **Model outputs**: Batch of predicted values (typically vectors)
2. **Targets**: Batch of target values (e.g., categories or vectors)
3. **Weights** (optional): Float values for uneven weighting of batch items

Most metric computations follow a common pattern:
1. Compare model output to target values (item-wise)
2. Apply a metric function to generate raw values
3. Combine these values into a single scalar for the batch using aggregation functions (sum, average, weighted-average)

```mermaid
flowchart LR
    subgraph "Metric Layer Input/Output Pattern"
        A["Model Outputs"] --> D["Comparison Function"]
        B["Target Values"] --> D
        C["Weights (optional)"] --> E["Aggregation Function"]
        D --> E
        E --> F["Scalar Output"]
    end
```

Sources: [trax/layers/metrics.py:16-45]()

## Accuracy Metrics

Trax provides several accuracy metrics for classification tasks:

### Category Accuracy Metrics

These metrics evaluate how well a model classifies categorical data:

- **CategoryAccuracy**: Measures the proportion of correctly predicted categories in a batch
- **WeightedCategoryAccuracy**: Like CategoryAccuracy, but with weighted importance for different samples

```mermaid
flowchart TD
    subgraph "Category Accuracy Computation"
        A["Model Outputs (logits)"] --> B["argmax"]
        B --> C["Compare with Targets"]
        C --> D["Count Correct Predictions"]
        D --> E["Divide by Total Count"]
        E --> F["Accuracy Score (0-1)"]
        
        G["Weights (optional)"] --> |"for weighted version"| D
    end
```

Sources: [trax/layers/metrics.py:55-80](), [trax/layers/metrics.py:168-198]()

### Sequence Accuracy Metrics

For tasks involving sequences (like text generation):

- **MaskedSequenceAccuracy**: Computes accuracy for sequences with optional masking for padding positions

```mermaid
flowchart TD
    subgraph "Masked Sequence Accuracy"
        A["Sequence of Predictions"] --> B["Apply argmax"]
        B --> C["Compare with Target Sequence"]
        C --> E["Mask Padding Positions"]
        E --> F["Sequence is Correct if All Valid Positions Match"]
        F --> G["Average Across Batch"]
    end
```

Sources: [trax/layers/metrics.py:317-359]()

## Loss Functions

Loss functions compute optimization targets for training. They generally measure the distance between predictions and targets.

### Cross-Entropy Losses

For classification tasks:

- **CategoryCrossEntropy**: Standard cross-entropy for multiclass classification
- **WeightedCategoryCrossEntropy**: Cross-entropy with sample weighting
- **BinaryCrossEntropy**: Cross-entropy for binary classification

```mermaid
flowchart TD
    subgraph "Cross-Entropy Loss Computation"
        A["Model Outputs (logits)"] --> B["Convert to Probability Distribution"]
        C["Target Categories"] --> D["Convert to One-Hot Vectors"]
        B --> E["Compute Cross-Entropy"]
        D --> E
        E --> F["Average Across Batch"]
        
        G["Label Smoothing (optional)"] --> D
        H["Weights (optional)"] --> |"for weighted version"| F
    end
```

Sources: [trax/layers/metrics.py:201-312]()

### Regression Losses

For predicting continuous values:

- **L2Loss**: Computes mean squared error between predictions and targets
- **SmoothL1Loss**: Huber loss that combines L1 and L2 losses for robustness to outliers

```mermaid
flowchart LR
    subgraph "L2 and Smooth L1 Loss"
        A["Model Outputs"] --> C["Compute Difference"]
        B["Target Values"] --> C
        C --> D["Square Difference (L2) or Smooth (Huber)"]
        D --> E["Apply Weights"]
        E --> F["Average"]
        F --> G["Loss Value"]
    end
```

Sources: [trax/layers/metrics.py:433-486]()

## Advanced Metrics

### F-Score Metrics

F-score metrics balance precision and recall:

- **MacroAveragedFScore**: F-score that treats all classes equally regardless of their frequency
- **WeightedFScore**: F-score weighted by class frequency

```mermaid
flowchart TD
    subgraph "F-Score Metrics"
        A["Model Outputs"] --> B["Extract Predictions (argmax)"]
        B --> C["Compute Precision and Recall per Category"]
        C --> D["Calculate F-Score"]
        D --> E["Average (Macro) or Weighted Average"]
        E --> F["Final F-Score"]
    end
```

Sources: [trax/layers/metrics.py:489-556]()

## Integration with Training System

Metrics and Loss Layers integrate with Trax's training system as follows:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Model"] --> |"Forward Pass"| B["Model Outputs"]
        B --> |"Input to"| C["Loss Layer"]
        D["Target Data"] --> |"Input to"| C
        C --> |"Computed Loss"| E["Optimizer"]
        E --> |"Update Weights"| A
        
        B --> |"Input to"| F["Metric Layers"]
        D --> |"Input to"| F
        F --> G["Evaluation Metrics"]
    end
```

Loss layers typically appear in the definition of a `TrainTask`, while metric layers are used in both `TrainTask` and `EvalTask` configurations. The training system uses the scalar outputs from these layers to update model weights (for losses) and report performance (for metrics).

Sources: [trax/layers/metrics.py:16-45]()

## Layer Hierarchy and Types

The following table summarizes the key metrics and loss layers available in Trax:

| Layer Type | Purpose | Weighted Version | Key Parameters |
|------------|---------|------------------|----------------|
| CategoryAccuracy | Measures classification accuracy | WeightedCategoryAccuracy | None |
| MaskedSequenceAccuracy | Measures accuracy for sequence tasks | Built-in weighting | None |
| CategoryCrossEntropy | Loss for multiclass classification | WeightedCategoryCrossEntropy | label_smoothing |
| BinaryCrossEntropy | Loss for binary classification | N/A | None |
| L2Loss | Mean squared error for regression | Built-in weighting | None |
| SmoothL1Loss | Robust regression loss | Built-in weighting | None |
| MacroAveragedFScore | F-score treating all classes equally | N/A | beta, initial_category_index |
| WeightedFScore | F-score weighted by class frequency | N/A | beta, initial_category_index |

Sources: [trax/layers/metrics.py](), [trax/layers/__init__.py:109-115]()

## Implementation Notes

### Weighting Mechanism

Trax implements a sophisticated weighting mechanism that works correctly in both single-device and multi-device settings. The `_n_weights_per_core` function ensures that weights are properly normalized across multiple devices during distributed training.

### Label Smoothing

Cross-entropy losses support label smoothing, which can help prevent overconfident predictions and improve generalization:

```
target_distributions *= (1. - label_smoothing)
target_distributions += label_smoothing / n_categories
```

This converts hard targets (one-hot vectors) into soft targets by allocating a small probability to non-target categories.

Sources: [trax/layers/metrics.py:637-653]()

## Usage Examples

To use a metric or loss layer:

1. Import the layer from `trax.layers`
2. Create an instance of the layer
3. Call the layer with appropriate inputs

For example, to compute category accuracy:

```python
accuracy_layer = tl.CategoryAccuracy()
accuracy = accuracy_layer([model_outputs, targets])
```

For training purposes, these layers are typically passed to a `TrainTask` or `EvalTask` in the training loop configuration. For more details on training configuration, see [Training System](#2.2).

Sources: [trax/layers/metrics_test.py:25-39]()

---

# Page: Sparse Layers

# Sparse Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/research/sparsity.py](trax/layers/research/sparsity.py)
- [trax/layers/research/sparsity_test.py](trax/layers/research/sparsity_test.py)
- [trax/models/research/configurable_transformer.py](trax/models/research/configurable_transformer.py)
- [trax/models/research/transformer2.py](trax/models/research/transformer2.py)
- [trax/models/research/transformer2_test.py](trax/models/research/transformer2_test.py)
- [trax/supervised/configs/reformer_addition.gin](trax/supervised/configs/reformer_addition.gin)

</details>



## Purpose and Scope

This document covers the sparse layer implementations in the Trax library, which are designed to reduce computational complexity and memory usage compared to traditional dense layers. These layers achieve efficiency by introducing various sparsity patterns in weight matrices and attention mechanisms, making them particularly valuable for large-scale transformer models where standard self-attention mechanisms and feed-forward networks can be computationally expensive.

The sparse layers are primarily found in the `trax.layers.research.sparsity` module and represent experimental implementations aimed at improving model efficiency while maintaining performance.

## Types of Sparse Layers

Trax implements several categories of sparse layers, each addressing different aspects of neural network efficiency:

```mermaid
graph TD
    SparseLayer["Sparse Layers"]
    
    SDenseLayer["Sparse Dense Layers"]
    RevLayer["Reversible Permutation Layers"]
    SAttLayer["Sparse Attention Mechanisms"]
    LCLayer["Local Connectivity Layers"]
    
    SparseLayer --> SDenseLayer
    SparseLayer --> RevLayer
    SparseLayer --> SAttLayer
    SparseLayer --> LCLayer
    
    SDenseLayer --> FactDense["FactoredDense"]
    SDenseLayer --> LRDense["LowRankDense"]
    SDenseLayer --> EDense["EinsumDense"]
    SDenseLayer --> SparseOpt["SparseDenseWithOptions"]
    
    RevLayer --> RevReshape["ReversibleReshapePermute"]
    RevLayer --> RevRandom["ReversibleRandomPermute"]
    
    SAttLayer --> ModCA["ModularCausalAttention"]
    SAttLayer --> ConvCA["ConvCausalAttention"]
    SAttLayer --> LRCA["LowRankCausalAttention"]
    SAttLayer --> MultCA["MultiplicativeCausalAttention"]
    SAttLayer --> MultModCA["MultiplicativeModularCausalAttention"]
    SAttLayer --> MultConvCA["MultiplicativeConvCausalAttention"]
    SAttLayer --> FavorAtt["FavorAttention"]
    
    LCLayer --> LCD["LocallyConnectedDense"]
    LCLayer --> LCVD["LocallyConvDense"]
```

Sources: [trax/layers/research/sparsity.py:1-533]()

### Sparse Dense Layer Options

The core implementation is the `SparseDenseWithOptions` layer, which serves as a configurable sparse alternative to the standard Dense layer:

```python
@assert_shape('...a->...b')
def SparseDenseWithOptions(n_units, d_input=None, sparsity_type=None,
                           sparsity=0, d_lowrank=None, prob_sparse=None,
                           mode=None, use_bias=True, use_bfloat16=False):
  """Configurable sparse version of Dense layer."""
  # ...implementation...
```

This layer supports multiple sparsity types that determine which sparse implementation to use:

| Sparsity Type | Implementation | Description |
|---------------|----------------|-------------|
| None or "None" | `Dense` | Regular dense layer if no sparsity specified |
| "mult" | `FactoredDense` | Factorizes weights to reduce parameter count |
| "lowrank" | `LowRankDense` | Low-rank approximation of weight matrix |
| "einsum" | `EinsumDense` | Efficient implementation using einsum operations |
| "local" | `LocallyConnectedDense` | Module-based local connectivity |
| "local3" | `LocallyConnectedDense` | Module-based with kernel_size=3 |

Sources: [trax/layers/research/sparsity.py:393-432]()

### Factored Dense Layers

The `FactoredDense` layer is one of the most important sparse implementations, which significantly reduces parameter count:

```mermaid
graph TD
    Input["Input Tensor\n(batch, ..., d_in)"]
    
    GatingVecs["Gating Vectors\n(n_modules, d_in)"]
    ProjMatrix["Projection Matrix\n(d_in, d_module)"]
    
    GateProj["Gate and Project\nOperation"]
    
    Output["Output Tensor\n(batch, ..., d_out)"]
    
    Input --> GateProj
    GatingVecs --> GateProj
    ProjMatrix --> GateProj
    
    GateProj --> MergeDims["Merge Dimensions"]
    MergeDims --> AddBias["Add Bias (Optional)"]
    AddBias --> Output
```

This layer treats an activation vector as divided into modules, using an element-wise multiplication (gating) followed by projection to reduce parameters by a factor of approximately `n_modules` compared to a standard Dense layer.

Sources: [trax/layers/research/sparsity.py:463-531]()

### Reversible Permutation Layers

Trax includes two reversible permutation layers that help mix information across different positions in the embedding space without dense connections:

1. `ReversibleReshapePermute`: Uses simple reshapes for fast, reversible permutations, but requires the last dimension to be a power of 2.
   ```python
   @assert_shape('...->...')
   class ReversibleReshapePermute(reversible.ReversibleLayer):
     """Simple and fast, reversible, random-looking permutation layer."""
   ```

2. `ReversibleRandomPermute`: Implements more general random permutations.
   ```python
   @assert_shape('...->...')
   class ReversibleRandomPermute(reversible.ReversibleLayer):
     """Reversible, random permutation layer."""
   ```

Sources: [trax/layers/research/sparsity.py:38-129]()

### Sparse Attention Mechanisms

Several sparse attention mechanisms are implemented to address the quadratic complexity of standard self-attention:

```mermaid
graph TD
    Input["Input Tensor (batch, seq_len, d_model)"]
    
    Projections["Projection Layers (Q, K, V)"]
    
    QHeads["Split into n_heads (Q)"]
    KHeads["Split into n_heads (K)"]
    VHeads["Split into n_heads (V)"]
    
    DotProdAtt["Dot-Product Causal Attention"]
    
    MergeHeads["Merge Attention Heads"]
    
    Output["Output (batch, seq_len, d_model)"]
    
    Input --> Projections
    
    Projections --> QHeads
    Projections --> KHeads
    Projections --> VHeads
    
    QHeads --> DotProdAtt
    KHeads --> DotProdAtt
    VHeads --> DotProdAtt
    
    DotProdAtt --> MergeHeads
    MergeHeads --> Output
    
    subgraph "Sparse Projection Options"
        LCD["LocallyConnectedDense"]
        LCVD["LocallyConvDense"]
        FD["FactoredDense"]
        LRD["LowRankDense"]
    end
    
    Projections -.-> LCD
    Projections -.-> LCVD
    Projections -.-> FD
    Projections -.-> LRD
```

The main sparse attention implementations include:

1. `ModularCausalAttention`: Uses `LocallyConnectedDense` for Q/K/V projections
2. `ConvCausalAttention`: Uses `LocallyConvDense` for projections
3. `LowRankCausalAttention`: Uses low-rank approximations for projections
4. `MultiplicativeCausalAttention`: Uses `FactoredDense` for efficient projections
5. `MultiplicativeModularCausalAttention`: Combines `FactoredDense` with locally connected patterns
6. `MultiplicativeConvCausalAttention`: The most sophisticated variant, combining factored projections with convolutions
7. `FavorAttention`: Implements the FAVOR+ algorithm for efficient linear-time attention

Sources: [trax/layers/research/sparsity.py:183-762]()

### Local Connectivity Layers

Instead of full connectivity between all units, local connectivity layers establish connections between subsets of inputs and outputs:

1. `LocallyConnectedDense`: Splits inputs into modules and processes each with separate weights
   ```python
   @assert_shape('...a->...b')
   def LocallyConnectedDense(n_modules, n_units, kernel_size=1,
                             kernel_initializer=init.GlorotUniformInitializer(),
                             bias_initializer=init.RandomNormalInitializer(1e-6),
                             use_bias=True):
     """Layer using LocallyConnected1d for approximation of Dense layer."""
   ```

2. `LocallyConvDense`: Similar to `LocallyConnectedDense` but uses shared weights (convolutions)
   ```python
   @assert_shape('...a->...b')
   def LocallyConvDense(n_modules, n_units, mode, kernel_size=1,
                        length_kernel_size=1):
     """Layer using local convolutions for approximation of Dense layer."""
   ```

These layers are inspired by convolutional networks and help reduce parameter count by exploiting locality in the data.

Sources: [trax/layers/research/sparsity.py:144-311]()

## Integration with Transformer Models

Sparse layers can be integrated into Transformer models through Trax's `ConfigurableTransformer` architecture:

```mermaid
graph TD
    subgraph "Transformer Architecture"
        InputEmb["Input Embeddings"]
        PosEnc["Positional Encoding"]
        AttLayers["Attention Layers"]
        FFLayers["Feed-Forward Layers"]
        OutLayer["Output Layer"]
        
        InputEmb --> PosEnc
        PosEnc --> AttLayers
        AttLayers --> FFLayers
        FFLayers --> AttLayers
        FFLayers --> OutLayer
    end
    
    subgraph "Sparse Layer Options"
        SparseFF["SparseFF"]
        BlockSparseFF["BlockSparseFF"]
        SwitchSparseFF["SwitchSparseFF"]
        
        SparseAttention["Sparse Attention Options"]
        ModCA["ModularCausalAttention"]
        ConvCA["ConvCausalAttention"]
        LRCA["LowRankCausalAttention"]
        MultCA["MultiplicativeCausalAttention"]
        
        SparseOutLayer["Sparse Output Options"]
        FactDense["FactoredDense"]
        LRDense["LowRankDense"]
        LocalDense["LocallyConnectedDense"]
    end
    
    FFLayers -.-> SparseFF
    FFLayers -.-> BlockSparseFF
    FFLayers -.-> SwitchSparseFF
    
    AttLayers -.-> SparseAttention
    SparseAttention --> ModCA
    SparseAttention --> ConvCA
    SparseAttention --> LRCA
    SparseAttention --> MultCA
    
    OutLayer -.-> SparseOutLayer
    SparseOutLayer --> FactDense
    SparseOutLayer --> LRDense
    SparseOutLayer --> LocalDense
```

The `FeedForwardWithOptions` function in `configurable_transformer.py` allows using sparse feed-forward networks:

```python
def FeedForwardWithOptions(d_model,
                          d_ff,
                          dropout,
                          dropout_shared_axes,
                          ff_activation,
                          ff_dropout,
                          ff_chunk_size,
                          ff_use_sru,
                          ff_sparsity,
                          center_layernorm,
                          mode,
                          use_bfloat16=False,
                          ff_sparsity_type='1inN'):
  """Feed-Forward block with all the options."""
  if ff_sparsity and ff_sparsity_type == '1inN':
    # Use SparseFF
    # ...
  elif ff_sparsity and ff_sparsity_type == 'Block':
    ff = tl.BlockSparseFF(d_ff, n_experts=ff_sparsity, mode=mode)
  elif ff_sparsity and ff_sparsity_type == 'Switch':
    ff = tl.SwitchSparseFF(d_ff, n_experts=ff_sparsity, mode=mode)
  else:
    ff = _FeedForward(d_model, d_ff, dropout, ff_activation, ff_dropout,
                     use_bfloat16, mode)
  # ...
```

The `ConfigurableTransformerLM` model can be configured with sparse layers through parameters like `loss_sparsity_type` and `loss_sparsity` for the output layer:

```python
return tl.Serial(
    # ...
    tl.SparseDenseWithOptions(
        vocab_size, d_input=d_model, sparsity_type=loss_sparsity_type,
        sparsity=loss_sparsity, d_lowrank=loss_d_lowrank,
        prob_sparse=loss_sparsity_prob, mode=mode),
)
```

Sources: [trax/models/research/configurable_transformer.py:37-133](), [trax/models/research/configurable_transformer.py:442-567]()

## Performance and Memory Benefits

The primary benefits of sparse layers are:

1. **Reduced Parameter Count**: Sparse layers have fewer parameters than dense counterparts, reducing memory usage
2. **Improved Computational Efficiency**: Many sparse techniques reduce computational complexity, especially for attention mechanisms
3. **Scalability to Longer Sequences**: Sparse attention mechanisms can handle longer sequences than standard self-attention

For example, `FactoredDense` with a factorization of `n_modules` reduces the parameter count by approximately a factor of `n_modules` compared to a standard Dense layer, while the FAVOR+ attention algorithm reduces the attention complexity from quadratic to linear in sequence length.

## Usage Examples

Here's an example configuration for a Transformer language model with sparse layers:

```python
# Configuration for a Transformer language model with sparse layers
ConfigurableTransformerLM.d_model = 256
ConfigurableTransformerLM.d_ff = 512
ConfigurableTransformerLM.n_heads = 4
ConfigurableTransformerLM.n_layers = 4

# Use sparse feed-forward layer
ConfigurableTransformerLM.ff_sparsity = 8  # 8 modules
ConfigurableTransformerLM.ff_sparsity_type = '1inN'  # Use SparseFF

# Use sparse output layer
ConfigurableTransformerLM.loss_sparsity_type = 'mult'  # Use FactoredDense
ConfigurableTransformerLM.loss_sparsity = 2  # Factor of 2 reduction in parameters

# Use multiplicative causal attention
ConfigurableTransformerLM.attention_type = @MultiplicativeCausalAttention
```

The Gin configuration format can also be used to specify these options, as seen in the reformer addition example:

```python
# Parameters for ConfigurableTransformerLM:
ConfigurableTransformerLM.d_model = 256
ConfigurableTransformerLM.d_ff = 512
ConfigurableTransformerLM.dropout = 0.2
ConfigurableTransformerLM.max_len = 2048
ConfigurableTransformerLM.n_heads = 4
ConfigurableTransformerLM.n_layers = 4
ConfigurableTransformerLM.ff_use_sru = 1
ConfigurableTransformerLM.attention_type = @CausalAttention
```

Sources: [trax/supervised/configs/reformer_addition.gin:98-126]()

## Conclusion

Sparse layers in Trax offer a flexible way to experiment with different sparsity patterns in neural networks, particularly for Transformer models. They provide a trade-off between model capacity and computational efficiency, allowing for larger models and longer sequences to be processed with limited computational resources.

These sparse implementations are particularly valuable for research into more efficient architectures for natural language processing and other sequence-based tasks.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/jaxboard.py](trax/jaxboard.py)
- [trax/layers/acceleration.py](trax/layers/acceleration.py)
- [trax/optimizers/trainer.py](trax/optimizers/trainer.py)
- [trax/optimizers/trainer_test.py](trax/optimizers/trainer_test.py)
- [trax/supervised/history.py](trax/supervised/history.py)
- [trax/supervised/history_test.py](trax/supervised/history_test.py)
- [trax/supervised/mnist_test.py](trax/supervised/mnist_test.py)
- [trax/supervised/trainer_lib.py](trax/supervised/trainer_lib.py)
- [trax/supervised/trainer_lib_test.py](trax/supervised/trainer_lib_test.py)
- [trax/supervised/training.py](trax/supervised/training.py)
- [trax/supervised/training_test.py](trax/supervised/training_test.py)
- [trax/trainer.py](trax/trainer.py)
- [trax/trainer_flags.py](trax/trainer_flags.py)

</details>



The Training System in Trax provides the infrastructure and logic for training neural network models. It manages the training loop, evaluation, optimization, checkpointing, and logging. This component sits between models (defined using the Layer System) and data, orchestrating the entire training process from initialization to completion.

For information about the Layer System that defines models, see [Layer System](#2.1). For details about data processing, see [Data Processing](#2.3).

## Overview

The Training System offers two primary APIs for training models: the original `Trainer` class and the newer `Loop` class, which is intended to replace the former. Both handle similar responsibilities but with different interfaces.

```mermaid
graph TD
    subgraph "Training System Core Components"
        TrainFunction["train() function<br>High-level entry point"] --> |uses either| LoopClass["Loop Class<br>Modern API"]
        TrainFunction --> |uses either| TrainerClass["Trainer Class<br>Original API"]
        
        TrainTask["TrainTask<br>Data + Loss + Optimizer"] --> LoopClass
        EvalTask["EvalTask<br>Data + Metrics"] --> LoopClass
        
        LoopClass --> History["History<br>Metrics tracking"]
        TrainerClass --> History
        
        AcceleratedTrainer["Trainer (optimizers)<br>Multi-device acceleration"] -.-> LoopClass
        AcceleratedTrainer -.-> TrainerClass
    end
    
    subgraph "External Systems"
        Model["Model<br>(Layer stack)"] --> TrainFunction
        Data["Data Streams"] --> TrainTask
        Data --> EvalTask
        Optimizer["Optimizers"] --> TrainTask
        Metrics["Metrics & Loss Layers"] --> TrainTask
        Metrics --> EvalTask
    end
    
    style TrainFunction fill:#ddd,stroke:#333,stroke-width:2px
    style LoopClass fill:#ddd,stroke:#333,stroke-width:2px
    style TrainerClass fill:#ddd,stroke:#333,stroke-width:2px
```

Sources: [trax/supervised/trainer_lib.py:80-520](). [trax/supervised/training.py:70-146]().

## Training Loop Flow

The training loop follows a specific sequence of operations to train a model effectively:

```mermaid
sequenceDiagram
    participant TF as train()
    participant Loop as Loop/Trainer
    participant TT as TrainTask
    participant ET as EvalTask
    participant M as Model
    participant Opt as Optimizer

    TF->>Loop: Initialize with model, tasks
    Loop->>M: Initialize weights (if needed)
    Loop->>Loop: Load checkpoint (if exists)
    
    loop For n_steps
        Loop->>TT: Get next batch
        TT->>Loop: Return batch data
        Loop->>M: Forward pass (compute loss)
        M->>Loop: Return loss & gradients
        Loop->>Opt: Update weights with gradients
        Opt->>Loop: Return updated weights
        Loop->>Loop: Log metrics
        
        alt Time to evaluate
            Loop->>ET: Run evaluation
            ET->>M: Forward pass with eval data
            M->>ET: Return outputs
            ET->>Loop: Return metrics
            Loop->>Loop: Log eval metrics
        end
        
        alt Time to checkpoint
            Loop->>Loop: Save model state
        end
    end
```

Sources: [trax/supervised/training.py:411-486](). [trax/supervised/trainer_lib.py:294-316]().

## Core Components

### High-Level Training API (`train()`)

The `train()` function provides a unified entry point for model training, supporting both the original and modern APIs:

```python
state = trainer_lib.train(
    output_dir='/tmp/trax',
    model=my_model,                     # Model function
    inputs=data_inputs,                 # Data source
    steps=1000,                         # Total training steps
    eval_steps=10,                      # Batches per evaluation
    eval_frequency=100,                 # How often to evaluate
    optimizer=trax_opt.Adam,            # Optimizer to use
    lr_schedule=lr.multifactor(),       # Learning rate schedule
    checkpoint_highest='accuracy',      # Save best models
    use_loop=True                       # Use modern Loop API
)
```

Sources: [trax/supervised/trainer_lib.py:522-720]().

### Loop Class (Modern API)

The `Loop` class is the newer, more flexible API for training. It supports multiple training tasks, interleaved updates, and a cleaner interface:

```python
loop = training.Loop(
    model=model,                       # The model to train
    tasks=[train_task],                # TrainTasks to run
    eval_tasks=[eval_task],            # EvalTasks for metrics
    output_dir='~/trax/my_model',      # For checkpoints and logs
    eval_at=lambda step: step % 100 == 0  # When to evaluate
)
loop.run(n_steps=1000)                 # Run training
```

Sources: [trax/supervised/training.py:100-183](). [trax/supervised/training.py:411-494]().

### Trainer Class (Original API)

The `Trainer` class was the original API for training in Trax:

```python
trainer = trainer_lib.Trainer(
    model=model,
    loss_fn=tl.CrossEntropyLoss(),
    optimizer=trax_opt.Adam(0.01),
    lr_schedule=lr_schedule,
    inputs=input_pipeline
)
trainer.train_epoch(n_steps=1000, n_eval_steps=10)
```

Sources: [trax/supervised/trainer_lib.py:85-189](). [trax/supervised/trainer_lib.py:294-316]().

### Task Definitions

Tasks encapsulate the data, loss functions, and optimization parameters for training and evaluation.

#### TrainTask

A `TrainTask` defines what and how to train:

```python
train_task = training.TrainTask(
    labeled_data=train_stream,              # Data generator
    loss_layer=tl.CrossEntropyLoss(),       # Loss function
    optimizer=trax_opt.Adam(0.01),          # Optimizer
    lr_schedule=lr.warmup_and_rsqrt_decay(  # LR schedule
        n_warmup_steps=100, max_value=0.01),
    n_steps_per_checkpoint=1000             # Checkpoint frequency
)
```

Sources: [trax/supervised/training.py:610-616]().

#### EvalTask

An `EvalTask` defines how to evaluate model performance:

```python
eval_task = training.EvalTask(
    labeled_data=eval_stream,                # Eval data
    metrics=[tl.CrossEntropyLoss(),          # Loss metrics
             tl.Accuracy()],
    metric_names=['loss', 'accuracy'],       # For reporting
    n_eval_batches=10                        # Batches to evaluate
)
```

Sources: [trax/supervised/training.py:624-627]().

## State Management

The Training System maintains training state, including model weights, optimizer state, and metrics history.

### TrainerState and OptState

In the original API, state is managed via named tuples:

```python
TrainerState = collections.namedtuple('_TrainerState', [
    'step',         # Current training step number
    'opt_state',    # OptState (weights, slots, opt_params)
    'history',      # History object tracking metrics
    'model_state',  # Auxiliary state of the model
])

OptState = collections.namedtuple('_OptState', [
    'weights',     # Model weights
    'slots',       # Optimizer state (e.g., momentum)
    'opt_params',  # Optimizer hyperparameters
])
```

Sources: [trax/supervised/trainer_lib.py:50-62]().

### History

The `History` class tracks training and evaluation metrics:

```python
history = trax_history.History()
history.append('train', 'accuracy', step=1000, value=0.85)
history.get('train', 'accuracy')  # Returns [(step, value), ...]
```

Sources: [trax/supervised/history.py:24-86]().

## Acceleration and Optimization

The Training System leverages hardware acceleration and optimization techniques.

### Multi-Device Training

For multi-device training, the system uses data parallelism by distributing batches across devices and aggregating gradients:

```python
# Inside training_step
batch = tl.reshape_by_device(batch, n_devices)  # Split batch
gradients = jax.pmap(compute_gradients)(batch)  # Run on all devices
gradients = fastmath.psum(gradients, 'batch')   # Aggregate gradients
```

Sources: [trax/optimizers/trainer.py:35-63](). [trax/layers/acceleration.py:219-233]().

### Memory-Efficient Training

For large models with memory constraints, the system provides memory-efficient training options:

```python
loop = training.Loop(
    model=large_model,
    tasks=[train_task],
    use_memory_efficient_trainer=True,  # Use memory-efficient mode
    loss_chunk_size=4096                # Process loss in chunks
)
```

Sources: [trax/optimizers/trainer.py:254-376]().

## Integration with Other Systems

The Training System integrates with various other components of Trax:

```mermaid
graph TD
    subgraph "Training System"
        Loop["Loop/Trainer"]
        Tasks["TrainTask/EvalTask"]
        Acceleration["Device Acceleration"]
    end
    
    subgraph "Layer System"
        Model["Model"]
        Loss["Loss Layers"]
        Metrics["Metric Layers"]
    end
    
    subgraph "Data System"
        Inputs["Data Pipeline"]
        Batches["Batch Generation"]
    end
    
    subgraph "Optimization"
        Opt["Optimizers"]
        LR["Learning Rate Schedules"]
        Update["Weight Updates"]
    end
    
    subgraph "Persistence"
        Checkpoints["Checkpointing"]
        Summaries["TensorBoard Summaries"]
    end
    
    Loop --> Tasks
    Loop --> Acceleration
    Loop --> Checkpoints
    Loop --> Summaries
    
    Tasks --> Model
    Tasks --> Loss
    Tasks --> Metrics
    Tasks --> Inputs
    Tasks --> Opt
    Tasks --> LR
    
    Opt --> Update
    Update --> Model
    
    Inputs --> Batches
    Batches --> Tasks
```

Sources: [trax/supervised/training.py:100-170](). [trax/supervised/trainer_lib.py:522-593]().

## Key Training Processes

### Initialization

```python
# In Loop.__init__
self._model.rng = self.new_rng()       # Set random seed
if _is_uninitialized(self._model):     # Check if needs initialization
    self._model.init(self._batch_signature)  # Initialize weights
```

Sources: [trax/supervised/training.py:242-247]().

### Training Step

```python
# In Loop._run_one_step
learning_rate = self._tasks[task_index].learning_rate(step)  # Get LR
batch = self._tasks[task_index].next_batch()                 # Get data
rng = self.new_rng()                                         # New RNG
(loss, stats) = trainer.one_step(                            # Update step
    batch, rng, step=step, learning_rate=learning_rate
)
```

Sources: [trax/supervised/training.py:607-642]().

### Evaluation

```python
# In Loop.run_evals
metrics_weights = (model_weights, evaluator.weights)
metrics_state = (model_state, evaluator.state)
for _ in range(n_batches):
    batch = eval_task.next_batch()
    metric_values, _ = evaluator.metrics_fn(
        batch, metrics_weights, metrics_state, rng
    )
    sums += metric_values
```

Sources: [trax/supervised/training.py:708-761]().

### Checkpointing

```python
# In Loop.save_checkpoint
weights_file = os.path.join(output_dir, prefix + '.pkl.gz')
optimizer_state = self._trainer_per_task[0].optimizer.state
# Save weights, optimizer state, model state, history, etc.
self._save_state_dict(state_dict, weights_file)
```

Sources: [trax/supervised/training.py:869-916](). [trax/supervised/trainer_lib.py:416-443]().

## Summary

The Training System is the core orchestration mechanism in Trax, connecting models, data, and optimization. It provides:

1. Two API options (modern `Loop` and legacy `Trainer`)
2. Flexible task definitions for training and evaluation
3. Built-in support for multi-device acceleration
4. Memory-efficient training options for large models
5. Comprehensive state management and checkpointing
6. Integration with TensorBoard for monitoring and visualization

Through these capabilities, it enables efficient and effective training of neural network models from simple MLPs to large-scale transformers.

Sources: [trax/supervised/training.py:15-35](). [trax/supervised/trainer_lib.py:16-20]().

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/data/__init__.py](trax/data/__init__.py)
- [trax/data/inputs.py](trax/data/inputs.py)
- [trax/data/inputs_test.py](trax/data/inputs_test.py)
- [trax/data/tf_inputs.py](trax/data/tf_inputs.py)
- [trax/data/tf_inputs_test.py](trax/data/tf_inputs_test.py)
- [trax/supervised/configs/c4_trax_data.gin](trax/supervised/configs/c4_trax_data.gin)
- [trax/supervised/configs/transformer_imdb_8gb.gin](trax/supervised/configs/transformer_imdb_8gb.gin)

</details>



The data processing system in Trax provides a flexible, composable framework for loading, transforming, and feeding data into models. This document explains how data pipelines are constructed and the key components used to process data for training and evaluation.

## Overview

Trax's data processing system uses a generator-based approach to create efficient data pipelines. The system emphasizes:

1. **Composability** - Data processing functions can be combined using combinators
2. **Memory efficiency** - Data is processed on-demand using Python generators
3. **Flexibility** - Support for various data sources and transformations

```mermaid
graph TD
    subgraph "Data Processing System"
        A["Data Sources"] --> B["Data Transformations"]
        B --> C["Batching & Bucketing"]
        C --> D["Training Loop"]
    end
    
    D --> E["Models"]
    D --> F["Optimizers"]
```

Sources: [trax/data/inputs.py:92-98](), [trax/data/inputs.py:225-234](), [trax/data/tf_inputs.py:15-89]()

## Data Pipeline Architecture

Trax's data pipeline architecture follows a stream-based design where data flows through a series of transformation functions. Each function takes a generator and returns a new generator with the transformed data.

```mermaid
graph LR
    subgraph "Trax Data Pipeline"
        DS["Data Sources"] --> TR["Transformations"]
        TR --> CM["Combinators"]
        CM --> BT["Batching"]
        BT --> ML["Model Training"]
    end
    
    subgraph "Data Sources"
        TFDS["TFDS()"]
        Files["File streams"]
        Custom["Custom generators"]
    end
    
    subgraph "Transformations"
        Tokenize["Tokenize()"]
        Filter["FilterByLength()"]
        Pad["PadToLength()"]
    end
    
    subgraph "Combinators"
        Serial["Serial()"]
        Parallel["Parallel()"]
    end
    
    DS --- TFDS
    DS --- Files
    DS --- Custom
    TR --- Tokenize
    TR --- Filter
    TR --- Pad
    CM --- Serial
    CM --- Parallel
```

Sources: [trax/data/inputs.py:16-71](), [trax/data/tf_inputs.py:16-17]()

### Core Components

The data processing system consists of three key component types:

1. **Data Sources**: Functions that yield data from various sources (TFDS, files, etc.)
2. **Data Transformations**: Functions that preprocess data (tokenization, filtering, etc.)
3. **Data Combinators**: Functions that combine multiple data sources or transformations

Sources: [trax/data/inputs.py:92-221](), [trax/data/tf_inputs.py:289-358]()

## Data Sources

### TFDS

The `TFDS` function provides access to TensorFlow Datasets. It's a primary data source for many natural language processing and machine learning tasks.

```python
# Example usage of TFDS
train_stream = data.TFDS(
    dataset_name='imdb_reviews',  
    data_dir=None,  # Use default directory
    keys=('text', 'label'),  # Select specific features
    train=True  # Use training split
)
```

Sources: [trax/data/tf_inputs.py:289-358]()

### Data Streams

The `data_streams` function creates a pair of train and eval data sources from a specified dataset.

```python
# Create train and eval data streams
train_stream, eval_stream = data_streams(
    dataset_name='c4',
    data_dir=None,
    preprocess_fn=c4_preprocess,
    input_name='inputs',
    target_name='targets'
)
```

Sources: [trax/data/tf_inputs.py:74-123]()

## Data Transformations

### Tokenization

Tokenization converts text into sequences of integers using a specified vocabulary.

```python
# Tokenize text using a subword vocabulary
tokenized_stream = Tokenize(
    keys=[0],  # Tokenize first element of each tuple
    vocab_type='subword',
    vocab_file='en_8k.subword'
)(text_stream)
```

Sources: [trax/data/tf_inputs.py:404-471](), [trax/data/tf_inputs.py:474-501]()

### Filtering and Truncation

Filtering and truncation operations help control sequence lengths for efficient processing.

| Function | Purpose |
|----------|---------|
| `FilterByLength` | Removes examples exceeding specified length limits |
| `FilterEmptyExamples` | Removes examples with empty arrays |
| `TruncateToLength` | Truncates examples to a maximum length |
| `PadToLength` | Pads examples to a specific length |

Sources: [trax/data/inputs.py:290-404](), [trax/data/tf_inputs.py:991-986]()

### Shuffling and Batching

The `Shuffle` and `Batch` functions prepare data for efficient training.

```python
# Shuffle with a queue size of 1024
shuffled_stream = Shuffle(1024)(stream)

# Batch with a batch size of 32
batched_stream = Batch(32)(shuffled_stream)
```

Sources: [trax/data/inputs.py:225-234](), [trax/data/inputs.py:231-234](), [trax/data/inputs.py:653-720]()

## Data Combinators

### Serial

The `Serial` combinator applies a sequence of data processing functions in order.

```python
# Create a pipeline of data processing functions
input_pipeline = Serial(
    TFDS('imdb_reviews', keys=('text', 'label'), train=True),
    Tokenize(vocab_file='en_8k.subword', keys=[0]),
    Shuffle(1024),
    FilterByLength(max_length=2048),
    Batch(32)
)
```

Sources: [trax/data/inputs.py:92-98]()

### Parallel

The `Parallel` combinator combines multiple data sources, allowing for mixed-source training.

```python
# Combine data from two sources with 2:1 ratio
mixed_stream = Parallel(
    [dataset1_fn, dataset2_fn],
    counters=(2, 1)  # Use twice as many examples from dataset1
)
```

Sources: [trax/data/inputs.py:102-221]()

## Data Flow Process

The following diagram illustrates how data flows through a typical Trax data pipeline:

```mermaid
flowchart TD
    A["Raw Data Source"] --> B["data.TFDS()"]
    B --> C["data.Tokenize()"]
    C --> D["data.Shuffle()"]
    D --> E["data.FilterByLength()"]
    E --> F["data.BucketByLength()"]
    F --> G["data.Batch()"]
    G --> H["Model Training"]
    
    subgraph "Preprocessing"
        C
        D
        E
    end
    
    subgraph "Batching"
        F
        G
    end
```

Sources: [trax/data/inputs.py:16-71](), [trax/supervised/configs/transformer_imdb_8gb.gin:22-52]()

## Specialized Processing Functions

### Bucket by Length

The `BucketByLength` function is crucial for efficient processing of variable-length sequences. It groups examples of similar lengths into buckets, which minimizes padding and improves training efficiency.

```python
# Group examples into buckets by length
bucketed_stream = BucketByLength(
    boundaries=[32, 64, 128, 256, 512],
    batch_sizes=[128, 64, 32, 16, 8, 4],
    length_keys=[0]  # Use the first element for length calculation
)(stream)
```

Sources: [trax/data/inputs.py:407-416](), [trax/data/inputs.py:804-861]()

### Masked Language Modeling (MLM)

For BERT-style pretraining, Trax provides the `MLM` function that creates masked language modeling examples.

```python
# Create masked language modeling examples
mlm_stream = MLM(
    vocab_size=32000,
    max_length=512,
    noise_density=0.15,
    mean_noise_span_length=3.0
)(stream)
```

Sources: [trax/data/inputs.py:418-433](), [trax/supervised/configs/c4_trax_data.gin:59-64]()

## Example Data Pipelines

### Text Classification

A typical data pipeline for text classification tasks:

```python
classification_pipeline = Serial(
    TFDS('imdb_reviews', keys=('text', 'label'), train=True),
    Tokenize(vocab_file='en_8k.subword', keys=[0]),
    Shuffle(1024),
    FilterByLength(max_length=2048, length_keys=[0]),
    BucketByLength(
        boundaries=[32, 64, 128, 256, 512, 1024, 2048],
        batch_sizes=[128, 64, 32, 16, 8, 1, 1, 1],
        length_keys=[0]
    ),
    AddLossWeights()
)
```

Sources: [trax/supervised/configs/transformer_imdb_8gb.gin:22-52]()

### Language Modeling with C4 Dataset

A data pipeline for pretraining language models on the C4 dataset:

```python
c4_pipeline = Serial(
    TFDS('c4/en', keys=('text',), train=True),
    SentencePieceTokenize(),
    MLM(vocab_size=32000, max_length=512),
    FilterEmptyExamples(),
    AppendValue(val={0:[1], 1:[1]}),
    PadToLength(len_map={0: 512, 1: 256}, pad_value={0: 0, 1: 0}),
    AddLossWeights(id_to_mask=0),
    Shuffle(),
    Batch(32)
)
```

Sources: [trax/supervised/configs/c4_trax_data.gin:27-38]()

## Integration with Training System

The data processing system integrates with Trax's training system through the `inputs` parameter of the `train` function:

```python
train.inputs = @trax.data.make_inputs
make_inputs.train_stream = [
  @training/data.TFDS(),
  @data.Tokenize(),
  @data.Shuffle(),
  # Other data processing functions...
]
```

Sources: [trax/supervised/configs/transformer_imdb_8gb.gin:71](), [trax/supervised/configs/c4_trax_data.gin:90]()

## Common Data Processing Patterns

### Memory Efficiency Techniques

1. **Generator-based processing**: All operations use Python generators to process data on-demand
2. **Bucketing**: Group examples of similar lengths to minimize padding
3. **Filtering**: Remove examples that are too long or too short
4. **Prefetching**: Use `Prefetch` to load data in advance while the model processes the current batch

Sources: [trax/data/inputs.py:589-600](), [trax/data/inputs.py:804-861]()

### Customization

The data processing system is highly customizable. You can create custom functions and insert them into the pipeline:

```python
# Insert a custom function into the pipeline
custom_pipeline = Serial(
    data_source,
    lambda g: map(lambda x: preprocess_fn(x), g),
    Shuffle(1024),
    Batch(32)
)
```

Sources: [trax/data/inputs.py:340-351](), [trax/supervised/configs/transformer_imdb_8gb.gin:22-52]()

## Conclusion

Trax's data processing system provides a flexible, composable framework for creating efficient data pipelines. By combining data sources, transformations, and combinators, you can create custom pipelines tailored to specific tasks. The generator-based approach ensures memory efficiency, making it possible to work with large datasets effectively.

For information on the Layer System that consumes this processed data, see [Layer System](#2.1).

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/research/rel_attention.py](trax/layers/research/rel_attention.py)
- [trax/layers/research/rel_attention_test.py](trax/layers/research/rel_attention_test.py)
- [trax/layers/research/resampling.py](trax/layers/research/resampling.py)
- [trax/layers/rnn.py](trax/layers/rnn.py)
- [trax/models/__init__.py](trax/models/__init__.py)
- [trax/models/atari_cnn.py](trax/models/atari_cnn.py)
- [trax/models/atari_cnn_test.py](trax/models/atari_cnn_test.py)
- [trax/models/neural_gpu.py](trax/models/neural_gpu.py)
- [trax/models/neural_gpu_test.py](trax/models/neural_gpu_test.py)
- [trax/models/resnet.py](trax/models/resnet.py)
- [trax/models/resnet_test.py](trax/models/resnet_test.py)
- [trax/models/rl_test.py](trax/models/rl_test.py)
- [trax/models/rnn.py](trax/models/rnn.py)
- [trax/models/rnn_test.py](trax/models/rnn_test.py)
- [trax/models/transformer.py](trax/models/transformer.py)
- [trax/models/transformer_test.py](trax/models/transformer_test.py)

</details>



## Purpose and Scope

This document provides an overview of the neural network model implementations in Trax. These models are built on top of the [Layer System](#2.1) and can be integrated with the [Training System](#2.2) for efficient experimentation and learning. We cover sequence models like Transformers and RNNs, vision models like ResNet, and reinforcement learning models, as well as their relationships and key implementations.

## Model Hierarchy

The models in Trax are organized into multiple categories based on their architecture and intended applications:

```mermaid
graph TD
    subgraph "Trax Models"
        A["Models"] --> B["Sequence Models"]
        A --> C["Vision Models"]
        A --> D["Reinforcement Learning Models"]
        
        B --> E["Transformer"]
        B --> F["RNN"]
        B --> G["Reformer"]
        
        E --> H["TransformerLM"]
        E --> I["TransformerEncoder"]
        E --> J["TransformerDecoder"]
        
        F --> K["RNNLM"]
        F --> L["GRULM"]
        F --> M["LSTMSeq2SeqAttn"]
        
        G --> N["ReformerLM"]
        G --> O["ReformerShortenLM"]
        
        C --> P["ResNet50"]
        C --> Q["WideResnet"]
        C --> R["AtariCNN"]
        
        D --> S["Policy"]
        D --> T["Value"]
        D --> U["PolicyAndValue"]
        D --> V["Quality"]
    end
```

Sources: [trax/models/__init__.py:16-92](), [trax/models/transformer.py:16-617](), [trax/models/rnn.py:16-227]()

## Sequence Models

### Transformer Models

Transformer architectures are based on the "Attention Is All You Need" paper and form a core part of Trax's sequence processing capabilities.

```mermaid
graph TD
    subgraph "Transformer Models"
        A["Transformer"] --> B["Input Embedding"]
        A --> C["Encoder Stack"]
        A --> D["Decoder Stack"]
        A --> E["Output Linear"]
        
        C --> F["EncoderBlock × n_encoder_layers"]
        F --> G["Self-Attention"]
        F --> H["FeedForward"]
        
        D --> I["DecoderBlock × n_decoder_layers"]
        I --> J["Causal Self-Attention"]
        I --> K["Encoder-Decoder Attention"]
        I --> L["FeedForward"]
        
        M["TransformerLM"] --> N["Embedding"]
        M --> O["ShiftRight"]
        M --> P["PositionalEncoding"]
        M --> Q["DecoderBlock × n_layers"]
        M --> R["Dense(vocab_size)"]
    end
```

The Transformer model components include:

- **TransformerLM** [trax/models/transformer.py:193-264](): A language model using only the decoder part of the Transformer. It takes token sequences and outputs next-token predictions.

- **TransformerEncoder** [trax/models/transformer.py:37-108](): Implements a Transformer encoder for classification tasks. Processes input sequences and produces fixed-size representations.

- **TransformerDecoder** [trax/models/transformer.py:111-190](): Implements a Transformer decoder that can generate sequences based on encoded representations.

- **Transformer** [trax/models/transformer.py:267-390](): The complete encoder-decoder model for sequence-to-sequence tasks like translation.

Key architectural elements:

- **EncoderBlock** [trax/models/transformer.py:393-449](): Self-attention followed by feed-forward layers
- **DecoderBlock** [trax/models/transformer.py:452-509](): Causal attention, encoder-decoder attention, and feed-forward layers
- **EncoderDecoderBlock** [trax/models/transformer.py:512-578](): Specialized blocks for the encoder-decoder interface

Sources: [trax/models/transformer.py:16-617]()

### RNN Models

Recurrent Neural Network models provide sequence processing with state retention capabilities:

```mermaid
graph TD
    subgraph "RNN Models"
        A["RNNLM"] --> B["ShiftRight"]
        A --> C["Embedding"]
        A --> D["MultiRNNCell"]
        A --> E["Dense(vocab_size)"]
        
        D --> F["LSTMCell × n_layers"]
        
        G["GRULM"] --> H["ShiftRight"]
        G --> I["Embedding"]
        G --> J["GRU × n_layers"]
        G --> K["Dense(vocab_size)"]
        
        L["LSTMSeq2SeqAttn"] --> M["LSTM Encoder"]
        L --> N["LSTM Decoder"]
        L --> O["AttentionQKV"]
        L --> P["Dense(target_vocab_size)"]
    end
```

The main RNN-based models are:

- **RNNLM** [trax/models/rnn.py:22-85](): A language model using LSTM cells, predicting the next token in a sequence.

- **GRULM** [trax/models/rnn.py:88-122](): A language model using GRU cells, similar to RNNLM but with a different cell type.

- **LSTMSeq2SeqAttn** [trax/models/rnn.py:127-226](): A sequence-to-sequence model with an LSTM encoder, LSTM decoder, and attention mechanism. Suitable for translation and similar tasks.

Key components:

- **LSTMCell** [trax/layers/rnn.py:28-77](): Implementation of Long Short-Term Memory cell
- **GRUCell** [trax/layers/rnn.py:134-180](): Implementation of Gated Recurrent Unit cell

Sources: [trax/models/rnn.py:16-227](), [trax/layers/rnn.py:16-367]()

### Reformer Models

Reformer models are memory-efficient Transformer variants that can process longer sequences:

- **ReformerLM**: A language model using the Reformer architecture, employing memory-efficient techniques
- **ReformerShortenLM**: A Reformer language model with input sequence length reduction capabilities

The Reformer improves memory efficiency through:
- Locality-sensitive hashing for attention computation
- Reversible residual layers for memory-efficient backpropagation

Sources: Referenced in [trax/models/__init__.py:26]()

## Vision Models

### ResNet Models

Residual Networks for computer vision tasks:

```mermaid
graph TD
    subgraph "ResNet Architecture"
        A["Resnet50"] --> B["Initial Conv + Pool"]
        A --> C["ConvBlock + IdentityBlocks"]
        A --> D["ConvBlock + IdentityBlocks"]
        A --> E["ConvBlock + IdentityBlocks"]
        A --> F["ConvBlock + IdentityBlocks"]
        A --> G["AvgPool"]
        A --> H["Dense(n_output_classes)"]
        
        I["ConvBlock"] --> J["Conv(1×1)"]
        I --> K["BatchNorm + ReLU"]
        I --> L["Conv(3×3)"]
        I --> M["BatchNorm + ReLU"]
        I --> N["Conv(1×1)"]
        I --> O["BatchNorm"]
        I --> P["Residual Connection"]
        I --> Q["ReLU"]
        
        R["IdentityBlock"] --> S["Conv(1×1)"]
        R --> T["BatchNorm + ReLU"]
        R --> U["Conv(3×3)"]
        R --> V["BatchNorm + ReLU"]
        R --> W["Conv(1×1)"]
        R --> X["BatchNorm"]
        R --> Y["Residual Connection"]
        R --> Z["ReLU"]
    end
```

The ResNet implementations include:

- **Resnet50** [trax/models/resnet.py:67-115](): A 50-layer ResNet for image classification, using residual connections to enable training very deep networks.

- **WideResnet** [trax/models/resnet.py:144-172](): A variant of ResNet with wider layers instead of greater depth, often used for CIFAR-10/100 classification.

Key building blocks:

- **ConvBlock** [trax/models/resnet.py:21-43](): Convolutional block with residual connection
- **IdentityBlock** [trax/models/resnet.py:46-64](): Residual block without dimension change

Sources: [trax/models/resnet.py:16-173]()

### Atari CNN Models

Models specifically designed for reinforcement learning in Atari environments:

```mermaid
graph TD
    subgraph "Atari CNN Models"
        A["AtariCnn"] --> B["BytesToFloats"]
        A --> C["FrameStack(n_frames)"]
        A --> D["Conv Layers"]
        A --> E["Flatten"]
        A --> F["Dense + ReLU"]
        
        G["AtariCnnBody"] --> H["BytesToFloats"]
        G --> I["FrameStack(n_frames)"]
        G --> J["Conv Layers (DQN Architecture)"]
        G --> K["Flatten"]
        G --> L["Dense + ReLU"]
        
        M["FrameStackMLP"] --> N["FrameStack(n_frames)"]
        M --> O["Dense Layers"]
    end
```

The CNN models for Atari games include:

- **AtariCnn** [trax/models/atari_cnn.py:41-58](): A simple CNN for processing Atari game frames, with two convolutional layers.

- **AtariCnnBody** [trax/models/atari_cnn.py:61-85](): A more complex CNN matching the architecture used in original DQN papers, with three convolutional layers.

- **FrameStackMLP** [trax/models/atari_cnn.py:88-97](): A multilayer perceptron for environments where full CNN processing isn't needed.

Key function:
- **_FrameStack** [trax/models/atari_cnn.py:21-33](): Stacks multiple consecutive frames together along the channel dimension

Sources: [trax/models/atari_cnn.py:16-102]()

## Neural GPU Model

The Neural GPU is a specialized architecture for algorithmic tasks:

```mermaid
graph TD
    subgraph "Neural GPU"
        A["NeuralGPU"] --> B["Embedding(vocab_size, d_feature)"]
        A --> C["ConvDiagonalGRU × steps"]
        A --> D["Dense(vocab_size)"]
        
        E["ConvDiagonalGRU"] --> F["Conv(units, kernel_size)"]
        E --> G["DiagonalGate"]
        E --> H["HardSigmoid"]
        E --> I["HardTanh"]
    end
```

- **NeuralGPU** [trax/models/neural_gpu.py:58-77](): Implements the Neural GPU architecture for sequence-to-sequence tasks like arithmetic or sorting, using convolutional GRU cells with diagonal gating.

Sources: [trax/models/neural_gpu.py:16-78]()

## Reinforcement Learning Models

Models specialized for reinforcement learning tasks:

```mermaid
graph TD
    subgraph "RL Models"
        A["Policy"] --> B["Policy Head Network"]
        A --> C["Distribution Parameters"]
        
        D["Value"] --> E["Value Network"]
        D --> F["State Value"]
        
        G["PolicyAndValue"] --> H["Shared Network"]
        H --> I["Policy Head"]
        H --> J["Value Head"]
        
        K["Quality"] --> L["Q-function Network"]
        K --> M["Action Values"]
    end
```

- **Policy**: Represents a policy mapping states to action distributions
- **Value**: Represents a value function estimating expected returns from states
- **PolicyAndValue**: Joint model representing both policy and value function
- **Quality**: Represents a Q-function for state-action value estimation

Sources: Referenced in [trax/models/__init__.py:84-87]()

## Model Configuration and Customization

Trax uses Gin configuration for flexible model construction. The models module provides pre-configured model factories that can be customized:

```python
# Example of model instantiation
from trax.models import transformer

# Create a TransformerLM model
model = transformer.TransformerLM(
    vocab_size=32000,
    d_model=512,
    d_ff=2048,
    n_layers=6,
    n_heads=8,
    max_len=2048,
    mode='train'
)
```

Model configurations include standard hyperparameters like:
- Vocabulary sizes for embedding layers
- Hidden dimension sizes (`d_model`, `d_ff`)
- Number of layers and attention heads
- Maximum sequence lengths
- Dropout rates
- Training/evaluation mode

Sources: [trax/models/__init__.py:37-92](), [trax/models/transformer.py:25-34]()

## Research Models

Beyond the standard models, Trax includes several research variants:

- **BERT**: Bidirectional Encoder Representations from Transformers
- **ConfigurableTransformer**: Transformer with highly configurable parameters
- **ReZeroTransformer**: Transformer with ReZero initialization
- **LayerDropTransformer**: Transformer with layer dropping for regularization
- **Transformer2**: Enhanced Transformer variant
- **HourglassLM**: Hourglass-shaped language model

Sources: Referenced in [trax/models/__init__.py:27-34](), [trax/models/__init__.py:47-56](), [trax/models/__init__.py:63-76](), [trax/models/__init__.py:81-92]()

## Table of Model Variants and Applications

| Model Category | Variants | Key Applications |
|----------------|----------|------------------|
| Transformer | TransformerLM, TransformerEncoder, TransformerDecoder, Transformer | Language modeling, Classification, Translation |
| RNN | RNNLM, GRULM, LSTMSeq2SeqAttn | Language modeling, Sequence generation, Translation |
| Reformer | ReformerLM, ReformerShortenLM | Long-sequence language modeling |
| ResNet | Resnet50, WideResnet | Image classification |
| Atari CNN | AtariCnn, AtariCnnBody | Reinforcement learning for Atari games |
| Neural GPU | NeuralGPU | Algorithmic tasks (sorting, arithmetic) |
| RL | Policy, Value, PolicyAndValue, Quality | Reinforcement learning agents |

Sources: [trax/models/__init__.py:16-92]()

---

# Page: Transformer Architecture

# Transformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/rnn.py](trax/layers/rnn.py)
- [trax/models/atari_cnn.py](trax/models/atari_cnn.py)
- [trax/models/atari_cnn_test.py](trax/models/atari_cnn_test.py)
- [trax/models/neural_gpu.py](trax/models/neural_gpu.py)
- [trax/models/neural_gpu_test.py](trax/models/neural_gpu_test.py)
- [trax/models/resnet.py](trax/models/resnet.py)
- [trax/models/resnet_test.py](trax/models/resnet_test.py)
- [trax/models/rl_test.py](trax/models/rl_test.py)
- [trax/models/rnn.py](trax/models/rnn.py)
- [trax/models/rnn_test.py](trax/models/rnn_test.py)
- [trax/models/transformer.py](trax/models/transformer.py)
- [trax/models/transformer_test.py](trax/models/transformer_test.py)

</details>



The Transformer architecture is a powerful sequence-to-sequence model that uses self-attention mechanisms instead of recurrence or convolutions. This document details the implementation of Transformer models in Trax, following the architecture described in the paper [Attention Is All You Need](https://arxiv.org/abs/1706.03762). For information about memory-efficient Transformer variants, see [Reformer Architecture](#3.2).

## Overview

The Transformer architecture in Trax supports several configurations:

1. **Transformer Encoder** - For classification tasks
2. **Transformer Decoder** - For autoregressive generation
3. **Transformer Language Model (LM)** - For language modeling tasks
4. **Full Transformer** - Encoder-decoder architecture for sequence-to-sequence tasks

These implementations are defined in the transformer.py file with sensible defaults that can be customized.

Sources: [trax/models/transformer.py:16-20](), [trax/models/transformer.py:25-34]()

## Architecture Components

```mermaid
graph TD
    subgraph "Transformer Architecture"
        I["Input Tokens"] --> EMB["Embedding Layer"]
        EMB --> PE["Positional Encoding"]
        PE --> ENC["Encoder Stack"]
        ENC --> OUT["Output Layer"]

        subgraph "Encoder Block Structure"
            ATT["Self-Attention"] --> ADD1["Add & Normalize"]
            ADD1 --> FFN["Feed-Forward Network"]
            FFN --> ADD2["Add & Normalize"]
        end

        subgraph "Decoder Block Structure"
            SATT["Masked Self-Attention"] --> ADDD1["Add & Normalize"]
            ADDD1 --> CATT["Cross-Attention"] 
            CATT --> ADDD2["Add & Normalize"]
            ADDD2 --> FFND["Feed-Forward Network"]
            FFND --> ADDD3["Add & Normalize"]
        end
    end
```

Sources: [trax/models/transformer.py:37-108](), [trax/models/transformer.py:111-172](), [trax/models/transformer.py:193-264](), [trax/models/transformer.py:267-390]()

### Self-Attention Mechanism

At the core of the Transformer architecture is the self-attention mechanism, which allows the model to weigh the importance of different input tokens when processing a specific token.

```mermaid
graph LR
    subgraph "Self-Attention Mechanism"
        Q["Queries"] --> ATT["Attention\nQK^T / sqrt(d_k)"]
        K["Keys"] --> ATT
        ATT --> SM["SoftMax"]
        SM --> WV["Weighted Values"]
        V["Values"] --> WV
        WV --> OUT["Output"]
    end
```

Sources: [trax/models/transformer.py:393-449](), [trax/models/transformer.py:452-508]()

## Transformer Models in Trax

### TransformerEncoder

The `TransformerEncoder` is designed for classification tasks. It processes input tokens and produces a fixed-size representation suitable for N-way classification.

```mermaid
graph TD
    subgraph "TransformerEncoder"
        INP["Input Tokens"] --> BRANCH["Branch([], PaddingMask())"]
        BRANCH --> EMB["Embedding Layer"]
        EMB --> DROP["Dropout"]
        DROP --> POS["Positional Encoding"]
        POS --> ENCB["Encoder Blocks × n_layers"]
        ENCB --> SEL["Select([0], n_in=2)"]
        SEL --> NORM["LayerNorm"]
        NORM --> MEAN["Mean(axis=1)"]
        MEAN --> DENSE["Dense(n_classes)"]
    end
```

The `TransformerEncoder` function creates a model that:
1. Takes token IDs as input (shape: batch_size, sequence_length)
2. Processes them through embedding, positional encoding, and encoder blocks
3. Outputs activations over n_classes (shape: batch_size, n_classes)

Sources: [trax/models/transformer.py:37-108]()

### TransformerDecoder

The `TransformerDecoder` generates sequences autoregressively, using causal attention to ensure each position can only attend to previous positions.

```mermaid
graph TD
    subgraph "TransformerDecoder"
        INP["Input (Tokens or Activations)"] --> EMB["Embedding/Dense Layer"]
        EMB --> DROP["Dropout"]
        DROP --> POS["Positional Encoding"]
        POS --> DECB["Decoder Blocks × n_layers"]
        DECB --> NORM["LayerNorm"]
    end
```

The `TransformerDecoder` accepts either token IDs or activation vectors and produces activation vectors that can be further processed.

Sources: [trax/models/transformer.py:111-190]()

### TransformerLM

The `TransformerLM` implements an autoregressive language model based on the Transformer decoder.

```mermaid
graph TD
    subgraph "TransformerLM"
        INP["Input Tokens"] --> SHIFT["ShiftRight"]
        SHIFT --> EMB["Embedding"]
        EMB --> DROP["Dropout"]
        DROP --> POS["Positional Encoding"]
        POS --> DECB["Decoder Blocks × n_layers"]
        DECB --> NORM["LayerNorm"]
        NORM --> DENSE["Dense(vocab_size)"]
    end
```

The `TransformerLM` takes token IDs as input and outputs logits over vocabulary for each position, suitable for next-token prediction.

Sources: [trax/models/transformer.py:193-264]()

### Full Transformer (Encoder-Decoder)

The complete `Transformer` model combines an encoder and decoder for sequence-to-sequence tasks like translation.

```mermaid
graph TD
    subgraph "Transformer (Encoder-Decoder)"
        INP["Input & Target"] --> SEL1["Select([0, 1, 1])"]
        SEL1 --> BRANCH["Branch([], PaddingMask())"]
        BRANCH --> ENC["Encoder"]
        ENC --> SEL2["Select([2, 1, 0])"]
        SEL2 --> SHIFT["ShiftRight"]
        SHIFT --> EMB["Target Embedding"]
        EMB --> DROP["Dropout"]
        DROP --> POS["Positional Encoding"]
        POS --> MASK["EncoderDecoderMask"]
        MASK --> DECB["Encoder-Decoder Blocks × n_layers"]
        DECB --> NORM["LayerNorm"]
        NORM --> SEL3["Select([0], n_in=3)"]
        SEL3 --> DENSE["Dense(output_vocab_size)"]
    end
```

The full `Transformer` function:
1. Takes source and target token IDs as input
2. Encodes the source sequence
3. Decodes with attention to the encoded source
4. Outputs logits over the target vocabulary

Sources: [trax/models/transformer.py:267-390]()

## Building Blocks of the Transformer

### Encoder Block

The encoder block is the fundamental component of the encoder stack:

```mermaid
graph TD
    subgraph "EncoderBlock"
        IN["Input & Mask"] --> RES1["Residual Block 1"]
        
        subgraph "Residual Block 1"
            LN1["LayerNorm"] --> ATT["Attention"]
            ATT --> DROP1["Dropout"]
        end
        
        RES1 --> RES2["Residual Block 2"]
        
        subgraph "Residual Block 2"
            LN2["LayerNorm"] --> FF["FeedForwardBlock"]
            FF --> DROP2["Dropout"]
        end
    end
```

Each encoder block consists of:
1. Self-attention with residual connection and layer normalization
2. Feed-forward network with residual connection and layer normalization

Sources: [trax/models/transformer.py:393-449]()

### Decoder Block

The decoder block includes masked self-attention to prevent looking at future tokens:

```mermaid
graph TD
    subgraph "DecoderBlock"
        IN["Input"] --> RES1["Residual Block 1"]
        
        subgraph "Residual Block 1"
            LN1["LayerNorm"] --> CATT["CausalAttention"]
            CATT --> DROP1["Dropout"]
        end
        
        RES1 --> RES2["Residual Block 2"]
        
        subgraph "Residual Block 2"
            LN2["LayerNorm"] --> FF["FeedForwardBlock"]
            FF --> DROP2["Dropout"]
        end
    end
```

The decoder block uses causal attention to ensure autoregressive generation.

Sources: [trax/models/transformer.py:452-509]()

### Encoder-Decoder Block

The encoder-decoder block adds cross-attention between encoder and decoder:

```mermaid
graph TD
    subgraph "EncoderDecoderBlock"
        IN["Decoder Input, Mask, Encoder Output"] --> RES1["Residual Block 1"]
        
        subgraph "Residual Block 1"
            LN1["LayerNorm"] --> CATT["CausalAttention"]
            CATT --> DROP1["Dropout"]
        end
        
        RES1 --> RES2["Residual Block 2"]
        
        subgraph "Residual Block 2"
            LN2["LayerNorm"] --> SEL["Select([0, 2, 2, 1, 2])"]
            SEL --> ATTN["AttentionQKV"]
            ATTN --> DROP2["Dropout"]
        end
        
        RES2 --> RES3["Residual Block 3"]
        
        subgraph "Residual Block 3"
            LN3["LayerNorm"] --> FF["FeedForwardBlock"]
            FF --> DROP3["Dropout"]
        end
    end
```

The encoder-decoder block includes:
1. Causal self-attention for the decoder input
2. Cross-attention between decoder queries and encoder keys/values
3. Feed-forward network

Sources: [trax/models/transformer.py:512-578]()

### Feed-Forward Block

The feed-forward block is used in all encoder and decoder blocks:

```mermaid
graph LR
    subgraph "FeedForwardBlock"
        IN["Input"] --> DENSE1["Dense(d_ff)"]
        DENSE1 --> ACT["Activation"]
        ACT --> DROP["Dropout"]
        DROP --> DENSE2["Dense(d_model)"]
    end
```

This block expands the dimension to `d_ff`, applies a non-linearity, and projects back to `d_model`.

Sources: [trax/models/transformer.py:581-616]()

## Default Parameters

Trax provides reasonable defaults for Transformer models:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `d_model` | 512 | Embedding dimension |
| `d_ff` | 2048 | Feed-forward network dimension |
| `n_layers` | 6 | Number of encoder/decoder layers |
| `n_heads` | 8 | Number of attention heads |
| `max_sequence_length` | 2048 | Maximum sequence length for positional encoding |
| `dropout_rate` | 0.1 | Dropout probability |
| `ff_activation_type` | `tl.Relu` | Activation function in feed-forward networks |

Sources: [trax/models/transformer.py:25-34]()

## Code Mapping to Architecture Components

This table shows the mapping between Transformer components and their implementation in the codebase:

| Architectural Component | Implementation |
|-------------------------|----------------|
| Transformer Encoder | `TransformerEncoder` function [trax/models/transformer.py:37-108]() |
| Transformer Decoder | `TransformerDecoder` function [trax/models/transformer.py:111-190]() |
| Transformer Language Model | `TransformerLM` function [trax/models/transformer.py:193-264]() |
| Full Transformer | `Transformer` function [trax/models/transformer.py:267-390]() |
| Encoder Block | `_EncoderBlock` function [trax/models/transformer.py:393-449]() |
| Decoder Block | `_DecoderBlock` function [trax/models/transformer.py:452-509]() |
| Encoder-Decoder Block | `_EncoderDecoderBlock` function [trax/models/transformer.py:512-578]() |
| Feed-Forward Block | `_FeedForwardBlock` function [trax/models/transformer.py:581-616]() |

## Differences from RNN Models

Unlike RNN-based sequence models in Trax (such as LSTM and GRU), Transformer models:

1. Process all positions in parallel during training
2. Use attention mechanisms instead of recurrence
3. Have no inherent sequential bias (positional encoding is added)
4. Scale better with data and model size

For comparison with RNN approaches, see the implementations in [trax/models/rnn.py]().

Sources: [trax/models/transformer.py:16-20](), [trax/models/rnn.py:22-226]()

---

# Page: Reformer Architecture

# Reformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/research/efficient_attention.py](trax/layers/research/efficient_attention.py)
- [trax/layers/research/efficient_attention_test.py](trax/layers/research/efficient_attention_test.py)
- [trax/layers/research/position_encodings.py](trax/layers/research/position_encodings.py)
- [trax/layers/research/position_encodings_test.py](trax/layers/research/position_encodings_test.py)
- [trax/models/reformer/reformer.py](trax/models/reformer/reformer.py)
- [trax/models/reformer/reformer_test.py](trax/models/reformer/reformer_test.py)
- [trax/supervised/configs/c4.gin](trax/supervised/configs/c4.gin)
- [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin](trax/supervised/configs/c4_pretrain_16gb_adafactor.gin)
- [trax/supervised/configs/sparse_c4_pretrain_16gb_adafactor.gin](trax/supervised/configs/sparse_c4_pretrain_16gb_adafactor.gin)
- [trax/supervised/configs/sparse_lm1b_pretrain_16gb.gin](trax/supervised/configs/sparse_lm1b_pretrain_16gb.gin)

</details>



The Reformer architecture is a memory-efficient variant of the Transformer designed to handle significantly longer sequences while maintaining comparable performance. This document covers the implementation and components of the Reformer in Trax. For information about the standard Transformer architecture, see [Transformer Architecture](#3.1).

## Overview

The standard Transformer has achieved impressive results across many tasks but suffers from quadratic memory requirements with respect to sequence length, primarily due to its attention mechanism. The Reformer introduces several innovations to dramatically reduce memory usage:

1. **Reversible Layers**: Allow activations to be recomputed during backpropagation rather than stored
2. **LSH Self-Attention**: Uses locality-sensitive hashing to approximate attention with lower complexity
3. **Chunked Feed-Forward Networks**: Process feed-forward computations in smaller chunks
4. **Axial Positional Encodings**: More parameter-efficient position representations

These techniques enable Reformer models to process sequences of tens of thousands of tokens on standard hardware, compared to the typical 512-2048 token limit of standard Transformers.

Sources: [trax/models/reformer/reformer.py:16-22]()

## High-Level Architecture

The Reformer architecture diagram below shows the main components and their relationships:

```mermaid
graph TD
    subgraph "Reformer Models"
        ReformerLM["ReformerLM"] --> |"Uses"| DecBlocks["Decoder Blocks"]
        ReformerShortenLM["ReformerShortenLM"] --> |"Uses"| DecBlocks
        Reformer["Encoder-Decoder Reformer"] --> |"Uses"| EncBlocks["Encoder Blocks"]
        Reformer --> |"Uses"| EncDecBlocks["Encoder-Decoder Blocks"]
    end
    
    subgraph "Memory-Efficient Components"
        RevLayers["Reversible Layers"] --> |"Enables"| DecBlocks
        RevLayers --> |"Enables"| EncBlocks
        RevLayers --> |"Enables"| EncDecBlocks
        
        LSHAttn["LSH Self-Attention"] --> |"Used in"| DecBlocks
        LSHAttn --> |"Used in"| EncBlocks
        
        AxialPos["Axial Positional Encoding"] --> |"Used in"| ReformerLM
        AxialPos --> |"Used in"| ReformerShortenLM
        AxialPos --> |"Used in"| Reformer
        
        ChunkedFF["Chunked Feed-Forward"] --> |"Used in"| DecBlocks
        ChunkedFF --> |"Used in"| EncBlocks
        ChunkedFF --> |"Used in"| EncDecBlocks
    end
```

This architecture leverages multiple memory-saving techniques that work in concert to enable efficient processing of very long sequences.

Sources: [trax/models/reformer/reformer.py:27-208](), [trax/models/reformer/reformer.py:474-592]()

## Core Components

### Reversible Residual Layers

Reversible layers are a fundamental memory-saving feature in the Reformer. In standard neural networks, activations from every layer must be stored for the backward pass. Reversible layers eliminate this requirement by allowing activations to be reconstructed during backpropagation.

```mermaid
graph LR
    subgraph "Reversible Layer"
        x1["x₁"] --> |"+"| y1["y₁ = x₁ + Attn(x₂)"]
        x2["x₂"] --> |"Used in"| Attn["Attention"]
        Attn --> |"Output"| Add1["+"]
        Add1 --> y1
        
        y1 --> |"Used in"| FF["FeedForward"]
        FF --> |"Output"| Add2["+"]
        x2 --> |"+"| y2["y₂ = x₂ + FF(y₁)"]
        Add2 --> y2
        
        subgraph "Backward Recovery"
            y1b["y₁"] --> |"Saved"| Keep["Keep"]
            y2b["y₂"] --> |"- FF(y₁)"| x2b["x₂"]
            x2b --> |"Used to recover"| x1b["x₁ = y₁ - Attn(x₂)"]
        end
    end
```

The implementation uses `ReversibleHalfResidual` for each update step and `ReversibleSerial` to chain these layers together. The `DecoderBlock` function constructs these reversible blocks for the Reformer models.

Sources: [trax/models/reformer/reformer.py:27-90](), [trax/models/reformer/reformer.py:338-418]()

### LSH Self-Attention

LSH (Locality-Sensitive Hashing) attention dramatically reduces the O(n²) complexity of standard attention by using hashing to cluster similar vectors and computing attention only within clusters.

```mermaid
graph TD
    subgraph "LSH Self-Attention"
        QK["Query/Key Vectors"] --> Hash["hash_vecs()"]
        Hash --> |"Bucket assignments"| Sort["Sort by bucket"]
        Sort --> Chunk["Chunk sorted vectors"]
        Chunk --> Attend["attend() within chunks"]
        Values["Value Vectors"] --> Attend
        Attend --> |"Output vectors"| Out["Output"]
        
        subgraph "hash_vecs function"
            Proj["Random projections"] --> |"Project vectors"| DotProd["Compute dot products"]
            DotProd --> |"Determine buckets"| Buckets["Bucket assignments"]
        end
    end
```

The main components of LSH attention in Trax are:
- `hash_vecs`: Assigns vectors to buckets using random projections
- `attend`: Computes attention within chunks of sorted vectors
- `LSHSelfAttention`: Implements the complete mechanism with multiple hash rounds

Sources: [trax/layers/research/efficient_attention.py:16-35](), [trax/layers/research/efficient_attention.py:60-120](), [trax/layers/research/efficient_attention.py:145-268]()

### Chunked Feed-Forward Networks

For very large models, the feed-forward networks (typically 4x the width of attention layers) consume significant memory. Reformer processes these networks in smaller chunks along the sequence dimension:

```mermaid
graph LR
    subgraph "Standard Feed-Forward"
        Input["Full sequence"] --> FF["Feed-Forward Network"] --> Output["Full output"]
    end
    
    subgraph "Chunked Feed-Forward"
        ChunkedInput["Full sequence"] --> Split["Split into chunks"]
        Split --> Chunk1["Chunk 1"] & Chunk2["Chunk 2"] & ChunkN["Chunk N"]
        Chunk1 --> FF1["FF"] --> Out1["Output 1"]
        Chunk2 --> FF2["FF"] --> Out2["Output 2"] 
        ChunkN --> FFN["FF"] --> OutN["Output N"]
        Out1 & Out2 & OutN --> Concat["Concatenate"] --> ChunkedOutput["Full output"]
    end
```

This chunking is controlled by the `ff_chunk_size` parameter in model constructors, which determines the maximum sequence length processed at once.

Sources: [trax/models/reformer/reformer.py:68-72]()

### Axial Positional Encodings

Traditional positional encodings use a separate vector for each position, which becomes parameter-heavy for very long sequences. Axial positional encodings factorize the position space into multiple axes:

```mermaid
graph TD
    subgraph "Standard Positional Encoding"
        Pos["Position (0...L-1)"] --> Embed["Single embedding vector<br>Parameters: O(L×d)"]
    end
    
    subgraph "Axial Positional Encoding (2D example)"
        Pos2D["Position (0...L-1)"] --> FactorPos["Factorize as (row, col)<br>where L = rows × cols"]
        FactorPos --> RowEmbed["Row embedding"] & ColEmbed["Column embedding"]
        RowEmbed --> Add["+"]
        ColEmbed --> Add
        Add --> AxialEmbed["Final embedding<br>Parameters: O((rows+cols)×d)"]
    end
```

For example, with a sequence length of 65,536, instead of having 65,536 position embeddings, we can use 256 row embeddings and 256 column embeddings (256 × 256 = 65,536), reducing parameters from O(L×d) to O(2×√L×d).

Sources: [trax/layers/research/position_encodings.py:29-104]()

## Reformer Model Variants

Trax implements three main Reformer model variants:

### ReformerLM

`ReformerLM` is a decoder-only language model suitable for tasks like text generation:

```mermaid
graph TD
    Input["Input Tokens"] --> ShiftRight["ShiftRight()"]
    ShiftRight --> Embed["Embedding(vocab_size, d_model)"]
    Embed --> PosEnc["PositionalEncoding"]
    PosEnc --> Dup["Duplicate (for reversible layers)"]
    Dup --> RevSerial["ReversibleSerial(decoder_blocks)"]
    RevSerial --> Concat["Concatenate"]
    Concat --> LN["LayerNorm()"]
    LN --> Dropout["Dropout"]
    Dropout --> Dense["Dense(vocab_size)"]
```

Key features:
- Fully reversible architecture
- Support for various attention types (LSH, standard, etc.)
- Configurable positional encodings including axial encodings

Sources: [trax/models/reformer/reformer.py:93-208]()

### ReformerShortenLM

`ReformerShortenLM` introduces an additional optimization that reduces sequence length by grouping tokens together:

```mermaid
graph TD
    Input["Input Tokens"] --> ShiftRight["ShiftRight()"]
    ShiftRight --> Embed["Embedding"]
    Embed --> Dup["Duplicate"]
    Dup --> ShiftAgain["ShiftRight(shorten_factor-1)"]
    ShiftAgain --> Shorten["Shorten: reshape to reduce length"]
    Shorten --> Dense1["Dense(d_model)"]
    Dense1 --> RevSerial["ReversibleSerial(decoder_blocks)"]
    RevSerial --> LN["LayerNorm()"]
    LN --> Dropout["Dropout"]
    Dropout --> Dense2["Dense(shorten_factor×d_embedding)"]
    Dense2 --> Prolong["Prolong: reshape to original length"]
    Prolong --> Concat["Concatenate with embeddings"]
    Concat --> Conv["CausalConv"]
    Conv --> Relu["Relu"]
    Relu --> SRU["SRU(d_embedding)"]
    SRU --> Output["Dense(vocab_size)"]
```

This model:
- Reduces computation by processing a shorter sequence in the main network
- Uses a final SRU (Simple Recurrent Unit) layer to recover sequential dependencies
- Is especially useful for very long sequence tasks

Sources: [trax/models/reformer/reformer.py:211-335]()

### Encoder-Decoder Reformer

The full `Reformer` implements an encoder-decoder architecture for sequence-to-sequence tasks:

```mermaid
graph TD
    subgraph "Encoder"
        EncInput["Encoder Input"] --> EncEmbed["Embedding + Position Encoding"]
        EncEmbed --> EncDup["Duplicate"]
        EncDup --> EncRevSerial["ReversibleSerial(encoder_blocks)"]
        EncRevSerial --> EncAvg["XYAvg"]
        EncAvg --> EncLN["LayerNorm"]
    end
    
    subgraph "Decoder"
        DecInput["Decoder Input"] --> DecShift["ShiftRight"]
        DecShift --> DecEmbed["Embedding + Position Encoding"]
        DecEmbed --> DecDup["Duplicate"]
        
        EncLN --> DecRevSerial["ReversibleSerial(encoder_decoder_blocks)"]
        DecDup --> DecRevSerial
        
        DecRevSerial --> DecAvg["XYAvg"]
        DecAvg --> DecLN["LayerNorm"]
        DecLN --> DecOut["Dense(output_vocab_size)"]
    end
```

The encoder-decoder architecture:
- Uses bidirectional attention in the encoder and causal attention in the decoder
- Implements encoder-decoder attention in the decoder blocks
- Is fully reversible for memory efficiency

Sources: [trax/models/reformer/reformer.py:474-592]()

## Memory Efficiency Techniques

The table below summarizes the memory optimization techniques in Reformer and their impact:

| Technique | Memory Impact | Implementation | Where Used |
|-----------|---------------|----------------|-----------|
| Reversible Layers | O(L) instead of O(L×n) activation storage | `ReversibleHalfResidual`, `ReversibleSerial` | All Reformer models |
| LSH Attention | O(L log L) instead of O(L²) attention complexity | `LSHSelfAttention`, `hash_vecs`, `attend` | Optional in all models via `attention_type` |
| Chunked Feed-Forward | Reduces peak memory usage | `ff_chunk_size` parameter | All Reformer models |
| Axial Positional Encodings | O(√L) instead of O(L) parameters for position representation | `AxialPositionalEncoding` | All Reformer models via `pos_axial_shape` |
| Sequence Shortening | Reduces effective sequence length | Reshape operations in `ReformerShortenLM` | Only in `ReformerShortenLM` |

Sources: [trax/models/reformer/reformer.py](), [trax/layers/research/efficient_attention.py](), [trax/layers/research/position_encodings.py]()

## Configuration and Usage

Key configuration parameters for Reformer models:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `vocab_size` | Size of the token vocabulary | 32000 |
| `d_model` | Model dimension (per head × n_heads) | 1024 |
| `d_ff` | Feed-forward layer dimension | 4096 |
| `d_attention_key`, `d_attention_value` | Dimensions of key/value vectors | 64 |
| `n_layers` | Number of encoder/decoder layers | 6 |
| `n_heads` | Number of attention heads | 8 |
| `attention_type` | Type of attention mechanism | `LSHSelfAttention` |
| `ff_chunk_size` | Chunk size for feed-forward layers | 8192 |
| `ff_sparsity` | Optional sparsity in feed-forward networks | 0 |
| `max_len` | Maximum sequence length | 65536 |
| `pos_axial_shape` | Shape for axial position encoding | (256, 256) |
| `pos_d_axial_embs` | Dimensions for axial embeddings | (64, 192) |

Example configuration from the codebase:

```
# From sparse_c4_pretrain_16gb_adafactor.gin
d_model = 1024
d_ff = 4096
n_heads = 16
n_layers = 24
attn_kv = 64
dropout = 0.1
max_pos_length = 512  # set to 32768 to pre-train for longer sequences

LSHSelfAttention.attention_dropout = 0.1
LSHSelfAttention.chunk_len = 128
LSHSelfAttention.n_buckets = None
LSHSelfAttention.n_chunks_after = 0
LSHSelfAttention.n_chunks_before = 1
LSHSelfAttention.n_hashes = 2
```

Sources: [trax/supervised/configs/sparse_c4_pretrain_16gb_adafactor.gin:15-34](), [trax/supervised/configs/sparse_c4_pretrain_16gb_adafactor.gin:123-155]()

---

# Page: BERT and Research Models

# BERT and Research Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/normalization.py](trax/layers/normalization.py)
- [trax/layers/normalization_test.py](trax/layers/normalization_test.py)
- [trax/layers/research/rel_attention.py](trax/layers/research/rel_attention.py)
- [trax/layers/research/rel_attention_test.py](trax/layers/research/rel_attention_test.py)
- [trax/layers/research/resampling.py](trax/layers/research/resampling.py)
- [trax/models/__init__.py](trax/models/__init__.py)
- [trax/models/research/bert.py](trax/models/research/bert.py)

</details>



## Purpose and Scope

This document covers the implementation of BERT (Bidirectional Encoder Representations from Transformers) and other research-oriented model architectures in the Trax library. It explains the architecture, components, and usage of BERT as well as other experimental transformer variants available in the `trax.models.research` package. For information about the standard Transformer architecture, see [Transformer Architecture](#3.1). For details on memory-efficient transformers, see [Reformer Architecture](#3.2).

## BERT Implementation

BERT is a transformer-based model that uses bidirectional self-attention to create contextualized representations of text. The Trax implementation follows the architecture described in the original BERT paper with support for loading pre-trained weights.

```mermaid
graph TD
    subgraph "BERT Architecture"
        Input["Input Sequence"]
        Embed["Embeddings Layer"]
        Encoder["Transformer Encoder Stack"]
        Pool["Pooler"]
        Head["Task-specific Head"]
        
        Input --> Embed
        Embed --> Encoder
        Encoder --> Pool
        Encoder --> Head
        Pool --> Head
    end
    
    subgraph "Embeddings Layer"
        WE["Word Embeddings"]
        TE["Token Type Embeddings"]
        PE["Position Embeddings"]
        LN["LayerNorm"]
        
        WE --> Add1["Add"]
        TE --> Add1
        Add1 --> Add2["Add"]
        PE --> Add2
        Add2 --> LN
    end
    
    subgraph "Encoder Layer (x12)"
        Attn["Self Attention"]
        AB["AddBias"]
        LN1["LayerNorm"]
        FF["Feed Forward"]
        LN2["LayerNorm"]
        
        Attn --> AB
        AB --> LN1
        LN1 --> FF
        FF --> LN2
    end
    
    subgraph "Task Heads"
        CH["BERTClassifierHead"]
        RH["BERTRegressionHead"]
        MLM["BERTMLMHead"]
    end
```

Sources: [trax/models/research/bert.py:100-165](), [trax/models/research/bert.py:38-95]()

### Core Components

#### 1. BERT Model Constructor

The main BERT implementation is defined in the `BERT` function, which creates a BERT model with the specified parameters:

```python
def BERT(
    d_model=768,
    vocab_size=30522,
    max_len=512,
    type_vocab_size=2,
    n_heads=12,
    d_ff=3072,
    n_layers=12,
    head=None,
    init_checkpoint=None,
    mode='eval',
):
```

Key parameters:
- `d_model`: Dimensionality of the embedding (default 768)
- `vocab_size`: Size of the vocabulary (default 30522 for BERT-base-uncased)  
- `n_layers`: Number of transformer layers (default 12)
- `n_heads`: Number of attention heads (default 12)
- `d_ff`: Dimensionality of feed-forward layer (default 3072)
- `init_checkpoint`: Path to pre-trained weights (optional)

Sources: [trax/models/research/bert.py:100-165]()

#### 2. Embeddings

BERT uses three types of embeddings that are summed together:
- Word embeddings
- Token type (segment) embeddings
- Position embeddings

These are implemented in the embedding section of the BERT function:

```python
word_embeddings = tl.Embedding(vocab_size, d_model)
type_embeddings = tl.Embedding(type_vocab_size, d_model)
position_embeddings = tl.PositionalEncoding(max_len, mode=mode)
```

Sources: [trax/models/research/bert.py:118-130]()

#### 3. Encoder Layers

BERT consists of a stack of transformer encoder layers. Each encoder layer includes:
- Multi-head self-attention
- Feed-forward network
- Layer normalization
- Residual connections

```python
for _ in range(n_layers):
  attn = tl.SelfAttention(
      n_heads=n_heads,
      d_qk=d_head,
      d_v=d_head,
      bias=True,
      masked=True,
      mode=mode)
  feed_forward = [tl.Dense(d_ff), tl.Gelu(), tl.Dense(d_model)]
  encoder += [
      tl.Select([0, 1, 1]),  # Save a copy of the mask
      tl.Residual(attn, AddBias()),
      tl.LayerNorm(epsilon=layer_norm_eps),
      tl.Residual(*feed_forward),
      tl.LayerNorm(epsilon=layer_norm_eps),
  ]
```

Sources: [trax/models/research/bert.py:132-148](), [trax/layers/normalization.py:121-142]()

#### 4. Task-Specific Heads

BERT can be used for various downstream tasks by attaching different heads:

1. **Classification Head** - For tasks like sentiment analysis or textual entailment:
```python
def BERTClassifierHead(n_classes):
  return tl.Serial([
      tl.Select([0], n_in=2),
      tl.Dense(
          n_classes,
          kernel_initializer=tl.RandomNormalInitializer(0.02),
          bias_initializer=tl.RandomNormalInitializer(1e-6),
      ),
  ])
```

2. **Regression Head** - For regression tasks:
```python
def BERTRegressionHead():
  return tl.Serial([
      tl.Select([0], n_in=2),
      tl.Dense(
          1,
          kernel_initializer=tl.RandomNormalInitializer(0.02),
          bias_initializer=tl.RandomNormalInitializer(1e-6),
      ),
      tl.Fn('RemoveAxis', lambda x: np.squeeze(x, axis=1))
  ])
```

3. **Masked Language Modeling Head** - For pre-training:
```python
def BERTMLMHead(vocab_size=30522):
  return tl.Serial([
      tl.Select([1], n_in=2),
      tl.Dense(vocab_size,
               kernel_initializer=tl.RandomNormalInitializer(0.02),
               bias_initializer=tl.RandomNormalInitializer(1e-6),
               ),
  ])
```

Sources: [trax/models/research/bert.py:50-94]()

### Pre-trained Model Loading

The BERT implementation includes functionality to load pre-trained weights from checkpoints:

```mermaid
flowchart TD
    A["Create BERT Model"] --> B{"init_checkpoint\nprovided?"}
    B -->|"No"| C["Initialize from scratch"]
    B -->|"Yes"| D{"Contains path\nseparator?"}
    D -->|"No"| E["Download model from URL"]
    D -->|"Yes"| F["Load from local path"]
    E --> G["Extract model files"]
    F --> H["Load checkpoint"]
    G --> H
    H --> I["Map weights to model"]
```

The `PretrainedBERT` class handles the initialization of weights from pre-trained checkpoints:

```python
class PretrainedBERT(tl.Serial):
  """Wrapper that always initializes weights from a pre-trained checkpoint."""
```

It can download pre-trained models from URLs defined in `_MODEL_LINKS` or load from a local checkpoint path.

Sources: [trax/models/research/bert.py:168-317]()

## Research Models

The Trax library includes several experimental or research-focused transformer variants in the `trax.models.research` package. These models explore different architectural modifications to the standard transformer.

```mermaid
graph TD
    subgraph "Research Models in Trax"
        TR["trax.models.research"]
        
        BERT["BERT"]
        CT["ConfigurableTransformer"]
        HG["HourglassLM"]
        LD["LayerDropTransformerLM"]
        RZ["ReZeroTransformer"]
        RSE["ResidualShuffleExchange"]
        TF["Terraformer"]
        T2["Transformer2"]
        
        TR --> BERT
        TR --> CT
        TR --> HG
        TR --> LD
        TR --> RZ
        TR --> RSE
        TR --> TF
        TR --> T2
    end
    
    subgraph "Model Variants"
        BERT --> B["BERTClassifierHead\nBERTRegressionHead\nBERTMLMHead"]
        LD --> LD1["SkippingTransformerLM"]
        LD --> LD2["LayerDropTransformerLM"]
        LD --> LD3["EveryOtherLayerDropTransformerLM"]
        RZ --> RZ1["ReZeroTransformerDecoder"]
        RZ --> RZ2["ReZeroTransformerEncoder"]
        RZ --> RZ3["ReZeroTransformerLM"]
    end
```

Sources: [trax/models/__init__.py:16-35](), [trax/models/__init__.py:47-92]()

### Key Research Model Variants

#### 1. ConfigurableTransformer

A transformer implementation that allows for more flexible configuration of various architectural components, enabling experimentation with different attention mechanisms, feed-forward networks, and normalization strategies.

#### 2. ReZero Transformer

An implementation of the ReZero initialization technique, which stabilizes training of deep transformers by initializing each layer's contribution to be zero at the beginning of training and learning the optimal scaling during training.

#### 3. LayerDrop Transformer

Implements the LayerDrop technique, which randomly drops layers during training for regularization and enables the creation of models that can be adapted to different computational budgets at inference time.

#### 4. Hourglass Language Model

A transformer variant with an hourglass-shaped architecture, where the network compresses the sequence in the middle layers and then expands it back, potentially improving efficiency for long sequences.

#### 5. Residual Shuffle Exchange

Implements a variant of the Shuffle-Exchange architecture with residual connections, which provides a more efficient alternative to self-attention for certain tasks.

#### 6. Relative Attention

The library includes research implementations of relative position-based attention mechanisms:

```python
def RelativeAttentionLMLayer(d_feature,
                           context_bias_layer,
                           location_bias_layer,
                           total_kv_pooling,
                           separate_cls=False,
                           n_heads=1,
                           dropout=0.0,
                           mode='train'):
```

This is an attention mechanism that uses relative positions instead of absolute positions, which can improve performance on certain tasks.

Sources: [trax/layers/research/rel_attention.py:158-200]()

## Using Research Models

Research models in Trax can be instantiated using the model configurators exposed in the `trax.models` module. These models are usually integrated with Trax's training system like any other model.

### Example: Instantiating BERT

```python
from trax import models

# Create a BERT model with default parameters
bert_model = models.BERT()

# Create a BERT model for classification
bert_classifier = models.BERT(
    d_model=768,
    n_heads=12,
    n_layers=12,
    head=models.BERTClassifierHead(n_classes=2)
)

# Create a BERT model with pre-trained weights
bert_pretrained = models.BERT(
    init_checkpoint='bert-base-uncased',
    mode='train'
)
```

All research models are registered with Gin configurability, allowing them to be configured via Gin configuration files:

```python
# Model registration with Gin
BERT = model_configure(bert.BERT)
BERTClassifierHead = model_configure(bert.BERTClassifierHead)
BERTRegressionHead = model_configure(bert.BERTRegressionHead)
```

Sources: [trax/models/__init__.py:37-49](), [trax/models/__init__.py:47-50]()

## Research Model Extension Points

The research models in Trax often extend or modify core components. For example, many research models innovate in areas such as:

1. **Attention mechanisms** - Alternative ways to compute attention, such as relative attention
2. **Layer normalization** - Variations on normalization techniques
3. **Resampling methods** - Different ways to upsample or downsample sequences 

The `trax.layers.research` package includes building blocks for these extensions:

```mermaid
graph TD
    subgraph "Research Layer Extensions"
        RelAtt["RelativeAttention"]
        Resamp["Resampling"]
        FRNorm["FilterResponseNorm"]
        
        RelAtt --> RelAttCalc["RelativeAttentionLayer"]
        RelAtt --> RelAttLM["RelativeAttentionLMLayer"]
        RelAtt --> PosEmb["PositionalEmbeddings"]
        
        Resamp --> AVPool["AveragePooling"]
        Resamp --> LinPool["LinearPooling"]
        Resamp --> LinUpSamp["LinearUpsampling"]
        Resamp --> AttResamp["AttentionResampling"]
    end
```

Sources: [trax/layers/research/rel_attention.py:16-24](), [trax/layers/research/resampling.py:16-132](), [trax/layers/normalization.py:145-204]()

These extension points allow researchers to experiment with different architectural variations while leveraging the existing Trax infrastructure for training and evaluation.

---

# Page: Reinforcement Learning

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/rl/actor_critic.py](trax/rl/actor_critic.py)
- [trax/rl/actor_critic_joint.py](trax/rl/actor_critic_joint.py)
- [trax/rl/actor_critic_joint_test.py](trax/rl/actor_critic_joint_test.py)
- [trax/rl/actor_critic_test.py](trax/rl/actor_critic_test.py)
- [trax/rl/atari_test.py](trax/rl/atari_test.py)
- [trax/rl/configs/light_cartpole.gin](trax/rl/configs/light_cartpole.gin)
- [trax/rl/distributions.py](trax/rl/distributions.py)
- [trax/rl/distributions_test.py](trax/rl/distributions_test.py)
- [trax/rl/rl_layers.py](trax/rl/rl_layers.py)
- [trax/rl/task.py](trax/rl/task.py)
- [trax/rl/task_test.py](trax/rl/task_test.py)
- [trax/rl/training.py](trax/rl/training.py)
- [trax/rl/training_test.py](trax/rl/training_test.py)

</details>



## Overview

This document covers the reinforcement learning (RL) capabilities in Trax, a deep learning library focused on clear code and speed. Trax's RL system provides implementations of standard reinforcement learning algorithms, abstractions for creating new algorithms, and utilities for training agents in various environments.

The RL system in Trax is designed for research flexibility while maintaining production-quality implementations of common algorithms like Policy Gradient, Advantage Actor-Critic (A2C), Proximal Policy Optimization (PPO), and Deep Q-Networks (DQN).

For information about the general Trax architecture, see [Core Architecture](#2). For model-specific documentation, see [Models](#3).

## RL System Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph "Main Components"
        A["RLTask"] --> B["Agent"]
        B --> C1["PolicyAgent"]
        B --> C2["ValueAgent"]
        C1 --> D1["PolicyGradient"]
        C1 --> D2["LoopPolicyAgent"]
        D2 --> E1["ExpertIteration"]
        C1 --> F1["ActorCriticAgent"]
        F1 --> G1["A2C"]
        F1 --> G2["PPO"]
        F1 --> G3["SamplingAWR"]
        B --> F2["ActorCriticJointAgent"]
        F2 --> H1["PPOJoint"]
        F2 --> H2["A2CJoint"]
        F2 --> H3["AWRJoint"]
        C2 --> I["DQN"]
    end

    subgraph "Supporting Components"
        J["Distribution"] --> J1["Categorical"]
        J --> J2["Gaussian"]
        K["Trajectory"]
        L["TimeStepBatch"]
        M["RL Layers"]
    end

    A -.-> K
    B -.-> J
    B -.-> M
```

**Diagram: Trax RL System Components**

Sources: [trax/rl/training.py:45-283](https://github.com/google/trax/blob/master/trax/rl/training.py), [trax/rl/actor_critic.py:41-436](https://github.com/google/trax/blob/master/trax/rl/actor_critic.py), [trax/rl/actor_critic_joint.py:33-168](https://github.com/google/trax/blob/master/trax/rl/actor_critic_joint.py), [trax/rl/task.py:346-646](https://github.com/google/trax/blob/master/trax/rl/task.py)

### Data Flow in RL Training

```mermaid
sequenceDiagram
    participant Task as RLTask
    participant Agent as Agent
    participant Environment as Environment
    participant Model as Policy/Value Model
    participant Trainer as Trainer

    Task->>Environment: create/wrap
    Agent->>Task: initialize(task)
    
    loop Training Epochs
        Agent->>Task: collect_trajectories(policy)
        Task->>Environment: play episodes
        Environment->>Task: observations, rewards, dones
        Task->>Task: calculate_returns(gamma)
        Task->>Agent: trajectories
        
        Agent->>Agent: create training batches
        Agent->>Trainer: train_epoch(batches)
        Trainer->>Model: update weights
        Agent->>Task: evaluate policy
    end
```

**Diagram: RL Training Flow**

Sources: [trax/rl/training.py:207-279](https://github.com/google/trax/blob/master/trax/rl/training.py), [trax/rl/task.py:588-646](https://github.com/google/trax/blob/master/trax/rl/task.py)

## Core Components

### RLTask

The `RLTask` class is the foundation for interfacing with reinforcement learning environments. It wraps a Gym environment or a DeepMind suite environment and provides methods for collecting trajectories, calculating returns, and managing trajectory data.

Key capabilities:
- Environment creation and wrapping
- Trajectory collection with customizable policies
- Return calculation with discounting
- Trajectory batching for training
- Trajectory slicing and streaming for minibatch learning

```python
# Example of RLTask instantiation
task = RLTask(
    env="CartPole-v0",      # Gym environment id
    initial_trajectories=1000,  # Initial random trajectories
    gamma=0.99,             # Discount factor
    max_steps=200           # Maximum episode length
)
```

Sources: [trax/rl/task.py:346-453](https://github.com/google/trax/blob/master/trax/rl/task.py), [trax/rl/configs/light_cartpole.gin:65-70](https://github.com/google/trax/blob/master/trax/rl/configs/light_cartpole.gin)

### Trajectory

The `Trajectory` class represents a sequence of interactions with an environment, storing observations, actions, rewards, and other information. It provides methods for extending, calculating returns, and converting to numpy arrays for training.

Key features:
- Storage of timestep information (observations, actions, rewards, etc.)
- Methods for extending with new timesteps
- Return calculation with discounting
- Conversion to numpy arrays for training
- Utilities for trajectory slicing and prefixing/suffixing

Sources: [trax/rl/task.py:77-237](https://github.com/google/trax/blob/master/trax/rl/task.py)

### TimeStepBatch

The `TimeStepBatch` is a named tuple that stores batches of timestep information, which can be used for training agents. It includes:

- `observation`: Observations from the environment
- `action`: Actions taken by the agent
- `reward`: Rewards received
- `done`: Whether the episode ended
- `mask`: Padding mask for variable-length trajectories
- `dist_inputs`: Parameters of the policy distribution
- `env_info`: Additional environment information
- `return_`: Discounted returns

Sources: [trax/rl/task.py:30-54](https://github.com/google/trax/blob/master/trax/rl/task.py)

## Agent Base Classes

### Agent

The `Agent` class is the base class for all reinforcement learning agents in Trax. It provides common functionality for interacting with environments, collecting trajectories, and managing training.

Key methods and properties:
- `policy`: Method for sampling actions from the agent's policy
- `train_epoch`: Method for training the agent for one epoch
- `run`: Method for running the agent for multiple epochs
- `collect_trajectories`: Method for collecting trajectories using the agent's policy

Sources: [trax/rl/training.py:45-282](https://github.com/google/trax/blob/master/trax/rl/training.py)

### PolicyAgent

`PolicyAgent` extends the `Agent` class for policy-based methods. It manages a policy model that is trained to maximize expected returns.

Key attributes:
- `policy_model`: Neural network model for the policy
- `policy_optimizer`: Optimizer for training the policy
- `policy_batch_size`: Batch size for policy training
- `policy_train_steps_per_epoch`: Number of training steps per epoch

Methods:
- `policy_batches_stream`: Creates batches for policy training
- `policy_loss`: Computes the policy loss

Sources: [trax/rl/training.py:285-412](https://github.com/google/trax/blob/master/trax/rl/training.py)

### ValueAgent

`ValueAgent` extends the `Agent` class for value-based methods. It manages a value function model that approximates the expected returns.

Key attributes:
- `value_model`: Neural network model for the value function
- `value_optimizer`: Optimizer for training the value function
- `value_batch_size`: Batch size for value function training
- `value_train_steps_per_epoch`: Number of training steps per epoch

Methods:
- `value_batches_stream`: Creates batches for value function training
- `value_loss`: Computes the value function loss

Sources: [trax/rl/training.py:768-936](https://github.com/google/trax/blob/master/trax/rl/training.py)

## Actor-Critic Implementations

### ActorCriticAgent

The `ActorCriticAgent` class extends `PolicyAgent` to implement actor-critic methods, which use both a policy (actor) and a value function (critic) model.

Key attributes:
- `value_model`: Neural network model for the value function
- `policy_model`: Neural network model for the policy function
- `advantage_estimator`: Method for estimating advantages

The agent coordinates the training of both models, often sharing parameters between them for efficiency.

Sources: [trax/rl/actor_critic.py:41-446](https://github.com/google/trax/blob/master/trax/rl/actor_critic.py)

```mermaid
graph TD
    subgraph "ActorCriticAgent Structure"
        A["ActorCriticAgent"] --> B["Policy Network"]
        A --> C["Value Network"]
        D["Trajectory Batch Stream"] --> E["Policy Batches"]
        D --> F["Value Batches"]
        E --> B
        F --> C
        G["Advantage Estimator"] --> E
        C --> G
    end
```

**Diagram: Actor-Critic Agent Architecture**

Sources: [trax/rl/actor_critic.py:41-446](https://github.com/google/trax/blob/master/trax/rl/actor_critic.py)

### AdvantageBasedActorCriticAgent

This class extends `ActorCriticAgent` to provide a base for advantage-based actor-critic methods like A2C and PPO. It adds:

- Advantage normalization options
- Advantage estimation methods
- Support for different advantage calculation algorithms (TD-λ, Monte Carlo)

Sources: [trax/rl/actor_critic.py:478-596](https://github.com/google/trax/blob/master/trax/rl/actor_critic.py)

### Specific Actor-Critic Implementations

1. **A2C (Advantage Actor-Critic)**
   - Implements synchronous advantage actor-critic
   - Uses policy gradients with a baseline value function
   - Supports various advantage estimators like TD-λ

2. **PPO (Proximal Policy Optimization)**
   - Implements PPO with clipped objective function
   - Adds trust region optimization through probability ratio clipping
   - Supports entropy regularization for exploration

3. **AWR (Advantage Weighted Regression)**
   - Implements AWR with weighted policy updates
   - Uses an exponential transformation of advantages as weights
   - Supports various batch preparation strategies

Sources: [trax/rl/actor_critic.py:41-446](https://github.com/google/trax/blob/master/trax/rl/actor_critic.py), [trax/rl/configs/light_cartpole.gin:102-138](https://github.com/google/trax/blob/master/trax/rl/configs/light_cartpole.gin)

## Policy-Based Implementations

### PolicyGradient

The `PolicyGradient` class implements the basic policy gradient algorithm (REINFORCE), which updates a policy model based on the returns of collected trajectories.

Key features:
- Monte Carlo return estimation
- Simple baseline for variance reduction
- Advantage normalization for stable learning

Sources: [trax/rl/training.py:563-607](https://github.com/google/trax/blob/master/trax/rl/training.py), [trax/rl/configs/light_cartpole.gin:76-82](https://github.com/google/trax/blob/master/trax/rl/configs/light_cartpole.gin)

### ExpertIteration

The `ExpertIteration` class implements a form of policy iteration where an expert policy (often a more computationally intensive or better-performing variant of the policy being trained) is used to provide demonstrations. The agent then learns to mimic the expert's behavior on successful trajectories.

Key features:
- Expert policy for generating demonstrations
- Filtering trajectories based on performance
- Quantile-based filtering of trajectories

Sources: [trax/rl/training.py:635-708](https://github.com/google/trax/blob/master/trax/rl/training.py)

## Joint Actor-Critic Implementations

Joint actor-critic agents use a single network to represent both the policy and value functions, often sharing parameters between them.

### ActorCriticJointAgent

The base class for joint actor-critic agents, managing a single network with multiple outputs for both policy and value estimation.

Key methods and attributes:
- `joint_model`: Neural network producing both policy and value outputs
- `joint_loss`: Loss function combining policy and value losses
- `batches_stream`: Method for generating training batches

Sources: [trax/rl/actor_critic_joint.py:33-194](https://github.com/google/trax/blob/master/trax/rl/actor_critic_joint.py)

### PPOJoint

Implements PPO using a joint policy-value network. Features:
- Clipped surrogate objective
- Value function loss
- Entropy regularization
- Advantage normalization

Sources: [trax/rl/actor_critic_joint.py:208-456](https://github.com/google/trax/blob/master/trax/rl/actor_critic_joint.py)

### A2CJoint

Implements A2C using a joint policy-value network. Features:
- Policy gradient with value baseline
- Entropy regularization
- Advantage normalization

Sources: [trax/rl/actor_critic_joint.py:458-582](https://github.com/google/trax/blob/master/trax/rl/actor_critic_joint.py)

## Distributions and Action Sampling

The RL system includes implementations of probability distributions for sampling actions in different types of environments.

### Distribution Base Class

The `Distribution` abstract class defines the interface for all probability distributions used in RL:
- `sample`: Samples actions from the distribution
- `log_prob`: Computes the log probability of actions
- `n_inputs`: The number of parameters required by the distribution

Sources: [trax/rl/distributions.py:26-69](https://github.com/google/trax/blob/master/trax/rl/distributions.py)

### Categorical Distribution

Used for discrete action spaces (e.g., Gym's `Discrete` and `MultiDiscrete` spaces):
- Parameterized by logits
- Supports temperature-based sampling
- Handles multi-discrete action spaces

Sources: [trax/rl/distributions.py:71-114](https://github.com/google/trax/blob/master/trax/rl/distributions.py)

### Gaussian Distribution

Used for continuous action spaces (e.g., Gym's `Box` space):
- Parameterized by mean and standard deviation
- Supports fixed, shared, or per-dimension standard deviations
- Includes temperature scaling for exploration

Sources: [trax/rl/distributions.py:117-195](https://github.com/google/trax/blob/master/trax/rl/distributions.py)

```mermaid
graph TD
    subgraph "Action Distribution System"
        A["Distribution<br>Abstract Base Class"] --> B["Categorical<br>for Discrete Actions"]
        A --> C["Gaussian<br>for Continuous Actions"]
        
        D["create_distribution()"] --> E["gym.spaces.Discrete"]
        D --> F["gym.spaces.MultiDiscrete"]
        D --> G["gym.spaces.Box"]
        
        E --> B
        F --> B
        G --> C
    end
```

**Diagram: Distribution Classes**

Sources: [trax/rl/distributions.py:26-215](https://github.com/google/trax/blob/master/trax/rl/distributions.py)

## Training Loop and Integration

Trax's RL system integrates with the Trax training infrastructure for model updates. This integration happens through the `Trainer` class and specialized policy and value tasks.

### Agent Training Loop

```mermaid
graph TB
    subgraph "Agent.run()"
        A["Initialize Agent"] --> B["Collect Trajectories"]
        B --> C["Create Training Batches"]
        C --> D["Train Policy/Value Models"]
        D --> E["Evaluate Agent"]
        E --> F["Save Checkpoint"]
        F --> G["Next Epoch?"]
        G -->|Yes| B
        G -->|No| H["End Training"]
    end
```

**Diagram: Agent Training Loop**

Sources: [trax/rl/training.py:207-279](https://github.com/google/trax/blob/master/trax/rl/training.py)

### Configuration with Gin

Trax's RL system uses Gin for configuration, allowing for flexible experiment specification without code changes:

```python
# Sample Gin configuration for PPO
PPO.value_model = @trax.models.Value
PPO.value_optimizer = @trax.optimizers.Adam
PPO.value_batch_size = 32
PPO.value_train_steps_per_epoch = 10
PPO.policy_model = @trax.models.Policy
PPO.policy_optimizer = @trax.optimizers.Adam
PPO.policy_batch_size = 32
PPO.advantage_estimator = @trax.rl.advantages.td_lambda
PPO.n_trajectories_per_epoch = 50
```

Sources: [trax/rl/configs/light_cartpole.gin:84-102](https://github.com/google/trax/blob/master/trax/rl/configs/light_cartpole.gin)

## Common Usage Patterns

### Basic Training Loop

```python
# 1. Create an RL task
task = RLTask("CartPole-v0", initial_trajectories=100, max_steps=200)

# 2. Create an agent
agent = PPO(
    task,
    policy_model=models.Policy,
    value_model=models.Value,
    policy_optimizer=optimizers.Adam,
    value_optimizer=optimizers.Adam,
    policy_batch_size=32,
    value_batch_size=32,
    n_trajectories_per_epoch=10
)

# 3. Train the agent
agent.run(n_epochs=100)
```

### Custom Policy and Value Networks

```python
# Define a custom body function
def custom_body(mode):
    return tl.Serial(
        tl.Dense(64), 
        tl.Relu(), 
        tl.Dense(64), 
        tl.Relu()
    )

# Create policy and value models with the custom body
policy_model = functools.partial(models.Policy, body=custom_body)
value_model = functools.partial(models.Value, body=custom_body)

# Create the agent with custom models
agent = ActorCriticAgent(
    task,
    policy_model=policy_model,
    value_model=value_model,
    # Other parameters...
)
```

## Conclusion

Trax's reinforcement learning system provides a comprehensive set of tools for implementing and training RL agents. The modular design allows for easy extension and experimentation with different algorithms, models, and environments.

The key strengths of the system include:
- Clean separation of environment interaction, agent logic, and model training
- Support for both discrete and continuous action spaces
- Implementations of popular algorithms like PPO, A2C, and DQN
- Integration with Trax's fast neural network training infrastructure
- Flexible configuration through Gin

Researchers and practitioners can use this system as a foundation for developing and evaluating new reinforcement learning algorithms and applications.

---

# Page: RL Training Framework

# RL Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/rl/actor_critic.py](trax/rl/actor_critic.py)
- [trax/rl/actor_critic_test.py](trax/rl/actor_critic_test.py)
- [trax/rl/configs/light_cartpole.gin](trax/rl/configs/light_cartpole.gin)
- [trax/rl/task.py](trax/rl/task.py)
- [trax/rl/task_test.py](trax/rl/task_test.py)
- [trax/rl/training.py](trax/rl/training.py)
- [trax/rl/training_test.py](trax/rl/training_test.py)

</details>



This document describes the Reinforcement Learning (RL) Training Framework in Trax, which provides the core abstractions and implementations needed to train RL agents. This framework sits on top of Trax's layer system and neural network models, providing specialized components for reinforcement learning.

For information about specific RL algorithms implemented using this framework, see [Reinforcement Learning](#4) and [Actor-Critic Methods](#4.2).

## Core Components

The RL Training Framework consists of several key components that work together to enable efficient training of reinforcement learning agents.

```mermaid
graph TD
    subgraph "RL Training Framework"
        A["Agent"] --> B["RLTask"]
        A --> C["Trajectory Management"]
        A --> D["Training Loop"]
        
        E["PolicyAgent"] --> A
        F["ValueAgent"] --> A
        G["ActorCriticAgent"] --> A
        
        B --> H["Environment Interface"]
        B --> I["Trajectory Collection"]
        
        D --> J["Supervised Trainer"]
        D --> K["Policy Evaluation"]
        
        C --> L["Trajectory"]
        C --> M["TimeStepBatch"]
    end
    
    N["Models"] --> E
    N --> F
    N --> G
    O["Layers System"] --> N
    P["Gym Environment"] --> H
```

Sources:
- [trax/rl/training.py:16-444](trax/rl/training.py:16-444)
- [trax/rl/task.py:16-353](trax/rl/task.py:16-353)

### Agent Hierarchy

The framework provides a hierarchical structure of agent classes for different RL approaches.

```mermaid
classDiagram
    Agent <|-- PolicyAgent
    Agent <|-- ValueAgent
    Agent <|-- LoopPolicyAgent
    PolicyAgent <|-- ActorCriticAgent
    LoopPolicyAgent <|-- PolicyGradient
    LoopPolicyAgent <|-- ExpertIteration
    ActorCriticAgent <|-- AdvantageBasedActorCriticAgent
    Agent <|-- LoopActorCriticAgent
    AdvantageBasedActorCriticAgent <|-- SpecificAlgorithms
    
    class Agent {
        +task
        +policy()
        +train_epoch()
        +run()
        +collect_trajectories()
    }
    
    class PolicyAgent {
        +policy_model
        +policy_trainer
        +policy_batches_stream()
    }
    
    class ValueAgent {
        +value_model
        +value_trainer
        +value_batches_stream()
    }
    
    class ActorCriticAgent {
        +policy_model
        +value_model
        +advantage_estimator
    }
    
    class LoopPolicyAgent {
        +loop
        +model_fn
    }
    
    class SpecificAlgorithms {
        A2C, PPO, AWR, etc.
    }
```

Sources:
- [trax/rl/training.py:45-443](trax/rl/training.py:45-443)
- [trax/rl/actor_critic.py:41-787](trax/rl/actor_critic.py:41-787)

## Agent Abstract Base Class

The `Agent` class is the foundation of the RL Training Framework, defining the core API that all RL algorithms must implement.

```mermaid
classDiagram
    class Agent {
        +__init__(task, n_trajectories_per_epoch, n_interactions_per_epoch)
        +policy(trajectory, temperature) : action, dist_inputs
        +train_epoch()
        +run(n_epochs)
        +collect_trajectories()
        +save_to_file()/init_from_file()
        +save_gin()
    }
```

The Agent class:
- Manages interactions with an environment through an `RLTask`
- Implements the core training loop that alternates between data collection and model updates
- Provides methods for saving/loading agent state
- Handles evaluation of the agent's performance
- Tracks metrics over time using TensorBoard

Key methods:
- `policy(trajectory, temperature)`: Determines actions to take given observations
- `train_epoch()`: Implements the training logic for one epoch (must be implemented by subclasses)
- `run(n_epochs)`: Runs the full training loop for n epochs
- `collect_trajectories()`: Gathers experience by interacting with the environment

Sources:
- [trax/rl/training.py:45-282](trax/rl/training.py:45-282)

## RLTask and Trajectory Management

The `RLTask` class encapsulates an RL environment and manages the collection and storage of trajectories.

```mermaid
classDiagram
    class RLTask {
        +env
        +trajectories
        +gamma
        +max_steps
        +play(policy, max_steps, only_eval)
        +collect_trajectories(policy, n_trajectories, n_interactions)
        +trajectory_batch_stream(batch_size, max_slice_length)
    }
    
    class Trajectory {
        +timesteps
        +last_observation
        +extend(action, reward, new_observation, done)
        +calculate_returns(gamma)
        +to_np(margin, timestep_to_np)
        +suffix(length)
    }
    
    class TimeStepBatch {
        +observation
        +action
        +reward
        +done
        +mask
        +dist_inputs
        +env_info
        +return_
    }
    
    RLTask --> Trajectory : manages
    Trajectory --> TimeStepBatch : contains
```

Key components:

1. **RLTask**: 
   - Wraps a Gym-like environment
   - Collects and stores trajectories
   - Provides methods to sample from trajectories for training
   - Calculates returns and advantages

2. **Trajectory**:
   - Represents a sequence of interactions with an environment
   - Tracks observations, actions, rewards, and done flags
   - Provides methods to calculate returns and convert to numpy arrays

3. **TimeStepBatch**:
   - A data structure for batched trajectory data
   - Used to feed data to neural network models for training

Sources:
- [trax/rl/task.py:30-352](trax/rl/task.py:30-352)
- [trax/rl/task.py:77-237](trax/rl/task.py:77-237)
- [trax/rl/task.py:346-787](trax/rl/task.py:346-787)

## Training Loop

The training loop is the core engine that drives the RL learning process.

```mermaid
flowchart TD
    A["Agent.run()"] --> B["Loop for n_epochs"]
    B --> C["Agent.collect_trajectories()"]
    C --> D["RLTask.play()"]
    D --> E["Environment interaction"]
    E --> F["Store trajectories"]
    F --> G["Agent.train_epoch()"]
    G --> H["Update policy/value models"]
    H --> I["Evaluate agent (optional)"]
    I --> J["Log metrics"]
    J --> K["Save checkpoints (optional)"]
    K --> B
```

The training process:

1. **Data Collection**: The agent interacts with the environment to gather experience
   - Can collect fixed number of trajectories or interactions
   - Can perform evaluation episodes at different temperatures

2. **Training**: Updates models based on collected data
   - Different algorithms implement different update rules
   - Often uses supervised training loops with specialized loss functions

3. **Metrics and Logging**: Tracks performance metrics
   - Average returns
   - Value function metrics
   - Policy metrics

Sources:
- [trax/rl/training.py:207-279](trax/rl/training.py:207-279)
- [trax/rl/task.py:591-646](trax/rl/task.py:591-646)

## Specialized Agent Types

The framework provides several specialized agent types that implement different RL approaches.

### PolicyAgent

The `PolicyAgent` class focuses on learning a policy model:

- Uses a neural network to parameterize a policy
- Collects trajectories using the current policy
- Trains the policy on the collected experience
- Supports various policy gradient methods

Key methods:
- `policy_batches_stream()`: Creates inputs for the policy model from trajectories
- `policy_loss`: Defines the loss function for policy training
- `policy_metrics`: Defines metrics to track during training

Sources:
- [trax/rl/training.py:285-412](trax/rl/training.py:285-412)

### LoopPolicyAgent

The `LoopPolicyAgent` is a variant that uses Trax's supervised training `Loop` class:

- More efficient implementation for some algorithms
- Supports policy gradient methods with specialized loss functions
- Used as the base for `PolicyGradient` and `ExpertIteration` algorithms

Sources:
- [trax/rl/training.py:444-561](trax/rl/training.py:444-561)

### ValueAgent

The `ValueAgent` focuses on learning a value function:

- Uses a neural network to approximate state values
- Supports algorithms like Q-learning
- Can use experience replay for off-policy learning

Sources:
- [trax/rl/training.py:768-1437](trax/rl/training.py:768-1437)

### ActorCriticAgent

The `ActorCriticAgent` combines policy and value learning:

- Learns both a policy and a value function
- Supports methods like A2C, PPO, AWR
- Can share layers between policy and value networks
- Uses the value function to compute advantages for policy updates

Sources:
- [trax/rl/actor_critic.py:41-447](trax/rl/actor_critic.py:41-447)

## Policy and Value Functions

The training framework supports creating both policy and value functions for reinforcement learning algorithms.

```mermaid
flowchart TD
    subgraph "Policy Function"
        A["Policy Model"] --> B["Policy Distribution"]
        B --> C["Action Sampling"]
        C --> D["Return action and dist_inputs"]
    end
    
    subgraph "Value Function"
        E["Value Model"] --> F["State Value Prediction"]
        F --> G["Returns/Advantage Calculation"]
    end
    
    subgraph "ActorCritic Integration"
        H["Shared Layers"] --> I["Policy Head"]
        H --> J["Value Head"]
        I --> K["Policy Loss"]
        J --> L["Value Loss"]
        L --> M["Advantage Estimation"]
        M --> K
    end
```

Key components:

1. **Policy Function**:
   - Maps states to actions
   - Often outputs distribution parameters
   - Supports different action distributions (categorical, normal, etc.)

2. **Value Function**:
   - Estimates expected return from a state
   - Used to reduce variance in policy gradient methods
   - May be separate or share layers with policy

3. **Advantage Estimation**:
   - Uses value function to estimate advantages
   - Supports different estimators (Monte Carlo, TD(λ), etc.)
   - Critical for policy gradient methods

Sources:
- [trax/rl/training.py:378-395](trax/rl/training.py:378-395)
- [trax/rl/actor_critic.py:194-296](trax/rl/actor_critic.py:194-296)

## Data Flow

The RL framework implements a specific data flow for training agents:

```mermaid
flowchart TD
    A["Environment"] --> B["Agent.policy()"]
    B --> C["Action"]
    C --> A
    A --> D["Reward, Next Observation"]
    D --> E["Trajectory"]
    E --> F["TrajectoryBatchStream"]
    F --> G["Training Batches"]
    G --> H["Policy/Value Trainers"]
    H --> I["Updated Models"]
    I --> B
```

Key data structures:

1. **Trajectory**: 
   - Records sequence of observations, actions, rewards, dones
   - Manages episode boundaries

2. **TimeStepBatch**: 
   - Batched version of trajectory data
   - Includes masks for padding
   - Contains environment info (control masks, discount masks)

3. **Training Batches**:
   - Processed slices of trajectories
   - Fed to the policy and value trainers

Sources:
- [trax/rl/training.py:161-182](trax/rl/training.py:161-182)
- [trax/rl/task.py:30-75](trax/rl/task.py:30-75)
- [trax/rl/task.py:660-787](trax/rl/task.py:660-787)

## Configuration and Integration

The RL Training Framework integrates with Trax's configuration system and supervised training components.

### Configuration with Gin

The framework uses the Gin configuration system to define hyperparameters and model architectures:

- Allows specifying environment, network architecture, optimizer, etc.
- Supports different algorithm configurations
- Makes experiments reproducible

Example configuration (simplified):

```
# Define policy and value models
Policy.body = @trax.models.MLP
Value.body = @trax.models.MLP
MLP.layer_widths = (64,)

# Define algorithm parameters
PPO.value_model = @trax.models.Value
PPO.policy_model = @trax.models.Policy
PPO.advantage_estimator = @trax.rl.advantages.td_lambda
PPO.n_trajectories_per_epoch = 50
```

Sources:
- [trax/rl/configs/light_cartpole.gin:15-176](trax/rl/configs/light_cartpole.gin:15-176)

### Integration with Supervised Training

The RL framework leverages Trax's supervised training infrastructure for model updates:

- Uses `supervised.Trainer` for policy and value model training
- Specializes loss functions for RL objectives
- Reuses optimizers, learning rate schedulers, etc.

Sources:
- [trax/rl/training.py:348-364](trax/rl/training.py:348-364)
- [trax/rl/actor_critic.py:174-184](trax/rl/actor_critic.py:174-184)

## Usage Example

To train an RL agent using this framework:

1. Define an `RLTask` with your environment
2. Create a policy model and optionally a value model
3. Initialize the appropriate agent class
4. Call the `run` method to train

Basic usage pattern:

```python
# Create a task
task = rl_task.RLTask('CartPole-v0', max_steps=200)

# Define model architecture
policy_model = functools.partial(
    models.Policy,
    body=lambda mode: tl.Serial(tl.Dense(64), tl.Relu())
)

# Create and train an agent
agent = training.PolicyGradient(
    task=task,
    model_fn=policy_model,
    optimizer=opt.Adam,
    batch_size=128,
    n_trajectories_per_epoch=10
)

# Run training
agent.run(n_epochs=100)
```

Sources:
- [trax/rl/training_test.py:134-148](trax/rl/training_test.py:134-148)
- [trax/rl/actor_critic_test.py:86-110](trax/rl/actor_critic_test.py:86-110)

## Summary

The RL Training Framework in Trax provides:

1. A flexible base `Agent` class that defines the core RL interface
2. Specialized agent types for different RL approaches (policy-based, value-based, actor-critic)
3. Trajectory management for collecting and processing experience
4. Integration with Trax's neural network models and training infrastructure
5. Support for various RL algorithms through specialized implementations

This framework enables the implementation of complex RL algorithms while reusing core components and maintaining a consistent interface.

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/rl/actor_critic.py](trax/rl/actor_critic.py)
- [trax/rl/actor_critic_joint.py](trax/rl/actor_critic_joint.py)
- [trax/rl/actor_critic_joint_test.py](trax/rl/actor_critic_joint_test.py)
- [trax/rl/actor_critic_test.py](trax/rl/actor_critic_test.py)
- [trax/rl/atari_test.py](trax/rl/atari_test.py)
- [trax/rl/configs/light_cartpole.gin](trax/rl/configs/light_cartpole.gin)
- [trax/rl/distributions.py](trax/rl/distributions.py)
- [trax/rl/distributions_test.py](trax/rl/distributions_test.py)
- [trax/rl/rl_layers.py](trax/rl/rl_layers.py)
- [trax/rl/task.py](trax/rl/task.py)
- [trax/rl/task_test.py](trax/rl/task_test.py)
- [trax/rl/training.py](trax/rl/training.py)
- [trax/rl/training_test.py](trax/rl/training_test.py)

</details>



Actor-critic methods are a family of reinforcement learning algorithms that combine policy-based and value-based approaches. This page covers the implementation of actor-critic methods in Trax, explaining the architecture, key algorithms, and usage patterns. For information about general reinforcement learning concepts in Trax, see [Reinforcement Learning](#4).

## Overview of Actor-Critic Methods

Actor-critic methods maintain two key components:
- An **actor** (policy network) that determines which actions to take
- A **critic** (value network) that evaluates those actions by estimating value functions

This architecture combines the advantages of both policy-based methods (ability to learn stochastic policies, handle continuous action spaces) and value-based methods (lower variance in updates, improved sample efficiency).

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        Env["Environment"] --> |"State St"| Actor["Actor (Policy Network)"]
        Actor --> |"Action At"| Env
        Env --> |"Reward Rt+1"| Critic["Critic (Value Network)"]
        Env --> |"State St+1"| Critic
        Critic --> |"Value Estimate V(St)"| Advantage["Advantage Calculation"]
        Advantage --> |"Advantage A(St,At)"| PolicyUpdate["Policy Update"]
        PolicyUpdate --> Actor
        Critic --> |"TD Error"| CriticUpdate["Value Update"]
        CriticUpdate --> Critic
    end
```

Sources: [trax/rl/actor_critic.py:41-446](trax/rl/actor_critic.py:41-446), [trax/rl/actor_critic_joint.py:33-173](trax/rl/actor_critic_joint.py:33-173)

## Implementation Approaches in Trax

Trax provides two main approaches to implementing actor-critic methods:

### 1. Separate Networks Approach

In this approach, the policy (actor) and value function (critic) are implemented as separate networks and trained with their own optimizers. This is implemented in the `ActorCriticAgent` class.

### 2. Joint Network Approach

This approach uses a single network with shared layers and separate heads for policy and value outputs. This is implemented in the `ActorCriticJointAgent` class.

```mermaid
graph TD
    subgraph "Implementation Approaches"
        subgraph "Separate Networks (ActorCriticAgent)"
            A1["Observation"] --> B1["Policy Network"]
            A1 --> C1["Value Network"]
            B1 --> D1["Policy Output"]
            C1 --> E1["Value Output"]
            F1["Optional Shared Layers"] --> B1
            F1 --> C1
        end
        
        subgraph "Joint Network (ActorCriticJointAgent)"
            A2["Observation"] --> B2["Shared Layers"]
            B2 --> C2["Policy Head"]
            B2 --> D2["Value Head"]
            C2 --> E2["Policy Output"]
            D2 --> F2["Value Output"]
        end
    end
```

Sources: [trax/rl/actor_critic.py:41-446](trax/rl/actor_critic.py:41-446), [trax/rl/actor_critic_joint.py:33-173](trax/rl/actor_critic_joint.py:33-173)

## Class Hierarchy

The actor-critic implementation in Trax is built on a hierarchy of classes:

```mermaid
graph TD
    Agent["Agent"] --> PolicyAgent["PolicyAgent"]
    Agent --> ValueAgent["ValueAgent"]
    Agent --> ACJA["ActorCriticJointAgent"]
    PolicyAgent --> ACA["ActorCriticAgent"]
    ACA --> ABACA["AdvantageBasedActorCriticAgent"]
    ABACA --> A2C["A2C"]
    ABACA --> PPO["PPO"]
    ABACA --> AWR["AWR"]
    ABACA --> SAWR["SamplingAWR"]
    ACJA --> PPOJ["PPOJoint"]
    ACJA --> A2CJ["A2CJoint"]
    ACJA --> AWRJ["AWRJoint"]
    Agent --> LACA["LoopActorCriticAgent"]
    LACA --> LA2C["LoopA2C"]
    LACA --> LAWR["LoopAWR"]
```

- `Agent`: Base class for all RL agents
- `PolicyAgent`: Base class for agents with policy models
- `ActorCriticAgent`: Base class for actor-critic agents with separate networks
- `AdvantageBasedActorCriticAgent`: Base class for advantage-based actor-critic algorithms
- `ActorCriticJointAgent`: Base class for actor-critic agents with joint networks
- `LoopActorCriticAgent`: Alternative implementation using the training Loop

Sources: [trax/rl/training.py:45-283](trax/rl/training.py:45-283), [trax/rl/actor_critic.py:41-608](trax/rl/actor_critic.py:41-608), [trax/rl/actor_critic_joint.py:33-173](trax/rl/actor_critic_joint.py:33-173)

## Core Components

### ActorCriticAgent

The `ActorCriticAgent` class is the foundation for implementing actor-critic methods with separate networks:

```mermaid
graph TD
    subgraph "ActorCriticAgent"
        Init["__init__()"] --> PD["_policy_dist: Distribution"]
        Init --> PT["_policy_trainer: Trainer"]
        Init --> VT["_value_trainer: Trainer"]
        Init --> PCM["_policy_collect_model"]
        Init --> PEM["_policy_eval_model"]
        Init --> VEM["_value_eval_model"]
        
        Agent["run()"] --> CT["collect_trajectories()"]
        CT --> Policy["policy()"]
        CT --> P["play()"]
        
        Agent --> TE["train_epoch()"]
        TE --> PBS["policy_batches_stream()"]
        TE --> VBS["value_batches_stream()"]
        TE --> RVM["_run_value_model()"]
        
        PBS --> PI["policy_inputs()"]
        VBS --> AE["_advantage_estimator"]
        PBS --> RVM
        VBS --> RVM
        
        TE --> Train["train policy and value networks"]
        Train --> PT
        Train --> VT
    end
```

Key methods:
- `__init__(task, value_model, policy_model, ...)`: Initializes both policy and value models
- `policy(trajectory, temperature)`: Chooses actions based on the current policy
- `value_batches_stream()`: Creates input batches for value training
- `policy_batches_stream()`: Creates input batches for policy training
- `train_epoch()`: Trains both networks for one epoch
- `_run_value_model()`: Runs the value model to get value estimates

Sources: [trax/rl/actor_critic.py:41-446](trax/rl/actor_critic.py:41-446)

### AdvantageBasedActorCriticAgent

This class extends `ActorCriticAgent` with functionality for advantage estimation:

Key methods:
- `policy_inputs(trajectory, values)`: Creates policy inputs using advantage estimates
- `_preprocess_advantages(advantages)`: Normalizes advantages for training stability

Sources: [trax/rl/actor_critic.py:478-596](trax/rl/actor_critic.py:478-596)

### ActorCriticJointAgent

The `ActorCriticJointAgent` class implements actor-critic methods with a joint network:

Key methods:
- `__init__(task, joint_model, ...)`: Initializes a joint policy-value model
- `joint_loss()`: Combines policy and value losses
- `batches_stream()`: Creates inputs for the joint model
- `policy(trajectory, temperature)`: Chooses actions based on the current policy
- `train_epoch()`: Trains the joint model for one epoch

Sources: [trax/rl/actor_critic_joint.py:33-206](trax/rl/actor_critic_joint.py:33-206)

## Actor-Critic Algorithms

Trax implements several actor-critic algorithms, each with specific characteristics:

| Algorithm | On/Off-Policy | Key Features | Implementation |
|-----------|---------------|--------------|----------------|
| A2C | On-policy | Basic advantage actor-critic | `A2C`, `A2CJoint` |
| PPO | On-policy | Clipped surrogate objective for stable updates | `PPO`, `PPOJoint` |
| AWR | Off-policy | Advantage-weighted regression for policy learning | `AWR`, `AWRJoint`, `SamplingAWR` |

### A2C (Advantage Actor-Critic)

A2C is an on-policy algorithm that uses advantage estimates to scale policy gradients, reducing variance in updates.

The policy loss is defined as:
```python
a2c_objective = -jnp.sum(new_log_probs * advantages * mask) / jnp.sum(mask)
```

Sources: [trax/rl/rl_layers.py:170-220](trax/rl/rl_layers.py:170-220), [trax/rl/actor_critic_joint.py:458-588](trax/rl/actor_critic_joint.py:458-588)

### PPO (Proximal Policy Optimization)

PPO is an on-policy algorithm that uses a surrogate objective with clipping to prevent large policy updates, resulting in more stable learning.

The PPO objective is defined as:
```python
ppo_objective = jnp.minimum(
    probs_ratio * advantages,                          # Unclipped objective
    jnp.clip(probs_ratio, 1-epsilon, 1+epsilon) * advantages  # Clipped objective
)
```

Sources: [trax/rl/rl_layers.py:109-167](trax/rl/rl_layers.py:109-167), [trax/rl/actor_critic_joint.py:208-455](trax/rl/actor_critic_joint.py:208-455)

### AWR (Advantage Weighted Regression)

AWR is an off-policy algorithm that treats policy learning as a supervised regression problem weighted by advantages. It is more sample-efficient but potentially less stable than on-policy methods.

The key idea is to weight policy updates by exponentially-transformed advantages:
```python
weights = jnp.exp(advantages / beta)
weights = jnp.minimum(weights, w_max)  # Weight clipping for stability
```

Sources: [trax/rl/actor_critic.py:611-936](trax/rl/actor_critic.py:611-936), [trax/rl/actor_critic_joint.py:590-731](trax/rl/actor_critic_joint.py:590-731)

## Training Process

The actor-critic training process follows these steps:

```mermaid
graph TD
    Start["Start Training"] --> Init["Initialize policy and value networks"]
    Init --> CollectTrajs["Collect trajectories using current policy"]
    CollectTrajs --> ComputeAdv["Compute advantages using value network"]
    ComputeAdv --> TrainValue["Train value network"]
    TrainValue --> TrainPolicy["Train policy network"]
    TrainPolicy --> ShouldContinue{"Continue training?"}
    ShouldContinue -->|"Yes"| CollectTrajs
    ShouldContinue -->|"No"| End["End Training"]
    
    subgraph "Collecting Trajectories"
        CT1["Get observation"] --> CT2["Choose action using policy()"]
        CT2 --> CT3["Take action in environment"]
        CT3 --> CT4["Get reward and next observation"]
        CT4 --> CT5["Store transition"]
        CT5 --> CT6{"Episode done?"}
        CT6 -->|"No"| CT1
        CT6 -->|"Yes"| CT7["Calculate returns"]
    end
    
    subgraph "Computing Advantages"
        CA1["Get value estimates"] --> CA2["Calculate returns"]
        CA2 --> CA3["Advantages = returns - values"]
        CA3 --> CA4["Normalize advantages (optional)"]
    end
```

Sources: [trax/rl/actor_critic.py:386-445](trax/rl/actor_critic.py:386-445), [trax/rl/actor_critic_joint.py:195-206](trax/rl/actor_critic_joint.py:195-206), [trax/rl/training.py:207-279](trax/rl/training.py:207-279)

## Usage Example

Here's an example of configuring and using the PPO algorithm from a configuration file:

```python
# Define the policy and value models
PPO.value_model = @trax.models.Value
PPO.value_optimizer = @trax.optimizers.Adam
PPO.value_batch_size = 32
PPO.value_train_steps_per_epoch = 10
PPO.value_lr_schedule = @value/multifactor
PPO.value_evals_per_epoch = 1
PPO.value_eval_steps = 1
PPO.policy_model = @trax.models.Policy
PPO.policy_optimizer = @trax.optimizers.Adam
PPO.policy_batch_size = 32
PPO.policy_train_steps_per_epoch = 10
PPO.policy_lr_schedule = @policy/multifactor
PPO.policy_evals_per_epoch = 1
PPO.policy_eval_steps = 1
PPO.advantage_estimator = @trax.rl.advantages.td_lambda
PPO.n_trajectories_per_epoch = 50
```

Sources: [trax/rl/configs/light_cartpole.gin:84-102](trax/rl/configs/light_cartpole.gin:84-102)

## Key Implementation Details

### Advantage Estimation

Advantage estimation is a critical component of actor-critic methods, helping to reduce variance in policy updates. Trax supports several advantage estimation methods:

- TD-λ (`td_lambda`): Uses a combination of n-step returns
- GAE (Generalized Advantage Estimation): Uses an exponentially-weighted average of n-step returns
- Monte Carlo: Uses full episode returns

```python
# Example of TD-λ parameter configuration
td_lambda.lambda_ = 0.95
```

Sources: [trax/rl/configs/light_cartpole.gin:74](trax/rl/configs/light_cartpole.gin:74), [trax/rl/actor_critic.py:496-511](trax/rl/actor_critic.py:496-511)

### Policy Distributions

The policy network outputs parameters for a probability distribution over actions. The specific distribution depends on the action space:

- `Categorical`: For discrete action spaces
- `Gaussian`: For continuous action spaces

```mermaid
graph TD
    subgraph "Policy Network"
        Input["Observation"] --> Network["Policy Model"]
        Network --> DistParams["Distribution Parameters"]
        DistParams --> Dist["Probability Distribution"]
        Dist --> Action["Sample Action"]
        Dist --> LogProb["Log Probability"]
        LogProb --> PolicyLoss["Policy Loss"]
    end
```

Sources: [trax/rl/distributions.py:26-216](trax/rl/distributions.py:26-216), [trax/rl/actor_critic.py:378-395](trax/rl/actor_critic.py:378-395)

### Shared Layers

Actor-critic methods can benefit from sharing layers between the policy and value networks:

```python
# Example of configuring shared layers
n_shared_layers = 2  # First 2 layers are shared between policy and value networks
```

When using shared layers, the weights are copied between networks during training:

```mermaid
graph TD
    subgraph "Network with Shared Layers"
        Obs["Observation"] --> SL1["Shared Layer 1"]
        SL1 --> SL2["Shared Layer 2"]
        SL2 --> PL["Policy Layers"]
        SL2 --> VL["Value Layers"]
        PL --> POut["Policy Output"]
        VL --> VOut["Value Output"]
    end
    
    subgraph "Weight Sharing During Training"
        TE["train_epoch()"] --> CSL["Copy shared layer weights"]
        CSL --> TPT["Train policy network"]
        CSL --> TVT["Train value network"]
        TPT --> CSL2["Copy updated shared layers back"]
        CSL2 --> TVT
    end
```

Sources: [trax/rl/actor_critic.py:391-419](trax/rl/actor_critic.py:391-419), [trax/rl/actor_critic.py:449-476](trax/rl/actor_critic.py:449-476)

## Conclusion

Actor-critic methods provide a powerful framework for reinforcement learning, combining the advantages of both policy-based and value-based approaches. Trax implements these methods with flexibility, allowing for separate or joint policy-value networks, various advantage estimation techniques, and different policy optimization algorithms.

The key algorithms implemented include A2C, PPO, and AWR, each with specific characteristics suitable for different RL problems. By understanding the architecture and implementation details of these algorithms in Trax, you can effectively apply them to your reinforcement learning tasks.

Sources: [trax/rl/actor_critic.py](trax/rl/actor_critic.py), [trax/rl/actor_critic_joint.py](trax/rl/actor_critic_joint.py), [trax/rl/training.py](trax/rl/training.py), [trax/rl/task.py](trax/rl/task.py)

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/acceleration_test.py](trax/layers/acceleration_test.py)
- [trax/layers/research/sparsity.py](trax/layers/research/sparsity.py)
- [trax/layers/research/sparsity_test.py](trax/layers/research/sparsity_test.py)
- [trax/models/research/configurable_transformer.py](trax/models/research/configurable_transformer.py)
- [trax/models/research/predict_terraformer.py](trax/models/research/predict_terraformer.py)
- [trax/models/research/transformer2.py](trax/models/research/transformer2.py)
- [trax/models/research/transformer2_test.py](trax/models/research/transformer2_test.py)
- [trax/supervised/configs/reformer_addition.gin](trax/supervised/configs/reformer_addition.gin)
- [trax/supervised/decoding.py](trax/supervised/decoding.py)
- [trax/supervised/decoding_test.py](trax/supervised/decoding_test.py)
- [trax/supervised/decoding_timing_test.py](trax/supervised/decoding_timing_test.py)

</details>



This page provides an overview of advanced capabilities and techniques in Trax that enable efficient training and inference for large language models. These features focus on improving memory efficiency, computational performance, and model quality through specialized architectures and algorithms.

For basic usage of models and layers, see the [Core Architecture](#2) page. For details on specific model implementations, see the [Models](#3) page.

## Decoding and Text Generation

Trax provides robust utilities for generating text from trained language models and sequence-to-sequence models. The decoding module implements autoregressive sampling and beam search algorithms optimized for efficiency during inference.

```mermaid
flowchart LR
    subgraph "Decoding Process"
        A["Input Tokens"] --> B["Model in 'predict' mode"]
        B --> C["Autoregressive Sampling"]
        B --> D["Beam Search"]
        C --> E["Output Sequence"]
        D --> F["N-best Output Sequences"]
    end

    subgraph "Sampling Options"
        G["Temperature"] --> C
        H["Top-k filtering"] --> C
        I["Beam width"] --> D
        J["Length penalty"] --> D
    end
```

### Autoregressive Sampling

Autoregressive sampling generates text one token at a time, using previously generated tokens as context. This is the primary method for text generation in language models.

Trax implements two key functions:

- `autoregressive_sample_stream`: Yields tokens one at a time, allowing for streaming output generation
- `autoregressive_sample`: Produces a complete sequence up to a specified length or until an end-of-sequence token

```python
# Example of autoregressive sampling
output = decoding.autoregressive_sample(
    model,             # Model in 'predict' mode
    inputs=prefix,     # Optional prefix tokens
    batch_size=1,      # Number of sequences to generate
    temperature=0.8,   # Controls randomness (lower = more deterministic)
    max_length=100     # Maximum sequence length
)
```

The sampling supports specialized modes for different model architectures, including transformer and reformer models with their specific attention caching mechanisms.

Sources: [trax/supervised/decoding.py:22-176](), [trax/supervised/decoding_test.py:40-187]()

### Beam Search

Beam search explores multiple possible sequences in parallel, maintaining a set of the top-N most likely sequences at each step. This produces higher quality output for tasks like translation where finding the most probable sequence is important.

```python
# Example of beam search
outputs = decoding.beam_search(
    model,            # Model in 'predict' mode
    inputs=source,    # Source sequence
    n_beams=4,        # Number of beams to maintain
    max_length=100,   # Maximum sequence length
    length_penalty=0.6 # Penalizes shorter sequences
)
```

The beam search implementation efficiently reuses computation across beams when calculating next token probabilities, significantly improving performance compared to naive implementations.

Sources: [trax/supervised/decoding.py:179-264](), [trax/supervised/decoding_test.py:189-202]()

## Memory-Efficient Architecture

Trax implements several techniques to reduce memory usage during training and inference, enabling work with larger models and longer sequences.

```mermaid
flowchart TD
    subgraph "Memory Optimization Techniques"
        A["Reversible Layers"] --> E["Memory-Efficient Training"]
        B["Chunking"] --> E
        C["Acceleration"] --> F["Faster Inference"]
        D["Sparse Architectures"] --> E
        D --> F
    end
    
    subgraph "Implementation Methods"
        G["ReversibleLayer Class"] --> A
        H["Chunk Layer"] --> B
        I["Accelerate Wrapper"] --> C
        J["Factored Computations"] --> D
        K["Locality-Sensitive Hashing"] --> D
    end
```

### Reversible Layers

Reversible layers allow the model to discard activations during the forward pass and recompute them during backpropagation, drastically reducing memory requirements for deep networks.

Trax implements this through the `ReversibleLayer` interface with required `forward` and `reverse` methods:

```python
class ReversibleReshapePermute(reversible.ReversibleLayer):
  """Simple and fast, reversible, random-looking permutation layer."""

  def forward(self, x):
    # Forward computation
    return transformed_x

  def reverse(self, y, weights=(), state=(), new_state=(), rng=None):
    # Reverse computation that reconstructs the input
    return original_x
```

Sources: [trax/layers/research/sparsity.py:38-101]()

### Chunking

The `Chunk` layer processes long sequences in manageable chunks, reducing peak memory usage:

```python
# Process a large layer in chunks of 256 elements
chunked_layer = tl.Chunk(large_layer, chunk_size=256)
```

This is particularly useful for:
- Processing very long sequences
- Using large feed-forward layers in transformers
- Handling large batch sizes

Sources: [trax/layers/acceleration_test.py:64-97]()

### Acceleration

The `Accelerate` wrapper optimizes layers for accelerator hardware (like TPUs and GPUs), including:
- Automatic padding to hardware-optimal dimensions
- Just-in-time compilation of computations
- Memory optimizations specific to accelerator hardware

```python
# Optimize model for accelerator hardware
accelerated_model = tl.Accelerate(model)
```

Sources: [trax/layers/acceleration_test.py:30-50](), [trax/supervised/decoding_timing_test.py:136-137]()

## Efficient Attention Mechanisms

Trax implements several advanced attention mechanisms that improve efficiency for long sequences or large models.

```mermaid
flowchart TD
    subgraph "Efficient Attention Variants"
        A["Standard Attention 
        O(L²D)"] -->|"Optimization"| B["LSH Attention 
        O(L log L × D)"]
        A -->|"Optimization"| C["FAVOR+ Attention 
        O(L × D)"]
        A -->|"Optimization"| D["Sparse/Factored
        Attention"]
    end
    
    subgraph "Implementation Details"
        E["Locality-Sensitive Hashing"] --> B
        F["Random Features Method"] --> C
        G["Low-Rank Approximation"] --> D
        H["Multiplicative Attention"] --> D
        I["Convolutional Patterns"] --> D
    end
```

### FAVOR+ Attention

Fast Attention Via positive Orthogonal Random features (FAVOR+) approximates the attention calculation using a low-rank representation, reducing the complexity from O(L²) to O(L) for sequence length L:

```python
favor_attention = sparsity.FavorAttention(
    d_feature=512,
    n_heads=8,
    n_random_features=256,
    use_approximate_softmax=True
)
```

This enables processing extremely long sequences efficiently and is particularly useful for document-level tasks.

Sources: [trax/layers/research/sparsity.py:762-895]()

### Low-Rank and Multiplicative Attention

Trax provides several attention variants that use low-rank approximations or multiplicative techniques to reduce parameters and computation:

- `LowRankCausalAttention`: Uses low-rank matrices to approximate Q/K/V projections
- `MultiplicativeCausalAttention`: Scales input dimensions before projection
- `MultiplicativeModularCausalAttention`: Combines factored computation with local connectivity
- `MultiplicativeConvCausalAttention`: Adds convolution patterns to attention

These variants can be much more parameter-efficient while maintaining model quality for many tasks.

Sources: [trax/layers/research/sparsity.py:435-460](), [trax/layers/research/sparsity.py:574-596](), [trax/layers/research/sparsity.py:608-759]()

### Modular and Convolutional Causal Attention

These attention variants apply locality principles to attention computation:

- `ModularCausalAttention`: Divides the input into modules with local connectivity
- `ConvCausalAttention`: Uses convolutional patterns in attention calculations

```python
modular_attention = sparsity.ModularCausalAttention(
    d_feature=512, 
    n_heads=8, 
    sparsity=16  # Number of modules
)
```

These approaches are particularly effective for problems with local structure or when parameter efficiency is critical.

Sources: [trax/layers/research/sparsity.py:183-215](), [trax/layers/research/sparsity.py:313-345]()

## Sparse and Factored Layers

Trax includes specialized layer implementations that reduce parameters and computation through sparsity and factorization techniques.

```mermaid
flowchart TD
    subgraph "Sparse Layer Types"
        A["SparseDenseWithOptions"] -->|"configures"| B["Standard Dense"]
        A -->|"configures"| C["FactoredDense"]
        A -->|"configures"| D["LocallyConnectedDense"]
        A -->|"configures"| E["LowRankDense"]
        A -->|"configures"| F["EinsumDense"]
    end
    
    subgraph "Feed-Forward Sparsity"
        G["SparseFF"] --> J["Sparse Computation"]
        H["BlockSparseFF"] --> J
        I["SwitchSparseFF"] --> J
    end
```

### FactoredDense

The `FactoredDense` layer uses a factorized representation to reduce parameters:

```python
factored_dense = sparsity.FactoredDense(
    n_modules=4,   # Number of factorization modules
    d_in=1024,     # Input dimension
    d_out=1024     # Output dimension
)
```

This reduces parameter count from O(d_in × d_out) to approximately O((d_in + d_out) × n_modules), which can be significant for large dimensions.

Sources: [trax/layers/research/sparsity.py:463-531]()

### LocallyConnectedDense

The `LocallyConnectedDense` layer divides input and output dimensions into modules with local connectivity:

```python
locally_connected = sparsity.LocallyConnectedDense(
    n_modules=8,    # Number of modules
    n_units=64,     # Units per module
    kernel_size=3   # For local connections
)
```

This creates a sparser parameter matrix that leverages local patterns in the data.

Sources: [trax/layers/research/sparsity.py:145-180](), [trax/layers/research/sparsity.py:232-242]()

### SparseDenseWithOptions

The `SparseDenseWithOptions` function provides a unified interface to different sparse layer variants:

```python
layer = sparsity.SparseDenseWithOptions(
    n_units=1024,            # Output dimension
    d_input=1024,            # Input dimension
    sparsity_type='mult',    # Type of sparsity
    sparsity=8,              # Sparsity level
    prob_sparse=0.8          # Probability of using sparse variant
)
```

This makes it easy to experiment with different sparsity techniques and find the optimal approach for a specific task.

Sources: [trax/layers/research/sparsity.py:394-432](), [trax/layers/research/sparsity_test.py:244-269]()

## Sparse Feed-Forward Blocks

Trax implements several variants of sparse feed-forward networks that reduce computation and parameters:

```mermaid
flowchart LR
    subgraph "FeedForwardWithOptions"
        A["Input"] --> B["Layer Normalization"]
        B --> C["Choice of FF Implementation"]
        C -->|"Standard"| D["Dense + Activation + Dense"]
        C -->|"Sparse"| E["SparseFF"]
        C -->|"Block Sparse"| F["BlockSparseFF"]
        C -->|"Switch"| G["SwitchSparseFF"]
        D --> H["Dropout"]
        E --> H
        F --> H
        G --> H
        H --> I["Output"]
    end
```

### Configurable Feed-Forward Networks

The `FeedForwardWithOptions` function in the configurable transformer module provides a unified interface to various feed-forward implementations:

```python
ff_block = FeedForwardWithOptions(
    d_model=512,          # Model dimension
    d_ff=2048,            # Feed-forward dimension
    dropout=0.1,          # Dropout rate
    ff_activation=tl.Relu,# Activation function
    ff_sparsity=64,       # Sparsity factor
    ff_sparsity_type='1inN', # Type of sparsity
    mode='train'          # Mode of operation
)
```

This enables easy experimentation with different FF block implementations.

Sources: [trax/models/research/configurable_transformer.py:38-133]()

### Sparsity Types

The configurable transformer supports multiple sparsity types:

1. `1inN` - Uses the `SparseFF` layer that selects a subset of FF parameters
2. `Block` - Uses `BlockSparseFF` that routes computations through specialized blocks
3. `Switch` - Uses `SwitchSparseFF` that implements a switch-like routing mechanism

These sparse variants can significantly reduce computation and parameter count while maintaining model quality.

Sources: [trax/models/research/configurable_transformer.py:76-115](), [trax/layers/research/sparsity_test.py:31-195]()

## Model Configuration and Customization

Trax provides extensive configurability for transformers and related architectures, enabling rapid experimentation with advanced features.

```mermaid
flowchart TD
    subgraph "Configurable Components"
        A["ConfigurableTransformerLM"] --> B["Embedding Options"]
        A --> C["Positional Encoding Options"]
        A --> D["Feed-Forward Options"]
        A --> E["Attention Type Options"]
        A --> F["Loss Sparsity Options"]
    end
    
    subgraph "Architectural Variants"
        G["Transformer"] --- A
        H["Reformer"] --- A
        I["Terraformer"] --- A
    end
```

### Positional Encoding Options

Trax supports multiple positional encoding schemes:

```python
positional_encoder = PositionalEncoder(
    mode='train',
    dropout=0.1,
    max_len=2048,
    pos_type='sinusoidal',  # Options: None, 'timing', 'sin-cos', 'fixed-base',
                           # 'infinite', 'infinite-affine', 'time-bin', 'axial'
    pos_axial_shape=(32, 64),  # For axial positional encoding
    pos_d_axial_embs=(256, 256)  # Dimensions for axial encoding
)
```

Different encoding schemes are optimal for different tasks and sequence lengths, especially for very long sequences.

Sources: [trax/models/research/configurable_transformer.py:157-216]()

### Configurability for Text Generation

The configurable transformer architecture allows customizing every aspect relevant to text generation:

```python
model = ConfigurableTransformerLM(
    vocab_size=32000,
    d_model=1024,
    d_ff=4096,
    n_layers=24,
    n_heads=16,
    attention_type=tl.MultiplicativeConvCausalAttention,
    ff_sparsity=64,
    loss_sparsity_type='mult',
    dropout=0.1,
    max_len=2048
)
```

This configurability enables finding the right architecture for specific tasks and datasets, balancing performance, memory usage, and generation quality.

For long-sequence applications, Trax provides the ability to handle sequences of tens of thousands of tokens through specialized attention mechanisms like FAVOR+ and LSH attention.

Sources: [trax/models/research/configurable_transformer.py:444-567]()

## Performance Optimization Examples

For practical applications, Trax provides utilities to optimize model performance, especially for text generation:

```mermaid
flowchart TD
    subgraph "Performance Optimization"
        A["Original Model"] --> B["Model with Accelerate Wrapper"]
        B --> C["Optimize Decoding Parameters"]
        C --> D["Memory-Optimized Generation"]
    end
    
    subgraph "Optimization Techniques"
        E["EinsumDense for Decoding"] --> D
        F["Sparse Loss Layer"] --> D
        G["Memory Profiling"] --> C
        H["Chunked Processing"] --> D
    end
```

### Optimizing Decoding Speed

Specialized layer implementations can significantly improve decoding speed:

```python
# EinsumDense is faster for decoding compared to standard Dense
layer = sparsity.EinsumDense(
    d_input=1024, 
    d_output=32000, 
    use_bias=True
)
```

The `decoding_timing_test.py` file provides benchmarks for different layer implementations, showing that `EinsumDense` and sparse variants can be significantly faster for decoding.

Sources: [trax/supervised/decoding_timing_test.py:378-434](), [trax/layers/research/sparsity.py:356-381]()

### Memory Optimization for Generation

For generating very long sequences, memory optimization is crucial:

```python
model = tl.Accelerate(model)  # Optimize for hardware
chunked_model = tl.Chunk(model, chunk_size=256)  # Process in chunks
```

Combining acceleration, chunking, and sparse architectures enables generating sequences that would otherwise exceed device memory limits.

Sources: [trax/supervised/decoding_timing_test.py:68-186](), [trax/models/research/predict_terraformer.py:203-249]()

## Summary

Trax's advanced features enable efficient training and inference for large language models and transformers through:

1. Memory-efficient architecture components (reversible layers, chunking)
2. Efficient attention mechanisms (FAVOR+, LSH, multiplicative variants)
3. Sparse and factored layers that reduce parameter count
4. Highly configurable model architectures for experimentation
5. Optimized text generation algorithms (autoregressive sampling, beam search)

These features allow Trax to handle longer sequences, larger models, and faster inference compared to standard implementations.

---

# Page: Decoding and Text Generation

# Decoding and Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/acceleration_test.py](trax/layers/acceleration_test.py)
- [trax/models/research/predict_terraformer.py](trax/models/research/predict_terraformer.py)
- [trax/supervised/decoding.py](trax/supervised/decoding.py)
- [trax/supervised/decoding_test.py](trax/supervised/decoding_test.py)
- [trax/supervised/decoding_timing_test.py](trax/supervised/decoding_timing_test.py)

</details>



This document describes Trax's text generation capabilities, focusing on the autoregressive sampling and beam search algorithms implemented in the `decoding` module. For information about model architectures used for text generation, see [Transformer Architecture](#3.1) and [Reformer Architecture](#3.2).

## Purpose and Architecture

The `trax.supervised.decoding` module provides functionality for generating text with trained language models and sequence-to-sequence models. It includes implementations for:

1. **Autoregressive sampling** - Generating tokens one at a time based on previous tokens
2. **Beam search** - Maintaining multiple candidate sequences during generation
3. **Streaming interfaces** - Allowing token-by-token processing for interactive applications

These capabilities work with Trax models configured in `'predict'` mode, which optimizes them for efficient token-by-token generation.

### System Architecture

```mermaid
flowchart TD
    A["trax.supervised.decoding"] --- B["autoregressive_sample_stream"]
    A --- C["autoregressive_sample"]
    A --- D["beam_search"]
    B -->|"used by"| C
    E["Models (predict mode)"] -->|"input to"| A
    F["Tokenized Input"] -->|"optional prefix"| A
    A -->|"outputs"| G["Generated Sequences"]
    H["Temperature Parameter"] -->|"controls randomness"| A
```

Sources: [trax/supervised/decoding.py:1-264]()

## Autoregressive Sampling

Autoregressive sampling is the core text generation method in Trax. It works by repeatedly sampling the next token from the probability distribution produced by the model, conditioned on all previously generated tokens.

### Generation Process

```mermaid
sequenceDiagram
    participant M as "Model (predict mode)"
    participant D as "Decoder"
    participant S as "Sampler"
    Note over M,S: Start with initial token or prefix
    loop For each new position
        D->>M: Forward pass with current sequence
        M->>D: Logits for next position
        D->>D: Apply log_softmax
        D->>S: Apply temperature scaling
        S->>D: Sample next token
        D->>D: Append token to sequence
        alt EOS token or max length reached
            D->>D: Terminate generation
        end
    end
```

Sources: [trax/supervised/decoding.py:23-112](), [trax/supervised/decoding.py:114-176]()

### Implementation Details

The Trax decoding module provides two main functions for autoregressive sampling:

1. **`autoregressive_sample_stream`** - A generator that yields tokens one at a time
2. **`autoregressive_sample`** - Returns complete sequences by collecting tokens from the stream

#### Streaming Interface

The `autoregressive_sample_stream` function implements a streaming interface that yields one token at a time:

```python
def autoregressive_sample_stream(model, inputs=None, batch_size=1, temperature=1.0,
                               start_id=0, accelerate=True, eval_mode=False,
                               eval_min_length=1):
    """Yields samples from model, in autoregressive language model fashion."""
```

Key implementation details:
- Handles both language models (with a single input) and sequence-to-sequence models (with encoder and decoder inputs)
- Manages model state between generated tokens
- Supports optional acceleration for faster generation
- Handles both regular and evaluation modes

Sources: [trax/supervised/decoding.py:23-112]()

#### Complete Sequence Generation

The `autoregressive_sample` function builds on the streaming interface to generate complete sequences:

```python
def autoregressive_sample(model, inputs=None, batch_size=1, temperature=1.0,
                        start_id=0, eos_id=1, max_length=100, accelerate=True,
                        eval_mode=False, eval_min_length=1):
    """Returns a batch of sequences created by autoregressive sampling."""
```

This function:
- Creates a stream of tokens using `autoregressive_sample_stream`
- Collects tokens until an end-of-sequence token is encountered or maximum length is reached
- Returns a batch of complete sequences

Sources: [trax/supervised/decoding.py:114-176]()

## Beam Search

Beam search is a more sophisticated text generation technique that maintains multiple candidate sequences (beams) during generation. It expands each beam with potential next tokens and keeps only the most promising candidates at each step.

### Beam Search Process

```mermaid
flowchart TD
    A["Initialize beams with start token"] --> B["For each step"]
    B --> C["Expand each beam with all possible next tokens"]
    C --> D["Score all candidate sequences"]
    D --> E["Select top n_beams candidates"]
    E -->|"Until max_length\nor all beams complete"| B
    E --> F["Return final beam sequences"]
```

Sources: [trax/supervised/decoding.py:179-263]()

### Implementation

The beam search implementation in Trax maintains `n_beams` candidate sequences at each step of generation:

```python
def beam_search(model, inputs=None, batch_size=1, n_beams=2, start_id=0,
              eos_id=1, max_length=100, length_penalty=1.0, accelerate=True):
    """Returns a batch of n_beams-sequences created by beam search."""
```

Key implementation details:
- Each beam stores the sequence and its cumulative log probability score
- At each step, all beams are expanded with all possible next tokens
- The top `n_beams` candidates with the highest scores are selected for the next step
- Returns the top `n_beams` complete sequences

Sources: [trax/supervised/decoding.py:179-263]()

## Model Configuration for Generation

For text generation to work properly, models must be correctly configured and initialized. The specific requirements depend on the type of model being used.

### Model Requirements

```mermaid
flowchart TD
    A["Model Creation"] --> B["Set mode='predict'"]
    B --> C["Initialize Weights"]
    C --> D["Initialize Shape"]
    D --> E["Ready for Generation"]
    
    subgraph "Shape Initialization"
        F["Language Models"] --> G["(batch_size, 1)"]
        H["Sequence-to-sequence"] --> I["(batch_size, input_length)"] 
        H --> J["(batch_size, 1)"]
    end
```

### Language Models

For language models like `TransformerLM` or `ReformerLM`:

```python
# Create model in predict mode
model = models.TransformerLM(vocab_size=32000, d_model=512, mode='predict')

# Initialize with shape for single token
model.init(shapes.ShapeDtype((1, 1), dtype=np.int32))
```

### Sequence-to-Sequence Models

For sequence-to-sequence models like `Transformer`:

```python
# Create model in predict mode
model = models.Transformer(input_vocab_size=32000, output_vocab_size=32000, 
                          d_model=512, mode='predict')

# Initialize with shapes for encoder input and decoder initial token
model.init((shapes.ShapeDtype((1, input_length), dtype=np.int32),
          shapes.ShapeDtype((1, 1), dtype=np.int32)))
```

Sources: [trax/supervised/decoding_test.py:40-63](), [trax/supervised/decoding_test.py:154-163]()

## Temperature and Sampling

The `temperature` parameter controls the randomness of the text generation process:

| Temperature | Behavior |
|-------------|----------|
| 0.0 | Deterministic (greedy) decoding - always select the most probable token |
| 1.0 | Standard sampling from the model's probability distribution |
| > 1.0 | More randomness - flattens the distribution |
| < 1.0 | Less randomness - sharpens the distribution but still random |

Implementation details:
- The temperature is applied during the sampling process after computing log probabilities
- It's implemented in the `logsoftmax_sample` function from the Trax layers module

Sources: [trax/supervised/decoding.py:101-102]()

## Performance Optimization

### Acceleration

The decoding module supports model acceleration for faster text generation:

```python
# From decoding.py
fast_model = tl.Accelerate(model) if accelerate else model
```

The `Accelerate` layer optimizes model execution by leveraging JAX's compilation capabilities, which can significantly speed up inference, especially for repeated operations with the same shapes.

Sources: [trax/supervised/decoding.py:70](), [trax/supervised/decoding.py:219](), [trax/layers/acceleration_test.py:30-48]()

### Memory-Efficient Models

For generating long sequences, memory-efficient models like `ReformerLM` with Locality Sensitive Hashing (LSH) attention can be used:

```python
attention_type = functools.partial(
    tl.LSHSelfAttention,
    chunk_len=128,
    n_hashes=2,
    n_buckets=[64, 64],
    predict_drop_len=max_len,
    predict_mem_len=max_len,
)
model = models.ReformerLM(vocab_size, attention_type=attention_type, mode='predict')
```

These models are especially useful for text generation tasks that require maintaining context over long sequences.

Sources: [trax/supervised/decoding_test.py:291-328]()

## Usage Examples

### Basic Text Generation

```python
# Initialize model
model = models.TransformerLM(vocab_size=32000, d_model=512, mode='predict')
model.init(shapes.ShapeDtype((1, 1), dtype=np.int32))

# Generate text
generated = decoding.autoregressive_sample(
    model,
    batch_size=1,
    max_length=100,
    temperature=0.8
)
```

### Conditional Generation

```python
# Initialize model
model = models.Transformer(
    input_vocab_size=32000,
    output_vocab_size=32000,
    d_model=512,
    mode='predict'
)
model.init((
    shapes.ShapeDtype((1, input_length), dtype=np.int32),
    shapes.ShapeDtype((1, 1), dtype=np.int32)
))

# Input sequence
inputs = np.array([[token1, token2, token3]])

# Generate text
generated = decoding.autoregressive_sample(
    model,
    inputs=inputs,
    max_length=100,
    temperature=0.6
)
```

### Interactive Generation

```python
model = models.TransformerLM(vocab_size=32000, d_model=512, mode='predict')
model.init(shapes.ShapeDtype((1, 1), dtype=np.int32))

prefix = np.array([[token1, token2, token3]])
for token in decoding.autoregressive_sample_stream(
        model, prefix, temperature=0.7):
    # Process each token as it's generated
    print(token)
    # Can implement custom stopping criteria here
```

### Beam Search Example

```python
model = models.TransformerLM(vocab_size=32000, d_model=512, mode='predict')
model.init(shapes.ShapeDtype((1, 1), dtype=np.int32))

beams = decoding.beam_search(
    model,
    batch_size=1,
    n_beams=5,
    max_length=50
)
```

Sources: [trax/supervised/decoding_test.py:164-202](), [trax/models/research/predict_terraformer.py:236-249]()

## Integration with Model Architectures

The decoding module works with various model architectures in Trax. Here's how different models integrate with the text generation capabilities:

```mermaid
flowchart TD
    A["trax.supervised.decoding"] --- B["autoregressive_sample"]
    A --- C["beam_search"]
    
    subgraph "Language Models"
        D["TransformerLM"]
        E["ReformerLM"]
    end
    
    subgraph "Sequence-to-Sequence Models"
        F["Transformer"]
        G["ConfigurableTerraformer"]
    end
    
    D -->|"compatible with"| A
    E -->|"compatible with"| A
    F -->|"compatible with"| A
    G -->|"compatible with"| A
```

Each model type has specific requirements for initialization and usage with the decoding module:

| Model Type | Mode | Initialization Shape | Notes |
|------------|------|----------------------|-------|
| TransformerLM | predict | (batch_size, 1) | Standard autoregressive language model |
| ReformerLM | predict | (batch_size, 1) | Memory-efficient for long sequences |
| Transformer | predict | ((batch_size, input_length), (batch_size, 1)) | For conditional generation |
| ConfigurableTerraformer | predict | ((batch_size, input_length), (batch_size, 1)) | Advanced transformer with configurable attention |

Sources: [trax/supervised/decoding_test.py:40-53](), [trax/supervised/decoding_test.py:127-153](), [trax/supervised/decoding_test.py:154-163](), [trax/supervised/decoding_test.py:218-253]()

## Best Practices and Limitations

- **Memory Usage**: Memory requirements scale with sequence length, especially for standard Transformer models.
- **Temperature Tuning**: Start with temperature=1.0 and adjust based on desired randomness.
- **Beam Search**: Larger beam sizes (n_beams) can produce better results but increase computation time.
- **Long Sequences**: Use Reformer with LSH attention for very long sequences to avoid memory issues.
- **Initialization**: Ensure models are properly initialized with the correct shapes before decoding.
- **Batching**: Process multiple sequences in parallel for efficiency by increasing the batch_size parameter.

Sources: [trax/supervised/decoding_test.py:291-370](), [trax/supervised/decoding_timing_test.py:187-377]()

---

# Page: Efficient Attention Mechanisms

# Efficient Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/research/efficient_attention.py](trax/layers/research/efficient_attention.py)
- [trax/layers/research/efficient_attention_test.py](trax/layers/research/efficient_attention_test.py)
- [trax/layers/research/position_encodings.py](trax/layers/research/position_encodings.py)
- [trax/layers/research/position_encodings_test.py](trax/layers/research/position_encodings_test.py)
- [trax/layers/research/sparsity.py](trax/layers/research/sparsity.py)
- [trax/layers/research/sparsity_test.py](trax/layers/research/sparsity_test.py)
- [trax/models/reformer/reformer.py](trax/models/reformer/reformer.py)
- [trax/models/reformer/reformer_test.py](trax/models/reformer/reformer_test.py)
- [trax/models/research/configurable_transformer.py](trax/models/research/configurable_transformer.py)
- [trax/models/research/transformer2.py](trax/models/research/transformer2.py)
- [trax/models/research/transformer2_test.py](trax/models/research/transformer2_test.py)
- [trax/supervised/configs/reformer_addition.gin](trax/supervised/configs/reformer_addition.gin)

</details>



This page documents the efficient attention mechanisms implemented in the Trax library. These mechanisms are designed to overcome the memory and computational bottlenecks of standard attention, especially for long sequences. For information about standard attention implementations, see [Attention Layers](#3.1).

## Overview

Attention mechanisms, while powerful, have significant memory and computational requirements that scale quadratically with sequence length. This makes them impractical for very long sequences. Trax implements several efficient attention variants to address these limitations:

1. Memory-efficient attention implementations that reduce memory usage during training
2. LSH (Locality-Sensitive Hashing) attention for approximating full attention with reduced complexity
3. Chunked attention for processing sequences in manageable segments
4. Sparse attention patterns to focus computation on the most important token interactions

```mermaid
flowchart TD
    subgraph "Attention Efficiency Techniques"
        A["Standard Attention\nO(n²) complexity"] -->|"Memory optimizations"| B["Memory-Efficient\nAttention"]
        A -->|"Approximate computation"| C["LSH Self-Attention"]
        A -->|"Segment sequences"| D["Chunked Attention"]
        A -->|"Reduce computation"| E["Sparse Attention"]
    end
    
    B -.-> F["EfficientAttentionBase class"]
    C -.-> F
    D -.-> F
    F --> G["Used in Reformer model"]
```

Sources:
- [trax/layers/research/efficient_attention.py:15-35]()
- [trax/models/reformer/reformer.py:16-22]()

## Core Architecture

The efficient attention mechanisms in Trax are built on a common architectural foundation that allows for memory optimization and efficient computation.

```mermaid
classDiagram
    class EfficientAttentionBase {
        +n_heads
        +n_parallel_heads
        +incremental
        +init_weights_and_state()
        +forward_unbatched()
        +forward_and_or_backward()
    }
    
    EfficientAttentionBase <|-- SelfAttention
    EfficientAttentionBase <|-- LSHSelfAttention
    EfficientAttentionBase <|-- PureLSHSelfAttention
    
    SelfAttention --> "attend()" : uses
    LSHSelfAttention --> "hash_vecs()" : uses
    LSHSelfAttention --> "attend()" : uses
    
    class LSHSelfAttention {
        +n_hashes
        +n_buckets
        +hash_vecs()
    }
```

Sources:
- [trax/layers/research/efficient_attention.py:323-632]()

### EfficientAttentionBase

The `EfficientAttentionBase` class provides a framework for memory-efficient batching for both forward and backward passes. It includes several key parameters for controlling the memory-computation tradeoff:

- `n_heads`: Number of attention heads
- `n_parallel_heads`: Number of attention heads to compute in parallel
- `incremental`: Whether to enable fast inference for self-attention
- `predict_mem_len`: Number of input positions to remember in fast inference cache
- `predict_drop_len`: Number of input elements to drop when the cache fills up

```python
# Configuration parameters for memory-efficiency
n_parallel_heads = None  # Maximum parallelism (uses most memory)
n_parallel_heads = 1     # Processes one head at a time (least memory, slowest)
n_parallel_heads = n     # Balance between memory and speed
```

Sources:
- [trax/layers/research/efficient_attention.py:323-402]()
- [trax/layers/research/efficient_attention.py:633-774]()

## LSH Self-Attention

Locality-Sensitive Hashing (LSH) Self-Attention is a key innovation that reduces the computational complexity of attention from O(n²) to O(n log n) for long sequences.

### How LSH Attention Works

1. Use locality-sensitive hashing to assign similar vectors to the same hash bucket
2. Compute attention only within the same or nearby buckets
3. Compute multiple hash rounds and combine results for better approximation

```mermaid
flowchart LR
    subgraph "LSH Self-Attention Process"
        A["Query/Key\nVectors"] --> B["Hash into\nBuckets"]
        B --> C["Sort by\nBucket ID"]
        C --> D["Compute Attention\nWithin Buckets"]
        D --> E["Combine Hash\nRounds"]
    end
    
    subgraph "hash_vecs Function"
        F["Input: vectors"] --> G["Apply Random\nRotations"]
        G --> H["Compute\nHashes"]
        H --> I["Return Bucket\nAssignments"]
    end
```

The LSH Self-Attention is implemented through the `LSHSelfAttention` class and makes use of the `hash_vecs` function to assign vectors to buckets:

Sources:
- [trax/layers/research/efficient_attention.py:60-119]()
- [trax/layers/research/efficient_attention_test.py:63-73]()

### Configuration Options

LSH Self-Attention offers several configuration parameters to balance efficiency and accuracy:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `n_hashes` | Number of hash rounds to perform | 2-8 |
| `n_buckets` | Number of hash buckets to use | 32-128 |
| `chunk_len` | Length of chunks to process separately | 64-128 |
| `n_chunks_before` | Number of previous chunks to attend to | 1 |
| `n_chunks_after` | Number of subsequent chunks to attend to | 0 for causal, 1+ for bidirectional |

Sources:
- [trax/models/reformer/reformer.py:47-73]()
- [trax/supervised/configs/reformer_addition.gin:64-72]()

## Memory-Efficient Implementations

One of the key innovations in Trax's efficient attention is the memory optimization techniques that enable training with limited GPU/TPU memory.

### Batching Strategies

The `forward_and_or_backward` method provides three different batching strategies:

1. **Full Parallelism**: Process all examples and heads in parallel (fastest, highest memory usage)
2. **Head-level Batching**: Process a subset of heads in parallel (balanced memory-speed tradeoff)
3. **Example-level Batching**: Process one example at a time (lowest memory usage)

```mermaid
flowchart TD
    A["Input Batch"] --> B{"Choose\nBatching Strategy"}
    B -->|"High Memory\nAvailable"| C["Process All\nHeads & Examples"]
    B -->|"Limited Memory"| D["Process Subset\nof Heads"]
    B -->|"Very Limited\nMemory"| E["Process One\nExample at a Time"]
    C --> F["Combine\nResults"]
    D --> F
    E --> F
    F --> G["Output"]
```

Sources:
- [trax/layers/research/efficient_attention.py:633-774]()

### Efficient Backpropagation

Trax implements efficient backpropagation through a technique called "checkpointing" or "rematerialization," which saves memory by not storing intermediate activations:

```python
# Instead of caching all intermediate values for backprop:
# [Compute all forward activations] -> [Store] -> [Use in backward pass]

# Use rematerialization approach:
# For each chunk:
#   [Compute forward activations] -> [Compute gradients] -> [Discard activations]
```

This approach significantly reduces memory usage during training, especially for long sequences.

Sources:
- [trax/layers/research/efficient_attention.py:673-694]()

## Chunked Attention

Chunked attention processes the sequence in chunks rather than all at once, which both saves memory and enables locality in attention computation.

### Implementation Details

The `attend` function allows for chunking both queries and keys/values:

```python
# Parameters that control chunking
q_chunk_len = None    # No chunking
q_chunk_len = 64      # Chunk queries into segments of 64 tokens
kv_chunk_len = 64     # Chunk keys/values into segments of 64 tokens
n_chunks_before = 1   # Look at 1 chunk before the current one
n_chunks_after = 0    # Don't look at future chunks (causal attention)
```

Chunking is particularly effective when combined with LSH attention, as it allows for processing arbitrarily long sequences with bounded memory usage.

Sources:
- [trax/layers/research/efficient_attention.py:163-269]()

## Integration with Models

### Reformer Architecture

The Reformer model uses efficient attention mechanisms as a key component to enable processing of long sequences.

```mermaid
flowchart TD
    subgraph "Reformer Architecture"
        A["Input Embeddings"] --> B["Positional\nEncoding"]
        B --> C["ReversibleSerial"]
        C --> D["DecoderBlock 1"]
        D --> E["DecoderBlock 2"]
        E --> F["..."]
        F --> G["DecoderBlock N"]
        G --> H["LayerNorm"]
        H --> I["Output Layer"]
        
        subgraph "DecoderBlock"
            J["ReversibleHalfResidual\n(Attention)"] --> K["ReversibleSwap"]
            K --> L["ReversibleHalfResidual\n(FeedForward)"]
            L --> M["ReversibleSwap"]
        end
    end
```

The `ReformerLM` class configures the model with different attention types:

```python
# Use LSH attention
attention_type = tl.LSHSelfAttention

# Use standard causal attention
attention_type = tl.CausalAttention

# Alternate between different attention types per layer
attention_type = [tl.SelfAttention, tl.LSHSelfAttention]
```

Sources:
- [trax/models/reformer/reformer.py:93-208]()
- [trax/models/reformer/reformer_test.py:84-123]()

### Configuration in DecoderBlock

The `DecoderBlock` in Reformer allows for configuring various attention parameters:

```python
DecoderBlock(
    d_model=512,              # Model dimension
    d_ff=2048,                # Feed-forward dimension
    n_heads=8,                # Number of attention heads
    attention_type=tl.LSHSelfAttention,  # Type of attention
    dropout=0.1,              # Dropout rate
    ff_activation=tl.Relu,    # Activation function
    ff_dropout=0.1,           # Feed-forward dropout
    ff_chunk_size=0,          # Chunk size for feed-forward
    ff_use_sru=0,             # Use SRU instead of feed-forward
    ff_sparsity=0,            # Sparsity in feed-forward
    attention_chunk_size=0,   # Chunk size for attention
)
```

Sources:
- [trax/models/reformer/reformer.py:27-92]()

## Sparse Attention Variants

In addition to LSH attention, Trax implements several sparse attention variants designed to reduce computation through different sparsity patterns.

### Locally Connected Dense

The `LocallyConnectedDense` approximates a dense layer by dividing the input into modules and applying a local convolution:

```python
LocallyConnectedDense(
    n_modules,       # Number of modules to split input into
    n_units,         # Number of output units per module
    kernel_size=1    # Size of convolution kernel
)
```

This is used in creating modular attention mechanisms like `ModularCausalAttention`.

Sources:
- [trax/layers/research/sparsity.py:145-180]()
- [trax/layers/research/sparsity.py:183-215]()

### Factored Dense

The `FactoredDense` layer implements a factorized version of the dense layer, using significantly fewer parameters:

```python
FactoredDense(
    n_modules,     # Number of modules for factorization
    d_in,          # Input dimension
    d_out,         # Output dimension
    use_bias=True  # Whether to include bias
)
```

This is leveraged in `MultiplicativeCausalAttention` to create more efficient attention mechanisms.

Sources:
- [trax/layers/research/sparsity.py:464-520]()
- [trax/layers/research/sparsity.py:574-604]()

## Performance and Usage Guidelines

### When to Use Which Mechanism

| Attention Mechanism | Best Use Case | Memory Usage | Speed | Accuracy |
|---------------------|---------------|--------------|-------|----------|
| Standard Attention | Short sequences (<512 tokens) | High | Fast | Exact |
| LSH Self-Attention | Very long sequences (>1024 tokens) | Low | Medium | Approximate |
| Memory-Efficient Attention | Limited hardware resources | Very Low | Slow | Exact |
| Sparse/Modular Attention | Domain-specific patterns | Medium | Fast | Context-dependent |

### Configuration Tips

1. Start with standard attention for short sequences
2. For longer sequences, use `LSHSelfAttention` with appropriate parameters:
   - Increase `n_hashes` for better approximation quality
   - Tune `n_buckets` based on sequence length
3. For very memory-constrained environments:
   - Set `n_parallel_heads=1` to process one head at a time
   - Use `chunking` to process the sequence in parts
4. For faster inference, enable `incremental=True` and set appropriate cache parameters

Sources:
- [trax/layers/research/efficient_attention.py:335-377]()
- [trax/supervised/configs/reformer_addition.gin:64-106]()

## Integration Example

Here's how to configure a Reformer model with LSH Self-Attention:

```python
# Define LSH Self-Attention parameters
lsh_self_attention = functools.partial(
    tl.LSHSelfAttention,
    attention_dropout=0.0,
    chunk_len=64,
    n_buckets=[32, 32],
    n_chunks_after=0,
    n_chunks_before=1,
    n_hashes=2,
    n_parallel_heads=1,
)

# Create a Reformer LM model with LSH attention
model = reformer.ReformerLM(
    vocab_size=vocab_size,
    d_model=512,
    d_ff=2048,
    n_layers=6,
    n_heads=8,
    dropout=0.1,
    max_len=16384,
    attention_type=lsh_self_attention,
)
```

Sources:
- [trax/models/reformer/reformer_test.py:47-104]()

## Conclusion

Efficient attention mechanisms in Trax provide multiple approaches to overcome the memory and computational bottlenecks of standard attention. By using these mechanisms, you can train transformer models on much longer sequences than would otherwise be possible, enabling applications like document-level language modeling and long-context understanding.

The most important efficient attention mechanisms are:
1. LSH Self-Attention for approximating attention with sub-quadratic complexity
2. Memory-efficient implementation techniques for reduced memory usage
3. Chunked attention for processing long sequences in parts
4. Sparse attention variants for domain-specific attention patterns

Choose the appropriate mechanism based on your sequence length, available hardware resources, and accuracy requirements.

---

# Page: Internals and Extensions

# Internals and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.travis.yml](.travis.yml)
- [oss_scripts/oss_pip_install.sh](oss_scripts/oss_pip_install.sh)
- [oss_scripts/oss_tests.sh](oss_scripts/oss_tests.sh)
- [trax/tf_numpy/examples/mnist/model.py](trax/tf_numpy/examples/mnist/model.py)
- [trax/tf_numpy/extensions/extensions.py](trax/tf_numpy/extensions/extensions.py)
- [trax/tf_numpy/extensions/extensions_test.py](trax/tf_numpy/extensions/extensions_test.py)
- [trax/tf_numpy/jax_tests/config.py](trax/tf_numpy/jax_tests/config.py)
- [trax/tf_numpy/jax_tests/lax_numpy_indexing_test.py](trax/tf_numpy/jax_tests/lax_numpy_indexing_test.py)
- [trax/tf_numpy/jax_tests/lax_numpy_test.py](trax/tf_numpy/jax_tests/lax_numpy_test.py)
- [trax/tf_numpy/jax_tests/test_util.py](trax/tf_numpy/jax_tests/test_util.py)
- [trax/tf_numpy/jax_tests/vmap_test.py](trax/tf_numpy/jax_tests/vmap_test.py)
- [trax/tf_numpy/numpy/__init__.py](trax/tf_numpy/numpy/__init__.py)
- [trax/tf_numpy/numpy_impl/tests/array_ops_test.py](trax/tf_numpy/numpy_impl/tests/array_ops_test.py)
- [trax/trax2keras_test.py](trax/trax2keras_test.py)

</details>



This page documents the internal systems and extension mechanisms in Trax, focusing on the TensorFlow-NumPy integration (tf_numpy) and the functional programming extensions like `jit` and `grad`. For information about the core architecture and training system, see [Core Architecture](#2), and for information about the layers system, see [Layer System](#2.1).

## TensorFlow-NumPy Integration Overview

The `tf_numpy` module in Trax provides a NumPy-like API implemented using TensorFlow, allowing Trax to leverage TensorFlow's execution engine while offering a familiar NumPy-like interface. This is a critical bridging component that enables Trax to have a backend-agnostic mathematics library.

### TensorFlow-NumPy Architecture

```mermaid
graph TD
    subgraph "tf_numpy Module Structure"
        TFNumPy["trax.tf_numpy"] --> NumPy["trax.tf_numpy.numpy"]
        TFNumPy --> Extensions["trax.tf_numpy.extensions"]
        TFNumPy --> JAXTests["trax.tf_numpy.jax_tests"]
        
        NumPy --> TFNumPyNative["tensorflow.experimental.numpy"]
        NumPy --> NumPyImpl["trax.tf_numpy.numpy_impl"]
        
        NumPyImpl --> ArrayOps["array_ops.py"]
        NumPyImpl --> MathOps["math_ops.py"]
        NumPyImpl --> Arrays["arrays.py"]
        NumPyImpl --> DTypes["dtypes.py"]
        
        Extensions --> ExtensionsMod["extensions.py"]
        ExtensionsMod --> JIT["jit()"]
        ExtensionsMod --> GRAD["grad()"]
        ExtensionsMod --> VJP["vjp()"]
        ExtensionsMod --> CustomGrad["custom_grad()"]
        
        JAXTests --> LaxTests["lax_numpy_test.py"]
        JAXTests --> IndexingTests["lax_numpy_indexing_test.py"]
        JAXTests --> VMapTest["vmap_test.py"]
    end
    
    TF["tensorflow.compat.v2"] --> TFNumPy
    Trax["trax.fastmath"] --> TFNumPy
```

Sources: [trax/tf_numpy/numpy/__init__.py](), [trax/tf_numpy/extensions/extensions.py](), [trax/tf_numpy/jax_tests/lax_numpy_test.py](), [trax/tf_numpy/jax_tests/test_util.py]()

The `tf_numpy` module has three main components:

1. **NumPy API Implementation**: A compatibility layer that prioritizes using TensorFlow's official NumPy-compatible APIs (`tensorflow.experimental.numpy`), but falls back to a custom implementation in `trax.tf_numpy.numpy_impl` if needed.

2. **Extensions**: JAX-like functional programming primitives (`jit`, `grad`, `vjp`, etc.) implemented on top of TensorFlow.

3. **JAX Tests**: Test suites borrowed from JAX to ensure API compatibility, allowing code written for JAX to work with minimal modifications.

## Functional Extensions

The `extensions` module provides JAX-like functional programming primitives that transform Python functions. These are key to Trax's ability to optimize computational graphs and perform automatic differentiation.

### Function Transformation Workflow

```mermaid
graph TD
    subgraph "Function Transformation Flow"
        F["Python Function f"] --> JIT["jit(f)"]
        F --> GRAD["grad(f)"]
        F --> VJP["vjp(f)"]
        
        JIT --> TFFunction["tf.function Decorated f"]
        GRAD --> GradTape["tf.GradientTape Wrapped f"]
        VJP --> VJPFunction["Vector-Jacobian Product f"]
        
        TFFunction --> XLA["XLA Compilation (optional)"]
        GradTape --> BackProp["Automatic Differentiation"]
        VJPFunction --> Gradients["Custom Gradients"]
    end
    
    Inputs["Input Arrays/Tensors"] --> F
    XLA --> OptimizedExecution["Optimized Execution"]
    BackProp --> ComputedGradients["Computed Gradients"]
    Gradients --> CustomDerivatives["Custom Derivatives"]
```

Sources: [trax/tf_numpy/extensions/extensions.py:283-384](), [trax/tf_numpy/extensions/extensions.py:217-261](), [trax/tf_numpy/extensions/extensions.py:175-213]()

### Key Extension Functions

#### JIT (Just-In-Time) Compilation

The `jit` function compiles Python functions for more efficient execution, similar to JAX's `jit`. It's implemented in [trax/tf_numpy/extensions/extensions.py:283-384]() and uses TensorFlow's `tf.function` decorator with several additional features:

- Handles conversion between TensorFlow tensors and Trax's NumPy arrays
- Supports marking arguments as static (not traced)
- Provides optional XLA compilation with `xla_forced_compile=True` 
- Supports custom input signatures

```python
def jit(f, static_argnums=(), xla_forced_compile=False, input_signature=None,
        autograph=False, experimental_compile=False):
  """Returns a function that runs a trace-compiled version of `f`."""
  @tf.function(input_signature=input_signature, autograph=autograph,
               experimental_compile=experimental_compile)
  def _tf_f(*args, **kwargs):
    # Convert TF tensors to tf_numpy arrays
    np_args = _tf_to_np(args)
    kwargs = {k: _tf_to_np(v) for k, v in kwargs.items()}
    
    # Handle optional XLA compilation
    if xla_forced_compile:
      # Force XLA compilation
      np_out = tf.xla.experimental.compile(lambda: f_(*np_args, **kwargs))
    else:
      # Regular execution
      np_out = f(*np_args, **kwargs)
    return np_out
  
  # Function to be returned
  def _f(*args, **kwargs):
    # Handle static arguments
    args = [_canonicalize_jit_arguments(arg) if i not in static_argnums else arg
            for i, arg in enumerate(args)]
    kwargs = {k: _canonicalize_jit_arguments(v) for k, v in kwargs.items()}
    tf_out = _tf_f(*args, **kwargs)
    return _tf_to_np(tf_out)
  
  _f.tf_function = _tf_f
  return _f
```

#### Gradient Computation (grad)

The `grad` function computes derivatives of Python functions, similar to JAX's `grad`. It's implemented in [trax/tf_numpy/extensions/extensions.py:217-261]() using TensorFlow's `GradientTape` API:

```python
def grad(f, has_aux=False):
  """Returns a function that computes gradient of f.
  
  Args:
    f: a function of type (params, *args) -> scalar
    has_aux: whether f returns additional auxiliary data
  
  Returns:
    A gradient function of type (params, *args) -> gradients
  """
  def _f(params, *args):
    with tf.GradientTape() as g:
      g.watch(tf.nest.flatten(params))
      outputs = f(params, *args)
      if has_aux:
        np_loss, aux = outputs
      else:
        np_loss = outputs
      
      # Check that result is a scalar
      if not isinstance(np_loss, tf_np.ndarray):
        raise ValueError("The result of the function to take gradient must be an ndarray.")
      if not np_loss.shape.is_compatible_with([]):
        raise ValueError("The result of the function to take gradient must be a scalar.")
      
      # Compute gradients
      tf_grads = g.gradient(np_loss, params)
      
      if has_aux:
        res = (tf_grads, aux)
      else:
        res = tf_grads
      return _tf_to_np(res)
  
  return _f
```

#### Vector-Jacobian Products (vjp)

The `vjp` function returns both the result of a function and a function to compute vector-Jacobian products. It's implemented in [trax/tf_numpy/extensions/extensions.py:175-213]() and is useful for reverse-mode differentiation:

```python
def vjp(f, *primals, has_aux=False):
  """Returns the result and the VJP function of `f`.
  
  Args:
    f: function to compute VJP for
    *primals: the inputs to f
    has_aux: whether f returns auxiliary outputs
    
  Returns:
    A pair (y, vjpfun) or tuple (y, vjpfun, aux) if has_aux is True
  """
  with tf.GradientTape(persistent=True) as tape:
    tape.watch(tf.nest.flatten(primals))
    outputs = f(*primals)
    if has_aux:
      np_out, aux = outputs
    else:
      np_out = outputs

    def _vjp(dy):
      tf_dx = tape.gradient(np_out, primals, output_gradients=dy)
      return _tf_to_np(tf_dx)

  if has_aux:
    ret = (np_out, _vjp, aux)
  else:
    ret = (np_out, _vjp)
  return ret
```

#### Custom Gradients

The `custom_grad` function allows defining functions with custom gradients, implemented in [trax/tf_numpy/extensions/extensions.py:130-172](). This is useful for implementing numerically stable operations or operations with specialized gradients:

```python
def custom_grad(f_vjp, f_original=None):
  """Decorator to define a function with a custom gradient.
  
  Args:
    f_vjp: function that computes both the output and the VJP function
    f_original: not used, for compatibility with JAX
    
  Returns:
    A function with custom gradient
  """
  @tf.custom_gradient
  def tf_f(*tf_args, **tf_kwargs):
    np_args = _tf_to_np(tf_args)
    np_kwargs = _tf_to_np(tf_kwargs)
    np_y, np_vjp = f_vjp(*np_args, **np_kwargs)
    tf_y = np_y

    def tf_vjp(*flat_tf_dy):
      tf_dy = tf.nest.pack_sequence_as(tf_y, flat_tf_dy)
      np_dy = _tf_to_np(tf_dy)
      np_dx = np_vjp(np_dy)
      return tf.nest.flatten(np_dx)

    return tf_y, tf_vjp

  def np_f(*args, **kwargs):
    return _tf_to_np(tf_f(*args), **kwargs)

  return np_f
```

### Array Manipulation Extensions

The `extensions` module also provides several array manipulation functions that mirror JAX's functionality:

- `index_update`, `index_add`, `index_min`, `index_max`: Pure array indexing operations that return new arrays with specific indices updated.
- `logsumexp`: Numerically stable computation of log(sum(exp(x)))
- `expit`: Computes 1 / (1 + exp(-x))
- `erf`: Computes the Gauss error function

Sources: [trax/tf_numpy/extensions/extensions.py:487-613]()

## Integration with Trax

The TensorFlow-NumPy integration allows Trax to support interoperability with the broader TensorFlow ecosystem while maintaining a functional programming style similar to JAX.

### Backend Integration Architecture

```mermaid
graph TD
    subgraph "Trax Backend System"
        FastMath["trax.fastmath"] --> BackendSwitch["Backend Selection"]
        BackendSwitch --> TFBackend["tensorflow-numpy Backend"]
        BackendSwitch --> JAXBackend["jax Backend"]
        
        TFBackend --> TF_numpy["trax.tf_numpy"]
        JAXBackend --> JAX["jax Module"]
        
        FastMath --> NumPyAPI["NumPy-like API"]
        TF_numpy --> TensorFlow["tensorflow.compat.v2"]
        JAX --> XLA["XLA Compiler"]
        
        Layers["trax.layers"] --> FastMath
        Models["trax.models"] --> Layers
        Training["trax.supervised"] --> Models
    end
    
    Models --> Trax2Keras["trax.trax2keras"]
    Trax2Keras --> KerasModels["tf.keras.Model"]
```

Sources: [trax/trax2keras_test.py:36-192]()

### Trax to Keras Conversion

The `trax2keras` module allows converting Trax models to Keras models through the `AsKeras` wrapper class tested in [trax/trax2keras_test.py:36-192](). This enables interoperability with TensorFlow's ecosystem, including:

- Using Trax models in TensorFlow-specific workflows
- Exporting models with the SavedModel format
- Deploying models with TensorFlow Serving
- Using TensorFlow-specific tools and visualizations

The `AsKeras` wrapper handles:
- Converting between Trax and TensorFlow data formats
- Managing weights and state consistently
- Handling random number generation
- Supporting TensorFlow's automatic differentiation

## Testing and Compatibility

The `tf_numpy` module includes extensive testing to ensure compatibility with both NumPy and JAX APIs.

### JAX Compatibility Tests

The `jax_tests` directory contains tests that verify that the TensorFlow-NumPy implementation matches JAX's behavior:

- **Basic NumPy Tests**: Tests for NumPy operations in [trax/tf_numpy/jax_tests/lax_numpy_test.py:477-768]()
- **Indexing Tests**: Tests for advanced indexing operations in [trax/tf_numpy/jax_tests/lax_numpy_indexing_test.py:77-641]()
- **Vectorized Mapping Tests**: Tests for `vmap`-like functionality in [trax/tf_numpy/jax_tests/vmap_test.py:28-167]()

These tests ensure that code written for JAX can be easily ported to Trax with minimal changes, making it possible to leverage both ecosystems.

### Extension Tests

The extensions are tested in [trax/tf_numpy/extensions/extensions_test.py:93-748](), which verifies that:

- JIT compilation works correctly and avoids unnecessary retracing
- Gradient computation is accurate compared to TensorFlow's built-in gradients
- Custom gradients work as expected
- Array operations produce the expected results

## Example Applications

### MNIST Example

A simple example of using the TensorFlow-NumPy integration is provided in [trax/tf_numpy/examples/mnist/model.py:25-132](), which demonstrates:

```python
class Model(object):
  """A simple neural network with dense layers and sigmoid non-linearity."""

  def __init__(self, hidden_layers, input_size=784, num_classes=10):
    # Initialize weights with NumPy-style API
    self.weights = []
    self.biases = []
    for i in range(len(hidden_layers) - 1):
      self.weights.append(
          np.array(
              np.random.randn(hidden_layers[i + 1], hidden_layers[i]),
              copy=False,
              dtype=float32))
      self.biases.append(
          np.array(
              np.random.randn(hidden_layers[i + 1]), copy=False, dtype=float32))

  def train(self, x, y, learning_rate=0.01):
    """Runs a single training pass."""
    x = np.array(x, copy=False)
    y = np.array(y, copy=False)

    # Use TensorFlow's GradientTape API with NumPy-like arrays
    wb_tensors = self.weights + self.biases
    with tf.GradientTape() as g:
      g.watch(wb_tensors)
      loss = mean_squared_error(self.forward(x), y)
    gradients = g.gradient(loss, wb_tensors)
    gradients = [np.asarray(grad) for grad in gradients]

    # Update weights and biases with gradients
    for v, dv in zip(self.weights + self.biases, gradients):
      new_weights_and_biases.append(v - learning_rate * dv)
```

This example showcases how to combine TensorFlow's automatic differentiation with NumPy-like syntax, which is the core value proposition of the TensorFlow-NumPy integration.

## Configuration and Infrastructure

### CI/CD and Testing Infrastructure

The TensorFlow-NumPy integration is tested in Trax's CI/CD pipeline:

- **Travis CI**: Runs tests for the library components in [.travis.yml:1-19]()
- **GitHub Actions**: Runs tests across different Python and TensorFlow versions in [.github/workflows/build.yaml:15-91]()

The tests can be run separately as specified in [oss_scripts/oss_tests.sh:1-143](), with dependencies managed by [oss_scripts/oss_pip_install.sh:1-51]().

Test coverage is tracked with configuration in [.coveragerc:1-17](), ensuring high-quality code.

## Summary

The Trax Internals and Extensions system, particularly the TensorFlow-NumPy integration, provides a powerful foundation for the library:

1. It enables a familiar NumPy-like API that works with TensorFlow's execution engine
2. It provides JAX-like functional programming primitives for optimization and differentiation  
3. It ensures compatibility with both NumPy and JAX codebases
4. It allows interoperability with the broader TensorFlow ecosystem

This system makes Trax flexible, efficient, and easy to use for machine learning research and development.

Sources: [trax/tf_numpy/extensions/extensions.py](), [trax/tf_numpy/numpy/__init__.py](), [trax/tf_numpy/jax_tests/lax_numpy_test.py](), [trax/trax2keras_test.py]()

---

# Page: TensorFlow-NumPy Integration

# TensorFlow-NumPy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/tf_numpy/examples/mnist/model.py](trax/tf_numpy/examples/mnist/model.py)
- [trax/tf_numpy/extensions/extensions.py](trax/tf_numpy/extensions/extensions.py)
- [trax/tf_numpy/extensions/extensions_test.py](trax/tf_numpy/extensions/extensions_test.py)
- [trax/tf_numpy/jax_tests/config.py](trax/tf_numpy/jax_tests/config.py)
- [trax/tf_numpy/jax_tests/lax_numpy_indexing_test.py](trax/tf_numpy/jax_tests/lax_numpy_indexing_test.py)
- [trax/tf_numpy/jax_tests/lax_numpy_test.py](trax/tf_numpy/jax_tests/lax_numpy_test.py)
- [trax/tf_numpy/jax_tests/test_util.py](trax/tf_numpy/jax_tests/test_util.py)
- [trax/tf_numpy/jax_tests/vmap_test.py](trax/tf_numpy/jax_tests/vmap_test.py)
- [trax/tf_numpy/numpy/__init__.py](trax/tf_numpy/numpy/__init__.py)
- [trax/tf_numpy/numpy_impl/tests/array_ops_test.py](trax/tf_numpy/numpy_impl/tests/array_ops_test.py)
- [trax/trax2keras_test.py](trax/trax2keras_test.py)

</details>



This document describes the TensorFlow-NumPy integration in Trax, which provides a NumPy-compatible API built on top of TensorFlow. This integration allows users to write code using familiar NumPy syntax while leveraging TensorFlow's performance optimizations and hardware acceleration capabilities.

## Overview

The TensorFlow-NumPy integration creates a bridge between NumPy's user-friendly API and TensorFlow's powerful backend. This enables researchers and developers to:

1. Write NumPy-style code that runs on TensorFlow
2. Utilize automatic differentiation and JIT compilation
3. Seamlessly integrate with other TensorFlow components
4. Run models on accelerated hardware (GPUs, TPUs) without code changes

```mermaid
graph TD
    subgraph "User Code"
        A["NumPy-Style Code"]
    end

    subgraph "Trax TF-NumPy Integration"
        B["NumPy API Layer"]
        C["Extensions Module"]
        D["TensorFlow Adapter"]
    end

    subgraph "Backend"
        E["TensorFlow Runtime"]
        F["Hardware Acceleration<br/>(CPU/GPU/TPU)"]
    end

    A --> B
    B --> C
    B --> D
    C --> D
    D --> E
    E --> F

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [trax/tf_numpy/numpy/__init__.py:1-69](), [trax/tf_numpy/extensions/extensions.py:16-68]()

## Core Components

The TF-NumPy integration consists of three main components:

### 1. NumPy API Layer

This layer provides NumPy-compatible functionality including array creation, manipulation, and mathematical operations. It tries to import from `tensorflow.experimental.numpy` if available (in newer TF versions), otherwise falls back to custom implementations.

### 2. Extensions Module

The extensions module provides additional functionality beyond basic NumPy operations, specifically targeted at machine learning use cases, including:
- JIT compilation
- Automatic differentiation
- Shape evaluation
- Vectorized operations

### 3. TensorFlow Adapter

This component handles the conversion between NumPy-style operations and TensorFlow execution, managing tensor creation, shape handling, and data type conversions.

```mermaid
flowchart TD
    subgraph "TF-NumPy Integration Architecture"
        direction TB
        
        subgraph "NumPy API Layer"
            numpy_arrays["Arrays Module"]
            numpy_math["Math Operations"]
            numpy_array_ops["Array Operations"]
        end

        subgraph "Extensions Module"
            ext_jit["JIT Compilation"]
            ext_grad["Gradient Calculation"]
            ext_eval["Shape Evaluation"]
            ext_vmap["Vectorized Mapping"]
        end

        subgraph "TensorFlow Adapter"
            tf_convert["Tensor Conversion"]
            tf_dtype["Data Type Handling"]
            tf_exec["Execution Management"]
        end

        numpy_arrays --> tf_convert
        numpy_math --> tf_exec
        numpy_array_ops --> tf_exec
        
        ext_jit --> tf_exec
        ext_grad --> tf_exec
        ext_eval --> tf_dtype
        ext_vmap --> tf_exec
        
        tf_convert --> tf_exec
        tf_dtype --> tf_convert
    end
```

Sources: [trax/tf_numpy/numpy/__init__.py:16-68](), [trax/tf_numpy/extensions/extensions.py:16-175]()

## NumPy API Compatibility

The TF-NumPy integration supports most of the commonly used NumPy functions and operations, making it easy to port existing NumPy code. The implementation prioritizes compatibility with NumPy's API while leveraging TensorFlow's performance benefits.

### Supported Operations

The integration supports a wide range of NumPy operations, including:

- Array creation (zeros, ones, empty, eye, identity)
- Array manipulation (reshape, transpose)
- Mathematical operations (add, subtract, multiply, divide)
- Trigonometric functions (sin, cos, tan)
- Linear algebra operations (dot, matmul)
- Statistical functions (mean, sum, min, max)

Sources: [trax/tf_numpy/jax_tests/lax_numpy_test.py:101-166](), [trax/tf_numpy/jax_tests/lax_numpy_test.py:182-272](), [trax/tf_numpy/numpy_impl/tests/array_ops_test.py:28-196]()

## Extensions

The extensions module enhances the basic NumPy functionality with features particularly useful for machine learning workflows.

### JIT Compilation

The `jit` function provides Just-In-Time compilation for NumPy-style functions, significantly improving performance for repeated operations:

```python
@jit
def function(x):
    return np.dot(x, x.T)
```

JIT compilation works by tracing the function execution once and then compiling the resulting computational graph for faster subsequent executions.

Sources: [trax/tf_numpy/extensions/extensions.py:283-384]()

### Automatic Differentiation

The extensions module provides gradient calculation functions:

1. `grad` - Computes the gradient of a function with respect to its parameters
2. `vjp` - Computes vector-Jacobian products
3. `custom_grad` - Allows definition of functions with custom gradient rules

Example:
```python
def loss_fn(params, inputs, targets):
    predicted = params[0] * inputs + params[1]
    loss = np.mean((predicted - targets)**2)
    return loss

grad_fn = extensions.grad(loss_fn)
gradients = grad_fn(params, inputs, targets)
```

Sources: [trax/tf_numpy/extensions/extensions.py:130-259](), [trax/tf_numpy/extensions/extensions_test.py:111-169]()

### Shape Evaluation

The `eval_on_shapes` function allows evaluating a function given only input shapes and dtypes, which is useful for checking that a model has the expected output shape before running actual computations:

```python
shape_evaluated = eval_on_shapes(function, static_argnums=(0,))
expected_output_shape = shape_evaluated(input_shapes)
```

Sources: [trax/tf_numpy/extensions/extensions.py:387-484](), [trax/tf_numpy/extensions/extensions_test.py:302-375]()

### Vectorized Operations

The `vmap` function provides automatic vectorization of functions along a specified axis, similar to JAX's vmap:

```python
def f(x):
    return np.sin(x)
    
vectorized_f = extensions.vmap(f, in_axes=0, out_axes=0)
result = vectorized_f(np.array([1.0, 2.0, 3.0]))
```

Sources: [trax/tf_numpy/jax_tests/vmap_test.py:28-162]()

## Data Flow and Type Conversion

The TF-NumPy integration handles data conversions between NumPy arrays, TensorFlow tensors, and Python native types.

```mermaid
flowchart LR
    subgraph "Data Flow in TF-NumPy"
        A["Python Native Types"]
        B["NumPy Arrays"]
        C["TF-NumPy Arrays"]
        D["TensorFlow Tensors"]
        
        A -->|"asarray()"| C
        B -->|"asarray()"| C
        C -->|"internal conversion"| D
        D -->|"ndarray wrapping"| C
        C -->|"to_numpy()"| B
    end
```

### Type Conversion Functions

Several key functions handle the conversion between different types:

- `to_tensors` - Converts TF-NumPy arrays to TensorFlow tensors
- `to_arrays` - Converts TensorFlow tensors to TF-NumPy arrays
- `canonicalize_jit_arguments` - Converts various input types to appropriate tensor types for JIT compilation

Type promotion rules in TF-NumPy are designed to match NumPy's behavior while being compatible with TensorFlow's type system.

Sources: [trax/tf_numpy/extensions/extensions.py:56-105](), [trax/trax2keras_test.py:156-158]()

## Usage Examples

### Basic Usage

```python
import trax.tf_numpy.numpy as np
import trax.tf_numpy.extensions as npe

# Create arrays
x = np.array([1, 2, 3, 4])
y = np.ones((4, 4))

# Basic operations
z = np.dot(x, y)

# Using JIT for faster execution
@npe.jit
def fast_function(a, b):
    return np.dot(a, np.transpose(b))

result = fast_function(x, y)
```

### Machine Learning Model Example

TF-NumPy can be used to build and train neural networks:

```python
import trax.tf_numpy.numpy as np
import trax.tf_numpy.extensions as npe
import tensorflow as tf

class SimpleNN:
    def __init__(self, input_size, hidden_size, output_size):
        self.w1 = np.random.randn(input_size, hidden_size)
        self.b1 = np.random.randn(hidden_size)
        self.w2 = np.random.randn(hidden_size, output_size)
        self.b2 = np.random.randn(output_size)
    
    def forward(self, x):
        h = np.dot(x, self.w1) + self.b1
        h = 1.0 / (1.0 + np.exp(-h))  # sigmoid
        y = np.dot(h, self.w2) + self.b2
        return y
        
    def loss(self, x, y_true):
        y_pred = self.forward(x)
        return np.mean((y_pred - y_true) ** 2)
    
    @npe.jit
    def train_step(self, x, y_true, learning_rate=0.01):
        with tf.GradientTape() as tape:
            loss = self.loss(x, y_true)
        grads = tape.gradient(loss, [self.w1, self.b1, self.w2, self.b2])
        
        self.w1 -= learning_rate * grads[0]
        self.b1 -= learning_rate * grads[1]
        self.w2 -= learning_rate * grads[2]
        self.b2 -= learning_rate * grads[3]
        
        return loss
```

Sources: [trax/tf_numpy/examples/mnist/model.py:25-132](), [trax/tf_numpy/extensions/extensions_test.py:266-377]()

## Integration with TensorFlow Ecosystem

The TF-NumPy integration seamlessly works with other TensorFlow components:

```mermaid
flowchart TB
    subgraph "TF-NumPy in TensorFlow Ecosystem"
        A["TF-NumPy Code"]
        B["TensorFlow Graph"]
        C["TensorFlow Saved Model"]
        D["Keras Layers"]
        E["TensorBoard"]
        F["TensorFlow Serving"]
        
        A -->|"Automatic Conversion"| B
        B -->|"Export"| C
        B -->|"Integration"| D
        B -->|"Logging"| E
        C -->|"Deployment"| F
    end
```

### Keras Integration

TF-NumPy can be used with Keras through the `trax2keras` module, which allows converting Trax models (using TF-NumPy) to Keras models:

```python
trax_layer = make_trax_layer()
keras_layer = trax2keras.AsKeras(trax_layer)
```

Sources: [trax/trax2keras_test.py:138-187]()

## Implementation Details

### Function Decoration and Tracing

The JIT compilation and automatic differentiation features work by capturing and transforming the computational graph of functions:

```mermaid
flowchart TD
    subgraph "JIT and Gradient Computation"
        A["User Function"]
        B["Function Decoration<br/>(jit, grad)"]
        C["First Execution<br/>(Function Tracing)"]
        D["TensorFlow Graph<br/>Generation"]
        E["Graph Optimization"]
        F["Fast Execution/<br/>Gradient Calculation"]
        
        A -->|"Apply Decorator"| B
        B -->|"Call Function"| C
        C -->|"Capture Operations"| D
        D -->|"TF Optimizations"| E
        E -->|"Execute"| F
        F -->|"Subsequent Calls"| E
    end
```

The JIT compilation process involves several steps:
1. Decorating a function with `@jit`
2. When the function is first called, it traces through the execution
3. The trace is converted to a TensorFlow graph
4. The graph is optimized and compiled
5. Subsequent calls use the compiled graph for faster execution

Sources: [trax/tf_numpy/extensions/extensions.py:283-384](), [trax/tf_numpy/extensions/extensions_test.py:266-302]()

## Testing and Compatibility

The TF-NumPy integration includes extensive tests to ensure compatibility with NumPy's behavior. These tests verify:

1. Correctness of basic operations compared to NumPy
2. Proper handling of edge cases and special values
3. Gradient correctness for automatic differentiation
4. Correct behavior of JIT compilation

Sources: [trax/tf_numpy/jax_tests/lax_numpy_test.py:476-767](), [trax/tf_numpy/jax_tests/test_util.py:142-260]()

## Limitations and Considerations

While the TF-NumPy integration aims to provide a NumPy-compatible API, there are some differences and limitations to be aware of:

1. Not all NumPy functions are implemented
2. Some operations may have slightly different behavior due to TensorFlow's execution model
3. Performance characteristics differ from NumPy (faster for large operations on accelerators, potentially slower for small operations due to TensorFlow overhead)
4. Type promotion rules may differ slightly between NumPy and TensorFlow

Sources: [trax/tf_numpy/numpy/__init__.py:22-68](), [trax/tf_numpy/extensions/extensions.py:43-105]()

## Conclusion

The TensorFlow-NumPy integration in Trax provides a powerful bridge between NumPy's familiar API and TensorFlow's performance capabilities. It enables researchers and developers to write NumPy-style code that can run efficiently on accelerated hardware, while adding machine learning-specific extensions like automatic differentiation and JIT compilation.

This integration is particularly valuable for machine learning workflows, where the combination of NumPy's simplicity and TensorFlow's performance optimizations can significantly improve productivity and iteration speed.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oss_scripts/oss_release.sh](oss_scripts/oss_release.sh)
- [setup.py](setup.py)
- [trax/data/testdata/bert_uncased_vocab.txt](trax/data/testdata/bert_uncased_vocab.txt)
- [trax/data/text_encoder.py](trax/data/text_encoder.py)
- [trax/layers/research/rel_attention.py](trax/layers/research/rel_attention.py)
- [trax/layers/research/rel_attention_test.py](trax/layers/research/rel_attention_test.py)
- [trax/layers/research/resampling.py](trax/layers/research/resampling.py)
- [trax/models/__init__.py](trax/models/__init__.py)
- [trax/supervised/configs/c4.gin](trax/supervised/configs/c4.gin)
- [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin](trax/supervised/configs/c4_pretrain_16gb_adafactor.gin)
- [trax/supervised/configs/sparse_c4_pretrain_16gb_adafactor.gin](trax/supervised/configs/sparse_c4_pretrain_16gb_adafactor.gin)
- [trax/supervised/configs/sparse_lm1b_pretrain_16gb.gin](trax/supervised/configs/sparse_lm1b_pretrain_16gb.gin)
- [trax/supervised/lr_schedules.py](trax/supervised/lr_schedules.py)
- [trax/supervised/pretrain_finetune.py](trax/supervised/pretrain_finetune.py)

</details>



The Configuration System in Trax provides a flexible mechanism for configuring models, training loops, optimizers, and data processing pipelines without modifying code. It leverages the Gin dependency injection framework, allowing researchers and engineers to experiment with different architectures and hyperparameters through configuration files rather than code changes.

For information about specific model architectures that can be configured, see [Models](#3).

## Configuration System Overview

Trax uses the Gin configuration framework as a dependency to manage configuration settings for all components of the library.

```mermaid
graph TD
    A["Gin Configuration Files"] --> B["Gin Config System"]
    B --> C["Parameter Binding"]
    C --> D["Configured Components"]
    
    D --> E["Models"]
    D --> F["Training Loop"]
    D --> G["Optimizers"] 
    D --> H["Data Pipeline"]
    
    E --> I["Architecture Parameters"]
    F --> J["Training Parameters"]
    G --> K["Optimization Parameters"]
    H --> L["Data Processing Parameters"]
```

Sources: [setup.py:37-41](), [trax/models/__init__.py:37-40]()

## Configuration Files

Configuration files in Trax are stored as `.gin` files, primarily in the `trax/supervised/configs/` directory. These files define parameter settings for different components of the system.

### Structure of Configuration Files

A typical Gin configuration file includes:

1. **Global variables**: Defined at the top level for reuse throughout the file
2. **Component configurations**: Sections that specify parameters for specific components

```mermaid
graph TD
    A["Gin Configuration File"] --> B["Global Variables"]
    A --> C["Model Configuration"]
    A --> D["Optimizer Configuration"]
    A --> E["Training Configuration"]
    A --> F["Data Configuration"]
    
    B --> B1["d_model = 1024"]
    B --> B2["n_heads = 16"]
    
    C --> C1["Transformer.d_model = %d_model"]
    C --> C2["Transformer.n_heads = %n_heads"]
    
    D --> D1["Adafactor.weight_decay_rate = 1e-5"]
    
    E --> E1["train.steps = 524288"]
    
    F --> F1["data_streams.dataset_name = 'c4/en:2.3.0'"]
```

Sources: [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin:22-27](), [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin:62-71]()

## Making Components Configurable

Trax uses two primary methods to make components configurable with Gin:

### 1. Direct Gin Configuration

Components can be made directly configurable using the `@gin.configurable` decorator:

```python
@gin.configurable
def multifactor(factors='constant * linear_warmup * rsqrt_decay',
                constant=0.1,
                warmup_steps=400,
                decay_factor=0.5):
    # Function implementation
```

Sources: [trax/supervised/lr_schedules.py:56-66]()

### 2. Model Configuration

Trax has a specialized helper function in `models/__init__.py` that makes model classes configurable:

```python
def model_configure(*args, **kwargs):
  kwargs['module'] = 'trax.models'
  return gin.external_configurable(*args, **kwargs)

# Models are configured using this helper
Transformer = model_configure(transformer.Transformer)
ReformerLM = model_configure(reformer.ReformerLM)
```

Sources: [trax/models/__init__.py:37-40](), [trax/models/__init__.py:43-92]()

## Configuration Components

The table below shows the primary components that can be configured in Trax:

| Component | Description | Example Parameters |
|-----------|-------------|-------------------|
| Models | Neural network architectures | `d_model`, `n_heads`, `n_layers` |
| Optimizers | Optimization algorithms | `weight_decay_rate`, `beta1`, `decay_rate` |
| Training | Training process settings | `steps`, `eval_frequency`, `checkpoint_highest` |
| Data | Data pipeline configuration | `batch_size`, `max_length`, `dataset_name` |

Sources: [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin:62-71](), [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin:40-49]()

## Example Configurations

### Model Configuration Example

```
# Parameters for Transformer:
# ==============================================================================
Transformer.d_model = %d_model
Transformer.d_ff = %d_ff
Transformer.dropout = %dropout
Transformer.max_len = %max_length
Transformer.mode = 'train'
Transformer.n_heads = %n_heads
Transformer.n_encoder_layers = %n_layers
Transformer.n_decoder_layers = %n_layers
Transformer.input_vocab_size = %vocab_size
```

Sources: [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin:62-71]()

### Optimizer Configuration Example

```
# Parameters for Adafactor:
# ==============================================================================
Adafactor.weight_decay_rate = 1e-5
Adafactor.weight_decay_n_steps = 100000
Adafactor.beta1 = 0.0
Adafactor.decay_rate = 0.8
Adafactor.clipping_threshold = 1.0
Adafactor.epsilon1 = 1e-16
Adafactor.epsilon2 = 0.001
Adafactor.factored = True
Adafactor.multiply_by_parameter_scale = True
```

Sources: [trax/supervised/configs/sparse_c4_pretrain_16gb_adafactor.gin:54-64]()

### Training Configuration Example

```
# Parameters for train:
# ==============================================================================
train.eval_frequency = 1000
train.eval_steps = 10
train.model = @trax.models.Transformer
train.steps = 524288
train.optimizer = @trax.optimizers.Adafactor
train.checkpoint_highest = 'accuracy'
train.checkpoint_lowest = 'loss'
```

Sources: [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin:51-59]()

## Configuration System Integration

The following diagram illustrates how the configuration system integrates with Trax components:

```mermaid
graph TD
    A["Gin Configuration Files"] --> B["model_configure()"]
    A --> C["@gin.configurable"]
    
    B --> D["Model Classes"]
    C --> E["Functions/Other Classes"]
    
    D --> F["Transformer"]
    D --> G["ReformerLM"]
    D --> H["BERT"]
    D --> I["MLP"]
    
    E --> J["multifactor()"]
    E --> K["Adafactor"]
    E --> L["data_streams"]
    
    M["Training System"] --> N["Loads .gin file"]
    N --> O["Binds Parameters"]
    O --> P["Instantiates Components"]
    P --> Q["Executes Training Loop"]
```

Sources: [trax/models/__init__.py:43-92](), [trax/supervised/lr_schedules.py:56-66]()

## Advanced Configuration Features

### Including Other Configuration Files

Gin allows including other configuration files to promote modularity:

```
include 'c4_trax_data.gin'
```

Sources: [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin:20]()

### Variable References

Global variables can be referenced using the `%` symbol:

```
d_model = 1024
Transformer.d_model = %d_model
```

Sources: [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin:22-27](), [trax/supervised/configs/c4_pretrain_16gb_adafactor.gin:62-71]()

### Configuring Data Pipelines

```
# Parameters for data_streams:
# ==============================================================================
data_streams.data_dir = None
data_streams.dataset_name = 'c4/en:2.3.0'
data_streams.input_name = 'inputs'
data_streams.target_name = 'targets'
data_streams.bare_preprocess_fn = @trax.data.c4_bare_preprocess_fn
```

Sources: [trax/supervised/configs/c4.gin:32-38]()

## Best Practices

1. **Modularity**: Create reusable configuration components
2. **Documentation**: Comment configuration sections clearly
3. **Global Variables**: Define common parameters as global variables for reuse
4. **Include Files**: Use `include` statements to share common configurations
5. **Testing**: Test configurations with small-scale runs before full training

By following these practices, you can effectively use the Trax configuration system to experiment with different model architectures and training approaches without modifying code.

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.travis.yml](.travis.yml)
- [oss_scripts/oss_pip_install.sh](oss_scripts/oss_pip_install.sh)
- [oss_scripts/oss_tests.sh](oss_scripts/oss_tests.sh)
- [trax/tf_numpy/jax_tests/config.py](trax/tf_numpy/jax_tests/config.py)
- [trax/tf_numpy/jax_tests/lax_numpy_test.py](trax/tf_numpy/jax_tests/lax_numpy_test.py)

</details>



This document explains the testing infrastructure and continuous integration/continuous deployment (CI/CD) pipeline used in the Trax library. It covers the organization of tests, test execution processes, CI configuration, and test utilities that ensure code quality and correctness.

## Test Organization

Trax tests are organized into two main categories: "lib" (library) and "research". These are controlled by the `TRAX_TEST` environment variable, which determines which set of tests is executed.

```mermaid
flowchart TD
    subgraph "Test Organization"
        A["oss_tests.sh"] --> B["TRAX_TEST=lib"]
        A --> C["TRAX_TEST=research"]
        
        B --> D["supervised/"]
        B --> E["data/"]
        B --> F["layers/"]
        B --> G["fastmath/"]
        B --> H["optimizers/"]
        
        C --> I["models/"]
        C --> J["rl/"]
        C --> K["Notebooks"]
    end
```

Sources: [oss_scripts/oss_tests.sh:51-139]()

### Library Tests

Library tests verify the core functionality of Trax:

| Module | Path | Components Tested |
|--------|------|-------------------|
| Supervised Learning | `trax/supervised/` | Callbacks, trainer library, training loops |
| Data | `trax/data/` | Data processing pipelines |
| Layers | `trax/layers/` | Neural network layers, initializers, accelerators |
| FastMath | `trax/fastmath/` | Mathematical operations, backends |
| Optimizers | `trax/optimizers/` | Optimization algorithms |

Sources: [oss_scripts/oss_tests.sh:54-108]()

The test script deliberately runs some tests separately to handle flag parsing or resource requirements:

```bash
# Run most supervised tests except those that parse flags
pytest \
  --ignore=trax/supervised/callbacks_test.py \
  --ignore=trax/supervised/decoding_test.py \
  --ignore=trax/supervised/decoding_timing_test.py \
  --ignore=trax/supervised/trainer_lib_test.py \
  --ignore=trax/supervised/training_test.py \
  trax/supervised

# Run the flag-parsing tests separately
pytest \
  trax/supervised/callbacks_test.py \
  trax/supervised/trainer_lib_test.py \
  trax/supervised/training_test.py
```

Sources: [oss_scripts/oss_tests.sh:59-72]()

### Research Tests

Research tests verify higher-level components and model implementations:

| Module | Path | Components Tested |
|--------|------|-------------------|
| Models | `trax/models/` | Model architectures (Reformer, Transformer variants) |
| RL | `trax/rl/` | Reinforcement learning algorithms |
| Notebooks | Various | Jupyter notebooks like `intro.ipynb` |

Some model tests are selectively disabled because they are large integration tests:

```bash
pytest \
  --ignore=trax/models/reformer/reformer_e2e_test.py \
  --ignore=trax/models/reformer/reformer_memory_test.py \
  --ignore=trax/models/research/terraformer_e2e_test.py \
  --ignore=trax/models/research/terraformer_memory_test.py \
  --ignore=trax/models/research/terraformer_oom_test.py \
  trax/models
```

Sources: [oss_scripts/oss_tests.sh:112-137]()

## Continuous Integration Setup

Trax uses both Travis CI and GitHub Actions to automatically run tests when code is pushed or pull requests are created.

```mermaid
flowchart TD
    subgraph "CI Systems"
        A["Trax CI/CD"] --> B["Travis CI"]
        A --> C["GitHub Actions"]
        
        B --> D["Travis Configuration (.travis.yml)"]
        C --> E["GitHub Actions Workflow (build.yaml)"]
        
        D --> F["Python 3.6"]
        D --> G["TensorFlow 2.4.*"]
        D --> H["Matrix: lib/research"]
        
        E --> I["Python 3.7"]
        E --> J["TensorFlow 2.4.*"]
        E --> K["Matrix: lib/research"]
        E --> L["Status Reporting"]
    end
```

Sources: [.travis.yml:1-19](), [.github/workflows/build.yaml:15-91]()

### GitHub Actions Configuration

The GitHub Actions workflow is defined in `.github/workflows/build.yaml` and includes:

- **Triggers**: Push to master, pull requests to master, or manual workflow dispatch
- **Environment**: Python 3.7, TensorFlow 2.4.*
- **Test Matrix**: Runs both lib and research test suites separately
- **Status Reporting**: Reports build status back to GitHub

The workflow definition uses a strategy matrix to run different test configurations:

```yaml
strategy:
  matrix:
    python-version: [3.7]
    tf-version: ["2.4.*"]
    trax-test: ["lib", "research"]
```

Sources: [.github/workflows/build.yaml:38-46]()

### Travis CI Configuration

Travis CI is configured similarly but uses Python 3.6:

```yaml
python:
  - "3.6"
env:
  global:
    - TF_VERSION="2.4.*"
  matrix:
    - TRAX_TEST="lib"
    - TRAX_TEST="research"
```

Sources: [.travis.yml:7-14]()

## Test Execution Process

Tests are executed using pytest through a shell script that handles setup and execution.

```mermaid
flowchart TD
    subgraph "Test Execution Flow"
        A["CI Trigger"] --> B["Install Dependencies (oss_pip_install.sh)"]
        B --> C["Run Tests (oss_tests.sh)"]
        C --> D{"TRAX_TEST value?"}
        
        D -->|"lib"| E["Run Core Library Tests"]
        D -->|"research"| F["Run Research-oriented Tests"]
        
        E --> G["Report Results"]
        F --> G
        
        G -->|"Success"| H["Build Passes"]
        G -->|"Failure"| I["Build Fails"]
    end
```

Sources: [.github/workflows/build.yaml:71-73](), [oss_scripts/oss_tests.sh:15-143]()

### Dependency Installation

Before tests are run, dependencies are installed using the `oss_pip_install.sh` script:

```bash
# Install appropriate version of tensorflow
if [[ "$TF_VERSION" == "tf-nightly" ]]
then
  pip install tf-nightly;
else
  pip install -q "tensorflow==$TF_VERSION"
fi

# Install Trax for testing
pip install -q -e .
pip install -q -e .[tests]
pip install "gym[atari]"

# Coverage tools
pip install coverage coveralls
```

Sources: [oss_scripts/oss_pip_install.sh:30-50]()

### Status Tracking

The GitHub Actions workflow includes specific status reporting:

```yaml
- name: Report success or failure as github status
  if: always()
  shell: bash
  run: |
    status="${{ job.status }}"
    lowercase_status=$(echo $status | tr '[:upper:]' '[:lower:]')
    curl -sS --request POST \
    --url https://api.github.com/repos/${{ github.repository }}/statuses/${{ github.sha }} \
    --header 'authorization: Bearer ${{ secrets.GITHUB_TOKEN }}' \
    --header 'content-type: application/json' \
    --data '{
        "state": "'$lowercase_status'",
        "target_url": "https://github.com/${{ github.repository }}/actions/runs/${{ github.run_id }}",
        "description": "'$status'",
        "context": "github-actions/build"
        }'
```

This step updates the GitHub commit status with the test results, providing feedback directly on PRs and commits.

Sources: [.github/workflows/build.yaml:76-91]()

## Test Utilities and Frameworks

### JAX Test Utilities

The `trax/tf_numpy/jax_tests/` directory contains specialized utilities for testing JAX-backed NumPy implementations:

```mermaid
flowchart TD
    subgraph "JAX Test Framework"
        A["jax_tests/"] --> B["lax_numpy_test.py"]
        A --> C["config.py"]
        A --> D["test_util.py"]
        
        B --> E["OpRecord class"]
        B --> F["JAX_ONE_TO_ONE_OP_RECORDS"]
        B --> G["JAX_COMPOUND_OP_RECORDS"]
        B --> H["LaxBackedNumpyTests class"]
        
        C --> I["Config class"]
        C --> J["FLAGS object"]
        
        E --> K["Test generation"]
        K --> H
    end
```

Sources: [trax/tf_numpy/jax_tests/lax_numpy_test.py:16-81](), [trax/tf_numpy/jax_tests/config.py:33-151]()

### Parameterized Testing

Trax makes extensive use of parameterized testing to efficiently test many combinations of inputs with minimal code duplication.

A key pattern is the definition of operation records (`OpRecord`) that describe how to test different NumPy/JAX functions:

```python
OpRecord = collections.namedtuple(
  "OpRecord",
  ["name", "nargs", "dtypes", "shapes", "rng_factory", "diff_modes",
   "test_name", "check_dtypes", "tolerance", "inexact",
   "check_incomplete_shape"])

# Example operation record
op_record("abs", 1, number_dtypes, all_shapes, jtu.rand_default, ["rev"])
```

These records are used to generate comprehensive test cases:

```python
@named_parameters(itertools.chain.from_iterable(
    jtu.cases_from_list(
      {"testcase_name": jtu.format_test_name_suffix(rec.test_name, shapes, dtypes),
       "rng_factory": rec.rng_factory, "shapes": shapes, "dtypes": dtypes,
       "onp_op": getattr(onp, rec.name), "lnp_op": getattr(lnp, rec.name),
       # Additional parameters...
      }
      for shapes in filter(
        _shapes_are_broadcast_compatible,
        CombosWithReplacement(rec.shapes, rec.nargs))
      for dtypes in itertools.product(
        *(_valid_dtypes_for_shape(s, rec.dtypes) for s in shapes)))
    for rec in itertools.chain(JAX_ONE_TO_ONE_OP_RECORDS,
                               JAX_COMPOUND_OP_RECORDS)))
def testOp(self, onp_op, lnp_op, rng_factory, shapes, dtypes, check_dtypes,
           tolerance, inexact, check_incomplete_shape):
    # Test implementation
```

This approach allows testing hundreds of combinations of operations, shapes, and dtypes with a single test method.

Sources: [trax/tf_numpy/jax_tests/lax_numpy_test.py:82-95](), [trax/tf_numpy/jax_tests/lax_numpy_test.py:487-516]()

## Code Coverage

Code coverage is tracked using the Python `coverage` package with configuration specified in `.coveragerc`:

```
[run]
source =
    trax/
omit =
    *_test.py
    */site-packages/*

[report]
omit =
    */site-packages/*
exclude_lines =
    pragma: no cover
    def __repr__
    raise NotImplementedError
    if __name__ == .__main__.:
```

Sources: [.coveragerc:1-17]()

The CI process installs coverage tools, but coverage reporting is currently commented out in the test scripts:

```bash
# # Run pytest with coverage.
# alias pytest='coverage run -m pytest'
```

Sources: [oss_scripts/oss_tests.sh:46-48](), [oss_scripts/oss_pip_install.sh:49-50]()

## Running Tests Locally

To run Trax tests locally:

1. Install dependencies:
   ```bash
   ./oss_scripts/oss_pip_install.sh
   ```

2. Run tests for either library or research components:
   ```bash
   # For library components
   TRAX_TEST=lib ./oss_scripts/oss_tests.sh
   
   # For research components
   TRAX_TEST=research ./oss_scripts/oss_tests.sh
   ```

## Conclusion

The Trax testing and CI/CD system provides comprehensive coverage of the codebase through:

1. Modular test organization that mirrors the project structure
2. Automated test execution on multiple CI platforms
3. Specialized test utilities for numerical operations
4. Parameterized testing for thorough coverage
5. Code coverage tracking

This infrastructure ensures that code changes are validated across different environments and configurations, maintaining the quality and reliability of the Trax library.

Sources: [oss_scripts/oss_tests.sh:15-143](), [.github/workflows/build.yaml:15-91](), [.travis.yml:1-19]()