<!-- source: DeepWiki mcp.deepwiki.com · repo BinaryAnalysisPlatform/bap · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [_tags.in](_tags.in)
- [configure](configure)
- [lib/bap_core_theory/bap_core_theory_pass.ml](lib/bap_core_theory/bap_core_theory_pass.ml)
- [lib/bap_types/bap_bil.ml](lib/bap_types/bap_bil.ml)
- [lib/bap_types/bap_exp.ml](lib/bap_types/bap_exp.ml)
- [lib/bap_types/bap_exp.mli](lib/bap_types/bap_exp.mli)
- [lib/bap_types/bap_helpers.ml](lib/bap_types/bap_helpers.ml)
- [lib/bap_types/bap_helpers.mli](lib/bap_types/bap_helpers.mli)
- [lib/bap_types/bap_size.ml](lib/bap_types/bap_size.ml)
- [myocamlbuild.ml.in](myocamlbuild.ml.in)
- [oasis/common.ocamlbuild.ml.in](oasis/common.ocamlbuild.ml.in)
- [oasis/common.setup.ml.in](oasis/common.setup.ml.in)
- [oasis/ida.setup.ml.in](oasis/ida.setup.ml.in)
- [oasis/llvm.ocamlbuild.ml.in](oasis/llvm.ocamlbuild.ml.in)
- [oasis/llvm.tags.in](oasis/llvm.tags.in)
- [plugins/bil/bil_semantics.ml](plugins/bil/bil_semantics.ml)
- [setup.ml.in](setup.ml.in)
- [tools/oasis_sections.ml](tools/oasis_sections.ml)

</details>



This document provides an introduction to using the Binary Analysis Platform (BAP), covering basic concepts, initial setup, and fundamental usage patterns. It serves as the entry point for new users to understand BAP's architecture and begin performing binary analysis tasks.

