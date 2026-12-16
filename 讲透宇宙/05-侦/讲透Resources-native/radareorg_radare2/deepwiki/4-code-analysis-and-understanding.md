<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 4 Code Analysis and Understanding · fetched 2026-11-16 -->

# Code Analysis and Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/plugins-cfg/plugins.def.cfg](dist/plugins-cfg/plugins.def.cfg)
- [dist/plugins-cfg/plugins.mingw.cfg](dist/plugins-cfg/plugins.mingw.cfg)
- [dist/plugins-cfg/plugins.nocs.cfg](dist/plugins-cfg/plugins.nocs.cfg)
- [dist/plugins-cfg/plugins.nogpl.cfg](dist/plugins-cfg/plugins.nogpl.cfg)
- [dist/plugins-cfg/plugins.static.cfg](dist/plugins-cfg/plugins.static.cfg)
- [dist/plugins-cfg/plugins.static.nogpl.cfg](dist/plugins-cfg/plugins.static.nogpl.cfg)
- [dist/plugins-cfg/plugins.termux.cfg](dist/plugins-cfg/plugins.termux.cfg)
- [libr/anal/anal.c](libr/anal/anal.c)
- [libr/anal/bb.c](libr/anal/bb.c)
- [libr/anal/block.c](libr/anal/block.c)
- [libr/anal/cc.c](libr/anal/cc.c)
- [libr/anal/fcn.c](libr/anal/fcn.c)
- [libr/anal/function.c](libr/anal/function.c)
- [libr/anal/jmptbl.c](libr/anal/jmptbl.c)
- [libr/anal/meson.build](libr/anal/meson.build)
- [libr/anal/p/anal_autoname.c](libr/anal/p/anal_autoname.c)
- [libr/arch/meson.build](libr/arch/meson.build)
- [libr/asm/meson.build](libr/asm/meson.build)
- [libr/asm/p/Makefile](libr/asm/p/Makefile)
- [libr/debug/arg.c](libr/debug/arg.c)
- [libr/include/r_anal.h](libr/include/r_anal.h)
- [libr/include/r_anal_priv.h](libr/include/r_anal_priv.h)
- [libr/include/r_arch.h](libr/include/r_arch.h)
- [libr/include/r_asm.h](libr/include/r_asm.h)
- [libr/meson.build](libr/meson.build)
- [test/db/anal/autoname](test/db/anal/autoname)
- [test/db/anal/jmptbl](test/db/anal/jmptbl)
- [test/db/anal/mach0](test/db/anal/mach0)
- [test/db/cmd/cmd_arm64_kernelcache](test/db/cmd/cmd_arm64_kernelcache)
- [test/db/cmd/cmd_tcc](test/db/cmd/cmd_tcc)
- [test/unit/test_anal_cc.c](test/unit/test_anal_cc.c)
- [test/unit/test_anal_function.c](test/unit/test_anal_function.c)

</details>



## Purpose and Scope

This document describes radare2's code analysis and understanding systems, which transform raw binary data into structured, semantic information about executable code. The system decodes instructions, identifies functions and control flow, tracks data references, and provides the foundation for all higher-level analysis operations in radare2.

The code analysis system consists of three primary subsystems working together:

- **RAnal** - The analysis engine that manages functions, basic blocks, variables, and cross-references [libr/include/r_anal.h:454-537]().
- **RArch** - The architecture abstraction layer that decodes instructions into semantic operations [libr/include/r_arch.h:109-118]().
- **RAsm** - The assembly/disassembly layer that handles textual instruction representations [libr/include/r_asm.h:65-84]().

This page provides an overview of how these systems integrate. For detailed information about specific subsystems, see:

