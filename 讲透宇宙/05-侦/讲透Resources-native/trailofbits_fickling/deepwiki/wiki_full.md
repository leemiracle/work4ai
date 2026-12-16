# Page: Overview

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

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/README.md](example/README.md)
- [example/identify_pytorch_file.py](example/identify_pytorch_file.py)
- [test/test_pytorch.py](test/test_pytorch.py)

</details>



This guide provides essential information for getting started with fickling, covering basic installation, core usage patterns, and the most common API functions. It focuses on practical examples for the primary use cases: securing AI/ML environments and detecting malicious pickle files.

For comprehensive API documentation, see [Python API](#3.1). For command-line usage, see [Command Line Interface](#3.2). For advanced features like code injection and PyTorch polyglots, see [Advanced Topics](#7).

## Installation and Basic Setup

Fickling supports Python 3.9 through 3.13 with minimal dependencies. Install the basic package:

```bash
python -m pip install fickling
```

For PyTorch model support, install with the torch extra:

```bash
python -m pip install fickling[torch]
```

Sources: [README.md:25-37]()

## Primary Usage Workflows

Fickling provides multiple approaches for securing pickle files, each suited to different integration patterns:

### Workflow Overview

```mermaid
graph TD
    subgraph "Entry Points"
        A["`fickling.always_check_safety()`"]
        B["`fickling.check_safety()`"]
        C["`fickling.load()`"]
        D["`fickling.is_likely_safe()`"]
        E["`fickling.hook.activate_safe_ml_environment()`"]
    end
    
    subgraph "Core Analysis Engine"
        F["`fickling.fickle.Pickled`"]
        G["`fickling.analysis`"]
        H["`fickling.ml`"]
    end
    
    subgraph "Protection Mechanisms"
        I["`pickle.load()` hooks"]
        J["`UnsafeFileError` exception"]
        K["ML allowlist validation"]
    end
    
    subgraph "Outputs"
        L["Safe deserialization"]
        M["Security analysis report"]
        N["Exception with analysis details"]
    end
    
    A --> I
    B --> I
    C --> G
    D --> G
    E --> K
    
    I --> F
    G --> F
    K --> H
    
    F --> J
    F --> L
    G --> M
    G --> N
    
    J --> N
    K --> J
```

Sources: [README.md:39-124](), [fickling/__init__.py]()

## Core API Patterns

### Pattern 1: Global Protection (Recommended)

Enable safety checks for all `pickle.load()` calls throughout your application:

```python
import fickling
import pickle

# Enable global protection
fickling.always_check_safety()

# All subsequent pickle.load() calls are now protected
with open("file.pkl", "rb") as f:
    try:
        data = pickle.load(f)
    except fickling.UnsafeFileError as e:
        print(f"Unsafe file detected: {e.info}")
```

This pattern hooks the `pickle` module globally and raises `fickling.exception.UnsafeFileError` for unsafe files.

Sources: [README.md:79-91]()

### Pattern 2: ML Environment Security

Protect AI/ML workflows by validating imports against ML library allowlists:

```python
import fickling
import torch

# Activate ML-specific protection
fickling.hook.activate_safe_ml_environment()

# Safe to load standard ML models
model = torch.load("model.pth")  # Protected by fickling

# Allow additional imports if needed
fickling.hook.activate_safe_ml_environment(also_allow=[
    "custom.preprocessing",
    "my_ml_utils"
])
```

This leverages `fickling.ml` module allowlists and `fickling.hook` runtime protection.

Sources: [README.md:39-68]()

### Pattern 3: Context-Scoped Protection

Apply protection only within specific code blocks:

```python
import fickling
import pickle

with fickling.check_safety():
    # Protected operations
    with open("file.pkl", "rb") as f:
        try:
            data = pickle.load(f)
        except fickling.UnsafeFileError:
            print("Unsafe file!")

# Unprotected operations outside context
pickle.load(open("other_file.pkl", "rb"))
```

Sources: [README.md:94-106]()

### Pattern 4: Single File Analysis

Check and load individual files without global hooks:

```python
import fickling

# Load with safety check
try:
    data = fickling.load("file.pkl")
except fickling.UnsafeFileError as e:
    print(f"Analysis: {e.info['analysis']}")
    print(f"Severity: {e.info['severity']}")

# Check safety without loading
if fickling.is_likely_safe("file.pkl"):
    print("File appears safe")
```

These functions use `fickling.loader` and `fickling.analysis` modules internally.

Sources: [README.md:108-124]()

## API Function Mapping

```mermaid
graph LR
    subgraph "High-Level API Functions"
        API1["`fickling.always_check_safety()`"]
        API2["`fickling.check_safety()`"]
        API3["`fickling.load()`"]
        API4["`fickling.is_likely_safe()`"]
        API5["`fickling.hook.activate_safe_ml_environment()`"]
    end
    
    subgraph "Core Implementation Modules"
        HOOK["`fickling.hook`"]
        LOADER["`fickling.loader`"]
        ANALYSIS["`fickling.analysis`"]
        ML["`fickling.ml`"]
        FICKLE["`fickling.fickle.Pickled`"]
    end
    
    subgraph "Exception System"
        EXC["`fickling.exception.UnsafeFileError`"]
        INFO["Analysis info dict"]
    end
    
    API1 --> HOOK
    API2 --> HOOK
    API3 --> LOADER
    API4 --> ANALYSIS
    API5 --> ML
    
    HOOK --> FICKLE
    LOADER --> FICKLE
    ANALYSIS --> FICKLE
    ML --> FICKLE
    
    FICKLE --> EXC
    EXC --> INFO
```

Sources: [README.md:47-149](), [fickling/__init__.py]()

## Analysis Result Structure

When fickling detects unsafe content, it provides detailed analysis information:

| Field | Description | Example Values |
|-------|-------------|----------------|
| `severity` | Risk level assessment | `"LIKELY_SAFE"`, `"SUSPICIOUS"`, `"LIKELY_UNSAFE"`, `"OVERTLY_MALICIOUS"` |
| `analysis` | Human-readable explanation | `"Call to eval() detected"` |
| `detailed_results` | Structured analysis data | `{"AnalysisResult": {"OvertlyBadEval": "eval(b'data')"}}` |

Sources: [README.md:126-150]()

## Advanced Usage Entry Points

For more complex scenarios, fickling provides additional capabilities:

```python
from fickling.fickle import Pickled
from fickling.pytorch import PyTorchModelWrapper
import fickling.tracing

# Direct pickle manipulation
pickled_obj = Pickled.load(pickle_data)
ast_code = pickled_obj.ast

# PyTorch model analysis  
model_wrapper = PyTorchModelWrapper("model.pth")
formats = model_wrapper.formats

# Execution tracing (CLI: fickling --trace file.pkl)
# Code injection (CLI: fickling --inject "code" file.pkl)
```

For complete documentation of these features, see [Specialized Features](#4) and [Advanced Topics](#7).

Sources: [README.md:159-229](), [example/README.md:1-10]()

## Next Steps

- For production deployment, review [Security Analysis System](#2.2)
- For CLI usage and automation, see [Command Line Interface](#3.2)  
- For PyTorch model security, see [PyTorch Integration](#4.1)
- For advanced manipulation and injection, see [Code Injection and Manipulation](#4.3)

Sources: [README.md:230-256](), [example/README.md:1-10]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the installation procedures, system requirements, and initial configuration for fickling. This includes basic installation, optional dependencies, development setup, and verification procedures. For information about using fickling after installation, see [Quick Start Guide](#1.1). For advanced development workflows and CI/CD setup, see [Build System and CI/CD](#5.2).

## System Requirements and Dependencies

Fickling is designed to run on modern Python environments with minimal external dependencies. The core library requires only Python and a small set of standard library extensions.

### Python Version Support

Fickling supports Python 3.9 through Python 3.13, as specified in [pyproject.toml:21]() and validated in the test matrix [.github/workflows/tests.yml:19-23]().

```mermaid
graph LR
    subgraph "Supported Python Versions"
        PY39["Python 3.9"]
        PY310["Python 3.10"] 
        PY311["Python 3.11"]
        PY312["Python 3.12"]
        PY313["Python 3.13"]
    end
    
    subgraph "Core Dependencies"
        STDLIB["stdlib_list ~= 0.11.1"]
    end
    
    subgraph "Build System"
        FLIT["flit_core >=3.2,<4"]
    end
    
    PY39 --> STDLIB
    PY310 --> STDLIB  
    PY311 --> STDLIB
    PY312 --> STDLIB
    PY313 --> STDLIB
    
    FLIT --> PY39
    FLIT --> PY310
    FLIT --> PY311
    FLIT --> PY312
    FLIT --> PY313
```

**Python Version Support and Core Dependencies**

Sources: [pyproject.toml:21](), [pyproject.toml:20](), [pyproject.toml:1-3](), [.github/workflows/tests.yml]()

### Core Dependencies

The minimal fickling installation requires only one external dependency beyond the Python standard library:

| Dependency | Version Requirement | Purpose |
|------------|-------------------|----------|
| `stdlib_list` | `~= 0.11.1` | Provides lists of Python standard library modules for security analysis |

Sources: [pyproject.toml:20]()

## Basic Installation

### Standard Installation via pip

The most straightforward installation method uses pip to install fickling from PyPI:

```bash
python -m pip install fickling
```

This installs the core fickling package with its minimal dependencies, providing access to:
- The `fickling` command-line interface via [fickling.__main__:main]()
- The Python API through `import fickling`
- Core pickle analysis and security features

Sources: [README.md:28-30](), [pyproject.toml:49-50]()

### Installation Components

```mermaid
graph TB
    subgraph "Installation Result"
        CLI_ENTRY["fickling CLI entry point<br/>fickling.__main__:main"]
        PYTHON_API["Python API<br/>import fickling"]
        CORE_MODULES["Core Modules"]
    end
    
    subgraph "Core Modules Installed"
        FICKLE_MOD["fickling.fickle<br/>Pickle processing engine"]
        ANALYSIS_MOD["fickling.analysis<br/>Security analysis"]
        HOOK_MOD["fickling.hook<br/>Runtime protection"]
        LOADER_MOD["fickling.loader<br/>Safe loading functions"]
        ML_MOD["fickling.ml<br/>ML-specific security"]
        EXCEPTION_MOD["fickling.exception<br/>Error handling"]
    end
    
    CLI_ENTRY --> CORE_MODULES
    PYTHON_API --> CORE_MODULES
    CORE_MODULES --> FICKLE_MOD
    CORE_MODULES --> ANALYSIS_MOD
    CORE_MODULES --> HOOK_MOD
    CORE_MODULES --> LOADER_MOD
    CORE_MODULES --> ML_MOD
    CORE_MODULES --> EXCEPTION_MOD
```

**Components Installed with Basic fickling Package**

Sources: [pyproject.toml:49-50](), [fickling/__init__.py](), [fickling/fickle.py](), [fickling/analysis.py]()

## Optional Dependencies and Extras

Fickling provides several optional dependency groups for extended functionality. These are installed using pip's extras syntax.

### PyTorch Support

For working with PyTorch models and advanced polyglot file analysis:

```bash
python -m pip install fickling[torch]
```

This installs additional dependencies required for PyTorch integration:

| Package | Version | Purpose |
|---------|---------|----------|
| `torch` | `>= 2.1.0` | PyTorch model loading and analysis |
| `torchvision` | `>= 0.16.1` | Computer vision model support |

Sources: [README.md:35-37](), [pyproject.toml:24]()

### Development Environment

For contributors and advanced users who need development tools:

```bash
python -m pip install fickling[dev]
```

This installs comprehensive development dependencies including linting, testing, and build tools:

```mermaid
graph TB
    subgraph "Development Dependencies"
        BUILD_TOOLS["Build Tools<br/>build, twine"]
        LINT_TOOLS["Linting Tools<br/>black, mypy, ruff"]
        TEST_TOOLS["Testing Tools<br/>pytest, pytest-cov, coverage"]
        TORCH_TOOLS["PyTorch Tools<br/>torch, torchvision"]
    end
    
    subgraph "Component Groups"
        DEV_EXTRA["fickling[dev]"]
        LINT_EXTRA["fickling[lint]"]
        TEST_EXTRA["fickling[test]"]
        TORCH_EXTRA["fickling[torch]"]
    end
    
    DEV_EXTRA --> BUILD_TOOLS
    DEV_EXTRA --> LINT_EXTRA
    DEV_EXTRA --> TEST_EXTRA
    DEV_EXTRA --> TORCH_EXTRA
    
    LINT_EXTRA --> LINT_TOOLS
    TEST_EXTRA --> TEST_TOOLS
    TORCH_EXTRA --> TORCH_TOOLS
```

**Development Dependency Structure**

Sources: [pyproject.toml:25-46]()

### Individual Extras

You can also install specific functionality groups individually:

| Extra | Command | Purpose |
|-------|---------|----------|
| `lint` | `pip install fickling[lint]` | Code quality and type checking tools |
| `test` | `pip install fickling[test]` | Testing framework and coverage tools |
| `examples` | `pip install fickling[examples]` | Dependencies for running examples |

Sources: [pyproject.toml:25-47]()

## Installation Verification

### Command Line Interface Verification

After installation, verify the CLI is working correctly:

```bash
fickling --help
```

This should display the help message and available command options, confirming that the [fickling.__main__:main]() entry point is properly configured.

### Python API Verification  

Test the Python API installation:

```python
import fickling
print(fickling.__version__)

# Test basic functionality
result = fickling.is_likely_safe("test.pkl")  # Returns boolean
```

### Core Module Import Test

Verify that core modules are accessible:

```python
# Test core modules
from fickling.fickle import Pickled
from fickling.analysis import Analyzer  
from fickling.hook import activate_safe_ml_environment
from fickling.loader import load
```

Sources: [README.md:47-51](), [README.md:121-124]()

## Development Setup

For contributors or users needing to modify fickling, additional setup steps enable the full development workflow.

### Development Installation

Clone the repository and install in development mode:

```bash
git clone https://github.com/trailofbits/fickling.git
cd fickling
python -m pip install -e .[dev]
```

### Build System Configuration

Fickling uses `flit_core` as its build backend, configured in [pyproject.toml:1-3](). The development environment includes build tools for creating distribution packages:

```bash
# Build source and wheel distributions
python -m build
```

### Development Tools Configuration

The development installation includes pre-configured tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `ruff` | Linting and formatting | [pyproject.toml:81-88]() |
| `black` | Code formatting | [pyproject.toml:57-58]() |
| `mypy` | Static type checking | [pyproject.toml:64-79]() |
| `pytest` | Testing framework | [pyproject.toml:32-39]() |

Sources: [pyproject.toml:25-31](), [pyproject.toml:57-88]()

## Configuration Options

### Runtime Hook Configuration

Fickling provides global configuration options for security hooks and analysis behavior. These are typically configured at runtime rather than installation time:

```python
# Global ML environment protection
fickling.hook.activate_safe_ml_environment()

# Global safety checking
fickling.always_check_safety()
```

### Environment Variables

Fickling respects standard Python environment variables and packaging conventions but does not require any fickling-specific environment variables for basic operation.

Sources: [README.md:47-51](), [README.md:82-84]()

### CLI Configuration

The command-line interface is configured through [pyproject.toml:49-50]() and provides access to all fickling functionality without additional configuration files.

Sources: [pyproject.toml:49-50](), [fickling/__main__.py](), [fickling/cli.py]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/fickle.py](fickling/fickle.py)

</details>



This document covers the fundamental systems that power fickling's pickle analysis and manipulation capabilities. This includes the opcode interpretation engine, AST generation system, and core data structures that enable both security analysis and code injection features.

For information about security analysis algorithms and threat detection, see [Security Analysis System](#2.2). For ML-specific security features, see [ML-Specific Security](#2.3). For runtime protection mechanisms, see [Runtime Protection Hooks](#2.4).

## System Overview

Fickling's core architecture centers around a sophisticated pickle processing engine that can parse, interpret, and manipulate Python pickle bytecode. The system operates by converting pickle opcodes into Abstract Syntax Trees (ASTs), enabling both security analysis and code generation capabilities.

```mermaid
graph TB
    subgraph "Input Processing"
        INPUT["Pickle Bytecode"]
        STREAM["make_stream()"]
        GENOPS["pickletools.genops()"]
    end
    
    subgraph "Core Engine"
        OPCODES["Opcode Classes"]
        PICKLED["Pickled Container"]
        INTERPRETER["Interpreter"]
        STACK["Stack[ast.expr]"]
        MEMORY["Memory Dict"]
    end
    
    subgraph "Output Generation"
        AST_MODULE["ast.Module"]
        PROPERTIES["ASTProperties"]
        BYTECODE["Modified Bytecode"]
    end
    
    INPUT --> STREAM
    STREAM --> GENOPS
    GENOPS --> OPCODES
    OPCODES --> PICKLED
    PICKLED --> INTERPRETER
    INTERPRETER --> STACK
    INTERPRETER --> MEMORY
    INTERPRETER --> AST_MODULE
    AST_MODULE --> PROPERTIES
    PICKLED --> BYTECODE
    
    style PICKLED fill:#ff6b6b
    style INTERPRETER fill:#4ecdc4
    style OPCODES fill:#45b7d1
```

**Core Architecture Data Flow**

Sources: [fickling/fickle.py:685-751](), [fickling/fickle.py:885-974]()

## Opcode System

The opcode system forms the foundation of pickle processing, providing a type-safe representation of pickle bytecode operations. Each opcode class corresponds to a specific pickle operation and knows how to interpret itself and generate equivalent Python AST nodes.

### Opcode Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        OPCODE["Opcode"]
        NOOP["NoOp"]
        CONSTANT["ConstantOpcode"]
        STACK_SLICE["StackSliceOpcode"]
        DYNAMIC["DynamicLength"]
    end
    
    subgraph "Concrete Opcodes"
        GLOBAL["Global"]
        REDUCE["Reduce"]
        MARK["Mark"]
        STOP["Stop"]
        UNICODE["Unicode/BinUnicode"]
        INT["Int/BinInt"]
        TUPLE["Tuple/TupleOne"]
        BUILD["Build"]
    end
    
    subgraph "Opcode Registry"
        OPCODES_BY_NAME["OPCODES_BY_NAME dict"]
        OPCODE_INFO["OPCODE_INFO_BY_NAME dict"]
    end
    
    OPCODE --> NOOP
    OPCODE --> CONSTANT
    OPCODE --> STACK_SLICE
    OPCODE --> DYNAMIC
    
    NOOP --> GLOBAL
    OPCODE --> REDUCE
    OPCODE --> MARK
    OPCODE --> STOP
    CONSTANT --> UNICODE
    CONSTANT --> INT
    STACK_SLICE --> TUPLE
    OPCODE --> BUILD
    
    OPCODE --> OPCODES_BY_NAME
    OPCODES_BY_NAME --> OPCODE_INFO
```

**Opcode Class Hierarchy and Registration System**

The opcode system uses automatic registration through metaclass behavior. When opcode classes are defined, they automatically register themselves in the `OPCODES_BY_NAME` dictionary based on their `name` attribute.

| Base Class | Purpose | Key Methods |
|------------|---------|-------------|
| `Opcode` | Base for all opcodes | `run()`, `encode()`, `__new__()` |
| `ConstantOpcode` | Represents constant values | `validate()`, `new()` |
| `StackSliceOpcode` | Processes stack slices to mark | `run()` with stack_slice parameter |
| `DynamicLength` | Variable-length encoding | `encode_length()`, `validate()` |

Sources: [fickling/fickle.py:51-142](), [fickling/fickle.py:221-260](), [fickling/fickle.py:300-324]()

### Opcode Instantiation and Execution

```mermaid
graph LR
    subgraph "Opcode Creation"
        GENOPS_DATA["genops() output"]
        OPCODE_NEW["Opcode.__new__()"]
        REGISTRY_LOOKUP["OPCODES_BY_NAME lookup"]
        CONCRETE_CLASS["Concrete Opcode Class"]
    end
    
    subgraph "Execution"
        INTERPRETER_STEP["Interpreter.step()"]
        OPCODE_RUN["opcode.run()"]
        STACK_UPDATE["Stack Manipulation"]
        AST_GENERATION["AST Node Creation"]
    end
    
    GENOPS_DATA --> OPCODE_NEW
    OPCODE_NEW --> REGISTRY_LOOKUP
    REGISTRY_LOOKUP --> CONCRETE_CLASS
    
    CONCRETE_CLASS --> INTERPRETER_STEP
    INTERPRETER_STEP --> OPCODE_RUN
    OPCODE_RUN --> STACK_UPDATE
    OPCODE_RUN --> AST_GENERATION
```

**Opcode Instantiation and Execution Flow**

The opcode system uses a factory pattern where `Opcode.__new__()` automatically selects the appropriate concrete class based on the opcode name from `pickletools`.

Sources: [fickling/fickle.py:97-108](), [fickling/fickle.py:944-959]()

## Pickled Container Class

The `Pickled` class serves as the primary container for pickle data and operations. It implements `MutableSequence[Opcode]` and provides both low-level opcode manipulation and high-level code injection capabilities.

### Core Data Structure

```mermaid
graph TB
    subgraph "Pickled Class"
        OPCODES_LIST["_opcodes: List[Opcode]"]
        AST_CACHE["_ast: ast.Module | None"]
        PROPERTIES_CACHE["_properties: ASTProperties | None"]
        INVALID_FLAG["_has_invalid_opcode: bool"]
    end
    
    subgraph "Key Methods"
        LOAD["load() - Parse bytecode"]
        DUMPS["dumps() - Generate bytecode"]
        INSERT_PYTHON["insert_python() - Code injection"]
        AST_PROPERTY["ast property - Get AST"]
        PROPERTIES_PROP["properties property - Get analysis"]
    end
    
    subgraph "Analysis Integration"
        IMPORTS["has_import property"]
        CALLS["has_call property"]
        UNSAFE_IMPORTS["unsafe_imports()"]
        NON_STD_IMPORTS["non_standard_imports()"]
    end
    
    OPCODES_LIST --> LOAD
    OPCODES_LIST --> DUMPS
    OPCODES_LIST --> INSERT_PYTHON
    AST_CACHE --> AST_PROPERTY
    PROPERTIES_CACHE --> PROPERTIES_PROP
    
    AST_PROPERTY --> IMPORTS
    AST_PROPERTY --> CALLS
    PROPERTIES_PROP --> UNSAFE_IMPORTS
    PROPERTIES_PROP --> NON_STD_IMPORTS
```

**Pickled Class Structure and Capabilities**

### Code Injection Methods

The `Pickled` class provides several methods for injecting arbitrary Python code into pickle files:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `insert_python()` | Insert eval/exec calls | `module`, `attr`, `run_first`, `use_output_as_unpickle_result` |
| `append_python()` | Append code at end | `module`, `attr`, `pop_result` |
| `insert_python_obj()` | Insert Python objects | `obj` (int, float, str, bytes, list, dict) |
| `insert_function_call_on_unpickled_object()` | Call function on result | `function_definition`, `compile_code` |

Sources: [fickling/fickle.py:422-490](), [fickling/fickle.py:493-516](), [fickling/fickle.py:528-627]()

## Interpreter System

The `Interpreter` class converts pickle opcodes into Python AST nodes by simulating the pickle virtual machine. It maintains a stack and memory system that mirrors pickle's execution model.

### Interpreter Architecture

```mermaid
graph TB
    subgraph "Interpreter State"
        STACK["Stack[ast.expr | MarkObject]"]
        MEMORY["memory: dict[int, ast.expr]"]
        MODULE_BODY["module_body: ModuleBody"]
        VAR_COUNTER["_var_counter: int"]
        OPCODES_ITER["_opcodes: Iterator[Opcode]"]
    end
    
    subgraph "Execution Methods"
        RUN["run() - Execute all opcodes"]
        STEP["step() - Execute one opcode"]
        NEW_VARIABLE["new_variable() - Create AST var"]
        TO_AST["to_ast() - Generate Module"]
    end
    
    subgraph "Output"
        AST_MODULE["ast.Module"]
        STATEMENTS["List[ast.stmt]"]
        RESULT_VAR["result variable"]
    end
    
    STACK --> STEP
    MEMORY --> STEP
    MODULE_BODY --> STEP
    VAR_COUNTER --> NEW_VARIABLE
    OPCODES_ITER --> STEP
    
    RUN --> STEP
    STEP --> NEW_VARIABLE
    TO_AST --> AST_MODULE
    AST_MODULE --> STATEMENTS
    STATEMENTS --> RESULT_VAR
```

**Interpreter Execution Architecture**

### Stack and Memory Management

The interpreter maintains separate stack and memory systems:

- **Stack**: Holds `ast.expr` nodes and `MarkObject` instances during execution
- **Memory**: Maps memo IDs to AST expressions for pickle's memoization feature
- **ModuleBody**: Collects AST statements as they are generated

```mermaid
graph LR
    subgraph "Stack Operations"
        PUSH["stack.append()"]
        POP["stack.pop()"]
        MARK_OBJ["MarkObject instances"]
    end
    
    subgraph "Memory Operations"
        MEMO_PUT["PUT/BINPUT opcodes"]
        MEMO_GET["GET/BINGET opcodes"]
        MEMO_DICT["memory[id] = expr"]
    end
    
    subgraph "AST Generation"
        NEW_VAR["new_variable()"]
        AST_ASSIGN["ast.Assign creation"]
        MODULE_APPEND["module_body.append()"]
    end
    
    PUSH --> MARK_OBJ
    POP --> NEW_VAR
    MEMO_PUT --> MEMO_DICT
    MEMO_GET --> MEMO_DICT
    NEW_VAR --> AST_ASSIGN
    AST_ASSIGN --> MODULE_APPEND
```

**Stack and Memory Management in Interpreter**

Sources: [fickling/fickle.py:885-974](), [fickling/fickle.py:819-857](), [fickling/fickle.py:859-883]()

## AST Properties Analysis

The `ASTProperties` class performs static analysis on generated AST to extract security-relevant information. It uses the visitor pattern to traverse AST nodes and collect import statements, function calls, and other potentially dangerous constructs.

### Analysis Capabilities

```mermaid
graph TB
    subgraph "ASTProperties Visitor"
        VISITOR["ast.NodeVisitor"]
        VISIT_IMPORT["visit_Import()"]
        VISIT_IMPORT_FROM["visit_ImportFrom()"]
        VISIT_CALL["visit_Call()"]
    end
    
    subgraph "Collected Data"
        IMPORTS_LIST["imports: List[ast.Import | ast.ImportFrom]"]
        CALLS_LIST["calls: List[ast.Call]"]
        NON_SETSTATE["non_setstate_calls: List[ast.Call]"]
        SAFE_IMPORTS["likely_safe_imports: set[str]"]
    end
    
    subgraph "Analysis Methods"
        IS_STD_MODULE["is_std_module()"]
        UNSAFE_CHECK["unsafe pattern detection"]
        STD_LIB_CHECK["stdlib_list integration"]
    end
    
    VISITOR --> VISIT_IMPORT
    VISITOR --> VISIT_IMPORT_FROM
    VISITOR --> VISIT_CALL
    
    VISIT_IMPORT --> IMPORTS_LIST
    VISIT_IMPORT_FROM --> IMPORTS_LIST
    VISIT_CALL --> CALLS_LIST
    VISIT_CALL --> NON_SETSTATE
    
    IS_STD_MODULE --> STD_LIB_CHECK
    IMPORTS_LIST --> UNSAFE_CHECK
    CALLS_LIST --> UNSAFE_CHECK
```

**AST Properties Analysis System**

The analysis identifies potentially dangerous patterns:

- **Unsafe imports**: `os`, `subprocess`, `sys`, `socket`, `eval`, etc.
- **Non-standard imports**: Modules not in Python's standard library
- **Function calls**: Distinguishes between `__setstate__` calls and other function calls

Sources: [fickling/fickle.py:326-348](), [fickling/fickle.py:754-807](), [fickling/fickle.py:43-44]()

## Key Abstractions and Design Patterns

### Factory Pattern for Opcodes
The opcode system uses a factory pattern where `Opcode.__new__()` automatically instantiates the correct concrete class based on the opcode name.

### Visitor Pattern for AST Analysis  
`ASTProperties` extends `ast.NodeVisitor` to traverse and analyze generated AST nodes.

### Mutable Sequence Protocol
`Pickled` implements `MutableSequence[Opcode]` to provide list-like operations for opcode manipulation.

### Lazy Evaluation
Both AST generation and properties analysis use lazy evaluation with caching to avoid redundant computation.

Sources: [fickling/fickle.py:1-1733]()

---

# Page: Pickle Processing Engine

# Pickle Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/fickle.py](fickling/fickle.py)
- [test/test_pickle.py](test/test_pickle.py)

</details>



## Purpose and Scope

The Pickle Processing Engine is the core system in fickling responsible for parsing, interpreting, and manipulating Python pickle files at the opcode level. This engine converts raw pickle bytecode into structured opcode sequences, interprets these opcodes to generate Python Abstract Syntax Trees (AST), and provides mechanisms for modifying pickle contents.

For security analysis of parsed pickles, see [Security Analysis System](#2.2). For ML-specific security features, see [ML-Specific Security](#2.3). For code injection techniques, see [Code Injection and Manipulation](#4.3).

## Core Components Overview

The pickle processing engine consists of three primary components that work together to transform pickle bytecode into analyzable and manipulable Python code:

```mermaid
graph TB
    subgraph "Pickle Processing Engine"
        BYTES["Raw Pickle Bytes"]
        PICKLED["Pickled<br/>fickling.fickle.Pickled<br/>Opcode Container"]
        INTERPRETER["Interpreter<br/>fickling.fickle.Interpreter<br/>AST Generator"]
        AST["Python AST<br/>ast.Module"]
        
        BYTES --> PICKLED
        PICKLED --> INTERPRETER
        INTERPRETER --> AST
        
        subgraph "Opcode System"
            OPCODE_BASE["Opcode<br/>Base Class"]
            GLOBAL["Global<br/>Import Operations"]
            REDUCE["Reduce<br/>Function Calls"]
            CONSTANT["ConstantOpcode<br/>Literal Values"]
            STACK_OPS["StackSliceOpcode<br/>Stack Operations"]
        end
        
        PICKLED --> OPCODE_BASE
        OPCODE_BASE --> GLOBAL
        OPCODE_BASE --> REDUCE
        OPCODE_BASE --> CONSTANT
        OPCODE_BASE --> STACK_OPS
    end
```

Sources: [fickling/fickle.py:358-817]()

## Pickle Loading and Parsing

The pickle loading process transforms raw bytes into a sequence of structured opcode objects through the `Pickled.load()` method:

```mermaid
graph LR
    subgraph "Loading Pipeline"
        INPUT["Buffer | BinaryIO"]
        STREAM["BinaryIO Stream<br/>Pickled.make_stream()"]
        GENOPS["pickletools.genops()<br/>Opcode Generation"]
        OPCODES["List[Opcode]<br/>Structured Opcodes"]
        PICKLED_OBJ["Pickled Object<br/>Ready for Analysis"]
        
        INPUT --> STREAM
        STREAM --> GENOPS
        GENOPS --> OPCODES
        OPCODES --> PICKLED_OBJ
        
        subgraph "Error Handling"
            DECODE_ERROR["PickleDecodeError"]
            EMPTY_ERROR["EmptyPickleError"]
            INVALID_FLAG["has_invalid_opcode"]
        end
        
        GENOPS -.-> DECODE_ERROR
        GENOPS -.-> EMPTY_ERROR
        OPCODES -.-> INVALID_FLAG
    end
```

The loading process handles several key aspects:

| Feature | Implementation | Location |
|---------|---------------|----------|
| Stream Normalization | `make_stream()` converts various input types to `BinaryIO` | [fickling/fickle.py:685-690]() |
| Opcode Parsing | Uses `pickletools.genops()` for low-level parsing | [fickling/fickle.py:707-733]() |
| Data Reconstruction | Reconstructs original bytecode from parsed opcodes | [fickling/fickle.py:710-729]() |
| Error Recovery | Continues parsing on decode errors when `fail_on_decode_error=False` | [fickling/fickle.py:734-741]() |

Sources: [fickling/fickle.py:692-751]()

## Opcode System

The opcode system provides a hierarchical class structure representing all pickle operations. Each opcode class encapsulates both the parsing logic and the interpretation behavior:

```mermaid
graph TB
    subgraph "Opcode Class Hierarchy"
        OPCODE["Opcode<br/>Base Class<br/>fickling.fickle.Opcode"]
        
        NOOP["NoOp<br/>No-operation opcodes"]
        CONSTANT["ConstantOpcode<br/>Literal values"]
        STACK_SLICE["StackSliceOpcode<br/>Stack operations"]
        DYNAMIC["DynamicLength<br/>Variable-length data"]
        
        OPCODE --> NOOP
        OPCODE --> CONSTANT
        OPCODE --> STACK_SLICE
        OPCODE --> DYNAMIC
        
        subgraph "Concrete Opcodes"
            PROTO["Proto<br/>Protocol version"]
            GLOBAL_OP["Global<br/>Module.attribute"]
            REDUCE_OP["Reduce<br/>Function calls"]
            UNICODE_OP["Unicode<br/>String constants"]
            INT_OP["Int<br/>Integer constants"]
            STOP_OP["Stop<br/>End marker"]
        end
        
        NOOP --> PROTO
        OPCODE --> GLOBAL_OP
        OPCODE --> REDUCE_OP
        CONSTANT --> UNICODE_OP
        CONSTANT --> INT_OP
        OPCODE --> STOP_OP
    end
```

### Opcode Registration and Factory Pattern

The opcode system uses a registration mechanism where opcode classes automatically register themselves by name:

- **Registration**: `OPCODES_BY_NAME` dictionary maps opcode names to classes [fickling/fickle.py:39]()
- **Factory Creation**: `Opcode.__new__()` method routes construction to appropriate subclass [fickling/fickle.py:97-108]()
- **Validation**: Each subclass validates against `pickletools` opcode definitions [fickling/fickle.py:125-130]()

### Specialized Opcode Categories

| Category | Base Class | Purpose | Examples |
|----------|------------|---------|----------|
| Constants | `ConstantOpcode` | Literal value opcodes with priority system | `Unicode`, `Int`, `BinFloat` |
| Stack Operations | `StackSliceOpcode` | Operations that consume stack slice to mark | `Tuple`, `List`, `Dict` |
| Dynamic Length | `DynamicLength` | Variable-length data with size encoding | `ShortBinUnicode`, `BinBytes` |
| Integer Constants | `ConstantInt` | Type-safe integer encoding | `BinInt1`, `BinInt2`, `Long4` |

Sources: [fickling/fickle.py:51-298](), [fickling/fickle.py:976-1733]()

## AST Interpretation Engine

The `Interpreter` class converts opcode sequences into Python AST nodes by simulating pickle virtual machine execution:

```mermaid
graph TB
    subgraph "Interpreter Architecture"
        INTERPRETER["Interpreter<br/>fickling.fickle.Interpreter"]
        STACK["Stack[ast.expr | MarkObject]<br/>Execution Stack"]
        MEMORY["dict[int, ast.expr]<br/>Memo Storage"]
        MODULE_BODY["ModuleBody<br/>Statement Collection"]
        
        subgraph "Execution Flow"
            OPCODES["Iterator[Opcode]<br/>Opcode Stream"]
            STEP["step()<br/>Single Opcode Execution"]
            RUN["run()<br/>Full Execution"]
            AST_MODULE["ast.Module<br/>Final Result"]
        end
        
        INTERPRETER --> STACK
        INTERPRETER --> MEMORY
        INTERPRETER --> MODULE_BODY
        
        OPCODES --> STEP
        STEP --> RUN
        RUN --> AST_MODULE
        
        STEP -.-> STACK
        STEP -.-> MEMORY
        STEP -.-> MODULE_BODY
    end
```

### Execution Model

The interpreter maintains several key data structures during execution:

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| Stack | `Stack[ast.expr \| MarkObject]` | Simulates pickle VM stack | [fickling/fickle.py:889]() |
| Memory | `dict[int, ast.expr]` | Pickle memo storage | [fickling/fickle.py:888]() |
| Module Body | `ModuleBody` | Collects generated statements | [fickling/fickle.py:890]() |
| Variable Counter | `int` | Generates unique variable names | [fickling/fickle.py:893]() |

### AST Generation Process

The interpreter converts pickle operations into equivalent Python code:

1. **Opcode Execution**: Each opcode's `run()` method modifies interpreter state [fickling/fickle.py:958]()
2. **Variable Assignment**: Complex operations create intermediate variables [fickling/fickle.py:961-966]()
3. **Statement Collection**: All statements accumulate in `ModuleBody` [fickling/fickle.py:864-874]()
4. **Final Assembly**: Complete AST module constructed at end [fickling/fickle.py:955]()

Sources: [fickling/fickle.py:885-974]()

## Code Injection and Manipulation

The `Pickled` class provides sophisticated methods for injecting arbitrary Python code into pickle files:

```mermaid
graph TB
    subgraph "Code Injection System"
        METHODS["Injection Methods"]
        
        INSERT_PYTHON["insert_python()<br/>Arbitrary code injection"]
        INSERT_EXEC["insert_python_exec()<br/>Execute statements"]
        APPEND_PYTHON["append_python()<br/>Append code at end"]
        INSERT_FUNCTION["insert_function_call_on_unpickled_object()<br/>Function injection"]
        
        METHODS --> INSERT_PYTHON
        METHODS --> INSERT_EXEC
        METHODS --> APPEND_PYTHON
        METHODS --> INSERT_FUNCTION
        
        subgraph "Supporting Infrastructure"
            ENCODE_OBJ["_encode_python_obj()<br/>Object to opcodes"]
            INSERT_OBJ["insert_python_obj()<br/>Insert objects"]
            MAGIC_INT["insert_magic_int()<br/>Marker values"]
        end
        
        INSERT_PYTHON --> ENCODE_OBJ
        INSERT_PYTHON --> INSERT_OBJ
        INSERT_FUNCTION --> MAGIC_INT
    end
```

### Injection Strategies

The injection system supports multiple execution strategies:

| Method | Execution Timing | Result Handling | Use Case |
|--------|------------------|-----------------|----------|
| `insert_python(run_first=True)` | Before original code | Can replace or preserve result | Early payload execution |
| `insert_python(run_first=False)` | After original code | Stack manipulation required | Post-processing |
| `append_python()` | At end of pickle | Side effects only | Logging, cleanup |
| `insert_function_call_on_unpickled_object()` | Wraps unpickled object | Function return becomes result | Object transformation |

### Object Encoding System

The `_encode_python_obj()` method converts Python objects into equivalent opcode sequences:

- **Primitive Types**: Direct constant opcode generation [fickling/fickle.py:387-388]()
- **Lists**: Mark + elements + List opcode [fickling/fickle.py:390-396]()
- **Dictionaries**: Mark + key-value pairs + Dict opcode [fickling/fickle.py:398-410]()
- **Recursive Structures**: Handles nested containers [fickling/fickle.py:395-408]()

Sources: [fickling/fickle.py:422-627](), [fickling/fickle.py:384-420]()

---

# Page: Security Analysis System

# Security Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/analysis.py](fickling/analysis.py)
- [test/test_pickle.py](test/test_pickle.py)

</details>



## Purpose and Scope

The Security Analysis System is fickling's core component for detecting malicious patterns and unsafe operations in pickle files. This system performs static analysis of parsed pickle opcodes to identify security threats, classify their severity, and generate detailed security reports. 

For information about the underlying pickle parsing engine, see [Pickle Processing Engine](#2.1). For ML-specific security features and allowlists, see [ML-Specific Security](#2.3). For runtime protection mechanisms, see [Runtime Protection Hooks](#2.4).

## Core Architecture

The security analysis system is built around a modular architecture where multiple specialized analyzers examine different aspects of pickle files and aggregate their findings into comprehensive security reports.

### Analysis System Architecture

```mermaid
graph TB
    subgraph "Analysis Coordination"
        Analyzer["Analyzer<br/>(with AnalyzerMeta)"]
        AnalysisContext["AnalysisContext<br/>State Management"]
        default_instance["default_instance<br/>Singleton Pattern"]
    end
    
    subgraph "Analysis Plugins"
        Analysis["Analysis<br/>Abstract Base Class"]
        DuplicateProtoAnalysis["DuplicateProtoAnalysis"]
        MisplacedProtoAnalysis["MisplacedProtoAnalysis"] 
        InvalidOpcode["InvalidOpcode"]
        NonStandardImports["NonStandardImports"]
        UnsafeImportsML["UnsafeImportsML"]
        BadCalls["BadCalls"]
        OvertlyBadEvals["OvertlyBadEvals"]
        UnsafeImports["UnsafeImports"]
        UnusedVariables["UnusedVariables"]
    end
    
    subgraph "Results Processing"
        AnalysisResult["AnalysisResult<br/>Individual Finding"]
        AnalysisResults["AnalysisResults<br/>Aggregated Report"]
        Severity["Severity<br/>Enum Classification"]
    end
    
    subgraph "Input Sources"
        Pickled["Pickled<br/>Parsed Pickle File"]
        properties["pickled.properties<br/>Extracted Features"]
    end
    
    Analyzer --> AnalysisContext
    AnalysisContext --> Analysis
    Analysis --> DuplicateProtoAnalysis
    Analysis --> MisplacedProtoAnalysis
    Analysis --> InvalidOpcode
    Analysis --> NonStandardImports
    Analysis --> UnsafeImportsML
    Analysis --> BadCalls
    Analysis --> OvertlyBadEvals
    Analysis --> UnsafeImports
    Analysis --> UnusedVariables
    
    AnalysisContext --> AnalysisResult
    AnalysisResult --> Severity
    AnalysisContext --> AnalysisResults
    
    Pickled --> AnalysisContext
    properties --> Analysis
    
    default_instance --> Analyzer
```

Sources: [fickling/analysis.py:13-21](), [fickling/analysis.py:58-67](), [fickling/analysis.py:126-135]()

### Analysis Registration System

The system uses a metaclass-based plugin architecture where analysis classes automatically register themselves when defined:

```mermaid
graph LR
    subgraph "Plugin Registration"
        AnalysisABC["Analysis ABC<br/>__init_subclass__"]
        ALL_list["Analysis.ALL<br/>Global Registry"]
        auto_register["Automatic Registration<br/>at Class Definition"]
    end
    
    subgraph "Instance Management"
        AnalyzerMeta["AnalyzerMeta<br/>Metaclass"]
        default_instance_prop["default_instance<br/>Property"]
        singleton["Singleton Analyzer<br/>Analysis.ALL"]
    end
    
    AnalysisABC --> auto_register
    auto_register --> ALL_list
    ALL_list --> singleton
    AnalyzerMeta --> default_instance_prop
    default_instance_prop --> singleton
```

Sources: [fickling/analysis.py:126-135](), [fickling/analysis.py:13-21]()

## Analysis Pipeline

The analysis process follows a structured pipeline from input pickle files to security reports:

### Security Analysis Flow

```mermaid
graph TD
    subgraph "Input Processing"
        pickled_file["Pickled File"]
        check_safety["check_safety()<br/>Entry Point"]
        analyzer_selection["Analyzer Selection<br/>default_instance or custom"]
    end
    
    subgraph "Analysis Execution"
        AnalysisContext_init["AnalysisContext<br/>Initialization"]
        analysis_loop["Analysis Loop<br/>context.analyze()"]
        individual_analysis["Individual Analysis<br/>analyze() method"]
        result_aggregation["Result Aggregation<br/>results_by_analysis"]
    end
    
    subgraph "Result Processing"
        AnalysisResults_creation["AnalysisResults<br/>Creation"]
        severity_calc["Severity Calculation<br/>max(r.severity)"]
        output_formatting["Output Formatting<br/>to_string(), to_dict()"]
    end
    
    subgraph "Output Generation"
        console_output["Console Output"]
        json_output["JSON Output<br/>Optional"]
        return_results["Return AnalysisResults"]
    end
    
    pickled_file --> check_safety
    check_safety --> analyzer_selection
    analyzer_selection --> AnalysisContext_init
    AnalysisContext_init --> analysis_loop
    analysis_loop --> individual_analysis
    individual_analysis --> result_aggregation
    result_aggregation --> AnalysisResults_creation
    AnalysisResults_creation --> severity_calc
    severity_calc --> output_formatting
    output_formatting --> console_output
    output_formatting --> json_output
    output_formatting --> return_results
```

Sources: [fickling/analysis.py:393-409](), [fickling/analysis.py:62-67](), [fickling/analysis.py:30-37]()

### Context Management and State Tracking

The `AnalysisContext` class manages analysis state and prevents duplicate reporting:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `pickled` | Reference to parsed pickle file | Direct property access |
| `reported_shortened_code` | Prevents duplicate findings | `shorten_code()` |
| `previous_results` | Accumulates all findings | `analyze()` |
| `results_by_analysis` | Groups results by analysis type | Dictionary mapping |

Sources: [fickling/analysis.py:23-42](), [fickling/analysis.py:43-56]()

## Severity Classification System

The system uses a six-level severity classification to categorize security threats:

### Severity Levels

```mermaid
graph TB
    subgraph "Severity Hierarchy"
        LIKELY_SAFE["LIKELY_SAFE<br/>Level 0<br/>'No Unsafe Operations Discovered'"]
        POSSIBLY_UNSAFE["POSSIBLY_UNSAFE<br/>Level 1<br/>'Possibly Unsafe'"]
        SUSPICIOUS["SUSPICIOUS<br/>Level 2<br/>'Suspicious'"]
        LIKELY_UNSAFE["LIKELY_UNSAFE<br/>Level 3<br/>'Likely Unsafe'"]
        LIKELY_OVERTLY_MALICIOUS["LIKELY_OVERTLY_MALICIOUS<br/>Level 4<br/>'Likely Overtly Malicious'"]
        OVERTLY_MALICIOUS["OVERTLY_MALICIOUS<br/>Level 5<br/>'Overtly Malicious'"]
    end
    
    subgraph "Comparison Operations"
        lt_method["__lt__()<br/>Less Than"]
        gt_method["__gt__()<br/>Greater Than"]
        eq_method["__eq__()<br/>Equal To"]
        severity_property["severity<br/>Integer Value"]
    end
    
    LIKELY_SAFE --> POSSIBLY_UNSAFE
    POSSIBLY_UNSAFE --> SUSPICIOUS
    SUSPICIOUS --> LIKELY_UNSAFE
    LIKELY_UNSAFE --> LIKELY_OVERTLY_MALICIOUS
    LIKELY_OVERTLY_MALICIOUS --> OVERTLY_MALICIOUS
    
    severity_property --> lt_method
    severity_property --> gt_method
    severity_property --> eq_method
```

Sources: [fickling/analysis.py:69-95]()

### Severity Assignment by Analysis Type

| Analysis Class | Typical Severity | Trigger Conditions |
|----------------|------------------|-------------------|
| `DuplicateProtoAnalysis` | `LIKELY_UNSAFE` | Multiple PROTO opcodes |
| `MisplacedProtoAnalysis` | `LIKELY_UNSAFE` | PROTO not at file start |
| `InvalidOpcode` | `LIKELY_UNSAFE` | Corrupted opcode data |
| `NonStandardImports` | `LIKELY_UNSAFE` | Non-stdlib module imports |
| `UnsafeImportsML` | `LIKELY_OVERTLY_MALICIOUS` | Dangerous modules/functions |
| `BadCalls` | `OVERTLY_MALICIOUS` | exec, eval, compile, open |
| `OvertlyBadEvals` | `OVERTLY_MALICIOUS` | Direct malicious calls |
| `UnsafeImports` | `LIKELY_OVERTLY_MALICIOUS` | Known unsafe imports |
| `UnusedVariables` | `SUSPICIOUS` | Variables assigned but unused |

Sources: [fickling/analysis.py:137-348]()

## Individual Analysis Components

### Protocol Validation Analyses

The system validates pickle protocol compliance:

**DuplicateProtoAnalysis** detects multiple PROTO opcodes, which may indicate tampering:

```mermaid
graph LR
    subgraph "Protocol Analysis"
        proto_tracking["Protocol Tracking<br/>had_proto, proto_versions"]
        duplicate_detection["Duplicate Detection<br/>version in proto_versions"]
        severity_assignment["Severity Assignment<br/>LIKELY_UNSAFE"]
    end
    
    proto_tracking --> duplicate_detection
    duplicate_detection --> severity_assignment
```

**MisplacedProtoAnalysis** ensures PROTO opcodes appear at the correct positions for protocol versions ≥2.

Sources: [fickling/analysis.py:137-169](), [fickling/analysis.py:171-184]()

### Import Security Analyses

Multiple analyzers examine different aspects of imports:

```mermaid
graph TB
    subgraph "Import Analysis Categories"
        NonStandardImports["NonStandardImports<br/>non_standard_imports()"]
        UnsafeImports["UnsafeImports<br/>unsafe_imports()"]
        UnsafeImportsML["UnsafeImportsML<br/>UNSAFE_MODULES + UNSAFE_IMPORTS"]
    end
    
    subgraph "Detection Methods"
        stdlib_check["Standard Library Check"]
        blocklist_check["Blocklist Checking"]
        ml_specific_check["ML-Specific Patterns"]
    end
    
    subgraph "Dangerous Modules"
        builtins_modules["builtins, __builtin__"]
        system_modules["os, subprocess, sys"]
        network_modules["socket, urllib"]
        code_modules["code, dill, eval"]
    end
    
    NonStandardImports --> stdlib_check
    UnsafeImports --> blocklist_check
    UnsafeImportsML --> ml_specific_check
    
    ml_specific_check --> builtins_modules
    ml_specific_check --> system_modules
    ml_specific_check --> network_modules
    ml_specific_check --> code_modules
```

Sources: [fickling/analysis.py:195-208](), [fickling/analysis.py:210-275](), [fickling/analysis.py:324-334]()

### Code Execution Analyses

The system detects various forms of code execution:

**BadCalls** and **OvertlyBadEvals** identify direct calls to dangerous functions:
- `exec`, `eval`, `compile`, `open`
- Checks against `non_setstate_calls` and `likely_safe_imports`

**UnusedVariables** uses the `Interpreter` to detect suspicious variable assignments that may be used for code injection.

Sources: [fickling/analysis.py:277-290](), [fickling/analysis.py:292-322](), [fickling/analysis.py:336-348]()

## Results and Reporting

### Result Aggregation and Processing

```mermaid
graph TD
    subgraph "Result Objects"
        AnalysisResult_individual["AnalysisResult<br/>severity, message, analysis_name, trigger"]
        AnalysisResults_aggregate["AnalysisResults<br/>pickled, results tuple"]
    end
    
    subgraph "Result Processing Methods"
        severity_calculation["severity<br/>max(r.severity for r in results)"]
        bool_evaluation["__bool__()<br/>all(map(bool, sorted(results)))"]
        detailed_results["detailed_results()<br/>trigger information"]
    end
    
    subgraph "Output Formats"
        string_output["to_string(verbosity)<br/>Console Format"]
        dict_output["to_dict(verbosity)<br/>JSON Format"]
        json_file_output["JSON File Output<br/>Optional"]
    end
    
    AnalysisResult_individual --> AnalysisResults_aggregate
    AnalysisResults_aggregate --> severity_calculation
    AnalysisResults_aggregate --> bool_evaluation
    AnalysisResults_aggregate --> detailed_results
    
    severity_calculation --> string_output
    severity_calculation --> dict_output
    dict_output --> json_file_output
```

Sources: [fickling/analysis.py:97-125](), [fickling/analysis.py:350-391]()

### Output Format Structure

The system provides structured output in multiple formats:

| Output Method | Use Case | Key Features |
|---------------|----------|--------------|
| `to_string()` | Console display | Filtered by verbosity level |
| `to_dict()` | JSON serialization | Includes detailed_results mapping |
| `detailed_results()` | Forensic analysis | Analysis-to-trigger mapping |

The JSON output includes:
- `severity`: Highest severity level found
- `analysis`: Human-readable analysis summary
- `detailed_results`: Structured trigger information

Sources: [fickling/analysis.py:365-391](), [fickling/analysis.py:404-409]()

### Integration Points

The security analysis system integrates with other fickling components through well-defined interfaces:

- **Entry point**: `check_safety()` function provides the main API
- **CLI integration**: Used by command-line interface for file analysis
- **Testing integration**: Extensively tested in test suite
- **Pickle processing**: Consumes `Pickled` objects from the core engine

Sources: [fickling/analysis.py:393-418](), [test/test_pickle.py:189-191](), [test/test_pickle.py:238-246]()

---

# Page: ML-Specific Security

# ML-Specific Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/ml.py](fickling/ml.py)
- [test/test_unpickler.py](test/test_unpickler.py)

</details>



This document covers fickling's specialized security features designed specifically for machine learning environments. It focuses on the ML allowlist system that validates imports from popular ML libraries, the `FicklingMLUnpickler` class for safe ML model loading, and how these integrate with fickling's broader security analysis framework.

For general security analysis patterns and severity detection, see [Security Analysis System](#2.2). For runtime protection mechanisms, see [Runtime Protection Hooks](#2.4). For PyTorch-specific integration features, see [PyTorch Integration](#4.1).

## Purpose and ML Security Context

Machine learning models often require importing numerous third-party libraries during deserialization. Unlike general pickle files that might contain arbitrary Python objects, ML models typically follow predictable patterns using well-known libraries like PyTorch, NumPy, Transformers, and scikit-learn. Fickling's ML-specific security provides:

- **Curated allowlist** of safe ML library imports with security justifications
- **Specialized unpickler** that enforces ML-specific restrictions
- **Integration** with the broader analysis system for comprehensive security assessment
- **Extensibility** for custom ML environments and additional library support

## ML Allowlist System

### Allowlist Structure and Categories

The core of ML-specific security is the `ML_ALLOWLIST` dictionary, which maps module names to dictionaries of safe imports with explanatory messages.

**ML Allowlist Overview**
```mermaid
graph TB
    subgraph "ML_ALLOWLIST Structure"
        ALLOWLIST["ML_ALLOWLIST"]
        
        subgraph "Core ML Libraries"
            NUMPY["numpy"]
            TORCH["torch"] 
            TRANSFORMERS["transformers"]
            SKLEARN["sklearn"]
        end
        
        subgraph "Deep Learning Frameworks"
            ULTRALYTICS["ultralytics"]
            ACCELERATE["accelerate"]
            TRL["trl"]
        end
        
        subgraph "Standard Library"
            COLLECTIONS["collections"]
            COPYREG["copyreg"]
            IO["_io"]
        end
        
        subgraph "Safety Messages"
            CALLABLE_NEW["CALLABLE_NEW_SAFE_MSG"]
            SIMPLE_CLASS["SIMPLE_CLASS_MSG"]
            ENUM_MSG["ENUM_MSG"]
            DATACLASS_MSG["DATACLASS_MSG"]
        end
    end
    
    ALLOWLIST --> NUMPY
    ALLOWLIST --> TORCH
    ALLOWLIST --> TRANSFORMERS
    ALLOWLIST --> SKLEARN
    ALLOWLIST --> ULTRALYTICS
    ALLOWLIST --> ACCELERATE
    ALLOWLIST --> TRL
    ALLOWLIST --> COLLECTIONS
    ALLOWLIST --> COPYREG
    ALLOWLIST --> IO
    
    NUMPY -.-> CALLABLE_NEW
    TORCH -.-> SIMPLE_CLASS
    TRANSFORMERS -.-> ENUM_MSG
    SKLEARN -.-> DATACLASS_MSG
```

Sources: [fickling/ml.py:37-280]()

### Security Justification Categories

Each allowlist entry includes a detailed security justification explaining why the import is considered safe. These fall into several categories:

| Category | Message Constant | Purpose |
|----------|------------------|---------|
| Callable redirects to `__new__` | `CALLABLE_NEW_SAFE_MSG` | Classes that only construct new objects |
| Simple non-callable classes | `SIMPLE_CLASS_MSG` | Classes without dangerous methods |
| Enumeration types | `ENUM_MSG` | Simple enum definitions |
| Data classes | `DATACLASS_MSG` | Classes for data storage |
| Binding classes | `BINDING_CLASS_MSG` | Language bindings (e.g., Rust) |
| Function safety | `SIMPLE_FUNCTION_MSG` | Non-executable utility functions |

Sources: [fickling/ml.py:7-31]()

### Library Coverage

The allowlist covers major ML ecosystems:

**PyTorch Ecosystem**
- `torch.*` - Core tensor operations, storage classes, device handling
- `torch._utils.*` - Tensor rebuilding utilities  
- `torch.nn.modules.*` - Neural network layers and components
- `torch.storage.*` - Storage loading with nested pickle protection

**Transformers and NLP**
- `transformers.*` - Model configuration, training arguments
- `tokenizers.*` - Safe tokenizer bindings
- `sentence_transformers.*` - Sentence embedding models

**Computer Vision**
- `ultralytics.*` - YOLO model components
- Various CV-specific neural network modules

Sources: [fickling/ml.py:51-280]()

## FicklingMLUnpickler Class

### Core Functionality

The `FicklingMLUnpickler` extends Python's standard `pickle.Unpickler` to enforce ML-specific security restrictions during deserialization.

**ML Unpickler Flow**
```mermaid
graph TB
    subgraph "Unpickling Process"
        START["pickle.load() called"]
        FIND_CLASS["find_class(module, name)"]
        CHECK_MODULE["Check if module in allowlist"]
        CHECK_NAME["Check if name in module allowlist"]
        UNSAFE_MODULE["Raise UnsafeFileError<br/>'Module not whitelisted'"]
        UNSAFE_NAME["Raise UnsafeFileError<br/>'Name not whitelisted'"]
        SAFE_LOAD["super().find_class(module, name)"]
        RETURN["Return class object"]
    end
    
    START --> FIND_CLASS
    FIND_CLASS --> CHECK_MODULE
    CHECK_MODULE -->|"Not in allowlist"| UNSAFE_MODULE
    CHECK_MODULE -->|"In allowlist"| CHECK_NAME
    CHECK_NAME -->|"Not in module allowlist"| UNSAFE_NAME
    CHECK_NAME -->|"In module allowlist"| SAFE_LOAD
    SAFE_LOAD --> RETURN
```

Sources: [fickling/ml.py:315-344]()

### Custom Allowlist Extensions

The unpickler supports extending the allowlist for custom environments:

```python
# Example usage with additional allowed imports
unpickler = FicklingMLUnpickler(
    file, 
    also_allow=["custom_module.CustomClass", "another_module.safe_function"]
)
```

The `also_allow` parameter adds entries to the allowlist with the justification "Import explicitly allowed by user".

Sources: [fickling/ml.py:316-326]()

## Integration with Analysis System

### MLAllowlist Analysis Class

The `MLAllowlist` class integrates with fickling's analysis framework to provide static security analysis of ML imports.

**Analysis Integration Flow**
```mermaid
graph LR
    subgraph "Analysis Pipeline"
        CONTEXT["AnalysisContext"]
        ML_ANALYZER["MLAllowlist.analyze()"]
        IMPORTS["context.pickled.properties.imports"]
        CHECK_MODULE["Check module in ML_ALLOWLIST"]
        CHECK_NAMES["Check imported names"]
        RESULT["AnalysisResult"]
    end
    
    subgraph "Result Types"
        LIKELY_UNSAFE_MOD["LIKELY_UNSAFE<br/>'Module not whitelisted'"]
        LIKELY_UNSAFE_NAME["LIKELY_UNSAFE<br/>'Name not whitelisted'"]
        SAFE["No result (implicitly safe)"]
    end
    
    CONTEXT --> ML_ANALYZER
    ML_ANALYZER --> IMPORTS
    IMPORTS --> CHECK_MODULE
    CHECK_MODULE -->|"Not in allowlist"| LIKELY_UNSAFE_MOD
    CHECK_MODULE -->|"In allowlist"| CHECK_NAMES
    CHECK_NAMES -->|"Name not in allowlist"| LIKELY_UNSAFE_NAME
    CHECK_NAMES -->|"All names safe"| SAFE
    
    LIKELY_UNSAFE_MOD --> RESULT
    LIKELY_UNSAFE_NAME --> RESULT
```

Sources: [fickling/ml.py:283-312]()

### Severity Classification

Both the analyzer and unpickler classify unsafe imports as `Severity.LIKELY_UNSAFE`, which represents the highest risk level in fickling's security model. This ensures that non-whitelisted ML imports are treated as definitive security violations.

Sources: [fickling/ml.py:294, 306]()

## Runtime Protection Integration

The ML security system integrates with fickling's hook system to provide runtime protection. When `hook.activate_safe_ml_environment()` is called, it installs the `FicklingMLUnpickler` as the default unpickler for all pickle operations.

**Test Integration Example**
```mermaid
graph TB
    subgraph "Test Setup Process"
        SETUP["test setUp()"]
        CREATE_FILES["Create test pickle files"]
        ACTIVATE_HOOK["hook.activate_safe_ml_environment()"]
        ALSO_ALLOW["also_allow=['pickle.loads', '_pickle.loads']"]
        TEST_LOAD["pickle.load() operations"]
        TEARDOWN["hook.remove_hook()"]
    end
    
    subgraph "File Types"
        SIMPLE["simple_unsafe.pickle<br/>(os.system call)"]
        NESTED["nested_unsafe.pickle<br/>(nested pickle exploit)"]
        ALLOWED["allowed_unsafe.pickle<br/>(numpy.dtype)"]
    end
    
    SETUP --> CREATE_FILES
    CREATE_FILES --> SIMPLE
    CREATE_FILES --> NESTED  
    CREATE_FILES --> ALLOWED
    CREATE_FILES --> ACTIVATE_HOOK
    ACTIVATE_HOOK --> ALSO_ALLOW
    ALSO_ALLOW --> TEST_LOAD
    TEST_LOAD --> TEARDOWN
```

Sources: [test/test_unpickler.py:42-64]()

## Security Guarantees and Limitations

### Nested Pickle Protection

The ML security system provides protection against nested pickle attacks, where malicious code is embedded within seemingly safe ML library calls. For example, `torch.storage._load_from_bytes` can potentially load arbitrary pickle data, but fickling's ML unpickler catches these nested calls.

### Allowlist Maintenance

The allowlist includes detailed security justifications for each entry, explaining specific reasons why imports are considered safe. These range from simple data classes to complex analysis of potential exploit vectors that are deemed non-exploitable in practice.

### Custom Environment Support

Organizations can extend the allowlist for their specific ML environments while maintaining the core security guarantees. The `also_allow` mechanism provides a controlled way to add trusted imports without modifying the core allowlist.

Sources: [fickling/ml.py:83-89](), [test/test_unpickler.py:95-105]()

---

# Page: Runtime Protection Hooks

# Runtime Protection Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/hook.py](fickling/hook.py)
- [test/test_hook.py](test/test_hook.py)

</details>



This document covers fickling's runtime protection hook system, which provides transparent interception of pickle deserialization operations to enforce security policies. The hooks replace standard Python pickle functions with fickling's safety-checked alternatives at runtime, providing automatic protection for applications that use pickle without requiring code changes.

For information about the underlying security analysis performed by the hooks, see [Security Analysis System](#2.2). For ML-specific allowlist configuration, see [ML-Specific Security](#2.3).

## Hook Architecture Overview

The runtime protection system operates through Python's dynamic module system by replacing functions in the `pickle` and `_pickle` modules. This interception happens transparently to calling code, allowing existing applications to benefit from fickling's security analysis without modification.

## Hook Interception Flow

The following diagram illustrates how hooks intercept pickle operations and route them through fickling's security analysis:

```mermaid
flowchart TB
    subgraph "Application Code"
        APP_LOAD["pickle.load(file)"]
        APP_LOADS["pickle.loads(data)"]
    end
    
    subgraph "Hook Layer"
        HOOK_ACTIVE{"Hook Active?"}
        HOOK_DISPATCH["Hook Dispatcher"]
    end
    
    subgraph "Protection Modes"
        GENERAL_LOAD["loader.load()"]
        ML_UNPICKLER["FicklingMLUnpickler"]
        ORIGINAL["Original pickle.load"]
    end
    
    subgraph "Security Analysis"
        SAFETY_CHECK["Safety Analysis"]
        ML_ALLOWLIST["ML Allowlist Check"]
        RESULT_SAFE["Safe Data"]
        RESULT_UNSAFE["UnsafeFileError"]
    end
    
    APP_LOAD --> HOOK_ACTIVE
    APP_LOADS --> HOOK_ACTIVE
    
    HOOK_ACTIVE -->|"Yes"| HOOK_DISPATCH
    HOOK_ACTIVE -->|"No"| ORIGINAL
    
    HOOK_DISPATCH -->|"General Hook"| GENERAL_LOAD
    HOOK_DISPATCH -->|"ML Environment"| ML_UNPICKLER
    
    GENERAL_LOAD --> SAFETY_CHECK
    ML_UNPICKLER --> ML_ALLOWLIST
    
    SAFETY_CHECK --> RESULT_SAFE
    SAFETY_CHECK --> RESULT_UNSAFE
    ML_ALLOWLIST --> RESULT_SAFE
    ML_ALLOWLIST --> RESULT_UNSAFE
    
    ORIGINAL --> RESULT_SAFE
```

**Sources:** [fickling/hook.py:1-48]()

## Hook Activation Mechanisms

The hook system provides multiple activation functions that establish different levels of protection:

| Function | Target Functions | Protection Mode | Use Case |
|----------|------------------|-----------------|----------|
| `run_hook()` | `pickle.load` only | General safety analysis | Basic pickle security |
| `always_check_safety()` | `pickle.load` only | General safety analysis | Alias for `run_hook()` |
| `activate_safe_ml_environment()` | `pickle.load`, `pickle.loads`, `_pickle.load`, `_pickle.loads` | ML allowlist enforcement | ML model loading |

### General Protection Hook

The general protection hook replaces `pickle.load` with `loader.load`, which performs comprehensive security analysis:

```mermaid
flowchart LR
    subgraph "Hook Activation"
        RUN_HOOK["run_hook()"]
        ALWAYS_CHECK["always_check_safety()"]
    end
    
    subgraph "Function Replacement"
        PICKLE_LOAD["pickle.load"]
        LOADER_LOAD["loader.load"]
    end
    
    subgraph "Security Pipeline"
        ANALYSIS["Security Analysis"]
        SEVERITY["Severity Assessment"]
        DECISION["Allow/Block Decision"]
    end
    
    RUN_HOOK --> PICKLE_LOAD
    ALWAYS_CHECK --> PICKLE_LOAD
    PICKLE_LOAD -.->|"Replaced by"| LOADER_LOAD
    LOADER_LOAD --> ANALYSIS
    ANALYSIS --> SEVERITY
    SEVERITY --> DECISION
```

**Sources:** [fickling/hook.py:12-22]()

### ML Environment Protection

The ML environment protection provides comprehensive coverage of both `pickle` and `_pickle` modules, using the `FicklingMLUnpickler` class:

```mermaid
flowchart TB
    subgraph "ML Hook Activation"
        ACTIVATE_ML["activate_safe_ml_environment(also_allow=None)"]
    end
    
    subgraph "Function Wrappers"
        NEW_LOAD["new_load(file, *args, **kwargs)"]
        NEW_LOADS["new_loads(data, *args, **kwargs)"]
    end
    
    subgraph "Module Replacements"
        PICKLE_LOAD["pickle.load"]
        PICKLE_LOADS["pickle.loads"]
        CPICKLE_LOAD["_pickle.load"]
        CPICKLE_LOADS["_pickle.loads"]
    end
    
    subgraph "ML Unpickler"
        ML_UNPICKLER["FicklingMLUnpickler(file, also_allow=also_allow)"]
        BYTESIO["io.BytesIO(data)"]
    end
    
    ACTIVATE_ML --> NEW_LOAD
    ACTIVATE_ML --> NEW_LOADS
    
    NEW_LOAD -.->|"Replaces"| PICKLE_LOAD
    NEW_LOAD -.->|"Replaces"| CPICKLE_LOAD
    NEW_LOADS -.->|"Replaces"| PICKLE_LOADS
    NEW_LOADS -.->|"Replaces"| CPICKLE_LOADS
    
    NEW_LOAD --> ML_UNPICKLER
    NEW_LOADS --> BYTESIO
    BYTESIO --> ML_UNPICKLER
```

**Sources:** [fickling/hook.py:24-37]()

## Hook State Management

The hook system maintains references to original functions to enable clean deactivation:

```mermaid
stateDiagram-v2
    [*] --> Inactive
    
    Inactive --> GeneralHook : run_hook()
    Inactive --> MLHook : activate_safe_ml_environment()
    
    GeneralHook --> Inactive : remove_hook()
    MLHook --> Inactive : remove_hook()
    MLHook --> Inactive : deactivate_safe_ml_environment()
    
    state "General Hook Active" as GeneralHook {
        pickle_load --> loader_load
    }
    
    state "ML Hook Active" as MLHook {
        pickle_load --> ml_new_load
        pickle_loads --> ml_new_loads
        _pickle_load --> ml_new_load
        _pickle_loads --> ml_new_loads
    }
    
    state "Inactive" as Inactive {
        pickle_load --> original_pickle_load
        pickle_loads --> original_pickle_loads
    }
```

The system stores original function references in module-level variables:
- `_original_pickle_load`: Original `pickle.load` function
- `_original_pickle_loads`: Original `pickle.loads` function

**Sources:** [fickling/hook.py:8-9](), [fickling/hook.py:39-47]()

## Integration with Security Analysis

The hooks serve as the entry point to fickling's broader security infrastructure. When activated, they route pickle operations through the appropriate security analysis pipeline:

| Hook Type | Security Module | Analysis Performed |
|-----------|-----------------|-------------------|
| General Hook | `fickling.loader` | Complete opcode analysis, severity assessment |
| ML Hook | `fickling.ml.FicklingMLUnpickler` | ML allowlist validation, library restriction |

### Error Propagation

Both hook types propagate security violations as `UnsafeFileError` exceptions, allowing applications to handle security issues consistently regardless of the protection mode in use.

## Testing and Validation

The hook system includes comprehensive test coverage demonstrating both safe and unsafe file handling:

```mermaid
flowchart TB
    subgraph "Test Setup"
        TEST_SETUP["setUp(): hook.run_hook()"]
    end
    
    subgraph "Safe Path Test"
        SAFE_DATA["test_list = [1, 2, 3]"]
        SAFE_PICKLE["pickle.dump(test_list, 'safe.pkl')"]
        SAFE_LOAD["pickle.load('safe.pkl')"]
        SAFE_ASSERT["assertEqual(loaded_data, test_list)"]
    end
    
    subgraph "Unsafe Path Test"
        PAYLOAD["Payload.__reduce__ = (os.system, (...))"]
        UNSAFE_PICKLE["pickle.dump(payload, 'unsafe.pickle')"]
        NUMPY_LOAD["numpy.load('unsafe.pickle', allow_pickle=True)"]
        UNSAFE_ERROR["UnpicklingError with UnsafeFileError cause"]
    end
    
    TEST_SETUP --> SAFE_DATA
    TEST_SETUP --> PAYLOAD
    
    SAFE_DATA --> SAFE_PICKLE
    SAFE_PICKLE --> SAFE_LOAD
    SAFE_LOAD --> SAFE_ASSERT
    
    PAYLOAD --> UNSAFE_PICKLE
    UNSAFE_PICKLE --> NUMPY_LOAD
    NUMPY_LOAD --> UNSAFE_ERROR
```

**Sources:** [test/test_hook.py:22-64]()

The test demonstrates that hooks intercept not only direct `pickle.load` calls but also indirect calls through libraries like NumPy that internally use pickle deserialization.

**Sources:** [fickling/hook.py:1-48](), [test/test_hook.py:1-64]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/__init__.py](fickling/__init__.py)
- [fickling/cli.py](fickling/cli.py)

</details>



This document provides an overview of the different ways users can interact with fickling's pickle security analysis and manipulation capabilities. Fickling offers multiple interfaces designed for different use cases: a Python API for programmatic integration, a command-line interface for shell scripting and interactive use, and specialized tracing capabilities for detailed execution analysis.

For detailed API reference documentation, see [Python API](#3.1). For comprehensive CLI command documentation, see [Command Line Interface](#3.2). For information about the underlying security analysis system these interfaces expose, see [Security Analysis System](#2.2).

## Interface Architecture Overview

Fickling's user interfaces are organized in a layered architecture where higher-level interfaces build upon lower-level core functionality. The interfaces share common underlying systems while providing different access patterns for different user needs.

**Interface Architecture and Dependencies**
```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["__main__.py<br/>Python -m fickling"]
        DIRECT["Direct Python Import<br/>import fickling"]
    end
    
    subgraph "User Interface Layer"  
        CLI["cli.main()<br/>Command Line Interface"]
        PYTHON_API["__init__.py<br/>Python API"]
    end
    
    subgraph "Core Interface Functions"
        LOAD["loader.load()<br/>Safe Loading"]
        CHECK_SAFETY["context.check_safety()<br/>Safety Checking"]
        HOOKS["hook.always_check_safety()<br/>Runtime Protection"]
        ANALYSIS["analysis.is_likely_safe()<br/>Static Analysis"]
    end
    
    subgraph "Core Engine"
        FICKLE_CORE["fickle.StackedPickle<br/>fickle.Interpreter<br/>fickle.Pickled"]
        SECURITY_CORE["analysis.check_safety()<br/>analysis.Severity"]
        TRACE_CORE["tracing.Trace"]
    end
    
    MAIN --> CLI
    DIRECT --> PYTHON_API
    
    CLI --> FICKLE_CORE
    CLI --> SECURITY_CORE  
    CLI --> TRACE_CORE
    
    PYTHON_API --> LOAD
    PYTHON_API --> CHECK_SAFETY
    PYTHON_API --> HOOKS
    PYTHON_API --> ANALYSIS
    
    LOAD --> FICKLE_CORE
    CHECK_SAFETY --> SECURITY_CORE
    HOOKS --> FICKLE_CORE
    ANALYSIS --> SECURITY_CORE
    
    CLI --> LOAD
    CLI --> CHECK_SAFETY
```

Sources: [fickling/__init__.py:1-11](), [fickling/cli.py:1-198]()

## Entry Point System

Fickling provides multiple entry points to accommodate different usage patterns and integration scenarios. The entry point system is designed to provide consistent access to core functionality regardless of how users invoke the library.

**Entry Point Flow and Module Access**
```mermaid
graph LR
    subgraph "Command Line Entry"
        CMD_PYTHON["python -m fickling"]
        CMD_DIRECT["fickling (if installed)"]
    end
    
    subgraph "Python Import Entry"  
        IMPORT_DIRECT["import fickling"]
        IMPORT_FROM["from fickling import load"]
    end
    
    subgraph "Entry Point Processing"
        MAIN_MODULE["__main__.py"]
        INIT_MODULE["__init__.py"]
    end
    
    subgraph "Interface Dispatch"
        CLI_MAIN["cli.main()"]
        API_FUNCTIONS["load(), check_safety()"]
    end
    
    subgraph "Argument Processing"
        ARGV["sys.argv parsing"]
        ARGPARSER["ArgumentParser"]
    end
    
    CMD_PYTHON --> MAIN_MODULE
    CMD_DIRECT --> MAIN_MODULE
    IMPORT_DIRECT --> INIT_MODULE
    IMPORT_FROM --> INIT_MODULE
    
    MAIN_MODULE --> CLI_MAIN
    INIT_MODULE --> API_FUNCTIONS
    
    CLI_MAIN --> ARGV
    ARGV --> ARGPARSER
```

The entry point system handles version information, argument parsing, and routing to appropriate interface implementations. The [fickling/cli.py:96-101]() section demonstrates version handling that works both for interactive terminal use and programmatic access.

Sources: [fickling/cli.py:13-101]()

## Interface Comparison and Use Cases

Each interface is optimized for different usage patterns and provides access to different subsets of fickling's functionality. Understanding when to use each interface helps users choose the most appropriate access method for their needs.

| Interface | Primary Use Case | Key Features | Access Pattern |
|-----------|------------------|--------------|----------------|
| **Python API** | Programmatic integration | `load()`, `check_safety()`, context managers | Import-based, exception handling |
| **Command Line** | Shell scripting, interactive analysis | File I/O, safety checking, code injection | Argument-based, exit codes |
| **Tracing Interface** | Debugging, research, detailed analysis | Execution flow visualization | CLI flag or programmatic |

**Command Line Interface Operations**
```mermaid
graph TD
    subgraph "CLI Command Categories"
        ANALYSIS_CMDS["Analysis Commands<br/>--check-safety<br/>--json-output<br/>--print-results"]
        MANIPULATION_CMDS["Manipulation Commands<br/>--inject<br/>--create<br/>--inject-target"]
        DEBUG_CMDS["Debug Commands<br/>--trace<br/>--version"]
        IO_CMDS["I/O Options<br/>PICKLE_FILE<br/>STDIN/STDOUT"]
    end
    
    subgraph "CLI Processing Flow"
        ARGPARSE["ArgumentParser.parse_args()"]
        VALIDATION["Argument Validation"]
        DISPATCH["Command Dispatch"]
    end
    
    subgraph "Core Function Mapping"
        SAFETY_CHECK["check_safety() -> Severity"]
        CODE_INJECT["insert_python_eval()"]
        TRACE_RUN["Trace(interpreter).run()"]
        PICKLE_LOAD["StackedPickle.load()"]
    end
    
    ANALYSIS_CMDS --> ARGPARSE
    MANIPULATION_CMDS --> ARGPARSE  
    DEBUG_CMDS --> ARGPARSE
    IO_CMDS --> ARGPARSE
    
    ARGPARSE --> VALIDATION
    VALIDATION --> DISPATCH
    
    DISPATCH --> SAFETY_CHECK
    DISPATCH --> CODE_INJECT
    DISPATCH --> TRACE_RUN
    DISPATCH --> PICKLE_LOAD
```

The CLI interface supports both interactive use and automated scripting through consistent exit codes and structured output formats. The [fickling/cli.py:145-163]() section shows how safety checking results are communicated through both return codes and optional JSON output.

Sources: [fickling/cli.py:17-94](), [fickling/cli.py:145-174]()

## Interface Integration Points

The user interfaces share common integration points with fickling's core systems, ensuring consistent behavior and functionality across different access methods. These integration points handle error propagation, result formatting, and resource management.

**Shared Integration Architecture**
```mermaid
graph TB
    subgraph "Interface Layer Integration"
        CLI_ERROR["CLI Exception Handling"]
        API_ERROR["Python API Exceptions"]
        SHARED_EXCEPTIONS["fickle.PickleDecodeError<br/>analysis.UnsafeFileError"]
    end
    
    subgraph "Common Result Processing"
        SEVERITY_HANDLING["Severity.LIKELY_SAFE<br/>Severity.SUSPICIOUS<br/>Severity.LIKELY_UNSAFE"]
        JSON_OUTPUT["JSON Safety Results"]
        AST_OUTPUT["AST Code Generation"]
    end
    
    subgraph "Resource Management"
        FILE_HANDLING["File I/O Management"]
        STDIN_STDOUT["STDIN/STDOUT Handling"]
        BUFFER_MGMT["Binary Buffer Management"]
    end
    
    CLI_ERROR --> SHARED_EXCEPTIONS
    API_ERROR --> SHARED_EXCEPTIONS
    
    CLI_ERROR --> SEVERITY_HANDLING
    API_ERROR --> SEVERITY_HANDLING
    
    SEVERITY_HANDLING --> JSON_OUTPUT
    SEVERITY_HANDLING --> AST_OUTPUT
    
    CLI_ERROR --> FILE_HANDLING
    FILE_HANDLING --> STDIN_STDOUT
    STDIN_STDOUT --> BUFFER_MGMT
```

The interfaces implement consistent error handling patterns, as demonstrated in [fickling/cli.py:113-117]() where `PickleDecodeError` exceptions are caught and converted to appropriate exit codes for command-line use.

Sources: [fickling/cli.py:104-117](), [fickling/__init__.py:1-11]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [example/hook_functions.py](example/hook_functions.py)
- [fickling/__init__.py](fickling/__init__.py)
- [fickling/loader.py](fickling/loader.py)

</details>



This document covers fickling's Python API, which provides programmatic access to pickle security analysis and safe loading functionality. The API is designed for integration into Python applications that need to safely handle pickle files or apply runtime protection against malicious pickles.

For command-line usage, see [Command Line Interface](#3.2). For details on the underlying security analysis engine, see [Security Analysis System](#2.2). For runtime protection mechanisms, see [Runtime Protection Hooks](#2.4).

## API Overview

The fickling Python API exposes its functionality through the main `fickling` module via carefully selected imports. The primary interface consists of five key functions that handle different aspects of pickle security.

```mermaid
graph LR
    subgraph "Public API Entry Point"
        INIT["fickling.__init__"]
    end
    
    subgraph "Core Functions"
        LOAD["fickling.load()"]
        CHECK_SAFETY["fickling.check_safety()"]
        ALWAYS_CHECK["fickling.always_check_safety()"]
        SAFE_ML["fickling.activate_safe_ml_environment()"]
        IS_SAFE["fickling.is_likely_safe()"]
    end
    
    subgraph "Implementation Modules"
        LOADER["fickling.loader"]
        CONTEXT["fickling.context"]
        HOOK["fickling.hook"]
        ANALYSIS["fickling.analysis"]
    end
    
    INIT --> LOAD
    INIT --> CHECK_SAFETY
    INIT --> ALWAYS_CHECK
    INIT --> SAFE_ML
    INIT --> IS_SAFE
    
    LOAD --> LOADER
    CHECK_SAFETY --> CONTEXT
    ALWAYS_CHECK --> HOOK
    SAFE_ML --> HOOK
    IS_SAFE --> ANALYSIS
```

**API Function Mapping to Implementation**

| Function | Source Module | Primary Purpose |
|----------|---------------|-----------------|
| `fickling.load()` | `fickling.loader` | Safe pickle file loading with security validation |
| `fickling.check_safety()` | `fickling.context` | Context manager for scoped safety checking |
| `fickling.always_check_safety()` | `fickling.hook` | Global runtime hook activation |
| `fickling.activate_safe_ml_environment()` | `fickling.hook` | ML-specific security environment |
| `fickling.is_likely_safe()` | `fickling.analysis` | Static security analysis function |

Sources: [fickling/__init__.py:1-11]()

## Safe Loading with fickling.load()

The `fickling.load()` function provides a drop-in replacement for `pickle.load()` that performs security analysis before deserialization. It combines static analysis with configurable safety thresholds.

### Function Signature and Parameters

```python
def load(
    file,
    max_acceptable_severity=Severity.LIKELY_SAFE,
    print_results=False,
    json_output_path=None,
    *args,
    **kwargs,
):
```

```mermaid
graph TD
    subgraph "Input Processing"
        FILE["file parameter"]
        SEVERITY["max_acceptable_severity"]
        PRINT["print_results"]
        JSON["json_output_path"]
    end
    
    subgraph "Internal Flow"
        PICKLED["Pickled.load()"]
        CHECK["check_safety()"]
        VALIDATE["severity validation"]
        OPCODE_CHECK["has_invalid_opcode check"]
    end
    
    subgraph "Output Paths"
        SUCCESS["pickle.loads()"]
        UNSAFE_ERROR["UnsafeFileError"]
        INVALID_OPCODE["UnsafeFileError (opcode)"]
    end
    
    FILE --> PICKLED
    PICKLED --> CHECK
    CHECK --> VALIDATE
    PICKLED --> OPCODE_CHECK
    
    VALIDATE -->|"severity <= max_acceptable"| SUCCESS
    VALIDATE -->|"severity > max_acceptable"| UNSAFE_ERROR
    OPCODE_CHECK -->|"has_invalid_opcode"| INVALID_OPCODE
    OPCODE_CHECK -->|"valid opcodes"| SUCCESS
```

### Safety Levels and Error Handling

The function uses `Severity` levels to determine file safety:

| Severity Level | Behavior | Use Case |
|----------------|----------|----------|
| `LIKELY_SAFE` | Allow loading | Default protection level |
| `SUSPICIOUS` | Block loading | Stricter security requirements |
| `LIKELY_UNSAFE` | Block loading | Maximum security |

When a file exceeds the safety threshold, the function raises `UnsafeFileError` with detailed information about the security issues detected.

Sources: [fickling/loader.py:8-33]()

## Context Manager for Safety Checking

The `fickling.check_safety()` function provides a context manager interface for applying safety checks to code blocks that may involve pickle operations.

```mermaid
graph LR
    subgraph "Context Manager Pattern"
        ENTER["__enter__()"]
        CONTEXT["protected code block"]
        EXIT["__exit__()"]
    end
    
    subgraph "Safety Operations"
        SETUP["safety setup"]
        MONITOR["operation monitoring"]
        CLEANUP["safety cleanup"]
    end
    
    ENTER --> SETUP
    SETUP --> CONTEXT
    CONTEXT --> MONITOR
    MONITOR --> EXIT
    EXIT --> CLEANUP
```

This pattern is particularly useful for protecting sections of code that may indirectly trigger pickle operations through third-party libraries.

Sources: [fickling/__init__.py:3](), [fickling/context.py]()

## Global Runtime Protection

### Always Check Safety Hook

The `fickling.always_check_safety()` function activates a global hook that intercepts `pickle.load()` calls throughout the Python runtime, providing application-wide protection.

```mermaid
graph TB
    subgraph "Application Code"
        APP_PICKLE["pickle.load()"]
        NUMPY_LOAD["numpy.load()"]
        OTHER_LIB["other libraries"]
    end
    
    subgraph "Hook Infrastructure"
        GLOBAL_HOOK["always_check_safety()"]
        INTERCEPT["pickle.load interception"]
        ANALYSIS["security analysis"]
    end
    
    subgraph "Protection Outcomes"
        ALLOW["allow operation"]
        BLOCK["raise UnsafeFileError"]
    end
    
    GLOBAL_HOOK --> INTERCEPT
    APP_PICKLE --> INTERCEPT
    NUMPY_LOAD --> INTERCEPT
    OTHER_LIB --> INTERCEPT
    
    INTERCEPT --> ANALYSIS
    ANALYSIS --> ALLOW
    ANALYSIS --> BLOCK
```

### ML Environment Protection

The `fickling.activate_safe_ml_environment()` function provides specialized protection for machine learning workflows, with allowlists for common ML libraries and frameworks.

Sources: [fickling/__init__.py:4](), [example/hook_functions.py:8-10]()

## Security Analysis Function

The `fickling.is_likely_safe()` function performs static analysis on pickle data without deserialization, returning safety assessment results.

```mermaid
graph LR
    subgraph "Analysis Input"
        PICKLE_DATA["pickle file/data"]
    end
    
    subgraph "Analysis Process"
        STATIC["static analysis"]
        PATTERN["pattern matching"]
        SEVERITY["severity assessment"]
    end
    
    subgraph "Analysis Output"
        RESULT["analysis result"]
        REPORT["security report"]
    end
    
    PICKLE_DATA --> STATIC
    STATIC --> PATTERN
    PATTERN --> SEVERITY
    SEVERITY --> RESULT
    SEVERITY --> REPORT
```

This function is useful for security scanning and policy enforcement scenarios where you need to assess file safety without executing any potentially malicious code.

Sources: [fickling/__init__.py:5](), [fickling/analysis.py]()

## Usage Patterns and Examples

### Basic Safe Loading

The most common usage pattern replaces standard `pickle.load()` calls:

```python
import fickling

# Replace: data = pickle.load(file)
# With:
data = fickling.load(file)
```

### Global Protection Setup

For application-wide protection, activate the global hook at application startup:

```python
import fickling

# Set up global protection
fickling.always_check_safety()

# All subsequent pickle operations are protected
import numpy as np
data = np.load("model.pkl", allow_pickle=True)  # Protected
```

### Scoped Protection with Context Managers

For protecting specific code sections:

```python
import fickling

with fickling.check_safety():
    # All pickle operations in this block are checked
    result = some_function_that_uses_pickles()
```

Sources: [example/hook_functions.py:8-46]()

## Error Handling and Exceptions

The API uses `UnsafeFileError` to signal security violations. This exception provides structured information about detected threats:

```mermaid
graph TD
    subgraph "Error Scenarios"
        HIGH_SEVERITY["severity > threshold"]
        INVALID_OPCODE["invalid opcode sequence"]
        MALICIOUS["malicious patterns"]
    end
    
    subgraph "Exception Details"
        ERROR_TYPE["UnsafeFileError"]
        FILE_INFO["file information"]
        THREAT_DATA["threat analysis"]
    end
    
    HIGH_SEVERITY --> ERROR_TYPE
    INVALID_OPCODE --> ERROR_TYPE
    MALICIOUS --> ERROR_TYPE
    
    ERROR_TYPE --> FILE_INFO
    ERROR_TYPE --> THREAT_DATA
```

The exception includes details about the file path, security issues detected, and recommended actions.

Sources: [fickling/loader.py:25-32](), [fickling/exception.py]()

## Version Information

The API version is available through the `__version__` attribute:

```python
import fickling
print(fickling.__version__)  # "0.1.4"
```

Sources: [fickling/__init__.py:10]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/__main__.py](fickling/__main__.py)
- [fickling/cli.py](fickling/cli.py)
- [fickling/tracing.py](fickling/tracing.py)

</details>



The Command Line Interface (CLI) provides the primary way to interact with fickling from the terminal, offering comprehensive tools for analyzing, manipulating, and securing pickle files. The CLI supports multiple operational modes including security analysis, code injection, pickle creation, and execution tracing.

For information about using fickling programmatically, see [Python API](#3.1). For details on execution tracing capabilities, see [Execution Tracing](#3.3).

## CLI Entry Points

The fickling CLI can be invoked in two ways:

```bash
# Direct module execution
python -m fickling [OPTIONS] [PICKLE_FILE]

# Using the fickling command (when installed via pip)
fickling [OPTIONS] [PICKLE_FILE]
```

Both entry points execute the same `main` function defined in [fickling/cli.py:13-197]().

**CLI Entry Point Architecture**

```mermaid
graph LR
    USER["User Command"] --> MAIN_MODULE["fickling.__main__"]
    USER --> PIP_SCRIPT["fickling (pip script)"]
    
    MAIN_MODULE --> CLI_MAIN["cli.main()"]
    PIP_SCRIPT --> CLI_MAIN
    
    CLI_MAIN --> ARGPARSE["ArgumentParser"]
    CLI_MAIN --> OPERATIONS["Operation Modes"]
    
    OPERATIONS --> ANALYZE["Analysis Mode"]
    OPERATIONS --> INJECT["Injection Mode"]  
    OPERATIONS --> CREATE["Creation Mode"]
    OPERATIONS --> SAFETY["Safety Check Mode"]
```

Sources: [fickling/__main__.py:1-4](), [fickling/cli.py:13-17]()

## Command Structure and Arguments

The CLI follows this general structure:
```bash
fickling [PICKLE_FILE] [OPTIONS]
```

### Core Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `PICKLE_FILE` | str | `-` (stdin) | Path to pickle file or `-` for stdin/stdout |
| `--version/-v` | flag | - | Print version information |

**Argument Processing Flow**

```mermaid
graph TD
    ARGV["sys.argv"] --> PARSER["ArgumentParser"]
    PARSER --> EXCLUSIVE["Mutually Exclusive Group"]
    
    EXCLUSIVE --> INJECT["--inject/-i"]
    EXCLUSIVE --> CREATE["--create/-c"] 
    EXCLUSIVE --> SAFETY["--check-safety/-s"]
    
    PARSER --> MODIFIERS["Modifier Arguments"]
    MODIFIERS --> INJECT_TARGET["--inject-target"]
    MODIFIERS --> RUN_LAST["--run-last/-l"]
    MODIFIERS --> REPLACE_RESULT["--replace-result/-r"]
    MODIFIERS --> JSON_OUTPUT["--json-output"]
    MODIFIERS --> PRINT_RESULTS["--print-results"]
    MODIFIERS --> TRACE["--trace/-t"]
```

Sources: [fickling/cli.py:17-94]()

## Operational Modes

The CLI provides four mutually exclusive operational modes, determined by the presence of specific flags.

### Analysis Mode (Default)

When no mode flags are specified, fickling operates in analysis mode, decompiling pickle files to readable Python code.

```bash
fickling malicious.pkl
fickling --trace suspicious.pkl
```

**Analysis Mode Flow**

```mermaid
graph LR
    INPUT["Pickle File"] --> LOAD["StackedPickle.load()"]
    LOAD --> INTERPRETER["fickle.Interpreter"]
    
    INTERPRETER --> TRACE_CHECK{"--trace flag?"}
    TRACE_CHECK -->|Yes| TRACING["tracing.Trace"]
    TRACE_CHECK -->|No| AST["to_ast()"]
    
    TRACING --> AST_TRACED["trace.run()"]
    AST --> UNPARSE["ast.unparse()"]
    AST_TRACED --> UNPARSE
    
    UNPARSE --> OUTPUT["Console Output"]
```

The analysis mode processes each pickle in a `StackedPickle` individually, creating separate `Interpreter` instances with unique variable IDs to avoid conflicts [fickling/cli.py:166-174]().

Sources: [fickling/cli.py:103-174]()

### Code Injection Mode

The `--inject` flag enables code injection, allowing users to insert Python code into existing pickle files.

```bash
fickling --inject "print('injected!')" target.pkl > modified.pkl
fickling --inject "import os; os.system('ls')" --run-last --replace-result model.pkl
```

**Injection Mode Parameters**

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `--inject-target` | Specify which pickle in a stack to modify | 0 |
| `--run-last` | Execute injected code after existing code | false |
| `--replace-result` | Replace unpickling result with injection output | false |

**Code Injection Process**

```mermaid
graph TD
    LOAD["Load StackedPickle"] --> VALIDATE["Validate inject-target"]
    VALIDATE --> SPLIT["Split Stacked Pickles"]
    
    SPLIT --> PRE["Write Pre-target Pickles"]
    SPLIT --> TARGET["Process Target Pickle"]
    SPLIT --> POST["Write Post-target Pickles"]
    
    TARGET --> CHECK_STOP["Check Last Opcode is STOP"]
    CHECK_STOP --> INSERT["insert_python_eval()"]
    
    INSERT --> CONFIG["Configure Injection"]
    CONFIG --> RUN_FIRST["run_first = !run_last"]
    CONFIG --> USE_OUTPUT["use_output_as_unpickle_result"]
    
    CONFIG --> DUMP["Dump Modified Pickle"]
```

Sources: [fickling/cli.py:119-144]()

### Safety Check Mode

The `--check-safety` flag analyzes pickle files for security vulnerabilities using fickling's static analysis engine.

```bash
fickling --check-safety suspicious.pkl
fickling --check-safety --json-output results.json --print-results model.pkl
```

**Safety Check Configuration**

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `--json-output` | JSON file for detailed results | `safety_results.json` |
| `--print-results` | Print results to console | false |

**Safety Analysis Workflow**

```mermaid
graph LR
    STACKED["StackedPickle"] --> ITERATE["For Each Pickle"]
    ITERATE --> CHECK_SAFETY["analysis.check_safety()"]
    
    CHECK_SAFETY --> RESULTS["SafetyResults"]
    RESULTS --> JSON_OUT["JSON Output File"]
    RESULTS --> SEVERITY["Check Severity"]
    
    SEVERITY --> LIKELY_SAFE["Severity.LIKELY_SAFE"]
    SEVERITY --> UNSAFE["Severity > LIKELY_SAFE"]
    
    LIKELY_SAFE --> EXIT_0["Return 0"]
    UNSAFE --> WARNING["Print Warning"]
    WARNING --> EXIT_1["Return 1"]
    
    RESULTS --> PRINT_CHECK{"--print-results?"}
    PRINT_CHECK -->|Yes| CONSOLE["Print to Console"]
```

The safety check processes all pickles in a stack and returns a non-zero exit code if any pickle is deemed unsafe [fickling/cli.py:145-163]().

Sources: [fickling/cli.py:145-163]()

### Creation Mode

The `--create` flag generates new pickle files containing arbitrary Python code, primarily for security testing and research.

```bash
fickling --create "import os; os.system('whoami')" malicious.pkl
fickling --create "print('Hello World')" - > test.pkl
```

**Pickle Creation Process**

```mermaid
graph LR
    CREATE_CODE["Python Code String"] --> PICKLE_OPS["Generate Pickle Opcodes"]
    
    PICKLE_OPS --> GLOBAL["Global('__builtin__', 'eval')"]
    PICKLE_OPS --> MARK["Mark()"]  
    PICKLE_OPS --> UNICODE["Unicode(code.encode())"]
    PICKLE_OPS --> TUPLE["Tuple()"]
    PICKLE_OPS --> REDUCE["Reduce()"]
    PICKLE_OPS --> STOP["Stop()"]
    
    GLOBAL --> PICKLED["fickle.Pickled"]
    MARK --> PICKLED
    UNICODE --> PICKLED
    TUPLE --> PICKLED
    REDUCE --> PICKLED
    STOP --> PICKLED
    
    PICKLED --> OUTPUT["Dump to File/Stdout"]
```

The creation mode constructs a minimal pickle that uses `eval` to execute the provided code string [fickling/cli.py:176-195]().

Sources: [fickling/cli.py:175-195]()

## File I/O Handling

The CLI provides flexible file I/O supporting both files and standard streams.

**I/O Stream Management**

```mermaid
graph TD
    PICKLE_FILE_ARG["PICKLE_FILE Argument"] --> STDIN_CHECK{"Value == '-'?"}
    
    STDIN_CHECK -->|Yes| STDIN_BUFFER["sys.stdin.buffer"]
    STDIN_CHECK -->|No| FILE_OPEN["open(filename, 'rb')"]
    
    STDIN_BUFFER --> HAS_BUFFER{"hasattr(stdin, 'buffer')?"}
    HAS_BUFFER -->|Yes| USE_BUFFER["Use stdin.buffer"]
    HAS_BUFFER -->|No| USE_STDIN["Use stdin directly"]
    
    USE_BUFFER --> LOAD_OPERATION["Load Operation"]
    USE_STDIN --> LOAD_OPERATION
    FILE_OPEN --> LOAD_OPERATION
    
    LOAD_OPERATION --> FINALLY["file.close() in finally block"]
```

For output operations, the CLI uses similar logic with `sys.stdout` and `sys.stdout.buffer` [fickling/cli.py:104-117](), [fickling/cli.py:186-195]().

Sources: [fickling/cli.py:104-117](), [fickling/cli.py:126-129](), [fickling/cli.py:186-195]()

## Execution Tracing Integration

The `--trace` flag enables detailed execution tracing using the `tracing.Trace` class, which provides step-by-step analysis of pickle interpretation.

**Tracing Integration**

```mermaid
graph LR
    TRACE_FLAG["--trace Flag"] --> INTERPRETER["fickle.Interpreter"]
    INTERPRETER --> TRACE_OBJ["tracing.Trace(interpreter)"]
    
    TRACE_OBJ --> TRACE_RUN["trace.run()"]
    TRACE_RUN --> AST_WITH_TRACE["AST with Trace Info"]
    
    AST_WITH_TRACE --> UNPARSE["ast.unparse()"]
    UNPARSE --> CONSOLE["Trace Output"]
    
    TRACE_RUN --> EVENTS["Trace Events"]
    EVENTS --> ON_OPCODE["on_opcode()"]
    EVENTS --> ON_PUSH["on_push()"] 
    EVENTS --> ON_POP["on_pop()"]
    EVENTS --> ON_MEMOIZE["on_memoize()"]
```

The tracing system outputs detailed information about opcode execution, stack operations, and memory changes during pickle interpretation [fickling/cli.py:169-171]().

Sources: [fickling/cli.py:87-91](), [fickling/cli.py:169-171](), [fickling/tracing.py:8-64]()

## Error Handling and Exit Codes

The CLI implements comprehensive error handling with meaningful exit codes.

| Exit Code | Condition | Description |
|-----------|-----------|-------------|
| 0 | Success | Operation completed successfully |
| 1 | Error/Unsafe | File processing error or unsafe pickle detected |

**Error Scenarios**

- `PickleDecodeError`: Invalid or corrupted pickle format [fickling/cli.py:113-115]()
- Invalid `--inject-target`: Target index exceeds available pickles [fickling/cli.py:120-125]()
- Unsafe pickle detection: When `--check-safety` identifies security risks [fickling/cli.py:155-163]()

Sources: [fickling/cli.py:113-115](), [fickling/cli.py:120-125](), [fickling/cli.py:155-163]()

---

# Page: Execution Tracing

# Execution Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/__main__.py](fickling/__main__.py)
- [fickling/tracing.py](fickling/tracing.py)
- [test/test_pickle.py](test/test_pickle.py)

</details>



The execution tracing system provides detailed, step-by-step visibility into how pickle files execute. This system enables security analysts, researchers, and developers to understand the behavior of pickle files at the opcode level, track stack operations, monitor memory changes, and observe generated Python statements during deserialization.

For information about the core pickle processing engine that tracing operates on, see [Pickle Processing Engine](#2.1). For security analysis that uses tracing data, see [Security Analysis System](#2.2).

## Overview

The tracing system is implemented in the `Trace` class within [fickling/tracing.py](). This system wraps the `Interpreter` class from the core engine and provides detailed callbacks for every operation that occurs during pickle execution. The tracing output includes opcode execution, stack manipulations, memory (memo) operations, and generated Python AST statements.

```mermaid
graph TB
    subgraph "Tracing System"
        TraceClass["Trace class"]
        Callbacks["Event Callbacks"]
        Output["Trace Output"]
    end
    
    subgraph "Core Engine"
        Interpreter["Interpreter"]
        Stack["Stack Operations"]
        Memory["Memory/Memo"]
        Opcodes["Opcode Execution"]
    end
    
    subgraph "Event Types"
        OnPop["on_pop()"]
        OnPush["on_push()"]
        OnMemoize["on_memoize()"]
        OnOpcode["on_opcode()"]
        OnStatement["on_statement()"]
    end
    
    TraceClass --> Interpreter
    TraceClass --> Callbacks
    Callbacks --> OnPop
    Callbacks --> OnPush
    Callbacks --> OnMemoize
    Callbacks --> OnOpcode
    Callbacks --> OnStatement
    
    Interpreter --> Stack
    Interpreter --> Memory
    Interpreter --> Opcodes
    
    Callbacks --> Output
    
    OnPop --> Stack
    OnPush --> Stack
    OnMemoize --> Memory
    OnOpcode --> Opcodes
```

Sources: [fickling/tracing.py:1-65]()

## Trace Class Architecture

The `Trace` class serves as the primary interface for execution tracing. It takes an `Interpreter` instance and provides callback methods that are invoked during each step of pickle execution.

### Core Components

The tracing system consists of several key callback methods that monitor different aspects of execution:

| Callback Method | Purpose | Monitors |
|-----------------|---------|----------|
| `on_opcode()` | Opcode execution | Each pickle opcode as it's processed |
| `on_pop()` | Stack operations | Values removed from the interpreter stack |
| `on_push()` | Stack operations | Values added to the interpreter stack |
| `on_memoize()` | Memory operations | New entries added to the memo |
| `on_update_memo()` | Memory operations | Changes to existing memo entries |
| `on_statement()` | Code generation | Python AST statements generated during execution |

### Event Callback Implementation

Each callback method formats and outputs trace information. The callbacks handle both regular AST expressions and special `MarkObject` instances that represent stack markers in pickle files.

```mermaid
flowchart TD
    Start["Trace.run() starts"]
    CaptureState["Capture interpreter state"]
    ExecuteStep["interpreter.step()"]
    CheckStop{"StopIteration?"}
    CallCallbacks["Invoke event callbacks"]
    CompareStates["Compare before/after states"]
    OutputChanges["Output detected changes"]
    Continue["Continue to next step"]
    End["Return final AST"]
    
    Start --> CaptureState
    CaptureState --> ExecuteStep
    ExecuteStep --> CheckStop
    CheckStop -->|Yes| End
    CheckStop -->|No| CallCallbacks
    CallCallbacks --> CompareStates
    CompareStates --> OutputChanges
    OutputChanges --> Continue
    Continue --> CaptureState
```

Sources: [fickling/tracing.py:8-37](), [fickling/tracing.py:38-65]()

## Execution Flow During Tracing

The `run()` method orchestrates the tracing process by executing the interpreter step-by-step while capturing state changes and invoking appropriate callbacks.

### State Monitoring Process

The tracing system captures three types of state before each interpreter step:

1. **Memory State**: Complete copy of the interpreter's memo dictionary
2. **Stack State**: Snapshot of the current stack contents  
3. **Module Body Length**: Count of generated Python statements

After each step, the system compares these states to detect and report changes:

```mermaid
sequenceDiagram
    participant T as Trace
    participant I as Interpreter
    participant C as Callbacks
    participant O as Output
    
    T->>I: Capture state (memory, stack, statements)
    T->>I: interpreter.step()
    I-->>T: Return executed opcode
    T->>C: on_opcode(opcode)
    C->>O: Print opcode name
    
    T->>T: Compare statement counts
    loop For each new statement
        T->>C: on_statement(statement)
        C->>O: Print statement
    end
    
    T->>T: Compare stack states
    loop For each stack change
        T->>C: on_pop(value) or on_push(value)
        C->>O: Print stack operation
    end
    
    T->>T: Compare memory states
    loop For each memo change
        T->>C: on_memoize() or on_update_memo()
        C->>O: Print memo operation
    end
```

Sources: [fickling/tracing.py:38-65]()

## Stack Change Detection

The tracing system uses an efficient algorithm to detect stack changes by finding the common prefix between the before and after stack states. This allows it to accurately report which values were popped and which were pushed during each operation:

| Operation | Detection Method | Output Format |
|-----------|-----------------|---------------|
| Stack Pop | Values in `stack_before` but not in common prefix | `Popped {value}` |
| Stack Push | Values in `stack_after` beyond common prefix | `Pushed {value}` |
| No Change | Common prefix equals both stacks | No output |

The system handles both regular AST expressions and `MarkObject` instances, displaying the latter as `"MARK"` for clarity.

Sources: [fickling/tracing.py:50-58]()

## Memory Operation Tracking

The memo (memory) system in pickle files is used for object sharing and circular reference handling. The tracing system monitors memo changes through two callback types:

### New Memoization
When a new index is added to the memo, `on_memoize()` is called with the index and associated AST value. This typically occurs when objects are stored for later reference.

### Memo Updates  
When an existing memo entry changes, `on_update_memo()` is invoked with the index, old value, and new value. This can indicate complex object construction or potential security-relevant operations.

```mermaid
graph LR
    subgraph "Memory Operations"
        NewMemo["New Memo Entry"]
        UpdateMemo["Update Memo Entry"]
    end
    
    subgraph "Trace Output"
        MemoOutput["Memoized {index} -> {value}"]
        UpdateOutput["Memo index {index} changed from {old} to {new}"]
    end
    
    NewMemo --> MemoOutput
    UpdateMemo --> UpdateOutput
    
    subgraph "Use Cases"
        ObjectSharing["Object Sharing"]
        CircularRefs["Circular References"]
        SecurityAnalysis["Security Analysis"]
    end
    
    MemoOutput --> ObjectSharing
    UpdateOutput --> CircularRefs
    UpdateOutput --> SecurityAnalysis
```

Sources: [fickling/tracing.py:26-31]()

## Integration with CLI and Testing

The tracing functionality integrates with fickling's command-line interface and testing framework. Test cases demonstrate the tracing system's ability to monitor complex operations like code injection and stacked pickle processing.

### Testing Integration
The test suite uses tracing indirectly through the `Interpreter` class and validates that trace-monitored operations produce correct results. Tests verify that traced operations maintain stack integrity and generate proper Python code.

Sources: [test/test_pickle.py:124-127](), [test/test_pickle.py:146-148](), [test/test_pickle.py:162-165]()

---

# Page: Specialized Features

# Specialized Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/README.md](example/README.md)
- [example/identify_pytorch_file.py](example/identify_pytorch_file.py)
- [test/test_polyglot.py](test/test_polyglot.py)
- [test/test_pytorch.py](test/test_pytorch.py)

</details>



This document covers fickling's advanced capabilities for handling specific file formats and use cases beyond basic pickle analysis. These specialized features enable deep analysis of machine learning models, multi-format file detection, and sophisticated code injection techniques.

For general pickle analysis and security scanning, see [Security Analysis System](#2.2). For basic Python API usage, see [Python API](#3.1). For command-line usage of these features, see [Command Line Interface](#3.2).

## PyTorch Model Integration

Fickling provides specialized support for PyTorch models through the `PyTorchModelWrapper` class, which handles the complex ZIP-based file structure used by modern PyTorch serialization formats.

### PyTorch Format Detection

The polyglot module can identify multiple PyTorch file format versions within a single file:

```mermaid
graph TD
    subgraph "PyTorch Format Detection Pipeline"
        INPUT["File Input"]
        IDENTIFY["polyglot.identify_pytorch_file_format()"]
        PROPERTIES["polyglot.find_file_properties()"]
        
        subgraph "Detected Formats"
            V13["PyTorch v1.3<br/>(ZIP-based)"]
            V0110["PyTorch v0.1.10<br/>(Legacy Pickle)"]
            V011["PyTorch v0.1.1<br/>(TAR-based)"]
            TS14["TorchScript v1.4"]
            TS13["TorchScript v1.3"]
        end
        
        subgraph "File Properties"
            IS_TORCH_ZIP["is_torch_zip"]
            HAS_DATA_PKL["has_data_pkl"]
            HAS_CONSTANTS_PKL["has_constants_pkl"]
            HAS_VERSION["has_version"]
            IS_TAR["is_tar"]
        end
    end
    
    INPUT --> IDENTIFY
    INPUT --> PROPERTIES
    IDENTIFY --> V13
    IDENTIFY --> V0110
    IDENTIFY --> V011
    IDENTIFY --> TS14
    IDENTIFY --> TS13
    PROPERTIES --> IS_TORCH_ZIP
    PROPERTIES --> HAS_DATA_PKL
    PROPERTIES --> HAS_CONSTANTS_PKL
    PROPERTIES --> HAS_VERSION
    PROPERTIES --> IS_TAR
```

Sources: [test/test_polyglot.py:119-134](), [example/identify_pytorch_file.py:10-14]()

### PyTorchModelWrapper Architecture

The `PyTorchModelWrapper` class provides a high-level interface for analyzing and manipulating PyTorch models:

```mermaid
graph TB
    subgraph "PyTorchModelWrapper Class"
        WRAPPER["PyTorchModelWrapper"]
        PICKLED_PROP[".pickled property<br/>Returns Pickled object"]
        INJECT_METHOD[".inject_payload()<br/>injection parameter"]
        
        subgraph "Injection Types"
            INSERTION["insertion<br/>Add code to existing pickle"]
            COMBINATION["combination<br/>Combine with new pickle"]
        end
        
        subgraph "Supported Formats"
            PYTORCH_V13["PyTorch v1.3 models"]
            TORCHSCRIPT["TorchScript models"]
        end
    end
    
    subgraph "Integration with Core"
        FICKLE_PICKLED["Pickled class<br/>from fickling.fickle"]
        ANALYSIS["Security Analysis<br/>from fickling.analysis"]
    end
    
    WRAPPER --> PICKLED_PROP
    WRAPPER --> INJECT_METHOD
    INJECT_METHOD --> INSERTION
    INJECT_METHOD --> COMBINATION
    WRAPPER --> PYTORCH_V13
    WRAPPER --> TORCHSCRIPT
    PICKLED_PROP --> FICKLE_PICKLED
    FICKLE_PICKLED --> ANALYSIS
```

Sources: [test/test_pytorch.py:26-66](), [fickling/pytorch.py]()

## Multi-Format File Detection

Fickling's polyglot capabilities enable detection of multiple file formats within a single file, particularly useful for analyzing complex archive structures and embedded pickle files.

### File Properties Detection

The polyglot system analyzes file structure through comprehensive property detection:

| Property | Description | File Types |
|----------|-------------|------------|
| `is_torch_zip` | PyTorch ZIP format detection | `.pth`, `.pt` files |
| `is_tar` | TAR archive detection | Legacy PyTorch, archives |
| `is_valid_pickle` | Standard pickle validation | `.pkl`, embedded pickles |
| `is_numpy` | NumPy array format | `.npy` files |
| `is_numpy_pickle` | NumPy with pickle protocol | `.npy` with objects |
| `is_standard_zip` | Standard ZIP format | General archives |
| `has_data_pkl` | Contains data.pkl | PyTorch models |
| `has_constants_pkl` | Contains constants.pkl | TorchScript models |
| `has_version` | Contains version info | Modern PyTorch |

Sources: [test/test_polyglot.py:208-242](), [test/test_polyglot.py:244-296]()

### Recursive Analysis Pipeline

For complex nested structures, fickling provides recursive analysis:

```mermaid
graph TD
    subgraph "Recursive Analysis Workflow"
        INPUT_FILE["Input File"]
        RECURSIVE_PROPS["polyglot.find_file_properties_recursively()"]
        
        subgraph "Archive Types"
            TAR_ARCHIVE["TAR Archive"]
            ZIP_ARCHIVE["ZIP Archive"]
        end
        
        subgraph "Child Analysis"
            CHILD_FILES["Extract Child Files"]
            CHILD_PROPS["Analyze Each Child"]
            NUMPY_CHILD["NumPy Files"]
            PICKLE_CHILD["Pickle Files"]
        end
        
        subgraph "Result Structure"
            PARENT_PROPS["Parent Properties"]
            CHILDREN_DICT["children: {}<br/>Dictionary of child properties"]
        end
    end
    
    INPUT_FILE --> RECURSIVE_PROPS
    RECURSIVE_PROPS --> TAR_ARCHIVE
    RECURSIVE_PROPS --> ZIP_ARCHIVE
    TAR_ARCHIVE --> CHILD_FILES
    ZIP_ARCHIVE --> CHILD_FILES
    CHILD_FILES --> CHILD_PROPS
    CHILD_PROPS --> NUMPY_CHILD
    CHILD_PROPS --> PICKLE_CHILD
    RECURSIVE_PROPS --> PARENT_PROPS
    RECURSIVE_PROPS --> CHILDREN_DICT
```

Sources: [test/test_polyglot.py:140-172](), [test/test_polyglot.py:174-206]()

## Polyglot File Creation

Fickling can create polyglot files that appear as multiple valid formats simultaneously:

```mermaid
graph LR
    subgraph "Polyglot Creation Process"
        INPUT1["PyTorch Model 1<br/>(.pth file)"]
        INPUT2["TorchScript Model<br/>(.pt file)"]
        CREATE_FUNC["polyglot.create_polyglot()"]
        OUTPUT["Polyglot File<br/>Valid as both formats"]
        
        subgraph "Validation"
            IDENTIFY_RESULT["identify_pytorch_file_format()<br/>Returns multiple formats"]
            FORMATS["['PyTorch v1.3', 'TorchScript v1.4']"]
        end
    end
    
    INPUT1 --> CREATE_FUNC
    INPUT2 --> CREATE_FUNC
    CREATE_FUNC --> OUTPUT
    OUTPUT --> IDENTIFY_RESULT
    IDENTIFY_RESULT --> FORMATS
```

Sources: [test/test_polyglot.py:316-324]()

## Code Injection Capabilities

The PyTorchModelWrapper provides sophisticated code injection capabilities for security research and testing:

### Injection Methods

| Injection Type | Method | Description |
|----------------|--------|-------------|
| `insertion` | `.inject_payload(code, filename, injection="insertion")` | Adds code to existing pickle structure |
| `combination` | `.inject_payload(code, filename, injection="combination")` | Combines original with new pickle containing code |

### Injection Workflow

```mermaid
graph TB
    subgraph "Code Injection Pipeline"
        PYTORCH_MODEL["PyTorch Model File"]
        WRAPPER_INIT["PyTorchModelWrapper(filename)"]
        PAYLOAD_CODE["Python Code Payload"]
        
        subgraph "Injection Process"
            INJECT_CALL[".inject_payload(code, output_file, injection_type)"]
            INSERTION_PATH["insertion method<br/>Modify existing structure"]
            COMBINATION_PATH["combination method<br/>Create hybrid structure"]
        end
        
        subgraph "Output"
            MODIFIED_MODEL["Modified PyTorch Model<br/>Contains injected code"]
            EXECUTABLE["Executes payload on load"]
        end
    end
    
    PYTORCH_MODEL --> WRAPPER_INIT
    PAYLOAD_CODE --> INJECT_CALL
    WRAPPER_INIT --> INJECT_CALL
    INJECT_CALL --> INSERTION_PATH
    INJECT_CALL --> COMBINATION_PATH
    INSERTION_PATH --> MODIFIED_MODEL
    COMBINATION_PATH --> MODIFIED_MODEL
    MODIFIED_MODEL --> EXECUTABLE
```

Sources: [test/test_pytorch.py:48-66](), [example/inject_pytorch.py]()

## NumPy Integration

Fickling supports analysis of NumPy files, distinguishing between standard NumPy arrays and NumPy files that contain pickled objects:

### NumPy File Classification

```mermaid
graph TD
    subgraph "NumPy File Analysis"
        NPY_FILE["NumPy .npy File"]
        PROPERTIES["find_file_properties()"]
        
        subgraph "Classification Results"
            NUMPY_SIMPLE["is_numpy: True<br/>is_numpy_pickle: False<br/>Standard NumPy array"]
            NUMPY_PICKLE["is_numpy: True<br/>is_numpy_pickle: True<br/>Contains pickled objects"]
        end
        
        subgraph "Security Implications"
            SAFE["Safe NumPy data<br/>No executable code"]
            UNSAFE["Potential pickle injection<br/>Executable code possible"]
        end
    end
    
    NPY_FILE --> PROPERTIES
    PROPERTIES --> NUMPY_SIMPLE
    PROPERTIES --> NUMPY_PICKLE
    NUMPY_SIMPLE --> SAFE
    NUMPY_PICKLE --> UNSAFE
```

Sources: [test/test_polyglot.py:208-242](), [example/numpy_poc.py]()

## Integration with Core Systems

These specialized features integrate seamlessly with fickling's core security analysis:

- **PyTorchModelWrapper.pickled** returns a `Pickled` object for full analysis capabilities
- **Polyglot detection** feeds into the standard security analysis pipeline  
- **Code injection** results can be analyzed using `fickling.analysis` functions
- **Multi-format files** are recursively analyzed for security threats

Sources: [test/test_pytorch.py:38-46](), [example/README.md:1-10]()

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/README.md](example/README.md)
- [example/identify_pytorch_file.py](example/identify_pytorch_file.py)
- [example/pytorch_poc.py](example/pytorch_poc.py)
- [fickling/pytorch.py](fickling/pytorch.py)
- [test/test_pytorch.py](test/test_pytorch.py)

</details>



This page covers fickling's specialized support for analyzing and manipulating PyTorch machine learning models. The PyTorch integration provides format detection, security analysis, and code injection capabilities specifically tailored for PyTorch's pickle-based serialization format.

For general pickle security analysis features, see [Security Analysis System](#2.2). For broader file format support beyond PyTorch, see [File Format Support](#4.2).

## PyTorch File Format Support

Fickling supports multiple PyTorch file formats through the `PyTorchModelWrapper` class in [fickling/pytorch.py](). The wrapper automatically detects and validates PyTorch file formats using the polyglot detection system.

### Supported Formats

| Format | Version | Support Level | Notes |
|--------|---------|---------------|-------|
| PyTorch v1.3 | 1.3+ | Full Support | Standard ZIP-based format |
| TorchScript v1.4 | 1.4+ | Experimental | Scripting/tracing edge cases |
| PyTorch v0.1.10 | 0.1.10 | Limited | Requires `force=True` flag |

The format detection process is handled through integration with [fickling/polyglot.py]() via the `identify_pytorch_file_format()` function [fickling/pytorch.py:43]().

```mermaid
graph TB
    subgraph "Format Detection Flow"
        FILE["PyTorch File"]
        IDENTIFY["fickling.polyglot.identify_pytorch_file_format()"]
        VALIDATE["PyTorchModelWrapper.validate_file_format()"]
        FORMATS["self._formats"]
    end
    
    subgraph "Validation Logic"
        EMPTY["len(formats) == 0"]
        SUPPORTED["PyTorch v1.3 or TorchScript v1.4"]
        LEGACY["PyTorch v0.1.10"]
        FORCE["force=True flag"]
    end
    
    subgraph "Outcomes"
        SUCCESS["Format Validated"]
        WARNING["Warning + Continue"]
        ERROR["ValueError/NotImplementedError"]
    end
    
    FILE --> IDENTIFY
    IDENTIFY --> VALIDATE
    VALIDATE --> FORMATS
    FORMATS --> EMPTY
    FORMATS --> SUPPORTED
    FORMATS --> LEGACY
    
    EMPTY --> FORCE
    LEGACY --> FORCE
    FORCE --> WARNING
    FORCE --> ERROR
    SUPPORTED --> SUCCESS
    
    WARNING --> SUCCESS
```

**Format Validation Process**
Sources: [fickling/pytorch.py:42-102]()

## PyTorchModelWrapper Architecture

The `PyTorchModelWrapper` class serves as the primary interface for working with PyTorch models in fickling. It provides lazy loading of pickle data and integration with fickling's core security analysis features.

```mermaid
graph LR
    subgraph "PyTorchModelWrapper"
        PATH["self.path: Path"]
        PICKLED["self._pickled: Pickled | None"]
        FORMATS["self._formats: set[str]"]
        FORCE["self.force: bool"]
    end
    
    subgraph "Core Methods"
        VALIDATE["validate_file_format()"]
        PICKLED_PROP["pickled property"]
        INJECT["inject_payload()"]
    end
    
    subgraph "External Dependencies"
        ZIPFILE["zipfile.ZipFile"]
        POLYGLOT["fickling.polyglot"]
        FICKLE["fickling.fickle.Pickled"]
        TORCH["torch.save()"]
    end
    
    PATH --> VALIDATE
    VALIDATE --> POLYGLOT
    PICKLED_PROP --> ZIPFILE
    PICKLED_PROP --> FICKLE
    INJECT --> TORCH
    INJECT --> ZIPFILE
    
    PICKLED --> PICKLED_PROP
    FORMATS --> VALIDATE
```

**PyTorchModelWrapper Class Structure**
Sources: [fickling/pytorch.py:35-154]()

### Lazy Pickle Loading

The wrapper implements lazy loading of the internal pickle data through the `pickled` property [fickling/pytorch.py:111-120]():

1. **ZIP Extraction**: Opens PyTorch file as ZIP archive
2. **data.pkl Location**: Finds `data.pkl` file within the archive structure
3. **Pickled Loading**: Uses `Pickled.load()` to parse the pickle content
4. **Caching**: Stores result in `self._pickled` for subsequent access

## Security Analysis Integration

PyTorch models analyzed through fickling inherit all standard pickle security analysis capabilities. The integration allows checking model safety before loading.

```mermaid
graph TB
    subgraph "Security Analysis Flow"
        MODEL["PyTorch Model File"]
        WRAPPER["PyTorchModelWrapper(path)"]
        PICKLED["wrapper.pickled"]
        ANALYSIS["Pickled Security Analysis"]
    end
    
    subgraph "Analysis Results"
        SAFE["is_likely_safe"]
        SEVERITY["Severity Levels"]
        PATTERNS["Unsafe Patterns"]
    end
    
    subgraph "Actions"
        ALLOW["Allow Loading"]
        WARN["Issue Warning"]
        BLOCK["Block/Raise Exception"]
    end
    
    MODEL --> WRAPPER
    WRAPPER --> PICKLED
    PICKLED --> ANALYSIS
    
    ANALYSIS --> SAFE
    ANALYSIS --> SEVERITY
    ANALYSIS --> PATTERNS
    
    SAFE --> ALLOW
    SEVERITY --> WARN
    PATTERNS --> BLOCK
```

**PyTorch Security Analysis Integration**
Sources: [example/pytorch_poc.py:153-159](), [fickling/pytorch.py:111-120]()

## Code Injection Methods

Fickling provides two primary methods for injecting code into PyTorch models through the `inject_payload()` method [fickling/pytorch.py:122-154]().

### Insertion Method

The insertion method directly modifies the pickle data within the PyTorch ZIP archive:

1. **Pickle Extraction**: Accesses the internal `data.pkl` file
2. **Code Insertion**: Uses `pickled.insert_python_exec(payload)`
3. **Archive Recreation**: Rebuilds the ZIP with modified pickle data

### Combination Method

The combination method uses the `BaseInjection` class to wrap the original model:

```python
class BaseInjection(torch.nn.Module):
    def __init__(self, original_model: torch.nn.Module, payload: str):
        super().__init__()
        self.original_model = original_model
        self.payload = payload

    def __reduce__(self):
        return eval, (self.payload,)
```

Sources: [fickling/pytorch.py:21-33]()

```mermaid
graph LR
    subgraph "Insertion Method"
        ORIG1["Original Model"]
        EXTRACT1["Extract data.pkl"]
        INJECT1["insert_python_exec()"]
        REPACK1["Repack ZIP"]
        RESULT1["Modified Model"]
    end
    
    subgraph "Combination Method"
        ORIG2["Original Model"]
        WRAP["BaseInjection Wrapper"]
        SAVE["torch.save()"]
        RESULT2["Injected Model"]
    end
    
    ORIG1 --> EXTRACT1
    EXTRACT1 --> INJECT1
    INJECT1 --> REPACK1
    REPACK1 --> RESULT1
    
    ORIG2 --> WRAP
    WRAP --> SAVE
    SAVE --> RESULT2
```

**PyTorch Code Injection Methods**
Sources: [fickling/pytorch.py:130-147]()

## Example Usage Patterns

The PyTorch integration supports several common usage patterns demonstrated in the examples directory.

### Model Analysis and Validation

```python
from fickling.pytorch import PyTorchModelWrapper
from pathlib import Path

# Load and validate PyTorch model
wrapper = PyTorchModelWrapper(Path("model.pth"))
wrapper.validate_file_format()

# Check security
is_safe = wrapper.pickled.is_likely_safe
```

### Payload Injection

```python
# Injection via insertion method
wrapper.inject_payload(
    payload="print('Injected code')",
    output_path=Path("modified_model.pth"),
    injection="insertion"
)

# Injection via combination method
wrapper.inject_payload(
    payload="exec('malicious code')",
    output_path=Path("trojan_model.pth"), 
    injection="combination"
)
```

Sources: [example/pytorch_poc.py:148-151](), [test/test_pytorch.py:48-66]()

## Integration with Core Fickling Features

The PyTorch integration leverages several core fickling components:

- **Pickled Class**: All security analysis through [fickling.fickle.Pickled]()
- **Polyglot Detection**: Format identification via [fickling.polyglot]()
- **Security Analysis**: Inherits all analysis capabilities from [Security Analysis System](#2.2)
- **Error Handling**: Uses standard fickling exception types

The integration maintains compatibility with fickling's broader security architecture while providing PyTorch-specific optimizations and conveniences.

Sources: [fickling/pytorch.py:1-19](), [fickling/pytorch.py:111-120]()

---

# Page: File Format Support

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/polyglot.py](fickling/polyglot.py)
- [test/test_polyglot.py](test/test_polyglot.py)

</details>



This document covers fickling's multi-format file detection and polyglot file capabilities. The system can identify various serialization formats including PyTorch models, NumPy arrays, TAR archives, ZIP files, and pickle files. It also supports creating polyglot files that can be interpreted as multiple formats simultaneously.

For PyTorch-specific model security features, see [PyTorch Integration](#4.1). For code injection techniques, see [Code Injection and Manipulation](#4.3).

## Format Detection Architecture

The format detection system operates through a layered approach that analyzes file properties and identifies potential formats based on structural characteristics.

```mermaid
graph TB
    subgraph "Input Analysis"
        FILE["Input File"]
        PROPS["find_file_properties()"]
        RECURSIVE["find_file_properties_recursively()"]
    end
    
    subgraph "Format Checkers"
        TORCH_ZIP["_is_zipfile()"]
        STANDARD_ZIP["zipfile.is_zipfile()"]
        TAR_CHECK["tarfile.is_tarfile()"]
        PICKLE_CHECK["check_pickle()"]
        NUMPY_CHECK["check_numpy()"]
    end
    
    subgraph "PyTorch Identifiers"
        PYTORCH_FORMAT["identify_pytorch_file_format()"]
        LEGACY_FORMAT["check_if_legacy_format()"]
        MAR_FORMAT["check_if_model_archive_format()"]
    end
    
    subgraph "Property Analysis"
        ZIP_CONTENTS["check_and_find_in_zip()"]
        VERSION_CHECK["has_version"]
        DATA_PKL["has_data_pkl"]
        CONSTANTS_PKL["has_constants_pkl"]
        MODEL_JSON["has_model_json"]
    end
    
    FILE --> PROPS
    FILE --> RECURSIVE
    PROPS --> TORCH_ZIP
    PROPS --> STANDARD_ZIP
    PROPS --> TAR_CHECK
    PROPS --> PICKLE_CHECK
    PROPS --> NUMPY_CHECK
    
    PYTORCH_FORMAT --> LEGACY_FORMAT
    PYTORCH_FORMAT --> MAR_FORMAT
    TORCH_ZIP --> ZIP_CONTENTS
    ZIP_CONTENTS --> VERSION_CHECK
    ZIP_CONTENTS --> DATA_PKL
    ZIP_CONTENTS --> CONSTANTS_PKL
    ZIP_CONTENTS --> MODEL_JSON
    
    RECURSIVE --> ZIP_CONTENTS
    RECURSIVE --> TAR_CHECK
```

**Format Detection Pipeline**

Sources: [fickling/polyglot.py:110-163](), [fickling/polyglot.py:166-203]()

## PyTorch Format Support

Fickling supports comprehensive PyTorch format detection across multiple versions and serialization approaches. The system recognizes format evolution from early TAR-based serialization to modern ZIP-based approaches.

### Supported PyTorch Formats

| Format | Version | Structure | Key Indicators |
|--------|---------|-----------|----------------|
| PyTorch v0.1.1 | Early | TAR archive | `pickle`, `storages`, `tensors` files |
| PyTorch v0.1.10 | Legacy | Stacked pickles | Multiple pickle opcodes in sequence |
| TorchScript v1.0 | Early script | ZIP archive | `model.json` file |
| TorchScript v1.1 | Enhanced | ZIP archive | `model.json` + `attributes.pkl` |
| TorchScript v1.3 | Modern | ZIP archive | `data.pkl` + `constants.pkl` |
| TorchScript v1.4 | Current | ZIP archive | `data.pkl` + `constants.pkl` + `version` ≥ 2 |
| PyTorch v1.3 | Standard | ZIP archive | `data.pkl` only |
| Model Archive | Deployment | ZIP archive | `.py` + `.pt/.pth` + `.json` files |

```mermaid
graph TB
    subgraph "Format Classification Logic"
        TORCH_ZIP_CHECK["is_torch_zip == True"]
        
        V14_CONDITIONS["has_data_pkl AND has_constants_pkl AND has_version"]
        V13_CONDITIONS["has_data_pkl AND has_constants_pkl"]
        TS10_CONDITIONS["has_model_json AND has_constants_pkl"]
        TS11_CONDITIONS["has_model_json AND has_attributes_pkl"]
        V13_PYTORCH["has_data_pkl only"]
        
        LEGACY_TAR["is_tar AND legacy_format_check"]
        STACKED_PICKLE["is_valid_pickle"]
        MAR_FORMAT["is_standard_zip AND has_py_json_model"]
    end
    
    TORCH_ZIP_CHECK --> V14_CONDITIONS
    TORCH_ZIP_CHECK --> V13_CONDITIONS
    TORCH_ZIP_CHECK --> TS10_CONDITIONS
    TORCH_ZIP_CHECK --> TS11_CONDITIONS
    TORCH_ZIP_CHECK --> V13_PYTORCH
    
    V14_CONDITIONS --> TS14["TorchScript v1.4"]
    V13_CONDITIONS --> TS13["TorchScript v1.3"]
    TS10_CONDITIONS --> TS10["TorchScript v1.0"]
    TS11_CONDITIONS --> TS11["TorchScript v1.1"]
    V13_PYTORCH --> PYT13["PyTorch v1.3"]
    
    LEGACY_TAR --> PYT01["PyTorch v0.1.1"]
    STACKED_PICKLE --> PYT010["PyTorch v0.1.10"]
    MAR_FORMAT --> MAR["Model Archive Format"]
```

**PyTorch Format Decision Tree**

Sources: [fickling/polyglot.py:253-304](), [fickling/polyglot.py:264-272]()

### Format Detection Implementation

The `identify_pytorch_file_format()` function uses property-based detection with fallback mechanisms:

```mermaid
graph LR
    subgraph "Primary Detection"
        PROPS["find_file_properties()"]
        CONDITIONS["format_conditions list"]
        MATCH["Pattern Matching"]
    end
    
    subgraph "Fallback Checks"
        TAR_LEGACY["check_if_legacy_format()"]
        PICKLE_STACK["Stacked pickle detection"]
        MAR_CHECK["Model archive validation"]
    end
    
    subgraph "Results"
        FORMATS["Ranked format list"]
        CORRUPTION["Corruption detection"]
        PRIMARY["Most likely format"]
        SECONDARY["Alternative formats"]
    end
    
    PROPS --> CONDITIONS
    CONDITIONS --> MATCH
    MATCH --> TAR_LEGACY
    MATCH --> PICKLE_STACK
    MATCH --> MAR_CHECK
    
    TAR_LEGACY --> FORMATS
    PICKLE_STACK --> FORMATS
    MAR_CHECK --> FORMATS
    FORMATS --> CORRUPTION
    FORMATS --> PRIMARY
    FORMATS --> SECONDARY
```

**Format Identification Flow**

Sources: [fickling/polyglot.py:253-304](), [fickling/polyglot.py:206-221](), [fickling/polyglot.py:223-238]()

## NumPy Format Detection

The system includes specialized NumPy format detection that can distinguish between regular NumPy arrays and NumPy pickle files containing Python objects.

### NumPy Detection Process

The `check_numpy()` function performs header analysis to determine format and content type:

1. **Magic Number Validation**: Reads NumPy magic bytes using `npformat.read_magic()`
2. **Version Compatibility**: Validates against `npformat._header_size_info`
3. **Header Parsing**: Extracts and decodes header information
4. **Object Type Detection**: Uses `dtype.hasobject` to identify pickle content

```mermaid
graph TB
    subgraph "NumPy Analysis"
        MAGIC["npformat.read_magic()"]
        VERSION["Version validation"]
        HEADER["Header extraction"]
        DTYPE["dtype.hasobject check"]
    end
    
    subgraph "Results"
        NOT_NUMPY["False, False"]
        NUMPY_REGULAR["True, False"]
        NUMPY_PICKLE["True, True"]
    end
    
    MAGIC --> VERSION
    VERSION --> HEADER
    HEADER --> DTYPE
    
    MAGIC -.->|"ValueError"| NOT_NUMPY
    VERSION -.->|"Invalid version"| NOT_NUMPY
    DTYPE -->|"No objects"| NUMPY_REGULAR
    DTYPE -->|"Has objects"| NUMPY_PICKLE
```

**NumPy Format Detection Logic**

Sources: [fickling/polyglot.py:64-95]()

## Polyglot File Capabilities

Fickling supports creating polyglot files that can be interpreted as multiple formats. This enables advanced testing scenarios and security research.

### Supported Polyglot Combinations

The `create_polyglot()` function supports these specific combinations:

| Primary Format | Secondary Format | Output Type | Function |
|----------------|------------------|-------------|----------|
| PyTorch Model Archive | PyTorch v0.1.10 | `.mar.pt` | `create_mar_legacy_pickle_polyglot()` |
| PyTorch v1.3 | TorchScript v1.4 | `.pt` | `create_standard_torchscript_polyglot()` |
| PyTorch Model Archive | PyTorch v0.1.1 | `.mar.tar` | `create_mar_legacy_tar_polyglot()` |

### Polyglot Creation Process

```mermaid
graph TB
    subgraph "Input Processing"
        FILE1["First File"]
        FILE2["Second File"]
        TEMP_COPY["Temporary copies"]
        FORMAT_ID["Format identification"]
    end
    
    subgraph "Format Matching"
        MAR_LEGACY["MAR + v0.1.10"]
        PYTORCH_TS["v1.3 + TorchScript"]
        MAR_TAR["MAR + v0.1.1"]
    end
    
    subgraph "Creation Methods"
        APPEND["File appending"]
        ZIP_MERGE["ZIP file merging"]
        COMPONENT_COPY["Component extraction"]
    end
    
    subgraph "Output"
        POLYGLOT["Polyglot file"]
        VALIDATION["Format validation"]
        CLEANUP["Temporary cleanup"]
    end
    
    FILE1 --> TEMP_COPY
    FILE2 --> TEMP_COPY
    TEMP_COPY --> FORMAT_ID
    
    FORMAT_ID --> MAR_LEGACY
    FORMAT_ID --> PYTORCH_TS
    FORMAT_ID --> MAR_TAR
    
    MAR_LEGACY --> APPEND
    PYTORCH_TS --> ZIP_MERGE
    MAR_TAR --> APPEND
    
    APPEND --> POLYGLOT
    ZIP_MERGE --> COMPONENT_COPY
    COMPONENT_COPY --> POLYGLOT
    POLYGLOT --> VALIDATION
    VALIDATION --> CLEANUP
```

**Polyglot Creation Workflow**

Sources: [fickling/polyglot.py:366-399](), [fickling/polyglot.py:329-352]()

## Property Analysis Framework

The property analysis system provides granular file characteristics that support both format identification and security analysis.

### Core Properties

The `find_file_properties()` function extracts these key characteristics:

- **`is_torch_zip`**: PyTorch-compatible ZIP using `_is_zipfile()`
- **`is_tar`**: TAR archive detection using `tarfile.is_tarfile()`
- **`is_valid_pickle`**: Pickle content validation with minimum opcode length
- **`is_numpy`** / **`is_numpy_pickle`**: NumPy format and content analysis
- **`is_standard_zip`**: Standard ZIP format using `zipfile.is_zipfile()`
- **`is_standard_not_torch`**: Non-PyTorch ZIP files

### PyTorch-Specific Properties

For PyTorch ZIP files, the system checks for specific internal files:

- **`has_data_pkl`**: Main model data
- **`has_constants_pkl`**: TorchScript constants
- **`has_version`**: Version information
- **`has_model_json`**: Model metadata
- **`has_attributes_pkl`**: Model attributes

### Recursive Analysis

The `find_file_properties_recursively()` function extends analysis into archive contents:

```mermaid
graph TB
    subgraph "Recursive Analysis"
        BASE["find_file_properties()"]
        ZIP_CHECK["ZIP content analysis"]
        TAR_CHECK["TAR content analysis"]
        EXTRACT["Temporary extraction"]
        CHILD_ANALYSIS["Child file analysis"]
    end
    
    subgraph "Conditions"
        IS_ZIP["is_standard_zip AND not torch-specific"]
        IS_TAR["is_tar"]
        TORCH_EXCLUSION["No torch-specific files found"]
    end
    
    subgraph "Results"
        PROPERTIES["Enhanced properties"]
        CHILDREN["children dictionary"]
        NESTED["Nested file properties"]
    end
    
    BASE --> IS_ZIP
    BASE --> IS_TAR
    IS_ZIP --> TORCH_EXCLUSION
    TORCH_EXCLUSION --> ZIP_CHECK
    IS_TAR --> TAR_CHECK
    
    ZIP_CHECK --> EXTRACT
    TAR_CHECK --> EXTRACT
    EXTRACT --> CHILD_ANALYSIS
    CHILD_ANALYSIS --> CHILDREN
    CHILDREN --> PROPERTIES
    PROPERTIES --> NESTED
```

**Recursive Property Analysis**

Sources: [fickling/polyglot.py:166-203](), [fickling/polyglot.py:180-187](), [fickling/polyglot.py:190-201]()

---

# Page: Code Injection and Manipulation

# Code Injection and Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/fault_injection.py](example/fault_injection.py)
- [example/inject_mobilenet.py](example/inject_mobilenet.py)
- [example/numpy_poc.py](example/numpy_poc.py)
- [example/pytorch_poc.py](example/pytorch_poc.py)

</details>



This page covers fickling's capabilities for injecting arbitrary code into pickle files, creating exploits, and manipulating serialized data structures. These features are primarily used for security research, penetration testing, and understanding pickle-based attack vectors. For information about detecting and analyzing existing malicious pickles, see [Security Analysis System](#2.2). For PyTorch-specific model handling, see [PyTorch Integration](#4.1).

## Core Injection Mechanisms

The primary interface for code injection is the `Pickled` class from `fickling.fickle`, which provides methods to modify pickle bytecode and inject arbitrary Python code.

### The `insert_python_exec` Method

The core injection mechanism is `Pickled.insert_python_exec()`, which allows insertion of arbitrary Python code into pickle bytecode:

```mermaid
graph TB
    subgraph "Code Injection Flow"
        PAYLOAD[Python Code String]
        INSERT["Pickled.insert_python_exec()"]
        BYTECODE[Modified Pickle Bytecode]
        SERIALIZED[Injected Pickle File]
    end
    
    subgraph "Injection Parameters"
        RUN_FIRST["run_first: bool"]
        USE_OUTPUT["use_output_as_unpickle_result: bool"]
        LOCATION[Injection Location]
    end
    
    subgraph "Target Types"
        PYTORCH[PyTorch Models]
        NUMPY[NumPy Objects]
        GENERIC[Generic Python Objects]
    end
    
    PAYLOAD --> INSERT
    RUN_FIRST --> INSERT
    USE_OUTPUT --> INSERT
    INSERT --> BYTECODE
    BYTECODE --> SERIALIZED
    
    PYTORCH --> INSERT
    NUMPY --> INSERT
    GENERIC --> INSERT
```

**Sources:** [example/pytorch_poc.py:149](), [example/inject_mobilenet.py:19-20]()

### Basic Injection Pattern

The fundamental pattern for code injection involves loading a pickle, inserting code, and serializing the result:

| Step | Method | Purpose |
|------|--------|---------|
| 1. Load | `Pickled.load()` | Parse existing pickle into manipulable form |
| 2. Inject | `insert_python_exec()` | Add malicious or test code |
| 3. Serialize | `dumps()` or `dump()` | Generate modified pickle bytecode |
| 4. Verify | Security analysis | Confirm injection worked as expected |

**Sources:** [example/inject_mobilenet.py:17-21](), [example/numpy_poc.py:32-34]()

## Payload Creation Patterns

### Execution Payloads

Simple execution payloads run arbitrary code during unpickling:

```mermaid
graph LR
    subgraph "Payload Types"
        EXEC[exec() Statements]
        EVAL[eval() Expressions] 
        IMPORT[Import Hijacking]
        SYSTEM[System Commands]
    end
    
    subgraph "Delivery Methods"
        DIRECT[Direct Code String]
        ENCODED[Encoded/Obfuscated]
        MULTILINE[Multi-line Scripts]
    end
    
    subgraph "Execution Context"
        UNPICKLE[During Unpickling]
        METHOD_OVERRIDE[Method Override]
        REDUCE_EXPLOIT[__reduce__ Exploit]
    end
    
    EXEC --> DIRECT
    EVAL --> ENCODED
    IMPORT --> MULTILINE
    SYSTEM --> DIRECT
    
    DIRECT --> UNPICKLE
    ENCODED --> METHOD_OVERRIDE
    MULTILINE --> REDUCE_EXPLOIT
```

**Sources:** [example/pytorch_poc.py:143-146](), [example/inject_mobilenet.py:16](), [example/numpy_poc.py:16-17]()

### Data Exfiltration Payloads

Specialized payloads for data exfiltration demonstrate common attack patterns:

The PyTorch PoC includes a file listing payload that executes during model loading:

**Sources:** [example/pytorch_poc.py:143-149]()

### Method Override Payloads

More sophisticated attacks override existing methods on loaded objects:

**Sources:** [example/inject_mobilenet.py:16]()

## Model Manipulation Techniques

### PyTorch Model Injection

The `PyTorchModelWrapper` class demonstrates advanced manipulation of PyTorch model files:

```mermaid
graph TB
    subgraph "PyTorchModelWrapper"
        WRAPPER[PyTorchModelWrapper]
        CLONE[clone()]
        PICKLED_PROP[pickled property]
        SAVE[save()]
        LOAD[load()]
    end
    
    subgraph "Archive Handling"
        UNPACK[shutil.unpack_archive()]
        PICKLE_FILE[archive/data.pkl]
        REPACK[shutil.make_archive()]
    end
    
    subgraph "Injection Process"
        EXTRACT[Extract pickle from ZIP]
        INJECT_CODE[Insert payload]
        REBUILD[Rebuild archive]
    end
    
    WRAPPER --> CLONE
    WRAPPER --> PICKLED_PROP
    WRAPPER --> SAVE
    WRAPPER --> LOAD
    
    PICKLED_PROP --> UNPACK
    UNPACK --> PICKLE_FILE
    SAVE --> REPACK
    
    EXTRACT --> INJECT_CODE
    INJECT_CODE --> REBUILD
```

**Sources:** [example/pytorch_poc.py:42-84]()

### Fault Injection Integration

The fault injection example shows how fickling integrates with PyTorchFi for combined fault and code injection:

**Sources:** [example/fault_injection.py:36-61]()

## Advanced Injection Techniques

### Multi-Stage Payloads

Complex attacks can use `run_first` and `use_output_as_unpickle_result` parameters to control execution flow:

| Parameter | Effect | Use Case |
|-----------|--------|----------|
| `run_first=True` | Executes before normal unpickling | Setup code, environment modification |
| `run_first=False` | Executes after normal unpickling | Post-processing, cleanup |
| `use_output_as_unpickle_result=True` | Uses payload output as pickle result | Return value manipulation |
| `use_output_as_unpickle_result=False` | Preserves original object | Stealth injection |

**Sources:** [example/pytorch_poc.py:149]()

### Archive-Based Injection

For complex file formats like PyTorch models, injection involves:

1. Archive extraction
2. Pickle file modification  
3. Archive reconstruction

```mermaid
graph TB
    subgraph "Archive Injection Process"
        INPUT[model.zip]
        EXTRACT[Extract to temp dir]
        LOCATE[Find data.pkl]
        MODIFY[Inject payload]
        RECONSTRUCT[Rebuild archive]
        OUTPUT[malicious_model.zip]
    end
    
    subgraph "File Operations"
        UNPACK[shutil.unpack_archive]
        PICKLE_LOAD[Pickled.load]
        INSERT_EXEC[insert_python_exec]
        PICKLE_DUMP[pickled.dump]
        REPACK[shutil.make_archive]
    end
    
    INPUT --> EXTRACT
    EXTRACT --> LOCATE
    LOCATE --> MODIFY
    MODIFY --> RECONSTRUCT
    RECONSTRUCT --> OUTPUT
    
    EXTRACT --> UNPACK
    LOCATE --> PICKLE_LOAD
    MODIFY --> INSERT_EXEC
    MODIFY --> PICKLE_DUMP
    RECONSTRUCT --> REPACK
```

**Sources:** [example/pytorch_poc.py:63-77](), [example/pytorch_poc.py:86-104]()

## Safety Verification After Manipulation

### Confirming Injection Success

After injection, fickling can verify that the manipulation was successful and the resulting file is properly classified as unsafe:

```mermaid
graph LR
    subgraph "Verification Steps"
        INJECT[Inject Payload]
        ANALYZE[analyze.check_safety()]
        CLASSIFY[is_likely_safe Property]
        VERIFY[Assert Unsafe Classification]
    end
    
    subgraph "Safety Results"
        LIKELY_SAFE[LIKELY_SAFE]
        SUSPICIOUS[SUSPICIOUS] 
        LIKELY_UNSAFE[LIKELY_UNSAFE]
    end
    
    INJECT --> ANALYZE
    ANALYZE --> CLASSIFY
    CLASSIFY --> VERIFY
    
    ANALYZE --> LIKELY_SAFE
    ANALYZE --> SUSPICIOUS
    ANALYZE --> LIKELY_UNSAFE
```

**Sources:** [example/pytorch_poc.py:153-159](), [example/inject_mobilenet.py:32-34](), [example/numpy_poc.py:34-35]()

### Property Comparison

Advanced verification can compare AST properties and structure between original and modified objects:

**Sources:** [example/fault_injection.py:71-81]()

The verification process ensures that:
- The injection was successfully applied
- The resulting pickle is correctly identified as unsafe
- The malicious code will execute during unpickling
- The original functionality is preserved (if desired)

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)

</details>



This page covers the development workflow, testing framework, build system, and CI/CD processes for contributors working on the fickling codebase. It includes information about setting up the development environment, running tests, code quality tools, and the automated pipelines that maintain code quality and reliability.

For specific details about the test suite organization and individual test files, see [Testing Framework](#5.1). For build configuration and continuous integration setup, see [Build System and CI/CD](#5.2). For automated security scanning and quality checks, see [Security and Quality Assurance](#5.3).

## Development Workflow Overview

The fickling project uses a modern Python development workflow centered around a `Makefile` that provides standardized commands for common development tasks. The workflow supports virtual environment management, automated testing, code formatting, and distribution building.

### Development Environment Structure

```mermaid
graph TB
    subgraph "Development Environment"
        VENV["env/"]
        VENV_BIN["env/bin/ (Linux/Mac)<br/>env/Scripts/ (Windows)"]
        PYVENV_CFG["env/pyvenv.cfg"]
    end
    
    subgraph "Build System"
        MAKEFILE["Makefile"]
        PYPROJECT["pyproject.toml"]
        PIP_DEPS["pip install -e .[dev]"]
    end
    
    subgraph "Source Code"
        PY_MODULE["fickling/ (PY_MODULE)"]
        TEST_DIR["test/"]
        EXAMPLE_DIR["example/"]
        ALL_PY_SRCS["ALL_PY_SRCS variable"]
    end
    
    subgraph "Make Targets"
        DEV_TARGET["make dev"]
        TEST_TARGET["make test"]
        LINT_TARGET["make lint"] 
        FORMAT_TARGET["make format"]
        DIST_TARGET["make dist"]
        EDIT_TARGET["make edit"]
    end
    
    MAKEFILE --> VENV
    MAKEFILE --> PY_MODULE
    PYPROJECT --> PIP_DEPS
    PYVENV_CFG --> VENV_BIN
    
    DEV_TARGET --> VENV
    TEST_TARGET --> VENV_BIN
    LINT_TARGET --> ALL_PY_SRCS
    FORMAT_TARGET --> ALL_PY_SRCS
    
    ALL_PY_SRCS --> PY_MODULE
    ALL_PY_SRCS --> TEST_DIR
    ALL_PY_SRCS --> EXAMPLE_DIR
```

Sources: [Makefile:1-60](), [.github/workflows/tests.yml:1-44]()

## Build System and Make Targets

The `Makefile` defines several key variables and targets that standardize the development process:

### Core Variables

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `PY_MODULE` | `fickling` | Main Python module name |
| `VENV` | `env` | Virtual environment directory |
| `INSTALL_EXTRA` | `dev` | pip install extras (dev, test) |
| `ALL_PY_SRCS` | Auto-discovered | All Python source files |

### Available Make Targets

```mermaid
graph LR
    subgraph "Development Setup"
        DEV["make dev<br/>Creates venv + installs deps"]
    end
    
    subgraph "Code Quality"
        LINT["make lint<br/>ruff format --check<br/>ruff check"]
        FORMAT["make format<br/>ruff check --fix<br/>ruff format"]
    end
    
    subgraph "Testing"
        TEST["make test<br/>pytest --cov=fickling<br/>coverage report"]
    end
    
    subgraph "Distribution"
        DIST["make dist<br/>python -m build"]
    end
    
    subgraph "Utility"
        EDIT["make edit<br/>Opens all Python files"]
    end
    
    DEV --> LINT
    DEV --> FORMAT  
    DEV --> TEST
    DEV --> DIST
    
    LINT --> FORMAT
    TEST --> DIST
```

Sources: [Makefile:31-60]()

### Virtual Environment Management

The build system automatically manages Python virtual environments with cross-platform compatibility:

- **Linux/Mac**: Uses `$(VENV)/bin/` for executables
- **Windows**: Uses `$(VENV)/Scripts/` for executables  
- **Dependency Installation**: Installs fickling in editable mode with extras via `pip install -e .[$(INSTALL_EXTRA)]`

Sources: [Makefile:4-15](), [Makefile:25-29]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions for continuous integration with multiple workflows that ensure code quality and compatibility across Python versions.

### GitHub Actions Workflow Structure

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        TESTS_YML[".github/workflows/tests.yml<br/>Multi-Python Testing"]
        LINT_YML[".github/workflows/lint.yml<br/>Code Quality Checks"]
    end
    
    subgraph "Test Matrix Strategy"
        PYTHON_VERSIONS["Python 3.9, 3.10, 3.11, 3.12, 3.13"]
        UBUNTU["runs-on: ubuntu-latest"]
        TEST_COMMAND["make test INSTALL_EXTRA=test"]
    end
    
    subgraph "Quality Assurance"
        RUFF_LINT["ruff format --check"]
        RUFF_CHECK["ruff check fickling"]
        TOB_WORKFLOW["trailofbits/.github/.github/workflows/make-lint.yml@v0.1.3"]
    end
    
    subgraph "Pipeline Gates"
        ALL_TESTS_PASS["all-tests-pass job<br/>re-actors/alls-green@v1.2.2"]
        ALL_LINTS_PASS["all-lints-pass job<br/>re-actors/alls-green@v1.2.2"]
    end
    
    TESTS_YML --> PYTHON_VERSIONS
    TESTS_YML --> TEST_COMMAND
    TEST_COMMAND --> ALL_TESTS_PASS
    
    LINT_YML --> TOB_WORKFLOW
    TOB_WORKFLOW --> RUFF_LINT
    TOB_WORKFLOW --> RUFF_CHECK
    RUFF_CHECK --> ALL_LINTS_PASS
```

Sources: [.github/workflows/tests.yml:1-44](), [.github/workflows/lint.yml:1-29]()

### Test Workflow Details

The `tests.yml` workflow implements a comprehensive testing strategy:

- **Trigger Events**: Pushes to `master` branch and pull requests targeting `master`
- **Python Matrix**: Tests against Python versions 3.9 through 3.13
- **Test Execution**: Uses `make test INSTALL_EXTRA=test` to run the full test suite
- **Coverage Reporting**: Includes code coverage analysis via pytest-cov
- **Pipeline Gate**: `all-tests-pass` job ensures all matrix tests succeed before marking the build as successful

Sources: [.github/workflows/tests.yml:6-10](), [.github/workflows/tests.yml:16-17](), [.github/workflows/tests.yml:29]()

### Lint Workflow Details  

The `lint.yml` workflow leverages Trail of Bits' reusable workflow:

- **External Workflow**: Uses `trailofbits/.github/.github/workflows/make-lint.yml@v0.1.3`
- **Python Version**: Fixed to Python 3.9 for consistent linting
- **Tools**: Executes ruff-based linting and formatting checks via the Makefile
- **Pipeline Gate**: `all-lints-pass` job prevents merging if any linting issues exist

Sources: [.github/workflows/lint.yml:11-14](), [.github/workflows/lint.yml:16-28]()

## Testing and Quality Assurance Tools

The project uses modern Python tooling for code quality and testing:

### Code Quality Stack

| Tool | Purpose | Configuration |
|------|---------|---------------|  
| **ruff** | Linting and formatting | Checks `fickling/` module, formats all Python sources |
| **pytest** | Test execution | Runs tests in `test/` directory with coverage |
| **coverage** | Code coverage | Generates coverage reports for `fickling` module |

### Testing Commands

The testing workflow supports flexible dependency installation:

- **Development Testing**: `make test` (uses `INSTALL_EXTRA=dev`)  
- **CI Testing**: `make test INSTALL_EXTRA=test` (minimal test dependencies)
- **Coverage Analysis**: Automatically included via `pytest --cov=fickling test/`

Sources: [Makefile:46-50](), [.github/workflows/tests.yml:29]()

## Development Environment Setup

To set up a development environment for contributing to fickling:

1. **Create Virtual Environment**: `make dev` automatically creates `env/pyvenv.cfg` and installs dependencies
2. **Install Development Dependencies**: Uses `pip install -e .[dev]` for editable installation
3. **Verify Setup**: Run `make test` to ensure all tests pass
4. **Code Quality**: Use `make format` to format code and `make lint` to check quality

The development setup is designed to be reproducible across different operating systems and Python versions, with automatic detection of Windows vs Unix-style virtual environment structures.

Sources: [Makefile:25-32](), [Makefile:7-11]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [test/test_crashes.py](test/test_crashes.py)
- [test/test_pickle.py](test/test_pickle.py)

</details>



This document covers the testing framework used in fickling to ensure correctness, regression prevention, and quality assurance of the pickle analysis and manipulation capabilities. The testing system validates core functionality including pickle parsing, security analysis, code injection, and CLI operations across multiple Python versions.

For information about the broader build system and continuous integration, see [Build System and CI/CD](#5.2). For details about automated security scanning and code quality checks, see [Security and Quality Assurance](#5.3).

## Test Suite Organization

The fickling test suite is organized into specialized test modules that target different aspects of the system:

```mermaid
graph TB
    subgraph "Test Modules"
        TestPickle["test/test_pickle.py<br/>TestInterpreter Class<br/>Core Functionality Tests"]
        TestCrashes["test/test_crashes.py<br/>TestCrashes Class<br/>Regression Tests"]
    end
    
    subgraph "Test Categories"
        CorrectnessTests["Correctness Tests<br/>Data Type Validation"]
        InjectionTests["Code Injection Tests<br/>Payload Insertion"]
        StackedTests["Stacked Pickle Tests<br/>Multi-file Handling"]
        RegressionTests["Crash Prevention<br/>Edge Case Handling"]
    end
    
    subgraph "Core Components Under Test"
        FickleCore["fickling.fickle<br/>Pickled, StackedPickle"]
        Interpreter["Interpreter<br/>Stack VM"]
        Analysis["fickling.analysis<br/>check_safety"]
        CLI["fickling.cli<br/>main function"]
    end
    
    TestPickle --> CorrectnessTests
    TestPickle --> InjectionTests
    TestPickle --> StackedTests
    TestCrashes --> RegressionTests
    
    CorrectnessTests --> FickleCore
    CorrectnessTests --> Interpreter
    InjectionTests --> FickleCore
    InjectionTests --> CLI
    StackedTests --> FickleCore
    RegressionTests --> FickleCore
    
    InjectionTests --> Analysis
```

Sources: [test/test_pickle.py:1-247](), [test/test_crashes.py:1-63]()

## Core Testing Utilities

The testing framework provides several specialized utilities and decorators for comprehensive validation:

### Testing Decorators

| Decorator | Purpose | Usage |
|-----------|---------|-------|
| `correctness_test` | Validates pickle roundtrip correctness | Tests data type preservation |
| `stacked_correctness_test` | Tests multiple pickles in sequence | Validates `StackedPickle` functionality |
| `unparse_test` | Ensures AST unparsing doesn't crash | Regression testing for complex pickles |

### Helper Functions

The `get_result` function provides a standardized way to execute generated AST code and extract results:

```mermaid
graph LR
    PickledInput["Pickled Object"] --> ASTGeneration["pickled.ast"]
    ASTGeneration --> CodeUnparse["unparse(ast)"]
    CodeUnparse --> Execution["exec(code, globals, locals)"]
    Execution --> Result["local_vars['result']"]
```

Sources: [test/test_pickle.py:16-22](), [test/test_pickle.py:25-34](), [test/test_pickle.py:37-59]()

## Test Categories and Coverage

### Data Type Correctness Tests

The `TestInterpreter` class validates fickling's ability to correctly handle fundamental Python data types:

| Test Method | Data Type | Validation |
|-------------|-----------|------------|
| `test_int` | Integer | `1337` |
| `test_lists` | List | `[1, 2, 3, 4, 5]` |
| `test_tuples` | Tuple | `(1, 2, 3, 4, 5)` |
| `test_dicts` | Dictionary | `{"a": 1, "b": 2}` |
| `test_strings` | String | `"abcdefg"` |
| `test_bytes` | Bytes | `b"abcdefg"` |

### Advanced Operation Tests

The framework tests complex pickle operations including function calls and instance creation:

- **Function Call Testing**: Validates `Global`, `Mark`, `Unicode`, `Tuple`, and `Reduce` opcodes [test/test_pickle.py:87-98]()
- **Instance Creation**: Tests `Inst.create` functionality [test/test_pickle.py:100-109]()
- **Serialization Roundtrip**: Ensures `dumps()` produces identical output [test/test_pickle.py:111-114]()

### Code Injection Testing

The test suite extensively validates code injection capabilities through multiple scenarios:

```mermaid
graph TB
    subgraph "Injection Test Scenarios"
        BasicInjection["test_insert<br/>Basic Python Evaluation"]
        ListArgInjection["test_insert_list_arg<br/>Complex Data Structures"]
        ExecutionOrder["test_insert_run_last<br/>Execution Timing Control"]
        OutputReplacement["test_insert_run_last_replace_output<br/>Result Substitution"]
        StackedInjection["test_insert_stacked<br/>Multi-file Injection"]
    end
    
    subgraph "Validation Points"
        StackCleanup["Stack Cleanup<br/>len(interpreter.stack) == 0"]
        OutputCorrectness["Result Validation<br/>loads(pickled.dumps())"]
        SecurityAnalysis["Safety Checking<br/>check_safety()"]
        UnusedVars["Variable Analysis<br/>unused_variables()"]
    end
    
    BasicInjection --> StackCleanup
    BasicInjection --> OutputCorrectness
    ListArgInjection --> StackCleanup
    ListArgInjection --> OutputCorrectness
    ExecutionOrder --> StackCleanup
    ExecutionOrder --> OutputCorrectness
    OutputReplacement --> OutputCorrectness
    StackedInjection --> OutputCorrectness
    
    BasicInjection --> SecurityAnalysis
    BasicInjection --> UnusedVars
```

Sources: [test/test_pickle.py:116-234]()

### Regression Testing

The `TestCrashes` class prevents regressions by testing previously problematic inputs:

- **Stable Diffusion Model**: Tests complex PyTorch model pickle that caused crashes [test/test_crashes.py:27-47]()
- **POP_MARK Opcode**: Validates handling of stack manipulation opcodes [test/test_crashes.py:49-57]()
- **OBJ Opcode**: Tests object instantiation opcode correctness [test/test_crashes.py:59-62]()

Sources: [test/test_crashes.py:1-63]()

## Test Execution and CI Integration

### Local Test Execution

Tests are executed using the build system's `make` command:

```bash
make test INSTALL_EXTRA=test
```

### Continuous Integration Matrix

The GitHub Actions workflow runs tests across multiple Python versions to ensure compatibility:

```mermaid
graph LR
    subgraph "Python Version Matrix"
        Python39["Python 3.9"]
        Python310["Python 3.10"] 
        Python311["Python 3.11"]
        Python312["Python 3.12"]
        Python313["Python 3.13"]
    end
    
    subgraph "CI Workflow"
        Checkout["actions/checkout@v5"]
        SetupPython["actions/setup-python@v5"]
        RunTests["make test INSTALL_EXTRA=test"]
        CheckResults["re-actors/alls-green"]
    end
    
    Python39 --> SetupPython
    Python310 --> SetupPython
    Python311 --> SetupPython
    Python312 --> SetupPython
    Python313 --> SetupPython
    
    SetupPython --> RunTests
    RunTests --> CheckResults
```

The CI system includes dependency caching based on `pyproject.toml` and requires all test jobs to pass before allowing merges.

Sources: [.github/workflows/tests.yml:1-44]()

## Test Infrastructure and Validation

### Security Analysis Integration

The testing framework integrates with fickling's security analysis system to validate threat detection:

- **Severity Classification**: Tests verify correct classification as `LIKELY_SAFE`, `SUSPICIOUS`, or `OVERTLY_MALICIOUS`
- **JSON Output**: Security analysis results are written to temporary JSON files for validation
- **Unused Variable Detection**: Tests confirm detection of suspicious unused variables in injected code

### Stack Management Validation

Critical tests ensure proper stack management during pickle interpretation:

- **Stack Cleanup**: All injection tests verify the interpreter stack is empty after execution
- **Variable Isolation**: Tests confirm injected code doesn't interfere with the original pickle's execution context
- **Result Integrity**: Validation ensures the correct unpickle result is produced regardless of injection timing

Sources: [test/test_pickle.py:123-127](), [test/test_pickle.py:180-191](), [test/test_pickle.py:235-246]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)

</details>



This document covers the build system, continuous integration, and release automation for fickling. The build system uses a `Makefile` for local development tasks, while GitHub Actions handles automated testing, linting, and PyPI publishing. For information about the actual test suite organization and coverage, see [Testing Framework](#5.1). For details about security scanning and quality checks, see [Security and Quality Assurance](#5.3).

## Build System Architecture

The fickling project uses a `Makefile`-based build system that manages Python virtual environments, development dependencies, and common development tasks. The build system is designed to work across platforms and integrates with the project's `pyproject.toml` configuration.

### Core Build System Workflow

```mermaid
graph TB
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml<br/>Project Metadata & Dependencies"]
        MAKEFILE["Makefile<br/>Build Targets & Tasks"]
    end
    
    subgraph "Development Environment"
        VENV_CHECK["$(VENV)/pyvenv.cfg<br/>Virtual Environment Check"]
        VENV_CREATE["python -m venv env<br/>Environment Creation"]
        DEPS_INSTALL["pip install -e .[INSTALL_EXTRA]<br/>Dependency Installation"]
    end
    
    subgraph "Build Targets"
        DEV_TARGET["make dev<br/>Development Setup"]
        LINT_TARGET["make lint<br/>Code Quality Checks"]
        FORMAT_TARGET["make format<br/>Code Formatting"]
        TEST_TARGET["make test<br/>Test Execution"]
        DIST_TARGET["make dist<br/>Distribution Building"]
    end
    
    subgraph "Quality Tools"
        RUFF_CHECK["ruff check $(PY_MODULE)<br/>Linting"]
        RUFF_FORMAT["ruff format $(ALL_PY_SRCS)<br/>Formatting"]
        PYTEST_COV["pytest --cov=$(PY_MODULE)<br/>Testing with Coverage"]
        BUILD_TOOL["python -m build<br/>Package Building"]
    end
    
    PYPROJECT --> VENV_CREATE
    MAKEFILE --> DEV_TARGET
    DEV_TARGET --> VENV_CHECK
    VENV_CHECK --> VENV_CREATE
    VENV_CREATE --> DEPS_INSTALL
    
    LINT_TARGET --> RUFF_CHECK
    LINT_TARGET --> RUFF_FORMAT
    FORMAT_TARGET --> RUFF_CHECK
    FORMAT_TARGET --> RUFF_FORMAT
    TEST_TARGET --> PYTEST_COV
    DIST_TARGET --> BUILD_TOOL
    
    DEPS_INSTALL --> LINT_TARGET
    DEPS_INSTALL --> FORMAT_TARGET  
    DEPS_INSTALL --> TEST_TARGET
    DEPS_INSTALL --> DIST_TARGET
```

**Sources:** [Makefile:1-60](), [pyproject.toml]()

### Build Target Details

The `Makefile` defines several key targets for development workflows:

| Target | Purpose | Dependencies | Key Commands |
|--------|---------|--------------|--------------|
| `dev` | Setup development environment | `$(VENV)/pyvenv.cfg` | `python -m venv env`, `pip install -e .[dev]` |
| `lint` | Code quality checks | `$(VENV_EXISTS)` | `ruff format --check`, `ruff check` |
| `format` | Automatic code formatting | `$(VENV_EXISTS)` | `ruff check --fix`, `ruff format` |
| `test` | Run test suite with coverage | `$(VENV_EXISTS)` | `pytest --cov=fickling`, `coverage report` |
| `dist` | Build distributions | `$(VENV_EXISTS)` | `python -m build` |

The build system uses the `ALL_PY_SRCS` variable to identify all Python source files across the `fickling` module, `test` directory, and `example` directory [Makefile:17-19]().

**Sources:** [Makefile:31-55]()

## CI/CD Pipeline Overview

The continuous integration and deployment pipeline consists of three main GitHub Actions workflows that handle testing, linting, and publishing.

### GitHub Actions Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH_MASTER["Push to master"]
        PULL_REQUEST["Pull Request"]
        GITHUB_RELEASE["GitHub Release Published"]
    end
    
    subgraph "CI Workflows"
        TESTS_WORKFLOW[".github/workflows/tests.yml<br/>Multi-Python Testing"]
        LINT_WORKFLOW[".github/workflows/lint.yml<br/>Code Quality"]
    end
    
    subgraph "CD Workflow"
        RELEASE_WORKFLOW[".github/workflows/release.yml<br/>PyPI Publishing"]
    end
    
    subgraph "Test Execution"
        PYTHON_MATRIX["Python 3.9, 3.10, 3.11, 3.12, 3.13<br/>Matrix Strategy"]
        MAKE_TEST["make test INSTALL_EXTRA=test<br/>Test Execution"]
        ALL_TESTS_PASS["all-tests-pass<br/>Aggregate Check"]
    end
    
    subgraph "Lint Execution"
        TRAIL_OF_BITS_LINT["trailofbits/.github/.github/workflows/make-lint.yml<br/>Shared Lint Workflow"]
        PYTHON_39["Python 3.9<br/>Lint Environment"]
    end
    
    subgraph "Release Execution"
        BUILD_RELEASE["build-release Job<br/>Ubuntu Latest"]
        MAKE_DIST["make dist<br/>Distribution Building"]
        UPLOAD_ARTIFACT["Upload fickling-dists<br/>Artifact Storage"]
        PUBLISH_JOB["publish Job<br/>PyPI Publishing"]
        TRUSTED_PUBLISHING["pypa/gh-action-pypi-publish<br/>Trusted Publishing"]
    end
    
    PUSH_MASTER --> TESTS_WORKFLOW
    PUSH_MASTER --> LINT_WORKFLOW
    PULL_REQUEST --> TESTS_WORKFLOW
    PULL_REQUEST --> LINT_WORKFLOW
    GITHUB_RELEASE --> RELEASE_WORKFLOW
    
    TESTS_WORKFLOW --> PYTHON_MATRIX
    PYTHON_MATRIX --> MAKE_TEST
    MAKE_TEST --> ALL_TESTS_PASS
    
    LINT_WORKFLOW --> TRAIL_OF_BITS_LINT
    TRAIL_OF_BITS_LINT --> PYTHON_39
    
    RELEASE_WORKFLOW --> BUILD_RELEASE
    BUILD_RELEASE --> MAKE_DIST
    MAKE_DIST --> UPLOAD_ARTIFACT
    UPLOAD_ARTIFACT --> PUBLISH_JOB
    PUBLISH_JOB --> TRUSTED_PUBLISHING
```

**Sources:** [.github/workflows/tests.yml:1-44](), [.github/workflows/lint.yml:1-29](), [.github/workflows/release.yml:1-46]()

## Development Workflow

The development workflow integrates local build targets with CI/CD automation to ensure code quality and compatibility.

### Local Development Process

```mermaid
graph LR
    subgraph "Developer Actions"
        CODE_CHANGE["Code Changes"]
        LOCAL_DEV["make dev<br/>Environment Setup"]
        LOCAL_FORMAT["make format<br/>Auto-formatting"]
        LOCAL_LINT["make lint<br/>Quality Checks"]
        LOCAL_TEST["make test<br/>Test Execution"]
    end
    
    subgraph "Version Control"
        GIT_COMMIT["git commit"]
        GIT_PUSH["git push"]
        PULL_REQUEST["Pull Request"]
    end
    
    subgraph "CI Validation"
        CI_TESTS["tests.yml<br/>Multi-Python Testing"]
        CI_LINT["lint.yml<br/>Code Quality"]
        MERGE_READY["Ready to Merge"]
    end
    
    CODE_CHANGE --> LOCAL_DEV
    LOCAL_DEV --> LOCAL_FORMAT
    LOCAL_FORMAT --> LOCAL_LINT
    LOCAL_LINT --> LOCAL_TEST
    LOCAL_TEST --> GIT_COMMIT
    GIT_COMMIT --> GIT_PUSH
    GIT_PUSH --> PULL_REQUEST
    PULL_REQUEST --> CI_TESTS
    PULL_REQUEST --> CI_LINT
    CI_TESTS --> MERGE_READY
    CI_LINT --> MERGE_READY
```

**Sources:** [Makefile:31-50](), [.github/workflows/tests.yml:6-10](), [.github/workflows/lint.yml:3-8]()

## Release Process

The release process is fully automated through GitHub Actions and uses PyPI's trusted publishing feature for secure package distribution.

### Release Pipeline Details

The release workflow [.github/workflows/release.yml]() consists of two sequential jobs:

1. **build-release**: Builds distribution packages on Ubuntu using `make dist` [.github/workflows/release.yml:8-28]()
2. **publish**: Downloads artifacts and publishes to PyPI using trusted publishing [.github/workflows/release.yml:29-46]()

The workflow is triggered only on GitHub release publication events [.github/workflows/release.yml:3-5]() and requires specific permissions for trusted publishing and artifact management [.github/workflows/release.yml:32-34]().

**Sources:** [.github/workflows/release.yml:1-46]()

## Configuration Management

### Virtual Environment Configuration

The build system uses flexible virtual environment management with cross-platform support:

- Virtual environment path: `VENV` variable (defaults to `env`) [Makefile:4]()
- Binary path resolution: Windows (`Scripts`) vs Unix (`bin`) [Makefile:7-11]()
- Dependency installation: Configurable via `INSTALL_EXTRA` (defaults to `dev`) [Makefile:15]()

### Python Version Matrix

CI testing covers all supported Python versions in a matrix strategy:

```
python-version: ["3.9", "3.10", "3.11", "3.12", "3.13"]
```

This ensures compatibility across the full range of supported Python releases [.github/workflows/tests.yml:17]().

### Build Tools Integration

The build system integrates several tools:

- **ruff**: For linting and code formatting [Makefile:37-38, 42-44]()
- **pytest**: For test execution with coverage reporting [Makefile:49]()
- **build**: For creating wheel and source distributions [Makefile:55]()
- **coverage**: For generating test coverage reports [Makefile:50]()

**Sources:** [Makefile:1-60](), [.github/workflows/tests.yml:16-17](), [pyproject.toml]()

---

# Page: Security and Quality Assurance

# Security and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/pip-audit.yml](.github/workflows/pip-audit.yml)
- [Makefile](Makefile)

</details>



This document covers the automated security scanning, code quality enforcement, and dependency management systems that ensure fickling maintains high security and code quality standards. It focuses specifically on vulnerability scanning, static analysis tools, and automated quality gates in the development pipeline.

For general testing strategies and test execution, see [Testing Framework](#5.1). For broader CI/CD pipeline information and build processes, see [Build System and CI/CD](#5.2).

## Dependency Vulnerability Scanning

The fickling project implements automated dependency security scanning using `pip-audit` to detect known vulnerabilities in Python packages. This scanning runs on multiple triggers to ensure comprehensive coverage.

### pip-audit Integration

The dependency scanning workflow is configured in [.github/workflows/pip-audit.yml:1-37]() and operates on three triggers:

| Trigger Type | Schedule | Purpose |
|-------------|----------|---------|
| Push events | On `master` branch | Immediate scan on changes |
| Pull requests | Against `master` | Pre-merge vulnerability detection |
| Scheduled scan | Daily at 12:00 UTC | Regular security monitoring |

The scanning process creates an isolated virtual environment, installs the fickling project with all dependencies, and uses the `pypa/gh-action-pip-audit@v1.1.0` action to perform the vulnerability assessment.

```mermaid
graph TB
    subgraph "Dependency Security Pipeline"
        TRIGGER_PUSH["push to master"]
        TRIGGER_PR["pull_request"]
        TRIGGER_SCHEDULE["daily cron: 0 12 * * *"]
        
        SETUP["actions/setup-python@v5<br/>Python 3.10"]
        VENV["python -m venv /tmp/pip-audit-env"]
        INSTALL["pip install ."]
        
        AUDIT["pypa/gh-action-pip-audit@v1.1.0"]
        
        RESULTS_PASS["✅ No vulnerabilities found"]
        RESULTS_FAIL["❌ Vulnerabilities detected"]
    end
    
    TRIGGER_PUSH --> SETUP
    TRIGGER_PR --> SETUP
    TRIGGER_SCHEDULE --> SETUP
    
    SETUP --> VENV
    VENV --> INSTALL
    INSTALL --> AUDIT
    
    AUDIT --> RESULTS_PASS
    AUDIT --> RESULTS_FAIL
```

Sources: [.github/workflows/pip-audit.yml:1-37]()

## Code Quality and Linting

The project uses `ruff` as the primary code quality tool, providing both formatting and linting capabilities. The quality enforcement is integrated into both local development workflows and CI/CD pipelines.

### Ruff Configuration

The linting system is configured through the Makefile and enforces consistent code style and quality standards:

```mermaid
graph LR
    subgraph "Local Development"
        MAKE_LINT["make lint"]
        MAKE_FORMAT["make format"]
    end
    
    subgraph "Ruff Operations"
        FORMAT_CHECK["ruff format --check"]
        RUFF_CHECK["ruff check"]
        RUFF_FIX["ruff check --fix"]
        FORMAT_APPLY["ruff format"]
    end
    
    subgraph "File Targets"
        PY_SOURCES["ALL_PY_SRCS<br/>fickling/*.py<br/>test/*.py<br/>example/*.py"]
        PY_MODULE["PY_MODULE<br/>fickling/"]
    end
    
    MAKE_LINT --> FORMAT_CHECK
    MAKE_LINT --> RUFF_CHECK
    
    MAKE_FORMAT --> RUFF_FIX
    MAKE_FORMAT --> FORMAT_APPLY
    
    FORMAT_CHECK --> PY_SOURCES
    RUFF_CHECK --> PY_MODULE
    RUFF_FIX --> PY_MODULE
    FORMAT_APPLY --> PY_SOURCES
```

The linting configuration in [Makefile:34-44]() targets all Python source files across the project, including the main module, tests, and examples. The system provides two modes:

- **Check mode**: Validates formatting and code quality without making changes
- **Fix mode**: Automatically corrects issues where possible

Sources: [Makefile:17-19](), [Makefile:34-44]()

## Automated Quality Assurance Pipeline

The CI/CD pipeline includes dedicated quality assurance workflows that must pass before code can be merged. The system uses a distributed approach with specialized workflows for different quality checks.

### CI/CD Quality Gates

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        LINT_WORKFLOW[".github/workflows/lint.yml"]
        AUDIT_WORKFLOW[".github/workflows/pip-audit.yml"]
        
        subgraph "Lint Job Details"
            TOB_WORKFLOW["trailofbits/.github/.github/workflows/make-lint.yml@v0.1.3"]
            PYTHON_VERSION["Python 3.9"]
            LINT_PYTHON["lint-python job"]
        end
        
        ALL_LINTS["all-lints-pass job"]
        ALLS_GREEN["re-actors/alls-green@v1.2.2"]
    end
    
    subgraph "Quality Gates"
        GATE_LINT["✅ Code Quality"]
        GATE_SECURITY["✅ Dependency Security"]
        MERGE_READY["🚀 Merge Ready"]
    end
    
    LINT_WORKFLOW --> TOB_WORKFLOW
    TOB_WORKFLOW --> PYTHON_VERSION
    PYTHON_VERSION --> LINT_PYTHON
    
    LINT_PYTHON --> ALL_LINTS
    ALL_LINTS --> ALLS_GREEN
    
    LINT_PYTHON --> GATE_LINT
    AUDIT_WORKFLOW --> GATE_SECURITY
    
    GATE_LINT --> MERGE_READY
    GATE_SECURITY --> MERGE_READY
```

The quality pipeline implements several key features:

- **Reusable workflows**: Uses Trail of Bits' standardized linting workflow
- **Quality gates**: All linting jobs must pass for merging
- **Dependency coordination**: The `all-lints-pass` job waits for all quality checks

Sources: [.github/workflows/lint.yml:1-29]()

## Security-Focused Quality Checks

The quality assurance system includes several security-focused checks that align with fickling's mission as a security-oriented pickle analysis tool.

### Virtual Environment Isolation

Both the dependency scanning and development workflows emphasize isolation through virtual environments:

| Component | Isolation Method | Security Benefit |
|-----------|------------------|------------------|
| pip-audit | Dedicated venv `/tmp/pip-audit-env` | Prevents dependency pollution |
| Development | Configurable `VENV` directory | Clean dependency management |
| Testing | Coverage isolation | Accurate security coverage metrics |

### Quality Metrics Integration

The Makefile integrates quality metrics with security testing through the test target [Makefile:46-50]():

```mermaid
graph LR
    subgraph "Testing with Quality Metrics"
        TEST_TARGET["make test"]
        PYTEST_COV["pytest --cov=fickling test/"]
        COV_REPORT["python -m coverage report"]
    end
    
    subgraph "Quality Outputs"
        COVERAGE_DATA["Coverage metrics"]
        TEST_RESULTS["Security test results"]
        QUALITY_REPORT["Combined quality report"]
    end
    
    TEST_TARGET --> PYTEST_COV
    PYTEST_COV --> COV_REPORT
    
    PYTEST_COV --> COVERAGE_DATA
    PYTEST_COV --> TEST_RESULTS
    COV_REPORT --> QUALITY_REPORT
```

This integration ensures that security-related code paths are adequately tested and that quality metrics reflect the actual security testing coverage.

### Development Environment Configuration

The build system supports configurable development environments through environment variables:

- `VENV`: Custom virtual environment path
- `INSTALL_EXTRA`: Selective dependency installation for security-focused development

Sources: [Makefile:1-29](), [Makefile:46-50]()

---

# Page: Migration and Compatibility

# Migration and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/pickle.py](fickling/pickle.py)

</details>



This document covers version compatibility, breaking changes, and migration paths for the fickling library. It provides guidance for users upgrading between versions and handling deprecated functionality.

For detailed step-by-step migration instructions for the module rename, see [Module Deprecation Guide](#6.1).

## Overview of Breaking Changes

The primary compatibility concern in fickling's development history is the major module reorganization that occurred in version 0.0.8, where the core module `fickling.pickle` was renamed to `fickling.fickle` to avoid naming conflicts with Python's standard library `pickle` module.

### Major Module Rename (v0.0.8)

The most significant breaking change affects the core module import path:

| Before v0.0.8 | After v0.0.8 |
|---------------|--------------|
| `from fickling.pickle import *` | `from fickling.fickle import *` |
| `import fickling.pickle` | `import fickling.fickle` |

## Migration Timeline

```mermaid
timeline
    title "fickling Migration Timeline"
    section Pre v0.0.8
        Legacy Module : fickling.pickle
                      : Core functionality
                      : Full API available
    section v0.0.8
        Deprecation Warning : fickling.pickle deprecated
                           : fickling.fickle introduced
                           : Backward compatibility maintained
    section Future Release
        Module Removal : fickling.pickle removed
                      : fickling.fickle only
                      : Breaking change
```

Sources: [fickling/pickle.py:5-10]()

## Current Compatibility Layer

The current implementation maintains backward compatibility through a deprecation wrapper that preserves existing functionality while warning users about the impending change.

### Deprecation Implementation

```mermaid
graph TD
    UserCode["User Code<br/>import fickling.pickle"]
    DepWrapper["fickling.pickle<br/>Deprecation Wrapper"]
    Warning["DeprecationWarning<br/>stacklevel=2"]
    CoreModule["fickling.fickle<br/>Core Implementation"]
    
    UserCode --> DepWrapper
    DepWrapper --> Warning
    DepWrapper --> CoreModule
    
    DepWrapper --> UserCode
```

The deprecation mechanism works through a simple import redirection with warning:

- All functionality from `fickling.fickle` is re-exported via `from fickling.fickle import *`
- A `DeprecationWarning` is issued with `stacklevel=2` to point to the user's import statement
- Full backward compatibility is maintained during the transition period

Sources: [fickling/pickle.py:1-11]()

## Version Compatibility Matrix

| fickling Version | fickling.pickle | fickling.fickle | Status | Python Versions |
|------------------|-----------------|-----------------|---------|-----------------|
| < 0.0.8 | ✅ Primary | ❌ N/A | Legacy | 3.7+ |
| 0.0.8+ | ⚠️ Deprecated | ✅ Primary | Transition | 3.7+ |
| Future | ❌ Removed | ✅ Only | Breaking | 3.7+ |

## Migration Impact Assessment

### Low Impact Changes
- API functionality remains identical
- No behavioral changes to core features
- Import path modification only

### Medium Impact Changes  
- Build systems and CI/CD may need updates
- Documentation and examples require revision
- IDE auto-imports may reference deprecated module

### High Impact Changes
- Future removal will break unmigrated code
- Third-party integrations must be updated
- Automated tools may need configuration changes

## Migration Process Overview

```mermaid
graph LR
    subgraph "Assessment Phase"
        Audit["Code Audit<br/>Find imports"]
        Dependencies["Check Dependencies<br/>Third-party usage"]
    end
    
    subgraph "Migration Phase"  
        Update["Update Imports<br/>pickle → fickle"]
        Test["Regression Testing<br/>Verify functionality"]
        Deploy["Deploy Changes<br/>Remove warnings"]
    end
    
    subgraph "Validation Phase"
        Monitor["Monitor Warnings<br/>Check logs"]
        Verify["Verify Operation<br/>No deprecations"]
    end
    
    Audit --> Dependencies
    Dependencies --> Update
    Update --> Test
    Test --> Deploy
    Deploy --> Monitor
    Monitor --> Verify
```

The migration process involves systematic replacement of import statements while maintaining full functionality testing throughout the transition.

Sources: [fickling/pickle.py:5-10]()

## Compatibility Best Practices

### For Library Users
- Update imports proactively before the deprecation deadline
- Test applications thoroughly after migration  
- Monitor deprecation warnings in logs
- Pin fickling versions if immediate migration is not feasible

### For Library Developers
- Use the new `fickling.fickle` module in new code
- Avoid depending on the deprecated `fickling.pickle` module
- Document the migration requirement for downstream users
- Consider version constraints in dependency specifications

### For CI/CD Systems
- Configure warning detection for deprecation messages
- Update automated import checking tools
- Validate that no deprecated imports remain in production deployments
- Plan staged rollouts to validate compatibility

Sources: [fickling/pickle.py:1-11]()

---

# Page: Module Deprecation Guide

# Module Deprecation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/fickle.py](fickling/fickle.py)
- [fickling/pickle.py](fickling/pickle.py)

</details>



This document covers the critical module rename from `fickling.pickle` to `fickling.fickle` that occurred in version 0.0.8. It provides migration guidance for users who need to update their import statements and understand the compatibility bridge that maintains backward compatibility during the transition period.

For information about general API changes and compatibility, see the main Migration and Compatibility section [6](#6). For specific information about testing deprecated functionality, see [5.1](#5.1).

## Deprecation Overview

The core pickle processing module was renamed from `fickling.pickle` to `fickling.fickle` in version 0.0.8. The original module name created confusion with Python's built-in `pickle` module and conflicted with common naming patterns where users might write `import pickle` expecting the standard library module.

## Current Module Structure

The deprecation is implemented through a compatibility bridge that maintains backward compatibility while warning users about the change:

```mermaid
graph TB
    subgraph "Deprecated Module"
        PICKLE_MOD["fickling.pickle<br/>⚠️ DEPRECATED"]
    end
    
    subgraph "Current Module"
        FICKLE_MOD["fickling.fickle<br/>✅ CURRENT"]
    end
    
    subgraph "Core Classes"
        PICKLED["Pickled"]
        OPCODE["Opcode"]
        INTERPRETER["Interpreter"]
        STACK["Stack"]
        AST_PROPS["ASTProperties"]
    end
    
    subgraph "User Code"
        OLD_IMPORT["from fickling.pickle import *"]
        NEW_IMPORT["from fickling.fickle import *"]
    end
    
    PICKLE_MOD -->|"star import + DeprecationWarning"| FICKLE_MOD
    FICKLE_MOD --> PICKLED
    FICKLE_MOD --> OPCODE
    FICKLE_MOD --> INTERPRETER
    FICKLE_MOD --> STACK
    FICKLE_MOD --> AST_PROPS
    
    OLD_IMPORT -->|"triggers warning"| PICKLE_MOD
    NEW_IMPORT --> FICKLE_MOD
    
    style PICKLE_MOD fill:#ffeb3b,stroke:#ff9800,stroke-width:2px
    style FICKLE_MOD fill:#4caf50,stroke:#333,stroke-width:2px
```

Sources: [fickling/pickle.py:1-11](), [fickling/fickle.py:1-50]()

## Deprecation Implementation

The deprecated module implements a simple forwarding mechanism with warning:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PickleMod as "fickling.pickle"
    FickleMod as "fickling.fickle"
    
    User->>PickleMod: import fickling.pickle
    PickleMod->>PickleMod: warnings.warn(DeprecationWarning)
    PickleMod->>FickleMod: from fickling.fickle import *
    FickleMod-->>PickleMod: All classes and functions
    PickleMod-->>User: All classes and functions
```

The deprecation warning message is:
```
"As of version 0.0.8, `fickling.pickle` has been renamed `fickling.fickle`. 
The `fickling.pickle` module will be removed in a future release!"
```

Sources: [fickling/pickle.py:5-10]()

## Migration Steps

### Basic Import Migration

| Old Import | New Import |
|------------|------------|
| `from fickling.pickle import Pickled` | `from fickling.fickle import Pickled` |
| `from fickling.pickle import *` | `from fickling.fickle import *` |
| `import fickling.pickle as fp` | `import fickling.fickle as fp` |
| `from fickling import pickle` | `import fickling.fickle` |

### Code Migration Examples

**Before (deprecated):**
```python
from fickling.pickle import Pickled, Opcode
# or
import fickling.pickle as pickle_module
```

**After (recommended):**
```python
from fickling.fickle import Pickled, Opcode
# or  
import fickling.fickle as pickle_module
```

### Migration Impact Analysis

The following core classes and functions are affected by the module rename:

| Entity Type | Count | Examples |
|-------------|-------|----------|
| Core Classes | ~50 | `Pickled`, `Opcode`, `Interpreter`, `Stack` |
| Opcode Classes | ~40 | `Global`, `Reduce`, `Mark`, `Stop`, `BinInt` |
| Exception Classes | ~3 | `PickleDecodeError`, `EmptyPickleError` |
| Utility Functions | ~5 | `is_std_module`, `raw_unicode_escape` |

Sources: [fickling/fickle.py:358-1733]()

## Compatibility Timeline

```mermaid
timeline
    title Module Deprecation Timeline
    
    section Version 0.0.7
        Original : fickling.pickle module
               : Core functionality
    
    section Version 0.0.8
        Rename : fickling.fickle becomes primary
             : fickling.pickle deprecated
             : Backward compatibility maintained
    
    section Future Release
        Removal : fickling.pickle will be removed
              : Breaking change for old imports
```

### Current Status

- **Deprecated module**: `fickling.pickle` - works but shows warnings
- **Current module**: `fickling.fickle` - recommended for all new code
- **Compatibility**: Full backward compatibility maintained through star import
- **Warning level**: `DeprecationWarning` with `stacklevel=2`

Sources: [fickling/pickle.py:5-10]()

## Impact on Different Usage Patterns

### Direct Class Usage
```python
# Old - triggers deprecation warning
from fickling.pickle import Pickled
p = Pickled.load(data)

# New - no warning  
from fickling.fickle import Pickled
p = Pickled.load(data)
```

### Star Imports
```python
# Old - triggers deprecation warning
from fickling.pickle import *

# New - no warning
from fickling.fickle import *
```

### Module-Level Imports
```python
# Old - triggers deprecation warning  
import fickling.pickle as fp
p = fp.Pickled.load(data)

# New - no warning
import fickling.fickle as fp  
p = fp.Pickled.load(data)
```

### Testing and Development

The deprecation warning can be suppressed for testing purposes using Python's warning filters, but migration is strongly recommended:

```python
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning, module="fickling.pickle")
```

Sources: [fickling/pickle.py:1-11](), [fickling/fickle.py:1-50]()

## Recommended Migration Strategy

1. **Immediate**: Update all import statements from `fickling.pickle` to `fickling.fickle`
2. **Testing**: Run existing test suites to ensure functionality is preserved
3. **Documentation**: Update any documentation or examples that reference the old module name
4. **CI/CD**: Update any build scripts or deployment configurations that import the old module
5. **Dependencies**: Coordinate with downstream packages that may depend on the old module name

The star import mechanism ensures that all public APIs remain available through the compatibility bridge, making this a straightforward search-and-replace operation in most codebases.

Sources: [fickling/pickle.py:3](), [fickling/fickle.py:358-1733]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pickle_scanning_benchmark/download.py](pickle_scanning_benchmark/download.py)
- [pickle_scanning_benchmark/requirements.txt](pickle_scanning_benchmark/requirements.txt)

</details>



This document covers advanced usage patterns, research applications, and benchmarking methodologies for fickling. It focuses on sophisticated analysis workflows, comparative performance evaluation, and integration with machine learning research pipelines.

For basic usage patterns, see [Quick Start Guide](#1.1). For performance-specific benchmarking details, see [Benchmarking and Performance](#7.1). For development and testing workflows, see [Development and Testing](#5).

## Research Dataset Creation

Fickling includes tooling for creating large-scale pickle datasets from machine learning model repositories, particularly useful for security research and comparative analysis.

### HuggingFace Dataset Acquisition

The benchmark infrastructure provides automated dataset creation from HuggingFace Hub repositories through the `hf_download_pickle_files` function.

```mermaid
graph TB
    subgraph "Dataset Creation Pipeline"
        INPUT["infile.json<br/>File List"]
        DOWNLOAD["hf_download_pickle_files()"]
        FILTER["Size & Type Filtering"]
        EXTRACT["Pickle Extraction"]
        INDEX["index.json<br/>Dataset Index"]
    end
    
    subgraph "File Processing"
        PICKLE_DIRECT["Direct Pickle Files<br/>.pkl, .pickle, .pk"]
        TORCH_FILES["PyTorch Files<br/>.pt, .pth, .bin"]
        ARCHIVE_EXTRACT["ZipFile Extraction<br/>from PyTorch Archives"]
    end
    
    subgraph "Filtering Criteria"
        SIZE_CHECK["maxsize/minsize<br/>Byte Limits"]
        ACCESS_CHECK["HuggingFace<br/>Access Validation"]
        TYPE_CHECK["File Extension<br/>Validation"]
    end
    
    INPUT --> DOWNLOAD
    DOWNLOAD --> FILTER
    FILTER --> SIZE_CHECK
    FILTER --> ACCESS_CHECK  
    FILTER --> TYPE_CHECK
    FILTER --> PICKLE_DIRECT
    FILTER --> TORCH_FILES
    TORCH_FILES --> ARCHIVE_EXTRACT
    PICKLE_DIRECT --> EXTRACT
    ARCHIVE_EXTRACT --> EXTRACT
    EXTRACT --> INDEX
```

**Dataset Management Modes:**

| Mode | Behavior | Use Case |
|------|----------|----------|
| `default` | Abort if dataset exists | Initial dataset creation |
| `overwrite` | Replace existing dataset | Clean rebuild |
| `add` | Append to existing dataset | Incremental growth |

Sources: [pickle_scanning_benchmark/download.py:14-93]()

### File Filtering and Validation

The dataset creation system implements multi-stage filtering to ensure quality and relevance:

```mermaid
graph LR
    subgraph "Pre-Download Validation"
        URL_GEN["HuggingFace URL<br/>Generation"]
        HEAD_REQ["HTTP HEAD Request<br/>Size Check"]
        SIZE_FILTER["Size Boundaries<br/>minsize/maxsize"]
    end
    
    subgraph "Content Validation" 
        DOWNLOAD_REQ["HTTP GET Request<br/>File Download"]
        ACCESS_CHECK["_check_content()<br/>Access Error Detection"]
        TYPE_DETECT["Extension Detection<br/>.pkl/.pt/.pth/.bin"]
    end
    
    subgraph "Post-Processing"
        METADATA_GEN["File Metadata<br/>Generation"]
        INDEX_UPDATE["Dataset Index<br/>Update"]
        URL_DEDUP["URL Deduplication<br/>old_urls Set"]
    end
    
    URL_GEN --> HEAD_REQ
    HEAD_REQ --> SIZE_FILTER
    SIZE_FILTER --> DOWNLOAD_REQ
    DOWNLOAD_REQ --> ACCESS_CHECK
    ACCESS_CHECK --> TYPE_DETECT
    TYPE_DETECT --> METADATA_GEN
    METADATA_GEN --> INDEX_UPDATE
    INDEX_UPDATE --> URL_DEDUP
```

Sources: [pickle_scanning_benchmark/download.py:54-86](), [pickle_scanning_benchmark/download.py:95-103]()

## Comparative Security Analysis

Advanced research workflows involve comparing fickling's analysis capabilities against other pickle security tools in the ecosystem.

### Multi-Tool Benchmarking Environment

The benchmark requirements establish a comprehensive testing environment:

```mermaid
graph TB
    subgraph "Security Analysis Tools"
        FICKLING["fickling<br/>@master branch"]
        MODELSCAN["modelscan==0.8.1<br/>HuggingFace Scanner"]
        PICKLESCAN["picklescan==0.0.27<br/>Pickle-specific Scanner"]
        MODEL_UNPICKLER["model_unpickler==0.1<br/>Safe Unpickling"]
    end
    
    subgraph "Supporting Infrastructure"
        HF_HUB["huggingface_hub==0.23.5<br/>Repository Access"]
        TORCH["torch==2.2.2<br/>PyTorch Integration"]
        REQUESTS["Requests==2.32.4<br/>HTTP Client"]
    end
    
    subgraph "Analysis Targets"
        PICKLE_FILES["Raw Pickle Files<br/>.pkl, .pickle"]
        PYTORCH_MODELS["PyTorch Models<br/>.pt, .pth, .bin"]
        NUMPY_FILES["NumPy Files<br/>.npy, .npz"]
    end
    
    FICKLING --> PICKLE_FILES
    FICKLING --> PYTORCH_MODELS
    FICKLING --> NUMPY_FILES
    
    MODELSCAN --> PYTORCH_MODELS
    PICKLESCAN --> PICKLE_FILES
    MODEL_UNPICKLER --> PICKLE_FILES
    
    HF_HUB --> PYTORCH_MODELS
    TORCH --> PYTORCH_MODELS
    REQUESTS --> HF_HUB
```

Sources: [pickle_scanning_benchmark/requirements.txt:1-8]()

### PyTorch Archive Processing

For research involving PyTorch models, the system supports both archive-level analysis and embedded pickle extraction:

```mermaid
graph TD
    subgraph "PyTorch File Processing"
        TORCH_URL["PyTorch File URL<br/>.pt/.pth/.bin"]
        DOWNLOAD["_download_torch_file()"]
        EXTRACT_OPTION{"extract_pickles<br/>Parameter"}
    end
    
    subgraph "Archive Mode"
        ARCHIVE_SAVE["Save Complete Archive<br/>type: pytorch"]
        ARCHIVE_META["Archive Metadata<br/>Generation"]
    end
    
    subgraph "Extraction Mode"
        ZIP_OPEN["zipfile.ZipFile<br/>Archive Opening"]
        PICKLE_SCAN["Pickle File Detection<br/>.pkl/.pickle/.pk"]
        PICKLE_EXTRACT["Individual Pickle<br/>Extraction"]
        PICKLE_META["Per-Pickle Metadata<br/>type: pickle"]
    end
    
    TORCH_URL --> DOWNLOAD
    DOWNLOAD --> EXTRACT_OPTION
    EXTRACT_OPTION -->|"extract_pickles=False"| ARCHIVE_SAVE
    EXTRACT_OPTION -->|"extract_pickles=True"| ZIP_OPEN
    ARCHIVE_SAVE --> ARCHIVE_META
    ZIP_OPEN --> PICKLE_SCAN
    PICKLE_SCAN --> PICKLE_EXTRACT
    PICKLE_EXTRACT --> PICKLE_META
```

Sources: [pickle_scanning_benchmark/download.py:121-158]()

## Advanced Analysis Patterns

### Multi-Format Security Assessment

Advanced security research requires comprehensive analysis across multiple serialization formats and container types:

**File Type Processing Matrix:**

| Extension | Handler | Analysis Scope | Metadata Type |
|-----------|---------|----------------|---------------|
| `.pkl`, `.pickle`, `.pk` | `_download_pickle_file()` | Direct pickle analysis | `type: pickle` |
| `.pt`, `.pth`, `.bin` | `_download_torch_file()` | PyTorch container | `type: pytorch` |
| `pickle` (no extension) | Direct processing | Filename-based detection | `type: pickle` |
| Embedded pickles | Archive extraction | Nested pickle analysis | `type: pickle` |

### Research Metadata Generation

The dataset creation system generates comprehensive metadata for research reproducibility:

```python
# Example metadata structure per file:
{
    "project": "huggingface/model-name",
    "filename": "pytorch_model.bin", 
    "size": "file_size_bytes",
    "url": "https://huggingface.co/...",
    "file": "/path/to/local/file",
    "type": "pickle|pytorch"
}
```

Sources: [pickle_scanning_benchmark/download.py:113-118](), [pickle_scanning_benchmark/download.py:147-156]()

## Integration with ML Research Pipelines

### HuggingFace Hub Integration

The advanced toolkit provides seamless integration with machine learning model repositories:

```mermaid
graph LR
    subgraph "HuggingFace Integration"
        PROJECT_ID["project<br/>Repository ID"]
        FILENAME["filename<br/>Model File Path"]
        URL_BUILD["URL Construction<br/>resolve/main/"]
        AUTH_CHECK["Access Validation<br/>_check_content()"]
    end
    
    subgraph "Local Processing"
        FILE_DOWNLOAD["File Download<br/>?download=true"]
        LOCAL_PATH["Local File Path<br/>Generation"]
        METADATA_INDEX["Metadata Indexing<br/>index.json"]
    end
    
    PROJECT_ID --> URL_BUILD
    FILENAME --> URL_BUILD  
    URL_BUILD --> AUTH_CHECK
    AUTH_CHECK --> FILE_DOWNLOAD
    FILE_DOWNLOAD --> LOCAL_PATH
    LOCAL_PATH --> METADATA_INDEX
```

### Batch Processing Capabilities

The system supports large-scale batch processing with configurable limits and error handling:

**Processing Configuration:**

| Parameter | Purpose | Default | Range |
|-----------|---------|---------|-------|
| `n` | Maximum files to download | Required | 1+ |
| `maxsize` | Maximum file size (bytes) | 500MB | Any |
| `minsize` | Minimum file size (bytes) | 0 | Any |
| `mode` | Dataset management mode | `default` | See table above |

Sources: [pickle_scanning_benchmark/download.py:162-191]()

## Error Handling and Resilience

Advanced research workflows require robust error handling for large-scale operations:

### Exception Management

```mermaid
graph TB
    subgraph "Error Detection Points"
        SIZE_ERROR["File Size Retrieval<br/>content-length Missing"]
        ACCESS_ERROR["HuggingFace Access<br/>Access to model..."]
        DOWNLOAD_ERROR["Network/IO Errors<br/>General Exceptions"]
    end
    
    subgraph "Error Responses"
        SKIP_FILE["Skip Current File<br/>Continue Processing"]
        LOG_ERROR["Error Logging<br/>logger.error()"]
        COUNTER_UPDATE["Update Counters<br/>Maintain Progress"]
    end
    
    subgraph "Graceful Degradation"
        PARTIAL_DATASET["Partial Dataset<br/>Creation"]
        INDEX_PRESERVATION["Index Consistency<br/>Maintenance"]
        PROGRESS_TRACKING["Download Progress<br/>Monitoring"]
    end
    
    SIZE_ERROR --> SKIP_FILE
    ACCESS_ERROR --> SKIP_FILE
    DOWNLOAD_ERROR --> LOG_ERROR
    SKIP_FILE --> COUNTER_UPDATE
    LOG_ERROR --> COUNTER_UPDATE
    COUNTER_UPDATE --> PARTIAL_DATASET
    PARTIAL_DATASET --> INDEX_PRESERVATION
    INDEX_PRESERVATION --> PROGRESS_TRACKING
```

Sources: [pickle_scanning_benchmark/download.py:83-86](), [pickle_scanning_benchmark/download.py:95-103]()

---

# Page: Benchmarking and Performance

# Benchmarking and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pickle_scanning_benchmark/download.py](pickle_scanning_benchmark/download.py)
- [pickle_scanning_benchmark/requirements.txt](pickle_scanning_benchmark/requirements.txt)

</details>



This document covers fickling's performance benchmarking infrastructure and performance characteristics. It describes the comparative analysis framework used to measure fickling's performance against other pickle security scanning tools, performance testing methodologies, and optimization considerations for different use cases.

For information about the testing framework itself, see [Testing Framework](#5.1). For build system and CI/CD performance considerations, see [Build System and CI/CD](#5.2).

## Benchmark Infrastructure

Fickling includes a dedicated benchmarking system located in the `pickle_scanning_benchmark/` directory that facilitates performance comparisons between fickling and other pickle security analysis tools in the ecosystem.

### Comparative Analysis Framework

The benchmark infrastructure compares fickling's performance against several other pickle security tools:

| Tool | Version | Purpose |
|------|---------|---------|
| `fickling` | master branch | Primary tool under test |
| `modelscan` | 0.8.1 | ML model security scanner |
| `picklescan` | 0.0.27 | Pickle file security scanner |
| `model_unpickler` | 0.1 | Model unpickling tool |

```mermaid
graph TB
    subgraph "Benchmark Infrastructure"
        HF_DATASET["HuggingFace Dataset<br/>Real-world pickle files"]
        DOWNLOAD_SCRIPT["download.py<br/>Dataset Collection"]
        REQUIREMENTS["requirements.txt<br/>Tool Dependencies"]
    end
    
    subgraph "Testing Tools"
        FICKLING["fickling<br/>(master branch)"]
        MODELSCAN["modelscan 0.8.1<br/>ML Model Scanner"]
        PICKLESCAN["picklescan 0.0.27<br/>Pickle Scanner"]
        MODEL_UNPICKLER["model_unpickler 0.1<br/>Unpickling Tool"]
    end
    
    subgraph "Test Dataset"
        PICKLE_FILES["Pickle Files<br/>(.pkl, .pickle, .pk)"]
        PYTORCH_FILES["PyTorch Files<br/>(.pt, .pth, .bin)"]
        EXTRACTED_PICKLES["Extracted Pickles<br/>From PyTorch archives"]
    end
    
    HF_DATASET --> DOWNLOAD_SCRIPT
    DOWNLOAD_SCRIPT --> PICKLE_FILES
    DOWNLOAD_SCRIPT --> PYTORCH_FILES
    PYTORCH_FILES --> EXTRACTED_PICKLES
    
    REQUIREMENTS --> FICKLING
    REQUIREMENTS --> MODELSCAN  
    REQUIREMENTS --> PICKLESCAN
    REQUIREMENTS --> MODEL_UNPICKLER
    
    PICKLE_FILES --> FICKLING
    PICKLE_FILES --> MODELSCAN
    PICKLE_FILES --> PICKLESCAN
    EXTRACTED_PICKLES --> MODEL_UNPICKLER
```

Sources: [pickle_scanning_benchmark/requirements.txt:1-8](), [pickle_scanning_benchmark/download.py:1-191]()

### Dataset Collection System

The benchmark framework uses the `hf_download_pickle_files` function to collect real-world pickle files from HuggingFace model repositories, providing a diverse test corpus for performance evaluation.

```mermaid
graph LR
    subgraph "Dataset Parameters"
        SIZE_LIMITS["File Size Filters<br/>minsize, maxsize"]
        COUNT_LIMIT["Download Limit<br/>n parameter"]
        MODE_CONFIG["Download Mode<br/>default, overwrite, add"]
    end
    
    subgraph "File Processing Pipeline"
        HF_API["HuggingFace API<br/>File Discovery"]
        SIZE_CHECK["Content-Length Check<br/>Filtering by Size"]
        DOWNLOAD["File Download<br/>HTTP GET Request"]
        EXTRACTION["Archive Extraction<br/>PyTorch files"]
    end
    
    subgraph "Output Dataset"
        INDEX_JSON["index.json<br/>Dataset Metadata"]
        PICKLE_DATASET["pickle_dataset/<br/>Downloaded Files"]
        FILE_METADATA["File Metadata<br/>url, size, type"]
    end
    
    SIZE_LIMITS --> SIZE_CHECK
    COUNT_LIMIT --> HF_API
    MODE_CONFIG --> PICKLE_DATASET
    
    HF_API --> SIZE_CHECK
    SIZE_CHECK --> DOWNLOAD
    DOWNLOAD --> EXTRACTION
    EXTRACTION --> PICKLE_DATASET
    
    DOWNLOAD --> FILE_METADATA
    FILE_METADATA --> INDEX_JSON
```

Sources: [pickle_scanning_benchmark/download.py:14-93]()

## Performance Testing Framework

### File Type Support and Processing

The benchmark system handles multiple file formats with different processing strategies:

| File Extension | Processing Method | Extract Pickles Option |
|---------------|-------------------|----------------------|
| `.pkl`, `.pickle`, `.pk` | Direct download via `_download_pickle_file` | N/A |
| `.pt`, `.pth`, `.bin` | Archive processing via `_download_torch_file` | Optional extraction |
| `pickle` (no extension) | Direct download as pickle file | N/A |

The `extract_pickles` parameter in [pickle_scanning_benchmark/download.py:21]() controls whether PyTorch archives are processed to extract embedded pickle files or kept as complete archives for testing.

### Size-Based Filtering

Performance testing includes configurable file size limits to focus on relevant test cases:

- `maxsize`: Default 500MB, filters out extremely large files that may skew performance metrics
- `minsize`: Default 0 bytes, allows filtering of trivially small files

Sources: [pickle_scanning_benchmark/download.py:19-20](), [pickle_scanning_benchmark/download.py:67-70]()

## Dataset Management

### Incremental Dataset Building

The benchmark system supports three dataset management modes:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `default` | Abort if dataset exists | Prevent accidental overwrites |
| `overwrite` | Delete existing dataset | Fresh benchmark runs |
| `add` | Append to existing dataset | Incremental dataset growth |

The `add` mode uses URL deduplication to avoid downloading files multiple times, tracked via the `old_urls` set in [pickle_scanning_benchmark/download.py:46]().

```mermaid
graph TD
    subgraph "Dataset Management Flow"
        CHECK_EXISTS["outdir.exists()"]
        MODE_CHECK["mode parameter"]
        LOAD_INDEX["Load existing index.json"]
        CREATE_DATASET["Create new dataset"]
    end
    
    subgraph "Mode Handling"
        DEFAULT_MODE["default: Abort"]
        OVERWRITE_MODE["overwrite: shutil.rmtree()"]
        ADD_MODE["add: Load old_urls"]
    end
    
    subgraph "File Processing"
        URL_DEDUP["URL Deduplication"]
        DOWNLOAD_NEW["Download New Files"]
        UPDATE_INDEX["Update index.json"]
    end
    
    CHECK_EXISTS --> MODE_CHECK
    MODE_CHECK --> DEFAULT_MODE
    MODE_CHECK --> OVERWRITE_MODE  
    MODE_CHECK --> ADD_MODE
    
    ADD_MODE --> LOAD_INDEX
    LOAD_INDEX --> URL_DEDUP
    OVERWRITE_MODE --> CREATE_DATASET
    
    URL_DEDUP --> DOWNLOAD_NEW
    CREATE_DATASET --> DOWNLOAD_NEW
    DOWNLOAD_NEW --> UPDATE_INDEX
```

Sources: [pickle_scanning_benchmark/download.py:29-42](), [pickle_scanning_benchmark/download.py:46]()

## Performance Characteristics

### Core Engine Performance

Based on the system architecture, fickling's performance characteristics are determined by several key components:

| Component | Performance Impact | Optimization Focus |
|-----------|-------------------|-------------------|
| `fickling.fickle` | Pickle parsing and opcode interpretation | AST generation efficiency |
| `fickling.analysis` | Static security analysis | Pattern matching algorithms |
| `fickling.ml` | ML-specific allowlist validation | Library lookup performance |
| `fickling.hook` | Runtime interception overhead | Minimal hook latency |

### Processing Pipeline Performance

```mermaid
graph LR
    subgraph "Input Processing"
        FILE_READ["File Reading<br/>I/O Performance"]
        FORMAT_DETECT["Format Detection<br/>fickling.polyglot"]
    end
    
    subgraph "Core Analysis"
        OPCODE_PARSE["Opcode Parsing<br/>fickling.fickle"]
        STATIC_ANALYSIS["Static Analysis<br/>fickling.analysis"]
        ML_VALIDATION["ML Allowlist Check<br/>fickling.ml"]
    end
    
    subgraph "Output Generation" 
        AST_GEN["AST Generation<br/>Code Decompilation"]
        REPORT_GEN["Security Report<br/>Result Formatting"]
    end
    
    FILE_READ --> FORMAT_DETECT
    FORMAT_DETECT --> OPCODE_PARSE
    OPCODE_PARSE --> STATIC_ANALYSIS
    STATIC_ANALYSIS --> ML_VALIDATION
    OPCODE_PARSE --> AST_GEN
    STATIC_ANALYSIS --> REPORT_GEN
```

Sources: System architecture referenced from provided diagrams

## Running Benchmarks

### Command Line Usage

The benchmark dataset can be created using the download script with configurable parameters:

```bash
python download.py <input_file> <output_dir> <num_files> [options]
```

Key parameters:
- `--mode`: Dataset management strategy (`add`, `overwrite`, `default`)
- `--maxsize`: Maximum file size filter (default: 10MB)
- `--minsize`: Minimum file size filter (default: 1KB)
- `--extract-pickles`: Extract pickle files from PyTorch archives

### Dataset Configuration

The benchmark system processes JSON input files containing HuggingFace model metadata with the following structure:

```json
{
  "project": "model/repository",
  "filename": "model.pkl"
}
```

Each downloaded file generates metadata including `url`, `size`, `file` path, and `type` classification.

Sources: [pickle_scanning_benchmark/download.py:161-190](), [pickle_scanning_benchmark/download.py:114-118]()

## Performance Optimization

### Memory Management

The benchmark framework includes several memory-conscious design patterns:

1. **Streaming Downloads**: Files are downloaded and written directly to disk without loading entire files into memory
2. **Temporary File Handling**: PyTorch archives use temporary files when `extract_pickles=True` to minimize disk usage
3. **Size Pre-filtering**: HTTP HEAD requests check file sizes before download to avoid processing oversized files

### Error Handling and Resilience  

The system includes robust error handling to ensure benchmark continuity:

- **Access Control Handling**: Detects and skips HuggingFace access-restricted models
- **Network Error Recovery**: Individual file failures don't terminate the entire benchmark run
- **Size Validation**: Content-Length header validation prevents incomplete downloads

Sources: [pickle_scanning_benchmark/download.py:95-103](), [pickle_scanning_benchmark/download.py:83-86]()

---

# Page: Error Handling and Troubleshooting

# Error Handling and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/inject_mobilenet.py](example/inject_mobilenet.py)
- [example/inject_pytorch.py](example/inject_pytorch.py)
- [example/numpy_poc.py](example/numpy_poc.py)
- [example/trace_binary.py](example/trace_binary.py)
- [fickling/exception.py](fickling/exception.py)

</details>



This document covers fickling's exception handling system, common error scenarios, debugging techniques, and troubleshooting guidance. It focuses on understanding and resolving issues that arise during pickle security analysis, file loading, and code injection operations.

For information about specific security analysis results and severity levels, see [Security Analysis System](#2.2). For runtime protection mechanisms, see [Runtime Protection Hooks](#2.4).

## Exception Hierarchy

fickling defines custom exception classes to handle specific error conditions related to pickle security and file operations. The exception system is designed to provide clear, actionable error information while maintaining security boundaries.

### Custom Exception Types

```mermaid
graph TD
    Exception["Exception<br/>(Python Built-in)"]
    UnsafeFileError["UnsafeFileError<br/>Security violation detected"]
    WrongMethodError["WrongMethodError<br/>Incorrect method usage"]
    
    Exception --> UnsafeFileError
    Exception --> WrongMethodError
    
    subgraph "Exception Details"
        UFE_Props["filepath: str<br/>info: dict<br/>Security analysis results"]
        WME_Props["msg: str<br/>Error description"]
    end
    
    UnsafeFileError --> UFE_Props
    WrongMethodError --> WME_Props
```

**Sources:** [fickling/exception.py:1-18]()

The `UnsafeFileError` is raised when security analysis detects potentially dangerous content in pickle files. It includes the file path and detailed security analysis information. The `WrongMethodError` indicates improper API usage or method calls.

### Exception Usage Patterns

```mermaid
graph LR
    subgraph "Security Analysis Flow"
        LoadFile["fickling.load()"]
        AnalyzeFile["analysis.check_safety()"]
        CheckResults["Safety Results"]
        RaiseException["UnsafeFileError"]
    end
    
    subgraph "Method Validation Flow"
        APICall["API Method Call"]
        ValidateUsage["Validate Parameters"]
        CheckMethod["Method Compatibility"]
        RaiseWrongMethod["WrongMethodError"]
    end
    
    LoadFile --> AnalyzeFile
    AnalyzeFile --> CheckResults
    CheckResults --> RaiseException
    
    APICall --> ValidateUsage
    ValidateUsage --> CheckMethod
    CheckMethod --> RaiseWrongMethod
    
    CheckResults -->|"LIKELY_SAFE"| Success["Continue Processing"]
    CheckResults -->|"SUSPICIOUS/LIKELY_UNSAFE"| RaiseException
```

**Sources:** [fickling/exception.py:1-9](), [example/numpy_poc.py:32-36]()

## Common Error Scenarios

### Security-Related Errors

| Error Type | Trigger Conditions | Example Context |
|------------|-------------------|-----------------|
| `UnsafeFileError` | Detection of malicious code patterns | Loading pickle with `os.system` calls |
| `UnsafeFileError` | ML model with unsafe imports | PyTorch model with arbitrary code execution |
| `UnsafeFileError` | Suspicious opcode sequences | Pickle attempting to bypass security |

### File Processing Errors

Common file-related issues include:

- **Invalid pickle format**: Corrupted or non-pickle files passed to fickling
- **Version compatibility**: Pickle protocol version mismatches
- **Missing dependencies**: PyTorch models without torch installation
- **File access issues**: Permission errors or missing files

### API Usage Errors

The `WrongMethodError` typically occurs in these scenarios:

- Calling methods in incorrect sequence
- Passing invalid parameters to injection methods
- Using deprecated API patterns
- Mismatched method signatures

**Sources:** [fickling/exception.py:11-18](), [example/inject_mobilenet.py:16-21]()

## Debugging and Tracing

### Execution Tracing

fickling provides comprehensive tracing capabilities for understanding pickle execution flow and debugging security issues:

```mermaid
graph TB
    subgraph "Tracing Workflow"
        BinaryInput["Binary Pickle Data"]
        LoadPickled["Pickled.load()"]
        CreateInterpreter["Interpreter(fickled)"]
        CreateTrace["Trace(interpreter)"]
        RunTrace["trace.run()"]
        GenerateAST["AST Output"]
    end
    
    subgraph "Trace Information"
        OpcodeTrace["Opcode Execution<br/>PROTO, FRAME, MARK"]
        StackTrace["Stack Operations<br/>Push/Pop Operations"]
        VariableTrace["Variable Assignments<br/>_var0, _var1, etc."]
        FunctionTrace["Function Calls<br/>__import__, getattr"]
    end
    
    BinaryInput --> LoadPickled
    LoadPickled --> CreateInterpreter
    CreateInterpreter --> CreateTrace
    CreateTrace --> RunTrace
    RunTrace --> GenerateAST
    
    RunTrace --> OpcodeTrace
    RunTrace --> StackTrace
    RunTrace --> VariableTrace
    RunTrace --> FunctionTrace
```

**Sources:** [example/trace_binary.py:12-18]()

### Debugging Workflow

The typical debugging process involves multiple layers of analysis:

```mermaid
graph LR
    subgraph "Problem Identification"
        ErrorOccurs["Exception Raised"]
        ExamineException["Examine Exception Details"]
        CheckFilepath["Verify File Path"]
        ReviewInfo["Review Security Info"]
    end
    
    subgraph "Analysis Phase"
        TraceExecution["Enable Tracing"]
        DecompileCode["Generate AST"]
        IdentifyPatterns["Identify Malicious Patterns"]
        CheckOpcodes["Analyze Opcodes"]
    end
    
    subgraph "Resolution Phase"
        ModifySafety["Adjust Safety Checks"]
        UseContextMgr["Apply Context Managers"]
        UpdateAllowlist["Update ML Allowlist"]
        DocumentFindings["Document Security Findings"]
    end
    
    ErrorOccurs --> ExamineException
    ExamineException --> CheckFilepath
    CheckFilepath --> ReviewInfo
    ReviewInfo --> TraceExecution
    
    TraceExecution --> DecompileCode
    DecompileCode --> IdentifyPatterns
    IdentifyPatterns --> CheckOpcodes
    
    CheckOpcodes --> ModifySafety
    ModifySafety --> UseContextMgr
    UseContextMgr --> UpdateAllowlist
    UpdateAllowlist --> DocumentFindings
```

**Sources:** [example/trace_binary.py:1-18](), [fickling/exception.py:7-8]()

## Troubleshooting Guide

### UnsafeFileError Resolution

When encountering `UnsafeFileError`, follow this systematic approach:

1. **Examine the security info**: The exception contains detailed analysis results
2. **Check file legitimacy**: Verify the pickle source and expected content
3. **Review detected patterns**: Understand what triggered the security warning
4. **Apply appropriate handling**: Use context managers or override settings if safe

### Tracing Malicious Behavior

For suspicious pickle files, tracing reveals the execution pattern:

```mermaid
graph TD
    subgraph "Malicious Pattern Detection"
        ImportOS["__import__('os')"]
        GetAttr["getattr(os, 'system')"]
        SystemCall["system('malicious_cmd')"]
    end
    
    subgraph "Trace Output Analysis"
        VarAssignments["_var0 = __import__('os')<br/>_var1 = getattr(_var0, 'system')<br/>_var2 = _var1('id')"]
        OpcodeSequence["STACK_GLOBAL → REDUCE → TUPLE1 → REDUCE"]
        SecurityImplications["Code Execution Detected"]
    end
    
    ImportOS --> GetAttr
    GetAttr --> SystemCall
    
    VarAssignments --> OpcodeSequence
    OpcodeSequence --> SecurityImplications
```

**Sources:** [example/trace_binary.py:83-86](), [example/numpy_poc.py:16-17]()

### ML Model Issues

PyTorch and ML model-specific troubleshooting:

| Issue | Symptoms | Resolution |
|-------|----------|------------|
| Model loading failures | Import errors, missing torch | Install required ML libraries |
| Injection failures | `WrongMethodError` on inject | Check injection method parameters |
| Format detection issues | Wrong file type identified | Use explicit format specification |

### Performance and Memory Issues

Large pickle files or complex models may cause:

- **Memory exhaustion**: Use streaming analysis for large files
- **Slow analysis**: Enable parallel processing where available
- **Timeout errors**: Increase analysis timeouts for complex files

**Sources:** [example/inject_pytorch.py:10-20](), [example/inject_mobilenet.py:28-34]()

## Best Practices for Error Handling

### Defensive Programming Patterns

```python
# Example pattern for safe pickle handling
try:
    result = fickling.load(filepath)
    safety_info = fickling.analysis.check_safety(result)
    if safety_info.severity == "LIKELY_UNSAFE":
        # Handle unsafe content appropriately
        raise UnsafeFileError(filepath, safety_info.to_dict())
except UnsafeFileError as e:
    # Log security violation and take appropriate action
    logger.warning(f"Security issue detected: {e}")
    # Implement fallback behavior
except Exception as e:
    # Handle unexpected errors
    logger.error(f"Unexpected error processing {filepath}: {e}")
```

### Context Manager Usage

Use context managers to ensure proper cleanup and security boundaries:

- Apply scoped security policies
- Ensure resources are properly released
- Maintain security state consistency
- Handle nested security contexts

### Logging and Monitoring

Implement comprehensive error logging:

- Log all `UnsafeFileError` instances with full context
- Monitor for patterns in security violations
- Track file processing performance metrics
- Maintain audit trails for security decisions

**Sources:** [fickling/exception.py:1-18](), [example/numpy_poc.py:34-35]()