For detailed installation instructions and build system configuration, see [Installation and Build System](#2.1). For comprehensive command-line usage and tool options, see [Command Line Tools](#2.2).

## BAP Overview and Key Concepts

BAP is a comprehensive binary analysis framework that transforms raw binary files into structured, analyzable representations through a multi-stage processing pipeline. The platform provides both command-line tools and programmatic APIs for reverse engineering, vulnerability analysis, and program understanding tasks.

### Core Architecture

```mermaid
graph TB
    subgraph "User Interface"
        CLI["bap command line tool"]
        REPL["baptop interactive REPL"]
        API["Programmatic APIs"]
    end
    
    subgraph "Core Framework"
        PROJECT["Project Management<br/>(bap_project.ml)"]
        KB["Knowledge Base<br/>(bap_knowledge.ml)"]
        THEORY["Core Theory<br/>(bap_core_theory.mli)"]
    end
    
    subgraph "Processing Pipeline"
        LOADERS["Binary Loaders<br/>(LLVM, Raw)"]
        DISASM["Disassembly<br/>(bap_disasm_rec.ml)"]
        LIFTING["Semantic Lifting<br/>(bil_lifter.ml)"]
        IR["Intermediate Representation<br/>(bap_ir.ml)"]
    end
    
    subgraph "Analysis"
        PRIMUS["Primus Framework<br/>(bap_primus.mli)"]
        PLUGINS["Analysis Plugins"]
    end
    
    CLI --> PROJECT
    REPL --> PROJECT
    API --> PROJECT
    
    PROJECT --> KB
    PROJECT --> LOADERS
    LOADERS --> DISASM
    DISASM --> LIFTING
    LIFTING --> IR
    
    KB --> PRIMUS
    IR --> PRIMUS
    PRIMUS --> PLUGINS
```

**BAP System Architecture**: The platform processes binaries through a structured pipeline from loading to analysis, with the Knowledge Base serving as a central repository for facts and the Project API coordinating all operations.

Sources: [lib/bap/bap.mli](), [lib/bap_disasm/bap_disasm_rec.ml](), [plugins/bil/bil_lifter.ml](), [lib/bap_primus/bap_primus.mli]()

### Key Components

| Component | Purpose | Primary Interface |
|-----------|---------|-------------------|
| **Project** | Central orchestration and state management | `bap_project.ml` |
| **Knowledge Base** | Facts storage and incremental computation | `bap_knowledge.ml` |
| **BIL** | Binary Intermediate Language for semantics | `bap_bil.ml` |
| **Primus** | Microexecution and analysis framework | `bap_primus.mli` |
| **Plugins** | Extensible analysis capabilities | Plugin system |

## Basic Workflow

BAP follows a consistent analysis workflow regardless of the specific analysis task:

```mermaid
flowchart LR
    BINARY["Binary File<br/>(ELF, PE, etc.)"]
    LOAD["Load & Parse<br/>create Project"]
    DISASM["Disassemble<br/>extract instructions"]
    LIFT["Lift to BIL<br/>semantic representation"]
    ANALYZE["Analyze<br/>apply plugins/frameworks"]
    OUTPUT["Generate Output<br/>results and reports"]
    
    BINARY --> LOAD
    LOAD --> DISASM
    DISASM --> LIFT
    LIFT --> ANALYZE
    ANALYZE --> OUTPUT
    
    subgraph "bap_project.ml"
        LOAD
    end
    
    subgraph "bap_disasm_rec.ml"
        DISASM
    end
    
    subgraph "bil_lifter.ml"
        LIFT
    end
    
    subgraph "Plugin System"
        ANALYZE
    end
```

**Binary Analysis Workflow**: Every analysis starts with loading a binary into a Project, then proceeds through disassembly, semantic lifting, and analysis phases.

Sources: [lib/bap_types/bap_project.ml](), [lib/bap_disasm/bap_disasm_rec.ml](), [plugins/bil/bil_lifter.ml]()

## Quick Start Guide

### Prerequisites and Build

BAP uses OCaml and requires LLVM for binary loading capabilities. The build system is based on OASIS with OCamlbuild:

```bash
# Configure build (generates setup files)
./configure

# Build the system
make build

# Install libraries and plugins  
make install

# Verify installation
bap --help
```

The [configure]() script processes build options and generates the necessary `setup.ml` and `_oasis` files from templates using [tools/oasis_sections.ml](). The [Makefile]() provides high-level build targets that delegate to the generated `setup.exe`.

### Basic Usage Patterns

**Command Line Analysis:**
```bash
# Basic disassembly and analysis
bap /bin/ls --print

# Run specific analysis plugins
bap /bin/ls --run=primus-lisp

# Generate different output formats
bap /bin/ls --dump=bir --dump=cfg
```

**Interactive Analysis:**
```bash
# Start interactive REPL
baptop

# Load and analyze within REPL
# open Bap.Std;;
# let project = Project.create (Project.Input.file "/bin/ls");;
```

Sources: [Makefile:7-16](), [configure:35-59](), [tools/oasis_sections.ml]()

### Understanding Output

BAP produces structured output through its intermediate representations:

| Representation | Purpose | Key Types |
|----------------|---------|-----------|
| **BIL** | Instruction semantics | `bap_bil.ml`: `stmt`, `exp` |
| **BIR** | Program structure | `bap_ir.ml`: blocks, subroutines |
| **Project** | Complete analysis state | `bap_project.ml`: unified container |

The `bap_helpers.ml` module provides utilities for working with these representations, including type checking via `Type.check` and normalization through `normalize`.

Sources: [lib/bap_types/bap_bil.ml](), [lib/bap_types/bap_helpers.ml:126-155](), [lib/bap_types/bap_helpers.mli:36-41]()

## Core Components Overview

### Knowledge Base System

The Knowledge Base (`bap_knowledge.ml`) serves as BAP's central fact repository, enabling incremental analysis and plugin communication:

```mermaid
graph TB
    subgraph "Knowledge Base Architecture"
        FACTS["Facts Storage<br/>persistent data"]
        RULES["Analysis Rules<br/>inference engine"] 
        AGENTS["Analysis Agents<br/>reliability tracking"]
        PROMISES["Promises<br/>lazy computation"]
    end
    
    subgraph "Plugin Integration"
        P1["Plugin A"]
        P2["Plugin B"] 
        P3["Plugin C"]
    end
    
    subgraph "Core Theory"
        THEORY["bap_core_theory.mli<br/>semantic framework"]
        VALUES["Theory Values<br/>typed computations"]
    end
    
    P1 --> FACTS
    P2 --> FACTS
    P3 --> FACTS
    
    FACTS --> RULES
    RULES --> AGENTS
    AGENTS --> PROMISES
    
    THEORY --> VALUES
    VALUES --> FACTS
```

**Knowledge Base Integration**: The KB enables plugins to share information and build upon each other's results through a structured fact storage system.

Sources: [lib/bap_knowledge/bap_knowledge.ml](), [lib/bap_core_theory/bap_core_theory.mli]()

### BIL Semantic Framework

BIL (Binary Intermediate Language) provides architecture-independent semantic representations. The `bil_semantics.ml` implements core operations:

```mermaid
graph LR
    subgraph "BIL Expression Types"
        VAR["Variables<br/>Var v"]
        INT["Integers<br/>Int w"] 
        BINOP["Binary Ops<br/>BinOp(op,e1,e2)"]
        UNOP["Unary Ops<br/>UnOp(op,e)"]
        LOAD["Memory Load<br/>Load(mem,addr,end,sz)"]
        STORE["Memory Store<br/>Store(mem,addr,val,end,sz)"]
    end
    
    subgraph "BIL Statement Types"  
        MOVE["Assignment<br/>Move(var,exp)"]
        JMP["Jump<br/>Jmp(exp)"]
        IF["Conditional<br/>If(cond,then,else)"]
        WHILE["Loop<br/>While(cond,body)"]
    end
    
    subgraph "Semantic Operations"
        SIMPL["Simplification<br/>bap_helpers.Simpl"]
        NORM["Normalization<br/>bap_helpers.normalize"]
        TYPE["Type Checking<br/>bap_helpers.Type.check"]
    end
    
    VAR --> MOVE
    BINOP --> IF
    LOAD --> SIMPL
    MOVE --> NORM
    IF --> TYPE
```

**BIL Semantic Framework**: BIL expressions and statements provide the foundation for all semantic analysis, with helper modules providing optimization and validation.

Sources: [plugins/bil/bil_semantics.ml:14-46](), [lib/bap_types/bap_bil.ml:61-100](), [lib/bap_types/bap_helpers.ml:306-432]()

## Analysis Execution Models

BAP supports multiple analysis approaches through its plugin architecture:

### Static Analysis
- **Built-in plugins**: Direct analysis of disassembled code
- **Pattern matching**: Structural analysis via `patterns_main.ml`
- **Control flow analysis**: CFG construction in `bap_disasm_rec.ml`

### Dynamic Analysis via Primus
- **Microexecution**: Concrete and symbolic execution
- **Primus Lisp**: Domain-specific analysis language
- **Runtime monitoring**: Program behavior analysis

### Integration Points
The `bap_exp.ml` and `bap_helpers.ml` modules provide the core utilities that both static and dynamic analyses depend on, including expression manipulation, type inference, and semantic transformations.

Sources: [lib/bap_primus/bap_primus.mli](), [plugins/primus_lisp/primus_lisp_main.ml](), [lib/bap_types/bap_exp.ml:304-516]()

## Next Steps

With this foundation, you can proceed to:

1. **[Installation and Build System](#2.1)** - Detailed setup and configuration options
2. **[Command Line Tools](#2.2)** - Comprehensive CLI usage and options  
3. **[Core Framework](#3)** - Deep dive into Project Management, Knowledge Base, and Core Theory
4. **[Binary Processing Pipeline](#4)** - Understanding how BAP loads and processes binaries
5. **[Analysis Frameworks](#6)** - Using Primus and other analysis capabilities

The modular architecture ensures that you can focus on specific aspects of binary analysis while leveraging the full power of BAP's integrated platform.

---

