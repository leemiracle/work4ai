<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/privacy · page 3 Model Training with Differential Privacy · fetched 2026-11-28 -->

# Model Training with Differential Privacy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WORKSPACE](WORKSPACE)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tensorflow_privacy/version.py](tensorflow_privacy/version.py)
- [tutorials/mnist_dpsgd_tutorial.py](tutorials/mnist_dpsgd_tutorial.py)
- [tutorials/mnist_dpsgd_tutorial_eager.py](tutorials/mnist_dpsgd_tutorial_eager.py)
- [tutorials/mnist_dpsgd_tutorial_keras.py](tutorials/mnist_dpsgd_tutorial_keras.py)
- [tutorials/mnist_dpsgd_tutorial_keras_model.py](tutorials/mnist_dpsgd_tutorial_keras_model.py)
- [tutorials/walkthrough/README.md](tutorials/walkthrough/README.md)

</details>



## Purpose and Scope

This document explains how to train machine learning models with differential privacy (DP) guarantees using TensorFlow Privacy. It covers the implementation details of differentially private training, key components involved, and practical usage. For privacy accounting mechanisms, see [Privacy Accounting](#2.3). For specific implementations of DP Keras models, see [DP Keras Models](#3.1).

## What is Differentially Private Training?

Differential Privacy provides mathematical guarantees that models trained on sensitive data learn general patterns without memorizing information about specific individuals. In the context of machine learning, DP training algorithms limit the influence of any single training example on the learned model parameters.

### Core Concept: DP-SGD

The primary method for training with differential privacy is Differentially Private Stochastic Gradient Descent (DP-SGD), which modifies traditional SGD with two key privacy-preserving operations:

1. **Gradient Clipping**: Limiting the sensitivity of gradients to any individual training example
2. **Noise Addition**: Adding calibrated random noise to the gradients before applying them

```mermaid
flowchart TD
    subgraph "DP-SGD Training Process"
        A["Training Data"] --> B["Batch Formation"]
        B --> C["Per-example Gradients"]
        C --> D["Clip Gradients by L2 Norm"]
        D --> E["Add Gaussian Noise"]
        E --> F["Average Noisy Gradients"]
        F --> G["Update Model Parameters"]
        G --> H["Compute Privacy Spent"]
    end
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:63-67](), [tutorials/walkthrough/README.md:151-187]()

## Implementation Approaches

TensorFlow Privacy offers multiple approaches to implement differentially private training:

### 1. Wrapping Standard Optimizers

Convert any TensorFlow optimizer into a differentially private variant by wrapping it with a DP optimizer class.

```mermaid
classDiagram
    class "tf.train.Optimizer" {
        +get_gradients()
        +apply_gradients()
    }
    
    class "DPOptimizerClass" {
        +l2_norm_clip
        +noise_multiplier
        +num_microbatches
        +_compute_gradients()
        +apply_gradients()
    }
    
    class "DPKerasSGDOptimizer" {
        +l2_norm_clip
        +noise_multiplier
        +num_microbatches
    }
    
    class "DPKerasAdamOptimizer" {
        +l2_norm_clip
        +noise_multiplier
        +num_microbatches
    }
    
    "tf.train.Optimizer" <|-- "DPOptimizerClass"
    "DPOptimizerClass" <|-- "DPKerasSGDOptimizer"
    "DPOptimizerClass" <|-- "DPKerasAdamOptimizer"
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:63-67](), [tutorials/mnist_dpsgd_tutorial_keras.py:114-118]()

### 2. Using DP Keras Models

Use specialized DP model classes that have built-in privacy mechanisms.

```mermaid
classDiagram
    class "tf.keras.Model" {
        +fit()
        +train_step()
        +compile()
    }
    
    class "DPModel" {
        +l2_norm_clip
        +noise_multiplier
        +num_microbatches
        +train_step()
    }
    
    class "DPSequential" {
        +l2_norm_clip
        +noise_multiplier
        +num_microbatches
    }
    
    "tf.keras.Model" <|-- "DPModel"
    "DPModel" <|-- "DPSequential"
```

