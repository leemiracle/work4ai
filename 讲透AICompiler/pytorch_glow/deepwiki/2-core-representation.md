<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/glow · page 2 Core Representation · fetched 2026-11-17 -->

# Core Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Graph/Graph.h](include/glow/Graph/Graph.h)
- [include/glow/Graph/Node.h](include/glow/Graph/Node.h)
- [include/glow/Graph/Nodes.h](include/glow/Graph/Nodes.h)
- [lib/Backends/CPU/tests/CPUOperatorTest.cpp](lib/Backends/CPU/tests/CPUOperatorTest.cpp)
- [lib/Backends/Habana/tests/HabanaOperatorTest.cpp](lib/Backends/Habana/tests/HabanaOperatorTest.cpp)
- [lib/Backends/Interpreter/Interpreter.cpp](lib/Backends/Interpreter/Interpreter.cpp)
- [lib/Backends/Interpreter/InterpreterNodes.cpp](lib/Backends/Interpreter/InterpreterNodes.cpp)
- [lib/Backends/NNPI/tests/NNPIOperatorTest.cpp](lib/Backends/NNPI/tests/NNPIOperatorTest.cpp)
- [lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp](lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp)
- [lib/Exporter/ONNXModelWriter.cpp](lib/Exporter/ONNXModelWriter.cpp)
- [lib/Graph/Graph.cpp](lib/Graph/Graph.cpp)
- [lib/Graph/Node.cpp](lib/Graph/Node.cpp)
- [lib/Graph/Nodes.cpp](lib/Graph/Nodes.cpp)
- [tests/unittests/BasicIRTest.cpp](tests/unittests/BasicIRTest.cpp)
- [tests/unittests/OperatorTest.cpp](tests/unittests/OperatorTest.cpp)
- [tools/ClassGen/InstrBuilder.cpp](tools/ClassGen/InstrBuilder.cpp)
- [tools/ClassGen/InstrBuilder.h](tools/ClassGen/InstrBuilder.h)
- [tools/ClassGen/InstrGen.cpp](tools/ClassGen/InstrGen.cpp)
- [tools/ClassGen/MemberType.cpp](tools/ClassGen/MemberType.cpp)
- [tools/ClassGen/MemberType.h](tools/ClassGen/MemberType.h)
- [tools/ClassGen/NodeBuilder.cpp](tools/ClassGen/NodeBuilder.cpp)
- [tools/ClassGen/NodeBuilder.h](tools/ClassGen/NodeBuilder.h)
- [tools/ClassGen/NodeGen.cpp](tools/ClassGen/NodeGen.cpp)

</details>



This document describes the core data structures and classes used to represent neural networks in the Glow compiler. It explains how Glow organizes computational graphs, manages data, and represents operations.

The Core Representation serves as the foundation for Glow's execution model and optimization passes. It defines the structured in-memory representation of neural networks before they're lowered to Glow's Intermediate Representation (IR). For details about the lower-level IR, see [Intermediate Representation (IR)](#2.3).

## High-Level Architecture

Glow's Core Representation follows a hierarchical structure that enables flexible model management and optimization.

```mermaid
classDiagram
    class Module {
        +FunctionList functions_
        +TypesList types_
        +ConstList constants_
        +PlaceholderList placeholders_
        +createFunction()
        +createPlaceholder()
        +createConstant()
        +uniqueType()
    }
    class Function {
        +NodesList nodes_
        +createNode()
        +verify()
    }
    class Node {
        +SmallVector~TypeRef~ types_
        +Function* parent_
        +getType()
        +getParent()
    }
    class Storage {
        +getOutput()
    }
    class Constant {
        +Tensor payload_
        +getPayload()
    }
    class Placeholder {
        +isTraining
        +static_
    }
    
    Module "1" *-- "many" Function
    Module "1" *-- "many" Storage
    Function "1" *-- "many" Node
    Node <|-- Storage
    Storage <|-- Constant
    Storage <|-- Placeholder
```

**Figure 1: Core Representation Class Hierarchy**

Sources: [include/glow/Graph/Graph.h:62-322](), [include/glow/Graph/Nodes.h:33-81](), [include/glow/Graph/Nodes.h:83-156](), [include/glow/Graph/Node.h:44-76]()

## Module

The Module is the top-level container for a neural network model in Glow. It owns and manages all components of the model.

### Key Responsibilities

1. **Function Management**: Contains and owns all computational graphs (Functions)
2. **Storage Management**: Owns Constants and Placeholders
3. **Type Management**: Maintains unique set of Types
4. **Name Management**: Ensures unique naming of nodes and storage nodes

### Key Components

