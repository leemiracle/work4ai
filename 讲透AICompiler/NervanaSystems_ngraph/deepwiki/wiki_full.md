# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [doc/examples/README.md](doc/examples/README.md)
- [doc/examples/mnist_mlp/CMakeLists.txt](doc/examples/mnist_mlp/CMakeLists.txt)
- [doc/sphinx/ngraph_theme/static/css/theme.css](doc/sphinx/ngraph_theme/static/css/theme.css)
- [doc/sphinx/source/buildlb.rst](doc/sphinx/source/buildlb.rst)
- [doc/sphinx/source/conf.py](doc/sphinx/source/conf.py)
- [doc/sphinx/source/core/constructing-graphs/import.rst](doc/sphinx/source/core/constructing-graphs/import.rst)
- [doc/sphinx/source/frameworks/index.rst](doc/sphinx/source/frameworks/index.rst)
- [doc/sphinx/source/glossary.rst](doc/sphinx/source/glossary.rst)
- [doc/sphinx/source/index.rst](doc/sphinx/source/index.rst)
- [doc/sphinx/source/ops/index.rst](doc/sphinx/source/ops/index.rst)
- [doc/sphinx/source/project/release-notes.rst](doc/sphinx/source/project/release-notes.rst)
- [src/ngraph/CMakeLists.txt](src/ngraph/CMakeLists.txt)
- [src/ngraph/ngraph.hpp](src/ngraph/ngraph.hpp)
- [src/ngraph/ops.hpp](src/ngraph/ops.hpp)
- [src/ngraph/runtime/interpreter/int_executable.cpp](src/ngraph/runtime/interpreter/int_executable.cpp)
- [src/ngraph/runtime/interpreter/int_executable.hpp](src/ngraph/runtime/interpreter/int_executable.hpp)
- [src/ngraph/serializer.cpp](src/ngraph/serializer.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/op_is.cpp](test/op_is.cpp)

</details>



This document provides a technical overview of the nGraph deep learning compiler framework, covering its core architecture, build system, and execution model. nGraph is designed to accelerate deep learning workloads by providing a unified intermediate representation that can optimize computational graphs from various frameworks (TensorFlow, ONNX) and execute them efficiently on different hardware backends (CPU, GPU, specialized accelerators).

For information about specific frontend integrations, see [Frontend Systems](#3). For details about optimization passes and transformations, see [Optimization System](#4). For backend-specific implementation details, see [Backend and Execution](#5).

## System Architecture

nGraph follows a layered architecture where computational graphs flow from frontend frameworks through optimization passes to backend execution engines. The system is built around a core graph representation using `Function` and `Node` classes, with extensive operation support and pluggable backend architecture.

### Core System Components

```mermaid
graph TB
    subgraph "Frontend Layer"
        ONNX["ONNX Import<br/>ngraph::onnx_import"]
        PythonAPI["Python API<br/>pyngraph module"]
        Serialization["Graph Serialization<br/>ngraph::serialize()"]
    end
    
    subgraph "Core nGraph Library"
        Function["ngraph::Function<br/>Computational Graph"]
        Node["ngraph::Node<br/>Operation Nodes"]
        Factory["ngraph::NodeFactory<br/>Operation Registry"]
        OpSet["Operation Sets<br/>opset/*.hpp"]
    end
    
    subgraph "Optimization Pipeline"
        PassManager["ngraph::pass::Manager"]
        ConstantFolding["ngraph::pass::ConstantFolding"]
        AlgebraicSimplification["ngraph::pass::AlgebraicSimplification"]
        PatternMatcher["ngraph::pattern::Matcher"]
    end
    
    subgraph "Backend Layer"
        BackendManager["ngraph::runtime::BackendManager"]
        CPUBackend["CPU_Backend"]
        INTBackend["INTBackend"]
        Executable["ngraph::runtime::Executable"]
    end
    
    subgraph "Build System"
        RootCMake["CMakeLists.txt"]
        NgraphCMake["src/ngraph/CMakeLists.txt"]
        OpVersionTable["op_version_tbl.hpp"]
    end
    
    ONNX --> Function
    PythonAPI --> Function
    Serialization --> Function
    
    Function --> Node
    Factory --> Node
    OpSet --> Factory
    
    Function --> PassManager
    PassManager --> ConstantFolding
    PassManager --> AlgebraicSimplification
    PassManager --> PatternMatcher
    
    PassManager --> BackendManager
    BackendManager --> CPUBackend
    BackendManager --> INTBackend
    CPUBackend --> Executable
    INTBackend --> Executable
    
    RootCMake --> NgraphCMake
    NgraphCMake --> OpVersionTable
    OpVersionTable --> Factory
```

**Sources:** [CMakeLists.txt:1-700](), [src/ngraph/CMakeLists.txt:1-865](), [src/ngraph/ngraph.hpp:1-101](), [src/ngraph/serializer.cpp:1-100]()

### Build System Architecture

The nGraph build system is based on CMake and manages external dependencies, code generation, and multi-backend compilation. The system generates operation dispatch tables and embedded resources at build time.

```mermaid
graph TD
    subgraph "Top-Level Build Configuration"
        RootCMake["CMakeLists.txt<br/>Project Configuration"]
        ExternalDeps["cmake/external/*.cmake<br/>Dependency Management"]
        BuildFlags["NGRAPH_*_ENABLE flags<br/>Feature Selection"]
    end
    
    subgraph "Core Library Build"
        NgraphCMake["src/ngraph/CMakeLists.txt<br/>Core Library Target"]
        CodegenCMake["src/ngraph/codegen/CMakeLists.txt<br/>Code Generation"]
        RuntimeCMake["src/ngraph/runtime/CMakeLists.txt<br/>Backend Support"]
    end
    
    subgraph "Generated Components"
        OpVersionTable["op_version_tbl.hpp<br/>Operation Dispatch"]
        VersionHeader["version.hpp<br/>Version Information"]
        ResourceHeaders["header_resource.hpp<br/>Embedded Resources"]
    end
    
    subgraph "External Dependencies"
        LLVM["LLVM/Clang<br/>JIT Compilation"]
        DNNL["DNNL (oneDNN)<br/>Optimized Kernels"]
        TBB["Intel TBB<br/>Threading"]
        ONNX["ONNX<br/>Model Format"]
        JSON["nlohmann_json<br/>Serialization"]
    end
    
    subgraph "Output Libraries"
        NgraphLib["libngraph.so/.a<br/>Core Library"]
        BackendLibs["Backend Libraries<br/>cpu_backend, interpreter_backend"]
        PythonExt["_pyngraph.so<br/>Python Extension"]
    end
    
    RootCMake --> ExternalDeps
    RootCMake --> BuildFlags
    RootCMake --> NgraphCMake
    
    NgraphCMake --> CodegenCMake
    NgraphCMake --> RuntimeCMake
    NgraphCMake --> OpVersionTable
    NgraphCMake --> VersionHeader
    NgraphCMake --> ResourceHeaders
    
    ExternalDeps --> LLVM
    ExternalDeps --> DNNL
    ExternalDeps --> TBB
    ExternalDeps --> ONNX
    ExternalDeps --> JSON
    
    NgraphCMake --> NgraphLib
    RuntimeCMake --> BackendLibs
    RootCMake --> PythonExt
    
    LLVM --> CodegenCMake
    DNNL --> NgraphLib
    TBB --> NgraphLib
```

**Sources:** [CMakeLists.txt:1-700](), [src/ngraph/CMakeLists.txt:700-730](), [src/ngraph/CMakeLists.txt:17-689]()

## Core Graph Representation

The nGraph library represents computational graphs using the `Function` class, which contains a directed acyclic graph of `Node` objects representing operations. Each node has typed inputs and outputs, with automatic shape and type inference.

| Component | Class | Purpose |
|-----------|-------|---------|
| Computational Graph | `ngraph::Function` | Top-level container for graph |
| Operations | `ngraph::Node` | Individual computation nodes |
| Parameters | `ngraph::op::v0::Parameter` | Graph input placeholders |
| Results | `ngraph::op::v0::Result` | Graph output nodes |
| Constants | `ngraph::op::v0::Constant` | Constant data nodes |

The operation system supports over 200 operations across multiple opsets, with automatic versioning and dispatch through the generated `op_version_tbl.hpp`. Operations are organized by version (`v0`, `v1`, `v3`) and functionality (arithmetic, logical, convolution, etc.).

**Sources:** [src/ngraph/function.hpp](), [src/ngraph/node.hpp](), [src/ngraph/ops.hpp:1-197](), [src/ngraph/CMakeLists.txt:700-721]()

## Runtime Execution Model

nGraph executes computational graphs through a backend abstraction layer. The `BackendManager` loads and manages different execution engines, each implementing the `Backend` interface. The reference implementation is the `INTExecutable` interpreter backend.

```mermaid
graph LR
    subgraph "Execution Flow"
        Function["ngraph::Function<br/>Input Graph"]
        Backend["Backend Interface<br/>runtime::Backend"]
        Executable["Executable Interface<br/>runtime::Executable"]
        Tensors["runtime::Tensor<br/>Input/Output Data"]
    end
    
    subgraph "Backend Implementations"
        INTBackend["INTBackend<br/>Reference Interpreter"]
        CPUBackend["CPU_Backend<br/>Optimized CPU"]
        INTExecutable["INTExecutable<br/>Direct Execution"]
        CPUExecutable["CPU_Executable<br/>Compiled Code"]
    end
    
    subgraph "Optimization Passes"
        PassManager["pass::Manager<br/>Pass Pipeline"]
        ConstantFolding["pass::ConstantFolding<br/>Constant Optimization"]
        FusedOpDecomp["pass::FusedOpDecomposition<br/>Op Lowering"]
    end
    
    Function --> PassManager
    PassManager --> ConstantFolding
    PassManager --> FusedOpDecomp
    PassManager --> Backend
    
    Backend --> INTBackend
    Backend --> CPUBackend
    
    INTBackend --> INTExecutable
    CPUBackend --> CPUExecutable
    
    INTExecutable --> Executable
    CPUExecutable --> Executable
    
    Executable --> Tensors
```

**Sources:** [src/ngraph/runtime/interpreter/int_executable.hpp:157-298](), [src/ngraph/runtime/interpreter/int_executable.cpp:119-249](), [src/ngraph/runtime/backend_manager.cpp](), [src/ngraph/runtime/backend.hpp]()

The interpreter backend (`INTExecutable`) provides a reference implementation that executes operations directly using CPU kernels in the `runtime::reference` namespace. It supports comprehensive operation coverage with type dispatch through template specialization.

**Sources:** [src/ngraph/runtime/interpreter/int_executable.hpp:298-1000](), [src/ngraph/runtime/interpreter/int_executable.cpp:251-278]()

---

# Page: Core Architecture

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

# Page: Graph Representation

# Graph Representation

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



This document covers how computational graphs are represented in nGraph using the `Node` and `Function` classes, including the input/output system, type inference, and validation mechanisms. For information about specific operations and their implementations, see [Operation System and Constants](#2.2). For details about optimization passes that transform graphs, see [Pass Infrastructure and Pattern Matching](#4.1).

## Core Architecture

The nGraph computational graph representation is built around two primary abstractions: individual operations represented by `Node` objects, and complete graphs represented by `Function` objects. The graph uses a dataflow model where nodes are connected through typed inputs and outputs.

```mermaid
graph TB
    subgraph "Function Level"
        Function["Function<br/>(Complete Graph)"]
        Parameters["ParameterVector<br/>(Graph Inputs)"]
        Results["ResultVector<br/>(Graph Outputs)"]
    end
    
    subgraph "Node Level"
        Node["Node<br/>(Base Class)"]
        OpNode["Specific Operations<br/>(Add, Multiply, etc.)"]
        NodeInputs["Input<Node><br/>(Input Connections)"]
        NodeOutputs["Output<Node><br/>(Output Connections)"]
    end
    
    subgraph "Type System"
        ElementType["element::Type<br/>(Data Type)"]
        PartialShape["PartialShape<br/>(Tensor Shape)"]
        TypeInfo["DiscreteTypeInfo<br/>(Operation Type)"]
    end
    
    subgraph "Validation"
        Validation["validate_and_infer_types()<br/>(Type Inference)"]
        Descriptors["descriptor::Tensor<br/>(Type + Shape)"]
    end
    
    Function --> Parameters
    Function --> Results
    Function --> Node
    Node --> OpNode
    Node --> NodeInputs
    Node --> NodeOutputs
    Node --> ElementType
    Node --> PartialShape
    Node --> TypeInfo
    Node --> Validation
    Validation --> Descriptors
```

**Core Graph Representation Components**

Sources: [src/ngraph/node.hpp:48-531](), [src/ngraph/function.hpp:34-144]()

## Node System

The `Node` class serves as the base class for all operations in the computational graph. Each node represents a specific computation with typed inputs and outputs.

### Node Class Hierarchy

```mermaid
graph TB
    Node["Node<br/>(Abstract Base)"]
    Parameter["op::v0::Parameter<br/>(Graph Input)"]
    Result["op::v0::Result<br/>(Graph Output)"] 
    Op["op::Op<br/>(Operation Base)"]
    Add["op::v1::Add"]
    Multiply["op::v1::Multiply"]
    Constant["op::v0::Constant"]
    
    Node --> Parameter
    Node --> Result
    Node --> Op
    Node --> Constant
    Op --> Add
    Op --> Multiply
```

### Key Node Properties

Each `Node` instance maintains:

- **Unique Identity**: Instance ID and name via `m_instance_id` and naming methods
- **Type Information**: Operation type through `get_type_info()` 
- **Input/Output Structure**: Collections of input and output descriptors
- **Shape and Type**: Element type and tensor shape for each output
- **Control Dependencies**: Execution ordering constraints

```cpp
// Node creation and basic properties
auto param = make_shared<op::v0::Parameter>(element::f32, Shape{2, 3});
auto constant = make_shared<op::v0::Constant>(element::f32, Shape{2, 3}, data);
auto add = make_shared<op::v1::Add>(param, constant);

// Access node properties  
auto name = add->get_name();              // Unique node name
auto type_info = add->get_type_info();    // Operation type
auto output_shape = add->get_output_shape(0);     // Shape of output 0
auto output_type = add->get_output_element_type(0); // Type of output 0
```

### Node Construction and Validation

Nodes are constructed with input arguments and undergo validation during construction:

[src/ngraph/node.cpp:44-49]() shows the constructor pattern where nodes call `validate_and_infer_types()` during initialization. The validation process:

1. **Input Validation**: Checks input compatibility and argument count
2. **Type Inference**: Determines output types based on input types  
3. **Shape Inference**: Computes output shapes from input shapes
4. **Constraint Checking**: Validates operation-specific requirements

Sources: [src/ngraph/node.hpp:125-531](), [src/ngraph/node.cpp:36-206]()

## Function System

The `Function` class represents a complete computational graph with defined inputs (parameters) and outputs (results).

### Function Structure

```mermaid
graph LR
    subgraph "Function Boundaries"
        Params["ParameterVector<br/>get_parameters()"]
        Results["ResultVector<br/>get_results()"]
    end
    
    subgraph "Internal Graph"
        Nodes["NodeVector<br/>get_ops()"]
        Connections["Input/Output<br/>Connections"]
    end
    
    Params --> Connections
    Connections --> Results
    Connections --> Nodes
```

### Function Construction

Functions are created by specifying the output nodes and parameters:

```cpp
// Create parameters
auto param1 = make_shared<op::v0::Parameter>(element::f32, Shape{2, 3});
auto param2 = make_shared<op::v0::Parameter>(element::f32, Shape{2, 3});

// Build computation
auto add = make_shared<op::v1::Add>(param1, param2);
auto result = make_shared<op::v0::Result>(add);

// Create function
auto function = make_shared<Function>(result, ParameterVector{param1, param2});
```

The function automatically discovers all nodes reachable from the results through graph traversal [src/ngraph/function.cpp:90-103]().

### Function Operations

Key function operations include:

- **Graph Traversal**: `get_ops()` returns all nodes in topological order
- **Validation**: `validate_nodes_and_infer_types()` validates the entire graph
- **Node Replacement**: `replace_node()` for graph transformations
- **Properties**: Access to input/output shapes, types, and sizes

Sources: [src/ngraph/function.hpp:34-144](), [src/ngraph/function.cpp:34-295]()

## Input/Output System

Nodes are connected through a strongly-typed input/output system that maintains graph structure and enables type checking.

### Input/Output Architecture

```mermaid
graph TB
    subgraph "Node A"
        NodeA["Node A"]
        OutputA["Output<Node><br/>index=0"]
    end
    
    subgraph "Node B"  
        NodeB["Node B"]
        InputB["Input<Node><br/>index=0"]
    end
    
    subgraph "Descriptors"
        OutputDesc["descriptor::Output<br/>(Shape + Type)"]
        InputDesc["descriptor::Input<br/>(Connection)"]
        Tensor["descriptor::Tensor<br/>(Type Information)"]
    end
    
    NodeA --> OutputA
    OutputA --> OutputDesc
    OutputDesc --> Tensor
    
    NodeB --> InputB  
    InputB --> InputDesc
    InputDesc --> OutputDesc
    
    OutputA -.->|"connects to"| InputB
```

### Connection Management

The input/output system handles:

- **Type Safety**: Ensures compatible types between connected nodes
- **Shape Propagation**: Propagates tensor shapes through the graph
- **Connection Tracking**: Maintains bidirectional references between inputs and outputs
- **Validation**: Checks connectivity and type compatibility

Example of connecting nodes:

```cpp
auto source_node = make_shared<op::v0::Parameter>(element::f32, Shape{2, 3});
auto target_node = make_shared<op::v0::Abs>();

// Connect nodes during construction
target_node->set_argument(0, source_node);

// Or access connections
auto input = target_node->input(0);           // Get input handle
auto output = source_node->output(0);         // Get output handle  
auto source_output = input.get_source_output(); // Navigate connection
```

Sources: [src/ngraph/node.hpp:462-496](), [src/ngraph/node.cpp:863-968]()

## Type Inference and Validation

The graph representation includes a comprehensive type inference and validation system that ensures graph correctness and determines output types.

### Validation Process Flow

```mermaid
graph TD
    Construction["Node Construction"]
    SetArgs["set_arguments()"]
    Validate["validate_and_infer_types()"]
    
    subgraph "Validation Steps"
        CheckInputs["Check Input Count<br/>& Compatibility"]
        InferTypes["Infer Output<br/>Element Types"]  
        InferShapes["Infer Output<br/>Shapes"]
        SetOutputs["set_output_type()"]
    end
    
    Construction --> SetArgs
    SetArgs --> Validate
    Validate --> CheckInputs
    CheckInputs --> InferTypes
    InferTypes --> InferShapes
    InferShapes --> SetOutputs
```

### Type Inference Methods

The `Node` base class provides helper methods for common validation patterns:

- **`validate_and_infer_elementwise_args()`**: For elementwise operations with broadcasting
- **`validate_and_infer_elementwise_arithmetic()`**: Arithmetic operations validation
- **`validate_and_infer_elementwise_logical()`**: Logical operations validation

[src/ngraph/node.cpp:757-825]() shows the implementation of elementwise validation that handles:
- Element type compatibility checking
- Automatic broadcasting shape inference  
- Error reporting with detailed messages

### Shape and Type Propagation

The system supports both static and dynamic shapes through the `PartialShape` class:

```cpp
// Static shape - fully known
auto static_param = make_shared<op::v0::Parameter>(element::f32, Shape{2, 3, 4});

// Dynamic shape - some dimensions unknown  
auto dynamic_param = make_shared<op::v0::Parameter>(
    element::f32, 
    PartialShape{2, Dimension::dynamic(), 4}
);

// Shape inference works with both
auto add = make_shared<op::v1::Add>(static_param, dynamic_param);
// Result shape: {2, ?, 4} where ? is determined by the dynamic dimension
```

Sources: [src/ngraph/node.cpp:206-230](), [src/ngraph/node.cpp:757-862]()

## Graph Traversal and Utilities

The graph representation provides comprehensive utilities for traversing and manipulating computational graphs.

### Traversal Functions

```mermaid
graph TB
    Function["Function or NodeVector"]
    TraversalTypes["Traversal Types"]
    
    subgraph "Traversal Methods"
        ForwardTraversal["traverse_nodes()<br/>(Parameters → Results)"]
        TopoSort["topological_sort()<br/>(Dependency Order)"]  
        SubgraphTopo["subgraph_topological_sort()<br/>(Subset Only)"]
        MapUnordered["map_unordered_ops()<br/>(Arbitrary Order)"]
    end
    
    subgraph "Use Cases"
        Validation["Graph Validation"]
        Optimization["Pass Application"]
        Serialization["Graph Serialization"]
        Analysis["Dependency Analysis"]
    end
    
    Function --> TraversalTypes
    TraversalTypes --> ForwardTraversal
    TraversalTypes --> TopoSort
    TraversalTypes --> SubgraphTopo
    TraversalTypes --> MapUnordered
    
    ForwardTraversal --> Validation
    TopoSort --> Optimization
    SubgraphTopo --> Analysis
    MapUnordered --> Serialization
```

### Graph Utilities

Key graph manipulation utilities include:

- **Node Replacement**: `replace_node()` for safely replacing nodes while preserving connections
- **Cloning**: `clone_nodes()` and `clone_function()` for duplicating graph structures  
- **Subgraph Extraction**: `extract_subgraph()` for isolating portions of graphs
- **Cycle Detection**: `check_for_cycles()` for validating graph integrity

Example of graph traversal:

```cpp
// Traverse all nodes in topological order
auto nodes = function->get_ordered_ops();

// Apply function to each node  
traverse_nodes(function, [](shared_ptr<Node> node) {
    cout << "Processing: " << node->get_name() << endl;
});

// Get nodes in dependency order
auto sorted = topological_sort(function->get_results());
```

### Node Replacement and Graph Transformation

The graph utilities support safe node replacement that maintains graph connectivity:

[src/ngraph/graph_util.cpp:154-244]() implements `replace_node()` which:
1. Validates replacement compatibility
2. Updates all downstream input connections  
3. Transfers control dependencies
4. Handles provenance tracking for debugging

Sources: [src/ngraph/graph_util.hpp:49-509](), [src/ngraph/graph_util.cpp:41-863]()

---

# Page: Operation System and Constants

# Operation System and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/assertion.cpp](src/ngraph/assertion.cpp)
- [src/ngraph/assertion.hpp](src/ngraph/assertion.hpp)
- [src/ngraph/factory.cpp](src/ngraph/factory.cpp)
- [src/ngraph/factory.hpp](src/ngraph/factory.hpp)
- [src/ngraph/op/constant.cpp](src/ngraph/op/constant.cpp)
- [src/ngraph/op/constant.hpp](src/ngraph/op/constant.hpp)
- [src/ngraph/pass/serialize.cpp](src/ngraph/pass/serialize.cpp)
- [src/ngraph/runtime/cpu/cpu_emitter.hpp](src/ngraph/runtime/cpu/cpu_emitter.hpp)
- [src/ngraph/runtime/cpu/cpu_tracing.cpp](src/ngraph/runtime/cpu/cpu_tracing.cpp)
- [src/ngraph/runtime/cpu/cpu_tracing.hpp](src/ngraph/runtime/cpu/cpu_tracing.hpp)
- [src/ngraph/runtime/executable.cpp](src/ngraph/runtime/executable.cpp)
- [src/ngraph/runtime/executable.hpp](src/ngraph/runtime/executable.hpp)
- [src/ngraph/runtime/host_tensor.cpp](src/ngraph/runtime/host_tensor.cpp)
- [src/ngraph/runtime/host_tensor.hpp](src/ngraph/runtime/host_tensor.hpp)
- [src/ngraph/runtime/tensor.cpp](src/ngraph/runtime/tensor.cpp)
- [src/ngraph/runtime/tensor.hpp](src/ngraph/runtime/tensor.hpp)
- [src/ngraph/serializer.hpp](src/ngraph/serializer.hpp)
- [src/ngraph/serializer_stub.cpp](src/ngraph/serializer_stub.cpp)
- [test/constant.cpp](test/constant.cpp)
- [test/opset1.cpp](test/opset1.cpp)
- [test/serialize.cpp](test/serialize.cpp)

</details>



This document explains the core operation system architecture, constant value handling, tensor management infrastructure, and how operations relate to their execution within nGraph. It covers the factory system for operation creation, the `Constant` operation implementation, tensor abstractions, and the bridge between graph representation and runtime execution.

For information about graph representation and node hierarchies, see [Graph Representation](#2.1). For details about specific backend execution implementations, see [Backend Architecture](#5.1).

## Operation System Architecture

The nGraph operation system is built around a factory-based architecture that enables dynamic creation and registration of operations. The system uses a template-based factory registry to manage operation types and their instantiation.

### Operation Factory System

```mermaid
graph TB
    subgraph "Factory System"
        FR["FactoryRegistry&lt;Node&gt;"]
        FM["m_factory_map"]
        Factory["Factory&lt;T&gt;()"]
    end
    
    subgraph "Operation Registration"
        REG["register_factory&lt;T&gt;()"]
        CREATE["create()"]
        TYPE_INFO["NodeTypeInfo"]
    end
    
    subgraph "Concrete Operations"
        OP_CONSTANT["op::v0::Constant"]
        OP_ADD["op::v1::Add"]
        OP_MULTIPLY["op::v1::Multiply"]
        BASE_OP["op::Op"]
    end
    
    FR --> FM
    FM --> Factory
    REG --> FM
    CREATE --> Factory
    Factory --> OP_CONSTANT
    Factory --> OP_ADD
    Factory --> OP_MULTIPLY
    
    OP_CONSTANT --> BASE_OP
    OP_ADD --> BASE_OP
    OP_MULTIPLY --> BASE_OP
    
    TYPE_INFO --> REG
```

The factory system automatically registers all operations defined in the operation version table during initialization. Each operation type has a unique `NodeTypeInfo` that serves as its identifier in the factory registry.

Sources: [src/ngraph/factory.hpp:30-106](), [src/ngraph/factory.cpp:29-46]()

### Operation Type Registration

The factory registry uses a template-based approach to register operation constructors:

```mermaid
graph LR
    subgraph "Registration Process"
        INIT["Static Initialization"]
        TABLE["op_version_tbl.hpp"]
        MACRO["NGRAPH_OP Macro"]
        REGISTER["register_factory&lt;T&gt;()"]
    end
    
    subgraph "Runtime Creation"
        REQUEST["create(type_info)"]
        LOOKUP["Factory Lookup"]
        CONSTRUCT["Constructor Call"]
        INSTANCE["Operation Instance"]
    end
    
    INIT --> TABLE
    TABLE --> MACRO
    MACRO --> REGISTER
    
    REQUEST --> LOOKUP
    LOOKUP --> CONSTRUCT
    CONSTRUCT --> INSTANCE
```

Sources: [src/ngraph/factory.cpp:39-41](), [src/ngraph/factory.hpp:45-49]()

## Constant Handling System

The `op::v0::Constant` class is a specialized operation that stores immutable tensor data within the computational graph. It provides type-safe access to constant values and supports various data types and initialization methods.

### Constant Class Architecture

```mermaid
graph TB
    subgraph "Constant Hierarchy"
        OP["op::Op"]
        CONSTANT["op::v0::Constant"]
        SCALAR_LIKE["op::v0::ScalarConstantLike"]
    end
    
    subgraph "Data Storage"
        ALIGNED_BUFFER["runtime::AlignedBuffer"]
        ELEMENT_TYPE["element::Type"]
        SHAPE["Shape"]
        DATA_PTR["void* m_data"]
    end
    
    subgraph "Access Methods"
        GET_VECTOR["get_vector&lt;T&gt;()"]
        GET_DATA_PTR["get_data_ptr&lt;T&gt;()"]
        CAST_VECTOR["cast_vector&lt;T&gt;()"]
        GET_VALUE_STRINGS["get_value_strings()"]
    end
    
    OP --> CONSTANT
    CONSTANT --> SCALAR_LIKE
    
    CONSTANT --> ALIGNED_BUFFER
    CONSTANT --> ELEMENT_TYPE
    CONSTANT --> SHAPE
    ALIGNED_BUFFER --> DATA_PTR
    
    CONSTANT --> GET_VECTOR
    CONSTANT --> GET_DATA_PTR
    CONSTANT --> CAST_VECTOR
    CONSTANT --> GET_VALUE_STRINGS
```

Sources: [src/ngraph/op/constant.hpp:37-567](), [src/ngraph/op/constant.cpp:28-636]()

### Constant Data Management

Constants support multiple initialization patterns and automatic memory management with proper alignment:

```mermaid
graph LR
    subgraph "Construction Patterns"
        VECTOR_INIT["Vector&lt;T&gt; values"]
        STRING_INIT["Vector&lt;string&gt; values"]
        SCALAR_INIT["Scalar value"]
        TENSOR_INIT["runtime::Tensor"]
        RAW_DATA["void* data"]
    end
    
    subgraph "Memory Management"
        ALLOCATE["allocate_buffer()"]
        ALIGNED_BUF["AlignedBuffer(64-byte)"]
        WRITE_VALUES["write_values&lt;T&gt;()"]
        BITWISE_CHECK["are_all_data_elements_bitwise_identical()"]
    end
    
    VECTOR_INIT --> ALLOCATE
    STRING_INIT --> ALLOCATE
    SCALAR_INIT --> ALLOCATE
    TENSOR_INIT --> ALLOCATE
    RAW_DATA --> ALLOCATE
    
    ALLOCATE --> ALIGNED_BUF
    ALIGNED_BUF --> WRITE_VALUES
    WRITE_VALUES --> BITWISE_CHECK
```

The constant system includes specialized handling for broadcasting single values to larger shapes and supports serialization/deserialization with proper handling of special float values like infinity and NaN.

Sources: [src/ngraph/op/constant.cpp:273-296](), [src/ngraph/op/constant.cpp:37-272]()

## Tensor Management

The tensor management system provides abstractions for storing and manipulating multidimensional array data, with concrete implementations for different execution contexts.

### Tensor Class Hierarchy

```mermaid
graph TB
    subgraph "Tensor Abstraction"
        TENSOR_BASE["runtime::Tensor"]
        HOST_TENSOR["runtime::HostTensor"]
        DESCRIPTOR["descriptor::Tensor"]
    end
    
    subgraph "Memory Management"
        MEMORY_PTR["void* m_memory_pointer"]
        ALLOCATED_BUF["void* m_allocated_buffer_pool"]
        ALIGNED_BUF["void* m_aligned_buffer_pool"]
        BUFFER_SIZE["size_t m_buffer_size"]
    end
    
    subgraph "Operations"
        READ_OP["read(void*, size_t)"]
        WRITE_OP["write(const void*, size_t)"]
        GET_DATA_PTR["get_data_ptr&lt;T&gt;()"]
        ALLOCATE_BUF["allocate_buffer()"]
    end
    
    TENSOR_BASE --> HOST_TENSOR
    TENSOR_BASE --> DESCRIPTOR
    
    HOST_TENSOR --> MEMORY_PTR
    HOST_TENSOR --> ALLOCATED_BUF
    HOST_TENSOR --> ALIGNED_BUF
    HOST_TENSOR --> BUFFER_SIZE
    
    HOST_TENSOR --> READ_OP
    HOST_TENSOR --> WRITE_OP
    HOST_TENSOR --> GET_DATA_PTR
    HOST_TENSOR --> ALLOCATE_BUF
```

Sources: [src/ngraph/runtime/tensor.hpp:32-121](), [src/ngraph/runtime/host_tensor.hpp:41-135]()

### Tensor Memory Management

The `HostTensor` implementation provides automatic memory allocation with proper alignment and supports both user-provided and internally-managed memory:

```mermaid
graph LR
    subgraph "Allocation Strategy"
        CHECK_STATIC["is_static()"]
        USER_MEM["User Memory"]
        AUTO_ALLOC["Auto Allocation"]
        ALIGN_64["64-byte Alignment"]
    end
    
    subgraph "Buffer Management"
        ALLOC_SIZE["allocation_size = buffer_size + alignment + 1"]
        MALLOC["ngraph_malloc()"]
        ALIGN_PTR["Align Pointer"]
        FINAL_BUF["m_aligned_buffer_pool"]
    end
    
    CHECK_STATIC --> USER_MEM
    CHECK_STATIC --> AUTO_ALLOC
    
    AUTO_ALLOC --> ALLOC_SIZE
    ALLOC_SIZE --> MALLOC
    MALLOC --> ALIGN_PTR
    ALIGN_PTR --> FINAL_BUF
    
    USER_MEM --> FINAL_BUF
```

Sources: [src/ngraph/runtime/host_tensor.cpp:72-103](), [src/ngraph/runtime/host_tensor.cpp:126-139]()

## Operation-Execution Relationship

Operations in the graph representation are transformed into executable code through backend-specific compilation processes. The system maintains the relationship between high-level operations and their runtime execution.

### Execution Pipeline Architecture

```mermaid
graph TB
    subgraph "Graph Operations"
        CONSTANT_OP["op::v0::Constant"]
        ADD_OP["op::v1::Add"]
        OTHER_OPS["Other Operations"]
    end
    
    subgraph "Compilation Layer"
        EXECUTABLE["runtime::Executable"]
        BACKEND["runtime::Backend"]
        COMPILATION["compile()"]
    end
    
    subgraph "Execution Layer"
        CALL_METHOD["call()"]
        INPUT_TENSORS["vector&lt;Tensor&gt; inputs"]
        OUTPUT_TENSORS["vector&lt;Tensor&gt; outputs"]
        VALIDATION["validate()"]
    end
    
    subgraph "Backend Implementation"
        CPU_EMITTER["CPU_Emitter"]
        CONSTANT_EMIT["emit&lt;Constant&gt;()"]
        CODE_GEN["Code Generation"]
    end
    
    CONSTANT_OP --> COMPILATION
    ADD_OP --> COMPILATION
    OTHER_OPS --> COMPILATION
    
    COMPILATION --> EXECUTABLE
    BACKEND --> EXECUTABLE
    
    EXECUTABLE --> CALL_METHOD
    CALL_METHOD --> INPUT_TENSORS
    CALL_METHOD --> OUTPUT_TENSORS
    CALL_METHOD --> VALIDATION
    
    COMPILATION --> CPU_EMITTER
    CPU_EMITTER --> CONSTANT_EMIT
    CONSTANT_EMIT --> CODE_GEN
```

Sources: [src/ngraph/runtime/executable.hpp:35-162](), [src/ngraph/runtime/cpu/cpu_emitter.hpp:52-332]()

### Constant-Tensor Integration

Constants in the graph are seamlessly integrated with the tensor system during execution, allowing constant data to be directly accessible as tensors:

```mermaid
graph LR
    subgraph "Constant Operation"
        CONST_DATA["Constant::m_data"]
        GET_DATA_PTR_CONST["get_data_ptr()"]
        ELEMENT_TYPE_CONST["m_element_type"]
        SHAPE_CONST["m_shape"]
    end
    
    subgraph "Tensor Creation"
        HOST_TENSOR_CTOR["HostTensor(constant)"]
        INITIALIZE["initialize()"]
        MEMCPY["memcpy()"]
        TENSOR_DATA["Tensor data"]
    end
    
    subgraph "Execution Context"
        EXECUTABLE_CALL["executable->call()"]
        TENSOR_VECTORS["input/output vectors"]
        VALIDATION_CHECK["validate tensors"]
    end
    
    CONST_DATA --> GET_DATA_PTR_CONST
    GET_DATA_PTR_CONST --> HOST_TENSOR_CTOR
    ELEMENT_TYPE_CONST --> HOST_TENSOR_CTOR
    SHAPE_CONST --> HOST_TENSOR_CTOR
    
    HOST_TENSOR_CTOR --> INITIALIZE
    INITIALIZE --> MEMCPY
    MEMCPY --> TENSOR_DATA
    
    TENSOR_DATA --> TENSOR_VECTORS
    TENSOR_VECTORS --> EXECUTABLE_CALL
    EXECUTABLE_CALL --> VALIDATION_CHECK
```

This integration ensures that constant values defined in the graph are efficiently accessible during execution without additional copying or transformation overhead.

Sources: [src/ngraph/runtime/host_tensor.cpp:105-116](), [src/ngraph/runtime/executable.cpp:32-98]()

---

# Page: Frontend Systems

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/frontend/onnx_import/CMakeLists.txt](src/ngraph/frontend/onnx_import/CMakeLists.txt)
- [src/ngraph/frontend/onnx_import/core/attribute.cpp](src/ngraph/frontend/onnx_import/core/attribute.cpp)
- [src/ngraph/frontend/onnx_import/core/attribute.hpp](src/ngraph/frontend/onnx_import/core/attribute.hpp)
- [src/ngraph/frontend/onnx_import/core/graph.cpp](src/ngraph/frontend/onnx_import/core/graph.cpp)
- [src/ngraph/frontend/onnx_import/core/graph.hpp](src/ngraph/frontend/onnx_import/core/graph.hpp)
- [src/ngraph/frontend/onnx_import/core/model.cpp](src/ngraph/frontend/onnx_import/core/model.cpp)
- [src/ngraph/frontend/onnx_import/core/model.hpp](src/ngraph/frontend/onnx_import/core/model.hpp)
- [src/ngraph/frontend/onnx_import/core/node.cpp](src/ngraph/frontend/onnx_import/core/node.cpp)
- [src/ngraph/frontend/onnx_import/core/node.hpp](src/ngraph/frontend/onnx_import/core/node.hpp)
- [src/ngraph/frontend/onnx_import/core/tensor.hpp](src/ngraph/frontend/onnx_import/core/tensor.hpp)
- [src/ngraph/frontend/onnx_import/core/value_info.hpp](src/ngraph/frontend/onnx_import/core/value_info.hpp)
- [src/ngraph/frontend/onnx_import/onnx.cpp](src/ngraph/frontend/onnx_import/onnx.cpp)
- [src/ngraph/frontend/onnx_import/onnx.hpp](src/ngraph/frontend/onnx_import/onnx.hpp)
- [src/ngraph/frontend/onnx_import/onnx_utils.hpp](src/ngraph/frontend/onnx_import/onnx_utils.hpp)
- [src/ngraph/frontend/onnx_import/op/supported_ops.md](src/ngraph/frontend/onnx_import/op/supported_ops.md)
- [src/ngraph/frontend/onnx_import/ops_bridge.cpp](src/ngraph/frontend/onnx_import/ops_bridge.cpp)
- [src/ngraph/frontend/onnx_import/ops_bridge.hpp](src/ngraph/frontend/onnx_import/ops_bridge.hpp)
- [test/models/onnx/erf_int32.prototxt](test/models/onnx/erf_int32.prototxt)

</details>



This document covers the systems responsible for converting external models and representations into nGraph's internal computational graph format. The frontend systems serve as the primary entry points for users to bring models from various deep learning frameworks into the nGraph ecosystem.

For information about the core graph representation and operations, see [Core Architecture](#2). For details about graph optimization after import, see [Optimization System](#4).

## Overview

The frontend systems provide adapters that translate external model formats into nGraph's unified representation. The primary frontend is the ONNX import system, which handles models from ONNX format and frameworks that export to ONNX.

```mermaid
graph TB
    subgraph "External Models"
        ONNX_MODEL["ONNX Model Files<br/>(.onnx, .pb)"]
        PYTHON_CODE["Python API<br/>Direct Construction"]
        SERIALIZED["Serialized nGraph<br/>(JSON/Binary)"]
    end
    
    subgraph "Frontend Layer"
        ONNX_IMPORT["onnx_import::import_onnx_model"]
        PYTHON_FACTORY["Python Operation Factory<br/>ngraph.ops.*"]
        DESERIALIZER["ngraph::deserialize"]
    end
    
    subgraph "Core Translation"
        ONNX_GRAPH["onnx_import::Graph"]
        ONNX_MODEL_CLASS["onnx_import::Model"]
        OPERATORS_BRIDGE["OperatorsBridge"]
        OP_REGISTRY["Operation Registry<br/>REGISTER_OPERATOR macros"]
    end
    
    subgraph "nGraph Core"
        NGRAPH_FUNCTION["ngraph::Function"]
        NGRAPH_NODES["ngraph::Node"]
        PARAMETER_VECTOR["ParameterVector"]
    end
    
    ONNX_MODEL --> ONNX_IMPORT
    PYTHON_CODE --> PYTHON_FACTORY
    SERIALIZED --> DESERIALIZER
    
    ONNX_IMPORT --> ONNX_GRAPH
    ONNX_IMPORT --> ONNX_MODEL_CLASS
    ONNX_GRAPH --> OPERATORS_BRIDGE
    OPERATORS_BRIDGE --> OP_REGISTRY
    
    PYTHON_FACTORY --> NGRAPH_NODES
    DESERIALIZER --> NGRAPH_FUNCTION
    
    ONNX_GRAPH --> NGRAPH_FUNCTION
    NGRAPH_FUNCTION --> NGRAPH_NODES
    NGRAPH_FUNCTION --> PARAMETER_VECTOR
```

Sources: [src/ngraph/frontend/onnx_import/onnx.hpp:54-82](), [src/ngraph/frontend/onnx_import/ops_bridge.hpp:62-131](), [src/ngraph/frontend/onnx_import/core/graph.hpp:33-78]()

## ONNX Import Pipeline

The ONNX import system follows a multi-stage pipeline that processes ONNX protobuf models and converts them to nGraph functions:

```mermaid
graph TD
    subgraph "Input Processing"
        STREAM["std::istream<br/>Binary/Text Proto"]
        FILE_PATH["File Path<br/>(.onnx)"]
        PROTO_PARSE["ONNX_NAMESPACE::ModelProto<br/>ParseFromIstream"]
    end
    
    subgraph "Model Analysis"
        MODEL_WRAPPER["onnx_import::Model"]
        OPSET_IMPORT["opset_import<br/>Domain Registration"]
        OP_AVAILABILITY["is_operator_available<br/>Validation"]
    end
    
    subgraph "Graph Construction"
        GRAPH_WRAPPER["onnx_import::Graph"]
        INITIALIZER_PROC["Process Initializers<br/>m_initializers"]
        INPUT_PROC["Process Inputs<br/>m_inputs, m_parameters"]
        NODE_PROC["Process Nodes<br/>m_nodes"]
    end
    
    subgraph "Operation Translation"
        OPERATORS_BRIDGE_LOOKUP["OperatorsBridge::get_operator"]
        OP_FACTORY["Operator Factory Function"]
        NGRAPH_NODES["OutputVector<br/>nGraph Nodes"]
    end
    
    subgraph "Function Assembly"
        NGRAPH_FUNCTION["ngraph::Function"]
        OUTPUT_VECTOR["get_ng_outputs()"]
        PARAMETER_VECTOR["get_ng_parameters()"]
    end
    
    STREAM --> PROTO_PARSE
    FILE_PATH --> PROTO_PARSE
    PROTO_PARSE --> MODEL_WRAPPER
    
    MODEL_WRAPPER --> OPSET_IMPORT
    MODEL_WRAPPER --> OP_AVAILABILITY
    OP_AVAILABILITY --> GRAPH_WRAPPER
    
    GRAPH_WRAPPER --> INITIALIZER_PROC
    GRAPH_WRAPPER --> INPUT_PROC
    GRAPH_WRAPPER --> NODE_PROC
    
    NODE_PROC --> OPERATORS_BRIDGE_LOOKUP
    OPERATORS_BRIDGE_LOOKUP --> OP_FACTORY
    OP_FACTORY --> NGRAPH_NODES
    
    NGRAPH_NODES --> OUTPUT_VECTOR
    INPUT_PROC --> PARAMETER_VECTOR
    OUTPUT_VECTOR --> NGRAPH_FUNCTION
    PARAMETER_VECTOR --> NGRAPH_FUNCTION
```

Sources: [src/ngraph/frontend/onnx_import/onnx.cpp:54-80](), [src/ngraph/frontend/onnx_import/core/graph.cpp:97-187](), [src/ngraph/frontend/onnx_import/core/model.cpp:27-46]()

## Core Frontend Components

### Model Class

The `onnx_import::Model` class wraps the ONNX ModelProto and manages operator set registration:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `m_model_proto` | ONNX model protobuf pointer | Access to raw model data |
| `m_opset` | Domain to OperatorSet mapping | `get_operator()`, `is_operator_available()` |
| Constructor | Processes `opset_import` fields | Registers operator sets by domain |

Sources: [src/ngraph/frontend/onnx_import/core/model.hpp:30-85](), [src/ngraph/frontend/onnx_import/core/model.cpp:27-46]()

### Graph Class

The `onnx_import::Graph` class processes ONNX GraphProto and maintains the conversion state:

| Member | Type | Purpose |
|--------|------|---------|
| `m_graph_proto` | `const ONNX_NAMESPACE::GraphProto*` | Source graph definition |
| `m_nodes` | `std::vector<Node>` | ONNX nodes in the graph |
| `m_inputs` | `std::vector<ValueInfo>` | Graph input specifications |
| `m_outputs` | `std::vector<ValueInfo>` | Graph output specifications |
| `m_parameters` | `ParameterVector` | nGraph parameter nodes |
| `m_ng_node_cache` | `std::map<std::string, Output<ngraph::Node>>` | Name to nGraph node mapping |
| `m_initializers` | `std::map<std::string, Tensor>` | Constant tensor values |

Sources: [src/ngraph/frontend/onnx_import/core/graph.hpp:62-71](), [src/ngraph/frontend/onnx_import/core/graph.cpp:97-187]()

### Node Class

The `onnx_import::Node` class provides a wrapper around ONNX NodeProto with convenient attribute access:

```mermaid
graph LR
    subgraph "Node Interface"
        NODE_PROTO["ONNX_NAMESPACE::NodeProto"]
        NODE_WRAPPER["onnx_import::Node"]
        NODE_IMPL["Node::Impl<br/>(PIMPL)"]
    end
    
    subgraph "Attribute System"
        ATTR_VECTOR["std::vector<Attribute>"]
        ATTR_ACCESS["get_attribute_value<T>()"]
        ATTR_TYPES["float, int64_t, string,<br/>Tensor, Graph, vectors"]
    end
    
    subgraph "Node Conversion"
        GET_NG_INPUTS["get_ng_inputs()"]
        GET_NG_NODES["get_ng_nodes()"]
        MAKE_NG_NODES["Graph::make_ng_nodes()"]
    end
    
    NODE_PROTO --> NODE_IMPL
    NODE_WRAPPER --> NODE_IMPL
    NODE_IMPL --> ATTR_VECTOR
    ATTR_VECTOR --> ATTR_ACCESS
    ATTR_ACCESS --> ATTR_TYPES
    
    NODE_WRAPPER --> GET_NG_INPUTS
    NODE_WRAPPER --> GET_NG_NODES
    GET_NG_NODES --> MAKE_NG_NODES
```

Sources: [src/ngraph/frontend/onnx_import/core/node.hpp:53-95](), [src/ngraph/frontend/onnx_import/core/node.cpp:29-384]()

### Tensor Class

The `onnx_import::Tensor` class handles ONNX tensor data conversion to nGraph constants:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_shape()` | Extract tensor dimensions | `const Shape&` |
| `get_data<T>()` | Get typed tensor data | `std::vector<T>` |
| `get_ng_type()` | Convert ONNX to nGraph element type | `const element::Type&` |
| `get_ng_constant()` | Create nGraph constant node | `std::shared_ptr<ngraph::op::v0::Constant>` |

The tensor class supports various ONNX data types including `float32`, `int32`, `int64`, `bool`, `float16`, and others through template specialization.

Sources: [src/ngraph/frontend/onnx_import/core/tensor.hpp:363-522]()

## Operation Registration System

The `OperatorsBridge` manages the mapping between ONNX operators and nGraph operation factory functions:

```mermaid
graph TB
    subgraph "Registration Structure"
        OPERATORS_BRIDGE["OperatorsBridge<br/>(Singleton)"]
        DOMAIN_MAP["m_map<br/>domain -> op_name -> version -> Operator"]
        REGISTER_MACRO["REGISTER_OPERATOR<br/>(name, version, function)"]
    end
    
    subgraph "Version Management"
        VERSION_LOOKUP["find(version, map)<br/>Latest Compatible Version"]
        OPSET_SUPPORT["LATEST_SUPPORTED_ONNX_OPSET_VERSION"]
        VERSION_CHECK["Version Compatibility<br/>Fallback Logic"]
    end
    
    subgraph "Operation Factory"
        OP_FUNCTIONS["op::set_1::add<br/>op::set_1::conv<br/>op::set_11::clip"]
        BIND_PLACEHOLDER["std::bind(fn, std::placeholders::_1)"]
        NODE_TO_OUTPUT["Node -> OutputVector"]
    end
    
    subgraph "Supported Operations"
        MATH_OPS["Math: Add, Mul, Sub, Div<br/>Trigonometric: Sin, Cos, Tan"]
        NEURAL_OPS["Conv, BatchNorm, Relu<br/>MaxPool, AveragePool"]
        TENSOR_OPS["Reshape, Transpose<br/>Concat, Split, Gather"]
        REDUCTION_OPS["ReduceSum, ReduceMean<br/>ReduceMax, ReduceMin"]
    end
    
    OPERATORS_BRIDGE --> DOMAIN_MAP
    REGISTER_MACRO --> DOMAIN_MAP
    DOMAIN_MAP --> VERSION_LOOKUP
    VERSION_LOOKUP --> OPSET_SUPPORT
    OPSET_SUPPORT --> VERSION_CHECK
    
    DOMAIN_MAP --> OP_FUNCTIONS
    OP_FUNCTIONS --> BIND_PLACEHOLDER
    BIND_PLACEHOLDER --> NODE_TO_OUTPUT
    
    OP_FUNCTIONS --> MATH_OPS
    OP_FUNCTIONS --> NEURAL_OPS
    OP_FUNCTIONS --> TENSOR_OPS
    OP_FUNCTIONS --> REDUCTION_OPS
```

The registration system uses a three-level map structure: `domain -> operator_name -> version -> factory_function`. The `REGISTER_OPERATOR` macro populates this structure during static initialization.

Sources: [src/ngraph/frontend/onnx_import/ops_bridge.cpp:242-384](), [src/ngraph/frontend/onnx_import/ops_bridge.hpp:108-129]()

## Data Flow and Processing

The frontend systems process external models through several key data transformations:

### ONNX Import Data Flow

1. **Input Processing**: ONNX protobuf parsing via `ParseFromIstream()` or `TextFormat::Parse()`
2. **Model Validation**: Operator availability checking and domain registration
3. **Graph Processing**: Sequential processing of initializers, inputs, and nodes
4. **Node Translation**: Factory function lookup and execution via `OperatorsBridge`
5. **Function Assembly**: Construction of `ngraph::Function` with proper inputs/outputs

### Tensor Data Handling

The system handles various tensor storage formats in ONNX:
- Raw binary data (`has_raw_data()`)
- Typed arrays (`float_data()`, `int32_data()`, etc.)
- External data references (not fully supported)

Data type conversion supports the following mappings:

| ONNX Type | nGraph Type | C++ Type |
|-----------|-------------|----------|
| `FLOAT` | `element::f32` | `float` |
| `INT32` | `element::i32` | `int32_t` |
| `INT64` | `element::i64` | `int64_t` |
| `BOOL` | `element::boolean` | `char` |
| `FLOAT16` | `element::f16` | `ngraph::float16` |

Sources: [src/ngraph/frontend/onnx_import/core/tensor.hpp:435-471](), [src/ngraph/frontend/onnx_import/onnx.cpp:54-80]()

### Supported Operations

The ONNX frontend supports over 100 operators across multiple ONNX opset versions. Key operator categories include:

- **Arithmetic**: Add, Sub, Mul, Div, Pow, Abs, Neg
- **Neural Network**: Conv, BatchNormalization, Relu, MaxPool, AveragePool
- **Tensor Manipulation**: Reshape, Transpose, Concat, Split, Squeeze, Unsqueeze
- **Reduction**: ReduceSum, ReduceMean, ReduceMax, ReduceMin
- **Comparison**: Equal, Greater, Less
- **Logical**: And, Or, Not, Xor

Sources: [src/ngraph/frontend/onnx_import/op/supported_ops.md:16-133](), [src/ngraph/frontend/onnx_import/CMakeLists.txt:19-246]()

---

# Page: ONNX Model Import

# ONNX Model Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/frontend/onnx_import/CMakeLists.txt](src/ngraph/frontend/onnx_import/CMakeLists.txt)
- [src/ngraph/frontend/onnx_import/core/attribute.cpp](src/ngraph/frontend/onnx_import/core/attribute.cpp)
- [src/ngraph/frontend/onnx_import/core/attribute.hpp](src/ngraph/frontend/onnx_import/core/attribute.hpp)
- [src/ngraph/frontend/onnx_import/core/graph.cpp](src/ngraph/frontend/onnx_import/core/graph.cpp)
- [src/ngraph/frontend/onnx_import/core/graph.hpp](src/ngraph/frontend/onnx_import/core/graph.hpp)
- [src/ngraph/frontend/onnx_import/core/model.cpp](src/ngraph/frontend/onnx_import/core/model.cpp)
- [src/ngraph/frontend/onnx_import/core/model.hpp](src/ngraph/frontend/onnx_import/core/model.hpp)
- [src/ngraph/frontend/onnx_import/core/node.cpp](src/ngraph/frontend/onnx_import/core/node.cpp)
- [src/ngraph/frontend/onnx_import/core/node.hpp](src/ngraph/frontend/onnx_import/core/node.hpp)
- [src/ngraph/frontend/onnx_import/core/tensor.hpp](src/ngraph/frontend/onnx_import/core/tensor.hpp)
- [src/ngraph/frontend/onnx_import/core/value_info.hpp](src/ngraph/frontend/onnx_import/core/value_info.hpp)
- [src/ngraph/frontend/onnx_import/onnx.cpp](src/ngraph/frontend/onnx_import/onnx.cpp)
- [src/ngraph/frontend/onnx_import/onnx.hpp](src/ngraph/frontend/onnx_import/onnx.hpp)
- [src/ngraph/frontend/onnx_import/onnx_utils.hpp](src/ngraph/frontend/onnx_import/onnx_utils.hpp)
- [src/ngraph/frontend/onnx_import/op/supported_ops.md](src/ngraph/frontend/onnx_import/op/supported_ops.md)
- [src/ngraph/frontend/onnx_import/ops_bridge.cpp](src/ngraph/frontend/onnx_import/ops_bridge.cpp)
- [src/ngraph/frontend/onnx_import/ops_bridge.hpp](src/ngraph/frontend/onnx_import/ops_bridge.hpp)
- [test/models/onnx/erf_int32.prototxt](test/models/onnx/erf_int32.prototxt)

</details>



The ONNX Model Import system provides functionality to convert ONNX (Open Neural Network Exchange) models into nGraph `Function` representations. This system parses ONNX protobuf models, validates supported operations, converts ONNX graph structures to nGraph nodes, and handles type inference and shape propagation.

For information about the Python API for ONNX import, see [Python API](#3.2). For details about graph serialization in other formats, see [Graph Serialization](#3.3).

## System Architecture

The ONNX import system is built as a shared library (`onnx_importer`) that bridges ONNX protobuf definitions to nGraph's internal representation. The system supports ONNX opset version 11 and provides extensible operator registration for custom operations.

### Import Flow Overview

```mermaid
graph TB
    subgraph "Input Sources"
        ONNX_FILE["ONNX Model File"]
        ONNX_STREAM["std::istream"]
        ONNX_PROTOTXT["ONNX Prototxt"]
    end
    
    subgraph "Parsing Layer"
        PARSER["Protobuf Parser<br/>ModelProto"]
        TEXT_PARSER["TextFormat Parser<br/>Prototxt"]
    end
    
    subgraph "Core Import Classes"
        MODEL["onnx_import::Model<br/>Operator Set Management"]
        GRAPH["onnx_import::Graph<br/>Graph Conversion"]
        NODE["onnx_import::Node<br/>Node Processing"]
    end
    
    subgraph "Operator System"
        OPS_BRIDGE["OperatorsBridge<br/>Operator Registry"]
        OP_FACTORY["Operator Factory Functions<br/>ONNX→nGraph Conversion"]
    end
    
    subgraph "nGraph Output"
        NG_FUNCTION["ngraph::Function<br/>Computational Graph"]
        NG_NODES["ngraph::Node Objects<br/>Operations & Parameters"]
    end
    
    ONNX_FILE --> PARSER
    ONNX_STREAM --> PARSER
    ONNX_PROTOTXT --> TEXT_PARSER
    
    PARSER --> MODEL
    TEXT_PARSER --> MODEL
    
    MODEL --> GRAPH
    GRAPH --> NODE
    
    NODE --> OPS_BRIDGE
    OPS_BRIDGE --> OP_FACTORY
    OP_FACTORY --> NG_NODES
    
    GRAPH --> NG_FUNCTION
    NG_NODES --> NG_FUNCTION
```

**Sources:** [src/ngraph/frontend/onnx_import/onnx.cpp:54-80](), [src/ngraph/frontend/onnx_import/core/graph.cpp:97-187]()

### Core Component Relationships

```mermaid
graph TB
    subgraph "ONNX Protobuf Wrappers"
        MODEL_PROTO["ONNX_NAMESPACE::ModelProto"]
        GRAPH_PROTO["ONNX_NAMESPACE::GraphProto"]
        NODE_PROTO["ONNX_NAMESPACE::NodeProto"]
        TENSOR_PROTO["ONNX_NAMESPACE::TensorProto"]
        VALUE_INFO_PROTO["ONNX_NAMESPACE::ValueInfoProto"]
        ATTR_PROTO["ONNX_NAMESPACE::AttributeProto"]
    end
    
    subgraph "nGraph Import Wrappers"
        MODEL_CLASS["onnx_import::Model<br/>m_model_proto<br/>m_opset"]
        GRAPH_CLASS["onnx_import::Graph<br/>m_graph_proto<br/>m_nodes<br/>m_ng_node_cache"]
        NODE_CLASS["onnx_import::Node<br/>Impl pattern<br/>attribute access"]
        TENSOR_CLASS["onnx_import::Tensor<br/>get_ng_constant()"]
        VALUE_INFO_CLASS["onnx_import::ValueInfo<br/>get_ng_parameter()"]
        ATTRIBUTE_CLASS["onnx_import::Attribute<br/>typed value access"]
    end
    
    subgraph "nGraph Core Objects"
        NG_FUNCTION["ngraph::Function"]
        NG_PARAMETER["ngraph::op::v0::Parameter"]
        NG_CONSTANT["ngraph::op::v0::Constant"]
        NG_NODE["ngraph::Node"]
    end
    
    MODEL_PROTO --> MODEL_CLASS
    GRAPH_PROTO --> GRAPH_CLASS
    NODE_PROTO --> NODE_CLASS
    TENSOR_PROTO --> TENSOR_CLASS
    VALUE_INFO_PROTO --> VALUE_INFO_CLASS
    ATTR_PROTO --> ATTRIBUTE_CLASS
    
    MODEL_CLASS --> GRAPH_CLASS
    GRAPH_CLASS --> NODE_CLASS
    NODE_CLASS --> ATTRIBUTE_CLASS
    
    TENSOR_CLASS --> NG_CONSTANT
    VALUE_INFO_CLASS --> NG_PARAMETER
    GRAPH_CLASS --> NG_FUNCTION
    NODE_CLASS --> NG_NODE
```

**Sources:** [src/ngraph/frontend/onnx_import/core/model.hpp:30-78](), [src/ngraph/frontend/onnx_import/core/graph.hpp:33-71](), [src/ngraph/frontend/onnx_import/core/node.hpp:53-95]()

## Core Import Classes

### Model Class

The `Model` class wraps an ONNX `ModelProto` and manages operator set registration for different domains. It maintains a map of enabled operator sets and provides operator lookup functionality.

| Method | Purpose |
|--------|---------|
| `get_operator()` | Retrieves operator implementation by name and domain |
| `is_operator_available()` | Checks if an operator is supported |
| `enable_opset_domain()` | Enables operators from a specific domain |

The constructor processes the `opset_import` field to register operator sets for each domain, defaulting to the standard ONNX domain when not specified.

**Sources:** [src/ngraph/frontend/onnx_import/core/model.cpp:27-46](), [src/ngraph/frontend/onnx_import/core/model.hpp:42-73]()

### Graph Class

The `Graph` class handles the conversion of ONNX graph structures to nGraph representations. It processes initializers, inputs, outputs, and nodes while maintaining a cache of converted nGraph nodes.

Key responsibilities include:
- Processing ONNX initializers into nGraph `Constant` nodes
- Converting ONNX inputs to nGraph `Parameter` nodes 
- Validating operator availability before conversion
- Managing node name to nGraph node mappings in `m_ng_node_cache`
- Setting friendly names and provenance tags

**Sources:** [src/ngraph/frontend/onnx_import/core/graph.cpp:97-187](), [src/ngraph/frontend/onnx_import/core/graph.hpp:42-70]()

### Node Class

The `Node` class wraps ONNX `NodeProto` objects and provides access to node properties, attributes, and input/output information. It uses the Pimpl idiom with a custom deleter for the incomplete `Impl` type.

The class provides templated attribute access methods for different data types and handles the conversion from ONNX nodes to nGraph node vectors through the `get_ng_nodes()` method.

**Sources:** [src/ngraph/frontend/onnx_import/core/node.cpp:29-384](), [src/ngraph/frontend/onnx_import/core/node.hpp:88-94]()

## Operator Registration and Bridging

### OperatorsBridge Architecture

```mermaid
graph TB
    subgraph "Registration Structure"
        BRIDGE["OperatorsBridge<br/>Singleton Pattern"]
        DOMAIN_MAP["m_map<br/>unordered_map<domain, ops>"]
        OP_MAP["unordered_map<op_name, versions>"]
        VERSION_MAP["map<version, Operator>"]
    end
    
    subgraph "Operator Functions"
        OP_IMPL["Operator Function<br/>std::function<OutputVector(Node&)>"]
        SET_1["op::set_1::*<br/>Version 1 Implementations"]
        SET_7["op::set_7::*<br/>Version 7 Implementations"]
        SET_11["op::set_11::*<br/>Version 11 Implementations"]
    end
    
    subgraph "Registration Macros"
        REG_MACRO["REGISTER_OPERATOR<br/>Macro Registration"]
        BIND_FUNC["std::bind<br/>Function Binding"]
    end
    
    BRIDGE --> DOMAIN_MAP
    DOMAIN_MAP --> OP_MAP
    OP_MAP --> VERSION_MAP
    VERSION_MAP --> OP_IMPL
    
    REG_MACRO --> BIND_FUNC
    BIND_FUNC --> OP_IMPL
    
    SET_1 --> OP_IMPL
    SET_7 --> OP_IMPL
    SET_11 --> OP_IMPL
```

**Sources:** [src/ngraph/frontend/onnx_import/ops_bridge.hpp:108-110](), [src/ngraph/frontend/onnx_import/ops_bridge.cpp:242-244]()

The `OperatorsBridge` maintains a nested map structure organizing operators by domain, name, and version. The registration system uses the `REGISTER_OPERATOR` macro to bind versioned operator implementations to the registry.

### Supported Operations

The system supports over 100 ONNX operators across multiple opset versions. Major categories include:

| Category | Examples | Support Level |
|----------|----------|---------------|
| Arithmetic | `Add`, `Sub`, `Mul`, `Div` | Full support v1-11 |
| Activation | `Relu`, `Sigmoid`, `Tanh` | Full support |
| Convolution | `Conv`, `ConvTranspose` | Full support |
| Pooling | `MaxPool`, `AveragePool` | Full support |
| Normalization | `BatchNormalization`, `LRN` | Full support |
| Shape Ops | `Reshape`, `Transpose`, `Squeeze` | Full support |
| Reduction | `ReduceSum`, `ReduceMean` | Full support |

**Sources:** [src/ngraph/frontend/onnx_import/op/supported_ops.md:16-134](), [src/ngraph/frontend/onnx_import/ops_bridge.cpp:247-384]()

## Data Type and Tensor Handling

### Tensor Conversion System

The `Tensor` class handles conversion between ONNX tensor data and nGraph constants. It supports both raw binary data and typed field access from ONNX `TensorProto` objects.

```mermaid
graph LR
    subgraph "ONNX Data Formats"
        RAW_DATA["TensorProto.raw_data<br/>Binary Format"]
        TYPED_DATA["TensorProto.*_data<br/>Typed Fields"]
    end
    
    subgraph "Tensor Processing"
        TENSOR_CLASS["onnx_import::Tensor<br/>Data Extraction"]
        TYPE_CONVERSION["Element Type Mapping<br/>ONNX→nGraph Types"]
    end
    
    subgraph "nGraph Output"
        NG_CONSTANT["ngraph::op::v0::Constant<br/>Typed Tensor Data"]
    end
    
    RAW_DATA --> TENSOR_CLASS
    TYPED_DATA --> TENSOR_CLASS
    TENSOR_CLASS --> TYPE_CONVERSION
    TYPE_CONVERSION --> NG_CONSTANT
```

**Sources:** [src/ngraph/frontend/onnx_import/core/tensor.hpp:474-504](), [src/ngraph/frontend/onnx_import/core/tensor.hpp:435-471]()

The system supports all standard ONNX data types including floating point, integer, and boolean types, with automatic conversion to corresponding nGraph element types.

## Import Process Implementation

### Main Import Functions

The system provides two primary entry points for ONNX model import:

- `import_onnx_model(std::istream& stream)` - Imports from input stream
- `import_onnx_model(const std::string& file_path)` - Imports from file path

Both functions handle binary protobuf and text format parsing, with automatic fallback between formats.

**Sources:** [src/ngraph/frontend/onnx_import/onnx.cpp:54-90](), [src/ngraph/frontend/onnx_import/onnx.hpp:59-82]()

### Build Configuration

The ONNX import system is configured through CMake with the following key settings:

- `ONNX_OPSET_VERSION` set to 11 (latest supported version)
- Shared library `onnx_importer` with hidden symbol visibility
- Dependencies on `ngraph`, `onnx`, and `onnx_proto` libraries
- Compiler-specific warning suppressions for ONNX headers

**Sources:** [src/ngraph/frontend/onnx_import/CMakeLists.txt:17-271]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/sphinx/source/python_api/_autosummary/ngraph.ops.rst](doc/sphinx/source/python_api/_autosummary/ngraph.ops.rst)
- [python/setup.py](python/setup.py)
- [python/src/ngraph/__init__.py](python/src/ngraph/__init__.py)
- [python/src/ngraph/ops.py](python/src/ngraph/ops.py)
- [python/src/ngraph/utils/input_validation.py](python/src/ngraph/utils/input_validation.py)
- [python/test/ngraph/test_create_op.py](python/test/ngraph/test_create_op.py)
- [python/test/ngraph/test_data_movement.py](python/test/ngraph/test_data_movement.py)
- [python/test/ngraph/test_input_validation.py](python/test/ngraph/test_input_validation.py)
- [python/test/ngraph/test_normalization.py](python/test/ngraph/test_normalization.py)
- [python/test/ngraph/test_ops_binary.py](python/test/ngraph/test_ops_binary.py)
- [python/test/ngraph/test_ops_fused.py](python/test/ngraph/test_ops_fused.py)
- [python/test/ngraph/test_ops_scatter.py](python/test/ngraph/test_ops_scatter.py)
- [python/test/ngraph/test_sequence_processing.py](python/test/ngraph/test_sequence_processing.py)
- [src/ngraph/op/interpolate.cpp](src/ngraph/op/interpolate.cpp)
- [src/ngraph/op/interpolate.hpp](src/ngraph/op/interpolate.hpp)
- [src/ngraph/op/region_yolo.cpp](src/ngraph/op/region_yolo.cpp)
- [src/ngraph/op/region_yolo.hpp](src/ngraph/op/region_yolo.hpp)
- [test/type_prop_layers.cpp](test/type_prop_layers.cpp)

</details>



The Python API provides a high-level interface for creating and executing computational graphs using nGraph. It serves as the primary way for Python applications to define neural network computations, leveraging the underlying C++ nGraph library through Python bindings built with pybind11.

For information about importing external models, see [ONNX Model Import](#3.1). For details about the core graph representation classes, see [Graph Representation](#2.1). For execution and backend information, see [Backend Architecture](#5.1).

## Python Bindings Architecture

The Python API is implemented as a C++ extension module that exposes nGraph's core functionality to Python. The bindings are built using pybind11 and provide a Pythonic interface to the underlying C++ classes and operations.

```mermaid
graph TB
    subgraph "Python Layer"
        PY_API["ngraph module"]
        OPS_PY["ops.py<br/>Factory Functions"]
        UTILS["utils/<br/>Helper Modules"]
    end
    
    subgraph "Pybind11 Bindings"
        PYNGRAPH["_pyngraph.so<br/>C++ Extension"]
        BINDINGS["pyngraph/ C++ Sources"]
    end
    
    subgraph "Core nGraph C++"
        NGRAPH_LIB["libngraph.so<br/>Core Library"]
        NODE_CLASSES["Node, Function, etc."]
        FACTORIES["NodeFactory"]
    end
    
    PY_API --> PYNGRAPH
    OPS_PY --> PYNGRAPH
    PYNGRAPH --> BINDINGS
    BINDINGS --> NGRAPH_LIB
    NGRAPH_LIB --> NODE_CLASSES
    NGRAPH_LIB --> FACTORIES
    
    style PYNGRAPH fill:#e1f5fe
    style BINDINGS fill:#f3e5f5
    style NGRAPH_LIB fill:#e8f5e8
```

The extension module is built by compiling C++ source files that use pybind11 to expose nGraph classes and functions. The build process links against the core nGraph library and optional components like the ONNX importer.

Sources: [python/setup.py:181-298](), [python/setup.py:390-409]()

## Operation Factory System

The Python API provides factory functions for creating nGraph operations through a centralized system. Each operation type has a corresponding Python function that creates the appropriate C++ node using the `NodeFactory` class.

```mermaid
graph LR
    subgraph "Python Operation Factories"
        OPS_MODULE["ops.py"]
        PARAM_FUNC["parameter()"]
        CONST_FUNC["constant()"]
        ADD_FUNC["add()"]
        CONV_FUNC["convolution()"]
    end
    
    subgraph "Factory Infrastructure"
        NODE_FACTORY["NodeFactory"]
        DECORATORS["@nameable_op<br/>@unary_op<br/>@binary_op"]
        TYPE_UTILS["Type conversion<br/>utilities"]
    end
    
    subgraph "C++ Node Creation"
        NODE_CLASSES["Node subclasses<br/>(Parameter, Constant, etc.)"]
        CPP_FACTORY["C++ NodeFactory"]
    end
    
    PARAM_FUNC --> NODE_FACTORY
    CONST_FUNC --> NODE_FACTORY  
    ADD_FUNC --> NODE_FACTORY
    CONV_FUNC --> NODE_FACTORY
    
    NODE_FACTORY --> CPP_FACTORY
    DECORATORS --> TYPE_UTILS
    CPP_FACTORY --> NODE_CLASSES
    
    style NODE_FACTORY fill:#e1f5fe
    style CPP_FACTORY fill:#e8f5e8
```

The `_get_node_factory()` function returns a `NodeFactory` instance that can be configured for specific operation sets. Operations are created by calling the factory's `create()` method with the operation name and arguments.

### Key Factory Functions

| Function Category | Examples | Purpose |
|------------------|----------|---------|
| Graph Building | `parameter()`, `constant()`, `result()` | Create fundamental graph nodes |
| Arithmetic | `add()`, `multiply()`, `divide()` | Element-wise mathematical operations |
| Neural Network | `convolution()`, `matmul()`, `relu()` | Common deep learning operations |
| Shape Operations | `reshape()`, `transpose()`, `squeeze()` | Tensor shape manipulation |
| Control Flow | `select()`, `gather()` | Conditional and indexing operations |

Sources: [python/src/ngraph/ops.py:47-53](), [python/src/ngraph/ops.py:55-75](), [python/src/ngraph/ops.py:1-44]()

## Creating Computational Graphs

Python applications create computational graphs by calling operation factory functions that return `Node` objects. These nodes are connected to form a directed acyclic graph representing the computation.

### Basic Graph Construction

```python
# Create input parameters
input_shape = [1, 3, 224, 224]
data = ng.parameter(input_shape, dtype=np.float32, name="input")

# Create constants  
weights = ng.constant(weight_values, dtype=np.float32)

# Create operations
conv = ng.convolution(data, weights, strides=[1, 1], pads_begin=[1, 1], pads_end=[1, 1])
relu = ng.relu(conv)
result = ng.result(relu)

# Create function
function = ng.Function([result], [data], "my_model")
```

The graph construction process involves:

1. **Parameters**: Input placeholders created with `parameter()`
2. **Constants**: Fixed values created with `constant()` 
3. **Operations**: Computational nodes created by factory functions
4. **Results**: Output nodes created with `result()`
5. **Functions**: Complete graphs created with `Function()`

### Type System Integration

The Python API integrates with nGraph's type system through utility functions that convert between Python/NumPy types and nGraph element types:

```mermaid
graph TB
    subgraph "Python Types"
        NP_TYPES["NumPy dtypes<br/>np.float32, np.int64, etc."]
        PY_ARRAYS["Python arrays<br/>lists, tuples"]
        SCALARS["Python scalars<br/>int, float, bool"]
    end
    
    subgraph "Type Conversion"
        GET_DTYPE["get_dtype()"]
        GET_ELEMENT_TYPE["get_element_type()"]
        AS_NODE["as_node()"]
        MAKE_CONSTANT["make_constant_node()"]
    end
    
    subgraph "nGraph Types"
        ELEMENT_TYPES["ElementType<br/>f32, i64, etc."]
        SHAPES["Shape, PartialShape"]
        NODES["Node objects"]
    end
    
    NP_TYPES --> GET_ELEMENT_TYPE
    PY_ARRAYS --> MAKE_CONSTANT
    SCALARS --> AS_NODE
    
    GET_ELEMENT_TYPE --> ELEMENT_TYPES
    MAKE_CONSTANT --> NODES
    AS_NODE --> NODES
    
    style GET_ELEMENT_TYPE fill:#e1f5fe
    style MAKE_CONSTANT fill:#f3e5f5
```

Sources: [python/src/ngraph/ops.py:55-74](), [python/src/ngraph/ops.py:32-44]()

## Execution Model

Once a computational graph is created as a `Function`, it can be executed using nGraph's runtime system. The Python API provides access to backends and execution through the runtime interface.

### Runtime Workflow

```mermaid
sequenceDiagram
    participant PY as "Python Code"
    participant RT as "Runtime"
    participant BE as "Backend"
    participant EXEC as "Executable"
    
    PY->>RT: runtime.runtime()
    RT->>BE: get_backend()
    PY->>RT: computation(function, params)
    RT->>BE: compile(function)
    BE->>EXEC: create executable
    RT-->>PY: computation object
    
    PY->>EXEC: computation(input_values)
    EXEC->>EXEC: execute graph
    EXEC-->>PY: output tensors
```

### Execution Steps

1. **Runtime Creation**: Get a runtime instance for the desired backend
2. **Compilation**: Create a computation object from the function
3. **Execution**: Call the computation with input data
4. **Results**: Receive output tensors as NumPy arrays

Example execution code:
```python
runtime = ng.runtime()
computation = runtime.computation(function, param1, param2)
result = computation(input_data1, input_data2)
```

Sources: [python/test/ngraph/test_ops_fused.py:24-34](), [python/test/ngraph/test_create_op.py:213-226]()

## Operation Decorators and Utilities

The Python API uses decorators to provide consistent functionality across operation factory functions:

### Decorator System

| Decorator | Purpose | Applied To |
|-----------|---------|------------|
| `@nameable_op` | Adds optional name parameter | Most operations |
| `@unary_op` | Handles single-input operations | `abs()`, `exp()`, `relu()`, etc. |
| `@binary_op` | Handles two-input operations | `add()`, `multiply()`, `greater()`, etc. |

### Input Validation and Conversion

The API includes comprehensive input validation through utility functions:

- **Type checking**: Ensures inputs have correct types
- **Shape validation**: Validates tensor shapes and dimensions  
- **Value constraints**: Enforces valid parameter ranges
- **Automatic conversion**: Converts Python values to nGraph types

```mermaid
graph LR
    subgraph "Input Processing"
        VALIDATION["Input Validation<br/>assert_list_of_ints()"]
        CONVERSION["Type Conversion<br/>as_node(), as_nodes()"]
        DECORATION["Decorators<br/>@nameable_op, etc."]
    end
    
    subgraph "Factory Function"
        FUNC_BODY["Operation Logic"]
        NODE_CREATION["NodeFactory.create()"]
    end
    
    subgraph "Output"
        NODE_OBJ["Node Object"]
    end
    
    VALIDATION --> FUNC_BODY
    CONVERSION --> FUNC_BODY
    DECORATION --> FUNC_BODY
    FUNC_BODY --> NODE_CREATION
    NODE_CREATION --> NODE_OBJ
    
    style VALIDATION fill:#e1f5fe
    style NODE_CREATION fill:#e8f5e8
```

Sources: [python/src/ngraph/ops.py:24-44](), [python/src/ngraph/utils/input_validation.py:28-36]()

## Integration with Core Library

The Python API is tightly integrated with the core C++ nGraph library through several key mechanisms:

### C++ Extension Module Structure

The `_pyngraph` extension module exposes C++ classes and functions through carefully structured pybind11 bindings:

| Module | Purpose | Key Bindings |
|--------|---------|--------------|
| `pyngraph.cpp` | Main module definition | Core initialization |
| `function.cpp` | Function class bindings | `Function` creation and manipulation |
| `node.cpp` | Node class bindings | Base `Node` functionality |
| `ops/` | Operation-specific bindings | Individual operation classes |
| `runtime/` | Execution bindings | Backend and runtime interfaces |

### Build System Integration

The Python extension build process integrates with the main nGraph build system:

- **Library Dependencies**: Links against `libngraph` and optional components
- **Header Access**: Includes nGraph C++ headers
- **Platform Support**: Handles platform-specific compilation flags
- **Debug Configuration**: Supports debug builds with additional validation

Sources: [python/setup.py:181-218](), [python/setup.py:232-242](), [python/setup.py:316-383]()

---

# Page: Graph Serialization

# Graph Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/assertion.cpp](src/ngraph/assertion.cpp)
- [src/ngraph/assertion.hpp](src/ngraph/assertion.hpp)
- [src/ngraph/factory.cpp](src/ngraph/factory.cpp)
- [src/ngraph/factory.hpp](src/ngraph/factory.hpp)
- [src/ngraph/pass/serialize.cpp](src/ngraph/pass/serialize.cpp)
- [src/ngraph/runtime/cpu/cpu_emitter.hpp](src/ngraph/runtime/cpu/cpu_emitter.hpp)
- [src/ngraph/runtime/cpu/cpu_tracing.cpp](src/ngraph/runtime/cpu/cpu_tracing.cpp)
- [src/ngraph/runtime/cpu/cpu_tracing.hpp](src/ngraph/runtime/cpu/cpu_tracing.hpp)
- [src/ngraph/serializer.hpp](src/ngraph/serializer.hpp)
- [src/ngraph/serializer_stub.cpp](src/ngraph/serializer_stub.cpp)
- [test/opset1.cpp](test/opset1.cpp)
- [test/serialize.cpp](test/serialize.cpp)

</details>



The Graph Serialization system provides facilities for saving and loading nGraph computational graphs to and from persistent storage. This enables model persistence, distribution, and debugging workflows by converting `ngraph::Function` objects into JSON format and reconstructing them with full fidelity.

For information about importing external model formats like ONNX, see [ONNX Model Import](#3.1). For details about the Python API for graph construction, see [Python API](#3.2).

## Purpose and Scope

The serialization system handles the complete conversion of computational graphs between their runtime representation (`ngraph::Function`) and a JSON-based storage format. This includes:

- Preserving all operation attributes, tensor shapes, and data types
- Maintaining graph topology and node relationships  
- Handling special numeric values (infinity, NaN, large integers)
- Supporting complex nested operations like `TensorIterator`
- Enabling round-trip serialization that preserves execution semantics

## Core Serialization API

The primary interface is defined in `ngraph::serializer` with three main entry points for serialization and two for deserialization:

```mermaid
graph TD
    F["ngraph::Function"] --> S1["serialize(func, indent)"]
    F --> S2["serialize(path, func, indent)"] 
    F --> S3["serialize(ostream, func, indent)"]
    
    S1 --> JSON1["JSON String"]
    S2 --> FILE["JSON File"]
    S3 --> STREAM["JSON Stream"]
    
    JSON2["JSON String"] --> D1["deserialize(string)"]
    ISTREAM["Input Stream"] --> D2["deserialize(istream)"]
    
    D1 --> F2["ngraph::Function"]
    D2 --> F2
    
    FILE --> D3["file → istream"] --> D2
```

**Serialization API Usage**

The serialization functions convert a `Function` to JSON format:

- `serialize(func, indent)` - Returns JSON string with optional formatting
- `serialize(path, func, indent)` - Writes JSON directly to file  
- `serialize(ostream, func, indent)` - Writes JSON to output stream

The `indent` parameter controls JSON formatting: 0 produces compact output, non-zero values add indentation for readability.

**Deserialization API Usage**

The deserialization functions reconstruct `Function` objects from JSON:

- `deserialize(string)` - Reconstructs from JSON string
- `deserialize(istream)` - Reconstructs from input stream

Sources: [src/ngraph/serializer.hpp:26-63](), [test/serialize.cpp:62-99]()

## Factory-Based Deserialization System

Deserialization relies on the `FactoryRegistry` system to recreate operation objects from their serialized type information:

```mermaid
graph TB
    JSON["JSON Operation Data"] --> DESER["Deserializer"]
    
    DESER --> FACTORY["FactoryRegistry<Node>"]
    DESER --> TYPEINFO["NodeTypeInfo"]
    
    FACTORY --> CREATE["create(type_info)"]
    TYPEINFO --> CREATE
    
    CREATE --> NODE["Node Instance"]
    
    subgraph "Registry Population"
        INIT["Static Initialization"] --> REG["register_factory<T>()"]
        REG --> MAP["Factory Map"]
        MAP --> CREATE
    end
    
    subgraph "Operation Types"
        OP1["op::v0::Add"]
        OP2["op::v1::Convolution"] 
        OP3["op::v0::Constant"]
        OPN["..."]
    end
    
    INIT --> OP1
    INIT --> OP2  
    INIT --> OP3
    INIT --> OPN
```

The factory system automatically registers all available operations during static initialization using the operation version table:

- `FactoryRegistry<Node>::get()` provides the singleton registry
- Each operation type is registered via `register_factory<T>()`
- During deserialization, `create(type_info)` instantiates the correct operation type

Sources: [src/ngraph/factory.hpp:29-105](), [src/ngraph/factory.cpp:25-46]()

## JSON Serialization Format

The serialization system converts graphs into a structured JSON representation that captures all necessary information for reconstruction:

```mermaid
graph TD
    FUNC["ngraph::Function"] --> FJSON["Function JSON"]
    
    FJSON --> NODES["nodes[]"]
    FJSON --> PARAMS["parameters[]"] 
    FJSON --> RESULTS["results[]"]
    FJSON --> META["metadata"]
    
    NODES --> NODE1["Node Object"]
    NODE1 --> OPTYPE["op_type"]
    NODE1 --> ATTRS["attributes"]
    NODE1 --> INPUTS["inputs[]"]
    NODE1 --> OUTPUTS["outputs[]"]
    
    ATTRS --> SHAPE["shape"]
    ATTRS --> DTYPE["element_type"]
    ATTRS --> DATA["data (for Constants)"]
    
    subgraph "Special Handling"
        CONST["Constant Nodes"] --> CDATA["Embedded Tensor Data"]
        TITER["TensorIterator"] --> BODY["Nested Body Function"]
        VALUES["Special Values"] --> INF["∞, -∞, NaN"]
    end
```

**Key JSON Structure Elements:**

- **nodes[]**: Array of all operations with type information and attributes
- **parameters[]**: References to input parameter nodes
- **results[]**: References to output result nodes  
- **Constant data**: Tensor values embedded directly in JSON with special encoding for infinity/NaN
- **Nested functions**: Complex operations like `TensorIterator` include serialized body functions

Sources: [test/serialize.cpp:169-193](), [test/serialize.cpp:259-321]()

## Advanced Features and Examples

**Handling Special Numeric Values**

The serialization system properly handles IEEE floating-point special values:

```mermaid
graph LR
    CONST["Constant Tensor"] --> CHECK["Value Check"]
    CHECK --> NORMAL["Normal Numbers"] --> JSON1["Direct JSON"]
    CHECK --> INF["Infinity"] --> JSON2["'Infinity'"]  
    CHECK --> NINF["-Infinity"] --> JSON3["'-Infinity'"]
    CHECK --> NAN["NaN"] --> JSON4["'NaN'"]
    
    JSON1 --> DESER["Deserializer"]
    JSON2 --> DESER
    JSON3 --> DESER  
    JSON4 --> DESER
    
    DESER --> REST["Restored Values"]
```

**Complex Operation Serialization**

Operations with nested structures like `TensorIterator` require recursive serialization:

```mermaid
graph TD
    TITER["TensorIterator"] --> BODY["Body Function"]
    TITER --> INPUTS["Input Descriptions"]  
    TITER --> OUTPUTS["Output Descriptions"]
    
    BODY --> SERIALIZE["serialize(body_func)"]
    INPUTS --> SLICE["SliceInputDescription"]
    INPUTS --> MERGE["MergedInputDescription"] 
    INPUTS --> INV["InvariantInputDescription"]
    
    OUTPUTS --> CONCAT["ConcatOutputDescription"]
    OUTPUTS --> BODYOUT["BodyOutputDescription"]
    
    SERIALIZE --> NESTED["Nested JSON"]
    SLICE --> ATTRS1["Slice Attributes"]
    MERGE --> ATTRS2["Merge Attributes"]
```

Sources: [test/serialize.cpp:429-522](), [test/serialize.cpp:579-717]()

## Integration with Optimization Pipeline

Serialization integrates with the pass system through `pass::Serialization`:

```mermaid
graph LR
    FUNC["Function"] --> PASSMGR["Pass Manager"]
    PASSMGR --> OPT["Optimization Passes"]
    OPT --> SERIAL["Serialization Pass"]
    SERIAL --> SERIALIZE["serialize(name, func)"]
    SERIALIZE --> FILE["Output File"]
```

The serialization pass can be added to any optimization pipeline to capture the graph state at specific points during compilation.

Sources: [src/ngraph/pass/serialize.cpp:30-43]()

## Build Configuration

The serialization system can be disabled at build time using the `NGRAPH_JSON_DISABLE` flag. When disabled, stub functions throw runtime errors:

- All `serialize()` functions throw "serializer disabled in build"
- All `deserialize()` functions throw the same error
- This allows conditional compilation for deployment scenarios where serialization is not needed

Sources: [src/ngraph/serializer_stub.cpp:19-44]()

---

# Page: Optimization System

# Optimization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/pass/algebraic_simplification.cpp](src/ngraph/pass/algebraic_simplification.cpp)
- [src/ngraph/pass/concat_fusion.cpp](src/ngraph/pass/concat_fusion.cpp)
- [src/ngraph/pass/cse.cpp](src/ngraph/pass/cse.cpp)
- [src/ngraph/pass/like_replacement.cpp](src/ngraph/pass/like_replacement.cpp)
- [src/ngraph/pass/nop_elimination.cpp](src/ngraph/pass/nop_elimination.cpp)
- [src/ngraph/pass/nop_elimination.hpp](src/ngraph/pass/nop_elimination.hpp)
- [src/ngraph/pass/reshape_sinking.cpp](src/ngraph/pass/reshape_sinking.cpp)
- [src/ngraph/pass/reshape_sinking.hpp](src/ngraph/pass/reshape_sinking.hpp)
- [src/ngraph/runtime/cpu/op/batch_norm_relu.cpp](src/ngraph/runtime/cpu/op/batch_norm_relu.cpp)
- [src/ngraph/runtime/cpu/pass/cpu_collapse_dims.cpp](src/ngraph/runtime/cpu/pass/cpu_collapse_dims.cpp)
- [src/ngraph/runtime/cpu/pass/cpu_horizontal_fusion.cpp](src/ngraph/runtime/cpu/pass/cpu_horizontal_fusion.cpp)
- [test/algebraic_simplification.cpp](test/algebraic_simplification.cpp)
- [test/backend/slice.in.cpp](test/backend/slice.in.cpp)
- [test/concat_fusion.cpp](test/concat_fusion.cpp)
- [test/control_dependencies.cpp](test/control_dependencies.cpp)
- [test/copy.cpp](test/copy.cpp)
- [test/cse.cpp](test/cse.cpp)
- [test/nop_elimination.cpp](test/nop_elimination.cpp)
- [test/reshape_elimination.cpp](test/reshape_elimination.cpp)
- [test/reshape_sinking.cpp](test/reshape_sinking.cpp)
- [test/zero_dim_tensor_elimination.cpp](test/zero_dim_tensor_elimination.cpp)

</details>



The nGraph Optimization System provides a comprehensive framework for analyzing and transforming computational graphs to improve performance and reduce computation overhead. This system operates on the intermediate representation after graph construction but before backend compilation, applying various optimization passes to eliminate redundant operations, simplify mathematical expressions, and restructure the graph for better execution efficiency.

For information about pattern matching infrastructure and pass management details, see [Pass Infrastructure and Pattern Matching](#4.1). For specific details about constant folding optimization, see [Constant Folding](#4.2). For implementation details of algebraic simplification and other core passes, see [Algebraic Simplification and Other Passes](#4.3).

## Architecture Overview

The optimization system is built around a pass-based architecture where each optimization technique is implemented as a separate pass that can be applied to computational graphs. The system provides both function-level passes that operate on entire graphs and pattern-based passes that identify and transform specific subgraph patterns.

```mermaid
graph TB
    subgraph "Input"
        FUNC["ngraph::Function<br/>Computational Graph"]
    end
    
    subgraph "Pass Manager"
        PM["pass::Manager"]
        VALIDATE["pass::Validate"]
    end
    
    subgraph "Core Optimization Passes"
        ALG_SIMP["pass::AlgebraicSimplification"]
        CSE["pass::CommonSubexpressionElimination"] 
        NOP_ELIM["pass::NopElimination"]
        RESHAPE_SINK["pass::ReshapeSinking"]
        CONST_FOLD["pass::ConstantFolding"]
    end
    
    subgraph "Pattern Infrastructure"
        PATTERN_MATCH["pattern::Matcher"]
        GRAPH_REWRITE["pass::GraphRewrite"]
        PATTERN_OPS["pattern::op::Label<br/>pattern::op::Skip"]
    end
    
    subgraph "Output"
        OPT_FUNC["Optimized Function"]
    end
    
    FUNC --> PM
    PM --> VALIDATE
    PM --> ALG_SIMP
    PM --> CSE
    PM --> NOP_ELIM  
    PM --> RESHAPE_SINK
    PM --> CONST_FOLD
    
    ALG_SIMP --> PATTERN_MATCH
    CSE --> PATTERN_MATCH
    GRAPH_REWRITE --> PATTERN_MATCH
    PATTERN_MATCH --> PATTERN_OPS
    
    PM --> OPT_FUNC
```

Sources: [src/ngraph/pass/algebraic_simplification.cpp:827-844](), [src/ngraph/pass/cse.cpp:299-324](), [src/ngraph/pass/nop_elimination.cpp:428-444](), [src/ngraph/pass/reshape_sinking.cpp]()

## Pass Execution Pipeline

The optimization system executes passes through the `pass::Manager` which coordinates the application of multiple optimization passes in sequence. Each pass implements the `FunctionPass` interface and operates on an `ngraph::Function` object representing the computational graph.

```mermaid
graph LR
    subgraph "Pass Execution Flow"
        START["Function Input"] 
        MANAGER["pass::Manager::run_passes"]
        
        subgraph "Pass Sequence"
            P1["Pass 1<br/>run_on_function"]
            P2["Pass 2<br/>run_on_function"] 
            P3["Pass N<br/>run_on_function"]
        end
        
        MODIFIED{"Graph Modified?"}
        RESULT["Optimized Function"]
    end
    
    START --> MANAGER
    MANAGER --> P1
    P1 --> P2
    P2 --> P3
    P3 --> MODIFIED
    MODIFIED -->|Yes| RESULT
    MODIFIED -->|No| RESULT
```

Each pass returns a boolean indicating whether the graph was modified, allowing the pass manager to track optimization progress and potentially re-run passes that may benefit from previous transformations.

Sources: [src/ngraph/pass/algebraic_simplification.cpp:827](), [src/ngraph/pass/cse.cpp:299](), [src/ngraph/pass/nop_elimination.cpp:428]()

## Core Optimization Passes

### Algebraic Simplification

The `AlgebraicSimplification` pass applies mathematical identities and simplifications to reduce computation complexity. It maintains a registry of operation types mapped to specific simplification functions.

```mermaid
graph TB
    subgraph "AlgebraicSimplification"
        MAIN["AlgebraicSimplification::run_on_function"]
        OPS_MAP["ops_to_simplifiers<br/>unordered_map"]
        
        subgraph "Simplification Functions"
            SIMP_ADD["simplify_add<br/>a + 0 → a"]
            SIMP_MUL["simplify_multiply<br/>a * 1 → a<br/>a * 0 → 0"]
            SIMP_GATHER["simplify_gather<br/>gather whole tensor → identity"]
            SIMP_CONCAT["simplify_concat<br/>slice+concat → identity"]
        end
        
        NODE_ITER["For each node in graph"]
        TYPE_CHECK["Check node type_info"]
        APPLY["Apply simplification"]
    end
    
    MAIN --> NODE_ITER
    NODE_ITER --> TYPE_CHECK
    TYPE_CHECK --> OPS_MAP
    OPS_MAP --> SIMP_ADD
    OPS_MAP --> SIMP_MUL  
    OPS_MAP --> SIMP_GATHER
    OPS_MAP --> SIMP_CONCAT
    SIMP_ADD --> APPLY
    SIMP_MUL --> APPLY
    SIMP_GATHER --> APPLY
    SIMP_CONCAT --> APPLY
```

Sources: [src/ngraph/pass/algebraic_simplification.cpp:807-825](), [src/ngraph/pass/algebraic_simplification.cpp:827-844](), [src/ngraph/pass/algebraic_simplification.cpp:424-485]()

### Common Subexpression Elimination

The `CommonSubexpressionElimination` pass identifies and merges duplicate computations in the graph. It uses a hash-based approach with `NodeKey` objects to efficiently compare nodes for structural equivalence.

```mermaid
graph TB
    subgraph "CSE Implementation"
        CSE_MAIN["CommonSubexpressionElimination::run_on_function"]
        EXPR_MAP["expressions<br/>unordered_map<NodeKey, Node>"]
        
        subgraph "Node Comparison"
            NODE_KEY["NodeKey<br/>type_index + inputs"]
            CSE_HANDLERS["ops_to_cse_handlers<br/>comparison functions"]
            
            subgraph "Handler Functions"
                CSE_UNARY["cse_unarywise<br/>compare input"]
                CSE_BINARY["cse_binarywise<br/>compare inputs + commutativity"]
                CSE_CONST["cse_constant<br/>compare values"]
                CSE_RESHAPE["cse_reshape<br/>compare order + shape"]
            end
        end
        
        HASH["hash<NodeKey><br/>type + argument IDs"]
        REPLACE["replace_node"]
    end
    
    CSE_MAIN --> EXPR_MAP
    CSE_MAIN --> NODE_KEY
    NODE_KEY --> CSE_HANDLERS
    NODE_KEY --> HASH
    
    CSE_HANDLERS --> CSE_UNARY
    CSE_HANDLERS --> CSE_BINARY
    CSE_HANDLERS --> CSE_CONST
    CSE_HANDLERS --> CSE_RESHAPE
    
    EXPR_MAP --> REPLACE
```

Sources: [src/ngraph/pass/cse.cpp:299-324](), [src/ngraph/pass/cse.cpp:214-255](), [src/ngraph/pass/cse.cpp:171-209](), [src/ngraph/pass/cse.cpp:67-166]()

### NOP Elimination

The `NopElimination` pass removes operations that have no computational effect, such as identity reshapes, empty reductions, and redundant type conversions.

```mermaid
graph TB
    subgraph "NOP Elimination"
        NOP_MAIN["NopElimination::run_on_function"]
        DISPATCHER["dispatcher<br/>NodeTypeInfo → function"]
        
        subgraph "Elimination Functions"
            ELIM_NOP["eliminate_nop<br/>input_shape == output_shape"]
            ELIM_SUM["eliminate_sum<br/>empty reduction_axes"]
            ELIM_CONVERT["eliminate_convert<br/>same element type"]
            ELIM_RESHAPE["eliminate_reshape_v1<br/>identity reshape"]
            ELIM_SQUEEZE["eliminate_squeeze/unsqueeze<br/>redundant dimension ops"]
        end
        
        REPLACE_OUT["replace_output_update_name"]
    end
    
    NOP_MAIN --> DISPATCHER
    DISPATCHER --> ELIM_NOP
    DISPATCHER --> ELIM_SUM
    DISPATCHER --> ELIM_CONVERT
    DISPATCHER --> ELIM_RESHAPE
    DISPATCHER --> ELIM_SQUEEZE
    
    ELIM_NOP --> REPLACE_OUT
    ELIM_SUM --> REPLACE_OUT
    ELIM_CONVERT --> REPLACE_OUT
    ELIM_RESHAPE --> REPLACE_OUT
    ELIM_SQUEEZE --> REPLACE_OUT
```

Sources: [src/ngraph/pass/nop_elimination.cpp:428-444](), [src/ngraph/pass/nop_elimination.cpp:415-426](), [src/ngraph/pass/nop_elimination.cpp:47-93]()

## Optimization Pass Categories

The optimization system organizes passes into several categories based on their transformation approach:

| Category | Purpose | Example Passes |
|----------|---------|----------------|
| **Algebraic** | Apply mathematical identities | `AlgebraicSimplification` |
| **Structural** | Remove redundant operations | `NopElimination`, `ReshapeSinking` |
| **Data Flow** | Eliminate duplicate computations | `CommonSubexpressionElimination` |
| **Constant** | Pre-compute constant expressions | `ConstantFolding` |
| **Fusion** | Combine operations for efficiency | `ConcatFusion` |

### Reshape Optimization

The `ReshapeSinking` pass attempts to move reshape operations toward graph inputs to reduce the number of transformations and enable better optimization opportunities downstream.

```mermaid
graph TB
    subgraph "Reshape Sinking"
        SINK_MAIN["ReshapeSinking::run_on_function"]
        RESHAPE_MAP["ReshapeMap<br/>Node → Reshape mapping"]
        
        subgraph "Sinking Operations"
            SINK_UNARY["sink_unary<br/>propagate through elementwise"]
            SINK_BINARY["sink_binary<br/>handle different orders"]
            SINK_SLICE["sink_slice<br/>transform coordinates"]
            MATERIALIZE["materialize_shapes<br/>insert actual reshapes"]
        end
        
        SWIM["swim<br/>push reshapes toward parameters"]
    end
    
    SINK_MAIN --> RESHAPE_MAP
    RESHAPE_MAP --> SINK_UNARY
    RESHAPE_MAP --> SINK_BINARY
    RESHAPE_MAP --> SINK_SLICE
    RESHAPE_MAP --> MATERIALIZE
    
    SINK_BINARY --> SWIM
```

Sources: [src/ngraph/pass/reshape_sinking.cpp:316-631](), [src/ngraph/pass/reshape_sinking.cpp:150-257](), [src/ngraph/pass/reshape_sinking.cpp:284-314]()

## Integration with Graph Representation

The optimization system operates directly on the nGraph IR, leveraging the type system and shape inference to ensure correctness of transformations. Each pass validates that optimizations preserve the semantic meaning of the computation while potentially changing the graph structure.

Sources: [src/ngraph/pass/algebraic_simplification.cpp](), [src/ngraph/pass/cse.cpp](), [src/ngraph/pass/nop_elimination.cpp](), [src/ngraph/pass/reshape_sinking.cpp]()

---

# Page: Pass Infrastructure and Pattern Matching

# Pass Infrastructure and Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/pass/algebraic_simplification.cpp](src/ngraph/pass/algebraic_simplification.cpp)
- [src/ngraph/pass/concat_fusion.cpp](src/ngraph/pass/concat_fusion.cpp)
- [src/ngraph/pass/cse.cpp](src/ngraph/pass/cse.cpp)
- [src/ngraph/pass/like_replacement.cpp](src/ngraph/pass/like_replacement.cpp)
- [src/ngraph/pass/nop_elimination.cpp](src/ngraph/pass/nop_elimination.cpp)
- [src/ngraph/pass/nop_elimination.hpp](src/ngraph/pass/nop_elimination.hpp)
- [src/ngraph/pass/reshape_elimination.cpp](src/ngraph/pass/reshape_elimination.cpp)
- [src/ngraph/pass/reshape_sinking.cpp](src/ngraph/pass/reshape_sinking.cpp)
- [src/ngraph/pass/reshape_sinking.hpp](src/ngraph/pass/reshape_sinking.hpp)
- [src/ngraph/pattern/matcher.cpp](src/ngraph/pattern/matcher.cpp)
- [src/ngraph/pattern/matcher.hpp](src/ngraph/pattern/matcher.hpp)
- [src/ngraph/pattern/op/any.hpp](src/ngraph/pattern/op/any.hpp)
- [src/ngraph/pattern/op/any_of.hpp](src/ngraph/pattern/op/any_of.hpp)
- [src/ngraph/pattern/op/branch.hpp](src/ngraph/pattern/op/branch.hpp)
- [src/ngraph/pattern/op/capture.hpp](src/ngraph/pattern/op/capture.hpp)
- [src/ngraph/pattern/op/label.hpp](src/ngraph/pattern/op/label.hpp)
- [src/ngraph/pattern/op/or.hpp](src/ngraph/pattern/op/or.hpp)
- [src/ngraph/pattern/op/pattern.hpp](src/ngraph/pattern/op/pattern.hpp)
- [src/ngraph/pattern/op/skip.hpp](src/ngraph/pattern/op/skip.hpp)
- [src/ngraph/pattern/op/true.hpp](src/ngraph/pattern/op/true.hpp)
- [src/ngraph/runtime/cpu/op/batch_norm_relu.cpp](src/ngraph/runtime/cpu/op/batch_norm_relu.cpp)
- [src/ngraph/runtime/cpu/pass/cpu_collapse_dims.cpp](src/ngraph/runtime/cpu/pass/cpu_collapse_dims.cpp)
- [src/ngraph/runtime/cpu/pass/cpu_horizontal_fusion.cpp](src/ngraph/runtime/cpu/pass/cpu_horizontal_fusion.cpp)
- [test/algebraic_simplification.cpp](test/algebraic_simplification.cpp)
- [test/backend/slice.in.cpp](test/backend/slice.in.cpp)
- [test/concat_fusion.cpp](test/concat_fusion.cpp)
- [test/control_dependencies.cpp](test/control_dependencies.cpp)
- [test/copy.cpp](test/copy.cpp)
- [test/cse.cpp](test/cse.cpp)
- [test/nop_elimination.cpp](test/nop_elimination.cpp)
- [test/pattern.cpp](test/pattern.cpp)
- [test/reshape_elimination.cpp](test/reshape_elimination.cpp)
- [test/reshape_sinking.cpp](test/reshape_sinking.cpp)
- [test/zero_dim_tensor_elimination.cpp](test/zero_dim_tensor_elimination.cpp)

</details>



This document covers nGraph's pass infrastructure and pattern matching system, which provides the foundation for graph transformations and optimizations. The pattern matching engine enables detection of specific subgraph structures, while the pass infrastructure orchestrates graph rewriting operations.

For information about specific optimization passes like constant folding, see [Constant Folding](#4.2). For algebraic simplification and other core passes, see [Algebraic Simplification and Other Passes](#4.3).

## Overview

The nGraph pattern matching system provides a declarative way to identify and transform computational graph patterns. It consists of pattern operators that describe graph structures to match, a matching engine that finds these patterns in graphs, and a pass infrastructure that uses pattern matching to implement optimizations.

The system enables writing complex graph transformations as simple pattern-callback pairs, where patterns describe the target structure and callbacks define the replacement logic.

## Core Pattern Matching Architecture

The pattern matching system is built around several key components that work together to identify and transform graph patterns.

### Pattern Matching Components

```mermaid
graph TB
    Matcher["Matcher<br/>Core matching engine"]
    MatcherState["MatcherState<br/>Match transaction state"]
    RecurrentMatcher["RecurrentMatcher<br/>Recurring pattern matching"]
    
    PatternNode["Pattern Node<br/>Target pattern definition"]
    GraphNode["Graph Node<br/>Input graph to match"]
    
    PatternMap["PatternValueMap<br/>Label to node bindings"]
    MatchedValues["OutputVector<br/>Matched node sequence"]
    
    Matcher --> MatcherState
    Matcher --> PatternMap
    Matcher --> MatchedValues
    RecurrentMatcher --> Matcher
    
    PatternNode --> Matcher
    GraphNode --> Matcher
    
    MatcherState --> PatternMap
```

The `Matcher` class serves as the core pattern matching engine, implementing the algorithm that traverses pattern and graph nodes to find matches. It maintains state through `MatcherState` objects and produces bindings between pattern labels and matched graph nodes.

Sources: [src/ngraph/pattern/matcher.hpp:77-182](), [src/ngraph/pattern/matcher.cpp:37-404]()

### Pattern and Graph Node Relationship

```mermaid
graph LR
    subgraph "Pattern Space"
        PLabel["pattern::op::Label"]
        PAny["pattern::op::Any"]
        PSkip["pattern::op::Skip"]
        PTrueNode["pattern::op::True"]
    end
    
    subgraph "Graph Space"
        GAdd["op::v1::Add"]
        GParam["op::v0::Parameter"]
        GConst["op::v0::Constant"]
        GRelu["op::v0::Relu"]
    end
    
    subgraph "Matching Process"
        MatchValue["match_value()"]
        MatchArgs["match_arguments()"]
        MatchPerm["match_permutation()"]
    end
    
    PLabel --> MatchValue
    PAny --> MatchValue
    PSkip --> MatchValue
    
    MatchValue --> GAdd
    MatchValue --> GParam
    MatchValue --> GConst
    
    MatchValue --> MatchArgs
    MatchArgs --> MatchPerm
```

Pattern nodes define abstract structures while graph nodes represent concrete operations. The matching process uses virtual dispatch through the `match_value` method to implement pattern-specific matching logic.

Sources: [src/ngraph/pattern/matcher.cpp:161-236](), [src/ngraph/pattern/op/pattern.hpp:31-74]()

## Pattern Operators

Pattern operators provide building blocks for describing graph structures to match. Each operator implements specific matching semantics.

### Core Pattern Operators

| Pattern Operator | Purpose | Usage |
|------------------|---------|-------|
| `Label` | Captures and binds graph nodes | Variable binding, subpattern matching |
| `Any` | Matches nodes with predicate | Type filtering, condition-based matching |
| `Skip` | Matches through intermediate nodes | Bypassing non-essential operations |
| `AnyOf` | Matches any of several patterns | Alternative pattern matching |

### Label Pattern Operator

The `Label` operator is the most fundamental pattern component, providing both node binding and subpattern matching capabilities.

```mermaid
graph TB
    LabelConstruct["Label Construction"]
    LabelMatch["Label Matching"]
    PatternBind["Pattern Binding"]
    
    subgraph "Label Types"
        SimpleLabel["Simple Label<br/>Captures any node"]
        TypedLabel["Typed Label<br/>element::Type + Shape"]
        PredicateLabel["Predicate Label<br/>Custom validation"]
        SubpatternLabel["Subpattern Label<br/>Nested pattern matching"]
    end
    
    LabelConstruct --> SimpleLabel
    LabelConstruct --> TypedLabel
    LabelConstruct --> PredicateLabel
    LabelConstruct --> SubpatternLabel
    
    SimpleLabel --> LabelMatch
    TypedLabel --> LabelMatch
    PredicateLabel --> LabelMatch
    SubpatternLabel --> LabelMatch
    
    LabelMatch --> PatternBind
```

Labels can capture graph nodes for later use in callbacks, validate node properties, and enforce subpattern matching constraints.

Sources: [src/ngraph/pattern/op/label.hpp:42-104](), [test/pattern.cpp:308-426]()

### Skip and Any Pattern Operators

The `Skip` operator enables pattern matching through intermediate nodes, while `Any` provides conditional matching with predicates.

```mermaid
graph LR
    subgraph "Skip Pattern"
        SkipInput["Input Pattern"]
        SkipPredicate["Optional Predicate"]
        SkipOutput["Matched Node"]
        
        SkipInput --> SkipOutput
        SkipPredicate --> SkipOutput
    end
    
    subgraph "Any Pattern"
        AnyPredicate["Predicate Function"]
        AnyArgs["Argument Patterns"]
        AnyMatch["Conditional Match"]
        
        AnyPredicate --> AnyMatch
        AnyArgs --> AnyMatch
    end
```

`Skip` allows patterns to match through operations like `Reshape` or `Broadcast` that don't affect the logical computation. `Any` enables type-based or property-based filtering of matched nodes.

Sources: [src/ngraph/pattern/op/skip.hpp:34-56](), [src/ngraph/pattern/op/any.hpp:35-66](), [test/pattern.cpp:298-336]()

## Pass Infrastructure Integration

The pass infrastructure builds on pattern matching to implement graph transformations. Passes combine pattern detection with replacement logic to optimize computational graphs.

### Pass and Pattern Integration

```mermaid
graph TB
    subgraph "Pass Infrastructure"
        GraphRewrite["pass::GraphRewrite"]
        PassManager["pass::Manager"]
        PassCallback["Callback Function"]
    end
    
    subgraph "Pattern System"
        PatternMatcher["pattern::Matcher"]
        PatternRoot["Pattern Root"]
        PatternMap["PatternValueMap"]
    end
    
    subgraph "Graph Transformation"
        OriginalGraph["Original Graph"]
        TransformedGraph["Transformed Graph"]
        NodeReplacement["Node Replacement"]
    end
    
    GraphRewrite --> PatternMatcher
    PatternMatcher --> PatternRoot
    PatternMatcher --> PatternMap
    
    PassCallback --> PatternMap
    PassCallback --> NodeReplacement
    
    OriginalGraph --> PatternMatcher
    NodeReplacement --> TransformedGraph
    
    PassManager --> GraphRewrite
```

Passes register pattern-callback pairs with the graph rewrite engine. When patterns match, callbacks execute to transform the graph using the matched node bindings.

Sources: [src/ngraph/pass/algebraic_simplification.cpp:827-844](), [test/pattern.cpp:85-187]()

## Algebraic Simplification Pass Example

The `AlgebraicSimplification` pass demonstrates sophisticated use of pattern matching for mathematical optimizations.

### Simplification Pattern Registration

```mermaid
graph TB
    subgraph "AlgebraicSimplification Pass"
        InitMap["initialize_ops_to_simplifiers()"]
        RunPass["run_on_function()"]
        
        AddSimplify["simplify_add()"]
        MulSimplify["simplify_multiply()"]
        GatherSimplify["simplify_gather()"]
        ConcatSimplify["simplify_concat()"]
    end
    
    subgraph "Pattern Matching"
        BinaryMatcher["create_binary_matcher()"]
        UniformConst["is_uniform_constant()"]
        InputConst["is_input_uniform_constant()"]
    end
    
    subgraph "Node Types"
        AddNode["op::v1::Add::type_info"]
        MulNode["op::v1::Multiply::type_info"]
        GatherNode["opset3::Gather::type_info"]
        ConcatNode["op::v0::Concat::type_info"]
    end
    
    InitMap --> AddNode
    InitMap --> MulNode
    InitMap --> GatherNode
    InitMap --> ConcatNode
    
    AddNode --> AddSimplify
    MulNode --> MulSimplify
    GatherNode --> GatherSimplify
    ConcatNode --> ConcatSimplify
    
    AddSimplify --> BinaryMatcher
    MulSimplify --> BinaryMatcher
    BinaryMatcher --> UniformConst
    BinaryMatcher --> InputConst
    
    RunPass --> InitMap
```

The pass maintains a dispatch table mapping node types to simplification handlers. Each handler implements pattern-specific optimization logic.

Sources: [src/ngraph/pass/algebraic_simplification.cpp:807-825](), [src/ngraph/pass/algebraic_simplification.cpp:49-59]()

### Binary Operation Simplification

The algebraic simplification demonstrates pattern matching for mathematical identities:

```mermaid
graph LR
    subgraph "Add Simplification"
        AddZeroPattern["a + 0 → a"]
        AddBroadcastPattern["a + broadcast(0) → a"]
    end
    
    subgraph "Multiply Simplification"
        MulZeroPattern["a * 0 → 0"]
        MulOnePattern["a * 1 → a"]
        MulBroadcastPattern["a * broadcast(1) → a"]
    end
    
    subgraph "Pattern Detection"
        UniformCheck["is_uniform_constant()"]
        InputCheck["is_input_uniform_constant()"]
        ShapeCheck["Shape matching"]
    end
    
    AddZeroPattern --> UniformCheck
    AddBroadcastPattern --> UniformCheck
    MulZeroPattern --> UniformCheck
    MulOnePattern --> UniformCheck
    MulBroadcastPattern --> UniformCheck
    
    UniformCheck --> InputCheck
    InputCheck --> ShapeCheck
```

These patterns detect mathematical identities and replace complex operations with simpler equivalents or direct value propagation.

Sources: [src/ngraph/pass/algebraic_simplification.cpp:424-486](), [src/ngraph/pass/algebraic_simplification.cpp:250-356]()

## Common Subexpression Elimination

The CSE pass showcases pattern matching for structural graph analysis, identifying and merging identical subcomputations.

### CSE Pattern Matching Strategy

```mermaid
graph TB
    subgraph "CSE Infrastructure"
        NodeKey["NodeKey<br/>Node identification"]
        CSEHandlers["ops_to_cse_handlers<br/>Type-specific comparison"]
        NodeHash["hash<NodeKey><br/>Efficient lookup"]
    end
    
    subgraph "Comparison Functions"
        CSEConstant["cse_constant()"]
        CSEUnary["cse_unarywise()"]
        CSEBinary["cse_binarywise()"]
        CSEReshape["cse_reshape()"]
        CSEBroadcast["cse_broadcast()"]
    end
    
    subgraph "Node Types"
        ConstType["op::v0::Constant::type_info"]
        AbsType["op::v0::Abs::type_info"]
        AddType["op::v1::Add::type_info"]
        ReshapeType["op::v0::Reshape::type_info"]
    end
    
    NodeKey --> CSEHandlers
    NodeKey --> NodeHash
    
    CSEHandlers --> CSEConstant
    CSEHandlers --> CSEUnary
    CSEHandlers --> CSEBinary
    CSEHandlers --> CSEReshape
    CSEHandlers --> CSEBroadcast
    
    ConstType --> CSEConstant
    AbsType --> CSEUnary
    AddType --> CSEBinary
    ReshapeType --> CSEReshape
```

CSE uses type-specific comparison functions to determine when two nodes compute identical results, enabling safe node merging.

Sources: [src/ngraph/pass/cse.cpp:171-212](), [src/ngraph/pass/cse.cpp:214-290]()

## NOP Elimination Pass

The NOP elimination pass demonstrates pattern matching for detecting and removing redundant operations.

### NOP Detection Patterns

```mermaid
graph TB
    subgraph "NOP Elimination Dispatcher"
        DispatcherMap["dispatcher<br/>NodeTypeInfo → handler"]
        EliminateNop["eliminate_nop()"]
        EliminateSum["eliminate_sum()"]
        EliminateConvert["eliminate_convert()"]
        EliminateReshape["eliminate_reshape_v1()"]
    end
    
    subgraph "Detected Patterns"
        IdentityPad["Pad with zero padding"]
        IdentitySlice["Slice with full range"]
        EmptySum["Sum with empty axis set"]
        SameTypeConvert["Convert to same type"]
        IdentityReshape["Reshape to same shape"]
    end
    
    subgraph "Node Types"
        PadType["op::v0::Pad::type_info"]
        SliceType["op::v0::Slice::type_info"]
        SumType["op::v0::Sum::type_info"]
        ConvertType["opset3::Convert::type_info"]
        ReshapeType["opset3::Reshape::type_info"]
    end
    
    DispatcherMap --> EliminateNop
    DispatcherMap --> EliminateSum
    DispatcherMap --> EliminateConvert
    DispatcherMap --> EliminateReshape
    
    PadType --> EliminateNop
    SliceType --> EliminateNop
    SumType --> EliminateSum
    ConvertType --> EliminateConvert
    ReshapeType --> EliminateReshape
    
    EliminateNop --> IdentityPad
    EliminateNop --> IdentitySlice
    EliminateSum --> EmptySum
    EliminateConvert --> SameTypeConvert
    EliminateReshape --> IdentityReshape
```

Each elimination handler implements specific logic for detecting when operations have no effect and can be safely removed from the graph.

Sources: [src/ngraph/pass/nop_elimination.cpp:415-444](), [src/ngraph/pass/nop_elimination.cpp:47-135]()

## Pattern Matching Execution Flow

The pattern matching process follows a structured approach to traverse and validate pattern-graph correspondences.

### Matcher Execution Process

```mermaid
graph TB
    StartMatch["start_match()"]
    MatchValue["match_value()"]
    MatchArgs["match_arguments()"]
    MatchPerm["match_permutation()"]
    FinishMatch["finish()"]
    
    subgraph "State Management"
        MatcherState["MatcherState"]
        PatternMap["m_pattern_map"]
        MatchedList["m_matched_list"]
        Watermark["Watermark"]
    end
    
    subgraph "Pattern Dispatch"
        LabelMatch["Label::match_value()"]
        AnyMatch["Any::match_value()"]
        SkipMatch["Skip::match_value()"]
        NodeMatch["Node::match_value()"]
    end
    
    StartMatch --> MatcherState
    MatcherState --> PatternMap
    MatcherState --> MatchedList
    MatcherState --> Watermark
    
    StartMatch --> MatchValue
    MatchValue --> LabelMatch
    MatchValue --> AnyMatch
    MatchValue --> SkipMatch
    MatchValue --> NodeMatch
    
    MatchValue --> MatchArgs
    MatchArgs --> MatchPerm
    MatchPerm --> FinishMatch
    
    FinishMatch --> MatcherState
```

The matcher maintains transactional state through `MatcherState`, enabling rollback on failed matches while preserving successful bindings.

Sources: [src/ngraph/pattern/matcher.cpp:118-121](), [src/ngraph/pattern/matcher.cpp:237-280](), [src/ngraph/pattern/matcher.cpp:75-99]()

## Advanced Pattern Matching Features

### Recurrent Pattern Matching

For patterns that repeat across graph structures, `RecurrentMatcher` provides specialized matching capabilities:

```mermaid
graph LR
    subgraph "Recurrent Matching"
        InitialPattern["Initial Pattern"]
        RepeatPattern["Repeat Pattern"]
        RecurrentLabel["Recurrent Label"]
        CorrelatedPatterns["Correlated Patterns"]
    end
    
    subgraph "Match Process"
        MatchCell["Match Single Cell"]
        AdvanceGraph["Advance to Next"]
        BindValues["Bind Pattern Values"]
        CheckCorrelation["Check Correlations"]
    end
    
    InitialPattern --> MatchCell
    RepeatPattern --> MatchCell
    MatchCell --> BindValues
    BindValues --> CheckCorrelation
    CheckCorrelation --> AdvanceGraph
    AdvanceGraph --> MatchCell
    
    RecurrentLabel --> AdvanceGraph
    CorrelatedPatterns --> CheckCorrelation
```

Recurrent matching enables detection of repeating structures like RNN cells or iterative computations.

Sources: [src/ngraph/pattern/matcher.cpp:292-403](), [test/pattern.cpp:557-621]()

### Strict Mode Matching

Pattern matching supports strict mode for precise type and shape validation:

```mermaid
graph TB
    subgraph "Strict Mode Features"
        ElementType["Element Type Validation"]
        ShapeCheck["Shape Compatibility"]
        DynamicHandling["Dynamic Dimension Support"]
    end
    
    subgraph "Validation Flow"
        StrictMatcher["Matcher(strict_mode=true)"]
        TypeMatch["Type matching"]
        ShapeMatch["Shape matching"]
        DynamicMatch["Dynamic shape handling"]
    end
    
    StrictMatcher --> ElementType
    StrictMatcher --> ShapeCheck
    StrictMatcher --> DynamicHandling
    
    ElementType --> TypeMatch
    ShapeCheck --> ShapeMatch
    DynamicHandling --> DynamicMatch
```

Strict mode ensures pattern matches respect both computational semantics and tensor properties.

Sources: [src/ngraph/pattern/matcher.hpp:52-56](), [test/pattern.cpp:449-471]()

---

# Page: Constant Folding

# Constant Folding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/op/strided_slice.cpp](src/ngraph/op/strided_slice.cpp)
- [src/ngraph/op/strided_slice.hpp](src/ngraph/op/strided_slice.hpp)
- [src/ngraph/pass/constant_folding.cpp](src/ngraph/pass/constant_folding.cpp)
- [src/ngraph/pass/constant_folding.hpp](src/ngraph/pass/constant_folding.hpp)
- [src/ngraph/pass/constant_folding_gather.cpp](src/ngraph/pass/constant_folding_gather.cpp)
- [src/ngraph/runtime/cpu/cpu_builder.cpp](src/ngraph/runtime/cpu/cpu_builder.cpp)
- [src/ngraph/runtime/reference/strided_slice.hpp](src/ngraph/runtime/reference/strided_slice.hpp)
- [test/constant_folding.cpp](test/constant_folding.cpp)
- [test/op_eval/strided_slice.cpp](test/op_eval/strided_slice.cpp)
- [test/type_prop/strided_slice.cpp](test/type_prop/strided_slice.cpp)

</details>



This document explains the constant folding optimization pass in nGraph, which pre-computes operations on constant values at compile time to eliminate runtime computation. Constant folding is a critical optimization that reduces graph complexity and improves execution performance by replacing operations with their computed constant results.

For information about other graph optimization passes, see [Algebraic Simplification and Other Passes](#4.3). For details about the pass infrastructure, see [Pass Infrastructure and Pattern Matching](#4.1).

## Purpose and Architecture

Constant folding identifies operations in the computational graph whose inputs are all constants and replaces them with a single constant containing the pre-computed result. This optimization reduces the number of operations that need to be executed at runtime and can enable further optimizations.

### Core Components

The constant folding system consists of several key components:

```mermaid
graph TB
    subgraph "Pass System"
        CF["ConstantFolding"]
        GR["GraphRewrite"]
        PM["PassManager"]
    end
    
    subgraph "Transformation Types"
        UNARY["CFTransformations::UNARY"]
        BINARY["CFTransformations::BINARY"] 
        RESHAPE["CFTransformations::RESHAPE"]
        BROADCAST["CFTransformations::BROADCAST"]
        OTHER["Other Transformations"]
    end
    
    subgraph "Execution Backend"
        CFMAP["BuildNodeExecutorMap"]
        CPU_KERNELS["CPU Kernels"]
        BUILDER["cpu::Builder"]
    end
    
    subgraph "Graph Operations"
        NODE["Node"]
        CONSTANT["op::v0::Constant"]
        RESULT["Folded Result"]
    end
    
    PM --> CF
    CF --> GR
    CF --> UNARY
    CF --> BINARY
    CF --> RESHAPE
    CF --> BROADCAST
    CF --> OTHER
    
    CF --> CFMAP
    CFMAP --> CPU_KERNELS
    CPU_KERNELS --> BUILDER
    
    CF --> NODE
    NODE --> CONSTANT
    CONSTANT --> RESULT
    
    style CF fill:#e1f5fe
    style CPU_KERNELS fill:#e8f5e8
    style RESULT fill:#f3e5f5
```

Sources: [src/ngraph/pass/constant_folding.hpp:33-121](), [src/ngraph/pass/constant_folding.cpp:35-63]()

## ConstantFolding Class

The `ConstantFolding` class extends `GraphRewrite` and provides a comprehensive set of transformations for folding constant operations.

### Transformation Categories

The system supports multiple categories of constant folding transformations:

| Transformation Type | Description | Examples |
|-------------------|-------------|----------|
| `UNARY` | Single input operations | `Abs`, `Negative`, `Sqrt`, `Exp` |
| `BINARY` | Two input operations | `Add`, `Multiply`, `Divide`, `Power` |
| `RESHAPE` | Shape manipulation | `Reshape`, `Squeeze`, `Unsqueeze` |
| `BROADCAST` | Broadcasting operations | `Broadcast`, `DynBroadcast` |
| `ARITHMETIC_REDUCTION` | Reduction operations | `Sum`, `Product`, `Max`, `Min` |
| `SHAPE_OF` | Shape extraction | `ShapeOf` operations |

Sources: [src/ngraph/pass/constant_folding.hpp:36-67]()

### Constructor and Initialization

The `ConstantFolding` constructor initializes various transformation handlers:

```mermaid
graph TD
    CTOR["ConstantFolding()"]
    
    subgraph "Handler Construction"
        SPLIT["construct_constant_split()"]
        PAD["construct_constant_pad()"]
        QUANT["construct_constant_quantize()"]
        DEQUANT["construct_constant_dequantize()"]
        CONVERT["construct_constant_convert()"]
        REVERSE["construct_constant_reverse()"]
        ARITH_RED["construct_constant_arithmetic_reduction()"]
        GATHER["construct_constant_gather_with_subgraph()"]
        SLICE["construct_constant_slice()"]
        TRANSPOSE["construct_constant_transpose()"]
        DEFAULT["construct_constant_default()"]
    end
    
    CTOR --> SPLIT
    CTOR --> PAD
    CTOR --> QUANT
    CTOR --> DEQUANT
    CTOR --> CONVERT
    CTOR --> REVERSE
    CTOR --> ARITH_RED
    CTOR --> GATHER
    CTOR --> SLICE
    CTOR --> TRANSPOSE
    CTOR --> DEFAULT
    
    style CTOR fill:#e1f5fe
    style DEFAULT fill:#f3e5f5
```

Sources: [src/ngraph/pass/constant_folding.hpp:69-95]()

## Integration with CPU Backend

Constant folding leverages the CPU backend's kernel implementations to perform the actual computations during the folding process.

### CPU Builder Integration

The CPU backend provides specialized builders for constant folding operations:

```mermaid
graph LR
    subgraph "Constant Folding Request"
        NODE["Node with Constant Inputs"]
        CFMAP["m_cfmap"]
    end
    
    subgraph "CPU Builder System"
        BUILDER_CF["Builder::BUILDER_CF_DECL"]
        KERNEL_SELECT["SELECT_KERNEL macro"]
        CPU_KERNEL["runtime::cpu::kernel"]
    end
    
    subgraph "Execution"
        FUNCTOR["NodeExecutorTy"]
        INPUTS["std::vector<void*> inputs"]
        OUTPUTS["std::vector<void*> outputs"]
        RESULT["Computed Result"]
    end
    
    NODE --> CFMAP
    CFMAP --> BUILDER_CF
    BUILDER_CF --> KERNEL_SELECT
    KERNEL_SELECT --> CPU_KERNEL
    
    CPU_KERNEL --> FUNCTOR
    FUNCTOR --> INPUTS
    INPUTS --> OUTPUTS
    OUTPUTS --> RESULT
    
    style CFMAP fill:#e1f5fe
    style CPU_KERNEL fill:#e8f5e8
    style RESULT fill:#f3e5f5
```

Sources: [src/ngraph/runtime/cpu/cpu_builder.cpp:473-651]()

### Kernel Registration

The CPU backend registers constant folding builders for various operations:

```cpp
// Examples from cpu_builder.cpp
REGISTER_CF_BUILDER(ngraph::op::v1::Add);
REGISTER_CF_BUILDER(ngraph::op::v1::Multiply);
REGISTER_CF_BUILDER(ngraph::op::v0::Abs);
REGISTER_CF_BUILDER(ngraph::op::v0::Sqrt);
```

Sources: [src/ngraph/runtime/cpu/cpu_builder.cpp:712-737]()

## Default Constant Folding Handler

The system includes a default handler that attempts to fold any operation by calling the node's `constant_fold` method:

```mermaid
graph TD
    DEFAULT_HANDLER["construct_constant_default()"]
    
    subgraph "Folding Process"
        CHECK_INPUTS["Check if all inputs are constants"]
        CALL_FOLD["node->constant_fold()"]
        CREATE_REPLACEMENTS["Create OutputVector replacements"]
        VALIDATE_SIZE["Validate replacement count"]
        REPLACE_OUTPUTS["Replace node outputs"]
    end
    
    DEFAULT_HANDLER --> CHECK_INPUTS
    CHECK_INPUTS --> CALL_FOLD
    CALL_FOLD --> CREATE_REPLACEMENTS
    CREATE_REPLACEMENTS --> VALIDATE_SIZE
    VALIDATE_SIZE --> REPLACE_OUTPUTS
    
    style DEFAULT_HANDLER fill:#e1f5fe
    style REPLACE_OUTPUTS fill:#f3e5f5
```

Sources: [src/ngraph/pass/constant_folding.cpp:35-63]()

## Example Transformations

### Unary Operations

For unary operations like `Abs`, `Sqrt`, and trigonometric functions, the system:

1. Detects operations with constant inputs
2. Executes the operation using CPU kernels
3. Replaces the operation with a constant result

Example from test cases:
- Input: `Acosh(Constant([1, 2, 3, 4]))`
- Output: `Constant([0, 1.317, 1.763, 2.063])`

Sources: [test/constant_folding.cpp:52-79]()

### Binary Operations

Binary operations like `Add`, `Multiply`, and `Power` support:
- Element-wise operations
- Broadcasting semantics
- Multiple data types

Example transformation:
- Input: `Add(Constant([1, 2]), Constant([3, 4]))`
- Output: `Constant([4, 6])`

Sources: [test/constant_folding.cpp:399-540]()

### Shape Operations

The system handles shape manipulation operations:

| Operation | Description | Example |
|-----------|-------------|---------|
| `Reshape` | Changes tensor shape | `[2,4] → [2,4,1]` |
| `Squeeze` | Removes dimensions of size 1 | `[2,4,1] → [2,4]` |
| `Unsqueeze` | Adds dimensions of size 1 | `[2,4] → [2,4,1,1]` |
| `Broadcast` | Expands tensor dimensions | `[2] → [2,4]` |

Sources: [test/constant_folding.cpp:139-368]()

## Gather Operation Optimization

The system includes specialized handling for `Gather` operations with `Concat` subgraphs:

```mermaid
graph TD
    CONCAT["op::v0::Concat"]
    INDICES["op::v0::Constant indices"]
    AXIS["op::v0::Constant axis"]
    GATHER["op::v1::Gather"]
    
    subgraph "Optimization Conditions"
        AXIS_ZERO["axis == 0"]
        CONCAT_AXIS_ZERO["concat.axis == 0"]
        SINGLE_INDICES["single indices only"]
        SINGLE_ELEMENTS["concat inputs are single elements"]
    end
    
    subgraph "Result"
        DIRECT_ACCESS["Direct access to concat input"]
        SQUEEZE_OP["op::v0::Squeeze if needed"]
    end
    
    CONCAT --> GATHER
    INDICES --> GATHER
    AXIS --> GATHER
    
    GATHER --> AXIS_ZERO
    GATHER --> CONCAT_AXIS_ZERO
    GATHER --> SINGLE_INDICES
    GATHER --> SINGLE_ELEMENTS
    
    AXIS_ZERO --> DIRECT_ACCESS
    CONCAT_AXIS_ZERO --> DIRECT_ACCESS
    SINGLE_INDICES --> DIRECT_ACCESS
    SINGLE_ELEMENTS --> DIRECT_ACCESS
    
    DIRECT_ACCESS --> SQUEEZE_OP
    
    style GATHER fill:#e1f5fe
    style DIRECT_ACCESS fill:#f3e5f5
```

Sources: [src/ngraph/pass/constant_folding_gather.cpp:26-94]()

## Runtime Execution Context

The constant folding system validates that folded operations maintain static shapes and types:

```cpp
bool revalidate_and_ensure_static(shared_ptr<Node> n) {
    n->revalidate_and_infer_types();
    for (auto& o : n->outputs()) {
        if (o.get_partial_shape().is_dynamic() || 
            o.get_element_type().is_dynamic()) {
            return false;
        }
    }
    return true;
}
```

This ensures that constant folding only applies to operations with fully determined shapes and types.

Sources: [src/ngraph/pass/constant_folding.cpp:22-33]()

---

# Page: Algebraic Simplification and Other Passes

# Algebraic Simplification and Other Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/pass/algebraic_simplification.cpp](src/ngraph/pass/algebraic_simplification.cpp)
- [src/ngraph/pass/concat_fusion.cpp](src/ngraph/pass/concat_fusion.cpp)
- [src/ngraph/pass/cse.cpp](src/ngraph/pass/cse.cpp)
- [src/ngraph/pass/like_replacement.cpp](src/ngraph/pass/like_replacement.cpp)
- [src/ngraph/pass/nop_elimination.cpp](src/ngraph/pass/nop_elimination.cpp)
- [src/ngraph/pass/nop_elimination.hpp](src/ngraph/pass/nop_elimination.hpp)
- [src/ngraph/pass/reshape_sinking.cpp](src/ngraph/pass/reshape_sinking.cpp)
- [src/ngraph/pass/reshape_sinking.hpp](src/ngraph/pass/reshape_sinking.hpp)
- [src/ngraph/runtime/cpu/op/batch_norm_relu.cpp](src/ngraph/runtime/cpu/op/batch_norm_relu.cpp)
- [src/ngraph/runtime/cpu/pass/cpu_collapse_dims.cpp](src/ngraph/runtime/cpu/pass/cpu_collapse_dims.cpp)
- [src/ngraph/runtime/cpu/pass/cpu_horizontal_fusion.cpp](src/ngraph/runtime/cpu/pass/cpu_horizontal_fusion.cpp)
- [test/algebraic_simplification.cpp](test/algebraic_simplification.cpp)
- [test/backend/slice.in.cpp](test/backend/slice.in.cpp)
- [test/concat_fusion.cpp](test/concat_fusion.cpp)
- [test/control_dependencies.cpp](test/control_dependencies.cpp)
- [test/copy.cpp](test/copy.cpp)
- [test/cse.cpp](test/cse.cpp)
- [test/nop_elimination.cpp](test/nop_elimination.cpp)
- [test/reshape_elimination.cpp](test/reshape_elimination.cpp)
- [test/reshape_sinking.cpp](test/reshape_sinking.cpp)
- [test/zero_dim_tensor_elimination.cpp](test/zero_dim_tensor_elimination.cpp)

</details>



This document covers the graph optimization passes in nGraph that perform algebraic simplification, eliminate redundant operations, and optimize graph structure. These passes transform computational graphs to improve performance while preserving semantics.

For information about pattern matching infrastructure used by these passes, see [Pass Infrastructure and Pattern Matching](#4.1). For constant folding optimizations, see [Constant Folding](#4.2).

## Overview

The nGraph optimization system includes several complementary passes that simplify computational graphs through different strategies:

```mermaid
flowchart TD
    Input["Input Graph"] --> AlgSimp["AlgebraicSimplification"]
    AlgSimp --> NopElim["NopElimination"] 
    NopElim --> CSE["CommonSubexpressionElimination"]
    CSE --> ReshapeOpt["Reshape Optimization"]
    ReshapeOpt --> Output["Optimized Graph"]
    
    AlgSimp_detail["• a + 0 → a<br/>• a × 1 → a<br/>• a × 0 → 0<br/>• log(exp(x)/y) → x - log(y)"]
    NopElim_detail["• Pad with zero padding<br/>• Slice full tensor<br/>• Identity reshapes<br/>• Sum with empty axes"]
    CSE_detail["• Remove duplicate computations<br/>• Handle commutative operations<br/>• Constant deduplication"]
    ReshapeOpt_detail["• Eliminate redundant reshapes<br/>• Sink reshapes through operations<br/>• Fuse reshape sequences"]
    
    AlgSimp -.-> AlgSimp_detail
    NopElim -.-> NopElim_detail  
    CSE -.-> CSE_detail
    ReshapeOpt -.-> ReshapeOpt_detail
```

**Pass Integration in Optimization Pipeline**

Sources: [src/ngraph/pass/algebraic_simplification.cpp:827-844](), [src/ngraph/pass/nop_elimination.cpp:428-444](), [src/ngraph/pass/cse.cpp:299-324]()

## Algebraic Simplification Pass

The `AlgebraicSimplification` pass implements mathematical identity optimizations that reduce graph complexity by applying algebraic rules.

### Core Simplification Rules

```mermaid
flowchart LR
    subgraph "Arithmetic Identities"
        Add0["a + 0"] --> AddResult["a"]
        Mul1["a × 1"] --> MulResult1["a"] 
        Mul0["a × 0"] --> MulResult0["0"]
    end
    
    subgraph "Complex Transformations"
        LogDiv["log(exp(x)/y)"] --> LogResult["x - log(y)"]
        GatherFull["gather(data, [0,1,2...])"] --> GatherResult["data"]
        ConcatSlice["concat(slice₁, slice₂, ...)"] --> ConcatResult["original_tensor"]
    end
    
    subgraph "Reduction Optimizations"
        SumBcast["sum(broadcast(const))"] --> SumResult["const × size"]
        ProdBcast["product(broadcast(const))"] --> ProdResult["const^size"]
    end
```

**Algebraic Simplification Transformations**

The pass maintains a mapping of operation types to their specific simplification handlers:

| Operation Type | Simplification Function | Description |
|---------------|------------------------|-------------|
| `op::v1::Add` | `simplify_add` | Eliminates addition with zero |
| `op::v1::Multiply` | `simplify_multiply` | Handles multiplication identities |
| `opset3::Gather` | `simplify_gather` | Optimizes gather operations |
| `op::v0::Concat` | `simplify_concat` | Eliminates slice-concat sequences |
| `op::v0::Sum` | `simplify_reduction` | Optimizes sum of broadcast constants |
| `op::v0::Log` | `simplify_log` | Transforms log(exp(x)/y) patterns |

Sources: [src/ngraph/pass/algebraic_simplification.cpp:807-825](), [src/ngraph/pass/algebraic_simplification.cpp:49-59]()

### Slice-Concat Optimization

The `simplify_concat` function detects when consecutive slices are concatenated back together and replaces them with the original tensor:

```mermaid
graph TD
    Input["Original Tensor<br/>(96, 100)"] 
    Input --> Slice1["slice(0:32, 0:100)"]
    Input --> Slice2["slice(32:64, 0:100)"] 
    Input --> Slice3["slice(64:96, 0:100)"]
    
    Slice1 --> Reshape1["reshape to (32,1,100)"]
    Slice2 --> Reshape2["reshape to (32,1,100)"]
    Slice3 --> Reshape3["reshape to (32,1,100)"]
    
    Reshape1 --> Concat["concat(axis=1)"]
    Reshape2 --> Concat
    Reshape3 --> Concat
    
    Concat --> FinalReshape["reshape to (96,100)"]
    FinalReshape --> Output["Output ≡ Input"]
    
    style Input fill:#e1f5fe
    style Output fill:#e8f5e8
```

**Slice-Concat Elimination Pattern**

Sources: [src/ngraph/pass/algebraic_simplification.cpp:72-248]()

### Reduction Constant Optimization

For reductions over broadcast constants, the pass pre-computes the result:

```mermaid
flowchart LR
    Const["Constant(2.0)"] --> Broadcast["broadcast to (3,5)"]
    Broadcast --> Sum["sum(axes={0,1})"]
    Sum --> Result1["Scalar: 30.0"]
    
    Const2["Constant(2.0)"] --> Broadcast2["broadcast to (3,5)"] 
    Broadcast2 --> Product["product(axes={0,1})"]
    Product --> Result2["Scalar: 32768.0"]
    
    style Result1 fill:#e8f5e8
    style Result2 fill:#e8f5e8
```

**Reduction of Broadcast Constants**

Sources: [src/ngraph/pass/algebraic_simplification.cpp:650-704](), [src/ngraph/pass/algebraic_simplification.cpp:606-648]()

## NOP Elimination Pass

The `NopElimination` pass removes operations that don't modify their inputs, reducing graph overhead.

### Eliminated Operations

```mermaid
flowchart TD
    subgraph "Identity Operations"
        Pad["Pad(padding=0)"] --> PadElim["→ input"]
        Slice["Slice(full tensor)"] --> SliceElim["→ input"] 
        Broadcast["Broadcast(same shape)"] --> BcastElim["→ input"]
        Convert["Convert(same type)"] --> ConvertElim["→ input"]
    end
    
    subgraph "Redundant Reductions"
        Sum["Sum(empty axes)"] --> SumElim["→ input"]
        Concat["Concat(single input)"] --> ConcatElim["→ input"]
    end
    
    subgraph "Shape Operations"
        Reshape["Reshape(same shape)"] --> ReshapeElim["→ input"]
        Squeeze["Squeeze → Unsqueeze"] --> SqueezeElim["→ optimized"]
        StopGrad["StopGradient"] --> StopElim["→ input"]
    end
```

**NOP Elimination Patterns**

The pass includes sophisticated logic for optimizing squeeze/unsqueeze operation chains:

```mermaid
graph LR
    Input["Input Shape<br/>[2,1,1,6]"] --> Squeeze["Squeeze(axes=[1,2])"]
    Squeeze --> Intermediate["[2,6]"]
    Intermediate --> Unsqueeze["Unsqueeze(axes=[1,2])"] 
    Unsqueeze --> Output["[2,1,1,6]"]
    
    Input2["Same Input"] -.-> DirectOutput["Direct Connection"]
    DirectOutput -.-> Output2["Same Output"]
    
    style DirectOutput stroke-dasharray: 5 5
    style Output2 fill:#e8f5e8
```

**Squeeze-Unsqueeze Elimination**

Sources: [src/ngraph/pass/nop_elimination.cpp:47-61](), [src/ngraph/pass/nop_elimination.cpp:154-203](), [src/ngraph/pass/nop_elimination.cpp:245-407]()

## Common Subexpression Elimination

The `CommonSubexpressionElimination` pass removes duplicate computations by identifying nodes with identical operations and inputs.

### CSE Algorithm

```mermaid
flowchart TD
    Start["Process Node"] --> CheckKey["Generate NodeKey<br/>(type + inputs)"]
    CheckKey --> HashLookup["Hash Lookup in<br/>expressions map"]
    HashLookup --> Found{"Existing equivalent<br/>node found?"}
    
    Found -->|Yes| Replace["Replace node with<br/>existing equivalent"]
    Found -->|No| Store["Store node in<br/>expressions map"]
    
    Replace --> NextNode["Next Node"]
    Store --> NextNode
    
    subgraph "NodeKey Components"
        TypeInfo["Node Type"]
        InputNodes["Input Node IDs"] 
        InputIndices["Input Port Indices"]
        Commutative["Commutative Sorting"]
    end
```

**CSE Processing Algorithm**

### Operation-Specific CSE Handlers

Different operations require specialized equivalence checking:

| Handler Type | Operations | Equivalence Check |
|-------------|------------|------------------|
| `cse_unarywise` | Abs, Exp, Log, Sqrt | Input equality |
| `cse_binarywise` | Add, Multiply, Subtract | Input equality + commutativity |
| `cse_constant` | Constant | Value and type comparison |
| `cse_reshape` | Reshape | Input + axis order + output shape |
| `cse_reduction` | Sum, Product | Input + reduction axes |

Sources: [src/ngraph/pass/cse.cpp:67-102](), [src/ngraph/pass/cse.cpp:128-154](), [src/ngraph/pass/cse.cpp:171-209]()

## Reshape Optimization

The reshape optimization system includes multiple complementary passes that eliminate unnecessary reshape operations.

### Reshape Sinking

The `ReshapeSinking` pass moves reshape operations toward parameters to enable elimination:

```mermaid
flowchart TD
    subgraph "Before Sinking"
        Param1["Parameter<br/>NHWC"] --> Reshape1["→ NCHW"]
        Reshape1 --> Conv["Convolution"]
        Conv --> Reshape2["→ NHWC"] 
        Reshape2 --> Add["Add"]
        
        Param2["Parameter<br/>NHWC"] --> Reshape3["→ NCHW"]
        Reshape3 --> Conv2["Convolution"]
        Conv2 --> Reshape4["→ NHWC"]
        Reshape4 --> Add
    end
    
    subgraph "After Sinking"
        Param1b["Parameter<br/>NHWC"] --> Conv_b["Convolution<br/>(NHWC)"]
        Param2b["Parameter<br/>NHWC"] --> Conv2_b["Convolution<br/>(NHWC)"]
        Conv_b --> Add_b["Add"]
        Conv2_b --> Add_b
    end
```

**Reshape Sinking Transformation**

The sinking process uses a "swimming" algorithm that propagates reshapes through compatible operations:

```mermaid
graph LR
    Unary["Unary Ops<br/>(Abs, Exp, etc)"] -->|"Propagate through"| UnaryResult["Same reshape"]
    Binary["Binary Ops<br/>(Add, Mul, etc)"] -->|"Both inputs same order"| BinaryResult["Propagate through"]
    Binary -->|"Different orders"| BinaryMaterialize["Materialize reshapes"]
    Broadcast["Broadcast"] -->|"Compatible axes"| BroadcastSwim["Swim through"]
    Other["Other Ops"] -->|"Default"| Materialize["Materialize reshape"]
```

**Reshape Swimming Rules**

Sources: [src/ngraph/pass/reshape_sinking.cpp:150-257](), [src/ngraph/pass/reshape_sinking.cpp:316-344]()

### Reshape Elimination

The `ReshapeElimination` pass removes redundant reshape operations and fuses reshape chains:

```mermaid
flowchart LR
    subgraph "Chain Fusion"
        Input1["Input"] --> R1["Reshape A"]
        R1 --> R2["Reshape B"] 
        R2 --> Output1["Output"]
        
        Input1b["Input"] -.-> Combined["Combined Reshape"]
        Combined -.-> Output1b["Same Output"]
    end
    
    subgraph "Identity Elimination"
        Input2["Shape [2,4,6]"] --> Identity["Reshape to [2,4,6]"]
        Identity --> Output2["Shape [2,4,6]"]
        
        Input2b["Shape [2,4,6]"] -.-> Output2b["Direct Connection"]
    end
```

**Reshape Elimination Patterns**

Sources: [test/reshape_elimination.cpp:91-136]()

## Pass Infrastructure Integration

These optimization passes integrate into nGraph's pass management system and work together in optimization pipelines:

```mermaid
graph TD
    PassManager["pass::Manager"] --> RegisterPasses["Register Optimization Passes"]
    
    RegisterPasses --> AS["AlgebraicSimplification"]
    RegisterPasses --> NE["NopElimination"] 
    RegisterPasses --> CSE["CommonSubexpressionElimination"]
    RegisterPasses --> RS["ReshapeSinking"]
    RegisterPasses --> RE["ReshapeElimination"]
    
    AS --> RunPasses["run_passes(function)"]
    NE --> RunPasses
    CSE --> RunPasses
    RS --> RunPasses  
    RE --> RunPasses
    
    RunPasses --> OptimizedFunction["Optimized Function"]
    
    subgraph "Pass Properties"
        StaticShape["REQUIRE_STATIC_SHAPE"]
        ChangeDynamic["CHANGE_DYNAMIC_STATE"]
    end
```

**Pass Management Integration**

Each pass implements the `FunctionPass` interface and declares its properties and requirements. The passes can be run individually or as part of larger optimization pipelines.

Sources: [src/ngraph/pass/algebraic_simplification.cpp:827-844](), [src/ngraph/pass/nop_elimination.cpp:428-444](), [src/ngraph/pass/reshape_sinking.cpp:26-30]()

---

# Page: Backend and Execution

# Backend and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/runtime/aligned_buffer.cpp](src/ngraph/runtime/aligned_buffer.cpp)
- [src/ngraph/runtime/aligned_buffer.hpp](src/ngraph/runtime/aligned_buffer.hpp)
- [src/ngraph/runtime/allocator.cpp](src/ngraph/runtime/allocator.cpp)
- [src/ngraph/runtime/allocator.hpp](src/ngraph/runtime/allocator.hpp)
- [src/ngraph/runtime/backend.cpp](src/ngraph/runtime/backend.cpp)
- [src/ngraph/runtime/backend.hpp](src/ngraph/runtime/backend.hpp)
- [src/ngraph/runtime/backend_manager.cpp](src/ngraph/runtime/backend_manager.cpp)
- [src/ngraph/runtime/backend_manager.hpp](src/ngraph/runtime/backend_manager.hpp)
- [src/ngraph/runtime/cpu/builder/mlir_cpu_compiled_kernel.cpp](src/ngraph/runtime/cpu/builder/mlir_cpu_compiled_kernel.cpp)
- [src/ngraph/runtime/cpu/cpu_backend.cpp](src/ngraph/runtime/cpu/cpu_backend.cpp)
- [src/ngraph/runtime/cpu/cpu_backend.hpp](src/ngraph/runtime/cpu/cpu_backend.hpp)
- [src/ngraph/runtime/cpu/cpu_call_frame.cpp](src/ngraph/runtime/cpu/cpu_call_frame.cpp)
- [src/ngraph/runtime/cpu/cpu_call_frame.hpp](src/ngraph/runtime/cpu/cpu_call_frame.hpp)
- [src/ngraph/runtime/cpu/cpu_runtime_context.hpp](src/ngraph/runtime/cpu/cpu_runtime_context.hpp)
- [src/ngraph/runtime/interpreter/CMakeLists.txt](src/ngraph/runtime/interpreter/CMakeLists.txt)
- [src/ngraph/runtime/interpreter/int_backend.cpp](src/ngraph/runtime/interpreter/int_backend.cpp)
- [src/ngraph/runtime/interpreter/int_backend.hpp](src/ngraph/runtime/interpreter/int_backend.hpp)
- [test/aligned_buffer.cpp](test/aligned_buffer.cpp)
- [test/backend_api.cpp](test/backend_api.cpp)

</details>



This document covers the backend execution system in nGraph, which is responsible for compiling computational graphs into executable code and managing their execution on different hardware targets. The backend abstraction allows nGraph to support multiple execution engines while providing a uniform interface for graph compilation and execution.

For details on specific backend implementations, see [CPU Backend](#5.2), [Code Generation System](#5.3), [Interpreter Backend](#5.4), and [MLIR Backend (Experimental)](#5.5). For information on the optimization passes that transform graphs before backend compilation, see [Optimization System](#4).

## Backend Architecture Overview

The nGraph backend system is built around an abstract `Backend` interface that defines the contract for compiling `Function` objects into `Executable` objects and managing tensor lifecycle. The `BackendManager` handles backend registration and discovery, while individual backends implement hardware-specific compilation and execution strategies.

```mermaid
graph TB
    subgraph "Backend Management Layer"
        BackendManager["BackendManager<br/>Registry & Factory"]
        BackendCreate["Backend::create()"]
    end
    
    subgraph "Abstract Backend Interface"
        Backend["ngraph::runtime::Backend<br/>Abstract Base Class"]
        CompileMethod["compile(Function) -> Executable"]
        CreateTensor["create_tensor()"]
        IsSupported["is_supported(Node)"]
    end
    
    subgraph "Concrete Backend Implementations"
        CPUBackend["runtime::cpu::CPU_Backend"]
        INTBackend["runtime::interpreter::INTBackend"]
        MLIRBackend["MLIR Backend<br/>(Experimental)"]
    end
    
    subgraph "Execution Layer"
        Executable["runtime::Executable"]
        CallMethod["call(inputs, outputs)"]
        Tensor["runtime::Tensor"]
    end
    
    subgraph "Memory Management"  
        Allocator["runtime::Allocator"]
        AlignedBuffer["runtime::AlignedBuffer"]
        DefaultAllocator["DefaultAllocator"]
    end
    
    BackendManager --> BackendCreate
    BackendCreate --> Backend
    Backend --> CompileMethod
    Backend --> CreateTensor
    Backend --> IsSupported
    
    CPUBackend --> Backend
    INTBackend --> Backend 
    MLIRBackend --> Backend
    
    CompileMethod --> Executable
    Executable --> CallMethod
    CreateTensor --> Tensor
    
    Backend --> Allocator
    Allocator --> AlignedBuffer
    DefaultAllocator --> Allocator
    
    style Backend fill:#e1f5fe
    style BackendManager fill:#f3e5f5
    style Executable fill:#e8f5e8
```

**Sources:** [src/ngraph/runtime/backend.hpp:43-184](), [src/ngraph/runtime/backend_manager.hpp:46-73](), [src/ngraph/runtime/cpu/cpu_backend.hpp:40-87](), [src/ngraph/runtime/interpreter/int_backend.hpp:43-73]()

## Backend Registration and Discovery

Backends register themselves with the `BackendManager` using a factory pattern. Each backend provides a constructor function that creates backend instances with optional configuration parameters. The registration can happen statically for built-in backends or dynamically for shared library backends.

```mermaid
graph LR
    subgraph "Registration Process"
        Register["BackendManager::register_backend()"]
        Factory["BackendConstructor<br/>std::function"]
        Registry["Registry Map<br/>unordered_map<string, BackendConstructor>"]
    end
    
    subgraph "Backend Discovery"
        GetDevices["get_registered_devices()"]
        CreateBackend["create_backend(type)"]
        LoadSharedLib["open_shared_library()"]
    end
    
    subgraph "Built-in Backends"
        CPURegister["ngraph_register_cpu_backend()"]
        INTRegister["ngraph_register_interpreter_backend()"]
    end
    
    subgraph "Client Code"
        BackendCreate["Backend::create('CPU')"]
        BackendPtr["shared_ptr<Backend>"]
    end
    
    CPURegister --> Register
    INTRegister --> Register
    Register --> Factory
    Factory --> Registry
    
    BackendCreate --> CreateBackend
    CreateBackend --> Registry
    CreateBackend --> LoadSharedLib
    CreateBackend --> BackendPtr
    
    GetDevices --> Registry
    
    style Registry fill:#e1f5fe
    style BackendCreate fill:#e8f5e8
```

**Sources:** [src/ngraph/runtime/backend_manager.cpp:51-143](), [src/ngraph/runtime/cpu/cpu_backend.cpp:43-58](), [src/ngraph/runtime/interpreter/int_backend.cpp:31-36]()

## Compilation and Execution Flow

The backend execution flow follows a clear pipeline from graph representation to execution results. The `Backend::compile()` method transforms a `Function` into an `Executable`, which can then be invoked multiple times with different input tensors.

```mermaid
graph TB
    subgraph "Input Stage"
        Function["ngraph::Function<br/>Computational Graph"]
        PassConfig["ngraph::pass::PassConfig<br/>Compilation Options"]
    end
    
    subgraph "Compilation Stage"
        BackendCompile["Backend::compile()"]
        Optimization["Backend-Specific<br/>Optimizations"]
        CodeGen["Code Generation<br/>(CPU/MLIR)"]
        Executable["runtime::Executable<br/>Compiled Function"]
    end
    
    subgraph "Execution Stage"
        InputTensors["vector<shared_ptr<Tensor>><br/>Input Data"]
        OutputTensors["vector<shared_ptr<Tensor>><br/>Output Buffers"]
        ExecutableCall["Executable::call()"]
        Results["Execution Results"]
    end
    
    subgraph "Memory Management"
        TensorCreate["Backend::create_tensor()"]
        MemoryAllocation["Memory Allocation<br/>via Allocator"]
    end
    
    Function --> BackendCompile
    PassConfig --> BackendCompile
    BackendCompile --> Optimization
    Optimization --> CodeGen
    CodeGen --> Executable
    
    TensorCreate --> InputTensors
    TensorCreate --> OutputTensors
    TensorCreate --> MemoryAllocation
    
    InputTensors --> ExecutableCall
    OutputTensors --> ExecutableCall
    Executable --> ExecutableCall
    ExecutableCall --> Results
    
    style Function fill:#e1f5fe
    style Executable fill:#e8f5e8
    style ExecutableCall fill:#fff3e0
```

**Sources:** [src/ngraph/runtime/backend.hpp:108-120](), [src/ngraph/runtime/cpu/cpu_backend.cpp:107-152](), [src/ngraph/runtime/interpreter/int_backend.cpp:69-74]()

## Memory Management and Tensor Lifecycle

The backend system provides a flexible memory management abstraction through the `Allocator` interface and `AlignedBuffer` class. Backends can use custom allocators for device-specific memory management while maintaining a consistent tensor interface.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Allocator` | Memory allocation abstraction | `malloc(size, alignment)`, `free(ptr)` |
| `AlignedBuffer` | Aligned memory buffer | `get_ptr()`, `size()` |
| `Tensor` | Abstract tensor interface | `get_data_ptr()`, `get_shape()` |
| `Backend::create_tensor()` | Tensor factory methods | Various overloads for different use cases |

```mermaid
graph TB
    subgraph "Memory Allocation Layer"
        Allocator["runtime::Allocator<br/>Abstract Interface"]
        DefaultAllocator["DefaultAllocator<br/>system malloc/free"]
        CustomAllocator["Backend-Specific<br/>Allocators"]
    end
    
    subgraph "Buffer Management"
        AlignedBuffer["runtime::AlignedBuffer<br/>Aligned Memory Block"]
        BufferPtr["void* get_ptr()"]
        BufferSize["size_t size()"]
    end
    
    subgraph "Tensor Interface"
        Tensor["runtime::Tensor<br/>Abstract Tensor"]
        CPUTensor["cpu::CPUTensor"]
        HostTensor["HostTensor"]
    end
    
    subgraph "Backend Integration"
        BackendGetAllocator["Backend::get_host_memory_allocator()"]
        BackendSetAllocator["Backend::set_host_memory_allocator()"]
        BackendCreateTensor["Backend::create_tensor()"]
    end
    
    DefaultAllocator --> Allocator
    CustomAllocator --> Allocator
    Allocator --> AlignedBuffer
    AlignedBuffer --> BufferPtr
    AlignedBuffer --> BufferSize
    
    BackendGetAllocator --> Allocator
    BackendSetAllocator --> Allocator
    BackendCreateTensor --> Tensor
    
    CPUTensor --> Tensor
    HostTensor --> Tensor
    
    Tensor --> AlignedBuffer
    
    style Allocator fill:#e1f5fe
    style AlignedBuffer fill:#f3e5f5
    style Tensor fill:#e8f5e8
```

**Sources:** [src/ngraph/runtime/allocator.hpp:39-52](), [src/ngraph/runtime/aligned_buffer.hpp:34-77](), [src/ngraph/runtime/backend.hpp:157-172](), [src/ngraph/runtime/aligned_buffer.cpp:27-99]()

## Backend Types and Capabilities

nGraph supports multiple backend types, each optimized for different use cases and hardware targets. The backend system uses capability querying to determine which operations each backend supports.

| Backend Type | Purpose | Key Features |
|--------------|---------|--------------|
| **CPU Backend** | High-performance CPU execution | DNNL integration, code generation, multi-threading |
| **Interpreter Backend** | Reference implementation | Direct execution, validation, debugging |
| **MLIR Backend** | Experimental MLIR compilation | LLVM integration, dialect lowering |

```mermaid
graph TB
    subgraph "Backend Capabilities"
        IsSupported["Backend::is_supported(Node)"]
        IsSupportedProperty["Backend::is_supported_property()"]
        SupportsDynamic["Backend::supports_dynamic_tensors()"]
    end
    
    subgraph "CPU Backend Features"
        CPUSupported["Always returns true"]
        CPUMemoryAttach["Supports memory_attach property"]
        CPUExecModes["DIRECT_EXECUTION<br/>CODEGEN<br/>MLIR modes"]
    end
    
    subgraph "Interpreter Features"
        INTSupported["Configurable unsupported ops"]
        INTDynamic["Supports dynamic tensors"]
        INTReference["Reference implementation"]
    end
    
    subgraph "MLIR Features"
        MLIRExperimental["Experimental status"]
        MLIRDialects["Dialect compilation"]
        MLIRLowering["LLVM lowering"]
    end
    
    IsSupported --> CPUSupported
    IsSupported --> INTSupported
    IsSupportedProperty --> CPUMemoryAttach
    SupportsDynamic --> INTDynamic
    
    CPUSupported --> CPUExecModes
    INTSupported --> INTReference
    
    style IsSupported fill:#e1f5fe
    style CPUExecModes fill:#e8f5e8
    style INTReference fill:#f3e5f5
```

**Sources:** [src/ngraph/runtime/backend.hpp:128-141](), [src/ngraph/runtime/cpu/cpu_backend.cpp:154-167](), [src/ngraph/runtime/interpreter/int_backend.cpp:76-79](), [src/ngraph/runtime/interpreter/int_backend.hpp:69]()

The backend execution system provides the foundation for nGraph's hardware abstraction, enabling the same computational graphs to run efficiently across different execution targets while maintaining consistent interfaces for memory management and operation dispatch.

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/runtime/aligned_buffer.cpp](src/ngraph/runtime/aligned_buffer.cpp)
- [src/ngraph/runtime/aligned_buffer.hpp](src/ngraph/runtime/aligned_buffer.hpp)
- [src/ngraph/runtime/allocator.cpp](src/ngraph/runtime/allocator.cpp)
- [src/ngraph/runtime/allocator.hpp](src/ngraph/runtime/allocator.hpp)
- [src/ngraph/runtime/backend.cpp](src/ngraph/runtime/backend.cpp)
- [src/ngraph/runtime/backend.hpp](src/ngraph/runtime/backend.hpp)
- [src/ngraph/runtime/backend_manager.cpp](src/ngraph/runtime/backend_manager.cpp)
- [src/ngraph/runtime/backend_manager.hpp](src/ngraph/runtime/backend_manager.hpp)
- [src/ngraph/runtime/cpu/builder/mlir_cpu_compiled_kernel.cpp](src/ngraph/runtime/cpu/builder/mlir_cpu_compiled_kernel.cpp)
- [src/ngraph/runtime/cpu/cpu_backend.cpp](src/ngraph/runtime/cpu/cpu_backend.cpp)
- [src/ngraph/runtime/cpu/cpu_backend.hpp](src/ngraph/runtime/cpu/cpu_backend.hpp)
- [src/ngraph/runtime/cpu/cpu_call_frame.cpp](src/ngraph/runtime/cpu/cpu_call_frame.cpp)
- [src/ngraph/runtime/cpu/cpu_call_frame.hpp](src/ngraph/runtime/cpu/cpu_call_frame.hpp)
- [src/ngraph/runtime/cpu/cpu_runtime_context.hpp](src/ngraph/runtime/cpu/cpu_runtime_context.hpp)
- [src/ngraph/runtime/interpreter/CMakeLists.txt](src/ngraph/runtime/interpreter/CMakeLists.txt)
- [src/ngraph/runtime/interpreter/int_backend.cpp](src/ngraph/runtime/interpreter/int_backend.cpp)
- [src/ngraph/runtime/interpreter/int_backend.hpp](src/ngraph/runtime/interpreter/int_backend.hpp)
- [test/aligned_buffer.cpp](test/aligned_buffer.cpp)
- [test/backend_api.cpp](test/backend_api.cpp)

</details>



This document details the abstract backend interface, backend manager, tensor management, and how different execution engines integrate into the nGraph system. The backend architecture provides a plugin-based system where different hardware targets (CPU, GPU, Interpreter) can be registered and used interchangeably for graph execution.

For information about specific backend implementations, see [CPU Backend](#5.2), [Code Generation System](#5.3), [Interpreter Backend](#5.4), and [MLIR Backend](#5.5).

## Backend Interface Design

The backend architecture is built around the abstract `Backend` base class that defines the interface all execution engines must implement. This class provides methods for tensor creation, function compilation, and execution.

```mermaid
classDiagram
    class Backend {
        <<abstract>>
        +create_tensor(element_type, shape) Tensor
        +create_tensor(element_type, shape, memory_pointer) Tensor
        +create_dynamic_tensor(element_type, partial_shape) Tensor
        +compile(function, enable_performance_data) Executable
        +compile(function, pass_config, enable_performance_data) Executable
        +is_supported(node) bool
        +is_supported_property(property) bool
        +get_host_memory_allocator() Allocator*
        +set_host_memory_allocator(allocator) void
    }
    
    class CPU_Backend {
        -m_exec_map: unordered_map
        -m_exec_map_mutex: mutex
        -m_allocator: Allocator*
        -m_execution_mode: EXECUTION_MODE
        +CPU_Backend(config)
        +make_call_frame(external_function, pass_config, allocator) CPU_CallFrame
    }
    
    class INTBackend {
        -m_unsupported_op_name_list: set~string~
        +INTBackend()
        +INTBackend(unsupported_op_name_list)
        +supports_dynamic_tensors() bool
    }
    
    class DynamicBackend {
        -m_inner_backend: shared_ptr~Backend~
        +DynamicBackend(inner_backend)
        +supports_dynamic_tensors() bool
    }
    
    Backend <|-- CPU_Backend
    Backend <|-- INTBackend
    Backend <|-- DynamicBackend
```

The `Backend` class defines several key responsibilities:

- **Tensor Management**: Creating tensors with specific element types, shapes, and memory layouts
- **Function Compilation**: Converting nGraph `Function` objects into executable forms
- **Property Queries**: Determining supported operations and backend capabilities
- **Memory Management**: Providing custom allocator interfaces

Sources: [src/ngraph/runtime/backend.hpp:40-184](), [src/ngraph/runtime/backend.cpp:61-174]()

## Backend Manager and Registration

The `BackendManager` class implements a factory pattern for backend creation and registration. It maintains a registry of available backends and handles dynamic loading of backend shared libraries.

```mermaid
flowchart TD
    A["BackendManager::create_backend(type)"] --> B{"Backend in registry?"}
    B -->|Yes| C["Call registered constructor"]
    B -->|No| D["Dynamic library loading"]
    D --> E["open_shared_library(type)"]
    E --> F["Load lib{type}_backend.so"]
    F --> G["Find ngraph_register_{type}_backend"]
    G --> H["Call registration function"]
    H --> I["Add to registry"]
    I --> C
    C --> J["Return Backend instance"]
    
    K["ngraph_register_cpu_backend()"] --> L["BackendManager::register_backend('CPU', constructor)"]
    M["ngraph_register_interpreter_backend()"] --> N["BackendManager::register_backend('INTERPRETER', constructor)"]
```

The registration process works as follows:

1. **Static Registration**: Built-in backends register themselves via `register_backend()`
2. **Dynamic Loading**: External backends are loaded from shared libraries on-demand
3. **Constructor Storage**: Each backend provides a constructor function that creates instances
4. **Configuration Parsing**: Backend names can include configuration options (e.g., "CPU:CODEGEN")

Sources: [src/ngraph/runtime/backend_manager.hpp:46-74](), [src/ngraph/runtime/backend_manager.cpp:51-229](), [src/ngraph/runtime/cpu/cpu_backend.cpp:43-58](), [src/ngraph/runtime/interpreter/int_backend.cpp:31-36]()

## Tensor Management

Backends are responsible for creating and managing tensors that store computation data. The tensor creation system supports different memory layouts and allocation strategies.

| Tensor Creation Method | Purpose | Implementation |
|------------------------|---------|----------------|
| `create_tensor()` | Dynamic tensors with unknown shape | Runtime shape determination |
| `create_tensor(type, shape)` | Static tensors with known shape | Standard allocation |
| `create_tensor(type, shape, memory_pointer)` | Tensors with user-provided memory | Memory attachment |
| `create_dynamic_tensor(type, partial_shape)` | Tensors with partially known shapes | Dynamic shape support |

The tensor creation process integrates with the memory management system:

```mermaid
sequenceDiagram
    participant Client
    participant Backend
    participant Allocator
    participant Tensor
    
    Client->>Backend: create_tensor(element_type, shape)
    Backend->>Allocator: malloc(size, alignment)
    Allocator-->>Backend: memory_pointer
    Backend->>Tensor: new Tensor(element_type, shape, memory_pointer)
    Tensor-->>Backend: tensor_instance
    Backend-->>Client: shared_ptr<Tensor>
```

Sources: [src/ngraph/runtime/backend.hpp:64-106](), [src/ngraph/runtime/cpu/cpu_backend.cpp:90-105](), [src/ngraph/runtime/interpreter/int_backend.cpp:45-67]()

## Compilation and Execution Pipeline

The backend compilation process converts nGraph `Function` objects into executable forms. Different backends implement distinct compilation strategies while maintaining a consistent interface.

```mermaid
flowchart LR
    A["Function"] --> B["Backend::compile()"]
    B --> C{"Compilation Strategy"}
    
    C -->|CPU Direct| D["CPU_ExternalFunction"]
    C -->|CPU Codegen| E["Code Generation"]
    C -->|CPU MLIR| F["MLIR Compilation"]
    C -->|Interpreter| G["INTExecutable"]
    
    D --> H["CPU_CallFrame"]
    E --> I["LLVM JIT"]
    F --> J["MLIR Runtime"]
    G --> K["Direct Execution"]
    
    H --> L["Executable"]
    I --> L
    J --> L
    K --> L
    
    L --> M["call_with_validate()"]
    M --> N["Runtime Context"]
    N --> O["Tensor Results"]
```

The compilation process includes several phases:

1. **Function Validation**: Verify the computational graph structure
2. **Pass Configuration**: Apply optimization passes based on backend requirements
3. **Code Generation**: Transform the graph into executable code (varies by backend)
4. **Executable Creation**: Package the compiled code with runtime context
5. **Caching**: Store compiled executables for reuse

Sources: [src/ngraph/runtime/backend.hpp:108-126](), [src/ngraph/runtime/cpu/cpu_backend.cpp:107-152](), [src/ngraph/runtime/interpreter/int_backend.cpp:69-74]()

## Memory Management

The backend architecture includes a flexible memory management system based on the `Allocator` interface. This allows backends to implement custom allocation strategies for different hardware targets.

```mermaid
classDiagram
    class Allocator {
        <<abstract>>
        +malloc(size, alignment) void*
        +free(ptr) void
    }
    
    class DefaultAllocator {
        +malloc(size, alignment) void*
        +free(ptr) void
    }
    
    class AlignedBuffer {
        -m_allocator: Allocator*
        -m_allocated_buffer: char*
        -m_aligned_buffer: char*
        -m_byte_size: size_t
        +AlignedBuffer(byte_size, alignment, allocator)
        +get_ptr() void*
        +size() size_t
    }
    
    class Backend {
        +get_host_memory_allocator() Allocator*
        +set_host_memory_allocator(allocator) void
        +get_device_memory_allocator() Allocator*
        +is_device_memory(ptr) bool
    }
    
    Allocator <|-- DefaultAllocator
    AlignedBuffer --> Allocator
    Backend --> Allocator
```

Key memory management features:

- **Alignment Support**: `AlignedBuffer` ensures proper memory alignment for SIMD operations
- **Custom Allocators**: Backends can implement specialized allocation strategies
- **Device Memory**: Support for device-specific memory management (GPU, specialized hardware)
- **Memory Attachment**: Ability to create tensors with user-provided memory buffers

Sources: [src/ngraph/runtime/allocator.hpp:38-53](), [src/ngraph/runtime/allocator.cpp:19-55](), [src/ngraph/runtime/aligned_buffer.hpp:31-77](), [src/ngraph/runtime/aligned_buffer.cpp:27-116]()

## Runtime Context and Execution

The execution system uses runtime contexts to manage execution state, memory buffers, and performance tracking. The CPU backend demonstrates the most complex runtime context implementation.

```mermaid
graph TB
    A["CPU_CallFrame"] --> B["CPURuntimeContext"]
    B --> C["Memory Buffers"]
    B --> D["DNNL Primitives"]
    B --> E["Performance Counters"]
    B --> F["TBB Flow Graph"]
    
    G["CPU_ExternalFunction"] --> H["make_call_frame()"]
    H --> A
    
    I["Compiled Function"] --> J["EntryPoint"]
    J --> K["m_compiled_function()"]
    K --> L["Runtime Execution"]
    
    A --> M["Thread Pool Management"]
    M --> N["Context Allocation"]
    N --> O["Execution Synchronization"]
```

The runtime context (`CPURuntimeContext`) manages:

- **Memory Buffers**: Temporary storage for intermediate computations
- **Primitive Caching**: Reuse of compiled DNNL primitives
- **Performance Tracking**: Operation-level timing and profiling
- **Threading**: TBB-based parallel execution coordination
- **State Management**: Persistent state across function calls

Sources: [src/ngraph/runtime/cpu/cpu_runtime_context.hpp:65-104](), [src/ngraph/runtime/cpu/cpu_call_frame.hpp:55-115](), [src/ngraph/runtime/cpu/cpu_call_frame.cpp:31-307]()

## Backend Property System

Backends expose their capabilities through a property system that allows the framework to query supported features and operations.

| Property | Description | Backend Support |
|----------|-------------|-----------------|
| `memory_attach` | Can create tensors with user memory | CPU |
| `dynamic_tensors` | Supports dynamic tensor shapes | Interpreter |
| `performance_counters` | Provides execution timing | CPU, Interpreter |

The property system enables:

- **Feature Detection**: Determine backend capabilities at runtime
- **Fallback Strategies**: Use alternative backends when features are unavailable
- **Optimization Hints**: Guide compilation decisions based on backend strengths

Sources: [src/ngraph/runtime/backend.hpp:132-141](), [src/ngraph/runtime/cpu/cpu_backend.cpp:154-167](), [src/ngraph/runtime/interpreter/int_backend.hpp:69-69]()

---

# Page: CPU Backend

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/runtime/cpu/CMakeLists.txt](src/ngraph/runtime/cpu/CMakeLists.txt)
- [src/ngraph/runtime/cpu/cpu_emitter.cpp](src/ngraph/runtime/cpu/cpu_emitter.cpp)
- [src/ngraph/runtime/cpu/cpu_external_function.cpp](src/ngraph/runtime/cpu/cpu_external_function.cpp)
- [src/ngraph/runtime/cpu/cpu_external_function.hpp](src/ngraph/runtime/cpu/cpu_external_function.hpp)
- [src/ngraph/runtime/cpu/pass/cpu_assignment.cpp](src/ngraph/runtime/cpu/pass/cpu_assignment.cpp)
- [src/ngraph/runtime/cpu/pass/cpu_fusion.cpp](src/ngraph/runtime/cpu/pass/cpu_fusion.cpp)
- [src/ngraph/runtime/cpu/pass/cpu_fusion.hpp](src/ngraph/runtime/cpu/pass/cpu_fusion.hpp)
- [src/ngraph/runtime/cpu/pass/cpu_layout.cpp](src/ngraph/runtime/cpu/pass/cpu_layout.cpp)
- [test/cpu_fusion.cpp](test/cpu_fusion.cpp)

</details>



## Purpose and Scope

The CPU Backend is nGraph's execution engine for running computational graphs on CPU hardware. It provides compilation, optimization, and execution capabilities that transform high-level graph representations into efficient CPU code. The backend supports both direct execution mode and dynamic code generation with JIT compilation, integrating heavily with Intel's Deep Neural Network Library (DNNL) for optimized kernel implementations.

For information about the general backend architecture and interface, see [Backend Architecture](#5.1). For details about code generation infrastructure, see [Code Generation System](#5.3). For the reference interpreter backend, see [Interpreter Backend](#5.4).

## Architecture Overview

The CPU backend follows a multi-stage compilation pipeline that transforms nGraph functions into executable code:

```mermaid
graph TB
    subgraph "Input Layer"
        FUNC["ngraph::Function"]
        CONFIG["ngraph::pass::PassConfig"]
    end
    
    subgraph "CPU Backend Core"
        EXTFUNC["CPU_ExternalFunction"]
        CALLFRAME["CPU_CallFrame"] 
        EXECUTABLE["CPU_Executable"]
    end
    
    subgraph "Compilation Pipeline"
        PASSES["Optimization Passes"]
        ASSIGNMENT["cpu::pass::CPUAssignment"]
        LAYOUT["cpu::pass::CPULayout"]
        FUSION["cpu::pass::CPUFusion"]
        CODEGEN["Code Generation"]
    end
    
    subgraph "Execution Engines"
        DIRECT["Direct Execution"]
        JIT["JIT Compilation"]
        DNNL["DNNL Kernels"]
    end
    
    subgraph "Code Emission"
        EMITTER["CPU_Emitter"]
        BUILDER["CPU_Builder"]
        KERNELS["CPU Kernels"]
    end
    
    FUNC --> EXTFUNC
    CONFIG --> EXTFUNC
    EXTFUNC --> PASSES
    PASSES --> ASSIGNMENT
    ASSIGNMENT --> LAYOUT  
    LAYOUT --> FUSION
    FUSION --> CODEGEN
    
    CODEGEN --> DIRECT
    CODEGEN --> JIT
    CODEGEN --> DNNL
    
    EXTFUNC --> CALLFRAME
    CALLFRAME --> EXECUTABLE
    
    EMITTER --> KERNELS
    BUILDER --> KERNELS
    DNNL --> KERNELS
```

Sources: [src/ngraph/runtime/cpu/cpu_external_function.hpp:112-331](), [src/ngraph/runtime/cpu/cpu_external_function.cpp:241-259]()

## Key Components

### CPU_ExternalFunction

The `CPU_ExternalFunction` class serves as the main compilation and execution coordinator for the CPU backend:

```mermaid
graph LR
    subgraph "CPU_ExternalFunction"
        CTOR["CPU_ExternalFunction()"]
        BUILD["build()"]
        COMPILE["compile()"]
        CALLFRAME_FACTORY["make_call_frame()"]
    end
    
    subgraph "Internal State"
        FUNCTION["m_function"]
        EMITTER["m_dnnl_emitter"]
        COMPILER["m_compiler"]
        ENGINE["m_execution_engine"]
        FUNCTORS["functors"]
    end
    
    subgraph "Execution Modes"
        DIRECT_MODE["m_direct_execution"]
        CODEGEN_MODE["EXECUTION_MODE::CODEGEN"]
    end
    
    CTOR --> FUNCTION
    BUILD --> EMITTER
    COMPILE --> COMPILER
    COMPILE --> ENGINE
    CALLFRAME_FACTORY --> FUNCTORS
    
    DIRECT_MODE --> BUILD
    CODEGEN_MODE --> COMPILE
```

The class manages two execution modes:
- **Direct Execution**: Uses pre-built kernel functors without code generation
- **Code Generation**: Dynamically generates and compiles C++ code using LLVM

Sources: [src/ngraph/runtime/cpu/cpu_external_function.hpp:112-122](), [src/ngraph/runtime/cpu/cpu_external_function.cpp:241-259]()

### Optimization Pass System

The CPU backend implements a comprehensive optimization pipeline through specialized passes:

| Pass Class | Purpose | Key Methods |
|------------|---------|-------------|
| `CPUAssignment` | Assigns operations to DNNL or native kernels | `ASSIGN_DECL` templates |
| `CPULayout` | Optimizes tensor layouts for DNNL compatibility | `ConvolutionLayout`, `InnerProductLayout` |
| `CPUFusion` | Fuses operations for better performance | `construct_matmul`, `construct_conv_bias` |
| `CPUPostLayoutOptimizations` | Post-layout cleanup and weight fusion | Weight sharing optimization |

Sources: [src/ngraph/runtime/cpu/pass/cpu_assignment.cpp:79-99](), [src/ngraph/runtime/cpu/pass/cpu_layout.cpp:325-453](), [src/ngraph/runtime/cpu/pass/cpu_fusion.cpp:140-184]()

### Code Generation and Emission

The CPU backend uses two primary code generation strategies:

```mermaid
graph TB
    subgraph "Code Generation Path"
        NODE["ngraph::Node"]
        DISPATCHER["OpMap dispatcher"]
        EMITTER_FUNC["CPU_Emitter::emit<T>()"]
        CODEGEN["CodeWriter"]
        COMPILATION["Dynamic Compilation"]
    end
    
    subgraph "Direct Execution Path"
        BUILDER["CPU_Builder"]
        FUNCTOR["CPUKernelFunctor"]
        RUNTIME["Runtime Execution"]
    end
    
    NODE --> DISPATCHER
    DISPATCHER --> EMITTER_FUNC
    EMITTER_FUNC --> CODEGEN
    CODEGEN --> COMPILATION
    
    NODE --> BUILDER  
    BUILDER --> FUNCTOR
    FUNCTOR --> RUNTIME
```

The `OpMap dispatcher` maps operation types to emission functions using `std::type_index`:

Sources: [src/ngraph/runtime/cpu/cpu_external_function.cpp:313-470](), [src/ngraph/runtime/cpu/cpu_emitter.cpp:244-276]()

## Compilation Pipeline

### Common Pass Registration

The compilation process begins with registering common optimization passes:

```mermaid
graph TD
    COMMON["register_common_passes()"] --> ALGEBRAIC["AlgebraicSimplification"]
    COMMON --> CSE["CommonSubexpressionElimination"] 
    COMMON --> CONSTANT["ConstantFolding"]
    COMMON --> RESHAPE["ReshapeElimination"]
    
    ALGEBRAIC --> CPU_ASSIGN["CPUAssignment"]
    CSE --> CPU_ASSIGN
    CONSTANT --> CPU_ASSIGN
    RESHAPE --> CPU_ASSIGN
    
    CPU_ASSIGN --> CPU_LAYOUT["CPULayout"]
    CPU_LAYOUT --> CPU_FUSION["CPUFusion"]
    CPU_FUSION --> MEMORY["CPUMemoryAssignment"]
```

Sources: [src/ngraph/runtime/cpu/cpu_external_function.cpp:509-524]()

### DNNL Primitive Building

For operations that can use DNNL kernels, the backend builds optimized primitives:

```mermaid
graph LR
    subgraph "DNNL Integration"
        PRIMITIVE_BUILD["DNNLPrimitiveBuildPass"]
        EMITTER_DNNL["DNNLEmitter"]
        MEMORY_DESC["memory::desc"]
        PRIMITIVE["dnnl::primitive"]
    end
    
    subgraph "Layout Conversion" 
        INPUT_LAYOUT["Input Layout"]
        CONVERT["ConvertLayout"]
        DNNL_LAYOUT["DNNL Layout"]
    end
    
    PRIMITIVE_BUILD --> EMITTER_DNNL
    EMITTER_DNNL --> MEMORY_DESC
    MEMORY_DESC --> PRIMITIVE
    
    INPUT_LAYOUT --> CONVERT
    CONVERT --> DNNL_LAYOUT
    DNNL_LAYOUT --> PRIMITIVE
```

Sources: [src/ngraph/runtime/cpu/cpu_external_function.cpp:512-514](), [src/ngraph/runtime/cpu/pass/cpu_layout.cpp:78-157]()

## Operation Fusion and Optimization

### Fusion Pass Categories

The CPU backend implements multiple categories of fusion optimizations:

```mermaid
graph TB
    subgraph "Regular Fusions"
        MATMUL["MatMul + Bias → MatmulBias"]
        CONV_BIAS["Conv + Bias → ConvolutionBias"]
        CONV_RELU["Conv + ReLU → ConvolutionRelu"]
        BATCH_NORM["BatchNorm + ReLU → BatchNormRelu"]
    end
    
    subgraph "Differentiable Fusions"
        SIGMOID_MUL["Sigmoid + Multiply → SigmoidMultiply"]
        CONV_BIAS_DIFF["Convolution Bias (Differentiable)"]
    end
    
    subgraph "Quantization Fusions"
        QCONV_RELU["QuantizedConv + ReLU"]
        QMATMUL["Quantized MatMul"]
        DQ_Q["Dequantize + Quantize"]
    end
```

### MatMul Bias Fusion Example

The MatMul bias fusion demonstrates the pattern matching approach:

```cpp
// Pattern: Dot + Broadcast(bias) + Add → MatmulBias
auto callback = [W, x](pattern::Matcher& m) {
    auto mmb = std::make_shared<ngraph::op::MatmulBias>(
        pvm[W], pvm[x], m_bias, 
        m_matmul->get_a_shape(), m_matmul->get_b_shape(),
        m_matmul->get_is_a_transposed(), m_matmul->get_is_b_transposed(),
        m_broadcast->get_broadcast_axes());
    m.get_match_value().replace(mmb->output(0));
    return true;
};
```

Sources: [src/ngraph/runtime/cpu/pass/cpu_fusion.cpp:140-184](), [src/ngraph/runtime/cpu/pass/cpu_fusion.hpp:53-126]()

## Memory Management and Layout Optimization

### Tensor Layout Optimization

The CPU backend optimizes tensor layouts for efficient memory access and DNNL compatibility:

```mermaid
graph TB
    subgraph "Layout Optimization Process"
        NATIVE["Native Layout"]
        DNNL_CHECK{"DNNL Compatible?"}
        CONVERT_IN["Insert Input Conversions"]
        DNNL_LAYOUT["Optimized DNNL Layout"]
        CONVERT_OUT["Output Layout Assignment"]
    end
    
    subgraph "Layout Descriptor"
        DESCRIPTOR["LayoutDescriptor"]
        MD["memory::desc"]
        STRIDES["Strides"]
        FORMAT["Format Tags"]
    end
    
    NATIVE --> DNNL_CHECK
    DNNL_CHECK -->|No| CONVERT_IN
    DNNL_CHECK -->|Yes| DNNL_LAYOUT
    CONVERT_IN --> DNNL_LAYOUT
    DNNL_LAYOUT --> CONVERT_OUT
    
    DESCRIPTOR --> MD
    MD --> STRIDES  
    STRIDES --> FORMAT
```

### Memory Buffer Management

The backend manages memory through a sophisticated buffer allocation system:

| Buffer Type | Role | Management |
|-------------|------|------------|
| INPUT | Function parameters | External allocation |
| OUTPUT | Function results | External allocation |
| CONSTANT | Constant tensors | Static allocation |
| INTERMEDIATE | Temporary values | Pool allocation |

Sources: [src/ngraph/runtime/cpu/pass/cpu_layout.cpp:177-261](), [src/ngraph/runtime/cpu/cpu_external_function.hpp:290-318]()

## Code Generation and Execution

### Dynamic Code Generation Pipeline

When code generation is enabled, the CPU backend generates optimized C++ code:

```mermaid
graph LR
    subgraph "Code Generation"
        WRITER["CodeWriter"]
        HEADERS["Header Includes"]
        CONSTANTS["Constant Declarations"]
        FUNCTION_CODE["Function Body"]
        COMPILATION["C++ Compilation"]
    end
    
    subgraph "Runtime Context"
        CTX_STRUCT["CPURuntimeContextCG"]
        DNNL_PRIMITIVES["dnnl_primitives"]
        MEMORY_BUFFERS["memory_buffers"]
        WORKSPACE["scratchpad_buffer"]
    end
    
    WRITER --> HEADERS
    HEADERS --> CONSTANTS
    CONSTANTS --> FUNCTION_CODE
    FUNCTION_CODE --> COMPILATION
    
    COMPILATION --> CTX_STRUCT
    CTX_STRUCT --> DNNL_PRIMITIVES
    CTX_STRUCT --> MEMORY_BUFFERS
    CTX_STRUCT --> WORKSPACE
```

### Entry Point Generation

The generated code creates a callable entry point with the signature:
```cpp
void function_name(void** inputs, void** outputs, 
                   cpu::CPURuntimeContext* ctx, 
                   CPURuntimeContextCG* cg_ctx)
```

Sources: [src/ngraph/runtime/cpu/cpu_external_function.cpp:533-795](), [src/ngraph/runtime/cpu/cpu_emitter.cpp:244-276]()

## Performance Optimizations

### Kernel Selection Strategy

The CPU backend implements a multi-tier kernel selection strategy:

1. **DNNL Kernels**: Highly optimized for supported operations
2. **Eigen Kernels**: Vectorized implementations for mathematical operations  
3. **Reference Kernels**: Fallback implementations for correctness

### Threading and Parallelization

The backend supports multiple parallelization strategies:

- **OpenMP**: Parallel loops for element-wise operations
- **Intel TBB**: Task-based parallelism when enabled
- **DNNL Threading**: Internal threading within DNNL primitives

```mermaid
graph TB
    subgraph "Threading Options"
        OPENMP["OpenMP Parallel Loops"]
        TBB["Intel TBB Flow Graph"]
        DNNL_THREAD["DNNL Internal Threading"]
    end
    
    subgraph "Configuration"
        ENV_TBB["NGRAPH_CPU_USE_TBB"]
        ENV_REF["NGRAPH_CPU_USE_REF_KERNELS"]
        OPENMP_FLAGS["OpenMP_CXX_FLAGS"]
    end
    
    ENV_TBB --> TBB
    ENV_REF --> OPENMP
    OPENMP_FLAGS --> OPENMP
```

Sources: [src/ngraph/runtime/cpu/CMakeLists.txt:202-217](), [src/ngraph/runtime/cpu/cpu_external_function.cpp:245-247](), [src/ngraph/runtime/cpu/cpu_emitter.cpp:141]()

---

# Page: Code Generation System

# Code Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/codegen/compiler.cpp](src/ngraph/codegen/compiler.cpp)
- [src/ngraph/codegen/compiler.hpp](src/ngraph/codegen/compiler.hpp)
- [src/ngraph/codegen/execution_engine.cpp](src/ngraph/codegen/execution_engine.cpp)
- [src/ngraph/file_util.cpp](src/ngraph/file_util.cpp)
- [src/ngraph/file_util.hpp](src/ngraph/file_util.hpp)
- [src/ngraph/runtime/cpu/cpu_kernels.hpp](src/ngraph/runtime/cpu/cpu_kernels.hpp)

</details>



## Purpose and Scope

The Code Generation System provides dynamic C++ code compilation capabilities for nGraph, enabling Just-In-Time (JIT) compilation of computational graph operations into optimized machine code. This system uses LLVM and Clang to compile generated C++ source code at runtime, allowing nGraph to produce highly optimized backend implementations without requiring pre-compiled libraries.

For information about the CPU backend that uses this code generation system, see [CPU Backend](#5.2). For details about the overall backend architecture, see [Backend Architecture](#5.1).

## System Architecture

The code generation system consists of several key components that work together to transform C++ source code into executable machine code:

### Core Code Generation Architecture

```mermaid
graph TB
    subgraph "Source Input"
        CPP_SRC["C++ Source Code"]
        PCH_SRC["Precompiled Header Source"]
        HEADERS["Header Search Paths"]
    end
    
    subgraph "Compiler Frontend"
        COMPILER["ngraph::codegen::Compiler"]
        COMPILER_CORE["ngraph::codegen::CompilerCore"]
        CLANG_INSTANCE["clang::CompilerInstance"]
    end
    
    subgraph "Clang/LLVM Pipeline"
        CLANG_ACTION["clang::CodeGenAction"]
        LLVM_MODULE["llvm::Module"]
        PCH_GEN["PCH Generation"]
    end
    
    subgraph "Execution Engine"
        NGRAPH_MODULE["ngraph::codegen::Module"]
        EXEC_ENGINE["ngraph::codegen::ExecutionEngine"]
        JIT_FUNCS["JIT Compiled Functions"]
    end
    
    CPP_SRC --> COMPILER
    PCH_SRC --> COMPILER
    HEADERS --> COMPILER
    
    COMPILER --> COMPILER_CORE
    COMPILER_CORE --> CLANG_INSTANCE
    CLANG_INSTANCE --> CLANG_ACTION
    
    CLANG_ACTION --> LLVM_MODULE
    PCH_SRC --> PCH_GEN
    
    LLVM_MODULE --> NGRAPH_MODULE
    NGRAPH_MODULE --> EXEC_ENGINE
    EXEC_ENGINE --> JIT_FUNCS
    
    PCH_GEN --> COMPILER_CORE
```

Sources: [src/ngraph/codegen/compiler.hpp:55-108](), [src/ngraph/codegen/compiler.cpp:100-152](), [src/ngraph/codegen/execution_engine.cpp:24-91]()

### Compilation Process Flow

```mermaid
graph LR
    subgraph "Input Processing"
        SRC_CODE["Source Code String"]
        CONFIG["Compiler Configuration"]
        SEARCH_PATHS["Header Search Paths"]
    end
    
    subgraph "Clang Frontend Processing"
        MEMORY_BUFFER["llvm::MemoryBuffer"]
        PREPROCESSOR["Clang Preprocessor"]
        PARSER["Clang Parser"]
        SEMA["Semantic Analysis"]
    end
    
    subgraph "Code Generation"
        EMIT_LLVM["EmitLLVMOnlyAction"]
        LLVM_IR["LLVM IR Module"]
        OPTIMIZATION["LLVM Optimization"]
    end
    
    subgraph "JIT Execution"
        ENGINE_BUILDER["llvm::EngineBuilder"]
        MCJIT["LLVM MCJIT"]
        FUNC_PTR["Function Pointers"]
    end
    
    SRC_CODE --> MEMORY_BUFFER
    CONFIG --> PREPROCESSOR
    SEARCH_PATHS --> PREPROCESSOR
    
    MEMORY_BUFFER --> PREPROCESSOR
    PREPROCESSOR --> PARSER
    PARSER --> SEMA
    
    SEMA --> EMIT_LLVM
    EMIT_LLVM --> LLVM_IR
    LLVM_IR --> OPTIMIZATION
    
    OPTIMIZATION --> ENGINE_BUILDER
    ENGINE_BUILDER --> MCJIT
    MCJIT --> FUNC_PTR
```

Sources: [src/ngraph/codegen/compiler.cpp:329-390](), [src/ngraph/codegen/execution_engine.cpp:37-63]()

## Core Components

### Compiler Class

The `ngraph::codegen::Compiler` class provides the main interface for code compilation:

| Method | Purpose |
|--------|---------|
| `compile(const std::string& source)` | Compiles C++ source code to LLVM module |
| `set_precompiled_header_source()` | Sets PCH source for faster compilation |
| `add_header_search_path()` | Adds directories to header search path |

The compiler maintains a shared `CompilerCore` instance for efficient resource management and PCH reuse.

Sources: [src/ngraph/codegen/compiler.hpp:55-70](), [src/ngraph/codegen/compiler.cpp:112-152]()

### CompilerCore Class

The `ngraph::codegen::CompilerCore` handles the low-level Clang/LLVM integration:

| Component | Description |
|-----------|-------------|
| `clang::CompilerInstance` | Main Clang compiler interface |
| `m_debuginfo_enabled` | Controls debug information generation |
| `m_enable_diag_output` | Controls diagnostic output |
| `m_enable_pass_report` | Controls optimization pass reporting |

The core initializes Clang with C++14 support, aggressive optimization, and platform-specific target features.

Sources: [src/ngraph/codegen/compiler.hpp:72-108](), [src/ngraph/codegen/compiler.cpp:162-276]()

### Module and ExecutionEngine

The compiled code is managed through two key classes:

- `ngraph::codegen::Module`: Wraps `llvm::Module` and provides ownership transfer
- `ngraph::codegen::ExecutionEngine`: Manages JIT compilation and function execution

```mermaid
graph TB
    subgraph "Module Management"
        CPP_COMPILE["compile()"]
        LLVM_MOD["llvm::Module"]
        NGRAPH_MOD["ngraph::codegen::Module"]
    end
    
    subgraph "Execution Engine Setup"
        ADD_MODULE["add_module()"]
        ENGINE_BUILD["llvm::EngineBuilder"]
        MCJIT_CONFIG["MCJIT Configuration"]
    end
    
    subgraph "Function Access"
        FINALIZE["finalize()"]
        GET_PTR["get_pointer_to_named_function()"]
        FUNC_CALL["Function Execution"]
    end
    
    CPP_COMPILE --> LLVM_MOD
    LLVM_MOD --> NGRAPH_MOD
    NGRAPH_MOD --> ADD_MODULE
    
    ADD_MODULE --> ENGINE_BUILD
    ENGINE_BUILD --> MCJIT_CONFIG
    
    MCJIT_CONFIG --> FINALIZE
    FINALIZE --> GET_PTR
    GET_PTR --> FUNC_CALL
```

Sources: [src/ngraph/codegen/compiler.hpp:44-53](), [src/ngraph/codegen/execution_engine.cpp:24-91]()

## Header Management System

### Search Path Configuration

The system automatically configures header search paths for various dependencies:

| Path Type | Purpose | Configuration |
|-----------|---------|---------------|
| System Headers | Standard C++ headers | Platform-specific detection |
| Eigen Headers | Linear algebra library | `EIGEN_HEADERS_PATH` |
| DNNL Headers | Deep learning primitives | `DNNL_HEADERS_PATH` |
| TBB Headers | Threading building blocks | `TBB_HEADERS_PATH` |
| nGraph Headers | Internal headers | `NGRAPH_HEADERS_PATH` |

The `configure_search_path()` method handles platform differences between Linux, macOS, and Windows.

Sources: [src/ngraph/codegen/compiler.cpp:423-571]()

### Precompiled Headers (PCH)

The system supports PCH for faster compilation:

1. **PCH Generation**: Creates binary PCH files from header source using `GeneratePCHAction`
2. **PCH Reuse**: Caches PCH files per header source for multiple compilations
3. **Automatic Cleanup**: Removes temporary PCH files on program exit

Sources: [src/ngraph/codegen/compiler.cpp:392-421](), [src/ngraph/codegen/compiler.cpp:85-98]()

### Built-in Header Resources

On some platforms, the system embeds headers directly in the binary:

```cpp
#ifdef USE_BUILTIN
load_headers_from_resource();
#endif
```

This ensures availability of essential headers without external dependencies.

Sources: [src/ngraph/codegen/compiler.cpp:425-427](), [src/ngraph/codegen/compiler.cpp:573-603]()

## Platform-Specific Handling

### Linux Toolchain Detection

The system includes sophisticated logic for finding appropriate C++ toolchains on Linux:

```mermaid
graph TB
    subgraph "Toolchain Detection"
        DEVTOOLSET["find_rh_devtoolset_path()"]
        HEADER_VER["find_header_version()"]
        GPP_SEARCH["G++ Version Search"]
    end
    
    subgraph "Path Construction"
        USR_PREFIX["/usr or /opt/rh/devtoolset-X/root/usr"]
        CPP_HEADERS["/usr/include/c++/VERSION"]
        OS_SPECIFIC["x86_64-*-linux paths"]
    end
    
    subgraph "Final Paths"
        STD_HEADERS["Standard C++ Headers"]
        BACKWARD["Backward Compatibility"]
        BUILTIN["Clang Built-in Headers"]
    end
    
    DEVTOOLSET --> USR_PREFIX
    HEADER_VER --> CPP_HEADERS
    GPP_SEARCH --> CPP_HEADERS
    
    USR_PREFIX --> STD_HEADERS
    CPP_HEADERS --> STD_HEADERS
    OS_SPECIFIC --> STD_HEADERS
    
    STD_HEADERS --> BACKWARD
    BACKWARD --> BUILTIN
```

Sources: [src/ngraph/codegen/compiler.cpp:708-725](), [src/ngraph/codegen/compiler.cpp:646-684](), [src/ngraph/codegen/compiler.cpp:686-706]()

### Compiler Options

The system configures Clang with specific options for nGraph:

| Option Category | Settings |
|-----------------|----------|
| Language | C++14, exceptions, RTTI enabled |
| Optimization | Level 3, vectorization enabled |
| Inlining | Very high thresholds (1M) for Eigen |
| Target | Host CPU with native features |
| Threading | OpenMP support, TBB integration |

Sources: [src/ngraph/codegen/compiler.cpp:238-276]()

## Environment Controls

The system supports several environment variables for debugging and configuration:

| Variable | Purpose |
|----------|---------|
| `NGRAPH_CODEGEN_DUMP_SOURCE` | Dumps generated C++ source |
| `NGRAPH_COMPILER_DEBUGINFO_ENABLE` | Enables debug information |
| `NGRAPH_COMPILER_DIAG_ENABLE` | Enables diagnostic output |
| `NGRAPH_COMPILER_REPORT_ENABLE` | Enables optimization reports |

Sources: [src/ngraph/codegen/compiler.cpp:135-138](), [src/ngraph/codegen/compiler.cpp:163-165]()

## Integration with CPU Backend

The code generation system is primarily used by the CPU backend to generate optimized kernels. Generated code typically includes:

- Element-wise operations using vectorized loops
- BLAS calls for matrix operations
- Custom kernels for specialized operations
- Memory management and tensor layout transformations

For details on how the CPU backend uses this system, see [CPU Backend](#5.2).

Sources: [src/ngraph/runtime/cpu/cpu_kernels.hpp:144-304]()

---

# Page: Interpreter Backend

# Interpreter Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/ngraph/CMakeLists.txt](src/ngraph/CMakeLists.txt)
- [src/ngraph/ngraph.hpp](src/ngraph/ngraph.hpp)
- [src/ngraph/ops.hpp](src/ngraph/ops.hpp)
- [src/ngraph/runtime/interpreter/int_executable.cpp](src/ngraph/runtime/interpreter/int_executable.cpp)
- [src/ngraph/runtime/interpreter/int_executable.hpp](src/ngraph/runtime/interpreter/int_executable.hpp)
- [src/ngraph/serializer.cpp](src/ngraph/serializer.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/op_is.cpp](test/op_is.cpp)

</details>



## Purpose and Scope

The Interpreter Backend provides a reference implementation for executing nGraph computational graphs. It serves as a validation and testing backend that directly interprets operations without compilation or code generation. This backend is primarily used for correctness verification, debugging, and as a baseline reference for other backend implementations.

For information about the overall backend architecture and interface, see [Backend Architecture](#5.1). For details about code generation backends, see [Code Generation System](#5.3) and [CPU Backend](#5.2).

## Architecture Overview

The Interpreter Backend implements the abstract backend interface through direct operation-by-operation execution. Unlike compilation-based backends, it interprets the computational graph at runtime by dispatching each operation to reference implementation functions.

### Core Components

```mermaid
graph TB
    subgraph "Interpreter Backend"
        INTBackend["INTBackend<br/>(Backend Implementation)"]
        INTExecutable["INTExecutable<br/>(Executable Implementation)"]
        OpEngine["op_engine<br/>(Operation Dispatcher)"]
        RefOps["Reference Operations<br/>(runtime/reference/)"]
    end
    
    subgraph "Backend Interface"
        Backend["Backend<br/>(Abstract Interface)"]
        Executable["Executable<br/>(Abstract Interface)"]
    end
    
    subgraph "Tensor Management"
        HostTensor["HostTensor<br/>(Tensor Implementation)"]
        AlignedBuffer["AlignedBuffer<br/>(Memory Management)"]
    end
    
    Backend --> INTBackend
    Executable --> INTExecutable
    INTBackend --> INTExecutable
    INTExecutable --> OpEngine
    OpEngine --> RefOps
    INTExecutable --> HostTensor
    HostTensor --> AlignedBuffer
```

**Sources:** [src/ngraph/runtime/interpreter/int_executable.hpp:157-158](), [src/ngraph/runtime/interpreter/int_executable.cpp:63-105]()

### Key Classes and Their Roles

| Class | Purpose | Location |
|-------|---------|----------|
| `INTBackend` | Backend factory and management | Referenced in test files |
| `INTExecutable` | Main execution engine | [src/ngraph/runtime/interpreter/int_executable.hpp:157]() |
| `OP_TYPEID` | Operation type enumeration | [src/ngraph/runtime/interpreter/int_executable.hpp:146-152]() |
| `HostTensor` | Host memory tensor implementation | [src/ngraph/runtime/interpreter/int_executable.hpp:188]() |

**Sources:** [src/ngraph/runtime/interpreter/int_executable.hpp:157-288](), [src/ngraph/runtime/interpreter/int_executable.cpp:40-61]()

## Operation Dispatch Mechanism

The Interpreter Backend uses a type-based dispatch system to route operations to their reference implementations. This system maps nGraph operation types to execution code through a centralized enumeration.

### Operation Type Identification

```mermaid
graph LR
    Node["Node<br/>(Operation Instance)"] --> TypeInfo["get_type_info()<br/>(NodeTypeInfo)"]
    TypeInfo --> TypeMap["type_info_map<br/>(Static Map)"]
    TypeMap --> OpTypeId["OP_TYPEID<br/>(Enumeration)"]
    OpTypeId --> Dispatcher["op_engine<br/>(Template Function)"]
    Dispatcher --> RefImpl["Reference Implementation<br/>(runtime/reference/)"]
```

The `get_typeid` function maps operation type information to enumerated values:

**Sources:** [src/ngraph/runtime/interpreter/int_executable.cpp:40-61](), [src/ngraph/runtime/interpreter/int_executable.hpp:146-152]()

### Operation Execution Pipeline

The execution pipeline dispatches operations based on their element types and operation types:

```mermaid
graph TB
    GenerateCalls["generate_calls()<br/>(Type Dispatch)"] --> ElementType["Element Type Switch<br/>(f32, i32, etc.)"]
    ElementType --> OpEngine["op_engine<T><br/>(Templated Dispatcher)"]
    OpEngine --> TypeSwitch["OP_TYPEID Switch<br/>(Operation Type)"]
    TypeSwitch --> RefCall["Reference Implementation<br/>(Specific Operation)"]
    
    subgraph "Example Operations"
        AbsV0["OP_TYPEID::Abs_v0"]
        AddV1["OP_TYPEID::Add_v1"]
        ConvV0["OP_TYPEID::Convolution_v0"]
    end
    
    TypeSwitch --> AbsV0
    TypeSwitch --> AddV1
    TypeSwitch --> ConvV0
```

**Sources:** [src/ngraph/runtime/interpreter/int_executable.cpp:251-278](), [src/ngraph/runtime/interpreter/int_executable.hpp:298-311]()

## Execution Model

The Interpreter Backend follows a direct execution model where operations are executed sequentially in topological order without prior compilation.

### Execution Flow

```mermaid
graph TB
    Call["call()<br/>(Main Entry Point)"] --> InputMapping["Input Tensor Mapping<br/>(Parameters to HostTensors)"]
    InputMapping --> OutputMapping["Output Tensor Mapping<br/>(Results to HostTensors)"]
    OutputMapping --> NodeIteration["Node Iteration<br/>(Topological Order)"]
    
    NodeIteration --> OpInputs["Collect Operation Inputs<br/>(From Tensor Map)"]
    OpInputs --> OpOutputs["Prepare Operation Outputs<br/>(Create or Reuse)"]
    OpOutputs --> TypeDetection["Determine Element Type<br/>(Operation-Specific Logic)"]
    TypeDetection --> GenerateCalls["generate_calls()<br/>(Execute Operation)"]
    GenerateCalls --> UpdateMap["Update Tensor Map<br/>(Store Results)"]
    UpdateMap --> NextNode["Next Node"]
    NextNode --> OpInputs
    
    GenerateCalls --> NanCheck["NaN Check<br/>(Optional)"]
    GenerateCalls --> PerfCounter["Performance Counter<br/>(Optional)"]
```

**Sources:** [src/ngraph/runtime/interpreter/int_executable.cpp:119-249]()

### Tensor Management

The interpreter uses `HostTensor` objects to manage data throughout execution:

| Tensor Operation | Implementation | Purpose |
|------------------|----------------|---------|
| Input Mapping | `tensor_map.insert({tensor, func_inputs[input_count++]})` | Map function parameters to input tensors |
| Output Creation | `make_shared<runtime::HostTensor>(type, shape, name)` | Create output tensors as needed |
| Data Access | `tensor->get_data_ptr<T>()` | Access raw tensor data for operations |

**Sources:** [src/ngraph/runtime/interpreter/int_executable.cpp:145-206]()

## Integration with nGraph System

### Compilation Pipeline Integration

The Interpreter Backend integrates with nGraph's pass system to prepare graphs for execution:

```mermaid
graph LR
    Function["Function<br/>(Input Graph)"] --> PassManager["pass::Manager<br/>(Optimization Pipeline)"]
    PassManager --> LikeReplacement["LikeReplacement<br/>(Pass)"]
    LikeReplacement --> FusedOpDecomposition["FusedOpDecomposition<br/>(Pass)"]
    FusedOpDecomposition --> ConvertOpset["ConvertOpset3To1,<br/>ConvertOpset1To0<br/>(Downgrade Passes)"]
    ConvertOpset --> Liveness["Liveness<br/>(Memory Analysis)"]
    Liveness --> OrderedOps["Ordered Operations<br/>(Execution Ready)"]
```

**Sources:** [src/ngraph/runtime/interpreter/int_executable.cpp:90-104]()

### Backend Manager Registration

The interpreter backend registers with the backend management system to provide execution capabilities:

| Component | Role | Integration Point |
|-----------|------|------------------|
| Backend Manager | Backend discovery and creation | Runtime backend selection |
| Executable Interface | Standardized execution API | Cross-backend compatibility |
| Tensor Interface | Data management abstraction | Memory handling uniformity |

**Sources:** [CMakeLists.txt:138](), [test/CMakeLists.txt:589-592]()

### Development and Testing Support

The Interpreter Backend provides essential development features:

- **NaN Detection**: Optional runtime validation for floating-point operations
- **Performance Counters**: Operation-level timing for performance analysis  
- **Serialization Support**: Save and load executable state for debugging
- **Reference Validation**: Baseline correctness verification for other backends

**Sources:** [src/ngraph/runtime/interpreter/int_executable.cpp:280-283](), [src/ngraph/runtime/interpreter/int_executable.cpp:285-294](), [src/ngraph/runtime/interpreter/int_executable.cpp:345-352]()

---

# Page: MLIR Backend (Experimental)

# MLIR Backend (Experimental)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/contrib/mlir/CMakeLists.txt](src/contrib/mlir/CMakeLists.txt)
- [src/contrib/mlir/backend/backend.hpp](src/contrib/mlir/backend/backend.hpp)
- [src/contrib/mlir/backend/cpu/cpu_backend.cpp](src/contrib/mlir/backend/cpu/cpu_backend.cpp)
- [src/contrib/mlir/backend/cpu/cpu_backend.hpp](src/contrib/mlir/backend/cpu/cpu_backend.hpp)
- [src/contrib/mlir/backend/pass/affine_lowerer.cpp](src/contrib/mlir/backend/pass/affine_lowerer.cpp)
- [src/contrib/mlir/backend/pass/op_lowerers.inc](src/contrib/mlir/backend/pass/op_lowerers.inc)
- [src/contrib/mlir/core/compiler.cpp](src/contrib/mlir/core/compiler.cpp)
- [src/contrib/mlir/core/compiler.hpp](src/contrib/mlir/core/compiler.hpp)
- [src/contrib/mlir/core/ngraph_dialect/dialect.cpp](src/contrib/mlir/core/ngraph_dialect/dialect.cpp)
- [src/contrib/mlir/core/ngraph_dialect/ops.cpp](src/contrib/mlir/core/ngraph_dialect/ops.cpp)
- [src/contrib/mlir/core/ngraph_dialect/ops.hpp](src/contrib/mlir/core/ngraph_dialect/ops.hpp)
- [src/contrib/mlir/core/ngraph_dialect/ops.td](src/contrib/mlir/core/ngraph_dialect/ops.td)
- [src/contrib/mlir/core/ngraph_dialect/type.cpp](src/contrib/mlir/core/ngraph_dialect/type.cpp)
- [src/contrib/mlir/core/ngraph_dialect/type.hpp](src/contrib/mlir/core/ngraph_dialect/type.hpp)
- [src/contrib/mlir/core/ops_supported.inc](src/contrib/mlir/core/ops_supported.inc)
- [src/contrib/mlir/core/pass/mlir_subgraph_extraction.cpp](src/contrib/mlir/core/pass/mlir_subgraph_extraction.cpp)
- [src/contrib/mlir/core/pass/mlir_subgraph_extraction.hpp](src/contrib/mlir/core/pass/mlir_subgraph_extraction.hpp)
- [src/contrib/mlir/core/pass/ng_dialect_builder.cpp](src/contrib/mlir/core/pass/ng_dialect_builder.cpp)
- [src/contrib/mlir/core/pass/ng_dialect_builder.hpp](src/contrib/mlir/core/pass/ng_dialect_builder.hpp)
- [src/contrib/mlir/core/pass/ng_dialect_fused_ops.cpp](src/contrib/mlir/core/pass/ng_dialect_fused_ops.cpp)
- [src/contrib/mlir/core/pass/ng_op_fusion.cpp](src/contrib/mlir/core/pass/ng_op_fusion.cpp)
- [src/contrib/mlir/core/pass/ng_op_fusion.hpp](src/contrib/mlir/core/pass/ng_op_fusion.hpp)
- [src/contrib/mlir/runtime/cpu/callback_utils.hpp](src/contrib/mlir/runtime/cpu/callback_utils.hpp)
- [src/contrib/mlir/runtime/cpu/cpu_callbacks.cpp](src/contrib/mlir/runtime/cpu/cpu_callbacks.cpp)
- [src/contrib/mlir/runtime/cpu/cpu_runtime.cpp](src/contrib/mlir/runtime/cpu/cpu_runtime.cpp)
- [src/contrib/mlir/runtime/cpu/cpu_runtime.hpp](src/contrib/mlir/runtime/cpu/cpu_runtime.hpp)
- [src/contrib/mlir/runtime/runtime.hpp](src/contrib/mlir/runtime/runtime.hpp)
- [src/contrib/mlir/tools/ngraph-opt/CMakeLists.txt](src/contrib/mlir/tools/ngraph-opt/CMakeLists.txt)
- [src/contrib/mlir/tools/ngraph-opt/ngraph_opt.cpp](src/contrib/mlir/tools/ngraph-opt/ngraph_opt.cpp)
- [src/contrib/mlir/utils.cpp](src/contrib/mlir/utils.cpp)
- [test/backend/negative.in.cpp](test/backend/negative.in.cpp)
- [test/mlir/affine_conversion/callback_ops.mlir](test/mlir/affine_conversion/callback_ops.mlir)
- [test/mlir/transforms/op_fusion.mlir](test/mlir/transforms/op_fusion.mlir)

</details>



## Purpose and Scope

The MLIR backend is an experimental compilation pipeline for nGraph that leverages the MLIR (Multi-Level Intermediate Representation) infrastructure to compile and optimize computational graphs. This backend provides an alternative compilation path to the traditional nGraph CPU backend, utilizing MLIR's multi-level optimization capabilities and code generation framework.

This document covers the experimental MLIR backend architecture, compilation pipeline, dialect system, and runtime components. For information about the primary CPU backend implementation, see [CPU Backend](#5.2). For details about the code generation system used by the main backend, see [Code Generation System](#5.3).

## Architecture Overview

The MLIR backend implements a multi-stage compilation pipeline that transforms nGraph computational graphs through several intermediate representations before generating executable code.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "nGraph Frontend"
        FUNC["nGraph::Function"]
        SUBGRAPH["MLIRSubgraphExtractionPass"]
        CK["CompiledKernel Nodes"]
    end
    
    subgraph "MLIR Compilation Pipeline"
        COMPILER["MLIRCompiler"]
        NG_DIALECT["nGraph Dialect"]
        OPT["Dialect Optimizations"]
        AFFINE["Affine Dialect"]
        STD["Standard Dialect"]
        LLVM_DIALECT["LLVM Dialect"]
    end
    
    subgraph "Backend & Runtime"
        CPU_BACKEND["MLIRCPUBackend"]
        RUNTIME["MLIRCPURuntime"]
        ENGINE["MLIR ExecutionEngine"]
    end
    
    FUNC --> SUBGRAPH
    SUBGRAPH --> CK
    CK --> COMPILER
    COMPILER --> NG_DIALECT
    NG_DIALECT --> OPT
    OPT --> AFFINE
    AFFINE --> STD
    STD --> LLVM_DIALECT
    LLVM_DIALECT --> CPU_BACKEND
    CPU_BACKEND --> RUNTIME
    RUNTIME --> ENGINE
```

Sources: [src/contrib/mlir/core/compiler.cpp:125-180](), [src/contrib/mlir/backend/cpu/cpu_backend.cpp:171-201](), [src/contrib/mlir/core/pass/mlir_subgraph_extraction.cpp:82-94]()

### Component Relationships

```mermaid
graph LR
    subgraph "Core Classes"
        MLIRCompiler["MLIRCompiler"]
        MLIRCPUBackend["MLIRCPUBackend"]
        MLIRCPURuntime["MLIRCPURuntime"]
    end
    
    subgraph "Dialect Components"
        NGraphOpsDialect["NGraphOpsDialect"]
        NGTensorType["NGTensorType"]
        NGDialectConversionPass["NgDialectConversionPass"]
    end
    
    subgraph "Lowering Infrastructure"
        DialectLoweringPass["DialectLoweringPass"]
        NGraphTypeConverter["NGraphTypeConverter"]
        AffineOptimizations["Affine Optimizations"]
    end
    
    subgraph "Runtime Components"
        ExecutionEngine["mlir::ExecutionEngine"]
        StaticMemRef["StaticMemRef"]
        MemRefArg["MemRefArg"]
    end
    
    MLIRCompiler --> NGDialectConversionPass
    MLIRCompiler --> NGraphOpsDialect
    MLIRCPUBackend --> DialectLoweringPass
    DialectLoweringPass --> NGraphTypeConverter
    MLIRCPUBackend --> AffineOptimizations
    MLIRCPURuntime --> ExecutionEngine
    MLIRCPURuntime --> StaticMemRef
    MLIRCPURuntime --> MemRefArg
```

Sources: [src/contrib/mlir/core/compiler.hpp:49-82](), [src/contrib/mlir/backend/cpu/cpu_backend.hpp:39-61](), [src/contrib/mlir/runtime/cpu/cpu_runtime.hpp:55-86]()

## Dialect System

The MLIR backend implements a custom nGraph dialect that provides MLIR representations for nGraph operations.

### nGraph Dialect Structure

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `NGraphOpsDialect` | Main dialect class defining the nGraph namespace | [src/contrib/mlir/core/ngraph_dialect/dialect.cpp:32-42]() |
| `NGTensorType` | Tensor type representation with shape and element type | [src/contrib/mlir/core/ngraph_dialect/type.hpp:102-152]() |
| Operation Definitions | TableGen-generated operation classes | [src/contrib/mlir/core/ngraph_dialect/ops.td:1-163]() |
| Type System | Custom integer, float, and boolean types | [src/contrib/mlir/core/ngraph_dialect/type.hpp:37-48]() |

### Supported Operations

The dialect supports a subset of nGraph operations with end-to-end MLIR compilation:

```mermaid
graph TB
    subgraph "Arithmetic Operations"
        ADD["NGAddOp"]
        MUL["NGMulOp"] 
        SUB["NGSubOp"]
        DIV["NGDivOp"]
    end
    
    subgraph "Comparison Operations"
        GREATER["NGGreaterOp"]
        LESS["NGLessOp"]
        EQUAL["NGEqOp"]
        NEQUAL["NGNotEqOp"]
    end
    
    subgraph "Matrix Operations"
        DOT["NGDotOp"]
        MATMUL["NGMatMulOp"]
        GEMM["NGGemmOp"]
    end
    
    subgraph "Neural Network Operations"
        CONV["NGConvolutionOp"]
        CONVBIAS["NGConvBiasOp"]
        AVGPOOL["NGAvgPoolOp"]
        MAXPOOL["NGMaxPoolOp"]
        SOFTMAX["NGSoftMaxOp"]
    end
    
    subgraph "Utility Operations"
        CONCAT["NGConcatOp"]
        GATHER["NGGatherOp"]
        RELU["NGReluOp"]
        ABS["NGAbsOp"]
    end
```

Sources: [src/contrib/mlir/core/ops_supported.inc:6-36](), [src/contrib/mlir/backend/pass/op_lowerers.inc:26-57]()

## Compilation Pipeline

### Subgraph Extraction

The `MLIRSubgraphExtractionPass` identifies maximal subgraphs that can be compiled with MLIR and wraps them in `CompiledKernel` nodes.

```mermaid
flowchart TD
    START["nGraph Function"] --> ANALYSIS["Analyze Op Support"]
    ANALYSIS --> GROUPING["Group Adjacent Supported Ops"]
    GROUPING --> EXTRACTION["Extract Subgraphs"]
    EXTRACTION --> CK_CREATION["Create CompiledKernel Nodes"]
    CK_CREATION --> VALIDATION["Validate Graph Invariants"]
    VALIDATION --> END["Modified Function"]
    
    ANALYSIS -.-> SUPPORTED["is_supported_mlir_op()"]
    GROUPING -.-> ALGORITHM["Topological Traversal Algorithm"]
    EXTRACTION -.-> OUTPUTS["Identify Input/Output Edges"]
```

Sources: [src/contrib/mlir/core/pass/mlir_subgraph_extraction.cpp:144-286](), [src/contrib/mlir/core/pass/mlir_subgraph_extraction.cpp:473-624]()

### Dialect Conversion Pipeline

```mermaid
flowchart LR
    subgraph "Initial Conversion"
        NGRAPH_FUNC["nGraph::Function"]
        NG_DIALECT_PASS["NgDialectConversionPass"]
        NG_DIALECT["nGraph Dialect IR"]
    end
    
    subgraph "Dialect Optimizations"
        FUSED_OPS["NgDialectFusedOpsPass"]
        OP_FUSION["NgOpFusionPass"]
    end
    
    subgraph "Lowering Pipeline"
        AFFINE_LOWER["DialectLoweringPass"]
        AFFINE_DIALECT["Affine Dialect"]
        STD_LOWER["Standard Lowering"]
        LLVM_DIALECT["LLVM Dialect"]
    end
    
    NGRAPH_FUNC --> NG_DIALECT_PASS
    NG_DIALECT_PASS --> NG_DIALECT
    NG_DIALECT --> FUSED_OPS
    FUSED_OPS --> OP_FUSION
    OP_FUSION --> AFFINE_LOWER
    AFFINE_LOWER --> AFFINE_DIALECT
    AFFINE_DIALECT --> STD_LOWER
    STD_LOWER --> LLVM_DIALECT
```

Sources: [src/contrib/mlir/core/compiler.cpp:132-156](), [src/contrib/mlir/backend/cpu/cpu_backend.cpp:176-201]()

## Lowering Infrastructure

### Type Conversion

The `NGraphTypeConverter` transforms nGraph types to MLIR standard types:

| nGraph Type | MLIR Type | Conversion Rule |
|-------------|-----------|-----------------|
| `NGTensorType` | `MemRefType` | Direct shape and element type mapping |
| `NGFloatType` | `mlir::FloatType` | Pass-through (reused as-is) |
| `NGIntegerType` | `mlir::IntegerType` | Width and signedness preservation |
| `NGBoolType` | `mlir::IntegerType` | 8-bit unsigned integer |

Sources: [src/contrib/mlir/backend/pass/affine_lowerer.cpp:232-272]()

### Operation Lowering Patterns

The lowering system uses conversion patterns to transform high-level operations:

```mermaid
graph TB
    subgraph "Conversion Patterns"
        UNARY["Unary Operations"]
        BINARY["Binary Operations"]
        COMPLEX["Complex Operations"]
        CALLBACK["Callback Operations"]
    end
    
    subgraph "Target Dialects"
        AFFINE_LOOPS["Affine Loop Nests"]
        STD_CALLS["Standard Function Calls"]
        DNNL_CALLBACKS["DNNL Library Calls"]
    end
    
    UNARY --> AFFINE_LOOPS
    BINARY --> AFFINE_LOOPS
    COMPLEX --> AFFINE_LOOPS
    CALLBACK --> DNNL_CALLBACKS
    DNNL_CALLBACKS --> STD_CALLS
```

Sources: [src/contrib/mlir/backend/pass/affine_lowerer.cpp:96-111](), [src/contrib/mlir/backend/pass/affine_lowerer.cpp:473-484]()

## Backend Implementation

### CPU Backend Architecture

The `MLIRCPUBackend` implements CPU-specific optimizations and code generation:

```mermaid
flowchart TD
    subgraph "Backend Initialization"
        INIT["MLIRCPUBackend::init()"]
        TARGET_MACHINE["Create TargetMachine"]
        LLVM_INIT["Initialize LLVM Targets"]
    end
    
    subgraph "Code Generation"
        DIALECT_LOWER["lowerNgDialect()"]
        AFFINE_OPT["optimizeAffineDialect()"]
        STD_LOWER["lowerStandardDialect()"]
    end
    
    subgraph "Optimizations"
        LOOP_FUSION["Loop Fusion"]
        LOOP_TILING["Loop Tiling"]
        CANONICALIZATION["Canonicalization"]
    end
    
    INIT --> TARGET_MACHINE
    TARGET_MACHINE --> LLVM_INIT
    DIALECT_LOWER --> AFFINE_OPT
    AFFINE_OPT --> LOOP_FUSION
    AFFINE_OPT --> LOOP_TILING
    AFFINE_OPT --> CANONICALIZATION
    AFFINE_OPT --> STD_LOWER
```

Sources: [src/contrib/mlir/backend/cpu/cpu_backend.cpp:142-169](), [src/contrib/mlir/backend/cpu/cpu_backend.cpp:243-290]()

### Runtime System

The `MLIRCPURuntime` manages execution of compiled MLIR modules:

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| `ExecutionEngine` | JIT compilation and execution | `invoke()` |
| `StaticMemRef` | Memory descriptor for tensors | Memory layout management |
| `MemRefArg` | Runtime tensor arguments | Shape and stride tracking |

```mermaid
sequenceDiagram
    participant Client
    participant MLIRCPURuntime
    participant ExecutionEngine
    participant DNNL
    
    Client->>MLIRCPURuntime: run(args, firstIteration)
    MLIRCPURuntime->>MLIRCPURuntime: bindArguments(args)
    MLIRCPURuntime->>ExecutionEngine: invoke("main", args)
    ExecutionEngine->>DNNL: callback functions (optional)
    DNNL-->>ExecutionEngine: results
    ExecutionEngine-->>MLIRCPURuntime: execution complete
    MLIRCPURuntime->>MLIRCPURuntime: cleanup()
    MLIRCPURuntime-->>Client: results in output tensors
```

Sources: [src/contrib/mlir/runtime/cpu/cpu_runtime.cpp:66-95](), [src/contrib/mlir/runtime/cpu/cpu_runtime.cpp:154-195]()

## Configuration and Build System

### Build Configuration

The MLIR backend requires specific build flags and dependencies:

| Component | Purpose | CMake Target |
|-----------|---------|--------------|
| `mlir_llvm_backend` | Main backend library | Shared library with MLIR/LLVM deps |
| `ngraph-opt` | MLIR optimization tool | Standalone executable |
| TableGen targets | Generate operation definitions | `ngraph_ops_gen`, `ngraph_ops_interfaces_gen` |

Key dependencies include:
- MLIR dialects: `MLIRAffineOps`, `MLIRStandardOps`, `MLIRLLVMIR`
- LLVM components: `support`, `core`, `irreader`
- External libraries: `DNNL`, `libmkl`

Sources: [src/contrib/mlir/CMakeLists.txt:29-99](), [src/contrib/mlir/tools/ngraph-opt/CMakeLists.txt:17-29]()

### Experimental Status

The MLIR backend is marked as experimental with several limitations:

- **Limited Operation Support**: Only a subset of nGraph operations are supported
- **CPU-Only**: No GPU or other accelerator support
- **Callback Dependencies**: Some operations require DNNL callbacks
- **Dynamic Shape Limitations**: Primarily supports static shapes

The backend can be enabled through build configuration flags:
- `NGRAPH_MLIR_ENABLE`: Enable MLIR backend
- `NGRAPH_CPU_MLIR_ENABLE`: Enable CPU-specific MLIR features

Sources: [src/contrib/mlir/CMakeLists.txt:17-19](), [src/contrib/mlir/core/pass/mlir_subgraph_extraction.cpp:473-624]()

---

# Page: Build and Infrastructure

# Build and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/ngraph/CMakeLists.txt](src/ngraph/CMakeLists.txt)
- [src/ngraph/ngraph.hpp](src/ngraph/ngraph.hpp)
- [src/ngraph/ops.hpp](src/ngraph/ops.hpp)
- [src/ngraph/runtime/interpreter/int_executable.cpp](src/ngraph/runtime/interpreter/int_executable.cpp)
- [src/ngraph/runtime/interpreter/int_executable.hpp](src/ngraph/runtime/interpreter/int_executable.hpp)
- [src/ngraph/serializer.cpp](src/ngraph/serializer.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/op_is.cpp](test/op_is.cpp)

</details>



This document covers the build system, external dependency management, and infrastructure components that support the nGraph library compilation and distribution. It explains the CMake-based build system, resource generation mechanisms, and how different components are integrated during the build process.

For information about the core library architecture and runtime systems, see [Core Architecture](#2). For details about testing frameworks and development tools, see [Testing and Development Tools](#7).

## Build System Overview

The nGraph build system is organized as a hierarchical CMake structure with the root configuration managing global settings, external dependencies, and build options, while subsystem-specific CMake files handle component-specific compilation.

```mermaid
graph TD
    subgraph "Root Build Configuration"
        ROOT_CMAKE["CMakeLists.txt<br/>Root Configuration"]
        VERSION_IN["VERSION.in"]
        GIT_TAGS["cmake/git_tags.cmake"]
    end
    
    subgraph "Core Library Build"
        NGRAPH_CMAKE["src/ngraph/CMakeLists.txt<br/>Core Library"]
        VERSION_HPP["version.hpp<br/>Generated"]
        OP_VERSION_TBL["op_version_tbl.hpp<br/>Generated"]
    end
    
    subgraph "Resource Generation"
        RESOURCE_CMAKE["src/resource/CMakeLists.txt"]
        HEADER_RESOURCE["header_resource.hpp<br/>Embedded Headers"]
        GEN_OP_VERSION["gen_op_version.cmake"]
    end
    
    subgraph "External Dependencies"
        EXT_LLVM["cmake/external/llvm.cmake"]
        EXT_ONEDNN["cmake/external/onednn.cmake"]
        EXT_EIGEN["cmake/external/eigen.cmake"]
        EXT_TBB["cmake/external/onetbb.cmake"]
        EXT_ONNX["cmake/external/onnx.cmake"]
        EXT_JSON["cmake/external/json.cmake"]
    end
    
    subgraph "Backend Builds"
        CODEGEN_CMAKE["src/ngraph/codegen/CMakeLists.txt"]
        RUNTIME_CMAKE["src/ngraph/runtime/CMakeLists.txt"]
        FRONTEND_CMAKE["src/ngraph/frontend/CMakeLists.txt"]
    end
    
    subgraph "Test Infrastructure"
        TEST_CMAKE["test/CMakeLists.txt"]
        UTIL_CMAKE["test/util/CMakeLists.txt"]
    end
    
    ROOT_CMAKE --> NGRAPH_CMAKE
    ROOT_CMAKE --> RESOURCE_CMAKE
    ROOT_CMAKE --> EXT_LLVM
    ROOT_CMAKE --> EXT_ONEDNN
    ROOT_CMAKE --> EXT_EIGEN
    ROOT_CMAKE --> EXT_TBB
    ROOT_CMAKE --> EXT_ONNX
    ROOT_CMAKE --> EXT_JSON
    ROOT_CMAKE --> TEST_CMAKE
    
    NGRAPH_CMAKE --> CODEGEN_CMAKE
    NGRAPH_CMAKE --> RUNTIME_CMAKE
    NGRAPH_CMAKE --> FRONTEND_CMAKE
    
    VERSION_IN --> VERSION_HPP
    GIT_TAGS --> VERSION_HPP
    GEN_OP_VERSION --> OP_VERSION_TBL
    RESOURCE_CMAKE --> HEADER_RESOURCE
    
    TEST_CMAKE --> UTIL_CMAKE
```

The root `CMakeLists.txt` handles platform detection, compiler configuration, and build option management through a comprehensive option system that controls which components are built.

Sources: [CMakeLists.txt:1-700](), [src/ngraph/CMakeLists.txt:1-865](), [test/CMakeLists.txt:1-636]()

## Build Configuration and Options

The build system provides extensive configuration through CMake options that control component compilation, backend selection, and feature enablement.

| Option | Default | Purpose |
|--------|---------|---------|
| `NGRAPH_CPU_ENABLE` | TRUE | Enable CPU backend compilation |
| `NGRAPH_GPU_ENABLE` | FALSE | Enable GPU backend compilation |
| `NGRAPH_INTERPRETER_ENABLE` | TRUE | Enable interpreter backend |
| `NGRAPH_ONNX_IMPORT_ENABLE` | FALSE | Enable ONNX model import functionality |
| `NGRAPH_JSON_ENABLE` | TRUE | Enable JSON serialization features |
| `NGRAPH_PYTHON_BUILD_ENABLE` | FALSE | Enable Python bindings compilation |
| `NGRAPH_STATIC_LIB_ENABLE` | FALSE | Build as static library |
| `NGRAPH_UNIT_TEST_ENABLE` | TRUE | Enable unit test compilation |

The configuration system uses conditional compilation through `NORMALIZE_BOOL` macros and preprocessor definitions to ensure consistent option handling across the build system.

Sources: [CMakeLists.txt:128-164](), [CMakeLists.txt:205-251](), [CMakeLists.txt:253-291]()

## External Dependencies Management

The build system manages external dependencies through dedicated CMake modules that handle downloading, building, and integration of third-party libraries.

```mermaid
graph LR
    subgraph "Core Dependencies"
        EIGEN["Eigen<br/>Linear Algebra"]
        JSON["nlohmann/json<br/>JSON Processing"]
    end
    
    subgraph "Backend Dependencies"
        ONEDNN["OneDNN/MKLDNN<br/>Optimized Kernels"]
        TBB["Intel TBB<br/>Threading"]
        LLVM["LLVM/Clang<br/>JIT Compilation"]
    end
    
    subgraph "Import Dependencies"
        ONNX["ONNX<br/>Model Format"]
        PROTOBUF["Protocol Buffers<br/>Serialization"]
    end
    
    subgraph "Python Dependencies"
        PYBIND11["pybind11<br/>Python Bindings"]
    end
    
    subgraph "Test Dependencies"
        GTEST["Google Test<br/>Unit Testing"]
    end
    
    subgraph "Build Integration"
        EXTERNAL_PROJECTS["ExternalProject_Add"]
        FIND_PACKAGE["find_package"]
        TARGET_LINK["target_link_libraries"]
    end
    
    EIGEN --> EXTERNAL_PROJECTS
    JSON --> EXTERNAL_PROJECTS
    ONEDNN --> EXTERNAL_PROJECTS
    TBB --> EXTERNAL_PROJECTS
    LLVM --> EXTERNAL_PROJECTS
    ONNX --> EXTERNAL_PROJECTS
    PROTOBUF --> FIND_PACKAGE
    PYBIND11 --> EXTERNAL_PROJECTS
    GTEST --> EXTERNAL_PROJECTS
    
    EXTERNAL_PROJECTS --> TARGET_LINK
    FIND_PACKAGE --> TARGET_LINK
```

Each external dependency is managed through dedicated CMake files in the `cmake/external/` directory that handle version selection, build configuration, and integration with the main build system.

Sources: [CMakeLists.txt:438-485](), [cmake/external/eigen.cmake](), [cmake/external/onednn.cmake](), [cmake/external/llvm.cmake]()

## Resource Generation System

The build system includes a resource generation mechanism that embeds headers and creates operation dispatch tables during compilation.

### Operation Version Table Generation

The `op_version_tbl.hpp` file is generated from opset table definitions to create operation type dispatch mechanisms:

```mermaid
graph TD
    subgraph "Source Files"
        OPSET0_TBL["opset/opset0_tbl.hpp"]
        OPSET1_TBL["opset/opset1_tbl.hpp"]
        OPSET3_TBL["opset/opset3_tbl.hpp"]
        ORPHANS_TBL["opset/opset_orphans_tbl.hpp"]
    end
    
    subgraph "Generation Process"
        GEN_SCRIPT["cmake/Modules/gen_op_version.cmake"]
        CUSTOM_CMD["add_custom_command"]
        CUSTOM_TARGET["gen_op_version_table"]
    end
    
    subgraph "Generated Output"
        OP_VERSION_TBL_HPP["op_version_tbl.hpp<br/>Operation Dispatch Table"]
    end
    
    subgraph "Usage"
        SERIALIZER["serializer.cpp<br/>OP_TYPEID enum"]
        INTERPRETER["int_executable.hpp<br/>OP_TYPEID enum"]
        FACTORY["factory.cpp<br/>Node creation"]
    end
    
    OPSET0_TBL --> GEN_SCRIPT
    OPSET1_TBL --> GEN_SCRIPT
    OPSET3_TBL --> GEN_SCRIPT
    ORPHANS_TBL --> GEN_SCRIPT
    
    GEN_SCRIPT --> CUSTOM_CMD
    CUSTOM_CMD --> CUSTOM_TARGET
    CUSTOM_TARGET --> OP_VERSION_TBL_HPP
    
    OP_VERSION_TBL_HPP --> SERIALIZER
    OP_VERSION_TBL_HPP --> INTERPRETER
    OP_VERSION_TBL_HPP --> FACTORY
```

The generation process creates enumeration values for each operation version, enabling type-safe operation dispatch in serialization and execution systems.

Sources: [src/ngraph/CMakeLists.txt:700-721](), [src/ngraph/serializer.cpp:67-103](), [src/ngraph/runtime/interpreter/int_executable.hpp:146-152]()

### Header Resource Embedding

The resource system embeds header files as binary data for runtime access through the `header_resource.hpp` generation mechanism:

Sources: [src/resource/CMakeLists.txt](), [src/ngraph/CMakeLists.txt:700-730]()

## Version Management

The build system generates version information from Git tags and version templates:

```mermaid
graph LR
    subgraph "Version Sources"
        GIT_REPO["Git Repository<br/>Tags & Commits"]
        VERSION_IN["VERSION.in<br/>Template"]
    end
    
    subgraph "Version Processing"
        GIT_TAGS_CMAKE["cmake/git_tags.cmake<br/>NGRAPH_GET_VERSION_LABEL"]
        VAR_FUNCTIONS["cmake/var_functions.cmake"]
    end
    
    subgraph "Generated Files"
        VERSION_FILE["VERSION<br/>Build Version"]
        VERSION_HPP["version.hpp<br/>C++ Constants"]
    end
    
    subgraph "Version Variables"
        NGRAPH_VERSION["NGRAPH_VERSION"]
        NGRAPH_VERSION_MAJOR["NGRAPH_VERSION_MAJOR"]
        NGRAPH_VERSION_MINOR["NGRAPH_VERSION_MINOR"]
        NGRAPH_VERSION_PATCH["NGRAPH_VERSION_PATCH"]
    end
    
    GIT_REPO --> GIT_TAGS_CMAKE
    VERSION_IN --> VAR_FUNCTIONS
    GIT_TAGS_CMAKE --> VAR_FUNCTIONS
    
    VAR_FUNCTIONS --> VERSION_FILE
    VAR_FUNCTIONS --> VERSION_HPP
    VAR_FUNCTIONS --> NGRAPH_VERSION
    VAR_FUNCTIONS --> NGRAPH_VERSION_MAJOR
    VAR_FUNCTIONS --> NGRAPH_VERSION_MINOR
    VAR_FUNCTIONS --> NGRAPH_VERSION_PATCH
```

The version management system extracts version information from Git tags using semantic versioning patterns and generates both CMake variables and C++ header definitions.

Sources: [CMakeLists.txt:32-51](), [src/ngraph/CMakeLists.txt:729](), [src/ngraph/ngraph.hpp:35-46]()

## Multi-Backend Build Configuration

The build system supports multiple computation backends through conditional compilation and backend-specific build configurations:

### Backend Selection Logic

```mermaid
graph TD
    subgraph "Backend Options"
        CPU_ENABLE["NGRAPH_CPU_ENABLE"]
        GPU_ENABLE["NGRAPH_GPU_ENABLE"]
        INTERPRETER_ENABLE["NGRAPH_INTERPRETER_ENABLE"]
        MLIR_ENABLE["NGRAPH_MLIR_ENABLE"]
    end
    
    subgraph "Dependency Resolution"
        LLVM_ENABLE["NGRAPH_LLVM_ENABLE"]
        TBB_ENABLE["NGRAPH_TBB_ENABLE"]
        CODEGEN_ENABLE["NGRAPH_CODEGEN_ENABLE"]
    end
    
    subgraph "Backend Libraries"
        CPU_BACKEND["cpu_backend"]
        GPU_BACKEND["gpu_backend"]
        INTERPRETER_BACKEND["interpreter_backend"]
        MLIR_BACKEND["mlir_backend"]
    end
    
    subgraph "External Libraries"
        ONEDNN_LIB["DNNL::dnnl"]
        TBB_LIB["TBB::tbb"]
        LLVM_LIBS["LLVM Libraries"]
    end
    
    CPU_ENABLE --> CODEGEN_ENABLE
    CPU_ENABLE --> TBB_ENABLE
    MLIR_ENABLE --> LLVM_ENABLE
    CODEGEN_ENABLE --> LLVM_ENABLE
    
    CPU_ENABLE --> CPU_BACKEND
    GPU_ENABLE --> GPU_BACKEND
    INTERPRETER_ENABLE --> INTERPRETER_BACKEND
    MLIR_ENABLE --> MLIR_BACKEND
    
    CPU_BACKEND --> ONEDNN_LIB
    CPU_BACKEND --> TBB_LIB
    MLIR_BACKEND --> LLVM_LIBS
    CPU_BACKEND --> LLVM_LIBS
```

Backend selection drives dependency resolution and library linking through conditional CMake logic that ensures only required external dependencies are built and linked.

Sources: [CMakeLists.txt:166-184](), [test/CMakeLists.txt:261-299](), [test/CMakeLists.txt:571-615]()

## Library Target Configuration

The core nGraph library is built as either a static or shared library with specific visibility and linking configurations:

### Core Library Build

The `ngraph` target is configured in [src/ngraph/CMakeLists.txt:731-790]() with:
- Source file collection from operation implementations
- Visibility settings for symbol export control
- Preprocessor definitions for feature control
- Platform-specific linking flags

### Platform-Specific Configuration

The build system handles platform differences through conditional compilation:

| Platform | Specific Handling |
|----------|-------------------|
| Linux | Symbol export control with `--exclude-libs,ALL`, RPATH configuration |
| Windows | Multi-configuration build directories, DLL export handling |
| macOS | RPATH configuration for `@loader_path`, SDK detection |

Sources: [src/ngraph/CMakeLists.txt:731-830](), [CMakeLists.txt:53-104](), [CMakeLists.txt:823-830]()

## Installation and Packaging

The build system includes comprehensive installation and packaging logic for distributing nGraph components:

```mermaid
graph LR
    subgraph "Installation Targets"
        NGRAPH_LIB["libngraph Library"]
        HEADERS["Public Headers"]
        CMAKE_CONFIG["CMake Config Files"]
    end
    
    subgraph "Installation Paths"
        NGRAPH_INSTALL_LIB["NGRAPH_INSTALL_LIB"]
        NGRAPH_INSTALL_INCLUDE["NGRAPH_INSTALL_INCLUDE"]
        NGRAPH_INSTALL_DOC["NGRAPH_INSTALL_DOC"]
    end
    
    subgraph "Export System"
        NGRAPH_TARGETS["ngraphTargets.cmake"]
        NGRAPH_CONFIG["ngraphConfig.cmake"]
    end
    
    subgraph "Packaging"
        CPACK_DEB["Debian Package"]
        CPACK_CONFIG["CPack Configuration"]
    end
    
    NGRAPH_LIB --> NGRAPH_INSTALL_LIB
    HEADERS --> NGRAPH_INSTALL_INCLUDE
    CMAKE_CONFIG --> NGRAPH_INSTALL_LIB
    
    NGRAPH_TARGETS --> NGRAPH_CONFIG
    NGRAPH_CONFIG --> CPACK_CONFIG
    CPACK_CONFIG --> CPACK_DEB
```

The installation system supports both embedded usage and standalone distribution through configurable installation prefixes and export target generation.

Sources: [src/ngraph/CMakeLists.txt:836-864](), [CMakeLists.txt:685-700](), [CMakeLists.txt:342-373]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/ngraph/CMakeLists.txt](src/ngraph/CMakeLists.txt)
- [src/ngraph/codegen/CMakeLists.txt](src/ngraph/codegen/CMakeLists.txt)
- [src/ngraph/ngraph.hpp](src/ngraph/ngraph.hpp)
- [src/ngraph/ops.hpp](src/ngraph/ops.hpp)
- [src/ngraph/runtime/interpreter/int_executable.cpp](src/ngraph/runtime/interpreter/int_executable.cpp)
- [src/ngraph/runtime/interpreter/int_executable.hpp](src/ngraph/runtime/interpreter/int_executable.hpp)
- [src/ngraph/serializer.cpp](src/ngraph/serializer.cpp)
- [src/resource/CMakeLists.txt](src/resource/CMakeLists.txt)
- [src/resource/main.cpp](src/resource/main.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/backend/gelu.in.cpp](test/backend/gelu.in.cpp)
- [test/op_is.cpp](test/op_is.cpp)

</details>



This document covers the CMake-based build system for the nGraph deep learning compiler framework, including external dependency management, resource generation, and build target organization. For information about the Python bindings build process, see [Python Bindings Build](#6.2). For details about testing infrastructure, see [Testing Infrastructure](#7.1).

## Overview

The nGraph build system is implemented using CMake and manages a complex set of external dependencies, code generation tools, and multiple build targets. The system supports building the core nGraph library, various backend implementations, code generation components, and comprehensive testing infrastructure.

The build process coordinates several key phases: external dependency resolution, core library compilation, specialized component builds (codegen, backends), resource generation for embedded headers, and test compilation. The system is designed to handle optional components through feature flags and supports both static and shared library builds.

Sources: [CMakeLists.txt:1-700](), [src/ngraph/CMakeLists.txt:1-865]()

## Build System Architecture

```mermaid
graph TD
    ROOT["CMakeLists.txt<br/>Root Build Configuration"]
    EXTERNAL["External Dependencies<br/>cmake/external/*.cmake"]
    
    subgraph "Core Components"
        NGRAPH_CMAKE["src/ngraph/CMakeLists.txt<br/>Core ngraph Library"]
        CODEGEN_CMAKE["src/ngraph/codegen/CMakeLists.txt<br/>Code Generation"]
        RESOURCE_CMAKE["src/resource/CMakeLists.txt<br/>Resource Generator"]
    end
    
    subgraph "Generated Artifacts"
        OP_VERSION_TBL["op_version_tbl.hpp<br/>Operation Dispatch Table"]
        VERSION_HPP["version.hpp<br/>Version Information"]
        HEADER_RESOURCE["header_resource.hpp<br/>Embedded Headers"]
    end
    
    subgraph "Output Libraries"
        NGRAPH_LIB["libngraph.so/.a<br/>Core Library"]
        CODEGEN_LIB["libcodegen.so<br/>Code Generation"]
        BACKENDS["Backend Libraries<br/>(CPU, Interpreter, etc)"]
        TESTS["unit-test<br/>Test Executable"]
    end
    
    ROOT --> EXTERNAL
    ROOT --> NGRAPH_CMAKE
    ROOT --> CODEGEN_CMAKE
    ROOT --> RESOURCE_CMAKE
    
    NGRAPH_CMAKE --> OP_VERSION_TBL
    NGRAPH_CMAKE --> VERSION_HPP
    RESOURCE_CMAKE --> HEADER_RESOURCE
    
    NGRAPH_CMAKE --> NGRAPH_LIB
    CODEGEN_CMAKE --> CODEGEN_LIB
    NGRAPH_LIB --> BACKENDS
    NGRAPH_LIB --> TESTS
```

Sources: [CMakeLists.txt:671-698](), [src/ngraph/CMakeLists.txt:17-689](), [src/ngraph/codegen/CMakeLists.txt:25-95]()

## External Dependencies

The build system manages several categories of external dependencies through dedicated CMake scripts located in `cmake/external/`. Each dependency is conditionally included based on build options and feature flags.

| Dependency | Purpose | CMake Option | Include Script |
|------------|---------|--------------|----------------|
| LLVM/Clang | JIT compilation and code generation | `NGRAPH_LLVM_ENABLE` | `cmake/external/llvm.cmake` |
| DNNL (MKLDNN) | Optimized neural network kernels | `NGRAPH_CPU_ENABLE` | `cmake/external/onednn.cmake` |
| Eigen | Linear algebra operations | `NGRAPH_CPU_ENABLE` | `cmake/external/eigen.cmake` |
| Intel TBB | Threading Building Blocks | `NGRAPH_TBB_ENABLE` | `cmake/external/onetbb.cmake` |
| ONNX | Model format support | `NGRAPH_ONNX_IMPORT_ENABLE` | `cmake/external/onnx.cmake` |
| Protobuf | Protocol buffer serialization | `NGRAPH_ONNX_IMPORT_ENABLE` | `cmake/external/protobuf.cmake` |
| nlohmann_json | JSON serialization | `NGRAPH_JSON_ENABLE` | `cmake/external/json.cmake` |
| pybind11 | Python bindings | `NGRAPH_PYTHON_BUILD_ENABLE` | `cmake/external/pybind11.cmake` |
| gtest | Unit testing framework | `NGRAPH_TEST_UTIL_ENABLE` | `cmake/external/gtest.cmake` |

The dependency resolution follows a conditional inclusion pattern:

```mermaid
graph TD
    OPTIONS["Build Options<br/>NGRAPH_*_ENABLE"]
    
    subgraph "Conditional Dependencies"
        LLVM["LLVM/Clang<br/>if NGRAPH_LLVM_ENABLE"]
        DNNL["DNNL<br/>if NGRAPH_CPU_ENABLE"]
        EIGEN["Eigen<br/>if NGRAPH_CPU_ENABLE"]
        TBB["Intel TBB<br/>if NGRAPH_TBB_ENABLE"]
        ONNX["ONNX + Protobuf<br/>if NGRAPH_ONNX_IMPORT_ENABLE"]
        JSON["nlohmann_json<br/>if NGRAPH_JSON_ENABLE"]
        PYBIND["pybind11<br/>if NGRAPH_PYTHON_BUILD_ENABLE"]
        GTEST["gtest<br/>if NGRAPH_TEST_UTIL_ENABLE"]
    end
    
    TARGET_LIBS["Target Libraries<br/>Link Dependencies"]
    
    OPTIONS --> LLVM
    OPTIONS --> DNNL
    OPTIONS --> EIGEN
    OPTIONS --> TBB
    OPTIONS --> ONNX
    OPTIONS --> JSON
    OPTIONS --> PYBIND
    OPTIONS --> GTEST
    
    LLVM --> TARGET_LIBS
    DNNL --> TARGET_LIBS
    EIGEN --> TARGET_LIBS
    TBB --> TARGET_LIBS
    ONNX --> TARGET_LIBS
    JSON --> TARGET_LIBS
    PYBIND --> TARGET_LIBS
    GTEST --> TARGET_LIBS
```

Sources: [CMakeLists.txt:438-485](), [CMakeLists.txt:460-477]()

## Core Library Build Configuration

The core nGraph library build is controlled by `src/ngraph/CMakeLists.txt` and produces either a static or shared library depending on the `NGRAPH_STATIC_LIB_ENABLE` option. The build process includes several code generation steps and conditional compilation features.

### Source File Organization

The core library includes a comprehensive set of source files organized by functionality:

- **Core Infrastructure**: Node system, function representation, type system
- **Operations**: Complete set of neural network operations in `op/` subdirectory  
- **Passes**: Graph optimization and transformation passes in `pass/` subdirectory
- **Runtime**: Backend abstraction and tensor management in `runtime/` subdirectory
- **Serialization**: JSON-based graph serialization (conditional on `NGRAPH_JSON_ENABLE`)

### Generated Code Components

The build system generates several key header files:

```mermaid
graph LR
    OPSETS["Opset Table Files<br/>opset/opset*_tbl.hpp"]
    GEN_SCRIPT["gen_op_version.cmake<br/>Generation Script"]
    OP_VERSION_TBL["op_version_tbl.hpp<br/>Operation Dispatch Table"]
    
    VERSION_IN["version.in.hpp<br/>Template File"]
    VERSION_OUT["version.hpp<br/>Version Information"]
    
    OPSETS --> GEN_SCRIPT
    GEN_SCRIPT --> OP_VERSION_TBL
    
    VERSION_IN --> VERSION_OUT
    
    OP_VERSION_TBL --> NGRAPH_TARGET["ngraph library target"]
    VERSION_OUT --> NGRAPH_TARGET
```

The operation version table generation is triggered by a custom CMake command:

Sources: [src/ngraph/CMakeLists.txt:700-721](), [src/ngraph/CMakeLists.txt:729]()

### Conditional Compilation Features

The build system supports numerous conditional compilation flags:

- `NGRAPH_JSON_DISABLE`: Disables JSON serialization features
- `NGRAPH_INTERPRETER_STATIC_LIB_ENABLE`: Enables static interpreter backend
- `NGRAPH_CPU_STATIC_LIB_ENABLE`: Enables static CPU backend  
- `NGRAPH_DYNAMIC_COMPONENTS_ENABLE`: Enables dynamic backend loading

Sources: [src/ngraph/CMakeLists.txt:746-761]()

## Code Generation and Resource System

The code generation system requires embedding C++ header files as string resources within the compiled library. This is accomplished through a specialized resource generation tool built by `src/resource/CMakeLists.txt`.

### Resource Generator Tool

The `resource_generator` executable processes header files from various dependencies and embeds them as C++ string literals:

```mermaid
graph TD
    HEADER_PATHS["Header Search Paths<br/>CLANG_BUILTIN_HEADERS_PATH<br/>EIGEN_HEADERS_PATH<br/>DNNL_HEADERS_PATH<br/>TBB_HEADERS_PATH<br/>NGRAPH_HEADERS_PATH"]
    
    RESOURCE_GEN["resource_generator<br/>Tool Executable"]
    
    HEADER_RESOURCE_HPP["header_resource.hpp<br/>Generated Resource File"]
    
    CODEGEN_LIB["codegen library<br/>Compilation Target"]
    
    HEADER_PATHS --> RESOURCE_GEN
    RESOURCE_GEN --> HEADER_RESOURCE_HPP
    HEADER_RESOURCE_HPP --> CODEGEN_LIB
```

The resource generator processes headers from multiple sources:

- Clang builtin headers for intrinsics
- Eigen headers for linear algebra  
- DNNL headers for optimized kernels
- TBB headers for threading
- nGraph headers for core functionality

Sources: [src/resource/CMakeLists.txt:32-54](), [src/resource/main.cpp:88-102]()

### Header Processing Pipeline

The resource generation follows a sophisticated processing pipeline implemented in `src/resource/main.cpp`:

1. **Path Discovery**: Locates header files in configured search paths
2. **File Filtering**: Applies extension and filename filters to select valid headers
3. **Content Processing**: Processes header content through rewriting and comment removal
4. **Embedding**: Generates C++ string literals containing header content
5. **Output Generation**: Creates the final `header_resource.hpp` file

Sources: [src/resource/main.cpp:112-242]()

## Backend Integration and Build Targets

The build system creates multiple backend-specific libraries and executables. Each backend has its own build configuration and dependency requirements.

### Backend Build Matrix

```mermaid
graph TD
    CORE_LIB["ngraph<br/>Core Library"]
    
    subgraph "Backend Libraries"
        CPU_BACKEND["cpu_backend<br/>if NGRAPH_CPU_ENABLE"]
        INTERPRETER["interpreter_backend<br/>if NGRAPH_INTERPRETER_ENABLE"]
        GPU_BACKEND["gpu_backend<br/>if NGRAPH_GPU_ENABLE"]
        GCPU_BACKEND["gcpu_backend<br/>if NGRAPH_GENERIC_CPU_ENABLE"]
        EVAL_BACKEND["eval_backend<br/>if NGRAPH_EVAL_ENABLE"]
        MLIR_BACKEND["mlir_backend<br/>if NGRAPH_MLIR_ENABLE"]
    end
    
    subgraph "Specialized Components"
        CODEGEN_LIB["codegen<br/>if NGRAPH_CODEGEN_ENABLE"]
        PYTHON_EXT["_pyngraph.so<br/>if NGRAPH_PYTHON_BUILD_ENABLE"]
        UNIT_TESTS["unit-test<br/>if NGRAPH_UNIT_TEST_ENABLE"]
    end
    
    CORE_LIB --> CPU_BACKEND
    CORE_LIB --> INTERPRETER
    CORE_LIB --> GPU_BACKEND
    CORE_LIB --> GCPU_BACKEND
    CORE_LIB --> EVAL_BACKEND
    CORE_LIB --> MLIR_BACKEND
    
    CORE_LIB --> CODEGEN_LIB
    CORE_LIB --> PYTHON_EXT
    CORE_LIB --> UNIT_TESTS
```

Sources: [test/CMakeLists.txt:267-615]()

### Test Infrastructure Dependencies

The test build configuration in `test/CMakeLists.txt` demonstrates the complex interdependencies between different components. The unit test executable links against:

- Core `ngraph` library
- Backend-specific libraries based on enabled features
- External dependencies (ONNX, protobuf, TBB, DNNL)
- Test utilities and frameworks

The test system uses a templating approach where backend-specific tests are generated from `.in.cpp` template files, with CMake variables substituted for different backend configurations.

Sources: [test/CMakeLists.txt:474-502](), [test/CMakeLists.txt:523-615]()

---

# Page: Python Bindings Build

# Python Bindings Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/sphinx/source/python_api/_autosummary/ngraph.ops.rst](doc/sphinx/source/python_api/_autosummary/ngraph.ops.rst)
- [python/setup.py](python/setup.py)
- [python/test/ngraph/test_ops_binary.py](python/test/ngraph/test_ops_binary.py)
- [python/test/ngraph/test_ops_fused.py](python/test/ngraph/test_ops_fused.py)

</details>



This section covers the build system for nGraph's Python extension module, which provides Python bindings for the nGraph C++ library. The build process uses setuptools and pybind11 to create the `_pyngraph` extension module that exposes nGraph's core functionality to Python applications.

For information about using the Python API, see [Python API](#3.2). For details about the overall build system and C++ library compilation, see [Build System and Dependencies](#6.1).

## Build System Overview

The Python bindings build system is centered around a setuptools-based `setup.py` script that creates a native Python extension module. The system uses pybind11 to bridge between the nGraph C++ library and Python, enabling seamless integration of nGraph's graph compilation capabilities into Python workflows.

```mermaid
graph TB
    subgraph "Build Inputs"
        SETUP["setup.py<br/>Build Configuration"]
        CPP_SOURCES["pyngraph/*.cpp<br/>Binding Sources"]
        NGRAPH_LIB["libngraph.so<br/>C++ Library"]
        PYBIND11["pybind11<br/>Headers"]
    end
    
    subgraph "Build Process"
        ENV_DETECT["Environment Detection<br/>find_ngraph_dist_dir()"]
        EXT_CONFIG["Extension Configuration<br/>_pyngraph module"]
        COMPILE["Custom Compilation<br/>BuildExt class"]
    end
    
    subgraph "Build Outputs"
        PYNGRAPH_EXT["_pyngraph.so<br/>Extension Module"]
        NGRAPH_PKG["ngraph-core<br/>Python Package"]
        DATA_FILES["Shared Libraries<br/>+ Licenses"]
    end
    
    SETUP --> ENV_DETECT
    CPP_SOURCES --> EXT_CONFIG
    NGRAPH_LIB --> EXT_CONFIG
    PYBIND11 --> EXT_CONFIG
    
    ENV_DETECT --> COMPILE
    EXT_CONFIG --> COMPILE
    
    COMPILE --> PYNGRAPH_EXT
    PYNGRAPH_EXT --> NGRAPH_PKG
    NGRAPH_LIB --> DATA_FILES
    DATA_FILES --> NGRAPH_PKG
    
    style SETUP fill:#e1f5fe
    style PYNGRAPH_EXT fill:#e8f5e8
    style NGRAPH_PKG fill:#fff3e0
```

Sources: [python/setup.py:1-409]()

## Dependencies and Environment Configuration

The build system automatically detects required dependencies and configures the build environment through several key functions and environment variables.

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `NGRAPH_CPP_BUILD_PATH` | Path to compiled nGraph C++ library | `~/ngraph_dist` |
| `PYBIND_HEADERS_PATH` | Path to pybind11 headers | `python/pybind11` |
| `NGRAPH_ONNX_IMPORT_ENABLE` | Enable ONNX import functionality | Disabled |
| `NGRAPH_PYTHON_DEBUG` | Enable debug build mode | Disabled |
| `NGRAPH_VERSION` | Package version string | `0.0.0-dev` |

### Dependency Detection

The build system includes automatic dependency detection through dedicated functions:

- `find_ngraph_dist_dir()` - Locates the nGraph C++ library installation
- `find_pybind_headers_dir()` - Locates pybind11 header files
- Library detection handles both `lib` and `lib64` directory structures
- Debug library variants (with 'd' suffix) are automatically detected

```mermaid
graph LR
    subgraph "Environment Detection"
        ENV_VARS["Environment Variables<br/>NGRAPH_CPP_BUILD_PATH<br/>PYBIND_HEADERS_PATH"]
        FIND_NGRAPH["find_ngraph_dist_dir()<br/>Locate C++ Library"]
        FIND_PYBIND["find_pybind_headers_dir()<br/>Locate pybind11"]
    end
    
    subgraph "Build Configuration"
        INCLUDE_DIRS["Include Directories<br/>PYNGRAPH_SRC_DIR<br/>NGRAPH_CPP_INCLUDE_DIR<br/>PYBIND11_INCLUDE_DIR"]
        LIBRARY_DIRS["Library Directories<br/>NGRAPH_CPP_LIBRARY_DIR"]
        LIBRARIES["Linked Libraries<br/>ngraph/ngraphd<br/>onnx_importer (optional)"]
    end
    
    ENV_VARS --> FIND_NGRAPH
    ENV_VARS --> FIND_PYBIND
    
    FIND_NGRAPH --> INCLUDE_DIRS
    FIND_NGRAPH --> LIBRARY_DIRS
    FIND_NGRAPH --> LIBRARIES
    FIND_PYBIND --> INCLUDE_DIRS
```

Sources: [python/setup.py:34-101]()

## Extension Module Configuration

The Python extension module `_pyngraph` is configured through setuptools' `Extension` class, which defines the compilation and linking parameters for the native module.

### Source File Organization

The extension module is built from multiple C++ source files organized by functionality:

```mermaid
graph TB
    subgraph "Core Bindings"
        PYNGRAPH_CPP["pyngraph.cpp<br/>Main Module"]
        FUNCTION_CPP["function.cpp<br/>Function Binding"]
        NODE_CPP["node.cpp<br/>Node Binding"]
        NODE_FACTORY["node_factory.cpp<br/>Operation Factory"]
    end
    
    subgraph "Data Types"
        SHAPE_CPP["shape.cpp<br/>Shape Bindings"]
        ELEMENT_TYPE["element_type.cpp<br/>Type System"]
        TENSOR_CPP["tensor.cpp<br/>Tensor Bindings"]
        PARTIAL_SHAPE["partial_shape.cpp<br/>Dynamic Shapes"]
    end
    
    subgraph "Operations"
        OPS_CONSTANT["constant.cpp<br/>Constant Operations"]
        OPS_PARAMETER["parameter.cpp<br/>Parameter Operations"]
        OPS_RESULT["result.cpp<br/>Result Operations"]
        OPS_UTIL["util/*.cpp<br/>Utility Operations"]
    end
    
    subgraph "Runtime System"
        BACKEND_CPP["backend.cpp<br/>Backend Bindings"]
        EXECUTABLE_CPP["executable.cpp<br/>Executable Bindings"]
        RUNTIME_TENSOR["runtime/tensor.cpp<br/>Runtime Tensors"]
    end
    
    subgraph "Optional Components"
        ONNX_IMPORT["onnx_import.cpp<br/>ONNX Import (optional)"]
        PASSES_CPP["passes/*.cpp<br/>Pass Bindings"]
        SERIALIZER["serializer.cpp<br/>Serialization"]
    end
    
    PYNGRAPH_CPP --> FUNCTION_CPP
    PYNGRAPH_CPP --> NODE_CPP
    FUNCTION_CPP --> OPS_CONSTANT
    NODE_CPP --> NODE_FACTORY
    
    style PYNGRAPH_CPP fill:#e1f5fe
    style ONNX_IMPORT fill:#f3e5f5
```

Sources: [python/setup.py:181-285]()

### Extension Configuration

The extension module configuration includes:

- **Module Name**: `_pyngraph` (the leading underscore indicates a private/internal module)
- **Language**: C++ with automatic C++11 standard detection
- **Include Directories**: Source directory, nGraph headers, pybind11 headers
- **Libraries**: Links against `libngraph` and optionally `libonnx_importer`
- **Preprocessor Macros**: Version information and feature flags

Sources: [python/setup.py:287-299]()

## Custom Build Process

The build system extends setuptools' standard build process through a custom `BuildExt` class that adds compiler-specific optimizations and platform-specific configurations.

### Compilation Optimizations

The build process includes several performance optimizations:

- **Parallel Compilation**: Uses `multiprocessing.pool.ThreadPool` to compile sources in parallel
- **Compiler Flag Detection**: Automatically detects and applies supported compiler flags
- **Link-Time Optimization**: Enables LTO when supported (`-flto` on Unix, `/GL` on Windows)
- **Security Hardening**: Applies stack protection and fortification flags

### Platform-Specific Configuration

| Platform | Compiler Flags | Linker Flags |
|----------|----------------|--------------|
| Linux | `-fstack-protector-strong`, `-fvisibility=hidden`, `-fPIC` | `-Wl,-rpath,$ORIGIN/../..`, `-z noexecstack` |
| macOS | `-stdlib=libc++` | `-Wl,-rpath,@loader_path/../..`, `-stdlib=libc++` |
| Windows | `/GL`, `/analyze` | `/LTCG` |

### Debug vs Release Builds

The build system supports both debug and release configurations controlled by the `NGRAPH_PYTHON_DEBUG` environment variable:

- **Release Mode**: Applies `-O2` optimization and `_FORTIFY_SOURCE=2` on Unix
- **Debug Mode**: Uses `-O0 -g` on Unix, `/Od /Zi /RTC1` on Windows, removes `NDEBUG` macro

```mermaid
graph TB
    subgraph "Build Customization"
        BUILD_EXT["BuildExt Class<br/>Custom build_ext"]
        PARALLEL_COMPILE["parallelCCompile()<br/>Multi-threaded Build"]
        FLAG_DETECTION["has_flag()<br/>Compiler Support Check"]
    end
    
    subgraph "Platform Configuration"
        UNIX_FLAGS["Unix Flags<br/>-fstack-protector<br/>-fvisibility=hidden<br/>-flto"]
        WIN_FLAGS["Windows Flags<br/>/GL /analyze<br/>/LTCG"]
        RPATH_CONFIG["RPATH Configuration<br/>$ORIGIN (Linux)<br/>@loader_path (macOS)"]
    end
    
    subgraph "Build Modes"
        DEBUG_MODE["Debug Mode<br/>-O0 -g (Unix)<br/>/Od /Zi (Windows)"]
        RELEASE_MODE["Release Mode<br/>-O2 -D_FORTIFY_SOURCE=2<br/>/O2"]
    end
    
    BUILD_EXT --> PARALLEL_COMPILE
    BUILD_EXT --> FLAG_DETECTION
    
    FLAG_DETECTION --> UNIX_FLAGS
    FLAG_DETECTION --> WIN_FLAGS
    FLAG_DETECTION --> RPATH_CONFIG
    
    BUILD_EXT --> DEBUG_MODE
    BUILD_EXT --> RELEASE_MODE
```

Sources: [python/setup.py:103-383]()

## Package Distribution

The build system creates a complete Python package that includes not only the extension module but also the necessary runtime dependencies and metadata.

### Package Components

- **Python Packages**: Core `ngraph` package with submodules for different functional areas
- **Extension Module**: The compiled `_pyngraph.so` native extension
- **Shared Libraries**: nGraph C++ libraries copied to the package for runtime linking
- **License Files**: License information from the C++ library distribution

### Data Files and Dependencies

The package automatically includes:
- All shared libraries (`.so`, `.dylib` files) from the nGraph library directory
- License files from the nGraph distribution
- Runtime dependency detection and inclusion

Sources: [python/setup.py:220-276](), [python/setup.py:390-409]()

## Integration with Main Build System

While the Python bindings have their own setuptools-based build system, they integrate with the overall nGraph build infrastructure through shared dependencies and coordinated build processes.

The Python build system expects:
- A pre-built nGraph C++ library installation
- Proper environment variable configuration
- Compatible compiler toolchain
- All external dependencies (LLVM, MKLDNN, etc.) to be already resolved

This design allows the Python bindings to be built independently while ensuring compatibility with the core nGraph library and its dependencies.

Sources: [python/setup.py:1-409]()

---

# Page: Core Utilities

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/runtime/reference/clamp.hpp](src/ngraph/runtime/reference/clamp.hpp)
- [src/ngraph/util.cpp](src/ngraph/util.cpp)
- [src/ngraph/util.hpp](src/ngraph/util.hpp)
- [test/util.cpp](test/util.cpp)

</details>



The Core Utilities system provides fundamental infrastructure and helper functions that support the entire nGraph framework. These utilities handle common tasks including string processing, mathematical operations, memory management, timing measurement, and type-safe operations. The utilities are designed to be lightweight, efficient, and reusable across all nGraph components.

For information about graph manipulation utilities, see [Graph Representation](#2.1). For build-time utility generation, see [Build System and Dependencies](#6.1).

## Utility Categories Overview

The nGraph utilities are organized into several functional categories that provide foundational support for the compiler framework:

```mermaid
graph TB
    subgraph "String Processing"
        STR_JOIN["join<T>()"]
        STR_SPLIT["split()"]
        STR_CASE["to_lower()<br/>to_upper()"]
        STR_TRIM["trim()"]
        STR_PARSE["parse_string<T>()"]
    end
    
    subgraph "Mathematical Operations"
        MATH_CEIL["ceil_div<T>()"]
        MATH_SUB["subtract_or_zero<T>()"]
        MATH_ROUND["round_up()"]
        MATH_CONV["double_to_int<T>()"]
        MATH_CPP["to_cpp_string<T>()"]
    end
    
    subgraph "Memory Management"
        MEM_ALLOC["ngraph_malloc()"]
        MEM_FREE["ngraph_free()"]
        MEM_ALIGN["round_up()"]
    end
    
    subgraph "Performance & Timing"
        PERF_WATCH["stopwatch"]
        PERF_HASH["hash_combine()"]
        PERF_DUMP["dump()"]
    end
    
    subgraph "Type Safety"
        TYPE_ENUM["EnumMask<T>"]
        TYPE_PARSE["parse_string<T>"]
        TYPE_CHECK["check_fp_values_*()"]
    end
    
    subgraph "System Integration"
        SYS_TENSOR["read_*_vector()"]
        SYS_PERM["apply_permutation<T>()"]
        SYS_EXEC["NodeExecutorTy"]
        SYS_VERSION["parse_version_string()"]
    end
    
    STR_PARSE --> TYPE_PARSE
    MATH_ROUND --> MEM_ALIGN
    TYPE_ENUM --> SYS_EXEC
```

Sources: [src/ngraph/util.hpp:1-461]()

## String Processing and Formatting

The string processing utilities provide comprehensive text manipulation capabilities essential for code generation, serialization, and debugging throughout nGraph:

```mermaid
graph LR
    INPUT["Raw Strings"]
    
    subgraph "Core String Operations"
        JOIN["join<T>(container, sep)"]
        SPLIT["split(str, delimiter, trim)"]
        TRIM["trim(str)"]
        CASE["to_lower(str)<br/>to_upper(str)"]
    end
    
    subgraph "Specialized Formatting"
        VEC_STR["vector_to_string<T>()"]
        LOCALE["locale_string<T>()"]
        CPP_LITERAL["to_cplusplus_sourcecode_literal()"]
    end
    
    subgraph "Parsing & Conversion"
        PARSE_GENERIC["parse_string<T>(str)"]
        PARSE_FLOAT["parse_string<float>()"]
        PARSE_DOUBLE["parse_string<double>()"]
        PARSE_INT8["parse_string<int8_t>()"]
        PARSE_UINT8["parse_string<uint8_t>()"]
    end
    
    INPUT --> JOIN
    INPUT --> SPLIT
    INPUT --> TRIM
    INPUT --> CASE
    
    JOIN --> VEC_STR
    CASE --> LOCALE
    
    SPLIT --> PARSE_GENERIC
    PARSE_GENERIC --> PARSE_FLOAT
    PARSE_GENERIC --> PARSE_DOUBLE
    PARSE_GENERIC --> PARSE_INT8
    PARSE_GENERIC --> PARSE_UINT8
```

The `join` template function [src/ngraph/util.hpp:56-70]() provides flexible container joining with customizable separators. The `split` function [src/ngraph/util.hpp:91]() supports optional trimming and handles edge cases like empty strings and consecutive delimiters.

The `parse_string` family includes specialized implementations for floating-point types that handle special values like `INFINITY`, `-INFINITY`, and `NaN` [src/ngraph/util.cpp:381-435](), while integer specializations prevent ASCII character interpretation issues [src/ngraph/util.hpp:177-180]().

Sources: [src/ngraph/util.hpp:53-91](), [src/ngraph/util.cpp:42-152](), [test/util.cpp:39-97]()

## Mathematical and Numerical Utilities

Mathematical utilities provide safe and efficient numerical operations with proper handling of edge cases and type conversions:

```mermaid
graph TD
    subgraph "Arithmetic Operations"
        CEIL_DIV["ceil_div<T>(x, y)<br/>Returns: (x + y - 1) / y"]
        SUB_ZERO["subtract_or_zero<T>(x, y)<br/>Returns: max(0, x - y)"]
        ROUND_UP["round_up(size, alignment)<br/>Aligns memory boundaries"]
    end
    
    subgraph "Type Conversion"
        TO_CPP["to_cpp_string<T>(value)<br/>Handles NaN, INFINITY"]
        DOUBLE_INT["double_to_int<T>(x, converter)<br/>Safe conversion with bounds"]
        LOCALE_STR["locale_string<T>(x)<br/>Locale-aware formatting"]
    end
    
    subgraph "Validation & Checking"
        CHECK_INF["check_fp_values_isinf()"]
        CHECK_NAN["check_fp_values_isnan()"]
        HASH_COMB["hash_combine(vector<size_t>)"]
    end
    
    subgraph "Permutation Operations"
        VALID_PERM["is_valid_permutation()"]
        APPLY_PERM["apply_permutation<T>()"]
        DEFAULT_ORDER["get_default_order()"]
    end
    
    DOUBLE_INT --> CHECK_INF
    DOUBLE_INT --> CHECK_NAN
    TO_CPP --> CHECK_INF
    TO_CPP --> CHECK_NAN
    
    VALID_PERM --> APPLY_PERM
    DEFAULT_ORDER --> APPLY_PERM
```

The `ceil_div` function [src/ngraph/util.hpp:216-219]() provides integer ceiling division without intermediate floating-point conversion. The `double_to_int` template [src/ngraph/util.hpp:425-449]() ensures safe conversion from floating-point to integer types with proper bounds checking and customizable rounding functions.

The permutation utilities support shape and axis manipulations throughout the optimization pipeline, with explicit template instantiations for common nGraph types like `Shape`, `AxisVector`, and `Coordinate` [src/ngraph/util.cpp:545-553]().

Sources: [src/ngraph/util.hpp:194-266](), [src/ngraph/util.cpp:184-604](), [test/util.cpp:278-633]()

## Performance Measurement and Timing

The `stopwatch` class provides high-resolution timing capabilities for performance analysis and benchmarking:

```mermaid
graph TB
    subgraph "stopwatch Class"
        SW_START["start()<br/>Begin timing"]
        SW_STOP["stop()<br/>End timing"]
        SW_STATE["m_active: bool<br/>m_total_count: size_t"]
    end
    
    subgraph "Time Measurement"
        SW_CLOCK["std::chrono::high_resolution_clock"]
        SW_TOTAL["m_total_time: nanoseconds"]
        SW_LAST["m_last_time: nanoseconds"]
    end
    
    subgraph "Accessor Methods"
        GET_COUNT["get_call_count()"]
        GET_NANO["get_nanoseconds()<br/>get_total_nanoseconds()"]
        GET_MICRO["get_microseconds()<br/>get_total_microseconds()"]
        GET_MILLI["get_milliseconds()<br/>get_total_milliseconds()"]
        GET_SEC["get_seconds()<br/>get_total_seconds()"]
    end
    
    SW_START --> SW_STATE
    SW_STOP --> SW_STATE
    SW_STATE --> SW_CLOCK
    SW_CLOCK --> SW_TOTAL
    SW_CLOCK --> SW_LAST
    
    SW_TOTAL --> GET_COUNT
    SW_TOTAL --> GET_NANO
    SW_TOTAL --> GET_MICRO
    SW_TOTAL --> GET_MILLI
    SW_TOTAL --> GET_SEC
```

The `stopwatch` class [src/ngraph/util.hpp:102-146]() supports multiple start/stop cycles and maintains both individual timing and cumulative statistics. It provides thread-safe timing measurement with nanosecond precision and convenient accessor methods for different time units [src/ngraph/util.cpp:322-377]().

Sources: [src/ngraph/util.hpp:102-146](), [src/ngraph/util.cpp:322-377](), [test/util.cpp:110-129]()

## Memory Management and System Integration

Memory management utilities provide safe allocation and alignment functions that integrate with the broader nGraph runtime system:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `ngraph_malloc(size)` | Safe memory allocation | Null pointer checking, exception throwing |
| `ngraph_free(ptr)` | Safe memory deallocation | Null pointer safe |
| `round_up(size, alignment)` | Memory alignment | Zero alignment handling |
| `dump(ostream, data, size)` | Hex dump utility | Formatted binary data display |

The memory utilities [src/ngraph/util.cpp:165-198]() provide exception-safe alternatives to standard library functions with proper error handling. The `dump` function [src/ngraph/util.cpp:47-92]() offers detailed hex dump output for debugging binary data structures.

```mermaid
graph LR
    subgraph "Memory Operations"
        MALLOC["ngraph_malloc(size)<br/>Safe allocation"]
        FREE["ngraph_free(ptr)<br/>Null-safe deallocation"]
        ALIGN["round_up(size, alignment)<br/>Boundary alignment"]
    end
    
    subgraph "Runtime Integration"
        TENSOR_READ["read_vector<T>()<br/>read_float_vector()<br/>read_index_vector()"]
        BACKEND_EXEC["NodeExecutorTy<br/>BuildNodeExecutor"]
    end
    
    subgraph "Error Handling"
        BAD_ALLOC["std::bad_alloc"]
        NULL_CHECK["Null pointer validation"]
    end
    
    MALLOC --> BAD_ALLOC
    MALLOC --> NULL_CHECK
    FREE --> NULL_CHECK
    
    TENSOR_READ --> MALLOC
    BACKEND_EXEC --> TENSOR_READ
```

Sources: [src/ngraph/util.hpp:232-235](), [src/ngraph/util.cpp:47-198](), [test/util.cpp:99-104]()

## Type-Safe Enumeration Handling

The `EnumMask` template class provides type-safe bitwise operations for scoped enumerations, ensuring compile-time safety and runtime efficiency:

```mermaid
graph TB
    subgraph "EnumMask<T> Class Template"
        EM_CONSTRUCT["EnumMask()<br/>EnumMask(enum_value)<br/>EnumMask(initializer_list)"]
        EM_VALUE["value_type m_value<br/>Underlying storage"]
    end
    
    subgraph "Bit Operations"
        EM_SET["set(mask)<br/>Set bits"]
        EM_CLEAR["clear(mask)<br/>Clear bits"]
        EM_CHECK["is_set(mask)<br/>is_any_set(mask)<br/>is_clear(mask)"]
    end
    
    subgraph "Operators"
        EM_BITWISE["operator&=<br/>operator|=<br/>operator&<br/>operator|"]
        EM_COMPARE["operator==<br/>operator!="]
        EM_ACCESS["operator[]<br/>operator="]
    end
    
    subgraph "Type Safety"
        EM_STATIC["static_assert(is_enum<T>)<br/>static_assert(is_unsigned)"]
        EM_TYPEDEF["typedef underlying_type<T>"]
    end
    
    EM_CONSTRUCT --> EM_VALUE
    EM_VALUE --> EM_SET
    EM_VALUE --> EM_CLEAR
    EM_VALUE --> EM_CHECK
    
    EM_SET --> EM_BITWISE
    EM_CLEAR --> EM_BITWISE
    EM_CHECK --> EM_COMPARE
    
    EM_STATIC --> EM_TYPEDEF
    EM_TYPEDEF --> EM_VALUE
```

The `EnumMask` class [src/ngraph/util.hpp:320-408]() enforces unsigned underlying types and provides comprehensive bit manipulation operations with intuitive method names. It supports initialization from single values or initializer lists and provides both member and non-member operators for flexible usage patterns.

Sources: [src/ngraph/util.hpp:320-408](), [test/util.cpp:398-540]()

## Graph and Function Utilities

Specialized utilities support graph manipulation and function optimization within the nGraph compilation pipeline:

```mermaid
graph TD
    subgraph "Function Caching"
        FPROP_CACHE["FpropCache<br/>Forward propagation cache"]
        CACHE_FUNC["cache_fprop()<br/>Optimization utility"]
    end
    
    subgraph "Node Execution"
        NODE_EXEC["NodeExecutorTy<br/>Function type for node execution"]
        BUILD_EXEC["BuildNodeExecutor<br/>Factory function type"]
        EXEC_MAP["BuildNodeExecutorMap<br/>Type index to builder map"]
    end
    
    subgraph "Tensor Roles"
        TENSOR_ROLE["TensorRole enum<br/>INPUT, CONSTANT,<br/>OUTPUT, INTERMEDIATE"]
    end
    
    subgraph "Runtime Support"
        READ_VEC["read_vector<T>()<br/>Generic tensor reading"]
        READ_FLOAT["read_float_vector()<br/>Float conversion reading"]
        READ_INDEX["read_index_vector()<br/>Index conversion reading"]
    end
    
    FPROP_CACHE --> CACHE_FUNC
    NODE_EXEC --> BUILD_EXEC
    BUILD_EXEC --> EXEC_MAP
    
    TENSOR_ROLE --> READ_VEC
    READ_VEC --> READ_FLOAT
    READ_VEC --> READ_INDEX
```

The `FpropCache` structure [src/ngraph/util.hpp:274-280]() supports automatic differentiation by caching intermediate values between forward and backward propagation functions. The `cache_fprop` function [src/ngraph/util.cpp:200-320]() implements sophisticated graph analysis to minimize redundant computations.

The node executor types [src/ngraph/util.hpp:295-300]() provide a standardized interface for backend-specific operation implementations used in optimization passes like constant folding.

Sources: [src/ngraph/util.hpp:274-309](), [src/ngraph/util.cpp:200-320](), [src/ngraph/util.cpp:663-909]()

## Integration with nGraph Systems

Core utilities integrate throughout the nGraph architecture, providing essential infrastructure for all major subsystems:

```mermaid
graph TB
    subgraph "Frontend Systems"
        ONNX_IMPORT["ONNX Import"]
        PYTHON_API["Python API"]
        SERIALIZATION["Serialization"]
    end
    
    subgraph "Core Utilities"
        UTIL_STR["String Processing"]
        UTIL_MATH["Mathematical Ops"]
        UTIL_MEM["Memory Management"]
        UTIL_TIME["Performance Timing"]
        UTIL_TYPE["Type Safety"]
    end
    
    subgraph "Optimization Pipeline"
        CONST_FOLD["Constant Folding"]
        PASSES["Graph Passes"]
        PATTERN_MATCH["Pattern Matching"]
    end
    
    subgraph "Backend Systems"
        CPU_BACKEND["CPU Backend"]
        INTERPRETER["Interpreter"]
        CODE_GEN["Code Generation"]
    end
    
    ONNX_IMPORT --> UTIL_STR
    PYTHON_API --> UTIL_TYPE
    SERIALIZATION --> UTIL_STR
    
    CONST_FOLD --> UTIL_MATH
    PASSES --> UTIL_MEM
    PATTERN_MATCH --> UTIL_TIME
    
    CPU_BACKEND --> UTIL_MEM
    INTERPRETER --> UTIL_MATH
    CODE_GEN --> UTIL_STR
    
    UTIL_STR --> UTIL_TYPE
    UTIL_MATH --> UTIL_MEM
    UTIL_TIME --> UTIL_TYPE
```

The utilities serve as foundational infrastructure that enables efficient implementation of higher-level nGraph systems. String processing supports serialization and code generation, mathematical utilities enable safe numerical operations in optimization passes, and type-safe enumerations provide robust APIs across the entire framework.

Sources: [src/ngraph/util.hpp:1-461](), [src/ngraph/util.cpp:1-910](), [test/util.cpp:1-819]()

---

# Page: Testing and Development Tools

# Testing and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/src/ngraph/impl/__init__.py](python/src/ngraph/impl/__init__.py)
- [python/src/ngraph/runtime.py](python/src/ngraph/runtime.py)
- [python/src/pyngraph/function.cpp](python/src/pyngraph/function.cpp)
- [python/src/pyngraph/node.cpp](python/src/pyngraph/node.cpp)
- [python/src/pyngraph/runtime/backend.cpp](python/src/pyngraph/runtime/backend.cpp)
- [python/src/pyngraph/runtime/executable.cpp](python/src/pyngraph/runtime/executable.cpp)
- [src/ngraph/builder/reshape.cpp](src/ngraph/builder/reshape.cpp)
- [src/ngraph/frontend/onnx_import/op/hardmax.cpp](src/ngraph/frontend/onnx_import/op/hardmax.cpp)
- [src/ngraph/runtime/cpu/unit_test.manifest](src/ngraph/runtime/cpu/unit_test.manifest)
- [src/ngraph/runtime/gcpu/unit_test.manifest](src/ngraph/runtime/gcpu/unit_test.manifest)
- [src/ngraph/runtime/interpreter/unit_test.manifest](src/ngraph/runtime/interpreter/unit_test.manifest)
- [test/models/onnx/flatten.prototxt](test/models/onnx/flatten.prototxt)
- [test/onnx/onnx_import.in.cpp](test/onnx/onnx_import.in.cpp)
- [test/onnx/onnx_import_dyn_shapes.in.cpp](test/onnx/onnx_import_dyn_shapes.in.cpp)
- [test/onnx/onnx_import_reshape.in.cpp](test/onnx/onnx_import_reshape.in.cpp)
- [test/util/test_case.cpp](test/util/test_case.cpp)
- [test/util/test_case.hpp](test/util/test_case.hpp)

</details>



This document covers the comprehensive testing infrastructure and development tools used in nGraph. It explains the test execution framework, backend validation systems, and tools for model testing and debugging. For information about the build system infrastructure, see [Build and Infrastructure](#6). For details about specific backend implementations being tested, see [Backend and Execution](#5).

## Testing Infrastructure Overview

The nGraph testing system is built around a multi-layered architecture that supports testing across different backends, data types, and execution modes. The core framework provides unified interfaces for test execution while allowing backend-specific customizations and exclusions.

```mermaid
graph TB
    subgraph "Test Execution Layer"
        TestCase["NgraphTestCase"]
        TestRunner["Test Runner"]
        Manifest["Test Manifests"]
    end
    
    subgraph "Test Content Layer"
        ONNXTests["ONNX Import Tests"]
        UnitTests["Unit Tests"]
        DynShapeTests["Dynamic Shape Tests"]
        BackendTests["Backend-Specific Tests"]
    end
    
    subgraph "Backend Validation Layer"
        CPUBackend["CPU Backend Tests"]
        InterpreterBackend["Interpreter Tests"]
        GCPUBackend["GCPU Tests"]
        MLIRBackend["MLIR Tests"]
    end
    
    subgraph "Infrastructure Layer"
        Backends["Runtime Backends"]
        Functions["nGraph Functions"]
        Tensors["Tensor Operations"]
    end
    
    TestCase --> TestRunner
    Manifest --> TestRunner
    
    ONNXTests --> TestCase
    UnitTests --> TestCase
    DynShapeTests --> TestCase
    BackendTests --> TestCase
    
    CPUBackend --> BackendTests
    InterpreterBackend --> BackendTests
    GCPUBackend --> BackendTests
    MLIRBackend --> BackendTests
    
    TestRunner --> Backends
    TestCase --> Functions
    TestCase --> Tensors
    
    style TestCase fill:#e1f5fe
    style ONNXTests fill:#f3e5f5
    style CPUBackend fill:#e8f5e8
```

**Testing Architecture Overview**

Sources: [test/util/test_case.hpp:41-295](), [test/onnx/onnx_import.in.cpp:1-100](), [src/ngraph/runtime/cpu/unit_test.manifest:1-215]()

## Core Testing Framework

### NgraphTestCase Class

The `NgraphTestCase` class serves as the primary testing interface, providing a unified way to execute nGraph functions with various inputs and validate outputs across different backends.

```mermaid
graph LR
    subgraph "Test Setup"
        Function["Function Input"]
        Backend["Backend Selection"]
        Mode["BackendMode"]
    end
    
    subgraph "NgraphTestCase"
        Constructor["NgraphTestCase()"]
        AddInput["add_input()"]
        AddOutput["add_expected_output()"]
        Run["run()"]
        Compare["compare_values()"]
    end
    
    subgraph "Execution"
        Executable["Executable"]
        Tensors["Input/Output Tensors"]
        Results["Test Results"]
    end
    
    Function --> Constructor
    Backend --> Constructor
    Mode --> Constructor
    
    Constructor --> AddInput
    AddInput --> AddOutput
    AddOutput --> Run
    Run --> Compare
    
    Run --> Executable
    Executable --> Tensors
    Tensors --> Results
    Compare --> Results
```

**NgraphTestCase Execution Flow**

The testing framework supports both static and dynamic execution modes through the `BackendMode` enumeration:

- **STATIC**: Uses fixed shapes known at compile time
- **DYNAMIC**: Supports runtime shape determination for dynamic graphs

Key methods include:
- `add_input<T>()`: Adds typed input data with shape validation
- `add_expected_output<T>()`: Defines expected results for comparison
- `run()`: Executes the test and validates outputs with configurable tolerance
- `dump_results()`: Debug utility for printing expected vs actual values

Sources: [test/util/test_case.hpp:41-295](), [test/util/test_case.cpp:22-114]()

### Test Data Management

The framework provides flexible input/output management supporting multiple data types and shapes:

```mermaid
graph TB
    subgraph "Input Management"
        AddInputShape["add_input(shape, values)"]
        AddInputAuto["add_input(values)"]
        AddInputFile["add_input_from_file()"]
        AddMultiple["add_multiple_inputs()"]
    end
    
    subgraph "Type System"
        TypeMap["Value Comparators Map"]
        FloatComp["Float Comparator"]
        IntComp["Integer Comparator"]
        ClassComp["Class Comparator"]
    end
    
    subgraph "Output Validation"
        AddExpected["add_expected_output()"]
        ShapeCheck["Shape Validation"]
        ValueCheck["Value Comparison"]
        ToleranceCheck["Tolerance Checking"]
    end
    
    AddInputShape --> TypeMap
    AddInputAuto --> TypeMap
    AddInputFile --> TypeMap
    AddMultiple --> TypeMap
    
    TypeMap --> FloatComp
    TypeMap --> IntComp
    TypeMap --> ClassComp
    
    AddExpected --> ShapeCheck
    ShapeCheck --> ValueCheck
    ValueCheck --> ToleranceCheck
```

**Test Data Type Support Matrix**

| Element Type | Comparator | Special Handling |
|--------------|------------|------------------|
| `f16`, `bf16` | Class-based | Cast to double for comparison |
| `f32`, `f64` | Floating-point | Tolerance-based comparison |
| `i8`, `i16`, `i32`, `i64` | Integer | Exact match |
| `u8`, `u16`, `u32`, `u64` | Integer | Exact match |
| `boolean` | Character | Exact match |

Sources: [test/util/test_case.hpp:258-281](), [test/util/test_case.cpp:193-252]()

## ONNX Model Testing

### Template-Based Test Generation

The ONNX testing system uses template files that are processed to generate backend-specific tests. This allows the same test logic to be applied across multiple execution engines.

```mermaid
graph LR
    subgraph "Template System"
        Template["onnx_import.in.cpp"]
        Variables["${BACKEND_NAME}"]
        Manifest["${MANIFEST}"]
    end
    
    subgraph "Generated Tests"
        CPUTests["CPU_onnx_import.cpp"]
        InterpreterTests["INTERPRETER_onnx_import.cpp"]
        MLIRTests["MLIR_onnx_import.cpp"]
    end
    
    subgraph "Test Categories"
        CoreTests["Core ONNX Tests"]
        OperatorTests["Operator Tests"]
        DynamicTests["Dynamic Shape Tests"]
        ModelTests["Model Import Tests"]
    end
    
    Template --> CPUTests
    Template --> InterpreterTests
    Template --> MLIRTests
    
    Variables --> Template
    Manifest --> Template
    
    CPUTests --> CoreTests
    CPUTests --> OperatorTests
    InterpreterTests --> DynamicTests
    MLIRTests --> ModelTests
```

**ONNX Template Test Generation**

The template system includes several test categories:

**Core Tests**: Basic functionality like model import, output names validation, and custom operator registration
**Operator Tests**: Comprehensive coverage of ONNX operators including `Add`, `Softmax`, `MatMul`, `Reshape`, etc.
**Dynamic Shape Tests**: Tests specifically for models with dynamic input shapes
**Model Validation**: End-to-end model import and execution validation

Sources: [test/onnx/onnx_import.in.cpp:59-440](), [test/onnx/onnx_import_dyn_shapes.in.cpp:45-190]()

### Dynamic Shape Testing

Dynamic shape testing validates nGraph's ability to handle models with runtime-determined shapes:

```mermaid
graph TB
    subgraph "Dynamic Shape Test Setup"
        DynModel["Dynamic Shape Model"]
        TestCase["NgraphTestCase"]
        DynMode["BackendMode::DYNAMIC"]
    end
    
    subgraph "Shape Validation"
        PartialShape["PartialShape Input"]
        ShapeInference["Shape Inference"]
        RuntimeShape["Runtime Shape Resolution"]
    end
    
    subgraph "Execution Modes"
        StaticExec["Static Execution"]
        DynamicExec["Dynamic Execution"]
        ValidateCall["call_with_validate()"]
    end
    
    DynModel --> TestCase
    DynMode --> TestCase
    
    TestCase --> PartialShape
    PartialShape --> ShapeInference
    ShapeInference --> RuntimeShape
    
    RuntimeShape --> StaticExec
    RuntimeShape --> DynamicExec
    DynamicExec --> ValidateCall
```

**Dynamic Shape Test Framework**

Key dynamic shape test patterns:
- Models with `{?, 2}` partial shapes for batch dimension flexibility
- Rank-dynamic inputs with fully unknown shapes
- Mixed static/dynamic dimension testing
- Cross-backend validation of dynamic behavior

Sources: [test/onnx/onnx_import_dyn_shapes.in.cpp:45-190](), [test/util/test_case.hpp:33-39]()

## Backend Testing and Manifests

### Test Exclusion System

Each backend maintains a manifest file listing tests that should be excluded due to unsupported features, known issues, or platform-specific limitations.

```mermaid
graph TB
    subgraph "Manifest Structure"
        CPUManifest["cpu/unit_test.manifest"]
        InterpreterManifest["interpreter/unit_test.manifest"]
        GCPUManifest["gcpu/unit_test.manifest"]
    end
    
    subgraph "Exclusion Categories"
        NotImplemented["Not Implemented"]
        PlatformIssues["Platform Issues"]
        DataTypeSupport["Data Type Limitations"]
        DynamicShapeIssues["Dynamic Shape Issues"]
    end
    
    subgraph "Test Categories"
        CoreOps["Core Operations"]
        ONNXOps["ONNX Operations"]
        BackendSpecific["Backend-Specific"]
        FusionOps["Fusion Operations"]
    end
    
    CPUManifest --> NotImplemented
    InterpreterManifest --> PlatformIssues
    GCPUManifest --> DataTypeSupport
    
    NotImplemented --> CoreOps
    PlatformIssues --> ONNXOps
    DataTypeSupport --> BackendSpecific
    DynamicShapeIssues --> FusionOps
```

**Backend Test Exclusion Categories**

Common exclusion patterns across backends:

**CPU Backend Exclusions**:
- Shape operations (`shape_of_*`)
- Floating-point precision issues (`max_3d_to_scalar_int32`)
- ONNX dynamic operations (`onnx_top_k_opset_10`)
- Data type limitations (`clamp_float16_*`, `clamp_bfloat16_*`)

**Interpreter Backend Exclusions**:
- Dynamic shape operations
- Backend-specific optimizations
- Operations requiring evaluation (`non_zero_*`)

**GCPU Backend Exclusions**:
- Limited operation set
- Quantization operations
- Complex data type operations

Sources: [src/ngraph/runtime/cpu/unit_test.manifest:1-215](), [src/ngraph/runtime/interpreter/unit_test.manifest:1-164](), [src/ngraph/runtime/gcpu/unit_test.manifest:1-17]()

### Backend-Specific Test Categories

```mermaid
graph LR
    subgraph "CPU Backend Tests"
        CPUCore["Core Operations"]
        CPUFusion["Fusion Passes"]
        CPUMLIR["MLIR Integration"]
        CPUCodegen["Code Generation"]
    end
    
    subgraph "Interpreter Backend Tests"
        InterpCore["Reference Implementation"]
        InterpDynamic["Dynamic Shapes"]
        InterpONNX["ONNX Validation"]
    end
    
    subgraph "Test Infrastructure"
        TestManifest["Test Manifests"]
        TestExecution["Test Execution"]
        ResultValidation["Result Validation"]
    end
    
    CPUCore --> TestManifest
    CPUFusion --> TestManifest
    InterpCore --> TestManifest
    InterpDynamic --> TestManifest
    
    TestManifest --> TestExecution
    TestExecution --> ResultValidation
```

**Backend Test Organization**

The manifest system organizes tests by:
- **Operation categories**: Core math, shape manipulation, data movement
- **Backend capabilities**: Static vs dynamic shape support
- **Data type support**: FP16, BF16, integer types
- **Platform limitations**: CI build vs local execution differences

Sources: [src/ngraph/runtime/cpu/unit_test.manifest:6-68](), [src/ngraph/runtime/interpreter/unit_test.manifest:73-160]()

## Python Testing Integration

### Runtime Testing Support

The Python bindings provide comprehensive testing support through the runtime system:

```mermaid
graph TB
    subgraph "Python Test Interface"
        Runtime["ngraph.runtime()"]
        Computation["Computation"]
        BackendMode["BackendMode Enum"]
    end
    
    subgraph "Function Creation"
        PyFunction["Function"]
        PyNode["Node"]
        Parameters["Parameters"]
        Results["Results"]
    end
    
    subgraph "Execution Support"
        StaticBackend["Static Backend"]
        DynamicBackend["Dynamic Backend"]
        TensorManagement["Tensor Management"]
        Validation["Shape/Type Validation"]
    end
    
    Runtime --> Computation
    BackendMode --> Runtime
    
    PyFunction --> Computation
    PyNode --> PyFunction
    Parameters --> PyFunction
    Results --> PyFunction
    
    Computation --> StaticBackend
    Computation --> DynamicBackend
    StaticBackend --> TensorManagement
    DynamicBackend --> TensorManagement
    TensorManagement --> Validation
```

**Python Testing Components**

Key Python testing capabilities:
- **Backend abstraction**: `Backend.create()` and `Backend.create_dynamic()`
- **Function wrapping**: Conversion between Python and C++ function representations
- **Dynamic tensor support**: `create_dynamic_tensor()` for runtime shape determination
- **Type system integration**: Automatic NumPy to nGraph type conversion

Sources: [python/src/ngraph/runtime.py:38-169](), [python/src/pyngraph/runtime/backend.cpp:27-63]()

### Test Execution Patterns

```mermaid
graph LR
    subgraph "Test Data Setup"
        InputData["NumPy Arrays"]
        ExpectedOutput["Expected Results"]
        ShapeInfo["Shape Information"]
    end
    
    subgraph "Execution"
        CreateTensors["create_tensor()"]
        WriteData["write() to tensors"]
        CallFunction["executable.call()"]
        ReadResults["read() from tensors"]
    end
    
    subgraph "Validation"
        TypeConversion["Type Conversion"]
        ShapeValidation["Shape Validation"]
        ValueComparison["Value Comparison"]
    end
    
    InputData --> CreateTensors
    ShapeInfo --> CreateTensors
    CreateTensors --> WriteData
    WriteData --> CallFunction
    CallFunction --> ReadResults
    
    ReadResults --> TypeConversion
    ExpectedOutput --> ShapeValidation
    TypeConversion --> ValueComparison
```

**Python Test Execution Flow**

The Python testing framework handles:
- **Automatic type conversion**: Between NumPy dtypes and nGraph element types
- **Shape validation**: Ensuring input compatibility with function parameters
- **Memory management**: Efficient tensor creation and data transfer
- **Error handling**: Comprehensive validation with descriptive error messages

Sources: [python/src/ngraph/runtime.py:107-169](), [python/src/pyngraph/function.cpp:29-109]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/src/ngraph/impl/__init__.py](python/src/ngraph/impl/__init__.py)
- [python/src/ngraph/runtime.py](python/src/ngraph/runtime.py)
- [python/src/pyngraph/function.cpp](python/src/pyngraph/function.cpp)
- [python/src/pyngraph/node.cpp](python/src/pyngraph/node.cpp)
- [python/src/pyngraph/runtime/backend.cpp](python/src/pyngraph/runtime/backend.cpp)
- [python/src/pyngraph/runtime/executable.cpp](python/src/pyngraph/runtime/executable.cpp)
- [src/ngraph/builder/reshape.cpp](src/ngraph/builder/reshape.cpp)
- [src/ngraph/frontend/onnx_import/op/hardmax.cpp](src/ngraph/frontend/onnx_import/op/hardmax.cpp)
- [src/ngraph/runtime/cpu/unit_test.manifest](src/ngraph/runtime/cpu/unit_test.manifest)
- [src/ngraph/runtime/gcpu/unit_test.manifest](src/ngraph/runtime/gcpu/unit_test.manifest)
- [src/ngraph/runtime/interpreter/unit_test.manifest](src/ngraph/runtime/interpreter/unit_test.manifest)
- [test/models/onnx/flatten.prototxt](test/models/onnx/flatten.prototxt)
- [test/onnx/onnx_import.in.cpp](test/onnx/onnx_import.in.cpp)
- [test/onnx/onnx_import_dyn_shapes.in.cpp](test/onnx/onnx_import_dyn_shapes.in.cpp)
- [test/onnx/onnx_import_reshape.in.cpp](test/onnx/onnx_import_reshape.in.cpp)
- [test/util/test_case.cpp](test/util/test_case.cpp)
- [test/util/test_case.hpp](test/util/test_case.hpp)

</details>



This document describes the testing infrastructure used in nGraph for validating functionality across different backends, operations, and model formats. The testing system provides comprehensive coverage for both static and dynamic shapes, ONNX model import, and backend-specific optimizations.

For information about benchmarking and performance analysis, see [Benchmarking and Visualization](#7.2). For details about autodifferentiation testing, see [Autodifferentiation Testing](#7.3).

## Test Architecture Overview

The nGraph testing infrastructure consists of several interconnected components that provide comprehensive validation across multiple execution backends and operation types.

### Testing System Architecture

```mermaid
graph TB
    subgraph "Test Generation"
        ONNX_TEMPLATE["onnx_import.in.cpp<br/>Template Generator"]
        DYN_TEMPLATE["onnx_import_dyn_shapes.in.cpp<br/>Dynamic Shape Tests"]
        RESHAPE_TEMPLATE["onnx_import_reshape.in.cpp<br/>Reshape Operation Tests"]
    end
    
    subgraph "Test Infrastructure"
        NGRAPH_TEST_CASE["NgraphTestCase<br/>Core Test Framework"]
        TEST_CONTROL["test_control.hpp<br/>Test Selection"]
        ALL_CLOSE["all_close.hpp/all_close_f.hpp<br/>Result Validation"]
    end
    
    subgraph "Backend Testing"
        CPU_MANIFEST["cpu/unit_test.manifest<br/>CPU Backend Filter"]
        INTERP_MANIFEST["interpreter/unit_test.manifest<br/>Interpreter Filter"]
        GCPU_MANIFEST["gcpu/unit_test.manifest<br/>GCPU Filter"]
    end
    
    subgraph "Test Models"
        ONNX_MODELS["ONNX Test Models<br/>Serialized Zoo"]
        FLATTEN_MODEL["flatten.prototxt<br/>Example Test Model"]
    end
    
    subgraph "Execution Backends"
        CPU_BACKEND["CPU Backend"]
        INTERP_BACKEND["Interpreter Backend"]
        GCPU_BACKEND["GCPU Backend"]
    end
    
    ONNX_TEMPLATE --> NGRAPH_TEST_CASE
    DYN_TEMPLATE --> NGRAPH_TEST_CASE
    RESHAPE_TEMPLATE --> NGRAPH_TEST_CASE
    
    NGRAPH_TEST_CASE --> TEST_CONTROL
    NGRAPH_TEST_CASE --> ALL_CLOSE
    
    CPU_MANIFEST --> CPU_BACKEND
    INTERP_MANIFEST --> INTERP_BACKEND
    GCPU_MANIFEST --> GCPU_BACKEND
    
    ONNX_MODELS --> ONNX_TEMPLATE
    FLATTEN_MODEL --> ONNX_MODELS
    
    NGRAPH_TEST_CASE --> CPU_BACKEND
    NGRAPH_TEST_CASE --> INTERP_BACKEND
    NGRAPH_TEST_CASE --> GCPU_BACKEND
```

Sources: [test/onnx/onnx_import.in.cpp](), [test/util/test_case.hpp](), [src/ngraph/runtime/cpu/unit_test.manifest](), [src/ngraph/runtime/interpreter/unit_test.manifest](), [src/ngraph/runtime/gcpu/unit_test.manifest]()

## NgraphTestCase Framework

The core testing infrastructure is built around the `NgraphTestCase` class, which provides a unified interface for executing computational graphs and validating results across different backends.

### Test Case Execution Flow

```mermaid
graph TD
    START["Test Start"] --> CREATE_CASE["NgraphTestCase(function, backend, mode)"]
    CREATE_CASE --> ADD_INPUTS["add_input<T>(shape, values)"]
    ADD_INPUTS --> ADD_EXPECTED["add_expected_output<T>(shape, expected)"]
    ADD_EXPECTED --> RUN["run(tolerance_bits)"]
    
    RUN --> COMPILE["backend->compile(function)"]
    COMPILE --> CREATE_TENSORS["Create Input/Output Tensors"]
    CREATE_TENSORS --> EXECUTE["executable->call_with_validate()"]
    
    EXECUTE --> VALIDATE_SHAPE["Validate Output Shapes"]
    VALIDATE_SHAPE --> COMPARE_VALUES["compare_values<T>()"]
    
    COMPARE_VALUES --> FLOAT_COMPARE{"Floating Point?"}
    FLOAT_COMPARE -->|Yes| ALL_CLOSE_F["all_close_f(expected, result, tolerance)"]
    FLOAT_COMPARE -->|No| ALL_CLOSE["all_close(expected, result)"]
    
    ALL_CLOSE_F --> RESULT["Return AssertionResult"]
    ALL_CLOSE --> RESULT
    
    RESULT --> SUCCESS{"Success?"}
    SUCCESS -->|Yes| CLEANUP["Cleanup & Reset"]
    SUCCESS -->|No| FAILURE["Test Failure"]
    
    CLEANUP --> END["Test End"]
    FAILURE --> END
```

Sources: [test/util/test_case.hpp:190](), [test/util/test_case.cpp:52-107]()

### Backend Mode Support

The `NgraphTestCase` class supports both static and dynamic execution modes through the `BackendMode` enum:

| Mode | Description | Usage |
|------|-------------|-------|
| `STATIC` | Traditional static shape execution | Standard operation testing |
| `DYNAMIC` | Dynamic shape-aware execution | Testing with variable input shapes |

The framework automatically handles tensor creation and validation based on the selected mode:

- **Static Mode**: Creates tensors with fixed shapes using `create_tensor()`
- **Dynamic Mode**: Creates dynamic tensors using `create_dynamic_tensor()` and validates with `call_with_validate()`

Sources: [test/util/test_case.hpp:33-39](), [test/util/test_case.cpp:27-49]()

## Test Manifest System

Each backend maintains a test manifest file that specifies which tests should be skipped due to backend-specific limitations or unimplemented features.

### Manifest File Structure

```mermaid
graph LR
    subgraph "CPU Backend Manifest"
        CPU_SKIP["Skipped Tests<br/>- shape_of_scalar<br/>- non_zero operations<br/>- f16/bf16 clamp<br/>- ONNX dynamic shapes"]
        CPU_SECTIONS["Test Categories<br/>- CPU<br/>- CPU_MLIR<br/>- CPU_CODEGEN"]
    end
    
    subgraph "Interpreter Backend Manifest"
        INTERP_SKIP["Specialized Tests<br/>- Dynamic shape tests<br/>- ONNX dynamic models<br/>- Backend-specific ops"]
        INTERP_COVERAGE["Comprehensive Coverage<br/>- Reference implementation<br/>- Validation baseline"]
    end
    
    subgraph "GCPU Backend Manifest"
        GCPU_SKIP["Limited Tests<br/>- Minimal test set<br/>- Basic operations<br/>- Non-zero ops"]
        GCPU_FOCUS["Focus Areas<br/>- Core functionality<br/>- ONNX compatibility"]
    end
    
    CPU_SKIP --> TEST_FILTER["Test Filtering Logic"]
    INTERP_SKIP --> TEST_FILTER
    GCPU_SKIP --> TEST_FILTER
    
    TEST_FILTER --> EXECUTION["Test Execution"]
```

The manifest files use a simple text format where each line represents a test to skip:

- **CPU Manifest**: Contains backend-specific exclusions for unimplemented operations, dynamic shape limitations, and precision-specific tests
- **Interpreter Manifest**: Focuses on comprehensive testing as the reference backend
- **GCPU Manifest**: Minimal test set for the experimental GCPU backend

Sources: [src/ngraph/runtime/cpu/unit_test.manifest:1-215](), [src/ngraph/runtime/interpreter/unit_test.manifest:1-164](), [src/ngraph/runtime/gcpu/unit_test.manifest:1-17]()

## ONNX Import Testing

The ONNX import testing system provides comprehensive validation of model import functionality using template-based test generation.

### ONNX Test Generation Process

```mermaid
graph TD
    subgraph "Test Templates"
        ONNX_IN["onnx_import.in.cpp<br/>Main Test Template"]
        DYN_IN["onnx_import_dyn_shapes.in.cpp<br/>Dynamic Shape Template"]
        RESHAPE_IN["onnx_import_reshape.in.cpp<br/>Reshape Template"]
    end
    
    subgraph "Template Processing"
        BACKEND_SUBST["Backend Substitution<br/>${BACKEND_NAME}"]
        MANIFEST_SUBST["Manifest Substitution<br/>${MANIFEST}"]
        TOLERANCE_SUBST["Tolerance Substitution<br/>${BACKEND_NAME}_TOLERANCE_BITS"]
    end
    
    subgraph "Generated Tests"
        CPU_TESTS["CPU ONNX Tests"]
        INTERP_TESTS["Interpreter ONNX Tests"]
        GCPU_TESTS["GCPU ONNX Tests"]
    end
    
    subgraph "Test Execution"
        IMPORT_MODEL["onnx_import::import_onnx_model()"]
        CREATE_TEST_CASE["NgraphTestCase(function, backend)"]
        ADD_INPUTS["add_input/add_multiple_inputs"]
        RUN_VALIDATION["run() with tolerance"]
    end
    
    ONNX_IN --> BACKEND_SUBST
    DYN_IN --> BACKEND_SUBST
    RESHAPE_IN --> BACKEND_SUBST
    
    BACKEND_SUBST --> MANIFEST_SUBST
    MANIFEST_SUBST --> TOLERANCE_SUBST
    
    TOLERANCE_SUBST --> CPU_TESTS
    TOLERANCE_SUBST --> INTERP_TESTS
    TOLERANCE_SUBST --> GCPU_TESTS
    
    CPU_TESTS --> IMPORT_MODEL
    INTERP_TESTS --> IMPORT_MODEL
    GCPU_TESTS --> IMPORT_MODEL
    
    IMPORT_MODEL --> CREATE_TEST_CASE
    CREATE_TEST_CASE --> ADD_INPUTS
    ADD_INPUTS --> RUN_VALIDATION
```

Sources: [test/onnx/onnx_import.in.cpp:54](), [test/onnx/onnx_import_dyn_shapes.in.cpp:43]()

### Key ONNX Test Categories

The ONNX testing infrastructure covers several major categories:

| Category | Template File | Purpose |
|----------|---------------|---------|
| **Core Operations** | `onnx_import.in.cpp` | Basic operation import and execution |
| **Dynamic Shapes** | `onnx_import_dyn_shapes.in.cpp` | Variable input shape handling |
| **Reshape Operations** | `onnx_import_reshape.in.cpp` | Tensor reshaping and transformation |

Each test follows a consistent pattern:
1. Import ONNX model using `onnx_import::import_onnx_model()`
2. Create test case with `NgraphTestCase(function, backend)`
3. Add input data and expected outputs
4. Execute with appropriate tolerance settings

Sources: [test/onnx/onnx_import.in.cpp:60-71](), [test/onnx/onnx_import_dyn_shapes.in.cpp:87-120]()

## Dynamic Shape Testing

The testing infrastructure provides specialized support for dynamic shape validation, allowing tests to validate operations with variable input dimensions.

### Dynamic Shape Test Flow

```mermaid
graph TD
    DYNAMIC_MODEL["Dynamic Shape ONNX Model<br/>ab_plus_c.prototxt"] --> IMPORT["import_onnx_model()"]
    IMPORT --> VALIDATE_PSHAPE["Validate PartialShape<br/>input_pshape.is_dynamic()"]
    
    VALIDATE_PSHAPE --> CREATE_DYNAMIC["NgraphTestCase(function, backend, DYNAMIC)"]
    CREATE_DYNAMIC --> MULTI_BATCH["Multiple Batch Testing<br/>for batch in 1..NUM_BATCHES_TO_TEST"]
    
    MULTI_BATCH --> SHAPE_LOOP["for each shape {batch, 2}"]
    SHAPE_LOOP --> ADD_INPUT["add_input<T>(shape, values)"]
    ADD_INPUT --> ADD_EXPECTED["add_expected_output<T>(shape, expected)"]
    ADD_EXPECTED --> RUN_DYNAMIC["run() with dynamic validation"]
    
    RUN_DYNAMIC --> CALL_VALIDATE["executable->call_with_validate()"]
    CALL_VALIDATE --> VALIDATE_RESULTS["Validate dynamic results"]
    
    VALIDATE_RESULTS --> NEXT_BATCH{"More batches?"}
    NEXT_BATCH -->|Yes| MULTI_BATCH
    NEXT_BATCH -->|No| COMPLETE["Test Complete"]
```

Sources: [test/onnx/onnx_import_dyn_shapes.in.cpp:82-120](), [test/util/test_case.hpp:33-39]()

## Result Validation System

The testing framework employs sophisticated result validation that handles different data types and precision requirements.

### Validation Type Dispatch

The `NgraphTestCase` class uses a type-based validation system that automatically selects appropriate comparison functions:

```mermaid
graph TD
    COMPARE_START["compare_values<T>()"] --> TYPE_CHECK{"Element Type"}
    
    TYPE_CHECK -->|"Floating Point<br/>(float, double)"| FLOAT_PATH["Floating Point Validation"]
    TYPE_CHECK -->|"Integral<br/>(int8, int32, etc.)"| INT_PATH["Integral Validation"]
    TYPE_CHECK -->|"Custom Classes<br/>(float16, bfloat16)"| CLASS_PATH["Class Type Validation"]
    
    FLOAT_PATH --> ALL_CLOSE_F_CALL["all_close_f(expected, result, tolerance_bits)"]
    INT_PATH --> ALL_CLOSE_CALL["all_close(expected, result)"]
    CLASS_PATH --> CAST_DOUBLE["Cast to double precision"]
    
    CAST_DOUBLE --> ALL_CLOSE_F_CALL
    
    ALL_CLOSE_F_CALL --> RESULT["AssertionResult"]
    ALL_CLOSE_CALL --> RESULT
```

The validation system supports:
- **Floating Point Types**: Uses tolerance-based comparison with configurable bit precision
- **Integral Types**: Exact value comparison
- **Half Precision Types**: Automatic casting to double for comparison

Sources: [test/util/test_case.hpp:194-252](), [test/util/test_case.hpp:266-280]()

## Python Testing Integration

The testing infrastructure integrates with Python bindings to enable testing of the Python API alongside the C++ core.

### Python-C++ Test Bridge

The Python testing system provides mechanisms for:
- Function capsule serialization for cross-language testing
- Runtime backend creation with dynamic/static modes
- Computation execution with NumPy array integration

Key Python testing components:
- `Backend.create()` and `Backend.create_dynamic()` for backend instantiation
- `Computation` class for Python-side test execution
- Automatic dtype conversion and shape validation

Sources: [python/src/pyngraph/function.cpp:72-108](), [python/src/pyngraph/runtime/backend.cpp:27-37](), [python/src/ngraph/runtime.py:31-36]()

---

# Page: Benchmarking and Visualization

# Benchmarking and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/pass/constant_to_broadcast.cpp](src/ngraph/pass/constant_to_broadcast.cpp)
- [src/ngraph/pass/manager_state.hpp](src/ngraph/pass/manager_state.hpp)
- [src/ngraph/pass/visualize_tree.cpp](src/ngraph/pass/visualize_tree.cpp)
- [src/ngraph/pass/visualize_tree.hpp](src/ngraph/pass/visualize_tree.hpp)
- [src/ngraph/runtime/gcpu/gcpu_backend.cpp](src/ngraph/runtime/gcpu/gcpu_backend.cpp)
- [src/ngraph/runtime/gcpu/gcpu_backend.hpp](src/ngraph/runtime/gcpu/gcpu_backend.hpp)
- [src/runtime/gpu/gpu_backend.cpp](src/runtime/gpu/gpu_backend.cpp)
- [src/runtime/gpu/gpu_backend.hpp](src/runtime/gpu/gpu_backend.hpp)
- [src/tools/nbench/CMakeLists.txt](src/tools/nbench/CMakeLists.txt)
- [src/tools/nbench/benchmark.cpp](src/tools/nbench/benchmark.cpp)
- [src/tools/nbench/benchmark.hpp](src/tools/nbench/benchmark.hpp)
- [src/tools/nbench/benchmark_pipelined.cpp](src/tools/nbench/benchmark_pipelined.cpp)
- [src/tools/nbench/benchmark_pipelined.hpp](src/tools/nbench/benchmark_pipelined.hpp)
- [src/tools/nbench/benchmark_utils.hpp](src/tools/nbench/benchmark_utils.hpp)
- [src/tools/nbench/nbench.cpp](src/tools/nbench/nbench.cpp)

</details>



This document covers the performance benchmarking and graph visualization tools available in nGraph. The benchmarking system provides comprehensive performance analysis capabilities through the `nbench` tool, while the visualization system enables graphical representation of computational graphs for debugging and analysis purposes.

For information about the testing infrastructure and validation systems, see [Testing Infrastructure](#7.1). For details about optimization passes that may affect performance, see [Optimization System](#4).

## Overview

The nGraph benchmarking and visualization system consists of two primary components:

1. **NBench Benchmarking Tool** - A comprehensive command-line utility for performance measurement and analysis
2. **Graph Visualization System** - A pass-based system for generating visual representations of computational graphs

These tools are designed to work together to provide insights into both performance characteristics and structural properties of nGraph models.

## NBench Benchmarking Tool

The `nbench` tool provides a complete benchmarking solution for nGraph models, supporting multiple execution modes, backend comparison, and detailed performance analysis.

```mermaid
graph TB
    subgraph "NBench Tool Architecture"
        CLI["nbench CLI<br/>Command Line Interface"]
        MAIN["main()<br/>nbench.cpp"]
        BENCH_REGULAR["run_benchmark()<br/>benchmark.cpp"]
        BENCH_PIPELINE["run_benchmark_pipelined()<br/>benchmark_pipelined.cpp"]
        UTILS["Benchmark Utils<br/>benchmark_utils.cpp"]
    end
    
    subgraph "Model Input"
        JSON_MODEL["Serialized nGraph Model<br/>.json files"]
        MODEL_DIR["Model Directory<br/>Batch Processing"]
    end
    
    subgraph "Backend Execution"
        CPU_BACKEND["CPU Backend"]
        GPU_BACKEND["GPU Backend"] 
        INTERP_BACKEND["Interpreter Backend"]
        GCPU_BACKEND["GCPU Backend"]
    end
    
    subgraph "Performance Analysis"
        PERF_COUNTERS["PerformanceCounter<br/>Runtime Metrics"]
        PERF_SHAPE["PerfShape<br/>Shape-aware Metrics"]
        AGGREGATION["Performance Aggregation<br/>Op-level Statistics"]
        TIMING_DETAIL["Detailed Timing<br/>Per-operation Analysis"]
    end
    
    subgraph "Output & Reporting"
        CONSOLE_OUTPUT["Console Output<br/>Timing Results"]
        STATISTICS["Op Statistics<br/>Memory Usage"]
        RESULT_DUMP["Result Tensors<br/>Validation Data"]
    end
    
    CLI --> MAIN
    MAIN --> JSON_MODEL
    MAIN --> MODEL_DIR
    MAIN --> BENCH_REGULAR
    MAIN --> BENCH_PIPELINE
    BENCH_REGULAR --> UTILS
    BENCH_PIPELINE --> UTILS
    
    BENCH_REGULAR --> CPU_BACKEND
    BENCH_REGULAR --> GPU_BACKEND
    BENCH_REGULAR --> INTERP_BACKEND
    BENCH_REGULAR --> GCPU_BACKEND
    
    CPU_BACKEND --> PERF_COUNTERS
    GPU_BACKEND --> PERF_COUNTERS
    INTERP_BACKEND --> PERF_COUNTERS
    GCPU_BACKEND --> PERF_COUNTERS
    
    PERF_COUNTERS --> PERF_SHAPE
    PERF_SHAPE --> AGGREGATION
    AGGREGATION --> TIMING_DETAIL
    
    TIMING_DETAIL --> CONSOLE_OUTPUT
    MAIN --> STATISTICS
    BENCH_REGULAR --> RESULT_DUMP
```

Sources: [src/tools/nbench/nbench.cpp:1-488](), [src/tools/nbench/benchmark.cpp:1-185](), [src/tools/nbench/benchmark_pipelined.cpp:1-191]()

### Core Benchmarking Components

#### PerfShape Class

The `PerfShape` class extends the basic `PerformanceCounter` to include shape information for more detailed analysis:

```cpp
class PerfShape : public ngraph::runtime::PerformanceCounter
{
public:
    PerfShape(const runtime::PerformanceCounter& p, Shape s);
    Shape shape;
};
```

This enables shape-aware performance analysis and aggregation of timing data by operation type and tensor dimensions.

Sources: [src/tools/nbench/nbench.cpp:51-60]()

#### Benchmarking Modes

NBench supports two execution modes:

1. **Regular Benchmarking** - Sequential execution with optional data copying and result validation
2. **Pipelined Benchmarking** - Double-buffered execution for higher throughput analysis

The pipelined mode uses a `TensorCollection` structure to manage multiple sets of input/output tensors:

```cpp
class TensorCollection
{
public:
    vector<shared_ptr<runtime::HostTensor>> parameter_data;
    vector<shared_ptr<runtime::HostTensor>> result_data;
    vector<shared_ptr<runtime::Tensor>> input_tensors;
    vector<shared_ptr<runtime::Tensor>> output_tensors;
};
```

Sources: [src/tools/nbench/benchmark_pipelined.cpp:34-44]()

### Command Line Interface

NBench provides extensive command-line options for customizing benchmark execution:

| Option | Purpose | Default |
|--------|---------|---------|
| `-f, --file` | Serialized model file | Required |
| `-b, --backend` | Backend to use | CPU |
| `-i, --iterations` | Number of iterations | 10 |
| `-w, --warmup_iterations` | Warmup iterations | 1 |
| `-s, --statistics` | Display op statistics | false |
| `--timing_detail` | Detailed timing analysis | false |
| `-v, --visualize` | Generate visualization | false |
| `--double_buffer` | Use pipelined mode | false |
| `--dump_results` | Output result tensors | false |

Sources: [src/tools/nbench/nbench.cpp:174-256]()

### Performance Analysis Functions

NBench provides comprehensive performance analysis through aggregation functions:

#### Timing Aggregation

```cpp
multimap<size_t, string> aggregate_timing(const vector<PerfShape>& perf_data);
multimap<size_t, string> aggregate_timing_details(const vector<PerfShape>& perf_data);
```

These functions aggregate performance data by operation type and shape, providing insights into where computational time is spent.

#### Statistics Collection

The statistics mode provides detailed memory usage and operation counts:

- Total constant, parameter, result, and temporary memory usage
- Operation counts by type and shape
- Memory pool analysis with reuse calculations
- Element type usage analysis

Sources: [src/tools/nbench/nbench.cpp:83-155](), [src/tools/nbench/nbench.cpp:341-430]()

## Graph Visualization System

The visualization system generates graphical representations of nGraph computational graphs using the Graphviz DOT format. The system is implemented as a pass that can be integrated into the optimization pipeline.

```mermaid
graph TB
    subgraph "Visualization Pass Architecture"
        VIZ_PASS["VisualizeTree Pass<br/>ModulePass"]
        HEIGHT_MAP["HeightMap<br/>Jump Distance Analysis"]
        NODE_ATTRS["Node Attributes<br/>DOT Generation"]
        EDGE_PROCESSING["Edge Processing<br/>Skip Distance Logic"]
    end
    
    subgraph "Graph Analysis Algorithms"
        TOPO_SORT["Topological Sort<br/>Results-first Order"]
        JUMP_CALC["Jump Distance<br/>Calculation"]
        EDGE_TRIMMING["Edge Trimming<br/>Long Skip Reduction"]
        NODE_FLOATING["Node Floating<br/>Parameter/Constant"]
    end
    
    subgraph "DOT Generation"
        DOT_BUILDER["DOT File Builder<br/>Graphviz Format"]
        ATTR_GEN["Attribute Generation<br/>Node Styling"]
        LABEL_GEN["Label Generation<br/>Type/Shape Info"]
        EDGE_LABELS["Edge Labels<br/>Port Information"]
    end
    
    subgraph "Output Formats"
        DOT_FILE["DOT File<br/>.dot format"]
        PDF_OUTPUT["PDF Output<br/>Graphviz Rendering"]
        PNG_OUTPUT["PNG Output<br/>Image Format"]
        SVG_OUTPUT["SVG Output<br/>Vector Format"]
    end
    
    VIZ_PASS --> HEIGHT_MAP
    VIZ_PASS --> NODE_ATTRS
    VIZ_PASS --> EDGE_PROCESSING
    
    HEIGHT_MAP --> TOPO_SORT
    TOPO_SORT --> JUMP_CALC
    JUMP_CALC --> EDGE_TRIMMING
    EDGE_PROCESSING --> NODE_FLOATING
    
    NODE_ATTRS --> DOT_BUILDER
    EDGE_PROCESSING --> ATTR_GEN
    ATTR_GEN --> LABEL_GEN
    EDGE_PROCESSING --> EDGE_LABELS
    
    DOT_BUILDER --> DOT_FILE
    DOT_FILE --> PDF_OUTPUT
    DOT_FILE --> PNG_OUTPUT  
    DOT_FILE --> SVG_OUTPUT
```

Sources: [src/ngraph/pass/visualize_tree.cpp:1-513](), [src/ngraph/pass/visualize_tree.hpp:1-70]()

### VisualizeTree Pass

The `VisualizeTree` class implements the core visualization functionality:

```cpp
class VisualizeTree : public ModulePass
{
public:
    using node_modifiers_t = 
        std::function<void(const Node& node, std::vector<std::string>& attributes)>;
    
    VisualizeTree(const std::string& file_name,
                  node_modifiers_t nm = nullptr,
                  bool dot_only = false);
    
    bool run_on_module(std::vector<std::shared_ptr<ngraph::Function>>&) override;
};
```

The pass supports customization through node modifier functions that can adjust the visual attributes of specific nodes.

Sources: [src/ngraph/pass/visualize_tree.hpp:41-49]()

### Graph Readability Algorithms

The visualization system implements sophisticated algorithms to improve graph readability:

#### Jump Distance Analysis

The system calculates "jump distances" between nodes to identify edges that span many levels in the graph hierarchy. Long-distance edges are visually simplified to reduce routing complexity.

```cpp
class HeightMap
{
public:
    HeightMap(std::set<Node*> initials);
    void absorb(const HeightMap& other);
    int64_t max_jump_to(const HeightMap& target);
};
```

The `HeightMap` class tracks the maximum path length from each node to result nodes, enabling jump distance calculation.

Sources: [src/ngraph/pass/visualize_tree.cpp:117-154]()

#### Edge Trimming Strategy

Edges with jump distances exceeding the threshold (`max_jump_distance = 20`) are replaced with send/receive node pairs to improve visual clarity:

- **Send nodes** (green) - Mark the source of long-distance connections
- **Receive nodes** (red) - Mark the destination of long-distance connections

This approach maintains graph connectivity information while reducing visual complexity.

Sources: [src/ngraph/pass/visualize_tree.cpp:115](), [src/ngraph/pass/visualize_tree.cpp:270-289]()

#### Node Floating

Parameters and constants with high out-degree are "floated" - replicated at each usage site rather than shown as single nodes with many outgoing edges. This reduces routing pressure and improves readability.

Sources: [src/ngraph/pass/visualize_tree.cpp:260-269]()

### DOT Attribute Generation

The visualization system generates rich DOT attributes for nodes and edges:

#### Node Attributes

```cpp
string get_attributes(shared_ptr<Node> node);
```

Generates HTML-like table labels containing:
- Node name and type
- Input/output port information with types and shapes
- Element type details
- Shape information using `pretty_partial_shape()`

#### Edge Labels

```cpp
string label_edge(const Output<Node>& output, 
                  const std::shared_ptr<Node>& dst, 
                  int64_t jump_distance);
```

Creates edge labels showing:
- Output port to input port connections (`output_idx-input_idx`)
- Jump distance information (when enabled via environment variable)

Sources: [src/ngraph/pass/visualize_tree.cpp:346-470](), [src/ngraph/pass/visualize_tree.cpp:156-179]()

## Integration with NBench

The benchmarking and visualization systems are integrated to provide comprehensive analysis capabilities:

### Visualization in NBench

NBench can invoke visualization during benchmarking:

```cpp
if (visualize)
{
    shared_ptr<Function> f = deserialize(model);
    string model_file_name = file_name + (dot_file ? ".dot" : visualize_output_format);
    
    pass::Manager pass_manager;
    pass_manager.register_pass<pass::VisualizeTree>(model_file_name, nullptr, dot_file);
    pass_manager.run_passes(f);
}
```

This enables visual inspection of the computational graph alongside performance analysis.

Sources: [src/tools/nbench/nbench.cpp:329-340]()

### Statistics and Memory Analysis

NBench provides detailed statistics that complement visualization:

```cpp
// Memory usage analysis
size_t total_constant_bytes = 0;
size_t total_parameter_bytes = 0;
size_t total_result_bytes = 0;
size_t total_temporary_bytes = 0;

// Operation counting by type and shape
unordered_map<string, size_t> op_list;
string shape_name = "{" + join(node->get_output_shape(0)) + "}";
op_list[op_name + shape_name]++;
```

This information helps identify memory bottlenecks and operation distribution patterns visible in the graph visualization.

Sources: [src/tools/nbench/nbench.cpp:353-376]()

## Build System Integration

The benchmarking tools are integrated into the nGraph build system through CMake:

```cmake
set (SRC
    nbench.cpp
    benchmark.cpp
    benchmark_pipelined.cpp
    benchmark_utils.cpp
)

add_executable(nbench ${SRC})
target_link_libraries(nbench PRIVATE ngraph Threads::Threads)
```

The build system conditionally links backend libraries based on configuration:

- CPU backend (`cpu_backend`)
- GPU backend (`gpu_backend`) 
- Interpreter backend (`interpreter_backend`)
- Generic CPU backend (`gcpu_backend`)

Sources: [src/tools/nbench/CMakeLists.txt:17-44]()

## Usage Examples

### Basic Benchmarking

```bash
# Benchmark a single model with CPU backend
nbench -f model.json -b CPU -i 100

# Benchmark with detailed timing and statistics
nbench -f model.json -b CPU -i 100 --timing_detail -s

# Benchmark directory of models
nbench -d models/ -b CPU -i 50
```

### Visualization Generation

```bash
# Generate PDF visualization
nbench -f model.json --visualize

# Generate DOT file only
nbench -f model.json --visualize --dot

# Generate PNG format
nbench -f model.json --visualize png
```

### Advanced Options

```bash
# Pipelined benchmarking for throughput analysis
nbench -f model.json -b CPU --double_buffer -i 1000

# Disable data copying for pure compute timing
nbench -f model.json -b CPU --no_copy_data -i 100

# Dump result tensors for validation
nbench -f model.json -b CPU --dump_results
```

The benchmarking and visualization tools provide comprehensive capabilities for analyzing nGraph model performance and structure, supporting both development workflows and production optimization efforts.

Sources: [src/tools/nbench/nbench.cpp:275-296]()

---

# Page: Autodifferentiation Testing

# Autodifferentiation Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/coordinate_transform.cpp](src/ngraph/coordinate_transform.cpp)
- [src/ngraph/coordinate_transform.hpp](src/ngraph/coordinate_transform.hpp)
- [test/backend_performance.cpp](test/backend_performance.cpp)
- [test/ref_generators/generate_convolution_ref.py](test/ref_generators/generate_convolution_ref.py)
- [test/util/autodiff/backprop_derivative.hpp](test/util/autodiff/backprop_derivative.hpp)
- [test/util/autodiff/numeric_compare.hpp](test/util/autodiff/numeric_compare.hpp)
- [test/util/autodiff/numeric_derivative.hpp](test/util/autodiff/numeric_derivative.hpp)

</details>



## Purpose and Scope

The autodifferentiation testing system provides validation infrastructure to ensure the correctness of nGraph's automatic differentiation (backpropagation) implementation. This system compares symbolic derivatives computed through backpropagation against numerically computed derivatives, which serve as ground truth references. The system is primarily used to validate gradient computations for optimization passes and operations that support autodifferentiation.

For general testing infrastructure, see [Testing Infrastructure](#7.1). For benchmarking and performance analysis tools, see [Benchmarking and Visualization](#7.2).

## Testing Approach Overview

The autodifferentiation testing system employs a dual-validation approach that compares two methods of computing derivatives:

1. **Symbolic derivatives** - Computed using nGraph's backpropagation system via the `Adjoints` class
2. **Numerical derivatives** - Computed using finite difference approximation as ground truth

```mermaid
graph TB
    subgraph "Input Function"
        FUNC["Function f(x)"]
        PARAMS["ParameterVector"]
        ARGS["Input Tensors"]
    end
    
    subgraph "Symbolic Path"
        ADJOINTS["Adjoints Class"]
        BACKPROP["backprop_derivative()"]
        SYM_RESULT["Symbolic Derivatives"]
    end
    
    subgraph "Numerical Path"
        NUMERIC["numeric_derivative()"]
        FINITE_DIFF["Finite Difference<br/>f(x+δ) - f(x) / δ"]
        NUM_RESULT["Numerical Derivatives"]
    end
    
    subgraph "Validation"
        COMPARE["autodiff_numeric_compare()"]
        ALL_CLOSE["all_close() Validation"]
        RESULT["Pass/Fail Result"]
    end
    
    FUNC --> BACKPROP
    FUNC --> NUMERIC
    PARAMS --> BACKPROP
    PARAMS --> NUMERIC
    ARGS --> BACKPROP
    ARGS --> NUMERIC
    
    BACKPROP --> ADJOINTS
    ADJOINTS --> SYM_RESULT
    
    NUMERIC --> FINITE_DIFF
    FINITE_DIFF --> NUM_RESULT
    
    SYM_RESULT --> COMPARE
    NUM_RESULT --> COMPARE
    COMPARE --> ALL_CLOSE
    ALL_CLOSE --> RESULT
```

Sources: [test/util/autodiff/backprop_derivative.hpp:1-228](), [test/util/autodiff/numeric_derivative.hpp:1-110](), [test/util/autodiff/numeric_compare.hpp:1-176]()

## Core Components

### Backpropagation Derivative System

The symbolic derivative computation is handled by the `backprop_derivative` template function, which leverages nGraph's automatic differentiation infrastructure:

```mermaid
graph LR
    subgraph "backprop_derivative Function"
        INPUT_F["std::shared_ptr<Function> f"]
        INPUT_ARGS["vector<Tensor> f_input_args"]
        INDEP_PARAMS["ParameterVector indep_params"]
    end
    
    subgraph "Adjoint Construction"
        C_PARAM["Parameter c_param<br/>(adjoint)"]
        ADJOINTS_CLASS["Adjoints(f->output(0), c_param)"]
        DF_OUTPUTS["df_output_params<br/>(backprop outputs)"]
    end
    
    subgraph "Function Creation"
        DF_FUNCTION["Function df<br/>(derivative function)"]
        CACHE_SYSTEM["cache_fprop()<br/>(forward/backward cache)"]
    end
    
    subgraph "Execution"
        GET_AUTODIFF["get_autodiff()<br/>(iterate through adjoint)"]
        VALIDATION["Cache vs Non-cache<br/>Comparison"]
    end
    
    INPUT_F --> C_PARAM
    INPUT_ARGS --> ADJOINTS_CLASS
    INDEP_PARAMS --> DF_OUTPUTS
    
    C_PARAM --> ADJOINTS_CLASS
    ADJOINTS_CLASS --> DF_OUTPUTS
    DF_OUTPUTS --> DF_FUNCTION
    DF_FUNCTION --> CACHE_SYSTEM
    
    CACHE_SYSTEM --> GET_AUTODIFF
    GET_AUTODIFF --> VALIDATION
```

The `backprop_derivative` function creates an adjoint parameter for each output element and uses the `Adjoints` class to compute gradients with respect to independent parameters.

Sources: [test/util/autodiff/backprop_derivative.hpp:129-225]()

### Numerical Derivative System

The `numeric_derivative` function provides ground truth derivatives using finite difference approximation:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Input perturbation** | Increments each input element by delta | [test/util/autodiff/numeric_derivative.hpp:84-88]() |
| **Function evaluation** | Computes f(x+δ) for each perturbed input | [test/util/autodiff/numeric_derivative.hpp:89]() |
| **Difference calculation** | Computes (f(x+δ) - f(x)) / δ | [test/util/autodiff/numeric_derivative.hpp:94-100]() |
| **Result assembly** | Builds derivative tensor with shape concat(y.shape, x.shape) | [test/util/autodiff/numeric_derivative.hpp:52-55]() |

Sources: [test/util/autodiff/numeric_derivative.hpp:35-107]()

### Comparison and Validation

The `autodiff_numeric_compare` function orchestrates the validation process:

```mermaid
graph TB
    subgraph "Backend Setup"
        INTERP_BACKEND["INTERPRETER Backend<br/>(for numerical)"]
        TEST_BACKEND["Target Backend<br/>(for symbolic)"]
    end
    
    subgraph "Derivative Computation"
        NUM_COMP["numeric_derivative()<br/>(INTERPRETER)"]
        SYM_COMP["backprop_derivative()<br/>(Target Backend)"]
    end
    
    subgraph "Result Comparison"
        TENSOR_CONVERT["Convert to HostTensor"]
        ALL_CLOSE_CHECK["ngraph::test::all_close()<br/>(rtol, atol validation)"]
        ASSERT_RESULT["::testing::AssertionResult"]
    end
    
    INTERP_BACKEND --> NUM_COMP
    TEST_BACKEND --> SYM_COMP
    
    NUM_COMP --> TENSOR_CONVERT
    SYM_COMP --> TENSOR_CONVERT
    TENSOR_CONVERT --> ALL_CLOSE_CHECK
    ALL_CLOSE_CHECK --> ASSERT_RESULT
```

The comparison uses the INTERPRETER backend for numerical derivatives to ensure consistency, while the target backend being tested computes symbolic derivatives.

Sources: [test/util/autodiff/numeric_compare.hpp:28-76]()

## Integration with Test Generation

The autodifferentiation testing is integrated into generated test cases, particularly for operations like convolution:

```mermaid
graph LR
    subgraph "Test Generation"
        PYTHON_GEN["generate_convolution_ref.py"]
        TEST_TEMPLATE["C++ Test Template"]
    end
    
    subgraph "Generated Test"
        FORWARD_TEST["Forward Pass Validation"]
        AUTODIFF_TEST["autodiff_numeric_compare<float>()"]
        SELECTIVE_PARAMS["Selective Parameter Testing"]
    end
    
    subgraph "Test Execution"
        MAKE_GRAPH["make_graph() Lambda"]
        TENSOR_ARGS["Input Tensors {a, b}"]
        TOLERANCE["Tolerance (.01f, .01f)"]
    end
    
    PYTHON_GEN --> TEST_TEMPLATE
    TEST_TEMPLATE --> FORWARD_TEST
    TEST_TEMPLATE --> AUTODIFF_TEST
    
    AUTODIFF_TEST --> MAKE_GRAPH
    AUTODIFF_TEST --> TENSOR_ARGS
    AUTODIFF_TEST --> TOLERANCE
    
    SELECTIVE_PARAMS --> AUTODIFF_TEST
```

Test generation includes autodifferentiation validation through template insertion at line 290 of the generated tests:

`EXPECT_TRUE(autodiff_numeric_compare<float>(backend.get(), make_graph, {a, b}, .01f, .01f));`

Sources: [test/ref_generators/generate_convolution_ref.py:290]()

## Caching and Optimization

The system includes sophisticated caching mechanisms to optimize derivative computation:

| Cache Type | Purpose | Implementation |
|------------|---------|----------------|
| **Function cache** | Stores compiled derivative functions | [test/util/autodiff/backprop_derivative.hpp:35-36]() |
| **Forward propagation cache** | Caches intermediate values during forward pass | [test/util/autodiff/backprop_derivative.hpp:177]() |
| **Backward propagation cache** | Reuses cached values for backward pass | [test/util/autodiff/backprop_derivative.hpp:208-213]() |

The caching system ensures that both cached and non-cached derivative computations produce identical results, validating the correctness of the optimization.

Sources: [test/util/autodiff/backprop_derivative.hpp:174-224]()

## Validation Workflow

The complete validation workflow processes derivatives through multiple validation stages:

```mermaid
graph TD
    subgraph "Input Preparation"
        FUNC_DEF["Function Definition"]
        PARAM_SETUP["Parameter Setup"]
        TENSOR_INIT["Tensor Initialization"]
    end
    
    subgraph "Derivative Computation"
        SYMBOLIC["Symbolic Derivatives<br/>(backprop_derivative)"]
        NUMERICAL["Numerical Derivatives<br/>(numeric_derivative)"]
    end
    
    subgraph "Validation Stages"
        CACHE_VALID["Cache Consistency Check"]
        TOLERANCE_CHECK["Tolerance Validation<br/>(rtol, atol)"]
        SHAPE_VALID["Shape Consistency"]
    end
    
    subgraph "Result"
        PASS["Test Pass"]
        FAIL["Test Fail"]
        ERROR_REPORT["Error Reporting"]
    end
    
    FUNC_DEF --> SYMBOLIC
    FUNC_DEF --> NUMERICAL
    PARAM_SETUP --> SYMBOLIC
    PARAM_SETUP --> NUMERICAL
    TENSOR_INIT --> SYMBOLIC
    TENSOR_INIT --> NUMERICAL
    
    SYMBOLIC --> CACHE_VALID
    CACHE_VALID --> TOLERANCE_CHECK
    NUMERICAL --> TOLERANCE_CHECK
    TOLERANCE_CHECK --> SHAPE_VALID
    
    SHAPE_VALID --> PASS
    SHAPE_VALID --> FAIL
    FAIL --> ERROR_REPORT
```

The validation ensures that symbolic derivatives match numerical derivatives within specified tolerances, typically using relative tolerance of 1e-8 and absolute tolerance of 1e-5.

Sources: [test/util/autodiff/backprop_derivative.hpp:215-217](), [test/util/autodiff/numeric_compare.hpp:36]()