<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/torchdynamo · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [torchdynamo/__init__.py](torchdynamo/__init__.py)

</details>



TorchDynamo is a Python-level Just-In-Time (JIT) compiler designed to accelerate unmodified PyTorch programs. It works by dynamically rewriting Python bytecode to extract PyTorch operations into an intermediate representation, which can then be optimized and compiled using specialized backends.

For detailed information about TorchDynamo's architecture and components, see [Architecture](#1.1). For guidance on using TorchDynamo through the PyTorch API, see [Integration with PyTorch](#1.2).

## Current Status and Location

TorchDynamo has been integrated into the PyTorch core library. The original standalone package is now a compatibility layer that redirects to the implementation within PyTorch:

- The actual implementation resides in `torch._dynamo` within the PyTorch codebase
- The primary user interface is `torch.compiler`
- TorchInductor (a primary backend) has similarly moved to `torch._inductor`

**TorchDynamo Integration with PyTorch**

```mermaid
graph TD
    UserCode["User Code"] --> TorchCompiler["torch.compiler"]
    UserCode -.legacy use.-> TorchDynamoShim["torchdynamo Package"]
    
    subgraph "PyTorch Framework"
        TorchCompiler --> TorchDynamo["torch._dynamo"]
        TorchCompiler --> TorchInductor["torch._inductor"]
        TorchDynamo --> TorchInductor
    end
    
    TorchDynamoShim -->|"redirects to"| TorchDynamo
```

Sources: [README.md:1-14]()

## How TorchDynamo Works

TorchDynamo accelerates PyTorch programs through a multi-stage compilation pipeline:

**TorchDynamo Compilation Pipeline**

```mermaid
flowchart TD
    PyCode["PyTorch Code"] --> FrameEval["Frame Evaluation API Hook"]
    FrameEval --> BytecodeRW["Bytecode Rewriting"]
    BytecodeRW --> FXExtract["FX Graph Extraction"]
    FXExtract --> BackendComp["Backend Compilation"]
    BackendComp --> Inductor["TorchInductor"]
    BackendComp --> OtherBackends["Other Backends"]
    Inductor --> OptCode["Optimized Code"]
    OtherBackends --> OptCode
    OptCode --> Execution["Execution"]
```

1. **Frame Evaluation Hook**: Intercepts Python function execution using CPython's frame evaluation API
2. **Bytecode Rewriting**: Transforms Python bytecode to identify PyTorch operations
3. **FX Graph Extraction**: Converts identified operations into PyTorch's FX Graph format
4. **Backend Compilation**: Optimizes the FX Graph using specialized compiler backends
5. **Execution**: Runs the optimized code with guards to ensure correctness

Sources: [Derived from system diagrams]

## Core Components

Based on the module structure, TorchDynamo comprises several key components:

| Component | Purpose |
|-----------|---------|
| Bytecode Analysis & Transformation | Processes Python bytecode to identify optimizable regions |
| Symbolic Conversion | Translates Python operations to symbolic representations |
| Frame Conversion & Evaluation | Manages the interception and execution of Python frames |
| Guards | Ensures compiled code is only used when assumptions remain valid |
| Output Graph Generation | Creates optimized computation graphs |

**Core Components Relationship**

```mermaid
graph TD
    BytecodeAnalysis["bytecode_analysis"] --> BytecodeTransformation["bytecode_transformation"]
    BytecodeTransformation --> SymbolicConvert["symbolic_convert"]
    SymbolicConvert --> ConvertFrame["convert_frame"]
    ConvertFrame --> EvalFrame["eval_frame"]
    EvalFrame --> OutputGraph["output_graph"]
    Guards["guards"] --> MutationGuard["mutation_guard"]
```

Sources: [torchdynamo/__init__.py:15-41]()

## Compatibility Layer

The original `torchdynamo` package now functions as a compatibility layer that redirects imports to `torch._dynamo`. This redirection is implemented through a module system in the package's `__init__.py` file.

**Module Redirection System**

```mermaid
graph TD
    ImportStatement["import torchdynamo"] --> InitPy["__init__.py"]
    InitPy --> PopulateFunction["_populate() function"]
    PopulateFunction --> ModuleRedirection["Module Redirection"]
    ModuleRedirection -->|"imports from"| TorchDynamo["torch._dynamo"]
    
    subgraph "Redirected Modules"
        M1["allowed_functions"]
        M2["bytecode_analysis"]
        M3["convert_frame"]
        M4["eval_frame"]
        M5["guards"]
        M6["...and others"]
    end
    
    ModuleRedirection --> M1
    ModuleRedirection --> M2
    ModuleRedirection --> M3
    ModuleRedirection --> M4
    ModuleRedirection --> M5
    ModuleRedirection --> M6
```

The compatibility layer redirects imports for various modules including `allowed_functions`, `bytecode_analysis`, `convert_frame`, `eval_frame`, `guards`, and many others to maintain backward compatibility with code that used the original package directly.

Sources: [torchdynamo/__init__.py:1-55]()

## Documentation

For comprehensive documentation on using TorchDynamo via the `torch.compiler` interface, refer to the PyTorch documentation at: https://pytorch.org/docs/stable/torch.compiler.html

Sources: [README.md:9]()

---

