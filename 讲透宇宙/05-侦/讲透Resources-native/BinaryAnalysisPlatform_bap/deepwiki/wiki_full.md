# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [lib/bap/bap.mli](lib/bap/bap.mli)
- [lib/bap/bap_project.ml](lib/bap/bap_project.ml)
- [lib/bap/bap_project.mli](lib/bap/bap_project.mli)
- [lib/bap_image/bap_image.ml](lib/bap_image/bap_image.ml)
- [lib/bap_image/bap_image.mli](lib/bap_image/bap_image.mli)
- [lib/bap_llvm/bap_llvm_loader.ml](lib/bap_llvm/bap_llvm_loader.ml)
- [oasis/common](oasis/common)
- [oasis/common.omake](oasis/common.omake)
- [tools/opam-release.sh](tools/opam-release.sh)

</details>



This document provides a comprehensive overview of BAP (Binary Analysis Platform), a suite of utilities and libraries that enables analysis of binary programs. BAP is a plugin-based framework developed at Carnegie Mellon University that supports multiple architectures (x86, x86-64, ARM, MIPS, PowerPC) and provides various analysis capabilities including disassembly, lifting, symbolic execution, and microexecution.

For information about getting started with installation and basic usage, see [Getting Started](#2). For details about the plugin system and extensibility, see [Plugin System](#8).

## Purpose and Core Capabilities

BAP transforms binary programs into structured, analyzable representations through a multi-layered architecture. The platform provides:

- **Binary Loading**: Support for multiple file formats (ELF, PE, Mach-O) and raw machine code
- **Disassembly**: Architecture-agnostic instruction analysis with multiple backend support
- **Semantic Lifting**: Translation of machine instructions into intermediate representations
- **Program Analysis**: Static and dynamic analysis frameworks including symbolic execution
- **Extensibility**: Plugin-based architecture allowing custom analyses and tool integration

**BAP System Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["bap Command Line Tool"]
        REPL["baptop Interactive REPL"]
        API["Programmatic API (OCaml/C/Python)"]
    end
    
    subgraph "Core BAP Framework"
        PROJECT["Project Management (bap_project.ml)"]
        STDLIB["BAP Standard Library (Bap.Std)"]
        KB["Knowledge Base (bap_knowledge)"]
        THEORY["Core Theory (bap_core_theory)"]
    end
    
    subgraph "Plugin System"
        LOADER["Plugin Loader (bap_plugins)"]
        BUILTIN["Built-in Plugins"]
        EXTERNAL["External Plugins"]
    end
    
    subgraph "Analysis Frameworks"
        PRIMUS["Primus Microexecution (bap_primus)"]
        LISP["Primus Lisp"]
        DISASM["Disassembly & CFG"]
    end
    
    subgraph "Binary Processing Pipeline"
        LOADERS["Image Loaders"]
        LIFTING["Instruction Lifting"]
        IR["Intermediate Representation"]
        MEMORY["Memory Management (bap_memory)"]
    end
    
    subgraph "Architecture Support"
        TARGETS["Target Definitions"]
        ABI["C ABI Support (bap_c_abi)"]
        ARCH["Architecture Models"]
    end
    
    subgraph "External Tool Integration"
        LLVM["LLVM Backend"]
        IDA["IDA Pro Integration"]
        R2["Radare2 Integration"]
        GHIDRA["Ghidra Integration"]
    end
    
    CLI --> PROJECT
    REPL --> STDLIB
    API --> STDLIB
    
    PROJECT --> KB
    PROJECT --> THEORY
    STDLIB --> KB
    
    LOADER --> BUILTIN
    LOADER --> EXTERNAL
    PROJECT --> LOADER
    
    PRIMUS --> KB
    PRIMUS --> THEORY
    LISP --> PRIMUS
    DISASM --> KB
    
    LOADERS --> MEMORY
    LIFTING --> IR
    MEMORY --> IR
    PROJECT --> LOADERS
    
    TARGETS --> THEORY
    ABI --> TARGETS
    ARCH --> TARGETS
    
    LLVM --> LOADERS
    IDA --> EXTERNAL
    R2 --> EXTERNAL
    GHIDRA --> LOADERS
```

Sources: [lib/bap/bap.mli:14-52](), [lib/bap_project/bap_project.ml:1-40](), [README.md:15-25]()

## Layered Architecture

BAP follows a four-layer architecture as described in the main library interface, with the `Project` module serving as the central orchestrator:

**BAP Layered Architecture**

```mermaid
graph TD
    subgraph "Project Layer"
        PROJECT["Project (bap_project.ml)"]
        INPUT["Input.t"]
        STATE["State.t"]
        PASSES["Analysis Passes"]
    end
    
    subgraph "Semantic Analysis Layer"
        PROGRAM["Program term"]
        SUB["Sub term"]
        BLK["Blk term"]
        DEF["Def term"]
        JMP["Jmp term"]
        PHI["Phi term"]
        ARG["Arg term"]
    end
    
    subgraph "Disassembly Layer"
        DISASM["Disasm.t"]
        BLOCK["Block.t"]
        INSN["Insn.t"]
        CFG["Graphs.Cfg"]
        SYMTAB["Symtab.t"]
    end
    
    subgraph "Memory Model Layer"
        IMAGE["Image.t (bap_image.ml)"]
        MEMORY["Memory.t"]
        MEMMAP["Memmap.t"]
        TABLE["Table.t"]
        SEGMENT["Segment.t"]
        SYMBOL["Symbol.t"]
    end
    
    subgraph "Foundation Layer"
        BIL["BIL (Binary Intermediate Language)"]
        VAR["Var.t"]
        EXP["Exp.t"]
        STMT["Stmt.t"]
        BITVECTOR["Bitvector.t"]
        VALUE["Value.t"]
        DICT["Dict.t"]
    end
    
    PROJECT --> PROGRAM
    PROJECT --> DISASM
    PROJECT --> IMAGE
    
    PROGRAM --> SUB
    SUB --> BLK
    BLK --> DEF
    BLK --> JMP
    BLK --> PHI
    SUB --> ARG
    
    DISASM --> BLOCK
    DISASM --> CFG
    BLOCK --> INSN
    
    IMAGE --> MEMORY
    IMAGE --> SEGMENT
    IMAGE --> SYMBOL
    MEMORY --> MEMMAP
    MEMMAP --> TABLE
    
    INSN --> BIL
    BIL --> VAR
    BIL --> EXP
    BIL --> STMT
    EXP --> BITVECTOR
    MEMMAP --> VALUE
    VALUE --> DICT
```

Sources: [lib/bap/bap.mli:14-125](), [lib/bap_project/bap_project.ml:157-163](), [lib/bap_image/bap_image.mli:10-46]()

### Foundation Layer

The foundation layer defines BAP's core data structures and the Binary Intermediate Language (BIL):

| Component | Type | Description |
|-----------|------|-------------|
| `Arch.t` | Architecture | Computer architecture specification |
| `Var.t` | Variable | BIL variables with type information |
| `Exp.t` | Expression | BIL expression sub-language |
| `Stmt.t` | Statement | BIL statements for instruction semantics |
| `Bitvector.t` | Bitvector | Fixed-width bit sequences |
| `Value.t` | Universal Value | Extensible variant type |
| `Dict.t` | Dictionary | Extensible record type |

Sources: [lib/bap/bap.mli:127-211]()

### Memory Model Layer

This layer handles binary file loading and memory representation:

- **`Image.t`**: Represents a loaded binary with segments, symbols, and metadata
- **`Memory.t`**: Contiguous arrays of bytes indexed by absolute addresses  
- **`Memmap.t`**: Mapping from memory regions to arbitrary data with duplicates allowed
- **`Table.t`**: Mapping from memory regions to data without overlaps

Sources: [lib/bap/bap.mli:213-234](), [lib/bap_image/bap_image.ml:230-243]()

### Disassembly Layer

Handles instruction decoding and control flow analysis:

- **`Disasm.t`**: Complete disassembly result with CFG
- **`Block.t`**: Basic blocks containing instruction sequences
- **`Insn.t`**: Individual machine instructions with BIL semantics
- **`Graphs.Cfg`**: Control flow graph representation

Sources: [lib/bap/bap.mli:236-324]()

### Semantic Analysis Layer

Provides the BAP Intermediate Representation (BIR) with concrete terms:

- **`Program.t`**: Complete program representation
- **`Sub.t`**: Subroutines with arguments and basic blocks
- **`Blk.t`**: Basic blocks with phi nodes, definitions, and jumps
- **Term identity**: Each term has a unique identifier (`tid`) that persists across transformations

Sources: [lib/bap/bap.mli:326-428]()

## Binary Processing Pipeline

The binary analysis pipeline transforms input files through multiple stages:

**Binary Processing Pipeline**

```mermaid
flowchart LR
    subgraph "Input Sources"
        BINARY["Binary Files (ELF, PE, Mach-O)"]
        RAW["Raw Machine Code"]
        MEMORY_DUMP["Memory Dumps"]
    end
    
    subgraph "Loading & Image Processing"
        LLVM_LOADER["LLVM Loader (bap_llvm_loader.ml)"]
        RAW_LOADER["Raw Loader"]
        IMAGE["Image.t (bap_image.ml)"]
        SPEC["Ogre.doc"]
    end
    
    subgraph "Disassembly Layer"
        BACKENDS["Disassembler Backends"]
        LLVM_DIS["LLVM Disassembler"]
        IDA_DIS["IDA Disassembler"]
        BASIC_INSN["Basic Instructions"]
    end
    
    subgraph "Lifting & Semantics"
        BIL_LIFTER["BIL Lifter"]
        SEMANTICS["Instruction Semantics"]
        IR_LIFT["IR Lifting (bap_sema_lift)"]
        BIR["BAP IR"]
    end
    
    subgraph "Analysis & Knowledge"
        KB_FACTS["Knowledge Base Facts"]
        CFG_BUILD["CFG Construction (bap_disasm_rec)"]
        SYMTAB_BUILD["Symbol Table (bap_disasm_symtab)"]
        PROJECT_OUT["Project.t (bap_project.ml)"]
    end
    
    BINARY --> LLVM_LOADER
    RAW --> RAW_LOADER
    MEMORY_DUMP --> RAW_LOADER
    
    LLVM_LOADER --> IMAGE
    RAW_LOADER --> IMAGE
    IMAGE --> SPEC
    
    SPEC --> BACKENDS
    BACKENDS --> LLVM_DIS
    BACKENDS --> IDA_DIS
    LLVM_DIS --> BASIC_INSN
    IDA_DIS --> BASIC_INSN
    
    BASIC_INSN --> BIL_LIFTER
    BIL_LIFTER --> SEMANTICS
    SEMANTICS --> IR_LIFT
    IR_LIFT --> BIR
    
    BIR --> KB_FACTS
    BASIC_INSN --> CFG_BUILD
    CFG_BUILD --> SYMTAB_BUILD
    KB_FACTS --> PROJECT_OUT
    SYMTAB_BUILD --> PROJECT_OUT
```

Sources: [lib/bap_llvm/bap_llvm_loader.ml:1-50](), [lib/bap_image/bap_image.ml:386-412](), [lib/bap_project/bap_project.ml:443-484]()

## Project Management System

The `Project` module serves as BAP's central orchestrator, consolidating all analysis information:

```ocaml
type t = {
  main      : unit_info;           (* Primary analysis unit *)
  libraries : library list;        (* Additional library units *)
  storage   : dict;                (* Extensible storage *)
  program   : program term;        (* IR representation *)
  passes    : string list;         (* Applied analysis passes *)
}
```

### Key Project Operations

| Function | Purpose |
|----------|---------|
| `Project.create` | Create project from input source |
| `Project.arch` | Get target architecture |
| `Project.target` | Get target specification |
| `Project.memory` | Get annotated memory map |
| `Project.program` | Get IR program representation |
| `Project.register_pass` | Register analysis pass |

Sources: [lib/bap_project/bap_project.ml:157-163](), [lib/bap_project/bap_project.mli:23-51]()

## Plugin Architecture

BAP employs dependency injection to achieve extensibility without forcing specific implementations:

### Extension Points

| Extension Point | Interface | Purpose |
|----------------|-----------|---------|
| loader | `Image.register_backend` | Add new file formats |
| target | `register_target` | Add new architectures |
| disassembler | C++ interface | Plug in disassemblers |
| symbolizer | `Symbolizer` | Add function name resolution |
| rooter | `Rooter` | Find function entry points |
| brancher | `Brancher` | Resolve jump destinations |
| reconstructor | `Reconstructor` | CFG reconstruction algorithms |
| analysis | `Project.register_pass` | Custom analysis passes |

### Analysis Pass Registration

```ocaml
let register_pass ?(autorun=false) ?(runonce=autorun) ?(deps=[]) ?name main = 
  (* Register analysis function with dependency management *)
```

Sources: [lib/bap/bap.mli:81-96](), [lib/bap_project/bap_project.ml:667-695]()

## Command Line Interface

BAP provides several command-line tools:

| Command | Purpose |
|---------|---------|
| `bap` | Main analysis tool with plugin support |
| `bap disassemble` | Disassemble and analyze binaries |
| `bap objdump` | Linear disassembly (like objdump) |
| `bap mc` | Analyze raw machine code |
| `baptop` | Interactive REPL for exploration |

### Basic Usage Examples

```bash
# Disassemble and analyze a binary
bap /bin/echo -d

# Linear disassembly with assembly and BIL output
bap objdump /bin/echo --show-{insn=asm,bil}

# Analyze raw machine code
bap mc --show-{insn=asm,bil} -- 48 83 ec 08
```

Sources: [README.md:89-125](), [lib/bap/bap.mli:91-119]()

## Knowledge Base Integration

The Knowledge Base serves as a central repository for facts, rules, and incremental computation across all BAP components. It enables sharing of analysis results between different plugins and maintains consistency as new information is discovered.

The `Project.State` type encapsulates disassembly state and subroutine information that can be cached and reused across analysis sessions through the Knowledge Base persistence mechanism.

Sources: [lib/bap_project/bap_project.ml:62-138](), [lib/bap/bap.mli:960-980]()

---

# Page: Getting Started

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

# Page: Installation and Build System

# Installation and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-ghidra/action.yml](.github/actions/install-ghidra/action.yml)
- [.github/workflows/full.yml](.github/workflows/full.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/oasis.yml](.github/workflows/oasis.yml)
- [.github/workflows/opam.yml](.github/workflows/opam.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/weekly-regress.yml](.github/workflows/weekly-regress.yml)
- [Makefile](Makefile)
- [_tags.in](_tags.in)
- [bap-llvm.opam](bap-llvm.opam)
- [bap-primus-symbolic-executor.opam](bap-primus-symbolic-executor.opam)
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
- [tools/install-ghidra.sh](tools/install-ghidra.sh)
- [tools/oasis_sections.ml](tools/oasis_sections.ml)

</details>



This document provides a comprehensive guide to configuring, building, and installing BAP (Binary Analysis Platform) from source. It covers the various installation methods, the configuration system, build process, and dependency management that enables BAP to be built across different platforms and configurations.

For information about the internal details of the build system architecture and OASIS integration, see [Build System Deep Dive](#9.1). For CI/CD pipeline details, see [CI/CD Pipeline](#9.2).

## Overview

BAP employs a multi-layered build system that supports both traditional source builds and modern package manager installations. The system is designed to handle complex dependency management, optional components, and cross-platform compilation requirements.

**Installation Methods Supported:**
- Source compilation with OASIS
- OPAM package installation  
- Dune-based builds
- CI/CD automated builds

## Installation Methods

### OPAM Package Installation (Recommended)

The simplest installation method uses OPAM with BAP's custom repository:

```bash
opam repo add bap git+https://github.com/BinaryAnalysisPlatform/opam-repository#testing
opam install bap bap-extra
```

This method automatically handles:
- Dependency resolution
- External system package installation via `depext`
- Multiple package variants (`bap-llvm`, `bap-radare2`, etc.)

**Sources:** [.github/workflows/opam.yml:38-43](), [.github/workflows/nightly.yml:49-54]()

### Source Compilation with OASIS

For development or custom builds, BAP can be built from source using the OASIS build system:

```bash
./configure --enable-everything --with-llvm-config=$(llvm-config-9 --prefix)/bin/llvm-config
make
make install
```

**Sources:** [.github/workflows/oasis.yml:64-79](), [configure:1-59]()

### Dune-Based Installation

Modern installations can use Dune directly:

```bash
ocaml tools/configure.ml --with-llvm-config=$(opam var conf-bap-llvm:config)
dune build
dune install
```

**Sources:** [.github/workflows/full.yml:42-48]()

## Configuration System

BAP's configuration system transforms user parameters into build configurations through a multi-stage process:

```mermaid
flowchart TB
    subgraph "Configuration Input"
        CLI["Command Line Arguments<br/>./configure --enable-X"]
        ENV["Environment Variables<br/>BAP_DEBUG, LLVM_CONFIG"]
    end
    
    subgraph "Processing Pipeline"
        OASIS_SECTIONS["oasis_sections.ml<br/>--sections, --args"]
        COLLECT["tools/collect.ml<br/>tags, files.ab, setup.ml"]
        CAT["tools/cat.ml<br/>File concatenation"]
    end
    
    subgraph "Generated Files"
        OASIS_FILE["_oasis<br/>Package definition"]
        TAGS["_tags<br/>Build flags"]
        MYOCAML["myocamlbuild.ml<br/>Build rules"]
        SETUP["setup.ml<br/>Configuration"]
    end
    
    subgraph "Build Execution"
        SETUP_EXE["setup.exe<br/>OASIS executable"]
        MAKEFILE["Makefile<br/>Build orchestration"]
    end
    
    CLI --> OASIS_SECTIONS
    ENV --> OASIS_SECTIONS
    OASIS_SECTIONS --> COLLECT
    COLLECT --> CAT
    CAT --> OASIS_FILE
    CAT --> TAGS
    CAT --> MYOCAML
    CAT --> SETUP
    SETUP --> SETUP_EXE
    SETUP_EXE --> MAKEFILE
```

**Configuration Components:**

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **Feature Selection** | Enable/disable components | [tools/oasis_sections.ml:31-35]() |
| **LLVM Integration** | Configure LLVM backend | [setup.ml.in:78-82]() |
| **C++ Configuration** | Set compiler flags | [setup.ml.in:1-30]() |
| **Plugin Management** | Configure plugin system | [oasis/common.setup.ml.in:64-69]() |

**Sources:** [configure:35-55](), [setup.ml.in:59-86](), [tools/oasis_sections.ml:31-49]()

## Build Process

The build system orchestrates compilation through multiple layers:

```mermaid
flowchart TD
    subgraph "Build Orchestration"
        MAKE_BUILD["make build<br/>$(SETUP) -build"]
        MAKE_INSTALL["make install<br/>install-libs + install-plugins"]
    end
    
    subgraph "Core Library Build"
        SETUP_BUILD["setup.exe -build<br/>OCaml compilation"]
        OCAMLBUILD["myocamlbuild.ml<br/>Build rules & C++ integration"]
        CXX_RULE["cxx_rule()<br/>C++ compilation"]
    end
    
    subgraph "Plugin System"
        BUILD_PLUGINS["tools/build_plugins.sh<br/>Plugin compilation"]
        POSTINSTALL["postinstall.{native,byte}<br/>Post-install hooks"]
    end
    
    subgraph "External Dependencies"
        LLVM_LIBS["LLVM Libraries<br/>llvm_disasm.cpp"]
        SYSTEM_DEPS["System Dependencies<br/>dejagnu, clang, libncurses5-dev"]
    end
    
    MAKE_BUILD --> SETUP_BUILD
    SETUP_BUILD --> OCAMLBUILD
    OCAMLBUILD --> CXX_RULE
    CXX_RULE --> LLVM_LIBS
    
    MAKE_INSTALL --> BUILD_PLUGINS
    BUILD_PLUGINS --> POSTINSTALL
    
    SYSTEM_DEPS --> LLVM_LIBS
```

**Build Targets:**

| Target | Description | Implementation |
|--------|-------------|---------------|
| `build` | Compile core libraries | [Makefile:7-8]() |
| `install-libs` | Install OCaml libraries | [Makefile:25-26]() |
| `install-plugins` | Build and install plugins | [Makefile:19-23]() |
| `clean` | Remove build artifacts | [Makefile:37-38]() |
| `test` | Run test suite | [Makefile:51-52]() |

**Sources:** [Makefile:1-69](), [myocamlbuild.ml.in:1-115]()

## Dependency Management

BAP manages dependencies across multiple package systems and platforms:

### OCaml Dependencies

Core OCaml packages are managed through OPAM with version constraints:

```
"core_kernel" {>= "v0.14" & < "v0.16"}
"dune" {>= "3.1"}
"monads" {= version}
```

**Sources:** [bap-llvm.opam:11-22]()

### External System Dependencies

Platform-specific dependencies are handled via `depexts`:

| Platform | Dependencies | Purpose |
|----------|--------------|---------|
| **Ubuntu** | `clang`, `libncurses5-dev`, `libzstd-dev` | LLVM compilation |
| **Debian** | `clang` | LLVM compilation |
| **Alpine** | `clang`, `libxml2-dev` | LLVM compilation |
| **macOS** | `deja-gnu`, `zstd` | Testing framework |

**Sources:** [bap-llvm.opam:46-51](), [.github/workflows/main.yml:31-41]()

### Optional Components

BAP supports optional components through feature flags:

- **LLVM Backend**: `--enable-llvm` / `bap-llvm` package
- **Ghidra Integration**: `bap-ghidra` package  
- **Radare2 Support**: `bap-radare2` package
- **IDA Pro Integration**: `bap-ida` package

**Sources:** [.github/workflows/main.yml:49-55](), [bap-primus-symbolic-executor.opam:11-25]()

## Development Builds

For active development, BAP provides several convenience targets:

### Debug Builds

Enable debug mode via environment variable:

```bash
BAP_DEBUG=true ./configure --enable-everything
make
```

This affects:
- Quiet mode configuration: [Makefile:1-5]()
- Compiler optimization flags: [myocamlbuild.ml.in:74-78]()

### Testing Integration

The build system integrates with multiple testing frameworks:

```bash
make check                    # Run functional tests
make testsuite               # Clone test repository  
opam exec -- dune test      # Run unit tests
```

**Sources:** [Makefile:54-58](), [.github/workflows/full.yml:50-54]()

## CI/CD Integration

BAP's CI/CD system demonstrates production build practices across multiple scenarios:

### Build Matrix

| Workflow | OCaml Versions | Platforms | Package Scope |
|----------|---------------|-----------|---------------|
| **main** | 4.08.x, 4.14.x | Ubuntu, macOS | Core packages only |
| **full** | 4.14.x | Ubuntu | All packages including extras |
| **nightly** | 4.08.x, 4.14.x | Ubuntu | Master branch builds |
| **release** | 4.14.x | Ubuntu | Release packaging |

**Sources:** [.github/workflows/main.yml:8-15](), [.github/workflows/full.yml:9-14](), [.github/workflows/nightly.yml:11-17]()

### External Tool Integration

The CI system demonstrates integration with external tools:

- **Ghidra**: Custom installation via [tools/install-ghidra.sh:1-34]()
- **LLVM**: Version-specific configuration
- **Testing Tools**: DejaGnu for functional testing

**Sources:** [.github/workflows/opam.yml:24-30](), [.github/actions/install-ghidra/action.yml:1-25]()

This comprehensive build system enables BAP to be reliably built and deployed across diverse environments while maintaining flexibility for development and customization needs.

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_mips/bap_mips_target.ml](lib/bap_mips/bap_mips_target.ml)
- [lib/bap_powerpc/bap_powerpc_target.ml](lib/bap_powerpc/bap_powerpc_target.ml)
- [lib/bap_primus/bap_primus_lisp_resolve.ml](lib/bap_primus/bap_primus_lisp_resolve.ml)
- [lib_test/bap/run_tests.ml](lib_test/bap/run_tests.ml)
- [oasis/glibc-runtime](oasis/glibc-runtime)
- [oasis/patterns](oasis/patterns)
- [oasis/powerpc](oasis/powerpc)
- [oasis/taint](oasis/taint)
- [plugins/dependencies/dependencies_main.ml](plugins/dependencies/dependencies_main.ml)
- [plugins/disassemble/disassemble_main.ml](plugins/disassemble/disassemble_main.ml)
- [plugins/disassemble/disassemble_main_rules.ml](plugins/disassemble/disassemble_main_rules.ml)
- [plugins/glibc_runtime/glibc_runtime_main.ml](plugins/glibc_runtime/glibc_runtime_main.ml)
- [plugins/mc/mc_main.ml](plugins/mc/mc_main.ml)
- [plugins/mips/mips_abi.ml](plugins/mips/mips_abi.ml)
- [plugins/patterns/patterns_main.ml](plugins/patterns/patterns_main.ml)
- [plugins/patterns/semantics/pattern-actions.lisp](plugins/patterns/semantics/pattern-actions.lisp)
- [plugins/powerpc/powerpc_abi.ml](plugins/powerpc/powerpc_abi.ml)
- [plugins/primus_lisp/site-lisp/libc-init.lisp](plugins/primus_lisp/site-lisp/libc-init.lisp)
- [plugins/primus_lisp/site-lisp/types.lisp](plugins/primus_lisp/site-lisp/types.lisp)
- [plugins/primus_propagate_taint/primus_propagate_taint_main.ml](plugins/primus_propagate_taint/primus_propagate_taint_main.ml)
- [plugins/trivial_condition_form/trivial_condition_form_main.ml](plugins/trivial_condition_form/trivial_condition_form_main.ml)
- [tools/release.sh](tools/release.sh)

</details>



This document covers BAP's command line interface, including the main `bap` command and its subcommands. For information about installation and building BAP from source, see [Installation and Build System](#2.1). For details about the underlying framework components, see [Core Framework](#3).

## Overview

BAP provides a unified command line interface through the `bap` executable, which supports multiple subcommands for different binary analysis tasks. The command line tools are implemented as plugins that register commands with the main framework.

```mermaid
graph TB
    CLI["bap CLI"]
    DISASM["bap disassemble<br/>(default)"]
    COMPARE["bap compare"]
    MC["bap mc"]
    OBJDUMP["bap objdump"]
    DEPS["bap dependencies"]
    PATTERNS["bap patterns"]
    PLUGINS["Other Plugin<br/>Commands"]
    
    CLI --> DISASM
    CLI --> COMPARE
    CLI --> MC
    CLI --> OBJDUMP
    CLI --> DEPS
    CLI --> PATTERNS
    CLI --> PLUGINS
    
    DISASM --> PROJECT["Project Creation"]
    COMPARE --> PROJECT
    MC --> DISASM_EXPERT["Disasm_expert.Basic"]
    OBJDUMP --> DISASM_EXPERT
```

**Command Line Tool Architecture**

Sources: [plugins/disassemble/disassemble_main.ml:519-538](), [plugins/mc/mc_main.ml:590-616]()

## Main BAP Command

### Disassemble Command (Default)

The `disassemble` command is BAP's primary interface and the default command when no other subcommand is specified. It loads binary files, disassembles them, and runs analysis passes.

| Option | Description | Example |
|--------|-------------|---------|
| `--passes` | Run specified analysis passes | `--passes=run,check` |
| `--dump` | Output format and destination | `-dbir:output.bir` |
| `--loader` | Specify binary loader | `--loader=raw` |
| `--target` | Set target architecture | `--target=arm` |

```mermaid
flowchart LR
    INPUT["Binary Input"]
    VALIDATE["validate_input()"]
    PROJECT["Project.create()"]
    PASSES["run_passes()"]
    OUTPUTS["Dump Outputs"]
    
    INPUT --> VALIDATE
    VALIDATE --> PROJECT
    PROJECT --> PASSES
    PASSES --> OUTPUTS
    
    PROJECT --> AUTORUNS["Autorun Passes"]
    PROJECT --> EXPLICIT["Explicit Passes"]
    AUTORUNS --> PASSES
    EXPLICIT --> PASSES
```

**Disassemble Command Data Flow**

The command workflow is implemented in `create_and_process`:

```
create_and_process input libraries outputs passes loader target update
```

Sources: [plugins/disassemble/disassemble_main.ml:1-83](), [plugins/disassemble/disassemble_main.ml:285-299](), [plugins/disassemble/disassemble_main.ml:496-517]()

### Compare Command

The `compare` command analyzes multiple binary versions using specified collators to identify differences.

```bash
bap compare callgraph testsuite/bin/*-echo
```

Key components:
- Uses `Project.Collator.find` to locate comparison algorithms
- Processes multiple inputs with the same analysis pipeline
- Supports all standard output formats

Sources: [plugins/disassemble/disassemble_main.ml:540-601]()

## Machine Code Commands

### MC Command

The `mc` command provides a playground for disassembling human-readable byte strings, similar to LLVM's `llvm-mc`.

**Supported Input Formats:**
- `0x31 0xd2 0x48 0xf7 0xf3` (hex with 0x prefix)
- `\x31\xd2\x48\xf7\xf3` (escaped hex)
- `31 d2 48 f7 f3` (space-separated hex)
- `31d248f7f3` (raw hex string)

**Architecture Selection Methods:**

| Method | Options | Control Level |
|--------|---------|---------------|
| Simple | `--arch` | Least control, auto-detection |
| Precise | `--target`, `--encoding` | Medium control |
| Expert | `--triple`, `--backend`, `--cpu` | Full control |

```mermaid
graph TD
    INPUT["Byte String Input"]
    PARSE["read_input()"]
    ARCH["parse_arch()"]
    MEMORY["create_memory()"]
    DIS["create_disassembler()"]
    RUN["run()"]
    
    INPUT --> PARSE
    PARSE --> ARCH
    ARCH --> MEMORY
    MEMORY --> DIS
    DIS --> RUN
    
    ARCH --> TARGET_MODE["Target/Encoding Mode"]
    ARCH --> TRIPLE_MODE["Triple Mode"]
    ARCH --> AUTO_MODE["Auto-detection Mode"]
```

**MC Command Processing Pipeline**

Sources: [plugins/mc/mc_main.ml:1-75](), [plugins/mc/mc_main.ml:454-469](), [plugins/mc/mc_main.ml:590-615]()

### Objdump Command

The `objdump` command disassembles binary files using linear sweep algorithm, complementing the `mc` command for file-based analysis.

```bash
bap objdump /bin/ls --show-asm
bap objdump ./code --loader=raw
```

Sources: [plugins/mc/mc_main.ml:617-638]()

## Plugin-Based Commands

### Dependencies Command

Analyzes program dependencies including libraries and symbols with recursive analysis capabilities.

```bash
bap dependencies /bin/ls --recursive --ldconfig
```

**Output Formats:**
- YAML (default, human-readable)
- JSON (machine-readable)
- SEXP (S-expressions)
- Graph (dependency graph format)

Sources: [plugins/dependencies/dependencies_main.ml:1-55](), [plugins/dependencies/dependencies_main.ml:391-400]()

### Patterns Command

Applies semantic actions to matching byte patterns using XML pattern specifications.

Key features:
- Ghidra-compatible pattern format
- Primus Lisp action integration
- Target-specific pattern files
- Function start detection

Sources: [plugins/patterns/patterns_main.ml:1-109]()

## Command Registration Architecture

Commands are registered through the Extension system using a standardized pattern:

```mermaid
graph LR
    PLUGIN["Plugin Module"]
    DECLARE["Extension.Command.declare"]
    ARGS["Command Arguments"]
    HANDLER["Command Handler"]
    EXTENSION["Extension.declare"]
    
    PLUGIN --> DECLARE
    DECLARE --> ARGS
    DECLARE --> HANDLER
    PLUGIN --> EXTENSION
    
    ARGS --> PARAMS["Parameters"]
    ARGS --> FLAGS["Flags"] 
    ARGS --> OPTIONS["Options"]
```

**Command Registration Pattern**

Each command plugin follows this pattern:
1. Define command arguments and options using `Extension.Command` types
2. Implement the command handler function
3. Register the command with `Extension.Command.declare`
4. Register the plugin with `Extension.declare`

Sources: [plugins/disassemble/disassemble_main.ml:519-538](), [plugins/mc/mc_main.ml:590-616](), [plugins/dependencies/dependencies_main.ml:391-406]()

## Common Options and Patterns

### Universal Options

| Option | Purpose | Used By |
|--------|---------|---------|
| `--target` | Architecture specification | disassemble, mc |
| `--loader` | Binary loader selection | disassemble, objdump |
| `--passes` | Analysis pass execution | disassemble, compare |
| `--dump` | Output formatting | disassemble, compare |

### Error Handling

Commands use a standardized error handling pattern through the `Extension.Error` system:

```mermaid
graph TD
    COMMAND["Command Execution"]
    VALIDATE["Input Validation"]
    PROCESS["Core Processing"]
    ERROR["Error Handling"]
    
    COMMAND --> VALIDATE
    VALIDATE --> PROCESS
    VALIDATE --> ERROR
    PROCESS --> ERROR
    
    ERROR --> FAIL_TYPE["Fail Error Type"]
    ERROR --> PRINTER["Error Printer"]
    FAIL_TYPE --> MESSAGES["User Messages"]
```

**Error Handling Architecture**

Each command defines custom error types and registers error printers for user-friendly messages.

Sources: [plugins/disassemble/disassemble_main.ml:112-124](), [plugins/disassemble/disassemble_main.ml:685-687](), [plugins/mc/mc_main.ml:86-106](), [plugins/mc/mc_main.ml:692-694]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap/bap.mli](lib/bap/bap.mli)
- [lib/bap/bap_project.ml](lib/bap/bap_project.ml)
- [lib/bap/bap_project.mli](lib/bap/bap_project.mli)
- [lib/bap_image/bap_image.ml](lib/bap_image/bap_image.ml)
- [lib/bap_image/bap_image.mli](lib/bap_image/bap_image.mli)
- [lib/bap_llvm/bap_llvm_loader.ml](lib/bap_llvm/bap_llvm_loader.ml)
- [lib/bap_types/bap_core_theory_bil_parser.ml](lib/bap_types/bap_core_theory_bil_parser.ml)
- [lib/bap_types/bap_core_theory_bil_parser.mli](lib/bap_types/bap_core_theory_bil_parser.mli)
- [lib/knowledge/bap_knowledge.ml](lib/knowledge/bap_knowledge.ml)
- [lib/knowledge/bap_knowledge.mli](lib/knowledge/bap_knowledge.mli)
- [oasis/bap-std](oasis/bap-std)
- [plugins/bil/bil_lifter.ml](plugins/bil/bil_lifter.ml)
- [plugins/bil/bil_semantics.mli](plugins/bil/bil_semantics.mli)
- [plugins/relocatable/rel_symbolizer.ml](plugins/relocatable/rel_symbolizer.ml)

</details>



The Core Framework forms the foundation of BAP's architecture, providing the essential abstractions and infrastructure that all other components depend on. This framework consists of three main pillars: the Standard Library with its layered architecture, the Project Management system that orchestrates analysis workflows, and the Knowledge Base that maintains consistent program facts and reasoning capabilities.

For information about specific analysis algorithms and microexecution, see [Analysis Frameworks](#6). For details about architecture-specific support, see [Architecture Support](#7). For plugin development and extensibility, see [Plugin System](#8).

## Architecture Overview

BAP's core framework implements a layered architecture where each layer builds upon the previous one, with the Project system serving as the primary orchestrator:

```mermaid
graph TB
    subgraph "Project Management Layer"
        Project["Project"]
        Input["Input"]
        State["State"]
        Pass["Pass System"]
    end
    
    subgraph "Knowledge Base"
        KB_Core["Knowledge.t"]
        KB_Domain["Domain"]
        KB_Agent["Agent"]
        KB_Slots["Slots & Properties"]
    end
    
    subgraph "Core Theory"
        Theory_Core["Theory.Core"]
        Theory_Target["Theory.Target"]
        Theory_Semantics["Theory.Semantics"]
        Theory_Label["Theory.Label"]
    end
    
    subgraph "Foundation Layers"
        Semantic["Semantic Analysis<br/>(BIR, Terms)"]
        Disasm["Disassembly<br/>(CFG, Blocks, Instructions)"]
        Memory["Memory Model<br/>(Image, Memmap, Table)"]
        Foundation["Foundation Library<br/>(BIL, Value, Dict, Vector)"]
    end
    
    Project --> KB_Core
    Project --> Theory_Core
    Project --> Semantic
    
    KB_Core --> KB_Domain
    KB_Core --> KB_Agent
    KB_Core --> KB_Slots
    
    Theory_Core --> Theory_Target
    Theory_Core --> Theory_Semantics
    Theory_Core --> Theory_Label
    
    Semantic --> Disasm
    Disasm --> Memory
    Memory --> Foundation
    
    State --> Foundation
    Pass --> Project
    Input --> Project
```

**Sources**: [lib/bap/bap.mli:16-52](), [lib/bap/bap_project.ml:157-163](), [lib/knowledge/bap_knowledge.mli:117-155]()

## Standard Library and Layered Architecture

The BAP Standard Library (`Bap.Std`) implements a four-layer architecture that introduces concepts sequentially, from low-level abstractions to high-level program representations:

```mermaid
graph TB
    subgraph "Layer 4: Semantic Analysis"
        Program["program term"]
        Sub["sub term"]
        Blk["blk term"] 
        Def["def term"]
        Jmp["jmp term"]
        BIR["BAP IR (BIR)"]
    end
    
    subgraph "Layer 3: Disassembly"
        Disasm["disasm"]
        Block["block"]
        Insn["insn"]
        CFG["Graphs.Cfg"]
    end
    
    subgraph "Layer 2: Memory Model"
        Image["image"]
        Memory["mem"]
        Table["'a table"]
        Memmap["'a memmap"]
    end
    
    subgraph "Layer 1: Foundation Library"
        BIL["BIL (Bil.stmt, Bil.exp)"]
        Value["value"]
        Dict["dict"]
        Vector["vector"]
        Trie["Trie.t"]
        Bitvector["bitvector/word/addr"]
    end
    
    Program --> Sub
    Sub --> Blk
    Blk --> Def
    Blk --> Jmp
    BIR --> Program
    
    Disasm --> Block
    Block --> Insn
    CFG --> Disasm
    
    Image --> Memory
    Memory --> Table
    Memory --> Memmap
    
    BIL --> Value
    Value --> Dict
    Dict --> Vector
    Vector --> Trie
    Trie --> Bitvector
    
    Layer4 --> Layer3
    Layer3 --> Layer2
    Layer2 --> Layer1
```

Each layer provides essential abstractions:

- **Foundation Library**: Core data types including BIL (Binary Intermediate Language), extensible values, dictionaries, vectors, and bitvectors
- **Memory Model**: Memory representation with images, memory maps, and tables for organizing binary data
- **Disassembly**: Machine code analysis producing control flow graphs, basic blocks, and instruction sequences
- **Semantic Analysis**: High-level program representation using terms and the BAP Intermediate Representation (BIR)

**Sources**: [lib/bap/bap.mli:127-211](), [lib/bap/bap.mli:213-234](), [lib/bap/bap.mli:236-324](), [lib/bap/bap.mli:326-429]()

## Project Management System

The `Project` module serves as the primary entry point and orchestrator for binary analysis workflows. It consolidates all information about an analysis target and manages the analysis pipeline:

```mermaid
graph LR
    Input_Sources["Input Sources<br/>(files, raw data)"]
    Project_Create["Project.create"]
    Project_State["Project State"]
    Analysis_Pipeline["Analysis Pipeline"]
    
    subgraph "Project Components"
        Main_Unit["main: unit_info"]
        Libraries["libraries: library list"]
        Storage["storage: dict"]
        Program_Term["program: program term"]
        Pass_History["passes: string list"]
    end
    
    subgraph "Input Module"
        Input_Load["Input.load"]
        Input_Custom["Input.custom"]
        Input_Raw["Input.raw_file"]
        Backend_Loaders["Backend Loaders"]
    end
    
    subgraph "Pass System"
        Pass_Register["Pass.register"]
        Pass_Run["Pass.run"]
        Pass_Dependencies["Dependency Resolution"]
    end
    
    Input_Sources --> Input_Load
    Input_Sources --> Input_Custom
    Input_Sources --> Input_Raw
    Input_Load --> Backend_Loaders
    
    Input_Load --> Project_Create
    Input_Custom --> Project_Create
    Input_Raw --> Project_Create
    
    Project_Create --> Main_Unit
    Project_Create --> Libraries
    Project_Create --> Storage
    Project_Create --> Program_Term
    
    Main_Unit --> Project_State
    Libraries --> Project_State
    Storage --> Project_State
    Program_Term --> Project_State
    
    Project_State --> Analysis_Pipeline
    Pass_Register --> Pass_Run
    Pass_Dependencies --> Pass_Run
    Pass_Run --> Analysis_Pipeline
```

Key project management capabilities:

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| `Project.t` | Main project state | Contains analysis target and results |
| `Project.Input` | Input handling | Supports files, raw data, custom loaders |
| `Project.State` | Disassembly state | Tracks disassembly progress and subroutines |
| `Project.Pass` | Analysis passes | Manages transformation pipeline |

**Sources**: [lib/bap/bap_project.ml:157-163](), [lib/bap/bap_project.ml:198-376](), [lib/bap/bap_project.ml:642-749]()

## Knowledge Base

The Knowledge Base provides a sophisticated framework for accumulating, storing, and reasoning about program properties. It maintains consistency while allowing incremental refinement of knowledge:

```mermaid
graph TB
    subgraph "Knowledge Base Core"
        KB_Monad["'a knowledge<br/>(computation monad)"]
        KB_State["state"]
        KB_Conflict["conflict handling"]
    end
    
    subgraph "Object System"
        KB_Class["('k,'s) cls<br/>(object classes)"]
        KB_Object["'k obj<br/>(objects)"]
        KB_Value["'c value<br/>(object values)"]
        KB_Slot["('k,'p) slot<br/>(properties)"]
    end
    
    subgraph "Domain System"
        KB_Domain["'p domain<br/>(property domains)"]
        Domain_Order["order operation"]
        Domain_Join["join operation"]
        Domain_Empty["empty values"]
    end
    
    subgraph "Agent System"
        KB_Agent["agent<br/>(information providers)"]
        KB_Opinions["'a opinions<br/>(multi-agent facts)"]
        Agent_Reliability["reliability levels"]
    end
    
    subgraph "Core Operations"
        KB_Collect["collect<br/>(read properties)"]
        KB_Provide["provide<br/>(write properties)"]
        KB_Promise["promise<br/>(compute properties)"]
        KB_Suggest["suggest<br/>(agent opinions)"]
    end
    
    KB_Monad --> KB_State
    KB_Monad --> KB_Conflict
    
    KB_Class --> KB_Object
    KB_Object --> KB_Value
    KB_Value --> KB_Slot
    
    KB_Slot --> KB_Domain
    KB_Domain --> Domain_Order
    KB_Domain --> Domain_Join
    KB_Domain --> Domain_Empty
    
    KB_Agent --> KB_Opinions
    KB_Agent --> Agent_Reliability
    
    KB_Collect --> KB_Slot
    KB_Provide --> KB_Slot
    KB_Promise --> KB_Slot
    KB_Suggest --> KB_Opinions
```

The Knowledge Base operates on the principle of monotonic information accumulation, where new knowledge can only refine existing knowledge, never contradict it. This ensures consistency across all analysis components.

**Sources**: [lib/knowledge/bap_knowledge.mli:19-116](), [lib/knowledge/bap_knowledge.ml:717-830](), [lib/knowledge/bap_knowledge.ml:632-717]()

## Core Theory Integration

The Core Theory provides the theoretical foundation for BAP's semantic analysis, defining target architectures, instruction semantics, and the intermediate language framework:

```mermaid
graph TB
    subgraph "Core Theory Framework"
        Theory_Core["Theory.Core<br/>(semantic interface)"]
        Theory_Target["Theory.Target<br/>(architecture definition)"]
        Theory_Parser["Theory.Parser<br/>(language translation)"]
    end
    
    subgraph "Semantic Representation"
        Theory_Semantics["Theory.Semantics<br/>(instruction meaning)"]
        Theory_Effect["Theory.Effect<br/>(program effects)"]
        Theory_Value["Theory.Value<br/>(semantic values)"]
    end
    
    subgraph "Program Structure"
        Theory_Label["Theory.Label<br/>(code locations)"]
        Theory_Program["Theory.Program<br/>(program objects)"]
        Theory_Unit["Theory.Unit<br/>(compilation units)"]
    end
    
    subgraph "BIL Integration"
        BIL_Parser["bil_parser<br/>(BIL to Core Theory)"]
        BIL_Lifter["bil_lifter<br/>(machine code to BIL)"]
        BIL_Semantics["bil_semantics<br/>(BIL semantics)"]
    end
    
    Theory_Core --> Theory_Target
    Theory_Core --> Theory_Parser
    
    Theory_Target --> Theory_Semantics
    Theory_Semantics --> Theory_Effect
    Theory_Semantics --> Theory_Value
    
    Theory_Program --> Theory_Label
    Theory_Program --> Theory_Unit
    
    BIL_Parser --> Theory_Parser
    BIL_Lifter --> BIL_Parser
    BIL_Semantics --> Theory_Core
    
    Theory_Core --> Theory_Semantics
    Theory_Label --> Theory_Semantics
```

The Core Theory serves as the bridge between BAP's concrete representations (BIL, machine code) and abstract semantic analysis, enabling architecture-independent reasoning about program behavior.

**Sources**: [lib/bap_types/bap_core_theory_bil_parser.ml:17-183](), [plugins/bil/bil_lifter.ml:300-371](), [plugins/bil/bil_semantics.mli:1-6]()

## Framework Integration Points

The Core Framework components integrate through well-defined interfaces and shared abstractions:

| Integration Point | Description | Key Interfaces |
|------------------|-------------|----------------|
| Project ↔ Knowledge Base | Projects use KB for storing analysis results | `State.slot`, `memory_slot` |
| Knowledge Base ↔ Core Theory | KB stores semantic facts | `Theory.Semantics.slot`, `Theory.Label` slots |
| Project ↔ Foundation | Projects built on foundation types | `program term`, `memmap`, `symtab` |
| Plugin System Interface | Core provides extension points | `register_pass`, `Input.register_loader` |

The framework ensures that all components can interact consistently while maintaining clear separation of concerns and enabling extensibility through the plugin architecture.

**Sources**: [lib/bap/bap_project.ml:36-41](), [lib/bap/bap.mli:86-96](), [lib/knowledge/bap_knowledge.mli:156-295]()

---

# Page: Project Management

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap/bap.mli](lib/bap/bap.mli)
- [lib/bap/bap_project.ml](lib/bap/bap_project.ml)
- [lib/bap/bap_project.mli](lib/bap/bap_project.mli)
- [lib/bap_image/bap_image.ml](lib/bap_image/bap_image.ml)
- [lib/bap_image/bap_image.mli](lib/bap_image/bap_image.mli)
- [lib/bap_llvm/bap_llvm_loader.ml](lib/bap_llvm/bap_llvm_loader.ml)

</details>



The Project Management system serves as BAP's central orchestration layer that coordinates binary analysis workflows. It manages the lifecycle of binary analysis projects, from input processing through disassembly to final program representation, while providing extensible storage and pass execution capabilities.

For information about the Knowledge Base that stores analysis facts, see [Knowledge Base](#3.2). For details about the underlying Core Theory framework, see [Core Theory](#3.3).

## Purpose and Architecture

The Project Management system acts as the primary entry point for BAP's analysis pipeline. It consolidates all information about an analysis target into a unified `Project.t` data structure that contains:

- Binary specifications and metadata
- Disassembled code and control flow graphs  
- Symbol tables and memory layouts
- Program intermediate representations
- Extensible storage for analysis results
- Library dependency information

```mermaid
graph TB
    subgraph "Project Management Core"
        PROJECT["Project.t<br/>(bap_project.ml)"]
        INPUT["Input Module<br/>(Input.t)"]
        STATE["State Module<br/>(State.t)"]
        LIBRARY["Library Module<br/>(library)"]
    end
    
    subgraph "Input Sources"
        FILE["File Input<br/>(Input.file)"]
        RAW["Raw Data<br/>(Input.raw)"]
        CUSTOM["Custom Input<br/>(Input.custom)"]
        LOADERS["Input.loaders<br/>(String.Table)"]
    end
    
    subgraph "Project Components"
        UNITINFO["unit_info<br/>{spec;arch;target;state;disasm;memory;symbols}"]
        STORAGE["storage<br/>(dict)"]
        PROGRAM["program<br/>(program term)"]
        PASSES["passes<br/>(string list)"]
    end
    
    subgraph "State Management"
        DISSTATE["disassembly<br/>(Dis.state)"]
        SUBROUTINES["subroutines<br/>(Sub.t)"]
        SLOT["State.slot<br/>(KB property)"]
    end
    
    INPUT --> PROJECT
    FILE --> INPUT
    RAW --> INPUT
    CUSTOM --> INPUT
    LOADERS --> INPUT
    
    PROJECT --> UNITINFO
    PROJECT --> STORAGE
    PROJECT --> PROGRAM  
    PROJECT --> PASSES
    
    STATE --> DISSTATE
    STATE --> SUBROUTINES
    STATE --> SLOT
    
    UNITINFO --> STATE
    LIBRARY --> UNITINFO
```

Sources: [lib/bap/bap_project.ml:157-163](), [lib/bap/bap_project.ml:142-150](), [lib/bap/bap_project.ml:62-76]()

## Project Data Structure

The core `Project.t` type aggregates multiple analysis components:

| Component | Type | Purpose |
|-----------|------|---------|
| `main` | `unit_info` | Primary analysis unit containing disassembly state and results |
| `libraries` | `library list` | Additional compilation units and dependencies |
| `storage` | `dict` | Extensible key-value store for analysis data |
| `program` | `program term` | Final IR representation of the analyzed binary |
| `passes` | `string list` | Record of executed analysis passes |

The `unit_info` structure contains the essential analysis artifacts for each compilation unit:

```mermaid
graph LR
    subgraph "unit_info Structure"
        SPEC["spec<br/>(Ogre.doc)"]
        ARCH["arch<br/>(BAP arch type)"]
        TARGET["target<br/>(Theory.target)"]
        STATE["state<br/>(State.t)"]
        DISASM["disasm<br/>(disasm)"]
        MEMORY["memory<br/>(value memmap)"]
        SYMBOLS["symbols<br/>(symtab)"]
    end
    
    SPEC --> TARGET
    TARGET --> ARCH
    STATE --> DISASM
    STATE --> SYMBOLS
    MEMORY --> SYMBOLS
```

Sources: [lib/bap/bap_project.ml:142-150](), [lib/bap/bap_project.ml:157-163]()

## Input Processing System

The `Input` module provides a unified interface for loading binaries from various sources:

```mermaid
graph TB
    subgraph "Input.t Functions"
        LOAD["Input.load<br/>(filename -> Input.t)"]
        FILE["Input.file<br/>(filename -> Input.t)"] 
        RAW["Input.raw<br/>(arch -> bigstring -> Input.t)"]
        CUSTOM["Input.custom<br/>(target -> Input.t)"]
        BINARY["Input.binary<br/>(arch -> filename -> Input.t)"]
    end
    
    subgraph "Input Processing Pipeline"
        LOADERS["loaders<br/>(String.Table)"]
        IMGCREATE["Image.create<br/>"]
        RESULT["Input.result<br/>{arch;data;code;memory;spec;file;finish;target}"]
    end
    
    subgraph "Loader Registration"
        REGLOADER["Input.register_loader<br/>(name -> loader -> unit)"]
        AVAILABLE["Input.available_loaders<br/>(unit -> string list)"]
    end
    
    LOAD --> LOADERS
    FILE --> IMGCREATE
    RAW --> RESULT
    CUSTOM --> RESULT
    BINARY --> IMGCREATE
    
    LOADERS --> RESULT
    IMGCREATE --> RESULT
    
    REGLOADER --> LOADERS
    AVAILABLE --> LOADERS
```

Sources: [lib/bap/bap_project.ml:198-376](), [lib/bap/bap_project.ml:235-243]()

## State Management and Disassembly

The `State` module encapsulates the disassembly process state and provides persistent storage through the Knowledge Base:

```mermaid
graph TB
    subgraph "State Management"
        STATETYPE["State.t<br/>{disassembly;subroutines}"]
        EMPTY["State.empty<br/>(initial state)"]
        SLOT["State.slot<br/>(KB.Class.property)"]
    end
    
    subgraph "Disassembly Operations"  
        DISASSEMBLE["State.disassemble<br/>(mem -> state)"]
        PARTITION["State.partition<br/>(state -> state)"]
        SYMBOLS["State.symbols<br/>(state -> symtab)"]
        CFG["State.cfg<br/>(state -> cfg)"]
    end
    
    subgraph "Knowledge Base Integration"
        KBSLOT["KB.Class.property Theory.Unit.cls"]
        PERSISTENT["KB.Persistent.of_binable"]
        DOMAIN["KB.Domain.flat"]
    end
    
    STATETYPE --> DISASSEMBLE
    DISASSEMBLE --> PARTITION
    PARTITION --> SYMBOLS
    PARTITION --> CFG
    
    SLOT --> KBSLOT
    SLOT --> PERSISTENT
    SLOT --> DOMAIN
    
    EMPTY --> STATETYPE
```

Sources: [lib/bap/bap_project.ml:62-138](), [lib/bap/bap_project.ml:118-124]()

## Project Creation Workflow

The `create` function orchestrates the complete project creation process:

```mermaid
flowchart TD
    START["Project.create input"] --> READINPUT["read() -> Input.result list"]
    READINPUT --> COMPUTEUNITS["compute_units main libs"]
    
    subgraph "Unit Computation"
        COMPUTEUNITS --> COMPUTEUNIT["compute_unit input"]
        COMPUTEUNIT --> KBSETUP["KB setup and theory"]
        KBSETUP --> DISASM["State.disassemble + partition"]
        DISASM --> LIFT["Program.KB.lift symbols"]
        LIFT --> UNITRESULT["unit_info + program + Theory.Unit.t"]
    end
    
    UNITRESULT --> BUILDPROJ["Build final project"]
    BUILDPROJ --> FINISH["input.finish project"]
    FINISH --> RESULT["Project.t"]
    
    subgraph "Error Handling"
        CONFLICT["Toplevel.Conflict"]
        EXCEPTION["Other exceptions"] 
        CONFLICT --> ERROR["KB.Conflict.to_string"]
        EXCEPTION --> BACKTRACE["Or_error.of_exn"]
    end
```

Sources: [lib/bap/bap_project.ml:496-533](), [lib/bap/bap_project.ml:443-494]()

## Pass System and Analysis Pipeline

The Project Management system includes a sophisticated pass execution framework for running analysis passes:

| Component | Type | Purpose |
|-----------|------|---------|
| `Pass.t` | `pass` | Represents an analysis pass with dependencies and metadata |
| `register_pass` | `(t -> t) -> unit` | Registers transformational analysis passes |
| `register_pass'` | `(t -> unit) -> unit` | Registers side-effect-only passes |
| `Pass.run` | `t -> project -> (project,error) Result.t` | Executes a pass with error handling |

```mermaid
graph TB
    subgraph "Pass Registration"
        REGPASS["register_pass<br/>(main:(t->t))"]
        REGPASS2["register_pass'<br/>(main:(t->unit))"]
        PASSLIST["passes<br/>(pass DList.t)"]
    end
    
    subgraph "Pass Execution"
        FIND["Pass.find<br/>(name -> pass option)"]
        RUN["Pass.run<br/>(pass -> project -> result)"]
        EXEC["Pass.exec<br/>(project -> pass -> project)"]
        DEPS["dependency resolution"]
    end
    
    subgraph "Pass Metadata"
        NAME["pass.name"]
        AUTO["pass.auto"] 
        ONCE["pass.once"]
        STARTS["pass.starts<br/>(float stream)"]
        FINISHES["pass.finishes<br/>(float stream)"]
    end
    
    REGPASS --> PASSLIST
    REGPASS2 --> PASSLIST
    FIND --> PASSLIST
    RUN --> EXEC
    EXEC --> DEPS
    
    NAME --> FIND
    AUTO --> RUN
    ONCE --> EXEC
```

Sources: [lib/bap/bap_project.ml:643-752](), [lib/bap/bap_project.ml:667-695]()

## Library and Multi-Unit Support

The system supports analyzing multi-unit programs through the `Library` module:

```mermaid
graph LR
    subgraph "Library Support"
        LIBTYPE["Library.t<br/>{unit;info}"]
        UNIT["Library.unit<br/>(Theory.Unit.t)"]
        INFO["Library.info<br/>(unit_info)"]
    end
    
    subgraph "Project Libraries"
        LIBRARIES["project.libraries<br/>(library list)"]
        MAIN["project.main<br/>(unit_info)"]
    end
    
    subgraph "Multi-Unit Processing"
        COMPUTEUNITS["compute_units main libs"]
        KBUNITS["KB.List.map libs compute_unit"]
        MERGE["Term.enum sub_t prog |> fold"]
    end
    
    LIBTYPE --> UNIT
    LIBTYPE --> INFO
    LIBRARIES --> LIBTYPE
    MAIN --> INFO
    
    COMPUTEUNITS --> KBUNITS
    KBUNITS --> MERGE
    MERGE --> LIBRARIES
```

Sources: [lib/bap/bap_project.ml:152-176](), [lib/bap/bap_project.ml:485-494]()

## Storage and Extensibility

The Project system provides extensible storage through the `dict` type and tag-based value system:

| Function | Signature | Purpose |
|----------|-----------|---------|
| `set` | `t -> 'a tag -> 'a -> t` | Store tagged values in project storage |
| `get` | `t -> 'a tag -> 'a option` | Retrieve tagged values from storage |
| `has` | `t -> 'a tag -> bool` | Check existence of tagged values |
| `del` | `t -> 'a tag -> t` | Remove tagged values from storage |
| `tag_memory` | `t -> mem -> 'a tag -> 'a -> t` | Associate tags with memory regions |

Sources: [lib/bap/bap_project.ml:548-554](), [lib/bap/bap_project.ml:579-584]()

---

# Page: Knowledge Base

# Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_types/bap_core_theory_bil_parser.ml](lib/bap_types/bap_core_theory_bil_parser.ml)
- [lib/bap_types/bap_core_theory_bil_parser.mli](lib/bap_types/bap_core_theory_bil_parser.mli)
- [lib/knowledge/bap_knowledge.ml](lib/knowledge/bap_knowledge.ml)
- [lib/knowledge/bap_knowledge.mli](lib/knowledge/bap_knowledge.mli)
- [oasis/bap-std](oasis/bap-std)
- [plugins/bil/bil_lifter.ml](plugins/bil/bil_lifter.ml)
- [plugins/bil/bil_semantics.mli](plugins/bil/bil_semantics.mli)
- [plugins/relocatable/rel_symbolizer.ml](plugins/relocatable/rel_symbolizer.ml)

</details>



The Knowledge Base is BAP's central repository for facts, rules, and incremental computation. It provides a systematic approach to storing, accumulating, and reasoning about program properties while maintaining consistency and handling conflicting information through opinion-based consensus mechanisms.

For information about the theoretical foundations underlying the Knowledge Base, see [Core Theory](#3.3). For details on how the Knowledge Base integrates with binary analysis workflows, see [Project Management](#3.1).

## Overview and Architecture

The Knowledge Base operates as a persistent, monotonic store where information can only be refined (never lost) and computations can be performed incrementally. It supports both direct fact storage and computed properties through promises and rules.

```mermaid
graph TB
    subgraph "Knowledge Base Core"
        STATE["KB State<br/>(Facts & Promises)"]
        OBJECTS["Objects<br/>(Identified Entities)"]
        CLASSES["Classes<br/>(Object Types)"]
        SLOTS["Slots<br/>(Property Definitions)"]
    end
    
    subgraph "Property Management"
        DOMAINS["Domains<br/>(Value Types)"]
        VALUES["Values<br/>(Property Collections)"]
        FACTS["Facts<br/>(Direct Knowledge)"]
        OPINIONS["Opinions<br/>(Agent-Based Facts)"]
    end
    
    subgraph "Computation Framework"
        PROMISES["Promises<br/>(Lazy Computation)"]
        RULES["Rules<br/>(KB Documentation)"]
        AGENTS["Agents<br/>(Reliability Sources)"]
        CONTEXT["Context Variables<br/>(Stateful Analysis)"]
    end
    
    subgraph "Persistence Layer"
        BIGSTRING["Bigstring Serialization"]
        FILEIO["File I/O Operations"]
        PERSISTENT["Persistent Domains"]
    end
    
    OBJECTS --> CLASSES
    CLASSES --> SLOTS
    SLOTS --> DOMAINS
    DOMAINS --> VALUES
    VALUES --> FACTS
    VALUES --> OPINIONS
    
    PROMISES --> STATE
    RULES --> STATE  
    AGENTS --> OPINIONS
    CONTEXT --> PROMISES
    
    STATE --> BIGSTRING
    BIGSTRING --> FILEIO
    PERSISTENT --> DOMAINS
    
    style STATE fill:#e1f5fe
    style PROMISES fill:#f3e5f5
    style OPINIONS fill:#e8f5e8
```

Sources: [lib/knowledge/bap_knowledge.ml:1-1700](), [lib/knowledge/bap_knowledge.mli:1-1000]()

## Core Concepts

### Objects and Classes

Objects are the fundamental entities in the Knowledge Base, each identified by a unique `Oid.t` and belonging to a specific class. Classes define the structure and available properties for their objects.

```mermaid
graph LR
    subgraph "Class System"
        CLS["Class<br/>('k,'s) cls"]
        SORT["Sort Index<br/>'s"]
        NAME["Class Name<br/>Name.t"]
    end
    
    subgraph "Object Management"
        OBJ["Object<br/>'k obj"]
        OID["Object ID<br/>Oid.t"]
        NULL["Null Object<br/>(Zero ID)"]
    end
    
    subgraph "Property System"
        SLOT["Slot<br/>('k,'p) slot"]
        DOMAIN["Domain<br/>'p domain"]
        VALUE["Value<br/>('k,'s) cls value"]
    end
    
    CLS --> SORT
    CLS --> NAME
    CLS --> OBJ
    OBJ --> OID
    CLS --> NULL
    
    CLS --> SLOT
    SLOT --> DOMAIN
    OBJ --> VALUE
    SLOT --> VALUE
    
    style CLS fill:#e1f5fe
    style OBJ fill:#f3e5f5
    style SLOT fill:#e8f5e8
```

The class system provides type safety through OCaml's type system while maintaining runtime flexibility:

| Component | Purpose | Key Operations |
|-----------|---------|----------------|
| `Class.declare` | Create new object classes | Define structure and properties |
| `Object.create` | Instantiate objects | Generate unique identifiers |
| `Class.property` | Define object properties | Associate slots with domains |

Sources: [lib/knowledge/bap_knowledge.ml:1160-1200](), [lib/knowledge/bap_knowledge.mli:645-738]()

### Slots and Domains

Slots define the properties that objects can have, while domains specify the structure and constraints of property values. The domain system ensures monotonic updates and conflict resolution.

```mermaid
graph TB
    subgraph "Domain Types"
        FLAT["Flat Domain<br/>(Equal or Empty)"]
        TOTAL["Total Order<br/>(Comparable Values)"]
        PARTIAL["Partial Order<br/>(Information Content)"]
        POWERSET["Powerset<br/>(Set Union)"]
        MAPPING["Mapping<br/>(Key-Value Pairs)"]
        OPINIONS_DOM["Opinions<br/>(Agent Consensus)"]
    end
    
    subgraph "Built-in Domains"
        STRING["String Domain"]
        BOOL["Boolean Domain"]
        OPTIONAL["Optional Domain"]
    end
    
    subgraph "Domain Operations"
        EMPTY["empty : 'a"]
        ORDER["order : 'a -> 'a -> partial"]
        JOIN["join : 'a -> 'a -> ('a, conflict) result"]
        INSPECT["inspect : 'a -> Sexp.t"]
    end
    
    FLAT --> EMPTY
    TOTAL --> EMPTY
    PARTIAL --> EMPTY
    POWERSET --> EMPTY
    MAPPING --> EMPTY
    OPINIONS_DOM --> EMPTY
    
    EMPTY --> ORDER
    ORDER --> JOIN
    JOIN --> INSPECT
    
    STRING --> FLAT
    BOOL --> OPTIONAL
    OPTIONAL --> FLAT
```

Sources: [lib/knowledge/bap_knowledge.ml:719-854](), [lib/knowledge/bap_knowledge.mli:574-622]()

## Knowledge Representation

### Facts vs Opinions

The Knowledge Base distinguishes between definitive facts and opinion-based information from multiple agents with varying reliability levels.

```mermaid
graph LR
    subgraph "Agent System"
        AGENT["Agent<br/>(Information Source)"]
        RELIABILITY["Reliability Level<br/>(A-E Scale)"]
        WEIGHT["Weight<br/>(Voting Power)"]
    end
    
    subgraph "Fact Types"
        DIRECT["Direct Facts<br/>(provide)"]
        OPINION["Opinion Facts<br/>(suggest)"]
        CONSENSUS["Consensus<br/>(resolve)"]
    end
    
    subgraph "Conflict Resolution"
        VOTE["Vote Counting<br/>(Weight-based)"]
        MERGE["Opinion Merging"]
        CHOICE["Consensus Choice"]
    end
    
    AGENT --> RELIABILITY
    RELIABILITY --> WEIGHT
    AGENT --> OPINION
    DIRECT --> CONSENSUS
    OPINION --> VOTE
    VOTE --> MERGE
    MERGE --> CHOICE
    CHOICE --> CONSENSUS
    
    style AGENT fill:#e1f5fe
    style CONSENSUS fill:#f3e5f5
    style CHOICE fill:#e8f5e8
```

Agent reliability levels and their weights:
- **Authoritative (A)**: Weight 16 - Ground truth sources
- **Reliable (B)**: Weight 8 - High-confidence analysis  
- **Trustworthy (C)**: Weight 4 - Default reliability
- **Doubtful (D)**: Weight 2 - Low-confidence sources
- **Unreliable (E)**: Weight 1 - Fallback information

Sources: [lib/knowledge/bap_knowledge.ml:562-717](), [lib/knowledge/bap_knowledge.mli:147-187]()

## Computation Model

### Promises and Rules

The Knowledge Base supports lazy, incremental computation through promises that are evaluated when properties are accessed. Rules provide documentation and dependency tracking.

```mermaid
graph TB
    subgraph "Promise System"
        PROMISE["Promise<br/>(Lazy Computation)"]
        PROPOSAL["Proposal<br/>(Opinion-based Promise)"]
        REQUIRE["Require<br/>(Mandatory Properties)"]
        GUARD["Guard<br/>(Conditional Computation)"]
    end
    
    subgraph "Execution Context"
        EMPTY_SCOPE["with_empty Scope<br/>(Failure Handling)"]
        CONTEXT_VAR["Context Variables<br/>(Stateful Analysis)"]
        OBSERVER["Observers<br/>(Forward Chaining)"]
    end
    
    subgraph "Rule Documentation"
        RULE_DEF["Rule Definition"]
        REQUIRES["Required Slots"]
        PROVIDES["Provided Slots"]
        PARAMETERS["Dynamic Parameters"]
    end
    
    PROMISE --> EMPTY_SCOPE
    PROPOSAL --> EMPTY_SCOPE
    REQUIRE --> GUARD
    GUARD --> EMPTY_SCOPE
    
    EMPTY_SCOPE --> CONTEXT_VAR
    CONTEXT_VAR --> OBSERVER
    
    RULE_DEF --> REQUIRES
    REQUIRES --> PROVIDES
    PROVIDES --> PARAMETERS
    
    style PROMISE fill:#e1f5fe
    style EMPTY_SCOPE fill:#f3e5f5
    style RULE_DEF fill:#e8f5e8
```

Key computation operations:
- `promise`: Register lazy computation for property
- `collect`: Retrieve property value (triggers promises)
- `provide`: Store direct fact
- `suggest`: Store opinion-based fact
- `require`: Demand non-empty property (fails gracefully)

Sources: [lib/knowledge/bap_knowledge.mli:207-360](), [lib/knowledge/bap_knowledge.ml:969-1063]()

## State Management and Persistence

The Knowledge Base maintains consistent state through monotonic updates and provides serialization for persistence across program runs.

```mermaid
graph LR
    subgraph "State Operations"
        EMPTY_STATE["empty : state"]
        RUN["run : cls -> obj t -> state -> result"]
        LOAD["load : string -> state"]
        SAVE["save : state -> string -> unit"]
    end
    
    subgraph "Serialization"
        TO_BIGSTRING["to_bigstring : state -> Bigstring.t"]
        OF_BIGSTRING["of_bigstring : Bigstring.t -> state"]
        PERSISTENT_TYPES["Persistent Types<br/>(Custom Serialization)"]
    end
    
    subgraph "Persistent Domains"
        STRING_PERSIST["String Persistence"]
        BINABLE_PERSIST["Binable Persistence"]
        DERIVED_PERSIST["Derived Persistence"]
        COLLECTION_PERSIST["Collection Persistence"]
    end
    
    EMPTY_STATE --> RUN
    RUN --> LOAD
    LOAD --> SAVE
    
    TO_BIGSTRING --> OF_BIGSTRING
    OF_BIGSTRING --> PERSISTENT_TYPES
    
    STRING_PERSIST --> PERSISTENT_TYPES
    BINABLE_PERSIST --> PERSISTENT_TYPES
    DERIVED_PERSIST --> PERSISTENT_TYPES
    COLLECTION_PERSIST --> PERSISTENT_TYPES
    
    style RUN fill:#e1f5fe
    style PERSISTENT_TYPES fill:#f3e5f5
```

Sources: [lib/knowledge/bap_knowledge.ml:856-966](), [lib/knowledge/bap_knowledge.mli:363-382]()

## Integration with BAP Components

The Knowledge Base serves as the central coordination point for BAP's analysis pipeline, connecting disassembly, lifting, and semantic analysis.

```mermaid
graph TB
    subgraph "Knowledge Base Integration"
        KB_CORE["Knowledge Base Core"]
        THEORY_SLOTS["Theory Slots<br/>(Core Theory Properties)"]
        BIL_SLOTS["BIL Slots<br/>(BIL-specific Properties)"]
        DISASM_SLOTS["Disasm Slots<br/>(Disassembly Properties)"]
    end
    
    subgraph "BIL Lifter Integration"
        BIL_LIFTER["bil_lifter.ml"]
        BIL_PROMISE["BIL Promise<br/>(Code Generation)"]
        RELOC_FIXUP["Relocation Fixup"]
        OPTIMIZER["BIL Optimizer"]
    end
    
    subgraph "Symbol Resolution"
        REL_SYMBOLIZER["rel_symbolizer.ml"]
        REFS_SLOT["References Slot"]
        PLT_AGENT["PLT Agent<br/>(Symbol Provider)"]
        STUB_RESOLVER["Stub Resolver"]
    end
    
    subgraph "External Integration"
        IMAGE_SPEC["Image Specification"]
        MEMORY_SLOT["Memory Slot"]
        INSN_SLOT["Instruction Slot"]
        TARGET_SLOT["Target Slot"]
    end
    
    KB_CORE --> THEORY_SLOTS
    KB_CORE --> BIL_SLOTS
    KB_CORE --> DISASM_SLOTS
    
    BIL_LIFTER --> BIL_PROMISE
    BIL_PROMISE --> RELOC_FIXUP
    RELOC_FIXUP --> OPTIMIZER
    
    REL_SYMBOLIZER --> REFS_SLOT
    REFS_SLOT --> PLT_AGENT
    PLT_AGENT --> STUB_RESOLVER
    
    IMAGE_SPEC --> KB_CORE
    MEMORY_SLOT --> KB_CORE
    INSN_SLOT --> KB_CORE
    TARGET_SLOT --> KB_CORE
    
    style KB_CORE fill:#e1f5fe
    style BIL_LIFTER fill:#f3e5f5
    style REL_SYMBOLIZER fill:#e8f5e8
```

### Key Integration Points

| Component | KB Usage | Key Slots/Agents |
|-----------|----------|------------------|
| BIL Lifter | Code generation and optimization | `Bil.code`, `Theory.Semantics.slot` |
| Relocations | Address resolution and symbol fixup | `relocations_slot`, `fixup_agent` |
| Symbolizer | External reference resolution | `References.slot`, `plt_agent` |
| Core Theory | Semantic framework integration | `Theory.Label.*`, `Theory.Unit.*` |

Sources: [plugins/bil/bil_lifter.ml:17-371](), [plugins/relocatable/rel_symbolizer.ml:35-247]()

## API Usage Patterns

### Basic Knowledge Operations

```ocaml
(* Creating and accessing properties *)
let* addr = label --> Theory.Label.addr in
let* name = label -->? Theory.Label.name in

(* Providing facts and opinions *)
KB.provide slot obj value;
KB.suggest agent slot obj opinion;

(* Registering computations *)
KB.promise slot (fun obj ->
  (* computation that may reference other properties *)
  KB.collect other_slot obj >>= fun data ->
  KB.return (process data))
```

### Advanced Patterns

```ocaml
(* Conditional computation with guards *)
KB.promise slot (fun obj ->
  KB.guard condition >>= fun () ->
  (* only executes if condition is true *)
  compute_property obj)

(* Context-aware computation *)
let context_var = KB.Context.declare "analysis-state" init_value in
KB.Context.set context_var new_state >>= fun () ->
KB.Context.get context_var >>= fun state ->
(* use state in computation *)
```

Sources: [lib/knowledge/bap_knowledge.mli:455-565](), [lib/bap_types/bap_core_theory_bil_parser.ml:1-184]()

---

# Page: Core Theory

# Core Theory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_core_theory/bap_core_theory.mli](lib/bap_core_theory/bap_core_theory.mli)
- [lib/bap_core_theory/bap_core_theory_program.ml](lib/bap_core_theory/bap_core_theory_program.ml)
- [lib/bap_core_theory/bap_core_theory_program.mli](lib/bap_core_theory/bap_core_theory_program.mli)
- [lib/bap_core_theory/bap_core_theory_target.ml](lib/bap_core_theory/bap_core_theory_target.ml)
- [lib/bap_core_theory/bap_core_theory_target.mli](lib/bap_core_theory/bap_core_theory_target.mli)
- [plugins/primus_lisp/primus_lisp_semantic_primitives.ml](plugins/primus_lisp/primus_lisp_semantic_primitives.ml)
- [plugins/x86/semantics/x86-common.lisp](plugins/x86/semantics/x86-common.lisp)

</details>



## Purpose and Scope

Core Theory is BAP's theoretical foundation and intermediate language framework designed to express the semantics of binary programs. It provides a rigidly typed, extensible language hierarchy that can accurately represent architectural and micro-architectural program behavior while enabling modular analysis development.

This document covers the Core Theory's language hierarchy, type system, semantic framework, and integration with BAP's target system. For information about specific intermediate representations built on Core Theory, see [BIL](#5.1) and [BAP IR](#5.2). For details about the microexecution framework that uses Core Theory, see [Primus](#6.1).

## Language Hierarchy

Core Theory defines a family of languages organized in a subsumption hierarchy, where higher-level languages include all operations of their sublanguages.

### Language Subsumption Diagram

```mermaid
graph TD
    Core["Core<br/>(Complete language)"]
    Trans["Trans<br/>(Transcendental functions)"]
    Float["Float<br/>(Floating-point operations)"]
    Basic["Basic<br/>(Basic operations)"]
    FBasic["FBasic<br/>(Float basic operations)"]
    Minimal["Minimal<br/>(Minimal operations)"]
    Init["Init<br/>(Initialization)"]
    Bool["Bool<br/>(Boolean operations)"]
    Bitv["Bitv<br/>(Bitvector operations)"]
    Memory["Memory<br/>(Memory operations)"]
    Effect["Effect<br/>(Side effects)"]

    Core --> Trans
    Core --> Float
    Trans --> Basic
    Float --> FBasic
    Basic --> Minimal
    FBasic --> Minimal
    Minimal --> Init
    Minimal --> Bool
    Minimal --> Bitv
    Minimal --> Memory
    Minimal --> Effect
```

The hierarchy enables specialized implementations - analyses can target specific sublanguages without dealing with irrelevant operations. Languages are defined structurally, not nominally, allowing arbitrary language combinations.

Sources: [lib/bap_core_theory/bap_core_theory.mli:39-78]()

## Terms and Sorts

Core Theory terms are divided into two fundamental classes: **values** and **effects**.

### Term Classification Hierarchy

```mermaid
graph TD
    Term["Term"]
    Value["Value<br/>(Expressions)"]
    Effect["Effect<br/>(Statements)"]
    
    Bool_Sort["Bool"]
    Bitv_Sort["Bitv[s]<br/>(Bitvectors)"]
    Mem_Sort["Mem[k,s]<br/>(Memories)"]
    Float_Sort["Float[f,s]<br/>(Floating-point)"]
    Rmode_Sort["Rmode<br/>(Rounding mode)"]
    
    Ctrl_Effect["Ctrl[i]<br/>(Control flow)"]
    Data_Effect["Data[i]<br/>(Data flow)"]

    Term --> Value
    Term --> Effect
    
    Value --> Bool_Sort
    Value --> Bitv_Sort
    Value --> Mem_Sort
    Value --> Float_Sort
    Value --> Rmode_Sort
    
    Effect --> Ctrl_Effect
    Effect --> Data_Effect
```

### Sort System

The sort system uses a simple DSL with three construction rules:
- **Symbolic sorts**: `sym` (e.g., `Bool`, `Rmode`)
- **Numeric sorts**: `int` (e.g., width parameters)
- **Applied sorts**: `sort @-> sort` (e.g., `Bitv[32]`, `Mem[32,8]`)

Key sort types defined in the system:

| Sort | Type | Description |
|------|------|-------------|
| `Bool.t` | Boolean | One-bit boolean values |
| `Bitv.t` | Bitvector | Fixed-width bitvectors, parameterized by size |
| `Mem.t` | Memory | Associative arrays indexed by bitvectors |
| `Float.t` | Floating-point | IEEE754-compatible floating-point numbers |
| `Rmode.t` | Rounding mode | Floating-point rounding modes |

Sources: [lib/bap_core_theory/bap_core_theory.mli:81-131](), [lib/bap_core_theory/bap_core_theory.mli:558-661]()

## Variables and Scoping

Core Theory defines three categories of variables with distinct scoping and mutability properties:

### Variable Types

```mermaid
graph TD
    Variables["Variables"]
    Physical["Physical Variables<br/>(Global, mutable)"]
    Virtual["Virtual Variables"]
    Mutable["Mutable Virtual<br/>(Scratch locations)"]
    Immutable["Immutable Virtual<br/>(Local bindings)"]

    Variables --> Physical
    Variables --> Virtual
    Virtual --> Mutable
    Virtual --> Immutable

    Physical_Examples["Examples:<br/>RAX, R0, mem"]
    Mutable_Examples["Examples:<br/>#1, #2048"]
    Immutable_Examples["Examples:<br/>$1, $2"]

    Physical --> Physical_Examples
    Mutable --> Mutable_Examples
    Immutable --> Immutable_Examples
```

- **Physical variables**: Global, mutable variables representing architectural locations (registers, memory banks) with infinite scope and extent
- **Mutable virtual variables**: Unspecified scratch locations for abstracting physical locations
- **Immutable virtual variables**: Local variables with limited scope, ensured immutable by the type system

Sources: [lib/bap_core_theory/bap_core_theory.mli:134-171]()

## Semantic Framework

Core Theory uses the **tagless-final** approach where languages are represented as module signatures rather than abstract syntax trees. This enables multiple simultaneous semantic interpretations.

### Theory Architecture

```mermaid
graph LR
    Signature["Language Signature<br/>(Theory.Core)"] 
    Implementation1["Analysis 1<br/>(Constant Folding)"]
    Implementation2["Analysis 2<br/>(Taint Analysis)"]
    Implementation3["Analysis 3<br/>(BIL Generation)"]
    
    KB["Knowledge Base<br/>(Shared State)"]
    
    Signature --> Implementation1
    Signature --> Implementation2
    Signature --> Implementation3
    
    Implementation1 --> KB
    Implementation2 --> KB
    Implementation3 --> KB
```

### Knowledge Integration

Each theory implementation produces denotations stored as `Knowledge.Value.t` instances. The Knowledge Base enables:
- Multiple simultaneous denotations for each term
- Context-dependent computations
- Fixed-point analysis through the knowledge monad
- Incremental computation and caching

```mermaid
graph TD
    Term["Core Theory Term"]
    KnowledgeValue["Knowledge Value"]
    BIL_Denotation["BIL Denotation"]
    Constant_Analysis["Constant Analysis"]
    Taint_Analysis["Taint Analysis"]
    Custom_Analysis["Custom Analysis"]
    
    Term --> KnowledgeValue
    KnowledgeValue --> BIL_Denotation
    KnowledgeValue --> Constant_Analysis
    KnowledgeValue --> Taint_Analysis
    KnowledgeValue --> Custom_Analysis
```

Sources: [lib/bap_core_theory/bap_core_theory.mli:173-256](), [lib/bap_core_theory/bap_core_theory.mli:258-341]()

## Target System Integration

Core Theory integrates with BAP's target architecture system, providing concrete instantiations for different CPU architectures and ABIs.

### Target Architecture Components

```mermaid
graph TD
    Target["Target.t"]
    Endianness["Endianness<br/>(le/eb/bi)"]
    System["System<br/>(linux/darwin/windows)"]
    ABI["ABI<br/>(gnu/eabi/cdecl)"]
    Registers["Register Definitions"]
    Memory["Memory Layout"]
    
    Target --> Endianness
    Target --> System
    Target --> ABI
    Target --> Registers
    Target --> Memory
    
    RegisterRoles["Register Roles"]
    Aliasing["Register Aliasing"]
    
    Registers --> RegisterRoles
    Registers --> Aliasing
    
    DataMem["Data Memory<br/>(Mem.t Var.t)"]
    CodeMem["Code Memory<br/>(Mem.t Var.t)"]
    
    Memory --> DataMem
    Memory --> CodeMem
```

### Primitive Operations

The system provides semantic primitives through Primus Lisp, connecting high-level operations to Core Theory terms:

| Operation Category | Examples | Core Theory Integration |
|-------------------|----------|------------------------|
| Arithmetic | `+`, `-`, `*`, `/` | Bitvector operations with type coercion |
| Bitwise | `logand`, `logor`, `lshift` | Direct bitvector manipulation |
| Memory | `load-byte`, `store-word` | Memory theory operations |
| Control Flow | `exec-addr`, `goto-subinstruction` | Effect theory with control flow |
| Floating Point | `+.`, `fsqrt`, `fabs` | Float theory with rounding modes |

Sources: [lib/bap_core_theory/bap_core_theory_target.mli:1-244](), [plugins/primus_lisp/primus_lisp_semantic_primitives.ml:8-365]()

## Code Lifting and Parsing

Core Theory includes facilities for lifting binary machine code to typed terms through the `Parser` module.

### Lifting Pipeline

```mermaid
graph LR
    MachineCode["Machine Code<br/>(Untyped bytes)"]
    Parser["Parser Module<br/>(bap_core_theory.mli)"]
    TypedTerms["Typed Core Theory Terms"]
    Analysis["Analysis Framework"]
    
    MachineCode --> Parser
    Parser --> TypedTerms
    TypedTerms --> Analysis
    
    subgraph "Lifting Challenges"
        Untyped["Untyped Input"]
        RigidTypes["Rigid Type System"]
        ArchDetails["Architecture Details"]
    end
    
    MachineCode --> Untyped
    Parser --> RigidTypes
    TypedTerms --> ArchDetails
```

The lifting process addresses the fundamental challenge of converting untyped machine code into rigidly typed Core Theory terms while preserving architectural semantics.

Sources: [lib/bap_core_theory/bap_core_theory.mli:343-364]()

## Integration with BAP Ecosystem

Core Theory serves as the foundation for BAP's analysis capabilities, connecting to multiple system components:

```mermaid
graph TD
    CoreTheory["Core Theory<br/>(bap_core_theory.mli)"]
    
    BIL["BIL<br/>(Binary Intermediate Language)"]
    BIR["BIR<br/>(BAP Intermediate Representation)"]
    Primus["Primus<br/>(Microexecution Framework)"]
    Targets["Target System<br/>(Architecture Support)"]
    KB["Knowledge Base<br/>(Fact Repository)"]
    
    CoreTheory --> BIL
    CoreTheory --> BIR
    CoreTheory --> Primus
    CoreTheory --> Targets
    CoreTheory --> KB
    
    Analyses["Analysis Plugins"]
    Lifters["Instruction Lifters"]
    Semantics["Semantic Definitions"]
    
    BIL --> Analyses
    Primus --> Lifters
    Targets --> Semantics
    
    X86Example["x86 Semantics<br/>(x86-common.lisp)"]
    PrimusLisp["Primus Lisp<br/>(Semantic Primitives)"]
    
    Semantics --> X86Example
    CoreTheory --> PrimusLisp
```

The modular design allows analyses to operate at different abstraction levels while maintaining semantic consistency across the entire platform.

Sources: [lib/bap_core_theory/bap_core_theory.mli:1-5](), [plugins/x86/semantics/x86-common.lisp:1-36](), [lib/bap_core_theory/bap_core_theory_program.mli:1-107]()

---

# Page: Binary Processing Pipeline

# Binary Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap/bap.mli](lib/bap/bap.mli)
- [lib/bap/bap_project.ml](lib/bap/bap_project.ml)
- [lib/bap/bap_project.mli](lib/bap/bap_project.mli)
- [lib/bap_image/bap_image.ml](lib/bap_image/bap_image.ml)
- [lib/bap_image/bap_image.mli](lib/bap_image/bap_image.mli)
- [lib/bap_llvm/bap_llvm_loader.ml](lib/bap_llvm/bap_llvm_loader.ml)
- [lib/bap_llvm/llvm_coff_loader.hpp](lib/bap_llvm/llvm_coff_loader.hpp)
- [lib/bap_llvm/llvm_disasm.cpp](lib/bap_llvm/llvm_disasm.cpp)
- [lib/bap_llvm/llvm_elf_loader.hpp](lib/bap_llvm/llvm_elf_loader.hpp)
- [lib/bap_llvm/llvm_loader.hpp](lib/bap_llvm/llvm_loader.hpp)
- [lib/bap_llvm/llvm_macho_loader.hpp](lib/bap_llvm/llvm_macho_loader.hpp)
- [lib/bap_llvm/llvm_primitives.cpp](lib/bap_llvm/llvm_primitives.cpp)
- [lib/bap_llvm/llvm_primitives.hpp](lib/bap_llvm/llvm_primitives.hpp)
- [oasis/llvm.setup.ml.in](oasis/llvm.setup.ml.in)
- [plugins/x86/x86_mov_offset.ml](plugins/x86/x86_mov_offset.ml)

</details>



## Purpose and Scope

The binary processing pipeline is the core infrastructure that transforms raw binary files into structured, analyzable representations within BAP. This document covers the complete flow from initial file loading through memory modeling to the creation of structured project representations that can be analyzed. 

For information about the disassembly and control flow graph construction that occurs after binary processing, see [Disassembly and CFG Construction](#4.2). For details about memory region management and addressing, see [Memory Management](#4.3). For the higher-level project orchestration that uses this pipeline, see [Project Management](#3.1).

## Pipeline Overview

The binary processing pipeline transforms binary inputs through several key stages, each handled by specialized components within BAP's layered architecture. The pipeline follows a clear data flow from raw bytes to structured program representations.

```mermaid
flowchart LR
    subgraph "Input Layer"
        BINARY["Binary Files"]
        RAW["Raw Data"] 
        STRING["String Data"]
    end
    
    subgraph "Loading Layer"
        INPUT_MOD["Input Module"]
        LOADERS["Backend Loaders"]
        LLVM_LOADER["LLVM Loader"]
        IMAGE_CREATE["Image.create"]
    end
    
    subgraph "Processing Layer"
        IMAGE_PARSE["Image Parsing"]
        SPEC_GEN["Spec Generation"]
        MEMORY_MAP["Memory Mapping"]
        SEGMENT_PROC["Segment Processing"]
    end
    
    subgraph "Integration Layer"
        PROJECT_CREATE["Project.create"]
        STATE_MGMT["State Management"]
        FINAL_PROJ["Project.t"]
    end
    
    BINARY --> INPUT_MOD
    RAW --> INPUT_MOD
    STRING --> INPUT_MOD
    
    INPUT_MOD --> LOADERS
    LOADERS --> LLVM_LOADER
    LOADERS --> IMAGE_CREATE
    
    IMAGE_CREATE --> IMAGE_PARSE
    IMAGE_PARSE --> SPEC_GEN
    SPEC_GEN --> MEMORY_MAP
    MEMORY_MAP --> SEGMENT_PROC
    
    SEGMENT_PROC --> PROJECT_CREATE
    PROJECT_CREATE --> STATE_MGMT
    STATE_MGMT --> FINAL_PROJ
```

**Binary Processing Pipeline Flow**

The pipeline handles three main types of inputs and processes them through multiple layers before producing the final project representation that other BAP components can analyze.

Sources: [lib/bap/bap_project.ml:198-380](), [lib/bap_image/bap_image.ml:386-412](), [lib/bap/bap.mli:16-125]()

## Input Sources and Handling

BAP's `Input` module provides a unified interface for handling diverse binary input sources. Each input type follows a different path through the loading infrastructure but converges on a common internal representation.

```mermaid
graph TD
    subgraph "Input.t Constructors"
        LOAD["Input.load"]
        FILE["Input.file"] 
        RAW_FILE["Input.raw_file"]
        FROM_STRING["Input.from_string"]
        FROM_BIGSTRING["Input.from_bigstring"]
        BINARY["Input.binary"]
        CUSTOM["Input.custom"]
    end
    
    subgraph "Input Processing"
        INPUT_RESULT["Input.result"]
        ARCH_DETECT["Architecture Detection"]
        TARGET_COMPUTE["Target Computation"]
        SPEC_CREATE["Spec Creation"]
    end
    
    subgraph "Backend Selection"
        LOADER_REGISTRY["Loader Registry"]
        LLVM_BACKEND["LLVM Backend"]
        IMAGE_BACKEND["Image Backend"]  
        CUSTOM_BACKEND["Custom Backend"]
    end
    
    LOAD --> INPUT_RESULT
    FILE --> INPUT_RESULT
    RAW_FILE --> INPUT_RESULT
    FROM_STRING --> INPUT_RESULT
    FROM_BIGSTRING --> INPUT_RESULT
    BINARY --> INPUT_RESULT
    CUSTOM --> INPUT_RESULT
    
    INPUT_RESULT --> ARCH_DETECT
    ARCH_DETECT --> TARGET_COMPUTE
    TARGET_COMPUTE --> SPEC_CREATE
    
    SPEC_CREATE --> LOADER_REGISTRY
    LOADER_REGISTRY --> LLVM_BACKEND
    LOADER_REGISTRY --> IMAGE_BACKEND
    LOADER_REGISTRY --> CUSTOM_BACKEND
```

**Input Sources and Backend Selection**

The `Input` module manages different input sources and selects appropriate backends based on file format detection and user preferences. Each input type provides specific metadata that guides the processing pipeline.

### Input Types and Characteristics

| Input Constructor | Purpose | Key Parameters | Backend Selection |
|------------------|---------|----------------|-------------------|
| `Input.load` | General file loading | `?target`, `?loader`, `?libraries` | Auto-detect or explicit |
| `Input.file` | Simple file loading | `?loader`, `filename` | Based on file format |
| `Input.raw_file` | Raw binary data | `?base`, `target`, `filename` | Bypasses format detection |
| `Input.from_string` | String-based input | `?base`, `target`, `data` | Direct processing |
| `Input.custom` | User-defined input | `?finish`, `?code`, `?data`, `target` | Custom processing |

Sources: [lib/bap/bap_project.ml:330-376](), [lib/bap/bap_project.mli:87-119]()

## Image Loading and Backend Architecture

The image loading system uses a plugin-based architecture where different backends handle specific binary formats. The LLVM backend serves as the primary loader for most common formats, while custom backends can be registered for specialized formats.

```mermaid
graph TB
    subgraph "Image.create Interface"
        CREATE_CALL["Image.create filename"]
        BACKEND_PARAM["?backend parameter"]
        FORMAT_DETECT["Format Detection"]
    end
    
    subgraph "Backend Registry"
        AVAILABLE_BACKENDS["Image.available_backends"]
        FIND_LOADER["Image.find_loader"]
        REGISTER_LOADER["Image.register_loader"]
        LLVM_REGISTERED["LLVM Backend"]
    end
    
    subgraph "LLVM Loading Pipeline"
        LLVM_LOAD_STUB["bap_llvm_load_stub"]
        BINARY_ANALYSIS["Binary Format Analysis"]
        OGRE_SPEC_GEN["Ogre Specification Generation"]
        FORMAT_SPECIFIC["Format-Specific Processing"]
    end
    
    subgraph "Format Handlers"
        ELF_LOADER["llvm_elf_loader.hpp"]
        COFF_LOADER["llvm_coff_loader.hpp"] 
        MACHO_LOADER["llvm_macho_loader.hpp"]
        PRIMITIVES["llvm_primitives.hpp"]
    end
    
    CREATE_CALL --> BACKEND_PARAM
    BACKEND_PARAM --> FORMAT_DETECT
    FORMAT_DETECT --> AVAILABLE_BACKENDS
    
    AVAILABLE_BACKENDS --> FIND_LOADER
    FIND_LOADER --> LLVM_REGISTERED
    LLVM_REGISTERED --> LLVM_LOAD_STUB
    
    LLVM_LOAD_STUB --> BINARY_ANALYSIS
    BINARY_ANALYSIS --> FORMAT_SPECIFIC
    FORMAT_SPECIFIC --> ELF_LOADER
    FORMAT_SPECIFIC --> COFF_LOADER
    FORMAT_SPECIFIC --> MACHO_LOADER
    FORMAT_SPECIFIC --> PRIMITIVES
    
    FORMAT_SPECIFIC --> OGRE_SPEC_GEN
```

**Image Loading Backend Architecture**

The image loading system delegates to format-specific loaders that extract structural information and generate Ogre specifications describing the binary's layout and metadata.

### LLVM Backend Implementation

The LLVM backend, implemented in C++, provides comprehensive support for major binary formats through specialized loaders:

- **ELF Loader** [`lib/bap_llvm/llvm_elf_loader.hpp`](): Handles ELF executables and objects, extracting program headers, section headers, symbols, and relocations
- **COFF Loader** [`lib/bap_llvm/llvm_coff_loader.hpp`](): Processes Windows PE/COFF files, including import/export tables and debugging information
- **Mach-O Loader** [`lib/bap_llvm/llvm_macho_loader.hpp`](): Parses macOS executables, handling load commands, segments, and dynamic linking information

Each loader follows a common pattern of emitting structured data into an Ogre document that describes the binary's organization.

Sources: [lib/bap_llvm/bap_llvm_loader.ml:19-32](), [lib/bap_llvm/llvm_loader.hpp:126-137](), [lib/bap_image/bap_image.ml:373-376]()

## Memory Model and Representation

Once image data is loaded and parsed, BAP constructs a comprehensive memory model that represents the binary's layout in memory. This model forms the foundation for all subsequent analysis by providing structured access to code and data regions.

```mermaid
graph TB
    subgraph "Image Specification"
        OGRE_DOC["Ogre.doc"]
        SPEC_FIELDS["Spec Fields"]
        DERIVE_COMPONENTS["Derive Components"]
    end
    
    subgraph "Memory Construction"
        FROM_SPEC["from_spec"]
        MAKE_SEGTAB["make_segtab"]
        MAKE_SYMTAB["make_symtab"] 
        MEMORY_MAPPING["Memory Mapping"]
    end
    
    subgraph "Memory Structures"
        SEGMENTS["segment table"]
        SYMBOLS["symbol table"]
        MEMMAP["value memmap"]
        WORDS["words"]
    end
    
    subgraph "Access Functions"
        MEMORY_OF_SEGMENT["memory_of_segment"]
        MEMORY_OF_SYMBOL["memory_of_symbol"]
        SYMBOLS_OF_SEGMENT["symbols_of_segment"]
        SEGMENT_OF_SYMBOL["segment_of_symbol"]
    end
    
    OGRE_DOC --> SPEC_FIELDS
    SPEC_FIELDS --> DERIVE_COMPONENTS
    DERIVE_COMPONENTS --> FROM_SPEC
    
    FROM_SPEC --> MAKE_SEGTAB
    FROM_SPEC --> MAKE_SYMTAB
    FROM_SPEC --> MEMORY_MAPPING
    
    MAKE_SEGTAB --> SEGMENTS
    MAKE_SYMTAB --> SYMBOLS
    MEMORY_MAPPING --> MEMMAP
    MEMORY_MAPPING --> WORDS
    
    SEGMENTS --> MEMORY_OF_SEGMENT
    SYMBOLS --> MEMORY_OF_SYMBOL
    SEGMENTS --> SYMBOLS_OF_SEGMENT
    SYMBOLS --> SEGMENT_OF_SYMBOL
```

**Memory Model Construction and Access**

The memory model provides multiple views of the binary's content, allowing efficient access to different types of information through specialized data structures and access functions.

### Memory Structure Components

The memory model consists of several interconnected data structures:

- **`segment table`**: Maps memory regions to segment metadata including permissions and file offsets
- **`symbol table`**: Associates memory locations with symbolic names and type information  
- **`value memmap`**: Provides tagged memory regions with arbitrary metadata attachments
- **`words`**: Enables efficient access to word-sized data at different bit widths

The `from_spec` function [`lib/bap_image/bap_image.ml:386-411`]() orchestrates the construction of these structures from the parsed image specification.

Sources: [lib/bap_image/bap_image.ml:338-347](), [lib/bap_image/bap_image.ml:430-442](), [lib/bap_image/bap_image.ml:281-330]()

## Project Integration and State Management

The final stage of the binary processing pipeline integrates all processed components into a `Project.t` that serves as the central coordination point for analysis. This integration handles state management, library linking, and prepares the project for analysis passes.

```mermaid
graph LR
    subgraph "Project Construction"
        COMPUTE_UNITS["compute_units"]
        MAIN_UNIT["Main Unit"]
        LIB_UNITS["Library Units"]
        STATE_INIT["State Initialization"]
    end
    
    subgraph "State Management"
        STATE_SLOT["State.slot"]
        DISASSEMBLY_STATE["disassembly state"]
        SUBROUTINES_STATE["subroutines state"]
        KB_INTEGRATION["KB Integration"]
    end
    
    subgraph "Final Project"
        PROJECT_T["Project.t"]
        MAIN_INFO["main: unit_info"]
        LIBRARIES["libraries: library list"]
        STORAGE["storage: dict"]
        PROGRAM["program: program term"]
    end
    
    subgraph "Analysis Preparation"
        PASS_SYSTEM["Pass System"]
        MEMORY_ACCESS["Memory Access"]
        SYMBOL_ACCESS["Symbol Access"]
        PROGRAM_ACCESS["Program Access"]
    end
    
    COMPUTE_UNITS --> MAIN_UNIT
    COMPUTE_UNITS --> LIB_UNITS
    MAIN_UNIT --> STATE_INIT
    LIB_UNITS --> STATE_INIT
    
    STATE_INIT --> STATE_SLOT
    STATE_SLOT --> DISASSEMBLY_STATE
    STATE_SLOT --> SUBROUTINES_STATE
    STATE_SLOT --> KB_INTEGRATION
    
    KB_INTEGRATION --> PROJECT_T
    PROJECT_T --> MAIN_INFO
    PROJECT_T --> LIBRARIES
    PROJECT_T --> STORAGE
    PROJECT_T --> PROGRAM
    
    PROJECT_T --> PASS_SYSTEM
    PROJECT_T --> MEMORY_ACCESS
    PROJECT_T --> SYMBOL_ACCESS
    PROJECT_T --> PROGRAM_ACCESS
```

**Project Integration and Analysis Preparation**

The project integration phase combines all processed binary components into a unified analysis target while establishing the infrastructure needed for analysis passes and state management.

### Project Structure

The final `Project.t` structure contains:

- **`main`**: Primary unit information including architecture, memory layout, and symbols
- **`libraries`**: Additional linked libraries with their own unit information  
- **`storage`**: Extensible dictionary for pass-specific data
- **`program`**: Lifted program representation ready for analysis

The `compute_units` function [`lib/bap_project.ml:485-494`]() coordinates the creation of unit information for both the main binary and any linked libraries, while the Knowledge Base integration ensures consistent state management across analysis passes.

Sources: [lib/bap/bap_project.ml:485-534](), [lib/bap/bap_project.ml:157-163](), [lib/bap/bap_project.ml:118-138]()

---

# Page: Image Loading and Parsing

# Image Loading and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap/bap.mli](lib/bap/bap.mli)
- [lib/bap/bap_project.ml](lib/bap/bap_project.ml)
- [lib/bap/bap_project.mli](lib/bap/bap_project.mli)
- [lib/bap_image/bap_image.ml](lib/bap_image/bap_image.ml)
- [lib/bap_image/bap_image.mli](lib/bap_image/bap_image.mli)
- [lib/bap_llvm/bap_llvm_loader.ml](lib/bap_llvm/bap_llvm_loader.ml)
- [lib/bap_llvm/llvm_coff_loader.hpp](lib/bap_llvm/llvm_coff_loader.hpp)
- [lib/bap_llvm/llvm_disasm.cpp](lib/bap_llvm/llvm_disasm.cpp)
- [lib/bap_llvm/llvm_elf_loader.hpp](lib/bap_llvm/llvm_elf_loader.hpp)
- [lib/bap_llvm/llvm_loader.hpp](lib/bap_llvm/llvm_loader.hpp)
- [lib/bap_llvm/llvm_macho_loader.hpp](lib/bap_llvm/llvm_macho_loader.hpp)
- [lib/bap_llvm/llvm_primitives.cpp](lib/bap_llvm/llvm_primitives.cpp)
- [lib/bap_llvm/llvm_primitives.hpp](lib/bap_llvm/llvm_primitives.hpp)
- [oasis/llvm.setup.ml.in](oasis/llvm.setup.ml.in)
- [plugins/x86/x86_mov_offset.ml](plugins/x86/x86_mov_offset.ml)

</details>



Image loading and parsing forms the foundation of BAP's binary analysis pipeline, responsible for taking raw binary files and extracting their structural information into BAP's unified image representation. This system handles multiple binary formats (ELF, PE/COFF, Mach-O) and provides the memory model layer that feeds into disassembly and analysis.

For information about disassembly and control flow graph construction that follows image loading, see [Disassembly and CFG Construction](#4.2). For details about the project management system that orchestrates the overall pipeline, see [Project Management](#3.1).

## System Architecture

The image loading system uses a layered architecture with pluggable backends for different binary formats. The core system is built around the `Image.t` type and provides a unified interface regardless of the underlying binary format.

### Image Loading Pipeline

```mermaid
flowchart TD
    subgraph "Input Sources"
        BIN["Binary Files<br/>(file paths)"]
        DATA["Raw Data<br/>(Bigstring.t)"]
        SPEC["Specification<br/>(Ogre.doc)"]
    end
    
    subgraph "Entry Points"
        CREATE["Image.create"]
        OF_STRING["Image.of_string"]  
        OF_BIGSTRING["Image.of_bigstring"]
        FROM_SPEC["Image.from_spec"]
    end
    
    subgraph "Backend Selection"
        FIND_LOADER["find_loader"]
        LLVM_BACKEND["LLVM Backend"]
        LEGACY_BACKEND["Legacy Backends"]
    end
    
    subgraph "Format-Specific Loaders"
        ELF_LOADER["llvm_elf_loader.hpp"]
        COFF_LOADER["llvm_coff_loader.hpp"] 
        MACHO_LOADER["llvm_macho_loader.hpp"]
    end
    
    subgraph "Parsing and Extraction"
        OGRE_DOC["Ogre Document<br/>Generation"]
        DERIVE["Derive.image"]
        SPEC_PARSING["Spec Parsing"]
    end
    
    subgraph "Image Construction"
        IMAGE_T["Image.t"]
        SEGMENTS["segment table"]
        SYMBOLS["symbol table"]
        MEMORY["value memmap"]
    end
    
    BIN --> CREATE
    DATA --> OF_STRING
    DATA --> OF_BIGSTRING
    SPEC --> FROM_SPEC
    
    CREATE --> FIND_LOADER
    OF_STRING --> FIND_LOADER
    OF_BIGSTRING --> FIND_LOADER
    
    FIND_LOADER --> LLVM_BACKEND
    FIND_LOADER --> LEGACY_BACKEND
    
    LLVM_BACKEND --> ELF_LOADER
    LLVM_BACKEND --> COFF_LOADER
    LLVM_BACKEND --> MACHO_LOADER
    
    ELF_LOADER --> OGRE_DOC
    COFF_LOADER --> OGRE_DOC
    MACHO_LOADER --> OGRE_DOC
    
    OGRE_DOC --> DERIVE
    FROM_SPEC --> SPEC_PARSING
    
    DERIVE --> IMAGE_T
    SPEC_PARSING --> IMAGE_T
    
    IMAGE_T --> SEGMENTS
    IMAGE_T --> SYMBOLS
    IMAGE_T --> MEMORY
```

**Sources:** [lib/bap_image/bap_image.ml:440-443](), [lib/bap_image/bap_image.mli:18-21](), [lib/bap_llvm/llvm_loader.hpp:126-137]()

## LLVM-Based Backend Architecture

The primary image loading implementation uses LLVM's object file parsing capabilities through C++ loaders that are wrapped by OCaml interfaces.

### Backend Loader Structure

```mermaid
flowchart TD
    subgraph "OCaml Interface Layer"
        BAP_LLVM_LOADER["bap_llvm_loader.ml"]
        PRIMITIVE["Primitive.llvm_load"]
        OGRE_WRAPPER["Ogre Integration"]
    end
    
    subgraph "C++ Loader Core"
        LLVM_LOADER["llvm_loader.hpp"]
        GET_BINARY["get_binary()"]
        LOAD_DISPATCHER["load() dispatcher"]
    end
    
    subgraph "Format-Specific C++ Loaders"
        ELF["llvm_elf_loader.hpp<br/>load&lt;ELFObjectFile&gt;"]
        COFF["llvm_coff_loader.hpp<br/>load(COFFObjectFile)"]
        MACHO["llvm_macho_loader.hpp<br/>load(MachOObjectFile)"]
    end
    
    subgraph "LLVM Object File API"
        LLVM_ELF["ELF32/64LEObjectFile<br/>ELF32/64BEObjectFile"]
        LLVM_COFF["COFFObjectFile"]
        LLVM_MACHO["MachOObjectFile"]
        PRIMITIVES["llvm_primitives.hpp<br/>symbol_address()<br/>section_name()"]
    end
    
    subgraph "Output Format"
        OGRE_DOC["ogre_doc"]
        ENTRIES["s.entry() calls"]
        SCHEME["Standardized Schema"]
    end
    
    BAP_LLVM_LOADER --> PRIMITIVE
    PRIMITIVE --> LLVM_LOADER
    
    LLVM_LOADER --> GET_BINARY
    GET_BINARY --> LOAD_DISPATCHER
    
    LOAD_DISPATCHER --> ELF
    LOAD_DISPATCHER --> COFF  
    LOAD_DISPATCHER --> MACHO
    
    ELF --> LLVM_ELF
    COFF --> LLVM_COFF
    MACHO --> LLVM_MACHO
    
    LLVM_ELF --> PRIMITIVES
    LLVM_COFF --> PRIMITIVES
    LLVM_MACHO --> PRIMITIVES
    
    ELF --> OGRE_DOC
    COFF --> OGRE_DOC
    MACHO --> OGRE_DOC
    
    OGRE_DOC --> ENTRIES
    ENTRIES --> SCHEME
    
    SCHEME --> OGRE_WRAPPER
```

**Sources:** [lib/bap_llvm/bap_llvm_loader.ml:19-32](), [lib/bap_llvm/llvm_loader.hpp:126-137](), [lib/bap_llvm/llvm_primitives.hpp:14-53]()

## Image Representation and Data Structures

Once loaded, binary files are represented using BAP's unified image types that abstract away format-specific details.

### Core Image Components

```mermaid
flowchart TD
    subgraph "Image.t Structure"
        IMAGE["Image.t"]
        DOC["doc: Ogre.doc"]
        SPEC["spec: Spec.t"] 
        DATA["data: Bigstring.t"]
        NAME["name: string option"]
    end
    
    subgraph "Memory Structures"
        SEGMENTS_TABLE["segments: segment table"]
        SYMBOLS_TABLE["symbols: symbol table"]
        MEMORY_MAP["memory: value memmap"]
        WORDS["words: word tables"]
    end
    
    subgraph "Segment Information"
        SEGMENT_T["Segment.t"]
        SEG_NAME["name: string"]
        SEG_ADDR["addr: addr"]
        SEG_SIZE["size: int"]
        SEG_PERMS["r/w/x permissions"]
    end
    
    subgraph "Symbol Information"  
        SYMBOL_T["Symbol.t"]
        SYM_NAME["name: string"]
        SYM_INFO["symbol_info"]
        SYM_KINDS["kinds: [`Code | `Debug | `Dyn]"]
        SYM_LOCNS["extra_locns: location list"]
    end
    
    subgraph "Memory Mapping"
        MEMMAP["value memmap"]
        MEM_REGIONS["memory regions"]
        VALUE_TAGS["Value.Tag annotations"]
        SEGMENT_TAG["segment tag"]
        SYMBOL_TAG["symbol tag"]
        SECTION_TAG["section tag"]
    end
    
    IMAGE --> DOC
    IMAGE --> SPEC
    IMAGE --> DATA
    IMAGE --> NAME
    
    IMAGE --> SEGMENTS_TABLE
    IMAGE --> SYMBOLS_TABLE
    IMAGE --> MEMORY_MAP
    IMAGE --> WORDS
    
    SEGMENTS_TABLE --> SEGMENT_T
    SEGMENT_T --> SEG_NAME
    SEGMENT_T --> SEG_ADDR
    SEGMENT_T --> SEG_SIZE
    SEGMENT_T --> SEG_PERMS
    
    SYMBOLS_TABLE --> SYMBOL_T
    SYMBOL_T --> SYM_NAME
    SYMBOL_T --> SYM_INFO
    SYM_INFO --> SYM_KINDS
    SYM_INFO --> SYM_LOCNS
    
    MEMORY_MAP --> MEMMAP
    MEMMAP --> MEM_REGIONS
    MEM_REGIONS --> VALUE_TAGS
    VALUE_TAGS --> SEGMENT_TAG
    VALUE_TAGS --> SYMBOL_TAG
    VALUE_TAGS --> SECTION_TAG
```

**Sources:** [lib/bap_image/bap_image.ml:230-243](), [lib/bap_image/bap_image.ml:83-120](), [lib/bap_image/bap_image.ml:248-279]()

## Project Integration

The image loading system integrates with BAP's project management through the `Project.Input` module, which handles loading binaries and converting them into analyzable projects.

### Project Input Pipeline

```mermaid
flowchart LR
    subgraph "Input Sources"
        FILE_INPUT["Input.file"]
        BINARY_INPUT["Input.binary"] 
        RAW_INPUT["Input.raw_file"]
        CUSTOM_INPUT["Input.custom"]
    end
    
    subgraph "Input Processing"
        INPUT_T["Input.t"]
        INPUT_RESULT["Input.result"]
        FINISH_FN["finish function"]
    end
    
    subgraph "Project Creation"
        PROJECT_CREATE["Project.create"]
        COMPUTE_UNIT["compute_unit"]
        WITH_FILENAME["with_filename"]
    end
    
    subgraph "Image Integration"
        MEMORY_SLOT["memory_slot"]
        TARGET_SPEC["target specification"]
        UNIT_INFO["unit_info"]
    end
    
    FILE_INPUT --> INPUT_T
    BINARY_INPUT --> INPUT_T
    RAW_INPUT --> INPUT_T
    CUSTOM_INPUT --> INPUT_T
    
    INPUT_T --> INPUT_RESULT
    INPUT_RESULT --> FINISH_FN
    
    INPUT_RESULT --> PROJECT_CREATE
    PROJECT_CREATE --> COMPUTE_UNIT
    COMPUTE_UNIT --> WITH_FILENAME
    
    WITH_FILENAME --> MEMORY_SLOT
    WITH_FILENAME --> TARGET_SPEC
    COMPUTE_UNIT --> UNIT_INFO
```

**Sources:** [lib/bap/bap_project.ml:198-376](), [lib/bap/bap_project.ml:42-58](), [lib/bap/bap_project.ml:442-494]()

## Format-Specific Processing

Each binary format has specialized processing logic to extract format-specific information while producing a standardized output schema.

### ELF Processing

The ELF loader handles both 32-bit and 64-bit ELF files in little and big endian formats:

| Component | Function | Description |
|-----------|----------|-------------|
| `emit_program_headers` | Extract loadable segments | Maps PT_LOAD segments to memory regions |
| `emit_section_headers` | Extract section information | Processes section names, addresses, permissions |
| `emit_symbol_entries` | Extract symbol table | Handles both static and dynamic symbol tables |
| `emit_relocations` | Extract relocation entries | Processes relocation information for linking |

**Sources:** [lib/bap_llvm/llvm_elf_loader.hpp:103-231]()

### COFF/PE Processing  

The COFF loader handles Windows PE files and object files:

| Component | Function | Description |
|-----------|----------|-------------|
| `emit_sections` | Extract section headers | Maps COFF sections with permissions |
| `emit_symbols` | Extract symbol table | Processes COFF symbol table entries |
| `emit_exported_symbols` | Extract export table | Handles PE export directory |
| `emit_import_directories` | Extract dependencies | Lists required DLLs |

**Sources:** [lib/bap_llvm/llvm_coff_loader.hpp:144-354]()

### Mach-O Processing

The Mach-O loader handles macOS/iOS binaries:

| Component | Function | Description |
|-----------|----------|-------------|
| `emit_macho_command` | Process load commands | Handles segment and symbol commands |
| `emit_sections` | Extract section information | Maps Mach-O sections to memory |
| `emit_symbols` | Extract symbol table | Processes Mach-O symbol entries |
| `emit_libraries` | Extract dependencies | Lists required dynamic libraries |

**Sources:** [lib/bap_llvm/llvm_macho_loader.hpp:91-337]()

## Loader Registration and Backend Selection

The system uses a plugin-like architecture where different loaders can be registered and selected based on the binary format or user preference.

```mermaid
flowchart TD
    subgraph "Backend Registration"
        REGISTER_BACKEND["register_backend"]
        REGISTER_LOADER["register_loader"]
        BACKENDS_TABLE["backends: String.Table.t"]
    end
    
    subgraph "Format Detection"
        GET_BINARY["get_binary()"]
        IS_COFF["object->isCOFF()"]
        IS_ELF["object->isELF()"]
        IS_MACHO["object->isMachO()"]
    end
    
    subgraph "Loader Dispatch"
        LOAD_COFF["load_coff()"]
        LOAD_ELF["load_elf()"]
        LOAD_MACHO["load_macho()"]
    end
    
    REGISTER_BACKEND --> BACKENDS_TABLE
    REGISTER_LOADER --> BACKENDS_TABLE
    
    BACKENDS_TABLE --> GET_BINARY
    GET_BINARY --> IS_COFF
    GET_BINARY --> IS_ELF
    GET_BINARY --> IS_MACHO
    
    IS_COFF --> LOAD_COFF
    IS_ELF --> LOAD_ELF
    IS_MACHO --> LOAD_MACHO
```

**Sources:** [lib/bap_image/bap_image.ml:440-443](), [lib/bap_llvm/llvm_loader.hpp:133-136](), [lib/bap/bap_project.ml:235-237]()

The image loading and parsing system provides the essential foundation for BAP's binary analysis capabilities, converting raw binary files into structured representations that enable subsequent disassembly, analysis, and transformation phases.

---

# Page: Disassembly and CFG Construction

# Disassembly and CFG Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_disasm/bap_disasm_basic.ml](lib/bap_disasm/bap_disasm_basic.ml)
- [lib/bap_disasm/bap_disasm_basic.mli](lib/bap_disasm/bap_disasm_basic.mli)
- [lib/bap_disasm/bap_disasm_brancher.ml](lib/bap_disasm/bap_disasm_brancher.ml)
- [lib/bap_disasm/bap_disasm_brancher.mli](lib/bap_disasm/bap_disasm_brancher.mli)
- [lib/bap_disasm/bap_disasm_insn.ml](lib/bap_disasm/bap_disasm_insn.ml)
- [lib/bap_disasm/bap_disasm_insn.mli](lib/bap_disasm/bap_disasm_insn.mli)
- [lib/bap_disasm/bap_disasm_rec.ml](lib/bap_disasm/bap_disasm_rec.ml)
- [lib/bap_disasm/bap_disasm_reconstructor.ml](lib/bap_disasm/bap_disasm_reconstructor.ml)
- [lib/bap_disasm/bap_disasm_symtab.ml](lib/bap_disasm/bap_disasm_symtab.ml)
- [lib/bap_disasm/bap_disasm_symtab.mli](lib/bap_disasm/bap_disasm_symtab.mli)
- [lib/bap_image/bap_memory.ml](lib/bap_image/bap_memory.ml)
- [lib/bap_image/bap_memory.mli](lib/bap_image/bap_memory.mli)
- [lib/bap_types/bap_arch.ml](lib/bap_types/bap_arch.ml)
- [oasis/relocatable](oasis/relocatable)
- [plugins/phoenix/phoenix_printing.ml](plugins/phoenix/phoenix_printing.ml)
- [plugins/print/print_main.ml](plugins/print/print_main.ml)

</details>



This document covers BAP's disassembly and control flow graph (CFG) construction subsystem, which transforms raw machine code into structured instruction sequences and builds control flow graphs. This system converts binary data into analyzable program representations by disassembling instructions, resolving control flow transfers, and reconstructing program structure.

For information about the higher-level program representations that result from this process, see [BAP IR and Semantic Lifting](#5.2). For details about the underlying memory management, see [Memory Management](#4.3).

## Overview

The disassembly and CFG construction system consists of several interconnected components that work together to transform binary code into structured program representations:

```mermaid
graph TB
    subgraph "Input Layer"
        MEM["Memory Region<br/>(bap_memory.ml)"]
        BACKENDS["Disassembler Backends<br/>(LLVM, IDA, etc.)"]
    end
    
    subgraph "Core Disassembly"
        BASIC["Basic Disassembler<br/>(bap_disasm_basic.ml)"]
        INSN["Instruction Representation<br/>(bap_disasm_insn.ml)"]
        DRIVER["Disassembly Driver<br/>(bap_disasm_driver.ml)"]
    end
    
    subgraph "Control Flow Analysis"
        BRANCHER["Branch Analyzer<br/>(bap_disasm_brancher.ml)"]
        REC["Recursive Disassembler<br/>(bap_disasm_rec.ml)"]
        BLOCK["Basic Block Builder<br/>(bap_disasm_block.ml)"]
    end
    
    subgraph "Structure Reconstruction"
        RECONSTRUCTOR["CFG Reconstructor<br/>(bap_disasm_reconstructor.ml)"]
        SYMTAB["Symbol Table Builder<br/>(bap_disasm_symtab.ml)"]
        CFG["Control Flow Graph<br/>(Cfg.t)"]
    end
    
    MEM --> BASIC
    BACKENDS --> BASIC
    BASIC --> INSN
    BASIC --> DRIVER
    DRIVER --> BRANCHER
    BRANCHER --> REC
    INSN --> BLOCK
    REC --> BLOCK
    BLOCK --> RECONSTRUCTOR
    BLOCK --> SYMTAB
    RECONSTRUCTOR --> CFG
    SYMTAB --> CFG
    
    style MEM fill:#e1f5fe
    style BASIC fill:#f3e5f5
    style REC fill:#e8f5e8
    style CFG fill:#fff3e0
```

**Sources**: [lib/bap_disasm/bap_disasm_rec.ml:1-141](), [lib/bap_disasm/bap_disasm_basic.ml:1-732](), [lib/bap_disasm/bap_disasm_symtab.ml:1-200]()

## Core Disassembly Components

### Basic Disassembler Interface

The `bap_disasm_basic` module provides the foundational disassembly interface that abstracts over different disassembler backends:

| Component | Type | Purpose |
|-----------|------|---------|
| `('a,'k) t` | Disassembler handle | Manages backend-specific disassemblers |
| `full_insn` | Instruction type | Complete instruction with assembly and metadata |
| `('a,'k,'s,'r) state` | Disassembly state | Tracks disassembly progress and context |

The interface supports multiple backends through a plugin system, allowing BAP to use LLVM, IDA Pro, or other disassemblers:

```mermaid
graph LR
    subgraph "Backend Registration"
        LLVM["LLVM Backend"]
        IDA["IDA Pro Backend"]
        CUSTOM["Custom Backend"]
    end
    
    subgraph "Common Interface"
        REGISTER["register()<br/>(basic.ml:590)"]
        LOOKUP["lookup()<br/>(basic.ml:609)"]
        CREATE["create()<br/>(basic.ml:620)"]
    end
    
    subgraph "Disassembly Operations"
        RUN["run()<br/>(basic.ml:663)"]
        STEP["step()<br/>(basic.ml:526)"]
        JUMP["jump()<br/>(basic.ml:561)"]
    end
    
    LLVM --> REGISTER
    IDA --> REGISTER
    CUSTOM --> REGISTER
    REGISTER --> LOOKUP
    LOOKUP --> CREATE
    CREATE --> RUN
    RUN --> STEP
    RUN --> JUMP
```

**Sources**: [lib/bap_disasm/bap_disasm_basic.ml:590-647](), [lib/bap_disasm/bap_disasm_basic.ml:663-671]()

### Instruction Representation

The `bap_disasm_insn` module defines the instruction representation used throughout the disassembly process:

- **Semantic Properties**: Instructions carry semantic flags like `jump`, `conditional`, `call`, `return`
- **Operand Information**: Registers, immediates, and floating-point values
- **Assembly Text**: Human-readable assembly representation
- **BIL Integration**: Connection to BAP's intermediate language

**Sources**: [lib/bap_disasm/bap_disasm_insn.ml:1-441]()

## Recursive Disassembly Engine

### Disassembly Driver

The recursive disassembly process is orchestrated by the `bap_disasm_rec` module, which implements a sophisticated recursive descent disassembler:

```mermaid
graph TB
    subgraph "Entry Points"
        SCAN["scan()<br/>(rec.ml:126)"]
        RUN["run()<br/>(rec.ml:130)"]
    end
    
    subgraph "Core Algorithm"
        DRIVER["Driver.explore<br/>(rec.ml:77)"]
        GLOBAL_CFG["global_cfg()<br/>(rec.ml:77)"]
        BLOCK_BUILDER["block()<br/>(rec.ml:80)"]
    end
    
    subgraph "Graph Construction"
        NODE_INSERT["node()<br/>(rec.ml:89)"]
        EDGE_INSERT["edge()<br/>(rec.ml:91)"]
        CFG_RESULT["Cfg.t"]
    end
    
    SCAN --> DRIVER
    RUN --> DRIVER
    DRIVER --> GLOBAL_CFG
    GLOBAL_CFG --> BLOCK_BUILDER
    BLOCK_BUILDER --> NODE_INSERT
    BLOCK_BUILDER --> EDGE_INSERT
    NODE_INSERT --> CFG_RESULT
    EDGE_INSERT --> CFG_RESULT
```

The recursive disassembler works by:

1. **Starting from entry points**: Uses rooter to identify function entry points
2. **Following control flow**: Traces execution paths through instructions
3. **Building basic blocks**: Groups instructions into basic blocks
4. **Constructing edges**: Determines control flow relationships

**Sources**: [lib/bap_disasm/bap_disasm_rec.ml:126-137](), [lib/bap_disasm/bap_disasm_rec.ml:77-99]()

### Branch Analysis

The `bap_disasm_brancher` module handles control flow analysis and destination resolution:

| Function | Purpose |
|----------|---------|
| `dests_of_bil` | Extracts destinations from BIL statements |
| `resolve_jumps` | Resolves jump targets using relocation information |
| `fixup` | Applies relocations to branch targets |

```mermaid
graph LR
    subgraph "Branch Analysis Pipeline"
        BIL["BIL Instructions"]
        EXTRACT["dests_of_bil()<br/>(brancher.ml:142)"]
        RESOLVE["resolve_jumps()<br/>(brancher.ml:94)"]
        FIXUP["fixup()<br/>(brancher.ml:87)"]
    end
    
    subgraph "Destination Types"
        DIRECT["Direct Jumps<br/>(Some addr, `Jump)"]
        INDIRECT["Indirect Jumps<br/>(None, `Jump)"]
        FALL["Fall-through<br/>(Some addr, `Fall)"]
        COND["Conditional<br/>(addr, `Cond)"]
    end
    
    BIL --> EXTRACT
    EXTRACT --> RESOLVE
    RESOLVE --> FIXUP
    FIXUP --> DIRECT
    FIXUP --> INDIRECT
    FIXUP --> FALL
    FIXUP --> COND
```

**Sources**: [lib/bap_disasm/bap_disasm_brancher.ml:87-158](), [lib/bap_disasm/bap_disasm_brancher.ml:142-158]()

## CFG Construction and Reconstruction

### Basic Block Formation

Basic blocks are constructed by grouping instructions that execute sequentially without internal control flow transfers:

```mermaid
graph TB
    subgraph "Block Construction"
        INSNS["Instruction Sequence"]
        VALIDATE["Validate Sequence"]
        TERMINATOR["Identify Terminator"]
        BLOCK["Block.create()"]
    end
    
    subgraph "Block Properties"
        ADDR["Block Address"]
        MEM["Memory Region"]
        TERM["Terminator Instruction"]
        EDGES["Outgoing Edges"]
    end
    
    INSNS --> VALIDATE
    VALIDATE --> TERMINATOR
    TERMINATOR --> BLOCK
    BLOCK --> ADDR
    BLOCK --> MEM
    BLOCK --> TERM
    BLOCK --> EDGES
```

**Sources**: [lib/bap_disasm/bap_disasm_rec.ml:80-88]()

### CFG Reconstruction

The `bap_disasm_reconstructor` module rebuilds control flow graphs from basic blocks, handling function boundary detection and call graph construction:

| Algorithm | Purpose |
|-----------|---------|
| `is_start` | Determines if a block is a function entry point |
| `sub` | Extracts a single function's CFG |
| `reconstruct` | Builds complete symbol table from CFG |

```mermaid
graph TB
    subgraph "Reconstruction Process"
        COLLECT["collect()<br/>(reconstructor.ml:81)"]
        ENTRIES["entries_of_block()<br/>(reconstructor.ml:52)"]
        SUB["sub()<br/>(reconstructor.ml:96)"]
        RECONSTRUCT["reconstruct()<br/>(reconstructor.ml:114)"]
    end
    
    subgraph "Function Detection"
        IS_START["is_start()<br/>(reconstructor.ml:45)"]
        IS_CALL["is_call()<br/>(reconstructor.ml:50)"]
        UNRESOLVED["is_unresolved()<br/>(reconstructor.ml:69)"]
    end
    
    subgraph "Output"
        SYMTAB["Symbol Table"]
        CFGS["Function CFGs"]
        CALLS["Call Graph"]
    end
    
    COLLECT --> ENTRIES
    ENTRIES --> IS_START
    ENTRIES --> IS_CALL
    IS_START --> SUB
    SUB --> RECONSTRUCT
    RECONSTRUCT --> IS_UNRESOLVED
    RECONSTRUCT --> SYMTAB
    RECONSTRUCT --> CFGS
    RECONSTRUCT --> CALLS
```

**Sources**: [lib/bap_disasm/bap_disasm_reconstructor.ml:45-144](), [lib/bap_disasm/bap_disasm_reconstructor.ml:114-144]()

### Symbol Table Construction

The `bap_disasm_symtab` module builds symbol tables that map addresses to function names and CFGs:

```mermaid
graph LR
    subgraph "Symbol Table Components"
        ADDRS["addrs: fn Addr.Map.t"]
        NAMES["names: fn String.Map.t"]
        MEMORY["memory: fn Memmap.t"]
        CALLS["call tables"]
    end
    
    subgraph "Operations"
        ADD["add_symbol()"]
        FIND_NAME["find_by_name()"]
        FIND_ADDR["find_by_start()"]
        OWNERS["owners()"]
    end
    
    subgraph "Function Representation"
        FN_TYPE["fn = string * block * cfg"]
        NAME["Function Name"]
        ENTRY["Entry Block"]
        CFG_LOCAL["Local CFG"]
    end
    
    ADDRS --> FIND_ADDR
    NAMES --> FIND_NAME
    MEMORY --> OWNERS
    ADD --> ADDRS
    ADD --> NAMES
    ADD --> MEMORY
    
    FN_TYPE --> NAME
    FN_TYPE --> ENTRY
    FN_TYPE --> CFG_LOCAL
```

**Sources**: [lib/bap_disasm/bap_disasm_symtab.ml:25-26](), [lib/bap_disasm/bap_disasm_symtab.ml:88-95](), [lib/bap_disasm/bap_disasm_symtab.ml:97-108]()

## Memory Management Integration

The disassembly system integrates closely with BAP's memory management to handle binary data efficiently:

| Component | Purpose |
|-----------|---------|
| `Memory.t` | Represents memory regions with endianness |
| `view` | Creates sub-regions for instruction decoding |
| `contains` | Checks address membership |
| `get` | Reads data at specific addresses |

**Sources**: [lib/bap_image/bap_memory.ml:16-24](), [lib/bap_image/bap_memory.ml:216-235]()

## Knowledge Base Integration

The disassembly system integrates with BAP's Knowledge Base to provide incremental and cached disassembly:

```mermaid
graph TB
    subgraph "KB Integration"
        LABEL["Theory.Label.t"]
        PROGRAM["Theory.Program.t"]
        SEMANTICS["Theory.Semantics.t"]
    end
    
    subgraph "Slots and Properties"
        MEM_SLOT["Memory.slot"]
        INSN_SLOT["Insn.slot"]
        PROPS_SLOT["Props.slot"]
    end
    
    subgraph "Disassembly Process"
        COLLECT["KB.collect"]
        PROVIDE["KB.provide"]
        PROMISE["KB.promise"]
    end
    
    LABEL --> COLLECT
    PROGRAM --> COLLECT
    COLLECT --> MEM_SLOT
    COLLECT --> INSN_SLOT
    MEM_SLOT --> PROVIDE
    INSN_SLOT --> PROVIDE
    PROVIDE --> PROPS_SLOT
    PROVIDE --> SEMANTICS
    PROMISE --> SEMANTICS
```

**Sources**: [lib/bap_disasm/bap_disasm_rec.ml:108-124](), [lib/bap_disasm/bap_disasm_insn.ml:74-79]()

## Configuration and Extensibility

The disassembly system supports various configuration options and extensibility mechanisms:

- **Backend Selection**: Choose between LLVM, IDA Pro, or custom backends
- **Brancher Plugins**: Custom branch analysis algorithms
- **Rooter Plugins**: Custom entry point detection
- **Reconstructor Plugins**: Custom CFG reconstruction strategies

**Sources**: [lib/bap_disasm/bap_disasm_basic.ml:590-647](), [lib/bap_disasm/bap_disasm_brancher.ml:169-213]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_disasm/bap_disasm_basic.ml](lib/bap_disasm/bap_disasm_basic.ml)
- [lib/bap_disasm/bap_disasm_basic.mli](lib/bap_disasm/bap_disasm_basic.mli)
- [lib/bap_disasm/bap_disasm_insn.ml](lib/bap_disasm/bap_disasm_insn.ml)
- [lib/bap_disasm/bap_disasm_insn.mli](lib/bap_disasm/bap_disasm_insn.mli)
- [lib/bap_image/bap_memory.ml](lib/bap_image/bap_memory.ml)
- [lib/bap_image/bap_memory.mli](lib/bap_image/bap_memory.mli)
- [lib/bap_types/bap_arch.ml](lib/bap_types/bap_arch.ml)

</details>



This document covers BAP's memory management system, which provides efficient representation and manipulation of binary memory regions during analysis. The memory system handles address translation, endianness conversion, and provides both safe and fast access patterns for reading instruction data and binary content.

For information about image loading and parsing, see [Image Loading and Parsing](#4.1). For details about the disassembly process that consumes memory representations, see [Disassembly and CFG Construction](#4.2).

## Core Memory Representation

BAP's memory system is built around the `Bap_memory.t` type, which represents a contiguous region of memory backed by a bigstring with associated addressing information.

```mermaid
graph TB
    subgraph "Memory Region Structure"
        MEM["Memory Region (t)"]
        ENDIAN["endian: endian"]
        DATA["data: bigstring"]
        ADDR["addr: addr"]
        OFF["off: int"]
        SIZE["size: int"]
    end
    
    subgraph "Access Interfaces"
        GETTER["getter record"]
        SAFE["safe: pos_ref -> word or_error"]
        FAST["fast: pos_ref -> word"]
    end
    
    subgraph "Word Size Support"
        R8["8-bit access"]
        R16["16-bit access"]
        R32["32-bit access"]
        R64["64-bit access"]
        R128["128-bit access"]
        R256["256-bit access"]
    end
    
    MEM --> ENDIAN
    MEM --> DATA
    MEM --> ADDR
    MEM --> OFF
    MEM --> SIZE
    
    MEM --> GETTER
    GETTER --> SAFE
    GETTER --> FAST
    
    GETTER --> R8
    GETTER --> R16
    GETTER --> R32
    GETTER --> R64
    GETTER --> R128
    GETTER --> R256
    
    style MEM fill:#e1f5fe
    style GETTER fill:#f3e5f5
```

**Memory Region Structure**

The core memory type encapsulates five essential fields that define a memory region:

| Field | Type | Purpose |
|-------|------|---------|
| `endian` | `endian` | Byte order for multi-byte reads |
| `data` | `bigstring` | Raw binary data storage |
| `addr` | `addr` | Virtual address of the first byte |
| `off` | `int` | Offset into the bigstring |
| `size` | `int` | Size of the memory region |

Sources: [lib/bap_image/bap_memory.ml:18-24]()

## Memory Creation and Management

BAP provides several mechanisms for creating and managing memory regions, each suited to different use cases in binary analysis.

```mermaid
flowchart LR
    subgraph "Creation Methods"
        FILE["of_file(endian, addr, path)"]
        CREATE["create(?pos, ?len, endian, addr, data)"]
        REBASE["rebase(mem, new_addr)"]
    end
    
    subgraph "Validation"
        BOUNDS["Bounds Checking"]
        SIZE_VAL["Size Validation"]
        POS_VAL["Position Validation"]
    end
    
    subgraph "Memory Operations"
        VIEW["view(?word_size, ?from, ?words)"]
        RANGE["range(mem, addr1, addr2)"]
        MERGE["merge(mem1, mem2)"]
        COPY["copy (alias for view)"]
    end
    
    FILE --> BOUNDS
    CREATE --> BOUNDS
    BOUNDS --> SIZE_VAL
    BOUNDS --> POS_VAL
    
    SIZE_VAL --> VIEW
    POS_VAL --> VIEW
    VIEW --> RANGE
    VIEW --> MERGE
    VIEW --> COPY
    
    REBASE --> VIEW
    
    style CREATE fill:#e1f5fe
    style VIEW fill:#f3e5f5
```

**Memory Creation Functions**

- `create` - Creates memory from a bigstring with validation
- `of_file` - Loads memory directly from a file path
- `rebase` - Changes the virtual address mapping without copying data

**Memory View Operations**

The view system allows creating sub-regions of existing memory without data copying:

- `view` - Creates a sub-region with optional bounds
- `view_exn` - Exception-throwing version for performance-critical code
- `range` - Creates a view between two specific addresses
- `merge` - Combines adjacent or overlapping memory regions

Sources: [lib/bap_image/bap_memory.ml:148-160](), [lib/bap_image/bap_memory.ml:216-235](), [lib/bap_image/bap_memory.ml:246-259]()

## Memory Access Patterns

BAP's memory access system provides both safe error-handling and fast direct access patterns, optimized for different use cases in binary analysis.

```mermaid
graph TB
    subgraph "Access Pattern Selection"
        USAGE["Access Pattern"]
        SAFE_PATH["Safe Access Pattern"]
        FAST_PATH["Fast Access Pattern"]
    end
    
    subgraph "Safe Access (Error Handling)"
        SAFE_GET["safe ~pos_ref -> word or_error"]
        BOUNDS_CHECK["Address Bounds Checking"]
        SEGFAULT_CHECK["Segmentation Fault Detection"]
        ERROR_RETURN["Or_error.t Result"]
    end
    
    subgraph "Fast Access (Performance)"
        FAST_GET["fast ~pos_ref -> word"]
        DIRECT_READ["Direct Bigstring Access"]
        NO_BOUNDS["No Bounds Checking"]
        WORD_RETURN["Direct word Result"]
    end
    
    subgraph "Endianness Handling"
        BIG_ENDIAN["BigEndian Readers"]
        LITTLE_ENDIAN["LittleEndian Readers"]
        WORD_CONCAT["Multi-word Concatenation"]
    end
    
    USAGE --> SAFE_PATH
    USAGE --> FAST_PATH
    
    SAFE_PATH --> SAFE_GET
    SAFE_GET --> BOUNDS_CHECK
    BOUNDS_CHECK --> SEGFAULT_CHECK
    SEGFAULT_CHECK --> ERROR_RETURN
    
    FAST_PATH --> FAST_GET
    FAST_GET --> DIRECT_READ
    DIRECT_READ --> NO_BOUNDS
    NO_BOUNDS --> WORD_RETURN
    
    SAFE_GET --> BIG_ENDIAN
    SAFE_GET --> LITTLE_ENDIAN
    FAST_GET --> BIG_ENDIAN
    FAST_GET --> LITTLE_ENDIAN
    
    BIG_ENDIAN --> WORD_CONCAT
    LITTLE_ENDIAN --> WORD_CONCAT
    
    style SAFE_PATH fill:#e1f5fe
    style FAST_PATH fill:#f3e5f5
```

**Safe Access Pattern**

The safe access pattern provides comprehensive error checking and is used when reliability is prioritized over performance:

- Address bounds validation against memory region limits
- Segmentation fault detection for invalid memory access
- Automatic address increment with overflow checking
- Returns `Or_error.t` for explicit error handling

**Fast Access Pattern**

The fast access pattern bypasses safety checks for performance-critical code paths:

- Direct bigstring access without bounds checking
- Automatic position reference updates
- Used in tight loops during disassembly and analysis
- Assumes caller has pre-validated access patterns

Sources: [lib/bap_image/bap_memory.ml:67-90](), [lib/bap_image/bap_memory.ml:191-197]()

## Word Size and Endianness Support

BAP's memory system handles multiple word sizes and endianness configurations to support diverse target architectures.

| Word Size | Safe Reader | Fast Reader | Endianness Support |
|-----------|-------------|-------------|-------------------|
| `s8`/`r8` | `int8`/`uint8` | Direct byte access | N/A |
| `s16`/`r16` | `int16`/`uint16` | `unsafe_get_int16_be/le` | Big/Little |
| `r32` | `int32` | `unsafe_get_int32_t_be/le` | Big/Little |
| `r64` | `int64` | `unsafe_get_int64_t_be/le` | Big/Little |
| `r128` | `int128` | Dual int64 concatenation | Big/Little |
| `r256` | `int256` | Quad int64 concatenation | Big/Little |

**Endianness Handling Strategy**

The `getter` function [lib/bap_image/bap_memory.ml:67-140]() creates specialized readers based on the memory region's endianness:

- **BigEndian**: Uses `unsafe_get_*_be` functions with standard concatenation order
- **LittleEndian**: Uses `unsafe_get_*_le` functions with reversed concatenation for multi-word types

Sources: [lib/bap_image/bap_memory.ml:99-139](), [lib/bap_image/bap_memory.mli:41-52]()

## Memory Integration with Disassembly

BAP's memory system is tightly integrated with the disassembly pipeline, providing the foundation for instruction decoding and analysis.

```mermaid
graph TB
    subgraph "Disassembly State Management"
        DIS_STATE["state record"]
        CURRENT["current: step"]
        MEMORY_REF["mem: Bap_memory.t"]
        OFFSET["off: int"]
        PREDS["preds: preds"]
    end
    
    subgraph "Memory-Instruction Mapping"
        INSN_MEM["insn_mem(state, ~insn)"]
        MEM_VIEW["Mem.view_exn"]
        FROM_ADDR["from: addr calculation"]
        WORDS_SIZE["words: instruction size"]
    end
    
    subgraph "Memory Setup for Backends"
        SET_MEMORY["set_memory(dis, step)"]
        BUFFER_CONV["Mem.to_buffer"]
        ADDR_CONV["Addr.to_int64"]
        BACKEND_CALL["C.set_memory"]
    end
    
    DIS_STATE --> CURRENT
    CURRENT --> MEMORY_REF
    CURRENT --> OFFSET
    CURRENT --> PREDS
    
    MEMORY_REF --> INSN_MEM
    INSN_MEM --> MEM_VIEW
    MEM_VIEW --> FROM_ADDR
    MEM_VIEW --> WORDS_SIZE
    
    MEMORY_REF --> SET_MEMORY
    SET_MEMORY --> BUFFER_CONV
    SET_MEMORY --> ADDR_CONV
    BUFFER_CONV --> BACKEND_CALL
    ADDR_CONV --> BACKEND_CALL
    
    style DIS_STATE fill:#e1f5fe
    style INSN_MEM fill:#f3e5f5
```

**Memory-Disassembly Integration Points**

1. **State Management**: Each disassembly state maintains a current memory region and offset position
2. **Instruction Mapping**: The `insn_mem` function creates memory views for individual decoded instructions
3. **Backend Communication**: Memory regions are converted to backend-compatible formats for external disassemblers

**Key Integration Functions**

- `insn_mem` - Maps instruction indices to their corresponding memory regions
- `set_memory` - Configures backend disassemblers with memory content
- `memory` - Retrieves current memory region from disassembly state

Sources: [lib/bap_disasm/bap_disasm_basic.ml:475-486](), [lib/bap_disasm/bap_disasm_basic.ml:8-9]()

## Memory Iterators and Processing

BAP provides a comprehensive iterator system for processing memory content with different access patterns and computational models.

```mermaid
graph TB
    subgraph "Iterator Types"
        FOLD["fold(?word_size, ~init, ~f)"]
        FOLDI["foldi(?word_size, ~init, ~f)"]
        ITER["iter(?word_size, ~f)"]
        ITERI["iteri(?word_size, ~f)"]
    end
    
    subgraph "Search Operations"
        EXISTS["exists(?word_size, ~f)"]
        FOR_ALL["for_all(?word_size, ~f)"]
        COUNT["count(?word_size, ~f)"]
        FIND_MAP["find_map(?word_size, ~f)"]
    end
    
    subgraph "Monadic Iterators"
        WITH_ERROR["With_error module"]
        MAKE_ITER["Make_iterators(M: Monad.S)"]
        CUSTOM_M["Custom Monad Support"]
    end
    
    subgraph "Core Iterator Engine"
        FOLDER["folder(step, ?word_size, ~init, ~f)"]
        WITH_ADDR["with_address step"]
        WITHOUT_ADDR["without_address step"]
        FAST_READ["(getter mem word_size).fast"]
    end
    
    FOLD --> FOLDER
    FOLDI --> FOLDER
    ITER --> FOLDER
    ITERI --> FOLDER
    
    EXISTS --> ITERI
    FOR_ALL --> ITERI
    COUNT --> FOLDI
    FIND_MAP --> ITERI
    
    WITH_ERROR --> MAKE_ITER
    CUSTOM_M --> MAKE_ITER
    
    FOLDER --> WITH_ADDR
    FOLDER --> WITHOUT_ADDR
    FOLDER --> FAST_READ
    
    style FOLDER fill:#e1f5fe
    style MAKE_ITER fill:#f3e5f5
```

**Iterator Performance Optimization**

The iterator system uses a high-performance core engine that:

- Leverages fast memory accessors for tight loops
- Maintains position references for efficient sequential access
- Supports both address-aware and address-agnostic processing
- Provides early exit mechanisms for search operations

**Monadic Iterator Support**

BAP's iterator system supports custom monads through the `Make_iterators` functor, enabling:

- Error propagation with `Or_error` monads
- State threading with custom state monads  
- Asynchronous processing with async monads
- Custom computational contexts

Sources: [lib/bap_image/bap_memory.ml:261-284](), [lib/bap_image/bap_memory.ml:319-365]()

## Trie-Based Memory Indexing

BAP includes a specialized trie system for efficient pattern matching and search within memory regions.

```mermaid
graph TB
    subgraph "Trie Module Structure"
        TRIE_MOD["Memory.Trie"]
        TOKEN_DEF["Token: word"]
        KEY_DEF["Key: memory region"]
    end
    
    subgraph "Word Size Specializations"
        R8_TRIE["R8: 8-bit word trie"]
        R16_TRIE["R16: 16-bit word trie"]
        R32_TRIE["R32: 32-bit word trie"]
        R64_TRIE["R64: 64-bit word trie"]
    end
    
    subgraph "Key Implementation"
        KEY_FUNCS["Key Functions"]
        LENGTH_CALC["length: mem size / word size"]
        TOKEN_EXTRACT["nth_token: get word at index"]
        TOKEN_HASH["token_hash: Word.hash"]
    end
    
    subgraph "Stable Versions"
        STABLE_V1["Stable.V1 modules"]
        STABLE_V2["Stable.V2 modules"]
        WORD_COMPAT["Word compatibility"]
    end
    
    TRIE_MOD --> TOKEN_DEF
    TRIE_MOD --> KEY_DEF
    
    TRIE_MOD --> R8_TRIE
    TRIE_MOD --> R16_TRIE
    TRIE_MOD --> R32_TRIE
    TRIE_MOD --> R64_TRIE
    
    KEY_DEF --> KEY_FUNCS
    KEY_FUNCS --> LENGTH_CALC
    KEY_FUNCS --> TOKEN_EXTRACT
    KEY_FUNCS --> TOKEN_HASH
    
    TRIE_MOD --> STABLE_V1
    TRIE_MOD --> STABLE_V2
    STABLE_V1 --> WORD_COMPAT
    STABLE_V2 --> WORD_COMPAT
    
    style TRIE_MOD fill:#e1f5fe
    style KEY_FUNCS fill:#f3e5f5
```

**Trie Key Implementation**

The trie system treats memory regions as sequences of words, with key operations:

- `length` - Calculates sequence length based on word size
- `nth_token` - Extracts individual words using safe memory access
- `token_hash` - Provides efficient hashing for trie operations

**Memory Pattern Matching**

Trie-based indexing enables:

- Efficient pattern search within binary data
- Signature-based malware detection
- Instruction sequence recognition
- Binary differencing and comparison

Sources: [lib/bap_image/bap_memory.ml:397-422](), [lib/bap_image/bap_memory.mli:70-90]()

## Knowledge Base Integration

BAP's memory system integrates with the Knowledge Base to provide persistent and queryable memory information.

**Memory Slot Definition**

The memory system defines a Knowledge Base slot for program memory regions:

- **Domain**: Optional memory regions with address and size equality
- **Slot**: `Theory.Program.cls` property named "mem"
- **Purpose**: Associates memory regions with program entities
- **Visibility**: Public slot accessible to analysis plugins

**Memory Domain Properties**

The KB domain for memory provides:

- **Equality**: Based on address and size comparison
- **Inspection**: String representation for debugging
- **Persistence**: Serializable memory region storage

Sources: [lib/bap_image/bap_memory.ml:449-458]()

---

# Page: Intermediate Representations

# Intermediate Representations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [lib/bap_core_theory/bap_core_theory_pass.ml](lib/bap_core_theory/bap_core_theory_pass.ml)
- [lib/bap_sema/bap_sema.ml](lib/bap_sema/bap_sema.ml)
- [lib/bap_sema/bap_sema_flatten.ml](lib/bap_sema/bap_sema_flatten.ml)
- [lib/bap_sema/bap_sema_flatten.mli](lib/bap_sema/bap_sema_flatten.mli)
- [lib/bap_sema/bap_sema_lift.ml](lib/bap_sema/bap_sema_lift.ml)
- [lib/bap_sema/bap_sema_lift.mli](lib/bap_sema/bap_sema_lift.mli)
- [lib/bap_sema/bap_sema_ssa.ml](lib/bap_sema/bap_sema_ssa.ml)
- [lib/bap_sema/bap_sema_ssa.mli](lib/bap_sema/bap_sema_ssa.mli)
- [lib/bap_types/bap_bil.ml](lib/bap_types/bap_bil.ml)
- [lib/bap_types/bap_exp.ml](lib/bap_types/bap_exp.ml)
- [lib/bap_types/bap_exp.mli](lib/bap_types/bap_exp.mli)
- [lib/bap_types/bap_helpers.ml](lib/bap_types/bap_helpers.ml)
- [lib/bap_types/bap_helpers.mli](lib/bap_types/bap_helpers.mli)
- [lib/bap_types/bap_ir.ml](lib/bap_types/bap_ir.ml)
- [lib/bap_types/bap_ir.mli](lib/bap_types/bap_ir.mli)
- [lib/bap_types/bap_size.ml](lib/bap_types/bap_size.ml)
- [lib/bap_types/bap_var.mli](lib/bap_types/bap_var.mli)
- [plugins/bil/bil_semantics.ml](plugins/bil/bil_semantics.ml)

</details>



This document covers BAP's intermediate representations (IRs), which provide architecture-independent program representations for analysis. BAP uses a multi-layered IR system consisting of BIL (Binary Intermediate Language) for low-level semantics and BAP IR for higher-level structured representations.

For information about the binary processing pipeline that feeds into these IRs, see [Binary Processing Pipeline](#4). For details about analysis frameworks that operate on these IRs, see [Analysis Frameworks](#6).

## IR Architecture Overview

BAP employs a hierarchical system of intermediate representations, each serving different analysis needs and abstraction levels.

```mermaid
graph TB
    subgraph "Machine Level"
        ASM["Assembly Instructions"]
        MC["Machine Code"]
    end
    
    subgraph "Low-Level IR"
        BIL["BIL (Binary Intermediate Language)"]
        STMT["BIL Statements"]
        EXP["BIL Expressions"]
    end
    
    subgraph "High-Level IR"
        PROGRAM["program term"]
        SUB["sub term"]
        BLK["blk term"]
        DEF["def term"]
        JMP["jmp term"]
        PHI["phi term"]
    end
    
    subgraph "Theory Layer"
        CT["Core Theory"]
        SEMANTICS["Theory.Semantics"]
        VALUES["Theory.Value"]
    end
    
    ASM --> BIL
    MC --> BIL
    BIL --> STMT
    BIL --> EXP
    
    BIL --> PROGRAM
    PROGRAM --> SUB
    SUB --> BLK
    BLK --> DEF
    BLK --> JMP
    BLK --> PHI
    
    BIL --> CT
    PROGRAM --> SEMANTICS
    SEMANTICS --> VALUES
    
    style BIL fill:#e1f5fe
    style PROGRAM fill:#f3e5f5
    style CT fill:#e8f5e8
```

**Sources**: [lib/bap_types/bap_bil.ml:1-101](), [lib/bap_types/bap_ir.ml:1-50](), [lib/bap_sema/bap_sema_lift.ml:1-50]()

## BIL (Binary Intermediate Language)

BIL serves as BAP's low-level intermediate language, providing a direct representation of instruction semantics that is architecture-independent but maintains the imperative nature of machine code.

### BIL Expression Types

BIL expressions represent values and computations within the language:

```mermaid
graph TD
    EXP["exp"]
    
    EXP --> LOAD["Load(mem, idx, endian, size)"]
    EXP --> STORE["Store(mem, idx, val, endian, size)"]
    EXP --> BINOP["BinOp(op, exp1, exp2)"]
    EXP --> UNOP["UnOp(op, exp)"]
    EXP --> VAR["Var(var)"]
    EXP --> INT["Int(word)"]
    EXP --> CAST["Cast(cast, size, exp)"]
    EXP --> LET["Let(var, exp, body)"]
    EXP --> UNKNOWN["Unknown(string, typ)"]
    EXP --> ITE["Ite(cond, then, else)"]
    EXP --> EXTRACT["Extract(hi, lo, exp)"]
    EXP --> CONCAT["Concat(exp1, exp2)"]
    
    BINOP --> BINOPS["PLUS, MINUS, TIMES, DIVIDE<br/>LSHIFT, RSHIFT, ARSHIFT<br/>AND, OR, XOR<br/>EQ, NEQ, LT, LE, SLT, SLE"]
    UNOP --> UNOPS["NEG, NOT"]
    CAST --> CASTS["UNSIGNED, SIGNED, HIGH, LOW"]
```

**Sources**: [lib/bap_types/bap_bil.ml:61-83](), [lib/bap_types/bap_bil.ml:22-58]()

### BIL Statement Types

BIL statements represent imperative actions and control flow:

| Statement | Purpose | Example |
|-----------|---------|---------|
| `Move(var, exp)` | Variable assignment | `x := y + 1` |
| `Jmp(exp)` | Unconditional jump | `jmp 0x401000` |
| `Special(string)` | Implementation-specific | `special "syscall"` |
| `While(exp, stmts)` | Loop construct | `while (x > 0) [...]` |
| `If(exp, then_stmts, else_stmts)` | Conditional | `if (x = 0) [...] [...]` |
| `CpuExn(int)` | CPU exception | `cpuexn 3` |

**Sources**: [lib/bap_types/bap_bil.ml:85-99]()

## BAP IR (Structured Intermediate Representation)

BAP IR provides a higher-level, structured representation built on top of BIL, organizing code into hierarchical terms with unique identifiers.

### IR Term Hierarchy

```mermaid
graph TD
    PROGRAM["program term"]
    SUB["sub term"]
    BLK["blk term"]
    DEF["def term"]
    JMP["jmp term"]
    PHI["phi term"]
    ARG["arg term"]
    
    PROGRAM --> SUB
    SUB --> ARG
    SUB --> BLK
    BLK --> PHI
    BLK --> DEF
    BLK --> JMP
    
    subgraph "Term Structure"
        TERM["'a term = {<br/>  tid: tid<br/>  self: 'a<br/>  dict: dict<br/>}"]
    end
    
    subgraph "Term Classes"
        CLS["('a,'b) cls = {<br/>  par: 'a typ<br/>  typ: 'b typ<br/>  nil: 'b term<br/>  set: 'a -> 'b term array -> 'a<br/>  get: 'a -> 'b term array<br/>}"]
    end
```

**Sources**: [lib/bap_types/bap_ir.ml:148-153](), [lib/bap_types/bap_ir.ml:383-389](), [lib/bap_types/bap_ir.ml:470-485]()

### Core IR Components

#### Definition (`def term`)
Represents variable assignments with semantic information:

```mermaid
graph LR
    DEF["def term"]
    DEF --> VAR["var: unit Theory.var"]
    DEF --> RHS["rhs: Rhs.t"]
    DEF --> TID["tid: Theory.Label.t"]
    
    RHS --> EXP["exp: BIL expression"]
    RHS --> VALUE["value: Theory.Value"]
```

#### Jump (`jmp term`) 
Represents control flow transfers:

```mermaid
graph LR
    JMP["jmp term"]
    JMP --> CND["cnd: Cnd.t option"]
    JMP --> DST["dst: dst option"]
    JMP --> ALT["alt: dst option"]
    
    DST --> RESOLVED["Resolved(tid)"]
    DST --> INDIRECT["Indirect{vec, len}"]
```

#### Block (`blk term`)
Contains arrays of phi functions, definitions, and jumps:

```mermaid
graph TD
    BLK["blk term"]
    BLK --> PHIS["phis: phi term array"]
    BLK --> DEFS["defs: def term array"]
    BLK --> JMPS["jmps: jmp term array"]
    
    PHIS --> PHI["phi term:<br/>var + tid->exp map"]
    DEFS --> DEF["def term:<br/>var := exp"]
    JMPS --> JMP["jmp term:<br/>conditional jumps"]
```

**Sources**: [lib/bap_types/bap_ir.ml:275-289](), [lib/bap_types/bap_ir.ml:257-269](), [lib/bap_types/bap_ir.ml:233-238]()

## Lifting Process

The lifting process converts machine instructions into BAP's IR representations through a series of transformations.

### Lifting Pipeline

```mermaid
graph TD
    subgraph "Input"
        INSN["insn (Instruction)"]
        BLOCK["block (Basic Block)"]
        CFG["cfg (Control Flow Graph)"]
    end
    
    subgraph "Lifting Functions"
        LIFT_INSN["lift_insn"]
        LIFT_BLK["blk"]
        LIFT_SUB["lift_sub"]
        LIFT_PROG["program"]
    end
    
    subgraph "IR Builder"
        BUILDER["IrBuilder.insns"]
        PACK["IrBuilder.pack"]
        CONCAT["IrBuilder.append"]
    end
    
    subgraph "Output"
        BLK_TERMS["blk term list"]
        SUB_TERM["sub term"]
        PROG_TERM["program term"]
    end
    
    INSN --> LIFT_INSN
    BLOCK --> LIFT_BLK
    CFG --> LIFT_SUB
    
    LIFT_INSN --> BUILDER
    BUILDER --> PACK
    PACK --> CONCAT
    
    CONCAT --> BLK_TERMS
    LIFT_BLK --> BLK_TERMS
    LIFT_SUB --> SUB_TERM
    LIFT_PROG --> PROG_TERM
    
    style BUILDER fill:#e1f5fe
    style PACK fill:#f3e5f5
```

**Sources**: [lib/bap_sema/bap_sema_lift.ml:74-282](), [lib/bap_sema/bap_sema_lift.ml:402-506]()

### Key Lifting Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `ir_of_insn` | Extract IR from instruction | [lib/bap_sema/bap_sema_lift.ml:100]() |
| `IrBuilder.pack` | Coalesce IR blocks | [lib/bap_sema/bap_sema_lift.ml:237-247]() |
| `lift_insn` | Convert single instruction | [lib/bap_sema/bap_sema_lift.ml:402-405]() |
| `program` | Build complete program | [lib/bap_sema/bap_sema_lift.ml:465-498]() |

## IR Transformations

BAP provides several transformation passes that operate on IR to optimize or restructure representations for analysis.

### SSA Transformation

The SSA (Static Single Assignment) transformation converts IR into a form where each variable is assigned exactly once:

```mermaid
graph LR
    subgraph "Original IR"
        ORIG["x := 1<br/>x := x + 2<br/>y := x"]
    end
    
    subgraph "SSA IR"
        SSA["x₁ := 1<br/>x₂ := x₁ + 2<br/>y₁ := x₂"]
    end
    
    subgraph "With Phi Functions"
        PHI["entry:<br/>  x₁ := 1<br/>loop:<br/>  x₂ := φ(x₁, x₃)<br/>  x₃ := x₂ + 1"]
    end
    
    ORIG --> SSA
    SSA --> PHI
```

**Sources**: [lib/bap_sema/bap_sema_ssa.ml:1-50](), [lib/bap_sema/bap_sema_ssa.ml:108-162]()

### Flattening Transformation

Flattening converts complex nested expressions into sequences of simple assignments:

```mermaid
graph TD
    subgraph "Nested Expression"
        NESTED["x := (y + z) * (a - b)"]
    end
    
    subgraph "Flattened Form"
        FLAT["t₁ := y + z<br/>t₂ := a - b<br/>x := t₁ * t₂"]
    end
    
    NESTED --> FLAT
    
    subgraph "Implementation"
        FLATTEN["flatten_exp"]
        NEW_VAR["new_var"]
        NEW_DEF["new_def"]
    end
    
    FLATTEN --> NEW_VAR
    NEW_VAR --> NEW_DEF
```

**Sources**: [lib/bap_sema/bap_sema_flatten.ml:32-108](), [lib/bap_sema/bap_sema_flatten.ml:110-136]()

## Code Entity Mapping

### Core IR Classes and Constructors

| IR Entity | Constructor Module | Key Functions |
|-----------|-------------------|---------------|
| `program term` | `Ir_program` | `create`, `lookup`, `Builder.create` |
| `sub term` | `Ir_sub` | `create`, `name`, `Builder.create` |
| `blk term` | `Ir_blk` | `create`, `elts`, `Builder.create` |
| `def term` | `Ir_def` | `create`, `reify`, `lhs`, `rhs` |
| `jmp term` | `Ir_jmp` | `create`, `resolved`, `indirect` |
| `phi term` | `Ir_phi` | `create`, `reify`, `values` |

### Transformation Functions

| Transformation | Module | Entry Point |
|----------------|--------|-------------|
| Lifting | `Bap_sema_lift` | `program`, `sub`, `blk`, `insn` |
| SSA | `Bap_sema_ssa` | `sub`, `is_transformed` |
| Flattening | `Bap_sema_flatten` | `flatten_sub`, `flatten_blk` |
| Semantics | `Bil_semantics` | `Basic`, `Core` |

**Sources**: [lib/bap_types/bap_ir.mli:200-242](), [lib/bap_types/bap_ir.mli:245-302](), [lib/bap_sema/bap_sema_lift.mli:8-30](), [lib/bap_sema/bap_sema_ssa.mli:4-9]()

---

# Page: BIL (Binary Intermediate Language)

# BIL (Binary Intermediate Language)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [lib/bap_core_theory/bap_core_theory_pass.ml](lib/bap_core_theory/bap_core_theory_pass.ml)
- [lib/bap_types/bap_bil.ml](lib/bap_types/bap_bil.ml)
- [lib/bap_types/bap_core_theory_bil_parser.ml](lib/bap_types/bap_core_theory_bil_parser.ml)
- [lib/bap_types/bap_core_theory_bil_parser.mli](lib/bap_types/bap_core_theory_bil_parser.mli)
- [lib/bap_types/bap_exp.ml](lib/bap_types/bap_exp.ml)
- [lib/bap_types/bap_exp.mli](lib/bap_types/bap_exp.mli)
- [lib/bap_types/bap_helpers.ml](lib/bap_types/bap_helpers.ml)
- [lib/bap_types/bap_helpers.mli](lib/bap_types/bap_helpers.mli)
- [lib/bap_types/bap_size.ml](lib/bap_types/bap_size.ml)
- [lib/knowledge/bap_knowledge.ml](lib/knowledge/bap_knowledge.ml)
- [lib/knowledge/bap_knowledge.mli](lib/knowledge/bap_knowledge.mli)
- [oasis/bap-std](oasis/bap-std)
- [plugins/bil/bil_lifter.ml](plugins/bil/bil_lifter.ml)
- [plugins/bil/bil_semantics.ml](plugins/bil/bil_semantics.ml)
- [plugins/bil/bil_semantics.mli](plugins/bil/bil_semantics.mli)
- [plugins/relocatable/rel_symbolizer.ml](plugins/relocatable/rel_symbolizer.ml)

</details>



BIL (Binary Intermediate Language) is BAP's low-level intermediate language for representing instruction semantics at the assembly level. It provides a platform-independent representation that captures the essential computational effects of machine instructions while abstracting away architecture-specific details. BIL serves as the foundation for program analysis and transformation in BAP.

For higher-level intermediate representations and semantic lifting, see [BAP IR and Semantic Lifting](#5.2). For analysis frameworks that operate on BIL, see [Primus Microexecution Framework](#6.1).

## BIL Language Structure

BIL consists of two primary constructs: expressions (`exp`) and statements (`stmt`). Expressions represent values and computations, while statements represent effects and control flow.

### BIL Type Hierarchy

```mermaid
graph TD
    BIL["BIL Program"] --> STMT["stmt list"]
    STMT --> Move["Move(var, exp)"]
    STMT --> Jmp["Jmp(exp)"]
    STMT --> If["If(exp, stmt list, stmt list)"]
    STMT --> While["While(exp, stmt list)"]
    STMT --> Special["Special(string)"]
    STMT --> CpuExn["CpuExn(int)"]
    
    Move --> VAR["var"]
    Move --> EXP["exp"]
    Jmp --> EXP
    If --> EXP
    While --> EXP
    
    EXP --> Var["Var(var)"]
    EXP --> Int["Int(word)"]
    EXP --> BinOp["BinOp(binop, exp, exp)"]
    EXP --> UnOp["UnOp(unop, exp)"]
    EXP --> Load["Load(mem, addr, endian, size)"]
    EXP --> Store["Store(mem, addr, val, endian, size)"]
    EXP --> Cast["Cast(cast, nat1, exp)"]
    EXP --> Let["Let(var, exp, exp)"]
    EXP --> Ite["Ite(cond, then, else)"]
    EXP --> Extract["Extract(hi, lo, exp)"]
    EXP --> Concat["Concat(exp, exp)"]
    EXP --> Unknown["Unknown(string, typ)"]
```

**Sources**: [lib/bap_types/bap_bil.ml:61-100]()

### Expression Types

| Expression Type | Purpose | Example |
|----------------|---------|---------|
| `Var(v)` | Variable reference | Register or memory variable |
| `Int(w)` | Immediate value | Constant bitvector |
| `BinOp(op,x,y)` | Binary operation | Addition, bitwise AND, comparison |
| `UnOp(op,x)` | Unary operation | Negation, bitwise NOT |
| `Load(m,a,e,s)` | Memory load | Read from memory at address |
| `Store(m,a,v,e,s)` | Memory store | Write value to memory |
| `Cast(t,n,x)` | Type casting | Sign extension, truncation |
| `Let(v,x,y)` | Local binding | Temporary variable assignment |
| `Ite(c,x,y)` | Conditional | If-then-else expression |
| `Extract(h,l,x)` | Bit extraction | Get bits [h:l] from expression |
| `Concat(x,y)` | Concatenation | Join two bitvectors |

**Sources**: [lib/bap_types/bap_bil.ml:61-81](), [lib/bap_types/bap_exp.ml:304-450]()

### Binary and Unary Operations

```mermaid
graph LR
    BINOP["Binary Operations"] --> ARITH["Arithmetic"]
    BINOP --> LOGIC["Logical"]
    BINOP --> COMP["Comparison"]
    BINOP --> SHIFT["Shift"]
    
    ARITH --> PLUS["PLUS"]
    ARITH --> MINUS["MINUS"] 
    ARITH --> TIMES["TIMES"]
    ARITH --> DIVIDE["DIVIDE"]
    ARITH --> SDIVIDE["SDIVIDE"]
    ARITH --> MOD["MOD"]
    ARITH --> SMOD["SMOD"]
    
    LOGIC --> AND["AND"]
    LOGIC --> OR["OR"]
    LOGIC --> XOR["XOR"]
    
    COMP --> EQ["EQ"]
    COMP --> NEQ["NEQ"]
    COMP --> LT["LT"]
    COMP --> LE["LE"]
    COMP --> SLT["SLT"]
    COMP --> SLE["SLE"]
    
    SHIFT --> LSHIFT["LSHIFT"]
    SHIFT --> RSHIFT["RSHIFT"]
    SHIFT --> ARSHIFT["ARSHIFT"]
    
    UNOP["Unary Operations"] --> NEG["NEG"]
    UNOP --> NOT["NOT"]
```

**Sources**: [lib/bap_types/bap_bil.ml:22-58](), [lib/bap_types/bap_exp.ml:269-302]()

## BIL Processing Pipeline

BIL undergoes several transformation stages from machine code input to optimized intermediate representation.

### BIL Transformation Pipeline

```mermaid
graph TD
    MC["Machine Code"] --> LIFTER["bil_lifter.ml"]
    LIFTER --> RAWBIL["Raw BIL"]
    
    RAWBIL --> RELOC["Relocations.fixup"]
    RELOC --> NORM["Normalize"]
    NORM --> OPT["Optimize"]
    OPT --> FINAL["Final BIL"]
    
    NORM --> PRUNE["prune_unreferenced"]
    NORM --> NEGNORM["normalize_negatives"]
    NORM --> SIMPL["Simpl.bil"]
    
    OPT --> FOLD["fold_consts"]
    OPT --> FIXPOINT["fixpoint"]
    
    FINAL --> CT["Core Theory"]
    FINAL --> ANALYSIS["Analysis Frameworks"]
    
    LIFTER --> INTRINSIC["Intrinsic Support"]
    INTRINSIC --> ENABLE["enable_intrinsics"]
    
    subgraph "Lifter Components"
        TARGET["Target Architecture"]
        ARCH["arch_target.ml"]
        MEM["Memory"]
        INSN["Disasm_expert.Basic.Insn"]
    end
    
    TARGET --> LIFTER
    ARCH --> LIFTER
    MEM --> LIFTER
    INSN --> LIFTER
```

**Sources**: [plugins/bil/bil_lifter.ml:286-321](), [lib/bap_types/bap_helpers.ml:434-492]()

### Lifting Process

The BIL lifter converts machine instructions to BIL through the following process:

1. **Instruction Analysis**: Examines the machine instruction using `Disasm_expert.Basic.Insn`
2. **Target-Specific Lifting**: Uses architecture-specific lifters from the target module
3. **Intrinsic Handling**: Optionally creates intrinsic calls for unsupported instructions
4. **Relocation Fixup**: Resolves external references and relocations
5. **Optimization**: Applies constant folding and simplification passes

**Sources**: [plugins/bil/bil_lifter.ml:210-321]()

## BIL Semantics and Core Theory Integration

BIL integrates with BAP's Core Theory to provide formal semantics and enable advanced analyses.

### BIL-Core Theory Bridge

```mermaid
graph TB
    subgraph "BIL Layer"
        BILEXP["Bil.exp"]
        BILSTMT["Bil.stmt"]
        BILCODE["Bil.code slot"]
    end
    
    subgraph "Parser Layer"
        PARSER["bil_parser.ml"]
        BITV["bitv_parser"]
        BOOL["bool_parser"] 
        MEM["mem_parser"]
        STMT["stmt_parser"]
    end
    
    subgraph "Semantics Layer"
        SEMCORE["bil_semantics.ml"]
        BASIC["Basic module"]
        CORE["CT : Theory.Core"]
    end
    
    subgraph "Core Theory"
        THEORY["Theory.Semantics.slot"]
        EFFECT["Theory.Effect"]
        VALUE["Theory.Value"]
    end
    
    BILEXP --> PARSER
    BILSTMT --> PARSER
    PARSER --> SEMCORE
    SEMCORE --> THEORY
    
    BILCODE --> LIFTER2["BIL Lifter"]
    LIFTER2 --> PARSER
    
    BITV --> BASIC
    BOOL --> BASIC  
    MEM --> BASIC
    STMT --> BASIC
    BASIC --> CORE
```

**Sources**: [plugins/bil/bil_semantics.ml:19-391](), [lib/bap_types/bap_core_theory_bil_parser.ml:1-184]()

### Key Transformation Operations

The BIL processing system provides several important transformations:

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| `normalize` | Standardize BIL representation | [lib/bap_types/bap_helpers.ml:513-783]() |
| `fold_consts` | Constant folding optimization | [lib/bap_types/bap_helpers.ml:496-511]() |
| `substitute` | Variable/expression substitution | [lib/bap_types/bap_helpers.ml:449]() |
| `fixpoint` | Iterative optimization | [lib/bap_types/bap_helpers.ml:434-446]() |
| `prune_unreferenced` | Dead code elimination | [lib/bap_types/bap_helpers.ml:52-65]() |

**Sources**: [lib/bap_types/bap_helpers.ml:434-783]()

## BIL Analysis and Effects

BIL provides sophisticated analysis capabilities through effect tracking and program property analysis.

### Effect System

```mermaid
graph LR
    subgraph "Effect Types"
        READS["Reads"]
        LOADS["Loads"] 
        STORES["Stores"]
        RAISES["Raises"]
    end
    
    subgraph "Effect Properties"
        HASEFF["has_effects"]
        HASCOEFF["has_coeffects"]
        IDEMP["idempotent"]
    end
    
    subgraph "Expression Analysis"
        COMPUTE["Eff.compute"]
        SAFEREORDER["Safe Reordering"]
        DUPLICATE["Duplication Safety"]
    end
    
    READS --> HASCOEFF
    LOADS --> HASCOEFF
    STORES --> HASEFF
    RAISES --> HASEFF
    
    HASEFF --> SAFEREORDER
    HASCOEFF --> SAFEREORDER
    IDEMP --> DUPLICATE
    
    COMPUTE --> READS
    COMPUTE --> LOADS
    COMPUTE --> STORES
    COMPUTE --> RAISES
```

**Sources**: [lib/bap_types/bap_helpers.ml:166-298]()

### Visitor Pattern Implementation

BIL uses the visitor pattern extensively for traversal and transformation:

```mermaid
graph TD
    VISITOR["Visitor Pattern"] --> FINDER["bil_finder"]
    VISITOR --> MAPPER["bil_mapper"]
    VISITOR --> VISITOR2["bil_visitor"]
    
    FINDER --> EXPFINDER["exp_finder"]
    MAPPER --> EXPMAPPER["exp_mapper"]
    VISITOR2 --> EXPVISITOR["exp_visitor"]
    
    FINDER --> REFERENCE["reference_finder"]
    FINDER --> ASSIGNED["assignment_finder"]
    
    MAPPER --> SUBSTITUTION["substitution"]
    MAPPER --> REWRITER["rewriter"]
    MAPPER --> NORMALIZER["negative_normalizer"]
    
    VISITOR2 --> FOLD["fold operations"]
    VISITOR2 --> ITER["iteration"]
```

**Sources**: [lib/bap_types/bap_helpers.ml:31-113](), [lib/bap_types/bap_visitor.ml]()

## Integration Points

BIL serves as a central hub connecting multiple BAP subsystems:

### BIL Integration Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        DISASM["Disassembly Layer"]
        LLVM["LLVM Backend"]
        TARGETS["Architecture Targets"]
    end
    
    subgraph "BIL Core"
        BILCORE["BIL Language"]
        LIFTER["bil_lifter.ml"]
        SEMANTICS["bil_semantics.ml"]
        HELPERS["bap_helpers.ml"]
    end
    
    subgraph "Output Consumers"
        PRIMUS["Primus Framework"]
        PROJECT["Project Layer"]
        ANALYSIS["Analysis Plugins"]
        CT["Core Theory"]
    end
    
    DISASM --> LIFTER
    LLVM --> LIFTER
    TARGETS --> LIFTER
    
    LIFTER --> BILCORE
    BILCORE --> SEMANTICS
    BILCORE --> HELPERS
    
    BILCORE --> PRIMUS
    BILCORE --> PROJECT
    BILCORE --> ANALYSIS
    SEMANTICS --> CT
```

**Sources**: [plugins/bil/bil_lifter.ml:1-371](), [plugins/bil/bil_semantics.ml:1-600](), [lib/bap_types/bap_helpers.ml:1-920]()

BIL provides the essential foundation for binary analysis in BAP, offering both a clean intermediate representation and powerful transformation capabilities that enable sophisticated program analysis and reasoning.

---

# Page: BAP IR and Semantic Lifting

# BAP IR and Semantic Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_sema/bap_sema.ml](lib/bap_sema/bap_sema.ml)
- [lib/bap_sema/bap_sema_flatten.ml](lib/bap_sema/bap_sema_flatten.ml)
- [lib/bap_sema/bap_sema_flatten.mli](lib/bap_sema/bap_sema_flatten.mli)
- [lib/bap_sema/bap_sema_lift.ml](lib/bap_sema/bap_sema_lift.ml)
- [lib/bap_sema/bap_sema_lift.mli](lib/bap_sema/bap_sema_lift.mli)
- [lib/bap_sema/bap_sema_ssa.ml](lib/bap_sema/bap_sema_ssa.ml)
- [lib/bap_sema/bap_sema_ssa.mli](lib/bap_sema/bap_sema_ssa.mli)
- [lib/bap_types/bap_ir.ml](lib/bap_types/bap_ir.ml)
- [lib/bap_types/bap_ir.mli](lib/bap_types/bap_ir.mli)
- [lib/bap_types/bap_var.mli](lib/bap_types/bap_var.mli)

</details>



This document covers BAP's Intermediate Representation (IR) data structures and the semantic lifting process that transforms machine code into architecture-independent program representations. For information about the lower-level Binary Intermediate Language (BIL), see [BIL (Binary Intermediate Language)](#5.1). For details about binary loading and disassembly that precedes lifting, see [Binary Processing Pipeline](#4).

## Overview

BAP IR provides a structured, hierarchical representation of programs that abstracts away architecture-specific details while preserving semantic meaning. The semantic lifting process converts disassembled machine code into this higher-level representation, enabling architecture-independent analysis and transformation.

The system consists of two main components:
- **BAP IR**: A tree-structured intermediate representation with program, subroutine, block, and instruction-level abstractions
- **Semantic Lifting**: The process of transforming disassembly artifacts (CFGs, basic blocks, instructions) into BAP IR

## BAP IR Structure

The BAP IR defines a hierarchical program representation with the following core data types:

### IR Type Hierarchy

```mermaid
graph TD
    PROGRAM["program term<br/>(Program.t)"]
    SUB["sub term<br/>(Ir_sub.t)"]
    BLK["blk term<br/>(Ir_blk.t)"]
    ARG["arg term<br/>(Ir_arg.t)"]
    DEF["def term<br/>(Ir_def.t)"]
    PHI["phi term<br/>(Ir_phi.t)"]
    JMP["jmp term<br/>(Ir_jmp.t)"]
    
    PROGRAM -->|"contains"| SUB
    SUB -->|"contains"| BLK
    SUB -->|"contains"| ARG
    BLK -->|"contains"| DEF
    BLK -->|"contains"| PHI
    BLK -->|"contains"| JMP
    
    TID["tid<br/>(Theory.Label.t)"]
    TERM["'a term<br/>{tid; self; dict}"]
    
    TID -.->|"identifies"| TERM
    TERM -.->|"wraps"| SUB
    TERM -.->|"wraps"| BLK
    TERM -.->|"wraps"| ARG
    TERM -.->|"wraps"| DEF
    TERM -.->|"wraps"| PHI
    TERM -.->|"wraps"| JMP
```

**Sources:** [lib/bap_types/bap_ir.ml:148-319](), [lib/bap_types/bap_ir.mli:13-51]()

### Term System

All IR nodes are wrapped in a `term` structure that provides:

| Field | Type | Purpose |
|-------|------|---------|
| `tid` | `Theory.Label.t` | Unique identifier from Core Theory |
| `self` | `'a` | The actual data (sub, blk, def, etc.) |
| `dict` | `Dict.t` | Attributes and metadata |

**Sources:** [lib/bap_types/bap_ir.ml:148-153]()

### Core IR Components

| Type | Purpose | Key Fields |
|------|---------|------------|
| `program` | Top-level program container | `subs: sub term array` |
| `sub` | Subroutine/function | `name: string`, `blks: blk term array`, `args: arg term array` |
| `blk` | Basic block | `phis: phi term array`, `defs: def term array`, `jmps: jmp term array` |
| `def` | Variable assignment | `var: Theory.var`, `rhs: Rhs.t` |
| `phi` | SSA phi node | `var: Theory.var`, `map: Rhs.t Tid.Map.t` |
| `jmp` | Control flow transfer | `cnd: Cnd.t option`, `dst: dst option`, `alt: dst option` |
| `arg` | Function parameter | Extends `def` with `intent: In \| Out \| Both` |

**Sources:** [lib/bap_types/bap_ir.ml:275-289](), [lib/bap_types/bap_ir.ml:206-273]()

## Semantic Lifting Process

The semantic lifting process transforms disassembly artifacts into BAP IR through a multi-stage pipeline:

### Lifting Pipeline

```mermaid
flowchart LR
    subgraph "Input"
        SYMTAB["symtab<br/>(Symbol Table)"]
        CFG["cfg<br/>(Control Flow Graph)"]
        BLOCK["block<br/>(Basic Block)"]
        INSN["insn<br/>(Instruction)"]
    end
    
    subgraph "Lifting Functions"
        LIFT_PROGRAM["Ir_lift.program"]
        LIFT_SUB["Ir_lift.sub"]
        LIFT_BLK["Ir_lift.blk"]
        LIFT_INSN["Ir_lift.insn"]
    end
    
    subgraph "BAP IR Output"
        IR_PROGRAM["program term"]
        IR_SUB["sub term"]
        IR_BLK["blk term list"]
        IR_INSN_BLKS["blk term list"]
    end
    
    subgraph "IrBuilder Module"
        PACK["IrBuilder.pack"]
        MAXIMIZE["IrBuilder.maximize"]
        FALL_HANDLING["Fall-through handling"]
    end
    
    SYMTAB --> LIFT_PROGRAM
    LIFT_PROGRAM --> IR_PROGRAM
    
    BLOCK --> LIFT_SUB
    CFG --> LIFT_SUB
    LIFT_SUB --> IR_SUB
    
    CFG --> LIFT_BLK
    BLOCK --> LIFT_BLK
    LIFT_BLK --> IR_BLK
    
    INSN --> LIFT_INSN
    LIFT_INSN --> IR_INSN_BLKS
    
    LIFT_BLK --> PACK
    LIFT_INSN --> PACK
    PACK --> MAXIMIZE
    MAXIMIZE --> FALL_HANDLING
```

**Sources:** [lib/bap_sema/bap_sema_lift.ml:465-539](), [lib/bap_sema/bap_sema_lift.mli:8-30]()

### Lifting Stages

#### Instruction Lifting
Individual instructions are lifted using their semantic slots from the Knowledge Base:

```ocaml
let ir_of_insn insn = KB.Value.get Term.slot insn
```

**Sources:** [lib/bap_sema/bap_sema_lift.ml:100]()

#### Block Construction
The `IrBuilder` module handles complex block construction logic:

- **Packing**: Coalesces instruction IR blocks into maximal basic blocks
- **Fall-through handling**: Manages intra-procedural and inter-procedural control flow
- **Call transformation**: Converts jumps into calls with return destinations

**Sources:** [lib/bap_sema/bap_sema_lift.ml:74-282]()

#### Control Flow Resolution
The lifting process handles various control flow patterns:

| Pattern | Handler | Description |
|---------|---------|-------------|
| Intra-procedural jumps | `intra_fall` | Local jumps within subroutine |
| Inter-procedural calls | `inter_fall` | Calls to other subroutines |
| Explicit calls | `has_explicit_call` | Direct function calls |
| Landing pads | `landing_pad` | Exception/interrupt handlers |

**Sources:** [lib/bap_sema/bap_sema_lift.ml:20-73]()

### Program-Level Lifting

The `program` function orchestrates complete program lifting:

```mermaid
graph TD
    START["program symtab"]
    BUILDER["Ir_program.Builder.create"]
    ITERATE["Iterate symtab entries"]
    LIFT_SUBS["lift_sub for each entry"]
    FIX_NAMES["fix_names (handle duplicates)"]
    LINK_CALLS["link_call (resolve jumps)"]
    REIFY_EXT["reify_externals"]
    INSERT_SYNTH["insert_synthetic"]
    RESULT["program term"]
    
    START --> BUILDER
    BUILDER --> ITERATE
    ITERATE --> LIFT_SUBS
    LIFT_SUBS --> FIX_NAMES
    FIX_NAMES --> LINK_CALLS
    LINK_CALLS --> REIFY_EXT
    REIFY_EXT --> INSERT_SYNTH
    INSERT_SYNTH --> RESULT
```

**Sources:** [lib/bap_sema/bap_sema_lift.ml:465-498]()

## Key API Functions

### Main Lifting Interface

| Function | Signature | Purpose |
|----------|-----------|---------|
| `program` | `symtab -> program term` | Lift entire program from symbol table |
| `sub` | `block -> cfg -> sub term` | Lift subroutine from entry block and CFG |
| `blk` | `cfg -> block -> blk term list` | Lift basic block to IR blocks |
| `insn` | `?addr:addr -> insn -> blk term list` | Lift single instruction |
| `insns` | `?fall:... -> ?addr:addr -> insn list -> blk term list` | Lift instruction sequence |

**Sources:** [lib/bap_sema/bap_sema_lift.mli:8-18]()

### Knowledge Base Integration

All lifting functions have Knowledge Base variants in the `KB` submodule that return `knowledge` computations rather than direct values:

```ocaml
module KB = struct
  val program : symtab -> program term knowledge
  val sub : block -> cfg -> sub term knowledge
  (* ... *)
end
```

**Sources:** [lib/bap_sema/bap_sema_lift.ml:508-514](), [lib/bap_sema/bap_sema_lift.mli:19-30]()

## IR Transformations

### SSA Transformation

The `bap_sema_ssa` module transforms IR into Semi-Pruned Static Single Assignment form:

- **Phi insertion**: Places phi nodes at dominance frontiers
- **Variable renaming**: Ensures each variable has single assignment
- **Dominance analysis**: Uses control flow dominance for optimization

**Key functions:**
- `Ssa.sub`: Transform subroutine to SSA form
- `Ssa.is_transformed`: Check if already in SSA form

**Sources:** [lib/bap_sema/bap_sema_ssa.ml:194-206](), [lib/bap_sema/bap_sema_ssa.mli:4-9]()

### Expression Flattening

The `bap_sema_flatten` module converts complex nested expressions into flat sequences of simple assignments:

- **Temporary variables**: Introduces variables for subexpressions
- **Sequential execution**: Breaks complex expressions into steps
- **Type preservation**: Maintains expression types through flattening

**Key functions:**
- `flatten_sub`: Flatten all expressions in subroutine
- `flatten_blk`: Flatten expressions in single block

**Sources:** [lib/bap_sema/bap_sema_flatten.ml:110-146](), [lib/bap_sema/bap_sema_flatten.mli:4-10]()

## Integration Points

### Main Sema Module

The `bap_sema` module provides the unified interface:

```ocaml
module Program = struct
  include Ir_program
  let lift = Ir_lift.program
  module KB = struct
    let lift = Ir_lift.KB.program
  end
end
```

**Sources:** [lib/bap_sema/bap_sema.ml:14-21]()

### Term Operations

The `Term` module provides generic operations on all IR nodes:

- **Navigation**: `find`, `update`, `remove`, `enum`
- **Construction**: `create`, `append`, `prepend`
- **Attributes**: `set_attr`, `get_attr`, `has_attr`
- **Mapping**: `map`, `filter_map`, `concat_map`

**Sources:** [lib/bap_types/bap_ir.ml:1034-1163](), [lib/bap_types/bap_ir.mli:69-111]()

---

# Page: Analysis Frameworks

# Analysis Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_primus/bap_primus.mli](lib/bap_primus/bap_primus.mli)
- [lib/bap_primus/bap_primus_generator.ml](lib/bap_primus/bap_primus_generator.ml)
- [lib/bap_primus/bap_primus_interpreter.ml](lib/bap_primus/bap_primus_interpreter.ml)
- [lib/bap_primus/bap_primus_interpreter.mli](lib/bap_primus/bap_primus_interpreter.mli)
- [lib/bap_primus/bap_primus_lisp.ml](lib/bap_primus/bap_primus_lisp.ml)
- [lib/bap_primus/bap_primus_lisp.mli](lib/bap_primus/bap_primus_lisp.mli)
- [lib/bap_primus/bap_primus_lisp_context.ml](lib/bap_primus/bap_primus_lisp_context.ml)
- [lib/bap_primus/bap_primus_lisp_parse.ml](lib/bap_primus/bap_primus_lisp_parse.ml)
- [lib/bap_primus/bap_primus_lisp_program.ml](lib/bap_primus/bap_primus_lisp_program.ml)
- [lib/bap_primus/bap_primus_lisp_program.mli](lib/bap_primus/bap_primus_lisp_program.mli)
- [lib/bap_primus/bap_primus_lisp_semantics.ml](lib/bap_primus/bap_primus_lisp_semantics.ml)
- [lib/bap_primus/bap_primus_lisp_semantics.mli](lib/bap_primus/bap_primus_lisp_semantics.mli)
- [lib/bap_primus/bap_primus_memory.ml](lib/bap_primus/bap_primus_memory.ml)
- [lib/bap_primus/bap_primus_memory.mli](lib/bap_primus/bap_primus_memory.mli)
- [lib/bap_primus/bap_primus_random.ml](lib/bap_primus/bap_primus_random.ml)
- [plugins/primus_lisp/primus_lisp_main.ml](plugins/primus_lisp/primus_lisp_main.ml)
- [plugins/primus_lisp/primus_lisp_primitives.ml](plugins/primus_lisp/primus_lisp_primitives.ml)
- [plugins/primus_loader/primus_loader_basic.ml](plugins/primus_loader/primus_loader_basic.ml)
- [plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml](plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml)

</details>



This document covers BAP's analysis frameworks - the modular systems that enable program analysis, microexecution, and symbolic analysis. These frameworks provide the foundation for implementing concrete and symbolic execution, static analysis, dynamic analysis, and custom program transformations.

For information about the binary processing pipeline that feeds these frameworks, see [Binary Processing Pipeline](#4). For details about specific plugin implementations that use these frameworks, see [Core Plugins](#8.2).

## Overview

BAP provides several interconnected analysis frameworks that work together to enable sophisticated program analysis:

### Framework Architecture

```mermaid
graph TB
    subgraph "Core Analysis Frameworks"
        PRIMUS["Primus Microexecution<br/>(bap_primus.mli)"]
        LISP["Primus Lisp<br/>(bap_primus_lisp.ml)"]
        SYMBOLIC["Symbolic Executor<br/>(primus_symbolic_executor)"]
        SEMANTICS["Semantic Framework<br/>(bap_primus_lisp_semantics.ml)"]
    end
    
    subgraph "Supporting Frameworks"
        MEMORY["Memory Framework<br/>(bap_primus_memory.ml)"]
        GENERATOR["Value Generator<br/>(bap_primus_generator.ml)"]
        INTERPRETER["IR Interpreter<br/>(bap_primus_interpreter.ml)"]
        LOADER["Program Loader<br/>(primus_loader_basic.ml)"]
    end
    
    subgraph "Analysis Components"
        OBSERVATIONS["Observation System"]
        COMPONENTS["Machine Components"]
        SYSTEMS["Analysis Systems"]
        PRIMITIVES["Lisp Primitives<br/>(primus_lisp_primitives.ml)"]
    end
    
    PRIMUS --> MEMORY
    PRIMUS --> INTERPRETER
    PRIMUS --> OBSERVATIONS
    LISP --> PRIMUS
    LISP --> SEMANTICS
    LISP --> PRIMITIVES
    SYMBOLIC --> PRIMUS
    SYMBOLIC --> MEMORY
    LOADER --> MEMORY
    COMPONENTS --> PRIMUS
    SYSTEMS --> COMPONENTS
```

**Sources:** [lib/bap_primus/bap_primus.mli:1-1000](), [lib/bap_primus/bap_primus_lisp.ml:1-100](), [plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml:1-50]()

## Primus Microexecution Framework

The Primus framework is BAP's core microexecution engine that implements observable non-deterministic computation. It serves as the foundation for concrete execution, symbolic execution, and hybrid analysis techniques.

### Core Components

```mermaid
graph TB
    subgraph "Primus Machine"
        MACHINE["Machine.Make<br/>Monad Transformer"]
        STATE["Machine State<br/>(Local & Global)"]
        OBSERVATIONS["Observation System"]
        SCHEDULER["Non-deterministic<br/>Scheduler"]
    end
    
    subgraph "Core Libraries"
        ENV["Environment<br/>(bap_primus_env)"]
        MEMORY["Memory<br/>(bap_primus_memory)"]
        LINKER["Linker<br/>(bap_primus_linker)"]
        INTERPRETER["Interpreter<br/>(bap_primus_interpreter)"]
        LISP_LIB["Lisp Library<br/>(bap_primus_lisp)"]
    end
    
    subgraph "Analysis Systems"
        COMPONENTS["Components<br/>(register_generic)"]
        SYSTEMS["System Definitions<br/>(.asd files)"]
        LEGACY["Legacy Main<br/>(add_component)"]
    end
    
    MACHINE --> STATE
    MACHINE --> OBSERVATIONS
    MACHINE --> SCHEDULER
    
    MACHINE --> ENV
    MACHINE --> MEMORY
    MACHINE --> LINKER
    MACHINE --> INTERPRETER
    MACHINE --> LISP_LIB
    
    COMPONENTS --> MACHINE
    SYSTEMS --> COMPONENTS
    LEGACY --> COMPONENTS
```

**Sources:** [lib/bap_primus/bap_primus.mli:14-145](), [lib/bap_primus/bap_primus_interpreter.ml:329-446]()

### Machine Architecture

The Primus Machine implements a monad transformer that wraps computations in an arbitrary base monad. Key features include:

- **Non-deterministic Execution**: The machine can `fork` to create multiple execution paths and `switch` between them
- **Observable Computation**: Extension points called observations allow components to monitor and react to execution events
- **State Management**: Both local state (per machine fork) and global state (shared across forks)
- **Component System**: Modular components that extend machine behavior through observation subscriptions

```mermaid
graph LR
    subgraph "Machine Operations"
        FORK["fork()<br/>Create machine clone"]
        SWITCH["switch(id)<br/>Change active machine"]
        OBSERVE["observe(obs, handler)<br/>Subscribe to events"]
        STATE_OPS["get/put/update<br/>State operations"]
    end
    
    subgraph "Observation Points"
        SYSTEM_OBS["System Events<br/>(init, start, fini)"]
        INTERP_OBS["Interpreter Events<br/>(enter_term, leave_term)"]
        MEMORY_OBS["Memory Events<br/>(loading, loaded, storing)"]
        ENV_OBS["Environment Events<br/>(reading, written)"]
    end
    
    FORK --> STATE_OPS
    SWITCH --> STATE_OPS
    OBSERVE --> SYSTEM_OBS
    OBSERVE --> INTERP_OBS
    OBSERVE --> MEMORY_OBS
    OBSERVE --> ENV_OBS
```

**Sources:** [lib/bap_primus/bap_primus.mli:66-87](), [lib/bap_primus/bap_primus.mli:354-653]()

## Primus Lisp Framework

Primus Lisp provides a domain-specific language for implementing analyses, defining instruction semantics, and extending the Primus machine with custom behavior.

### Lisp Architecture

```mermaid
graph TB
    subgraph "Lisp Core"
        PARSER["Parser<br/>(primus_lisp_parse.ml)"]
        PROGRAM["Program AST<br/>(bap_primus_lisp_program.ml)"]
        INTERPRETER["Lisp Interpreter<br/>(bap_primus_lisp.ml)"]
        CONTEXT["Context System<br/>(bap_primus_lisp_context.ml)"]
    end
    
    subgraph "Language Features"
        PRIMITIVES["Primitives<br/>(primus_lisp_primitives.ml)"]
        SEMANTICS["Semantics<br/>(bap_primus_lisp_semantics.ml)"]
        TYPES["Type System<br/>(bap_primus_lisp_type.ml)"]
        ATTRIBUTES["Attributes<br/>(bap_primus_lisp_attribute.ml)"]
    end
    
    subgraph "Integration"
        SIGNALS["Signal System<br/>(observation mapping)"]
        CLOSURES["Closure System<br/>(external calls)"]
        LOADER["Library Loader<br/>(primus_lisp_main.ml)"]
    end
    
    PARSER --> PROGRAM
    PROGRAM --> INTERPRETER
    INTERPRETER --> CONTEXT
    
    INTERPRETER --> PRIMITIVES
    INTERPRETER --> SEMANTICS
    INTERPRETER --> TYPES
    INTERPRETER --> ATTRIBUTES
    
    INTERPRETER --> SIGNALS
    INTERPRETER --> CLOSURES
    LOADER --> INTERPRETER
```

**Sources:** [lib/bap_primus/bap_primus_lisp.ml:1-100](), [plugins/primus_lisp/primus_lisp_main.ml:1-200](), [lib/bap_primus/bap_primus_lisp_parse.ml:1-100]()

### Lisp Language Features

Primus Lisp supports several key language constructs for analysis implementation:

- **Functions and Methods**: Callable definitions with parameter binding
- **Primitives**: Built-in functions implemented in OCaml
- **Signals**: Event handlers that respond to machine observations
- **Attributes**: Metadata annotations for controlling behavior
- **Context System**: Feature-based conditional compilation

```mermaid
graph LR
    subgraph "Lisp Definitions"
        DEFUN["(defun name args body)<br/>Function definition"]
        DEFMETHOD["(defmethod name args body)<br/>Signal handler"]
        DEFPRIMITIVE["Primitive registration<br/>(OCaml closures)"]
    end
    
    subgraph "Execution Context"
        BINDINGS["Variable bindings<br/>(let expressions)"]
        EVALUATION["Expression evaluation<br/>(arithmetic, logic)"]
        EFFECTS["Side effects<br/>(memory, environment)"]
    end
    
    subgraph "Machine Integration"
        OBSERVATIONS["Primus observations<br/>(mapped to signals)"]
        PRIMITIVES_CALL["Primitive calls<br/>(OCaml execution)"]
        STATE_ACCESS["Machine state<br/>(read/write access)"]
    end
    
    DEFUN --> BINDINGS
    DEFMETHOD --> OBSERVATIONS
    DEFPRIMITIVE --> PRIMITIVES_CALL
    
    BINDINGS --> EVALUATION
    EVALUATION --> EFFECTS
    EFFECTS --> STATE_ACCESS
```

**Sources:** [lib/bap_primus/bap_primus_lisp.ml:291-446](), [plugins/primus_lisp/primus_lisp_primitives.ml:1-100]()

## Symbolic Execution Framework

The symbolic execution framework extends Primus with constraint solving capabilities using SMT solvers to explore multiple execution paths systematically.

### Symbolic Executor Components

```mermaid
graph TB
    subgraph "Symbolic Engine"
        EXECUTOR["Symbolic Executor<br/>(primus_symbolic_executor_main.ml)"]
        SMT["SMT Interface<br/>(Z3 integration)"]
        CONTEXT["Symbolic Context<br/>(formula management)"]
        SCHEDULER["Path Scheduler<br/>(exploration strategy)"]
    end
    
    subgraph "Value Representation"
        SYMBOLIC_VALUES["Symbolic Values<br/>(SMT expressions)"]
        CONCRETE_VALUES["Concrete Values<br/>(word values)"]
        INPUT_SYSTEM["Input System<br/>(symbolic inputs)"]
        MODEL["SMT Models<br/>(satisfying assignments)"]
    end
    
    subgraph "Path Management"
        PATH_CONDITIONS["Path Conditions<br/>(constraint accumulation)"]
        BRANCH_POINTS["Branch Points<br/>(fork decisions)"]
        CUTOFF["Cutoff Mechanism<br/>(loop bounds)"]
        TIMEOUTS["Solver Timeouts<br/>(resource limits)"]
    end
    
    EXECUTOR --> SMT
    EXECUTOR --> CONTEXT
    EXECUTOR --> SCHEDULER
    
    SMT --> SYMBOLIC_VALUES
    SMT --> MODEL
    CONTEXT --> PATH_CONDITIONS
    CONTEXT --> BRANCH_POINTS
    
    SCHEDULER --> CUTOFF
    SCHEDULER --> TIMEOUTS
    INPUT_SYSTEM --> SYMBOLIC_VALUES
```

**Sources:** [plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml:1-500]()

### SMT Integration

The symbolic executor integrates with Z3 to provide constraint solving capabilities:

```mermaid
graph LR
    subgraph "SMT Operations"
        FORMULA["Formula Construction<br/>(binop, unop, extract)"]
        SOLVER["Z3 Solver Interface<br/>(check satisfiability)"]
        MODEL_GEN["Model Generation<br/>(concrete value assignment)"]
    end
    
    subgraph "Expression Types"
        BITVECTOR["Bitvector Expressions<br/>(word operations)"]
        BOOLEAN["Boolean Expressions<br/>(comparisons)"]
        CONDITIONAL["Conditional Expressions<br/>(ite constructs)"]
    end
    
    subgraph "Solving Process"
        ASSERTIONS["Assertion Collection<br/>(path constraints)"]
        SATISFIABILITY["Satisfiability Check<br/>(SAT/UNSAT/UNKNOWN)"]
        CONCRETE_MODEL["Concrete Model<br/>(input value assignment)"]
    end
    
    FORMULA --> BITVECTOR
    FORMULA --> BOOLEAN
    FORMULA --> CONDITIONAL
    
    SOLVER --> ASSERTIONS
    ASSERTIONS --> SATISFIABILITY
    SATISFIABILITY --> CONCRETE_MODEL
    
    MODEL_GEN --> CONCRETE_MODEL
```

**Sources:** [plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml:158-360]()

## Supporting Frameworks

Several specialized frameworks provide essential services to the analysis frameworks:

### Memory Framework

The memory framework provides abstract memory models with configurable properties:

- **Memory Descriptors**: Different memory banks with distinct address/data sizes
- **Dynamic Regions**: Regions allocated at runtime with generators
- **Static Regions**: Memory regions mapped from binary images
- **Permission System**: Read/write/execute permission enforcement

```mermaid
graph TB
    subgraph "Memory Model"
        DESCRIPTOR["Memory.Descriptor.t<br/>(bank identification)"]
        REGION["Memory Regions<br/>(Dynamic/Static)"]
        PERMISSIONS["Permission System<br/>(readonly/executable)"]
        GENERATOR["Value Generators<br/>(initialization)"]
    end
    
    subgraph "Operations"
        LOAD_STORE["load/store<br/>(word operations)"]
        GET_SET["get/set<br/>(value operations)"]
        ALLOCATE["allocate/add_region<br/>(region management)"]
        MAP["map/add_text/add_data<br/>(binary mapping)"]
    end
    
    subgraph "State Management"
        VALUES["Concrete Values<br/>(addr -> value map)"]
        LAYERS["Memory Layers<br/>(region stack)"]
        CURRENT["Current Bank<br/>(active descriptor)"]
    end
    
    DESCRIPTOR --> REGION
    REGION --> PERMISSIONS
    REGION --> GENERATOR
    
    LOAD_STORE --> VALUES
    GET_SET --> VALUES
    ALLOCATE --> LAYERS
    MAP --> LAYERS
    
    VALUES --> CURRENT
    LAYERS --> CURRENT
```

**Sources:** [lib/bap_primus/bap_primus_memory.ml:1-200](), [lib/bap_primus/bap_primus_memory.mli:1-65]()

### Generator Framework

The generator framework provides configurable value generation for uninitialized memory and symbolic inputs:

```mermaid
graph LR
    subgraph "Generator Types"
        STATIC["Static Generator<br/>(constant values)"]
        RANDOM["Random Generator<br/>(LCG/MCG)"]
        SEEDED["Seeded Generator<br/>(deterministic)"]
        UNIFORM["Uniform Generator<br/>(bounded range)"]
    end
    
    subgraph "Random Algorithms"
        LCG["Linear Congruential<br/>(primus_random.ml)"]
        MCG["Multiplicative Congruential<br/>(MCG implementation)"]
        ITERATORS["Iterator Interface<br/>(infinite sequences)"]
    end
    
    subgraph "Integration"
        MEMORY_GEN["Memory Initialization<br/>(region generators)"]
        SYMBOLIC_GEN["Symbolic Input<br/>(constraint variables)"]
        LOADER_GEN["Program Loading<br/>(environment setup)"]
    end
    
    STATIC --> MEMORY_GEN
    RANDOM --> LCG
    RANDOM --> MCG
    SEEDED --> ITERATORS
    UNIFORM --> ITERATORS
    
    LCG --> SYMBOLIC_GEN
    MCG --> SYMBOLIC_GEN
    ITERATORS --> LOADER_GEN
```

**Sources:** [lib/bap_primus/bap_primus_generator.ml:1-150](), [lib/bap_primus/bap_primus_random.ml:1-100](), [plugins/primus_loader/primus_loader_basic.ml:80-150]()

## Framework Integration

The analysis frameworks integrate through several key mechanisms:

### Component Registration

```mermaid
graph TB
    subgraph "Component Types"
        GENERIC["Generic Components<br/>(Components.register_generic)"]
        ANALYSIS["Analysis Components<br/>(Components.register)"]
        LEGACY["Legacy Components<br/>(Machine.add_component)"]
    end
    
    subgraph "System Composition"
        SYSTEMS["System Definitions<br/>(System.define)"]
        DEPENDENCIES["System Dependencies<br/>(depends_on)"]
        ASD_FILES["ASD Files<br/>(.asd system descriptions)"]
    end
    
    subgraph "Execution"
        SYSTEM_RUN["System.run<br/>(execute system)"]
        JOBS_QUEUE["Jobs.enqueue<br/>(batch execution)"]
        PLUGIN_RUN["Plugin Integration<br/>(run plugin)"]
    end
    
    GENERIC --> SYSTEMS
    ANALYSIS --> SYSTEMS
    LEGACY --> SYSTEMS
    
    SYSTEMS --> DEPENDENCIES
    DEPENDENCIES --> ASD_FILES
    
    SYSTEMS --> SYSTEM_RUN
    SYSTEM_RUN --> JOBS_QUEUE
    JOBS_QUEUE --> PLUGIN_RUN
```

**Sources:** [lib/bap_primus/bap_primus.mli:739-854](), [plugins/primus_lisp/primus_lisp_main.ml:157-164]()

### Observation Flow

The observation system enables loose coupling between framework components:

```mermaid
graph LR
    subgraph "Observation Sources"
        INTERPRETER_OBS["Interpreter<br/>(term entry/exit)"]
        MEMORY_OBS["Memory<br/>(load/store events)"]
        SYSTEM_OBS["System<br/>(init/start/fini)"]
        LISP_OBS["Lisp<br/>(primitive calls)"]
    end
    
    subgraph "Observation Processing"
        SUBSCRIBERS["Observation.observe<br/>(callback registration)"]
        SIGNALS["Lisp Signals<br/>(signal handlers)"]
        COMPONENTS["Component Handlers<br/>(machine callbacks)"]
    end
    
    subgraph "Analysis Effects"
        STATE_UPDATES["State Updates<br/>(analysis state)"]
        CONTROL_FLOW["Control Flow<br/>(execution decisions)"]
        OUTPUT["Analysis Output<br/>(results/traces)"]
    end
    
    INTERPRETER_OBS --> SUBSCRIBERS
    MEMORY_OBS --> SUBSCRIBERS
    SYSTEM_OBS --> SUBSCRIBERS
    LISP_OBS --> SIGNALS
    
    SUBSCRIBERS --> COMPONENTS
    SIGNALS --> COMPONENTS
    
    COMPONENTS --> STATE_UPDATES
    COMPONENTS --> CONTROL_FLOW
    COMPONENTS --> OUTPUT
```

**Sources:** [lib/bap_primus/bap_primus_interpreter.ml:31-184](), [plugins/primus_lisp/primus_lisp_main.ml:65-145]()

---

# Page: Primus Microexecution Framework

# Primus Microexecution Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_primus/bap_primus.mli](lib/bap_primus/bap_primus.mli)
- [lib/bap_primus/bap_primus_generator.ml](lib/bap_primus/bap_primus_generator.ml)
- [lib/bap_primus/bap_primus_interpreter.ml](lib/bap_primus/bap_primus_interpreter.ml)
- [lib/bap_primus/bap_primus_interpreter.mli](lib/bap_primus/bap_primus_interpreter.mli)
- [lib/bap_primus/bap_primus_lisp.ml](lib/bap_primus/bap_primus_lisp.ml)
- [lib/bap_primus/bap_primus_memory.ml](lib/bap_primus/bap_primus_memory.ml)
- [lib/bap_primus/bap_primus_memory.mli](lib/bap_primus/bap_primus_memory.mli)
- [lib/bap_primus/bap_primus_random.ml](lib/bap_primus/bap_primus_random.ml)
- [plugins/primus_lisp/primus_lisp_primitives.ml](plugins/primus_lisp/primus_lisp_primitives.ml)
- [plugins/primus_loader/primus_loader_basic.ml](plugins/primus_loader/primus_loader_basic.ml)
- [plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml](plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml)

</details>



The Primus Microexecution Framework is BAP's engine for program execution, interpretation, and dynamic analysis. It provides a unified platform for implementing concrete emulators, symbolic executors, dynamic analyzers, fuzzers, and other tools that require program evaluation capabilities.

This page covers the core framework architecture, execution model, and component system. For information about the Lisp-based extension language, see [Primus Lisp](#6.2). For details about BAP's intermediate representations that Primus executes, see [BAP IR and Semantic Lifting](#5.2).

## Framework Architecture

Primus is built around a monad transformer architecture that enables composable, observable, and non-deterministic computation. The framework consists of several key layers working together to provide a flexible execution environment.

**Primus Architecture Overview**

```mermaid
graph TB
    subgraph "User Interface"
        Systems["System Definitions<br/>(bap:legacy-main, etc.)"]
        Components["Component Registry<br/>(Primus.Components)"]
    end
    
    subgraph "Core Framework"
        Machine["Machine Monad<br/>(Primus.Machine.Make)"]
        Observations["Observation System<br/>(Primus.Observation)"]
        State["Machine State<br/>(Local/Global/Other)"]
    end
    
    subgraph "Execution Libraries"
        Interpreter["IR Interpreter<br/>(Primus.Interpreter)"]
        Memory["Memory Management<br/>(Primus.Memory)"]
        Environment["Variable Environment<br/>(Primus.Env)"]
        Linker["Code Linker<br/>(Primus.Linker)"]
        Lisp["Lisp Engine<br/>(Primus.Lisp)"]
    end
    
    subgraph "Analysis Components"
        Loader["Program Loader<br/>(primus_loader_basic)"]
        SymbolicExec["Symbolic Executor<br/>(primus_symbolic_executor)"]
        Primitives["Lisp Primitives<br/>(primus_lisp_primitives)"]
    end
    
    Systems --> Machine
    Components --> Machine
    Machine --> Observations
    Machine --> State
    
    Interpreter --> Machine
    Memory --> Machine
    Environment --> Machine
    Linker --> Machine
    Lisp --> Machine
    
    Loader --> Interpreter
    SymbolicExec --> Interpreter
    Primitives --> Lisp
    
    Observations -.-> Components
    
    style Machine fill:#e1f5fe
    style Observations fill:#f3e5f5
    style Interpreter fill:#e8f5e8
```

**Sources**: [lib/bap_primus/bap_primus.mli:10-149](), [lib/bap_primus/bap_primus_interpreter.ml:9-21](), [lib/bap_primus/bap_primus_memory.ml:1-10]()

## Core Components

### Machine Monad

The `Primus.Machine` monad transformer is the foundation of the framework, implementing observable non-deterministic computation. It provides state management, exception handling, and the observation system.

**Machine Interface Structure**

```mermaid
graph TB
    subgraph "Machine.S Interface"
        Monad["Monad Operations<br/>(>>=, return, etc.)"]
        Fork["Non-determinism<br/>(fork, switch, current)"]
        Observe["Observations<br/>(observe, make, post)"]
        StateOps["State Management<br/>(Local, Global, Other)"]
        Except["Exception Handling<br/>(raise, catch)"]
        Project["Project Access<br/>(project, program, arch)"]
    end
    
    subgraph "State Types"
        LocalState["Local State<br/>(per machine fork)"]
        GlobalState["Global State<br/>(shared across forks)"]
        OtherState["Other State<br/>(cross-machine access)"]
    end
    
    subgraph "Observation System"
        Providers["Observation Providers<br/>(provide, inspect)"]
        Subscribers["Observation Subscribers<br/>(observe, subscribe)"]
        Events["Event Stream<br/>(triggers, data)"]
    end
    
    Monad --> StateOps
    Fork --> LocalState
    StateOps --> LocalState
    StateOps --> GlobalState
    StateOps --> OtherState
    
    Observe --> Providers
    Observe --> Subscribers
    Providers --> Events
    Subscribers --> Events
    
    style Monad fill:#e1f5fe
    style Observe fill:#f3e5f5
    style StateOps fill:#e8f5e8
```

**Sources**: [lib/bap_primus/bap_primus.mli:476-653](), [lib/bap_primus/bap_primus.mli:354-390]()

### Execution Libraries

The framework provides core libraries that extend the Machine with domain-specific functionality:

| Library | Purpose | Key Operations |
|---------|---------|----------------|
| **Interpreter** | Executes BAP IR programs | `exp`, `sub`, `blk`, `assign` |
| **Memory** | Manages memory regions and values | `load`, `store`, `allocate`, `map` |  
| **Environment** | Variable bindings and evaluation | `get`, `set`, `add`, `has` |
| **Linker** | Maps labels to executable code | `link`, `exec`, `resolve` |
| **Lisp** | Lisp-based program extension | `eval_lisp`, `define`, `signal` |

**Sources**: [lib/bap_primus/bap_primus.mli:31-35](), [lib/bap_primus/bap_primus_interpreter.mli:81-106](), [lib/bap_primus/bap_primus_memory.mli:22-64]()

## Execution Model

### Observation System

Primus uses an observation-based event system for extensibility. Components subscribe to observations made during execution and can react by performing additional computations.

**Observation Flow**

```mermaid
sequenceDiagram
    participant Interpreter as "Primus.Interpreter"
    participant Machine as "Machine"
    participant Observer1 as "Component A"
    participant Observer2 as "Component B"
    
    Note over Interpreter: Executing: x + y
    Interpreter->>Machine: make binop_observation (PLUS, x, y, result)
    Machine->>Observer1: notify binop handler
    Observer1->>Machine: additional computation
    Machine->>Observer2: notify binop handler  
    Observer2->>Machine: additional computation
    Machine->>Interpreter: observation complete
    
    Note over Interpreter: Continue execution
```

**Sources**: [lib/bap_primus/bap_primus.mli:486-555](), [lib/bap_primus/bap_primus_interpreter.ml:31-260]()

### Non-deterministic Execution

Primus supports non-deterministic computation through machine forking. When a non-deterministic choice occurs, the machine can fork into multiple execution paths, each exploring different possibilities.

```mermaid
graph TB
    subgraph "Machine Execution Tree"
        M0["Machine 0<br/>(Initial State)"]
        M1["Machine 1<br/>(Path A)"]
        M2["Machine 2<br/>(Path B)"]
        M3["Machine 3<br/>(Path A.1)"]
        M4["Machine 4<br/>(Path A.2)"]
        
        M0 -->|"fork on condition"| M1
        M0 -->|"fork on condition"| M2
        M1 -->|"another fork"| M3
        M1 -->|"another fork"| M4
    end
    
    subgraph "Scheduler"
        ActiveMachine["Active Machine<br/>(currently executing)"]
        WaitingQueue["Waiting Machines<br/>(suspended forks)"]
    end
    
    M1 -.->|"switch"| ActiveMachine
    M2 -.-> WaitingQueue
    M3 -.-> WaitingQueue
    M4 -.-> WaitingQueue
    
    style M1 fill:#e8f5e8
    style ActiveMachine fill:#e8f5e8
```

**Sources**: [lib/bap_primus/bap_primus.mli:66-86](), [lib/bap_primus/bap_primus.mli:367-378]()

### Component and System Architecture

Components are the building blocks of Primus applications. A System is a specific composition of components that defines a runnable Primus instance.

**Component Composition Model**

```mermaid
graph LR
    subgraph "System Definition"
        SystemSpec["System<br/>(primus_symbolic_executor)"]
        ComponentSpecs["Component Specs<br/>(dependencies)"]
    end
    
    subgraph "Component Registry"
        LinkBinary["LinkBinaryProgram<br/>(component)"]
        SymbolicExec["Executor<br/>(component)"] 
        Primitives["Primitives<br/>(component)"]
        Loader["Loader<br/>(component)"]
    end
    
    subgraph "Machine Instance"
        Machine["Machine.Make(Knowledge)"]
        Observations["Active Observations"]
        State["Machine State"]
    end
    
    SystemSpec --> ComponentSpecs
    ComponentSpecs --> LinkBinary
    ComponentSpecs --> SymbolicExec
    ComponentSpecs --> Primitives
    ComponentSpecs --> Loader
    
    LinkBinary --> Machine
    SymbolicExec --> Machine
    Primitives --> Machine
    Loader --> Machine
    
    Machine --> Observations
    Machine --> State
    
    style SystemSpec fill:#e1f5fe
    style Machine fill:#f3e5f5
```

**Sources**: [lib/bap_primus/bap_primus.mli:88-134](), [lib/bap_primus/bap_primus.mli:855-970]()

## Key Abstractions

### Machine State Management

Primus provides three types of state with different scoping and sharing semantics:

```mermaid
graph TB
    subgraph "State Hierarchy"
        subgraph "Global State"
            G1["Shared across all<br/>machine forks"]
            G2["Communication channel<br/>between machines"]
        end
        
        subgraph "Local State" 
            L1["Per-machine fork"]
            L2["Duplicated on fork"]
            L3["Private to each machine"]
        end
        
        subgraph "Other State"
            O1["Cross-machine access"]
            O2["Can read/write other<br/>machine's local state"]
        end
    end
    
    subgraph "State Operations"
        Get["get state"]
        Put["put state"]
        Update["update state ~f"]
    end
    
    G1 --> Get
    L1 --> Get
    O1 --> Get
    
    Get --> Put
    Put --> Update
```

**Sources**: [lib/bap_primus/bap_primus.mli:405-451](), [lib/bap_primus/bap_primus.mli:580-608]()

### Memory Management

The memory subsystem provides configurable memory regions with different properties and value generation strategies.

```mermaid
graph TB
    subgraph "Memory Architecture"
        Descriptor["Memory Descriptor<br/>(addr_size, data_size, name)"]
        
        subgraph "Memory Regions"
            Static["Static Region<br/>(loaded from binary)"]
            Dynamic["Dynamic Region<br/>(allocated at runtime)"]
        end
        
        subgraph "Region Properties"
            Permissions["Permissions<br/>(readonly, executable)"]
            Generator["Value Generator<br/>(static, random, lcg)"]
        end
        
        subgraph "Memory Operations"
            Load["load addr"]
            Store["store addr value"]
            Allocate["allocate lower upper"]
            Map["map mem"]
        end
    end
    
    Descriptor --> Static
    Descriptor --> Dynamic
    
    Static --> Permissions
    Dynamic --> Permissions
    Dynamic --> Generator
    
    Load --> Static
    Load --> Dynamic
    Store --> Static
    Store --> Dynamic
    
    Allocate --> Dynamic
    Map --> Static
    
    style Descriptor fill:#e1f5fe
    style Generator fill:#f3e5f5
```

**Sources**: [lib/bap_primus/bap_primus_memory.ml:29-68](), [lib/bap_primus/bap_primus_memory.mli:10-20](), [lib/bap_primus/bap_primus_generator.ml:35-74]()

## Integration with BAP

Primus integrates tightly with BAP's analysis pipeline, consuming the structured representations produced by earlier stages and providing dynamic analysis capabilities.

**BAP Integration Points**

```mermaid
graph LR
    subgraph "BAP Pipeline Input"
        Project["BAP Project<br/>(project)"]
        Program["Program Terms<br/>(sub, blk, def, jmp)"]
        Memory["Memory Regions<br/>(memmap)"]
        KB["Knowledge Base<br/>(facts, rules)"]
    end
    
    subgraph "Primus Framework" 
        Machine["Primus Machine"]
        Interpreter["IR Interpreter<br/>(bap_primus_interpreter)"]
        Linker["Program Linker<br/>(LinkBinaryProgram)"]
        Loader["Memory Loader<br/>(primus_loader_basic)"]
    end
    
    subgraph "Analysis Output"
        Observations["Observation Stream"]
        States["Machine States"]
        Coverage["Execution Coverage"]
        Results["Analysis Results"]
    end
    
    Project --> Machine
    Program --> Linker
    Memory --> Loader
    KB --> Machine
    
    Machine --> Interpreter
    Linker --> Interpreter
    Loader --> Interpreter
    
    Interpreter --> Observations
    Machine --> States
    Observations --> Coverage
    States --> Results
    
    style Machine fill:#e1f5fe
    style Interpreter fill:#f3e5f5
    style Observations fill:#e8f5e8
```

**Sources**: [lib/bap_primus/bap_primus_interpreter.ml:911-971](), [plugins/primus_loader/primus_loader_basic.ml:16-301](), [lib/bap_primus/bap_primus.mli:935-942]()

---

# Page: Primus Lisp

# Primus Lisp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_primus/bap_primus_lisp.mli](lib/bap_primus/bap_primus_lisp.mli)
- [lib/bap_primus/bap_primus_lisp_context.ml](lib/bap_primus/bap_primus_lisp_context.ml)
- [lib/bap_primus/bap_primus_lisp_parse.ml](lib/bap_primus/bap_primus_lisp_parse.ml)
- [lib/bap_primus/bap_primus_lisp_program.ml](lib/bap_primus/bap_primus_lisp_program.ml)
- [lib/bap_primus/bap_primus_lisp_program.mli](lib/bap_primus/bap_primus_lisp_program.mli)
- [lib/bap_primus/bap_primus_lisp_semantics.ml](lib/bap_primus/bap_primus_lisp_semantics.ml)
- [lib/bap_primus/bap_primus_lisp_semantics.mli](lib/bap_primus/bap_primus_lisp_semantics.mli)
- [plugins/primus_lisp/primus_lisp_main.ml](plugins/primus_lisp/primus_lisp_main.ml)

</details>



Primus Lisp is a Lisp-based extension language for BAP's Primus microexecution framework. It enables users to define instruction semantics, implement analysis primitives, and extend the Primus framework with custom functionality. The language provides a high-level interface for specifying program behavior and analysis logic that integrates seamlessly with BAP's Knowledge Base and semantic lifting pipeline.

For information about the broader Primus microexecution framework, see [Primus Microexecution Framework](#6.1). For details about BAP's intermediate representations, see [BIL (Binary Intermediate Language)](#5.1).

## Architecture Overview

Primus Lisp consists of several interconnected components that handle program loading, parsing, semantic analysis, and execution within the Primus framework.

**System Architecture**

```mermaid
graph TB
    subgraph "Primus Lisp Plugin"
        MAIN["primus_lisp_main.ml<br/>Plugin Entry Point"]
        LOADER["Load.features<br/>Program Loader"]
        CONFIG["Configuration<br/>Paths & Features"]
    end
    
    subgraph "Language Core"
        PARSE["bap_primus_lisp_parse.ml<br/>Parser & AST"]
        PROGRAM["bap_primus_lisp_program.ml<br/>Program Representation"]
        CONTEXT["bap_primus_lisp_context.ml<br/>Execution Context"]
        TYPES["bap_primus_lisp_type.ml<br/>Type System"]
    end
    
    subgraph "Semantic Engine"
        SEMANTICS["bap_primus_lisp_semantics.ml<br/>Semantic Analysis"]
        LIFTER["Semantics.enable_lifter<br/>Instruction Lifting"]
        PRIMITIVES["Primitives.init<br/>Built-in Functions"]
    end
    
    subgraph "Integration Layer"
        KB["Knowledge Base<br/>Facts & Rules"]
        PRIMUS["Primus.Machine<br/>Execution Engine"]
        THEORY["Theory.Semantics<br/>Semantic Framework"]
    end
    
    MAIN --> LOADER
    MAIN --> CONFIG
    LOADER --> PARSE
    PARSE --> PROGRAM
    PROGRAM --> CONTEXT
    PROGRAM --> TYPES
    
    SEMANTICS --> PROGRAM
    SEMANTICS --> LIFTER
    SEMANTICS --> PRIMITIVES
    
    LIFTER --> KB
    SEMANTICS --> THEORY
    MAIN --> PRIMUS
    
    style MAIN fill:#e1f5fe
    style SEMANTICS fill:#e8f5e8
    style KB fill:#f3e5f5
```

Sources: [plugins/primus_lisp/primus_lisp_main.ml:1-459](), [lib/bap_primus/bap_primus_lisp_semantics.ml:1-871](), [lib/bap_primus/bap_primus_lisp_parse.ml:1-794]()

## Program Loading and Management

Primus Lisp programs are organized into features and packages, with a sophisticated loading system that handles dependencies and library paths.

**Program Loading Pipeline**

```mermaid
flowchart LR
    subgraph "Input Sources"
        FEATURES["Feature List<br/>['posix', 'core']"]
        PATHS["Library Paths<br/>Default + User Paths"]
        FILES["*.lisp Files<br/>Feature Implementations"]
    end
    
    subgraph "Loading Process"
        DISCOVER["file_of_feature<br/>Path Resolution"]
        LOAD["Source.load<br/>File Loading"]
        PARSE_REQ["parse_require<br/>Dependency Analysis"]
        CLOSURE["transitive_closure<br/>Dependency Resolution"]
    end
    
    subgraph "Program Representation"
        SOURCE["Source.t<br/>Loaded Files"]
        PROGRAM["Program.t<br/>Parsed Definitions"]
        CONTEXT["Context.t<br/>Execution Context"]
        LIBRARY["Library<br/>Package Definitions"]
    end
    
    FEATURES --> DISCOVER
    PATHS --> DISCOVER
    FILES --> LOAD
    DISCOVER --> LOAD
    LOAD --> PARSE_REQ
    PARSE_REQ --> CLOSURE
    CLOSURE --> SOURCE
    
    SOURCE --> PROGRAM
    PROGRAM --> CONTEXT
    PROGRAM --> LIBRARY
    
    style DISCOVER fill:#e1f5fe
    style PROGRAM fill:#e8f5e8
    style LIBRARY fill:#fff3e0
```

The loading system supports multiple library paths and automatic dependency resolution:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `Load.features` | Main loading entry point | Resolves features to files |
| `file_of_feature` | Path resolution | Searches library paths for feature files |
| `transitive_closure` | Dependency resolution | Resolves `require` statements recursively |
| `Parse.source` | Program parsing | Converts loaded files to program representation |

Sources: [lib/bap_primus/bap_primus_lisp_parse.ml:619-685](), [plugins/primus_lisp/primus_lisp_main.ml:18-26]()

## Language Features and Syntax

Primus Lisp provides a rich set of language constructs for defining functions, methods, constants, and control flow.

**Definition Types and Syntax**

```mermaid
graph TD
    subgraph "Top-Level Definitions"
        DEFUN["defun<br/>Function Definitions"]
        DEFMETH["defmethod<br/>Method Definitions"]
        DEFPARAM["defparameter<br/>Parameter Definitions"]
        DEFCONST["defconstant<br/>Constant Definitions"]
        DEFMACRO["defmacro<br/>Macro Definitions"]
        DEFSUBST["defsubst<br/>Substitution Definitions"]
    end
    
    subgraph "Program Structure"
        PACKAGE["defpackage<br/>Package Definitions"]
        INPKG["in-package<br/>Package Context"]
        USE["use-package<br/>Package Imports"]
        REQUIRE["require<br/>Feature Dependencies"]
    end
    
    subgraph "Expression Forms"
        CONTROL["Control Flow<br/>(if, while, let)"]
        APP["Function Application<br/>(func args...)"]
        SET["Assignment<br/>(set var value)"]
        MSG["Message Output<br/>(msg format args...)"]
    end
    
    DEFUN --> CONTROL
    DEFMETH --> CONTROL
    DEFPARAM --> APP
    PACKAGE --> INPKG
    INPKG --> USE
    
    style DEFUN fill:#e1f5fe
    style CONTROL fill:#e8f5e8
    style PACKAGE fill:#f3e5f5
```

### Core Language Constructs

The parser handles various expression forms with specific syntax requirements:

| Form | Syntax | Purpose |
|------|--------|---------|
| `if` | `(if condition then else)` | Conditional execution |
| `let` | `(let ((var value) ...) body)` | Local variable binding |
| `while` | `(while condition body)` | Loop construct |
| `set` | `(set variable value)` | Variable assignment |
| `msg` | `(msg "format" args...)` | Formatted output |
| `prog` | `(prog expr ...)` | Sequential execution |

Sources: [lib/bap_primus/bap_primus_lisp_parse.ml:162-202](), [lib/bap_primus/bap_primus_lisp_parse.ml:726-735]()

## Type System and Analysis

Primus Lisp features a gradual type system that supports both static type checking and dynamic typing with runtime type information.

**Type System Architecture**

```mermaid
graph TB
    subgraph "Type Values"
        TANY["Tany<br/>Any Type (Top)"]
        TSYM["Tsym<br/>Symbol Type"]
        GRND["Grnd(width)<br/>Bitvector Types"]
    end
    
    subgraph "Type Analysis"
        INFER["Type.infer<br/>Type Inference"]
        CHECK["Type.check<br/>Type Checking"]
        UNIFY["meet_tvals<br/>Type Unification"]
        ERRORS["Type.errors<br/>Error Collection"]
    end
    
    subgraph "Type Environment"
        GAMMA["Gamma.t<br/>Typing Environment"]
        CONSTRAINTS["Typing Constraints"]
        SIGNATURES["Function Signatures"]
    end
    
    TANY --> INFER
    TSYM --> INFER
    GRND --> INFER
    
    INFER --> CHECK
    CHECK --> UNIFY
    UNIFY --> ERRORS
    
    GAMMA --> CONSTRAINTS
    CONSTRAINTS --> SIGNATURES
    SIGNATURES --> INFER
    
    style INFER fill:#e1f5fe
    style GAMMA fill:#e8f5e8
    style ERRORS fill:#fff3e0
```

The type system provides gradual typing with the following characteristics:

- **Tany**: Top type representing all possible types
- **Tsym**: Symbol type for symbolic values
- **Grnd(n)**: Ground types for n-bit bitvectors
- **Polytype**: Disjunctive types (e.g., `int+sym`)

Sources: [lib/bap_primus/bap_primus_lisp_program.ml:797-863](), [lib/bap_primus/bap_primus_lisp_semantics.ml:689-783]()

## Semantic Analysis and Execution

The semantic engine translates Primus Lisp programs into BAP's semantic framework, enabling execution within the Primus microexecution environment.

**Semantic Translation Pipeline**

```mermaid
flowchart TB
    subgraph "Lisp Representation"
        AST["ast<br/>Abstract Syntax Tree"]
        PROGRAM["Program.t<br/>Parsed Program"]
        CONTEXT["Context.t<br/>Execution Context"]
    end
    
    subgraph "Semantic Analysis"
        REIFY["reify<br/>Semantic Reification"]
        EVAL["eval<br/>Expression Evaluation"]
        RESOLVE["Resolve.semantics<br/>Definition Resolution"]
        TYPECHECK["Type Checking"]
    end
    
    subgraph "Theory Integration"
        VALUE["Theory.Value.t<br/>Semantic Values"]
        EFFECT["Theory.Effect.t<br/>Semantic Effects"]
        SEMANTICS["Theory.Semantics.slot<br/>Instruction Semantics"]
    end
    
    subgraph "Execution Engine"
        MACHINE["Primus.Machine<br/>Execution Context"]
        KB_FACTS["Knowledge Base<br/>Facts & Rules"]
        LIFTER["Semantic Lifter<br/>Instruction Translation"]
    end
    
    AST --> REIFY
    PROGRAM --> RESOLVE
    CONTEXT --> EVAL
    
    REIFY --> EVAL
    RESOLVE --> EVAL
    EVAL --> VALUE
    EVAL --> EFFECT
    
    VALUE --> SEMANTICS
    EFFECT --> SEMANTICS
    SEMANTICS --> MACHINE
    SEMANTICS --> KB_FACTS
    SEMANTICS --> LIFTER
    
    style REIFY fill:#e1f5fe
    style EVAL fill:#e8f5e8
    style MACHINE fill:#f3e5f5
```

### Key Semantic Components

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `reify` | Convert AST to semantic effects | Main semantic translation |
| `eval` | Evaluate expressions | Recursive expression evaluation |
| `Resolve.semantics` | Resolve function calls | Definition lookup and binding |
| `primitive` | Execute built-in functions | Primitive operation dispatch |

Sources: [lib/bap_primus/bap_primus_lisp_semantics.ml:494-662](), [lib/bap_primus/bap_primus_lisp_semantics.ml:790-827]()

## Integration with Primus Framework

Primus Lisp integrates deeply with the Primus microexecution framework through signals, machine components, and semantic lifting.

**Integration Architecture**

```mermaid
graph TB
    subgraph "Primus Lisp Components"
        LISPCORE["LispCore<br/>Core Integration"]
        SIGNALS["Signals<br/>Event Handling"]
        LOADER["Loader<br/>Program Loading"]
        TYPECHECK["TypeErrorSummary<br/>Type Checking"]
    end
    
    subgraph "Primus Framework"
        MACHINE["Primus.Machine<br/>Execution Engine"]
        INTERPRETER["Primus.Interpreter<br/>Instruction Execution"]
        LINKER["Primus.Linker<br/>Function Linking"]
        SYSTEM["Primus.System<br/>System Events"]
    end
    
    subgraph "Signal System"
        LOADING["loading<br/>Memory Load Events"]
        STORING["storing<br/>Memory Store Events"]
        JUMPING["jumping<br/>Control Flow Events"]
        CALL["call<br/>Function Call Events"]
        INTERRUPT["interrupt<br/>Hardware Interrupts"]
    end
    
    subgraph "Semantic Lifting"
        LIFTER["Semantics.enable_lifter<br/>Instruction Semantics"]
        OPCODE["translate_opcode_to_name<br/>Opcode Translation"]
        ARGS["translate_ops_to_args<br/>Operand Translation"]
    end
    
    LISPCORE --> MACHINE
    SIGNALS --> INTERPRETER
    LOADER --> LINKER
    TYPECHECK --> SYSTEM
    
    MACHINE --> LOADING
    INTERPRETER --> STORING
    LINKER --> JUMPING
    SYSTEM --> CALL
    MACHINE --> INTERRUPT
    
    LIFTER --> OPCODE
    LIFTER --> ARGS
    OPCODE --> MACHINE
    ARGS --> INTERPRETER
    
    style LISPCORE fill:#e1f5fe
    style MACHINE fill:#e8f5e8
    style LIFTER fill:#f3e5f5
```

### Signal System Integration

Primus Lisp provides extensive signal handling for observing and responding to Primus events:

| Signal | Purpose | Parameters |
|--------|---------|------------|
| `loading` | Memory load observation | `(loading addr)` |
| `loaded` | Memory load completion | `(loaded addr value)` |
| `storing` | Memory store observation | `(storing addr)` |
| `stored` | Memory store completion | `(stored addr value)` |
| `jumping` | Control flow transfer | `(jumping condition target)` |
| `call` | Function call | `(call name args...)` |
| `interrupt` | Hardware interrupt | `(interrupt number)` |

Sources: [plugins/primus_lisp/primus_lisp_main.ml:97-144](), [plugins/primus_lisp/primus_lisp_main.ml:296-358]()

## Plugin Architecture and Configuration

The Primus Lisp plugin provides extensive configuration options and integrates with BAP's plugin system to enable flexible deployment and customization.

**Plugin Configuration System**

```mermaid
graph TB
    subgraph "Configuration Options"
        LIBS["--add<br/>Library Paths"]
        FEATURES["--load<br/>Feature Loading"]
        SEMANTICS["--semantics<br/>Semantic Paths"]
        REDIRECTS["--channel-redirect<br/>I/O Redirection"]
        TYPECHECK["--typecheck<br/>Type Checking"]
    end
    
    subgraph "Plugin Components"
        MAIN["primus_lisp_main.ml<br/>Main Plugin"]
        PRIMITIVES["Primitives.init<br/>Built-in Functions"]
        CHANNELS["Channels.init<br/>I/O Channels"]
        SEMANTIC_PRIMS["Semantics_primitives<br/>Semantic Primitives"]
    end
    
    subgraph "Integration Points"
        PROJECT["Project.register_pass<br/>Analysis Pass"]
        COMPONENTS["Primus.Components<br/>Machine Components"]
        EXTENSIONS["Config.declare_extension<br/>Plugin Registration"]
    end
    
    LIBS --> MAIN
    FEATURES --> MAIN
    SEMANTICS --> MAIN
    REDIRECTS --> CHANNELS
    TYPECHECK --> MAIN
    
    MAIN --> PRIMITIVES
    MAIN --> CHANNELS
    MAIN --> SEMANTIC_PRIMS
    
    MAIN --> PROJECT
    PRIMITIVES --> COMPONENTS
    CHANNELS --> EXTENSIONS
    
    style MAIN fill:#e1f5fe
    style COMPONENTS fill:#e8f5e8
    style EXTENSIONS fill:#f3e5f5
```

### Configuration Parameters

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `--add` | Additional library paths | `/path/to/lisp/libs` |
| `--load` | Features to load | `["posix", "x86"]` |
| `--semantics` | Semantic definition paths | `/path/to/semantics` |
| `--channel-redirect` | I/O redirection | `<stdin>:/dev/stdin` |
| `--typecheck` | Enable type checking | Boolean flag |
| `--documentation` | Generate documentation | Boolean flag |

Sources: [plugins/primus_lisp/primus_lisp_main.ml:386-458](), [plugins/primus_lisp/primus_lisp_main.ml:421-458]()

The plugin system enables modular deployment and supports both built-in and user-defined extensions, making Primus Lisp a flexible platform for binary analysis and program semantics definition.

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/arm/arm_insn.ml](lib/arm/arm_insn.ml)
- [lib/arm/arm_shift.ml](lib/arm/arm_shift.ml)
- [lib/arm/arm_target.ml](lib/arm/arm_target.ml)
- [lib/arm/arm_target.mli](lib/arm/arm_target.mli)
- [lib/arm/arm_utils.ml](lib/arm/arm_utils.ml)
- [lib/bap_build/bap_build.mli](lib/bap_build/bap_build.mli)
- [lib/bap_c/bap_c_abi.ml](lib/bap_c/bap_c_abi.ml)
- [lib/bap_c/bap_c_abi.mli](lib/bap_c/bap_c_abi.mli)
- [lib/bap_c/bap_c_size.ml](lib/bap_c/bap_c_size.ml)
- [lib/bap_c/bap_c_size.mli](lib/bap_c/bap_c_size.mli)
- [lib/bap_c/bap_c_type_mapper.ml](lib/bap_c/bap_c_type_mapper.ml)
- [lib/bare/bare.ml](lib/bare/bare.ml)
- [lib/bare/bare.mli](lib/bare/bare.mli)
- [lib/text_tags/text_tags.mli](lib/text_tags/text_tags.mli)
- [oasis/abi](oasis/abi)
- [oasis/frontc-parser](oasis/frontc-parser)
- [plugins/arm/arm_gnueabi.ml](plugins/arm/arm_gnueabi.ml)
- [plugins/arm/arm_main.ml](plugins/arm/arm_main.ml)
- [plugins/arm/semantics/arm-bits.lisp](plugins/arm/semantics/arm-bits.lisp)
- [plugins/arm/semantics/thumb.lisp](plugins/arm/semantics/thumb.lisp)
- [plugins/frontc_parser/frontc_parser_main.ml](plugins/frontc_parser/frontc_parser_main.ml)

</details>



This page covers BAP's framework for supporting different CPU architectures and their associated Application Binary Interfaces (ABIs). Architecture support in BAP encompasses target definition, instruction semantics, calling conventions, and data layout specifications. For information about the broader binary processing pipeline, see [Binary Processing Pipeline](#4). For details about specific intermediate representations, see [Intermediate Representations](#5).

## Target Architecture Framework

BAP uses a hierarchical target system built on `Theory.Target.t` to represent different processor architectures, their variants, and execution environments. The target system defines register files, instruction encodings, memory models, and various architectural properties.

```mermaid
graph TD
    Target["Theory.Target.t"] --> Properties["Target Properties"]
    Target --> Hierarchy["Target Hierarchy"]
    Target --> Languages["Instruction Languages"]
    
    Properties --> Bits["bits: word size"]
    Properties --> Endian["endianness"]
    Properties --> Alignment["data_alignment"]
    Properties --> ABI["abi: calling convention"]
    Properties --> System["system: OS"]
    Properties --> Filetype["filetype: binary format"]
    
    Hierarchy --> Parent["parent targets"]
    Hierarchy --> Family["target families"]
    Hierarchy --> Variants["architecture variants"]
    
    Languages --> LLVM["LLVM disassemblers"]
    Languages --> Ghidra["Ghidra/P-Code"]
    Languages --> Custom["Custom lifters"]
    
    Target --> Registers["Register Model"]
    Registers --> Roles["register roles"]
    Registers --> Aliases["register aliases"]
    Registers --> Variables["theory variables"]
```

**Target Registration and Discovery**

The target system supports automatic target detection from binary file specifications and explicit target registration for specific combinations of architecture, ABI, and system properties.

```mermaid
graph LR
    Binary["Binary File"] --> Loader["Image Loader"]
    Loader --> Spec["Image.Spec.slot"]
    Spec --> Rules["KB Rules"]
    Rules --> Target["Theory.Target.t"]
    
    Manual["Manual Registration"] --> Subtargets["install_subtargets"]
    Subtargets --> Registry["Target Registry"]
    Registry --> Target
    
    Target --> Disasm["Disassembler Backend"]
    Target --> ABI_Proc["ABI Processor"]
    Target --> DataModel["Data Model"]
```

Sources: [lib/arm/arm_target.ml:405-451](), [lib/arm/arm_target.ml:588-591]()

## ARM Architecture Family

The ARM architecture family demonstrates BAP's comprehensive architecture support, covering multiple instruction sets, execution modes, and architectural versions from ARMv4 to ARMv9.

**ARM Target Hierarchy**

```mermaid
graph TD
    Parent["arm-family"] --> LE["Little Endian Family"]
    Parent --> EB["Big Endian Family"] 
    Parent --> Bi["Bi-Endian Family"]
    
    LE --> V4["armv4"]
    V4 --> V4T["armv4t (Thumb)"]
    V4 --> V5["armv5"]
    V5 --> V5T["armv5t"]
    V5T --> V5TE["armv5te"]
    V5TE --> V5TEJ["armv5tej"]
    V5TEJ --> V6["armv6"]
    V6 --> V6T2["armv6t2"]
    V6 --> V6M["armv6-m"]
    V6T2 --> V7["armv7"]
    V7 --> V7A["armv7-a"]
    V7 --> V7M["armv7-m"]
    V7A --> V7AFP["armv7-a+fp"]
    V7AFP --> AARCH32["aarch32 (generic 32-bit)"]
    
    V7 --> V8A32["armv8-a+aarch32"]
    V7 --> V8_64["armv8 (64-bit)"]
    V8_64 --> V8A["armv8-a"]
    V8A --> V81A["armv8.1-a"]
    V81A --> V82A["armv8.2-a"]
    V82A --> V83A["armv8.3-a"]
    V83A --> V84A["armv8.4-a"]
    V84A --> V85A["armv8.5-a"]
    V85A --> V86A["armv8.6-a"]
    V86A --> AARCH64["aarch64 (generic 64-bit)"]
    V86A --> V9A["armv9-a"]
```

**Instruction Set Encodings**

```mermaid
graph LR
    Target["ARM Target"] --> Mode["Execution Mode"]
    Mode --> A32["A32 (ARM)"]
    Mode --> T32["T32 (Thumb)"] 
    Mode --> A64["A64 (AArch64)"]
    
    A32 --> LLVM_A32["llvm_a32"]
    T32 --> LLVM_T32["llvm_t32"]
    A64 --> LLVM_A64["llvm_a64"]
    
    LLVM_A32 --> Backend_ARM["LLVM armv7"]
    LLVM_T32 --> Backend_THUMB["LLVM thumbv7"]
    LLVM_A64 --> Backend_A64["LLVM aarch64"]
    
    Target --> PCode["P-Code Support"]
    PCode --> Ghidra_ARM["ARM:LE:32:v7"]
    PCode --> Ghidra_A64["AARCH64:LE:64:v8A"]
    
    Target --> Semantics["Lisp Semantics"]
    Semantics --> ARM_Lisp["arm-bits.lisp"]
    Semantics --> Thumb_Lisp["thumb.lisp"]
```

**Register Model**

ARM targets define comprehensive register models with role-based classification for ABI processing:

```mermaid
graph TD
    Registers["ARM Register Model"] --> GP["General Purpose"]
    Registers --> Status["Status Registers"]
    Registers --> Special["Special Purpose"]
    Registers --> FP["Floating Point"]
    
    GP --> R0_R3["R0-R3 (args/return)"]
    GP --> R4_R11["R4-R11 (callee-saved)"]
    GP --> R12["R12 (IP, scratch)"]
    GP --> R13["R13 (SP)"]
    GP --> R14["R14 (LR)"]
    GP --> R15["R15 (PC)"]
    
    Status --> NZCV["NF, ZF, CF, VF"]
    Status --> QF["QF (saturation)"]
    
    Special --> Thumb_Role["thumb role"]
    Special --> Stack_Role["stack_pointer role"]
    Special --> Frame_Role["frame_pointer role"]
    
    FP --> VFP2["VFP2 (D0-D15)"]
    FP --> VFP3["VFP3 (D0-D31)"]
    
    AArch64 --> X_Regs["X0-X30 (64-bit)"]
    AArch64 --> W_Regs["W0-W30 (32-bit)"]
    AArch64 --> V_Regs["V0-V31 (SIMD)"]
```

Sources: [lib/arm/arm_target.ml:84-160](), [lib/arm/arm_target.ml:142-186]()

## C Language Integration

BAP provides comprehensive C language integration through ABI processors that handle calling conventions, data layouts, and type systems for different target architectures.

**ABI Processing Pipeline**

```mermaid
graph LR
    CHeader["C Header Files"] --> Parser["C.Parser"]
    Parser --> Gamma["Type Environment"]
    Gamma --> Prototype["Function Prototypes"]
    
    Prototype --> ABI["ABI Processor"]
    ABI --> Args["Argument Specification"]
    Args --> Reify["Reification"]
    Reify --> BIL["BIL Arguments"]
    
    SubTerm["sub term"] --> ABI
    Attrs["C Attributes"] --> ABI
    Target["Theory.Target.t"] --> ABI
    
    ABI --> Insert["insert_args"]
    ABI --> Apply["apply_attrs"]
    
    Insert --> Hidden["hidden arguments"]
    Insert --> Params["parameter arguments"] 
    Insert --> Return["return argument"]
```

**Argument Passing DSL**

The `Arg` module provides a monadic DSL for specifying argument passing semantics:

```mermaid
graph TD
    DSL["Arg DSL"] --> Arenas["Arena Management"]
    DSL --> Primitives["Primitive Operations"]
    DSL --> Combinators["High-level Combinators"]
    
    Arenas --> IArgs["iargs (integer registers)"]
    Arenas --> IReturns["irets (integer returns)"]
    Arenas --> FArgs["fargs (float registers)"]
    Arenas --> FReturns["frets (float returns)"]
    Arenas --> Stack["stack allocation"]
    
    Primitives --> Register["register t"]
    Primitives --> Memory["memory t"]
    Primitives --> Reference["reference arena t"]
    Primitives --> Split["split_with_memory"]
    
    Combinators --> Sequence["sequence commands"]
    Combinators --> Select["select commands"] 
    Combinators --> Choice["choice options"]
    Combinators --> Case["case classifier"]
    
    Language["Language.V1"] --> Install["install target"]
    Install --> Declare["declare function"]
    Declare --> ReturnSpec["return specification"]
    Declare --> ArgSpec["argument specification"]
```

**ARM GNU EABI Implementation**

```mermaid
graph LR
    AAPCS32["AAPCS32"] --> ILP32["ILP32 data model"]
    ILP32 --> Args32["32-bit arguments"]
    Args32 --> Reg4["R0-R3 registers"]
    Args32 --> Stack32["stack overflow"]
    Args32 --> Align64["64-bit alignment"]
    
    AAPCS64["AAPCS64"] --> LP64["LP64 data model"]
    LP64 --> Args64["64-bit arguments"]
    Args64 --> Reg8["X0-X7 registers"]
    Args64 --> FRegs["V0-V7 float regs"]
    Args64 --> Stack64["stack overflow"]
    Args64 --> X8Ref["X8 indirect returns"]
    
    Both["Both ABIs"] --> Composite["composite types"]
    Both --> Reference_["reference passing"]
    Both --> Endian["endianness handling"]
    
    Composite --> Split_Mem["split with memory"]
    Reference_ --> Hidden_Ptr["hidden pointers"]
```

Sources: [plugins/arm/arm_gnueabi.ml:20-99](), [lib/bap_c/bap_c_abi.ml:276-833]()

## Data Models and Size Calculations

BAP implements comprehensive data model support for computing sizes, alignments, and layouts of C data types across different architectures.

**Size Calculation Framework**

```mermaid
graph TD
    DataModel["Data Model"] --> Models["Standard Models"]
    DataModel --> Calculator["Size Calculator"]
    DataModel --> Alignment["Alignment Rules"]
    
    Models --> LP32["LP32 (32-bit long/pointer)"]
    Models --> ILP32["ILP32 (32-bit int/long/pointer)"]
    Models --> LLP64["LLP64 (64-bit long long/pointer)"]
    Models --> LP64["LP64 (64-bit long/pointer)"]
    
    Calculator --> Basic["basic types"]
    Calculator --> Composite["composite types"]
    Calculator --> Arrays["array types"]
    Calculator --> Pointers["pointer types"]
    
    Basic --> Integer["integer sizes"]
    Basic --> Float["floating sizes"]
    Basic --> Enum["enumeration sizes"]
    
    Composite --> Struct["structure layout"]
    Composite --> Union["union layout"]
    Composite --> Padding["padding calculation"]
    
    Alignment --> Natural["natural alignment"]
    Alignment --> Packed["packed structures"]
    Alignment --> Target_Align["target requirements"]
```

**Data Layout Generation**

```mermaid
graph LR
    CType["C.Type.t"] --> Layout["layout function"]
    Layout --> DataLayout["Data.layout"]
    DataLayout --> Memory["memory representation"]
    
    Layout --> Size["size calculation"]
    Layout --> Align["alignment calculation"]  
    Layout --> Padding_["padding insertion"]
    
    Memory --> Fields["field offsets"]
    Memory --> Variants["union variants"]
    Memory --> Arrays_["array elements"]
    
    BIL_Gen["BIL Generation"] --> Load["load expressions"]
    BIL_Gen --> Store["store expressions"]
    BIL_Gen --> Addr["address calculations"]
    
    Stack_["Stack.create"] --> SP["stack pointer"]
    Stack_ --> Offsets["slot offsets"]
    Stack_ --> Growth["stack direction"]
```

Sources: [lib/bap_c/bap_c_size.ml:29-127](), [lib/bap_c/bap_c_abi.ml:61-151]()

## Plugin Architecture

Architecture support in BAP is implemented through a plugin-based system that allows modular addition of new architectures and ABI specifications.

**Plugin Integration Points**

```mermaid
graph TD
    Main["arm_main.ml"] --> Config["Configuration"]
    Main --> Registration["Target Registration"]
    Main --> ABI_Setup["ABI Setup"]
    
    Config --> Interworking["interworking mode"]
    Config --> Backend["backend selection"]
    Config --> Features["target features"]
    
    Registration --> Family["register target family"]
    Registration --> Arch_Map["Arch.t mapping"]
    Registration --> Load["Arm_target.load"]
    
    ABI_Setup --> GNU_EABI["Arm_gnueabi.setup"]
    ABI_Setup --> Processors["ABI processors"]
    ABI_Setup --> API["API processing"]
    
    Load --> Rules["KB rules"]
    Load --> Encodings["instruction encodings"]
    Load --> Disasm["disassembler backends"]
    Load --> Semantics_["semantic definitions"]
    
    Rules --> Auto_Detect["automatic detection"]
    Rules --> Spec_Parse["spec parsing"]
    Rules --> Target_Select["target selection"]
```

Sources: [plugins/arm/arm_main.ml:45-53](), [lib/arm/arm_target.ml:812-819]()

---

# Page: Target Architecture System

# Target Architecture System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/arm/arm_insn.ml](lib/arm/arm_insn.ml)
- [lib/arm/arm_target.ml](lib/arm/arm_target.ml)
- [lib/arm/arm_target.mli](lib/arm/arm_target.mli)
- [lib/bap_mips/bap_mips_target.ml](lib/bap_mips/bap_mips_target.ml)
- [lib/bap_powerpc/bap_powerpc_target.ml](lib/bap_powerpc/bap_powerpc_target.ml)
- [lib_test/bap/run_tests.ml](lib_test/bap/run_tests.ml)
- [oasis/powerpc](oasis/powerpc)
- [oasis/taint](oasis/taint)
- [plugins/arm/arm_gnueabi.ml](plugins/arm/arm_gnueabi.ml)
- [plugins/arm/arm_main.ml](plugins/arm/arm_main.ml)
- [plugins/arm/semantics/arm-bits.lisp](plugins/arm/semantics/arm-bits.lisp)
- [plugins/arm/semantics/thumb.lisp](plugins/arm/semantics/thumb.lisp)
- [plugins/mc/mc_main.ml](plugins/mc/mc_main.ml)
- [plugins/mips/mips_abi.ml](plugins/mips/mips_abi.ml)
- [plugins/powerpc/powerpc_abi.ml](plugins/powerpc/powerpc_abi.ml)
- [plugins/primus_lisp/site-lisp/libc-init.lisp](plugins/primus_lisp/site-lisp/libc-init.lisp)
- [plugins/primus_lisp/site-lisp/types.lisp](plugins/primus_lisp/site-lisp/types.lisp)
- [plugins/primus_propagate_taint/primus_propagate_taint_main.ml](plugins/primus_propagate_taint/primus_propagate_taint_main.ml)
- [plugins/trivial_condition_form/trivial_condition_form_main.ml](plugins/trivial_condition_form/trivial_condition_form_main.ml)

</details>



The Target Architecture System is BAP's framework for defining and managing CPU architectures, their properties, and associated semantics. This system provides the foundation for architecture-specific analysis by defining registers, calling conventions, instruction encodings, and integration with disassembly backends.

For information about specific ARM architecture support including Thumb mode, see [ARM Architecture Support](#7.2). For C language integration and ABI details, see [C Language Integration](#7.3).

## Overview and Core Components

The Target Architecture System is built around BAP's Core Theory framework and provides several key capabilities:

- **Target Definitions**: Hierarchical specifications of CPU architectures with properties like word size, endianness, and register sets
- **Register Management**: Comprehensive register definitions with role-based categorization 
- **Backend Integration**: Support for multiple disassembly backends (LLVM, Ghidra, etc.)
- **Dynamic Target Detection**: Automatic target selection based on binary file analysis
- **ABI Support**: Integration with calling conventions and data models

```mermaid
graph TB
    subgraph "Target Architecture System"
        TF["Theory.Target Framework"]
        RD["Register Definitions"]
        BE["Backend Encodings"]
        TD["Target Detection"]
        ABI["ABI Integration"]
    end
    
    subgraph "Architecture Families"
        ARM["ARM Family<br/>(arm_target.ml)"]
        MIPS["MIPS Family<br/>(bap_mips_target.ml)"]
        PPC["PowerPC Family<br/>(bap_powerpc_target.ml)"]
    end
    
    subgraph "Backend Support"
        LLVM["LLVM Backend"]
        GHIDRA["Ghidra/P-code"]
        IDA["IDA Pro"]
    end
    
    subgraph "Integration Points"
        KB["Knowledge Base"]
        DISASM["Disassembly Pipeline"]
        LIFT["Semantic Lifting"]
    end
    
    TF --> ARM
    TF --> MIPS  
    TF --> PPC
    
    ARM --> BE
    MIPS --> BE
    PPC --> BE
    
    BE --> LLVM
    BE --> GHIDRA
    BE --> IDA
    
    TD --> KB
    RD --> DISASM
    ABI --> LIFT
```

**Sources**: lib/arm/arm_target.ml, lib/bap_mips/bap_mips_target.ml, lib/bap_powerpc/bap_powerpc_target.ml

## Target Definition Framework

The core of the system is the `Theory.Target` framework, which provides a hierarchical approach to defining architectures. Each target is defined with specific properties and can inherit from parent targets.

### Target Hierarchy

```mermaid
graph TD
    subgraph "ARM Family Example"
        ARM_PARENT["arm-family<br/>(parent target)"]
        ARM_LE["LE.parent"]
        ARM_EB["EB.parent"]
        ARM_BI["Bi.parent"]
        
        ARM_V4["LE.v4<br/>(32-bit, LE)"]
        ARM_V7["LE.v7<br/>(ARMv7)"]
        ARM_V8["LE.v8a<br/>(AArch64)"]
        ARM_AARCH32["LE.aarch32<br/>(generic 32-bit)"]
        ARM_AARCH64["LE.aarch64<br/>(generic 64-bit)"]
    end
    
    ARM_PARENT --> ARM_LE
    ARM_PARENT --> ARM_EB  
    ARM_PARENT --> ARM_BI
    
    ARM_LE --> ARM_V4
    ARM_V4 --> ARM_V7
    ARM_V7 --> ARM_AARCH32
    ARM_V7 --> ARM_V8
    ARM_V8 --> ARM_AARCH64
```

**Sources**: lib/arm/arm_target.ml:189-369, lib/arm/arm_target.ml:226-369

### Target Declaration Process

Target definitions follow a consistent pattern using `Theory.Target.declare`:

| Property | Description | Example |
|----------|-------------|---------|
| `package` | Target package namespace | `"bap"` |
| `parent` | Parent target for inheritance | `arm-family` |
| `bits` | Architecture word size | `32`, `64` |
| `endianness` | Byte order | `Theory.Endianness.le` |
| `vars` | Available variables/registers | Register definitions |
| `regs` | Register role assignments | Function args, return values |
| `aliasing` | Register alias relationships | `X0` aliases `W0` |

**Sources**: lib/arm/arm_target.ml:252-259, lib/bap_mips/bap_mips_target.ml:52-84

## Register and Variable System

The system provides comprehensive register management with role-based categorization for analysis and ABI support.

### Register Definition Structure

```mermaid
graph LR
    subgraph "Register Types"
        R32["r32 bitv<br/>(32-bit regs)"]
        R64["r64 bitv<br/>(64-bit regs)"] 
        BOOL["bool<br/>(flag regs)"]
        MEM["Memory<br/>(mem vars)"]
    end
    
    subgraph "ARM Register Arrays"
        GPR["array r32 'R' 32<br/>(R0-R31)"]
        VEC["array r128 'V' 32<br/>(V0-V31)"]
        FLAGS["flags = [NF,ZF,CF,VF]"]
    end
    
    subgraph "Role Assignments"
        GENERAL["[general; integer]"]
        ARGS["[function_argument]"]
        RETS["[function_return]"]
        STACK["[stack_pointer]"]
        LINK["[link]"]
    end
    
    R32 --> GPR
    R64 --> VEC
    BOOL --> FLAGS
    
    GPR --> GENERAL
    GPR --> ARGS
    GPR --> RETS
    GPR --> STACK
    GPR --> LINK
```

**Sources**: lib/arm/arm_target.ml:12-23, lib/arm/arm_target.ml:40-44, lib/arm/arm_target.ml:84-103

### Register Role System

The register role system categorizes registers by their usage patterns:

| Role | Purpose | ARM Example |
|------|---------|-------------|
| `general; integer` | General purpose integer registers | `R0-R12, SP, LR` |
| `function_argument` | Function call arguments | `R0-R3` |
| `function_return` | Function return values | `R0-R1` |
| `caller_saved` | Temporary across calls | `R0-R3, R12, LR` |
| `callee_saved` | Preserved across calls | `R4-R11, SP` |
| `stack_pointer` | Stack management | `SP` |
| `link` | Return addresses | `LR` |

**Sources**: lib/arm/arm_target.ml:84-103, lib/bap_mips/bap_mips_target.ml:77-89

## Backend Integration and Encodings

The system supports multiple disassembly backends through language encodings that specify how instructions should be decoded.

### Backend Architecture

```mermaid
graph TB
    subgraph "Language Encodings"
        LLVM_A32["llvm_a32<br/>(ARM 32-bit)"]
        LLVM_T32["llvm_t32<br/>(Thumb 32-bit)"]
        LLVM_A64["llvm_a64<br/>(AArch64)"]
        PCODE["pcode<br/>(Ghidra)"]
    end
    
    subgraph "Backend Registration"
        DIS_REG["Dis.register<br/>(encoding, backend)"]
        LLVM_BE["LLVM Backend"]
        GHIDRA_BE["Ghidra Backend"]
    end
    
    subgraph "Target-Specific Encoding Selection"
        ENCODING_PROMISE["KB.promise Theory.Label.encoding"]
        TARGET_CHECK["is_arm target check"]
        MODE_DETECT["Mode detection (A32/T32)"]
    end
    
    LLVM_A32 --> DIS_REG
    LLVM_T32 --> DIS_REG  
    LLVM_A64 --> DIS_REG
    PCODE --> DIS_REG
    
    DIS_REG --> LLVM_BE
    DIS_REG --> GHIDRA_BE
    
    ENCODING_PROMISE --> TARGET_CHECK
    TARGET_CHECK --> MODE_DETECT
```

**Sources**: lib/arm/arm_target.ml:610-614, lib/arm/arm_target.ml:617-621, lib/arm/arm_target.ml:800-819

### LLVM Backend Integration

The LLVM backend integration provides architecture-specific disassembly:

```ocaml
let register ?attrs encoding triple =
  Dis.register encoding @@ fun t ->
  let triple = if Theory.Endianness.(eb = Theory.Target.endianness t)
    then triple ^ "eb" else triple in
  Dis.create ?attrs ~backend:"llvm" triple
```

**Sources**: lib/arm/arm_target.ml:617-621

## Dynamic Target Detection

The system automatically detects target architectures from binary files using the OGRE specification system.

### Detection Pipeline

```mermaid
flowchart LR
    subgraph "Binary Input"
        BIN["Binary File"]
        SPEC["OGRE Spec<br/>(Image.Spec.slot)"]
    end
    
    subgraph "Information Extraction"
        ARCH["Architecture<br/>(Image.Scheme.arch)"]
        ENDIAN["Endianness<br/>(Image.Scheme.is_little_endian)"]
        FORMAT["File Format<br/>(Image.Scheme.format)"]
        BITS["Word Size<br/>(Image.Scheme.bits)"]
    end
    
    subgraph "Target Resolution"
        FAMILY_CHECK["in_family check"]
        TARGET_SELECT["Family.aarch32/aarch64"]
        ABI_SELECT["ABI selection<br/>(gnu/eabi)"]
    end
    
    subgraph "Final Target"
        SELECTED["Theory.Target.select"]
    end
    
    BIN --> SPEC
    SPEC --> ARCH
    SPEC --> ENDIAN
    SPEC --> FORMAT
    SPEC --> BITS
    
    ARCH --> FAMILY_CHECK
    ENDIAN --> FAMILY_CHECK
    FORMAT --> ABI_SELECT
    
    FAMILY_CHECK --> TARGET_SELECT
    TARGET_SELECT --> SELECTED
    ABI_SELECT --> SELECTED
```

**Sources**: lib/arm/arm_target.ml:405-451, lib/bap_mips/bap_mips_target.ml:134-168

### Detection Logic Implementation

The detection process uses pattern matching on architecture strings and file formats:

| Input Pattern | Target Selection | ABI Selection |
|---------------|------------------|---------------|
| `"arm", "v7*"` | `Family.aarch32` | Based on file format |
| `"aarch64", _` | `Family.aarch64` | `gnu` (64-bit) / `gnueabi` (32-bit) |
| `"thumb", _` | `Family.v7m` | Thumb-specific ABI |
| ELF format | Linux system | `gnu`/`gnueabi` |
| COFF format | Windows system | `eabi` |
| Mach-O format | Darwin system | `eabi` |

**Sources**: lib/arm/arm_target.ml:428-450

## Architecture Family Examples

### ARM Family Structure

The ARM family demonstrates the full capabilities of the target system:

```mermaid
graph TD
    subgraph "ARM Variants by Endianness"
        LE_FAM["LE Module<br/>(Little Endian)"]
        EB_FAM["EB Module<br/>(Big Endian)"] 
        BI_FAM["Bi Module<br/>(Switchable)"]
    end
    
    subgraph "ARM Instruction Sets"
        A32["A32 Mode<br/>(32-bit ARM)"]
        T32["T32 Mode<br/>(Thumb-2)"]
        A64["A64 Mode<br/>(AArch64)"]
    end
    
    subgraph "Version Progression"
        V4["ARMv4"]
        V5["ARMv5"]
        V6["ARMv6"]  
        V7["ARMv7"]
        V8["ARMv8"]
        V9["ARMv9"]
    end
    
    LE_FAM --> A32
    LE_FAM --> T32
    LE_FAM --> A64
    
    V4 --> V5
    V5 --> V6
    V6 --> V7
    V7 --> V8
    V8 --> V9
```

**Sources**: lib/arm/arm_target.ml:371-373, lib/arm/arm_target.ml:226-369

### MIPS Family Structure

The MIPS implementation shows a simpler but complete architecture family:

| Target | Word Size | Endianness | Nicknames |
|--------|-----------|------------|-----------|
| `mips32eb` | 32-bit | Big Endian | `"mips"`, `"mips32"` |
| `mips32le` | 32-bit | Little Endian | `"mipsel"`, `"mips32le"` |
| `mips64eb` | 64-bit | Big Endian | `"mips64"` |
| `mips64le` | 64-bit | Little Endian | `"mips64el"` |

**Sources**: lib/bap_mips/bap_mips_target.ml:91-112

## Integration with Core Systems

### Knowledge Base Integration

The target system integrates closely with BAP's Knowledge Base:

- **Target Promises**: Targets are resolved through KB promises based on binary specifications
- **Encoding Selection**: Instruction encodings are selected dynamically based on target properties
- **Rule-Based Selection**: KB rules determine target properties from file analysis

**Sources**: lib/arm/arm_target.ml:407-410, lib/arm/arm_target.ml:806-809

### Plugin Integration Points

Target plugins follow a standard pattern for integration:

```ocaml
let () = Bap_main.Extension.declare ~doc @@ fun ctxt ->
  let features = List.concat (ctxt-->features) in
  Arm_target.load ~features ?backend ?interworking ();
  Arm_gnueabi.setup ();
  List.iter all_of_arms ~f:(fun arch ->
      register_target (arch :> arch) (module ARM));
  Ok ()
```

**Sources**: plugins/arm/arm_main.ml:45-53

The Target Architecture System provides the foundation for all architecture-specific analysis in BAP, enabling precise modeling of CPU behavior, register usage, and calling conventions across diverse processor families.

---

# Page: ARM Architecture Support

# ARM Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/arm/arm_insn.ml](lib/arm/arm_insn.ml)
- [lib/arm/arm_target.ml](lib/arm/arm_target.ml)
- [lib/arm/arm_target.mli](lib/arm/arm_target.mli)
- [plugins/arm/arm_gnueabi.ml](plugins/arm/arm_gnueabi.ml)
- [plugins/arm/arm_main.ml](plugins/arm/arm_main.ml)
- [plugins/arm/semantics/arm-bits.lisp](plugins/arm/semantics/arm-bits.lisp)
- [plugins/arm/semantics/thumb.lisp](plugins/arm/semantics/thumb.lisp)

</details>



This document covers BAP's comprehensive support for the ARM family of architectures, including both 32-bit (AArch32) and 64-bit (AArch64) variants, Thumb instruction set support, register models, and integration with multiple disassembly backends. For information about the general target architecture system that ARM support builds upon, see [Target Architecture System](#7.1). For details about C language integration and calling conventions, see [C Language Integration](#7.3).

## Architecture Overview

BAP's ARM support is built around a hierarchical target family system that encompasses multiple ARM architecture versions, endianness variants, and instruction set encodings. The implementation provides unified support for both traditional ARM instructions and the space-efficient Thumb instruction set, with automatic detection and switching capabilities.

```mermaid
graph TB
    subgraph "ARM Target Family Hierarchy"
        PARENT["parent<br/>(arm-family)"]
        
        subgraph "Endianness Families"
            LE_FAM["LE Module<br/>(Little Endian)"]
            EB_FAM["EB Module<br/>(Big Endian)"]
            BI_FAM["Bi Module<br/>(Bi-Endian)"]
        end
        
        subgraph "32-bit Targets"
            AARCH32["aarch32/armeb<br/>(Generic 32-bit)"]
            V4["v4/v4t"]
            V5["v5/v5t/v5te/v5tej"]
            V6["v6/v6t2/v6z/v6k/v6m"]
            V7["v7/v7a/v7m/v7fp/v7afp"]
        end
        
        subgraph "64-bit Targets"
            AARCH64["aarch64/aarch64_be<br/>(Generic 64-bit)"]
            V8["v8a/v8a32/v8m32/v8r32"]
            V8X["v81a through v86a"]
            V9["v9a"]
        end
    end
    
    subgraph "Language Encodings"
        LLVM_A32["llvm_a32<br/>(ARM 32-bit)"]
        LLVM_T32["llvm_t32<br/>(Thumb 32-bit)"]
        LLVM_A64["llvm_a64<br/>(AArch64)"]
        PCODE["pcode<br/>(Ghidra Backend)"]
    end
    
    subgraph "Backend Integration"
        LLVM_BACKEND["LLVM Backend<br/>(register functions)"]
        GHIDRA_BACKEND["Ghidra Backend<br/>(register_pcode)"]
        IDA_BACKEND["IDA Pro Integration"]
    end
    
    PARENT --> LE_FAM
    PARENT --> EB_FAM
    PARENT --> BI_FAM
    
    LE_FAM --> V4
    V4 --> V5
    V5 --> V6
    V6 --> V7
    V7 --> AARCH32
    
    LE_FAM --> V8
    V8 --> V8X
    V8X --> V9
    V9 --> AARCH64
    
    V7 --> LLVM_A32
    V7 --> LLVM_T32
    AARCH64 --> LLVM_A64
    
    LLVM_A32 --> LLVM_BACKEND
    LLVM_T32 --> LLVM_BACKEND
    LLVM_A64 --> LLVM_BACKEND
    PCODE --> GHIDRA_BACKEND
```

**Sources:** [lib/arm/arm_target.ml:189-369](), [lib/arm/arm_target.ml:610-614]()

## Target Family Implementation

The ARM target system is implemented through three main modules that handle different endianness configurations. Each module provides a complete hierarchy of ARM architecture versions.

### Endianness Families

```mermaid
graph LR
    subgraph "Family Module Structure"
        FAMILY_TYPE["Family(Order: Endianness)"]
        LE_IMPL["LE = Family(CT.Endianness.le)"]
        EB_IMPL["EB = Family(CT.Endianness.eb)"] 
        BI_IMPL["Bi = Family(CT.Endianness.bi)"]
    end
    
    subgraph "Target Creation"
        DEF_FUNC["def function<br/>(ordered name creation)"]
        PARENT_OP["(<:) operator<br/>(parent derivation)"]
        DECLARE["CT.Target.declare<br/>(target registration)"]
    end
    
    subgraph "Key Target Properties"
        BITS["bits: 32/64"]
        BYTE["byte: 8"]
        CODE_ALIGN["code_alignment: 16/32"]
        VARS["vars: register variables"]
        REGS["regs: register roles"]
    end
    
    FAMILY_TYPE --> LE_IMPL
    FAMILY_TYPE --> EB_IMPL
    FAMILY_TYPE --> BI_IMPL
    
    LE_IMPL --> DEF_FUNC
    DEF_FUNC --> DECLARE
    
    DECLARE --> BITS
    DECLARE --> BYTE
    DECLARE --> CODE_ALIGN
    DECLARE --> VARS
    DECLARE --> REGS
```

The `Family` functor creates target hierarchies based on endianness configuration. Each family provides methods like `def` and the `<:` operator for creating parent-child relationships between architecture versions.

**Sources:** [lib/arm/arm_target.ml:225-369](), [lib/arm/arm_target.ml:371-373]()

### Architecture Version Hierarchy

| Version | Parent | Features | Code Alignment |
|---------|--------|----------|----------------|
| `v4` | `parent` | Basic ARM, 32-bit | 32 bits |
| `v4t` | `v4` | Thumb support | 16 bits |
| `v5` through `v5tej` | Previous version | Enhanced DSP | 16/32 bits |
| `v6` variants | `v5tej`/`v6` | SIMD extensions | 16 bits |
| `v7` variants | `v6t2`/`v7` | Advanced SIMD, floating point | 16 bits |
| `v8a` and later | `v7` or previous v8 | AArch64 support, ARMv8-A | 32 bits |

**Sources:** [lib/arm/arm_target.ml:246-366]()

## Register Architecture

BAP defines comprehensive register models for both 32-bit and 64-bit ARM architectures, including general-purpose registers, floating-point registers, and status flags.

### 32-bit Register Model

```mermaid
graph TB
    subgraph "AArch32 Registers"
        subgraph "General Purpose"
            GPR["r0-r12<br/>(general)"]
            SP32["sp<br/>(stack_pointer)"]
            LR32["lr<br/>(link)"]
            PC32["pc<br/>(program_counter)"]
        end
        
        subgraph "Status Registers"
            NF["nf<br/>(negative_flag)"]
            ZF["zf<br/>(zero_flag)"]
            CF["cf<br/>(carry_flag)"]
            VF["vf<br/>(overflow_flag)"]
            QF["qf<br/>(saturation_flag)"]
        end
        
        subgraph "Floating Point"
            VFP2["D0-D15<br/>(VFPv2)"]
            VFP3["D0-D31<br/>(VFPv3)"]
        end
        
        subgraph "Register Roles"
            ARGS["r0-r3<br/>(function_argument)"]
            RETS["r0-r1<br/>(function_return)"]
            CALLER["r0-r3,r12,lr<br/>(caller_saved)"]
            CALLEE["r4-r11,sp<br/>(callee_saved)"]
            FRAME["r11<br/>(frame_pointer)"]
            THUMB_REGS["r0-r7,sp,lr<br/>(thumb role)"]
        end
    end
    
    GPR --> ARGS
    GPR --> RETS
    GPR --> CALLER
    GPR --> CALLEE
    GPR --> FRAME
    GPR --> THUMB_REGS
```

**Sources:** [lib/arm/arm_target.ml:40-44](), [lib/arm/arm_target.ml:84-103]()

### 64-bit Register Model

The AArch64 register model includes both 64-bit and 32-bit register views with complex aliasing relationships.

```mermaid
graph TB
    subgraph "AArch64 Register Architecture"
        subgraph "64-bit Registers"
            X_REGS["X0-X31<br/>(64-bit general)"]
            FP64["X29/FP<br/>(frame_pointer)"]
            LR64["X30/LR<br/>(link_register)"]
            SP64["X31/SP<br/>(stack_pointer)"]
            ZR64["XZR<br/>(zero_register)"]
        end
        
        subgraph "32-bit Views"
            W_REGS["W0-W31<br/>(32-bit views)"]
            WSP["WSP<br/>(32-bit stack)"]
            WZR["WZR<br/>(32-bit zero)"]
        end
        
        subgraph "SIMD/FP Registers"
            V_REGS["V0-V31<br/>(128-bit vector)"]
            Q_REGS["Q0-Q31<br/>(128-bit quad)"]
            D_REGS["D0-D31<br/>(64-bit double)"]
            S_REGS["S0-S31<br/>(32-bit single)"]
            H_REGS["H0-H31<br/>(16-bit half)"]
            B_REGS["B0-B31<br/>(8-bit byte)"]
        end
        
        subgraph "Aliasing Relationships"
            EQUAL_ALIAS["equal aliases<br/>(same width)"]
            LOWER_ALIAS["lower aliases<br/>(narrower views)"]
        end
    end
    
    X_REGS -.-> W_REGS
    SP64 -.-> WSP
    ZR64 -.-> WZR
    
    V_REGS -.-> Q_REGS
    Q_REGS -.-> D_REGS
    D_REGS -.-> S_REGS
    S_REGS -.-> H_REGS
    H_REGS -.-> B_REGS
    
    X_REGS --> EQUAL_ALIAS
    W_REGS --> LOWER_ALIAS
```

The aliasing system is implemented through `Theory.Alias` definitions that specify how different register names map to the same underlying storage.

**Sources:** [lib/arm/arm_target.ml:115-147](), [lib/arm/arm_target.ml:170-186]()

## Instruction Set Support

BAP supports both ARM and Thumb instruction sets through multiple language encodings and semantic implementations.

### Language Encodings

```mermaid
graph TB
    subgraph "Language Encoding System"
        subgraph "LLVM Encodings"
            LLVM_A32_DEF["llvm_a32<br/>CT.Language.declare"]
            LLVM_T32_DEF["llvm_t32<br/>CT.Language.declare"]  
            LLVM_A64_DEF["llvm_a64<br/>CT.Language.declare"]
        end
        
        subgraph "Pcode Encoding"
            PCODE_DEF["pcode<br/>CT.Language.declare"]
        end
        
        subgraph "Encoding Detection"
            SYMBOL_TABLE["symbols_encoding<br/>(from symbol values)"]
            THUMB_DETECT["is_thumb function<br/>(LSB check)"]
            MODE_DETECT["guess_encoding<br/>(mode-based)"]
        end
        
        subgraph "Backend Registration"
            LLVM_REG["register function<br/>(LLVM backend)"]
            PCODE_REG["register_pcode<br/>(Ghidra backend)"]
        end
    end
    
    LLVM_A32_DEF --> LLVM_REG
    LLVM_T32_DEF --> LLVM_REG
    LLVM_A64_DEF --> LLVM_REG
    PCODE_DEF --> PCODE_REG
    
    SYMBOL_TABLE --> THUMB_DETECT
    THUMB_DETECT --> MODE_DETECT
    MODE_DETECT --> LLVM_T32_DEF
    MODE_DETECT --> LLVM_A32_DEF
```

The encoding detection system uses multiple heuristics including symbol table analysis and address alignment to determine the appropriate instruction encoding.

**Sources:** [lib/arm/arm_target.ml:610-614](), [lib/arm/arm_target.ml:641-701](), [lib/arm/arm_target.ml:719-730]()

### Thumb Mode Implementation

The Thumb instruction set support is implemented through dedicated semantic functions and mode detection.

```mermaid
graph LR
    subgraph "Thumb Instruction Semantics"
        subgraph "Arithmetic Instructions"
            TADD["tADDhirr<br/>(thumb add)"]
            TMUL["tMUL<br/>(thumb multiply)"]
            TRSB["tRSB<br/>(reverse subtract)"]
            TSBC["tSBC<br/>(subtract with carry)"]
        end
        
        subgraph "Logical Instructions"
            TEOR["tEOR<br/>(exclusive or)"]
            TAND["tAND<br/>(bitwise and)"]
            TBIC["tBIC<br/>(bit clear)"]
            TMVN["tMVN<br/>(move not)"]
        end
        
        subgraph "Memory Instructions"
            TLDR["t2LDRi8/t2LDRs<br/>(load register)"]
            TSTR["t2STR_PRE/t2STRs<br/>(store register)"]
            TLDRD["t2LDRDi8<br/>(load double)"]
            TSTRD["t2STRDi8<br/>(store double)"]
        end
        
        subgraph "Control Flow"
            TB["t2B<br/>(branch)"]
            TBCC["t2Bcc<br/>(conditional branch)"]
            TTBB["t2TBB<br/>(table branch byte)"]
            TTBH["t2TBH<br/>(table branch halfword)"]
        end
        
        subgraph "Helper Functions"
            T2PC["t2pc<br/>(thumb PC calculation)"]
            T2REG["t2reg<br/>(register handling)"]
            T2SET["t2set<br/>(register setting)"]
            COND_HOLDS["condition-holds<br/>(condition evaluation)"]
        end
    end
    
    TADD --> T2REG
    TLDR --> T2PC
    TB --> T2PC
    TEOR --> COND_HOLDS
```

**Sources:** [plugins/arm/semantics/thumb.lisp:14-229](), [plugins/arm/semantics/arm-bits.lisp:62-84]()

### ARM Instruction Utilities

Common ARM instruction handling is provided through shared utility functions:

| Function | Purpose | Usage |
|----------|---------|--------|
| `set-nzcv-from-registers` | Set processor flags from arithmetic result | Flag computation |
| `add-with-carry` | Addition with carry flag handling | Arithmetic operations |
| `condition-holds` | Evaluate ARM condition codes | Conditional execution |
| `shift-with-carry` | Shift operations with carry updates | Barrel shifter |
| `i-shift` | Immediate shift decoding | Operand processing |

**Sources:** [plugins/arm/semantics/arm-bits.lisp:6-111]()

## Backend Integration

BAP's ARM support integrates with multiple disassembly backends through a unified registration system.

### LLVM Backend Integration

```mermaid
graph TB
    subgraph "LLVM Backend Configuration"
        subgraph "Feature Management"
            FEATURES["features parameter<br/>(normalize_features)"]
            V8A_VERSIONS["v8aversions<br/>(+v8.1a to +v8.3a)"]
            NORMAL_FEATURE["is_normal_feature<br/>(+/- prefix check)"]
        end
        
        subgraph "Triple Generation"
            ARM_TRIPLE["armv7/armv7eb<br/>(32-bit triples)"]
            THUMB_TRIPLE["thumbv7/thumbv7eb<br/>(Thumb triples)"]
            AARCH64_TRIPLE["aarch64/aarch64eb<br/>(64-bit triples)"]
        end
        
        subgraph "Registration Process"
            REG_FUNC["register function<br/>(Dis.register)"]
            DIS_CREATE["Dis.create<br/>(backend='llvm')"]
            ENABLE_LLVM["enable_llvm<br/>(main setup)"]
        end
    end
    
    FEATURES --> NORMAL_FEATURE
    V8A_VERSIONS --> FEATURES
    
    ARM_TRIPLE --> REG_FUNC
    THUMB_TRIPLE --> REG_FUNC  
    AARCH64_TRIPLE --> REG_FUNC
    
    REG_FUNC --> DIS_CREATE
    DIS_CREATE --> ENABLE_LLVM
```

**Sources:** [lib/arm/arm_target.ml:782-819]()

### Target Detection and Loading

The ARM target system provides automatic target detection from binary file specifications:

```mermaid
flowchart LR
    subgraph "Target Detection Pipeline"
        SPEC["Image.Spec.slot<br/>(OGRE specification)"]
        REQUEST["request_info<br/>(arch, subarch, endian, filetype)"]
        FAMILY_SELECT["family_of_endian<br/>(LE/EB/Bi selection)"]
        NORMALIZE["normalize<br/>(arch, sub)"]
        TARGET_SELECT["Theory.Target.select<br/>(final target)"]
    end
    
    subgraph "Architecture Mapping"
        ARCH_MAP["Architecture patterns:<br/>arm v4-v8, thumb, aarch64"]
        FILETYPE_MAP["File type mapping:<br/>elf→linux, coff→windows, macho→darwin"]
        ABI_MAP["ABI selection:<br/>gnu, gnueabi, eabi"]
    end
    
    SPEC --> REQUEST
    REQUEST --> FAMILY_SELECT
    FAMILY_SELECT --> NORMALIZE
    NORMALIZE --> ARCH_MAP
    ARCH_MAP --> TARGET_SELECT
    
    REQUEST --> FILETYPE_MAP
    FILETYPE_MAP --> ABI_MAP
    ABI_MAP --> TARGET_SELECT
```

**Sources:** [lib/arm/arm_target.ml:405-451]()

## Plugin Architecture

The ARM support is packaged as a BAP plugin with configurable options and automatic registration.

### Plugin Configuration

| Parameter | Type | Purpose |
|-----------|------|---------|
| `interworking` | `bool option` | Enable/disable ARM/Thumb interworking |
| `backend` | `string option` | Specify disassembly backend ("llvm", "ghidra") |
| `features` | `string list` | Backend-specific feature flags |

### Initialization Sequence

The plugin performs the following initialization steps:

1. **Target Installation**: `install_subtargets()` registers all target combinations
2. **Loader Setup**: `enable_loader()` configures automatic target detection
3. **Architecture Mapping**: `enable_arch()` provides `Arch.t` compatibility
4. **Encoding Support**: `Encodings.provide()` enables symbol-based encoding detection
5. **Backend Registration**: `enable_llvm()` or `enable_pcode()` sets up disassembly
6. **ABI Integration**: `Arm_gnueabi.setup()` configures calling conventions

**Sources:** [plugins/arm/arm_main.ml:45-53](), [lib/arm/arm_target.ml:812-819]()

---

# Page: C Language Integration

# C Language Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/arm/arm_shift.ml](lib/arm/arm_shift.ml)
- [lib/arm/arm_utils.ml](lib/arm/arm_utils.ml)
- [lib/bap_build/bap_build.mli](lib/bap_build/bap_build.mli)
- [lib/bap_c/bap_c_abi.ml](lib/bap_c/bap_c_abi.ml)
- [lib/bap_c/bap_c_abi.mli](lib/bap_c/bap_c_abi.mli)
- [lib/bap_c/bap_c_size.ml](lib/bap_c/bap_c_size.ml)
- [lib/bap_c/bap_c_size.mli](lib/bap_c/bap_c_size.mli)
- [lib/bap_c/bap_c_type_mapper.ml](lib/bap_c/bap_c_type_mapper.ml)
- [lib/bare/bare.ml](lib/bare/bare.ml)
- [lib/bare/bare.mli](lib/bare/bare.mli)
- [lib/text_tags/text_tags.mli](lib/text_tags/text_tags.mli)
- [oasis/abi](oasis/abi)
- [oasis/frontc-parser](oasis/frontc-parser)
- [plugins/frontc_parser/frontc_parser_main.ml](plugins/frontc_parser/frontc_parser_main.ml)

</details>



This page covers BAP's comprehensive support for integrating with C language semantics, including C data types, calling conventions (ABIs), and header file parsing. This integration enables BAP to understand C function signatures, properly model memory layouts, and apply architecture-specific calling conventions during binary analysis.

For information about target architecture definitions and CPU-specific features, see [Target Architecture System](#7.1). For ARM-specific calling convention details, see [ARM Architecture Support](#7.2).

## Purpose and Scope

BAP's C Language Integration provides:

- **C Type System**: Complete representation of C data types with proper size and alignment calculations
- **ABI Support**: Architecture-specific calling convention handling for function arguments and return values  
- **Header Parsing**: Integration with C parsers to extract function signatures and type definitions
- **Memory Layout Modeling**: Accurate representation of C structures, unions, and arrays in memory

## Architecture Overview

```mermaid
graph TB
    subgraph "C Language Integration"
        PARSER["C Header Parser<br/>(frontc_parser_main.ml)"]
        TYPES["C Type System<br/>(bap_c_type, bap_c_size)"]
        ABI["ABI Processor<br/>(bap_c_abi.ml)"]
        DATA["Data Models<br/>(LP32, LP64, etc.)"]
    end
    
    subgraph "Input Sources"
        HEADERS["C Header Files<br/>(.h files)"]
        BINARY["Binary Files<br/>(with symbols)"]
    end
    
    subgraph "BAP Core Systems"
        PROJECT["Project Management<br/>(bap_project.ml)"]
        IR["IR and Lifting<br/>(bap_ir.ml)"]
        TARGETS["Target System<br/>(arm_target.ml)"]
    end
    
    subgraph "Output"
        SUBROUTINES["Annotated Subroutines<br/>(with arg terms)"]
        TYPED_DATA["Typed Memory Layout"]
        API_INFO["API Information"]
    end
    
    HEADERS --> PARSER
    BINARY --> PROJECT
    
    PARSER --> TYPES
    TYPES --> ABI
    DATA --> ABI
    
    TARGETS --> ABI
    PROJECT --> ABI
    
    ABI --> SUBROUTINES
    TYPES --> TYPED_DATA
    PARSER --> API_INFO
    
    SUBROUTINES --> IR
    
    style TYPES fill:#e1f5fe
    style ABI fill:#f3e5f5
    style PARSER fill:#e8f5e8
```

**C Language Integration Architecture**: The system processes C headers through parsers, models C types with proper sizing, and applies architecture-specific ABI rules to generate properly typed subroutines.

Sources: [lib/bap_c/bap_c_abi.mli:1-803](), [plugins/frontc_parser/frontc_parser_main.ml:1-281](), [lib/bap_c/bap_c_size.mli:1-149]()

## C Type System and Data Models

### Type Representation

BAP represents C types using a comprehensive type system that captures all C language constructs:

```mermaid
graph TD
    CTYPE["C Type (bap_c_type.t)"]
    
    CTYPE --> VOID["'Void"]
    CTYPE --> BASIC["'Basic spec"]
    CTYPE --> POINTER["'Pointer spec"] 
    CTYPE --> ARRAY["'Array spec"]
    CTYPE --> STRUCT["'Structure spec"]
    CTYPE --> UNION["'Union spec"]
    CTYPE --> FUNC["'Function spec"]
    
    BASIC --> INTEGER["integer types<br/>(char, int, long, ...)"]
    BASIC --> FLOATING["floating types<br/>(float, double, ...)"]
    
    SPEC["spec = {t; qualifier; attrs}"]
    BASIC --> SPEC
    POINTER --> SPEC
    ARRAY --> SPEC
    
    SPEC --> QUALS["Qualifiers<br/>(const, volatile, restrict)"]
    SPEC --> ATTRS["GNU Attributes<br/>(aligned, packed, ...)"]
    
    STRUCT --> COMPOUND["Compound<br/>{name; fields}"]
    UNION --> COMPOUND
    
    FUNC --> PROTO["Proto<br/>{args; return; variadic}"]
```

**C Type System Structure**: Types are represented as tagged unions with specifications containing qualifiers and attributes.

Sources: [lib/bap_c/bap_c_size.ml:29-127](), [lib/bap_c/bap_c_abi.ml:61-95]()

### Data Models and Sizing

The `bap_c_size.base` class implements the C `sizeof` operator with support for multiple data models:

| Data Model | Description | Pointer Size | int Size | long Size |
|------------|-------------|--------------|----------|-----------|
| `LP32` | 32-bit systems | 32-bit | 16-bit | 32-bit |
| `ILP32` | Most 32-bit systems | 32-bit | 32-bit | 32-bit |
| `LP64` | Most 64-bit systems | 64-bit | 32-bit | 64-bit |
| `LLP64` | Windows 64-bit | 64-bit | 32-bit | 32-bit |

```mermaid
graph LR
    subgraph "Size Calculation Process"
        TYPE["C Type"]
        SIZE_CLASS["bap_c_size.base"]
        ALIGNMENT["alignment method"]
        BITS["bits method"]
        PADDING["padding calculation"]
        
        TYPE --> SIZE_CLASS
        SIZE_CLASS --> ALIGNMENT
        SIZE_CLASS --> BITS
        ALIGNMENT --> PADDING
        PADDING --> BITS
    end
    
    subgraph "Data Model Selection"
        TARGET["Theory.Target.t"]
        MODEL_REG["register_model"]
        MODEL_LOOKUP["model function"]
        
        TARGET --> MODEL_LOOKUP
        MODEL_REG --> MODEL_LOOKUP
    end
    
    MODEL_LOOKUP --> SIZE_CLASS
```

**Data Model Integration**: Target-specific data models are registered and used for accurate size calculations.

Sources: [lib/bap_c/bap_c_size.ml:29-127](), [lib/bap_c/bap_c_abi.ml:190-203]()

## ABI (Application Binary Interface) Support

### ABI Processor Architecture

The ABI system handles architecture-specific calling conventions through a processor pattern:

```mermaid
graph TB
    subgraph "ABI Processor Components"
        ABI_TYPE["ABI Processor (bap_c_abi.t)"]
        INSERT_ARGS["insert_args method"]
        APPLY_ATTRS["apply_attrs method"]
    end
    
    subgraph "Argument Passing DSL"
        ARG_DSL["Arg module (monadic DSL)"]
        ARENA["Arena (register allocation)"]
        SEMANTICS["Argument semantics"]
    end
    
    subgraph "Target Registration"
        REGISTRY["ABI Registry<br/>(Hashtbl.create)"]
        REGISTER["register function"]
        LOOKUP["lookup function"]
    end
    
    subgraph "Application"
        SUB_TERM["sub term (input)"]
        PROTO["C prototype"]
        ANNOTATED_SUB["annotated sub (output)"]
    end
    
    ABI_TYPE --> INSERT_ARGS
    ABI_TYPE --> APPLY_ATTRS
    
    ARG_DSL --> ARENA
    ARG_DSL --> SEMANTICS
    SEMANTICS --> INSERT_ARGS
    
    REGISTER --> REGISTRY
    REGISTRY --> LOOKUP
    LOOKUP --> ABI_TYPE
    
    SUB_TERM --> INSERT_ARGS
    PROTO --> INSERT_ARGS
    INSERT_ARGS --> ANNOTATED_SUB
    
    style ARG_DSL fill:#e1f5fe
    style REGISTRY fill:#f3e5f5
```

**ABI Processor Flow**: ABIs are registered per target and process subroutines by inserting proper argument terms based on calling conventions.

Sources: [lib/bap_c/bap_c_abi.mli:42-58](), [lib/bap_c/bap_c_abi.ml:190-225]()

### Argument Passing DSL

The `Arg` module provides a monadic DSL for specifying calling conventions:

```mermaid
graph TD
    subgraph "Argument Passing Strategies"
        REGISTER["register arena ctype<br/>(pass via register)"]
        REGISTERS["registers arena ctype<br/>(pass via multiple regs)"]
        MEMORY["memory ctype<br/>(pass via stack)"]
        SPLIT["split_with_memory<br/>(partial reg + memory)"]
        REFERENCE["reference arena ctype<br/>(pass hidden pointer)"]
    end
    
    subgraph "Combinators"
        CHOICE["choice [strategy1; strategy2]"]
        EITHER["either strategy1 strategy2"]
        SEQUENCE["sequence commands"]
        SELECT["select commands"]
    end
    
    subgraph "Arena Management"
        IARGS["Arena.iargs (integer args)"]
        IRETS["Arena.irets (integer returns)"]
        FARGS["Arena.fargs (float args)"]
        FRETS["Arena.frets (float returns)"]
    end
    
    subgraph "State Management"
        STATE["Arg state"]
        FILES["register files"]
        STACK_STATE["stack allocation"]
        RULER["size ruler"]
    end
    
    REGISTER --> CHOICE
    REGISTERS --> CHOICE
    MEMORY --> CHOICE
    SPLIT --> CHOICE
    REFERENCE --> CHOICE
    
    CHOICE --> EITHER
    EITHER --> SELECT
    SELECT --> SEQUENCE
    
    IARGS --> STATE
    IRETS --> STATE
    FARGS --> STATE
    FRETS --> STATE
    
    STATE --> FILES
    STATE --> STACK_STATE
    STATE --> RULER
    
    style CHOICE fill:#e1f5fe
    style STATE fill:#f3e5f5
```

**Argument Passing DSL Structure**: The monadic DSL provides combinators for specifying complex calling conventions with fallback strategies.

Sources: [lib/bap_c/bap_c_abi.mli:276-803](), [lib/bap_c/bap_c_abi.ml:507-944]()

### Example ABI Definition

Here's how a RISC-V calling convention might be defined using the DSL:

```mermaid
graph LR
    subgraph "RISC-V ABI Definition"
        DEFINE["Arg.define"]
        IARGS["let* iargs = Arena.iargs"]
        IRETS["let* irets = Arena.irets"]
        
        CHOICE_INT["choice [register; memory]"]
        CHOICE_2REG["choice [align_even + registers; split_with_memory]"]
        CHOICE_BIG["reference"]
        
        COUNT["count arena type"]
        SIZE1["size = 1 word"]
        SIZE2["size = 2 words"] 
        SIZEBIG["size > 2 words"]
    end
    
    DEFINE --> IARGS
    DEFINE --> IRETS
    
    COUNT --> SIZE1
    COUNT --> SIZE2
    COUNT --> SIZEBIG
    
    SIZE1 --> CHOICE_INT
    SIZE2 --> CHOICE_2REG
    SIZEBIG --> CHOICE_BIG
```

**RISC-V ABI Example**: Shows the decision tree for argument passing based on argument size and available registers.

Sources: [lib/bap_c/bap_c_abi.mli:210-272](), [lib/bap_c/bap_c_abi.ml:815-833]()

## C Header Parsing

### Parser Integration

BAP integrates with the FrontC library to parse C header files:

```mermaid
graph TB
    subgraph "Parsing Pipeline"
        HEADER["C Header File"]
        CPP["C Preprocessor<br/>(optional)"]
        FRONTC["FrontC Parser<br/>(Cparser.file)"]
        AST["FrontC AST<br/>(Cabs types)"]
    end
    
    subgraph "AST Conversion"
        CONVERTER["ctype function"]
        RESOLVER["resolver (handle forward decls)"]
        TYPE_ENV["Type Environment<br/>(gamma function)"]
        TAG_ENV["Tag Environment<br/>(struct/union tags)"]
    end
    
    subgraph "Output"
        BAP_TYPES["BAP C Types<br/>(string * bap_c_type.t) list"]
        API_PROCESSOR["API Processor<br/>(Bap_api.t)"]
    end
    
    HEADER --> CPP
    CPP --> FRONTC
    FRONTC --> AST
    
    AST --> CONVERTER
    CONVERTER --> TYPE_ENV
    CONVERTER --> TAG_ENV
    CONVERTER --> RESOLVER
    RESOLVER --> BAP_TYPES
    
    BAP_TYPES --> API_PROCESSOR
    
    style CONVERTER fill:#e1f5fe
    style RESOLVER fill:#f3e5f5
```

**C Header Parsing Pipeline**: Headers are preprocessed, parsed by FrontC, converted to BAP types, and resolved for forward declarations.

Sources: [plugins/frontc_parser/frontc_parser_main.ml:205-281](), [plugins/frontc_parser/frontc_parser_main.ml:145-203]()

### Type Conversion

The parser converts FrontC AST nodes to BAP C types:

| FrontC Type | BAP C Type | Conversion Function |
|-------------|------------|-------------------|
| `INT(size,sign)` | `Basic integer` | [frontc_parser_main.ml:18-26]() |
| `CHAR sign` | `Basic char` | [frontc_parser_main.ml:28-31]() |
| `PTR t` | `Pointer spec` | [frontc_parser_main.ml:46-47]() |
| `STRUCT(n,fs)` | `Structure spec` | [frontc_parser_main.ml:57-58]() |
| `UNION(n,fs)` | `Union spec` | [frontc_parser_main.ml:60-61]() |
| `PROTO(r,args,v)` | `Function spec` | [frontc_parser_main.ml:64-70]() |

Sources: [plugins/frontc_parser/frontc_parser_main.ml:145-179]()

## Integration with BAP Core

### Project Integration

The C language support integrates with BAP's project system through API processors:

```mermaid
graph LR
    subgraph "Project Processing"
        PROJECT["Bap.Project.t"]
        API_PASS["Bap_api.process"]
        ABI_PASS["Bap_abi pass"]
    end
    
    subgraph "Subroutine Processing"
        SUB["sub term (input)"]
        PROTO_LOOKUP["prototype lookup"]
        ABI_APPLY["ABI.apply"]
        ANNOTATED["sub term (output)"]
    end
    
    subgraph "Annotations Added"
        ARG_TERMS["arg terms with types"]
        PROTO_ATTR["C prototype attribute"]
        DATA_LAYOUT["data layout attribute"]
        INTENT_ATTR["argument intent (In/Out/Both)"]
    end
    
    PROJECT --> API_PASS
    PROJECT --> ABI_PASS
    
    SUB --> PROTO_LOOKUP
    PROTO_LOOKUP --> ABI_APPLY
    ABI_APPLY --> ANNOTATED
    
    ANNOTATED --> ARG_TERMS
    ANNOTATED --> PROTO_ATTR
    ANNOTATED --> DATA_LAYOUT
    ANNOTATED --> INTENT_ATTR
    
    style ABI_APPLY fill:#e1f5fe
    style ANNOTATED fill:#f3e5f5
```

**Project Integration Flow**: C information is applied to subroutines during project processing, adding typed arguments and metadata.

Sources: [lib/bap_c/bap_c_abi.ml:283-318](), [lib/bap_c/bap_c_abi.ml:826-832]()

### Memory Layout and Data Representation

C types are converted to data layout specifications for memory analysis:

```mermaid
graph TB
    subgraph "Data Representation"
        CTYPE["C Type"]
        DATA_FUNC["data function"]
        LAYOUT_FUNC["layout function"]
        
        DATA_T["Bap_c_data.t"]
        LAYOUT_T["Bap_c_data.layout"]
    end
    
    subgraph "Data Patterns"
        IMM["Imm (size, set)"]
        PTR["Ptr data"]
        SEQ["Seq [data1; data2; ...]"]
    end
    
    subgraph "Layout Patterns"
        BASIC_L["Basic type"]
        FIELD_L["Field (name, layout)"]
        UNION_L["Union [variants]"]
        PADDING_L["Padding"]
    end
    
    CTYPE --> DATA_FUNC
    CTYPE --> LAYOUT_FUNC
    
    DATA_FUNC --> DATA_T
    LAYOUT_FUNC --> LAYOUT_T
    
    DATA_T --> IMM
    DATA_T --> PTR
    DATA_T --> SEQ
    
    LAYOUT_T --> BASIC_L
    LAYOUT_T --> FIELD_L
    LAYOUT_T --> UNION_L
    LAYOUT_T --> PADDING_L
    
    style DATA_T fill:#e1f5fe
    style LAYOUT_T fill:#f3e5f5
```

**Data Layout Representation**: C types are converted to abstract data representations that capture memory layout and access patterns.

Sources: [lib/bap_c/bap_c_abi.ml:61-95](), [lib/bap_c/bap_c_abi.ml:96-138]()

## Usage Examples

### Defining a Custom ABI

```mermaid
graph TD
    subgraph "ABI Definition Steps"
        TARGET["Define Target<br/>(Theory.Target.t)"]
        MODEL["Choose Data Model<br/>(LP64, ILP32, etc.)"]
        GRAMMAR["Define Argument Grammar<br/>(using Arg DSL)"]
        INSTALL["Install ABI<br/>(Arg.install)"]
    end
    
    subgraph "Grammar Components"
        ARENAS["Create Arenas<br/>(iargs, irets, fargs, frets)"]
        RULES["Define Passing Rules<br/>(register, memory, split)"]
        COMBINE["Combine with choice/either"]
    end
    
    TARGET --> MODEL
    MODEL --> GRAMMAR
    GRAMMAR --> INSTALL
    
    GRAMMAR --> ARENAS
    GRAMMAR --> RULES
    GRAMMAR --> COMBINE
    
    ARENAS --> RULES
    RULES --> COMBINE
```

**Custom ABI Definition Process**: The process of defining a new calling convention using BAP's ABI framework.

Sources: [lib/bap_c/bap_c_abi.mli:583-589](), [lib/bap_c/bap_c_abi.ml:815-833]()

### Argument Intent Inference

The system automatically infers argument intents based on C type information:

| C Type Pattern | Intent | Reasoning |
|----------------|---------|-----------|
| Basic types (int, char) | `In` | Pass by value |
| `const` pointers | `In` | Read-only access |
| Non-const pointers to mutable | `Both` | Potential modification |
| Function pointers | `In` | Code references |
| Structures/unions | `In` | Typically pass by value |

Sources: [lib/bap_c/bap_c_abi.ml:27-36](), [lib/bap_c/bap_c_abi.mli:105-113]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_bundle/bap_bundle.mli](lib/bap_bundle/bap_bundle.mli)
- [lib/bap_main/bap_main_log.ml](lib/bap_main/bap_main_log.ml)
- [lib/bap_plugins/bap_plugins.ml](lib/bap_plugins/bap_plugins.ml)
- [lib/bap_plugins/bap_plugins.mli](lib/bap_plugins/bap_plugins.mli)
- [lib/bap_primus/bap_primus_lisp_resolve.ml](lib/bap_primus/bap_primus_lisp_resolve.ml)
- [lib/bap_traces/bap_trace.ml](lib/bap_traces/bap_trace.ml)
- [lib/bap_traces/bap_trace_binprot.ml](lib/bap_traces/bap_trace_binprot.ml)
- [oasis/glibc-runtime](oasis/glibc-runtime)
- [oasis/patterns](oasis/patterns)
- [plugins/dependencies/dependencies_main.ml](plugins/dependencies/dependencies_main.ml)
- [plugins/disassemble/disassemble_main.ml](plugins/disassemble/disassemble_main.ml)
- [plugins/disassemble/disassemble_main_rules.ml](plugins/disassemble/disassemble_main_rules.ml)
- [plugins/glibc_runtime/glibc_runtime_main.ml](plugins/glibc_runtime/glibc_runtime_main.ml)
- [plugins/patterns/patterns_main.ml](plugins/patterns/patterns_main.ml)
- [plugins/patterns/semantics/pattern-actions.lisp](plugins/patterns/semantics/pattern-actions.lisp)
- [src/bap_mc.ml](src/bap_mc.ml)
- [tools/release.sh](tools/release.sh)

</details>



BAP's plugin system provides an extensible architecture that allows users to add custom analysis capabilities, integrate external tools, and extend the platform's functionality. The plugin system supports both bundled plugins (self-contained `.plugin` files) and package-based plugins (distributed via OPAM).

For information about the overall BAP architecture and core framework components, see [Core Framework](#3). For details about specific analysis plugins like Primus, see [Analysis Frameworks](#6).

## Plugin Architecture Overview

BAP's plugin system is built around a modular architecture that separates plugin discovery, loading, and execution into distinct phases.

```mermaid
graph TB
    subgraph "Plugin Discovery"
        Discovery["Plugin Discovery"] --> BundleSearch["Bundle Search<br/>(.plugin files)"]
        Discovery --> PackageSearch["Package Search<br/>(OPAM packages)"]
        BundleSearch --> PluginPaths["Plugin Paths<br/>BAP_PLUGIN_PATH<br/>System paths"]
        PackageSearch --> DuneSites["Dune Sites<br/>bap.plugins"]
    end
    
    subgraph "Plugin Management"
        PluginType["Plugin.t"] --> BundleType["Bundle Plugin<br/>{path, bundle}"]
        PluginType --> PackageType["Package Plugin<br/>{name}"]
        LoaderBackend["Bap_plugins_loader_backend"] --> DynamicLoad["Dynlink.loadfile"]
        Units["Bap_plugins_units"] --> UnitRegistry["Unit Registry<br/>prevent double loading"]
    end
    
    subgraph "Plugin Loading Process"
        ValidateUnit["validate_unit"] --> LoadEntries["load_entries"]
        LoadEntries --> LoadEntry["load_entry"]
        LoadEntry --> LoadUnit["load_unit"]
        LoadUnit --> DynamicLoad
        DynamicLoad --> UnitRegistry
    end
    
    subgraph "Plugin System API"
        PluginsRun["Plugins.run"] --> PluginsList["Plugins.list"]
        PluginsList --> CollectBundles["collect_bundles"]
        CollectBundles --> Discovery
        PluginsRun --> PluginsLoad["Plugins.load"]
        PluginsLoad --> LoaderBackend
    end
    
    Discovery --> PluginType
    PluginType --> ValidateUnit
    PluginsLoad --> ValidateUnit
```

**Plugin System Architecture**

The system operates through several key components that handle different aspects of plugin management, from discovery to execution.

Sources: [lib/bap_plugins/bap_plugins.ml:1-431](), [lib/bap_plugins/bap_plugins.mli:1-233]()

## Plugin Types and Structure

BAP supports two distinct types of plugins, each with different packaging and distribution mechanisms.

```mermaid
graph LR
    subgraph "Bundle Plugins"
        BundleFile[".plugin file"] --> BundleStruct["Bundle Structure"]
        BundleStruct --> Manifest["manifest.scm<br/>name, version<br/>requires, provides<br/>main entry point"]
        BundleStruct --> Code["Compiled Code<br/>.cmxs/.cma files"]
        BundleStruct --> Data["Data Files<br/>configurations<br/>signatures"]
        BundleStruct --> Dependencies["Dependencies<br/>bundled libraries"]
    end
    
    subgraph "Package Plugins"
        DunePackage["OPAM Package"] --> DuneSites["Dune Sites<br/>bap.plugins"]
        DuneSites --> MetaFile["META file<br/>requires"]
        DuneSites --> PluginCode["Plugin Files<br/>in site directory"]
    end
    
    subgraph "Plugin Interface"
        PluginT["Plugin.t"] --> Name["name: string"]
        PluginT --> Body["body: Bundle | Package"]
        PluginT --> Loaded["loaded: unit future"]
        PluginT --> Finish["finish: unit promise"]
    end
    
    BundleFile --> PluginT
    DunePackage --> PluginT
```

**Plugin Types and Internal Structure**

Bundle plugins are self-contained archives that include all dependencies, while package plugins leverage the OPAM ecosystem for dependency management.

| Plugin Type | File Format | Dependencies | Distribution |
|-------------|-------------|--------------|--------------|
| Bundle | `.plugin` (zip archive) | Self-contained | Manual installation |
| Package | OPAM package | External via OPAM | Package manager |

Sources: [lib/bap_plugins/bap_plugins.ml:19-31](), [lib/bap_plugins/bap_plugins.ml:53-72]()

## Plugin Discovery and Loading

The plugin system implements a sophisticated discovery and loading mechanism that handles both bundled and package-based plugins.

```mermaid
flowchart TD
    Start["Plugins.run()"] --> CheckLoaded["Future.is_decided loaded?"]
    CheckLoaded -->|Yes| Return["Return []"]
    CheckLoaded -->|No| SetUnsafe["Dynlink.allow_unsafe_modules true"]
    
    SetUnsafe --> CollectPlugins["collect() env provides library"]
    CollectPlugins --> ListPackages["list_packages()"]
    CollectPlugins --> CollectBundles["collect_bundles()"]
    
    ListPackages --> DuneSearch["Search Dune sites<br/>Bap_common.Plugins.paths"]
    DuneSearch --> Deduplicate["deduplicate()<br/>MD5 digest check"]
    
    CollectBundles --> PluginPaths["plugin_paths()"]
    PluginPaths --> EnvPaths["BAP_PLUGIN_PATH"]
    PluginPaths --> SystemPath["Bap_plugins_config.plugindir"]
    PluginPaths --> ReadDir["Sys.readdir<br/>*.plugin files"]
    
    ReadDir --> PluginOfPath["Plugin.of_path"]
    PluginOfPath --> IsSelected["is_selected<br/>check tags & constraints"]
    
    Deduplicate --> FilterExcluded["Filter excluded plugins"]
    IsSelected --> FilterExcluded
    
    FilterExcluded --> LoadLoop["For each plugin"]
    LoadLoop --> PluginLoad["Plugin.load"]
    
    PluginLoad --> TryLoad["try_load"]
    TryLoad --> ValidateProvided["validate_provided"]
    ValidateProvided --> LoadEntries["load_entries"]
    LoadEntries --> LoadMainEntry["load_entry ~main:true"]
    LoadMainEntry --> Fulfill["Promise.fulfill finish"]
    
    Fulfill --> NotifyLoaded["notify `Loaded"]
    NotifyLoaded --> NextPlugin["Next plugin"]
    NextPlugin --> LoadLoop
    NextPlugin --> FulfillFinished["Promise.fulfill finished"]
```

**Plugin Discovery and Loading Flow**

The loading process ensures plugins are discovered from multiple sources, validated for compatibility, and loaded with proper dependency resolution.

Sources: [lib/bap_plugins/bap_plugins.ml:372-388](), [lib/bap_plugins/bap_plugins.ml:196-211](), [lib/bap_plugins/bap_plugins.ml:284-301]()

## Plugin Development Pattern

BAP plugins follow a consistent development pattern using the Extension API for registration and configuration.

```mermaid
graph TB
    subgraph "Plugin Development Structure"
        PluginFile["plugin_main.ml"] --> Includes["open Core_kernel<br/>open Bap.Std<br/>open Bap_main"]
        Includes --> Documentation["let doc = \"...\""]
        Documentation --> Configuration["Extension.Configuration"]
        Configuration --> Parameters["Extension.Command<br/>parameters & flags"]
        Parameters --> Implementation["Implementation<br/>functions"]
        Implementation --> Registration["Extension.declare"]
    end
    
    subgraph "Extension Registration"
        ExtensionDeclare["Extension.declare"] --> DocString["~doc"]
        ExtensionDeclare --> Provides["~provides: features"]
        ExtensionDeclare --> Requires["~requires: features"]
        ExtensionDeclare --> Handler["handler function"]
    end
    
    subgraph "Common Plugin Patterns"
        PassRegistration["Project.register_pass"] --> PassName["pass name"]
        PassRegistration --> PassFunc["pass function"]
        CommandRegistration["Extension.Command.declare"] --> CmdName["command name"]
        CommandRegistration --> CmdArgs["argument specification"]
        CommandRegistration --> CmdHandler["command handler"]
    end
    
    Registration --> ExtensionDeclare
    Handler --> PassRegistration
    Handler --> CommandRegistration
```

**Plugin Development Pattern and Registration**

Most BAP plugins follow this standard pattern for declaring functionality and integrating with the platform.

### Plugin Example Structure

```ocaml
(* Standard plugin structure from disassemble_main.ml *)
let doc = "Plugin documentation..."

(* Configuration parameters *)
let param = Extension.Command.parameter type "name" ~doc:"..."
let flag = Extension.Command.flag "flag-name" ~doc:"..."

(* Implementation *)
let analyze project = (* analysis implementation *)

(* Registration *)
let () = Extension.declare ~doc ~provides:["feature"] @@ fun ctxt ->
  Project.register_pass analyze;
  Ok ()
```

Sources: [plugins/disassemble/disassemble_main.ml:519-539](), [plugins/glibc_runtime/glibc_runtime_main.ml:192-196](), [plugins/patterns/patterns_main.ml:1-109]()

## Core Plugin System Components

The plugin system is implemented through several key modules that handle different aspects of plugin management.

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `Plugin` | [lib/bap_plugins/bap_plugins.ml:11-252]() | Individual plugin management |
| `Plugins` | [lib/bap_plugins/bap_plugins.ml:254-421]() | Batch plugin operations |
| `Units` | [lib/bap_plugins/bap_plugins_units.ml]() | Compilation unit tracking |
| `Package` | [lib/bap_plugins/bap_plugins_package.ml]() | Package plugin support |
| `Loader_backend` | [lib/bap_plugins/bap_plugins_loader_backend.ml]() | Dynamic loading backend |

### Plugin System Events

The plugin system provides an event stream for monitoring plugin loading activities:

```ocaml
type system_event = [
  | `Opening  of string        (* Bundle being opened *)
  | `Loading of t             (* Plugin loading started *)
  | `Linking of string        (* Library being linked *)
  | `Loaded  of t            (* Plugin successfully loaded *)
  | `Errored of string * Error.t  (* Loading failed *)
]
```

Sources: [lib/bap_plugins/bap_plugins.ml:35-41](), [lib/bap_plugins/bap_plugins.ml:44-45]()

## Key Built-in Plugins

BAP includes several essential plugins that provide core functionality and serve as examples for plugin development.

### Disassemble Plugin

The primary command-line interface for BAP, implementing the `disassemble` command.

```mermaid
graph LR
    DisassembleCmd["bap disassemble"] --> Features["Features Used"]
    Features --> Semantics["semantics"]
    Features --> FunctionStarts["function-starts"]
    Features --> Disassembler["disassembler"]
    Features --> Lifter["lifter"]
    Features --> Symbolizer["symbolizer"]
    Features --> Rooter["rooter"]
    Features --> Reconstructor["reconstructor"]
    Features --> Brancher["brancher"]
    Features --> Loader["loader"]
    Features --> ABI["abi"]
```

**Disassemble Plugin Feature Dependencies**

Sources: [plugins/disassemble/disassemble_main.ml:99-110](), [plugins/disassemble/disassemble_main.ml:524-525]()

### Analysis Plugins

| Plugin | Purpose | Key Features |
|--------|---------|--------------|
| `glibc_runtime` | glibc runtime support | Detects `main` and `__libc_start_main` |
| `patterns` | Pattern matching | Applies semantic actions to byte patterns |
| `dependencies` | Dependency analysis | Outputs program dependencies and symbols |

### Plugin Command Integration

Plugins can register commands using the Extension Command API:

```ocaml
Extension.Command.declare "command-name" ~doc ~requires:features args @@
fun arg1 arg2 ctxt ->
  (* command implementation *)
  Ok ()
```

Sources: [plugins/glibc_runtime/glibc_runtime_main.ml:1-197](), [plugins/patterns/patterns_main.ml:1-109](), [plugins/dependencies/dependencies_main.ml:391-406]()

## Plugin Configuration and Environment

The plugin system supports various configuration mechanisms and environment variables for customization.

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `BAP_PLUGIN_PATH` | Additional plugin search paths | None |
| `BAP_DEBUG` | Enable debug mode for plugins | "0" |
| `BAP_BACKLOG` | Maximum number of log files | 99 |

### Plugin Search Paths

1. User-specified library paths
2. `BAP_PLUGIN_PATH` environment variable (colon-separated)
3. System plugin directory (`Bap_plugins_config.plugindir`)
4. Dune sites for package plugins

### Plugin Selection Criteria

Plugins are selected based on:
- **Features**: Plugins providing required features
- **Environment**: Plugins compatible with runtime environment
- **Tags**: Plugin metadata tags matching requirements
- **Constraints**: Plugin constraint satisfaction

Sources: [lib/bap_plugins/bap_plugins.ml:255-277](), [lib/bap_plugins/bap_plugins.ml:94-96](), [lib/bap_plugins/bap_plugins.ml:284-301]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_bundle/bap_bundle.mli](lib/bap_bundle/bap_bundle.mli)
- [lib/bap_main/bap_main_log.ml](lib/bap_main/bap_main_log.ml)
- [lib/bap_plugins/bap_plugins.ml](lib/bap_plugins/bap_plugins.ml)
- [lib/bap_plugins/bap_plugins.mli](lib/bap_plugins/bap_plugins.mli)
- [lib/bap_traces/bap_trace.ml](lib/bap_traces/bap_trace.ml)
- [lib/bap_traces/bap_trace_binprot.ml](lib/bap_traces/bap_trace_binprot.ml)
- [src/bap_mc.ml](src/bap_mc.ml)

</details>



This document covers BAP's extensible plugin system, including plugin types, loading mechanisms, lifecycle management, and the event-driven architecture that enables dynamic code loading. For information about specific built-in plugins, see [Core Plugins](#8.2). For details about integrating external tools as plugins, see [External Tool Integration](#8.3).

## Overview

BAP's plugin architecture provides a flexible mechanism for extending the platform with additional functionality. The system supports two primary plugin types: bundled plugins that include all dependencies, and lightweight package-based plugins that rely on the system's library infrastructure. The plugin system handles automatic dependency resolution, lifecycle management, and provides an event-driven interface for monitoring plugin operations.

## Plugin Types and Structure

The plugin system defines two distinct plugin types, each serving different use cases and deployment scenarios.

### Plugin Type Hierarchy

```mermaid
graph TD
    subgraph "Plugin System Core"
        PLUGIN_T["Plugin.t"]
        PLUGIN_BODY["Plugin.body"]
    end
    
    subgraph "Plugin Types"
        BUNDLE_TYPE["Bundle Plugin"]
        PACKAGE_TYPE["Package Plugin"]
    end
    
    subgraph "Bundle Components"
        BUNDLE_PATH["path: string"]
        BUNDLE_OBJ["bundle: bundle"]
        MANIFEST["Manifest"]
        DEPS["Dependencies"]
    end
    
    subgraph "Package Components"
        PKG_NAME["name: string"]
        META_FILE["META file"]
        FINDLIB["Findlib resolution"]
    end
    
    subgraph "Lifecycle Management"
        LOADED_FUTURE["loaded: unit future"]
        FINISH_PROMISE["finish: unit promise"]
    end
    
    PLUGIN_T --> PLUGIN_BODY
    PLUGIN_BODY --> BUNDLE_TYPE
    PLUGIN_BODY --> PACKAGE_TYPE
    
    BUNDLE_TYPE --> BUNDLE_PATH
    BUNDLE_TYPE --> BUNDLE_OBJ
    BUNDLE_OBJ --> MANIFEST
    BUNDLE_OBJ --> DEPS
    
    PACKAGE_TYPE --> PKG_NAME
    PACKAGE_TYPE --> META_FILE
    META_FILE --> FINDLIB
    
    PLUGIN_T --> LOADED_FUTURE
    PLUGIN_T --> FINISH_PROMISE
```

**Sources**: [lib/bap_plugins/bap_plugins.ml:19-31](), [lib/bap_plugins/bap_plugins.ml:65-76]()

### Bundle Plugins

Bundle plugins are self-contained packages that include all necessary dependencies and resources. They are distributed as `.plugin` files and contain:

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `bundle` | Archive containing code and data | `Bundle {path; bundle}` |
| `manifest` | Metadata describing the plugin | `Bundle.manifest bundle` |
| `dependencies` | Required compilation units | `Manifest.requires m` |
| `main` | Entry point module | `Manifest.main m` |

Bundle plugins support complex dependency graphs and can bundle architecture-specific code.

**Sources**: [lib/bap_plugins/bap_plugins.ml:53-64](), [lib/bap_plugins/bap_plugins.ml:196-211]()

### Package Plugins

Package plugins are lightweight wrappers around OPAM packages that rely on the system's library infrastructure:

```mermaid
graph LR
    subgraph "Package Plugin Flow"
        PKG_NAME["Package Name"]
        FINDLIB_RESOLVE["Package.resolve"]
        META_LOOKUP["META File Lookup"]
        LIB_PATH["Library Path"]
        DYNLINK["Dynlink.load"]
    end
    
    PKG_NAME --> FINDLIB_RESOLVE
    FINDLIB_RESOLVE --> META_LOOKUP
    META_LOOKUP --> LIB_PATH
    LIB_PATH --> DYNLINK
```

**Sources**: [lib/bap_plugins/bap_plugins.ml:69-72](), [lib/bap_plugins/bap_plugins.ml:148-152]()

## Plugin Discovery and Loading Pipeline

The plugin system implements a multi-stage pipeline for discovering, validating, and loading plugins.

### Discovery Mechanism

```mermaid
flowchart TD
    subgraph "Search Paths"
        EXPLICIT["Explicit Library Paths"]
        ENV_VAR["BAP_PLUGIN_PATH"]
        DEFAULT["Default Plugin Directory"]
    end
    
    subgraph "Discovery Process"
        COLLECT["collect_bundles()"]
        FILTER["Feature Filtering"]
        CONSTRAINT["Constraint Checking"]
        DEDUPE["Deduplication"]
    end
    
    subgraph "Plugin Sources"
        BUNDLE_FILES[".plugin Files"]
        PKG_DIRS["Package Directories"]
        DUNE_SITES["Dune Sites"]
    end
    
    subgraph "Selection Criteria"
        PROVIDES["provides: string list"]
        ENV_FEATURES["env: string list"]
        CONSTRAINTS["cons: string list"]
    end
    
    EXPLICIT --> COLLECT
    ENV_VAR --> COLLECT
    DEFAULT --> COLLECT
    
    BUNDLE_FILES --> COLLECT
    PKG_DIRS --> COLLECT
    DUNE_SITES --> COLLECT
    
    COLLECT --> FILTER
    FILTER --> CONSTRAINT
    CONSTRAINT --> DEDUPE
    
    PROVIDES --> FILTER
    ENV_FEATURES --> CONSTRAINT
    CONSTRAINTS --> CONSTRAINT
```

**Sources**: [lib/bap_plugins/bap_plugins.ml:284-302](), [lib/bap_plugins/bap_plugins.ml:313-357]()

### Loading Pipeline

The loading process handles dependency resolution, unit validation, and dynamic linking:

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant P as "Plugin.load"
    participant V as "Validator"
    participant D as "Dependency Resolver"
    participant L as "Dynamic Loader"
    participant U as "Units Registry"
    
    C->>P: load(plugin)
    P->>V: validate_provided()
    V->>U: check unit conflicts
    V-->>P: validation result
    
    P->>D: resolve dependencies
    D->>D: filter missing deps
    D->>L: load_entries()
    L->>U: record loaded units
    L-->>D: load results
    
    P->>L: load_entry(main=true)
    L->>U: validate main unit
    L->>L: Dynlink.loadfile
    L-->>P: load complete
    
    P->>P: Promise.fulfill()
    P-->>C: Ok() | Error()
```

**Sources**: [lib/bap_plugins/bap_plugins.ml:134-153](), [lib/bap_plugins/bap_plugins.ml:164-176](), [lib/bap_plugins/bap_plugins.ml:196-224]()

## Event System and Monitoring

The plugin system provides a comprehensive event stream for monitoring plugin operations and handling errors.

### Event Types and Flow

```mermaid
stateDiagram-v2
    [*] --> Opening: notify(`Opening path)
    Opening --> Loading: Plugin.of_path success
    Opening --> Errored: Plugin.of_path failure
    
    Loading --> Linking: begin dependency resolution
    Linking --> Linking: load_unit for each dependency
    Linking --> Loaded: all units loaded successfully
    Linking --> Errored: dependency load failure
    
    Loaded --> [*]: plugin ready
    Errored --> [*]: plugin failed
    
    note right of Opening: "Opening bundle path"
    note right of Loading: "Loading plugin p"
    note right of Linking: "Linking library lib"
    note right of Loaded: "Loaded plugin p"
    note right of Errored: "Errored (path, error)"
```

### Event Handling Infrastructure

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `system_events` | Event stream | `Stream.create()` |
| `notify` | Event emission | `Signal.send event value` |
| `setup_default_handler` | Error handling | Event backtrace and exit |
| `events_backtrace` | Debug history | Accumulated event log |

**Sources**: [lib/bap_plugins/bap_plugins.ml:35-45](), [lib/bap_plugins/bap_plugins.ml:394-409]()

## Context Management and Isolation

The plugin system provides context isolation to prevent conflicts between plugin environments.

### Context Switching Mechanism

```mermaid
graph TD
    subgraph "Context Management"
        ENTER["enter(plugin)"]
        BUNDLE_CTX["Bundle Context"]
        PKG_CTX["Package Context"]
        RESTORE["Restore Context"]
    end
    
    subgraph "Bundle Context Operations"
        OLD_BUNDLE["old = main_bundle()"]
        SET_BUNDLE["set_main_bundle(bundle)"]
        RESTORE_BUNDLE["set_main_bundle(old)"]
    end
    
    subgraph "Package Context Operations"
        OLD_MANIFEST["old = Manifest.switch()"]
        SET_MANIFEST["Manifest.create(name)"]
        RESTORE_MANIFEST["Manifest.update(old)"]
    end
    
    ENTER --> BUNDLE_CTX
    ENTER --> PKG_CTX
    
    BUNDLE_CTX --> OLD_BUNDLE
    OLD_BUNDLE --> SET_BUNDLE
    SET_BUNDLE --> RESTORE_BUNDLE
    
    PKG_CTX --> OLD_MANIFEST
    OLD_MANIFEST --> SET_MANIFEST
    SET_MANIFEST --> RESTORE_MANIFEST
    
    RESTORE_BUNDLE --> RESTORE
    RESTORE_MANIFEST --> RESTORE
```

**Sources**: [lib/bap_plugins/bap_plugins.ml:179-194]()

## Plugin Registry and Units Tracking

The system maintains registries to prevent duplicate loading and track compilation units.

### Units Registry Architecture

```mermaid
graph TD
    subgraph "Units Module"
        UNITS_INIT["Units.init()"]
        UNITS_RECORD["Units.record()"]
        UNITS_LOOKUP["Units.lookup()"]
        UNITS_HANDLE["Units.handle_error()"]
    end
    
    subgraph "Tracking Categories"
        IN_CORE["`In_core: statically linked"]
        PROVIDED["`Provided_by: plugin main"]
        REQUESTED["`Requested_by: dependency"]
    end
    
    subgraph "Validation Process"
        NAME_CHECK["Unit Name Check"]
        CONFLICT_DET["Conflict Detection"]
        ERROR_GEN["Error Generation"]
    end
    
    UNITS_RECORD --> IN_CORE
    UNITS_RECORD --> PROVIDED
    UNITS_RECORD --> REQUESTED
    
    UNITS_LOOKUP --> NAME_CHECK
    NAME_CHECK --> CONFLICT_DET
    CONFLICT_DET --> ERROR_GEN
```

The registry prevents loading the same compilation unit multiple times, which would corrupt memory due to OCaml runtime limitations.

**Sources**: [lib/bap_plugins/bap_plugins.ml:82-91](), [lib/bap_plugins/bap_plugins.ml:154-167]()

## Integration Points

### Main Entry Points

| Function | Purpose | Usage Pattern |
|----------|---------|---------------|
| `Plugins.run()` | Load all available plugins | Application startup |
| `Plugins.load()` | Load plugins programmatically | Custom plugin management |
| `Plugin.load()` | Load specific plugin | Individual plugin loading |
| `setup_dynamic_loader()` | Configure loader backend | Runtime initialization |

### Configuration and Environment

The plugin system respects several environment variables and configuration options:

- `BAP_PLUGIN_PATH`: Additional plugin search directories
- `BAP_DEBUG`: Enable debug mode for plugin loading
- `BAP_BACKLOG`: Configure log rotation (used by logging integration)

**Sources**: [lib/bap_plugins/bap_plugins.ml:255-257](), [lib/bap_plugins/bap_plugins.ml:94-96](), [lib/bap_plugins/bap_plugins.ml:411-416]()

---

# Page: Core Plugins

# Core Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_primus/bap_primus_lisp_resolve.ml](lib/bap_primus/bap_primus_lisp_resolve.ml)
- [oasis/glibc-runtime](oasis/glibc-runtime)
- [oasis/patterns](oasis/patterns)
- [plugins/dependencies/dependencies_main.ml](plugins/dependencies/dependencies_main.ml)
- [plugins/disassemble/disassemble_main.ml](plugins/disassemble/disassemble_main.ml)
- [plugins/disassemble/disassemble_main_rules.ml](plugins/disassemble/disassemble_main_rules.ml)
- [plugins/glibc_runtime/glibc_runtime_main.ml](plugins/glibc_runtime/glibc_runtime_main.ml)
- [plugins/patterns/patterns_main.ml](plugins/patterns/patterns_main.ml)
- [plugins/patterns/semantics/pattern-actions.lisp](plugins/patterns/semantics/pattern-actions.lisp)
- [tools/release.sh](tools/release.sh)

</details>



This document covers BAP's essential built-in plugins that provide fundamental analysis capabilities including disassembly, runtime support, pattern matching, and dependency analysis. These plugins form the foundation of BAP's analysis pipeline and are automatically available in any BAP installation.

For information about the plugin system architecture and loading mechanisms, see [Plugin Architecture](#8.1). For external tool integrations, see [External Tool Integration](#8.3).

## Purpose and Architecture

Core plugins in BAP are essential analysis components that extend the base framework with specialized functionality. Unlike external plugins, core plugins are built-in and provide fundamental capabilities that other analyses depend on.

```mermaid
graph TD
    subgraph "Core Plugin Categories"
        DIS["Disassembly & Analysis<br/>(disassemble_main.ml)"]
        RUNTIME["Runtime Support<br/>(glibc_runtime_main.ml)"]
        PATTERNS["Pattern Recognition<br/>(patterns_main.ml)"]
        DEPS["Dependency Analysis<br/>(dependencies_main.ml)"]
    end
    
    subgraph "BAP Framework"
        PROJECT["Project Management"]
        KB["Knowledge Base"]
        PRIMUS["Primus Framework"]
    end
    
    subgraph "Plugin Infrastructure"
        LOADER["Plugin Loader"]
        PASSES["Pass System"]
        COMMANDS["Command System"]
    end
    
    DIS --> PROJECT
    DIS --> PASSES
    DIS --> COMMANDS
    
    RUNTIME --> PROJECT
    RUNTIME --> KB
    
    PATTERNS --> PRIMUS
    PATTERNS --> KB
    
    DEPS --> PROJECT
    
    LOADER --> DIS
    LOADER --> RUNTIME
    LOADER --> PATTERNS
    LOADER --> DEPS
```

**Sources**: [plugins/disassemble/disassemble_main.ml:1-694](), [plugins/glibc_runtime/glibc_runtime_main.ml:1-197](), [plugins/patterns/patterns_main.ml:1-1100](), [plugins/dependencies/dependencies_main.ml:1-407]()

## Plugin Registration and Lifecycle

Core plugins integrate with BAP through the `Extension.declare` mechanism, registering commands, passes, and analysis capabilities.

```mermaid
graph LR
    subgraph "Plugin Declaration"
        DECLARE["Extension.declare"]
        PROVIDES["provides: features"]
        REQUIRES["requires: dependencies"]
    end
    
    subgraph "Registration Types"
        COMMAND["Command Registration<br/>Extension.Command.declare"]
        PASS["Pass Registration<br/>Project.register_pass"]
        RULES["KB Rules<br/>KB.Rule.declare"]
    end
    
    subgraph "Framework Integration"
        CMDLINE["Command Line Interface"]
        PIPELINE["Analysis Pipeline"]
        KNOWLEDGE["Knowledge Base"]
    end
    
    DECLARE --> PROVIDES
    DECLARE --> REQUIRES
    
    PROVIDES --> COMMAND
    PROVIDES --> PASS  
    PROVIDES --> RULES
    
    COMMAND --> CMDLINE
    PASS --> PIPELINE
    RULES --> KNOWLEDGE
```

**Sources**: [plugins/disassemble/disassemble_main.ml:690-694](), [plugins/glibc_runtime/glibc_runtime_main.ml:192-196](), [plugins/patterns/patterns_main.ml:1390-1400]()

## Disassemble Plugin

The disassemble plugin is BAP's primary analysis command, providing the default `bap dis` functionality for binary disassembly and analysis.

### Command Structure

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Command Declaration | `Extension.Command.declare "disassemble"` | Registers main analysis command |
| Pass Management | `run_passes` function | Executes analysis passes in order |
| Output Handling | `Dump_formats` module | Supports multiple output formats |
| Knowledge Caching | `knowledge_cache()` | Caches analysis results |

### Key Features

The plugin implements a comprehensive analysis pipeline:

```mermaid
flowchart TD
    INPUT["Binary Input<br/>(validate_input)"]
    KNOWLEDGE["Knowledge Loading<br/>(load_knowledge)"]
    PROJECT["Project Creation<br/>(Project.create)"]
    
    subgraph "Pass Execution"
        AUTORUNS["Autorun Passes<br/>(Project.passes())"]
        EXPLICIT["Explicit Passes<br/>(validate_passes)"]
    end
    
    subgraph "Output Generation"
        FORMATS["Format Parsing<br/>(Dump_formats.parse)"]
        DUMP["Result Dumping<br/>(Project.Io.save)"]
    end
    
    CACHE["Knowledge Caching<br/>(store_knowledge_in_cache)"]
    
    INPUT --> KNOWLEDGE
    KNOWLEDGE --> PROJECT
    PROJECT --> AUTORUNS
    AUTORUNS --> EXPLICIT
    EXPLICIT --> FORMATS
    FORMATS --> DUMP
    DUMP --> CACHE
```

**Sources**: [plugins/disassemble/disassemble_main.ml:285-299](), [plugins/disassemble/disassemble_main.ml:519-538](), [plugins/disassemble/disassemble_main.ml:435-458]()

### Pass Management System

The disassemble plugin manages analysis passes through a structured execution system:

- **Autorun Passes**: Automatically executed passes flagged with `autorun:true`
- **Explicit Passes**: User-specified passes via `--pass` option
- **Dependency Resolution**: Automatic resolution of pass dependencies
- **Error Handling**: Comprehensive error reporting for pass failures

**Sources**: [plugins/disassemble/disassemble_main.ml:235-242](), [plugins/disassemble/disassemble_main.ml:285-299](), [plugins/disassemble/disassemble_main.ml:415-424]()

## GLIBC Runtime Plugin

The GLIBC runtime plugin provides specialized support for binaries using the GNU C Library runtime, particularly for identifying and handling `main` and `__libc_start_main` functions.

### Detection and Analysis

```mermaid
graph TD
    subgraph "Detection Phase"
        DETECT["references_glib_start_main<br/>(Ogre query)"]
        OVERRIDE["enable flag<br/>(Configuration.flag)"]
    end
    
    subgraph "Analysis Phase"
        FIND_MAIN["detect_main_address<br/>(analyze call patterns)"]
        FIND_LIBC["find_libc_start_main<br/>(locate start function)"]
    end
    
    subgraph "Fixup Phase"
        RENAME_MAIN["rename_main<br/>(apply ABI info)"]
        INSERT_CALL["insert_call<br/>(create function stub)"]
        ALIASES["refine_glibc_internal_aliases<br/>(KB rules)"]
    end
    
    DETECT --> FIND_MAIN
    OVERRIDE --> FIND_MAIN
    FIND_MAIN --> RENAME_MAIN
    FIND_LIBC --> INSERT_CALL
    ALIASES --> RENAME_MAIN
```

**Sources**: [plugins/glibc_runtime/glibc_runtime_main.ml:20-33](), [plugins/glibc_runtime/glibc_runtime_main.ml:83-97](), [plugins/glibc_runtime/glibc_runtime_main.ml:169-191]()

### Function Detection Logic

The plugin implements sophisticated heuristics for identifying runtime functions:

| Function | Detection Method | Implementation |
|----------|-----------------|----------------|
| `__libc_start_main` | External reference analysis | `references_glib_start_main` |
| `main` | Address analysis from start calls | `detect_main_address` |
| GLIBC internals | Prefix pattern matching | `is_glibc_internal` |

**Sources**: [plugins/glibc_runtime/glibc_runtime_main.ml:70-82](), [plugins/glibc_runtime/glibc_runtime_main.ml:107-118](), [plugins/glibc_runtime/glibc_runtime_main.ml:166-168]()

## Patterns Plugin

The patterns plugin implements a sophisticated pattern matching system for identifying code structures, function starts, and instruction encodings using XML-defined patterns.

### Pattern Architecture

```mermaid
graph TB
    subgraph "Pattern Definition"
        XML["XML Pattern Files<br/>(patternconstraints.xml)"]
        GRAMMAR["Grammar Parser<br/>(Parser combinator)"]
        PATTERNS["Pattern Objects<br/>(Pattern.t)"]
    end
    
    subgraph "Target Matching"
        TARGET["Target Specification<br/>(Target.t)"]
        RULES["Pattern Rules<br/>(Rules.t)"]
        CASES["Match Cases<br/>(case list)"]
    end
    
    subgraph "Action System"
        ACTIONS["Action Definitions<br/>(Action.t)"]
        LISP["Primus Lisp Integration<br/>(bap:patterns-action)"]
        BUILTIN["Builtin Actions<br/>(functionstart, setcontext)"]
    end
    
    XML --> GRAMMAR
    GRAMMAR --> PATTERNS
    PATTERNS --> RULES
    TARGET --> RULES
    RULES --> CASES
    ACTIONS --> LISP
    ACTIONS --> BUILTIN
```

**Sources**: [plugins/patterns/patterns_main.ml:909-986](), [plugins/patterns/patterns_main.ml:988-1053](), [plugins/patterns/patterns_main.ml:558-658]()

### Pattern Language Components

The plugin implements a complete pattern matching language:

| Component | Type | Purpose |
|-----------|------|---------|
| Ditted Patterns | `Pattern.t` | Binary/hex patterns with wildcards |
| Target Specifications | `Target.t` | Architecture/endianness matching |
| Action Definitions | `Action.t` | Semantic actions on matches |
| Rule Engine | `Rules.t` | Pattern matching execution |

### Primus Integration

The patterns plugin deeply integrates with the Primus microexecution framework:

```mermaid
graph LR
    subgraph "Pattern Matching"
        MATCH["Pattern Match<br/>(matches function)"]
        ADDR["Match Address<br/>(location)"]
    end
    
    subgraph "Primus Integration"
        SIGNAL["bap:patterns-action<br/>(Primus signal)"]
        ATTRS["patterns-attribute<br/>(accessor function)"]
        LISP["Primus Lisp Context<br/>(semantic actions)"]
    end
    
    subgraph "Knowledge Base"
        KB_RULE["KB Rules<br/>(pattern registration)"]
        KB_FACTS["KB Facts<br/>(pattern results)"]
    end
    
    MATCH --> SIGNAL
    ADDR --> SIGNAL
    SIGNAL --> ATTRS
    ATTRS --> LISP
    LISP --> KB_RULE
    KB_RULE --> KB_FACTS
```

**Sources**: [plugins/patterns/patterns_main.ml:615-651](), [plugins/patterns/patterns_main.ml:1293-1389](), [plugins/patterns/semantics/pattern-actions.lisp:1-8]()

## Dependencies Plugin

The dependencies plugin analyzes binary dependencies including imported/exported symbols and required libraries, with support for recursive analysis.

### Analysis Pipeline

```mermaid
flowchart TD
    subgraph "Input Processing"
        INPUT["Binary Input<br/>(validate paths)"]
        CACHE["Dependency Cache<br/>(Data.Cache)"]
        LDCONFIG["System Library Cache<br/>(Ldconfig.load)"]
    end
    
    subgraph "Analysis Core"
        SPEC["Ogre Specification<br/>(Spec.query)"]
        IMPORTS["Import Analysis<br/>(external_reference)"] 
        EXPORTS["Export Analysis<br/>(named_symbol)"]
        LIBS["Library Analysis<br/>(require table)"]
    end
    
    subgraph "Output Generation"
        FORMATS["Multiple Formats<br/>(YAML, JSON, SEXP, Graph)"]
        RECURSIVE["Recursive Analysis<br/>(closure function)"]
    end
    
    INPUT --> CACHE
    CACHE --> SPEC
    LDCONFIG --> SPEC
    SPEC --> IMPORTS
    SPEC --> EXPORTS
    SPEC --> LIBS
    IMPORTS --> FORMATS
    EXPORTS --> FORMATS
    LIBS --> RECURSIVE
    RECURSIVE --> FORMATS
```

**Sources**: [plugins/dependencies/dependencies_main.ml:106-142](), [plugins/dependencies/dependencies_main.ml:300-322](), [plugins/dependencies/dependencies_main.ml:375-387]()

### Dependency Information Structure

The plugin captures comprehensive dependency information:

| Field | Type | Source |
|-------|------|--------|
| `imports` | `Set.M(String).t` | External references with zero addresses |
| `exports` | `Set.M(String).t` | Named symbols with non-zero addresses |  
| `libraries` | `string list` | Required library dependencies |
| `name` | `string` | Binary basename |

### Output Format Support

The plugin provides multiple output formats for different use cases:

- **YAML**: Human-readable format for manual inspection
- **JSON**: Machine-readable format for tooling integration
- **SEXP**: Lisp-style format for programmatic processing
- **Graph**: DOT format for dependency visualization

**Sources**: [plugins/dependencies/dependencies_main.ml:270-291](), [plugins/dependencies/dependencies_main.ml:253-268](), [plugins/dependencies/dependencies_main.ml:247-251](), [plugins/dependencies/dependencies_main.ml:333-336]()

---

# Page: External Tool Integration

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.run_travis_tests.sh](.run_travis_tests.sh)
- [lib/bap_ida/bap_ida.ml](lib/bap_ida/bap_ida.ml)
- [lib/bap_ida/bap_ida.mli](lib/bap_ida/bap_ida.mli)
- [lib/bap_llvm/llvm_coff_loader.hpp](lib/bap_llvm/llvm_coff_loader.hpp)
- [lib/bap_llvm/llvm_disasm.cpp](lib/bap_llvm/llvm_disasm.cpp)
- [lib/bap_llvm/llvm_elf_loader.hpp](lib/bap_llvm/llvm_elf_loader.hpp)
- [lib/bap_llvm/llvm_loader.hpp](lib/bap_llvm/llvm_loader.hpp)
- [lib/bap_llvm/llvm_macho_loader.hpp](lib/bap_llvm/llvm_macho_loader.hpp)
- [lib/bap_llvm/llvm_primitives.cpp](lib/bap_llvm/llvm_primitives.cpp)
- [lib/bap_llvm/llvm_primitives.hpp](lib/bap_llvm/llvm_primitives.hpp)
- [oasis/ida](oasis/ida)
- [oasis/ida.files.ab.in](oasis/ida.files.ab.in)
- [oasis/llvm.setup.ml.in](oasis/llvm.setup.ml.in)
- [oasis/radare2](oasis/radare2)
- [plugins/ida/bap_ida_config.ml.ab](plugins/ida/bap_ida_config.ml.ab)
- [plugins/ida/bap_ida_info.ml](plugins/ida/bap_ida_info.ml)
- [plugins/ida/bap_ida_info.mli](plugins/ida/bap_ida_info.mli)
- [plugins/ida/bap_ida_service.ml](plugins/ida/bap_ida_service.ml)
- [plugins/ida/bap_ida_service.mli](plugins/ida/bap_ida_service.mli)
- [plugins/ida/ida_main.ml](plugins/ida/ida_main.ml)
- [plugins/radare2/radare2_main.ml](plugins/radare2/radare2_main.ml)
- [plugins/x86/x86_mov_offset.ml](plugins/x86/x86_mov_offset.ml)

</details>



This document covers how BAP integrates with external binary analysis tools to provide enhanced capabilities for disassembly, symbol extraction, and binary loading. BAP's architecture allows it to leverage specialized tools like LLVM's Machine Code framework, IDA Pro, and Radare2 to augment its core analysis capabilities.

For information about BAP's general plugin architecture, see [Plugin Architecture](#8.1). For details about BAP's built-in analysis plugins, see [Core Plugins](#8.2).

## Integration Architecture Overview

BAP's external tool integration operates through a service-oriented architecture where external tools provide specialized capabilities through well-defined interfaces:

```mermaid
graph TB
    subgraph "BAP Core"
        PROJECT["Project.t"]
        KB["Knowledge Base"]
        SYMBOLIZER["Symbolizer Service"]
        ROOTER["Rooter Service"]
        BRANCHER["Brancher Service"]
        LOADER["Image Loader Service"]
    end
    
    subgraph "LLVM Integration"
        LLVM_DISASM["llvm_disassembler"]
        LLVM_LOADER["llvm_loader"]
        LLVM_FACTORY["create_llvm_disassembler"]
        LLVM_INIT["initialize_llvm()"]
    end
    
    subgraph "IDA Pro Integration"
        IDA_SERVICE["Ida.Service.t"]
        IDA_COMMAND["Command.t"]
        IDA_MAIN["ida_main.ml"]
        IDA_SYMBOLIZER["ida_symbolizer"]
    end
    
    subgraph "Radare2 Integration"
        R2_MAIN["radare2_main.ml"]
        R2_AGENT["radare2-symbolizer"]
        R2_EXTRACT["extract_symbols"]
    end
    
    subgraph "External Binaries"
        LLVM_CONFIG["llvm-config"]
        IDA_BINARY["ida/idal/idat"]
        R2_BINARY["radare2"]
    end
    
    PROJECT --> SYMBOLIZER
    PROJECT --> ROOTER  
    PROJECT --> LOADER
    KB --> SYMBOLIZER
    
    LLVM_DISASM --> LOADER
    LLVM_LOADER --> PROJECT
    LLVM_FACTORY --> LLVM_DISASM
    LLVM_INIT --> LLVM_FACTORY
    
    IDA_SERVICE --> SYMBOLIZER
    IDA_SERVICE --> ROOTER
    IDA_SERVICE --> BRANCHER
    IDA_COMMAND --> IDA_SERVICE
    IDA_MAIN --> IDA_SYMBOLIZER
    
    R2_MAIN --> SYMBOLIZER
    R2_AGENT --> R2_MAIN
    R2_EXTRACT --> R2_AGENT
    
    LLVM_CONFIG --> LLVM_INIT
    IDA_BINARY --> IDA_SERVICE
    R2_BINARY --> R2_EXTRACT
```

**Sources:** [lib/bap_llvm/llvm_disasm.cpp:1-697](), [plugins/ida/ida_main.ml:1-313](), [plugins/radare2/radare2_main.ml:1-132](), [lib/bap_ida/bap_ida.ml:1-59]()

## LLVM Integration

BAP's LLVM integration provides low-level disassembly capabilities and binary format loading through LLVM's Machine Code (MC) framework:

```mermaid
graph TB
    subgraph "LLVM C++ Backend"
        INITIALIZE["initialize_llvm()"]
        DISASM_CLASS["llvm_disassembler"]
        FACTORY["create_llvm_disassembler"]
        MEMORY_OBJ["MemoryObject"]
        REVERSE_MEM["ReversingMemoryObject"]
    end
    
    subgraph "Binary Format Loaders"
        ELF_LOADER["elf_loader::load()"]
        COFF_LOADER["coff_loader::load()"]
        MACHO_LOADER["macho_loader::load()"]
        LOADER_MAIN["loader::load()"]
    end
    
    subgraph "LLVM MC Framework"
        MC_DISASM["MCDisassembler"]
        MC_INST["MCInst"]
        MC_CONTEXT["MCContext"]
        MC_TARGET["Target"]
        MC_PRINTER["MCInstPrinter"]
    end
    
    subgraph "BAP Interface"
        DISASM_INTERFACE["disassembler_interface"]
        REGISTER_DISASM["register_disassembler()"]
        BAP_DISASM["bap_disasm"]
    end
    
    INITIALIZE --> MC_DISASM
    INITIALIZE --> MC_TARGET
    FACTORY --> DISASM_CLASS
    DISASM_CLASS --> MC_DISASM
    DISASM_CLASS --> MC_INST
    DISASM_CLASS --> MC_CONTEXT
    DISASM_CLASS --> MC_PRINTER
    DISASM_CLASS --> MEMORY_OBJ
    MEMORY_OBJ --> REVERSE_MEM
    
    ELF_LOADER --> LOADER_MAIN
    COFF_LOADER --> LOADER_MAIN
    MACHO_LOADER --> LOADER_MAIN
    
    DISASM_CLASS --> DISASM_INTERFACE
    FACTORY --> REGISTER_DISASM
    REGISTER_DISASM --> BAP_DISASM
    LOADER_MAIN --> BAP_DISASM
```

### LLVM Disassembler Implementation

The core LLVM disassembler is implemented in the `llvm_disassembler` class [lib/bap_llvm/llvm_disasm.cpp:193-626](), which provides:

- **Architecture Support**: Handles different CPU architectures through LLVM's target system
- **Memory Management**: Uses specialized memory objects for different endianness configurations
- **Instruction Decoding**: Converts machine code to `MCInst` objects and textual assembly

Key methods include:
- `create()` [lib/bap_llvm/llvm_disasm.cpp:212-360](): Factory method for creating disassembler instances
- `step()` [lib/bap_llvm/llvm_disasm.cpp:385-445](): Advances to the next instruction
- `satisfies()` [lib/bap_llvm/llvm_disasm.cpp:468-491](): Checks instruction properties

### Binary Format Loading

BAP supports multiple binary formats through dedicated loaders:

| Format | Loader Module | Key Functions |
|--------|---------------|---------------|
| ELF | `elf_loader` | `load()`, `emit_symbols()`, `emit_relocations()` |
| COFF/PE | `coff_loader` | `load()`, `emit_exported_symbols()`, `emit_sections()` |
| Mach-O | `macho_loader` | `load()`, `emit_symbols()`, `emit_libraries()` |

Each loader extracts format-specific information and converts it to BAP's unified representation using the `ogre_doc` format [lib/bap_llvm/llvm_loader.hpp:11-39]().

**Sources:** [lib/bap_llvm/llvm_disasm.cpp:1-697](), [lib/bap_llvm/llvm_elf_loader.hpp:1-284](), [lib/bap_llvm/llvm_coff_loader.hpp:1-377](), [lib/bap_llvm/llvm_macho_loader.hpp:1-497](), [lib/bap_llvm/llvm_loader.hpp:1-156]()

## IDA Pro Integration

BAP's IDA Pro integration enables leveraging IDA's advanced analysis capabilities through a command-based interface:

```mermaid
graph TB
    subgraph "IDA Plugin Architecture"
        IDA_MAIN["ida_main.ml"]
        IDA_SERVICE["Bap_ida_service"]
        IDA_INFO["Bap_ida_info"]
        IDA_CONFIG["Bap_ida_config"]
    end
    
    subgraph "Service Interface"
        SERVICE_T["Service.t"]
        COMMAND_T["Command.t"]
        IDA_T["Ida.t"]
        CREATOR["creator function"]
    end
    
    subgraph "Analysis Services"
        SYMBOLIZER_SVC["Symbolizer Service"]
        ROOTER_SVC["Rooter Service"]  
        BRANCHER_SVC["Brancher Service"]
        LOADER_SVC["Loader Service"]
    end
    
    subgraph "IDA Execution"
        CREATE_IDA["create()"]
        EXEC_CMD["exec()"]
        WITH_FILE["with_file()"]
        CLEANUP["close()"]
    end
    
    subgraph "IDA Commands"
        GET_SYMBOLS["get_symbols"]
        LOAD_IMAGE["load_image"]
        LOAD_BRANCHER["load_brancher_info"]
        PYTHON_SCRIPT["Python Scripts"]
    end
    
    subgraph "External IDA"
        IDA_BINARY["ida/idal/idat64"]
        IDA_DATABASE["IDB Files"]
        PYTHON_API["IDA Python API"]
    end
    
    IDA_MAIN --> SERVICE_T
    IDA_MAIN --> SYMBOLIZER_SVC
    IDA_MAIN --> ROOTER_SVC
    IDA_MAIN --> BRANCHER_SVC
    IDA_MAIN --> LOADER_SVC
    
    SERVICE_T --> IDA_T
    SERVICE_T --> COMMAND_T
    CREATOR --> SERVICE_T
    
    IDA_SERVICE --> CREATE_IDA
    IDA_SERVICE --> EXEC_CMD
    IDA_SERVICE --> WITH_FILE
    IDA_SERVICE --> CLEANUP
    
    GET_SYMBOLS --> COMMAND_T
    LOAD_IMAGE --> COMMAND_T
    LOAD_BRANCHER --> COMMAND_T
    PYTHON_SCRIPT --> COMMAND_T
    
    EXEC_CMD --> IDA_BINARY
    IDA_BINARY --> IDA_DATABASE
    IDA_BINARY --> PYTHON_API
    PYTHON_API --> PYTHON_SCRIPT
    
    IDA_INFO --> IDA_SERVICE
    IDA_CONFIG --> IDA_INFO
```

### IDA Service Architecture

The IDA integration is built around a service model defined in [lib/bap_ida/bap_ida.ml:16-32]():

```ocaml
type t = {
  exec : 'a. 'a command -> 'a;
  close : unit -> unit
}
```

The service executes IDA commands and manages the IDA instance lifecycle. Commands are polymorphic and defined as [lib/bap_ida/bap_ida.ml:3-12]():

```ocaml
type 'a t = {
  script  : string;
  parser : string -> 'a;
  language : [`python | `idc ]
}
```

### IDA Analysis Services

The IDA plugin provides multiple analysis services to BAP:

1. **Symbol Extraction** [plugins/ida/ida_main.ml:36-44](): Extracts function symbols and names
2. **Root Function Detection** [plugins/ida/ida_main.ml:16-37](): Identifies function entry points
3. **Branch Analysis** [plugins/ida/ida_main.ml:209-225](): Provides control flow information
4. **Binary Loading** [plugins/ida/ida_main.ml:126-152](): Loads and parses binary structure

Each service caches results using BAP's data cache system [plugins/ida/ida_main.ml:46-55]() to avoid repeated IDA invocations.

**Sources:** [lib/bap_ida/bap_ida.ml:1-59](), [plugins/ida/ida_main.ml:1-313](), [plugins/ida/bap_ida_service.ml:1-187](), [plugins/ida/bap_ida_info.ml:1-199]()

## Radare2 Integration

BAP's Radare2 integration provides an alternative symbolization backend through Radare2's JSON API:

```mermaid
graph TB
    subgraph "Radare2 Plugin"
        R2_MAIN["radare2_main.ml"]
        R2_AGENT["radare2-symbolizer"]
        EXTRACT_SYMBOLS["extract_symbols()"]
        PARSE_JSON["parse()"]
    end
    
    subgraph "Symbol Processing"
        STRIP_FUNC["strip()"]
        TO_ZARITH["to_zarith()"]
        ADDR_CONVERT["Address Conversion"]
        RELATION["Bap_relation"]
    end
    
    subgraph "Knowledge Base Integration"
        PROMISE_PROPERTY["promise_property()"]
        LABEL_TARGET["Theory.Label.target"]
        LABEL_ADDR["Theory.Label.addr"]
        IS_SUBROUTINE["Theory.Label.is_subroutine"]
    end
    
    subgraph "External Radare2"
        R2_BINARY["radare2"]
        R2_COMMAND["radare2 -2 -q -c isj"]
        JSON_OUTPUT["JSON Symbol Data"]
    end
    
    R2_MAIN --> R2_AGENT
    R2_MAIN --> EXTRACT_SYMBOLS
    EXTRACT_SYMBOLS --> R2_COMMAND
    R2_COMMAND --> R2_BINARY
    R2_BINARY --> JSON_OUTPUT
    JSON_OUTPUT --> PARSE_JSON
    
    PARSE_JSON --> STRIP_FUNC
    PARSE_JSON --> TO_ZARITH
    STRIP_FUNC --> ADDR_CONVERT
    TO_ZARITH --> ADDR_CONVERT
    ADDR_CONVERT --> RELATION
    
    R2_AGENT --> PROMISE_PROPERTY
    PROMISE_PROPERTY --> LABEL_TARGET
    PROMISE_PROPERTY --> LABEL_ADDR
    PROMISE_PROPERTY --> IS_SUBROUTINE
```

### Radare2 Symbol Extraction

The Radare2 integration extracts symbols by executing `radare2 -2 -q -c isj` [plugins/radare2/radare2_main.ml:59]() and parsing the JSON output. The extraction process:

1. **Command Execution** [plugins/radare2/radare2_main.ml:58-76](): Runs Radare2 with JSON symbol export
2. **JSON Parsing** [plugins/radare2/radare2_main.ml:51-56](): Converts JSON to OCaml data structures  
3. **Symbol Filtering** [plugins/radare2/radare2_main.ml:39-43](): Removes import stubs and function prefixes
4. **Address Conversion** [plugins/radare2/radare2_main.ml:45-49](): Converts addresses to BAP's integer representation

### Knowledge Base Integration

The Radare2 plugin integrates with BAP's Knowledge Base system [plugins/radare2/radare2_main.ml:16-37]() to provide function identification. It promises the `Theory.Label.is_subroutine` property based on symbols extracted from Radare2, excluding ARM targets which have specific handling requirements.

**Sources:** [plugins/radare2/radare2_main.ml:1-132]()

## Configuration and Build Integration

BAP's external tool integration requires proper configuration and build setup:

### LLVM Configuration

LLVM integration is configured through [oasis/llvm.setup.ml.in:1-125]() which:
- Detects LLVM version and components [oasis/llvm.setup.ml.in:54-66]()
- Configures build flags and linking [oasis/llvm.setup.ml.in:28-38]()
- Handles multiple LLVM versions and platforms [oasis/llvm.setup.ml.in:76-87]()

### IDA Configuration

IDA integration is configured through [oasis/ida:1-28]() and requires:
- IDA Pro installation detection [plugins/ida/bap_ida_info.ml:115-139]()
- Python plugin installation [plugins/ida/bap_ida_info.ml:71-73]()
- Platform-specific binary selection [plugins/ida/bap_ida_info.ml:159-191]()

### Build Flags and Dependencies

External tool integration is controlled by build flags:

| Tool | Flag | Library | Dependencies |
|------|------|---------|--------------|
| LLVM | Built-in | `bap_llvm` | `llvm-dev`, `llvm-config` |
| IDA | `ida` | `bap_ida` | `fileutils`, `re.posix` |
| Radare2 | `radare2` | `radare2_plugin` | `yojson`, `zarith` |

**Sources:** [oasis/llvm.setup.ml.in:1-125](), [oasis/ida:1-28](), [oasis/radare2:1-17](), [plugins/ida/bap_ida_info.ml:1-199]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-ghidra/action.yml](.github/actions/install-ghidra/action.yml)
- [.github/workflows/full.yml](.github/workflows/full.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/oasis.yml](.github/workflows/oasis.yml)
- [.github/workflows/opam.yml](.github/workflows/opam.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/weekly-regress.yml](.github/workflows/weekly-regress.yml)
- [Makefile](Makefile)
- [bap-llvm.opam](bap-llvm.opam)
- [bap-primus-symbolic-executor.opam](bap-primus-symbolic-executor.opam)
- [lib/bap_core_theory/bap_core_theory_pass.ml](lib/bap_core_theory/bap_core_theory_pass.ml)
- [lib/bap_types/bap_bil.ml](lib/bap_types/bap_bil.ml)
- [lib/bap_types/bap_exp.ml](lib/bap_types/bap_exp.ml)
- [lib/bap_types/bap_exp.mli](lib/bap_types/bap_exp.mli)
- [lib/bap_types/bap_helpers.ml](lib/bap_types/bap_helpers.ml)
- [lib/bap_types/bap_helpers.mli](lib/bap_types/bap_helpers.mli)
- [lib/bap_types/bap_size.ml](lib/bap_types/bap_size.ml)
- [plugins/bil/bil_semantics.ml](plugins/bil/bil_semantics.ml)
- [tools/install-ghidra.sh](tools/install-ghidra.sh)

</details>



This document covers BAP's development infrastructure, continuous integration, and continuous deployment processes. It explains the build systems, testing frameworks, CI/CD pipelines, and release workflows that support BAP development.

For information about the plugin system and extensibility, see [Plugin System](#8). For details about the build system configuration, see [Build System Deep Dive](#9.1).

## Build System Architecture

BAP supports multiple build systems to accommodate different development workflows and packaging requirements. The primary systems are Dune (modern) and OASIS (legacy), with a traditional Makefile providing high-level coordination.

```mermaid
graph TB
    subgraph "Build System Coordination"
        MAKEFILE["Makefile"]
        CONFIGURE["tools/configure.ml"]
        SETUP["setup.exe"]
    end
    
    subgraph "Modern Stack"
        DUNE["Dune Build System"]
        DUNE_PROJECT["dune-project"]
        OPAM_FILES["*.opam files"]
    end
    
    subgraph "Legacy Stack"
        OASIS["OASIS Build System"]
        OASIS_FILE["_oasis"]
        SETUP_ML["setup.ml"]
    end
    
    subgraph "External Dependencies"
        LLVM_CONFIG["conf-bap-llvm"]
        GHIDRA_INSTALL["tools/install-ghidra.sh"]
        GHIDRA_ACTION[".github/actions/install-ghidra"]
    end
    
    MAKEFILE --> SETUP
    MAKEFILE --> DUNE
    CONFIGURE --> LLVM_CONFIG
    DUNE --> DUNE_PROJECT
    DUNE_PROJECT --> OPAM_FILES
    OASIS --> OASIS_FILE
    OASIS_FILE --> SETUP_ML
    SETUP_ML --> SETUP
    GHIDRA_INSTALL --> GHIDRA_ACTION
```

**Build System Coordination**
The [Makefile:1-70]() serves as the primary entry point, coordinating between different build systems and providing common targets like `build`, `install`, `test`, and `check`.

Sources: Makefile, tools/configure.ml

## CI/CD Pipeline Overview

BAP's CI/CD infrastructure uses GitHub Actions with multiple workflows targeting different scenarios and environments. Each workflow serves a specific purpose in the development and release cycle.

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to Repository"]
        PR["Pull Request"]
        SCHEDULE_NIGHTLY["Nightly Schedule"]
        SCHEDULE_WEEKLY["Weekly Schedule"]
        MANUAL["Manual Dispatch"]
    end
    
    subgraph "Core Workflows"
        MAIN[".github/workflows/main.yml"]
        FULL[".github/workflows/full.yml"]
        OPAM[".github/workflows/opam.yml"]
        OASIS[".github/workflows/oasis.yml"]
    end
    
    subgraph "Scheduled Workflows"
        NIGHTLY[".github/workflows/nightly.yml"]
        WEEKLY[".github/workflows/weekly-regress.yml"]
        RELEASE[".github/workflows/release.yml"]
    end
    
    subgraph "Test Matrix"
        OCAML_VERSIONS["OCaml 4.08.x, 4.14.x"]
        OS_MATRIX["ubuntu-latest, macos-latest"]
        PACKAGE_SETS["Main packages, Full packages"]
    end
    
    PUSH --> MAIN
    PUSH --> OPAM
    PR --> MAIN
    PR --> FULL
    PR --> OASIS
    SCHEDULE_NIGHTLY --> NIGHTLY
    SCHEDULE_WEEKLY --> WEEKLY
    MANUAL --> RELEASE
    
    MAIN --> OCAML_VERSIONS
    FULL --> PACKAGE_SETS
    NIGHTLY --> OS_MATRIX
```

**Workflow Specialization**
- `main.yml`: Core package testing on multiple OCaml versions
- `full.yml`: Complete package suite including `bap-extra`
- `opam.yml`: Installation testing via OPAM
- `oasis.yml`: Legacy OASIS build system validation
- `nightly.yml`: Comprehensive daily testing
- `weekly-regress.yml`: Regression testing with latest release

Sources: .github/workflows/main.yml, .github/workflows/full.yml, .github/workflows/opam.yml, .github/workflows/oasis.yml, .github/workflows/nightly.yml, .github/workflows/weekly-regress.yml

## Testing Infrastructure

The testing framework combines unit tests, functional tests, and integration tests with external tool validation.

```mermaid
graph TB
    subgraph "Test Execution"
        MAKE_CHECK["make check"]
        DUNE_TEST["dune test"]
        FUNCTIONAL_TESTS["Functional Tests"]
    end
    
    subgraph "Test Dependencies"
        DEJAGNU["dejagnu"]
        TESTSUITE_REPO["bap-testsuite repository"]
        EXTERNAL_TOOLS["LLVM, Ghidra, IDA, Radare2"]
    end
    
    subgraph "Test Artifacts"
        OPAM_LOG["~/.opam/log"]
        BAP_LOG["~/.local/state/bap"]
        UNIT_LOGS["_build/default/lib_test/*/oUnit-*.log"]
        FUN_LOGS["testsuite/*.log, testsuite/logs"]
    end
    
    MAKE_CHECK --> TESTSUITE_REPO
    MAKE_CHECK --> DEJAGNU
    DUNE_TEST --> UNIT_LOGS
    FUNCTIONAL_TESTS --> FUN_LOGS
    EXTERNAL_TOOLS --> BAP_LOG
    
    MAKE_CHECK --> OPAM_LOG
    DUNE_TEST --> OPAM_LOG
```

**Test Categories**
- **Unit Tests**: OCaml-based tests using OUnit framework
- **Functional Tests**: DejaGnu-based integration tests
- **Regression Tests**: Historical behavior validation
- **External Tool Tests**: Integration with disassemblers and analyzers

The [Makefile:51-58]() defines the test execution flow, including testsuite repository cloning and revision-specific testing.

Sources: Makefile, .github/workflows/main.yml, .github/workflows/full.yml

## External Dependencies Management

BAP integrates with several external tools and libraries, requiring sophisticated dependency management in CI/CD environments.

```mermaid
graph TB
    subgraph "System Dependencies"
        APT_DEPS["dejagnu, clang, libncurses5-dev"]
        BREW_DEPS["deja-gnu, zstd"]
    end
    
    subgraph "OPAM Dependencies"
        CONF_BAP_LLVM["conf-bap-llvm"]
        CONF_BINUTILS["conf-binutils"]
        BAS_REPO["bap opam repository"]
    end
    
    subgraph "Custom Installations"
        GHIDRA_SH["tools/install-ghidra.sh"]
        GHIDRA_ACTION[".github/actions/install-ghidra"]
        GHIDRA_CACHE["GitHub Actions Cache"]
    end
    
    subgraph "Build Configuration"
        CONFIGURE_ML["tools/configure.ml"]
        LLVM_CONFIG["--with-llvm-config"]
        OBJDUMP_PATHS["--objdump-paths"]
    end
    
    APT_DEPS --> CONF_BAP_LLVM
    BREW_DEPS --> CONF_BAP_LLVM
    BAS_REPO --> CONF_BAP_LLVM
    GHIDRA_SH --> GHIDRA_ACTION
    GHIDRA_ACTION --> GHIDRA_CACHE
    CONFIGURE_ML --> LLVM_CONFIG
    CONF_BINUTILS --> OBJDUMP_PATHS
```

**Ghidra Installation Process**
The [tools/install-ghidra.sh:1-35]() script downloads, builds, and installs Ghidra libraries from source. The [.github/actions/install-ghidra/action.yml:1-26]() provides caching for CI efficiency.

Sources: tools/install-ghidra.sh, .github/actions/install-ghidra/action.yml, .github/workflows/main.yml

## Release Automation

The release process is automated through GitHub Actions, creating development builds on a scheduled basis.

```mermaid
graph TB
    subgraph "Release Triggers"
        WEEKLY_SCHEDULE["Saturday 00:00 UTC"]
        MANUAL_DISPATCH["workflow_dispatch"]
    end
    
    subgraph "Release Workflow"
        RELEASE_YML[".github/workflows/release.yml"]
        VERSION_ENV["VERSION: 2.6.0"]
        RELEASE_SCRIPT["tools/release.sh"]
    end
    
    subgraph "Build Process"
        DEB_PACKAGES["Build deb packages"]
        OPAM_INSTALL["opam install bap.master"]
        BAS_TESTING_REPO["bap testing repository"]
    end
    
    subgraph "Artifact Publishing"
        PRERELEASE["v2.6.0-alpha prerelease"]
        ARTIFACT_UPLOAD["bap/* files"]
        AUTO_RELEASE["marvinpinto/action-automatic-releases"]
    end
    
    WEEKLY_SCHEDULE --> RELEASE_YML
    MANUAL_DISPATCH --> RELEASE_YML
    RELEASE_YML --> VERSION_ENV
    VERSION_ENV --> RELEASE_SCRIPT
    RELEASE_SCRIPT --> DEB_PACKAGES
    BAS_TESTING_REPO --> OPAM_INSTALL
    DEB_PACKAGES --> PRERELEASE
    ARTIFACT_UPLOAD --> AUTO_RELEASE
```

**Release Configuration**
The [.github/workflows/release.yml:15-16]() configures `OPAMJOBS: 2` and `OPAMRETRES: 8` for parallel processing and retry logic. The release creates alpha prereleases with automatic tag management.

Sources: .github/workflows/release.yml, tools/release.sh

## Development Environment Setup

The development workflow supports multiple build configurations and testing scenarios.

| Build Method | Configuration Command | Build Command | Use Case |
|--------------|----------------------|---------------|----------|
| **Dune** | `ocaml tools/configure.ml --with-llvm-config=$(opam var conf-bap-llvm:config)` | `dune build` | Modern development |
| **OASIS** | `./configure --enable-everything --with-llvm-config=$(opam var conf-bap-llvm:config)` | `make` | Legacy compatibility |
| **OPAM** | N/A | `opam install bap` | Package installation |

**Environment Variables**
- `BAP_DEBUG`: Controls setup verbosity [Makefile:1-5]()
- `BAP_LOG_DIR`: Specifies log directory location
- `OPAMJOBS`: Parallel build job count
- `OPAMRETRES`: OPAM retry attempts

**Testing Commands**
- `make check`: Functional testing with external testsuite
- `dune test`: Unit testing execution
- `make TOOLS=mc check`: Limited MC tool testing

Sources: Makefile, .github/workflows/full.yml, .github/workflows/oasis.yml

## Artifact Collection and Debugging

CI workflows systematically collect build artifacts and logs for debugging failed builds.

```mermaid
graph TB
    subgraph "Log Categories"
        OPAM_LOGS["OPAM Logs<br/>~/.opam/log"]
        BAP_LOGS["BAP State Logs<br/>~/.local/state/bap"]
        UNIT_LOGS["Unit Test Logs<br/>_build/default/lib_test/*/oUnit-*.log"]
        FUNCTIONAL_LOGS["Functional Test Logs<br/>testsuite/*.log, testsuite/logs"]
    end
    
    subgraph "Upload Actions"
        UPLOAD_OPAM["actions/upload-artifact@v4<br/>opam-log-*"]
        UPLOAD_BAP["actions/upload-artifact@v4<br/>bap-log-*"]
        UPLOAD_UNIT["actions/upload-artifact@v4<br/>unit-tests-log-*"]
        UPLOAD_FUN["actions/upload-artifact@v4<br/>fun-tests-log-*"]
    end
    
    subgraph "Naming Convention"
        MATRIX_NAME["${{ matrix.os }}-${{ matrix.ocaml-compiler }}"]
        WORKFLOW_NAME["workflow-name-suffix"]
    end
    
    OPAM_LOGS --> UPLOAD_OPAM
    BAP_LOGS --> UPLOAD_BAP
    UNIT_LOGS --> UPLOAD_UNIT
    FUNCTIONAL_LOGS --> UPLOAD_FUN
    
    MATRIX_NAME --> UPLOAD_OPAM
    WORKFLOW_NAME --> UPLOAD_BAP
```

**Conditional Upload**
All artifact uploads use `if: ${{ always() }}` to ensure log collection even when builds fail, enabling post-mortem debugging of CI issues.

Sources: .github/workflows/main.yml, .github/workflows/full.yml, .github/workflows/nightly.yml

---

# Page: Build System Deep Dive

# Build System Deep Dive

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



This document provides a comprehensive technical analysis of BAP's build system architecture, covering the OASIS-based configuration system, modular feature management, and the integration between OCaml and C++ components. 

For information about basic installation and building from source, see [Installation and Build System](#2.1). For details about the CI/CD pipeline and automated testing, see [CI/CD Pipeline](#9.2).

## Build System Architecture

BAP employs a sophisticated multi-layered build system that combines OASIS project management with OCamlbuild compilation and custom configuration logic. The system is designed to handle BAP's complex requirements including optional features, C++ integration, and plugin management.

```mermaid
flowchart TD
    subgraph "Configuration Layer"
        CONFIG["configure script"]
        OASIS_SECTIONS["oasis/ directory<br/>(modular configs)"]
        ARGS["Command line args<br/>(--enable-X, --disable-Y)"]
    end
    
    subgraph "OASIS Generation"
        COLLECT["tools/collect.ml"]
        CAT["tools/cat.ml"] 
        OASIS_GEN["Generated _oasis"]
        SETUP_ML["Generated setup.ml"]
    end
    
    subgraph "Build Execution"
        SETUP_EXE["setup.exe<br/>(compiled from setup.ml)"]
        OCAMLBUILD["OCamlbuild<br/>(myocamlbuild.ml)"]
        MAKEFILE["Makefile<br/>(orchestration)"]
    end
    
    subgraph "Outputs"
        LIBS["Libraries<br/>(.cma/.cmxa)"]
        PLUGINS["Plugins<br/>(.plugin bundles)"]
        TOOLS["Tools<br/>(bap, baptop)"]
    end
    
    ARGS --> CONFIG
    CONFIG --> OASIS_SECTIONS
    OASIS_SECTIONS --> COLLECT
    COLLECT --> CAT
    CAT --> OASIS_GEN
    OASIS_GEN --> SETUP_ML
    SETUP_ML --> SETUP_EXE
    MAKEFILE --> SETUP_EXE
    SETUP_EXE --> OCAMLBUILD
    OCAMLBUILD --> LIBS
    OCAMLBUILD --> PLUGINS
    OCAMLBUILD --> TOOLS
```

**Sources:** [Makefile:1-70](), [configure:1-60](), [setup.ml.in:1-87](), [myocamlbuild.ml.in:1-115]()

## Configuration System

The configuration system uses a modular approach where individual features are defined in separate files within the `oasis/` directory, then dynamically assembled based on command-line options.

### Configuration Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        CLI_ARGS["Command Line Args<br/>--enable-llvm<br/>--disable-tests"]
        ENV_VARS["Environment Variables<br/>BAP_DEBUG<br/>IDA_PATH"]
    end
    
    subgraph "Feature Resolution"
        SECTIONS["oasis_sections.ml<br/>Feature Selection Logic"]
        ENABLED["Enabled Features List"]
        DISABLED["Disabled Features List"]
    end
    
    subgraph "File Assembly"
        COMMON["common.*<br/>(base config)"]
        FEATURE_FILES["Feature-specific files<br/>llvm.*, ida.*, etc."]
        ASSEMBLY["File concatenation<br/>via tools/cat.ml"]
    end
    
    subgraph "Generated Outputs"
        OASIS_FILE["_oasis<br/>(project definition)"]
        TAGS_FILE["_tags<br/>(build tags)"]
        SETUP_FILE["setup.ml<br/>(build script)"]
        OCAMLBUILD_FILE["myocamlbuild.ml<br/>(build rules)"]
    end
    
    CLI_ARGS --> SECTIONS
    ENV_VARS --> SECTIONS
    SECTIONS --> ENABLED
    SECTIONS --> DISABLED
    ENABLED --> FEATURE_FILES
    DISABLED --> FEATURE_FILES
    COMMON --> ASSEMBLY
    FEATURE_FILES --> ASSEMBLY
    ASSEMBLY --> OASIS_FILE
    ASSEMBLY --> TAGS_FILE
    ASSEMBLY --> SETUP_FILE
    ASSEMBLY --> OCAMLBUILD_FILE
```

**Sources:** [configure:35-56](), [tools/oasis_sections.ml:1-66]()

### Feature Selection Logic

The `oasis_sections.ml` script implements the core feature selection logic:

| Function | Purpose |
|----------|---------|
| `feature` | Extracts feature name from `--enable-X` or `--disable-X` arguments |
| `selected` | Builds list of explicitly enabled/disabled features |
| `everything_except` | Returns all available features minus disabled ones |
| `features` | Main logic combining explicit selections with `--enable-everything` |

The system supports several special modes:
- `--enable-everything`: Enables all available features except explicitly disabled ones
- `--disable-X`: Explicitly disables specific features
- Default mode: Only enables explicitly requested features

**Sources:** [tools/oasis_sections.ml:7-35]()

## Modular OASIS Configuration

BAP's OASIS configuration is split across multiple files in the `oasis/` directory, allowing features to be independently maintained and selectively included.

### Configuration File Structure

```mermaid
graph TD
    subgraph "Base Configuration"
        COMMON_OASIS["common<br/>(core project definition)"]
        COMMON_SETUP["common.setup.ml.in<br/>(shared build logic)"]
        COMMON_OCAMLBUILD["common.ocamlbuild.ml.in<br/>(base build rules)"]
        COMMON_TAGS["common.tags.in<br/>(base tags)"]
    end
    
    subgraph "Feature Configurations"
        LLVM_CONFIG["llvm.*<br/>(LLVM backend)"]
        IDA_CONFIG["ida.*<br/>(IDA Pro integration)"]
        PLUGIN_CONFIGS["Various plugin configs"]
    end
    
    subgraph "Assembly Process"
        CAT_TOOL["tools/cat.ml<br/>(file concatenation)"]
    end
    
    subgraph "Generated Files"
        FINAL_OASIS["_oasis"]
        FINAL_SETUP["setup.ml"]
        FINAL_OCAMLBUILD["myocamlbuild.ml"]
        FINAL_TAGS["_tags"]
    end
    
    COMMON_OASIS --> CAT_TOOL
    COMMON_SETUP --> CAT_TOOL
    COMMON_OCAMLBUILD --> CAT_TOOL
    COMMON_TAGS --> CAT_TOOL
    LLVM_CONFIG --> CAT_TOOL
    IDA_CONFIG --> CAT_TOOL
    PLUGIN_CONFIGS --> CAT_TOOL
    
    CAT_TOOL --> FINAL_OASIS
    CAT_TOOL --> FINAL_SETUP
    CAT_TOOL --> FINAL_OCAMLBUILD
    CAT_TOOL --> FINAL_TAGS
```

### Common Configuration Components

The `common.setup.ml.in` provides shared functionality used across all configurations:

| Component | Purpose |
|-----------|---------|
| `add_variable` | Defines configurable variables with command-line support |
| `getvar`/`is_defined` | Variable access utilities |
| `definition_end` | Variable definition finalizer |
| Plugin directory setup | Default plugin installation path configuration |

**Sources:** [oasis/common.setup.ml.in:1-70](), [oasis/common.ocamlbuild.ml.in:1-22]()

## Build Execution Pipeline

The actual build process is orchestrated through multiple layers, with the Makefile providing the top-level interface and setup.exe handling the detailed build logic.

### Build Command Flow

```mermaid
sequenceDiagram
    participant Make as "make"
    participant Setup as "setup.exe"
    participant OCamlbuild as "OCamlbuild"
    participant Plugins as "Plugin Builder"
    
    Make->>Setup: -build $(BAPBUILDFLAGS)
    Setup->>OCamlbuild: Compile libraries
    OCamlbuild-->>Setup: .cma/.cmxa files
    Setup-->>Make: Library build complete
    
    Make->>Plugins: tools/build_plugins.sh
    Plugins->>Setup: Build individual plugins
    Setup->>OCamlbuild: Compile plugin sources
    OCamlbuild-->>Setup: Plugin object files
    Setup-->>Plugins: Plugin binaries
    Plugins-->>Make: Plugin installation
    
    Make->>Setup: -install $(BAPINSTALLFLAGS)
    Setup->>Setup: Install libraries
    Make->>Make: install-plugins
    Make-->>Make: Complete installation
```

### Makefile Target Structure

The Makefile defines a clear separation between library and plugin builds:

| Target | Purpose | Dependencies |
|--------|---------|--------------|
| `build` | Build libraries only | `setup.ml` |
| `install-libs` | Install libraries | Library build |
| `install-plugins` | Install plugins | `tools/build_plugins.sh` |
| `install` | Full installation | `install-libs` + `install-plugins` |
| `test` | Run tests | `build` |
| `clean` | Clean build artifacts | - |

**Sources:** [Makefile:7-42]()

## OCamlbuild Customization

BAP extends OCamlbuild with custom rules to handle C++ compilation, shared library generation, and package management.

### Custom Build Rules

```mermaid
flowchart TD
    subgraph "Rule Categories"
        CXX_RULES["C++ Compilation Rules<br/>cxx_rule()"]
        SHARED_RULES["Shared Library Rules<br/>register_cmxs_of_cmxa_rule()"]
        PACKAGE_RULES["Package Predicates<br/>predicate_used_packages()"]
        OPTIMIZATION["Development Mode<br/>disable_crossmodule_optimization()"]
    end
    
    subgraph "Build Stages"
        BEFORE["Before_rules"]
        AFTER["After_rules"]
    end
    
    subgraph "File Processing"
        CPP_FILES["*.cpp files"]
        CMXA_FILES["*.cmxa files"]
        PACKAGES["Package dependencies"]
    end
    
    BEFORE --> SHARED_RULES
    AFTER --> CXX_RULES
    AFTER --> PACKAGE_RULES
    AFTER --> OPTIMIZATION
    
    CXX_RULES --> CPP_FILES
    SHARED_RULES --> CMXA_FILES
    PACKAGE_RULES --> PACKAGES
```

### C++ Integration

The C++ compilation rule demonstrates BAP's approach to mixed-language builds:

```ocaml
let cxx_rule () =
  let deps = ["%.hpp"; "%.cpp"; "%.h"] and prod = "%.o" in
  let action env _ =
    let src = env "%.cpp" and obj = env "%.o" in
    let cxx = expand "${cxx} ${cc_optimization} ${cxxflags}" in
    let tags = tags_of_pathname src ++ "c++" ++ "compile" in
    Cmd (S [Sh cxx; T tags; A "-c"; P src; A "-o"; Px obj]) in
  rule "cxx: hpp & cpp & h -> o" ~deps ~prod action
```

**Sources:** [myocamlbuild.ml.in:1-10](), [setup.ml.in:2-30]()

## Dependency Management

BAP's build system includes sophisticated dependency validation and configuration for external tools and libraries.

### Dependency Validation System

The setup system includes validation logic for critical dependencies:

```mermaid
flowchart TD
    subgraph "Dependency Categories"
        LLVM_DEPS["LLVM Dependencies<br/>llvm_lib, llvm_config"]
        SERIALIZATION["Serialization<br/>piqic compiler"]
        EXTERNAL_TOOLS["External Tools<br/>IDA Pro, Radare2"]
    end
    
    subgraph "Validation Logic"
        CHECK_FUNC["check() function"]
        CAUSALITY["Cause-effect rules"]
        ERROR_HANDLING["Error reporting"]
    end
    
    subgraph "Configuration Variables"
        LLVM_VAR["llvm variable"]
        PIQIC_VAR["piqic variable"] 
        IDA_VAR["ida_path variable"]
    end
    
    LLVM_DEPS --> CHECK_FUNC
    SERIALIZATION --> CHECK_FUNC
    EXTERNAL_TOOLS --> CHECK_FUNC
    
    CHECK_FUNC --> CAUSALITY
    CAUSALITY --> ERROR_HANDLING
    
    LLVM_VAR --> LLVM_DEPS
    PIQIC_VAR --> SERIALIZATION
    IDA_VAR --> EXTERNAL_TOOLS
```

The dependency checking uses a rule-based system defined in `setup.ml.in`:

```ocaml
check [
  ["llvm","true"], ["llvm_lib"],
  "Failed to find llvm library, consider using --with-llvm-version
   or --with-llvm-config command line options, to point me on a
   correct version of LLVM. ";

  ["serialization", "true"], ["piqic"],
  "Failed find piqic compiler";
];
```

**Sources:** [setup.ml.in:78-86]()

## Plugin Build System

BAP maintains a separate build system for plugins that operates independently of the main library build process.

### Plugin Build Architecture

```mermaid
flowchart LR
    subgraph "Plugin Sources"
        PLUGIN_DIRS["plugins/ subdirectories"]
        PLUGIN_META["Plugin metadata<br/>(.plugin files)"]
    end
    
    subgraph "Build Process"
        BUILD_SCRIPT["tools/build_plugins.sh"]
        PLUGIN_COMPILER["Plugin-specific compilation"]
        POSTINSTALL["postinstall scripts<br/>(.native/.byte)"]
    end
    
    subgraph "Installation"
        PLUGIN_REGISTRY["Plugin registry"]
        PLUGIN_BUNDLES["Installed plugin bundles"]
    end
    
    PLUGIN_DIRS --> BUILD_SCRIPT
    PLUGIN_META --> BUILD_SCRIPT
    BUILD_SCRIPT --> PLUGIN_COMPILER
    PLUGIN_COMPILER --> POSTINSTALL
    POSTINSTALL --> PLUGIN_REGISTRY
    PLUGIN_REGISTRY --> PLUGIN_BUNDLES
```

The plugin installation process includes post-installation hooks that can be implemented as compiled OCaml programs:

| Hook Type | Purpose |
|-----------|---------|
| `postinstall.native` | Native code post-installation |
| `postinstall.byte` | Bytecode post-installation |
| `postinstall` | Generic shell script |

**Sources:** [Makefile:19-23]()

## Environment and Debug Support

The build system provides extensive support for development and debugging through environment variables and conditional compilation.

### Debug Mode Configuration

BAP_DEBUG environment variable controls build verbosity and debugging features:

```mermaid
flowchart TD
    subgraph "BAP_DEBUG Values"
        QUIET_MODES["Quiet Modes<br/>'', '0', 'no', 'disable', 'false'"]
        VERBOSE_MODES["Verbose Modes<br/>Any other value"]
    end
    
    subgraph "Build Behavior"
        QUIET_BUILD["setup.exe -quiet"]
        VERBOSE_BUILD["setup.exe (verbose)"]
        OPAQUE_COMPILATION["-opaque flag<br/>(development mode)"]
    end
    
    subgraph "Affected Components"
        MAKEFILE_SETUP["Makefile SETUP variable"]
        CONFIGURE_QUIET["configure script output"]
        OPTIMIZATION["Cross-module optimization"]
    end
    
    QUIET_MODES --> QUIET_BUILD
    VERBOSE_MODES --> VERBOSE_BUILD
    VERBOSE_MODES --> OPAQUE_COMPILATION
    
    QUIET_BUILD --> MAKEFILE_SETUP
    VERBOSE_BUILD --> MAKEFILE_SETUP
    QUIET_BUILD --> CONFIGURE_QUIET
    OPAQUE_COMPILATION --> OPTIMIZATION
```

**Sources:** [Makefile:1-5](), [configure:7-12](), [myocamlbuild.ml.in:74-78]()

## Testing Integration

The build system integrates with BAP's testing infrastructure, supporting both internal tests and external test suites.

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Make as "make test"
    participant Setup as "setup.exe"
    participant TestSuite as "External Test Suite"
    participant Git as "Git Repository"
    
    Make->>Setup: -test $(BAPTESTFLAGS)
    Setup-->>Make: Internal tests complete
    
    Make->>Git: Clone bap-testsuite
    Git-->>Make: Repository cloned
    
    Make->>TestSuite: Run with specific REVISION
    TestSuite-->>Make: Test results
```

The system supports multiple test targets:

| Target | Purpose |
|--------|---------|
| `test` | Run internal test suite |
| `testsuite` | Clone external test repository |
| `check` | Run external tests with pinned revision |

**Sources:** [Makefile:47-58]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-ghidra/action.yml](.github/actions/install-ghidra/action.yml)
- [.github/workflows/full.yml](.github/workflows/full.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/oasis.yml](.github/workflows/oasis.yml)
- [.github/workflows/opam.yml](.github/workflows/opam.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/weekly-regress.yml](.github/workflows/weekly-regress.yml)
- [bap-llvm.opam](bap-llvm.opam)
- [bap-primus-symbolic-executor.opam](bap-primus-symbolic-executor.opam)
- [tools/install-ghidra.sh](tools/install-ghidra.sh)

</details>



This document describes BAP's continuous integration and continuous deployment (CI/CD) infrastructure, including automated testing, build processes, and release management. The CI/CD system ensures code quality across multiple OCaml versions, build systems, and deployment scenarios.

For information about the build system itself, see [Build System Deep Dive](#9.1). For plugin architecture and loading mechanisms, see [Plugin Architecture](#8.1).

## Pipeline Overview

BAP employs a comprehensive CI/CD pipeline built on GitHub Actions with multiple workflow types serving different purposes:

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to Branch"]
        PR["Pull Request"]
        SCHEDULE["Scheduled Events"]
        MANUAL["Manual Dispatch"]
    end
    
    subgraph "Testing Workflows"
        MAIN_WF["main.yml<br/>Main Package Tests"]
        FULL_WF["full.yml<br/>Full Package Tests"]
        OASIS_WF["oasis.yml<br/>OASIS Build Tests"]
        OPAM_WF["opam.yml<br/>OPAM Installation Tests"]
    end
    
    subgraph "Automated Workflows"
        NIGHTLY_WF["nightly.yml<br/>Daily Integration Tests"]
        WEEKLY_WF["weekly-regress.yml<br/>Weekly Regression Tests"]
        RELEASE_WF["release.yml<br/>Automated Releases"]
    end
    
    subgraph "Build Systems Tested"
        DUNE_BUILD["Dune Build System"]
        OASIS_BUILD["OASIS Build System"]
        OPAM_INSTALL["OPAM Installation"]
    end
    
    subgraph "Test Suites"
        UNIT_TESTS["Unit Tests<br/>(dune test)"]
        FUNC_TESTS["Functional Tests<br/>(make check)"]
        MC_TESTS["MC Tests<br/>(TOOLS=mc)"]
    end
    
    PUSH --> OPAM_WF
    PR --> MAIN_WF
    PR --> FULL_WF
    PR --> OASIS_WF
    SCHEDULE --> NIGHTLY_WF
    SCHEDULE --> WEEKLY_WF
    SCHEDULE --> RELEASE_WF
    MANUAL --> NIGHTLY_WF
    MANUAL --> RELEASE_WF
    
    MAIN_WF --> DUNE_BUILD
    FULL_WF --> DUNE_BUILD
    OASIS_WF --> OASIS_BUILD
    OPAM_WF --> OPAM_INSTALL
    NIGHTLY_WF --> OPAM_INSTALL
    WEEKLY_WF --> OPAM_INSTALL
    
    DUNE_BUILD --> UNIT_TESTS
    DUNE_BUILD --> FUNC_TESTS
    DUNE_BUILD --> MC_TESTS
    OASIS_BUILD --> FUNC_TESTS
    OPAM_INSTALL --> FUNC_TESTS
    
    style RELEASE_WF fill:#f9f9f9
    style NIGHTLY_WF fill:#f9f9f9
    style WEEKLY_WF fill:#f9f9f9
```

**Sources:** [.github/workflows/main.yml](), [.github/workflows/full.yml](), [.github/workflows/oasis.yml](), [.github/workflows/opam.yml](), [.github/workflows/nightly.yml](), [.github/workflows/weekly-regress.yml](), [.github/workflows/release.yml]()

## Testing Matrix

The CI/CD pipeline tests BAP across multiple dimensions to ensure compatibility and reliability:

| Workflow | OCaml Versions | Operating Systems | Build System | Package Scope | Trigger |
|----------|----------------|-------------------|--------------|---------------|---------|
| `main.yml` | 4.08.x, 4.14.x | Ubuntu, macOS | Dune | Core packages | Pull Request |
| `full.yml` | 4.14.x | Ubuntu | Dune | All packages | Pull Request |
| `oasis.yml` | 4.14.x | Ubuntu | OASIS | Legacy build | Pull Request |
| `opam.yml` | 4.08.x, 4.14.x | Ubuntu | OPAM | Installation | Push |
| `nightly.yml` | 4.08.x, 4.14.x | Ubuntu | OPAM | Master branch | Daily |
| `weekly-regress.yml` | 4.08.x, 4.14.x | Ubuntu | OPAM | Stable release | Weekly |
| `release.yml` | 4.14.2+flambda | Ubuntu | Custom | Release build | Weekly/Manual |

**Sources:** [.github/workflows/main.yml:8-14](), [.github/workflows/full.yml:10](), [.github/workflows/oasis.yml:8-13](), [.github/workflows/opam.yml:8-12](), [.github/workflows/nightly.yml:11-17](), [.github/workflows/weekly-regress.yml:10-14](), [.github/workflows/release.yml:12-16]()

## Workflow Details

### Pull Request Testing

```mermaid
flowchart TD
    subgraph "Pull Request Triggers"
        PR["Pull Request Created/Updated"]
    end
    
    subgraph "Parallel Test Execution"
        MAIN_TEST["main.yml Workflow"]
        FULL_TEST["full.yml Workflow"]
        OASIS_TEST["oasis.yml Workflow"]
    end
    
    subgraph "Main Workflow Steps"
        MAIN_CHECKOUT["actions/checkout@v4"]
        MAIN_SETUP["ocaml/setup-ocaml@v3"]
        MAIN_BUILD["opam install bap.dev"]
        MAIN_MC_TEST["make TOOLS=mc check"]
    end
    
    subgraph "Full Workflow Steps"
        FULL_CHECKOUT["actions/checkout@v3"]
        FULL_GHIDRA["install-ghidra action"]
        FULL_SETUP["ocaml/setup-ocaml@v3"]
        FULL_DEPS["opam install . --deps-only"]
        FULL_CONFIG["ocaml tools/configure.ml"]
        FULL_BUILD["dune build"]
        FULL_INSTALL["dune install"]
        FULL_UNIT["dune test --display=short"]
        FULL_FUNC["make check"]
    end
    
    subgraph "OASIS Workflow Steps"
        OASIS_CHECKOUT["actions/checkout@v4"]
        OASIS_SETUP["ocaml/setup-ocaml@v3"]
        OASIS_DEPS["opam install . --deps-only"]
        OASIS_CONFIG["./configure --enable-everything"]
        OASIS_BUILD["make"]
        OASIS_INSTALL["make reinstall"]
        OASIS_TEST["make check"]
    end
    
    PR --> MAIN_TEST
    PR --> FULL_TEST
    PR --> OASIS_TEST
    
    MAIN_TEST --> MAIN_CHECKOUT
    MAIN_CHECKOUT --> MAIN_SETUP
    MAIN_SETUP --> MAIN_BUILD
    MAIN_BUILD --> MAIN_MC_TEST
    
    FULL_TEST --> FULL_CHECKOUT
    FULL_CHECKOUT --> FULL_GHIDRA
    FULL_GHIDRA --> FULL_SETUP
    FULL_SETUP --> FULL_DEPS
    FULL_DEPS --> FULL_CONFIG
    FULL_CONFIG --> FULL_BUILD
    FULL_BUILD --> FULL_INSTALL
    FULL_INSTALL --> FULL_UNIT
    FULL_UNIT --> FULL_FUNC
    
    OASIS_TEST --> OASIS_CHECKOUT
    OASIS_CHECKOUT --> OASIS_SETUP
    OASIS_SETUP --> OASIS_DEPS
    OASIS_DEPS --> OASIS_CONFIG
    OASIS_CONFIG --> OASIS_BUILD
    OASIS_BUILD --> OASIS_INSTALL
    OASIS_INSTALL --> OASIS_TEST
```

**Sources:** [.github/workflows/main.yml:27-65](), [.github/workflows/full.yml:15-54](), [.github/workflows/oasis.yml:26-82]()

### Automated Release Process

The release workflow implements automated package building and distribution:

```mermaid
sequenceDiagram
    participant SCHED as "Schedule/Manual"
    participant GHA as "GitHub Actions"
    participant BUILDER as "Release Builder"
    participant OPAM as "OPAM Repository"
    participant GHIDRA as "Ghidra Installer"
    participant ARTIFACTS as "Release Artifacts"
    
    SCHED->>GHA: Trigger (Weekly Saturday/Manual)
    GHA->>GHIDRA: Install Ghidra dependencies
    GHIDRA->>GHA: Installation complete
    GHA->>BUILDER: Setup OCaml 4.14.2+flambda
    BUILDER->>OPAM: Add testing repository
    OPAM->>BUILDER: Repository configured
    BUILDER->>BUILDER: Execute tools/release.sh
    BUILDER->>ARTIFACTS: Generate bap/* files
    ARTIFACTS->>GHA: Package creation complete
    GHA->>GHA: Create v2.6.0-alpha prerelease
    GHA->>ARTIFACTS: Upload release artifacts
```

**Sources:** [.github/workflows/release.yml:3-45](), [tools/release.sh]()

## Dependency Management

### External Tool Integration

The CI/CD pipeline manages several external dependencies critical to BAP's functionality:

```mermaid
graph LR
    subgraph "External Dependencies"
        GHIDRA["Ghidra 10.0.4<br/>(install-ghidra.sh)"]
        LLVM["LLVM Backend<br/>(conf-bap-llvm)"]
        DEJAGNU["DejaGnu Testing<br/>(dejagnu package)"]
        RADARE2["Radare2 Support<br/>(bap-radare2)"]
    end
    
    subgraph "Installation Methods"
        GHIDRA_ACTION["install-ghidra action"]
        APT_INSTALL["apt-get install"]
        OPAM_INSTALL["opam install"]
        BREW_INSTALL["brew install (macOS)"]
    end
    
    subgraph "Build Configuration"
        CONFIGURE_ML["tools/configure.ml"]
        OASIS_CONFIGURE["./configure"]
        OPAM_DEPEXT["opam depext"]
    end
    
    GHIDRA --> GHIDRA_ACTION
    DEJAGNU --> APT_INSTALL
    LLVM --> OPAM_INSTALL
    RADARE2 --> OPAM_INSTALL
    
    GHIDRA_ACTION --> CONFIGURE_ML
    APT_INSTALL --> OASIS_CONFIGURE
    OPAM_INSTALL --> CONFIGURE_ML
    OPAM_DEPEXT --> CONFIGURE_ML
    
    style GHIDRA fill:#f9f9f9
    style LLVM fill:#f9f9f9
```

**Sources:** [.github/actions/install-ghidra/action.yml](), [tools/install-ghidra.sh](), [.github/workflows/main.yml:31-41](), [.github/workflows/full.yml:37-40]()

### OPAM Repository Configuration

The pipeline uses a custom OPAM repository for testing bleeding-edge packages:

| Repository | URL | Purpose |
|------------|-----|---------|
| `default` | `git+https://github.com/ocaml/opam-repository.git` | Standard OCaml packages |
| `bap` | `git+https://github.com/BinaryAnalysisPlatform/opam-repository#testing` | BAP development packages |

**Sources:** [.github/workflows/nightly.yml:49-51](), [.github/workflows/main.yml:56-58]()

## Testing Infrastructure

### Test Suite Organization

```mermaid
graph TB
    subgraph "Test Categories"
        UNIT["Unit Tests<br/>(dune test)"]
        FUNC["Functional Tests<br/>(make check)"]
        MC["Machine Code Tests<br/>(TOOLS=mc)"]
        REGRESS["Regression Tests<br/>(weekly)"]
    end
    
    subgraph "Test Execution Contexts"
        DUNE_CTX["Dune Build Context<br/>(_build/default/)"]
        INSTALLED_CTX["Installed Context<br/>(opam exec --)"]
        OASIS_CTX["OASIS Build Context<br/>(./configure && make)"]
    end
    
    subgraph "Artifact Collection"
        OPAM_LOGS["OPAM Logs<br/>(~/.opam/log)"]
        BAP_LOGS["BAP Logs<br/>(~/.local/state/bap)"]
        TEST_LOGS["Test Logs<br/>(testsuite/*.log)"]
        UNIT_LOGS["Unit Test Logs<br/>(_build/default/lib_test/)"]
    end
    
    UNIT --> DUNE_CTX
    FUNC --> INSTALLED_CTX
    MC --> INSTALLED_CTX
    REGRESS --> INSTALLED_CTX
    
    DUNE_CTX --> UNIT_LOGS
    INSTALLED_CTX --> BAP_LOGS
    INSTALLED_CTX --> TEST_LOGS
    OASIS_CTX --> BAP_LOGS
    
    UNIT_LOGS --> OPAM_LOGS
    BAP_LOGS --> OPAM_LOGS
    TEST_LOGS --> OPAM_LOGS
```

**Sources:** [.github/workflows/full.yml:50-68](), [.github/workflows/main.yml:67-85](), [.github/workflows/oasis.yml:84-96]()

### Environment Configuration

The workflows configure specific environment variables for consistent testing:

| Variable | Value | Purpose |
|----------|-------|---------|
| `OPAMJOBS` | `2` | Parallel OPAM build jobs |
| `OPAMRETRES` | `8` | OPAM operation retry count |
| `BAP_LOG_DIR` | `/tmp/bap-log` | BAP logging directory |
| `TMPDIR` | `/tmp` | Temporary file directory |
| `XDG_CACHE_HOME` | `/tmp/cache` | XDG cache location |

**Sources:** [.github/workflows/main.yml:20-25](), [.github/workflows/nightly.yml:22-23](), [.github/workflows/full.yml:12-13]()

## Build System Support

### Package Selection Strategy

Different workflows test different package subsets based on their purpose:

```mermaid
graph TD
    subgraph "Package Categories"
        CORE["Core Packages<br/>(bap.dev)"]
        EXTRA["Extended Packages<br/>(bap-extra)"]
        OPTIONAL["Optional Packages<br/>(bap-ghidra, bap-ida)"]
        SYMBOLIC["Symbolic Execution<br/>(bap-primus-symbolic-executor)"]
    end
    
    subgraph "Workflow Package Selection"
        MAIN_SELECT["main.yml<br/>Excludes: extra, radare2, ghidra, symbolic, ida"]
        FULL_SELECT["full.yml<br/>Includes: All packages"]
        OASIS_SELECT["oasis.yml<br/>Excludes: ppx_bap, ghidra, symbolic"]
        NIGHTLY_SELECT["nightly.yml<br/>Includes: master, extra, radare2"]
    end
    
    CORE --> MAIN_SELECT
    CORE --> FULL_SELECT
    CORE --> OASIS_SELECT
    CORE --> NIGHTLY_SELECT
    
    EXTRA --> FULL_SELECT
    EXTRA --> NIGHTLY_SELECT
    
    OPTIONAL --> FULL_SELECT
    
    SYMBOLIC --> FULL_SELECT
    
    style MAIN_SELECT fill:#f9f9f9
    style FULL_SELECT fill:#e1f5fe
```

**Sources:** [.github/workflows/main.yml:49-55](), [.github/workflows/oasis.yml:51-55](), [.github/workflows/nightly.yml:54]()

## Artifact Management

The CI/CD system systematically collects build and test artifacts for debugging and analysis. All workflows upload artifacts using `actions/upload-artifact@v4` with conditional execution using `if: ${{ always() }}` to ensure artifact collection even when tests fail.

**Sources:** [.github/workflows/main.yml:67-85](), [.github/workflows/full.yml:56-68](), [.github/workflows/nightly.yml:59-77]()