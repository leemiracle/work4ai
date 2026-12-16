<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/torchdynamo · page 2 Core Components · fetched 2026-11-17 -->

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

