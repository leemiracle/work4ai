# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [compile_test.go](compile_test.go)
- [example_autodiff_test.go](example_autodiff_test.go)
- [example_basic_test.go](example_basic_test.go)
- [example_symdiff_test.go](example_symdiff_test.go)
- [media/Logo.png](media/Logo.png)
- [media/Logo.svg](media/Logo.svg)
- [media/Logo_horizontal.png](media/Logo_horizontal.png)
- [media/Logo_horizontal.svg](media/Logo_horizontal.svg)
- [media/Logo_horizontal_small.png](media/Logo_horizontal_small.png)

</details>



Gorgonia is a library for machine learning in Go that enables the creation and evaluation of mathematical equations involving multidimensional arrays. It provides a computational graph-based approach similar to early versions of TensorFlow or Theano, with the ability to perform automatic differentiation, gradient descent optimization, and neural network operations.

This page provides a high-level introduction to Gorgonia's architecture, key components, and basic usage. For specific details on computational graphs, see [Computational Graph System](#2.1); for tensor operations, see [Tensor Operations](#2.2); for neural network operations, see [Neural Network Operations](#2.3); and for execution engines, see [Execution Engines](#2.4).

## What is Gorgonia?

Gorgonia allows you to define mathematical computations as a graph and then execute them efficiently. It was designed to:

- Perform automatic and symbolic differentiation
- Handle gradient descent optimizations
- Provide numerical stabilization
- Support neural network creation
- Run computations on CPU or GPU (CUDA)
- Eventually support distributed computing

The library is primarily used for building machine learning systems in Go, with a focus on providing both the experimental capabilities needed for model building and the performance required for deployment.

Sources: [README.md:10-22](). [README.md:25-38]().

## Architecture Overview

```mermaid
graph TD
    subgraph "Core Components"
        ExprGraph["Expression Graph (ExprGraph)"]
        Node["Node"]
        Op["Operation (Op)"]
        Value["Value Interface"]
        
        ExprGraph --> Node
        Node --> Op
        Node --> Value
    end

    subgraph "Execution Engines"
        VM["Virtual Machine Interface"]
        TapeMachine["TapeMachine"]
        LispMachine["LispMachine"]
        
        VM <|-- TapeMachine
        VM <|-- LispMachine
    end

    subgraph "Operations"
        BasicOps["Basic Operations"]
        NNOps["Neural Network Operations"]
        TensorOps["Tensor Operations"]
    end

    subgraph "Optimization"
        AutoDiff["Automatic Differentiation"]
        SymDiff["Symbolic Differentiation"]
        Solvers["Optimization Solvers"]
    end

    ExprGraph --> VM
    Node --> AutoDiff
    Op --> BasicOps & NNOps & TensorOps
    AutoDiff --> Solvers
    SymDiff --> Solvers
```

Sources: [README.md:10-22](). [README.md:56-62](). [compile_test.go:1-132]().

## Computational Graph Model

Gorgonia works by creating a computational graph (an abstract syntax tree) that represents mathematical operations, and then executing this graph. This separation of graph definition and execution is fundamental to how Gorgonia operates.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Graph as "Expression Graph"
    participant VM as "Virtual Machine"
    participant Result as "Results"
    
    User->>Graph: Define variables (NewScalar, NewMatrix)
    User->>Graph: Define operations (Add, Mul, etc.)
    User->>Graph: Set initial values (Let)
    User->>VM: Create VM (NewTapeMachine/NewLispMachine)
    User->>VM: Execute graph (RunAll)
    VM->>Graph: Traverse and execute operations
    VM->>Result: Compute and store values
    User->>Result: Extract results (Value())
    
    Note over User,Result: For training models
    User->>Graph: Define cost function
    User->>Graph: Compute gradients (Grad/Backprop)
    User->>Graph: Update parameters with solver
```

Sources: [README.md:56-112](). [example_basic_test.go:1-41](). [example_symdiff_test.go:1-56](). [example_autodiff_test.go:1-50]().

## Core Components

### Expression Graph

The Expression Graph (`ExprGraph`) is the core data structure that holds the computational graph. It consists of nodes connected by operations, forming a directed graph that represents the flow of computations.

### Nodes

Nodes in the computational graph represent variables, constants, or the results of operations. Each node has:
- A value (data)
- An optional gradient (for backpropagation)
- A reference to the operation that created it (if applicable)

### Operations

Operations (`Op`) define the computations between nodes. Gorgonia provides various operations:
- Basic arithmetic (Add, Sub, Mul, Div)
- Matrix operations (MatMul, Transpose)
- Neural network operations (Conv2d, MaxPool, etc.)
- Activation functions (Sigmoid, Tanh, ReLU)

### Execution Engines

Execution engines run the computational graph:

| Engine | Description |
|--------|-------------|
| TapeMachine | Compiles the graph into a "tape" of instructions and executes them sequentially. More efficient for forward-only computations. |
| LispMachine | Interprets the graph directly. Better suited for computations involving automatic differentiation. |

Sources: [README.md:56-112](). [compile_test.go:5-132]().

## Basic Usage Pattern

The typical usage pattern for Gorgonia follows these steps:

1. Create a new graph
2. Define variables and operations to build the computational graph
3. Set initial values
4. Create a virtual machine (TapeMachine or LispMachine)
5. Run the computation
6. Extract results

Here's a simple example showing the computation of `z = x + y`:

```
// Create a new graph
g := NewGraph()

// Define variables and operations
x = NewScalar(g, Float64, WithName("x"))
y = NewScalar(g, Float64, WithName("y"))
z, err = Add(x, y)

// Create a VM to run the program
machine := NewTapeMachine(g)

// Set initial values and run
Let(x, 2.0)
Let(y, 2.5)
err = machine.RunAll()

// Get result
fmt.Printf("%v", z.Value()) // Outputs: 4.5
```

Sources: [README.md:63-106](). [example_basic_test.go:14-40]().

## Differentiation

One of Gorgonia's key features is its ability to perform differentiation, which is essential for training machine learning models:

| Type | Description |
|------|-------------|
| Automatic Differentiation | Computes gradients during execution using the chain rule. Used with LispMachine. |
| Symbolic Differentiation | Adds gradient nodes to the computational graph before execution. |

```mermaid
graph LR
    subgraph "Differentiation Approaches"
        AD["Automatic Differentiation"]
        SD["Symbolic Differentiation"]
    end
    
    subgraph "Implementation"
        LM["LispMachine"]
        GF["Grad() Function"]
        BP["Backpropagation"]
    end
    
    AD --> LM
    AD --> BP
    SD --> GF
    
    subgraph "Usage"
        Train["Model Training"]
        Optim["Optimization"]
    end
    
    BP --> Train
    GF --> Optim
```

Sources: [example_autodiff_test.go:1-50](). [example_symdiff_test.go:1-56]().

## Hardware Support

Gorgonia supports various hardware and operating systems:

| Hardware/OS | Support |
|-------------|---------|
| CPU | All supported platforms |
| CUDA GPU | CUDA-compatible NVIDIA GPUs |
| Platform | linux/AMD64, linux/ARM7, linux/ARM64, win32/AMD64, darwin/AMD64, freeBSD/AMD64 |

Hardware acceleration is implemented with assembly instructions for certain mathematical operations, with current support limited to amd64 architecture.

Sources: [README.md:142-157]().

## Extensions and Ecosystem

Gorgonia is part of a larger ecosystem of machine learning libraries for Go:

```mermaid
graph LR
    Gorgonia["Gorgonia (Core)"]
    Tensor["Tensor Package"]
    CUDA["cu (CUDA Drivers)"]
    VecF64["vecf64 (Float64 Operations)"]
    VecF32["vecf32 (Float32 Operations)"]
    Math32["math32 (Float32 Math)"]
    
    Gorgonia --> Tensor
    Gorgonia --> CUDA
    Tensor --> VecF64
    Tensor --> VecF32
    Tensor --> Math32
    
    Users["User Applications"]
    Users --> Gorgonia
```

Sources: [README.md:202-219]().

## Conclusion

Gorgonia provides a comprehensive framework for machine learning in Go, with a focus on computational graphs, automatic differentiation, and hardware acceleration. Its architecture separates the definition of computations from their execution, allowing for flexibility in how models are built and optimized.

For more detailed information about specific components, refer to the other pages in this wiki covering computational graph systems, tensor operations, neural network operations, and execution engines.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [compile.go](compile.go)
- [compile_test.go](compile_test.go)
- [differentiation.go](differentiation.go)
- [example_autodiff_test.go](example_autodiff_test.go)
- [example_basic_test.go](example_basic_test.go)
- [example_iop_test.go](example_iop_test.go)
- [example_linearregression_test.go](example_linearregression_test.go)
- [example_symdiff_test.go](example_symdiff_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [graph.go](graph.go)
- [graph_test.go](graph_test.go)
- [media/Logo.png](media/Logo.png)
- [media/Logo.svg](media/Logo.svg)
- [media/Logo_horizontal.png](media/Logo_horizontal.png)
- [media/Logo_horizontal.svg](media/Logo_horizontal.svg)
- [media/Logo_horizontal_small.png](media/Logo_horizontal_small.png)
- [nn.go](nn.go)
- [nn_amd64_test.go](nn_amd64_test.go)
- [nn_arm64_test.go](nn_arm64_test.go)
- [nn_test.go](nn_test.go)
- [node.go](node.go)
- [op.go](op.go)
- [op_nn.go](op_nn.go)
- [op_tensor.go](op_tensor.go)
- [operations.go](operations.go)
- [operations_test.go](operations_test.go)
- [regalloc.go](regalloc.go)

</details>



This page provides a high-level overview of the main components that make up Gorgonia - a machine learning library for Go. It explains the fundamental building blocks of the system and how they interact to create a computational graph framework that supports automatic differentiation and machine learning operations.

## System Architecture

Gorgonia is structured around a computational graph model, similar to early versions of TensorFlow or Theano. The architecture follows a design pattern where expressions are represented as nodes in a graph, which can then be executed by specialized machines.

```mermaid
graph TD
    subgraph "Core Building Blocks"
        Node["Node"]
        ExprGraph["Expression Graph"]
        Op["Operation Interface"]
        Value["Value Interface"]
        ExprGraph --> Node
        Node --> Op
        Node --> Value
    end

    subgraph "Execution Engines"
        VM["Virtual Machine Interface"]
        TapeMachine["Tape Machine"]
        LispMachine["Lisp Machine"]
        CUDAMachine["CUDA Machine"]
        VM <|-- TapeMachine
        VM <|-- LispMachine
        VM <|-- CUDAMachine
    end

    subgraph "Operations"
        BasicOps["Basic Operations"]
        NNOps["Neural Network Operations"]
        TensorOps["Tensor Operations"]
        Op --> BasicOps
        Op --> NNOps
        Op --> TensorOps
    end

    subgraph "Training & Optimization"
        AutoDiff["Automatic Differentiation"]
        Solvers["Optimization Solvers"]
    end

    Node --> AutoDiff
    ExprGraph --> VM
    AutoDiff --> Solvers
```

Sources: [graph.go:12-28](), [node.go:18-60](), [op.go:39-75](), [operations.go:10-13](), [compile.go:12-16]()

## Computational Graph System

The core of Gorgonia is its computational graph system, which allows the representation of mathematical expressions as a directed acyclic graph (DAG).

### Expression Graph

The `ExprGraph` is the main entry point for building machine learning models in Gorgonia. It stores and manages all nodes, tracks relationships between them, and helps with execution preparation.

```mermaid
classDiagram
    class ExprGraph {
        +name string
        +all Nodes
        +byID map[int64]int
        +byHash map[uint32]*Node
        +evac map[uint32]Nodes
        +to map[*Node]Nodes
        +leaves Nodes
        +constants Nodes
        +roots Nodes
        +counter uint
        +AddNode(n *Node) *Node
        +NewGraph() *ExprGraph
        +Clone() interface{}
    }

    class Node {
        +t hm.Type
        +shape tensor.Shape
        +op Op
        +children Nodes
        +name string
        +groups encoding.Groups
        +g *ExprGraph
        +boundTo Value
        +dataOn Device
        +derivOf Nodes
        +deriv *Node
        +id int64
        +hash uint32
    }

    ExprGraph --> "many" Node : contains
```

Sources: [graph.go:12-28](), [node.go:18-60]()

### Nodes

Nodes are the fundamental building blocks of the computation graph. Each node represents a value or an operation in the mathematical expression.

Key properties of a `Node`:
- Has a type and shape (for tensor operations)
- Can be linked to an operation (`Op`)
- Has references to its child nodes
- Can be bound to an actual value
- Tracks gradient information for automatic differentiation

Sources: [node.go:18-60]()

### Operations

Operations define how data flows and is transformed in the graph. In Gorgonia, operations are represented by the `Op` interface.

```mermaid
classDiagram
    class Op {
        <<interface>>
        +Arity() int
        +Type() hm.Type
        +InferShape(...DimSizer) (tensor.Shape, error)
        +Do(...Value) (Value, error)
        +ReturnsPtr() bool
        +CallsExtern() bool
        +OverwritesInput() int
    }

    class BinaryOp {
        <<interface>>
        +IsCommutative() bool
        +IsAssociative() bool
    }

    class UnaryOp {
        <<interface>>
    }

    class elemBinOp {
        +ʘBinaryOperator
        +retSame bool
    }

    class elemUnaryOp {
        +ʘUnaryOperator
    }

    class linAlgBinOp {
        +āBinaryOperator
        +transA bool
        +transB bool
    }

    Op <|-- BinaryOp
    Op <|-- UnaryOp
    BinaryOp <|.. elemBinOp
    UnaryOp <|.. elemUnaryOp
    BinaryOp <|.. linAlgBinOp
```

Sources: [op.go:39-75](), [operations.go]()

## Execution Engines

Gorgonia provides several execution engines (Virtual Machines) to run the computational graphs.

### Virtual Machine Interface

The core interface that all execution engines implement:

```mermaid
classDiagram
    class VM {
        <<interface>>
        +RunAll() error
        +Reset()
        +Close() error
    }
    
    class TapeMachine {
        -p *program
        -locMap map[*Node]register
        -cpumem []Value
        -gpumem []Value
        -pc int
        +RunAll() error
        +Reset()
    }
    
    class LispMachine {
        -g *ExprGraph
        -q []adInstr
        -sorted Nodes
        -fwd int
        -bwd int
        +RunAll() error
        +Reset()
    }
    
    VM <|.. TapeMachine
    VM <|.. LispMachine
    
    note for TapeMachine "Pre-compiles graph to instructions"
    note for LispMachine "Interprets graph directly"
```

Sources: [README.md:85-109]()

### Tape Machine

The `TapeMachine` precompiles the graph into a sequence of instructions (a program) and then executes them. It's generally faster but less flexible than the `LispMachine`. The compilation process is handled by the `Compile` function.

Sources: [compile.go:15-60]()

### Lisp Machine

The `LispMachine` executes the graph directly without precompilation. It's more flexible but potentially slower than the `TapeMachine`. It's useful for debugging and for operations that require more dynamic behavior.

Sources: [README.md:101-103]()

## Neural Network Operations

Gorgonia includes specialized operations for building neural networks, making it easy to create complex deep learning models.

```mermaid
graph TD
    subgraph "Neural Network Operations"
        Conv["Convolution (Conv2d)"]
        Pool["Pooling (MaxPool2D)"]
        BN["Batch Normalization"]
        Im2Col["im2col/col2im"]
        Random["Random Operations"]
        Dropout["Dropout"]
        Activations["Activation Functions"]
        Loss["Loss Functions"]
    end

    Activations --> Rect["Rectified Linear Unit"]
    Activations --> LeakyReLU["Leaky ReLU"]
    Activations --> Sigmoid["Sigmoid"]
    Activations --> Tanh["Tanh"]
    Activations --> Softmax["Softmax"]

    Loss --> BCE["Binary Cross Entropy"]
    Loss --> LSM["LogSoftMax"]
```

Sources: [op_nn.go](), [nn.go]()

### Convolutions and Pooling

Gorgonia implements convolutional and pooling operations for computer vision tasks:

- `Conv2d`: 2D convolution for image processing
- `MaxPool2D`: Max pooling operation that reduces dimensionality
- `im2col`/`col2im`: Utilities for efficient convolution implementation

Sources: [op_nn.go:161-637](), [nn.go:165-375]()

### Batch Normalization

The `BatchNorm` operation normalizes activations, improving training stability:

```mermaid
classDiagram
    class BatchNormOp {
        -momentum float64
        -epsilon float64
        -dims int
        -runningMean *tensor.Dense
        -runningVariance *tensor.Dense
        -saveMean *tensor.Dense
        -saveVariance *tensor.Dense
        -alpha *tensor.Dense
        -beta *tensor.Dense
        -training bool
        +Do(values ...Value) (retVal Value, err error)
        +DoDiff(ctx ExecutionContext, inputs Nodes, output *Node) error
        +Stats() (tensor.Tensor, tensor.Tensor)
    }
    
    class Op {
        <<interface>>
    }
    
    Op <|.. BatchNormOp
```

Sources: [op_nn.go:1152-1296](), [nn.go:382-441]()

### Activation Functions

Gorgonia supports various activation functions:

- `Rectify` (ReLU): `f(x) = max(0, x)`
- `LeakyRelu`: `f(x) = x if x ≥ 0, αx otherwise`
- `Sigmoid`: `f(x) = 1/(1+e^(-x))`
- `Tanh`: `f(x) = tanh(x)`
- `Softmax`: For multi-class classification

Sources: [nn.go:79-163](), [operations.go:635-647]()

## Tensor Operations

Gorgonia provides a wide range of tensor operations for manipulating multi-dimensional arrays.

```mermaid
graph TD
    subgraph "Tensor Operations"
        Reshape["Reshape"]
        Slice["Slice"]
        Concat["Concatenate"]
        Transpose["Transpose"]
        TensorDot["Tensor Dot"]
        Reduction["Reduction Ops"]
    end

    Reduction --> Sum["Sum"]
    Reduction --> Mean["Mean"]
    Reduction --> Max["Max"]
    Reduction --> Norm["Norm"]
```

These operations allow for manipulation of tensor shapes, slicing and indexing, and various mathematical transformations.

Sources: [op_tensor.go](), [operations.go:187-584]()

## Automatic Differentiation

Automatic differentiation is a key feature of Gorgonia that enables gradient-based optimization for training neural networks.

```mermaid
graph TD
    subgraph "Automatic Differentiation"
        Node["Node"] --> Grad["Grad()"]
        Grad --> SymbolicDiff["Symbolic Differentiation"]
        Grad --> BackProp["Backpropagation"]
        BackProp --> Optimizer["Optimization Solvers"]
    end

    Optimizer --> SGD["Stochastic Gradient Descent"]
    Optimizer --> Adam["Adam"]
    Optimizer --> RMSProp["RMSProp"]
    Optimizer --> AdaGrad["AdaGrad"]
    Optimizer --> Momentum["Momentum"]
```

Gorgonia supports both symbolic differentiation (computing the gradients ahead of time) and automatic differentiation (computing gradients during execution). The `Grad` function is used to obtain the gradients of outputs with respect to inputs.

Sources: [differentiation.go:8-16]()

## Integration Between Components

The components of Gorgonia work together to provide a complete machine learning framework:

```mermaid
flowchart TD
    subgraph "User-Facing API"
        NodeCreation["Node Creation"] --> Graph
        Operations["Operations API"] --> Graph
    end
    
    subgraph "Graph Construction"
        Graph["Expression Graph"] --> Nodes["Nodes"]
        Nodes --> Op["Operations"]
    end
    
    subgraph "Execution"
        Graph --> Compile["Compile()"]
        Compile --> TapeMachine["TapeMachine"]
        Graph --> LispMachine["LispMachine"]
    end
    
    subgraph "Training"
        Graph --> AutoDiff["Automatic Differentiation"]
        AutoDiff --> Solvers["Optimization Solvers"]
        Solvers --> Graph
    end
```

1. Users create nodes and apply operations to build an expression graph
2. The graph can be executed using either the `TapeMachine` or `LispMachine`
3. For training, automatic differentiation computes gradients
4. Optimization solvers update the parameters using these gradients

Sources: [README.md:56-62](), [compile.go:15-60]()

## Usage Pattern

The typical usage pattern in Gorgonia follows these steps:

1. Create a new expression graph (`NewGraph()`)
2. Define tensors and variables as nodes in the graph
3. Define operations between nodes to build a computational model
4. Create a virtual machine (`NewTapeMachine()` or `NewLispMachine()`)
5. Set initial values with `Let()`
6. Run the computation with `RunAll()`
7. Access results from node values

This pattern separates the definition of the computation (building the graph) from its execution (running the VM), allowing for optimizations and transformations between these steps.

Sources: [README.md:85-109](), [example_basic_test.go]()

## Hardware Acceleration

Gorgonia supports GPU acceleration through CUDA, allowing computationally intensive operations to run on NVIDIA GPUs for improved performance.

```mermaid
flowchart TD
    subgraph "CPU Execution"
        TapeMachine["TapeMachine"] --> CPUOps["CPU Operations"]
        LispMachine["LispMachine"] --> CPUOps
    end
    
    subgraph "GPU Acceleration"
        CUDAMachine["CUDA Support"] --> GPUOps["GPU Operations"]
        GPUOps --> CUDA["CUDA Driver"]
    end
    
    CPUOps -.-> GPUOps
```

The CUDA support in Gorgonia is handled on a per-VM basis, with each VM creating its own CUDA context. This allows for better integration with other CUDA applications but requires careful management of GPU resources.

Sources: [README.md:118-121](), [README.md:184-192]()

## Summary

The core components of Gorgonia work together to create a flexible and powerful machine learning framework in Go:

| Component | Purpose | Key Files |
|---|---|---|
| Expression Graph | Main data structure representing computations | `graph.go` |
| Nodes | Represent values or operations in the graph | `node.go` |
| Operations | Define transformations on data | `op.go`, `operations.go`, `op_nn.go` |
| Virtual Machines | Execute the computational graph | `compile.go` |
| Neural Network Operations | Build deep learning models | `nn.go`, `op_nn.go` |
| Tensor Operations | Manipulate multi-dimensional arrays | `op_tensor.go` |
| Automatic Differentiation | Compute gradients for optimization | `differentiation.go` |

Together, these components provide the foundation for building and training machine learning models in a Go-native environment, offering performance comparable to Python-based frameworks with the advantages of Go's type safety and compilation.

---

# Page: Computational Graph System

# Computational Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compile.go](compile.go)
- [differentiation.go](differentiation.go)
- [gorgonia.go](gorgonia.go)
- [gorgonia_test.go](gorgonia_test.go)
- [graph.go](graph.go)
- [graph_test.go](graph_test.go)
- [node.go](node.go)
- [op_infidel.go](op_infidel.go)
- [regalloc.go](regalloc.go)
- [utils.go](utils.go)

</details>



The Computational Graph System is the core foundation of Gorgonia, providing a structure for representing and executing mathematical operations for machine learning. This document explains the architecture and components of this system, including how nodes and graphs are created, manipulated, and executed. For information about execution engines that run these graphs, see [Execution Engines](#2.4).

## Overview

At its heart, Gorgonia uses a directed acyclic graph (DAG) to represent mathematical expressions. Each node in the graph represents either a value or an operation, and edges represent the flow of data between operations. This design enables automatic differentiation, which is crucial for training machine learning models.

```mermaid
flowchart TD
    subgraph "Core Components"
        ExprGraph["ExprGraph (graph.go)"]
        Node["Node (node.go)"]
        Edge["Edge (graph.go)"]
        
        ExprGraph --> Node
        ExprGraph --> Edge
        Edge -->|connects| Node
    end
```

Sources: [graph.go:12-28](), [node.go:22-60]()

## ExprGraph Structure

The `ExprGraph` is the main data structure that holds and manages the computational graph. It maintains collections of nodes and provides methods to manipulate the graph.

```mermaid
classDiagram
    class ExprGraph {
        +name string
        +all Nodes
        +byID map[int64]int
        +byHash map[uint32]*Node
        +evac map[uint32]Nodes
        +to map[*Node]Nodes
        +leaves Nodes
        +constants Nodes
        +roots Nodes
        +counter uint
        +AddNode(*Node) *Node
        +SetEdge(graph.Edge)
        +Roots() Nodes
        +Subgraph(Nodes) *ExprGraph
        +Clone() interface{}
    }
```

Key properties of `ExprGraph`:

| Property | Type | Purpose |
|----------|------|---------|
| all | Nodes | All nodes in the graph |
| byID | map[int64]int | Maps node IDs to indices in the `all` slice |
| byHash | map[uint32]*Node | Maps node hashes to nodes for faster lookup |
| evac | map[uint32]Nodes | Handles hash collisions |
| to | map[*Node]Nodes | Maps nodes to their parent nodes |
| leaves | Nodes | Nodes without children (typically inputs) |
| constants | Nodes | Constant value nodes |
| roots | Nodes | Nodes that are not children of any other nodes |

Sources: [graph.go:12-133](), [graph.go:136-186]()

## Node Structure

Nodes are the fundamental units of computation in the graph. Each node can represent a value, operation, or statement.

```mermaid
classDiagram
    class Node {
        +t hm.Type
        +shape tensor.Shape
        +op Op
        +children Nodes
        +name string
        +group string
        +groups encoding.Groups
        +g *ExprGraph
        +boundTo Value
        +dataOn Device
        +derivOf Nodes
        +deriv *Node
        +id int64
        +hash uint32
        +hashed bool
        +inferredShape bool
        +unchanged bool
        +isStmt bool
        +ofInterest bool
        +Value() Value
        +Grad() (Value, error)
        +Clone() interface{}
        +String() string
    }
```

Key properties of `Node`:

| Property | Type | Purpose |
|----------|------|---------|
| t | hm.Type | Type of the node (e.g., scalar, tensor) |
| shape | tensor.Shape | Shape of the tensor value |
| op | Op | Operation to be applied on children |
| children | Nodes | Child nodes (operands) |
| g | *ExprGraph | Graph the node belongs to |
| boundTo | Value | Value bound to the node |
| dataOn | Device | Device where data is stored (CPU/GPU) |
| derivOf | Nodes | Nodes this node is a derivative of |
| deriv | *Node | Derivative of this node |
| id | int64 | Unique ID within the graph |
| hash | uint32 | Hash code for quick comparison |
| isStmt | bool | Whether this is a statement node |

Sources: [node.go:22-60](), [node.go:303-320](), [node.go:380-486]()

## Node Types and Creation

Gorgonia provides various functions to create different types of nodes:

```mermaid
flowchart LR
    subgraph "Node Creation Functions"
        NewScalar["NewScalar()"]
        NewVector["NewVector()"]
        NewMatrix["NewMatrix()"]
        NewTensor["NewTensor()"]
        NewConstant["NewConstant()"]
        NodeFromAny["NodeFromAny()"]
    end
    
    subgraph "Special Node Types"
        UniformRandomNode["UniformRandomNode()"]
        GaussianRandomNode["GaussianRandomNode()"]
        BinomialRandomNode["BinomialRandomNode()"]
        OneHotVector["OneHotVector()"]
    end
    
    NewUniqueNode["NewUniqueNode()"] --> NewScalar
    NewUniqueNode --> NewVector
    NewUniqueNode --> NewMatrix
    NewUniqueNode --> NewTensor
```

Node types include:

1. **Input Nodes**: Represent variables or input data (created with `NewScalar`, `NewVector`, etc.)
2. **Constant Nodes**: Represent constant values (created with `NewConstant`)
3. **Operation Nodes**: Represent operations on other nodes
4. **Statement Nodes**: Represent statements like assignments (created with `Set` or `Let`)

Sources: [gorgonia.go:46-208](), [node.go:271-301]()

## Node Configuration Options

Nodes can be configured using various options provided as functional arguments:

```mermaid
classDiagram
    class NodeConsOpt {
        <<function>>
        +func(*Node)
    }
    
    NodeConsOpt <|-- WithType
    NodeConsOpt <|-- WithChildren
    NodeConsOpt <|-- WithOp
    NodeConsOpt <|-- In
    NodeConsOpt <|-- WithName
    NodeConsOpt <|-- WithValue
    NodeConsOpt <|-- WithGrad
    NodeConsOpt <|-- WithInit
    NodeConsOpt <|-- WithShape
```

These options are used when creating nodes to configure various properties:

| Option | Purpose |
|--------|---------|
| WithType | Sets the node's type |
| WithChildren | Sets the node's children |
| WithOp | Sets the node's operation |
| In | Specifies the graph the node belongs to |
| WithName | Sets the node's name |
| WithValue | Binds a value to the node |
| WithGrad | Binds a gradient value to the node |
| WithInit | Initializes the node with a function |
| WithShape | Sets the node's shape |

Sources: [node.go:62-249]()

## Graph Operations

### Adding Nodes and Edges

The graph is built by adding nodes and connecting them with edges:

```mermaid
flowchart TD
    A["Create Graph (NewGraph())"] --> B["Create Nodes (NewScalar(), etc.)"]
    B --> C["Add Nodes to Graph (g.AddNode())"]
    C --> D["Connect Nodes (g.SetEdge())"]
