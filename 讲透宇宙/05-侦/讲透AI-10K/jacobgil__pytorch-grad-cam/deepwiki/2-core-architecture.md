<!-- source: DeepWiki mcp.deepwiki.com · repo jacobgil/pytorch-grad-cam · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/__init__.py](pytorch_grad_cam/__init__.py)
- [pytorch_grad_cam/activations_and_gradients.py](pytorch_grad_cam/activations_and_gradients.py)
- [pytorch_grad_cam/base_cam.py](pytorch_grad_cam/base_cam.py)
- [pytorch_grad_cam/shapley_cam.py](pytorch_grad_cam/shapley_cam.py)

</details>



This document explains the fundamental architecture of the PyTorch Grad-CAM system, focusing on the core components that serve as the foundation for all CAM (Class Activation Map) methods. For specific implementations of CAM methods, see [CAM Methods](#3). For details about activation extraction, see [Activations and Gradients](#2.2).

## Core Design

The PyTorch Grad-CAM library follows a well-structured object-oriented design that enables various explainability methods to be implemented with minimal code duplication. The system is built around a central abstract base class (`BaseCAM`) which defines the standard interface and flow for all CAM implementations, while delegating specific algorithmic details to subclasses.

```mermaid
classDiagram
    class BaseCAM {
        +model
        +target_layers
        +reshape_transform
        +activations_and_grads
        +uses_gradients
        +compute_input_gradient
        +forward()
        +get_cam_weights()*
        +get_cam_image()
        +__call__()
    }
    
    class ActivationsAndGradients {
        +model
        +activations
        +gradients
        +handles
        +reshape_transform
        +save_activation()
        +save_gradient()
        +__call__()
        +release()
    }
    
    BaseCAM o-- ActivationsAndGradients : uses
    
    GradCAM --|> BaseCAM
    HiResCAM --|> BaseCAM
    GradCAMPlusPlus --|> BaseCAM
    ShapleyCAM --|> BaseCAM
    XGradCAM --|> BaseCAM
    ScoreCAM --|> BaseCAM
    AblationCAM --|> BaseCAM
    EigenCAM --|> BaseCAM
    LayerCAM --|> BaseCAM
    
    class GradCAM {
        +get_cam_weights()
    }
    
    class ShapleyCAM {
        +get_cam_weights()
    }
```

Sources: [pytorch_grad_cam/base_cam.py](), [pytorch_grad_cam/activations_and_gradients.py](), [pytorch_grad_cam/__init__.py]()

## Key Components

The core architecture consists of two primary components:

1. **BaseCAM**: Abstract base class providing the template for all CAM implementations
2. **ActivationsAndGradients**: Class responsible for extracting layer activations and gradients

### BaseCAM

The `BaseCAM` class serves as the foundation for all CAM implementations. It defines:

- The common interface for generating class activation maps
- A template method pattern for the CAM generation process
- Shared functionality for processing activations and gradients

All specific CAM methods (GradCAM, ShapleyCAM, etc.) inherit from this class and primarily override the `get_cam_weights` method to implement their unique approach to generating weights.

Key attributes:
- `model`: The PyTorch model being explained
- `target_layers`: List of layers to extract activations from
- `reshape_transform`: Optional function to reshape activations (important for non-CNN architectures)
- `uses_gradients`: Flag indicating if the method uses gradients (most do, but not all)
- `activations_and_grads`: Instance of ActivationsAndGradients for extracting activations and gradients

Key methods:
- `__call__`: Main entry point for generating CAMs
- `forward`: Core implementation of the CAM generation process
- `get_cam_weights`: Abstract method implemented by subclasses to define how weights are calculated
- `get_cam_image`: Applies weights to activations to generate the CAM
- `aggregate_multi_layers`: Combines CAMs from multiple target layers

Sources: [pytorch_grad_cam/base_cam.py:13-223]()

### ActivationsAndGradients

The `ActivationsAndGradients` class is responsible for extracting activations and registering gradients from the target layers of a model. It uses PyTorch's hook mechanism to capture this information during forward and backward passes.

Key attributes:
- `model`: Reference to the model being explained
- `activations`: List to store activations from target layers
- `gradients`: List to store gradients from target layers
- `handles`: References to registered hooks (for cleanup)

Key methods:
- `save_activation`: Hook function to capture activations during forward pass
- `save_gradient`: Hook function to capture gradients during backward pass
- `__call__`: Wrapper around model's forward pass that collects activations and gradients
- `release`: Removes all registered hooks to avoid memory leaks

Sources: [pytorch_grad_cam/activations_and_gradients.py:1-53]()

## Core Workflow

The following diagram illustrates the workflow of the CAM generation process:

```mermaid
sequenceDiagram
    participant Client
    participant BaseCAM as "BaseCAM"
    participant AG as "ActivationsAndGradients"
    participant Model as "Model"
    participant Subclass as "CAM Method (Subclass)"
    
    Client->>BaseCAM: __call__(input_tensor, targets)
    BaseCAM->>BaseCAM: forward(input_tensor, targets)
    BaseCAM->>AG: __call__(input_tensor)
    AG->>Model: Forward pass
    Note over AG,Model: Activations captured via hooks
    AG-->>BaseCAM: Return model outputs
    
    BaseCAM->>Model: zero_grad()
    
    BaseCAM->>BaseCAM: Compute loss from targets
    BaseCAM->>Model: Loss backward pass
    Note over AG,Model: Gradients captured via hooks
    
    BaseCAM->>BaseCAM: compute_cam_per_layer()
    loop For each target layer
        BaseCAM->>Subclass: get_cam_weights(activations, grads)
        Subclass-->>BaseCAM: Return weights
        BaseCAM->>BaseCAM: get_cam_image(weights, activations)
        BaseCAM->>BaseCAM: Scale and post-process CAM
    end
    
    BaseCAM->>BaseCAM: aggregate_multi_layers()
    BaseCAM-->>Client: Return final CAM
```

Sources: [pytorch_grad_cam/base_cam.py:93-130](), [pytorch_grad_cam/base_cam.py:198-209]()

### CAM Generation Process

The core workflow follows these steps:

1. **Initialization**:
   - Create a `BaseCAM` subclass instance with a model and target layers
   - An `ActivationsAndGradients` instance is created to handle hooks

2. **Forward Pass**:
   - When `__call__` is invoked, the forward method runs the model with provided input
   - Layer activations are captured via hooks during this pass

3. **Backward Pass**:
   - If the method uses gradients, a backward pass is performed
   - This calculates gradients with respect to target classes
   - Gradients are captured via hooks

4. **CAM Computation**:
   - For each target layer:
     - The subclass's `get_cam_weights` method calculates weights from activations and gradients
     - Weights are applied to activations to generate a CAM
     - The CAM is scaled to match input dimensions

5. **Aggregation**:
   - If multiple target layers are specified, their CAMs are aggregated
   - The final result is returned as a numpy array

Sources: [pytorch_grad_cam/base_cam.py:142-175]()

## Extension Mechanism

The architecture is designed for extensibility through several mechanisms:

```mermaid
graph TD
    subgraph "Extension Points"
        A["Custom CAM Methods"]
        B["Reshape Transforms"]
        C["Target Selectors"]
        D["Multi-layer Aggregation"]
    end
    
    subgraph "Implementation"
        A1["Inherit from BaseCAM"]
        A2["Override get_cam_weights()"]
        B1["Define custom transform function"]
        B2["Pass to reshape_transform parameter"]
        C1["Create custom target classes"]
        C2["Implement __call__(output)"]
        D1["Override aggregate_multi_layers()"]
    end
    
    A --> A1 --> A2
    B --> B1 --> B2
    C --> C1 --> C2
    D --> D1
```

1. **New CAM Methods**: By subclassing `BaseCAM` and overriding `get_cam_weights`
   - Example: `ShapleyCAM` implements a Shapley value approach by computing Hessian-vector products
   - Each subclass defines its unique weight calculation logic

2. **Reshape Transforms**: Custom functions to handle different model architectures
   - Essential for adapting to non-CNN architectures like Vision Transformers
   - Transforms activations into a format compatible with the CAM computation

3. **Custom Targets**: Flexibility in specifying what outputs to explain
   - Default is classifier outputs, but can be extended to object detection and other tasks
   - Implemented via custom target classes that implement `__call__(output)`

4. **Multi-layer Aggregation**: Customizing how CAMs from multiple layers are combined
   - The default implementation uses mean aggregation
   - Can be overridden for custom aggregation strategies

Sources: [pytorch_grad_cam/base_cam.py:56-64](), [pytorch_grad_cam/shapley_cam.py:11-60]()

## System Constraints and Considerations

The core architecture has several important constraints and design considerations:

1. **Memory Management**: 
   - The `release()` method is crucial for removing hooks to prevent memory leaks
   - Context manager protocol (`__enter__`, `__exit__`) implemented for safe usage with `with` statements

2. **Device Compatibility**:
   - Automatically uses the same device as the model (CPU, GPU, HPU)
   - Special handling for Habana Gaudi processors (HPU)

3. **Test-Time Augmentation**:
   - Built-in support for smoothing results through test-time augmentation
   - Can be enabled via the `aug_smooth` parameter

4. **Computational Graph Handling**:
   - Option to detach activations and gradients for memory efficiency
   - Advanced methods like ShapleyCAM require maintaining the computational graph

Sources: [pytorch_grad_cam/base_cam.py:211-222](), [pytorch_grad_cam/base_cam.py:24-35](), [pytorch_grad_cam/base_cam.py:177-196]()

## Implementation Example

Here's a simplified representation of the workflow when using a CAM method:

```mermaid
graph TD
    subgraph "User Code"
        A["1. Create model"]
        B["2. Identify target layers"]
        C["3. Initialize CAM method"]
        D["4. Process input image"]
        E["5. Generate heatmap"]
    end
    
    subgraph "Internal Flow"
        F["BaseCAM.__call__"]
        G["ActivationsAndGradients.__call__"]
        H["Forward Pass + Hook Execution"]
        I["Backward Pass + Hook Execution"]
        J["get_cam_weights (subclass method)"]
        K["get_cam_image"]
        L["Return CAM heatmap"]
    end
    
    A --> B --> C
    C --> D --> E
    
    E --> F
    F --> G --> H --> I --> J --> K --> L
    L --> E
```

This diagram illustrates the steps a user would take to implement a CAM visualization and how these steps correspond to the internal flow within the architecture.

Sources: [pytorch_grad_cam/base_cam.py:198-209](), [pytorch_grad_cam/activations_and_gradients.py:45-48]()

## Summary

The core architecture of PyTorch Grad-CAM provides:

1. A flexible, extensible foundation for implementing various CAM methods
2. Clean separation of concerns between activation extraction, weight calculation, and visualization
3. Support for different model architectures through reshape transforms
4. A consistent interface for all CAM methods

This design enables researchers and practitioners to easily implement new CAM variants while reusing the core infrastructure for activation and gradient extraction, as well as visualization generation.

Sources: [pytorch_grad_cam/base_cam.py](), [pytorch_grad_cam/activations_and_gradients.py](), [pytorch_grad_cam/__init__.py]()

---

