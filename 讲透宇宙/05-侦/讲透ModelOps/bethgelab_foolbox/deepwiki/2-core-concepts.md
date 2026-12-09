<!-- source: DeepWiki mcp.deepwiki.com · repo bethgelab/foolbox · page 2 Core Concepts · fetched 2026-11-28 -->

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