```

When adding a node to a graph:
1. The node's hash is calculated
2. The graph checks if a node with the same hash already exists
3. If a matching node exists, it's returned; otherwise, the new node is added
4. Hash collisions are handled using the `evac` map

Sources: [graph.go:136-186](), [graph.go:213-233]()

### Subgraphs

Gorgonia supports creating subgraphs from an existing graph, which is useful for:
- Focusing computation on specific parts of a model
- Extracting reusable components
- Optimizing computation

Methods for creating subgraphs:
- `Subgraph()`: Creates a subgraph with the given nodes
- `SubgraphRoots()`: Creates a subgraph assuming the provided nodes are roots
- `ExactSubgraphRoots()`: Creates a precise subgraph without attempting to discover missing nodes

Sources: [graph.go:627-753]()

## Graph Traversal and Analysis

### Graph Sorting

Sorting the graph is essential for determining the order of execution. Gorgonia uses topological sorting to ensure that operations are executed in the correct sequence (nodes are processed only after their dependencies).

```mermaid
flowchart LR
    A["Unsorted Graph"] --> B["Topological Sort"]
    B --> C["Sorted Nodes"]
    C --> D["Execution Order"]
```

Sources: [graph_test.go:84-107](), [compile.go:30-34]()

### Forward and Backward Analysis

For automatic differentiation, Gorgonia performs both forward and backward analysis on the graph:

- **Forward Analysis**: Determines which nodes affect the output
- **Backward Analysis**: Determines which nodes are affected when computing gradients

This analysis is crucial for efficient gradient computation and memory management.

```mermaid
flowchart TD
    subgraph "Automatic Differentiation Analysis"
        FA["Forward Analysis (forwardDiffAnalysis)"]
        BA["Backward Analysis (backwardDiffAnalysis)"]
        BP["Backpropagation (Backpropagate)"]
        
        FA --> BP
        BA --> BP
    end
```

Sources: [differentiation.go:18-121](), [differentiation.go:133-332]()

## Compilation and Execution

Before execution, a graph is compiled into a program. This involves:

1. Sorting the nodes to determine the execution order
2. Analyzing data flow to track dependencies
3. Allocating registers for intermediate values
4. Generating execution instructions

```mermaid
flowchart TD
    G["Expression Graph"] --> S["Sort Nodes"]
    S --> A["Analyze Data Flow"]
    A --> R["Allocate Registers"]
    R --> C["Generate Code"]
    C --> P["Executable Program"]
```

Sources: [compile.go:15-60](), [compile.go:590-638]()

## Special Operations

### Statement Operations

Gorgonia includes special operations that handle statements rather than pure functions:

1. **letOp**: Binds a value to a variable (`Let()` function)
2. **readOp**: Extracts a value from the graph (`Read()` function)
3. **devTrans**: Handles data transfer between devices (CPU/GPU)

These operations help with managing state and side effects in the computation graph.

Sources: [op_infidel.go:13-85](), [gorgonia.go:245-318]()

## Integration with Automatic Differentiation

The computational graph system is tightly integrated with automatic differentiation, which is essential for training machine learning models. When computing gradients:

1. The graph is analyzed to identify relevant nodes
2. Symbolic differentiation is performed on operations
3. New nodes representing gradients are added to the graph

```mermaid
flowchart TD
    A["Define Cost Node"] --> B["Call Grad(cost, WRTs...)"]
    B --> C["Analyze Graph Dependencies"]
    C --> D["Apply SymDiff for Each Node"]
    D --> E["Create Gradient Nodes"]
    E --> F["Return Gradient Nodes"]
```

Sources: [differentiation.go:123-332](), [gorgonia.go:210-243]()

## Memory Management

Gorgonia implements efficient memory management in the computational graph system through register allocation and reuse.

```mermaid
flowchart LR
    subgraph "Memory Management"
        RA["Register Allocation"]
        RI["Register Intervals"]
        FI["Free Instructions"]
        
        RA --> RI
        RI --> FI
    end
```

The register allocator:
1. Tracks the "live intervals" of each value
2. Allocates registers efficiently
3. Reuses registers when possible
4. Inserts free instructions when registers are no longer needed

Sources: [regalloc.go:8-337](), [compile.go:501-588]()

## Common Usage Patterns

### Creating and Executing a Basic Graph

1. Create a new graph with `NewGraph()`
2. Create input nodes with `NewScalar()`, `NewVector()`, etc.
3. Build the computation by applying operations to create new nodes
4. Set values to input nodes with `Let()`
5. Compile and execute the graph using an execution engine

### Computing Gradients

1. Define a cost function as a node in the graph
2. Call `Grad(cost, wrt...)` to compute gradients
3. Use gradients for optimization (e.g., with a solver)

Sources: [gorgonia_test.go:97-106](), [gorgonia.go:210-243]()

## Conclusion

The Computational Graph System is the foundation of Gorgonia, enabling flexible and efficient representation of mathematical operations for machine learning. It provides the infrastructure for automatic differentiation, execution optimization, and hardware acceleration. Understanding this system is essential for effectively using Gorgonia for machine learning tasks.

---

# Page: Tensor Operations

# Tensor Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [node_test.go](node_test.go)
- [op_math_test.go](op_math_test.go)
- [op_tensor.go](op_tensor.go)
- [op_tensor_test.go](op_tensor_test.go)
- [op_test.go](op_test.go)
- [operations.go](operations.go)
- [operations_test.go](operations_test.go)
- [operatorPointwise_binary.go](operatorPointwise_binary.go)
- [operatorPointwise_binary_test.go](operatorPointwise_binary_test.go)
- [operatorPointwise_unary_test.go](operatorPointwise_unary_test.go)
- [values.go](values.go)
- [values_primitives.go](values_primitives.go)
- [values_utils_test.go](values_utils_test.go)

</details>



This page documents the tensor operations available in Gorgonia, which form the mathematical foundation for building computational graphs in machine learning models. Tensor operations in Gorgonia allow manipulation of multi-dimensional data structures through a variety of mathematical transformations.

For neural network specific operations like convolution and pooling, see [Neural Network Operations](#2.3). For information about executing these operations within the Gorgonia framework, see [Execution Engines](#2.4).

## Operation Categories

Tensor operations in Gorgonia are organized into several categories based on their functionality:

```mermaid
graph TD
    subgraph "Tensor Operations"
        Binary["Binary Operations"]
        Unary["Unary Operations"]
        Matrix["Matrix Operations"]
        Shape["Shape Operations"]
        Aggregation["Aggregation Operations"]
    end
    
    Binary --> Add["Add"]
    Binary --> Sub["Subtract"]
    Binary --> HMul["HadamardProd"]
    Binary --> HDiv["HadamardDiv"]
    Binary --> Mul["Mul (Matrix Mult)"]
    
    Unary --> Abs["Abs"]
    Unary --> Sqrt["Sqrt"]
    Unary --> Exp["Exp"]
    Unary --> Log["Log"]
    Unary --> Neg["Neg"]
    
    Matrix --> OuterP["OuterProd"]
    Matrix --> BatchMM["BatchedMatMul"]
    Matrix --> TensorDot["Tensordot"]
    
    Shape --> Trans["Transpose"]
    Shape --> Slc["Slice"]
    Shape --> Resh["Reshape"]
    Shape --> Conc["Concat"]
    
    Aggregation --> Sum["Sum"]
    Aggregation --> Max["Max"]
    Aggregation --> Mean["Mean"]
    Aggregation --> Norm["Norm"]
```

Sources: [operations.go:1-675](), [op_tensor.go:1-996]()

## Binary Operations

Binary operations take two inputs (either tensors, scalars, or a combination) and produce a single output. These operations form the basis of arithmetic in Gorgonia.

### Key Binary Operations

| Operation | Description | Function |
|-----------|-------------|----------|
| Add | Element-wise addition | `Add(a, b *Node) (*Node, error)` |
| Sub | Element-wise subtraction | `Sub(a, b *Node) (*Node, error)` |
| Mul | Matrix multiplication or element-wise multiplication | `Mul(a, b *Node) (*Node, error)` |
| Div | Element-wise division | `Div(a, b *Node) (*Node, error)` |
| HadamardProd | Element-wise multiplication | `HadamardProd(a, b *Node) (*Node, error)` |
| HadamardDiv | Element-wise division | `HadamardDiv(a, b *Node) (*Node, error)` |

The `Mul` operation is particularly notable as it provides different behaviors based on the shapes of the input tensors:

```mermaid
flowchart TD
    Start["Mul(a,b)"] --> Q1{"a or b is scalar?"}
    Q1 -- "Yes" --> Hadamard["HadamardProd(a,b)"]
    Q1 -- "No" --> Q2{"Both vectors?"}
    Q2 -- "Yes" --> VecDot["Vector Dot Product"]
    Q2 -- "No" --> Q3{"a is vector\nb is matrix?"}
    Q3 -- "Yes" --> MatVec1["Matrix-Vector Multiplication\n(transposed)"]
    Q3 -- "No" --> Q4{"a is matrix\nb is vector?"}
    Q4 -- "Yes" --> MatVec2["Matrix-Vector Multiplication"]
    Q4 -- "No" --> MatMul["Matrix Multiplication"]
```

Sources: [operations.go:45-74](), [operations.go:110-119](), [operatorPointwise_binary.go:1-700]()

## Unary Operations

Unary operations take a single tensor and apply an element-wise transformation to each value.

### Key Unary Operations

| Operation | Description | 
|-----------|-------------|
| Abs | Absolute value |
| Neg | Negation |
| Square | Square each element |
| Sqrt | Square root |
| Exp | Exponential |
| Log | Natural logarithm |
| Sin | Sine |
| Cos | Cosine |
| Tanh | Hyperbolic tangent |
| Sigmoid | Sigmoid function |

These operations are implemented as unary operators that transform each element of a tensor individually.

Sources: [operations.go:132-164]()

## Matrix Operations

Gorgonia provides specialized operations for linear algebra computations on matrices and tensors.

### Key Matrix Operations

| Operation | Description | Function |
|-----------|-------------|----------|
| Mul | Matrix multiplication (based on input shapes) | `Mul(a, b *Node) (*Node, error)` |
| BatchedMatMul | Batch matrix multiplication | `BatchedMatMul(a, b *Node, transes ...bool) (*Node, error)` |
| OuterProd | Outer product of two vectors | `OuterProd(a, b *Node) (*Node, error)` |
| Tensordot | Tensor contraction along specified axes | `Tensordot(aAxes []int, bAxes []int, a, b *Node) (*Node, error)` |

Matrix operations are critical for deep learning models, as they form the core computational patterns in neural networks.

Sources: [operations.go:45-109](), [operations.go:588-633]()

## Shape Operations

Shape operations change the structure or arrangement of data within a tensor without changing the values themselves.

### Key Shape Operations

| Operation | Description | Function |
|-----------|-------------|----------|
| Reshape | Change the shape of a tensor | `Reshape(n *Node, to tensor.Shape) (*Node, error)` |
| Transpose | Permute the dimensions of a tensor | `Transpose(n *Node, axes ...int) (*Node, error)` |
| Slice | Extract a subset of a tensor | `Slice(n *Node, slices ...tensor.Slice) (*Node, error)` |
| Concat | Join tensors along a specific axis | `Concat(axis int, ns ...*Node) (*Node, error)` |
| Ravel | Flatten a tensor | `Ravel(n *Node) (*Node, error)` |

Shape operations allow for manipulating the dimensions of tensors to match requirements for different operations.

```mermaid
graph TD
    subgraph "Shape Operations"
        Original["Original Tensor\n(2x3)"]
        Reshape["Reshape(2x3 → 1x6)"]
        Transpose["Transpose(2x3 → 3x2)"]
        Slice["Slice(2x3 → 1x2)"]
        Concat["Concat(Two 2x3 → 4x3)"]
    end
    
    Original --> Reshape
    Original --> Transpose
    Original --> Slice
    Original --> Concat
    Original2["Duplicate\nTensor"] --> Concat
```

Sources: [operations.go:414-584](), [op_tensor.go:473-992]()

## Aggregation Operations

Aggregation operations reduce the dimensionality of tensors by applying a function across specified dimensions.

### Key Aggregation Operations

| Operation | Description | Function |
|-----------|-------------|----------|
| Sum | Sum elements along specified axes | `Sum(a *Node, along ...int) (*Node, error)` |
| Max | Maximum value along specified axes | `Max(a *Node, along ...int) (*Node, error)` |
| Mean | Average value along specified axes | `Mean(a *Node, along ...int) (*Node, error)` |
| Norm | Compute the p-norm along an axis | `Norm(a *Node, axis, p int) (*Node, error)` |
| ReduceAdd | Fold a slice of nodes by adding | `ReduceAdd(nodes Nodes, opts ...NodeConsOpt) (*Node, error)` |
| ReduceMul | Fold a slice of nodes by multiplying | `ReduceMul(nodes Nodes, opts ...NodeConsOpt) (*Node, error)` |

Aggregation operations are important for reducing the dimensionality of data, such as computing the loss function during training.

Sources: [operations.go:189-325]()

## Implementation Details

Tensor operations in Gorgonia are implemented through a set of interfaces and concrete operation types. The primary pattern involves:

```mermaid
classDiagram
    class Op {
        <<interface>>
        +Arity() int
        +Type() hm.Type
        +ReturnsPtr() bool
        +String() string
    }
    
    class BinaryOp {
        <<interface>>
    }
    
    class ʘBinaryOperator {
        <<interface>>
        +isArith() bool
        +binOpType() ʘBinaryOperatorType
        +Do(bool, ...Value) (Value, error)
    }
    
    class Element~wise~BinOp {
        +ʘBinaryOperatorType
        +Do(bool, ...Value) (Value, error)
    }
    
    class LinAlgBinOp {
        +āBinaryOperator
        +transA bool
        +transB bool
    }
    
    Op <|-- BinaryOp
    BinaryOp <|.. Element~wise~BinOp
    BinaryOp <|.. LinAlgBinOp
    ʘBinaryOperator <|.. Element~wise~BinOp
```

The key components involved in tensor operations include:

1. **Value Interface**: Represents tensor and scalar values
2. **Op Interface**: Defines operation behavior
3. **Node**: Represents a value in the computational graph
4. **ApplyOp Function**: Applies an operation to input nodes

When an operation function like `Add` is called, it:
1. Creates a binary operation object with the appropriate operation type
2. Uses `binOpNode` to apply the operation
3. Creates a new node in the graph that represents the result of the operation

Sources: [operations.go:14-43](), [op_tensor.go:15-41](), [operatorPointwise_binary.go:21-29](), [values.go:12-31]()

## Integration with Gorgonia's Computational Graph

Tensor operations integrate with Gorgonia's computational graph system, allowing for the construction of complex models with automatic differentiation:

```mermaid
flowchart TD
    User["User Code"] --> CreateOp["Create Tensor\nOperation"]
    CreateOp --> ApplyOp["ApplyOp(op, inputs...)"]
    ApplyOp --> NewNode["Create New Node\nin Graph"]
    NewNode --> Execution["Execute Graph with\nTapeMachine/LispMachine"]
    Execution --> Forward["Forward Pass\nComputation"]
    Execution --> Backward["Backward Pass\n(Automatic Differentiation)"]
```

Key points about integration:

1. Tensor operations create nodes in the computational graph
2. Operations have forward implementations (through `Do` methods)
3. Many operations have corresponding differentiation implementations
4. The graph can be executed to compute both forward values and gradients

Sources: [operations.go:15-43](), [op_tensor.go:15-69](), [operatorPointwise_binary.go:430-645]()

## Value Representation

Tensor operations in Gorgonia work with two main types of values:

1. **Scalar Values**: Implemented by various types like `F64`, `F32`, `I`, etc.
2. **Tensor Values**: Implemented by `tensor.Dense`

These values implement the `Value` interface, which provides methods for accessing the shape, data, and other properties of the value.

```mermaid
classDiagram
    class Value {
        <<interface>>
        +Shape() tensor.Shape
        +Size() int
        +Data() interface{}
        +Dtype() tensor.Dtype
    }
    
    class Scalar {
        <<interface>>
        +isScalar() bool
    }
    
    class F64 {
        +float64
    }
    
    class F32 {
        +float32
    }
    
    class TensorDense {
        +tensor.Dense
    }
    
    Value <|-- Scalar
    Value <|-- TensorDense
    Scalar <|.. F64
    Scalar <|.. F32
```

Operations can work with these values directly (in `Do` methods) or through nodes in the computational graph.

Sources: [values.go:12-58](), [values_primitives.go:14-41]()

## Conclusion

Tensor operations form the mathematical foundation of the Gorgonia library, providing the building blocks needed for constructing machine learning models. These operations are integrated into the computational graph system, allowing for automatic differentiation and efficient execution.

---

# Page: Neural Network Operations

# Neural Network Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrency.go](concurrency.go)
- [const.go](const.go)
- [example_err_test.go](example_err_test.go)
- [example_iop_test.go](example_iop_test.go)
- [example_linearregression_test.go](example_linearregression_test.go)
- [example_operations_test.go](example_operations_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [nn.go](nn.go)
- [nn_amd64_test.go](nn_amd64_test.go)
- [nn_arm64_test.go](nn_arm64_test.go)
- [nn_test.go](nn_test.go)
- [op.go](op.go)
- [op_nn.go](op_nn.go)
- [op_softmax.go](op_softmax.go)
- [op_softmax_test.go](op_softmax_test.go)
- [stabilization.go](stabilization.go)

</details>



This document provides a detailed overview of the neural network operations available in Gorgonia. It covers the implementation of core building blocks necessary for constructing neural networks, including convolutions, pooling layers, normalization methods, and activation functions.

For information about basic tensor operations, see [Tensor Operations](#2.2). For details on how to execute these operations, see [Execution Engines](#2.4).

## Overview of Neural Network Operations

Gorgonia implements neural network operations as specialized operators that conform to the `Op` interface. Each operation handles different aspects of neural network computation, from convolutions and pooling to activation functions and normalization.

```mermaid
graph TD
    Op["Op Interface"] --> NNOps["Neural Network Operations"]
    
    NNOps --> Conv["Convolution Operations"]
    NNOps --> Pool["Pooling Operations"]
    NNOps --> Norm["Normalization Operations"]
    NNOps --> Act["Activation Functions"]
    NNOps --> Reg["Regularization"]
    
    Conv --> Conv2d["Conv2d"]
    Conv --> Conv1d["Conv1d"]
    Conv --> Im2Col["Im2Col"]
    Conv --> Col2Im["Col2Im"]
    
    Pool --> MaxPool2D["MaxPool2D"]
    Pool --> MaxPool1D["MaxPool1D"]
    Pool --> GlobalAvgPool["GlobalAveragePool2D"]
    
    Norm --> BatchNorm["BatchNorm"]
    
    Act --> ReLU["Rectify (ReLU)"]
    Act --> LReLU["LeakyRelu"]
    Act --> SoftMax["SoftMax/LogSoftMax"]
    
    Reg --> Dropout["Dropout"]
```

Sources: [op_nn.go](), [nn.go](). 

## Convolution Operations

Convolution is a fundamental operation in neural networks, especially for processing grid-like data such as images.

### Conv2d and Conv1d

The `Conv2d` function implements 2D convolution for CPU computation. The implementation uses the Im2Col algorithm combined with matrix multiplication for efficient computation.

```mermaid
graph LR
    Input["Input Tensor\n(BCHW)"] --> Im2Col["Im2Col"]
    Filter["Filter Tensor"] --> Reshape["Reshape Filter"]
    Im2Col --> MatMul["Matrix Multiplication"]
    Reshape --> MatMul
    MatMul --> Reshape2["Reshape Result"]
    Reshape2 --> Transpose["Transpose"]
    Transpose --> Output["Output Tensor"]
```

#### Function Signatures:

```go
// Conv2d performs 2D convolution
func Conv2d(im, filter *Node, kernelShape tensor.Shape, pad, stride, dilation []int) (retVal *Node, err error)

// Conv1d performs 1D convolution by using Conv2d with height=1
func Conv1d(in, filter *Node, kernel, pad, stride, dilation int) (*Node, error)
```

#### Parameters:

- `im`: Input tensor with shape (batch, channels, height, width)
- `filter`: Filter tensor with shape (batch, kernel, height, width)
- `kernelShape`: Shape of the filter kernel
- `pad`: Padding values (length 2 or 4)
- `stride`: Stride values (length 2)
- `dilation`: Dilation values (length 2)

Sources: [nn.go:201-310](). 

### Im2Col and Col2Im

Im2Col and Col2Im are low-level operations used by the convolution implementation:

- `Im2Col`: Converts image blocks to columns for efficient convolution computation
- `Col2Im`: Converts columns back to image format (the inverse of Im2Col)

```go
// Im2Col converts a BCHW image block to columns
func Im2Col(n *Node, kernel, pad, stride, dilation tensor.Shape) (retVal *Node, err error)
```

Sources: [op_nn.go:161-444](), [nn.go:165-199]().

## Pooling Operations

Pooling operations downsample feature maps, reducing dimensionality while preserving important information.

### MaxPool2D and MaxPool1D

MaxPool applies a kernel filter to find the maximum value within each window of the input.

```mermaid
graph TD
    subgraph "MaxPool2D Operation"
        Input["Input Tensor\n(BCHW)"] --> SlidingWindows["Sliding Windows"]
        SlidingWindows --> FindMax["Find Maximum Value\nIn Each Window"]
        FindMax --> Output["Output Tensor\n(Downsampled)"]
    end
    
    subgraph "Implementation Details"
        CreateMask["Create Mask Tensor\n(Records Positions of Max Values)"]
        ApplyPadding["Apply Padding"]
        CalculateOutput["Calculate Output Dimensions"]
    end
```

#### Function Signatures:

```go
// MaxPool2D applies the kernel filter to the input node
func MaxPool2D(x *Node, kernel tensor.Shape, pad, stride []int) (*Node, error)

// MaxPool1D applies a maxpool on the node x
func MaxPool1D(x *Node, kernel, pad, stride int) (*Node, error)
```

The pad slice can have two different lengths:
- If `len(pad) == 2`, padding is symmetric
- If `len(pad) == 4`, padding is explicit and can be asymmetric

Sources: [op_nn.go:639-1120](), [nn.go:312-380]().

### GlobalAveragePool2D

GlobalAveragePool2D computes the average of all values in each channel. It's commonly used before fully connected layers.

```go
// GlobalAveragePool2D consumes an input tensor X and applies average pooling across 
// the values in the same channel
func GlobalAveragePool2D(x *Node) (*Node, error)
```

Sources: [nn.go:443-447](), [op_nn.go:26]().

## Batch Normalization

Batch normalization normalizes activations by adjusting and scaling them, which helps training by reducing internal covariate shift.

```mermaid
graph LR
    Input["Input Tensor"] --> CalcMean["Calculate Mean"]
    Input --> CalcVar["Calculate Variance"]
    CalcMean --> Normalize["Normalize\n(x - μ)/√(σ² + ε)"]
    CalcVar --> Normalize
    Normalize --> Scale["Scale (γ)"]
    Scale --> Shift["Shift (β)"]
    Shift --> Output["Output Tensor"]
```

### BatchNorm Function

```go
// BatchNorm applies a batchnormalization
// In an evaluation only, the "op" output can be discarded.
// In training phase, γ, β can be discarded and the op should be used.
func BatchNorm(x, scale, bias *Node, momentum, epsilon float64) (retVal, γ, β *Node, op *BatchNormOp, err error)
```

During training, BatchNorm tracks running mean and variance for use during evaluation. The operator switches between training and evaluation modes.

Sources: [op_nn.go:1152-1283](), [nn.go:382-441]().

## Activation Functions

Activation functions introduce non-linearity to neural networks, allowing them to learn complex patterns.

### Rectified Linear Unit (ReLU)

ReLU is defined as f(x) = max(0, x). It's one of the most commonly used activation functions.

```go
// Rectify is a convenience function for creating rectified linear units activation functions
func Rectify(x *Node) (retVal *Node, err error)
```

Sources: [nn.go:133-163]().

### Leaky ReLU

Leaky ReLU is defined as:
- f(x) = x for x ≥ 0
- f(x) = αx for x < 0 (where α is a small positive constant)

```go
// LeakyRelu returns a node whose underlying value is:
//   f(x) = alpha * x if x < 0
//   f(x) = x for x ⩾ 0
func LeakyRelu(x *Node, alpha float64) (*Node, error)
```

Sources: [nn.go:79-131]().

### SoftMax and LogSoftMax

SoftMax normalizes input vectors into a probability distribution, often used as the final activation in classification networks.

```mermaid
graph TD
    subgraph "SoftMax Operation"
        Input["Input Vector x"] --> Exp["Calculate exp(x_i)"]
        Exp --> Sum["Sum exp(x_i)"]
        Exp --> Divide["Divide exp(x_i) by Sum"]
        Sum --> Divide
        Divide --> Output["Output Vector\n(Probability Distribution)"]
    end
```

#### Function Signatures:

```go
// Applies SoftMax to the input x
func SoftMax(x *Node, axes ...int) (*Node, error)

// Applies LogSoftMax to the input x
func LogSoftMax(x *Node, axes ...int) (*Node, error)
```

LogSoftMax combines the logarithm and softmax operations for numerical stability, especially useful in classification tasks.

Sources: [op_softmax.go:12-294]().

## Dropout

Dropout is a regularization technique that randomly sets a fraction of input units to zero during training, which helps prevent overfitting.

```go
// Dropout is a convenience function to implement dropout.
// It randomly zeroes out a *Tensor with a probability drawn from
// a uniform distribution
func Dropout(x *Node, dropProb float64) (retVal *Node, err error)
```

The `dropProb` parameter specifies the probability of dropping a unit.

Sources: [nn.go:68-77]().

## Loss Functions

### Binary Cross Entropy

Binary Cross Entropy (BCE) is a loss function commonly used for binary classification tasks.

```go
// BinaryXent is a convenience function for doing binary crossentropy stuff.
// The formula is:
// 		-(y * log(prob)) - (1-y)log(1-prob)
func BinaryXent(output, target *Node) (retVal *Node, err error)
```

Sources: [nn.go:13-66]().

## Implementation Details

Neural network operations in Gorgonia are implemented as special `Op` types that conform to the general operation interface. Many operations (like BatchNorm, SoftMax) also implement the `ADOp` interface for automatic differentiation and the `SDOp` interface for symbolic differentiation.

```mermaid
graph TD
    Op["Op Interface"] --> ADOp["ADOp\n(Automatic Differentiation)"]
    Op --> SDOp["SDOp\n(Symbolic Differentiation)"]
    Op --> UsePreallocDoer["UsePreallocDoer\n(Efficient Memory Usage)"]
    
    ADOp --> NNOperations["Neural Network Operations"]
    SDOp --> NNOperations
    UsePreallocDoer --> NNOperations
    
    NNOperations --> maxPoolOp["maxPoolOp"]
    NNOperations --> im2colOp["im2colOp"]
    NNOperations --> BatchNormOp["BatchNormOp"]
    NNOperations --> softmaxOp["softmaxOp"]
```

The operations often have corresponding differentiation operators (like `maxPoolDiffOp`, `softmaxDiffOp`) that handle gradient computation during backpropagation.

Sources: [op_nn.go:18-29](), [op_softmax.go:288-294](), [op.go:38-83]().

## Usage Examples

Here's an example of using the SoftMax operation:

```go
// Create a tensor
t := tensor.New(tensor.WithShape(2, 3), tensor.WithBacking([]float64{1, 3, 2, 3, 2, 1}))
a := NodeFromAny(g, t, WithName("a"))

// Apply SoftMax
sm := Must(SoftMax(a))