- [Analysis Engine (RAnal)](#4.1) — Function analysis, basic blocks, variables, and metadata management.
- [Architecture Abstraction (RArch)](#4.2) — Instruction decoding and architecture-specific operations.
- [Assembly and Disassembly (RAsm)](#4.3) — Assembly/disassembly and pseudo-instruction parsing.
- [Function Analysis and Control Flow](#4.4) — Function detection, basic block construction, and control flow graphs [libr/anal/fcn.c:91-100]().
- [ESIL Emulation System](#4.5) — Instruction emulation using the Evaluable Strings Intermediate Language VM [libr/include/r_anal.h:8-8]().
- [Disassembly Rendering](#4.6) — Output formatting and visualization via `RDisasmState`.

Related subsystems documented elsewhere:
- [Binary Information System (RBin)](#3.1) — Extracts metadata before analysis [libr/include/r_anal.h:16-16]().
- [I/O System Architecture (RIO)](#5.1) — Provides data access for analysis via `iob.read_at` [libr/anal/fcn.c:76-76]().
- [Console and Output System (RCons)](#2.4) — Handles output rendering [libr/include/r_anal.h:6-6]().

## System Architecture

The code analysis system is organized in layers, with each layer building on the capabilities of those below it:

**System Architecture Layers**

```mermaid
graph TB
    subgraph "Input Layer"
        RIO["RIO<br/>Data Access"]
        RBin["RBin<br/>Binary Metadata"]
    end
    
    subgraph "Instruction Decoding Layer"
        RArch["RArch<br/>libr/arch/arch.c"]
        ArchSession["RArchSession<br/>Per-architecture state"]
        ArchPlugin["RArchPlugin<br/>x86_cs, arm_cs, etc."]
        
        RArch --> ArchSession
        ArchSession --> ArchPlugin
    end
    
    subgraph "Assembly Layer"
        RAsm["RAsm<br/>libr/asm/asm.c"]
        AsmSession["RAsmPluginSession"]
        ParsePlugin["RAsmPlugin<br/>Pseudo-op parsers"]
        
        RAsm --> AsmSession
        AsmSession --> ParsePlugin
    end
    
    subgraph "Analysis Engine - RAnal"
        AnalCore["RAnal<br/>libr/anal/anal.c"]
        AnalFunc["RAnalFunction<br/>libr/anal/function.c"]
        AnalBlock["RAnalBlock<br/>libr/anal/bb.c"]
        AnalVar["RAnalVar<br/>libr/anal/var.c"]
        AnalXref["Xref System<br/>libr/anal/xrefs.c"]
        
        AnalCore --> AnalFunc
        AnalFunc --> AnalBlock
        AnalFunc --> AnalVar
        AnalCore --> AnalXref
    end
    
    subgraph "High-Level Analysis"
        FcnRecurse["r_anal_fcn_bb<br/>libr/anal/fcn.c"]
        JmpTable["jmptbl.c<br/>Jump Table Detection"]
        TypeInfer["Type Analysis<br/>libr/anal/type.c"]
    end
    
    RIO --> RArch
    RBin --> AnalCore
    
    RArch --> AnalCore
    RAsm --> AnalCore
    
    AnalBlock --> FcnRecurse
    FcnRecurse --> JmpTable
    AnalVar --> TypeInfer
```
Sources: [libr/anal/anal.c:193-214](), [libr/include/r_arch.h:111-131](), [libr/include/r_asm.h:65-84](), [libr/anal/fcn.c:1-25]()

## Core Components

### Three-Layer Analysis Stack

The analysis system uses a three-layer architecture where each layer has a specific responsibility:

**Analysis Stack Components**

```mermaid
graph TB
    subgraph "Layer 3: Semantic Analysis"
        RAnal["RAnal<br/>libr/include/r_anal.h"]
        Functions["RAnalFunction<br/>Functions & BBs"]
        Variables["RAnalTypeVar<br/>Local variables"]
        Meta["RAnalMetaItem<br/>Comments & strings"]
    end
    
    subgraph "Layer 2: Syntax & Assembly"
        RAsm["RAsm<br/>libr/include/r_asm.h"]
        AsmCode["RAsmCode<br/>Assembly text"]
        Parse["RParse<br/>Pseudo-instructions"]
    end
    
    subgraph "Layer 1: Instruction Decoding"
        RArch["RArch<br/>libr/include/r_arch.h"]
        ArchSession["RArchSession<br/>Active decoder"]
        AnalOp["RAnalOp<br/>Semantic operation"]
        ArchValue["RArchValue<br/>Operand values"]
    end
    
    RAnal --> Functions
    RAnal --> Variables
    RAnal --> Meta
    
    RAsm --> AsmCode
    RAsm --> Parse
    
    RArch --> ArchSession
    ArchSession --> AnalOp
    AnalOp --> ArchValue
    
    RAnal -.uses.-> RAsm
    RAnal -.uses.-> RArch
    RAsm -.uses.-> RArch
```
Sources: [libr/include/r_anal.h:104-116](), [libr/include/r_arch.h:111-131](), [libr/include/r_asm.h:24-39]()

### Key Data Structures

The analysis system centers around these primary structures:

| Structure | File | Purpose |
|-----------|------|---------|
| `RAnal` | [libr/include/r_anal.h:193-214]() | Main analysis engine context, holding state for types, functions, and plugins. |
| `RAnalFunction` | [libr/include/r_anal.h:275-285]() | Represents a function, including its signature, basic blocks, and stack size. |
| `RAnalBlock` | [libr/include/r_anal.h:192-192]() | Basic block in the control flow graph (alias for `struct r_anal_bb_t`). |
| `RAnalOp` | [libr/include/r_arch.h:46-46]() | Decoded instruction containing semantic metadata (defined in `r_anal/op.h`). |
| `RAnalTypeVar` | [libr/include/r_anal.h:104-116]() | Function variable representation (name, scope, size, value). |
| `RArch` | [libr/include/r_arch.h:111-119]() | Global architecture context and plugin management. |
| `RArchSession` | [libr/include/r_arch.h:121-131]() | Per-architecture active session, linking a configuration to a specific plugin. |
| `RAsm` | [libr/include/r_asm.h:65-84]() | Context for assembly/disassembly operations and textual parsing. |

Sources: [libr/include/r_anal.h:104-285](), [libr/include/r_arch.h:111-131](), [libr/include/r_asm.h:65-84]()

## Analysis Execution Flow

Analysis is typically triggered by `RCore` (e.g., the `aa` command), which orchestrates the transition from raw binary data to a structured function graph.

1.  **Entry Point Discovery**: `RCore` identifies entry points and symbols via `RBin` [libr/include/r_anal.h:16-16]().
2.  **Recursive Disassembly**: The analysis engine iterates through instructions, often using bounded recursion [libr/anal/fcn.c:28-29]().
3.  **Instruction Decoding**: For each address, bytes are decoded into an `RAnalOp` using the active `RArchSession` [libr/include/r_arch.h:193-193]().
4.  **Block Construction**: Basic blocks are constructed and their stack pointers tracked [libr/anal/fcn.c:91-100]().
5.  **Metadata Extraction**: Jump tables are detected [libr/anal/fcn.c:14-15]() and calling conventions are resolved [libr/anal/fcn.c:104-126]().

**Decoding Logic Example**
The `r_arch_decode` function [libr/include/r_arch.h:193-193]() is the primary entry point for decoding a single instruction. It utilizes the `RArchSession` [libr/include/r_arch.h:200-200]() which holds the specific `RArchPlugin` [libr/include/r_arch.h:158-179]() for the target architecture (e.g., x86, ARM).

## Architecture and Plugin Integration

Radare2 supports a vast array of architectures through its plugin-based design.

- **Architecture Plugins**: Defined by `RArchPlugin` [libr/include/r_arch.h:158-179](), these provide the core `decode` and `encode` logic.
- **Analysis Plugins**: Some specialized analysis tasks are handled by `anal_plugins` like `autoname`, `callargs`, or `a2f` [libr/meson.build:11-11]().
- **Assembly Plugins**: `RAsmPlugin` handles textual filters and pseudo-instruction parsing [libr/include/r_asm.h:99-107]().

**Plugin Selection**
The system selects plugins based on configuration (e.g., `x86_cs`, `arm_cs`, `dalvik`) [libr/meson.build:77-122](). These are statically or dynamically loaded and managed by `RArch` [libr/include/r_arch.h:118-118]() and `RAnal` [libr/anal/anal.c:12-14]().

Sources: [libr/include/r_arch.h:158-179](), [libr/meson.build:1-122](), [libr/anal/anal.c:12-214]()

---

