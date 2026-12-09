<!-- source: DeepWiki mcp.deepwiki.com · repo bethgelab/foolbox · page 1 Overview · fetched 2026-11-28 -->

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