// Example output:
// ⎡0.09  0.67  0.24⎤
// ⎣0.67  0.24  0.09⎦
```

Sources: [example_operations_test.go:10-73]().

## Performance Considerations

Many neural network operations in Gorgonia are optimized for performance:

1. **Memory Reuse**: Operations implement `UsePreallocDoer` to reuse memory when possible
2. **Parallelization**: Operations like Im2Col use goroutines for parallel processing
3. **Efficient Algorithms**: Im2Col + matrix multiplication is used for convolution operations

For GPU acceleration of neural network operations, please refer to the [GPU Acceleration with CUDA](#4.1) section.

Sources: [op_nn.go:215-221](), [op_nn.go:355-381](), [nn.go:201-206]().

---

# Page: Execution Engines

# Execution Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dual.go](dual.go)
- [op_math.go](op_math.go)
- [vm.go](vm.go)
- [vm_genera.go](vm_genera.go)
- [vm_genera_test.go](vm_genera_test.go)
- [vm_tape.go](vm_tape.go)
- [vm_tape_test.go](vm_tape_test.go)
- [x/vm/bench_test.go](x/vm/bench_test.go)
- [x/vm/example_node_test.go](x/vm/example_node_test.go)
- [x/vm/machine.go](x/vm/machine.go)
- [x/vm/machine_test.go](x/vm/machine_test.go)
- [x/vm/node.go](x/vm/node.go)
- [x/vm/node_test.go](x/vm/node_test.go)
- [x/vm/pubsub.go](x/vm/pubsub.go)
- [x/vm/pubsub_test.go](x/vm/pubsub_test.go)

</details>



This page details the execution engines in Gorgonia, which are responsible for running computational graphs. Execution engines take a constructed computational graph and execute it to compute values and, when needed, their gradients. For information about how to construct computational graphs, see [Building Computational Graphs](#3.1).

## Overview

Gorgonia provides multiple virtual machines (VMs) to execute computational graphs, each with different characteristics and optimizations:

1. **TapeMachine** - A VM that pre-compiles the graph into a sequence of instructions for efficient execution
2. **LispMachine** - A VM that interprets the graph directly, offering more flexibility
3. **Machine** (experimental) - A concurrent VM that executes nodes in parallel

All execution engines implement the VM interface, which provides common methods for graph execution:

```go
type VM interface {
    RunAll() error
    Reset()
    Close() error
}
```

```mermaid
classDiagram
    class VM {
        <<interface>>
        +RunAll() error
        +Reset()
        +Close() error
    }
    
    class tapeMachine {
        -p *program
        -locMap map[*Node]register
        -cpumem []Value
        -gpumem []Value
        -pc int
        +RunAll() error
        +Reset()
    }
    
    class lispMachine {
        -g *ExprGraph
        -q []adInstr
        -sorted Nodes
        -fwd int
        -bwd int
        +RunAll() error
        +Reset()
    }
    
    class Machine {
        -nodes []*node
        -pubsub *pubsub
        +Run(ctx context.Context) error
        +Close()
    }
    
    VM <|-- tapeMachine
    VM <|-- lispMachine
    
    note for tapeMachine "Pre-compiles graph to instructions"
    note for lispMachine "Interprets graph directly"
    note for Machine "Concurrent execution model"
```

Sources: [vm.go:10-27](), [vm_tape.go:15-42](), [vm_genera.go:15-41](), [x/vm/machine.go:12-17]()

## TapeMachine

The TapeMachine pre-compiles a graph into a sequence of instructions, storing them in a program that is then executed sequentially. This approach offers performance benefits for static graphs that don't change during execution.

### Key Characteristics

- **Pre-compilation**: Converts the graph into optimized instructions before execution
- **Sequential execution**: Runs instructions one after another
- **Register-based**: Uses registers to store intermediate values
- **Static compilation**: Graph changes require recompilation
- **Memory management**: Manages both CPU and GPU memory allocations

### Structure

The TapeMachine consists of several key components:

```mermaid
flowchart TD
    subgraph "TapeMachine"
        prog["Program (p)"]
        locMap["Location Map (locMap)"]
        regCPU["CPU Registers (cpumem)"]
        regGPU["GPU Registers (gpumem)"]
        pc["Program Counter (pc)"]
        
        prog --> |"references"| Instr["Instructions (tapeInstr)"]
        locMap --> |"maps"| NodeReg["Node → Register"]
        pc --> |"points to"| Instr
        Instr --> |"reads/writes"| regCPU
        Instr --> |"reads/writes"| regGPU
    end
    
    ExprGraph --> |"compile"| prog
    ExprGraph --> |"create"| locMap
```

Sources: [vm_tape.go:15-42](), [vm_tape.go:477-515](), [vm_tape.go:526-532]()

### Usage

To create and use a TapeMachine:

```go
// Create a new TapeMachine for a graph
machine := NewTapeMachine(g)
defer machine.Close() // Always close to release resources

// Execute the graph
if err := machine.RunAll(); err != nil {
    // Handle error
}

// Reset the machine for another run
machine.Reset()
```

Sources: [vm_tape.go:44-83](), [vm_tape.go:121-125](), [vm_tape.go:136-139](), [vm_tape.go:213-249]()

## LispMachine

The LispMachine executes a graph by traversing and interpreting it directly, without pre-compilation. This provides more flexibility for dynamic graphs that may change during execution.

### Key Characteristics

- **Direct interpretation**: Executes the graph by traversing it directly
- **Dynamic execution**: Handles changes to the graph during execution
- **Automatic differentiation**: Supports both forward and backward passes
- **Flexible execution modes**: Can run forward-only, backward-only, or both

### Structure

The LispMachine's execution follows these steps:

```mermaid
flowchart TD
    subgraph "LispMachine"
        g["Expression Graph (g)"]
        sorted["Sorted Nodes (sorted)"]
        backprop["Backpropagation Queue (q)"]
        fwdIdx["Forward Index (fwd)"]
        bwdIdx["Backward Index (bwd)"]
    end
    
    g --> |"sort"| sorted
    sorted --> |"forward pass"| Values["Node Values"]
    Values --> |"build"| backprop
    backprop --> |"backward pass"| Gradients["Node Gradients"]
    
    fwdIdx --> |"tracks"| sorted
    bwdIdx --> |"tracks"| backprop
```

Sources: [vm_genera.go:15-41](), [vm_genera.go:43-74](), [vm_genera.go:260-294](), [vm_genera.go:296-510]()

### Usage

To create and use a LispMachine:

```go
// Create a new LispMachine for a graph
machine := NewLispMachine(g)
defer machine.Close() // Always close to release resources

// Execute the graph
if err := machine.RunAll(); err != nil {
    // Handle error
}

// Reset the machine for another run
machine.Reset()
```

Sources: [vm_genera.go:43-74](), [vm_genera.go:110-113](), [vm_genera.go:115-118](), [vm_genera.go:120-190]()

## Machine (Experimental)

The Machine in the x/vm package is an experimental execution engine that runs nodes concurrently. It uses Go's concurrency primitives (goroutines and channels) for node communication and execution.

### Key Characteristics

- **Concurrent execution**: Executes nodes in parallel where possible
- **Channel-based communication**: Uses channels for data flow between nodes
- **Pub-sub pattern**: Implements a publish-subscribe pattern for data distribution
- **Context-aware**: Supports context-based cancellation and timeouts

### Structure

The concurrent Machine works with a network of nodes connected by channels:

```mermaid
flowchart TD
    subgraph "Machine"
        nodes["Nodes"]
        pubsub["Publish-Subscribe"]
        
        pubsub --> |"connects"| nodes
    end
    
    subgraph "Node Network"
        n1["Node 1"]
        n2["Node 2"]
        n3["Node 3"]
        
        n1 --> |"outputC"| ch1["Channel 1"]
        ch1 --> |"inputC"| n2
        n2 --> |"outputC"| ch2["Channel 2"]
        ch2 --> |"inputC"| n3
    end
    
    ExprGraph --> |"creates"| nodes
    nodes --> |"implements"| n1
    nodes --> |"implements"| n2
    nodes --> |"implements"| n3
```

Sources: [x/vm/machine.go:12-17](), [x/vm/machine.go:18-45](), [x/vm/node.go:15-24](), [x/vm/pubsub.go:10-25]()

### Usage

To create and use the concurrent Machine:

```go
// Create a new Machine for a graph
machine := NewMachine(g)
defer machine.Close() // Always close to release resources

// Create a context for execution (with timeout if needed)
ctx, cancel := context.WithTimeout(context.Background(), time.Second)
defer cancel()

// Execute the graph
if err := machine.Run(ctx); err != nil {
    // Handle error
}

// Get results from nodes by ID
result := machine.GetResult(nodeID)
```

Sources: [x/vm/machine.go:96-104](), [x/vm/machine.go:106-124](), [x/vm/machine.go:147-179](), [x/vm/machine.go:182-189]()

## Comparison and Selection

When choosing an execution engine, consider the following characteristics:

| Feature | TapeMachine | LispMachine | Machine (x/vm) |
|---------|-------------|-------------|----------------|
| **Performance** | High (static graphs) | Medium | Potentially high (concurrent) |
| **Flexibility** | Low (static graphs) | High (dynamic graphs) | Medium |
| **Memory usage** | Optimized | Higher | Higher |
| **Dynamic graphs** | No | Yes | Partial |
| **Concurrency** | No | No | Yes |
| **Maturity** | Stable | Stable | Experimental |
| **Automatic differentiation** | Yes | Yes | No (computation only) |

### Recommendations

- **TapeMachine**: Use for performance-critical applications with static graphs
- **LispMachine**: Use for development, experimentation, or when graph structure changes
- **Machine (x/vm)**: Consider for concurrent execution when gradient computation is not needed

Sources: [vm_tape.go](), [vm_genera.go](), [x/vm/machine.go]()

## Configuration Options

All execution engines can be configured with various options using the `VMOpt` function type. These options include:

- Logging and debugging controls
- NaN and Inf watching
- Execution modes (forward-only, backward-only)
- Memory management settings

### Common VM Options

```go
// Enable evaluation mode (disables training mode for ops)
machine := NewTapeMachine(g, EvalMode())

// Add logging with custom format
logger := log.New(os.Stdout, "", 0)
machine := NewLispMachine(g, WithLogger(logger), WithValueFmt("%3.3f"))

// Watch for NaNs and Infs during execution
machine := NewTapeMachine(g, WithNaNWatch(), WithInfWatch())

// Execute only forward or backward pass (LispMachine only)
machine := NewLispMachine(g, ExecuteFwdOnly())
machine := NewLispMachine(g, ExecuteBwdOnly())

// Enable tracing for debugging (TapeMachine only)
machine := NewTapeMachine(g, TraceExec())
```

Sources: [vm.go:42-329]()

## Execution Engine Details

### TapeMachine Instruction Types

The TapeMachine executes different types of instructions:

- `alloc`: Allocates memory for values
- `free`: Frees GPU memory
- `loadArg`: Loads values from graph nodes
- `execOp`: Executes operations
- `readInstr`: Reads values from the machine's memory
- `deviceTransport`: Moves data between CPU and GPU

Sources: [vm_tape.go:562-811]()

### LispMachine Execution Process

The LispMachine executes a graph in two phases:

1. **Forward pass**: Traverses nodes in topological order, computing values
2. **Backward pass**: Traverses automatic differentiation instructions to compute gradients

The core of LispMachine's automatic differentiation is the `adInstr` type, which wraps an `ADOp` with context and handles the differentiation process.

Sources: [vm_genera.go:260-294](), [vm_genera.go:296-510](), [vm_genera.go:657-682]()

### Dual Values

Both TapeMachine and LispMachine use dual values (`dualValue`) for automatic differentiation. A dual value contains both the original value and its derivative.

```go
type dualValue struct {
    Value // The original value
    d Value // The derivative
}
```

Sources: [dual.go:11-14](), [dual.go:153-162](), [dual.go:262-291]()

## Conclusion

Execution engines are a critical component of Gorgonia, responsible for running computational graphs efficiently. The appropriate choice of execution engine depends on your specific needs:

- Use **TapeMachine** for performance with static graphs
- Use **LispMachine** for flexibility with dynamic graphs
- Consider the experimental **Machine** (x/vm) for concurrent execution

Each engine provides different tradeoffs between performance, flexibility, and features. Understanding these differences will help you choose the most appropriate engine for your machine learning workloads.

---

# Page: Working with Gorgonia

# Working with Gorgonia

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [compile.go](compile.go)
- [compile_test.go](compile_test.go)
- [differentiation.go](differentiation.go)
- [example_autodiff_test.go](example_autodiff_test.go)
- [example_basic_test.go](example_basic_test.go)
- [example_symdiff_test.go](example_symdiff_test.go)
- [gorgonia.go](gorgonia.go)
- [gorgonia_test.go](gorgonia_test.go)
- [graph.go](graph.go)
- [graph_test.go](graph_test.go)
- [media/Logo.png](media/Logo.png)
- [media/Logo.svg](media/Logo.svg)
- [media/Logo_horizontal.png](media/Logo_horizontal.png)
- [media/Logo_horizontal.svg](media/Logo_horizontal.svg)
- [media/Logo_horizontal_small.png](media/Logo_horizontal_small.png)
- [node.go](node.go)
- [op_infidel.go](op_infidel.go)
- [regalloc.go](regalloc.go)
- [utils.go](utils.go)

</details>



This page provides a comprehensive guide to using Gorgonia, a library that helps facilitate machine learning in Go. It covers the essential concepts and practices for effectively working with Gorgonia's computation graph paradigm. For detailed information about specific components, please refer to [Core Components](#2) or for advanced features, see [Advanced Features](#4).

## The Gorgonia Programming Model

Gorgonia works by creating a computation graph and then executing it. Think of it as a specialized programming language limited to mathematical functions without branching capabilities. This paradigm is similar to Microsoft's CNTK's BrainScript, where building a computation graph and running it are separate concerns.

```mermaid
flowchart TB
    subgraph "Working with Gorgonia"
        direction TB
        Build["1. Build Computation Graph"]
        Compile["2. Compile Graph"]
        Execute["3. Execute Graph"]
        Result["4. Extract Results"]
        
        Build --> Compile
        Compile --> Execute
        Execute --> Result
    end
```

Sources: [README.md:55-111](), [graph.go:12-59]()

## Building Computation Graphs

The first step in using Gorgonia is to create a computation graph that represents your mathematical operations. This is done by creating nodes and connecting them with operations.

### Creating a Graph

Start by creating a new graph:

```mermaid
flowchart LR
    StartNew["Create New Graph"] -- "NewGraph()" --> Graph["ExprGraph"]
    Graph -- "AddNode()" --> Node["Add Nodes"]
    Node -- "operations" --> Operations["Connect with Operations"]
```

Sources: [gorgonia.go:41-84](), [graph.go:41-58]()

### Creating Nodes

Gorgonia provides several ways to create nodes in a graph:

| Node Type | Creation Function | Description |
|-----------|-------------------|-------------|
| Scalar    | `NewScalar(g, dtype, ...opts)` | Creates a 0-dimensional tensor (scalar value) |
| Vector    | `NewVector(g, dtype, ...opts)` | Creates a 1-dimensional tensor |
| Matrix    | `NewMatrix(g, dtype, ...opts)` | Creates a 2-dimensional tensor |
| Tensor    | `NewTensor(g, dtype, dims, ...opts)` | Creates an n-dimensional tensor |
| Constant  | `NewConstant(val, ...opts)` | Creates a constant with the provided value |
| Random    | `UniformRandomNode()`, `GaussianRandomNode()` | Creates nodes with random values |

Sources: [gorgonia.go:14-22](), [gorgonia.go:41-208]()

### Defining Operations

Once you have created nodes, you can define operations between them to build your computation graph:

```mermaid
flowchart TB
    subgraph "Expression Graph Operations"
        direction TB
        ArithOps["Arithmetic Operations"]
        MathOps["Mathematical Functions"]
        NNOps["Neural Network Operations"]
        ManipOps["Tensor Manipulations"]
        
        ArithOps --> |"Add, Sub, Mul, Div, etc."| Expression["Expression Graph"]
        MathOps --> |"Log, Exp, Tanh, etc."| Expression
        NNOps --> |"Conv2d, MaxPool2D, etc."| Expression
        ManipOps --> |"Concat, Slice, etc."| Expression
    end
```

Sources: [README.md:62-111](), [gorgonia.go:211-257]()

### Example: Building a Simple Graph

Here's how to build a simple graph that computes z = x + y:

```mermaid
flowchart LR
    x["x (scalar)"] -- "input" --> Add["Add operation"]
    y["y (scalar)"] -- "input" --> Add
    Add -- "output" --> z["z (result)"]
```

Sources: [example_basic_test.go:1-40]()

## Running Computations

After building your computation graph, you need to execute it to get results.

### Virtual Machines

Gorgonia provides two main virtual machines for executing graphs:

1. **TapeMachine**: Compiles the graph into instructions that are executed sequentially
2. **LispMachine**: Interprets the graph directly

```mermaid
flowchart TB
    subgraph "Virtual Machines"
        direction TB
        Graph["Expression Graph"] --> TapeMachine["TapeMachine\n(Compiler-based)"]
        Graph --> LispMachine["LispMachine\n(Interpreter-based)"]
        
        TapeMachine --> |"RunAll()"| Results["Computed Values"]
        LispMachine --> |"RunAll()"| Results
    end
```

Sources: [README.md:93-105](), [compile.go:15-104]()

### Setting Input Values

Before executing the graph, you need to set values for input nodes using the `Let()` function:

```mermaid
flowchart LR
    Value["Initial Value"] -- "Let(node, value)" --> Node["Input Node"]
    Node --> VM["Virtual Machine"]
    VM -- "RunAll()" --> Result["Computed Result"]
```

Sources: [gorgonia.go:245-296](), [README.md:93-105]()

## Working with Values

After execution, you can extract results from the graph using the `Value()` method on nodes.

### Reading Values

```mermaid
flowchart LR
    Node["Result Node"] -- "Value()" --> Value["Result Value"]
    Node -- "Read(node, &value)" --> ExternalVar["External Variable"]
```

Sources: [gorgonia.go:434-444](), [gorgonia.go:307-318](), [node.go:434-444]()

### Value Types

Gorgonia provides several value types to work with:

| Value Type | Description | Usage |
|------------|-------------|-------|
| Scalar values | Single numerical values | Simple calculations |
| Tensor values | Multi-dimensional arrays | Neural networks, matrix operations |
| Dual values | Values with associated gradients | Automatic differentiation |

Sources: [node.go:434-455](), [utils.go:55-109]()

## Automatic Differentiation

Gorgonia supports automatic differentiation, which is crucial for training neural networks and other gradient-based optimization.

```mermaid
flowchart TB
    subgraph "Automatic Differentiation"
        direction TB
        Cost["Cost Node"] -- "Grad(cost, wrt...)" --> Grads["Gradient Nodes"]
        Grads --> Solver["Optimization Solver"]
        Solver --> Update["Parameter Updates"]
        Update --> NewParams["Updated Parameters"]
    end
```

Sources: [differentiation.go:123-332](), [gorgonia.go:210-243]()

### Computing Gradients

To compute gradients, use the `Grad()` function:

```mermaid
flowchart LR
    Cost["Cost Node"] -- "Grad(cost, wrt...)" --> Grads["Gradient Nodes"]
```

Sources: [gorgonia.go:210-243](), [differentiation.go:123-332]()

## Complete Workflow

A typical workflow in Gorgonia combines all the above steps:

```mermaid
flowchart TB
    subgraph "Complete Workflow"
        direction TB
        Graph["Create Graph"] --> Nodes["Create Nodes"]
        Nodes --> Operations["Define Operations"]
        Operations --> VM["Create Virtual Machine"]
        VM --> SetValues["Set Input Values"]
        SetValues --> Run["Run Computation"]
        Run --> Extract["Extract Results"]
        
        subgraph "For Training"
            Cost["Define Cost Function"]
            Grads["Calculate Gradients"]
            Update["Update Parameters"]
            Loop["Repeat Training Loop"]
            
            Cost --> Grads
            Grads --> Update
            Update --> Loop
            Loop --> Cost
        end
        
        Extract --> Cost
    end
```

Sources: [README.md:55-116](), [example_basic_test.go:10-40]()

## Common Patterns and Best Practices

### Memory Management

Gorgonia requires careful memory management, especially when using GPU acceleration:

1. Use `defer machine.Close()` to ensure resources are properly released
2. For GPU operations, explicitly free tensors when no longer needed

Sources: [README.md:185-192](), [example_basic_test.go:28-29]()

### Error Handling

Proper error handling is essential in Gorgonia:

```mermaid
flowchart LR
    Op["Operation\n(e.g., Add)"] -- "Returns (Node, error)" --> Check["Check Error"]
    Check -- "if err != nil" --> HandleErr["Handle Error"]
    Check -- "else" --> ContinueOp["Continue Operations"]
```

You can also use the `Must()` helper function to panic on errors:

```mermaid
flowchart LR
    Op["Operation\n(e.g., Add)"] -- "Returns (Node, error)" --> Must["Must(node, err)"]
    Must --> ContinueOp["Continue Operations"]
```

Sources: [gorgonia.go:14-22](), [example_basic_test.go:15-25]()

### Working with Different Devices

Gorgonia supports both CPU and CUDA computation:

```mermaid
flowchart LR
    subgraph "Device Support"
        direction LR
        Node["Node"] -- "Device()" --> DevInfo["Device Information"]
        DevInfo -- "CPU" --> CPUOp["CPU Operation"]
        DevInfo -- "CUDA" --> GPUOp["CUDA Operation"]
    end
```

Sources: [node.go:502-503](), [README.md:118-122]()

## Conclusion

Working with Gorgonia involves creating computation graphs, defining operations, and executing them using virtual machines. Understanding this workflow is essential for effectively using Gorgonia for machine learning tasks. For more specific information on building graphs, running computations, automatic differentiation, and training models, refer to the following pages:

- [Building Computational Graphs](#3.1)
- [Running Computations](#3.2)
- [Automatic Differentiation](#3.3)
- [Training Models](#3.4)
- [GPU Acceleration with CUDA](#4.1)

Sources: [README.md:39-116](), [graph.go:12-59](), [node.go:22-60]()

---

# Page: Building Computational Graphs

# Building Computational Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compile.go](compile.go)
- [differentiation.go](differentiation.go)
- [gorgonia.go](gorgonia.go)
- [gorgonia_test.go](gorgonia_test.go)
- [graph.go](graph.go)
- [graph_test.go](graph_test.go)
- [node.go](node.go)
- [op_infidel.go](op_infidel.go)
- [regalloc.go](regalloc.go)
- [utils.go](utils.go)

</details>



This document explains how to create and manipulate computational graphs in Gorgonia. Computational graphs are the fundamental data structure in Gorgonia that represent mathematical expressions as directed acyclic graphs (DAGs). Every machine learning model in Gorgonia is represented as a computational graph.

For information about running these computational graphs, see [Running Computations](#3.2). For understanding how automatic differentiation works on these graphs, see [Automatic Differentiation](#3.3).

## Introduction to Computational Graphs

A computational graph is a directed acyclic graph where nodes represent operations or variables, and edges represent data flowing between operations. In Gorgonia, this is implemented through two primary types:

1. `ExprGraph` - The container for the entire computational graph
2. `Node` - Individual units within the graph that represent operations or values

```mermaid
graph TD
    subgraph "Computational Graph Structure"
        ExprGraph["ExprGraph"]
        Node["Node"]
        Value["Value Interface"]
        Op["Op Interface"]
        
        ExprGraph -- "contains" --> Node
        Node -- "has operation" --> Op
        Node -- "has value" --> Value
        Node -- "connects to" --> Node
    end
```

Sources: [graph.go:12-58](graph.go:12-58), [node.go:18-60](node.go:18-60)

## Creating a New Graph

Creating a graph is the first step in building any model in Gorgonia. The `NewGraph()` function returns a new empty `ExprGraph` instance.

```go
g := gorgonia.NewGraph()
```

You can optionally provide a name for the graph:

```go
g := gorgonia.NewGraph(gorgonia.WithGraphName("myGraph"))
```

Sources: [graph.go:41-58](graph.go:41-58)

## Adding Nodes to a Graph

There are several ways to add nodes to a graph. Nodes can represent input variables, constants, or operations.

### Creating Input Variables

Input variables are nodes that will receive values during computation. They are the inputs to your model.

```mermaid
graph TD
    subgraph "Creating Input Nodes"
        g["ExprGraph"]
        
        scalar["Scalar Node"]
        vector["Vector Node"]
        matrix["Matrix Node"]
        tensor["Tensor Node"]
        
        g -- "NewScalar()" --> scalar
        g -- "NewVector()" --> vector
        g -- "NewMatrix()" --> matrix
        g -- "NewTensor()" --> tensor
    end
```

Sources: [gorgonia.go:46-84](gorgonia.go:46-84)

#### Scalar Variables

To create a scalar variable (a single value):

```go
x := gorgonia.NewScalar(g, gorgonia.Float64)
```

#### Vector Variables

To create a vector variable (1D tensor):

```go
// Create a vector with float64 values
x := gorgonia.NewVector(g, gorgonia.Float64)

// Create a 3-element vector with float32 values
x := gorgonia.NewVector(g, gorgonia.Float32, gorgonia.WithShape(3))
```

#### Matrix Variables

To create a matrix variable (2D tensor):

```go
// Create a 2x3 matrix with float64 values
x := gorgonia.NewMatrix(g, gorgonia.Float64, gorgonia.WithShape(2, 3))
```

#### Tensor Variables

For tensors with more than 2 dimensions:

```go
// Create a 2x3x4 tensor with float32 values
x := gorgonia.NewTensor(g, gorgonia.Float32, 3, gorgonia.WithShape(2, 3, 4))
```

Sources: [gorgonia.go:46-84](gorgonia.go:46-84)

### Creating Constants

Constants are nodes with fixed values that don't change during computation.

```go
// Scalar constant
c := gorgonia.NewConstant(3.14)

// Tensor constant
t := tensor.New(tensor.WithBacking([]float64{1, 2, 3}), tensor.WithShape(3))
ct := gorgonia.NewConstant(t)
```

Sources: [gorgonia.go:86-126](gorgonia.go:86-126)

### Creating Nodes from Existing Values

You can also create a node directly from any compatible Go value:

```go
// Create from scalar
x := gorgonia.NodeFromAny(g, 42.0)

// Create from tensor
t := tensor.New(tensor.WithBacking([]float64{1, 2, 3}), tensor.WithShape(3))
nt := gorgonia.NodeFromAny(g, t)
```

Sources: [gorgonia.go:24-44](gorgonia.go:24-44)

### Creating Random Nodes

For initializing weights or sampling operations, you can create nodes with random values:

```go
// Uniform random values between -1 and 1, shape 3x4
r := gorgonia.UniformRandomNode(g, gorgonia.Float64, -1, 1, 3, 4)

// Gaussian random values with mean 0 and std 1, shape 3x4
r := gorgonia.GaussianRandomNode(g, gorgonia.Float64, 0, 1, 3, 4)
```

Sources: [gorgonia.go:128-183](gorgonia.go:128-183)

## Creating Operations (Building the Graph)

Once you have input nodes, you can build the computational graph by applying operations to them. Operations create new nodes in the graph.

```mermaid
graph TD
    subgraph "Building Computational Graph with Operations"
        g["ExprGraph"]
        x["Input x"]
        y["Input y"]
        z["z = x + y"]
        w["w = z * 2"]
        cost["cost = Sum(w)"]
        
        g -- "contains" --> x
        g -- "contains" --> y
        g -- "contains" --> z
        g -- "contains" --> w
        g -- "contains" --> cost
        
        x -- "input to" --> z
        y -- "input to" --> z
        z -- "input to" --> w
        w -- "input to" --> cost
    end
```

Sources: [node.go:28-54](node.go:28-54)

### Basic Operations

Gorgonia provides various operations through functions that accept nodes and return new nodes:

```go
// Addition
z := gorgonia.Must(gorgonia.Add(x, y))

// Multiplication
z := gorgonia.Must(gorgonia.Mul(x, y))

// Matrix multiplication
z := gorgonia.Must(gorgonia.Dot(x, y))

// Elementwise functions
z := gorgonia.Must(gorgonia.Tanh(x))
```

The `Must` function is a helper that panics if an error occurs, simplifying your code when you expect operations to succeed.

Sources: [gorgonia.go:15-22](gorgonia.go:15-22)

### Node Construction Options

When creating nodes, you can provide additional options using functional options pattern:

```go
// Create a node with a name
x := gorgonia.NewScalar(g, gorgonia.Float64, gorgonia.WithName("x"))

// Create a node with a specific shape
x := gorgonia.NewVector(g, gorgonia.Float64, gorgonia.WithShape(3))

// Create a node with an initial value
x := gorgonia.NewVector(g, gorgonia.Float64, gorgonia.WithShape(3), 
    gorgonia.WithInit(gorgonia.Ones()))
```

Sources: [node.go:62-206](node.go:62-206)

## Setting and Reading Values

### Binding Values to Nodes

To set the value of an input node:

```go
// Create a scalar node
x := gorgonia.NewScalar(g, gorgonia.Float64)

// Set its value
gorgonia.Let(x, 3.14)

// For tensor nodes
t := tensor.New(tensor.WithBacking([]float64{1, 2, 3}), tensor.WithShape(3))
v := gorgonia.NewVector(g, gorgonia.Float64, gorgonia.WithShape(3))
gorgonia.Let(v, t)
```

Sources: [gorgonia.go:245-258](gorgonia.go:245-297), [gorgonia_test.go:108-142](gorgonia_test.go:108-142)

### Reading Values from the Graph

To extract values from the graph after computation:

```go
// Create a variable to store the result
var result gorgonia.Value

