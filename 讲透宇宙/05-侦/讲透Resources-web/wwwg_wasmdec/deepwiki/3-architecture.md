<!-- source: DeepWiki mcp.deepwiki.com · repo wwwg/wasmdec · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convert/Conversion.cc](src/convert/Conversion.cc)
- [src/convert/Conversion.h](src/convert/Conversion.h)
- [src/convert/IntermediateLocal.h](src/convert/IntermediateLocal.h)
- [src/decompiler/Decompiler.cc](src/decompiler/Decompiler.cc)
- [src/decompiler/Decompiler.h](src/decompiler/Decompiler.h)
- [src/decompiler/DisasmConfig.h](src/decompiler/DisasmConfig.h)
- [src/decompiler/MultiDecompiler.cc](src/decompiler/MultiDecompiler.cc)
- [src/decompiler/MultiDecompiler.h](src/decompiler/MultiDecompiler.h)
- [src/wasmdec.cc](src/wasmdec.cc)
- [test/disasm/switch.c](test/disasm/switch.c)

</details>



This document provides a high-level overview of wasmdec's system architecture, covering the major components, data flow, and deployment targets. For detailed documentation of specific decompilation processes, see [Core Decompilation Engine](#4). For build system specifics, see [Build System](#6).

## System Overview

Wasmdec is architected as a multi-target WebAssembly decompiler with support for multiple input formats (WASM binary, WAST text, AsmJS) and deployment environments (native CLI, web browser). The system is built around a core decompilation engine with pluggable parsers and a unified code generation pipeline.

### Overall System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["wasmdec.cc<br/>main()"]
        WEB["wasmdec.js<br/>JavaScript API"]
    end
    
    subgraph "Orchestration Layer"
        MULTI["MultiDecompiler<br/>Multi-file processing"]
        SINGLE["Decompiler<br/>Single file processing"]
    end
    
    subgraph "Core Processing Pipeline"
        CONFIG["DisasmConfig<br/>Configuration management"]
        PARSER["Format-specific parsers<br/>WasmBinaryBuilder, SExpressionParser"]
        CONVERT["Convert<br/>WASM→C translation"]
        EMIT["Emitter<br/>Code generation"]
    end
    
    subgraph "Support Components"
        CTX["Context<br/>Processing state"]
        UTILS["Utility functions<br/>File I/O, type resolution"]
    end
    
    CLI --> CONFIG
    CLI --> SINGLE
    CLI --> MULTI
    WEB --> SINGLE
    
    MULTI --> SINGLE
    SINGLE --> PARSER
    SINGLE --> CONVERT
    SINGLE --> EMIT
    
    CONFIG --> PARSER
    CONVERT --> CTX
    EMIT --> CTX
    
    UTILS --> CLI
    UTILS --> SINGLE
```

Sources: [src/wasmdec.cc:1-226](), [src/decompiler/MultiDecompiler.h:1-24](), [src/decompiler/Decompiler.h:1-44](), [src/convert/Conversion.h:1-34]()

## Core Decompilation Pipeline

The decompilation process follows a consistent pipeline regardless of input format, with format-specific parsing followed by unified conversion and emission phases.

### Decompilation Data Flow

```mermaid
flowchart TD
    subgraph "Input Processing"
        INPUT["Input files<br/>.wasm, .wast, .js"]
        DETECT["getDisasmMode()<br/>Format detection"]
        READ["readFile()<br/>Binary data loading"]
    end
    
    subgraph "Parsing Phase"
        WASM_PARSER["WasmBinaryBuilder<br/>Binary WASM parsing"]
        WAST_PARSER["SExpressionParser<br/>Text WASM parsing"]
        ASMJS_PARSER["Asm2WasmBuilder<br/>AsmJS preprocessing"]
        MODULE["wasm::Module<br/>Unified AST"]
    end
    
    subgraph "Conversion Phase"
        EXPR_PARSE["Convert::parseExpr()<br/>Expression processing"]
        TYPE_RESOLVE["Convert::resolveType()<br/>Type mapping"]
        FUNC_CONVERT["Convert::getDecl()<br/>Function declarations"]
    end
    
    subgraph "Emission Phase"
        EMITTER["Emitter<br/>Code formatting"]
        OUTPUT["C source code"]
    end
    
    INPUT --> DETECT
    DETECT --> READ
    READ --> WASM_PARSER
    READ --> WAST_PARSER
    READ --> ASMJS_PARSER
    
    WASM_PARSER --> MODULE
    WAST_PARSER --> MODULE
    ASMJS_PARSER --> MODULE
    
    MODULE --> EXPR_PARSE
    MODULE --> TYPE_RESOLVE
    MODULE --> FUNC_CONVERT
    
    EXPR_PARSE --> EMITTER
    TYPE_RESOLVE --> EMITTER
    FUNC_CONVERT --> EMITTER
    
    EMITTER --> OUTPUT
