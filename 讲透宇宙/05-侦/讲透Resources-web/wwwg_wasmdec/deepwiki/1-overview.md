<!-- source: DeepWiki mcp.deepwiki.com · repo wwwg/wasmdec · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to wasmdec, a WebAssembly to C decompiler system. It covers the system's purpose, core capabilities, architecture, and deployment options. For detailed usage instructions, see [Getting Started](#2). For in-depth technical details about the decompilation process, see [Core Decompilation Engine](#4).

## Purpose and Scope

wasmdec is a cross-platform decompiler that converts WebAssembly binaries (`.wasm`), WebAssembly text format (`.wast`), and Asm.js files (`.js`) into readable C code. The system provides both command-line and web-based interfaces, enabling reverse engineering, analysis, and understanding of WebAssembly modules across different deployment environments.

## System Architecture

The following diagram shows wasmdec's high-level architecture and how the major code components interact:

**wasmdec System Architecture**
```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["wasmdec.cc<br/>CLI Application"]
        WEB["wasmdec.js<br/>Web Interface"]
        API["wasm_api.cc<br/>C/WASM API"]
    end
    
    subgraph "Core Engine"
        MULTI["MultiDecompiler<br/>Multi-file orchestration"]
        DECOMP["Decompiler<br/>Single module processing"]
        PARSER["Expression parsers<br/>parseExpr system"]
        CONVERT["Convert utilities<br/>WASM-to-C translation"]
    end
    
    subgraph "Build System"
        MAKEFILE["Makefile<br/>Native & WASM builds"]
        INSTALL["install.sh<br/>Release deployment"]
    end
    
    subgraph "Input Formats"
        WASM_IN[".wasm files"]
        WAST_IN[".wast files"] 
        JS_IN[".js files"]
    end
    
    subgraph "Output"
        C_OUT["C code output"]
        MEMDUMP["Memory dumps"]
    end
    
    CLI --> MULTI
    CLI --> DECOMP
    WEB --> API
    API --> DECOMP
    
    MULTI --> DECOMP
    DECOMP --> PARSER
    DECOMP --> CONVERT
    
    WASM_IN --> CLI
    WAST_IN --> CLI
    JS_IN --> CLI
    WASM_IN --> WEB
    
    CLI --> C_OUT
    CLI --> MEMDUMP
    WEB --> C_OUT
    
    MAKEFILE --> CLI
    MAKEFILE --> WEB
    MAKEFILE --> API
```

Sources: [README.md:1-79]()

## Core Capabilities

wasmdec supports three primary input formats and provides multiple interaction modes:

| Input Format | Description | Processing Method |
|--------------|-------------|-------------------|
| WebAssembly Binary (`.wasm`) | Compiled WebAssembly modules | Binary parsing via Binaryen |
| WebAssembly Text (`.wast`) | Human-readable S-expression format | S-expression parsing |
| Asm.js (`.js`) | JavaScript subset for WebAssembly | JavaScript parsing |

The system can process single files through the `Decompiler` class or multiple files simultaneously using `MultiDecompiler`, which handles module prefixing to prevent naming conflicts.

Sources: [README.md:64-78]()

## Decompilation Pipeline

The following diagram illustrates the core decompilation pipeline with specific code components:

**Decompilation Pipeline Flow**
```mermaid
flowchart TD
    subgraph "Input Processing"
        INPUT["Input Files<br/>.wasm/.wast/.js"]
        CONFIG["DisasmConfig<br/>debug/extra/memdump flags"]
    end
    
    subgraph "Format Detection"
        DETECT["getDisasmMode()<br/>Format identification"]
    end
    
    subgraph "Parsing Stage"
        WASM_PARSER["WasmBinaryBuilder<br/>Binary WASM parsing"]
        SEXPR_PARSER["SExpressionParser<br/>Text WASM parsing"]
        JS_PARSER["JavaScript parser<br/>Asm.js handling"]
    end
    
    subgraph "Expression Processing"
        EXPR_MAIN["parsers::expression<br/>Central expression dispatcher"]
        BINARY_PARSER["binary parser<br/>Arithmetic operations"]
        CONTROL_PARSER["if/loop/block parsers<br/>Control flow"]
        MEMORY_PARSER["load/store parsers<br/>Memory operations"]
        CALL_PARSER["call parsers<br/>Function calls"]
    end
    
    subgraph "Code Generation"
        CONVERT_UTIL["Convert utilities<br/>WASM-to-C translation"]
        EMITTER["Emitter system<br/>Code formatting"]
        OUTPUT_C["C code output"]
    end
    
    INPUT --> CONFIG
    CONFIG --> DETECT
    DETECT --> WASM_PARSER
    DETECT --> SEXPR_PARSER
    DETECT --> JS_PARSER
    
    WASM_PARSER --> EXPR_MAIN
    SEXPR_PARSER --> EXPR_MAIN
    JS_PARSER --> EXPR_MAIN
    
    EXPR_MAIN --> BINARY_PARSER
    EXPR_MAIN --> CONTROL_PARSER
    EXPR_MAIN --> MEMORY_PARSER
    EXPR_MAIN --> CALL_PARSER
    
    BINARY_PARSER --> CONVERT_UTIL
    CONTROL_PARSER --> CONVERT_UTIL
    MEMORY_PARSER --> CONVERT_UTIL
    CALL_PARSER --> CONVERT_UTIL
    
    CONVERT_UTIL --> EMITTER
    EMITTER --> OUTPUT_C
```

Sources: [README.md:8-24]()

## Deployment Targets

wasmdec supports multiple deployment configurations through its build system:

| Target | Build Command | Output | Use Case |
|--------|---------------|--------|----------|
| Native CLI | `make all` | `wasmdec` executable | Command-line decompilation |
| WebAssembly Module | `make wasm` | `wasmdec.wasm` + `wasmdec.js` | Browser integration |
| Release Package | `make` + `install.sh` | System installation | Distribution |

The system demonstrates self-hosting capability - wasmdec can decompile its own WebAssembly build back to C code, as shown in the examples directory.

Sources: [README.md:32-35](), [README.md:48-62]()

## Key Features

### Multi-File Processing
The `MultiDecompiler` class handles multiple input files simultaneously, automatically prefixing function names by module to prevent conflicts when decompiling multiple WebAssembly modules into a single C output file.

### Configurable Output Modes
- **Extra mode** (`-e`): Includes raw WebAssembly function names and parameter information as comments
- **Memory dump mode** (`-m`): Exports binary memory and table data to disk
- **Debug mode** (`-d`): Provides verbose processing information

### Real-World Compatibility
wasmdec has been tested with production WebAssembly binaries including:
- Game engines (diep.io)
- Signal processing libraries (WebDSP)
- Self-compilation (wasmdec itself)

Sources: [README.md:69-77](), [README.md:25-43]()

---