// Create a read operation to extract the value into result
read := gorgonia.Read(node, &result)

// After running the machine, result will contain the computed value
```

Sources: [gorgonia.go:308-318](gorgonia.go:308-318), [gorgonia_test.go:144-156](gorgonia_test.go:144-156)

## Graph Manipulation

### Node Relationships

Nodes in the graph maintain parent-child relationships. Child nodes are the inputs to an operation, and the result becomes a parent node.

```mermaid
graph TD
    subgraph "Node Relationships in Graph"
        x["x (Input Node)"]
        y["y (Input Node)"]
        add["+ (Operation)"]
        z["z (Result Node)"]
        
        x -- "child of" --> add
        y -- "child of" --> add
        add -- "creates" --> z
    end
```

Sources: [node.go:22-60](node.go:22-60), [graph.go:213-233](graph.go:213-233)

### Creating Subgraphs

You can extract portions of a graph using methods like `Subgraph`, `SubgraphRoots`, and `ExactSubgraphRoots`:

```go
// Create a subgraph containing only the nodes reachable from z
subg := g.SubgraphRoots(z)

// Create a subgraph with only specific nodes
subg := g.Subgraph(x, y, z)
```

Sources: [graph.go:627-734](graph.go:627-734), [graph_test.go:164-233](graph_test.go:164-233)

### Cloning Graphs

You can create a copy of an entire graph:

```go
g2 := g.Clone().(*gorgonia.ExprGraph)
```

Sources: [graph.go:60-134](graph.go:60-134), [graph_test.go:247-389](graph_test.go:247-389)

## Graph Compilation

Before execution, graphs are compiled into programs that can be executed by Gorgonia's virtual machines.

```mermaid
graph LR
    subgraph "Graph Compilation Process"
        g["ExprGraph"]
        sort["Sort Nodes"]
        analyze["Analyze Data Flow"]
        alloc["Allocate Registers"]
        prog["Compiled Program"]
        
        g --> sort
        sort --> analyze
        analyze --> alloc
        alloc --> prog
    end
```

Sources: [compile.go:15-60](compile.go:15-60)

The compilation process:
1. Sorts the nodes in topological order
2. Analyzes the data flow between nodes
3. Allocates registers for storing values
4. Generates a program of instructions

```go
// Compile a graph into a program for TapeMachine
prog, locMap, err := gorgonia.Compile(g)
```

You can also compile just a portion of a graph using `CompileFunction`:

```go
// Compile only the path from inputs to outputs
prog, locMap, err := gorgonia.CompileFunction(g, inputs, outputs)
```

Sources: [compile.go:15-104](compile.go:15-104)

## Best Practices for Building Computational Graphs

1. **Create the graph first**: Always create the graph before adding nodes.

2. **Use `Must` when appropriate**: If you expect operations to succeed, use `Must` to simplify your code.

3. **Name important nodes**: Add names to significant nodes for easier debugging.
   ```go
   x := gorgonia.NewScalar(g, gorgonia.Float64, gorgonia.WithName("input_x"))
   ```

4. **Check for errors**: Operations can fail if dimensions don't match or types are incompatible.
   ```go
   z, err := gorgonia.Add(x, y)
   if err != nil {
       // handle error
   }
   ```

5. **Use subgraphs for complex models**: Break down complex models into logical components using subgraphs.

6. **Release resources**: When you're done with a graph, call `g.UnbindAll()` to release memory.

Sources: [graph.go:268-283](graph.go:268-283)

## Example: Building a Simple Linear Regression

Here's a complete example of building a simple linear regression model:

```go
// Create a new computation graph
g := gorgonia.NewGraph()

// Create input variable x
x := gorgonia.NewMatrix(g, gorgonia.Float64, gorgonia.WithShape(100, 1), gorgonia.WithName("x"))

// Create target variable y
y := gorgonia.NewMatrix(g, gorgonia.Float64, gorgonia.WithShape(100, 1), gorgonia.WithName("y"))

// Initialize weights randomly
w := gorgonia.NewMatrix(g, gorgonia.Float64, gorgonia.WithShape(1, 1), gorgonia.WithInit(gorgonia.GlorotN(1.0)), gorgonia.WithName("w"))
b := gorgonia.NewMatrix(g, gorgonia.Float64, gorgonia.WithShape(1, 1), gorgonia.WithInit(gorgonia.Zeroes()), gorgonia.WithName("b"))

// Build computation graph: ŷ = x·w + b
xwmul := gorgonia.Must(gorgonia.Mul(x, w))
pred := gorgonia.Must(gorgonia.Add(xwmul, b))

// Define cost function: MSE = (ŷ - y)²/n
diff := gorgonia.Must(gorgonia.Sub(pred, y))
square := gorgonia.Must(gorgonia.Square(diff))
cost := gorgonia.Must(gorgonia.Mean(square))

// Get gradients
grads, err := gorgonia.Grad(cost, w, b)
if err != nil {
    log.Fatal(err)
}
```

This example shows how to:
1. Create a graph
2. Add input, target, and parameter nodes
3. Build a computational graph for the prediction
4. Define a cost function
5. Compute gradients for the parameters

Sources: [gorgonia.go:210-243](gorgonia.go:210-243), [differentiation.go:123-332](differentiation.go:123-332)

## Summary

Building computational graphs in Gorgonia involves:
1. Creating a graph with `NewGraph()`
2. Adding input nodes with functions like `NewScalar()`, `NewVector()`, etc.
3. Creating operations between nodes to build the computational structure
4. Manipulating the graph with functions like `Subgraph()` and `Clone()`
5. Compiling the graph for execution

The resulting graph can be run using Gorgonia's execution engines (see [Running Computations](#3.2)) and differentiated automatically for gradient-based optimization (see [Automatic Differentiation](#3.3)).

---

# Page: Running Computations

# Running Computations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dual.go](dual.go)
- [op_math.go](op_math.go)
- [vm.go](vm.go)
- [vm_genera.go](vm_genera.go)
- [vm_genera_test.go](vm_genera_test.go)
- [vm_tape.go](vm_tape.go)
- [vm_tape_test.go](vm_tape_test.go)
- [x/vm/bench_test.go](x/vm/bench_test.go)
- [x/vm/example_node_test.go](x/vm/example_node_test.go)
- [x/vm/machine.go](x/vm/machine.go)
- [x/vm/machine_test.go](x/vm/machine_test.go)
- [x/vm/node.go](x/vm/node.go)
- [x/vm/node_test.go](x/vm/node_test.go)
- [x/vm/pubsub.go](x/vm/pubsub.go)
- [x/vm/pubsub_test.go](x/vm/pubsub_test.go)

</details>



This page explains how to execute computational graphs in Gorgonia using different execution engines. After you've built a computational graph (see [Building Computational Graphs](#3.1)), you need to run computations on it to obtain results. Gorgonia provides multiple Virtual Machine (VM) implementations to execute computations efficiently.

## Overview of Execution Engines

Gorgonia provides multiple VM implementations for executing computational graphs:

```mermaid
classDiagram
    class VM {
        <<interface>>
        +RunAll() error
        +Reset()
        +Close() error
    }

    class tapeMachine {
        -p *program
        -locMap map[*Node]register
        -cpumem []Value
        -gpumem []Value
        -pc int
        +RunAll() error
        +Reset()
    }

    class lispMachine {
        -g *ExprGraph
        -q []adInstr
        -sorted Nodes
        -fwd int
        -bwd int
        +RunAll() error
        +Reset()
    }

    class Machine {
        -nodes []*node
        -pubsub *pubsub
        +Run(ctx context.Context) error
        +Close()
    }

    VM <|-- tapeMachine
    VM <|-- lispMachine
    
    note for tapeMachine "Pre-compiles graph to instructions"
    note for lispMachine "Interprets graph directly"
    note for Machine "Experimental concurrent execution model"
```

Sources: [vm.go:10-27](), [vm_tape.go:15-42](), [vm_genera.go:15-41](), [x/vm/machine.go:12-17]()

Each VM implementation has different characteristics:

| VM Type | Compilation | Execution Model | Best For | Trade-offs |
|---------|-------------|-----------------|----------|------------|
| TapeMachine | Pre-compiles graph to instructions | Sequential | Performance-critical stable graphs | Less dynamic, higher startup time |
| LispMachine | No pre-compilation | Traverses graph during execution | Dynamic graphs, research | Slower execution |
| Machine (x/vm) | No pre-compilation | Concurrent execution | Highly parallel workloads | Experimental |

Sources: [vm.go:10-21](), [vm_tape.go:44-83](), [vm_genera.go:43-74](), [x/vm/machine.go:18-46]()

## TapeMachine: Pre-compiled Sequential Execution

The TapeMachine is Gorgonia's primary execution engine. It pre-compiles the graph into a sequence of instructions and then executes them in order.

```mermaid
flowchart TD
    subgraph "TapeMachine Execution"
        A["Create TapeMachine"] --> B["Compile Graph to Program"]
        B --> C["Allocate Memory"]
        C --> D["Execute Instructions Sequentially"]
        D --> E["Extract Results"]
        
        F["Reset"] --> C
    end
```

Sources: [vm_tape.go:44-83](), [vm_tape.go:121-125](), [vm_tape.go:212-249]()

### Creating a TapeMachine

To create a TapeMachine:

```go
machine := gorgonia.NewTapeMachine(g)
defer machine.Close()  // Always close machines to free resources
```

Sources: [vm_tape.go:44-83]()

The `NewTapeMachine` function takes an `*ExprGraph` and optional configuration parameters:

```go
// Example with options
machine := gorgonia.NewTapeMachine(g, 
    gorgonia.WithLogger(logger),
    gorgonia.WithWatchlist(node1, node2),
    gorgonia.WithNaNWatch())
```

Sources: [vm.go:42-186](), [vm_tape.go:44-83]()

### Running Computations with TapeMachine

To execute computations using the TapeMachine:

```go
// Run all instructions
if err := machine.RunAll(); err != nil {
    log.Fatal(err)
}

// After execution, values are bound to their respective nodes
fmt.Println(node.Value())

// Reset the machine to run again
machine.Reset()
```

Sources: [vm_tape.go:212-249](), [vm_tape.go:121-139]()

Internally, the TapeMachine executes a program that consists of instructions such as:
- `alloc`: Allocate memory for values
- `loadArg`: Load input values
- `execOp`: Execute operations
- `free`: Free memory
- `letInstr`: Assign values

Sources: [vm_tape.go:478-519](), [vm_tape.go:553-759]()

## LispMachine: Graph-Traversing Execution

The LispMachine executes the graph by traversing it directly without pre-compilation. It's more flexible for dynamic graphs but generally slower than the TapeMachine.

```mermaid
flowchart TD
    subgraph "LispMachine Execution"
        A["Create LispMachine"] --> B["Topologically Sort Graph"]
        B --> C["Execute Forward Pass"]
        C --> D["Queue Autodiff Instructions"]
        D --> E["Execute Backward Pass"]
        
        F["Reset"] --> C
    end
```

Sources: [vm_genera.go:43-74](), [vm_genera.go:110-113](), [vm_genera.go:120-194]()

### Creating a LispMachine

```go
machine := gorgonia.NewLispMachine(g)
defer machine.Close()
```

The LispMachine also accepts configuration options:

```go
// Example with options
machine := gorgonia.NewLispMachine(g,
    gorgonia.ExecuteFwdOnly(),     // Only run forward pass
    gorgonia.LogFwd(),             // Log forward execution
    gorgonia.WithWatchlist(node))  // Watch specific nodes
```

Sources: [vm_genera.go:43-74](), [vm.go:185-227]()

### Running Computations with LispMachine

To execute computations using the LispMachine:

```go
// Run all computations (forward and backward if configured)
if err := machine.RunAll(); err != nil {
    log.Fatal(err)
}

// Get results
fmt.Println(node.Value())

// Reset the machine
machine.Reset()
```

Sources: [vm_genera.go:120-194](), [vm_genera.go:110-113]()

The LispMachine can execute only the forward pass or only the backward pass, making it useful for specific situations:

```go
// Forward-only execution
machine := gorgonia.NewLispMachine(g, gorgonia.ExecuteFwdOnly())

// Backward-only execution (assuming forward has been run)
machine := gorgonia.NewLispMachine(g, gorgonia.ExecuteBwdOnly())
```

Sources: [vm.go:185-213]()

## Experimental Machine (x/vm)

The `x/vm.Machine` provides a concurrent execution model that can potentially better utilize modern multi-core processors.

```mermaid
flowchart TD
    subgraph "x/vm.Machine Execution"
        A["Create Machine"] --> B["Build Node Network"]
        B --> C["Setup Channels"]
        C --> D["Execute Nodes Concurrently"]
        D --> E["Collect Results"]
    end
```

Sources: [x/vm/machine.go:18-46](), [x/vm/machine.go:96-104]()

### Creating and Using the Experimental Machine

```go
import "gorgonia.org/gorgonia/x/vm"

// Create the machine
machine := vm.NewMachine(g)
defer machine.Close()

// Run computations with context
ctx := context.Background()
if err := machine.Run(ctx); err != nil {
    log.Fatal(err)
}

// Get result
result := machine.GetResult(node.ID())
```

Sources: [x/vm/machine.go:18-46](), [x/vm/machine.go:96-104](), [x/vm/machine.go:182-189]()

The experimental machine uses a pub-sub pattern for communication between nodes:

```mermaid
flowchart TD
    subgraph "Pub-Sub Communication"
        direction LR
        A["Node (Publisher)"] -->|"Output Channel"| B["Communication Network"]
        B -->|"Input Channel"| C["Node (Subscriber)"]
    end
```

Sources: [x/vm/pubsub.go:10-40](), [x/vm/node.go:17-24]()

## VM Configuration Options

Gorgonia provides many configuration options for VMs through the `VMOpt` functional options pattern:

| Option | Description | Applies To |
|--------|-------------|------------|
| `WithLogger` | Attaches a logger to the VM | All VMs |
| `WithWatchlist` | Monitors specific nodes or registers | All VMs |
| `WithNaNWatch` | Checks for NaN values during execution | All VMs |
| `WithInfWatch` | Checks for Inf values during execution | All VMs |
| `ExecuteFwdOnly` | Only runs forward computation | LispMachine |
| `ExecuteBwdOnly` | Only runs backward computation | LispMachine |
| `LogFwd`, `LogBwd` | Logs specific passes | LispMachine |
| `TraceExec` | Stores immutable copies of values | TapeMachine |
| `BindDualValues` | Sets up nodes for gradient calculation | TapeMachine |
| `EvalMode` | Sets execution to evaluation mode | All VMs |

Sources: [vm.go:42-329]()

## Execution Flow Comparison

```mermaid
flowchart TD
    subgraph "Graph Execution"
        direction TB
        G["ExprGraph"]
        
        subgraph "Pre-compiled Execution (TapeMachine)"
            T1["Compile"] --> T2["Generate Instructions"]
            T2 --> T3["Sequential Execution"]
        end
        
        subgraph "Interpreted Execution (LispMachine)"
            L1["Sort Nodes"] --> L2["Execute Forward"]
            L2 --> L3["Execute Backward"]
        end
        
        subgraph "Concurrent Execution (x/vm.Machine)"
            C1["Create Node Network"] --> C2["Setup Channels"]
            C2 --> C3["Parallel Execution"]
        end
        
        G --> T1
        G --> L1
        G --> C1
    end
```

Sources: [vm_tape.go:212-249](), [vm_genera.go:260-295](), [x/vm/machine.go:96-104]()

## Best Practices for Running Computations

1. **Always close machines**: Use `defer machine.Close()` to ensure resources are properly released.

2. **Choose the right machine**:
   - Use TapeMachine for stable graphs and performance-critical applications
   - Use LispMachine for dynamic graphs and when experimenting
   - Use x/vm.Machine for highly parallel workloads (experimental)

3. **Reset machines for reuse**:
   ```go
   // Run computation
   machine.RunAll()
   // Process results
   ...
   // Reset and reuse machine
   machine.Reset()
   machine.RunAll()
   ```

4. **Error handling**: Always check errors returned by `RunAll()` or `Run()`.

5. **Memory management**: For larger models, consider using device-specific memory allocation options.

6. **Debugging**: Use `WithLogger` and `WithWatchlist` to debug execution issues.

Sources: [vm_tape.go:121-139](), [vm_genera.go:110-113](), [vm.go:57-75](), [vm.go:97-136]()

## Dual Values and Automatic Differentiation

When running computations that require gradients for backpropagation, Gorgonia uses a `dualValue` structure to hold both the value and its derivative.

```mermaid
classDiagram
    class dualValue {
        +Value value
        +Value d
        +SetDeriv(Value) error
        +SetValue(Value) error
    }
    
    class Value {
        <<interface>>
    }
    
    dualValue *-- Value
```

Sources: [dual.go:11-15](), [dual.go:16-23](), [dual.go:25-29]()

For TapeMachine, use `BindDualValues` to set up gradient computation:

```go
machine := gorgonia.NewTapeMachine(g, 
    gorgonia.BindDualValues(variables...))
```

Sources: [vm.go:272-286]()

For LispMachine, automatic differentiation is enabled by default unless disabled with `ExecuteFwdOnly`.

Sources: [vm.go:185-196]()

## Summary

Gorgonia provides multiple execution engines to run computational graphs, each with different characteristics:

1. **TapeMachine**: Efficient pre-compiled execution for stable graphs
2. **LispMachine**: Flexible execution for dynamic graphs with built-in automatic differentiation
3. **x/vm.Machine**: Experimental concurrent execution model

Choose the appropriate execution engine based on your requirements for performance, flexibility, and automatic differentiation.

---

# Page: Automatic Differentiation

# Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [broadcast.go](broadcast.go)
- [broadcast_test.go](broadcast_test.go)
- [compile.go](compile.go)
- [differentiation.go](differentiation.go)
- [dual_test.go](dual_test.go)
- [graph.go](graph.go)
- [graph_test.go](graph_test.go)
- [node.go](node.go)
- [op_reduction.go](op_reduction.go)
- [op_reduction_test.go](op_reduction_test.go)
- [operations_broadcast_test.go](operations_broadcast_test.go)
- [regalloc.go](regalloc.go)
- [shape_test.go](shape_test.go)
- [testsetup_test.go](testsetup_test.go)

</details>



Automatic Differentiation (AD) is a fundamental feature of Gorgonia that enables efficient computation of gradients for machine learning applications. This page explains how AD is implemented in Gorgonia, the key components involved, and how it works. For information about using these gradients in optimization algorithms, see [Optimization Solvers](#4.2).

## Overview of Automatic Differentiation

Automatic Differentiation is a technique for computing derivatives of functions defined in a computer program. Unlike numerical differentiation, which approximates derivatives using finite differences, and symbolic differentiation, which manipulates mathematical expressions, AD computes exact derivatives by tracking the chain of operations that lead to a result.

```mermaid
flowchart TD
    subgraph "Automatic Differentiation Process"
        A["1. Build Computational Graph"] -->
        B["2. Forward Pass Computation"] -->
        C["3. Backward Pass (Reverse-mode AD)"] -->
        D["4. Extract Gradients"]
    end
```

Sources: [differentiation.go](), [node.go:445-455]()

In Gorgonia, automatic differentiation is primarily implemented as **reverse-mode differentiation**, also known as backpropagation. This mode is efficient for functions that have many inputs and fewer outputs, which is the typical case in neural networks.

## Core Components

```mermaid
graph TD
    subgraph "Automatic Differentiation Components"
        Node["Node"] -->|has| Op["Operation"]
        Node -->|has| derivOf["derivOf: Nodes"]
        Node -->|has| deriv["deriv: *Node"]
        Op -->|may implement| SDOp["SDOp Interface"]
        Node -->|has| boundTo["boundTo: Value"]
        boundTo -->|may be| DV["dualValue (Value + Gradient)"]
    end
```

Sources: [node.go:22-60](), [differentiation.go:1-16]()

The key components for automatic differentiation in Gorgonia are:

1. **Node**: The basic unit in the computational graph that can store gradient information
2. **SDOp**: An interface that operations can implement to support symbolic differentiation
3. **dualValue**: A value type that holds both the forward value and its gradient
4. **Backpropagate**: The core function that handles the gradient computation

### Node Structure

The `Node` struct contains several fields related to automatic differentiation:

```
Node {
    // ...
    derivOf Nodes   // Nodes that this node is a derivative of
    deriv   *Node   // The derivative of this node
    boundTo Value   // The value bound to this node (may be a dualValue)
    // ...
}
```

Sources: [node.go:22-60]()

### Gradient Access Methods

Nodes provide methods to access gradients:

- `Grad()`: Returns the gradient of a node if available
- `diffWRT()`: Returns a list of booleans indicating which inputs the node's output differentiates with respect to

Sources: [node.go:445-455](), [node.go:856-861]()

## Backpropagation Algorithm

Backpropagation is the central algorithm for computing gradients in Gorgonia. It works by traversing the computational graph from outputs to inputs, applying the chain rule of calculus.

```mermaid
flowchart TD
    subgraph "Backpropagation Process"
        A["1. Forward Analysis"] -->
        B["2. Backward Analysis"] -->
        C["3. Node Traversal"] -->
        D["4. Symbolic Differentiation"] -->
        E["5. Gradient Accumulation"]
    end
```

Sources: [differentiation.go:123-332]()

The main function that implements backpropagation is `Backpropagate()`, which takes three parameters:
- `outputs`: The output nodes whose gradients are known
- `gradOutputs`: The gradient values for the output nodes 
- `wrt`: The nodes with respect to which gradients should be computed

### Algorithm Steps

1. **Forward Analysis**: Identify nodes that affect the outputs
2. **Backward Analysis**: Identify nodes affected by differentiating the outputs
3. **Node Traversal**: Process nodes in reverse topological order
4. **Symbolic Differentiation**: Compute gradients for each operation
5. **Gradient Accumulation**: Sum gradients for nodes that appear multiple times

Sources: [differentiation.go:18-47](), [differentiation.go:49-121](), [differentiation.go:123-332]()

## Symbolic Differentiation

Operations in Gorgonia can implement the `SDOp` interface, which provides methods for symbolic differentiation:

```go
type SDOp interface {
    SymDiff(inputs Nodes, output, gradOutput *Node) (retVal Nodes, err error)
    DiffWRT(inputs int) []bool
}
```

The `SymDiff` method computes the symbolic gradients of an operation with respect to its inputs. The `DiffWRT` method indicates which inputs the operation is differentiable with respect to.

Sources: [differentiation.go:226-291]()

## Example: Reduction Operations

Reduction operations like `Sum` and `Max` are important examples of operations that implement the `SDOp` interface:

```mermaid
graph TD
    subgraph "Reduction Operations"
        sumOp["sumOp"]
        maxOp["maxOp"]
        
        sumOp -->|implements| SDOp["SDOp Interface"]
        maxOp -->|implements| SDOp
        
        sumOp -->|has| SymDiff["SymDiff Method"]
        sumOp -->|has| DoDiff["DoDiff Method"]
        maxOp -->|has| SymDiff
    end
```

Sources: [op_reduction.go:196-352](), [op_reduction.go:101-185]()

### Sum Operation

The `sumOp` struct implements symbolic differentiation for the sum operation. When computing the gradient of a sum, the gradient from the output needs to be properly broadcast back to the shape of the input:

```go
func (op sumOp) SymDiff(inputs Nodes, output, gradNode *Node) (retVal Nodes, err error) {
    // Calculate broadcast shape
    newShape := calcBroadcastShape(gradNode, op.d, op.along)
    // Reshape gradient
    gradNode, err = Reshape(gradNode, newShape)
    // Repeat gradient along reduced dimensions
    retVal[0], err = repeatedApply(op.along, children)
    return
}
```

Sources: [op_reduction.go:226-255]()

## Broadcasting and Automatic Differentiation

Broadcasting is a key concept in tensor operations that allows operations between tensors of different shapes. This is particularly important for gradient computation, as gradients often need to be broadcast back to the original shape.

```mermaid
graph TD
    subgraph "Broadcasting in AD"
        A["Calculate Gradient Shape"] -->
        B["Reshape Gradient"] -->
        C["Repeat Values Along Dimensions"] -->
        D["Apply Chain Rule"]
    end
```

Sources: [broadcast.go:10-143](), [op_reduction.go:226-255]()

Gorgonia uses a `BroadcastPattern` type to specify which dimensions should be broadcast. This is used extensively in the gradient computation to ensure gradients are properly shaped.

## Practical Usage

To compute gradients in Gorgonia, you typically:

1. Build your computational graph
2. Define your output node (usually a cost/loss function)
3. Call `Grad()` with the output node and the input nodes you want gradients for
4. Execute the graph with a machine (TapeMachine or LispMachine)

Example usage pattern:
```go
// Build graph
g := NewGraph()
x := NewVector(g, Float64, WithShape(2), WithName("x"))
y := Must(Square(x))
cost := Must(Sum(y))

// Compute gradients
grads, err := Grad(cost, x)

// Run computation
vm := NewTapeMachine(g)
vm.RunAll()
```

Sources: [op_reduction_test.go:59-223]()

## Advanced Features

### Gradient for Broadcast Operations

When operations involve broadcasting, the gradients need to handle the reverse broadcast operation:

```mermaid
flowchart TD
    subgraph "Broadcast Gradient Computation"
        A["Original Shapes: A(2,3), B(2)"] -->
        B["Forward: B broadcast to (2,3)"] -->
        C["Backward: Gradient summed along broadcast axis"] -->
        D["Result: Gradient shape matches original inputs"]
    end
```

Sources: [operations_broadcast_test.go:159-291](), [broadcast_test.go:1-309]()

### Using KeepDims for Consistent Shapes

The `KeepDims` helper function can be used to ensure that dimensions are maintained during reduction operations, which is often helpful for gradient computation:

```go
m, _ := KeepDims(a, true, func(a *Node) (*Node, error) { return Mean(a, 0) })
```

Sources: [shape_test.go:1-61]()

## Conclusion

Automatic differentiation is a core feature of Gorgonia that enables efficient training of machine learning models. By representing computations as a graph and implementing reverse-mode differentiation, Gorgonia can efficiently compute gradients of complex functions with respect to their inputs.

The AD system in Gorgonia combines symbolic differentiation with computational graph traversal to implement backpropagation in a flexible and extensible way. Understanding how this system works will help you build and train more complex models efficiently.

---

# Page: Training Models

# Training Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [op_avg_pool_test.go](op_avg_pool_test.go)
- [op_by_indices.go](op_by_indices.go)
- [op_by_indices_test.go](op_by_indices_test.go)
- [op_sparsemax.go](op_sparsemax.go)
- [op_sparsemax_test.go](op_sparsemax_test.go)
- [op_types.go](op_types.go)
- [solvers.go](solvers.go)
- [solvers_test.go](solvers_test.go)
- [vm_tape_nocuda.go](vm_tape_nocuda.go)
- [weights.go](weights.go)

</details>



This page provides a practical guide to training machine learning models in Gorgonia. It covers the essential components involved in the training process, available optimization algorithms (solvers), and how to implement a complete training pipeline. For information about automatic differentiation which powers the gradient computation, see [Automatic Differentiation](#3.3).

## Training Fundamentals

In Gorgonia, training a machine learning model involves:

1. Building a computational graph representing your model
2. Defining a cost/loss function to measure performance
3. Computing gradients using automatic differentiation
4. Updating model parameters using optimization algorithms (solvers)
5. Repeating steps 3-4 until convergence

The training process is centered around the `Solver` interface which handles gradient updates, and the `ValueGrad` interface which provides access to both values and their gradients.

```mermaid
flowchart TD
    subgraph "Training Process"
        direction LR
        A["Build Expression Graph"] --> B["Define Cost Function"]
        B --> C["Calculate Gradients"]
        C --> D["Update Parameters w/ Solver"]
        D --> E["Evaluate Performance"]
        E --> F{Converged?}
        F -->|No| C
        F -->|Yes| G["Trained Model"]
    end
