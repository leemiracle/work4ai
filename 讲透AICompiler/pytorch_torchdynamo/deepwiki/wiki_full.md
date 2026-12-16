# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [torchdynamo/__init__.py](torchdynamo/__init__.py)

</details>



This document provides a detailed overview of TorchDynamo's architecture, explaining its core components and how they interact to accelerate PyTorch programs. For information about integrating TorchDynamo with PyTorch, see [Integration with PyTorch](#1.2).

## System Overview

TorchDynamo is a Python-level JIT compiler designed to make unmodified PyTorch programs faster. It works by intercepting Python execution at runtime, analyzing and transforming the bytecode, extracting PyTorch operations into FX graphs, and compiling these graphs with specialized backends.

```mermaid
flowchart TD
    subgraph "TorchDynamo System"
        PythonCode["Python Code with\nPyTorch Operations"]
        FrameEval["Frame Evaluation\nAPI Hook"]
        BytecodeRewrite["Bytecode\nRewriting"]
        FXGraph["FX Graph\nExtraction"]
        Backend["Backend\nCompilation"]
        OptimizedCode["Optimized\nExecutable Code"]
        
        PythonCode --> FrameEval
        FrameEval --> BytecodeRewrite
        BytecodeRewrite --> FXGraph
        FXGraph --> Backend
        Backend --> OptimizedCode
        OptimizedCode --> Execution
    end
```

**Diagram: TorchDynamo High-Level Architecture**

Sources: [setup.py:7-14]()

## Core Components

TorchDynamo consists of several key components that work together to accelerate PyTorch code:

```mermaid
graph TD
    subgraph "TorchDynamo Core Components"
        FrameEval["eval_frame.py\nCPython Frame Eval Interface"]
        BytecodeAnalysis["bytecode_analysis.py\nAnalyzes Python Bytecode"]
        BytecodeTransform["bytecode_transformation.py\nRewrites Bytecode"]
        SymbolicConvert["symbolic_convert.py\nSymbolic Execution"]
        ConvertFrame["convert_frame.py\nFrames to Graphs"]
        Guards["guards.py\nDynamic Check Generation"]
        OutputGraph["output_graph.py\nGraph Optimization"]
        Backend["Backend Interface"]
        
        FrameEval --> BytecodeAnalysis
        BytecodeAnalysis --> BytecodeTransform
        BytecodeTransform --> SymbolicConvert
        SymbolicConvert --> ConvertFrame
        ConvertFrame --> Guards
        ConvertFrame --> OutputGraph
        OutputGraph --> Backend
    end
```

**Diagram: Core Component Relationships**

Sources: [torchdynamo/__init__.py:15-55]()

### Frame Evaluation Hook

TorchDynamo hooks into the CPython frame evaluation API (PEP 523) to intercept Python function execution before it happens. This allows it to dynamically modify the bytecode of functions containing PyTorch operations.

### Bytecode Analysis and Transformation

The bytecode analysis component examines Python bytecode to identify PyTorch operations and determine optimization opportunities. The bytecode transformation component then rewrites this bytecode to enable graph extraction.

Sources: [torchdynamo/__init__.py:17-19]()

### FX Graph Extraction

Through symbolic execution, TorchDynamo extracts sequences of PyTorch operations into FX graphs. These graphs capture the computational structure of the original code in a form that can be optimized and compiled.

Sources: [torchdynamo/__init__.py:36](), [setup.py:12-13]()

### Guards and Dynamic Checks

TorchDynamo generates guards (dynamic checks) to ensure that the assumptions made during compilation remain valid at runtime. If these assumptions are violated (e.g., due to dynamic Python behavior), TorchDynamo falls back to the original Python execution.

Sources: [torchdynamo/__init__.py:26]()

### Backend Compilation

The extracted FX graphs are compiled using various backends. TorchInductor is the primary backend, but the system supports an ensemble of different backends with autotuning capabilities.

Sources: [setup.py:13-14]()

## Compilation Pipeline

The full TorchDynamo compilation pipeline illustrates how Python code is transformed into optimized executable code:

```mermaid
flowchart TB
    PyCode["Python Code"] --> FrameEval["Frame Evaluation Hook\n(eval_frame.py)"]
    
    subgraph "Bytecode Processing"
        BytecodeAnalysis["Bytecode Analysis\n(bytecode_analysis.py)"]
        BytecodeTransform["Bytecode Transformation\n(bytecode_transformation.py)"]
    end
    
    subgraph "Graph Extraction"
        SymbolicExec["Symbolic Execution\n(symbolic_convert.py)"]
        GraphConstruction["Graph Construction\n(convert_frame.py)"]
    end
    
    subgraph "Optimization & Compilation"
        GraphOpt["Graph Optimization\n(output_graph.py)"]
        BackendCompile["Backend Compilation\n(e.g., TorchInductor)"]
    end
    
    subgraph "Runtime"
        GuardChecks["Guard Checks\n(guards.py)"]
        OptimizedExecution["Optimized Execution"]
        Fallback["Python Fallback\n(resume_execution.py)"]
    end
    
    FrameEval --> BytecodeAnalysis
    BytecodeAnalysis --> BytecodeTransform
    BytecodeTransform --> SymbolicExec
    SymbolicExec --> GraphConstruction
    GraphConstruction --> GraphOpt
    GraphOpt --> BackendCompile
    BackendCompile --> GuardChecks
    GuardChecks -->|Guards Pass| OptimizedExecution
    GuardChecks -->|Guards Fail| Fallback
```

**Diagram: TorchDynamo Compilation Pipeline**

Sources: [torchdynamo/__init__.py:15-55](), [setup.py:7-14]()

## Module Structure

TorchDynamo's implementation is divided into several module categories:

### Core Execution Modules

These modules form the backbone of TorchDynamo's execution model:

```mermaid
graph TD
    eval_frame["eval_frame.py\nMain Entry Point"] --> convert_frame["convert_frame.py\nFunction Conversion"]
    convert_frame --> symbolic_convert["symbolic_convert.py\nSymbolic Execution"]
    symbolic_convert --> bytecode_transformation["bytecode_transformation.py\nBytecode Rewriting"]
    bytecode_transformation --> bytecode_analysis["bytecode_analysis.py\nBytecode Analysis"]
    convert_frame --> output_graph["output_graph.py\nGraph Generation"]
```

**Diagram: Core Execution Module Relationships**

Sources: [torchdynamo/__init__.py:18-30]()

### Support Modules

| Module | Purpose |
|--------|---------|
| `guards.py` | Generates dynamic checks to validate compilation assumptions |
| `mutation_guard.py` | Tracks and guards against mutations to Python objects |
| `side_effects.py` | Handles side effects in Python code |
| `resume_execution.py` | Manages fallback to regular Python execution |
| `config.py` | Configuration settings for TorchDynamo |
| `debug_utils.py` | Debugging utilities |
| `profiler.py` | Performance profiling tools |

Sources: [torchdynamo/__init__.py:15-55]()

### Runtime Components

```mermaid
graph TD
    subgraph "Runtime Components"
        guards["guards.py\nDynamic Checks"]
        resume_execution["resume_execution.py\nFallback Mechanism"]
        side_effects["side_effects.py\nSide Effect Handling"]
        allowed_functions["allowed_functions.py\nWhitelisted Functions"]
        skipfiles["skipfiles.py\nFiles to Skip"]
    end
    
    guards --> resume_execution
    side_effects --> resume_execution
    allowed_functions --> symbolic_convert["symbolic_convert.py"]
    skipfiles --> eval_frame["eval_frame.py"]
```

**Diagram: Runtime Component Relationships**

Sources: [torchdynamo/__init__.py:17-40]()

## Current Status and Integration with PyTorch

TorchDynamo has been integrated into the PyTorch framework. The original standalone package now serves as a compatibility layer that redirects to the implementation within PyTorch.

```mermaid
graph TD
    subgraph "User Interface"
        UserCode["User PyTorch Code"]
        TorchCompiler["torch.compiler API"]
        TorchDynamoShim["torchdynamo Package\n(Compatibility Shim)"]
    end
    
    subgraph "PyTorch Implementation"
        TorchDynamo["torch._dynamo\nCore Implementation"]
        TorchInductor["torch._inductor\nDefault Backend"]
    end
    
    UserCode --> TorchCompiler
    UserCode -->|Legacy Usage| TorchDynamoShim
    TorchCompiler --> TorchDynamo
    TorchDynamoShim -->|Redirects to| TorchDynamo
    TorchDynamo --> TorchInductor
```

**Diagram: TorchDynamo Integration with PyTorch**

Sources: [README.md:1-9](), [torchdynamo/__init__.py:1-8]()

The `torchdynamo` package uses a dynamic module population mechanism to redirect imports to their counterparts in `torch._dynamo`:

| Original Import | Redirected To |
|-----------------|--------------|
| `import torchdynamo` | `import torch._dynamo` |
| `import torchinductor` | `import torch._inductor` |

This redirection is implemented in the `_populate()` function in the `torchdynamo/__init__.py` file.

Sources: [torchdynamo/__init__.py:15-55](), [README.md:6-7]()

## Conclusion

TorchDynamo's architecture represents a sophisticated approach to accelerating PyTorch code without requiring modifications to user programs. By intercepting Python bytecode at runtime, extracting PyTorch operations into graphs, and compiling these graphs with specialized backends, TorchDynamo achieves significant performance improvements while maintaining compatibility with existing code.

While originally developed as a standalone package, TorchDynamo is now fully integrated into the PyTorch framework, with the primary interface being the `torch.compiler` API.

---

# Page: Integration with PyTorch

# Integration with PyTorch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [torchdynamo/__init__.py](torchdynamo/__init__.py)

</details>



This document details how TorchDynamo has been integrated into the PyTorch core library and explains how to use it through the new `torch.compiler` interface. It covers the migration from a standalone repository to being part of PyTorch, the compatibility layer that maintains backward compatibility, and the recommended usage patterns.

