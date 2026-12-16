<!-- source: DeepWiki mcp.deepwiki.com · repo wwwg/wasmdec · page 5 User Interfaces · fetched 2026-11-16 -->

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

