# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [src/wasmdec.cc](src/wasmdec.cc)
- [test/disasm/switch.c](test/disasm/switch.c)

</details>



This document guides you through installing wasmdec and performing your first WebAssembly to C decompilation. It covers the essential steps to get the tool running and demonstrates basic usage patterns with command-line examples.

For detailed information about wasmdec's internal architecture, see [Architecture](#3). For comprehensive CLI reference, see [Command Line Interface](#5.1). For web browser usage, see [JavaScript/WebAssembly Interface](#5.2).

## Installation

### Quick Installation with Release Packages

The fastest way to get started is using pre-built release packages:

1. Download the appropriate tarball for your operating system from the releases page
2. Extract the package and run the installation script as root:
   ```bash
   sudo ./install.sh
   ```

The installation script uses platform-specific paths defined in the [Makefile:58-63]():
- Linux: installs to `/usr/bin/wasmdec`
- macOS: installs to `/usr/local/bin/wasmdec`

### Manual Installation from Source

For development or custom builds, you can compile wasmdec manually:

```bash
git clone https://github.com/wwwg/wasmdec.git --recursive
cd wasmdec
sudo make all
```

The recursive clone is essential as wasmdec depends on the binaryen submodule for WebAssembly parsing capabilities.

**Installation Workflow**
```mermaid
flowchart TD
    START["Start Installation"]
    CHOICE{"Installation Method?"}
    
    RELEASE["Download Release Package"]
    EXTRACT["Extract Tarball"]
    INSTALL_SCRIPT["Run sudo ./install.sh"]
    
    CLONE["git clone --recursive"]
    BUILD_DEPS["make binaryen"]
    INSTALL_DEPS["make installBinaryen"]
    BUILD_MAIN["make default"]
    INSTALL_MAIN["make install"]
    
    VERIFY["Verify: wasmdec --version"]
    DONE["Ready to Use"]
    
    START --> CHOICE
    CHOICE -->|"Release Package"| RELEASE
    CHOICE -->|"From Source"| CLONE
    
    RELEASE --> EXTRACT
    EXTRACT --> INSTALL_SCRIPT
    INSTALL_SCRIPT --> VERIFY
    
    CLONE --> BUILD_DEPS
    BUILD_DEPS --> INSTALL_DEPS
    INSTALL_DEPS --> BUILD_MAIN
    BUILD_MAIN --> INSTALL_MAIN
    INSTALL_MAIN --> VERIFY
    
    VERIFY --> DONE
```

Sources: [Makefile:66-70](), [README.md:48-62]()

## Basic Usage

Once installed, wasmdec follows a simple command pattern:

```bash
wasmdec -o output.c input.wasm
```

The core workflow involves three key components from the codebase:

1. **File Reading**: The `readFile()` function [src/wasmdec.cc:22-34]() loads input files into memory
2. **Format Detection**: `getDisasmMode()` [src/wasmdec.cc:54-66]() determines the input format based on file extension
3. **Decompilation**: Either `Decompiler` for single files or `MultiDecompiler` for multiple files [src/wasmdec.cc:113-139]()

**Basic Usage Flow**
```mermaid
flowchart LR
    INPUT["Input File<br/>.wasm/.wast/.js"]
    CMD["wasmdec Command"]
    DETECT["getDisasmMode()"]
    CONFIG["DisasmConfig"]
    DECOMP["Decompiler/MultiDecompiler"]
    OUTPUT["Output C File"]
    
    INPUT --> CMD
    CMD --> DETECT
    DETECT --> CONFIG
    CONFIG --> DECOMP
    DECOMP --> OUTPUT
    
    DETECT -.-> WASM["DisasmMode::Wasm"]
    DETECT -.-> WAST["DisasmMode::Wast"] 
    DETECT -.-> ASMJS["DisasmMode::AsmJs"]
```

Sources: [src/wasmdec.cc:140-226](), [src/wasmdec.cc:54-66]()

## Command Line Options

The CLI uses the `cxxopts` library for argument parsing [src/wasmdec.cc:10]() and supports these primary options:

| Option | Long Form | Description | Default |
|--------|-----------|-------------|---------|
| `-o` | `--output` | Specify output C file | `out.c` |
| `-d` | `--debug` | Enable debug output | disabled |
| `-e` | `--extra` | Include extra function information | disabled |
| `-m` | `--memdump` | Dump memory instead of decompiling | disabled |
| `-v` | `--version` | Print version information | - |
| `-h` | `--help` | Display usage help | - |

### Option Processing

The main function [src/wasmdec.cc:140-226]() processes these options through several helper functions:

- `enableDebugging()` [src/wasmdec.cc:71-73]() sets the global `debugging` flag
- `enableExtra()` [src/wasmdec.cc:74-76]() enables extra output mode
- `enableMemdump()` [src/wasmdec.cc:77-79]() switches to memory dumping mode

**Command Line Processing Flow**
```mermaid
flowchart TD
    ARGS["Command Line Arguments"]
    PARSE["cxxopts::Options.parse()"]
    VERSION{"--version?"}
    HELP{"--help?"}
    
    FLAGS["Process Flags<br/>enableDebugging()<br/>enableExtra()<br/>enableMemdump()"]
    
    INPUTS["Parse Input Files<br/>positional arguments"]
    SINGLE{"Single File?"}
    
    MULTI_DECOMP["multiDecompile()"]
    SINGLE_DECOMP["decompile(Decompiler*)"]
    MEMDUMP_FLOW["performMemdump()"]
    
    MEMDUMP{"--memdump?"}
    
    ARGS --> PARSE
    PARSE --> VERSION
    VERSION -->|"Yes"| HELP
    VERSION -->|"No"| HELP
    HELP -->|"Yes"| FLAGS
    HELP -->|"No"| FLAGS
    
    FLAGS --> INPUTS
    INPUTS --> MEMDUMP
    MEMDUMP -->|"Yes"| MEMDUMP_FLOW
    MEMDUMP -->|"No"| SINGLE
    
    SINGLE -->|"Yes"| SINGLE_DECOMP
    SINGLE -->|"No"| MULTI_DECOMP
```

Sources: [src/wasmdec.cc:141-155](), [src/wasmdec.cc:169-179](), [src/wasmdec.cc:180-200]()

## Supported File Formats

The `getDisasmMode()` function [src/wasmdec.cc:54-66]() automatically detects input format based on file extensions:

- **`.wasm`**: Binary WebAssembly format (`DisasmMode::Wasm`)
- **`.wast`**: WebAssembly text format (`DisasmMode::Wast`) 
- **`.js`**: Asm.js format (`DisasmMode::AsmJs`)

Each format is processed through the same decompilation pipeline but with different parsing front-ends provided by the binaryen library.

## Simple Example

Here's a complete example showing the transformation from WebAssembly to C:

**Input WebAssembly** (example.wast):
```wasm
(module
    (func $addTwo (param i32 i32) (result i32)
        (return
            (i32.add (get_local 0) (get_local 1))
        )
    )
    (export "addTwo" $addTwo)
)
```

**Command**:
```bash
wasmdec -o example.c example.wast
```

**Generated C Output**:
```c
int fn_addTwo(int arg0, int arg1) {
    return arg0 + arg1;
}
```

The decompiler generates a complete C file with necessary includes and type definitions, as shown in the test output [test/disasm/switch.c:1-26]().

Sources: [README.md:8-24](), [test/disasm/switch.c:1-26]()

## Multi-File Processing

For projects with multiple WebAssembly modules, wasmdec supports batch processing:

```bash
wasmdec -o combined.c module1.wasm module2.wasm module3.wasm
```

When multiple input files are detected [src/wasmdec.cc:190-195](), the system uses `MultiDecompiler` [src/wasmdec.cc:126-139]() which:

1. Processes each module independently
2. Prefixes function names by module to avoid conflicts
3. Combines output into a single C file

## Next Steps

Now that you have wasmdec installed and understand basic usage:

