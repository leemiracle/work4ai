<!-- source: DeepWiki mcp.deepwiki.com · repo cseagle/blc · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [action.cc](action.cc)
- [ast.cc](ast.cc)
- [ast.hh](ast.hh)
- [blc_sleigh_files.tgz](blc_sleigh_files.tgz)
- [cast.cc](cast.cc)
- [ida_minimal.hh](ida_minimal.hh)
- [ida_scope.cc](ida_scope.cc)
- [plugin.cc](plugin.cc)
- [plugin.hh](plugin.hh)
- [run.cc](run.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



The blc (Binary Lifting Contraption) repository implements an IDA Pro plugin that integrates Ghidra's decompiler engine to provide high-level source code reconstruction capabilities. This plugin bridges two major reverse engineering tools, allowing users to leverage Ghidra's powerful decompilation algorithms directly within the IDA Pro interface.

The system transforms machine code into readable C-like source code by utilizing Ghidra's SLEIGH processor specifications and decompilation pipeline, while maintaining seamless integration with IDA Pro's analysis database and user interface. For information about building and installing the plugin, see [Getting Started](#2). For details about the internal architecture, see [Core Architecture](#3).

## System Purpose and Scope

The blc plugin serves as a decompilation bridge that:

- **Integrates Ghidra's decompiler** into IDA Pro as a native plugin
- **Provides interactive decompilation** with symbol renaming and navigation capabilities  
- **Supports multiple architectures** through Ghidra's SLEIGH processor specifications
- **Maintains symbol synchronization** between IDA Pro's database and the decompiled output
- **Offers cross-platform compatibility** with pre-built binaries for Windows, macOS, and Linux

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro Disassembler"]
        PLUGIN["blc Plugin Interface<br/>(plugin.cc)"]
        UI["Custom Source Viewer"]
    end
    
    subgraph "Ghidra Integration Layer"
        GHIDRA_INIT["ghidra_init()"]
        DECOMP_ENGINE["do_decompile()"]
        SLEIGH["SLEIGH Processor Specs"]
    end
    
    subgraph "Processing Pipeline"
        XML_PROC["XML Tree Processing<br/>(xml_tree.cc)"]
        AST_GEN["AST Generation<br/>(ast.cc)"]
        CODE_GEN["C Code Generation"]
    end
    
    IDA --> PLUGIN
    PLUGIN --> GHIDRA_INIT
    GHIDRA_INIT --> DECOMP_ENGINE
    DECOMP_ENGINE --> SLEIGH
    DECOMP_ENGINE --> XML_PROC
    XML_PROC --> AST_GEN
    AST_GEN --> CODE_GEN
    CODE_GEN --> UI
    UI --> IDA
```

**High-Level Architecture Overview**

Sources: [plugin.cc:1-100](), [run.cc:284-387](), [README.md:1-25]()

## Core Components

The system consists of four primary architectural layers that transform machine code into readable source:

### Plugin Interface Layer

The `blc_plugmod_t` class provides the main entry point for IDA Pro integration, handling user interactions and coordinating the decompilation process.

```mermaid
graph LR
    subgraph "IDA Pro Integration"
        PLUGMOD["blc_plugmod_t"]
        HOOK["blc_hook()"]
        DECOMPILE_AT["decompile_at()"]
    end
    
    subgraph "Core Functions"
        RUN["run()"]
        INIT["blc_init()"]
        TERM["blc_term()"]
    end
    
    PLUGMOD --> RUN
    PLUGMOD --> HOOK
    RUN --> DECOMPILE_AT
    DECOMPILE_AT --> INIT
```

**Plugin Interface Components**

Sources: [plugin.cc:77-88](), [plugin.cc:698-744]()

### Ghidra Decompiler Interface

The decompilation engine interfaces with Ghidra's libraries through the `ida_arch` class and manages the core decompilation workflow.

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `ghidra_init()` | Initialize Ghidra environment | Setup architecture, load SLEIGH specs |
| `do_decompile()` | Main decompilation logic | Process function, generate AST |
| `ida_arch` | Architecture abstraction | Bridge IDA and Ghidra contexts |
| `ida_scope` | Symbol management | Handle symbol resolution and scoping |

Sources: [run.cc:189-244](), [run.cc:284-387](), [ida_scope.cc:35-50]()

### AST Processing and Code Generation

The Abstract Syntax Tree (AST) system converts Ghidra's internal representation into displayable C code with proper formatting and syntax highlighting.

```mermaid
graph TD
    subgraph "AST Hierarchy"
        ASTITEM["AstItem (base)"]
        STATEMENT["Statement"]
        EXPRESSION["Expression"]
        BLOCK["Block"]
    end
    
    subgraph "Expression Types"
        NAMEEXPR["NameExpr"]
        BINARYEXPR["BinaryExpr"]
        CALLEXPR["CallExpr"]
        LITERAL["LiteralExpr"]
    end
    
    subgraph "Statement Types"
        VARDECL["VarDecl"]
        IF["If"]
        WHILE["While"]
        RETURN["Return"]
    end
    
    ASTITEM --> STATEMENT
    ASTITEM --> EXPRESSION
    STATEMENT --> BLOCK
    EXPRESSION --> NAMEEXPR
    EXPRESSION --> BINARYEXPR
    EXPRESSION --> CALLEXPR
    EXPRESSION --> LITERAL
    STATEMENT --> VARDECL
    STATEMENT --> IF
    STATEMENT --> WHILE
    STATEMENT --> RETURN
```

**AST Class Hierarchy**

Sources: [ast.hh:46-81](), [ast.cc:264-339]()

### Build and Distribution System

The build system supports multiple platforms and IDA Pro versions through a comprehensive Makefile and Visual Studio project configuration.

```mermaid
graph TB
    subgraph "Source Files"
        PLUGIN_SRC["plugin.cc"]
        RUN_SRC["run.cc"]
        AST_SRC["ast.cc"]
        GHIDRA_SRCS["Ghidra Sources<br/>(75+ files)"]
    end
    
    subgraph "Build Targets"
        WIN32["Windows x86"]
        WIN64["Windows x64"]
        LINUX32["Linux x86"]
        LINUX64["Linux x64"]
        MAC32["macOS x86"]
        MAC64["macOS x64"]
    end
    
    subgraph "Output Binaries"
        DLL["blc.dll / blc64.dll"]
        SO["blc.so / blc64.so"]
        DYLIB["blc.dylib / blc64.dylib"]
    end
    
    PLUGIN_SRC --> WIN32
    RUN_SRC --> WIN64
    AST_SRC --> LINUX32
    GHIDRA_SRCS --> LINUX64
    
    WIN32 --> DLL
    WIN64 --> DLL
    LINUX32 --> SO
    LINUX64 --> SO
    MAC32 --> DYLIB
    MAC64 --> DYLIB
```

**Build System Architecture**

Sources: [Makefile:1-156](), [README.md:124-128]()

## Data Flow and Processing Pipeline

The decompilation process follows a well-defined pipeline that transforms machine code through several intermediate representations before producing readable C code:

1. **Function Selection**: User selects a function in IDA Pro's disassembly view
2. **Ghidra Initialization**: Architecture setup and SLEIGH processor specification loading
3. **Decompilation**: Core Ghidra decompiler processes the machine code
4. **XML Processing**: Ghidra output is parsed from packed binary format
5. **AST Generation**: XML tree is converted to an abstract syntax tree
6. **Code Generation**: AST is rendered as formatted C code with syntax highlighting
7. **Display**: Results are shown in a custom IDA Pro viewer with interactive features

```mermaid
sequenceDiagram
    participant User
    participant "IDA Pro"
    participant "blc Plugin"
    participant "Ghidra Engine"
    participant "AST Processor"
    participant "Code Viewer"
    
    User->>+"IDA Pro": Select function
    "IDA Pro"->>+"blc Plugin": decompile_at()
    "blc Plugin"->>+"Ghidra Engine": do_decompile()
    "Ghidra Engine"->>+"Ghidra Engine": Process with SLEIGH
    "Ghidra Engine"-->>-"blc Plugin": Packed XML result
    "blc Plugin"->>+"AST Processor": build_from_packed()
    "AST Processor"->>+"AST Processor": Generate AST
    "AST Processor"-->>-"blc Plugin": Function AST
    "blc Plugin"->>+"Code Viewer": Display C code
    "Code Viewer"-->>-User: Interactive source view
```

**Decompilation Sequence Flow**

Sources: [plugin.cc:1267-1400](), [run.cc:284-387](), [xml_tree.cc:602-609](), [ast.cc:892-916]()

---

