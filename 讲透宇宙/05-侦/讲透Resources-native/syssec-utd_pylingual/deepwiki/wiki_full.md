# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pylingual/editable_bytecode/Instruction.py](pylingual/editable_bytecode/Instruction.py)
- [pyproject.toml](pyproject.toml)

</details>



PyLingual is a CPython bytecode decompiler that reconstructs Python source code from compiled bytecode files (.pyc) for Python versions 3.6 through 3.13. This system combines machine learning models for bytecode analysis with template-based control flow reconstruction to produce readable, equivalent Python source code.

This document covers the complete PyLingual system architecture, including the decompilation pipeline, control flow reconstruction engine, machine learning components, and supporting infrastructure. For installation and basic usage instructions, see [Getting Started](#1.1). For detailed information about specific subsystems, see [Decompilation Pipeline](#2), [Control Flow Reconstruction](#3), and [Core Infrastructure](#4).

## System Architecture

PyLingual follows a multi-stage pipeline architecture that transforms bytecode through several processing layers before reconstructing the final source code.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI[pylingual.main:main]
        WebService["Web Service Interface"]
    end
    
    subgraph "Decompilation Pipeline"
        PYCParser["PYCFile Parser"]
        GlobalMasker["global_masker"]
        MLSegmentation["ML Segmentation Models"]
        MLTranslation["ML Translation Models"]
    end
    
    subgraph "Control Flow Reconstruction"
        CFGCore["cfg.CFG"]
        TemplateEngine["Template Matching Engine"]
        ExceptionTemplates["pylingual.control_flow_reconstruction.exception_templates"]
        LoopTemplates["pylingual.control_flow_reconstruction.loop_templates"]
        ConditionalTemplates["pylingual.control_flow_reconstruction.conditional_templates"]
        WithTemplates["pylingual.control_flow_reconstruction.with_templates"]
        BlockTemplates["pylingual.control_flow_reconstruction.block_templates"]
    end
    
    subgraph "Core Infrastructure"
        EditableBytecode["editable_bytecode.EditableBytecode"]
        InstClass["editable_bytecode.Instruction.Inst"]
        SourceContext["source_context"]
        Utils["utils.py"]
    end
    
    subgraph "Validation"
        EquivalenceCheck["Equivalence Checking"]
        TestFramework["Test Suite"]
    end
    
    CLI --> PYCParser
    WebService --> PYCParser
    PYCParser --> GlobalMasker
    GlobalMasker --> MLSegmentation
    MLSegmentation --> MLTranslation
    MLTranslation --> CFGCore
    
    CFGCore --> TemplateEngine
    TemplateEngine --> ExceptionTemplates
    TemplateEngine --> LoopTemplates
    TemplateEngine --> ConditionalTemplates
    TemplateEngine --> WithTemplates
    TemplateEngine --> BlockTemplates
    
    ExceptionTemplates --> EditableBytecode
    LoopTemplates --> EditableBytecode
    ConditionalTemplates --> EditableBytecode
    WithTemplates --> EditableBytecode
    BlockTemplates --> EditableBytecode
    
    EditableBytecode --> InstClass
    CFGCore --> Utils
    TemplateEngine --> SourceContext
    SourceContext --> EquivalenceCheck
    EquivalenceCheck --> TestFramework
```

Sources: [README.md:1-61](), [pyproject.toml:37-38](), [pylingual/editable_bytecode/Instruction.py:13-15]()

## Decompilation Workflow

The decompilation process follows a structured pipeline that transforms bytecode through multiple stages:

```mermaid
flowchart TD
    A["Python Bytecode (.pyc)"] --> B["PYCFile.parse()"]
    B --> C["GlobalMasker.mask_bytecode()"]
    C --> D["ML Segmentation Model"]
    D --> E["ML Translation Model"]
    E --> F["CFG Construction"]
    
    subgraph "Control Flow Reconstruction"
        F --> G["Template Matching Loop"]
        G --> H{"Templates Available?"}
        H -->|Yes| I["Apply Highest Priority Template"]
        I --> J["Transform CFG Graph"]
        J --> K{"Single Node Remaining?"}
        K -->|No| G
        K -->|Yes| L["Generate Source Code"]
        H -->|No| M["CDG Fallback"]
        M --> L
    end
    
    L --> N["SourceContext.reconstruct()"]
    N --> O["Python Source Output"]
    O --> P["EquivalenceCheck.verify()"]
    P --> Q{"Bytecode Equivalent?"}
    Q -->|Yes| R["Success"]
    Q -->|No| S["Correction Attempt"]
    S --> D
    
    style A fill:#f9f9f9
    style O fill:#f9f9f9
    style R fill:#e8f5e8
    style S fill:#ffebee
```

Sources: Based on system diagrams provided, [README.md:35-52]()

## Core Components

### Control Flow Graph System
The `cfg.CFG` class serves as the central data structure for representing program control flow using NetworkX directed graphs. Each CFG node contains an `editable_bytecode.Instruction.Inst` object representing a bytecode instruction.

### Template System
The template matching engine uses a priority-based system where templates are applied in order of importance:

| Template Type | Priority | Module | Purpose |
|---------------|----------|--------|---------|
| Exception Templates | 65.30 | `exception_templates` | try-except-finally constructs |
| Loop Templates | 35.29 | `loop_templates` | for/while loops, break/continue |
| Block Templates | 26.19 | `block_templates` | sequential code blocks |
| With Templates | 19.97 | `with_templates` | context managers, generators |
| Conditional Templates | 17.10 | `conditional_templates` | if-elif-else statements |

### Bytecode Representation
The `EditableBytecode` class provides a mutable abstraction over Python bytecode, with `Inst` objects representing individual instructions. This allows for dynamic modification during the reconstruction process.

### Machine Learning Components
- **Bytecode Masking**: The `global_masker` preprocesses bytecode by masking variable names and constants for ML model consumption
- **Segmentation Models**: Identify statement boundaries in bytecode sequences  
- **Translation Models**: Convert bytecode segments to source code statements

Sources: [pylingual/editable_bytecode/Instruction.py:13-15](), template priorities from system diagrams provided

## Multi-Version Python Support

PyLingual supports Python versions 3.6 through 3.13 through version-specific components:

- **Template Variants**: Exception3_6/3_9/3_11, Loop3_6/3_9/3_10, With3_6/3_9/3_11 handle bytecode differences
- **ML Models**: Separate models for py36-pylingual-v1, py39-pylingual-v1, py311-pylingual-v1, py312-pylingual-v1
- **Version Detection**: Automatic Python version detection from bytecode headers
- **pyenv Integration**: Optional pyenv support for cross-version bytecode compilation

The system automatically selects appropriate templates and models based on the detected Python version of the input bytecode.

Sources: [README.md:13-18](), [pyproject.toml:7](), version support details from system diagrams provided

## Key Interfaces

### Command Line Interface
The primary entry point is `pylingual.main:main` providing options for:
- Output directory specification (`-o, --out-dir`)
- Model configuration (`-c, --config-file`) 
- Python version override (`-v, --version`)
- Segmentation alternatives (`-k, --top-k`)
- Trust lnotab option (`--trust-lnotab`)

### Programmatic Interface  
Core classes can be imported and used programmatically:
- `EditableBytecode` for bytecode manipulation
- `CFG` for control flow graph construction
- Template classes for pattern matching
- `SourceContext` for code generation

Sources: [README.md:35-52](), [pyproject.toml:37-38]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pylingual/control_flow_reconstruction/structure.py](pylingual/control_flow_reconstruction/structure.py)
- [pylingual/decompiler.py](pylingual/decompiler.py)
- [pylingual/editable_bytecode/Instruction.py](pylingual/editable_bytecode/Instruction.py)
- [pylingual/main.py](pylingual/main.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers installation, setup, and basic usage of PyLingual, a CPython bytecode decompiler supporting Python versions 3.6 through 3.13. For detailed information about the decompilation pipeline internals, see [Decompilation Pipeline](#2). For advanced control flow reconstruction topics, see [Control Flow Reconstruction](#3).

## Requirements

PyLingual requires Python 3.12 to run and uses Poetry for dependency management. For cross-version bytecode compilation and equivalence checking, pyenv is required with the target Python versions installed.

### Runtime Environment

```mermaid
graph TD
    HOST["Host System"] --> PYTHON["Python 3.12"]
    PYTHON --> POETRY["Poetry ≥2.0"]
    POETRY --> DEPS["PyLingual Dependencies"]
    
    HOST --> PYENV["pyenv (Optional)"]
    PYENV --> PY36["Python 3.6-3.8"]
    PYENV --> PY39["Python 3.9-3.10"] 
    PYENV --> PY311["Python 3.11"]
    PYENV --> PY312["Python 3.12+"]
    
    PY36 --> EQUIV["Equivalence Checking"]
    PY39 --> EQUIV
    PY311 --> EQUIV
    PY312 --> EQUIV
```

**Installation Dependencies**
- Python 3.12 (host runtime)
- Poetry ≥2.0 (dependency management)
- pyenv (cross-version compilation)
- Git (source installation)

**Optional Components**
- pyenv-win (Windows users)
- Multiple Python versions (3.6-3.13 via pyenv)

Sources: [README.md:9-18](), [pyproject.toml:13](), [pylingual/main.py:138-166]()

## Installation

PyLingual installs from source using Poetry. The installation process sets up the core decompiler and optionally configures pyenv for multi-version support.

### Basic Installation

```bash
git clone https://github.com/syssec-utd/pylingual
cd pylingual
python -m venv venv
source venv/bin/activate
pip install poetry>=2.0
poetry install
```

### Installation with pyenv Setup

PyLingual can automatically install and configure pyenv:

```bash
# Install PyLingual with automatic pyenv setup
pylingual --init-pyenv

# Manual pyenv installation (Linux/macOS)
curl -fsSL https://pyenv.run | bash

# Manual pyenv installation (Windows)
powershell -Command "Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/pyenv-win/pyenv-win/master/pyenv-win/install-pyenv-win.ps1' -OutFile './install-pyenv-win.ps1'; &'./install-pyenv-win.ps1'"
```

### Installation Workflow

```mermaid
flowchart TD
    START["Start Installation"] --> CLONE["git clone repository"]
    CLONE --> VENV["Create Python venv"]
    VENV --> POETRY["Install Poetry ≥2.0"]
    POETRY --> DEPS["poetry install"]
    DEPS --> PYENV_CHECK{"pyenv needed?"}
    
    PYENV_CHECK -->|Yes| PYENV_INSTALL["Install pyenv"]
    PYENV_CHECK -->|No| COMPLETE["Installation Complete"]
    
    PYENV_INSTALL --> VERSIONS["Install Python versions"]
    VERSIONS --> COMPLETE
    
    PYENV_INSTALL --> AUTO_INIT["pylingual --init-pyenv"]
    AUTO_INIT --> COMPLETE
```

Sources: [README.md:20-31](), [pylingual/main.py:138-166](), [pyproject.toml:1-42]()

## Command-Line Interface

The `pylingual` command provides the main interface for decompiling Python bytecode files. The CLI is implemented using Click and supports various configuration options.

### Basic Usage

```bash
# Decompile a single .pyc file
pylingual example.pyc

# Decompile with output directory
pylingual -o output/ example.pyc

# Decompile multiple files
pylingual file1.pyc file2.pyc file3.pyc

# Specify Python version explicitly
pylingual -v 3.11 example.pyc
```

### CLI Command Structure

```mermaid
graph TD
    CLI["pylingual command"] --> FILES["[FILES]... (input .pyc files)"]
    CLI --> OUT["-o, --out-dir PATH"]
    CLI --> CONFIG["-c, --config-file PATH"]
    CLI --> VERSION["-v, --version VERSION"]
    CLI --> TOPK["-k, --top-k INT"]
    CLI --> QUIET["-q, --quiet"]
    CLI --> LNOTAB["--trust-lnotab"]
    CLI --> PYENV["--init-pyenv"]
    CLI --> HELP["-h, --help"]
    
    OUT --> OUTPUT_DIR["Output directory for results"]
    CONFIG --> MODEL_CONFIG["Model configuration file"]
    VERSION --> PY_VERSION["Target Python version"]
    TOPK --> SEGMENTATION["Max segmentation alternatives"]
    QUIET --> SUPPRESS["Suppress console output"]
    LNOTAB --> LINE_INFO["Use line number table"]
    PYENV --> INSTALL["Install pyenv automatically"]
```

### Command Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-o, --out-dir` | PATH | None | Directory to export results to |
| `-c, --config-file` | PATH | None | Custom model configuration file |
| `-v, --version` | VERSION | Auto-detect | Python version of the .pyc file |
| `-k, --top-k` | INT | 10 | Maximum segmentations to consider |
| `-q, --quiet` | Flag | False | Suppress console output |
| `--trust-lnotab` | Flag | False | Use lnotab for segmentation |
| `--init-pyenv` | Flag | False | Install pyenv before decompiling |

Sources: [pylingual/main.py:58-66](), [README.md:35-52]()

## Basic Decompilation Workflow

The decompilation process transforms Python bytecode (.pyc files) back into readable source code through several stages coordinated by the main CLI.

### User Interaction Flow

```mermaid
sequenceDiagram
    participant USER as "User"
    participant CLI as "main()"
    participant DECOMPILER as "Decompiler"
    participant MODELS as "load_models()"
    participant OUTPUT as "File System"
    
    USER->>CLI: "pylingual file.pyc -o output/"
    CLI->>CLI: "print_header()"
    CLI->>MODELS: "Load segmentation & translation models"
    MODELS-->>CLI: "Models loaded"
    CLI->>DECOMPILER: "decompile(pyc, save_to, config)"
    DECOMPILER->>DECOMPILER: "Mask bytecode"
    DECOMPILER->>DECOMPILER: "Run segmentation"
    DECOMPILER->>DECOMPILER: "Run translation"
    DECOMPILER->>DECOMPILER: "Reconstruct control flow"
    DECOMPILER->>DECOMPILER: "Check equivalence"
    DECOMPILER-->>CLI: "DecompilerResult"
    CLI->>OUTPUT: "Write decompiled source"
    CLI->>USER: "Display results table"
```

### Core Entry Points

The decompilation process uses several key entry points:

**Main CLI Function**: [`pylingual.main:main`]() - Primary command-line interface
**Decompiler Function**: [`pylingual.decompiler:decompile`]() - Core decompilation logic  
**Progress Tracking**: [`TrackedList`]() classes for monitoring pipeline stages

```python
# Example programmatic usage
from pylingual.decompiler import decompile
from pathlib import Path

result = decompile(
    pyc=Path("example.pyc"),
    save_to=Path("output.py"), 
    version="3.11",
    top_k=10
)
print(f"Success rate: {result.calculate_success_rate():.2%}")
```

### Pipeline Stage Tracking

```mermaid
graph LR
    INIT["Initialization"] --> SEG["SEGMENTATION_STEP"]
    SEG --> TRANS["TRANSLATION_STEP"] 
    TRANS --> CFLOW["CFLOW_STEP"]
    CFLOW --> CORR["CORRECTION_STEP"]
    CORR --> COMPLETE["Complete"]
    
    SEG --> PROGRESS1["TrackedList progress"]
    TRANS --> PROGRESS2["TrackedDataset progress"]
    CFLOW --> PROGRESS3["TrackedList progress"] 
    CORR --> PROGRESS4["TrackedList progress"]
```

Sources: [pylingual/main.py:67-136](), [pylingual/decompiler.py:432-484](), [pylingual/utils/tracked_list.py:14]()

## Quick Start Examples

### Example 1: Single File Decompilation

```bash
# Basic decompilation
pylingual example.pyc

# Output will be saved as 'decompiled_example.py'
```

### Example 2: Batch Processing with Custom Output

```bash
# Process multiple files with custom output directory
pylingual -o decompiled_output/ *.pyc

# Files will be saved in decompiled_output/ directory
```

### Example 3: Version-Specific Decompilation

```bash
# Specify Python version for better model selection
pylingual -v 3.9 legacy_code.pyc

# Use line number information instead of ML segmentation
pylingual --trust-lnotab fast_decompile.pyc
```

### Example 4: High-Quality Decompilation

```bash
# Increase segmentation alternatives for better results
pylingual -k 20 -v 3.11 complex_code.pyc

# Quiet mode for batch processing
pylingual -q -o batch_output/ *.pyc
```

Sources: [README.md:54-56](), [pylingual/main.py:112-136]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_scripts/cflow.py](dev_scripts/cflow.py)
- [pylingual/control_flow_reconstruction/structure.py](pylingual/control_flow_reconstruction/structure.py)
- [pylingual/decompiler.py](pylingual/decompiler.py)
- [pylingual/main.py](pylingual/main.py)

</details>



The decompilation pipeline is the core orchestration system that transforms Python bytecode (.pyc files) into readable source code through a multi-stage machine learning and template-based process. This system coordinates bytecode masking, ML-based segmentation and translation, control flow reconstruction, and equivalence checking to produce high-fidelity decompiled Python source code.

