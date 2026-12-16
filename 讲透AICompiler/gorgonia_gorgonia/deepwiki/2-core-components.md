<!-- source: DeepWiki mcp.deepwiki.com · repo gorgonia/gorgonia · page 2 Core Components · fetched 2026-11-17 -->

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

