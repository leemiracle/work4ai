<!-- source: DeepWiki mcp.deepwiki.com · repo cleverhans-lab/cleverhans · page 2 Attack Implementations · fetched 2026-11-28 -->

# Attack Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/tf2/attacks/basic_iterative_method.py](cleverhans/tf2/attacks/basic_iterative_method.py)
- [cleverhans/tf2/attacks/fast_gradient_method.py](cleverhans/tf2/attacks/fast_gradient_method.py)
- [cleverhans/tf2/attacks/madry_et_al.py](cleverhans/tf2/attacks/madry_et_al.py)
- [cleverhans/tf2/attacks/momentum_iterative_method.py](cleverhans/tf2/attacks/momentum_iterative_method.py)
- [cleverhans/tf2/attacks/projected_gradient_descent.py](cleverhans/tf2/attacks/projected_gradient_descent.py)
- [cleverhans/tf2/utils.py](cleverhans/tf2/utils.py)
- [cleverhans/utils.py](cleverhans/utils.py)

</details>



## Purpose and Scope

This page documents the adversarial attack methods implemented in the CleverHans library. CleverHans provides implementations of various state-of-the-art adversarial attacks to benchmark machine learning systems' vulnerability to adversarial examples. These implementations span multiple deep learning frameworks including TensorFlow 2, PyTorch, and JAX.

For utility functions used across multiple attack implementations, see [Utility Functions](#2.1).
For detailed information on gradient-based attacks, see [Gradient-Based Attacks](#2.2).

## Overview of Attack Architecture

CleverHans implements adversarial attacks as modular functions across multiple frameworks. The architecture follows a consistent pattern where attack algorithms are implemented separately for each supported framework while sharing common design principles.

```mermaid
graph TD
    subgraph "Attack Methods Hierarchy"
        A["Base Attack Structure"]
        
        B["Gradient-Based Attacks"]
        C["Score-Based Attacks"]
        D["Decision-Based Attacks"]
        
        B1["Fast Gradient Method (FGSM)"]
        B2["Basic Iterative Method (BIM)"]
        B3["Projected Gradient Descent (PGD)"]
        B4["Momentum Iterative Method (MIM)"]
        B5["Madry et al."]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    
    B2 --> B3
    B3 --> B5
    
    subgraph "Framework Implementations"
        TF["TensorFlow 2"]
        PT["PyTorch"]
        JX["JAX"]
    end
    
    B1 -.-> TF
    B1 -.-> PT
    B1 -.-> JX
    
    B3 -.-> TF
    B3 -.-> PT
    B3 -.-> JX
    
    subgraph "Common Utilities"
        U1["compute_gradient"]
        U2["optimize_linear"]
        U3["clip_eta"]
    end
    
    B1 --> U1
    B1 --> U2
    
    B3 --> U1
    B3 --> U2
    B3 --> U3
```

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py](), [cleverhans/tf2/attacks/projected_gradient_descent.py](), [cleverhans/tf2/utils.py]()

## Core Attack Methods

The following table summarizes the primary attack methods implemented in CleverHans:

| Attack Method | Description | Key Parameters | File |
|---------------|-------------|----------------|------|
| Fast Gradient Method (FGSM) | Single-step attack that perturbs inputs in the direction of the gradient | `eps`, `norm` | [cleverhans/tf2/attacks/fast_gradient_method.py]() |
| Projected Gradient Descent (PGD) | Iterative attack that projects perturbations back onto an ε-ball | `eps`, `eps_iter`, `nb_iter`, `norm` | [cleverhans/tf2/attacks/projected_gradient_descent.py]() |
| Momentum Iterative Method (MIM) | Iterative attack that incorporates momentum to escape local optima | `eps`, `eps_iter`, `nb_iter`, `decay_factor` | [cleverhans/tf2/attacks/momentum_iterative_method.py]() |
| Basic Iterative Method (BIM) | Iterative version of FGSM with smaller step sizes | `eps`, `eps_iter`, `nb_iter` | [cleverhans/tf2/attacks/basic_iterative_method.py]() |
| Madry et al. | PGD with random initialization within the perturbation boundary | `eps`, `eps_iter`, `nb_iter`, `rand_init=True` | [cleverhans/tf2/attacks/madry_et_al.py]() |

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py](), [cleverhans/tf2/attacks/projected_gradient_descent.py](), [cleverhans/tf2/attacks/momentum_iterative_method.py](), [cleverhans/tf2/attacks/basic_iterative_method.py](), [cleverhans/tf2/attacks/madry_et_al.py]()

## Attack Implementation Details

### Common Parameters and Structure

All attack implementations in CleverHans share a common parameter structure to ensure consistency:

```mermaid
graph LR
    A["Attack Function"] --> B["Model Function"]
    A --> C["Input Tensor"]
    A --> D["Epsilon Parameters"]
    A --> E["Norm Type"]
    A --> F["Clipping Parameters"]
    A --> G["Target Labels"]
    A --> H["Attack Direction"]
    A --> I["Method-specific Parameters"]
    
    B["Model Function"] --> B1["model_fn: callable"]
    C["Input Tensor"] --> C1["x: tensor"]
    D["Epsilon Parameters"] --> D1["eps: perturbation size"]
    D --> D2["eps_iter: step size"]
    E["Norm Type"] --> E1["norm: np.inf, 1, or 2"]
    F["Clipping Parameters"] --> F1["clip_min: minimum value"]
    F --> F2["clip_max: maximum value"]
    G["Target Labels"] --> G1["y: target labels"]
    H["Attack Direction"] --> H1["targeted: boolean"]
```

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py:9-20](), [cleverhans/tf2/attacks/projected_gradient_descent.py:10-25](), [cleverhans/tf2/attacks/momentum_iterative_method.py:10-23]()

### Fast Gradient Method (FGSM)

The Fast Gradient Method, also known as Fast Gradient Sign Method (FGSM), is a single-step attack that perturbs the input in the direction of the gradient to maximize the loss:

```mermaid
sequenceDiagram
    participant User
    participant FGSM as "fast_gradient_method"
    participant Utils as "Utility Functions"
    
    User->>FGSM: Call with model_fn, x, eps, norm
    FGSM->>FGSM: Validate parameters
    FGSM->>Utils: compute_gradient(model_fn, loss_fn, x, y, targeted)
    Utils-->>FGSM: gradient
    FGSM->>Utils: optimize_linear(grad, eps, norm)
    Utils-->>FGSM: optimal_perturbation
    FGSM->>FGSM: x + optimal_perturbation
    FGSM->>FGSM: Apply clipping if needed
    FGSM-->>User: Return adversarial example
```

Key implementation details:
- Uses `compute_gradient` to calculate the gradient of the loss with respect to the input
- Uses `optimize_linear` to find the optimal perturbation direction
- Supports L1, L2, and L∞ norms for constraining the perturbation

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py:9-79](), [cleverhans/tf2/utils.py:170-195](), [cleverhans/tf2/utils.py:198-242]()

### Projected Gradient Descent (PGD)

PGD is an iterative attack that repeatedly applies FGSM with small step sizes and projects the perturbation back onto an ε-ball:

```mermaid
sequenceDiagram
    participant User
    participant PGD as "projected_gradient_descent"
    participant FGSM as "fast_gradient_method"
    participant Utils as "Utility Functions"
    
    User->>PGD: Call with model_fn, x, eps, eps_iter, nb_iter, norm
    PGD->>PGD: Initialize perturbation (random or zero)
    PGD->>Utils: clip_eta(eta, norm, eps)
    Utils-->>PGD: clipped perturbation
    
    loop nb_iter times
        PGD->>FGSM: fast_gradient_method(model_fn, adv_x, eps_iter, norm)
        FGSM-->>PGD: adversarial example for current iteration
        PGD->>PGD: Calculate current perturbation (adv_x - x)
        PGD->>Utils: clip_eta(eta, norm, eps)
        Utils-->>PGD: clipped perturbation
        PGD->>PGD: Update adv_x = x + clipped_eta
        PGD->>PGD: Apply clipping if needed
    end
    
    PGD-->>User: Return final adversarial example
```

Key implementation details:
- Iteratively applies FGSM with smaller step size `eps_iter`
- Projects perturbation back onto ε-ball after each step using `clip_eta`
- Can be initialized with random noise for better optimization

Sources: [cleverhans/tf2/attacks/projected_gradient_descent.py:10-138](), [cleverhans/tf2/utils.py:5-36]()

### Momentum Iterative Method (MIM)

MIM incorporates momentum into the iterative attack process to stabilize update directions and escape local optima:

```mermaid
sequenceDiagram
    participant User
    participant MIM as "momentum_iterative_method"
    participant Utils as "Utility Functions"
    
    User->>MIM: Call with model_fn, x, eps, eps_iter, nb_iter, norm, decay_factor
    MIM->>MIM: Initialize momentum = zeros_like(x)
    
    loop nb_iter times
        MIM->>Utils: compute_gradient(model_fn, loss_fn, adv_x, y, targeted)
        Utils-->>MIM: gradient
        MIM->>MIM: Normalize gradient
        MIM->>MIM: Update momentum = decay_factor * momentum + normalized_grad
        MIM->>Utils: optimize_linear(momentum, eps_iter, norm)
        Utils-->>MIM: optimal_perturbation
        MIM->>MIM: Update adv_x = adv_x + optimal_perturbation
        MIM->>Utils: clip_eta(adv_x - x, norm, eps)
        Utils-->>MIM: clipped perturbation
        MIM->>MIM: Update adv_x = x + clipped_eta
        MIM->>MIM: Apply clipping if needed
    end
    
    MIM-->>User: Return final adversarial example
```