Sources: [tutorials/mnist_dpsgd_tutorial_keras_model.py:113-118]()

## Key Components for DP Training

### Differentially Private Optimizers

The core of DP training functionality is implemented in DP optimizer classes that wrap standard TensorFlow optimizers. These classes implement gradient clipping and noise addition:

```mermaid
flowchart TD
    subgraph "TF-Privacy DP Optimizers"
        A["DPOptimizerClass"] --> B["DPGradientDescentGaussianOptimizer"]
        A --> C["DPAdamGaussianOptimizer"]
        A --> D["DPAdagradGaussianOptimizer"]
        
        E["Keras Optimizers"] --> F["DPKerasSGDOptimizer"]
        E --> G["DPKerasAdamOptimizer"]
        E --> H["DPKerasAdagradOptimizer"]
    end
    
    I["Original TensorFlow/Keras Optimizers"] --> A
    I --> E
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:63-67](), [tutorials/mnist_dpsgd_tutorial_keras.py:114-118]()

### DP Training Parameters

When training with differential privacy, several key parameters control the privacy-utility tradeoff:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `l2_norm_clip` | Maximum L2 norm of per-example gradients | Lower values provide stronger privacy but may reduce utility |
| `noise_multiplier` | Amount of noise added to clipped gradients | Higher values provide stronger privacy but may reduce utility |
| `num_microbatches` | Number of splits per batch for gradient computation | Higher values (closer to batch size) improve utility but slow down training |
| `learning_rate` | Step size for gradient updates | May need adjustment compared to non-private training |

Sources: [tutorials/mnist_dpsgd_tutorial.py:30-38](), [tutorials/mnist_dpsgd_tutorial_keras.py:29-36]()

## DP Training Workflow

The workflow for training a model with differential privacy involves several specific steps:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Model (Keras/TF)"
    participant DPOptimizer as "DP Optimizer"
    participant PrivacyAccounting as "Privacy Accounting"
    
    User->>Model: Create model architecture
    User->>DPOptimizer: Create DP optimizer with privacy parameters<br>(l2_norm_clip, noise_multiplier, num_microbatches)
    User->>Model: Compile model with DP optimizer
    
    loop For each epoch
        Model->>DPOptimizer: Process batches with DP-SGD
        DPOptimizer->>DPOptimizer: Compute per-example gradients
        DPOptimizer->>DPOptimizer: Clip gradients
        DPOptimizer->>DPOptimizer: Add noise to gradients
        DPOptimizer->>Model: Apply noisy gradients
    end
    
    User->>PrivacyAccounting: Compute privacy guarantee (epsilon)
    PrivacyAccounting->>User: Return privacy budget spent
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:104-130](), [tutorials/mnist_dpsgd_tutorial_keras.py:130-140]()

## Implementation Methods

### Method 1: Using DP-SGD with TensorFlow Estimators

This approach wraps an existing TensorFlow optimizer with a DP version:

1. Define your model as usual
2. Create a vector loss (to enable per-example gradient computation)
3. Wrap your optimizer with a DP optimizer
4. Train the model and compute privacy metrics

Key code patterns:

```python
# 1. Define vector loss
vector_loss = tf.nn.sparse_softmax_cross_entropy_with_logits(
    labels=labels, logits=logits)

# 2. Create DP optimizer
optimizer = dp_optimizer.DPGradientDescentGaussianOptimizer(
    l2_norm_clip=l2_norm_clip,
    noise_multiplier=noise_multiplier,
    num_microbatches=num_microbatches,
    learning_rate=learning_rate)

# 3. Minimize vector loss
train_op = optimizer.minimize(loss=vector_loss)
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:50-67]()

### Method 2: Using DP Keras Optimizers

This approach integrates with the Keras API for a more familiar workflow:

1. Build your Keras model as usual
2. Create a DP Keras optimizer
3. Use a vector loss with `reduction=tf.losses.Reduction.NONE`
4. Train with standard Keras methods

Key code patterns:

