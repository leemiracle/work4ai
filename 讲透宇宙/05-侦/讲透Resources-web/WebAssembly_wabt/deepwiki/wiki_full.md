# Page: Overview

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

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/wabt/binary.h](include/wabt/binary.h)
- [include/wabt/opcode.def](include/wabt/opcode.def)
- [src/apply-names.cc](src/apply-names.cc)
- [src/binary-reader-ir.cc](src/binary-reader-ir.cc)
- [src/binary-reader-logging.cc](src/binary-reader-logging.cc)
- [src/binary-reader-objdump.cc](src/binary-reader-objdump.cc)
- [src/binary-reader.cc](src/binary-reader.cc)
- [src/binary-writer-spec.cc](src/binary-writer-spec.cc)
- [src/binary-writer.cc](src/binary-writer.cc)
- [src/common.cc](src/common.cc)
- [src/generate-names.cc](src/generate-names.cc)
- [src/interp/binary-reader-interp.cc](src/interp/binary-reader-interp.cc)
- [src/interp/interp.cc](src/interp/interp.cc)
- [src/interp/istream.cc](src/interp/istream.cc)
- [src/ir.cc](src/ir.cc)
- [src/lexer-keywords.txt](src/lexer-keywords.txt)
- [src/opcode.cc](src/opcode.cc)
- [src/prebuilt/lexer-keywords.cc](src/prebuilt/lexer-keywords.cc)
- [src/resolve-names.cc](src/resolve-names.cc)
- [src/shared-validator.cc](src/shared-validator.cc)
- [src/test-interp.cc](src/test-interp.cc)
- [src/tools/spectest-interp.cc](src/tools/spectest-interp.cc)
- [src/type-checker.cc](src/type-checker.cc)
- [src/validator.cc](src/validator.cc)
- [src/wast-lexer.cc](src/wast-lexer.cc)
- [src/wast-parser.cc](src/wast-parser.cc)
- [src/wat-writer.cc](src/wat-writer.cc)
- [test/binary/unrecognized-layer.txt](test/binary/unrecognized-layer.txt)
- [test/binary/unsupported-component.txt](test/binary/unsupported-component.txt)
- [test/interp/simd-binary.txt](test/interp/simd-binary.txt)
- [test/interp/simd-compare.txt](test/interp/simd-compare.txt)
- [test/interp/simd-load-store.txt](test/interp/simd-load-store.txt)
- [test/interp/simd-unary.txt](test/interp/simd-unary.txt)
- [test/spec/binary-leb128.txt](test/spec/binary-leb128.txt)
- [test/spec/binary.txt](test/spec/binary.txt)
- [test/spec/data.txt](test/spec/data.txt)
- [test/spec/elem.txt](test/spec/elem.txt)
- [test/spec/exception-handling/binary.txt](test/spec/exception-handling/binary.txt)
- [test/spec/extended-const/data.txt](test/spec/extended-const/data.txt)
- [test/spec/extended-const/elem.txt](test/spec/extended-const/elem.txt)
- [test/spec/extended-const/global.txt](test/spec/extended-const/global.txt)
- [test/spec/global.txt](test/spec/global.txt)
- [test/spec/memory64/binary.txt](test/spec/memory64/binary.txt)
- [test/spec/multi-memory/binary.txt](test/spec/multi-memory/binary.txt)
- [test/spec/multi-memory/data.txt](test/spec/multi-memory/data.txt)
- [test/spec/obsolete-keywords.txt](test/spec/obsolete-keywords.txt)
- [test/spec/relaxed-simd/relaxed_laneselect.txt](test/spec/relaxed-simd/relaxed_laneselect.txt)
- [test/spec/unreached-valid.txt](test/spec/unreached-valid.txt)
- [test/wasm2c/spec/elem.txt](test/wasm2c/spec/elem.txt)
- [test/wasm2c/spec/extended-const/elem.txt](test/wasm2c/spec/extended-const/elem.txt)

</details>



This document describes the high-level architecture of the WebAssembly Binary Toolkit (WABT) and how its major components interact. It focuses on the core systems that form the foundation of the toolkit's functionality for processing WebAssembly modules. For more specific information about individual components like the Binary Processing Pipeline or Text Format Processing, see their dedicated pages ([Binary Processing Pipeline](#2.1), [Text Format Processing](#2.4)).

## Overview

The WebAssembly Binary Toolkit (WABT) is designed around a central module representation with various systems for reading, writing, transforming, and executing WebAssembly content. The core architecture follows a pipeline pattern where WebAssembly content flows through different processing stages.

```mermaid
flowchart TB
    subgraph "Input Formats"
        wasm["Binary (.wasm)"]
        wat["Text (.wat)"]
        wast["Test Script (.wast)"]
    end

    subgraph "Core Pipeline"
        IR["Intermediate Representation (IR)"]
        Validation["Validation System"]
    end

    subgraph "Output/Processing"
        BinaryOut["Binary Output"]
        TextOut["Text Output"]
        COut["C Code Output"]
        Decompiler["Decompiled Output"]
        Interpreter["Interpreter"]
    end

    wasm --> BinaryReader
    wat --> WastParser
    wast --> WastParser

    BinaryReader --> IR
    WastParser --> IR
    
    IR --> Validation
    Validation --> IR

    IR --> BinaryWriter --> BinaryOut
    IR --> WatWriter --> TextOut
    IR --> CWriter --> COut
    IR --> Decompiler
    IR --> Interpreter

    class IR,Validation,BinaryReader,WastParser,BinaryWriter,WatWriter primary
```

Sources: [src/binary-reader.cc:1-100](src/binary-reader.cc:1-100), [src/binary-reader-ir.cc:1-100](src/binary-reader-ir.cc:1-100), [src/binary-writer.cc:1-100](src/binary-writer.cc:1-100), [src/wat-writer.cc:1-100](src/wat-writer.cc:1-100), [src/validator.cc:1-100](src/validator.cc:1-100)

## Core Components

### Intermediate Representation (IR)

The IR is the central data structure in WABT, representing WebAssembly modules in memory. All operations ultimately work with or produce this representation.

```mermaid
classDiagram
    Module --> "0..*" ModuleField
    Module --> "0..*" Func
    Module --> "0..*" Global
    Module --> "0..*" Memory
    Module --> "0..*" Table
    Module --> "0..*" Tag
    Module --> "0..*" Import
    Module --> "0..*" Export
    
    Func --> "1" FuncDeclaration
    Func --> "0..*" ExprList
    
    ExprList --> "0..*" Expr
    
    class Module {
        +std::vector<ModuleField> fields
        +std::vector<Func*> funcs
        +std::vector<Global*> globals
        +std::vector<Import*> imports
        +std::vector<Export*> exports
        +etc...
    }
    
    class Expr {
        +ExprType type
        +Location loc
    }
    
    class Func {
        +std::string name
        +FuncDeclaration decl
        +TypeVector local_types
        +BindingHash bindings
        +ExprList exprs
    }
```

Sources: [src/ir.cc:98-160](src/ir.cc:98-160)

### Binary Reading and Writing

The binary processing system is responsible for reading WebAssembly binary modules (.wasm files) and producing the IR, or taking an IR and producing a binary module.

```mermaid
flowchart LR
    subgraph "Binary Reading"
        BinaryReader["BinaryReader"]
        BinaryReaderIR["BinaryReaderIR"]
        BinaryReaderLogging["BinaryReaderLogging"]
        BinaryReaderObjdump["BinaryReaderObjdump"]
    end

    subgraph "Binary Writing"
        BinaryWriter["BinaryWriter"]
    end

    WasmBinary[".wasm Binary"] --> BinaryReader
    BinaryReader --> BinaryReaderIR
    BinaryReaderIR --> IR["IR (Module)"]
    
    BinaryReader -.-> BinaryReaderLogging
    BinaryReader -.-> BinaryReaderObjdump
    
    IR --> BinaryWriter
    BinaryWriter --> OutputWasm[".wasm Output"]
    
    class BinaryReader,BinaryReaderIR,BinaryWriter primary
```

The `BinaryReader` uses a delegation pattern, where different implementations of `BinaryReaderDelegate` handle various aspects of processing:

- `BinaryReaderIR`: Constructs an IR from the binary
- `BinaryReaderLogging`: Logs read operations
- `BinaryReaderObjdump`: Creates objdump-style output

Sources: [src/binary-reader.cc:69-100](src/binary-reader.cc:69-100), [src/binary-reader-ir.cc:93-150](src/binary-reader-ir.cc:93-150), [src/binary-writer.cc:383-467](src/binary-writer.cc:383-467)

### Text Format Processing

The text format processing system converts between WebAssembly text format (.wat files) and the IR.

```mermaid
flowchart LR
    subgraph "Text Reading"
        WastLexer["WastLexer"]
        WastParser["WastParser"]
    end

    subgraph "Text Writing"
        WatWriter["WatWriter"]
    end

    WatText[".wat Text"] --> WastLexer
    WastLexer --> WastParser
    WastParser --> IR["IR (Module)"]
    
    IR --> WatWriter
    WatWriter --> OutputWat[".wat Output"]
    
    class WastLexer,WastParser,WatWriter primary
```

- `WastLexer`: Tokenizes the input text
- `WastParser`: Parses tokens into the IR
- `WatWriter`: Converts IR back to text format

Sources: [src/wast-lexer.cc:43-66](src/wast-lexer.cc:43-66), [src/wast-parser.cc:547-566](src/wast-parser.cc:547-566), [src/wat-writer.cc:92-202](src/wat-writer.cc:92-202)

### Validation System

The validation system ensures that WebAssembly modules follow the WebAssembly specification.

```mermaid
flowchart TB
    subgraph "Validation Components"
        Validator["Validator"]
        SharedValidator["SharedValidator"]
        TypeChecker["TypeChecker"]
    end

    IR["IR (Module)"] --> Validator
    Validator --> SharedValidator
    Validator --> TypeChecker
    
    SharedValidator --> ValidResult{"Valid?"}
    TypeChecker --> ValidResult
    
    ValidResult -->|"Yes"| ValidModule["Valid Module"]
    ValidResult -->|"No"| ValidationErrors["Validation Errors"]
    
    class Validator,SharedValidator,TypeChecker primary
```

- `Validator`: Main validation entry point
- `SharedValidator`: Core validation logic shared between validation contexts
- `TypeChecker`: Handles type checking for instructions

Sources: [src/validator.cc:90-179](src/validator.cc:90-179), [src/shared-validator.cc:1-100](src/shared-validator.cc:1-100), [src/type-checker.cc:51-180](src/type-checker.cc:51-180)

### Interpreter

The interpreter executes WebAssembly modules directly.

```mermaid
flowchart TB
    subgraph "Interpreter Components"
        Thread["Thread"]
        Store["Store"]
        Instance["Instance"]
        Memory["Memory"]
        Table["Table"]
        Func["Func"]
        Value["Value Stack"]
    end

    IR["IR (Module)"] --> BinaryReaderInterp["BinaryReaderInterp"]
    BinaryReaderInterp --> ModuleDesc["ModuleDesc"]
    
    ModuleDesc --> Store
    Store --> Instance
    
    Instance --> Thread
    Thread --> Value
    Thread --> ExecutionResult["Execution Result"]
    
    Instance --> Memory
    Instance --> Table
    Instance --> Func
    
    class Thread,Store,Instance primary
```

- `Store`: Contains all runtime objects
- `Thread`: Executes instructions
- `Instance`: Instantiated module with its own memory, tables, and functions

Sources: [src/interp/interp.cc:218-266](src/interp/interp.cc:218-266), [src/interp/binary-reader-interp.cc:74-179](src/interp/binary-reader-interp.cc:74-179)

## Data Flow

The following diagram illustrates how data flows through the core systems:

```mermaid
flowchart TD
    Input["Input (.wasm/.wat)"] --> Reader["Reader (Binary/Text)"]
    Reader --> IR["IR (Module)"]
    
    IR --> NameResolution["Name Resolution"]
    NameResolution --> IR2["IR (with resolved names)"]
    
    IR2 --> Validator
    Validator -->|"Valid"| ValidIR["Valid IR"]
    Validator -->|"Invalid"| Error["Error"]
    
    ValidIR --> Writer["Writer (Binary/Text/C)"]
    Writer --> Output["Output (.wasm/.wat/.c)"]
    
    ValidIR --> Interpreter["Interpreter"]
    Interpreter --> Result["Execution Result"]
    
    subgraph "Name Resolution Pipeline"
        ResolveName["ResolveName"]
        ApplyNames["ApplyNames"]
        GenerateNames["GenerateNames"]
        
        ResolveName --> ApplyNames
        ApplyNames --> GenerateNames
    end
    
    NameResolution --- "Name Resolution Pipeline"
    
    class IR,Validator,Reader,Writer primary
```

The main data flow in WABT is:
1. Input is read via `BinaryReader` or `WastParser`
2. An IR is constructed
3. Names are resolved using `ResolveName`, `ApplyNames`, and `GenerateNames`
4. The IR is validated using the `Validator`
5. The valid IR can be written out or executed

Sources: [src/binary-reader.cc:719-716](src/binary-reader.cc:719-716), [src/resolve-names.cc:1-20](src/resolve-names.cc:1-20), [src/apply-names.cc:1-10](src/apply-names.cc:1-10), [src/generate-names.cc:1-10](src/generate-names.cc:1-10), [src/validator.cc:90-110](src/validator.cc:90-110)

## Command Line Tools Interface

The core architecture provides the foundation for various command-line tools:

| Tool | Purpose | Primary Components Used |
|------|---------|------------------------|
| `wat2wasm` | Convert text to binary | WastLexer, WastParser, BinaryWriter |
| `wasm2wat` | Convert binary to text | BinaryReader, BinaryReaderIR, WatWriter |
| `wasm-objdump` | Display info about binary | BinaryReader, BinaryReaderObjdump |
| `wasm-interp` | Execute a binary | BinaryReader, BinaryReaderInterp, Interpreter |
| `wasm2c` | Convert binary to C | BinaryReader, BinaryReaderIR, CWriter |
| `wasm-decompile` | Decompile binary to pseudocode | BinaryReader, BinaryReaderIR, Decompiler |

Sources: [src/tools/spectest-interp.cc:62-99](src/tools/spectest-interp.cc:62-99)

## Error Handling

WABT uses a consistent error handling approach across all core components:

```mermaid
flowchart LR
    subgraph "Error Handling"
        Result["Result (Ok/Error)"]
        Errors["Errors Collection"]
        Location["Location Tracking"]
    end
    
    Component["System Component"] --> Result
    Result -->|"Error"| Errors
    
    Error["Error Creation"] --> Location
    Error --> Errors
    
    class Result,Errors,Location primary
```

- Most functions return a `Result` enum (Ok/Error)
- Errors are collected in an `Errors` vector
- Errors include location information for better reporting

Sources: [src/binary-reader.cc:233-249](src/binary-reader.cc:233-249), [src/binary-reader-ir.cc:415-419](src/binary-reader-ir.cc:415-419), [src/validator.cc:186-199](src/validator.cc:186-199)

## Summary

The WABT core architecture is organized around a central Intermediate Representation (IR) that represents WebAssembly modules. The key systems interact with this IR through well-defined interfaces:

1. Reading systems (`BinaryReader`, `WastParser`) create the IR from input
2. Name resolution systems (`ResolveName`, `ApplyNames`, `GenerateNames`) process names in the IR
3. The validation system ensures the IR is valid
4. Writing systems (`BinaryWriter`, `WatWriter`) output the IR in various formats
5. The interpreter executes the IR directly

This architecture enables a wide range of WebAssembly processing tools while sharing core functionality for reading, writing, validating, and executing WebAssembly modules.

Sources: [src/binary-reader.cc](src/binary-reader.cc), [src/binary-writer.cc](src/binary-writer.cc), [src/validator.cc](src/validator.cc), [src/wast-parser.cc](src/wast-parser.cc), [src/interp/interp.cc](src/interp/interp.cc)

---

# Page: Binary Processing Pipeline

# Binary Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/wabt/binary.h](include/wabt/binary.h)
- [include/wabt/common.h](include/wabt/common.h)
- [include/wabt/interp/interp-inl.h](include/wabt/interp/interp-inl.h)
- [src/apply-names.cc](src/apply-names.cc)
- [src/binary-reader-ir.cc](src/binary-reader-ir.cc)
- [src/binary-reader-logging.cc](src/binary-reader-logging.cc)
- [src/binary-reader-objdump.cc](src/binary-reader-objdump.cc)
- [src/binary-reader.cc](src/binary-reader.cc)
- [src/binary-writer.cc](src/binary-writer.cc)
- [src/binary.cc](src/binary.cc)
- [src/common.cc](src/common.cc)
- [src/generate-names.cc](src/generate-names.cc)
- [src/ir.cc](src/ir.cc)
- [src/resolve-names.cc](src/resolve-names.cc)
- [src/validator.cc](src/validator.cc)
- [src/wast-parser.cc](src/wast-parser.cc)
- [src/wat-writer.cc](src/wat-writer.cc)
- [test/binary/linking-section.txt](test/binary/linking-section.txt)
- [test/binary/relocs.txt](test/binary/relocs.txt)
- [test/binary/unrecognized-layer.txt](test/binary/unrecognized-layer.txt)
- [test/binary/unsupported-component.txt](test/binary/unsupported-component.txt)
- [test/dump/extended-names.txt](test/dump/extended-names.txt)
- [test/dump/relocations-all-features.txt](test/dump/relocations-all-features.txt)
- [test/dump/relocations-block-types.txt](test/dump/relocations-block-types.txt)
- [test/dump/relocations.txt](test/dump/relocations.txt)
- [test/dump/symbol-tables-all-features.txt](test/dump/symbol-tables-all-features.txt)
- [test/dump/symbol-tables.txt](test/dump/symbol-tables.txt)
- [test/spec/binary-leb128.txt](test/spec/binary-leb128.txt)
- [test/spec/binary.txt](test/spec/binary.txt)
- [test/spec/data.txt](test/spec/data.txt)
- [test/spec/elem.txt](test/spec/elem.txt)
- [test/spec/exception-handling/binary.txt](test/spec/exception-handling/binary.txt)
- [test/spec/extended-const/data.txt](test/spec/extended-const/data.txt)
- [test/spec/extended-const/elem.txt](test/spec/extended-const/elem.txt)
- [test/spec/extended-const/global.txt](test/spec/extended-const/global.txt)
- [test/spec/global.txt](test/spec/global.txt)
- [test/spec/memory64/binary.txt](test/spec/memory64/binary.txt)
- [test/spec/multi-memory/binary.txt](test/spec/multi-memory/binary.txt)
- [test/spec/multi-memory/data.txt](test/spec/multi-memory/data.txt)
- [test/spec/relaxed-simd/relaxed_laneselect.txt](test/spec/relaxed-simd/relaxed_laneselect.txt)
- [test/spec/unreached-valid.txt](test/spec/unreached-valid.txt)
- [test/wasm2c/spec/elem.txt](test/wasm2c/spec/elem.txt)
- [test/wasm2c/spec/extended-const/elem.txt](test/wasm2c/spec/extended-const/elem.txt)

</details>



The Binary Processing Pipeline is a core system in the WebAssembly Binary Toolkit (WABT) responsible for reading, processing, and writing WebAssembly binary (.wasm) files. This pipeline forms the foundation for most of WABT's tools, enabling them to read WebAssembly binaries, perform operations like validation and transformation, and write the results back to binary format.