```mermaid
classDiagram
    class Module {
        +FunctionList functions_
        +TypesList types_
        +ConstList constants_
        +PlaceholderList placeholders_
        +createFunction()
        +createPlaceholder()
        +createConstant()
        +uniqueType()
        +verify()
        +dumpDAG()
    }

    class Type {
        +ElemKind elemTy
        +llvm::ArrayRef~dim_t~ dims
        +float scale
        +int32_t offset
    }

    Module "1" *-- "many" Type : manages uniqued types
```

**Figure 2: Module Structure and Type System**

Sources: [include/glow/Graph/Graph.h:62-322](), [lib/Graph/Graph.cpp:560-603]()

### Type System

The Module maintains a unique set of Types through the `uniqueType()` method. This ensures that identical types share the same memory, reducing memory usage.

```cpp
TypeRef Module::uniqueType(const Type &T) {
  for (auto &tp : types_) {
    if (T.isEqual(tp)) {
      return &tp;
    }
  }
  return &*types_.insert(types_.begin(), T);
}
```

Types in Glow represent tensor shapes and element types:

| Property | Description |
|----------|-------------|
| Element Kind | Data type (FloatTy, Int8QTy, Int32ITy, etc.) |
| Dimensions | Shape as array of dimension sizes |
| Scale & Offset | For quantized types only |
| Strides | Optional custom memory layout |

Sources: [lib/Graph/Graph.cpp:560-603]()

## Function

A Function represents a computational graph in Glow. It contains a collection of nodes that perform operations on tensors.

### Key Responsibilities

1. **Node Management**: Contains and owns all computational nodes
2. **Graph Building**: Provides methods to create and add different types of nodes
3. **Graph Validation**: Verifies that the graph is well-formed

```mermaid
flowchart TD
    A["Module"] --> |contains| B["Function"]
    B --> |owns| C["Nodes"]
    C --> |have| D["Inputs/Outputs"]
    D --> |are| E["NodeValues"]
    E --> |point to| C
    F["Placeholders"] --> |provide data to| C
    C --> |produce data for| G["Result Nodes"]
```

**Figure 3: Function and Node Relationships**

Sources: [include/glow/Graph/Graph.h:329-464](), [lib/Graph/Graph.cpp:160-163]()

### Node Management

Functions store nodes in an intrusive linked list (`NodesList`), allowing efficient insertion and traversal. New nodes are added via the `addNode()` method:

```cpp
template <class NodeTy> NodeTy *addNode(NodeTy *N) {
  N->setName(Module::uniqueName(N->getName(), parent_->usedStorageNames_,
                                uniqueNodeNames_, parent_->originalNames_));
  parent_->registerNodeName(N->getName());
  nodes_.push_back(N);
  logCtx_->logNodeCreation(*N);
  return N;
}
```

Sources: [include/glow/Graph/Graph.h:417-428]()

## Node System

Nodes are the building blocks of computation in Glow. Each node represents an operation that takes input tensors and produces output tensors.

### Node Base Class

The `Node` class is the base class for all operations in Glow, with these key properties:

1. **Kind**: Specifies the operation type (Conv, MatMul, etc.)
2. **Results**: Output tensors produced by the node
3. **Parent Function**: The function containing this node
4. **Predicate**: Optional condition that guards execution

```mermaid
classDiagram
    class Node {
        +getKind() Kind
        +getNumResults() unsigned
        +getNthResult(idx) NodeValue
        +getParent() Function*
        +getUsers() list~NodeUse~
        +hasSideEffects() bool
    }
    
    class NodeValue {
        +Node* node_
        +unsigned resNo_
        +getNode() Node*
        +getResNo() unsigned
        +getType() TypeRef
    }
    
    class Storage {
        +getOutput() NodeValue
    }
    
    Node <-- NodeValue : references
    Node <|-- Storage
    Storage <|-- Constant
    Storage <|-- Placeholder
```

**Figure 4: Node Class Hierarchy and NodeValue**

Sources: [include/glow/Graph/Node.h:44-88](), [include/glow/Graph/Nodes.h:33-81]()

### NodeValue

`NodeValue` is a reference to a specific result of a node. It contains:
- A pointer to the producing node
- The result number (for nodes with multiple outputs)

NodeValues are used to connect nodes together, forming the computational graph.

Sources: [include/glow/Graph/NodeValue.h]()

## Storage Nodes

Storage nodes represent data in the graph but don't perform computation. They are the sources and sinks of data in the graph.

### Types of Storage Nodes

1. **Constant**: Contains immutable tensor data
   - Stores actual tensor values in the `payload_` field
   - Used for weights, biases, and other fixed parameters

2. **Placeholder**: Represents external input/output
   - Acts as a named slot for tensors to be provided at runtime
   - Can be marked as trainable for learnable parameters
   - Can be static (for graph-invariant values)