```

Sources: [src/wasmdec.cc:54-66](), [src/decompiler/Decompiler.cc:23-87](), [src/convert/Conversion.cc:1-362]()

## Multi-Target Deployment Architecture

Wasmdec supports multiple deployment targets through a shared core with target-specific interfaces and build configurations.

### Build and Deployment Targets

```mermaid
graph LR
    subgraph "Source Components"
        CORE_SRC["Core C++ classes<br/>Decompiler, Convert, Emitter"]
        CLI_SRC["CLI entry point<br/>wasmdec.cc::main()"]
        API_SRC["C API wrapper<br/>wasm_api.cc"]
        JS_SRC["JavaScript interface<br/>wasmdec.js"]
    end
    
    subgraph "Build Targets"
        NATIVE["Native Build<br/>g++ compilation"]
        EMSCRIPTEN["Emscripten Build<br/>em++ to WASM"]
    end
    
    subgraph "Runtime Environments"
        CLI_ENV["Command Line<br/>Unix systems"]
        BROWSER_ENV["Web Browser<br/>JavaScript + WASM"]
        NODE_ENV["Node.js<br/>Server-side JS"]
    end
    
    CORE_SRC --> NATIVE
    CORE_SRC --> EMSCRIPTEN
    CLI_SRC --> NATIVE
    API_SRC --> EMSCRIPTEN
    JS_SRC --> EMSCRIPTEN
    
    NATIVE --> CLI_ENV
    EMSCRIPTEN --> BROWSER_ENV
    EMSCRIPTEN --> NODE_ENV
```

Sources: [src/wasmdec.cc:1-226](), Build system inferred from web interface references

## Key Component Classes

### Configuration and Context Management

The system uses several key classes to manage configuration and processing state:

| Class | Purpose | Key Members |
|-------|---------|-------------|
| `DisasmConfig` | Configuration container | `debug`, `extra`, `mode`, `fnPreface` |
| `Context` | Processing state for expressions | Function and module references |
| `DecompilerCtx` | Shared decompiler state | Cross-function context |

```mermaid
classDiagram
    class DisasmConfig {
        +bool debug
        +bool extra
        +DisasmMode mode
        +string fnPreface
        +bool includePreamble
    }
    
    class Context {
        +wasm::Function* fn
        +wasm::Module* module
        +DecompilerCtx* dctx
        +bool isGlobal
        +bool functionLevelExpression
    }
    
    class DecompilerCtx {
        +shared state
    }
    
    DisasmConfig --> Context
    Context --> DecompilerCtx
```

Sources: [src/decompiler/DisasmConfig.h:1-27](), [src/wasm/WasmContext.h]() (referenced), [src/decompiler/DecompilerCtx.h]() (referenced)

### Core Processing Classes

```mermaid
classDiagram
    class Decompiler {
        +wasm::Module module
        +vector~char~ binary
        +Emitter emit
        +decompile()
        +getEmittedCode()
        +dumpMemory()
        +dumpTable()
    }
    
    class MultiDecompiler {
        +vector~string~ infiles
        +stringstream codeStream
        +bool failed
        +getOutput()
    }
    
    class Convert {
        +parseExpr(Context*, Expression*)$
        +resolveType(wasm::Type)$
        +getDecl(Function*)$
        +getBinOperator(string, BinaryOp, string)$
    }
    
    MultiDecompiler --> Decompiler
    Decompiler --> Convert
