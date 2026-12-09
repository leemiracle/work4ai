<!-- source: DeepWiki mcp.deepwiki.com · repo bethgelab/foolbox · page 5 Advanced Usage · fetched 2026-11-28 -->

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

