<!-- source: DeepWiki mcp.deepwiki.com · repo NervanaSystems/ngraph · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/function.cpp](src/ngraph/function.cpp)
- [src/ngraph/function.hpp](src/ngraph/function.hpp)
- [src/ngraph/graph_util.cpp](src/ngraph/graph_util.cpp)
- [src/ngraph/graph_util.hpp](src/ngraph/graph_util.hpp)
- [src/ngraph/node.cpp](src/ngraph/node.cpp)
- [src/ngraph/node.hpp](src/ngraph/node.hpp)
- [src/ngraph/type.hpp](src/ngraph/type.hpp)
- [test/build_graph.cpp](test/build_graph.cpp)
- [test/provenance.cpp](test/provenance.cpp)
- [test/type_prop/binary_elementwise.cpp](test/type_prop/binary_elementwise.cpp)

</details>



This document explains the fundamental building blocks of the nGraph library, including the node system, graph representation, type inference, and input/output management. For information about specific operation implementations, see [Operation System and Constants](#2.2). For details about graph optimization and passes, see [Optimization System](#4).

## Overview

The nGraph core architecture is built around a computational graph representation where operations are nodes connected by typed data flows. The system provides strong type safety, automatic shape inference, and flexible graph construction capabilities.

### Core Class Hierarchy

```mermaid
graph TB
    subgraph "Core Abstractions"
        Node["Node<br/>(src/ngraph/node.hpp)"]
        Function["Function<br/>(src/ngraph/function.hpp)"]
        Lambda["Lambda<br/>(src/ngraph/lambda.hpp)"]
    end
    
    subgraph "Type System"
        DiscreteTypeInfo["DiscreteTypeInfo<br/>(src/ngraph/type.hpp)"]
        ElementType["element::Type"]
        PartialShape["PartialShape"]
    end
    
    subgraph "Input/Output System"
        Input["Input<Node><br/>(src/ngraph/node_input.hpp)"]
        Output["Output<Node><br/>(src/ngraph/node_output.hpp)"]
        Descriptor["descriptor::Input/Output<br/>(src/ngraph/descriptor/)"]
    end
    
    Function --> Lambda
    Node --> DiscreteTypeInfo
    Node --> Input
    Node --> Output
    Input --> Descriptor
    Output --> Descriptor
```

Sources: [src/ngraph/node.hpp:125-531](), [src/ngraph/function.hpp:34-144](), [src/ngraph/type.hpp:38-69]()

## Node System

The `Node` class is the fundamental building block of nGraph computational graphs. Every operation in the graph is represented as a node with typed inputs and outputs.

### Node Lifecycle and Construction

```mermaid
graph LR
    subgraph "Node Construction"
        Constructor["Node(const OutputVector& arguments, size_t output_size)"]
        SetArgs["set_arguments()"]
        Validate["validate_and_infer_types()"]
    end
    
    subgraph "Type Inference"
        GetInputType["get_input_element_type()"]
        GetInputShape["get_input_partial_shape()"]
        SetOutputType["set_output_type()"]
    end
    
    subgraph "Graph Connectivity"
        InputHandle["input(size_t)"]
        OutputHandle["output(size_t)"]
        InputValues["input_values()"]
    end
    
    Constructor --> SetArgs
    SetArgs --> Validate
    Validate --> GetInputType
    Validate --> GetInputShape
    GetInputType --> SetOutputType
    GetInputShape --> SetOutputType
    
    InputHandle --> InputValues
    OutputHandle --> InputValues
```

Sources: [src/ngraph/node.hpp:169-172](), [src/ngraph/node.cpp:136-146](), [src/ngraph/node.hpp:142-147]()

### Key Node Methods

The `Node` class provides essential methods for graph construction and type management:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `validate_and_infer_types()` | Validates inputs and computes output types/shapes | `void` |
| `get_input_size()` | Returns number of inputs | `size_t` |
| `get_output_size()` | Returns number of outputs | `size_t` |
| `input(size_t i)` | Gets input handle at index i | `Input<Node>` |
| `output(size_t i)` | Gets output handle at index i | `Output<Node>` |
| `get_type_info()` | Returns type information | `const DiscreteTypeInfo&` |

Sources: [src/ngraph/node.hpp:463-496](), [src/ngraph/node.cpp:589-614]()

## Function Representation

The `Function` class represents complete computational graphs with parameters (inputs) and results (outputs).

### Function Structure

```mermaid
graph TB
    subgraph "Function Components"
        Function["Function"]
        Parameters["ParameterVector<br/>m_parameters"]
        Results["ResultVector<br/>m_results"]
        Lambda["Lambda<br/>(base class)"]
    end
    
    subgraph "Graph Traversal"
        GetOps["get_ops()<br/>Returns all nodes"]
        GetOrderedOps["get_ordered_ops()<br/>Topological order"]
        TraverseNodes["traverse_nodes()<br/>Custom traversal"]
    end
    
    subgraph "Validation"
        Init["init()<br/>Initial validation"]
        ValidateNodes["validate_nodes_and_infer_types()"]
        IsDynamic["is_dynamic()<br/>Check for dynamic shapes"]
    end
    
    Function --> Parameters
    Function --> Results
    Function --> Lambda
    
    Function --> GetOps
    Function --> GetOrderedOps
    Function --> TraverseNodes
    
    Function --> Init
    Init --> ValidateNodes
    ValidateNodes --> IsDynamic
```

Sources: [src/ngraph/function.hpp:39-50](), [src/ngraph/function.cpp:85-88](), [src/ngraph/function.cpp:90-103]()

### Function Construction Pattern

Functions are typically constructed with results and parameters:

```cpp
// Example from test files
auto param = make_shared<op::v0::Parameter>(element::f32, Shape{2, 4});
auto result_node = make_shared<SomeOperation>(param);
auto result = make_shared<op::v0::Result>(result_node);
auto function = make_shared<Function>(ResultVector{result}, ParameterVector{param});
```

Sources: [test/build_graph.cpp:41-43](), [src/ngraph/function.cpp:34-45]()

## Type System and Inference

nGraph uses a sophisticated type system that handles both element types and shapes, including support for dynamic shapes.

### Type Information Flow

```mermaid
graph LR
    subgraph "Type Components"
        ElementType["element::Type<br/>(f32, i32, boolean, etc.)"]
        PartialShape["PartialShape<br/>(may have dynamic dimensions)"]
        DiscreteTypeInfo["DiscreteTypeInfo<br/>(operation type identification)"]
    end
    
    subgraph "Type Inference Process"
        InputTypes["Input Types<br/>get_input_element_type()<br/>get_input_partial_shape()"]
        Validation["validate_and_infer_elementwise_args()"]
        OutputTypes["Output Types<br/>set_output_type()"]
    end
    
    subgraph "Type Validation"
        TypeMerge["element::Type::merge()"]
        ShapeMerge["PartialShape::merge_into()"]
        BroadcastMerge["PartialShape::broadcast_merge_into()"]
    end
    
    ElementType --> InputTypes
    PartialShape --> InputTypes
    InputTypes --> Validation
    Validation --> TypeMerge
    Validation --> ShapeMerge
    Validation --> BroadcastMerge
    TypeMerge --> OutputTypes
    ShapeMerge --> OutputTypes
    BroadcastMerge --> OutputTypes
```

Sources: [src/ngraph/node.cpp:757-794](), [src/ngraph/node.cpp:796-809](), [src/ngraph/type.hpp:38-69]()

### Type Validation Helpers

The `Node` class provides helper methods for common type validation patterns:

- `validate_and_infer_elementwise_args()` - Validates inputs for elementwise operations
- `validate_and_infer_elementwise_arithmetic()` - Specifically for arithmetic operations  
- `validate_and_infer_elementwise_logical()` - Specifically for logical operations

Sources: [src/ngraph/node.hpp:155-161](), [src/ngraph/node.cpp:796-825]()

## Input/Output System

nGraph uses a handle-based system for connecting nodes, providing type safety and enabling graph modifications.

### Input/Output Handle Architecture

```mermaid
graph TB
    subgraph "Handle Types"
        InputHandle["Input<Node><br/>References input of a node"]
        OutputHandle["Output<Node><br/>References output of a node"]
        RawNodeOutput["RawNodeOutput<br/>Lightweight reference"]
    end
    
    subgraph "Descriptors"
        InputDesc["descriptor::Input<br/>m_inputs deque"]
        OutputDesc["descriptor::Output<br/>m_outputs deque"]
        TensorDesc["descriptor::Tensor<br/>Type and shape info"]
    end
    
    subgraph "Connection Management"
        SourceOutput["get_source_output()"]
        TargetInputs["get_target_inputs()"]
        ReplaceSource["replace_source_output()"]
    end
    
    InputHandle --> InputDesc
    OutputHandle --> OutputDesc
    InputDesc --> TensorDesc
    OutputDesc --> TensorDesc
    
    InputHandle --> SourceOutput
    OutputHandle --> TargetInputs
    InputHandle --> ReplaceSource
```

Sources: [src/ngraph/node.hpp:463-496](), [src/ngraph/node.hpp:539-574](), [src/ngraph/node.cpp:863-908]()

### Graph Connection Examples

Nodes are connected through their input/output handles:

```cpp
// Connecting nodes
auto add_node = make_shared<op::v1::Add>(input_a, input_b);
auto result = add_node->output(0);  // Get output handle

// Replacing connections
node->input(0).replace_source_output(new_source->output(0));
```

Sources: [test/build_graph.cpp:53-54](), [src/ngraph/node.cpp:169-174]()

## Graph Construction and Validation

### Construction Process

```mermaid
graph LR
    subgraph "Node Creation"
        MakeShared["make_shared<Operation>(args)"]
        Constructor["Node constructor"]
        SetArguments["set_arguments(OutputVector)"]
    end
    
    subgraph "Validation Pipeline"
        ConstructorValidate["constructor_validate_and_infer_types()"]
        ValidateAndInfer["validate_and_infer_types()"]
        SetOutputType["set_output_type()"]
    end
    
    subgraph "Function Assembly"
        CollectResults["Collect Result nodes"]
        CollectParams["Collect Parameter nodes"]
        FunctionInit["Function::init()"]
    end
    
    MakeShared --> Constructor
    Constructor --> SetArguments
    SetArguments --> ConstructorValidate
    ConstructorValidate --> ValidateAndInfer
    ValidateAndInfer --> SetOutputType
    
    CollectResults --> FunctionInit
    CollectParams --> FunctionInit
    FunctionInit --> ValidateAndInfer
```

Sources: [src/ngraph/node.cpp:181-186](), [src/ngraph/node.hpp:181-186](), [src/ngraph/function.cpp:85-88]()

### Validation Patterns

The system uses consistent validation patterns throughout:

1. **Input Validation** - Check argument count, types, and shapes
2. **Type Inference** - Compute output types from input types  
3. **Shape Inference** - Compute output shapes, handle broadcasting
4. **Output Setting** - Set computed types and shapes on outputs

Sources: [src/ngraph/node.cpp:757-825](), [test/type_prop/binary_elementwise.cpp:27-81]()

### Graph Utilities

The `graph_util.hpp` provides essential graph manipulation functions:

| Function | Purpose |
|----------|---------|
| `traverse_nodes()` | Traverse graph in topological order |
| `replace_node()` | Replace node with another, updating connections |
| `clone_nodes()` | Deep copy nodes with new connections |
| `topological_sort()` | Sort nodes in dependency order |

Sources: [src/ngraph/graph_util.hpp:49-84](), [src/ngraph/graph_util.cpp:41-114](), [src/ngraph/graph_util.hpp:271-321]()

## Key Design Patterns

### Safe Memory Management

The system uses `shared_ptr` extensively with special handling for cyclic references and deep deletion:

```cpp
void Node::safe_delete(NodeVector& nodes, bool recurse);
```

Sources: [src/ngraph/node.cpp:108-134]()

### Type-Safe Dynamic Casting

The `DiscreteTypeInfo` system enables safe type checking without RTTI:

```cpp
template<typename Type>
bool is_type(Value value);

template<typename Type> 
Type* as_type(Value value);
```

Sources: [src/ngraph/type.hpp:73-92]()

### Provenance Tracking

Nodes support provenance tracking for debugging and optimization passes:

```cpp
void add_provenance_tag(const std::string& tag);
const std::unordered_set<std::string>& get_provenance_tags() const;
```

Sources: [src/ngraph/node.hpp:420-433](), [test/provenance.cpp:41-86]()

---

