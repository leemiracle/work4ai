<!-- source: DeepWiki mcp.deepwiki.com · repo BinaryAnalysisPlatform/bap · page 1 Overview · fetched 2026-11-16 -->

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

