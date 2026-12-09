# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.rst](README.rst)
- [foolbox/VERSION](foolbox/VERSION)
- [foolbox/__init__.py](foolbox/__init__.py)
- [guide/.vuepress/config.js](guide/.vuepress/config.js)
- [guide/.vuepress/public/CNAME](guide/.vuepress/public/CNAME)
- [guide/.vuepress/public/logo.png](guide/.vuepress/public/logo.png)
- [guide/.vuepress/public/logo_alpha.png](guide/.vuepress/public/logo_alpha.png)
- [guide/README.md](guide/README.md)
- [guide/guide/README.md](guide/guide/README.md)
- [guide/guide/adding_attacks.md](guide/guide/adding_attacks.md)
- [guide/guide/development.md](guide/guide/development.md)
- [guide/guide/examples.md](guide/guide/examples.md)
- [guide/guide/getting-started.md](guide/guide/getting-started.md)
- [setup.py](setup.py)

</details>



Foolbox is a Python library that enables creating, benchmarking, and applying adversarial attacks against machine learning models. It provides a unified interface to run attacks against models built in PyTorch, TensorFlow, JAX, and NumPy, with native performance through its EagerPy foundation.

This document provides a high-level overview of Foolbox's architecture, core components, and typical workflow. For installation and quick start instructions, see [Installation & Quick Start](#1.1). For a detailed explanation of the architecture, see [Architecture Overview](#1.2).

Sources: [README.rst:17-34](), [guide/README.md:19-22]()

## Key Features

- **Framework Agnostic**: Works natively with PyTorch, TensorFlow, JAX, and NumPy models
- **Extensive Attack Collection**: Implements state-of-the-art gradient-based, decision-based, and score-based adversarial attacks
- **Type Checking**: Uses extensive type annotations to catch errors before runtime
- **Modular Design**: Separates concerns between models, attacks, criteria, and metrics

Sources: [README.rst:25-33](). [guide/README.md:8-14]()

## System Architecture

Foolbox has a modular design that separates different concerns into distinct systems. Here's a high-level overview of the architecture:

```mermaid
graph TD
    A["Foolbox Library"] --> B["Attack System"]
    A --> C["Model System"]
    A --> D["Criteria System"]
    A --> E["Distance Metrics"]
    A --> F["Zoo/Pre-trained Models"]
    A --> G["Utility Functions"]
    
    subgraph "External Frameworks"
        H["PyTorch"]
        I["TensorFlow"]
        J["JAX"]
        K["NumPy"]
    end
    
    C -.-> H
    C -.-> I
    C -.-> J
    C -.-> K
```

Sources: [README.rst:21-33](), [foolbox/__init__.py:17-40]()

### Attack System

The Attack System implements various adversarial attack algorithms. Attacks are organized in a class hierarchy with abstract base classes that define common interfaces and provide shared functionality.

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, epsilons)
        +repeat(times)
    }
    
    class AttackWithDistance {
        <<abstract>>
        +distance
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
    }
    
    Attack <|-- AttackWithDistance
    AttackWithDistance <|-- MinimizationAttack
    AttackWithDistance <|-- FixedEpsilonAttack
    
    class GradientBasedAttacks {
        FGSM
        PGD
        DeepFool
        CarliniWagnerL2
        DDN
    }
    
    class DecisionBasedAttacks {
        BoundaryAttack
        HopSkipJumpAttack
    }
    
    class NoiseBasedAttacks {
        GaussianNoiseAttack
        SaltAndPepperNoiseAttack
    }
    
    MinimizationAttack <|-- GradientBasedAttacks
    MinimizationAttack <|-- DecisionBasedAttacks
    FixedEpsilonAttack <|-- GradientBasedAttacks
    FixedEpsilonAttack <|-- NoiseBasedAttacks
```

The attack system is divided into two main categories:

1. **MinimizationAttack**: Attacks that find minimal adversarial perturbations (e.g., Carlini-Wagner, Boundary Attack)
2. **FixedEpsilonAttack**: Attacks that operate with a fixed perturbation budget (e.g., FGSM, PGD)

Sources: [foolbox/__init__.py:35-36](), [guide/guide/adding_attacks.md:8-73]()

### Model System

The Model System provides wrappers for different framework models (PyTorch, TensorFlow, JAX, NumPy), ensuring a consistent interface for attacks to use.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +bounds property
        +__call__(inputs)
        +transform_bounds(bounds)
    }
    
    class ModelWithPreprocessing {
        -_model
        -_bounds
        -_preprocess_args
        +__call__(inputs)
        +transform_bounds(bounds)
        -_preprocess(inputs)
    }
    
    class TransformBoundsWrapper {
        -_model
        -_bounds
        +__call__(inputs)
        +transform_bounds(bounds)
    }
    
    Model <|-- ModelWithPreprocessing
    Model <|-- TransformBoundsWrapper
    
    class PyTorchModel {
        +__init__(model, bounds, device, preprocessing)
    }
    
    class TensorFlowModel {
        +__init__(model, bounds, device, preprocessing)
    }
    
    class JAXModel {
        +__init__(model, bounds, device, preprocessing)
    }
    
    class NumPyModel {
        +__init__(model, bounds, preprocessing)
    }
    
    ModelWithPreprocessing <|-- PyTorchModel
    ModelWithPreprocessing <|-- TensorFlowModel
    ModelWithPreprocessing <|-- JAXModel
    ModelWithPreprocessing <|-- NumPyModel
```

Key features of the model system:
- Input preprocessing (e.g., normalization)
- Input bounds transformation
- Framework-specific implementations

Sources: [foolbox/__init__.py:26-30](), [guide/guide/getting-started.md:17-94]()

### Criteria System

The Criteria System defines what constitutes a successful adversarial example. The base class is `Criterion`, with implementations for common cases:

- `Misclassification`: The model's prediction differs from the true label
- `TargetedMisclassification`: The model predicts a specific target class

Sources: [foolbox/__init__.py:20-22]()

### Distance Metrics

Distance Metrics measure the size of adversarial perturbations. Foolbox supports various norms:
- L0 (counting norm)
- L1 (Manhattan distance)
- L2 (Euclidean distance)
- L∞ (maximum norm)

Sources: [foolbox/__init__.py:17-18]()

### Zoo/Pre-trained Models

The Zoo module provides access to pre-trained models for testing attacks.

Sources: [foolbox/__init__.py:38]()

## Typical Attack Workflow

This diagram illustrates the typical workflow of an adversarial attack in Foolbox:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Attack as "Attack"
    participant Model as "Model"
    participant Criterion as "Criterion"
    participant Distance as "Distance"
    
    User->>Attack: Create attack instance
    User->>Attack: attack(model, inputs, criterion, epsilons)
    
    loop For each epsilon
        Attack->>Model: Forward pass & compute gradients
        Model-->>Attack: Predictions & gradients
        Attack->>Attack: Generate candidate adversarial examples
        Attack->>Model: Evaluate candidates
        Model-->>Attack: Predictions for candidates
        Attack->>Criterion: Check if adversarial
        Criterion-->>Attack: Adversarial status
        Attack->>Distance: Measure perturbation
        Distance-->>Attack: Perturbation size
    end
    
    Attack-->>User: Return adversarial examples
```

The typical usage of Foolbox involves:

1. **Wrapping a model**: Convert a framework-specific model into a Foolbox model
2. **Creating an attack**: Instantiate one of the attack classes
3. **Running the attack**: Call the attack with inputs, epsilons, and success criteria
4. **Evaluating results**: Analyze the adversarial examples and success rates

Example usage:

```python
import foolbox as fb

# Create Foolbox model from a framework-specific model
model = ...  # PyTorch, TensorFlow, or JAX model
fmodel = fb.PyTorchModel(model, bounds=(0, 1))

# Create an attack
attack = fb.attacks.LinfPGD()

# Run attack with multiple epsilons
epsilons = [0.0, 0.001, 0.01, 0.03, 0.1, 0.3, 0.5, 1.0]
raw, clipped, success = attack(fmodel, images, labels, epsilons=epsilons)

# Calculate robust accuracy
robust_accuracy = 1 - success.float().mean(axis=-1)
```

Sources: [README.rst:56-69](), [guide/guide/getting-started.md:125-153]()

## Supported Frameworks

Foolbox works with models from the following frameworks:

| Framework  | Model Class      | Notes                                            |
|------------|------------------|--------------------------------------------------|
| PyTorch    | `PyTorchModel`   | Supports device specification                    |
| TensorFlow | `TensorFlowModel`| Supports device specification                    |
| JAX        | `JAXModel`       | Supports device specification                    |
| NumPy      | `NumPyModel`     | For simpler models without auto-differentiation  |

Sources: [README.rst:48-54](), [foolbox/__init__.py:26-30](), [guide/guide/getting-started.md:17-94]()

## Version and Compatibility

Foolbox is tested with the following versions:

| Software    | Version  |
|-------------|----------|
| Python      | 3.8+     |
| PyTorch     | 1.10.1   |
| TensorFlow  | 2.6.3    |
| JAX         | 0.2.517  |
| NumPy       | 1.18.1   |

Sources: [README.rst:127-136](), [setup.py:18-27]()

---

# Page: Installation & Quick Start

# Installation & Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.rst](README.rst)
- [foolbox/VERSION](foolbox/VERSION)
- [foolbox/__init__.py](foolbox/__init__.py)
- [guide/.vuepress/config.js](guide/.vuepress/config.js)
- [guide/.vuepress/public/CNAME](guide/.vuepress/public/CNAME)
- [guide/.vuepress/public/logo.png](guide/.vuepress/public/logo.png)
- [guide/.vuepress/public/logo_alpha.png](guide/.vuepress/public/logo_alpha.png)
- [guide/README.md](guide/README.md)
- [guide/guide/README.md](guide/guide/README.md)
- [guide/guide/adding_attacks.md](guide/guide/adding_attacks.md)
- [guide/guide/development.md](guide/guide/development.md)
- [guide/guide/examples.md](guide/guide/examples.md)
- [guide/guide/getting-started.md](guide/guide/getting-started.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/requirements.txt](tests/requirements.txt)

</details>



This page guides you through installing Foolbox and running your first adversarial attack. Foolbox is a Python library that lets you easily run adversarial attacks against machine learning models like deep neural networks. It is built on top of EagerPy and works natively with models in PyTorch, TensorFlow, and JAX. For more detailed information about Foolbox's architecture, see [Architecture Overview](#1.2).

## Installation

Foolbox can be installed using pip:

```bash
pip install foolbox
```

Sources: [README.rst:47-50](), [guide/guide/getting-started.md:5-9]()

### Requirements

Foolbox has the following requirements:

- Python 3.8 or newer
- NumPy
- SciPy
- EagerPy (>=0.30.0)
- Optional: PyTorch, TensorFlow, or JAX (at least one is needed for practical use)

The framework dependencies (PyTorch, TensorFlow, JAX) are not declared as direct dependencies because not everyone wants to use all of them, and because these frameworks have different builds for different architectures and CUDA versions.

Currently, Foolbox is tested with:
- PyTorch 1.10.1
- TensorFlow 2.6.3
- JAX 0.2.517
- NumPy 1.18.1

Sources: [README.rst:52-54](), [README.rst:130-135](), [setup.py:19-27](), [guide/guide/getting-started.md:11-15]()

### Installation Process

```mermaid
flowchart TD
    A["User"] -->|"pip install foolbox"| B["Python Package Index (PyPI)"]
    B --> C["Core Dependencies"]
    B --> D["Optional Framework Dependencies"]
    
    C --> C1["numpy"]
    C --> C2["scipy"]
    C --> C3["eagerpy (>=0.30.0)"]
    C --> C4["GitPython"]
    C --> C5["typing-extensions"]
    C --> C6["requests"]
    
    D --> D1["PyTorch"]
    D --> D2["TensorFlow"] 
    D --> D3["JAX"]
    
    D1 --> E["Foolbox Installation"]
    D2 --> E
    D3 --> E
    C1 --> E
    C2 --> E
    C3 --> E
    C4 --> E
    C5 --> E
    C6 --> E
```

Sources: [setup.py:19-27](), [README.rst:52-54]()

## Quick Start

### Framework Support Overview

Foolbox works with multiple deep learning frameworks through a unified interface. This is achieved by wrapping the original models into Foolbox model objects.

```mermaid
classDiagram
    class "Model" {
        <<abstract>>
        +bounds
        +__call__(inputs)
        +transform_bounds(bounds)
    }
    
    class "PyTorchModel" {
        +__init__(model, bounds, device, preprocessing)
    }
    
    class "TensorFlowModel" {
        +__init__(model, bounds, device, preprocessing)
    }
    
    class "JAXModel" {
        +__init__(model, bounds, device, preprocessing)
    }
    
    class "NumPyModel" {
        +__init__(model, bounds, preprocessing)
    }
    
    Model <|-- PyTorchModel
    Model <|-- TensorFlowModel
    Model <|-- JAXModel
    Model <|-- NumPyModel
```

Sources: [foolbox/__init__.py:26-30]()

### Basic Usage Pattern

The general workflow for using Foolbox is:

1. Create or load a model from your framework (PyTorch, TensorFlow, JAX)
2. Wrap the model with the appropriate Foolbox model wrapper
3. Create an attack instance
4. Run the attack on your model with inputs, labels, and desired epsilons
5. Analyze the results

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "Framework Model" as FM
    participant "fb.PyTorchModel/TensorFlowModel/JAXModel" as FBM
    participant "fb.attacks.AttackClass" as Attack
    participant "fb.utils" as Utils
    
    User->>FM: Load or create model
    User->>FBM: Wrap model (with bounds and preprocessing)
    User->>Utils: fb.utils.samples(fmodel, dataset='imagenet', batchsize=16)
    Utils-->>User: images, labels
    User->>Utils: fb.utils.accuracy(fmodel, images, labels)
    Utils-->>User: accuracy value
    User->>Attack: Create attack instance
    User->>Attack: attack(fmodel, images, labels, epsilons=[...])
    Attack-->>User: raw, clipped, is_adv
```

Sources: [README.rst:56-69](), [guide/guide/getting-started.md:17-155]()

## Examples by Framework

### PyTorch Example

```python
import foolbox as fb
import torch
import torchvision

# Load a pretrained model
model = torchvision.models.resnet18(pretrained=True)
preprocessing = dict(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225], axis=-3)
bounds = (0, 1)
fmodel = fb.PyTorchModel(model, bounds=bounds, preprocessing=preprocessing)

# Get data samples
images, labels = fb.utils.samples(fmodel, dataset='imagenet', batchsize=16)

# Check model accuracy on clean samples
print(fb.utils.accuracy(fmodel, images, labels))

# Create an attack
attack = fb.attacks.LinfPGD()

# Run the attack with different epsilons
epsilons = [0.0, 0.001, 0.01, 0.03, 0.1, 0.3, 0.5, 1.0]
raw, clipped, is_adv = attack(fmodel, images, labels, epsilons=epsilons)

# Calculate robust accuracy for each epsilon
robust_accuracy = 1 - is_adv.float32().mean(axis=-1)
print(robust_accuracy.numpy())
```

Sources: [README.rst:56-69](), [guide/guide/getting-started.md:22-37]()

### TensorFlow Example

```python
import foolbox as fb
import tensorflow as tf

# Load a pretrained model
model = tf.keras.applications.ResNet50(weights="imagenet")
preprocessing = dict(flip_axis=-1, mean=[103.939, 116.779, 123.68])
bounds = (0, 255)
fmodel = fb.TensorFlowModel(model, bounds=bounds, preprocessing=preprocessing)

# Transform bounds to (0, 1) for convenience
fmodel = fmodel.transform_bounds((0, 1))

# Get data samples
images, labels = fb.utils.samples(fmodel, dataset='imagenet', batchsize=16)

# Check model accuracy on clean samples
print(fb.utils.accuracy(fmodel, images, labels))

# Create an attack
attack = fb.attacks.LinfDeepFoolAttack()

# Run the attack
epsilons = [0.0, 0.001, 0.01, 0.03, 0.1, 0.3, 0.5, 1.0]
raw, clipped, is_adv = attack(fmodel, images, labels, epsilons=epsilons)
```

Sources: [guide/guide/getting-started.md:39-73]()

### JAX Example

```python
import foolbox as fb
import jax

# Define your model as a callable
class Model:
    def __call__(self, x):
        # Replace with your real model implementation
        return x

model = Model()
bounds = (0, 1)
fmodel = fb.JAXModel(model, bounds=bounds)

# Get data samples
images, labels = fb.utils.samples(fmodel, dataset='imagenet', batchsize=16)

# Create an attack
attack = fb.attacks.FGSM()

# Run the attack
epsilons = [0.0, 0.001, 0.01, 0.03, 0.1]
raw, clipped, is_adv = attack(fmodel, images, labels, epsilons=epsilons)
```

Sources: [guide/guide/getting-started.md:75-94]()

## Understanding Attack Results

When you run an attack, it returns three values:

| Return Value | Description |
|--------------|-------------|
| `raw` | The raw adversarial examples generated by the attack. The properties depend on the specific attack algorithm used. |
| `clipped` | The adversarial examples clipped to ensure they don't exceed the specified epsilons. These are the actual adversarial examples you would use or visualize. |
| `is_adv` | A boolean tensor indicating which samples are successful adversarial examples (misclassified by the model and within the epsilon constraint). |

For attacks with multiple epsilons, the returned tensors have an additional batch dimension for the different epsilons.

Sources: [guide/guide/getting-started.md:146-153](), [guide/guide/getting-started.md:175-176]()

## Working with Multiple Epsilons

A common approach is to evaluate model robustness across multiple perturbation sizes:

```python
import numpy as np
import matplotlib.pyplot as plt

# Define a range of epsilons
epsilons = np.linspace(0.0, 0.005, num=20)

# Run the attack for all epsilons
raw, clipped, is_adv = attack(fmodel, images, labels, epsilons=epsilons)

# Calculate robust accuracy for each epsilon
robust_accuracy = 1 - is_adv.float32().mean(axis=-1)

# Plot the results
plt.figure()
plt.plot(epsilons, robust_accuracy.numpy())
plt.xlabel('Epsilon')
plt.ylabel('Robust Accuracy')
plt.show()
```

Sources: [guide/guide/getting-started.md:158-191]()

## Transform Bounds

If you're working with models that have different input bounds, you can use `transform_bounds()` to standardize them:

```python
# Original model with bounds (0, 255)
fmodel = fb.TensorFlowModel(model, bounds=(0, 255), preprocessing=preprocessing)

# Transform to work with bounds (0, 1) instead
fmodel = fmodel.transform_bounds((0, 1))
```

This is particularly useful when working with different models that have different bounds.

Sources: [guide/guide/getting-started.md:96-109]()

## Next Steps

