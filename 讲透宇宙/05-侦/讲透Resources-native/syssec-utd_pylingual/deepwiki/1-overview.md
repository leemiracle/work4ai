<!-- source: DeepWiki mcp.deepwiki.com · repo syssec-utd/pylingual · page 1 Overview · fetched 2026-11-16 -->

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

