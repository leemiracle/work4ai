<!-- source: DeepWiki mcp.deepwiki.com · repo bethgelab/foolbox · page 3 Attack Implementations · fetched 2026-11-28 -->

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