Key implementation details:
- Maintains a momentum term that accumulates normalized gradients
- Uses decay factor to control the influence of previous gradients
- Won first place in NIPS 2017 adversarial attacks competition

Sources: [cleverhans/tf2/attacks/momentum_iterative_method.py:10-117]()

### Basic Iterative Method (BIM) and Madry et al.

BIM and Madry et al. are implemented as specialized wrappers around the PGD implementation:

- BIM is equivalent to PGD with `rand_init=False`
- Madry et al. is equivalent to PGD with `rand_init=True`

```mermaid
graph TD
    PGD["projected_gradient_descent"]
    BIM["basic_iterative_method"]
    Madry["madry_et_al"]
    
    BIM -->|"calls with rand_init=False"| PGD
    Madry -->|"calls with rand_init=True"| PGD
```

Sources: [cleverhans/tf2/attacks/basic_iterative_method.py:8-40](), [cleverhans/tf2/attacks/madry_et_al.py:8-39]()

## Common Attack Utilities

### Key Utility Functions

The attack implementations rely on several key utility functions:

| Function | Description | File Location |
|----------|-------------|--------------|
| `compute_gradient` | Calculates the gradient of the loss with respect to the input | [cleverhans/tf2/utils.py:170-195]() |
| `optimize_linear` | Determines the optimal perturbation direction based on the gradient | [cleverhans/tf2/utils.py:198-242]() |
| `clip_eta` | Clips the perturbation to stay within a specified norm ball | [cleverhans/tf2/utils.py:5-36]() |
| `random_lp_vector` | Generates random perturbations within a norm ball | [cleverhans/tf2/utils.py:68-117]() |

Sources: [cleverhans/tf2/utils.py]()

### Attack Perturbation Norms

CleverHans supports multiple norm constraints for adversarial perturbations:

```mermaid
graph LR
    subgraph "Perturbation Norms"
        Linf["L∞ Norm (Infinity)"]
        L1["L1 Norm"]
        L2["L2 Norm"]
    end
    
    Linf -->|"max perturbation"| Linf1["Max absolute change<br/>to any single element"]
    L1 -->|"sum of absolute values"| L11["Sum of absolute<br/>perturbation values"]
    L2 -->|"Euclidean distance"| L21["Square root of sum<br/>of squared perturbations"]
    
    subgraph "Implementation Support"
        S1["Well-supported in all attacks"]
        S2["Limited support"]
        S3["Supported in most attacks"]
    end
    
    Linf --> S1
    L1 --> S2
    L2 --> S3
```

Sources: [cleverhans/tf2/utils.py:5-36](), [cleverhans/tf2/utils.py:198-242]()

## Integration with Models

Attack functions in CleverHans take a `model_fn` as input, which is a callable that takes an input tensor and returns the model logits. This design allows for easy integration with models from different frameworks:

```mermaid
graph TD
    A["User Model"] --> B["model_fn Wrapper"]
    B --> C["Attack Function"]
    
    C --> D["Input Tensor x"]
    C --> E["Adversarial Example"]
    
    subgraph "Attack Process"
        D --> F["Forward Pass"]
        F --> G["Compute Loss"]
        G --> H["Compute Gradient"]
        H --> I["Optimize Perturbation"]
        I --> E
    end
```

The decoupled nature of the attack functions allows users to apply the same attack methods to different model architectures and frameworks with minimal code changes.

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py:9-20](), [cleverhans/tf2/attacks/projected_gradient_descent.py:10-25](), [cleverhans/tf2/attacks/momentum_iterative_method.py:10-23]()

## Framework-Specific Implementations

While this page primarily documents the TensorFlow 2 implementations, CleverHans also provides equivalent attack implementations for PyTorch and JAX, following similar design patterns and interfaces.

The attack implementations are organized into framework-specific modules within the CleverHans library, with separate implementations for TensorFlow 2, PyTorch, and JAX to leverage the specific features and optimizations of each framework.

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py](), [cleverhans/tf2/attacks/projected_gradient_descent.py](), [cleverhans/tf2/attacks/momentum_iterative_method.py](), [cleverhans/tf2/attacks/basic_iterative_method.py](), [cleverhans/tf2/attacks/madry_et_al.py]()

---