```

Sources: [solvers.go:11-26](), [solvers_test.go:317-353]()

## Key Interfaces

### ValueGrad Interface

The `ValueGrad` interface represents values that have both a value component and a gradient component. It's the core interface that enables gradient-based optimization.

```go
type ValueGrad interface {
    Valuer
    Grad() (Value, error)
}
```

Any node in the computational graph that needs to be optimized (typically weights and biases) must implement this interface.

### Solver Interface

The `Solver` interface is implemented by all optimization algorithms in Gorgonia:

```go
type Solver interface {
    Step([]ValueGrad) error
}
```

The `Step()` method takes a slice of `ValueGrad` items and updates their values based on their gradients according to the specific optimization algorithm.

Sources: [solvers.go:11-26]()

## Available Optimization Algorithms

Gorgonia provides several optimization algorithms (solvers) for training models. Each has different characteristics suitable for different types of problems.

```mermaid
classDiagram
    class Solver {
        <<interface>>
        +Step([]ValueGrad) error
    }
    
    class VanillaSolver {
        -eta float64
        -clip float64
        -l1reg, l2reg float64
        -batch float64
        +Step([]ValueGrad) error
    }
    
    class Momentum {
        -eta float64
        -momentum float64
        -clip float64
        -l1reg, l2reg float64
        -batch float64
        +Step([]ValueGrad) error
    }
    
    class RMSPropSolver {
        -decay float64
        -eps float64
        -l2reg float64
        -clip float64
        -eta float64
        +Step([]ValueGrad) error
    }
    
    class AdamSolver {
        -eta float64
        -eps float64
        -beta1, beta2 float64
        -l1reg, l2reg float64
        -batch float64
        +Step([]ValueGrad) error
    }
    
    class AdaGradSolver {
        -eta float64
        -eps float64
        -l1Reg, l2reg float64
        -clip float64
        +Step([]ValueGrad) error
    }
    
    class BarzilaiBorweinSolver {
        -eta float64
        -clip float64
        +Step([]ValueGrad) error
    }
    
    Solver <|.. VanillaSolver
    Solver <|.. Momentum
    Solver <|.. RMSPropSolver
    Solver <|.. AdamSolver
    Solver <|.. AdaGradSolver
    Solver <|.. BarzilaiBorweinSolver
```

Sources: [solvers.go:237-482](), [solvers.go:415-752](), [solvers.go:754-943](), [solvers.go:945-1172](), [solvers.go:1174-1373](), [solvers.go:1375-1518]()

### Vanilla SGD Solver

The simplest optimization algorithm that updates parameters by stepping in the direction opposite to the gradient.

```go
solver := NewVanillaSolver(WithLearnRate(0.01))
```

### Momentum SGD Solver

Accelerates gradient descent by adding a fraction of the previous update vector to the current update vector.

```go
solver := NewMomentum(WithLearnRate(0.01), WithMomentum(0.9))
```

### RMSProp Solver

Adapts the learning rate for each parameter by dividing by a running average of the square of recent gradients.

```go
solver := NewRMSPropSolver(WithLearnRate(0.001), WithRho(0.9))
```

### Adam Solver

Adaptive Moment Estimation combines ideas from momentum and RMSProp, maintaining both a first-order moment (mean) and second-order moment (uncentered variance) of the gradients.

```go
solver := NewAdamSolver(WithLearnRate(0.001), WithBeta1(0.9), WithBeta2(0.999))
```

### AdaGrad Solver

Adapts the learning rate individually for each parameter by scaling it inversely proportional to the square root of the sum of all the historical squared values of the gradient.

```go
solver := NewAdaGradSolver(WithLearnRate(0.01))
```

### Barzilai-Borwein Solver

Computes the step size dynamically based on secant-like approximation to the Hessian.

```go
solver := NewBarzilaiBorweinSolver(WithLearnRate(0.0001))
```

Sources: [solvers.go:237-482](), [solvers.go:415-752](), [solvers.go:754-943](), [solvers.go:945-1172](), [solvers.go:1174-1373](), [solvers.go:1375-1518](), [solvers_test.go:241-353]()

## Solver Configuration Options

Gorgonia uses a functional options pattern for configuring solvers. Common configuration options include:

| Option Function | Description | Applicable Solvers |
|-----------------|-------------|-------------------|
| `WithLearnRate(eta)` | Sets the learning rate | All |
| `WithClip(clip)` | Sets gradient clipping value | All |
| `WithBatchSize(batch)` | Sets the batch size | VanillaSolver, Momentum, Adam |
| `WithL1Reg(l1reg)` | Adds L1 regularization | VanillaSolver, Momentum, Adam |
| `WithL2Reg(l2reg)` | Adds L2 regularization | All |
| `WithEps(eps)` | Sets numerical stability factor | RMSProp, Adam |
| `WithBeta1(beta1)` | Sets beta1 parameter | Adam |
| `WithBeta2(beta2)` | Sets beta2 parameter | Adam |
| `WithRho(rho)` | Sets decay parameter | RMSProp |
| `WithMomentum(momentum)` | Sets momentum factor | Momentum |

Example of configuring an Adam solver with multiple options:

```go
solver := NewAdamSolver(
    WithLearnRate(0.001),
    WithBeta1(0.9),
    WithBeta2(0.999),
    WithEps(1e-8),
    WithL2Reg(0.0001),
    WithBatchSize(32)
)
```

Sources: [solvers.go:60-236]()

## Weight Initialization

Proper weight initialization is crucial for effective training. Gorgonia provides several weight initialization strategies through the `InitWFn` type:

```mermaid
flowchart TD
    subgraph "Weight Initialization Methods"
        Zeroes["Zeroes()"]
        Ones["Ones()"]
        RangedFrom["RangedFrom(start)"]
        ValuesOf["ValuesOf(val)"]
        Gaussian["Gaussian(mean, stdev)"]
        Uniform["Uniform(low, high)"]
        GlorotN["GlorotN(gain)"]
        GlorotU["GlorotU(gain)"]
        HeN["HeN(gain)"]
        HeU["HeU(gain)"]
    end
```

Example of using weight initialization:

```go
// Initialize weights using Glorot/Xavier initialization with normal distribution
weights := NewMatrix(g, Float64, WithShape(inputSize, outputSize), WithInit(GlorotN(1.0)))
```

Sources: [weights.go:14-42](), [weights.go:170-251](), [weights.go:346-387](), [weights.go:398-444](), [weights.go:446-517]()

## Training Process Example

Below is a diagram illustrating the complete training process in Gorgonia:

```mermaid
flowchart TB
    subgraph "Training Loop"
        direction TB
        
        subgraph "Setup Phase"
            InitGraph["Initialize Graph"]
            DefineModel["Define Model"]
            DefineCost["Define Cost Function"]
            InitWeights["Initialize Weights"]
            CreateSolver["Create Solver"]
            CreateVM["Create TapeMachine"]
        end
        
        subgraph "Training Phase"
            direction TB
            PrepareData["Prepare Batch Data"]
            RunForward["Run Forward Pass"]
            ComputeGrad["Compute Gradients"]
            UpdateParams["Update Parameters"]
            Evaluate["Evaluate Performance"]
            CheckConvergence["Check Convergence"]
        end
        
        InitGraph --> DefineModel
        DefineModel --> DefineCost
        DefineCost --> InitWeights
        InitWeights --> CreateSolver
        CreateSolver --> CreateVM
        
        CreateVM --> PrepareData
        PrepareData --> RunForward
        RunForward --> ComputeGrad
        ComputeGrad --> UpdateParams
        UpdateParams --> Evaluate
        Evaluate --> CheckConvergence
        CheckConvergence -->|Not Converged| PrepareData
        CheckConvergence -->|Converged| TrainedModel["Trained Model"]
    end
```

Here's a simplified code example showing a complete training loop:

```go
// 1. Define graph and model
g := NewGraph()

// 2. Define inputs, weights and model structure
x := NewMatrix(g, tensor.Float64, WithShape(batchSize, inputSize), WithName("x"))
y := NewMatrix(g, tensor.Float64, WithShape(batchSize, outputSize), WithName("y"))

// Initialize weights with Glorot initialization
w := NewMatrix(g, tensor.Float64, WithShape(inputSize, outputSize), WithInit(GlorotU(1.0)), WithName("w"))
b := NewVector(g, tensor.Float64, WithShape(outputSize), WithInit(Zeroes()), WithName("b"))

// 3. Define model operations
pred := Must(Add(Must(Mul(x, w)), b))

// 4. Define cost function
cost := Must(Mean(Must(Square(Must(Sub(pred, y))))))

// 5. Get gradients
grads, err := Grad(cost, w, b)
if err != nil {
    log.Fatal(err)
}

// 6. Create solver
solver := NewAdamSolver(WithLearnRate(0.01))

// 7. Create VM
vm := NewTapeMachine(g, BindDualValues(w, b))

// 8. Training loop
for i := 0; i < epochs; i++ {
    // For each batch of data
    for j := 0; j < numBatches; j++ {
        // Load batch data
        xVal, yVal := getBatchData(j)
        
        // Feed input values
        if err := Let(x, xVal); err != nil {
            log.Fatal(err)
        }
        if err := Let(y, yVal); err != nil {
            log.Fatal(err)
        }
        
        // Run forward and backward (compute gradients)
        if err := vm.RunAll(); err != nil {
            log.Fatal(err)
        }
        
        // Update weights and biases
        if err := solver.Step([]ValueGrad{w, b}); err != nil {
            log.Fatal(err)
        }
        
        // Reset the VM for next iteration
        vm.Reset()
    }
    
    // Evaluate model at the end of each epoch
    // ...
}

// Clean up
vm.Close()
```

Sources: [solvers_test.go:317-353](), [solvers_test.go:486-546](), [op_sparsemax_test.go:35-80]()

## Common Regularization Techniques

Regularization helps prevent overfitting by adding constraints to the model. Gorgonia supports:

1. **L1 Regularization** (Lasso): Adds a penalty proportional to the absolute value of weights
   ```go
   solver := NewAdamSolver(WithL1Reg(0.001))
   ```

2. **L2 Regularization** (Ridge): Adds a penalty proportional to the square of weights
   ```go
   solver := NewAdamSolver(WithL2Reg(0.001))
   ```

3. **Gradient Clipping**: Prevents exploding gradients by limiting their magnitude
   ```go
   solver := NewAdamSolver(WithClip(5.0))
   ```

Sources: [solvers.go:60-165]()

## Best Practices for Model Training

1. **Weight Initialization**: Choose appropriate initialization for your activation functions
   - For ReLU activations: use `HeN()` or `HeU()` with gain of `math.Sqrt(2.0)`
   - For sigmoid/tanh: use `GlorotN()` or `GlorotU()` with gain of 1.0

2. **Learning Rate Selection**:
   - Start with a small learning rate (0.001-0.01) and adjust based on convergence
   - Consider learning rate schedules (manual adjustment during training)

3. **Solver Selection**:
   - For simple problems: VanillaSolver or Momentum
   - For most problems: Adam or RMSProp
   - For performance optimization: experiment with BarzilaiBorweinSolver

4. **Regularization**:
   - Add L1 or L2 regularization to prevent overfitting
   - Use gradient clipping for recurrent neural networks or deep networks

5. **Batch Size**:
   - Larger batches provide more stable gradients but can slow convergence
   - Smaller batches introduce more noise but can help escape local minima
   - Typical values range from 16 to 128

Sources: [weights.go:343-517](), [solvers.go:60-236](), [solvers_test.go:146-353]()

## Handling Numerical Stability

Optimization algorithms in Gorgonia include measures to ensure numerical stability:

1. **Epsilon Values**: Small constants added to denominators to prevent division by zero
   ```go
   solver := NewAdamSolver(WithEps(1e-8))
   ```

2. **Gradient Clipping**: Limits the magnitude of gradients to prevent exploding gradients
   ```go
   solver := NewRMSPropSolver(WithClip(5.0))
   ```

Sources: [solvers.go:125-138](), [solvers.go:140-165]()

## Conclusion

Training models in Gorgonia involves combining computational graphs, automatic differentiation, and optimization algorithms (solvers). The library provides a comprehensive set of tools for building and training various machine learning models, from simple linear regression to complex neural networks.

By understanding the available solvers, weight initialization strategies, and training process, you can effectively implement and train models for your specific tasks.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cudagen/main.go](cmd/cudagen/main.go)
- [cuda.go](cuda.go)
- [device_cuda.go](device_cuda.go)
- [examples/charRNN/corpus.go](examples/charRNN/corpus.go)
- [examples/charRNN/main.go](examples/charRNN/main.go)
- [examples/charRNN/model.go](examples/charRNN/model.go)
- [examples/charRNN/util.go](examples/charRNN/util.go)
- [examples/charRNN/vocab.go](examples/charRNN/vocab.go)
- [op_avg_pool_test.go](op_avg_pool_test.go)
- [op_by_indices.go](op_by_indices.go)
- [op_by_indices_test.go](op_by_indices_test.go)
- [op_math_cuda.go](op_math_cuda.go)
- [op_sparsemax.go](op_sparsemax.go)
- [op_sparsemax_test.go](op_sparsemax_test.go)
- [op_types.go](op_types.go)
- [operatorPointwise_binary_const.go](operatorPointwise_binary_const.go)
- [perf.go](perf.go)
- [solvers.go](solvers.go)
- [solvers_test.go](solvers_test.go)
- [values_utils.go](values_utils.go)
- [vm_genera_cuda.go](vm_genera_cuda.go)
- [vm_tape_cuda.go](vm_tape_cuda.go)
- [vm_tape_nocuda.go](vm_tape_nocuda.go)
- [weights.go](weights.go)

</details>



This page documents the specialized features in Gorgonia designed for performance optimization and advanced use cases. It covers GPU acceleration with CUDA, various optimization solvers, memory management techniques, weight initialization strategies, and specialized operations like Sparsemax.

For basic usage of Gorgonia, refer to [Working with Gorgonia](#3). For detailed information about core components, see [Core Components](#2).

## GPU Acceleration with CUDA

Gorgonia provides support for NVIDIA GPU acceleration through CUDA, allowing computation-intensive operations to be offloaded to the GPU for significant performance improvements.

### Enabling CUDA Support

To use CUDA functionality, you must:

1. Build your application with the `cuda` build tag
2. Have CUDA drivers and libraries installed
3. Use the `cudagen` tool to generate CUDA modules for your application

```bash
go build -tags cuda
```

The `cudagen` tool automatically generates CUDA kernel code for your application:

```bash
go run cmd/cudagen/main.go
```

Sources: [cuda.go:1-20](), [cmd/cudagen/main.go:18-137]()

### CUDA Execution Architecture

Gorgonia's CUDA implementation uses a batched context model to optimize GPU operations and manage memory efficiently.

```mermaid
graph TD
    subgraph "CUDA Architecture"
        A["CUDAMachine Interface"] -->|implements| B["ExternMetadata"]
        B -->|manages| C["CUDA Engines"]
        B -->|manages| D["BatchedContext"]
        B -->|manages| E["CUDNN Context"]
        C --> F["Memory Allocator"]
        C --> G["Work Queue"]
        
        H["Device Type"] -->|references| I["cu.Device"]
        
        J["VM"] -->|uses| A
        K["tapeMachine"] -->|implements| A
        L["lispMachine"] -->|implements| A
    end
```

The `CUDAMachine` interface provides methods for:
- Managing CUDA contexts and engines
- Memory allocation and transfer between host and device
- Execution of CUDA kernels
- Synchronization between CPU and GPU operations

Sources: [cuda.go:30-359](), [device_cuda.go:10-55](), [vm_tape_cuda.go:11-243](), [vm_genera_cuda.go:12-196]()

### Memory Transfer and Management

Data movement between CPU and GPU is managed automatically:

```mermaid
flowchart LR
    subgraph "Memory Transfer"
        A["CPU Value"] -->|"Transfer(toDev, fromDev, v)"| B["GPU Value"]
        B -->|"Transfer(toDev, fromDev, v)"| A
        C["ExternMetadata"] -->|"Get(dev, size)"| D["Device Memory"]
        C -->|"Put(dev, mem, size)"| E["Memory Pool"]
    end
```

Device memory is managed through a pool to reduce allocation overhead:

```go
// To get memory on a device
mem, err := extern.Get(dev, size)

// To transfer a value to a device
gpuValue, err := extern.Transfer(dev, CPU, cpuValue, false)

// To put memory back into the pool
extern.Put(dev, mem, size)
```

Sources: [cuda.go:119-207](), [vm_tape_cuda.go:220-243]()

### Using CUDA For Specific Operations

Operations in Gorgonia can implement the `CUDADoer` interface to support GPU execution:

```go
// To enable CUDA acceleration for specific operations
vm := NewTapeMachine(g, UseCudaFor("mul", "add"))
```

For element-wise operations, the CUDA implementation looks like:

```mermaid
flowchart TD
    A["CUDADoer Interface"] -->|implements| B["elemUnaryOp"]
    A -->|implements| C["elemBinOp"]
    A -->|implements| D["linAlgBinOp"]
    
    B -->|calls| E["CUDA Kernels"]
    C -->|calls| E
    D -->|calls| E
    
    F["Value on CPU"] -->|transfer| G["Value on GPU"]
    G -->|execute| H["CUDA Operation"]
    H -->|result| I["Result on GPU"]
    I -->|transfer if needed| J["Result on CPU"]
```

Sources: [op_math_cuda.go:21-307](), [cuda.go:310-359]()

## Optimization Solvers

Gorgonia provides several gradient-based optimization algorithms implemented as "Solvers" for training machine learning models.

### Solver Interface

All optimization algorithms implement the `Solver` interface:

```mermaid
classDiagram
    class Solver {
        <<interface>>
        +Step([]ValueGrad) error
    }
    
    class ValueGrad {
        <<interface>>
        +Value() Value
        +Grad() (Value, error)
    }
    
    Solver <|.. RMSPropSolver
    Solver <|.. AdamSolver
    Solver <|.. VanillaSolver
    Solver <|.. Momentum
    Solver <|.. AdaGradSolver
    Solver <|.. BarzilaiBorweinSolver
    Solver <|.. AdamW
    
    ValueGrad <-- Solver: operates on
```

Sources: [solvers.go:11-15](), [solvers.go:17-21]()

### Available Solvers

Gorgonia includes several optimization algorithms:

| Solver | Description | Best Use Cases |
|--------|-------------|---------------|
| VanillaSolver | Basic stochastic gradient descent | Simple problems, baseline |
| Momentum | SGD with momentum term | Helps navigate ravines, faster convergence |
| RMSPropSolver | Adapts learning rates using moving average of squared gradients | Non-stationary problems, online learning |
| AdamSolver | Adaptive Moment Estimation (combines momentum and RMSProp) | Default choice for many deep learning tasks |
| AdaGradSolver | Adapts learning rates based on historical gradients | Sparse data/gradients |
| BarzilaiBorweinSolver | Uses second-order information to set step size | Faster convergence for some problems |
| AdamW | Adam with decoupled weight decay | Better generalization than Adam |

Sources: [solvers.go:237-1373](), [solvers_test.go:145-482]()

### Configuring Solvers

Solvers can be configured using functional options:

```go
// Create a solver with custom options
solver := NewAdamSolver(
    WithLearnRate(0.001),
    WithBeta1(0.9),
    WithBeta2(0.999),
    WithEps(1e-8),
    WithBatchSize(64),
    WithL2Reg(0.0001),
    WithClip(5.0)
)
```

Common configuration options include:

| Option | Description |
|--------|-------------|
| WithLearnRate | Sets the learning rate (step size) |
| WithL1Reg | Adds L1 regularization |
| WithL2Reg | Adds L2 regularization |
| WithClip | Clips gradients to prevent explosions |
| WithBatchSize | Sets the batch size for batch training |
| WithEps | Sets smoothing factor to prevent division by zero |
| WithBeta1/Beta2 | Sets momentum parameters for Adam |
| WithRho | Sets decay rate for RMSProp |
| WithMomentum | Sets momentum parameter for Momentum solver |

Sources: [solvers.go:60-235](), [examples/charRNN/main.go:91-91]()

### Using Solvers

To train a model using a solver:

```go
// Create a solver
solver := NewRMSPropSolver(WithLearnRate(0.01))

// In training loop
for epoch := 0; epoch < numEpochs; epoch++ {
    // Forward pass to compute cost
    if err := vm.RunAll(); err != nil {
        // handle error
    }
    
    // Update parameters using gradients
    if err := solver.Step(model); err != nil {
        // handle error
    }
    
    // Reset for next iteration
    vm.Reset()
}
```

Sources: [solvers_test.go:297-314](), [examples/charRNN/main.go:91-103]()

## Weight Initialization Strategies

Proper weight initialization is critical for successful training of neural networks. Gorgonia provides several initialization strategies.

### Initialization Functions

Initialization functions are created using the `InitWFn` type:

```mermaid
flowchart LR
    A["InitWFn"] -->|creates| B["Zeroes()"]
    A -->|creates| C["Ones()"]
    A -->|creates| D["RangedFrom()"]
    A -->|creates| E["Gaussian()"]
    A -->|creates| F["Uniform()"]
    A -->|creates| G["GlorotN()"]
    A -->|creates| H["GlorotU()"]
    A -->|creates| I["HeN()"]
    A -->|creates| J["HeU()"]
```

Sources: [weights.go:21-264]()

### Common Initialization Methods

Gorgonia supports several widely-used initialization strategies:

| Method | Description | Typical Use Case |
|--------|-------------|------------------|
| Zeroes | Initialize with zeros | Bias terms |
| Ones | Initialize with ones | Special cases |
| Gaussian | Normal distribution | General initialization |
| Uniform | Uniform distribution | General initialization |
| GlorotN | Normal distribution scaled by fan-in and fan-out | Sigmoid/tanh activations |
| GlorotU | Uniform distribution scaled by fan-in and fan-out | Sigmoid/tanh activations |
| HeN | Normal distribution scaled for ReLU | ReLU activations |
| HeU | Uniform distribution scaled for ReLU | ReLU activations |

Example usage:

```go
// Create a weight matrix initialized with Glorot/Xavier normal distribution
w := NewMatrix(g, Float64, WithShape(inputSize, outputSize), 
               WithInit(GlorotN(1.0)))

// Create a bias vector initialized with zeros
b := NewVector(g, Float64, WithShape(outputSize), 
               WithInit(Zeroes()))
```

Sources: [weights.go:170-517](), [examples/charRNN/model.go:147-175]()

## Sparsemax Operation

Gorgonia implements the Sparsemax operation, an alternative to Softmax that can produce sparse probability distributions.

### Overview of Sparsemax

Sparsemax is a function that maps a vector to a sparse probability distribution, unlike Softmax which always produces dense distributions. This is useful in attention mechanisms and multi-label classification.

```mermaid
flowchart LR
    subgraph "Comparison"
        A["Input Vector"] -->|"Softmax"| B["Dense Probability Distribution"]
        A -->|"Sparsemax"| C["Sparse Probability Distribution"]
    end
```

Sources: [op_sparsemax.go:31-36](), [op_sparsemax_test.go:10-80]()

### Implementation Details

The Sparsemax operation is implemented as:

```go
// Use sparsemax in a graph
output := Must(Sparsemax(x, axis))
```

Key components:

1. `sparsemaxOp` - implements the forward pass
2. `sparsemaxDiffOp` - implements the gradient computation for backpropagation
3. Both implement the required interfaces for the Gorgonia operation system

The algorithm projects the input vector onto the probability simplex, resulting in exact zeros for some entries.

Sources: [op_sparsemax.go:14-524](), [op_sparsemax_test.go:35-79]()

## Memory Management and Performance Optimizations

Gorgonia includes several techniques to optimize memory usage and performance.

### Object Pooling

Object pooling reduces garbage collection pressure by reusing common objects:

```mermaid
graph TD
    subgraph "Object Pools"
        A["Node Pool"] -->|"borrowNode()"| B["Get Node"]
        B -->|"returnNode()"| A
        
        C["Dual Value Pool"] -->|"borrowDV()"| D["Get DualValue"]
        D -->|"returnDV()"| C
        
        E["Tensor Pool"] -->|"tensor.ReturnTensor()"| F["Return Tensor"]
        
        G["Type Pool"] -->|"borrowTensorType()"| H["Get TensorType"]
        H -->|"returnTensorType()"| G
    end
```

Sources: [perf.go:10-150]()

### Value Management

Efficient handling of values is critical for performance:

```go
// Clone a value
newVal, err := CloneValue(val)

// Zero a value (reuse memory)
ZeroValue(val)

// Copy from source to destination
Copy(dest, src)
```

Sources: [values_utils.go:12-254]()

### Execution Optimization

The execution engines (VM implementations) include several optimizations:

1. Memory pre-allocation based on graph analysis
2. Batched execution of operations
3. Device-specific optimizations for CUDA

```mermaid
flowchart TB
    subgraph "Execution Optimization"
        A["Graph Analysis"] -->|"Calculate Memory Requirements"| B["Memory Pre-allocation"]
        B --> C["Execution Planning"]
        C -->|"CPU Path"| D["Sequential Execution"]
        C -->|"CUDA Path"| E["Batched Execution"]
        E -->|"Launch Kernels"| F["GPU Execution"]
        F --> G["Synchronization"]
    end
```

Sources: [vm_genera_cuda.go:59-105](), [vm_tape_cuda.go:17-41]()

## Advanced Tensor Operations

### Index-Based Operations

The `ByIndices` operation selects values from a tensor using a set of indices along a specified axis:

```go
// Select values from tensor x using indices along axis 0
selected, err := ByIndices(x, indices, 0)
```

This is useful for implementing embedding lookups and gathering operations common in NLP and recommendation systems.

Sources: [op_by_indices.go:26-32](), [op_by_indices_test.go:127-172]()

### Type Conversion Operations

Convert between different numeric types:

```go
// Convert from float32 to float64
converted, err := ConvType(x, tensor.Float32, tensor.Float64)
```

Sources: [op_types.go:12-21]()

### Pooling Operations

Pooling operations for convolutional neural networks:

```go
// Apply average pooling
pooled, err := AveragePool2D(input, kernelSize, pad, stride)
```

Sources: [op_avg_pool_test.go:60-61]()

## Practical Examples

### Implementing a Character-Level RNN

The CharRNN example demonstrates many advanced features:

```mermaid
flowchart TD
    subgraph "CharRNN Architecture"
        A["LSTM Model"] -->|contains| B["LSTM Layers"]
        B -->|contains| C["Gates: Input, Forget, Output, Cell"]
        A -->|contains| D["Embedding Layer"]
        A -->|contains| E["Decoder Layer"]
        
        F["Input Character"] -->|"Embedding Lookup"| G["Embedded Vector"]
        G -->|"Through LSTM"| H["Hidden State"]
        H -->|"Through Decoder"| I["Logits"]
        I -->|"Softmax"| J["Probability Distribution"]
        J -->|"Sample"| K["Predicted Character"]
    end
```

Key advanced features used:
1. RMSProp optimizer
2. LSTM implementation with gates
3. Embedding layer for character representation
4. Gradient clipping to prevent explosions

Sources: [examples/charRNN/model.go:17-359](), [examples/charRNN/main.go:91-135]()

---

# Page: GPU Acceleration with CUDA

# GPU Acceleration with CUDA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cudagen/main.go](cmd/cudagen/main.go)
- [cuda.go](cuda.go)
- [device_cuda.go](device_cuda.go)
- [op_math_cuda.go](op_math_cuda.go)
- [values_utils.go](values_utils.go)
- [vm_genera_cuda.go](vm_genera_cuda.go)
- [vm_tape_cuda.go](vm_tape_cuda.go)

</details>



This document describes how to leverage GPU acceleration via CUDA in Gorgonia to significantly improve the performance of computationally intensive operations. CUDA support in Gorgonia allows execution of tensor operations and neural network computations on NVIDIA GPUs.

For information about other optimization techniques not specific to GPU acceleration, see [Memory Management and Performance](#4.3).

## Overview of CUDA Support

Gorgonia provides CUDA acceleration capabilities through integration with NVIDIA's CUDA platform. This allows computational graphs to execute operations on GPU hardware, which can provide substantial speedups for mathematical operations commonly used in machine learning.

CUDA support in Gorgonia is conditionally compiled, meaning it's only available when building with the `cuda` build tag.

```go
go build -tags cuda
```

Sources: [cuda.go:1-2]()

## Core Architecture

The GPU acceleration system in Gorgonia consists of several interconnected components that handle device management, memory allocation, and execution of operations on CUDA-capable devices.

### CUDA Architecture Diagram

```mermaid
classDiagram
    class Device {
        +String() string
        +Alloc(extern External, size int64) tensor.Memory
        +Free(extern External, mem tensor.Memory, size int64) error
    }
    
    class CUDAMachine {
        <<interface>>
        +Engines() []cuda.Engine
        +Contexts() []*cu.BatchedContext
        +CUDNNContexts() []*cudnn.Context
        +ElemGridSize(n, dev int) (gridDimX, gridDimY, gridDimZ, blockDimX, blockDimY, blockDimZ int)
    }
    
    class ExternMetadata {
        -engines []cuda.Engine
        -workAvailable chan bool
        -syncChan chan struct{}
        -initialized bool
        +WorkAvailable() <-chan bool
        +Sync() chan struct{}
        +DoWork() error
        +Get(dev Device, size int64) tensor.Memory
        +Put(dev Device, mem tensor.Memory, size int64)
        +Transfer(toDev, fromDev Device, v Value, synchronous bool) Value
        +init(sizes []int64) error
    }
    
    class tapeMachine {
        implements CUDAMachine
    }
    
    class lispMachine {
        implements CUDAMachine
    }
    
    class CUDADoer {
        <<interface>>
        +CUDADo(extern External, dev Device, prealloc Value, inputs ...Value) (Value, error)
    }
    
    External <|-- CUDAMachine
    CUDAMachine <|.. tapeMachine
    CUDAMachine <|.. lispMachine
    Operation <|-- CUDADoer
