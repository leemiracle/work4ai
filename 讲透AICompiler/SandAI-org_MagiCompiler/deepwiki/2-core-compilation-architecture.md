<!-- source: DeepWiki mcp.deepwiki.com · repo SandAI-org/MagiCompiler · page 2 Core Compilation Architecture · fetched 2026-11-17 -->

# Core Compilation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [magi_compiler/magi_backend/magi_backend.py](magi_compiler/magi_backend/magi_backend.py)
- [magi_compiler/magi_backend/magi_compiler_base.py](magi_compiler/magi_backend/magi_compiler_base.py)

</details>



MagiCompiler acts as a "Compiler as Manager," orchestrating the full lifecycle of model execution beyond simple kernel fusion. It leverages `torch.compile` and TorchDynamo to capture computation graphs, then applies custom partitioning, optimization passes, and backend codegen to maximize performance for Transformer-like architectures.

## High-Level Orchestration Flow

The compilation process is triggered by the `@magi_compile` decorator. When a decorated function or module is called, MagiCompiler manages the transition from standard Python execution to a compiled, optimized runtime.

### 1. Decoration and State Management
The `@magi_compile` decorator initializes a `MagiCompileState` object [magi_compiler/magi_backend/magi_compiler_base.py:73-80](). This state object manages the lazy initialization of the `torch.compile` wrapper and handles both Just-In-Time (JIT) and Ahead-Of-Time (AOT) compilation paths. It also captures the original bytecode to support advanced introspection via `magi_depyf`.

For details, see [Compilation Orchestration and State Management](#2.1).

### 2. Graph Capture (TorchDynamo)
MagiCompiler utilizes TorchDynamo with `fullgraph=True` [magi_compiler/magi_backend/magi_compiler_base.py:145-147]() to trace the Python code into an FX Graph. This ensures the largest possible scope for optimization. During this phase, MagiCompiler isolates Dynamo configurations to prevent global state leakage.

### 3. Graph Transformation and Partitioning
Once the FX graph is captured, it passes through the `FullGraphPassManager` [magi_compiler/magi_backend/magi_backend.py:36](). The graph is then partitioned into subgraphs based on defined boundaries (e.g., custom operators or specific layers). This partitioning allows for:
*   **Selective Recomputation**: Saving compute-bound ops and recomputing memory-bound ones.
*   **Piecewise Compilation**: Compiling individual subgraphs independently to improve cache hits and manage memory.

For details, see [Graph Transformation Passes](#2.3).

### 4. Backend Codegen and Piecewise Compilation
The `CompilerManager` [magi_compiler/magi_backend/magi_backend.py:78-85]() coordinates the `PiecewiseBackend`. Each subgraph is processed by a `CompilerInterface` (typically `InductorStandaloneAdaptor`) [magi_compiler/magi_backend/magi_backend.py:66-71](). This stage generates the final executable kernels and manages a persistent disk cache to skip compilation in subsequent runs.

For details, see [Magi Backend and Piecewise Compilation](#2.2).

### 5. Custom Operator Integration
Custom kernels registered via `@magi_register_custom_op` are treated as first-class citizens in the pipeline. They can act as subgraph boundaries [magi_compiler/magi_backend/partition_rules.py:43-45]() and influence how the graph is split and optimized.

For details, see [Custom Operator Registration](#2.4).

---

## Architecture Diagrams

### Compilation Lifecycle
The following diagram illustrates the flow from a decorated user function to the final execution of compiled artifacts.

**Title: MagiCompiler Compilation Pipeline**
```mermaid
graph TD
    UserCode["@magi_compile User Function"] --> MCS["MagiCompileState (magi_compiler_base.py)"]
    MCS --> Dynamo["TorchDynamo Tracing (fullgraph=True)"]
    Dynamo --> FGPM["FullGraphPassManager (passes/)"]
    FGPM --> Partitioner["PiecewiseBackend Partitioning (piecewise_backend.py)"]
    
    subgraph "Piecewise Compilation"
        Partitioner --> SG1["Subgraph 1"]
        Partitioner --> SG2["Subgraph 2"]
        SG1 --> Inductor["InductorStandaloneAdaptor (piecewise_compiler.py)"]
        SG2 --> Inductor
    end
    
    Inductor --> Cache["CompilerManager Cache (magi_backend.py)"]
    Cache --> Exec["Final Executable"]
```
Sources: [magi_compiler/magi_backend/magi_compiler_base.py:73-111](), [magi_compiler/magi_backend/magi_backend.py:78-91](), [magi_compiler/magi_backend/piecewise_backend.py:44-55]()

### System-Code Entity Mapping
This diagram bridges the conceptual compilation stages to the specific classes and files responsible for them.

**Title: Entity Mapping: Orchestration to Implementation**
```mermaid
graph LR
    subgraph "Orchestration Layer"
        api["_api.py"] -- "calls" --> MCS["MagiCompileState"]
    end

    subgraph "Backend Management"
        MCS -- "triggers" --> CM["CompilerManager (magi_backend.py)"]
        CM -- "manages" --> PB["PiecewiseBackend (piecewise_backend.py)"]
    end

    subgraph "Codegen & Artifacts"
        PB -- "uses" --> ISA["InductorStandaloneAdaptor"]
        ISA -- "produces" --> MSF["MagiSerializableFunction (compile_artifacts.py)"]
    end
```
Sources: [magi_compiler/magi_backend/magi_backend.py:78-85](), [magi_compiler/magi_backend/magi_compiler_base.py:82-111](), [magi_compiler/magi_backend/piecewise_compiler.py:76-85]()

---

## Key Components Table

| Component | Responsibility | Primary File |
| :--- | :--- | :--- |
| `MagiCompileState` | Holds compilation state, handles JIT/AOT logic, and stores bytecode. | [magi_compiler/magi_backend/magi_compiler_base.py:73-80]() |
| `CompilerManager` | Manages the global compilation cache and artifact loading. | [magi_compiler/magi_backend/magi_backend.py:78-85]() |
| `PiecewiseBackend` | Splits the FX graph into subgraphs and orchestrates their compilation. | [magi_compiler/magi_backend/piecewise_backend.py:44-55]() |
| `FullGraphPassManager` | Executes optimization passes on the entire captured FX graph. | [magi_compiler/passes/pass_manager.py:27-35]() |
| `InductorStandaloneAdaptor` | Interface for calling Torch Inductor's standalone compilation. | [magi_compiler/magi_backend/piecewise_compiler.py:76-85]() |

Sources: [magi_compiler/magi_backend/magi_backend.py:78-91](), [magi_compiler/magi_backend/magi_compiler_base.py:73-80](), [magi_compiler/magi_backend/piecewise_backend.py:44-55]()

---

