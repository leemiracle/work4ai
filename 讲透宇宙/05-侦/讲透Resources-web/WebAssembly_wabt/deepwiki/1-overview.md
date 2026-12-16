<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/wabt · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [include/wabt/opcode.def](include/wabt/opcode.def)
- [src/apply-names.cc](src/apply-names.cc)
- [src/binary-reader-ir.cc](src/binary-reader-ir.cc)
- [src/binary-reader-logging.cc](src/binary-reader-logging.cc)
- [src/binary-reader-objdump.cc](src/binary-reader-objdump.cc)
- [src/binary-reader.cc](src/binary-reader.cc)
- [src/binary-writer-spec.cc](src/binary-writer-spec.cc)
- [src/binary-writer.cc](src/binary-writer.cc)
- [src/c-writer.cc](src/c-writer.cc)
- [src/common.cc](src/common.cc)
- [src/generate-names.cc](src/generate-names.cc)
- [src/interp/binary-reader-interp.cc](src/interp/binary-reader-interp.cc)
- [src/interp/interp.cc](src/interp/interp.cc)
- [src/interp/istream.cc](src/interp/istream.cc)
- [src/ir.cc](src/ir.cc)
- [src/lexer-keywords.txt](src/lexer-keywords.txt)
- [src/prebuilt/lexer-keywords.cc](src/prebuilt/lexer-keywords.cc)
- [src/prebuilt/wasm2c_source_declarations.cc](src/prebuilt/wasm2c_source_declarations.cc)
- [src/resolve-names.cc](src/resolve-names.cc)
- [src/shared-validator.cc](src/shared-validator.cc)
- [src/template/wasm2c.declarations.c](src/template/wasm2c.declarations.c)
- [src/test-interp.cc](src/test-interp.cc)
- [src/tools/spectest-interp.cc](src/tools/spectest-interp.cc)
- [src/tools/wasm-interp.cc](src/tools/wasm-interp.cc)
- [src/tools/wasm2c.cc](src/tools/wasm2c.cc)
- [src/type-checker.cc](src/type-checker.cc)
- [src/validator.cc](src/validator.cc)
- [src/wast-parser.cc](src/wast-parser.cc)
- [src/wat-writer.cc](src/wat-writer.cc)
- [test/run-spec-wasm2c.py](test/run-spec-wasm2c.py)
- [test/spec-wasm2c-prefix.c](test/spec-wasm2c-prefix.c)
- [test/spec/obsolete-keywords.txt](test/spec/obsolete-keywords.txt)
- [test/wasm2c/add.txt](test/wasm2c/add.txt)
- [test/wasm2c/check-imports.txt](test/wasm2c/check-imports.txt)
- [test/wasm2c/export-names.txt](test/wasm2c/export-names.txt)
- [test/wasm2c/hello.txt](test/wasm2c/hello.txt)
- [test/wasm2c/minimal.txt](test/wasm2c/minimal.txt)
- [test/wasm2c/tail-calls.txt](test/wasm2c/tail-calls.txt)
- [wasm2c/README.md](wasm2c/README.md)
- [wasm2c/examples/fac/fac.c](wasm2c/examples/fac/fac.c)
- [wasm2c/examples/fac/fac.h](wasm2c/examples/fac/fac.h)
- [wasm2c/examples/fac/main.c](wasm2c/examples/fac/main.c)
- [wasm2c/examples/rot13/main.c](wasm2c/examples/rot13/main.c)
- [wasm2c/wasm-rt-impl.c](wasm2c/wasm-rt-impl.c)
- [wasm2c/wasm-rt-impl.h](wasm2c/wasm-rt-impl.h)
- [wasm2c/wasm-rt.h](wasm2c/wasm-rt.h)

</details>



The WebAssembly Binary Toolkit (WABT) is a suite of command-line tools and libraries for manipulating, analyzing, and converting WebAssembly files. WABT provides comprehensive capabilities for working with WebAssembly binary format (`.wasm`) and text format (`.wat`), including validation, transformation, interpretation, and code generation. This overview introduces the toolkit's architecture, key components, and how they fit together.

WABT is designed for toolchain developers, browsers, and other systems that need to process WebAssembly files. Unlike other tools such as the WebAssembly spec interpreter (which focuses on specification conformance) or Binaryen (which emphasizes optimization), WABT aims for full fidelity and compliance with the WebAssembly specification with a focus on practical utility.