- For an overview of available attacks, see [Attack Implementations](#3).
- To learn more about model wrappers, see [Model System](#4).
- For advanced usage patterns, see [Advanced Usage](#5).
- If you're interested in implementing custom attacks, see [Custom Attacks](#5.3).

Sources: [guide/guide/getting-started.md:194-198]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.rst](README.rst)
- [foolbox/VERSION](foolbox/VERSION)
- [foolbox/__init__.py](foolbox/__init__.py)
- [foolbox/attacks/base.py](foolbox/attacks/base.py)
- [foolbox/criteria.py](foolbox/criteria.py)
- [foolbox/distances.py](foolbox/distances.py)
- [foolbox/models/base.py](foolbox/models/base.py)
- [foolbox/models/pytorch.py](foolbox/models/pytorch.py)
- [foolbox/models/tensorflow.py](foolbox/models/tensorflow.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Foolbox architecture, explaining its main components and how they interact with each other. Foolbox is a Python library that enables fast adversarial attacks to benchmark the robustness of machine learning models. It works natively with PyTorch, TensorFlow, and JAX.

For information about installation and basic usage, see [Installation & Quick Start](#1.1). For details about specific components, refer to their dedicated pages: [Models](#2.1), [Attacks](#2.2), [Criteria](#2.3), and [Distance Metrics](#2.4).

## High-Level Architecture

Foolbox is designed to be modular and framework-agnostic, allowing users to run adversarial attacks against models from different deep learning frameworks using a consistent interface.

### Foolbox Architecture Diagram

```mermaid
graph TD
    A["Foolbox Library"] --> B["Model System"]
    A --> C["Attack System"]
    A --> D["Criteria System"]
    A --> E["Distance Metrics"]
    A --> F["Model Zoo"]
    A --> G["Utilities"]
    
    B --> B1["Abstract Model"]
    B --> B2["Framework-specific Models"]
    B --> B3["Model Wrappers"]
    
    C --> C1["Attack Base Classes"]
    C --> C2["Attack Implementations"]
    
    D --> D1["Criterion Interface"]
    D --> D2["Criterion Implementations"]
    
    E --> E1["Distance Interface"]
    E --> E2["Lp Distances"]
    
    B2 --> PT["PyTorchModel"]
    B2 --> TF["TensorFlowModel"]
    B2 --> JX["JAXModel"]
    B2 --> NP["NumPyModel"]
    
    C1 --> AT1["Attack"]
    C1 --> AT2["AttackWithDistance"]
    C1 --> AT3["FixedEpsilonAttack"]
    C1 --> AT4["MinimizationAttack"]
    
    D2 --> CR1["Misclassification"]
    D2 --> CR2["TargetedMisclassification"]
    
    E2 --> DS1["L0 Distance"]
    E2 --> DS2["L1 Distance"]
    E2 --> DS3["L2 Distance"]
    E2 --> DS4["L∞ Distance"]
```

Sources: [foolbox/__init__.py:16-40](), [README.rst:21-34]()

## Core Components

### 1. Model System

The model system provides a unified interface to machine learning models from different frameworks.

#### Model Class Hierarchy

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +bounds: Bounds
        +__call__(inputs: T) -> T
        +transform_bounds(bounds: BoundsInput) -> Model
    }
    
    class TransformBoundsWrapper {
        -_model: Model
        -_bounds: Bounds
        +__call__(inputs: T) -> T
        +transform_bounds(bounds: BoundsInput) -> Model
        -_preprocess(inputs: Tensor) -> Tensor
    }
    
    class ModelWithPreprocessing {
        -_model: Callable
        -_bounds: Bounds
        -_dummy: Tensor
        -_preprocess_args: PreprocessArgs
        +__call__(inputs: T) -> T
        +transform_bounds(bounds: BoundsInput) -> Model
        -_preprocess(inputs: Tensor) -> Tensor
    }
    
    class PyTorchModel {
        +data_format: "channels_first"
        +device: device
    }
    
    class TensorFlowModel {
        +data_format: from_backend
        +device: device
    }
    
    class JAXModel {
        +data_format: str
        +device: device
    }
    
    class NumPyModel {
        +data_format: str
    }
    
    Model <|-- TransformBoundsWrapper
    Model <|-- ModelWithPreprocessing
    ModelWithPreprocessing <|-- PyTorchModel
    ModelWithPreprocessing <|-- TensorFlowModel
    ModelWithPreprocessing <|-- JAXModel
    ModelWithPreprocessing <|-- NumPyModel
```

Sources: [foolbox/models/base.py:14-29](), [foolbox/models/base.py:31-70](), [foolbox/models/base.py:75-203](), [foolbox/models/pytorch.py:10-57](), [foolbox/models/tensorflow.py:9-45]()

The model system is built around the abstract `Model` class which defines the core interface. Framework-specific implementations (PyTorchModel, TensorFlowModel, JAXModel, NumPyModel) extend the `ModelWithPreprocessing` class, which handles input preprocessing and bounds transformation.

Key components of the model system:
- **Bounds**: Each model has a defined input range (e.g., [0,1] or [-1,1])
- **Preprocessing**: Models can apply preprocessing (mean subtraction, normalization) to inputs
- **Framework-specific implementations**: Adapters for different deep learning frameworks

### 2. Attack System

The attack system provides abstractions for implementing adversarial attacks.

#### Attack Class Hierarchy

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, epsilons)
        +repeat(times) -> Attack
    }
    
    class AttackWithDistance {
        <<abstract>>
        +distance: Distance
        +repeat(times) -> Attack
    }
    
    class Repeated {
        -attack: AttackWithDistance
        -times: int
        +distance: Distance
        +__call__(model, inputs, criterion, epsilons)
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
        +__call__(model, inputs, criterion, epsilons)
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
        +__call__(model, inputs, criterion, epsilons)
    }
    
    class FlexibleDistanceMinimizationAttack {
        -_distance: Distance
        +distance: Distance
    }
    
    Attack <|-- AttackWithDistance
    AttackWithDistance <|-- Repeated
    AttackWithDistance <|-- FixedEpsilonAttack
    AttackWithDistance <|-- MinimizationAttack
    MinimizationAttack <|-- FlexibleDistanceMinimizationAttack
```

Sources: [foolbox/attacks/base.py:24-67](), [foolbox/attacks/base.py:73-81](), [foolbox/attacks/base.py:83-201](), [foolbox/attacks/base.py:204-336](), [foolbox/attacks/base.py:338-440](), [foolbox/attacks/base.py:443-456]()

The attack system provides several base classes for different types of attacks:
- **Attack**: Abstract base class defining the core interface
- **AttackWithDistance**: Attacks that use a distance metric
- **FixedEpsilonAttack**: Attacks limited by a fixed epsilon perturbation size
- **MinimizationAttack**: Attacks that try to find adversarials with minimal perturbation
- **FlexibleDistanceMinimizationAttack**: Attack that allows specifying the distance metric

### 3. Criteria System

The criteria system defines when a perturbed input is considered an adversarial example.

```mermaid
classDiagram
    class Criterion {
        <<abstract>>
        +__call__(perturbed, outputs) -> boolean tensor
        +__and__(other: Criterion) -> Criterion
    }
    
    class _And {
        -a: Criterion
        -b: Criterion
        +__call__(perturbed, outputs) -> boolean tensor
    }
    
    class Misclassification {
        -labels: Tensor
        +__call__(perturbed, outputs) -> boolean tensor
    }
    
    class TargetedMisclassification {
        -target_classes: Tensor
        +__call__(perturbed, outputs) -> boolean tensor
    }
    
    Criterion <|-- _And
    Criterion <|-- Misclassification
    Criterion <|-- TargetedMisclassification
```

Sources: [foolbox/criteria.py:55-76](), [foolbox/criteria.py:79-93](), [foolbox/criteria.py:96-118](), [foolbox/criteria.py:121-143]()

The criteria system provides ways to define when an adversarial example is successful:
- **Criterion**: Abstract base class for criteria
- **Misclassification**: Considers inputs adversarial when the predicted class differs from the label
- **TargetedMisclassification**: Considers inputs adversarial when the predicted class matches a target class
- Criteria can be combined using a logical AND (criterion1 & criterion2)

### 4. Distance Metrics

Distance metrics measure the perturbation magnitude between original and adversarial examples.

```mermaid
classDiagram
    class Distance {
        <<abstract>>
        +__call__(reference, perturbed) -> Tensor
        +clip_perturbation(references, perturbed, epsilon) -> Tensor
    }
    
    class LpDistance {
        -p: float
        +__call__(references, perturbed) -> Tensor
        +clip_perturbation(references, perturbed, epsilon) -> Tensor
    }
    
    Distance <|-- LpDistance
    
    note for LpDistance "Implementations:\nl0, l1, l2, linf"
```

Sources: [foolbox/distances.py:12-19](), [foolbox/distances.py:22-71](), [foolbox/distances.py:74-77]()

The distance metrics system provides:
- **Distance**: Abstract base class for distance metrics
- **LpDistance**: Implementation for Lp norms
- Specific implementations for common norms (L0, L1, L2, L∞)

## Workflow

### Attack Execution Workflow

```mermaid
sequenceDiagram
    participant User
    participant Attack
    participant Model
    participant Criterion
    participant Distance
    
    User->>Attack: Create attack instance
    User->>Attack: __call__(model, inputs, criterion, epsilons)
    
    Note over Attack: Process inputs
    Attack->>Attack: Verify input bounds
    Attack->>Attack: Process criterion
    
    loop For each epsilon
        alt MinimizationAttack
            Attack->>Attack: run(model, inputs, criterion, early_stop)
            Attack->>Distance: clip_perturbation(inputs, perturbed, epsilon)
        else FixedEpsilonAttack
            Attack->>Attack: run(model, inputs, criterion, epsilon)
            Attack->>Distance: clip_perturbation(inputs, perturbed, epsilon)
        end
        
        Attack->>Model: __call__(perturbed)
        Model-->>Attack: outputs
        Attack->>Criterion: __call__(perturbed, outputs)
        Criterion-->>Attack: is_adversarial
    end
    
    Attack-->>User: Return perturbed inputs & success status
```

Sources: [foolbox/attacks/base.py:384-440](), [foolbox/attacks/base.py:244-335]()

The typical workflow for executing an attack:
1. User creates an attack instance and calls it with a model, inputs, criterion, and epsilons
2. The attack verifies inputs and processes the criterion
3. For each epsilon (perturbation limit):
   - For MinimizationAttack: Run the attack with early stopping
   - For FixedEpsilonAttack: Run the attack with fixed epsilon
   - Clip perturbations to ensure they respect the epsilon bound
   - Forward pass through the model with perturbed inputs
   - Check if the perturbed inputs are adversarial using the criterion
4. Return the perturbed inputs and success status

## Framework Integration

Foolbox integrates with multiple deep learning frameworks through its model wrappers:

| Framework | Model Class | Device Handling | Data Format |
|-----------|-------------|----------------|-------------|
| PyTorch | PyTorchModel | Uses PyTorch's device abstraction | "channels_first" |
| TensorFlow | TensorFlowModel | Uses TensorFlow's device abstraction | From TF backend |
| JAX | JAXModel | Uses JAX's device abstraction | Framework specific |
| NumPy | NumPyModel | CPU only | Framework specific |

Sources: [foolbox/models/pytorch.py:20-57](), [foolbox/models/tensorflow.py:19-45]()

All model wrappers share the same interface defined by the `Model` abstract class, which enables Foolbox to work seamlessly with different frameworks.

## Dependencies

Foolbox's architecture is built on several key dependencies:

1. **EagerPy**: Used to provide a unified interface to tensor operations across different frameworks
2. **NumPy/SciPy**: For mathematical operations
3. **Framework-specific libraries**: Optional dependencies based on which frameworks the user wants to use (PyTorch, TensorFlow, JAX)

Sources: [setup.py:19-27]()

## Summary

Foolbox's architecture is modular and extensible, with clear abstractions for models, attacks, criteria, and distance metrics. This design allows:

1. **Framework Agnosticism**: Works natively with PyTorch, TensorFlow, JAX, and NumPy
2. **Extensibility**: Easy to add new attacks, criteria, or model wrappers
3. **Unified Interface**: Consistent API regardless of the underlying framework
4. **Performance**: Native execution in each framework without conversions

The architecture uses composition and inheritance to provide a flexible system that can adapt to different use cases while maintaining a consistent interface.

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.rst](README.rst)
- [foolbox/VERSION](foolbox/VERSION)
- [foolbox/__init__.py](foolbox/__init__.py)
- [foolbox/attacks/base.py](foolbox/attacks/base.py)
- [foolbox/criteria.py](foolbox/criteria.py)
- [foolbox/distances.py](foolbox/distances.py)
- [foolbox/models/base.py](foolbox/models/base.py)
- [foolbox/models/pytorch.py](foolbox/models/pytorch.py)
- [foolbox/models/tensorflow.py](foolbox/models/tensorflow.py)
- [setup.py](setup.py)

</details>



This page provides an overview of the fundamental abstractions and concepts in Foolbox, a library for adversarial attacks on machine learning models. Here, we'll cover the core components that form the foundation of the library. For detailed information about specific components, see their dedicated pages: [Models](#2.1), [Attacks](#2.2), [Criteria](#2.3), and [Distance Metrics](#2.4).

## Overview

Foolbox is designed around four main abstractions that work together to create and evaluate adversarial examples:

1. **Models** - Wrappers around machine learning models from various frameworks
2. **Attacks** - Algorithms that generate adversarial examples
3. **Criteria** - Definitions of what constitutes a successful adversarial example
4. **Distance Metrics** - Methods to measure the size of perturbations

These components interact to provide a flexible, framework-agnostic system for creating adversarial examples and benchmarking model robustness.

## Component Interactions

### Foolbox Component Relationships

```mermaid
graph TD
    A["Attack"] -->|"uses"| M["Model"]
    A -->|"applies"| D["Distance Metric"]
    A -->|"evaluates with"| C["Criterion"]
    
    A -->|"creates"| AE["Adversarial Examples"]
    
    subgraph "Attack Hierarchy"
        A --> AWD["AttackWithDistance"]
        AWD --> FEA["FixedEpsilonAttack"]
        AWD --> MA["MinimizationAttack"]
    end
    
    subgraph "Model Hierarchy"
        M --> MWP["ModelWithPreprocessing"]
        MWP --> PM["PyTorchModel"]
        MWP --> TM["TensorFlowModel"]
        MWP --> JM["JAXModel"]
        MWP --> NM["NumPyModel"]
    end
    
    subgraph "Criterion Types"
        C --> MC["Misclassification"]
        C --> TMC["TargetedMisclassification"]
    end
    
    subgraph "Distance Types"
        D --> LD["LpDistance"]
        LD --> L0["L0 Distance"]
        LD --> L1["L1 Distance"]
        LD --> L2["L2 Distance"]
        LD --> LINF["Linf Distance"]
    end
```

Sources: [foolbox/__init__.py:17-40](), [foolbox/attacks/base.py:24-66](), [foolbox/models/base.py:14-29](), [foolbox/criteria.py:55-143](), [foolbox/distances.py:12-77]()

## Typical Workflow

### Foolbox Attack Workflow

```mermaid
sequenceDiagram
    participant User
    participant Attack as "Attack"
    participant Model as "Model"
    participant Criterion as "Criterion"
    participant Distance as "Distance"
    
    User->>Attack: Create attack (e.g., LinfPGD)
    User->>Model: Create model wrapper (e.g., PyTorchModel)
    User->>Attack: attack(model, inputs, criterion, epsilons)
    
    Attack->>Model: Forward pass with inputs
    Model-->>Attack: Predictions
    
    loop For each epsilon
        Attack->>Attack: Generate perturbation
        Attack->>Model: Forward pass with perturbed inputs
        Model-->>Attack: Predictions for perturbed inputs
        Attack->>Criterion: Check if adversarial
        Criterion-->>Attack: Success/failure status
        Attack->>Distance: Measure perturbation
        Distance-->>Attack: Perturbation size
    end
    
    Attack-->>User: Return original & adversarial examples, success flags
```

Sources: [foolbox/attacks/base.py:121-198](), [foolbox/attacks/base.py:243-335](), [foolbox/attacks/base.py:384-440]()

## Model Abstraction

Models in Foolbox serve as wrappers around machine learning models from different frameworks (PyTorch, TensorFlow, JAX, NumPy). They provide a consistent interface regardless of the underlying framework.

Key aspects of the model abstraction:

- **Framework Independence**: The `Model` base class defines a common interface for all frameworks
- **Preprocessing**: Most models are instantiated with `ModelWithPreprocessing` which handles normalization and other transformations
- **Bounds Handling**: Models track input bounds and can transform between different bounds

### Model Class Hierarchy

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +bounds: Bounds
        +__call__(inputs)
        +transform_bounds(bounds)
    }
    
    class ModelWithPreprocessing {
        -_model
        -_bounds
        -_preprocess_args
        +__call__(inputs)
        +transform_bounds(bounds)
        -_preprocess(inputs)
    }
    
    class PyTorchModel {
        +data_format = "channels_first"
    }
    
    class TensorFlowModel {
        +data_format from backend
    }
    
    class JAXModel {
        +data_format
    }
    
    class NumPyModel {
        +data_format
    }
    
    Model <|-- ModelWithPreprocessing
    Model <|-- TransformBoundsWrapper
    ModelWithPreprocessing <|-- PyTorchModel
    ModelWithPreprocessing <|-- TensorFlowModel
    ModelWithPreprocessing <|-- JAXModel
    ModelWithPreprocessing <|-- NumPyModel
```

Sources: [foolbox/models/base.py:14-204](), [foolbox/models/pytorch.py:20-57](), [foolbox/models/tensorflow.py:19-46]()

### Model Usage

Creating a model wrapper typically involves:

1. Instantiating a framework-specific wrapper class
2. Providing the model, input bounds, and optional preprocessing parameters
3. Using the wrapped model with attacks

Example pattern:
```python
fmodel = fb.PyTorchModel(model, bounds=(0, 1))
```

Sources: [README.rst:63-64]()

## Attack Abstraction

Attacks are algorithms that generate adversarial examples. Foolbox provides a wide range of attacks through a unified interface.

Key aspects of the attack abstraction:

- **Hierarchical Design**: Multiple base classes for different types of attacks
- **Framework Agnosticism**: Attacks work with any model that implements the `Model` interface
- **Distance Integration**: Most attacks consider perturbation constraints based on distance metrics

### Attack Class Hierarchy

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, epsilons)
        +repeat(times)
    }
    
    class AttackWithDistance {
        <<abstract>>
        +distance: Distance
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
    }
    
    class Repeated {
        -attack: AttackWithDistance
        -times: int
        +__call__(model, inputs, criterion, epsilons)
    }
    
    Attack <|-- AttackWithDistance
    AttackWithDistance <|-- FixedEpsilonAttack
    AttackWithDistance <|-- MinimizationAttack
    AttackWithDistance <|-- Repeated
```

Sources: [foolbox/attacks/base.py:24-202](), [foolbox/attacks/base.py:204-336](), [foolbox/attacks/base.py:338-457]()

### Attack Types

Foolbox implements several categories of attacks:

1. **Fixed Epsilon Attacks**: Generate adversarial examples with a fixed perturbation size
   - Example: Fast Gradient Sign Method (FGSM)

2. **Minimization Attacks**: Try to find adversarial examples with minimal perturbation
   - Example: Carlini & Wagner attack

3. **Gradient-Based Attacks**: Use gradient information to find adversarial examples
   - Example: Projected Gradient Descent (PGD)

4. **Decision-Based Attacks**: Only use the model's final decision (predicted class)
   - Example: Boundary Attack

Sources: [foolbox/attacks/base.py:204-217](), [foolbox/attacks/base.py:338-356]()

## Criterion Abstraction

Criteria define what constitutes a successful adversarial example. They typically check if the model's prediction on a perturbed input meets certain conditions.

Key aspects of the criterion abstraction:

- **Boolean Output**: Returns a boolean tensor indicating which inputs are adversarial
- **Composability**: Criteria can be combined using logical operators
- **Framework Agnosticism**: Work with tensors from any framework through EagerPy

### Criterion Class Hierarchy

```mermaid
classDiagram
    class Criterion {
        <<abstract>>
        +__call__(perturbed, outputs): bool tensor
        +__and__(other): Criterion
    }
    
    class Misclassification {
        -labels
        +__call__(perturbed, outputs): bool tensor
    }
    
    class TargetedMisclassification {
        -target_classes
        +__call__(perturbed, outputs): bool tensor
    }
    
    class _And {
        -a: Criterion
        -b: Criterion
        +__call__(perturbed, outputs): bool tensor
    }
    
    Criterion <|-- Misclassification
    Criterion <|-- TargetedMisclassification
    Criterion <|-- _And
```

Sources: [foolbox/criteria.py:55-143]()

### Common Criteria

1. **Misclassification**: Considers inputs adversarial if the model's prediction differs from the true label
2. **TargetedMisclassification**: Considers inputs adversarial if the model predicts a specific target class

Example usage:
```python
# Untargeted attack
criterion = fb.criteria.Misclassification(labels)

# Targeted attack
criterion = fb.criteria.TargetedMisclassification(target_classes)

# Combined criteria
criterion = criterion1 & criterion2
```

Sources: [foolbox/criteria.py:96-143]()

## Distance Metric Abstraction

Distance metrics measure the size of perturbations between original and adversarial inputs. They are used to constrain attacks and evaluate their effectiveness.

Key aspects of the distance abstraction:

- **Measurement**: Calculate distances between original and perturbed inputs
- **Clipping**: Enforce maximum perturbation constraints
- **Variety**: Support for different norms (L0, L1, L2, Linf)

### Distance Class Hierarchy

```mermaid
classDiagram
    class Distance {
        <<abstract>>
        +__call__(reference, perturbed)
        +clip_perturbation(references, perturbed, epsilon)
    }
    
    class LpDistance {
        -p: float
        +__call__(references, perturbed)
        +clip_perturbation(references, perturbed, epsilon)
    }
    
    Distance <|-- LpDistance
```

Sources: [foolbox/distances.py:12-77]()

### Common Distance Metrics

Foolbox provides the following distance metrics:

| Name | Description | Mathematical Form |
|------|-------------|------------------|
| L0   | Counts number of modified elements | ‖x - y‖₀ |
| L1   | Sum of absolute differences | ‖x - y‖₁ |
| L2   | Euclidean distance | ‖x - y‖₂ |
| Linf | Maximum absolute difference | ‖x - y‖∞ |

These metrics are available as pre-instantiated objects:
```python
fb.distances.l0    # L0 distance
fb.distances.l1    # L1 distance
fb.distances.l2    # L2 distance
fb.distances.linf  # Linf distance
```

Sources: [foolbox/distances.py:22-71](), [foolbox/distances.py:74-77]()

## Integration Example

The following diagram shows how all components work together in a typical adversarial attack:

### Complete Foolbox Attack Flow

```mermaid
flowchart TD
    subgraph "User Setup"
        UM["User ML Model"] -->|"wrap"| FBM["fb.PyTorchModel"]
        L["Labels"] -->|"create"| MC["fb.Misclassification"]
        A["Attack Parameters"] -->|"configure"| FBPA["fb.attacks.PGD"]
    end
    
    subgraph "Attack Execution"
        FBPA -->|"__call__"| AC["attack(model, inputs, criterion, epsilons)"]
        FBM -->|"forward"| AC
        MC -->|"evaluate"| AC
        
        AC -->|"generate"| PE["Perturbed Examples"]
        
        PE -->|"check"| IS["Is Adversarial?"]
        PE -->|"measure"| DS["Distance"]
        
        IS -->|"store results"| R["Results"]
        DS -->|"constrain"| PE
    end
    
    subgraph "Results"
        R --> XP["Raw Perturbations"]
        R --> XPC["Clipped Perturbations"]
        R --> S["Success Flags"]
    end
```

Sources: [README.rst:59-69](), [foolbox/attacks/base.py:243-336](), [foolbox/attacks/base.py:383-440]()

## Conclusion

The core concepts of Foolbox—Models, Attacks, Criteria, and Distance Metrics—provide a flexible framework for creating and evaluating adversarial examples. These abstractions work together to enable:

1. Framework-agnostic adversarial attacks
2. Standardized evaluation of model robustness
3. Easy comparison between different attack methods
4. Customizable adversarial criteria and distance constraints

For more detailed information about each concept, see the dedicated pages: [Models](#2.1), [Attacks](#2.2), [Criteria](#2.3), and [Distance Metrics](#2.4).

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/zoo/mnist/foolbox_model.py](examples/zoo/mnist/foolbox_model.py)
- [examples/zoo/mnist/mnist_cnn.pth](examples/zoo/mnist/mnist_cnn.pth)
- [foolbox/attacks/gen_attack_utils.py](foolbox/attacks/gen_attack_utils.py)
- [foolbox/models/base.py](foolbox/models/base.py)
- [foolbox/models/jax.py](foolbox/models/jax.py)
- [foolbox/models/numpy.py](foolbox/models/numpy.py)
- [foolbox/models/pytorch.py](foolbox/models/pytorch.py)
- [foolbox/models/tensorflow.py](foolbox/models/tensorflow.py)
- [foolbox/tensorboard.py](foolbox/tensorboard.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

The Models system in Foolbox provides a framework-agnostic abstraction layer for working with machine learning models from different deep learning libraries. It enables Foolbox's adversarial attack algorithms to work consistently across PyTorch, TensorFlow, JAX, and NumPy-based models through a unified interface. This document covers the model abstraction classes, framework-specific implementations, input bounds handling, and preprocessing capabilities.

For information about using these models with attacks, see [Attacks](#2.2).

## Model System Architecture

### Model Hierarchy

```mermaid
classDiagram
    class "Model" {
        <<abstract>>
        +bounds property
        +__call__(inputs)
        +transform_bounds(bounds)
    }
    
    class "ModelWithPreprocessing" {
        -_model
        -_bounds
        -_dummy
        -_preprocess_args
        +__call__(inputs)
        +transform_bounds(bounds)
        -_preprocess(inputs)
        -_process_preprocessing()
    }
    
    class "TransformBoundsWrapper" {
        -_model
        -_bounds
        +__call__(inputs)
        +transform_bounds(bounds)
        -_preprocess(inputs)
    }
    
    class "PyTorchModel" {
        +__init__(model, bounds, device, preprocessing)
        +data_format = "channels_first"
    }
    
    class "TensorFlowModel" {
        +__init__(model, bounds, device, preprocessing)
        +data_format from backend
    }
    
    class "JAXModel" {
        +__init__(model, bounds, preprocessing, data_format)
        +data_format property
    }
    
    class "NumPyModel" {
        +__init__(model, bounds, data_format)
        +data_format property
    }
    
    "Model" <|-- "ModelWithPreprocessing"
    "Model" <|-- "TransformBoundsWrapper"
    "ModelWithPreprocessing" <|-- "PyTorchModel"
    "ModelWithPreprocessing" <|-- "TensorFlowModel"
    "ModelWithPreprocessing" <|-- "JAXModel"
    "Model" <|-- "NumPyModel"
```

Sources: [foolbox/models/base.py:14-204](), [foolbox/models/pytorch.py:20-57](), [foolbox/models/tensorflow.py:19-45](), [foolbox/models/jax.py:9-27](), [foolbox/models/numpy.py:13-42]()

### Framework Integration

```mermaid
flowchart TD
    subgraph "Foolbox Model System"
        M["Model Abstract Base Class"]
        MP["ModelWithPreprocessing"]
        TBW["TransformBoundsWrapper"]
        
        M --> MP
        M --> TBW
    end
    
    subgraph "Framework-Specific Implementations"
        PT["PyTorchModel"]
        TF["TensorFlowModel"]
        JX["JAXModel"]
        NP["NumPyModel"]
    end
    
    MP --> PT
    MP --> TF
    MP --> JX
    M --> NP
    
    subgraph "External ML Frameworks"
        PT_F["torch.nn.Module"]
        TF_F["tf.keras.Model / tf function"]
        JX_F["JAX function"]
        NP_F["NumPy function"]
    end
    
    PT --> PT_F
    TF --> TF_F
    JX --> JX_F
    NP --> NP_F
    
    subgraph "Input/Output Management"
        EP["EagerPy Tensor Abstraction"]
        PRE["Preprocessing Pipeline"]
        BND["Bounds Handling"]
    end
    
    PT --> EP
    TF --> EP
    JX --> EP
    NP --> EP
    
    MP --> PRE
    MP --> BND
    TBW --> BND
```

Sources: [foolbox/models/base.py:14-204](), [foolbox/models/pytorch.py:20-57](), [foolbox/models/tensorflow.py:19-45](), [foolbox/models/jax.py:9-27](), [foolbox/models/numpy.py:13-42]()

## Core Model Classes

### Model Abstract Base Class

The `Model` abstract base class defines the essential interface for all model wrappers in Foolbox:

1. **`bounds` property (abstract)**: Returns the input bounds of the model as a `Bounds` object containing minimum and maximum values
2. **`__call__` method (abstract)**: Passes inputs through the model and returns the model's output
3. **`transform_bounds` method**: Returns a new model with transformed input bounds, implemented by default as a `TransformBoundsWrapper`

```python
class Model(ABC):
    @property
    @abstractmethod
    def bounds(self) -> Bounds:
        ...

    @abstractmethod
    def __call__(self, inputs: T) -> T:
        """Passes inputs through the model and returns the model's output"""
        ...

    def transform_bounds(self, bounds: BoundsInput) -> "Model":
        """Returns a new model with the desired bounds and updates the preprocessing accordingly"""
        return TransformBoundsWrapper(self, bounds)
```

Sources: [foolbox/models/base.py:14-28]()

### TransformBoundsWrapper

`TransformBoundsWrapper` is a model wrapper that transforms input bounds:

1. **Constructor**: Accepts a model and desired bounds
2. **`bounds` property**: Returns the transformed bounds
3. **`__call__` method**: Transforms inputs to match the wrapped model's bounds, runs the model, then returns the output
4. **`transform_bounds` method**: Creates a new wrapper with new bounds or modifies the current one if `inplace=True`
5. **`_preprocess` method**: Scales inputs from the wrapper's bounds to the original model's bounds

This class allows Foolbox to seamlessly work with models that expect different input ranges (e.g., [0,1] vs [0,255]).

Sources: [foolbox/models/base.py:31-69](), [tests/test_models.py:94-181]()

### ModelWithPreprocessing

`ModelWithPreprocessing` extends the `Model` class with preprocessing capabilities:

1. **Constructor**: Accepts a model, bounds, a dummy tensor for the framework, and preprocessing parameters
2. **`bounds` property**: Returns the model's input bounds
3. **`dummy` property**: Returns the dummy tensor used for framework operations
4. **`__call__` method**: Preprocesses inputs, passes them through the model, and returns results
5. **`transform_bounds` method**: Returns a new model with transformed bounds, updating preprocessing parameters
6. **`_preprocess` method**: Applies preprocessing operations (axis flipping, mean subtraction, std division)
7. **`_process_preprocessing` method**: Processes preprocessing arguments into a consistent format

This class handles normalization and other preprocessing steps commonly needed for neural networks.

Sources: [foolbox/models/base.py:72-204](), [tests/test_models.py:94-137](), [tests/test_models.py:184-236]()

## Framework-Specific Models

### PyTorchModel

`PyTorchModel` wraps PyTorch models with Foolbox's model interface:

1. **Constructor**: Takes a PyTorch model (`torch.nn.Module`), bounds, device, and optional preprocessing
2. **Model validation**: Verifies the input is a proper PyTorch module
3. **Training mode check**: Warns if the model is in training mode
4. **Device handling**: Moves the model to the specified device (defaults to CUDA if available)
5. **Gradient management**: Ensures outputs only require gradients if inputs do

```python
fmodel = fb.PyTorchModel(
    model=pytorch_model,  # torch.nn.Module
    bounds=(0, 1),        # input range
    preprocessing=dict(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
    device="cuda:0"       # optional device specification
)
```

Sources: [foolbox/models/pytorch.py:20-57](), [tests/test_models.py:46-75](), [examples/zoo/mnist/foolbox_model.py:9-28]()

### TensorFlowModel

`TensorFlowModel` wraps TensorFlow models:

1. **Constructor**: Takes a TensorFlow model, bounds, device, and optional preprocessing
2. **Eager mode check**: Ensures TensorFlow is running in eager execution mode
3. **Device handling**: Uses the specified device or selects GPU if available
4. **Data format property**: Returns the data format from TensorFlow's backend

Sources: [foolbox/models/tensorflow.py:19-45]()

### JAXModel

`JAXModel` wraps JAX functions as Foolbox models:

1. **Constructor**: Takes a JAX model function, bounds, preprocessing, and optional data format
2. **Data format handling**: Explicitly requires a data format specification (`channels_first` or `channels_last`)

Sources: [foolbox/models/jax.py:9-27](), [tests/test_models.py:78-91]()

### NumPyModel

`NumPyModel` wraps NumPy-based models:

1. **Constructor**: Takes a callable model, bounds, and optional data format
2. **`__call__` method**: Converts inputs to NumPy arrays, passes them through the model, and converts outputs back
3. **Data format validation**: Ensures data format is valid when specified

Sources: [foolbox/models/numpy.py:13-42]()

## Model Bounds and Preprocessing

### Bounds Handling

Models in Foolbox require explicit input bounds that define the valid range of pixel values:

| Common Bounds | Description |
|---------------|-------------|
| `(0, 1)`      | Normalized image inputs in [0,1] range |
| `(-1, 1)`     | Normalized image inputs in [-1,1] range |
| `(0, 255)`    | Raw 8-bit pixel values |

Bounds are essential for adversarial attacks to properly constrain perturbations.

Sources: [foolbox/models/base.py:14-28](), [tests/test_models.py:12-16](), [tests/test_models.py:94-181]()

### Preprocessing Operations

Foolbox supports standard preprocessing operations through the `preprocessing` parameter:

| Operation    | Description | Example |
|--------------|-------------|---------|
| `mean`       | Values subtracted from input | `dict(mean=[0.5, 0.5, 0.5])` |
| `std`        | Values input is divided by | `dict(std=[0.5, 0.5, 0.5])` |
| `axis`       | Axis for channel-wise normalization | `dict(axis=-3)` |
| `flip_axis`  | Axis to flip (e.g., RGB/BGR conversion) | `dict(flip_axis=-3)` |

When combined with bounds handling, preprocessing allows Foolbox to work with models that expect differently normalized inputs.

Sources: [foolbox/models/base.py:145-157](), [foolbox/models/base.py:159-203](), [tests/test_models.py:184-236](), [examples/zoo/mnist/foolbox_model.py:9-28]()

### Transforming Bounds

The `transform_bounds` method allows changing a model's input bounds:

```python
# Original model with bounds (0, 1)
fmodel = fb.PyTorchModel(model, bounds=(0, 1))

# Transform to a model accepting (0, 255) input range
fmodel_255 = fmodel.transform_bounds((0, 255))

# Can also transform bounds in-place (ModelWithPreprocessing only)
fmodel.transform_bounds((0, 255), inplace=True)
```

This functionality enables working with inputs in different ranges while preserving the model's behavior.

Sources: [foolbox/models/base.py:25-28](), [foolbox/models/base.py:31-65](), [foolbox/models/base.py:105-145](), [tests/test_models.py:94-181]()

## Integration with Attack System

Models provide the necessary interface for Foolbox's attack algorithms:

1. **Bounds information**: Needed to constrain adversarial perturbations
2. **Consistent API**: Allows attacks to work across different frameworks
3. **Preprocessing handling**: Ensures attacks operate in the right input space
4. **Gradient access**: Framework-specific implementations maintain gradient flow for gradient-based attacks

Models can be used directly with attacks:

```python
# Create a model
fmodel = fb.PyTorchModel(model, bounds=(0, 1))

# Create and run an attack
attack = fb.attacks.LinfPGD()
adversarial = attack(fmodel, images, labels, epsilons=0.03)
```

Sources: [tests/test_models.py:20-43]()

## Data Format Handling

Models handle different data formats for image data:

1. **`data_format` property**: Returns the model's data format (`channels_first` or `channels_last`)
2. **Framework defaults**:
   - PyTorch defaults to `channels_first` (NCHW)
   - TensorFlow uses the current Keras backend setting
   - JAX and NumPy require explicit specification

This property is used by attacks to properly manipulate input dimensions.

Sources: [foolbox/models/pytorch.py:56](), [foolbox/models/tensorflow.py:41-45](), [foolbox/models/jax.py:21-27](), [foolbox/models/numpy.py:36-42](), [foolbox/attacks/gen_attack_utils.py:134-207](), [tests/test_utils.py:19-63]()

---

# Page: Attacks

# Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/attacks.rst](docs/modules/attacks.rst)
- [foolbox/attacks/__init__.py](foolbox/attacks/__init__.py)
- [foolbox/attacks/base.py](foolbox/attacks/base.py)
- [foolbox/attacks/basic_iterative_method.py](foolbox/attacks/basic_iterative_method.py)
- [foolbox/attacks/carlini_wagner.py](foolbox/attacks/carlini_wagner.py)
- [foolbox/attacks/gradient_descent_base.py](foolbox/attacks/gradient_descent_base.py)
- [foolbox/attacks/projected_gradient_descent.py](foolbox/attacks/projected_gradient_descent.py)
- [foolbox/criteria.py](foolbox/criteria.py)
- [foolbox/distances.py](foolbox/distances.py)

</details>



The Attacks system in Foolbox provides a flexible framework for implementing and running adversarial attacks against neural network models. Adversarial attacks generate perturbed inputs (adversarial examples) designed to cause misclassification while remaining visually similar to the original inputs. This page details the attack architecture, workflow, and categories available in Foolbox.

For information about the models that can be attacked, see [Models](#2.1). For details on how to determine what constitutes a successful attack, see [Criteria](#2.3). For measuring the size of perturbations, see [Distance Metrics](#2.4).

## Attack System Architecture

The attack system is built around a hierarchical class structure designed for flexibility and extensibility, allowing for both standard attacks and custom implementations.

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, epsilons)
        +repeat(times)
    }
    
    class AttackWithDistance {
        <<abstract>>
        +distance
        +repeat(times)
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
        +__call__(model, inputs, criterion, epsilons)
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
        +__call__(model, inputs, criterion, epsilons)
    }
    
    class Repeated {
        +attack
        +times
        +__call__(model, inputs, criterion, epsilons)
    }
    
    class FlexibleDistanceMinimizationAttack {
        +distance
        +run(model, inputs, criterion, early_stop)
    }
    
    Attack <|-- AttackWithDistance
    AttackWithDistance <|-- MinimizationAttack
    AttackWithDistance <|-- FixedEpsilonAttack
    AttackWithDistance <|-- Repeated
    MinimizationAttack <|-- FlexibleDistanceMinimizationAttack
```

Sources: [foolbox/attacks/base.py:24-456]()

### Base Attack Interface

The abstract `Attack` class defines the core interface that all attack implementations must follow:

```python
class Attack(ABC):
    @abstractmethod
    def __call__(self, model, inputs, criterion, *, epsilons, **kwargs):
        ...
    
    @abstractmethod
    def repeat(self, times: int) -> "Attack":
        ...
```

Key concepts:

1. **`__call__` method**: Takes a model, inputs, criterion, and epsilons parameters. Returns perturbed inputs, clipped perturbed inputs within the epsilon constraint, and a tensor indicating which examples were successfully attacked.

2. **`repeat` method**: Creates a new attack that repeats the current attack multiple times and returns the best result.

3. **`epsilons` parameter**: Can be a single value or a sequence of values:
   - A float value means "find adversarials with perturbation size at most epsilon"
   - None means "find adversarials with smallest possible perturbation"

Sources: [foolbox/attacks/base.py:24-66]()

### Attack Types

Foolbox provides two main types of attacks:

1. **FixedEpsilonAttack**: These attacks try to find adversarial examples with perturbations bounded by a specified epsilon value. They implement a `run` method that takes an epsilon parameter.

2. **MinimizationAttack**: These attacks aim to find adversarial examples with minimal perturbation size. They implement a `run` method that takes an optional early_stop parameter.

Sources: [foolbox/attacks/base.py:204-440]()

## Attack Workflow

The typical workflow for running an attack follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Attack
    participant Model
    participant Criterion
    
    User->>Attack: Create attack instance
    User->>Attack: attack(model, inputs, criterion, epsilons)
    
    alt FixedEpsilonAttack
        Attack->>Attack: For each epsilon
        Attack->>Attack: run(model, inputs, criterion, epsilon)
        Attack->>Attack: Clip perturbation to epsilon
    else MinimizationAttack
        Attack->>Attack: run(model, inputs, criterion, early_stop)
        Attack->>Attack: For each epsilon
        Attack->>Attack: Clip perturbation if epsilon is not None
    end
    
    Attack->>Model: Forward pass with perturbed inputs
    Model-->>Attack: Predictions
    Attack->>Criterion: Check if adversarial
    Criterion-->>Attack: Adversarial status (boolean)
    
    Attack-->>User: Return (raw perturbed, clipped perturbed, success)
```

Sources: [foolbox/attacks/base.py:204-440](), [foolbox/attacks/base.py:459-465]()

### Running Attacks

Attacks are typically run using the `__call__` method:

```python
attack = SomeAttack()
raw_advs, clipped_advs, success = attack(model, images, labels, epsilons=0.03)
```

For `MinimizationAttack` subclasses, when multiple epsilons are provided, the attack runs once to find the minimal perturbation, then clips the result to each epsilon. For `FixedEpsilonAttack` subclasses, the attack runs separately for each epsilon.

Sources: [foolbox/attacks/base.py:219-335](), [foolbox/attacks/base.py:359-440]()

## Attack Categories

Foolbox implements a wide range of attacks, which can be categorized by their approach:

### Gradient-Based Attacks

These attacks use gradient information from the model to craft adversarial examples:

| Attack | Description | Distance | Key Parameters |
| ------ | ----------- | -------- | -------------- |
| FGSM (`LinfFastGradientAttack`) | Fast Gradient Sign Method | L∞ | `epsilon`, `random_start` |
| PGD (`LinfProjectedGradientDescentAttack`) | Projected Gradient Descent | L∞ | `steps`, `rel_stepsize`, `random_start` |
| C&W (`L2CarliniWagnerAttack`) | Carlini & Wagner Attack | L2 | `binary_search_steps`, `steps`, `confidence` |
| DDN (`DDNAttack`) | Decoupled Direction and Norm Attack | L2 | `steps`, `gamma` |

Foolbox provides variants of many gradient-based attacks for different norms (L1, L2, L∞) and optimization methods (e.g., Adam variants).

Sources: [foolbox/attacks/__init__.py:7-14](), [foolbox/attacks/__init__.py:15-21](), [foolbox/attacks/__init__.py:28-32](), [foolbox/attacks/carlini_wagner.py:27-199](), [foolbox/attacks/projected_gradient_descent.py:9-219]()

### Decision-Based Attacks

These attacks only use the final decision (predicted class) of the model, not gradients or confidence scores:

| Attack | Description | Distance |
| ------ | ----------- | -------- |
| `BoundaryAttack` | Starts from adversarial example and minimizes distance | L2 |
| `HopSkipJumpAttack` | Improved version of Boundary Attack | L2 |
| `SpatialAttack` | Uses translation and rotation transformations | - |

Sources: [foolbox/attacks/__init__.py:63-64]()

### Noise-Based Attacks

These attacks add different types of noise to the input:

| Attack | Description | Distance |
| ------ | ----------- | -------- |
| `L2AdditiveGaussianNoiseAttack` | Adds Gaussian noise | L2 |
| `L2AdditiveUniformNoiseAttack` | Adds uniform noise | L2 |
| `SaltAndPepperNoiseAttack` | Adds salt and pepper noise | L0 |

Sources: [foolbox/attacks/__init__.py:33-44](), [foolbox/attacks/__init__.py:59]()

### Other Attacks

Foolbox includes other specialized attacks:

| Attack | Description |
| ------ | ----------- |
| `L2ContrastReductionAttack` | Reduces contrast of the image |
| `BinarizationRefinementAttack` | Targeted at binarized networks |
| `InversionAttack` | Simple attack that inverts the image |
| `GaussianBlurAttack` | Blurs the image using Gaussian kernel |

Sources: [foolbox/attacks/__init__.py:4](), [foolbox/attacks/__init__.py:48](), [foolbox/attacks/__init__.py:56]()

## Implementing Custom Attacks

Custom attacks can be implemented by extending either `FixedEpsilonAttack` or `MinimizationAttack`:

### Implementing a FixedEpsilonAttack

```python
class MyFixedEpsilonAttack(FixedEpsilonAttack):
    distance = l2  # Define the distance metric
    
    def run(self, model, inputs, criterion, *, epsilon, **kwargs):
        # Implement attack logic here
        # Return perturbed inputs
```

### Implementing a MinimizationAttack

```python
class MyMinimizationAttack(MinimizationAttack):
    distance = l2  # Define the distance metric
    
    def run(self, model, inputs, criterion, *, early_stop=None, **kwargs):
        # Implement attack logic to find minimal perturbation
        # Return perturbed inputs
```

Sources: [foolbox/attacks/base.py:204-217](), [foolbox/attacks/base.py:338-356]()

## Gradient-Descent-Based Attack Framework

Many attacks in Foolbox are based on gradient descent. The library provides base classes for implementing such attacks:

```mermaid
classDiagram
    class BaseGradientDescent {
        <<abstract>>
        +rel_stepsize
        +abs_stepsize
        +steps
        +random_start
        +run(model, inputs, criterion, epsilon)
        +get_loss_fn(model, labels)
        +get_optimizer(x, stepsize)
        +value_and_grad(loss_fn, x)
    }
    
    class L1BaseGradientDescent {
        +get_random_start(x0, epsilon)
        +normalize(gradients, x, bounds)
        +project(x, x0, epsilon)
    }
    
    class L2BaseGradientDescent {
        +get_random_start(x0, epsilon)
        +normalize(gradients, x, bounds)
        +project(x, x0, epsilon)
    }
    
    class LinfBaseGradientDescent {
        +get_random_start(x0, epsilon)
        +normalize(gradients, x, bounds)
        +project(x, x0, epsilon)
    }
    
    class Optimizer {
        <<abstract>>
        +__call__(gradient)
    }
    
    class GDOptimizer {
        +stepsize
        +__call__(gradient)
    }
    
    class AdamOptimizer {
        +stepsize
        +beta1
        +beta2
        +epsilon
        +m
        +v
        +t
        +__call__(gradient)
    }
    
    BaseGradientDescent <|-- L1BaseGradientDescent
    BaseGradientDescent <|-- L2BaseGradientDescent
    BaseGradientDescent <|-- LinfBaseGradientDescent
    Optimizer <|-- GDOptimizer
    Optimizer <|-- AdamOptimizer
    BaseGradientDescent ..> Optimizer : uses
```

This framework provides implementations for common components of gradient-based attacks:

1. **Loss function**: Computes the loss to be maximized/minimized
2. **Optimizer**: Updates the perturbation based on gradients
3. **Random start**: Initializes the attack with random perturbation
4. **Normalization**: Normalizes gradients according to the distance metric
5. **Projection**: Projects perturbed inputs back to the epsilon-ball

Sources: [foolbox/attacks/gradient_descent_base.py:23-65](), [foolbox/attacks/gradient_descent_base.py:77-175](), [foolbox/attacks/gradient_descent_base.py:229-275]()

## Example Attacks

### Projected Gradient Descent (PGD)

PGD is an iterative attack that takes multiple gradient steps with projection after each step:

```python
from foolbox.attacks import LinfProjectedGradientDescentAttack

attack = LinfProjectedGradientDescentAttack(
    rel_stepsize=0.01/0.3,  # Step size relative to epsilon
    steps=40,               # Number of iterations
    random_start=True       # Start with random perturbation
)

# Run the attack
raw_advs, clipped_advs, success = attack(model, images, labels, epsilons=0.03)
```

Sources: [foolbox/attacks/projected_gradient_descent.py:61-84]()

### Carlini & Wagner Attack

The C&W attack is a powerful optimization-based attack that tries to find adversarial examples with minimal perturbation:

```python
from foolbox.attacks import L2CarliniWagnerAttack

attack = L2CarliniWagnerAttack(
    binary_search_steps=9,  # Search steps for const c
    steps=10000,            # Optimization steps
    confidence=0            # Confidence parameter
)

# Run the attack
raw_advs, clipped_advs, success = attack(model, images, labels, epsilons=[0.5, 1.0, 2.0])
```

Sources: [foolbox/attacks/carlini_wagner.py:27-199]()

## Criteria and Distance Metrics

Attacks use criteria to determine when an input is adversarial and distance metrics to measure perturbation size:

### Criteria

- `Misclassification`: Considers inputs adversarial when the predicted class differs from the original label
- `TargetedMisclassification`: Considers inputs adversarial when the predicted class matches a target class

Sources: [foolbox/criteria.py:96-143]()

### Distance Metrics

- `l0`: L0 norm (counts number of modified pixels)
- `l1`: L1 norm (sum of absolute differences)
- `l2`: L2 norm (Euclidean distance)
- `linf`: L∞ norm (maximum absolute difference)

Sources: [foolbox/distances.py:12-77]()

Each attack typically specifies which distance metric it uses via the `distance` property.

---

# Page: Criteria

# Criteria

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [foolbox/attacks/base.py](foolbox/attacks/base.py)
- [foolbox/criteria.py](foolbox/criteria.py)
- [foolbox/distances.py](foolbox/distances.py)
- [tests/test_criteria.py](tests/test_criteria.py)
- [tests/test_distances.py](tests/test_distances.py)

</details>



The Criteria system in Foolbox provides the mechanisms for determining when a perturbed input is considered an adversarial example. This is a fundamental component of the adversarial attack workflow, as it defines the success conditions for an attack. For information about distance metrics used to measure perturbation sizes, see [Distance Metrics](#2.4).

## Overview of Criteria

Criteria are objects that evaluate whether perturbed inputs successfully fool a model according to specific conditions. They act as binary decision functions that determine if an attack has succeeded for each input in a batch.

```mermaid
graph TD
    A["Input Image"] --> B["Model"]
    B --> C["Model Output"]
    C --> D["Criterion"]
    A --> D
    D --> E["Boolean: Is Adversarial?"]
    
    subgraph "Criterion Evaluation"
        D
    end
```

Sources: [foolbox/criteria.py:55-73](). [foolbox/attacks/base.py:459-466]()

## Base Criterion Class

All criteria in Foolbox inherit from the abstract `Criterion` base class, which defines the interface that criteria must implement.

```mermaid
classDiagram
    class Criterion {
        <<abstract>>
        +__repr__() str
        +__call__(perturbed, outputs) Tensor
        +__and__(other) Criterion
    }
    
    class ConcreteImplementations {
        Misclassification
        TargetedMisclassification
    }
    
    class CriterionComposition {
        _And
    }
    
    Criterion <|-- ConcreteImplementations
    Criterion <|-- CriterionComposition
```

The core method of the `Criterion` class is `__call__`, which takes:
- `perturbed`: A tensor of perturbed inputs (potential adversarial examples)
- `outputs`: The model's predictions for these inputs

It returns a boolean tensor indicating which inputs are considered adversarial according to the criterion's logic.

Sources: [foolbox/criteria.py:55-76]()

## Built-in Criteria

Foolbox provides two primary criterion implementations:

### Misclassification

The `Misclassification` criterion considers inputs adversarial when the model's prediction differs from the correct label.

```python
criterion = Misclassification(labels)
```

Where `labels` is a tensor containing the correct classification labels. This is the most common criterion for untargeted attacks.

Sources: [foolbox/criteria.py:96-118]()

### TargetedMisclassification

The `TargetedMisclassification` criterion considers inputs adversarial when the model's prediction matches a specific target class.

```python
criterion = TargetedMisclassification(target_classes)
```

Where `target_classes` is a tensor containing the desired target classes. This is used for targeted attacks, where the goal is to make the model predict a specific incorrect class.

Sources: [foolbox/criteria.py:121-143]()

## Combining Criteria

Multiple criteria can be combined using the logical AND operator (`&`) to create composite criteria. This allows for defining more complex success conditions that require multiple criteria to be satisfied simultaneously.

```python
combined_criterion = criterion1 & criterion2
```

Internally, combined criteria are represented by the `_And` class, which evaluates both criteria and returns the logical AND of their results.

Sources: [foolbox/criteria.py:75-93]()

## Usage in Attack Workflow

Criteria play a central role in the attack workflow:

```mermaid
sequenceDiagram
    participant User
    participant Attack
    participant Model
    participant Criterion
    
    User->>Attack: Create attack(model, inputs, criterion)
    Attack->>Model: Forward pass
    Model-->>Attack: Predictions
    Attack->>Attack: Generate perturbation
    Attack->>Model: Evaluate perturbed input
    Model-->>Attack: New predictions
    Attack->>Criterion: Check if adversarial
    Criterion-->>Attack: Adversarial status
    Attack-->>User: Return adversarial examples
```

When an attack is executed, the criterion is used to:

1. Convert high-level attack goals (e.g., "misclassify this image") into a computational evaluation
2. Determine which perturbed inputs have successfully achieved the attack goal
3. Guide the attack optimization process (for iterative attacks)

Sources: [foolbox/attacks/base.py:459-466](), [foolbox/attacks/base.py:20-66]()

## Implementation Details

### Criterion Processing

The attack system processes criteria through the `get_criterion` function, which:
1. Uses the provided criterion if it's already a `Criterion` instance
2. Otherwise, wraps it in a `Misclassification` criterion (assuming it's a label tensor)

```python
def get_criterion(criterion):
    if isinstance(criterion, Criterion):
        return criterion
    else:
        return Misclassification(criterion)
```

This provides convenience for users, allowing them to pass either labels or custom criteria to attacks.

Sources: [foolbox/attacks/base.py:469-473]()

### Is-Adversarial Function

The `get_is_adversarial` function creates a callable that checks if inputs are adversarial:

```python
def get_is_adversarial(criterion, model):
    def is_adversarial(perturbed):
        outputs = model(perturbed)
        return criterion(perturbed, outputs)
    return is_adversarial
```

This function is used internally by attacks to evaluate candidate adversarial examples.

Sources: [foolbox/attacks/base.py:459-466]()

## Working with Criteria in Attack Classes

Attack classes use criteria to determine when to stop perturbing inputs. The following patterns are common:

### In MinimizationAttack

```mermaid
graph TD
    A["MinimizationAttack"] --> B["Run method"]
    B --> C["Generate perturbed inputs"]
    C --> D["get_is_adversarial function"]
    D --> E["criterion(perturbed, outputs)"]
    E --> F["Is adversarial?"]
    F -- "Yes" --> G["Return result"]
    F -- "No" --> C
```

Sources: [foolbox/attacks/base.py:338-440]()

### In FixedEpsilonAttack

```mermaid
graph TD
    A["FixedEpsilonAttack"] --> B["Run method"]
    B --> C["Generate perturbed inputs"]
    C --> D["Check adversarial status"]
    D --> E["criterion(perturbed, outputs)"]
    E --> F["Return adversarial examples"]
```

Sources: [foolbox/attacks/base.py:204-335]()

## Example Usage

Here's a simple example of how criteria are used in practice:

```python
# Create a misclassification criterion
labels = [2, 5, 1]  # True labels for three inputs
criterion = foolbox.Misclassification(labels)

# Use in an attack
attack = foolbox.attacks.FGSM()
adversarials, clipped, success = attack(model, images, criterion, epsilons=0.03)

# Create a targeted misclassification criterion
target_classes = [9, 3, 7]  # Target classes for three inputs
targeted_criterion = foolbox.TargetedMisclassification(target_classes)

# Combine criteria
combined = criterion & targeted_criterion  # Only true if both criteria are satisfied
```

Sources: [foolbox/criteria.py:96-143](), [foolbox/criteria.py:75-93]()

## Performance Considerations

Criteria evaluation is part of the inner loop of many attack algorithms, especially iterative ones. The criteria system is designed to be:

1. **Efficient**: Using tensor operations for parallel evaluation across batches
2. **Compatible**: Working with various frameworks via the EagerPy abstraction
3. **Extensible**: Easy to implement new criteria for specialized attack scenarios

Sources: [foolbox/criteria.py:55-143]()

---

# Page: Distance Metrics

# Distance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [foolbox/attacks/base.py](foolbox/attacks/base.py)
- [foolbox/criteria.py](foolbox/criteria.py)
- [foolbox/distances.py](foolbox/distances.py)
- [tests/test_criteria.py](tests/test_criteria.py)
- [tests/test_distances.py](tests/test_distances.py)

</details>



Distance metrics in Foolbox are responsible for measuring the dissimilarity between original inputs and adversarial examples. They serve as a crucial component in quantifying perturbation magnitude and ensuring that adversarial examples remain within specified constraints. This page details the distance metrics system, its implementation, and its role in constraining adversarial attacks.

For information about attack implementations that use these distance metrics, see [Attacks](#2.2).

## Distance Metrics System Overview

Foolbox implements a flexible system for measuring distances between original and perturbed inputs using Lp-norms, which are common in adversarial robustness literature. The system is built around the `Distance` abstract base class, with concrete implementations focusing on various norms.

```mermaid
classDiagram
    class Distance {
        <<abstract>>
        +__call__(reference, perturbed)
        +clip_perturbation(references, perturbed, epsilon)
    }
    
    class LpDistance {
        -p: float
        +__init__(p)
        +__call__(references, perturbed)
        +clip_perturbation(references, perturbed, epsilon)
    }
    
    Distance <|-- LpDistance
    
    class "l0: LpDistance" {
        p = 0
    }
    
    class "l1: LpDistance" {
        p = 1
    }
    
    class "l2: LpDistance" {
        p = 2
    }
    
    class "linf: LpDistance" {
        p = inf
    }
    
    LpDistance <.. "l0: LpDistance"
    LpDistance <.. "l1: LpDistance"
    LpDistance <.. "l2: LpDistance"
    LpDistance <.. "linf: LpDistance"
```

Sources: [foolbox/distances.py:12-77]()

### Core Distance Classes

The distance metrics system is built on two primary classes:

1. **`Distance`**: An abstract base class defining the interface for all distance metrics:
   - `__call__(reference, perturbed)`: Calculates distance between original and perturbed inputs
   - `clip_perturbation(references, perturbed, epsilon)`: Limits perturbation magnitude to epsilon

2. **`LpDistance`**: Implements Lp-norm distances with parameter `p` specifying which norm to use

### Pre-defined Distance Metrics

Foolbox provides four commonly used distance metrics as module-level constants:

| Metric | Description | Mathematical Definition | Use Case |
|--------|-------------|------------------------|----------|
| `l0` | L0 distance (Hamming distance) | Count of changed elements | When limiting the number of pixels that can be modified |
| `l1` | L1 distance (Manhattan distance) | Sum of absolute differences | When the total change matters more than any single large change |
| `l2` | L2 distance (Euclidean distance) | Square root of sum of squared differences | When perturbations should be visually imperceptible |
| `linf` | L∞ distance (Chebyshev distance) | Maximum absolute difference | When constraining the maximum change to any element |

Sources: [foolbox/distances.py:74-77]()

## Integration with Attack System

Distance metrics are tightly integrated with Foolbox's attack system, particularly through the `AttackWithDistance` class which serves as a base class for attacks that need to measure perturbation size.

```mermaid
flowchart TD
    subgraph "Distance Metrics System"
        D1["Distance &lt;abstract&gt;"]
        D2["LpDistance"]
        D3["l0, l1, l2, linf constants"]
        
        D1 --> D2
        D2 --> D3
    end
    
    subgraph "Attack System"
        A1["Attack &lt;abstract&gt;"]
        A2["AttackWithDistance &lt;abstract&gt;"]
        A3["FixedEpsilonAttack"]
        A4["MinimizationAttack"]
        
        A1 --> A2
        A2 --> A3
        A2 --> A4
    end
    
    A2 -.requires.-> D1
    A3 -.uses.-> D1
    A4 -.uses.-> D1
```

Sources: [foolbox/attacks/base.py:73-77](), [foolbox/attacks/base.py:204-335](), [foolbox/attacks/base.py:338-440]()

### In `AttackWithDistance`

The `AttackWithDistance` abstract class requires a `distance` property that concrete attack implementations must provide. This property determines how the attack measures the dissimilarity between original inputs and adversarial examples.

```python
class AttackWithDistance(Attack):
    @property
    @abstractmethod
    def distance(self) -> Distance:
        ...
```

Sources: [foolbox/attacks/base.py:73-77]()

### In `FixedEpsilonAttack`

The `FixedEpsilonAttack` class represents attacks that generate adversarial examples within a fixed perturbation budget (epsilon). It uses the distance metric for:

1. Clipping perturbations to ensure they don't exceed epsilon
2. Measuring whether generated perturbations are within the specified constraints

```python
xpc = self.distance.clip_perturbation(x, xp, epsilon)
```

Sources: [foolbox/attacks/base.py:204-335]()

### In `MinimizationAttack`

The `MinimizationAttack` class represents attacks that attempt to find adversarial examples with minimal perturbation. It uses the distance metric for:

1. Evaluating the quality of generated adversarial examples
2. Clipping perturbations when a specific epsilon is provided

Sources: [foolbox/attacks/base.py:338-440]()

## Implementation Details

### Distance Calculation

The `LpDistance` class implements distance calculation using EagerPy's `norms.lp` function, which allows it to work across different frameworks (PyTorch, TensorFlow, JAX, NumPy). The calculation flattens the difference tensor and computes the Lp-norm along the last axis.

```python
def __call__(self, references: T, perturbed: T) -> T:
    (x, y), restore_type = ep.astensors_(references, perturbed)
    norms = ep.norms.lp(flatten(y - x), self.p, axis=-1)
    return restore_type(norms)
```

Sources: [foolbox/distances.py:32-44]()

### Perturbation Clipping

The `clip_perturbation` method limits perturbations to a specific epsilon value. For L∞ norm, this is a simple clipping operation. For other norms, it computes a scaling factor to reduce the perturbation magnitude when necessary.

```mermaid
flowchart TD
    Start["clip_perturbation(references, perturbed, epsilon)"] --> Convert["Convert to EagerPy tensors"]
    Convert --> Calc["Calculate perturbation p = perturbed - references"]
    
    Calc --> IsInf{"Is p = ∞?"}
    IsInf -- Yes --> ClipSimple["Simple element-wise clipping<br>to [-epsilon, epsilon]"]
    
    IsInf -- No --> CalcNorms["Calculate Lp norms of perturbation"]
    CalcNorms --> Divide["Calculate scaling factor<br>factor = epsilon / norms"]
    Divide --> Limit["Limit factor to at most 1<br>(only decrease magnitude, never increase)"]
    Limit --> Scale["Scale perturbation by factor"]
    
    ClipSimple --> Return["Return references + clipped_perturbation"]
    Scale --> Return
```

Sources: [foolbox/distances.py:46-71]()

### Special Handling for L0 Distance

The L0 distance (count of changed elements) has special handling since reducing the L0 norm is not straightforward. The implementation raises `NotImplementedError` if it needs to reduce an L0-constrained perturbation.

```python
if self.p == 0:
    if (factor == 1).all():
        return perturbed
    raise NotImplementedError("reducing L0 norms not yet supported")
```

Sources: [foolbox/distances.py:65-68]()

## Usage Examples

Distance metrics are used in both direct API calls and indirectly through attacks. Here are the most common usage patterns:

### Creating a Distance Metric Instance

```python
# Using predefined metrics
from foolbox.distances import l0, l1, l2, linf

# Creating a custom Lp distance
from foolbox.distances import LpDistance
custom_distance = LpDistance(p=0.5)  # Fractional norm
```

### Measuring Distance Between Inputs

```python
# Calculate L2 distance between original and perturbed inputs
distance = l2(original_inputs, perturbed_inputs)
```

### Using Distances in Attacks

```python
# Attack with fixed L2 constraint
from foolbox.attacks import L2PGD
attack = L2PGD(rel_stepsize=0.1)  # Uses l2 distance internally

# Attack with custom distance
from foolbox.attacks import LinearSearchBlendedUniformNoiseAttack
attack = LinearSearchBlendedUniformNoiseAttack(distance=custom_distance)
```

## Relationship to Other Systems

The distance metrics system interacts with several other components in Foolbox:

1. **Models**: Distance calculations work on the same tensor format that models expect
2. **Criteria**: Used together with criteria to define adversarial examples (something that both is misclassified and has minimal or bounded distance)
3. **Attacks**: As shown earlier, attacks use distance metrics to measure and constrain perturbations

Sources: [foolbox/attacks/base.py:73-457](), [foolbox/criteria.py:55-143]()

## Testing

Foolbox includes comprehensive tests for distance metrics, ensuring they correctly calculate distances and clip perturbations across different tensor shapes and backends. These tests are implemented in the `tests/test_distances.py` file.

Sources: [tests/test_distances.py:1-80]()

---

# Page: Attack Implementations

# Attack Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/attacks.rst](docs/modules/attacks.rst)
- [foolbox/attacks/__init__.py](foolbox/attacks/__init__.py)
- [foolbox/attacks/basic_iterative_method.py](foolbox/attacks/basic_iterative_method.py)
- [foolbox/attacks/carlini_wagner.py](foolbox/attacks/carlini_wagner.py)
- [foolbox/attacks/gradient_descent_base.py](foolbox/attacks/gradient_descent_base.py)
- [foolbox/attacks/projected_gradient_descent.py](foolbox/attacks/projected_gradient_descent.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_attacks.py](tests/test_attacks.py)
- [tests/test_attacks_base.py](tests/test_attacks_base.py)
- [tests/test_attacks_raise.py](tests/test_attacks_raise.py)
- [tests/test_binarization_attack.py](tests/test_binarization_attack.py)
- [tests/test_brendel_bethge_attack.py](tests/test_brendel_bethge_attack.py)
- [tests/test_dataset_attack.py](tests/test_dataset_attack.py)
- [tests/test_hsj_attack.py](tests/test_hsj_attack.py)
- [tests/test_spatial_attack.py](tests/test_spatial_attack.py)

</details>



This page provides an overview of the adversarial attack implementations available in Foolbox. It covers the attack class hierarchy, categories of attacks, and details about specific attack algorithms. For information about the general attack workflow and usage, see [Core Concepts](#2.2).

## Attack Class Hierarchy

Foolbox implements a well-structured hierarchy of attack classes that allows for code reuse and consistent interfaces across different attack algorithms.

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, epsilons)
        +repeat(times)
    }
    
    class AttackWithDistance {
        <<abstract>>
        +distance
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
    }
    
    Attack <|-- AttackWithDistance
    AttackWithDistance <|-- MinimizationAttack
    AttackWithDistance <|-- FixedEpsilonAttack
    
    class GradientBasedAttacks {
        DDNAttack
        L2CarliniWagnerAttack
        LinfPGD
        FGSM
        etc...
    }
    
    class NoiseBasedAttacks {
        GaussianNoiseAttack
        SaltAndPepperNoiseAttack
        etc...
    }
    
    class DecisionBasedAttacks {
        BoundaryAttack
        HopSkipJumpAttack
        etc...
    }
    
    MinimizationAttack <|-- GradientBasedAttacks
    MinimizationAttack <|-- DecisionBasedAttacks
    FixedEpsilonAttack <|-- GradientBasedAttacks
    FixedEpsilonAttack <|-- NoiseBasedAttacks
```

The attack class hierarchy consists of:

- **Attack**: The base class that defines the common interface for all attacks
- **AttackWithDistance**: Extends Attack with a distance metric
- **MinimizationAttack**: For attacks that minimize perturbation size to find adversarial examples
- **FixedEpsilonAttack**: For attacks that operate with a fixed perturbation budget (epsilon)

Sources: [foolbox/attacks/__init__.py:1-4](foolbox/attacks/__init__.py:1-4), [tests/test_attacks_base.py:16-33](tests/test_attacks_base.py:16-33)

## Attack Categories

Foolbox implements various categories of attacks, each with different characteristics and use cases:

```mermaid
graph TD
    A["Attack Implementations"] --> B["Gradient-Based Attacks"]
    A --> C["Decision-Based Attacks"]
    A --> D["Score-Based Attacks"]
    A --> E["Noise-Based Attacks"]
    
    B --> B1["Fast Gradient Methods
               (FGSM, FGM)"]
    B --> B2["Iterative Methods
               (PGD, BIM)"]
    B --> B3["Optimization-Based
               (C&W, DeepFool, DDN)"]
    
    C --> C1["Boundary Attack"]
    C --> C2["HopSkipJump Attack"]
    C --> C3["Brendel & Bethge Attack"]
    
    D --> D1["NES-Based Attacks"]
    D --> D2["GenAttack"]
    
    E --> E1["Gaussian Noise"]
    E --> E2["Uniform Noise"]
    E --> E3["Salt and Pepper"]
```

Sources: [foolbox/attacks/__init__.py:3-106](foolbox/attacks/__init__.py:3-106), [tests/test_attacks.py:33-179](tests/test_attacks.py:33-179)

## Attack Workflow

The typical workflow for using an attack in Foolbox follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Attack
    participant Model
    participant Criterion
    participant Distance
    
    User->>Attack: Create attack instance
    User->>Attack: attack(model, inputs, criterion, epsilons)
    
    loop For each epsilon
        Attack->>Model: Forward pass & compute gradients
        Model-->>Attack: Predictions & gradients
        Attack->>Attack: Generate candidate adversarial examples
        Attack->>Model: Evaluate candidates
        Model-->>Attack: Predictions for candidates
        Attack->>Criterion: Check if adversarial
        Criterion-->>Attack: Adversarial status
        Attack->>Distance: Measure perturbation
        Distance-->>Attack: Perturbation size
    end
    
    Attack-->>User: Return adversarial examples
```

Sources: [tests/test_attacks.py:182-212](tests/test_attacks.py:182-212), [tests/test_attacks.py:214-305](tests/test_attacks.py:214-305)

## Gradient-Based Attacks

Gradient-based attacks use the gradient of the loss function with respect to the input to generate adversarial examples. These attacks require models with accessible gradients.

### Projected Gradient Descent (PGD)

PGD is one of the most powerful first-order adversarial attacks. It performs projected gradient descent on the negative loss function.

```python
attack = foolbox.attacks.PGD()  # LinfPGD for Linf norm constraint
attack = foolbox.attacks.L2PGD()  # L2PGD for L2 norm constraint
attack = foolbox.attacks.L1PGD()  # L1PGD for L1 norm constraint
```

Key parameters:
- `rel_stepsize`: Stepsize relative to epsilon (default varies by norm)
- `abs_stepsize`: Absolute stepsize (takes precedence if specified)
- `steps`: Number of iterations (default: 40-50)
- `random_start`: Whether to start from a random point within the epsilon ball (default: True)

Sources: [foolbox/attacks/projected_gradient_descent.py:9-84](foolbox/attacks/projected_gradient_descent.py:9-84), [foolbox/attacks/__init__.py:96-100](foolbox/attacks/__init__.py:96-100)

### Basic Iterative Method (BIM)

BIM is similar to PGD but typically uses a smaller step size and no random initialization.

```python
attack = foolbox.attacks.LinfBasicIterativeAttack()
attack = foolbox.attacks.L2BasicIterativeAttack()
attack = foolbox.attacks.L1BasicIterativeAttack()
```

Key parameters:
- `rel_stepsize`: Stepsize relative to epsilon (default: 0.2)
- `steps`: Number of iterations (default: 10)
- `random_start`: Whether to start randomly (default: False)

Sources: [foolbox/attacks/basic_iterative_method.py:10-85](foolbox/attacks/basic_iterative_method.py:10-85), [foolbox/attacks/__init__.py:15-22](foolbox/attacks/__init__.py:15-22)

### Fast Gradient Methods

Fast gradient methods include FGSM (Fast Gradient Sign Method) and FGM (Fast Gradient Method). These are single-step attacks.

```python
attack = foolbox.attacks.FGSM()  # LinfFastGradientAttack
attack = foolbox.attacks.FGM()   # L2FastGradientAttack
```

Sources: [foolbox/attacks/__init__.py:28-32](foolbox/attacks/__init__.py:28-32), [foolbox/attacks/__init__.py:95-96](foolbox/attacks/__init__.py:95-96)

### Carlini & Wagner Attack

The Carlini & Wagner (C&W) attack is a powerful optimization-based attack that explicitly minimizes the perturbation size while ensuring misclassification.

```python
attack = foolbox.attacks.L2CarliniWagnerAttack(
    binary_search_steps=9,
    steps=10000,
    stepsize=1e-2,
    confidence=0
)
```

Key parameters:
- `binary_search_steps`: Steps to search for the optimal constant
- `steps`: Number of optimization steps
- `stepsize`: Size of optimization steps
- `confidence`: Confidence for adversarial examples
- `initial_const`: Initial value of the constant
- `abort_early`: Whether to abort when an adversarial example is found

Sources: [foolbox/attacks/carlini_wagner.py:27-199](foolbox/attacks/carlini_wagner.py:27-199), [foolbox/attacks/__init__.py:53](foolbox/attacks/__init__.py:53)

### DeepFool Attack

DeepFool is an iterative attack that finds the nearest decision boundary and crosses it.

```python
attack = foolbox.attacks.L2DeepFoolAttack()
attack = foolbox.attacks.LinfDeepFoolAttack()
```

Sources: [foolbox/attacks/__init__.py:58](foolbox/attacks/__init__.py:58)

### DDN Attack

The Decoupled Direction and Norm (DDN) attack minimizes the L2 perturbation using gradient descent with adaptive step sizes.

```python
attack = foolbox.attacks.DDNAttack(init_epsilon=2.0, steps=20)
```

Sources: [foolbox/attacks/__init__.py:6](foolbox/attacks/__init__.py:6), [tests/test_attacks.py:35](tests/test_attacks.py:35)

## Decision-Based Attacks

Decision-based attacks only require the final decision (predicted class) of the model, not the probabilities or gradients.

### Boundary Attack

The Boundary Attack is a powerful query-efficient decision-based attack that starts from a large adversarial perturbation and iteratively reduces it.

```python
attack = foolbox.attacks.BoundaryAttack(steps=50)
```

Sources: [foolbox/attacks/__init__.py:63](foolbox/attacks/__init__.py:63), [tests/test_attacks.py:120-127](tests/test_attacks.py:120-127)

### HopSkipJump Attack

HopSkipJump is an improved version of the Boundary Attack with better query efficiency.

```python
attack = foolbox.attacks.HopSkipJumpAttack(
    steps=10,
    constraint="l2",
    initial_gradient_eval_steps=100,
    max_gradient_eval_steps=100
)
```

Sources: [foolbox/attacks/__init__.py:64](foolbox/attacks/__init__.py:64), [tests/test_hsj_attack.py:17-46](tests/test_hsj_attack.py:17-46)

### Brendel & Bethge Attack

A family of decision-based attacks optimized for different norms (L0, L1, L2, Linf).

```python
attack = foolbox.attacks.L0BrendelBethgeAttack(steps=20)
attack = foolbox.attacks.L1BrendelBethgeAttack(steps=20)
attack = foolbox.attacks.L2BrendelBethgeAttack(steps=20)
attack = foolbox.attacks.LinfinityBrendelBethgeAttack(steps=20)
```

Sources: [foolbox/attacks/__init__.py:65-70](foolbox/attacks/__init__.py:65-70), [tests/test_brendel_bethge_attack.py:17-22](tests/test_brendel_bethge_attack.py:17-22)

## Score-Based Attacks

Score-based attacks use the confidence scores or logits from the model but don't require gradients.

### GenAttack

GenAttack uses a genetic algorithm to generate adversarial examples.

```python
attack = foolbox.attacks.GenAttack(
    steps=100,
    population=6,
    reduced_dims=(8, 8)
)
```

Sources: [foolbox/attacks/__init__.py:77](foolbox/attacks/__init__.py:77), [tests/test_attacks.py:233-238](tests/test_attacks.py:233-238)

## Noise-Based Attacks

Noise-based attacks add various forms of noise to the input to create adversarial examples.

### Gaussian Noise Attacks

```python
attack = foolbox.attacks.L2AdditiveGaussianNoiseAttack()
attack = foolbox.attacks.L2ClippingAwareAdditiveGaussianNoiseAttack()
attack = foolbox.attacks.L2RepeatedAdditiveGaussianNoiseAttack()
```

### Uniform Noise Attacks

```python
attack = foolbox.attacks.L2AdditiveUniformNoiseAttack()
attack = foolbox.attacks.LinfAdditiveUniformNoiseAttack()
attack = foolbox.attacks.L2RepeatedAdditiveUniformNoiseAttack()
```

### Salt and Pepper Noise Attack

```python
attack = foolbox.attacks.SaltAndPepperNoiseAttack(steps=50)
```

Sources: [foolbox/attacks/__init__.py:33-44](foolbox/attacks/__init__.py:33-44), [tests/test_attacks.py:128-178](tests/test_attacks.py:128-178)

## Other Attacks

### Contrast Reduction Attacks

```python
attack = foolbox.attacks.L2ContrastReductionAttack()
attack = foolbox.attacks.BinarySearchContrastReductionAttack()
attack = foolbox.attacks.LinearSearchContrastReductionAttack()
```

Sources: [foolbox/attacks/__init__.py:4](foolbox/attacks/__init__.py:4), [foolbox/attacks/__init__.py:49-52](foolbox/attacks/__init__.py:49-52)

### Spatial Attack

The Spatial Attack applies geometric transformations (translation and rotation) to create adversarial examples.

```python
attack = foolbox.attacks.SpatialAttack(grid_search=True)
```

Sources: [foolbox/attacks/__init__.py:57](foolbox/attacks/__init__.py:57), [tests/test_spatial_attack.py:14-17](tests/test_spatial_attack.py:14-17)

### Dataset Attack

The Dataset Attack uses previously collected adversarial examples.

```python
attack = foolbox.attacks.DatasetAttack()
attack.feed(model, inputs)  # Feed known inputs for later use
advs, _, success = attack(model, inputs, labels)
```

Sources: [foolbox/attacks/__init__.py:62](foolbox/attacks/__init__.py:62), [tests/test_dataset_attack.py:8-37](tests/test_dataset_attack.py:8-37)

## Attack Comparison Table

| Attack Type | Attack Name | Distance Metric | Gradient Required | Key Parameters |
|-------------|-------------|-----------------|-------------------|----------------|
| Gradient-Based | FGSM | Linf | Yes | - |
| Gradient-Based | PGD | L1, L2, Linf | Yes | steps, random_start |
| Gradient-Based | BIM | L1, L2, Linf | Yes | steps, rel_stepsize |
| Gradient-Based | CarliniWagner | L2 | Yes | binary_search_steps, steps, confidence |
| Gradient-Based | DeepFool | L2, Linf | Yes | steps |
| Gradient-Based | DDN | L2 | Yes | steps, init_epsilon |
| Decision-Based | BoundaryAttack | L2 | No | steps, init_attack |
| Decision-Based | HopSkipJump | L0, L2, Linf | No | steps, constraint |
| Decision-Based | BrendelBethge | L0, L1, L2, Linf | No | steps |
| Score-Based | GenAttack | L2 | No | steps, population |
| Noise-Based | GaussianNoise | L2 | No | - |
| Noise-Based | UniformNoise | L2, Linf | No | - |
| Noise-Based | SaltAndPepper | - | No | steps |
| Other | ContrastReduction | L2 | No | - |
| Other | SpatialAttack | - | No | grid_search |
| Other | DatasetAttack | Any | No | - |

Sources: [tests/test_attacks.py:33-179](tests/test_attacks.py:33-179), [tests/test_attacks.py:214-265](tests/test_attacks.py:214-265)

## Working with Attacks

### Creating and Running Attacks

```python
import foolbox as fb
from foolbox.attacks import FGSM

# Create model
model = fb.PyTorchModel(nn_model, bounds=(0, 1))

# Create attack
attack = FGSM()

# Run attack
epsilons = [0.01, 0.03, 0.1]
advs, clipped, success = attack(model, images, labels, epsilons=epsilons)
```

### Targeted Attacks

Many attacks support targeted adversarial examples using `TargetedMisclassification`:

```python
import foolbox as fb

# Create targeted criterion
target_classes = ...  # Specify target classes
criterion = fb.TargetedMisclassification(target_classes)

# Run targeted attack
advs, clipped, success = attack(model, images, criterion, epsilons=epsilons)
```

Sources: [tests/test_attacks.py:214-305](tests/test_attacks.py:214-305), [tests/test_attacks_raise.py:181-232](tests/test_attacks_raise.py:181-232)

### Attack Repetition

Attacks can be repeated multiple times using the `repeat` method:

```python
repeated_attack = attack.repeat(3)  # Run the attack 3 times
```

This is useful for stochastic attacks like noise-based methods.

Sources: [tests/test_attacks.py:37-39](tests/test_attacks.py:37-39), [tests/test_attacks_base.py:10-11](tests/test_attacks_base.py:10-11)

---

# Page: Gradient-Based Attacks

# Gradient-Based Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/modules/attacks.rst](docs/modules/attacks.rst)
- [foolbox/attacks/__init__.py](foolbox/attacks/__init__.py)
- [foolbox/attacks/basic_iterative_method.py](foolbox/attacks/basic_iterative_method.py)
- [foolbox/attacks/carlini_wagner.py](foolbox/attacks/carlini_wagner.py)
- [foolbox/attacks/ddn.py](foolbox/attacks/ddn.py)
- [foolbox/attacks/ead.py](foolbox/attacks/ead.py)
- [foolbox/attacks/fast_gradient_method.py](foolbox/attacks/fast_gradient_method.py)
- [foolbox/attacks/gradient_descent_base.py](foolbox/attacks/gradient_descent_base.py)
- [foolbox/attacks/hop_skip_jump.py](foolbox/attacks/hop_skip_jump.py)
- [foolbox/attacks/inversion.py](foolbox/attacks/inversion.py)
- [foolbox/attacks/newtonfool.py](foolbox/attacks/newtonfool.py)
- [foolbox/attacks/projected_gradient_descent.py](foolbox/attacks/projected_gradient_descent.py)
- [foolbox/attacks/spatial_attack.py](foolbox/attacks/spatial_attack.py)
- [foolbox/attacks/spatial_attack_transformations.py](foolbox/attacks/spatial_attack_transformations.py)
- [foolbox/gradient_estimators.py](foolbox/gradient_estimators.py)

</details>



This page documents the gradient-based attack algorithms implemented in Foolbox, their parameters, and usage. Gradient-based attacks leverage the gradients of the model's loss function with respect to the input to generate adversarial examples. They represent one of the most common and effective approaches to adversarial attacks against neural networks. For information about decision-based attacks that don't require gradients, see [Decision-Based Attacks](#3.2).

## Attack Hierarchy

Foolbox implements a coherent hierarchy of gradient-based attacks, with specialized base classes for each distance metric (L1, L2, Linf).

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, epsilons)
        +repeat(times)
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
    }
    
    Attack <|-- FixedEpsilonAttack
    Attack <|-- MinimizationAttack
    
    class BaseGradientDescent {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
        #get_random_start(x0, epsilon)
        #normalize(gradients, x, bounds)
        #project(x, x0, epsilon)
    }
    
    FixedEpsilonAttack <|-- BaseGradientDescent
    
    class L1BaseGradientDescent {
        +distance = l1
        +get_random_start(x0, epsilon)
        +normalize(gradients, x, bounds)
        +project(x, x0, epsilon)
    }
    
    class L2BaseGradientDescent {
        +distance = l2
        +get_random_start(x0, epsilon)
        +normalize(gradients, x, bounds)
        +project(x, x0, epsilon)
    }
    
    class LinfBaseGradientDescent {
        +distance = linf
        +get_random_start(x0, epsilon)
        +normalize(gradients, x, bounds)
        +project(x, x0, epsilon)
    }
    
    BaseGradientDescent <|-- L1BaseGradientDescent
    BaseGradientDescent <|-- L2BaseGradientDescent
    BaseGradientDescent <|-- LinfBaseGradientDescent
```

Sources: [foolbox/attacks/gradient_descent_base.py:77-176](). [foolbox/attacks/__init__.py:1-106]().

## Attack Types

Foolbox provides various gradient-based attacks, which can be categorized into three main types:

### 1. Single-Step Attacks

Single-step attacks apply a one-time perturbation based on the gradient:

- **Fast Gradient Method (FGM)**: Perturbs inputs in the direction of the gradient with L2 constraint
- **Fast Gradient Sign Method (FGSM)**: Similar to FGM but uses sign of gradient with Linf constraint

### 2. Iterative Attacks

Iterative attacks apply multiple steps of gradient-based updates:

- **Projected Gradient Descent (PGD)**: Iteratively applies FGSM/FGM with projections onto the constraint set
- **Basic Iterative Method (BIM)**: Similar to PGD but with different default parameters
- **Momentum Iterative Fast Gradient Method (MI-FGSM)**: Adds momentum to the gradient updates

### 3. Optimization-Based Attacks

These attacks formulate adversarial example generation as a complex optimization problem:

- **Carlini-Wagner (CW) Attack**: Uses an alternative loss function and advanced optimization
- **Decoupled Direction and Norm (DDN) Attack**: Separates the optimization of direction and magnitude
- **DeepFool**: Iteratively finds the closest decision boundary and steps over it

Sources: [foolbox/attacks/__init__.py:3-77](). [foolbox/attacks/fast_gradient_method.py:1-100](). [foolbox/attacks/projected_gradient_descent.py:1-219](). [foolbox/attacks/carlini_wagner.py:1-223](). [foolbox/attacks/ddn.py:1-159]().

## Attack Workflow

The following diagram illustrates the general workflow of gradient-based attacks in Foolbox:

```mermaid
flowchart TD
    subgraph "Attack Initialization"
        A["Create Attack Instance"]
        B["Set Parameters (steps, stepsize, etc.)"]
    end
    
    subgraph "Attack Execution"
        C["Input: Original Images, Model, Criterion"]
        D["Initialize Perturbation"]
        E["Compute Loss Gradient"]
        F["Update Perturbation"]
        G["Project to Constraint Set"]
        H["Check Adversarial Status"]
    end
    
    subgraph "Result"
        I["Return Adversarial Examples"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -->|Not Done| E
    H -->|Done| I
```

Sources: [foolbox/attacks/gradient_descent_base.py:113-161](). [foolbox/attacks/carlini_wagner.py:65-199]().

## Common Attacks

### Fast Gradient Sign Method (FGSM)

FGSM is a single-step attack that perturbs inputs in the direction of the gradient sign.

```python
attack = foolbox.attacks.FGSM()
advs = attack(model, images, criterion, epsilon=0.03)
```

Key parameters:
- `random_start`: Whether to randomly perturb the starting point (default: False)

Implementation: [foolbox/attacks/fast_gradient_method.py:72-100]().

### Projected Gradient Descent (PGD)

PGD is an iterative extension of FGSM that applies multiple steps with projections.

```python
attack = foolbox.attacks.PGD(steps=40, random_start=True)
advs = attack(model, images, criterion, epsilon=0.03)
```

Key parameters:
- `rel_stepsize`: Step size relative to epsilon (default: 0.01/0.3 for Linf)
- `abs_stepsize`: Absolute step size (overrides rel_stepsize if provided)
- `steps`: Number of iterations (default: 40)
- `random_start`: Whether to start from random point within epsilon ball (default: True)

Implementation: [foolbox/attacks/projected_gradient_descent.py:61-85]().

### Basic Iterative Method (BIM)

BIM is similar to PGD but with different default parameters.

```python
attack = foolbox.attacks.LinfBasicIterativeAttack()
advs = attack(model, images, criterion, epsilon=0.03)
```

Key parameters:
- `rel_stepsize`: Step size relative to epsilon (default: 0.2)
- `steps`: Number of iterations (default: 10)
- `random_start`: Whether to use random starting point (default: False)

Implementation: [foolbox/attacks/basic_iterative_method.py:62-85]().

### L2 Carlini-Wagner Attack

A powerful optimization-based attack that explicitly minimizes the L2 perturbation norm.

```python
attack = foolbox.attacks.L2CarliniWagnerAttack(steps=1000)
advs = attack.run(model, images, criterion)
```

Key parameters:
- `binary_search_steps`: Number of steps in binary search for optimal constant (default: 9)
- `steps`: Number of optimization steps (default: 10000)
- `stepsize`: Step size for optimization (default: 0.01)
- `confidence`: Confidence parameter for adversarial examples (default: 0)
- `initial_const`: Initial value of const (default: 0.001)
- `abort_early`: Whether to abort early if no progress is made (default: True)

Implementation: [foolbox/attacks/carlini_wagner.py:27-223]().

### Decoupled Direction and Norm (DDN) Attack

DDN decouples the optimization of the perturbation direction and its norm.

```python
attack = foolbox.attacks.DDNAttack()
advs = attack.run(model, images, criterion)
```

Key parameters:
- `init_epsilon`: Initial epsilon ball size (default: 1.0)
- `steps`: Number of iterations (default: 100)
- `gamma`: Factor for adapting epsilon (default: 0.05)

Implementation: [foolbox/attacks/ddn.py:36-159]().

Sources: [foolbox/attacks/__init__.py:95-106]().

## Attack Comparison

| Attack | Type | Distance | Steps | Strengths | Weaknesses |
|--------|------|----------|-------|-----------|------------|
| FGSM | Single-step | Linf | 1 | Fast, simple to implement | Less effective than iterative methods |
| FGM | Single-step | L2 | 1 | Fast, simple to implement | Less effective than iterative methods |
| PGD | Iterative | L1/L2/Linf | 40-50 | Strong, reliable attack | Slower than single-step methods |
| BIM | Iterative | L1/L2/Linf | 10 | Efficient iterative attack | May not find optimal adversarial examples |
| MI-FGSM | Iterative | L1/L2/Linf | Varies | Improved transfer rates | Additional hyperparameters |
| C&W | Optimization | L2 | 1000+ | Very effective, smaller perturbations | Computationally expensive |
| DDN | Optimization | L2 | 100 | Efficient L2 minimization | More complex implementation |

Sources: [foolbox/attacks/__init__.py:1-106](). [foolbox/attacks/carlini_wagner.py:27-46](). [foolbox/attacks/ddn.py:36-49]().

## Distance Metrics

Gradient-based attacks in Foolbox use different distance metrics to constrain perturbations:

```mermaid
flowchart TD
    A["Distance Metrics"] --> B["L1 Norm (Manhattan)"]
    A --> C["L2 Norm (Euclidean)"]
    A --> D["Linf Norm (Chebyshev)"]
    
    B --> B1["L1 Attack Variants"]
    B1 --> B2["L1FastGradientAttack"]
    B1 --> B3["L1ProjectedGradientDescentAttack"]
    B1 --> B4["L1BasicIterativeAttack"]
    
    C --> C1["L2 Attack Variants"]
    C1 --> C2["L2FastGradientAttack"]
    C1 --> C3["L2ProjectedGradientDescentAttack"]
    C1 --> C4["L2BasicIterativeAttack"]
    C1 --> C5["L2CarliniWagnerAttack"]
    C1 --> C6["DDNAttack"]
    
    D --> D1["Linf Attack Variants"]
    D1 --> D2["LinfFastGradientAttack (FGSM)"]
    D1 --> D3["LinfProjectedGradientDescentAttack (PGD)"]
    D1 --> D4["LinfBasicIterativeAttack"]
```

Sources: [foolbox/attacks/gradient_descent_base.py:229-275](). [foolbox/attacks/carlini_wagner.py:47](). [foolbox/attacks/ddn.py:51]().

## Gradient Estimation

For models without accessible gradients, Foolbox provides gradient estimation techniques:

```python
from foolbox.gradient_estimators import es_gradient_estimator

# Create a gradient estimator version of an attack
EstimatedPGD = es_gradient_estimator(
    foolbox.attacks.PGD,
    samples=50,  # Number of samples for estimation
    sigma=0.03,  # Noise standard deviation
    bounds=model.bounds,
    clip=True
)

# Use it like a regular attack
attack = EstimatedPGD()
advs = attack(model, images, criterion, epsilon=0.03)
```

This enables using gradient-based attacks against models where:
- Gradients aren't directly accessible
- The model is non-differentiable
- You want to attack a black-box model

Implementation: [foolbox/gradient_estimators.py:7-53]().

## Adam Optimizer Variants

Many attacks in Foolbox offer Adam optimizer variants for potentially better convergence:

```python
# Standard PGD
attack = foolbox.attacks.PGD()

# Adam PGD
attack = foolbox.attacks.AdamPGD()
```

Key Adam parameters:
- `adam_beta1`: Exponential decay rate for first moment (default: 0.9)
- `adam_beta2`: Exponential decay rate for second moment (default: 0.999)
- `adam_epsilon`: Small constant for numerical stability (default: 1e-8)

Implementation: [foolbox/attacks/gradient_descent_base.py:32-63](). [foolbox/attacks/projected_gradient_descent.py:177-219]().

## Summary

Gradient-based attacks form the core of adversarial attack methods in Foolbox. They range from simple, fast attacks like FGSM to sophisticated optimization-based attacks like Carlini-Wagner. Each attack has different strengths, weaknesses, and parameters, making them suitable for different scenarios and threat models.

When working with these attacks, consider:
1. The distance metric most appropriate for your use case
2. The trade-off between attack strength and computational cost
3. Whether to use single-step, iterative, or optimization-based methods
4. The appropriate parameter settings for your specific scenario

---

# Page: Decision-Based Attacks

# Decision-Based Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/attacks.rst](docs/modules/attacks.rst)
- [foolbox/attacks/__init__.py](foolbox/attacks/__init__.py)
- [foolbox/attacks/basic_iterative_method.py](foolbox/attacks/basic_iterative_method.py)
- [foolbox/attacks/boundary_attack.py](foolbox/attacks/boundary_attack.py)
- [foolbox/attacks/brendel_bethge.py](foolbox/attacks/brendel_bethge.py)
- [foolbox/attacks/carlini_wagner.py](foolbox/attacks/carlini_wagner.py)
- [foolbox/attacks/deepfool.py](foolbox/attacks/deepfool.py)
- [foolbox/attacks/gradient_descent_base.py](foolbox/attacks/gradient_descent_base.py)
- [foolbox/attacks/projected_gradient_descent.py](foolbox/attacks/projected_gradient_descent.py)

</details>



## Introduction

Decision-based attacks are a class of adversarial attacks that only require access to the final decision (class label) of a model, not its gradients or probabilities. These attacks are particularly valuable against black-box models where internal model information is unavailable. Unlike gradient-based attacks (see [Gradient-Based Attacks](#3.1)) or score-based attacks (see [Score-Based Attacks](#3.3)), decision-based attacks operate solely based on the hard decision output of the target model.

This page documents the decision-based attacks implemented in Foolbox, explaining their algorithms, implementation details, and usage considerations.

```mermaid
flowchart TD
    subgraph "Decision-Based Attacks"
        direction LR
        B["BoundaryAttack"]
        H["HopSkipJumpAttack"]
    end

    subgraph "Attack Workflow"
        I["Initial Adversarial\nExample"] --> BB["Binary Search\nto Find Boundary"]
        BB --> R["Refinement Steps"]
        R --> A["Final Adversarial\nExample"]
    end

    B --> I
    H --> I
```

Sources: [foolbox/attacks/__init__.py:63-64](), [foolbox/attacks/boundary_attack.py:30-83]()

## Key Characteristics

Decision-based attacks have several distinguishing characteristics:

- **Black-box compatibility**: They only require the final classification decision
- **No gradient access**: They do not need access to model gradients
- **No probability access**: They don't require confidence scores or probabilities
- **Iterative refinement**: They typically start with an adversarial example and refine it to be closer to the original

When to use decision-based attacks:
- Against black-box models where only the final decision is available
- When model architecture and parameters are unknown
- When gradient masking techniques are employed by the defender

```mermaid
graph TD
    subgraph "Adversarial Attack Types"
        direction LR
        G["Gradient-Based Attacks"]
        D["Decision-Based Attacks"]
        S["Score-Based Attacks"]
    end

    subgraph "Required Model Access"
        direction TB
        Full["Full Model Access\n- Gradients\n- Architecture\n- Parameters"] --> Partial["Partial Access\n- Confidence Scores\n- Probabilities"] --> Minimal["Minimal Access\n- Only Class Labels"]
    end

    G --> Full
    S --> Partial
    D --> Minimal
```

Sources: [foolbox/attacks/boundary_attack.py:30-42]()

## BoundaryAttack

The BoundaryAttack is a powerful decision-based attack introduced by Brendel et al. It starts from an adversarial example and iteratively moves closer to the original image while staying adversarial.

### Algorithm

1. **Initialization**: Start with an initial adversarial example (using another attack if not provided)
2. **Binary search**: Find a point on the decision boundary between original and adversarial examples
3. **Refinement**: Alternately perform:
   - **Spherical step**: Move along the sphere around the original image
   - **Source step**: Move towards the original image
4. **Adaptation**: Adjust step sizes based on success rates

```mermaid
graph TD
    Start["Initial Adversarial Example"] --> Binary["Binary Search\nto Find Boundary"]
    Binary --> Loop["Iterative Refinement"]
    Loop --> |"Repeat"| Loop
    Loop --> End["Final Adversarial Example"]

    subgraph "Iterative Refinement"
        S1["Spherical Step\n(Along sphere around original)"] --> S2["Source Step\n(Towards original)"] 
        S2 --> S3["Adjust Step Sizes\n(Based on success rates)"]
    end
```

Sources: [foolbox/attacks/boundary_attack.py:90-282]()

### Implementation

The BoundaryAttack is implemented as a `MinimizationAttack` and uses the L2 distance metric. Key components include:

- `ArrayQueue`: Used to track success rates of spherical and source steps
- `draw_proposals`: Generates candidate adversarial examples
- Binary search to approach the decision boundary
- Adaptive step size adjustment based on success rates

```python
class BoundaryAttack(MinimizationAttack):
    distance = l2
    
    def __init__(
        self,
        init_attack=None,
        steps=25000,
        spherical_step=1e-2,
        source_step=1e-2,
        source_step_convergance=1e-7,
        step_adaptation=1.5,
        tensorboard=False,
        update_stats_every_k=10,
    ):
        # ...
```

Sources: [foolbox/attacks/boundary_attack.py:30-88](), [foolbox/attacks/boundary_attack.py:285-325](), [foolbox/attacks/boundary_attack.py:328-402]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `init_attack` | MinimizationAttack | `None` | Attack to use to find starting points |
| `steps` | int | 25000 | Maximum number of iterations |
| `spherical_step` | float | 1e-2 | Initial step size for the orthogonal step |
| `source_step` | float | 1e-2 | Initial step size for the step toward the target |
| `source_step_convergance` | float | 1e-7 | Convergence threshold |
| `step_adaptation` | float | 1.5 | Factor for step size adaptation |
| `tensorboard` | bool/str | False | TensorBoard logging directory |
| `update_stats_every_k` | int | 10 | How often to update statistics |

Sources: [foolbox/attacks/boundary_attack.py:44-57](), [foolbox/attacks/boundary_attack.py:66-88]()

## HopSkipJumpAttack

The HopSkipJumpAttack is another decision-based attack that improves upon the BoundaryAttack. It's included in Foolbox but its implementation details aren't present in the provided code samples.

Based on references in the imports, this attack follows a similar approach to BoundaryAttack but with improvements in terms of efficiency and convergence speed.

Sources: [foolbox/attacks/__init__.py:64]()

## Implementation Details

### Attack Workflow

The typical workflow for decision-based attacks in Foolbox involves:

1. **Initialization**: Create an attack instance with desired parameters
2. **Finding starting points**: Generate initial adversarial examples or use provided ones
3. **Boundary search**: Perform binary search to find the decision boundary
4. **Refinement**: Iteratively refine the adversarial examples to be closer to originals

```mermaid
sequenceDiagram
    participant User
    participant Attack as "DecisionBasedAttack"
    participant Model
    participant InitAttack as "Initialization Attack"

    User->>Attack: Create attack instance
    User->>Attack: run(model, inputs, criterion)
    
    alt starting_points not provided
        Attack->>InitAttack: Generate initial adversarial examples
        InitAttack->>Model: Query with perturbed inputs
        Model-->>InitAttack: Classification decisions
        InitAttack-->>Attack: Initial adversarial examples
    end
    
    Attack->>Model: Binary search to find boundary
    Model-->>Attack: Classification decisions
    
    loop For many iterations
        Attack->>Attack: Generate candidate moves
        Attack->>Model: Evaluate candidates
        Model-->>Attack: Classification decisions
        Attack->>Attack: Update statistics & step sizes
    end
    
    Attack-->>User: Return adversarial examples
```

Sources: [foolbox/attacks/boundary_attack.py:90-282]()

### Base Classes and Integration

Decision-based attacks in Foolbox inherit from the `MinimizationAttack` base class, which provides the interface for attacks that minimize the distance to the original input:

```python
class BoundaryAttack(MinimizationAttack):
    distance = l2
    # ...
```

The attacks are registered in `foolbox/attacks/__init__.py` and can be imported directly from the main package:

```python
from foolbox.attacks import BoundaryAttack, HopSkipJumpAttack
```

Sources: [foolbox/attacks/__init__.py:63-64](), [foolbox/attacks/boundary_attack.py:30]()

## Practical Usage

### When to Use Decision-Based Attacks

Decision-based attacks are particularly useful in the following scenarios:

1. **Black-box scenarios**: When only the final model decision is available
2. **Defense bypass**: Against models employing gradient masking defenses
3. **Transfer scenarios**: When the attack might be transferred to another model
4. **Benchmark robustness**: To evaluate model robustness against minimal information attackers

### Strengths and Limitations

**Strengths:**
- Work without gradient or probability information
- Can bypass gradient masking defenses
- Often find smaller perturbations than some gradient-based methods

**Limitations:**
- Generally require more queries to the model
- Slower convergence compared to gradient-based attacks
- May not be as efficient for high-dimensional inputs

### Example Usage

```python
import foolbox as fb
import torchvision.models as models
import torch

# Create a model
model = models.resnet18(pretrained=True).eval()
preprocessing = dict(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
fmodel = fb.PyTorchModel(model, bounds=(0, 1), preprocessing=preprocessing)

# Create attack
attack = fb.attacks.BoundaryAttack(steps=1000)

# Apply attack
adversarial = attack(fmodel, images, labels)
```

The attack can also be initialized with custom parameters to adjust its behavior for specific scenarios.

Sources: [foolbox/attacks/boundary_attack.py:90-282]()

## Comparison with Other Attack Types

The following table compares key characteristics of different attack types in Foolbox:

| Attack Type | Required Information | Speed | Perturbation Size | Use Case |
|-------------|---------------------|-------|-------------------|----------|
| Gradient-based | Loss gradients | Fast | Can be larger | White-box scenarios |
| Score-based | Probability scores | Medium | Medium | Gray-box scenarios |
| Decision-based | Class labels only | Slow | Often small | Black-box scenarios |

Sources: [foolbox/attacks/__init__.py:3-107]()

## Future Directions

Decision-based attacks represent an important area of research in adversarial machine learning, particularly for black-box scenarios. Future enhancements to Foolbox's implementation might include:

1. Improved query efficiency for faster convergence
2. Better initialization strategies to reduce the number of queries
3. Extensions to other domains beyond image classification
4. Adaptive strategies for different input dimensionalities

---

# Page: Score-Based Attacks

# Score-Based Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/attacks.rst](docs/modules/attacks.rst)
- [foolbox/attacks/__init__.py](foolbox/attacks/__init__.py)
- [foolbox/attacks/basic_iterative_method.py](foolbox/attacks/basic_iterative_method.py)
- [foolbox/attacks/boundary_attack.py](foolbox/attacks/boundary_attack.py)
- [foolbox/attacks/brendel_bethge.py](foolbox/attacks/brendel_bethge.py)
- [foolbox/attacks/carlini_wagner.py](foolbox/attacks/carlini_wagner.py)
- [foolbox/attacks/deepfool.py](foolbox/attacks/deepfool.py)
- [foolbox/attacks/gradient_descent_base.py](foolbox/attacks/gradient_descent_base.py)
- [foolbox/attacks/projected_gradient_descent.py](foolbox/attacks/projected_gradient_descent.py)

</details>



Score-based attacks represent a specific category of adversarial attacks that use a model's output scores (logits or probabilities) to guide the generation of adversarial examples but do not directly access the model's gradients. They occupy a middle ground between gradient-based attacks (which use full gradient information, see [Gradient-Based Attacks](#3.1)) and decision-based attacks (which only use the model's final classification decision, see [Decision-Based Attacks](#3.2)).

## Taxonomy of Adversarial Attacks

In the field of adversarial machine learning, attacks are commonly categorized based on the level of information they require from the target model:

```mermaid
graph TD
    A["Adversarial Attacks"] --> B["Gradient-Based Attacks"]
    A --> C["Score-Based Attacks"]
    A --> D["Decision-Based Attacks"]
    
    B --> B1["FGSM"]
    B --> B2["PGD"]
    B --> B3["DeepFool"]
    
    C --> C1["ZOO"]
    C --> C2["NES"]
    C --> C3["SPSA"]
    
    D --> D1["Boundary Attack"]
    D --> D2["HopSkipJump Attack"]
    D --> D3["GenAttack"]
    
    subgraph "Information Required"
        E["Full Gradient Access"]
        F["Output Scores/Probabilities"]
        G["Final Decision Only"]
    end
    
    B -.-> E
    C -.-> F
    D -.-> G
```

Sources: [foolbox/attacks/__init__.py](), [foolbox/attacks/boundary_attack.py]()

## Characteristics of Score-Based Attacks

Score-based attacks operate by utilizing the model's output scores without requiring access to its gradients. This has several implications:

```mermaid
flowchart TD
    A["Score-Based Attack"] --> B["Query Model for Scores"]
    B --> C["Analyze Output Scores"]
    C --> D["Estimate Gradient-like Information"]
    D --> E["Update Adversarial Example"]
    E --> F{"Is Example\nAdversarial?"}
    F -->|"No"| B
    F -->|"Yes"| G["Return Adversarial Example"]
    
    subgraph "Common Techniques"
        H["Finite Differences"]
        I["Evolutionary Strategies"]
        J["Random Search"]
    end
    
    D -.-> H
    D -.-> I
    D -.-> J
```

Sources: [foolbox/attacks/boundary_attack.py](), [foolbox/attacks/deepfool.py]()

Key characteristics of score-based attacks include:

1. **Query Efficiency**: Score-based attacks typically require more queries to the model than gradient-based attacks but fewer than decision-based attacks.

2. **Gradient Estimation**: Many score-based attacks estimate gradient-like information through techniques like finite differences or evolutionary strategies.

3. **Black-box Applicability**: These attacks are applicable in black-box scenarios where the attacker has access to model scores but not to the model's internal architecture or gradients.

4. **Computational Trade-offs**: Score-based attacks strike a balance between the computational efficiency of gradient-based attacks and the broad applicability of decision-based attacks.

## Score-Based Attacks in Foolbox

Foolbox primarily categorizes attacks based on their optimization approach rather than the information they use:

| Attack Category | Description | Base Class |
|-----------------|-------------|------------|
| Fixed Epsilon Attacks | Operate with a fixed perturbation budget | `FixedEpsilonAttack` |
| Minimization Attacks | Minimize perturbation while achieving adversariality | `MinimizationAttack` |

Within this framework, score-based attacks can be implemented as either Fixed Epsilon Attacks or Minimization Attacks, depending on their optimization strategy.

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, ...)
    }
    
    class AttackWithDistance {
        <<abstract>>
        +distance
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
    }
    
    Attack <|-- AttackWithDistance
    AttackWithDistance <|-- FixedEpsilonAttack
    AttackWithDistance <|-- MinimizationAttack
    
    class ScoreBasedAttackExample {
        +run(model, inputs, criterion, ...)
        -_estimate_gradient(model, x)
    }
    
    MinimizationAttack <|-- ScoreBasedAttackExample
```

Sources: [foolbox/attacks/__init__.py]()

## Implementing a Score-Based Attack in Foolbox

While Foolbox doesn't explicitly categorize attacks as score-based, you can implement a score-based attack by subclassing either `FixedEpsilonAttack` or `MinimizationAttack` and ensuring that your implementation only uses model outputs without direct gradient access.

Here's a general approach to implementing a score-based attack in Foolbox:

1. **Subclass the appropriate base attack class** (either `FixedEpsilonAttack` or `MinimizationAttack`).

2. **Implement gradient estimation** methods that use only model output scores:
   - Finite differences to approximate gradients
   - Natural evolution strategies
   - Other zeroth-order optimization techniques

3. **Use the estimated gradients** to guide the search for adversarial examples.

For example, to implement a simplified version of the Zeroth Order Optimization (ZOO) attack, you would:

1. Estimate gradients using finite differences:
   ```
   def estimate_gradient(model, x, epsilon):
       grad = np.zeros_like(x)
       for i in range(x.size):
           x_plus = x.copy()
           x_minus = x.copy()
           x_plus[i] += epsilon
           x_minus[i] -= epsilon
           score_plus = model(x_plus)
           score_minus = model(x_minus)
           grad[i] = (score_plus - score_minus) / (2 * epsilon)
       return grad
   ```

2. Use these estimated gradients in a standard optimization procedure.

Sources: [foolbox/attacks/gradient_descent_base.py](), [foolbox/attacks/carlini_wagner.py]()

## Well-Known Score-Based Attacks

While not all may be explicitly implemented in Foolbox, these are important score-based attacks in the literature:

1. **ZOO (Zeroth Order Optimization)**: Approximates gradients using finite differences and applies a gradient-based optimization procedure.

2. **NES (Natural Evolution Strategies)**: Uses an evolutionary approach to estimate gradients and guide the search for adversarial examples.

3. **SPSA (Simultaneous Perturbation Stochastic Approximation)**: Efficiently estimates gradients using random perturbations.

4. **SimBA (Simple Black-box Attack)**: Iteratively adds or subtracts small noise patterns based on whether they increase the target class probability.

## Practical Considerations

When using or implementing score-based attacks, consider the following:

1. **Query Efficiency**: Score-based attacks typically require more queries to the model than gradient-based attacks. Implement techniques to reduce the number of queries when possible.

2. **Computational Cost**: Gradient estimation can be computationally expensive, especially for high-dimensional inputs.

3. **Dimensionality Reduction**: Consider applying dimensionality reduction techniques before running the attack to improve efficiency.

4. **Batch Processing**: Implement batch processing to query multiple perturbed inputs simultaneously for better efficiency.

5. **Adaptive Strategies**: Consider adaptive sampling strategies to focus computation on the most promising directions.

## When to Use Score-Based Attacks

Score-based attacks are particularly useful when:

1. You have access to model outputs (scores or probabilities) but not to gradients.

2. The model's gradients are obfuscated, masked, or otherwise unreliable.

3. You need a more powerful attack than decision-based attacks but cannot use gradient-based attacks.

4. You're evaluating model robustness in a more realistic threat model where the attacker has access to prediction scores but not gradients.

Sources: [foolbox/attacks/boundary_attack.py:90-143](), [foolbox/attacks/carlini_wagner.py:65-102]()

## Conclusion

Score-based attacks represent an important middle ground in the taxonomy of adversarial attacks, offering a balance between the efficiency of gradient-based attacks and the broad applicability of decision-based attacks. While Foolbox doesn't explicitly categorize attacks as score-based, understanding this attack category can help you make informed decisions about which attacks to use in different scenarios and how to implement custom attacks that fit your specific needs.

---

# Page: Other Attacks

# Other Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/attacks.rst](docs/modules/attacks.rst)
- [foolbox/attacks/__init__.py](foolbox/attacks/__init__.py)
- [foolbox/attacks/additive_noise.py](foolbox/attacks/additive_noise.py)
- [foolbox/attacks/basic_iterative_method.py](foolbox/attacks/basic_iterative_method.py)
- [foolbox/attacks/blended_noise.py](foolbox/attacks/blended_noise.py)
- [foolbox/attacks/blur.py](foolbox/attacks/blur.py)
- [foolbox/attacks/carlini_wagner.py](foolbox/attacks/carlini_wagner.py)
- [foolbox/attacks/contrast.py](foolbox/attacks/contrast.py)
- [foolbox/attacks/dataset_attack.py](foolbox/attacks/dataset_attack.py)
- [foolbox/attacks/gen_attack.py](foolbox/attacks/gen_attack.py)
- [foolbox/attacks/gradient_descent_base.py](foolbox/attacks/gradient_descent_base.py)
- [foolbox/attacks/pointwise.py](foolbox/attacks/pointwise.py)
- [foolbox/attacks/projected_gradient_descent.py](foolbox/attacks/projected_gradient_descent.py)
- [foolbox/attacks/saltandpepper.py](foolbox/attacks/saltandpepper.py)
- [foolbox/utils.py](foolbox/utils.py)
- [tests/test_fast_minimum_norm_attack.py](tests/test_fast_minimum_norm_attack.py)
- [tests/test_pointwise_attack.py](tests/test_pointwise_attack.py)

</details>



This page documents miscellaneous attack algorithms in Foolbox that don't fit neatly into the gradient-based, decision-based, or score-based attack categories covered in previous sections. These include noise-based attacks, contrast reduction techniques, blur attacks, dataset-based methods, and other specialized approaches.

For information about gradient-based attacks like PGD or FGSM, see [Gradient-Based Attacks](#3.1). For decision-based attacks like Boundary Attack, see [Decision-Based Attacks](#3.2). For score-based attacks, see [Score-Based Attacks](#3.3).

## Attack Taxonomy

```mermaid
flowchart TD
    subgraph "Other Attacks"
        direction TB
        A["Other Attacks"]
        
        B["Noise-Based Attacks"]
        C["Contrast-Based Attacks"]
        D["Blur-Based Attacks"]
        E["Dataset-Based Attacks"]
        F["Genetic Algorithm Attacks"]
        G["Optimization-Based Attacks"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        A --> F
        A --> G
        
        B1["Additive Noise Attacks"]
        B2["Salt & Pepper Noise Attack"]
        B3["Blended Noise Attack"]
        
        B --> B1
        B --> B2
        B --> B3
        
        B1a["Gaussian Noise"]
        B1b["Uniform Noise"]
        B1c["Clipping-Aware Variants"]
        B1d["Repeated Variants"]
        
        B1 --> B1a
        B1 --> B1b
        B1 --> B1c
        B1 --> B1d
        
        C1["L2ContrastReductionAttack"]
        C2["BinarySearchContrastReductionAttack"]
        C3["LinearSearchContrastReductionAttack"]
        
        C --> C1
        C --> C2
        C --> C3
        
        D1["GaussianBlurAttack"]
        
        D --> D1
        
        E1["DatasetAttack"]
        
        E --> E1
        
        F1["GenAttack"]
        
        F --> F1
        
        G1["PointwiseAttack"]
        
        G --> G1
    end
```

Sources: [foolbox/attacks/__init__.py:1-107]()

## Noise-Based Attacks

Noise-based attacks create adversarial examples by adding random noise to input images. They are typically simpler than gradient-based methods and can be effective in scenarios where the model's gradient information is unavailable or unreliable.

### Additive Noise Attacks

These attacks add uniform or Gaussian noise to inputs, constrained by a specified distance metric.

```mermaid
flowchart TD
    subgraph "Additive Noise Attack Process"
        direction LR
        
        I["Input Image"] --> N["Generate Noise"]
        N --> S["Scale Noise"]
        S --> A["Add to Input"]
        A --> C["Clip to Valid Bounds"]
        C --> R["Result"]
        
        subgraph "Noise Types"
            N1["Gaussian Noise"]
            N2["Uniform Noise"]
        end
        
        subgraph "Distance Metrics"
            D1["L2 Distance"]
            D2["L∞ Distance"]
        end
        
        N1 -.-> N
        N2 -.-> N
        D1 -.-> S
        D2 -.-> S
    end
```

Foolbox provides several additive noise attack variants:

1. **L2 Additive Noise Attacks**:
   - `L2AdditiveGaussianNoiseAttack`: Adds Gaussian noise with a fixed L2 size
   - `L2AdditiveUniformNoiseAttack`: Adds uniform noise with a fixed L2 size

2. **L∞ Additive Noise Attacks**:
   - `LinfAdditiveUniformNoiseAttack`: Adds uniform noise with a fixed L∞ size

3. **Clipping-Aware Variants**:
   - `L2ClippingAwareAdditiveGaussianNoiseAttack`: Accounts for clipping when adding Gaussian noise
   - `L2ClippingAwareAdditiveUniformNoiseAttack`: Accounts for clipping when adding uniform noise

4. **Repeated Variants**:
   - `L2RepeatedAdditiveGaussianNoiseAttack`: Repeatedly tries Gaussian noise until adversarial examples are found
   - `L2RepeatedAdditiveUniformNoiseAttack`: Repeatedly tries uniform noise until adversarial examples are found
   - `LinfRepeatedAdditiveUniformNoiseAttack`: Repeatedly tries uniform noise (L∞ constrained)

#### Implementation Structure

The implementation follows a class hierarchy with mixins for different distance metrics and noise types:

```mermaid
classDiagram
    class BaseAdditiveNoiseAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
        +sample_noise(x)*
        +get_epsilons(x, p, epsilon, min_, max_)*
    }
    
    class L2Mixin {
        +distance: l2
        +get_epsilons(x, p, epsilon, min_, max_)
    }
    
    class LinfMixin {
        +distance: linf
        +get_epsilons(x, p, epsilon, min_, max_)
    }
    
    class GaussianMixin {
        +sample_noise(x)
    }
    
    class UniformMixin {
        +sample_noise(x)
    }
    
    BaseAdditiveNoiseAttack <|-- L2AdditiveGaussianNoiseAttack
    BaseAdditiveNoiseAttack <|-- L2AdditiveUniformNoiseAttack
    BaseAdditiveNoiseAttack <|-- LinfAdditiveUniformNoiseAttack
    
    L2Mixin <|-- L2AdditiveGaussianNoiseAttack
    GaussianMixin <|-- L2AdditiveGaussianNoiseAttack
    
    L2Mixin <|-- L2AdditiveUniformNoiseAttack
    UniformMixin <|-- L2AdditiveUniformNoiseAttack
    
    LinfMixin <|-- LinfAdditiveUniformNoiseAttack
    UniformMixin <|-- LinfAdditiveUniformNoiseAttack
    
    class BaseRepeatedAdditiveNoiseAttack {
        <<abstract>>
        +repeats: int
        +check_trivial: bool
        +run(model, inputs, criterion, epsilon)
        +sample_noise(x)*
        +get_epsilons(x, p, epsilon, min_, max_)*
    }
    
    BaseRepeatedAdditiveNoiseAttack <|-- L2RepeatedAdditiveGaussianNoiseAttack
    BaseRepeatedAdditiveNoiseAttack <|-- L2RepeatedAdditiveUniformNoiseAttack
    BaseRepeatedAdditiveNoiseAttack <|-- LinfRepeatedAdditiveUniformNoiseAttack
```

Sources: [foolbox/attacks/additive_noise.py:1-274]()

#### Usage Example

```python
# Basic usage
attack = foolbox.attacks.L2AdditiveGaussianNoiseAttack()
adversarial = attack(model, image, label, epsilon=1.0)

# Repeated variant for better success rate
attack = foolbox.attacks.L2RepeatedAdditiveGaussianNoiseAttack(repeats=100)
adversarial = attack(model, image, label, epsilon=1.0)
```

### Salt and Pepper Noise Attack

The `SaltAndPepperNoiseAttack` adds salt (white) and pepper (black) noise to images, gradually increasing the noise probability until the model misclassifies the input. It optimizes the minimum amount of noise needed to cause misclassification.

```python
attack = foolbox.attacks.SaltAndPepperNoiseAttack(
    steps=1000,           # Number of steps to run
    across_channels=True  # Whether noise should be the same across channels
)
```

The attack performs a binary search-like process to find the minimum probability of salt and pepper noise needed to cause misclassification.

Sources: [foolbox/attacks/saltandpepper.py:1-117]()

### Blended Noise Attack

The `LinearSearchBlendedUniformNoiseAttack` blends the original input with random uniform noise images, searching for the minimum blending coefficient that causes misclassification.

```python
attack = foolbox.attacks.LinearSearchBlendedUniformNoiseAttack(
    directions=1000,  # Number of random noise directions to try
    steps=1000        # Number of blending steps between original and noise
)
```

This attack is useful when you need adversarial examples with minimal perceptible distortions that follow a uniform blending pattern.

Sources: [foolbox/attacks/blended_noise.py:1-110]()

## Contrast-Based Attacks

Contrast-based attacks manipulate the image contrast to create adversarial examples. This approach is particularly useful for scenarios where visual appearance is important, as contrast reduction can appear more natural than random noise.

### Fixed Epsilon Contrast Reduction

The `L2ContrastReductionAttack` reduces the contrast of an input image by moving pixel values towards a target value (default is the midpoint between min and max bounds). The perturbation is constrained by the L2 distance metric.

```python
attack = foolbox.attacks.L2ContrastReductionAttack(
    target=0.5  # Target relative to bounds (0.5 = midpoint)
)
adversarial = attack(model, image, label, epsilon=1.0)
```

Sources: [foolbox/attacks/contrast.py:1-57]()

### Minimization-Based Contrast Reduction

Two minimization-based variants are also available:

1. `BinarySearchContrastReductionAttack`: Uses binary search to find minimal contrast reduction
2. `LinearSearchContrastReductionAttack`: Uses linear search to find minimal contrast reduction

These attacks don't require a fixed epsilon but instead find the minimal perturbation needed for misclassification.

## Blur-Based Attacks

The `GaussianBlurAttack` creates adversarial examples by applying Gaussian blur with increasing sigma values until the model misclassifies the input.

```python
attack = foolbox.attacks.GaussianBlurAttack(
    steps=1000,        # Number of sigma values to test
    max_sigma=None     # Maximum sigma value (if None, derived from image dimensions)
)
```

This attack is particularly effective against models trained on sharp images and can produce more natural-looking adversarial examples compared to noise-based attacks.

Sources: [foolbox/attacks/blur.py:1-126]()

## Dataset-Based Attacks

The `DatasetAttack` uses a unique approach: it draws random samples from a dataset until it finds adversarial examples for the target inputs.

```mermaid
sequenceDiagram
    participant User
    participant DatasetAttack
    participant Model
    participant Criterion
    
    User->>DatasetAttack: feed(model, samples)
    Note over DatasetAttack: Store inputs and outputs
    
    User->>DatasetAttack: run(model, inputs, criterion)
    
    loop For each data sample
        DatasetAttack->>Model: Forward pass with dataset samples
        Model-->>DatasetAttack: Predictions
        DatasetAttack->>Criterion: Check if adversarial
        Criterion-->>DatasetAttack: Adversarial status
        Note over DatasetAttack: Replace inputs with dataset samples if adversarial
    end
    
    DatasetAttack-->>User: Return adversarial examples
```

This attack is useful when:
1. You have a large dataset of potential adversarial examples
2. You want to find natural adversarial examples from existing data
3. You need to initialize other attacks with reasonable starting points

```python
attack = foolbox.attacks.DatasetAttack()

# Feed the attack with data samples
attack.feed(model, dataset_batch1)
attack.feed(model, dataset_batch2)

# Run the attack
adversarial = attack(model, image, label)
```

Sources: [foolbox/attacks/dataset_attack.py:1-114](), [tests/test_fast_minimum_norm_attack.py:40-42]()

## Genetic Algorithm Attacks

The `GenAttack` is a black-box attack that uses genetic algorithms to find adversarial examples without requiring gradient information.

```mermaid
flowchart TD
    subgraph "GenAttack Process"
        I["Initialize Random Population"] --> E["Evaluate Fitness"]
        E --> S["Select Elite Individual"]
        S --> C["Check if Adversarial"]
        C -->|"Yes"| D["Done"]
        C -->|"No"| P["Create Parent Pool"]
        P --> CR["Crossover"]
        CR --> M["Mutation"]
        M --> N["New Population"]
        N --> E
    end
```

Key parameters:
- `population`: Number of individuals in the population (default: 10)
- `mutation_probability`: Probability of mutation (default: 0.10)
- `mutation_range`: Range of mutation (default: 0.15)
- `steps`: Number of generations (default: 1000)
- `reduced_dims`: Option to work with reduced dimensionality

This attack is useful in black-box scenarios where no gradient information is available, but it typically requires more queries to the model compared to gradient-based methods.

Sources: [foolbox/attacks/gen_attack.py:1-265]()

## Optimization-Based Attacks

### Pointwise Attack

The `PointwiseAttack` takes a different approach to finding minimal adversarial examples. Starting with an existing adversarial example, it performs dimension-wise binary search, trying to reset each pixel to its original value while maintaining the adversarial property.

```python
attack = foolbox.attacks.PointwiseAttack(
    init_attack=None,       # Attack used for initialization
    l2_binary_search=True   # Whether to perform binary search for L2 improvement
)
```

The attack is particularly useful for:
1. Reducing the perturbation size of existing adversarial examples
2. Finding sparse adversarial perturbations (few modified pixels)
3. Post-processing adversarial examples generated by other attacks

Sources: [foolbox/attacks/pointwise.py:1-252](), [tests/test_pointwise_attack.py:1-101]()

## Comparison Table

| Attack Type | Key Attack Classes | Use Case | Requires Gradients? | Distance Metrics |
|-------------|-------------------|----------|-------------------|-----------------|
| Additive Noise | L2AdditiveGaussianNoiseAttack<br>LinfRepeatedAdditiveUniformNoiseAttack | Simple baseline attacks | No | L2, L∞ |
| Salt & Pepper | SaltAndPepperNoiseAttack | Sparse pixel perturbations | No | L2 |
| Blended Noise | LinearSearchBlendedUniformNoiseAttack | Natural-looking perturbations | No | Flexible |
| Contrast Reduction | L2ContrastReductionAttack | Visually consistent changes | No | L2 |
| Blur | GaussianBlurAttack | Natural image degradation | No | Flexible |
| Dataset-based | DatasetAttack | Using existing data to find adversarial examples | No | Flexible |
| Genetic | GenAttack | Black-box attacks with many queries | No | L∞ |
| Pointwise | PointwiseAttack | Reducing perturbation magnitude | No | Flexible |

## Key Implementation Notes

1. **Distance Metrics**: Most attacks in this category allow flexible distance metrics, with L2 being the most common.

2. **Attack Base Classes**: These attacks derive from either:
   - `FixedEpsilonAttack`: For attacks that use a fixed perturbation budget
   - `MinimizationAttack`: For attacks that minimize perturbation size
   - `FlexibleDistanceMinimizationAttack`: For attacks that allow different distance metrics

3. **Integration with Other Attacks**: Many of these attacks can be combined with other approaches. For example:
   - `DatasetAttack` can provide starting points for `PointwiseAttack`
   - `SaltAndPepperNoiseAttack` can initialize more complex attacks

4. **Performance Considerations**: Most attacks in this category don't require gradients and can be used with black-box models, but they typically need more queries than gradient-based methods.

Sources: [foolbox/attacks/__init__.py:1-107](), [foolbox/utils.py:1-116]()

---

# Page: Model System

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/models.rst](docs/modules/models.rst)
- [examples/eot_attack_pytorch_resnet18.py](examples/eot_attack_pytorch_resnet18.py)
- [foolbox/models/__init__.py](foolbox/models/__init__.py)
- [foolbox/models/base.py](foolbox/models/base.py)
- [foolbox/models/pytorch.py](foolbox/models/pytorch.py)
- [foolbox/models/tensorflow.py](foolbox/models/tensorflow.py)
- [foolbox/models/wrappers.py](foolbox/models/wrappers.py)
- [tests/test_eot_wrapper.py](tests/test_eot_wrapper.py)

</details>



## Purpose and Scope

The Model System in Foolbox provides a framework-agnostic abstraction for machine learning models, enabling consistent interaction with models from different frameworks (PyTorch, TensorFlow, JAX, NumPy) when performing adversarial attacks. This page explains the architecture of the model system, how it handles different ML frameworks, and the wrapper functionality it provides.

For information about attacks that can be used with these models, see [Attack Implementations](#3). For information about creating and using custom criteria with these models, see [Criteria](#2.3).

## Model Architecture

The Model System is built around an abstract `Model` class that defines the interface all models must implement, with framework-specific implementations and wrappers that extend functionality.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +bounds property
        +__call__(inputs)
        +transform_bounds(bounds)
    }
    
    class ModelWithPreprocessing {
        -_model
        -_bounds
        -_preprocess_args
        +__call__(inputs)
        +transform_bounds(bounds)
        -_preprocess(inputs)
    }
    
    class TransformBoundsWrapper {
        -_model
        -_bounds
        +__call__(inputs)
        +transform_bounds(bounds)
        -_preprocess(inputs)
    }
    
    Model <|-- ModelWithPreprocessing
    Model <|-- TransformBoundsWrapper
    
    class PyTorchModel {
        +__init__(model, bounds, device, preprocessing)
    }
    
    class TensorFlowModel {
        +__init__(model, bounds, device, preprocessing)
    }
    
    class JAXModel {
        +__init__(model, bounds, device, preprocessing)
    }
    
    class NumPyModel {
        +__init__(model, bounds, preprocessing)
    }
    
    ModelWithPreprocessing <|-- PyTorchModel
    ModelWithPreprocessing <|-- TensorFlowModel
    ModelWithPreprocessing <|-- JAXModel
    ModelWithPreprocessing <|-- NumPyModel
    
    class ThresholdingWrapper {
        -_model
        -_threshold
    }
    
    class EOTWrapper {
        -_model
        -_n_steps
    }
    
    Model <|-- ThresholdingWrapper
    Model <|-- EOTWrapper
```

Sources: [foolbox/models/base.py:14-29](), [foolbox/models/base.py:31-70](), [foolbox/models/base.py:72-203](), [foolbox/models/__init__.py:1-10]()

### Core Model Interface

The foundation of the Model System is the abstract `Model` class, which defines the minimum interface required for any model to work with Foolbox's attack algorithms:

1. The `bounds` property - Returns the expected input bounds (min/max values)
2. The `__call__` method - Passes inputs through the model and returns predictions
3. The `transform_bounds` method - Creates a new model with different input bounds

```python
class Model(ABC):
    @property
    @abstractmethod
    def bounds(self) -> Bounds:
        ...

    @abstractmethod
    def __call__(self, inputs: T) -> T:
        """Passes inputs through the model and returns the model's output"""
        ...

    def transform_bounds(self, bounds: BoundsInput) -> "Model":
        """Returns a new model with the desired bounds and updates the preprocessing accordingly"""
        # subclasses can provide more efficient implementations
        return TransformBoundsWrapper(self, bounds)
```

Sources: [foolbox/models/base.py:14-29]()

### ModelWithPreprocessing

Most framework-specific model implementations extend the `ModelWithPreprocessing` class, which adds:

- Support for preprocessing operations (mean subtraction, standard deviation division, axis flipping)
- Efficient implementation of `transform_bounds` that avoids unnecessary wrappers
- Handling of tensor type conversions between frameworks

The preprocessing functionality supports:
- Mean subtraction
- Standard deviation division
- Axis flipping

Sources: [foolbox/models/base.py:72-203]()

## Framework Support

Foolbox provides implementations for major deep learning frameworks through specialized model classes:

### Framework Model Classes

| Framework | Model Class | Features |
|-----------|-------------|----------|
| PyTorch | `PyTorchModel` | Handles device placement, evaluation mode, gradient tracking |
| TensorFlow | `TensorFlowModel` | Supports TensorFlow Eager Mode, device placement |
| JAX | `JAXModel` | Supports JAX's functional paradigm |
| NumPy | `NumPyModel` | Supports NumPy arrays for simpler models |

Each framework-specific model:
1. Takes a native model from that framework
2. Handles framework-specific requirements (device placement, execution modes)
3. Normalizes the interface to match Foolbox's expected model behavior

```mermaid
graph TD
    A["Foolbox Attack System"] --> B["Model Interface"]
    
    B --> C["PyTorchModel"]
    B --> D["TensorFlowModel"]
    B --> E["JAXModel"]
    B --> F["NumPyModel"]
    
    C --> G["PyTorch nn.Module"]
    D --> H["TensorFlow Model"]
    E --> I["JAX Model Function"]
    F --> J["NumPy Function"]
    
    subgraph "Input Processing Flow"
        K["1. Input Tensor"] --> L["2. Convert to Framework Tensor"]
        L --> M["3. Apply Preprocessing"]
        M --> N["4. Run Model Prediction"]
        N --> O["5. Return Result"]
    end
```

Sources: [foolbox/models/pytorch.py:10-57](), [foolbox/models/tensorflow.py:9-45]()

### PyTorch Model Example

The `PyTorchModel` is the most commonly used implementation and demonstrates key features of framework support:

1. It wraps a PyTorch `nn.Module`
2. Handles device placement (CPU/GPU)
3. Warns if the model is in training mode
4. Provides preprocessing support
5. Ensures gradients are only computed when required

```python
PyTorchModel(
    model,                # A PyTorch nn.Module
    bounds=(0, 1),        # Input bounds (min, max)
    preprocessing=dict(   # Optional preprocessing
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225],
        axis=-3
    ),
    device="cuda:0"       # Optional device specification
)
```

Sources: [foolbox/models/pytorch.py:20-57]()

## Model Wrappers

The Model System provides wrapper classes that extend model functionality:

```mermaid
graph TD
    A["Original<br>Model"] --> B["TransformBoundsWrapper"]
    A --> C["ThresholdingWrapper"]
    A --> D["ExpectationOverTransformationWrapper<br>(EOT)"]
    
    B --> E["Model with<br>Transformed Bounds"]
    C --> F["Model with<br>Thresholding Applied"]
    D --> G["Model Averaging<br>Multiple Transformations"]
    
    subgraph "Framework-specific Models"
        H["PyTorchModel"] --> A
        I["TensorFlowModel"] --> A
        J["JAXModel"] --> A
        K["NumPyModel"] --> A
    end
```

Sources: [foolbox/models/base.py:31-70](), [foolbox/models/wrappers.py:1-49]()

### TransformBoundsWrapper

This wrapper transforms the input tensor from one range of bounds to another. It's automatically used when calling `model.transform_bounds()` if the model doesn't provide a specialized implementation.

Key features:
- Transforms inputs from new bounds to original bounds
- Preserves model behavior while allowing different input ranges

Sources: [foolbox/models/base.py:31-70]()

### ThresholdingWrapper

This wrapper applies a threshold to the input, setting values below the threshold to the minimum bound and values above to the maximum bound.

Key features:
- Creates a binary (black and white) version of the input
- Useful for testing robustness against extreme input transformations

Sources: [foolbox/models/wrappers.py:9-23]()

### ExpectationOverTransformationWrapper (EOT)

This wrapper implements Expectation over Transformation (EOT), a technique to make attacks robust against random transformations.

Key features:
- Runs the model multiple times with different random transformations
- Averages the predictions to create a more robust result
- Especially useful when attacking models that apply random transformations as a defense

Usage example:
```python
# Basic model wrapping
model = PyTorchModel(resnet, bounds=(0, 1))

# Wrap with EOT to handle random transformations
eot_model = ExpectationOverTransformationWrapper(model, n_steps=16)

# Use the wrapped model with any attack
attack = LinfPGD()
advs, _, success = attack(eot_model, images, labels, epsilons=0.03)
```

Sources: [foolbox/models/wrappers.py:26-49](), [examples/eot_attack_pytorch_resnet18.py:107-125]()

## Working with Bounds and Preprocessing

The Model System puts special emphasis on input bounds and preprocessing, as these are critical for generating meaningful adversarial examples.

### Input Bounds

Every model must specify its input bounds (minimum and maximum allowable values). These bounds:

1. Define the valid range for input tensors
2. Help attacks create adversarial examples within valid input ranges
3. Can be transformed using `model.transform_bounds(new_bounds)`

```python
# Default bounds for normalized images
bounds = (0, 1)  

# Bounds for models expecting values in [0, 255]
bounds = (0, 255)

# Bounds for models with normalization in preprocessing
bounds = (0, 1)  # Still use (0, 1) since preprocessing handles normalization
```

Sources: [foolbox/models/base.py:14-29](), [foolbox/models/base.py:31-70]()

### Preprocessing

The `ModelWithPreprocessing` class provides a unified way to handle common preprocessing operations:

1. **Mean subtraction**: `preprocessing=dict(mean=[0.485, 0.456, 0.406])`
2. **Standard deviation division**: `preprocessing=dict(std=[0.229, 0.224, 0.225])`
3. **Axis specification**: `preprocessing=dict(axis=-3)` (for channel axis)
4. **Axis flipping**: `preprocessing=dict(flip_axis=2)` (for RGB to BGR conversion)

When bounds are transformed, preprocessing parameters are automatically adjusted to maintain equivalent model behavior.

Sources: [foolbox/models/base.py:72-203](), [foolbox/models/pytorch.py:20-57]()

## Integration with Attack System

The Model System is designed to integrate seamlessly with Foolbox's attack algorithms:

```mermaid
sequenceDiagram
    participant User
    participant Attack
    participant Model
    participant Framework
    
    User->>Attack: create attack(params)
    User->>Attack: run(model, inputs, criterion)
    Attack->>Model: __call__(inputs)
    Model->>Model: preprocess(inputs)
    Model->>Framework: run native model
    Framework->>Model: predictions
    Model->>Attack: return predictions
    Attack->>Attack: generate adversarial examples
    Attack->>Model: __call__(adversarial_examples)
    Model->>Attack: predictions for adversarial examples
    Attack->>User: return successful adversarial examples
```

Key integration points:
1. Attacks use the `__call__` method to get model predictions
2. Attacks rely on model `bounds` to create valid adversarial examples
3. Attacks can work with any model implementing the `Model` interface, regardless of framework

This abstraction allows users to switch between frameworks while using the same attack code.

Sources: [foolbox/models/base.py:14-29](), [foolbox/models/pytorch.py:20-57](), [foolbox/models/base.py:72-203]()

## Summary

The Model System in Foolbox provides:

1. A unified interface for working with models from different frameworks
2. Support for common preprocessing operations
3. Management of input bounds and transformations
4. Extension mechanisms through wrapper classes
5. Specialized support for PyTorch, TensorFlow, JAX, and NumPy

This abstraction enables Foolbox's attack algorithms to work consistently across different frameworks while handling the complexities of preprocessing, bounds management, and framework-specific behavior.

---

# Page: Framework Support

# Framework Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/zoo/mnist/foolbox_model.py](examples/zoo/mnist/foolbox_model.py)
- [examples/zoo/mnist/mnist_cnn.pth](examples/zoo/mnist/mnist_cnn.pth)
- [foolbox/attacks/gen_attack_utils.py](foolbox/attacks/gen_attack_utils.py)
- [foolbox/models/base.py](foolbox/models/base.py)
- [foolbox/models/jax.py](foolbox/models/jax.py)
- [foolbox/models/numpy.py](foolbox/models/numpy.py)
- [foolbox/models/pytorch.py](foolbox/models/pytorch.py)
- [foolbox/models/tensorflow.py](foolbox/models/tensorflow.py)
- [foolbox/tensorboard.py](foolbox/tensorboard.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page explains how Foolbox provides a consistent interface for working with machine learning models from different frameworks (PyTorch, TensorFlow, JAX, and NumPy). For information about specific model wrappers and their functionality, see [Model Wrappers](#4.2).

## Overview

Foolbox is designed to work with multiple deep learning frameworks through a unified abstraction layer. This framework-agnostic design allows users to apply the same adversarial attacks to models built with different frameworks while maintaining a consistent API.

```mermaid
flowchart TD
    subgraph "Foolbox"
        direction TB
        AbstractModel["Abstract Model Interface"]
        ModelWrappers["Framework-Specific Model Wrappers"]
        Attack["Attack Implementations"]
        
        AbstractModel --> ModelWrappers
        ModelWrappers --> Attack
    end
    
    subgraph "ML Frameworks"
        PyTorch["PyTorch Models"]
        TensorFlow["TensorFlow Models"]
        JAX["JAX Models"] 
        NumPy["NumPy Models"]
    end
    
    PyTorch --> ModelWrappers
    TensorFlow --> ModelWrappers
    JAX --> ModelWrappers
    NumPy --> ModelWrappers
```

Sources: [foolbox/models/base.py:14-30](), [foolbox/models/pytorch.py:20-57](), [foolbox/models/tensorflow.py:19-45](), [foolbox/models/jax.py:9-27](), [foolbox/models/numpy.py:13-42]()

## Model Abstraction Architecture

At the core of Foolbox's framework support is a carefully designed model abstraction hierarchy:

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +bounds: Bounds
        +__call__(inputs: T) -> T
        +transform_bounds(bounds: BoundsInput) -> Model
    }
    
    class ModelWithPreprocessing {
        -_model: Callable
        -_bounds: Bounds
        -_dummy: ep.Tensor
        -_preprocess_args: PreprocessArgs
        +__call__(inputs: T) -> T
        +transform_bounds(bounds: BoundsInput) -> Model
        -_preprocess(inputs: ep.Tensor) -> ep.Tensor
    }
    
    class TransformBoundsWrapper {
        -_model: Model
        -_bounds: Bounds
        +__call__(inputs: T) -> T
        +transform_bounds(bounds: BoundsInput) -> Model
    }
    
    Model <|-- ModelWithPreprocessing
    Model <|-- TransformBoundsWrapper
    
    class PyTorchModel {
        +__init__(model, bounds, device, preprocessing)
        +data_format = "channels_first"
    }
    
    class TensorFlowModel {
        +__init__(model, bounds, device, preprocessing)
        +data_format from Keras backend
    }
    
    class JAXModel {
        +__init__(model, bounds, preprocessing, data_format)
        +data_format from initialization
    }
    
    class NumPyModel {
        +__init__(model, bounds, data_format)
        +data_format from initialization
    }
    
    ModelWithPreprocessing <|-- PyTorchModel
    ModelWithPreprocessing <|-- TensorFlowModel
    ModelWithPreprocessing <|-- JAXModel
    Model <|-- NumPyModel
```

Sources: [foolbox/models/base.py:14-203](), [foolbox/models/pytorch.py:20-57](), [foolbox/models/tensorflow.py:19-45](), [foolbox/models/jax.py:9-27](), [foolbox/models/numpy.py:13-42]()

### Model Interface

The abstract `Model` class defines the minimum interface that all model implementations must provide:

- `bounds` property: Returns the input bounds as a `Bounds` object
- `__call__(inputs)` method: Forward pass through the model
- `transform_bounds(bounds)` method: Returns a new model with modified input bounds

This common interface allows attacks to work with any model, regardless of the underlying framework.

Sources: [foolbox/models/base.py:14-28]()

## Framework-Specific Model Wrappers

### PyTorchModel

`PyTorchModel` wraps PyTorch models (`torch.nn.Module` instances) and handles device placement, gradient management, and tensor conversion.

```python
import torch
import foolbox as fbn

# Define a PyTorch model
model = torch.nn.Sequential(...)
model.eval()  # Important: put model in evaluation mode

# Create a Foolbox model wrapper
preprocessing = dict(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
fmodel = fbn.PyTorchModel(model, bounds=(0, 1), device='cuda', preprocessing=preprocessing)
```

Key features:
- Automatically moves the model to the specified device
- Warns if the model is in training mode
- Ensures output tensors only require gradients if inputs do
- Default data format is `channels_first`

Sources: [foolbox/models/pytorch.py:20-57]()

### TensorFlowModel

`TensorFlowModel` wraps TensorFlow models and requires TensorFlow Eager Mode.

```python
import tensorflow as tf
import foolbox as fbn

# Define a TensorFlow model
model = tf.keras.Sequential(...)

# Create a Foolbox model wrapper
fmodel = fbn.TensorFlowModel(model, bounds=(0, 1))
```

Key features:
- Requires TensorFlow Eager Mode
- Automatically selects GPU if available
- Data format is determined from the Keras backend configuration

Sources: [foolbox/models/tensorflow.py:19-45]()

### JAXModel

`JAXModel` wraps JAX models, which are typically pure functions that transform arrays.

```python
import jax
import foolbox as fbn

# Define a JAX model function
def model_fn(x):
    # JAX model logic...
    return logits

# Create a Foolbox model wrapper
fmodel = fbn.JAXModel(model_fn, bounds=(0, 1), data_format="channels_last")
```

Key features:
- Works with pure JAX functions
- Requires explicit `data_format` specification
- Supports preprocessing options similar to other model wrappers

Sources: [foolbox/models/jax.py:9-27]()

### NumPyModel

`NumPyModel` directly inherits from `Model` and is designed for models that operate on NumPy arrays.

```python
import numpy as np
import foolbox as fbn

# Define a model function that works with NumPy arrays
def model_fn(x):
    # NumPy operations...
    return logits

# Create a Foolbox model wrapper
fmodel = fbn.NumPyModel(model_fn, bounds=(0, 1), data_format="channels_first")
```

Key features:
- Simpler implementation without preprocessing support
- Requires explicit `data_format` specification
- Useful for CPU-only models or as a fallback option

Sources: [foolbox/models/numpy.py:13-42]()

## Tensor Handling

Foolbox uses EagerPy to provide a unified interface for tensors from different frameworks. This allows the same attack code to work seamlessly with models from any supported framework.

```mermaid
sequenceDiagram
    participant User
    participant FoolboxModel as "Foolbox Model"
    participant EagerPy
    participant FrameworkModel as "Framework Model"
    
    User->>FoolboxModel: Call with tensor
    FoolboxModel->>EagerPy: Convert to EagerPy tensor
    alt ModelWithPreprocessing
        FoolboxModel->>FoolboxModel: Apply preprocessing
    end
    FoolboxModel->>FrameworkModel: Call with native tensor
    FrameworkModel-->>FoolboxModel: Return native tensor
    FoolboxModel->>EagerPy: Convert to EagerPy tensor
    FoolboxModel->>User: Return tensor of original type
```

The model wrappers handle the conversion between framework-specific tensors and EagerPy tensors automatically:

1. When you call a Foolbox model, it converts the input to an EagerPy tensor
2. It applies any preprocessing if needed
3. It converts the EagerPy tensor to the framework's native tensor type
4. It calls the underlying framework model
5. It converts the result back to an EagerPy tensor and then to the original tensor type

Sources: [foolbox/models/base.py:99-103](), [foolbox/models/pytorch.py:47-50]()

## Preprocessing

Models inheriting from `ModelWithPreprocessing` support input preprocessing operations:

- Mean subtraction: `mean` parameter
- Standard deviation division: `std` parameter
- Axis flipping: `flip_axis` parameter
- Channel dimension specification: `axis` parameter

```python
# Example preprocessing configurations
preprocessing_1 = dict(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225], axis=-3)
preprocessing_2 = dict(mean=0.5, std=0.5)  # Single value for all channels
preprocessing_3 = dict(mean=[0.5, 0.5, 0.5], flip_axis=-3)  # Flip RGB to BGR
```

Preprocessing parameters are automatically adjusted when transforming bounds to maintain consistent model behavior.

Sources: [foolbox/models/base.py:147-157](), [foolbox/models/base.py:159-203]()

## Transforming Bounds

All models support transforming their input bounds with the `transform_bounds` method:

```python
# Model with bounds (0, 1)
fmodel = fbn.PyTorchModel(model, bounds=(0, 1))

# Transform to bounds (-1, 1)
fmodel_transformed = fmodel.transform_bounds((-1, 1))
```

The `ModelWithPreprocessing` class provides an optimized implementation that updates preprocessing parameters directly. For other models, a `TransformBoundsWrapper` is used.

Sources: [foolbox/models/base.py:25-28](), [foolbox/models/base.py:31-69](), [foolbox/models/base.py:105-145]()

## Framework-Specific Utilities

Foolbox includes framework-specific utilities for operations like image rescaling. These are implemented separately for each framework to optimize performance:

| Framework | Implementation |
|-----------|---------------|
| PyTorch | Uses `torch.nn.functional.interpolate` |
| TensorFlow | Uses `tensorflow.image.resize` |
| JAX | Uses custom bilinear interpolation |
| NumPy | Uses custom bilinear interpolation |

Sources: [foolbox/attacks/gen_attack_utils.py:5-206]()

## Integration Example

Here's an example of how Foolbox's framework support works in practice:

```python
import foolbox as fbn
from foolbox.attacks import LinfPGD

# PyTorch model setup
pytorch_fmodel = fbn.PyTorchModel(pytorch_model, bounds=(0, 1))

# TensorFlow model setup
tensorflow_fmodel = fbn.TensorFlowModel(tensorflow_model, bounds=(0, 1))

# Create attack (works with any model)
attack = LinfPGD()

# Run attack on PyTorch model
pytorch_adversarials = attack(pytorch_fmodel, images, labels, epsilon=0.03)

# Run exact same attack on TensorFlow model
tensorflow_adversarials = attack(tensorflow_fmodel, images, labels, epsilon=0.03)
```

This uniform interface across frameworks makes it easy to compare different models and implementations.

Sources: [examples/zoo/mnist/foolbox_model.py:9-28]()

---

# Page: Model Wrappers

# Model Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/models.rst](docs/modules/models.rst)
- [examples/eot_attack_pytorch_resnet18.py](examples/eot_attack_pytorch_resnet18.py)
- [examples/zoo/mnist/foolbox_model.py](examples/zoo/mnist/foolbox_model.py)
- [examples/zoo/mnist/mnist_cnn.pth](examples/zoo/mnist/mnist_cnn.pth)
- [foolbox/attacks/gen_attack_utils.py](foolbox/attacks/gen_attack_utils.py)
- [foolbox/models/__init__.py](foolbox/models/__init__.py)
- [foolbox/models/jax.py](foolbox/models/jax.py)
- [foolbox/models/numpy.py](foolbox/models/numpy.py)
- [foolbox/models/wrappers.py](foolbox/models/wrappers.py)
- [foolbox/tensorboard.py](foolbox/tensorboard.py)
- [tests/test_eot_wrapper.py](tests/test_eot_wrapper.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This document describes the model wrapper system in Foolbox, which provides mechanisms to extend the functionality of existing models without modifying their core implementation. Model wrappers are specialized classes that decorate models with additional behaviors such as thresholding, expectation over transformations, and bounds transformation. For information about the general model system and framework-specific implementations, see [Models](#2.1) and [Framework Support](#4.1).

## Model Wrapper Architecture

The model wrappers in Foolbox follow a common design pattern where each wrapper implements the `Model` interface, delegating most functionality to the wrapped model while adding its specific enhancement.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +bounds property
        +__call__(inputs)
        +transform_bounds(bounds)
    }
    
    class TransformBoundsWrapper {
        -_model
        -_bounds
        +__call__(inputs)
        +transform_bounds(bounds)
    }
    
    class ThresholdingWrapper {
        -_model
        -_threshold
        +__call__(inputs)
        +transform_bounds(bounds)
    }
    
    class ExpectationOverTransformationWrapper {
        -_model
        -_n_steps
        +__call__(inputs)
        +transform_bounds(bounds)
    }
    
    Model <|-- TransformBoundsWrapper
    Model <|-- ThresholdingWrapper
    Model <|-- ExpectationOverTransformationWrapper
```

Sources: [foolbox/models/__init__.py:1-10](), [foolbox/models/wrappers.py:1-49]()

## Available Model Wrappers

Foolbox provides several model wrappers to enhance model functionality for different purposes:

### TransformBoundsWrapper

`TransformBoundsWrapper` allows transforming the input bounds of a model. This is useful when working with models that expect inputs in different ranges (e.g., [0, 1] vs. [0, 255]).

Key features:
- Preserves original model behavior while changing input ranges
- Automatically rescales inputs from new bounds to original bounds
- Maintains model properties like `data_format`

Sources: [tests/test_models.py:139-181]()

### ThresholdingWrapper

`ThresholdingWrapper` applies a simple thresholding operation to input tensors before passing them to the wrapped model. This wrapper can be used to simulate binary or quantized inputs.

```python
class ThresholdingWrapper(Model):
    def __init__(self, model: Model, threshold: float):
        self._model = model
        self._threshold = threshold

    @property
    def bounds(self) -> Bounds:
        return self._model.bounds

    def __call__(self, inputs: T) -> T:
        min_, max_ = self._model.bounds
        x, restore_type = ep.astensor_(inputs)
        y = ep.where(x < self._threshold, min_, max_).astype(x.dtype)
        z = self._model(y)
        return restore_type(z)
```

The wrapper converts all input values below the threshold to the model's lower bound and all values equal to or above the threshold to the model's upper bound.

Sources: [foolbox/models/wrappers.py:9-23]()

### ExpectationOverTransformationWrapper

`ExpectationOverTransformationWrapper` implements Expectation over Transformation (EoT), a technique to improve adversarial example robustness against randomized defenses. It runs the model multiple times and returns the average prediction.

```python
class ExpectationOverTransformationWrapper(Model):
    def __init__(self, model: Model, n_steps: int = 16):
        self._model = model
        self._n_steps = n_steps

    @property
    def bounds(self) -> Bounds:
        return self._model.bounds

    def __call__(self, inputs: T) -> T:
        x, restore_type = ep.astensor_(inputs)

        for i in range(self._n_steps):
            z_t = self._model(x)

            if i == 0:
                z = z_t.expand_dims(0)
            else:
                z = ep.concatenate([z, z_t.expand_dims(0)], axis=0)

        z = z.mean(0)

        return restore_type(z)
```

This wrapper is particularly useful when attacking models with stochastic components or defenses. By averaging multiple runs, the gradient computation becomes more stable, allowing attacks to succeed despite randomization.

Sources: [foolbox/models/wrappers.py:26-49](), [examples/eot_attack_pytorch_resnet18.py:1-129]()

## Practical Usage of Model Wrappers

Model wrappers can be applied to any model implementation that follows the Foolbox `Model` interface. The following sequence diagram illustrates how model wrappers interact with attacks and models in a typical workflow:

```mermaid
sequenceDiagram
    participant User
    participant Attack
    participant Wrapper as "Model Wrapper"
    participant BaseModel as "Base Model"
    
    User->>Wrapper: Create wrapped model
    User->>Attack: Create attack
    User->>Attack: attack(wrapper, inputs, criterion)
    
    loop For each iteration
        Attack->>Wrapper: __call__(inputs)
        
        alt ExpectationOverTransformationWrapper
            loop n_steps times
                Wrapper->>BaseModel: __call__(inputs)
                BaseModel-->>Wrapper: predictions
            end
            Wrapper->>Wrapper: average predictions
        else ThresholdingWrapper
            Wrapper->>Wrapper: apply threshold
            Wrapper->>BaseModel: __call__(thresholded_inputs)
            BaseModel-->>Wrapper: predictions
        else TransformBoundsWrapper
            Wrapper->>Wrapper: transform inputs to original bounds
            Wrapper->>BaseModel: __call__(transformed_inputs)
            BaseModel-->>Wrapper: predictions
        end
        
        Wrapper-->>Attack: predictions
        Attack->>Attack: Generate new adversarial examples
    end
    
    Attack-->>User: Return adversarial examples
```

Sources: [tests/test_eot_wrapper.py:1-53](), [examples/eot_attack_pytorch_resnet18.py:37-125]()

## Examples

### Using TransformBoundsWrapper

The `TransformBoundsWrapper` allows you to easily change the input bounds of a model while preserving its behavior:

```python
# Create a model with bounds [0, 1]
model = PyTorchModel(resnet18(), bounds=(0, 1))

# Create a wrapper with new bounds [0, 255]
wrapped_model = TransformBoundsWrapper(model, (0, 255))

# Now you can use wrapped_model with inputs in range [0, 255]
# It will internally scale them to [0, 1] before passing to the original model
```

Sources: [tests/test_models.py:139-181]()

### Using ExpectationOverTransformationWrapper

The `ExpectationOverTransformationWrapper` is particularly useful for attacking models with random transformations:

```python
# Create a model with random transformations
rand_model = RandomizedResNet18().eval()
fmodel = PyTorchModel(rand_model, bounds=(0, 1))

# Wrap it with EoT
eot_model = ExpectationOverTransformationWrapper(fmodel, n_steps=16)

# Now attacks will be more effective against the randomized model
attack = LinfPGD()
advs, _, success = attack(eot_model, images, labels, epsilons=eps)
```

In the example above, the wrapper runs the model 16 times for each input and averages the results, making gradient computations more stable against randomness.

Sources: [examples/eot_attack_pytorch_resnet18.py:108-125]()

## Implementation Details

### Framework Compatibility

All model wrappers in Foolbox are framework-agnostic, meaning they can wrap models from any supported backend (PyTorch, TensorFlow, JAX, NumPy). This is achieved through the use of the EagerPy library, which provides a unified interface to tensor operations across frameworks.

### Bounds Transformation Logic

When using `TransformBoundsWrapper` or the `transform_bounds` method, the input transformation follows this formula:

```
x_new = (x_old - min_old) / (max_old - min_old) * (max_new - min_new) + min_new
```

Where:
- `x_old` is the input in the original bounds
- `min_old`, `max_old` are the original bounds
- `min_new`, `max_new` are the new bounds
- `x_new` is the transformed input in the new bounds

Sources: [tests/test_models.py:94-115]()

### Property Propagation

Model wrappers automatically propagate model properties like `data_format` to preserve compatibility with other parts of the Foolbox ecosystem, such as attacks that need this information:

```python
class TransformBoundsWrapper(Model):
    # Other methods...
    
    def __getattr__(self, name):
        # Forward all attributes except those explicitly defined
        return getattr(self._model, name)
```

Sources: [tests/test_models.py:239-271]()

## Best Practices

1. **Efficiency considerations**: `ExpectationOverTransformationWrapper` will run the model `n_steps` times for each input, which can significantly increase computational cost. Choose `n_steps` carefully based on your computational budget.

2. **Chaining wrappers**: Model wrappers can be chained to combine their functionality. For example, you can apply both bounds transformation and thresholding:

```python
model = PyTorchModel(resnet18(), bounds=(0, 1))
transformed_model = TransformBoundsWrapper(model, (0, 255))
thresholded_model = ThresholdingWrapper(transformed_model, threshold=127.5)
```

3. **Wrapper equivalence**: In some cases, using `transform_bounds` directly on models that support it may be more efficient than using `TransformBoundsWrapper`.

Sources: [tests/test_models.py:94-137]()

## Summary

Model wrappers in Foolbox provide a powerful and flexible way to extend model functionality without modifying the underlying model implementation. They are particularly useful for:

- Adapting models to work with different input ranges
- Adding thresholding capabilities
- Improving robustness of attacks against randomized defenses

By implementing the same interface as the models they wrap, wrappers can be seamlessly integrated into existing attack workflows.

---

# Page: Model Zoo

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/plot.rst](docs/modules/plot.rst)
- [docs/modules/types.rst](docs/modules/types.rst)
- [docs/modules/zoo.rst](docs/modules/zoo.rst)
- [foolbox/zoo/__init__.py](foolbox/zoo/__init__.py)
- [foolbox/zoo/common.py](foolbox/zoo/common.py)
- [foolbox/zoo/git_cloner.py](foolbox/zoo/git_cloner.py)
- [foolbox/zoo/model_loader.py](foolbox/zoo/model_loader.py)
- [foolbox/zoo/weights_fetcher.py](foolbox/zoo/weights_fetcher.py)
- [foolbox/zoo/zoo.py](foolbox/zoo/zoo.py)

</details>



## Purpose and Scope

The Foolbox Model Zoo provides functionality to access, download, and use pre-trained models for adversarial robustness research. It offers a convenient way to retrieve models from remote repositories and load them in a Foolbox-compatible format. This document details the Model Zoo's architecture, workflow, and usage. For information about model wrappers that adapt models from different frameworks, see [Model Wrappers](#4.2).

## Overview

The Model Zoo simplifies accessing pre-trained models through a unified interface. It handles downloading models from Git repositories, managing local storage, and converting them into Foolbox-compatible formats.

```mermaid
flowchart TD
    User["User"]
    GetModel["get_model()"]
    GitCloner["GitCloner"]
    ModelLoader["ModelLoader"]
    LocalRepo["Local Repository"]
    FoolboxModel["Foolbox Model"]
    
    User -->|"URL, parameters"| GetModel
    GetModel -->|"Clone repository"| GitCloner
    GitCloner -->|"Create local copy"| LocalRepo
    GetModel -->|"Load model"| ModelLoader
    ModelLoader -->|"Import module"| LocalRepo
    ModelLoader -->|"Call create()"| LocalRepo
    LocalRepo -->|"Return model"| FoolboxModel
    FoolboxModel -->|"Return to user"| User
```

Sources: [foolbox/zoo/zoo.py:9-52](). [foolbox/zoo/git_cloner.py:14-41](). [foolbox/zoo/model_loader.py:11-49]().

## Key Components

The Model Zoo consists of several components working together to provide access to pre-trained models:

```mermaid
classDiagram
    class get_model {
        +fetch model from repository
    }
    
    class GitCloner {
        +clone(git_uri, overwrite)
        -_clone_repo(git_uri, local_path)
    }
    
    class ModelLoader {
        +load(path, module_name, **kwargs)
        +get(key)
        -_import_module(path, module_name)
    }
    
    class DefaultLoader {
        +load(path, module_name, **kwargs)
    }
    
    class WeightsFetcher {
        +fetch_weights(weights_uri, unzip)
        -_download(file_path, url, directory)
        -_extract(directory, filename)
    }
    
    get_model --> GitCloner: uses
    get_model --> ModelLoader: uses
    ModelLoader <|-- DefaultLoader: extends
    get_model --> WeightsFetcher: may use
```

Sources: [foolbox/zoo/zoo.py:9-52](). [foolbox/zoo/git_cloner.py:14-51](). [foolbox/zoo/model_loader.py:11-49](). [foolbox/zoo/weights_fetcher.py:13-97]().

### 1. Model Retrieval (`get_model`)

The main entry point for accessing pre-trained models is the `get_model` function, which handles the entire process from downloading to instantiation.

```python
def get_model(url, module_name="foolbox_model", overwrite=False, **kwargs):
    # Clones repository and loads model
    # Returns a Foolbox-wrapped model instance
```

The function takes the following parameters:
- `url`: URL to the Git repository containing the model
- `module_name`: Name of the module to import (default: "foolbox_model")
- `overwrite`: Whether to overwrite an existing local copy
- `**kwargs`: Additional parameters passed to the model creator

Sources: [foolbox/zoo/zoo.py:9-52]().

### 2. Git Repository Management (`git_cloner.py`)

Handles cloning Git repositories to local storage:

- Uses SHA-256 hashing of the repository URL to create unique local paths
- Manages overwriting existing repositories if requested
- Stores repositories in the user's home directory under `.foolbox_zoo`

Sources: [foolbox/zoo/git_cloner.py:14-51](). [foolbox/zoo/common.py:5-14]().

### 3. Model Loading (`model_loader.py`)

Responsible for importing and instantiating models from cloned repositories:

- Imports the specified module from the repository
- Calls the module's `create()` function with provided parameters
- Returns a Foolbox-compatible model instance

The system supports custom model loaders, though only the `DefaultLoader` is implemented.

Sources: [foolbox/zoo/model_loader.py:11-49]().

### 4. Weights Fetching (`weights_fetcher.py`)

Provides utilities for downloading model weights separately from code:

- Downloads weights from specified URLs
- Supports extracting ZIP and TAR.GZ archives
- Manages local storage of weight files

Sources: [foolbox/zoo/weights_fetcher.py:13-97]().

## Using the Model Zoo

### Getting Pre-trained Models

To download and instantiate a model from a compatible repository:

```python
from foolbox import zoo

# Get a model from a compatible repository
url = "https://github.com/bethgelab/mnist_challenge.git"
model = zoo.get_model(url)

# Pass additional parameters to the model creator
model = zoo.get_model(url, preprocessing=dict(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]))
```

Sources: [foolbox/zoo/zoo.py:9-52]().

### Fetching Model Weights

For repositories that separate code and weights, you can use `fetch_weights`:

```python
from foolbox import zoo

# Download and extract weights
url = "https://github.com/MadryLab/mnist_challenge_models/raw/master/secret.zip"
weights_path = zoo.fetch_weights(url, unzip=True)

# Use weights_path in your model creation code
```

Sources: [foolbox/zoo/weights_fetcher.py:13-50]().

## Model Zoo Workflow

The following diagram illustrates the typical workflow when retrieving a model from the Model Zoo:

```mermaid
sequenceDiagram
    participant User
    participant get_model
    participant GitCloner
    participant ModelLoader
    participant Repository

    User->>get_model: get_model(url, **kwargs)
    get_model->>GitCloner: clone(url, overwrite)
    GitCloner->>GitCloner: Generate local path using SHA256
    GitCloner->>Repository: Clone repository
    GitCloner-->>get_model: Return local path
    get_model->>ModelLoader: load(local_path, module_name, **kwargs)
    ModelLoader->>Repository: Import module
    ModelLoader->>Repository: Call create(**kwargs)
    Repository-->>ModelLoader: Return model instance
    ModelLoader-->>get_model: Return model
    get_model-->>User: Return model
```

Sources: [foolbox/zoo/zoo.py:9-52](). [foolbox/zoo/git_cloner.py:14-51](). [foolbox/zoo/model_loader.py:11-49]().

## Creating Compatible Repositories

To create a repository compatible with the Foolbox Model Zoo, follow these requirements:

1. Include a module (default name: `foolbox_model.py`) with a `create()` function
2. The `create()` function should return a Foolbox-compatible model instance
3. If weights are separate, use `fetch_weights()` in your `create()` function

Example structure for a compatible repository:

```
repository/
├── foolbox_model.py  # Main entry point with create() function
├── model.py          # Actual model implementation
└── README.md         # Documentation
```

Example `foolbox_model.py`:

```python
from foolbox import PyTorchModel, TensorFlowModel
from .model import ModelImplementation

def create(preprocessing=None, **kwargs):
    # Create and return a Foolbox-compatible model
    model = ModelImplementation(**kwargs)
    
    # Wrap with appropriate Foolbox model wrapper
    return PyTorchModel(model, bounds=(0, 1), preprocessing=preprocessing)
```

Sources: [foolbox/zoo/zoo.py:12-48](). [foolbox/zoo/model_loader.py:13-49]().

## Available Example Repositories

The following repositories are examples of Model Zoo-compatible repositories:

| Repository | Description |
|------------|-------------|
| [foolbox-tensorflow-keras-applications](https://github.com/jonasrauber/foolbox-tensorflow-keras-applications) | Keras applications models for Foolbox |
| [AnalysisBySynthesis](https://github.com/bethgelab/AnalysisBySynthesis) | Analysis by synthesis models |
| [mnist_challenge](https://github.com/bethgelab/mnist_challenge) | MNIST adversarial robustness challenge models |
| [cifar10_challenge](https://github.com/bethgelab/cifar10_challenge) | CIFAR10 adversarial robustness challenge models |
| [convex_adversarial](https://github.com/bethgelab/convex_adversarial) | Convex adversarial models |
| [logit-pairing-foolbox](https://github.com/wielandbrendel/logit-pairing-foolbox) | Logit pairing models |
| [defensive-distillation](https://github.com/bethgelab/defensive-distillation) | Defensive distillation models |

Sources: [foolbox/zoo/zoo.py:31-39]().

## Integration with Foolbox

The Model Zoo integrates with the broader Foolbox architecture as a provider of pre-trained models for adversarial testing:

```mermaid
flowchart TD
    subgraph "Foolbox Library"
        AttackSystem["Attack System"]
        ModelSystem["Model System"]
        ModelZoo["Model Zoo"]
        Criteria["Criteria System"]
        Distances["Distance Metrics"]
    end
    
    ModelZoo -->|"Provides models to"| ModelSystem
    ModelSystem -->|"Used by"| AttackSystem
    Criteria -->|"Defines success for"| AttackSystem
    Distances -->|"Measures perturbations for"| AttackSystem
    
    subgraph "External Models"
        GitRepos["Git Repositories"]
        WeightFiles["Weight Files"]
    end
    
    GitRepos -->|"Cloned by"| ModelZoo
    WeightFiles -->|"Downloaded by"| ModelZoo
```

Sources: [foolbox/zoo/zoo.py:9-52](). [foolbox/zoo/weights_fetcher.py:13-97]().

## Storage Management

The Model Zoo manages downloaded repositories and weights in the user's home directory:

- Repositories are stored in `~/.foolbox_zoo/{hash}` where `{hash}` is the SHA-256 hash of the repository URL
- Weights are stored in `~/.foolbox_zoo/weights/{hash}` where `{hash}` is the SHA-256 hash of the weights URL

This approach ensures that:
1. Each repository and weight file has a unique location
2. Duplicate downloads are avoided
3. Storage can be manually cleared if needed

Sources: [foolbox/zoo/git_cloner.py:14-51](). [foolbox/zoo/weights_fetcher.py:13-97](). [foolbox/zoo/common.py:5-14]().

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [MANIFEST.in](MANIFEST.in)
- [README.rst](README.rst)
- [foolbox/VERSION](foolbox/VERSION)
- [foolbox/__init__.py](foolbox/__init__.py)
- [foolbox/attacks/ddn.py](foolbox/attacks/ddn.py)
- [foolbox/attacks/fast_gradient_method.py](foolbox/attacks/fast_gradient_method.py)
- [foolbox/attacks/hop_skip_jump.py](foolbox/attacks/hop_skip_jump.py)
- [foolbox/attacks/spatial_attack.py](foolbox/attacks/spatial_attack.py)
- [foolbox/attacks/spatial_attack_transformations.py](foolbox/attacks/spatial_attack_transformations.py)
- [foolbox/gradient_estimators.py](foolbox/gradient_estimators.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page covers advanced usage patterns and techniques for the Foolbox library beyond the basic attack executions. Here you'll find information on how to work efficiently with batches of inputs, how to attack models without gradients, and how to implement custom attack algorithms. For basic concepts and attack implementations, refer to [Core Concepts](#2) and [Attack Implementations](#3).

## Batch Processing

Foolbox is designed to efficiently process batches of inputs, allowing you to run adversarial attacks on multiple samples simultaneously. This is much more efficient than running individual attacks sequentially.

```mermaid
flowchart TD
    subgraph "Batch Processing Flow"
        A["Batch of Images"] --> B["Model Wrapper"]
        C["Batch of Labels"] --> D["Attack Instance"]
        B --> D
        D --> E["Batch of\nAdversarial Examples"]
    end
```

### Native Batch Support

All attack implementations in Foolbox have native batch support. When you pass a batch of inputs to an attack, it processes all examples simultaneously and returns a batch of adversarial examples:

```python
import foolbox as fb

# Create model and attack
fmodel = fb.PyTorchModel(model, bounds=(0, 1))
attack = fb.attacks.LinfPGD()

# Run attack on a batch of inputs
epsilons = [0.0, 0.001, 0.01, 0.03, 0.1, 0.3]
_, advs, success = attack(fmodel, images, labels, epsilons=epsilons)
```

The returned variables have the following shapes:
- `advs`: A tensor with shape `[len(epsilons), batch_size, ...]` containing adversarial examples
- `success`: A boolean tensor with shape `[len(epsilons), batch_size]` indicating which attacks succeeded

### Implementation Details

Attack implementations handle batches by tracking success flags and best perturbations for each sample in the batch. For example, in the DDN attack:

```python
# Initialize batch-wise tracking variables
best_l2 = worst_norm
best_delta = delta
adv_found = ep.zeros(x, len(x)).bool()

# Update best results for each sample in batch
is_both = ep.logical_and(is_adversarial, is_smaller)
best_l2 = ep.where(is_both, l2, best_l2)
best_delta = ep.where(atleast_kd(is_both, x.ndim), delta, best_delta)
```

This pattern allows early stopping for samples that have been successfully attacked while continuing to refine others, maximizing compute efficiency.

Sources: [foolbox/attacks/ddn.py:117-141]()

## Gradient Estimation

Gradient-based attacks like FGSM and PGD require access to the model's gradients. However, Foolbox provides techniques to estimate gradients when working with models that don't provide them, such as:

1. Models with non-differentiable operations
2. Black-box models where only the outputs are accessible
3. Models from frameworks without automatic differentiation

```mermaid
flowchart LR
    A["Gradient-Based Attack"] --> B["Model Without Gradients"]
    B --> C["Gradient Estimation"]
    C --> D["Approximate Gradients"]
    D --> A
    
    subgraph "Estimation Methods"
        E["Evolutionary Strategies (ES)"]
        F["Finite Differences"]
        G["SPSA"]
    end
    
    C --> E
    C --> F
    C --> G
```

### Evolutionary Strategies Gradient Estimator

Foolbox provides an evolutionary strategies (ES) gradient estimator that can wrap any gradient-based attack:

```python
from foolbox import gradient_estimators

# Create a gradient-free version of PGD attack
attack = gradient_estimators.es_gradient_estimator(
    foolbox.attacks.LinfPGD,
    samples=100,  # Number of samples for estimation
    sigma=0.1,    # Noise scale
    bounds=(0, 1),
    clip=True
)
```

The ES estimator works by:
1. Sampling random directions around the input
2. Evaluating the loss function at perturbed positions
3. Approximating the gradient based on these evaluations

### Implementation Details

The gradient estimator is implemented as a wrapper around attack classes. It overrides the `value_and_grad` method to provide gradient estimation:

```python
def value_and_grad(self, loss_fn, x):
    value = loss_fn(x)
    gradient = ep.zeros_like(x)
    
    for k in range(samples // 2):
        noise = ep.normal(x, shape=x.shape)
        pos_theta = x + sigma * noise
        neg_theta = x - sigma * noise
        
        pos_loss = loss_fn(pos_theta)
        neg_loss = loss_fn(neg_theta)
        
        gradient += (pos_loss - neg_loss) * noise
    
    gradient /= 2 * sigma * 2 * samples
    return value, gradient
```

This method approximates the gradient by evaluating the loss function at points in the vicinity of the input and computing finite differences.

Sources: [foolbox/gradient_estimators.py:7-53]()

## Decision-Based Attacks

When you don't have access to model gradients or even confidence scores, you can use decision-based attacks that only require the final classification decision (label):

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion)
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
    }
    
    class DecisionBasedAttacks {
        HopSkipJumpAttack
        BoundaryAttack
        SpatialAttack
    }
    
    Attack <|-- MinimizationAttack
    MinimizationAttack <|-- DecisionBasedAttacks
```

### HopSkipJump Attack

HopSkipJump is a powerful query-efficient decision-based attack that requires neither gradients nor probabilities:

```python
attack = fb.attacks.HopSkipJumpAttack(
    steps=64,
    initial_gradient_eval_steps=100,
    max_gradient_eval_steps=10000
)
```

The attack works through:
1. Binary search to find the decision boundary
2. Gradient estimation using random perturbations
3. Stepsize search to find optimal perturbation size

### Spatial Attack

Spatial Attack creates adversarial examples through rotations and translations rather than pixel-level modifications:

```python
attack = fb.attacks.SpatialAttack(
    max_translation=3,  # Maximum translation in pixels
    max_rotation=30,    # Maximum rotation in degrees
    grid_search=True    # Use grid search or random search
)
```

This attack is especially effective against CNNs that lack spatial invariance.

Sources: [foolbox/attacks/hop_skip_jump.py:28-383](), [foolbox/attacks/spatial_attack.py:19-141]()

## Custom Attacks

Foolbox provides a flexible architecture that makes it easy to implement custom attack algorithms while reusing common functionality:

```mermaid
flowchart TD
    A["Identify Attack Type"] --> B["Choose Base Class"]
    B --> C["Implement Required Methods"]
    C --> D["Test Attack"]
    
    subgraph "Base Classes"
        E["Attack"]
        F["MinimizationAttack"]
        G["FixedEpsilonAttack"]
    end
    
    B --> E
    B --> F
    B --> G
```

### Attack Types

Foolbox provides several base classes for different types of attacks:

1. `Attack`: Base class for all attacks
2. `MinimizationAttack`: For attacks that minimize a distance metric (e.g., DDN)
3. `FixedEpsilonAttack`: For attacks with a fixed epsilon bound (e.g., FGSM)

### Implementing a Custom Attack

To implement a custom attack:

1. Choose an appropriate base class
2. Override the `run` method 
3. Implement attack logic using EagerPy tensors for framework compatibility

Example template for a minimization attack:

```python
class MyCustomAttack(MinimizationAttack):
    distance = l2  # Choose appropriate distance metric
    
    def __init__(self, param1, param2):
        self.param1 = param1
        self.param2 = param2
    
    def run(self, model, inputs, criterion, *, early_stop=None, **kwargs):
        # Convert inputs to EagerPy tensors
        x, restore_type = ep.astensor_(inputs)
        
        # Attack implementation using EagerPy operations
        # ...
        
        # Return adversarial examples
        return restore_type(x_adv)
```

EagerPy provides a consistent API across different frameworks (PyTorch, TensorFlow, JAX), allowing your attack to work with all supported frameworks.

Sources: [foolbox/attacks/ddn.py:36-159](), [foolbox/attacks/fast_gradient_method.py:10-100]()

## Batch Attenuation

When working with large batches, you might want to attenuate the attack parameters for each sample based on its difficulty or properties. Foolbox enables fine-grained control over per-sample attack parameters.

### Per-Sample Parameters

Many attacks support per-sample parameters, allowing you to:
- Use different epsilon values for different samples
- Apply varying strength to different parts of your batch
- Track and update parameters based on attack progress

For example, in the DDN attack, epsilon values are tracked and adjusted separately for each sample:

```python
# Initialize per-sample epsilon values
epsilon = self.init_epsilon * ep.ones(x, len(x))

# Update epsilon based on adversarial status
epsilon = epsilon * ep.where(
    is_adversarial, 1.0 - self.gamma, 1.0 + self.gamma
)
```

This approach allows the attack to dynamically adjust its strength for each sample based on whether it successfully creates an adversarial example.

Sources: [foolbox/attacks/ddn.py:114-149]()

## Handling Different Model Types

Foolbox supports models from various frameworks, and handling the differences between them requires some advanced techniques:

```mermaid
flowchart TD
    A["Model"] --> B["PyTorchModel"]
    A --> C["TensorFlowModel"]
    A --> D["JAXModel"]
    A --> E["NumPyModel"]
    
    F["With Gradients"] --> G["Direct Gradient\nComputation"]
    H["Without Gradients"] --> I["Gradient Estimation"]
    
    B --> F
    C --> F
    D --> F
    E --> H
    
    H --- J["Decision-Based\nAttacks"]
    H --- I
```

### Working with Different Frameworks

When implementing custom attacks or utilities, you can use the EagerPy library to write framework-agnostic code:

```python
def rotate_and_shift(inputs, translation=(0.0, 0.0), rotation=0.0):
    if isinstance(inputs, TensorFlowTensor):
        transformed_tensor = transform_tf(inputs, translation, rotation)
    elif isinstance(inputs, PyTorchTensor):
        transformed_tensor = transform_pt(inputs, translation, rotation)
    else:
        raise NotImplementedError()
        
    return transformed_tensor
```

This pattern allows you to provide optimized implementations for each framework while maintaining a consistent API.

### Tensor Operations

When working with tensors in Foolbox, always use EagerPy operations rather than framework-specific ones:

```python
# Instead of this (framework-specific):
# norm = torch.norm(delta, p=2, dim=-1)

# Use this (framework-agnostic):
norm = ep.norms.l2(flatten(delta), axis=-1)
```

This ensures your code works across all supported frameworks.

Sources: [foolbox/attacks/spatial_attack_transformations.py:8-275]()

---

These advanced techniques will help you get the most out of Foolbox for testing and evaluating the robustness of machine learning models against adversarial attacks. By leveraging batch processing, gradient estimation, and custom attacks, you can create sophisticated evaluation setups tailored to your specific needs.

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_attacks.py](tests/test_attacks.py)
- [tests/test_attacks_base.py](tests/test_attacks_base.py)
- [tests/test_attacks_raise.py](tests/test_attacks_raise.py)
- [tests/test_binarization_attack.py](tests/test_binarization_attack.py)
- [tests/test_brendel_bethge_attack.py](tests/test_brendel_bethge_attack.py)
- [tests/test_dataset_attack.py](tests/test_dataset_attack.py)
- [tests/test_hsj_attack.py](tests/test_hsj_attack.py)
- [tests/test_spatial_attack.py](tests/test_spatial_attack.py)

</details>



This page describes how Foolbox handles batches of inputs when performing adversarial attacks on machine learning models. Batch processing allows users to efficiently generate adversarial examples for multiple inputs simultaneously, improving computational efficiency and enabling parallel evaluation of attack algorithms.

## Overview

Foolbox is designed to work with batched inputs by default. When running attacks, data is processed in batches rather than individual samples, allowing for efficient computation, especially when using hardware accelerators like GPUs. All components in Foolbox (models, attacks, criteria) are designed to operate on batches of inputs.

```mermaid
flowchart LR
    subgraph "Batch Processing Flow"
        A["Batch of\nInputs"] --> B["Model"]
        B --> C["Attack\nAlgorithm"]
        C --> D["Batch of\nAdversarial\nExamples"]
    end
```

Sources: [tests/test_attacks.py:204-209](), [tests/conftest.py:85-87]()

## Input Format and Batching

In Foolbox, inputs are represented as tensors with a batch dimension as the first dimension. The library uses EagerPy for tensor abstraction, which allows it to work with different frameworks like PyTorch, TensorFlow, JAX, and NumPy.

### Batch Dimensions

A typical input tensor in Foolbox has the shape `(batch_size, channels, height, width)` for image data in channels-first format, or `(batch_size, height, width, channels)` for channels-last format, depending on the model's expected input format.

```mermaid
flowchart TD
    subgraph "Batch Tensor Structure"
        A["Input Tensor\n(batch_size, channels, height, width)"] --> B["Sample 1"]
        A --> C["Sample 2"]
        A --> D["..."]
        A --> E["Sample N"]
    end
```

Sources: [tests/conftest.py:67-88](), [tests/conftest.py:157-173]()

### Creating Batches

Batches can be created using the `samples` function from Foolbox, which loads samples from datasets like "imagenet", "cifar10", or "mnist" with a specified batch size:

```mermaid
flowchart LR
    A["fbn.samples(fmodel,\ndataset='imagenet',\nbatchsize=8)"] --> B["x, y\nBatched inputs and labels"]
```

Sources: [tests/conftest.py:85-87](), [tests/conftest.py:134-137](), [tests/conftest.py:151-153]()

## Running Attacks on Batches

All attack implementations in Foolbox are designed to work with batches of inputs. When an attack is called, it processes the entire batch at once and returns a batch of adversarial examples.

### Attack Call Structure

```mermaid
sequenceDiagram
    participant User
    participant Attack
    participant Model
    participant Criterion
    
    User->>Attack: attack(fmodel, x, y, epsilons)
    Attack->>Model: Process batched inputs
    Model-->>Attack: Return batched predictions
    Attack->>Criterion: Evaluate batch success
    Criterion-->>Attack: Return batch of success flags
    Attack-->>User: Return batch of adversarials, clipped adversarials, and success flags
```

Sources: [tests/test_attacks.py:205-207](), [tests/test_attacks.py:298-302]()

### Attack Output Format

When an attack is called, it returns three values:
1. Raw adversarial examples (potentially outside model bounds)
2. Clipped adversarial examples (within model bounds)
3. Success flags indicating which examples in the batch were successfully attacked

All these outputs maintain the batch dimension, so for N input samples, you get N adversarial examples and N success flags.

Sources: [tests/test_attacks.py:26-27](), [tests/test_attacks_base.py:26-32]()

## Batch Processing Performance

Batch processing offers significant performance advantages compared to processing samples one by one, especially when using GPUs or other accelerators. However, the batch size needs to be balanced against available memory.

### Memory Considerations

```mermaid
flowchart LR
    subgraph "Batch Size Trade-offs"
        A["Small Batch Size"] --> B["Lower Memory Usage\nLower Throughput"]
        C["Large Batch Size"] --> D["Higher Memory Usage\nHigher Throughput"]
    end
```

The optimal batch size depends on:
- Available GPU memory
- Model size
- Input dimensions
- Attack complexity

## Working with Batch Results

After running an attack on a batch of inputs, you typically want to analyze the results. Foolbox provides utilities for working with batched results.

### Measuring Attack Success

The `accuracy` function in Foolbox can be used to measure the success of an attack on a batch:

```mermaid
flowchart LR
    A["advs, _, success = attack(fmodel, x, y)"] --> B["adv_acc = fbn.accuracy(fmodel, advs, y)"]
    B --> C["if adv_acc < initial_acc:\nattack successful"]
```

Sources: [tests/test_attacks.py:208-211](), [tests/test_attacks.py:301-305]()

### Processing Individual Results

When you need to work with individual samples from a batch, you can use standard indexing on the returned tensors:

```mermaid
flowchart TD
    A["advs, _, success = attack(fmodel, x, y)"] --> B["For each sample i in batch:"]
    B --> C["if success[i]:\nProcess advs[i]"]
```

## Handling Variable Batch Sizes

Foolbox can handle different batch sizes, allowing you to adjust the batch size based on available resources or specific use cases.

```mermaid
flowchart TD
    A["Define batch size based\non available resources"] --> B["Create batches\nusing fbn.samples()"]
    B --> C["Run attack on batch"]
    C --> D["Process batch results"]
```

Sources: [tests/conftest.py:85-87](), [tests/conftest.py:151-153](), [tests/conftest.py:233-236]()

## Stochastic Attacks and Batch Processing

Some attacks in Foolbox are stochastic, meaning they may produce different results each time they're run. When dealing with stochastic attacks, you may need to run the attack multiple times to achieve better results.

```mermaid
flowchart LR
    A["if attack_is_stochastic:"] --> B["Run attack\nmultiple times"]
    B --> C["Select best results\nacross runs"]
```

Sources: [tests/test_attacks.py:201-211](), [tests/test_attacks.py:294-305]()

## Automatic Batch Processing in Attack Implementations

All attack implementations in Foolbox handle batch processing internally. The attack base classes define an interface that ensures all attack implementations work with batched inputs.

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, epsilons)
        +repeat(times)
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
    }
    
    Attack <|-- MinimizationAttack
    Attack <|-- FixedEpsilonAttack
    
    MinimizationAttack <|-- ConcreteAttacks
    FixedEpsilonAttack <|-- ConcreteAttacks
```

Sources: [tests/test_attacks.py:15-179]()

## Conclusion

Batch processing is a fundamental aspect of working with Foolbox. By understanding how to create and work with batches of inputs, you can efficiently generate adversarial examples for multiple samples simultaneously, making better use of computational resources. All attack implementations in Foolbox are designed to work with batched inputs by default, making it straightforward to apply attacks to multiple samples at once.

---

# Page: Gradient Estimation

# Gradient Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [foolbox/attacks/boundary_attack.py](foolbox/attacks/boundary_attack.py)
- [foolbox/attacks/brendel_bethge.py](foolbox/attacks/brendel_bethge.py)
- [foolbox/attacks/ddn.py](foolbox/attacks/ddn.py)
- [foolbox/attacks/deepfool.py](foolbox/attacks/deepfool.py)
- [foolbox/attacks/fast_gradient_method.py](foolbox/attacks/fast_gradient_method.py)
- [foolbox/attacks/hop_skip_jump.py](foolbox/attacks/hop_skip_jump.py)
- [foolbox/attacks/spatial_attack.py](foolbox/attacks/spatial_attack.py)
- [foolbox/attacks/spatial_attack_transformations.py](foolbox/attacks/spatial_attack_transformations.py)
- [foolbox/gradient_estimators.py](foolbox/gradient_estimators.py)

</details>



## Purpose and Scope

This document covers techniques for estimating gradients in Foolbox when working with models that do not provide gradient information. This is particularly useful for creating adversarial examples against black-box models where direct access to gradients is not available. For information about implementing your own attack algorithms, see [Custom Attacks](#5.3).

## Introduction to Gradient Estimation

Gradient estimation enables the application of gradient-based attack algorithms to models where analytical gradients are not available. This represents an important capability for real-world adversarial scenarios where an attacker may only have query access to a model (input-output pairs) without access to model internals.

```mermaid
flowchart TB
    subgraph "Adversarial Attack Workflow"
        A["Input Image"] --> B["Model Query"]
        B --> C["Evaluate Loss"]
        C --> D["Compute Gradient"]
        D --> E["Generate Perturbation"]
        E --> F["Perturbed Image"]
        F --> B
    end

    subgraph "Types of Access"
        W["White-box Access"]
        G["Gray-box Access"]
        B2["Black-box Access"]
    end

    W -.- |"Direct analytical gradients"| D
    G -.- |"Substitute model gradients"| D
    B2 -.- |"Requires Gradient Estimation"| D
```

Sources: [foolbox/gradient_estimators.py:1-56]()

## Evolutionary Strategies Gradient Estimator

Foolbox provides a reusable gradient estimator based on Evolutionary Strategies (ES). This approach uses random sampling to approximate gradients without requiring backpropagation through the model.

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, ...)
        +run(model, inputs, criterion, ...)
    }
    
    class GradientBasedAttack {
        +value_and_grad(loss_fn, x)
    }
    
    class ESGradientEstimator {
        +value_and_grad(loss_fn, x)
    }
    
    Attack <|-- GradientBasedAttack
    GradientBasedAttack <|-- ESGradientEstimator
    
    note for ESGradientEstimator "Wraps an attack class to provide\ngradient estimation capabilities"
```

Sources: [foolbox/gradient_estimators.py:7-53]()

### Implementation Details

The ES gradient estimator works by:

1. Sampling random perturbations from a normal distribution
2. Evaluating the loss function at points offset by these perturbations
3. Approximating the gradient by computing how these perturbations affect the loss

The gradient is estimated using the following formula:

$$\nabla f(x) \approx \frac{1}{2\sigma n} \sum_{i=1}^{n} (f(x + \sigma\epsilon_i) - f(x - \sigma\epsilon_i))\epsilon_i$$

Where:
- $f$ is the loss function
- $x$ is the input
- $\sigma$ is the perturbation scale
- $\epsilon_i$ are random noise samples
- $n$ is the number of samples

```python
def value_and_grad(self, loss_fn, x):
    value = loss_fn(x)
    gradient = ep.zeros_like(x)
    
    for k in range(samples // 2):
        noise = ep.normal(x, shape=x.shape)
        
        pos_theta = x + sigma * noise
        neg_theta = x - sigma * noise
        
        if clip:
            pos_theta = pos_theta.clip(*bounds)
            neg_theta = neg_theta.clip(*bounds)
        
        pos_loss = loss_fn(pos_theta)
        neg_loss = loss_fn(neg_theta)
        
        gradient += (pos_loss - neg_loss) * noise
    
    gradient /= 2 * sigma * samples
    return value, gradient
```

Sources: [foolbox/gradient_estimators.py:24-49]()

### Usage

The ES gradient estimator is applied by wrapping an existing attack class:

```python
# Example usage
PGDAttackWithESGradients = es_gradient_estimator(
    LinfPGD,
    samples=100,
    sigma=0.01,
    bounds=(0, 1),
    clip=True
)

attack = PGDAttackWithESGradients()
```

Key parameters for the ES gradient estimator:

| Parameter | Description | Effect on Performance |
|-----------|-------------|----------------------|
| `samples` | Number of samples used for estimation | More samples = more accurate but slower |
| `sigma` | Scale of the random perturbations | Smaller sigma = more local but noisier gradient |
| `bounds` | Input bounds for the model | Ensures samples stay in valid range |
| `clip` | Whether to clip perturbed samples | Maintains valid inputs during estimation |

Sources: [foolbox/gradient_estimators.py:7-56]()

## Attack-Specific Gradient Estimation

In addition to the reusable ES gradient estimator, some attacks implement their own gradient estimation techniques tailored to their specific approach.

### HopSkipJump Attack Gradient Estimation

The HopSkipJump attack uses a custom gradient estimation technique as part of its decision-based attack algorithm:

```mermaid
flowchart TD
    A["Input Image"] --> B["Project to Decision Boundary"]
    B --> C["Estimate Gradient at Boundary"]
    C --> D["Take Step in Gradient Direction"]
    D --> E["Project Back to Decision Boundary"]
    E --> F["Successful Adversarial Example?"]
    F -->|"No"| C
    F -->|"Yes"| G["Return Adversarial Example"]
    
    subgraph "Gradient Estimation"
        H["Sample Random Directions"] --> I["Query Model with Perturbed Inputs"]
        I --> J["Compute Direction with Highest Success Rate"]
        J --> K["Approximate Gradient Direction"]
    end
    
    C --- H
```

The gradient estimation in HopSkipJump:

1. Generates random perturbation directions (uniform or Gaussian depending on the constraint)
2. Evaluates the model's decision on these perturbed inputs
3. Uses the model's decisions to estimate the gradient direction

Sources: [foolbox/attacks/hop_skip_jump.py:237-295]()

### Implementation Details of HopSkipJump Gradient Estimation

```python
def approximate_gradients(
    self,
    is_adversarial,
    x_advs,
    steps,
    delta,
):
    # Sample random directions
    noise_shape = tuple([steps] + list(x_advs.shape))
    if self.constraint == "l2":
        rv = ep.normal(x_advs, noise_shape)
    elif self.constraint == "linf":
        rv = ep.uniform(x_advs, low=-1, high=1, shape=noise_shape)
        
    # Normalize directions
    rv /= ep.norms.l2(flatten(rv, keep=1), -1) + 1e-12
    
    # Scale by delta
    scaled_rv = delta * rv
    
    # Generate perturbed points
    perturbed = x_advs + scaled_rv
    
    # Query model for each perturbed point
    decisions = [is_adversarial(perturbed[step]) for step in range(steps)]
    multipliers = ep.stack(decisions, 0)
    
    # Calculate gradient direction
    grad = ep.mean(multipliers * rv, axis=0)
    grad /= ep.norms.l2(grad) + 1e-12
    
    return grad
```

Sources: [foolbox/attacks/hop_skip_jump.py:237-295]()

## Decision-Based vs. Gradient-Based Attacks

Understanding the role of gradient estimation requires knowing the different types of attacks in Foolbox:

```mermaid
graph TD
    A["Adversarial Attacks in Foolbox"] --> B["Gradient-Based Attacks"]
    A --> C["Decision-Based Attacks"]
    A --> D["Score-Based Attacks"]
    
    B --> E["FGSM"]
    B --> F["PGD"]
    B --> G["DeepFool"]
    B --> H["DDN"]
    
    C --> I["Boundary Attack"]
    C --> J["HopSkipJump Attack"]
    
    D --> K["NES"]
    
    subgraph "Gradient Access"
        L["Direct Gradient Access"]
        M["Gradient Estimation"]
        N["No Gradient Needed"]
    end
    
    L --- B
    M --- C
    M --- D
    N --- C
```

Sources: [foolbox/attacks/boundary_attack.py:1-402](), [foolbox/attacks/hop_skip_jump.py:28-383](), [foolbox/attacks/ddn.py:1-159](), [foolbox/attacks/deepfool.py:1-255](), [foolbox/attacks/fast_gradient_method.py:1-100]()

### When to Use Gradient Estimation

| Attack Type | Access Level | Gradient Requirement | When to Use Gradient Estimation |
|-------------|--------------|----------------------|--------------------------------|
| Gradient-Based | White-box | Direct gradients | When model does not provide gradients |
| Decision-Based | Black-box | No gradients | For improved efficiency in some attacks (e.g., HopSkipJump) |
| Score-Based | Black-box | Estimated gradients | Always (uses probability scores to estimate gradients) |

Sources: [foolbox/gradient_estimators.py:1-56](), [foolbox/attacks/hop_skip_jump.py:28-383]()

## Practical Considerations

### Efficiency vs. Accuracy Trade-offs

When using gradient estimation, several trade-offs should be considered:

1. **Number of samples**: More samples produce more accurate gradient estimates but require more model queries
2. **Perturbation magnitude (sigma)**: Smaller values give more local estimates but may be noisier
3. **Query budget**: Some real-world scenarios limit the number of model queries

### Example: Tuning HopSkipJump's Gradient Estimation

The HopSkipJump attack gradually increases the number of gradient estimation steps:

```python
# Choose number of gradient estimation steps
num_gradient_estimation_steps = int(
    min([
        self.initial_num_evals * math.sqrt(step + 1), 
        self.max_num_evals
    ])
)
```

This adaptive approach balances efficiency in early steps with accuracy in later steps.

Sources: [foolbox/attacks/hop_skip_jump.py:149-154]()

### Alternative to Gradient Estimation

For truly black-box scenarios, purely decision-based attacks like the Boundary Attack may be preferred as they don't rely on gradient estimation:

```mermaid
flowchart TD
    A["Choose Attack Strategy"] -->|"Gradient information available"| B["Direct Gradient-Based Attacks"]
    A -->|"Only query access,\nmany queries allowed"| C["Attacks with Gradient Estimation"]
    A -->|"Only query access,\nstrict query limit"| D["Pure Decision-Based Attacks"]
    
    B --> E["FGSM, PGD, DDN, etc."]
    C --> F["HopSkipJump, ES-Wrapped Attacks"]
    D --> G["Boundary Attack, Spatial Attack"]
```

Sources: [foolbox/attacks/boundary_attack.py:30-284](), [foolbox/attacks/spatial_attack.py:19-142]()

## Integration with Attack Framework

The gradient estimator in Foolbox is designed to integrate seamlessly with the existing attack framework:

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, epsilons)
        +run(model, inputs, criterion, ...)
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
    }
    
    class es_gradient_estimator {
        <<function>>
        +__call__(AttackCls, samples, sigma, bounds, clip)
    }
    
    class AttackWithESGradientEstimator {
        +value_and_grad(loss_fn, x)
    }
    
    Attack <|-- MinimizationAttack
    Attack <|-- FixedEpsilonAttack
    MinimizationAttack <-- es_gradient_estimator : "wraps"
    es_gradient_estimator --> AttackWithESGradientEstimator : "creates"
    AttackWithESGradientEstimator --|> MinimizationAttack
```

Sources: [foolbox/gradient_estimators.py:7-56]()

## Summary

Gradient estimation allows gradient-based attack algorithms to be applied to models where direct gradient information is not available. Foolbox provides both a reusable Evolutionary Strategies-based gradient estimator and attack-specific estimation techniques like those in the HopSkipJump attack.

When using gradient estimation, consider the trade-offs between estimation accuracy, computational efficiency, and query budget. For extremely restricted black-box scenarios, consider purely decision-based attacks that don't rely on gradients at all.

---

# Page: Custom Attacks

# Custom Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/attacks.rst](docs/modules/attacks.rst)
- [foolbox/attacks/__init__.py](foolbox/attacks/__init__.py)
- [foolbox/attacks/base.py](foolbox/attacks/base.py)
- [foolbox/attacks/basic_iterative_method.py](foolbox/attacks/basic_iterative_method.py)
- [foolbox/attacks/carlini_wagner.py](foolbox/attacks/carlini_wagner.py)
- [foolbox/attacks/gradient_descent_base.py](foolbox/attacks/gradient_descent_base.py)
- [foolbox/attacks/projected_gradient_descent.py](foolbox/attacks/projected_gradient_descent.py)
- [foolbox/criteria.py](foolbox/criteria.py)
- [foolbox/distances.py](foolbox/distances.py)
- [guide/.vuepress/config.js](guide/.vuepress/config.js)
- [guide/.vuepress/public/CNAME](guide/.vuepress/public/CNAME)
- [guide/.vuepress/public/logo.png](guide/.vuepress/public/logo.png)
- [guide/.vuepress/public/logo_alpha.png](guide/.vuepress/public/logo_alpha.png)
- [guide/README.md](guide/README.md)
- [guide/guide/README.md](guide/guide/README.md)
- [guide/guide/adding_attacks.md](guide/guide/adding_attacks.md)
- [guide/guide/development.md](guide/guide/development.md)
- [guide/guide/examples.md](guide/guide/examples.md)
- [guide/guide/getting-started.md](guide/guide/getting-started.md)

</details>



This page explains how to implement custom adversarial attack algorithms in Foolbox. It covers the attack system architecture, the abstract base classes you should extend, and provides detailed guidance on implementing both fixed-epsilon and minimization attacks. For information about using existing attacks, see [Attack Implementations](#3).

## Attack System Architecture

Foolbox provides an extensible architecture for implementing adversarial attacks. The library includes abstract base classes that define common interfaces and functionality, making it easy to implement new attacks while reusing common components.

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, epsilons)
        +repeat(times)
    }
    
    class AttackWithDistance {
        <<abstract>>
        +distance
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
    }
    
    Attack <|-- AttackWithDistance
    AttackWithDistance <|-- MinimizationAttack
    AttackWithDistance <|-- FixedEpsilonAttack
    
    class CustomMinimizationAttack {
        +distance = l2
        +run()
    }
    
    class CustomFixedEpsilonAttack {
        +distance = linf
        +run()
    }
    
    MinimizationAttack <|-- CustomMinimizationAttack
    FixedEpsilonAttack <|-- CustomFixedEpsilonAttack
```

Sources: [foolbox/attacks/base.py:24-202](foolbox/attacks/base.py:24-202), [foolbox/attacks/base.py:337-440](foolbox/attacks/base.py:337-440), [foolbox/attacks/base.py:204-336](foolbox/attacks/base.py:204-336)

## Attack Base Classes

Foolbox defines a hierarchy of abstract base classes for implementing attacks. Understanding these classes is essential for creating custom attacks.

### Attack

`Attack` is the top-level abstract base class that all attacks should inherit from, either directly or indirectly. It defines two abstract methods:

- `__call__(model, inputs, criterion, epsilons)`: Executes the attack and returns the adversarial examples
- `repeat(times)`: Returns a new attack that repeats the original attack and keeps the best results

In practice, you usually won't subclass `Attack` directly but will instead use one of its subclasses.

Sources: [foolbox/attacks/base.py:24-66](foolbox/attacks/base.py:24-66)

### AttackWithDistance

`AttackWithDistance` extends `Attack` by adding a `distance` property that specifies the distance metric used to measure perturbation magnitude. It provides a default implementation of `repeat()` that uses the `Repeated` class.

Sources: [foolbox/attacks/base.py:73-80](foolbox/attacks/base.py:73-80)

### FixedEpsilonAttack

`FixedEpsilonAttack` is suitable for implementing attacks that try to find adversarial examples within a fixed perturbation budget (epsilon). Examples include FGSM, PGD, and Basic Iterative Method. This class provides a concrete implementation of `__call__()` and requires you to implement just the `run()` method.

Sources: [foolbox/attacks/base.py:204-336](foolbox/attacks/base.py:204-336)

### MinimizationAttack

`MinimizationAttack` is designed for attacks that aim to find adversarial examples with minimal perturbation, like Carlini-Wagner or DeepFool. Similar to `FixedEpsilonAttack`, it provides a concrete implementation of `__call__()` and requires implementing the `run()` method.

Sources: [foolbox/attacks/base.py:337-440](foolbox/attacks/base.py:337-440)

## Implementing Custom Attacks

The process of implementing a custom attack involves selecting the appropriate base class and implementing the required methods. The following diagram illustrates this process:

```mermaid
flowchart TD
    A["Determine Attack Type"] --> B{"Fixed Epsilon or Minimization?"}
    B -->|"Fixed Epsilon"| C["Subclass FixedEpsilonAttack"]
    B -->|"Minimization"| D["Subclass MinimizationAttack"]
    
    C --> E["Specify distance property"]
    D --> F["Specify distance property"]
    
    E --> G["Implement run() method"]
    F --> H["Implement run() method"]
    
    G --> I["Test attack"]
    H --> I
```

### Choosing the Right Base Class

- Choose `FixedEpsilonAttack` if your attack:
  - Works with a fixed perturbation budget (epsilon)
  - Tries to find adversarial examples within that budget

- Choose `MinimizationAttack` if your attack:
  - Aims to find adversarial examples with minimal perturbation
  - Can benefit from early stopping when a perturbation is small enough

Sources: [foolbox/attacks/base.py:204-205](foolbox/attacks/base.py:204-205), [foolbox/attacks/base.py:337-340](foolbox/attacks/base.py:337-340)

## Implementing a Fixed Epsilon Attack

To implement a custom attack that extends `FixedEpsilonAttack`, follow these steps:

1. Create a new class that inherits from `FixedEpsilonAttack`
2. Define the `distance` property, pointing to one of the distance metrics in `foolbox.distances` (e.g., `l1`, `l2`, `linf`)
3. Implement the `run` method with the following signature:
   ```python
   def run(self, model, inputs, criterion, *, epsilon, **kwargs)
   ```

The `run` method should:
- Generate perturbed inputs that are adversarial according to the criterion
- Keep perturbation magnitude less than or equal to epsilon
- Return the perturbed inputs

Here's a simplified template for implementing a `FixedEpsilonAttack`:

```python
from foolbox.attacks.base import FixedEpsilonAttack
from foolbox.distances import l2  # or other distance metrics

class MyCustomAttack(FixedEpsilonAttack):
    distance = l2  # specify the distance metric
    
    def __init__(self, param1=default1, param2=default2):
        # Store attack parameters
        self.param1 = param1
        self.param2 = param2
    
    def run(self, model, inputs, criterion, *, epsilon, **kwargs):
        # Implement your attack logic here
        # 1. Convert inputs to appropriate tensor format
        # 2. Generate adversarial examples within epsilon budget
        # 3. Return perturbed inputs
        
        # For reference, see existing implementations like PGD
        pass
```

The `run` method is called by the parent class's `__call__` method, which handles:
- Converting inputs to tensors
- Checking that inputs are within model bounds
- Converting criterion to standardized form
- Clipping perturbations to epsilon
- Checking which perturbed inputs are adversarial
- Converting results back to the original tensor type

Example: The Projected Gradient Descent (PGD) attack is a good reference implementation of `FixedEpsilonAttack`:

Sources: [foolbox/attacks/projected_gradient_descent.py:9-84](foolbox/attacks/projected_gradient_descent.py:9-84), [foolbox/attacks/base.py:208-217](foolbox/attacks/base.py:208-217)

## Implementing a Minimization Attack

To implement a custom attack that extends `MinimizationAttack`, follow these steps:

1. Create a new class that inherits from `MinimizationAttack`
2. Define the `distance` property, pointing to one of the distance metrics in `foolbox.distances`
3. Implement the `run` method with the following signature:
   ```python
   def run(self, model, inputs, criterion, *, early_stop=None, **kwargs)
   ```

The `run` method should:
- Find adversarial examples with minimal perturbation
- Optionally use early_stop as a threshold to stop when perturbation is small enough
- Return the perturbed inputs

Here's a simplified template for implementing a `MinimizationAttack`:

```python
from foolbox.attacks.base import MinimizationAttack
from foolbox.distances import l2  # or other distance metrics

class MyCustomMinimizationAttack(MinimizationAttack):
    distance = l2  # specify the distance metric
    
    def __init__(self, param1=default1, param2=default2):
        # Store attack parameters
        self.param1 = param1
        self.param2 = param2
    
    def run(self, model, inputs, criterion, *, early_stop=None, **kwargs):
        # Implement your attack logic here
        # 1. Convert inputs to appropriate tensor format
        # 2. Minimize perturbation to find adversarial examples
        # 3. Use early_stop if provided
        # 4. Return perturbed inputs
        
        # For reference, see existing implementations like Carlini-Wagner
        pass
```

The parent class's `__call__` method will:
- Convert inputs to tensors
- Check that inputs are within model bounds
- Convert criterion to standardized form
- Clip perturbations to requested epsilons (if any)
- Check which perturbed inputs are adversarial
- Return adversarial examples

Example: The Carlini-Wagner attack is a good reference implementation of `MinimizationAttack`:

Sources: [foolbox/attacks/carlini_wagner.py:27-199](foolbox/attacks/carlini_wagner.py:27-199), [foolbox/attacks/base.py:341-356](foolbox/attacks/base.py:341-356)

## Using Distance Metrics

Distance metrics in Foolbox are used to measure the magnitude of perturbations. When implementing a custom attack, you need to specify which distance metric your attack uses via the `distance` property.

```mermaid
classDiagram
    class Distance {
        <<abstract>>
        +__call__(reference, perturbed)
        +clip_perturbation(references, perturbed, epsilon)
    }
    
    class LpDistance {
        +__init__(p)
        +__call__(references, perturbed)
        +clip_perturbation(references, perturbed, epsilon)
    }
    
    Distance <|-- LpDistance
    
    class l0 {
        LpDistance(0)
    }
    
    class l1 {
        LpDistance(1)
    }
    
    class l2 {
        LpDistance(2)
    }
    
    class linf {
        LpDistance(inf)
    }
    
    LpDistance -- l0
    LpDistance -- l1
    LpDistance -- l2
    LpDistance -- linf
```

Foolbox provides the following distance metrics:
- `l0`: L0 distance (counts the number of modified components)
- `l1`: L1 distance (Manhattan distance)
- `l2`: L2 distance (Euclidean distance)
- `linf`: L∞ distance (maximum absolute change to any component)

To use a distance metric in your custom attack, simply assign it to the `distance` property:

```python
from foolbox.distances import l2

class MyCustomAttack(MinimizationAttack):
    distance = l2
    # ...
```

The distance metric is used by the base classes to:
- Measure perturbation magnitude
- Clip perturbations to specific epsilon values
- Determine which adversarial examples are better when repeating attacks

Sources: [foolbox/distances.py:12-77](foolbox/distances.py:12-77)

## Handling Success Criteria

Success criteria in Foolbox define what constitutes a successful adversarial example. When implementing custom attacks, you don't usually need to create new criteria, but you should understand how to handle criteria passed to your attack.

The `FixedEpsilonAttack` and `MinimizationAttack` base classes already handle:
- Converting raw label values to `Misclassification` criteria
- Checking if perturbed inputs are adversarial
- Returning the appropriate success indicators

In your `run` method, you'll work with a `criterion` parameter, which can be:
- A `Misclassification` instance (for untargeted attacks)
- A `TargetedMisclassification` instance (for targeted attacks)
- Other custom criteria

To handle criteria correctly, you can use the `get_is_adversarial` helper function:

```python
from foolbox.attacks.base import get_is_adversarial

def run(self, model, inputs, criterion, ...):
    # ...
    is_adversarial = get_is_adversarial(criterion, model)
    # is_adversarial is a function that checks if perturbed inputs are adversarial
    adversarial = is_adversarial(perturbed_inputs)
    # ...
```

The Carlini-Wagner attack provides a good example of handling both untargeted and targeted criteria:

Sources: [foolbox/criteria.py:54-143](foolbox/criteria.py:54-143), [foolbox/attacks/carlini_wagner.py:83-97](foolbox/attacks/carlini_wagner.py:83-97)

## Examples and Best Practices

When implementing custom attacks, it's helpful to examine existing attack implementations for patterns and best practices. Here are some examples:

1. **Fixed Epsilon Attacks:**
   - `LinfProjectedGradientDescentAttack` ([foolbox/attacks/projected_gradient_descent.py](foolbox/attacks/projected_gradient_descent.py))
   - `LinfBasicIterativeAttack` ([foolbox/attacks/basic_iterative_method.py](foolbox/attacks/basic_iterative_method.py))

2. **Minimization Attacks:**
   - `L2CarliniWagnerAttack` ([foolbox/attacks/carlini_wagner.py](foolbox/attacks/carlini_wagner.py))
   - `L2DeepFoolAttack` ([foolbox/attacks/deepfool.py](foolbox/attacks/deepfool.py))

### Best Practices

1. **Proper Tensor Handling:**
   - Use `ep.astensor_` to convert inputs to EagerPy tensors
   - Use `restore_type` to convert results back to the original tensor type
   - Remember that inputs might be PyTorch, TensorFlow, or JAX tensors

2. **Input Validation:**
   - Use `verify_input_bounds` to check that inputs are within model bounds
   - Use `raise_if_kwargs` to handle unexpected keyword arguments

3. **Framework Compatibility:**
   - Use EagerPy operations for framework-agnostic implementations
   - Avoid framework-specific operations (PyTorch, TensorFlow, JAX)

4. **Performance Considerations:**
   - Efficient handling of batched inputs
   - Avoid unnecessary computation or repeated forward passes

5. **Documentation:**
   - Include docstrings with parameter explanations
   - Document algorithm sources and references

6. **Testing:**
   - Ensure your attack works with different frameworks
   - Test both successful and unsuccessful cases

Sources: [foolbox/attacks/base.py:489-499](foolbox/attacks/base.py:489-499), [foolbox/attacks/carlini_wagner.py:74-77](foolbox/attacks/carlini_wagner.py:74-77)

## Including Your Attack in Foolbox

After implementing your custom attack, you might want to contribute it to the Foolbox library. To do so:

1. Add your attack implementation to the appropriate file in `foolbox/attacks/`
2. Import and expose your attack in `foolbox/attacks/__init__.py`
3. Add documentation to `docs/modules/attacks.rst`
4. Write tests for your attack

See the [Development](#6) and [Contributing](#6.3) guides for more information.

Sources: [foolbox/attacks/__init__.py:1-107](foolbox/attacks/__init__.py:1-107), [docs/modules/attacks.rst:1-114](docs/modules/attacks.rst:1-114)

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [tests/requirements.txt](tests/requirements.txt)

</details>



This page provides essential information for contributors and developers of Foolbox, focusing on the development environment, testing framework, CI/CD pipeline, and contribution guidelines. For specific information about implementing custom attacks, see [Custom Attacks](#5.3).

## Development Environment Setup

Setting up a development environment for Foolbox involves installing the necessary dependencies and tools for development, testing, and code quality assurance.

### Prerequisites

Before starting development, ensure you have:

- Python 3.9 or 3.10
- Git
- pip (latest version)

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/bethgelab/foolbox.git
   cd foolbox
   ```

2. Install the package in development mode:
   ```bash
   pip install -e .
   ```

3. Install development dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install test dependencies:
   ```bash
   pip install -r tests/requirements.txt
   ```

5. Set up pre-commit hooks:
   ```bash
   pre-commit install
   ```

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install in Dev Mode\npip install -e ."]
    B --> C["Install Dev Dependencies\npip install -r requirements.txt"]
    C --> D["Install Test Dependencies\npip install -r tests/requirements.txt"]
    D --> E["Setup Pre-commit Hooks\npre-commit install"]
```

Sources: [requirements.txt](), [tests/requirements.txt](), [Makefile:51-57]()

## Development Workflow

The Foolbox development workflow follows standard practices for Python package development, with an emphasis on code quality and thorough testing across multiple backends.

### Code Style and Quality

Foolbox enforces strict code style and quality standards using:

- **Black**: For code formatting
- **Flake8**: For code linting
- **MyPy**: For static type checking with strict settings
- **isort**: For import sorting

You can run these tools locally:

```bash
# Format code with Black
make black

# Check formatting without modifying files
make blackcheck

# Run flake8 linting
make flake8

# Run type checking
make mypy
```

```mermaid
flowchart LR
    A["Write Code"] --> B["Format with Black\nmake black"]
    B --> C["Lint with Flake8\nmake flake8"] 
    C --> D["Type Check with MyPy\nmake mypy"]
    D --> E["Run Tests\nmake test"]
    E --> F["Submit Pull Request"]
```

Sources: [Makefile:33-49](), [setup.cfg:1-60]()

## Testing Framework

Foolbox has an extensive testing framework to ensure it works correctly across multiple machine learning backends. Tests are run using pytest with coverage reporting.

### Test Structure

Tests are organized to verify:

1. Core functionality
2. Framework compatibility (PyTorch, TensorFlow, JAX, NumPy)
3. Attack implementations
4. Model wrappers
5. Integration between components

### Running Tests

You can run tests with different configurations using the Makefile:

```bash
# Run all tests across all backends
make test

# Skip slow tests
make testskipslow

# Test only attack implementations
make testattacks
```

```mermaid
classDiagram
    class TestSystem {
        <<Overview>>
        pytest
        coverage reporting
        multiple backends
    }
    
    class TestTypes {
        Unit Tests
        Integration Tests
        Attack Tests
        Model Tests
    }
    
    class TestBackends {
        PyTorch
        TensorFlow
        JAX
        NumPy
        No Backend
    }
    
    TestSystem --> TestTypes
    TestSystem --> TestBackends
```

Sources: [Makefile:1-31](), [setup.cfg:60-89]()

## CI/CD Pipeline

Foolbox uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline ensures code quality, runs tests across different Python versions and backends, and handles releases.

### Test Workflow

The test workflow runs on:
- Push to master branch
- Pull requests

It performs the following steps:
1. Runs on Python 3.9 and 3.10
2. Tests with each backend (none, PyTorch, TensorFlow, JAX, NumPy)
3. Checks code formatting with Black
4. Runs linting with Flake8
5. Performs type checking with MyPy
6. Runs tests with pytest and generates coverage reports
7. Uploads coverage to Codecov and Coveralls

```mermaid
flowchart TD
    A["Push to master or Pull Request"] --> B["Setup Python & Dependencies"]
    B --> C["Code Quality Checks"]
    C --> D["Test Matrix"]
    D --> E["Coverage Reporting"]
    
    subgraph "Code Quality Checks"
        C1["Black Formatting Check"]
        C2["Flake8 Linting"]
        C3["MyPy Type Checking"]
    end
    
    subgraph "Test Matrix"
        D1["Python 3.9 + No Backend"]
        D2["Python 3.9 + PyTorch"]
        D3["Python 3.9 + TensorFlow"]
        D4["Python 3.9 + JAX"]
        D5["Python 3.9 + NumPy"]
        D6["Python 3.10 + No Backend"]
        D7["Python 3.10 + PyTorch"]
        D8["Python 3.10 + TensorFlow"]
        D9["Python 3.10 + JAX"]
        D10["Python 3.10 + NumPy"]
    end
    
    subgraph "Coverage Reporting"
        E1["Codecov"]
        E2["Coveralls"]
    end
```

Sources: [.github/workflows/tests.yml:1-112]()

### Documentation Workflow

A separate workflow builds the documentation:
1. Runs on push to master and pull requests
2. Installs the package and documentation requirements
3. Builds HTML documentation using Sphinx

### Release Workflow

The release workflow:
1. Triggers on release creation in GitHub
2. Builds the package using setuptools
3. Publishes to PyPI using twine

```mermaid
flowchart TD
    A["Create GitHub Release"] --> B["Setup Python 3.9"]
    B --> C["Install Build Tools"]
    C --> D["Build Package\npython setup.py sdist bdist_wheel"]
    D --> E["Upload to PyPI\ntwine upload dist/*"]
```

Sources: [.github/workflows/pypi.yml:1-27](), [Makefile:59-70]()

## Contributing Guidelines

When contributing to Foolbox, follow these guidelines to ensure your changes are accepted:

### Code Requirements

1. **Code Quality**: Ensure your code passes all quality checks (Black, Flake8, MyPy)
2. **Type Annotations**: Add type hints to all new functions and methods
3. **Tests**: Write tests for all new functionality
4. **Documentation**: Update documentation for any changes

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes following the code requirements
3. Run tests locally to ensure everything passes
4. Submit a pull request to the master branch
5. Address review comments and update your PR as needed

### Version Numbering

Foolbox follows semantic versioning (MAJOR.MINOR.PATCH):
- MAJOR: Incompatible API changes
- MINOR: New features in a backward-compatible manner
- PATCH: Backward-compatible bug fixes

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Ensure Code Quality"]
    D --> E["Write Tests"]
    E --> F["Update Documentation"]
    F --> G["Submit Pull Request"]
    G --> H["Address Reviews"]
    H --> I["Merge to master"]
```

Sources: [.github/workflows/tests.yml:1-112](), [Makefile:51-57]()

## Development Tools

### Makefile Commands

The project includes a Makefile with useful commands for development:

| Command | Description |
|---------|-------------|
| `make test` | Run all tests across all backends |
| `make testskipslow` | Run tests but skip slow ones |
| `make testattacks` | Test only attack implementations |
| `make black` | Format code with Black |
| `make blackcheck` | Check formatting without changing files |
| `make flake8` | Run linting with Flake8 |
| `make mypy` | Run type checking with MyPy |
| `make install` | Install package in development mode |
| `make devsetup` | Set up pre-commit hooks |
| `make build` | Build package distribution |
| `make release` | Build and publish to PyPI |

Sources: [Makefile:1-95]()

## Continuous Integration Configuration

The CI system tests Foolbox against multiple Python versions and machine learning backends to ensure broad compatibility.

### Test Matrix

| Python Version | Backends Tested |
|----------------|----------------|
| 3.9 | none, PyTorch, TensorFlow, JAX, NumPy |
| 3.10 | none, PyTorch, TensorFlow, JAX, NumPy |

Sources: [.github/workflows/tests.yml:13-17]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/zoo/mnist/foolbox_model.py](examples/zoo/mnist/foolbox_model.py)
- [examples/zoo/mnist/mnist_cnn.pth](examples/zoo/mnist/mnist_cnn.pth)
- [foolbox/attacks/gen_attack_utils.py](foolbox/attacks/gen_attack_utils.py)
- [foolbox/models/jax.py](foolbox/models/jax.py)
- [foolbox/models/numpy.py](foolbox/models/numpy.py)
- [foolbox/tensorboard.py](foolbox/tensorboard.py)
- [setup.cfg](setup.cfg)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_attacks.py](tests/test_attacks.py)
- [tests/test_attacks_base.py](tests/test_attacks_base.py)
- [tests/test_attacks_raise.py](tests/test_attacks_raise.py)
- [tests/test_binarization_attack.py](tests/test_binarization_attack.py)
- [tests/test_brendel_bethge_attack.py](tests/test_brendel_bethge_attack.py)
- [tests/test_dataset_attack.py](tests/test_dataset_attack.py)
- [tests/test_hsj_attack.py](tests/test_hsj_attack.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_spatial_attack.py](tests/test_spatial_attack.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document describes Foolbox's comprehensive testing framework, which ensures the correctness and reliability of the library across multiple machine learning backends (PyTorch, TensorFlow, JAX, and NumPy). The testing infrastructure is built to verify that all attacks, model wrappers, and criteria function as expected under diverse conditions.

## Overview

The Foolbox testing framework is designed with several key goals:

1. Test compatibility across multiple ML frameworks
2. Verify attack effectiveness for both targeted and untargeted scenarios
3. Ensure model wrappers correctly handle various input formats and preprocessing
4. Provide high test coverage for the entire codebase

```mermaid
graph TD
    subgraph "Foolbox Testing Framework"
        A["Test Configuration"] --> B["Model Tests"]
        A --> C["Attack Tests"]
        A --> D["Integration Tests"]
        
        B --> E["Framework-specific Model Tests"]
        C --> F["Untargeted Attack Tests"]
        C --> G["Targeted Attack Tests"]
        
        H["Backend Selection System"] --> E
        H --> F
        H --> G
        
        I["Test Data Generation"] --> B
        I --> C
        I --> D
    end
```

Sources: [tests/conftest.py:1-342](), [tests/test_attacks.py:1-305](), [tests/test_models.py:1-182]()

## Test Architecture

The testing system is built on pytest with specialized fixtures and parameterization to enable systematic testing across different backends. 

```mermaid
classDiagram
    class ModelAndData {
        Tuple[Model, Tensor, Tensor]
    }
    
    class ModeAndDataAndDescription {
        model_and_data: ModelAndData
        real: bool
        low_dimensional_input: bool
    }
    
    class AttackTestTarget {
        attack: Attack
        epsilon: Optional[float]
        uses_grad: bool
        requires_real_model: bool
        requires_low_dimensional_input: bool
        stochastic_attack: bool
    }
    
    class TestFixtures {
        dummy()
        fmodel_and_data_ext()
        fmodel_and_data_ext_for_attacks()
        fmodel_and_data()
    }
    
    TestFixtures --> ModelAndData: returns
    TestFixtures --> ModeAndDataAndDescription: returns
    TestFixtures ..> AttackTestTarget: used by attack tests
```

Sources: [tests/conftest.py:8-21](), [tests/test_attacks.py:19-27]()

### Backend Selection System

Tests can be run against specific machine learning backends using the `--backend` command-line option:

```python
@pytest.fixture(scope="session")
def dummy(request: Any) -> ep.Tensor:
    backend: Optional[str] = request.config.option.backend
    if backend is None or backend == "none":
        pytest.skip()
        assert False
    return ep.utils.get_dummy(backend)
```

This enables selective testing with specific backends and ensures all key functionality works across all supported frameworks.

Sources: [tests/conftest.py:32-38](), [Makefile:1-31]()

## Model Registration System

Foolbox's test framework includes a sophisticated model registration system that associates test models with specific backends. This system ensures that appropriate models are used for testing different aspects of the library.

```mermaid
flowchart TD
    A["@register decorator"] --> B["register function"]
    B --> C["models dictionary"]
    B -- "attack=True" --> D["models_for_attacks list"]
    
    E["Model Creation Functions"] --> |decorated with @register| B
    
    C --> F["fmodel_and_data_ext fixture"]
    D --> G["fmodel_and_data_ext_for_attacks fixture"]
    F --> H["fmodel_and_data fixture"]
```

The registration mechanism uses a decorator to register models:

```python
def register(backend: str, *, real: bool = False, 
             low_dimensional_input: bool = False, attack: bool = True):
    # implementation details
```

Registered models include:
- Simple synthetic models for basic testing
- Real models like MNIST CNN, ShuffleNetV2, and MobileNetV3
- Models for each supported framework (PyTorch, TensorFlow, JAX, NumPy)

Sources: [tests/conftest.py:41-65](), [tests/conftest.py:323-341]()

## Attack Testing System

The attack testing system verifies that all attack implementations can successfully generate adversarial examples. It tests both untargeted attacks (any misclassification) and targeted attacks (misclassification to a specific target class).

```mermaid
sequenceDiagram
    participant Test as Test Function
    participant Fixture as Test Fixture
    participant Model as Model
    participant Attack as Attack
    
    Test->>Fixture: Get model, inputs, labels
    Fixture-->>Test: Return model and data
    
    Test->>Test: Normalize inputs
    Test->>Test: Transform bounds to [0,1]
    
    Test->>Model: Check initial accuracy
    Model-->>Test: Return predictions
    
    Test->>Attack: Run attack
    Attack->>Model: Query model
    Model-->>Attack: Return predictions
    Attack->>Attack: Generate adversarials
    Attack-->>Test: Return adversarial examples
    
    Test->>Model: Evaluate adversarials
    Model-->>Test: Return predictions
    Test->>Test: Verify accuracy decreased
```

### Attack Test Targets

The framework defines attacks as test targets with metadata:

```python
class AttackTestTarget(NamedTuple):
    attack: fbn.Attack
    epsilon: Optional[float] = None
    uses_grad: Optional[bool] = False
    requires_real_model: Optional[bool] = False
    requires_low_dimensional_input: Optional[bool] = False
    stochastic_attack: Optional[bool] = False
```

The system tests over 40 different attack configurations, including gradient-based, decision-based, score-based, and noise-based attacks.

Sources: [tests/test_attacks.py:19-27](), [tests/test_attacks.py:34-179]()

### Test Execution Flow

Untargeted attack tests:

```python
@pytest.mark.parametrize("attack_test_target", attacks, ids=get_attack_id)
def test_untargeted_attacks(
    fmodel_and_data_ext_for_attacks: ModeAndDataAndDescription,
    attack_test_target: AttackTestTarget,
) -> None:
    # Skip tests based on model/attack compatibility
    # Run attack and verify adversarial examples reduce accuracy
```

Targeted attack tests:

```python
@pytest.mark.parametrize("attack_test_target", targeted_attacks, ids=get_attack_id)
def test_targeted_attacks(
    fmodel_and_data_ext_for_attacks: ModeAndDataAndDescription,
    attack_test_target: AttackTestTarget,
) -> None:
    # Skip tests based on model/attack compatibility
    # Run attack and verify adversarial examples target specific classes
```

Sources: [tests/test_attacks.py:182-305](), [tests/test_attacks.py:214-264]()

## Running Tests

The Makefile provides several commands for running tests:

### Testing All Components

```bash
make test
```

This runs all tests sequentially with each backend:

```bash
pytest --pdb --cov=foolbox
pytest --pdb --cov=foolbox --cov-append --backend pytorch
pytest --pdb --cov=foolbox --cov-append --backend tensorflow
pytest --pdb --cov=foolbox --cov-append --backend jax
pytest --pdb --cov=foolbox --cov-append --backend numpy
```

### Testing Specific Attack Implementations

```bash
make testattacks
```

This runs attack tests with all backends:

```bash
pytest --pdb --cov=foolbox.attacks tests/test_attacks.py
pytest --pdb --cov=foolbox.attacks tests/test_attacks.py --cov-append --backend pytorch
# ... and so on for other backends
```

### Skipping Slow Tests

```bash
make testskipslow
```

This option skips time-consuming tests like those involving real network architectures.

Sources: [Makefile:1-31](), [tests/conftest.py:142-143]()

## Test Configuration

Pytest configuration is defined in `setup.cfg`:

```ini
[tool:pytest]
addopts =
    --verbose
    --cov=foolbox
    --cov-report term-missing
filterwarnings =
    ignore::DeprecationWarning
    ignore::PendingDeprecationWarning
    # produced by TensorFlow:
    ignore:.*can't resolve package from __spec__ or __package__.*:ImportWarning
```

Coverage configuration excludes test files:

```ini
[coverage:run]
omit =
    tests/*
```

Sources: [setup.cfg:60-70](), [setup.cfg:71-87]()

## Special Test Cases

The framework includes specialized tests for edge cases and complex functionality:

1. **Framework-specific tests**: Tests specific to each backend's implementation
2. **Extended attack tests**: Tests for complex attacks like HopSkipJump and BrendelBethge
3. **Specialized attack scenarios**: Tests for attacks in particular configurations

```mermaid
graph TD
    A["Standard Attack Tests"] --> B["Untargeted Tests"]
    A --> C["Targeted Tests"]
    
    D["Special Test Cases"] --> E["HopSkipJump Tests"]
    D --> F["Brendel-Bethge Tests"]
    D --> G["Binarization Attack Tests"]
    D --> H["Spatial Attack Tests"]
    
    I["Model-specific Tests"] --> J["Preprocessing Tests"]
    I --> K["Bound Transformation Tests"]
    I --> L["Framework-specific Tests"]
```

Examples of specialized tests include:
- `test_hsj_attack.py`: Tests for HopSkipJump attack
- `test_brendel_bethge_attack.py`: Tests for Brendel-Bethge attack variants
- `test_binarization_attack.py`: Tests for attacks on thresholded/binarized models
- `test_spatial_attack.py`: Tests for spatial transformation attacks

Sources: [tests/test_hsj_attack.py:1-137](), [tests/test_binarization_attack.py:1-69](), [tests/test_spatial_attack.py:1-40]()

## Code Quality Tools

In addition to functional testing, the framework includes several code quality tools:

1. **Black**: Code formatting
   ```bash
   make black      # Format code
   make blackcheck # Check formatting without changes
   ```

2. **Flake8**: Style guide enforcement
   ```bash
   make flake8     # Run style checks
   ```

3. **MyPy**: Static type checking
   ```bash
   make mypy       # Run type checks
   ```

Sources: [Makefile:33-49](), [setup.cfg:1-59]()

## Continuous Integration

The testing framework integrates with CI/CD pipelines to:

1. Run tests on pull requests and pushes to master
2. Execute tests across all backends
3. Generate and upload coverage reports
4. Run code quality checks

This ensures that all contributions maintain compatibility with supported frameworks and don't break existing functionality.

```mermaid
flowchart TD
    A["Pull Request / Push to master"] --> B["Run Tests"]
    
    B --> C["Run with backend=None"]
    B --> D["Run with backend=pytorch"]
    B --> E["Run with backend=tensorflow"]
    B --> F["Run with backend=jax"]
    B --> G["Run with backend=numpy"]
    
    C --> H["Code Quality Checks"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I["Black"]
    H --> J["Flake8"]
    H --> K["MyPy"]
    
    C --> L["Generate Coverage Report"]
    D --> L
    E --> L
    F --> L
    G --> L
    
    L --> M["Upload Coverage Report"]
```

Sources: [setup.cfg:60-87](), [Makefile:1-95]()

## Conclusion

The Foolbox testing framework provides comprehensive test coverage for all library components across multiple backend frameworks. Its design ensures that:

1. All attacks function correctly and produce valid adversarial examples
2. Model wrappers handle various input formats and preprocessing correctly
3. The library maintains cross-framework compatibility
4. Code quality standards are enforced

Developers contributing to Foolbox should run appropriate tests before submitting pull requests to ensure changes don't break existing functionality.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [tests/requirements.txt](tests/requirements.txt)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Foolbox library. It covers how automated testing, code quality checks, and deployment processes are implemented using GitHub Actions. For information about the testing framework itself and how to run tests locally, see [Testing Framework](#6.1).

## 1. Overview

Foolbox uses GitHub Actions to automate testing, code quality enforcement, and deployment. The pipeline ensures that:

1. All code changes pass tests across multiple Python versions and backends
2. Code adheres to style and typing standards
3. Documentation is built automatically
4. New releases are published to PyPI

```mermaid
flowchart TD
    A["Code Changes"] --> B{"GitHub Actions"}
    
    subgraph "Continuous Integration"
        B --> C["Test Workflow"]
        B --> D["Documentation Build"]
    end
    
    subgraph "Continuous Deployment"
        E["Release Creation"] --> F["PyPI Publishing"]
    end
    
    C --> G["Reports (Coverage)"]
```

Sources: [.github/workflows/tests.yml](), [.github/workflows/docs.yml](), [.github/workflows/pypi.yml]()

## 2. Test Workflow

The test workflow is the primary CI pipeline and runs whenever code is pushed to the master branch or a pull request is created.

### 2.1 Test Matrix

Tests run on multiple configurations using a matrix strategy:

| Python Versions | Backends |
|-----------------|----------|
| 3.9, 3.10       | none, pytorch, tensorflow, jax, numpy |

This ensures compatibility across supported Python versions and deep learning frameworks.

```mermaid
flowchart TD
    A["GitHub Actions Trigger"] --> B["Test Matrix"]
    
    subgraph "Python Versions"
        C["Python 3.9"]
        D["Python 3.10"]
    end
    
    subgraph "Backends"
        E["None"]
        F["PyTorch"]
        G["TensorFlow"]
        H["JAX"]
        I["NumPy"]
    end
    
    B --> C
    B --> D
    
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
```

Sources: [.github/workflows/tests.yml:15-17]()

### 2.2 Workflow Steps

The test workflow consists of the following steps:

```mermaid
flowchart TD
    A["Trigger (Push/PR)"] --> B["Set Up Environment"]
    B --> C["Install Dependencies"]
    C --> D["Code Quality Checks"]
    D --> E["Package Installation"]
    E --> F["Run Tests"]
    F --> G["Upload Coverage"]
    
    subgraph "Code Quality Checks"
        D1["flake8"]
        D2["black"]
        D3["mypy"]
    end
    
    D --> D1
    D --> D2
    D --> D3
```

Sources: [.github/workflows/tests.yml:19-111]()

#### 2.2.1 Environment Setup

The workflow sets up caching for dependencies to speed up subsequent runs:

- pip cache
- torch cache
- keras cache

Sources: [.github/workflows/tests.yml:21-38]()

#### 2.2.2 Code Quality Checks

Before running tests, the workflow ensures code quality:

1. **flake8**: Lints the code for PEP8 compliance and other issues
2. **black**: Verifies code formatting conforms to the black style
3. **mypy**: Performs static type checking for both the package and tests

Sources: [.github/workflows/tests.yml:68-96]()

#### 2.2.3 Test Execution

Tests are run using pytest with coverage reporting enabled:

```
pytest --durations=0 --cov-report term-missing --cov=foolbox --verbose --backend ${{ matrix.backend }}
```

This command runs all tests for a specific backend and generates coverage reports.

Sources: [.github/workflows/tests.yml:97-99]()

#### 2.2.4 Coverage Reporting

Test coverage is uploaded to two services:

1. **Codecov**: Provides detailed coverage analysis and visualization
2. **Coveralls**: Alternative coverage reporting service

Sources: [.github/workflows/tests.yml:100-111]()

## 3. Documentation Build

The documentation workflow builds the Sphinx documentation on pushes to master and on pull requests:

```mermaid
flowchart TD
    A["Push to master / PR"] --> B["Set Up Python 3.9"]
    B --> C["Install Package & Dependencies"]
    C --> D["Install Documentation Dependencies"]
    D --> E["Build Documentation with Sphinx"]
```

Sources: [.github/workflows/docs.yml]()

## 4. Deployment Pipeline

Foolbox uses an automated deployment pipeline to publish new releases to PyPI.

### 4.1 PyPI Publishing

When a new release is created on GitHub, the PyPI workflow automatically builds and publishes the package:

```mermaid
flowchart TD
    A["Release Creation on GitHub"] --> B["Set Up Python 3.9"]
    B --> C["Install build dependencies"]
    C --> D["Build Package (sdist & wheel)"]
    D --> E["Upload to PyPI"]
```

Sources: [.github/workflows/pypi.yml]()

## 5. Local Development Tools

The repository includes several tools to help developers run the same checks locally that will be performed in CI.

### 5.1 Makefile Commands

The Makefile provides convenient commands for local development:

| Command | Description |
|---------|-------------|
| `make test` | Run tests on all backends |
| `make testskipslow` | Run tests skipping slow tests |
| `make testattacks` | Run only attack tests |
| `make black` | Format code with black |
| `make blackcheck` | Check formatting without changing files |
| `make flake8` | Run the flake8 linter |
| `make mypy` | Run type checking |
| `make build` | Build the package |
| `make release` | Build and release to PyPI |

Sources: [Makefile]()

### 5.2 Pre-commit Hooks

The project uses pre-commit hooks to automatically run checks before commits:

```
make devsetup
```

This command installs pre-commit hooks to run formatting and linting automatically.

Sources: [Makefile:55-57]()

## 6. Configuration Files

The project uses several configuration files to define tool behavior:

### 6.1 setup.cfg

This file contains configuration for:

- **flake8**: Code linting rules
- **mypy**: Static type checking settings
- **isort**: Import sorting configuration
- **pytest**: Test runner options
- **coverage**: Coverage reporting configuration

Key mypy settings include:

```
disallow_untyped_calls = True
no_implicit_optional = True
disallow_untyped_defs = True
```

These settings enforce strict type checking throughout the codebase.

Sources: [setup.cfg]()

### 6.2 Dependencies

The CI/CD pipeline relies on two requirements files:

1. **requirements.txt**: Development dependencies (flake8, black, pytest, etc.)
2. **tests/requirements.txt**: Testing dependencies (pytorch, tensorflow, jax, etc.)

Sources: [requirements.txt](), [tests/requirements.txt]()

## 7. Release Process

The release process follows these steps:

1. Update version in `foolbox/VERSION`
2. Commit the version change: `make commit`
3. Create a GitHub release
4. The PyPI workflow automatically publishes the package

Sources: [Makefile:63-70](), [.github/workflows/pypi.yml]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [foolbox/VERSION](foolbox/VERSION)
- [foolbox/__init__.py](foolbox/__init__.py)
- [guide/.vuepress/config.js](guide/.vuepress/config.js)
- [guide/.vuepress/public/CNAME](guide/.vuepress/public/CNAME)
- [guide/.vuepress/public/logo.png](guide/.vuepress/public/logo.png)
- [guide/.vuepress/public/logo_alpha.png](guide/.vuepress/public/logo_alpha.png)
- [guide/README.md](guide/README.md)
- [guide/guide/README.md](guide/guide/README.md)
- [guide/guide/adding_attacks.md](guide/guide/adding_attacks.md)
- [guide/guide/development.md](guide/guide/development.md)
- [guide/guide/examples.md](guide/guide/examples.md)
- [guide/guide/getting-started.md](guide/guide/getting-started.md)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page provides comprehensive guidelines for contributing to Foolbox, a Python library for adversarial attacks against machine learning models. It covers the development setup, coding standards, testing process, and guidelines for implementing new attacks.

Sources: [README.rst:105-114](), [guide/guide/development.md:1-70](), [guide/guide/adding_attacks.md:1-74]()

## Getting Started

### Development Setup

To contribute to Foolbox, you need to set up a development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/bethgelab/foolbox
   cd foolbox
   ```

2. Install in development mode:
   ```bash
   pip install -e .
   ```

3. Set up the development tools:
   ```bash
   make devsetup
   ```

This sets up pre-commit hooks to ensure code quality before commits.

Sources: [guide/guide/development.md:9-27](), [Makefile:55-57]()

### Development Workflow

The typical development workflow for contributing to Foolbox is as follows:

```mermaid
flowchart TD
    Fork["Fork Repository on GitHub"] --> Clone["git clone"]
    Clone --> Install["pip install -e ."]
    Install --> DevSetup["make devsetup"]
    DevSetup --> CreateBranch["git checkout -b new-feature"]
    CreateBranch --> MakeChanges["Make Changes"]
    MakeChanges --> RunBlack["make black"]
    RunBlack --> RunFlake8["make flake8"]
    RunFlake8 --> RunMypy["make mypy"]
    RunMypy --> RunTests["make test"]
    RunTests -- "All pass" --> PushFork["git push fork new-feature"]
    PushFork --> CreatePR["Create Pull Request on GitHub"]
    CreatePR --> CIPipeline["CI/CD Pipeline"]
    CIPipeline -- "All checks pass" --> ReviewProcess["Code Review"]
    ReviewProcess -- "Approved" --> Merged["Merged into master"]
    RunFlake8 -- "Fails" --> MakeChanges
    RunMypy -- "Fails" --> MakeChanges
    RunTests -- "Fails" --> MakeChanges
    CIPipeline -- "Fails" --> MakeChanges
    ReviewProcess -- "Changes requested" --> MakeChanges
```

Sources: [Makefile:1-48](), [guide/guide/development.md:60-70]()

## Code Standards

Foolbox maintains high standards for code quality to ensure the library remains maintainable and robust.

### Coding Style

Foolbox follows the [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guide. The repository uses:

- [black](https://github.com/psf/black) for automatic code formatting
- [flake8](https://flake8.pycqa.org/en/latest/) for linting
- [isort](https://pycqa.github.io/isort/) for sorting imports

You can use the following commands to ensure your code meets these standards:

```bash
make black      # Format code with black
make flake8     # Check for PEP 8 violations with flake8
```

Sources: [guide/guide/development.md:29-38](), [setup.cfg:1-5](), [setup.cfg:57-58](), [Makefile:33-44]()

### Type Annotations

Foolbox uses Python type annotations extensively. All code in Foolbox must be properly type-annotated and will be checked with [mypy](http://mypy-lang.org).

Run type checking with:

```bash
make mypy
```

Note that `__init__` methods in Foolbox should not have return type annotations unless they have no type annotated arguments (i.e., only `self`), in which case the return type should be specified as `None`.

Sources: [guide/guide/development.md:40-58](), [setup.cfg:7-55](), [Makefile:45-48]()

## Testing

Foolbox has an extensive testing infrastructure to ensure compatibility across multiple frameworks and Python versions.

### Running Tests

Foolbox tests can be run on different backends (PyTorch, TensorFlow, JAX, NumPy). Use the following commands:

```bash
make test            # Run all tests on all backends
make testskipslow    # Skip slow tests
make testattacks     # Test only the attacks
```

The testing process is also automated through the CI/CD pipeline:

```mermaid
flowchart TD
    PushPR["Push or Pull Request"] --> CI["CI Pipeline"]
    
    CI --> TestsNoBackend["pytest"]
    CI --> TestsPyTorch["pytest --backend pytorch"]
    CI --> TestsTensorFlow["pytest --backend tensorflow"]
    CI --> TestsJAX["pytest --backend jax"]
    CI --> TestsNumPy["pytest --backend numpy"]
    
    CI --> Flake8["flake8"]
    CI --> Mypy["mypy -p foolbox"]
    
    TestsNoBackend --> Coverage["Coverage Report"]
    TestsPyTorch --> Coverage
    TestsTensorFlow --> Coverage
    TestsJAX --> Coverage
    TestsNumPy --> Coverage
    
    Coverage --> Codecov["Codecov"]
    Coverage --> Coveralls["Coveralls"]
```

Sources: [Makefile:1-32](), [setup.cfg:60-88]()

## Adding New Attacks

One of the most common contributions to Foolbox is adding new adversarial attack implementations. This section explains how to implement new attacks in the Foolbox architecture.

### Attack Class Hierarchy

When implementing a new attack, you'll need to understand Foolbox's attack class hierarchy:

```mermaid
classDiagram
    class Attack {
        <<abstract>>
        +__call__(model, inputs, criterion, epsilons)
        +repeat(times)
    }
    
    class AttackWithDistance {
        <<abstract>>
        +distance
    }
    
    class MinimizationAttack {
        <<abstract>>
        +run(model, inputs, criterion, early_stop)
    }
    
    class FixedEpsilonAttack {
        <<abstract>>
        +run(model, inputs, criterion, epsilon)
    }
    
    Attack <|-- AttackWithDistance
    AttackWithDistance <|-- MinimizationAttack
    AttackWithDistance <|-- FixedEpsilonAttack
    
    class FGSM {
        +run(model, inputs, criterion, epsilon)
    }
    
    class LinfPGD {
        +run(model, inputs, criterion, epsilon)
    }
    
    class L2CarliniWagnerAttack {
        +run(model, inputs, criterion, early_stop)
    }
    
    class BoundaryAttack {
        +run(model, inputs, criterion, early_stop)
    }
    
    FixedEpsilonAttack <|-- FGSM
    FixedEpsilonAttack <|-- LinfPGD
    MinimizationAttack <|-- L2CarliniWagnerAttack
    MinimizationAttack <|-- BoundaryAttack
    
    class YourNewAttack {
        +Implement required methods
    }
    
    FixedEpsilonAttack <|-- YourNewAttack
```

Sources: [guide/guide/adding_attacks.md:8-40]()

### Implementation Guidelines

When implementing a new attack, you should:

1. Choose the appropriate base class:
   - `MinimizationAttack`: For attacks that find adversarial examples with minimal perturbation (e.g., Carlini & Wagner, Boundary Attack)
   - `FixedEpsilonAttack`: For attacks that work with a fixed perturbation budget (e.g., FGSM, PGD)

2. Specify the `distance` property by assigning a class variable.

3. Implement the `run` method with the appropriate signature:
   - For `MinimizationAttack`: `run(model, inputs, criterion, early_stop)`
   - For `FixedEpsilonAttack`: `run(model, inputs, criterion, epsilon)`

#### Example Implementation

The basic structure for a new attack implementation:

```python
class YourNewAttack(FixedEpsilonAttack):
    distance = foolbox.distances.Lp  # Specify the distance metric

    def run(self, model, inputs, criterion, epsilon):
        # Implementation of your attack algorithm
        # Returns perturbed inputs
```

When implementing your attack, be sure to:
- Use EagerPy operations instead of framework-specific ones
- Return tensors of the same type as the input tensors
- Use `astensor_` or `astensors_` and `restore_type` when needed

Sources: [guide/guide/adding_attacks.md:43-73]()

## Pull Request Process

1. Fork the [Foolbox repository on GitHub](https://github.com/bethgelab/foolbox).
2. Add your fork as a remote to your local repository:
   ```bash
   git remote add fork https://github.com/YOUR_USERNAME/foolbox
   ```
3. Create a new branch for your feature or bug fix.
4. Make your changes, ensuring they meet the code standards and pass all tests.
5. Push your branch to your fork and create a pull request.
6. Respond to any feedback from the code review process.

Sources: [guide/guide/development.md:60-70]()

## Framework Compatibility

Foolbox works with multiple deep learning frameworks. When contributing, ensure your code works with:

- PyTorch 1.10.1+
- TensorFlow 2.6.3+
- JAX 0.2.517+
- NumPy 1.18.1+

Your contribution should be framework-agnostic by using EagerPy operations rather than framework-specific ones.

Sources: [README.rst:130-136]()

## Additional Resources

- For more detailed information on adding attacks, see [Adding Attacks](#6.3)
- For information about the testing framework, see [Testing Framework](#6.1)
- For information about the CI/CD pipeline, see [CI/CD Pipeline](#6.2)