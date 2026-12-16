<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/wabt · page 2 Core System Architecture · fetched 2026-11-16 -->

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