For information about parsing and generating WebAssembly text format, see [Text Format Processing](#2.4). For details on the interpreter system, see [Interpreter System](#2.2).

## WebAssembly Binary Format Structure

To understand the pipeline, it's helpful to first understand the structure of a WebAssembly binary file:

```mermaid
graph TD
    subgraph "WebAssembly Binary Format"
    A["Magic Number (4 bytes: '\\0asm')"]
    B["Version (4 bytes: 0x1)"]
    C["Sections..."]
    end
    
    subgraph "Sections"
    D["Type Section (Function Types)"]
    E["Import Section (Imports)"]
    F["Function Section (Function Signatures)"]
    G["Table Section (Tables)"]
    H["Memory Section (Memories)"]
    I["Global Section (Globals)"]
    J["Export Section (Exports)"]
    K["Start Section (Start Function)"]
    L["Elem Section (Element Segments)"]
    M["Code Section (Function Bodies)"]
    N["Data Section (Data Segments)"]
    O["DataCount Section (Data Count)"]
    P["Tag Section (Tags)"]
    Q["Custom Sections (Custom Data)"]
    end
    
    A --> B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
    C --> N
    C --> O
    C --> P
    C --> Q
```

Sources:
- [src/binary-reader.cc:83-127](). Binary header structure and validation
- [include/wabt/binary.h:25-38](). Section code constants
- [src/binary-reader.cc:126-190](). Section handling

## Pipeline Architecture

The Binary Processing Pipeline consists of several key components:

```mermaid
graph TD
    A[".wasm Binary File"] -->|"ReadModule()"| B["BinaryReader"]
    B -->|"Callbacks"| C["BinaryReaderDelegate Interface"]
    C -->|"Implement"| D["BinaryReaderIR"]
    C -->|"Implement"| E["BinaryReaderObjdump"]
    D -->|"Build"| F["IR Module"]
    E -->|"Display"| G["Information"]
    F -->|"Process/Validate"| H["Processed IR"]
    H -->|"WriteModule()"| I["BinaryWriter"]
    I -->|"Output"| J[".wasm Binary File"]
```

The main components are:

1. **BinaryReader**: Reads and parses WebAssembly binary files
2. **BinaryReaderDelegate**: Interface for handling callbacks from BinaryReader
3. **BinaryReaderIR**: Builds an internal representation (IR) of the module
4. **BinaryReaderObjdump**: Displays information about the binary (used by wasm-objdump)
5. **IR Module**: Internal representation of a WebAssembly module
6. **BinaryWriter**: Writes IR modules back to WebAssembly binary format

Sources:
- [src/binary-reader.cc:73-218](). BinaryReader class definition
- [src/binary-reader-ir.cc:93-401](). BinaryReaderIR class definition
- [src/binary-reader-objdump.cc:39-86](). BinaryReaderObjdump class definition
- [src/binary-writer.cc:383-467](). BinaryWriter class definition

## Binary Reader

The BinaryReader class is responsible for parsing WebAssembly binary files. It processes the binary format section by section, calling appropriate callbacks in a BinaryReaderDelegate.

```mermaid
classDiagram
    class BinaryReader {
        +ReadModule(options): Result
        -ReadSections(options): Result
        -ReadTypeSection(size): Result
        -ReadImportSection(size): Result
        -ReadFunctionSection(size): Result
        -ReadTableSection(size): Result
        -ReadMemorySection(size): Result
        -ReadGlobalSection(size): Result
        -ReadExportSection(size): Result
        -ReadStartSection(size): Result
        -ReadElemSection(size): Result
        -ReadCodeSection(size): Result
        -ReadDataSection(size): Result
        -ReadDataCountSection(size): Result
        -ReadTagSection(size): Result
        -ReadCustomSection(size): Result
    }
    BinaryReader --> "delegate_" BinaryReaderDelegate
```

The reading process follows these steps:

1. The `ReadModule` method [src/binary-reader.cc:84]() reads the WebAssembly magic number and version
2. It then calls `ReadSections` [src/binary-reader.cc:190]() to process each section
3. For each section, it calls the appropriate section-specific method (e.g., `ReadTypeSection`, `ReadImportSection`)
4. Each section method calls the corresponding callbacks on the delegate

```mermaid
flowchart TD
    A["BinaryReader::ReadModule"] --> B["Read Magic and Version"]
    B --> C["BinaryReader::ReadSections"]
    C --> D["Read Section Code"]
    D -->|"Type"| E1["ReadTypeSection"]
    D -->|"Import"| E2["ReadImportSection"]
    D -->|"Function"| E3["ReadFunctionSection"]
    D -->|"Table"| E4["ReadTableSection"]
    D -->|"Memory"| E5["ReadMemorySection"]
    D -->|"Global"| E6["ReadGlobalSection"]
    D -->|"Export"| E7["ReadExportSection"]
    D -->|"Start"| E8["ReadStartSection"]
    D -->|"Elem"| E9["ReadElemSection"]
    D -->|"Code"| E10["ReadCodeSection"]
    D -->|"Data"| E11["ReadDataSection"]
    D -->|"DataCount"| E12["ReadDataCountSection"]
    D -->|"Tag"| E13["ReadTagSection"]
    D -->|"Custom"| E14["ReadCustomSection"]
    E1 --> F["Call BinaryReaderDelegate callbacks"]
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
    E6 --> F
    E7 --> F
    E8 --> F
    E9 --> F
    E10 --> F
    E11 --> F
    E12 --> F
    E13 --> F
    E14 --> F
```

Sources:
- [src/binary-reader.cc:220-596](). Basic type and structure reading functions
- [src/binary-reader.cc:597-1045](). Section reading functions
- [src/binary-reader.cc:1046-2286](). Expression reading functions

## Binary Reader Delegates

The BinaryReaderDelegate interface defines callbacks that are called during binary parsing. WABT provides two main implementations:

```mermaid
classDiagram
    class BinaryReaderDelegate {
        +OnModule(version): Result
        +OnType(index, params, results): Result
        +OnImport(index, kind, module, field): Result
        +OnFunction(index, sig_index): Result
        +OnTable(index, elem_type, limits): Result
        +OnMemory(index, limits): Result
        +OnGlobal(index, type, mutable): Result
        +OnExport(index, kind, item_index, name): Result
        +OnStart(func_index): Result
        +OnElemSegment(index, table_index, flags): Result
        +OnDataSegment(index, memory_index, flags): Result
        +OnTag(index, sig_index): Result
    }
    BinaryReaderDelegate <|-- BinaryReaderIR
    BinaryReaderDelegate <|-- BinaryReaderObjdump
```

1. **BinaryReaderIR**: Implements callbacks to build an IR of the module for manipulation
2. **BinaryReaderObjdump**: Implements callbacks to display information about the binary (disassembly)

The delegate pattern allows different processing of the same binary data without changing the reader itself.

Sources:
- [include/wabt/binary-reader.h:187-504](). BinaryReaderDelegate interface definition
- [src/binary-reader-ir.cc:100-401](). BinaryReaderIR implementation
- [src/binary-reader-objdump.cc:39-235](). BinaryReaderObjdump implementation

## Intermediate Representation (IR)

The Intermediate Representation is WABT's internal model of a WebAssembly module. It's a more convenient format for validation, transformation, and code generation.

```mermaid
classDiagram
    class Module {
        +types: std::vector<TypeEntry*>
        +imports: std::vector<Import*>
        +funcs: std::vector<Func*>
        +tables: std::vector<Table*>
        +memories: std::vector<Memory*>
        +globals: std::vector<Global*>
        +exports: std::vector<Export*>
        +starts: std::vector<Var>
        +elems: std::vector<ElemSegment*>
        +datas: std::vector<DataSegment*>
        +tags: std::vector<Tag*>
    }
    class Func {
        +decl: FuncDeclaration
        +locals: LocalTypes
        +bindings: BindingHash
        +exprs: ExprList
    }
    class Global {
        +type: Type
        +mutable_: bool
        +init_expr: ExprList
    }
    class Table {
        +elem_type: Type
        +limits: Limits
    }
    class Memory {
        +limits: Limits
    }
    class Tag {
        +decl: FuncDeclaration
    }
    Module --> "funcs" Func
    Module --> "globals" Global
    Module --> "tables" Table
    Module --> "memories" Memory
    Module --> "tags" Tag
```

After creating the IR, several transformations can be applied:

1. **Resolve Names** [src/resolve-names.cc](). Resolves symbolic names to numeric indices
2. **Validate** [src/validator.cc](). Ensures the module is valid according to WebAssembly rules
3. **Apply Names** [src/apply-names.cc](). Applies loaded names to unnamed elements
4. **Generate Names** [src/generate-names.cc](). Generates names for unnamed elements

Sources:
- [include/wabt/ir.h:121-1195](). IR structure definitions
- [src/ir.cc:98-324](). IR implementation
- [src/validator.cc:90-178](). Validator implementation

## Binary Writer

The BinaryWriter class writes an IR module back to WebAssembly binary format:

```mermaid
classDiagram
    class BinaryWriter {
        +WriteModule(): Result
        -WriteTypeSection(): Result
        -WriteImportSection(): Result
        -WriteFunctionSection(): Result
        -WriteTableSection(): Result
        -WriteMemorySection(): Result
        -WriteGlobalSection(): Result
        -WriteExportSection(): Result
        -WriteStartSection(): Result
        -WriteElemSection(): Result
        -WriteCodeSection(): Result
        -WriteDataSection(): Result
        -WriteDataCountSection(): Result
        -WriteTagSection(): Result
        -WriteRelocSection(): Result
    }
    BinaryWriter --> "module_" Module
```

The writing process:

1. The `WriteModule` method writes the WebAssembly magic number and version
2. For each section type, it checks if data exists in the IR and writes the section
3. When writing instructions, it translates the IR expression tree back to binary opcodes
4. It can also generate relocation information for linking

Sources:
- [src/binary-writer.cc:383-467](). BinaryWriter class definition
- [src/binary-writer.cc:492-525](). WriteFixupU32Leb128Size and section writing helpers
- [src/binary-writer.cc:527-543](). WriteBlockDecl
- [src/binary-writer.cc:544-604](). WriteSectionHeader and related methods

## Complete Pipeline Flow

The complete Binary Processing Pipeline flows as follows:

```mermaid
flowchart TD
    A[".wasm Binary File"] -->|"BinaryReader::ReadModule"| B["BinaryReader parses binary"]
    B -->|"BinaryReaderIR callbacks"| C["BinaryReaderIR builds IR"]
    C --> D["IR Module"]
    D -->|"Optional"| E["Validator::CheckModule"]
    D -->|"Optional"| F["ApplyNames::ApplyNames"]
    D -->|"Optional"| G["GenerateNames::GenerateNames"]
    D -->|"Optional"| H["ResolveFuncTypes::ResolveFuncTypes"]
    E --> I["Processed IR"]
    F --> I
    G --> I
    H --> I
    I -->|"BinaryWriter::WriteModule"| J["BinaryWriter writes binary"]
    J --> K[".wasm Binary File"]
```

This pipeline provides a flexible architecture that supports various tools such as:

- **wat2wasm**: Converts text format to binary
- **wasm2wat**: Converts binary to text format
- **wasm-objdump**: Displays information about binaries
- **wasm-validate**: Validates WebAssembly modules

Sources:
- [src/binary-reader-ir.cc:402-5071](). Implementation of most IR construction callbacks
- [src/binary-writer.cc:3191-3279](). WriteModule method

## Error Handling

The pipeline uses a Result type (Ok/Error) for error propagation:

```mermaid
classDiagram
    class Result {
        <<enum>>
        Ok
        Error
    }
    
    class BinaryReader {
        +PrintError(format, ...): void
        +OnError(error): bool
    }
```

When errors occur during parsing, appropriate error messages are generated with file offsets to help debugging.

Sources:
- [src/binary-reader.cc:232-248](). Error handling in BinaryReader
- [src/binary-reader.cc:251-268](). Handling unexpected opcodes

## Tables and Relocation

The Binary Processing Pipeline also handles:

1. **Symbol Tables**: For linking with other modules
2. **Relocations**: For generating position-independent code
3. **Custom Sections**: For metadata and debugging info

Sources:
- [src/binary-writer.cc:111-225](). Symbol table classes
- [src/binary-writer.cc:226-381](). Relocation and code metadata structures

## Conclusion

The Binary Processing Pipeline is the fundamental system that enables WABT to work with WebAssembly binaries. It provides a flexible architecture where:

1. BinaryReader parses binary files and dispatches to callbacks
2. BinaryReaderDelegate implementations handle the parsed data
3. The IR provides a manipulable representation of modules
4. BinaryWriter serializes the IR back to binary format

This pipeline powers most of WABT's functionality, from simple validation to complex transformations.

Sources:
- [src/binary-reader.cc](). BinaryReader implementation
- [src/binary-writer.cc](). BinaryWriter implementation
- [src/binary-reader-ir.cc](). Binary to IR conversion
- [src/binary-reader-objdump.cc](). Binary to display conversion
- [src/validator.cc](). Module validation
- [src/ir.cc](). IR implementation

---

# Page: Interpreter System

# Interpreter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/wabt/opcode.def](include/wabt/opcode.def)
- [src/binary-writer-spec.cc](src/binary-writer-spec.cc)
- [src/interp/binary-reader-interp.cc](src/interp/binary-reader-interp.cc)
- [src/interp/interp.cc](src/interp/interp.cc)
- [src/interp/istream.cc](src/interp/istream.cc)
- [src/lexer-keywords.txt](src/lexer-keywords.txt)
- [src/prebuilt/lexer-keywords.cc](src/prebuilt/lexer-keywords.cc)
- [src/shared-validator.cc](src/shared-validator.cc)
- [src/test-interp.cc](src/test-interp.cc)
- [src/tools/spectest-interp.cc](src/tools/spectest-interp.cc)
- [src/tools/wasm-interp.cc](src/tools/wasm-interp.cc)
- [src/type-checker.cc](src/type-checker.cc)
- [test/spec/conversions.txt](test/spec/conversions.txt)
- [test/spec/f32.txt](test/spec/f32.txt)
- [test/spec/f64.txt](test/spec/f64.txt)
- [test/spec/fac.txt](test/spec/fac.txt)
- [test/spec/float_exprs.txt](test/spec/float_exprs.txt)
- [test/spec/float_misc.txt](test/spec/float_misc.txt)
- [test/spec/forward.txt](test/spec/forward.txt)
- [test/spec/i32.txt](test/spec/i32.txt)
- [test/spec/i64.txt](test/spec/i64.txt)
- [test/spec/memory_trap.txt](test/spec/memory_trap.txt)
- [test/spec/obsolete-keywords.txt](test/spec/obsolete-keywords.txt)
- [test/spec/traps.txt](test/spec/traps.txt)

</details>



The WABT Interpreter System provides a complete WebAssembly execution environment that implements the WebAssembly specification. It enables loading, validating, and executing WebAssembly modules at runtime. The interpreter handles memory management, function execution, module instantiation, and integration with host environments.

This document focuses on the internal architecture and implementation of the interpreter. For information about using the command-line interpreter tool, see [Command-Line Tools - wasm-interp](#3.2).

## Architecture Overview

The interpreter system follows the WebAssembly specification's execution model, managing a runtime environment with modules, instances, and other runtime objects.

```mermaid
graph TD
    subgraph "Memory Management"
        Store["Store"]
        GC["Garbage Collector"]
    end
    
    subgraph "Runtime Objects"
        Module["Module"]
        Instance["Instance"]
        Func["Func (DefinedFunc/HostFunc)"]
        Table["Table"]
        Memory["Memory"]
        Global["Global"]
        Tag["Tag"]
        ElemSegment["ElemSegment"]
        DataSegment["DataSegment"]
    end
    
    subgraph "Execution"
        Thread["Thread"]
        ValueStack["Value Stack"]
        CallStack["Call Stack"]
        ExceptionHandling["Exception Handling"]
    end
    
    subgraph "Module Loading"
        BinaryReader["BinaryReaderInterp"]
        ModuleDesc["ModuleDesc"]
        Istream["Instruction Stream"]
    end
    
    subgraph "Host Integration"
        WasiBindImports["WASI Import Binding"]
        HostFunctions["Host Functions"]
    end
    
    Store --> GC
    Store --- Runtime Objects
    Thread --> Store
    Thread --> ValueStack
    Thread --> CallStack
    Thread --> ExceptionHandling
    Thread --> Module
    Thread --> Instance
    BinaryReader --> ModuleDesc
    ModuleDesc --> Module
    ModuleDesc --> Istream
    Thread --> Istream
    HostFunctions --> Func
    WasiBindImports --> Store
```

Sources: [src/interp/interp.cc:218-225]()(Store definition), [src/interp/interp.cc:991-1005]()(Thread definition), [src/interp/binary-reader-interp.cc:379-387]()(BinaryReaderInterp definition)

## Memory Model

### Store and Object Management

The core of the interpreter's memory model is the `Store` class, which manages all runtime objects in a WebAssembly program. It implements a garbage-collected environment where objects can reference each other without causing memory leaks.

```mermaid
classDiagram
    class Store {
        +features_: Features
        +objects_: ObjectList
        +roots_: RootList
        +threads_: ThreadSet
        +gc_context_: GCContext
        +New(Object* obj): Ref
        +Mark(Ref ref)
        +Collect()
        +IsValid(Ref ref): bool
    }
    
    class Object {
        +kind(): ObjectKind
        +Mark(Store& store)
        +finalizer_: Finalizer
    }
    
    class Value {
        +type: Type
        +Get~T~(): T
        +Set~T~(T value)
    }
    
    Store "1" --> "*" Object : manages
    Object <|-- Func
    Object <|-- Table
    Object <|-- Memory
    Object <|-- Global
    Object <|-- Tag
    Object <|-- Module
    Object <|-- Instance
    Object <|-- Trap
    Object <|-- Exception
```

Sources: [src/interp/interp.cc:218-306]()(Store implementation), [src/interp/interp.cc:332-337]()(Object implementation)

The Store implements a mark-and-sweep garbage collector that starts from root objects (explicitly kept alive) and traces through all reachable objects. This ensures that memory is properly reclaimed when objects are no longer needed.

Key concepts in the memory model:

1. **Ref** - A reference to an object in the store (index-based)
2. **ObjectKind** - Enumeration of different object types (Func, Table, Memory, etc.)
3. **Value** - A typed value that can hold different WebAssembly types
4. **GC Context** - Tracks marked objects during garbage collection

Sources: [src/interp/interp.cc:267-306]()(Garbage collection implementation)

### Runtime Objects

The interpreter implements all runtime entities defined in the WebAssembly specification:

| Object Type | Purpose | Implementation |
|-------------|---------|----------------|
| Module | Represents a validated WebAssembly module | [src/interp/interp.cc:754-767]() |
| Instance | Instantiated module with its own state | [src/interp/interp.cc:776-988]() |
| Func | Executable function (defined or host) | [src/interp/interp.cc:402-474]() |
| Table | Reference table for indirect calls | [src/interp/interp.cc:476-580]() |
| Memory | Linear memory for raw data access | [src/interp/interp.cc:582-671]() |
| Global | Global variable with mutable/immutable state | [src/interp/interp.cc:688-711]() |
| Tag | Exception tag for exception handling | [src/interp/interp.cc:713-721]() |
| ElemSegment | Table element initialization | [src/interp/interp.cc:723-752]() |
| DataSegment | Memory data initialization | [src/interp/interp.cc:745-752]() |

Sources: [src/interp/interp.cc:332-988]()

## Execution Model

The WebAssembly execution is handled by the `Thread` class, which manages program state during execution.

```mermaid
flowchart TD
    subgraph "Thread Execution Flow"
        ThreadCreation["Thread Creation"]
        PushCall["Push Call Frame"]
        RunLoop["Execution Loop"]
        Step["Step (Execute One Instruction)"]
        PopValues["Pop Values from Stack"]
        PushValues["Push Values to Stack"]
        PopCall["Pop Call Frame"]
        Return["Return Results"]
    end
    
    ThreadCreation --> PushCall
    PushCall --> RunLoop
    RunLoop --> Step
    Step --> RunLoop
    Step --> PopValues
    Step --> PushValues
    RunLoop --> PopCall
    PopCall --> Return
    Return --> RunLoop
    PopCall --"If no more calls"--> Return
```

Sources: [src/interp/interp.cc:991-1185]()(Thread implementation)

### Thread and Execution

The `Thread` class is responsible for:

1. Managing the value stack and call stack
2. Executing WebAssembly instructions
3. Handling control flow (if/else, loops, blocks)
4. Calling functions and returning results
5. Managing exceptions

The execution starts with pushing a call frame to the call stack, then repeatedly executing instructions until a return or trap occurs.

Key methods in thread execution:

- `Thread::Run` - Executes a function until completion
- `Thread::Step` - Executes a single instruction
- `Thread::PushCall` - Pushes a new call frame
- `Thread::PopCall` - Pops a call frame on return
- `Thread::Push/Pop` - Manipulates the value stack

Sources: [src/interp/interp.cc:1098-1121]()(Thread::Run and Thread::Step implementation)

### Instruction Execution

The interpreter uses a switch-case based virtual machine to execute WebAssembly instructions. Each instruction performs operations on the value stack and may modify control flow.

The main instruction handler is in the `Thread::StepInternal` method, which processes one instruction at a time and updates the thread state accordingly.

Sources: [src/interp/interp.cc:1185-1186]()(Thread::StepInternal beginning)

## Module Loading and Instantiation

The interpreter loads WebAssembly modules through the binary reader interface, converting the binary format into an internal representation suitable for execution.

```mermaid
flowchart LR
    BinaryData["WebAssembly Binary"]
    BinaryReader["BinaryReader"]
    BinaryReaderInterp["BinaryReaderInterp"]
    ModuleDesc["ModuleDesc"]
    Module["Module"]
    Instance["Instance"]
    
    BinaryData --> BinaryReader
    BinaryReader --> BinaryReaderInterp
    BinaryReaderInterp --> ModuleDesc
    ModuleDesc --> Module
    Module --> Instance
```

Sources: [src/interp/binary-reader-interp.cc:379-387]()(BinaryReaderInterp construction), [src/tools/wasm-interp.cc:311-333]()(Module loading in wasm-interp)

### Module Instantiation Process

The instantiation process creates a runnable instance from a module:

1. Create module from module description
2. Resolve and bind imports
3. Create and initialize instance 
4. Create function objects
5. Allocate tables and memories
6. Initialize globals
7. Initialize element and data segments
8. Run start function (if any)

Sources: [src/interp/interp.cc:779-974]()(Instance::Instantiate implementation)

## Host Integration

The interpreter can interact with the host environment through host functions, which are implemented in C++ but callable from WebAssembly code.

### WASI Support

The interpreter includes support for the WebAssembly System Interface (WASI), allowing WebAssembly modules to access system functions like file I/O, environment variables, and more.

```mermaid
flowchart TD
    WasmModule["WebAssembly Module"]
    WasiImports["WASI Imports"]
    UVWasi["uvwasi Library"]
    FileSystem["Host File System"]
    Environment["Host Environment"]
    
    WasmModule --> WasiImports
    WasiImports --> UVWasi
    UVWasi --> FileSystem
    UVWasi --> Environment
```

Sources: [src/tools/wasm-interp.cc:359-417]()(WASI integration in wasm-interp)

The WASI implementation provides:

1. Access to file system through pre-opened directories
2. Access to command-line arguments
3. Access to environment variables
4. Support for standard I/O

## Usage in wasm-interp Tool

The `wasm-interp` tool provides a command-line interface to the interpreter, allowing users to:

1. Load and validate WebAssembly modules
2. Run exported functions
3. Pass arguments to functions
4. Access WASI functionality
5. Trace execution

Sources: [src/tools/wasm-interp.cc:56-458]()(wasm-interp implementation)

### Running a WebAssembly Module

The interpreter loads a WebAssembly module, instantiates it, and can run either specific exported functions or all exported functions.

```mermaid
flowchart TD
    ReadModule["ReadModule"]
    BindImports["BindImports"]
    InstantiateModule["InstantiateModule"]
    RunExports["RunExports"]
    
    ReadModule --> BindImports
    BindImports --> InstantiateModule
    InstantiateModule --> RunExports
```

Sources: [src/tools/wasm-interp.cc:348-438]()(ReadAndRunModule implementation)

## Testing

The interpreter is tested extensively through the WebAssembly spec test suite, which ensures compliance with the WebAssembly specification.

The `spectest-interp` tool runs test files from the test suite, checking that the interpreter behaves correctly for all valid inputs and properly handles invalid inputs and traps.

Sources: [src/tools/spectest-interp.cc:70-99]()(spectest-interp options), [test/spec/i32.txt](), [test/spec/traps.txt](), [test/spec/memory_trap.txt]()

## Summary

The WABT Interpreter System provides a complete WebAssembly execution environment that implements the WebAssembly specification. It manages runtime objects like modules, instances, functions, tables, memories, and globals, and provides an execution environment through the Thread class.

The interpreter's modular design allows it to be used both as a library and as a standalone command-line tool. The WASI integration enables WebAssembly modules to interact with the host system, making it suitable for a wide range of applications.

---

# Page: wasm2c System

# wasm2c System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/c-writer.cc](src/c-writer.cc)
- [src/emscripten-helpers.cc](src/emscripten-helpers.cc)
- [src/prebuilt/wasm2c_source_declarations.cc](src/prebuilt/wasm2c_source_declarations.cc)
- [src/template/wasm2c.declarations.c](src/template/wasm2c.declarations.c)
- [src/tools/wasm-validate.cc](src/tools/wasm-validate.cc)
- [src/tools/wasm2c.cc](src/tools/wasm2c.cc)
- [src/tools/wasm2wat.cc](src/tools/wasm2wat.cc)
- [src/tools/wast2json.cc](src/tools/wast2json.cc)
- [src/tools/wat-desugar.cc](src/tools/wat-desugar.cc)
- [src/tools/wat2wasm.cc](src/tools/wat2wasm.cc)
- [test/run-spec-wasm2c.py](test/run-spec-wasm2c.py)
- [test/spec-wasm2c-prefix.c](test/spec-wasm2c-prefix.c)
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



This page documents the wasm2c system, which converts WebAssembly (Wasm) modules into C source and header files. The generated C code preserves the semantics of the original WebAssembly module but allows it to be compiled and executed using a C compiler, without requiring a separate WebAssembly runtime.

For information about using wasm2c as a command-line tool, see [Command-Line Tools](#3) and specifically [wasm2c](#3.3). This page focuses on how wasm2c works internally.

## System Architecture

wasm2c consists of two main parts:

1. **The conversion tool** - Converts WebAssembly binary modules to C code
2. **The runtime library** - Provides functions and types needed by the generated C code

```mermaid
flowchart TB
    subgraph "wasm2c System"
        Converter["C-Writer\n(Conversion Engine)"]
        RuntimeH["wasm-rt.h\n(Runtime Declarations)"]
        RuntimeImpl["wasm-rt-impl.c\n(Runtime Implementation)"]
    end
    
    WasmModule["WebAssembly Binary (.wasm)"] --> Converter
    Converter --> GeneratedC["Generated C Source (.c)"]
    Converter --> GeneratedH["Generated C Header (.h)"]
    
    GeneratedC -.-> |"#include"| GeneratedH
    GeneratedH -.-> |"#include"| RuntimeH
    GeneratedC -.-> |"uses"| RuntimeImpl
    
    Compiler["C Compiler"] --> CompiledObj["Compiled Object"]
    
    GeneratedC --> Compiler
    RuntimeImpl --> Compiler
    
    CompiledObj --> Executable["Native Executable"]
```

Sources: [src/c-writer.cc:1-2000](), [wasm2c/wasm-rt.h:1-100](), [wasm2c/wasm-rt-impl.c:1-100](), [wasm2c/README.md:1-50]()

## Conversion Process

The following diagram shows how a WebAssembly module is converted to C code:

```mermaid
flowchart TB
    subgraph "Conversion Process"
        Read["Read WASM Binary"]
        Parse["Parse to IR"]
        Names["Apply/Generate Names"]
        Validate["Validate Module"]
        Generate["Generate C Code"]
    end
    
    WASM[".wasm file"] --> Read
    Read --> Parse
    Parse --> Names
    Names --> Validate
    Validate --> Generate
    Generate --> Header[".h file"]
    Generate --> Source[".c file"]
    
    subgraph "C-Writer Methods"
        direction TB
        WriteHeader["WriteCHeader()"]
        WriteSource["WriteCSource()"]
        WriteModuleInstance["WriteModuleInstance()"]
        WriteFuncs["WriteFuncs()"]
        WriteGlobals["WriteGlobals()"]
        WriteTables["WriteTables()"]
        WriteMemories["WriteMemories()"]
        WriteExports["WriteExports()"]
    end
    
    Generate --- WriteHeader
    Generate --- WriteSource
    WriteSource --> WriteModuleInstance
    WriteSource --> WriteFuncs
    WriteSource --> WriteGlobals
    WriteSource --> WriteTables
    WriteSource --> WriteMemories
    WriteSource --> WriteExports
```

Sources: [src/tools/wasm2c.cc:37-196](), [src/c-writer.cc:223-245](), [src/c-writer.cc:250-480]()

## Generated Code Structure

wasm2c generates two files for each WebAssembly module:

1. **Header file (.h)** - Contains module interface declarations
2. **Source file (.c)** - Contains module implementation

### Header File Structure

```mermaid
flowchart TB
    subgraph "Generated Header File (.h)"
        TypeDefs["Core Type Definitions\n(u8, s8, u32, etc.)"]
        ModuleStruct["Module Instance Struct\n(w2c_[module_name])"]
        InitFunc["Module Instantiate Function\nwasm2c_[module_name]_instantiate"]
        FreeFunc["Module Free Function\nwasm2c_[module_name]_free"]
        ExportFuncs["Exported Function Declarations\nw2c_[module_name]_[export_name]"]
    end
```

Sources: [wasm2c/examples/fac/fac.h:1-50](), [test/wasm2c/minimal.txt:1-50](), [test/wasm2c/add.txt:1-50]()

### Source File Structure

```mermaid
flowchart TB
    subgraph "Generated Source File (.c)"
        UtilFuncs["Memory Access Utility Functions"]
        TypeFuncs["Type Checking Functions"]
        InitFunc["Module Instantiate Implementation"]
        FreeFunc["Module Free Implementation"]
        ModuleFuncs["Module Function Implementations"]
        MemOps["Memory Operation Implementations"]
        TableOps["Table Operation Implementations"]
    end
```

Sources: [wasm2c/examples/fac/fac.c:1-300](), [test/wasm2c/hello.txt:80-250]()

## Name Mangling

wasm2c uses a specific name mangling scheme to convert WebAssembly names to valid C identifiers:

```mermaid
flowchart TB
    subgraph "Name Mangling Process"
        WasmName["WebAssembly Name"]
        EscapeInvalid["Escape Invalid Characters\n(with 0xXX hex encoding)"]
        AddPrefixes["Add Appropriate Prefixes\n(w2c_, wasm2c_)"]
        AddType["Add Type Information\n(MangleField/MangleType)"]
        CName["C Identifier"]
    end
    
    WasmName --> EscapeInvalid --> AddPrefixes --> AddType --> CName
```

Sources: [src/c-writer.cc:763-847](), [test/wasm2c/export-names.txt:1-70]()

## Runtime Support

The runtime library provides the necessary infrastructure to execute the generated C code correctly:

```mermaid
flowchart TB
    subgraph "Runtime Components"
        Types["Core WebAssembly Types\n(wasm_rt_memory_t, etc.)"]
        Memory["Memory Management\n(allocate/grow/free)"]
        Tables["Table Management\n(allocate/grow/free)"]
        Traps["Trap Handling\n(wasm_rt_trap)"]
        Funcs["Function References\n(wasm_rt_funcref_t)"]
    end
    
    subgraph "Generated Code"
        ModInstance["Module Instance"]
        Functions["Module Functions"]
    end
    
    ModInstance --> |"uses"| Types
    ModInstance --> |"uses"| Memory
    ModInstance --> |"uses"| Tables
    Functions --> |"uses"| Traps
    Functions --> |"uses"| Funcs
    
    Init["wasm_rt_init()"] -.-> Enter["Entry Point"]
    Enter --> Functions
    Functions --> Exit["Exit Point"]
    Exit -.-> Free["wasm_rt_free()"]
```

Sources: [wasm2c/wasm-rt.h:1-200](), [wasm2c/wasm-rt-impl.c:1-200]()

## Memory Model and Access

wasm2c supports different memory access strategies:

```mermaid
flowchart TB
    subgraph "Memory Access Strategies"
        Default["Default Access\n(bounds checking)"]
        GuardPages["Guard Pages\n(hardware protection)"]
        Segue["Segue Optimization\n(segment registers)"]
    end
    
    Default --> |"WASM_RT_MEMCHECK_BOUNDS_CHECK=1"| BoundsCheck["Explicit Bounds Checking"]
    GuardPages --> |"WASM_RT_MEMCHECK_GUARD_PAGES=1"| HWProtect["Hardware Memory Protection"]
    Segue --> |"WASM_RT_ALLOW_SEGUE=1"| SegReg["x86_64 Segment Registers"]
    
    MemAccess["Memory Access"] --> |"Choose Strategy"| Default
    MemAccess --> |"Choose Strategy"| GuardPages
    MemAccess --> |"Choose Strategy"| Segue
```

Sources: [wasm2c/wasm-rt.h:126-187](), [wasm2c/README.md:150-181](), [src/template/wasm2c.declarations.c:1-60]()

## Error Handling

wasm2c implements WebAssembly traps through C error handling:

```mermaid
flowchart TD
    subgraph "Trap Mechanism"
        TrapTypes["Trap Types\n(OOB, INT_OVERFLOW, etc.)"]
        TrapFunc["wasm_rt_trap()"]
        LongJmp["WASM_RT_LONGJMP"]
        SetJmp["WASM_RT_SETJMP"]
    end
    
    Normal["Normal Execution"] --> |"Error Condition"| TrapFunc
    TrapFunc --> |"Jump with trap code"| LongJmp
    LongJmp --> |"Return to"| SetJmp
    SetJmp --> |"Continue with error handling"| Handler["Error Handler"]
```

Sources: [wasm2c/wasm-rt.h:375-391](), [wasm2c/wasm-rt-impl.c:89-101]()

## Stack and Call Management

wasm2c provides mechanisms to prevent stack overflow:

```mermaid
flowchart TB
    subgraph "Stack Management Options"
        CountDepth["Stack Depth Counting\nWASM_RT_STACK_DEPTH_COUNT=1"]
        SigHandler["Signal Handler\nWASM_RT_STACK_EXHAUSTION_HANDLER=1"]
    end
    
    FuncCall["Function Call"] --> |"FUNC_PROLOGUE"| StackCheck["Check Stack Depth"]
    StackCheck --> |"If too deep"| Trap["TRAP(EXHAUSTION)"]
    StackCheck --> |"If OK"| Execute["Execute Function"]
    Execute --> |"FUNC_EPILOGUE"| Return["Function Return"]
```

Sources: [wasm2c/wasm-rt.h:261-307](), [src/template/wasm2c.declarations.c:62-72]()

## Integration with Host Environment

The generated C code can interact with the host environment:

```mermaid
flowchart TB
    subgraph "Host Integration"
        ModuleInstance["Module Instance"]
        ImportStruct["Import Structs"]
        ExportFuncs["Exported Functions"]
    end
    
    HostApp["Host Application"] --> |"Creates"| ImportStruct
    HostApp --> |"Instantiates"| ModuleInstance
    HostApp --> |"Calls"| ExportFuncs
    ImportStruct --> |"Passed to"| ModuleInstance
    ModuleInstance --> |"Makes available"| ExportFuncs
```

Sources: [wasm2c/examples/rot13/main.c:17-30](), [wasm2c/examples/fac/main.c:1-20]()

## Code Generation Patterns

The C-Writer uses specific patterns to generate code that maintains WebAssembly semantics:

| WebAssembly Feature | C Implementation Pattern |
|---------------------|--------------------------|
| Linear Memory | Memory buffer with bounds checking |
| Function Table | Array of function pointers with type checking |
| Global Variables | Structure members in module instance |
| Call Indirect | Type checking + function pointer call |
| Trap/Exception | setjmp/longjmp or signal handlers |
| Tail Calls | Wrapper functions for tail call optimization |

Sources: [src/c-writer.cc:417-486](), [src/c-writer.cc:1132-1450]()

## Tail Call Support

wasm2c supports WebAssembly's tail call optimization:

```mermaid
flowchart TB
    subgraph "Tail Call Implementation"
        TailCalleeType["wasm_rt_tailcallee_t\nSpecial Function Type"]
        TailCallExports["Tail Call Exports\nSpecial Entry Points"]
        TailCallStack["Tail Call Stack\nFor Parameter Passing"]
    end
    
    NormalCall["Normal Call"] --> |"return"| Caller["Caller"]
    TailCall["Tail Call"] --> TailCallee["Tail Callee Function"]
    TailCallee --> |"Direct jump, no return"| NextFunction["Next Function"]
```

Sources: [wasm2c/wasm-rt.h:419-423](), [test/wasm2c/tail-calls.txt:1-50](), [src/c-writer.cc:560-564]()

## Performance Optimizations

wasm2c includes several performance optimizations:

1. **Segue Optimization**: On x86_64 Linux/FreeBSD, uses segment registers for fast memory access
2. **Guard Pages**: Uses hardware memory protection to avoid bounds checking
3. **Memory Access Patterns**: Specialized memory access functions for different situations

Sources: [wasm2c/README.md:150-181](), [wasm2c/wasm-rt.h:212-254](), [src/template/wasm2c.declarations.c:22-58]()

## Module Initialization Sequence

The following sequence shows how a wasm2c-generated module is initialized:

```mermaid
sequenceDiagram
    participant Host as Host Application
    participant Runtime as wasm-rt
    participant Module as Generated Module
    
    Host->>Runtime: wasm_rt_init()
    Host->>Host: Create module instance
    Host->>Module: wasm2c_[module]_instantiate()
    Module->>Module: Allocate memories
    Module->>Module: Allocate tables
    Module->>Module: Initialize globals
    Module->>Module: Set up function table
    
    Host->>Module: Call exported functions
    
    Host->>Module: wasm2c_[module]_free()
    Module->>Module: Free memories
    Module->>Module: Free tables
    Host->>Runtime: wasm_rt_free()
```

Sources: [wasm2c/examples/fac/main.c:1-20](), [wasm2c/README.md:86-102]()

## Multiple Output Files

wasm2c supports splitting the generated code into multiple C files for better build performance:

```mermaid
flowchart TB
    subgraph "Multi-File Output"
        Wasm["WebAssembly Module"]
        SplitFuncs["Split Functions by Name"]
        Header["Single Header File"]
        Source1["Source File 1"]
        Source2["Source File 2"]
        SourceN["Source File N"]
    end
    
    Wasm --> |"wasm2c --num-outputs=N"| SplitFuncs
    SplitFuncs --> Header
    SplitFuncs --> Source1
    SplitFuncs --> Source2
    SplitFuncs --> SourceN
```

Sources: [src/tools/wasm2c.cc:87-89](), [src/c-writer.cc:190-219]()

## System Requirements and Compatibility

The generated C code has specific requirements and compatibility considerations:

- Requires C99 standard (or C11 for threading support)
- Big-endian systems need additional byte-swapping code
- Certain optimizations only work on specific platforms (e.g., Segue on x86_64 Linux)
- Compiler flags may be needed for full conformance (-fno-optimize-sibling-calls -frounding-math -fsignaling-nans)

Sources: [wasm2c/README.md:109-129](), [test/run-spec-wasm2c.py:454-487]()

---

# Page: Text Format Processing

# Text Format Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apply-names.cc](src/apply-names.cc)
- [src/binary-reader-ir.cc](src/binary-reader-ir.cc)
- [src/binary-reader-logging.cc](src/binary-reader-logging.cc)
- [src/binary-reader-objdump.cc](src/binary-reader-objdump.cc)
- [src/binary-reader.cc](src/binary-reader.cc)
- [src/binary-writer.cc](src/binary-writer.cc)
- [src/common.cc](src/common.cc)
- [src/emscripten-helpers.cc](src/emscripten-helpers.cc)
- [src/generate-names.cc](src/generate-names.cc)
- [src/ir.cc](src/ir.cc)
- [src/opcode.cc](src/opcode.cc)
- [src/resolve-names.cc](src/resolve-names.cc)
- [src/tools/wasm-validate.cc](src/tools/wasm-validate.cc)
- [src/tools/wasm2wat.cc](src/tools/wasm2wat.cc)
- [src/tools/wast2json.cc](src/tools/wast2json.cc)
- [src/tools/wat-desugar.cc](src/tools/wat-desugar.cc)
- [src/tools/wat2wasm.cc](src/tools/wat2wasm.cc)
- [src/validator.cc](src/validator.cc)
- [src/wast-lexer.cc](src/wast-lexer.cc)
- [src/wast-parser.cc](src/wast-parser.cc)
- [src/wat-writer.cc](src/wat-writer.cc)
- [test/interp/simd-binary.txt](test/interp/simd-binary.txt)
- [test/interp/simd-compare.txt](test/interp/simd-compare.txt)
- [test/interp/simd-load-store.txt](test/interp/simd-load-store.txt)
- [test/interp/simd-unary.txt](test/interp/simd-unary.txt)

</details>



This page documents the components and processes involved in handling WebAssembly Text Format (WAT/WAST) within the WebAssembly Binary Toolkit (WABT). The text format processing system is responsible for reading, parsing, and validating WebAssembly text format files, as well as converting between text and binary representations. For information about binary format processing, see [Binary Processing Pipeline](#2.1).

## Overview

WebAssembly modules can be represented in two forms: a binary format (.wasm) and a text format (.wat or .wast). The text format provides a human-readable representation that can be edited and inspected more easily than the binary format. WABT provides tools to convert between these formats and manipulate them.

```mermaid
flowchart TD
    subgraph "Text Format Processing"
        A["WAT/WAST Text Input"] --> B["WastLexer"]
        B --> C["WastParser"]
        C --> D["IR Module"]
        D --> E["Name Resolution"]
        E --> F["Validation"]
        F --> G["Processed IR"]
        G --> H["WatWriter"]
        G --> I["BinaryWriter"]
        H --> J["WAT/WAST Output"]
        I --> K["WASM Binary Output"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The text format processing pipeline includes the following key components:

- **WastLexer**: Breaks the input text into tokens
- **WastParser**: Converts tokens into an Intermediate Representation (IR)
- **Name Resolution**: Resolves and validates identifiers
- **Validation**: Ensures the module is semantically valid
- **WatWriter**: Converts IR back to text format
- **BinaryWriter**: Converts IR to binary format

Sources: [src/wast-lexer.cc](src/wast-lexer.cc), [src/wast-parser.cc](src/wast-parser.cc), [src/wat-writer.cc](src/wat-writer.cc), [src/binary-writer.cc](src/binary-writer.cc)

## Lexical Analysis

The first step in processing WebAssembly text format is lexical analysis, performed by the `WastLexer` class.

### WastLexer

The `WastLexer` takes input text and breaks it down into tokens, which are the basic building blocks of the language.

```mermaid
classDiagram
    class WastLexer {
        -LexerSource* source_
        -std::string_view filename_
        -int line_
        -const char* buffer_
        -const char* buffer_end_
        -const char* line_start_
        -const char* token_start_
        -const char* cursor_
        -Errors* errors_
        +GetToken() Token
        +GetLocation() Location
        +GetText(size_t offset) std::string_view
        -PeekChar() int
        -ReadChar() int
        -MatchChar(char c) bool
        -MatchString(std::string_view s) bool
        -Newline() void
        -GetStringToken() Token
        -GetNumberToken() Token
        -GetHexNumberToken() Token
        -GetIdChars() Token
    }
    
    class Token {
        +Location loc
        +TokenType type
        +Literal literal
        +std::string_view text
        +Opcode opcode
    }
    
    WastLexer --> Token : produces
```

The lexer handles:

- **Line/column tracking**: For accurate error reporting
- **Token categorization**: Identifiers, keywords, literals, operators
- **String and number parsing**: Including escape sequences and numeric formats
- **Comments**: Both line comments (`;;`) and block comments (`(; ... ;)`)
- **Special tokens**: Like annotation tokens (`(@`) and unique WebAssembly operators

Key token types include:

| Token Type | Description | Example |
|------------|-------------|---------|
| Nat | Natural number | `42` |
| Int | Integer | `-7` |
| Float | Floating point | `3.14` |
| Text | String literal | `"hello"` |
| Var | Named variable | `$local` |
| Lpar/Rpar | Parentheses | `(` `)` |
| Keyword | Language keyword | `module`, `func` |
| Reserved | Reserved word | |

Sources: [src/wast-lexer.cc:45-567](src/wast-lexer.cc:45-567), [src/wast-lexer.cc:143-489](src/wast-lexer.cc:143-489)

## Parsing

The next step is parsing, performed by the `WastParser` class, which takes tokens from the lexer and constructs an Intermediate Representation (IR).

### WastParser

The parser is responsible for analyzing the grammatical structure of the WebAssembly text format and building an IR tree that represents the module structure.

```mermaid
classDiagram
    class WastParser {
        -WastLexer* lexer_
        -Errors* errors_
        -WastParseOptions* options_
        -std::deque~Token~ tokens_
        +Parse() Result
        +ParseModule() Result
        +ParseScript() Result
        -Expect(TokenType) Result
        -ParseModuleField() Result
        -ParseFunc() Result
        -ParseGlobal() Result
        -ParseType() Result
        -ParseMemory() Result
        -ParseTable() Result
        -ParseExport() Result
        -ParseImport() Result
        -ParseInlineExport() Result
        -ParseExpr() Result
        -ParseBlockInstr() Result
        -ParsePlainInstr() Result
        -ParseIfExpr() Result
        -ParseInstr() Result
        -ParseFuncSignature() Result
        -ParseTerminatingInstrList() Result
    }
    
    WastParser --> "IR::Module" : builds
    WastParser --> "IR::Script" : builds
    WastParser --> "IR::Func" : parses
    WastParser --> "IR::Export" : parses
    WastParser --> "IR::Import" : parses
    WastParser --> "IR::Expr" : parses
```

The parser handles:

- **Module Structure**: Functions, globals, memories, tables, etc.
- **Instructions**: Control flow, memory operations, arithmetic, etc.
- **Types**: Function signatures, limits, etc.
- **Imports/Exports**: External dependencies and exposed functionality
- **Expressions**: WebAssembly's expression-based syntax
- **Error handling**: Synchronization and error reporting

Parsing follows a recursive descent approach, with specialized methods for different grammar constructs. The parser maintains a token buffer and uses lookahead to determine how to parse each construct.

Sources: [src/wast-parser.cc:547-830](src/wast-parser.cc:547-830), [src/wast-parser.cc:1550-2500](src/wast-parser.cc:1550-2500)

### Parser State and Error Handling

The parser implements sophisticated error handling to provide meaningful error messages and to recover from parsing errors when possible. This includes:

- **Token lookahead**: To make decisions about parsing direction
- **Error synchronization**: To skip invalid tokens and continue parsing
- **Detailed error reporting**: Including location information
- **Attempt to parse as much as possible**: Even in the presence of errors

Sources: [src/wast-parser.cc:652-689](src/wast-parser.cc:652-689), [src/wast-parser.cc:699-728](src/wast-parser.cc:699-728)

## Name Resolution

After parsing, the IR undergoes a name resolution process to resolve name references and validate identifiers.

```mermaid
flowchart TD
    A["IR Module"] --> B["ResolveName"]
    B --> C["ApplyNames"]
    C --> D["GenerateNames"]
    D --> E["Resolved IR Module"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The name resolution process includes three phases:

1. **ResolveName**: Resolves names against bindings, checking that all references are valid
2. **ApplyNames**: Applies names from binding indices to their references
3. **GenerateNames**: Generates names for unnamed elements (when needed for readable output)

This process ensures that all references to functions, globals, locals, etc., are properly resolved before validation and code generation.

Sources: [src/resolve-names.cc:31-500](src/resolve-names.cc:31-500), [src/apply-names.cc:33-170](src/apply-names.cc:33-170), [src/generate-names.cc:32-150](src/generate-names.cc:32-150)

## IR Representation

The Intermediate Representation (IR) is the central data structure used throughout WABT. It represents WebAssembly modules, functions, and instructions in a form that can be easily manipulated.

```mermaid
classDiagram
    class Module {
        +std::vector~ModuleField*~ fields
        +std::vector~Func*~ funcs
        +std::vector~Global*~ globals
        +std::vector~Table*~ tables
        +std::vector~Memory*~ memories
        +std::vector~Type*~ types
        +std::vector~Import*~ imports
        +std::vector~Export*~ exports
        +std::vector~DataSegment*~ data_segments
        +std::vector~ElemSegment*~ elem_segments
        +BindingHash func_bindings
        +BindingHash global_bindings
        +BindingHash export_bindings
        +GetFuncIndex(Var) Index
        +GetGlobalIndex(Var) Index
        +GetTableIndex(Var) Index
        +GetMemoryIndex(Var) Index
        +GetFuncTypeIndex(Var) Index
    }
    
    class Func {
        +std::string name
        +FuncDeclaration decl
        +TypeVector param_types
        +TypeVector result_types
        +BindingHash bindings
        +LocalTypes local_types
        +ExprList exprs
    }
    
    class Expr {
        <<abstract>>
        +Location loc
        +ExprType type()
    }
    
    Module --> "*" Func : contains
    Func --> "*" Expr : contains
```

The IR includes representations for:

- **Modules**: The top-level container
- **Functions**: Including signatures, locals, and code
- **Globals**: Variables accessible across functions
- **Tables**: Function reference tables
- **Memories**: Linear memory
- **Types**: Function types
- **Imports/Exports**: External interfaces
- **Expressions**: Instructions and control flow

Sources: [src/ir.cc:98-149](src/ir.cc:98-149), [src/ir.cc:175-211](src/ir.cc:175-211)

## Validation

Validation ensures that the IR is well-formed and conforms to the WebAssembly specification. It checks both syntactic and semantic constraints.

```mermaid
classDiagram
    class Validator {
        -Errors* errors_
        -SharedValidator validator_
        -Module* current_module_
        -Result result_
        +CheckModule() Result
        +OnBinaryExpr(BinaryExpr*) Result
        +BeginBlockExpr(BlockExpr*) Result
        +EndBlockExpr(BlockExpr*) Result
        +OnBrExpr(BrExpr*) Result
        +OnCallExpr(CallExpr*) Result
        +OnGlobalGetExpr(GlobalGetExpr*) Result
        +OnLocalGetExpr(LocalGetExpr*) Result
    }
    
    class SharedValidator {
        -Features features_
        -TypeChecker typechecker_
        -Index max_func_params_
        -Index max_func_results_
        -OnBinary(Location, Opcode) Result
        -OnBlock(Location, Type) Result
        -OnBr(Location, Var) Result
        -OnCall(Location, Var) Result
    }
    
    Validator --> SharedValidator : uses
    Validator --> "IR::Module" : validates
```

The validator checks:

- **Type correctness**: Ensuring operations have compatible types
- **Stack validity**: Ensuring the value stack is used correctly
- **Control flow**: Ensuring branches target valid blocks
- **Declaration/reference**: Ensuring references to functions, globals, etc. are valid
- **Instruction validity**: Ensuring instructions are used correctly
- **Memory safety**: Ensuring memory accesses are valid

Sources: [src/validator.cc:91-179](src/validator.cc:91-179), [src/validator.cc:253-310](src/validator.cc:253-310)

## Text Generation (Writing)

The final part of text format processing is generating WebAssembly text format from the IR, performed by `WatWriter`.

```mermaid
classDiagram
    class WatWriter {
        -Stream* stream_
        -WriteWatOptions options_
        -Module* module_
        -int indent_
        -NextChar next_char_
        +WriteModule() Result
        -WriteIndent() void
        -WriteNewline(bool force) void
        -WritePuts(const char*, NextChar) void
        -WriteOpen(const char*, NextChar) void
        -WriteClose(NextChar) void
        -WriteString(const std::string&, NextChar) void
        -WriteName(std::string_view, NextChar) void
        -WriteType(Type, NextChar) void
        -WriteExpr(const Expr*) void
        -WriteFunc(const Func&) void
        -WriteGlobal(const Global&) void
        -WriteMemory(const Memory&) void
        -WriteTable(const Table&) void
    }
    
    WatWriter --> "IR::Module" : reads
    WatWriter --> "Stream" : writes to
```

The WAT writer handles:

- **Pretty printing**: Indentation and formatting for readability
- **Module structure**: Writing declarations, imports, exports, etc.
- **Instruction serialization**: Converting IR expressions to text
- **Name rendering**: Using meaningful names from the IR
- **Special syntax**: Handling WebAssembly's S-expression syntax correctly

The writer processes the entire module structure and formats each element according to the WebAssembly text format specification, ensuring the output is both correct and readable.

Sources: [src/wat-writer.cc:92-227](src/wat-writer.cc:92-227), [src/wat-writer.cc:310-365](src/wat-writer.cc:310-365)

## Integration with Binary Format

The text format processing components integrate with the binary format components to enable conversions between text and binary representations.

```mermaid
flowchart TD
    A["WAT Text"] --> B["WastLexer"]
    B --> C["WastParser"]
    C --> D["IR Module"]
    D --> E1["WatWriter"]
    D --> E2["BinaryWriter"]
    E1 --> F1["WAT Text Output"]
    E2 --> F2["WASM Binary Output"]
    
    G["WASM Binary"] --> H["BinaryReader"]
    H --> I["IR Module"]
    I --> J1["WatWriter"]
    I --> J2["BinaryWriter"]
    J1 --> K1["WAT Text Output"]
    J2 --> K2["WASM Binary Output"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

This integration allows for bidirectional conversion:

- **wat2wasm**: Converts text format to binary format
- **wasm2wat**: Converts binary format to text format

The common IR format ensures consistency between these conversions, allowing round-trip conversions with minimal loss of information.

Sources: [src/binary-reader-ir.cc:100-220](src/binary-reader-ir.cc:100-220), [src/binary-writer.cc:384-467](src/binary-writer.cc:384-467)

## Command-Line Tools

WABT provides several command-line tools that utilize the text format processing components:

| Tool | Description | Main Components Used |
|------|-------------|----------------------|
| `wat2wasm` | Converts WAT to WASM binary | WastLexer, WastParser, BinaryWriter |
| `wasm2wat` | Converts WASM binary to WAT | BinaryReader, WatWriter |
| `wast2json` | Converts WAST test scripts to JSON/WASM | WastLexer, WastParser, BinaryWriter |
| `wat-desugar` | Simplifies WAT by removing syntactic sugar | WastLexer, WastParser, WatWriter |

These tools provide convenient interfaces to the text processing functionality, allowing users to easily convert between formats and inspect WebAssembly code.

Sources: [src/tools/wat2wasm.cc:17-60](src/tools/wat2wasm.cc:17-60), [src/tools/wasm2wat.cc:1-20](src/tools/wasm2wat.cc:1-20), [src/tools/wast2json.cc:17-43](src/tools/wast2json.cc:17-43)

## Error Handling and Reporting

Text format processing includes robust error handling to provide clear and helpful messages to users.

```mermaid
flowchart TD
    A["Error Detection"] --> B["Error Creation"]
    B --> C["Error Collection"]
    C --> D["Error Formatting"]
    D --> E["Error Output"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Error handling includes:

- **Lexical errors**: Invalid tokens, unterminated strings, etc.
- **Syntax errors**: Malformed expressions, invalid module structure, etc.
- **Type errors**: Incompatible types, invalid function signatures, etc.
- **Reference errors**: Unknown functions, globals, etc.
- **Validation errors**: Invalid instruction sequences, etc.

Errors include detailed location information (file, line, column) and descriptive messages to help users identify and fix issues.

Sources: [src/wast-lexer.cc:189-211](src/wast-lexer.cc:189-211), [src/wast-parser.cc:552-555](src/wast-parser.cc:552-555), [src/validator.cc:186-203](src/validator.cc:186-203)

## Conclusion

The text format processing system in WABT provides a comprehensive set of tools for handling WebAssembly text format. From lexical analysis to parsing, validation, and generation, the system ensures accurate and efficient processing of WebAssembly text, enabling conversion between text and binary formats and supporting a wide range of WebAssembly development tools.

The modular design, with distinct components for each processing stage, allows for flexibility and extensibility, while the shared IR enables consistent manipulation of WebAssembly code across different representations.

---

# Page: Decompiler Architecture

# Decompiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompiler.cc](src/decompiler.cc)
- [src/ir-util.cc](src/ir-util.cc)
- [src/tools/wasm-decompile.cc](src/tools/wasm-decompile.cc)
- [test/decompile/basic.txt](test/decompile/basic.txt)
- [test/decompile/code-metadata.txt](test/decompile/code-metadata.txt)
- [test/decompile/loadstore.txt](test/decompile/loadstore.txt)
- [test/decompile/names.txt](test/decompile/names.txt)
- [test/decompile/precedence.txt](test/decompile/precedence.txt)
- [test/decompile/stack-flush.txt](test/decompile/stack-flush.txt)
- [test/regress/regress-1922.txt](test/regress/regress-1922.txt)
- [test/regress/regress-1924.txt](test/regress/regress-1924.txt)

</details>



This document explains the architecture of the WebAssembly decompiler system in WABT, which converts WebAssembly binary format (`.wasm`) into a high-level C-like representation that is easier for humans to read and understand. The decompiler provides cleaner output than raw disassembly, reconstructing control flow structures and identifying higher-level patterns.

For information about using the command-line decompiler tool, see [wasm-decompile](#3.4). For details on the conversion between WebAssembly text and binary formats, see [Binary Processing Pipeline](#2.1).

## Overview

The WABT decompiler transforms WebAssembly modules into human-readable C-like code by analyzing the structure of functions, reconstructing control flow, and intelligently representing memory operations. Unlike simple disassemblers that directly map instructions to text, the decompiler performs sophisticated transformations to produce code that resembles what a programmer might have written before compilation to WebAssembly.

```mermaid
flowchart TD
    wasm["WebAssembly Binary (.wasm)"] --> BinaryReader
    BinaryReader --> IR["Intermediate Representation"]
    IR --> |"Name Generation"| NamedIR["IR with Names"]
    NamedIR --> |"AST Construction"| AST["Abstract Expression Tree"]
    AST --> |"Load/Store Tracking"| LST["Memory Access Patterns"]
    LST --> Decompiler
    AST --> Decompiler
    Decompiler --> Output["C-like Code Output"]
```

Sources: [src/decompiler.cc:31-857](), [src/tools/wasm-decompile.cc:37-111]()

## Core Components

The decompiler architecture consists of several key components that work together to transform WebAssembly binary format into readable code:

```mermaid
classDiagram
    class Decompiler {
        +ModuleContext mc
        +DecompileOptions options
        +DecompileExpr()
        +Decompile()
    }
    
    class AST {
        +Construct()
        +exp_stack[]
    }
    
    class LoadStoreTracking {
        +Track()
        +CheckLayouts()
        +GenAccess()
        +GenTypeDecl()
    }
    
    class ModuleContext {
        +module
        +BeginFunc()
        +EndFunc()
        +GetExprArity()
    }
    
    class Node {
        +type
        +children[]
        +e (Expression pointer)
    }
    
    Decompiler --> ModuleContext : uses
    Decompiler --> AST : processes
    Decompiler --> LoadStoreTracking : analyzes memory
    AST --> Node : contains
    LoadStoreTracking --> Node : analyzes
```

Sources: [src/decompiler.cc:32-857](), [src/ir-util.cc:43-97]()

### Decompiler Class

The central class in the decompilation process is the `Decompiler` class, which orchestrates the transformation from WebAssembly to C-like code. It maintains:

- A `ModuleContext` to track the current module being processed
- Configuration options that control decompilation behavior
- Methods for handling expressions with different precedence levels
- Functions to generate code for various WebAssembly constructs

Sources: [src/decompiler.cc:32-858]()

### Expression Precedence System

The decompiler implements a sophisticated precedence system to correctly format expressions with appropriate parentheses. This ensures that the output code maintains the correct order of operations without unnecessary parentheses.

```mermaid
flowchart TB
    subgraph "Precedence Hierarchy (Higher = Stronger Binding)"
        Atomic["Atomic (Variables, Constants, Function Calls)"] --> Indexing["Indexing (Array Access)"]
        Indexing --> If["If Expressions"]
        If --> Multiply["Multiply (*,/,%)"]
        Multiply --> Add["Add (+,-)"]
        Add --> Shift["Shift (<<,>>)"]
        Shift --> Equal["Comparison (==,!=,<,>,<=,>=)"]
        Equal --> Bit["Bitwise (&,|,^)"]
        Bit --> OtherBin["Other Binary Operations"]
        OtherBin --> Assign["Assignment (=)"]
        Assign --> None["None (Top-level Statements)"]
    end
```

The precedence system is implemented in the `Decompiler` class, which uses this hierarchy to determine when expressions need to be wrapped in parentheses.

Sources: [src/decompiler.cc:37-51](), [src/decompiler.cc:137-144]()

## Decompilation Process

The decompilation process consists of several key steps that transform WebAssembly binary into readable code:

```mermaid
sequenceDiagram
    participant BinaryReader
    participant Module as Module IR
    participant NameGenerator
    participant AST
    participant LST as LoadStoreTracking
    participant Decompiler
    participant Output
    
    BinaryReader->>Module: Parse binary to IR
    Module->>NameGenerator: Generate meaningful names
    NameGenerator->>Module: Apply names to IR
    Module->>AST: Construct abstract syntax tree
    AST->>LST: Track memory operations
    LST->>Decompiler: Provide memory access info
    AST->>Decompiler: Provide expression tree
    Decompiler->>Output: Generate C-like code
```

Sources: [src/tools/wasm-decompile.cc:75-107](), [src/decompiler.cc:725-848]()

### 1. Reading and Preparing the Module

The process begins with reading the WebAssembly binary file and creating an intermediate representation:

1. The binary file is read using `ReadBinaryIr`
2. The module is validated to ensure it's correct WebAssembly
3. Names are generated for unnamed elements using `GenerateNames`
4. Custom names are applied to the module with `ApplyNames`

Sources: [src/tools/wasm-decompile.cc:75-102]()

### 2. AST Construction

Before decompilation, the system constructs an Abstract Syntax Tree (AST) from the WebAssembly instructions:

1. For each function, an AST is created based on the function's expressions
2. The AST represents the hierarchical structure of the code, making it easier to generate structured C-like output
3. The `LoadStoreTracking` component analyzes memory operations to identify patterns like struct accesses

Sources: [src/decompiler.cc:797-805]()

### 3. Expression Decompilation

The core of the decompilation process is the `DecompileExpr` method, which recursively processes nodes in the AST:

1. Each node is processed based on its type (NodeType or ExprType)
2. Child expressions are decompiled first, and their values are combined according to the parent node's operation
3. The precedence system ensures correct parenthesization of expressions
4. Special handling is applied for control flow constructs like loops, blocks, and if statements

Sources: [src/decompiler.cc:354-669]()

### 4. Code Generation

The final stage generates the output C-like code for the entire module:

1. Memory definitions
2. Global variables
3. Tables
4. Data segments
5. Function definitions with local variables and decompiled expressions

Sources: [src/decompiler.cc:725-848]()

## Memory Access Handling

A key feature of the decompiler is its sophisticated handling of memory operations, which reconstructs higher-level patterns from low-level load/store instructions.

```mermaid
flowchart LR
    subgraph "Memory Access Patterns"
        Raw["Raw Load/Store"] --> Indexed["Array Indexing"]
        Raw --> Struct["Struct Field Access"]
        Raw --> Data["Named Data Section Access"]
    end
    
    subgraph "Implementation"
        LoadStore["LoadStore Method"] --> GenAccess["Generate Access Pattern"]
        LoadStore --> CheckDataSection["Check Data Section Reference"]
        LoadStore --> CheckIndexRewrite["Check for Index Rewriting"]
    end
```

### Struct Detection

The decompiler can detect when a series of memory accesses follow a pattern consistent with a struct, and will rewrite them as struct field accesses:

```
// WebAssembly instructions
local.get 0
f32.load offset=0
local.get 0
f32.load offset=4

// Decompiled as struct access
a.x + a.y
```

Sources: [src/decompiler.cc:260-350](), [test/decompile/loadstore.txt:1-136]()

### Array Access Optimization

The decompiler optimizes common patterns of array access, particularly:

1. Base + Index × Element_Size → array indexing notation
2. Recognition of data section references and naming them appropriately

Sources: [src/decompiler.cc:323-350](), [test/decompile/loadstore.txt:60-104]()

## Value Representation and Formatting

The decompiler includes a sophisticated system for representing and formatting values:

### Value Structure

The `Value` class represents a decompiled expression, which can span multiple lines:

```cpp
struct Value {
  std::vector<std::string> v;  // Lines of the expression
  Precedence precedence;       // Precedence level for parenthesization
};
```

This structure allows for complex formatting decisions based on:
- Expression width
- Multi-line handling
- Proper indentation
- Parenthesization based on operator precedence

Sources: [src/decompiler.cc:59-82]()

### Expression Formatting

The decompiler makes intelligent decisions about how to format expressions:

1. Small expressions are kept on a single line
2. Larger expressions are split into multiple lines with appropriate indentation
3. Binary expressions are formatted based on operator precedence and associativity
4. Control flow structures are formatted with braces and indentation

Sources: [src/decompiler.cc:93-215](), [test/decompile/precedence.txt:1-48]()

## Expression Decompilation Examples

The following table shows examples of how different WebAssembly constructs are decompiled:

| WebAssembly | Decompiled C-like Code |
|-------------|-------------------------|
| `i32.const 42` | `42` |
| `local.get 0` | `a` (variable name) |
| `i32.add` | `x + y` |
| `i32.mul` | `x * y` |
| `i32.load offset=4` | `x[1]:int` |
| `if ... else ... end` | `if (condition) { ... } else { ... }` |
| `loop ... end` | `loop label { ... }` |
| `br_if 0` | `if (condition) goto label` |
| `call $func` | `func(args)` |

Sources: [test/decompile/basic.txt:1-212](), [test/decompile/precedence.txt:1-48]()

## Advanced Features

### Stack Variable Handling

The decompiler introduces temporary variables for complex expressions that cannot be directly nested:

```
// Before decompilation (stack-based)
call $a
call $b
i32.add
call $c
drop

// After decompilation (using temporary variables)
let t0 = a();
let t1 = b();
c(t0 + t1);
```

Sources: [src/decompiler.cc:361-376](), [test/decompile/stack-flush.txt:1-82]()

### Metadata Preservation

The decompiler preserves code metadata annotations as comments in the output:

```
// WebAssembly with metadata
(@metadata.code.test "data") i32.add

// Decompiled
// @metadata.code.test "data";
x + y;
```

Sources: [src/decompiler.cc:610-615](), [test/decompile/code-metadata.txt:1-18]()

## Integration with WABT

The decompiler is integrated into the WABT toolkit and is exposed through the `wasm-decompile` command-line tool:

```mermaid
flowchart LR
    WasmDecompile["wasm-decompile Tool"] --> BinaryReader
    BinaryReader --> Validator
    Validator --> NameGenerator
    NameGenerator --> Decompiler
    Decompiler --> Output["C-like Output"]
```

Sources: [src/tools/wasm-decompile.cc:37-111]()

The tool follows the standard WABT pattern:
1. Parse command-line arguments
2. Read the input WebAssembly binary file
3. Process it through the WABT pipeline
4. Apply the decompiler
5. Write the output to the specified file or standard output

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/c-writer.cc](src/c-writer.cc)
- [src/decompiler.cc](src/decompiler.cc)
- [src/emscripten-helpers.cc](src/emscripten-helpers.cc)
- [src/ir-util.cc](src/ir-util.cc)
- [src/prebuilt/wasm2c_source_declarations.cc](src/prebuilt/wasm2c_source_declarations.cc)
- [src/template/wasm2c.declarations.c](src/template/wasm2c.declarations.c)
- [src/tools/wasm-decompile.cc](src/tools/wasm-decompile.cc)
- [src/tools/wasm-interp.cc](src/tools/wasm-interp.cc)
- [src/tools/wasm-validate.cc](src/tools/wasm-validate.cc)
- [src/tools/wasm2c.cc](src/tools/wasm2c.cc)
- [src/tools/wasm2wat.cc](src/tools/wasm2wat.cc)
- [src/tools/wast2json.cc](src/tools/wast2json.cc)
- [src/tools/wat-desugar.cc](src/tools/wat-desugar.cc)
- [src/tools/wat2wasm.cc](src/tools/wat2wasm.cc)
- [test/decompile/basic.txt](test/decompile/basic.txt)
- [test/decompile/code-metadata.txt](test/decompile/code-metadata.txt)
- [test/decompile/loadstore.txt](test/decompile/loadstore.txt)
- [test/decompile/names.txt](test/decompile/names.txt)
- [test/decompile/precedence.txt](test/decompile/precedence.txt)
- [test/decompile/stack-flush.txt](test/decompile/stack-flush.txt)
- [test/regress/regress-1922.txt](test/regress/regress-1922.txt)
- [test/regress/regress-1924.txt](test/regress/regress-1924.txt)
- [test/run-spec-wasm2c.py](test/run-spec-wasm2c.py)
- [test/spec-wasm2c-prefix.c](test/spec-wasm2c-prefix.c)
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



This page provides an overview of the command-line tools available in the WebAssembly Binary Toolkit (WABT). These tools enable developers to convert between WebAssembly's text and binary formats, analyze WebAssembly files, execute WebAssembly code directly, and transform WebAssembly into other formats like C source code.

For information about the core architecture that these tools are built on, see [Core System Architecture](#2).

## Tool Categories

WABT provides several categories of command-line tools to work with WebAssembly files.

```mermaid
graph TD
    subgraph "Format Conversion"
        wat2wasm["wat2wasm (Text → Binary)"]
        wasm2wat["wasm2wat (Binary → Text)"]
        wast2json["wast2json (Test Format → JSON)"]
    end
    
    subgraph "Analysis Tools"
        wasm_objdump["wasm-objdump (Disassembler)"]
        wasm_validate["wasm-validate (Validator)"]
        wasm_stats["wasm-stats (Statistics)"]
    end
    
    subgraph "Execution"
        wasm_interp["wasm-interp (Interpreter)"]
        spectest_interp["spectest-interp (Test Runner)"]
    end
    
    subgraph "Transformation"
        wasm2c["wasm2c (Binary → C)"]
        wat_desugar["wat-desugar (Format Text)"]
        wasm_decompile["wasm-decompile (Binary → C-like)"]
        wasm_strip["wasm-strip (Remove Sections)"]
    end
    
    WABT[("WABT Core Library")] --> "Format Conversion"
    WABT --> "Analysis Tools"
    WABT --> "Execution"
    WABT --> "Transformation"
```

Sources: [test/run-spec-wasm2c.py:429-452]()

## Format Conversion Tools

These tools convert between WebAssembly's various formats.

```mermaid
graph LR
    wat[".wat (Text Format)"] -- wat2wasm --> wasm[".wasm (Binary Format)"]
    wasm -- wasm2wat --> wat
    wast[".wast (Test Format)"] -- wast2json --> json["JSON + .wasm modules"]
```

### wat2wasm

Converts WebAssembly text format to the binary format.

**Key Options:**
- `-o, --output`: Output filename
- `-v, --verbose`: Enable verbose output
- `--debug-names`: Generate debug names
- `--generate-names`: Generate names for function locals/labels
- `--fold-exprs`: Fold constant expressions

**Example:**
```bash
# Convert text file test.wat to binary file test.wasm
wat2wasm test.wat -o test.wasm

# Generate debug names and output verbose information
wat2wasm test.wat -o test.wasm --debug-names -v
```

Sources: [src/tools/wat2wasm.cc]()

### wasm2wat

Converts WebAssembly binary format to the text format.

**Key Options:**
- `-o, --output`: Output filename
- `-v, --verbose`: Enable verbose output
- `--fold-exprs`: Fold constant expressions
- `--inline-exports`: Inline exports
- `--inline-imports`: Inline imports

**Example:**
```bash
# Convert binary file test.wasm to text file test.wat
wasm2wat test.wasm -o test.wat

# Use verbose output and fold expressions
wasm2wat test.wasm -o test.wat -v --fold-exprs
```

### wast2json

Converts the WebAssembly test format (.wast) to JSON and creates separate binary modules.

**Key Options:**
- `-o, --output`: Output JSON filename
- `-v, --verbose`: Enable verbose output

**Example:**
```bash
# Convert test format file test.wast to JSON and extract modules
wast2json test.wast -o test.json
```

Sources: [src/tools/wast2json.cc]()

## Execution Tools

### wasm-interp

A standalone interpreter for WebAssembly modules that can execute functions directly from the command line.

**Key Options:**
- `-v, --verbose`: Increase verbosity
- `-V, --value-stack-size`: Set value stack size
- `-C, --call-stack-size`: Set call stack size 
- `-t, --trace`: Trace execution
- `-r, --run-export`: Run an exported function
- `-a, --argument`: Add argument to exported function (format: "type:value")
- `--wasi`: Enable WASI support
- `--run-all-exports`: Run all exported functions

**Example:**
```bash
# Parse and type-check a binary file
wasm-interp test.wasm

# Run an exported function with arguments
wasm-interp test.wasm -r "add" -a "i32:5" -a "i32:3"

# Run with execution tracing
wasm-interp test.wasm --run-all-exports --trace
```

Sources: [src/tools/wasm-interp.cc:76-96]()

```mermaid
flowchart TD
    A[".wasm Binary"] --> B["Parse Module"]
    B --> C["Validate Module"]
    C --> D["Instantiate Module"]
    D --> E{"Run Function?"}
    E -- "Yes (--run-export)" --> F["Run Specific Export"]
    E -- "Yes (--run-all-exports)" --> G["Run All Exports"]
    E -- "No" --> H["Type-check Only"]
    F --> I["Display Results"]
    G --> I
    
    subgraph "wasm-interp workflow"
    A --> I
    end
```

Sources: [src/tools/wasm-interp.cc:213-279]()

### spectest-interp

A specialized interpreter for running the official WebAssembly specification tests.

## Analysis Tools

### wasm-objdump

Disassembles and inspects WebAssembly binaries, similar to traditional objdump tools.

**Key Options:**
- `-h, --headers`: Show section headers
- `-x, --details`: Show section details
- `-d, --disassemble`: Disassemble code section
- `-s, --full-contents`: Show raw section contents

**Example:**
```bash
# Show all information about a module
wasm-objdump -x test.wasm

# Disassemble the code section
wasm-objdump -d test.wasm
```

### wasm-validate

Validates that a WebAssembly binary conforms to the WebAssembly specification.

**Example:**
```bash
# Validate a WebAssembly binary
wasm-validate test.wasm
```

### wasm-stats

Generates statistics and metrics about a WebAssembly binary.

## Transformation Tools

### wasm2c

Converts a WebAssembly binary into C source and header files that can be compiled with a standard C compiler.

**Key Options:**
- `-o, --output`: Output C filename (header is derived from this)
- `--enable-exceptions`: Enable exception handling
- `--enable-simd`: Enable SIMD support
- `--enable-threads`: Enable threads support
- `--no-debug-names`: Don't include debug names

**Example:**
```bash
# Convert test.wasm to test.c and test.h
wasm2c test.wasm -o test.c
```

**Integration Process:**

```mermaid
flowchart TD
    A[".wasm Binary"] -- "wasm2c" --> B["Generated C Code (.c, .h)"]
    B -- "C Compiler" --> C["Object Files (.o)"]
    D["Runtime Library wasm-rt-impl.c"] -- "C Compiler" --> E["Runtime Object"]
    F["Main Application"] -- "C Compiler" --> G["Application Object"]
    C --> H["Linker"]
    E --> H
    G --> H
    H --> I["Executable"]
    
    subgraph "wasm2c Compilation Process"
    A --> I
    end
```

After generating the C files, they need to be integrated into a C application:

1. Include the generated header (`test.h`)
2. Initialize the WebAssembly runtime with `wasm_rt_init()`
3. Create a module instance and call `wasm2c_<module>_instantiate()`
4. Call exported functions with the prefix `w2c_<module>_<function>` 
5. Clean up with `wasm2c_<module>_free()` and `wasm_rt_free()`

Sources: [wasm2c/README.md:16-106](), [wasm2c/wasm-rt.h:538-545](), [test/wasm2c/hello.txt](), [wasm2c/examples/fac/main.c]()

### wasm-decompile

Converts WebAssembly binary format into a higher-level C-like representation that's more readable than raw WebAssembly text.

**Key Options:**
- `-o, --output`: Output filename
- `--generate-names`: Generate names for locals

**Example:**
```bash
# Decompile a WebAssembly binary to C-like code
wasm-decompile test.wasm -o test.dcmp
```

Sources: [src/decompiler.cc]()

### wat-desugar

Parses a WebAssembly text file and outputs a canonicalized version.

**Example:**
```bash
# Desugar WebAssembly text format
wat-desugar test.wat -o test.desugared.wat
```

### wasm-strip

Removes custom sections from a WebAssembly binary to reduce its size.

**Example:**
```bash
# Strip debug sections from a WebAssembly binary
wasm-strip test.wasm -o test.stripped.wasm
```

## Common Patterns

Most WABT tools follow these common patterns:

1. **Input/Output**: 
   - Input file is specified as a positional argument
   - Output is specified with `-o` or `--output`

2. **Verbosity Control**:
   - `-v` or `--verbose` increases output verbosity
   
3. **Feature Flags**:
   - Most tools support enabling or disabling specific WebAssembly features with flags like `--enable-feature` or `--disable-feature`

4. **Error Reporting**:
   - All tools provide clear error messages with line/column information when applicable

Sources: [src/tools/wasm2c.cc:40-46](), [src/tools/wasm-interp.cc:56-75](), [test/run-spec-wasm2c.py:508-560]()

## Tool Compatibility

The table below shows the WebAssembly features supported by each tool:

| Tool | Exceptions | SIMD | Threads | Reference Types | Tail Calls | Memory64 |
|------|------------|------|---------|----------------|------------|----------|
| wat2wasm | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| wasm2wat | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| wasm-interp | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| wasm2c | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| wasm-decompile | ✓ | ✓ | ○ | ✓ | ○ | ○ |

✓ - Fully supported  
○ - Partially supported

Sources: [test/wasm2c/tail-calls.txt:1-4](), [test/run-spec-wasm2c.py:548-556]()

---

# Page: wat2wasm and wasm2wat

# wat2wasm and wasm2wat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apply-names.cc](src/apply-names.cc)
- [src/binary-reader-ir.cc](src/binary-reader-ir.cc)
- [src/binary-reader-logging.cc](src/binary-reader-logging.cc)
- [src/binary-reader-objdump.cc](src/binary-reader-objdump.cc)
- [src/binary-reader.cc](src/binary-reader.cc)
- [src/binary-writer.cc](src/binary-writer.cc)
- [src/common.cc](src/common.cc)
- [src/emscripten-helpers.cc](src/emscripten-helpers.cc)
- [src/generate-names.cc](src/generate-names.cc)
- [src/ir.cc](src/ir.cc)
- [src/resolve-names.cc](src/resolve-names.cc)
- [src/tools/wasm-validate.cc](src/tools/wasm-validate.cc)
- [src/tools/wasm2wat.cc](src/tools/wasm2wat.cc)
- [src/tools/wast2json.cc](src/tools/wast2json.cc)
- [src/tools/wat-desugar.cc](src/tools/wat-desugar.cc)
- [src/tools/wat2wasm.cc](src/tools/wat2wasm.cc)
- [src/validator.cc](src/validator.cc)
- [src/wast-parser.cc](src/wast-parser.cc)
- [src/wat-writer.cc](src/wat-writer.cc)

</details>



This page documents the WebAssembly text format (`wat`) to binary format (`wasm`) conversion tools and vice versa. These core utilities form the foundation of the WebAssembly Binary Toolkit (WABT), allowing developers to translate between human-readable text format and compact binary representation.

## Purpose and Overview

`wat2wasm` converts WebAssembly text format (`.wat`) files to WebAssembly binary format (`.wasm`), while `wasm2wat` performs the reverse operation. These tools are essential for WebAssembly development, debugging, and educational purposes.

Both tools implement the official WebAssembly specifications for binary and text formats, and support all standard WebAssembly features as well as various proposed extensions that can be enabled via command-line options.

```mermaid
flowchart LR
    subgraph "Text Format (WAT)"
        wat["Human-readable\nWebAssembly"]
    end

    subgraph "Binary Format (WASM)"
        wasm["Compact binary\nrepresentation"]
    end

    wat -->|"wat2wasm"| wasm
    wasm -->|"wasm2wat"| wat
```

Sources: 
- [src/tools/wat2wasm.cc:51-65]()
- [src/tools/wasm2wat.cc:50-60]()

## Conversion Pipeline Architecture

Both tools share many of the same core components but use them in different directions. The following diagram illustrates the high-level conversion process and key components:

```mermaid
flowchart TD
    wat_file["WAT File\n(.wat)"] -->|"Input"| wat2wasm
    wasm_file["WASM File\n(.wasm)"] -->|"Input"| wasm2wat
    
    subgraph "wat2wasm Pipeline"
        wat2wasm -->|"1. Parse"| wast_parser["WastParser"]
        wast_parser -->|"2. Build"| ir_module1["IR Module"]
        ir_module1 -->|"3. Resolve Names"| resolve_names["ResolveName"]
        resolve_names -->|"4. Validate"| validator1["Validator"]
        validator1 -->|"5. Write"| binary_writer["BinaryWriter"]
        binary_writer -->|"Output"| output_wasm["WASM File"]
    end
    
    subgraph "wasm2wat Pipeline"
        wasm2wat -->|"1. Read"| binary_reader["BinaryReader"]
        binary_reader -->|"2. Convert"| binary_reader_ir["BinaryReaderIR"]
        binary_reader_ir -->|"3. Build"| ir_module2["IR Module"]
        ir_module2 -->|"4. Apply Names"| apply_names["ApplyNames"]
        apply_names -->|"Optional: Generate Names"| generate_names["GenerateNames"]
        generate_names -->|"5. Write"| wat_writer["WatWriter"]
        wat_writer -->|"Output"| output_wat["WAT File"]
    end
```

Sources:
- [src/tools/wat2wasm.cc:120-179]()
- [src/tools/wasm2wat.cc:149-197]()
- [src/binary-reader-ir.cc:94-403]()
- [src/binary-writer.cc:383-467]()
- [src/wast-parser.cc:544-667]()
- [src/wat-writer.cc:92-202]()

## Intermediate Representation (IR)

Both tools use a common Intermediate Representation (IR) that serves as a bridge between text and binary formats. The IR consists of a `Module` class and various supporting classes that represent WebAssembly constructs.

```mermaid
classDiagram
    class Module {
        +vector~Func*~ funcs
        +vector~Global*~ globals
        +vector~Table*~ tables
        +vector~Memory*~ memories
        +vector~TypeEntry*~ types
        +vector~Import*~ imports
        +vector~Export*~ exports
        +vector~Tag*~ tags
        +vector~DataSegment*~ data_segments
        +vector~ElemSegment*~ elem_segments
        +BindingHash func_bindings
        +BindingHash global_bindings
    }
    
    class Func {
        +FuncDeclaration decl
        +TypeVector param_types
        +TypeVector result_types
        +LocalTypes local_types
        +ExprList exprs
    }
    
    class Export {
        +ExternalKind kind
        +string name
        +Var var
    }
    
    class Import {
        +ExternalKind kind
        +string module_name
        +string field_name
    }
    
    Module --> "*" Func
    Module --> "*" Global
    Module --> "*" Table
    Module --> "*" Memory
    Module --> "*" Import
    Module --> "*" Export
    Module --> "*" Tag
    Module --> "*" TypeEntry
```

Sources:
- [src/ir.cc:113-313]()
- [src/binary-reader-ir.cc:94-403]()

## wat2wasm: Text to Binary Conversion

The `wat2wasm` tool converts WebAssembly text format to binary. Here's a more detailed look at the processing pipeline:

```mermaid
flowchart LR
    wat_file["WAT File"] --> wast_lexer["WastLexer\nTokenize text"]
    wast_lexer --> wast_parser["WastParser\nParse tokens"]
    wast_parser --> module_ir["Module IR\nIntermediate representation"]
    module_ir --> resolve_names["ResolveName\nResolve symbolic names"]
    resolve_names --> validator["Validator\nValidate module"]
    validator --> binary_writer["BinaryWriter\nGenerate binary"]
    binary_writer --> wasm_file["WASM File"]
```

### Command Line Usage

```
wat2wasm [options] filename

Options:
  -v, --verbose                  Use multiple times for more info
  -o, --output=FILE              Output file for the generated wasm
  --debug-parser                 Turn on debugging the parser
  --enable-exceptions            Enable exception handling
  --disable-mutable-globals      Disable mutable globals
  --enable-saturating-float-to-int  Enable saturating float-to-int operators
  --enable-sign-extension        Enable sign-extension operators
  --enable-simd                  Enable SIMD operators
  --enable-threads               Enable thread operators
  [other feature flags...]
```

Sources:
- [src/tools/wat2wasm.cc:67-119]()
- [src/wast-parser.cc:547-550]()
- [src/binary-writer.cc:475-482]()

## wasm2wat: Binary to Text Conversion

The `wasm2wat` tool converts WebAssembly binary format to text. Here's a detailed look at the processing pipeline:

```mermaid
flowchart LR
    wasm_file["WASM File"] --> binary_reader["BinaryReader\nRead binary"]
    binary_reader --> binary_reader_ir["BinaryReaderIR\nBuild IR"]
    binary_reader_ir --> module_ir["Module IR\nIntermediate representation"]
    module_ir --> apply_names["ApplyNames\nApply debug names"]
    apply_names --> generate_names["GenerateNames\nOptionally generate names"]
    generate_names --> wat_writer["WatWriter\nGenerate text"]
    wat_writer --> wat_file["WAT File"]
```

### Command Line Usage

```
wasm2wat [options] filename

Options:
  -v, --verbose                  Use multiple times for more info
  -o, --output=FILE              Output file for the generated wat
  --no-debug-names               Ignore debug names in the binary file
  --generate-names               Generate names for indexed variables
  --inline-exports               Write all exports inline
  --inline-imports               Write all imports inline
  --fold-exprs                   Write folded expressions where possible
  [feature flags as in wat2wasm...]
```

Sources:
- [src/tools/wasm2wat.cc:62-125]()
- [src/binary-reader.cc:73-220]()
- [src/wat-writer.cc:202-239]()

## Key Components

### Binary Reader

The `BinaryReader` handles parsing of WebAssembly binary format (.wasm files). It reads sections, parses opcodes, and calls appropriate callbacks for each element encountered.

Key sections it parses include:
- Type section (function signatures)
- Import section
- Function section
- Table section
- Memory section
- Global section
- Export section
- Code section (function bodies)
- Data section

Sources:
- [src/binary-reader.cc:73-283]()
- [src/binary-reader.cc:719-1045]()

### Binary Writer

The `BinaryWriter` is responsible for generating WebAssembly binary format from the IR Module. It handles creation of all standard sections and writes them in the correct order.

```mermaid
flowchart TD
    module["IR Module"] --> binary_writer["BinaryWriter"]
    
    binary_writer --> type_section["Write Type Section"]
    binary_writer --> import_section["Write Import Section"]
    binary_writer --> function_section["Write Function Section"]
    binary_writer --> table_section["Write Table Section"]
    binary_writer --> memory_section["Write Memory Section"]
    binary_writer --> global_section["Write Global Section"]
    binary_writer --> export_section["Write Export Section"]
    binary_writer --> element_section["Write Element Section"]
    binary_writer --> code_section["Write Code Section"]
    binary_writer --> data_section["Write Data Section"]
    
    type_section --> |"combine"| output["WASM Binary"]
    import_section --> |"combine"| output
    function_section --> |"combine"| output
    table_section --> |"combine"| output
    memory_section --> |"combine"| output
    global_section --> |"combine"| output
    export_section --> |"combine"| output
    element_section --> |"combine"| output
    code_section --> |"combine"| output
    data_section --> |"combine"| output
```

Sources:
- [src/binary-writer.cc:383-464]()
- [src/binary-writer.cc:555-594]()

### WAT Writer

The `WatWriter` generates WebAssembly text format from the IR Module. It handles proper indentation, formatting, and conversion of various WebAssembly constructs to text representation.

Key formatting capabilities include:
- Indentation for nested blocks
- Formatting numeric constants
- Proper representation of types and expressions
- Inline imports/exports when requested
- Expression folding (optional)

Sources:
- [src/wat-writer.cc:92-202]()
- [src/wat-writer.cc:228-365]()

## Name Resolution System

Name resolution is a critical component in both tools. It handles converting between symbolic names and numeric indices.

```mermaid
flowchart LR
    subgraph "Name Processing"
        direction TB
        resolve["ResolveName\nResolve symbolic names to indices"]
        apply["ApplyNames\nApply debug names from binary"]
        generate["GenerateNames\nGenerate names for unnamed entities"]
    end
    
    wat --> resolve --> ir_indices["IR with indices"]
    wasm --> ir_indices --> apply --> ir_names["IR with names"]
    ir_indices -->|"If no names"| generate --> ir_names
    ir_names --> wat
```

The key name operations are:
- **ResolveName**: Used in wat2wasm to convert symbolic names to indices
- **ApplyNames**: Used in wasm2wat to apply debug names from binary
- **GenerateNames**: Used in wasm2wat to generate names for unnamed entities

Sources:
- [src/resolve-names.cc:31-120]()
- [src/apply-names.cc:31-111]()
- [src/generate-names.cc:31-94]()

## Validation

Both tools include validation to ensure the WebAssembly module conforms to the specification. The validator checks:

- Types are used correctly
- Function signatures match their use
- Control flow is structured correctly
- Memory and table accesses are valid
- Variables are used correctly

Sources:
- [src/validator.cc:90-179]()
- [src/tools/wat2wasm.cc:140-144]()
- [src/tools/wasm2wat.cc:170-173]()

## Example Usage

### wat2wasm
```
# Convert a WAT file to WASM
wat2wasm module.wat -o module.wasm

# Convert with verbose output
wat2wasm module.wat -v -o module.wasm

# Convert with specific features enabled
wat2wasm --enable-simd --enable-threads module.wat -o module.wasm
```

### wasm2wat
```
# Convert a WASM file to WAT
wasm2wat module.wasm -o module.wat

# Convert with names generation
wasm2wat --generate-names module.wasm -o module.wat

# Convert with folded expressions
wasm2wat --fold-exprs module.wasm -o module.wat

# Convert with inline imports and exports
wasm2wat --inline-imports --inline-exports module.wasm -o module.wat
```

Sources:
- [src/tools/wat2wasm.cc:51-65]()
- [src/tools/wasm2wat.cc:50-60]()

## Feature Flags

Both tools support various WebAssembly feature flags that can be enabled or disabled. These include:

| Feature Flag | Description |
|--------------|-------------|
| `--enable-exceptions` | Enable exception handling operations |
| `--enable-mutable-globals` | Enable mutable globals |
| `--enable-saturating-float-to-int` | Enable saturating float-to-int operators |
| `--enable-sign-extension` | Enable sign-extension operators |
| `--enable-simd` | Enable SIMD (vector) operations |
| `--enable-threads` | Enable thread operations |
| `--enable-multi-value` | Enable multi-value returns |
| `--enable-tail-call` | Enable tail call operations |
| `--enable-bulk-memory` | Enable bulk memory operations |
| `--enable-reference-types` | Enable reference types |

Sources:
- [src/tools/wat2wasm.cc:70-105]()
- [src/tools/wasm2wat.cc:77-108]()

## Related Tools

For other related tools in the WebAssembly Binary Toolkit:
- For text format processing, see [wat-desugar](#3.5)
- For testing WebAssembly modules, see [wast2json](#3.5)
- For binary debugging, see [wasm-objdump](#3.5)
- For validating WebAssembly binaries, see [wasm-validate](#3.5)

---

# Page: wasm-interp

# wasm-interp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/wabt/opcode.def](include/wabt/opcode.def)
- [src/binary-writer-spec.cc](src/binary-writer-spec.cc)
- [src/interp/binary-reader-interp.cc](src/interp/binary-reader-interp.cc)
- [src/interp/interp.cc](src/interp/interp.cc)
- [src/interp/istream.cc](src/interp/istream.cc)
- [src/lexer-keywords.txt](src/lexer-keywords.txt)
- [src/prebuilt/lexer-keywords.cc](src/prebuilt/lexer-keywords.cc)
- [src/shared-validator.cc](src/shared-validator.cc)
- [src/test-interp.cc](src/test-interp.cc)
- [src/tools/spectest-interp.cc](src/tools/spectest-interp.cc)
- [src/tools/wasm-interp.cc](src/tools/wasm-interp.cc)
- [src/type-checker.cc](src/type-checker.cc)
- [test/spec/obsolete-keywords.txt](test/spec/obsolete-keywords.txt)

</details>



`wasm-interp` is a command-line tool in the WebAssembly Binary Toolkit (WABT) that reads WebAssembly binary files and executes them in a stack-based interpreter. It allows developers to execute and test WebAssembly modules without the need for a browser or other runtime environment. For information about the interpreter system that powers this tool, see [Interpreter System](#2.2).

## Purpose and Functionality

`wasm-interp` serves several key purposes:

- Validating WebAssembly binary files
- Executing WebAssembly code directly
- Testing WebAssembly modules by running exported functions
- Providing a debugging environment with execution tracing
- Supporting WASI (WebAssembly System Interface) for system interaction

Sources: [src/tools/wasm-interp.cc:76-96]()

## Architecture

`wasm-interp` uses WABT's interpreter system to load and execute WebAssembly modules. Here's how it fits into the overall architecture:

```mermaid
flowchart TD
    WasmBinary["WebAssembly Binary (.wasm)"]
    WasmInterp["wasm-interp"]
    BinaryReader["BinaryReader"]
    BinaryReaderInterp["BinaryReaderInterp"]
    Interpreter["WABT Interpreter"]
    Output["Execution Results"]
    WASI["WASI Interface"]
    
    WasmBinary --> WasmInterp
    WasmInterp --> BinaryReader
    BinaryReader --> BinaryReaderInterp
    BinaryReaderInterp --> Interpreter
    Interpreter --> Output
    WASI -- "Conditional" --> Interpreter
    
    subgraph "Command-Line Options"
        RunExports["Run Exports"]
        ValueStack["Value Stack Size"]
        CallStack["Call Stack Size"]
        Trace["Execution Tracing"]
    end
    
    RunExports --> WasmInterp
    ValueStack --> WasmInterp
    CallStack --> WasmInterp
    Trace --> WasmInterp
```

Sources: [src/tools/wasm-interp.cc:25-42](), [src/tools/wasm-interp.cc:311-346]()

## Component Relationships

The following diagram shows the key components involved in executing a WebAssembly module with `wasm-interp`:

```mermaid
classDiagram
    class Store {
        -Features features_
        -ObjectList objects_
        -RootList roots_
        +NewRoot(Ref)
        +DeleteRoot(Index)
        +Collect()
    }
    
    class Thread {
        -Store& store_
        -Stream* trace_stream_
        -std::vector<Frame> frames_
        -std::vector<Value> values_
        +Run(Trap::Ptr*)
        +PushValues(Values)
        +PopValues(Values*)
    }
    
    class Module {
        -ModuleDesc desc_
        +import_types_
        +export_types_
    }
    
    class Instance {
        -Ref module_
        -std::vector<ElemSegment> elems_
        -std::vector<DataSegment> datas_
        +Instantiate(Store&, Ref, RefVec&, Trap::Ptr*)
        +funcs()
        +exports()
    }
    
    class Func {
        -FuncType type_
        +Call(Store&, Values, Values&, Trap::Ptr*, Stream*)
    }
    
    Store --> Thread : used by
    Module --> Instance : creates
    Store --> Module : stores
    Store --> Instance : stores
    Store --> Func : stores
    Thread --> Func : calls
    Instance --> Func : contains
```

Sources: [src/interp/interp.cc:215-454](), [src/interp/interp.cc:775-872](), [src/interp/interp.cc:990-1088]()

## Command-Line Usage

`wasm-interp` provides several command-line options to control execution:

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-v` | `--verbose` | Increase verbosity (can use multiple times) |
| `-V` | `--value-stack-size SIZE` | Set value stack size in elements |
| `-C` | `--call-stack-size SIZE` | Set call stack size in elements |
| `-t` | `--trace` | Enable execution tracing |
| `-r` | `--run-export FUNCTION` | Run exported function by name |
| `-a` | `--argument ARGUMENT` | Add argument to function execution (format: `type:value`) |
| | `--wasi` | Enable WASI support |
| `-e` | `--env ENV` | Pass environment variable to WASI runtime |
| `-d` | `--dir DIR` | Add directory access to WASI runtime |
| | `--run-all-exports` | Run all exported functions in order |
| | `--host-print` | Include importable `host.print` function |
| | `--dummy-import-func` | Provide dummy implementations for imports |

Sources: [src/tools/wasm-interp.cc:136-207]()

### Examples

```bash
# Parse binary file test.wasm and type-check it
wasm-interp test.wasm

# Run all exported functions
wasm-interp test.wasm --run-all-exports

# Trace execution of all exported functions
wasm-interp test.wasm --run-all-exports --trace

# Run with custom stack size
wasm-interp test.wasm -V 100 --run-all-exports

# Run specific function with arguments
wasm-interp test.wasm -r "func_sum" -a "i32:8" -a "i32:5"
```

Sources: [src/tools/wasm-interp.cc:76-96]()

## Execution Flow

The execution of a WebAssembly module follows these steps:

```mermaid
sequenceDiagram
    participant User as "User"
    participant WasmInterp as "wasm-interp"
    participant BinaryReader as "BinaryReader"
    participant Store as "Store"
    participant Module as "Module"
    participant Instance as "Instance"
    participant Thread as "Thread"
    
    User->>WasmInterp: Run with .wasm file
    WasmInterp->>BinaryReader: ReadFile(filename)
    BinaryReader->>WasmInterp: file_data
    
    WasmInterp->>BinaryReader: ReadBinaryInterp(file_data)
    BinaryReader->>WasmInterp: module_desc
    
    WasmInterp->>Store: Module::New(module_desc)
    Store->>WasmInterp: module
    
    WasmInterp->>Store: BindImports(module)
    Store->>WasmInterp: imports
    
    WasmInterp->>Store: Instance::Instantiate(module, imports)
    Store->>WasmInterp: instance
    
    alt run_all_exports is true
        WasmInterp->>WasmInterp: RunAllExports(instance)
    else specific exports specified
        WasmInterp->>WasmInterp: RunSpecificExports(instance, exports)
    end
    
    WasmInterp->>Store: Get<Func>(instance->exports()[index])
    Store->>WasmInterp: func
    
    WasmInterp->>Thread: Create Thread(store, trace_stream)
    WasmInterp->>Thread: func->Call(args, results)
    Thread->>Thread: Run()
    Thread->>WasmInterp: results
    
    WasmInterp->>User: Return results
```

Sources: [src/tools/wasm-interp.cc:348-397](), [src/tools/wasm-interp.cc:211-278]()

## Key Features

### Module Loading and Validation

`wasm-interp` reads WebAssembly binary files using the `ReadBinaryInterp` function, which creates a `ModuleDesc` structure containing all module components:

- Function types
- Import declarations
- Function definitions
- Tables, memories, and globals
- Element and data segments
- Start functions
- Exports

During this process, the binary is validated according to WebAssembly specifications.

Sources: [src/tools/wasm-interp.cc:311-333](), [src/interp/binary-reader-interp.cc:311-456]()

### Execution Environment

The execution environment consists of:

1. **Store**: Contains all runtime objects (functions, tables, memories, etc.)
2. **Module**: The validated WebAssembly module
3. **Instance**: An instantiated module with its own memory and state
4. **Thread**: Executes code with a value stack and call stack

Execution begins by instantiating the module and then running either:
- All exported functions (with `--run-all-exports`)
- Specific exports (with `-r`/`--run-export`)

Sources: [src/interp/interp.cc:218-232](), [src/interp/interp.cc:990-1016](), [src/tools/wasm-interp.cc:252-279]()

### WASI Support

When `--wasi` is enabled, `wasm-interp` provides WASI functionality to the WebAssembly module:

- File system access (through the `-d`/`--dir` option)
- Environment variables (via `-e`/`--env`)
- Command-line arguments
- Standard I/O streams

This allows WebAssembly modules to interact with the host system in a controlled way.

Sources: [src/tools/wasm-interp.cc:358-418]()

### Execution Tracing

With the `--trace` option, `wasm-interp` provides detailed tracing of the execution:

- Instruction execution sequence
- Values on the stack
- Function calls and returns
- Memory operations

This is useful for debugging and understanding WebAssembly execution.

Sources: [src/tools/wasm-interp.cc:155-157](), [src/interp/interp.cc:997-1000](), [src/interp/interp.cc:1190-1195]()

## Interpreting Results

When executing a function, `wasm-interp` displays the results in a formatted manner. For each function executed, it shows:

- The function name
- Input parameters (with types and values)
- Return values (with types and values)
- Any traps (exceptions) that occurred

Example output:
```
func_sum(i32:8, i32:5) => i32:13
```

If a trap occurs, the error message and a stack trace will be displayed.

Sources: [src/tools/wasm-interp.cc:243-245]()

## Implementation Details

### Value Representation

Values in the interpreter are represented by the `Value` class, which can hold various WebAssembly types:

- `i32` (32-bit integer)
- `i64` (64-bit integer)
- `f32` (32-bit float)
- `f64` (64-bit float)
- `v128` (128-bit vector)
- Reference types (funcref, externref)

Arguments for functions can be provided with the `-a`/`--argument` option using the format `type:value`, such as `i32:42` or `f64:3.14`.

Sources: [src/tools/wasm-interp.cc:98-134]()

### Execution Engine

The execution engine in `wasm-interp` uses a bytecode interpreter implemented in `Thread::Run()`. The interpreter processes WebAssembly instructions that have been converted to an internal format. Key components include:

- Stack-based evaluation
- Function call frames
- Local variable access
- Memory and table operations
- Control flow instructions

Sources: [src/interp/interp.cc:1098-1116](), [src/interp/interp.cc:1185-1233]()

## Limitations and Considerations

1. **Memory Usage**: Setting appropriate stack sizes is important for complex modules
2. **Performance**: As an interpreter, it's slower than compiled WebAssembly
3. **WASI Compatibility**: Not all WASI functions may be implemented
4. **Threading**: The interpreter doesn't support WebAssembly threads proposal fully

Sources: [src/tools/wasm-interp.cc:143-155]()

## Common Error Scenarios

| Error | Possible Cause | Solution |
|-------|----------------|----------|
| Invalid binary | Corrupted or invalid WebAssembly file | Verify the WebAssembly module with another tool |
| Missing imports | The module requires imports not provided | Use `--dummy-import-func` or provide the imports |
| Stack overflow | Stack size too small for computation | Increase stack size with `-V` or `-C` |
| Trap | Runtime exception in WebAssembly code | Check the trap message and fix the code |
| WASI error | Incorrect WASI configuration | Verify directory access and environment settings |

Sources: [src/tools/wasm-interp.cc:59-64](), [src/tools/wasm-interp.cc:167-177](), [src/tools/wasm-interp.cc:342-346]()

## Related Tools

For more specialized use cases, consider these related WABT tools:

- [wat2wasm and wasm2wat](#3.1) - For converting between text and binary WebAssembly formats
- [wasm-objdump](#3.5) - For inspecting WebAssembly modules
- [spectest-interp](#5.2) - For running official WebAssembly specification tests

Sources: [src/tools/spectest-interp.cc:1-17]()

---

# Page: wasm2c

# wasm2c

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/c-writer.cc](src/c-writer.cc)
- [src/prebuilt/wasm2c_source_declarations.cc](src/prebuilt/wasm2c_source_declarations.cc)
- [src/template/wasm2c.declarations.c](src/template/wasm2c.declarations.c)
- [src/tools/wasm2c.cc](src/tools/wasm2c.cc)
- [test/run-spec-wasm2c.py](test/run-spec-wasm2c.py)
- [test/spec-wasm2c-prefix.c](test/spec-wasm2c-prefix.c)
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



This page documents the `wasm2c` command-line tool, which converts WebAssembly binary files (`.wasm`) into C source and header files that can be compiled and linked with standard C compilers. For information about the overall WebAssembly to C conversion system architecture, see [wasm2c System](#2.3).

## Purpose and Functionality

The `wasm2c` tool enables WebAssembly modules to be executed in environments where a WebAssembly runtime is not available or desirable. By converting WebAssembly to C, the code can be:

1. Integrated directly into C/C++ applications
2. Compiled on platforms without WebAssembly support
3. Optimized using standard C compiler optimizations
4. Debugged using standard C debugging tools

## Command-Line Usage

```
wasm2c input.wasm -o output.c
```

### Basic Options

| Option | Description |
|--------|-------------|
| `-o, --output <filename>` | Output file for the generated C source (default: stdout) |
| `-n, --module-name <name>` | Set the name to prefix the generated C symbols |
| `--no-debug-names` | Ignore debug names in the binary file |
| `--num-outputs <n>` | Generate multiple C output files (useful for large modules) |
| `-v, --verbose` | Use multiple times for more info |

### Feature Options

| Option | Description |
|--------|-------------|
| `--enable-exceptions` | Enable exception handling |
| `--enable-multi-memory` | Enable multiple memories |
| `--enable-simd` | Enable SIMD support |
| `--enable-threads` | Enable threading |
| `--enable-memory64` | Enable 64-bit memory addresses |
| `--enable-tail-call` | Enable tail call optimizations |
| `--enable-multi-value` | Enable multiple result values |
| `--enable-custom-page-sizes` | Enable non-64KB page sizes |

Sources: [src/tools/wasm2c.cc:46-71](src/tools/wasm2c.cc:46-71), [src/tools/wasm2c.cc:73-103](src/tools/wasm2c.cc:73-103)

## Generated Code Structure

### Architecture Diagram

```mermaid
graph TD
    subgraph "wasm2c Tool Flow"
        wasmFile["input.wasm File"] --> |"wasm2c"| cSource["Generated C Source (.c)"]
        wasmFile --> |"wasm2c"| headerFile["Generated Header (.h)"]
    end

    subgraph "Runtime Compilation"
        cSource --> |"C Compiler"| objFile["Object File (.o)"]
        headerFile --> |"#include"| mainC["User C Code (main.c)"]
        runtimeImpl["wasm-rt-impl.c"] --> |"C Compiler"| rtObj["Runtime Object File"]
        mainC --> |"C Compiler"| mainObj["Main Object File"]
        objFile --> |"Linker"| executable["Executable"]
        rtObj --> |"Linker"| executable
        mainObj --> |"Linker"| executable
    end

    subgraph "Runtime Components"
        runtimeImpl --- rtHeader["wasm-rt.h"]
        rtHeader --- executable
    end
```

Sources: [wasm2c/README.md:1-139](wasm2c/README.md:1-139), [test/run-spec-wasm2c.py:109-123](test/run-spec-wasm2c.py:109-123)

### Generated Files

For an input file `example.wasm`, `wasm2c` generates:

1. `example.h` - Header file defining the module's interface
2. `example.c` - C source implementing the module's functionality

The generated code targets the C99 standard, with C11 required if the Wasm module uses threads/atomics.

Sources: [wasm2c/README.md:12-15](wasm2c/README.md:12-15)

### Header File Contents

The generated header file contains:

```mermaid
graph TD
    subgraph "Header File Structure"
        typeDefBlock["Core Type Definitions<br>(u8, s32, etc.)"] --> modStruct["Module Instance Structure<br>(w2c_modulename)"]
        modStruct --> funcDecls["Function Declarations<br>(w2c_modulename_funcname)"]
        funcDecls --> instantiateDecl["Module Instantiation Function<br>(wasm2c_modulename_instantiate)"]
        instantiateDecl --> freeDecl["Module Free Function<br>(wasm2c_modulename_free)"]
        freeDecl --> typeDecl["Function Type Lookup<br>(wasm2c_modulename_get_func_type)"]
    end
```

Key components of the header file:

1. Type definitions for WebAssembly primitive types
2. A module instance structure (`w2c_modulename`)
3. Function declarations for exported functions
4. Module instantiation and cleanup functions
5. Import declarations (if any)

Sources: [wasm2c/README.md:190-239](wasm2c/README.md:190-239), [test/wasm2c/add.txt:1-48](test/wasm2c/add.txt:1-48), [wasm2c/examples/fac/fac.h:1-42](wasm2c/examples/fac/fac.h:1-42)

### C File Contents

The generated C file contains:

1. Implementation of all module functions
2. Memory management code
3. Table initialization (if needed)
4. Implementation of module instantiation and cleanup

Sources: [wasm2c/examples/fac/fac.c:1-428](wasm2c/examples/fac/fac.c:1-428)

## Using the Generated Code

### Basic Usage Example

```c
#include <stdio.h>
#include "example.h"  // Generated header
#include "wasm-rt.h"  // Runtime header

int main() {
    // Initialize WebAssembly runtime
    wasm_rt_init();
    
    // Create module instance
    w2c_example instance;
    wasm2c_example_instantiate(&instance);
    
    // Call exported function
    int result = w2c_example_add(&instance, 5, 37);
    printf("5 + 37 = %d\n", result);
    
    // Clean up
    wasm2c_example_free(&instance);
    wasm_rt_free();
    return 0;
}
```

Sources: [wasm2c/examples/fac/main.c:1-39](wasm2c/examples/fac/main.c:1-39), [wasm2c/README.md:52-105](wasm2c/README.md:52-105)

### Importing Functions

When a WebAssembly module imports functions, you must provide an implementation:

```c
// For a module that imports from "env"
struct w2c_env {
    // Structures for imported functions/memory/tables
};

// Implement the imports
some_return_type w2c_env_function_name(struct w2c_env* instance, params...) {
    // Your implementation
}

// Instantiate with imports
w2c_module instance;
struct w2c_env env_instance;
// Initialize env_instance...
wasm2c_module_instantiate(&instance, &env_instance);
```

Sources: [wasm2c/examples/rot13/main.c:1-40](wasm2c/examples/rot13/main.c:1-40), [test/wasm2c/check-imports.txt:41-67](test/wasm2c/check-imports.txt:41-67)

### Memory Handling

The WebAssembly linear memory is represented by the `wasm_rt_memory_t` structure:

```c
typedef struct {
  uint8_t* data;        // Pointer to memory data
  uint32_t page_size;   // Page size (usually 64KiB)
  uint64_t pages;       // Current number of pages
  uint64_t max_pages;   // Maximum number of pages
  uint64_t size;        // Current size in bytes
  bool is64;            // Whether memory is indexed with i64
} wasm_rt_memory_t;
```

Memory can be accessed in the following ways:
1. Directly through exports (e.g., `w2c_modulename_memory(&instance)`)
2. Through imports (when the module imports memory)
3. Accessing the module's instance structure

Sources: [wasm2c/wasm-rt.h:463-478](wasm2c/wasm-rt.h:463-478), [wasm2c/README.md:289-314](wasm2c/README.md:289-314)

## Runtime Requirements

The generated C code depends on a runtime implementation that includes:

1. `wasm-rt.h` - Runtime type definitions and function declarations
2. `wasm-rt-impl.c` - Implementation of runtime functions
3. `wasm-rt-impl.h` - Runtime-specific declarations

These provide:
- Memory allocation/management functions
- Table handling
- Trap (runtime error) handling
- Type conversion utilities

To compile the generated code, include these runtime components:

```bash
cc -o program main.c example.c path/to/wasm2c/wasm-rt-impl.c path/to/wasm2c/wasm-rt-mem-impl.c -Ipath/to/wasm2c -lm
```

Sources: [wasm2c/README.md:109-139](wasm2c/README.md:109-139), [wasm2c/wasm-rt.h:38-372](wasm2c/wasm-rt.h:38-372), [wasm2c/wasm-rt-impl.h:1-45](wasm2c/wasm-rt-impl.h:1-45)

## Advanced Features

### Memory Checking Strategies

`wasm2c` supports two memory checking strategies:

1. **Guard Pages** (default on 64-bit platforms): Uses unmapped pages to trap out-of-bounds accesses
2. **Bounds Checking**: Uses explicit bounds checks for memory accesses

The strategy can be configured through macros:
- `WASM_RT_MEMCHECK_GUARD_PAGES`
- `WASM_RT_MEMCHECK_BOUNDS_CHECK`

Sources: [wasm2c/wasm-rt.h:136-187](wasm2c/wasm-rt.h:136-187)

### Segue Optimization

The Segue optimization uses x86 segment registers to speed up memory access. It is enabled when:

1. `WASM_RT_ALLOW_SEGUE` is defined
2. Running on x86_64 Linux with Clang (version 9+)
3. Module uses a single unshared memory
4. Not on Windows or big-endian architectures

This optimization provides faster memory access by using the `%gs` segment register to point to the WebAssembly linear memory.

Sources: [wasm2c/README.md:150-189](wasm2c/README.md:150-189), [wasm2c/wasm-rt.h:212-254](wasm2c/wasm-rt.h:212-254), [src/template/wasm2c.declarations.c:25-58](src/template/wasm2c.declarations.c:25-58)

### Stack Exhaustion Checks

`wasm2c` provides two ways to detect stack overflows:

1. **Stack Depth Counting**: Counts function calls and checks against a maximum
2. **Signal Handler**: Uses OS signals to detect real stack overflows (POSIX systems only)

Configure via:
- `WASM_RT_STACK_DEPTH_COUNT`
- `WASM_RT_STACK_EXHAUSTION_HANDLER`
- `WASM_RT_MAX_CALL_STACK_DEPTH` (default: 500)

Sources: [wasm2c/wasm-rt.h:261-332](wasm2c/wasm-rt.h:261-332)

### Multiple Output Files

For large WebAssembly modules, you can split the generated C code into multiple files:

```bash
wasm2c input.wasm --num-outputs 4
```

This will produce:
- One header file
- Multiple C source files with functions distributed among them

Sources: [src/tools/wasm2c.cc:86-90](src/tools/wasm2c.cc:86-90), [src/c-writer.cc:190-219](src/c-writer.cc:190-219)

## Feature Support

`wasm2c` supports various WebAssembly features:

| Feature | Option | Description |
|---------|--------|-------------|
| SIMD | `--enable-simd` | 128-bit vector operations |
| Exceptions | `--enable-exceptions` | Exception handling |
| Threads | `--enable-threads` | Atomic operations (requires C11) |
| Tail calls | `--enable-tail-call` | Optimized function calls |
| Memory64 | `--enable-memory64` | 64-bit memory addresses |
| Multi-memory | `--enable-multi-memory` | Multiple memory instances |
| Reference types | (enabled by default) | Support for funcref/externref |
| Multi-value | `--enable-multi-value` | Multiple return values |
| Custom page sizes | `--enable-custom-page-sizes` | Non-64KB page sizes |

Sources: [src/tools/wasm2c.cc:60-66](src/tools/wasm2c.cc:60-66), [wasm2c/README.md:353-372](wasm2c/README.md:353-372), [test/wasm2c/tail-calls.txt:1-12](test/wasm2c/tail-calls.txt:1-12)

## Error Handling

The generated code uses a trap mechanism for runtime errors:

```c
typedef enum {
  WASM_RT_TRAP_NONE,           // No error
  WASM_RT_TRAP_OOB,            // Out-of-bounds memory or table access
  WASM_RT_TRAP_INT_OVERFLOW,   // Integer overflow on divide or truncation
  WASM_RT_TRAP_DIV_BY_ZERO,    // Division by zero
  WASM_RT_TRAP_INVALID_CONVERSION, // NaN to integer conversion
  WASM_RT_TRAP_UNREACHABLE,    // Unreachable instruction executed
  WASM_RT_TRAP_CALL_INDIRECT,  // Invalid indirect call
  WASM_RT_TRAP_EXHAUSTION,     // Call stack exhausted
  // ...other trap types
} wasm_rt_trap_t;
```

When a trap occurs, the runtime calls `wasm_rt_trap()` which by default uses `longjmp` to unwind the stack to the nearest handler.

Sources: [wasm2c/wasm-rt.h:375-394](wasm2c/wasm-rt.h:375-394), [wasm2c/wasm-rt-impl.c:89-101](wasm2c/wasm-rt-impl.c:89-101)

## Compiler Considerations

When compiling with optimizations, certain compiler flags are necessary to maintain WebAssembly semantics:

```bash
# For GCC
cc -O2 -fno-optimize-sibling-calls -frounding-math -fsignaling-nans

# For Clang
cc -O2 -fno-optimize-sibling-calls -frounding-math
```

These flags ensure:
1. Infinite recursion produces a trap rather than tail-call optimization
2. Floating-point operations behave according to WebAssembly specifications
3. NaN values are handled correctly

Sources: [wasm2c/README.md:109-139](wasm2c/README.md:109-139)

## Conclusion

The `wasm2c` tool provides a powerful way to integrate WebAssembly modules into C applications by converting them to standard C code. With support for most WebAssembly features and optimizations like Segue, it offers a flexible solution for WebAssembly deployment in environments without a dedicated WebAssembly runtime.

For integration with other tools in the WABT suite, see [Command-Line Tools](#3).

---

# Page: wasm-decompile

# wasm-decompile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompiler.cc](src/decompiler.cc)
- [src/ir-util.cc](src/ir-util.cc)
- [src/tools/wasm-decompile.cc](src/tools/wasm-decompile.cc)
- [test/decompile/basic.txt](test/decompile/basic.txt)
- [test/decompile/code-metadata.txt](test/decompile/code-metadata.txt)
- [test/decompile/loadstore.txt](test/decompile/loadstore.txt)
- [test/decompile/names.txt](test/decompile/names.txt)
- [test/decompile/precedence.txt](test/decompile/precedence.txt)
- [test/decompile/stack-flush.txt](test/decompile/stack-flush.txt)
- [test/regress/regress-1922.txt](test/regress/regress-1922.txt)
- [test/regress/regress-1924.txt](test/regress/regress-1924.txt)

</details>



This document describes the `wasm-decompile` tool, which is part of the WebAssembly Binary Toolkit (WABT). The tool converts WebAssembly binary modules into a high-level, C-like representation that is easier to read and understand than either the binary format or the WebAssembly text format (WAT). For information about the decompiler's internal architecture, see [Decompiler Architecture](#2.5).

## Overview

The `wasm-decompile` tool transforms WebAssembly binary modules into a C-like representation that makes the code more readable while preserving its semantics. This is particularly useful for:

- Understanding compiled WebAssembly code without access to the original source
- Debugging WebAssembly modules
- Analyzing code generated by compilers
- Reverse engineering WebAssembly binaries

The decompiler works by parsing the WebAssembly binary, constructing an intermediate representation, and then transforming it into a structured, high-level language format with inferred types, structured control flow, and meaningful variable names.

```mermaid
flowchart LR
    A["WebAssembly Binary (.wasm)"] --> B["wasm-decompile"]
    B --> C["C-like Code (.dcmp)"]
    
    subgraph "Processing Pipeline"
        D["Binary Parsing"] --> E["Name Generation"] --> F["IR Construction"] --> G["Type Inference"] --> H["AST Generation"] --> I["C-like Code Generation"]
    end
    
    B --- "Processing Pipeline"
```

Sources: [src/tools/wasm-decompile.cc:38-112](), [src/decompiler.cc:32-848]()

## Command-Line Usage

The basic usage of the tool is:

```
wasm-decompile [options] filename
```

### Options

| Option | Description |
|--------|-------------|
| `-o, --output FILENAME` | Output file for the decompiled code (default: stdout) |
| `--ignore-custom-section-errors` | Ignore errors in custom sections |

### Example

```
# Decompile a WebAssembly file and write the output to a file
wasm-decompile example.wasm -o example.dcmp
```

Sources: [src/tools/wasm-decompile.cc:47-71]()

## Decompilation Process

The decompilation process involves several stages:

```mermaid
flowchart TD
    A["WebAssembly Binary"] --> B["Binary Reader"]
    B --> C["Module IR"]
    C --> D["Name Generator"]
    D --> E["Named Module"]
    E --> F["Decompiler"]
    F --> G["C-like Code"]
    
    subgraph "Decompiler Internal Flow"
        H["Construct AST"] --> I["Process Expressions"]
        I --> J["Apply Precedence Rules"]
        J --> K["Format Output"]
    end
    
    F --- "Decompiler Internal Flow"
```

1. **Binary Parsing**: The WebAssembly binary is parsed into WABT's internal module representation
2. **Module Validation**: The module is validated to ensure it's well-formed
3. **Name Generation**: Meaningful names are generated for functions, locals, etc.
4. **AST Construction**: An Abstract Syntax Tree is built for each function
5. **Type Inference**: The decompiler attempts to infer structure types from memory access patterns
6. **Code Generation**: C-like code is generated with appropriate formatting and indentation

Sources: [src/tools/wasm-decompile.cc:74-108](), [src/decompiler.cc:725-848]()

## Output Format

The decompiled output follows a C-like syntax with explicit type annotations. The general structure includes:

1. **Memory Declarations**: WebAssembly linear memory with size information
2. **Global Variables**: Module globals with type information and initializers
3. **Tables**: Function tables with type and size information
4. **Data Segments**: Named data segments with their contents
5. **Functions**: Decompiled functions with parameters, return types, and bodies

### Type System

The decompiler uses the following type annotations:

| WebAssembly Type | Decompiled Type |
|------------------|-----------------|
| i32 | int |
| i64 | long |
| f32 | float |
| f64 | double |
| funcref | funcref |

### Memory Access

The decompiler converts WebAssembly memory loads and stores into array-like syntax with type annotations:

```
base[offset]:type
```

When the decompiler detects consistent access patterns, it infers structure types and uses dot notation:

```
base.field
```

Sources: [src/decompiler.cc:260-352](), [test/decompile/loadstore.txt:1-135]()

## Code Transformation Examples

### Expression Handling

The decompiler handles WebAssembly's stack-based instructions by converting them to expression-based code with appropriate operator precedence:

```mermaid
graph TD
    subgraph "WebAssembly Instructions"
        A["local.get 0"]
        B["local.get 1"]
        C["i32.add"]
        D["local.get 2"]
        E["i32.mul"]
    end
    
    subgraph "Decompiled Expression"
        F["(a + b) * c"]
    end
    
    A --> B --> C --> D --> E
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
```

Sources: [src/decompiler.cc:36-169](), [test/decompile/precedence.txt:1-47]()

### Control Flow

WebAssembly's block, loop, and branch instructions are converted to structured control flow:

| WebAssembly | Decompiled Code |
|-------------|-----------------|
| `block ... end` | `{ ... }` or labeled block |
| `loop ... end` | `loop label { ... }` |
| `br` | `goto label` or `continue label` |
| `br_if` | `if (condition) goto label` |
| `if ... else ... end` | `if (condition) { ... } else { ... }` |

Sources: [src/decompiler.cc:499-577](), [test/decompile/basic.txt:45-58]()

### Stack Variable Management

The decompiler handles WebAssembly's stack manipulation by creating temporary variables when needed:

```
let t0, t1 = function_returning_two_values();
use(t0 + t1);
```

Sources: [src/decompiler.cc:360-386](), [test/decompile/stack-flush.txt:1-81]()

## Example Decompilation

### Input (WebAssembly text format)

```wasm
(func $f (param i32 i32) (result i32)
  local.get 0
  global.get $g1
  i32.add
  i32.const 9
  call $f
  drop
  i32.const 0)
```

### Output (Decompiled)

```
function f(a:int, b:int):int {
  f(a + g_b, 9);
  return 0;
}
```

Notice how the decompiler:
- Names parameters meaningfully
- Combines stack operations into expressions
- Handles function calls with parameters
- Adds return statement

Sources: [test/decompile/basic.txt:22-112]()

## Special Features

### Structure Type Inference

The decompiler detects when memory is accessed in structured patterns and automatically creates structure-like types:

```
// From consistent memory accesses like:
// i32.load offset=0 + i32.load offset=4
a.x + a.y
```

### Data Section References

When detecting references to data sections, the decompiler substitutes meaningful names:

```
// Instead of showing:
// (i32.const 16)[0]
data_HelloWorld[6]
```

Sources: [src/decompiler.cc:260-352](), [test/decompile/loadstore.txt:9-33]()

## Limitations

- The decompiler cannot recover original high-level constructs like classes or objects
- Type inference is based on usage patterns and may not always be accurate
- Variable naming is synthetic and doesn't reflect original source names (unless preserved in the binary)
- Complex control flow may result in goto statements rather than structured constructs

## Related Tools

- For converting between text and binary WebAssembly formats, see [wat2wasm and wasm2wat](#3.1)
- For executing WebAssembly code directly, see [wasm-interp](#3.2)
- For converting WebAssembly to C source code, see [wasm2c](#3.3)

Sources: [src/tools/wasm-decompile.cc:1-15]()

---

# Page: wasm-objdump and Other Analysis Tools

# wasm-objdump and Other Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apply-names.cc](src/apply-names.cc)
- [src/binary-reader-ir.cc](src/binary-reader-ir.cc)
- [src/binary-reader-logging.cc](src/binary-reader-logging.cc)
- [src/binary-reader-objdump.cc](src/binary-reader-objdump.cc)
- [src/binary-reader.cc](src/binary-reader.cc)
- [src/binary-writer.cc](src/binary-writer.cc)
- [src/common.cc](src/common.cc)
- [src/generate-names.cc](src/generate-names.cc)
- [src/ir.cc](src/ir.cc)
- [src/resolve-names.cc](src/resolve-names.cc)
- [src/validator.cc](src/validator.cc)
- [src/wast-parser.cc](src/wast-parser.cc)
- [src/wat-writer.cc](src/wat-writer.cc)
- [test/dump/debug-import-names.txt](test/dump/debug-import-names.txt)
- [test/dump/debug-names.txt](test/dump/debug-names.txt)

</details>



This page documents the WebAssembly Binary Toolkit's (WABT) suite of tools for analyzing, inspecting, and validating WebAssembly binaries. These tools provide developers with insights into WebAssembly modules through various forms of inspection and analysis. For information about format conversion tools like wat2wasm and wasm2wat, see [wat2wasm and wasm2wat](#3.1).

## Overview of Analysis Tools

WABT includes several utilities for analyzing WebAssembly binaries:

1. **wasm-objdump**: The primary disassembly and inspection tool, similar to traditional objdump utilities
2. **wasm-validate**: A tool for validating WebAssembly binaries
3. **wasm-stats**: A tool for generating statistics about WebAssembly modules
4. **wasm-strip**: A utility for removing custom sections from Wasm binaries

These tools all build upon the core WABT library components but provide different views and analyses of WebAssembly modules.

## wasm-objdump Architecture

The wasm-objdump tool implements a specialized binary reader that disassembles and formats various aspects of WebAssembly binaries.

```mermaid
flowchart TD
    WasmBinary["WebAssembly Binary (.wasm)"] --> ObjdumpTool["wasm-objdump"]
    
    subgraph "wasm-objdump Core"
        ObjdumpTool --> ObjdumpModes["Objdump Modes"]
        ObjdumpModes --> Headers["Headers Mode"]
        ObjdumpModes --> Details["Details Mode"]
        ObjdumpModes --> Disassembly["Disassembly Mode"]
        ObjdumpModes --> RawData["Raw Data Mode"]
        ObjdumpModes --> Prepass["Prepass Mode"]
    end
    
    subgraph "Binary Processing Components"
        BinaryReader["BinaryReader"] --> BReaderObjdumpBase["BinaryReaderObjdumpBase"]
        BReaderObjdumpBase --> BReaderPrepass["BinaryReaderObjdumpPrepass"]
        BReaderObjdumpBase --> BReaderDisassembly["BinaryReaderObjdumpDisassemble"]
    end
    
    Headers --> Output["Formatted Output"]
    Details --> Output
    Disassembly --> Output
    RawData --> Output
    Prepass --> ObjdumpState["ObjdumpState\n(Symbol Tables, Names, etc.)"]
    
    ObjdumpModes -.-> BinaryReader
    ObjdumpState -.-> BReaderPrepass
    ObjdumpState -.-> BReaderDisassembly
```

Sources: [src/binary-reader-objdump.cc:35-921](), [src/binary-reader.cc:16-283]()

### Binary Reader Classes

wasm-objdump uses a set of specialized binary reader classes to process WebAssembly files:

1. **BinaryReaderObjdumpBase**: The foundation class that provides common functionality
2. **BinaryReaderObjdumpPrepass**: Processes the module first to build symbol tables and collect metadata
3. **BinaryReaderObjdumpDisassemble**: Handles code disassembly for function bodies

These classes all derive from the WABT `BinaryReaderNop` base class and override various callback methods to process different parts of the WebAssembly binary.

Sources: [src/binary-reader-objdump.cc:39-86](), [src/binary-reader-objdump.cc:237-465](), [src/binary-reader-objdump.cc:516-906]()

## Operation Modes

wasm-objdump operates in different modes that determine how it processes and displays WebAssembly binary information:

| Mode | Description | Flag |
|------|-------------|------|
| Headers | Displays section headers | `-h`, `--headers` |
| Details | Shows detailed section contents | `-d`, `--details` |
| Disassembly | Disassembles code sections | `-s`, `--disassemble` |
| Raw Data | Dumps raw section data as hex | `-x`, `--section-data` |
| Prepass | Runs full module prepass (for internal use) | N/A |

The tool can run in multiple modes simultaneously, with the information displayed in a specific order.

Sources: [src/binary-reader-objdump.cc:115-141]()

### Headers Mode

In headers mode, wasm-objdump displays a high-level overview of all sections in the WebAssembly binary, including their offsets, sizes, and types.

### Details Mode

Details mode provides comprehensive information about each section's contents, such as:
- Function signatures
- Import/export information
- Memory and table definitions
- Global variables
- Custom sections

### Disassembly Mode

Disassembly mode translates WebAssembly binary code into a human-readable assembly-like format. This mode shows:
- Function body instructions with their binary offsets
- Immediate values for instructions
- Control flow structures
- Local variables
- References to functions, globals, and other entities

Sources: [src/binary-reader-objdump.cc:654-734](), [src/binary-reader-objdump.cc:736-906]()

## Name Resolution Process

A key feature of wasm-objdump is its ability to display meaningful names for WebAssembly entities rather than just numeric indices. The process follows these steps:

```mermaid
sequenceDiagram
    participant Binary as "Wasm Binary"
    participant Prepass as "BinaryReaderObjdumpPrepass"
    participant NameTables as "Name Tables"
    participant Disassembly as "Disassembler"
    participant Output as "Formatted Output"
    
    Binary->>Prepass: Read module
    Prepass->>NameTables: Collect type names
    Prepass->>NameTables: Collect function names
    Prepass->>NameTables: Collect global names
    Prepass->>NameTables: Collect table names
    Prepass->>NameTables: Collect local names
    Prepass->>NameTables: Build symbol table
    Prepass->>NameTables: Record relocations
    
    Binary->>Disassembly: Read module again
    Disassembly->>NameTables: Look up names for referenced entities
    Disassembly->>Output: Generate disassembly with names
```

The name resolution process utilizes several sources:
1. The WebAssembly name section (if present)
2. Import and export names
3. Debug names from custom sections
4. Symbol information from linking metadata

Sources: [src/binary-reader-objdump.cc:258-382](), [test/dump/debug-names.txt:1-73](), [test/dump/debug-import-names.txt:1-73]()

## Other Analysis Tools

### wasm-validate

The wasm-validate tool verifies that a WebAssembly binary is valid according to the WebAssembly specification. It checks:

1. Section structure and ordering
2. Type checking for instructions
3. Function signatures
4. Control flow validation
5. Stack consistency

At its core, wasm-validate uses the `Validator` class which processes a WebAssembly module and verifies its correctness.

Sources: [src/validator.cc:90-180]()

### wasm-stats

The wasm-stats tool analyzes WebAssembly binaries and produces statistics about:

1. Module size
2. Number of functions, imports, and exports
3. Code size distribution
4. Instruction type frequency
5. Memory usage patterns

This tool is useful for understanding the composition of WebAssembly modules and identifying optimization opportunities.

### wasm-strip

The wasm-strip utility removes custom sections from WebAssembly binaries, reducing file size by eliminating non-essential metadata. It's particularly useful for:

1. Removing debug information in production environments
2. Minimizing binary size for deployment
3. Removing proprietary metadata before distribution

## Common Command Line Options

These analysis tools share several common command-line options:

| Option | Description |
|--------|-------------|
| `-v`, `--verbose` | Enable verbose output |
| `-o`, `--output=FILE` | Output file for generated content |
| `--debug` | Print debugging information |
| `--no-debug-names` | Ignore debug names in the binary |
| `--relocs` | Show relocations in disassembly |
| `--section-offsets` | Show section offsets in disassembly |

### wasm-objdump Specific Options

wasm-objdump supports additional options for controlling its output:

| Option | Description |
|--------|-------------|
| `-h`, `--headers` | Show section headers |
| `-d`, `--details` | Show section details |
| `-s`, `--disassemble` | Disassemble code section |
| `-x`, `--section-data` | Display section contents in hex |
| `--target-names` | Show names for target addresses |
| `--names` | Show names for functions, etc. |

Sources: [src/binary-reader-objdump.cc:35-113]()

## Internal Components

The analysis tools extensively use the WABT binary reading infrastructure to parse and process WebAssembly binaries. Key components include:

```mermaid
classDiagram
    class BinaryReader {
        +ReadModule()
        +ReadSections()
        +ReadCustomSection()
        +ReadCodeSection()
        +ReadFunctionBody()
    }
    
    class BinaryReaderNop {
        +OnError()
        +OnOpcode()
        +OnTypeCount()
        +OnFunctionCount()
        +BeginSection()
    }
    
    class BinaryReaderObjdumpBase {
        +section_starts_[]
        +objdump_state_
        +current_opcode
        +GetSymbolName()
        +PrintRelocation()
    }
    
    class BinaryReaderObjdumpPrepass {
        +OnReloc()
        +OnFunctionName()
        +OnFunctionSymbol()
        +OnGlobalSymbol()
        +SetFunctionName()
    }
    
    class BinaryReaderObjdumpDisassemble {
        +LogOpcode()
        +OnOpcodeBare()
        +OnOpcodeUint32()
        +WriteIndent()
        +OnBrTableExpr()
    }
    
    class ObjdumpState {
        +function_names
        +global_names
        +local_names
        +symtab[]
        +code_relocations[]
    }
    
    BinaryReader <|-- BinaryReaderNop
    BinaryReaderNop <|-- BinaryReaderObjdumpBase
    BinaryReaderObjdumpBase <|-- BinaryReaderObjdumpPrepass
    BinaryReaderObjdumpBase <|-- BinaryReaderObjdumpDisassemble
    BinaryReaderObjdumpBase o-- ObjdumpState
```

The internal components work together to provide complete analysis of WebAssembly binaries:

1. The `BinaryReader` reads and parses the raw WebAssembly binary format
2. `BinaryReaderObjdumpBase` provides common functionality for all objdump modes
3. `BinaryReaderObjdumpPrepass` collects names and builds symbol tables
4. `BinaryReaderObjdumpDisassemble` handles the actual disassembly of instructions
5. `ObjdumpState` maintains the state of the objdump process, including names, symbols, and relocations

Sources: [src/binary-reader.cc:69-283](), [src/binary-reader-objdump.cc:39-514]()

## Integration with WABT Ecosystem

The analysis tools integrate with the broader WABT ecosystem, utilizing shared components:

1. **Binary Processing**: Uses the core binary reading pipeline
2. **Name Resolution**: Leverages name resolving, generation, and application
3. **Type Checking**: Uses the shared validator for type verification
4. **Text Representation**: Shares code with text format generation

This integration ensures consistency across tools and makes it easier to maintain and extend the toolset.

Sources: [src/binary-reader.cc:16-70](), [src/resolve-names.cc:27-122](), [src/apply-names.cc:16-100](), [src/generate-names.cc:16-110]()

## Example Usage

To disassemble a WebAssembly binary file showing section headers and code disassembly:

```
wasm-objdump -h -d example.wasm
```

To get detailed information about a module's sections:

```
wasm-objdump -d --details example.wasm
```

To validate a WebAssembly binary:

```
wasm-validate example.wasm
```

To get statistics about a WebAssembly binary:

```
wasm-stats example.wasm
```

## Processing Pipeline for Analysis Tools

All analysis tools share a similar processing pipeline built on WABT's binary reading infrastructure:

```mermaid
flowchart TD
    Input["Input .wasm File"] --> BinRead["Binary Reading Stage"]
    BinRead --> Callbacks["Binary Reader Callback Events"]
    
    subgraph "Tool-Specific Processing"
        Callbacks --> ObjdumpProc["wasm-objdump Processing"]
        Callbacks --> ValidateProc["wasm-validate Processing"]
        Callbacks --> StatsProc["wasm-stats Processing"]
    end
    
    ObjdumpProc --> FormattedOutput["Formatted Output (Disassembly, Headers, etc.)"]
    ValidateProc --> ValidationResults["Validation Results"]
    StatsProc --> StatisticsOutput["Statistics Output"]
    
    subgraph "Binary Reading Components"
        BinReader["BinaryReader"]
        BinReaderNop["BinaryReaderNop"]
        ObjdumpReaders["Objdump Readers"]
        Validator["Validator"]
        StatsReaders["Statistics Readers"]
        
        BinReader --> BinReaderNop
        BinReaderNop --> ObjdumpReaders
        BinReaderNop --> Validator
        BinReaderNop --> StatsReaders
    end
    
    BinRead -.-> BinReader
    ObjdumpProc -.-> ObjdumpReaders
    ValidateProc -.-> Validator
    StatsProc -.-> StatsReaders
```

Sources: [src/binary-reader.cc:69-105](), [src/binary-reader-objdump.cc:35-140]()

## Conclusion

The WABT analysis tools provide a comprehensive suite for inspecting, validating, and understanding WebAssembly binaries. These tools are essential for WebAssembly developers to:

1. Debug WebAssembly modules
2. Understand the structure and content of binary files
3. Verify correctness before deployment
4. Analyze performance characteristics
5. Reduce binary size through targeted optimizations

Using these tools together gives developers complete visibility into their WebAssembly modules at every stage of development.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [include/wabt/interp/interp-math.h](include/wabt/interp/interp-math.h)
- [scripts/gen-emscripten-exported-json.py](scripts/gen-emscripten-exported-json.py)
- [scripts/sha256sum.py](scripts/sha256sum.py)
- [src/config.cc](src/config.cc)
- [src/config.h.in](src/config.h.in)
- [src/interp/interp-wasi.cc](src/interp/interp-wasi.cc)
- [src/interp/wasi_api.def](src/interp/wasi_api.def)
- [src/option-parser.cc](src/option-parser.cc)
- [src/test-option-parser.cc](src/test-option-parser.cc)
- [test/binary/bad-data-size.txt](test/binary/bad-data-size.txt)
- [test/gen-spec-wast.py](test/gen-spec-wast.py)
- [test/interp/start-failure.txt](test/interp/start-failure.txt)
- [test/too-many-arguments.txt](test/too-many-arguments.txt)
- [test/wasi/clock.txt](test/wasi/clock.txt)
- [test/wasi/oob_trap.txt](test/wasi/oob_trap.txt)

</details>



The WABT Build System is designed to facilitate compiling the WebAssembly Binary Toolkit across multiple platforms with various configurations. This document describes the structure and usage of the build system, covering both CMake configurations and the convenience Makefile wrapper.

## Overview

WABT uses CMake as its primary build system with a Makefile wrapper for convenience. The build system supports:

- Multiple compilers (GCC, Clang, MSVC)
- Various build configurations (Debug, Release)
- Sanitizer options (ASAN, MSAN, LSAN, UBSAN)
- Platform-specific optimizations
- Emscripten compilation for web deployment
- Automated testing

```mermaid
flowchart TD
    subgraph "User Entry Points"
        UserMake["make (Makefile)"]
        UserCMake["CMake direct"]
    end

    subgraph "Build System Core"
        CMakeConfig["CMake Configuration"]
        NinjaGen["Ninja Build Files"]
        MakeGen["Make Build Files"]
        CMakeGeneric["Other CMake Generators"]
    end

    subgraph "Compilers"
        GCC["GCC"]
        Clang["Clang"]
        MSVC["MSVC"]
        Emscripten["Emscripten"]
    end

    subgraph "Build Products"
        WabtLib["libwabt.a/wabt.lib"]
        WasmRTLib["wasm-rt-impl"]
        Executables["Command-line Tools"]
        TestBinaries["Test Programs"]
    end

    UserMake --> CMakeConfig
    UserCMake --> CMakeConfig
    
    CMakeConfig --> NinjaGen
    CMakeConfig --> MakeGen
    CMakeConfig --> CMakeGeneric
    
    NinjaGen --> GCC
    NinjaGen --> Clang
    NinjaGen --> MSVC
    NinjaGen --> Emscripten
    MakeGen --> GCC
    MakeGen --> Clang
    CMakeGeneric --> MSVC
    
    GCC --> WabtLib
    GCC --> WasmRTLib
    GCC --> Executables
    GCC --> TestBinaries
    Clang --> WabtLib
    Clang --> WasmRTLib
    Clang --> Executables
    Clang --> TestBinaries
    MSVC --> WabtLib
    MSVC --> WasmRTLib
    MSVC --> Executables
    MSVC --> TestBinaries
    Emscripten --> WabtLib
```

Sources: [CMakeLists.txt:1-879](), [Makefile:1-178](), [README.md:96-186]()

## CMake Configuration

The core build system is defined in `CMakeLists.txt`, which controls the entire build process.

### Project Definition

WABT requires CMake 3.16 or newer and defines itself as a C++ project requiring C++17 support:

```mermaid
flowchart TD
    CMakeMinVer["cmake_minimum_required(3.16)"]
    ProjectDef["project(WABT VERSION 1.0.37)"]
    CppStd["C++17 Required"]
    CompileFlags["Platform-specific Compile Flags"]
    
    CMakeMinVer --> ProjectDef
    ProjectDef --> CppStd
    CppStd --> CompileFlags
```

Sources: [CMakeLists.txt:17-24]()

### Build Targets

The CMake configuration defines several key targets:

1. `wabt` - The core static library
2. `wasm-rt-impl` - WebAssembly runtime implementation library for wasm2c
3. Command-line tools (when `BUILD_TOOLS` is enabled)
4. Test binaries (when `BUILD_TESTS` is enabled)

```mermaid
flowchart TD
    WabtLibrary["wabt (static library)"]
    WasmRTLib["wasm-rt-impl (static library)"]
    
    subgraph "Command-line Tools"
        Wat2Wasm["wat2wasm"]
        Wasm2Wat["wasm2wat"]
        Wasm2c["wasm2c"]
        WasmStats["wasm-stats"]
        WasmObjdump["wasm-objdump"]
        WasmInterp["wasm-interp"]
        SpectestInterp["spectest-interp"]
        WatDesugar["wat-desugar"]
        WasmValidate["wasm-validate"]
        WasmStrip["wasm-strip"]
        WasmDecompile["wasm-decompile"]
        Wast2Json["wast2json"]
    end
    
    subgraph "Test Targets"
        HexfloatTest["hexfloat_test"]
        WabtUnitTests["wabt-unittests"]
        RunTests["run-tests"]
        RunUnitTests["run-unittests"]
        CApiTests["run-c-api-tests"]
    end
    
    WabtLibrary --> Wat2Wasm
    WabtLibrary --> Wasm2Wat
    WabtLibrary --> Wasm2c
    WabtLibrary --> WasmStats
    WabtLibrary --> WasmObjdump
    WabtLibrary --> WasmInterp
    WabtLibrary --> SpectestInterp
    WabtLibrary --> WatDesugar
    WabtLibrary --> WasmValidate
    WabtLibrary --> WasmStrip
    WabtLibrary --> WasmDecompile
    WabtLibrary --> Wast2Json
    
    WabtLibrary --> HexfloatTest
    WabtLibrary --> WabtUnitTests
    
    HexfloatTest --> RunUnitTests
    WabtUnitTests --> RunUnitTests
    RunUnitTests --> CApiTests
    CApiTests --> RunTests
```

Sources: [CMakeLists.txt:292-643](), [CMakeLists.txt:702-753]()

### Build Options

The CMake configuration provides numerous build options that control which components are built and how they're built:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_TESTS` | ON | Build GTest-based tests |
| `USE_SYSTEM_GTEST` | OFF | Use system GTest instead of building it |
| `BUILD_TOOLS` | ON | Build WABT command-line tools |
| `BUILD_FUZZ_TOOLS` | OFF | Build tools for fuzzing |
| `BUILD_LIBWASM` | ON | Build libwasm |
| `USE_ASAN` | OFF | Use Address Sanitizer |
| `USE_MSAN` | OFF | Use Memory Sanitizer |
| `USE_LSAN` | OFF | Use Leak Sanitizer |
| `USE_UBSAN` | OFF | Use Undefined Behavior Sanitizer |
| `CODE_COVERAGE` | OFF | Build with code coverage enabled |
| `WITH_EXCEPTIONS` | OFF | Build with exceptions enabled |
| `WERROR` | OFF | Treat warnings as errors |
| `WITH_WASI` | OFF | Build with WASI support via uvwasi |
| `USE_INTERNAL_SHA256` | OFF | Use internal PicoSHA2 instead of OpenSSL |

Sources: [CMakeLists.txt:61-77]()

## Makefile Wrapper

The top-level Makefile provides a simpler interface to the CMake build system, allowing quick access to common build configurations.

### Directory Structure

The Makefile creates a structured output directory hierarchy:

```
out/
├── clang/              # Clang compiler builds
│   ├── Debug/          # Debug build type
│   │   ├── normal/     # Standard configuration
│   │   ├── asan/       # Address Sanitizer
│   │   ├── msan/       # Memory Sanitizer
│   │   └── ...         # Other configurations
│   └── Release/        # Release build type
│       └── ...
├── gcc/                # GCC compiler builds
│   └── ...
├── emscripten/         # Emscripten compiler builds
│   └── ...
└── ...
```

Sources: [Makefile:34-48]()

### Makefile Targets

The Makefile provides combinations of compiler, build type, and configuration:

```mermaid
flowchart TD
    subgraph "Compiler Options"
        GCC["gcc"]
        GCC_I686["gcc-i686"]
        Clang["clang"]
        Clang_I686["clang-i686"]
        Emscripten["emscripten"]
    end
    
    subgraph "Build Types"
        Debug["-debug"]
        Release["-release"]
    end
    
    subgraph "Configurations"
        Normal[""]
        ASAN["-asan"]
        MSAN["-msan"]
        LSAN["-lsan"]
        UBSAN["-ubsan"]
        Fuzz["-fuzz"]
        Cov["-cov"]
        NoTests["-no-tests"]
    end
    
    GCC --> Debug & Release
    GCC_I686 --> Debug & Release
    Clang --> Debug & Release
    Clang_I686 --> Debug & Release
    Emscripten --> Debug & Release
    
    Debug & Release --> Normal & ASAN & MSAN & LSAN & UBSAN & Fuzz & Cov & NoTests
    
    Normal & ASAN & MSAN & LSAN & UBSAN & Fuzz & Cov & NoTests --> BuildTarget["Build Target Example: clang-debug-asan"]
```

The full target name combines compiler, build type, and configuration. For example:
- `make clang-debug` - Debug build with Clang
- `make gcc-release-asan` - Release build with GCC and Address Sanitizer
- `make emscripten-release` - Release build with Emscripten

Sources: [Makefile:159-177](), [README.md:135-150]()

## Building on Different Platforms

### Linux and macOS

On Linux and macOS, you can build using either the Makefile or CMake directly:

Using the Makefile:
```bash
make                    # Default build (clang-debug)
make clang-release      # Release build with Clang
make gcc-debug-lsan     # Debug build with GCC and Leak Sanitizer
```

Using CMake directly:
```bash
mkdir build
cd build
cmake ..
cmake --build .
```

Sources: [README.md:96-150]()

### Windows

On Windows, CMake is typically used directly:

```bash
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=DEBUG -DCMAKE_INSTALL_PREFIX=..\ -G "Visual Studio 16 2019"
cmake --build . --config DEBUG --target install
```

Visual Studio 2017 and later include CMake integration, allowing you to open the WABT directory directly.

Sources: [README.md:152-194]()

### Emscripten

The build system supports Emscripten to compile WABT for the web:

```mermaid
flowchart TD
    EmscriptenBuild["Emscripten Build Process"]
    WabtJS["libwabt.js"]
    HTMLDemo["Web Demo Files"]
    
    EmscriptenBuild --> WabtJS
    WabtJS --> HTMLDemo
```

To build with Emscripten:
```bash
make emscripten-release
```

This creates JavaScript modules in the `out/emscripten/Release/` directory.

Sources: [CMakeLists.txt:808-843](), [README.md:30-36]()

## Testing

The build system includes comprehensive testing support:

```mermaid
flowchart TD
    subgraph "Test Binaries"
        WabtUnitTests["wabt-unittests"]
        HexfloatTest["hexfloat_test"]
    end
    
    subgraph "Test Runner Scripts"
        RunTests["run-tests.py"]
        RunCApiTests["run-c-api-examples.py"]
    end
    
    subgraph "Test Targets"
        RunUnitTestsTarget["run-unittests"]
        RunTestsTarget["run-tests"]
        RunCApiTestsTarget["run-c-api-tests"]
        CheckTarget["check"]
    end
    
    WabtUnitTests --> RunUnitTestsTarget
    RunTests --> RunTestsTarget
    RunCApiTests --> RunCApiTestsTarget
    
    RunUnitTestsTarget --> CheckTarget
    RunTestsTarget --> CheckTarget
    RunCApiTestsTarget --> CheckTarget
```

To run all tests:
```bash
make check              # Run all tests
make test-clang-debug   # Run tests for clang-debug configuration
```

For sanitizer builds, there are specific test targets:
```bash
make test-asan          # Run tests with Address Sanitizer
```

Sources: [CMakeLists.txt:730-753](), [README.md:300-342]()

## Installing WABT

The build system provides installation targets that copy the built tools to standard system locations:

```mermaid
flowchart TD
    InstallTarget["install target"]
    
    subgraph "Installation Components"
        Runtime["wabt-runtime (executables)"]
        Development["wabt-development (libraries, headers)"]
        Documentation["wabt-documentation (man pages)"]
    end
    
    InstallTarget --> Runtime
    InstallTarget --> Development
    InstallTarget --> Documentation
```

To install WABT:
```bash
cmake --build . --target install
```

The build system also generates CMake package configuration files, allowing WABT to be easily consumed in other CMake projects through `find_package(wabt)`.

Sources: [CMakeLists.txt:793-877]()

## Advanced Build Options

### Sanitizers

The build system supports various sanitizers to detect runtime issues:

| Sanitizer | Purpose | Usage |
|-----------|---------|-------|
| ASAN | Address Sanitizer - finds memory errors | `make clang-debug-asan` |
| MSAN | Memory Sanitizer - finds uninitialized reads | `make clang-debug-msan` |
| LSAN | Leak Sanitizer - finds memory leaks | `make clang-debug-lsan` |
| UBSAN | Undefined Behavior Sanitizer | `make clang-debug-ubsan` |

Sources: [CMakeLists.txt:221-255](), [README.md:305-323]()

### Fuzzing

For fuzzing WebAssembly binary parsing:

```bash
make clang-debug-fuzz
```

This builds fuzzing targets that can be used with LLVM's LibFuzzer.

Sources: [CMakeLists.txt:460-468](), [README.md:345-362]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [include/wabt/interp/interp-math.h](include/wabt/interp/interp-math.h)
- [src/config.h.in](src/config.h.in)
- [src/interp/interp-wasi.cc](src/interp/interp-wasi.cc)
- [src/interp/wasi_api.def](src/interp/wasi_api.def)
- [src/option-parser.cc](src/option-parser.cc)
- [src/test-option-parser.cc](src/test-option-parser.cc)
- [test/binary/bad-data-size.txt](test/binary/bad-data-size.txt)
- [test/interp/start-failure.txt](test/interp/start-failure.txt)
- [test/too-many-arguments.txt](test/too-many-arguments.txt)
- [test/wasi/clock.txt](test/wasi/clock.txt)
- [test/wasi/oob_trap.txt](test/wasi/oob_trap.txt)

</details>



This document details the CMake configuration options available in the WebAssembly Binary Toolkit (WABT) and explains how to use them to customize your build. For information about building with Emscripten, see [Building with Emscripten](#4.2).

## CMake Configuration Overview

WABT uses CMake as its primary build system. The project requires CMake version 3.16 or higher and supports multiple compilers, platforms, and build configurations.

```mermaid
flowchart TD
    subgraph "Build Configuration Flow"
        A["CMake Configuration"] --> B["Generate Build Files"]
        B --> C["Build WABT Tools"]
        C --> D["Install/Run Tests"]
    end

    subgraph "Environment Detection"
        E["Compiler Detection"] --> F["Feature Detection"]
        F --> G["Platform Configuration"]
    end

    A --> E
```

Sources: [CMakeLists.txt:17-136]()

## Core Configuration Options

WABT provides several CMake options to customize the build. These options can be specified on the command line using the `-D` flag.

### Primary Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_TOOLS` | ON | Build command-line tools like wat2wasm, wasm2wat, etc. |
| `BUILD_TESTS` | ON | Build the test suite |
| `BUILD_LIBWASM` | ON | Build the WebAssembly C API library |
| `BUILD_FUZZ_TOOLS` | OFF | Build tools for fuzzing |
| `WITH_WASI` | OFF | Enable WASI support via uvwasi |
| `WERROR` | OFF | Treat warnings as errors |
| `WITH_EXCEPTIONS` | OFF | Build with C++ exceptions enabled |
| `WABT_INSTALL_RULES` | YES (for top-level builds) | Include install rules |

Sources: [CMakeLists.txt:61-77]()

### Sanitizer Options

WABT provides options to enable various sanitizers for detecting runtime issues:

```mermaid
flowchart TD
    subgraph "Sanitizer Configuration"
        A["USE_SANITIZER (internal)"] --- B["USE_ASAN\nAddress Sanitizer"]
        A --- C["USE_MSAN\nMemory Sanitizer"]
        A --- D["USE_LSAN\nLeak Sanitizer"]
        A --- E["USE_UBSAN\nUndefined Behavior\nSanitizer"]
        A --> F["Compiler Flags"]
    end
```

Only one sanitizer can be enabled at a time. When a sanitizer is enabled, appropriate compiler flags are added.

Sources: [CMakeLists.txt:221-256]()

## Building with CMake

### Basic Build Process

Here's how to build WABT using CMake:

```mermaid
flowchart LR
    A["Create Build Directory"] --> B["Run CMake"]
    B --> C["Build Project"]
    C --> D["Run Tests (Optional)"]
    
    subgraph "CMake Command Examples"
        E["mkdir build"]
        F["cd build && cmake .."]
        G["cmake --build ."]
        H["cmake --build . --target check"]
    end
    
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources: [README.md:96-114]()

### Platform-Specific Considerations

#### Linux and macOS

```bash
mkdir build
cd build
cmake ..
cmake --build .
```

You can also run tests with:

```bash
cmake --build . --target check
```

Sources: [README.md:96-114]()

#### Windows

On Windows, you can specify a generator:

```bash
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=DEBUG -G "Visual Studio 16 2019"
cmake --build . --config DEBUG
```

Sources: [README.md:152-195]()

## Advanced Configuration Options

### Compiler-Specific Options

WABT detects the compiler being used and configures the build accordingly. It supports:
- GCC
- Clang
- MSVC
- Emscripten

```mermaid
flowchart TD
    A["Compiler Detection"] --> B{Compiler Type}
    B -->|MSVC| C["Windows-specific\nCompiler Flags"]
    B -->|Clang/GCC| D["Unix-specific\nCompiler Flags"]
    B -->|Emscripten| E["Emscripten-specific\nSettings"]
    
    C --> F["Configure for x86/x64\nARCH_ARM64 support"]
    D --> G["Configure for x87/SSE2\nfloating-point math"]
```

The build system sets appropriate compiler flags based on the detected compiler to ensure compatibility and proper behavior.

Sources: [CMakeLists.txt:79-219]()

### SHA-256 Implementation Options

WABT can use either OpenSSL or an internal implementation (PicoSHA2) for SHA-256 functionality:

```mermaid
flowchart TD
    A["SHA-256 Configuration"] --> B{USE_INTERNAL_SHA256}
    B -->|OFF| C{"Check OpenSSL"}
    B -->|ON| D["Use PicoSHA2"]
    
    C -->|Found| E["Use OpenSSL libcrypto"]
    C -->|Not Found| D
```

By default, WABT tries to use OpenSSL if available, falling back to the internal PicoSHA2 implementation.

Sources: [CMakeLists.txt:110-119]()

### Feature Detection

The build system checks for the availability of various features:
- `alloca.h`, `unistd.h`, `setjmp.h` headers
- `snprintf`, `strcasecmp` functions
- Big endian architecture

These checks help ensure cross-platform compatibility.

Sources: [CMakeLists.txt:101-135](), [src/config.h.in:20-62]()

## Building Targets

### Core Library

The core WABT library (`libwabt.a`) is built with all the functionality needed by the tools. It includes:
- Binary reading/writing
- Text format parsing
- Validation
- Interpreter
- C code generation

Sources: [CMakeLists.txt:292-415]()

### Command-Line Tools

When `BUILD_TOOLS` is enabled, WABT builds several command-line tools:

| Tool | Description |
|------|-------------|
| wat2wasm | Convert WebAssembly text format to binary |
| wasm2wat | Convert WebAssembly binary to text format |
| wasm-objdump | Display information about WebAssembly binaries |
| wasm-interp | Interpret WebAssembly modules |
| wasm2c | Convert WebAssembly to C code |
| wasm-decompile | Decompile WebAssembly to readable C-like code |
| wasm-validate | Validate WebAssembly binaries |
| wast2json | Convert WebAssembly spec test format to JSON |
| wasm-strip | Remove sections from WebAssembly binaries |
| wasm-stats | Display statistics about WebAssembly binaries |

Sources: [CMakeLists.txt:538-643]()

## Testing

When `BUILD_TESTS` is enabled, WABT builds and configures tests using Python and Google Test:

```mermaid
flowchart TD
    A["Testing Configuration"] --> B{"USE_SYSTEM_GTEST"}
    B -->|ON| C["Use System GTest"]
    B -->|OFF| D["Build GTest from source"]
    
    A --> E["Configure Test Targets"]
    E --> F["run-tests (all tests)"]
    E --> G["run-unittests (C++ unit tests)"]
    E --> H["run-c-api-tests (C API tests)"]
    
    F --> I["check (all test targets)"]
    G --> I
    H --> I
```

The test runner can be configured with environment variables like `WASM2C_CFLAGS` to customize testing behavior.

Sources: [CMakeLists.txt:656-787]()

## Installation

When `WABT_INSTALL_RULES` is enabled, CMake configures installation rules for:
- Executable tools
- Libraries
- Header files
- Man pages (on Unix systems)
- CMake configuration files for integration with other projects

Sources: [CMakeLists.txt:793-877]()

## CMake Integration

WABT can be integrated into other CMake projects using `find_package`:

```cmake
find_package(wabt REQUIRED)
target_link_libraries(your_target wabt::wabt)
```

WABT provides the following targets:
- `wabt::wabt` - The main WABT library
- `wabt::wasm-rt-impl` - Runtime implementation for wasm2c-generated code

Sources: [CMakeLists.txt:845-877]()

## Example Usage

Here are examples of common CMake configurations for WABT:

1. Basic debug build:
```bash
cmake -S /path/to/wabt -B build -DCMAKE_BUILD_TYPE=Debug
```

2. Release build with WASI support:
```bash
cmake -S /path/to/wabt -B build -DCMAKE_BUILD_TYPE=Release -DWITH_WASI=ON
```

3. Build without tests for embedding in another project:
```bash
cmake -S /path/to/wabt -B build -DBUILD_TESTS=OFF -DBUILD_TOOLS=OFF
```

4. Build with sanitizers for debugging:
```bash
cmake -S /path/to/wabt -B build -DUSE_ASAN=ON -DCMAKE_BUILD_TYPE=Debug
```

Sources: [README.md:96-114](), [CMakeLists.txt:61-77]()

---

# Page: Building with Emscripten

# Building with Emscripten

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gen-emscripten-exported-json.py](scripts/gen-emscripten-exported-json.py)
- [scripts/sha256sum.py](scripts/sha256sum.py)
- [src/config.cc](src/config.cc)
- [src/emscripten-helpers.cc](src/emscripten-helpers.cc)
- [src/tools/wasm-validate.cc](src/tools/wasm-validate.cc)
- [src/tools/wasm2wat.cc](src/tools/wasm2wat.cc)
- [src/tools/wast2json.cc](src/tools/wast2json.cc)
- [src/tools/wat-desugar.cc](src/tools/wat-desugar.cc)
- [src/tools/wat2wasm.cc](src/tools/wat2wasm.cc)
- [test/gen-spec-wast.py](test/gen-spec-wast.py)

</details>



This document describes how to build the WebAssembly Binary Toolkit (WABT) with Emscripten, allowing you to run WABT tools directly in a web browser. By compiling WABT to WebAssembly using Emscripten, you can integrate WebAssembly text format processing, validation, and transformation capabilities into web applications without requiring users to install native executables.

For information about the standard build process for native executables, see [CMake Configuration](#4.1).

## Prerequisites

Before building WABT with Emscripten, you'll need:

1. **Emscripten SDK (emsdk)** - The toolchain to compile C/C++ to WebAssembly
2. **CMake** (version 3.8 or later)
3. **Python** (for running build scripts)
4. **Git** (for cloning the repository)

Sources: [scripts/gen-emscripten-exported-json.py:1-38]()

## Build Process Overview

The process of building WABT with Emscripten involves compiling the C++ codebase to WebAssembly and JavaScript, with specialized helper functions to expose WABT functionality to JavaScript.

### Build Process Flow

```mermaid
flowchart TD
    A["Clone WABT Repository"] --> B["Install Emscripten SDK"]
    B --> C["Configure Build with CMake"]
    C --> D["Build WABT Library"]
    D --> E["Generate Exports List"]
    E --> F["Link Final JS/WASM files"]
    F --> G["Include in Web Application"]
    
    classDef process fill:#f5f5f5,stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G process
```

Sources: [scripts/gen-emscripten-exported-json.py:75-101]()

## Detailed Build Instructions

### 1. Set Up Emscripten

First, install and activate the Emscripten SDK:

```bash
# Clone the emsdk repository
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk

# Install and activate the latest SDK
./emsdk install latest
./emsdk activate latest

# Set up the environment variables
source ./emsdk_env.sh  # On Linux/macOS
emsdk_env.bat          # On Windows
```

### 2. Clone and Configure WABT

```bash
# Clone the WABT repository
git clone https://github.com/WebAssembly/wabt
cd wabt

# Create and enter a build directory
mkdir build-emscripten
cd build-emscripten

# Configure the build using CMake with Emscripten
emcmake cmake ..
```

### 3. Build the Library

```bash
# Build the library
emmake make
```

### 4. Generate the Exports List

The build process uses a Python script to generate a list of functions to be exported from the WebAssembly module to JavaScript:

```bash
python ../scripts/gen-emscripten-exported-json.py -o exports.json .
```

This script analyzes the compiled library and generates a JSON file with the names of functions to export.

Sources: [scripts/gen-emscripten-exported-json.py:34-49](), [scripts/gen-emscripten-exported-json.py:77-101]()

### 5. Link the Final Output

The final step is to link everything together with the exports list:

```bash
emcc -o wabt.js libwabt.a --pre-js wabt-pre.js --post-js wabt-post.js \
  -s EXPORTED_FUNCTIONS=@exports.json \
  -s MODULARIZE=1 \
  -s EXPORT_NAME="WABT"
```

## Emscripten Integration Architecture

The integration between WABT and JavaScript is facilitated through a set of C API functions in `emscripten-helpers.cc`, which provide a bridge between JavaScript and the C++ codebase.

```mermaid
flowchart LR
    subgraph "JavaScript Environment"
        JS["JavaScript Code"]
        WABT_JS["Emscripten-generated JS Glue"]
    end
    
    subgraph "WebAssembly Module"
        WABT_WASM["WABT Code (WASM)"]
        Helpers["Emscripten Helpers"]
    end
    
    JS <--> WABT_JS
    WABT_JS <--> Helpers
    Helpers <--> WABT_WASM
    
    classDef js fill:#f5f5f5,stroke:#333,stroke-width:1px
    classDef wasm fill:#f5f5f5,stroke:#333,stroke-width:1px
    class JS,WABT_JS js
    class WABT_WASM,Helpers wasm
```

Sources: [src/emscripten-helpers.cc:1-50](), [src/emscripten-helpers.cc:77-401]()

## Emscripten Helper Functions

The `emscripten-helpers.cc` file contains C API functions that are exposed to JavaScript. These functions provide the interface for JavaScript to interact with WABT functionality.

| Function Group | Purpose | Example Functions |
|----------------|---------|-------------------|
| Features Management | Create and configure WebAssembly feature flags | `wabt_new_features`, `wabt_destroy_features` |
| Parsing | Parse WebAssembly text format | `wabt_parse_wat`, `wabt_parse_wast` |
| Binary Reading | Read WebAssembly binary format | `wabt_read_binary` |
| Validation | Validate WebAssembly modules | `wabt_validate_module`, `wabt_validate_script` |
| Binary Writing | Write modules to binary format | `wabt_write_binary_module` |
| Text Writing | Write modules to text format | `wabt_write_text_module` |
| Name Handling | Apply and generate names | `wabt_apply_names_module`, `wabt_generate_names_module` |
| Memory Management | Clean up resources | `wabt_destroy_module`, `wabt_destroy_output_buffer` |

Sources: [src/emscripten-helpers.cc:79-98](), [src/emscripten-helpers.cc:106-210](), [src/emscripten-helpers.cc:211-399]()

## C API Structures

Several C structures are defined to handle results from operations:

| Structure | Purpose |
|-----------|---------|
| `WabtParseWatResult` | Holds the result of parsing a WAT file |
| `WabtReadBinaryResult` | Holds the result of reading a binary WASM file |
| `WabtWriteModuleResult` | Holds the result of writing a module to binary or text |
| `WabtWriteScriptResult` | Holds the result of writing a spec script |

Sources: [src/emscripten-helpers.cc:49-75](), [src/emscripten-helpers.cc:286-399]()

## Using WABT in a Web Application

After building WABT with Emscripten, you can include it in a web application:

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>WABT Demo</title>
  <script src="wabt.js"></script>
</head>
<body>
  <script>
    // Initialize WABT
    WABT().then(function(wabt) {
      // Parse a WAT string to a WASM module
      const watString = '(module (func (export "addTwo") (param i32 i32) (result i32) local.get 0 local.get 1 i32.add))';
      
      // Create errors object and lexer
      const errors = wabt.wabt_new_errors();
      const features = wabt.wabt_new_features();
      const lexer = wabt.wabt_new_wast_buffer_lexer("example.wat", watString, watString.length, errors);
      
      // Parse the WAT file
      const parseResult = wabt.wabt_parse_wat(lexer, features, errors);
      
      if (wabt.wabt_parse_wat_result_get_result(parseResult) === 0) { // 0 = Result::Ok
        // Get the parsed module
        const module = wabt.wabt_parse_wat_result_release_module(parseResult);
        
        // Validate the module
        if (wabt.wabt_validate_module(module, features, errors) === 0) {
          // Write the module to binary format
          const writeResult = wabt.wabt_write_binary_module(module, true, true, false, true);
          
          if (wabt.wabt_write_module_result_get_result(writeResult) === 0) {
            // Get the binary output
            const outputBuffer = wabt.wabt_write_module_result_release_output_buffer(writeResult);
            const size = wabt.wabt_output_buffer_get_size(outputBuffer);
            const dataPtr = wabt.wabt_output_buffer_get_data(outputBuffer);
            
            // Create a Uint8Array from the output buffer
            const binary = new Uint8Array(wabt.HEAPU8.buffer, dataPtr, size);
            console.log("WebAssembly binary generated successfully!");
            
            // Clean up
            wabt.wabt_destroy_output_buffer(outputBuffer);
          }
          
          wabt.wabt_destroy_write_module_result(writeResult);
        }
        
        // Clean up
        wabt.wabt_destroy_module(module);
      }
      
      // Clean up
      wabt.wabt_destroy_parse_wat_result(parseResult);
      wabt.wabt_destroy_wast_lexer(lexer);
      wabt.wabt_destroy_features(features);
      wabt.wabt_destroy_errors(errors);
    });
  </script>
</body>
</html>
```

Sources: [src/emscripten-helpers.cc:106-115](), [src/emscripten-helpers.cc:147-153](), [src/emscripten-helpers.cc:211-246]()

## Function Export Process

The `gen-emscripten-exported-json.py` script automates the process of identifying functions that need to be exported from the WebAssembly module:

```mermaid
flowchart TD
    A["Find libwabt.a and emscripten-helpers files"]
    B["Run llvm-nm to extract symbols"]
    C["Filter for 'T' type symbols (defined functions)"]
    D["Prepend underscore to function names"]
    E["Write JSON list of exported functions"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    classDef step fill:#f5f5f5,stroke:#333,stroke-width:1px
    class A,B,C,D,E step
```

The script:
1. Locates important object files in the build directory
2. Uses `llvm-nm` to extract symbol information
3. Filters for function symbols (type 'T')
4. Prepends an underscore to each name (required by Emscripten)
5. Outputs a JSON list of function names to be exported

Sources: [scripts/gen-emscripten-exported-json.py:34-76](), [scripts/gen-emscripten-exported-json.py:92-101]()

## Performance Considerations

When building WABT with Emscripten for web deployment, consider the following:

1. **File Size** - The compiled WebAssembly and JavaScript glue code can be large. Consider enabling optimizations and code splitting where appropriate.

2. **Memory Usage** - WebAssembly operates within a fixed memory model. Be mindful of memory usage when processing large files.

3. **Initialization Time** - Loading and initializing the WABT library takes time. Consider loading it asynchronously.

4. **Threading** - WebAssembly threading support varies across browsers. For CPU-intensive operations, consider using Web Workers.

5. **Error Handling** - The C API functions return error codes and messages that need to be properly handled in JavaScript.

Sources: [src/emscripten-helpers.cc:211-248](), [src/emscripten-helpers.cc:257-281]()

## Summary

Building WABT with Emscripten enables the use of powerful WebAssembly tools directly in web browsers. Through a carefully designed C API in `emscripten-helpers.cc` and automated export list generation, WABT's functionality becomes accessible to JavaScript. This opens up possibilities for in-browser WebAssembly development tools, educational platforms, and other web applications that need to work with WebAssembly.

The build process involves standard Emscripten toolchain steps, with additional WABT-specific steps for generating exports and linking the final output. The resulting JavaScript API provides comprehensive access to WABT's capabilities while maintaining good performance characteristics.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/wabt/binary.h](include/wabt/binary.h)
- [test/README.md](test/README.md)
- [test/binary/unrecognized-layer.txt](test/binary/unrecognized-layer.txt)
- [test/binary/unsupported-component.txt](test/binary/unsupported-component.txt)
- [test/find_exe.py](test/find_exe.py)
- [test/gen-spec-js.py](test/gen-spec-js.py)
- [test/gen-wasm.py](test/gen-wasm.py)
- [test/run-roundtrip.py](test/run-roundtrip.py)
- [test/run-tests.py](test/run-tests.py)
- [test/spec/binary-leb128.txt](test/spec/binary-leb128.txt)
- [test/spec/binary.txt](test/spec/binary.txt)
- [test/spec/data.txt](test/spec/data.txt)
- [test/spec/elem.txt](test/spec/elem.txt)
- [test/spec/exception-handling/binary.txt](test/spec/exception-handling/binary.txt)
- [test/spec/extended-const/data.txt](test/spec/extended-const/data.txt)
- [test/spec/extended-const/elem.txt](test/spec/extended-const/elem.txt)
- [test/spec/extended-const/global.txt](test/spec/extended-const/global.txt)
- [test/spec/global.txt](test/spec/global.txt)
- [test/spec/labels.txt](test/spec/labels.txt)
- [test/spec/left-to-right.txt](test/spec/left-to-right.txt)
- [test/spec/memory64/binary.txt](test/spec/memory64/binary.txt)
- [test/spec/multi-memory/binary.txt](test/spec/multi-memory/binary.txt)
- [test/spec/multi-memory/data.txt](test/spec/multi-memory/data.txt)
- [test/spec/relaxed-simd/relaxed_laneselect.txt](test/spec/relaxed-simd/relaxed_laneselect.txt)
- [test/spec/select.txt](test/spec/select.txt)
- [test/spec/switch.txt](test/spec/switch.txt)
- [test/spec/unreachable.txt](test/spec/unreachable.txt)
- [test/spec/unreached-valid.txt](test/spec/unreached-valid.txt)
- [test/update-spec-tests.py](test/update-spec-tests.py)
- [test/utils.py](test/utils.py)
- [test/wasm2c/spec/elem.txt](test/wasm2c/spec/elem.txt)
- [test/wasm2c/spec/extended-const/elem.txt](test/wasm2c/spec/extended-const/elem.txt)

</details>



This document describes the testing infrastructure used in the WebAssembly Binary Toolkit (WABT). It covers how tests are organized, executed, and how to create new tests. The testing framework is designed to be flexible, supporting various test types including tool tests, specification tests, roundtrip tests, and interpreter tests.

## Overview

The WABT testing system uses a custom Python-based test runner that executes test cases defined in text files. Each test file specifies the tool to run, input data, and expected outputs. The system supports a wide range of test types and can run tests in parallel for better performance.

```mermaid
flowchart TB
    subgraph "Test System Components"
        TestRunner["Test Runner\n(run-tests.py)"]
        TestFiles["Test Files\n(.txt Format)"]
        TestUtils["Test Utilities\n(utils.py)"]
        FindExe["Executable Finder\n(find_exe.py)"]
        GenWasm["WASM Generator\n(gen-wasm.py)"]
        UpdateSpec["Spec Test Updater\n(update-spec-tests.py)"]
    end

    subgraph "WABT Tools"
        Wat2Wasm["wat2wasm"]
        Wasm2Wat["wasm2wat"]
        WasmInterp["wasm-interp"]
        WasmObjdump["wasm-objdump"]
        SpectestInterp["spectest-interp"]
        OtherTools["Other Tools"]
    end

    TestFiles --> TestRunner
    TestUtils --> TestRunner
    FindExe --> TestRunner
    TestRunner --> WABT["WABT Tools Execution"]
    
    WABT --> Wat2Wasm
    WABT --> Wasm2Wat
    WABT --> WasmInterp
    WABT --> WasmObjdump
    WABT --> SpectestInterp
    WABT --> OtherTools
    
    UpdateSpec --> TestFiles
    GenWasm --> TestFiles
```

Sources: [test/run-tests.py:1-1025](), [test/utils.py:1-174](), [test/find_exe.py:1-114](), [test/gen-wasm.py:1-572](), [test/update-spec-tests.py:1-141]()

## Test Organization

### Test File Format

Each test file follows a specific format with directives, input content, and expected outputs:

```
;;; KEY1: VALUE1A VALUE1B...
;;; KEY2: VALUE2A VALUE2B...
(input (to)
  (the executable))
(;; STDOUT ;;;
expected stdout
;;; STDOUT ;;)
(;; STDERR ;;;
expected stderr
;;; STDERR ;;)
```

The directives (lines starting with `;;;`) define how the test should be executed. The most common directives include:

| Directive | Description |
|-----------|-------------|
| `TOOL` | Specifies a predefined tool configuration |
| `RUN` | Specifies the executable to run |
| `ARGS` | Additional arguments to pass to the executable |
| `ARGS{N}` | Arguments for the Nth `RUN` command (zero-based) |
| `STDIN_FILE` | File to use for STDIN instead of the contents of the test file |
| `ERROR` | Expected return code from the executable (defaults to 0) |
| `SLOW` | Marks the test as slow, increasing its timeout |
| `SKIP` | If defined, this test is skipped |

Sources: [test/run-tests.py:42-161](), [test/README.md:82-115]()

### Test Categories

The tests are organized into different categories based on their purpose:

```mermaid
flowchart LR
    subgraph "Test Categories"
        Format["Format Conversion Tests"]
        Analysis["Analysis Tests"]
        Execution["Execution Tests"]
        Transformation["Transformation Tests"]
        SpecTests["WebAssembly Spec Tests"]
    end
    
    Format --> wat2wasm["wat2wasm (Text → Binary)"]
    Format --> wasm2wat["wasm2wat (Binary → Text)"]
    Format --> wast2json["wast2json (Test Format → JSON)"]
    
    Analysis --> objdump["wasm-objdump (Disassembler)"]
    Analysis --> validate["wasm-validate (Validator)"]
    Analysis --> stats["wasm-stats (Statistics)"]
    
    Execution --> interp["wasm-interp (Interpreter)"]
    Execution --> spectest["spectest-interp (Test Runner)"]
    
    Transformation --> wasm2c["wasm2c (Binary → C)"]
    Transformation --> desugar["wat-desugar (Format Text)"]
    Transformation --> decompile["wasm-decompile (Binary → C-like)"]
    
    SpecTests --> CoreSpec["Core WebAssembly Spec"]
    SpecTests --> ProposalSpec["Proposal Tests"]
```

Sources: [test/run-tests.py:42-161](), [test/README.md:159-191]()

### Directory Structure

Tests are placed in subdirectories under the `test/` directory, with each directory containing tests for specific components or features:

| Directory | Description |
|-----------|-------------|
| `binary/` | Tests for binary files that are impossible to generate via wat2wasm |
| `dump/` | Tests for verbose output of wat2wasm and wasm-objdump |
| `interp/` | Tests for the wasm-interp tool |
| `parse/` | Tests for parsing via the wat2wasm tool |
| `roundtrip/` | Tests for roundtripping (text → binary → text) |
| `spec/` | Official WebAssembly specification tests |
| `typecheck/` | Tests for WAT validation |

Sources: [test/README.md:159-191]()

## Test Runner Architecture

The test runner (`run-tests.py`) is the central component of the testing infrastructure. It manages test discovery, execution, and result reporting.

```mermaid
flowchart TD
    Start[Start run-tests.py] --> ParseArgs["Parse Arguments"]
    ParseArgs --> FindTests["Find Test Files\n(FindTestFiles)"]
    FindTests --> GetInfo["Collect Test Info\n(GetAllTestInfo)"]
    GetInfo --> Decision{"Multi-threaded?"}
    
    Decision -- Yes --> MT["Run Multi-threaded\n(RunMultiThreaded)"]
    Decision -- No --> ST["Run Single-threaded\n(RunSingleThreaded)"]
    
    MT --> Results["Process Test Results\n(HandleTestResult)"]
    ST --> Results
    
    Results --> Report["Generate Report"]
    Report --> End[End]
    
    subgraph "Test Execution"
        Execute["Run Test\n(RunTest)"]
        Command["Build Command\n(GetCommand)"]
        Run["Execute Command\n(Command.Run)"]
        Compare["Compare Outputs\n(TestInfo.Diff)"]
        
        Execute --> Command
        Command --> Run
        Run --> Compare
    end
    
    MT --> Execute
    ST --> Execute
```

Sources: [test/run-tests.py:687-999](), [test/run-tests.py:167-366]()

### Key Components

1. **TestInfo Class**: Parses and stores information about a test.
2. **CommandTemplate Class**: Creates commands to be executed.
3. **Command Class**: Executes commands and captures outputs.
4. **RunResult Class**: Stores and compares execution results.
5. **Status Class**: Tracks test execution progress and results.

Sources: [test/run-tests.py:167-337](), [test/run-tests.py:339-366](), [test/run-tests.py:368-452]()

### Command Execution Flow

When a test is executed:

1. The test file is parsed to extract directives and content.
2. A temporary directory is created for test outputs.
3. Commands are constructed based on the test directives.
4. Commands are executed with appropriate timeout handling.
5. Outputs are captured and compared with expected results.
6. Test results are reported (pass, fail, or skip).

Sources: [test/run-tests.py:618-768](), [test/run-tests.py:254-318]()

## Running Tests

### Basic Usage

The test runner can be invoked directly or through make targets:

```
# Run all tests
make test

# Run tests for a specific build configuration
make test-gcc-debug

# Run directly with python
test/run-tests.py
```

You can specify test patterns to run a subset of tests:

```
# Run specific tests matching a pattern
test/run-tests.py interp/binary

# Run with verbose output
test/run-tests.py -v
```

Sources: [test/README.md:12-59](), [test/run-tests.py:896-965]()

### Command-line Options

The test runner supports various command-line options:

| Option | Description |
|--------|-------------|
| `-a, --arg` | Additional arguments to pass to executables |
| `--bindir` | Directory to search for executables |
| `-v, --verbose` | Print more diagnostic messages |
| `-f, --fail-fast` | Exit on first failure |
| `-j, --jobs` | Number of jobs to use (parallel execution) |
| `-t, --timeout` | Per-test timeout in seconds |
| `-r, --rebase` | Rebase test outputs (update expected outputs) |
| `-p, --print-cmd` | Print the commands being run |
| `--no-roundtrip` | Skip roundtrip.py tests |

Sources: [test/run-tests.py:896-965](), [test/README.md:30-59]()

## Creating Tests

### Writing New Test Files

To create a new test:

1. Create a `.txt` file in the appropriate test directory.
2. Add directives using the `;;; KEY: VALUE` syntax.
3. Add the test input content.
4. Add expected stdout/stderr (optional when using rebase).

Example of a simple test:

```
;;; TOOL: wat2wasm
(module
  (func $add (param $a i32) (param $b i32) (result i32)
    local.get $a
    local.get $b
    i32.add)
  (export "add" (func $add))
)
```

Sources: [test/README.md:192-240]()

### Rebasing Tests

If you create a test without expected outputs, or if the expected outputs change, you can use the rebase feature to automatically update them:

```
# Run a test and update expected outputs
test/run-tests.py my-test -r
```

This will run the test and update the expected stdout/stderr in the test file.

Sources: [test/README.md:227-240](), [test/run-tests.py:596-610](), [test/run-tests.py:772-788]()

## Predefined Test Tools

The testing infrastructure includes several predefined tool configurations that set up the appropriate commands and arguments for common testing scenarios.

```mermaid
flowchart TB
    subgraph "Test Tools Configuration"
        TestTools["TOOLS Dictionary"]
        
        subgraph "Binary Processing Tools"
            wat2wasm["wat2wasm"]
            wast2json["wast2json"]
            wat-desugar["wat-desugar"]
        end
        
        subgraph "Analysis Tools"
            run-objdump["run-objdump"]
            run-objdump-spec["run-objdump-spec"]
            run-stats["run-stats"]
        end
        
        subgraph "Execution Tools"
            run-interp["run-interp"]
            run-interp-spec["run-interp-spec"]
            run-interp-wasi["run-interp-wasi"]
        end
        
        subgraph "Roundtrip Tools"
            run-roundtrip["run-roundtrip"]
        end
        
        subgraph "Code Generation Tools"
            run-gen-wasm["run-gen-wasm"]
            run-gen-wasm-interp["run-gen-wasm-interp"]
            run-wasm2c["run-wasm2c"]
            run-spec-wasm2c["run-spec-wasm2c"]
            run-wasm-decompile["run-wasm-decompile"]
        end
    end
    
    TestTools --> Binary["Binary Processing Tools"]
    TestTools --> Analysis["Analysis Tools"]
    TestTools --> Execution["Execution Tools"]
    TestTools --> Roundtrip["Roundtrip Tools"]
    TestTools --> CodeGen["Code Generation Tools"]
    
    Binary --> wat2wasm
    Binary --> wast2json
    Binary --> wat-desugar
    
    Analysis --> run-objdump
    Analysis --> run-objdump-spec
    Analysis --> run-stats
    
    Execution --> run-interp
    Execution --> run-interp-spec
    Execution --> run-interp-wasi
    
    Roundtrip --> run-roundtrip
    
    CodeGen --> run-gen-wasm
    CodeGen --> run-gen-wasm-interp
    CodeGen --> run-wasm2c
    CodeGen --> run-spec-wasm2c
    CodeGen --> run-wasm-decompile
```

Sources: [test/run-tests.py:42-161](), [test/README.md:117-157]()

### Common Tool Configurations

| Tool | Description |
|------|-------------|
| `wat2wasm` | Parse a WAT file and convert it to WASM |
| `wast2json` | Parse a WAST file and convert it to JSON and WASM files |
| `run-roundtrip` | Convert WAT to WASM, then back to WAT, then to WASM again |
| `run-interp` | Run a module in the WASM interpreter |
| `run-interp-spec` | Run spec tests with the interpreter |
| `run-objdump` | Run wasm-objdump on a WASM file |
| `run-wasm2c` | Convert WASM to C source code |
| `run-gen-wasm` | Generate WASM from test description language |

Sources: [test/run-tests.py:42-161](), [test/README.md:117-157]()

## WebAssembly Specification Tests

WABT includes tests from the official WebAssembly specification test suite. These tests validate that WABT tools correctly implement the WebAssembly specification.

### Spec Test Integration

Spec tests are maintained in a separate repository and included as a submodule in WABT. They are automatically processed to work with WABT's testing infrastructure.

The script `update-spec-tests.py` is used to:
1. Find all spec tests in the WebAssembly test suite
2. Create corresponding test files in WABT's `test/spec/` directory
3. Configure each test to use the appropriate WABT tool

Sources: [test/update-spec-tests.py:1-141]()

### Running Spec Tests

Spec tests can be run like any other test:

```
# Run all spec tests
test/run-tests.py spec

# Run a specific spec test
test/run-tests.py spec/binary
```

For proposals that aren't fully implemented in the main branch, older snapshots of the spec tests may be used.

Sources: [test/update-spec-tests.py:86-134](), [test/spec/binary.txt:1-238]()

## Testing Advanced Features

### Testing Binary Generation

For testing complex binary features, the test system includes a specialized tool (`gen-wasm.py`) that can generate binary WASM files from a text description. This is useful for testing edge cases and error handling in the binary format.

```
;;; TOOL: run-gen-wasm
magic
version
section "Type" {
  leb_u32(1)
  function {
    leb_u32(0) ; param count
    leb_u32(1) ; result count
    i32        ; result type
  }
}
```

Sources: [test/gen-wasm.py:1-572]()

### Testing Roundtrip Conversions

Roundtrip tests validate that converting from text to binary and back preserves semantics:

```
;;; TOOL: run-roundtrip
(module
  (func $add (param $a i32) (param $b i32) (result i32)
    local.get $a
    local.get $b
    i32.add)
)
```

The `run-roundtrip.py` script:
1. Converts the input WAT to WASM using `wat2wasm`
2. Converts the WASM back to WAT using `wasm2wat`
3. Converts the new WAT to WASM again
4. Compares the two WASM files to ensure they are identical

Sources: [test/run-roundtrip.py:1-200]()

### Testing Interpreter Features

Interpreter tests verify that WASM code executes correctly using WABT's interpreter:

```
;;; TOOL: run-interp
(module
  (func (export "add") (param i32 i32) (result i32)
    local.get 0
    local.get 1
    i32.add)
)
(;; STDOUT ;;;
add(1, 2) => i32:3
;;; STDOUT ;;)
```

The interpreter tests can verify both successful execution and proper error handling.

Sources: [test/run-tests.py:86-90]()

## Conclusion

WABT's testing infrastructure provides a comprehensive framework for testing all aspects of WebAssembly tools. The flexible test format and various predefined tool configurations make it easy to write tests for different components and features. The system also integrates with the official WebAssembly specification tests to ensure compatibility with the standard.

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/README.md](test/README.md)
- [test/find_exe.py](test/find_exe.py)
- [test/gen-spec-js.py](test/gen-spec-js.py)
- [test/gen-wasm.py](test/gen-wasm.py)
- [test/run-roundtrip.py](test/run-roundtrip.py)
- [test/run-tests.py](test/run-tests.py)
- [test/update-spec-tests.py](test/update-spec-tests.py)
- [test/utils.py](test/utils.py)

</details>



## Purpose and Scope

This document describes the test framework used by the WebAssembly Binary Toolkit (WABT). The framework allows developers to write and run tests for WABT tools such as `wat2wasm`, `wasm2wat`, `wasm-interp`, and others. It covers how tests are structured, how to run them, and how to create new ones. For information about the WebAssembly specification tests specifically, see [WebAssembly Specification Tests](#5.2).

## Test Framework Architecture

The WABT test framework is built around a Python-based test runner that executes test files with a custom format. The test runner parses these files, executes commands, and verifies outputs against expected results.

### Test Framework Components

```mermaid
flowchart TD
    subgraph "Test Framework Core"
        RunTests["run-tests.py"]
        TestInfo["TestInfo Class"]
        CommandTemplate["CommandTemplate Class"]
        TestResult["TestResult Class"]
    end

    subgraph "Test Files"
        TestFiles[".txt Test Files"]
    end

    subgraph "Helper Utilities"
        Utils["utils.py"]
        FindExe["find_exe.py"]
        GenWasm["gen-wasm.py"]
        RunRoundtrip["run-roundtrip.py"]
    end

    subgraph "WABT Executables"
        Wat2Wasm["wat2wasm"]
        Wasm2Wat["wasm2wat"]
        WasmInterp["wasm-interp"]
        OtherTools["Other Tools"]
    end

    TestFiles --> RunTests
    RunTests --> TestInfo
    RunTests --> CommandTemplate
    TestInfo --> CommandTemplate
    CommandTemplate --> TestResult
    RunTests --> Utils
    RunTests --> FindExe
    FindExe --> Wat2Wasm
    FindExe --> Wasm2Wat
    FindExe --> WasmInterp
    FindExe --> OtherTools
    RunTests --> GenWasm
    RunTests --> RunRoundtrip
```

Sources: [test/run-tests.py:32-41](), [test/run-tests.py:368-383](), [test/run-tests.py:339-366](), [test/run-tests.py:214-252](), [test/find_exe.py:26-30]()

### Test Execution Flow

```mermaid
flowchart TD
    Start["Start run-tests.py"] --> FindTests["Find Test Files"]
    FindTests --> ParseTests["Parse Test Files\ninto TestInfo objects"]
    ParseTests --> PrepareTests["Prepare Tests\n(skip/roundtrip)"]
    PrepareTests --> RunMode{"Run Mode"}
    RunMode -- "Single Thread" --> RunSingle["RunSingleThreaded()"]
    RunMode -- "Multi Thread" --> RunMulti["RunMultiThreaded()"]
    
    RunSingle --> RunTest["RunTest()\n(for each test)"]
    RunMulti --> RunTest
    
    RunTest --> CreateInput["Create Input File"]
    CreateInput --> ExecuteCommands["Execute Commands"]
    ExecuteCommands --> CompareResults["Compare Results\nwith Expected"]
    CompareResults --> ReportResult["Report Result\n(pass/fail/skip)"]
    ReportResult --> Next{"More Tests?"}
    Next -- Yes --> RunTest
    Next -- No --> GenerateSummary["Generate Summary"]
    GenerateSummary --> End["End"]
```

Sources: [test/run-tests.py:724-770](), [test/run-tests.py:847-864](), [test/run-tests.py:867-887](), [test/run-tests.py:972-1015]()

## Test File Format

Tests are written as text files with the `.txt` extension. Each test file contains directives, input data, and expected output.

### Basic Structure

```
;;; KEY1: VALUE1A VALUE1B...
;;; KEY2: VALUE2A VALUE2B...
(input (to)
  (the executable))
(;; STDOUT ;;;
expected stdout
;;; STDOUT ;;)
(;; STDERR ;;;
expected stderr
;;; STDERR ;;)
```

The test runner parses these files, extracts directives (lines starting with `;;;`), and uses them to configure how the test should be run.

Sources: [test/run-tests.py:510-573](), [test/README.md:82-96]()

### Test Directives

The following directives can be used in test files:

| Directive | Description |
|-----------|-------------|
| `TOOL` | Specifies a preconfigured tool (e.g., `wat2wasm`, `run-interp`) |
| `RUN` | The executable to run (defaults to `wat2wasm`) |
| `ARGS` | Additional arguments to pass to the executable |
| `ARGS{N}` | Arguments for the Nth `RUN` command (zero-based) |
| `STDIN_FILE` | File to use for STDIN instead of test file contents |
| `ERROR` | Expected return value (defaults to 0) |
| `SLOW` | Indicates the test needs increased timeout |
| `SKIP` | Indicates the test should be skipped |
| `ENV` | Environment variables to set |
| `VERBOSE-ARGS` | Extra arguments that are added when verbose mode is enabled |

Sources: [test/run-tests.py:42-161](), [test/README.md:102-115]()

## Predefined Tool Configurations

The test framework provides several predefined tool configurations that can be used with the `TOOL` directive:

```mermaid
flowchart LR
    subgraph "Test Tools"
        wat2wasm["wat2wasm\nParse & validate .wat"]
        wast2json["wast2json\nConvert .wast to JSON"]
        run_objdump["run-objdump\nGenerate & disassemble .wasm"]
        run_roundtrip["run-roundtrip\nConvert .wat → .wasm → .wat"]
        run_interp["run-interp\nRun interpreter on module"]
        run_interp_spec["run-interp-spec\nRun spec tests in interpreter"]
        run_gen_wasm["run-gen-wasm\nGenerate & validate binary"]
        run_stats["run-stats\nDisplay statistics"]
        run_wasm2c["run-wasm2c\nConvert to C code"]
        run_wasm_decompile["run-wasm-decompile\nDecompile to C-like code"]
    end
    
    TestFile["Test File"] --> ToolDirective[";;; TOOL: <tool>"]
    ToolDirective --> wat2wasm
    ToolDirective --> wast2json
    ToolDirective --> run_objdump
    ToolDirective --> run_roundtrip
    ToolDirective --> run_interp
    ToolDirective --> run_interp_spec
    ToolDirective --> run_gen_wasm
    ToolDirective --> run_stats
    ToolDirective --> run_wasm2c
    ToolDirective --> run_wasm_decompile
```

Sources: [test/run-tests.py:42-161](), [test/README.md:117-156]()

## Running Tests

### Command-Line Interface

The test runner provides a flexible command-line interface:

```
$ test/run-tests.py [options] [patterns]
```

Key options include:

| Option | Description |
|--------|-------------|
| `-v`, `--verbose` | Print more diagnostic messages |
| `-o`, `--out-dir` | Directory for output files |
| `-l`, `--list` | List all tests without running them |
| `-r`, `--rebase` | Update expected output for tests |
| `-j`, `--jobs` | Number of processes to use (default is CPU count / 2) |
| `--bindir` | Directory to search for executables |
| `--no-roundtrip` | Disable roundtrip testing |
| `-f`, `--fail-fast` | Stop after first failure |
| `--stop-interactive` | Enter interactive mode on failures |

Sources: [test/run-tests.py:899-933](), [test/README.md:31-80]()

### Test Discovery and Filtering

Tests are discovered recursively under the `test/` directory. You can run specific tests by providing patterns:

```
$ test/run-tests.py expr*const*i32  # Runs all tests matching this pattern
```

The test runner will find all `.txt` files that match the pattern and run them as tests.

Sources: [test/run-tests.py:687-700](), [test/README.md:36-59]()

## Test Execution Process

### TestInfo and Command Execution

The test framework uses several key classes to manage test execution:

1. `TestInfo`: Parses test files and extracts test configuration
2. `CommandTemplate`: Represents a command to be executed
3. `Command`: A concrete command with arguments
4. `TestResult`: Collects results from command execution
5. `Status`: Tracks overall test execution status

```mermaid
sequenceDiagram
    participant Runner as "run-tests.py"
    participant Info as "TestInfo"
    participant CmdTemplate as "CommandTemplate"
    participant Cmd as "Command"
    participant Result as "TestResult"
    
    Runner->>Info: Parse(test_file)
    Info->>Info: Extract directives
    Info->>Info: Create input file
    Runner->>Runner: RunTest(info)
    Runner->>CmdTemplate: GetCommand(variables)
    CmdTemplate->>Cmd: Create command
    Runner->>Cmd: Run(cwd, timeout)
    Cmd->>Result: Create result
    Result->>Runner: Return result
    Runner->>Runner: Diff output vs expected
    Runner->>Runner: Report pass/fail
```

Sources: [test/run-tests.py:214-252](), [test/run-tests.py:254-318](), [test/run-tests.py:339-366](), [test/run-tests.py:724-770]()

### Test Variables and Substitution

When executing commands, the framework performs variable substitution to configure paths and arguments:

| Variable | Description |
|----------|-------------|
| `%(in_file)s` | Path to the test input file |
| `%(out_dir)s` | Directory for test output |
| `%(temp_file)s` | Base path for temporary files |
| `%(bindir)s` | Directory containing WABT executables |

These variables are substituted into command templates, allowing tests to reference files and executables without hardcoding paths.

Sources: [test/run-tests.py:731-751](), [test/run-tests.py:235-252]()

## Writing New Tests

### Creating a Basic Test

To create a new test:

1. Create a `.txt` file in the appropriate test subdirectory
2. Add directives for the test configuration
3. Add the WebAssembly code to be tested
4. Run the test with the `-r` flag to automatically capture expected output

Example of a simple test file:

```
;;; TOOL: wat2wasm
(module
  (func (export "add") (param i32 i32) (result i32)
    local.get 0
    local.get 1
    i32.add))
```

Sources: [test/README.md:192-240]()

### Recommended Test Structure

When writing tests:

- Place tests in appropriate subdirectories based on what they test
- Use meaningful names that describe what the test is checking
- For negative tests (expected to fail), use filenames starting with `bad-`
- Try to test one specific thing per test

Sources: [test/README.md:159-190](), [test/README.md:194-196]()

## Advanced Testing Features

### Roundtrip Testing

Roundtrip testing converts WebAssembly text to binary and back to text, ensuring the conversions are lossless:

```mermaid
flowchart LR
    Wat["Original .wat"] -->|wat2wasm| Wasm1[".wasm (1)"]
    Wasm1 -->|wasm2wat| Wat2[".wat (2)"]
    Wat2 -->|wat2wasm| Wasm2[".wasm (3)"]
    Wasm1 -.Compare.-> Wasm2
```

The framework automatically runs roundtrip tests when using the `--roundtrip` flag (enabled by default). It creates roundtrip variants of each test that uses compatible tools.

Sources: [test/run-tests.py:385-414](), [test/run-tests.py:976-986](), [test/run-roundtrip.py:58-80]()

### Special Test Types

The framework supports several specialized test types:

1. **Spec tests**: Tests from the WebAssembly specification
2. **Binary tests**: Tests for binary file reading robustness
3. **Generation tests**: Tests that generate WebAssembly binary files
4. **Decompile tests**: Tests for the decompiler functionality

These specialized tests may use additional helper scripts like `gen-wasm.py` and `gen-spec-js.py`.

Sources: [test/README.md:169-189](), [test/gen-wasm.py:537-545](), [test/gen-spec-js.py:365-441]()

## Test Directory Structure

The `test/` directory contains subdirectories organized by testing purpose:

| Directory | Purpose |
|-----------|---------|
| `binary/` | Tests for binary file reading |
| `desugar/` | Tests for the `wat-desugar` tool |
| `dump/` | Tests for `wat2wasm` verbose output and `wasm-objdump` |
| `interp/` | Tests for the WebAssembly interpreter |
| `parse/` | Tests for parsing via `wat2wasm` |
| `roundtrip/` | Tests for text-binary-text roundtripping |
| `spec/` | WebAssembly specification tests |
| `typecheck/` | Tests for validation in `wat2wasm` |

The directory structure serves mainly for organization; any test can be placed in any directory as long as it has a `.txt` extension.

Sources: [test/README.md:159-190](), [test/update-spec-tests.py:22-28]()

## Conclusion

The WABT test framework provides a flexible, extensible way to test WebAssembly tools. With its simple text-based format and powerful execution engine, it supports a wide variety of testing scenarios, from basic functionality to complex specification tests.

---

# Page: WebAssembly Specification Tests

# WebAssembly Specification Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/wabt/binary.h](include/wabt/binary.h)
- [test/binary/unrecognized-layer.txt](test/binary/unrecognized-layer.txt)
- [test/binary/unsupported-component.txt](test/binary/unsupported-component.txt)
- [test/spec/address.txt](test/spec/address.txt)
- [test/spec/binary-leb128.txt](test/spec/binary-leb128.txt)
- [test/spec/binary.txt](test/spec/binary.txt)
- [test/spec/call_indirect.txt](test/spec/call_indirect.txt)
- [test/spec/data.txt](test/spec/data.txt)
- [test/spec/elem.txt](test/spec/elem.txt)
- [test/spec/exception-handling/binary.txt](test/spec/exception-handling/binary.txt)
- [test/spec/exports.txt](test/spec/exports.txt)
- [test/spec/extended-const/data.txt](test/spec/extended-const/data.txt)
- [test/spec/extended-const/elem.txt](test/spec/extended-const/elem.txt)
- [test/spec/extended-const/global.txt](test/spec/extended-const/global.txt)
- [test/spec/func_ptrs.txt](test/spec/func_ptrs.txt)
- [test/spec/global.txt](test/spec/global.txt)
- [test/spec/imports.txt](test/spec/imports.txt)
- [test/spec/labels.txt](test/spec/labels.txt)
- [test/spec/left-to-right.txt](test/spec/left-to-right.txt)
- [test/spec/linking.txt](test/spec/linking.txt)
- [test/spec/memory.txt](test/spec/memory.txt)
- [test/spec/memory64/binary.txt](test/spec/memory64/binary.txt)
- [test/spec/multi-memory/binary.txt](test/spec/multi-memory/binary.txt)
- [test/spec/multi-memory/data.txt](test/spec/multi-memory/data.txt)
- [test/spec/names.txt](test/spec/names.txt)
- [test/spec/relaxed-simd/relaxed_laneselect.txt](test/spec/relaxed-simd/relaxed_laneselect.txt)
- [test/spec/select.txt](test/spec/select.txt)
- [test/spec/start.txt](test/spec/start.txt)
- [test/spec/switch.txt](test/spec/switch.txt)
- [test/spec/unreachable.txt](test/spec/unreachable.txt)
- [test/spec/unreached-valid.txt](test/spec/unreached-valid.txt)
- [test/wasm2c/spec/elem.txt](test/wasm2c/spec/elem.txt)
- [test/wasm2c/spec/extended-const/elem.txt](test/wasm2c/spec/extended-const/elem.txt)

</details>



This page documents the WebAssembly specification test system used in WABT (WebAssembly Binary Toolkit). The specification tests ensure that WABT correctly implements the official WebAssembly specification and serve as a comprehensive validation suite for the toolkit. For information about the general testing infrastructure, see [Test Framework](#5.1).

## Purpose and Role

The WebAssembly specification tests validate that WABT's implementation correctly follows the WebAssembly specification. These tests are crucial for ensuring compatibility and correctness of all WebAssembly operations processed by WABT's tools.

The tests are sourced from the official WebAssembly specification test suite (located in `third_party/testsuite/`) and cover the entire range of WebAssembly features, from basic instructions to complex module structures.

## Test Structure and Organization

### Test File Organization

```mermaid
flowchart TD
    A["Specification Tests"] --> B["Core Tests"]
    A --> C["Proposal Tests"]
    
    B --> D["Binary Format"]
    B --> E["Memory Operations"]
    B --> F["Function Calls"]
    B --> G["Control Flow"]
    B --> H["Other Core Features"]
    
    C --> I["multi-memory/"]
    C --> J["exception-handling/"]
    C --> K["memory64/"]
    C --> L["extended-const/"]
    C --> M["relaxed-simd/"]
    
    D --> N["binary.wast"]
    E --> O["memory.wast"]
    F --> P["call_indirect.wast"]
    G --> Q["block.wast"]
    H --> R["...other test files"]
```

Sources:
- [test/spec/memory.txt](test/spec/memory.txt)
- [test/spec/binary.txt](test/spec/binary.txt)
- [test/spec/call_indirect.txt](test/spec/call_indirect.txt)
- [test/spec/multi-memory/binary.txt](test/spec/multi-memory/binary.txt)
- [test/spec/exception-handling/binary.txt](test/spec/exception-handling/binary.txt)

### Test Assertion Types

The `.wast` test files contain various assertion types that verify different aspects of WebAssembly behavior:

| Assertion Type | Purpose | Example From Tests |
|----------------|---------|-------------------|
| `assert_invalid` | Tests that a module is rejected due to validation errors | `assert_invalid passed: error: type mismatch in select` |
| `assert_malformed` | Tests that a module is rejected due to syntax errors | `assert_malformed passed: error: bad magic value` |
| `assert_trap` | Tests that execution traps as expected | `assert_trap passed: out of bounds memory access` |
| `assert_unlinkable` | Tests that a module cannot be linked | `assert_unlinkable passed: error: import signature mismatch` |
| `assert_return` | Tests that a function returns expected values | (Verifies return values match expectations) |

Sources:
- [test/spec/binary.txt:4-236](test/spec/binary.txt:4-236)
- [test/spec/select.txt:3-91](test/spec/select.txt:3-91)
- [test/spec/imports.txt:16-243](test/spec/imports.txt:16-243)
- [test/spec/address.txt:4-57](test/spec/address.txt:4-57)

## Test Execution System

### Test Runner Architecture

```mermaid
flowchart TD
    A[".wast Test File"] --> B["run-interp-spec Tool"]
    B --> C["WABT Interpreter"]
    B --> D["Binary Reader/Writer"]
    B --> E["Text Parser"]
    B --> F["Validator"]
    
    C --> G["Execute Test Modules"]
    D --> H["Parse/Generate Binary Format"]
    E --> I["Parse Text Format"]
    F --> J["Validate Modules"]
    
    G --> K["Compare Results"]
    H --> K
    I --> K
    J --> K
    
    K --> L["Test Results"]
```

Sources:
- [test/spec/memory.txt:1-3](test/spec/memory.txt:1-3)
- [test/spec/binary.txt:1-3](test/spec/binary.txt:1-3)
- [test/spec/select.txt:1-3](test/spec/select.txt:1-3)

### Test Execution Process

1. Tests are invoked using the `run-interp-spec` tool:
   ```
   ;;; TOOL: run-interp-spec
   ;;; STDIN_FILE: third_party/testsuite/memory.wast
   ```

2. For proposal-specific tests, feature flags are enabled:
   ```
   ;;; ARGS*: --enable-multi-memory
   ;;; ARGS*: --enable-exceptions
   ;;; ARGS*: --enable-memory64
   ```

3. The tool parses the `.wast` file, executes each assertion, and compares the actual result with the expected output.

4. Test results are reported in a standardized format showing which assertions passed or failed.

Sources:
- [test/spec/multi-memory/binary.txt:1-4](test/spec/multi-memory/binary.txt:1-4)
- [test/spec/exception-handling/binary.txt:1-4](test/spec/exception-handling/binary.txt:1-4)
- [test/spec/memory64/binary.txt:1-4](test/spec/memory64/binary.txt:1-4)

## Test Coverage Areas

The specification tests provide comprehensive coverage of the WebAssembly specification:

### Binary Format Testing

The binary format tests ensure that WABT correctly parses and validates the WebAssembly binary format:

- Magic number and version validation
- Section structure and ordering
- Invalid binary formats
- Section sizing and boundaries
- Binary encoding validation (LEB128, etc.)
- Module component validation

Example assertion:
```
assert_malformed passed: error: bad magic value
assert_malformed passed: error: bad wasm file version: 0x100 (expected 0x1)
assert_malformed passed: error: section Type out of order
```

Sources:
- [test/spec/binary.txt:4-236](test/spec/binary.txt:4-236)
- [include/wabt/binary.h:22-28](include/wabt/binary.h:22-28)
- [test/binary/unrecognized-layer.txt](test/binary/unrecognized-layer.txt)
- [test/binary/unsupported-component.txt](test/binary/unsupported-component.txt)

### Instruction Testing

These tests verify that WebAssembly instructions operate correctly:

- Memory operations (load, store, size, grow)
- Control flow (blocks, branches, calls)
- Stack manipulation and validation
- Numeric operations
- Table operations
- Type checking

Example assertion:
```
assert_trap passed: out of bounds memory access: access at 65529+8 >= max value 65536
assert_invalid passed: error: type mismatch in select, expected [any, any, i32] but got [i32]
```

Sources:
- [test/spec/address.txt:4-57](test/spec/address.txt:4-57)
- [test/spec/select.txt:3-91](test/spec/select.txt:3-91)
- [test/spec/unreachable.txt:3-63](test/spec/unreachable.txt:3-63)

### Module Structure Testing

These tests validate WebAssembly module structures:

- Imports and exports
- Function declarations
- Tables and elements
- Memory and data segments
- Globals
- Start functions

Example assertion:
```
assert_unlinkable passed: error: import signature mismatch
assert_invalid passed: error: memory variable out of range: 0 (max 0)
```

Sources:
- [test/spec/imports.txt:16-243](test/spec/imports.txt:16-243)
- [test/spec/exports.txt:4-98](test/spec/exports.txt:4-98)
- [test/spec/memory.txt:4-86](test/spec/memory.txt:4-86)
- [test/spec/elem.txt:4-86](test/spec/elem.txt:4-86)
- [test/spec/global.txt:4-146](test/spec/global.txt:4-146)
- [test/spec/start.txt:3-25](test/spec/start.txt:3-25)

### Integration Testing

These tests verify interactions between different WebAssembly features:

- Linking between modules
- Function tables and indirect calls
- Memory sharing and limits
- Reference types

Example assertion:
```
assert_trap passed: indirect call signature mismatch
assert_trap passed: uninitialized table element
```

Sources:
- [test/spec/linking.txt:4-47](test/spec/linking.txt:4-47)
- [test/spec/call_indirect.txt:4-162](test/spec/call_indirect.txt:4-162)
- [test/spec/func_ptrs.txt:4-35](test/spec/func_ptrs.txt:4-35)

## Proposal Feature Testing

WABT's specification test system supports testing WebAssembly proposals through dedicated test directories and feature flags:

| Proposal | Flag | Test Directory |
|----------|------|----------------|
| Multi-memory | `--enable-multi-memory` | `test/spec/multi-memory/` |
| Exception handling | `--enable-exceptions` | `test/spec/exception-handling/` |
| Memory64 | `--enable-memory64` | `test/spec/memory64/` |
| Extended const | `--enable-extended-const` | `test/spec/extended-const/` |
| Relaxed SIMD | `--enable-relaxed-simd` | `test/spec/relaxed-simd/` |

Each proposal's tests validate that WABT correctly implements the proposed extensions to WebAssembly.

Sources:
- [test/spec/multi-memory/binary.txt:1-4](test/spec/multi-memory/binary.txt:1-4)
- [test/spec/exception-handling/binary.txt:1-4](test/spec/exception-handling/binary.txt:1-4)
- [test/spec/memory64/binary.txt:1-4](test/spec/memory64/binary.txt:1-4)
- [test/spec/extended-const/elem.txt:1-4](test/spec/extended-const/elem.txt:1-4)
- [test/spec/relaxed-simd/relaxed_laneselect.txt:1-4](test/spec/relaxed-simd/relaxed_laneselect.txt:1-4)

## Integration with WABT Components

The specification tests exercise all major components of WABT, ensuring they correctly implement the WebAssembly specification:

```mermaid
flowchart TD
    A["Specification Tests"] --> B["BinaryReader"]
    A --> C["BinaryWriter"]
    A --> D["Validator"]
    A --> E["WabtInterpreter"]
    A --> F["TextParser"]
    A --> G["wasm2c"]
    
    B --> H["Binary Format Parsing"]
    C --> I["Binary Generation"]
    D --> J["Type Checking"]
    D --> K["Stack Validation"]
    E --> L["Runtime Behavior"]
    F --> M["Text Format Parsing"]
    G --> N["C Code Generation"]
    
    H --> O["assert_malformed"]
    I --> P["Binary Output Verification"]
    J --> Q["assert_invalid"]
    K --> R["assert_invalid"]
    L --> S["assert_trap/assert_return"]
    M --> T["Text Parsing Validation"]
    N --> U["wasm2c Tests"]
```

Sources:
- [test/wasm2c/spec/elem.txt:1-6](test/wasm2c/spec/elem.txt:1-6)
- [test/wasm2c/spec/extended-const/elem.txt:1-7](test/wasm2c/spec/extended-const/elem.txt:1-7)

## Conclusion

The WebAssembly specification tests form a critical component of WABT's quality assurance system. They ensure that all WABT components correctly implement the WebAssembly specification, from binary format parsing to runtime execution. The test system is also extensible, allowing new WebAssembly proposals to be tested as they're implemented in WABT.

These tests are crucial for maintaining WABT's compatibility with the WebAssembly specification and ensuring that all tools in the toolkit behave according to the standard.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/wabt/common.h](include/wabt/common.h)
- [include/wabt/interp/interp-inl.h](include/wabt/interp/interp-inl.h)
- [src/binary.cc](src/binary.cc)
- [test/binary/linking-section.txt](test/binary/linking-section.txt)
- [test/binary/relocs.txt](test/binary/relocs.txt)
- [test/dump/basic.txt](test/dump/basic.txt)
- [test/dump/callimport.txt](test/dump/callimport.txt)
- [test/dump/callindirect.txt](test/dump/callindirect.txt)
- [test/dump/dedupe-sig.txt](test/dump/dedupe-sig.txt)
- [test/dump/export-multi.txt](test/dump/export-multi.txt)
- [test/dump/extended-names.txt](test/dump/extended-names.txt)
- [test/dump/func-exported.txt](test/dump/func-exported.txt)
- [test/dump/import.txt](test/dump/import.txt)
- [test/dump/no-canonicalize.txt](test/dump/no-canonicalize.txt)
- [test/dump/relocations-all-features.txt](test/dump/relocations-all-features.txt)
- [test/dump/relocations-block-types.txt](test/dump/relocations-block-types.txt)
- [test/dump/relocations.txt](test/dump/relocations.txt)
- [test/dump/simd-basic.txt](test/dump/simd-basic.txt)
- [test/dump/simd-binary.txt](test/dump/simd-binary.txt)
- [test/dump/simd-bitselect.txt](test/dump/simd-bitselect.txt)
- [test/dump/simd-compare.txt](test/dump/simd-compare.txt)
- [test/dump/simd-lane.txt](test/dump/simd-lane.txt)
- [test/dump/simd-load-store.txt](test/dump/simd-load-store.txt)
- [test/dump/simd-shift.txt](test/dump/simd-shift.txt)
- [test/dump/simd-splat.txt](test/dump/simd-splat.txt)
- [test/dump/simd-unary.txt](test/dump/simd-unary.txt)
- [test/dump/symbol-tables-all-features.txt](test/dump/symbol-tables-all-features.txt)
- [test/dump/symbol-tables.txt](test/dump/symbol-tables.txt)
- [test/dump/table.txt](test/dump/table.txt)

</details>



This page covers advanced features of the WebAssembly Binary Toolkit (WABT) that extend beyond basic WebAssembly functionality. These topics are essential for developers working with complex WebAssembly modules, linking separate modules, optimizing performance with SIMD, or requiring a deeper understanding of WebAssembly's memory model and tables. For core architecture details, please refer to the [Core System Architecture](#2) page.

## Memory and Tables

WebAssembly provides two main storage mechanisms: linear memory and tables. Both have distinct purposes and characteristics that are important to understand for advanced usage.

### Memory Model

WebAssembly memory is a contiguous, byte-addressable array that can be accessed via load and store operations. Memory is allocated in units called pages (typically 64KB each), as defined in WABT:

```mermaid
graph TD
    subgraph "WebAssembly Memory"
        Memory["Linear Memory"] --> Pages["Pages (64KB each)"]
        Pages --> Load["Load Operations (i32.load, i64.load, etc.)"]
        Pages --> Store["Store Operations (i32.store, i64.store, etc.)"]
    end
    
    subgraph "Memory Limits"
        Limits["Limits struct"] --> Initial["initial: minimum size"]
        Limits --> Maximum["max: maximum size (optional)"]
        Limits --> IsShared["is_shared: shared memory flag"]
        Limits --> Is64["is_64: 64-bit memory flag"]
    end
```

The default page size in WABT is defined as:

```
// 64k
#define WABT_DEFAULT_PAGE_SIZE 0x10000
```

Memory can be declared in WebAssembly modules with minimum and optional maximum sizes:

```
(memory 1)       ;; 1 page (64KB) minimum
(memory 1 2)     ;; 1 page minimum, 2 pages maximum
```

Sources: `include/wabt/common.h:47-48`, `test/dump/basic.txt:5-6`

### Tables

Tables store references (currently only function references) that can be accessed indirectly via indices. This enables dynamic dispatch similar to function pointers in C.

```mermaid
graph TD
    subgraph "WebAssembly Table"
        Table["Table"] --> Elements["Elements (References)"]
        Elements --> FuncRef["funcref: Function Reference"]
        Table --> TableOps["Table Operations"]
        TableOps --> CallIndirect["call_indirect: Call function by index"]
        TableOps --> TableGet["table.get: Get reference"]
        TableOps --> TableSet["table.set: Set reference"]
    end
    
    subgraph "Element Segments"
        ElemSegment["Element Segment"] --> TableIndex["table: Table index"]
        ElemSegment --> Offset["offset: Starting index"]
        ElemSegment --> FuncIndices["functions: Function indices"]
    end
```

Tables are declared and initialized with element segments:

```
(table 6 6 funcref)           ;; Table with 6 elements (min and max)
(elem (i32.const 0) 1 1)       ;; Initialize elements 0 and 1
(elem (i32.const 2) 0 0 1 2)   ;; Initialize elements 2, 3, 4, 5
```

Tables are accessed using the `call_indirect` instruction, which takes an index into the table and a function type:

```
(call_indirect (type $t) (i32.const 0))  ;; Call function at index 0
```

Sources: `test/dump/table.txt:4-12`, `test/dump/callindirect.txt:3-9`

## SIMD Support

WABT provides full support for WebAssembly's SIMD (Single Instruction, Multiple Data) extension, which enables data parallelism through vector operations.

### Vector Types

SIMD operations in WebAssembly use 128-bit vectors (v128) that can be interpreted in different ways:

```mermaid
graph TD
    subgraph "SIMD Vector Types"
        V128["v128 (128-bit vector)"] --> I8x16["i8x16: 16 lanes of 8-bit integers"]
        V128 --> I16x8["i16x8: 8 lanes of 16-bit integers"]
        V128 --> I32x4["i32x4: 4 lanes of 32-bit integers"]
        V128 --> I64x2["i64x2: 2 lanes of 64-bit integers"]
        V128 --> F32x4["f32x4: 4 lanes of 32-bit floats"]
        V128 --> F64x2["f64x2: 2 lanes of 64-bit doubles"]
    end
```

The v128 type is defined in WABT as:

```c
struct v128 {
  uint8_t v[16];  // 16 bytes = 128 bits
};
```

Sources: `include/wabt/common.h:106-159`

### SIMD Operations

WABT supports numerous SIMD operations across the different vector types:

| Category | Example Instructions | Description |
|----------|---------------------|-------------|
| Arithmetic | `i8x16.add`, `f32x4.mul` | Addition, subtraction, multiplication |
| Comparison | `i16x8.eq`, `f64x2.lt` | Equality, less than, greater than |
| Bitwise | `v128.and`, `v128.not` | Logical operations on vectors |
| Lane Access | `i8x16.extract_lane_s`, `f32x4.replace_lane` | Read or write individual lanes |
| Memory | `v128.load`, `v128.store` | Load/store entire vectors |
| Conversions | `i16x8.extend_low_i8x16_s`, `f32x4.convert_i32x4_s` | Convert between types |
| Shuffles | `i8x16.swizzle`, `i8x16.shuffle` | Rearrange lanes |

Example SIMD operation from the codebase:

```
(func (export "i32x4_add_0") (result v128)
  v128.const i32x4 0x00000001 0x00000002 0x00000003 0x00000004
  v128.const i32x4 0x00000001 0x00000002 0x00000003 0x00000004
  i32x4.add)
```

This function adds two vectors element-wise, resulting in a new vector.

Sources: `test/dump/simd-binary.txt:16-20`, `test/dump/simd-lane.txt`, `test/dump/simd-unary.txt`

## Linking and Symbol Tables

WebAssembly modules can be linked together to form larger applications. WABT provides rich support for linking through relocations, symbol tables, and special sections.

### Symbol Tables

Symbol tables provide names for entities like functions, globals, memories, and tables:

```mermaid
graph LR
    subgraph "Symbol Table"
        Symbol["Symbol Entry"] --> SymType["Symbol Type"]
        Symbol --> SymFlags["Flags (binding, visibility)"]
        Symbol --> SymName["Name"]
        Symbol --> SymIndex["Index"]
        
        SymType --> FuncSym["Function"]
        SymType --> DataSym["Data"]
        SymType --> GlobalSym["Global"]
        SymType --> SectionSym["Section"]
        SymType --> TagSym["Tag"]
        SymType --> TableSym["Table"]
        
        SymFlags --> Binding["Binding (global, weak, local)"]
        SymFlags --> Visibility["Visibility (default, hidden)"]
        SymFlags --> Exported["Exported flag"]
        SymFlags --> Undefined["Undefined flag"]
    end
```

Example symbol table from the codebase:

```
- symbol table [count=6]
  - 0: F <env.b> func=0 [ undefined binding=global vis=default ]
  - 1: F <a> func=1 [ exported no_strip binding=global vis=hidden ]
  - 2: F <> func=2 [ binding=local vis=hidden ]
  - 3: F <b> func=3 [ binding=global vis=default ]
  - 4: T <env.timport> table=0 [ undefined binding=global vis=default ]
  - 5: T <t> table=1 [ binding=global vis=default ]
```

Sources: `test/dump/symbol-tables.txt:42-47`, `include/wabt/common.h:326-364`

### Relocations

Relocations specify places in the binary that need to be updated when linking:

```mermaid
graph TD
    subgraph "Relocation Types"
        Reloc["Relocation Entry"] --> Type["Type (what to patch)"]
        Reloc --> Offset["Offset (where to patch)"]
        Reloc --> Index["Index (symbol index)"]
        Reloc --> Addend["Addend (optional offset)"]
        
        Type --> FuncIndex["FuncIndexLEB: Function index"]
        Type --> TypeIndex["TypeIndexLEB: Type index"]
        Type --> TableIndex["TableIndexSLEB: Table index"]
        Type --> MemAddr["MemoryAddressLEB: Memory address"]
        Type --> GlobalIndex["GlobalIndexLEB: Global index"]
    end
```

Example relocations:

```
- relocations for section: 7 (Code) [5]
  - R_WASM_GLOBAL_INDEX_LEB offset=0x000004 symbol=4 <g>
  - R_WASM_FUNCTION_INDEX_LEB offset=0x00000a symbol=2 <f>
  - R_WASM_FUNCTION_INDEX_LEB offset=0x000010 symbol=0 <__extern.foo>
  - R_WASM_TYPE_INDEX_LEB offset=0x00001b type=2
  - R_WASM_TABLE_NUMBER_LEB offset=0x000020 symbol=3 <>
```

Sources: `test/dump/relocations.txt:67-72`, `include/wabt/common.h:269-301`

### Linking Section

The linking section is a custom section that contains metadata for linking, including:

1. **Segment info**: Alignment and flags for data segments
2. **Init functions**: Functions to call during module initialization
3. **Symbol table**: As described above
4. **Comdat info**: Identifies sections that should be included only once when linking

Example linking section from the codebase:

```
section("linking") {
  metadata_version[2]

  section(LINKING_SEGMENT_INFO) { ... }
  section(LINKING_INIT_FUNCTIONS) { ... }
  section(LINKING_SYMBOL_TABLE) { ... }
  section(LINKING_COMDAT_INFO) { ... }
}
```

Sources: `test/binary/linking-section.txt:50-131`, `include/wabt/common.h:312-317`

## WebAssembly Instruction Reference

WebAssembly has a rich instruction set, with several advanced features worth highlighting.

### Instruction Categories

```mermaid
graph TD
    subgraph "WebAssembly Instruction Categories"
        Instr["Instructions"] --> Control["Control Flow (block, loop, if)"]
        Instr --> Calls["Function Calls (call, call_indirect)"]
        Instr --> Param["Parametric (drop, select)"]
        Instr --> Vars["Variables (local.*, global.*)"]
        Instr --> Memory["Memory (*.load, *.store)"]
        Instr --> Numeric["Numeric (const, arithmetic, etc.)"]
        Instr --> SIMD["SIMD (vector operations)"]
        Instr --> Exception["Exception Handling (try, catch)"]
    end
```

Sources: `test/dump/basic.txt`, `test/dump/callindirect.txt`, `test/dump/extended-names.txt`

### Advanced Control Flow

WebAssembly supports structured control flow with blocks, loops, and conditionals:

```
(block $label    ;; A block with label $label
  ...
  (br $label)    ;; Branch to end of block
)

(loop $label     ;; A loop with label $label
  ...
  (br $label)    ;; Branch to beginning of loop
)

(if (result i32) ;; Conditional with result type
  (local.get 0)  ;; Condition
  (then          ;; True branch
    i32.const 1)
  (else          ;; False branch
    i32.const 0))
```

Type indices can be used in block types, and relocations can update these indices during linking:

```
- R_WASM_TYPE_INDEX_LEB offset=0x000006 type=1
```

Sources: `test/dump/relocations-block-types.txt:41-50`

### Exception Handling

WebAssembly supports exceptions through tags and try/catch blocks:

```
(tag $mytag1 (param i64))     ;; Exception tag with i64 parameter
(tag $mytag2 (param i32))     ;; Exception tag with i32 parameter

(func
  i32.const 0
  throw $mytag2               ;; Throw exception with tag $mytag2
  ...
)

(try
  (do ...)
  (catch $mytag2              ;; Catch exception with tag $mytag2
    ...))
```

Sources: `test/dump/extended-names.txt:9-15`

### Importing and Exporting

Modules can import from and export to the host environment:

```
(import "env" "func" (func (param i32) (result i32)))  ;; Import function
(import "env" "memory" (memory 1))                     ;; Import memory
(import "env" "table" (table 1 funcref))               ;; Import table

(export "func" (func $f))                              ;; Export function
(export "memory" (memory 0))                           ;; Export memory
(export "table" (table 0))                             ;; Export table
```

Sources: `test/dump/import.txt:4-9`, `test/dump/func-exported.txt:3-5`

### Multi-value Results

WebAssembly supports functions and blocks that return multiple values:

```
(func $multivalue_block (param i32) (result i32 i32)
  (if (result i32 i32)
      (local.get 0)
      (then
          i32.const 0
          i32.const 1)
      (else
          i32.const 2
          i32.const 3)))
```

Sources: `test/dump/relocations-block-types.txt:5-13`

## Summary

This page covered advanced WebAssembly features supported by WABT. Understanding these topics is crucial for developers working with complex WebAssembly applications, especially those that require performance optimization, module linking, or interaction with host environments.

For more information on specific components, refer to the [Core System Architecture](#2), [Command-Line Tools](#3), and other sections of this documentation.

Sources: `include/wabt/common.h`, `test/dump/`, `test/binary/`

---

# Page: Memory and Tables

# Memory and Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/dump/basic.txt](test/dump/basic.txt)
- [test/dump/callimport.txt](test/dump/callimport.txt)
- [test/dump/callindirect.txt](test/dump/callindirect.txt)
- [test/dump/dedupe-sig.txt](test/dump/dedupe-sig.txt)
- [test/dump/export-multi.txt](test/dump/export-multi.txt)
- [test/dump/func-exported.txt](test/dump/func-exported.txt)
- [test/dump/import.txt](test/dump/import.txt)
- [test/dump/no-canonicalize.txt](test/dump/no-canonicalize.txt)
- [test/dump/table.txt](test/dump/table.txt)
- [test/spec/address.txt](test/spec/address.txt)
- [test/spec/call_indirect.txt](test/spec/call_indirect.txt)
- [test/spec/exports.txt](test/spec/exports.txt)
- [test/spec/func_ptrs.txt](test/spec/func_ptrs.txt)
- [test/spec/imports.txt](test/spec/imports.txt)
- [test/spec/linking.txt](test/spec/linking.txt)
- [test/spec/memory.txt](test/spec/memory.txt)
- [test/spec/names.txt](test/spec/names.txt)
- [test/spec/start.txt](test/spec/start.txt)

</details>



This document explains WebAssembly's memory model and table mechanisms as implemented in the WebAssembly Binary Toolkit (WABT). It covers how linear memory and function tables are defined, imported, exported, and used in WebAssembly modules. For information about linking between modules, see [Linking and Symbol Tables](#6.3).

## 1. Overview

WebAssembly provides two primary resources for storing data and references:

1. **Linear Memory**: A contiguous, byte-addressable array used for data storage
2. **Tables**: Array-like structures that store references to functions or external values

These two mechanisms are fundamental to WebAssembly's ability to manage state and implement dynamic dispatch.

```mermaid
graph TD
    subgraph "WebAssembly Module"
        Memory["Linear Memory\n(Bytes)"]
        Table["Table\n(References)"]
        Instructions["Instruction Stream"]
    end
    
    Instructions -->|"i32.load/i32.store"| Memory
    Instructions -->|"call_indirect"| Table
    
    subgraph "Host Environment"
        Host["Host Functions/Objects"]
    end
    
    Table -->|"references"| Host
```

Sources: [test/dump/basic.txt:4-16](), [test/dump/table.txt:4-12](), [test/dump/callindirect.txt:3-9]()

## 2. Linear Memory

### 2.1 Memory Structure

WebAssembly memory is a linear array of bytes that can be read from and written to by WebAssembly instructions. Memory is managed in terms of 64KB (65,536 bytes) pages.

```mermaid
graph TD
    subgraph "Linear Memory"
        Page0["Page 0\n(65,536 bytes)"]
        Page1["Page 1\n(65,536 bytes)"]
        PageN["Page N\n(65,536 bytes)"]
        
        Page0 --- Page1
        Page1 --- PageDots["..."]
        PageDots --- PageN
    end
    
    subgraph "Memory Access"
        Store["i32.store"]
        Load["i32.load"]
        Size["memory.size"]
        Grow["memory.grow"]
    end
    
    Store -->|"writes"| Page0
    Load -->|"reads"| Page0
    Size -->|"queries"| LinearMemory
    Grow -->|"expands"| LinearMemory
```

Key characteristics of WebAssembly memory:

- **Contiguous**: Memory is a single contiguous block of bytes
- **Paged**: Memory is allocated in 64KB pages
- **Bounds-checked**: All memory accesses are validated against memory size
- **Zero-based**: Memory addresses start at 0
- **Little-endian**: Multi-byte values are stored in little-endian format

Sources: [test/spec/memory.txt:4-86](), [test/spec/address.txt:4-57]()

### 2.2 Memory Limits

WebAssembly enforces strict limits on memory:

| Constraint | Value | Notes |
|------------|-------|-------|
| Maximum module instances | 1 | A module can define at most one memory |
| Minimum page size | 64KB | Pages are fixed at 65,536 bytes |
| Maximum pages (32-bit) | 65,536 | Total of 4GB addressable memory |
| Initial size | ≤ maximum size | If maximum is specified |

Attempting to exceed these limits during validation will cause errors, as shown in these test cases:

```
out/test/spec/memory.wast:10: assert_invalid passed:
  out/test/spec/memory/memory.6.wasm:000000f: error: only one memory block allowed
```

```
out/test/spec/memory.wast:55: assert_invalid passed:
  out/test/spec/memory/memory.21.wasm:000000f: error: initial pages (65537) must be <= (65536)
```

Sources: [test/spec/memory.txt:4-57](), [test/spec/imports.txt:141-145]()

### 2.3 Defining and Importing Memory

Memory can be defined within a module:

```
(memory <initial-pages> [<maximum-pages>])
```

Or imported from the host environment:

```
(import "<module>" "<name>" (memory <initial-pages> [<maximum-pages>]))
```

Examples:

```
(memory 1)              ;; 1 initial page, no maximum
(memory 1 5)            ;; 1 initial page, maximum 5 pages
(import "env" "mem" (memory 2 10))  ;; Import 2 pages, maximum 10
```

Sources: [test/dump/basic.txt:4-5](), [test/dump/import.txt:6-9]()

### 2.4 Memory Operations

WebAssembly provides instructions for reading from and writing to memory:

| Instruction | Description | Example |
|-------------|-------------|---------|
| `i32.load` | Load 32-bit integer | `i32.const 0 i32.load` |
| `i64.load` | Load 64-bit integer | `i32.const 0 i64.load` |
| `f32.load` | Load 32-bit float | `i32.const 0 f32.load` |
| `f64.load` | Load 64-bit float | `i32.const 0 f64.load` |
| `i32.store` | Store 32-bit integer | `i32.const 0 i32.const 42 i32.store` |
| `i64.store` | Store 64-bit integer | `i32.const 0 i64.const 42 i64.store` |
| `memory.size` | Get current size in pages | `memory.size` |
| `memory.grow` | Increase memory size | `i32.const 1 memory.grow` |

Memory operations include an optional alignment hint and offset:

```
i32.load offset=8 align=4
```

If memory access is out of bounds, a trap occurs:

```
out/test/spec/address.wast:192: assert_trap passed: out of bounds memory access: access at 65533+4 >= max value 65536
```

Sources: [test/dump/basic.txt:6-15](), [test/spec/address.txt:4-57]()

## 3. Tables

### 3.1 Table Structure

Tables in WebAssembly are resizable typed arrays of references. They are primarily used to implement indirect function calls, but can also store other reference types.

```mermaid
graph TD
    subgraph "Table Structure"
        Index0["Index 0"] -->|"references"| Func0["Function 0"]
        Index1["Index 1"] -->|"references"| Func1["Function 1"]
        Index2["Index 2"] -->|"references"| Func2["Function 2"]
        IndexDots["..."]
        IndexN["Index N"] -->|"references"| FuncN["Function N"]
        
        Index2 --- IndexDots
        IndexDots --- IndexN
    end
    
    subgraph "Table Usage"
        CallIndirect["call_indirect"]
        TableGet["table.get"]
        TableSet["table.set"]
    end
    
    CallIndirect -->|"index"| Index1
    TableGet -->|"reads"| Index0
    TableSet -->|"writes"| IndexN
```

Sources: [test/dump/table.txt:4-12](), [test/spec/func_ptrs.txt:4-34](), [test/dump/callindirect.txt:3-9]()

### 3.2 Table Types

WebAssembly has two primary reference types for tables:

| Type | Description | Usage |
|------|-------------|-------|
| `funcref` | Function references | Indirect function calls |
| `externref` | Host references | References to host objects |

Most commonly, tables use `funcref` type:

```
(table 10 funcref)  ;; Table with 10 function references
```

Sources: [test/dump/import.txt:7-9](), [test/spec/linking.txt:40-43]()

### 3.3 Defining and Importing Tables

Tables can be defined within a module or imported:

```
(table <initial-size> [<maximum-size>] <element-type>)
(import "<module>" "<name>" (table <initial-size> [<maximum-size>] <element-type>))
```

Examples:

```
(table 10 funcref)                  ;; Table with 10 function slots, no maximum
(table 5 10 funcref)                ;; Initial size 5, maximum 10
(import "env" "tbl" (table 8 funcref))  ;; Import a function table
```

Sources: [test/dump/table.txt:10](), [test/dump/import.txt:8]()

### 3.4 Table Initialization

Tables are initialized using element segments that place function references at specific indices:

```
(elem (i32.const <offset>) <function-index>...)
```

For example:

```
(table 6 6 funcref)
(elem (i32.const 0) 1 1)           ;; Places function 1 at indices 0 and 1
(elem (i32.const 2) 0 0 1 2)       ;; Places functions at indices 2-5
```

This populates the table as follows:

| Index | Function |
|-------|----------|
| 0 | Function 1 |
| 1 | Function 1 |
| 2 | Function 0 |
| 3 | Function 0 |
| 4 | Function 1 |
| 5 | Function 2 |

Sources: [test/dump/table.txt:10-12](), [test/spec/func_ptrs.txt:4-34]()

### 3.5 Indirect Calls

The main use of tables is to enable dynamic dispatch through `call_indirect`:

```
call_indirect (type $t)  ;; Older syntax
call_indirect $t         ;; Newer, more concise syntax
```

The instruction sequence for a table call:

1. Push arguments for the target function
2. Push table index as i32
3. Execute `call_indirect` with appropriate type

Example:

```
i32.const 0     ;; Argument for the function
i32.const 1     ;; Table index
call_indirect (type $t)
```

If the table element is uninitialized or the signature doesn't match, a trap occurs:

```
out/test/spec/call_indirect.wast:661: assert_trap passed: uninitialized table element
out/test/spec/call_indirect.wast:662: assert_trap passed: indirect call signature mismatch
```

Sources: [test/dump/callindirect.txt:3-9](), [test/spec/call_indirect.txt:4-161]()

## 4. Memory and Tables in WABT

### 4.1 Binary Format Representation

In WABT, memory and tables are represented in the WebAssembly binary format as specific sections:

```mermaid
graph LR
    subgraph "WebAssembly Binary Module"
        TypeSection["Type Section (1)"]
        ImportSection["Import Section (2)"]
        FuncSection["Function Section (3)"]
        TableSection["Table Section (4)"]
        MemorySection["Memory Section (5)"]
        ElementSection["Element Section (9)"]
        CodeSection["Code Section (10)"]
    end
    
    ImportSection -->|"may import"| TableSection
    ImportSection -->|"may import"| MemorySection
    TableSection -->|"initialized by"| ElementSection
    FuncSection -->|"referenced by"| ElementSection
    TypeSection -->|"types used in"| FuncSection
```

Memory and table definitions appear in their respective sections:

```
; section "Memory" (5)
0000015: 05                                        ; section code
0000016: 00                                        ; section size (guess)
0000017: 01                                        ; num memories
; memory 0
0000018: 00                                        ; limits: flags
0000019: 01                                        ; limits: initial
```

```
; section "Table" (4)
000001e: 04                                        ; section code
000001f: 00                                        ; section size (guess)
0000020: 01                                        ; num tables
; table 0
0000021: 70                                        ; funcref
0000022: 01                                        ; limits: flags
0000023: 06                                        ; limits: initial
0000024: 06                                        ; limits: max
```

Sources: [test/dump/basic.txt:38-45](), [test/dump/table.txt:45-54]()

### 4.2 Validation in WABT

WABT performs several validation checks on memory and tables:

1. At most one memory per module
2. Initial size must be less than or equal to maximum size
3. Initial and maximum sizes must be within platform limits
4. Memory accesses must be within bounds
5. Table elements must have matching types
6. Indirect calls must have matching signatures

Examples of validation errors:

```
error: only one memory block allowed
error: max pages (0) must be >= initial pages (1)
error: initial pages (65537) must be <= (65536)
error: table variable out of range: 0 (max 0)
```

Sources: [test/spec/memory.txt:4-86](), [test/spec/call_indirect.txt:87-157]()

### 4.3 Memory and Table Imports

When importing memory or tables, WABT validates that:

1. The import exists in the host environment
2. The imported memory/table has compatible limits (initial ≥ required, max ≤ declared)
3. The type matches (e.g., `funcref` vs `externref`)

Import validation errors:

```
error: actual size (2) smaller than declared (3)
error: max size (2) larger than declared (1)
error: type mismatch in imported table, expected externref but got funcref.
```

Sources: [test/spec/imports.txt:118-172](), [test/spec/linking.txt:40-43]()

## 5. Common Operations and Patterns

### 5.1 Memory Management Patterns

Common patterns for working with WebAssembly memory:

1. **Stack Allocation**: Adjusting a stack pointer to allocate temporary memory
2. **Heap Management**: Implementing malloc/free-like functionality
3. **String Processing**: Storing and manipulating strings in linear memory
4. **Data Structures**: Implementing arrays, lists, and trees in linear memory

Example of incrementing a value in memory:

```
i32.const 0     ;; Address
i32.const 0     ;; Address (again for load)
i32.load        ;; Load value
i32.const 1     ;; Increment
i32.add         ;; Add 1 to value
i32.store       ;; Store back to memory
```

Sources: [test/dump/basic.txt:6-15]()

### 5.2 Table Usage Patterns

Common patterns for using WebAssembly tables:

1. **Function Pointers**: Implementing C-style function pointers
2. **Virtual Methods**: Implementing object-oriented dispatch
3. **Jump Tables**: Creating efficient switch/case constructs
4. **Callbacks**: Storing references to callback functions

Example of a basic jump table:

```
(table 4 funcref)
(elem (i32.const 0) $func1 $func2 $func3 $func4)

;; Use local.get to get a parameter as table index
local.get 0
call_indirect (type $t)
```

Sources: [test/dump/callindirect.txt:3-9](), [test/spec/func_ptrs.txt:4-34]()

## Summary

Memory and tables are fundamental components of the WebAssembly virtual machine:

- **Linear memory** provides a contiguous byte array for data storage with operations for loading and storing values
- **Tables** provide type-safe references to functions or external values, enabling indirect calls and dynamic dispatch

Both of these resources can be defined within a module or imported from the host environment, and both have constraints on size and usage that WABT strictly validates.

Understanding memory and tables is crucial for implementing data structures, dynamic dispatch, and efficient data access patterns in WebAssembly applications.

---

# Page: SIMD Support

# SIMD Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/opcode.cc](src/opcode.cc)
- [src/wast-lexer.cc](src/wast-lexer.cc)
- [test/dump/simd-basic.txt](test/dump/simd-basic.txt)
- [test/dump/simd-binary.txt](test/dump/simd-binary.txt)
- [test/dump/simd-bitselect.txt](test/dump/simd-bitselect.txt)
- [test/dump/simd-compare.txt](test/dump/simd-compare.txt)
- [test/dump/simd-lane.txt](test/dump/simd-lane.txt)
- [test/dump/simd-load-store.txt](test/dump/simd-load-store.txt)
- [test/dump/simd-shift.txt](test/dump/simd-shift.txt)
- [test/dump/simd-splat.txt](test/dump/simd-splat.txt)
- [test/dump/simd-unary.txt](test/dump/simd-unary.txt)
- [test/interp/simd-binary.txt](test/interp/simd-binary.txt)
- [test/interp/simd-compare.txt](test/interp/simd-compare.txt)
- [test/interp/simd-load-store.txt](test/interp/simd-load-store.txt)
- [test/interp/simd-unary.txt](test/interp/simd-unary.txt)

</details>



This page documents the SIMD (Single Instruction, Multiple Data) vector operation support in the WebAssembly Binary Toolkit (WABT). SIMD provides parallel data processing capabilities by performing the same operation simultaneously on multiple data elements, making it valuable for computationally intensive workloads like graphics, multimedia processing, and numerical simulations.

## Overview of SIMD in WABT

WABT implements the WebAssembly SIMD proposal, which extends WebAssembly with a 128-bit SIMD vector type (v128) and a comprehensive set of vector operations. The implementation supports various vector data type interpretations, arithmetic operations, comparisons, conversions, and lane manipulations.

### SIMD Data Types

The following diagram illustrates the different interpretations of the 128-bit SIMD vector value:

```mermaid
graph TD
    V128["v128 (128-bit vector)"]
    V128 --> I8x16["i8x16 (16 × 8-bit integers)"]
    V128 --> I16x8["i16x8 (8 × 16-bit integers)"]
    V128 --> I32x4["i32x4 (4 × 32-bit integers)"]
    V128 --> I64x2["i64x2 (2 × 64-bit integers)"]
    V128 --> F32x4["f32x4 (4 × 32-bit floats)"]
    V128 --> F64x2["f64x2 (2 × 64-bit floats)"]
```

Sources: [src/opcode.cc:165-321](), [test/interp/simd-binary.txt:4-42]()

## SIMD Instruction Categories

SIMD instructions in WABT are organized into several functional categories:

```mermaid
graph TD
    SIMD["SIMD Instructions"]
    SIMD --> Create["Vector Creation and Loading"]
    SIMD --> Arith["Arithmetic Operations"]
    SIMD --> Comp["Comparison Operations"]
    SIMD --> Conv["Conversion Operations"]
    SIMD --> Bit["Bitwise Operations"]
    SIMD --> Lane["Lane Manipulation"]
    
    Create --> C1["v128.const"]
    Create --> C2["splat operations"]
    Create --> C3["memory loads"]
    
    Arith --> A1["add, sub, mul, div"]
    Arith --> A2["min, max"]
    Arith --> A3["neg, abs, sqrt"]
    Arith --> A4["saturating arithmetic"]
    
    Comp --> CP1["equality (eq, ne)"]
    Comp --> CP2["relational (lt, gt, le, ge)"]
    Comp --> CP3["all_true, any_true"]
    
    Conv --> CV1["float<->int conversions"]
    Conv --> CV2["narrowing/widening"]
    
    Bit --> B1["logical (and, or, xor, not)"]
    Bit --> B2["shifts (shl, shr)"]
    Bit --> B3["bitselect, bitmask"]
    
    Lane --> L1["extract_lane, replace_lane"]
    Lane --> L2["swizzle, shuffle"]
```

Sources: [src/opcode.cc:165-322](), [test/dump/simd-binary.txt:10-280](), [test/interp/simd-unary.txt:4-203]()

## Vector Creation and Loading

WABT supports several ways to create and load SIMD vectors:

1. **Vector Constants** - Using the `v128.const` instruction with a lane type specifier (i8x16, i16x8, i32x4, i64x2, f32x4, f64x2)
2. **Splat Operations** - Creating a vector by replicating a single value across all lanes
3. **Memory Load Operations** - Loading vector data from memory

### Vector Constants and Splat Operations

```
v128.const i32x4 0x00000001 0x00000002 0x00000003 0x00000004  ; Creates a vector with four 32-bit integers
i32.const 0x7f
i8x16.splat  ; Creates a vector with 0x7f repeated in 16 8-bit lanes
```

Sources: [test/dump/simd-splat.txt:5-33](), [test/dump/simd-basic.txt:4-6]()

### Memory Load Operations

WABT implements various vector load operations, including:

| Instruction | Description |
|-------------|-------------|
| `v128.load` | Load a complete 128-bit vector |
| `v128.load8x8_s/u` | Load 8 bytes and sign/zero extend to 16-bit lanes |
| `v128.load16x4_s/u` | Load 4 halfwords and sign/zero extend to 32-bit lanes |
| `v128.load32x2_s/u` | Load 2 words and sign/zero extend to 64-bit lanes |
| `v128.load8_splat` | Load a byte and replicate to all 16 lanes |
| `v128.load16_splat` | Load a halfword and replicate to all 8 lanes |
| `v128.load32_splat` | Load a word and replicate to all 4 lanes |
| `v128.load64_splat` | Load a doubleword and replicate to both lanes |

Sources: [test/dump/simd-load-store.txt:11-51](), [test/interp/simd-load-store.txt:9-32]()

## Arithmetic Operations

WABT supports comprehensive arithmetic operations across different lane widths.

### Integer Arithmetic

The following operations are supported for integer vector types (with lane-specific variants):

| Operation | Description | Supported Types |
|-----------|-------------|-----------------|
| Addition | `add` | i8x16, i16x8, i32x4, i64x2 |
| Subtraction | `sub` | i8x16, i16x8, i32x4, i64x2 |
| Multiplication | `mul` | i16x8, i32x4, i64x2 |
| Saturating Addition | `add_sat_s/u` | i8x16, i16x8 |
| Saturating Subtraction | `sub_sat_s/u` | i8x16, i16x8 |
| Negation | `neg` | i8x16, i16x8, i32x4, i64x2 |
| Absolute Value | `abs` | i8x16, i16x8, i32x4 |

Sources: [test/interp/simd-binary.txt:4-101](), [test/interp/simd-unary.txt:4-22]()

### Floating-Point Arithmetic

Floating-point vector operations include:

| Operation | Description | Supported Types |
|-----------|-------------|-----------------|
| Addition | `add` | f32x4, f64x2 |
| Subtraction | `sub` | f32x4, f64x2 |
| Multiplication | `mul` | f32x4, f64x2 |
| Division | `div` | f32x4, f64x2 |
| Minimum | `min` | f32x4, f64x2 |
| Maximum | `max` | f32x4, f64x2 |
| Absolute Value | `abs` | f32x4, f64x2 |
| Negation | `neg` | f32x4, f64x2 |
| Square Root | `sqrt` | f32x4, f64x2 |

Sources: [test/interp/simd-binary.txt:171-339](), [test/interp/simd-unary.txt:84-162]()

## Comparison Operations

WABT implements various comparison operations that produce boolean vectors (all bits set for true lanes, all bits cleared for false lanes).

### Integer Comparisons

Integer comparisons support both signed and unsigned variants:

| Operation | Description | Supported Types |
|-----------|-------------|-----------------|
| Equality | `eq` | i8x16, i16x8, i32x4 |
| Inequality | `ne` | i8x16, i16x8, i32x4 |
| Less Than | `lt_s/u` | i8x16, i16x8, i32x4 |
| Less Than or Equal | `le_s/u` | i8x16, i16x8, i32x4 |
| Greater Than | `gt_s/u` | i8x16, i16x8, i32x4 |
| Greater Than or Equal | `ge_s/u` | i8x16, i16x8, i32x4 |

### Floating-Point Comparisons

| Operation | Description | Supported Types |
|-----------|-------------|-----------------|
| Equality | `eq` | f32x4, f64x2 |
| Inequality | `ne` | f32x4, f64x2 |
| Less Than | `lt` | f32x4, f64x2 |
| Less Than or Equal | `le` | f32x4, f64x2 |
| Greater Than | `gt` | f32x4, f64x2 |
| Greater Than or Equal | `ge` | f32x4, f64x2 |

Sources: [test/interp/simd-compare.txt:4-319]()

## Bitwise Operations

WABT supports various bitwise operations on SIMD vectors:

| Operation | Description |
|-----------|-------------|
| `v128.and` | Bitwise AND of two vectors |
| `v128.or` | Bitwise OR of two vectors |
| `v128.xor` | Bitwise XOR of two vectors |
| `v128.not` | Bitwise NOT of a vector |
| `v128.andnot` | Bitwise (a AND NOT b) |
| `v128.bitselect` | Selects bits from two vectors based on a mask |
| `i8x16.bitmask`, `i16x8.bitmask`, `i32x4.bitmask`, `i64x2.bitmask` | Creates a scalar bitmask from the most significant bits of each lane |

Sources: [test/interp/simd-binary.txt:153-169](), [test/interp/simd-unary.txt:23-82](), [test/dump/simd-bitselect.txt:4-10]()

## Lane Manipulation Operations

Lane manipulation operations allow working with individual lanes or rearranging lanes within a vector:

### Lane Access

| Operation | Description |
|-----------|-------------|
| `extract_lane` | Extracts a lane value as a scalar |
| `replace_lane` | Replaces a lane with a scalar value |

### Lane Arrangement

| Operation | Description |
|-----------|-------------|
| `swizzle` | Rearranges bytes according to indices |
| `shuffle` | Creates a new vector by selecting lanes from two source vectors |

Sources: [test/dump/simd-lane.txt:5-87](), [test/interp/simd-binary.txt:341-355]()

## Type Conversions

WABT implements various conversion operations between different numeric types:

| Operation | Description |
|-----------|-------------|
| `f32x4.convert_i32x4_s/u` | Converts signed/unsigned integers to floats |
| `i32x4.trunc_sat_f32x4_s/u` | Converts floats to signed/unsigned integers with saturation |
| `i8x16.narrow_i16x8_s/u` | Narrows 16-bit integers to 8-bit with saturation |
| `i16x8.narrow_i32x4_s/u` | Narrows 32-bit integers to 16-bit with saturation |
| `i16x8.extend_low/high_i8x16_s/u` | Extends 8-bit integers to 16-bit |
| `i32x4.extend_low/high_i16x8_s/u` | Extends 16-bit integers to 32-bit |

Sources: [test/interp/simd-unary.txt:164-203](), [test/dump/simd-binary.txt:200-262]()

## SIMD Implementation Architecture

The following diagram illustrates how SIMD support is implemented in WABT:

```mermaid
graph TD
    subgraph "WABT SIMD Implementation"
        Opcode["src/opcode.cc<br>SIMD instruction definitions"]
        Feature["Feature flags and enablement"]
        Interp["SIMD Interpreter Functions"]
        Binary["Binary encoding/decoding"]
        Validation["SIMD Type Validation"]
    end
    
    Opcode --> IsEnabled["IsEnabled()<br>Checks if SIMD is supported"]
    Opcode --> GetSimdLaneCount["GetSimdLaneCount()<br>Returns number of lanes"]
    Opcode --> GetBytes["GetBytes()<br>Returns binary encoding"]
    
    Feature --> simd_enabled["simd_enabled()<br>SIMD feature flag"]
    Feature --> relaxed_simd_enabled["relaxed_simd_enabled()<br>Relaxed SIMD extensions"]
    
    IsEnabled --> simd_enabled
    IsEnabled --> relaxed_simd_enabled
    
    Parser["WebAssembly Text Parser"] --> SIMD_Lexer["SIMD Instruction Tokens"]
    SIMD_Lexer --> Validation
    Validation --> Interp
    Binary --> Interp
```

Sources: [src/opcode.cc:64-341](), [src/opcode.cc:378-413]()

## Feature Detection and Enablement

SIMD operations in WABT can be conditionally enabled. The `IsEnabled` method in `src/opcode.cc` checks whether SIMD operations are available based on feature flags:

```cpp
// Simplified code from src/opcode.cc
bool Opcode::IsEnabled(const Features& features) const {
  switch (enum_) {
    case Opcode::V128Const:
    case Opcode::V128Load:
    case Opcode::I8X16Splat:
    // ... other SIMD opcodes ...
      return features.simd_enabled();

    case Opcode::I8X16RelaxedSwizzle:
    // ... other relaxed SIMD opcodes ...
      return features.relaxed_simd_enabled();
      
    // ...
  }
}
```

WABT also determines the lane count for specific SIMD operations through the `GetSimdLaneCount` method:

```cpp
uint32_t Opcode::GetSimdLaneCount() const {
  switch (enum_) {
    case Opcode::I8X16ExtractLaneS:
    // ... other 16-lane operations ...
      return 16;
    case Opcode::I16X8ExtractLaneS:
    // ... other 8-lane operations ...
      return 8;
    // ...
  }
}
```

Sources: [src/opcode.cc:64-376](), [src/opcode.cc:378-413]()

## Example SIMD Operations

Let's examine some examples of SIMD operations from WABT's test suite:

### Vector Arithmetic

```wasm
;; i32x4 add example
(func (export "i32x4_add_0") (result v128)
  v128.const i32x4 0x00000001 0x00000002 0x00000003 0x00000004
  v128.const i32x4 0x00000001 0x00000002 0x00000003 0x00000004
  i32x4.add)  ;; Result: 0x00000002 0x00000004 0x00000006 0x00000008
```

Sources: [test/interp/simd-binary.txt:23-31]()

### Vector Comparisons

```wasm
;; i8x16 equality example
(func (export "i8x16_eq_0") (result v128)
  v128.const i32x4 0xff000001 0xe0000002 0x00000003 0x00000004
  v128.const i32x4 0xff000001 0xe0000002 0x00000003 0x00000004
  i8x16.eq)  ;; Result: lanes with 0xff (true) where bytes are equal
```

Sources: [test/interp/simd-compare.txt:4-11]()

### Vector Unary Operations

```wasm
;; f32x4 negation example
(func (export "f32x4_neg_0") (result v128)
  v128.const i32x4 0x80000000 0xffc00000 0x449a5000 0xbf800000
  f32x4.neg)  ;; Result: 0x00000000 0x7fc00000 0xc49a5000 0x3f800000
```

Sources: [test/interp/simd-unary.txt:92-94]()

## Conclusion

WABT's SIMD support provides a comprehensive implementation of WebAssembly's SIMD proposal, enabling efficient parallel data processing. The toolkit includes support for all standard SIMD operations across various numeric types, with proper handling of edge cases and type conversions.

For information about the binary encoding of SIMD instructions, see [Binary Processing Pipeline](#2.1). For details on how SIMD operations are interpreted, see [Interpreter System](#2.2).

---

# Page: Linking and Symbol Tables

# Linking and Symbol Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/wabt/common.h](include/wabt/common.h)
- [include/wabt/interp/interp-inl.h](include/wabt/interp/interp-inl.h)
- [src/binary.cc](src/binary.cc)
- [test/binary/linking-section.txt](test/binary/linking-section.txt)
- [test/binary/relocs.txt](test/binary/relocs.txt)
- [test/dump/debug-import-names.txt](test/dump/debug-import-names.txt)
- [test/dump/debug-names.txt](test/dump/debug-names.txt)
- [test/dump/extended-names.txt](test/dump/extended-names.txt)
- [test/dump/relocations-all-features.txt](test/dump/relocations-all-features.txt)
- [test/dump/relocations-block-types.txt](test/dump/relocations-block-types.txt)
- [test/dump/relocations.txt](test/dump/relocations.txt)
- [test/dump/symbol-tables-all-features.txt](test/dump/symbol-tables-all-features.txt)
- [test/dump/symbol-tables.txt](test/dump/symbol-tables.txt)

</details>



## Purpose and Scope

This document explains the WebAssembly linking format implemented in WABT, including symbol tables, relocations, and related metadata. These features enable separate compilation and linking of WebAssembly modules, similar to traditional object files in native compilation. This page focuses on how WABT implements and processes the WebAssembly binary linking format.

## WebAssembly Linking Format Overview

WebAssembly modules can be linked together using information stored in custom sections of the WebAssembly binary. The main linking-related custom sections are:

1. `linking` section: Contains symbol tables, segment info, and other linking metadata
2. `reloc.*` sections: Contains relocation information for various sections 
3. `name` section: Contains debug names for functions, locals, and other entities

```mermaid
flowchart TD
    A["WebAssembly Module"] --> B["Standard Sections"]
    A --> C["Custom Sections"]
    C --> D["linking section"]
    C --> E["reloc.* sections"]
    C --> F["name section"]
    
    D --> G["Symbol Table"]
    D --> H["Segment Info"]
    D --> I["Init Functions"]
    D --> J["Comdat Info"]
    
    E --> K["Relocations for Code"]
    E --> L["Relocations for Data"]
    E --> M["Relocations for other sections"]
    
    F --> N["Function Names"]
    F --> O["Local Names"]
    F --> P["Other Names"]
```

Sources: [test/binary/linking-section.txt:50-131](), [test/dump/relocations.txt:32-89]()

## The Linking Custom Section

The `linking` custom section contains various types of linking metadata. The section starts with a metadata version followed by subsections:

```mermaid
flowchart LR
    A["linking section"] --> B["metadata_version"]
    A --> C["subsections"]
    C --> D["LINKING_SEGMENT_INFO"]
    C --> E["LINKING_INIT_FUNCTIONS"]
    C --> F["LINKING_SYMBOL_TABLE"]
    C --> G["LINKING_COMDAT_INFO"]
```

Each subsection is identified by an entry type defined in `LinkingEntryType` enum:

| Entry Type | Value | Description |
|------------|-------|-------------|
| SegmentInfo | 5 | Information about data segments |
| InitFunctions | 6 | Functions to be called at initialization |
| ComdatInfo | 7 | Common block information for merging sections |
| SymbolTable | 8 | Symbols defined or imported by the module |

Sources: [include/wabt/common.h:312-317](), [test/binary/linking-section.txt:50-131]()

## Symbol Tables

The symbol table is the most important part of the linking section. It contains information about symbols defined or imported by the module, including functions, globals, data, and tables.

### Symbol Types

Symbols can be of different types:

| Symbol Type | Value | Description |
|-------------|-------|-------------|
| Function | 0 | A function symbol |
| Data | 1 | A data symbol (referring to a location in a data segment) |
| Global | 2 | A global variable |
| Section | 3 | A section in the module |
| Tag | 4 | An exception tag |
| Table | 5 | A table |

Sources: [include/wabt/common.h:326-333]()

### Symbol Flags

Symbols have flags that indicate their binding, visibility, and other properties:

```mermaid
flowchart TD
    A["Symbol Flags"] --> B["Binding (bits 0-1)"]
    A --> C["Visibility (bit 2)"]
    A --> D["Other Flags"]
    
    B --> B1["Global (0)"]
    B --> B2["Weak (1)"]
    B --> B3["Local (2)"]
    
    C --> C1["Default (0)"]
    C --> C2["Hidden (4)"]
    
    D --> D1["Undefined (0x10)"]
    D --> D2["Exported (0x20)"]
    D --> D3["Explicit Name (0x40)"]
    D --> D4["No Strip (0x80)"]
    D --> D5["TLS (0x100)"]
    D --> D6["Absolute (0x200)"]
```

Sources: [include/wabt/common.h:340-348](), [include/wabt/common.h:355-364]()

### Symbol Table Format

The symbol table subsection in the linking section has the following format:

```
section(LINKING_SYMBOL_TABLE) {
  num_symbols[count]
  
  // For each symbol:
  type[symbol_type]
  flags[symbol_flags]
  // Additional fields based on symbol type...
  
  // For function symbols:
  index[function_index]
  // Optional name if explicit_name flag is set
  str("function_name")
  
  // For data symbols:
  str("data_sym")
  segment[segment_index]
  offset[byte_offset]
  size[data_size]
}
```

Example from test file:

```
type[0]  // Function symbol
flags[1]  // Weak binding
index[0]  // Function index 0
str("func_sym")  // Name

type[2]  // Global symbol
flags[2]  // Local binding
index[0]  // Global index 0
str("global_sym")  // Name

type[1]  // Data symbol
flags[leb_i32(260)]  // TLS + global binding
str("data_sym")  // Name
segment[1]  // Segment index 1
offset[2]  // Offset 2 bytes into the segment
size[1]  // Size 1 byte
```

When the symbol table is displayed by WABT tools, it appears as:

```
- symbol table [count=6]
 - 0: F <func_sym> func=0 [ binding=weak vis=default ]
 - 1: G <global_sym> global=0 [ binding=local vis=default ]
 - 2: D <data_sym> segment=1 offset=2 size=1 [ tls binding=global vis=hidden ]
 - 3: D <absolute_data_sym> address=1024 size=0 [ abs binding=global vis=default ]
 - 4: F <func_sym> func=0 [ undefined binding=global vis=default ]
 - 5: T <table_sym> table=0 [ binding=weak vis=default ]
```

Sources: [test/binary/linking-section.txt:74-109](), [test/dump/symbol-tables.txt:40-48]()

## Relocations

Relocations are used to adjust references within the code or data sections based on the final addresses after linking. These are stored in `reloc.*` custom sections, where `*` is the name of the section the relocations apply to.

### Relocation Types

WABT supports many relocation types, which are defined in the `RelocType` enum:

| Relocation Type | Description |
|-----------------|-------------|
| FuncIndexLEB | Function index in LEB128 format (e.g., in call instructions) |
| TableIndexSLEB | Table index in signed LEB128 (e.g., function address loading) |
| TableIndexI32 | Table index as 32-bit integer (e.g., in data sections) |
| MemoryAddressLEB | Memory address in LEB128 (e.g., in load/store instructions) |
| TypeIndexLEB | Type index in LEB128 (e.g., in call_indirect instructions) |
| GlobalIndexLEB | Global variable index in LEB128 (e.g., in global.get) |
| TableNumberLEB | Table number in LEB128 (e.g., in table.get) |
| ... | ... |

Sources: [include/wabt/common.h:269-300]()

### Relocation Format

Each `reloc.*` section contains:

1. The index of the section being relocated
2. The number of relocations
3. For each relocation:
   - Relocation type
   - Offset within the section
   - Symbol index (or type index for type relocations)
   - Optional addend value

Example from test file:

```
Custom:
 - name: "reloc.Code"
  - relocations for section: 7 (Code) [5]
   - R_WASM_GLOBAL_INDEX_LEB offset=0x000004(file=0x000064) symbol=4 <g>
   - R_WASM_FUNCTION_INDEX_LEB offset=0x00000a(file=0x00006a) symbol=2 <f>
   - R_WASM_FUNCTION_INDEX_LEB offset=0x000010(file=0x000070) symbol=0 <__extern.foo>
   - R_WASM_TYPE_INDEX_LEB offset=0x00001b(file=0x00007b) type=2
   - R_WASM_TABLE_NUMBER_LEB offset=0x000020(file=0x000080) symbol=3 <>
```

This shows:
- 5 relocations in the Code section
- Different types of relocations (global index, function index, type index, table number)
- The offset within the section where each relocation should be applied
- The symbol or type to be used for the relocation

Sources: [test/dump/relocations.txt:65-72](), [test/dump/relocations-block-types.txt:35-37]()

## Other Linking Metadata

### Segment Info

The Segment Info subsection provides information about data segments, including:
- Segment name
- Alignment (p2align value - the segment must be aligned to 2^p2align bytes)
- Flags (indicating special properties like TLS, string data, or "retain" status)

```
section(LINKING_SEGMENT_INFO) {
  count[3]
  str("data1")
  p2align[2]
  flags[1]
  str("data2")
  p2align[3]
  flags[10]
  str("data3")
  p2align[2]
  flags[4]
}
```

When displayed:
```
- segment info [count=3]
 - 0: data1 p2align=2 [ STRINGS ]
 - 1: data2 p2align=3 [ TLS unknown_flags=0x8 ]
 - 2: data3 p2align=2 [ RETAIN ]
```

Sources: [test/binary/linking-section.txt:53-64](), [include/wabt/common.h:350-353]()

### Init Functions

The Init Functions subsection lists functions that should be called when a module is initialized, along with their priorities (lower numbers run first):

```
section(LINKING_INIT_FUNCTIONS) {
  count[2]
  priority[5]
  func[1]
  priority[6]
  func[0]
}
```

When displayed:
```
- init functions [count=2]
 - 1: priority=5 <global_sym>
 - 0: priority=6 <func_sym>
```

Sources: [test/binary/linking-section.txt:66-72]()

### Comdat Info

Comdat (Common Data) information is used for defining groups of related sections that should be kept or discarded together during linking. This helps eliminate duplicates when linking multiple modules:

```
section(LINKING_COMDAT_INFO) {
  num_comdats[2]

  str("comdat1")
  flags[0]
  num_entries[1]

  kind[0]
  index[1]

  str("comdat2")
  flags[0]
  num_entries[2]

  kind[1]
  index[2]

  kind[1]
  index[3]
}
```

When displayed:
```
- comdat groups [count=2]
 - comdat1: [count=1]
  - segment[1] <data2>
 - comdat2: [count=2]
  - func[2]
  - func[3]
```

Sources: [test/binary/linking-section.txt:111-130](), [include/wabt/common.h:335-338]()

## Debug Names

While not directly part of the linking format, debug names provide symbolic names for various WebAssembly entities. These are stored in the `name` custom section.

The name section can contain various subsections:

```mermaid
flowchart TD
    A["name section"] --> B["Module Names"]
    A --> C["Function Names"]
    A --> D["Local Names"]
    A --> E["Label Names"]
    A --> F["Type Names"]
    A --> G["Table Names"]
    A --> H["Memory Names"]
    A --> I["Global Names"]
    A --> J["Elem Segment Names"]
    A --> K["Data Segment Names"]
    A --> L["Field Names"]
    A --> M["Tag Names"]
```

Examples from test files:

Function names:
```
- func[0] <F1>
- func[2] <F2>
```

Local names:
```
- func[0] local[0] <F1P0>
- func[0] local[1] <F1L1>
- func[0] local[2] <F1L2>
```

Extended names (from type names to tag names):
```
- type[0] <type1>
- table[0] <table1>
- table[1] <table2>
- memory[0] <mem2>
- global[0] <g1>
- global[1] <g2>
- elemseg[0] <elem1>
- dataseg[0] <data1>
- tag[0] <mytag1>
- tag[1] <mytag2>
```

Sources: [test/dump/debug-names.txt:137-146](), [test/dump/extended-names.txt:394-410](), [src/binary.cc:45-60]()

## Linking Process and Usage

When linking WebAssembly modules, the linker uses the information in the symbol tables and relocation sections to:

1. Resolve undefined symbols against defined symbols from other modules
2. Adjust references within the code and data sections based on final addresses
3. Merge or eliminate sections based on comdat information
4. Call initialization functions in the correct order

```mermaid
flowchart LR
    A["Input Modules"] --> B["Linker"]
    B --> C["Resolve Symbols"]
    C --> D["Apply Relocations"]
    D --> E["Merge/Eliminate Sections"]
    E --> F["Order Init Functions"]
    F --> G["Output Module"]
```

Linking can be performed using standard WebAssembly tools that understand this linking format, such as `wasm-ld` from LLVM or `wasm-link` from WABT.

Sources: [test/binary/linking-section.txt:50-131](), [test/dump/relocations.txt:65-72]()

---

# Page: WebAssembly Instruction Reference

# WebAssembly Instruction Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/dump/binary.txt](test/dump/binary.txt)
- [test/dump/block.txt](test/dump/block.txt)
- [test/dump/call.txt](test/dump/call.txt)
- [test/dump/cast.txt](test/dump/cast.txt)
- [test/dump/compare.txt](test/dump/compare.txt)
- [test/dump/const.txt](test/dump/const.txt)
- [test/dump/convert.txt](test/dump/convert.txt)
- [test/dump/func-multi.txt](test/dump/func-multi.txt)
- [test/dump/func-named.txt](test/dump/func-named.txt)
- [test/dump/if.txt](test/dump/if.txt)
- [test/dump/load-aligned.txt](test/dump/load-aligned.txt)
- [test/dump/load.txt](test/dump/load.txt)
- [test/dump/locals.txt](test/dump/locals.txt)
- [test/dump/loop.txt](test/dump/loop.txt)
- [test/dump/nop.txt](test/dump/nop.txt)
- [test/dump/param-multi.txt](test/dump/param-multi.txt)
- [test/dump/result.txt](test/dump/result.txt)
- [test/dump/return.txt](test/dump/return.txt)
- [test/dump/store-aligned.txt](test/dump/store-aligned.txt)
- [test/dump/store.txt](test/dump/store.txt)
- [test/dump/unary.txt](test/dump/unary.txt)
- [test/spec/labels.txt](test/spec/labels.txt)
- [test/spec/left-to-right.txt](test/spec/left-to-right.txt)
- [test/spec/select.txt](test/spec/select.txt)
- [test/spec/switch.txt](test/spec/switch.txt)
- [test/spec/unreachable.txt](test/spec/unreachable.txt)

</details>



This document provides a comprehensive reference for WebAssembly instructions as implemented in the WebAssembly Binary Toolkit (WABT). It covers instruction syntax, behavior, and binary encoding formats. For information about WASM binary format itself, see [Core System Architecture](#2).

## Instruction Categories

WebAssembly instructions can be categorized into several functional groups, each serving specific purposes in the execution model.

```mermaid
graph TD
    root["WebAssembly Instructions"]
    root --> control["Control Instructions"]
    root --> param["Parametric Instructions"]
    root --> var["Variable Instructions"]
    root --> mem["Memory Instructions"]
    root --> num["Numeric Instructions"]
    
    control --> block["Block Structures<br>(block, loop, if)"]
    control --> branch["Branch Instructions<br>(br, br_if, br_table)"]
    control --> func["Function Flow<br>(call, return)"]
    control --> misc["Miscellaneous<br>(unreachable, nop)"]
    
    param --> drop["drop"]
    param --> select["select"]
    
    var --> local["Local Variables<br>(get, set, tee)"]
    var --> global["Global Variables<br>(get, set)"]
    
    mem --> loads["Load Operations"]
    mem --> stores["Store Operations"]
    mem --> msize["memory.size"]
    mem --> mgrow["memory.grow"]
    
    num --> const["Constants"]
    num --> unary["Unary Operations"]
    num --> binary["Binary Operations"]
    num --> test["Tests (eqz)"]
    num --> compare["Comparisons"]
    num --> conv["Type Conversions"]
```

Sources: `test/dump/binary.txt`, `test/dump/unary.txt`, `test/dump/compare.txt`, `test/dump/block.txt`, `test/dump/if.txt`, `test/dump/loop.txt`, `test/dump/call.txt`, `test/dump/return.txt`, `test/spec/select.txt`, `test/dump/load.txt`, `test/dump/store.txt`

## Stack-Based Execution Model

WebAssembly uses a stack-based execution model where instructions consume values from the stack and push results back.

```mermaid
sequenceDiagram
    participant Stack
    participant Instruction
    
    Note over Stack: Initial Stack State<br>[value1, value2, ...]
    Stack->>Instruction: Pop operands
    Note over Instruction: Execute instruction
    Instruction->>Stack: Push results
    Note over Stack: New Stack State<br>[result, ...]
```

Sources: `test/dump/const.txt`, `test/dump/binary.txt`, `test/dump/unary.txt`

## Instruction Encoding

In WABT's binary format, WebAssembly instructions are encoded as follows:

```mermaid
graph LR
    opcode["Opcode<br>(1 byte)"] --> immediate["Immediate Values<br>(Optional)"]
    
    subgraph "Example: i32.const 42"
        i32const["0x41<br>(i32.const)"] --> value["0x2A<br>(42 in LEB128)"]
    end
```

The immediate values depend on the instruction type:
- Constants: LEB128 integers or IEEE 754 floating-points
- Memory operations: alignment and offset immediates
- Control structures: block type and nested instructions

Sources: `test/dump/const.txt`, `test/dump/load.txt`, `test/dump/store.txt`, `test/dump/block.txt`

## Control Instructions

### Block Structures

Block structures define sequences of instructions with controlled flow.

| Instruction | Binary | Description |
|-------------|--------|-------------|
| `block [type]` | `0x02` + type | Start a block that can be branched to |
| `loop [type]` | `0x03` + type | Start a loop that can be branched to (branch targets loop start) |
| `if [type]` | `0x04` + type | Conditional block |
| `else` | `0x05` | Start of else branch |
| `end` | `0x0B` | End a block structure |

Block type is encoded as:
- `0x40`: void (no value returned)
- `0x7F`: i32
- `0x7E`: i64
- `0x7D`: f32
- `0x7C`: f64

Example:
```
block i32      ;; Start block with i32 result type
  i32.const 1  ;; Push 1 onto stack
end            ;; End block, leaving i32 value on stack
```

Sources: `test/dump/block.txt`, `test/dump/if.txt`, `test/dump/loop.txt`

### Branch Instructions

Branch instructions control flow between blocks.

| Instruction | Binary | Description |
|-------------|--------|-------------|
| `br label` | `0x0C` + label index | Unconditional branch to label |
| `br_if label` | `0x0D` + label index | Conditional branch to label |
| `br_table labels default` | `0x0E` + table | Branch table (switch statement) |
| `return` | `0x0F` | Return from function |

Example:
```
block          ;; label 0
  i32.const 1
  br_if 0      ;; Branch to end of block if condition is true
  ;; Code here only executes if condition is false
end
```

Sources: `test/spec/switch.txt`, `test/dump/return.txt`, `test/spec/labels.txt`

### Function Flow

| Instruction | Binary | Description |
|-------------|--------|-------------|
| `call idx` | `0x10` + function index | Call function by index |
| `call_indirect type_idx` | `0x11` + type index | Call function indirectly |

Example:
```
i32.const 42  ;; Push argument
call 0        ;; Call function 0
```

Sources: `test/dump/call.txt`

### Miscellaneous Control Instructions

| Instruction | Binary | Description |
|-------------|--------|-------------|
| `unreachable` | `0x00` | Trap unconditionally |
| `nop` | `0x01` | No operation |

Sources: `test/spec/unreachable.txt`, `test/dump/nop.txt`

## Parametric Instructions

These instructions operate on values independent of their types.

| Instruction | Binary | Description |
|-------------|--------|-------------|
| `drop` | `0x1A` | Drop the top stack value |
| `select` | `0x1B` | Select one of two values based on condition |

Example:
```
i32.const 10  ;; First value
i32.const 20  ;; Second value
i32.const 1   ;; Condition (non-zero = true)
select        ;; If condition is true, selects first value (10)
```

Sources: `test/spec/select.txt`

## Memory Instructions

### Load Operations

Load operations read from memory and push values onto the stack.

| Instruction | Binary | Description |
|-------------|--------|-------------|
| `i32.load` | `0x28` + align + offset | Load i32 |
| `i64.load` | `0x29` + align + offset | Load i64 |
| `f32.load` | `0x2A` + align + offset | Load f32 |
| `f64.load` | `0x2B` + align + offset | Load f64 |
| `i32.load8_s` | `0x2C` + align + offset | Load 8 bits as signed i32 |
| `i32.load8_u` | `0x2D` + align + offset | Load 8 bits as unsigned i32 |
| `i32.load16_s` | `0x2E` + align + offset | Load 16 bits as signed i32 |
| `i32.load16_u` | `0x2F` + align + offset | Load 16 bits as unsigned i32 |
| `i64.load8_s` | `0x30` + align + offset | Load 8 bits as signed i64 |
| `i64.load8_u` | `0x31` + align + offset | Load 8 bits as unsigned i64 |
| `i64.load16_s` | `0x32` + align + offset | Load 16 bits as signed i64 |
| `i64.load16_u` | `0x33` + align + offset | Load 16 bits as unsigned i64 |
| `i64.load32_s` | `0x34` + align + offset | Load 32 bits as signed i64 |
| `i64.load32_u` | `0x35` + align + offset | Load 32 bits as unsigned i64 |

Example:
```
i32.const 0     ;; Memory address
i32.load        ;; Load 32-bit value from address 0
```

Sources: `test/dump/load.txt`, `test/dump/load-aligned.txt`

### Store Operations

Store operations write values to memory.

| Instruction | Binary | Description |
|-------------|--------|-------------|
| `i32.store` | `0x36` + align + offset | Store i32 |
| `i64.store` | `0x37` + align + offset | Store i64 |
| `f32.store` | `0x38` + align + offset | Store f32 |
| `f64.store` | `0x39` + align + offset | Store f64 |
| `i32.store8` | `0x3A` + align + offset | Store low 8 bits of i32 |
| `i32.store16` | `0x3B` + align + offset | Store low 16 bits of i32 |
| `i64.store8` | `0x3C` + align + offset | Store low 8 bits of i64 |
| `i64.store16` | `0x3D` + align + offset | Store low 16 bits of i64 |
| `i64.store32` | `0x3E` + align + offset | Store low 32 bits of i64 |

Example:
```
i32.const 0     ;; Memory address
i32.const 42    ;; Value to store
i32.store       ;; Store value 42 at address 0
```

Sources: `test/dump/store.txt`, `test/dump/store-aligned.txt`

## Numeric Instructions

### Constants

Constants push literal values onto the stack.

| Instruction | Binary | Description |
|-------------|--------|-------------|
| `i32.const value` | `0x41` + value | Push i32 constant |
| `i64.const value` | `0x42` + value | Push i64 constant |
| `f32.const value` | `0x43` + value | Push f32 constant |
| `f64.const value` | `0x44` + value | Push f64 constant |

Constants can be written in different formats:
```
i32.const 42                ;; Decimal
i32.const 0xFFFFFFFF        ;; Hexadecimal (-1 as unsigned 32-bit)
i32.const -0x80000000       ;; Min signed 32-bit integer

f32.const 3.14159           ;; Decimal floating point
f32.const 0x1.921fb6p+2     ;; Hexadecimal floating point (approx. pi)
f32.const inf               ;; Infinity
f32.const -inf              ;; Negative infinity
f32.const nan               ;; Not a number
```

Sources: `test/dump/const.txt`

### Unary Operations

Unary operations take one operand and produce one result.

| Type | Instruction | Binary | Description |
|------|-------------|--------|-------------|
| i32 | `i32.clz` | `0x67` | Count leading zeros |
| i32 | `i32.ctz` | `0x68` | Count trailing zeros |
| i32 | `i32.popcnt` | `0x69` | Count number of 1 bits |
| i32 | `i32.eqz` | `0x45` | 1 if value is 0, 0 otherwise |
| i64 | `i64.clz` | `0x79` | Count leading zeros |
| i64 | `i64.ctz` | `0x7A` | Count trailing zeros |
| i64 | `i64.popcnt` | `0x7B` | Count number of 1 bits |
| i64 | `i64.eqz` | `0x50` | 1 if value is 0, 0 otherwise |
| f32 | `f32.abs` | `0x8B` | Absolute value |
| f32 | `f32.neg` | `0x8C` | Negation |
| f32 | `f32.ceil` | `0x8D` | Ceiling (round up) |
| f32 | `f32.floor` | `0x8E` | Floor (round down) |
| f32 | `f32.trunc` | `0x8F` | Truncate (round toward zero) |
| f32 | `f32.nearest` | `0x90` | Round to nearest integer |
| f32 | `f32.sqrt` | `0x91` | Square root |
| f64 | `f64.abs` | `0x99` | Absolute value |
| f64 | `f64.neg` | `0x9A` | Negation |
| f64 | `f64.ceil` | `0x9B` | Ceiling (round up) |
| f64 | `f64.floor` | `0x9C` | Floor (round down) |
| f64 | `f64.trunc` | `0x9D` | Truncate (round toward zero) |
| f64 | `f64.nearest` | `0x9E` | Round to nearest integer |
| f64 | `f64.sqrt` | `0x9F` | Square root |

Sources: `test/dump/unary.txt`

### Binary Operations

Binary operations take two operands and produce one result.

| Type | Instruction | Binary | Description |
|------|-------------|--------|-------------|
| i32 | `i32.add` | `0x6A` | Addition |
| i32 | `i32.sub` | `0x6B` | Subtraction |
| i32 | `i32.mul` | `0x6C` | Multiplication |
| i32 | `i32.div_s` | `0x6D` | Signed division |
| i32 | `i32.div_u` | `0x6E` | Unsigned division |
| i32 | `i32.rem_s` | `0x6F` | Signed remainder |
| i32 | `i32.rem_u` | `0x70` | Unsigned remainder |
| i32 | `i32.and` | `0x71` | Bitwise AND |
| i32 | `i32.or` | `0x72` | Bitwise OR |
| i32 | `i32.xor` | `0x73` | Bitwise XOR |
| i32 | `i32.shl` | `0x74` | Shift left |
| i32 | `i32.shr_s` | `0x75` | Signed shift right |
| i32 | `i32.shr_u` | `0x76` | Unsigned shift right |
| i32 | `i32.rotl` | `0x77` | Rotate left |
| i32 | `i32.rotr` | `0x78` | Rotate right |
| i64 | `i64.add` | `0x7C` | Addition |
| i64 | `i64.sub` | `0x7D` | Subtraction |
| i64 | `i64.mul` | `0x7E` | Multiplication |
| i64 | `i64.div_s` | `0x7F` | Signed division |
| i64 | `i64.div_u` | `0x80` | Unsigned division |
| i64 | `i64.rem_s` | `0x81` | Signed remainder |
| i64 | `i64.rem_u` | `0x82` | Unsigned remainder |
| i64 | `i64.and` | `0x83` | Bitwise AND |
| i64 | `i64.or` | `0x84` | Bitwise OR |
| i64 | `i64.xor` | `0x85` | Bitwise XOR |
| i64 | `i64.shl` | `0x86` | Shift left |
| i64 | `i64.shr_s` | `0x87` | Signed shift right |
| i64 | `i64.shr_u` | `0x88` | Unsigned shift right |
| i64 | `i64.rotl` | `0x89` | Rotate left |
| i64 | `i64.rotr` | `0x8A` | Rotate right |
| f32 | `f32.add` | `0x92` | Addition |
| f32 | `f32.sub` | `0x93` | Subtraction |
| f32 | `f32.mul` | `0x94` | Multiplication |
| f32 | `f32.div` | `0x95` | Division |
| f32 | `f32.min` | `0x96` | Minimum |
| f32 | `f32.max` | `0x97` | Maximum |
| f32 | `f32.copysign` | `0x98` | Copy sign from second operand |
| f64 | `f64.add` | `0xA0` | Addition |
| f64 | `f64.sub` | `0xA1` | Subtraction |
| f64 | `f64.mul` | `0xA2` | Multiplication |
| f64 | `f64.div` | `0xA3` | Division |
| f64 | `f64.min` | `0xA4` | Minimum |
| f64 | `f64.max` | `0xA5` | Maximum |
| f64 | `f64.copysign` | `0xA6` | Copy sign from second operand |

Sources: `test/dump/binary.txt`

### Comparison Operations

Comparison operations take two operands and produce an i32 result (1 for true, 0 for false).

| Type | Instruction | Binary | Description |
|------|-------------|--------|-------------|
| i32 | `i32.eq` | `0x46` | Equal |
| i32 | `i32.ne` | `0x47` | Not equal |
| i32 | `i32.lt_s` | `0x48` | Signed less than |
| i32 | `i32.lt_u` | `0x49` | Unsigned less than |
| i32 | `i32.gt_s` | `0x4A` | Signed greater than |
| i32 | `i32.gt_u` | `0x4B` | Unsigned greater than |
| i32 | `i32.le_s` | `0x4C` | Signed less than or equal |
| i32 | `i32.le_u` | `0x4D` | Unsigned less than or equal |
| i32 | `i32.ge_s` | `0x4E` | Signed greater than or equal |
| i32 | `i32.ge_u` | `0x4F` | Unsigned greater than or equal |
| i64 | `i64.eq` | `0x51` | Equal |
| i64 | `i64.ne` | `0x52` | Not equal |
| i64 | `i64.lt_s` | `0x53` | Signed less than |
| i64 | `i64.lt_u` | `0x54` | Unsigned less than |
| i64 | `i64.gt_s` | `0x55` | Signed greater than |
| i64 | `i64.gt_u` | `0x56` | Unsigned greater than |
| i64 | `i64.le_s` | `0x57` | Signed less than or equal |
| i64 | `i64.le_u` | `0x58` | Unsigned less than or equal |
| i64 | `i64.ge_s` | `0x59` | Signed greater than or equal |
| i64 | `i64.ge_u` | `0x5A` | Unsigned greater than or equal |
| f32 | `f32.eq` | `0x5B` | Equal |
| f32 | `f32.ne` | `0x5C` | Not equal |
| f32 | `f32.lt` | `0x5D` | Less than |
| f32 | `f32.gt` | `0x5E` | Greater than |
| f32 | `f32.le` | `0x5F` | Less than or equal |
| f32 | `f32.ge` | `0x60` | Greater than or equal |
| f64 | `f64.eq` | `0x61` | Equal |
| f64 | `f64.ne` | `0x62` | Not equal |
| f64 | `f64.lt` | `0x63` | Less than |
| f64 | `f64.gt` | `0x64` | Greater than |
| f64 | `f64.le` | `0x65` | Less than or equal |
| f64 | `f64.ge` | `0x66` | Greater than or equal |

Sources: `test/dump/compare.txt`

### Conversion Instructions

Conversion instructions convert between numeric types.

```mermaid
graph TD
    subgraph "Type Conversions"
        i32["i32"] --> |"i64.extend_i32_s<br>i64.extend_i32_u"| i64["i64"]
        i64 --> |"i32.wrap_i64"| i32
        
        i32 --> |"f32.convert_i32_s<br>f32.convert_i32_u"| f32["f32"]
        i32 --> |"f64.convert_i32_s<br>f64.convert_i32_u"| f64["f64"]
        
        i64 --> |"f32.convert_i64_s<br>f32.convert_i64_u"| f32
        i64 --> |"f64.convert_i64_s<br>f64.convert_i64_u"| f64
        
        f32 --> |"i32.trunc_f32_s<br>i32.trunc_f32_u"| i32
        f32 --> |"i64.trunc_f32_s<br>i64.trunc_f32_u"| i64
        
        f64 --> |"i32.trunc_f64_s<br>i32.trunc_f64_u"| i32
        f64 --> |"i64.trunc_f64_s<br>i64.trunc_f64_u"| i64
        
        f32 --> |"f64.promote_f32"| f64
        f64 --> |"f32.demote_f64"| f32
    end
    
    subgraph "Reinterpretation"
        ri32["i32"] --> |"f32.reinterpret_i32"| rf32["f32"]
        rf32 --> |"i32.reinterpret_f32"| ri32
        
        ri64["i64"] --> |"f64.reinterpret_i64"| rf64["f64"]
        rf64 --> |"i64.reinterpret_f64"| ri64
    end
```

| Type Conversion | Binary | Description |
|-----------------|--------|-------------|
| `i32.wrap_i64` | `0xA7` | Wrap i64 to i32 |
| `i32.trunc_f32_s` | `0xA8` | Truncate f32 to signed i32 |
| `i32.trunc_f32_u` | `0xA9` | Truncate f32 to unsigned i32 |
| `i32.trunc_f64_s` | `0xAA` | Truncate f64 to signed i32 |
| `i32.trunc_f64_u` | `0xAB` | Truncate f64 to unsigned i32 |
| `i64.extend_i32_s` | `0xAC` | Extend signed i32 to i64 |
| `i64.extend_i32_u` | `0xAD` | Extend unsigned i32 to i64 |
| `i64.trunc_f32_s` | `0xAE` | Truncate f32 to signed i64 |
| `i64.trunc_f32_u` | `0xAF` | Truncate f32 to unsigned i64 |
| `i64.trunc_f64_s` | `0xB0` | Truncate f64 to signed i64 |
| `i64.trunc_f64_u` | `0xB1` | Truncate f64 to unsigned i64 |
| `f32.convert_i32_s` | `0xB2` | Convert signed i32 to f32 |
| `f32.convert_i32_u` | `0xB3` | Convert unsigned i32 to f32 |
| `f32.convert_i64_s` | `0xB4` | Convert signed i64 to f32 |
| `f32.convert_i64_u` | `0xB5` | Convert unsigned i64 to f32 |
| `f32.demote_f64` | `0xB6` | Demote f64 to f32 |
| `f64.convert_i32_s` | `0xB7` | Convert signed i32 to f64 |
| `f64.convert_i32_u` | `0xB8` | Convert unsigned i32 to f64 |
| `f64.convert_i64_s` | `0xB9` | Convert signed i64 to f64 |
| `f64.convert_i64_u` | `0xBA` | Convert unsigned i64 to f64 |
| `f64.promote_f32` | `0xBB` | Promote f32 to f64 |
| `i32.reinterpret_f32` | `0xBC` | Reinterpret f32 bits as i32 |
| `i64.reinterpret_f64` | `0xBD` | Reinterpret f64 bits as i64 |
| `f32.reinterpret_i32` | `0xBE` | Reinterpret i32 bits as f32 |
| `f64.reinterpret_i64` | `0xBF` | Reinterpret i64 bits as f64 |

Sources: `test/dump/convert.txt`, `test/dump/cast.txt`

## Instruction Stack Effects

The following diagram shows the stack effect of some common WebAssembly instructions:

```mermaid
graph TD
    subgraph "Constants"
        const["i32.const val"] --> |"[] → [i32]"| stack1["Stack"]
    end
    
    subgraph "Unary Operations"
        unary["i32.eqz"] --> |"[i32] → [i32]"| stack2["Stack"]
    end
    
    subgraph "Binary Operations"
        binary["i32.add"] --> |"[i32, i32] → [i32]"| stack3["Stack"]
    end
    
    subgraph "Control Flow"
        if["if"] --> |"[i32] → []"| stack4["Stack"]
        block["block"] --> |"[] → []"| stack5["Stack"]
    end
    
    subgraph "Memory Operations"
        load["i32.load"] --> |"[i32] → [i32]"| stack6["Stack"]
        store["i32.store"] --> |"[i32, i32] → []"| stack7["Stack"]
    end
```

Sources: All test files

## Instruction Validation

WebAssembly enforces strict type checking during validation. Each instruction expects specific types on the stack and produces specific result types.

Common validation errors include:
- Type mismatch (operand types don't match instruction expectations)
- Stack underflow (not enough values on stack)
- Unreachable code (code after an unconditional branch)

Example of type mismatch error:
```
i32.const 0
f32.neg        ;; Error: f32.neg expects [f32] but got [i32]
```

Sources: `test/spec/select.txt`, `test/spec/labels.txt`