- Explore advanced CLI options in [Command Line Interface](#5.1)
- Learn about the web interface in [JavaScript/WebAssembly Interface](#5.2)
- Understand the internal architecture in [Architecture](#3)
- See practical examples in [Examples and Test Cases](#8)
- Review the decompilation engine details in [Core Decompilation Engine](#4)

Sources: [src/wasmdec.cc](), [Makefile](), [README.md]()

---

# Page: Architecture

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

# Page: Core Decompilation Engine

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

# Page: Single File Decompiler

# Single File Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompiler/Decompiler.cc](src/decompiler/Decompiler.cc)
- [src/decompiler/Decompiler.h](src/decompiler/Decompiler.h)

</details>



The Single File Decompiler is the core component responsible for processing individual WebAssembly modules and converting them to C code. This component handles the complete decompilation pipeline for a single input file, from parsing WebAssembly binaries to generating formatted C output.

For handling multiple files simultaneously, see [Multi-File Processing](#4.2). For details on the expression parsing subsystem, see [Expression Processing](#4.3). For code emission details, see [Code Generation](#4.4).

## Class Overview

The `Decompiler` class serves as the primary orchestrator for single-file decompilation operations. It manages the entire process from input parsing through code generation.

### Core Class Structure

```mermaid
classDiagram
    class Decompiler {
        +Module module
        +vector~char~ binary
        +Emitter emit
        +DisasmMode mode
        +DecompilerCtx* dctx
        +Decompiler(DisasmConfig, vector~char~*)
        +Decompiler(DisasmConfig, vector~char~)
        +void decompile()
        +string getEmittedCode()
        +bool failed()
        +vector~char~ dumpMemory()
        +vector~char~ dumpTable()
        -void fail()
        -bool parserFailed
        -bool isDebug
        -bool emitExtraData
        -string functionPreface
    }
    
    class DisasmConfig {
        +bool includePreamble
        +string fnPreface
        +bool debug
        +bool extra
        +DisasmMode mode
    }
    
    class Emitter {
        +void preamble()
        +void comment(string)
        +string getCode()
    }
    
    class DecompilerCtx {
        +shared_state
    }
    
    Decompiler --> DisasmConfig
    Decompiler --> Emitter
    Decompiler --> DecompilerCtx
```

**Sources:** [src/decompiler/Decompiler.h:17-42](), [src/decompiler/Decompiler.cc:11-89]()

## Initialization and Input Format Handling

The `Decompiler` supports three distinct input formats, each requiring different parsing strategies.

### Input Format Detection and Parsing

```mermaid
flowchart TD
    Init["Decompiler Constructor"] --> Config["Process DisasmConfig"]
    Config --> Mode{"mode"}
    
    Mode -->|"DisasmMode::Wasm"| WasmPath["WasmBinaryBuilder"]
    Mode -->|"DisasmMode::Wast"| WastPath["SExpressionParser"]
    Mode -->|"DisasmMode::AsmJs"| AsmJsPath["Asm2WasmPreProcessor"]
    
    WasmPath --> WasmBuilder["parser.read()"]
    WastPath --> SExprBuilder["SExpressionWasmBuilder"]
    AsmJsPath --> AsmPreprocess["a2wp.process()"]
    
    AsmPreprocess --> AsmParse["Parser.parseToplevel()"]
    AsmParse --> AsmBuild["Asm2WasmBuilder.processAsm()"]
    
    WasmBuilder --> Success["parserFailed = false"]
    SExprBuilder --> Success
    AsmBuild --> Success
    
    WasmBuilder -->|"exception"| Fail["fail()"]
    SExprBuilder -->|"ParseException"| Fail
    AsmBuild -->|"error"| Fail
    
    Success --> InitContext["dctx = new DecompilerCtx()"]
    Fail --> InitContext
```

The constructor handles format-specific initialization:

- **WASM Binary**: Uses `wasm::WasmBinaryBuilder` to parse binary format
- **WAST Text**: Uses `SExpressionParser` and `SExpressionWasmBuilder` for S-expression parsing  
- **Asm.js**: Preprocessing with `Asm2WasmPreProcessor`, then compilation via `Asm2WasmBuilder`

**Sources:** [src/decompiler/Decompiler.cc:23-89](), [src/decompiler/Decompiler.cc:105-170]()

## Decompilation Pipeline

The `decompile()` method orchestrates the complete conversion process through three primary phases.

### Processing Pipeline Flow

```mermaid
flowchart TD
    Start["decompile()"] --> Check{"parserFailed?"}
    Check -->|"true"| Return["return"]
    Check -->|"false"| Globals["Process Globals"]
    
    Globals --> GlobalCheck{"module.globals.size()?"}
    GlobalCheck -->|"> 0"| ProcessGlobals["Iterate globals"]
    GlobalCheck -->|"= 0"| Functions["Process Functions"]
    
    ProcessGlobals --> GlobalContext["Context gctx(module)"]
    GlobalContext --> GlobalLoop["for each global"]
    GlobalLoop --> ImportCheck{"glb->imported()?"}
    
    ImportCheck -->|"true"| EmitExtern["emit extern declaration"]
    ImportCheck -->|"false"| ProcessInit["Convert::parseExpr(init)"]
    ProcessInit --> EmitGlobal["emit global definition"]
    
    EmitExtern --> Functions
    EmitGlobal --> Functions
    
    Functions --> FuncCheck{"module.functions.size()?"}
    FuncCheck -->|"> 0"| ProcessFunctions["Iterate functions"]
    FuncCheck -->|"= 0"| Exports["Process Exports"]
    
    ProcessFunctions --> FuncLoop["for each function"]
    FuncLoop --> FuncImportCheck{"fn->imported()?"}
    
    FuncImportCheck -->|"true"| EmitFuncExtern["emit extern function"]
    FuncImportCheck -->|"false"| ProcessFunc["Convert::getDecl() + getFuncBody()"]
    
    EmitFuncExtern --> Exports
    ProcessFunc --> Exports
    
    Exports --> ExportCheck{"module.exports.size()?"}
    ExportCheck -->|"> 0"| ProcessExports["Generate export comments"]
    ExportCheck -->|"= 0"| Complete["vector~char~().swap(binary)"]
    
    ProcessExports --> Complete
```

**Sources:** [src/decompiler/Decompiler.cc:172-270]()

### Global Variable Processing

Global variables are processed first, distinguishing between imported and locally-defined globals:

| Global Type | Processing | Output Format |
|-------------|------------|---------------|
| Imported | Extract type information | `extern <type> <name>; /* import */` |
| Non-mutable | Parse initializer expression | `const <type> <name> = <init>;` |
| Mutable | Parse initializer expression | `<type> <name> = <init>;` |

The processing uses a global `Context` with `isGlobal = true` to handle global-scope expression parsing.

**Sources:** [src/decompiler/Decompiler.cc:178-208]()

### Function Processing

Function processing handles both imported functions and local function definitions:

```mermaid
flowchart LR
    FuncInput["Function*"] --> ImportCheck{"imported()"}
    ImportCheck -->|"true"| ExternDecl["extern signature"]
    ImportCheck -->|"false"| LocalFunc["Local Function"]
    
    LocalFunc --> ExtraData{"emitExtraData?"}
    ExtraData -->|"true"| EmitComment["Emit function metadata comment"]
    ExtraData -->|"false"| CreateContext["Context ctx(fn, module, dctx)"]
    EmitComment --> CreateContext
    
    CreateContext --> SetFlag["ctx.functionLevelExpression = true"]
    SetFlag --> GetDecl["Convert::getDecl(fn, functionPreface)"]
    GetDecl --> GetBody["Convert::getFuncBody(ctx, emitExtraData)"]
    GetBody --> EmitFunc["emit complete function"]
```

**Sources:** [src/decompiler/Decompiler.cc:218-244]()

## Output Generation and Code Emission

The `Decompiler` uses an `Emitter` instance to accumulate and format the generated C code.

### Emitter Integration

```mermaid
sequenceDiagram
    participant D as "Decompiler"
    participant E as "Emitter"
    participant C as "Convert"
    
    D->>E: preamble() [if includePreamble]
    D->>E: comment("WASM globals:")
    
    loop for each global
        D->>C: resolveType(glb->type)
        C->>D: return type string
        D->>C: parseExpr(&gctx, glb->init)
        C->>D: return initializer
        D->>E: emit global declaration
    end
    
    loop for each function
        D->>C: getDecl(fn, functionPreface)
        C->>D: return function signature
        D->>C: getFuncBody(ctx, emitExtraData)
        C->>D: return function body
        D->>E: emit complete function
    end
    
    D->>E: getCode()
    E->>D: return complete C code
```

**Sources:** [src/decompiler/Decompiler.cc:13-15](), [src/decompiler/Decompiler.cc:271-274]()

## Error Handling and Debugging

The `Decompiler` implements comprehensive error handling for parsing failures and provides debugging capabilities.

### Error Management

```mermaid
stateDiagram-v2
    [*] --> Parsing
    Parsing --> Success: parser.read() succeeds
    Parsing --> Failed: exception caught
    
    Success --> parserFailed_false
    Failed --> fail_called
    fail_called --> parserFailed_true
    
    parserFailed_false --> Decompilation
    parserFailed_true --> Early_Return
    
    Decompilation --> Code_Generation
    Early_Return --> [*]
    Code_Generation --> [*]
```

The error handling system:
- Sets `parserFailed = true` when parsing fails
- Calls `fail()` method to handle cleanup
- Checks `parserFailed` at start of `decompile()` to prevent processing invalid modules
- Provides `failed()` method for external error checking

**Sources:** [src/decompiler/Decompiler.cc:90-93](), [src/decompiler/Decompiler.cc:172-175](), [src/decompiler/Decompiler.cc:286-289]()

### Debug Output System

The debugging system provides detailed tracing through the decompilation process:

| Method | Purpose | Output Format |
|--------|---------|---------------|
| `debug(string)` | Standard debug messages | `"wasmdec CodeGen: " + msg` |
| `debugf(string)` | Raw debug output | Direct message output |

Debug output is controlled by the `isDebug` flag from `DisasmConfig.debug`.

**Sources:** [src/decompiler/Decompiler.cc:276-285]()

## Memory and Table Dumping

The `Decompiler` provides functionality to extract raw memory and table data from WebAssembly modules.

### Data Extraction Methods

```mermaid
flowchart TD
    DumpMem["dumpMemory()"] --> MemCheck{"module.memory.exists && imported()"}
    MemCheck -->|"true"| MemLoop["for each segment"]
    MemCheck -->|"false"| EmptyMem["return empty vector"]
    
    MemLoop --> MemSegLoop["for each byte in segment.data"]
    MemSegLoop --> PushMem["rawMemory.push_back(byte)"]
    PushMem --> ReturnMem["return rawMemory"]
    
    DumpTable["dumpTable()"] --> TableCheck{"module.table.exists && imported()"}
    TableCheck -->|"true"| TableLoop["for each segment"]
    TableCheck -->|"false"| EmptyTable["return empty vector"]
    
    TableLoop --> TableSegLoop["for each name in segment.data"]
    TableSegLoop --> StringLoop["for each char in name.c_str()"]
    StringLoop --> PushTable["rawTable.push_back(char)"]
    PushTable --> ReturnTable["return rawTable"]
```

These methods extract raw binary data from WebAssembly memory and table segments, useful for analyzing module contents or generating binary dumps.

**Sources:** [src/decompiler/Decompiler.cc:290-319]()

---

# Page: Multi-File Processing

# Multi-File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompiler/DisasmConfig.h](src/decompiler/DisasmConfig.h)
- [src/decompiler/MultiDecompiler.cc](src/decompiler/MultiDecompiler.cc)
- [src/decompiler/MultiDecompiler.h](src/decompiler/MultiDecompiler.h)

</details>



This document covers the multi-file processing capabilities of wasmdec, implemented through the `MultiDecompiler` class. This system enables decompilation of multiple WebAssembly modules in a single operation, handling file format detection, function name prefixing, and output coordination.

For information about single file decompilation, see [Single File Decompiler](#4.1). For details about the expression processing that occurs within each file, see [Expression Processing](#4.3).

## Purpose and Architecture

The `MultiDecompiler` class orchestrates the decompilation of multiple input files by creating individual `Decompiler` instances for each file while managing naming conflicts and output coordination. It serves as a higher-level wrapper around the core single-file decompilation engine.

### Multi-File Processing Architecture

```mermaid
graph TD
    INPUT["vector<string> infiles"] --> MULTI["MultiDecompiler"]
    CONFIG["DisasmConfig"] --> MULTI
    
    MULTI --> FILEREAD["readFile()"]
    MULTI --> FORMATDET["getDisasmMode()"]
    MULTI --> PREFIXGEN["Function Prefix Generation"]
    
    FILEREAD --> DECOMP1["Decompiler Instance 1"]
    FILEREAD --> DECOMP2["Decompiler Instance 2"]
    FILEREAD --> DECOMPN["Decompiler Instance N"]
    
    FORMATDET --> DECOMP1
    FORMATDET --> DECOMP2
    FORMATDET --> DECOMPN
    
    PREFIXGEN --> DECOMP1
    PREFIXGEN --> DECOMP2
    PREFIXGEN --> DECOMPN
    
    DECOMP1 --> CODESTREAM["stringstream codeStream"]
    DECOMP2 --> CODESTREAM
    DECOMPN --> CODESTREAM
    
    CODESTREAM --> OUTPUT["Combined C Output"]
```

Sources: [src/decompiler/MultiDecompiler.h:8-21](), [src/decompiler/MultiDecompiler.cc:46-87]()

## File Processing Workflow

The multi-file processing follows a sequential workflow where each input file is processed independently but with coordinated configuration and output management.

### Processing Pipeline

```mermaid
graph LR
    START["Input Files"] --> LOOP["For Each File"]
    
    LOOP --> READ["readFile()"]
    READ --> EXT["getFileExt()"]
    EXT --> MODE["getDisasmMode()"]
    
    MODE --> PREFIX["Generate fnPreface"]
    PREFIX --> CONF["Create DisasmConfig"]
    
    CONF --> PREAMBLE["Set includePreamble"]
    PREAMBLE --> DECOMP["new Decompiler()"]
    
    DECOMP --> DECOMPILE["decompile()"]
    DECOMPILE --> CHECK["Check failed()"]
    
    CHECK --> APPEND["Append to codeStream"]
    APPEND --> NEXT["Next File"]
    
    CHECK --> FAIL["Set failed = true"]
    NEXT --> LOOP
```

Sources: [src/decompiler/MultiDecompiler.cc:50-86]()

## File Format Detection

The system automatically detects input file formats based on file extensions through the `getDisasmMode` function, mapping extensions to appropriate `DisasmMode` values.

| File Extension | DisasmMode | Description |
|----------------|------------|-------------|
| `.wasm` | `DisasmMode::Wasm` | WebAssembly binary format |
| `.wast` | `DisasmMode::Wast` | WebAssembly text format |
| `.js` | `DisasmMode::AsmJs` | asm.js format |
| Other | `DisasmMode::Wasm` | Default to binary format |

The detection logic is implemented in `getDisasmMode`:

```mermaid
graph TD
    INFILE["Input Filename"] --> GETEXT["getFileExt()"]
    GETEXT --> CHECK{"Extension?"}
    
    CHECK -->|"wasm"| WASM["DisasmMode::Wasm"]
    CHECK -->|"wast"| WAST["DisasmMode::Wast"] 
    CHECK -->|"js"| ASMJS["DisasmMode::AsmJs"]
    CHECK -->|"other"| DEFAULT["DisasmMode::Wasm (default)"]
```

Sources: [src/decompiler/MultiDecompiler.cc:19-31](), [src/decompiler/DisasmConfig.h:4-9]()

## Function Prefixing System

To prevent naming conflicts when combining multiple modules, the system generates unique function prefixes based on input filenames. The prefixing mechanism ensures each module's functions have distinct identifiers.

### Prefix Generation Algorithm

The prefix generation follows these steps:
1. Extract filename without extension using `getEverythingButFileExt`
2. Replace path separators (`/`) with underscores
3. Append underscore to create prefix
4. Handle edge case of empty filenames

```mermaid
graph TD
    FILENAME["Input Filename"] --> EXTRACT["getEverythingButFileExt()"]
    EXTRACT --> REPLACE["Replace '/' with '_'"]
    REPLACE --> CHECK{"Empty?"}
    
    CHECK -->|"Yes"| DEFAULT["WASMDEC_UNKNOWN_MODULE_"]
    CHECK -->|"No"| APPEND["Append '_'"]
    
    APPEND --> PREFIX["fnPreface"]
    DEFAULT --> PREFIX
    
    PREFIX --> CONFIG["DisasmConfig.fnPreface"]
```

Sources: [src/decompiler/MultiDecompiler.cc:13-18](), [src/decompiler/MultiDecompiler.cc:58-65]()

## Configuration Management

Each file receives a customized `DisasmConfig` instance derived from the base configuration. Key configuration adaptations include:

- **Preamble Inclusion**: Only the first file includes the C preamble (`includePreamble = true`)
- **Function Prefixing**: Each file gets a unique `fnPreface` based on its filename
- **Mode Setting**: Automatically determined from file extension

### Configuration Flow

```mermaid
graph TD
    BASECONF["Base DisasmConfig"] --> COPY["thisConf = conf"]
    COPY --> SETPREFIX["Set fnPreface"]
    
    SETPREFIX --> CHECKFIRST{"First File?"}
    CHECKFIRST -->|"Yes"| PREAMBLE1["includePreamble = true"]
    CHECKFIRST -->|"No"| PREAMBLE0["includePreamble = false"]
    
    PREAMBLE1 --> SETMODE["Set mode from extension"]
    PREAMBLE0 --> SETMODE
    
    SETMODE --> FINALCONF["Final DisasmConfig"]
    FINALCONF --> DECOMP["Pass to Decompiler"]
```

Sources: [src/decompiler/MultiDecompiler.cc:67-73](), [src/decompiler/DisasmConfig.h:11-25]()

## Error Handling and State Management

The `MultiDecompiler` maintains a `failed` flag that tracks the overall success state across all file processing operations. Error conditions include:

- File read failures from `readFile`
- Individual decompiler failures from `Decompiler::failed()`

Processing stops immediately when any error is encountered, ensuring fail-fast behavior.

### Error Propagation

```mermaid
graph TD
    START["Processing Start"] --> READFILE["readFile()"]
    READFILE --> READCHECK{"Read Success?"}
    
    READCHECK -->|"No"| SETFAIL1["failed = true"]
    READCHECK -->|"Yes"| DECOMP["d->decompile()"]
    
    DECOMP --> DECOMPCHECK{"d->failed()?"}
    DECOMPCHECK -->|"Yes"| SETFAIL2["failed = true"]
    DECOMPCHECK -->|"No"| CONTINUE["Continue Processing"]
    
    SETFAIL1 --> BREAK["break"]
    SETFAIL2 --> BREAK
    CONTINUE --> NEXT["Next File"]
```

Sources: [src/decompiler/MultiDecompiler.cc:52-55](), [src/decompiler/MultiDecompiler.cc:77-80]()

## Output Generation

The final output combines all individual decompiler results into a single C source file through the `codeStream` stringstream. Each module's output is prefixed with a comment identifying the source file.

Output structure:
1. C preamble (from first file only)
2. For each subsequent file:
   - Blank lines for separation
   - Module identification comment
   - Decompiled C code

The complete output is accessible through `getOutput()` which returns `codeStream.str()`.

Sources: [src/decompiler/MultiDecompiler.cc:81-86](), [src/decompiler/MultiDecompiler.cc:88-90]()

---

# Page: Expression Processing

# Expression Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convert/Conversion.cc](src/convert/Conversion.cc)
- [src/convert/Conversion.h](src/convert/Conversion.h)
- [src/convert/IntermediateLocal.h](src/convert/IntermediateLocal.h)
- [src/parsers/parser.cc](src/parsers/parser.cc)
- [src/parsers/parser.h](src/parsers/parser.h)
- [test/switch/switch.c](test/switch/switch.c)

</details>



Expression processing is the core component responsible for converting WebAssembly expressions into equivalent C code representations. This system handles the recursive parsing of WebAssembly's expression tree structure and translates each expression type into appropriate C syntax while maintaining semantic correctness.

For information about the overall decompilation pipeline, see [Core Decompilation Engine](#4). For details about code generation and formatting, see [Code Generation](#4.4).

## Expression Parser Dispatch System

The expression processing system uses a centralized dispatch mechanism implemented in the `wasmdec::parsers` namespace. The main entry point is the `expression` function which examines the WebAssembly expression type and delegates to specialized parser functions.

### Expression Dispatch Flow

```mermaid
flowchart TD
    Start["parseExpr()"] --> Dispatch["parsers::expression()"]
    Dispatch --> TypeCheck["Expression Type Check"]
    
    TypeCheck --> Block["ex->is<Block>()"]
    TypeCheck --> Binary["ex->is<Binary>()"]  
    TypeCheck --> GetLocal["ex->is<GetLocal>()"]
    TypeCheck --> SetLocal["ex->is<SetLocal>()"]
    TypeCheck --> Call["ex->is<Call>()"]
    TypeCheck --> If["ex->is<If>()"]
    TypeCheck --> Const["ex->is<Const>()"]
    TypeCheck --> Load["ex->is<Load>()"]
    TypeCheck --> Store["ex->is<Store>()"]
    TypeCheck --> Unary["ex->is<Unary>()"]
    TypeCheck --> Other["Other Types..."]
    
    Block --> BlockParser["parsers::block()"]
    Binary --> BinaryParser["parsers::binary()"] 
    GetLocal --> GetLocalParser["parsers::get_local()"]
    SetLocal --> SetLocalParser["parsers::set_local()"]
    Call --> CallParser["parsers::call()"]
    If --> IfParser["parsers::_if()"]
    Const --> ConstParser["parsers::_const()"]
    Load --> LoadParser["parsers::load()"]
    Store --> StoreParser["parsers::store()"]
    Unary --> UnaryParser["parsers::unary()"]
    Other --> Unknown["/* UNKNOWN EXPRESSION */"]
    
    BlockParser --> Result["C Code String"]
    BinaryParser --> Result
    GetLocalParser --> Result
    SetLocalParser --> Result
    CallParser --> Result
    IfParser --> Result
    ConstParser --> Result
    LoadParser --> Result
    StoreParser --> Result
    UnaryParser --> Result
    Unknown --> Result
```

The dispatch system operates through a series of type checks using the `is<>()` template method on WebAssembly expressions. Each expression type is mapped to a dedicated parser function that understands the specific semantics of that expression.

Sources: [src/parsers/parser.cc:4-57](), [src/convert/Conversion.cc:3-7]()

### Parser Function Organization

The parser functions are organized by expression category:

| Expression Category | Parser Functions | Purpose |
|-------------------|------------------|---------|
| **Control Flow** | `block()`, `_if()`, `loop()`, `_break()` | Handle WebAssembly control flow constructs |
| **Function Calls** | `call()`, `call_indirect()`, `call_import()` | Process function invocations |
| **Memory Operations** | `load()`, `store()` | Handle WebAssembly linear memory access |
| **Variable Access** | `get_local()`, `set_local()`, `get_global()`, `set_global()` | Manage variable operations |
| **Arithmetic** | `binary()`, `unary()` | Process mathematical operations |
| **Constants** | `_const()` | Handle constant values |
| **Utility** | `select()`, `drop()`, `nop()`, `unreachable()` | Support operations |

Sources: [src/parsers/parser.h:9-34](), [src/parsers/parser.cc:4-57]()

## Type System Conversion

The type conversion system maps WebAssembly's type system to C types through the `resolveType` function. This conversion is fundamental to generating correct C code that can be compiled by standard C compilers.

### WASM to C Type Mapping

```mermaid
graph LR
    subgraph "WebAssembly Types"
        I32["wasm::Type::i32"]
        I64["wasm::Type::i64"] 
        F32["wasm::Type::f32"]
        F64["wasm::Type::f64"]
        None["wasm::Type::none"]
        Unreachable["wasm::Type::unreachable"]
    end
    
    subgraph "C Types"
        Int["int"]
        Long["long"]
        Float["float"] 
        Double["double"]
        Void["void"]
        Unknown["void* /* Unknown type */"]
    end
    
    I32 --> Int
    I64 --> Long
    F32 --> Float
    F64 --> Double
    None --> Void
    Unreachable --> Void
```

The type resolution handles both primitive types and special cases. Unknown or unsupported types are mapped to `void*` with a comment indicating the conversion limitation.

Sources: [src/convert/Conversion.cc:150-171]()

## Operator Translation

The operator translation system converts WebAssembly's typed operators into their C equivalents. This involves handling both binary and unary operations while preserving the mathematical semantics.

### Binary Operator Conversion

The `getBinOperator` function maps WebAssembly binary operations to C operators:

```mermaid
graph TD
    subgraph "Arithmetic Operations"
        AddOps["AddInt32/64, AddFloat32/64"] --> Plus["\"+\""]
        SubOps["SubInt32/64, SubFloat32/64"] --> Minus["\"-\""]
        MulOps["MulInt32/64, MulFloat32/64"] --> Times["\"*\""]
        DivOps["DivSInt32/64, DivFloat32/64"] --> Divide["\"/\""]
        RemOps["RemSInt32/64, RemUInt32/64"] --> Modulo["\"%\""]
    end
    
    subgraph "Bitwise Operations" 
        XorOps["XorInt32/64"] --> Xor["\"^\""]
        OrOps["OrInt32/64"] --> Or["\"|\""]
        AndOps["AndInt32/64"] --> And["\"&\""]
        ShlOps["ShlInt32/64"] --> ShiftLeft["\"<<\""]
        ShrOps["ShrUInt32/64, ShrSInt32/64"] --> ShiftRight["\">>\""]
    end
    
    subgraph "Comparison Operations"
        EqOps["EqInt32/64, EqFloat32/64"] --> Equal["\"==\""]
        NeOps["NeInt32/64, NeFloat32/64"] --> NotEqual["\"!=\""]
        LtOps["LtSInt32/64, LtFloat32/64"] --> LessThan["\"<\""]
        LeOps["LeSInt32/64, LeFloat32/64"] --> LessEqual["\"<=\""]
        GtOps["GtSInt32/64, GtFloat32/64"] --> GreaterThan["\">\""]
        GeOps["GeSInt32/64, GeFloat32/64"] --> GreaterEqual["\">=\""]
    end
    
    subgraph "Special Functions"
        RotL["RotLInt32/64"] --> RotateLeft["_rotl(e1, e2)"]
        RotR["RotRInt32/64"] --> RotateRight["_rotr(e1, e2)"]
        CopySign["CopySignFloat32/64"] --> CopySignFunc["copysign(e1, e2)"]
        MinFloat["MinFloat32/64"] --> MinFunc["MIN(e1, e2)"]
        MaxFloat["MaxFloat32/64"] --> MaxFunc["MAX(e1, e2)"]
    end
```

Sources: [src/convert/Conversion.cc:21-149]()

### Unary Operator Conversion

The `getUnary` function handles single-operand operations:

| WebAssembly Operation | C Translation | Purpose |
|----------------------|---------------|---------|
| `ClzInt32/64` | `__builtin_clz(exp)` | Count leading zeros |
| `CtzInt32/64` | `__builtin_ctz(exp)` | Count trailing zeros |
| `PopcntInt32/64` | `__builtin_popcount(exp)` | Population count |
| `NegFloat32/64` | `-(exp)` | Floating point negation |
| `AbsFloat32/64` | `abs(exp)` | Absolute value |
| `SqrtFloat32/64` | `sqrt(exp)` | Square root |
| `EqZInt32/64` | `exp == 0` | Test equality to zero |
| Type conversions | Cast expressions | Integer/float conversions |

Sources: [src/convert/Conversion.cc:262-343]()

## Function Declaration Generation

The system generates C function declarations from WebAssembly function signatures through multiple overloaded `getDecl` functions:

### Function Declaration Process

```mermaid
flowchart TD
    WasmFunc["wasm::Function*"] --> GetDecl["Convert::getDecl()"]
    FuncType["wasm::FunctionType*"] --> GetDecl
    
    GetDecl --> RetType["resolveType(fn->result)"]
    GetDecl --> FuncName["getFName(fn->name)"]
    GetDecl --> ParamList["Parameter Processing"]
    
    ParamList --> ParamLoop["for each parameter"]
    ParamLoop --> ParamType["resolveType(param)"]
    ParamLoop --> LocalName["getLocal(index)"]
    
    RetType --> Assembly["Assembly"]
    FuncName --> Assembly
    ParamType --> Assembly
    LocalName --> Assembly
    
    Assembly --> Result["\"int fname(int local0, float local1)\""]
```

Function names are prefixed with 'f' because WebAssembly allows numeric function names that would be invalid in C. Local variables are named using the pattern `local{index}` where the index accounts for both parameters and local variables.

Sources: [src/convert/Conversion.cc:8-242]()

## Local Variable Management

Local variables in WebAssembly functions are handled through the `InterLocal` class, which bridges WebAssembly's local variable system with C variable declarations:

### Local Variable Structure

```mermaid
classDiagram
    class InterLocal {
        +wasm::Function* fn
        +int index
        +string CLocal
        +wasm::Type wasmLocal
        +InterLocal(fn, index)
        +string getCDecloration()
    }
    
    class Convert {
        +static string getLocal(index)
        +static string resolveType(type)
    }
    
    InterLocal --> Convert : uses
```

The `InterLocal` class calculates the correct index by adding the parameter count to the local variable index, ensuring that local variables don't conflict with function parameters in the generated C code.

Sources: [src/convert/IntermediateLocal.h:12-29]()

## Operand List Processing

For expressions that take multiple operands (such as function calls), the system uses `parseOperandList` to recursively process each operand and format them as C function arguments:

```mermaid
flowchart TD
    ExprList["wasm::ExpressionList*"] --> CheckSize["list->size() > 0?"]
    
    CheckSize -->|No| VoidList["return \"()\""]
    CheckSize -->|Yes| StartParen["ret = \"(\""]
    
    StartParen --> Loop["for each operand"]
    Loop --> ParseOperand["Convert::parseExpr(ctx, operand)"]
    ParseOperand --> AddComma["Add comma if not last"]
    AddComma --> NextOperand["Next operand"]
    NextOperand -->|More operands| Loop
    NextOperand -->|Done| EndParen["ret += \")\""]
    
    EndParen --> Return["return ret"]
    VoidList --> Return
```

This recursive processing ensures that complex nested expressions are properly converted while maintaining the correct evaluation order and C syntax.

Sources: [src/convert/Conversion.cc:243-261]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Emitter.cc](src/Emitter.cc)
- [src/Emitter.h](src/Emitter.h)
- [src/convert/BlockConverter.cc](src/convert/BlockConverter.cc)
- [src/convert/Conversion.cc](src/convert/Conversion.cc)
- [src/convert/Conversion.h](src/convert/Conversion.h)
- [src/convert/IntermediateLocal.h](src/convert/IntermediateLocal.h)
- [src/wasm_api.cc](src/wasm_api.cc)

</details>



The code generation subsystem is responsible for producing final C code output from processed WebAssembly expressions. This system takes converted expressions and assembles them into properly formatted, compilable C code with appropriate declarations, preambles, and structure.

For information about expression parsing and conversion, see [Expression Processing](#4.3). For details on the overall decompilation orchestration, see [Single File Decompiler](#4.1).

## Overview

The code generation system consists of two primary components: the `Emitter` class that handles output formatting and assembly, and the `Convert` utility class that provides low-level C code generation functions. Together, these components transform the internal representation of processed WebAssembly into readable C source code.

```mermaid
flowchart TD
    subgraph "Input"
        EXPR["Processed WASM Expressions"]
        CTX["Context Information"]
        CONFIG["Decompilation Config"]
    end
    
    subgraph "Code Generation Pipeline"
        CONVERT["Convert Utilities"]
        EMITTER["Emitter System"]
        BLOCK["Block Converter"]
        LOCAL["Local Variable Handler"]
    end
    
    subgraph "Output Assembly"
        PREAMBLE["C Preamble Generation"]
        DECL["Function Declarations"]
        BODY["Function Bodies"]
        FINAL["Final C Code"]
    end
    
    EXPR --> CONVERT
    CTX --> CONVERT
    CONFIG --> EMITTER
    
    CONVERT --> BLOCK
    CONVERT --> LOCAL
    BLOCK --> EMITTER
    LOCAL --> EMITTER
    
    EMITTER --> PREAMBLE
    EMITTER --> DECL
    EMITTER --> BODY
    PREAMBLE --> FINAL
    DECL --> FINAL
    BODY --> FINAL
```

Sources: [src/Emitter.cc:1-50](), [src/convert/Conversion.cc:1-362](), [src/convert/BlockConverter.cc:1-62]()

## Emitter System

The `Emitter` class serves as the primary output formatting engine, managing the assembly of C code components into a coherent source file. It provides stream-based output operations and handles the generation of essential C preambles.

### Core Emitter Functionality

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `preamble()` | Generates C headers and utility functions | void |
| `operator<<()` | Streams content to output buffer | stringstream& |
| `comment()` | Adds formatted comments | void |
| `getCode()` | Returns assembled C code | string |

The emitter generates a comprehensive preamble that includes necessary headers, type definitions, and utility functions required by the decompiled code:

```mermaid
graph TD
    subgraph "Preamble Components"
        HEADERS["C Standard Headers<br/>#include stdint.h<br/>#include math.h"]
        TYPEDEFS["Type Definitions<br/>wasm_table_t<br/>float32_t, float64_t"]
        UTILITIES["Utility Functions<br/>_rotl(), _rotr()<br/>MAX(), MIN() macros"]
        HOSTFUNCS["Host Function Declarations<br/>host_grow_memory<br/>host_get_current_memory"]
    end
    
    subgraph "Emitter Methods"
        PREAMBLE_METHOD["preamble()"]
        STREAM_OP["operator<<()"]
        COMMENT_METHOD["comment()"]
        GETCODE["getCode()"]
    end
    
    PREAMBLE_METHOD --> HEADERS
    PREAMBLE_METHOD --> TYPEDEFS
    PREAMBLE_METHOD --> UTILITIES
    PREAMBLE_METHOD --> HOSTFUNCS
    
    STREAM_OP --> GETCODE
    COMMENT_METHOD --> GETCODE
```

Sources: [src/Emitter.cc:6-36](), [src/Emitter.h:12-24]()

## Conversion Utilities

The `Convert` class provides static utility methods for transforming WebAssembly constructs into their C equivalents. These utilities handle everything from basic type resolution to complex expression formatting.

### Type and Declaration System

The type resolution system maps WebAssembly types to appropriate C types:

| WebAssembly Type | C Type | Method |
|------------------|--------|---------|
| `i32` | `int` | `resolveType()` |
| `i64` | `long` | `resolveType()` |
| `f32` | `float` | `resolveType()` |
| `f64` | `double` | `resolveType()` |
| `none/unreachable` | `void` | `resolveType()` |

Function declarations are generated through multiple overloaded `getDecl()` methods that handle different input types and support function name prefixing for multi-file compilation.

### Expression Conversion

The expression conversion system handles binary and unary operations through dedicated conversion methods:

```mermaid
flowchart LR
    subgraph "Binary Operations"
        WASM_BIN["WASM Binary Op<br/>AddInt32, MulFloat64<br/>EqInt32, etc."]
        getBinOperator["getBinOperator()"]
        C_BIN["C Binary Expression<br/>'+', '*', '=='<br/>copysign(), etc."]
    end
    
    subgraph "Unary Operations" 
        WASM_UN["WASM Unary Op<br/>ClzInt32, NegFloat64<br/>TruncFloat32ToInt32"]
        getUnary["getUnary()"]
        C_UN["C Unary Expression<br/>__builtin_clz()<br/>-(expr), (int)expr"]
    end
    
    subgraph "Function Calls"
        WASM_CALL["WASM Function Call"]
        parseOperandList["parseOperandList()"]
        C_CALL["C Function Call<br/>fname(arg1, arg2)"]
    end
    
    WASM_BIN --> getBinOperator
    getBinOperator --> C_BIN
    
    WASM_UN --> getUnary
    getUnary --> C_UN
    
    WASM_CALL --> parseOperandList
    parseOperandList --> C_CALL
```

Sources: [src/convert/Conversion.cc:21-149](), [src/convert/Conversion.cc:262-343](), [src/convert/Conversion.cc:150-242]()

## Block and Function Body Generation

The block conversion system handles the generation of structured C code from WebAssembly block expressions and function bodies.

### Block Processing

The `getBlockBody()` method processes WebAssembly blocks and generates corresponding C code with proper labeling and expression sequencing. Block names are preserved as C labels when present.

### Function Body Assembly

Function body generation follows a structured approach:

1. **Local Variable Declaration**: Convert WebAssembly locals to C variable declarations
2. **Initialization**: Optionally initialize locals to zero when extra information is enabled
3. **Body Expression Processing**: Convert the function body block expression
4. **Formatting**: Apply proper indentation and structure

```mermaid
graph TD
    subgraph "Function Body Generation"
        START["getFuncBody()"]
        LOCALS["Process Function Locals<br/>InterLocal conversion"]
        DECL["Generate C Declarations<br/>Type resolution"]
        INIT["Optional Initialization<br/>= 0 with extra info"]
        BODY["Process Body Block<br/>parseExpr() on fn->body"]
        FORMAT["Apply Formatting<br/>Braces and indentation"]
    end
    
    START --> LOCALS
    LOCALS --> DECL
    DECL --> INIT
    INIT --> BODY
    BODY --> FORMAT
    
    subgraph "Local Variable Handling"
        INTERLOCAL["InterLocal Class"]
        CTYPE["C Type Resolution"]
        INDEX["Local Index Mapping"]
        VARDECL["Variable Declaration"]
    end
    
    LOCALS --> INTERLOCAL
    INTERLOCAL --> CTYPE
    INTERLOCAL --> INDEX
    CTYPE --> VARDECL
    INDEX --> VARDECL
```

Sources: [src/convert/BlockConverter.cc:8-21](), [src/convert/BlockConverter.cc:22-62](), [src/convert/IntermediateLocal.h:12-30]()

## Local Variable Management

The `InterLocal` class provides an intermediate representation for WebAssembly function locals, handling the mapping between WebAssembly local indices and C variable names.

### InterLocal Class Structure

The `InterLocal` class encapsulates the conversion of WebAssembly locals:

- **Index Mapping**: Adjusts local indices to account for function parameters
- **Type Resolution**: Converts WebAssembly types to C types through `Convert::resolveType()`
- **Name Generation**: Creates C variable names using `Convert::getLocal()`

Local variables are named using the pattern `local{index}` where the index accounts for function parameters, ensuring unique identifiers for each local variable.

Sources: [src/convert/IntermediateLocal.h:18-28]()

## Output Assembly Process

The final code assembly process combines all generated components into a complete C source file. This process is coordinated through the decompiler's main emission flow:

1. **Preamble Generation**: Standard C headers and utility functions
2. **Declaration Phase**: Function prototypes and type definitions  
3. **Implementation Phase**: Function bodies with local variables and logic
4. **Memory/Table Dumps**: Optional binary data sections

The `wasmdec_get_decompiled_code()` function in the WASM API demonstrates the final output retrieval, converting the internal string representation to a C-compatible char array for external consumption.

```mermaid
sequenceDiagram
    participant DC as "Decompiler"
    participant EM as "Emitter"
    participant CV as "Convert"
    participant OUT as "Output"
    
    DC->>EM: preamble()
    EM->>OUT: Headers & utilities
    
    DC->>CV: getDecl() for functions
    CV->>OUT: Function declarations
    
    DC->>CV: getFuncBody() for each function
    CV->>EM: Function body content
    EM->>OUT: Formatted function code
    
    DC->>EM: getCode()
    EM->>OUT: Complete C source
```

Sources: [src/wasm_api.cc:66-77](), [src/Emitter.cc:48-50]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convert/BlockConverter.cc](src/convert/BlockConverter.cc)
- [src/wasm_api.cc](src/wasm_api.cc)
- [src/wasmdec.cc](src/wasmdec.cc)
- [test/disasm/switch.c](test/disasm/switch.c)

</details>



This document covers the three main interfaces for accessing wasmdec's decompilation functionality: the command-line interface (CLI), the JavaScript/WebAssembly API for web environments, and the direct C++ API for embedding in applications. Each interface provides different capabilities suited to specific use cases, from command-line batch processing to web-based interactive decompilation.

For information about the core decompilation engine that these interfaces use, see [Core Decompilation Engine](#4). For build system details including how the different interface targets are compiled, see [Build System](#6).

## Interface Architecture Overview

wasmdec provides multiple user interfaces that all utilize the same core decompilation engine but expose functionality in different ways:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Application<br/>wasmdec.cc:main()"]
        JSAPI["JavaScript API<br/>wasmdec.js wrapper"]
        CAPI["C API<br/>wasm_api.cc functions"]
        CPPAPI["C++ Library API<br/>Direct class usage"]
    end
    
    subgraph "Core Components"
        DECOMP["Decompiler class<br/>Single module processing"]
        MULTI["MultiDecompiler class<br/>Multi-module processing"]
        CONFIG["DisasmConfig<br/>Configuration management"]
    end
    
    subgraph "Input Processing"
        ARGPARSE["cxxopts::Options<br/>CLI argument parsing"]
        FILEREAD["readFile()<br/>File input handling"]
        MODEDETECT["getDisasmMode()<br/>Format detection"]
    end
    
    subgraph "Output Generation"
        FILEWRITE["writeFile()<br/>File output"]
        MEMALLOC["malloc()<br/>C string allocation"]
        CODESTREAM["getEmittedCode()<br/>Code retrieval"]
    end
    
    CLI --> ARGPARSE
    CLI --> FILEREAD
    CLI --> MODEDETECT
    CLI --> DECOMP
    CLI --> MULTI
    CLI --> FILEWRITE
    
    CAPI --> CONFIG
    CAPI --> DECOMP
    CAPI --> MEMALLOC
    CAPI --> CODESTREAM
    
    JSAPI --> CAPI
    
    CPPAPI --> DECOMP
    CPPAPI --> MULTI
    CPPAPI --> CONFIG
    
    DECOMP --> CONFIG
    MULTI --> CONFIG
```

Sources: [src/wasmdec.cc:1-226](), [src/wasm_api.cc:1-86]()

## Command Line Interface

The CLI is the primary interface for wasmdec, implemented in `wasmdec.cc`. It provides comprehensive options for decompiling WebAssembly files from the command line.

### Command Structure and Options

The CLI uses the `cxxopts` library for argument parsing and supports the following syntax:

```
wasmdec [OPTIONS] [input files...]
```

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--version` | `-v` | Print wasmdec version | - |
| `--help` | `-h` | Print usage information | - |
| `--debug` | `-d` | Enable debug output | false |
| `--extra` | `-e` | Output extra binary information | false |
| `--memdump` | `-m` | Dump memory instead of decompiling | false |
| `--output` | `-o` | Specify output C file | `out.c` |

### Input Format Detection

The CLI automatically detects input format based on file extension through the `getDisasmMode()` function:

```mermaid
graph LR
    INPUT["Input File"]
    DETECT["getDisasmMode()"]
    WASM["DisasmMode::Wasm<br/>.wasm files"]
    WAST["DisasmMode::Wast<br/>.wast files"] 
    ASMJS["DisasmMode::AsmJs<br/>.js files"]
    NONE["DisasmMode::None<br/>Unknown format"]
    
    INPUT --> DETECT
    DETECT --> WASM
    DETECT --> WAST
    DETECT --> ASMJS
    DETECT --> NONE
```

Sources: [src/wasmdec.cc:54-66]()

### Processing Modes

The CLI supports three distinct processing modes:

#### Single File Decompilation
For single input files, the CLI creates a `Decompiler` instance and processes the file directly:

```mermaid
flowchart TD
    START["main()"]
    PARSE["Parse CLI arguments"]
    SINGLE["Single file input"]
    READ["readFile(input, infile)"]
    CONFIG["DisasmConfig(debugging, extra, dmode)"]
    DECOMP["Decompiler(conf, input)"]
    PROCESS["decompile()"]
    OUTPUT["writeFile(outfile, code)"]
    
    START --> PARSE
    PARSE --> SINGLE
    SINGLE --> READ
    READ --> CONFIG
    CONFIG --> DECOMP
    DECOMP --> PROCESS
    PROCESS --> OUTPUT
```

Sources: [src/wasmdec.cc:206-220]()

#### Multi-File Decompilation
For multiple input files, the CLI uses `MultiDecompiler` for coordinated processing:

```mermaid
flowchart TD
    MULTI["Multiple file inputs"]
    CONFIG["DisasmConfig(debugging, extra, Wasm)"]
    MULTIDECOMP["MultiDecompiler(infiles, conf)"]
    PROCESS["Automatic processing"]
    GETOUT["getOutput()"]
    WRITE["writeFile(outfile, out)"]
    
    MULTI --> CONFIG
    CONFIG --> MULTIDECOMP
    MULTIDECOMP --> PROCESS
    PROCESS --> GETOUT
    GETOUT --> WRITE
```

Sources: [src/wasmdec.cc:126-139]()

#### Memory Dump Mode
When `--memdump` is specified, the CLI extracts and saves memory and table data:

```mermaid
flowchart TD
    MEMDUMP["--memdump flag"]
    SETUP["Setup Decompiler"]
    DUMPMEM["dumpMemory()"]
    DUMPTAB["dumpTable()"]
    MEMFILE["Write .mem file"]
    TABFILE["Write .table.bin file"]
    
    MEMDUMP --> SETUP
    SETUP --> DUMPMEM
    SETUP --> DUMPTAB
    DUMPMEM --> MEMFILE
    DUMPTAB --> TABFILE
```

Sources: [src/wasmdec.cc:86-112]()

### Global Configuration Variables

The CLI uses global variables to manage configuration state:

| Variable | Type | Purpose |
|----------|------|---------|
| `debugging` | `bool` | Enable debug output |
| `extra` | `bool` | Include extra information in output |
| `memdump` | `bool` | Memory dump mode flag |
| `infile` | `string` | Single input file path |
| `outfile` | `string` | Output file path |
| `infiles` | `vector<string>` | Multiple input file paths |
| `dmode` | `DisasmMode` | Input format mode |

Sources: [src/wasmdec.cc:13-19]()

## JavaScript/WebAssembly Interface

The JavaScript interface allows wasmdec to run in web browsers and Node.js environments. It consists of two components: a C API that can be compiled to WebAssembly, and JavaScript wrapper code.

### C API Functions

The C API in `wasm_api.cc` provides four core functions for WebAssembly compilation:

```mermaid
graph TB
    subgraph "C API Lifecycle"
        CREATE["wasmdec_create_decompiler()<br/>Initialize decompiler"]
        DECOMPILE["wasmdec_decompile()<br/>Perform decompilation"]
        GETCODE["wasmdec_get_decompiled_code()<br/>Retrieve result"]
        DESTROY["wasmdec_destroy_decompiler()<br/>Cleanup memory"]
    end
    
    subgraph "Input Parameters"
        DEBUG["bool debug"]
        EXTRA["bool extra"]
        MODE["char* mode"]
        INPUT["char* input"]
    end
    
    subgraph "Internal Processing"
        CONVERT["Mode string to DisasmMode"]
        VECTORCONV["char* to vector<char>"]
        DECOMPOBJ["Decompiler object"]
        STRINGCONV["string to char*"]
        MALLOC["malloc() allocation"]
    end
    
    CREATE --> CONVERT
    CREATE --> VECTORCONV
    CREATE --> DECOMPOBJ
    
    DECOMPILE --> DECOMPOBJ
    
    GETCODE --> STRINGCONV
    GETCODE --> MALLOC
    
    DESTROY --> DECOMPOBJ
    
    DEBUG --> CREATE
    EXTRA --> CREATE
    MODE --> CREATE
    INPUT --> CREATE
```

Sources: [src/wasm_api.cc:16-85]()

### API Function Details

#### `wasmdec_create_decompiler()`
Creates a configured decompiler instance:
- **Parameters**: `debug`, `extra`, `mode` ("wasm" or "wast"), `input` (binary data)
- **Returns**: `Decompiler*` pointer for subsequent operations
- **Implementation**: Converts C strings to C++ objects and validates input mode

#### `wasmdec_decompile()`
Executes the decompilation process:
- **Parameters**: `Decompiler*` from create function
- **Returns**: `bool` indicating success/failure
- **Implementation**: Calls `decompile()` method and checks `failed()` status

#### `wasmdec_get_decompiled_code()`
Retrieves the generated C code:
- **Parameters**: `Decompiler*` from create function  
- **Returns**: `char*` containing null-terminated C code
- **Memory**: Uses `malloc()` - caller responsible for freeing

#### `wasmdec_destroy_decompiler()`
Cleans up decompiler resources:
- **Parameters**: `Decompiler*` to destroy
- **Implementation**: Simple `delete` operation

Sources: [src/wasm_api.cc:6-85]()

### Memory Management Pattern

The API follows a standard C resource management pattern:

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Decompiler
    
    Client->>API: wasmdec_create_decompiler()
    API->>Decompiler: new Decompiler()
    API-->>Client: Decompiler* pointer
    
    Client->>API: wasmdec_decompile()
    API->>Decompiler: decompile()
    API-->>Client: success/failure
    
    Client->>API: wasmdec_get_decompiled_code()
    API->>API: malloc() + string copy
    API-->>Client: char* code
    
    Client->>API: wasmdec_destroy_decompiler()
    API->>Decompiler: delete
```

Sources: [src/wasm_api.cc:16-85]()

## C++ Library API

The C++ API provides direct access to wasmdec's core classes for embedding in other applications. This is the most flexible interface but requires C++ integration.

### Core Classes

The primary classes for direct use are:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Decompiler` | Single module decompilation | `decompile()`, `getEmittedCode()`, `failed()` |
| `MultiDecompiler` | Multi-module coordination | `getOutput()`, `failed` member |
| `DisasmConfig` | Configuration management | Constructor with debug/extra/mode |

### Usage Pattern

```mermaid
flowchart TD
    SETUP["Create DisasmConfig"]
    INPUT["Prepare vector<char> input"]
    CREATE["new Decompiler(config, input)"]
    PROCESS["decompiler->decompile()"]
    CHECK["decompiler->failed()"]
    SUCCESS["decompiler->getEmittedCode()"]
    CLEANUP["delete decompiler"]
    ERROR["Handle error"]
    
    SETUP --> INPUT
    INPUT --> CREATE
    CREATE --> PROCESS
    PROCESS --> CHECK
    CHECK -->|false| SUCCESS
    CHECK -->|true| ERROR
    SUCCESS --> CLEANUP
    ERROR --> CLEANUP
```

### Configuration Options

The `DisasmConfig` constructor accepts three parameters:
- `bool debug`: Enable debug output in generated code
- `bool extra`: Include additional metadata in output  
- `DisasmMode mode`: Input format (Wasm, Wast, AsmJs, or None)

### Integration Example Structure

For applications embedding wasmdec, the typical integration pattern involves:

1. **Input Handling**: Convert application data to `vector<char>`
2. **Configuration**: Create `DisasmConfig` based on application settings
3. **Processing**: Instantiate and run `Decompiler` or `MultiDecompiler`
4. **Output**: Extract results via `getEmittedCode()` or `getOutput()`
5. **Error Handling**: Check `failed()` status throughout process

Sources: [src/wasmdec.cc:208-220](), [src/wasm_api.cc:29-41]()

## Interface Comparison

| Feature | CLI | JavaScript API | C++ API |
|---------|-----|----------------|---------|
| **Target Environment** | Command line | Browser/Node.js | Native applications |
| **Input Handling** | File system | String/buffer | `vector<char>` |
| **Output Handling** | File system | String return | String return |
| **Multi-file Support** | Yes | No | Yes |
| **Memory Dump** | Yes | No | Yes |
| **Configuration** | Command line flags | Function parameters | Object constructor |
| **Error Handling** | Exit codes | Boolean returns | Exception/status checking |
| **Memory Management** | Automatic | Manual (malloc/free) | Manual (new/delete) |

The CLI provides the most comprehensive feature set and is suitable for batch processing and automation. The JavaScript API enables web-based decompilation with simpler integration. The C++ API offers maximum flexibility for applications requiring tight integration with wasmdec's functionality.

Sources: [src/wasmdec.cc:1-226](), [src/wasm_api.cc:1-86]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wasmdec.cc](src/wasmdec.cc)
- [test/disasm/switch.c](test/disasm/switch.c)

</details>



This document covers wasmdec's command line interface, which provides the primary way to interact with the WebAssembly decompiler from the terminal. The CLI handles input file processing, configuration options, and output generation for both single-file and multi-file decompilation scenarios.

For information about using wasmdec programmatically, see [JavaScript/WebAssembly Interface](#5.2) and [C API](#5.3). For details about the underlying decompilation engine, see [Core Decompilation Engine](#4).

## Overview

The wasmdec CLI is implemented in `wasmdec.cc` and provides a command-line interface for decompiling WebAssembly modules to C code. It supports multiple input formats, various output modes, and can process either single files or multiple files in batch mode.

Sources: [src/wasmdec.cc:1-226]()

## Basic Usage Syntax

```bash
wasmdec [OPTIONS] [input file(s)]
```

The CLI accepts one or more input files and produces C code output. By default, output is written to `out.c` unless specified otherwise with the `-o` option.

Sources: [src/wasmdec.cc:142-154]()

## Command Line Options

| Option | Long Form | Description | Default |
|--------|-----------|-------------|---------|
| `-v` | `--version` | Print wasmdec version and exit | - |
| `-h` | `--help` | Print usage information and exit | - |
| `-d` | `--debug` | Enable debug output in decompiled code | false |
| `-e` | `--extra` | Output extra information to decompiled binary | false |
| `-m` | `--memdump` | Dump memory instead of decompiling | false |
| `-o` | `--output` | Specify output C file path | `out.c` |

### Option Details

#### Debug Mode (`-d`, `--debug`)
Enables debug output in the generated C code, providing additional information about the decompilation process.

#### Extra Information (`-e`, `--extra`)
Includes extra metadata and annotations in the decompiled output to aid in understanding the original WebAssembly structure.

#### Memory Dump (`-m`, `--memdump`)
Instead of decompiling to C code, extracts and dumps the WebAssembly module's memory and table data to separate files with `.mem` and `.table.bin` extensions.

#### Output File (`-o`, `--output`)
Specifies the path for the generated C file. If not provided, defaults to `out.c` in the current directory.

Sources: [src/wasmdec.cc:143-151](), [src/wasmdec.cc:165-179]()

## Input File Processing

### Supported File Formats

The CLI automatically detects input file format based on file extension:

```mermaid
graph TD
    INPUT["Input File"] --> EXT_CHECK["getFileExt()"]
    EXT_CHECK --> WASM[".wasm → DisasmMode::Wasm"]
    EXT_CHECK --> WAST[".wast → DisasmMode::Wast"]
    EXT_CHECK --> JS[".js → DisasmMode::AsmJs"]
    EXT_CHECK --> UNKNOWN["Other → DisasmMode::None"]
    
    WASM --> BINARY["Binary WebAssembly"]
    WAST --> TEXT["WebAssembly Text Format"]
    JS --> ASMJS["Asm.js JavaScript"]
    UNKNOWN --> ERROR["Error: Unsupported format"]
```

Sources: [src/wasmdec.cc:54-66]()

### Single File vs Multi-File Processing

The CLI behavior depends on the number of input files provided:

```mermaid
graph TD
    ARGS["Command Line Arguments"] --> COUNT_CHECK["Check Input File Count"]
    COUNT_CHECK --> SINGLE["1 File"] 
    COUNT_CHECK --> MULTI["Multiple Files"]
    
    SINGLE --> SINGLE_PROC["Single File Processing"]
    MULTI --> MULTI_PROC["Multi-File Processing"]
    
    SINGLE_PROC --> DECOMPILER["Decompiler Class"]
    MULTI_PROC --> MULTIDECOMPILER["MultiDecompiler Class"]
    
    DECOMPILER --> OUTPUT["out.c"]
    MULTIDECOMPILER --> COMBINED["Combined out.c"]
```

Sources: [src/wasmdec.cc:190-220]()

## Processing Flow

### CLI Argument Processing Flow

```mermaid
flowchart TD
    START["main()"] --> PARSE["cxxopts::parse()"]
    PARSE --> VERSION_CHECK{"--version?"}
    VERSION_CHECK -->|Yes| PRINT_VER["printVersion()"]
    VERSION_CHECK -->|No| HELP_CHECK{"--help?"}
    HELP_CHECK -->|Yes| PRINT_HELP["Print Help"]
    HELP_CHECK -->|No| SET_DEFAULTS["Set Default Output"]
    
    SET_DEFAULTS --> PARSE_FLAGS["Parse Debug/Extra/Memdump Flags"]
    PARSE_FLAGS --> INPUT_CHECK{"Input Files?"}
    INPUT_CHECK -->|None| ERROR["Error: No Input"]
    INPUT_CHECK -->|One| SINGLE_MODE["Single File Mode"]
    INPUT_CHECK -->|Multiple| MULTI_MODE["Multi File Mode"]
    
    SINGLE_MODE --> MEMDUMP_CHECK{"--memdump?"}
    MEMDUMP_CHECK -->|Yes| PERFORM_MEMDUMP["performMemdump()"]
    MEMDUMP_CHECK -->|No| PERFORM_DECOMPILE["decompile()"]
    
    MULTI_MODE --> MULTI_DECOMPILE["multiDecompile()"]
    
    PERFORM_MEMDUMP --> END["Exit"]
    PERFORM_DECOMPILE --> END
    MULTI_DECOMPILE --> END
    PRINT_VER --> END
    PRINT_HELP --> END
    ERROR --> END
```

Sources: [src/wasmdec.cc:140-226]()

### Core Processing Functions

The CLI delegates to these key processing functions:

#### `performMemdump()`
Extracts memory and table data from WebAssembly modules when the `--memdump` option is used:

- Reads input file using `readFile()`
- Creates `Decompiler` instance with configuration
- Calls `dumpMemory()` and `dumpTable()` methods
- Writes binary data to `.mem` and `.table.bin` files

#### `decompile()`
Handles single-file decompilation:

- Uses existing `Decompiler` instance
- Calls `decompile()` method
- Retrieves generated C code with `getEmittedCode()`
- Writes output to specified file

#### `multiDecompile()`
Handles multi-file batch processing:

- Creates `MultiDecompiler` instance with file list
- Processes all files with consistent configuration
- Generates combined output with prefixing

Sources: [src/wasmdec.cc:86-139]()

## Configuration and Context

### Global Configuration Variables

The CLI maintains global state that gets passed to the decompilation engine:

```mermaid
graph LR
    CLI_OPTS["CLI Options"] --> GLOBALS["Global Variables"]
    GLOBALS --> CONFIG["DisasmConfig"]
    CONFIG --> DECOMPILER["Decompiler/MultiDecompiler"]
    
    subgraph GLOBALS["Global State"]
        DEBUG["debugging: bool"]
        EXTRA["extra: bool"] 
        MEMDUMP["memdump: bool"]
        INFILE["infile: string"]
        OUTFILE["outfile: string"]
        INFILES["infiles: vector<string>"]
        DMODE["dmode: DisasmMode"]
    end
```

Sources: [src/wasmdec.cc:13-19]()

## Examples

### Basic Decompilation
```bash
# Decompile a WebAssembly binary to C
wasmdec module.wasm

# Decompile with custom output file
wasmdec -o output.c module.wasm

# Decompile WebAssembly text format
wasmdec module.wast
```

### Debug and Extra Information
```bash
# Enable debug output
wasmdec -d module.wasm

# Include extra metadata
wasmdec -e module.wasm

# Combine debug and extra options
wasmdec -de -o debug_output.c module.wasm
```

### Memory Dumping
```bash
# Dump memory and table data instead of decompiling
wasmdec -m -o data_dump module.wasm
# Creates: data_dump.mem and data_dump.table.bin
```

### Multi-File Processing
```bash
# Process multiple WebAssembly files
wasmdec -o combined.c module1.wasm module2.wasm module3.wasm
```

Sources: [src/wasmdec.cc:126-139](), [src/wasmdec.cc:86-112]()

## Error Handling

The CLI provides error messages for common failure scenarios:

| Error Condition | Error Message | Exit Code |
|----------------|---------------|-----------|
| No input file provided | "ERROR: no input file provided!" | 1 |
| Failed to read input file | "ERROR: failed to read the input file!" | 1 |
| Decompilation failed | "ERROR: failed to decompile the binary." | 1 |
| Failed to write output | "ERROR: failed to write the output file." | 1 |
| MultiDecompiler failure | "ERROR: MultiDecompiler failed to decompile input." | 1 |
| Memory dump write failure | "ERROR: failed to write memory file" | 1 |

All error messages are written to `stdout` and the program exits with code 1 on failure, 0 on success.

Sources: [src/wasmdec.cc:92-93](), [src/wasmdec.cc:115-117](), [src/wasmdec.cc:121-123](), [src/wasmdec.cc:129-131](), [src/wasmdec.cc:134-136](), [src/wasmdec.cc:104-110](), [src/wasmdec.cc:212-214]()

## Version Information

The CLI reports version "1.2.1" when called with the `--version` flag. Version information is defined at compile time in the `__WASMDEC_VERSION` macro.

Sources: [src/wasmdec.cc:1](), [src/wasmdec.cc:67-69]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convert/BlockConverter.cc](src/convert/BlockConverter.cc)
- [src/wasm_api.cc](src/wasm_api.cc)

</details>



## Purpose and Scope

The C API provides a programmatic interface for embedding wasmdec's WebAssembly decompilation functionality directly into C/C++ applications. This API exposes the core decompilation engine through a simple set of C functions that handle the entire decompilation lifecycle from input processing to code generation.

For command-line usage, see [Command Line Interface](#5.1). For browser and Node.js integration, see [JavaScript/WebAssembly Interface](#5.2).

## API Overview

The C API consists of four primary functions that manage the decompilation process:

| Function | Purpose |
|----------|---------|
| `wasmdec_create_decompiler()` | Initialize a decompiler instance with configuration |
| `wasmdec_decompile()` | Execute the decompilation process |
| `wasmdec_get_decompiled_code()` | Retrieve the generated C code |
| `wasmdec_destroy_decompiler()` | Clean up decompiler resources |

## Decompilation Workflow

```mermaid
flowchart TD
    START["Application Start"]
    CREATE["wasmdec_create_decompiler()"]
    CONFIG["Configure debug, extra, mode"]
    INPUT["Provide WASM/WAST input"]
    DECOMPILE["wasmdec_decompile()"]
    CHECK["Check return value"]
    GET_CODE["wasmdec_get_decompiled_code()"]
    USE_CODE["Use generated C code"]
    CLEANUP["wasmdec_destroy_decompiler()"]
    END["Application End"]
    
    START --> CREATE
    CREATE --> CONFIG
    CONFIG --> INPUT
    INPUT --> DECOMPILE
    DECOMPILE --> CHECK
    CHECK -->|Success| GET_CODE
    CHECK -->|Failure| CLEANUP
    GET_CODE --> USE_CODE
    USE_CODE --> CLEANUP
    CLEANUP --> END
```

Sources: [src/wasm_api.cc:16-85]()

## API Component Integration

```mermaid
graph TB
    subgraph "C API Layer"
        CREATE_API["wasmdec_create_decompiler"]
        DECOMPILE_API["wasmdec_decompile"] 
        GET_CODE_API["wasmdec_get_decompiled_code"]
        DESTROY_API["wasmdec_destroy_decompiler"]
    end
    
    subgraph "Internal Components"
        DECOMPILER["Decompiler class"]
        DISASM_CONFIG["DisasmConfig"]
        DISASM_MODE["DisasmMode enum"]
        MULTI_DECOMP["MultiDecompiler"]
    end
    
    subgraph "Processing Pipeline"
        INPUT_VECTOR["vector<char> input"]
        PARSE_EXPR["Convert::parseExpr"]
        EMIT_CODE["getEmittedCode()"]
        FAILED_CHECK["failed() status"]
    end
    
    CREATE_API --> DISASM_CONFIG
    CREATE_API --> DISASM_MODE
    CREATE_API --> INPUT_VECTOR
    CREATE_API --> DECOMPILER
    
    DECOMPILE_API --> DECOMPILER
    DECOMPILE_API --> FAILED_CHECK
    
    GET_CODE_API --> EMIT_CODE
    GET_CODE_API --> FAILED_CHECK
    
    DECOMPILER --> PARSE_EXPR
    PARSE_EXPR --> EMIT_CODE
```

Sources: [src/wasm_api.cc:16-42](), [src/wasm_api.cc:50-57]()

## Function Reference

### wasmdec_create_decompiler

```c
Decompiler* wasmdec_create_decompiler(bool debug, bool extra, char* mode, char* input)
```

Creates and configures a new decompiler instance.

**Parameters:**
- `debug`: Enable debug logging information
- `extra`: Include extra binary information in decompilation output  
- `mode`: Input format - `"wasm"` for binary WebAssembly or `"wast"` for WebAssembly text
- `input`: The input WebAssembly binary or text content

**Returns:** Pointer to configured `Decompiler` instance, or `nullptr` on invalid input

**Implementation Details:**
- Converts string mode to `DisasmMode` enum value [src/wasm_api.cc:19-28]()
- Creates `DisasmConfig` with provided flags [src/wasm_api.cc:30]()
- Converts input string to `vector<char>` format [src/wasm_api.cc:32-38]()

Sources: [src/wasm_api.cc:16-42]()

### wasmdec_decompile

```c
bool wasmdec_decompile(Decompiler* decomp)
```

Executes the decompilation process on the configured input.

**Parameters:**
- `decomp`: Decompiler instance from `wasmdec_create_decompiler()`

**Returns:** `true` if decompilation succeeded, `false` if failed or null pointer

**Implementation Details:**
- Calls internal `decompile()` method [src/wasm_api.cc:53]()
- Checks failure status via `failed()` method [src/wasm_api.cc:54-55]()

Sources: [src/wasm_api.cc:50-58]()

### wasmdec_get_decompiled_code

```c
char* wasmdec_get_decompiled_code(Decompiler* decomp)
```

Retrieves the generated C code from a successful decompilation.

**Parameters:**
- `decomp`: Decompiler instance that has completed decompilation

**Returns:** Null-terminated C string containing generated code, or `nullptr` if decompilation failed

**Memory Management:**
- Allocates memory using `malloc()` [src/wasm_api.cc:71]()
- Caller responsible for freeing returned pointer
- Memory is zero-initialized [src/wasm_api.cc:72]()

Sources: [src/wasm_api.cc:66-77]()

### wasmdec_destroy_decompiler

```c
void wasmdec_destroy_decompiler(Decompiler* decomp)
```

Releases decompiler instance and associated resources.

**Parameters:**
- `decomp`: Decompiler instance to destroy

**Implementation Details:**
- Simple `delete` operation on decompiler object [src/wasm_api.cc:84]()

Sources: [src/wasm_api.cc:83-85]()

## Memory Management

The C API follows these memory management patterns:

| Resource | Allocation | Deallocation |
|----------|------------|--------------|
| `Decompiler*` | Internal `new` in `wasmdec_create_decompiler()` | `wasmdec_destroy_decompiler()` |
| Output string | `malloc()` in `wasmdec_get_decompiled_code()` | Caller's responsibility |
| Input strings | Caller-managed | Caller's responsibility |

**Important:** The string returned by `wasmdec_get_decompiled_code()` must be freed by the calling application to prevent memory leaks.

## Error Handling

The API uses the following error handling mechanisms:

- **Creation errors**: `wasmdec_create_decompiler()` returns `nullptr` for invalid mode strings
- **Processing errors**: `wasmdec_decompile()` returns `false` on decompilation failure
- **Output errors**: `wasmdec_get_decompiled_code()` returns `nullptr` if decompilation failed

Error conditions are detected through the internal `failed()` status method of the `Decompiler` class.

Sources: [src/wasm_api.cc:26-27](), [src/wasm_api.cc:54-56](), [src/wasm_api.cc:67-68]()

## Integration Considerations

### Input Format Detection

The API requires explicit mode specification rather than automatic detection:
- Use `"wasm"` for binary WebAssembly files (.wasm)
- Use `"wast"` for WebAssembly text format files (.wast)

### Thread Safety

The C API is not explicitly thread-safe. Each thread should use separate `Decompiler` instances.

### Linkage Requirements  

The API functions are declared with `extern "C"` linkage, making them callable from both C and C++ code without name mangling issues.

Sources: [src/wasm_api.cc:5](), [src/wasm_api.cc:86]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [Makefile](Makefile)
- [mkrelease.sh](mkrelease.sh)
- [release/install.sh](release/install.sh)

</details>



This document covers wasmdec's build configuration, compilation targets, dependency management, and distribution mechanisms. The build system supports both native executable compilation and WebAssembly module generation for web deployment.

For information about using the compiled interfaces, see [Command Line Interface](#5.1) and [JavaScript/WebAssembly Interface](#5.2).

## Build Architecture Overview

The build system orchestrates compilation of wasmdec into multiple deployment targets through a unified Makefile-based approach.

### Build Target Architecture

```mermaid
graph TB
    subgraph "Source Files"
        CORE_SRC["Core Sources<br/>SRC variable<br/>src/*.cc src/**/*.cc"]
        EMCC_SRC["WebAssembly Sources<br/>EMCC_SRC variable<br/>excludes wasmdec.cc"]
        CLI_ENTRY["CLI Entry Point<br/>wasmdec.cc"]
        API_ENTRY["WASM API Entry<br/>wasm_api.cc"]
    end
    
    subgraph "Build Targets"
        NATIVE_TARGET["Native Build<br/>wasmdec executable"]
        WASM_TARGET["WebAssembly Build<br/>wasmdec.js + wasmdec.wasm"]
    end
    
    subgraph "Dependencies"
        BINARYEN["Binaryen Library<br/>libbinaryen.so/dylib"]
        CXXOPTS["CxxOpts Headers<br/>command line parsing"]
    end
    
    CORE_SRC --> NATIVE_TARGET
    EMCC_SRC --> WASM_TARGET
    CLI_ENTRY --> NATIVE_TARGET
    API_ENTRY --> WASM_TARGET
    
    BINARYEN --> NATIVE_TARGET
    BINARYEN --> WASM_TARGET
    CXXOPTS --> NATIVE_TARGET
    CXXOPTS --> WASM_TARGET
```

Sources: [Makefile:1-8]()

## External Dependencies

Wasmdec relies on three external libraries managed as git submodules:

| Dependency | Purpose | Source |
|------------|---------|---------|
| `binaryen` | WebAssembly parsing and manipulation | https://github.com/WebAssembly/binaryen.git |
| `cxxopts` | Command line argument parsing | https://github.com/jarro2783/cxxopts.git |
| `testsuite` | WebAssembly test cases | https://github.com/webassembly/testsuite |

### Dependency Build Process

```mermaid
graph LR
    subgraph "Binaryen Build Chain"
        BINARYEN_SRC["binaryen sources<br/>external/binaryen/src"]
        CMAKE_BUILD["CMake Build<br/>cmake . && make"]
        NATIVE_LIB["Native Library<br/>libbinaryen.so"]
        WASM_LIB["WASM Library<br/>libbinaryen.bc"]
    end
    
    BINARYEN_SRC --> CMAKE_BUILD
    CMAKE_BUILD --> NATIVE_LIB
    BINARYEN_SRC --> WASM_LIB
    
    subgraph "Integration"
        MAKEFILE_TARGETS["Makefile Targets<br/>binaryen, wasmBinaryen"]
        INSTALL_TARGETS["Install Targets<br/>installBinaryen*"]
    end
    
    CMAKE_BUILD --> MAKEFILE_TARGETS
    WASM_LIB --> MAKEFILE_TARGETS
    NATIVE_LIB --> INSTALL_TARGETS
```

Sources: [.gitmodules:1-9](), [Makefile:41-46]()

## Native Build Configuration

The native build produces a standalone `wasmdec` executable using standard C++ compilation.

### Compiler Configuration

The native build uses `g++` with the following configuration:

```
CC=g++
CCOPTS=-std=c++14 -Iexternal/binaryen/src -Iexternal/cxxopts/include -c -Wall -g
RELEASE_CCOPTS=-std=c++14 -Iexternal/binaryen/src -c -Wall -O3
LDOPTS=-Lexternal/binaryen/lib -lbinaryen -lpthread
```

### Source File Selection

The native build includes all source files except the WebAssembly API:

```
SRC=$(wildcard src/*.cc src/**/*.cc !(src/wasm_api.cc))
```

### Native Build Process

```mermaid
graph TD
    subgraph "Compilation Phase"
        SRC_FILES["Source Files<br/>SRC variable"]
        CC_COMPILE["g++ Compilation<br/>CCOPTS flags"]
        OBJ_FILES["Object Files<br/>OBJS variable"]
    end
    
    subgraph "Linking Phase"
        LINK_STEP["Linker<br/>g++ with LDOPTS"]
        BINARYEN_LIB["libbinaryen<br/>-lbinaryen"]
        PTHREAD_LIB["POSIX Threads<br/>-lpthread"]
        EXECUTABLE["wasmdec<br/>final executable"]
    end
    
    SRC_FILES --> CC_COMPILE
    CC_COMPILE --> OBJ_FILES
    OBJ_FILES --> LINK_STEP
    BINARYEN_LIB --> LINK_STEP
    PTHREAD_LIB --> LINK_STEP
    LINK_STEP --> EXECUTABLE
```

Sources: [Makefile:1-20]()

## WebAssembly Build Configuration

The WebAssembly build uses Emscripten to compile wasmdec into a JavaScript module with WebAssembly backend.

### Emscripten Configuration

```mermaid
graph TB
    subgraph "Source Configuration"
        EMCC_SRC_SET["EMCC_SRC<br/>excludes wasmdec.cc<br/>includes wasm_api.cc"]
        BINARYEN_WASM["libbinaryen.so<br/>WebAssembly library"]
    end
    
    subgraph "Emscripten Build"
        EMCC_COMPILER["em++ Compiler<br/>EMCC_DEBUG=1"]
        BUILD_FLAGS["Build Flags<br/>-std=c++14 -O3 -Wall"]
        INCLUDE_PATHS["Include Paths<br/>binaryen/src cxxopts/include"]
    end
    
    subgraph "Export Configuration"
        EXPORTED_FUNCS["Exported Functions<br/>wasmdec_* API"]
        RUNTIME_METHODS["Runtime Methods<br/>ccall, cwrap, addOnPostRun"]
        DEBUG_FLAGS["Debug Options<br/>ASSERTIONS=1 SAFE_HEAP=1"]
    end
    
    subgraph "Output Processing"
        RAW_OUTPUT["emcc_out/wasmdec.js<br/>emcc_out/wasmdec.wasm"]
        JS_WRAPPER["wasmdec.js/wasmdec.wasm.js<br/>wrapped with window.Wasmdec"]
        FINAL_WASM["wasmdec.js/wasmdec.wasm<br/>final WebAssembly module"]
    end
    
    EMCC_SRC_SET --> EMCC_COMPILER
    BINARYEN_WASM --> EMCC_COMPILER
    BUILD_FLAGS --> EMCC_COMPILER
    INCLUDE_PATHS --> EMCC_COMPILER
    
    EXPORTED_FUNCS --> EMCC_COMPILER
    RUNTIME_METHODS --> EMCC_COMPILER
    DEBUG_FLAGS --> EMCC_COMPILER
    
    EMCC_COMPILER --> RAW_OUTPUT
    RAW_OUTPUT --> JS_WRAPPER
    RAW_OUTPUT --> FINAL_WASM
```

The WebAssembly build exports these C API functions:
- `_wasmdec_create_decompiler`
- `_wasmdec_decompile` 
- `_wasmdec_get_decompiled_code`
- `_wasmdec_destroy_decompiler`

Sources: [Makefile:21-34]()

## Installation System

The build system provides platform-specific installation targets for both the wasmdec executable and its dependencies.

### Installation Architecture

```mermaid
graph TB
    subgraph "Platform Detection"
        UNAME_CMD["uname -s command<br/>platform detection"]
        LINUX_PLATFORM["Linux Platform<br/>installLinux target"]
        DARWIN_PLATFORM["Darwin Platform<br/>installDarwin target"]
    end
    
    subgraph "Library Installation"
        BINARYEN_INSTALL["installBinaryen target<br/>platform dispatch"]
        LINUX_LIB64["Linux /usr/lib64<br/>or /usr/lib"]
        DARWIN_LIB["Darwin /usr/local/lib<br/>dylib installation"]
    end
    
    subgraph "Executable Installation"
        WASMDEC_INSTALL["install target<br/>platform dispatch"]
        LINUX_BIN["/usr/bin<br/>Linux installation"]
        DARWIN_BIN["/usr/local/bin<br/>Darwin installation"]
    end
    
    UNAME_CMD --> LINUX_PLATFORM
    UNAME_CMD --> DARWIN_PLATFORM
    
    BINARYEN_INSTALL --> LINUX_LIB64
    BINARYEN_INSTALL --> DARWIN_LIB
    
    WASMDEC_INSTALL --> LINUX_BIN
    WASMDEC_INSTALL --> DARWIN_BIN
```

### Installation Commands

| Target | Purpose | Platform |
|--------|---------|----------|
| `installBinaryenLinux` | Install libbinaryen.so to /usr/lib64 or /usr/lib | Linux |
| `installBinaryenDarwin` | Install libbinaryen.dylib to /usr/local/lib | macOS |
| `installLinux` | Install wasmdec to /usr/bin | Linux |
| `installDarwin` | Install wasmdec to /usr/local/bin | macOS |

Sources: [Makefile:47-63]()

## Release Packaging

The release system automates the creation of distributable packages containing the wasmdec executable and required libraries.

### Release Build Process

```mermaid
graph LR
    subgraph "Build Phase"
        MKRELEASE_SCRIPT["mkrelease.sh<br/>root permissions required"]
        BINARYEN_BUILD["make binaryen<br/>build dependency"]
        WASMDEC_BUILD["make default<br/>build executable"]
    end
    
    subgraph "Package Assembly"
        RELEASE_DIR["release/ directory<br/>package staging"]
        COPY_BINARY["cp wasmdec<br/>executable copy"]
        COPY_LIB["cp libbinaryen.so<br/>library copy"]
    end
    
    subgraph "Distribution"
        TAR_PACKAGE["release.tar.gz<br/>compressed package"]
        INSTALL_SCRIPT["install.sh<br/>installation automation"]
    end
    
    MKRELEASE_SCRIPT --> BINARYEN_BUILD
    MKRELEASE_SCRIPT --> WASMDEC_BUILD
    BINARYEN_BUILD --> RELEASE_DIR
    WASMDEC_BUILD --> RELEASE_DIR
    
    RELEASE_DIR --> COPY_BINARY
    RELEASE_DIR --> COPY_LIB
    COPY_BINARY --> TAR_PACKAGE
    COPY_LIB --> TAR_PACKAGE
    
    TAR_PACKAGE --> INSTALL_SCRIPT
```

### Release Installation Script

The [release/install.sh:1-20]() script provides automated installation:

1. **Root Permission Check**: Validates script runs with root privileges
2. **Binary Verification**: Confirms wasmdec executable exists
3. **Library Installation**: Copies `libbinaryen.so` to appropriate system library directory
4. **Executable Installation**: Copies `wasmdec` to `/usr/bin`

Sources: [mkrelease.sh:1-18](), [release/install.sh:1-20]()

## Build Target Summary

| Target | Command | Output | Purpose |
|--------|---------|---------|---------|
| `default` | `make` | `wasmdec` executable | Native CLI tool |
| `wasm` | `make wasm` | `wasmdec.js` + `wasmdec.wasm` | Web/Node.js module |
| `binaryen` | `make binaryen` | `libbinaryen.so` | Build dependency library |
| `all` | `make all` | Complete installation | Build and install everything |
| `clean` | `make clean` | - | Remove build artifacts |

Sources: [Makefile:10-71]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/decompiler/DecompilerCtx.h](src/decompiler/DecompilerCtx.h)
- [src/parsers/nop.cc](src/parsers/nop.cc)
- [src/parsers/parser.cc](src/parsers/parser.cc)
- [src/parsers/parser.h](src/parsers/parser.h)
- [src/wasm/WasmContext.cc](src/wasm/WasmContext.cc)
- [src/wasm/WasmContext.h](src/wasm/WasmContext.h)
- [src/wasm/WasmUtils.cc](src/wasm/WasmUtils.cc)
- [src/wasm/WasmUtils.h](src/wasm/WasmUtils.h)

</details>



This document provides guidance for developers who want to understand, modify, or extend the wasmdec codebase. It covers the development environment setup, code organization patterns, key extension points, and debugging practices.

For information about using wasmdec as an end user, see [Getting Started](#2). For details about the overall system architecture, see [Architecture](#3). For comprehensive documentation of individual components, see [Core Decompilation Engine](#4).

## Development Environment Setup

### Repository Structure

The wasmdec codebase follows a modular organization that separates concerns across different functional areas:

```mermaid
graph TD
    subgraph "Repository Root"
        GITIGNORE[".gitignore<br/>Build artifacts exclusion"]
        MAKEFILE["Makefile<br/>Build orchestration"]
        INSTALL["install.sh<br/>Installation script"]
    end
    
    subgraph "Source Code"
        SRC_DIR["src/"]
        PARSERS["src/parsers/<br/>Expression parsing system"]
        WASM["src/wasm/<br/>WASM utilities and context"]
        CONVERT["src/convert/<br/>WASM to C conversion"]
        DECOMPILER["src/decompiler/<br/>Core decompilation logic"]
    end
    
    subgraph "Build Outputs"
        OUT_DIR["out/<br/>Compilation artifacts"]
        RELEASE_DIR["release/<br/>Distribution packages"]
        EMCC_OUT["emcc_out/<br/>WebAssembly build outputs"]
    end
    
    subgraph "Generated Files"
        OUT_C["out.c<br/>Decompilation output"]
        BINARY["wasmdec<br/>CLI executable"]
        LIB_SO["libbinaryen.so<br/>Runtime library"]
    end
    
    SRC_DIR --> PARSERS
    SRC_DIR --> WASM
    SRC_DIR --> CONVERT
    SRC_DIR --> DECOMPILER
    
    MAKEFILE --> OUT_DIR
    MAKEFILE --> RELEASE_DIR
    MAKEFILE --> EMCC_OUT
```

Sources: [.gitignore:1-15]()

### Build Artifacts and Exclusions

The development environment generates several categories of build artifacts that are excluded from version control:

| Category | Files | Purpose |
|----------|-------|---------|
| Compilation | `*.o`, `*.bin` | Intermediate object files |
| Executables | `wasmdec`, `release/wasmdec` | Built CLI tools |
| Libraries | `libbinaryen.so`, `release/libbinaryen.so` | Runtime dependencies |
| Output | `out.c`, `wasmdec*.wast` | Generated decompilation results |
| Packages | `release*.tar.gz`, `wasmdec*.tar.gz` | Distribution archives |
| Debug | `.gdb_history`, `wasmdec*.map` | Debugging information |
| Web Build | `emcc_out/` | Emscripten WebAssembly outputs |

Sources: [.gitignore:1-15]()

## Core Code Organization

### Expression Processing Architecture

The parser system implements a centralized dispatch pattern where the main `expression` function routes different WASM expression types to specialized handlers:

```mermaid
graph TD
    subgraph "Central Dispatcher"
        EXPR_FUNC["wasmdec::parsers::expression()<br/>parser.cc:4"]
    end
    
    subgraph "Expression Type Handlers"
        BLOCK_H["block(Context*, Expression*)<br/>Block expressions"]
        BINARY_H["binary(Context*, Expression*)<br/>Binary operations"]
        CALL_H["call(Context*, Expression*)<br/>Function calls"]
        IF_H["_if(Context*, Expression*)<br/>Conditional expressions"]
        LOAD_H["load(Context*, Expression*)<br/>Memory load operations"]
        STORE_H["store(Context*, Expression*)<br/>Memory store operations"]
        CONST_H["_const(Context*, Expression*)<br/>Constant values"]
        UNARY_H["unary(Context*, Expression*)<br/>Unary operations"]
    end
    
    subgraph "WASM Expression Types"
        BLOCK_TYPE["Block"]
        BINARY_TYPE["Binary"]
        CALL_TYPE["Call"]
        IF_TYPE["If"]
        LOAD_TYPE["Load"]
        STORE_TYPE["Store"]
        CONST_TYPE["Const"]
        UNARY_TYPE["Unary"]
    end
    
    EXPR_FUNC --> BLOCK_H
    EXPR_FUNC --> BINARY_H
    EXPR_FUNC --> CALL_H
    EXPR_FUNC --> IF_H
    EXPR_FUNC --> LOAD_H
    EXPR_FUNC --> STORE_H
    EXPR_FUNC --> CONST_H
    EXPR_FUNC --> UNARY_H
    
    BLOCK_TYPE --> EXPR_FUNC
    BINARY_TYPE --> EXPR_FUNC
    CALL_TYPE --> EXPR_FUNC
    IF_TYPE --> EXPR_FUNC
    LOAD_TYPE --> EXPR_FUNC
    STORE_TYPE --> EXPR_FUNC
    CONST_TYPE --> EXPR_FUNC
    UNARY_TYPE --> EXPR_FUNC
```

Sources: [src/parsers/parser.h:8-35](), [src/parsers/parser.cc:4-56]()

### Context Management System

The context system provides state management across different scopes of the decompilation process:

```mermaid
graph LR
    subgraph "Context Types"
        GLOBAL_CTX["Context(Module*)<br/>Global scope<br/>WasmContext.cc:17"]
        FUNC_CTX["Context(Function*, Module*, DecompilerCtx*)<br/>Function scope<br/>WasmContext.cc:4"]
    end
    
    subgraph "Context State"
        IS_GLOBAL["isGlobal: bool<br/>Scope identifier"]
        DEPTH["depth: int<br/>Expression nesting level"]
        FUNCTION["fn: Function*<br/>Current function context"]
        MODULE["mod: Module*<br/>Current module context"]
        DECOMP_CTX["dctx: DecompilerCtx*<br/>Decompiler state"]
    end
    
    subgraph "Processing State"
        LAST_SET["lastSetLocal: int<br/>Recent local variable"]
        LAST_EXPR["lastExpr: Expression*<br/>Previous expression"]
        FUNC_LEVEL["functionLevelExpression: bool<br/>Top-level detection"]
        IF_CONDITION["isIfCondition: bool<br/>Conditional context"]
    end
    
    GLOBAL_CTX --> IS_GLOBAL
    GLOBAL_CTX --> MODULE
    FUNC_CTX --> FUNCTION
    FUNC_CTX --> MODULE
    FUNC_CTX --> DECOMP_CTX
    
    IS_GLOBAL --> DEPTH
    FUNCTION --> LAST_SET
    MODULE --> LAST_EXPR
    DECOMP_CTX --> FUNC_LEVEL
    DEPTH --> IF_CONDITION
```

Sources: [src/wasm/WasmContext.h:11-28](), [src/wasm/WasmContext.cc:4-21]()

## Extending the Parser System

### Adding New Expression Handlers

To add support for new WASM expression types, developers follow this pattern:

1. **Declare the handler function** in [src/parsers/parser.h:8-35]()
2. **Implement the handler** in a separate `.cc` file following the pattern in [src/parsers/nop.cc:1-6]()
3. **Register the handler** in the central dispatcher [src/parsers/parser.cc:4-56]()

Example handler implementation pattern:
```cpp
// Following the pattern from nop.cc
string wasmdec::parsers::new_expression_type(Context* ctx, Expression* ex) {
    // Cast to specific expression type
    // Process expression using ctx for state
    // Return C code string with proper indentation using util::tab()
}
```

### Utility Functions for Parser Development

The `util` class provides essential helper functions for parser development:

| Function | Purpose | Usage Pattern |
|----------|---------|---------------|
| `tab(int)` | Code indentation | `util::tab(ctx->depth) + "code"` |
| `getLiteralValue(Literal*)` | Convert WASM literals to C | Type-safe literal conversion |
| `getLocalIndex(Function*, int)` | Local variable indexing | Account for parameter offset |
| `getAddrStr(Address*)` | Memory address formatting | Hexadecimal address representation |
| `resolveFType(Module*, Name)` | Function type resolution | Type signature lookup |

Sources: [src/wasm/WasmUtils.h:9-20](), [src/wasm/WasmUtils.cc:4-66]()

## Development Patterns and Conventions

### Context-Aware Processing

All parser functions receive a `Context*` parameter that provides:

- **Scope information**: Global vs function-level processing
- **Nesting depth**: For proper code indentation via `ctx->depth`
- **Module state**: Access to WASM module structure
- **Function state**: Current function being processed
- **Decompiler state**: Shared processing context

```mermaid
graph TD
    subgraph "Context Usage Pattern"
        PARSER_FUNC["Parser Function"]
        CHECK_SCOPE["Check ctx->isGlobal"]
        ACCESS_MODULE["Access ctx->mod"]
        ACCESS_FUNCTION["Access ctx->fn"]
        USE_DEPTH["Use ctx->depth for indentation"]
        UPDATE_STATE["Update ctx state as needed"]
    end
    
    PARSER_FUNC --> CHECK_SCOPE
    CHECK_SCOPE --> ACCESS_MODULE
    ACCESS_MODULE --> ACCESS_FUNCTION
    ACCESS_FUNCTION --> USE_DEPTH
    USE_DEPTH --> UPDATE_STATE
```

Sources: [src/wasm/WasmContext.h:11-28](), [src/parsers/nop.cc:4-6]()

### Error Handling and Fallbacks

The expression dispatcher includes fallback handling for unknown expression types:

```cpp
// From parser.cc:56
return "/* UNKNOWN EXPRESSION */";
```

This pattern ensures that decompilation continues even when encountering unsupported WASM constructs, producing commented placeholders in the output C code.

Sources: [src/parsers/parser.cc:56]()

### Type Safety and Literal Conversion

The `getLiteralValue` function demonstrates the type-safe approach used throughout the codebase:

```cpp
// Pattern from WasmUtils.cc:28-51
switch (val->type) {
    case Type::i32: /* convert and return */
    case Type::i64: /* convert and return */
    case Type::f32: /* convert and return */
    case Type::f64: /* convert and return */
    default: return "/* invalid type */";
}
```

This explicit type handling ensures robust conversion from WASM types to C equivalents.

Sources: [src/wasm/WasmUtils.cc:23-52]()

## Testing and Debugging

### Debug Output Integration

The context system supports debug output through the `DecompilerCtx` component, though the current implementation is minimal:

```cpp
// From DecompilerCtx.h
class DecompilerCtx {
    int stackOverflowAbortId;
};
```

Developers can extend this class to add debugging state and configuration options.

Sources: [src/decompiler/DecompilerCtx.h:5-8]()

### Development Workflow

1. **Local Development**: Use the standard build system for native compilation
2. **Web Development**: Use Emscripten build target for browser testing
3. **Expression Testing**: Add test cases by implementing new parser functions
4. **Integration Testing**: Test with actual WASM files through the CLI interface

For comprehensive testing procedures, see [Testing Framework](#7.1).

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/asmjs/Makefile](test/asmjs/Makefile)
- [test/asmjs/main.c](test/asmjs/main.c)
- [test/emcc/Makefile](test/emcc/Makefile)
- [test/emcc/main.c](test/emcc/main.c)
- [test/tests.sh](test/tests.sh)
- [test/wasm/emcc.wasm](test/wasm/emcc.wasm)
- [test/wasm/emcc.wast](test/wasm/emcc.wast)

</details>



This page documents wasmdec's testing framework, which validates the decompiler's functionality across different input formats and use cases. The testing system ensures that wasmdec can successfully process WebAssembly binary files (`.wasm`), WebAssembly text files (`.wast`), and asm.js files (`.js`) without errors.

For information about the core decompilation functionality being tested, see [Core Decompilation Engine](#4). For build system details related to test compilation, see [Build System](#6).

## Test Architecture Overview

The testing framework follows a simple but effective validation approach, focusing on successful decompilation rather than output correctness verification.

```mermaid
graph TD
    subgraph "Test Execution"
        SCRIPT["tests.sh"] --> DOTEST["do_test function"]
        DOTEST --> WASMDEC["wasmdec -i input -o test.c -e -d"]
        WASMDEC --> CHECK["Exit code validation"]
        CHECK --> CLEANUP["rm -f test.c"]
    end
    
    subgraph "Test Inputs"
        WASM["WASM binaries (.wasm)"]
        WAST["WASM text (.wast)"]
        ASMJS["Asm.js files (.js)"]
        GENERATED["Generated test cases"]
    end
    
    subgraph "Test Generation"
        CSRC["C source files"]
        EMCC["Emscripten (emcc)"]
        MAKEFILES["Build Makefiles"]
        CSRC --> EMCC
        EMCC --> GENERATED
        MAKEFILES --> EMCC
    end
    
    WASM --> DOTEST
    WAST --> DOTEST
    ASMJS --> DOTEST
    GENERATED --> DOTEST
```

**Test Execution Flow**
Sources: [test/tests.sh:1-27]()

## Test Script Implementation

The core testing logic is implemented in the `do_test` function, which provides a standardized way to validate wasmdec's operation:

```mermaid
flowchart TD
    START["do_test function call"] --> INVOKE["wasmdec -i $1 -o test.c -e -d"]
    INVOKE --> EXITCHECK["Check $? exit code"]
    EXITCHECK --> SUCCESS["Exit code == 0"]
    EXITCHECK --> FAILURE["Exit code != 0"]
    
    SUCCESS --> PASS["Echo 'TEST SUCCESS'"]
    FAILURE --> FAIL["Echo 'TEST FAIL'"]
    FAIL --> EXIT["exit 1"]
    
    PASS --> CLEANUP["rm -f test.c"]
    CLEANUP --> RETURN["Function return"]
```

**Test Function Workflow**
Sources: [test/tests.sh:6-17]()

The test function accepts a single parameter (the input file path) and follows this sequence:
- Invokes `wasmdec` with debug (`-d`) and extra (`-e`) flags enabled
- Captures the exit code to determine success or failure
- Removes the generated output file to clean up

## Test Case Organization

The test suite is organized into several categories of input files:

| Test Category | File Pattern | Purpose | Example Files |
|---------------|--------------|---------|---------------|
| WASM Binaries | `*.wasm` | Binary WebAssembly modules | `wasm/emcc.wasm`, `wasm/funcs.wasm` |
| WASM Text | `*.wast` | Text format WebAssembly | `wasm/emcc.wast`, `wasm/switch.wast` |
| Function Tests | `wast-tests/*.wast` | Isolated function testing | `wast-tests/addTwo.wast`, `wast-tests/funcs.wast` |
| Control Flow | `wasm/switch.*` | Switch statement validation | `wasm/switch.wasm`, `wasm/switch.wast` |

```mermaid
graph LR
    subgraph "Test Directories"
        TESTROOT["test/"]
        WASM["wasm/"]
        WASTTESTS["wast-tests/"]
        EMCC["emcc/"]
        ASMJS["asmjs/"]
    end
    
    subgraph "Test Files"
        EMCCWASM["emcc.wasm"]
        EMCCWAST["emcc.wast"]
        FUNCS["funcs.wasm"]
        SWITCH1["switch.wasm"]
        SWITCH2["switch.wast"]
        ADDTWO["addTwo.wast"]
        FUNCSWAST["funcs.wast"]
    end
    
    TESTROOT --> WASM
    TESTROOT --> WASTTESTS
    TESTROOT --> EMCC
    TESTROOT --> ASMJS
    
    WASM --> EMCCWASM
    WASM --> EMCCWAST
    WASM --> FUNCS
    WASM --> SWITCH1
    WASM --> SWITCH2
    
    WASTTESTS --> ADDTWO
    WASTTESTS --> FUNCSWAST
```

**Test File Structure**
Sources: [test/tests.sh:21-27]()

## Test Case Generation

The framework includes build infrastructure for generating test cases from C source code using Emscripten:

```mermaid
graph TD
    subgraph "Source Files"
        MAINC["main.c"]
        ASMJSC["asmjs/main.c"]
    end
    
    subgraph "Build Process"
        EMCCMAKE["emcc/Makefile"]
        ASMJSMAKE["asmjs/Makefile"]
        EMCCCMD["emcc -g -s WASM=1 -s SIDE_MODULE=1"]
        ASMJSCMD["emcc -Os -s WASM=0"]
    end
    
    subgraph "Generated Outputs"
        WASMOUT["emcc.wasm"]
        ASMJSOUT["out.asm.js"]
    end
    
    MAINC --> EMCCMAKE
    ASMJSC --> ASMJSMAKE
    
    EMCCMAKE --> EMCCCMD
    ASMJSMAKE --> ASMJSCMD
    
    EMCCCMD --> WASMOUT
    ASMJSCMD --> ASMJSOUT
```

**Test Generation Pipeline**
Sources: [test/emcc/Makefile:1-9](), [test/asmjs/Makefile:1-2]()

### Emscripten Build Configuration

The `emcc` test case generation uses specific compiler flags:
- `-g`: Include debug information
- `-s WASM=1`: Generate WebAssembly output
- `-s SIDE_MODULE=1`: Create a side module

The `asmjs` test case generation uses:
- `-Os`: Optimize for size
- `-s WASM=0`: Generate asm.js instead of WebAssembly

Sources: [test/emcc/Makefile:3](), [test/asmjs/Makefile:2]()

## Test Execution

The main test runner executes all test cases sequentially:

```bash
do_test "wasm/emcc.wast"
do_test "wasm/emcc.wasm"
do_test "wasm/funcs.wasm"
do_test "wasm/switch.wasm"
do_test "wasm/switch.wast"
do_test "wast-tests/addTwo.wast"
do_test "wast-tests/funcs.wast"
```

Each test must complete successfully (exit code 0) for the entire test suite to pass. If any test fails, the script terminates with exit code 1.

Sources: [test/tests.sh:21-27]()

## Sample Test Input

The framework includes representative test cases that exercise different WebAssembly features:

**Complex Function Example**: The `emcc.wast` file contains a full WebAssembly module with:
- Import/export declarations
- Global variables and memory management
- Function definitions with control flow
- Stack operations and function calls

This test case validates wasmdec's ability to handle real-world WebAssembly modules generated by Emscripten.

Sources: [test/wasm/emcc.wast:1-314]()

## Running Tests

To execute the test suite:
1. Ensure wasmdec is installed (`make install` in root directory)
2. Navigate to the test directory
3. Run `./tests.sh`

The script provides clear output indicating success or failure for each test case, making it easy to identify issues during development.

Sources: [test/tests.sh:4]()

---

# Page: Utility Components

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/decompiler/DecompilerCtx.h](src/decompiler/DecompilerCtx.h)
- [src/parsers/load.cc](src/parsers/load.cc)
- [src/parsers/nop.cc](src/parsers/nop.cc)
- [src/parsers/store.cc](src/parsers/store.cc)
- [src/wasm/WasmContext.cc](src/wasm/WasmContext.cc)
- [src/wasm/WasmContext.h](src/wasm/WasmContext.h)
- [src/wasm/WasmUtils.cc](src/wasm/WasmUtils.cc)
- [src/wasm/WasmUtils.h](src/wasm/WasmUtils.h)

</details>



This document covers the helper classes and utility functions that provide supporting functionality throughout the wasmdec decompilation engine. These components handle context management, code formatting, type conversions, and other common operations used by the core decompilation pipeline.

For information about the main decompilation algorithms, see [Core Decompilation Engine](#4). For parser-specific functionality, see [Expression Processing](#4.3).

## Context Management System

The wasmdec decompiler uses a layered context system to track state during the decompilation process. This system manages both global module-level information and function-specific processing state.

### Context Architecture

```mermaid
graph TB
    subgraph "Context Hierarchy"
        GlobalCtx["Context (Global)"]
        FuncCtx["Context (Function)"]
        DecompCtx["DecompilerCtx"]
    end
    
    subgraph "WASM Entities"
        Module["Module*"]
        Function["Function*"]
    end
    
    subgraph "State Information"
        Depth["depth: int"]
        IsGlobal["isGlobal: bool"]
        IsIfCond["isIfCondition: bool"]
        LastExpr["lastExpr: Expression*"]
        FuncLevel["functionLevelExpression: bool"]
        LastSetLocal["lastSetLocal: int"]
    end
    
    GlobalCtx --> Module
    FuncCtx --> Module
    FuncCtx --> Function
    FuncCtx --> DecompCtx
    
    GlobalCtx --> IsGlobal
    FuncCtx --> Depth
    FuncCtx --> IsIfCond
    FuncCtx --> LastExpr
    FuncCtx --> FuncLevel
    FuncCtx --> LastSetLocal
```

**Context Class Structure**

The `Context` class serves as the primary state container, supporting both global and function-level processing modes through two distinct constructors.

Sources: [src/wasm/WasmContext.h:11-28](), [src/wasm/WasmContext.cc:4-21]()

### DecompilerCtx Integration

```mermaid
graph LR
    subgraph "Context Creation Patterns"
        GlobalConstruct["Context(Module*)"]
        FuncConstruct["Context(Function*, Module*, DecompilerCtx*)"]
    end
    
    subgraph "Context State"
        HasDecompCtx["hasDecompilerCtx: bool"]
        DctxPtr["dctx: DecompilerCtx*"]
    end
    
    subgraph "Usage Context"
        GlobalProc["Global Processing"]
        FuncProc["Function Processing"]
    end
    
    GlobalConstruct --> GlobalProc
    FuncConstruct --> FuncProc
    FuncConstruct --> HasDecompCtx
    FuncConstruct --> DctxPtr
```

The `DecompilerCtx` class provides additional state management for decompiler-specific operations, currently tracking stack overflow handling.

Sources: [src/decompiler/DecompilerCtx.h:5-8](), [src/wasm/WasmContext.cc:9-16]()

## General Utility Functions

The `util` class provides a collection of static utility functions used throughout the decompilation process for formatting, type conversion, and data extraction operations.

### Utility Function Categories

```mermaid
graph TB
    subgraph "util Class Functions"
        subgraph "Code Formatting"
            TabFunc["tab(int)"]
        end
        
        subgraph "Type Resolution"
            ResolveFType["resolveFType(Module*, Name)"]
            GetLocalIndex["getLocalIndex(Function*, int)"]
        end
        
        subgraph "Value Conversion"
            GetLiteralValue["getLiteralValue(Literal*)"]
            GetAddrStr["getAddrStr(Address*)"]
            BoolStr["boolStr(bool)"]
            GetHex["getHex<T>(T)"]
        end
    end
    
    subgraph "Output Types"
        StringOutput["string"]
        FunctionTypePtr["FunctionType*"]
        IntOutput["int"]
    end
    
    TabFunc --> StringOutput
    ResolveFType --> FunctionTypePtr
    GetLocalIndex --> IntOutput
    GetLiteralValue --> StringOutput
    GetAddrStr --> StringOutput
    BoolStr --> StringOutput
    GetHex --> StringOutput
```

**Code Formatting Functions**

The `tab()` function generates indentation strings based on nesting depth, essential for producing readable C code output.

**Type Resolution Functions**

The `resolveFType()` function searches a module's function types by name, while `getLocalIndex()` calculates correct local variable indices accounting for function parameters.

**Value Conversion Functions**

Multiple functions handle conversion of WASM values to C string representations, including literals, addresses, booleans, and hexadecimal formatting.

Sources: [src/wasm/WasmUtils.h:11-19](), [src/wasm/WasmUtils.cc:4-66]()

## Literal Value Processing

The literal value conversion system handles the translation of WASM constant values into C-compatible string representations across different numeric types.

### Type-Specific Conversion Logic

```mermaid
graph TD
    subgraph "getLiteralValue Processing"
        LiteralInput["Literal* val"]
        TypeSwitch["val->type switch"]
        
        subgraph "Type Cases"
            TypeNone["Type::none / unreachable"]
            TypeI32["Type::i32"]
            TypeI64["Type::i64"]
            TypeF32["Type::f32"]
            TypeF64["Type::f64"]
        end
        
        subgraph "Conversion Operations"
            GetI32["val->geti32()"]
            GetI64["val->geti64()"]
            GetF32["val->getf32()"]
            GetF64["val->getf64()"]
        end
        
        subgraph "String Output"
            ZeroStr["\"0\""]
            I32Str["to_string(i32)"]
            I64Str["to_string(i64)"]
            F32Str["to_string(f32)"]
            F64Str["to_string(f64)"]
            InvalidStr["\"/* invalid type */\""]
        end
    end
    
    LiteralInput --> TypeSwitch
    TypeSwitch --> TypeNone
    TypeSwitch --> TypeI32
    TypeSwitch --> TypeI64
    TypeSwitch --> TypeF32
    TypeSwitch --> TypeF64
    
    TypeNone --> ZeroStr
    TypeI32 --> GetI32 --> I32Str
    TypeI64 --> GetI64 --> I64Str
    TypeF32 --> GetF32 --> F32Str
    TypeF64 --> GetF64 --> F64Str
```

Sources: [src/wasm/WasmUtils.cc:23-52]()

## Usage Patterns in Parser Integration

The utility components are extensively used throughout the parser system, particularly for state management and code formatting during expression processing.

### Parser-Utility Integration Pattern

```mermaid
graph LR
    subgraph "Parser Functions"
        StoreParser["parsers::store"]
        LoadParser["parsers::load"]
        NopParser["parsers::nop"]
    end
    
    subgraph "Context Usage"
        DepthAccess["ctx->depth"]
        LastExprSet["ctx->lastExpr = ex"]
        FuncLevelSet["ctx->functionLevelExpression = false"]
    end
    
    subgraph "Utility Calls"
        TabCall["util::tab(ctx->depth)"]
        ParseExprCall["Convert::parseExpr(ctx, expr)"]
    end
    
    subgraph "Output Generation"
        IndentedCode["Indented C Code"]
        FormattedExprs["Formatted Expressions"]
    end
    
    StoreParser --> DepthAccess
    StoreParser --> LastExprSet
    StoreParser --> FuncLevelSet
    LoadParser --> TabCall
    NopParser --> TabCall
    
    TabCall --> IndentedCode
    ParseExprCall --> FormattedExprs
```

**Common Usage Patterns**

1. **Context State Updates**: Parsers frequently update `lastExpr` and `functionLevelExpression` fields to track processing state
2. **Indentation Management**: The `util::tab()` function is called with `ctx->depth` to maintain proper code formatting
3. **Conditional Formatting**: Context flags like `isIfCondition` and `isInPolyAssignment` control output formatting

Sources: [src/parsers/store.cc:7-33](), [src/parsers/load.cc:8-11](), [src/parsers/nop.cc:5]()

## Template Functions and Type Safety

The utility system includes template functions for type-safe operations, particularly for hexadecimal formatting of different numeric types.

### Template Function Implementation

The `getHex<T>()` template function provides type-safe hexadecimal formatting with automatic width calculation based on the input type size.

```mermaid
graph TB
    subgraph "Template Function Flow"
        TemplateInput["T val"]
        Stringstream["stringstream stream"]
        
        subgraph "Formatting Operations"
            HexPrefix["\"0x\" prefix"]
            ZeroPad["setfill('0')"]
            WidthCalc["setw(sizeof(T) * 2)"]
            HexMode["hex << val"]
        end
        
        FormattedOutput["Formatted hex string"]
    end
    
    TemplateInput --> Stringstream
    Stringstream --> HexPrefix
    Stringstream --> ZeroPad
    Stringstream --> WidthCalc
    Stringstream --> HexMode
    HexMode --> FormattedOutput
```

This template approach ensures consistent hexadecimal formatting across different numeric types while maintaining type safety at compile time.

Sources: [src/wasm/WasmUtils.h:17-29]()

---

# Page: Examples and Test Cases

# Examples and Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/asmjs/Makefile](test/asmjs/Makefile)
- [test/asmjs/main.c](test/asmjs/main.c)
- [test/disasm/emcc.c](test/disasm/emcc.c)
- [test/emcc/Makefile](test/emcc/Makefile)
- [test/emcc/main.c](test/emcc/main.c)
- [test/wasm/emcc.wasm](test/wasm/emcc.wasm)
- [test/wasm/emcc.wast](test/wasm/emcc.wast)

</details>



This document covers wasmdec's test suite and practical examples, demonstrating the decompiler's capabilities across different WebAssembly input formats and compilation scenarios. The examples serve both as validation test cases and as practical demonstrations of wasmdec's decompilation process.

For information about the testing framework infrastructure, see [Testing Framework](#7.1). For details about the core decompilation engine being tested, see [Core Decompilation Engine](#4).

## Test Case Organization

wasmdec's test cases are organized into format-specific directories that demonstrate different input scenarios and compilation toolchains:

```mermaid
graph TB
    subgraph "test/"
        EMCC["test/emcc/<br/>Emscripten WASM"]
        WASM["test/wasm/<br/>WASM binaries & text"]
        ASMJS["test/asmjs/<br/>Asm.js modules"]
        DISASM["test/disasm/<br/>Decompiled output"]
    end
    
    subgraph "Input Sources"
        C_SRC["C source files<br/>main.c"]
        MAKE["Build scripts<br/>Makefile"]
    end
    
    subgraph "Generated Artifacts"
        WASM_BIN["WebAssembly binary<br/>.wasm files"]
        WAST_TXT["WebAssembly text<br/>.wast files"]  
        ASMJS_OUT["Asm.js output<br/>.js files"]
        DECOMP_C["Decompiled C<br/>.c files"]
    end
    
    C_SRC --> EMCC
    C_SRC --> ASMJS
    MAKE --> EMCC
    MAKE --> ASMJS
    
    EMCC --> WASM_BIN
    EMCC --> WAST_TXT
    ASMJS --> ASMJS_OUT
    
    WASM_BIN --> WASM
    WAST_TXT --> WASM
    
    WASM --> DISASM
    EMCC --> DISASM
    ASMJS --> DISASM
    
    DISASM --> DECOMP_C
```

Sources: [test/emcc/Makefile:1-9](), [test/asmjs/Makefile:1-2](), [test/emcc/main.c:1-22](), [test/asmjs/main.c:1-8]()

## Core Example: Emscripten Test Case

The primary test case demonstrates a complete compilation and decompilation cycle using Emscripten-generated WebAssembly:

### Original C Source

The test begins with a simple C program that exercises key language features:

| Feature | Code Location | Purpose |
|---------|---------------|---------|
| Function definitions | [test/emcc/main.c:3-5]() | Tests function call decompilation |
| Control flow | [test/emcc/main.c:9-14]() | Tests loop and conditional decompilation |
| Standard library calls | [test/emcc/main.c:15,20]() | Tests import handling |
| Arithmetic operations | [test/emcc/main.c:4,17,19]() | Tests expression parsing |

### Compilation Process

The build process uses Emscripten with specific flags to generate WebAssembly:

```mermaid
flowchart LR
    SRC["main.c<br/>Original C source"]
    EMCC["emcc compiler<br/>-g -s WASM=1 -s SIDE_MODULE=1"]
    WASM_OUT["emcc.wasm<br/>Binary output"]
    WAST_OUT["emcc.wast<br/>Text representation"]
    
    SRC --> EMCC
    EMCC --> WASM_OUT
    EMCC --> WAST_OUT
    
    subgraph "Compilation Flags"
        DEBUG["-g: Debug info"]
        WASM_FLAG["-s WASM=1: WebAssembly target"]
        SIDE["-s SIDE_MODULE=1: Standalone module"]
    end
```

Sources: [test/emcc/Makefile:3,7]()

### Decompilation Output Structure

The decompiled output demonstrates wasmdec's systematic approach to code generation:

```mermaid
graph TB
    subgraph "Decompiled Structure"
        PREAMBLE["Preamble<br/>Lines 1-26"]
        IMPORTS["Import Declarations<br/>Lines 28-94"]
        GLOBALS["Global Variables<br/>Lines 95-114"]
        FUNCTIONS["Function Definitions<br/>Lines 116-312"]
        EXPORTS["Export Metadata<br/>Lines 294-312"]
    end
    
    subgraph "Preamble Components"
        INCLUDES["#include directives<br/>stdint.h, math.h"]
        TYPEDEFS["Type definitions<br/>float32_t, wasm_table_t"]
        HELPERS["Helper functions<br/>_rotl, _rotr"]
        MACROS["Utility macros<br/>MAX, MIN"]
        HOST_FUNCS["Host function declarations"]
    end
    
    subgraph "Function Categories"
        STACK_MGMT["Stack Management<br/>fn_stackAlloc, fn_stackSave"]
        USER_FUNCS["User Functions<br/>fn__doubleValue, fn__main"]
        RUNTIME["Runtime Functions<br/>fn___post_instantiate"]
    end
    
    PREAMBLE --> INCLUDES
    PREAMBLE --> TYPEDEFS
    PREAMBLE --> HELPERS
    PREAMBLE --> MACROS
    PREAMBLE --> HOST_FUNCS
    
    FUNCTIONS --> STACK_MGMT
    FUNCTIONS --> USER_FUNCS
    FUNCTIONS --> RUNTIME
```

Sources: [test/disasm/emcc.c:1-26](), [test/disasm/emcc.c:28-94](), [test/disasm/emcc.c:95-114](), [test/disasm/emcc.c:116-312]()

## Input Format Coverage

### WebAssembly Binary Format

The binary format test demonstrates wasmdec's ability to process compiled `.wasm` files directly:

- **Input**: [test/wasm/emcc.wasm:1-27]() - Binary WebAssembly module
- **Processing**: Direct binary parsing through the decompilation pipeline
- **Output**: Complete C source reconstruction with all module components

### WebAssembly Text Format

The text format provides human-readable WebAssembly for debugging and analysis:

Key structural elements parsed from WAST:
- Module type signatures: [test/wasm/emcc.wast:2-4]()
- Import declarations: [test/wasm/emcc.wast:5-15]()
- Global variable definitions: [test/wasm/emcc.wast:16-33]()
- Function implementations: [test/wasm/emcc.wast:40-312]()
- Export specifications: [test/wasm/emcc.wast:36-39]()

### Asm.js Format

The Asm.js test case validates backwards compatibility:

```mermaid
graph LR
    ASM_SRC["main.c<br/>Simple C program"]
    ASM_BUILD["emcc -Os -s WASM=0<br/>Asm.js compilation"]
    ASM_OUT["out.asm.js<br/>JavaScript output"]
    ASM_DECOMP["Decompiled C<br/>wasmdec processing"]
    
    ASM_SRC --> ASM_BUILD
    ASM_BUILD --> ASM_OUT
    ASM_OUT --> ASM_DECOMP
```

Sources: [test/asmjs/main.c:1-8](), [test/asmjs/Makefile:2]()

## Feature Validation Through Examples

### Expression Handling

The test cases validate wasmdec's expression parsing capabilities:

| Expression Type | Original C | WebAssembly | Decompiled Result |
|----------------|------------|-------------|-------------------|
| Arithmetic | `value * 2` | `i32.shl (get_local $2) (i32.const 1)` | `local_3 = local_2 << 1` |
| Function calls | `doubleValue(val)` | `call $_doubleValue` | `fn__doubleValue(local_7)` |
| Control flow | `while(1) { ... break; }` | `loop $while-in ... br $while-out` | `while (1) { ... break; }` |

Sources: [test/emcc/main.c:4](), [test/wasm/emcc.wast:139-142](), [test/disasm/emcc.c:198]()

### Memory Operations

Stack allocation and memory access patterns:

```mermaid
graph TB
    subgraph "Stack Management Pattern"
        SAVE["fn_stackSave()<br/>Save current stack"]
        ALLOC["fn_stackAlloc(size)<br/>Allocate stack space"]
        USE["Function execution<br/>Use allocated space"]
        RESTORE["fn_stackRestore(saved)<br/>Restore stack state"]
    end
    
    SAVE --> ALLOC
    ALLOC --> USE
    USE --> RESTORE
    
    subgraph "Generated Code Structure"
        STACK_VAR["local_13 = global$3"]
        STACK_GROW["global$3 = global$3 + 32"]
        STACK_CHECK["if (global$3 >= global$4)"]
        OVERFLOW_CALL["import$7(32)"]
    end
```

Sources: [test/disasm/emcc.c:123-135](), [test/disasm/emcc.c:224-229]()

### Import and Export Handling

The test cases demonstrate wasmdec's systematic handling of module boundaries:

- **Import processing**: Environment functions like `_printf` become `extern` declarations [test/disasm/emcc.c:80-82]()
- **Export metadata**: Function export information preserved in comments [test/disasm/emcc.c:294-312]()
- **Global import resolution**: Imported globals become `extern` variables [test/disasm/emcc.c:34-70]()

## Build and Execution Patterns

### Multi-Target Build Strategy

```mermaid
graph TB
    subgraph "Source Management"
        SHARED_SRC["Shared C sources<br/>main.c"]
        EMCC_MAKE["test/emcc/Makefile<br/>WASM target"]
        ASMJS_MAKE["test/asmjs/Makefile<br/>Asm.js target"]
    end
    
    subgraph "Output Validation"
        WASM_VALIDATE["WASM binary validation"]
        WAST_VALIDATE["WAST text validation"]
        ASMJS_VALIDATE["Asm.js validation"]
        DECOMP_VALIDATE["Decompilation validation"]
    end
    
    SHARED_SRC --> EMCC_MAKE
    SHARED_SRC --> ASMJS_MAKE
    
    EMCC_MAKE --> WASM_VALIDATE
    EMCC_MAKE --> WAST_VALIDATE
    ASMJS_MAKE --> ASMJS_VALIDATE
    
    WASM_VALIDATE --> DECOMP_VALIDATE
    WAST_VALIDATE --> DECOMP_VALIDATE
    ASMJS_VALIDATE --> DECOMP_VALIDATE
```

### Test Execution Workflow

The test cases support both individual validation and comprehensive testing:

1. **Individual format testing**: Each directory can be built and tested independently
2. **Cross-format validation**: Same logical program compiled through different toolchains
3. **Regression testing**: Decompiled output compared against expected results
4. **Feature coverage**: Each test case exercises specific decompilation capabilities

Sources: [test/emcc/Makefile:6-9](), [test/asmjs/Makefile:1-2]()