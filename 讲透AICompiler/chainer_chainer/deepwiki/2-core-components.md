<!-- source: DeepWiki mcp.deepwiki.com · repo chainer/chainer · page 2 Core Components · fetched 2026-11-17 -->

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