For detailed information about building and using specific command-line tools, see [Command-Line Tools](#3). For an explanation of the interpreter system, refer to [Interpreter System](#2.2).

## High-Level Architecture

WABT features several interconnected systems that work together to process WebAssembly modules.

```mermaid
graph TD
    CorePipeline["BinaryReader/BinaryWriter Pipeline"]
    BuildSystem["CMake/Makefile Build System"]
    Wasm2c["wasm2c Converter System"]
    Interpreter["WABT Interpreter"]
    TextProcessing["Text Format Processing"]
    
    Decompiler["wasm-decompile System"]
    BinaryValidation["Wasm Binary Validation"]
    LinkingSystem["Linking and Relocations"]
    
    BuildSystem --> CorePipeline
    BuildSystem --> Wasm2c
    BuildSystem --> Interpreter
    BuildSystem --> TextProcessing
    BuildSystem --> Decompiler
    
    CorePipeline --> BinaryValidation
    CorePipeline --> TextProcessing
    CorePipeline --> LinkingSystem
    
    Interpreter --> |"uses"| CorePipeline
    Wasm2c --> |"uses"| CorePipeline
    Decompiler --> |"uses"| CorePipeline
```

The central component is the **Binary Processing Pipeline**, which handles conversion between binary and intermediate representations of WebAssembly modules. The **Build System** manages compilation of all components. The **Interpreter System** provides runtime execution capabilities, while specialized converters like **wasm2c** and **wasm-decompile** transform WebAssembly into different output formats.

Sources: [CMakeLists.txt:1-879](), [README.md:1-379]()

## Core Binary Processing Pipeline

The heart of WABT is the binary processing pipeline, which transforms WebAssembly modules between different representations.

```mermaid
flowchart TD
    A[".wasm Binary File"] -->|"BinaryReader"| B["IR Module"]
    C[".wat Text"] -->|"WastParser"| B
    B -->|"Validator"| D{"Valid?"}
    D -->|"No"| E["Error"]
    D -->|"Yes"| F["Processed IR"]
    F -->|"BinaryWriter"| G[".wasm Output"]
    F -->|"WatWriter"| H[".wat Output"]
    F -->|"BinaryReaderObjdump"| I["Disassembly"]
    F -->|"Decompiler"| J["Decompiled C-like Code"]
    F -->|"CWriter"| K["C Code"]
    
    subgraph "IR Processing"
        M["ResolveName"] --> N["ApplyNames"] --> O["GenerateNames"]
    end
    
    B --- "IR Processing" --> F
```

The pipeline follows these steps:
1. **Input Processing**: Binary files (`.wasm`) are processed by `BinaryReader` or text files (`.wat`) are processed by `WastParser` to create an internal IR (Intermediate Representation) Module.
2. **Validation**: The module is validated to ensure it follows WebAssembly specifications.
3. **IR Processing**: Name resolution and generation is performed on the IR.
4. **Output Generation**: The processed IR is converted to the desired output format using appropriate writers:
   - `BinaryWriter` for binary output (`.wasm`)
   - `WatWriter` for text output (`.wat`)
   - `CWriter` for C code (used by wasm2c)
   - `BinaryReaderObjdump` for disassembly
   - `Decompiler` for C-like decompiled code

Sources: [src/binary-reader.cc:1-390](), [src/binary-writer.cc:1-150](), [src/wat-writer.cc:1-150](), [src/c-writer.cc:1-547](), [src/validator.cc:1-100]()

## Command-Line Tools

WABT provides several command-line tools built on top of the core library components:

```mermaid
graph TD
    subgraph "Format Conversion Tools"
        wat2wasm["wat2wasm (Text → Binary)"]
        wasm2wat["wasm2wat (Binary → Text)"]
        wasm2c["wasm2c (Binary → C)"]
        wasm_decompile["wasm-decompile (Binary → C-like)"]
    end
    
    subgraph "Analysis Tools"
        wasm_objdump["wasm-objdump (Disassembler)"]
        wasm_validate["wasm-validate (Validator)"]
        wasm_stats["wasm-stats (Statistics)"]
    end
    
    subgraph "Execution Tools"
        wasm_interp["wasm-interp (Interpreter)"]
        spectest_interp["spectest-interp (Test Runner)"]
    end
    
    subgraph "Core Library Components"
        BinaryReader["BinaryReader"]
        BinaryWriter["BinaryWriter"]
        WatWriter["WatWriter"]
        CWriter["CWriter"]
        Interpreter["Interpreter"]
        WastParser["WastParser"]
        BinaryReaderObjdump["BinaryReaderObjdump"]
        Validator["Validator"]
    end
    
    wat2wasm --> WastParser
    wat2wasm --> BinaryWriter
    
    wasm2wat --> BinaryReader
    wasm2wat --> WatWriter
    
    wasm_objdump --> BinaryReader
    wasm_objdump --> BinaryReaderObjdump
    
    wasm_validate --> BinaryReader
    wasm_validate --> Validator
    
    wasm_interp --> BinaryReader
    wasm_interp --> Interpreter
    
    spectest_interp --> Interpreter
    
    wasm2c --> BinaryReader
    wasm2c --> CWriter
```

Each tool serves a specific purpose:
- **wat2wasm**: Converts text format to binary format
- **wasm2wat**: Converts binary format to text format
- **wasm-objdump**: Displays information about a WebAssembly binary
- **wasm-interp**: Executes WebAssembly modules using the interpreter
- **wasm2c**: Converts WebAssembly to C source code
- **wasm-decompile**: Converts WebAssembly to readable C-like syntax
- **wasm-validate**: Validates WebAssembly binary format
- **spectest-interp**: Runs the WebAssembly spec test suite

Sources: [CMakeLists.txt:537-643](), [README.md:5-19](), [src/tools/wasm-interp.cc:1-50](), [src/tools/spectest-interp.cc:1-50]()

## Interpreter System Architecture

The WABT interpreter executes WebAssembly modules in a controlled environment:

```mermaid
graph TD
    subgraph "Store (Memory Management)"
        Objects["Objects (Module, Instance, Func, Table, Memory, Global, Tag)"]
        GC["Garbage Collector"]
    end
    
    subgraph "Execution Environment"
        Thread["Thread"]
        ValueStack["Value Stack"]
        CallStack["Call Stack"]
        ExceptionHandling["Exception Handling"]
        Istream["Instruction Stream"]
    end
    
    subgraph "Module Loading"
        BinaryReader["BinaryReaderInterp"]
        ModuleDesc["ModuleDesc"]
    end
    
    subgraph "WASI Integration"
        WasiBindImports["WasiBindImports"]
        WasiRunStart["WasiRunStart"]
        UVWASI["uvwasi Library"]
    end
    
    BinaryReader --> ModuleDesc
    ModuleDesc --> Objects
    
    Thread --> Store
    Thread --> ValueStack
    Thread --> CallStack
    Thread --> ExceptionHandling
    Thread --> Istream
    
    Store --> Objects
    Store --> GC
    
    WasiBindImports --> Store
    WasiRunStart --> Thread
    UVWASI --> WasiBindImports
```

The interpreter consists of several key components:
- **Store**: Manages all runtime objects like modules, instances, functions, tables, and memory
- **Thread**: Executes instructions using the value stack and call stack
- **Module Loading**: Reads WebAssembly binaries into an executable format
- **WASI Integration**: Provides system interface capabilities for WebAssembly modules

WASI (WebAssembly System Interface) support allows WebAssembly modules to interact with the host system in a controlled manner, such as file system access and environment variables.

Sources: [src/interp/interp.cc:1-100](), [src/interp/binary-reader-interp.cc:1-100](), [wasm2c/wasm-rt-impl.c:1-100]()

## Runtime Support for Generated Code

For tools like wasm2c that generate native code, WABT provides runtime libraries that implement the necessary WebAssembly semantics:

```mermaid
graph TD
    subgraph "wasm2c Runtime"
        wasm_rt_impl["wasm-rt-impl.c (Runtime Implementation)"]
        wasm_rt_h["wasm-rt.h (Runtime Header)"]
        wasm_rt_exceptions["wasm-rt-exceptions.h (Exception Support)"]
    end
    
    subgraph "Generated Code"
        module_c["module.c (Generated Module)"]
        module_h["module.h (Generated Header)"]
    end
    
    subgraph "Host Application"
        main_c["main.c (User Application)"]
    end
    
    wasm2c["wasm2c Tool"] --> module_c
    wasm2c --> module_h
    
    module_c --> wasm_rt_h
    module_h --> wasm_rt_h
    wasm_rt_h --> wasm_rt_impl
    wasm_rt_h --> wasm_rt_exceptions
    
    main_c --> module_h
```

The runtime components provide:
- Memory management and bounds checking
- Stack manipulation
- Exception handling
- Type conversions with WebAssembly semantics
- Support for WASM-specific operations

Sources: [wasm2c/wasm-rt.h:1-136](), [wasm2c/wasm-rt-impl.c:1-100](), [wasm2c/README.md:1-50]()

## Build System

WABT uses CMake as its build system, supporting multiple platforms and configurations:

```mermaid
graph TD
    subgraph "Build System"
        CMake["CMake Configuration"]
        Ninja["Ninja/Make Build"]
        CMakeLists["CMakeLists.txt"]
    end
    
    subgraph "Build Types"
        Debug["Debug Build"]
        Release["Release Build"]
        Sanitizers["Sanitizer Builds (ASAN, MSAN, etc.)"]
    end
    
    subgraph "Platforms"
        Linux["Linux"]
        macOS["macOS"]
        Windows["Windows"]
        Emscripten["Emscripten (JavaScript)"]
    end
    
    CMakeLists --> CMake
    CMake --> Ninja
    Ninja --> |"generates"| Executables["Executables and Libraries"]
    
    CMake --> Debug
    CMake --> Release
    CMake --> Sanitizers
    
    Debug --> Linux
    Debug --> macOS
    Debug --> Windows
    Debug --> Emscripten
    
    Release --> Linux
    Release --> macOS
    Release --> Windows
    Release --> Emscripten
```

The build system supports:
- Multiple compilers (GCC, Clang, MSVC)
- Debug and release configurations
- Sanitizer builds for detecting memory and undefined behavior issues
- Cross-platform builds including Emscripten for WebAssembly/JavaScript output

Sources: [CMakeLists.txt:1-100](), [Makefile:1-100](), [.github/workflows/build.yml:1-100]()

## WebAssembly Features Support

WABT supports a wide range of WebAssembly proposals beyond the core specification, controlled through feature flags:

| Feature | Flag | Default | Description |
|---------|------|---------|-------------|
| Exception handling | `--enable-exceptions` | Off | Try/catch blocks and exception handling |
| Mutable globals | `--disable-mutable-globals` | On | Globals that can be modified at runtime |
| SIMD | `--disable-simd` | On | 128-bit vector operations |
| Threads | `--enable-threads` | Off | Threading and atomic operations |
| Multi-value | `--disable-multi-value` | On | Multiple return values |
| Reference types | `--disable-reference-types` | On | GC and reference type extensions |
| Memory64 | `--enable-memory64` | Off | 64-bit memory addressing |
| Multi-memory | `--enable-multi-memory` | Off | Multiple memory instances |

Each feature can be toggled using command-line flags in the various WABT tools.

Sources: [README.md:38-82](), [CMakeLists.txt:60-76]()

## Testing Infrastructure

WABT includes a comprehensive testing system to ensure correctness:

```mermaid
graph TD
    subgraph "Test Framework"
        TestRunner["test/run-tests.py"]
        SpecTestRunner["spectest-interp"]
        Wasm2cTests["test/run-spec-wasm2c.py"]
    end
    
    subgraph "Test Sources"
        UnitTests["Unit Tests"]
        SpecTests["WebAssembly Spec Tests"]
        WastTests["WAST Test Files"]
        BinaryTests["Binary Test Files"]
    end
    
    TestRunner --> UnitTests
    TestRunner --> WastTests
    TestRunner --> BinaryTests
    
    SpecTestRunner --> SpecTests
    
    Wasm2cTests --> SpecTests
```

The testing infrastructure includes:
- Unit tests for individual components
- Integration tests for tool pipelines
- Official WebAssembly spec test suite
- Specialized tests for wasm2c and other tools

This ensures WABT maintains compatibility with the WebAssembly specification while handling edge cases correctly.

Sources: [CMakeLists.txt:730-753](), [test/run-tests.py](), [test/run-spec-wasm2c.py:1-100]()

## Conclusion

The WebAssembly Binary Toolkit provides a comprehensive set of tools and libraries for working with WebAssembly modules. Its modular design allows for flexibility in how WebAssembly content is processed, validated, and transformed. The central binary processing pipeline forms the backbone of the system, with specialized components handling different aspects of WebAssembly manipulation.

Whether you need to convert between text and binary formats, validate modules, execute WebAssembly code, or generate C code from WebAssembly, WABT provides the necessary tools with a focus on specification compliance and correctness.

Sources: [README.md:1-30](), [CMakeLists.txt:1-50]()

---

