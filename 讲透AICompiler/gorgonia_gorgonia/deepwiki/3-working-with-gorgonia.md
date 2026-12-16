<!-- source: DeepWiki mcp.deepwiki.com · repo gorgonia/gorgonia · page 3 Working with Gorgonia · fetched 2026-11-17 -->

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

