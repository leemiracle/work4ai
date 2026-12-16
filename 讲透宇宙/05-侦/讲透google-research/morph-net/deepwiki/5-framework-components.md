<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/morph-net · page 5 Framework Components · fetched 2026-11-24 -->

# Framework Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/framework/BUILD](morph_net/framework/BUILD)
- [morph_net/framework/op_regularizer_manager_test.py](morph_net/framework/op_regularizer_manager_test.py)

</details>



The MorphNet framework components provide the core infrastructure for analyzing neural network models, applying regularization, and learning efficient network structures. These components form the backbone of MorphNet's ability to automatically transform neural network architectures during training to meet specified resource constraints.

This page provides an overview of the key framework components and how they work together. For more specific details on individual components, see the dedicated pages for [OpRegularizerManager](#5.1), [Op Handlers](#5.2), and [Op Handler Utilities](#5.3).

## Core Framework Architecture

MorphNet's framework architecture consists of several interconnected components that work together to enable neural network structure learning.

### Framework Component Relationships

```mermaid
classDiagram
    class NetworkRegularizer {
        <<interface>>
        +get_regularization_term()
        +get_cost()
    }
    
    class OpRegularizerManager {
        -op_slice_dict
        -op_group_dict
        -op_regularizer_dict
        +get_regularizer()
        +slice_op()
        +process_ops()
        +is_source_op()
    }
    
    class OpHandler {
        <<interface>>
        +assign_grouping()
        +create_regularizer()
    }
    
    class OpRegularizer {
        <<interface>>
        +regularization_vector
        +alive_vector
    }
    
    class ResourceCalculator {
        +calculate_cost()
    }
    
    NetworkRegularizer --> OpRegularizerManager: uses
    OpRegularizerManager --> OpHandler: delegates to
    OpHandler --> OpRegularizer: creates
    NetworkRegularizer --> ResourceCalculator: uses
```

Sources: [morph_net/framework/BUILD:243-253](), [morph_net/framework/op_regularizer_manager_test.py:15-16]()

The framework components integrate with TensorFlow models through a process of graph traversal, operation analysis, and regularization application.

### Framework Data Flow

```mermaid
flowchart TD
    A["TensorFlow Model Graph"] --> B["OpRegularizerManager"]
    B --> C["Op Traversal & Analysis"]
    C --> D["Op Slicing & Grouping"]
    D --> E["Regularizer Creation"]
    E --> F["Network Regularization Term"]
    F --> G["Loss Function"]
    G --> H["Structure Learning"]
    H --> I["Structure Export"]
```

Sources: [morph_net/framework/op_regularizer_manager_test.py:81-96](), [morph_net/framework/op_regularizer_manager_test.py:439-444]()

## Key Concepts

### OpSlices and OpGroups

MorphNet decomposes operations in a TensorFlow graph into "slices" that can be regularized independently. This is particularly important for operations with multiple input or output channels, which may be affected differently by regularization.

```mermaid
graph TD
    subgraph "OpSlice Concept"
        Op["TensorFlow Operation"]
        Op --> |"Sliced by Channel"| OS1["OpSlice 1 (channels 0-4)"]
        Op --> |"Sliced by Channel"| OS2["OpSlice 2 (channels 5-8)"]
        Op --> |"Sliced by Channel"| OS3["OpSlice 3 (channels 9-15)"]
    end
    
    subgraph "OpGroup Concept"
        OSA["OpSlice A1"] --- OSB["OpSlice B1"]
        OSA --- OSC["OpSlice C1"]
        
        OSA2["OpSlice A2"] --- OSB2["OpSlice B2"] 
        OSA2 --- OSC2["OpSlice C2"]
    end
```

OpSlices from different operations can be grouped together when they should be regularized as a unit (for example, when they correspond to the same channels in connected layers).

Sources: [morph_net/framework/op_regularizer_manager_test.py:63-76](), [morph_net/framework/op_regularizer_manager_test.py:1286-1323]()

### Source vs. Non-Source Operations

Operations in MorphNet are classified as either:

- **Source Operations**: Generate regularization (e.g., convolutional layers, batch normalization)
- **Non-Source Operations**: Pass regularization through from other operations

This distinction is crucial for determining where regularization should be applied in the network.

### Passthrough vs. Non-Passthrough Operations

Operations are also classified based on how they handle channel information:

- **Passthrough Operations**: Preserve channel structure (e.g., ReLU, identity)
- **Non-Passthrough Operations**: Transform channel structure (e.g., convolution, fully connected)

This classification helps MorphNet understand how regularization should propagate through the network.

Sources: [morph_net/framework/op_regularizer_manager_test.py:1513-1528]()

## OpRegularizerManager

The `OpRegularizerManager` is the central component of MorphNet's framework. It manages operation regularizers and their grouping, and is responsible for:

1. Traversing the TensorFlow graph to identify operations
2. Slicing operations into groups that can be regularized together
3. Applying appropriate Op Handlers to create regularizers
4. Managing dependencies between operations

```mermaid
flowchart TD
    subgraph "OpRegularizerManager"
        A["DFS Graph Traversal"] --> B["Operation Analysis"]
        B --> C["OpSlice Creation"]
        C --> D["OpGroup Management"]
        D --> E["Regularizer Assignment"]
    end
    
    OpHandlers["Op Handlers"] --> B
    OpHandlers --> E
    
    E --> RegTerm["Regularization Term"]
```

Sources: [morph_net/framework/op_regularizer_manager_test.py:91-95](), [morph_net/framework/op_regularizer_manager_test.py:243-253]()

For detailed information about the OpRegularizerManager, see [OpRegularizerManager](#5.1).

## Op Handlers

Op Handlers determine how different types of TensorFlow operations should be handled for regularization. Each handler is specialized for a particular operation type and knows:

1. How to create an appropriate regularizer for its operation
2. How to establish grouping between related operations

MorphNet includes handlers for various operations:

| Handler Type | Purpose | Target Operations |
|--------------|---------|-------------------|
| ConvSourceOpHandler | Handles convolutional layers | Conv2D |
| BatchNormSourceOpHandler | Handles batch norm as regularization source | FusedBatchNorm |
| DepthwiseConvolutionOpHandler | Handles depthwise convolutions | DepthwiseConv2dNative |
| ConcatOpHandler | Manages concatenation operations | ConcatV2 |
| GroupingOpHandler | General-purpose handler for grouped ops | Add, Mul, etc. |
| OutputNonPassthroughOpHandler | Handles ops that transform channels | Various |

Sources: [morph_net/framework/BUILD:20-467](), [morph_net/framework/op_regularizer_manager_test.py:42-53]()

For detailed information about the individual Op Handlers, see [Op Handlers](#5.2).

## OpRegularizers

OpRegularizers are responsible for providing regularization information for specific operations or operation slices. Each regularizer provides:

1. A `regularization_vector`: The regularization values for each output channel
2. An `alive_vector`: A boolean vector indicating which channels should be kept

These vectors drive the structure learning process in MorphNet.

```mermaid
classDiagram
    class OpRegularizer {
        <<interface>>
        +regularization_vector
        +alive_vector
    }
    
    class GammaL1Regularizer {
        +regularization_vector
        +alive_vector
        -gamma_threshold
    }
    
    class GroupLassoRegularizer {
        +regularization_vector
        +alive_vector
        -threshold
    }
    
    class ConcatRegularizer {
        +regularization_vector
        +alive_vector
        -concatenated_regularizers
    }
    
    OpRegularizer <|-- GammaL1Regularizer
    OpRegularizer <|-- GroupLassoRegularizer
    OpRegularizer <|-- ConcatRegularizer
```

Sources: [morph_net/framework/op_regularizer_manager_test.py:1845-1860](), [morph_net/framework/op_regularizer_manager_test.py:1880-1907]()

## Structure Learning Flow

The framework components enable MorphNet's structure learning process through the following flow:

```mermaid
sequenceDiagram
    participant Model as TensorFlow Model
    participant ORM as OpRegularizerManager
    participant OH as Op Handlers
    participant Reg as Regularizers
    participant Loss as Loss Function
    participant Train as Training Loop
    
    Model->>ORM: Graph Operations
    ORM->>OH: Process Operations
    OH->>Reg: Create Regularizers
    Reg->>ORM: Register Regularizers
    ORM->>Loss: Provide Regularization Term
    Loss->>Train: Regularized Loss
    Train->>Model: Update Weights
    Train->>Reg: Update Regularizer Status
    Reg->>Model: Inform Structure Changes
```

The framework maintains a continuous feedback loop between the regularization process and the model structure, allowing the network to learn an efficient structure during training.

Sources: [morph_net/framework/op_regularizer_manager_test.py:682-731]()

## Integration with TensorFlow Models

MorphNet's framework components integrate with TensorFlow models through a modular approach:

```mermaid
graph TD
    subgraph "TensorFlow Model"
        Inputs["Input Tensors"] --> Layers["Model Layers"]
        Layers --> Outputs["Output Tensors"]
    end
    
    subgraph "MorphNet Framework"
        ORM["OpRegularizerManager"] --> NR["Network Regularizer"]
        ORM --> OH["Op Handlers"]
        OH --> Regs["Op Regularizers"]
        NR --> RT["Regularization Term"]
    end
    
    Outputs --> ORM
    RT --> Loss["Model Loss"]
```

The framework components analyze the model's graph and provide regularization that guides the model toward a more efficient structure during training.

Sources: [morph_net/framework/op_regularizer_manager_test.py:32-76](), [morph_net/framework/op_regularizer_manager_test.py:682-731]()

## Summary

MorphNet's framework components work together to enable automatic structure learning in neural networks:

1. The `OpRegularizerManager` traverses and analyzes the TensorFlow graph
2. `Op Handlers` specialize in handling different operation types
3. `OpRegularizers` provide regularization information for each operation slice
4. Operations are sliced and grouped to enable fine-grained regularization
5. The resulting regularization term guides the model toward an efficient structure

These components form the foundation of MorphNet's ability to automatically optimize neural network structures during training.

---