```mermaid
classDiagram
    class Storage {
        +getOutput() NodeValue
        +getType() TypeRef
        +dims() llvm::ArrayRef~dim_t~
        +getElementType() ElemKind
        +getLayout() std::string
    }
    
    class Constant {
        -Tensor payload_
        +getPayload() const Tensor&
        +getPayloadMutable() Tensor&
        +assign(Tensor*)
    }
    
    class Placeholder {
        -bool isTraining_
        -bool static_
        +isTraining() bool
        +setTraining(bool)
        +isStatic() bool
    }
    
    Storage <|-- Constant
    Storage <|-- Placeholder
```

**Figure 5: Storage Node Class Hierarchy**

Sources: [include/glow/Graph/Nodes.h:33-156](), [lib/Graph/Nodes.cpp:25-107]()

## Data Flow Model

Data flows through the graph from inputs (Placeholders) through computational nodes to outputs (saved Placeholders).

```mermaid
flowchart LR
    subgraph Inputs
        p1["Placeholder (Input)"]
        p2["Placeholder (Input)"]
    end
    
    subgraph Computation
        n1["Conv Node"]
        n2["ReLU Node"]
        n3["MaxPool Node"]
        n4["FullyConnected Node"]
    end
    
    subgraph Parameters
        c1["Constant (Weights)"]
        c2["Constant (Bias)"]
        c3["Constant (Weights)"]
        c4["Constant (Bias)"]
    end
    
    subgraph Outputs
        o1["Save Node"]
        o2["Placeholder (Output)"]
    end
    
    p1 --> n1
    c1 --> n1
    c2 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    c3 --> n4
    c4 --> n4
    n4 --> o1
    o1 --> o2
```

**Figure 6: Data Flow in Glow's Computational Graph**

Sources: [include/glow/Graph/Graph.h:462-5730](), [lib/Graph/Graph.cpp:613-740]()

## Creating Network Components

### Creating a Module and Function

To create a neural network in Glow, you start by creating a Module and adding a Function:

```cpp
Module mod;
Function *F = mod.createFunction("main");
```

### Adding Placeholders

Input and output tensors are represented by Placeholders:

```cpp
auto *input = mod.createPlaceholder(ElemKind::FloatTy, {1, 28, 28, 1}, "input", false);
auto *output = mod.createPlaceholder(ElemKind::FloatTy, {1, 10}, "output", false);
```

### Creating Computational Nodes

Nodes are created through Function methods:

```cpp
auto *conv = F->createConv("conv", input, 16, 5, 1, 2);
auto *relu = F->createRELU("relu", conv);
auto *pool = F->createMaxPool("pool", relu, 2, 2, 0);
// ... more layers
```

### Creating Constants

Weights and biases are created as Constants:

```cpp
auto *weights = mod.createConstant(ElemKind::FloatTy, {784, 10}, "weights");
// Initialize weights with values...
```

Sources: [lib/Graph/Graph.cpp:174-179](), [lib/Graph/Graph.cpp:629-654]()

## Type Management

Glow's Type system is a crucial part of the Core Representation, providing information about tensor shapes and element types.

### Type Creation and Uniquing

The Module ensures that identical types share the same memory through type uniquing:

```cpp
TypeRef floatType = mod.uniqueType(ElemKind::FloatTy, {1, 28, 28, 1});
TypeRef quantizedType = mod.uniqueType(ElemKind::Int8QTy, {1, 28, 28, 1}, 0.125, 5);
```

### Element Types

Glow supports various element types:

| Element Kind | Description |
|--------------|-------------|
| FloatTy      | 32-bit floating point |
| Float16Ty    | 16-bit floating point |
| BFloat16Ty   | Brain floating point format |
| Int8QTy      | 8-bit quantized integer |
| Int16QTy     | 16-bit quantized integer |
| Int32ITy     | 32-bit integer |
| Int64ITy     | 64-bit integer |
| BoolTy       | Boolean |

Sources: [lib/Graph/Graph.cpp:560-603]()

## Verification

The Core Representation includes verification methods to ensure graphs are well-formed:

- `Module::verify()`: Checks module-level invariants
- `Function::verify()`: Ensures the function's graph is valid
- Node-specific verification methods: Check constraints for each operation type

For example, convolution nodes verify that filter dimensions match input channels, padding is valid, etc.

Sources: [lib/Graph/Graph.cpp:210-235](), [lib/Graph/Nodes.cpp:172-318]()

---

The Core Representation in Glow provides a flexible and powerful system for representing neural networks. It serves as the foundation for the rest of the compiler pipeline, enabling graph-level optimizations before lowering to the Intermediate Representation (IR) for backend-specific code generation.

---

