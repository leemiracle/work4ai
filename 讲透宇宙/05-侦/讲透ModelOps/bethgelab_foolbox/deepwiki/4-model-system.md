<!-- source: DeepWiki mcp.deepwiki.com · repo bethgelab/foolbox · page 4 Model System · fetched 2026-11-28 -->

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