For information about the overall architecture of TorchDynamo itself, see [Architecture](#1.1).

## Migration to PyTorch Core

TorchDynamo was originally developed in a separate repository (`pytorch/torchdynamo`) but has now been moved into the PyTorch main repository. This integration makes TorchDynamo a first-class citizen of the PyTorch ecosystem rather than an external library.

The migration has changed how TorchDynamo is imported and used:

| Before | After |
|--------|-------|
| `import torchdynamo` | `import torch._dynamo` |
| `import torchinductor` | `import torch._inductor` |

Sources: [README.md:1-9]()

## Architecture of Integration

The following diagram illustrates how TorchDynamo has been integrated into PyTorch:

### TorchDynamo Integration Architecture

```mermaid
graph TD
    User(["User Code"]) --> TC["torch.compiler"]
    User -. "legacy use" .-> TD_SHIM["torchdynamo Package"]
    
    subgraph "PyTorch Framework"
        TC --> TD["torch._dynamo"]
        TC --> TI["torch._inductor"]
        TD --> TI
    end
    
    TD_SHIM -->|"redirects to"| TD
```

The diagram shows that:
- `torch.compiler` is now the primary interface for users
- The original `torchdynamo` package functions as a compatibility shim
- The actual implementation lives in `torch._dynamo` and `torch._inductor` modules within PyTorch

Sources: [README.md:3-9](), [torchdynamo/__init__.py:1-8]()

## Compatibility Layer

The compatibility layer ensures that existing code that imports and uses TorchDynamo continues to work. This is implemented through a redirection mechanism in the `torchdynamo` package.

### Module Redirection System

```mermaid
flowchart TD
    User(["User Code"]) --> |"import torchdynamo"| TDInit["__init__.py"]
    TDInit --> |"calls"| Populate["_populate() function"]
    Populate --> |"creates"| Redirections["Module Redirections"]
    
    subgraph "torchdynamo package"
        TDInit
        Populate
        Redirections
    end
    
    Redirections -->|"imports from"| TorchDynamo["torch._dynamo"]
```

The redirection works through the `_populate()` function, which:

1. Imports each submodule from `torch._dynamo` and assigns it to the corresponding name in `torchdynamo`
2. Imports all non-private attributes from `torch._dynamo` into the global namespace of `torchdynamo`

This ensures backward compatibility for existing code while allowing the actual implementation to live within the PyTorch repository.

Sources: [torchdynamo/__init__.py:15-55]()

## Using TorchDynamo via torch.compiler

The recommended way to use TorchDynamo is through the `torch.compiler` interface. This interface provides simplified access to TorchDynamo's functionality.

Basic usage example:

```python
import torch

def my_function(x, y):
    return torch.matmul(x, y) + y

# Compile the function with TorchDynamo
optimized_function = torch.compiler.compile(my_function)

# Use the optimized function
result = optimized_function(input_x, input_y)
```

The `torch.compiler.compile` function serves as the main entry point for TorchDynamo's functionality, taking your PyTorch function and returning an optimized version.

For full documentation of the compiler API, refer to the official PyTorch documentation at https://pytorch.org/docs/stable/torch.compiler.html.

Sources: [README.md:9]()

## Module Structure After Integration

The following diagram shows the key components involved in the TorchDynamo integration with PyTorch:

### Integration Component Structure

```mermaid
graph TD
    TC["torch.compiler"] --> TD["torch._dynamo"]
    TD --> TI["torch._inductor"]
    
    subgraph "Compatibility Layer"
        TDShim["torchdynamo package"]
        TDShim --> |"redirect imports"| TD
    end
    
    subgraph "Module Redirection System"
        TDInit["__init__.py"]
        TDPopulate["_populate() function"]
        
        TDInit --> TDPopulate
        
        subgraph "Redirected Modules"
            M1["allowed_functions"]
            M2["bytecode_analysis"]
            M3["convert_frame"]
            M4["eval_frame"]
            M5["guards"]
            M6["Other modules..."]
        end
        
        TDPopulate --> M1
        TDPopulate --> M2
        TDPopulate --> M3
        TDPopulate --> M4
        TDPopulate --> M5
        TDPopulate --> M6
    end
    
    TDShim --- TDInit
```

The diagram illustrates:
1. How `torch.compiler` serves as the main interface and interacts with `torch._dynamo`
2. The relationship between `torch._dynamo` and `torch._inductor`
3. How the compatibility layer redirects imports from the old package structure to the new one
4. The detailed module redirection system that ensures backward compatibility

Sources: [torchdynamo/__init__.py:15-55](), [README.md:3-9]()

## Migration Guide for Existing Code

If you have existing code that uses TorchDynamo directly, you have two options:

1. **Keep using the torchdynamo package**: Your code will continue to work as the compatibility layer will redirect to the appropriate modules in PyTorch.

2. **Update imports to use torch._dynamo**: This is recommended for new code or when refactoring existing code.

Here's a comparison of the old and new import patterns:

| Old Import | New Import | Recommended Import |
|------------|------------|-------------------|
| `import torchdynamo` | `import torch._dynamo` | Use `torch.compiler` API |
| `from torchdynamo import optimize` | `from torch._dynamo import optimize` | `torch.compiler.compile` |
| `import torchinductor` | `import torch._inductor` | Backend handled by compiler |

For new code, it's recommended to use the `torch.compiler` API which provides a simpler interface to TorchDynamo's functionality.

Sources: [README.md:5-7](), [torchdynamo/__init__.py:1-8]()

## Summary

TorchDynamo is now fully integrated into the PyTorch core library. Users are encouraged to use it through the `torch.compiler` interface, though backward compatibility is maintained through the `torchdynamo` package. This integration provides a more seamless experience for PyTorch users and enables better optimization of PyTorch code.

The integration architecture ensures that:
1. New users have a clean, simple API via `torch.compiler`
2. Existing code continues to work through the compatibility layer
3. The implementation can evolve within PyTorch's development ecosystem

Sources: [README.md:1-9](), [torchdynamo/__init__.py:1-55]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [torchdynamo/__init__.py](torchdynamo/__init__.py)

</details>



This document provides a technical overview of the main components that make up the TorchDynamo system. It covers the core modules, their relationships, and how they work together to enable Python-level JIT compilation for PyTorch. For information about the high-level architecture, see [Architecture](#1.1). For details on backend compilation, see [Backend Compilation](#2.3).

## System Architecture

TorchDynamo consists of several interrelated components that work together to intercept and optimize PyTorch code. The following diagram illustrates the high-level architecture and main components.

```mermaid
graph TD
    subgraph "TorchDynamo Core Components"
        convert["convert_frame.py"]
        eval["eval_frame.py"]
        guards["guards.py"]
        output["output_graph.py"]
        symbolic["symbolic_convert.py"]
        bytecode_analysis["bytecode_analysis.py"]
        bytecode_transform["bytecode_transformation.py"]
        
        subgraph "CPython Integration"
            eval_frame_c["_eval_frame.c"]
        end
        
        bytecode_analysis --> bytecode_transform
        bytecode_transform --> symbolic
        symbolic --> convert
        convert --> eval
        eval --> output
        eval_frame_c --> eval
    end
    
    PyCode["Python Bytecode"] --> eval
    output --> FXGraph["FX Graph"]
    FXGraph --> Backend["Backend Compiler"]
    Backend --> ExecutableCode["Optimized Code"]
```

Sources: [torchdynamo/__init__.py:15-55](), [setup.py:7-14]()

## Core Processing Pipeline

At a functional level, TorchDynamo processes code through the following pipeline, transforming Python code with PyTorch operations into optimized executable code.

```mermaid
flowchart LR
    PyCode["Python Code"] --> FrameEval["Frame Evaluation\n(eval_frame.py)"]
    FrameEval --> BytecodeAnalysis["Bytecode Analysis\n(bytecode_analysis.py)"]
    BytecodeAnalysis --> BytecodeRewrite["Bytecode Transformation\n(bytecode_transformation.py)"]
    BytecodeRewrite --> SymbolicConvert["Symbolic Conversion\n(symbolic_convert.py)"]
    SymbolicConvert --> ConvertFrame["Frame Conversion\n(convert_frame.py)"]
    ConvertFrame --> OutputGraph["Graph Generation\n(output_graph.py)"]
    OutputGraph --> BackendCompilation["Backend Compilation"]
    BackendCompilation --> OptimizedCode["Optimized Code"]
```

Sources: [torchdynamo/__init__.py:15-55]()

## Key Components

### Frame Evaluation System

The frame evaluation system is the entry point for TorchDynamo. It hooks into the CPython frame evaluation API (PEP 523) to intercept Python bytecode before execution. This component is responsible for deciding whether a frame should be optimized or executed normally.

The main components involved are:
- `eval_frame.py`: Implements the Python-side interface to the frame evaluation hook
- `_eval_frame.c`: C extension that interfaces with CPython's frame evaluation API

Sources: [setup.py:7-14]()

### Bytecode Processing

The bytecode processing system analyzes and transforms Python bytecode to extract PyTorch operations.

Key modules include:
- `bytecode_analysis.py`: Analyzes Python bytecode to identify patterns suitable for optimization
- `bytecode_transformation.py`: Transforms bytecode to enable extraction of PyTorch operations
- `symbolic_convert.py`: Converts bytecode operations into symbolic representations

Sources: [torchdynamo/__init__.py:15-55]()

### Graph Generation

After bytecode analysis and transformation, TorchDynamo generates an FX Graph representing the PyTorch operations.

The main components are:
- `convert_frame.py`: Converts Python frames into FX Graph representations
- `output_graph.py`: Handles the generation and optimization of FX Graphs

Sources: [torchdynamo/__init__.py:15-55]()

### Guards System

The guards system ensures that the optimized code is only executed when all the assumptions made during compilation remain valid. If any assumption is violated, TorchDynamo falls back to the original Python execution.

Key modules:
- `guards.py`: Implements the core guards functionality
- `mutation_guard.py`: Handles guards related to object mutations

```mermaid
graph TD
    subgraph "Guards System"
        guards["guards.py"]
        mutation_guard["mutation_guard.py"]
        
        guards --> mutation_guard
    end
    
    Compilation["Compilation Process"] --> guards
    guards --> |"Valid"| OptimizedExecution["Optimized Execution"]
    guards --> |"Invalid"| FallbackExecution["Fallback to Python"]
```

Sources: [torchdynamo/__init__.py:15-55]()

### Runtime Support

TorchDynamo includes several components that support runtime execution:

- `resume_execution.py`: Handles resuming Python execution when optimization fails
- `side_effects.py`: Manages tracking and handling of side effects in Python code
- `allowed_functions.py`: Defines which functions are allowed to be called in optimized code
- `skipfiles.py`: Specifies files that should be skipped during optimization

Sources: [torchdynamo/__init__.py:15-55]()

## Module Structure and Dependencies

TorchDynamo has a modular architecture with clear dependencies between components. The following diagram illustrates these relationships.

```mermaid
graph TD
    subgraph "Core Processing"
        bytecode_analysis["bytecode_analysis.py"]
        bytecode_transform["bytecode_transformation.py"]
        symbolic["symbolic_convert.py"]
        convert["convert_frame.py"]
        eval["eval_frame.py"]
        output["output_graph.py"]
    end
    
    subgraph "Guards System"
        guards["guards.py"]
        mutation_guard["mutation_guard.py"]
    end
    
    subgraph "Runtime Support"
        resume["resume_execution.py"]
        side_effects["side_effects.py"]
        allowed["allowed_functions.py"]
        skipfiles["skipfiles.py"]
    end
    
    subgraph "Utilities"
        config["config.py"]
        debug["debug_utils.py"]
        profiler["profiler.py"]
        logging["logging.py"]
        utils["utils.py"]
        testing["testing.py"]
    end
    
    bytecode_analysis --> bytecode_transform
    bytecode_transform --> symbolic
    symbolic --> convert
    convert --> eval
    eval --> output
    
    guards --> mutation_guard
    
    eval --> resume
    eval --> side_effects
    eval --> allowed
    eval --> skipfiles
    
    config --> eval
    debug --> eval
    profiler --> eval
```

Sources: [torchdynamo/__init__.py:15-55]()

## Module Redirection System

The TorchDynamo codebase has been integrated into the PyTorch core library. The original `torchdynamo` package now functions as a compatibility layer that redirects to `torch._dynamo`. This redirection is implemented in the `__init__.py` file of the `torchdynamo` package.

```mermaid
graph TD
    UserImport["import torchdynamo"] --> Init["torchdynamo/__init__.py"]
    Init --> Populate["_populate() function"]
    Populate --> |"For each module"| ImportLib["importlib.import_module"]
    ImportLib --> TorchDynamo["torch._dynamo.*"]
    
    subgraph "Module Redirection"
        Init
        Populate
        ImportLib
    end
```

The `_populate()` function in `__init__.py` redirects imports from `torchdynamo.*` to their corresponding `torch._dynamo.*` modules. This ensures backward compatibility for code that was written to use the standalone TorchDynamo package.

Sources: [torchdynamo/__init__.py:15-55]()

## Component Dependencies Table

The following table summarizes the key components and their dependencies:

| Component | Purpose | Key Dependencies |
|-----------|---------|------------------|
| eval_frame.py | Main entry point for frame interception | _eval_frame.c, convert_frame.py |
| convert_frame.py | Converts Python frames to FX graphs | symbolic_convert.py, output_graph.py |
| symbolic_convert.py | Symbolic execution of Python bytecode | bytecode_transformation.py |
| bytecode_transformation.py | Transforms Python bytecode | bytecode_analysis.py |
| guards.py | Ensures optimization assumptions remain valid | mutation_guard.py |
| output_graph.py | Generates optimized FX graphs | None |
| resume_execution.py | Handles fallback to Python execution | eval_frame.py |
| __init__.py | Module redirection system | torch._dynamo |

Sources: [torchdynamo/__init__.py:15-55]()

---

# Page: Bytecode Rewriting

# Bytecode Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [torchdynamo/__init__.py](torchdynamo/__init__.py)

</details>



This document explains the bytecode rewriting system within TorchDynamo, which is a foundational mechanism that enables Python code optimization without requiring any modifications to user code. Bytecode rewriting is positioned between the CPython Frame Evaluation API hook and FX Graph extraction in the TorchDynamo compilation pipeline. For information about how the extracted operations are processed, see [FX Graph Extraction](#2.2).

## Purpose of Bytecode Rewriting

Bytecode rewriting allows TorchDynamo to dynamically modify Python bytecode just before execution. This capability serves several critical purposes:

1. Intercepting PyTorch operations in user code
2. Creating a boundary between code that can be optimized and code that cannot
3. Transforming Python control flow into a representation suitable for compilation
4. Inserting guards that validate optimization assumptions at runtime
5. Enabling fallback to normal Python execution when necessary

Sources: [setup.py:9-13]()

## System Architecture

The bytecode rewriting system consists of several interconnected components that work together to analyze, transform, and execute Python bytecode.

```mermaid
flowchart TD
    subgraph "Bytecode Rewriting System"
        BytecodeAnalysis["bytecode_analysis"] --> BytecodeTransformation["bytecode_transformation"]
        BytecodeTransformation --> SymbolicConvert["symbolic_convert"]
        SymbolicConvert --> ConvertFrame["convert_frame"]
        ConvertFrame --> EvalFrame["eval_frame"]
        
        subgraph "CPython Integration"
            EvalFrameC["_eval_frame.c"]
            EvalFrameC --> EvalFrame
        end
    end
    
    EvalFrame --> OutputGraph["output_graph"]
    OutputGraph --> BackendCompilation["Backend Compilation"]
```

The diagram above illustrates the module relationships in the bytecode rewriting system. The process begins with bytecode analysis, transitions through transformation and symbolic conversion, and ultimately feeds into the frame evaluation system that interfaces with CPython.

Sources: [torchdynamo/__init__.py:17-41]()

## Integration with CPython Frame Evaluation API

TorchDynamo hooks into the CPython frame evaluation API (PEP 523) to gain control over Python execution at the function level. This API allows custom frame evaluation functions to intercept and potentially modify Python frames before they are executed by the interpreter.

```mermaid
flowchart LR
    subgraph "Python Interpreter"
        Execution["Python Execution"]
    end
    
    subgraph "Frame Evaluation Hook"
        PEP523["PEP 523 API"]
        EvalFrameC["_eval_frame.c"]
        PEP523 <--> EvalFrameC
    end
    
    subgraph "TorchDynamo Processing"
        EvalFramePy["eval_frame.py"]
        BytecodeRewriting["Bytecode Analysis & Transformation"]
        GraphExtraction["FX Graph Extraction"]
        
        EvalFramePy --> BytecodeRewriting
        BytecodeRewriting --> GraphExtraction
    end
    
    Execution --> PEP523
    EvalFrameC --> EvalFramePy
    GraphExtraction --> Compilation["Backend Compilation"]
    EvalFramePy --> StandardExecution["Standard Python Execution"]
```

This diagram shows how TorchDynamo's bytecode rewriting system integrates with the Python interpreter through the frame evaluation API. When a Python function is called, the frame is intercepted by TorchDynamo's hook, which then analyzes and potentially transforms the bytecode before execution.

Sources: [setup.py:9-13]()

## Bytecode Analysis and Transformation Process

The bytecode rewriting process involves several steps that occur when a Python function is executed:

1. **Interception**: The CPython frame evaluation hook intercepts the function frame
2. **Analysis**: The `bytecode_analysis` module examines the function's bytecode to identify:
   - PyTorch operations
   - Control flow structures (loops, conditionals, etc.)
   - Variables and their uses
   - Potential optimization boundaries
3. **Transformation**: The `bytecode_transformation` module then modifies the bytecode to:
   - Extract PyTorch operations for compilation
   - Insert guard checks to validate optimization assumptions
   - Create fallback paths for when guards fail
4. **Symbolic Conversion**: The `symbolic_convert` module translates the identified PyTorch operations into an FX graph
5. **Execution**: The transformed bytecode is executed, with optimized operations following the compiled path and other code executing normally

```mermaid
flowchart TD
    OriginalFrame["Original Python Frame"] --> FrameEvaluationHook["Frame Evaluation Hook"]
    FrameEvaluationHook --> AnalyzeBytecode["Analyze Bytecode"]
    AnalyzeBytecode --> IdentifyPyTorchOps["Identify PyTorch Operations"]
    IdentifyPyTorchOps --> AnalyzeControlFlow["Analyze Control Flow"]
    AnalyzeControlFlow --> DetermineGraphBoundaries["Determine Graph Boundaries"]
    DetermineGraphBoundaries --> TransformBytecode["Transform Bytecode"]
    TransformBytecode --> InsertGuards["Insert Guard Checks"]
    InsertGuards --> CreateFXGraph["Create FX Graph"]
    CreateFXGraph --> CompileGraph["Compile Graph"]
    InsertGuards --> Fallback["Fallback Path"]
    CompileGraph --> ExecuteOptimized["Execute Optimized Code"]
    Fallback --> ExecutePython["Execute Standard Python"]
    ExecuteOptimized --> Result["Function Result"]
    ExecutePython --> Result
```

This diagram illustrates the process of bytecode analysis, transformation, and execution in TorchDynamo.

Sources: [torchdynamo/__init__.py:17-41]()

## Key Challenges and Solutions

Bytecode rewriting presents several technical challenges that TorchDynamo must address:

| Challenge | Description | Solution Approach |
|-----------|-------------|-------------------|
| Control Flow | Python's dynamic control flow doesn't map directly to static computation graphs | Identify graph break points and compile separate graphs for different control flow paths |
| Variable Lifetimes | Variables can be used across optimization boundaries | Track variable lifetimes and ensure proper state management between optimized and unoptimized code |
| Dynamic Features | Python's dynamic features (e.g., globals, closures) complicate static analysis | Conservative analysis with runtime guards to validate assumptions |
| Performance Overhead | Bytecode analysis adds runtime overhead | Caching of analysis results and selective optimization of hot functions |
| Semantic Preservation | Modified bytecode must preserve original semantics | Extensive testing and verification of transformation correctness |

## Guards in Bytecode Rewriting

Guards are a critical component of the bytecode rewriting system. They are conditions inserted into the transformed bytecode to validate the assumptions made during optimization.

```mermaid
flowchart LR
    subgraph "Guard System"
        Guards["guards.py"]
        MutationGuard["mutation_guard.py"]
    end
    
    subgraph "Bytecode Rewriting"
        BytecodeTransformation["bytecode_transformation.py"]
        BytecodeTransformation --> InsertGuards["Insert Guards"]
    end
    
    subgraph "Execution"
        GuardCheck["Guard Check"]
        GuardCheck -->|"Guards Pass"| OptimizedPath["Optimized Execution"]
        GuardCheck -->|"Guards Fail"| FallbackPath["Python Fallback"]
    end
    
    Guards --> BytecodeTransformation
    MutationGuard --> Guards
    InsertGuards --> GuardCheck
```

This diagram shows how guards are integrated into the bytecode rewriting system and their role in directing execution flow.

Sources: [torchdynamo/__init__.py:26]()

## Connection to FX Graph Extraction

The bytecode rewriting system works in concert with FX graph extraction. As the bytecode is transformed, PyTorch operations are identified and extracted to build an FX graph, which then becomes the input for backend compilation.

```mermaid
flowchart LR
    subgraph "Bytecode Rewriting"
        BytecodeAnalysis["bytecode_analysis.py"]
        BytecodeTransformation["bytecode_transformation.py"]
        SymbolicConvert["symbolic_convert.py"]
        
        BytecodeAnalysis --> BytecodeTransformation
        BytecodeTransformation --> SymbolicConvert
    end
    
    subgraph "FX Graph Extraction"
        OutputGraph["output_graph.py"]
        Variables["variables.py"]
        
        SymbolicConvert --> OutputGraph
        Variables --> OutputGraph
    end
    
    OutputGraph --> BackendCompilation["Backend Compilation"]
```

This diagram illustrates how bytecode rewriting feeds into FX graph extraction, which is covered in more detail in [FX Graph Extraction](#2.2).

Sources: [torchdynamo/__init__.py:17-41]()

## Conclusion

Bytecode rewriting is a fundamental component of TorchDynamo that enables the system to optimize PyTorch operations within unmodified Python code. By hooking into the CPython frame evaluation API and dynamically transforming bytecode, TorchDynamo can identify optimization opportunities while maintaining the flexibility and usability of Python. This approach allows TorchDynamo to deliver significant performance improvements without requiring users to change their code or learn new programming models.

---

# Page: FX Graph Extraction

# FX Graph Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [torchdynamo/__init__.py](torchdynamo/__init__.py)

</details>



## Purpose and Scope

FX Graph Extraction is a critical component in TorchDynamo's compilation pipeline that converts sequences of PyTorch operations, identified in Python bytecode, into an FX Graph representation. This transformation enables backend compilers to optimize and efficiently execute PyTorch operations. This document explains how TorchDynamo extracts PyTorch operations from Python code to create a computational graph.

For information about how Python bytecode is intercepted and modified before graph extraction, see [Bytecode Rewriting](#2.1). For details on how the extracted FX Graphs are optimized and compiled, see [Backend Compilation](#2.3).

## Position in the TorchDynamo Pipeline

```mermaid
flowchart LR
    PyCode["PyTorch Code"] --> FrameEval["Frame Evaluation API Hook"]
    FrameEval --> BytecodeRewrite["Bytecode Rewriting"]
    BytecodeRewrite --> FXExtract["FX Graph Extraction"]
    FXExtract --> BackendComp["Backend Compilation"]
    BackendComp --> Inductor["TorchInductor"]
    BackendComp --> OtherBackends["Other Backends"]
    Inductor --> OptCode["Optimized Code"]
    OtherBackends --> OptCode
    OptCode --> Execution["Execution"]
    
    style FXExtract stroke-width:3px
```

Sources: [setup.py:7-14]()

## What is an FX Graph?

An FX Graph is a representation of PyTorch computations as a directed graph where:
- Nodes represent operations (torch functions, methods, modules)
- Edges represent tensor data flowing between operations
- The graph structure allows for programmatic manipulation and optimization

FX Graphs enable TorchDynamo to transform high-level PyTorch code into a form that can be analyzed, optimized, and compiled by various backends.

## FX Graph Extraction Architecture

The extraction process involves several cooperating modules that transform Python bytecode into FX Graphs.

```mermaid
graph TD
    subgraph "FX Graph Extraction System"
        direction TB
        BytecodeAnalysis["bytecode_analysis"] --> BytecodeTransformation["bytecode_transformation"]
        BytecodeTransformation --> SymbolicConvert["symbolic_convert"]
        SymbolicConvert --> ConvertFrame["convert_frame"]
        ConvertFrame --> OutputGraph["output_graph"]
        Guards["guards"] --> OutputGraph
    end
    
    BytecodeRewrite["Bytecode Rewriting"] --> BytecodeAnalysis
    OutputGraph --> BackendCompilation["Backend Compilation"]
    Guards --> BackendCompilation
```

Sources: [torchdynamo/__init__.py:15-42]()

### Module Responsibilities

The FX Graph Extraction process is distributed across several key modules:

| Module | Responsibility |
|--------|----------------|
| `bytecode_analysis` | Analyzes Python bytecode to understand control flow and variable usage |
| `bytecode_transformation` | Transforms bytecode to facilitate extraction of PyTorch operations |
| `symbolic_convert` | Performs symbolic execution of bytecode to track PyTorch operations |
| `convert_frame` | Orchestrates the conversion of a Python frame into an FX Graph |
| `output_graph` | Constructs the final FX Graph representation ready for compilation |
| `guards` | Generates and manages conditions that must be true for the compiled code to be valid |
| `variables` | Tracks and manages symbolic variables during extraction |

Sources: [torchdynamo/__init__.py:15-42]()

## The Extraction Process

```mermaid
flowchart TD
    subgraph "FX Graph Extraction Process"
        direction TB
        SymbolicExecution["Symbolic Execution\n(symbolic_convert)"] --> TrackOperations["Track PyTorch Operations\n(variables)"]
        TrackOperations --> BuildGraph["Build FX Graph\n(output_graph)"]
        BuildGraph --> GenerateGuards["Generate Guards\n(guards)"]
    end
    
    RewrittenBytecode["Rewritten Bytecode\n(bytecode_transformation)"] --> SymbolicExecution
    GenerateGuards --> FXGraph["FX Graph + Guards"]
```

Sources: [torchdynamo/__init__.py:15-42]()

### 1. Symbolic Execution

TorchDynamo uses symbolic execution, primarily implemented in the `symbolic_convert` module, to:

1. Execute Python bytecode with symbolic values instead of actual data
2. Track the flow of tensors and operations through the code
3. Identify sequences of PyTorch operations that can be extracted into a graph

### 2. Tracking PyTorch Operations

During symbolic execution, the `variables` module:

1. Creates symbolic representations of Python variables
2. Tracks how these variables flow through PyTorch operations
3. Records dependencies between operations
4. Handles special cases like inplace operations and mutations

### 3. Building the FX Graph

The `output_graph` module:

1. Creates an FX Graph structure based on the tracked operations
2. Establishes nodes for each operation
3. Creates edges representing data flow between operations
4. Ensures the graph correctly represents the original computation

### 4. Generating Guards

The `guards` module:

1. Identifies conditions that must remain true for the graph to be valid
2. Generates guard expressions for these conditions
3. Attaches these guards to the FX Graph for validation during execution

## Graph Example

Here's a visualization of how a simple PyTorch function would be transformed into an FX Graph:

```mermaid
graph LR
    subgraph "Example FX Graph"
        Input1["input: x"] --> MatMul["matmul"]
        Input2["input: y"] --> MatMul
        MatMul --> ReLU["relu"]
        ReLU --> Output["output"]
    end
```

## Challenges and Solutions

### Handling Python's Dynamic Features

Python's dynamic nature presents challenges for static graph extraction:

| Challenge | Solution |
|-----------|----------|
| Dynamic typing | Generate guards to check types at runtime |
| Attribute lookups | Track object identities and create appropriate guards |
| Control flow | Either trace both branches or create graph breaks |
| Mutations | Track side effects and reflect them in the graph |

### Graph Breaks

Not all Python code can be converted to an FX Graph. When TorchDynamo encounters code that cannot be represented in the graph, it creates a "graph break" and returns to the Python interpreter. The `resume_execution` module handles the transition back to Python execution.

Common causes of graph breaks include:
- Calls to unsupported Python built-ins
- Complex control flow that cannot be traced
- Operations that interact with the Python runtime in ways that cannot be represented in a graph

## Integration with Backend Compilation

The FX Graph produced by the extraction process is passed to backend compilers that optimize and compile it for efficient execution. The graph is accompanied by:

1. Guards that specify when the graph is valid to use
2. Metadata about tensor shapes, types, and other properties
3. Information needed for fallback to Python execution if necessary

## Summary

FX Graph Extraction is a pivotal component in TorchDynamo that bridges the gap between Python bytecode and optimizable computation graphs. By symbolically executing Python code and extracting PyTorch operations into an FX Graph, it enables backend compilers to perform powerful optimizations that significantly accelerate PyTorch programs.

Sources: [setup.py:7-14](), [torchdynamo/__init__.py:15-42]()

---

# Page: Backend Compilation

# Backend Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document explains the backend compilation system in TorchDynamo, where FX graphs are compiled using various backend compilers with autotuning capabilities. This represents the final stage in the TorchDynamo compilation pipeline, after [Bytecode Rewriting](#2.1) and [FX Graph Extraction](#2.2).

## Overview of Backend Compilation

Backend compilation is the process where TorchDynamo takes the extracted FX graph and compiles it using one of several available backend compilers. This is a critical step that transforms the graph representation into optimized executable code.

```mermaid
flowchart TD
    subgraph "TorchDynamo Pipeline"
        A["Python Code"] --> B["Bytecode Rewriting"]
        B --> C["FX Graph Extraction"]
        C --> D["Backend Compilation"]
        D --> E["Optimized Executable Code"]
    end
    
    subgraph "Backend Compilation Details"
        D --> F["Backend Selection"]
        F --> G["Graph Optimization"]
        G --> H["Code Generation"]
        H --> I["Compilation"]
    end
```

Sources: [setup.py:11-14]()

## Backend Architecture

TorchDynamo's backend compilation system is designed with a plugin architecture that allows multiple backends to coexist and be selected based on various criteria. Each backend implements a common interface that TorchDynamo uses to pass the FX graph for compilation.

```mermaid
classDiagram
    class "BackendInterface" {
        +compile(fx_graph, example_inputs)
        +supports_dynamic_shapes()
        +get_performance_metrics()
    }
    
    "BackendInterface" <|-- "TorchInductor"
    "BackendInterface" <|-- "TorchScript" 
    "BackendInterface" <|-- "ONNX"
    "BackendInterface" <|-- "NVFuser"
    "BackendInterface" <|-- "AOTAutograd"
    "BackendInterface" <|-- "CustomBackend"
    
    note for CustomBackend "Users can implement\ntheir own backends"
```

Sources: [setup.py:12-13]()

## Primary Backends

### TorchInductor

TorchInductor is the primary and recommended backend for TorchDynamo. It's specifically designed to work with TorchDynamo's FX graphs and provides excellent performance across a wide range of models and hardware.

Key features of TorchInductor include:

- Hardware-specific code generation for CPUs, GPUs, and other accelerators
- Advanced fusion of operations for improved performance
- Memory planning and optimization
- Support for both eager and compiled modes

### Other Available Backends

TorchDynamo supports several other backends:

| Backend | Description | Best Use Cases |
|---------|-------------|----------------|
| TorchScript | Uses PyTorch's TorchScript compiler | Production deployment, mobile applications |
| ONNX | Exports to ONNX format | Cross-platform compatibility, inference |
| NVFuser | NVIDIA's fusion-based backend | CUDA-specific optimizations |
| AOTAutograd | Ahead-of-time autograd tracing | Static graph optimization |

Sources: [setup.py:11-14]()

## Backend Selection and Autotuning

TorchDynamo employs a sophisticated mechanism to select the most appropriate backend for a given computation graph and to tune the compilation parameters for optimal performance.

```mermaid
flowchart TD
    A["FX Graph"] --> B["Backend Selection"]
    B --> C{"Automatic or User Specified?"}
    C -->|"Automatic"| D["Backend Evaluation"]
    C -->|"User Specified"| E["Selected Backend"]
    D --> F["Performance Benchmarking"]
    F --> G["Select Best Backend"]
    G --> H["Compilation with Selected Backend"]
    E --> H
    
    subgraph "Autotuning Process"
        H --> I["Initial Compilation"]
        I --> J["Performance Measurement"]
        J --> K["Parameter Adjustment"]
        K --> L["Recompilation"]
        L --> M{"Performance Improved?"}
        M -->|"Yes"| J
        M -->|"No"| N["Use Best Configuration"]
    end
    
    N --> O["Final Optimized Code"]
```

Sources: [setup.py:13-14]()

### The Autotuning Process

Autotuning works by:

1. Running the compiled code with various backend-specific parameters
2. Measuring the performance of each configuration
3. Selecting the configuration that yields the best performance
4. Caching this information for future compilations of similar graphs

This process helps TorchDynamo adapt to different hardware configurations and model architectures automatically.

## Backend Compatibility

Not all backends support all PyTorch operations or models. TorchDynamo handles this by:

1. Attempting compilation with the preferred backend
2. Falling back to alternative backends if the preferred one fails
3. Ultimately falling back to PyTorch eager mode for unsupported operations

```mermaid
flowchart TD
    A["FX Graph"] --> B["Attempt Preferred Backend"]
    B --> C{"Compilation Successful?"}
    C -->|"Yes"| D["Use Optimized Code"]
    C -->|"No"| E["Try Alternative Backend"]
    E --> F{"Compilation Successful?"}
    F -->|"Yes"| D
    F -->|"No"| G["Fall Back to Eager Mode"]
```

Sources: [setup.py:11-14]()

## Extended Backend Options

TorchDynamo provides several configuration options to control backend behavior:

| Option | Description |
|--------|-------------|
| `backend` | Specifies which backend to use |
| `nopython` | Forces graph breaks when operations can't be captured |
| `fullgraph` | Requires the entire program to be compiled (no graph breaks) |
| `dynamic` | Controls handling of dynamic shapes |
| `options` | Backend-specific configuration parameters |

These options can be specified when calling `torch.compile()` to fine-tune the compilation process.

## Implementing Custom Backends

Users can implement custom backends for TorchDynamo by creating a function that takes an FX graph and example inputs and returns a callable that has the same behavior as the original function but hopefully with better performance.

```mermaid
classDiagram
    class "CustomBackend" {
        +compile(fx_graph, example_inputs)
        +backend_specific_optimization()
        +code_generation()
    }
    
    "TorchDynamo" --> "CustomBackend" : passes FX graph
    "CustomBackend" --> "Compiled Function" : returns
    "Compiled Function" --> "Runtime Execution" : used for
```

Sources: [setup.py:12-13]()

## Performance Considerations

Backend compilation performance can vary significantly based on:

1. The hardware being targeted (CPU, GPU, specific architectures)
2. The structure and complexity of the model
3. The specific operations used in the model
4. Whether the model uses dynamic shapes or control flow

TorchDynamo's autotuning system is designed to navigate these variables automatically, but users with specific performance requirements may need to experiment with different backends and configuration options.

## Relationship to TorchInductor

While TorchDynamo supports multiple backends, TorchInductor is the recommended and most actively developed backend. It is specifically designed to work with TorchDynamo and provides the best performance in most cases.

```mermaid
flowchart TD
    A["TorchDynamo"] --> B["FX Graph"]
    B --> C["Backend Selection"]
    C --> D["TorchInductor"]
    C --> E["Other Backends"]
    
    subgraph "TorchInductor"
        D --> F["Graph Optimization"]
        F --> G["IR Generation"]
        G --> H["Hardware-specific Code Generation"]
        H --> I["Compilation"]
    end
    
    I --> J["Optimized Executable"]
    E --> J
```

Sources: [setup.py:11-14](), [requirements.txt:12-13]()

## Conclusion

Backend compilation is a critical component of TorchDynamo that takes extracted FX graphs and transforms them into optimized executable code. By supporting multiple backends and employing autotuning, TorchDynamo can adapt to different hardware configurations and model architectures to deliver optimal performance.

For information about using specific backends and configuration options, refer to the PyTorch documentation for `torch.compile()`. For details on how FX graphs are extracted before backend compilation, see [FX Graph Extraction](#2.2).

---

# Page: Module Redirection System

# Module Redirection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [torchdynamo/__init__.py](torchdynamo/__init__.py)

</details>



## Purpose and Scope

This document describes the Module Redirection System in TorchDynamo, which serves as a compatibility layer that redirects imports from the original `torchdynamo` package to the new `torch._dynamo` module. This system was implemented during the migration of TorchDynamo from a standalone package to an integrated part of the PyTorch core library.

For information about how TorchDynamo has been integrated into PyTorch, see [Integration with PyTorch](#1.2). For details on the backend compilation system that this redirection system ultimately connects to, see [Backend Compilation](#2.3).

Sources: [torchdynamo/__init__.py:1-8]()

## Background and Motivation

TorchDynamo was originally developed as a standalone package (`torchdynamo`). As part of its integration into the PyTorch core library, it was moved to `torch._dynamo`. To maintain backward compatibility for existing code that imports from `torchdynamo`, a redirection system was implemented to ensure these imports continue to work by redirecting them to the corresponding modules in `torch._dynamo`.

The redirection system allows for a smooth transition period where both old import paths (`import torchdynamo`) and new import paths (`import torch._dynamo`) can be used, though the former is deprecated.

```mermaid
graph TD
    subgraph "Before Migration"
        User1["User Code"] --> TD1["import torchdynamo"]
        TD1 --> Module1["torchdynamo.module"]
    end

    subgraph "After Migration"
        User2["User Code"] --> TD2["import torchdynamo"]
        User3["User Code"] --> TD3["import torch._dynamo"]
        
        TD2 -->|"Redirects via __init__.py"| TD_Core["torch._dynamo.module"]
        TD3 --> TD_Core
    end
```

Sources: [torchdynamo/__init__.py:1-8]()

## How the Module Redirection System Works

The redirection system is implemented in the `torchdynamo/__init__.py` file. When a user imports `torchdynamo` or any of its submodules, this initialization file is executed. It performs the following steps:

1. Imports `torch._dynamo`
2. Defines a `_populate()` function that:
   - Iterates through a list of module names
   - For each module, attempts to import the corresponding module from `torch._dynamo`
   - Sets that imported module as both a global variable and as an entry in `sys.modules` for `torchdynamo.{name}`
3. Adds all non-private attributes from `torch._dynamo.__dict__` to the global namespace
4. Calls the `_populate()` function to perform the redirection

```mermaid
flowchart TB
    subgraph "Import Process"
        Start["import torchdynamo.module"] --> Init["torchdynamo/__init__.py executes"]
        Init --> Populate["_populate() runs"]
        Populate --> ModuleLoop["For each module in list"]
        ModuleLoop --> CheckImport{"Try to import\nfrom torch._dynamo"}
        CheckImport -->|"Success"| SetGlobal["Set globals() and\nsys.modules entry"]
        CheckImport -->|"Failure"| Skip["Skip this module"]
        SetGlobal --> NextModule["Next module"]
        Skip --> NextModule
        NextModule -->|"More modules"| ModuleLoop
        NextModule -->|"Done"| CopyAttributes["Copy non-private attributes\nfrom torch._dynamo"]
        CopyAttributes --> End["Module ready for use"]
    end
```

Sources: [torchdynamo/__init__.py:15-55]()

## Module Mapping

The following table shows the mapping from the original `torchdynamo` modules to their corresponding `torch._dynamo` modules. These mappings are established by the `_populate()` function:

| Original Module | Redirected To |
|-----------------|---------------|
| torchdynamo.allowed_functions | torch._dynamo.allowed_functions |
| torchdynamo.bytecode_analysis | torch._dynamo.bytecode_analysis |
| torchdynamo.bytecode_transformation | torch._dynamo.bytecode_transformation |
| torchdynamo.codegen | torch._dynamo.codegen |
| torchdynamo.config | torch._dynamo.config |
| torchdynamo.convert_frame | torch._dynamo.convert_frame |
| torchdynamo.debug_utils | torch._dynamo.debug_utils |
| torchdynamo.eval_frame | torch._dynamo.eval_frame |
| torchdynamo.exc | torch._dynamo.exc |
| torchdynamo.guards | torch._dynamo.guards |
| ... | ... |
| (and 12 more modules) | |

In addition to these module redirections, all non-private attributes (those not starting with `_`) from `torch._dynamo.__dict__` are copied to the global namespace of `torchdynamo`.

Sources: [torchdynamo/__init__.py:16-41](), [torchdynamo/__init__.py:50-52]()

## Implementation Details

### The `_populate()` Function

The core of the redirection system is the `_populate()` function, which performs two main tasks:

1. **Module Redirection**: For each module name in a predefined list, it attempts to import the corresponding module from `torch._dynamo` and, if successful, makes it available through both the global namespace and `sys.modules`.

2. **Attribute Copying**: It copies all non-private attributes from `torch._dynamo` to the global namespace of `torchdynamo`.

```mermaid
graph TD
    subgraph "_populate() Function"
        Start["_populate() called"] --> ModuleRedirection["Module Redirection"]
        ModuleRedirection --> ModuleLoop["For each module name in list"]
        ModuleLoop --> ImportAttempt["Try: importlib.import_module(f'torch._dynamo.{name}')"]
        ImportAttempt -->|"Success"| SetModule["Set module in globals() and sys.modules"]
        ImportAttempt -->|"ImportError"| Skip["pass (skip)"]
        SetModule --> NextModule["Next module"]
        Skip --> NextModule
        NextModule -->|"More modules"| ModuleLoop
        NextModule -->|"Done"| CopyAttributes["Copy Attributes"]
        CopyAttributes --> AttrLoop["For each name, val in torch._dynamo.__dict__.items()"]
        AttrLoop --> CheckPrivate{"not name.startswith('_')"}
        CheckPrivate -->|"True"| SetAttr["globals()[name] = val"]
        CheckPrivate -->|"False"| NextAttr["Next attribute"]
        SetAttr --> NextAttr
        NextAttr -->|"More attributes"| AttrLoop
        NextAttr -->|"Done"| End["End of _populate()"]
    end
```

Sources: [torchdynamo/__init__.py:15-55]()

### Python Import System Integration

The redirection system leverages Python's import system in two ways:

1. **Modifying `sys.modules`**: By adding entries to `sys.modules`, it ensures that subsequent imports of the same module will return the previously imported module.

2. **Modifying the global namespace**: By setting variables in the global namespace, it makes the redirected modules accessible as attributes of the `torchdynamo` package.

```mermaid
graph TD
    subgraph "Import System Integration"
        Import["import torchdynamo.module"] --> CheckCache{"Is it in\nsys.modules?"}
        CheckCache -->|"Yes (already redirected)"| ReturnCached["Return cached module"]
        CheckCache -->|"No"| RedirectImport["Perform redirection via _populate()"]
        RedirectImport --> ImportTorchDynamo["Import from torch._dynamo.module"]
        ImportTorchDynamo --> UpdateSysModules["Add to sys.modules as torchdynamo.module"]
        UpdateSysModules --> UpdateGlobals["Add to globals() as module"]
        UpdateGlobals --> ReturnModule["Return redirected module"]
    end
```

Sources: [torchdynamo/__init__.py:43-46]()

## Integration in the PyTorch Ecosystem

The Module Redirection System fits into the broader PyTorch ecosystem by facilitating the transition from the standalone TorchDynamo package to the integrated `torch._dynamo` module. This allows existing code using the old import paths to continue working, while encouraging the use of the new import paths for new code.

```mermaid
graph TD
    subgraph "PyTorch Ecosystem Integration"
        UserCode["User Code"]
        
        subgraph "Backwards Compatibility Layer"
            TorchDynamoShim["torchdynamo\n(Compatibility Shim)"]
            RedirectSystem["Module Redirection System\n(__init__.py + _populate())"]
        end
        
        subgraph "PyTorch Core"
            TorchCompiler["torch.compiler\n(Primary API)"]
            TorchDynamo["torch._dynamo\n(Implementation)"]
            TorchInductor["torch._inductor\n(Backend)"]
        end
        
        UserCode -->|"Legacy Import"| TorchDynamoShim
        UserCode -->|"Recommended Import"| TorchCompiler
        TorchDynamoShim --> RedirectSystem
        RedirectSystem -->|"Redirects to"| TorchDynamo
        TorchCompiler -->|"Uses"| TorchDynamo
        TorchDynamo -->|"Uses"| TorchInductor
    end
```

Sources: [torchdynamo/__init__.py:1-8](), [torchdynamo/__init__.py:12-13]()

## Summary

The Module Redirection System provides a seamless migration path from the standalone `torchdynamo` package to the integrated `torch._dynamo` module in PyTorch. It works by intercepting imports of `torchdynamo` modules and redirecting them to the corresponding modules in `torch._dynamo`. This system ensures backward compatibility while encouraging the use of the new import paths.

The implementation relies on Python's import system and module caching mechanisms, with a central `_populate()` function that sets up the necessary module redirections and attribute copies when the `torchdynamo` package is imported.

Sources: [torchdynamo/__init__.py:1-55]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides essential information for developers working with or contributing to TorchDynamo. It covers setting up a development environment, understanding the project structure, CI/CD processes, and troubleshooting common issues. For information about the architecture and core components, see [Overview](#1) and [Core Components](#2).

## Development Environment Setup

### Prerequisites and Installation

TorchDynamo development requires a specific environment setup to ensure compatibility and proper functionality. The diagram below illustrates the setup process and dependencies:

```mermaid
flowchart TD
    A["Git Clone Repository"] --> B["Install in Development Mode"]
    B --> C["Install Development Dependencies"]
    
    subgraph "setup.py Configuration"
        D["package_include"]
        E["install_requires"]
    end
    
    subgraph "requirements.txt"
        F["Development Tools"]
        G["Testing Tools"]
    end
    
    D --> B
    E --> B
    F --> C
    G --> C
```

To set up your development environment:

1. Clone the repository:
```bash
git clone https://github.com/pytorch/torchdynamo.git
cd torchdynamo
```

2. Install TorchDynamo in development mode:
```bash
pip install -e .
```

3. Install development dependencies:
```bash
pip install -r requirements.txt
```

Sources: [setup.py](), [requirements.txt]()

### Development Dependencies

TorchDynamo has specific version requirements for both runtime and development dependencies:

| Category | Packages | Version Constraints |
|----------|----------|---------------------|
| **Python Support** | Python | >=3.7, <3.11 |
| **Runtime Dependencies** | PyTorch | >=1.13.0 |
| | numpy, tabulate, pyyaml, dill, jinja2, networkx, sympy | Latest compatible |
| **Development Tools** | black | 24.3.0 |
| | flake8 | 5.0.4 |
| | isort | 5.10.1 |
| | mypy | 0.960 |
| **Testing** | pytest | Latest compatible |

The Python version constraint (>=3.7, <3.11) is particularly important as TorchDynamo is not yet compatible with Python 3.11+.

Sources: [setup.py:31-40](), [setup.py:53](), [requirements.txt:1-14]()

## Project Structure

TorchDynamo's package structure is defined in `setup.py`, which provides insight into the repository organization and components:

```mermaid
flowchart TD
    subgraph "TorchDynamo Repository Structure"
        A["setup.py: package_include"] --> B["torchdynamo"]
        A --> C["torchdynamo.*"]
        A --> D["torchinductor"]
        A --> E["torchinductor.*"]
        
        F["Development Mode Only"] --> G["benchmarks"]
        F --> H["benchmarks.microbenchmarks"]
        F --> I["benchmarks.microbenchmarks.*"]
        
        J["Package Data"] --> K["torchinductor.codegen: *.h, *.j2"]
    end
```

When installed in development mode (`develop` in `sys.argv`), additional benchmark packages are included to facilitate performance testing and comparison.

Sources: [setup.py:17-29](), [setup.py:56-58]()

### Package Metadata

The package metadata in `setup.py` provides important information about TorchDynamo:

| Metadata | Value |
|----------|-------|
| Name | torchdynamo |
| Version | 1.14.0.dev0 |
| URL | https://github.com/pytorch/torchdynamo |
| Description | A Python-level JIT compiler designed to make unmodified PyTorch programs faster |
| Author | Jason Ansel |
| License | BSD-3 |

This metadata helps identify the package version, purpose, and licensing for developers working with the codebase.

Sources: [setup.py:42-54]()

## CI/CD Process

TorchDynamo uses CircleCI for continuous integration and deployment, as indicated by the `.circleci/config.yml` file. The CI/CD pipeline ensures code quality and compatibility across supported environments.

```mermaid
flowchart LR
    A["GitHub Repository"] --> B[".circleci/config.yml"]
    B --> C["CircleCI Pipeline"]
    
    subgraph "CircleCI Pipeline Structure"
        D["version: 2.1"]
        E["commands"]
        F["jobs"]
        G["workflows"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
```

A typical CI workflow involves:

1. Setting up test environments with different Python versions (3.7-3.10)
2. Installing dependencies from `requirements.txt`
3. Running code quality checks:
   - Code formatting (black)
   - Import sorting (isort)
   - Linting (flake8)
   - Type checking (mypy)
4. Executing the test suite (pytest)
5. Building packages for release

Sources: [.circleci/config.yml:1-5]()

## Troubleshooting Development Issues

### Common Development Artifacts

The `.gitignore` file provides insight into development artifacts and potential troubleshooting areas:

```mermaid
flowchart TD
    A[".gitignore Entries"] --> B["Build Artifacts"]
    A --> C["Editor/IDE Files"]
    A --> D["Debugging Tools"]
    A --> E["Environment Files"]
    
    B --> B1["*.so"]
    B --> B2["build/"]
    B --> B3["dist/"]
    B --> B4["*.egg-info"]
    
    C --> C1["*.swp, *.swo (Vim)"]
    C --> C2[".vscode/ (VS Code)"]
    C --> C3[".idea/ (PyCharm)"]
    
    D --> D1["minifier_launcher.py"]
    D --> D2["repro.py"]
    
    E --> E1[".envrc (direnv)"]
    E --> E2[".psenvrc (posh-direnv)"]
```

The presence of specialized debug files (`minifier_launcher.py` and `repro.py`) suggests tools for generating minimal reproduction cases for complex issues.

Sources: [.gitignore:1-72]()

### Resolving Common Issues

#### Python Version Incompatibility

**Issue**: Installation or import errors due to incompatible Python version.
**Solution**: Verify you're using Python ≥3.7 and <3.11. TorchDynamo explicitly doesn't support Python 3.11+ yet.

```python
import sys
print(sys.version)  # Should be 3.7.x, 3.8.x, 3.9.x, or 3.10.x
```

#### PyTorch Version Issues

**Issue**: Runtime errors or unexpected behavior due to PyTorch version mismatch.
**Solution**: Ensure you're using PyTorch ≥1.13.0 as required by TorchDynamo.

```python
import torch
print(torch.__version__)  # Should be ≥1.13.0
```

#### Build and Compilation Errors

**Issue**: Errors when compiling C extensions (typically for `.so` files).
**Solution**: Install required build tools for your platform and check for error messages indicating missing dependencies.

Sources: [setup.py:53](), [setup.py:32](), [.gitignore:1]()

## Contributing Guidelines

While not explicitly defined in the provided files, typical contribution workflow for TorchDynamo would include:

1. Setting up the development environment as described above
2. Creating a feature branch
3. Making changes with adherence to coding standards:
   - Formatting with `black`
   - Sorting imports with `isort`
   - Ensuring code passes `flake8` and `mypy` checks
4. Writing tests for new functionality
5. Submitting a pull request to the main repository

The specific code formatting and quality tools with pinned versions in `requirements.txt` indicate a strong emphasis on code quality and consistency.

Sources: [requirements.txt:1-4]()

## Summary

This document has provided the essential information needed for developing and troubleshooting TorchDynamo based on the repository's configuration files. The key aspects covered include environment setup, project structure, CI/CD processes, and common troubleshooting approaches. For more detailed information about specific components, refer to the relevant sections in [Core Components](#2).

---

# Page: Setup and Installation

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for setting up and installing TorchDynamo for development purposes. For general usage of TorchDynamo in PyTorch, see [Integration with PyTorch](#1.2), as TorchDynamo is now integrated into the PyTorch core library and accessible via `torch.compiler`.

## Requirements

Before installing TorchDynamo for development, ensure your system meets the following requirements:

| Requirement | Version/Details |
|-------------|----------------|
| Python      | >= 3.7, < 3.11 |
| PyTorch     | >= 1.13.0      |
| Operating System | Linux, macOS, Windows |

### Required Dependencies

TorchDynamo depends on several libraries which are defined in the setup configuration:

```
- torch (>= 1.13.0)
- numpy
- tabulate
- pyyaml
- dill
- jinja2
- networkx
- sympy
```

Sources: [setup.py:31-40]()

## Installation Options

TorchDynamo installation varies depending on your use case. Below are the available methods:

```mermaid
flowchart TD
    Start["Installation Options"]
    PyTorch["Using PyTorch Built-in\n(Recommended)"]
    PyPI["Install from PyPI\n(Legacy Support)"]
    Source["Install from Source\n(Development)"]
    
    Start --> PyTorch
    Start --> PyPI
    Start --> Source
    
    PyTorch -->|"import torch._dynamo"| Usage["Use via torch.compiler"]
    PyPI -->|"pip install torchdynamo"| LegacyUsage["Use via torchdynamo package\n(redirects to torch._dynamo)"]
    Source -->|"python setup.py develop"| DevEnv["Development Environment"]
```

Sources: [setup.py:42-60]()

### Using PyTorch Built-in (Recommended)

Since TorchDynamo has been integrated into PyTorch, the recommended approach is to simply install PyTorch >= 1.13.0:

```
pip install torch>=1.13.0
```

Then access TorchDynamo functionality through the `torch.compiler` API.

### Installing from PyPI (Legacy Support)

For backward compatibility, you can install the standalone package which now acts as a shim redirecting to `torch._dynamo`:

```
pip install torchdynamo
```

### Installing from Source (Development)

For development purposes, follow these steps:

1. Clone the repository:
   ```
   git clone https://github.com/pytorch/torchdynamo.git
   cd torchdynamo
   ```

2. Install development dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Install in development mode:
   ```
   python setup.py develop
   ```

Sources: [setup.py:24-29](), [requirements.txt:1-15]()

## Development Environment Setup

When setting up TorchDynamo for development, you'll need both runtime and development dependencies.

```mermaid
graph TD
    subgraph "Development Environment"
        PythonEnv["Python Environment\n(3.7-3.10)"]
        
        subgraph "Dependencies"
            RuntimeDeps["Runtime Dependencies"]
            DevDeps["Development Dependencies"]
        end
        
        subgraph "Repository Structure"
            TorchDynamo["torchdynamo/"]
            TorchInductor["torchinductor/"]
            Benchmarks["benchmarks/"]
            Tests["tests/"]
        end
    end
    
    PythonEnv --> RuntimeDeps
    PythonEnv --> DevDeps
    
    RuntimeDeps --> TorchDynamo
    RuntimeDeps --> TorchInductor
    DevDeps --> Benchmarks
    DevDeps --> Tests
```

### Development Dependencies

These tools are required for development, testing, and benchmarking:

| Category | Packages |
|----------|----------|
| Code Formatting | black, flake8, isort |
| Type Checking | mypy |
| Testing | pytest, expecttest |
| Build Tools | ninja |
| Other | click, networkx, numpy, pyyaml, sympy, filelock |

Sources: [requirements.txt:1-15]()

### Running Tests

After setting up your development environment, you can run the tests to verify your setup.

## Packaging Structure

When installed, TorchDynamo includes the following package components:

```mermaid
graph TD
    TorchDynamo["torchdynamo Package"]
    TorchInductor["torchinductor Package"]
    
    TorchDynamo -->|"Redirects to"| PyTorch["torch._dynamo"]
    TorchInductor -->|"Provides"| CodeGen["Code Generation"]
    
    subgraph "Package Data"
        HeaderFiles["*.h files"]
        Templates["*.j2 templates"]
    end
    
    TorchInductor --> CodeGen
    CodeGen --> HeaderFiles
    CodeGen --> Templates
```

The package includes:
- The main `torchdynamo` module (now redirecting to `torch._dynamo`)
- The `torchinductor` module
- Code generation templates and header files

When installed in development mode, benchmarking tools are also included:
- `benchmarks`
- `benchmarks.microbenchmarks`

Sources: [setup.py:17-29](), [setup.py:56-58]()

## Verifying Installation

To verify that TorchDynamo is correctly installed and functional, you can run:

```python
import torch

# Verify TorchDynamo is available
print(torch._dynamo.__version__)  # If using PyTorch built-in
# OR
import torchdynamo  # Should redirect to torch._dynamo if using the legacy package

# Create a simple function
def add(x, y):
    return x + y

# Compile it with TorchDynamo
compiled_add = torch.compiler(add)

# Test it
x = torch.randn(3, 3)
y = torch.randn(3, 3)
result = compiled_add(x, y)
print("Success!" if torch.allclose(result, x + y) else "Failed!")
```

## Common Setup Issues

### Python Version Incompatibility

TorchDynamo supports Python versions from 3.7 to 3.10. If you encounter issues, verify your Python version with:
```
python --version
```

Sources: [setup.py:53]()

### Missing Dependencies

If you encounter import errors, ensure all dependencies are installed:
```
pip install -r requirements.txt
```

### Editor/IDE Configuration

TorchDynamo development works with various editors and IDEs. The repository includes configuration for:
- Visual Studio Code
- PyCharm
- Sublime Text
- Eclipse

Sources: [.gitignore:25-55]()

### Build Artifacts

During development, various build artifacts are generated. These are listed in the `.gitignore` file and should not be committed to the repository.

Sources: [.gitignore:1-14](), [.gitignore:59-72]()

## Conclusion

After completing the setup and installation process, you'll have a functional development environment for TorchDynamo. For information about the CI/CD process for TorchDynamo, see [CI/CD Process](#3.2). If you encounter issues not covered in this guide, refer to [Troubleshooting](#3.3).

---

# Page: CI/CD Process

# CI/CD Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)

</details>



This document describes the Continuous Integration (CI) and Continuous Deployment (CD) processes for TorchDynamo. It covers the testing frameworks, automated workflows, and deployment procedures used to ensure code quality and reliability. For information on development setup, see [Setup and Installation](#3.1), and for troubleshooting build issues, see [Troubleshooting](#3.3).

## CI/CD Overview

TorchDynamo uses CircleCI as its primary CI/CD platform. The CI/CD process ensures that all code changes are tested, validated, and deployed consistently. 

```mermaid
flowchart TD
    PR["Pull Request"]
    CI["CI Workflow"]
    CodeReview["Code Review"]
    Merge["Merge to Main"]
    CD["CD Workflow"]
    Release["Release Process"]
    
    PR --> CI
    CI --> CodeReview
    CodeReview --> Merge
    Merge --> CD
    CD --> Release
    
    subgraph "CI Process"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        LintChecks["Lint & Style Checks"]
        BuildChecks["Build Verification"]
        
        CI --> UnitTests
        CI --> IntegrationTests
        CI --> LintChecks
        CI --> BuildChecks
    end
    
    subgraph "CD Process"
        VersionBump["Version Bumping"]
        DocGen["Documentation Generation"]
        PackageBuilding["Package Building"]
        PyTorchIntegration["PyTorch Integration"]
        
        CD --> VersionBump
        CD --> DocGen
        CD --> PackageBuilding
        CD --> PyTorchIntegration
    end
```

Sources: [.circleci/config.yml]()

## CircleCI Configuration

TorchDynamo's CircleCI configuration defines the automated workflows for testing and deployment. The configuration file is structured to support the CI/CD pipeline with various jobs and workflows.

### Key Components of CircleCI Configuration

The CircleCI configuration consists of:

1. **Commands**: Reusable command sequences for common operations
2. **Jobs**: Individual units of work that run in isolated environments
3. **Workflows**: Sequences of jobs that define the CI/CD pipeline

```mermaid
flowchart TD
    Config["CircleCI Config"]
    Commands["Commands"]
    Jobs["Jobs"]
    Workflows["Workflows"]
    
    Config --> Commands
    Config --> Jobs
    Config --> Workflows
    
    subgraph "Commands"
        Setup["setup_environment"]
        Install["install_dependencies"]
        RunTests["run_tests"]
    end
    
    subgraph "Jobs"
        Lint["lint"]
        Test["test"]
        Build["build"]
        Deploy["deploy"]
    end
    
    subgraph "Workflows"
        CI_Flow["ci"]
        CD_Flow["cd"]
    end
    
    Jobs --> Workflows
    Commands --> Jobs
```

Sources: [.circleci/config.yml]()

## Testing Strategy

TorchDynamo's testing strategy involves multiple test types to ensure comprehensive coverage of functionality and compatibility.

### Test Types

| Test Type | Purpose | Run Frequency |
|-----------|---------|---------------|
| Unit Tests | Test individual components in isolation | Every PR |
| Integration Tests | Test component interactions | Every PR |
| Performance Tests | Benchmark performance against baselines | Every PR |
| Compatibility Tests | Test across Python versions and PyTorch versions | Daily |
| Backend Tests | Test compatibility with different backends | Weekly |

### Test Environment Matrix

The CI system runs tests across a matrix of environments to ensure compatibility:

| Dimension | Variations |
|-----------|------------|
| Python Version | 3.7, 3.8, 3.9, 3.10 |
| PyTorch Version | Stable, Nightly |
| Operating System | Linux, macOS, Windows |
| CUDA Version | None, 11.3, 11.6, 11.7 |
| Compiler | GCC, Clang, MSVC |

## Integration with PyTorch

As TorchDynamo has been integrated into the PyTorch core library, its CI/CD process is closely tied to the PyTorch CI/CD system.

```mermaid
flowchart TD
    TorchDynamoRepo["TorchDynamo Repository"]
    PyTorchRepo["PyTorch Repository"]
    TorchDynamoCI["TorchDynamo CI"]
    PyTorchCI["PyTorch CI"]
    IntegrationTests["Integration Tests"]
    
    TorchDynamoRepo --> TorchDynamoCI
    TorchDynamoCI --> IntegrationTests
    PyTorchRepo --> PyTorchCI
    PyTorchCI --> IntegrationTests
    
    subgraph "Integration Points"
        torchDynamoModule["torch._dynamo Module"]
        torchCompilerAPI["torch.compiler API"]
        torchInductorModule["torch._inductor Module"]
    end
    
    IntegrationTests --> torchDynamoModule
    IntegrationTests --> torchCompilerAPI
    IntegrationTests --> torchInductorModule
```

Sources: [.circleci/config.yml]()

## Release Process

TorchDynamo follows a systematic release process to ensure that new versions are stable and well-documented.

### Release Workflow

1. **Version Bump**: Update version numbers in configuration files
2. **Changelog Generation**: Generate a changelog from commit messages and PR descriptions
3. **Documentation Update**: Update documentation to reflect new changes
4. **Package Building**: Build distribution packages
5. **Testing**: Run tests against the built packages
6. **PyPI Publication**: Publish packages to PyPI
7. **PyTorch Integration**: Integrate the release into PyTorch

### Release Frequency

- **Patch Releases**: Bug fixes and minor improvements, as needed
- **Minor Releases**: New features and improvements, approximately monthly
- **Major Releases**: Significant changes, aligned with PyTorch releases

## Best Practices for Contributors

Contributors should follow these guidelines to ensure their changes pass CI/CD checks:

1. **Run Local Tests**: Before submitting a PR, run the test suite locally
2. **Follow Coding Standards**: Adhere to the project's style guide
3. **Write Tests**: Add tests for new features or bug fixes
4. **Update Documentation**: Update relevant documentation
5. **Check CI Results**: Monitor CI results after submitting a PR
6. **Address Review Comments**: Respond to code review comments promptly

## CI/CD Monitoring and Maintenance

The CI/CD system is regularly monitored and maintained to ensure it remains effective:

### Monitoring Activities

| Activity | Frequency | Responsibility |
|----------|-----------|----------------|
| CI Job Success Rate Analysis | Weekly | CI Maintainers |
| Test Coverage Analysis | Weekly | Test Maintainers |
| Build Performance Analysis | Monthly | CI Maintainers |
| Environment Update Evaluation | Quarterly | Infrastructure Team |

### Maintenance Tasks

- **Update CI Dependencies**: Keep CI dependencies up to date
- **Review and Optimize Workflows**: Periodically review and optimize CI/CD workflows
- **Update Test Environments**: Keep test environments up to date with new Python and PyTorch versions
- **Archive Old Artifacts**: Archive old build artifacts to save storage

## Conclusion

The CI/CD process for TorchDynamo ensures that code changes are thoroughly tested and smoothly integrated into the PyTorch ecosystem. By following a comprehensive testing strategy and maintaining a structured release process, the project maintains high code quality and stability.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/TROUBLESHOOTING.md](documentation/TROUBLESHOOTING.md)

</details>



This page provides a structured approach to diagnosing and resolving common issues when working with TorchDynamo. For information about setting up the development environment, see [Setup and Installation](#3.1), and for information about continuous integration processes, see [CI/CD Process](#3.2).

## Official Documentation Reference

The detailed official troubleshooting guide for TorchDynamo is maintained on the PyTorch website. When the content here doesn't address your specific issue, refer to the official guide.

Sources: [documentation/TROUBLESHOOTING.md:1-2]()

## TorchDynamo Compilation Pipeline and Failure Points

Understanding where failures can occur in the TorchDynamo pipeline is essential for effective troubleshooting.

### Compilation Pipeline Diagram

```mermaid
flowchart TD
    UserCode["User PyTorch Code"]
    
    subgraph "Compilation Phase"
        BytecodeAnalysis["bytecode_analysis.py"]
        BytecodeTransform["bytecode_transformation.py"]
        SymbolicConvert["symbolic_convert.py"]
        FXGraph["output_graph.py"]
    end
    
    subgraph "Runtime Phase"
        GuardCheck["guards.py"]
        Execution["Optimized Execution"]
        Fallback["Fallback (resume_execution.py)"]
    end
    
    subgraph "Backend"
        BackendCompile["Backend Compiler"]
    end
    
    UserCode --> BytecodeAnalysis
    BytecodeAnalysis --> BytecodeTransform
    BytecodeTransform --> SymbolicConvert
    SymbolicConvert --> FXGraph
    FXGraph --> BackendCompile
    BackendCompile --> GuardCheck
    
    GuardCheck -->|"Guards Pass"| Execution
    GuardCheck -->|"Guards Fail"| Fallback
    
    BytecodeAnalysis -.->|"Failure"| F1["Unsupported Python construct"]
    BytecodeTransform -.->|"Failure"| F2["Bytecode transformation error"]
    SymbolicConvert -.->|"Failure"| F3["Unsupported PyTorch operation"]
    FXGraph -.->|"Failure"| F4["Graph generation failure"]
    BackendCompile -.->|"Failure"| F5["Backend compilation error"]
    GuardCheck -.->|"Failure"| F6["Dynamic condition changed"]
    Execution -.->|"Failure"| F7["Runtime execution error"]
```

## Common Issues by Component

### Error Mapping Diagram

```mermaid
flowchart TD
    subgraph "Error Symptoms"
        E1["Unsupported Construct Error"]
        E2["Graph Break"]
        E3["Backend Compilation Error"]
        E4["Guard Failure"]
        E5["Performance Problem"]
        E6["Memory Error"]
        E7["Type/Shape Mismatch"]
    end
    
    subgraph "Code Components"
        C1["torch._dynamo.bytecode_analysis"]
        C2["torch._dynamo.skipfiles"]
        C3["torch._dynamo.symbolic_convert"]
        C4["torch._dynamo.convert_frame"]
        C5["torch._dynamo.guards"]
        C6["torch._dynamo.eval_frame"]
        C7["torch._inductor"]
    end
    
    E1 --> C1
    E1 --> C2
    E2 --> C3
    E2 --> C4
    E3 --> C7
    E4 --> C5
    E5 --> C6
    E5 --> C7
    E6 --> C7
    E7 --> C3
    E7 --> C5
```

## Diagnostic Techniques

### Enabling Verbose Logging

TorchDynamo provides various logging options to help diagnose issues:

```python
# Enable verbose logging
torch._dynamo.config.verbose = True

# Log guard failures
torch._dynamo.config.log_guard_failures = True

# Print the generated graphs
torch._dynamo.config.print_graphs = True
```

### Tracing Compilation Process

To understand where compilation is failing:

```python
# Use explain to see the compilation process
import torch._dynamo as dynamo
dynamo.explain(model, input_args)
```

### Diagnosing Guard Failures

Guard failures are a common source of performance issues:

```python
# Count and analyze guard failures
stats = torch._dynamo.utils.guard_failures_statistics()
print(stats)
```

## Common Issues and Solutions

### 1. Unsupported Python Constructs

| Symptom | Cause | Solution |
|---------|-------|----------|
| Error mentioning unsupported Python feature | TorchDynamo can't compile certain Python constructs | Refactor code to use supported patterns or use `torch.compiler.disable()` |

### 2. Graph Breaks

| Symptom | Cause | Solution |
|---------|-------|----------|
| Warning about graph break | Unsupported operation or external call | Check for unsupported operations, consider using `torch.fx.wrap` |

### 3. Guard Failures

| Symptom | Cause | Solution |
|---------|-------|----------|
| Frequent recompilation | Dynamic shapes or conditions changing | Stabilize input shapes, reduce dynamic behavior |

### 4. Backend Compilation Errors

| Symptom | Cause | Solution |
|---------|-------|----------|
| Error from backend compiler | Unsupported operation for specific backend | Try different backend, simplify operations |

### 5. Performance Issues

| Symptom | Cause | Solution |
|---------|-------|----------|
| Slower than expected | Excessive recompilation, suboptimal compilation | Profile with `torch.profiler`, check guard statistics |

## Systematic Troubleshooting Process

```mermaid
flowchart TD
    Start["Identify Issue"] --> Classify["Classify Issue Type"]
    
    Classify --> CompileTime["Compilation Error"]
    Classify --> Runtime["Runtime Error"]
    Classify --> Performance["Performance Issue"]
    
    CompileTime --> EnableVerbose["Enable verbose logging"]
    EnableVerbose --> UseExplain["Use dynamo.explain()"]
    UseExplain --> IdentifyComponent["Identify problematic component"]
    
    Runtime --> CheckGuards["Check guard failures"]
    CheckGuards --> MinimalRepro["Create minimal reproduction"]
    
    Performance --> Profile["Profile execution"]
    Profile --> AnalyzeGuards["Analyze guard failures"]
    
    IdentifyComponent --> CommonSolutions["Apply appropriate solution"]
    MinimalRepro --> CommonSolutions
    AnalyzeGuards --> CommonSolutions
    
    CommonSolutions --> Resolved["Issue Resolved?"]
    
    Resolved -->|"Yes"| End["End"]
    Resolved -->|"No"| FallbackOption["Use fallback options"]
    
    FallbackOption --> DisableCompilation["Disable TorchDynamo for problematic section"]
    FallbackOption --> TryDifferentBackend["Try different backend"]
    FallbackOption --> ConsultDocs["Consult official documentation"]
```

## Fallback Options

When troubleshooting doesn't resolve the issue, you can use these fallback approaches:

### 1. Disable Compilation for Specific Sections

```python
with torch.compiler.disable():
    # Code that causes problems with TorchDynamo
    result = problematic_function(inputs)
```

### 2. Try Different Backends

```python
# Try a different backend
optimized_model = torch.compile(
    model, 
    backend="inductor"  # or "eager", "aot_eager", etc.
)
```

### 3. Adjust Compilation Options

```python
# Modify compilation behavior
optimized_model = torch.compile(
    model,
    mode="reduce-overhead",  # or "max-autotune"
    fullgraph=False  # Allow partial graph compilation
)
```

## Advanced Debugging Techniques

For developers working on TorchDynamo itself:

1. **Inspecting Generated Guards**:
   - Set `torch._dynamo.config.debug_guard_failures = True`
   - Examine guard expressions to understand compilation conditions

2. **Analyzing Bytecode Transformation**:
   - Use `torch._dynamo.bytecode_analysis.print_bytecode(func)` to examine bytecode
   - Compare original and transformed bytecode

3. **Profiling Inductor-Generated Code**:
   - Set `TORCH_COMPILE_DEBUG=1` environment variable
   - Examine generated C++/CUDA code in `/tmp/` directory

## Backend-Specific Troubleshooting

### TorchInductor Issues

If using the TorchInductor backend (the default for `torch.compile`), consider these specific troubleshooting steps:

1. Check for unsupported operations
2. Examine memory usage patterns
3. Look for fusion opportunities or limitations
4. Verify kernel generation and execution