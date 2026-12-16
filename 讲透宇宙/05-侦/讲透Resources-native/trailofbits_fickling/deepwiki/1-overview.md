<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/fickling · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fickling/__init__.py](fickling/__init__.py)

</details>



This document introduces fickling, a comprehensive Python library for analyzing, manipulating, and securing Python pickle object serializations. Fickling provides both static analysis capabilities for detecting malicious content and runtime protection mechanisms for preventing the execution of unsafe pickle files, with specialized support for machine learning model security.

For specific installation instructions and setup details, see [Installation and Setup](#1.2). For immediate usage examples, see [Quick Start Guide](#1.1). For detailed information about the migration from deprecated modules, see [Module Deprecation Guide](#6.1).

## What is Fickling

Fickling is a decompiler, static analyzer, and bytecode rewriter for Python pickle files that can detect, analyze, reverse engineer, and create malicious pickle-based files. It implements a custom symbolic execution engine for the Python Pickle Machine virtual machine, allowing safe analysis of potentially dangerous serialized data without executing malicious code.

The library serves two primary use cases:
1. **Security Analysis**: Protecting applications from malicious pickle files through static analysis and runtime hooks
2. **Research & Forensics**: Reverse engineering, decompiling, and manipulating pickle files for security research

Sources: [README.md:1-8](), [README.md:235-241]()

## Core Architecture

The following diagram shows fickling's core architecture with actual code entities and their relationships:

```mermaid
graph TB
    subgraph "Core Pickle Engine"
        Pickled["fickling.fickle.Pickled<br/>Main pickle parser class"]
        load_method["Pickled.load()<br/>Static method for loading"]
        ast_prop["Pickled.ast<br/>Python AST property"]
        opcodes_prop["Pickled.opcodes<br/>Pickle opcodes property"]
    end
    
    subgraph "Security Layer"
        is_likely_safe["fickling.analysis.is_likely_safe()<br/>Safety analysis function"]
        UnsafeFileError["fickling.exception.UnsafeFileError<br/>Security exception class"]
        activate_safe_ml["fickling.hook.activate_safe_ml_environment()<br/>ML protection hook"]
        always_check["fickling.hook.always_check_safety()<br/>Global safety hook"]
    end
    
    subgraph "User API"
        fickling_load["fickling.load()<br/>Safe loading function"]
        check_safety_ctx["fickling.check_safety()<br/>Context manager"]
        cli_main["fickling.cli.main()<br/>CLI entry point"]
        __main__["fickling.__main__<br/>Entry point module"]
    end
    
    subgraph "Specialized Modules"
        PyTorchModelWrapper["fickling.pytorch.PyTorchModelWrapper<br/>PyTorch model handler"]
        polyglot_formats["fickling.polyglot<br/>Format detection"]
        tracing["fickling.tracing<br/>Execution tracing"]
    end
    
    load_method --> Pickled
    Pickled --> ast_prop
    Pickled --> opcodes_prop
    
    fickling_load --> Pickled
    fickling_load --> is_likely_safe
    is_likely_safe --> UnsafeFileError
    
    check_safety_ctx --> always_check
    activate_safe_ml --> always_check
    
    cli_main --> Pickled
    cli_main --> is_likely_safe
    cli_main --> tracing
    
    __main__ --> cli_main
    
    PyTorchModelWrapper --> Pickled
    polyglot_formats --> Pickled
    tracing --> Pickled
```

Sources: [fickling/__init__.py:1-6](), [README.md:183-186](), [README.md:47-50]()

## Security Analysis Pipeline

The following diagram illustrates how fickling processes pickle files through its security analysis pipeline:

```mermaid
graph LR
    subgraph "Input Processing"
        pickle_file["Pickle File<br/>(.pkl, .pth, .pt)"]
        fickling_load_func["fickling.loader.load()"]
        Pickled_load["fickling.fickle.Pickled.load()"]
    end
    
    subgraph "Analysis Engine"
        opcode_extraction["Opcode Extraction<br/>Pickled.opcodes"]
        ast_generation["AST Generation<br/>Pickled.ast"]
        is_likely_safe_func["fickling.analysis.is_likely_safe()"]
    end
    
    subgraph "Security Checks"
        static_analysis["Static Pattern Analysis<br/>Dangerous imports/calls"]
        ml_allowlist["ML Library Allowlist<br/>pytorch, numpy, sklearn"]
        severity_assessment["Severity Classification<br/>LIKELY_SAFE, SUSPICIOUS, LIKELY_UNSAFE"]
    end
    
    subgraph "Protection Actions"
        safe_data["Return Deserialized Data"]
        UnsafeFileError_exc["Raise UnsafeFileError<br/>with analysis details"]
        hook_intercept["Hook Interception<br/>pickle.load() override"]
    end
    
    pickle_file --> fickling_load_func
    pickle_file --> Pickled_load
    fickling_load_func --> Pickled_load
    
    Pickled_load --> opcode_extraction
    Pickled_load --> ast_generation
    opcode_extraction --> is_likely_safe_func
    ast_generation --> is_likely_safe_func
    
    is_likely_safe_func --> static_analysis
    is_likely_safe_func --> ml_allowlist
    static_analysis --> severity_assessment
    ml_allowlist --> severity_assessment
    
    severity_assessment --> safe_data
    severity_assessment --> UnsafeFileError_exc
    fickling_load_func --> hook_intercept
    hook_intercept --> UnsafeFileError_exc
```

Sources: [README.md:70-116](), [README.md:126-150](), [fickling/__init__.py:2-5]()

## Key Components and Features

| Component | Module Path | Primary Function | Key Classes/Functions |
|-----------|-------------|------------------|----------------------|
| **Core Parser** | `fickling.fickle` | Pickle parsing and AST generation | `Pickled`, `Pickled.load()`, `Pickled.ast` |
| **Security Analysis** | `fickling.analysis` | Static malicious content detection | `is_likely_safe()`, severity classification |
| **Runtime Protection** | `fickling.hook` | Intercept pickle.load calls | `always_check_safety()`, `activate_safe_ml_environment()` |
| **Safe Loading** | `fickling.loader` | Validated pickle loading | `load()` function with safety checks |
| **Context Management** | `fickling.context` | Scoped protection | `check_safety()` context manager |
| **ML Security** | `fickling.ml` | Machine learning model validation | ML library allowlists |
| **CLI Interface** | `fickling.cli` | Command-line tools | `main()`, trace, inject, check-safety |
| **PyTorch Support** | `fickling.pytorch` | PyTorch model handling | `PyTorchModelWrapper` |
| **Exception Handling** | `fickling.exception` | Security exceptions | `UnsafeFileError` |

Sources: [fickling/__init__.py:1-10](), [README.md:10]()

## Usage Patterns

Fickling supports multiple usage patterns depending on the security requirements:

### Security-First Patterns
- **Global Protection**: `fickling.always_check_safety()` - protects all pickle.load calls
- **ML Environment**: `fickling.hook.activate_safe_ml_environment()` - specialized ML model protection
- **Context-Based**: `with fickling.check_safety():` - scoped protection
- **Explicit Loading**: `fickling.load()` - per-file validation

### Analysis Patterns
- **Safety Check**: `fickling.is_likely_safe()` - analyze without loading
- **Decompilation**: `Pickled.load().ast` - convert to Python AST
- **Tracing**: CLI `--trace` option - symbolic execution analysis

### Research Patterns
- **Code Injection**: CLI `--inject` option - create malicious pickles
- **Format Detection**: `PyTorchModelWrapper.formats` - identify file types
- **Polyglot Analysis**: Multi-format file inspection

Sources: [README.md:45-124](), [README.md:159-229]()

## Architecture Integration Points

The library integrates with the Python ecosystem through several key interfaces:

```mermaid
graph TB
    subgraph "Python Standard Library"
        pickle_module["pickle module<br/>Standard serialization"]
        ast_module["ast module<br/>AST processing"]
    end
    
    subgraph "Fickling Core"
        hook_system["fickling.hook<br/>Monkey patching"]
        fickle_engine["fickling.fickle<br/>Custom pickle VM"]
    end
    
    subgraph "ML Ecosystem"
        torch["PyTorch<br/>torch.save/load"]
        numpy_files["NumPy<br/>.npy files"] 
        ml_libraries["ML Libraries<br/>sklearn, tensorflow"]
    end
    
    subgraph "Security Integration"
        exception_handling["Custom Exceptions<br/>UnsafeFileError"]
        analysis_reporting["Analysis Reports<br/>JSON format"]
    end
    
    pickle_module --> hook_system
    hook_system --> fickle_engine
    fickle_engine --> ast_module
    
    torch --> fickle_engine
    numpy_files --> fickle_engine
    ml_libraries --> hook_system
    
    fickle_engine --> exception_handling
    fickle_engine --> analysis_reporting
```

Sources: [README.md:32-37](), [README.md:39-68]()

---

