<!-- source: DeepWiki mcp.deepwiki.com · repo wwwg/wasmdec · page 4 Core Decompilation Engine · fetched 2026-11-16 -->

# Core Decompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompiler/Decompiler.cc](src/decompiler/Decompiler.cc)
- [src/decompiler/Decompiler.h](src/decompiler/Decompiler.h)
- [src/decompiler/DisasmConfig.h](src/decompiler/DisasmConfig.h)
- [src/decompiler/MultiDecompiler.cc](src/decompiler/MultiDecompiler.cc)
- [src/decompiler/MultiDecompiler.h](src/decompiler/MultiDecompiler.h)

</details>



The core decompilation engine contains the fundamental components responsible for converting WebAssembly modules into C source code. This system handles the parsing of WebAssembly binaries, text formats, and asm.js files, then orchestrates their transformation into readable C code.

For information about the command-line interface that drives these components, see [Command Line Interface](#5.1). For details about the expression processing and code generation subsystems, see [Expression Processing](#4.3) and [Code Generation](#4.4).

## Core Components Overview

The decompilation engine consists of two primary orchestrator classes and their supporting configuration system:

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `Decompiler` | Single WebAssembly module processing | [src/decompiler/Decompiler.h]() |
| `MultiDecompiler` | Multi-file orchestration and coordination | [src/decompiler/MultiDecompiler.h]() |
| `DisasmConfig` | Configuration management for decompilation options | [src/decompiler/DisasmConfig.h]() |

```mermaid
graph TB
    subgraph "Input Processing"
        WASM["WebAssembly Binary<br/>(.wasm)"]
        WAST["WebAssembly Text<br/>(.wast)"]
        ASMJS["Asm.js Files<br/>(.js)"]
    end
    
    subgraph "Core Engine Components"
        MD["MultiDecompiler<br/>Multi-file orchestration"]
        D["Decompiler<br/>Single module processing"]
        DC["DisasmConfig<br/>Configuration management"]
        DCX["DecompilerCtx<br/>Context state"]
    end
    
    subgraph "Processing Systems"
        PARSER["Parser System<br/>WasmBinaryBuilder, SExpressionParser"]
        CONVERT["Conversion System<br/>Expression → C translation"]
        EMIT["Emitter System<br/>Code generation"]
    end
    
    subgraph "Output"
        CCODE["C Source Code<br/>Functions, globals, exports"]
    end
    
    WASM --> MD
    WAST --> MD
    ASMJS --> MD
    
    MD --> D
    DC --> D
    DCX --> D
    
    D --> PARSER
    D --> CONVERT
    D --> EMIT
    
    EMIT --> CCODE
    
    MD --> CCODE
```

**Component Relationship Diagram**

Sources: [src/decompiler/Decompiler.h:17-42](), [src/decompiler/MultiDecompiler.h:8-21](), [src/decompiler/DisasmConfig.h:11-25]()

## Single File Decompilation

The `Decompiler` class handles the processing of individual WebAssembly modules. It manages the entire pipeline from binary parsing through C code emission.

### Core Decompiler Structure

```mermaid
classDiagram
    class Decompiler {
        +wasm::Module module
        +vector~char~ binary
        +Emitter emit
        +DisasmMode mode
        +DecompilerCtx* dctx
        +decompile()
        +getEmittedCode() string
        +failed() bool
        +dumpMemory() vector~char~
        +dumpTable() vector~char~
        -functionPreface string
        -parserFailed bool
        -isDebug bool
        -emitExtraData bool
    }
    
    class DisasmConfig {
        +bool debug
        +bool extra
        +bool includePreamble
        +string fnPreface
        +DisasmMode mode
    }
    
    class DecompilerCtx {
        <<context management>>
    }
    
    class Emitter {
        +preamble()
        +getCode() string
    }
    
    Decompiler --> DisasmConfig
    Decompiler --> DecompilerCtx
    Decompiler --> Emitter
```

**Decompiler Class Structure**

The `Decompiler` constructor performs format detection and parsing based on the `DisasmMode` specified in the configuration. It supports three input formats:

- **WebAssembly Binary**: Uses `wasm::WasmBinaryBuilder` for parsing [src/decompiler/Decompiler.cc:26-38]()
- **WebAssembly Text**: Uses `SExpressionParser` and `SExpressionWasmBuilder` [src/decompiler/Decompiler.cc:41-54]()
- **Asm.js**: Uses `Asm2WasmPreProcessor` and `Asm2WasmBuilder` (when compiled with `ASM_JS_DECOMP`) [src/decompiler/Decompiler.cc:59-84]()

### Decompilation Process Flow

```mermaid
flowchart TD
    START["Decompiler Constructor"]
    CONFIG["Process DisasmConfig"]
    PREAMBLE{"Include Preamble?"}
    EMIT_PREAMBLE["emit.preamble()"]
    FORMAT["Detect Format Mode"]
    
    subgraph "Format-Specific Parsing"
        WASM_PARSE["WasmBinaryBuilder.read()"]
        WAST_PARSE["SExpressionParser +<br/>SExpressionWasmBuilder"]
        ASMJS_PARSE["Asm2WasmPreProcessor +<br/>Asm2WasmBuilder"]
    end
    
    CTX_INIT["Initialize DecompilerCtx"]
    DECOMP_START["decompile() called"]
    
    subgraph "Code Generation Pipeline"
        GLOBALS["Process module.globals"]
        FUNCTIONS["Process module.functions"] 
        EXPORTS["Process module.exports"]
    end
    
    OUTPUT["getEmittedCode()"]
    
    START --> CONFIG
    CONFIG --> PREAMBLE
    PREAMBLE -->|Yes| EMIT_PREAMBLE
    PREAMBLE -->|No| FORMAT
    EMIT_PREAMBLE --> FORMAT
    
    FORMAT -->|Wasm| WASM_PARSE
    FORMAT -->|Wast| WAST_PARSE
    FORMAT -->|AsmJs| ASMJS_PARSE
    
    WASM_PARSE --> CTX_INIT
    WAST_PARSE --> CTX_INIT
    ASMJS_PARSE --> CTX_INIT
    
    CTX_INIT --> DECOMP_START
    
    DECOMP_START --> GLOBALS
    GLOBALS --> FUNCTIONS
    FUNCTIONS --> EXPORTS
    
    EXPORTS --> OUTPUT
```

**Single File Decompilation Process**

Sources: [src/decompiler/Decompiler.cc:11-171](), [src/decompiler/Decompiler.cc:172-270]()

## Multi-File Processing

The `MultiDecompiler` class orchestrates the processing of multiple WebAssembly files, coordinating their individual decompilation and combining the results into a unified output.

### Multi-File Orchestration

```mermaid
sequenceDiagram
    participant Client
    participant MD as MultiDecompiler
    participant D1 as Decompiler(file1)
    participant D2 as Decompiler(file2)
    participant DN as Decompiler(fileN)
    
    Client->>MD: MultiDecompiler(infiles, config)
    
    loop For each input file
        MD->>MD: readFile(path)
        MD->>MD: getDisasmMode(extension)
        MD->>MD: getEverythingButFileExt(prefix)
        
        Note over MD: Create file-specific config<br/>with function prefix
        
        MD->>D1: new Decompiler(thisConf, raw)
        MD->>D1: decompile()
        D1->>MD: getEmittedCode()
        
        MD->>MD: codeStream << output
    end
    
    Client->>MD: getOutput()
    MD->>Client: Combined C code
```

**Multi-File Processing Sequence**

The `MultiDecompiler` performs several key functions:

1. **File Reading**: Uses `readFile()` to load each input file into memory [src/decompiler/MultiDecompiler.cc:32-44]()
2. **Format Detection**: Uses `getDisasmMode()` to determine processing mode based on file extension [src/decompiler/MultiDecompiler.cc:19-31]()
3. **Prefix Generation**: Creates unique function prefixes using `getEverythingButFileExt()` [src/decompiler/MultiDecompiler.cc:13-18]()
4. **Coordinated Processing**: Manages preamble inclusion (only for first file) and combines outputs [src/decompiler/MultiDecompiler.cc:67-86]()

### File Extension Mapping

| Extension | `DisasmMode` | Parser Used |
|-----------|--------------|-------------|
| `.wasm` | `DisasmMode::Wasm` | `WasmBinaryBuilder` |
| `.wast` | `DisasmMode::Wast` | `SExpressionParser` |
| `.js` | `DisasmMode::AsmJs` | `Asm2WasmBuilder` |
| Other | `DisasmMode::Wasm` | Default to binary parser |

Sources: [src/decompiler/MultiDecompiler.cc:19-31]()

## Configuration and Context Management

### DisasmConfig Structure

The `DisasmConfig` class provides centralized configuration for the decompilation process:

```mermaid
graph LR
    subgraph "DisasmConfig Fields"
        DEBUG["debug: bool<br/>Enable debug output"]
        EXTRA["extra: bool<br/>Include extra metadata"]
        PREAMBLE["includePreamble: bool<br/>Add C preamble"]
        PREFIX["fnPreface: string<br/>Function name prefix"]
        MODE["mode: DisasmMode<br/>Input format type"]
    end
    
    subgraph "DisasmMode Values"
        WASM["Wasm<br/>Binary format"]
        WAST["Wast<br/>Text format"]  
        ASMJS["AsmJs<br/>JavaScript format"]
        NONE["None<br/>Default value"]
    end
    
    MODE --> WASM
    MODE --> WAST
    MODE --> ASMJS
    MODE --> NONE
```

**Configuration Structure**

The configuration system supports several usage patterns:

- **Debug Mode**: Enables verbose output during processing [src/decompiler/DisasmConfig.h:13]()
- **Extra Data**: Includes additional metadata in generated C code [src/decompiler/DisasmConfig.h:14]()
- **Function Prefixing**: Allows namespace isolation for multi-file projects [src/decompiler/DisasmConfig.h:16]()

### Context Management

The `DecompilerCtx` provides shared state management across the decompilation pipeline. It is initialized once per `Decompiler` instance and used throughout the conversion process [src/decompiler/Decompiler.cc:88](), [src/decompiler/Decompiler.cc:170]().

Sources: [src/decompiler/DisasmConfig.h:4-25](), [src/decompiler/Decompiler.cc:88](), [src/decompiler/Decompiler.cc:170]()

## Error Handling and Diagnostics

The core engine implements comprehensive error handling through several mechanisms:

### Failure Detection

```mermaid
graph TD
    PARSE_TRY["Parser Execution"]
    PARSE_CATCH["Exception Caught"]
    FAIL_CALL["fail() method"]
    PARSER_FAILED["parserFailed = true"]
    FAILED_CHECK["failed() method"]
    
    PARSE_TRY --> PARSE_CATCH
    PARSE_CATCH --> FAIL_CALL
    FAIL_CALL --> PARSER_FAILED
    PARSER_FAILED --> FAILED_CHECK
    
    MULTI_CHECK["MultiDecompiler checks<br/>d->failed()"]
    MULTI_FAIL["MultiDecompiler.failed = true"]
    
    FAILED_CHECK --> MULTI_CHECK
    MULTI_CHECK --> MULTI_FAIL
```

**Error Propagation Flow**

The error handling system includes:

- **Parser Exception Handling**: Catches exceptions from Binaryen parsers [src/decompiler/Decompiler.cc:32-37](), [src/decompiler/Decompiler.cc:48-54]()
- **Failure State Management**: Uses `parserFailed` flag to track error states [src/decompiler/Decompiler.cc:92]()
- **Multi-File Error Propagation**: `MultiDecompiler` monitors individual `Decompiler` failures [src/decompiler/MultiDecompiler.cc:77-80]()
- **Debug Output**: Provides detailed logging when debug mode is enabled [src/decompiler/Decompiler.cc:276-285]()

Sources: [src/decompiler/Decompiler.cc:32-37](), [src/decompiler/Decompiler.cc:90-93](), [src/decompiler/Decompiler.cc:286-289](), [src/decompiler/MultiDecompiler.cc:77-80]()

---