```python
# 1. Create DP Keras optimizer
optimizer = DPKerasSGDOptimizer(
    l2_norm_clip=l2_norm_clip,
    noise_multiplier=noise_multiplier,
    num_microbatches=num_microbatches,
    learning_rate=learning_rate)

# 2. Use unreduced loss function
loss = tf.keras.losses.CategoricalCrossentropy(
    from_logits=True, reduction=tf.losses.Reduction.NONE)

# 3. Compile and train as usual
model.compile(optimizer=optimizer, loss=loss, metrics=['accuracy'])
model.fit(...)
```

Sources: [tutorials/mnist_dpsgd_tutorial_keras.py:114-135]()

### Method 3: Using DP Keras Models

This approach uses specialized Keras model classes with built-in DP training:

1. Define your layers as usual
2. Create a `DPSequential` model instead of `tf.keras.Sequential`
3. Configure privacy parameters in the model
4. Use standard optimizers and compile/fit as usual

Key code patterns:

```python
# 1. Define layers
layers = [
    tf.keras.layers.Dense(64, activation='relu'),
    tf.keras.layers.Dense(10)
]

# 2. Create DP Sequential model with privacy parameters
model = DPSequential(
    l2_norm_clip=l2_norm_clip,
    noise_multiplier=noise_multiplier,
    num_microbatches=num_microbatches,
    layers=layers
)

# 3. Compile and train normally with standard optimizer
optimizer = tf.keras.optimizers.SGD(learning_rate=learning_rate)
model.compile(optimizer=optimizer, loss=loss, metrics=['accuracy'])
model.fit(...)
```

Sources: [tutorials/mnist_dpsgd_tutorial_keras_model.py:96-134]()

## Computing Privacy Guarantees

After training with differential privacy, it's important to compute the privacy guarantees achieved:

```python
# Calculate key parameters
noise_multiplier = FLAGS.noise_multiplier
sampling_probability = FLAGS.batch_size / dataset_size
steps = FLAGS.epochs * dataset_size // FLAGS.batch_size

# Use the privacy accountant to compute epsilon
accountant = dp_accounting.rdp.RdpAccountant(orders)
event = dp_accounting.SelfComposedDpEvent(
    dp_accounting.PoissonSampledDpEvent(
        sampling_probability,
        dp_accounting.GaussianDpEvent(noise_multiplier)), 
    steps)
accountant.compose(event)
epsilon = accountant.get_epsilon(target_delta=1e-5)
```

Sources: [tutorials/mnist_dpsgd_tutorial_keras.py:42-58](), [tutorials/mnist_dpsgd_tutorial_eager.py:42-58]()

## Parameter Tuning Guidelines

Finding optimal parameters for DP training involves balancing privacy, utility, and computational efficiency:

| Parameter | Starting Point | Adjustment Strategy |
|-----------|----------------|---------------------|
| `l2_norm_clip` | 1.0 | Increase if model underfits; decrease if privacy budget is too high |
| `noise_multiplier` | 1.0 | Higher values for stronger privacy; lower for better utility |
| `num_microbatches` | Equal to batch size | Decrease for faster training; increase for better privacy-utility tradeoff |
| `learning_rate` | 0.15 | Often needs to be higher than non-private training |
| `batch_size` | 256 | Larger batches improve utility but affect privacy accounting |

Sources: [tutorials/mnist_dpsgd_tutorial.py:30-38](), [tutorials/walkthrough/README.md:289-297]()

## Complete DP Training Examples

The repository contains several complete examples showing DP training in action:

1. **DP-SGD with TF Estimators**:
   - [tutorials/mnist_dpsgd_tutorial.py:93-131]()

2. **DP-SGD with Keras Optimizer**:
   - [tutorials/mnist_dpsgd_tutorial_keras.py:87-142]()

3. **DP Training with DP Keras Model**:
   - [tutorials/mnist_dpsgd_tutorial_keras_model.py:87-141]()

4. **DP-SGD with TF Eager Mode**:
   - [tutorials/mnist_dpsgd_tutorial_eager.py:61-144]()

Each implementation follows the general DP training pattern while demonstrating different API approaches available in TensorFlow Privacy.

---