For information about the control flow reconstruction subsystem specifically, see [Control Flow Reconstruction](#3). For ML model components, see [Machine Learning Components](#5). For testing and validation processes, see [Testing and Validation](#6).

## Pipeline Overview

The decompilation process consists of eight main stages executed sequentially by the `Decompiler` class. Each stage transforms the data representation, moving from raw bytecode to final Python source code.

### Pipeline Architecture

```mermaid
graph TD
    A["PYCFile"] --> B["mask_bytecode()"]
    B --> C["run_segmentation()"]
    C --> D["run_translation()"]
    D --> E["unmask_lines()"]
    E --> F["run_cflow_reconstruction()"]
    F --> G["reconstruct_source()"]
    G --> H["check_reconstruction()"]
    H --> I{"Equivalence Check"}
    I -->|"Pass"| J["DecompilerResult"]
    I -->|"Fail"| K["correct_failures()"]
    K --> L["check_reconstruction()"]
    L --> J
    
    subgraph "Data Transformations"
        M["Raw Bytecode"]
        N["Masked Instructions"]
        O["Segmented Boundaries"]
        P["Source Statements"]
        Q["Unmasked Lines"]
        R["Control Flow Templates"]
        S["Formatted Source"]
    end
    
    B --> N
    C --> O
    D --> P
    E --> Q
    F --> R
    G --> S
```

Sources: [pylingual/decompiler.py:89-484]()

### Key Components

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Main Pipeline | `Decompiler.__call__()` | Orchestrates entire decompilation process |
| Entry Point | `decompile()` | Public API for decompilation |
| Masking | `mask_bytecode()` | Prepares bytecode for ML models |
| Segmentation | `run_segmentation()` | Identifies statement boundaries |
| Translation | `run_translation()` | Converts bytecode to source statements |
| Control Flow | `run_cflow_reconstruction()` | Reconstructs Python control structures |
| Validation | `check_reconstruction()` | Verifies decompilation accuracy |
| Correction | `correct_failures()` | Fixes segmentation errors automatically |

Sources: [pylingual/decompiler.py:89-484]()

## Pipeline Stages

### Stage 1: Bytecode Masking

The `mask_bytecode()` method prepares bytecode instructions for machine learning model consumption by creating a `global_masker` that abstracts variable names, constants, and other context-specific elements.

```mermaid
graph LR
    A["PYCFile.iter_bytecodes()"] --> B["create_global_masker()"]
    B --> C["ordered_instructions"]
    C --> D["codeobj_instruction_lists"]
    D --> E["segmentation_requests"]
    
    F["Raw Instructions"] --> G["Masked Instructions"]
    F --> H["LOAD_FAST 'x'"] 
    G --> I["LOAD_FAST <VAR_0>"]
```

The masking process creates several key data structures:
- `ordered_instructions`: Lists of instructions grouped by code object
- `ordered_bytecodes`: EditableBytecode objects for each code object  
- `codeobj_instruction_lists`: Masked instruction representations
- `segmentation_requests`: Concatenated masked instructions for ML models

Sources: [pylingual/decompiler.py:203-214]()

### Stage 2: Segmentation

The `run_segmentation()` method identifies statement boundaries within bytecode sequences using either ML models or line number tables (`lnotab`).

#### ML-Based Segmentation

```mermaid
graph TD
    A["segmentation_requests"] --> B["sliding_window()"]
    B --> C["segmenter.tokenizer()"]
    C --> D["segmenter(TrackedDataset)"]
    D --> E["filter_subwords()"]
    E --> F["merge()"]
    F --> G["segmentation_results"]
    
    H["Window Processing"]
    I["MAX_WINDOW_LENGTH: 512"]
    J["STEP_SIZE: 128"]
```

The segmentation uses a sliding window approach to handle long instruction sequences, with results merged back into per-code-object boundary predictions. Each prediction contains entities like "B" (begin), "I" (inside), "E" (end).

#### LNOTAB-Based Segmentation

When `trust_lnotab=True`, the `update_segmentation_from_lnotab()` method uses existing line number information instead of ML models:

```mermaid
graph LR
    A["bc.get_lno_insts()"] --> B["Line Number Mapping"]
    B --> C["Boundary Generation"]
    C --> D["B + I*(n-2) + E"]
    D --> E["segmentation_results"]
```

Sources: [pylingual/decompiler.py:224-291]()

### Stage 3: Translation

The `run_translation()` method converts segmented bytecode into Python source statements using the translation model.

```mermaid
graph TD
    A["ordered_instructions"] --> B["make_translation_request()"]
    A --> C["segmentation_results"]
    C --> B
    B --> D["translation_requests"]
    D --> E["translator(flattened_requests)"]
    E --> F["unflatten()"]
    F --> G["translation_results"]
    G --> H["update_source_lines()"]
```

The translation process groups instructions based on segmentation boundaries, with "B" entities starting new translation requests and other entities extending the current request.

Sources: [pylingual/decompiler.py:292-305](), [pylingual/decompiler.py:334-349]()

### Stage 4: Control Flow Reconstruction

The `run_cflow_reconstruction()` method builds control flow templates for each code object using the template matching system.

```mermaid
graph LR
    A["ordered_bytecodes"] --> B["bc_to_cft()"]
    B --> C["Control Flow Templates"]
    C --> D["SourceContext()"]
    D --> E["Header Lines"]
    E --> F["source_context"]
```

This stage creates `SourceContext` with metadata headers including decompiler attribution, internal filename, bytecode version, and timestamp information.

Sources: [pylingual/decompiler.py:306-322](), [pylingual/control_flow_reconstruction/structure.py:20-32]()

### Stage 5: Source Reconstruction  

The `reconstruct_source()` method converts the control flow templates and source lines into formatted Python source code by calling `str(self.source_context)`.

Sources: [pylingual/decompiler.py:325-331]()

### Stage 6: Equivalence Checking

The `check_reconstruction()` method validates decompilation accuracy by compiling the generated source and comparing bytecode with the original.

```mermaid
graph TD
    A["Generated Source"] --> B["compile_version()"]
    B --> C["Temporary .pyc"]
    C --> D["compare_pyc()"]
    D --> E["TestResult List"]
    E --> F{"All Success?"}
    F -->|"No"| G["correct_failures()"]
    F -->|"Yes"| H["DecompilerResult"]
```

Sources: [pylingual/decompiler.py:355-365]()

## Error Correction System

The pipeline includes sophisticated error correction mechanisms that automatically fix segmentation issues when equivalence checking fails.

### Correction Strategy

```mermaid
graph TD
    A["equivalence_results"] --> B{"has_comp_error()"}
    B -->|"Yes"| C["find_comp_error_cause()"]
    B -->|"No"| D["Check Individual Failures"]
    C --> E["correct_segmentation()"]
    D --> E
    E --> F["get_top_k_predictions()"]
    F --> G["Try Alternative Segmentations"]
    G --> H{"Success?"}
    H -->|"Yes"| I["Update Results"]
    H -->|"No"| J["Try Next Prediction"]
    J --> G
```

The correction system uses a `m_deep_top_k` strategy with `naive_confidence_priority` to explore alternative segmentations up to `top_k` possibilities.

### Compile Error Handling

When compilation errors occur, the system can identify the problematic line using regex parsing and either correct the segmentation or purge the offending code object with a "pass" statement.

Sources: [pylingual/decompiler.py:141-202](), [pylingual/decompiler.py:367-418]()

## Data Structures

### DecompilerResult

The pipeline produces a `DecompilerResult` dataclass containing:

| Field | Type | Description |
|-------|------|-------------|
| `decompiled_source` | `str` | Final Python source code |
| `equivalence_results` | `list[TestResult]` | Bytecode comparison results |
| `original_pyc` | `PYCFile` | Original bytecode file |
| `version` | `PythonVersion` | Python version detected |

Sources: [pylingual/decompiler.py:67-87]()

### Internal State Management

The `Decompiler` class maintains several critical data structures throughout the pipeline:

| Structure | Purpose | Stage Used |
|-----------|---------|------------|
| `global_masker` | Variable/constant masking | Masking, Translation |
| `segmentation_results` | Statement boundary predictions | Segmentation, Correction |
| `translation_results` | Source statement lists | Translation |
| `source_context` | Control flow and source lines | Reconstruction |
| `equivalence_results` | Validation outcomes | Checking, Correction |

Sources: [pylingual/decompiler.py:102-113]()

## CLI Integration

The decompilation pipeline integrates with the command-line interface through the `main()` function, which handles multiple files, progress tracking, and result display.

```mermaid
graph TD
    A["CLI Arguments"] --> B["decompile()"]
    B --> C["load_models()"]
    C --> D["Decompiler()"]
    D --> E["TrackedList Progress"]
    E --> F["Live Display"]
    F --> G["print_result()"]
```

The CLI uses `TrackedList` objects to provide real-time progress updates for each pipeline stage: `SEGMENTATION_STEP`, `TRANSLATION_STEP`, `CFLOW_STEP`, and `CORRECTION_STEP`.

Sources: [pylingual/main.py:58-136](), [dev_scripts/cflow.py:143-224]()

---

# Page: Control Flow Reconstruction

# Control Flow Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/control_flow_reconstruction/cfg.py](pylingual/control_flow_reconstruction/cfg.py)
- [pylingual/control_flow_reconstruction/templates/CDG.py](pylingual/control_flow_reconstruction/templates/CDG.py)
- [pylingual/control_flow_reconstruction/utils.py](pylingual/control_flow_reconstruction/utils.py)

</details>



Control Flow Reconstruction is the core system that reconstructs Python control structures (loops, conditionals, exception handlers, etc.) from bytecode using template-based pattern matching on control flow graphs. This system takes a control flow graph built from bytecode instructions and iteratively applies templates to condense the graph into high-level control structures that can be converted back to Python source code.

For information about specific template types like loops and exception handling, see [Exception Handling Templates](#3.1), [Loop Templates](#3.2), [Block Templates](#3.3), [Conditional Templates](#3.4), and [Context Manager and Generator Templates](#3.5). For details on the underlying template definition system, see [Template System Architecture](#3.6).

## CFG Class and Graph Representation

The `CFG` class extends NetworkX's `DiGraph` to represent control flow as a directed graph where nodes are control flow templates and edges represent execution flow between them.

```mermaid
graph TB
    subgraph "CFG Structure"
        START["start: MetaTemplate"]
        INST1["InstTemplate"]
        INST2["InstTemplate"] 
        BLOCK["BlockTemplate"]
        END["end: MetaTemplate"]
    end
    
    subgraph "Node Types"
        METATEMPLATE["MetaTemplate<br/>start/end markers"]
        INSTTEMPLATE["InstTemplate<br/>individual bytecode instructions"]
        CONTROLFLOWTEMPLATE["ControlFlowTemplate<br/>high-level constructs"]
    end
    
    subgraph "Edge Categories"
        NATURAL["Natural: sequential flow"]
        CONDITIONAL["Conditional: branch conditions"] 
        EXCEPTION["Exception: exception handling"]
        META["Meta: graph structure"]
    end
    
    START --> INST1
    INST1 --> INST2
    INST2 --> BLOCK
    BLOCK --> END
    
    METATEMPLATE --- START
    INSTTEMPLATE --- INST1
    CONTROLFLOWTEMPLATE --- BLOCK
    
    style METATEMPLATE fill:#e8f4fd
    style INSTTEMPLATE fill:#fff2e8
    style CONTROLFLOWTEMPLATE fill:#e8f5e8
```

The CFG manages bytecode through an `EditableBytecode` instance and provides methods for graph analysis including dominator trees, loop detection, and visualization. Key methods include:

- `from_graph()`: Creates a CFG from a NetworkX graph and bytecode
- `iterate()`: Triggers template matching and graph reduction
- `cdg()`: Builds a Control Dependence Graph as fallback
- `is_loop_header()`: Identifies loop header nodes using dominance analysis

Sources: [pylingual/control_flow_reconstruction/cfg.py:21-196]()

## Template Definition System

Templates are defined using a domain-specific language built around three core functions: `T()` for templates, `N()` for nodes, and `E()` for edges.

```mermaid
graph TD
    subgraph "Template DSL Components"
        T_FUNC["T() Function<br/>Creates Template objects"]
        N_FUNC["N() Function<br/>Creates NodeTemplate builders"]
        E_FUNC["E() Function<br/>Creates EdgeMatcher objects"]
    end
    
    subgraph "Node Configuration"
        CONDITIONS["Node Conditions<br/>.with_cond(), .of_type()"]
        EDGES["Edge Specifications<br/>Natural, Conditional, Exception, Meta"]
        OPTIONAL["Optional Nodes<br/>.optional()"]
    end
    
    subgraph "Edge Types"
        EDGETEMPLATE["EdgeTemplate<br/>exact node matches"]
        OPTIONALEDGE["OptionalEdge<br/>optional connections"]
        EXITABLEEDGE["ExitableEdge<br/>can exit template"]
        RAISEOUTEDGE["RaiseOutEdge<br/>exception propagation"]
    end
    
    T_FUNC --> N_FUNC
    N_FUNC --> CONDITIONS
    N_FUNC --> EDGES
    N_FUNC --> OPTIONAL
    E_FUNC --> EDGETEMPLATE
    E_FUNC --> OPTIONALEDGE
    E_FUNC --> EXITABLEEDGE
    E_FUNC --> RAISEOUTEDGE
```

### Template Construction Example

Templates are built by specifying nodes and their connections:

| Function | Purpose | Example Usage |
|----------|---------|---------------|
| `T(root, **nodes)` | Define template with root node | `T("header", header=N(...), body=N(...))` |
| `N(*edges)` | Define node with edge specifications | `N("body", "exit", None, "exc")` |
| `E._()` | Create edge matchers | `E._("target")`, `E._("target?")`, `E._("target.")` |

Node conditions can be chained using methods like `.with_cond()`, `.of_type()`, and `.with_in_deg()`. The system supports optional nodes with `.optional()` and automatic exception handling with the `~` and `+` operators.

Sources: [pylingual/control_flow_reconstruction/utils.py:166-378]()

## Template Matching and Graph Reduction

The control flow reconstruction process operates through iterative template matching and graph condensation using a priority-based system.

```mermaid
flowchart TD
    START["CFG with bytecode instructions"] --> ITER["iterate()"]
    
    subgraph MATCHING["Template Matching Loop"]
        PRIORITY["Apply templates by priority:<br/>Exception(65.30) → Loop(35.29) → Block(26.19)<br/>→ With/Generator(19.97) → Conditional(17.10)"]
        TRYMATCH["template.try_match(cfg, node)"]
        CHECKMATCH{"Match found?"}
        CONDENSE["condense_mapping()"]
        CONTINUE{"More templates<br/>to try?"}
    end
    
    subgraph CONDENSATION["Graph Condensation"]
        REMOVENODES["remove_nodes()"]
        ADDTEMPLATE["Add new template node"]
        REDIRECTEDGES["Redirect in/out edges"]
        GRAPHREDUCE["Graph size reduced"]
    end
    
    ITER --> PRIORITY
    PRIORITY --> TRYMATCH
    TRYMATCH --> CHECKMATCH
    CHECKMATCH -->|Yes| CONDENSE
    CHECKMATCH -->|No| CONTINUE
    CONDENSE --> REMOVENODES
    REMOVENODES --> ADDTEMPLATE
    ADDTEMPLATE --> REDIRECTEDGES
    REDIRECTEDGES --> GRAPHREDUCE
    GRAPHREDUCE --> CONTINUE
    CONTINUE -->|Yes| PRIORITY
    CONTINUE -->|No| CHECKDONE{"Single node<br/>remaining?"}
    CHECKDONE -->|No| CDG["CDG Fallback"]
    CHECKDONE -->|Yes| SUCCESS["Reconstruction complete"]
    CDG --> SUCCESS
```

The `condense_mapping()` function is central to this process, taking matched nodes and replacing them with a single template node while preserving graph connectivity. This function:

1. Creates a new template instance from matched nodes
2. Removes the matched nodes from the CFG
3. Redirects incoming and outgoing edges to the new template node
4. Continues iteration until the graph reduces to a single node

Sources: [pylingual/control_flow_reconstruction/utils.py:422-463]()

## Template Registration and Priority System

Templates are registered using the `@register_template` decorator with priority values that determine matching order. Higher priority templates are matched first to ensure correct reconstruction of nested control structures.

| Template Category | Priority | Purpose |
|------------------|----------|---------|
| Exception Templates | 65.30 | `try-except-finally` constructs |
| Loop Templates | 35.29 | `for/while` loops, `break/continue` |
| Block Templates | 26.19 | Sequential code blocks, jumps |
| With/Generator Templates | 19.97 | Context managers, generators |
| Conditional Templates | 17.10 | `if-elif-else` statements |

The priority system ensures that exception handling is recognized before loops, which are recognized before simple conditionals, preventing incorrect pattern matches in complex nested structures.

Sources: [pylingual/control_flow_reconstruction/cft.py](), [pylingual/control_flow_reconstruction/utils.py:422-463]()

## Control Dependence Graph Fallback

When template matching fails to reduce the CFG to a single node, the system falls back to using a Control Dependence Graph (CDG) to generate source code.

```mermaid
graph TD
    subgraph "CDG Construction Process"
        CFG_FAIL["Template matching incomplete"]
        BUILD_PDT["Build Post-Dominator Tree"]
        CALC_CDG["Calculate Control Dependencies"] 
        GENERATE["Generate source with CDG traversal"]
    end
    
    subgraph "CDG Properties"
        IRREDUCIBLE["Handles irreducible control flow"]
        FALLBACK["Last resort when templates fail"]
        COMMENT["Adds '# irreducible cflow' comment"]
    end
    
    CFG_FAIL --> BUILD_PDT
    BUILD_PDT --> CALC_CDG
    CALC_CDG --> GENERATE
    
    IRREDUCIBLE --> CFG_FAIL
    FALLBACK --> BUILD_PDT
    COMMENT --> GENERATE
```

The CDG system computes control dependencies between nodes by analyzing post-dominance relationships. A node A is control dependent on node B if B has multiple successors and A is post-dominated by some but not all of B's successors.

The `CDG` template has the highest priority (101) and only activates when normal template matching fails, ensuring it serves as a true fallback mechanism rather than interfering with standard reconstruction.

Sources: [pylingual/control_flow_reconstruction/templates/CDG.py:1-52](), [pylingual/control_flow_reconstruction/cfg.py:184-195]()

## Integration with Decompilation Pipeline

Control Flow Reconstruction integrates with the broader decompilation pipeline by accepting CFGs built from bytecode and producing structured templates ready for source code generation.

```mermaid
flowchart LR
    subgraph "Input"
        BYTECODE["EditableBytecode"]
        NETWORKX["NetworkX DiGraph"]
    end
    
    subgraph "Control Flow Reconstruction"
        CFG_BUILD["CFG.from_graph()"]
        TEMPLATE_MATCH["Template Matching"]
        GRAPH_REDUCE["Graph Reduction"]
    end
    
    subgraph "Output" 
        TEMPLATES["ControlFlowTemplate tree"]
        SOURCE_READY["Ready for source generation"]
    end
    
    BYTECODE --> CFG_BUILD
    NETWORKX --> CFG_BUILD
    CFG_BUILD --> TEMPLATE_MATCH
    TEMPLATE_MATCH --> GRAPH_REDUCE
    GRAPH_REDUCE --> TEMPLATES
    TEMPLATES --> SOURCE_READY
```

The system provides several extension points:

- **Template Registration**: New control structures can be added via `@register_template`
- **Node Conditions**: Custom matching logic via condition functions
- **Edge Categories**: Support for new edge types through `EdgeCategory` enum
- **Visualization**: Graph debugging through configurable visualization

This architecture allows the system to handle the complexity of Python's control structures while remaining extensible for new constructs or Python version changes.

Sources: [pylingual/control_flow_reconstruction/cfg.py:38-62](), [pylingual/control_flow_reconstruction/utils.py:380-444]()

---

# Page: Exception Handling Templates

# Exception Handling Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/control_flow_reconstruction/templates/Exception.py](pylingual/control_flow_reconstruction/templates/Exception.py)
- [test/Exception.py](test/Exception.py)

</details>



Exception handling templates are the highest priority templates in PyLingual's control flow reconstruction system, responsible for reconstructing `try-except-finally` blocks from Python bytecode. These templates handle the complex bytecode patterns generated by Python's exception handling mechanism across different Python versions (3.6-3.13).

For information about other control flow templates, see [Loop Templates](#3.2), [Block Templates](#3.3), [Conditional Templates](#3.4), and [Context Manager Templates](#3.5). For the underlying template system architecture, see [Template System Architecture](#3.6).

## Template Hierarchy

Exception handling templates form a complex hierarchy organized by Python version and exception construct type. The system uses version-specific templates because Python's bytecode generation for exception handling has changed significantly across versions.

```mermaid
graph TD
    ExceptionTemplates["Exception Templates<br/>Priority: 65.30"]
    
    subgraph "Python 3.12+"
        Try3_12["Try3_12"]
        TryElse3_12["TryElse3_12"]
    end
    
    subgraph "Python 3.11"
        Try3_11["Try3_11"]
        TryElse3_11["TryElse3_11"]
        TryFinally3_11["TryFinally3_11"]
        Except3_11["Except3_11"]
        ExceptExc3_11["ExceptExc3_11"]
        BareExcept3_11["BareExcept3_11"]
        NamedExc3_11["NamedExc3_11"]
    end
    
    subgraph "Python 3.9-3.10"
        Try3_9["Try3_9"]
        TryElse3_9["TryElse3_9"]
        TryFinally3_9["TryFinally3_9"]
        Except3_9["Except3_9"]
        ExceptExc3_9["ExceptExc3_9"]
        BareExcept3_9["BareExcept3_9"]
        NamedExc3_9["NamedExc3_9"]
    end
    
    subgraph "Python 3.6-3.8"
        Try3_6["Try3_6"]
        TryElse3_6["TryElse3_6"]
        TryFinally3_6["TryFinally3_6"]
        ReturnFinally3_6["ReturnFinally3_6"]
        Except3_6["Except3_6"]
        ExceptExc3_6["ExceptExc3_6"]
        BareExcept3_6["BareExcept3_6"]
        NamedExc3_6["NamedExc3_6"]
    end
    
    ExceptionTemplates --> Try3_12
    ExceptionTemplates --> Try3_11
    ExceptionTemplates --> Try3_9
    ExceptionTemplates --> Try3_6
    
    Try3_11 --> Except3_11
    Try3_9 --> Except3_9
    Try3_6 --> Except3_6
    
    Except3_11 --> ExceptExc3_11
    Except3_11 --> BareExcept3_11
    ExceptExc3_11 --> NamedExc3_11
    
    Except3_9 --> ExceptExc3_9
    Except3_9 --> BareExcept3_9
    ExceptExc3_9 --> NamedExc3_9
    
    Except3_6 --> ExceptExc3_6
    Except3_6 --> BareExcept3_6
    ExceptExc3_6 --> NamedExc3_6
```

*Sources: [pylingual/control_flow_reconstruction/templates/Exception.py:32-835]()*

## Version-Specific Template Registration

Exception templates are registered with specific Python version ranges to ensure correct bytecode pattern matching. The registration system uses decorators to specify version compatibility.

| Template Class | Python Versions | Line Range | Purpose |
|---------------|-----------------|------------|---------|
| `Try3_12` | 3.12+ | [44-74]() | Basic try-except for 3.12+ |
| `TryElse3_12` | 3.12+ | [76-110]() | Try-except-else for 3.12+ |
| `Try3_11` | 3.11 | [112-144]() | Basic try-except for 3.11 |
| `TryElse3_11` | 3.11 | [146-180]() | Try-except-else for 3.11 |
| `TryFinally3_11` | 3.11 | [288-369]() | Try-finally for 3.11 |
| `Try3_9` | 3.9-3.10 | [385-416]() | Basic try-except for 3.9-3.10 |
| `TryElse3_9` | 3.9-3.10 | [418-452]() | Try-except-else for 3.9-3.10 |
| `TryFinally3_9` | 3.9-3.10 | [528-601]() | Try-finally for 3.9-3.10 |
| `Try3_6` | 3.6-3.8 | [616-646]() | Basic try-except for 3.6-3.8 |
| `TryElse3_6` | 3.6-3.8 | [699-733]() | Try-except-else for 3.6-3.8 |
| `TryFinally3_6` | 3.6-3.8 | [787-835]() | Try-finally for 3.6-3.8 |

*Sources: [pylingual/control_flow_reconstruction/templates/Exception.py:44-835]()*

## Exception Handler Template Structure

Exception handler templates follow a hierarchical delegation pattern where base exception classes (`Except3_11`, `Except3_9`, `Except3_6`) delegate to specific handler implementations.

```mermaid
graph TD
    subgraph "Exception Handler Delegation Pattern"
        BaseExcept["Base Except Class<br/>(Except3_11/3_9/3_6)"]
        
        BareExcept["BareExcept<br/>except:"]
        ExceptExc["ExceptExc<br/>except SomeException:"]
        NamedExc["NamedExc<br/>except SomeException as e:"]
        
        BaseExcept --> BareExcept
        BaseExcept --> ExceptExc
        ExceptExc --> NamedExc
        
        subgraph "Bytecode Patterns"
            ReraisePat["RERAISE instruction"]
            CheckExcPat["CHECK_EXC_MATCH + POP_JUMP"]
            PopTopPat["POP_TOP sequence"]
            StorePat["STORE_FAST + DELETE_FAST"]
        end
        
        BareExcept --> PopTopPat
        ExceptExc --> CheckExcPat
        NamedExc --> StorePat
    end
```

*Sources: [pylingual/control_flow_reconstruction/templates/Exception.py:32-42](), [pylingual/control_flow_reconstruction/templates/Exception.py:182-286](), [pylingual/control_flow_reconstruction/templates/Exception.py:371-383]()*

## Template Matching Process

Exception templates use sophisticated pattern matching to identify try-except-finally constructs in the control flow graph. The matching process involves template definitions, bytecode instruction patterns, and graph structure analysis.

```mermaid
graph TD
    subgraph "Template Matching Workflow"
        CFGNode["CFG Node"]
        TryMatch["try_match() method"]
        TemplateDefn["Template Definition<br/>T() with node patterns"]
        InstrMatch["Instruction Matching<br/>exact_instructions(), with_instructions()"]
        EdgeMatch["Edge Matching<br/>EdgeKind.Fall, EdgeKind.Exception"]
        
        CFGNode --> TryMatch
        TryMatch --> TemplateDefn
        TemplateDefn --> InstrMatch
        TemplateDefn --> EdgeMatch
        
        subgraph "Match Success Path"
            CondenseMapping["condense_mapping()"]
            SourceGen["to_indented_source()"]
            FinalTemplate["Final Template Instance"]
        end
        
        InstrMatch --> CondenseMapping
        EdgeMatch --> CondenseMapping
        CondenseMapping --> SourceGen
        SourceGen --> FinalTemplate
        
        subgraph "Common Instruction Patterns"
            SetupExcept["SETUP_EXCEPT (3.6-3.8)"]
            CheckExcMatch["CHECK_EXC_MATCH (3.9+)"]
            PopExcept["POP_EXCEPT"]
            Reraise["RERAISE"]
            StoreDelete["STORE_FAST + DELETE_FAST"]
        end
    end
```

*Sources: [pylingual/control_flow_reconstruction/templates/Exception.py:54-64](), [pylingual/control_flow_reconstruction/templates/Exception.py:250-252](), [pylingual/control_flow_reconstruction/templates/Exception.py:331-350]()*

## Finally Block Templates

Finally block templates require special handling to correctly separate code that executes in the finally block from exception handling code. The system uses a `find_finally_cutoff` method to determine where finally block code ends.

### Finally Block Architecture

```mermaid
graph TD
    subgraph "Finally Template Structure"
        TryHeader["try_header<br/>N('try_body')"]
        TryBody["try_body<br/>N('finally_body', None, 'fail_body')"]
        FinallyBody["finally_body<br/>~N('tail.').with_in_deg(1)"]
        FailBody["fail_body<br/>N('tail.') exception path"]
        
        TryHeader --> TryBody
        TryBody --> FinallyBody
        TryBody --> FailBody
        FinallyBody --> Tail["tail<br/>N.tail()"]
        FailBody --> Tail
        
        subgraph "Cutoff Logic"
            FindCutoff["find_finally_cutoff()"]
            CompareMembers["Compare f.members vs g.members"]
            SetCutoff["Set cutoff index"]
        end
        
        FinallyBody --> FindCutoff
        FailBody --> FindCutoff
        FindCutoff --> CompareMembers
        CompareMembers --> SetCutoff
    end
```

The finally block templates support nested try-except constructs by using template composition:

| Template Feature | Implementation | Location |
|------------------|---------------|----------|
| Basic finally | `template` with standard nodes | [291-298]() |
| Nested try-except | `template2` with `.of_type()` | [299-305]() |
| Cutoff detection | `find_finally_cutoff()` static method | [307-327]() |
| Source generation | Custom `to_indented_source()` | [352-368]() |

*Sources: [pylingual/control_flow_reconstruction/templates/Exception.py:288-369](), [pylingual/control_flow_reconstruction/templates/Exception.py:528-601](), [pylingual/control_flow_reconstruction/templates/Exception.py:787-835]()*

## Named Exception Handling

Named exception handling (e.g., `except Exception as e:`) requires special cleanup logic to properly manage the exception variable's lifecycle. The templates track variable storage and deletion operations.

### Named Exception Variable Management

```mermaid
graph TD
    subgraph "Named Exception Lifecycle"
        ExceptionRaised["Exception Raised"]
        StoreVar["STORE_FAST/STORE_NAME<br/>Store exception in variable"]
        ExecBody["Execute except body<br/>Variable available"]
        NormalCleanup["Normal cleanup path<br/>DELETE_FAST/DELETE_NAME"]
        ExceptionCleanup["Exception cleanup path<br/>DELETE_FAST/DELETE_NAME"]
        
        ExceptionRaised --> StoreVar
        StoreVar --> ExecBody
        ExecBody --> NormalCleanup
        ExecBody --> ExceptionCleanup
        
        subgraph "Template Mapping"
            StoreNode["STORE node<br/>with_cond(exact_instructions)"]
            BodyNode["body node<br/>N('tail.', None, 'cleanup')"]
            CleanupNodes["cleanup nodes<br/>with DELETE instructions"]
        end
        
        StoreVar --> StoreNode
        ExecBody --> BodyNode
        NormalCleanup --> CleanupNodes
        ExceptionCleanup --> CleanupNodes
    end
```

*Sources: [pylingual/control_flow_reconstruction/templates/Exception.py:241-253](), [pylingual/control_flow_reconstruction/templates/Exception.py:463-475](), [pylingual/control_flow_reconstruction/templates/Exception.py:657-669]()*

## Test Coverage

The exception handling templates are thoroughly tested with comprehensive test cases covering various exception patterns and edge cases:

| Test Pattern | Test Function Examples | Purpose |
|--------------|----------------------|---------|
| Basic try-except | `a0_bare_try_except`, `a1_bare_try_except_fallthrough` | Simple exception handling |
| Nested exceptions | `b0_nested_try_except`, `c0_multi_except_nested` | Exception handling within exception handlers |
| Named exceptions | `d0_named_except_nested`, `p0_multi_named_except` | Exception variable management |
| Try-except-else | `e0_try_except_else`, `g0_multi_except_with_else` | Else clause handling |
| Try-finally | `k0_try_except_finally`, `an0_try_finally_fallthrough` | Finally block execution |
| Return handling | `z0_try_except_return`, `ai0_try_return_finally` | Return statements in exception blocks |

*Sources: [test/Exception.py:1-647]()*

The templates handle complex scenarios including nested try blocks, multiple exception handlers, mixed named and unnamed exceptions, and various combinations of try-except-else-finally constructs across all supported Python versions.

---

# Page: Loop Templates

# Loop Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/control_flow_reconstruction/templates/Loop.py](pylingual/control_flow_reconstruction/templates/Loop.py)
- [test/Loop.py](test/Loop.py)

</details>



Loop Templates are responsible for reconstructing Python loop constructs (`for`, `while`) and their control flow statements (`break`, `continue`) from bytecode control flow graphs. This system operates at priority level 35.29 in the template matching hierarchy, making it the second-highest priority template system after Exception Templates.

For information about other control flow templates, see [Exception Handling Templates](#3.1), [Block Templates](#3.3), [Conditional Templates](#3.4), and [Context Manager and Generator Templates](#3.5). For the underlying template matching system, see [Template System Architecture](#3.6).

## Template Architecture Overview

Loop Templates consist of several specialized template classes that handle different loop patterns and Python version variations. The system operates on Control Flow Graphs (CFGs) to identify loop structures and reconstruct appropriate Python source code.

### Loop Template Class Hierarchy

```mermaid
classDiagram
    class ControlFlowTemplate {
        <<abstract>>
        +template: T
        +try_match()
        +to_indented_source()
        +priority: int
    }
    
    class ForLoop {
        +template: T(for_iter, for_body, tail)
        +priority: (0, 1)
        +versions: all
    }
    
    class SelfLoop3_6 {
        +template: T(loop_body)
        +priority: (0, 2)
        +versions: 3.6-3.9
    }
    
    class SelfLoop3_10 {
        +template: T(loop_header, loop_body, RET_CONST)
        +priority: (0, 2)
        +versions: 3.10+
    }
    
    class TrueSelfLoop {
        +template: T(loop_body, tail)
        +priority: (0, 2)
        +versions: all
    }
    
    class AsyncForLoop3_12 {
        +template: T(for_iter, for_body, tail)
        +priority: (0, 1)
        +versions: 3.12+
    }
    
    class WhileIfElseLoop {
        +template: T(if_header, if_body, else_body, tail)
        +priority: (1, 39)
        +versions: all
    }
    
    class BreakTemplate {
        +try_match(): custom logic
        +to_indented_source(): adds "break"
    }
    
    class ContinueTemplate {
        +try_match(): custom logic
        +to_indented_source(): adds "continue"
    }
    
    class FixLoop {
        +priority: (0, 0)
        +try_match(): CFG modification
        +versions: all
    }
    
    ControlFlowTemplate <|-- ForLoop
    ControlFlowTemplate <|-- SelfLoop3_6
    ControlFlowTemplate <|-- SelfLoop3_10
    ControlFlowTemplate <|-- TrueSelfLoop
    ControlFlowTemplate <|-- AsyncForLoop3_12
    ControlFlowTemplate <|-- WhileIfElseLoop
    ControlFlowTemplate <|-- BreakTemplate
    ControlFlowTemplate <|-- ContinueTemplate
    ControlFlowTemplate <|-- FixLoop
```

**Sources:** [pylingual/control_flow_reconstruction/templates/Loop.py:31-297]()

### Template Priority and Matching Order

The loop templates are applied in priority order during CFG reconstruction:

| Template | Priority | Purpose |
|----------|----------|---------|
| `FixLoop` | (0, 0) | CFG preprocessing to fix loop edges |
| `ForLoop` | (0, 1) | Standard for loop patterns |
| `AsyncForLoop3_12` | (0, 1) | Async for loops in Python 3.12+ |
| `SelfLoop3_6`, `SelfLoop3_10`, `TrueSelfLoop` | (0, 2) | While True loops |
| `WhileIfElseLoop` | (1, 39) | While loops with conditional structure |

**Sources:** [pylingual/control_flow_reconstruction/templates/Loop.py:31, 49, 65, 85, 103, 122, 209]()

## Core Loop Templates

### ForLoop Template

The `ForLoop` template handles standard Python for loops by matching a three-node pattern:

```mermaid
graph TD
    for_iter["for_iter<br/>Contains FOR_ITER bytecode"] --> for_body["for_body<br/>Loop body execution"]
    for_iter --> tail["tail<br/>Loop exit"]
    for_body --> for_iter
    
    for_iter -.->|"EdgeKind.Fall"| tail
    for_body -.->|"back edge"| for_iter
```

The template definition uses the pattern:
- `for_iter`: Node with outgoing edges to both `for_body` and `tail`
- `for_body`: Loop body with incoming degree of 1 and back-edge to `for_iter`  
- `tail`: Terminal node representing code after the loop

**Sources:** [pylingual/control_flow_reconstruction/templates/Loop.py:32-47]()

### Self-Loop Templates

Self-loop templates handle `while True:` constructs, with version-specific variations:

#### SelfLoop3_6 (Python 3.6-3.9)
- Simple single-node loop pattern: `loop_body ~> loop_body`
- Generates `while True:` with loop body content

#### SelfLoop3_10 (Python 3.10+)  
- Three-node pattern: `loop_header`, `loop_body`, `RET_CONST`
- Handles changes in bytecode generation for newer Python versions
- Custom source generation logic checks for existing `while` statements

**Sources:** [pylingual/control_flow_reconstruction/templates/Loop.py:50-83]()

### WhileIfElseLoop Template

The `WhileIfElseLoop` template reconstructs while loops that contain conditional logic:

```mermaid
graph TD
    if_header["if_header<br/>Loop condition check"] --> if_body["if_body<br/>True branch"]
    if_header --> else_body["else_body<br/>False branch/continue"]
    else_body --> if_header
    if_body --> tail["tail<br/>Loop exit"]
    
    if_header -.->|"without certain instructions"| if_body
    else_body -.->|"back edge"| if_header
```

This template specifically excludes nodes with `WITH_EXCEPT_START`, `CHECK_EXC_MATCH`, or `FOR_ITER` instructions in the header to avoid conflicts with other templates.

**Sources:** [pylingual/control_flow_reconstruction/templates/Loop.py:123-142]()

## Loop Control Flow

### Break Statement Detection

The `BreakTemplate` class uses custom matching logic rather than declarative templates:

```mermaid
flowchart TD
    A["Node with break-related instructions"] --> B["Check for POP_TOP, LOAD_CONST,<br/>RETURN_VALUE, JUMP_* instructions"]
    B --> C["Scan backwards through instructions"]
    C --> D{"Instruction has<br/>starts_line?"}
    D -->|Yes| E["Match successful<br/>Add 'break' to source"]
    D -->|No| F["Continue scanning"]
    F --> C
    C --> G["No valid break instruction"]
    G --> H["Match failed"]
```

The template appends `break` to the matched node's source representation.

**Sources:** [pylingual/control_flow_reconstruction/templates/Loop.py:163-184]()

### Continue Statement Detection

`ContinueTemplate` follows similar logic for continue statements:
- Looks for `JUMP_ABSOLUTE`, `JUMP_BACKWARD`, `CONTINUE_LOOP`, `POP_EXCEPT` instructions
- Scans backwards to find instructions with line number information
- Appends `continue` to the node's source output

**Sources:** [pylingual/control_flow_reconstruction/templates/Loop.py:186-207]()

## CFG Loop Preprocessing

### FixLoop Template

The `FixLoop` template performs essential CFG preprocessing to properly handle loop structures before other templates are applied. It operates at the highest priority (0, 0) to run first.

```mermaid
flowchart TD
    A["Identify loop header<br/>(node with back-edges)"] --> B["Find back-edge sources<br/>(dominated predecessors)"]
    B --> C["Determine loop type"]
    C --> D{"For loop or While loop?"}
    
    D -->|For| E["Find candidate_end node<br/>(FalseJump target)"]
    E --> F["Remove break edges<br/>to candidate_end"]
    F --> G["Remove continue edges<br/>to loop header"]
    
    D -->|While| H["Remove external edges<br/>from loop body"]
    H --> I["Handle break/continue<br/>edge removal"]
    
    G --> J["Call cfg.iterate()"]
    I --> J
```

The algorithm:
1. **Identifies loop headers** by finding nodes with back-edges (edges from dominated nodes)
2. **Classifies loop type** based on edge patterns and successor relationships
3. **Removes inappropriate edges** that would interfere with template matching
4. **Handles break/continue statements** by removing their edges when appropriate

**Sources:** [pylingual/control_flow_reconstruction/templates/Loop.py:211-297]()

## Version-Specific Handling

Loop templates adapt to Python bytecode changes across versions:

### Python 3.6-3.9 vs 3.10+ Changes

| Aspect | Python 3.6-3.9 | Python 3.10+ |
|--------|------------------|---------------|
| Self-loops | Single `loop_body` node | `loop_header` + `loop_body` + `RET_CONST` |
| Loop detection | Simpler back-edge patterns | More complex CFG structures |
| Source generation | Direct template substitution | Custom logic checking existing `while` statements |

### Python 3.12 Async Features

The `AsyncForLoop3_12` template handles new async for loop bytecode patterns:
- Extended three-node structure with explicit tail handling
- Specialized for `async for` construct reconstruction

**Sources:** [pylingual/control_flow_reconstruction/templates/Loop.py:49, 65, 103-120]()

## Template Matching System Integration

Loop templates integrate with the broader template system through:

### Template Registration
```python
@register_template(priority_major, priority_minor, *version_constraints)
```

### Standardized Matching
Most templates use `make_try_match()` utility for consistent edge matching:
```python
try_match = make_try_match({EdgeKind.Fall: "tail"}, "for_iter", "for_body")
```

### Source Generation
Templates use `@to_indented_source` decorator for declarative source formatting or implement custom `to_indented_source()` methods.

**Sources:** [pylingual/control_flow_reconstruction/templates/Loop.py:39, 73, 131]()

## Test Coverage

The loop template system is extensively tested with scenarios covering:

- Basic for/while loops with and without fallthrough
- Break/continue statements in various contexts  
- Nested loop structures
- Exception handling within loops
- Context managers within loops
- Empty loop bodies
- Loop-else constructs

**Sources:** [test/Loop.py:1-488]()

---

# Page: Block Templates

# Block Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/control_flow_reconstruction/templates/Block.py](pylingual/control_flow_reconstruction/templates/Block.py)

</details>



Block Templates are the fundamental building blocks of PyLingual's control flow reconstruction system. They handle sequential code execution, graph cleanup operations, and basic control transfer instructions. These templates serve as the foundation for more complex control structures and ensure proper aggregation of sequential statements into cohesive blocks.

Block Templates operate at the lowest level of the template hierarchy, handling basic bytecode patterns that don't require complex control flow analysis. For higher-level control structures like loops and exception handling, see [Loop Templates](#3.2) and [Exception Handling Templates](#3.1).

## Template Hierarchy

Block Templates consist of five distinct template types, each serving a specific purpose in the control flow reconstruction process:

### Template Registration Priorities
```mermaid
graph TD
    EndTemplate["EndTemplate<br/>Priority: 100"]
    RemoveUnreachable["RemoveUnreachable<br/>Priority: 3"]
    JumpTemplate["JumpTemplate<br/>Priority: 0<br/>Versions: 3.13+"]
    NopTemplate["NopTemplate<br/>Priority: 0<br/>Versions: 3.11+"]
    BlockTemplate["BlockTemplate<br/>Priority: 0, 2<br/>Aggregator"]
    
    EndTemplate --> RemoveUnreachable
    RemoveUnreachable --> JumpTemplate
    RemoveUnreachable --> NopTemplate
    JumpTemplate --> BlockTemplate
    NopTemplate --> BlockTemplate
```

Sources: [pylingual/control_flow_reconstruction/templates/Block.py:16-109]()

## Core Template Components

### EndTemplate
`EndTemplate` provides the final wrapping structure for completed control flow graphs. It matches a three-node pattern where the start node connects to a body node, which connects to an end node.

```mermaid
graph LR
    start["start<br/>(MetaTemplate)"] --> body["body<br/>(MetaTemplate)"]
    body --> end["end<br/>(MetaTemplate)<br/>in_degree=1"]
```

Key characteristics:
- Highest priority (100) ensures it runs after all other templates
- Only matches when `node is cfg.start`
- Removes intermediate nodes and replaces them with a single template node
- Delegates source generation to the body node using `defer_source_to("body")`

Sources: [pylingual/control_flow_reconstruction/templates/Block.py:16-40]()

### RemoveUnreachable
`RemoveUnreachable` performs graph cleanup by removing nodes that are not reachable from the start node and contain no source lines.

```mermaid
graph TD
    start["cfg.start"] --> reachable1["Reachable Node 1"]
    start --> reachable2["Reachable Node 2"]
    unreachable1["Unreachable Node<br/>has_no_lines=True"] 
    unreachable2["Unreachable Node<br/>has_no_lines=True"]
    
    start -.-> remove1["Remove"]
    unreachable1 -.-> remove1
    unreachable2 -.-> remove1
```

- Uses NetworkX DFS traversal to identify reachable nodes
- Only removes nodes with `has_no_lines(cfg, n) == True`
- Runs early in the template matching process (priority 3)

Sources: [pylingual/control_flow_reconstruction/templates/Block.py:42-55]()

### JumpTemplate
`JumpTemplate` handles various jump instructions that transfer control flow without complex branching logic.

Supported jump instructions:
- `JUMP_BACKWARD_NO_INTERRUPT`
- `POP_JUMP_IF_TRUE`
- `JUMP_FORWARD`
- `JUMP_BACKWARD`
- `POP_JUMP_IF_NOT_NONE`
- `POP_JUMP_IF_NONE`
- `POP_JUMP_IF_FALSE`

```mermaid
graph LR
    body["body"] --> jump["jump<br/>Jump Instruction<br/>in_degree=1"]
    jump -->|Fall| tail["tail"]
    jump -->|TrueJump| block["block"]
```

Sources: [pylingual/control_flow_reconstruction/templates/Block.py:57-87]()

### NopTemplate
`NopTemplate` handles `NOP` (no-operation) instructions introduced in Python 3.11+. These instructions serve as placeholders and are typically removed during reconstruction.

```mermaid
graph LR
    body["body"] --> nop["nop<br/>NOP Instruction<br/>has_no_lines=True"]
    nop -->|Fall| tail["tail"]
```

- Only available for Python versions 3.11 and above
- NOP nodes must have `has_no_lines == True`
- Delegates source generation to the body node

Sources: [pylingual/control_flow_reconstruction/templates/Block.py:89-106]()

### BlockTemplate
`BlockTemplate` is the most complex template, responsible for aggregating sequential control flow templates into cohesive blocks. It combines multiple individual templates that execute in sequence without branching.

```mermaid
graph TD
    subgraph "Before Aggregation"
        t1["Template 1"] --> t2["Template 2"]
        t2 --> t3["Template 3"]
        t3 --> t4["Template 4"]
    end
    
    subgraph "After BlockTemplate.try_match"
        block["BlockTemplate<br/>members: [t1, t2, t3, t4]"]
    end
    
    t1 -.-> block
    t2 -.-> block
    t3 -.-> block
    t4 -.-> block
```

#### Aggregation Logic

The `BlockTemplate.try_match()` method implements sophisticated logic to identify sequential template chains:

1. **Exception Consistency**: All templates must have the same exception edges
2. **Single Entry Point**: Only the first template can have multiple incoming edges
3. **No Self-Loops**: Templates cannot reference themselves in the chain
4. **Fall-Through Edges**: Connections between templates must use `EdgeKind.Fall`
5. **No Conditional Branches**: No template in the chain can have conditional outgoing edges

```mermaid
flowchart TD
    start["Current Node"] --> check1{"Exception edges<br/>consistent?"}
    check1 -->|No| break["Break Chain"]
    check1 -->|Yes| check2{"In-degree > 1<br/>and not first?"}
    check2 -->|Yes| break
    check2 -->|No| check3{"Self-reference?"}
    check3 -->|Yes| break
    check3 -->|No| check4{"Next edge is<br/>EdgeKind.Fall?"}
    check4 -->|No| break
    check4 -->|Yes| check5{"Has conditional<br/>branches?"}
    check5 -->|Yes| break
    check5 -->|No| add["Add to Chain"]
    add --> next["Move to Next"]
    next --> check1
    break --> result{"Chain length >= 2?"}
    result -->|Yes| create["Create BlockTemplate"]
    result -->|No| none["Return None"]
```

#### Block Processing Strategy

`BlockTemplate` uses two registration priorities:
- **Priority 0**: Normal template matching during iteration
- **Priority 2**: Bulk processing via `BlockTemplate.match_all()`

The `match_all()` static method temporarily disables CFG iteration and processes all eligible nodes in a single pass, maximizing aggregation efficiency.

Sources: [pylingual/control_flow_reconstruction/templates/Block.py:108-179]()

## Integration with Control Flow Reconstruction

Block Templates integrate with the broader control flow reconstruction system through the template registration and matching framework:

```mermaid
graph TD
    CFG["Control Flow Graph"] --> iterate["cfg.iterate()"]
    iterate --> templates["Apply Templates by Priority"]
    
    subgraph "Block Template Processing"
        templates --> end["EndTemplate<br/>Priority: 100"]
        templates --> remove["RemoveUnreachable<br/>Priority: 3"]  
        templates --> jump["JumpTemplate<br/>Priority: 0"]
        templates --> nop["NopTemplate<br/>Priority: 0"]
        templates --> block2["BlockTemplate<br/>Priority: 2"]
        templates --> block0["BlockTemplate<br/>Priority: 0"]
    end
    
    end --> source["Source Generation"]
    remove --> source
    jump --> source  
    nop --> source
    block2 --> source
    block0 --> source
    
    source --> context["SourceContext"]
```

Block Templates work in conjunction with the template system utilities defined in the CFG framework. They use the `register_template` decorator and implement the standard `try_match()` interface expected by the control flow reconstruction engine.

Sources: [pylingual/control_flow_reconstruction/templates/Block.py:1-179]()

---

# Page: Conditional Templates

# Conditional Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/control_flow_reconstruction/templates/Conditional.py](pylingual/control_flow_reconstruction/templates/Conditional.py)
- [test/Conditional.py](test/Conditional.py)

</details>



This document covers the conditional template system in PyLingual's control flow reconstruction engine. These templates handle the reconstruction of Python conditional statements (if/elif/else), boolean short-circuit logic (and/or), and assertion statements from bytecode control flow graphs.

For information about loop control structures, see [Loop Templates](#3.2). For exception handling patterns, see [Exception Handling Templates](#3.1). For the underlying template matching system, see [Template System Architecture](#3.6).

## Purpose and Architecture

Conditional templates operate at priority level 17.10 in the template matching hierarchy, making them among the lowest priority templates. This ensures that more complex control structures like exceptions and loops are processed first, leaving simpler conditional logic for final reconstruction.

The conditional template system recognizes five primary patterns in bytecode control flow graphs:

| Template Class | Purpose | Priority |
|---|---|---|
| `IfElse` | Standard if-else statements | 40 |
| `IfElseLoop` | If-else within loop contexts | 39 |
| `IfThen` | Simple if statements without else | 41 |
| `Assertion` | Assert statements and assertion errors | 39 |
| `ShortCircuitAnd` | Boolean AND short-circuiting | 46 |
| `ShortCircuitOr` | Boolean OR short-circuiting | 45 |

Sources: [pylingual/control_flow_reconstruction/templates/Conditional.py:1-126]()

## Template Class Hierarchy

```mermaid
classDiagram
    class ControlFlowTemplate {
        <<abstract>>
        +template: T
        +try_match(cfg, node)
        +to_indented_source()
        +priority: int
    }
    
    class IfElse {
        +template: T(if_header, if_body, else_body, tail)
        +try_match: make_try_match
        +to_indented_source()
        +priority: (1, 40)
    }
    
    class IfElseLoop {
        +template: T(if_header, if_body, else_body, for_iter, tail)
        +try_match: make_try_match
        +to_indented_source()
        +priority: (1, 39)
        +versions: (3,12), (3,13)
    }
    
    class IfThen {
        +template: T(if_header, if_body, tail)
        +try_match: make_try_match
        +to_indented_source()
        +priority: (1, 41), (2, 41)
    }
    
    class Assertion {
        +template: T(assertion, fail, tail)
        +try_match: make_try_match
        +to_indented_source: defer_source_to
        +priority: (0, 39)
    }
    
    class ShortCircuitAnd {
        +template: T(A, B, body, tail)
        +try_match: make_try_match
        +to_indented_source()
        +priority: (1, 46)
    }
    
    class ShortCircuitOr {
        +template: T(A, B, body, tail)
        +try_match: make_try_match
        +to_indented_source: defer_source_to
        +priority: (1, 45)
    }
    
    ControlFlowTemplate <|-- IfElse
    ControlFlowTemplate <|-- IfElseLoop
    ControlFlowTemplate <|-- IfThen
    ControlFlowTemplate <|-- Assertion
    ControlFlowTemplate <|-- ShortCircuitAnd
    ControlFlowTemplate <|-- ShortCircuitOr
```

Sources: [pylingual/control_flow_reconstruction/templates/Conditional.py:6-126]()

## If-Else Statement Templates

### IfElse Template

The `IfElse` template reconstructs standard if-else statements with both conditional branches. The template defines a four-node pattern:

- `if_header`: The conditional test node
- `if_body`: Code executed when condition is true
- `else_body`: Code executed when condition is false  
- `tail`: Merge point after both branches

```mermaid
graph TD
    if_header["if_header<br/>condition test"] --> if_body["if_body<br/>true branch"]
    if_header --> else_body["else_body<br/>false branch"]
    if_body --> tail["tail<br/>merge point"]
    else_body --> tail
```

The template includes constraints to avoid matching exception handling constructs by excluding nodes with `WITH_EXCEPT_START`, `CHECK_EXC_MATCH`, or `FOR_ITER` instructions.

Sources: [pylingual/control_flow_reconstruction/templates/Conditional.py:6-25]()

### IfElseLoop Template  

The `IfElseLoop` template handles if-else statements within loop contexts, specifically for Python 3.12+ where loop bytecode patterns differ. It includes an additional `for_iter` node to handle loop iteration logic.

```mermaid
graph TD
    if_header["if_header<br/>loop condition"] --> if_body["if_body<br/>true branch"]
    if_header --> else_body["else_body<br/>false branch<br/>has_no_lines"]
    if_body --> for_iter["for_iter<br/>FOR_ITER instruction"]
    else_body --> for_iter
    for_iter --> tail["tail<br/>loop exit"]
```

The `else_body` must satisfy the `has_no_lines` constraint, indicating it contains no source code lines.

Sources: [pylingual/control_flow_reconstruction/templates/Conditional.py:27-47]()

### IfThen Template

The `IfThen` template handles simple if statements without else clauses. It uses a three-node pattern:

```mermaid
graph TD
    if_header["if_header<br/>condition test"] --> if_body["if_body<br/>conditional code"]
    if_header --> tail["tail<br/>fallthrough"]
    if_body --> tail
```

This template is registered with two priority levels `(1, 41)` and `(2, 41)` to handle different matching scenarios.

Sources: [pylingual/control_flow_reconstruction/templates/Conditional.py:49-66]()

## Assertion Template

The `Assertion` template recognizes Python assert statements by identifying the characteristic bytecode pattern where assertion failures load `AssertionError`. The template matches:

- `assertion`: The assert condition node
- `fail`: Node that raises AssertionError (marked with `has_no_lines`)
- `tail`: Continuation point

The template uses `defer_source_to("assertion")` to delegate source code generation to the assertion node itself.

```mermaid
graph TD
    assertion["assertion<br/>assert condition"] --> fail["fail<br/>LOAD_ASSERTION_ERROR<br/>has_no_lines"]
    assertion --> tail["tail<br/>continuation"]
```

Sources: [pylingual/control_flow_reconstruction/templates/Conditional.py:68-78]()

## Short-Circuit Logic Templates

### ShortCircuitAnd Template

The `ShortCircuitAnd` template reconstructs boolean AND expressions that use short-circuit evaluation. The pattern involves:

- `A`: First condition
- `B`: Second condition (only evaluated if A is true)
- `body`: Code executed if both conditions are true
- `tail`: Code executed if either condition is false

```mermaid
graph TD
    A["A<br/>first condition"] --> B["B<br/>second condition<br/>in_deg(1)"]
    A --> tail["tail<br/>short circuit exit"]
    B --> body["body<br/>both true"]
    B --> tail
    body --> tail
```

The template uses `EdgeKind.Fall` and `EdgeKind.FalseJump` to distinguish between different control flow edges.

Sources: [pylingual/control_flow_reconstruction/templates/Conditional.py:81-105]()

### ShortCircuitOr Template  

The `ShortCircuitOr` template handles boolean OR expressions with short-circuit evaluation:

- `A`: First condition  
- `B`: Second condition (only evaluated if A is false)
- `body`: Code executed if either condition is true
- `tail`: Code executed if both conditions are false

```mermaid
graph TD
    A["A<br/>first condition"] --> B["B<br/>second condition<br/>in_deg(1)"]
    A --> body["body<br/>A true shortcut"]
    B --> body
    B --> tail["tail<br/>both false"]
    body --> tail
```

This template uses `defer_source_to("A")` to delegate source generation to the first condition node.

Sources: [pylingual/control_flow_reconstruction/templates/Conditional.py:107-126]()

## Template Constraints and Matching

All conditional templates use the `make_try_match` utility to create their matching functions with specific edge type constraints. Common constraint patterns include:

| Constraint Function | Purpose |
|---|---|
| `without_top_level_instructions()` | Excludes nodes with specific instruction types |
| `with_in_deg(1)` | Requires exactly one incoming edge |
| `has_no_lines` | Node contains no source code lines |
| `with_instructions()` | Node must contain specific instruction types |
| `starting_instructions()` | Node starts with specific instructions |

The template system processes these constraints during the `try_match` phase to ensure accurate pattern recognition.

Sources: [pylingual/control_flow_reconstruction/templates/Conditional.py:2-3](), [pylingual/control_flow_reconstruction/templates/Conditional.py:15](), [pylingual/control_flow_reconstruction/templates/Conditional.py:37]()

## Integration with Control Flow Reconstruction

Conditional templates integrate with the broader control flow reconstruction system through the template registration mechanism. Each template specifies priority levels that determine matching order:

```mermaid
flowchart TD
    CFG["Control Flow Graph"] --> TemplateEngine["Template Matching Engine"]
    
    TemplateEngine --> HighPriority["High Priority Templates<br/>Exceptions: 65.30<br/>Loops: 35.29"]
    HighPriority --> ConditionalTemplates["Conditional Templates<br/>Priority: 17.10"]
    
    ConditionalTemplates --> ShortCircuitAnd["ShortCircuitAnd<br/>(1, 46)"]
    ConditionalTemplates --> ShortCircuitOr["ShortCircuitOr<br/>(1, 45)"] 
    ConditionalTemplates --> IfThen["IfThen<br/>(1, 41)"]
    ConditionalTemplates --> IfElse["IfElse<br/>(1, 40)"]
    ConditionalTemplates --> IfElseLoop["IfElseLoop<br/>(1, 39)"]
    ConditionalTemplates --> Assertion["Assertion<br/>(0, 39)"]
    
    ShortCircuitAnd --> SourceGeneration["Source Code Generation"]
    ShortCircuitOr --> SourceGeneration
    IfThen --> SourceGeneration
    IfElse --> SourceGeneration
    IfElseLoop --> SourceGeneration
    Assertion --> SourceGeneration
```

The lower priority ensures that conditional templates only match after more complex control structures have been processed and simplified.

Sources: [test/Conditional.py:1-326]()

---

# Page: Context Manager and Generator Templates

# Context Manager and Generator Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/control_flow_reconstruction/templates/Generator.py](pylingual/control_flow_reconstruction/templates/Generator.py)
- [pylingual/control_flow_reconstruction/templates/With.py](pylingual/control_flow_reconstruction/templates/With.py)
- [test/Generator.py](test/Generator.py)
- [test/With.py](test/With.py)

</details>



This page documents the template system for reconstructing Python context managers (`with` statements) and generator/async constructs from bytecode. These templates handle version-specific bytecode patterns for `with` statements across Python 3.6-3.11 and async/await/generator patterns in Python 3.12+.

For the underlying template definition language and matching system, see [Template System Architecture](#3.6). For exception handling that may interact with context managers, see [Exception Handling Templates](#3.1).

## Context Manager Templates

Context manager templates reconstruct `with` statements from bytecode, handling the complex cleanup logic that Python generates for proper resource management. These templates are version-specific due to significant changes in Python's bytecode generation for `with` statements.

### Template Hierarchy

Context manager templates operate at priority level 19.97 in the template matching system, positioned between loop templates and conditional templates in the processing order.

```mermaid
graph TD
    subgraph "With Template Hierarchy"
        With3_11["With3_11<br/>Python 3.11+"]
        With3_9["With3_9<br/>Python 3.9-3.10"]
        With3_6["With3_6<br/>Python 3.6-3.8"]
        
        WithCleanup3_11["WithCleanup3_11<br/>Exception cleanup"]
        WithCleanup3_9["WithCleanup3_9<br/>Exception cleanup"]
    end
    
    subgraph "Template Components"
        setup_with["setup_with<br/>Context entry"]
        with_body["with_body<br/>User code block"]
        normal_cleanup["normal_cleanup<br/>Normal exit path"]
        exc_cleanup["exc_cleanup<br/>Exception exit path"]
    end
    
    With3_11 --> setup_with
    With3_11 --> with_body
    With3_11 --> normal_cleanup
    With3_11 --> exc_cleanup
    
    With3_9 --> setup_with
    With3_9 --> with_body
    With3_9 --> exc_cleanup
    
    With3_6 --> setup_with
    With3_6 --> with_body
    
    exc_cleanup --> WithCleanup3_11
    exc_cleanup --> WithCleanup3_9
```

Sources: [pylingual/control_flow_reconstruction/templates/With.py:1-100]()

### Python 3.11+ Implementation

The `With3_11` template handles the most recent bytecode pattern, which includes explicit exception cleanup logic through the `WithCleanup3_11` subtemplate.

**Template Structure:**
- `setup_with`: Context manager setup and entry
- `with_body`: User code executed within the context
- `normal_cleanup`: Normal exit path when no exceptions occur
- `exc_cleanup`: Exception handling path using `WithCleanup3_11`

**Key Features:**
- Uses `PUSH_EXC_INFO` and `WITH_EXCEPT_START` instructions for exception detection
- Employs `COPY`, `POP_EXCEPT`, `RERAISE` instruction sequences in cleanup
- Handles both normal and exceptional exit paths

Sources: [pylingual/control_flow_reconstruction/templates/With.py:24-44](), [pylingual/control_flow_reconstruction/templates/With.py:5-22]()

### Python 3.9-3.10 Implementation

The `With3_9` template represents an intermediate bytecode generation approach, with simpler exception handling than 3.11+.

**Differences from 3.11:**
- Uses `WithCleanup3_9` subtemplate for exception handling
- Simpler exception cleanup with `WITH_EXCEPT_START` and `RERAISE` patterns
- No separate normal cleanup path in template output

Sources: [pylingual/control_flow_reconstruction/templates/With.py:63-81](), [pylingual/control_flow_reconstruction/templates/With.py:46-61]()

### Python 3.6-3.8 Implementation

The `With3_6` template handles the earliest supported Python versions, which used a different approach for context manager implementation.

**Legacy Features:**
- Excludes `SETUP_FINALLY` and `SETUP_EXCEPT` instructions from setup detection
- Includes intermediate `buffer_block` for bytecode buffering
- Simplified output with only setup and body sections

Sources: [pylingual/control_flow_reconstruction/templates/With.py:83-100]()

## Generator Templates

Generator templates handle async/await constructs and generator functions introduced in Python 3.12+. These templates reconstruct the complex bytecode patterns generated for coroutines and async generators.

### Async/Await Templates

```mermaid
graph TD
    subgraph "Generator Templates"
        Await3_12["Await3_12<br/>Basic await expression"]
        AwaitWith3_12["AwaitWith3_12<br/>Await within context manager"]
        Generator3_12["Generator3_12<br/>Generator function wrapper"]
    end
    
    subgraph "Bytecode Instructions"
        SEND["SEND<br/>Coroutine communication"]
        YIELD_VALUE["YIELD_VALUE<br/>Yield point"]
        JUMP_BACK["JUMP_BACKWARD_NO_INTERRUPT<br/>Generator loop"]
        CLEANUP_THROW["CLEANUP_THROW<br/>Exception handling"]
    end
    
    subgraph "Control Flow"
        awaited["awaited<br/>Expression being awaited"]
        gen_cleanup["gen_cleanup<br/>Generator cleanup"]
        tail["tail<br/>Exit point"]
    end
    
    Await3_12 --> SEND
    Await3_12 --> YIELD_VALUE
    Await3_12 --> JUMP_BACK
    Await3_12 --> CLEANUP_THROW
    
    SEND --> awaited
    YIELD_VALUE --> gen_cleanup
    JUMP_BACK --> tail
```

Sources: [pylingual/control_flow_reconstruction/templates/Generator.py:1-55]()

### Await3_12 Template

The `Await3_12` template reconstructs basic `await` expressions, handling the coroutine suspension and resumption mechanism.

**Instruction Flow:**
1. `awaited`: The expression being awaited
2. `SEND`: Coroutine communication instruction
3. `YIELD_VALUE`: Suspension point in the coroutine
4. `JUMP_BACKWARD_NO_INTERRUPT`: Loop back for continued execution
5. `CLEANUP_THROW`: Exception handling during await

**Edge Conditions:**
- No back edges allowed for the awaited expression
- Multiple in-degree requirements for `SEND` instruction
- Exception edges leading to `gen_cleanup`

Sources: [pylingual/control_flow_reconstruction/templates/Generator.py:5-21]()

### AwaitWith3_12 Template

The `AwaitWith3_12` template handles await expressions specifically within context managers, providing a simplified pattern without full generator cleanup.

**Simplified Pattern:**
- Focuses on `SEND`, `YIELD_VALUE`, and `JUMP_BACKWARD_NO_INTERRUPT` sequence
- Direct connection to `CLEANUP_THROW` for exception handling
- Defers source generation to the awaited expression

Sources: [pylingual/control_flow_reconstruction/templates/Generator.py:23-36]()

### Generator3_12 Template

The `Generator3_12` template wraps generator functions, handling the overall generator lifecycle from entry to completion.

**Components:**
- `entry`: Generator initialization with `RETURN_GENERATOR`
- `body`: Main generator body with exception and meta edges
- `gen_cleanup`: Generator cleanup using `CALL_INTRINSIC_1` and `RERAISE`
- `end`: Meta-template termination point

Sources: [pylingual/control_flow_reconstruction/templates/Generator.py:38-55]()

## Version Compatibility Matrix

The template system supports different Python versions through version-specific template registration:

| Template | Python Versions | Registration | Key Features |
|----------|----------------|--------------|--------------|
| `With3_11` | 3.11+ | `@register_template(0, 10, *versions_from(3, 11))` | Full cleanup handling |
| `With3_9` | 3.9, 3.10 | `@register_template(0, 10, (3, 9), (3, 10))` | Intermediate cleanup |
| `With3_6` | 3.6, 3.7, 3.8 | `@register_template(0, 10, (3, 6), (3, 7), (3, 8))` | Legacy pattern |
| `Await3_12` | All versions | `@register_template(0, 0)` | Async/await support |
| `Generator3_12` | All versions | `@register_template(0, 0)` | Generator wrapper |

Sources: [pylingual/control_flow_reconstruction/templates/With.py:24](), [pylingual/control_flow_reconstruction/templates/With.py:63](), [pylingual/control_flow_reconstruction/templates/With.py:83](), [pylingual/control_flow_reconstruction/templates/Generator.py:5](), [pylingual/control_flow_reconstruction/templates/Generator.py:38]()

## Template Matching Process

Context manager and generator templates use the standard template matching infrastructure with specific edge kind mappings:

### With Template Matching

```mermaid
flowchart TD
    subgraph "Matching Process"
        try_match["make_try_match<br/>EdgeKind.Fall mapping"]
        node_match["Node pattern matching<br/>Instruction conditions"]
        subtemplate["Subtemplate matching<br/>WithCleanup patterns"]
        source_gen["Source generation<br/>@to_indented_source"]
    end
    
    subgraph "Edge Categories"
        fall_edge["EdgeKind.Fall<br/>Normal flow"]
        exc_edge["EdgeKind.Exception<br/>Exception flow"]
    end
    
    subgraph "Node Conditions"
        starting_inst["starting_instructions<br/>Pattern matching"]
        exact_inst["exact_instructions<br/>Precise matching"]
        without_inst["without_top_level_instructions<br/>Exclusion matching"]
    end
    
    try_match --> node_match
    node_match --> starting_inst
    node_match --> exact_inst
    node_match --> without_inst
    node_match --> subtemplate
    subtemplate --> source_gen
    
    fall_edge --> try_match
    exc_edge --> try_match
```

Sources: [pylingual/control_flow_reconstruction/templates/With.py:15](), [pylingual/control_flow_reconstruction/templates/With.py:34](), [pylingual/control_flow_reconstruction/templates/Generator.py:18]()

### Source Code Generation

Templates generate indented Python source through the `@to_indented_source` decorator, with some templates using `defer_source_to` for delegation:

**With Statement Output:**
```python
# With3_11 generates:
{setup_with}
    {with_body}
{normal_cleanup}
{exc_cleanup}
```

**Generator Output:**
```python
# Generator3_12 generates:
{entry}
{body}
```

Sources: [pylingual/control_flow_reconstruction/templates/With.py:36-43](), [pylingual/control_flow_reconstruction/templates/Generator.py:49-54](), [pylingual/control_flow_reconstruction/templates/Generator.py:20]()

---

# Page: Template System Architecture

# Template System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/control_flow_reconstruction/utils.py](pylingual/control_flow_reconstruction/utils.py)

</details>



This document describes the core template definition language and matching system that enables PyLingual's control flow reconstruction. The template system provides a declarative way to define patterns in control flow graphs and automatically transform them into higher-level constructs.

For information about specific template implementations (exception handling, loops, etc.), see the individual template pages ([3.1](#3.1), [3.2](#3.2), [3.3](#3.3), [3.4](#3.4), [3.5](#3.5)). For details about the CFG infrastructure that templates operate on, see [4.1](#4.1).

## Template Definition Language

The template system centers around three core components: `T()` for templates, `N` for nodes, and `E` for edges. This creates a domain-specific language for describing control flow patterns.

### Template Creation with T()

The `T()` function creates `Template` objects that define complete control flow patterns:

```python
template = T("entry",
    entry=N("succ1", "succ2"),
    succ1=N.tail(),
    succ2=N("exit"),
    exit=N.tail()
)
```

The first parameter specifies the root node, and subsequent keyword arguments define the nodes and their relationships. If no root is specified, the first node becomes the root.

### Node Templates with N

#### Basic Node Definition

The `N` class provides a fluent interface for defining node patterns with edge constraints and conditions:

```mermaid
graph TB
    subgraph "N Class Builder Pattern"
        N_init["N(*edges)"]
        N_cond["with_cond()"]
        N_type["of_type()"]
        N_deg["with_in_deg()"]
        N_opt["optional()"]
        N_sub["of_subtemplate()"]
        N_build["_build()"]
    end
    
    subgraph "Edge Modifiers"
        N_inv["__invert__() (~)"]
        N_pos["__pos__() (+)"]
        N_tail["tail()"]
    end
    
    subgraph "NodeMatcher Types"
        NodeTemplate["NodeTemplate"]
        ConditionalNodeMatcher["ConditionalNodeMatcher"]
        OptionalNodeMatcher["OptionalNodeMatcher"]
        SubtemplateNodeMatcher["SubtemplateNodeMatcher"]
        AnyNodeMatcher["AnyNodeMatcher"]
    end
    
    N_init --> N_cond
    N_cond --> N_type
    N_type --> N_deg
    N_deg --> N_opt
    N_opt --> N_sub
    N_sub --> N_build
    
    N_inv --> N_init
    N_pos --> N_init
    N_tail --> N_init
    
    N_build --> NodeTemplate
    N_build --> ConditionalNodeMatcher
    N_build --> OptionalNodeMatcher
    N_build --> SubtemplateNodeMatcher
    N_build --> AnyNodeMatcher
```

Sources: [pylingual/control_flow_reconstruction/utils.py:190-306]()

#### Edge Specifications

Nodes can specify outgoing edges using positional arguments that map to the four edge categories:

| Position | Category | Description |
|----------|----------|-------------|
| 0 | Natural | Normal execution flow |
| 1 | Conditional | Branch conditions (True/False) |
| 2 | Exception | Exception handling flow |
| 3 | Meta | End-of-function flow |

Special edge modifiers include:
- `"node?"` - Optional edge (may or may not exist)
- `"node."` - Exitable edge (can exit to function end)
- `"node^"` - Raising edge (propagates exceptions up)

#### Exception Flow Modifiers

The `N` class provides special operators for exception handling:
- `~N(...)` - Node connected to outer exception handler
- `+N(...)` - Node that raises exceptions out of the codeobject

### Edge Templates with E

The `E` class provides convenience functions for creating edge matchers:

```python
# Direct edge specification
E.nat("successor")    # Natural edge to "successor"
E.cond("branch")      # Conditional edge to "branch" 
E.exc("handler")      # Exception edge to "handler"
E.meta("end")         # Meta edge to "end"

# Edge modifier parsing
E._("node?")          # Optional edge
E._("node.")          # Exitable edge
E._("node^")          # Raising edge
```

Sources: [pylingual/control_flow_reconstruction/utils.py:346-378]()

## Node Matching System

### Condition Functions

The template system provides numerous condition functions for matching nodes based on their properties:

#### Instruction-Based Conditions

```mermaid
graph LR
    subgraph "Instruction Matchers"
        exact_instructions["exact_instructions(*opnames)"]
        starting_instructions["starting_instructions(*opnames)"]
        ending_instructions["ending_instructions(*opnames)"]
        with_instructions["with_instructions(*opnames)"]
        without_instructions["without_instructions(*opnames)"]
        has_instval["has_instval(opname, argval)"]
    end
    
    subgraph "Top-Level Instruction Matchers"
        with_top_level["with_top_level_instructions(*opnames)"]
        without_top_level["without_top_level_instructions(*opnames)"]
    end
    
    subgraph "Node Properties"
        has_in_degree["has_in_degree(n)"]
        has_type["has_type(*types)"]
        no_back_edges["no_back_edges()"]
        has_some_lines["has_some_lines()"]
        has_no_lines["has_no_lines()"]
    end
```

Sources: [pylingual/control_flow_reconstruction/utils.py:43-161]()

#### Structural Conditions

The system includes conditions for checking graph structure:
- `has_in_degree(n)` - Node has exactly n predecessors
- `no_back_edges` - Node has no backward edges (prevents infinite loops)
- `has_incoming_edge_of_categories(*categories)` - Node has incoming edges of specified types

#### Type and Content Conditions

- `has_type(*template_types)` - Node is instance of specified template types
- `exact_instructions(*opnames)` - Node contains exactly the specified instructions
- `has_instval(opname, argval)` - Node contains instruction with specific opcode and argument

### NodeMatcher Hierarchy

The template system uses a decorator pattern for node matching:

```mermaid
graph TB
    subgraph "NodeMatcher Hierarchy"
        NodeMatcher["NodeMatcher (abstract)"]
        NodeTemplate["NodeTemplate (base)"]
        ConditionalNodeMatcher["ConditionalNodeMatcher"]
        OptionalNodeMatcher["OptionalNodeMatcher"]
        SubtemplateNodeMatcher["SubtemplateNodeMatcher"]
        AnyNodeMatcher["AnyNodeMatcher"]
    end
    
    NodeMatcher --> NodeTemplate
    NodeMatcher --> ConditionalNodeMatcher
    NodeMatcher --> OptionalNodeMatcher
    NodeMatcher --> SubtemplateNodeMatcher
    NodeMatcher --> AnyNodeMatcher
    
    ConditionalNodeMatcher --> NodeTemplate
    OptionalNodeMatcher --> ConditionalNodeMatcher
    SubtemplateNodeMatcher --> OptionalNodeMatcher
```

Each wrapper adds specific matching behavior:
- `ConditionalNodeMatcher` - Adds condition checking
- `OptionalNodeMatcher` - Makes matching optional
- `SubtemplateNodeMatcher` - Attempts subtemplate matching first
- `AnyNodeMatcher` - Matches any of several alternatives

Sources: [pylingual/control_flow_reconstruction/utils.py:286-305]()

## Template Processing Pipeline

### Template Registration and Matching

Templates are processed through a standardized pipeline:

```mermaid
flowchart TD
    A["ControlFlowTemplate.try_match()"] --> B["Template.try_match()"]
    B --> C["NodeMatcher.try_match()"]
    C --> D{"Match Success?"}
    D -->|Yes| E["condense_mapping()"]
    D -->|No| F["Return None"]
    E --> G["Graph Transformation"]
    G --> H["Create New Template Instance"]
    
    subgraph "condense_mapping Process"
        I["Collect In/Out Edges"]
        J["Remove Matched Nodes"]
        K["Add New Template Node"]
        L["Connect Edges"]
        M["CFG.iterate()"]
    end
    
    E --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> H
```

Sources: [pylingual/control_flow_reconstruction/utils.py:422-444](), [pylingual/control_flow_reconstruction/utils.py:446-463]()

### Template Method Generation

The `make_try_match()` function generates standardized `try_match` methods:

```python
@make_try_match(
    out_edges={
        EdgeKind.Natural: "successor",
        EdgeKind.Exception: "handler"
    },
    "matched_node1", "matched_node2"
)
class MyTemplate(ControlFlowTemplate):
    template = T("root", ...)
```

This decorator:
1. Attempts template matching
2. Collects specified output edges
3. Condenses matched nodes into a single template instance
4. Maintains proper CFG connectivity

Sources: [pylingual/control_flow_reconstruction/utils.py:446-463]()

## Graph Transformation Utilities

### Node Removal and Condensation

The `condense_mapping()` function is the core graph transformation utility:

| Parameter | Purpose |
|-----------|---------|
| `cls` | Template class to instantiate |
| `cfg` | Control flow graph to modify |
| `mapping` | Node name to template instance mapping |
| `nodes` | Node names to remove from graph |
| `in_edges` | Custom incoming edge specification |
| `out_edges` | Custom outgoing edge specification |
| `out_filter` | Edge categories to filter from output |

The function:
1. Creates new template instance from mapping
2. Collects incoming/outgoing edges from matched region
3. Removes matched nodes from CFG
4. Adds new template node with proper connectivity
5. Triggers CFG iteration to continue processing

### Edge Management

The system automatically handles complex edge scenarios:
- **Exception edges** - Automatically connects to outer exception handlers
- **Meta edges** - Ensures proper function termination
- **Edge filtering** - Removes unwanted edge categories from outputs
- **Edge inheritance** - Preserves original edge properties during transformation

Sources: [pylingual/control_flow_reconstruction/utils.py:422-444]()

## Development and Debugging Tools

### Template Debugging Hooks

The system provides sophisticated debugging capabilities for template development:

```python
@hook_template(offset=42, i=5, name="my_function")
class DebugTemplate(ControlFlowTemplate):
    # Breaks when matching nodes at offset 42, iteration 5, in "my_function"
    pass

@hook_node("problem_node", offset=100)
class AnotherTemplate(ControlFlowTemplate):
    # Breaks when matching specific node at offset 100
    pass
```

### Failure Recovery

The `revert_on_fail()` decorator ensures CFG consistency:

```python
@revert_on_fail
def try_match(cls, cfg, node):
    # If this method fails, the CFG is restored to its pre-call state
    pass
```

This prevents partial template matches from corrupting the CFG during complex transformations.

### Version Compatibility

The template system includes utilities for handling Python version differences:

```python
# Get version ranges for template applicability
versions_above(3, 8)    # Python 3.9+
versions_from(3, 6)     # Python 3.6+
versions_until(3, 10)   # Python 3.6-3.10
versions_except((3, 7), (3, 8))  # All except 3.7 and 3.8
```

Sources: [pylingual/control_flow_reconstruction/utils.py:509-551]()

## Source Code Generation

### Template-to-Source Pipeline

Templates include source generation capabilities through the `to_indented_source()` decorator:

```python
@to_indented_source
def to_indented_source():
    """
    if {condition}:
        {body}
    else:
        {else_body}
    """
```

This decorator:
1. Parses the docstring template
2. Identifies placeholder regions `{name}`
3. Creates callable that substitutes template members
4. Handles conditional inclusion with `{name?alternative}`
5. Manages proper indentation (4-space increments)

### Source Context Integration

The template system integrates with the broader source reconstruction through `SourceContext`:
- Templates defer to child template source generation
- Proper indentation is maintained across nested constructs
- Line number information is preserved when available

Sources: [pylingual/control_flow_reconstruction/utils.py:384-420]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pylingual/control_flow_reconstruction/cfg.py](pylingual/control_flow_reconstruction/cfg.py)
- [pylingual/control_flow_reconstruction/templates/CDG.py](pylingual/control_flow_reconstruction/templates/CDG.py)
- [pylingual/editable_bytecode/Instruction.py](pylingual/editable_bytecode/Instruction.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the fundamental data structures and utilities that support PyLingual's decompilation process. The core infrastructure provides three essential components: control flow graph representation and analysis, editable bytecode abstractions, and source code reconstruction capabilities.

For information about the template matching system that operates on these structures, see [Template System Architecture](#3.6). For details about the ML models that process bytecode, see [Machine Learning Components](#5).

## Overview

The core infrastructure forms the foundation upon which PyLingual's control flow reconstruction operates. It consists of three interconnected systems:

- **Control Flow Graphs (CFG)**: Graph-based representation of program execution flow with domination analysis and visualization capabilities
- **Bytecode Representation**: Object-oriented abstractions for manipulating and analyzing Python bytecode instructions
- **Source Code Reconstruction**: Utilities for converting control flow templates back into formatted Python source code

These components work together to transform raw bytecode into analyzable graph structures, enable template-based pattern matching, and generate human-readable source code output.

## Core Infrastructure Architecture

```mermaid
graph TB
    subgraph "Bytecode Layer"
        EB["EditableBytecode"]
        INST["Inst"]
        PYCODE["CodeObject"]
    end
    
    subgraph "Graph Layer" 
        CFG_CLASS["CFG"]
        NX["NetworkX.DiGraph"]
        META["MetaTemplate"]
        INSTTEMPLATE["InstTemplate"]
    end
    
    subgraph "Analysis Layer"
        DOM["Dominator Analysis"]
        VIZ["Graph Visualization"]
        CDG_CLASS["CDG Fallback"]
    end
    
    subgraph "Template Layer"
        CFT["ControlFlowTemplate"]
        MATCHER["Template Matching"]
        SOURCE["Source Generation"]
    end
    
    PYCODE --> EB
    EB --> INST
    INST --> INSTTEMPLATE
    
    CFG_CLASS --> NX
    CFG_CLASS --> META
    INSTTEMPLATE --> CFG_CLASS
    
    CFG_CLASS --> DOM
    CFG_CLASS --> VIZ
    CFG_CLASS --> CDG_CLASS
    
    CFT --> MATCHER
    CFG_CLASS --> CFT
    CFT --> SOURCE
    
    style CFG_CLASS fill:#f9f9f9
    style INST fill:#f9f9f9
    style CFT fill:#f9f9f9
```

Sources: [pylingual/control_flow_reconstruction/cfg.py:21-196](), [pylingual/editable_bytecode/Instruction.py:13-267](), [pylingual/control_flow_reconstruction/templates/CDG.py:15-52]()

## Component Integration Flow

```mermaid
flowchart TD
    BYTECODE["Python Bytecode"] --> PARSE["PYCFile Parsing"]
    PARSE --> EB_CREATE["EditableBytecode.from_code"]
    EB_CREATE --> INST_CREATE["Inst Objects"]
    
    subgraph "CFG Construction"
        INST_CREATE --> NX_GRAPH["NetworkX Graph"]
        NX_GRAPH --> CFG_FROM["CFG.from_graph"]
        CFG_FROM --> INST_MATCH["InstTemplate.match_all"]
        INST_MATCH --> BLOCK_MATCH["BlockTemplate.match_all"]
        BLOCK_MATCH --> CFG_READY["CFG Ready"]
    end
    
    subgraph "Template Processing"
        CFG_READY --> TEMPLATE_ITER["Template Iteration"]
        TEMPLATE_ITER --> TRY_MATCH["template.try_match"]
        TRY_MATCH --> TRANSFORM["Graph Transformation"]
        TRANSFORM --> CHECK_SINGLE{"Single Node?"}
        CHECK_SINGLE -->|No| TEMPLATE_ITER
        CHECK_SINGLE -->|Yes| CDG_CHECK{"CDG Fallback?"}
        CDG_CHECK -->|Yes| CDG_APPLY["CDG.try_match"]
        CDG_CHECK -->|No| SOURCE_GEN["Source Generation"]
        CDG_APPLY --> SOURCE_GEN
    end
    
    SOURCE_GEN --> FINAL["Python Source Code"]
    
    style CFG_FROM fill:#e8f4fd
    style TRY_MATCH fill:#e8f4fd
    style CDG_APPLY fill:#fff2cc
```

Sources: [pylingual/control_flow_reconstruction/cfg.py:38-62](), [pylingual/control_flow_reconstruction/cfg.py:64-68](), [pylingual/control_flow_reconstruction/templates/CDG.py:23-36]()

## Class Relationship Diagram

```mermaid
classDiagram
    class CFG {
        +DiGraph_CFT
        +bytecode: EditableBytecode
        +start: ControlFlowTemplate  
        +end: ControlFlowTemplate
        +from_graph(cfg, bytecode) CFG
        +iterate() void
        +visualize() void
        +cdg() CFG
        +dominates(node_a, node_b) bool
    }
    
    class Inst {
        +bytecode: EditableBytecode
        +opname: str
        +opcode: int
        +offset: int
        +target: Inst
        +is_jump: bool
        +is_cond_jump: bool
        +next_instructions: list
        +get_stack_effect() int
    }
    
    class EditableBytecode {
        +instructions: list[Inst]
        +codeobj: CodeObject
        +get_offset(inst) int
        +exception_table: dict
    }
    
    class ControlFlowTemplate {
        <<abstract>>
        +try_match(cfg, node) ControlFlowTemplate
        +to_indented_source(source) list
        +get_instructions() list
        +offset: int
    }
    
    class MetaTemplate {
        +name: str
        +codeobj: CodeObject
        +_pos: list
    }
    
    class CDG {
        +cdg: CFG
        +start: ControlFlowTemplate
        +try_match(cfg, node) ControlFlowTemplate
        +to_indented_source(source) list
    }
    
    CFG --> EditableBytecode : contains
    CFG --> ControlFlowTemplate : start/end
    EditableBytecode --> Inst : contains
    Inst --> EditableBytecode : references
    CFG --|> "NetworkX.DiGraph" : extends
    MetaTemplate --|> ControlFlowTemplate : extends
    CDG --|> ControlFlowTemplate : extends
    
    style CFG fill:#f0f8ff
    style Inst fill:#f0f8ff  
    style ControlFlowTemplate fill:#f0f8ff
```

Sources: [pylingual/control_flow_reconstruction/cfg.py:21-28](), [pylingual/editable_bytecode/Instruction.py:16-48](), [pylingual/control_flow_reconstruction/templates/CDG.py:15-20]()

## Key Data Structures

### CFG Class Properties

| Property | Type | Purpose |
|----------|------|---------|
| `bytecode` | `EditableBytecode` | Source bytecode being analyzed |
| `start` | `ControlFlowTemplate` | Entry point meta-template |
| `end` | `ControlFlowTemplate` | Exit point meta-template |
| `iteration_graphs` | `list[list[str]]` | Visualization state tracking |
| `i` | `int` | Current iteration counter |

Sources: [pylingual/control_flow_reconstruction/cfg.py:22-28]()

### Inst Class Core Properties

| Property | Type | Purpose |
|----------|------|---------|
| `opname` | `str` | Bytecode operation name |
| `opcode` | `int` | Numeric operation code |
| `offset` | `int` | Bytecode position (calculated) |
| `target` | `Inst` | Jump target instruction |
| `is_jump` | `bool` | Whether instruction is a jump |
| `next_instructions` | `list[Inst]` | Possible successor instructions |

Sources: [pylingual/editable_bytecode/Instruction.py:35-47](), [pylingual/editable_bytecode/Instruction.py:62-63](), [pylingual/editable_bytecode/Instruction.py:70-71](), [pylingual/editable_bytecode/Instruction.py:145-158]()

## Graph Analysis Capabilities

The CFG class provides several analysis methods essential for control flow reconstruction:

### Domination Analysis
- `_create_dominator_tree()`: Builds dominator tree using NetworkX algorithms
- `dominates(node_a, node_b)`: Checks if node_a dominates node_b
- `is_loop_header(node)`: Identifies loop headers via back-edge detection

### Graph Traversal
- `ordered_iter()`: DFS post-order traversal respecting dominance
- `dfs_labeled_edges_no_loop()`: Custom DFS that avoids infinite loops in irreducible graphs

### Fallback Mechanisms
- `cdg()`: Generates Control Dependence Graph for irreducible control flow
- CDG template provides last-resort decompilation when pattern matching fails

Sources: [pylingual/control_flow_reconstruction/cfg.py:75-86](), [pylingual/control_flow_reconstruction/cfg.py:150-157](), [pylingual/control_flow_reconstruction/cfg.py:184-195](), [pylingual/control_flow_reconstruction/templates/CDG.py:23-36]()

## Instruction Classification System

The `Inst` class provides a comprehensive classification system for bytecode instructions:

### Jump Classification
```python
# Conditional jumps
is_cond_jump: bool  # POP_JUMP_IF_*, FOR_ITER, SETUP_*, etc.

# Unconditional jumps  
is_uncond_jump: bool  # JUMP_FORWARD, JUMP_BACKWARD

# Jump types
is_abs_jump: bool   # Absolute target address
is_rel_jump: bool   # Relative offset
```

### Control Flow Properties
```python
next_instructions: list[Inst]        # Includes exception handlers
next_instructions_basic: list[Inst]  # Ignores exception flow
get_stack_effect(jump=True): int     # Stack depth change
```

Sources: [pylingual/editable_bytecode/Instruction.py:70-123](), [pylingual/editable_bytecode/Instruction.py:145-177](), [pylingual/editable_bytecode/Instruction.py:208-210]()

## Integration with Template System

The core infrastructure integrates tightly with PyLingual's template matching system:

1. **Graph Construction**: `CFG.from_graph()` converts NetworkX graphs to CFG instances with proper metadata
2. **Template Iteration**: `CFG.iterate()` drives the template matching process  
3. **Graph Transformation**: Templates modify the CFG structure during pattern matching
4. **Fallback Handling**: CDG template provides graceful degradation for complex control flow

The template system operates directly on CFG nodes and uses `Inst` properties for pattern recognition, while source reconstruction converts the final template structure back to Python code.

Sources: [pylingual/control_flow_reconstruction/cfg.py:38-62](), [pylingual/control_flow_reconstruction/cfg.py:64-68](), [pylingual/control_flow_reconstruction/templates/CDG.py:14-52]()

---

# Page: Control Flow Graphs

# Control Flow Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/control_flow_reconstruction/cfg.py](pylingual/control_flow_reconstruction/cfg.py)
- [pylingual/control_flow_reconstruction/templates/CDG.py](pylingual/control_flow_reconstruction/templates/CDG.py)

</details>



This document covers the `CFG` class and graph analysis infrastructure that represents program execution flow in PyLingual. The CFG serves as the foundational data structure for control flow reconstruction, providing graph-based representation of bytecode execution paths and supporting analysis operations like dominator computation and loop detection.

For information about the template matching system that operates on CFGs, see [Control Flow Reconstruction](#3). For details about bytecode representation within CFG nodes, see [Bytecode Representation](#4.2).

## CFG Class Architecture

The `CFG` class extends NetworkX's `DiGraph` to represent control flow with specialized metadata and analysis capabilities. Each node represents a control flow template, and edges represent execution flow between code segments.

### CFG Class Structure

```mermaid
classDiagram
    class CFG {
        +DiGraph~ControlFlowTemplate~
        +bytecode: EditableBytecode
        +start: MetaTemplate
        +end: MetaTemplate
        +iteration_graphs: list
        +run: int
        +i: int
        +from_graph(cfg, bytecode) CFG
        +iterate()
        +visualize()
        +cdg() CFG
        +dominates(node_a, node_b) bool
        +is_loop_header(node) bool
        +ordered_iter()
        +node_by_offset(offset) ControlFlowTemplate
    }
    
    class MetaTemplate {
        +name: str
        +codeobj: CodeType
        +offset: int
    }
    
    class ControlFlowTemplate {
        <<abstract>>
        +get_instructions()
        +to_indented_source()
        +offset: int
    }
    
    class EditableBytecode {
        +codeobj: CodeType
        +name: str
        +version: tuple
    }
    
    CFG *-- MetaTemplate : start/end
    CFG *-- EditableBytecode : bytecode
    CFG o-- ControlFlowTemplate : nodes
    
    MetaTemplate --|> ControlFlowTemplate
```

**Sources:** [pylingual/control_flow_reconstruction/cfg.py:21-28]()

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `bytecode` | `EditableBytecode` | Source bytecode being analyzed |
| `start` | `MetaTemplate` | Virtual entry node for the graph |
| `end` | `MetaTemplate` | Virtual exit node for the graph |
| `iteration_graphs` | `list` | Visualization data for debugging |
| `run` | `int` | Current execution run counter |
| `i` | `int` | Current iteration counter |

**Sources:** [pylingual/control_flow_reconstruction/cfg.py:22-27]()

## Graph Construction

CFGs are constructed from NetworkX DiGraphs using the `from_graph` static method, which transforms raw bytecode control flow into a template-based representation.

### Construction Process

```mermaid
flowchart TD
    A["nx.DiGraph"] --> B["CFG.from_graph()"]
    B --> C["Create MetaTemplate start/end nodes"]
    C --> D["InstTemplate.match_all()"]
    D --> E["Convert edge types to EdgeKind"]
    E --> F["Add start/end connections"]
    F --> G["BlockTemplate.match_all()"]
    G --> H{iterate=True?}
    H -->|Yes| I["self.iterate()"]
    H -->|No| J["CFG Ready"]
    I --> J
    
    subgraph "Template Matching"
        D --> K["Match bytecode instructions to templates"]
        G --> L["Group sequential instructions into blocks"]
    end
```

**Sources:** [pylingual/control_flow_reconstruction/cfg.py:38-62]()

The construction process includes:

1. **Node Initialization**: Creates `MetaTemplate` start and end nodes
2. **Instruction Matching**: Converts bytecode instructions to `InstTemplate` nodes
3. **Edge Conversion**: Transforms edge types to `EdgeKind` enums
4. **Meta Connections**: Links start node to entry point and exit nodes to end
5. **Block Formation**: Groups sequential instructions using `BlockTemplate`

**Sources:** [pylingual/control_flow_reconstruction/cfg.py:43-58]()

## Graph Analysis

The CFG provides several analysis methods for understanding control flow structure, particularly for identifying loops and computing dominance relationships.

### Dominator Analysis

```mermaid
graph TD
    A["_create_dominator_tree()"] --> B["nx.immediate_dominators()"]
    B --> C["self._dt: Dominator Tree"]
    C --> D["nx.transitive_closure_dag()"]
    D --> E["self._dr: Dominance Relations"]
    
    F["dominates(node_a, node_b)"] --> G{"node_a == node_b"}
    G -->|Yes| H["True"]
    G -->|No| I["self._dr.has_edge(node_a, node_b)"]
    I --> J["Boolean Result"]
```

**Sources:** [pylingual/control_flow_reconstruction/cfg.py:150-157]()

### Loop Detection

The `is_loop_header` method identifies loop headers by detecting back edges in the control flow graph:

```python
def is_loop_header(self, node):
    for predecessor in self.predecessors(node):
        if self.dominates(node, predecessor):
            return True
    return False
```

A node is a loop header if any of its predecessors are dominated by it, indicating a back edge.

**Sources:** [pylingual/control_flow_reconstruction/cfg.py:79-85]()

### Traversal Methods

| Method | Purpose | Key Features |
|--------|---------|-------------|
| `ordered_iter()` | DFS post-order traversal | Uses dominator tree ordering |
| `dfs_labeled_edges_no_loop()` | Loop-aware edge traversal | Avoids back edges, respects dependencies |

**Sources:** [pylingual/control_flow_reconstruction/cfg.py:75-127]()

## Visualization System

The CFG includes a comprehensive visualization system for debugging and analysis, generating GraphViz DOT files with positioned nodes and colored edges.

### Visualization Architecture

```mermaid
flowchart LR
    A["CFG.enable_graphing()"] --> B["Set visualization methods"]
    B --> C["Configure output path/format"]
    
    D["visualize()"] --> E["_visualize()"]
    E --> F["Generate node labels"]
    F --> G["layout_nodes()"]
    G --> H["Create pydot.Dot graph"]
    H --> I["Add positioned nodes/edges"]
    I --> J["Output to file/iteration_graphs"]
    
    K["iteration_graphs"] --> L["Speculation system"]
    L --> M["apply_graphs()"]
    M --> N["Write final graphs"]
```

**Sources:** [pylingual/control_flow_reconstruction/cfg.py:30-36](), [pylingual/control_flow_reconstruction/cfg.py:162-182]()

### Visualization Features

- **Node Positioning**: Uses GraphViz DOT layout with `neato -n` for precise positioning
- **Edge Coloring**: Colors edges by `EdgeKind` type for visual differentiation
- **Iteration Tracking**: Records graph state at each template matching iteration
- **Speculation Support**: Allows rollback of visualization state during failed matches

**Sources:** [pylingual/control_flow_reconstruction/cfg.py:140-146](), [pylingual/control_flow_reconstruction/cfg.py:174-182]()

## Control Dependence Graph Fallback

When template matching fails to reduce the CFG to a single node, PyLingual falls back to Control Dependence Graph (CDG) analysis as a last resort.

### CDG Construction Process

```mermaid
graph TD
    A["CFG.cdg()"] --> B["Compute post-dominator tree"]
    B --> C["Calculate post-dominance relations"]
    C --> D["Identify control dependencies"]
    D --> E["Build CDG with control edges"]
    E --> F["Remove end node"]
    F --> G["Connect orphaned nodes to start"]
    
    subgraph "Control Dependency"
        H["Node A controls Node B"] --> I["Some successors of B are post-dominated by A"]
        I --> J["But not all successors"]
    end
```

**Sources:** [pylingual/control_flow_reconstruction/cfg.py:184-195]()

### CDG Template Fallback

The `CDG` template serves as the ultimate fallback when all other templates fail:

```python
@register_template(101, 0)  # Lowest priority
class CDG(ControlFlowTemplate):
    def try_match(cls, cfg: CFG, node: ControlFlowTemplate):
        # Replaces entire CFG with CDG structure
        # Generates "irreducible cflow" comment
```

This template has the lowest priority (101) and completely restructures the CFG using control dependence relationships when the graph cannot be reduced through normal template matching.

**Sources:** [pylingual/control_flow_reconstruction/templates/CDG.py:14-36]()

### CDG Source Generation

The CDG fallback generates source code using depth-first traversal of the control dependence graph, with indentation based on control nesting depth:

**Sources:** [pylingual/control_flow_reconstruction/templates/CDG.py:43-51]()

---

# Page: Bytecode Representation

# Bytecode Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pylingual/editable_bytecode/EditableBytecode.py](pylingual/editable_bytecode/EditableBytecode.py)
- [pylingual/editable_bytecode/Instruction.py](pylingual/editable_bytecode/Instruction.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers PyLingual's editable bytecode abstraction system, which provides programmatic manipulation of Python bytecode through the `EditableBytecode` and `Inst` classes. This system serves as the foundation for all bytecode analysis and transformation operations within the decompiler.

For information about control flow graph construction from bytecode, see [Control Flow Graphs](#4.1). For details about converting bytecode back to source code, see [Source Code Reconstruction](#4.3).

## Core Components Overview

The bytecode representation system consists of two primary classes that work together to provide a mutable view of Python bytecode:

```mermaid
graph TB
    subgraph "Bytecode Representation System"
        EB["EditableBytecode"]
        INST["Inst"]
        UTILS["Utils Module"]
    end
    
    subgraph "Python Bytecode Objects"
        CODEOBJ["code object"]
        XDIS_BC["xdis.Bytecode"]
        XDIS_INST["xdis.Instruction"]
    end
    
    subgraph "External Systems"
        CFG["Control Flow Graph"]
        DECOMPILER["Decompiler Pipeline"]
        TEMPLATES["Template System"]
    end
    
    CODEOBJ --> EB
    XDIS_BC --> EB
    XDIS_INST --> INST
    
    EB --> INST
    EB --> UTILS
    INST --> EB
    
    EB --> CFG
    EB --> DECOMPILER
    EB --> TEMPLATES
    
    CFG --> EB
    TEMPLATES --> EB
```

**EditableBytecode System Architecture**

Sources: [pylingual/editable_bytecode/EditableBytecode.py:21-880](), [pylingual/editable_bytecode/Instruction.py:13-267]()

## EditableBytecode Class

The `EditableBytecode` class serves as the primary interface for bytecode manipulation, providing an editable wrapper around Python code objects with support for instruction insertion, deletion, and modification.

### Class Structure and Initialization

```mermaid
classDiagram
    class EditableBytecode {
        +codeobj: code
        +opcode: module
        +version: PythonVersion
        +instructions: list[Inst]
        +offsets: dict[int, Inst]
        +child_bytecodes: list[EditableBytecode]
        +exception_table: dict
        +named_exception_table: list
        
        +__init__(codeobj, opcode, version, name_prefix, parent)
        +regenerate()
        +get_by_offset(offset)
        +remove_instructions(to_remove)
        +to_bytecode()
        +to_code()
        +shrink()
    }
    
    class Inst {
        +opname: str
        +opcode: int
        +arg: int
        +argval: Any
        +offset: property
        +is_jump: property
        +target: Inst
        
        +get_stack_effect(jump)
        +next_instructions: property
    }
    
    EditableBytecode *-- Inst : contains
    EditableBytecode --> EditableBytecode : parent/child
```

**EditableBytecode Class Relationships**

The `EditableBytecode` constructor performs several key initialization steps:

| Initialization Step | Purpose | Code Reference |
|-------------------|---------|----------------|
| Parse instructions | Convert `xdis.Bytecode` to `Inst` objects | [EditableBytecode.py:54]() |
| Build offset mapping | Create lookup table for instruction access | [EditableBytecode.py:56]() |
| Resolve jump targets | Set instruction target references | [EditableBytecode.py:57-59]() |
| Process exception table | Parse exception handling information | [EditableBytecode.py:64-65]() |
| Remove low-info instructions | Clean up `RESUME`, `CACHE`, etc. | [EditableBytecode.py:91-92]() |
| Initialize child bytecodes | Process nested code objects recursively | [EditableBytecode.py:102-106]() |

Sources: [pylingual/editable_bytecode/EditableBytecode.py:32-107]()

### Bytecode Manipulation Operations

The `EditableBytecode` class provides several categories of manipulation operations:

```mermaid
graph LR
    subgraph "Instruction Management"
        ADD["add_instruction()"]
        REMOVE["remove_instructions()"]
        REPLACE["__setitem__()"]
    end
    
    subgraph "Jump Target Management"
        CHANGE_TARGETS["_change_jump_targets()"]
        COLLAPSE["collapse_unconditional_jumps()"]
        BAKE_JUMPS["_bake_jumps()"]
    end
    
    subgraph "Optimization Operations"
        SHRINK["shrink()"]
        REMOVE_UNREACHABLE["remove_unreachable_instructions()"]
        REMOVE_USELESS["remove_useless_jumps()"]
    end
    
    subgraph "Serialization"
        TO_BYTECODE["to_bytecode()"]
        TO_CODE["to_code()"]
        REGENERATE["regenerate()"]
    end
    
    ADD --> CHANGE_TARGETS
    REMOVE --> CHANGE_TARGETS
    REPLACE --> CHANGE_TARGETS
    
    SHRINK --> COLLAPSE
    SHRINK --> REMOVE_UNREACHABLE
    SHRINK --> REMOVE_USELESS
    
    TO_BYTECODE --> BAKE_JUMPS
    TO_CODE --> TO_BYTECODE
    BAKE_JUMPS --> REGENERATE
```

**Bytecode Manipulation Operation Flow**

Sources: [pylingual/editable_bytecode/EditableBytecode.py:407-583]()

## Instruction Representation (Inst Class)

The `Inst` class provides an object-oriented wrapper around individual bytecode instructions with enhanced capabilities for control flow analysis.

### Instruction Properties and Methods

```mermaid
graph TB
    subgraph "Core Properties"
        OPNAME["opname: str"]
        OPCODE["opcode: int"]
        ARG["arg: int"]
        ARGVAL["argval: Any"]
    end
    
    subgraph "Control Flow Properties"
        IS_JUMP["is_jump: bool"]
        IS_COND["is_cond_jump: bool"]
        IS_UNCOND["is_uncond_jump: bool"]
        TARGET["target: Inst"]
    end
    
    subgraph "Position Properties"
        OFFSET["offset: int"]
        STARTS_LINE["starts_line: int"]
        IS_TARGET["is_jump_target: bool"]
    end
    
    subgraph "Analysis Methods"
        NEXT_INSTS["next_instructions"]
        STACK_EFFECT["get_stack_effect()"]
        DIS_VIEW["get_dis_view()"]
    end
    
    OPNAME --> IS_JUMP
    OPCODE --> IS_COND
    IS_JUMP --> TARGET
    IS_COND --> NEXT_INSTS
    STACK_EFFECT --> ARG
```

**Instruction Properties and Analysis Capabilities**

### Jump Instruction Classification

The `Inst` class categorizes instructions into different jump types for control flow analysis:

| Jump Type | Property | Instructions Included |
|-----------|----------|----------------------|
| Conditional | `is_cond_jump` | `POP_JUMP_IF_*`, `FOR_ITER`, `JUMP_IF_*` |
| Unconditional | `is_uncond_jump` | `JUMP_FORWARD`, `JUMP_BACKWARD` |
| Absolute | `is_abs_jump` | Instructions with `optype == "jabs"` |
| Relative | `is_rel_jump` | Instructions with `optype == "jrel"` |

Sources: [pylingual/editable_bytecode/Instruction.py:70-123]()

## Bytecode Baking and Serialization

The bytecode representation system supports bidirectional conversion between editable and executable formats through a "baking" process:

```mermaid
sequenceDiagram
    participant EB as EditableBytecode
    participant BAKE as _bake_jumps()
    participant REGEN as regenerate()
    participant BC as to_bytecode()
    participant CODE as to_code()
    
    EB->>REGEN: Calculate correct offsets
    REGEN->>BAKE: Update jump targets
    BAKE->>BAKE: Add EXTENDED_ARG instructions
    BAKE->>BC: Generate bytecode bytes
    BC->>CODE: Create code object
    CODE->>EB: Return executable code
```

**Bytecode Baking Process**

The baking process handles several complex transformations:

1. **Offset Calculation**: Updates all instruction offsets after modifications [EditableBytecode.py:137-151]()
2. **Jump Target Resolution**: Converts instruction references to numeric offsets [EditableBytecode.py:157-230]()
3. **Extended Argument Injection**: Adds `EXTENDED_ARG` instructions for large arguments [EditableBytecode.py:194-223]()
4. **Bytecode Generation**: Converts instruction list to raw bytecode bytes [EditableBytecode.py:368-377]()

Sources: [pylingual/editable_bytecode/EditableBytecode.py:137-399]()

## Version Compatibility and Exception Handling

The bytecode representation system supports multiple Python versions with version-specific handling:

```mermaid
graph TB
    subgraph "Python 3.6-3.10"
        LNOTAB["co_lnotab line table"]
        OLD_JUMPS["Absolute/relative jump distinction"]
    end
    
    subgraph "Python 3.11+"
        EXCEPTION_TABLE["co_exceptiontable"]
        NAMED_ENTRIES["named_exception_table"]
        NEW_OPCODES["New instruction opcodes"]
    end
    
    subgraph "Python 3.13+"
        MAKE_FUNC["MAKE_FUNCTION argval fixes"]
        SET_FUNC_ATTR["SET_FUNCTION_ATTRIBUTE"]
    end
    
    VERSION_CHECK{"version >= (3,11)"}
    VERSION_CHECK --> EXCEPTION_TABLE
    VERSION_CHECK --> LNOTAB
    
    EXCEPTION_TABLE --> NAMED_ENTRIES
    MAKE_FUNC --> SET_FUNC_ATTR
```

**Version-Specific Feature Support**

The system handles version differences through several mechanisms:

- **Exception Table Processing**: Python 3.11+ uses structured exception tables instead of `SETUP_FINALLY` instructions [EditableBytecode.py:64-65]()
- **Jump Argument Scaling**: Python 3.10+ uses word-addressed jumps requiring argument scaling [EditableBytecode.py:185-193]()  
- **Function Attribute Handling**: Python 3.13+ changed `MAKE_FUNCTION` argument determination [EditableBytecode.py:108-117]()

Sources: [pylingual/editable_bytecode/EditableBytecode.py:81-89](), [pylingual/editable_bytecode/EditableBytecode.py:108-117]()

## Integration with Control Flow Analysis

The bytecode representation integrates closely with PyLingual's control flow reconstruction system:

```mermaid
graph LR
    subgraph "Bytecode Layer"
        EB["EditableBytecode"]
        INST["Inst"]
    end
    
    subgraph "Control Flow Layer"
        CFG["Control Flow Graph"]
        TEMPLATES["Template System"]
    end
    
    subgraph "Analysis Operations"
        JUMP_ANALYSIS["Jump Target Analysis"]
        EXCEPTION_ANALYSIS["Exception Handler Detection"]
        REACHABILITY["Reachability Analysis"]
    end
    
    EB --> CFG
    INST --> JUMP_ANALYSIS
    INST --> EXCEPTION_ANALYSIS
    CFG --> REACHABILITY
    
    TEMPLATES --> EB
    REACHABILITY --> EB
```

**Bytecode Integration with Control Flow Systems**

The `next_instructions` property provides the foundation for control flow graph construction by identifying all possible successor instructions, including exception handlers and jump targets [Instruction.py:144-206]().

Sources: [pylingual/editable_bytecode/Instruction.py:144-206](), [pylingual/editable_bytecode/control_flow_graph.py:16]()

---

# Page: Source Code Reconstruction

# Source Code Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/control_flow_reconstruction/source.py](pylingual/control_flow_reconstruction/source.py)

</details>



This system converts control flow templates back into formatted, readable Python source code. It takes the reconstructed control flow graphs and templates from the control flow reconstruction phase and generates properly indented, syntactically correct Python source code that preserves the original program's structure and semantics.

For information about the control flow reconstruction that precedes this phase, see [Control Flow Reconstruction](#3). For details about the bytecode representation used as input, see [Bytecode Representation](#4.2).

## Overview

The source code reconstruction system operates through two primary components: `SourceLine` for representing individual lines of code with metadata, and `SourceContext` for orchestrating the conversion from control flow templates to complete source files. The system handles complex formatting requirements including proper indentation, header management, nested code objects, and Python version-specific syntax considerations.

## Source Line Representation

### SourceLine Structure

The `SourceLine` class represents a single line of reconstructed source code with associated metadata:

```mermaid
classDiagram
    class SourceLine {
        +str line
        +int indent
        +Code3 blame
        +Code3|None child
        +bool meta
        +with_line(line: str) SourceLine
    }
    
    class Code3 {
        +co_name: str
        +co_flags: int
        +co_consts: tuple
    }
    
    SourceLine --> Code3 : blame
    SourceLine --> Code3 : child
```

*SourceLine metadata structure and relationships*

Each `SourceLine` contains:
- `line`: The actual source code text
- `indent`: Indentation level for proper formatting
- `blame`: Reference to the original bytecode object that generated this line
- `child`: Optional reference to nested code objects (functions, classes)
- `meta`: Flag indicating whether this is a metadata line (comments, etc.)

The `with_line()` method creates a new `SourceLine` with modified text content while preserving other metadata.

Sources: [pylingual/control_flow_reconstruction/source.py:24-33]()

### Line Processing Utilities

The system includes utilities for processing and formatting source lines:

| Function | Purpose | Location |
|----------|---------|----------|
| `indent_lines()` | Increases indentation level of a list of source lines | [source.py:20-21]() |
| `sanitize_lines()` | Cleans up basic control flow keywords and statements | [source.py:35-36]() |
| `fake_header()` | Generates fallback headers for code objects with invalid names | [source.py:39-45]() |
| `valid_header()` | Validates if a source line forms a valid Python header | [source.py:48-53]() |

Sources: [pylingual/control_flow_reconstruction/source.py:20-53]()

## Source Context Management

### SourceContext Architecture

The `SourceContext` class orchestrates the entire source reconstruction process:

```mermaid
graph TD
    PYCFile["PYCFile"] --> SourceContext
    lines["list[str]"] --> SourceContext
    cfts["dict[Code3, ControlFlowTemplate]"] --> SourceContext
    
    SourceContext --> cache["cache: dict[ControlFlowTemplate, list[SourceLine]]"]
    SourceContext --> header_lines["header_lines: list[SourceLine]"]
    SourceContext --> purged_cfts["purged_cfts: list[ControlFlowTemplate]"]
    
    SourceContext --> init_header["init_header()"]
    SourceContext --> __getitem__["__getitem__()"]
    SourceContext --> source_lines_of["source_lines_of()"]
    SourceContext --> source_lines["source_lines()"]
    
    init_header --> docstrings["Process docstrings"]
    init_header --> generators["Handle generators"]
    init_header --> globals["Add global declarations"]
    init_header --> nonlocals["Add nonlocal declarations"]
```

*SourceContext component relationships and processing flow*

The `SourceContext` constructor requires:
- `pyc`: The original PYC file containing bytecode
- `lines`: List of source lines from ML translation
- `cfts`: Mapping from code objects to their control flow templates

Sources: [pylingual/control_flow_reconstruction/source.py:56-64]()

### Header Initialization

The `init_header()` method processes code object metadata to generate appropriate header declarations:

```mermaid
flowchart TD
    bc["EditableBytecode"] --> flags_check{"Check co_flags"}
    
    flags_check -->|CO_NEWLOCALS| docstring["Extract docstring from co_consts[0]"]
    flags_check -->|CO_GENERATOR| generator_check{"Has yield statements?"}
    
    docstring --> add_doc["Add docstring to CFT header"]
    generator_check -->|No| add_fake_yield["Add 'if False: yield'"]
    generator_check -->|Yes| continue1["Continue"]
    
    bc --> globals["Process bc.globals"]
    bc --> nonlocals["Process bc.nonlocals"]
    
    globals --> add_globals["Add 'global var' declarations"]
    nonlocals --> parent_check["Check parent nonlocals"]
    parent_check --> add_nonlocals["Add 'nonlocal var' declarations"]
```

*Header initialization process flow*

The header initialization handles:
- **Docstrings**: Extracted from `co_consts[0]` for functions and classes
- **Generator detection**: Adds `if False: yield` for generator functions without explicit yield statements
- **Global variables**: Declares variables accessed from global scope
- **Nonlocal variables**: Declares variables accessed from enclosing scopes

Sources: [pylingual/control_flow_reconstruction/source.py:66-85]()

## Template-to-Source Conversion

### Template Access and Caching

The `__getitem__()` method provides cached access to converted source lines:

```mermaid
sequenceDiagram
    participant Client
    participant SourceContext
    participant Cache
    participant Template
    
    Client->>SourceContext: __getitem__(template, indent)
    SourceContext->>Cache: Check if template in cache
    
    alt Template not cached
        Cache-->>SourceContext: Cache miss
        SourceContext->>Template: to_indented_source(self)
        Template-->>SourceContext: Generated source lines
        SourceContext->>Cache: Store in cache
    else Template cached
        Cache-->>SourceContext: Return cached lines
    end
    
    alt Indent requested
        SourceContext->>SourceContext: indent_lines(lines, indent)
    end
    
    SourceContext-->>Client: header_lines + source_lines
```

*Template access and caching sequence*

The method supports:
- Automatic caching of converted templates for performance
- Optional indentation adjustment for nested contexts
- Combination of header lines and template-generated content

Sources: [pylingual/control_flow_reconstruction/source.py:87-96]()

### Recursive Source Generation

The `source_lines_of()` method handles recursive generation of source lines for nested code objects:

| Parameter | Purpose |
|-----------|---------|
| `co` | Code object to generate source for |
| `i` | Base indentation level |

The method handles:
- **Child code objects**: Recursively processes nested functions and classes
- **Purged templates**: Generates fallback headers for invalid constructs  
- **Return statement filtering**: Removes inappropriate returns from module and class level code
- **Comment generation**: Converts invalid returns to comments with `# return` prefix

Sources: [pylingual/control_flow_reconstruction/source.py:98-121]()

## Final Source Assembly

### Source Line Assembly Process

The `source_lines()` method assembles the final source code with proper formatting:

```mermaid
flowchart TD
    header_lines["Header lines"] --> takewhile["Extract prefix lines"]
    source_lines_of["Generated source lines"] --> takewhile
    
    takewhile --> priority_sort["Sort by priority:<br/>1. Docstrings<br/>2. Future imports<br/>3. Other headers"]
    priority_sort --> prefix_processed["Processed prefix lines"]
    
    prefix_processed --> empty_block_check["Check for empty blocks"]
    source_lines_of --> empty_block_check
    
    empty_block_check --> colon_detection["Detect lines ending with ':'"]
    colon_detection --> indent_check["Check next line indentation"]
    indent_check -->|Lower indent| insert_pass["Insert 'pass' statement"]
    indent_check -->|Higher indent| continue_processing["Continue"]
    
    insert_pass --> final_lines["Final formatted source"]
    continue_processing --> final_lines
```

*Source assembly and formatting process*

The assembly process:
1. **Prefix sorting**: Orders docstrings, future imports, and headers by priority
2. **Empty block detection**: Identifies code blocks that need `pass` statements
3. **Indentation validation**: Ensures proper Python indentation rules
4. **Pass insertion**: Adds `pass` statements to empty control structures

Sources: [pylingual/control_flow_reconstruction/source.py:126-156]()

### Output Generation

The final source code output is generated through the `__str__()` method:

```python
def __str__(self):
    return "\n".join("    " * x.indent + x.line for x in self.source_lines())
```

This creates the final formatted source code by:
- Converting indentation levels to spaces (4 spaces per level)
- Joining all source lines with newlines
- Preserving the original program structure and formatting

Sources: [pylingual/control_flow_reconstruction/source.py:158-159]()

## Dynamic Updates

### Template and Line Updates

The `SourceContext` supports dynamic updates during the decompilation process:

| Method | Purpose |
|--------|---------|
| `update_cft()` | Updates control flow template mappings and clears dependent cache entries |
| `update_lines()` | Updates source lines from ML translation and clears all cache |
| `purge()` | Marks templates as purged for fallback header generation |

These methods enable iterative refinement of the decompilation process by allowing updates to the control flow templates or source lines while maintaining cache consistency.

Sources: [pylingual/control_flow_reconstruction/source.py:123-170]()

---

# Page: Machine Learning Components

# Machine Learning Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/decompiler_config.yaml](pylingual/decompiler_config.yaml)
- [pylingual/masking/global_masker.py](pylingual/masking/global_masker.py)

</details>



The machine learning components in PyLingual handle the preprocessing, segmentation, and translation of Python bytecode into source code statements. This system operates in the early stages of the decompilation pipeline, transforming raw bytecode sequences into intermediate representations that can be processed by the control flow reconstruction system.

For information about how these ML components integrate into the broader decompilation process, see [Decompilation Pipeline](#2). For details about the control flow reconstruction that occurs after ML processing, see [Control Flow Reconstruction](#3).

## Machine Learning Pipeline Overview

The ML system operates in three primary stages within the decompilation pipeline:

```mermaid
flowchart TD
    A["Raw Python Bytecode"] --> B["Masker.get_model_view()"]
    B --> C["Segmentation Model"]
    C --> D["Statement Boundaries"]
    D --> E["Translation Model"] 
    E --> F["Source Code Statements"]
    F --> G["Control Flow Reconstruction"]
    
    subgraph masking["Bytecode Masking"]
        B1["TypeSensitiveDict"] --> B2["Variable Masking"]
        B2 --> B3["Constant Masking"] 
        B3 --> B4["Model-Ready Bytecode"]
    end
    
    subgraph config["Model Configuration"]
        C1["decompiler_config.yaml"] --> C2["Version-Specific Models"]
        C2 --> C3["SEGMENTATION_MODEL"]
        C2 --> C4["STATEMENT_MODEL"]  
        C3 --> C5["Tokenizers"]
        C4 --> C5
    end
    
    B --> masking
    masking --> C
    config --> C
    config --> E
```

**Diagram: ML Pipeline Architecture**

Sources: [pylingual/masking/global_masker.py:140-264](), [pylingual/decompiler_config.yaml:1-88]()

## Model Configuration System

PyLingual supports multiple Python versions through version-specific ML models. The configuration system manages different model repositories and tokenizers for each Python version.

### Version-Specific Model Configuration

| Python Version | Segmentation Model | Statement Model | Tokenizer |
|---|---|---|---|
| 3.6 | `py36-pylingual-v1-segmenter` | `py36-pylingual-v1-statement` | `py36-pylingual-v1-tokenizer` |
| 3.7 | `py37-pylingual-v1-segmenter` | `py37-pylingual-v1-statement` | `py37-pylingual-v1-tokenizer` |
| 3.8 | `py38-pylingual-v1-segmenter` | `py38-pylingual-v1-statement` | `py38-pylingual-v1-tokenizer` |
| 3.9 | `py39-pylingual-v1-segmenter` | `py39-pylingual-v1-statement` | `py39-pylingual-v1-tokenizer` |
| 3.10 | `py310-pylingual-v1-segmenter` | `py310-pylingual-v1-statement` | `py310-pylingual-v1-tokenizer` |
| 3.11 | `py311-pylingual-v1-segmenter` | `py311-pylingual-v1-statement` | `py311-pylingual-v1-tokenizer` |
| 3.12 | `py312-pylingual-v1-segmenter` | `py312-pylingual-v1-statement` | `py312-pylingual-v1-tokenizer` |
| 3.13 | `py313-pylingual-v1.1-segmenter` | `py313-pylingual-v1.1-statement` | `py313-pylingual-v1.1-tokenizer` |

### Configuration Structure

```mermaid
graph TD
    A["decompiler_config.yaml"] --> B["v3.6"]
    A --> C["v3.7"] 
    A --> D["v3.8"]
    A --> E["v3.9"]
    A --> F["v3.10"]
    A --> G["v3.11"]
    A --> H["v3.12"]
    A --> I["v3.13"]
    
    B --> B1["SEGMENTATION_MODEL"]
    B --> B2["STATEMENT_MODEL"]
    B1 --> B3["REPO"]
    B1 --> B4["REVISION"] 
    B1 --> B5["TOKENIZER"]
    B2 --> B6["REPO"]
    B2 --> B7["REVISION"]
    B2 --> B8["TOKENIZER"]
    
    C --> C1["SEGMENTATION_MODEL"]
    C --> C2["STATEMENT_MODEL"]
    
    style B1 fill:#f9f9f9
    style B2 fill:#f9f9f9
    style C1 fill:#f9f9f9
    style C2 fill:#f9f9f9
```

**Diagram: Model Configuration Hierarchy**

Each version configuration contains:
- `SEGMENTATION_MODEL`: Repository and tokenizer for identifying statement boundaries
- `STATEMENT_MODEL`: Repository and tokenizer for bytecode-to-source translation
- `REPO`: HuggingFace model repository identifier
- `REVISION`: Model version/branch (typically `main`)
- `TOKENIZER`: Associated tokenizer repository

Sources: [pylingual/decompiler_config.yaml:1-88]()

## Bytecode Masking System

The `Masker` class preprocesses bytecode instructions to create model-ready input by replacing variable names, constants, and other identifiers with standardized tokens.

### Core Masking Components

```mermaid
classDiagram
    class TypeSensitiveDict {
        +store: dict
        +_key_transform(key)
        +_key_restore(key)
        +__getitem__(key)
        +__setitem__(key, value)
    }
    
    class Masker {
        +blacklist: list
        +global_tab: TypeSensitiveDict
        +mask(tok)
        +unmask(value)
        +get_model_view(inst)
        +parse_MAKE_FUNCTION_info(inst)
    }
    
    class Inst {
        +opname: str
        +argval: any
        +optype: str
        +is_jump: bool
        +is_jump_target: bool
    }
    
    Masker --> TypeSensitiveDict
    Masker --> Inst
    TypeSensitiveDict --> UnicodeForPython3
    TypeSensitiveDict --> LongTypeForPython3
```

**Diagram: Masking System Class Structure**

### TypeSensitiveDict Implementation

The `TypeSensitiveDict` class handles type-aware token mapping, differentiating between values that are identical but have different types (e.g., `True` vs `1`, `False` vs `0`).

Key features:
- `_key_transform()`: Converts keys to `(value, type)` tuples [pylingual/masking/global_masker.py:43-48]()
- `_key_restore()`: Extracts original values from transformed keys [pylingual/masking/global_masker.py:50-51]()
- Special handling for `UnicodeForPython3` and `LongTypeForPython3` types [pylingual/masking/global_masker.py:44-47]()

### Masker Class Functionality

The `Masker` class provides the core masking functionality:

#### Blacklisted Tokens
```python
blacklist = [
    "__doc__", "__annotations__", "__qualname__", "__class__",
    "return", True, False, None
]
```

These tokens are never masked to preserve essential Python semantics.

#### Key Methods

- `mask(tok)`: Converts tokens to masked representations [pylingual/masking/global_masker.py:70-72]()
- `unmask(value)`: Reverses masking process [pylingual/masking/global_masker.py:74-77]()
- `get_model_view(inst)`: Generates model-ready instruction representation [pylingual/masking/global_masker.py:140-264]()

### Model View Generation

The `get_model_view()` method transforms bytecode instructions into standardized representations for ML model consumption:

```mermaid
flowchart TD
    A["Instruction"] --> B{"Instruction Type"}
    
    B -->|"MAKE_FUNCTION"| C["Parse Function Info"]
    B -->|"nargs/vargs/compare"| D["Use argrepr"]
    B -->|"name"| E["Mask Variable Names"]
    B -->|"const/local"| F["Process Constants"]
    B -->|"jump"| G["Simplified Jump Format"]
    B -->|"no_arg"| H["OpName Only"]
    
    C --> I["Function Details Extraction"]
    E --> J["Import Context Detection"] 
    F --> K["Recursive List Processing"]
    G --> L["Direction Indicators"]
    
    I --> M["Model View String"]
    D --> M
    J --> M  
    K --> M
    L --> M
    H --> M
    
    M --> N["Jump Target Annotation"]
    N --> O["Exception Table Info"]
    O --> P["Final Model View"]
```

**Diagram: Model View Generation Process**

#### Instruction Type Processing

1. **MAKE_FUNCTION Instructions**: Extracts function signature information including:
   - Default values, keyword-only defaults, annotations
   - Closure variables, coroutine/async generator flags
   - Argument lists (positional, keyword-only, varargs, kwargs) [pylingual/masking/global_masker.py:79-138]()

2. **Name Instructions**: Masks variable names with special context for:
   - Import statements with dot notation (`IMPORT_NAME-DOT`)
   - Future annotations (`LOAD_NAME-FUTURE`) [pylingual/masking/global_masker.py:164-170]()

3. **Constant Instructions**: Handles various constant types:
   - Code objects (comprehensions vs regular functions)
   - String constants in global table
   - Recursive processing of list/tuple/set constants [pylingual/masking/global_masker.py:172-214]()

4. **Jump Instructions**: Simplified format with direction indicators:
   - `v~>` for forward jumps
   - `^~>` for backward jumps [pylingual/masking/global_masker.py:218-221]()

#### Jump Target and Exception Annotations

The model view includes additional metadata:
- Jump target markers with offset information [pylingual/masking/global_masker.py:237-245]()
- Exception table boundaries (`E->`, `E-END`) [pylingual/masking/global_masker.py:247-263]()

Sources: [pylingual/masking/global_masker.py:55-264]()

## Integration with Decompilation Pipeline

The ML components integrate into the broader decompilation pipeline through several key interfaces:

### Pipeline Integration Points

```mermaid
sequenceDiagram
    participant BC as "Bytecode Input"
    participant GM as "global_masker"
    participant SM as "Segmentation Model"
    participant TM as "Translation Model"
    participant CFR as "Control Flow Reconstruction"
    
    BC->>GM: Raw bytecode instructions
    GM->>GM: Initialize TypeSensitiveDict
    GM->>GM: Process each instruction
    
    loop For each instruction
        GM->>GM: get_model_view(inst)
        GM->>GM: Apply masking rules
        GM->>GM: Add contextual annotations
    end
    
    GM->>SM: Masked instruction sequence
    SM->>SM: Identify statement boundaries
    SM->>TM: Segmented bytecode
    TM->>TM: Generate source statements
    TM->>CFR: Source statements + structure hints
    CFR->>CFR: Reconstruct control flow
```

**Diagram: ML Integration Sequence**

### Model Loading and Version Selection

The system selects appropriate models based on the target Python version:

1. Configuration lookup in `decompiler_config.yaml`
2. Model repository and tokenizer selection
3. Dynamic model loading for segmentation and translation tasks

### Output Format

The ML components produce intermediate representations that bridge bytecode and source code:

- **Segmentation Output**: Statement boundary markers
- **Translation Output**: Python source code statements  
- **Masking Context**: Global symbol table for post-processing

These outputs feed directly into the control flow reconstruction system, which assembles the final decompiled source code.

Sources: [pylingual/masking/global_masker.py:1-265](), [pylingual/decompiler_config.yaml:1-88]()

---

# Page: Bytecode Masking

# Bytecode Masking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/masking/global_masker.py](pylingual/masking/global_masker.py)

</details>



The bytecode masking system preprocesses Python bytecode instructions to prepare them for consumption by machine learning models. This system abstracts away specific variable names, constants, and other context-dependent tokens while preserving the structural and control flow information needed for segmentation and translation models.

For information about the broader ML pipeline that consumes masked bytecode, see [Machine Learning Components](#5). For details about the actual bytecode representation being masked, see [Bytecode Representation](#4.2).

## Purpose and Architecture

The masking system transforms raw Python bytecode into a normalized representation suitable for ML models by replacing specific tokens (variable names, constants, literals) with generic placeholders while preserving essential structural information. This allows models to learn patterns in code structure rather than memorizing specific variable names or values.

### Masking Pipeline Overview

```mermaid
flowchart TD
    A["Raw Bytecode Instructions"] --> B["TypeSensitiveDict"]
    B --> C["Masker.mask()"]
    C --> D["Masked Tokens"]
    
    E["Instruction Analysis"] --> F["get_model_view()"]
    F --> G["Model-Ready Representation"]
    
    D --> F
    
    subgraph "Special Processing"
        H["MAKE_FUNCTION"] --> I["parse_MAKE_FUNCTION_info()"]
        J["Jump Instructions"] --> K["Jump Direction Indicators"]
        L["Exception Handling"] --> M["Exception Markers"]
        N["Import Statements"] --> O["Import Context"]
    end
    
    I --> F
    K --> F
    M --> F
    O --> F
    
    subgraph "Blacklisted Items"
        P["__doc__"]
        Q["__annotations__"]
        R["__qualname__"]
        S["True/False/None"]
    end
    
    C -.-> P
    C -.-> Q
    C -.-> R
    C -.-> S
```

Sources: [pylingual/masking/global_masker.py:55-265]()

## TypeSensitiveDict Implementation

The `TypeSensitiveDict` class provides type-aware token mapping that distinguishes between values that have the same representation but different types, such as boolean `True` vs integer `1`.

### Type Differentiation System

```mermaid
flowchart LR
    subgraph "Input Tokens"
        A["True (bool)"]
        B["1 (int)"]
        C["'hello' (str)"]
        D["UnicodeForPython3"]
        E["LongTypeForPython3"]
    end
    
    subgraph "TypeSensitiveDict._key_transform()"
        F["(True, bool)"]
        G["(1, int)"]
        H["('hello', str)"]
        I["('decoded_str', str)"]
        J["(value, int)"]
    end
    
    subgraph "Storage Keys"
        K["Unique Type-Value Pairs"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```

The class handles special Python cross-version types by decoding `UnicodeForPython3` values and extracting `LongTypeForPython3` values while preserving type information.

Sources: [pylingual/masking/global_masker.py:11-52]()

## Masker Class Architecture

The `Masker` class orchestrates the masking process with a configurable global token table and blacklist system.

### Masker Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `global_tab` | Maps original tokens to masked representations | `mask()`, `unmask()` |
| `blacklist` | Preserves special tokens unchanged | Built-in list of protected tokens |
| `parse_MAKE_FUNCTION_info()` | Extracts function definition metadata | Analyzes function flags and arguments |
| `get_model_view()` | Generates ML-ready instruction representation | Handles all instruction types |

### Blacklisted Tokens

The system preserves certain tokens that are structurally important and should not be masked:

```python
blacklist = [
    "__doc__",
    "__annotations__", 
    "__qualname__",
    "__class__",
    "return",  # for return annotations
    True,
    False, 
    None,
]
```

Sources: [pylingual/masking/global_masker.py:55-78]()

## Model View Generation

The `get_model_view()` method transforms individual bytecode instructions into standardized representations that ML models can process effectively.

### Instruction Type Processing

```mermaid
flowchart TD
    A["Bytecode Instruction"] --> B{"Instruction Type"}
    
    B -->|"MAKE_FUNCTION"| C["Extract Function Metadata"]
    B -->|"nargs/vargs/compare"| D["Use argrepr/argval"]
    B -->|"name"| E["Mask Variable Names"]
    B -->|"const/local"| F["Process Constants"]
    B -->|"Jump Instructions"| G["Add Direction Indicators"]
    B -->|"Other with args"| H["Standard Argument Processing"]
    B -->|"No arguments"| I["Opname Only"]
    
    C --> J["Function Info String"]
    D --> K["Standard Format"]
    E --> L["Masked Names + Context"]
    F --> M["Recursive List Processing"]
    G --> N["Jump Direction Markers"]
    H --> O["Conditional Masking"]
    I --> P["Simple Opname"]
    
    subgraph "Special Handling"
        Q["Code Objects"]
        R["List/Tuple/Set Constants"]
        S["Import Context"]
        T["Annotation Context"]
    end
    
    F --> Q
    F --> R
    E --> S
    E --> T
```

Sources: [pylingual/masking/global_masker.py:140-264]()

### Function Definition Processing

For `MAKE_FUNCTION` instructions, the masker extracts comprehensive metadata about function definitions:

#### Function Metadata Extraction

```mermaid
graph TD
    A["MAKE_FUNCTION Instruction"] --> B["find_loadconst_codeobj_from_makefunc()"]
    B --> C["Target Code Object"]
    
    C --> D["Function Flags Analysis"]
    C --> E["Argument Processing"]
    C --> F["Special Function Types"]
    
    subgraph "Function Flags"
        G["defaults (0b0001)"]
        H["kwonly_defaults (0b0010)"]
        I["annotations (0b0100)"]
        J["closures (0b1000)"]
    end
    
    subgraph "Code Object Flags"
        K["coroutine (0b10000000)"]
        L["async_generator (0b1000000000)"]
    end
    
    subgraph "Argument Types"
        M["Positional Args"]
        N["Position-Only Args"]
        O["Keyword-Only Args"]
        P["*args/**kwargs"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
    F --> K
    F --> L
    E --> M
    E --> N
    E --> O
    E --> P
```

The system generates detailed function signatures like:
- `"args: [arg1, arg2], kwonly: [kw1], defaults, annotations"`
- `"coroutine, args: [self], closures"`

Sources: [pylingual/masking/global_masker.py:79-138]()

## Special Instruction Handling

### Jump Instructions

Jump instructions receive directional indicators to help models understand control flow:
- `v~>` for forward jumps (target offset > current offset)
- `^~>` for backward jumps (target offset < current offset)

### Import Context

Import instructions include additional context markers:
- `IMPORT_NAME-DOT` for dotted imports (e.g., `import os.path`)
- `LOAD_NAME-FUTURE` for `__annotations__` with future annotations

### Exception Handling Markers

Instructions involved in exception handling receive special prefixes and suffixes:
- `E->` prefix for exception targets
- `E-END` suffix for exception block endings
- `E-> <target>` for exception start markers

Sources: [pylingual/masking/global_masker.py:219-263]()

## Integration with ML Pipeline

The masked bytecode output feeds directly into the segmentation and translation models that form the core of PyLingual's ML-based decompilation approach.

### Masking Output Format

```mermaid
flowchart LR
    A["Original: LOAD_FAST 'variable_name'"] --> B["Masked: LOAD_FAST VAR_1"]
    C["Original: LOAD_CONST 42"] --> D["Masked: LOAD_CONST CONST_1"]
    E["Original: JUMP_FORWARD 10"] --> F["Masked: JUMP_FORWARD 10 v~>"]
    G["Original: MAKE_FUNCTION 0"] --> H["Masked: MAKE_FUNCTION , 0 (args: [ARG_1, ARG_2])"]
    
    subgraph "ML Model Input"
        I["Normalized Token Stream"]
    end
    
    B --> I
    D --> I
    F --> I
    H --> I
```

This normalized representation allows ML models to focus on structural patterns rather than specific identifiers, improving generalization across different codebases.

Sources: [pylingual/masking/global_masker.py:140-264]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_scripts/statement/tokenizer/special_tokens_map.json](dev_scripts/statement/tokenizer/special_tokens_map.json)
- [pylingual/decompiler_config.yaml](pylingual/decompiler_config.yaml)

</details>



The Model Configuration system manages the machine learning models and tokenizers used by PyLingual for bytecode segmentation and statement translation across different Python versions. This system provides version-specific model configurations that ensure accurate decompilation by matching the bytecode patterns and language features of each Python version.

For information about bytecode preprocessing before model inference, see [Bytecode Masking](#5.1). For details about the overall machine learning pipeline, see [Machine Learning Components](#5).

## Configuration Structure

The model configuration is defined in [pylingual/decompiler_config.yaml:1-88]() as a version-keyed mapping that specifies two types of models for each supported Python version: segmentation models and statement translation models.

```mermaid
graph TD
    CONFIG["decompiler_config.yaml"] --> V36["v3.6"]
    CONFIG --> V37["v3.7"] 
    CONFIG --> V38["v3.8"]
    CONFIG --> V39["v3.9"]
    CONFIG --> V310["v3.10"]
    CONFIG --> V311["v3.11"]
    CONFIG --> V312["v3.12"]
    CONFIG --> V313["v3.13"]
    
    V36 --> SEG36["SEGMENTATION_MODEL"]
    V36 --> STMT36["STATEMENT_MODEL"]
    V39 --> SEG39["SEGMENTATION_MODEL"]
    V39 --> STMT39["STATEMENT_MODEL"]
    V312 --> SEG312["SEGMENTATION_MODEL"]
    V312 --> STMT312["STATEMENT_MODEL"]
    
    SEG36 --> REPO36["REPO: syssec-utd/py36-pylingual-v1-segmenter"]
    SEG36 --> TOK36["TOKENIZER: syssec-utd/py36-pylingual-v1-tokenizer"]
    STMT36 --> SREPO36["REPO: syssec-utd/py36-pylingual-v1-statement"]
    STMT36 --> STOK36["TOKENIZER: syssec-utd/py36-pylingual-v1-tok"]
```

*Configuration hierarchy showing version-specific model mappings*

Sources: [pylingual/decompiler_config.yaml:1-88]()

## Model Types

The configuration defines two distinct types of machine learning models that work in sequence during the decompilation pipeline:

### Segmentation Models

Segmentation models identify statement boundaries within masked bytecode sequences. These models determine where individual Python statements begin and end in the bytecode stream.

| Configuration Key | Purpose | Repository Pattern |
|------------------|---------|-------------------|
| `SEGMENTATION_MODEL.REPO` | Model repository identifier | `syssec-utd/py{version}-pylingual-v1-segmenter` |
| `SEGMENTATION_MODEL.TOKENIZER` | Tokenizer for bytecode sequences | `syssec-utd/py{version}-pylingual-v1-tokenizer` |
| `SEGMENTATION_MODEL.REVISION` | Model version/branch | `main` |

### Statement Models

Statement models translate segmented bytecode sequences into Python source code statements. These models perform the actual bytecode-to-source translation.

| Configuration Key | Purpose | Repository Pattern |
|------------------|---------|-------------------|
| `STATEMENT_MODEL.REPO` | Model repository identifier | `syssec-utd/py{version}-pylingual-v1-statement` |
| `STATEMENT_MODEL.TOKENIZER` | Tokenizer for statement generation | `syssec-utd/py{version}-pylingual-v1-tok` |
| `STATEMENT_MODEL.REVISION` | Model version/branch | `main` |

Sources: [pylingual/decompiler_config.yaml:2-11](), [pylingual/decompiler_config.yaml:18-21](), [pylingual/decompiler_config.yaml:41-44]()

## Python Version Support

The configuration supports Python versions 3.6 through 3.13, with each version having dedicated models trained on version-specific bytecode patterns and language features.

```mermaid
graph LR
    subgraph "Python Versions"
        PY36["Python 3.6"]
        PY37["Python 3.7"]
        PY38["Python 3.8"]
        PY39["Python 3.9"]
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12"]
        PY313["Python 3.13"]
    end
    
    subgraph "Model Variants"
        SEG_V1["v1 Segmenter Models"]
        STMT_V1["v1 Statement Models"]
        SEG_V11["v1.1 Segmenter Models"]
        STMT_V11["v1.1 Statement Models"]
    end
    
    PY36 --> SEG_V1
    PY37 --> SEG_V1
    PY38 --> SEG_V1
    PY39 --> SEG_V1
    PY310 --> SEG_V1
    PY311 --> SEG_V1
    PY312 --> SEG_V1
    PY313 --> SEG_V11
    
    PY36 --> STMT_V1
    PY37 --> STMT_V1
    PY38 --> STMT_V1
    PY39 --> STMT_V1
    PY310 --> STMT_V1
    PY311 --> STMT_V1
    PY312 --> STMT_V1
    PY313 --> STMT_V11
```

*Version-specific model mapping showing v1 and v1.1 model generations*

Python 3.13 uses updated v1.1 models ([pylingual/decompiler_config.yaml:78-87]()), while earlier versions use v1 models, reflecting the evolving bytecode instruction set and language features across Python versions.

Sources: [pylingual/decompiler_config.yaml:1-88]()

## Repository Configuration

All models are hosted as Hugging Face repositories under the `syssec-utd` organization following consistent naming conventions:

- **Segmentation Models**: `py{version}-pylingual-v{model_version}-segmenter`
- **Statement Models**: `py{version}-pylingual-v{model_version}-statement`  
- **Tokenizers**: `py{version}-pylingual-v{model_version}-tokenizer` and `py{version}-pylingual-v{model_version}-tok`

The `REVISION` field consistently points to the `main` branch for all models, ensuring stable model versions for production use.

Sources: [pylingual/decompiler_config.yaml:3-4](), [pylingual/decompiler_config.yaml:8-9]()

## Tokenizer Configuration

The tokenizer configuration includes comprehensive vocabulary for Python bytecode analysis, defined in [dev_scripts/statement/tokenizer/special_tokens_map.json:1-4055]().

The special tokens include:

| Token Category | Examples | Purpose |
|----------------|----------|---------|
| Python Operators | `+=`, `!=`, `<=`, `>>`, `<<` | Arithmetic and comparison operations |
| Python Keywords | `async`, `await`, `try`, `except`, `finally` | Language constructs |
| Bytecode Instructions | `LOAD_FAST`, `STORE_ATTR`, `BINARY_ADD` | CPython bytecode opcodes |
| Control Tokens | `<START_LINE>`, `<SEP>`, `<SUB>`, `</SUB>` | Structure markers |
| Masking Tokens | `<mask_0>` through `<mask_300>` | Variable/constant masking |
| Indentation Tokens | `<TAP_0>` through `<TAP_7>` | Code formatting |

Sources: [dev_scripts/statement/tokenizer/special_tokens_map.json:1-4055]()

## Integration with Decompilation Pipeline

The model configuration system integrates with the broader decompilation pipeline by providing version-appropriate models for each stage of the ML-based reconstruction process.

```mermaid
flowchart TD
    BYTECODE["Masked Bytecode Input"] --> VERSION_DETECT["Python Version Detection"]
    VERSION_DETECT --> CONFIG_LOAD["Load decompiler_config.yaml"]
    CONFIG_LOAD --> SEG_CONFIG["Segmentation Model Config"]
    CONFIG_LOAD --> STMT_CONFIG["Statement Model Config"]
    
    SEG_CONFIG --> SEG_LOAD["Load Segmentation Model"]
    SEG_CONFIG --> SEG_TOK["Load Segmentation Tokenizer"] 
    STMT_CONFIG --> STMT_LOAD["Load Statement Model"]
    STMT_CONFIG --> STMT_TOK["Load Statement Tokenizer"]
    
    SEG_LOAD --> SEG_INFER["Bytecode Segmentation"]
    SEG_TOK --> SEG_INFER
    BYTECODE --> SEG_INFER
    
    SEG_INFER --> SEGMENTS["Bytecode Segments"]
    SEGMENTS --> STMT_INFER["Statement Translation"]
    STMT_LOAD --> STMT_INFER
    STMT_TOK --> STMT_INFER
    
    STMT_INFER --> SOURCE["Python Source Statements"]
```

*Model configuration integration with the decompilation pipeline*

The configuration ensures that models trained on specific Python version bytecode patterns are used for decompiling code from the corresponding Python version, maintaining high accuracy across the supported version range.

Sources: [pylingual/decompiler_config.yaml:1-88](), [dev_scripts/statement/tokenizer/special_tokens_map.json:1-4055]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/editable_bytecode/bytecode_patches/__init__.py](pylingual/editable_bytecode/bytecode_patches/__init__.py)
- [pylingual/editable_bytecode/bytecode_patches/replace_firstlno.py](pylingual/editable_bytecode/bytecode_patches/replace_firstlno.py)
- [pylingual/equivalence_check.py](pylingual/equivalence_check.py)
- [test/Exception.py](test/Exception.py)
- [test/Loop.py](test/Loop.py)

</details>



The Testing and Validation system provides comprehensive verification of PyLingual's decompilation accuracy through systematic test cases and equivalence checking. This system ensures that decompiled Python code produces bytecode equivalent to the original, validating the correctness of the control flow reconstruction process across multiple Python versions.

For information about the core decompilation process being tested, see [Decompilation Pipeline](#2). For details about the control flow reconstruction templates being validated, see [Control Flow Reconstruction](#3).

## Test Framework Architecture

PyLingual employs a comprehensive test framework that systematically validates all major Python control flow constructs through carefully designed test cases and automated equivalence checking.

### Test Case Organization

The test framework organizes validation cases into specialized modules covering different control flow constructs:

```mermaid
graph TD
    subgraph "Test Modules"
        LOOP_TESTS["test/Loop.py<br/>Loop construct validation"]
        EXCEPTION_TESTS["test/Exception.py<br/>Exception handling validation"] 
        CONDITIONAL_TESTS["Conditional construct tests"]
        WITH_TESTS["Context manager tests"]
    end
    
    subgraph "Test Case Variants"
        FALLTHROUGH["*_nofallthru variants<br/>with trailing statements"]
        NO_FALLTHROUGH["Base variants<br/>ending at construct"]
        NESTED["Nested construct combinations"]
        EDGE_CASES["Edge cases and known issues"]
    end
    
    subgraph "Version Coverage"
        PY36["Python 3.6-3.8 specific cases"]
        PY39["Python 3.9-3.10 specific cases"] 
        PY311["Python 3.11+ specific cases"]
        PY312["Python 3.12+ specific cases"]
    end
    
    LOOP_TESTS --> FALLTHROUGH
    LOOP_TESTS --> NO_FALLTHROUGH
    EXCEPTION_TESTS --> NESTED
    EXCEPTION_TESTS --> EDGE_CASES
    
    FALLTHROUGH --> PY36
    NO_FALLTHROUGH --> PY39
    NESTED --> PY311
    EDGE_CASES --> PY312
```

*Sources: [test/Loop.py:1-488](), [test/Exception.py:1-647]()*

### Test Case Naming Convention

Test functions follow a systematic naming pattern that encodes construct type, variant, and execution flow:

| Pattern | Description | Example |
|---------|-------------|---------|
| `{letter}{number}_{construct}` | Base test case | `a0_for_over_list()` |
| `{letter}{number}_{construct}_nofallthru` | Variant with trailing code | `a1_for_over_list_nofallthru()` |
| `{letter}{number}_{construct}_{modifier}` | Specialized variants | `d0_for_with_break()` |

*Sources: [test/Loop.py:1-10](), [test/Exception.py:1-14]()*

## Equivalence Checking System

The equivalence checking system validates decompilation accuracy by comparing the original and reconstructed bytecode at multiple levels of granularity.

### Validation Pipeline Architecture

```mermaid
flowchart TD
    ORIGINAL_PYC["Original .pyc file"]
    DECOMPILED_PYC["Decompiled .pyc file"]
    
    subgraph "Bytecode Normalization"
        PATCH_A["apply_patches() on original"]
        PATCH_B["apply_patches() on decompiled"]
    end
    
    subgraph "Comparison Levels"
        CFG_COMPARE["is_control_flow_equivalent()<br/>Control flow graph comparison"]
        BYTECODE_COMPARE["compare_bytecode()<br/>Instruction-level comparison"]
        INSTRUCTION_COMPARE["compare_instruction()<br/>Individual instruction comparison"]
    end
    
    subgraph "Result Generation"
        TEST_RESULT["TestResult dataclass"]
        SUCCESS["Success: Equal bytecode"]
        FAILURE["Failure: Specific error details"]
    end
    
    ORIGINAL_PYC --> PATCH_A
    DECOMPILED_PYC --> PATCH_B
    
    PATCH_A --> CFG_COMPARE
    PATCH_B --> CFG_COMPARE
    
    CFG_COMPARE -->|Pass| BYTECODE_COMPARE
    CFG_COMPARE -->|Fail| FAILURE
    
    BYTECODE_COMPARE --> INSTRUCTION_COMPARE
    INSTRUCTION_COMPARE -->|All Match| SUCCESS
    INSTRUCTION_COMPARE -->|Mismatch| FAILURE
    
    SUCCESS --> TEST_RESULT
    FAILURE --> TEST_RESULT
```

*Sources: [pylingual/equivalence_check.py:180-226]()*

### Control Flow Graph Comparison

The `is_control_flow_equivalent()` function validates that control flow structure remains intact:

```mermaid
graph TD
    subgraph "CFG Equivalence Check"
        NODE_COUNT["Compare node counts"]
        NODE_MAPPING["Create offset-based node mapping"]
        EDGE_COMPARISON["Compare outgoing edges for each node"]
    end
    
    subgraph "Mapping Strategy"
        OFFSET_SORT["Sort nodes by bytecode offset"]
        ID_MAPPING["Map node IDs between graphs"]
        EDGE_MAPPING["Map edge destinations"]
    end
    
    NODE_COUNT --> NODE_MAPPING
    NODE_MAPPING --> OFFSET_SORT
    OFFSET_SORT --> ID_MAPPING
    ID_MAPPING --> EDGE_MAPPING
    EDGE_MAPPING --> EDGE_COMPARISON
```

*Sources: [pylingual/equivalence_check.py:14-43]()*

### Bytecode Instruction Comparison

The `compare_instruction()` function performs detailed instruction-level validation:

| Comparison Aspect | Implementation |
|------------------|----------------|
| Instruction attributes | `opname`, `opcode`, `optype`, `real_size`, `has_arg` |
| Jump handling | Special handling for unconditional jumps via `argval` |
| Code object handling | Recursive comparison for nested code objects |
| Argument values | Direct `argval` comparison with special cases |

*Sources: [pylingual/equivalence_check.py:46-66]()*

## Bytecode Normalization Patches

Before comparison, both bytecode versions undergo normalization through a series of patches that remove irrelevant differences:

```mermaid
graph LR
    subgraph "Normalization Pipeline"
        REMOVE_EXTENDED["remove_extended_arg<br/>Clean extended argument instructions"]
        REMOVE_NOP["remove_nop<br/>Remove NOP instructions"]
        FIX_INDIRECT["fix_indirect_jump<br/>Resolve indirect jumps"]
        FIX_UNREACHABLE["fix_unreachable<br/>Remove unreachable code"]
        REPLACE_FIRSTLNO["replace_firstlno<br/>Normalize line numbers"]
    end
    
    REMOVE_EXTENDED --> REMOVE_NOP
    REMOVE_NOP --> FIX_INDIRECT
    FIX_INDIRECT --> FIX_UNREACHABLE
    FIX_UNREACHABLE --> REMOVE_EXTENDED
    REMOVE_EXTENDED --> REPLACE_FIRSTLNO
```

*Sources: [pylingual/equivalence_check.py:194-195](), [pylingual/editable_bytecode/bytecode_patches/__init__.py:1-7]()*

## Test Result Reporting

The validation system provides detailed failure analysis through structured result objects:

### TestResult Structure

The `TestResult` dataclass captures comprehensive validation outcomes:

| Field | Purpose |
|-------|---------|
| `success` | Boolean validation result |
| `message` | Descriptive error or success message |
| `bc_a`, `bc_b` | References to compared bytecode objects |
| `failed_line_number` | Source line where failure detected |
| `failed_offset` | Bytecode offset where failure occurred |

*Sources: [pylingual/equivalence_check.py:102-143]()*

### Failure Analysis

The system provides specific failure modes:

| Failure Type | Detection Method | Example Message |
|-------------|------------------|-----------------|
| Extra bytecode | Missing counterpart in original | "Extra bytecode" |
| Missing bytecode | Missing counterpart in decompiled | "Missing bytecode" |
| Control flow mismatch | Graph structure differences | "Different control flow" |
| Instruction mismatch | Bytecode instruction differences | "Different bytecode" |

*Sources: [pylingual/equivalence_check.py:200-221]()*

## Python Version-Specific Testing

The test framework accounts for bytecode generation differences across Python versions through targeted test cases and version-specific annotations:

### Version-Specific Challenges

Test files include extensive comments documenting known issues per Python version:

```mermaid
graph TD
    subgraph "Python 3.6-3.8 Issues"
        V36_BREAK["Naive break detection"]
        V36_WHILE["While template issues"]
        V36_CONTINUE["No continue detection"]
    end
    
    subgraph "Python 3.9-3.10 Issues"
        V39_BUFFER["Unexpected buffer blocks"]
        V39_DUPLICATE["Duplicate blocks"]
        V39_DISCONNECTED["Disconnected MetaTemplate[end]"]
    end
    
    subgraph "Python 3.11+ Issues"
        V311_TEMPLATE["Template priority conflicts"]
        V311_RETURNS["Try return placement issues"]
        V311_MATCHING["No template match cases"]
    end
    
    V36_BREAK --> V39_BUFFER
    V39_DUPLICATE --> V311_TEMPLATE
    V36_CONTINUE --> V311_RETURNS
```

*Sources: [test/Loop.py:40-41](), [test/Loop.py:163-164](), [test/Exception.py:528](), [test/Exception.py:453]()*

### Version-Specific Test Annotations

Test cases include inline documentation of version-specific behaviors:

- `# 3.6/3.7 No else template` - Template missing for specific constructs
- `# 3.11 No continue` - Continue detection failures  
- `# 3.13 if statement putting code in the else block` - Incorrect code placement

*Sources: [test/Loop.py:23-24](), [test/Loop.py:209-210](), [test/Loop.py:389-390]()*

## Integration with Development Workflow

The validation system integrates with PyLingual's development and testing workflow through the `compare_pyc()` function, which provides the primary interface for automated testing:

```mermaid
graph TB
    subgraph "Development Integration"
        DECOMPILER["Decompiler output"]
        COMPARE_PYC["compare_pyc() function"]
        TEST_RESULTS["List[TestResult] output"]
        VALIDATION_REPORT["Detailed validation report"]
    end
    
    subgraph "Automated Testing"
        CI_PIPELINE["Continuous integration"]
        REGRESSION_TESTS["Regression test suite"]
        VERSION_MATRIX["Multi-version testing"]
    end
    
    DECOMPILER --> COMPARE_PYC
    COMPARE_PYC --> TEST_RESULTS
    TEST_RESULTS --> VALIDATION_REPORT
    
    COMPARE_PYC --> CI_PIPELINE
    CI_PIPELINE --> REGRESSION_TESTS
    REGRESSION_TESTS --> VERSION_MATRIX
```

*Sources: [pylingual/equivalence_check.py:180-226]()*

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/Conditional.py](test/Conditional.py)
- [test/Exception.py](test/Exception.py)
- [test/Loop.py](test/Loop.py)
- [test/With.py](test/With.py)

</details>



The Test Framework provides comprehensive test cases covering all Python control flow constructs to validate the accuracy of PyLingual's decompilation process. This systematic testing infrastructure ensures that the control flow reconstruction system can handle the full spectrum of Python bytecode patterns across different Python versions.

For information about validating decompiled code through bytecode comparison, see [Equivalence Checking](#6.2). For details about the control flow reconstruction templates being tested, see [Control Flow Reconstruction](#3).

## Purpose and Structure

The test framework is organized into specialized test modules that comprehensively exercise each category of Python control flow constructs:

```mermaid
graph TD
    subgraph TestFramework["Test Framework Structure"]
        LoopTests["test/Loop.py<br/>Loop construct testing"]
        ExceptionTests["test/Exception.py<br/>Exception handling testing"]
        WithTests["test/With.py<br/>Context manager testing"]
        ConditionalTests["test/Conditional.py<br/>Conditional logic testing"]
    end
    
    subgraph TestPatterns["Test Pattern Coverage"]
        Fallthrough["Fallthrough variants<br/>_nofallthru suffix"]
        NoFallthrough["No-fallthrough variants<br/>base functions"]
        VersionSpecific["Version-specific cases<br/>Python 3.6-3.13"]
        EdgeCases["Edge cases and combinations<br/>nested constructs"]
    end
    
    subgraph ValidationTarget["Validation Targets"]
        Templates["Control Flow Templates"]
        CFGReconstruction["CFG Reconstruction"]
        SourceGeneration["Source Code Generation"]
        BytecodeEquivalence["Bytecode Equivalence"]
    end
    
    LoopTests --> Fallthrough
    ExceptionTests --> NoFallthrough
    WithTests --> VersionSpecific
    ConditionalTests --> EdgeCases
    
    TestPatterns --> Templates
    Templates --> CFGReconstruction
    CFGReconstruction --> SourceGeneration
    SourceGeneration --> BytecodeEquivalence
```

Sources: [test/Loop.py:1-488](), [test/Exception.py:1-647](), [test/With.py:1-174](), [test/Conditional.py:1-326]()

## Loop Construct Testing

### Test Organization and Naming Convention

Loop tests follow a systematic alphabetical naming scheme where each construct type gets multiple variants:

| Pattern | Example Function | Purpose |
|---------|------------------|---------|
| `x0_*` | `a0_for_over_list` | Base case without fallthrough |
| `x1_*_nofallthru` | `a1_for_over_list_nofallthru` | Variant with fallthrough statement |

```mermaid
graph TD
    subgraph LoopTestCategories["Loop Test Categories"]
        BasicFor["Basic For Loops<br/>a0_for_over_list<br/>b0_for_over_tuples"]
        ForElse["For-Else Constructs<br/>c0_for_else<br/>c1_for_else_nofallthru"]
        BreakContinue["Break/Continue<br/>d0_for_with_break<br/>e0_for_with_continue"]
        NestedLoops["Nested Loops<br/>f0_nested_for_loops<br/>u0_break_in_nested_for"]
        WhileLoops["While Loops<br/>k0_while_true_with_break<br/>l0_while_with_else"]
        ComplexCombos["Complex Combinations<br/>g0_for_with_try_except<br/>h0_for_with_with_statement"]
    end
    
    subgraph VersionIssues["Known Version Issues"]
        V36_37["Python 3.6/3.7<br/>No else template<br/>Naive break detection"]
        V39["Python 3.9<br/>No while loop detection<br/>Self false_jump edge"]
        V311["Python 3.11<br/>No continue<br/>While template broke"]
        V313["Python 3.13<br/>if statement issues<br/>Code in else block"]
    end
    
    BasicFor --> V36_37
    ForElse --> V39
    WhileLoops --> V311
    BreakContinue --> V313
```

Sources: [test/Loop.py:1-50](), [test/Loop.py:162-184](), [test/Loop.py:389-408]()

### Break and Continue Detection

The test framework includes extensive coverage of break and continue statement detection across different contexts:

- **Simple break cases**: [test/Loop.py:42-56]() - `d0_for_with_break`, `d1_for_with_break_nofallthru`
- **Continue detection**: [test/Loop.py:75-90]() - `e0_for_with_continue`, `e1_for_with_continue_nofallthru` 
- **Nested loop control**: [test/Loop.py:353-387]() - `u0_break_in_nested_for`, `v0_continue_in_nested_for`
- **Break with exception handling**: [test/Loop.py:432-465]() - `y0_break_in_try_except`, `z0_continue_in_try_except`

Sources: [test/Loop.py:42-90](), [test/Loop.py:353-387](), [test/Loop.py:432-487]()

## Exception Handling Testing

### Exception Template Coverage

Exception handling tests systematically cover all try-except-finally combinations across different Python versions:

```mermaid
graph TD
    subgraph ExceptionTestTypes["Exception Test Types"]
        BasicTryExcept["Basic Try-Except<br/>a0_bare_try_except<br/>a1_bare_try_except_fallthrough"]
        NestedExceptions["Nested Exceptions<br/>b0_nested_try_except<br/>c0_multi_except_nested"]
        TryElseFinally["Try-Else-Finally<br/>e0_try_except_else<br/>f0_try_except_else_finally"]
        MultiExcept["Multiple Except Blocks<br/>m0_multi_except<br/>p0_multi_named_except"]
        ReturnRaise["Return/Raise Handling<br/>z0_try_except_return<br/>w0_try_except_raise"]
    end
    
    subgraph VersionProblems["Version-Specific Problems"]
        DuplicateBlocks["Duplicate blocks<br/>Python 3.11/3.12/3.13<br/>Blocks not matching"]
        TryReturnIssues["Try return issues<br/>Python 3.11<br/>Return outside TryExcept"]
        TemplateAmbiguity["Template ambiguity<br/>Python 3.9<br/>Try/TryFinally conflicts"]
        AbandonedNodes["Abandoned nodes<br/>Python 3.6/3.7/3.8<br/>ExceptExc tail issues"]
    end
    
    NestedExceptions --> DuplicateBlocks
    ReturnRaise --> TryReturnIssues
    TryElseFinally --> TemplateAmbiguity
    MultiExcept --> AbandonedNodes
```

Sources: [test/Exception.py:16-26](), [test/Exception.py:453-470](), [test/Exception.py:579-603](), [test/Exception.py:483-508]()

### Named Exception Variants

The test framework includes comprehensive coverage of named exception handling patterns:

- **Basic named exceptions**: [test/Exception.py:163-210]() - `d0_named_except_nested`, `d1_named_except_nested_fallthrough`
- **Mixed named/unnamed**: [test/Exception.py:354-377]() - `q0_mixed_named_unnamed_except`, `r0_mixed_named_unnamed_except_finally`
- **Multiple named exceptions**: [test/Exception.py:342-351]() - `p0_multi_named_except`

Sources: [test/Exception.py:163-210](), [test/Exception.py:342-377](), [test/Exception.py:402-423]()

## Context Manager Testing

### With Statement Variants

The with statement tests cover all combinations of context managers, async contexts, and variable binding:

| Test Category | Functions | Coverage |
|---------------|-----------|----------|
| Basic With | `a0_bare_with`, `a1_bare_with_fallthrough` | Simple context manager usage |
| Multiple Context | `b0_multi_with`, `b1_multi_with_fallthrough` | Multiple contexts in single statement |
| Variable Binding | `c0_with_as`, `d0_multi_with_as` | Context manager variable assignment |
| Mixed Patterns | `f0_multi_with_multi_as`, `g0_multi_with_multi_as_alt` | Complex binding combinations |
| Async Context | `k0_bare_async_with`, `l0_multi_async_with` | Async context manager support |

```mermaid
graph TD
    subgraph WithTestMatrix["With Statement Test Matrix"]
        BasicWith["a0_bare_with<br/>Basic context manager"]
        MultiWith["b0_multi_with<br/>Multiple contexts"]
        WithAs["c0_with_as<br/>Variable binding"]
        MultiAs["d0_multi_with_as<br/>Mixed binding"]
        AsyncWith["k0_bare_async_with<br/>Async contexts"]
        ComplexMixed["f0_multi_with_multi_as<br/>Complex combinations"]
    end
    
    subgraph ContextBehaviors["Context Manager Behaviors"]
        EntryExit["__enter__/__exit__ calls"]
        ExceptionHandling["Exception propagation"]
        VariableScoping["Variable scope management"]
        AsyncProtocol["__aenter__/__aexit__ calls"]
    end
    
    BasicWith --> EntryExit
    MultiWith --> ExceptionHandling
    WithAs --> VariableScoping
    AsyncWith --> AsyncProtocol
    ComplexMixed --> EntryExit
    MultiAs --> VariableScoping
```

Sources: [test/With.py:1-43](), [test/With.py:56-76](), [test/With.py:99-174]()

## Conditional Logic Testing

### Conditional Test Organization

Conditional tests systematically cover all boolean logic patterns and conditional statement combinations:

```mermaid
graph TD
    subgraph ConditionalPatterns["Conditional Test Patterns"]
        BasicIf["Basic If Statements<br/>a_if, b_elif, c_else, d_elif_else"]
        BooleanLogic["Boolean Logic<br/>a1_if_and, a2_if_or, a3_if_not"]
        NestedConditionals["Nested Conditionals<br/>e_nested_if, e_nested_else"]
        FallthroughVariants["Fallthrough Variants<br/>*_nofallthru_* functions"]
        LoopIntegration["Loop Integration<br/>g1_ifElseLoop, g2_ifElseLoop"]
    end
    
    subgraph TestingApproach["Testing Approach"]
        BaseCase["Base case: no fallthrough"]
        FallthroughCase["Fallthrough case: with print('end')"]
        LogicVariants["Logic variants: and/or/not"]
        ComplexNesting["Complex nesting patterns"]
    end
    
    BasicIf --> BaseCase
    BooleanLogic --> LogicVariants
    NestedConditionals --> ComplexNesting
    FallthroughVariants --> FallthroughCase
```

Sources: [test/Conditional.py:1-28](), [test/Conditional.py:33-87](), [test/Conditional.py:144-174](), [test/Conditional.py:307-326]()

### Boolean Logic Coverage

The framework includes comprehensive testing of boolean logic operators in conditional contexts:

- **AND logic**: [test/Conditional.py:33-59]() - `a1_if_and`, `b1_elif_and`, `c1_else_and`, `d1_elif_else_and`
- **OR logic**: [test/Conditional.py:61-87]() - `a2_if_or`, `b2_elif_or`, `c2_else_or`, `d2_elif_else_or`
- **NOT logic**: [test/Conditional.py:89-115]() - `a3_if_not`, `b3_elif_not`, `c3_else_not`, `d3_elif_else_not`

Sources: [test/Conditional.py:33-115]()

## Test Framework Integration

### Version-Specific Testing Strategy

The test framework documents known issues and limitations across Python versions through inline comments:

```mermaid
graph TD
    subgraph VersionSupport["Python Version Support Matrix"]
        V36_38["Python 3.6-3.8<br/>Template limitations<br/>Break detection issues"]
        V39_310["Python 3.9-3.10<br/>CFG edge problems<br/>Template ambiguity"]
        V311_312["Python 3.11-3.12<br/>Duplicate blocks<br/>Return handling"]
        V313["Python 3.13<br/>Block placement<br/>Control flow changes"]
    end
    
    subgraph IssueCategories["Issue Categories by Version"]
        TemplateMatching["Template matching failures"]
        BreakDetection["Break/continue detection"]
        BlockDuplication["Duplicate block handling"]
        EdgeGeneration["CFG edge generation"]
    end
    
    V36_38 --> TemplateMatching
    V36_38 --> BreakDetection
    V39_310 --> EdgeGeneration
    V311_312 --> BlockDuplication
    V313 --> BlockDuplication
```

Sources: [test/Loop.py:23-24](), [test/Loop.py:163-164](), [test/Exception.py:16-17](), [test/Exception.py:528-529]()

### Fallthrough Testing Pattern

The systematic use of fallthrough variants ensures that both isolated constructs and constructs followed by additional code are properly tested:

- **No-fallthrough pattern**: Functions like `a0_for_over_list()` test isolated constructs
- **Fallthrough pattern**: Functions like `a1_for_over_list_nofallthru()` test constructs followed by `print("end")`

This dual approach validates that the decompiler correctly handles both terminal control flow constructs and those that continue execution to subsequent statements.

Sources: [test/Loop.py:1-20](), [test/Exception.py:1-14](), [test/With.py:1-20](), [test/Conditional.py:144-174]()

---

# Page: Equivalence Checking

# Equivalence Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/editable_bytecode/bytecode_patches/__init__.py](pylingual/editable_bytecode/bytecode_patches/__init__.py)
- [pylingual/editable_bytecode/bytecode_patches/replace_firstlno.py](pylingual/editable_bytecode/bytecode_patches/replace_firstlno.py)
- [pylingual/equivalence_check.py](pylingual/equivalence_check.py)
- [pylingual/utils/generate_bytecode.py](pylingual/utils/generate_bytecode.py)

</details>



## Purpose and Scope

The equivalence checking system validates that decompiled Python code produces functionally equivalent bytecode to the original compiled code. This system compares control flow structures and individual bytecode instructions to ensure decompilation accuracy and detect reconstruction errors. For information about the broader testing framework, see [Test Framework](#6.1).

## System Overview

The equivalence checking system operates by comparing two compiled Python files (`.pyc`) - typically the original bytecode and the bytecode compiled from decompiled source code. The system performs multi-level validation including control flow graph comparison and instruction-by-instruction analysis.

```mermaid
graph TB
    subgraph "Equivalence Check Pipeline"
        A["Original .pyc File"] --> C["PYCFile Parser"]
        B["Decompiled .pyc File"] --> D["PYCFile Parser"]
        
        C --> E["Apply Bytecode Patches"]
        D --> F["Apply Bytecode Patches"]
        
        E --> G["Extract Bytecodes"]
        F --> H["Extract Bytecodes"]
        
        G --> I["matching_iter"]
        H --> I
        
        I --> J["Control Flow Comparison"]
        I --> K["Bytecode Instruction Comparison"]
        
        J --> L["TestResult Generation"]
        K --> L
        
        L --> M["Validation Results"]
    end
    
    subgraph "Bytecode Patches Applied"
        P1["remove_extended_arg"]
        P2["remove_nop"] 
        P3["fix_indirect_jump"]
        P4["fix_unreachable"]
        P5["replace_firstlno"]
    end
    
    E --> P1
    E --> P2
    E --> P3
    E --> P4
    E --> P5
```

**Sources:** [pylingual/equivalence_check.py:180-226]()

## Control Flow Equivalence

The `is_control_flow_equivalent` function compares the structural control flow between two bytecode representations by analyzing their control flow graphs as basic block graphs.

### Graph Comparison Algorithm

The control flow comparison works by:

1. **Node Count Verification**: Both graphs must have the same number of nodes
2. **Offset-Based Mapping**: Nodes are ordered by their bytecode offset and mapped between graphs
3. **Edge Structure Validation**: Outgoing edges from corresponding nodes must match exactly

```mermaid
graph TD
    subgraph "Control Flow Graph Comparison"
        A["basic_block_graph_1"] --> B["Sort nodes by offset"]
        C["basic_block_graph_2"] --> D["Sort nodes by offset"]
        
        B --> E["Create node_id_mapping"]
        D --> E
        
        E --> F["For each node pair"]
        F --> G["Compare outgoing edges"]
        G --> H{"Edges match?"}
        H -->|Yes| I["Continue to next node"]
        H -->|No| J["Return False"]
        I --> K{"More nodes?"}
        K -->|Yes| F
        K -->|No| L["Return True"]
    end
```

**Sources:** [pylingual/equivalence_check.py:14-43]()

## Bytecode Instruction Comparison

The system performs detailed instruction-level comparison through the `compare_instruction` and `compare_bytecode` functions.

### Instruction Attribute Comparison

The `compare_instruction` function compares these instruction attributes:

| Attribute | Purpose |
|-----------|---------|
| `opname` | Operation name (e.g., 'LOAD_FAST') |
| `opcode` | Numeric operation code |
| `optype` | Instruction type classification |
| `real_size` | Actual instruction size in bytes |
| `has_arg` | Whether instruction takes an argument |
| `has_extended_arg` | Whether instruction uses extended argument |
| `offset` | Bytecode offset position |
| `is_jump_target` | Whether instruction is a jump target |

### Special Cases

The comparison handles several special cases:

- **Unconditional Jumps**: Different jump opcodes are considered equivalent if they target the same location
- **Code Objects**: Nested code objects (functions, classes) are recursively compared
- **Exception Tables**: Exception handling tables must match exactly

```mermaid
graph LR
    subgraph "Bytecode Comparison Process"
        A["EditableBytecode A"] --> B["Length Check"]
        C["EditableBytecode B"] --> B
        
        B --> D{"Lengths equal?"}
        D -->|No| E["bcComparisonResult(False)"]
        D -->|Yes| F["Exception Table Check"]
        
        F --> G{"Tables match?"}
        G -->|No| E
        G -->|Yes| H["Instruction-by-Instruction"]
        
        H --> I["compare_instruction()"]
        I --> J{"Instructions match?"}
        J -->|No| K["bcComparisonResult with line/offset info"]
        J -->|Yes| L{"More instructions?"}
        L -->|Yes| H
        L -->|No| M["bcComparisonResult(True)"]
    end
```

**Sources:** [pylingual/equivalence_check.py:46-100]()

## PYC File Comparison Process

The main entry point `compare_pyc` orchestrates the complete equivalence checking process for Python compiled files.

### Bytecode Preprocessing

Before comparison, both PYC files undergo standardization through bytecode patches:

```python
# Applied patches for normalization
patches = [
    remove_extended_arg,
    remove_nop, 
    fix_indirect_jump,
    fix_unreachable,
    remove_extended_arg,  # Applied twice
    replace_firstlno
]
```

### Bytecode Matching Strategy

The `matching_iter` function uses `difflib.SequenceMatcher` to align bytecode objects by name, handling cases where:

- Extra bytecodes exist in one file but not the other
- Bytecodes are reordered between files
- Bytecode names don't match exactly

```mermaid
graph TB
    subgraph "Bytecode Matching Process"
        A["PYC File A bytecodes"] --> C["SequenceMatcher"]
        B["PYC File B bytecodes"] --> C
        
        C --> D["Get matching blocks"]
        D --> E["matching_iter generator"]
        
        E --> F["(bytecode_a, None)"]
        E --> G["(None, bytecode_b)"] 
        E --> H["(bytecode_a, bytecode_b)"]
        
        F --> I["Extra bytecode in A"]
        G --> J["Missing bytecode in A"]
        H --> K["Paired bytecodes for comparison"]
    end
```

**Sources:** [pylingual/equivalence_check.py:152-178](), [pylingual/equivalence_check.py:180-226]()

## Results and Error Reporting

The equivalence checking system provides detailed results through the `TestResult` data class, which captures:

### TestResult Structure

| Field | Type | Purpose |
|-------|------|---------|
| `success` | `bool` | Whether comparison passed |
| `message` | `str` | Description of result or error |
| `bc_a` | `EditableBytecode` | First bytecode object |
| `bc_b` | `EditableBytecode` | Second bytecode object |
| `failed_line_number` | `int` | Line where failure occurred |
| `failed_offset` | `int` | Bytecode offset of failure |

### Error Categories

The system identifies several types of equivalence failures:

1. **"Extra bytecode"**: Target has additional bytecode objects not in source
2. **"Missing bytecode"**: Source has bytecode objects missing from target  
3. **"Different control flow"**: Control flow graphs don't match structurally
4. **"Different bytecode"**: Individual instructions differ between files
5. **"Equal"**: Complete equivalence confirmed

### Failure Location Tracking

When bytecode instruction differences are detected, the system provides precise error location information by:

- Recording the exact bytecode offset where difference occurs
- Identifying the source line number by scanning backward for line number metadata
- Including both pieces of information in the `TestResult` for debugging

**Sources:** [pylingual/equivalence_check.py:102-143](), [pylingual/equivalence_check.py:145-150]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_scripts/cflow.py](dev_scripts/cflow.py)
- [dev_scripts/dataset_generation/bytecode2csv.py](dev_scripts/dataset_generation/bytecode2csv.py)

</details>



This document covers the development tools and utilities provided for testing, debugging, and dataset generation in the PyLingual decompiler. These tools are essential for developers working on control flow reconstruction algorithms and machine learning model training.

The development tools consist of two main components: the Control Flow Analysis Tool for testing decompilation accuracy and the Dataset Generation utilities for creating machine learning training data. For information about the core testing framework used in production, see [Testing and Validation](#6).

## Tool Architecture Overview

The development tools form a comprehensive testing and data generation pipeline that supports both interactive development and batch processing workflows.

```mermaid
graph TD
    subgraph "Control Flow Analysis Tool"
        CLI["cflow.py CLI Interface"]
        PROCESSOR["File Processor"]
        MULTIPROC["Multiprocessing Pool"]
        PROGRESS["Progress Tracking"]
    end
    
    subgraph "Core Processing Pipeline"
        NORMALIZE["normalize_source()"]
        COMPILE["compile_version()"]
        EDIT["edit_pyc_lines()"]
        CFT["bc_to_cft()"]
        RECONSTRUCT["SourceContext()"]
        EQUIV["compare_pyc()"]
    end
    
    subgraph "Output Generation"
        VISUALIZE["CFG.enable_graphing()"]
        RESULTS["print_results()"]
        JSON_OUT["equivalence_report_json()"]
        SUMMARY["Results Summary"]
    end
    
    subgraph "Dataset Generation"
        CSV_GEN["create_csv_dataset()"]
        B2CSV["bytecode2csv()"]
        MASKING["global_masker"]
        SEGMENTATION["Segmentation CSV"]
        STATEMENT["Statement CSV"]
    end
    
    CLI --> PROCESSOR
    PROCESSOR --> MULTIPROC
    PROCESSOR --> NORMALIZE
    NORMALIZE --> COMPILE
    COMPILE --> EDIT
    EDIT --> CFT
    CFT --> RECONSTRUCT
    RECONSTRUCT --> EQUIV
    
    EQUIV --> VISUALIZE
    EQUIV --> RESULTS
    EQUIV --> JSON_OUT
    RESULTS --> SUMMARY
    
    CSV_GEN --> B2CSV
    B2CSV --> MASKING
    MASKING --> SEGMENTATION
    MASKING --> STATEMENT
```

Sources: [dev_scripts/cflow.py:1-224](), [dev_scripts/dataset_generation/bytecode2csv.py:1-217]()

## Development Workflow Integration

The development tools integrate with the core PyLingual pipeline to provide comprehensive testing and validation capabilities.

```mermaid
graph LR
    subgraph "Input Sources"
        PY_FILE["Python Source File"]
        PY_DIR["Python Directory"]
        FILE_LIST["File List"]
    end
    
    subgraph "cflow.py Processing"
        RUN_FUNC["run()"]
        EDIT_LINES["edit_pyc_lines()"]
        RESULT_ENUM["Result Enum"]
    end
    
    subgraph "Core Pipeline Integration"
        PYC_FILE["PYCFile"]
        BC_TO_CFT["bc_to_cft()"]
        SOURCE_CTX["SourceContext"]
        COMPARE_PYC["compare_pyc()"]
    end
    
    subgraph "Result Processing"
        SUCCESS["Result.Success"]
        FAILURE["Result.Failure"]
        ERROR["Result.Error"] 
        COMPILE_ERR["Result.CompileError"]
    end
    
    PY_FILE --> RUN_FUNC
    PY_DIR --> RUN_FUNC
    FILE_LIST --> RUN_FUNC
    
    RUN_FUNC --> EDIT_LINES
    RUN_FUNC --> PYC_FILE
    PYC_FILE --> BC_TO_CFT
    BC_TO_CFT --> SOURCE_CTX
    SOURCE_CTX --> COMPARE_PYC
    
    COMPARE_PYC --> SUCCESS
    COMPARE_PYC --> FAILURE
    COMPARE_PYC --> ERROR
    COMPARE_PYC --> COMPILE_ERR
    
    RESULT_ENUM --> SUCCESS
    RESULT_ENUM --> FAILURE
    RESULT_ENUM --> ERROR
    RESULT_ENUM --> COMPILE_ERR
```

Sources: [dev_scripts/cflow.py:29-34](), [dev_scripts/cflow.py:59-91]()

## Command Line Interface

The development tools provide comprehensive command-line interfaces for various development and testing scenarios.

### Control Flow Analysis Tool Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `input` | Path | Required | Input Python file, directory, or file list |
| `output` | String | "" | Output directory name |
| `-v, --version` | PythonVersion | (3, 12) | Python version to compile as |
| `-p, --processes` | Integer | CPU count | Number of parallel processes |
| `-d, --prefix` | Path | /tmp/cflow_test | Base directory for all output |
| `-g, --graph` | Flag | None | Enable CFG visualization |
| `-j, --jsonout` | Flag | False | Enable JSON output format |
| `-f, --graph-format` | String | jpg | Output format for CFG graphs |

Sources: [dev_scripts/cflow.py:143-151]()

### Processing Modes

The `cflow.py` tool supports three distinct processing modes based on input type:

1. **Single File Mode**: Process individual `.py` files with immediate output
2. **Directory Mode**: Batch process all Python files in a directory
3. **File List Mode**: Process files listed in a text file

```mermaid
flowchart TD
    INPUT_CHECK["Input Type Check"]
    
    subgraph "Single File Processing"
        SINGLE_FILE["input.is_file() && .py"]
        TEMP_DIR["TemporaryDirectory()"]
        SINGLE_RUN["run() single file"]
        PRINT_RESULTS["print_results()"]
    end
    
    subgraph "Batch Processing"
        IS_DIR["input.is_dir()"]
        IS_LIST["File list text"]
        FILES_ITER["files = list(input.iterdir())"]
        LIST_READ["files = input.read_text().split()"]
        MULTIPROC_POOL["multiprocessing.Pool()"]
        PROGRESS_BAR["Progress tracking"]
        BATCH_RESULTS["results.json output"]
    end
    
    INPUT_CHECK --> SINGLE_FILE
    INPUT_CHECK --> IS_DIR
    INPUT_CHECK --> IS_LIST
    
    SINGLE_FILE --> TEMP_DIR
    TEMP_DIR --> SINGLE_RUN
    SINGLE_RUN --> PRINT_RESULTS
    
    IS_DIR --> FILES_ITER
    IS_LIST --> LIST_READ
    FILES_ITER --> MULTIPROC_POOL
    LIST_READ --> MULTIPROC_POOL
    MULTIPROC_POOL --> PROGRESS_BAR
    PROGRESS_BAR --> BATCH_RESULTS
```

Sources: [dev_scripts/cflow.py:170-221]()

## Result Processing and Analysis

The development tools provide comprehensive result analysis and reporting capabilities through multiple output formats.

### Result Classification System

The `Result` enum provides four distinct outcome categories for systematic analysis:

```mermaid
graph TD
    subgraph "Result Classification"
        SUCCESS["Result.Success<br/>All equivalence checks pass"]
        FAILURE["Result.Failure<br/>Equivalence check failures"]
        ERROR["Result.Error<br/>Runtime exceptions"]
        COMPILE_ERROR["Result.CompileError<br/>Compilation failures"]
    end
    
    subgraph "Processing Flow"
        RUN_FUNC["run() function"]
        EQUIV_CHECK["compare_pyc()"]
        EXCEPTION_CATCH["Exception handling"]
        COMPILE_CATCH["CompileError/SyntaxError"]
    end
    
    RUN_FUNC --> EQUIV_CHECK
    EQUIV_CHECK --> SUCCESS
    EQUIV_CHECK --> FAILURE
    RUN_FUNC --> EXCEPTION_CATCH
    RUN_FUNC --> COMPILE_CATCH
    EXCEPTION_CATCH --> ERROR
    COMPILE_CATCH --> COMPILE_ERROR
```

Sources: [dev_scripts/cflow.py:29-34](), [dev_scripts/cflow.py:83-91]()

### Output Formats

The tools support multiple output formats for different use cases:

| Format | Function | Purpose |
|--------|----------|---------|
| Console Display | `print_results()` | Interactive development and debugging |
| JSON Reports | `equivalence_report_json()` | Automated testing and CI integration |
| Progress Tracking | Rich Progress Bars | Batch processing monitoring |
| Results Summary | `results.json` | Statistical analysis and archival |

Sources: [dev_scripts/cflow.py:98-128](), [dev_scripts/cflow.py:155-166]()

## Dataset Generation Pipeline

The dataset generation system converts Python source and bytecode pairs into CSV format suitable for machine learning model training.

```mermaid
graph TD
    subgraph "Dataset Structure"
        TRAIN["train/ split"]
        TEST["test/ split"] 
        VALID["valid/ split"]
    end
    
    subgraph "CSV Generation Process"
        SOURCE_PATH["Source .py files"]
        PYC_PATH["Compiled .pyc files"]
        GLOBAL_MASKER["create_global_masker()"]
        MASK_SOURCE["mask_source()"]
        GET_LNO_INSTS["bc.get_lno_insts()"]
    end
    
    subgraph "CSV Output Types"
        SEGMENTATION_CSV["Segmentation CSV<br/>source, bytecode, boundary, file"]
        STATEMENT_CSV["Statement CSV<br/>source, bytecode, file"]
    end
    
    subgraph "Processing Functions"
        CREATE_DATASET["create_csv_dataset()"]
        WRITE_CSVS["write_csvs()"]
        BYTECODE2CSV["bytecode2csv()"]
        EXCEPTION_WRAPPER["bytecode2csv_exception_wrapper()"]
    end
    
    TRAIN --> CREATE_DATASET
    TEST --> CREATE_DATASET
    VALID --> CREATE_DATASET
    
    CREATE_DATASET --> WRITE_CSVS
    WRITE_CSVS --> BYTECODE2CSV
    BYTECODE2CSV --> EXCEPTION_WRAPPER
    
    SOURCE_PATH --> GLOBAL_MASKER
    PYC_PATH --> GLOBAL_MASKER
    GLOBAL_MASKER --> MASK_SOURCE
    MASK_SOURCE --> GET_LNO_INSTS
    
    GET_LNO_INSTS --> SEGMENTATION_CSV
    GET_LNO_INSTS --> STATEMENT_CSV
```

Sources: [dev_scripts/dataset_generation/bytecode2csv.py:24-30](), [dev_scripts/dataset_generation/bytecode2csv.py:110-216]()

### CSV Schema and Data Processing

The dataset generation creates two types of CSV files with specific schemas optimized for different ML tasks:

#### Segmentation CSV Schema
- **source**: Segmented source lines joined with `" <SEP> "`
- **bytecode**: Model-view bytecode instructions joined with `" <SEP> "`
- **boundary**: BIE notation for bytecode boundaries ("B", "I", "E")
- **file**: Source file path for traceability

#### Statement CSV Schema  
- **source**: Individual normalized source statements
- **bytecode**: Corresponding bytecode instructions
- **file**: Source file path for traceability

Sources: [dev_scripts/dataset_generation/bytecode2csv.py:18-22](), [dev_scripts/dataset_generation/bytecode2csv.py:181-214]()

## Development Utilities

### File Management and Processing

The development tools include sophisticated file management utilities for handling complex processing workflows:

| Function | Purpose | Key Features |
|----------|---------|-------------|
| `get_unused()` | Generate unique output paths | Automatic numbering, collision avoidance |
| `edit_pyc_lines()` | Bytecode line number correction | Version-specific fixes for 3.10, 3.12+ |
| `timeout_handler()` | Process timeout management | 30-second timeouts for safety |

Sources: [dev_scripts/cflow.py:131-141](), [dev_scripts/cflow.py:36-57](), [dev_scripts/dataset_generation/bytecode2csv.py:94-107]()

### Multiprocessing and Progress Tracking

The tools implement robust multiprocessing capabilities with comprehensive progress tracking:

```mermaid
graph LR
    subgraph "Process Management"
        POOL_CHECK["processes > 1 check"]
        MP_POOL["multiprocessing.Pool()"]
        NO_POOL["NoPool fallback"]
    end
    
    subgraph "Progress Tracking"
        PROGRESS_BAR["Rich Progress Bar"]
        TASK_FIELDS["success/processed/srate fields"]
        IMAP_UNORDERED["pool.imap_unordered()"]
        UPDATE_PROGRESS["progress_bar.update()"]
    end
    
    subgraph "Result Aggregation"
        RESULTS_DICT["defaultdict(list)"]
        DIR_MAP["File to directory mapping"]
        SUCCESS_RATE["Success rate calculation"]
        JSON_OUTPUT["results.json export"]
    end
    
    POOL_CHECK --> MP_POOL
    POOL_CHECK --> NO_POOL
    MP_POOL --> PROGRESS_BAR
    PROGRESS_BAR --> TASK_FIELDS
    TASK_FIELDS --> IMAP_UNORDERED
    IMAP_UNORDERED --> UPDATE_PROGRESS
    UPDATE_PROGRESS --> RESULTS_DICT
    RESULTS_DICT --> DIR_MAP
    DIR_MAP --> SUCCESS_RATE
    SUCCESS_RATE --> JSON_OUTPUT
```

Sources: [dev_scripts/cflow.py:195-221](), [dev_scripts/cflow.py:155-166]()

---

# Page: Control Flow Analysis Tool

# Control Flow Analysis Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_scripts/cflow.py](dev_scripts/cflow.py)

</details>



The Control Flow Analysis Tool (`dev_scripts/cflow.py`) is a standalone command-line utility for testing and validating the control flow reconstruction system. It processes Python source files through the complete decompilation pipeline and performs equivalence checking to verify reconstruction accuracy.

This tool is primarily used for development, debugging, and batch testing of control flow templates. For information about the core control flow reconstruction system it tests, see [Control Flow Reconstruction](#3). For details on the equivalence checking mechanism, see [Equivalence Checking](#6.2).

## Tool Architecture

The cflow tool implements a complete testing pipeline that mirrors the main PyLingual decompilation process:

```mermaid
flowchart TD
    CLI["`**main()**
    Click CLI Interface`"] --> Input{"`**Input Type**`"}
    
    Input -->|Single File| SingleFile["`**Single File Mode**
    Direct processing`"]
    Input -->|Directory/List| BatchMode["`**Batch Mode**
    Multiprocessing`"]
    
    SingleFile --> Run["`**run()**
    Core processing function`"]
    BatchMode --> Pool["`**multiprocessing.Pool**
    Parallel execution`"]
    Pool --> Run
    
    Run --> Normalize["`**normalize_source()**
    Source preprocessing`"]
    Normalize --> Compile1["`**compile_version()**
    Original bytecode`"]
    Compile1 --> EditPyc["`**edit_pyc_lines()**
    Line number fixes`"]
    EditPyc --> CFRecon["`**bc_to_cft()**
    Control flow reconstruction`"]
    CFRecon --> SourceGen["`**SourceContext()**
    Generate reconstructed source`"]
    SourceGen --> Compile2["`**compile_version()**
    Reconstructed bytecode`"]
    Compile2 --> EquivCheck["`**compare_pyc()**
    Equivalence checking`"]
    
    EquivCheck --> Results["`**Result Enum**
    Success/Failure/Error`"]
    
    Results --> Output{"`**Output Mode**`"}
    Output -->|Console| Console["`**print_results()**
    Rich console output`"]
    Output -->|JSON| JSON["`**equivalence_report_json()**
    Structured output`"]
    Output -->|Visualization| Graph["`**CFG.enable_graphing()**
    Graph generation`"]
```

Sources: [dev_scripts/cflow.py:1-225]()

## Command Line Interface

The tool provides a comprehensive CLI built with Click for flexible testing scenarios:

```mermaid
flowchart LR
    Args["`**CLI Arguments**`"] --> Input["`**input: Path**
    File or directory`"]
    Args --> Output["`**output: str**
    Output path`"]
    
    Options["`**CLI Options**`"] --> Version["`**--version (-v)**
    PythonVersion target`"]
    Options --> Processes["`**--processes (-p)**
    Multiprocessing count`"]
    Options --> Prefix["`**--prefix (-d)**
    Base output directory`"]
    Options --> Graph["`**--graph (-g)**
    Enable CFG visualization`"]
    Options --> JsonOut["`**--jsonout (-j)**
    JSON output format`"]
    Options --> GraphFormat["`**--graph-format (-f)**
    Visualization format`"]
```

Sources: [dev_scripts/cflow.py:143-152]()

### Usage Examples

| Mode | Command | Purpose |
|------|---------|---------|
| Single File | `python cflow.py input.py` | Test one file with console output |
| Batch Directory | `python cflow.py /path/to/tests/` | Process all files in directory |
| JSON Output | `python cflow.py input.py -j` | Get structured results |
| With Graphs | `python cflow.py input.py -g` | Generate CFG visualizations |
| Multi-version | `python cflow.py input.py -v 3.11` | Test specific Python version |

Sources: [dev_scripts/cflow.py:143-152]()

## Core Processing Pipeline

The `run()` function implements the complete testing workflow:

### Processing Steps

```mermaid
sequenceDiagram
    participant F as "File Input"
    participant N as "normalize_source()"
    participant C1 as "compile_version()"
    participant E as "edit_pyc_lines()"
    participant BC as "bc_to_cft()"
    participant SC as "SourceContext()"
    participant C2 as "compile_version()"
    participant EQ as "compare_pyc()"
    
    F->>N: Raw source code
    N->>C1: Normalized source
    C1->>E: Original bytecode
    E->>BC: Edited bytecode
    BC->>SC: Control flow templates
    SC->>C2: Reconstructed source
    C2->>EQ: Reconstructed bytecode
    EQ->>F: Equivalence results
```

Sources: [dev_scripts/cflow.py:59-92]()

### Bytecode Line Number Processing

The tool includes version-specific bytecode editing to ensure accurate line number mapping:

| Python Version | Processing Function | Purpose |
|----------------|-------------------|---------|
| 3.10 | `pyc.replace_duplicated_returns10()` | Handle duplicate return statements |
| 3.12+ | `pyc.replace_duplicated_returns12()` | Handle newer return handling |
| All | `edit_pyc_lines()` | Fix line number assignments |

The line number processing ensures that segmentation models correctly identify statement boundaries by setting `starts_line` attributes appropriately.

Sources: [dev_scripts/cflow.py:36-57]()

## Result Classification

The tool categorizes processing outcomes using a structured enum system:

```mermaid
graph TD
    Result["`**Result Enum**`"] --> Success["`**Success**
    All equivalence checks passed`"]
    Result --> Failure["`**Failure**
    Some equivalence checks failed`"]
    Result --> Error["`**Error**
    Exception during processing`"]
    Result --> CompileError["`**CompileError**
    Source compilation failed`"]
    
    Success --> SuccessData["`**Success Data**
    - All TestResult.success = True
    - Complete reconstruction
    - Bytecode equivalence`"]
    
    Failure --> FailureData["`**Failure Data**
    - Some TestResult.success = False
    - Partial reconstruction
    - Equivalence mismatches`"]
```

Sources: [dev_scripts/cflow.py:29-34](), [dev_scripts/cflow.py:86]()

## Output Formats

### Console Output

The tool provides rich console output with source code comparison and detailed equivalence reports:

```mermaid
flowchart TD
    PrintResults["`**print_results()**`"] --> OrigFile["`**Original File**
    Green bold header
    Source code display`"]
    PrintResults --> ReconFile["`**Reconstructed File**
    Green bold header
    Generated source display`"]
    PrintResults --> EquivReport["`**Equivalence Report**
    Per-function results
    Red highlighting for failures`"]
    
    EquivReport --> SuccessFunc["`**Successful Functions**
    Normal styling`"]
    EquivReport --> FailFunc["`**Failed Functions**
    Red bold underline`"]
```

Sources: [dev_scripts/cflow.py:98-115]()

### JSON Output

For batch processing and integration, the tool provides structured JSON results:

| Field | Type | Description |
|-------|------|-------------|
| `file` | string | Input file path |
| `version` | string | Python version used |
| `name` | string | Function or error name |
| `status` | string | "true", "false", or "error" |

Sources: [dev_scripts/cflow.py:117-129]()

## Batch Processing

The tool supports efficient batch processing with multiprocessing and progress tracking:

```mermaid
graph TD
    BatchInput{"`**Input Type**`"} --> DirInput["`**Directory**
    list(input.iterdir())`"]
    BatchInput --> ListInput["`**File List**
    Read from text file`"]
    
    DirInput --> Pool["`**multiprocessing.Pool**
    processes parameter`"]
    ListInput --> Pool
    
    Pool --> Progress["`**Rich Progress Bar**
    - Task progress
    - Success count
    - Success rate
    - Time tracking`"]
    
    Progress --> Results["`**Results Collection**
    defaultdict by Result type`"]
    Results --> Summary["`**Final Summary**
    - Count by result type
    - Success percentage
    - JSON output file`"]
```

### Progress Tracking

The batch mode includes comprehensive progress tracking with Rich:

| Column | Data | Purpose |
|--------|------|---------|
| Description | Task name | Identify current operation |
| Progress Bar | Visual progress | Show completion percentage |
| Count | N/M format | Files processed vs total |
| Percentage | Numeric percent | Completion percentage |
| Time Elapsed | Duration | How long running |
| Time Remaining | Estimate | Expected completion time |
| Success Rate | Live percentage | Current success rate |

Sources: [dev_scripts/cflow.py:155-166](), [dev_scripts/cflow.py:200-213]()

## Integration with PyLingual Systems

The cflow tool integrates with multiple PyLingual subsystems:

```mermaid
graph TD
    CFlow["`**dev_scripts/cflow.py**
    Control Flow Analysis Tool`"] --> CFG["`**pylingual.control_flow_reconstruction.cfg**
    CFG class`"]
    CFlow --> Structure["`**pylingual.control_flow_reconstruction.structure**
    bc_to_cft function`"]
    CFlow --> SourceCtx["`**pylingual.control_flow_reconstruction.source**
    SourceContext class`"]
    CFlow --> ByteCode["`**pylingual.editable_bytecode**
    PYCFile class`"]
    CFlow --> EquivCheck["`**pylingual.equivalence_check**
    compare_pyc function`"]
    CFlow --> Version["`**pylingual.utils.version**
    PythonVersion handling`"]
    CFlow --> Compile["`**pylingual.utils.generate_bytecode**
    compile_version function`"]
    CFlow --> Normalize["`**dataset_generation.normalize_source**
    normalize_source function`"]
    
    CFG --> Visualization["`**CFG.enable_graphing()**
    Graph output support`"]
```

Sources: [dev_scripts/cflow.py:18-26]()

This tool serves as a comprehensive testing harness for the control flow reconstruction system, providing both individual file analysis and batch validation capabilities essential for development and quality assurance of the PyLingual decompiler.

---

# Page: Dataset Generation

# Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_scripts/dataset_generation/bytecode2csv.py](dev_scripts/dataset_generation/bytecode2csv.py)

</details>



This system converts Python source code and bytecode file pairs into machine learning training datasets in CSV format. The generated datasets support both bytecode segmentation models (which identify statement boundaries) and statement translation models (which convert bytecode sequences to source statements). 

For information about how these datasets are used during decompilation, see [Machine Learning Components](#5). For details on the masking techniques applied during dataset generation, see [Bytecode Masking](#5.1).

## Purpose and Architecture

The dataset generation system processes collections of Python source (.py) and compiled bytecode (.pyc) file pairs to create two complementary ML training datasets:

```mermaid
graph TD
    A["Source Code (.py)"] --> C["bytecode2csv()"]
    B["Bytecode (.pyc)"] --> C
    C --> D["Global Masking"]
    D --> E["Line-based Segmentation"]
    E --> F["Segmentation Dataset"]
    E --> G["Statement Dataset"]
    
    F --> H["CSV: source | bytecode | boundary | file"]
    G --> I["CSV: source | bytecode | file"]
    
    subgraph "Processing Steps"
        J["Version-specific Patches"]
        K["Dummy Decorator Removal"]
        L["Mask Normalization"]
        M["Jump Target Fixing"]
    end
    
    D --> J
    J --> K
    K --> L
    L --> M
```

**Dataset Generation System Components**

Sources: [dev_scripts/dataset_generation/bytecode2csv.py:1-217]()

## Data Processing Pipeline

The core processing flow transforms source/bytecode pairs through several normalization and filtering stages:

```mermaid
flowchart TD
    A["create_csv_dataset()"] --> B["write_csvs()"]
    B --> C["Multiprocessing Pool"]
    C --> D["bytecode2csv_exception_wrapper()"]
    D --> E["bytecode2csv()"]
    
    subgraph "Per File Processing"
        E --> F["PYCFile Loading"]
        F --> G["Version-specific Patches"]
        G --> H["create_global_masker()"]
        H --> I["mask_source()"]
        I --> J["Line Number Mapping"]
        J --> K["Segmentation Row Generation"]
        J --> L["Statement Row Generation"]
    end
    
    K --> M["CSV Writer: segmentation"]
    L --> N["CSV Writer: statement"]
    
    subgraph "Filtering & Normalization"
        O["Dummy Decorator Removal"]
        P["Empty Line Filtering"]
        Q["Mask Order Normalization"]
        R["Jump Target Fixing"]
    end
    
    L --> O
    O --> P
    P --> Q
    Q --> R
    R --> N
```

**Core Processing Functions**

| Function | Purpose | Location |
|----------|---------|----------|
| `create_csv_dataset()` | Main entry point, processes train/test/valid splits | [bytecode2csv.py:24-30]() |
| `write_csvs()` | Manages CSV writing with row limits and multiprocessing | [bytecode2csv.py:32-92]() |
| `bytecode2csv()` | Core conversion logic for individual file pairs | [bytecode2csv.py:110-216]() |
| `csv_writer()` | Generator for CSV writers with automatic file rotation | [bytecode2csv.py:42-55]() |

Sources: [dev_scripts/dataset_generation/bytecode2csv.py:24-92](), [dev_scripts/dataset_generation/bytecode2csv.py:110-216]()

## Output Dataset Formats

The system generates two distinct CSV datasets with different schemas and purposes:

### Segmentation Dataset
Maps complete source files to bytecode sequences with boundary markers for training segmentation models:

```mermaid
graph LR
    A["Full Source"] --> B["Segmented Bytecode"]
    B --> C["Boundary Markers"]
    
    subgraph "CSV Schema"
        D["source: Full source text with <SEP> separators"]
        E["bytecode: Complete bytecode sequence with <SEP> separators"] 
        F["boundary: B/I/E markers for Begin/Inside/End of statements"]
        G["file: Source file path"]
    end
    
    A --> D
    B --> E
    C --> F
```

**Boundary Encoding**: Uses `B` (begin), `I` (inside), `E` (end) markers to indicate statement boundaries within bytecode sequences.

### Statement Dataset  
Maps individual source statements to corresponding bytecode sequences for training translation models:

```mermaid
graph LR
    A["Individual Source Lines"] --> B["Corresponding Bytecode"]
    
    subgraph "CSV Schema" 
        C["source: Single masked source statement"]
        D["bytecode: Corresponding bytecode sequence with <SEP> separators"]
        E["file: Source file path"]
    end
    
    A --> C
    B --> D
```

**Header Constants**:
- `CSV_SGMT_HEADER = ["source", "bytecode", "boundary", "file"]`
- `CSV_STMT_HEADER = ["source", "bytecode", "file"]`

Sources: [dev_scripts/dataset_generation/bytecode2csv.py:18-21](), [dev_scripts/dataset_generation/bytecode2csv.py:169-214]()

## Python Version Handling

The system handles multiple Python versions with specific patches and processing differences:

```mermaid
graph TD
    A["Python Version Detection"] --> B{"Version Check"}
    
    B -->|"<= 3.7"| C["Dummy Decorator Handling"]
    B -->|"== 3.10"| D["replace_duplicated_returns10()"]  
    B -->|">= 3.12"| E["replace_duplicated_returns12()"]
    
    C --> F["_patch_dummy_decorator()"]
    C --> G["Filter Dummy Lines"]
    
    subgraph "Version-Specific Processing"
        H["Different Line Number Indexing"]
        I["Bytecode Instruction Differences"]
        J["Source Masking Variations"]
    end
    
    D --> H
    E --> H
    F --> H
    H --> I
    I --> J
```

**Version-Specific Logic**:

| Python Version | Special Handling |
|----------------|------------------|
| ≤ 3.7 | Dummy decorator removal, adjusted line indexing | 
| 3.10 | `replace_duplicated_returns10()` patch |
| ≥ 3.12 | `replace_duplicated_returns12()` patch |

Sources: [dev_scripts/dataset_generation/bytecode2csv.py:116-135](), [dev_scripts/dataset_generation/bytecode2csv.py:152-162]()

## Filtering and Normalization

The system applies extensive filtering to ensure high-quality training data:

```mermaid
graph TD
    A["Raw Statement Data"] --> B{"Filtering Checks"}
    
    B -->|"Empty/None"| C["Skip"]
    B -->|"Pass/Ellipsis + Return"| D["Skip"] 
    B -->|"String-only (non-docstring)"| E["Skip"]
    B -->|"Source masks ⊄ Bytecode masks"| F["Skip"]
    B -->|"Valid"| G["Normalization"]
    
    G --> H["Mask Order Normalization"]
    H --> I["Jump Target Fixing"] 
    I --> J["Include in Dataset"]
    
    subgraph "Normalization Steps"
        K["mask_regex.sub() for consistent ordering"]
        L["fix_jump_targets() for bytecode"]
        M["elif → if conversion"]
    end
    
    H --> K
    I --> L
    G --> M
```

**Key Filtering Rules**:
- Skip empty lines and `None` statements
- Skip filler statements (`pass`, `...`) that only generate returns  
- Skip string literals that aren't docstrings
- Ensure source masks are subset of bytecode masks
- Convert `elif` to `if` for consistency

Sources: [dev_scripts/dataset_generation/bytecode2csv.py:183-214]()

## Performance and Error Handling

The system uses multiprocessing with robust error handling and timeout protection:

```mermaid
graph TD
    A["multiprocessing.Pool"] --> B["imap_unordered()"]
    B --> C["bytecode2csv_exception_wrapper()"]
    
    C --> D["30-second Timeout"]
    C --> E["Exception Capture"]
    
    D -->|"Success"| F["Return Results"]
    D -->|"Timeout"| G["TimeoutError"]
    E --> H["Log and Continue"]
    
    subgraph "Progress Tracking"
        I["tqdm Progress Bar"]
        J["Failure Count"]
        K["File Processing Stats"]
    end
    
    F --> I
    G --> J
    H --> J
    I --> K
```

**Error Handling Features**:
- 30-second timeout per file using `signal.alarm()`
- Exception wrapper captures all errors without stopping processing
- Progress bar shows completion status and failure count
- Failed files are logged but don't halt the entire process

Sources: [dev_scripts/dataset_generation/bytecode2csv.py:74-91](), [dev_scripts/dataset_generation/bytecode2csv.py:94-108]()