```

Sources: [src/decompiler/Decompiler.h:1-44](), [src/decompiler/MultiDecompiler.h:1-24](), [src/convert/Conversion.h:1-34]()

## Expression Processing Architecture

The expression processing system uses a recursive descent parser with type-specific handlers for different WASM expression types.

### Expression Parser Dispatch

```mermaid
graph TD
    subgraph "Parser Entry Points"
        MAIN_PARSE["Convert::parseExpr()<br/>Main dispatcher"]
        EXPR_PARSER["wasmdec::parsers::expression<br/>Type-based routing"]
    end
    
    subgraph "Expression Type Handlers"
        BINARY["Binary operation handlers<br/>getBinOperator()"]
        UNARY["Unary operation handlers<br/>getUnary()"]
        CONTROL["Control flow handlers<br/>if, loop, block"]
        MEMORY["Memory operation handlers<br/>load, store"]
        CALL["Function call handlers<br/>call, call_indirect"]
        CONST["Constant handlers<br/>i32.const, f64.const"]
    end
    
    subgraph "Utility Functions"
        TYPE_RES["resolveType()<br/>WASM→C type mapping"]
        LOCAL_NAME["getLocal()<br/>Variable naming"]
        FUNC_NAME["getFName()<br/>Function naming"]
    end
    
    MAIN_PARSE --> EXPR_PARSER
    EXPR_PARSER --> BINARY
    EXPR_PARSER --> UNARY
    EXPR_PARSER --> CONTROL
    EXPR_PARSER --> MEMORY
    EXPR_PARSER --> CALL
    EXPR_PARSER --> CONST
    
    BINARY --> TYPE_RES
    UNARY --> TYPE_RES
    CALL --> FUNC_NAME
    MEMORY --> LOCAL_NAME
```

Sources: [src/convert/Conversion.cc:3-7](), [src/convert/Conversion.cc:21-149](), [src/convert/Conversion.cc:150-171](), [src/parsers/parser.h]() (referenced)

## Multi-File Processing

The `MultiDecompiler` class orchestrates processing of multiple input files with function name prefixing to avoid conflicts.

### Multi-File Orchestration Flow

```mermaid
sequenceDiagram
    participant CLI as "wasmdec.cc::main()"
    participant MULTI as "MultiDecompiler"
    participant DECOMP as "Decompiler"
    participant EMIT as "Emitter"
    
    CLI->>MULTI: multiDecompile()
    MULTI->>MULTI: Configure fnPreface per file
    
    loop For each input file
        MULTI->>DECOMP: new Decompiler(config, data)
        DECOMP->>DECOMP: decompile()
        DECOMP->>EMIT: Code generation
        EMIT-->>DECOMP: Generated code
        DECOMP-->>MULTI: getEmittedCode()
        MULTI->>MULTI: Append to codeStream
    end
    
    MULTI-->>CLI: getOutput()
    CLI->>CLI: writeFile(outfile, output)
```

Sources: [src/wasmdec.cc:126-139](), [src/decompiler/MultiDecompiler.cc:46-90]()

## File Format Support

The system supports three input formats through a unified interface with format-specific parsing:

| Format | Extension | Parser Class | Entry Point |
|--------|-----------|--------------|-------------|
| WASM Binary | `.wasm` | `WasmBinaryBuilder` | [Decompiler.cc:26-38]() |
| WASM Text | `.wast` | `SExpressionParser` | [Decompiler.cc:40-55]() |
| AsmJS | `.js` | `Asm2WasmBuilder` | [Decompiler.cc:59-84]() |

All formats are converted to a unified `wasm::Module` AST before processing through the common conversion pipeline.

Sources: [src/wasmdec.cc:54-66](), [src/decompiler/Decompiler.cc:23-87]()

---

