<!-- source: DeepWiki mcp.deepwiki.com · repo plasma-disassembler/plasma · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to PLASMA, an interactive disassembler that converts machine code into human-readable pseudo-C code with colored syntax highlighting. It covers the system's core purpose, architecture support, user interface modes, and main processing capabilities.

For detailed installation instructions, see [Installation](#2.1). For comprehensive usage information, see [User Guide](#3). For in-depth technical architecture details, see [Core Architecture](#4).

## System Purpose

PLASMA is an interactive reverse engineering tool designed to analyze binary executables and convert machine code into more readable pseudo-C representations. The system provides multiple interaction modes including a console interface, visual mode, and Python scripting API for automated analysis tasks.

The core functionality centers around disassembly, control flow analysis, function detection, and pseudo-code generation. PLASMA supports multiple processor architectures and binary formats, making it suitable for analyzing executables from different platforms and environments.

**Sources:** [README.md:1-81]()

## Architecture and Format Support

PLASMA provides comprehensive support for multiple processor architectures and binary file formats through a modular design:

| Component | Supported Options |
|-----------|------------------|
| **Architectures** | x86 (32-bit), x86_64 (64-bit), ARM (32-bit), AArch64 (64-bit), MIPS (32-bit), MIPS64 (64-bit) |
| **File Formats** | ELF (Linux/Unix), PE (Windows), RAW (firmware/embedded) |
| **Disassembly Engine** | Capstone multi-architecture disassembler |

```mermaid
graph TB
    subgraph "FileFormats" ["File Format Support"]
        ELF["ELF Loader"]
        PE["PE Loader"] 
        RAW["RAW Loader"]
    end
    
    subgraph "ArchSupport" ["Architecture Modules"]
        X86["x86 Module<br/>(C + Python)"]
        ARM["ARM Module<br/>(C + Python)"]
        MIPS["MIPS Module<br/>(C + Python)"]
    end
    
    subgraph "CoreEngine" ["Core Processing"]
        CAPSTONE["Capstone<br/>Disassembler"] 
        ANALYZER["Background<br/>Analyzer"]
        DATABASE["Symbol/Function<br/>Database"]
    end
    
    ELF --> CAPSTONE
    PE --> CAPSTONE  
    RAW --> CAPSTONE
    
    CAPSTONE --> X86
    CAPSTONE --> ARM
    CAPSTONE --> MIPS
    
    X86 --> ANALYZER
    ARM --> ANALYZER
    MIPS --> ANALYZER
    
    ANALYZER --> DATABASE
```

**Sources:** [README.md:12-14]()

## User Interface Modes

PLASMA provides three primary interaction modes, each designed for different use cases:

```mermaid
graph TD
    PLASMA["plasma executable"] --> CONSOLE["Interactive Console"]
    PLASMA --> VISUAL["Visual Mode"]
    PLASMA --> SCRIPT["Python Scripting"]
    
    CONSOLE --> COMMANDS["Console Commands<br/>(v, dump, x, py)"]
    VISUAL --> WIDGETS["Disasmbox Widgets<br/>Split Windows"]
    SCRIPT --> API["Python API<br/>(set_function, add_symbol)"]
    
    COMMANDS --> PSEUDOC["Pseudo-C Output"]
    WIDGETS --> NAVIGATION["Code Navigation<br/>Inline Editing"]
    API --> ANALYSIS["Automated Analysis"]
    
    VISUAL --> CONSOLE
    CONSOLE --> VISUAL
```

### Console Mode
The interactive console serves as the primary command interface, supporting:
- Function analysis commands (`v main`)
- Assembly and decompilation output (`dump`, `x`)
- Python script execution (`py !script.py`)
- Mode switching to visual interface

### Visual Mode  
A curses-based interface providing:
- Split-window code display
- Interactive navigation with tab completion
- Inline comment editing
- Control flow graph manipulation

### Python API
Scripting interface enabling:
- Automated analysis workflows
- Custom analysis scripts
- Symbol and function manipulation
- Integration with external tools

**Sources:** [README.md:54-81]()

## Core Processing Pipeline

PLASMA processes binary files through a structured analysis pipeline that transforms raw machine code into structured pseudo-C output:

```mermaid
graph LR
    subgraph "Input" ["Binary Input"]
        BINARY["Binary File<br/>(ELF/PE/RAW)"]
    end
    
    subgraph "Loading" ["File Loading"]
        PARSER["Format Parser"]
        SYMBOLS["Symbol Loader"]
    end
    
    subgraph "Analysis" ["Code Analysis"]  
        DISASM["Capstone<br/>Disassembler"]
        FLOWANALYSIS["Control Flow<br/>Analysis"]
        FUNCDETECT["Function<br/>Detection"]
    end
    
    subgraph "Generation" ["Output Generation"]
        ASTGEN["AST Generator"]
        CFGBUILDER["CFG Builder"] 
        FORMATTER["Output Formatter"]
    end
    
    subgraph "Output" ["Final Output"]
        PSEUDOC["Colored Pseudo-C<br/>Code"]
    end
    
    BINARY --> PARSER
    PARSER --> SYMBOLS
    SYMBOLS --> DISASM
    DISASM --> FLOWANALYSIS
    FLOWANALYSIS --> FUNCDETECT
    FUNCDETECT --> ASTGEN
    ASTGEN --> CFGBUILDER
    CFGBUILDER --> FORMATTER
    FORMATTER --> PSEUDOC
```

The pipeline operates through several key stages:

1. **Binary Loading**: File format detection and parsing of sections, symbols, and metadata
2. **Disassembly**: Capstone-based instruction decoding for the target architecture  
3. **Analysis**: Control flow analysis, function boundary detection, and data type inference
4. **Graph Construction**: Control flow graph building with loop detection and simplification
5. **Code Generation**: AST-based pseudo-C generation with architecture-specific optimizations

**Sources:** [README.md:6-8]()

## Key System Components

The following core components work together to provide PLASMA's functionality:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Global Context** | System state and configuration management | Central coordination hub |
| **Background Analyzer** | Threaded analysis processing | `threading.Thread` based |
| **API Layer** | High-level operation interface | Python API for user/script interaction |
| **Database** | Symbol, function, and cross-reference storage | Persistent analysis results |
| **Memory Manager** | Type tracking and memory region handling | Binary layout management |

### Analysis Capabilities

PLASMA provides several automated analysis features:

- **Control Flow Analysis**: Identifies program flow paths and constructs control flow graphs
- **Function Detection**: Automatically identifies function boundaries and calling conventions  
- **Symbol Resolution**: Resolves static and dynamic symbols including PLT/GOT entries
- **Data Type Detection**: Infers data types and structures from usage patterns
- **Cross-Reference Analysis**: Tracks function calls, data references, and jump targets

### Scripting and Automation

The Python API enables custom analysis through built-in scripts:

- `strings.py`: Extract and display all strings from the binary
- `xrefsto.py`: Generate call graphs for specified functions  
- `crypto.py`: Detect cryptographic constants and algorithms
- `asm.py`: Assemble code using the Keystone engine
- `disasm.py`: Disassemble hexadecimal instruction sequences

**Sources:** [README.md:69-81]()

## Development Status

PLASMA is actively developed with ongoing improvements to architecture support and analysis capabilities. The system maintains backward compatibility concerns regarding database format changes until structure and type definition systems are fully implemented.

Current development focuses on:
- Enhanced ARM and MIPS architecture support (currently partial)
- Improved structure and type definition systems
- Database format stabilization
- Extended analysis algorithm development

**Sources:** [README.md:4-5](), [README.md:17-18]()

---