```

Sources: [cuda.go:47-54](), [cuda.go:56-70](), [device_cuda.go:10-17]()

### Key Components

1. **Device**: Represents either a CPU or GPU device where computations can be executed.
   - CPU is represented by the constant `CPU`
   - GPUs are represented by device indices (0, 1, 2, etc.)

2. **CUDAMachine**: Interface that represents virtual machines capable of executing operations on CUDA devices.
   - Implemented by `tapeMachine` and `lispMachine`
   - Provides access to CUDA engines and contexts
   - Responsible for determining grid and block sizes for CUDA kernels

3. **ExternMetadata**: Core structure that manages CUDA-related resources.
   - Maintains a list of CUDA engines
   - Handles memory allocation and deallocation
   - Manages data transfer between devices
   - Coordinates work scheduling between CPU and GPU

4. **CUDADoer**: Interface for operations that can be executed on a CUDA device.
   - Implemented by various operations like `elemBinOp`, `elemUnaryOp`, and `linAlgBinOp`
   - Provides the `CUDADo` method for executing the operation on a CUDA device

Sources: [cuda.go:47-54](), [cuda.go:56-70](), [device_cuda.go:10-17](), [op_math_cuda.go:87-88](), [op_math_cuda.go:21-22]()

## Memory Management

Gorgonia provides a sophisticated memory management system for CUDA devices, handling allocations, transfers, and cleanup of GPU memory.

### Memory Operations Diagram

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Node as "Node"
    participant Machine as "CUDAMachine (VM)"
    participant ExternMeta as "ExternMetadata"
    participant Engine as "CUDA Engine"
    participant Context as "BatchedContext"
    
    User->>Node: Request Value on Device
    Node->>Machine: ValueOnDevice(toDev, extern)
    Machine->>ExternMeta: Transfer(toDev, fromDev, value, sync)
    
    alt CPU to GPU Transfer
        ExternMeta->>Engine: Get(toDev, memsize)
        Engine-->>ExternMeta: tensor.Memory
        ExternMeta->>Context: MemcpyHtoD(devPtr, valuePtr, memsize)
    else GPU to CPU Transfer
        ExternMeta->>Context: MemcpyDtoH(valuePtr, devPtr, memsize)
        ExternMeta->>ExternMeta: Signal()
    else GPU to GPU Transfer
        Note over ExternMeta: Not fully implemented
    end
    
    ExternMeta-->>Node: Return new Value
    Node-->>User: Return Value on requested Device
```

Sources: [cuda.go:117-206](), [cuda.go:310-359]()

### Memory Allocation and Deallocation

The `ExternMetadata` structure provides methods for memory management:

1. **Get**: Allocates memory on a specified device or retrieves previously allocated memory
   ```go
   func (m *ExternMetadata) Get(dev Device, size int64) (tensor.Memory, error)
   ```

2. **GetFromValue**: Allocates memory on GPU and copies data from a CPU-based value
   ```go
   func (m *ExternMetadata) GetFromValue(dev Device, v Value) (tensor.Memory, error)
   ```

3. **Put**: Returns memory to the pool for potential reuse
   ```go
   func (m *ExternMetadata) Put(dev Device, mem tensor.Memory, size int64)
   ```

4. **PutValue**: Puts memory associated with a value back into the pool
   ```go
   func (m *ExternMetadata) PutValue(dev Device, v Value)
   ```

Sources: [cuda.go:117-163]()

### Data Transfer

The `Transfer` method handles data movement between devices:

```go
func (m *ExternMetadata) Transfer(toDev, fromDev Device, v Value, synchronous bool) (retVal Value, err error)
```

This method supports three transfer scenarios:
- CPU to GPU: Allocates memory on GPU and copies data from CPU
- GPU to CPU: Copies data from GPU to CPU
- GPU to GPU: Transfers data between different GPUs (not fully implemented)

Sources: [cuda.go:165-207]()

## Execution of CUDA Operations

When operations are executed on a CUDA device, they follow a specific flow through the virtual machine implementation.

### CUDA Execution Flow

```mermaid
flowchart TD
    A["Operation in Graph"] --> B["Execution through VM"]
    B --> C{"Is Operation CUDADoer?"}
    
    C -->|"Yes"| D["Call CUDADo method"]
    C -->|"No"| E["Execute on CPU"]
    
    D --> F["Get CUDA function"]
    F --> G["Set up kernel parameters"]
    G --> H["Launch CUDA kernel"]
    H --> I["Synchronize execution"]
    I --> J["Return result"]
    
    subgraph "VM Implementation"
        B
        C
        D
        E
    end
    
    subgraph "CUDA Execution"
        F
        G
        H
        I
        J
    end
```

Sources: [vm_tape_cuda.go:66-218](), [op_math_cuda.go:23-85](), [op_math_cuda.go:89-137]()

### CUDADoer Interface

Operations that can be executed on a CUDA device implement the `CUDADoer` interface:

```go
type CUDADoer interface {
    CUDADo(extern External, dev Device, prealloc Value, inputs ...Value) (Value, error)
}
```

The `CUDADo` method is responsible for:
1. Preparing the input data for CUDA execution
2. Finding the appropriate CUDA function
3. Setting up the kernel parameters
4. Launching the kernel
5. Returning the result

Key operations that implement `CUDADoer` include:
- `elemUnaryOp`: For element-wise unary operations (e.g., Neg, Log, Exp)
- `elemBinOp`: For element-wise binary operations (e.g., Add, Mul, Sub)
- `linAlgBinOp`: For linear algebra operations (e.g., MatMul, Outer)

Sources: [op_math_cuda.go:23-85](), [op_math_cuda.go:89-137](), [op_math_cuda.go:182-240]()

## Device Management

Gorgonia abstracts GPU devices through the `Device` type, which is a wrapper around CUDA's device representation.

### Device Operations

The `Device` type provides methods for:

1. **Allocation**: Allocates memory on the device
   ```go
   func (d Device) Alloc(extern External, size int64) (tensor.Memory, error)
   ```

2. **Freeing**: Frees memory allocated on the device
   ```go
   func (d Device) Free(extern External, mem tensor.Memory, size int64) (err error)
   ```

Sources: [device_cuda.go:10-55]()

### Value Access on Specific Devices

Nodes in the computational graph provide methods to access their values on specific devices:

1. **ValueOnDevice**: Gets the node's value on the specified device
   ```go
   func (n *Node) ValueOnDevice(toDev Device, extern External) (retVal Value, allocOnExtern bool, err error)
   ```

2. **GradOnDevice**: Gets the node's gradient value on the specified device
   ```go
   func (n *Node) GradOnDevice(toDev Device, extern External) (retVal Value, allocOnExtern bool, err error)
   ```

Sources: [cuda.go:310-359]()

## Code Generation with cudagen

Gorgonia includes a tool called `cudagen` that generates Go code for CUDA functions, making them available to the Gorgonia runtime.

### cudagen Workflow

```mermaid
flowchart LR
    A["CUDA Source Files (.cu)"] --> B["cudagen tool"]
    B --> C["Detect GPUs and compute capability"]
    C --> D["Compile CUDA to PTX"]
    D --> E["Extract function names"]
    E --> F["Generate cudamodules.go"]
    F --> G["Add to Gorgonia standard library"]
    
    subgraph "Go Build Process"
        H["go build -tags cuda"]
        G --> H
        H --> I["Gorgonia with CUDA Support"]
    end
```

Sources: [cmd/cudagen/main.go:1-209](), [cuda.go:295-302]()

### Using cudagen

The `cudagen` tool:
1. Detects CUDA-capable devices and their compute capabilities
2. Compiles CUDA source files (.cu) to PTX format
3. Extracts function names from the PTX
4. Generates a Go file (cudamodules.go) with the PTX embedded as strings
5. Provides a function to register these CUDA functions with Gorgonia

To use cudagen:
```bash
go generate
```

This runs the command defined in the `//go:generate` directive:
```go
//go:generate cudagen -same-module
```

Sources: [cuda.go:36](), [cmd/cudagen/main.go:93-208]()

### Adding Custom CUDA Operations

You can add custom CUDA operations to Gorgonia using the `AddToStdLib` function:

```go
func AddToStdLib(name, data string, funcs []string)
```

This function adds a CUDA module to the standard library, making it available to all CUDA-capable virtual machines.

Sources: [cuda.go:295-302]()

## Using GPU Acceleration in Your Code

To use GPU acceleration in your Gorgonia code, you need to follow specific patterns.

### Example: Creating a Simple CUDA-Enabled Graph

```go
// Build with -tags cuda
package main

import (
    "gorgonia.org/gorgonia"
    "gorgonia.org/tensor"
)

func main() {
    g := gorgonia.NewGraph()
    
    // Create tensors
    x := gorgonia.NewTensor(g, tensor.Float32, 2, gorgonia.WithShape(2, 3), gorgonia.WithName("x"))
    y := gorgonia.NewTensor(g, tensor.Float32, 2, gorgonia.WithShape(3, 2), gorgonia.WithName("y"))
    
    // Matrix multiplication
    z, err := gorgonia.Mul(x, y)
    if err != nil {
        panic(err)
    }
    
    // Create a VM to run on GPU (device 0)
    machine := gorgonia.NewTapeMachine(g, gorgonia.WithPrecompiled(), gorgonia.WithDevice(gorgonia.Device(0)))
    defer machine.Close()
    
    // Set values
    xT := tensor.New(tensor.WithShape(2, 3), tensor.WithBacking([]float32{1, 2, 3, 4, 5, 6}))
    yT := tensor.New(tensor.WithShape(3, 2), tensor.WithBacking([]float32{1, 2, 3, 4, 5, 6}))
    
    gorgonia.Let(x, xT)
    gorgonia.Let(y, yT)
    
    // Run the VM
    if err = machine.RunAll(); err != nil {
        panic(err)
    }
    
    // Get result from z
    fmt.Println(z.Value())
}
```

### Device Selection

To specify the device for a node in the graph, use the `WithDevice` option:

```go
// Create a tensor on GPU (device 0)
x := gorgonia.NewTensor(g, tensor.Float32, 2, 
    gorgonia.WithShape(2, 3), 
    gorgonia.WithName("x"),
    gorgonia.WithDevice(gorgonia.Device(0)))
```

### Device Transfer

When you need to move data between devices, use `ValueOnDevice` or `GradOnDevice`:

```go
// Get value on GPU
value, allocOnExtern, err := node.ValueOnDevice(gorgonia.Device(0), machine)

// Get value on CPU from GPU
cpuValue, allocOnExtern, err := node.ValueOnDevice(gorgonia.CPU, machine)
```

Sources: [cuda.go:310-359]()

## Performance Considerations

When using GPU acceleration in Gorgonia, keep these factors in mind:

1. **Data Transfer Overhead**: Transferring data between CPU and GPU introduces overhead. For optimal performance:
   - Minimize CPU-GPU transfers
   - Perform as many operations as possible on the GPU before transferring back to CPU
   - Use batching to amortize transfer costs

2. **Memory Management**: GPU memory is typically more limited than CPU memory:
   - Be mindful of tensor sizes to avoid out-of-memory errors
   - The `ExternMetadata` system includes memory pooling to reduce allocation overhead
   - Consider using `Reset()` to free GPU memory when appropriate

3. **Operation Selection**: Not all operations benefit equally from GPU acceleration:
   - Large matrix operations typically see the greatest speedup
   - Small tensor operations may actually be slower on GPU due to transfer overhead
   - Consider profiling your application to identify bottlenecks

4. **Multiple GPUs**: Gorgonia supports multiple GPUs, but inter-device transfers have overhead:
   - Try to keep related operations on the same device
   - When using multiple GPUs, partition your work to minimize cross-device communication

Sources: [cuda.go:166-207](), [cuda.go:222-224]()

## Debugging CUDA Code

Gorgonia includes utilities for debugging CUDA operations:

1. **CUDA Logging**: Use `cudaLogf` to log CUDA-specific information
   ```go
   cudaLogf("CUDADoing %v | prealloc %x | %x", op, prealloc.Uintptr(), inputs[0].Uintptr())
   ```

2. **Debug Compilation**: The `cudagen` tool supports a debug flag for compiling CUDA with line information
   ```bash
   cudagen -debug
   ```

3. **Synchronous Execution**: For debugging, you can force synchronous execution with the `Signal()` method
   ```go
   m.Signal()  // Wait for all CUDA operations to complete
   ```

Sources: [op_math_cuda.go:28](), [cmd/cudagen/main.go:19](), [cuda.go:210-215]()

## Current Limitations

The CUDA support in Gorgonia has some limitations to be aware of:

1. **Incomplete GPU to GPU Transfer**: Direct transfer between different GPUs is not fully implemented
   ```go
   case fromDev != toDev && fromDev != CPU && toDev != CPU:
       // Not fully implemented
   ```

2. **Limited Operation Support**: Not all operations have CUDA implementations
   - When an operation doesn't have a CUDA implementation, it falls back to CPU execution

3. **Build Requirements**: Using CUDA requires:
   - NVIDIA CUDA toolkit installed
   - Compatible GPU with appropriate drivers
   - Building with the `cuda` build tag

Sources: [cuda.go:203-205](), [vm_tape_cuda.go:19-41]()

## Conclusion

GPU acceleration with CUDA provides a powerful way to speed up computationally intensive operations in Gorgonia. By understanding the architecture, memory management, and execution flow of CUDA operations, you can effectively leverage GPU hardware for machine learning tasks.

