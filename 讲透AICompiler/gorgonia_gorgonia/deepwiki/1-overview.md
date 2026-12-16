<!-- source: DeepWiki mcp.deepwiki.com · repo gorgonia/gorgonia · page 1 Overview · fetched 2026-11-17 -->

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

