# Page: Introduction to Chainer

# Introduction to Chainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [appveyor/install.ps1](appveyor/install.ps1)
- [appveyor/run_with_env.cmd](appveyor/run_with_env.cmd)
- [chainer/_version.py](chainer/_version.py)
- [chainer_bibtex.txt](chainer_bibtex.txt)
- [docker/intel/python3/Dockerfile](docker/intel/python3/Dockerfile)
- [docker/python3/Dockerfile](docker/python3/Dockerfile)
- [docs/source/_static/css/modified_theme.css](docs/source/_static/css/modified_theme.css)
- [docs/source/_templates/autosummary/class.rst](docs/source/_templates/autosummary/class.rst)
- [docs/source/compatibility.rst](docs/source/compatibility.rst)
- [docs/source/contribution.rst](docs/source/contribution.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



Chainer is a flexible, intuitive deep learning framework written in Python. This page provides an overview of Chainer's core concepts, architecture, and installation process. For more detailed information about specific components, please refer to the relevant sections of this wiki.

## What is Chainer?

Chainer is a Python-based deep learning framework designed to be flexible and intuitive. It was developed to support various neural network architectures, including feed-forward nets, convolutional networks, recurrent networks, and recursive networks. Chainer's key distinguishing feature is its "define-by-run" approach (also known as dynamic computational graphs), which differentiates it from other deep learning frameworks that use a "define-and-run" approach.

**Note:** As of December 2019, Chainer is under a maintenance phase and further development is limited to bug fixes and maintenance only. New features are not being added to the codebase.

Sources: [README.md:28-31](), [docs/source/index.rst:5-9]()

## Core Concepts and Philosophy

### Define-by-Run Approach

Unlike traditional deep learning frameworks that require a computational graph to be defined before execution, Chainer builds the graph dynamically during runtime. This "define-by-run" approach offers several advantages:

1. **Intuitive debugging**: Since the graph is built during runtime, it's easier to debug code using standard Python tools.
2. **Support for dynamic networks**: Networks can change their structure during training.
3. **Natural integration with Python**: Control flow statements (if/else, loops) can be used within the model definition.

```mermaid
graph TD
    subgraph "Define-and-Run Approach (Other Frameworks)"
        A1["Define Model Structure"] --> B1["Compile Graph"]
        B1 --> C1["Execute Graph with Data"]
        C1 --> D1["Get Results"]
    end
    
    subgraph "Define-by-Run Approach (Chainer)"
        A2["Define Model Operations"] --> B2["Execute Operations with Data"]
        B2 --> C2["Graph is Built During Execution"]
        C2 --> D2["Get Results"]
        C2 --> E2["Graph Available for Backpropagation"]
    end
```

Sources: [README.md:28-31]()

### Variable and FunctionNode: Building Blocks of Computation

At the core of Chainer's computational model are the `Variable` and `FunctionNode` classes. These form the building blocks for constructing computational graphs:

- `Variable`: Holds data (tensors) and gradient information
- `FunctionNode`: Defines operations between variables

```mermaid
graph LR
    subgraph "Computational Graph Building"
        V1["Variable (Input)"] --> F1["FunctionNode"]
        F1 --> V2["Variable (Output)"]
        V2 --> F2["FunctionNode"]
        F2 --> V3["Variable (Output)"]
        
        V3 -- "Backward()" --> F2
        F2 -- "Gradient Propagation" --> V2
        V2 -- "Backward()" --> F1
        F1 -- "Gradient Propagation" --> V1
    end
```

Sources: [README.md:28-31]()

## System Architecture Overview

Chainer is organized into several core components that work together to provide a complete deep learning framework.

### Core Components

```mermaid
graph TD
    subgraph "Core Architecture"
        A["Variable"] <--> B["FunctionNode"]
        A --> C["Link"]
        C --> D["Chain"]
        D --> E["Optimizer"]
        F["Computational Graph"] --> A
        F --> B
    end
    
    subgraph "Backend Systems"
        G["chainer.backend"] --> H["CPU/NumPy"]
        G --> I["GPU/CuPy"]
        G --> J["Intel64/iDeep"]
        G --> K["ChainerX"]
    end
    
    subgraph "Training System"
        L["Trainer"] --> M["Updater"]
        L --> N["Extensions"]
        N --> N1["Evaluator"]
        N --> N2["LogReport"]
        N --> N3["PrintReport"]
    end
    
    C -.uses.-> O["Functions"]
    A -.resides on.-> G
    B -.executes on.-> G
    E -.used by.-> M
```

The architecture of Chainer consists of several key components:

1. **Variable and FunctionNode**: The foundation of the computational graph system.
2. **Link and Chain**: Building blocks for neural network models.
3. **Optimizer**: Algorithms to update model parameters.
4. **Backends**: Device abstractions for different hardware (CPU, GPU, etc.).
5. **Trainer**: High-level API for training models.

Sources: [setup.py:124-189](), [README.md:28-31]()

### Neural Network Building Blocks

Chainer provides a rich set of neural network building blocks:

```mermaid
graph TD
    subgraph "Neural Network Components"
        A["Link"] --> B["Parameter"]
        
        subgraph "Layer Types"
            A --> C["Convolution2D"]
            A --> D["Linear"]
            A --> E["LSTM"]
            A --> F["BatchNormalization"]
        end
        
        subgraph "Functions"
            G["Function"] --> H["Activation Functions"]
            G --> I["Loss Functions"]
            G --> J["Pooling Operations"]
            
            H --> H1["ReLU"]
            H --> H2["Sigmoid"]
            
            I --> I1["SoftmaxCrossEntropy"]
            I --> I2["MeanSquaredError"]
            
            J --> J1["MaxPooling2D"]
            J --> J2["AveragePooling2D"]
        end
    end
    
    subgraph "Model Examples"
        K["Pre-implemented Models"] --> L["ResNet"]
        K --> M["VGG"]
        K --> N["GoogLeNet"]
    end
    
    A -.uses.-> G
```

Sources: [setup.py:124-189]()

## Installation

### Requirements

To use Chainer, you need:

- Python (3.5.2+, 3.6.0+, 3.7.0+, or 3.8.0+)
- NumPy (1.9 to 1.17)

For hardware acceleration, you can install optional components:

- NVIDIA CUDA/cuDNN via CuPy 7.7+
- Intel CPU optimization via iDeep 2.0.0.post3+ (experimental)

### Basic Installation

Chainer can be installed using pip:

```
pip install chainer
```

### Enabling CUDA Support

To enable GPU acceleration, install CuPy:

```
pip install cupy-cuda<version>
```

Replace `<version>` with your CUDA version (e.g., `cupy-cuda101` for CUDA 10.1).

### Docker Image

Chainer provides an official Docker image with CUDA support:

```
nvidia-docker run -it chainer/chainer /bin/bash
```

Sources: [docs/source/install.rst:1-205](), [setup.py:24-71](), [docker/python3/Dockerfile:1-17](), [docker/intel/python3/Dockerfile:1-19]()

## Current Status

As announced in December 2019, Chainer is now under the maintenance phase. Further development is limited to bug fixes and maintenance only. The current stable version is 7.8.1.

Users are encouraged to explore other deep learning frameworks for new projects, while existing Chainer projects will continue to be supported for bug fixes.

Sources: [README.md:1-1](), [chainer/_version.py:1-1](), [docs/source/index.rst:11-13]()

## Next Steps

For more detailed information about Chainer components, refer to these wiki pages:

- [Core Components](#2) - Details on Variables, Links, and other core elements
- [Backend System](#3) - Information about device abstraction and backends
- [Functions and Links](#4) - Documentation of neural network operations
- [Training System](#6) - Guide to training models with Chainer

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/__init__.py](chainer/__init__.py)
- [chainer/_backprop_utils.py](chainer/_backprop_utils.py)
- [chainer/device_resident.py](chainer/device_resident.py)
- [chainer/function.py](chainer/function.py)
- [chainer/function_node.py](chainer/function_node.py)
- [chainer/link.py](chainer/link.py)
- [chainer/optimizer.py](chainer/optimizer.py)
- [chainer/sequential.py](chainer/sequential.py)
- [chainer/variable.py](chainer/variable.py)
- [tests/chainer_tests/test_backprop_utils.py](tests/chainer_tests/test_backprop_utils.py)
- [tests/chainer_tests/test_function.py](tests/chainer_tests/test_function.py)
- [tests/chainer_tests/test_function_node.py](tests/chainer_tests/test_function_node.py)
- [tests/chainer_tests/test_link.py](tests/chainer_tests/test_link.py)
- [tests/chainer_tests/test_optimizer.py](tests/chainer_tests/test_optimizer.py)
- [tests/chainer_tests/test_sequential.py](tests/chainer_tests/test_sequential.py)
- [tests/chainer_tests/test_variable.py](tests/chainer_tests/test_variable.py)

</details>



This page provides an overview of the fundamental building blocks that form the architecture of Chainer. These components work together to implement Chainer's "Define-by-Run" approach, where the computational graph is constructed dynamically during execution.

For information about backend systems and device abstraction, see [Backend System](#3).

## Overview of Core Components

Chainer's architecture is built around several key components that work together to provide a flexible framework for deep learning:

```mermaid
graph TD
    subgraph "Core Components"
        V["Variable"] -->|"creates gradient"| VN["VariableNode"]
        FN["FunctionNode"] -->|"operates on"| V
        FN -->|"creates"| V2["new Variable"]
        V2 -->|"references"| FN
        L["Link"] -->|"contains"| P["Parameter"]
        P -->|"is a"| V
        O["Optimizer"] -->|"updates"| P
    end
```

Sources: [chainer/variable.py:162-481](https://github.com/chainer/chainer/blob/master/chainer/variable.py), [chainer/function_node.py:40-162](https://github.com/chainer/chainer/blob/master/chainer/function_node.py), [chainer/link.py:49-140](https://github.com/chainer/chainer/blob/master/chainer/link.py), [chainer/optimizer.py:148-195](https://github.com/chainer/chainer/blob/master/chainer/optimizer.py)

## Variable and VariableNode

`Variable` is the fundamental data structure in Chainer that represents tensors with automatic differentiation capabilities.

```mermaid
graph TD
    subgraph "Variable System"
        VA["Variable"] -->|"has"| A["array/data"]
        VA -->|"has"| G["grad"]
        VA -->|"has"| VN["VariableNode"]
        VA -->|"requires_grad=True/False"| GC["gradient computation"]
        
        VN -->|"has"| CR["creator_node"]
        VN -->|"has"| RK["rank"]
        VN -->|"references"| D["data (if retained)"]
        
        CR -->|"references"| FN["FunctionNode"]
    end
```

### Variable

The `Variable` class encapsulates an array (NumPy, CuPy, or ChainerX) and provides the interface for automatic differentiation. It keeps track of the gradient computation and maintains a reference to its corresponding `VariableNode` in the computational graph.

Key properties and methods:
- `array` or `data`: The underlying data array
- `grad`: Gradient array with respect to this variable
- `backward()`: Computes gradients of all variables in the graph
- `requires_grad`: Boolean flag indicating if gradients should be calculated
- `creator_node`: Reference to the function node that created this variable

### VariableNode

Each `Variable` is associated with a `VariableNode` object that represents it in the computational graph. The node holds information about the variable's creator and its position in the graph.

Key properties:
- `creator_node`: Reference to the function node that created this variable
- `rank`: Topological position in the computational graph
- `data`: Data array (if retained during computation)
- `grad`: Gradient data (accessed via the corresponding variable)

Sources: [chainer/variable.py:161-480](https://github.com/chainer/chainer/blob/master/chainer/variable.py), [chainer/variable.py:489-1016](https://github.com/chainer/chainer/blob/master/chainer/variable.py), [tests/chainer_tests/test_variable.py:26-482](https://github.com/chainer/chainer/blob/master/tests/chainer_tests/test_variable.py)

## FunctionNode and Function

The computation in Chainer is defined by `FunctionNode` and `Function` classes. These define operations that transform variables and build the computational graph.

```mermaid
graph TD
    subgraph "Function System"
        FN["FunctionNode"] -->|"inputs"| VI["Variable (input)"]
        FN -->|"creates"| VO["Variable (output)"]
        FN -->|"defines"| FWD["forward()"]
        FN -->|"defines"| BWD["backward()"]
        
        F["Function"] -->|"adapts via"| FA["FunctionAdapter"]
        FA -->|"inherits"| FN
        
        FN -->|"has"| RNK["rank"]
        FN -->|"has"| HOOKS["function_hooks"]
    end
```

### FunctionNode

The `FunctionNode` class represents a node in the computational graph that corresponds to an operation. It defines both forward computation and backward gradient calculation.

Key methods:
- `apply()`: Applies the function to input variables and builds the graph
- `forward()`: Implements the forward computation (device-specific implementations may also be provided: `forward_cpu()`, `forward_gpu()`)
- `backward()`: Computes the gradients during backpropagation
- `retain_inputs()`: Specifies which input arrays to retain for backward
- `retain_outputs()`: Specifies which output arrays to retain for backward

### Function

The `Function` class is an older interface that is maintained for backward compatibility. It wraps `FunctionNode` via the `FunctionAdapter` class.

Sources: [chainer/function_node.py:40-165](https://github.com/chainer/chainer/blob/master/chainer/function_node.py), [chainer/function.py:112-235](https://github.com/chainer/chainer/blob/master/chainer/function.py), [chainer/function.py:236-353](https://github.com/chainer/chainer/blob/master/chainer/function.py), [tests/chainer_tests/test_function_node.py:39-209](https://github.com/chainer/chainer/blob/master/tests/chainer_tests/test_function_node.py)

## Computational Graph

The computational graph in Chainer is implicitly built during the forward pass when functions are applied to variables.

```mermaid
graph TB
    subgraph "Computational Graph Construction"
        V1["Variable x"] -->|"input to"| FN1["FunctionNode f"]
        FN1 -->|"creates"| V2["Variable y"]
        V2 -->|"input to"| FN2["FunctionNode g"]
        FN2 -->|"creates"| V3["Variable z"]
        
        V2 -->|"creator_node"| FN1
        V3 -->|"creator_node"| FN2
        
        BW["backward() call"] -->|"starts from"| V3
        BW -->|"propagates through"| FN2
        BW -->|"then to"| V2
        BW -->|"and finally to"| FN1
        BW -->|"computing gradient of"| V1
    end
```

The diagram above shows how a simple computation `z = g(y)` where `y = f(x)` builds a computational graph. When `backward()` is called on `z`, gradients are propagated back through the graph to compute the gradient of `x`.

Key aspects of the computational graph:
- Built dynamically during forward computation
- Nodes are connected through `creator_node` references
- Gradients flow backward through the graph when `backward()` is called
- Each node has a rank determined by its position in the graph

Sources: [chainer/function_node.py:242-434](https://github.com/chainer/chainer/blob/master/chainer/function_node.py), [chainer/_backprop_utils.py:93-209](https://github.com/chainer/chainer/blob/master/chainer/_backprop_utils.py), [chainer/variable.py:916-939](https://github.com/chainer/chainer/blob/master/chainer/variable.py)

## Link and Chain

`Link` is the base class for all model components in Chainer. It manages parameters and defines network operations.

```mermaid
graph TD
    subgraph "Link System"
        L["Link"] -->|"contains"| P["Parameter"]
        P -->|"is a special"| V["Variable"]
        
        L -->|"has"| PS["persistent values"]
        L -->|"serializable via"| SER["serialize()"]
        
        C["Chain"] -->|"inherits from"| L
        C -->|"contains children"| L1["Link 1"]
        C -->|"contains children"| L2["Link 2"]
        
        CL["ChainList"] -->|"inherits from"| L
        CL -->|"contains list of"| LX["Link instances"]
        
        SEQ["Sequential"] -->|"inherits from"| CL
        SEQ -->|"simplifies"| MDL["model definition"]
    end
```

### Link

The `Link` class is a building block for neural network models that provides parameter management. A link can have parameters (e.g., weights and biases) and persistent values.

Key features:
- `init_scope()`: Context manager for parameter registration
- `add_param()`: Registers a parameter to the link
- `params()`: Returns a generator of all parameters in the link
- `namedparams()`: Returns a generator of (name, parameter) pairs
- `copy()`: Creates a copy of the link with different copy modes
- `to_device()`: Moves parameters to a specified device
- `cleargrads()`: Clears all gradients of parameters

### Chain and ChainList

`Chain` and `ChainList` are subclasses of `Link` that allow for creating hierarchical models:

- `Chain`: Contains links as attributes, accessed by name
- `ChainList`: Contains an ordered list of links, accessed by index

### Sequential

`Sequential` is a special type of `ChainList` that simplifies model definition by allowing a sequence of operations to be applied in order.

Sources: [chainer/link.py:49-150](https://github.com/chainer/chainer/blob/master/chainer/link.py), [chainer/link.py:151-670](https://github.com/chainer/chainer/blob/master/chainer/link.py), [chainer/sequential.py:7-120](https://github.com/chainer/chainer/blob/master/chainer/sequential.py), [tests/chainer_tests/test_link.py:118-235](https://github.com/chainer/chainer/blob/master/tests/chainer_tests/test_link.py)

## Optimizers

Optimizers are responsible for updating parameter values during training based on their gradients.

```mermaid
graph TD
    subgraph "Optimizer System"
        O["Optimizer"] -->|"targets"| L["Link"]
        O -->|"updates"| P["Parameter"]
        O -->|"uses"| UR["UpdateRule"]
        O -->|"has"| HP["Hyperparameter"]
        
        UR -->|"defines"| UC["update_core()"]
        UR -->|"has"| ST["state (e.g., momentum)"]
        UR -->|"calls"| H["Hook functions"]
        
        HP -->|"contains"| LR["learning_rate"]
        HP -->|"contains"| WD["weight_decay"]
    end
```

### UpdateRule

The `UpdateRule` class encapsulates an update algorithm for a single parameter.

Key features:
- `update()`: Updates the parameter using the current gradient
- `update_core()`: Core implementation of the update rule (algorithm-specific)
- `state`: Dictionary for maintaining state (e.g., momentum values)
- `add_hook()`: Adds a hook function called before/after updates

### Optimizer

The `Optimizer` class manages multiple update rules and coordinates the parameter updates for an entire model.

Key features:
- `setup()`: Sets up the optimizer to update a link's parameters
- `update()`: Updates all parameters based on their gradients
- `add_hook()`: Adds a hook function to all update rules
- `use_cleargrads()`: Configures the behavior for gradient initialization

### Hyperparameter

The `Hyperparameter` class provides a hierarchical structure for managing optimization hyperparameters like learning rate and weight decay.

Sources: [chainer/optimizer.py:92-127](https://github.com/chainer/chainer/blob/master/chainer/optimizer.py), [chainer/optimizer.py:148-504](https://github.com/chainer/chainer/blob/master/chainer/optimizer.py), [tests/chainer_tests/test_optimizer.py:37-67](https://github.com/chainer/chainer/blob/master/tests/chainer_tests/test_optimizer.py)

## Interaction Between Core Components

The following diagram illustrates how all the core components interact during training:

```mermaid
graph TD
    subgraph "Training Flow"
        D["Data"] -->|"fed to"| M["Model (Link)"]
        M -->|"contains"| P["Parameters"]
        M -->|"forward computation"| F["FunctionNodes"]
        F -->|"create"| V["Output Variables"]
        V -->|"compared with"| T["Target"]
        V -->|"compute"| L["Loss"]
        L -->|"calls"| B["backward()"]
        B -->|"computes"| G["Gradients"]
        G -->|"stored in"| P
        O["Optimizer"] -->|"updates based on"| G
        O -->|"modifies"| P
    end
```

This workflow represents a typical training iteration in Chainer:

1. Data is fed to a model (a Link subclass)
2. The model performs forward computation using FunctionNodes
3. This creates output Variables
4. Loss is computed by comparing outputs with targets
5. Backward propagation computes gradients of all parameters
6. The optimizer updates parameters based on their gradients

Sources: [chainer/__init__.py:92-235](https://github.com/chainer/chainer/blob/master/chainer/__init__.py), [chainer/variable.py:1059-1100](https://github.com/chainer/chainer/blob/master/chainer/variable.py), [chainer/optimizer.py:505-750](https://github.com/chainer/chainer/blob/master/chainer/optimizer.py)

## Device Abstraction in Core Components

All core components inherit from `DeviceResident`, which provides the capability to move objects between different devices (CPU, GPU, etc.).

```mermaid
graph TD
    subgraph "Device Abstraction"
        DR["DeviceResident"] -->|"base class for"| V["Variable"]
        DR -->|"base class for"| L["Link"]
        DR -->|"provides"| TD["to_device()"]
        DR -->|"has property"| D["device"]
        DR -->|"has property"| XP["xp (array module)"]
    end
```

This device abstraction allows Chainer's core components to seamlessly operate across different hardware, with consistent APIs for CPU, GPU, and other specialized hardware.

Sources: [chainer/device_resident.py:29-162](https://github.com/chainer/chainer/blob/master/chainer/device_resident.py)

---

# Page: Variable and FunctionNode

# Variable and FunctionNode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/__init__.py](chainer/__init__.py)
- [chainer/_backprop_utils.py](chainer/_backprop_utils.py)
- [chainer/device_resident.py](chainer/device_resident.py)
- [chainer/function.py](chainer/function.py)
- [chainer/function_node.py](chainer/function_node.py)
- [chainer/link.py](chainer/link.py)
- [chainer/optimizer.py](chainer/optimizer.py)
- [chainer/sequential.py](chainer/sequential.py)
- [chainer/variable.py](chainer/variable.py)
- [tests/chainer_tests/test_backprop_utils.py](tests/chainer_tests/test_backprop_utils.py)
- [tests/chainer_tests/test_function.py](tests/chainer_tests/test_function.py)
- [tests/chainer_tests/test_function_node.py](tests/chainer_tests/test_function_node.py)
- [tests/chainer_tests/test_link.py](tests/chainer_tests/test_link.py)
- [tests/chainer_tests/test_optimizer.py](tests/chainer_tests/test_optimizer.py)
- [tests/chainer_tests/test_sequential.py](tests/chainer_tests/test_sequential.py)
- [tests/chainer_tests/test_variable.py](tests/chainer_tests/test_variable.py)

</details>



This document explains the core computational graph components in Chainer - the `Variable` and `FunctionNode` classes. These two classes form the foundation of Chainer's define-by-run approach to building and executing computational graphs for automatic differentiation. For information about higher-level neural network components built on these foundations, see [Link and Chain](#2.2). For details about the computational graph structure itself, see [Computational Graph](#2.3).

## Overview

In Chainer, computation is represented as a directed graph where the nodes are either variables or functions, and the edges represent data flowing through the computation. The `Variable` class wraps data arrays, manages their state, and keeps track of the gradient information needed for backpropagation. `FunctionNode` defines operations that transform variables, forming connections in the computational graph that enable automatic differentiation.

```mermaid
graph TD
    subgraph "Computational Graph Structure"
        V1["Variable"] --- VN1["VariableNode"]
        V2["Variable"] --- VN2["VariableNode"]
        VN1 --> FN["FunctionNode"]
        VN2 --> FN
        FN --> VN3["VariableNode"]
        VN3 --- V3["Variable"]
        
        VN1 -.References.-> D1["Data Array"]
        VN2 -.References.-> D2["Data Array"]
        VN3 -.References.-> D3["Data Array"]

        V1 -.Gradient.-> G1["Grad Array"]
        V2 -.Gradient.-> G2["Grad Array"]
        V3 -.Gradient.-> G3["Grad Array"]
    end
```

Sources: [chainer/variable.py:489-1011](chainer/variable.py:489-1011), [chainer/function_node.py:40-146](chainer/function_node.py:40-146)

## Variable

The `Variable` class is the primary user-facing interface for working with data in Chainer. It wraps array data (NumPy, CuPy, or ChainerX arrays) and provides functionality for tracking operations performed on the data, enabling automatic differentiation.

### Key Properties

- **data/array**: The underlying data array (can be accessed via either property)
- **grad**: The gradient array for backpropagation
- **creator_node**: Reference to the `FunctionNode` that created this variable
- **requires_grad**: Whether gradients should be computed for this variable
- **node**: The `VariableNode` object that represents this variable in the computational graph

### Usage

Variables can be created directly from array-like objects:

```python
import numpy as np
import chainer
x = chainer.Variable(np.array([1, 2, 3], dtype=np.float32))
```

Operations on Variables create a computational graph automatically:

```python
y = x * 2 + 1  # Creates FunctionNodes for multiplication and addition
```

Sources: [chainer/variable.py:489-503](chainer/variable.py:489-503), [chainer/variable.py:916-924](chainer/variable.py:916-924)

## VariableNode

The `VariableNode` class represents a variable node in the computational graph. While `Variable` is the user-facing interface, `VariableNode` is its internal representation within the graph. Each `Variable` has a reference to a `VariableNode` through its `node` property.

### Key Properties

- **creator_node**: The `FunctionNode` that created this node
- **data**: The data array (may be None if not retained)
- **grad**: The gradient array
- **rank**: Ordinal following the topological order of the graph
- **requires_grad**: Whether this node requires gradient computation

`VariableNode` objects are created automatically when a `Variable` is created. They maintain references to `FunctionNode` objects, forming the edges of the computational graph.

Sources: [chainer/variable.py:161-205](chainer/variable.py:161-205), [chainer/variable.py:206-275](chainer/variable.py:206-275)

## FunctionNode

The `FunctionNode` class represents operations in the computational graph. It transforms input variables into output variables and provides methods for both forward computation and backward gradient propagation.

### Key Methods

- **apply**: Creates output variables from input variables and builds the connections in the computational graph.
- **forward**: Implements the forward computation (must be overridden by subclasses).
- **backward**: Implements the backward computation for gradient calculation (must be overridden by subclasses).

### Forward Computation Process

During the `apply` method, a `FunctionNode`:
1. Extracts data from input variables
2. Applies type checking if enabled
3. Calls appropriate forward implementation (CPU, GPU, or ChainerX)
4. Creates output variable objects
5. Establishes connections in the computational graph when backpropagation is enabled

### Backward Computation Process

During backward propagation, a `FunctionNode`:
1. Receives gradients with respect to its outputs
2. Computes gradients with respect to its inputs
3. Propagates these gradients backward to its input nodes

Sources: [chainer/function_node.py:40-96](chainer/function_node.py:40-96), [chainer/function_node.py:242-433](chainer/function_node.py:242-433)

## Computational Graph Creation and Backpropagation

The following diagram shows how `Variable` and `FunctionNode` instances interact to create the computational graph during forward computation, and how gradients flow during backpropagation:

```mermaid
sequenceDiagram
    participant User
    participant Var1 as "Input Variable"
    participant FNode as "FunctionNode"
    participant Var2 as "Output Variable"
    
    User->>Var1: Create input variable
    User->>FNode: FNode.apply([Var1, ...])
    FNode->>FNode: forward computation
    FNode->>Var2: Create output variable
    FNode->>Var2: Set creator_node to self
    FNode->>Var1: Add reference to input.node
    Var2->>User: Return output variable
    
    User->>Var2: Call backward()
    Var2->>FNode: Get creator_node
    FNode->>FNode: Compute input gradients
    FNode->>Var1: Propagate gradient
```

Sources: [chainer/variable.py:884-914](chainer/variable.py:884-914), [chainer/_backprop_utils.py:93-210](chainer/_backprop_utils.py:93-210) 

## Detailed Implementation

### Variable Class Structure

The `Variable` class is implemented with several key components:

1. **Data storage**: Variables store data arrays and manage their device placement
2. **Gradient information**: Tracks gradient arrays for backpropagation
3. **Graph connections**: Maintains references to creator functions and created variables
4. **Overloaded operators**: Implements Python operators (+, -, *, /) to create computational graph automatically

Variables come in two main variants internally:
- Regular variables (using NumPy/CuPy)
- ChainerX variables (using the ChainerX backend)

Each has slightly different implementation details, but they present a unified interface to users.

```mermaid
classDiagram
    class Variable {
        +array: ndarray
        +grad: ndarray
        +requires_grad: bool
        +node: VariableNode
        +creator_node: FunctionNode
        +backward()
        +cleargrad()
        +__add__(other)
        +__mul__(other)
        +__sub__(other)
        +...()
    }
    
    class VariableNode {
        +creator_node: FunctionNode
        +data: ndarray
        +grad: ndarray
        +requires_grad: bool
        +rank: int
        +retain_data()
    }
    
    Variable --> VariableNode: has
    VariableNode --> FunctionNode: references
```

Sources: [chainer/variable.py:489-600](chainer/variable.py:489-600), [chainer/variable.py:161-183](chainer/variable.py:161-183)

### FunctionNode Implementation

`FunctionNode` implements the core function behavior with various specializations:

1. **Device-specific implementations**: Functions can have separate implementations for CPU, GPU, and ChainerX
2. **Type checking**: Validates input types during forward computation
3. **Gradient accumulation**: Efficiently accumulates gradients during backpropagation
4. **Input/output retention**: Selectively retains inputs and outputs needed for backward computation

```mermaid
classDiagram
    class FunctionNode {
        +inputs: tuple[VariableNode]
        +outputs: tuple[weak_ref[VariableNode]]
        +rank: int
        +apply(inputs)
        +forward(inputs)
        +backward(target_input_indexes, grad_outputs)
        +check_type_forward(in_types)
        +retain_inputs(indexes)
        +retain_outputs(indexes)
    }
    
    class ConcreteFunction {
        +forward_cpu(inputs)
        +forward_gpu(inputs)
        +forward_chainerx(inputs)
        +backward(target_input_indexes, grad_outputs)
    }
    
    FunctionNode <|-- ConcreteFunction: inherits
    FunctionNode --> VariableNode: references
```

Sources: [chainer/function_node.py:40-96](chainer/function_node.py:40-96), [chainer/function_node.py:242-433](chainer/function_node.py:242-433)

## Old-Style Functions vs. FunctionNode

Chainer has two types of differentiable functions:

1. **Old-style differentiable functions**: Using subclasses of `Function`
2. **New-style differentiable functions**: Using subclasses of `FunctionNode`

The main advantages of new-style functions include:
- Support for differentiable backpropagation (higher-order derivatives)
- More efficient backward computation by supporting selective input gradient computation
- Better computational performance and memory usage

The old-style `Function` class is implemented as a wrapper around `FunctionNode` through a `FunctionAdapter` for backward compatibility.

Sources: [chainer/function.py:112-163](chainer/function.py:112-163), [chainer/function_node.py:106-129](chainer/function_node.py:106-129)

## Complete Data Flow in Forward and Backward Passes

The following diagram illustrates the complete data flow during forward and backward computation:

```mermaid
graph LR
    subgraph "Forward Computation"
        I["Input Data"] --> IV["Variable/VariableNode"]
        IV --> F1["FunctionNode.apply()"]
        F1 --> F1F["FunctionNode.forward()"]
        F1F --> OV["Output Variable/VariableNode"]
        OV --> F2["Next FunctionNode"]
        F2 --> F2F["FunctionNode.forward()"]
        F2F --> FO["Final Output"]
    end
    
    subgraph "Backward Computation"
        FO --> BG["Set output.grad"]
        BG --> BF2["FunctionNode.backward()"]
        BF2 --> GI2["Gradients w.r.t Inputs"]
        GI2 --> BF1["Previous FunctionNode.backward()"]
        BF1 --> GI1["Gradients w.r.t Original Inputs"]
    end
```

Sources: [chainer/variable.py:884-914](chainer/variable.py:884-914), [chainer/_backprop_utils.py:93-210](chainer/_backprop_utils.py:93-210), [chainer/function_node.py:457-469](chainer/function_node.py:457-469)

## Backpropagation Implementation

The backward computation starts when `backward()` is called on a `Variable`. The gradient information is propagated backward through the graph:

1. The output variable's gradient is initialized (typically to 1 for loss functions)
2. For each function node in reverse topological order:
   - Gradients from outputs are passed to the function's `backward` method
   - The function computes gradients for its inputs
   - These gradients are accumulated in the corresponding input variables
3. The process continues until all gradients have been computed or until nodes that don't require gradients are reached

This process is implemented through cooperation between the `Variable.backward()` method and `_backprop_utils.backprop_step()`, which handles the actual gradient propagation through each function.

Sources: [chainer/_backprop_utils.py:93-210](chainer/_backprop_utils.py:93-210), [chainer/variable.py:1058-1126](chainer/variable.py:1058-1126)

## Usage Examples

Here are some examples of using `Variable` and `FunctionNode` in practice:

### Basic Forward and Backward Computation

```python
import numpy as np
import chainer
from chainer import Variable

# Create input variable
x = Variable(np.array([[1, 2], [3, 4]], dtype=np.float32))

# Forward computation
y = x * x + 2 * x

# Backward computation
y.grad = np.ones_like(y.array, dtype=np.float32)
y.backward()

# x.grad now contains: 2*x + 2
print(x.grad)  # [[4, 6], [8, 10]]
```

### Creating a Custom Function

```python
import chainer
import chainer.functions as F
from chainer import FunctionNode

class MyFunction(FunctionNode):
    def forward(self, inputs):
        x, = inputs
        y = x * x
        self.retain_inputs((0,))  # Retain x for backward
        return y,
        
    def backward(self, target_input_indexes, grad_outputs):
        gy, = grad_outputs  # Gradient w.r.t. output
        x, = self.get_retained_inputs()
        gx = 2 * x * gy  # Gradient w.r.t. input
        return gx,

def my_func(x):
    return MyFunction().apply((x,))[0]

# Usage
x = Variable(np.array([1, 2, 3], dtype=np.float32))
y = my_func(x)
y.backward()
```

Sources: [tests/chainer_tests/test_variable.py:226-483](tests/chainer_tests/test_variable.py:226-483), [tests/chainer_tests/test_function_node.py:67-105](tests/chainer_tests/test_function_node.py:67-105)

## Relationship to Other Components

The `Variable` and `FunctionNode` classes are the foundation of Chainer's computational graph system, but they are typically used in conjunction with other components:

- **Link and Chain**: Higher-level abstractions for neural network components that manage collections of parameters (which are Variables)
- **Optimizer**: Uses the gradient information in Variables to update network parameters
- **Device Abstraction**: Manages the placement of Variables on different devices (CPU, GPU, ChainerX)

```mermaid
graph TD
    subgraph "Core Computational Graph"
        V["Variable"] <--> FN["FunctionNode"]
        V --- VN["VariableNode"]
        VN --- FN
    end
    
    subgraph "Neural Network Layer"
        L["Link"] --- P["Parameters<br>(Variables)"]
        C["Chain"] --- L
    end
    
    subgraph "Training System"
        OPT["Optimizer"] --- UR["UpdateRule"]
        UR --- P
    end
    
    P --- V
    V -.Backend.-> D["Device<br>(CPU/GPU/ChainerX)"]
```

Sources: [chainer/link.py:49-63](chainer/link.py:49-63), [chainer/optimizer.py:148-190](chainer/optimizer.py:148-190)

## Summary

`Variable` and `FunctionNode` form the core of Chainer's computational graph system, enabling automatic differentiation through the define-by-run approach:

- **Variable**: User-facing wrapper for data arrays with gradient tracking capabilities
- **VariableNode**: Internal representation of variables in the computational graph
- **FunctionNode**: Implements operations on variables and gradient computation

Together, these components allow for building dynamic computational graphs that support both forward computation and efficient backward gradient propagation, making them the foundation for deep learning in Chainer.

---

# Page: Link and Chain

# Link and Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/__init__.py](chainer/__init__.py)
- [chainer/_backprop_utils.py](chainer/_backprop_utils.py)
- [chainer/device_resident.py](chainer/device_resident.py)
- [chainer/function.py](chainer/function.py)
- [chainer/function_node.py](chainer/function_node.py)
- [chainer/link.py](chainer/link.py)
- [chainer/optimizer.py](chainer/optimizer.py)
- [chainer/sequential.py](chainer/sequential.py)
- [chainer/variable.py](chainer/variable.py)
- [tests/chainer_tests/test_backprop_utils.py](tests/chainer_tests/test_backprop_utils.py)
- [tests/chainer_tests/test_function.py](tests/chainer_tests/test_function.py)
- [tests/chainer_tests/test_function_node.py](tests/chainer_tests/test_function_node.py)
- [tests/chainer_tests/test_link.py](tests/chainer_tests/test_link.py)
- [tests/chainer_tests/test_optimizer.py](tests/chainer_tests/test_optimizer.py)
- [tests/chainer_tests/test_sequential.py](tests/chainer_tests/test_sequential.py)
- [tests/chainer_tests/test_variable.py](tests/chainer_tests/test_variable.py)

</details>



This page explains the Link and Chain classes, which are fundamental building blocks for neural network models in the Chainer framework. These classes manage parameters, define network fragments, and support features like serialization. For information about Variables and computation, see [Variable and FunctionNode](#2.1), and for optimizing models built with Links and Chains, see [Optimizers](#2.4).

## Overview of Link and Chain

Links and Chains form the building blocks for neural network models in Chainer. A Link encapsulates parameters (weights and biases) and defines forward computation, while a Chain is a container that can hold multiple Links in a hierarchical structure, allowing for the creation of complex network architectures.

```mermaid
classDiagram
    class DeviceResident {
        +device
        +to_device()
    }
    class Link {
        +_params: set
        +_persistent: set
        +init_scope()
        +add_param()
        +add_persistent()
        +params()
        +namedparams()
        +links()
        +namedlinks()
        +children()
        +copyparams()
        +cleargrads()
    }
    class Chain {
        +_children: list
        +init_scope()
        +add_link()
        +children()
    }
    class ChainList {
        +_children: list
        +init_scope()
        +append()
        +__getitem__()
        +__iter__()
    }
    class Sequential {
        +_layers: list
        +append()
        +__call__()
    }
    
    DeviceResident <|-- Link
    Link <|-- Chain
    Link <|-- ChainList
    ChainList <|-- Sequential
```

Sources: [chainer/link.py:49-665](chainer/link.py:49-665), [chainer/__init__.py:55-58](chainer/__init__.py:55-58), [chainer/sequential.py:7-146](chainer/sequential.py:7-146)

## The Link Class

The Link class serves as the foundation for all neural network components in Chainer. It provides infrastructure for managing parameters, persistent values, and their device residence.

```mermaid
graph TD
    subgraph "Link Structure"
        L["Link"] --> P["Parameters"]
        L --> PV["Persistent Values"]
        L --> D["Device"] 
        P --> PA["Parameter A\n(Variable)"]
        P --> PB["Parameter B\n(Variable)"]
        PV --> PVA["Persistent Value A"]
        PV --> PVB["Persistent Value B"]
    end
```

Sources: [chainer/link.py:49-147](chainer/link.py:49-147)

### Parameters and Persistent Values

A Link manages two types of attributes:

1. **Parameters**: These are trainable values (weights and biases) represented as `Parameter` objects. Parameters are automatically collected and updated during training.

2. **Persistent Values**: These are values that should be saved/loaded during serialization but are not trainable parameters (e.g., running statistics for batch normalization).

```python
class MyLink(chainer.Link):
    def __init__(self):
        super(MyLink, self).__init__()
        with self.init_scope():
            # Parameter registration
            self.W = chainer.Parameter(initializers.Normal(), (10, 5))
            self.b = chainer.Parameter(initializers.Zero(), (5,))
        
        # Persistent value registration
        self.add_persistent('running_mean', numpy.zeros(5))
```

Sources: [chainer/link.py:49-147](chainer/link.py:49-147), [chainer/link.py:310-363](chainer/link.py:310-363)

### Initialization Scope

Link provides an initialization scope mechanism that allows automatic registration of parameters by simple assignment. The `init_scope()` method returns a context manager that enables this feature.

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant L as "Link"
    participant P as "Parameter"
    
    U->>L: "Link.__init__()"
    U->>L: "with self.init_scope():"
    activate L
    L-->>U: "Context manager"
    U->>L: "self.W = Parameter(...)"
    L->>L: "__setattr__('W', param)"
    L->>P: "param.name = 'W'"
    L->>L: "self._params.add('W')"
    deactivate L
```

Sources: [chainer/link.py:226-260](chainer/link.py:226-260), [chainer/link.py:298-303](chainer/link.py:298-303)

### Key Methods

Link provides several important methods:

1. **Parameter Access**:
   - `params()`: Generator of all parameters
   - `namedparams()`: Generator of (path, param) pairs

2. **Device Handling**:
   - `to_device(device)`: Moves parameters to the specified device

3. **Gradient Management**:
   - `cleargrads()`: Clears all gradients of parameters
   - `copyparams()`: Copies parameters from another link

4. **Hierarchy Navigation**:
   - `links()`: Generator of all links under the hierarchy
   - `namedlinks()`: Generator of (path, link) pairs

Sources: [chainer/link.py:461-530](chainer/link.py:461-530), [chainer/link.py:574-612](chainer/link.py:574-612), [chainer/device_resident.py:29-163](chainer/device_resident.py:29-163)

### Example Usage

```python
import chainer
import chainer.functions as F
from chainer import initializers
import numpy as np

class LinearLayer(chainer.Link):
    def __init__(self, n_in, n_out):
        super(LinearLayer, self).__init__()
        with self.init_scope():
            self.W = chainer.Parameter(
                initializers.Normal(), (n_out, n_in))
            self.b = chainer.Parameter(
                initializers.Zero(), (n_out,))

    def forward(self, x):
        return F.linear(x, self.W, self.b)
```

Sources: [chainer/link.py:95-142](chainer/link.py:95-142)

## The Chain Class

Chain is a Link that contains other links as its children. It provides a way to compose multiple links into more complex network architectures.

```mermaid
graph TD
    subgraph "Chain Structure"
        C["Chain"] --> L1["Link 1"]
        C --> L2["Link 2"]
        C --> L3["Link 3"]
        
        L1 --> P1["Parameter 1"]
        L1 --> P2["Parameter 2"]
        
        L2 --> P3["Parameter 3"]
        
        L3 --> P4["Parameter 4"]
        L3 --> P5["Parameter 5"]
        L3 --> P6["Parameter 6"]
    end
```

Sources: [chainer/__init__.py:56](chainer/__init__.py:56), [tests/chainer_tests/test_link.py:119-766](tests/chainer_tests/test_link.py:119-766)

### Child Links

Child links in a Chain can be added in two ways:

1. **During initialization**: By providing them as keyword arguments to the Chain constructor
2. **Using the initialization scope**: By assigning links to attributes within an `init_scope()` context

```python
class MyChain(chainer.Chain):
    def __init__(self):
        super(MyChain, self).__init__()
        with self.init_scope():
            # Child links added via initialization scope
            self.l1 = chainer.links.Linear(None, 100)
            self.l2 = chainer.links.Linear(100, 10)
```

Sources: [chainer/__init__.py:56](chainer/__init__.py:56), [tests/chainer_tests/test_sequential.py:20-147](tests/chainer_tests/test_sequential.py:20-147)

### Parameter Access

Chain inherits Link's methods for accessing parameters, but it also provides access to the parameters of all its child links. When you call `params()` on a Chain, it returns a generator that iterates over the parameters of the Chain itself and all its child links.

```mermaid
graph LR
    subgraph "Parameter Access"
        P["params()"] --> P1["self parameters"]
        P --> C["child links"]
        C --> P2["child 1 parameters"]
        C --> P3["child 2 parameters"] 
        C --> P4["child 3 parameters"]
    end
```

Sources: [chainer/__init__.py:56](chainer/__init__.py:56), [chainer/link.py:461-498](chainer/link.py:461-498)

### Example Usage

```python
import chainer
import chainer.functions as F
import chainer.links as L

class MLP(chainer.Chain):
    def __init__(self, n_layers, n_units, n_out):
        super(MLP, self).__init__()
        with self.init_scope():
            self.l1 = L.Linear(None, n_units)  # Input layer
            # Hidden layers
            for i in range(1, n_layers):
                setattr(self, 'l{}'.format(i+1), L.Linear(n_units, n_units))
            # Output layer
            setattr(self, 'l{}'.format(n_layers+1), L.Linear(n_units, n_out))
        
        self.n_layers = n_layers
    
    def forward(self, x):
        h = F.relu(self.l1(x))
        for i in range(1, self.n_layers):
            h = F.relu(getattr(self, 'l{}'.format(i+1))(h))
        return getattr(self, 'l{}'.format(self.n_layers+1))(h)
```

Sources: [chainer/__init__.py:56](chainer/__init__.py:56), [tests/chainer_tests/test_sequential.py:20-147](tests/chainer_tests/test_sequential.py:20-147)

## The ChainList Class

ChainList is a variant of Chain that stores child links in an ordered list rather than as named attributes. It provides a list-like interface for managing a sequence of links.

```mermaid
graph TD
    subgraph "ChainList Structure"
        CL["ChainList"] --> L1["Link[0]"]
        CL --> L2["Link[1]"]
        CL --> L3["Link[2]"]
        CL --> L4["..."]
        CL --> L5["Link[n]"]
    end
```

Sources: [chainer/__init__.py:57](chainer/__init__.py:57), [tests/chainer_tests/test_sequential.py:20-147](tests/chainer_tests/test_sequential.py:20-147)

### ChainList vs Chain

| Feature | Chain | ChainList |
|---------|-------|-----------|
| Child storage | Named attributes | Ordered list |
| Child access | By attribute name (`chain.layer1`) | By index (`chain_list[0]`) |
| Add children | During init or in init_scope | Using `append()` method |
| Order | No inherent order | Maintains order of addition |
| Use case | Complex networks with named components | Sequential models or when order matters |

Sources: [chainer/__init__.py:56-57](chainer/__init__.py:56-57), [tests/chainer_tests/test_sequential.py:20-147](tests/chainer_tests/test_sequential.py:20-147)

### Example Usage

```python
import chainer
import chainer.functions as F
import chainer.links as L

class SimpleMLP(chainer.ChainList):
    def __init__(self, n_in, n_hidden, n_out):
        super(SimpleMLP, self).__init__(
            L.Linear(n_in, n_hidden),
            L.Linear(n_hidden, n_hidden),
            L.Linear(n_hidden, n_out)
        )
    
    def forward(self, x):
        h = F.relu(self[0](x))
        h = F.relu(self[1](h))
        return self[2](h)
```

Sources: [chainer/__init__.py:57](chainer/__init__.py:57), [tests/chainer_tests/test_sequential.py:20-147](tests/chainer_tests/test_sequential.py:20-147)

## Sequential

Sequential is a specialized ChainList for creating models with a linear flow of computation. It enables easy construction of networks where each component feeds its output to the next component.

```mermaid
sequenceDiagram
    participant I as "Input"
    participant L1 as "Layer 1"
    participant L2 as "Layer 2"
    participant L3 as "Layer 3"
    participant O as "Output"
    
    I->>L1: x
    L1->>L2: h1 = layer1(x)
    L2->>L3: h2 = layer2(h1)
    L3->>O: y = layer3(h2)
```

Sources: [chainer/sequential.py:7-146](chainer/sequential.py:7-146)

### Key Features

- Can contain any callable objects, not just Link instances
- Automatically calls each component in sequence during the forward pass
- Supports built-in list operations (concatenation, slicing)
- Can be repeated using the `repeat()` method

```python
import chainer
import chainer.functions as F
import chainer.links as L

# Model definition without writing a forward function
model = chainer.Sequential(
    L.Linear(784, 100),
    F.relu,
    L.Linear(100, 100),
    F.relu,
    L.Linear(100, 10)
)

# Compute the forward pass
y = model(x)
```

Sources: [chainer/sequential.py:7-146](chainer/sequential.py:7-146), [tests/chainer_tests/test_sequential.py:20-147](tests/chainer_tests/test_sequential.py:20-147)

## Common Network Building Patterns

### CNN Architecture

```mermaid
graph TD
    subgraph "CNN with Chains"
        I["Input"] --> C1["Convolution"]
        C1 --> BN1["BatchNorm"]
        BN1 --> R1["ReLU"]
        R1 --> MP1["MaxPooling"]
        MP1 --> C2["Convolution"]
        C2 --> BN2["BatchNorm"]
        BN2 --> R2["ReLU"]
        R2 --> MP2["MaxPooling"]
        MP2 --> F["Flatten"]
        F --> L1["Linear"]
        L1 --> R3["ReLU"]
        R3 --> L2["Linear"]
        L2 --> O["Output"]
    end
```

```python
class CNN(chainer.Chain):
    def __init__(self):
        super(CNN, self).__init__()
        with self.init_scope():
            self.conv1 = L.Convolution2D(1, 32, 3)
            self.bn1 = L.BatchNormalization(32)
            self.conv2 = L.Convolution2D(32, 64, 3)
            self.bn2 = L.BatchNormalization(64)
            self.fc1 = L.Linear(None, 100)
            self.fc2 = L.Linear(100, 10)
            
    def forward(self, x):
        h = F.max_pooling_2d(F.relu(self.bn1(self.conv1(x))), 2)
        h = F.max_pooling_2d(F.relu(self.bn2(self.conv2(h))), 2)
        h = F.relu(self.fc1(h))
        return self.fc2(h)
```

Sources: [chainer/__init__.py:56-57](chainer/__init__.py:56-57)

### Using Both Chain and ChainList

For complex architectures, you can combine Chain and ChainList to organize your model in a hierarchical manner.

```python
class Block(chainer.Chain):
    def __init__(self, in_channels, out_channels):
        super(Block, self).__init__()
        with self.init_scope():
            self.conv = L.Convolution2D(in_channels, out_channels, 3, 1, 1)
            self.bn = L.BatchNormalization(out_channels)
            
    def forward(self, x):
        return F.relu(self.bn(self.conv(x)))

class Network(chainer.Chain):
    def __init__(self):
        super(Network, self).__init__()
        with self.init_scope():
            self.feature_extractor = chainer.ChainList(
                Block(3, 64),
                Block(64, 128),
                Block(128, 256)
            )
            self.classifier = chainer.Chain(
                fc1=L.Linear(None, 100),
                fc2=L.Linear(100, 10)
            )
            
    def forward(self, x):
        for block in self.feature_extractor:
            x = block(x)
        x = F.average_pooling_2d(x, x.shape[2:])
        x = x.reshape(x.shape[0], -1)  # Flatten
        x = F.relu(self.classifier.fc1(x))
        return self.classifier.fc2(x)
```

Sources: [chainer/__init__.py:56-57](chainer/__init__.py:56-57), [tests/chainer_tests/test_sequential.py:20-147](tests/chainer_tests/test_sequential.py:20-147)

## Forward and Backward Flow

When a Link or Chain is called with input data, it computes the forward pass and builds the computational graph for backpropagation.

```mermaid
sequenceDiagram
    participant I as "Input"
    participant L as "Link/Chain"
    participant F as "Function Nodes"
    participant O as "Output Variables"
    participant B as "Backward Computation"
    
    I->>L: "x (Variable)"
    L->>F: "Apply Functions"
    F->>F: "Build Computational Graph"
    F->>O: "y (Variable)"
    O-->>B: "y.backward()"
    B-->>F: "Compute Gradients"
    F-->>L: "Update Gradients of Parameters"
```

Sources: [chainer/function_node.py:40-571](chainer/function_node.py:40-571), [chainer/_backprop_utils.py:93-210](chainer/_backprop_utils.py:93-210)

## Parameter Updates and Optimization

Links and Chains work with Optimizers to update their parameters during training.

```mermaid
graph TD
    subgraph "Training Flow"
        NN["Neural Network\n(Chain/Link)"] -- "forward" --> L["Loss"]
        L -- "backward" --> G["Gradients"]
        G -- "update" --> P["Parameters"]
        O["Optimizer"] -- "manages" --> P
    end
```

```python
model = MyChain()
optimizer = chainer.optimizers.SGD()
optimizer.setup(model)

# Training loop
for epoch in range(epochs):
    for x, t in train_data:
        model.cleargrads()  # Clear gradients of all parameters
        y = model(x)  # Forward pass
        loss = F.softmax_cross_entropy(y, t)
        loss.backward()  # Backward pass
        optimizer.update()  # Update parameters
```

Sources: [chainer/optimizer.py:148-504](chainer/optimizer.py:148-504), [chainer/_backprop_utils.py:93-210](chainer/_backprop_utils.py:93-210), [chainer/function_node.py:242-419](chainer/function_node.py:242-419)

## Conclusion

Link and Chain are the fundamental building blocks for creating neural network models in Chainer. Link serves as the base class for all network components, providing parameter management and core functionality. Chain and ChainList extend Link to enable the construction of hierarchical and sequential models, respectively. Together, they provide a flexible and intuitive way to define and train neural networks.

Sources: [chainer/link.py:49-665](chainer/link.py:49-665), [chainer/__init__.py:55-58](chainer/__init__.py:55-58), [chainer/sequential.py:7-146](chainer/sequential.py:7-146)

---

# Page: Computational Graph

# Computational Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/computational_graph.py](chainer/computational_graph.py)
- [chainer/serializer.py](chainer/serializer.py)
- [chainer/serializers/__init__.py](chainer/serializers/__init__.py)
- [chainer/serializers/hdf5.py](chainer/serializers/hdf5.py)
- [chainer/serializers/npz.py](chainer/serializers/npz.py)
- [chainer/training/extensions/parameter_statistics.py](chainer/training/extensions/parameter_statistics.py)
- [docs/image/googlenet.png](docs/image/googlenet.png)
- [docs/source/reference/graph.rst](docs/source/reference/graph.rst)
- [docs/source/reference/serializers.rst](docs/source/reference/serializers.rst)
- [tests/chainer_tests/serializers_tests/test_hdf5.py](tests/chainer_tests/serializers_tests/test_hdf5.py)
- [tests/chainer_tests/serializers_tests/test_npz.py](tests/chainer_tests/serializers_tests/test_npz.py)
- [tests/chainer_tests/test_computational_graph.py](tests/chainer_tests/test_computational_graph.py)
- [tests/chainer_tests/training_tests/extensions_tests/test_parameter_statistics.py](tests/chainer_tests/training_tests/extensions_tests/test_parameter_statistics.py)

</details>



The Computational Graph system in Chainer provides visualization and analysis of the network structure that represents the flow of data and operations in a model. This document explains how computational graphs are built, visualized, and customized in Chainer's define-by-run framework. For information about the building blocks that make up the computational graph (Variable and FunctionNode), see [Variable and FunctionNode](#2.1).

## Core Concepts

A computational graph in Chainer is a directed acyclic graph (DAG) where:

- Nodes represent either variables (data) or functions (operations)
- Edges represent the flow of data between variables and functions

The graph is dynamically built during forward computation, following Chainer's define-by-run paradigm.

```mermaid
flowchart TD
    subgraph "Computational Graph Structure"
        V1["Variable: x"] -->|"input"| F1["FunctionNode: Add"]
        V2["Variable: y"] -->|"input"| F1
        F1 -->|"output"| V3["Variable: z"]
        V3 -->|"input"| F2["FunctionNode: Mul"]
        F2 -->|"output"| V4["Variable: result"]
    end
```

Sources: [chainer/computational_graph.py:56-99]()

## Core Components

### DotNode

The `DotNode` class represents a node in the computational graph for visualization purposes. It wraps either a `VariableNode` or a `FunctionNode` and adds dot language attributes.

```mermaid
classDiagram
    class DotNode {
        +node: VariableNode or FunctionNode
        +id_: int
        +attribute: dict
        +label(): string
    }
    DotNode -- VariableNode: wraps
    DotNode -- FunctionNode: wraps
```

Sources: [chainer/computational_graph.py:12-53]()

### ComputationalGraph

The `ComputationalGraph` class holds the entire graph structure consisting of nodes and edges.

```mermaid
classDiagram
    class ComputationalGraph {
        +nodes: list
        +edges: list
        +variable_style: dict
        +function_style: dict
        +rankdir: string
        +remove_variable: bool
        +show_name: bool
        +_to_dot(): string
        +dump(format): string
    }
```

Sources: [chainer/computational_graph.py:56-190]()

## Building Computational Graphs

The primary function for creating computational graphs is `build_computational_graph()`:

```python
build_computational_graph(outputs, remove_split=True, variable_style='default',
                         function_style='default', rankdir='TB', 
                         remove_variable=False, show_name=True)
```

This function takes output variables or functions, and traces backward through the computations to build a graph of all operations that led to these outputs.

### Algorithm

The graph building algorithm works as follows:

1. Initialize empty sets for nodes and edges
2. Add output nodes to a priority queue (organized by node rank)
3. Process nodes from the queue:
   - If the node is a variable, add its creator function to the queue
   - If the node is a function, add its input variables to the queue
4. Add edges between the processed nodes
5. Continue until all reachable nodes are processed
6. Return a `ComputationalGraph` object with collected nodes and edges

```mermaid
flowchart TD
    A["Start with output variables"] --> B["Initialize empty node and edge sets"]
    B --> C["Add outputs to priority queue"]
    C --> D["While queue not empty"]
    D --> E["Pop node with highest rank"]
    E --> F{"Is node a VariableNode?"}
    F -- Yes --> G["Add creator node to queue"]
    F -- No --> H["Add inputs to queue"]
    G --> I["Add edge (creator, variable)"]
    H --> J["Add edges (inputs, function)"]
    I --> D
    J --> D
    D -- "Queue empty" --> K["Create ComputationalGraph object"]
```

Sources: [chainer/computational_graph.py:217-340]()

## Visualization

The computational graph can be visualized by converting it to DOT language format, which can then be rendered using tools like Graphviz.

### Default Styling

By default, Chainer applies different styles to variable and function nodes:

- Variable nodes: Octagons with light gray fill
- Function nodes: Record shape with blue fill

```python
# Default styles (internal variables in the module)
_var_style = {'shape': 'octagon', 'fillcolor': '#E0E0E0', 'style': 'filled'}
_func_style = {'shape': 'record', 'fillcolor': '#6495ED', 'style': 'filled'}
```

Sources: [chainer/computational_graph.py:7-9]()

### Visualization Process

```mermaid
flowchart LR
    A["ComputationalGraph"] --> B["dump('dot')"]
    B --> C["_to_dot()"]
    C --> D["Generate DOT language string"]
    D --> E["Save to file or render with external tool"]
```

Sources: [chainer/computational_graph.py:126-190](), [docs/source/reference/graph.rst:10-17]()

## Customization Options

The appearance of the computational graph can be customized with several parameters:

### Node Styling

You can customize the appearance of variable and function nodes by providing dictionaries with style attributes:

```python
variable_style = {'shape': 'oval', 'fillcolor': '#E0E0E0', 'style': 'filled'}
function_style = {'shape': 'box', 'fillcolor': '#6495ED', 'style': 'filled'}
```

Sources: [chainer/computational_graph.py:68-73](), [chainer/computational_graph.py:106-114]()

### Graph Direction

The `rankdir` parameter controls the direction of the graph layout:

- `TB`: Top to bottom (default)
- `BT`: Bottom to top
- `LR`: Left to right
- `RL`: Right to left

Sources: [chainer/computational_graph.py:74-76](), [chainer/computational_graph.py:120-122]()

### Variable Removal

Setting `remove_variable=True` simplifies the graph by showing only function nodes, which is useful for complex models.

```mermaid
flowchart TD
    subgraph "With Variables (default)"
        V1["Variable: x"] --> F1["Function: Add"]
        V2["Variable: y"] --> F1
        F1 --> V3["Variable: z"]
    end
    
    subgraph "Without Variables (remove_variable=True)"
        F2["Function: Add"] --> |"directly connected"| F3["Function: Next"]
    end
```

Sources: [chainer/computational_graph.py:77-81](), [chainer/computational_graph.py:136-137]()

### Show Names

The `show_name` parameter (default: True) controls whether variable names are displayed in the graph, which helps identify specific components.

Sources: [chainer/computational_graph.py:80-81](), [chainer/computational_graph.py:124]()

## Example Usage

### Basic Usage

```python
import chainer
import numpy as np
import chainer.computational_graph as c

# Create some variables and perform operations
x = chainer.Variable(np.zeros((1, 2)), name='x')
y = x + 1
z = y * 2

# Build the computational graph from output z
g = c.build_computational_graph((z,))

# Save the graph to a file in DOT format
with open('graph.dot', 'w') as f:
    f.write(g.dump())
```

### Complex Example

Here's an example of a more complex computation:

```mermaid
flowchart TD
    subgraph "Example: y = 0.3 * (x1 + x2) + x3"
        X1["Variable: x1"] --> Add
        X2["Variable: x2"] --> Add
        Add --> AddOut["Variable: x1+x2"]
        AddOut --> Mul["MulConstant(0.3)"]
        Mul --> MulOut["Variable: 0.3*(x1+x2)"]
        X3["Variable: x3"] --> FinalAdd
        MulOut --> FinalAdd
        FinalAdd --> Y["Variable: y"]
    end
```

This represents the computation in [tests/chainer_tests/test_computational_graph.py:190-198]().

### Multiple Outputs

You can include multiple output variables to see a more comprehensive graph:

```python
# Build graph from multiple outputs
g = c.build_computational_graph((y, z))
```

This creates a graph that includes all computations leading to both `y` and `z`.

Sources: [tests/chainer_tests/test_computational_graph.py:59-71]()

## Practical Applications

Computational graphs are particularly useful for:

1. **Debugging Complex Models**: Visualizing the exact structure of your model
2. **Understanding Data Flow**: Seeing how variables are transformed through operations
3. **Verification**: Confirming that the model architecture is as expected
4. **Documentation**: Creating visual representations of your network architecture

### Real-world Example

The following is similar to the visualization of the inception(3a) module in GoogLeNet:

```mermaid
flowchart TD
    Input["Input"] --> Conv1x1a["Conv 1x1"]
    Input --> Conv1x1b["Conv 1x1"]
    Input --> MaxPool["Max Pool"]
    Input --> Conv1x1c["Conv 1x1"]
    
    Conv1x1b --> Conv3x3["Conv 3x3"]
    MaxPool --> Conv1x1d["Conv 1x1"]
    Conv1x1c --> Conv5x5["Conv 5x5"]
    
    Conv1x1a --> Concat["Concatenation"]
    Conv3x3 --> Concat
    Conv5x5 --> Concat
    Conv1x1d --> Concat
    
    Concat --> Output["Output"]
```

Sources: [docs/source/reference/graph.rst:21-26]()

## Integration with Serialization

While not directly related to graph visualization, it's worth noting that the structure captured by computational graphs can be saved and loaded using Chainer's serialization system. This includes:

- NPZ format serializers
- HDF5 format serializers

For more information about serialization, see the relevant serializer classes:

- `DictionarySerializer` and `NpzDeserializer` for NPZ format
- `HDF5Serializer` and `HDF5Deserializer` for HDF5 format

Sources: [chainer/serializers/npz.py:24-67](), [chainer/serializers/hdf5.py:30-65]()

## Limitations

- The computational graph only represents operations that have been executed, consistent with Chainer's define-by-run philosophy
- For very large models, the visual representation can become unwieldy (consider using `remove_variable=True` to simplify)
- The graph represents the forward computation; backward computation for gradients is inferred but not explicitly shown

Sources: [chainer/computational_graph.py:60-62]()

---

# Page: Optimizers

# Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/__init__.py](chainer/__init__.py)
- [chainer/_backprop_utils.py](chainer/_backprop_utils.py)
- [chainer/device_resident.py](chainer/device_resident.py)
- [chainer/function.py](chainer/function.py)
- [chainer/function_node.py](chainer/function_node.py)
- [chainer/link.py](chainer/link.py)
- [chainer/optimizer.py](chainer/optimizer.py)
- [chainer/sequential.py](chainer/sequential.py)
- [chainer/variable.py](chainer/variable.py)
- [tests/chainer_tests/test_backprop_utils.py](tests/chainer_tests/test_backprop_utils.py)
- [tests/chainer_tests/test_function.py](tests/chainer_tests/test_function.py)
- [tests/chainer_tests/test_function_node.py](tests/chainer_tests/test_function_node.py)
- [tests/chainer_tests/test_link.py](tests/chainer_tests/test_link.py)
- [tests/chainer_tests/test_optimizer.py](tests/chainer_tests/test_optimizer.py)
- [tests/chainer_tests/test_sequential.py](tests/chainer_tests/test_sequential.py)
- [tests/chainer_tests/test_variable.py](tests/chainer_tests/test_variable.py)

</details>



This page documents Chainer's optimization system, which provides various algorithms for updating model parameters during training. Optimizers are responsible for taking gradients computed during backpropagation and using them to update model parameters according to specific update rules. Chainer provides a flexible optimization framework that allows for customization and extension.

## Core Optimizer Components

The optimization system in Chainer consists of several key components that work together:

```mermaid
classDiagram
    class Hyperparameter {
        +parent
        +get_dict()
        +__getattr__()
    }
    
    class _Hookable {
        +add_hook()
        +remove_hook()
        +call_hooks()
    }
    
    class UpdateRule {
        -state
        +hyperparam
        +update()
        +update_core_cpu()
        +update_core_gpu()
        +update_core_chainerx()
        +init_state()
        +serialize()
    }
    
    class Optimizer {
        +target
        +setup(link)
        +update()
        +serialize()
        +create_update_rule()
    }
    
    class GradientMethod {
        +hyperparam
        +update()
        +update_one()
        +create_update_rule()
    }
    
    _Hookable <|-- UpdateRule
    _Hookable <|-- Optimizer
    Optimizer <|-- GradientMethod
    UpdateRule --> Hyperparameter : has
    GradientMethod --> Hyperparameter : has
```

Sources:
- [chainer/optimizer.py:18-89](chainer/optimizer.py:18-89)
- [chainer/optimizer.py:148-484](chainer/optimizer.py:148-484)
- [chainer/optimizer.py:92-147](chainer/optimizer.py:92-147)

### Hyperparameter Class

The `Hyperparameter` class provides a flexible way to manage optimizer hyperparameters. It supports hierarchical organization, where a hyperparameter object can inherit values from a parent object.

Key features:
- Hyperparameters can be set as attributes
- Missing attributes are looked up in the parent object
- Used by both optimizers and update rules to share configuration

```python
# Example of hyperparameter inheritance
parent = Hyperparameter()
parent.learning_rate = 0.01
child = Hyperparameter(parent)
child.momentum = 0.9
# child.learning_rate == 0.01 (inherited from parent)
```

Sources:
- [chainer/optimizer.py:92-147](chainer/optimizer.py:92-147)
- [tests/chainer_tests/test_optimizer.py:37-73](tests/chainer_tests/test_optimizer.py:37-73)

### UpdateRule Class

The `UpdateRule` class defines how parameters are updated during optimization. Each parameter in a model can have its own update rule.

Key features:
- Maintains state for the parameter (e.g., momentum values)
- Implements the update logic for a parameter
- Provides hooks for pre/post-update customization
- Handles device-specific implementations (CPU/GPU/ChainerX)

```python
# Simplified example of UpdateRule usage
param = chainer.Parameter(...)
rule = optimizer.create_update_rule()
param.update_rule = rule
rule.update(param)  # Updates parameter values using gradients
```

Sources:
- [chainer/optimizer.py:148-484](chainer/optimizer.py:148-484)
- [tests/chainer_tests/test_optimizer.py:95-117](tests/chainer_tests/test_optimizer.py:95-117)

### Optimizer Class

The `Optimizer` class is the base class for all optimizers in Chainer. It provides the interface for setting up optimization targets and updating parameters.

Key features:
- Manages target parameters to be optimized
- Sets up update rules for parameters
- Provides hooks for customizing optimization process
- Handles serialization/deserialization for checkpointing

Sources:
- [chainer/optimizer.py:488-800](chainer/optimizer.py:488-800)
- [tests/chainer_tests/test_optimizer.py:120-345](tests/chainer_tests/test_optimizer.py:120-345)

### GradientMethod Class

The `GradientMethod` class extends `Optimizer` to implement gradient-based optimization methods. It serves as the base class for most standard optimizers.

Key features:
- Implements the update logic using gradients
- Creates update rules for parameters
- Manages hyperparameters for the optimizer

Sources:
- [chainer/optimizer.py:803-915](chainer/optimizer.py:803-915)
- [tests/chainer_tests/test_optimizer.py:690-795](tests/chainer_tests/test_optimizer.py:690-795)

## Optimization Process

The optimization process in Chainer consists of several key steps:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Model (Link)"
    participant Optimizer
    participant UpdateRule
    participant Parameter

    User->>Model: Forward pass for prediction
    User->>Model: Backward pass (compute gradients)
    Note over Model: Gradients accumulated in Parameters
    User->>Optimizer: update()
    Optimizer->>Model: Get parameters
    loop For each parameter
        Optimizer->>UpdateRule: update(param)
        UpdateRule->>UpdateRule: Call pre-hooks
        UpdateRule->>Parameter: Update parameter values
        UpdateRule->>UpdateRule: Call post-hooks
    end
```

Sources:
- [chainer/optimizer.py:236-305](chainer/optimizer.py:236-305)
- [chainer/optimizer.py:803-835](chainer/optimizer.py:803-835)

### Setup Phase

Before optimization can begin, the optimizer must be set up with a model:

```python
model = MyNetwork()
optimizer = optimizers.SGD()
optimizer.setup(model)
```

During setup:
1. The optimizer registers all parameters of the model
2. It creates update rules for each parameter
3. It assigns these update rules to the parameters

Sources:
- [chainer/optimizer.py:488-570](chainer/optimizer.py:488-570)
- [tests/chainer_tests/test_optimizer.py:350-395](tests/chainer_tests/test_optimizer.py:350-395)

### Update Phase

During training, the update process involves:

1. Compute forward pass through the model
2. Compute backward pass to obtain gradients
3. Call `optimizer.update()` to update parameters using these gradients

When `update()` is called:
1. The optimizer iterates through all target parameters
2. For each parameter, it calls the parameter's update rule
3. The update rule applies the optimization algorithm to update the parameter value

Sources:
- [chainer/optimizer.py:803-835](chainer/optimizer.py:803-835)
- [chainer/optimizer.py:236-305](chainer/optimizer.py:236-305)

## Integration with Chainer Components

The optimizer system integrates with other components of Chainer:

```mermaid
graph TD
    subgraph "Training Loop"
        A["Forward Pass"]
        B["Backward Pass"]
        C["Optimizer Update"]
        A --> B --> C
    end
    
    subgraph "Optimizer Components"
        D["Optimizer"]
        E["UpdateRule"]
        F["Hyperparameter"]
        D --> E
        E --> F
    end
    
    subgraph "Model Components"
        G["Link"]
        H["Parameter"]
        I["Variable"]
        J["Function Node"]
        G --> H
        H --> I
        I --> J
    end
    
    B --> I
    C --> D
    D --> H
    E --> H
```

The optimizer interacts with:

1. **Link** and **Chain** - Model components containing parameters to be optimized
2. **Parameter** - Contains the parameter values and gradients
3. **Variable** - Wraps parameter data and gradients
4. **FunctionNode** - Computes gradients during backpropagation

Sources:
- [chainer/variable.py:489-1010](chainer/variable.py:489-1010)
- [chainer/link.py:49-147](chainer/link.py:49-147)
- [chainer/function_node.py:40-142](chainer/function_node.py:40-142)

## Using Optimizers

### Setting Up an Optimizer

To use an optimizer, you first need to create a model and then set up the optimizer with it:

```python
import chainer
import chainer.links as L
import chainer.functions as F
from chainer import optimizers

# Define a model
class MLP(chainer.Chain):
    def __init__(self):
        super(MLP, self).__init__()
        with self.init_scope():
            self.l1 = L.Linear(None, 100)
            self.l2 = L.Linear(100, 10)
    
    def forward(self, x):
        h = F.relu(self.l1(x))
        return self.l2(h)

# Create a model instance
model = MLP()

# Create an optimizer and set it up with the model
optimizer = optimizers.SGD(lr=0.01)
optimizer.setup(model)
```

Sources:
- [chainer/link.py:141-260](chainer/link.py:141-260)
- [chainer/optimizer.py:488-570](chainer/optimizer.py:488-570)

### Training Loop

A typical training loop in Chainer using an optimizer:

```python
for epoch in range(num_epochs):
    for x, t in data_loader:
        # Clear gradients
        model.cleargrads()
        
        # Forward pass
        y = model(x)
        
        # Compute loss
        loss = F.softmax_cross_entropy(y, t)
        
        # Backward pass (compute gradients)
        loss.backward()
        
        # Update parameters
        optimizer.update()
```

Sources:
- [chainer/link.py:574-582](chainer/link.py:574-582)
- [chainer/optimizer.py:803-835](chainer/optimizer.py:803-835)

## Advanced Features

### Update Rule Hooks

Both `Optimizer` and `UpdateRule` classes inherit from `_Hookable`, which provides hook functionality. Hooks can be added to execute custom code before or after parameter updates:

```python
# Define a hook function
def weight_decay(rule, param):
    param.grad += 0.0005 * param.data

# Add the hook to an optimizer
optimizer.add_hook(weight_decay, 'weight_decay')
```

Sources:
- [chainer/optimizer.py:18-89](chainer/optimizer.py:18-89)
- [chainer/optimizer.py:205-234](chainer/optimizer.py:205-234)
- [tests/chainer_tests/test_optimizer.py:174-195](tests/chainer_tests/test_optimizer.py:174-195)

### Serialization

Optimizers and their states can be serialized to save and restore training progress:

```python
# Save optimizer state
serializers.save_npz('my_optimizer.npz', optimizer)

# Load optimizer state
serializers.load_npz('my_optimizer.npz', optimizer)
```

The serialization process saves:
- Hyperparameter values
- Update rule states (e.g., momentum values)
- Iteration counters

Sources:
- [chainer/optimizer.py:433-471](chainer/optimizer.py:433-471)
- [chainer/optimizer.py:644-723](chainer/optimizer.py:644-723)
- [tests/chainer_tests/test_optimizer.py:400-535](tests/chainer_tests/test_optimizer.py:400-535)

### Device Migration

Optimizers can move parameters between different devices (CPU/GPU):

```python
# Move model and optimizer to GPU
model.to_gpu()
optimizer.setup(model)  # Re-setup is necessary after device transfer
```

Sources:
- [chainer/device_resident.py:72-142](chainer/device_resident.py:72-142)
- [chainer/optimizer.py:644-723](chainer/optimizer.py:644-723)
- [tests/chainer_tests/test_link.py:295-342](tests/chainer_tests/test_link.py:295-342)

## Implementing Custom Optimizers

Custom optimizers can be created by subclassing `GradientMethod` and implementing a custom `UpdateRule`:

```python
class MyUpdateRule(optimizer.UpdateRule):
    def __init__(self, parent_hyperparam=None):
        super(MyUpdateRule, self).__init__(parent_hyperparam)
        # Initialize state if needed
        
    def update_core_cpu(self, param):
        # Custom update logic for CPU
        # Access param.data and param.grad
        pass
        
    def update_core_gpu(self, param):
        # Custom update logic for GPU
        pass

class MyOptimizer(optimizer.GradientMethod):
    def __init__(self, lr=0.01):
        super(MyOptimizer, self).__init__()
        self.hyperparam.lr = lr
        
    def create_update_rule(self):
        return MyUpdateRule(self.hyperparam)
```

Sources:
- [chainer/optimizer.py:148-484](chainer/optimizer.py:148-484)
- [chainer/optimizer.py:803-915](chainer/optimizer.py:803-915)
- [tests/chainer_tests/test_optimizer.py:95-117](tests/chainer_tests/test_optimizer.py:95-117)

## Relationship with Other Components

The optimizer system interacts with several other components in the Chainer framework:

```mermaid
graph TD
    subgraph "Core Components"
        A["Variable"] --> B["FunctionNode"]
        B --> A
        A --> C["Link"]
        C --> D["Chain"]
        D --> E["Optimizer"]
    end
    
    subgraph "Optimizer System"
        E --> F["GradientMethod"]
        F --> G["UpdateRule"]
        G --> H["Parameter Updates"]
    end
    
    subgraph "Optimization Process"
        I["Forward Pass"] --> J["Backward Pass (Compute Gradients)"]
        J --> K["Apply Update Rules"]
        K --> L["Updated Parameters"]
    end
    
    J --> A
    K --> G
    L --> A
```

Sources:
- [chainer/__init__.py:38-75](chainer/__init__.py:38-75)
- [chainer/variable.py:489-1010](chainer/variable.py:489-1010)
- [chainer/function_node.py:40-142](chainer/function_node.py:40-142)
- [chainer/link.py:49-147](chainer/link.py:49-147)

## Conclusion

Chainer's optimizer system provides a flexible framework for implementing various optimization algorithms. Through the use of the `Optimizer`, `GradientMethod`, and `UpdateRule` classes, Chainer offers a modular approach to parameter updates that can be customized and extended as needed. The system integrates seamlessly with the rest of the framework, allowing for efficient training of neural network models.

The design also allows for advanced features like hooks for customizing the update process, serialization for saving and loading optimizer states, and device migration for training on different hardware.

---

# Page: Gradient Checking

# Gradient Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/functions/array/rollaxis.py](chainer/functions/array/rollaxis.py)
- [chainer/gradient_check.py](chainer/gradient_check.py)
- [chainer/testing/backend.py](chainer/testing/backend.py)
- [chainer/utils/type_check.py](chainer/utils/type_check.py)
- [tests/chainer_tests/functions_tests/array_tests/test_im2col.py](tests/chainer_tests/functions_tests/array_tests/test_im2col.py)
- [tests/chainer_tests/functions_tests/array_tests/test_rollaxis.py](tests/chainer_tests/functions_tests/array_tests/test_rollaxis.py)
- [tests/chainer_tests/test_gradient_check.py](tests/chainer_tests/test_gradient_check.py)
- [tests/chainer_tests/utils_tests/test_type_check.py](tests/chainer_tests/utils_tests/test_type_check.py)

</details>



Gradient checking is a crucial technique used in Chainer to verify the correctness of gradient computations in neural networks. It compares gradients computed through backpropagation with numerically approximated gradients computed through finite differences. This page explains the gradient checking system in Chainer, how it works, and how to use it.

For general information about optimizers that use gradients, see [Optimizers](#2.4).

## Overview

Gradient checking is essential for validating the correctness of backpropagation implementations. Chainer provides a robust system for checking gradients with two primary components:

1. **Numerical gradient computation** - Approximates gradients using finite differences
2. **Gradient comparison** - Compares numerically computed gradients with backpropagation gradients

The main gradient checking functions are:
- `numerical_grad()`: Computes gradients numerically via finite differences
- `check_backward()`: Verifies the correctness of backward computation
- `check_double_backward()`: Verifies the correctness of double backward computation (second-order derivatives)

Sources: [chainer/gradient_check.py:75-789](), [chainer/gradient_check.py:792-941]()

## Gradient Checking Process

The following diagram illustrates the overall gradient checking process:

```mermaid
flowchart TD
    subgraph "Gradient Checking Process"
        A["Define function(x)"] --> B["Forward Computation\nOutputs y = f(x)"]
        B --> C["Backpropagation\nCompute analytical gradients"]
        B --> D["Numerical Gradient Computation\nvia finite differences"]
        C --> E["Compare Gradients\nBackprop vs Numerical"]
        D --> E
        E --> F{"Gradient Error\nWithin Tolerance?"}
        F -->|"Yes"| G["Gradient Computation Correct"]
        F -->|"No"| H["Gradient Computation Error"]
    end
```

Sources: [chainer/gradient_check.py:792-941](), [tests/chainer_tests/test_gradient_check.py:35-91]()

## Numerical Gradient Computation

Numerical gradient computation is performed by the `numerical_grad()` function, which approximates gradients using finite differences.

### How Numerical Gradients Work

```mermaid
flowchart TD
    subgraph "Numerical Gradient via Finite Differences"
        A["Input x"] --> B["Evaluate f(x+ε)"]
        A --> C["Evaluate f(x-ε)"]
        B --> D["Compute gradient\ng = (f(x+ε) - f(x-ε))/(2ε)"]
        C --> D
        D --> E["Return numerical gradient"]
    end
```

For more accurate numerical gradients, Chainer can use a higher-order formula:

```mermaid
flowchart TD
    subgraph "Higher-Order Numerical Gradient"
        A["Input x"] --> B["Evaluate f(x+ε)"]
        A --> C["Evaluate f(x+ε/2)"]
        A --> D["Evaluate f(x)"]
        A --> E["Evaluate f(x-ε/2)"]
        A --> F["Evaluate f(x-ε)"]
        B --> G["Compute gradient\ng = (-f(x+ε) + 8f(x+ε/2) - 8f(x-ε/2) + f(x-ε))/(6ε)"]
        C --> G
        E --> G
        F --> G
        G --> H["Return numerical gradient"]
    end
```

Sources: [chainer/gradient_check.py:75-370](), [tests/chainer_tests/test_gradient_check.py:35-91]()

### Parameters of Numerical Gradient Computation

`numerical_grad()` accepts several important parameters:

- `f`: Function to evaluate
- `inputs`: Input arrays
- `grad_outputs`: Output gradient arrays
- `eps`: Epsilon value for finite differences (default: 1e-3)
- `detect_nondifferentiable`: Flag to detect non-differentiable points (default: False)

For higher accuracy, `detect_nondifferentiable=True` enables a higher-order formula using 5 points instead of 2, increasing the accuracy to the third order of epsilon.

Sources: [chainer/gradient_check.py:75-124]()

## `check_backward()` Function

The `check_backward()` function is the main interface for gradient checking in Chainer. It tests the backward procedure of a given function by:

1. Running the forward computation
2. Computing backpropagation gradients
3. Computing numerical gradients
4. Comparing the gradients

```mermaid
flowchart TD
    subgraph "check_backward() Implementation"
        A["Input:\nfunction f, x_data, y_grad, params"] --> B["Create Variables from inputs"]
        B --> C["Forward: y = f(x)"]
        C --> D["Backward: compute gradients"]
        C --> E["Compute numerical gradients"]
        D --> F["Compare gradients"]
        E --> F
        F --> G{"Gradients match?"}
        G -->|"Yes"| H["Test passes"]
        G -->|"No"| I["Raise AssertionError\nwith gradient info"]
    end
```

To reduce computation time, `check_backward()` uses directional derivative along a random vector rather than computing the full gradient matrix.

Sources: [chainer/gradient_check.py:792-941](), [tests/chainer_tests/test_gradient_check.py:542-656]()

### Parameters of `check_backward()`

Important parameters of `check_backward()`:

- `func`: Function to check
- `x_data`: Input data
- `y_grad`: Output gradient
- `params`: Parameters whose gradients are checked (optional)
- `eps`: Epsilon value (default: 1e-3)
- `atol`: Absolute tolerance (default: 1e-5)
- `rtol`: Relative tolerance (default: 1e-4)
- `no_grads`: Flag to skip gradient check for specific inputs (optional)
- `dtype`: Data type for numerical computation (optional)
- `detect_nondifferentiable`: Flag to detect non-differentiable points (default: False)

Sources: [chainer/gradient_check.py:792-939]()

## Detecting Non-differentiable Points

Chainer's gradient checking system can detect non-differentiable points in functions. When `detect_nondifferentiable=True`, the system:

1. Evaluates the function at 5 points
2. Fits a quadratic function to the outputs
3. Measures the fitting error
4. If the error exceeds a threshold, identifies the point as non-differentiable

```mermaid
flowchart TD
    subgraph "Non-differentiable Detection"
        A["Evaluate f at x-ε, x-ε/2, x, x+ε/2, x+ε"] --> B["Fit quadratic function"]
        B --> C["Calculate residual error"]
        C --> D{"Error > Threshold?"}
        D -->|"Yes"| E["Raise NondifferentiableError"]
        D -->|"No"| F["Continue gradient checking"]
    end
```

Non-differentiable points commonly arise in functions with discontinuities in their derivatives, such as ReLU, absolute value, and clipping functions.

Sources: [chainer/gradient_check.py:222-318](), [tests/chainer_tests/test_gradient_check.py:273-479]()

## Using Gradient Checking

### Basic Usage Example

Here's how to use gradient checking for a simple function:

```python
def my_func(x):
    # Function implementation
    return result

x_data = numpy.array([...])  # Input data
gy_data = numpy.array([...])  # Output gradient

gradient_check.check_backward(my_func, x_data, gy_data)
```

### Checking a Link's Parameters

For checking gradients of a Link's parameters:

```python
def func(x):
    return my_link(x)

x_data = numpy.array([...])
gy_data = numpy.array([...])

gradient_check.check_backward(func, x_data, gy_data, (my_link.W, my_link.b))
```

### Multiple Inputs and Outputs

For functions with multiple inputs and outputs:

```python
def func(x1, x2):
    y1, y2 = my_func(x1, x2)
    return y1, y2

x1_data = numpy.array([...])
x2_data = numpy.array([...])
gy1_data = numpy.array([...])
gy2_data = numpy.array([...])

gradient_check.check_backward(func, (x1_data, x2_data), (gy1_data, gy2_data))
```

Sources: [chainer/gradient_check.py:792-941](), [tests/chainer_tests/test_gradient_check.py:542-656]()

## Integration with Testing Framework

Gradient checking is a fundamental part of Chainer's testing framework. The testing utilities make it easy to set up gradient checking tests:

```mermaid
flowchart TD
    subgraph "Gradient Checking in Tests"
        A["TestCase class"] --> B["Define test inputs and outputs"]
        B --> C["Define function to test"]
        C --> D["Call check_backward()"]
        D --> E["Run test with multiple backends"]
    end
```

The `BackendConfig` class enables running gradient check tests on different backends (CPU, CUDA, ChainerX).

Sources: [tests/chainer_tests/test_gradient_check.py:542-656](), [chainer/testing/backend.py:10-199]()

### Example Test Case

```python
@testing.parameterize(...)
@testing.inject_backend_tests(
    None,
    [
        {},  # CPU
        {'use_cuda': True},  # GPU
        {'use_chainerx': True, 'chainerx_device': 'native:0'},  # ChainerX
    ]
)
class TestMyFunction(unittest.TestCase):
    def test_backward(self, backend_config):
        # Test setup
        x = backend_config.get_array(numpy.array(...))
        gy = backend_config.get_array(numpy.array(...))
        
        # Function under test
        def f(x):
            return my_function(x)
        
        # Gradient check
        gradient_check.check_backward(f, x, gy, dtype=numpy.float64)
```

Sources: [tests/chainer_tests/test_gradient_check.py:542-656](), [chainer/testing/backend.py:149-199]()

## Double Backward Checking

For testing higher-order derivatives, Chainer provides the `check_double_backward()` function:

```mermaid
flowchart TD
    subgraph "Double Backward Checking"
        A["Input: function f, x_data, y_grad, x_grad_grad"] --> B["Forward: y = f(x)"]
        B --> C["First backward: compute dx/dy"]
        C --> D["Second backward: compute d²x/dy²"]
        B --> E["Compute numerical second derivatives"]
        D --> F["Compare gradients"]
        E --> F
    end
```

This function is essential for testing functions that will be used in contexts requiring second-order derivatives, such as in some optimization algorithms.

Sources: [tests/chainer_tests/test_gradient_check.py:787-816]()

## Common Errors and Troubleshooting

When gradient checking fails, it may indicate:

1. **Bugs in the gradient computation**: The backward pass might be incorrectly implemented
2. **Numerical instability**: Very small or large values can cause numerical precision issues
3. **Non-differentiable operations**: Operations like ReLU at x=0 have undefined gradients
4. **Incorrect shapes or data types**: Input and output shapes must match between numerical and backprop gradients

The error messages from gradient checking include detailed information about:
- The failing inputs
- The expected vs. actual gradients
- Configuration parameters (epsilon, tolerances)

Sources: [chainer/gradient_check.py:508-536](), [tests/chainer_tests/test_gradient_check.py:697-784]()

## Summary

Gradient checking is an essential tool for validating gradient computations in neural networks. Chainer provides robust utilities for performing gradient checks, including:

- `numerical_grad()`: For computing gradients using finite differences
- `check_backward()`: For validating the backward pass of a function
- `check_double_backward()`: For validating the double backward pass

These tools help ensure that gradient-based optimization methods work correctly by comparing analytical gradients with numerically computed ones.

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/_backend.py](chainer/_backend.py)
- [chainer/backend.py](chainer/backend.py)
- [chainer/backends/__init__.py](chainer/backends/__init__.py)
- [chainer/backends/_chainerx.py](chainer/backends/_chainerx.py)
- [chainer/backends/_cpu.py](chainer/backends/_cpu.py)
- [chainer/backends/cuda.py](chainer/backends/cuda.py)
- [chainer/backends/intel64.py](chainer/backends/intel64.py)
- [chainer/cuda.py](chainer/cuda.py)
- [tests/chainer_tests/backends_tests/test_chainerx.py](tests/chainer_tests/backends_tests/test_chainerx.py)
- [tests/chainer_tests/backends_tests/test_cpu.py](tests/chainer_tests/backends_tests/test_cpu.py)
- [tests/chainer_tests/backends_tests/test_cuda.py](tests/chainer_tests/backends_tests/test_cuda.py)
- [tests/chainer_tests/backends_tests/test_intel64.py](tests/chainer_tests/backends_tests/test_intel64.py)
- [tests/chainer_tests/test_backend.py](tests/chainer_tests/test_backend.py)

</details>



The Backend System in Chainer provides a unified device abstraction layer that enables seamless execution of neural networks across different hardware devices. It allows transparent data transfer between devices and offers a consistent interface for array operations. For information about specific backends like ChainerX, please see [ChainerX](#5).

## Device Abstraction Architecture

Chainer implements a device abstraction hierarchy centered around the `Device` base class that defines a common interface. This allows code written for Chainer to execute on different hardware platforms with minimal changes.

```mermaid
graph TD
    Device["Device (Abstract Base Class)"]
    CPU["CpuDevice"]
    GPU["GpuDevice"]
    Intel["Intel64Device"]
    ChainerX["ChainerxDevice"]
    
    Device --> CPU
    Device --> GPU
    Device --> Intel
    Device --> ChainerX
    
    CPU -. "uses" .-> NumPy["NumPy Arrays"]
    GPU -. "uses" .-> CuPy["CuPy Arrays"]
    Intel -. "uses" .-> iDeep["iDeep Arrays"]
    ChainerX -. "uses" .-> ChX["ChainerX Arrays"]
```

Sources:
- [chainer/_backend.py:32-130]() - Base `Device` class definition
- [chainer/backends/_cpu.py:11-37]() - `CpuDevice` implementation
- [chainer/backends/cuda.py:215-273]() - `GpuDevice` implementation
- [chainer/backends/intel64.py:26-70]() - `Intel64Device` implementation
- [chainer/backends/_chainerx.py:11-102]() - `ChainerxDevice` implementation

Each device implementation provides:
- Access to the appropriate array module (`xp` property)
- Methods for data transfer between devices
- Context management for device-specific operations
- Support for specific array types

## Device Specifiers

The backend system uses a flexible device specifier system that enables users to reference devices in multiple ways:

```mermaid
graph TD
    DevSpec["Device Specifier"]
    
    DevSpec --> StringSpec["String Specifier"]
    DevSpec --> DeviceObj["Device Object"]
    DevSpec --> IntSpec["Integer"]
    
    StringSpec --> ChXString["ChainerX Device\n'native:0', 'cuda:0'"]
    StringSpec --> ModuleString["Module String\n'@numpy', '@cupy:0', '@intel64'"]
    
    IntSpec --> NegInt["Negative Int\n-1 (CPU)"]
    IntSpec --> PosInt["Positive Int\n0, 1, ... (GPU)"]
    
    DeviceObj --> CpuDevObj["CpuDevice"]
    DeviceObj --> GpuDevObj["GpuDevice"]
    DeviceObj --> IntelDevObj["Intel64Device"]
    DeviceObj --> ChxDevObj["ChainerxDevice"]
```

The `get_device` function processes these specifiers and returns the appropriate device object:

| Device Type | Specifier Examples | Code Reference |
|-------------|-------------------|----------------|
| CPU         | `'@numpy'`, `-1`  | `CpuDevice()`  |
| GPU         | `'@cupy:0'`, `0`  | `GpuDevice(Device(0))` |
| Intel64     | `'@intel64'`      | `Intel64Device()` |
| ChainerX    | `'native:0'`, `'cuda:0'` | `ChainerxDevice(device)` |

Sources:
- [chainer/backend.py:101-182]() - `get_device` implementation 
- [tests/chainer_tests/test_backend.py:195-336]() - Device specifier tests

## Data Movement Between Devices

The backend system provides APIs for moving data between different devices:

```mermaid
graph LR
    CPU["CPU (NumPy)"]
    GPU["GPU (CuPy)"]
    Intel["Intel64 (iDeep)"]
    ChX["ChainerX"]
    
    CPU -- "to_gpu()" --> GPU
    GPU -- "to_cpu()" --> CPU
    CPU -- "device.send()" --> Intel
    Intel -- "to_cpu()" --> CPU
    CPU -- "to_chx()" --> ChX
    GPU -- "to_chx()" --> ChX
    ChX -- "from_chx()" --> CPU
    ChX -- "from_chx()" --> GPU
    
    CPU == "copyto()" ==> GPU
    GPU == "copyto()" ==> CPU
    ChX == "copyto()" ==> CPU
    ChX == "copyto()" ==> GPU
```

Key transfer functions:

- `device.send(array)`: Sends an array to the specified device
- `copyto(dst, src)`: Copies array data between devices
- `to_cpu(array)`: Converts array to CPU/NumPy
- `to_gpu(array)`: Converts array to GPU/CuPy
- `to_chx(array)`: Converts array to ChainerX
- `from_chx(array)`: Converts ChainerX array to NumPy or CuPy

Sources:
- [chainer/backend.py:40-82]() - `copyto` implementation
- [chainer/backends/cuda.py:395-470]() - `to_gpu` implementation
- [chainer/backends/cuda.py:473-501]() - `to_cpu` implementation
- [chainer/backends/_chainerx.py:105-119]() - `to_chx` and `from_chx` implementations

## Device Detection and Selection

The backend system provides functions to detect the appropriate device or array module:

```python
# Get device from array
device = chainer.get_device_from_array(array)

# Get array module (NumPy, CuPy, or ChainerX)
xp = chainer.get_array_module(array)

# Use specific device for operations
with chainer.using_device(device_spec):
    # Operations here use the specified device
```

Sources:
- [chainer/backend.py:217-247]() - `get_array_module` implementation
- [chainer/backend.py:250-283]() - `get_device_from_array` implementation
- [chainer/backend.py:193-216]() - `using_device` implementation

## Device Features and Capabilities

Each device implementation offers specific features and capabilities:

### CpuDevice

- Array module: NumPy
- Device specifier: `'@numpy'` or `-1`
- Supported array types: `numpy.ndarray`

### GpuDevice

- Array module: CuPy
- Device specifier: `'@cupy:<device_id>'` or non-negative integers
- Supported array types: `cupy.ndarray`
- Additional features:
  - Memory pool management
  - cuDNN integration
  - Tensor core support
  - CUDA kernel utilities

### Intel64Device

- Array module: NumPy with Intel optimizations
- Device specifier: `'@intel64'`
- Supported array types: `numpy.ndarray` and `ideep4py.mdarray`
- Uses Intel MKL-DNN for accelerated operations

### ChainerxDevice

- Array module: ChainerX
- Device specifier: Backend name and device (e.g., `'native:0'`, `'cuda:0'`)
- Supported array types: `chainerx.ndarray`
- Provides fallback to CPU or GPU devices

Sources:
- [chainer/backends/_cpu.py:11-62]() - `CpuDevice` implementation details
- [chainer/backends/cuda.py:215-273]() - `GpuDevice` implementation details
- [chainer/backends/intel64.py:26-147]() - `Intel64Device` and iDeep support
- [chainer/backends/_chainerx.py:11-201]() - `ChainerxDevice` and ChainerX integration

## Usage Example: Multi-Backend Function

The backend system enables creating functions that work regardless of the device:

```python
def my_function(x1, x2):
    # Get appropriate array module
    xp = chainer.get_array_module(x1, x2)
    
    # Use device-appropriate operations
    y = xp.dot(x1, x2)
    return xp.mean(y)
```

This function will work correctly with NumPy, CuPy, or ChainerX arrays, allowing code to run across different devices without modification.

## Backend Integration with Core Chainer Components

The Backend System serves as a foundation for Chainer's device-agnostic computation model:

```mermaid
graph TD
    Backend["Backend System"]
    Variable["Variable"]
    Link["Link/Chain"]
    Function["FunctionNode"]
    Gradient["Gradient Computation"]
    Optimizer["Optimizer"]
    
    Backend --> Variable
    Backend --> Function
    Backend --> Link
    Backend --> Optimizer
    
    Variable --> Function
    Variable --> Link
    Function --> Gradient
    Link --> Optimizer
    Gradient --> Optimizer
    
    Backend -. "provides device abstraction" .-> Computation["Computation Graph"]
```

The Backend System integrates with:
- [Variable and FunctionNode](#2.1) - Enabling automatic differentiation across devices
- [Link and Chain](#2.2) - Allowing neural network components to run on different devices
- [Optimizers](#2.4) - Supporting parameter updates on various hardware platforms

Sources:
- [chainer/backend.py:1-284]() - Core backend functionality
- [chainer/backends/cuda.py:1-825]() - CUDA backend implementation
- [chainer/backends/intel64.py:1-186]() - Intel64 backend implementation
- [chainer/backends/_chainerx.py:1-201]() - ChainerX backend implementation

## Device Selection Guidelines

When choosing a device for your computations:

| Device Type | Best For | Considerations |
|-------------|----------|----------------|
| CPU (`'@numpy'`) | Small models, debugging, development | Limited performance for large models |
| GPU (`'@cupy:0'`) | Training deep networks, large datasets | Requires CUDA, higher memory bandwidth |
| Intel64 (`'@intel64'`) | CPU acceleration without GPUs | Limited to specific operations, requires iDeep |
| ChainerX (`'native:0'`, `'cuda:0'`) | Production, performance-critical applications | Newest backend, highest performance |

The appropriate device can be selected based on hardware availability and computational needs, with minimal code changes required to switch between backends.

---

# Page: Device Abstraction

# Device Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/_backend.py](chainer/_backend.py)
- [chainer/backend.py](chainer/backend.py)
- [chainer/backends/__init__.py](chainer/backends/__init__.py)
- [chainer/backends/_chainerx.py](chainer/backends/_chainerx.py)
- [chainer/backends/_cpu.py](chainer/backends/_cpu.py)
- [chainer/backends/cuda.py](chainer/backends/cuda.py)
- [chainer/backends/intel64.py](chainer/backends/intel64.py)
- [tests/chainer_tests/backends_tests/test_chainerx.py](tests/chainer_tests/backends_tests/test_chainerx.py)
- [tests/chainer_tests/backends_tests/test_cpu.py](tests/chainer_tests/backends_tests/test_cpu.py)
- [tests/chainer_tests/backends_tests/test_cuda.py](tests/chainer_tests/backends_tests/test_cuda.py)
- [tests/chainer_tests/backends_tests/test_intel64.py](tests/chainer_tests/backends_tests/test_intel64.py)
- [tests/chainer_tests/test_backend.py](tests/chainer_tests/test_backend.py)

</details>



The device abstraction system in Chainer provides a unified interface for executing neural network operations across different hardware backends. It enables code to run seamlessly on CPUs, GPUs, Intel acceleration hardware, and ChainerX devices without modification. This page explains the device abstraction architecture, how to specify devices, and how to perform operations across different devices.

For information about specific backends like CUDA or ChainerX, see [CUDA Support](#3.2) and [ChainerX Device System](#3.3).

## Device Hierarchy

The core of Chainer's device abstraction is a hierarchy of device classes that inherit from the base `Device` class.

```mermaid
classDiagram
    class Device {
        +xp
        +name
        +supported_array_types
        +create_context()
        +send(arrays)
        +use()
        +is_array_supported(array)
    }
    Device <|-- CpuDevice
    Device <|-- GpuDevice
    Device <|-- Intel64Device
    Device <|-- ChainerxDevice
    
    class CpuDevice {
        +xp = numpy
        +name = "@numpy"
        +supported_array_types = (numpy.ndarray,)
    }
    
    class GpuDevice {
        +xp = cupy
        +name = "@cupy:device_id"
        +supported_array_types = (cuda.ndarray,)
    }
    
    class Intel64Device {
        +xp = numpy
        +name = "@intel64"
        +supported_array_types = (numpy.ndarray, intel64.mdarray)
    }
    
    class ChainerxDevice {
        +xp = chainerx
        +name = device.name
        +supported_array_types = (chainerx.ndarray,)
    }
```

Sources: [chainer/_backend.py:34-130](), [chainer/backends/_cpu.py:11-37](), [chainer/backends/cuda.py:215-272](), [chainer/backends/intel64.py:26-70](), [chainer/backends/_chainerx.py:11-102]()

### Base Device Class

The `Device` base class defines common properties and methods that all device implementations must implement:

- `xp`: Array module corresponding to the device (e.g., `numpy`, `cupy`, `chainerx`)
- `name`: A unique name of the device
- `supported_array_types`: Array types supported by the device
- `create_context()`: Returns a context manager in which the device is made current
- `send()`: Transfers arrays to the device
- `use()`: Makes the device current in the current thread
- `is_array_supported()`: Checks if an array is compatible with the device

Sources: [chainer/_backend.py:34-130]()

### Device Implementations

Chainer provides four concrete device implementations:

1. **CpuDevice**: For CPU computations using NumPy
   - Identified by `"@numpy"` or the integer `-1` (legacy)
   - Uses NumPy as the array module (`xp`)

2. **GpuDevice**: For GPU computations using CuPy
   - Identified by `"@cupy:<device_id>"` or an integer device ID (legacy)
   - Uses CuPy as the array module (`xp`)

3. **Intel64Device**: For Intel-optimized computations using iDeep
   - Identified by `"@intel64"`
   - Uses NumPy as the array module (`xp`) but supports `intel64.mdarray` types

4. **ChainerxDevice**: For ChainerX backend
   - Identified by ChainerX device names (e.g., `"native:0"`, `"cuda:0"`)
   - Uses ChainerX as the array module (`xp`)

Sources: [chainer/backends/_cpu.py:11-37](), [chainer/backends/cuda.py:215-272](), [chainer/backends/intel64.py:26-70](), [chainer/backends/_chainerx.py:11-102]()

## Device Selection and Management

Chainer provides functions to select and manage devices:

```mermaid
flowchart TD
    A["Device Specification"] --> B["get_device()"]
    B --> C["Device Object"]
    C --> D["using_device()"]
    D --> E["Thread-local device state"]
    
    F["Arrays"] --> G["get_device_from_array()"]
    G --> C
```

Sources: [chainer/backend.py:102-182](), [chainer/backend.py:193-215](), [chainer/backend.py:250-283]()

### Device Specification

The `get_device()` function creates a device object from various device specifications:

```python
# String format
device = chainer.get_device('@numpy')        # CPU
device = chainer.get_device('@cupy:0')       # GPU (device 0)
device = chainer.get_device('@intel64')      # Intel64
device = chainer.get_device('native:0')      # ChainerX (native:0)
device = chainer.get_device('cuda:0')        # ChainerX (CUDA:0)

# Device objects
device = chainer.get_device(cuda.Device(0))  # GPU (device 0)
device = chainer.get_device(chainerx.get_device('native:0'))  # ChainerX

# Legacy format
device = chainer.get_device(-1)              # CPU
device = chainer.get_device(0)               # GPU (device 0)
```

The device specification system supports the following formats:

| Format | Description | Example |
|--------|-------------|---------|
| `@numpy` | CPU device | `get_device('@numpy')` |
| `@cupy:<device_id>` | GPU device | `get_device('@cupy:0')` |
| `@intel64` | Intel64 device | `get_device('@intel64')` |
| `<chainerx_device>` | ChainerX device | `get_device('native:0')` |
| int | CPU (-1) or GPU device ID | `get_device(0)` |
| `Device` instance | Chainer device object | `get_device(CpuDevice())` |
| `cupy.cuda.Device` | CuPy device object | `get_device(cuda.Device(0))` |
| `chainerx.Device` | ChainerX device object | `get_device(chainerx.get_device('native:0'))` |

Sources: [chainer/backend.py:102-182]()

### Device Context

The `using_device()` function is a context manager that sets the thread-local device state:

```python
with chainer.using_device('@cupy:1'):
    # Code in this block runs on GPU 1
    x = cupy.array([1, 2, 3])
    y = some_function(x)
```

This ensures that appropriate device is used within the context block.

Sources: [chainer/backend.py:193-215]()

### Getting Device from Arrays

The `get_device_from_array()` function determines the device on which an array resides:

```python
# Get device from array
numpy_array = numpy.array([1, 2, 3])
device = chainer.backend.get_device_from_array(numpy_array)  # CpuDevice

# With CuPy array
cupy_array = cupy.array([1, 2, 3])
device = chainer.backend.get_device_from_array(cupy_array)   # GpuDevice
```

This is useful when you need to determine which device an array is on without prior knowledge.

Sources: [chainer/backend.py:250-283]()

## Array Operations Across Devices

```mermaid
flowchart TD
    A["Arrays"] --> B["get_array_module()"]
    B --> C["Array Module (numpy/cupy/chainerx)"]
    
    D["Source Array"] --> E["device.send()"]
    E --> F["Array on Device"]
    
    G["Source Array"] --> H["copyto()"]
    H --> I["Destination Array"]
```

Sources: [chainer/backend.py:218-247](), [chainer/backend.py:40-82]()

### Getting Array Module

The `get_array_module()` function returns the appropriate array module (`numpy`, `cupy`, or `chainerx`) based on input arrays:

```python
def some_function(x):
    xp = chainer.backend.get_array_module(x)
    return xp.sum(x)  # Works with numpy, cupy, or chainerx arrays
```

This enables writing device-agnostic code that works with arrays on any device.

Sources: [chainer/backend.py:218-247]()

### Transferring Arrays Between Devices

There are several ways to transfer arrays between devices:

1. **device.send()**: Transfers arrays to a specific device
   ```python
   gpu_device = chainer.get_device('@cupy:0')
   gpu_array = gpu_device.send(numpy_array)
   ```

2. **copyto()**: Copies elements from one array to another across devices
   ```python
   # Copy from CPU to GPU
   gpu_array = cupy.empty_like(numpy_array)
   chainer.backend.copyto(gpu_array, numpy_array)
   ```

3. Backend-specific functions:
   - `cuda.to_gpu()`: Transfers arrays to GPU
   - `cuda.to_cpu()`: Transfers arrays from GPU to CPU
   - `backend.to_chx()`: Transfers arrays to ChainerX
   - `backend.from_chx()`: Transfers arrays from ChainerX

Sources: [chainer/backend.py:40-82](), [chainer/backends/cuda.py:395-471](), [chainer/backends/cuda.py:473-501](), [chainer/backends/_chainerx.py:105-119]()

## Detecting Array Type Support

```mermaid
flowchart LR
    A["Array"] --> B{"is_array_supported()"}
    B -->|Yes| C["Use array directly"]
    B -->|No| D["Convert array"]
    D --> E["device.send()"]
    E --> C
```

Each device implementation provides an `is_array_supported()` method to check if a given array can be used with that device:

```python
# Check if array is supported on GPU device
gpu_device = chainer.get_device('@cupy:0')
is_supported = gpu_device.is_array_supported(array)

# If not supported, convert it
if not is_supported:
    array = gpu_device.send(array)
```

This helps ensure arrays are in the correct format before performing operations.

Sources: [chainer/backends/_cpu.py:36-37](), [chainer/backends/cuda.py:271-272](), [chainer/backends/intel64.py:69-70](), [chainer/backends/_chainerx.py:99-102]()

## Device-Agnostic Programming

One of the main benefits of the device abstraction is the ability to write device-agnostic code:

```python
def softmax(x):
    # Get the appropriate array module based on the input array
    xp = chainer.backend.get_array_module(x)
    
    # Calculate softmax using the array module's functions
    x_max = xp.max(x, axis=1, keepdims=True)
    x_exp = xp.exp(x - x_max)
    return x_exp / xp.sum(x_exp, axis=1, keepdims=True)

# This function works with arrays on any device
# CPU
result_cpu = softmax(numpy.random.rand(10, 5))

# GPU (if available)
with chainer.using_device('@cupy:0'):
    result_gpu = softmax(cupy.random.rand(10, 5))

# ChainerX (if available)
with chainer.using_device('native:0'):
    result_chx = softmax(chainerx.random.rand(10, 5))
```

By using `get_array_module()` and the device abstraction system, functions can operate on arrays regardless of which device they reside on.

Sources: [chainer/backend.py:218-247]()

## Performance Considerations

When transferring data between devices, it's important to be aware of potential performance implications:

1. **Data Transfer Overhead**: Moving data between different devices (e.g., CPU to GPU) involves copying memory and can be slow.

2. **Memory Sharing**: When possible, Chainer tries to share memory between arrays on the same device to avoid unnecessary copies:
   ```python
   # This creates a view, not a copy, when possible
   with chainer.using_device('@cupy:0'):
       x = cupy.array([1, 2, 3])
       y = x.reshape(1, 3)  # No data copy
   ```

3. **Avoiding Unnecessary Transfers**: It's best to keep data on the same device as long as possible during a computation pipeline, rather than transferring back and forth.

Sources: [chainer/backend.py:40-82](), [chainer/backends/cuda.py:395-471]()

The device abstraction layer makes it easy to write code that works across different hardware backends while still allowing for efficient, device-specific optimizations when needed.

---

# Page: CUDA Support

# CUDA Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/cuda.py](chainer/cuda.py)

</details>



## Purpose and Scope

This page documents Chainer's integration with NVIDIA's CUDA technology for GPU acceleration. It covers the architecture of Chainer's CUDA backend, configuration options, how to use GPU acceleration in your code, and best practices for performance optimization. For information about other device abstractions, see [Device Abstraction](#3.1), and for ChainerX's device system, see [ChainerX Device System](#3.3).

Sources: [chainer/cuda.py:1-7]()

## CUDA Backend Architecture

Chainer provides seamless integration with NVIDIA GPUs through its CUDA backend. The CUDA support in Chainer is primarily implemented through the CuPy library, which provides a NumPy-compatible interface for GPU computation.

```mermaid
graph TD
    subgraph "Chainer GPU Architecture"
        A["User Code"] --> B["chainer.cuda"]
        B --> C["chainer.backends.cuda"]
        C --> D["CuPy Library"]
        D --> E["CUDA Runtime"]
        C --> F["cuDNN"]
        F --> E
        E --> G["NVIDIA GPU"]
    end
```

The `chainer.cuda` module is an alias for `chainer.backends.cuda`, providing a convenient entry point for CUDA functionality. This module interfaces with CuPy, which in turn communicates with the CUDA runtime and, for neural network operations, with NVIDIA's cuDNN library.

Sources: [chainer/cuda.py:1-7]()

## Device Abstraction for GPUs

Chainer's device abstraction layer makes it possible to write code that runs seamlessly on both CPUs and GPUs. The `CudaDevice` class is the implementation of the device interface for NVIDIA GPUs.

```mermaid
graph TD
    subgraph "Chainer Device Abstraction"
        A["Device Interface"] --> B["CudaDevice"]
        A --> C["NativeDevice"]
        A --> D["Intel64Device"]
        A --> E["ChainerxDevice"]
        
        B --> F["get_device_from_id()"]
        B --> G["get_device_from_array()"]
        B --> H["to_gpu()"]
        B --> I["to_cpu()"]
    end
```

The device abstraction allows operations to be dispatched to the appropriate implementation based on the device type. For CUDA devices, this means leveraging GPU acceleration through CuPy and cuDNN.

Sources: [chainer/cuda.py:1-7]()

## CUDA Configuration and Setup

### Hardware and Software Requirements

To use Chainer with CUDA acceleration, you need:

1. NVIDIA GPU with compute capability 3.0 or higher
2. CUDA Toolkit (compatible version with your Chainer installation)
3. cuDNN library (optional but recommended for performance)
4. CuPy library (installed automatically with Chainer)

### GPU Device Selection

Chainer provides several ways to select and manage GPU devices:

| Function/Method | Description |
|----------------|-------------|
| `cuda.get_device_from_id(device_id)` | Get device object from GPU ID (integer) |
| `cuda.get_device_from_array(array)` | Get device object from CuPy array |
| `cuda.get_device(device)` | Unified method that accepts device ID, array, or device object |
| `device.use()` | Set the current device for operations |
| `cuda.Device(device_id)` | Create a device context manager |

### Multi-GPU Support

Chainer supports multi-GPU setups through:

1. Manual device selection
2. Data parallelism with `chainer.training.updaters.ParallelUpdater`
3. Model parallelism by manually placing different model components on different devices

Sources: [chainer/cuda.py:1-7]()

## Using CUDA in Chainer

### Checking CUDA Availability

Before using CUDA functionality, it's important to check if a GPU is available:

```python
import chainer

if chainer.cuda.available:
    # GPU is available
    print("GPU available: {}".format(chainer.cuda.get_device_from_id(0).name))
else:
    # Fall back to CPU
    print("GPU not available, using CPU instead")
```

### Moving Data and Models to GPU

Chainer provides utilities to easily move arrays and models between CPU and GPU:

```mermaid
graph LR
    subgraph "Data Movement Between Devices"
        A["CPU Data (NumPy)"] -->|"cuda.to_gpu()"| B["GPU Data (CuPy)"]
        B -->|"cuda.to_cpu()"| A
        C["Model on CPU"] -->|"model.to_gpu()"| D["Model on GPU"]
        D -->|"model.to_cpu()"| C
    end
```

### Context Management for GPU Operations

The `Device` object can be used as a context manager to ensure operations run on the specified device:

```python
import chainer
from chainer.backends import cuda

with cuda.Device(0):  # Operations in this block run on GPU 0
    x_gpu = cuda.cupy.array([1, 2, 3])
    y_gpu = x_gpu * 2
```

Sources: [chainer/cuda.py:1-7]()

## Performance Optimization

### Memory Management

Efficient memory management is crucial for GPU performance:

1. Use `cuda.get_max_workspace_size()` and `cuda.set_max_workspace_size()` to control memory allocation for cuDNN operations
2. Use `cuda.memory_pool.free_all_blocks()` to explicitly free memory when needed
3. Consider using `cuda.set_allocator()` for custom memory allocation strategies

### Stream Management

CUDA streams enable concurrent execution of operations:

```mermaid
graph LR
    subgraph "CUDA Stream Management"
        A["create_stream()"] --> B["Stream Object"]
        B --> C["stream.use()"]
        B --> D["with stream:"]
        C --> E["Current Stream"]
        D --> E
        E --> F["Async Operations"]
    end
```

Streams can be used to overlap computation and data transfer:

```python
with cuda.Stream(stream_id):
    # Operations in this block run asynchronously on the specified stream
    result = cuda.cupy.asnumpy(gpu_array, stream=stream)
```

### Kernel Fusion and Algorithmic Optimization

1. Use `cuda.fuse()` decorator to combine multiple operations into a single kernel for improved performance
2. Select appropriate algorithms for operations using `chainer.using_config('cudnn_deterministic', value)`
3. Use automatic mixed precision with `chainer.mixed16` for potential speedup on Volta and newer GPUs

Sources: [chainer/cuda.py:1-7]()

## Debugging and Profiling

### Common CUDA Errors

| Error | Possible Causes | Solutions |
|-------|----------------|-----------|
| Out of memory | Model too large, batch size too large | Reduce batch size, use data parallelism, optimize memory usage |
| Synchronization issues | Race conditions in custom CUDA code | Use proper stream synchronization |
| Invalid device pointer | Mixing device arrays incorrectly | Ensure consistent device usage |

### Profiling Tools

1. NVIDIA Nsight Systems and Nsight Compute for detailed GPU profiling
2. Use `cuda.profile()` context manager to control profiling sections
3. `chainer.computational_graph()` can help visualize computation and identify bottlenecks

Sources: [chainer/cuda.py:1-7]()

## Integration with Other Components

The CUDA backend integrates with other Chainer components:

```mermaid
graph TD
    subgraph "CUDA Integration with Chainer Components"
        A["CUDA Backend"] --> B["Trainer"]
        A --> C["Optimizers"]
        A --> D["Functions"]
        A --> E["Links"]
        A --> F["Iterators"]
        
        B --> G["GPU-accelerated Training"]
        C --> H["GPU-accelerated Optimization"]
        D --> I["GPU-accelerated Operations"]
        E --> J["GPU-accelerated Models"]
        F --> K["GPU-accelerated Data Loading"]
    end
```

This integration allows the entire Chainer workflow to benefit from GPU acceleration, from data loading to model training and evaluation.

Sources: [chainer/cuda.py:1-7]()

## Best Practices

1. **Data Transfer Minimization**: Minimize data transfers between CPU and GPU by keeping data on the GPU as much as possible
2. **Batch Size Optimization**: Find the optimal batch size that maximizes GPU utilization without causing out-of-memory errors
3. **Precision Selection**: Consider using mixed-precision training for newer GPUs to improve performance
4. **Multi-GPU Strategy**: Choose the appropriate parallelization strategy (data or model) based on your specific use case
5. **Memory Management**: Be aware of memory usage patterns and manually release memory when necessary
6. **Synchronization Control**: Use synchronization points judiciously to avoid unnecessary stalls

Sources: [chainer/cuda.py:1-7]()

## Summary

Chainer's CUDA support provides a powerful and flexible framework for accelerating deep learning computations on NVIDIA GPUs. By leveraging CuPy and cuDNN, Chainer offers seamless integration between CPU and GPU operations, allowing users to focus on developing models rather than managing device-specific code. The device abstraction layer makes it possible to write code once and run it on any supported device without modification.

Sources: [chainer/cuda.py:1-7]()

---

# Page: ChainerX Device System

# ChainerX Device System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainerx_cc/chainerx/cuda/cuda_device.cc](chainerx_cc/chainerx/cuda/cuda_device.cc)
- [chainerx_cc/chainerx/cuda/cuda_device.h](chainerx_cc/chainerx/cuda/cuda_device.h)
- [chainerx_cc/chainerx/cuda/cuda_device/exp_log.cu](chainerx_cc/chainerx/cuda/cuda_device/exp_log.cu)
- [chainerx_cc/chainerx/cuda/cuda_device/misc.cu](chainerx_cc/chainerx/cuda/cuda_device/misc.cu)
- [chainerx_cc/chainerx/cuda/cuda_set_device_scope.h](chainerx_cc/chainerx/cuda/cuda_set_device_scope.h)
- [chainerx_cc/chainerx/cuda/cusolver.cc](chainerx_cc/chainerx/cuda/cusolver.cc)
- [chainerx_cc/chainerx/cuda/cusolver.h](chainerx_cc/chainerx/cuda/cusolver.h)
- [chainerx_cc/chainerx/cuda/numeric.cuh](chainerx_cc/chainerx/cuda/numeric.cuh)
- [chainerx_cc/chainerx/device.h](chainerx_cc/chainerx/device.h)
- [chainerx_cc/chainerx/native/native_device.h](chainerx_cc/chainerx/native/native_device.h)
- [chainerx_cc/chainerx/native/native_device/exp_log.cc](chainerx_cc/chainerx/native/native_device/exp_log.cc)
- [chainerx_cc/chainerx/native/native_device/misc.cc](chainerx_cc/chainerx/native/native_device/misc.cc)
- [chainerx_cc/chainerx/numeric.h](chainerx_cc/chainerx/numeric.h)
- [chainerx_cc/chainerx/routines/CMakeLists.txt](chainerx_cc/chainerx/routines/CMakeLists.txt)

</details>



This document provides a technical overview of the ChainerX device system, which is responsible for abstracting hardware devices and managing memory operations. For information about the array operations in ChainerX, see [Array Operations in ChainerX](#5.1).

## Overview of the Device System

The ChainerX device system provides a hardware abstraction layer that enables array operations to run on various hardware backends, such as CPU and CUDA-compatible GPUs. This abstraction allows users to write code that can run seamlessly across different hardware platforms without modification.

```mermaid
graph TD
    subgraph "Device Abstraction"
        A["Device (Base Class)"]
        B["NativeDevice (CPU)"]
        C["CudaDevice (GPU)"]
        
        A --> B
        A --> C
    end
    
    subgraph "Memory Operations"
        D["Allocate()"]
        E["MemoryCopyFrom/To()"]
        F["TransferDataFrom/To()"]
        G["FromHostMemory()"]
        
        A --- D
        A --- E
        A --- F
        A --- G
    end
    
    subgraph "Device Management"
        H["GetDefaultDevice()"]
        I["SetDefaultDevice()"]
        J["DeviceScope"]
        
        H --- I
        I --- J
    end
    
    K["Backend"] -- "manages" --> A
    L["Array"] -- "resides on" --> A
```

Sources: [chainerx_cc/chainerx/device.h:22-95](), [chainerx_cc/chainerx/native/native_device.h:70-94](), [chainerx_cc/chainerx/cuda/cuda_device.h:166-220]()

## Device Class Hierarchy

The device system is built around the `Device` base class, which defines the interface for all device implementations. Specific device implementations inherit from this base class to provide hardware-specific functionality.

```mermaid
classDiagram
    class Device {
        +Allocate(size_t bytesize)
        +MemoryCopyFrom(void* dst, const void* src, size_t bytesize, Device& src_device)
        +MemoryCopyTo(void* dst, const void* src, size_t bytesize, Device& dst_device)
        +TransferDataFrom(Device& src_device, const std::shared_ptr<void>& src_ptr, size_t offset, size_t bytesize)
        +TransferDataTo(Device& dst_device, const std::shared_ptr<void>& src_ptr, size_t offset, size_t bytesize)
        +FromHostMemory(const std::shared_ptr<void>& src_ptr, size_t bytesize)
        +Synchronize()
        +name()
        +backend()
        +context()
        +index()
        +CheckDevicesCompatible(const Array& first, const Arrays&... rest)
    }
    
    class NativeDevice {
        +Allocate(size_t bytesize)
        +MemoryCopyFrom(void* dst, const void* src, size_t bytesize, Device& src_device)
        +MemoryCopyTo(void* dst, const void* src, size_t bytesize, Device& dst_device)
        +TransferDataFrom(Device& src_device, const std::shared_ptr<void>& src_ptr, size_t offset, size_t bytesize)
        +TransferDataTo(Device& dst_device, const std::shared_ptr<void>& src_ptr, size_t offset, size_t bytesize)
        +FromHostMemory(const std::shared_ptr<void>& src_ptr, size_t bytesize)
        +Synchronize()
    }
    
    class CudaDevice {
        -device_memory_pool_
        -pinned_memory_pool_
        -device_internals_
        -memory_keeper_
        +Allocate(size_t bytesize)
        +MakeDataFromForeignPointer(const std::shared_ptr<void>& data)
        +MemoryCopyFrom(void* dst, const void* src, size_t bytesize, Device& src_device)
        +MemoryCopyTo(void* dst, const void* src, size_t bytesize, Device& dst_device)
        +TransferDataFrom(Device& src_device, const std::shared_ptr<void>& src_ptr, size_t offset, size_t bytesize)
        +TransferDataTo(Device& dst_device, const std::shared_ptr<void>& src_ptr, size_t offset, size_t bytesize)
        +FromHostMemory(const std::shared_ptr<void>& src_ptr, size_t bytesize)
        +Synchronize()
        -AllocatePinnedMemory(size_t bytesize)
        -MemoryCopyFromHostAsync(void* dst, const void* src, size_t bytesize)
    }
    
    Device <|-- NativeDevice
    Device <|-- CudaDevice
```

Sources: [chainerx_cc/chainerx/device.h:22-95](), [chainerx_cc/chainerx/native/native_device.h:70-94](), [chainerx_cc/chainerx/cuda/cuda_device.h:166-220]()

### Device Base Class

The `Device` class provides a common interface for all hardware backends:

- **Memory Allocation**: `Allocate()` method allocates a memory chunk on the device
- **Memory Transfer**: Methods like `MemoryCopyFrom()`, `MemoryCopyTo()`, `TransferDataFrom()`, and `TransferDataTo()` handle data transfer between devices
- **Host Memory Transfer**: `FromHostMemory()` creates a data buffer on the device from host memory
- **Synchronization**: `Synchronize()` ensures that all asynchronous operations on the device are completed
- **Device Identification**: Methods like `name()`, `backend()`, `index()` provide information about the device
- **Device Compatibility Check**: `CheckDevicesCompatible()` ensures that arrays are on compatible devices

Sources: [chainerx_cc/chainerx/device.h:22-95]()

### Native Device (CPU)

The `NativeDevice` class is the CPU implementation of the device interface:

- It handles memory operations for CPU arrays
- It implements all the required methods from the `Device` base class
- Memory operations are typically synchronous, so `Synchronize()` is a no-op

Sources: [chainerx_cc/chainerx/native/native_device.h:70-94]()

### CUDA Device (GPU)

The `CudaDevice` class is the CUDA (GPU) implementation of the device interface:

- **Memory Pools**: It maintains memory pools for efficient allocation of device memory (`device_memory_pool_`) and pinned host memory (`pinned_memory_pool_`)
- **Device Internals**: It maintains CUDA-specific handles and resources (`device_internals_`)
- **Memory Keeper**: It uses `memory_keeper_` to keep track of memory chunks that shouldn't be freed until asynchronous CUDA operations are complete
- **Asynchronous Operations**: It supports asynchronous memory transfers with `MemoryCopyFromHostAsync()`
- **Device Synchronization**: `Synchronize()` calls `cudaDeviceSynchronize()` to ensure all CUDA operations are complete

Sources: [chainerx_cc/chainerx/cuda/cuda_device.h:166-220](), [chainerx_cc/chainerx/cuda/cuda_device.cc:67-70]()

## CUDA-Specific Components

The CUDA device implementation includes several CUDA-specific components to handle GPU computations efficiently.

### Device Internals

The `DeviceInternals` class encapsulates CUDA handles and resources:

- **cuBLAS Handle**: For BLAS operations on GPU
- **cuDNN Handle**: For deep learning primitives on GPU
- **cuSOLVER Handle**: For linear algebra operations on GPU
- **CUDA Convolution**: For convolution operations on GPU

These handles are initialized on-demand when first accessed.

Sources: [chainerx_cc/chainerx/cuda/cuda_device.h:72-101]()

### Memory Keeper

The `MemoryKeeper` class is used to prevent memory from being freed while asynchronous CUDA operations are still using it:

- It maintains a queue of memory chunks and associated CUDA events
- When a CUDA operation is started, the memory it uses is registered with the `MemoryKeeper`
- The `Collect()` method checks if operations have completed and frees memory accordingly

Sources: [chainerx_cc/chainerx/cuda/cuda_device.h:45-69](), [chainerx_cc/chainerx/cuda/cuda_device.cc:19-61]()

### CUDA Set Device Scope

The `CudaSetDeviceScope` class is a RAII utility for setting the current CUDA device:

- It sets the CUDA device when constructed
- It restores the original CUDA device when destroyed, ensuring proper cleanup even if exceptions occur

Sources: [chainerx_cc/chainerx/cuda/cuda_set_device_scope.h:12-38]()

## Device Management

ChainerX provides several mechanisms for managing the current device:

```mermaid
sequenceDiagram
    participant User
    participant DeviceScope
    participant SetDefaultDevice
    participant GetDefaultDevice
    participant ThreadLocalStorage
    
    User->>+DeviceScope: Create(device)
    DeviceScope->>ThreadLocalStorage: Store original device
    DeviceScope->>SetDefaultDevice: Set new device
    DeviceScope-->>-User: Return scope object
    
    User->>+GetDefaultDevice: Call
    GetDefaultDevice->>ThreadLocalStorage: Retrieve current device
    GetDefaultDevice-->>-User: Return current device
    
    User->>+DeviceScope: Destroy (scope exits)
    DeviceScope->>SetDefaultDevice: Restore original device
    DeviceScope-->>-User: Done
```

Sources: [chainerx_cc/chainerx/device.h:97-145]()

### Default Device

The default device is stored in thread-local storage and can be accessed via `GetDefaultDevice()`:

- If no default device has been set, it returns the "native:0" device (CPU device with index 0)
- The default device is used when no specific device is specified for an operation

Sources: [chainerx_cc/chainerx/device.h:102-104]()

### Setting the Default Device

The `SetDefaultDevice()` function changes the current thread's default device:

- It validates that the new device belongs to the same context as the current default device
- It updates the thread-local storage with the new device

Sources: [chainerx_cc/chainerx/device.h:106-109]()

### Device Scope

The `DeviceScope` class provides a convenient RAII mechanism for temporarily changing the default device:

- When constructed, it saves the current default device and sets a new one
- When destroyed, it restores the original default device
- It can be used to ensure that operations are executed on a specific device within a scope

Sources: [chainerx_cc/chainerx/device.h:114-145]()

## Memory Management

One of the primary responsibilities of the device system is memory management:

```mermaid
flowchart TD
    A["Allocate(size_t bytesize)"] --> B{"Device Type?"}
    B -->|"NativeDevice"| C["Standard malloc"]
    B -->|"CudaDevice"| D["cudaMalloc via MemoryPool"]
    
    E["TransferDataFrom(src_device, src_ptr, offset, bytesize)"] --> F{"Same Device?"}
    F -->|"Yes"| G["Create View (No Copy)"]
    F -->|"No"| H{"Source is Host?"}
    H -->|"Yes"| I["FromHostMemory"]
    H -->|"No"| J["Allocate + MemoryCopyFrom"]
    
    K["MemoryCopyFrom(dst, src, bytesize, src_device)"] --> L{"Same Device?"}
    L -->|"Yes"| M["Direct memcpy"]
    L -->|"No"| N{"Source is Native?"}
    N -->|"Yes"| O["cudaMemcpy (H2D)"]
    N -->|"No"| P{"Dest is Native?"}
    P -->|"Yes"| Q["cudaMemcpy (D2H)"]
    P -->|"No"| R["cudaMemcpy (D2D)"]
```

Sources: [chainerx_cc/chainerx/device.h:33-69](), [chainerx_cc/chainerx/native/native_device.h:74-87](), [chainerx_cc/chainerx/cuda/cuda_device.h:173-187]()

### Memory Allocation

Each device implementation provides its own `Allocate()` method:

- `NativeDevice::Allocate()` uses system memory allocation (like `malloc`)
- `CudaDevice::Allocate()` uses `cudaMalloc` via a memory pool for efficient reuse of GPU memory

Sources: [chainerx_cc/chainerx/device.h:34](), [chainerx_cc/chainerx/native/native_device.h:76](), [chainerx_cc/chainerx/cuda/cuda_device.h:174]()

### Memory Transfer

The device system provides several methods for transferring data between devices:

- `MemoryCopyFrom()` and `MemoryCopyTo()` copy data between specified memory locations
- `TransferDataFrom()` and `TransferDataTo()` handle the allocation of target memory and data transfer
- `FromHostMemory()` creates a device buffer from host memory

The implementation details vary depending on the source and destination device types:

- Transfers between same device types are often optimized (e.g., direct memory copy)
- Transfers between different device types use appropriate APIs (e.g., `cudaMemcpy` for CUDA transfers)

Sources: [chainerx_cc/chainerx/device.h:40-69](), [chainerx_cc/chainerx/native/native_device.h:78-87](), [chainerx_cc/chainerx/cuda/cuda_device.h:178-187]()

## Integration with Backend System

The device system is integrated with the backend system in ChainerX:

```mermaid
classDiagram
    class Backend {
        +GetDevice(int index)
        +GetDeviceCount()
        +GetName()
        +context()
        +SupportsTransfer(const Device& src_device, const Device& dst_device)
    }
    
    class NativeBackend {
        -devices_
        +GetDevice(int index)
        +GetDeviceCount()
        +GetName()
    }
    
    class CudaBackend {
        -devices_
        +GetDevice(int index)
        +GetDeviceCount()
        +GetName()
    }
    
    class Device {
        -backend_
        -index_
        +backend()
        +context()
        +index()
        +name()
    }
    
    Backend <|-- NativeBackend
    Backend <|-- CudaBackend
    Backend "1" -- "*" Device : manages
    Device --> Backend : references
```

Sources: [chainerx_cc/chainerx/device.h:10-11](), [chainerx_cc/chainerx/device.h:76-78](), [chainerx_cc/chainerx/native/native_device.h:70-94](), [chainerx_cc/chainerx/cuda/cuda_device.h:166-220]()

### Backend and Device Relationship

- Each device belongs to a specific backend (e.g., `NativeDevice` to `NativeBackend`, `CudaDevice` to `CudaBackend`)
- The backend manages the creation and access to devices
- Devices are identified by an index within their backend
- The device name is constructed as `backend_name:index` (e.g., "native:0", "cuda:0")

Sources: [chainerx_cc/chainerx/device.h:74]()

### Device Access

Devices can be accessed through their backend:

- `backend.GetDevice(index)` returns the device with the specified index
- Devices are created on-demand when first accessed

Sources: [chainerx_cc/chainerx/device.h:76-78]()

## Integration with Numeric Functions

The device system integrates with numeric functions to provide device-specific implementations:

```mermaid
flowchart TD
    A["Numeric Functions"] --> B{"CPU/GPU?"}
    B -->|"CPU"| C["Native Implementation"]
    B -->|"GPU"| D["CUDA Implementation"]
    
    C --> E["#include 'chainerx/numeric.h'"]
    D --> F["#include 'chainerx/cuda/numeric.cuh'"]
    
    E --> G["namespace chainerx { ... }"]
    F --> H["namespace chainerx::cuda { ... }"]
    
    G --> I["template<typename T>
    inline T Sign(T x) { ... }"]
    H --> J["template<typename T>
    __device__ inline T Sign(T x) { ... }"]
```

Sources: [chainerx_cc/chainerx/numeric.h:11-166](), [chainerx_cc/chainerx/cuda/numeric.cuh:10-187]()

### CPU Numeric Functions

CPU implementations of numeric functions are defined in `chainerx/numeric.h`:

- Functions like `Sign`, `Abs`, `Sqrt`, etc., are implemented for CPU execution
- There are special implementations for different data types, including `Float16`

Sources: [chainerx_cc/chainerx/numeric.h:11-166]()

### CUDA Numeric Functions

CUDA implementations of numeric functions are defined in `chainerx/cuda/numeric.cuh`:

- These functions are similar to CPU implementations but are decorated with `__device__` for GPU execution
- They handle CUDA-specific types and optimizations

Sources: [chainerx_cc/chainerx/cuda/numeric.cuh:10-187]()

## Kernel Registration System

The device system is integrated with a kernel registration system that allows device-specific implementations of operations:

```mermaid
flowchart TD
    A["Kernel Registration"] --> B["CPU Kernels"]
    A --> C["CUDA Kernels"]
    
    B --> D["CHAINERX_NATIVE_REGISTER_KERNEL(KernelName, NativeImplementation)"]
    C --> E["CHAINERX_CUDA_REGISTER_KERNEL(KernelName, CudaImplementation)"]
    
    D --> F["Native Kernel Registry"]
    E --> G["CUDA Kernel Registry"]
    
    H["Array Operation"] --> I["Kernel Dispatch"]
    I --> J{"Device Type?"}
    J -->|"CPU"| F
    J -->|"GPU"| G
```

Sources: [chainerx_cc/chainerx/native/native_device/misc.cc:18-112](), [chainerx_cc/chainerx/cuda/cuda_device/misc.cu:23-128]()

### Native Kernel Registration

Native (CPU) kernels are registered using macros like `CHAINERX_NATIVE_REGISTER_KERNEL`:

- These macros register a kernel implementation for a specific operation
- The implementation is associated with the native device type

Example from `native_device/misc.cc`:
```cpp
CHAINERX_NATIVE_REGISTER_ELTWISE_FLOAT_UNARY_KERNEL(SqrtKernel, { out = chainerx::Sqrt(x); });
```

Sources: [chainerx_cc/chainerx/native/native_device/misc.cc:31]()

### CUDA Kernel Registration

CUDA (GPU) kernels are registered using macros like `CHAINERX_CUDA_REGISTER_KERNEL`:

- These macros register a CUDA-specific implementation of an operation
- The implementation is associated with the CUDA device type

Example from `cuda_device/misc.cu`:
```cpp
CHAINERX_CUDA_REGISTER_ELTWISE_FLOAT_UNARY_KERNEL(SqrtKernel, { out = cuda::Sqrt(x); });
```

Sources: [chainerx_cc/chainerx/cuda/cuda_device/misc.cu:23]()

### Kernel Dispatch

When an operation is performed on an array, the appropriate kernel is selected based on the array's device:

- If the array is on a native device, the native kernel is used
- If the array is on a CUDA device, the CUDA kernel is used

This allows for device-specific optimizations while maintaining a consistent API.

Sources: [chainerx_cc/chainerx/native/native_device/misc.cc:18-112](), [chainerx_cc/chainerx/cuda/cuda_device/misc.cu:23-128]()

## Conclusion

The ChainerX Device System provides a flexible and efficient abstraction for hardware devices, enabling seamless execution of array operations across different hardware backends. Key features include:

1. A unified interface for device operations via the `Device` base class
2. Implementations for both CPU (`NativeDevice`) and GPU (`CudaDevice`)
3. Efficient memory management and transfer between devices
4. Integration with the backend system for device management
5. Device-specific implementations of numeric functions and kernels
6. RAII utilities for device management (`DeviceScope`)

This abstraction allows users to write code that works consistently across different hardware platforms, with optimizations specific to each device type handled transparently by the device system.

---

# Page: Functions and Links

# Functions and Links

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/functions/__init__.py](chainer/functions/__init__.py)
- [chainer/functions/math/hyperbolic.py](chainer/functions/math/hyperbolic.py)
- [chainer/functions/math/linear_interpolate.py](chainer/functions/math/linear_interpolate.py)
- [chainer/functions/math/trigonometric.py](chainer/functions/math/trigonometric.py)
- [chainer/links/__init__.py](chainer/links/__init__.py)
- [docs/source/reference/functions.rst](docs/source/reference/functions.rst)
- [docs/source/reference/links.rst](docs/source/reference/links.rst)
- [tests/chainer_tests/functions_tests/math_tests/test_hyperbolic.py](tests/chainer_tests/functions_tests/math_tests/test_hyperbolic.py)
- [tests/chainer_tests/functions_tests/math_tests/test_linear_interpolate.py](tests/chainer_tests/functions_tests/math_tests/test_linear_interpolate.py)
- [tests/chainer_tests/functions_tests/math_tests/test_trigonometric.py](tests/chainer_tests/functions_tests/math_tests/test_trigonometric.py)

</details>



This page provides an overview of two fundamental components in the Chainer framework: Functions and Links. These components form the building blocks for creating neural networks and implementing various operations in Chainer.

## Overview of Functions and Links in Chainer

Chainer's architecture is built around the idea of "Define-by-Run," where the computational graph is constructed dynamically during runtime. Functions and Links play critical roles in this architecture:

```mermaid
graph TD
    subgraph "Chainer Architecture"
        V["Variable"] -- "inputs to" --> F["Function/FunctionNode"]
        F -- "creates" --> V2["Variable (output)"]
        V2 -- "backward" --> F
        L["Link"] -- "contains" --> P["Parameters"]
        L -- "uses" --> F
        C["Chain"] -- "combines" --> L
    end
```

Sources: [chainer/functions/__init__.py:1-6](), [chainer/links/__init__.py:1-2]()

- **Functions**: Implement operations that transform data. These are typically stateless and operate on Variables.
- **Links**: Represent neural network layers with trainable parameters. Links often use Functions internally to perform their operations.

## Functions in Chainer

Functions in Chainer implement various mathematical operations, neural network layers, loss calculations, and other computations. They are designed to work with the automatic differentiation system by defining both forward and backward passes.

### Implementation Structure

In Chainer, most functions follow a consistent implementation pattern:

```mermaid
graph TD
    subgraph "Function Implementation"
        FN["FunctionNode class"] -- "implements" --> FWD["forward method"]
        FN -- "implements" --> BWD["backward method"]
        FN -- "wrapped by" --> WF["Wrapper function"]
        WF -- "called by" --> U["User code"]
    end
```

Sources: [docs/source/reference/functions.rst:12-22]()

Functions in Chainer consist of:
1. A class that inherits from `FunctionNode`, which defines forward/backward computation
2. A "wrapper" function that provides a convenient interface to use the function

For example, the `sin` function is defined by the `Sin` class in [chainer/functions/math/trigonometric.py:11-67]() and exposed through the wrapper function at line 58.

### Categories of Functions

Chainer provides a wide range of function implementations organized into several categories:

| Category | Purpose | Examples |
|----------|---------|----------|
| Activation | Non-linear transformations | relu, sigmoid, tanh |
| Array | Tensor manipulation | reshape, concat, transpose |
| Connection | Neural network operations | convolution_2d, linear, deconvolution_2d |
| Evaluation | Performance metrics | accuracy, precision, recall |
| Loss | Loss calculations | mean_squared_error, softmax_cross_entropy |
| Math | Mathematical operations | sin, cos, exp, log |
| Noise | Regularization techniques | dropout, gaussian |
| Normalization | Normalization methods | batch_normalization, layer_normalization |
| Pooling | Spatial pooling operations | max_pooling_2d, average_pooling_2d |

Sources: [chainer/functions/__init__.py:7-234](), [docs/source/reference/functions.rst:35-347]()

### Example: Trigonometric Functions

Let's look at how mathematical functions are implemented in Chainer, using trigonometric functions as an example:

```mermaid
graph TD
    subgraph "Trigonometric Functions"
        Sin["Sin class"] -- "implements" --> sin_f["sin function"]
        Cos["Cos class"] -- "implements" --> cos_f["cos function"]
        Tan["Tan class"] -- "implements" --> tan_f["tan function"]
        sin_f -- "forwards" --> SF["xp.sin"]
        cos_f -- "forwards" --> CF["xp.cos"]
        tan_f -- "forwards" --> TF["xp.tan"]
        sin_f -- "backward via" --> SG["SinGrad"]
        cos_f -- "backward via" --> CG["CosGrad"]
    end
```

Sources: [chainer/functions/math/trigonometric.py:11-159](), [tests/chainer_tests/functions_tests/math_tests/test_trigonometric.py:13-77]()

## Links in Chainer

Links represent neural network layers or components that contain parameters which can be optimized during training. They provide a higher-level abstraction than Functions, encapsulating parameters and the operations that use them.

### Link Structure

```mermaid
graph TD
    subgraph "Link Structure"
        L["Link"] -- "contains" --> P["Parameters"]
        L -- "defines" --> F["forward method"]
        L -- "uses" --> Func["Functions"]
        C["Chain"] -- "contains" --> L1["Link 1"]
        C -- "contains" --> L2["Link 2"]
        CL["ChainList"] -- "contains list of" --> L3["Link 3, Link 4, ..."]
    end
```

Sources: [chainer/links/__init__.py:1-65](), [docs/source/reference/links.rst:9-14]()

### Categories of Links

Chainer provides various types of Links categorized by their purpose:

| Category | Purpose | Examples |
|----------|---------|----------|
| Learnable connections | Basic neural network layers | Linear, Convolution2D, LSTM |
| Activation/normalization with parameters | Parameterized functions | BatchNormalization, PReLU |
| Machine learning models | Complete models | Classifier |
| Pre-trained models | Ready-to-use models | VGG16Layers, ResNet50Layers |

Sources: [docs/source/reference/links.rst:16-201](), [chainer/links/__init__.py:3-64]()

### Neural Network Layers

The most commonly used Links are neural network layers:

```mermaid
graph TD
    subgraph "Neural Network Layers"
        L["Linear"] -- "implements" --> FC["Fully connected layer"]
        Conv["Convolution2D"] -- "implements" --> C2D["2D convolution"]
        Deconv["Deconvolution2D"] -- "implements" --> D2D["2D deconvolution"]
        BN["BatchNormalization"] -- "implements" --> Norm["Batch normalization"]
        RNN["LSTM/GRU"] -- "implements" --> Recurrent["Recurrent layers"]
    end
```

Sources: [chainer/links/__init__.py:7-64](), [docs/source/reference/links.rst:16-64]()

## Relationship Between Functions and Links

Functions and Links work together in Chainer to define neural networks:

```mermaid
graph TD
    subgraph "Functions and Links Relationship"
        V1["Input Variable"] --> L1["Linear Link"]
        L1 -- "internally calls" --> F1["linear Function"]
        L1 --> V2["Hidden Variable"]
        V2 --> F2["relu Function"]
        F2 --> V3["Activated Variable"]
        V3 --> L2["Linear Link"]
        L2 -- "internally calls" --> F3["linear Function"]
        L2 --> V4["Output Variable"]
        V4 --> F4["softmax_cross_entropy Function"]
        F4 --> V5["Loss Variable"]
    end
```

Sources: [docs/source/reference/functions.rst:6-9](), [docs/source/reference/links.rst:9-14]()

The key distinctions between Functions and Links:

1. **State**: 
   - Functions are typically stateless operations
   - Links contain trainable parameters (weights, biases)

2. **Usage**:
   - Functions perform transformations on Variables
   - Links combine parameters with operations

3. **Implementation**:
   - Functions extend `FunctionNode` and define forward/backward computation
   - Links extend `Link` and encapsulate parameters along with operations

## Example: Linear Interpolation Function

As a concrete example, let's examine how a mathematical function is implemented in Chainer. The `linear_interpolate` function performs an element-wise linear interpolation:

```
f(p, x, y) = p * x + (1 - p) * y
```

The function is implemented in [chainer/functions/math/linear_interpolate.py:7-94]() with:

1. A `LinearInterpolate` class inheriting from `FunctionNode`
2. Forward methods for CPU and GPU implementations
3. A backward method for gradient calculation
4. A wrapper function `linear_interpolate` for easy use

Sources: [chainer/functions/math/linear_interpolate.py:7-94](), [tests/chainer_tests/functions_tests/math_tests/test_linear_interpolate.py:1-60]()

## Conclusion

Functions and Links are the fundamental building blocks of neural networks in Chainer:

- **Functions** provide operations for transforming data with automatic differentiation
- **Links** encapsulate parameters and operations to create neural network layers

Together, they enable the definition and training of complex neural network architectures using Chainer's Define-by-Run approach. For more information on the computational graph and how these components interact during training, see [Computational Graph](#2.3).

---

# Page: Basic Mathematical Operations

# Basic Mathematical Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/functions/array/broadcast.py](chainer/functions/array/broadcast.py)
- [chainer/functions/array/expand_dims.py](chainer/functions/array/expand_dims.py)
- [chainer/functions/array/reshape.py](chainer/functions/array/reshape.py)
- [chainer/functions/array/transpose.py](chainer/functions/array/transpose.py)
- [chainer/functions/math/basic_math.py](chainer/functions/math/basic_math.py)
- [chainer/functions/math/matmul.py](chainer/functions/math/matmul.py)
- [chainer/functions/math/sum.py](chainer/functions/math/sum.py)
- [tests/chainer_tests/functions_tests/array_tests/test_broadcast.py](tests/chainer_tests/functions_tests/array_tests/test_broadcast.py)
- [tests/chainer_tests/functions_tests/array_tests/test_expand_dims.py](tests/chainer_tests/functions_tests/array_tests/test_expand_dims.py)
- [tests/chainer_tests/functions_tests/array_tests/test_reshape.py](tests/chainer_tests/functions_tests/array_tests/test_reshape.py)
- [tests/chainer_tests/functions_tests/array_tests/test_swapaxes.py](tests/chainer_tests/functions_tests/array_tests/test_swapaxes.py)
- [tests/chainer_tests/functions_tests/array_tests/test_transpose.py](tests/chainer_tests/functions_tests/array_tests/test_transpose.py)
- [tests/chainer_tests/functions_tests/math_tests/test_basic_math.py](tests/chainer_tests/functions_tests/math_tests/test_basic_math.py)
- [tests/chainer_tests/functions_tests/math_tests/test_matmul.py](tests/chainer_tests/functions_tests/math_tests/test_matmul.py)
- [tests/chainer_tests/functions_tests/math_tests/test_sum.py](tests/chainer_tests/functions_tests/math_tests/test_sum.py)

</details>



## Purpose and Scope

This page documents the basic mathematical operations in Chainer, a deep learning framework. These operations form the foundation for building computational graphs and include element-wise arithmetic (addition, subtraction, multiplication, division, etc.), broadcasting mechanisms, and matrix operations. For information about more specialized mathematical functions like trigonometric or exponential operations, see other relevant sections in the wiki.

## Overview of Basic Mathematical Operations

Chainer provides mathematical operations that work with `Variable` objects through operator overloading, allowing for intuitive syntax when building neural networks.

```mermaid
graph TD
    subgraph "Core Integration"
        V["Variable"] --> |"operators like +,-,*,/"| BMO["Basic Math Operations"]
        FN["FunctionNode"] --> |"base class for"| BMO
        BMO --> |"builds"| CG["Computational Graph"]
    end
    
    subgraph "Operation Types"
        BMO --> EO["Element-wise Operations"]
        BMO --> CO["Constant Operations"]
        BMO --> MO["Matrix Operations"]
        
        EO --> Add["Add"]
        EO --> Sub["Sub"] 
        EO --> Mul["Mul"]
        EO --> Div["Div"]
        EO --> Pow["PowVarVar"]
        
        CO --> AC["AddConstant"]
        CO --> MC["MulConstant"] 
        CO --> PC["PowVarConst/PowConstVar"]
        
        MO --> MM["MatMul"]
    end
    
    subgraph "Backend System"
        BMO --> |"runs on"| BS["Backend System"]
        BS --> CPU["CPU/NumPy"]
        BS --> GPU["GPU/CuPy"]
        BS --> CX["ChainerX"]
    end
```

Sources: [chainer/functions/math/basic_math.py:1-932](), [chainer/functions/math/matmul.py:1-334]()

## Element-wise Operations Implementation

All basic mathematical operations are implemented as subclasses of `FunctionNode`, providing both forward computation and backward differentiation for automatic gradient computation.

### Core Element-wise Operations

| Operation | Python Syntax | Chainer Function | Implementation Class |
|-----------|---------------|------------------|----------------------|
| Negation | `-x` | N/A | `Neg` |
| Absolute | `abs(x)` | N/A | `Absolute` |
| Addition | `x + y` | `add(x, y)` | `Add`, `AddConstant`, `MultiAdd` |
| Subtraction | `x - y` | `sub(x, y)` | `Sub`, `SubFromConstant` |
| Multiplication | `x * y` | `mul(x, y)` | `Mul`, `MulConstant` |
| Division | `x / y` | `div(x, y)` | `Div`, `DivFromConstant` |
| Floor Division | `x // y` | `floordiv(x, y)` | Uses `floor` and `div` |
| Power | `x ** y` | `pow(x, y)` | `PowVarVar`, `PowVarConst`, `PowConstVar` |
| Matrix Multiplication | `x @ y` | `matmul(x, y)` | `MatMul` |

Sources: [chainer/functions/math/basic_math.py:73-102](), [chainer/functions/math/basic_math.py:159-265](), [chainer/functions/math/basic_math.py:267-342](), [chainer/functions/math/basic_math.py:344-414](), [chainer/functions/math/basic_math.py:416-588](), [chainer/functions/math/basic_math.py:591-609](), [chainer/functions/math/basic_math.py:611-888](), [chainer/functions/math/matmul.py:73-220]()

### Operation Registration for Variable Class

Chainer registers these operations as methods on the `Variable` class through the `install_variable_arithmetics()` function, enabling the use of standard Python operators.

```mermaid
graph LR
    VAR["Variable Class"] --> |"registers methods via"| IVA["install_variable_arithmetics()"]
    IVA --> |"assigns"| OP["Operator Methods"]
    OP --> ADD["__add__ → add()"]
    OP --> SUB["__sub__ → sub()"]
    OP --> MUL["__mul__ → mul()"]
    OP --> DIV["__div__ → div()"]
    OP --> POW["__pow__ → pow()"]
    OP --> MAT["__matmul__ → matmul()"]
```

Sources: [chainer/functions/math/basic_math.py:913-931]()

## Forward and Backward Computation

Every mathematical operation must implement both forward computation and backward gradient propagation to enable automatic differentiation in Chainer.

### Computational Flow Example

```mermaid
graph TD
    subgraph "Forward Pass (z = x + y)"
        X["x (Variable)"] --> |"data"| ADD["Add.forward()"]
        Y["y (Variable)"] --> |"data"| ADD
        ADD --> |"result"| Z["z (Variable)"]
    end
    
    subgraph "Backward Pass"
        Z --> |"grad_outputs"| BACK["Add.backward()"]
        BACK --> |"∂z/∂x"| GX["grad_inputs[0]"]
        BACK --> |"∂z/∂y"| GY["grad_inputs[1]"]
        GX --> X
        GY --> Y
    end
```

For example, the `Add` class implements:
1. **Forward pass**: Computes the sum of two inputs and returns the result
2. **Backward pass**: Takes the gradient with respect to the output and passes it to both inputs (with shape adjustment if necessary)

Sources: [chainer/functions/math/basic_math.py:159-186]()

## Broadcasting Mechanism

Chainer supports broadcasting, which allows operations between arrays of different shapes by implicitly expanding smaller dimensions to match larger ones.

### Broadcasting Rules

```mermaid
graph TD
    subgraph "Broadcasting Examples"
        A1["(3, 2) + (3, 2)"] --> R1["Result: (3, 2)"]
        A2["(3, 2) + (2)"] --> R2["Result: (3, 2)"]
        A3["(3, 1) + (1, 2)"] --> R3["Result: (3, 2)"]
        A4["(scalar) + (3, 2)"] --> R4["Result: (3, 2)"]
    end
    
    subgraph "Implementation"
        BR["Broadcasting"] --> FWD["Forward: Uses broadcast_arrays"]
        BR --> BWD["Backward: Uses sum_to to match original shapes"]
    end
```

Broadcasting in Chainer follows these rules:
1. Arrays are aligned from the rightmost dimension
2. Size-1 dimensions are expanded to match the corresponding dimension
3. Scalar values are expanded to match any array shape

Sources: [chainer/functions/array/broadcast.py:10-60](), [chainer/functions/math/sum.py:115-160]()

## Constant Optimizations

Chainer optimizes operations between a variable and a constant value using specialized implementations that reduce computational overhead.

### Special Cases for Constants

```mermaid
graph LR
    subgraph "Constant Operation Optimizations"
        VO["Variable-only Operations"] --> VOC["Add, Mul, Div, Pow"]
        CO["Constant Operations"] --> AC["AddConstant"]
        CO --> MC["MulConstant"]
        CO --> PVC["PowVarConst"]
        CO --> PCV["PowConstVar"]
        CO --> |"optimization"| SPC["x / constant → x * (1/constant)"]
    end
```

For example, when dividing a variable by a constant, Chainer optimizes this to multiplication by the reciprocal:
```python
# x / 2 is internally optimized to:
return MulConstant(1. / 2).apply((x,))[0]
```

Sources: [chainer/functions/math/basic_math.py:188-214](), [chainer/functions/math/basic_math.py:377-402](), [chainer/functions/math/basic_math.py:509-517](), [chainer/functions/math/basic_math.py:714-789](), [chainer/functions/math/basic_math.py:805-887]()

## Matrix Operations

In addition to element-wise operations, Chainer provides matrix multiplication operations.

### Matrix Multiplication

```mermaid
graph TD
    subgraph "MatMul Operation"
        X["Input x"] --> |"Shape (M, K)"| MM["MatMul"]
        Y["Input y"] --> |"Shape (K, N)"| MM
        MM --> |"Shape (M, N)"| Z["Output z"]
    end
    
    subgraph "Special Cases"
        MM --> VC["Vector-Vector: Dot Product"]
        MM --> VM["Vector-Matrix: Vector Output"]
        MM --> MV["Matrix-Vector: Vector Output"]
        MM --> BMM["Batch Matrix Multiplication"]
    end
```

Matrix multiplication in Chainer:
1. Supports various input dimensions (vectors, matrices, batched matrices)
2. Handles transposition through `transa` and `transb` parameters
3. Performs efficient computation using backend-specific implementations

Sources: [chainer/functions/math/matmul.py:41-57](), [chainer/functions/math/matmul.py:187-220]()

## Shape Manipulation Operations

Several array operations work closely with basic mathematical operations to enable broadcasting and shape manipulation.

### Key Shape Operations

| Operation | Description |
|-----------|-------------|
| `broadcast_to` | Expands an array to a specified shape |
| `sum_to` | Reduces an array to a specified shape by summing |
| `reshape` | Changes the shape of an array without changing content |
| `transpose` | Permutes the dimensions of an array |
| `expand_dims` | Inserts a new axis into an array |

These operations are essential for correctly handling the shape transformations required in both forward and backward computations of mathematical operations.

Sources: [chainer/functions/array/broadcast.py:63-137](), [chainer/functions/math/sum.py:115-160](), [chainer/functions/array/reshape.py:1-99](), [chainer/functions/array/transpose.py:1-75](), [chainer/functions/array/expand_dims.py:1-73]()

## Usage Examples

Basic mathematical operations can be used with standard Python operator syntax thanks to operator overloading:

```python
import numpy as np
from chainer import Variable

# Create variables
x = Variable(np.array([1, 2, 3], dtype=np.float32))
y = Variable(np.array([4, 5, 6], dtype=np.float32))

# Element-wise operations
z1 = x + y        # Addition
z2 = x - y        # Subtraction
z3 = x * y        # Multiplication
z4 = x / y        # Division
z5 = x ** 2       # Power
z6 = -x           # Negation
z7 = abs(x)       # Absolute value

# Matrix multiplication
a = Variable(np.array([[1, 2], [3, 4]], dtype=np.float32))
b = Variable(np.array([[5, 6], [7, 8]], dtype=np.float32))
c = a @ b         # Matrix multiplication
```

Alternatively, you can use the functional interface:

```python
import chainer.functions as F

z1 = F.add(x, y)
z2 = F.mul(x, y)
c = F.matmul(a, b)
```

Sources: [chainer/functions/math/basic_math.py:94-100](), [chainer/functions/math/basic_math.py:251-264](), [chainer/functions/math/basic_math.py:404-413](), [chainer/functions/math/basic_math.py:792-802](), [chainer/functions/math/matmul.py:187-220]()

## Multi-device Support

Basic mathematical operations work seamlessly across different devices (CPU, GPU, ChainerX) through Chainer's backend abstraction system.

```mermaid
graph TD
    subgraph "Cross-device Operation"
        OP["Mathematical Operation"] --> |"detect device"| DET["get_array_module()"]
        DET --> CPU["CPU Implementation"]
        DET --> GPU["GPU Implementation"] 
        DET --> CX["ChainerX Implementation"]
    end
    
    subgraph "Specific Optimizations"
        GPU --> |"uses"| CE["CUDA Elementwise"]
        CPU --> |"uses"| NP["NumPy Operations"]
        CX --> |"uses"| CXO["ChainerX Native Ops"]
    end
```

Each operation implements device-specific computations, such as:
1. CPU implementations using NumPy
2. GPU implementations using CuPy's elementwise kernels
3. ChainerX implementations using native ChainerX operations

Sources: [chainer/functions/math/basic_math.py:83-91](), [chainer/functions/math/basic_math.py:175-181](), [chainer/functions/math/basic_math.py:361-367](), [chainer/functions/math/basic_math.py:433-439]()

## Conclusion

Basic mathematical operations are fundamental building blocks in Chainer's computational graph system. They enable both the forward computation and backpropagation of gradients that make deep learning possible. By leveraging operator overloading and broadcasting, Chainer provides an intuitive interface for constructing complex neural network architectures.

---

# Page: Neural Network Layers

# Neural Network Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/links/connection/bilinear.py](chainer/links/connection/bilinear.py)
- [chainer/links/connection/convolution_2d.py](chainer/links/connection/convolution_2d.py)
- [chainer/links/connection/deconvolution_2d.py](chainer/links/connection/deconvolution_2d.py)
- [chainer/links/connection/dilated_convolution_2d.py](chainer/links/connection/dilated_convolution_2d.py)
- [chainer/links/connection/embed_id.py](chainer/links/connection/embed_id.py)
- [chainer/links/connection/highway.py](chainer/links/connection/highway.py)
- [chainer/links/connection/inception.py](chainer/links/connection/inception.py)
- [chainer/links/connection/inceptionbn.py](chainer/links/connection/inceptionbn.py)
- [chainer/links/connection/linear.py](chainer/links/connection/linear.py)
- [chainer/links/connection/mlp_convolution_2d.py](chainer/links/connection/mlp_convolution_2d.py)
- [chainer/links/model/classifier.py](chainer/links/model/classifier.py)
- [tests/chainer_tests/links_tests/connection_tests/test_mlp_convolution_2d.py](tests/chainer_tests/links_tests/connection_tests/test_mlp_convolution_2d.py)
- [tests/chainer_tests/links_tests/model_tests/test_classifier.py](tests/chainer_tests/links_tests/model_tests/test_classifier.py)

</details>



This document provides detailed information about the neural network layer implementations available in Chainer. These layers serve as building blocks for constructing deep learning models. For information about basic mathematical operations, see [Basic Mathematical Operations](#4.1). For convolution operations specifically, see [Convolution Operations](#4.3).

## Layer Types Overview

Neural network layers in Chainer are primarily implemented as subclasses of the `Link` class, mainly located in the `chainer.links.connection` module. These classes implement forward computation and parameter management for various neural network operations.

```mermaid
graph TD
    Link["Link (Base Class)"] --> Linear["Linear (Fully Connected)"]
    Link --> Conv2D["Convolution2D"]
    Link --> Deconv2D["Deconvolution2D"]
    Link --> DilatedConv2D["DilatedConvolution2D"]
    Link --> EmbedID["EmbedID (Embedding)"]
    Link --> Bilinear["Bilinear"]
    
    Chain["Chain (Layer Container)"] --> Highway["Highway"]
    Chain --> Inception["Inception"]
    Chain --> InceptionBN["InceptionBN"]
    Chain --> MLPConv["MLPConvolution2D"]
    Chain --> Classifier["Classifier"]
    
    Link --> Chain
```

Sources: [chainer/links/connection/linear.py](), [chainer/links/connection/convolution_2d.py](), [chainer/links/connection/deconvolution_2d.py](), [chainer/links/connection/dilated_convolution_2d.py](), [chainer/links/connection/embed_id.py](), [chainer/links/connection/bilinear.py](), [chainer/links/connection/highway.py](), [chainer/links/connection/inception.py](), [chainer/links/connection/inceptionbn.py](), [chainer/links/connection/mlp_convolution_2d.py](), [chainer/links/model/classifier.py]()

## Basic Layers

### Linear (Fully Connected) Layer

The Linear layer performs a linear transformation of input data using a weight matrix and an optional bias vector, implementing the operation:

```
y = Wx + b
```

```mermaid
graph LR
    Input["Input x\n(batch_size, in_size)"] --> Linear["Linear Layer\nW: (out_size, in_size)\nb: (out_size)"]
    Linear --> Output["Output y\n(batch_size, out_size)"]
```

Key parameters:
- `in_size`: Dimension of input vectors (can be deferred until first forward pass)
- `out_size`: Dimension of output vectors
- `nobias`: If `True`, no bias term is used
- `initialW`: Initializer for the weight matrix
- `initial_bias`: Initializer for the bias vector

Example usage:
```python
# Create a linear layer with 100 input units and 10 output units
linear_layer = L.Linear(100, 10)

# Forward pass
y = linear_layer(x)  # x shape: (batch_size, 100)
```

Sources: [chainer/links/connection/linear.py:11-183]()

### Convolution2D Layer

The Convolution2D layer implements 2D convolution operations commonly used in computer vision tasks. It applies learnable filters to the input, producing feature maps that capture spatial patterns.

```mermaid
graph LR
    Input["Input\n(batch, c_in, h, w)"] --> Conv["Convolution2D\nW: (c_out, c_in/groups, kh, kw)\nb: (c_out)"]
    Conv --> Output["Output\n(batch, c_out, h_out, w_out)"]
```

Key parameters:
- `in_channels`: Number of input channels (can be deferred)
- `out_channels`: Number of output channels (filters)
- `ksize`: Size of filters (kernel size)
- `stride`: Stride of filter application
- `pad`: Spatial padding width
- `dilate`: Dilation factor for dilated convolutions
- `groups`: Number of groups for grouped convolutions
- `nobias`: If `True`, no bias term is used

Sources: [chainer/links/connection/convolution_2d.py:10-257]()

### Deconvolution2D Layer

The Deconvolution2D layer implements transposed convolution (also known as deconvolution), which is essentially the reverse operation of convolution. It's commonly used for upsampling in generative models and semantic segmentation.

```mermaid
graph LR
    Input["Input\n(batch, c_in, h, w)"] --> Deconv["Deconvolution2D\nW: (c_in, c_out/groups, kh, kw)\nb: (c_out)"]
    Deconv --> Output["Output\n(batch, c_out, h_out, w_out)"]
```

Key parameters:
- `in_channels`: Number of input channels (can be deferred)
- `out_channels`: Number of output channels
- `ksize`: Size of filters (kernel size)
- `stride`: Stride of filter application
- `pad`: Spatial padding width
- `outsize`: Expected output size (height and width)
- `dilate`: Dilation factor
- `groups`: Number of groups for grouped deconvolutions
- `nobias`: If `True`, no bias term is used

Sources: [chainer/links/connection/deconvolution_2d.py:11-189]()

## Advanced Layers

### EmbedID (Embedding) Layer

The EmbedID layer converts integer IDs (like word indices) into dense vector representations. It effectively implements a lookup table that maps each ID to a unique vector.

```mermaid
graph LR
    Input["Input IDs\n(batch, ...)"] --> Embed["EmbedID\nW: (vocab_size, embed_dim)"]
    Embed --> Output["Output Vectors\n(batch, ..., embed_dim)"]
```

Key parameters:
- `in_size`: Number of unique IDs (vocabulary size)
- `out_size`: Size of embedding vectors
- `initialW`: Initializer for embedding matrix
- `ignore_label`: ID value to ignore (filled with zeros)

Sources: [chainer/links/connection/embed_id.py:7-88]()

### Highway Layer

The Highway layer implements highway networks, which allow information to flow unimpeded through the network using transform gates. This helps in training very deep networks by mitigating vanishing gradients.

```mermaid
graph TD
    Input["Input x"] --> Split["Split"]
    Split --> Plain["Plain Branch\nW_h x + b_h"]
    Split --> Transform["Transform Gate\nW_t x + b_t"]
    Plain --> Activate["Activation(Plain)"]
    Transform --> Sigmoid["Sigmoid(Transform)"]
    Activate --> Multiply1["×"]
    Sigmoid --> Multiply1
    Split --> Multiply2["×"]
    Sigmoid --> Invert["1 - σ"]
    Invert --> Multiply2
    Multiply1 --> Add["Add"]
    Multiply2 --> Add
    Add --> Output["Output y"]
```

Key parameters:
- `in_out_size`: Dimension of input and output vectors (must be the same)
- `nobias`: If `True`, no bias terms are used
- `activate`: Activation function for the plain branch
- Various initializers for weights and biases

Sources: [chainer/links/connection/highway.py:7-75]()

### Bilinear Layer

The Bilinear layer implements a bilinear transformation, which models pairwise interactions between two feature vectors:

```
y_i = sum_{j,k} W_{ijk} x1_j x2_k + V1_{ij} x1_j + V2_{ik} x2_k + b_i
```

```mermaid
graph LR
    Input1["Input e1\n(batch, d1)"] --> Bilinear["Bilinear Layer\nW: (d1, d2, out_size)\nV1: (d1, out_size)\nV2: (d2, out_size)\nb: (out_size)"]
    Input2["Input e2\n(batch, d2)"] --> Bilinear
    Bilinear --> Output["Output y\n(batch, out_size)"]
```

Key parameters:
- `left_size`: Dimension of first input vector
- `right_size`: Dimension of second input vector
- `out_size`: Dimension of output vector
- `nobias`: If `True`, no bias terms are used

Sources: [chainer/links/connection/bilinear.py:10-110]()

## Network Architecture Modules

### Inception Module

The Inception module implements the architecture from GoogLeNet, using parallel convolution paths with different kernel sizes to capture features at multiple scales.

```mermaid
graph TD
    Input["Input x"] --> Split["Split"]
    Split --> Conv1["1x1 Conv (out1)"]
    Split --> Proj3["1x1 Proj (proj3)"] --> Conv3["3x3 Conv (out3)"]
    Split --> Proj5["1x1 Proj (proj5)"] --> Conv5["5x5 Conv (out5)"]
    Split --> Pool["3x3 Max Pooling"] --> ProjPool["1x1 Proj (proj_pool)"]
    Conv1 --> Concat["Concatenate on channel axis"]
    Conv3 --> Concat
    Conv5 --> Concat
    ProjPool --> Concat
    Concat --> ReLU["ReLU"] --> Output["Output y"]
```

Key parameters:
- `in_channels`: Number of input channels
- `out1`: Output channels for 1x1 convolution path
- `proj3`, `out3`: Projection and output sizes for 3x3 convolution path
- `proj5`, `out5`: Projection and output sizes for 5x5 convolution path
- `proj_pool`: Projection size for pooling path

Sources: [chainer/links/connection/inception.py:8-82]()

### InceptionBN Module

The InceptionBN module is a variant of the Inception module that incorporates batch normalization after each convolution for improved training stability. It also replaces the 5x5 convolution with two consecutive 3x3 convolutions.

```mermaid
graph TD
    Input["Input x"] --> Split["Split"]
    Split --> Path1["1x1 Conv → BN → ReLU"]
    Split --> Path3["1x1 Proj → BN → ReLU → 3x3 Conv → BN → ReLU"]
    Split --> Path33["1x1 Proj → BN → ReLU → 3x3 Conv → BN → ReLU → 3x3 Conv → BN → ReLU"]
    Split --> Pooling["Pooling (max or avg)"] --> PathPool["1x1 Proj → BN → ReLU"]
    Path1 --> Concat["Concatenate on channel axis"]
    Path3 --> Concat
    Path33 --> Concat
    PathPool --> Concat
    Concat --> Output["Output y"]
```

Key parameters:
- `in_channels`: Number of input channels
- `out1`: Output channels for 1x1 convolution path
- `proj3`, `out3`: Projection and output sizes for 3x3 convolution path
- `proj33`, `out33`: Projection and output sizes for double 3x3 convolution path
- `pooltype`: Type of pooling ('max' or 'avg')
- `proj_pool`: Projection size for pooling path
- `stride`: Stride parameter

Sources: [chainer/links/connection/inceptionbn.py:11-124]()

### MLPConvolution2D Module

The MLPConvolution2D module implements the "Network in Network" approach, where 1x1 convolutions are used to provide additional non-linearity within convolutional layers.

```mermaid
graph TD
    Input["Input x"] --> Conv1["Convolution with ksize"]
    Conv1 --> Activation1["Activation"]
    Activation1 --> Conv2["1x1 Convolution"]
    Conv2 --> Activation2["Activation"]
    Activation2 --> ConvN["1x1 Convolution"]
    ConvN --> Output["Output y"]
```

Key parameters:
- `in_channels`: Number of input channels (can be deferred)
- `out_channels`: Tuple of output channel numbers for each convolution
- `ksize`: Kernel size for the first convolution
- `stride`, `pad`: Standard convolution parameters
- `activation`: Activation function between convolutions

Sources: [chainer/links/connection/mlp_convolution_2d.py:7-108]()

## High-Level Models

### Classifier Model

The Classifier model provides a high-level wrapper for creating classification networks. It combines a user-provided predictor network with loss and accuracy computation.

```mermaid
graph LR
    Input["Input x"] --> Predictor["Predictor Network"]
    Labels["Ground Truth Labels t"] --> Loss["Loss Function"]
    Predictor --> Output["Prediction y"]
    Output --> Loss
    Output --> Accuracy["Accuracy Function"]
    Labels --> Accuracy
    Loss --> Reporter["Reporter\n(loss, accuracy)"]
    Accuracy --> Reporter
```

Key parameters:
- `predictor`: Neural network that makes predictions
- `lossfun`: Loss function (default: softmax_cross_entropy)
- `accfun`: Accuracy function (default: accuracy)
- `label_key`: Key to specify which input is the label

Sources: [chainer/links/model/classifier.py:7-149]()

## Implementation Patterns

### Layer Initialization Flow

Chainer's neural network layers follow a common implementation pattern that allows for flexible initialization:

```mermaid
graph TD
    Init["__init__\nCreate parameters"] --> Forward["forward\nPerform computation"]
    Forward --> CheckDeferred["Check if parameters\nare initialized"]
    CheckDeferred -->|"Yes"| Compute["Compute output"]
    CheckDeferred -->|"No"| Initialize["Initialize parameters\nbased on input shape"] --> Compute
    Compute --> Return["Return result"]
```

Most layer classes support deferred initialization, where parameters are created during the first forward pass if input size information wasn't provided at initialization:

```python
# Immediate initialization
layer = L.Linear(100, 10)  # Input size is known

# Deferred initialization
layer = L.Linear(None, 10)  # Input size determined at first forward pass
y = layer(x)               # Parameters initialized here based on x's shape
```

Sources: [chainer/links/connection/linear.py:126-127](), [chainer/links/connection/convolution_2d.py:170-179]()

## Usage Examples

### Creating a Convolutional Neural Network

```python
class CNN(chainer.Chain):
    def __init__(self):
        super(CNN, self).__init__()
        with self.init_scope():
            # Layers can be added to the chain
            self.conv1 = L.Convolution2D(3, 64, 3, stride=1, pad=1)
            self.conv2 = L.Convolution2D(64, 128, 3, stride=2, pad=1)
            self.fc = L.Linear(None, 10)  # Input size determined automatically
    
    def forward(self, x):
        h = F.relu(self.conv1(x))
        h = F.relu(self.conv2(h))
        return self.fc(h)
```

### Creating a Model with the Classifier Wrapper

```python
# Define predictor network
predictor = MLP(784, 1000, 10)

# Wrap with Classifier
model = L.Classifier(predictor)

# Forward pass (computes both loss and accuracy)
loss = model(x, t)
```

Sources: [chainer/links/model/classifier.py:74-77](), [chainer/links/model/classifier.py:93-147]()

Neural network layers in Chainer provide the building blocks for constructing deep learning models. By combining these layers in various ways, you can create complex architectures for a wide range of tasks. For information about normalization techniques used with these layers, see [Normalization Functions](#4.5).

---

# Page: Convolution Operations

# Convolution Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/functions/connection/convolution_2d.py](chainer/functions/connection/convolution_2d.py)
- [chainer/functions/connection/convolution_nd.py](chainer/functions/connection/convolution_nd.py)
- [chainer/functions/connection/deconvolution_2d.py](chainer/functions/connection/deconvolution_2d.py)
- [chainer/functions/connection/deconvolution_nd.py](chainer/functions/connection/deconvolution_nd.py)
- [chainer/functions/connection/dilated_convolution_2d.py](chainer/functions/connection/dilated_convolution_2d.py)
- [chainer/functions/pooling/max_pooling_nd_kernel.py](chainer/functions/pooling/max_pooling_nd_kernel.py)
- [chainer/functions/pooling/pooling_nd_kernel.py](chainer/functions/pooling/pooling_nd_kernel.py)
- [chainer/utils/conv.py](chainer/utils/conv.py)
- [chainer/utils/conv_nd.py](chainer/utils/conv_nd.py)
- [chainer/utils/conv_nd_kernel.py](chainer/utils/conv_nd_kernel.py)
- [tests/chainer_tests/functions_tests/connection_tests/test_convolution_2d.py](tests/chainer_tests/functions_tests/connection_tests/test_convolution_2d.py)
- [tests/chainer_tests/functions_tests/connection_tests/test_convolution_nd.py](tests/chainer_tests/functions_tests/connection_tests/test_convolution_nd.py)
- [tests/chainer_tests/functions_tests/connection_tests/test_deconvolution_2d.py](tests/chainer_tests/functions_tests/connection_tests/test_deconvolution_2d.py)
- [tests/chainer_tests/functions_tests/connection_tests/test_deconvolution_nd.py](tests/chainer_tests/functions_tests/connection_tests/test_deconvolution_nd.py)
- [tests/chainer_tests/functions_tests/connection_tests/test_dilated_convolution_2d.py](tests/chainer_tests/functions_tests/connection_tests/test_dilated_convolution_2d.py)
- [tests/chainer_tests/links_tests/connection_tests/test_dilated_convolution_2d.py](tests/chainer_tests/links_tests/connection_tests/test_dilated_convolution_2d.py)
- [tests/chainer_tests/utils_tests/test_conv.py](tests/chainer_tests/utils_tests/test_conv.py)
- [tests/chainer_tests/utils_tests/test_conv_nd.py](tests/chainer_tests/utils_tests/test_conv_nd.py)
- [tests/chainer_tests/utils_tests/test_conv_nd_kernel.py](tests/chainer_tests/utils_tests/test_conv_nd_kernel.py)

</details>



This page provides a comprehensive overview of the convolution operations implemented in Chainer. It covers standard 2D convolutions, N-dimensional convolutions, dilated convolutions, and transposed convolutions (deconvolutions). For information about pooling operations, see [Pooling Operations](#4.4).

## Overview

Convolution operations are fundamental building blocks in neural networks, especially for computer vision tasks. Chainer provides a variety of convolution implementations optimized for different hardware platforms (CPU, GPU), with support for different backends (NumPy, CuPy, cuDNN, iDeep).

```mermaid
graph TD
    subgraph "Convolution Operations"
        conv2d["convolution_2d()"]
        deconv2d["deconvolution_2d()"]
        convnd["convolution_nd()"]
        deconvnd["deconvolution_nd()"]
        dilatedconv["dilated_convolution_2d()"]
    end
    
    subgraph "Implementation Classes"
        Conv2DFunc["Convolution2DFunction"]
        Conv2DGradW["Convolution2DGradW"]
        DeconvFunc["Deconvolution2DFunction"]
        ConvNDFunc["ConvolutionND"]
        ConvNDGradW["ConvolutionNDGradW"]
        DeconvNDFunc["DeconvolutionND"]
    end
    
    subgraph "Utility Functions"
        im2col["im2col / col2im"]
        im2colnd["im2col_nd / col2im_nd"]
        getsize["get_conv_outsize"]
        getdsize["get_deconv_outsize"]
    end
    
    subgraph "Backends"
        cpu["CPU / NumPy"]
        gpu["GPU / CuPy"]
        cudnn["cuDNN"]
        ideep["Intel / iDeep"]
    end
    
    conv2d --> Conv2DFunc
    deconv2d --> DeconvFunc
    convnd --> ConvNDFunc
    deconvnd --> DeconvNDFunc
    dilatedconv --> conv2d
    
    Conv2DFunc --> im2col
    Conv2DFunc --> getsize
    DeconvFunc --> im2col
    DeconvFunc --> getdsize
    ConvNDFunc --> im2colnd
    ConvNDFunc --> getsize
    DeconvNDFunc --> im2colnd
    DeconvNDFunc --> getdsize
    
    Conv2DFunc --> |uses| cpu
    Conv2DFunc --> |uses| gpu
    Conv2DFunc --> |uses| cudnn
    Conv2DFunc --> |uses| ideep
    DeconvFunc --> |uses| cpu
    DeconvFunc --> |uses| gpu
    DeconvFunc --> |uses| cudnn
    DeconvFunc --> |uses| ideep
    ConvNDFunc --> |uses| cpu
    ConvNDFunc --> |uses| gpu
    ConvNDFunc --> |uses| cudnn
    DeconvNDFunc --> |uses| cpu
    DeconvNDFunc --> |uses| gpu
    DeconvNDFunc --> |uses| cudnn
```

Sources:
- [chainer/functions/connection/convolution_2d.py:36-335]()
- [chainer/functions/connection/deconvolution_2d.py:26-359]()
- [chainer/functions/connection/convolution_nd.py:17-214]()
- [chainer/functions/connection/deconvolution_nd.py:18-236]()
- [chainer/functions/connection/dilated_convolution_2d.py:4-73]()

## Convolution Operations API

### 2D Convolution

The 2D convolution operation applies filters to an input image to extract features. It is defined by the function `convolution_2d`:

```python
y = F.convolution_2d(x, W, b=None, stride=1, pad=0, cover_all=False, dilate=1, groups=1)
```

**Parameters:**
- `x`: Input variable of shape (n, c_I, h_I, w_I)
- `W`: Weight variable of shape (c_O, c_I, k_H, k_W)
- `b`: Optional bias vector of length c_O
- `stride`: Stride of filter application
- `pad`: Spatial padding width for input arrays
- `cover_all`: If True, all spatial locations are convoluted into some output pixels
- `dilate`: Dilation factor of filter application
- `groups`: Number of groups for grouped convolution

**Output shape:** (n, c_O, h_O, w_O)

where:
- h_O = (h_I + 2*p_H - k_H - (k_H - 1) * (d_H - 1)) / s_H + 1
- w_O = (w_I + 2*p_W - k_W - (k_W - 1) * (d_W - 1)) / s_W + 1

If `cover_all` is True:
- h_O = (h_I + 2*p_H - k_H + s_H - 1) / s_H + 1
- w_O = (w_I + 2*p_W - k_W + s_W - 1) / s_W + 1

Sources:
- [chainer/functions/connection/convolution_2d.py:515-659]()

### Deconvolution (Transposed Convolution)

Deconvolution, also known as transposed convolution, performs the inverse operation of convolution:

```python
y = F.deconvolution_2d(x, W, b=None, stride=1, pad=0, outsize=None, dilate=1, groups=1)
```

**Parameters:**
- Similar to convolution_2d, with the addition of:
- `outsize`: Expected output size (h_O, w_O). If None, calculated from other parameters.

**Output shape:** (n, c_O, h_O, w_O)

where (if outsize is None):
- h_O = s_H * (h_I - 1) + k_H - 2*p_H
- w_O = s_W * (w_I - 1) + k_W - 2*p_W

Sources:
- [chainer/functions/connection/deconvolution_2d.py:361-485]()

### N-Dimensional Convolution

For working with data of arbitrary dimensions (1D, 3D, etc.), Chainer provides N-dimensional convolution:

```python
y = F.convolution_nd(x, W, b=None, stride=1, pad=0, cover_all=False, dilate=1, groups=1)
```

**Parameters:**
- Similar to convolution_2d but for N dimensions
- `x`: Input variable of shape (n, c_I, d_1, d_2, ..., d_N)
- `W`: Weight variable of shape (c_O, c_I, k_1, k_2, ..., k_N)

Chainer also provides specialized functions:
- `convolution_1d`: 1D convolution (uses convolution_nd internally)
- `convolution_3d`: 3D convolution (uses convolution_nd internally)

Sources:
- [chainer/functions/connection/convolution_nd.py:362-502]()
- [chainer/functions/connection/convolution_nd.py:505-541]()

### N-Dimensional Deconvolution

Similarly, N-dimensional deconvolution is available:

```python
y = F.deconvolution_nd(x, W, b=None, stride=1, pad=0, outsize=None, dilate=1, groups=1)
```

With specialized versions:
- `deconvolution_1d`: 1D deconvolution
- `deconvolution_3d`: 3D deconvolution

Sources:
- [chainer/functions/connection/deconvolution_nd.py:247-400]()
- [chainer/functions/connection/deconvolution_nd.py:410-445]()

### Dilated Convolution

A dilated convolution (also called atrous convolution) inserts spaces between kernel elements:

```python
y = F.dilated_convolution_2d(x, W, b=None, stride=1, pad=0, dilate=1, cover_all=False)
```

**Note:** This is a convenience function that calls `convolution_2d` with the `dilate` parameter. For new code, it's recommended to use `convolution_2d` directly with the `dilate` parameter.

Sources:
- [chainer/functions/connection/dilated_convolution_2d.py:4-73]()

## Implementation Details

### Convolution Process and im2col Transformation

Convolution operations in Chainer are implemented using the im2col approach, which transforms the multi-dimensional input into a 2D matrix to efficiently compute the convolution as a matrix multiplication.

```mermaid
graph TD
    subgraph "Forward Pass"
        input["Input: x (n, c_I, h, w)"]
        im2col["im2col Transformation"]
        matmul["Matrix Multiplication"]
        bias["Add Bias (Optional)"]
        output["Output: y (n, c_O, h_O, w_O)"]
    end

    subgraph "Backward Pass"
        gradOutput["Gradient: gy"]
        gradWeight["Compute Weight Gradient"]
        gradInput["Compute Input Gradient"]
        deconv["Deconvolution for Input Gradient"]
        col2im["col2im Transformation"]
        gradBias["Compute Bias Gradient"]
    end

    input --> im2col
    im2col --> matmul
    matmul --> bias
    bias --> output

    gradOutput --> gradWeight
    gradOutput --> deconv
    deconv --> gradInput
    gradOutput --> gradBias
```

The process involves:

1. **im2col Transformation**: Reshapes the input into a matrix where each column is a patch to be convolved
2. **Matrix Multiplication**: Computes the dot product between patches and filters
3. **Reshape**: Reshapes the result into the output tensor

Sources:
- [chainer/functions/connection/convolution_2d.py:161-174]()
- [chainer/functions/connection/convolution_2d.py:244-251]()
- [chainer/utils/conv.py:65-89]()
- [chainer/utils/conv.py:92-124]()

### Backend Implementations

Chainer provides multiple backend implementations for convolution operations:

1. **CPU (NumPy)**: Basic implementation using im2col and NumPy operations
2. **iDeep**: Intel MKL-DNN optimized implementation for CPUs
3. **GPU (CuPy)**: CUDA implementation using im2col and CuPy operations
4. **cuDNN**: Highly optimized implementation using NVIDIA's cuDNN library

The appropriate backend is selected based on:
- Available hardware
- Input/weight data types and shapes
- Configuration settings (e.g., use_cudnn)
- Parameter values (e.g., dilate, groups)

Sources:
- [chainer/functions/connection/convolution_2d.py:139-196]()
- [chainer/functions/connection/convolution_2d.py:198-300]()
- [chainer/functions/connection/convolution_2d.py:122-137]()

### Grouped Convolution

Grouped convolution splits input channels into groups and applies separate filters to each group:

```mermaid
graph TB
    subgraph "Regular Convolution"
        in1["Input Channels (c_I)"] --> conv1["Convolution Filters (c_O × c_I)"]
        conv1 --> out1["Output Channels (c_O)"]
    end
    
    subgraph "Grouped Convolution (G=2)"
        in2a["Input Channels Group 1 (c_I/2)"] --> conv2a["Filters Group 1 (c_O/2 × c_I/2)"]
        in2b["Input Channels Group 2 (c_I/2)"] --> conv2b["Filters Group 2 (c_O/2 × c_I/2)"]
        
        conv2a --> out2a["Output Channels Group 1 (c_O/2)"]
        conv2b --> out2b["Output Channels Group 2 (c_O/2)"]
        
        out2a --> out2["Output Channels (c_O)"]
        out2b --> out2
    end
```

Benefits of grouped convolution:
- Reduced computation cost
- Reduced number of parameters
- Encourages learning separate representations

Sources:
- [chainer/functions/connection/convolution_2d.py:156-157]()
- [chainer/functions/connection/convolution_2d.py:259-282]()

### Output Size Calculation

A key utility function is `get_conv_outsize`, which calculates the output size of a convolution operation:

```python
def get_conv_outsize(size, k, s, p, cover_all=False, d=1):
    """Calculates output size of convolution.
    
    Args:
        size (int): The size of input feature map
        k (int): The size of convolution kernel
        s (int): The size of stride
        p (int): The size of padding
        cover_all (bool): Use cover_all option or not
        d (int): The size of dilation
        
    Returns:
        int: The expected output size of the convolution operation
    """
    dk = k + (k - 1) * (d - 1)
    if cover_all:
        return (size + p * 2 - dk + s - 1) // s + 1
    else:
        return (size + p * 2 - dk) // s + 1
```

Similarly, `get_deconv_outsize` calculates the output size for deconvolution operations.

Sources:
- [chainer/utils/conv.py:7-33]()
- [chainer/utils/conv.py:36-62]()

## Advanced Features

### Automatic Tuning with cuDNN

Convolution operations can use cuDNN's autotuning feature, which selects the most efficient algorithm for the given input shapes and filter configurations. This can significantly improve performance for fixed-size inputs.

To enable autotuning:
```python
with chainer.using_config('autotune', True):
    y = F.convolution_2d(x, W, b)
```

Sources:
- [chainer/functions/connection/convolution_2d.py:569-575]()
- [chainer/functions/connection/convolution_2d.py:290-298]()

### Deterministic Computation

For reproducible results, especially in cuDNN, deterministic algorithms can be enforced:

```python
with chainer.using_config('cudnn_deterministic', True):
    y = F.convolution_2d(x, W, b)
```

This ensures the same result is produced on every execution, at the potential cost of performance.

Sources:
- [chainer/functions/connection/convolution_2d.py:568-570]()
- [chainer/functions/connection/convolution_2d.py:290-298]()

### Memory Layout Optimization

Chainer supports different memory layouts to optimize performance for different backends:

```python
# Using CUDNN_CHANNEL_LAST_X layout for channel-last format (NHWC)
x_layout = memory_layouts.CUDNN_CHANNEL_LAST_X
w_layout = memory_layouts.CUDNN_CHANNEL_LAST_W
y = F.convolution_2d(x, W, b)
```

Sources:
- [chainer/functions/connection/convolution_2d.py:293-298]()
- [chainer/functions/connection/convolution_2d.py:84-98]()

## Backward Computation

Backward computation for convolution involves:

1. **Gradient with respect to input (x)**: Computed using deconvolution
2. **Gradient with respect to weights (W)**: Computed using correlation between input and output gradient
3. **Gradient with respect to bias (b)**: Computed by summing output gradient along appropriate dimensions

```python
def backward(self, indexes, grad_outputs):
    x, W = self.get_retained_inputs()
    gy, = grad_outputs
    
    ret = []
    if 0 in indexes:  # for input gradient
        gx = chainer.functions.deconvolution_2d(
            gy, W, stride=self.stride, pad=self.pad,
            outsize=(xh, xw), dilate=self.dilate, groups=self.groups)
        ret.append(gx)
    if 1 in indexes:  # for weight gradient
        gW, = Convolution2DGradW(self, W.shape, W.dtype, W.layout).apply((x, gy))
        ret.append(gW)
    if 2 in indexes:  # for bias gradient
        gb = chainer.functions.sum(gy, axis=(0, 2, 3))
        ret.append(gb)
    
    return ret
```

Sources:
- [chainer/functions/connection/convolution_2d.py:302-334]()
- [chainer/functions/connection/convolution_2d.py:337-512]()

## Performance Considerations

When using convolution operations in Chainer, consider these performance tips:

1. **Backend Selection**: 
   - Use cuDNN on GPU for best performance 
   - Use iDeep on CPU for Intel hardware acceleration

2. **Memory Layout**:
   - Use channel-last format if it matches your data pipeline
   - Be consistent with layouts throughout your network

3. **Autotuning**:
   - Enable autotuning for fixed-input networks
   - Disable for variable-sized inputs as the tuning overhead may outweigh benefits

4. **Grouped Convolution**:
   - Use to reduce computation and parameter count
   - May not be optimized on older cuDNN versions

5. **Dilated Convolution**:
   - Use to increase receptive field without increasing parameter count
   - May not use cuDNN optimization on versions < 6.0

Sources:
- [chainer/functions/connection/convolution_2d.py:218-231]()
- [chainer/functions/connection/deconvolution_2d.py:205-213]()
- [chainer/functions/connection/convolution_nd.py:69-80]()

## Relationship to Other Components

Convolution operations are fundamental building blocks in neural networks and interact with several other components in Chainer:

```mermaid
graph TD
    subgraph "Core Components"
        variable["Variable"]
        function["FunctionNode"]
        conv["Convolution Operations"]
    end
    
    subgraph "Higher-Level Components"
        links["Convolution Links"]
        chainx["ChainerX Integration"]
        models["Vision Models"]
    end
    
    subgraph "Related Operations"
        pool["Pooling Operations"]
        norm["Normalization Functions"]
        activ["Activation Functions"]
    end
    
    conv -->|"implements"| function
    conv -->|"operates on"| variable
    links -->|"wraps"| conv
    chainx -->|"accelerates"| conv
    models -->|"uses"| links
    conv -->|"often followed by"| pool
    conv -->|"often followed by"| norm
    conv -->|"often followed by"| activ
```

Sources:
- [chainer/functions/connection/convolution_2d.py:36-659]()
- [chainer/functions/connection/deconvolution_2d.py:26-485]()

---

# Page: Pooling Operations

# Pooling Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/functions/pooling/average_pooling_2d.py](chainer/functions/pooling/average_pooling_2d.py)
- [chainer/functions/pooling/average_pooling_nd.py](chainer/functions/pooling/average_pooling_nd.py)
- [chainer/functions/pooling/average_pooling_nd_kernel.py](chainer/functions/pooling/average_pooling_nd_kernel.py)
- [chainer/functions/pooling/max_pooling_nd.py](chainer/functions/pooling/max_pooling_nd.py)
- [chainer/functions/pooling/pooling_2d.py](chainer/functions/pooling/pooling_2d.py)
- [chainer/functions/pooling/pooling_nd.py](chainer/functions/pooling/pooling_nd.py)
- [chainer/functions/pooling/spatial_pyramid_pooling_2d.py](chainer/functions/pooling/spatial_pyramid_pooling_2d.py)
- [chainer/functions/pooling/unpooling_2d.py](chainer/functions/pooling/unpooling_2d.py)
- [chainer/functions/pooling/unpooling_nd.py](chainer/functions/pooling/unpooling_nd.py)
- [chainer/functions/pooling/upsampling_2d.py](chainer/functions/pooling/upsampling_2d.py)
- [tests/chainer_tests/functions_tests/pooling_tests/test_average_pooling_2d.py](tests/chainer_tests/functions_tests/pooling_tests/test_average_pooling_2d.py)
- [tests/chainer_tests/functions_tests/pooling_tests/test_average_pooling_nd.py](tests/chainer_tests/functions_tests/pooling_tests/test_average_pooling_nd.py)
- [tests/chainer_tests/functions_tests/pooling_tests/test_max_pooling_2d.py](tests/chainer_tests/functions_tests/pooling_tests/test_max_pooling_2d.py)
- [tests/chainer_tests/functions_tests/pooling_tests/test_max_pooling_nd.py](tests/chainer_tests/functions_tests/pooling_tests/test_max_pooling_nd.py)
- [tests/chainer_tests/functions_tests/pooling_tests/test_spatial_pyramid_pooling_2d.py](tests/chainer_tests/functions_tests/pooling_tests/test_spatial_pyramid_pooling_2d.py)
- [tests/chainer_tests/functions_tests/pooling_tests/test_unpooling_2d.py](tests/chainer_tests/functions_tests/pooling_tests/test_unpooling_2d.py)
- [tests/chainer_tests/functions_tests/pooling_tests/test_unpooling_nd.py](tests/chainer_tests/functions_tests/pooling_tests/test_unpooling_nd.py)
- [tests/chainer_tests/functions_tests/pooling_tests/test_upsampling_2d.py](tests/chainer_tests/functions_tests/pooling_tests/test_upsampling_2d.py)

</details>



This page documents the pooling operations implemented in Chainer. Pooling operations are fundamental in neural networks for downsampling feature maps, reducing dimensionality, and providing translation invariance. They help to reduce computation and control overfitting while preserving essential features.

## Overview of Pooling in Chainer

Chainer provides the following pooling operations:

1. Max Pooling - Selects the maximum value from each window 
2. Average Pooling - Computes the average of all values in each window
3. Unpooling - Inverse operation of pooling to restore spatial dimensions
4. Spatial Pyramid Pooling - Multi-scale pooling for fixed-length output

All pooling operations support N-dimensional inputs with configurable kernel size, stride, and padding parameters.

```mermaid
graph TD
    subgraph "Pooling Operations"
        A["pooling_nd._PoolingND"] --> B["MaxPoolingND"]
        A --> C["AveragePoolingND"]
        D["pooling_2d.Pooling2D"] --> E["AveragePooling2D"]
        
        F["UnpoolingND"] 
        G["Unpooling2D"]
        H["Upsampling2D"]
        I["SpatialPyramidPooling2D"]
    end
    
    subgraph "Public Functions"
        B -.-> J["max_pooling_nd()"]
        B -.-> K["max_pooling_1d()"]
        B -.-> L["max_pooling_2d()"]
        B -.-> M["max_pooling_3d()"]
        
        C -.-> N["average_pooling_nd()"]
        C -.-> O["average_pooling_1d()"]
        E -.-> P["average_pooling_2d()"]
        C -.-> Q["average_pooling_3d()"]
        
        F -.-> R["unpooling_nd()"]
        F -.-> S["unpooling_1d()"]
        G -.-> T["unpooling_2d()"]
        F -.-> U["unpooling_3d()"]
        
        H -.-> V["upsampling_2d()"]
        I -.-> W["spatial_pyramid_pooling_2d()"]
    end
```

Sources: 
- [chainer/functions/pooling/max_pooling_nd.py]()
- [chainer/functions/pooling/average_pooling_nd.py]()
- [chainer/functions/pooling/pooling_nd.py]()
- [chainer/functions/pooling/pooling_2d.py]()

## Base Pooling Classes

Chainer implements two primary base classes for pooling operations:

### _PoolingND

The `_PoolingND` class in `pooling_nd.py` serves as the base class for N-dimensional pooling operations. It handles the core functionality for forward and backward propagation in pooling operations, including CUDA support via cuDNN.

Key features:
- Supports N-dimensional pooling with configurable kernel size, stride, and padding
- Handles both CPU and GPU execution paths
- Integrates with cuDNN for optimized GPU performance

Sources:
- [chainer/functions/pooling/pooling_nd.py:14-62]()

### Pooling2D

The `Pooling2D` class in `pooling_2d.py` is specialized for 2D pooling operations. It inherits from `function_node.FunctionNode` and provides the base functionality for 2D pooling.

Key features:
- Optimized for 2D pooling (commonly used in image processing)
- GPU acceleration through cuDNN
- Handles configuration of kernel size, stride, and padding in 2D

Sources:
- [chainer/functions/pooling/pooling_2d.py:17-75]()

## Max Pooling

Max pooling selects the maximum value from each window of the input tensor, effectively downsampling the input while preserving the most significant features.

```mermaid
graph TD
    subgraph "Max Pooling Process"
        I["Input Tensor"] --> F["Forward Computation"]
        F --> O["Output Tensor"]
        O --> B["Backward Computation"]
        B --> G["Gradient for Input"]
        
        subgraph "Forward Path"
            F --> MF["MaxPoolingND.forward_cpu/gpu"]
            MF --> CP["Apply max operation to each window"]
            CP --> ST["Store indices of maximum values"]
        end
        
        subgraph "Backward Path"
            B --> MB["MaxPoolingNDGrad"]
            MB --> GP["Gradients flow only to max positions"]
            GP --> RP["Reuse saved indices"]
        end
    end
```

### Implementation Details

Max pooling in Chainer is implemented through the following classes and functions:

1. **MaxPoolingND** class: Implements N-dimensional max pooling
   - Extends `pooling_nd._PoolingND`
   - Stores indices of maximum values for backward pass
   - Supports both CPU and GPU implementations

2. Public functions:
   - `max_pooling_nd(x, ksize, stride=None, pad=0, cover_all=True, return_indices=False)`
   - `max_pooling_1d(x, ksize, stride=None, pad=0, cover_all=True, return_indices=False)`
   - `max_pooling_2d(x, ksize, stride=None, pad=0, cover_all=True, return_indices=False)`
   - `max_pooling_3d(x, ksize, stride=None, pad=0, cover_all=True, return_indices=False)`

### Parameters

- **x**: Input variable (`chainer.Variable`)
- **ksize**: Size of pooling window (int or tuple of ints)
- **stride**: Stride of pooling application (int, tuple of ints, or None)
- **pad**: Spatial padding width (int or tuple of ints)
- **cover_all**: If True, all spatial locations are pooled into some output pixels
- **return_indices**: If True, pooling indices are returned for use with upsampling

### Return Value

- Without `return_indices=True`: Returns the output variable after max pooling
- With `return_indices=True`: Returns a tuple of (output variable, pooling indices)

Sources:
- [chainer/functions/pooling/max_pooling_nd.py:22-430]()
- [tests/chainer_tests/functions_tests/pooling_tests/test_max_pooling_nd.py]()
- [tests/chainer_tests/functions_tests/pooling_tests/test_max_pooling_2d.py]()

## Average Pooling

Average pooling computes the average value of each window in the input tensor, providing a smoother downsampling compared to max pooling.

```mermaid
graph TD
    subgraph "Average Pooling Process"
        I["Input Tensor"] --> F["Forward Computation"]
        F --> O["Output Tensor"]
        O --> B["Backward Computation"]
        B --> G["Gradient for Input"]
        
        subgraph "Forward Path"
            F --> AF["AveragePoolingND.forward_cpu/gpu"]
            AF --> CP["Compute average for each window"]
        end
        
        subgraph "Backward Path"
            B --> AB["AveragePoolingNDGrad"]
            AB --> GP["Distribute gradient evenly"]
            GP --> DI["Division by window size"]
        end
    end
```

### Implementation Details

Average pooling in Chainer is implemented through:

1. **AveragePoolingND** class: Implements N-dimensional average pooling
   - Extends `pooling_nd._PoolingND`
   - Supports padding value configuration
   - Handles both CPU and GPU implementations

2. **AveragePooling2D** class: Specialized for 2D average pooling
   - Extends `pooling_2d.Pooling2D`
   - Optimized for 2D operations

3. Public functions:
   - `average_pooling_nd(x, ksize, stride=None, pad=0, pad_value=0)`
   - `average_pooling_1d(x, ksize, stride=None, pad=0, pad_value=0)`
   - `average_pooling_2d(x, ksize, stride=None, pad=0)`
   - `average_pooling_3d(x, ksize, stride=None, pad=0, pad_value=0)`

### Parameters

- **x**: Input variable (`chainer.Variable`)
- **ksize**: Size of pooling window (int or tuple of ints)
- **stride**: Stride of pooling application (int, tuple of ints, or None)
- **pad**: Spatial padding width (int or tuple of ints)
- **pad_value**: Value to fill padded regions (0 or None)
  - If 0, padded values are counted as zeros in average calculation
  - If None, padded regions are excluded from the average

### Key Difference from Max Pooling

Unlike max pooling, average pooling:
- Does not support `cover_all` mode
- Has an additional `pad_value` parameter for handling padded values
- Distributes gradients evenly to all elements in the window during backpropagation

Sources:
- [chainer/functions/pooling/average_pooling_nd.py:35-303]()
- [chainer/functions/pooling/average_pooling_2d.py:14-227]()
- [tests/chainer_tests/functions_tests/pooling_tests/test_average_pooling_nd.py]()
- [tests/chainer_tests/functions_tests/pooling_tests/test_average_pooling_2d.py]()

## Unpooling Operations

Unpooling operations are inverse operations to pooling, designed to increase spatial dimensions. Chainer provides two types of unpooling: standard unpooling and upsampling.

### Standard Unpooling

Unpooling spreads input values to larger spatial dimensions without computing inner products (unlike deconvolution).

```mermaid
graph TD
    subgraph "Unpooling Operation"
        I["Input Tensor"] --> F["Forward Computation"]
        F --> O["Output Tensor"]
        
        subgraph "Forward Path"
            F --> UF["UnpoolingND.forward"]
            UF --> TI["Tile input values"]
            TI --> C2I["col2im operation"]
        end
        
        subgraph "Backward Path"
            O --> B["Backward Computation"]
            B --> UB["UnpoolingNDGrad"]
            UB --> I2C["im2col operation"]
            I2C --> S["Sum along window dimensions"]
        end
    end
```

#### Implementation Details

Unpooling is implemented through:

1. **UnpoolingND** class: Implements N-dimensional unpooling
   - Extends `pooling_nd._PoolingND`
   - Supports configurable output size

2. **Unpooling2D** class: Specialized for 2D unpooling
   - Extends `pooling_2d.Pooling2D`
   - Optimized for 2D operations

3. Public functions:
   - `unpooling_nd(x, ksize, stride=None, pad=0, outsize=None, cover_all=True)`
   - `unpooling_1d(x, ksize, stride=None, pad=0, outsize=None, cover_all=True)`
   - `unpooling_2d(x, ksize, stride=None, pad=0, outsize=None, cover_all=True)`
   - `unpooling_3d(x, ksize, stride=None, pad=0, outsize=None, cover_all=True)`

### Upsampling

Upsampling is a specialized form of unpooling that uses indices from a previous max pooling operation to restore the original spatial positions of maximum values.

```mermaid
graph TD
    subgraph "Upsampling2D Process"
        I["Input Tensor"] --> F["Forward Computation"]
        IDX["Pooling Indices"] --> F
        F --> O["Output Tensor"]
        
        subgraph "Forward Path"
            F --> UF["Upsampling2D.forward_cpu/gpu"]
            UF --> C2I["col2im operation"]
            UF --> PI["Place values at index positions"]
        end
    end
```

#### Implementation

Upsampling is implemented through:

1. **Upsampling2D** class: Implements 2D upsampling using pooling indices
   - Requires indices from a previous max pooling operation
   - Restores values only at the positions indicated by the indices

2. Public function:
   - `upsampling_2d(x, indexes, ksize, stride=None, pad=0, outsize=None, cover_all=True)`

#### Parameters

- **x**: Input variable
- **indexes**: Index array returned from max_pooling_2d with `return_indices=True`
- **ksize**: Size of pooling window
- **stride**: Stride of pooling application
- **pad**: Spatial padding width
- **outsize**: Expected output size (height, width)
- **cover_all**: Should match the cover_all option used in the max pooling operation

Sources:
- [chainer/functions/pooling/unpooling_nd.py:12-186]()
- [chainer/functions/pooling/unpooling_2d.py:16-173]()
- [chainer/functions/pooling/upsampling_2d.py:10-246]()
- [tests/chainer_tests/functions_tests/pooling_tests/test_unpooling_nd.py]()
- [tests/chainer_tests/functions_tests/pooling_tests/test_unpooling_2d.py]()
- [tests/chainer_tests/functions_tests/pooling_tests/test_upsampling_2d.py]()

## Spatial Pyramid Pooling

Spatial Pyramid Pooling (SPP) is a pooling method that produces a fixed-length output regardless of the input feature map size. It performs pooling at different scales and concatenates the results.

```mermaid
graph TD
    subgraph "Spatial Pyramid Pooling 2D"
        I["Input Tensor"] --> SP["spatial_pyramid_pooling_2d"]
        SP --> C["Concatenate Results"]
        C --> O["Fixed-length Output"]
        
        subgraph "Multi-scale Pooling"
            SP --> P1["Level 1 Pooling"]
            SP --> P2["Level 2 Pooling"]
            SP --> P3["Level 3 Pooling"]
            
            P1 --> B1["1×1 bins"]
            P2 --> B2["2×2 bins"]
            P3 --> B3["4×4 bins"]
            
            B1 --> R1["Reshape"]
            B2 --> R2["Reshape"]
            B3 --> R3["Reshape"]
            
            R1 --> C
            R2 --> C
            R3 --> C
        end
    end
```

### Implementation Details

Spatial Pyramid Pooling is implemented as a function:

- `spatial_pyramid_pooling_2d(x, pyramid_height, pooling=None)`

### Parameters

- **x**: Input variable (batch_size, channels, height, width)
- **pyramid_height**: Number of pyramid levels (determines number of bin levels)
- **pooling**: Currently only 'max' is supported

### How It Works

1. For each pyramid level i, the number of bins is calculated as 2^i
2. Appropriate kernel size and padding are calculated for each level
3. Pooling operation (max pooling) is applied at each level
4. Results are flattened and concatenated to produce a fixed-length vector

The output shape will be (batchsize, channels × sum(2^(2×level)), 1, 1), ensuring a consistent output size regardless of input dimensions.

Sources:
- [chainer/functions/pooling/spatial_pyramid_pooling_2d.py:8-78]()
- [tests/chainer_tests/functions_tests/pooling_tests/test_spatial_pyramid_pooling_2d.py]()

## Comparison of Pooling Operations

| Operation | Function | Purpose | Key Features |
|-----------|----------|---------|-------------|
| Max Pooling | `max_pooling_nd` | Extract strongest features | Preserves maximum value in each window; supports returning indices |
| Average Pooling | `average_pooling_nd` | Smooth feature representation | Averages all values in each window; supports custom padding treatment |
| Unpooling | `unpooling_nd` | Upsample feature maps | Spreads input values to larger spatial dimensions |
| Upsampling | `upsampling_2d` | Precise upsampling | Uses max pooling indices for precise feature location restoration |
| Spatial Pyramid Pooling | `spatial_pyramid_pooling_2d` | Fixed-length representation | Multi-scale pooling for variable-sized inputs |

## Backend Support and Optimizations

Chainer's pooling operations support multiple backends:

1. **CPU** implementation using NumPy
2. **GPU** implementation using CuPy
3. **Intel MKL-DNN** (iDeep) for optimized CPU performance
4. **CUDA cuDNN** for optimized GPU performance
5. **ChainerX** for better performance and memory efficiency

The implementation automatically selects the appropriate backend based on the input array type and available hardware acceleration.

### Notable Optimizations

- **cuDNN integration**: For 2D and 3D pooling operations, Chainer uses cuDNN when available
- **Intel MKL-DNN**: Used for 2D pooling operations on CPU when available
- **Double backward support**: All pooling operations support double backward propagation for advanced optimization techniques

Sources:
- [chainer/functions/pooling/max_pooling_nd.py:122-164]()
- [chainer/functions/pooling/average_pooling_nd.py:128-180]()
- [chainer/functions/pooling/average_pooling_2d.py:56-100]()
- [tests/chainer_tests/functions_tests/pooling_tests/test_max_pooling_nd.py:102-145]()

---

# Page: Normalization Functions

# Normalization Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/functions/normalization/batch_normalization.py](chainer/functions/normalization/batch_normalization.py)
- [chainer/functions/normalization/batch_renormalization.py](chainer/functions/normalization/batch_renormalization.py)
- [chainer/links/normalization/batch_normalization.py](chainer/links/normalization/batch_normalization.py)
- [chainer/links/normalization/batch_renormalization.py](chainer/links/normalization/batch_renormalization.py)
- [chainer/memory_layouts.py](chainer/memory_layouts.py)
- [tests/chainer_tests/functions_tests/normalization_tests/test_batch_normalization.py](tests/chainer_tests/functions_tests/normalization_tests/test_batch_normalization.py)
- [tests/chainer_tests/functions_tests/normalization_tests/test_batch_renormalization.py](tests/chainer_tests/functions_tests/normalization_tests/test_batch_renormalization.py)
- [tests/chainer_tests/links_tests/normalization_tests/test_batch_normalization.py](tests/chainer_tests/links_tests/normalization_tests/test_batch_normalization.py)
- [tests/chainer_tests/links_tests/normalization_tests/test_batch_renormalization.py](tests/chainer_tests/links_tests/normalization_tests/test_batch_renormalization.py)

</details>



This document details the normalization functions available in Chainer, focusing on batch normalization and its variants. These functions help stabilize and accelerate neural network training by normalizing layer inputs.

## Overview of Normalization in Chainer

Normalization functions play a crucial role in deep neural networks, helping to reduce internal covariate shift and enabling smoother training dynamics. Chainer provides implementations of these techniques both as functions (in the `functions` module) and as reusable layers (in the `links` module).

```mermaid
graph TB
    subgraph "Normalization Functions"
        BN["BatchNormalization"]
        BRN["BatchRenormalization"]
        FBN["FixedBatchNormalization"]
    end
    
    subgraph "Implementation Types"
        FUNC["Functions<br>(One-time operations)"]
        LINK["Links<br>(Reusable layers with<br>learnable parameters)"]
    end
    
    BN --> FUNC
    BN --> LINK
    BRN --> FUNC
    BRN --> LINK
    FBN --> FUNC
```

Sources:
- [chainer/functions/normalization/batch_normalization.py:294-468]()
- [chainer/functions/normalization/batch_renormalization.py:19-162]()
- [chainer/links/normalization/batch_normalization.py:14-362]() 
- [chainer/links/normalization/batch_renormalization.py:8-89]()

## Batch Normalization

Batch normalization normalizes layer inputs by subtracting the batch mean and dividing by the batch standard deviation, followed by learned scaling and shifting operations. This technique was introduced by Ioffe and Szegedy in 2015 and has become a standard component in many neural network architectures.

### Core Implementation

```mermaid
graph TD
    subgraph "Batch Normalization Components"
        BNFUNC["BatchNormalization<br>FunctionNode"]
        BNGRAD["BatchNormalizationGrad<br>FunctionNode"]
        FBNFUNC["FixedBatchNormalization<br>FunctionNode"]
        FBNGRAD["FixedBatchNormalizationGrad<br>FunctionNode"]
        IMPL["_BatchNormalizationImpl<br>(Base Class)"]
        GENIMPL["GeneralBatchNormalizationImpl"]
        IDEEPIMPL["_IDeepBatchNormalizationImpl"]
        CUDNNIMPL["_CudnnBatchNormalizationImpl"]
    end
    
    BNFUNC --> BNGRAD
    FBNFUNC --> FBNGRAD
    IMPL --> GENIMPL
    IMPL --> IDEEPIMPL
    IMPL --> CUDNNIMPL
    
    BNFUNC -- "uses" --> IMPL
```

Sources:
- [chainer/functions/normalization/batch_normalization.py:19-28]()
- [chainer/functions/normalization/batch_normalization.py:30-136]()
- [chainer/functions/normalization/batch_normalization.py:138-207]()
- [chainer/functions/normalization/batch_normalization.py:210-256]()
- [chainer/functions/normalization/batch_normalization.py:294-468]()
- [chainer/functions/normalization/batch_normalization.py:471-552]()
- [chainer/functions/normalization/batch_normalization.py:555-779]()
- [chainer/functions/normalization/batch_normalization.py:692-779]()

### Function vs Link Implementation

Chainer provides batch normalization as both a function and a link:

1. **Function Implementation** (`functions.batch_normalization`):
   - Performs the normalization computation for a single forward/backward pass
   - Requires explicitly passing parameters like running mean and variance
   - Defined in [chainer/functions/normalization/batch_normalization.py:878-955]()

2. **Link Implementation** (`links.BatchNormalization`):
   - Wraps the function and maintains learnable parameters and running statistics
   - Provides a higher-level interface for building networks
   - Handles different modes (training, fine-tuning, testing)
   - Defined in [chainer/links/normalization/batch_normalization.py:14-362]()

### Operation Modes

The `BatchNormalization` link operates in three modes:

```mermaid
graph TD
    subgraph "BatchNormalization Modes"
        TRAINING["Training Mode<br>(chainer.config.train=True,<br>finetune=False)"]
        FINETUNE["Fine-tuning Mode<br>(chainer.config.train=True,<br>finetune=True)"]
        TESTING["Testing Mode<br>(chainer.config.train=False)"]
    end
    
    TRAINING -- "Updates running stats<br>with batch stats" --> RUNNING["Running Mean/Var"]
    FINETUNE -- "Updates running stats<br>for population statistics" --> RUNNING
    TESTING -- "Uses fixed stats" --> RUNNING
    
    TRAINING -. "Uses" .-> BATCH["Batch Statistics"]
    FINETUNE -. "Uses" .-> BATCH
    TESTING -. "Uses" .-> RUNNING
```

Sources:
- [chainer/links/normalization/batch_normalization.py:16-96]()
- [chainer/links/normalization/batch_normalization.py:284-352]()

### Algorithm

The batch normalization algorithm works as follows:

1. **During training**:
   - Compute mean and variance of the input across the specified axes
   - Normalize inputs using these batch statistics
   - Scale and shift using learnable parameters gamma and beta
   - Update running statistics for inference time

2. **During inference**:
   - Use pre-computed running statistics to normalize inputs
   - Scale and shift using learnable parameters gamma and beta

The forward pass for batch normalization is defined by the following equations:

```
x_hat = (x - mean) / sqrt(var + eps)
y = gamma * x_hat + beta
```

Where:
- `x` is the input tensor
- `mean` and `var` are batch or running statistics
- `gamma` and `beta` are learnable parameters
- `eps` is a small constant added for numerical stability

Sources:
- [chainer/functions/normalization/batch_normalization.py:30-136]()
- [chainer/functions/normalization/batch_normalization.py:854-870]()
- [chainer/links/normalization/batch_normalization.py:284-352]()

### Device Optimizations

Chainer implements multiple optimized versions of batch normalization:

1. **General Implementation**: Works on all devices
   - Defined in [chainer/functions/normalization/batch_normalization.py:30-136]()

2. **Intel MKL-DNN (iDeep) Implementation**: Optimized for CPUs with Intel MKL
   - Defined in [chainer/functions/normalization/batch_normalization.py:138-207]()

3. **NVIDIA cuDNN Implementation**: Optimized for GPUs using cuDNN
   - Defined in [chainer/functions/normalization/batch_normalization.py:210-256]()

The appropriate implementation is selected at runtime based on the device and available libraries.

```mermaid
graph LR
    INPUT["Input Array"] --> SEL["Implementation Selector"]
    SEL -- "CPU" --> GEN["GeneralBatchNormalizationImpl"]
    SEL -- "CPU + Intel MKL" --> IDEEP["_IDeepBatchNormalizationImpl"]
    SEL -- "GPU + cuDNN" --> CUDNN["_CudnnBatchNormalizationImpl"]
    
    GEN --> OUT["Normalized Output"]
    IDEEP --> OUT
    CUDNN --> OUT
```

Sources:
- [chainer/functions/normalization/batch_normalization.py:278-291]()
- [chainer/functions/normalization/batch_normalization.py:782-824]()

### Usage Example

Here's how to use the BatchNormalization link:

```python
# For convolutional networks (NCHW format)
bn = chainer.links.BatchNormalization(n_channels)

# For input with shape (batch_size, n_channels, height, width)
y = bn(x)  # Normalizes across batch and spatial dimensions

# For networks with different dimensions
bn = chainer.links.BatchNormalization(size=(features,))
# or
bn = chainer.links.BatchNormalization(axis=(0,))  # specify normalization axis
```

The BatchNormalization link automatically handles the distinction between training and inference modes based on `chainer.config.train`.

Sources:
- [chainer/links/normalization/batch_normalization.py:98-189]()

## Batch Renormalization

Batch renormalization extends batch normalization to ensure consistent training and inference behavior by limiting the difference between batch statistics and running statistics.

### Core Implementation

Batch renormalization introduces two additional parameters:

1. `rmax`: Maximum allowed correction of variance
2. `dmax`: Maximum allowed correction of mean

These parameters limit how much the batch statistics can differ from the running statistics, helping to ensure that the behavior during training and inference remains consistent.

```mermaid
graph TD
    subgraph "Batch Renormalization"
        BRNFUNC["BatchRenormalizationFunction"]
        BRNLINK["BatchRenormalization Link"]
        BN["BatchNormalization Link"]
    end
    
    BRNLINK -- "extends" --> BN
    BRNFUNC -- "used by" --> BRNLINK
    
    subgraph "Additional Parameters"
        RMAX["rmax parameter<br>(variance correction limit)"]
        DMAX["dmax parameter<br>(mean correction limit)"]
    end
    
    BRNFUNC -- "uses" --> RMAX
    BRNFUNC -- "uses" --> DMAX
```

Sources:
- [chainer/functions/normalization/batch_renormalization.py:19-162]()
- [chainer/links/normalization/batch_renormalization.py:8-89]()

### Algorithm

The batch renormalization algorithm extends batch normalization as follows:

1. Compute the mean and variance across the specified axes
2. Compute correction factors:
   ```
   r = clip(std_batch / running_std, 1/rmax, rmax)
   d = clip((mean_batch - running_mean) / running_std, -dmax, dmax)
   ```
3. Apply the normalization with correction:
   ```
   x_hat = (x - mean_batch) / std_batch
   x_hat_renorm = x_hat * r + d
   y = gamma * x_hat_renorm + beta
   ```
4. Update running statistics as in standard batch normalization

During inference, batch renormalization behaves exactly like standard batch normalization.

Sources:
- [chainer/functions/normalization/batch_renormalization.py:65-127]()
- [chainer/links/normalization/batch_renormalization.py:41-89]()

### Usage Example

```python
# Create a batch renormalization layer
brn = chainer.links.BatchRenormalization(
    size=n_channels,  # Number of channels/features
    rmax=3,           # Maximum allowed correction of variance
    dmax=5            # Maximum allowed correction of mean
)

# Apply the layer
y = brn(x)
```

Like the standard BatchNormalization link, BatchRenormalization automatically handles the distinction between training and inference modes.

Sources:
- [chainer/links/normalization/batch_renormalization.py:8-89]()
- [tests/chainer_tests/links_tests/normalization_tests/test_batch_renormalization.py:30-115]()

## Implementation Details

### Axis Parameter

Batch normalization can normalize over different axes depending on the input structure:

```python
# Normalize across batch dimension (axis=0)
bn = chainer.links.BatchNormalization(axis=0)

# Normalize across batch and spatial dimensions (axis=(0,2,3))
bn = chainer.links.BatchNormalization(axis=(0,2,3))
```

If `axis` is not specified, it defaults to normalization over all dimensions except for the channel dimension (typically axis=1 for standard NCHW format).

Sources:
- [chainer/functions/normalization/batch_normalization.py:265-275]()
- [chainer/links/normalization/batch_normalization.py:52-69]()
- [chainer/links/normalization/batch_normalization.py:162-189]()

### Running Statistics

The BatchNormalization link maintains running statistics (mean and variance) that are updated during training and used during inference:

```python
# Access running statistics
mean = bn.avg_mean  # Running mean
var = bn.avg_var    # Running variance

# Reset population count for fine-tuning
bn.start_finetuning()
```

The statistics are updated using the exponential moving average with a configurable decay rate:

```
running_mean = decay * running_mean + (1 - decay) * batch_mean
running_var = decay * running_var + (1 - decay) * batch_var * adjust
```

Where `adjust` is a factor to convert from biased to unbiased variance.

Sources:
- [chainer/functions/normalization/batch_normalization.py:49-81]()
- [chainer/links/normalization/batch_normalization.py:206-238]()
- [chainer/links/normalization/batch_normalization.py:354-362]()

## Summary

Chainer provides comprehensive implementations of normalization functions, with batch normalization and batch renormalization being the primary offerings. These implementations are highly optimized for different devices and provide flexible configuration options for various use cases.

When building neural networks with Chainer, it's recommended to use the link implementations (`links.BatchNormalization` and `links.BatchRenormalization`) rather than the function implementations directly, as they provide a more convenient interface and handle the management of learnable parameters and running statistics.

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/functions/array/select_item.py](chainer/functions/array/select_item.py)
- [chainer/functions/array/separate.py](chainer/functions/array/separate.py)
- [chainer/functions/connection/bilinear.py](chainer/functions/connection/bilinear.py)
- [chainer/functions/connection/embed_id.py](chainer/functions/connection/embed_id.py)
- [chainer/functions/connection/linear.py](chainer/functions/connection/linear.py)
- [chainer/functions/loss/ctc.py](chainer/functions/loss/ctc.py)
- [chainer/functions/loss/negative_sampling.py](chainer/functions/loss/negative_sampling.py)
- [chainer/functions/loss/sigmoid_cross_entropy.py](chainer/functions/loss/sigmoid_cross_entropy.py)
- [chainer/functions/loss/softmax_cross_entropy.py](chainer/functions/loss/softmax_cross_entropy.py)
- [chainer/links/loss/black_out.py](chainer/links/loss/black_out.py)
- [chainer/links/loss/hierarchical_softmax.py](chainer/links/loss/hierarchical_softmax.py)
- [chainer/links/loss/negative_sampling.py](chainer/links/loss/negative_sampling.py)
- [tests/chainer_tests/functions_tests/array_tests/test_select_item.py](tests/chainer_tests/functions_tests/array_tests/test_select_item.py)
- [tests/chainer_tests/functions_tests/array_tests/test_separate.py](tests/chainer_tests/functions_tests/array_tests/test_separate.py)
- [tests/chainer_tests/functions_tests/connection_tests/test_embed_id.py](tests/chainer_tests/functions_tests/connection_tests/test_embed_id.py)
- [tests/chainer_tests/functions_tests/connection_tests/test_linear.py](tests/chainer_tests/functions_tests/connection_tests/test_linear.py)
- [tests/chainer_tests/functions_tests/loss_tests/test_ctc.py](tests/chainer_tests/functions_tests/loss_tests/test_ctc.py)
- [tests/chainer_tests/functions_tests/loss_tests/test_negative_sampling.py](tests/chainer_tests/functions_tests/loss_tests/test_negative_sampling.py)
- [tests/chainer_tests/functions_tests/loss_tests/test_sigmoid_cross_entropy.py](tests/chainer_tests/functions_tests/loss_tests/test_sigmoid_cross_entropy.py)
- [tests/chainer_tests/functions_tests/loss_tests/test_softmax_cross_entropy.py](tests/chainer_tests/functions_tests/loss_tests/test_softmax_cross_entropy.py)
- [tests/chainer_tests/links_tests/loss_tests/test_negative_sampling.py](tests/chainer_tests/links_tests/loss_tests/test_negative_sampling.py)

</details>



This page documents the loss functions available in Chainer and how they are used to train neural networks. Loss functions define the optimization objective for neural networks, calculating the error between predicted outputs and target values. These loss functions are integrated into Chainer's computation graph to enable automatic differentiation and gradient-based optimization.

## Overview

Loss functions in Chainer are implemented as operations on Variables that calculate a scalar value representing the difference between model predictions and target labels. These functions serve as the optimization target during training and are essential for guiding the learning process.

```mermaid
graph TD
    subgraph "Loss Function Architecture"
        A["function_node.FunctionNode"] --> B["SoftmaxCrossEntropy"]
        A --> C["SigmoidCrossEntropy"]
        A --> D["ConnectionistTemporalClassification"]
        A --> E["NegativeSampling"]
        
        B --> F["softmax_cross_entropy()"]
        C --> G["sigmoid_cross_entropy()"]
        D --> H["connectionist_temporal_classification()"]
        E --> I["negative_sampling()"]
    end
    
    subgraph "Common Functionality"
        J["Reduction methods (mean/sum/no)"]
        K["Class weighting"]
        L["Label ignoring"]
        M["Double backward support"]
        
        J --> B
        J --> C
        J --> D
        J --> E
        K --> B
        L --> B
        L --> C
        M --> B
    end
```

Sources: [chainer/functions/loss/softmax_cross_entropy.py:62-93](), [chainer/functions/loss/sigmoid_cross_entropy.py:9-22](), [chainer/functions/loss/ctc.py:100-121](), [chainer/functions/loss/negative_sampling.py:19-33]()

## Classification Losses

### Softmax Cross Entropy

The softmax cross entropy loss combines softmax activation with cross entropy loss and is the most common loss function for multi-class classification problems.

```python
loss = F.softmax_cross_entropy(
    x, t, normalize=True, cache_score=True, class_weight=None,
    ignore_label=-1, reduce='mean', enable_double_backprop=False,
    soft_target_loss='cross-entropy')
```

Key features:
- `normalize`: Controls normalization of the loss across instances
- `class_weight`: Assigns different weights to classes (useful for imbalanced datasets)
- `ignore_label`: Specifies a label value to be ignored in the loss computation
- `reduce`: Determines how to reduce the loss over the batch ('mean', 'no')
- `enable_double_backprop`: Enables computation of higher-order derivatives
- `soft_target_loss`: Supports soft target inputs using 'cross-entropy' or 'kl-divergence'

The implementation handles both hard labels (integer classes) and soft labels (probability distributions), with optimized computation for both CPU and GPU.

Sources: [chainer/functions/loss/softmax_cross_entropy.py:447-561]()

### Sigmoid Cross Entropy

The sigmoid cross entropy loss is used for multi-label classification where classes are not mutually exclusive.

```python
loss = F.sigmoid_cross_entropy(x, t, normalize=True, reduce='mean')
```

Key features:
- Applies sigmoid to logits before computing binary cross entropy
- Supports multi-label classification (multiple correct classes per sample)
- Ignores labels with value `-1`
- Uses stable computation to avoid numerical issues

Sources: [chainer/functions/loss/sigmoid_cross_entropy.py:113-174]()

## Sequence Labeling Losses

### Connectionist Temporal Classification (CTC)

CTC is designed for sequence-to-sequence tasks without explicit alignment between inputs and targets, such as speech recognition, OCR, or handwriting recognition.

```python
loss = F.connectionist_temporal_classification(
    x, t, blank_symbol, input_length=None, label_length=None, reduce='mean')
```

Key features:
- Computes alignment probabilities using dynamic programming
- Includes a blank symbol for modeling transitions
- Handles variable-length sequences efficiently
- Uses log-domain computation for numerical stability

Sources: [chainer/functions/loss/ctc.py:324-415]()

## Word Embedding Losses

### Negative Sampling

Negative sampling is used in natural language processing for efficiently training word embeddings with large vocabularies.

```mermaid
graph TD
    subgraph "Negative Sampling Process"
        A["Input embeddings (x)"] --> B["Compute similarity<br>with positive example"]
        A --> C["Compute similarity<br>with negative samples"]
        D["Target index (t)"] --> B
        E["Sampling function"] --> F["Generate negative samples"]
        F --> C
        B --> G["Optimize positive samples<br>to have high similarity"]
        C --> H["Optimize negative samples<br>to have low similarity"]
        G --> I["Combined loss"]
        H --> I
    end
```

Implementation:
```python
loss = F.negative_sampling(
    x, t, W, sampler, sample_size, reduce='sum', return_samples=False)
```

Key features:
- Samples negative examples to approximate the full softmax computation
- Significantly reduces computation for large vocabularies
- Based on the paper "Distributed Representations of Words and Phrases and their Compositionality"
- Provides both function and link implementations

Sources: [chainer/functions/loss/negative_sampling.py:332-420](), [chainer/links/loss/negative_sampling.py:11-86]()

## Common Options and Patterns

Most loss functions in Chainer support these common options:

| Option | Description | Typical Values |
|--------|-------------|----------------|
| `reduce` | How to reduce the loss across batch | 'mean', 'sum', 'no' |
| `normalize` | Whether to normalize loss by count | True, False |
| `ignore_label` | Label value to ignore | -1 or custom value |
| `class_weight` | Weights for different classes | numpy array |

The loss functions are implemented following a consistent pattern:
1. A function node class (e.g., `SoftmaxCrossEntropy`) that extends `function_node.FunctionNode`
2. Forward and backward methods for CPU and GPU computation
3. A public function (e.g., `softmax_cross_entropy()`) that creates and applies the function node

Sources: [chainer/functions/loss/softmax_cross_entropy.py:32-37](), [chainer/functions/loss/sigmoid_cross_entropy.py:15-21](), [chainer/functions/loss/ctc.py:116-120](), [chainer/functions/loss/negative_sampling.py:25-32]()

## Implementation Details

### Computation Flow

```mermaid
graph LR
    subgraph "Loss Function Computation"
        A["Forward Pass<br>(compute loss)"] --> B["Store Intermediate<br>Values for Backward"]
        B --> C["Return Loss<br>Value Variable"]
        C --> D["Backward Pass<br>(compute gradients)"]
        D --> E["Update Model<br>Parameters"]
    end
```

Key implementation strategies:
- Use of stable computation methods like log-sum-exp trick
- Specialized CUDA kernels for GPU computation
- Caching intermediate computations for efficient backward pass
- Support for multiple reduction strategies
- Handling edge cases like ignored labels and class weighting

Sources: [chainer/functions/loss/softmax_cross_entropy.py:138-179](), [chainer/functions/loss/softmax_cross_entropy.py:182-246](), [chainer/functions/loss/sigmoid_cross_entropy.py:34-59]()

### Double Backward Support

Most loss functions support double backward computations, which are useful for:
- Second-order optimization methods
- Meta-learning approaches
- Certain types of neural architecture search

The implementation typically provides specialized implementations for double backward to ensure both efficiency and numerical stability.

Sources: [chainer/functions/loss/softmax_cross_entropy.py:390-444](), [chainer/functions/loss/sigmoid_cross_entropy.py:96-110]()

## Usage Examples

### Basic Classification with Softmax Cross Entropy

```python
# Multi-class classification
y = model(x)  # Model output logits
loss = F.softmax_cross_entropy(y, t)
loss.backward()  # Compute gradients
optimizer.update()  # Update parameters
```

### Multi-label Classification with Sigmoid Cross Entropy

```python
# Multi-label classification
y = model(x)  # Model output logits
loss = F.sigmoid_cross_entropy(y, t)
loss.backward()
optimizer.update()
```

### Sequence Labeling with CTC

```python
# Sequence labeling (e.g., speech recognition)
y_sequence = model(x_sequence)
loss = F.connectionist_temporal_classification(
    y_sequence, labels, blank_symbol=0, 
    input_length=x_length, label_length=label_length)
loss.backward()
optimizer.update()
```

### Word Embedding Training with Negative Sampling

```python
# Word embedding training
embedding = L.EmbedID(vocab_size, embedding_dim)
loss_func = L.NegativeSampling(embedding_dim, word_counts, sample_size=5)
loss = loss_func(embedding(context), target)
loss.backward()
optimizer.update()
```

Sources: [chainer/functions/loss/softmax_cross_entropy.py:517-533](), [chainer/functions/loss/sigmoid_cross_entropy.py:153-172](), [chainer/functions/loss/ctc.py:385-397](), [chainer/links/loss/negative_sampling.py:50-86]()

## Integration with Other Chainer Components

Loss functions are designed to integrate with other components of the Chainer framework:

- They work with the Variable system for automatic differentiation
- They support all backends (CPU, GPU, ChainerX)
- They can be used with the Trainer system for simplified training loops
- They provide clear error messages for common mistakes (like incorrect shapes)

This integration makes it easy to build and train sophisticated neural network models using these loss functions as optimization objectives.

Sources: [chainer/functions/loss/softmax_cross_entropy.py:106-136](), [chainer/functions/loss/sigmoid_cross_entropy.py:11-14](), [chainer/functions/loss/ctc.py:111-115]()

---

# Page: ChainerX

# ChainerX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainerx/__init__.pyi](chainerx/__init__.pyi)
- [chainerx/_docs/array.py](chainerx/_docs/array.py)
- [chainerx/_docs/routines.py](chainerx/_docs/routines.py)
- [chainerx/linalg/__init__.pyi](chainerx/linalg/__init__.pyi)
- [chainerx_cc/chainerx/array.cc](chainerx_cc/chainerx/array.cc)
- [chainerx_cc/chainerx/array.h](chainerx_cc/chainerx/array.h)
- [chainerx_cc/chainerx/python/array.cc](chainerx_cc/chainerx/python/array.cc)
- [chainerx_cc/chainerx/python/routines.cc](chainerx_cc/chainerx/python/routines.cc)
- [chainerx_cc/chainerx/routines/loss.cc](chainerx_cc/chainerx/routines/loss.cc)
- [chainerx_cc/chainerx/routines/loss.h](chainerx_cc/chainerx/routines/loss.h)
- [docs/source/chainerx/reference/routines.rst](docs/source/chainerx/reference/routines.rst)
- [tests/chainerx_tests/unit_tests/routines_tests/test_loss.py](tests/chainerx_tests/unit_tests/routines_tests/test_loss.py)

</details>



ChainerX is the accelerated backend of Chainer, implemented primarily in C++ with Python bindings. It provides a high-performance array library with automatic differentiation capabilities, designed to enable efficient deep learning computations across different hardware platforms. For operations available in ChainerX, see [Array Operations in ChainerX](#5.1) and [Linear Algebra in ChainerX](#5.2).

## Overview

ChainerX serves as a low-level array computation library that powers Chainer's high-level neural network APIs. It focuses on performance and hardware abstraction while maintaining the define-by-run approach that Chainer is known for.

```mermaid
graph TB
    subgraph "ChainerX Architecture"
        A["Python Interface"]
        B["C++ Core Engine"]
        C["Device Abstraction"]
        D["Array Operations"]
        E["Automatic Differentiation"]
        
        A --> B
        B --> C
        B --> D
        B --> E
        
        C --> F["Native (CPU) Backend"]
        C --> G["CUDA (GPU) Backend"]
        
        D --> H["Math Operations"]
        D --> I["Neural Network Ops"]
        D --> J["Array Manipulation"]
        
        E --> K["Forward Recording"]
        E --> L["Backward Computation"]
    end
```

Sources:
- [chainerx_cc/chainerx/python/array.cc](chainerx_cc/chainerx/python/array.cc)
- [chainerx_cc/chainerx/python/routines.cc](chainerx_cc/chainerx/python/routines.cc)
- [chainerx/\_\_init\_\_.pyi](chainerx/__init__.pyi)

## Key Features

- **Performance**: Implemented in C++ for improved speed and efficiency
- **Hardware Abstraction**: Run the same code on CPU or GPU without changes
- **NumPy-like API**: Familiar interface for array operations
- **Automatic Differentiation**: Built-in gradient computation for deep learning
- **Device Support**: Native (CPU) and CUDA (GPU) backends

## Core Components

### ndarray: The Central Data Structure

The `ndarray` class is the central data structure in ChainerX, similar to NumPy's ndarray but with additional features:

- Device awareness: Arrays know which device they reside on
- Gradient tracking: Support for automatic differentiation
- Define-by-run: Dynamic computation graph construction

```python
# Example of creating and manipulating ChainerX arrays
import chainerx as chx

# Create an array on the default device
x = chx.array([[1, 2], [3, 4]], chx.float32)

# Transfer to GPU if available
if chx.get_device('cuda:0').backend.name == 'cuda':
    x = x.to_device('cuda:0')

# Enable gradient tracking
y = x.require_grad()

# Perform operations
z = chx.sum(y * y)

# Compute gradients
z.backward()

# Access gradient
grad = y.grad
```

Sources:
- [chainerx/\_docs/array.py](chainerx/_docs/array.py)
- [chainerx_cc/chainerx/array.h](chainerx_cc/chainerx/array.h)
- [chainerx_cc/chainerx/array.cc](chainerx_cc/chainerx/array.cc)

### Device System

ChainerX provides a device abstraction system that allows operations to be performed on different hardware transparently:

```mermaid
graph LR
    subgraph "Device System"
        A["Context"] --> B["Backends"]
        B --> C["Devices"]
        C --> D["Arrays"]
        
        B1["Native Backend"] --> |"CPU"| C1["native:0"]
        B2["CUDA Backend"] --> |"GPU"| C2["cuda:0, cuda:1, ..."]
        
        C1 --> D1["Arrays on CPU"]
        C2 --> D2["Arrays on GPU"]
        
        E["Device API"] --> F["device.synchronize()"]
        E --> G["array.to_device()"]
        E --> H["get_default_device()"]
        E --> I["set_default_device()"]
    end
```

Sources:
- [chainerx/\_\_init\_\_.pyi:147-189](chainerx/__init__.pyi:147-189)
- [chainerx_cc/chainerx/array.cc:399-438](chainerx_cc/chainerx/array.cc:399-438)

### Array Operations

ChainerX provides a comprehensive set of array operations categorized by functionality:

| Category | Description | Examples |
|----------|-------------|----------|
| Creation | Functions to create arrays | `empty`, `zeros`, `ones`, `arange` |
| Manipulation | Reshape and reorganize arrays | `reshape`, `transpose`, `concatenate` |
| Mathematical | Basic math operations | `add`, `subtract`, `multiply`, `divide` |
| Trigonometric | Trig functions | `sin`, `cos`, `tan` |
| Logic | Comparison and boolean operations | `equal`, `greater`, `less`, `logical_and` |
| Statistics | Statistical functions | `mean`, `sum`, `max`, `min` |
| Linear Algebra | Matrix operations | `dot`, `solve`, `svd` |
| Neural Network | NN-specific operations | `conv`, `linear`, `batch_norm` |
| Loss Functions | Training loss calculations | `softmax_cross_entropy`, `huber_loss` |

Sources:
- [docs/source/chainerx/reference/routines.rst](docs/source/chainerx/reference/routines.rst)
- [chainerx/\_docs/routines.py](chainerx/_docs/routines.py)
- [chainerx_cc/chainerx/python/routines.cc](chainerx_cc/chainerx/python/routines.cc)

## Automatic Differentiation

ChainerX includes built-in automatic differentiation capabilities to support neural network training:

```mermaid
graph TB
    subgraph "Differentiation System"
        A["Forward Computation"] --> B["Record Operations"]
        B --> C["Build Computational Graph"]
        C --> D["Backward Method/Function"]
        D --> E["Compute Gradients"]
        E --> F["Update Array Gradients"]
        
        G["array.require_grad()"] --> A
        D --> H["array.backward()"]
        D --> I["chainerx.backward()"]
        F --> J["array.grad"]
    end
```

Key features of the differentiation system:

- **Define-by-run**: Computational graph is built dynamically during execution
- **Selective gradient tracking**: Use `require_grad()` to specify which arrays need gradients
- **Multiple backward paths**: Support for multiple separate backward computations
- **Double-backward**: Support for higher-order derivatives

Sources:
- [chainerx/\_\_init\_\_.pyi:73-97](chainerx/__init__.pyi:73-97)
- [chainerx_cc/chainerx/array.h:246-290](chainerx_cc/chainerx/array.h:246-290)
- [chainerx/\_docs/array.py:301-328](chainerx/_docs/array.py:301-328)

## Loss Functions

ChainerX provides a variety of loss functions commonly used in deep learning:

```mermaid
graph LR
    subgraph "Loss Functions"
        A["Loss Functions"] --> B["Basic Losses"]
        A --> C["Classification Losses"]
        A --> D["Regression Losses"]
        
        B --> B1["absolute_error"]
        B --> B2["squared_error"]
        
        C --> C1["softmax_cross_entropy"]
        C --> C2["sigmoid_cross_entropy"]
        C --> C3["hinge"]
        
        D --> D1["huber_loss"]
        D --> D2["gaussian_kl_divergence"]
    end
```

These loss functions are differentiable and can be used directly with the automatic differentiation system.

Sources:
- [chainerx_cc/chainerx/routines/loss.h](chainerx_cc/chainerx/routines/loss.h)
- [chainerx_cc/chainerx/routines/loss.cc](chainerx_cc/chainerx/routines/loss.cc)
- [tests/chainerx_tests/unit_tests/routines_tests/test_loss.py](tests/chainerx_tests/unit_tests/routines_tests/test_loss.py)

## Integration with Chainer

ChainerX is designed to integrate seamlessly with the broader Chainer framework:

```mermaid
graph TB
    subgraph "Chainer Ecosystem"
        A["Chainer Framework"]
        B["ChainerX Backend"]
        C["CuPy Backend"]
        D["NumPy Backend"]
        
        A --> B
        A --> C
        A --> D
        
        B --> E["C++ Core"]
        B --> F["Python Bindings"]
        
        E --> G["Native Device"]
        E --> H["CUDA Device"]
        
        I["Chainer Function"] --> J["ChainerX Implementation"]
        I --> K["CuPy/NumPy Fallback"]
        
        J --> L["Optimized Performance"]
    end
```

When using ChainerX with Chainer:

1. ChainerX serves as the underlying array implementation
2. Variable objects in Chainer can wrap ChainerX arrays
3. Functions operate on ChainerX arrays for improved performance
4. Chainer's high-level APIs (Chain, Link, etc.) remain the same

Sources:
- [chainerx_cc/chainerx/python/array.cc:139-219](chainerx_cc/chainerx/python/array.cc:139-219)

## Python Interface

ChainerX provides a Python interface that closely resembles NumPy, making it familiar to users:

```python
# Example of common ChainerX operations
import chainerx as chx

# Array creation
a = chx.ones((3, 3), dtype=chx.float32)
b = chx.arange(9).reshape(3, 3)

# Mathematical operations
c = chx.dot(a, b)
d = chx.maximum(a, b)

# Neural network operations
x = chx.random.normal(size=(100, 784))
W = chx.random.normal(size=(784, 10))
y = chx.linear(x, W)
```

The Python layer is thin and directly maps to the C++ implementation for performance.

Sources:
- [chainerx/\_docs/routines.py](chainerx/_docs/routines.py)
- [chainerx_cc/chainerx/python/routines.cc](chainerx_cc/chainerx/python/routines.cc)

## Performance Considerations

ChainerX is designed for performance:

- **C++ Implementation**: Core operations implemented in C++ for speed
- **Memory Management**: Efficient memory usage and transfer between devices
- **Hardware Optimization**: Optimized kernels for different hardware
- **Minimal Overhead**: Direct mapping from Python to C++ with minimal overhead

When to use ChainerX:
- For production deep learning applications
- When performance is critical
- When utilizing multiple GPUs or different hardware

Sources:
- [chainerx_cc/chainerx/array.cc](chainerx_cc/chainerx/array.cc)
- [chainerx_cc/chainerx/python/array.cc](chainerx_cc/chainerx/python/array.cc)

## Conclusion

ChainerX provides a high-performance, hardware-agnostic array library with automatic differentiation capabilities. It serves as the accelerated backend for Chainer, enabling efficient deep learning computations while maintaining the define-by-run approach. With its comprehensive set of operations and device abstraction system, ChainerX allows seamless execution across different hardware platforms.

---

# Page: Array Operations in ChainerX

# Array Operations in ChainerX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainerx_cc/chainerx/cuda/cuda_device/copy.cu](chainerx_cc/chainerx/cuda/cuda_device/copy.cu)
- [chainerx_cc/chainerx/cuda/cuda_device/fill.cu](chainerx_cc/chainerx/cuda/cuda_device/fill.cu)
- [chainerx_cc/chainerx/cuda/cuda_device/trigonometric.cu](chainerx_cc/chainerx/cuda/cuda_device/trigonometric.cu)
- [chainerx_cc/chainerx/kernels/creation.h](chainerx_cc/chainerx/kernels/creation.h)
- [chainerx_cc/chainerx/native/native_device/copy.cc](chainerx_cc/chainerx/native/native_device/copy.cc)
- [chainerx_cc/chainerx/native/native_device/fill.cc](chainerx_cc/chainerx/native/native_device/fill.cc)
- [chainerx_cc/chainerx/native/native_device/trigonometric.cc](chainerx_cc/chainerx/native/native_device/trigonometric.cc)
- [chainerx_cc/chainerx/routines/creation.cc](chainerx_cc/chainerx/routines/creation.cc)
- [chainerx_cc/chainerx/routines/creation.h](chainerx_cc/chainerx/routines/creation.h)
- [chainerx_cc/chainerx/routines/manipulation.cc](chainerx_cc/chainerx/routines/manipulation.cc)
- [chainerx_cc/chainerx/routines/manipulation.h](chainerx_cc/chainerx/routines/manipulation.h)
- [tests/chainerx_tests/unit_tests/routines_tests/test_creation.py](tests/chainerx_tests/unit_tests/routines_tests/test_creation.py)
- [tests/chainerx_tests/unit_tests/routines_tests/test_manipulation.py](tests/chainerx_tests/unit_tests/routines_tests/test_manipulation.py)

</details>



This document provides a detailed overview of array operations in ChainerX, the accelerated backend of Chainer. Array operations refer to functions that manipulate the shape, dimensions, or content of ChainerX arrays without changing the underlying data values (except for operations that inherently require data transformation like `Copy`). For information about array creation operations like `Zeros`, `Ones`, or `Arange`, see [ChainerX](#5).

## Overview of Array Operations

Array operations in ChainerX are broadly categorized into several types based on their functionality:

```mermaid
graph TD
    A["ChainerX Array Operations"] --> B["Shape Manipulation"]
    A --> C["Array Combination"]
    A --> D["Array Expansion/Broadcasting"]
    A --> E["Array Views"]
    A --> F["Other Operations"]
    
    B --> B1["Reshape"]
    B --> B2["Transpose"]
    B --> B3["Squeeze"]
    B --> B4["ExpandDims"]
    
    C --> C1["Concatenate"]
    C --> C2["Stack"]
    C --> C3["Split"]
    C --> C4["HSplit/VSplit/DSplit"]
    C --> C5["HStack/VStack/DStack"]
    
    D --> D1["BroadcastTo"]
    D --> D2["Repeat"]
    
    E --> E1["Swapaxes"]
    E --> E2["Flip/Fliplr/Flipud"]
    E --> E3["Ravel"]
    E --> E4["RollAxis"]
    E --> E5["Moveaxis"]
    
    F --> F1["AsScalar"]
    F --> F2["AtLeast2D/AtLeast3D"]
    F --> F3["CopyTo"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.h:12-100]()

## Implementation Architecture

Array operations in ChainerX are implemented as C++ routines with corresponding Python bindings. They are designed to work across different hardware backends (CPU/GPU) through the device abstraction system.

```mermaid
graph TB
    subgraph "User Code"
        A["Python/C++ Code"]
    end
    
    subgraph "ChainerX Array Operations"
        B["Array Operation Functions (manipulation.cc)"]
        C["BackwardBuilder (for gradient computation)"]
    end
    
    subgraph "Backend System"
        D["Device Abstraction"]
        E["Native (CPU) Backend"]
        F["CUDA (GPU) Backend"]
    end
    
    A --> B
    B --> C
    B --> D
    D --> E
    D --> F
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:1-35](), [chainerx_cc/chainerx/routines/manipulation.h:1-12]()

## Shape Manipulation Operations

These operations modify the shape or dimensions of arrays while preserving the array data.

### Reshape

`Reshape` changes the shape of an array without changing its data. The new shape must have the same total size as the original shape.

```mermaid
graph LR
    A["Array (2x3)"] --> B["Reshape(6)"]
    B --> C["Array (6)"]
    A --> D["Reshape(3x2)"]
    D --> E["Array (3x2)"]
```

Key implementation points:
- Allows inferring one dimension by specifying `-1` in the target shape
- Attempts to perform reshape without copying data when possible
- Falls back to copy if views cannot be created

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:153-258]()

### Transpose

`Transpose` permutes the dimensions of an array according to the given axes. If no axes are specified, the dimensions are reversed.

```mermaid
graph LR
    A["Array (2x3)"] --> B["Transpose()"]
    B --> C["Array (3x2)"]
    A --> D["Transpose(axes=[0,1])"]
    D --> E["Array (2x3) (unchanged)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:83-120]()

### Squeeze

`Squeeze` removes dimensions of size 1 from the shape of an array. If specific axes are provided, only those axes are removed if they have size 1.

```mermaid
graph LR
    A["Array (1x3x1)"] --> B["Squeeze()"]
    B --> C["Array (3)"]
    A --> D["Squeeze(axis=2)"]
    D --> E["Array (1x3)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:260-314]()

### ExpandDims

`ExpandDims` expands the shape of an array by inserting a new axis (dimension of size 1) at the specified position.

```mermaid
graph LR
    A["Array (3)"] --> B["ExpandDims(axis=0)"]
    B --> C["Array (1x3)"]
    A --> D["ExpandDims(axis=1)"]
    D --> E["Array (3x1)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:781-794]()

## Array Combination Operations

These operations combine multiple arrays or split a single array along specified dimensions.

### Concatenate

`Concatenate` joins a sequence of arrays along an existing axis.

```mermaid
graph LR
    A["Array1 (2x3)"] --> C["Concatenate(axis=0)"]
    B["Array2 (2x3)"] --> C
    C --> D["Array (4x3)"]
    
    A --> E["Concatenate(axis=1)"]
    B --> E
    E --> F["Array (2x6)"]
```

Key implementation points:
- Accepts a vector of arrays and an optional axis parameter
- All arrays must have the same shape except in the dimension corresponding to the axis
- When no axis is specified, arrays are flattened before concatenation

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:488-502]()

### Stack

`Stack` joins a sequence of arrays along a new axis.

```mermaid
graph LR
    A["Array1 (2x3)"] --> C["Stack(axis=0)"]
    B["Array2 (2x3)"] --> C
    C --> D["Array (2x2x3)"]
    
    A --> E["Stack(axis=1)"]
    B --> E
    E --> F["Array (2x2x3)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:504-511]()

### Split

`Split` divides an array into multiple sub-arrays along the specified axis.

```mermaid
graph LR
    A["Array (4x3)"] --> B["Split(2, axis=0)"]
    B --> C["[Array(2x3), Array(2x3)]"]
    
    A --> D["Split([1,3], axis=0)"]
    D --> E["[Array(1x3), Array(2x3), Array(1x3)]"]
```

There are also specialized split functions:
- `VSplit`: Splits along axis 0 (vertical)
- `HSplit`: Splits along axis 1 (horizontal)
- `DSplit`: Splits along axis 2 (depth)

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:544-688]()

### VStack, HStack, DStack

These functions stack arrays vertically, horizontally, or depth-wise:
- `VStack`: Stack in sequence vertically (row-wise)
- `HStack`: Stack in sequence horizontally (column-wise)
- `DStack`: Stack in sequence depth-wise (along third axis)

```mermaid
graph LR
    A["Array1 (2x3)"] --> C["VStack()"]
    B["Array2 (2x3)"] --> C
    C --> D["Array (4x3)"]
    
    A --> E["HStack()"]
    B --> E
    E --> F["Array (2x6)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:935-965]()

## Array Expansion and Broadcasting Operations

These operations expand arrays by replicating or broadcasting data.

### BroadcastTo

`BroadcastTo` broadcasts an array to a new shape. It allows dimensions with size 1 to be stretched to match the target shape.

```mermaid
graph LR
    A["Array (1x3)"] --> B["BroadcastTo(shape=(2,3))"]
    B --> C["Array (2x3)"]
```

Key implementation points:
- For dimensions being broadcast, the stride is set to 0
- Uses the same memory as the input array (view, not copy)
- Backward pass accumulates gradients for broadcast dimensions

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:316-393]()

### Repeat

`Repeat` repeats elements of an array along a specified axis.

```mermaid
graph LR
    A["Array (2x3)"] --> B["Repeat(2, axis=0)"]
    B --> C["Array (4x3)"]
    
    A --> D["Repeat(3, axis=1)"]
    D --> E["Array (2x9)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:715-779]()

## Array View Operations

These operations create different views of the same array data.

### Swapaxes

`Swapaxes` interchanges two axes of an array.

```mermaid
graph LR
    A["Array (2x3x4)"] --> B["Swapaxes(0, 2)"]
    B --> C["Array (4x3x2)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:690-711]()

### Flip, Fliplr, Flipud

These operations reverse the order of elements in an array:
- `Flip`: Reverse along the specified axes
- `Fliplr`: Reverse along the second axis (left/right)
- `Flipud`: Reverse along the first axis (up/down)

```mermaid
graph LR
    A["Array [[1,2],[3,4]]"] --> B["Flip(axis=0)"]
    B --> C["Array [[3,4],[1,2]]"]
    
    A --> D["Flip(axis=1)"]
    D --> E["Array [[2,1],[4,3]]"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:796-848]()

### Ravel

`Ravel` returns a flattened view of an array. If the array is not contiguous, a copy is made.

```mermaid
graph LR
    A["Array (2x3)"] --> B["Ravel()"]
    B --> C["Array (6)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:713]()

### RollAxis

`RollAxis` rolls the specified axis to the given position. By default, the axis is moved to the beginning.

```mermaid
graph LR
    A["Array (2x3x4)"] --> B["RollAxis(axis=2)"]
    B --> C["Array (4x2x3)"]
    
    A --> D["RollAxis(axis=2, start=1)"]
    D --> E["Array (2x4x3)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:56-81]()

### Moveaxis

`Moveaxis` moves axes of an array to new positions, while the other axes remain in their original order.

```mermaid
graph LR
    A["Array (2x3x4x5)"] --> B["Moveaxis(source=[0,1], destination=[2,3])"]
    B --> C["Array (4x5x2x3)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:967-1006]()

## Other Operations

### AsScalar

`AsScalar` converts a single-element array to a scalar value.

```mermaid
graph LR
    A["Array (1) with value 42"] --> B["AsScalar()"]
    B --> C["Scalar 42"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:39-54]()

### AtLeast2D, AtLeast3D

These functions ensure arrays have at least 2 or 3 dimensions by adding dimensions of size 1 as needed:
- `AtLeast2D`: Ensure array has at least 2 dimensions
- `AtLeast3D`: Ensure array has at least 3 dimensions

```mermaid
graph LR
    A["Array (3)"] --> B["AtLeast2D()"]
    B --> C["Array (1x3)"]
    
    A --> D["AtLeast3D()"]
    D --> E["Array (1x3x1)"]
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:850-933]()

### CopyTo

`CopyTo` copies values from one array to another, with optional casting and conditional copying.

```mermaid
graph LR
    A["Source Array"] --> B["CopyTo(dst, casting, where)"]
    B --> C["Destination Array"]
    D["Where Mask"] --> B
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:1008-1028]()

## Implementation Details

The ChainerX array operations are implemented with these key components:

1. **Forward Pass**: Computes the result of the operation and creates the output array(s).

2. **Backward Pass Registration**: Most operations register a backward function using `BackwardBuilder` that defines how to compute gradients during backpropagation.

3. **Device Abstraction**: Operations work across different backends (Native/CPU and CUDA/GPU) through the device abstraction layer.

```mermaid
graph TB
    A["Input Array(s)"] --> B["Array Operation"]
    B --> C["Create Output Array"]
    C --> D["Register Backward Function"]
    D --> E["Finalize and Return Result"]
    
    subgraph "BackwardBuilder (for auto differentiation)"
        D --> F["Define Gradient Calculation"]
        F --> G["Add to Computational Graph"]
    end
```

Sources: [chainerx_cc/chainerx/routines/manipulation.cc:106-120](), [chainerx_cc/chainerx/routines/manipulation.cc:249-253]()

### Native and CUDA Implementations

Array operations rely on kernels with specialized implementations for different device types:

- **Native Backend**: Optimized C++ implementation for CPU
- **CUDA Backend**: CUDA implementation for NVIDIA GPUs

For example, operations like `Copy` have separate implementations:

- Native: [chainerx_cc/chainerx/native/native_device/copy.cc:21-37]()
- CUDA: [chainerx_cc/chainerx/cuda/cuda_device/copy.cu:20-42]()

## Performance Considerations

### Contiguous vs. Non-contiguous Arrays

- Many operations are more efficient on contiguous arrays
- `Reshape` may require a copy if the desired shape cannot be achieved through strides manipulation
- Operations like `AsContiguousArray` can be used to ensure arrays are contiguous

### View Operations

- View operations like `Transpose`, `Swapaxes`, and `BroadcastTo` do not copy data
- They adjust strides to create a new view of the same data
- This makes them memory-efficient but requires careful handling in backward pass

### Array Copying

- Operations that may require copying:
  - `Reshape` (when view cannot be created)
  - `Concatenate` (always copies data)
  - `Copy` (explicitly creates a copy)

## Conclusion

Array operations in ChainerX provide a comprehensive set of tools for manipulating array shapes, dimensions, and organization. They are implemented with performance in mind, utilizing views where possible to avoid unnecessary data copying. For gradient-based optimization, most operations also define backward functions for automatic differentiation.

For array creation operations, see [ChainerX](#5). For linear algebra operations in ChainerX, see [Linear Algebra in ChainerX](#5.2).

---

# Page: Linear Algebra in ChainerX

# Linear Algebra in ChainerX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainerx_cc/chainerx/cuda/CMakeLists.txt](chainerx_cc/chainerx/cuda/CMakeLists.txt)
- [chainerx_cc/chainerx/cuda/cuda_device/dot.cu](chainerx_cc/chainerx/cuda/cuda_device/dot.cu)
- [chainerx_cc/chainerx/cuda/cuda_device/linalg.cu](chainerx_cc/chainerx/cuda/cuda_device/linalg.cu)
- [chainerx_cc/chainerx/cuda/cuda_device/statistics.cu](chainerx_cc/chainerx/cuda/cuda_device/statistics.cu)
- [chainerx_cc/chainerx/kernels/CMakeLists.txt](chainerx_cc/chainerx/kernels/CMakeLists.txt)
- [chainerx_cc/chainerx/kernels/linalg.h](chainerx_cc/chainerx/kernels/linalg.h)
- [chainerx_cc/chainerx/kernels/statistics.h](chainerx_cc/chainerx/kernels/statistics.h)
- [chainerx_cc/chainerx/native/CMakeLists.txt](chainerx_cc/chainerx/native/CMakeLists.txt)
- [chainerx_cc/chainerx/native/native_device/dot.cc](chainerx_cc/chainerx/native/native_device/dot.cc)
- [chainerx_cc/chainerx/native/native_device/linalg.cc](chainerx_cc/chainerx/native/native_device/linalg.cc)
- [chainerx_cc/chainerx/native/native_device/statistics.cc](chainerx_cc/chainerx/native/native_device/statistics.cc)
- [chainerx_cc/chainerx/routines/linalg.cc](chainerx_cc/chainerx/routines/linalg.cc)
- [chainerx_cc/chainerx/routines/linalg.h](chainerx_cc/chainerx/routines/linalg.h)
- [tests/chainerx_tests/unit_tests/routines_tests/test_linalg.py](tests/chainerx_tests/unit_tests/routines_tests/test_linalg.py)

</details>



## Purpose and Scope

This document covers the linear algebra operations available in ChainerX, their implementation across different backends (Native/CPU and CUDA/GPU), and how they integrate within the ChainerX architecture. These operations provide essential functionality for neural network computations, including matrix multiplication, solving linear systems, and various matrix decompositions.

For array operations in ChainerX, see [Array Operations in ChainerX](#5.1).

Sources: [chainerx_cc/chainerx/routines/linalg.h](), [chainerx_cc/chainerx/routines/linalg.cc]()

## Architecture Overview

Linear algebra operations in ChainerX follow the device abstraction pattern used throughout the framework. Operations are defined in the `routines/linalg.cc` file and utilize the backend's kernel system to dispatch to device-specific implementations.

```mermaid
graph TD
    A["ChainerX API<br>(linalg.h)"] --> B["Linear Algebra Routines<br>(linalg.cc)"]
    B --> C["Kernel Interface<br>(kernels/linalg.h)"]
    C --> D["Native Implementation<br>(CPU)"]
    C --> E["CUDA Implementation<br>(GPU)"]
    D --> F["LAPACK<br>(if available)"]
    E --> G["cuSOLVER/cuBLAS"]
```

**Diagram: Linear Algebra System Architecture**

Sources: [chainerx_cc/chainerx/routines/linalg.cc](), [chainerx_cc/chainerx/kernels/linalg.h](), [chainerx_cc/chainerx/native/native_device/linalg.cc](), [chainerx_cc/chainerx/cuda/cuda_device/linalg.cu]()

The linear algebra kernel system defines interfaces that must be implemented by each backend:

```mermaid
classDiagram
    class Kernel {
        <<interface>>
    }
    
    class DotKernel {
        +Call(const Array& a, const Array& b, const Array& out)
    }
    
    class SolveKernel {
        +Call(const Array& a, const Array& b, const Array& out)
    }
    
    class InverseKernel {
        +Call(const Array& a, const Array& out)
    }
    
    class SvdKernel {
        +Call(const Array& a, const Array& u, const Array& s, const Array& vt, bool full_matrices, bool compute_uv)
    }
    
    class QrKernel {
        +Call(const Array& a, const Array& q, const Array& r, const Array& tau, QrMode mode)
    }
    
    class CholeskyKernel {
        +Call(const Array& a, const Array& out)
    }
    
    class SyevdKernel {
        +Call(const Array& a, const Array& w, const Array& v, char uplo, bool compute_v)
    }
    
    Kernel <|-- DotKernel
    Kernel <|-- SolveKernel
    Kernel <|-- InverseKernel
    Kernel <|-- SvdKernel
    Kernel <|-- QrKernel
    Kernel <|-- CholeskyKernel
    Kernel <|-- SyevdKernel
```

**Diagram: Linear Algebra Kernel Hierarchy**

Sources: [chainerx_cc/chainerx/kernels/linalg.h]()

## Core Linear Algebra Operations

ChainerX provides the following linear algebra operations:

| Operation | Description | Function Signature |
|-----------|-------------|-------------------|
| Dot | Matrix multiplication | `Array Dot(const Array& a, const Array& b, absl::optional<Dtype> out_dtype)` |
| Solve | Solves a linear system Ax = B | `Array Solve(const Array& a, const Array& b)` |
| Inverse | Computes matrix inverse | `Array Inverse(const Array& a)` |
| SVD | Singular Value Decomposition | `std::tuple<Array, Array, Array> Svd(const Array& a, bool full_matrices, bool compute_uv)` |
| QR | QR Decomposition | `std::tuple<Array, Array> Qr(const Array& a, QrMode mode)` |
| Cholesky | Cholesky Decomposition | `Array Cholesky(const Array& a)` |
| Eigh | Eigenvalue Decomposition | `std::tuple<Array, Array> Eigh(const Array& a, char uplo)` |
| Eigvalsh | Computes eigenvalues only | `Array Eigvalsh(const Array& a, char uplo)` |

Sources: [chainerx_cc/chainerx/routines/linalg.h](), [chainerx_cc/chainerx/routines/linalg.cc]()

### Matrix Multiplication (Dot)

The `Dot` function implements matrix multiplication with the following features:

- Supports scalar multiplication (0D arrays)
- Supports matrix-vector and matrix-matrix multiplication (2D arrays)
- Supports batched matrix multiplication (N-D arrays)
- Computes gradients for backpropagation
- Optional output dtype specification

The implementation checks array dimensions and reshapes higher-dimensional arrays appropriately to leverage optimized matrix multiplication routines.

Sources: [chainerx_cc/chainerx/routines/linalg.cc:32-96]()

### Solving Linear Systems (Solve)

The `Solve` function solves the linear system Ax = B where:
- A is a square matrix
- B can be a vector or matrix (for multiple right-hand sides)
- The output has the same shape as B

This implementation validates input dimensions and throws appropriate errors if the matrix A is not square or dimensions don't match.

Sources: [chainerx_cc/chainerx/routines/linalg.cc:121-163]()

### Matrix Inversion (Inverse)

The `Inverse` function computes the inverse of a square matrix using LU decomposition internally. The implementation:
- Validates the input is a square matrix
- Computes the inverse using the backend-specific kernel
- Sets up backward computation for gradient propagation

Sources: [chainerx_cc/chainerx/routines/linalg.cc:165-192]()

### Singular Value Decomposition (SVD)

The `Svd` function performs singular value decomposition, decomposing a matrix A into U, S, and V^T such that A = U·diag(S)·V^T. It supports:
- Full or reduced matrices option
- Option to compute or skip U and V matrices
- Backward computation for gradients

Sources: [chainerx_cc/chainerx/routines/linalg.cc:194-301]()

### QR Decomposition

The `Qr` function decomposes a matrix A into orthogonal matrix Q and upper triangular matrix R such that A = QR. It supports different modes:
- `kReduced`: Returns Q and R with dimensions (M, K) and (K, N) respectively, where K = min(M, N)
- `kComplete`: Returns Q and R with dimensions (M, M) and (M, N)
- `kR`: Returns only R with dimensions (K, N)
- `kRaw`: Returns the raw results of the underlying LAPACK/cuSOLVER routine

Sources: [chainerx_cc/chainerx/routines/linalg.cc:334-413]()

### Cholesky Decomposition

The `Cholesky` function performs Cholesky decomposition of a symmetric positive-definite matrix A, computing a lower triangular matrix L such that A = LL^T.

Sources: [chainerx_cc/chainerx/routines/linalg.cc:415-450]()

### Eigenvalue Decomposition

ChainerX provides two functions for eigenvalue computations of symmetric matrices:
- `Eigh`: Computes both eigenvalues and eigenvectors
- `Eigvalsh`: Computes only eigenvalues (more efficient)

Both functions accept an `uplo` parameter to specify whether to use the upper ('U') or lower ('L') triangular part of the input matrix.

Sources: [chainerx_cc/chainerx/routines/linalg.cc:452-511]()

## Backend Implementation Details

ChainerX implements linear algebra operations across different hardware backends:

```mermaid
graph LR
    A["Linear Algebra Operation<br>(User Code)"] --> B["ChainerX Operation<br>(linalg.cc)"]
    B --> C{"Backend Type?"}
    C -->|CPU| D["Native Implementation"]
    C -->|GPU| E["CUDA Implementation"]
    D -->|if available| F["LAPACK"]
    D -->|fallback| G["Native C++ implementation"]
    E --> H["cuSOLVER / cuBLAS"]
```

**Diagram: Backend Selection Flow**

Sources: [chainerx_cc/chainerx/native/native_device/linalg.cc](), [chainerx_cc/chainerx/cuda/cuda_device/linalg.cu]()

### Native (CPU) Implementation

The CPU implementation of linear algebra operations in ChainerX uses LAPACK when available. The relevant files are:

- `chainerx_cc/chainerx/native/native_device/linalg.cc`: Implements the linear algebra kernels
- `chainerx_cc/chainerx/native/CMakeLists.txt`: Handles LAPACK linkage

The implementation contains checks for LAPACK availability and provides error messages when LAPACK is not linked:

```cpp
if (!CHAINERX_ENABLE_LAPACK) {
    throw ChainerxError{"LAPACK is not linked to ChainerX."};
}
```

Each operation is implemented through template specializations that call the appropriate LAPACK routines, such as:
- `dgesv_`/`sgesv_` for solving linear systems
- `dgetrf_`/`sgetrf_` and `dgetri_`/`sgetri_` for matrix inversion
- `dgesdd_`/`sgesdd_` for SVD
- `dgeqrf_`/`sgeqrf_` and `dorgqr_`/`sorgqr_` for QR decomposition
- `dpotrf_`/`spotrf_` for Cholesky decomposition
- `dsyevd_`/`ssyevd_` for eigenvalue problems

Sources: [chainerx_cc/chainerx/native/native_device/linalg.cc](), [chainerx_cc/chainerx/native/CMakeLists.txt:41-50]()

### CUDA (GPU) Implementation

The GPU implementation leverages NVIDIA's cuSOLVER and cuBLAS libraries for high-performance linear algebra:

- `chainerx_cc/chainerx/cuda/cuda_device/linalg.cu`: Implements CUDA kernels
- `chainerx_cc/chainerx/cuda/CMakeLists.txt`: Handles cuSOLVER linkage

The implementation contains template functions and specializations for float and double precision that call the appropriate cuSOLVER routines:
- `cusolverDnDgetrf`/`cusolverDnSgetrf` for LU factorization
- `cusolverDnDgetrs`/`cusolverDnSgetrs` for solving with the factorized matrix
- `cusolverDnDgesvd`/`cusolverDnSgesvd` for SVD
- `cusolverDnDgeqrf`/`cusolverDnSgeqrf` and `cusolverDnDorgqr`/`cusolverDnSorgqr` for QR
- `cusolverDnDpotrf`/`cusolverDnSpotrf` for Cholesky
- `cusolverDnDsyevd`/`cusolverDnSsyevd` for eigenvalue problems

Sources: [chainerx_cc/chainerx/cuda/cuda_device/linalg.cu](), [chainerx_cc/chainerx/cuda/CMakeLists.txt:22-56]()

## Operation Flow and Dispatch Mechanism

The following diagram shows how a linear algebra operation flows through ChainerX:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "ChainerX API (linalg.h)"
    participant Routine as "Linear Algebra Routine (linalg.cc)"
    participant Backend as "Backend System"
    participant Kernel as "Device-Specific Kernel"
    participant Library as "LAPACK/cuSOLVER"
    
    User->>API: Call operation (e.g., Inverse(a))
    API->>Routine: Forward call to routine
    Routine->>Routine: Validate inputs
    Routine->>Routine: Prepare output arrays
    Routine->>Backend: CallKernel<OperationKernel>(args...)
    Backend->>Kernel: Dispatch to appropriate device kernel
    Kernel->>Library: Call optimized library routine
    Library-->>Kernel: Return computation result
    Kernel-->>Backend: Return to backend
    Backend-->>Routine: Return to routine
    Routine->>Routine: Setup backward computation (if in backprop mode)
    Routine-->>API: Return result
    API-->>User: Return array(s) to user
```

**Diagram: Linear Algebra Operation Flow**

Sources: [chainerx_cc/chainerx/routines/linalg.cc](), [chainerx_cc/chainerx/native/native_device/linalg.cc](), [chainerx_cc/chainerx/cuda/cuda_device/linalg.cu]()

## Supported Data Types

ChainerX linear algebra operations primarily support floating-point data types:

| Data Type | Native (CPU) | CUDA (GPU) | Notes |
|-----------|--------------|------------|-------|
| float32 | ✓ | ✓ | Primary supported type |
| float64 | ✓ | ✓ | Full support |
| float16 | ✗ | Limited | Only some operations on GPU |
| Integer types | ✗ | ✗ | Not supported |

When operations receive inputs with mixed dtypes, they are typically cast to the higher precision type using `ResultType()`.

Sources: [chainerx_cc/chainerx/native/native_device/linalg.cc](), [chainerx_cc/chainerx/cuda/cuda_device/linalg.cu](), [tests/chainerx_tests/unit_tests/routines_tests/test_linalg.py]()

## Error Handling

Linear algebra operations in ChainerX perform several validations and throw appropriate exceptions:

| Error Type | Cause | Example |
|------------|-------|---------|
| DimensionError | Non-2D arrays or incompatible dimensions | Matrix not square for inverse |
| DtypeError | Unsupported data type | Using float16 with LAPACK |
| ChainerxError | Algorithm-specific errors | Non-positive definite matrix for Cholesky |

Additionally, backend-specific errors are caught and translated to ChainerX exceptions with meaningful error messages.

Sources: [chainerx_cc/chainerx/routines/linalg.cc:100-118](), [chainerx_cc/chainerx/native/native_device/linalg.cc:436-438](), [chainerx_cc/chainerx/cuda/cuda_device/linalg.cu:424-437]()

## Gradient Computation

ChainerX implements differentiation for most linear algebra operations to support automatic differentiation during neural network training. This is done using the `BackwardBuilder` to set up backward computation flows.

For example, the derivative of matrix inverse follows the formula:
```
∂Inverse(A)/∂A = -A^(-T) · ∂Out · A^(-T)
```

These gradient computations are implemented in the core routines file rather than in the backend-specific implementations.

Sources: [chainerx_cc/chainerx/routines/linalg.cc:175-189](), [chainerx_cc/chainerx/routines/linalg.cc:432-446]()

## Comparison with NumPy/SciPy

ChainerX linear algebra operations are designed to have similar interfaces to NumPy and SciPy functions, making it easier for users familiar with these libraries. However, there are some key differences:

1. ChainerX functions use device abstraction to run on both CPU and GPU
2. ChainerX operations support automatic differentiation
3. ChainerX has stricter dimension requirements (generally requiring 2D arrays)
4. Error behaviors may differ slightly

The test suite ensures compatibility with NumPy's behavior for standard cases.

Sources: [tests/chainerx_tests/unit_tests/routines_tests/test_linalg.py]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/training/__init__.py](chainer/training/__init__.py)
- [chainer/training/updater.py](chainer/training/updater.py)
- [examples/cifar/train_cifar_custom_loop.py](examples/cifar/train_cifar_custom_loop.py)
- [examples/imagenet/compute_mean.py](examples/imagenet/compute_mean.py)
- [examples/imagenet/train_imagenet.py](examples/imagenet/train_imagenet.py)
- [examples/mnist/train_mnist.py](examples/mnist/train_mnist.py)
- [examples/mnist/train_mnist_custom_loop.py](examples/mnist/train_mnist_custom_loop.py)
- [examples/mnist/train_mnist_data_parallel.py](examples/mnist/train_mnist_data_parallel.py)
- [examples/mnist/train_mnist_model_parallel.py](examples/mnist/train_mnist_model_parallel.py)
- [examples/modelzoo/download_mean_file.py](examples/modelzoo/download_mean_file.py)
- [examples/modelzoo/download_model.py](examples/modelzoo/download_model.py)
- [examples/modelzoo/evaluate_caffe_net.py](examples/modelzoo/evaluate_caffe_net.py)
- [examples/ptb/gentxt.py](examples/ptb/gentxt.py)
- [examples/ptb/train_ptb.py](examples/ptb/train_ptb.py)
- [examples/ptb/train_ptb_custom_loop.py](examples/ptb/train_ptb_custom_loop.py)
- [examples/sentiment/download.py](examples/sentiment/download.py)
- [examples/sentiment/train_sentiment.py](examples/sentiment/train_sentiment.py)
- [examples/word2vec/search.py](examples/word2vec/search.py)
- [examples/word2vec/train_word2vec.py](examples/word2vec/train_word2vec.py)

</details>



The Chainer Training System provides a framework for structuring and organizing the neural network training process. It offers a flexible, modular approach for defining training loops, parameter updates, and evaluation procedures while providing hooks for customizing training behavior. This page describes the key components of Chainer's training system and how they interact to facilitate efficient model training.

For information about core components like Variable, Function, and Link, see [Core Components](#2). For details about specific optimization algorithms, see [Optimizers](#2.4).

## Architecture Overview

The training system in Chainer is designed around a few central abstractions that work together to provide a complete training workflow.

```mermaid
graph TD
    subgraph "Key Components"
        A["Trainer"] --> B["Updater"]
        B --> C["Iterator"]
        B --> D["Optimizer"]
        A --> E["Extensions"]
    end
    
    subgraph "Extension Types"
        E --> E1["Evaluator"]
        E --> E2["LogReport"]
        E --> E3["PrintReport"]
        E --> E4["ProgressBar"]
        E --> E5["Snapshot"]
        E --> E6["PlotReport"]
    end
    
    C -->|"provides data"| B
    D -->|"updates model"| M["Model"]
    B -->|"computes gradients"| M
    E1 -->|"evaluates"| M
    E5 -->|"saves"| M
    E5 -->|"saves"| D
```

**Training System Architecture**

Sources: [examples/mnist/train_mnist.py:86-89](). [examples/mnist/train_mnist.py:92-106](). [examples/mnist/train_mnist.py:110-120]().

## Core Components

### Trainer

The `Trainer` class is the central coordinator of the training process. It manages the training loop, triggers extension executions, and handles the overall flow of training. 

```python
trainer = training.Trainer(updater, (args.epoch, 'epoch'), out=args.out)
```

The `Trainer` constructor takes three key arguments:
- An `Updater` instance that defines how model parameters are updated
- A trigger specifying when to stop training, typically `(n_epochs, 'epoch')`  
- An output directory for storing results

The trainer's primary method is `run()`, which executes the training process until completion or until a stop trigger is activated.

Sources: [examples/mnist/train_mnist.py:89](). [examples/imagenet/train_imagenet.py:154](). [examples/word2vec/train_word2vec.py:265]().

### Updater

The `Updater` is responsible for updating model parameters using training data. Chainer provides two standard updater implementations:

1. **StandardUpdater**: For training on a single device
2. **ParallelUpdater**: For data-parallel training across multiple devices

The updater handles the following tasks:
- Retrieving mini-batches from the iterator
- Computing gradients on the mini-batch
- Applying the optimizer to update model parameters
- Managing the iteration state

```python
updater = training.updaters.StandardUpdater(
    train_iter, optimizer, device=device)
```

For specialized training scenarios, custom updaters can be created by inheriting from the base `Updater` class. For example, the `BPTTUpdater` in the PTB example implements truncated backpropagation through time for recurrent neural networks.

Sources: [examples/mnist/train_mnist.py:86-88](). [examples/ptb/train_ptb.py:141-172](). [examples/mnist/train_mnist_data_parallel.py:71-76]().

### Iterators

Iterators provide the training and validation data in mini-batches. They manage the dataset traversal, randomization, and batching. Common iterators include:

- `SerialIterator`: A basic iterator that provides data sequentially in mini-batches
- `MultiprocessIterator`: An iterator that loads data using multiple processes
- `DaliIterator`: A specialized iterator for efficient GPU-accelerated data loading

Iterators have two important flags:
- `repeat`: Whether to repeat the dataset after one epoch is complete
- `shuffle`: Whether to shuffle the dataset

```python
train_iter = chainer.iterators.SerialIterator(train, args.batchsize)
test_iter = chainer.iterators.SerialIterator(test, args.batchsize,
                                           repeat=False, shuffle=False)
```

Sources: [examples/mnist/train_mnist.py:82-84](). [examples/word2vec/train_word2vec.py:257-258](). [examples/imagenet/train_imagenet.py:130-131]().

## Extension System

```mermaid
graph TB
    A["Trainer"] --> B["trigger system"]
    A --> C["priority system"]
    
    subgraph "Extensions"
        D["Evaluator"]
        E["LogReport"]
        F["PrintReport"]
        G["ProgressBar"]
        H["Snapshot"]
        I["PlotReport"]
        J["DumpGraph"]
    end
    
    B -->|"when to call"| D
    B -->|"when to call"| E
    B -->|"when to call"| F
    B -->|"when to call"| G
    B -->|"when to call"| H
    B -->|"when to call"| I
    B -->|"when to call"| J
    
    C -->|"execution order"| D
    C -->|"execution order"| E
    C -->|"execution order"| F
    C -->|"execution order"| G
    C -->|"execution order"| H
    C -->|"execution order"| I
    C -->|"execution order"| J
    
    K["Reporter"] -->|"collects data"| E
    E -->|"provides data"| F
    E -->|"provides data"| I
```

**Extension System Architecture**

Sources: [examples/mnist/train_mnist.py:92-134](). [examples/imagenet/train_imagenet.py:162-178]().

Extensions are components that add functionality to the training process without affecting the core update logic. They are called at specific points during training, determined by their trigger patterns. Common extensions include:

### Evaluator

Evaluates the model on a validation dataset:

```python
trainer.extend(extensions.Evaluator(test_iter, model, device=device))
```

This extension runs the model on validation data and reports metrics like accuracy and loss.

Sources: [examples/mnist/train_mnist.py:92-93](). [examples/word2vec/train_word2vec.py:267-268]().

### LogReport

Collects and stores training metrics:

```python
trainer.extend(extensions.LogReport())
```

LogReport aggregates metrics such as loss and accuracy from both training and validation.

Sources: [examples/mnist/train_mnist.py:110](). [examples/word2vec/train_word2vec.py:269]().

### PrintReport

Prints selected metrics to the console:

```python
trainer.extend(extensions.PrintReport(
    ['epoch', 'main/loss', 'validation/main/loss',
     'main/accuracy', 'validation/main/accuracy', 'elapsed_time']))
```

This extension formats and displays metrics in a tabular format.

Sources: [examples/mnist/train_mnist.py:128-131](). [examples/word2vec/train_word2vec.py:270-271]().

### ProgressBar

Displays a progress bar during training:

```python
trainer.extend(extensions.ProgressBar())
```

Shows the progress of the current epoch or iteration.

Sources: [examples/mnist/train_mnist.py:134](). [examples/word2vec/train_word2vec.py:272]().

### Snapshot

Saves model and optimizer state:

```python
trainer.extend(extensions.snapshot(), trigger=(args.epoch, 'epoch'))
```

Takes snapshots of the current state, enabling resumption of training and model deployment.

Sources: [examples/mnist/train_mnist.py:106-107](). [examples/imagenet/train_imagenet.py:167-169]().

### Visualization Extensions

Chainer includes several extensions for visualizing training progress:

- **PlotReport**: Generates plots of training metrics
- **DumpGraph**: Visualizes the computational graph

```python
trainer.extend(
    extensions.PlotReport(['main/loss', 'validation/main/loss'],
                          'epoch', file_name='loss.png'))
```

Sources: [examples/mnist/train_mnist.py:113-121](). [examples/imagenet/train_imagenet.py:166]().

## Training Workflow

The typical workflow for training a model with Chainer's training system follows these steps:

```mermaid
sequenceDiagram
    participant U as User Code
    participant T as Trainer
    participant Up as Updater
    participant O as Optimizer
    participant M as Model
    participant E as Extensions
    
    U->>M: Define model architecture
    U->>O: Create optimizer
    U->>O: Setup optimizer with model
    U->>Up: Create updater with iterator and optimizer
    U->>T: Create trainer with updater
    U->>E: Register extensions with trainer
    U->>T: Start training with run()
    
    loop For each iteration
        T->>Up: Update model parameters
        Up->>M: Forward pass (compute loss)
        M-->>Up: Return loss
        Up->>M: Backward pass (compute gradients)
        Up->>O: Update parameters with gradients
        T->>E: Execute extensions (based on triggers)
    end
```

**Typical Training Workflow**

Sources: [examples/mnist/train_mnist.py:32-143](). [examples/imagenet/train_imagenet.py:148-183]().

### Basic Training Example

Here's a minimal example of setting up training for an MNIST classifier:

```python
# Set up a model
model = L.Classifier(MLP(args.unit, 10))
model.to_device(device)

# Set up an optimizer
optimizer = chainer.optimizers.Adam()
optimizer.setup(model)

# Create iterators for dataset
train_iter = chainer.iterators.SerialIterator(train, args.batchsize)
test_iter = chainer.iterators.SerialIterator(test, args.batchsize,
                                            repeat=False, shuffle=False)

# Set up a trainer
updater = training.updaters.StandardUpdater(
    train_iter, optimizer, device=device)
trainer = training.Trainer(updater, (args.epoch, 'epoch'), out=args.out)

# Add extensions for evaluation, logging, etc.
trainer.extend(extensions.Evaluator(test_iter, model, device=device))
trainer.extend(extensions.LogReport())
trainer.extend(extensions.PrintReport(
    ['epoch', 'main/loss', 'validation/main/loss',
     'main/accuracy', 'validation/main/accuracy', 'elapsed_time']))
trainer.extend(extensions.ProgressBar())

# Start training
trainer.run()
```

Sources: [examples/mnist/train_mnist.py:71-143]().

## Advanced Training Configurations

### Custom Updaters

For specialized training requirements, you can create custom updaters by inheriting from the base `Updater` class and overriding the `update_core` method. For example, the `BPTTUpdater` in the PTB example implements truncated backpropagation through time:

```python
class BPTTUpdater(training.updaters.StandardUpdater):
    def __init__(self, train_iter, optimizer, bprop_len, device):
        super(BPTTUpdater, self).__init__(
            train_iter, optimizer, device=device)
        self.bprop_len = bprop_len

    def update_core(self):
        loss = 0
        train_iter = self.get_iterator('main')
        optimizer = self.get_optimizer('main')

        # Progress the dataset iterator for bprop_len words
        for i in range(self.bprop_len):
            batch = train_iter.__next__()
            x, t = self.converter(batch, self.device)
            loss += optimizer.target(x, t)

        optimizer.target.cleargrads()  # Clear the parameter gradients
        loss.backward()  # Backprop
        loss.unchain_backward()  # Truncate the graph
        optimizer.update()  # Update the parameters
```

Sources: [examples/ptb/train_ptb.py:141-172]().

### Data Parallel Training

Chainer supports data parallelism using the `ParallelUpdater`:

```python
updater = training.updaters.ParallelUpdater(
    train_iter,
    optimizer,
    devices={'main': device0, 'second': device1},
)
```

This distributes the training batch across multiple devices, computes gradients on each device, and then combines them before updating the model.

Sources: [examples/mnist/train_mnist_data_parallel.py:71-77]().

### Model Parallel Training

For large models that cannot fit on a single device, Chainer supports model parallelism where different parts of the model are placed on different devices:

```python
class ParallelMLP(chainer.Chain):
    def __init__(self, n_units, n_out, device0, device1):
        super(ParallelMLP, self).__init__()
        self.device0 = device0
        self.device1 = device1

        with self.init_scope():
            self.first0 = train_mnist.MLP(n_units // 2, n_units)
            self.first1 = train_mnist.MLP(n_units // 2, n_units)
            self.first0.to_device(device0)
            self.first1.to_device(device1)
            # ... rest of model definition ...
```

Sources: [examples/mnist/train_mnist_model_parallel.py:17-61]().

### Custom Training Loops

For complete control over the training process, you can implement custom training loops without using the Trainer class:

```python
while train_iter.epoch < args.epoch:
    batch = train_iter.next()
    x, t = convert.concat_examples(batch, device)
    optimizer.update(model, x, t)
    
    if train_iter.is_new_epoch:
        # Evaluation at the end of each epoch
        with configuration.using_config('train', False):
            with chainer.using_config('enable_backprop', False):
                # Evaluate on test data
```

This approach provides maximum flexibility at the cost of more verbose code.

Sources: [examples/mnist/train_mnist_custom_loop.py:88-119](). [examples/ptb/train_ptb_custom_loop.py:124-158]().

## Serialization and Resuming Training

Chainer provides mechanisms to save and load the state of models, optimizers, and trainers, allowing training to be resumed from a specific point:

```python
# Save model and optimizer
serializers.save_npz('model.npz', model)
serializers.save_npz('optimizer.npz', optimizer)

# Load model and optimizer
serializers.load_npz('model.npz', model)
serializers.load_npz('optimizer.npz', optimizer)

# Resume training from snapshot
chainer.serializers.load_npz('snapshot.npz', trainer)
```

The `snapshot` extension handles this automatically during training.

Sources: [examples/mnist/train_mnist.py:106-107](). [examples/imagenet/train_imagenet.py:167-169](). [examples/mnist/train_mnist_custom_loop.py:122-128]().

## Device Abstraction in Training

Chainer's training system works seamlessly with different devices (CPU, GPU, multiple GPUs) through its device abstraction layer:

```python
device = chainer.get_device(args.device)
device.use()

model.to_device(device)
updater = training.updaters.StandardUpdater(
    train_iter, optimizer, device=device)
```

This allows training code to be written once and run on any supported hardware.

Sources: [examples/mnist/train_mnist.py:60-73](). [examples/mnist/train_mnist.py:86-89]().

## Summary

Chainer's training system provides a flexible, extensible framework for neural network training. Key components include:

1. **Trainer**: Manages the training loop and extensions
2. **Updater**: Handles parameter updates with mini-batches
3. **Extensions**: Add functionality like evaluation, logging, visualization
4. **Iterators**: Provide data in mini-batches
5. **Device abstraction**: Enables seamless execution across different hardware

The system supports advanced use cases such as custom updaters, parallel training, resuming from snapshots, and custom training loops, making it adaptable to a wide range of machine learning tasks.

Sources: [examples/mnist/train_mnist.py](). [chainer/training/__init__.py](). [chainer/training/updater.py]().

---

# Page: Trainer and Updater

# Trainer and Updater

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/training/__init__.py](chainer/training/__init__.py)
- [chainer/training/updater.py](chainer/training/updater.py)
- [examples/cifar/train_cifar_custom_loop.py](examples/cifar/train_cifar_custom_loop.py)
- [examples/imagenet/compute_mean.py](examples/imagenet/compute_mean.py)
- [examples/imagenet/train_imagenet.py](examples/imagenet/train_imagenet.py)
- [examples/mnist/train_mnist.py](examples/mnist/train_mnist.py)
- [examples/mnist/train_mnist_custom_loop.py](examples/mnist/train_mnist_custom_loop.py)
- [examples/mnist/train_mnist_data_parallel.py](examples/mnist/train_mnist_data_parallel.py)
- [examples/mnist/train_mnist_model_parallel.py](examples/mnist/train_mnist_model_parallel.py)
- [examples/modelzoo/download_mean_file.py](examples/modelzoo/download_mean_file.py)
- [examples/modelzoo/download_model.py](examples/modelzoo/download_model.py)
- [examples/modelzoo/evaluate_caffe_net.py](examples/modelzoo/evaluate_caffe_net.py)
- [examples/ptb/gentxt.py](examples/ptb/gentxt.py)
- [examples/ptb/train_ptb.py](examples/ptb/train_ptb.py)
- [examples/ptb/train_ptb_custom_loop.py](examples/ptb/train_ptb_custom_loop.py)
- [examples/sentiment/download.py](examples/sentiment/download.py)
- [examples/sentiment/train_sentiment.py](examples/sentiment/train_sentiment.py)
- [examples/word2vec/search.py](examples/word2vec/search.py)
- [examples/word2vec/train_word2vec.py](examples/word2vec/train_word2vec.py)

</details>



## Purpose and Scope

This document describes the Trainer and Updater components in the Chainer framework, which are central to the training system architecture. These components provide a structured way to train neural networks, handling the iterative process of updating model parameters and managing the overall training workflow. For information about extensions that can be used with the Trainer, see [Extensions and Serialization](#6.2).

## Overview

The Trainer orchestrates the entire training process, while the Updater performs the actual parameter updates at each iteration. Together, they form a flexible system that supports various training scenarios, from simple supervised learning to complex recurrent neural networks and distributed training.

```mermaid
graph TD
    subgraph "Training System"
        A["Trainer"] --> B["Updater"]
        B --> C["StandardUpdater"]
        B --> D["ParallelUpdater"]
        A --> E["Extensions"]
        E --> E1["Evaluator"]
        E --> E2["LogReport"]
        E --> E3["PrintReport"]
        E --> E4["ProgressBar"]
        E --> E5["Snapshot"]
    end
    
    C --> F["Iterator"]
    C --> G["Optimizer"]
    D --> H["Multiple Devices"]
    
    F --> I["Dataset"]
    G --> J["Model"]
```

Sources: [examples/mnist/train_mnist.py:86-89](), [examples/imagenet/train_imagenet.py:152-154](), [chainer/training/updater.py]()

## Trainer Class

The Trainer class manages the overall training process and serves as the central component that coordinates all training activities.

### Key Features

- Runs the training process for a specified number of iterations or epochs
- Manages the execution of extensions at appropriate timing
- Handles serialization for checkpointing and resuming training

### Core Components

| Component | Description |
|-----------|-------------|
| `updater` | An instance of the Updater class that performs parameter updates |
| `stop_trigger` | A trigger that determines when to stop training (e.g., `(20, 'epoch')` for 20 epochs) |
| `out` | Output directory where results and snapshots are saved |
| `extensions` | Additional components that extend the trainer's functionality |

### Basic Usage

```python
# Set up a trainer with an updater to run for 20 epochs
trainer = training.Trainer(updater, (args.epoch, 'epoch'), out=args.out)

# Add extensions to the trainer
trainer.extend(extensions.Evaluator(test_iter, model, device=device))
trainer.extend(extensions.LogReport())
trainer.extend(extensions.PrintReport([...]))
trainer.extend(extensions.ProgressBar())

# Run the training process
trainer.run()
```

Sources: [examples/mnist/train_mnist.py:89-143](), [examples/imagenet/train_imagenet.py:154-183]()

## Updater Classes

Updaters are responsible for updating model parameters at each iteration. Chainer provides several updater implementations that cater to different training scenarios.

```mermaid
classDiagram
    class Updater {
        +update()
        +get_optimizer(name)
        +get_iterator(name)
        +serialize(serializer)
    }
    
    class StandardUpdater {
        -converter
        -device
        -iterator
        -optimizer
        +update_core()
    }
    
    class ParallelUpdater {
        -devices
        +update_core()
    }
    
    class BPTTUpdater {
        -bprop_len
        +update_core()
    }
    
    Updater <|-- StandardUpdater
    Updater <|-- ParallelUpdater
    StandardUpdater <|-- BPTTUpdater
```

### Updater (Base Class)

The abstract base class that defines the interface for all updaters.

Key methods:
- `update()`: Updates the parameters of the target model
- `get_optimizer(name)`: Returns the optimizer object
- `get_iterator(name)`: Returns the iterator object
- `serialize(serializer)`: Serializes the updater state

Sources: [chainer/training/updater.py]()

### StandardUpdater

The standard implementation that updates the model using a single iterator and optimizer.

```python
# Create a standard updater
updater = training.updaters.StandardUpdater(
    train_iter, optimizer, device=device)
```

The `StandardUpdater` handles:
1. Getting a mini-batch from the iterator
2. Converting the mini-batch to the appropriate format using a converter function
3. Passing the data to the model and computing the loss
4. Computing gradients and updating the model parameters

Sources: [examples/mnist/train_mnist.py:86-88](), [examples/imagenet/train_imagenet.py:152-153]()

### ParallelUpdater

An extension of `StandardUpdater` that supports data-parallel training across multiple devices.

```python
# Create a parallel updater for multi-device training
updater = training.updaters.ParallelUpdater(
    train_iter,
    optimizer,
    devices={'main': device0, 'second': device1},
)
```

The `ParallelUpdater`:
1. Splits the mini-batch across multiple devices
2. Computes forward and backward passes in parallel
3. Aggregates gradients before updating the model

Sources: [examples/mnist/train_mnist_data_parallel.py:71-77]()

### Custom Updaters

Chainer allows creating custom updaters by subclassing the base `Updater` class or `StandardUpdater`. A common example is the `BPTTUpdater` used for recurrent neural network training:

```python
class BPTTUpdater(training.updaters.StandardUpdater):
    def __init__(self, train_iter, optimizer, bprop_len, device):
        super(BPTTUpdater, self).__init__(
            train_iter, optimizer, device=device)
        self.bprop_len = bprop_len

    # Override the update_core method to implement BPTT
    def update_core(self):
        loss = 0
        train_iter = self.get_iterator('main')
        optimizer = self.get_optimizer('main')

        # Process multiple batches for truncated BPTT
        for i in range(self.bprop_len):
            batch = train_iter.__next__()
            x, t = self.converter(batch, self.device)
            loss += optimizer.target(x, t)

        optimizer.target.cleargrads()  # Clear gradients
        loss.backward()  # Backpropagate
        loss.unchain_backward()  # Truncate the graph
        optimizer.update()  # Update parameters
```

Sources: [examples/ptb/train_ptb.py:141-172]()

## Training Workflow

The following diagram illustrates the typical workflow when using the Trainer and Updater:

```mermaid
sequenceDiagram
    participant User
    participant Trainer
    participant Updater
    participant Iterator
    participant Optimizer
    participant Extensions
    
    User->>Trainer: Create Trainer(updater, stop_trigger)
    User->>Trainer: Add extensions
    User->>Trainer: run()
    
    loop Until stop_trigger is satisfied
        Trainer->>Updater: update()
        Updater->>Iterator: Get mini-batch
        Updater->>Optimizer: Update model with mini-batch
        Trainer->>Extensions: Trigger extensions if conditions met
    end
```

### Setting Up Training

1. Define the model
2. Set up an optimizer for the model
3. Create a dataset iterator
4. Create an updater with the iterator and optimizer
5. Create a trainer with the updater and a stop trigger
6. Add extensions to the trainer for evaluation, logging, etc.
7. Run the trainer

```python
# 1. Define model
model = L.Classifier(MLP(args.unit, 10))
model.to_device(device)

# 2. Set up optimizer
optimizer = chainer.optimizers.Adam()
optimizer.setup(model)

# 3. Create iterators
train_iter = chainer.iterators.SerialIterator(train, args.batchsize)
test_iter = chainer.iterators.SerialIterator(test, args.batchsize,
                                           repeat=False, shuffle=False)

# 4. Create updater
updater = training.updaters.StandardUpdater(train_iter, optimizer, device=device)

# 5. Create trainer
trainer = training.Trainer(updater, (args.epoch, 'epoch'), out=args.out)

# 6. Add extensions
trainer.extend(extensions.Evaluator(test_iter, model, device=device))
trainer.extend(extensions.LogReport())
trainer.extend(extensions.PrintReport([...]))
trainer.extend(extensions.ProgressBar())

# 7. Run trainer
trainer.run()
```

Sources: [examples/mnist/train_mnist.py:68-143]()

## Example Use Cases

### Basic Training (MNIST)

The MNIST example demonstrates a basic training setup:

```python
updater = training.updaters.StandardUpdater(
    train_iter, optimizer, device=device)
trainer = training.Trainer(updater, (args.epoch, 'epoch'), out=args.out)

# Add extensions for evaluation, logging, visualization, etc.
trainer.extend(extensions.Evaluator(test_iter, model, device=device))
trainer.extend(extensions.LogReport())
trainer.extend(extensions.PrintReport([
    'epoch', 'main/loss', 'validation/main/loss',
    'main/accuracy', 'validation/main/accuracy', 'elapsed_time']))
trainer.extend(extensions.ProgressBar())

trainer.run()
```

Sources: [examples/mnist/train_mnist.py:86-143]()

### Multi-Device Training (Data Parallel)

For using multiple GPUs in a data-parallel fashion:

```python
updater = training.updaters.ParallelUpdater(
    train_iter,
    optimizer,
    devices={'main': device0, 'second': device1},
)
trainer = training.Trainer(updater, (args.epoch, 'epoch'), out=args.out)
```

Sources: [examples/mnist/train_mnist_data_parallel.py:71-78]()

### Recurrent Neural Network Training (PTB)

The Penn Treebank example shows using a custom updater for RNNs:

```python
updater = BPTTUpdater(train_iter, optimizer, args.bproplen, device)
trainer = training.Trainer(updater, (args.epoch, 'epoch'), out=args.out)

# Special evaluation handling for RNNs
eval_model = model.copy()  # Model with shared params but distinct states
eval_rnn = eval_model.predictor
trainer.extend(extensions.Evaluator(
    val_iter, eval_model, device=device,
    # Reset the RNN state at the beginning of each evaluation
    eval_hook=lambda _: eval_rnn.reset_state()))
```

Sources: [examples/ptb/train_ptb.py:249-257]()

## Custom Training Loops

While the Trainer and Updater system provides a structured way to train models, Chainer also supports writing custom training loops when more control is needed. Custom loops manually implement the iteration, loss computation, and optimization steps:

```python
while train_iter.epoch < args.epoch:
    batch = train_iter.next()
    x, t = convert.concat_examples(batch, device)
    optimizer.update(model, x, t)
    
    if train_iter.is_new_epoch:
        # Evaluation code
        # ...
```

For examples of custom training loops, see the `*_custom_loop.py` files in the examples directory.

Sources: [examples/mnist/train_mnist_custom_loop.py:88-119](), [examples/ptb/train_ptb_custom_loop.py:127-163]()

## Conclusion

The Trainer and Updater classes form the core of Chainer's training system, providing a flexible and extensible framework for training neural networks. The design separates the parameter update mechanism (Updater) from the training management (Trainer), making it easy to customize either part independently. This architecture supports a wide range of training scenarios, from simple supervised learning to advanced techniques like truncated backpropagation through time and data-parallel training across multiple devices.

---

# Page: Extensions and Serialization

# Extensions and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/computational_graph.py](chainer/computational_graph.py)
- [chainer/serializer.py](chainer/serializer.py)
- [chainer/serializers/__init__.py](chainer/serializers/__init__.py)
- [chainer/serializers/hdf5.py](chainer/serializers/hdf5.py)
- [chainer/serializers/npz.py](chainer/serializers/npz.py)
- [chainer/training/extensions/parameter_statistics.py](chainer/training/extensions/parameter_statistics.py)
- [docs/image/googlenet.png](docs/image/googlenet.png)
- [docs/source/reference/graph.rst](docs/source/reference/graph.rst)
- [docs/source/reference/serializers.rst](docs/source/reference/serializers.rst)
- [tests/chainer_tests/serializers_tests/test_hdf5.py](tests/chainer_tests/serializers_tests/test_hdf5.py)
- [tests/chainer_tests/serializers_tests/test_npz.py](tests/chainer_tests/serializers_tests/test_npz.py)
- [tests/chainer_tests/test_computational_graph.py](tests/chainer_tests/test_computational_graph.py)
- [tests/chainer_tests/training_tests/extensions_tests/test_parameter_statistics.py](tests/chainer_tests/training_tests/extensions_tests/test_parameter_statistics.py)

</details>



This page documents Chainer's extension system for customizing training behavior and its serialization system for saving and loading model parameters and training states. Both systems are core components of Chainer's training infrastructure, enabling model persistence, training monitoring, and custom training workflows.

For information about the overall training system, see [Training System](#6) and [Trainer and Updater](#6.1).

## 1. Serialization System

Chainer's serialization system provides a consistent interface for saving and loading models and training states, with support for multiple file formats.

```mermaid
graph TD
    subgraph "Serialization Base Classes"
        A["AbstractSerializer"] --> B["Serializer"]
        A --> C["Deserializer"]
    end
    
    subgraph "Concrete Implementations"
        B --> D["DictionarySerializer"]
        B --> E["HDF5Serializer"]
        C --> F["NpzDeserializer"]
        C --> G["HDF5Deserializer"]
    end
    
    subgraph "Helper Functions"
        H["save_npz"] --> D
        I["load_npz"] --> F
        J["save_hdf5"] --> E
        K["load_hdf5"] --> G
    end
    
    L["serialize"] --> D
```

Sources: 
- [chainer/serializer.py:1-84]()
- [chainer/serializers/__init__.py:1-9]()
- [chainer/serializers/npz.py:24-244]()
- [chainer/serializers/hdf5.py:30-197]()

### 1.1 Serialization Base Classes

Chainer defines a hierarchy of abstract classes that form the foundation of its serialization system:

- `AbstractSerializer`: The base interface for all serializers and deserializers
- `Serializer`: Extends AbstractSerializer for saving objects
- `Deserializer`: Extends AbstractSerializer for loading objects

These classes define two key methods:
- `__getitem__(key)`: Returns a child serializer for hierarchical serialization
- `__call__(key, value)`: Serializes or deserializes a value by the given name

```mermaid
classDiagram
    class AbstractSerializer {
        +__getitem__(key)
        +__call__(key, value)
    }
    
    class Serializer {
        +save(obj)
    }
    
    class Deserializer {
        +load(obj)
    }
    
    AbstractSerializer <|-- Serializer
    AbstractSerializer <|-- Deserializer
```

Sources:
- [chainer/serializer.py:1-84]()

### 1.2 NPZ Format Serialization

NPZ (NumPy Zipped) is the standard serialization format in Chainer, using NumPy's array storage capabilities:

- `DictionarySerializer`: Serializes objects to a dictionary that can be saved to NPZ
- `NpzDeserializer`: Deserializes objects from an NPZ file
- Helper functions:
  - `save_npz(file, obj, compression=True)`: Saves an object to an NPZ file
  - `load_npz(file, obj, path='', strict=True, ignore_names=None)`: Loads an object from an NPZ file

NPZ serialization has two stages:
1. Convert the object hierarchy to a flat dictionary of arrays
2. Save the dictionary to an NPZ file

```python
# Example usage
import chainer
from chainer import serializers

model = MyModel()
# Save
serializers.save_npz('model.npz', model)
# Load
serializers.load_npz('model.npz', model)
```

Sources:
- [chainer/serializers/npz.py:24-244]()
- [tests/chainer_tests/serializers_tests/test_npz.py:23-681]()

### 1.3 HDF5 Format Serialization

HDF5 is an alternative format that supports hierarchical datasets:

- `HDF5Serializer`: Serializes objects to HDF5 groups and datasets
- `HDF5Deserializer`: Deserializes objects from HDF5 format
- Helper functions:
  - `save_hdf5(filename, obj, compression=4)`: Saves an object to an HDF5 file
  - `load_hdf5(filename, obj)`: Loads an object from an HDF5 file

```python
# Example usage
import chainer
from chainer import serializers

model = MyModel()
# Save
serializers.save_hdf5('model.h5', model)
# Load
serializers.load_hdf5('model.h5', model)
```

Sources:
- [chainer/serializers/hdf5.py:30-197]()
- [tests/chainer_tests/serializers_tests/test_hdf5.py:36-474]()

### 1.4 Serialization Hierarchy

Chainer's serialization system maps object hierarchies to serialization formats:

```mermaid
graph TD
    subgraph "Object Hierarchy"
        A["Chain"] --> B["Child Link 1"]
        A --> C["Child Link 2"]
        B --> D["Parameter W"]
        B --> E["Parameter b"]
        C --> F["Parameter W"]
    end
    
    subgraph "NPZ Format"
        G["model.npz"] --> H["child_link_1/W"]
        G --> I["child_link_1/b"]
        G --> J["child_link_2/W"]
    end
    
    subgraph "HDF5 Format"
        K["model.h5"] --> L["child_link_1"]
        L --> M["W"]
        L --> N["b"]
        K --> O["child_link_2"]
        O --> P["W"]
    end
```

The path in the serialized file reflects the access path in the object hierarchy.

Sources:
- [tests/chainer_tests/serializers_tests/test_npz.py:557-681]()
- [tests/chainer_tests/serializers_tests/test_hdf5.py:378-457]()

## 2. Extension System

Extensions in Chainer customize the training process by adding functionality like logging, evaluation, and visualization.

```mermaid
graph TD
    subgraph "Training System"
        A["Trainer"] --> B["Updater"]
        A --> C["Extensions"]
    end
    
    subgraph "Extension Types"
        C --> D["Evaluator"]
        C --> E["LogReport"]
        C --> F["PrintReport"]
        C --> G["ProgressBar"]
        C --> H["ParameterStatistics"]
        C --> I["Snapshot"]
        C --> J["Custom Extensions"]
    end
```

Extensions are called at specific points during training (usually after each iteration or epoch) and can modify training behavior or collect and report data.

Sources:
- [chainer/training/extensions/parameter_statistics.py:22-177]()

### 2.1 ParameterStatistics Extension

The `ParameterStatistics` extension monitors and reports statistics about model parameters during training:

```mermaid
classDiagram
    class Extension {
        +__call__(trainer)
    }
    
    class ParameterStatistics {
        +default_statistics
        +__init__(links, statistics, report_params, report_grads, prefix, trigger, skip_nan_params)
        +__call__(trainer)
        +register_statistics(name, function)
    }
    
    Extension <|-- ParameterStatistics
```

Key features:
- Monitors weights, biases, and gradients
- Computes statistics like mean, standard deviation, min, max
- Reports statistics at specified intervals

Example usage:
```python
from chainer.training import extensions

# Report parameter statistics for 'model' at each epoch
trainer.extend(extensions.ParameterStatistics(model))
```

Sources:
- [chainer/training/extensions/parameter_statistics.py:22-177]()
- [tests/chainer_tests/training_tests/extensions_tests/test_parameter_statistics.py:15-182]()

### 2.2 Integration with Serialization

Extensions can use serialization to save and load their state. The extension system also includes the `snapshot` extension for saving model state during training:

```mermaid
graph TD
    subgraph "Training Lifecycle"
        A["Initialize Trainer"] --> B["Train"]
        B --> C["Create Snapshot"] 
        C --> B
        B --> D["Finish Training"]
    end
    
    subgraph "Snapshot Creation"
        C --> E["Serialize Trainer State"]
        E --> F["Save to File"]
    end
    
    subgraph "Training Resumption"
        G["Load Snapshot"] --> H["Deserialize State"]
        H --> I["Resume Training"]
    end
```

Snapshots can be saved in either NPZ or HDF5 format, determined by the file extension.

This mechanism enables checkpointing and resuming training, which is important for long training runs.

## 3. Computational Graph Serialization

Chainer also provides tools for visualizing and persisting computational graphs:

```mermaid
graph TD
    subgraph "Computational Graph Building"
        A["Variables/Functions"] --> B["build_computational_graph()"]
        B --> C["ComputationalGraph Object"]
    end
    
    subgraph "Graph Serialization"
        C --> D["graph.dump()"]
        D --> E["DOT Format Graph"]
    end
    
    subgraph "Visualization"
        E --> F["Graphviz Tool"]
        F --> G["Visual Graph Representation"]
    end
```

The computational graph can be serialized to DOT language format, which can be visualized using tools like Graphviz.

Example:
```python
import chainer.computational_graph as cg

# Build graph from output variable y
graph = cg.build_computational_graph([y])

# Serialize to DOT format
with open('graph.dot', 'w') as f:
    f.write(graph.dump())
```

Sources:
- [chainer/computational_graph.py:12-340]()
- [tests/chainer_tests/test_computational_graph.py:12-284]()
- [docs/source/reference/graph.rst:1-33]()

## 4. Serialization Implementation Details

### 4.1 Custom Object Serialization

To make an object serializable, it should implement the `serialize(serializer)` method that defines how to save and load its state:

```python
def serialize(self, serializer):
    # Save/load parameters
    self.param = serializer('param', self.param)
    # Save/load nested objects
    self.nested.serialize(serializer['nested'])
```

When `serializer` is a `Serializer`, this method saves the object state. When it's a `Deserializer`, the same method loads the state.

### 4.2 Handling Different Array Types

Chainer's serializers handle different array types:

- NumPy arrays
- CuPy arrays (GPU)
- ChainerX arrays
- Intel64 arrays

When saving, arrays are converted to CPU NumPy arrays. When loading, data is appropriately transferred to the target array's device.

Sources:
- [chainer/serializers/npz.py:155-210]()
- [chainer/serializers/hdf5.py:152-169]()

### 4.3 Strict and Non-strict Loading

Deserializers support both strict and non-strict loading:

- Strict mode (default): Raises an error when an expected value is not found
- Non-strict mode: Ignores missing values, allowing loading into models with different structures

This is useful when loading parameters into a model that has evolved since the data was saved.

```python
# Non-strict loading
serializers.load_npz('model.npz', model, strict=False)
```

Sources:
- [chainer/serializers/npz.py:141-157]()
- [tests/chainer_tests/serializers_tests/test_npz.py:229-252]()

## 5. Best Practices

### 5.1 Choosing a Serialization Format

- **NPZ**:
  - Advantages: Works in all environments, smaller file size with compression
  - Use case: General model saving, distributing models

- **HDF5**:
  - Advantages: Better for hierarchical data, supports appending
  - Use case: When you need to incrementally update saved data

### 5.2 Extension Configuration

When using extensions with serialization:

- Configure appropriate triggers for serialization to balance checkpointing frequency with performance
- Use prefixes to organize reported statistics
- Consider using non-strict loading when resuming training with modified models

### 5.3 Error Handling

Handle serialization errors appropriately, especially when:
- Loading models between different versions of Chainer
- Transferring models between different devices
- Modifying model architecture

For robust applications, always wrap serialization operations in try-except blocks.

Sources:
- [chainer/serializers/npz.py:157-210]()
- [chainer/serializers/hdf5.py:145-169]()
- [tests/chainer_tests/serializers_tests/test_npz.py:204-218]()

This documentation should provide a comprehensive overview of Chainer's extensions and serialization systems, their integration, and best practices for using them effectively.

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/links/model/vision/googlenet.py](chainer/links/model/vision/googlenet.py)
- [chainer/links/model/vision/resnet.py](chainer/links/model/vision/resnet.py)
- [chainer/links/model/vision/vgg.py](chainer/links/model/vision/vgg.py)
- [chainer/utils/imgproc.py](chainer/utils/imgproc.py)
- [examples/imagenet/resnet50.py](examples/imagenet/resnet50.py)
- [examples/imagenet/resnext50.py](examples/imagenet/resnext50.py)
- [tests/chainer_tests/links_tests/model_tests/test_vision.py](tests/chainer_tests/links_tests/model_tests/test_vision.py)

</details>



This page provides a comprehensive overview of the pre-trained neural network models available in Chainer for computer vision tasks. These models have been trained on the ImageNet dataset and can be used for inference, feature extraction, and fine-tuning.

## Available Pre-trained Models

Chainer offers several state-of-the-art pre-trained convolutional neural network models:

| Model Family | Variants | Description |
|-------------|----------|-------------|
| ResNet | 50, 101, 152 layers | Deep residual networks with skip connections |
| VGG | 16, 19 layers | Very deep convolutional networks with small filters |
| GoogLeNet | Single variant | Inception-v1 architecture with parallel convolutional paths |

### Model Implementation Hierarchy

```mermaid
graph TD
    subgraph "Base Class"
        Link["link.Chain"]
    end
    
    subgraph "Model Base Classes"
        ResNetLayers["ResNetLayers"] --> Link
        VGGLayers["VGGLayers"] --> Link
        GoogLeNet["GoogLeNet"] --> Link
    end
    
    subgraph "Concrete Model Implementations"
        ResNet50["ResNet50Layers"] --> ResNetLayers
        ResNet101["ResNet101Layers"] --> ResNetLayers
        ResNet152["ResNet152Layers"] --> ResNetLayers
        VGG16["VGG16Layers"] --> VGGLayers
        VGG19["VGG19Layers"] --> VGGLayers
    end
```

Sources: [chainer/links/model/vision/resnet.py:36-477](), [chainer/links/model/vision/vgg.py:34-408](), [chainer/links/model/vision/googlenet.py:38-421]()

## Model Architecture Details

### ResNet Models

Chainer provides three variants of ResNet with different depths:

1. **ResNet50Layers**: 50-layer model with 25,557,096 parameters
2. **ResNet101Layers**: 101-layer model with 44,549,224 parameters
3. **ResNet152Layers**: 152-layer model with 60,192,872 parameters

The ResNet models are implemented as a hierarchy of building blocks:

```mermaid
graph TD
    subgraph "ResNet Components"
        ResNetLayers["ResNetLayers"] --> BuildingBlock["BuildingBlock"]
        BuildingBlock --> BottleneckA["BottleneckA (downsampling)"]
        BuildingBlock --> BottleneckB["BottleneckB (identity)"]
    end
    
    subgraph "Network Structure"
        Input["Input Image"] --> Conv1["conv1: 7x7 Conv, 64"]
        Conv1 --> BN1["bn1: BatchNorm"]
        BN1 --> Pool1["pool1: 3x3 MaxPool, /2"]
        Pool1 --> Res2["res2: BuildingBlock 64→256"]
        Res2 --> Res3["res3: BuildingBlock 256→512"]
        Res3 --> Res4["res4: BuildingBlock 512→1024"]
        Res4 --> Res5["res5: BuildingBlock 1024→2048"]
        Res5 --> Pool5["pool5: Global AvgPool"]
        Pool5 --> FC6["fc6: FC 2048→1000"]
        FC6 --> Prob["prob: Softmax"]
    end
```

Sources: [chainer/links/model/vision/resnet.py:112-119](), [chainer/links/model/vision/resnet.py:529-666]()

### VGG Models

VGG models use a series of 3×3 convolutional layers followed by max pooling:

1. **VGG16Layers**: 16-layer model (13 convolutional, 3 fully-connected)
2. **VGG19Layers**: 19-layer model (16 convolutional, 3 fully-connected)

### GoogLeNet

GoogLeNet (Inception-v1) uses Inception modules with parallel convolutions of different filter sizes.

## Common Model Interface

All pre-trained models share a common interface for using them:

```mermaid
graph LR
    subgraph "Model Methods"
        forward["forward(x, layers)"]
        extract["extract(images, layers)"]
        predict["predict(images, oversample)"]
    end
    
    subgraph "Input Processing"
        prepare["prepare(image, size)"]
    end
    
    subgraph "Workflow"
        Image["Input Images"] --> prepare
        prepare --> ProcessedImg["Processed Tensors"]
        ProcessedImg --> extract
        ProcessedImg --> predict
        extract --> Features["Feature Maps"]
        predict --> Probabilities["Class Probabilities"]
    end
```

Sources: [chainer/links/model/vision/resnet.py:170-294](), [chainer/links/model/vision/vgg.py:162-288](), [chainer/links/model/vision/googlenet.py:186-324]()

## Loading Pre-trained Models

All model classes accept a `pretrained_model` parameter with the following options:

1. `'auto'`: Automatically downloads and converts the caffemodel
2. Path to a `.npz` file: Loads weights from the specified file
3. `None`: Initializes with random weights using the default initializer

Example for ResNet50:

```python
# Auto-download and use pre-trained weights
model = resnet.ResNet50Layers(pretrained_model='auto')

# Load from a specific file
model = resnet.ResNet50Layers(pretrained_model='/path/to/resnet50.npz')

# Initialize with random weights
model = resnet.ResNet50Layers(pretrained_model=None)
```

Sources: [chainer/links/model/vision/resnet.py:354-358](), [chainer/links/model/vision/vgg.py:333-334](), [chainer/links/model/vision/googlenet.py:92-133]()

## Feature Extraction

All models provide an `extract` method to extract features from specified layers:

```python
# Extract features from the 'pool5' layer of a ResNet model
features = model.extract([image], layers=['pool5'])

# Extract features from multiple layers of a VGG model
features = model.extract([image], layers=['conv4_1', 'fc6'])
```

The `extract` method automatically prepares images (resizing, normalization, channel conversion) before feature extraction.

Sources: [chainer/links/model/vision/resnet.py:209-262](), [chainer/links/model/vision/vgg.py:203-255](), [chainer/links/model/vision/googlenet.py:239-291]()

## Image Preparation

Before passing images to the models, they must be preprocessed using the model-specific `prepare` function:

```python
from chainer.links.model.vision import resnet
from PIL import Image

# Load an image
img = Image.open('image.jpg')

# Prepare for ResNet (resizes to 224x224, converts RGB to BGR, subtracts mean)
x = resnet.prepare(img)
```

Each model family has its own `prepare` function with specific preprocessing steps:

| Model | Preparation Details |
|-------|---------------------|
| ResNet | Resize to 224×224, RGB to BGR, subtract [103.063, 115.903, 123.152] |
| VGG | Resize to 224×224, RGB to BGR, subtract [103.939, 116.779, 123.68] |
| GoogLeNet | Resize to 224×224, RGB to BGR, subtract [104.0, 117.0, 123.0] |

Sources: [chainer/links/model/vision/resnet.py:480-526](), [chainer/links/model/vision/vgg.py:440-482](), [chainer/links/model/vision/googlenet.py:327-368]()

## Image Classification

To classify images, use the `predict` method:

```python
# Predict class probabilities for a single image
probabilities = model.predict([image])

# Predict with oversampling (10 crops: center, corners, and mirrors)
probabilities = model.predict([image], oversample=True)
```

The `predict` method returns a variable containing class probabilities for the 1000 ImageNet classes.

When `oversample=True`, the model computes predictions on 10 different crops of the image (center, corners, and their mirrors) and averages the results. This improves accuracy but increases computation time.

Sources: [chainer/links/model/vision/resnet.py:263-294](), [chainer/utils/imgproc.py:4-31]()

## Available Layers for Feature Extraction

Each model exposes an `available_layers` property that lists all accessible layer names:

```python
# Get available layers
layer_names = model.available_layers
```

Common useful layers for feature extraction:

| Model | Feature Extraction Layers |
|-------|---------------------------|
| ResNet | 'res2', 'res3', 'res4', 'res5', 'pool5' |
| VGG | 'conv1_1' through 'conv5_3', 'fc6', 'fc7' |
| GoogLeNet | 'inception_3a' through 'inception_5b', 'pool5' |

Sources: [chainer/links/model/vision/resnet.py:141-143](), [chainer/links/model/vision/vgg.py:143-145](), [chainer/links/model/vision/googlenet.py:165-167]()

## Converting Caffe Models to NPZ Format

All model classes provide a `convert_caffemodel_to_npz` class method to convert Caffe models to Chainer-compatible format:

```python
from chainer.links.model.vision import resnet

# Convert a ResNet50 caffemodel to npz
resnet.ResNet50Layers.convert_caffemodel_to_npz(
    'ResNet-50-model.caffemodel',
    'resnet50.npz'
)
```

Sources: [chainer/links/model/vision/resnet.py:146-168](), [chainer/links/model/vision/vgg.py:147-161](), [chainer/links/model/vision/googlenet.py:169-184]()

## Fine-tuning Pre-trained Models

Pre-trained models can be fine-tuned for new tasks by:

1. Loading a pre-trained model
2. Extracting features or modifying the model for your specific task
3. Training with a reduced learning rate

Example workflow for fine-tuning:

```python
# 1. Load pre-trained model
model = resnet.ResNet50Layers(pretrained_model='auto')

# 2. Extract features for your dataset
with chainer.using_config('train', False):
    with chainer.using_config('enable_backprop', False):
        features = model.extract(images, layers=['pool5'])

# 3. Use these features with a new classifier or 
# create a new model based on the pre-trained one
```

## Model Performance Comparison

| Model | Parameters | Top-5 ImageNet Accuracy |
|-------|------------|------------------------|
| ResNet50 | 25.6M | 92.0% |
| ResNet101 | 44.5M | 93.3% |
| ResNet152 | 60.2M | 94.1% |
| VGG16 | 138M | 90.1% |
| VGG19 | 144M | 90.9% |
| GoogLeNet | 6.8M | 89.9% |

ResNet50 often provides the best balance between accuracy and computational efficiency for many applications.

Sources: [chainer/links/model/vision/resnet.py:297-353](), [chainer/links/model/vision/resnet.py:361-419](), [chainer/links/model/vision/resnet.py:421-477]()

---

# Page: Vision Models

# Vision Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/links/model/vision/googlenet.py](chainer/links/model/vision/googlenet.py)
- [chainer/links/model/vision/resnet.py](chainer/links/model/vision/resnet.py)
- [chainer/links/model/vision/vgg.py](chainer/links/model/vision/vgg.py)
- [chainer/utils/imgproc.py](chainer/utils/imgproc.py)
- [examples/imagenet/resnet50.py](examples/imagenet/resnet50.py)
- [examples/imagenet/resnext50.py](examples/imagenet/resnext50.py)
- [tests/chainer_tests/links_tests/model_tests/test_vision.py](tests/chainer_tests/links_tests/model_tests/test_vision.py)

</details>



## Purpose and Scope

This document details the pre-trained computer vision models available in Chainer. These models are implementations of popular convolutional neural network architectures (ResNet, VGG, and GoogLeNet) that have been pre-trained on large image datasets like ImageNet. They can be used for feature extraction, transfer learning, and image classification. For information on building custom vision models, see [Core Components](#2) and [Functions and Links](#4).

## Model Overview

Chainer provides three main families of vision models, each with different architectures and characteristics:

```mermaid
graph TD
    subgraph "Pre-trained Vision Models"
        A["ResNetLayers"] --> B["ResNet50Layers"]
        A --> C["ResNet101Layers"]
        A --> D["ResNet152Layers"]
        E["VGGLayers"] --> F["VGG16Layers"]
        E --> G["VGG19Layers"]
        H["GoogLeNet"]
    end
    
    subgraph "Common Functionality"
        I["Feature Extraction"]
        J["Class Prediction"]
        K["Pre-trained Weights"]
    end
    
    B -- "implements" --> I
    B -- "implements" --> J
    B -- "loads" --> K
    F -- "implements" --> I
    F -- "implements" --> J
    F -- "loads" --> K
    H -- "implements" --> I
    H -- "implements" --> J
    H -- "loads" --> K
```

Sources: [chainer/links/model/vision/resnet.py:36-476](), [chainer/links/model/vision/vgg.py:34-404](), [chainer/links/model/vision/googlenet.py:38-184]()

## Common Architecture and Functionality

All vision models share similar API patterns:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Vision Model"
    participant Preprocessor as "Image Preprocessor"
    
    User->>Model: "Initialize with pre-trained weights"
    User->>Model: "extract(images, layers=['pool5'])"
    Model->>Preprocessor: "prepare(images)"
    Preprocessor-->>Model: "Preprocessed tensors"
    Model->>Model: "Forward pass to target layers"
    Model-->>User: "Feature map dictionary"
    
    User->>Model: "predict(images, oversample=True)"
    Model->>Preprocessor: "prepare and oversample images"
    Preprocessor-->>Model: "Multiple crops of images"
    Model->>Model: "Forward pass and average predictions"
    Model-->>User: "Class probabilities"
```

Sources: [chainer/links/model/vision/resnet.py:170-294](), [chainer/links/model/vision/vgg.py:162-288](), [chainer/links/model/vision/googlenet.py:186-324]()

### Common Methods

| Method | Purpose | Common Parameters |
|--------|---------|-------------------|
| `forward(x, layers)` | Compute activations for specified layers | `x`: Input variable, `layers`: List of layer names |
| `extract(images, layers, size)` | Extract features from specific layers | `images`: List of images, `layers`: Target layers, `size`: Input size |
| `predict(images, oversample)` | Compute class probabilities | `images`: List of images, `oversample`: Whether to use 10-crop testing |
| `prepare(image, size)` | Preprocess an image for the network | `image`: PIL Image or numpy array, `size`: Target size |

Sources: [chainer/links/model/vision/resnet.py:170-294](), [chainer/links/model/vision/vgg.py:162-288](), [chainer/links/model/vision/googlenet.py:186-324](), [chainer/links/model/vision/resnet.py:480-526]()

## ResNet Models

ResNet (Residual Network) models use skip connections to enable training of very deep networks by addressing the vanishing gradient problem. Chainer implements three variants with different depths.

### Architecture

```mermaid
graph TD
    A["Input"] --> B["conv1: 7x7 Conv"]
    B --> C["bn1: BatchNorm"]
    C --> D["ReLU"]
    D --> E["MaxPool 3x3"]
    E --> F["res2: BuildingBlock"]
    F --> G["res3: BuildingBlock"]
    G --> H["res4: BuildingBlock"]
    H --> I["res5: BuildingBlock"]
    I --> J["Global Average Pooling"]
    J --> K["fc6: Linear(2048, 1000)"]
    
    subgraph "BuildingBlock Structure"
        L["Input"] --> M["BottleneckA (downsampling)"]
        M --> N["BottleneckB"]
        N --> O["BottleneckB"]
        O --> P["..."]
        P --> Q["Output"]
    end
    
    subgraph "Bottleneck Layer"
        R["Input"] --> S["1x1 Conv"]
        S --> T["BatchNorm + ReLU"]
        T --> U["3x3 Conv"]
        U --> V["BatchNorm + ReLU"]
        V --> W["1x1 Conv"]
        W --> X["BatchNorm"]
        R --> Y["Skip Connection"]
        Y --> Z["BatchNorm"]
        X --> AA["Add"]
        Z --> AA
        AA --> AB["ReLU"]
    end
```

Sources: [chainer/links/model/vision/resnet.py:112-119](), [chainer/links/model/vision/resnet.py:529-580](), [chainer/links/model/vision/resnet.py:583-632](), [chainer/links/model/vision/resnet.py:635-666]()

### ResNet Variants

| Model | Layers | Parameters | Top-5 Accuracy (ImageNet) | Key Characteristic |
|-------|--------|------------|--------------------------|-------------------|
| ResNet50 | 50 | 25,557,096 | ~92.0% | Good balance of accuracy and size |
| ResNet101 | 101 | 44,549,224 | ~93.3% | Higher accuracy than ResNet50 |
| ResNet152 | 152 | 60,192,872 | ~93.8% | Highest accuracy among ResNet variants |

Sources: [chainer/links/model/vision/resnet.py:297-358](), [chainer/links/model/vision/resnet.py:361-418](), [chainer/links/model/vision/resnet.py:421-477]()

### Implementation Details

The ResNet implementation in Chainer has several notable features:

- Two downsampling methods controlled by the `downsample_fb` parameter:
  - `False` (default): Original MSRA ResNet with stride 2 on 1×1 convolutions
  - `True`: Facebook ResNet with stride 2 on 3×3 convolutions
- Building blocks composed of Bottleneck layers
- Flexible layer extraction through the `available_layers` property

Sources: [chainer/links/model/vision/resnet.py:75-80](), [chainer/links/model/vision/resnet.py:593-608]()

### Usage Example

```python
from chainer.links.model.vision import resnet

# Create a ResNet50 model with pre-trained weights
model = resnet.ResNet50Layers()

# Extract features from the 'res4' layer
image = ...  # PIL image or numpy array
features = model.extract([image], layers=['res4'])['res4']

# Predict class probabilities
probabilities = model.predict([image])
```

## VGG Models

VGG models are characterized by their simplicity, using only 3x3 convolutional layers stacked on top of each other in increasing depth.

### Architecture

```mermaid
graph TD
    A["Input"] --> B["2x Conv 3x3, 64 + MaxPool"]
    B --> C["2x Conv 3x3, 128 + MaxPool"]
    C --> D["3-4x Conv 3x3, 256 + MaxPool"]
    D --> E["3-4x Conv 3x3, 512 + MaxPool"]
    E --> F["3-4x Conv 3x3, 512 + MaxPool"]
    F --> G["fc6: Linear(512*7*7, 4096)"]
    G --> H["fc7: Linear(4096, 4096)"]
    H --> I["fc8: Linear(4096, 1000)"]
```

Sources: [chainer/links/model/vision/vgg.py:100-120](), [chainer/links/model/vision/vgg.py:338-361](), [chainer/links/model/vision/vgg.py:409-437]()

### VGG Variants

| Model | Convolutional Layers | Total Layers | Parameters | Key Difference |
|-------|----------------------|--------------|------------|----------------|
| VGG16 | 13 | 16 | ~138M | Fewer parameters than VGG19 |
| VGG19 | 16 | 19 | ~144M | Additional conv layer in 3 blocks |

Sources: [chainer/links/model/vision/vgg.py:291-361](), [chainer/links/model/vision/vgg.py:364-437]()

### Implementation Details

The VGG implementation in Chainer:
- Automatically downloads the pre-trained caffemodel when specified as 'auto'
- Converts RGB to BGR and subtracts mean values during preprocessing
- Provides functionality to extract features from any layer in the network

Sources: [chainer/links/model/vision/vgg.py:122-136](), [chainer/links/model/vision/vgg.py:440-482]()

## GoogLeNet Model

GoogLeNet (Inception-v1) is characterized by its use of inception modules that apply multiple convolution and pooling operations in parallel and concatenate the results.

### Architecture

```mermaid
graph TD
    A["Input"] --> B["conv1: 7x7 Conv, 64"]
    B --> C["MaxPool + LRN"]
    C --> D["conv2_reduce: 1x1 Conv, 64"]
    D --> E["conv2: 3x3 Conv, 192"]
    E --> F["MaxPool"]
    F --> G["inception_3a"]
    G --> H["inception_3b"]
    H --> I["MaxPool"]
    I --> J["inception_4a"]
    J --> K["inception_4b"]
    K --> L["inception_4c"]
    L --> M["inception_4d"]
    M --> N["inception_4e"]
    N --> O["MaxPool"]
    O --> P["inception_5a"]
    P --> Q["inception_5b"]
    Q --> R["Global AvgPool"]
    R --> S["loss3_fc: Linear(1024, 1000)"]
    
    subgraph "Inception Module Structure"
        T["Input"] --> U["1x1 Conv Branch"]
        T --> V["1x1 Conv + 3x3 Conv Branch"]
        T --> W["1x1 Conv + 5x5 Conv Branch"]
        T --> X["MaxPool + 1x1 Conv Branch"]
        U --> Y["Concatenate"]
        V --> Y
        W --> Y
        X --> Y
    end
```

Sources: [chainer/links/model/vision/googlenet.py:104-126](), [chainer/links/model/vision/googlenet.py:137-163]()

### Implementation Details

The GoogLeNet implementation in Chainer:
- Uses the original architecture from the BVLC Caffe model
- Includes auxiliary classifiers (loss1 and loss2) that were used during training
- Has a relatively smaller parameter count (7M) compared to VGG and ResNet models
- Provides 21 extractable layers through the `available_layers` property

Sources: [chainer/links/model/vision/googlenet.py:92-126](), [chainer/links/model/vision/googlenet.py:137-163](), [chainer/links/model/vision/googlenet.py:165-167]()

## Using Vision Models

### Feature Extraction

All vision models support extracting features from intermediate layers:

```python
# Extract features from multiple layers
features = model.extract([image], layers=['conv1', 'res3', 'pool5'])

# Access individual feature maps
conv1_features = features['conv1']
res3_features = features['res3']
pool5_features = features['pool5']
```

The `available_layers` attribute lists all layers that can be extracted.

Sources: [chainer/links/model/vision/resnet.py:209-261](), [chainer/links/model/vision/vgg.py:203-252](), [chainer/links/model/vision/googlenet.py:239-291]()

### Image Preprocessing

Each model provides a `prepare` function for preprocessing images:

```python
from chainer.links.model.vision import resnet

# Preprocess a single image
image = ...  # PIL Image or numpy array
preprocessed = resnet.prepare(image, size=(224, 224))
```

The preprocessing includes:
- Resizing to the specified dimensions
- Converting RGB to BGR
- Subtracting mean pixel values
- Transposing dimensions to (channels, height, width)

Sources: [chainer/links/model/vision/resnet.py:480-526](), [chainer/links/model/vision/vgg.py:440-482](), [chainer/links/model/vision/googlenet.py:327-368]()

### Prediction with Oversampling

For better accuracy, all models support prediction with oversampling:

```python
# Predict with oversampling (10 crops per image)
probabilities = model.predict([image], oversample=True)
```

Oversampling creates 10 crops per image (center, corners, and their mirrors) and averages the predictions.

Sources: [chainer/links/model/vision/resnet.py:263-294](), [chainer/links/model/vision/vgg.py:257-288](), [chainer/links/model/vision/googlenet.py:293-324](), [chainer/utils/imgproc.py:4-31]()

### Converting Caffemodels to NPZ

All vision models provide a `convert_caffemodel_to_npz` class method to convert pre-trained Caffe models to Chainer's NPZ format:

```python
from chainer.links.model.vision import resnet

# Convert a caffemodel to npz
resnet.ResNetLayers.convert_caffemodel_to_npz(
    'path/to/ResNet-50-model.caffemodel',
    'path/to/output.npz', 
    n_layers=50
)
```

Sources: [chainer/links/model/vision/resnet.py:145-168](), [chainer/links/model/vision/vgg.py:147-160](), [chainer/links/model/vision/googlenet.py:169-184]()

## Model Performance Comparison

| Model | Parameters | Top-5 Accuracy (ImageNet) | Memory Footprint | Inference Speed |
|-------|------------|--------------------------|------------------|----------------|
| ResNet50 | 25.6M | ~92.0% | Medium | Medium |
| ResNet101 | 44.5M | ~93.3% | Large | Slow |
| ResNet152 | 60.2M | ~93.8% | Large | Slow |
| VGG16 | ~138M | ~91.2% | Very Large | Slow |
| VGG19 | ~144M | ~91.5% | Very Large | Slow |
| GoogLeNet | ~7M | ~89.9% | Small | Fast |

Sources: [chainer/links/model/vision/resnet.py:314-320](), [chainer/links/model/vision/resnet.py:378-381](), [chainer/links/model/vision/resnet.py:438-440](), [chainer/links/model/vision/googlenet.py:52-59]()

## Layer Accessibility

All vision models provide access to internal feature maps through the `available_layers` property:

| Model | Available Layers |
|-------|------------------|
| ResNet | 'conv1', 'pool1', 'res2', 'res3', 'res4', 'res5', 'pool5', 'fc6', 'prob' |
| VGG16 | 22 layers including all conv/pool layers, 'fc6', 'fc7', 'fc8', 'prob' |
| VGG19 | 25 layers including all conv/pool layers, 'fc6', 'fc7', 'fc8', 'prob' |
| GoogLeNet | 21 layers including all inception modules, auxiliary classifiers |

Sources: [chainer/links/model/vision/resnet.py:127-143](), [chainer/links/model/vision/vgg.py:337-361](), [chainer/links/model/vision/vgg.py:409-437](), [chainer/links/model/vision/googlenet.py:137-167]()

---

# Page: Developer Reference

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)

</details>



## Purpose and Scope

This document serves as a reference guide for developers who want to contribute to the Chainer codebase. It covers the development workflow, documentation system, testing framework, and code organization patterns used throughout the project. This guide is intended for technical contributors who wish to understand Chainer's internal architecture or contribute code to the project.

For information about using Chainer as a deep learning framework, refer to [Introduction to Chainer](#1). For details about specific core components, see [Core Components](#2).

## Contribution Workflow

The Chainer project follows a standard GitHub workflow for contributions, with some specific requirements for testing, documentation, and code quality.

### Development Setup

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Feature Branch"]
    C --> D["Install Dev Requirements"]
    D --> E["Implement Changes"]
    E --> F["Run Tests"]
    F -- "Tests Pass" --> G["Submit PR"]
    F -- "Tests Fail" --> E
    G --> H["Code Review"]
    H -- "Changes Requested" --> E
    H -- "Approved" --> I["Merge"]
```

Sources: [docs/source/conf.py:45-63]()

### Pull Request Checklist

1. Code follows PEP 8 style guidelines
2. All tests pass (unit tests and integration tests)
3. New features include appropriate tests
4. All functions and classes have docstrings in the specified format
5. Changes are documented in the appropriate section
6. Code supports both Python 2.7 and Python 3.5+

## Documentation System

Chainer uses Sphinx for documentation generation with several extensions to support API documentation, cross-referencing, and math notation.

### Documentation Structure

```mermaid
flowchart LR
    A["Source Code\nDocstrings"] --> B["Sphinx autodoc"]
    C["RST Files"] --> B
    B --> D["HTML/PDF\nDocumentation"]
    E["autosummary_check"] --> D
    F["docstring_check"] --> D
```

Sources: [docs/source/conf.py:53-63](), [docs/source/conf.py:369-380]()

### Docstring Format

Chainer uses Napoleon extension for Google-style docstrings. All docstrings are processed through the `_autodoc_process_docstring` function, which performs formatting and validation checks.

```
def function_name(param1, param2):
    """Short description of function.
    
    Longer description of function if needed.
    
    Args:
        param1 (type): Description of parameter 1.
        param2 (type): Description of parameter 2.
            
    Returns:
        type: Description of return value.
            
    Raises:
        ExceptionType: Description of when this exception is raised.
            
    Note:
        Additional notes and examples.
    """
```

Sources: [docs/source/conf.py:143-145](), [docs/source/conf.py:374-375]()

### API Documentation Linking

The documentation system automatically generates links to source code for all documented functions, classes, and methods. This is handled by the `linkcode_resolve` function which determines the GitHub URL for each documented item.

```mermaid
flowchart TD
    A["Documentation\nReference"] --> B["linkcode_resolve"]
    B --> C["_import_object_from_name"]
    C --> D["_get_sourcefile_and_linenumber"]
    D --> E["_get_source_relative_path"]
    E --> F["GitHub URL\nto Source Code"]
```

Sources: [docs/source/conf.py:452-477](), [docs/source/conf.py:383-399]()

## Testing Framework

Chainer has a comprehensive testing framework to ensure code correctness and prevent regressions.

### Test Structure

The tests in Chainer are organized by module and functionality:

| Test Type | Purpose | Location |
|-----------|---------|----------|
| Unit Tests | Test individual functions and classes | tests/chainer_tests/ |
| Integration Tests | Test interactions between components | tests/chainermn_tests/ |
| ChainerX Tests | Test ChainerX functionality | tests/chainerx_tests/ |
| Backend Tests | Test device-specific functionality | tests/chainer_tests/backends_tests/ |
| Function Tests | Test specific functions | tests/chainer_tests/functions_tests/ |

### Gradient Checking

A critical part of testing in Chainer is gradient checking, which verifies that gradients are correctly computed for all functions. This is crucial for ensuring the correctness of backpropagation.

```mermaid
flowchart TD
    A["Function Implementation"] --> B["Forward Pass"]
    A --> C["Backward Pass"]
    B --> D["Numerical Gradient\nComputation"]
    C --> E["Analytical Gradient\nComputation"]
    D --> F["Compare Gradients"]
    E --> F
    F -- "Match" --> G["Test Passes"]
    F -- "Differ" --> H["Test Fails"]
```

Sources: [docs/source/conf.py:347-363]()

## Code Organization

Chainer is organized into several key modules that implement different parts of the framework.

### Main Module Structure

```mermaid
flowchart TD
    A["chainer"] --> B["backends"]
    A --> C["functions"]
    A --> D["links"]
    A --> E["training"]
    A --> F["optimizers"]
    A --> G["iterators"]
    A --> H["serializers"]
    
    B --> B1["cuda"]
    B --> B2["intel64"]
    B --> B3["chainerx"]
    
    C --> C1["activation"]
    C --> C2["array"]
    C --> C3["connection"]
    C --> C4["loss"]
    C --> C5["math"]
    C --> C6["normalization"]
    C --> C7["pooling"]
    
    D --> D1["connection"]
    D --> D2["normalization"]
    D --> D3["model"]
    
    E --> E1["extensions"]
    E --> E2["triggers"]
    E --> E3["updaters"]
```

Sources: [docs/source/conf.py:347-363]()

### Core Classes and Relationships

The following diagram shows the key classes in Chainer and their relationships:

```mermaid
classDiagram
    Variable --> FunctionNode
    FunctionNode --> Variable
    Link --> Parameter
    Chain --> Link
    ChainList --> Link
    Optimizer --> Link
    Updater --> Optimizer
    Trainer --> Updater
    Trainer --> Extensions
    
    class Variable {
        +data
        +grad
        +creator
        +backward()
    }
    
    class FunctionNode {
        +inputs
        +outputs
        +forward()
        +backward()
    }
    
    class Link {
        +params
        +forward()
    }
    
    class Chain {
        +links
        +forward()
    }
    
    class Optimizer {
        +target
        +update()
    }
    
    class Trainer {
        +updater
        +extensions
        +run()
    }
```

Sources: [docs/source/conf.py:347-363]()

## Development Tools and Utilities

### Continuous Integration

Chainer uses Travis CI and AppVeyor for continuous integration testing. These services automatically run tests on different platforms and Python versions whenever code is pushed to GitHub.

The CI process includes:
1. Linting with flake8
2. Running unit tests
3. Testing documentation builds
4. Testing various configurations (CPU-only, GPU, different Python versions)

### Documentation Checks

Two custom checks are run during documentation builds:

1. `_docstring_check` - Verifies docstring format and completeness
2. `_autosummary_check` - Ensures all public API elements are properly included in documentation

Sources: [docs/source/conf.py:21-23](), [docs/source/conf.py:374-380]()

## Best Practices for Contributing

### Adding New Functions

When adding a new function to Chainer, follow these steps:

1. Implement the forward and backward passes
2. Add comprehensive tests, including gradient checking
3. Document the function with properly formatted docstrings
4. Add the function to the appropriate module's `__init__.py`
5. Consider backward compatibility and performance implications

### Adding New Links

When adding a new Link (neural network layer), follow these steps:

1. Implement the `__init__` and `forward` methods
2. Register all parameters properly
3. Add comprehensive tests
4. Document the Link with properly formatted docstrings
5. Consider serialization behavior

### Code Style

Chainer follows standard Python conventions with some specific requirements:

1. Follow PEP 8 style guidelines
2. Use Google-style docstrings
3. Keep functions and methods focused and single-purpose
4. Use appropriate type annotations where possible
5. Maintain backward compatibility when modifying existing APIs

## ChainerX Development

ChainerX is the accelerated C++ backend of Chainer, designed for performance. Developing for ChainerX involves both Python and C++ code.

### Building ChainerX from Source

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Build Dependencies"]
    B --> C["Build C++ Core"]
    C --> D["Build Python Bindings"]
    D --> E["Install in Development Mode"]
```

### ChainerX Python-C++ Interface

ChainerX uses pybind11 to create Python bindings for the C++ implementation. When extending ChainerX, developers need to:

1. Implement the core functionality in C++
2. Create Python bindings for the C++ implementation
3. Add Python wrapper classes as needed
4. Ensure consistent behavior between pure Python and C++ implementations

Sources: [docs/source/conf.py:347-363]()

## Documentation Reference

For detailed information about the documentation system used in Chainer, refer to [Documentation System](#8.1).

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)

</details>



## Purpose and Scope

This document describes the documentation system used in Chainer. It covers the tools, configuration, conventions, and automation used to generate the official Chainer documentation. The focus is on the technical implementation of the documentation system rather than on how to write documentation content.

## Documentation Framework

Chainer uses Sphinx as its documentation generation framework. Sphinx is a Python documentation generator that converts reStructuredText files into HTML, PDF, and other formats.

```mermaid
graph TD
    A["Source Files"] --> B["Sphinx"]
    C["Configuration (conf.py)"] --> B
    D["Extensions"] --> B
    B --> E["HTML Documentation"]
    B --> F["PDF Documentation"]
    
    subgraph "Input"
        A
        C
        D
    end
    
    subgraph "Output"
        E
        F
    end
```

Sources: [docs/source/conf.py:1-13]()

The Sphinx configuration file (`conf.py`) defines the behavior of the documentation build process, including which extensions to use, how to format the output, and how to resolve links to source code.

### Key Extensions

Chainer's documentation system uses several Sphinx extensions to enhance its functionality:

| Extension | Purpose |
|-----------|---------|
| autodoc | Automatically generates API documentation from docstrings |
| autosummary | Creates summary tables for modules and classes |
| doctest | Tests code examples in documentation |
| extlinks | Simplifies the creation of external links |
| intersphinx | Links to other projects' documentation |
| mathjax | Renders mathematical expressions |
| napoleon | Parses NumPy and Google style docstrings |
| linkcode | Links documentation to source code repository |

Sources: [docs/source/conf.py:53-63]()

## Documentation Build Process

The documentation build process involves several stages, from source code extraction to final rendering.

```mermaid
flowchart TD
    A["Python Source Files (.py)"] --> B["Extract Docstrings"]
    B --> C["Process Docstrings"]
    C --> D["Generate RST Files"]
    E["Manual RST Files"] --> F["Compile Documentation"]
    D --> F
    G["Configuration (conf.py)"] --> F
    F --> H["HTML Output"]
    F --> I["PDF Output"]
    
    subgraph "Docstring Processing"
        J["Check Format (_docstring_check)"]
        K["Apply Napoleon Formatting"]
        C --- J
        C --- K
    end
    
    subgraph "Post-Build Checks"
        L["Check Autosummary (_autosummary_check)"]
        F --- L
    end
```

Sources: [docs/source/conf.py:369-380]()

The build process includes pre-processing steps like docstring checking and post-processing steps like autosummary checking. The `app.connect()` method is used to register these processing functions with Sphinx.

## Source Code Integration

One of the key features of Chainer's documentation system is its integration with the source code repository. The documentation includes links to the relevant source code on GitHub, making it easy for developers to navigate between documentation and implementation.

```mermaid
flowchart TD
    A["Documentation Reference"] --> B["linkcode_resolve()"]
    B --> C{"Is Python Domain?"}
    C -->|"Yes"| D{"Is Chainer Module?"}
    C -->|"No"| E["Return None"]
    D -->|"Yes"| F["Get Source File and Line"]
    D -->|"No"| E
    F --> G{"Source Found?"}
    G -->|"Yes"| H["Generate GitHub URL"]
    G -->|"No"| E
    H --> I["Return URL to GitHub Source"]
    
    subgraph "Helper Functions"
        J["_import_object_from_name()"]
        K["_get_sourcefile_and_linenumber()"]
        L["_find_source_root()"]
        M["_get_source_relative_path()"]
        F --- J
        F --- K
        K --- L
        K --- M
    end
```

Sources: [docs/source/conf.py:452-477](), [docs/source/conf.py:428-449](), [docs/source/conf.py:402-425]()

The source code linking system works by:
1. Importing the Python object being documented
2. Finding the source file and line number where the object is defined
3. Calculating the relative path from the repository root
4. Generating a URL to the specific line in the GitHub repository

## Docstring Conventions and Checking

Chainer uses a custom docstring checking system to ensure consistency in API documentation. The `_docstring_check.check()` function is called during the documentation build process to validate docstrings.

```mermaid
flowchart TD
    A["Sphinx autodoc-process-docstring Event"] --> B["_autodoc_process_docstring()"]
    B --> C["_docstring_check.check()"]
    C --> D{"Errors Found?"}
    D -->|"Yes"| E["Report Warnings"]
    D -->|"No"| F["Continue"]
```

Sources: [docs/source/conf.py:374-375]()

The Napoleon extension is used to parse NumPy and Google style docstrings, with custom configuration to improve the output.

| Napoleon Setting | Value | Purpose |
|------------------|-------|---------|
| napoleon_use_ivar | True | Displays instance variables as parameters |
| napoleon_include_special_with_doc | True | Includes special methods in documentation if they have docstrings |

Sources: [docs/source/conf.py:143-145]()

## Intersphinx Mapping

Chainer's documentation connects with documentation from related projects using the Intersphinx extension. This allows for seamless linking to external documentation.

```mermaid
graph TD
    A["Chainer Documentation"] -->|"Links to"| B["Python Documentation"]
    A -->|"Links to"| C["NumPy Documentation"]
    A -->|"Links to"| D["CuPy Documentation"]
    A -->|"Links to"| E["ChainerCV Documentation"]
```

Sources: [docs/source/conf.py:340-345]()

## Doctest Integration

The documentation includes executable code examples that are tested as part of the documentation build process using the doctest extension.

```mermaid
flowchart TD
    A["Code Examples in Docstrings"] --> B["doctest Extension"]
    C["doctest_global_setup"] --> B
    B --> D{"Tests Pass?"}
    D -->|"Yes"| E["Continue Build"]
    D -->|"No"| F["Build Fails"]
```

Sources: [docs/source/conf.py:347-363]()

A global setup is provided for doctest that imports commonly used modules and initializes the random number generator for reproducibility.

## Theme and Styling

Chainer's documentation uses the ReadTheDocs theme with custom styling to improve readability.

```mermaid
flowchart TD
    A["Sphinx HTML Builder"] --> B{"On ReadTheDocs?"}
    B -->|"Yes"| C["Use ReadTheDocs CSS + Modified Theme"]
    B -->|"No"| D["Use sphinx_rtd_theme + Modified Theme"]
    C --> E["HTML Output"]
    D --> E
```

Sources: [docs/source/conf.py:151-192]()

## Building the Documentation

To build the documentation locally, developers need to:

1. Install Sphinx and required extensions
2. Navigate to the `docs` directory
3. Run `make html` to build HTML documentation or `make pdf` for PDF output

The documentation can also be viewed on ReadTheDocs, which automatically builds and hosts the documentation for each release.

Sources: [docs/source/conf.py:27-28]()

## Summary

Chainer's documentation system is built on Sphinx with custom extensions and configurations to create comprehensive, testable, and navigable documentation. The system includes source code integration, docstring checking, and doctest capabilities to ensure documentation quality and accuracy.

The documentation system is designed to be maintainable and extensible, allowing for easy updates as the codebase evolves.