For further optimization techniques beyond GPU acceleration, refer to [Memory Management and Performance](#4.3).

---

# Page: Optimization Solvers

# Optimization Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [op_avg_pool_test.go](op_avg_pool_test.go)
- [op_by_indices.go](op_by_indices.go)
- [op_by_indices_test.go](op_by_indices_test.go)
- [op_sparsemax.go](op_sparsemax.go)
- [op_sparsemax_test.go](op_sparsemax_test.go)
- [op_types.go](op_types.go)
- [solvers.go](solvers.go)
- [solvers_test.go](solvers_test.go)
- [vm_tape_nocuda.go](vm_tape_nocuda.go)
- [weights.go](weights.go)

</details>



This document details the optimization solvers available in Gorgonia, which are responsible for updating model parameters during training. Optimization solvers implement gradient-based optimization algorithms used to minimize cost functions when training machine learning models. For information about automatic differentiation, see [Automatic Differentiation](#3.3). For information about the general training process, see [Training Models](#3.4).

## Solver Architecture

Gorgonia provides a unified interface for different optimization algorithms, allowing them to be easily interchanged during model training.

```mermaid
classDiagram
    class Solver {
        <<interface>>
        +Step([]ValueGrad) error
    }
    
    class ValueGrad {
        <<interface>>
        +Value() Value
        +Grad() (Value, error)
    }
    
    class RMSPropSolver {
        -decay float64
        -eps float64
        -l2reg float64
        -clip float64
        -eta float64
        +Step([]ValueGrad) error
    }
    
    class AdamSolver {
        -eta float64
        -eps float64
        -beta1, beta2 float64
        -l1reg, l2reg float64
        -batch float64
        +Step([]ValueGrad) error
    }
    
    class VanillaSolver {
        -eta float64
        -clip float64
        -l1reg, l2reg float64
        -batch float64
        +Step([]ValueGrad) error
    }
    
    class Momentum {
        -eta float64
        -momentum float64
        -clip float64
        -l1reg, l2reg float64
        -batch float64
        +Step([]ValueGrad) error
    }
    
    class AdaGradSolver {
        -eta float64
        -eps float64
        -l1Reg float64
        -l2reg float64
        -clip float64
        +Step([]ValueGrad) error
    }
    
    class BarzilaiBorweinSolver {
        -eta float64
        -clip float64
        +Step([]ValueGrad) error
    }
    
    Solver <|.. RMSPropSolver
    Solver <|.. AdamSolver
    Solver <|.. VanillaSolver
    Solver <|.. Momentum
    Solver <|.. AdaGradSolver
    Solver <|.. BarzilaiBorweinSolver
    
    Node --> ValueGrad : implements
```

Sources: [solvers.go:11-26](), [solvers.go:238-943]()

### Core Interfaces

At the heart of Gorgonia's optimization system are two main interfaces:

1. **Solver Interface**: Defines the contract for all optimization algorithms.
```go
type Solver interface {
    Step([]ValueGrad) error
}
```

2. **ValueGrad Interface**: Represents values that have both a value and a gradient.
```go
type ValueGrad interface {
    Valuer
    Grad() (Value, error)
}
```

Sources: [solvers.go:11-21]()

## Available Solvers

Gorgonia implements several standard optimization algorithms, each with their own characteristics and use cases.

```mermaid
flowchart TD
    subgraph "Optimization Algorithms"
        VanillaSGD["VanillaSolver (Basic SGD)"]
        Momentum["Momentum SGD"]
        AdaGrad["AdaGrad"]
        RMSProp["RMSProp"]
        Adam["Adam"]
        BB["BarzilaiBorwein"]
    end
    
    subgraph "Adaptive Learning Rate Methods"
        AdaGrad --> |"Per-parameter\nlearning rates"| RMSProp
        RMSProp --> |"Moving average\nof squared gradients"| Adam
        Adam --> |"Bias correction\nand momentum"| ModelParams
    end
    
    subgraph "Momentum-Based Methods"
        VanillaSGD --> |"Add momentum term"| Momentum
        Momentum --> |"Helps navigate\nravines"| ModelParams
    end
    
    subgraph "Second-Order Methods"
        BB --> |"Approximates\nHessian"| ModelParams
    end
    
    ModelParams[("Model Parameters")]
```

Sources: [solvers.go:238-413](), [solvers.go:415-752](), [solvers.go:754-943](), [solvers.go:945-1173](), [solvers.go:1174-1373](), [solvers.go:1375-1465]()

### Vanilla Solver (SGD)

The most basic gradient descent implementation, which updates parameters in the direction of the negative gradient.

```go
w = w - eta * gradient
```

Where:
- `w` are the weights (parameters)
- `eta` is the learning rate
- `gradient` is the computed gradient

**Key Properties:**
- Simple implementation
- Works well with sparse gradients
- May require smaller learning rates for stable convergence
- Default learning rate: 0.001

Sources: [solvers.go:754-943]()

### Momentum

Accelerates SGD by accumulating a velocity vector in directions of persistent reduction in the objective.

```go
v = momentum * v - eta * gradient
w = w + v
```

Where:
- `v` is the velocity term
- `momentum` determines how much of the previous update to retain
- Default learning rate: 0.001
- Default momentum: 0.9

Sources: [solvers.go:945-1173]()

### AdaGrad

Adapts the learning rate to the parameters by performing smaller updates for frequently occurring features and larger updates for infrequent ones.

```go
cache += gradient^2
w = w - (eta * gradient) / sqrt(cache + epsilon)
```

Where:
- `cache` accumulates squared gradients
- `epsilon` is a small smoothing factor to avoid division by zero
- Default learning rate: 0.001
- Default epsilon: 1e-8

Sources: [solvers.go:1174-1373]()

### RMSProp

Modifies AdaGrad to perform better in non-convex settings by using a moving average of squared gradients.

```go
cache = decay * cache + (1 - decay) * gradient^2
w = w - (eta * gradient) / sqrt(cache + epsilon)
```

Where:
- `decay` determines the weight of history vs. new gradients
- Default learning rate: 0.001
- Default decay (rho): 0.999
- Default epsilon: 1e-8

Sources: [solvers.go:238-413]()

### Adam

Combines the advantages of AdaGrad and RMSProp, using both first and second moments of the gradients.

```go
m = beta1 * m + (1 - beta1) * gradient
v = beta2 * v + (1 - beta2) * gradient^2
m_hat = m / (1 - beta1^t)
v_hat = v / (1 - beta2^t)
w = w - eta * m_hat / (sqrt(v_hat) + epsilon)
```

Where:
- `m` tracks the mean of gradients
- `v` tracks the variance of gradients
- `beta1` and `beta2` are decay rates for moments
- `t` is the iteration counter
- Default learning rate: 0.001
- Default beta1: 0.9
- Default beta2: 0.999
- Default epsilon: 1e-8

Sources: [solvers.go:415-752]()

### Barzilai-Borwein

A second-order method that approximates the Hessian to determine step size dynamically.

```go
eta(t) = <(x(t) - x(t-1)), (grad(t) - grad(t-1))> / ||grad(t) - grad(t-1)||²
w = w - eta(t) * gradient
```

Where:
- `eta(t)` is the computed learning rate at step t
- `<a, b>` denotes the inner product
- Default initial learning rate: 0.001

Sources: [solvers.go:1375-1465]()

## Configuration Options

All solvers can be configured with various options when created, allowing for fine-tuning of the optimization process.

```mermaid
flowchart LR
    subgraph "Solver Configuration Options"
        direction TB
        LearnRate["WithLearnRate(eta)"]
        L1Reg["WithL1Reg(lambda1)"]
        L2Reg["WithL2Reg(lambda2)"]
        ClipValue["WithClip(clipValue)"]
        BatchSize["WithBatchSize(batch)"]
        Epsilon["WithEps(epsilon)"]
        Beta1["WithBeta1(beta1)"]
        Beta2["WithBeta2(beta2)"]
        Rho["WithRho(rho)"]
        Momentum["WithMomentum(mu)"]
    end
    
    SolverConstructor["NewXxxSolver()"] --> |"Pass options"| Solver
    
    LearnRate --> Solver
    L1Reg --> Solver
    L2Reg --> Solver
    ClipValue --> Solver
    BatchSize --> Solver
    Epsilon --> Solver
    Beta1 --> Solver
    Beta2 --> Solver
    Rho --> Solver
    Momentum --> Solver
    
    Solver --> |"Step(model)"| UpdatedParameters
```

Sources: [solvers.go:60-236]()

### Common Configuration Options

| Option | Description | Applicable Solvers | Default |
|--------|-------------|-------------------|---------|
| `WithLearnRate(eta)` | Sets the learning rate/step size | All | Varies by solver |
| `WithL1Reg(lambda1)` | Adds L1 regularization | Adam, Vanilla, Momentum | 0 |
| `WithL2Reg(lambda2)` | Adds L2 regularization | All | 0 |
| `WithClip(clipValue)` | Clips gradients if they exceed this value | All | No clipping |
| `WithBatchSize(batch)` | Sets the batch size for normalization | Adam, Vanilla, Momentum | 1 |
| `WithEps(epsilon)` | Sets the smoothing factor | RMSProp, Adam | Varies |
| `WithBeta1(beta1)` | Sets the beta1 parameter | Adam | 0.9 |
| `WithBeta2(beta2)` | Sets the beta2 parameter | Adam | 0.999 |
| `WithRho(rho)` | Sets the decay parameter | RMSProp | 0.999 |
| `WithMomentum(momentum)` | Sets the momentum parameter | Momentum | 0.9 |

Sources: [solvers.go:63-236]()

## Usage Example

To use a solver in Gorgonia, you typically:

1. Create a computational graph with a cost function
2. Compute gradients using automatic differentiation
3. Create a solver of your choice
4. Run the VM to compute values and gradients
5. Apply the solver to update the model parameters
6. Repeat steps 4-5 until convergence

Here's a basic pattern:

```go
// Create model and compute gradients
g := NewGraph()
x := NewMatrix(g, Float64, WithShape(2, 2))
cost := /* ... define cost function ... */
grads, _ := Grad(cost, x)

// Create solver
solver := NewAdamSolver(WithLearnRate(0.01))

// Training loop
vm := NewTapeMachine(g)
for i := 0; i < iterations; i++ {
    vm.RunAll()
    solver.Step([]ValueGrad{x})
    vm.Reset()
}
vm.Close()
```

Sources: [solvers_test.go:317-353]()

## Implementation Details

### Solver Step Implementation

Each solver implements the `Step` method, which takes a slice of `ValueGrad` interfaces representing the model parameters to be updated.

The general process in the `Step` method:

1. Extract weights and gradients from each `ValueGrad`
2. Apply regularization (L1/L2) if configured
3. Apply gradient clipping if configured
4. Apply batch normalization if batch size > 1
5. Compute updates based on the specific algorithm
6. Apply updates to the weights
7. Zero out gradients for the next iteration

Sources: [solvers.go:270-413](), [solvers.go:458-752](), [solvers.go:780-943]()

### Caching Mechanism

Many solvers maintain a cache to store algorithm-specific state between iterations:

- RMSProp: caches the moving average of squared gradients
- Adam: caches first and second moments
- Momentum: caches velocity vectors

This cached state is stored in the solver struct and reused across multiple calls to `Step`.

Sources: [solvers.go:250-251](), [solvers.go:432-435](), [solvers.go:956]()

## Performance Considerations

1. **Memory Usage**: Solvers like Adam and RMSProp require additional memory to store their caches (up to 2x the model size).

2. **Convergence Speed**: 
   - Adam and RMSProp typically converge faster than Vanilla SGD
   - Momentum can help escape local minima and navigate flat regions
   - Barzilai-Borwein can be effective for some problems with fewer iterations

3. **Hyperparameter Sensitivity**:
   - Vanilla SGD is more sensitive to learning rate
   - Adam is generally more robust to hyperparameter choices

Sources: [solvers_test.go:164-482]()

## Solver Selection Guidelines

| Solver | Best Used For | Considerations |
|--------|---------------|----------------|
| Vanilla SGD | Simple problems, sparse data | Requires careful learning rate tuning |
| Momentum | Problems with noisy gradients, ravines | Helps acceleration but can overshoot |
| AdaGrad | Sparse data, different feature frequencies | Learning rate can become too small over time |
| RMSProp | Non-stationary objectives, online learning | Good for RNNs and non-convex optimization |
| Adam | Most deep learning applications | General-purpose, usually the first choice |
| Barzilai-Borwein | Batch learning, some convex problems | Can provide quick initial convergence |

Sources: [solvers_test.go:145-482]()

---

# Page: Memory Management and Performance

# Memory Management and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dual.go](dual.go)
- [examples/charRNN/corpus.go](examples/charRNN/corpus.go)
- [examples/charRNN/main.go](examples/charRNN/main.go)
- [examples/charRNN/model.go](examples/charRNN/model.go)
- [examples/charRNN/util.go](examples/charRNN/util.go)
- [examples/charRNN/vocab.go](examples/charRNN/vocab.go)
- [op_math.go](op_math.go)
- [operatorPointwise_binary_const.go](operatorPointwise_binary_const.go)
- [perf.go](perf.go)
- [vm.go](vm.go)
- [vm_genera.go](vm_genera.go)
- [vm_genera_test.go](vm_genera_test.go)
- [vm_tape.go](vm_tape.go)
- [vm_tape_test.go](vm_tape_test.go)

</details>



## Purpose and Scope

This page documents the memory management systems and performance optimization techniques in Gorgonia. It explains how Gorgonia allocates, manages, and recycles memory during graph execution, and provides best practices for optimizing performance. For information on GPU acceleration specifically, see [GPU Acceleration with CUDA](#4.1).

## Virtual Machines and Memory Architecture

Gorgonia provides two virtual machine implementations for executing computational graphs, each with different memory management characteristics:

```mermaid
graph TD
    subgraph "Virtual Machines"
        direction TB
        tm["tapeMachine"]
        lm["lispMachine"]
        vm["VM Interface"]
        vm <|-- tm
        vm <|-- lm
    end

    subgraph "Memory Management"
        direction TB
        cpumem["CPU Memory"]
        gpumem["GPU Memory"]
        pools["Object Pools"]
        
        tm -->|manages| cpumem
        tm -->|manages| gpumem
        lm -->|manages| cpumem
        lm -->|manages| gpumem
        tm -->|uses| pools
        lm -->|uses| pools
    end

    subgraph "Object Pool System"
        direction TB
        nodePool["nodePool"]
        dvpool["dualValue Pool"]
        tensorPool["Tensor Pool"]
        typePool["Type Pool"]
    end
    
    pools --> nodePool
    pools --> dvpool
    pools --> tensorPool
    pools --> typePool
```

Sources: [vm.go:10-27](), [vm_tape.go:15-42](), [vm_genera.go:15-41](), [perf.go:10-13](), [perf.go:55-58]()

### TapeMachine

The `tapeMachine` compiles a graph into a sequence of instructions before execution, optimizing for performance:

- Pre-allocates all required memory before execution
- Maintains two memory slices: `cpumem` for CPU values and `gpumem` for GPU values
- Uses a `locMap` to map nodes to memory locations
- Works best for static graphs that don't change during execution

```mermaid
graph TB
    subgraph "tapeMachine Memory System"
        direction TB
        g["ExprGraph"]
        prog["Program<br/>Instructions"]
        reg["Register Mapping<br/>(locMap)"]
        
        cpuArray["CPU Memory Array<br/>(cpumem[])"]
        gpuArray["GPU Memory Array<br/>(gpumem[])"]
        
        g -->|compile| prog
        prog -->|refers to| reg
        reg -->|indexes into| cpuArray
        reg -->|indexes into| gpuArray
        
        node1["Node A"] -->|maps to| r1["Register 1"]
        node2["Node B"] -->|maps to| r2["Register 2"]
        
        r1 -->|CPU| cpuArray
        r2 -->|GPU| gpuArray
    end
```

Sources: [vm_tape.go:15-42](), [vm_tape.go:44-83](), [vm_tape.go:350-367]()

### LispMachine

The `lispMachine` executes the graph by traversing it directly:

- Allocates memory on-demand during execution
- More flexible for dynamic graphs
- Typically has higher overhead but allows for graph modifications during execution
- Better suited for graphs that change during execution

```mermaid
graph TB
    subgraph "lispMachine Execution"
        direction TB
        g["ExprGraph"]
        nodes["Sorted Nodes"]
        q["AD Instructions<br/>Queue"]
        
        g -->|sort| nodes
        g -->|generates| q
        
        subgraph "Memory Management"
            cpumem["CPU Memory"]
            gpumem["GPU Memory"]
            nodes -->|allocate| cpumem
            nodes -->|allocate| gpumem
            q -->|allocate| cpumem
            q -->|allocate| gpumem
        end
    end
```

Sources: [vm_genera.go:15-41](), [vm_genera.go:43-74](), [vm_genera.go:296-510]()

## Memory Pooling System

Gorgonia utilizes various object pools to reduce allocation overhead and improve performance:

```mermaid
flowchart TD
    subgraph "Object Pool System"
        direction TB
        np["nodePool<br/>sync.Pool"]
        dvp["dvpool<br/>sync.Pool"]
        dsp["dimSizerPool<br/>sync.Map"]
        ttp["tensorTypePool<br/>sync.Pool"]
    end
    
    subgraph "Borrow Functions"
        direction TB
        bn["borrowNode()"]
        bdv["borrowDV()"]
        bds["borrowDimSizers()"]
        btt["borrowTensorType()"]
    end
    
    subgraph "Return Functions"
        direction TB
        rn["returnNode()"]
        rdv["returnDV()"]
        rds["returnDimSizers()"]
        rtt["returnTensorType()"]
    end
    
    np <-->|reuse| bn
    dvp <-->|reuse| bdv
    dsp <-->|reuse| bds
    ttp <-->|reuse| btt
    
    bn -->|recycle| rn
    bdv -->|recycle| rdv
    bds -->|recycle| rds
    btt -->|recycle| rtt
```

Sources: [perf.go:10-13](), [perf.go:55-58](), [perf.go:86](), [perf.go:116-118]()

### Node Pooling

Nodes are pooled to avoid frequent allocations and deallocations:

```go
func borrowNode() *Node { return nodePool.Get().(*Node) }

func returnNode(n *Node) {
    // Zero out node fields
    ReturnType(n.t)
    tensor.ReturnInts(n.shape)
    n.t = nil
    n.shape = nil
    // ... more zeroing
    nodePool.Put(n)
}
```

Sources: [perf.go:14-45]()

### Dual Value Pooling

The `dualValue` structure (which holds both a value and its derivative) is pooled to optimize automatic differentiation:

```go
func borrowDV() *dualValue { return dvpool.Get().(*dualValue) }

func returnDV(dv *dualValue) {
    returnValue(dv.d)
    returnValue(dv.Value)
    dv.d = nil
    dv.Value = nil
    dvpool.Put(dv)
}
```

Sources: [perf.go:59-74](), [dual.go:11-14]()

## Memory Allocation and Deallocation

Gorgonia uses different strategies for allocating and deallocating memory, especially for CPU vs GPU resources.

### Register System

The `tapeMachine` uses a register-based system to manage values:

```mermaid
flowchart LR
    subgraph "Register System"
        reg["register { id, device }"]
        loc["locMap (Node → register)"]
        mem["cpumem[] / gpumem[]"]
        
        n1["Node"] -->|mapped to| reg
        reg -->|indexes into| mem
        loc -->|lookup| reg
    end
```

Sources: [vm_tape.go:526-531](), [vm_tape.go:144-158](), [vm_tape.go:350-367]()

### Memory Allocation Instructions

The `tapeMachine` uses specific instructions for memory management:

1. **alloc**: Allocates memory for a value based on its type and shape
   ```go
   func (instr alloc) exec(m *tapeMachine) (err error) {
       // Create value if not exists or wrong type/shape
       var v Value
       dev := instr.writeTo.device
       switch dev {
       case CPU:
           v, err = makeValue(instr.t, instr.s)
       default:
           // GPU memory allocation
           memsize := calcMemSize(dt, instr.s)
           if mem, err = m.ExternMetadata.Get(dev, memsize); err != nil {
               return errors.Wrapf(err, "Unable to allocate %v bytes from %v", memsize, dev)
           }
           v, err = makeValueFromMem(instr.t, instr.s, mem)
       }
       // Store in register
       m.writeValue(instr.writeTo, v)
       return nil
   }
   ```

2. **free**: Releases memory, particularly important for GPU resources
   ```go
   func (instr free) exec(m *tapeMachine) error {
       switch instr.readsFrom.device {
       case CPU:
           return nil
       default:
           mem := m.gpumem[instr.readsFrom.id]
           size := int64(mem.MemSize())
           m.Put(instr.readsFrom.device, mem, size)
           m.gpumem[instr.readsFrom.id] = nil
           return nil
       }
   }
   ```

Sources: [vm_tape.go:562-631](), [vm_tape.go:632-654]()

## Performance Optimization Techniques

Gorgonia incorporates several techniques to optimize performance:

### 1. Specialized Operation Execution

Operations can implement specialized interfaces for performance:

- `UsePreallocDoer`: Reuses pre-allocated memory for results
- `UnsafeDoer`: Performs operations in-place, avoiding additional allocations
- `IncrDoer`: Incrementally updates values, useful for gradient accumulation

```mermaid
flowchart TD
    subgraph "Operation Execution Paths"
        Do["op.Do()<br/>Standard Execution"]
        UPD["op.UsePreallocDo()<br/>Reuse Memory"]
        UD["op.UnsafeDo()<br/>In-place Execution"]
        ID["op.IncrDo()<br/>Increment Values"]
        
        VM["Virtual Machine"] --> Check{"Optimization<br/>Possible?"}
        Check -->|No| Do
        Check -->|Pre-allocated Memory| UPD
        Check -->|Safe for In-place| UD
        Check -->|Incremental Update| ID
    end
```

Sources: [op_math.go:307-320](), [op_math.go:322-351](), [op_math.go:353-372]()

### 2. Memory Flagging System

Both VM implementations use bit flags to control memory behavior and optimization:

```go
// Memory allocation flag
func (m *tapeMachine) alloc() bool { return (m.runFlags>>allocVals)&uint16(1) == 1 }
func (m *tapeMachine) doAlloc()    { m.runFlags |= uint16(1) << allocVals }
func (m *tapeMachine) dontAlloc()  { m.runFlags &= (^(uint16(1) << allocVals)) }

// Tracing flag
func (m *tapeMachine) trace() bool { return (m.runFlags>>spare2)&uint16(1) == 1 }
func (m *tapeMachine) doTrace()    { m.runFlags |= uint16(1) << spare2 }
func (m *tapeMachine) dontTrace()  { m.runFlags &= (^(uint16(1) << spare2)) }
```

Sources: [vm_tape.go:93-115](), [vm_genera.go:76-108]()

### 3. Execution Optimization

The `tapeMachine` compiles graphs into optimized instruction sequences:

```mermaid
flowchart TD
    subgraph "Graph Compilation"
        g["ExprGraph"] 
        df["Dataflow Analysis"]
        sort["Sort Nodes"]
        instrs["Generate Instructions"]
        prog["Program"]
        
        g --> df
        df --> sort
        sort --> instrs
        instrs --> prog
        
        subgraph "Instruction Types"
            alloc["alloc - Memory Allocation"]
            load["loadArg - Load Input Values"]
            exec["execOp - Execute Operations"]
            free["free - Release Memory"]
            trans["deviceTransport - Move Data"]
        end
    end
```

Sources: [vm_tape.go:479-514](), [vm_tape.go:562-654](), [vm_tape.go:695-745]()

## Memory Debugging and Monitoring

Gorgonia provides several debugging features to help identify memory issues:

### 1. Value Watching

Both VMs can monitor values for numerical issues:

- `WithNaNWatch()`: Checks for NaN values during execution
- `WithInfWatch()`: Checks for infinity values during execution
- `WithPointerWatch()`: Detects pointer clashes (tapeMachine only)

Sources: [vm.go:138-181](), [vm_tape.go:93-102]()

### 2. Watchlists

Operations on specific nodes can be monitored:

```go
func WithWatchlist(list ...interface{}) VMOpt {
    f := func(m VM) {
        switch v := m.(type) {
        case *lispMachine:
            // ...monitor specific nodes
        case *tapeMachine:
            // ...monitor specific nodes or registers
        }
    }
    return f
}
```

Sources: [vm.go:97-136]()

### 3. Resource Cleanup

Both VMs implement cleanup methods to ensure proper resource deallocation:

```go
func (m *tapeMachine) Close() error {
    finalizeTapeMachine(m)
    return nil
}

func (m *lispMachine) Close() error {
    finalizeLispMachine(m)
    return nil
}
```

Sources: [vm_tape.go:136-139](), [vm_genera.go:115-118]()

## Best Practices

Based on the codebase analysis, here are key best practices for optimizing memory usage and performance:

### 1. VM Selection

- Use `tapeMachine` for better performance on static graphs
- Use `lispMachine` for flexibility with dynamic graphs

### 2. Memory Management

- Call `Close()` on VMs to properly release resources
- Use `UnbindAllNonInputs()` to free bound values when appropriate
- Consider the CharRNN example for complex uses of memory management:

```go
// Return nodes to the pool when cleaning up
func (r *charRNN) cleanup() {
    r.g.UnbindAllNonInputs()
    for _, n := range r.g.AllNodes() {
        ReturnNode(n)
    }
}
```

Sources: [examples/charRNN/model.go:437-443]()

### 3. Execution Optimization

- Use `ExecuteFwdOnly()` for inference when gradients aren't needed
- Enable watchdogs like `WithNaNWatch()` and `WithInfWatch()` during development
- Use `TraceExec()` to debug execution flow

### 4. Memory Pooling

- Return nodes and values to pools when done with them
- Use the object pooling system for custom objects

### 5. Dealing with Large Graphs

- Break large computations into smaller subgraphs
- Use `SubgraphRoots()` to isolate parts of the computation
- Consider manual garbage collection for long-running applications

```go
// Example of using subgraphs for better memory management
g := r.g.SubgraphRoots(prev.probs)
machine := NewLispMachine(g, ExecuteFwdOnly())
defer machine.Close()
if err := machine.RunAll(); err != nil {
    // Handle error
}
```

Sources: [examples/charRNN/model.go:365-377]()

## Real-World Example: CharRNN Memory Management

The CharRNN example demonstrates effective memory management in a complex application:

```mermaid
flowchart TD
    subgraph "CharRNN Memory Management"
        init["Create Model"] --> run["Run Iterations"]
        run --> cleanup["Cleanup Resources"]
        cleanup --> newRNN["Create New RNN"]
        newRNN --> run
        
        subgraph "Cleanup Process"
            unbind["Unbind Non-inputs"]
            returnNodes["Return Nodes to Pool"]
            unbind --> returnNodes
        end
        
        cleanup --> unbind
    end
```

The example periodically reconstructs the RNN to prevent memory accumulation:

```go
if i%1000 == 0 {
    // Predict and then clean up resources
    r.predict()
    
    // Create new RNN with same model
    old := r
    r = newCharRNN(m)
    old.cleanup()
}
```

Sources: [examples/charRNN/main.go:102-111](), [examples/charRNN/model.go:437-443]()

## Conclusion

Effective memory management is crucial for performance in Gorgonia, especially for large neural networks. By understanding the memory architecture, utilizing object pools, and choosing the appropriate VM for your use case, you can optimize both memory usage and execution speed.

The memory management and performance features in Gorgonia provide a solid foundation for building complex machine learning models without sacrificing performance. By following the best practices outlined in this document, you can ensure your applications run efficiently while minimizing memory usage.

---

# Page: Examples and Applications

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/charRNN/corpus.go](examples/charRNN/corpus.go)
- [examples/charRNN/main.go](examples/charRNN/main.go)
- [examples/charRNN/model.go](examples/charRNN/model.go)
- [examples/charRNN/util.go](examples/charRNN/util.go)
- [examples/charRNN/vocab.go](examples/charRNN/vocab.go)
- [examples/convnet/main.go](examples/convnet/main.go)
- [examples/logisticregression/main.go](examples/logisticregression/main.go)
- [operatorPointwise_binary_const.go](operatorPointwise_binary_const.go)
- [perf.go](perf.go)

</details>



This page provides an overview of the example applications in Gorgonia and demonstrates how to build practical machine learning systems using the library. These examples serve as both learning resources and starting points for your own applications. For information about the core components that these examples build upon, see [Core Components](#2).

## Overview of Examples

Gorgonia includes several example applications that showcase different types of machine learning models and techniques:

1. **Logistic Regression**: A simple binary classification model
2. **Convolutional Neural Network**: Image classification using MNIST data
3. **Character-Level RNN**: Text generation using a recurrent neural network

These examples demonstrate the progression from simple to more complex models, all implemented using Gorgonia's computational graph system.

```mermaid
flowchart LR
    subgraph "Examples by Complexity"
        direction TB
        A["Logistic Regression"] -->|Increases complexity| B["Convolutional Neural Network"]
        B -->|Increases complexity| C["Character-Level RNN"]
    end

    subgraph "Machine Learning Concepts"
        direction TB
        D["Classification"] --- A
        E["Computer Vision"] --- B
        F["Natural Language Processing"] --- C
    end
```

Sources: [examples/logisticregression/main.go](examples/logisticregression/main.go), [examples/convnet/main.go](examples/convnet/main.go), [examples/charRNN/main.go](examples/charRNN/main.go)

## Common Implementation Pattern

All Gorgonia examples follow a similar implementation pattern, which reflects the library's approach to building machine learning models:

```mermaid
flowchart TD
    A["Define Graph Structure"] --> B["Create Nodes for Inputs/Outputs"]
    B --> C["Define Operations/Model Architecture"]
    C --> D["Specify Loss Function"]
    D --> E["Calculate Gradients with Backpropagation"]
    E --> F["Create Execution Engine (TapeMachine/LispMachine)"]
    F --> G["Training Loop"]
    G --> H["Run Forward Pass"]
    H --> I["Update Weights using Solver"]
    I -->|Next batch/epoch| G
```

Sources: [examples/logisticregression/main.go:73-117](examples/logisticregression/main.go), [examples/convnet/main.go:196-234](examples/convnet/main.go)

## Logistic Regression Example

The logistic regression example demonstrates binary classification on a synthetic dataset. It's the simplest example and illustrates the core workflow of creating and training models in Gorgonia.

### Model Architecture

```mermaid
graph TD
    subgraph "Logistic Regression Model"
        X["Input Features (x)"] --> XWMB["Linear: x*w + b"]
        XWMB --> PROB["Sigmoid Activation"]
        PROB --> PRED["Prediction (> 0.5)"]
        
        PROB --> CE["Cross Entropy Loss"]
        Y["Target Values (y)"] --> CE
        
        W["Weights (w)"] --> XWMB
        B["Bias (b)"] --> XWMB
        
        W --> SQ["Square of Weights"]
        SQ --> REG["L2 Regularization"]
        
        CE --> COST["Total Cost"]
        REG --> COST
        
        COST --> GRADS["Gradients"]
        GRADS --> UPDATE["Weight Updates"]
    end
```

### Key Components

- **Graph Creation**: Builds a computational graph with input, output, weights, and bias nodes
- **Model Definition**: Implements logistic regression as `sigmoid(x*w + b)`
- **Loss Function**: Uses binary cross-entropy with L2 regularization to prevent overfitting
- **Training Loop**: Updates weights using gradient descent
- **Prediction**: Applies a threshold to the sigmoid output for binary classification

### Code Structure

The example uses the following key parts of Gorgonia:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `NewGraph()` | Creates the computational graph | [examples/logisticregression/main.go:79](examples/logisticregression/main.go) |
| `NewMatrix/NewVector/NewScalar` | Creates tensor nodes | [examples/logisticregression/main.go:80-84](examples/logisticregression/main.go) |
| `Add/Mul/Sub/HadamardProd` | Defines arithmetic operations | [examples/logisticregression/main.go:90-113](examples/logisticregression/main.go) |
| `Sigmoid` | Activation function | [examples/logisticregression/main.go:92](examples/logisticregression/main.go) |
| `Grad` | Computes gradients for backpropagation | [examples/logisticregression/main.go:130](examples/logisticregression/main.go) |
| `CompileFunction` | Creates an executable program | [examples/logisticregression/main.go:151](examples/logisticregression/main.go) |
| `NewTapeMachine` | Creates execution engine | [examples/logisticregression/main.go:155](examples/logisticregression/main.go) |

Sources: [examples/logisticregression/main.go](examples/logisticregression/main.go)

## Convolutional Neural Network Example

The CNN example implements a convolutional neural network for classifying handwritten digits from the MNIST dataset. This example showcases Gorgonia's capabilities for computer vision tasks.

### Model Architecture

```mermaid
graph TD
    subgraph "CNN Architecture"
        IN["Input Image (28x28)"] --> CONV1["Convolution Layer 1 (32 filters)"]
        CONV1 --> RELU1["ReLU Activation"]
        RELU1 --> POOL1["Max Pooling 2x2"]
        POOL1 --> DROP1["Dropout (0.2)"]
        
        DROP1 --> CONV2["Convolution Layer 2 (64 filters)"]
        CONV2 --> RELU2["ReLU Activation"]
        RELU2 --> POOL2["Max Pooling 2x2"]
        POOL2 --> DROP2["Dropout (0.2)"]
        
        DROP2 --> CONV3["Convolution Layer 3 (128 filters)"]
        CONV3 --> RELU3["ReLU Activation"]
        RELU3 --> POOL3["Max Pooling 2x2"]
        POOL3 --> RESHAPE["Reshape to Vector"]
        RESHAPE --> DROP3["Dropout (0.2)"]
        
        DROP3 --> FC1["Fully Connected (625 units)"]
        FC1 --> RELU4["ReLU Activation"]
        RELU4 --> DROP4["Dropout (0.55)"]
        
        DROP4 --> FC2["Output Layer (10 units)"]
        FC2 --> SOFTMAX["SoftMax"]
    end
```

### Network Implementation

The CNN is implemented as a struct with methods for defining the network architecture and forward pass:

```mermaid
classDiagram
    class convnet {
        g *ExprGraph
        w0, w1, w2, w3, w4 *Node
        d0, d1, d2, d3 float64
        out *Node
        +learnables() Nodes
        +fwd(x *Node) error
    }

    convnet --o ExprGraph : "contains"
    convnet --o Node : "contains weights"
```

### Key Components

- **Layer Definition**: Implements convolutional, pooling, and fully connected layers
- **Data Processing**: Reshapes MNIST data into the appropriate format (batch, channels, height, width)
- **Training**: Uses RMSProp optimizer with batched training
- **Cost Function**: Applies negative log-likelihood loss
- **Execution**: Uses `TapeMachine` for executing the computational graph

### Code Structure

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `Conv2d` | Convolutional operation | [examples/convnet/main.go:92](examples/convnet/main.go) |
| `MaxPool2D` | Pooling operation | [examples/convnet/main.go:98](examples/convnet/main.go) |
| `Dropout` | Regularization technique | [examples/convnet/main.go:102](examples/convnet/main.go) |
| `Reshape` | Tensor reshaping | [examples/convnet/main.go:133](examples/convnet/main.go) |
| `SoftMax` | Output activation | [examples/convnet/main.go:157](examples/convnet/main.go) |
| `NewRMSPropSolver` | Optimization algorithm | [examples/convnet/main.go:234](examples/convnet/main.go) |

Sources: [examples/convnet/main.go](examples/convnet/main.go)

## Character-Level RNN Example

The character-level RNN example demonstrates a Long Short-Term Memory (LSTM) network for generating text character by character. This example showcases Gorgonia's capabilities for sequence modeling and natural language processing.

### Model Architecture

```mermaid
graph TD
    subgraph "Character RNN Architecture"
        direction LR
        IN["Input Character"] --> EMB["Embedding Layer"]
        EMB --> LSTM["LSTM Layer(s)"]
        
        subgraph "LSTM Cell"
            direction TB
            I["Input Gate"] 
            F["Forget Gate"]
            O["Output Gate"]
            C["Cell Write"]
            
            I --> IC["Cell State Update"]
            F --> IC
            C --> IC
            
            IC --> OC["Output Calculation"]
            O --> OC
        end
        
        LSTM --> FC["Fully Connected Layer"]
        FC --> SM["SoftMax"]
        SM --> OUT["Output Probabilities"]
        OUT --> SAMPLE["Sample Next Character"]
    end
```

### LSTM Implementation

The LSTM is implemented as multiple structs that handle different aspects of the model:

```mermaid
classDiagram
    class layer {
        wix, wih, bias_i Value
        wfx, wfh, bias_f Value
        wox, woh, bias_o Value
        wcx, wch, bias_c Value
    }
    
    class lstm {
        wix, wih, bias_i *Node
        wfx, wfh, bias_f *Node
        wox, woh, bias_o *Node
        wcx, wch, bias_c *Node
        +fwd(inputVector, prevHidden, prevCell *Node) (hidden, cell *Node)
    }
    
    class model {
        ls []*layer
        whd, bias_d Value
        embedding Value
        inputSize, embeddingSize, outputSize int
        hiddenSizes []int
    }
    
    class charRNN {
        *model
        g *ExprGraph
        ls []*lstm
        whd, bias_d *Node
        embedding *Node
        inputVector *Node
        prevHiddens Nodes
        prevCells Nodes
        +learnables() []ValueGrad
        +fwd(srcIndex int, prev *lstmOut) (retVal *lstmOut, err error)
        +costFn(sentence string) (cost, perplexity *Node, n int, err error)
        +predict()
    }
    
    model --o layer : "contains"
    charRNN --o lstm : "contains"
    charRNN --o model : "extends"
```

### Key Components

- **Embedding Layer**: Maps characters to vector representations
- **LSTM Cells**: Implements the LSTM architecture with input, forget, output gates and cell memory
- **Text Generation**: Uses sampling or argmax to generate new text
- **Vocabulary Handling**: Processes text corpus into vocabulary
- **Training Process**: Calculates cost and perplexity during training

### Code Structure

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `layer` struct | Holds LSTM weight values | [examples/charRNN/model.go:18-34](examples/charRNN/model.go) |
| `lstm` struct | LSTM implementation | [examples/charRNN/model.go:36-52](examples/charRNN/model.go) |
| `lstm.fwd` | Forward pass through LSTM | [examples/charRNN/model.go:74-102](examples/charRNN/model.go) |
| `model` struct | Overall model configuration | [examples/charRNN/model.go:105-120](examples/charRNN/model.go) |
| `charRNN` struct | The complete RNN system | [examples/charRNN/model.go:180-196](examples/charRNN/model.go) |
| `predict` | Text generation | [examples/charRNN/model.go:351-443](examples/charRNN/model.go) |
| `costFn` | Loss calculation | [examples/charRNN/model.go:301-348](examples/charRNN/model.go) |

Sources: [examples/charRNN/model.go](examples/charRNN/model.go), [examples/charRNN/main.go](examples/charRNN/main.go), [examples/charRNN/vocab.go](examples/charRNN/vocab.go)

## Common Patterns Across Examples

While the examples implement different types of models, they share common patterns that are fundamental to using Gorgonia effectively:

```mermaid
graph TD
    subgraph "Gorgonia Workflow"
        A["Create ExprGraph"] --> B["Define Model Nodes"]
        B --> C["Build Forward Operations"]
        C --> D["Define Loss Function"]
        D --> E["Compute Gradients"]
        E --> F["Create Virtual Machine"]
        F --> G["Training Loop"]
        G -->|"Let(), RunAll(), Step()"| G
    end
```

### Key Shared Components

| Pattern | Purpose | Examples |
|---------|---------|----------|
| Graph Construction | Building the computational graph | All examples create an `ExprGraph` |
| Node Creation | Creating tensors for input/output | `NewMatrix`, `NewTensor`, `NewVector` |
| Operation Definition | Defining model architecture | Operations like `Conv2d`, `Mul`, `Add` |
| Loss Calculation | Measure of model performance | Cross-entropy, log likelihood |
| Gradient Computation | Automatic differentiation | `Grad()` function |
| Execution Engine | Running computations | `TapeMachine` or `LispMachine` |
| Solver | Weight updating algorithm | `RMSPropSolver` |

Sources: [examples/logisticregression/main.go](examples/logisticregression/main.go), [examples/convnet/main.go](examples/convnet/main.go), [examples/charRNN/model.go](examples/charRNN/model.go)

## Building Your Own Applications

When building your own applications with Gorgonia, you can follow this general workflow:

```mermaid
flowchart TD
    A["1. Define Problem"] --> B["2. Design Model Architecture"]
    B --> C["3. Implement in Gorgonia"]
    C --> D["4. Prepare Data"]
    D --> E["5. Train and Evaluate"]
    E --> F["6. Tune and Optimize"]
    
    subgraph "3. Implement in Gorgonia"
        G["Create Graph"] --> H["Define Tensors"]
        H --> I["Build Operations"]
        I --> J["Define Loss"]
        J --> K["Setup Backprop"]
        K --> L["Choose Solver"]
    end
```

### Tips for Implementing Your Own Models

1. **Start Simple**: Begin with a minimal working model and gradually add complexity
2. **Data Handling**: Pay attention to tensor shapes and types when processing input data
3. **Graph Management**: Be mindful of the computational graph structure and node connections
4. **Resource Management**: Use `ReturnNode()` and similar functions to manage memory
5. **Execution Control**: Choose the appropriate VM (`TapeMachine` or `LispMachine`) for your needs
6. **Debugging**: Use `g.ToDot()` to visualize your computational graph for debugging

### Extension Points

The examples can be extended in several ways:

- **Logistic Regression**: Add features, implement multi-class classification
- **CNN**: Try different architectures, apply to other image datasets
- **RNN**: Experiment with different sequence lengths, implement attention mechanisms

Sources: [examples/logisticregression/main.go](examples/logisticregression/main.go), [examples/convnet/main.go](examples/convnet/main.go), [examples/charRNN/model.go](examples/charRNN/model.go), [perf.go](perf.go)

## Conclusion

The examples in Gorgonia demonstrate how to implement various machine learning models using the library's computational graph framework. By understanding these examples, you can build your own applications ranging from simple regression to complex neural networks. 

Each example illustrates different aspects of the library, from basic tensor operations to advanced neural network architectures, providing a foundation for exploring the full capabilities of Gorgonia.

---

# Page: Logistic Regression

# Logistic Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/logisticregression/main.go](examples/logisticregression/main.go)

</details>



## Purpose and Scope

This document explains how to implement logistic regression using Gorgonia. Logistic regression is a fundamental classification algorithm that models the probability of a binary outcome. This page will walk through a complete implementation example, explaining the key components and concepts. For more advanced neural network models, see [Convolutional Neural Networks](#5.2) or [Recurrent Neural Networks](#5.3).

## Overview of Logistic Regression in Gorgonia

Gorgonia implements logistic regression through computational graphs, allowing for automatic differentiation and gradient-based optimization. The implementation follows these key steps:

1. Building a computational graph representing the logistic regression model
2. Defining a loss function (binary cross-entropy)
3. Computing gradients for model parameters
4. Iteratively optimizing parameters using gradient descent
5. Making predictions with the trained model

```mermaid
flowchart TD
    subgraph "Logistic Regression Workflow"
        A["Input Features (x)"] --> B["Linear Model: x·w + b"]
        B --> C["Sigmoid Activation"]
        C --> D["Probability Scores"]
        D --> E["Binary Prediction"]
        
        F["Training Labels (y)"] --> G["Binary Cross-Entropy"]
        D --> G
        G --> H["Cost Function"]
        I["L2 Regularization"] --> H
        H --> J["Gradient Computation"]
        J --> K["Parameter Update"]
        K --> |"Next iteration"| B
    end
```

Sources: [examples/logisticregression/main.go:60-199]()

## Implementation Components

### 1. Data Preparation

In the example implementation, data is randomly generated for demonstration purposes. You can also load your own data using the static flag.

```mermaid
classDiagram
    class "Tensor Data" {
        xT: Feature Matrix (N×feats)
        yT: Labels Vector (N)
        wT: Weight Vector (feats)
    }
    
    class "Constants" {
        N: Number of examples (26733)
        feats: Number of features (10)
        trainIter: Training iterations (500)
    }
```

Sources: [examples/logisticregression/main.go:16-59]()

### 2. Building the Model Graph

The logistic regression model is constructed as a computational graph with the following nodes:

| Node | Description | Code Reference |
|------|-------------|----------------|
| `x`  | Input features (matrix) | `G.NewMatrix(g, Float, G.WithName("x"), G.WithShape(N, feats))` |
| `y`  | Target labels (vector) | `G.NewVector(g, Float, G.WithName("y"), G.WithShape(N))` |
| `w`  | Weight parameters (vector) | `G.NewVector(g, Float, G.WithName("w"), G.WithShape(feats))` |
| `b`  | Bias parameter (scalar) | `G.NewScalar(g, Float, G.WithName("bias"))` |
| `xwmb` | Linear combination (x*w + b) | `G.Must(G.Add(G.Must(G.Mul(x, w)), b))` |
| `prob` | Probability output (sigmoid) | `G.Must(G.Sigmoid(xwmb))` |
| `pred` | Binary prediction (prob > 0.5) | `G.Must(G.Gt(prob, G.NewConstant(0.5), false))` |

```mermaid
graph TD
    subgraph "Logistic Regression Graph"
        x["x: input features"] --> mult["Multiply"]
        w["w: weights"] --> mult
        mult --> add["Add"]
        b["b: bias"] --> add
        add --> sigmoid["Sigmoid"]
        sigmoid --> gt["Greater Than"]
        const["Constant(0.5)"] --> gt
        sigmoid --> |"prob"| output1["Probability Output"]
        gt --> |"pred"| output2["Binary Prediction"]
    end
```

Sources: [examples/logisticregression/main.go:77-98]()

### 3. Loss Function Definition

The loss function is binary cross-entropy with L2 regularization to prevent overfitting.

```mermaid
graph TD
    subgraph "Loss Function Components"
        prob["prob"] --> logProb["Log(prob)"]
        y["y: labels"] --> neg["Negate"]
        neg --> hadamard1["Hadamard Product"]
        logProb --> hadamard1
        
        one["Constant(1)"] --> sub1["Subtract"]
        y --> sub1
        oneMinusY["1-y"] --> hadamard2["Hadamard Product"]
        
        prob --> sub2["Subtract"]
        one --> sub2
        oneMinusProb["1-prob"] --> log["Log"]
        log --> hadamard2
        
        hadamard1 --> sub3["Subtract"]
        hadamard2 --> sub3
        sub3 --> mean["Mean"]
        mean --> |"loss"| add["Add"]
        
        w["w: weights"] --> square["Square"]
        square --> sum["Sum"]
        l2reg["l2reg: 0.01"] --> mult["Multiply"]
        sum --> mult
        mult --> |"regTerm"| add
        
        add --> |"cost"| cost["Final Cost"]
    end
```

Sources: [examples/logisticregression/main.go:105-127]()

### 4. Gradient Computation and Optimization

Gradients are computed using automatic differentiation and parameters are updated using gradient descent.

```mermaid
flowchart LR
    subgraph "Gradient Descent Optimization"
        cost["cost function"] --> grad["G.Grad()"]
        grad --> |"dcost/dw"| dw["gradient w.r.t w"]
        grad --> |"dcost/db"| db["gradient w.r.t b"]
        
        dw --> mulw["Multiply"]
        lr["learnRate: 0.1"] --> mulw
        mulw --> subw["Subtract"]
        w["w"] --> subw
        subw --> wUpd["Updated w"]
        
        db --> mulb["Multiply"]
        lr --> mulb
        mulb --> subb["Subtract"]
        b["b"] --> subb
        subb --> bUpd["Updated b"]
    end
```

Sources: [examples/logisticregression/main.go:129-142]()

### 5. Execution with TapeMachine

The computational graph is executed using Gorgonia's TapeMachine, which efficiently runs the operations in the correct order.

```mermaid
sequenceDiagram
    participant Program as "Compiled Program"
    participant Machine as "TapeMachine"
    participant Model as "Model Parameters"
    participant Data as "Training Data"
    
    Program->>Machine: Initialize machine with program
    loop Training Iterations
        Machine->>Machine: Reset machine state
        Data->>Machine: Provide x and y values
        Machine->>Machine: RunAll()
        Machine->>Model: Update w and b parameters
    end
    Program->>Machine: Create prediction program
    Data->>Machine: Provide x for prediction
    Machine->>Machine: RunAll()
    Machine-->>Data: Return predictions
```

Sources: [examples/logisticregression/main.go:147-214]()

## Detailed Implementation Guide

### Setting Up the Graph

The first step is to create a new computational graph and define all the necessary nodes:

1. Create input nodes for features, labels, weights, and bias
2. Define the model prediction operations
3. Set up the loss function and regularization

Sources: [examples/logisticregression/main.go:74-127]()

### Computing Gradients

Gorgonia makes it easy to compute gradients through automatic differentiation:

```
// calculate gradient by backpropagation
grads, err := G.Grad(cost, w, b)
```

This calculates the gradients of the cost function with respect to the weights and bias. These gradients are then used to update the parameters during training.

Sources: [examples/logisticregression/main.go:129-135]()

### Parameter Updates

Parameter updates are performed using gradient descent with a fixed learning rate:

```
learnRate := G.NewConstant(0.1)
gwlr := G.Must(G.Mul(learnRate, grads[0]))
wUpd := G.Must(G.Sub(w, gwlr))
gblr := G.Must(G.Mul(learnRate, grads[1]))
bUpd := G.Must(G.Sub(b, gblr))
```

These operations create nodes that, when executed, perform the parameter updates.

Sources: [examples/logisticregression/main.go:138-142]()

### Compiling and Executing the Graph

Gorgonia compiles the graph into a program of instructions that can be executed by a TapeMachine:

```
prog, locMap, err := G.CompileFunction(g, G.Nodes{x, y}, G.Nodes{wUpd, bUpd, readNode})
machine := G.NewTapeMachine(g, G.WithPrecompiled(prog, locMap))
```

The TapeMachine then executes the program for each training iteration.

Sources: [examples/logisticregression/main.go:151-166]()

### Training Loop

The training process involves repeatedly executing the graph and updating the parameters:

```
for i := 0; i < trainIter; i++ {
    machine.Reset()
    machine.Let(x, xT)
    machine.Let(y, yT)
    handleError(machine.RunAll())
    machine.Set(w, wUpd)
    machine.Set(b, bUpd)
    
    accuracy := accuracy(y.Value(), predicted)
    fmt.Printf("Interation #%v, Training accuracy: %#v\n", i, accuracy)
}
```

Sources: [examples/logisticregression/main.go:179-196]()

### Making Predictions

Once the model is trained, you can create a separate program for making predictions:

```
prog, locMap, err = G.CompileFunction(g, G.Nodes{x}, G.Nodes{pred})
machine = G.NewTapeMachine(g, G.WithPrecompiled(prog, locMap))

machine.Let(w, wT)
machine.Let(b, 0.0)
machine.Let(x, xT)
handleError(machine.RunAll())
```

This demonstrates how to use the trained parameters to make predictions on new data.

Sources: [examples/logisticregression/main.go:203-213]()

## Performance Considerations

- The training process can be profiled using Go's built-in profiling tools.
- The learning rate should be carefully chosen—too high can lead to divergence, too low can lead to slow convergence.
- L2 regularization helps prevent overfitting, especially with high-dimensional feature spaces.

Sources: [examples/logisticregression/main.go:168-175]()

## Summary

Implementing logistic regression in Gorgonia involves building a computational graph that represents the model, loss function, and parameter updates. The graph is then compiled into a program and executed using a TapeMachine. This approach allows for efficient computation and automatic differentiation, making it easy to implement and train logistic regression models.

For more complex models and neural networks, the same basic workflow can be extended by adding more layers and operations to the computational graph.

---

# Page: Convolutional Neural Networks

# Convolutional Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_iop_test.go](example_iop_test.go)
- [example_linearregression_test.go](example_linearregression_test.go)
- [examples/convnet/main.go](examples/convnet/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [nn.go](nn.go)
- [nn_amd64_test.go](nn_amd64_test.go)
- [nn_arm64_test.go](nn_arm64_test.go)
- [nn_test.go](nn_test.go)
- [op.go](op.go)
- [op_nn.go](op_nn.go)

</details>



This document explains how to implement Convolutional Neural Networks (CNNs) in Gorgonia. It covers the core operations needed for CNNs, how to build and train CNN models, and provides practical examples. For information about general neural network operations, see [Neural Network Operations](#2.3).

## Introduction to CNNs in Gorgonia

Convolutional Neural Networks are specialized neural networks primarily used for image processing tasks. In Gorgonia, CNNs are implemented using a series of tensor operations that create a computational graph representing the network architecture.

Gorgonia provides several core operations needed to build CNNs:
- Convolution operations via `Conv2d` and `Conv1d`
- Pooling operations via `MaxPool2D` and `MaxPool1D`
- Activation functions like `Rectify` (ReLU)
- Supporting operations like `Im2Col` and `Col2im` for efficient convolution implementations

Sources: [nn.go:165-201]()/[nn.go:312-314]()

## CNN Architecture in Gorgonia

Diagram: CNN Architecture in Gorgonia

```mermaid
flowchart LR
    subgraph "Input"
        input["Input Tensor (BCHW Format)"]
    end

    subgraph "Convolutional Layers"
        conv1["Conv2d Operation"]
        act1["Rectify (ReLU)"]
        pool1["MaxPool2D"]
        
        conv2["Conv2d Operation"]
        act2["Rectify (ReLU)"]
        pool2["MaxPool2D"]
    end

    subgraph "Fully Connected Layers"
        reshape["Reshape"]
        fc1["Matrix Multiplication"]
        act3["Rectify (ReLU)"]
        fc2["Matrix Multiplication"]
        softmax["SoftMax"]
    end

    input --> conv1
    conv1 --> act1
    act1 --> pool1
    pool1 --> conv2
    conv2 --> act2
    act2 --> pool2
    pool2 --> reshape
    reshape --> fc1
    fc1 --> act3
    act3 --> fc2
    fc2 --> softmax
```

Sources: [examples/convnet/main.go:82-159]()/[nn.go:201-305]()

## Core CNN Operations

### Convolution Operation

Convolution is the fundamental operation in CNNs, applying filters to input data to extract features. Gorgonia implements 2D convolution through the `Conv2d` function:

```go
func Conv2d(im, filter *Node, kernelShape tensor.Shape, pad, stride, dilation []int) (retVal *Node, err error)
```

Parameters:
- `im`: Input tensor with shape (batch, channels, height, width) - BCHW format
- `filter`: Filter tensor with shape (batch, channels, height, width)
- `kernelShape`: Shape of the convolution kernel
- `pad`: Padding values
- `stride`: Stride values
- `dilation`: Dilation values

The convolution operation in Gorgonia uses the `Im2Col` approach, which transforms the input into columns, performs a matrix multiplication, and then reshapes the result.

Diagram: Convolution Operation Flow

```mermaid
flowchart TD
    A["Input Tensor (BCHW)"] --> B["Im2Col Operation"]
    B --> C["2D Matrix"]
    D["Filter Tensor"] --> E["Reshape to 2D"]
    E --> F["Matrix Multiplication"]
    C --> F
    F --> G["Reshape Result"]
    G --> H["Transpose"]
    H --> I["Output Tensor (BCHW)"]

    subgraph "im2colOp"
        B
    end

    subgraph "linAlgBinOp (MatMul)"
        F
    end
```

Sources: [nn.go:201-305]()/[op_nn.go:161-445]()

### Pooling Operation

Pooling reduces the spatial dimensions of the data, making the network more computationally efficient. Gorgonia provides the `MaxPool2D` function:

```go
func MaxPool2D(x *Node, kernel tensor.Shape, pad, stride []int) (*Node, error)
```

Parameters:
- `x`: Input tensor (BCHW format)
- `kernel`: Kernel shape for pooling
- `pad`: Padding values 
- `stride`: Stride values

`MaxPool2D` selects the maximum value from each kernel region, effectively downsampling the input.

Sources: [nn.go:312-375]()/[op_nn.go:645-956]()

### Image-to-Column Operation

The `Im2Col` function is a crucial underlying operation for efficient convolution:

```go
func Im2Col(n *Node, kernel, pad, stride, dilation tensor.Shape) (retVal *Node, err error)
```

This function transforms a 4D tensor into a 2D matrix by extracting patches from the input tensor, making the convolution operation more efficient.

Sources: [nn.go:165-199]()/[op_nn.go:161-444]()

## Implementing a CNN in Gorgonia

Creating a CNN in Gorgonia involves defining the network architecture, initializing weights, and implementing the forward pass.

### Network Structure Definition

Here's how to define a simple CNN architecture:

```go
type convnet struct {
    g                  *G.ExprGraph
    w0, w1, w2, w3, w4 *G.Node // weights for each layer
    d0, d1, d2, d3     float64 // dropout probabilities
    out                *G.Node
}
```

### Forward Pass Implementation

The forward pass connects all the operations to form the computational graph:

```mermaid
flowchart TD
    X["Input Tensor (x)"] --> C0["Convolution (c0)"]
    C0 --> A0["ReLU Activation (a0)"]
    A0 --> P0["MaxPooling (p0)"]
    P0 --> L0["Dropout (l0)"]
    
    L0 --> C1["Convolution (c1)"]
    C1 --> A1["ReLU Activation (a1)"]
    A1 --> P1["MaxPooling (p1)"]
    P1 --> L1["Dropout (l1)"]
    
    L1 --> C2["Convolution (c2)"]
    C2 --> A2["ReLU Activation (a2)"]
    A2 --> P2["MaxPooling (p2)"]
    P2 --> R2["Reshape (r2)"]
    R2 --> L2["Dropout (l2)"]
    
    L2 --> FC["Fully Connected (fc)"]
    FC --> A3["ReLU Activation (a3)"]
    A3 --> L3["Dropout (l3)"]
    
    L3 --> OUT["Output (SoftMax)"]
```

Sources: [examples/convnet/main.go:83-159]()

## Training a CNN

Training a CNN in Gorgonia involves:

1. Defining the loss function
2. Computing gradients
3. Updating parameters using an optimizer
4. Iterating over batches of data

### Data Preparation

For CNNs working with image data, you'll need to reshape your data into BCHW format:

```go
// Reshaping data to BCHW format (batches, channels, height, width)
if err := inputs.Reshape(numExamples, 1, 28, 28); err != nil {
    log.Fatal(err)
}
```

### Training Loop

The training process involves iterating over batches, calculating losses, and updating parameters:

```mermaid
flowchart TD
    A["Prepare Batch"] --> B["Forward Pass"]
    B --> C["Compute Loss"]
    C --> D["Compute Gradients"]
    D --> E["Update Parameters"]
    E --> F["Reset VM"]
    F --> |"Next Batch"| A
```

Sources: [examples/convnet/main.go:257-297]()

## Example: MNIST Classification with CNN

The following table summarizes the CNN architecture used in the MNIST example:

| Layer | Type | Configuration | Output Shape |
|-------|------|--------------|-------------|
| Input | - | - | (batch, 1, 28, 28) |
| Layer 0 | Conv2D | kernel=(3,3), stride=(1,1), padding=(1,1) | (batch, 32, 28, 28) |
|  | ReLU | - | (batch, 32, 28, 28) |
|  | MaxPool2D | kernel=(2,2), stride=(2,2) | (batch, 32, 14, 14) |
|  | Dropout | rate=0.2 | (batch, 32, 14, 14) |
| Layer 1 | Conv2D | kernel=(3,3), stride=(1,1), padding=(1,1) | (batch, 64, 14, 14) |
|  | ReLU | - | (batch, 64, 14, 14) |
|  | MaxPool2D | kernel=(2,2), stride=(2,2) | (batch, 64, 7, 7) |
|  | Dropout | rate=0.2 | (batch, 64, 7, 7) |
| Layer 2 | Conv2D | kernel=(3,3), stride=(1,1), padding=(1,1) | (batch, 128, 7, 7) |
|  | ReLU | - | (batch, 128, 7, 7) |
|  | MaxPool2D | kernel=(2,2), stride=(2,2) | (batch, 128, 3, 3) |
|  | Reshape | - | (batch, 1152) |
|  | Dropout | rate=0.2 | (batch, 1152) |
| Layer 3 | FullyConnected | - | (batch, 625) |
|  | ReLU | - | (batch, 625) |
|  | Dropout | rate=0.55 | (batch, 625) |
| Output | FullyConnected | - | (batch, 10) |
|  | SoftMax | - | (batch, 10) |

Sources: [examples/convnet/main.go:49-76]()/[examples/convnet/main.go:83-159]()

## Implementation Details

### Convolution Operation Implementation

The `Conv2d` function in Gorgonia follows these steps:

1. Verify input and filter shapes
2. Apply the `Im2Col` operation to transform the input
3. Reshape the filter
4. Perform matrix multiplication between the transformed input and reshaped filter
5. Reshape and transpose the result to get the output

The underlying `im2colOp` is a key optimization that makes convolution operations efficient by converting the convolution operation into a matrix multiplication.

Sources: [nn.go:201-305]()/[op_nn.go:161-212]()

### MaxPooling Implementation

The `MaxPool2D` function works by:

1. Verifying input shape
2. Creating a new `maxPoolOp` with appropriate parameters
3. Applying the operation to the input tensor
4. The operation finds the maximum value within each kernel region

The implementation maintains a mask to track which input value was selected as the maximum, which is crucial for backpropagation.

Sources: [nn.go:312-375]()/[op_nn.go:645-956]()

## Best Practices for CNNs in Gorgonia

1. **Data Formatting**: Always ensure input data is in BCHW (batch, channels, height, width) format.

2. **Memory Efficiency**: Be mindful of tensor operations that may consume significant memory, especially with large images.

3. **Batch Processing**: Use appropriate batch sizes to balance between memory usage and training efficiency.

4. **GPU Acceleration**: For larger models, consider using CUDA support through `CUDAConv2D` instead of `Conv2d`.

Sources: [nn.go:201-206]()/[examples/convnet/main.go:193-197]()

## Conclusion

Convolutional Neural Networks in Gorgonia are implemented using tensor operations organized in a computational graph. The library provides all the necessary operations for building and training CNNs, from basic convolutions and pooling to training utilities.

By using the operations described in this document, you can implement various CNN architectures for image classification, object detection, and other computer vision tasks.

---

# Page: Recurrent Neural Networks

# Recurrent Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/charRNN/corpus.go](examples/charRNN/corpus.go)
- [examples/charRNN/main.go](examples/charRNN/main.go)
- [examples/charRNN/model.go](examples/charRNN/model.go)
- [examples/charRNN/util.go](examples/charRNN/util.go)
- [examples/charRNN/vocab.go](examples/charRNN/vocab.go)
- [operatorPointwise_binary_const.go](operatorPointwise_binary_const.go)
- [perf.go](perf.go)

</details>



This document covers the implementation and usage of recurrent neural networks (RNNs) in Gorgonia, with a focus on the LSTM (Long Short-Term Memory) variant. It explains the core components, architecture, and provides a walkthrough of the character-level RNN example included in the codebase. For information about Convolutional Neural Networks, see [Convolutional Neural Networks](#5.2).

## RNN Fundamentals in Gorgonia

Recurrent Neural Networks are a class of neural networks designed to handle sequential data by maintaining internal state (memory) that can persist information across time steps. Unlike feedforward networks, RNNs have connections that form cycles, allowing information to flow from one step to the next.

In Gorgonia, RNNs are implemented using the computational graph system, where nodes represent operations and tensors, and edges represent the flow of data. The graph is then executed using one of Gorgonia's execution engines.

```mermaid
flowchart LR
    subgraph "RNN Architecture"
        Input["Input Sequence"] --> Embed["Embedding Layer"]
        Embed --> RNN["Recurrent Layer"]
        RNN -->|"Hidden State"| RNN
        RNN --> Output["Output Layer"]
    end
```

Sources: [examples/charRNN/model.go:36-52](), [examples/charRNN/model.go:180-194]()

## LSTM Implementation

Long Short-Term Memory (LSTM) networks are a specialized RNN variant designed to address the vanishing gradient problem, enabling the learning of long-term dependencies. The LSTM implementation in Gorgonia consists of four main gates: input gate, forget gate, output gate, and cell gate.

```mermaid
flowchart TD
    subgraph "LSTM Cell Structure"
        X["Input Vector"] --> InputGate["Input Gate"]
        X --> ForgetGate["Forget Gate"]
        X --> OutputGate["Output Gate"]
        X --> CellWrite["Cell Write"]
        
        PrevH["Previous Hidden State"] --> InputGate
        PrevH --> ForgetGate
        PrevH --> OutputGate
        PrevH --> CellWrite
        
        PrevC["Previous Cell State"] --> ForgetOp["×"]
        
        InputGate --> InputOp["×"]
        CellWrite --> InputOp
        
        ForgetGate --> ForgetOp
        
        ForgetOp --> CellAddOp["+"]
        InputOp --> CellAddOp
        
        CellAddOp --> NewC["New Cell State"]
        NewC --> TanhC["tanh"]
        
        TanhC --> HiddenOp["×"]
        OutputGate --> HiddenOp
        
        HiddenOp --> NewH["New Hidden State"]
    end
```

Sources: [examples/charRNN/model.go:54-72](), [examples/charRNN/model.go:74-102]()

The LSTM layer is defined as a struct with weight matrices and bias vectors for each gate:

```mermaid
classDiagram
    class lstm {
        +wix *Node
        +wih *Node
        +bias_i *Node
        +wfx *Node
        +wfh *Node
        +bias_f *Node
        +wox *Node
        +woh *Node
        +bias_o *Node
        +wcx *Node
        +wch *Node
        +bias_c *Node
        +fwd(inputVector, prevHidden, prevCell *Node) (hidden, cell *Node)
    }
```

Sources: [examples/charRNN/model.go:36-52]()

The forward pass through the LSTM cell is implemented in the `fwd` method, which computes the activation of each gate and updates the cell and hidden states:

1. Input gate: Controls which values are updated in the cell state
2. Forget gate: Controls which values from the previous cell state to keep
3. Output gate: Controls which parts of the cell state to output
4. Cell write: New candidate values to be added to the cell state

The implementation uses element-wise operations (such as HadamardProd) and activation functions (Sigmoid, Tanh) available in Gorgonia.

Sources: [examples/charRNN/model.go:74-102]()

## Character-Level RNN Example

The repository includes a complete example of a character-level RNN for text generation in the `examples/charRNN` directory. This example demonstrates how to build, train, and use an LSTM network for generating text character by character.

### Model Architecture

The character-level RNN model consists of:

1. An embedding layer that converts character indices to dense vectors
2. One or more LSTM layers
3. A decoder (output) layer that maps LSTM outputs to character probabilities

```mermaid
flowchart LR
    subgraph "CharRNN Architecture"
        Input["Character Index"] --> Embedding["Embedding Layer"]
        Embedding --> LSTM1["LSTM Layer 1"]
        LSTM1 --> LSTM2["LSTM Layer 2 (optional)"]
        LSTM2 --> Decoder["Decoder Layer"]
        Decoder --> Softmax["Softmax"]
        Softmax --> Output["Character Probabilities"]
    end
```

Sources: [examples/charRNN/model.go:104-177](), [examples/charRNN/model.go:180-229]()

The model is created using `NewLSTMModel` function, which initializes the weights and biases for each layer:

```mermaid
classDiagram
    class model {
        +ls []*layer
        +whd Value
        +bias_d Value
        +embedding Value
        +inputSize int
        +embeddingSize int
        +outputSize int
        +hiddenSizes []int
    }
    
    class charRNN {
        +model *model
        +g *ExprGraph
        +ls []*lstm
        +whd *Node
        +bias_d *Node
        +embedding *Node
        +inputVector *Node
        +prevHiddens Nodes
        +prevCells Nodes
        +fwd(srcIndex int, prev *lstmOut) (*lstmOut, error)
        +costFn(sentence string) (cost, perplexity *Node, n int, err error)
        +predict()
    }
```

Sources: [examples/charRNN/model.go:104-177](), [examples/charRNN/model.go:180-229]()

### Training Process

The training process involves:

1. Creating the computational graph for the forward and backward passes
2. Computing the loss (negative log-likelihood) and perplexity
3. Updating the model parameters using the RMSProp optimizer

```mermaid
flowchart TD
    subgraph "Training Process"
        Init["Initialize Model"] --> SelectSentence["Select Random Sentence"]
        SelectSentence --> BuildGraph["Build Computational Graph"]
        BuildGraph --> ForwardPass["Forward Pass"]
        ForwardPass --> ComputeLoss["Compute Loss and Perplexity"]
        ComputeLoss --> BackwardPass["Backward Pass"]
        BackwardPass --> UpdateParams["Update Parameters"]
        UpdateParams --> NextIter["Next Iteration"]
        NextIter -->|"Repeat"| SelectSentence
    end
```

Sources: [examples/charRNN/model.go:301-349](), [examples/charRNN/main.go:88-111](), [examples/charRNN/model.go:445-502]()

The cost function is calculated as the negative log-likelihood of predicting the next character given the current one:

```
cost = -sum(log(P(character_t+1 | character_t)))
```

Perplexity, a common metric for evaluating language models, is also computed:

```
perplexity = 2^(-(1/N) * sum(log2(P(character_t+1 | character_t))))
```

where N is the length of the sentence.

Sources: [examples/charRNN/model.go:301-349]()

### Text Generation

The model can generate text by sampling from the predicted probability distribution of the next character:

1. Start with an initial character (or empty input)
2. Feed it into the model to get probabilities for the next character
3. Sample a character from this distribution
4. Feed the sampled character back as input
5. Repeat steps 2-4 until an end token is generated or maximum length is reached

Two sampling methods are implemented:
- `sample`: Samples according to the probability distribution
- `maxSample`: Takes the character with the highest probability (argmax)

Sources: [examples/charRNN/model.go:351-443](), [examples/charRNN/util.go:8-32]()

## Implementation Details

### Vocabulary Handling

The vocabulary system manages the mapping between characters and their indices:

1. Special tokens START (0x02) and END (0x03) are added to the vocabulary
2. Characters that appear more frequently than a threshold are included
3. Each character is assigned a unique index

This mapping enables converting between text and indices that the neural network can process.

Sources: [examples/charRNN/vocab.go:1-51]()

### Memory Management

Gorgonia implements pooling mechanisms to efficiently manage memory and object allocation. The CharRNN example uses these mechanisms to clean up resources when they're no longer needed:

```mermaid
flowchart LR
    subgraph "Memory Management"
        Create["Create Objects"] --> Use["Use in Computation"]
        Use --> Return["Return to Pool"]
        Return -->|"Reuse"| Create
    end
```

Sources: [perf.go:10-150](), [examples/charRNN/model.go:438-443]()

## Best Practices for RNNs in Gorgonia

When implementing recurrent neural networks in Gorgonia, consider the following best practices:

1. **Memory management**: Use resource pooling where possible to avoid excessive memory allocation
2. **Graph cleanup**: Unbind nodes that are no longer needed with `UnbindAllNonInputs` or `ReturnNode`
3. **Subgraph execution**: For inference, extract only the relevant part of the graph using `SubgraphRoots`
4. **Resource handling**: Properly close execution machines with `defer machine.Close()`

### Performance Considerations

| Consideration | Description |
|---------------|-------------|
| Batch size | Larger batches can improve throughput but require more memory |
| Sequence length | Longer sequences increase memory usage and may slow convergence |
| Hidden size | Larger hidden dimensions increase model capacity but also computational cost |
| Number of layers | More layers increase representational power but require more memory and computation |
| Graph compilation | Using TapeMachine instead of LispMachine may improve performance for fixed graphs |

Sources: [examples/charRNN/model.go:445-502](), [examples/charRNN/model.go:351-443]()

## Example Usage

The character-level RNN example demonstrates a complete pipeline from data preparation to model training and text generation. The main components include:

1. **Model definition**: Setting up the LSTM architecture
2. **Vocabulary**: Mapping characters to indices and vice versa
3. **Training loop**: Computing gradients and updating parameters
4. **Text generation**: Sampling characters to generate new text

The training loop executed in the `run` function handles the core training process, including forward and backward passes, parameter updates, and performance metrics calculation.

Sources: [examples/charRNN/main.go:88-111](), [examples/charRNN/model.go:445-502]()

By following this example and the best practices outlined above, you can implement effective recurrent neural networks in Gorgonia for a variety of sequence modeling tasks.