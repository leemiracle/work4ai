# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [build/build-dotnet](build/build-dotnet)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/build-rust](build/build-rust)
- [build/ci-install-rust.sh](build/ci-install-rust.sh)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/npm-fix-json.py](build/npm-fix-json.py)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/Directory.Build.props](src/csharp/Directory.Build.props)
- [src/csharp/Iced.snk](src/csharp/Iced.snk)
- [src/csharp/Intel/Generator/Formatters/FormatterConstants.cs](src/csharp/Intel/Generator/Formatters/FormatterConstants.cs)
- [src/csharp/Intel/Generator/Generator.csproj](src/csharp/Intel/Generator/Generator.csproj)
- [src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj](src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj)
- [src/csharp/Intel/Iced.sln](src/csharp/Intel/Iced.sln)
- [src/csharp/Intel/Iced/Iced.csproj](src/csharp/Intel/Iced/Iced.csproj)
- [src/csharp/Intel/Iced/Intel/FormatterConstants.cs](src/csharp/Intel/Iced/Intel/FormatterConstants.cs)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj)
- [src/csharp/Intel/README.md](src/csharp/Intel/README.md)
- [src/java/iced-x86/README.md](src/java/iced-x86/README.md)
- [src/java/iced-x86/pom.xml](src/java/iced-x86/pom.xml)
- [src/rust/iced-x86-fzgt/Cargo.toml](src/rust/iced-x86-fzgt/Cargo.toml)
- [src/rust/iced-x86-js/Cargo.toml](src/rust/iced-x86-js/Cargo.toml)
- [src/rust/iced-x86-js/README.md](src/rust/iced-x86-js/README.md)
- [src/rust/iced-x86-lua/Cargo.toml](src/rust/iced-x86-lua/Cargo.toml)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/Cargo.toml](src/rust/iced-x86-py/Cargo.toml)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/docs/conf.py](src/rust/iced-x86-py/docs/conf.py)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/setup.py](src/rust/iced-x86-py/setup.py)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/Cargo.toml](src/rust/iced-x86/Cargo.toml)
- [src/rust/iced-x86/README.md](src/rust/iced-x86/README.md)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)
- [src/rust/iced-x86/src/lib.rs](src/rust/iced-x86/src/lib.rs)
- [src/rust/loona/Cargo.toml](src/rust/loona/Cargo.toml)

</details>



This page provides a high-level introduction to iced, a blazing fast and correct x86/x64 instruction decoder, disassembler, assembler, and encoder. The library supports multiple programming languages and provides a comprehensive API for processing x86/x64 instructions.

## Introduction

Iced is a suite of libraries for working with x86/x64 (16/32/64-bit) instructions. Its primary capabilities include:

- Decoding raw bytes into instructions
- Encoding instructions back into bytes
- Formatting instructions into human-readable assembly syntax
- Analyzing instructions to extract metadata like register usage
- Assembling instructions programmatically

The library is designed with performance, correctness, and multi-language support as key goals. It has been thoroughly tested against other disassemblers and assemblers, including xed, gas, objdump, masm, dumpbin, nasm, and ndisasm.

Sources: [README.md:1-17](), [src/rust/iced-x86/README.md:1-21](), [src/rust/iced-x86/Cargo.toml:1-15]()

## Core Architecture

Iced is built around several key components that work together to provide its functionality:

```mermaid
graph TD
    subgraph "Core Components"
        Decoder["Decoder"]
        Instruction["Instruction"]
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
        Formatter["Formatter"]
        InstructionInfo["InstructionInfo"]
    end

    Decoder -->|"decodes bytes to"| Instruction
    Instruction -->|"encoded by"| Encoder
    Instruction -->|"analyzed by"| InstructionInfo
    Instruction -->|"formatted by"| Formatter
    BlockEncoder -->|"uses"| Encoder
    
    subgraph "Formatters"
        Formatter --> MasmFormatter["MasmFormatter"]
        Formatter --> NasmFormatter["NasmFormatter"]
        Formatter --> GasFormatter["GasFormatter"]
        Formatter --> IntelFormatter["IntelFormatter"]
        Formatter --> FastFormatter["FastFormatter"]
    end
    
    subgraph "Supporting Data"
        Code["Code (enum)"]
        Register["Register (enum)"]
        OpKind["OpKind (enum)"]
        MemorySize["MemorySize (enum)"]
    end

    Instruction --- Code
    Instruction --- Register
    Instruction --- OpKind
```

### Key Components:

1. **Decoder**: Converts raw bytes into `Instruction` objects
2. **Instruction**: Represents a single x86/x64 instruction with all its properties
3. **Encoder**: Converts `Instruction` objects back into bytes
4. **BlockEncoder**: Encodes a block of instructions, handling branches and references
5. **Formatter**: Formats `Instruction` objects into human-readable assembly text
6. **InstructionInfo**: Provides detailed information about instructions

Sources: [src/rust/iced-x86/src/lib.rs:126-187](), [src/csharp/Intel/Iced/Iced.csproj:1-41](), [src/rust/iced-x86/README.md:82-95]()

## Processing Pipeline

```mermaid
flowchart LR
    RawBytes["Raw Bytes"] --> Decoder
    Decoder --> Instruction
    
    Instruction --> Formatter --> AssemblyText["Assembly Text"]
    Instruction --> InstructionInfo --> RegistersMemory["Registers/Memory Info"]
    Instruction --> Encoder --> EncodedBytes["Encoded Bytes"]
    
    CodeAssembler["Code Assembler"] --> Instruction
    
    subgraph "Instruction Analysis"
        InstructionInfo
        RegistersMemory
    end
    
    subgraph "Text Representation"
        Formatter
        AssemblyText
    end
```

This pipeline illustrates how data flows through the library when performing typical operations like disassembly, analysis, and re-encoding of instructions.

Sources: [src/rust/iced-x86/README.md:81-175](), [src/csharp/Intel/README.md:81-152]()

## Multi-Language Support

Iced provides implementations in multiple programming languages, with Rust and C# being the primary implementations and other languages supported through bindings:

```mermaid
graph TD
    subgraph "Primary Implementations"
        Rust["Rust Core Library"]
        CSharp["C# Implementation"]
    end
    
    subgraph "Ported Implementation"
        Java["Java Port"]
    end
    
    subgraph "Bindings"
        JavaScript["JavaScript/WASM"]
        Python["Python"]
        Lua["Lua"]
    end
    
    Rust -->|"binds to"| JavaScript
    Rust -->|"binds to"| Python
    Rust -->|"binds to"| Lua
    
    CSharp -.->|"ported to"| Java
    CSharp -.->|"shared design"| Rust
    
    subgraph "Binding Technologies"
        WasmBindgen["wasm-bindgen"]
        PyO3["PyO3"]
        Loona["Loona"]
    end
    
    Rust --- WasmBindgen
    WasmBindgen --- JavaScript
    Rust --- PyO3
    PyO3 --- Python
    Rust --- Loona
    Loona --- Lua
```

### Language Implementations:

1. **Rust**: The core implementation with all features
2. **C#**: Full implementation with similar features to Rust
3. **Java**: Port of the C# version
4. **JavaScript**: Bindings to Rust via WebAssembly
5. **Python**: Bindings to Rust via PyO3
6. **Lua**: Bindings to Rust via Loona

Sources: [README.md:18-26](), [src/rust/iced-x86-js/Cargo.toml:1-40](), [src/rust/iced-x86-py/Cargo.toml:1-30](), [src/rust/iced-x86-lua/Cargo.toml:1-36](), [src/java/iced-x86/pom.xml:1-40]()

## Feature Overview

Iced provides a comprehensive set of features for working with x86/x64 instructions:

| Feature | Description |
|---------|-------------|
| **Instruction Decoding** | Convert raw bytes to structured `Instruction` objects |
| **Instruction Encoding** | Convert `Instruction` objects back to bytes |
| **Block Encoding** | Handle blocks of instructions, fixing branches and references |
| **Assembly Formatting** | Format instructions in MASM, NASM, GAS (AT&T), and Intel syntaxes |
| **Code Assembly** | Create instructions programmatically (e.g., `asm.mov(eax, edx)`) |
| **Instruction Analysis** | Get detailed information about instructions (registers, memory, flags) |
| **Control Flow Analysis** | Analyze branches, calls, and other control flow instructions |

### Performance Metrics:

- Decodes >250 MB/s
- Decode+format >130 MB/s
- Compact instruction representation (40 bytes per instruction)
- No memory allocation during decoding

Sources: [README.md:6-16](), [src/rust/iced-x86/README.md:9-21](), [src/csharp/Intel/README.md:6-17]()

## Build and CI/CD Pipeline

Iced uses GitHub Actions for continuous integration and deployment across all language implementations:

```mermaid
flowchart TD
    subgraph "CI/CD Triggers"
        Push["Push to master"]
        PR["Pull Request"]
        Release["Create Release"]
    end
    
    subgraph "Build Jobs"
        BuildDotnet["Build C#"]
        BuildJava["Build Java"]
        BuildRust["Build Rust"]
        BuildJS["Build JavaScript"]
        BuildPython["Build Python"]
        BuildLua["Build Lua"]
    end
    
    Push --> BuildWorkflow["GitHub CI Workflow"]
    PR --> BuildWorkflow
    Release --> ReleaseWorkflow["Release Workflow"]
    
    BuildWorkflow --> BuildDotnet & BuildJava & BuildRust & BuildJS & BuildPython & BuildLua
    ReleaseWorkflow --> BuildDotnet & BuildJava & BuildRust & BuildJS & BuildPython
    
    subgraph "Package Publishing"
        NuGet["NuGet (.NET)"]
        CratesIo["crates.io (Rust)"]
        PyPI["PyPI (Python)"]
        NPM["npm (JavaScript)"]
        Maven["Maven Central (Java)"]
    end
    
    ReleaseWorkflow --> NuGet & CratesIo & PyPI & NPM & Maven
```

The build system is designed to:

1. Build and test all language implementations
2. Generate code coverage reports
3. Publish packages to appropriate package repositories
4. Support cross-platform builds (Windows, Linux, macOS)

Sources: [.github/workflows/build.yml:1-30](), [.github/workflows/release.yml:1-40](), [build/build-rust:1-40](), [build/build-dotnet:1-40](), [build/build-python:1-40](), [build/build-js:1-40](), [build/build-java:1-31]()

## Feature Configuration

Iced is highly modular, allowing users to include only the features they need. This is particularly important for the Rust implementation, which uses Cargo features for configuration:

| Feature Category | Available Features |
|-----------------|-------------------|
| **Core Features** | decoder, encoder, block_encoder, op_code_info, instr_info |
| **Formatters** | gas, intel, masm, nasm, fast_fmt |
| **Code Generation** | code_asm |
| **Environment** | std, no_std |
| **Instruction Sets** | mvex, no_vex, no_evex, no_xop, no_d3now |

This modular approach allows for minimal binary sizes when only specific functionality is needed.

Sources: [src/rust/iced-x86/Cargo.toml:17-41](), [src/rust/iced-x86/README.md:42-62](), [src/rust/iced-x86/src/iced_features.rs:1-80]()

## Usage Examples

For detailed usage examples of how to use iced, refer to the following pages:

- [Instruction Structure](#2.1) - Understanding the core `Instruction` object
- [Decoder](#2.2) - How to decode raw bytes into instructions
- [Encoder](#2.3) - How to encode instructions back to bytes
- [Formatters](#2.5) - How to format instructions as text
- [Instruction Info](#2.6) - How to analyze instructions

For language-specific documentation, see:

- [C# Implementation](#3.1)
- [Rust Implementation](#3.2)
- [JavaScript Bindings](#3.3)
- [Python Bindings](#3.4)
- [Lua Bindings](#3.5)
- [Java Implementation](#3.6)

Sources: [README.md:18-26](), [src/rust/iced-x86/README.md:68-604](), [src/csharp/Intel/README.md:70-1022]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/build-dotnet](build/build-dotnet)
- [build/build-rust](build/build-rust)
- [build/ci-install-rust.sh](build/ci-install-rust.sh)
- [build/npm-fix-json.py](build/npm-fix-json.py)
- [src/csharp/Directory.Build.props](src/csharp/Directory.Build.props)
- [src/csharp/Iced.snk](src/csharp/Iced.snk)
- [src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs](src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs)
- [src/csharp/Intel/Generator/Formatters/FormatterConstants.cs](src/csharp/Intel/Generator/Formatters/FormatterConstants.cs)
- [src/csharp/Intel/Generator/Generator.csproj](src/csharp/Intel/Generator/Generator.csproj)
- [src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj](src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj)
- [src/csharp/Intel/Iced.sln](src/csharp/Intel/Iced.sln)
- [src/csharp/Intel/Iced/Iced.csproj](src/csharp/Intel/Iced/Iced.csproj)
- [src/csharp/Intel/Iced/Intel/FormatterConstants.cs](src/csharp/Intel/Iced/Intel/FormatterConstants.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj)
- [src/csharp/Intel/README.md](src/csharp/Intel/README.md)
- [src/java/iced-x86/README.md](src/java/iced-x86/README.md)
- [src/java/iced-x86/pom.xml](src/java/iced-x86/pom.xml)
- [src/rust/iced-x86-fzgt/Cargo.toml](src/rust/iced-x86-fzgt/Cargo.toml)
- [src/rust/iced-x86-js/Cargo.toml](src/rust/iced-x86-js/Cargo.toml)
- [src/rust/iced-x86-js/README.md](src/rust/iced-x86-js/README.md)
- [src/rust/iced-x86-lua/Cargo.toml](src/rust/iced-x86-lua/Cargo.toml)
- [src/rust/iced-x86-py/Cargo.toml](src/rust/iced-x86-py/Cargo.toml)
- [src/rust/iced-x86-py/docs/conf.py](src/rust/iced-x86-py/docs/conf.py)
- [src/rust/iced-x86-py/setup.py](src/rust/iced-x86-py/setup.py)
- [src/rust/iced-x86/Cargo.toml](src/rust/iced-x86/Cargo.toml)
- [src/rust/iced-x86/README.md](src/rust/iced-x86/README.md)
- [src/rust/iced-x86/src/block_enc/enums.rs](src/rust/iced-x86/src/block_enc/enums.rs)
- [src/rust/iced-x86/src/code.rs](src/rust/iced-x86/src/code.rs)
- [src/rust/iced-x86/src/decoder.rs](src/rust/iced-x86/src/decoder.rs)
- [src/rust/iced-x86/src/encoder/enums.rs](src/rust/iced-x86/src/encoder/enums.rs)
- [src/rust/iced-x86/src/enums.rs](src/rust/iced-x86/src/enums.rs)
- [src/rust/iced-x86/src/formatter/enums.rs](src/rust/iced-x86/src/formatter/enums.rs)
- [src/rust/iced-x86/src/formatter/enums_shared.rs](src/rust/iced-x86/src/formatter/enums_shared.rs)
- [src/rust/iced-x86/src/instruction.rs](src/rust/iced-x86/src/instruction.rs)
- [src/rust/iced-x86/src/lib.rs](src/rust/iced-x86/src/lib.rs)
- [src/rust/iced-x86/src/memory_size.rs](src/rust/iced-x86/src/memory_size.rs)
- [src/rust/iced-x86/src/mnemonic.rs](src/rust/iced-x86/src/mnemonic.rs)
- [src/rust/iced-x86/src/register.rs](src/rust/iced-x86/src/register.rs)
- [src/rust/loona/Cargo.toml](src/rust/loona/Cargo.toml)

</details>



This document describes the high-level architecture of the iced-x86 library, explaining its core components and how they interact with each other. For specific feature documentation, see [Features](#1.2). For details on language implementations, see [Language Support](#1.3).

## Overview

iced-x86 is a cross-platform, multi-language library for x86/x64 instruction processing. Its core functionality revolves around decoding raw machine code bytes into meaningful instructions, encoding instructions back to machine code, and formatting instructions into human-readable assembly syntax.

The library is implemented in multiple languages with a common design and feature set, making it accessible across different platforms and language ecosystems. Most language implementations are built as bindings around the core Rust implementation, with C# and Java having their own native implementations.

```mermaid
graph TD
    subgraph "Core Architecture"
        Instruction["Instruction"] 
        Decoder["Decoder"]
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
        Formatter["Formatter"]
        InstructionInfo["InstructionInfo"]
        CodeAssembler["CodeAssembler"]
    end

    Decoder -->|"decodes to"| Instruction
    Instruction -->|"encoded by"| Encoder
    Instruction -->|"analyzed by"| InstructionInfo  
    Instruction -->|"formatted by"| Formatter
    Encoder -->|"uses"| BlockEncoder
    CodeAssembler -->|"creates"| Instruction
    
    subgraph "Supporting Types"
        Code["Code enum"]
        Register["Register enum"]
        OpKind["OpKind enum"]
        MemorySize["MemorySize enum"]
        Mnemonic["Mnemonic enum"]
    end
    
    Instruction --- Code
    Instruction --- Register
    Instruction --- OpKind
    Instruction --- MemorySize
    Code --- Mnemonic
```

Sources: [src/rust/iced-x86/src/lib.rs:1-187](), [src/rust/iced-x86/src/instruction.rs:1-720](), [README.md:1-34]()

## Core Components

### Instruction Structure

The `Instruction` struct is the central data structure in iced-x86. It represents a single x86/x64 assembly instruction and contains all the information needed to analyze, encode, or format it.

The `Instruction` struct is carefully designed to be compact (40 bytes) while containing all necessary information:

```mermaid
classDiagram
    class Instruction {
        next_rip: u64
        mem_displ: u64
        flags1: u32
        immediate: u32
        code: Code
        mem_base_reg: Register
        mem_index_reg: Register
        regs[4]: Register
        op_kinds[4]: OpKind
        scale: InstrScale
        displ_size: u8
        len: u8
    }
```

Key properties of the `Instruction` struct:
- `code`: The specific instruction code (e.g., `Add_r32_rm32`)
- `op_kinds`: The types of operands (register, memory, immediate, etc.)
- `regs`: The registers used by the instruction
- `len`: The length of the encoded instruction in bytes
- Memory operand information: base register, index register, scale, displacement
- Various flags for prefixes and specialized instruction features

Sources: [src/rust/iced-x86/src/instruction.rs:52-71]()

### Decoder

The `Decoder` component translates raw machine code bytes into `Instruction` objects. It handles all x86/x64 instruction encodings, including legacy, VEX, EVEX, and XOP formats.

```mermaid
graph TD
    subgraph "Decoder Components"
        Decoder["Decoder"]
        CodeReader["Data Pointer Management"]
        DecoderState["State"]
        DecoderTables["Opcode Tables"]
        OpCodeHandlers["OpCode Handlers"]
    end
    
    RawBytes["Raw Bytes"] --> Decoder
    DecoderState --> Decoder
    DecoderTables --> Decoder
    OpCodeHandlers --> Decoder
    Decoder --> CodeReader
    Decoder -->|"produces"| Instruction["Instruction"]
    
    subgraph "Decoder Options"
        DecoderOptions["DecoderOptions"]
        DecoderError["DecoderError"]
    end
    
    DecoderOptions --> Decoder
```

The `Decoder` maintains internal state while processing instructions, tracking information like:
- Current code bitness (16/32/64-bit mode)
- Instruction prefixes
- ModR/M byte information
- VEX/EVEX/XOP specific state

Key features:
- Zero memory allocation during decoding
- Support for all x86-16, x86-32, and x86-64 instructions
- Various options to control decoding behavior
- Fast decoding performance (>250 MB/s)

Sources: [src/rust/iced-x86/src/decoder.rs:495-783](), [README.md:5-11]()

### Encoder

The `Encoder` transforms `Instruction` objects back into machine code bytes. It can re-encode decoded instructions or encode newly created instructions.

```mermaid
graph TD
    subgraph "Encoder Components"
        Encoder["Encoder"]
        EncoderInternal["EncoderInternal"]
        OpCodeHandler["OpCodeHandler"]
        LegacyFormatter["Legacy Encoder"]
        VexFormatter["VEX Encoder"]
        EvexFormatter["EVEX Encoder"]
    end
    
    Instruction["Instruction"] --> Encoder
    Encoder --> EncoderInternal
    EncoderInternal --> OpCodeHandler
    OpCodeHandler --> LegacyFormatter
    OpCodeHandler --> VexFormatter
    OpCodeHandler --> EvexFormatter
    Encoder -->|"produces"| EncodedBytes["Encoded Bytes"]
```

The `Encoder` handles all instruction formats and ensures that the encoding is correct according to x86 specification. It requires detailed knowledge of the encoding rules for each instruction.

Sources: [README.md:14](), [src/rust/iced-x86/Cargo.toml:20-24]()

### Block Encoder

The `BlockEncoder` is a higher-level component that encodes multiple instructions as a block, with special handling for control flow instructions and branch targets.

```mermaid
graph TD
    subgraph "Block Encoder Components"
        BlockEncoder["BlockEncoder"]
        InstructionBlock["InstructionBlock"]
        Encoder["Encoder"]
        BranchOptimizer["Branch Optimizer"]
    end
    
    Instructions["Instructions with Labels"] --> BlockEncoder
    BlockEncoder --> InstructionBlock
    InstructionBlock --> Encoder
    BlockEncoder --> BranchOptimizer
    BlockEncoder -->|"produces"| EncodedBlock["Encoded Block"]
```

Key features:
- Handles branch targets and calculates branch offsets
- Can optimize branches (e.g., convert long branches to short when possible)
- Supports labels and references between instructions
- Useful for generating code with control flow

Sources: [src/rust/iced-x86/Cargo.toml:22](), [README.md:14]()

### Formatters

The `Formatter` components convert `Instruction` objects to human-readable assembly syntax. Multiple formatters are provided for different assembly syntax styles.

```mermaid
graph TD
    subgraph "Formatter Components"
        Formatter["Formatter trait"]
        MasmFormatter["MasmFormatter"]
        NasmFormatter["NasmFormatter"]
        GasFormatter["GasFormatter (AT&T)"]
        IntelFormatter["IntelFormatter (XED)"]
        FastFormatter["FastFormatter"]
    end
    
    Instruction["Instruction"] --> Formatter
    Formatter --> MasmFormatter
    Formatter --> NasmFormatter
    Formatter --> GasFormatter
    Formatter --> IntelFormatter
    Formatter --> FastFormatter
    
    FormatterOutput["FormatterOutput trait"]
    FormatterOptions["FormatterOptions"]
    
    FormatterOutput --> Formatter
    FormatterOptions --> Formatter
    
    Formatter -->|"produces"| AssemblyText["Assembly Text"]
```

Key features:
- Multiple syntax styles (MASM, NASM, GAS/AT&T, Intel/XED)
- Customizable output options (number bases, spacing, etc.)
- Symbol resolution for addresses and constants
- Fast formatting (specially optimized `FastFormatter`)

Sources: [src/rust/iced-x86/Cargo.toml:24-30](), [README.md:10]()

### Instruction Info

The `InstructionInfo` component provides detailed information about instructions, including which registers and memory are read or written, CPUID feature flags, flow control information, and more.

```mermaid
graph TD
    subgraph "Instruction Info Components"
        InstructionInfo["InstructionInfo"]
        OpCodeInfo["OpCodeInfo"]
        RegisterInfo["RegisterInfo"]
        FlowControl["FlowControl"]
        CpuidFeature["CpuidFeature"]
    end
    
    Instruction["Instruction"] --> InstructionInfo
    InstructionInfo --> OpCodeInfo
    InstructionInfo --> RegisterInfo
    InstructionInfo --> FlowControl
    InstructionInfo --> CpuidFeature
    
    subgraph "Register Access Info"
        UsedRegisters["UsedRegisters"]
        UsedMemory["UsedMemory"]
        RflagsInfo["RflagsInfo"]
    end
    
    InstructionInfo --> UsedRegisters
    InstructionInfo --> UsedMemory
    InstructionInfo --> RflagsInfo
```

This component is essential for tools that need to analyze code, such as disassemblers, debuggers, and code analyzers.

Sources: [src/rust/iced-x86/Cargo.toml:24](), [README.md:16]()

## Cross-Language Architecture

iced-x86 is designed to be used from multiple programming languages. The core design is shared, but implementation strategies vary.

```mermaid
graph TD
    subgraph "Core Implementations"
        RustCore["Rust Core Library"]
        CSharpImpl["C# Implementation"]
    end
    
    subgraph "Language Bindings"
        JSWasm["JavaScript (WASM)"]
        PythonBindings["Python Bindings"]
        LuaBindings["Lua Bindings"]
        JavaImpl["Java Implementation"]
    end
    
    subgraph "Binding Technologies"
        WasmBindgen["wasm-bindgen"]
        PyO3["PyO3"]
        Loona["Loona (Lua)"]
    end
    
    RustCore -->|"compiled to"| JSWasm
    RustCore -->|"bound via"| PythonBindings
    RustCore -->|"bound via"| LuaBindings
    
    WasmBindgen --- JSWasm
    PyO3 --- PythonBindings
    Loona --- LuaBindings
    
    CSharpImpl -.->|"shared design"| RustCore
    JavaImpl -.->|"ported from"| CSharpImpl
    
    subgraph "Code Generation"
        Generator["C# Code Generator"]
    end
    
    Generator -->|"generates code for"| RustCore
    Generator -->|"generates code for"| CSharpImpl
    Generator -->|"generates code for"| JavaImpl
    Generator -->|"generates code for"| JSWasm
    Generator -->|"generates code for"| PythonBindings
    Generator -->|"generates code for"| LuaBindings
```

Key aspects:
- Rust and C# have full native implementations
- JavaScript, Python, and Lua use bindings to the Rust implementation
- Java is ported from C#
- A common code generator ensures consistency across implementations

Sources: [src/rust/iced-x86-js/Cargo.toml:1-64](), [src/rust/iced-x86-py/Cargo.toml:1-40](), [src/rust/iced-x86-lua/Cargo.toml:1-17](), [src/java/iced-x86/pom.xml:1-187](), [src/csharp/Intel/Iced/Iced.csproj:1-63]()

### Code Generation System

The code generation system is crucial for maintaining consistency across language implementations. It generates instruction definitions, enums, tables, and other components from a shared specification.

```mermaid
graph TD
    subgraph "Source Data"
        InstructionDefs["InstructionDefs.txt"]
        RegisterDefs["Register Definitions"]
        OpCodeDefs["OpCode Definitions"]
        MemorySizeDefs["Memory Size Definitions"]
    end
    
    subgraph "Generator Components"
        Generator["C# Generator"]
        EnumsGenerator["EnumsGenerator"]
        RustEnumsGenerator["RustEnumsGenerator"]
        CSharpEnumsGenerator["CSharpEnumsGenerator"]
    end
    
    InstructionDefs --> Generator
    RegisterDefs --> Generator
    OpCodeDefs --> Generator
    MemorySizeDefs --> Generator
    
    Generator --> EnumsGenerator
    EnumsGenerator --> RustEnumsGenerator
    EnumsGenerator --> CSharpEnumsGenerator
    
    subgraph "Generated Files"
        RustEnums["Rust Enums"]
        CSharpEnums["C# Enums"]
        InstructionTables["Instruction Tables"]
        OpCodeHandlers["OpCode Handlers"]
    end
    
    RustEnumsGenerator --> RustEnums
    CSharpEnumsGenerator --> CSharpEnums
    Generator --> InstructionTables
    Generator --> OpCodeHandlers
```

The generator is written in C# and produces code for all language implementations, ensuring that they share the same instruction definitions, operand types, register definitions, and other fundamental components.

Sources: [src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs:14-128](), [build/build-rust:40-44]()

## Processing Pipeline

The core functionality of iced-x86 can be viewed as a pipeline for processing x86 instructions. Here's a high-level view of how instructions flow through the system:

```mermaid
graph LR
    subgraph "Decoding"
        RawBytes["Raw Bytes"]
        Decoder["Decoder"]
    end
    
    subgraph "Processing"
        Instruction["Instruction"]
        InstructionInfo["InstructionInfo"]
        Formatter["Formatter"]
    end
    
    subgraph "Encoding"
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
    end
    
    subgraph "Assembly"
        CodeAssembler["CodeAssembler"]
    end
    
    RawBytes --> Decoder
    Decoder --> Instruction
    
    Instruction --> InstructionInfo
    Instruction --> Formatter
    Formatter --> AssemblyText["Assembly Text"]
    
    Instruction --> Encoder
    Encoder --> EncodedBytes["Encoded Bytes"]
    
    Instruction --> BlockEncoder
    BlockEncoder --> EncodedBlock["Encoded Block"]
    
    CodeAssembler --> Instruction
```

This pipeline architecture allows for flexible use patterns:
- Decode and analyze: Convert machine code to instructions and analyze them
- Decode and format: Convert machine code to human-readable assembly
- Create and encode: Create instructions programmatically and generate machine code
- Modify and re-encode: Decode, modify, and re-encode instructions

Sources: [src/rust/iced-x86/README.md:68-179](), [src/rust/iced-x86/README.md:403-467]()

## Feature Flags and Customization

iced-x86 uses a feature flag system to allow users to include only the functionality they need, reducing binary size for resource-constrained environments.

```mermaid
graph TD
    subgraph "Core Features"
        Decoder["decoder"]
        Encoder["encoder"]
        BlockEncoder["block_encoder"]
        OpCodeInfo["op_code_info"]
        InstrInfo["instr_info"]
    end
    
    subgraph "Formatters"
        Gas["gas"]
        Intel["intel"]
        Masm["masm"]
        Nasm["nasm"]
        FastFmt["fast_fmt"]
    end
    
    subgraph "Special Features"
        CodeAsm["code_asm"]
        Mvex["mvex"]
        Serde["serde"]
    end
    
    subgraph "Exclusion Features"
        NoVex["no_vex"]
        NoEvex["no_evex"]
        NoXop["no_xop"]
        NoD3now["no_d3now"]
    end
    
    BlockEncoder --> Encoder
    OpCodeInfo --> Encoder
    CodeAsm --> BlockEncoder
```

Key feature flags:
- Core functionality: `decoder`, `encoder`, `block_encoder`, `instr_info`
- Formatters: `gas`, `intel`, `masm`, `nasm`, `fast_fmt`
- Special features: `code_asm` (for the assembler API), `mvex` (Knights Corner instructions)
- Exclusion features to reduce code size: `no_vex`, `no_evex`, `no_xop`, `no_d3now`

Sources: [src/rust/iced-x86/Cargo.toml:17-44](), [src/rust/iced-x86/README.md:42-67](), [src/rust/iced-x86-js/README.md:69-92]()

## Version and Package Management

iced-x86 is distributed through various package managers for different language ecosystems:

| Language | Package Repository | Package Name | Version |
|----------|-------------------|--------------|---------|
| Rust     | crates.io         | iced-x86     | 1.21.0  |
| C#       | NuGet             | Iced         | 1.21.0  |
| JavaScript | npm             | iced-x86     | 1.21.0  |
| Python   | PyPI              | iced-x86     | 1.21.0  |
| Java     | Maven Central     | iced-x86     | 1.21.0  |

Version numbering is synchronized across all implementations to ensure consistency.

Sources: [src/rust/iced-x86/Cargo.toml:2-3](), [src/csharp/Directory.Build.props:4-6](), [src/rust/iced-x86-py/setup.py:25-27](), [src/java/iced-x86/pom.xml:7-9](), [build/npm-fix-json.py:4]()

---

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/build-dotnet](build/build-dotnet)
- [build/build-rust](build/build-rust)
- [build/ci-install-rust.sh](build/ci-install-rust.sh)
- [build/npm-fix-json.py](build/npm-fix-json.py)
- [src/csharp/Directory.Build.props](src/csharp/Directory.Build.props)
- [src/csharp/Iced.snk](src/csharp/Iced.snk)
- [src/csharp/Intel/Generator/Formatters/FormatterConstants.cs](src/csharp/Intel/Generator/Formatters/FormatterConstants.cs)
- [src/csharp/Intel/Generator/Generator.csproj](src/csharp/Intel/Generator/Generator.csproj)
- [src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj](src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj)
- [src/csharp/Intel/Iced.sln](src/csharp/Intel/Iced.sln)
- [src/csharp/Intel/Iced/Iced.csproj](src/csharp/Intel/Iced/Iced.csproj)
- [src/csharp/Intel/Iced/Intel/FormatterConstants.cs](src/csharp/Intel/Iced/Intel/FormatterConstants.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj)
- [src/csharp/Intel/README.md](src/csharp/Intel/README.md)
- [src/java/iced-x86/README.md](src/java/iced-x86/README.md)
- [src/java/iced-x86/pom.xml](src/java/iced-x86/pom.xml)
- [src/rust/iced-x86-fzgt/Cargo.toml](src/rust/iced-x86-fzgt/Cargo.toml)
- [src/rust/iced-x86-js/Cargo.toml](src/rust/iced-x86-js/Cargo.toml)
- [src/rust/iced-x86-js/README.md](src/rust/iced-x86-js/README.md)
- [src/rust/iced-x86-lua/Cargo.toml](src/rust/iced-x86-lua/Cargo.toml)
- [src/rust/iced-x86-py/Cargo.toml](src/rust/iced-x86-py/Cargo.toml)
- [src/rust/iced-x86-py/docs/conf.py](src/rust/iced-x86-py/docs/conf.py)
- [src/rust/iced-x86-py/setup.py](src/rust/iced-x86-py/setup.py)
- [src/rust/iced-x86/Cargo.toml](src/rust/iced-x86/Cargo.toml)
- [src/rust/iced-x86/README.md](src/rust/iced-x86/README.md)
- [src/rust/iced-x86/src/lib.rs](src/rust/iced-x86/src/lib.rs)
- [src/rust/loona/Cargo.toml](src/rust/loona/Cargo.toml)

</details>



This page outlines the key features of iced-x86, a high-performance x86/x64 instruction decoder, disassembler, and assembler library. This document covers the capabilities of the library, the supported instruction sets, and the optional components that can be enabled or disabled. For information about the overall architecture, see [Architecture](#1.1), and for details on language implementations, see [Language Support](#1.3).

## Core Features

Iced-x86 provides a comprehensive set of tools for working with x86/x64 machine code:

- Complete instruction set support for 16/32/64-bit x86/x64
- High-performance decoder, encoder, and formatter
- Multiple assembly syntax formatters
- Code assembler for programmatically creating instructions
- Instruction information API for detailed instruction analysis
- Cross-platform and multi-language implementations

```mermaid
graph LR
    subgraph "Core Capabilities"
        Decode["Instruction Decoding"]
        Format["Assembly Formatting"]
        Assemble["Code Assembly"]
        Encode["Instruction Encoding"]
        Analyze["Instruction Analysis"]
    end

    Decode -->|produces| Instruction["Instruction Objects"]
    Instruction --> Format
    Instruction --> Encode
    Instruction --> Analyze
    Assemble -->|creates| Instruction
    
    subgraph "Implementation Details"
        HighPerf["High Performance<br>✓ >250 MB/s decoding<br>✓ >130 MB/s formatting<br>✓ No memory allocation"]
        SmallSize["Compact Representation<br>✓ 40 bytes per instruction"]
        CrossPlat["Cross Platform<br>✓ Rust, C#, Java, Python, JS"]
    end
```

Sources: [README.md:5-16](), [src/rust/iced-x86/README.md:9-21]()

## Supported Instruction Sets

Iced-x86 supports a comprehensive range of x86/x64 instruction sets, covering the full range of mainstream and specialized instructions.

| Instruction Family | Description | Status |
|-------------------|-------------|--------|
| Legacy x86 | Basic x86 instruction set (16/32/64-bit) | ✓ Supported |
| MMX | Multimedia Extensions | ✓ Supported |
| SSE | Streaming SIMD Extensions (SSE, SSE2, SSE3, SSSE3, SSE4.1, SSE4.2) | ✓ Supported |
| AVX | Advanced Vector Extensions (VEX-encoded) | ✓ Supported |
| AVX2 | Advanced Vector Extensions 2 | ✓ Supported |
| AVX-512 | 512-bit AVX extensions (EVEX-encoded) | ✓ Supported |
| AMD Extensions | 3DNow!, XOP | ✓ Supported |
| FMA | Fused Multiply-Add | ✓ Supported |
| BMI | Bit Manipulation Instructions | ✓ Supported |
| MVEX | Knights Corner instructions | ✓ Optional |

Specialized instruction support can be controlled through feature flags:

- `no_vex`: Disables VEX-encoded instructions (AVX, AVX2, etc.)
- `no_evex`: Disables EVEX-encoded instructions (AVX-512)
- `no_xop`: Disables AMD XOP instructions
- `no_d3now`: Disables AMD 3DNow! instructions
- `mvex`: Enables Intel Knights Corner MVEX instructions

```mermaid
graph TD
    subgraph "Instruction Set Support"
        Legacy["Legacy x86<br>(16/32/64-bit)"]
        SIMD["SIMD Extensions"]
        AMD["AMD Extensions"]
        Intel["Intel Extensions"]
    end
    
    SIMD --> MMX["MMX"]
    SIMD --> SSE["SSE/SSE2/SSE3/SSSE3/SSE4"]
    SIMD --> AVX["AVX (VEX)"]
    SIMD --> AVX2["AVX2"]
    SIMD --> AVX512["AVX-512 (EVEX)"]
    
    AMD --> ThreeD["3DNow!"]
    AMD --> XOP["XOP"]
    
    Intel --> BMI["Bit Manipulation<br>Instructions"]
    Intel --> FMA["Fused Multiply-Add"]
    Intel --> Knights["Knights Corner<br>(MVEX, optional)"]
```

Sources: [src/rust/iced-x86/Cargo.toml:36-40](), [src/rust/iced-x86-js/README.md:83-87](), [README.md:7-8]()

## Configurable Components

Iced-x86 is designed to be modular, allowing you to include only the components you need. This is controlled through feature flags in the build system.

### Core Components

| Component | Feature Flag | Description |
|-----------|--------------|-------------|
| Decoder | `decoder` | Converts binary machine code to instruction objects |
| Encoder | `encoder` | Converts instruction objects back to binary code |
| Block Encoder | `block_encoder` | Encodes blocks of instructions with support for fixing branches |
| Instruction Info | `instr_info` | Provides detailed information about instructions |
| OpCode Info | `op_code_info` | Exposes metadata about instruction opcodes |

### Formatters

| Formatter | Feature Flag | Description |
|-----------|--------------|-------------|
| MASM | `masm` | Microsoft Assembler syntax |
| NASM | `nasm` | Netwide Assembler syntax |
| GAS | `gas` | GNU Assembler (AT&T) syntax |
| Intel | `intel` | Intel (XED) syntax |
| Fast Formatter | `fast_fmt` | High-performance formatter (MASM syntax) |

### Additional Features

| Feature | Flag | Description |
|---------|------|-------------|
| Code Assembler | `code_asm` | API for programmatically creating instructions |
| No-STD Support | `no_std` | Support for `#![no_std]` environments in Rust |
| Serialization | `serde` | Serialization support for Rust via serde |

```mermaid
graph TB
    subgraph "Component Architecture"
        Decode["Decoder Module<br>(feature: decoder)"]
        Encode["Encoder Module<br>(feature: encoder)"]
        BlockEnc["Block Encoder<br>(feature: block_encoder)"]
        InstrInfo["Instruction Info<br>(feature: instr_info)"]
        OpInfo["OpCode Info<br>(feature: op_code_info)"]
        CodeAsm["Code Assembler<br>(feature: code_asm)"]
        
        subgraph "Formatters"
            MASM["MASM Formatter<br>(feature: masm)"]
            NASM["NASM Formatter<br>(feature: nasm)"]
            GAS["GAS Formatter<br>(feature: gas)"]
            Intel["Intel Formatter<br>(feature: intel)"]
            Fast["Fast Formatter<br>(feature: fast_fmt)"]
        end
    end
    
    Decode -->|creates| Instr["Instruction Object"]
    Instr --> Encode
    Instr --> BlockEnc
    Instr --> InstrInfo
    Instr --> OpInfo
    CodeAsm -->|creates| Instr
    
    Instr --> MASM
    Instr --> NASM
    Instr --> GAS
    Instr --> Intel
    Instr --> Fast
```

Sources: [src/rust/iced-x86/Cargo.toml:18-41](), [src/rust/iced-x86/src/lib.rs:127-186](), [src/rust/iced-x86-js/Cargo.toml:21-39]()

## Decoder Features

The decoder converts binary machine code into instruction objects with these capabilities:

- Support for all x86 and x64 modes (16/32/64-bit)
- High performance decoding (>250 MB/s)
- No memory allocation during decoding
- Decoding with or without instruction flow
- Multiple decoder options for special cases
- IP (Instruction Pointer) tracking

```mermaid
graph LR
    subgraph "Decoder Pipeline"
        Bytes["Raw Bytes"]
        CodeReader["Code Reader"]
        Decoder["Decoder"]
        Instruction["Instruction Object"]
    end
    
    Bytes --> CodeReader
    CodeReader --> Decoder
    Decoder --> Instruction
    
    subgraph "Decoder Options"
        BitMode["Bitness (16/32/64)"]
        IP["IP (RIP in 64-bit)"]
        Options["Options<br>- No pause (AMD)<br>- AMD branches<br>- VEX/EVEX options<br>- MVEX support"]
    end
    
    BitMode --> Decoder
    IP --> Decoder
    Options --> Decoder
```

Sources: [src/rust/iced-x86/README.md:81-94](), [src/rust/iced-x86-js/README.md:101-175]()

## Formatter Features

Iced-x86 provides multiple formatters for converting instructions to human-readable assembly language:

- Supports multiple syntax styles (MASM, NASM, GAS, Intel)
- Customizable output options
- Symbol resolver integration
- Colorized output support
- Specialized high-performance formatter

The formatters have these customization options:

| Option | Description |
|--------|-------------|
| Digit separator | Character used to separate digits (e.g., "`") |
| Prefix options | Control over instruction prefixes display |
| Operand spacing | Control character padding between operands |
| Mnemonic padding | Control alignment of operands |
| Symbol resolver | Custom resolution of addresses to symbols |
| Number base | Decimal, hexadecimal, etc. |
| Memory size info | Whether to show memory sizes |

```mermaid
graph TD
    subgraph "Formatter System"
        Instruction["Instruction Object"]
        Formatter["Formatter Base Class"]
        Output["Formatter Output"]
        
        Instruction --> Formatter
        Formatter --> Output
    end
    
    Formatter --> MASM["MASM Formatter"]
    Formatter --> NASM["NASM Formatter"]
    Formatter --> GAS["GAS (AT&T) Formatter"]
    Formatter --> Intel["Intel (XED) Formatter"]
    Formatter --> Fast["Fast Formatter<br>(~3.3x faster)"]
    
    subgraph "Formatting Extensions"
        SymbolResolver["Symbol Resolver<br>(address → symbol name)"]
        ColorOutput["Colorized Output<br>(syntax highlighting)"]
        Options["Formatting Options"]
    end
    
    SymbolResolver --> Formatter
    Options --> Formatter
    Output --> ColorOutput
```

Sources: [src/rust/iced-x86/README.md:274-402](), [src/rust/iced-x86-js/README.md:101-175](), [src/csharp/Intel/README.md:307-371]()

## Encoder and Block Encoder Features

The encoder system converts instruction objects back to machine code:

- **Basic Encoder**: Encodes individual instructions
- **Block Encoder**: Advanced features for blocks of instructions
  - Branch instruction fixing (short to near conversions)
  - RIP-relative addressing fixes when relocating code
  - Label support

```mermaid
graph TD
    subgraph "Encoder System"
        Instr["Instruction Object"]
        Encoder["Basic Encoder"]
        BlockEncoder["Block Encoder"]
        Result["Encoded Bytes"]
    end
    
    Instr --> Encoder
    Encoder --> Result
    
    Instr --> BlockEncoder
    BlockEncoder --> Result
    
    subgraph "Block Encoder Features"
        Labels["Label Support"]
        BranchFixes["Branch Fixing<br>(short/near/long)"]
        CodeReloc["Code Relocation"]
        RipRelative["RIP-Relative<br>Addressing Fixes"]
    end
    
    Labels --> BlockEncoder
    BranchFixes --> BlockEncoder
    CodeReloc --> BlockEncoder
    RipRelative --> BlockEncoder
```

Sources: [src/rust/iced-x86/README.md:404-601](), [src/rust/iced-x86-js/README.md:177-289]()

## Code Assembler Features

The Code Assembler API provides a high-level interface for programmatically creating instructions:

- Fluent API for creating instructions (e.g., `asm.mov(eax, edx)`)
- Support for all instruction forms
- Memory operand creation helpers
- Label support for managing code flow
- AVX-512 decorators (masking, zeroing, broadcasting)
- VEX/EVEX encoding control

```mermaid
graph LR
    subgraph "Code Assembler System"
        CodeAsm["Code Assembler"]
        Labels["Labels"]
        Prefixes["Instruction Prefixes"]
        Registers["Register Operands"]
        Memory["Memory Operands"]
        Instructions["Generated Instructions"]
        Bytes["Encoded Bytes"]
    end
    
    CodeAsm --> Instructions
    Labels --> CodeAsm
    Prefixes --> CodeAsm
    Registers --> CodeAsm
    Memory --> CodeAsm
    
    Instructions --> BlockEncoder["Block Encoder"]
    BlockEncoder --> Bytes
    
    subgraph "Advanced Features"
        AVX512["AVX-512 Support<br>- Masking (k1-k7)<br>- Zeroing/Merging<br>- Broadcasting<br>- Rounding control"]
        EncodingControl["Encoding Control<br>- VEX vs EVEX<br>- Optimization options"]
    end
    
    AVX512 --> CodeAsm
    EncodingControl --> CodeAsm
```

Sources: [src/rust/iced-x86/README.md:177-271](), [src/csharp/Intel/README.md:154-258](), [src/java/iced-x86/README.md:104-216]()

## Instruction Information API

The Instruction Information API provides detailed metadata about instructions:

- Registers read/written by the instruction
- Memory locations accessed
- RFLAGS bits affected
- Control flow information
- CPUID feature flags
- FPU stack usage
- Operation sizes
- Displacement and immediate value details

```mermaid
graph TD
    subgraph "Instruction Info System"
        Instruction["Instruction Object"]
        InfoFactory["InstructionInfoFactory"]
        InstrInfo["InstructionInfo Object"]
    end
    
    Instruction --> InfoFactory
    InfoFactory --> InstrInfo
    
    subgraph "Available Information"
        RegInfo["Register Usage<br>- Read registers<br>- Written registers<br>- Conditionally used"]
        MemInfo["Memory Access<br>- Read locations<br>- Written locations<br>- Size information"]
        Flags["RFLAGS Usage<br>- Read/written/undefined<br>- Cleared/set bits"]
        FlowInfo["Control Flow<br>- Branch type<br>- Call/return info"]
        FpuInfo["FPU Stack Usage"]
        CpuFeature["Required CPU Features"]
    end
    
    InstrInfo --> RegInfo
    InstrInfo --> MemInfo
    InstrInfo --> Flags
    InstrInfo --> FlowInfo
    InstrInfo --> FpuInfo
    InstrInfo --> CpuFeature
```

Sources: [src/rust/iced-x86/README.md:603-971](), [src/csharp/Intel/README.md:372-698]()

## Cross-Language Feature Support

Iced-x86 maintains feature parity across multiple language implementations:

| Feature | Rust | C# | Java | JavaScript | Python | Lua |
|---------|------|-----|------|-----------|--------|-----|
| Decoder | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Encoder | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Block Encoder | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| MASM Formatter | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| NASM Formatter | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GAS Formatter | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Intel Formatter | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Fast Formatter | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Instruction Info | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Code Assembler | ✓ | ✓ | ✓ | ○ | ○ | ○ |

✓ = Supported, ○ = Partial or limited support

Sources: [README.md:19-25](), [src/java/iced-x86/pom.xml:9-12](), [src/rust/iced-x86/Cargo.toml:18-41](), [src/rust/iced-x86-js/Cargo.toml:21-39](), [src/rust/iced-x86-py/Cargo.toml:1-40]()

## Performance Features

Iced-x86 is designed for high performance across all implementations:

- Rust implementation decodes >250 MB/s
- Combined decode+format speeds of >130 MB/s
- FastFormatter optimized for ~3.3x higher performance
- Compact instruction representation (40 bytes per instruction)
- No memory allocation during decoding
- Optimized build configurations

```mermaid
graph TD
    subgraph "Performance Optimization Areas"
        DecodePerf["Decoder Performance<br>> 250 MB/s"]
        FormatPerf["Formatter Performance<br>> 130 MB/s combined"]
        Memory["Memory Efficiency<br>- 40 bytes per instruction<br>- No allocation during decode"]
        BuildOpt["Build Optimizations<br>- Feature selection<br>- LTO support<br>- Size vs. speed options"]
    end
    
    subgraph "Performance Features By Component"
        FastFmt["Fast Formatter<br>~3.3x faster than standard formatters"]
        StreamAPI["Streaming API<br>No need to buffer all instructions"]
        ReuseInstr["Instruction Reuse<br>decode_out() to avoid allocation"]
        Iterators["Iterator Support<br>for efficient traversal"]
    end
```

Sources: [README.md:11-13](), [src/rust/iced-x86/README.md:12-14](), [src/rust/iced-x86-js/Cargo.toml:55-63]()

## Optional Features and Extensions

Iced-x86 includes several optional features that can be enabled as needed:

| Feature | Description | Availability |
|---------|-------------|--------------|
| MVEX Support | Knights Corner instructions | All implementations |
| No-STD Support | Rust environments without stdlib | Rust only |
| Serialization | Instruction serialization | Rust only (serde) |
| WASM Support | WebAssembly compatibility | Rust, JavaScript |
| Symbol Resolution | Map addresses to symbols | All implementations |
| Colorized Output | Syntax highlighting support | All implementations |
| Exhaustive Enums | Non-#[non_exhaustive] enums | Rust only |

Sources: [src/rust/iced-x86/Cargo.toml:36-41](), [src/rust/iced-x86/Cargo.toml:50-54]()

---

# Page: Language Support

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/build-rust](build/build-rust)
- [build/ci-install-rust.sh](build/ci-install-rust.sh)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/npm-fix-json.py](build/npm-fix-json.py)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/Directory.Build.props](src/csharp/Directory.Build.props)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/rust/iced-x86-fzgt/Cargo.toml](src/rust/iced-x86-fzgt/Cargo.toml)
- [src/rust/iced-x86-js/Cargo.toml](src/rust/iced-x86-js/Cargo.toml)
- [src/rust/iced-x86-js/README.md](src/rust/iced-x86-js/README.md)
- [src/rust/iced-x86-lua/Cargo.toml](src/rust/iced-x86-lua/Cargo.toml)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/Cargo.toml](src/rust/iced-x86-py/Cargo.toml)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/docs/conf.py](src/rust/iced-x86-py/docs/conf.py)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/setup.py](src/rust/iced-x86-py/setup.py)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/Cargo.toml](src/rust/iced-x86/Cargo.toml)
- [src/rust/iced-x86/README.md](src/rust/iced-x86/README.md)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)
- [src/rust/iced-x86/src/lib.rs](src/rust/iced-x86/src/lib.rs)
- [src/rust/loona/Cargo.toml](src/rust/loona/Cargo.toml)

</details>



This page provides an overview of the multiple programming language implementations and bindings available in iced-x86. It documents how the library supports different languages, their relationships, build processes, and distribution methods. For information about the core components shared across all language implementations, see the Core Components section [#2](#2).

## Multi-Language Architecture

Iced-x86 has been designed to be accessible from multiple programming languages. The core functionality is implemented natively in both Rust and C#, with other languages supported through either bindings to Rust (JavaScript, Python, Lua) or ports (Java).

### Architecture Overview

```mermaid
graph TD
    subgraph "Core Implementations"
        RustCore["Rust Core Library"]
        CSharp["C# Implementation"]
    end
    
    subgraph "Bindings & Ports"
        Java["Java Implementation"]
        JavaScript["JavaScript/WASM Bindings"]
        Python["Python Bindings"]
        Lua["Lua Bindings"]
    end
    
    subgraph "Code Generation"
        Generator["C# Code Generator"]
    end
    
    Generator -->|"generates code for"| RustCore
    Generator -->|"generates code for"| CSharp
    
    RustCore -->|"compiled via wasm-bindgen"| JavaScript
    RustCore -->|"binding via PyO3"| Python
    RustCore -->|"binding via Loona"| Lua
    
    CSharp -.->|"shared design"| RustCore
    Java -.->|"ported from"| CSharp
```

Sources:
- [.github/workflows/build.yml:29-266]()
- [.github/workflows/release.yml:17-688]()
- [src/rust/iced-x86/src/lib.rs:1-187]()

## Language Implementations

### Rust Core Library

The Rust implementation serves as one of the core libraries and provides a flexible foundation with an extensive feature flag system.

#### Feature Flags

| Feature Flag | Description | Default |
|--------------|-------------|---------|
| `decoder` | Instruction decoder | ✓ |
| `encoder` | Instruction encoder | ✓ |
| `block_encoder` | Block encoder for multiple instructions | ✓ |
| `op_code_info` | Instruction metadata access | ✓ |
| `instr_info` | Instruction information (register usage, etc.) | ✓ |
| `gas` | GNU Assembler (AT&T) formatter | ✓ |
| `intel` | Intel (XED) formatter | ✓ |
| `masm` | MASM formatter | ✓ |
| `nasm` | NASM formatter | ✓ |
| `fast_fmt` | Fast formatter (masm syntax) | ✓ |
| `code_asm` | Code assembler for creating instructions | ✗ |
| `serde` | Serialization support | ✗ |
| `std` | Standard library support | ✓ |
| `no_std` | Support for `#![no_std]` environments | ✗ |
| `mvex` | MVEX instruction support (Knights Corner) | ✗ |

The Rust library supports WebAssembly and requires minimal dependencies (`lazy_static`). It maintains backward compatibility with Rust 1.63.0.

Sources:
- [src/rust/iced-x86/Cargo.toml:16-44]()
- [src/rust/iced-x86/README.md:42-62]()
- [src/rust/iced-x86/src/iced_features.rs:1-81]()

### C# Implementation

The C# implementation shares design principles with the Rust core library and provides equivalent functionality. It uses compiler directives to control features similar to Rust's feature flags.

Feature definitions are set in the project properties and match the Rust implementation's capabilities:

```csharp
// Features defined in Directory.Build.props
// DECODER, ENCODER, BLOCK_ENCODER, CODE_ASSEMBLER, OPCODE_INFO, 
// INSTR_INFO, GAS, INTEL, MASM, NASM, FAST_FMT, MVEX
```

The C# implementation is distributed as a NuGet package named "Iced" with version 1.21.0.

Sources:
- [src/csharp/Directory.Build.props:1-20]()
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs:1-159]()
- [.github/workflows/build.yml:35-79]()

### Java Implementation

The Java implementation is ported from the C# version and maintained in parallel. It provides the same functionality with Java-appropriate naming conventions. The implementation is built with Maven and targets Java 8+.

The Java library is distributed through Maven Central with artifact ID `iced-x86`.

Sources:
- [.github/workflows/build.yml:84-108]()
- [.github/workflows/release.yml:56-87]()
- [build/build-java:1-54]()

### JavaScript Bindings

The JavaScript bindings are created by compiling the Rust core library to WebAssembly using wasm-bindgen. This enables iced-x86 in both browser and Node.js environments.

#### Build Targets
JavaScript bindings can be built for different targets:
- `bundler`: For use with bundlers like webpack
- `web`: For direct use in browsers
- `nodejs`: For Node.js environments
- `no-modules`: For environments without module support

#### Feature Flags
The JavaScript bindings support a customizable set of features to control WASM file size:

| Feature Flag | Description | Default |
|--------------|-------------|---------|
| `instr_api` | `Instruction` methods and properties | ✓ |
| `decoder` | Instruction decoder | ✓ |
| `encoder` | Instruction encoder | ✓ |
| `block_encoder` | Block encoder | ✓ |
| `instr_create` | `Instruction.create*()` methods | ✓ |
| `op_code_info` | Instruction metadata access | ✓ |
| `instr_info` | Instruction information code | ✓ |
| `gas` | GNU Assembler formatter | ✓ |
| `intel` | Intel formatter | ✓ |
| `masm` | MASM formatter | ✓ |
| `nasm` | NASM formatter | ✓ |
| `fast_fmt` | Fast formatter | ✓ |

For minimal size, `decoder` and `fast_fmt` features are sufficient for basic disassembly.

Sources:
- [src/rust/iced-x86-js/Cargo.toml:20-40]()
- [src/rust/iced-x86-js/README.md:69-90]()
- [.github/workflows/build.yml:164-195]()
- [build/build-js:1-162]()

### Python Bindings

The Python bindings use PyO3 to generate Python extension modules from the Rust code. They support Python 3.8 and later, including PyPy.

#### Platform Support
Python bindings provide wheels for various platforms and architectures:
- **Linux**: x86, x64, aarch64 (manylinux and musllinux)
- **macOS**: x64
- **Windows**: x86, x64

The bindings use Python's abi3 to support multiple Python versions (3.8, 3.9, 3.10, 3.11) with a single wheel.

The Python package is distributed through PyPI as `iced-x86`.

Sources:
- [src/rust/iced-x86-py/Cargo.toml:1-40]()
- [src/rust/iced-x86-py/setup.py:25-62]()
- [src/rust/iced-x86-py/README.md:1-77]()
- [.github/workflows/build.yml:200-266]()
- [.github/workflows/release.yml:174-556]()
- [build/build-python:1-246]()

### Lua Bindings

The Lua bindings are created using a custom binding library called "loona". They support multiple Lua versions:
- Lua 5.1
- Lua 5.2
- Lua 5.3
- Lua 5.4

The bindings provide access to core iced-x86 functionality with Lua-appropriate naming conventions.

Sources:
- [src/rust/iced-x86-lua/Cargo.toml:12-22]()
- [src/rust/loona/Cargo.toml:11-20]()
- [.github/workflows/build.yml:231-266]()

## Build and Release Process

Each language implementation has its own build process and is distributed through the appropriate package repository. The CI/CD pipeline in GitHub Actions automates this process.

```mermaid
flowchart TD
    subgraph "Source Code"
        Generator["C# Generator"]
        Source["iced-x86 Repository"]
    end
    
    subgraph "Build Tools"
        Cargo["Cargo (Rust)"]
        DotNet["dotnet (C#)"]
        Maven["Maven (Java)"]
        WasmPack["wasm-pack (JS)"]
        SetuptoolsRust["setuptools-rust (Python)"]
    end
    
    subgraph "Package Repositories"
        CratesIO["crates.io"]
        NuGet["NuGet"]
        MavenCentral["Maven Central"]
        NPM["npm"]
        PyPI["PyPI"]
    end
    
    Generator -->|"generate code"| Source
    Source -->|"build Rust"| Cargo
    Source -->|"build C#"| DotNet
    Source -->|"build Java"| Maven
    Source -->|"build JS/WASM"| WasmPack
    Source -->|"build Python"| SetuptoolsRust
    
    Cargo -->|"publish"| CratesIO
    DotNet -->|"publish"| NuGet
    Maven -->|"publish"| MavenCentral
    WasmPack -->|"publish"| NPM
    SetuptoolsRust -->|"publish"| PyPI
```

Sources:
- [.github/workflows/release.yml:1-688]()
- [.github/workflows/build.yml:1-266]()
- [build/build-rust:1-377]()
- [build/build-python:1-246]()
- [build/build-js:1-162]()
- [build/build-java:1-54]()

## API Consistency Across Languages

Iced-x86 maintains consistent APIs across all language implementations while respecting each language's conventions. This table shows examples of equivalent operations in different languages:

| Operation | Rust | C# | JavaScript | Python |
|-----------|------|-----|------------|--------|
| Create a decoder | `Decoder::with_ip(64, bytes, rip, options)` | `Decoder decoder = Decoder.Create(64, bytes, rip, options)` | `new Decoder(64, bytes, options); decoder.ip = rip` | `Decoder(64, bytes, ip=rip, options=options)` |
| Decode instructions | `for instr in &mut decoder { ... }` | `foreach (var instr in decoder) { ... }` | `const instructions = decoder.decodeAll()` | `for instr in decoder: ...` |
| Format instructions | `formatter.format(&instruction, &mut output)` | `formatter.Format(instruction, output)` | `formatter.format(instruction)` | `formatter.format(instruction)` |
| Create an instruction | `Instruction::with_reg(Code::Push_r64, Register::RBP)` | `Instruction.Create(Code.Push_r64, Register.RBP)` | `Instruction.createReg(Code.Push_r64, Register.RBP)` | `Instruction.create_reg(Code.PUSH_R64, Register.RBP)` |

This consistent approach makes it easier to transition between language implementations or to write documentation that applies to multiple languages.

## Feature Support Matrix

All language implementations and bindings support the core features of iced-x86:

```mermaid
graph LR
    subgraph "Core Features"
        Decoder["Decoder"]
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
        Formatters["Formatters"]
        InstrInfo["InstructionInfo"]
    end
    
    subgraph "Languages"
        Rust["Rust"]
        CSharp["C#"]
        Java["Java"]
        JavaScript["JavaScript"]
        Python["Python"]
        Lua["Lua"]
    end
    
    Rust === Decoder & Encoder & BlockEncoder & Formatters & InstrInfo
    CSharp === Decoder & Encoder & BlockEncoder & Formatters & InstrInfo
    Java === Decoder & Encoder & BlockEncoder & Formatters & InstrInfo
    JavaScript === Decoder & Encoder & BlockEncoder & Formatters & InstrInfo
    Python === Decoder & Encoder & BlockEncoder & Formatters & InstrInfo
    Lua === Decoder & Encoder & BlockEncoder & Formatters & InstrInfo
```

For more detailed information about specific components, refer to the Core Components section [#2](#2).

Sources:
- [src/rust/iced-x86/README.md:7-22]()
- [src/rust/iced-x86-js/README.md:3-12]()
- [src/rust/iced-x86-py/README.md:3-12]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build-rust](build/build-rust)
- [build/ci-install-rust.sh](build/ci-install-rust.sh)
- [build/npm-fix-json.py](build/npm-fix-json.py)
- [src/csharp/Directory.Build.props](src/csharp/Directory.Build.props)
- [src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs](src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs)
- [src/rust/iced-x86-fzgt/Cargo.toml](src/rust/iced-x86-fzgt/Cargo.toml)
- [src/rust/iced-x86-js/Cargo.toml](src/rust/iced-x86-js/Cargo.toml)
- [src/rust/iced-x86-js/README.md](src/rust/iced-x86-js/README.md)
- [src/rust/iced-x86-lua/Cargo.toml](src/rust/iced-x86-lua/Cargo.toml)
- [src/rust/iced-x86-py/Cargo.toml](src/rust/iced-x86-py/Cargo.toml)
- [src/rust/iced-x86-py/docs/conf.py](src/rust/iced-x86-py/docs/conf.py)
- [src/rust/iced-x86-py/setup.py](src/rust/iced-x86-py/setup.py)
- [src/rust/iced-x86/Cargo.toml](src/rust/iced-x86/Cargo.toml)
- [src/rust/iced-x86/README.md](src/rust/iced-x86/README.md)
- [src/rust/iced-x86/src/block_enc/enums.rs](src/rust/iced-x86/src/block_enc/enums.rs)
- [src/rust/iced-x86/src/code.rs](src/rust/iced-x86/src/code.rs)
- [src/rust/iced-x86/src/decoder.rs](src/rust/iced-x86/src/decoder.rs)
- [src/rust/iced-x86/src/encoder/enums.rs](src/rust/iced-x86/src/encoder/enums.rs)
- [src/rust/iced-x86/src/enums.rs](src/rust/iced-x86/src/enums.rs)
- [src/rust/iced-x86/src/formatter/enums.rs](src/rust/iced-x86/src/formatter/enums.rs)
- [src/rust/iced-x86/src/formatter/enums_shared.rs](src/rust/iced-x86/src/formatter/enums_shared.rs)
- [src/rust/iced-x86/src/instruction.rs](src/rust/iced-x86/src/instruction.rs)
- [src/rust/iced-x86/src/lib.rs](src/rust/iced-x86/src/lib.rs)
- [src/rust/iced-x86/src/memory_size.rs](src/rust/iced-x86/src/memory_size.rs)
- [src/rust/iced-x86/src/mnemonic.rs](src/rust/iced-x86/src/mnemonic.rs)
- [src/rust/iced-x86/src/register.rs](src/rust/iced-x86/src/register.rs)
- [src/rust/loona/Cargo.toml](src/rust/loona/Cargo.toml)

</details>



This page provides an overview of the primary components that make up the iced-x86 library, including their relationships and how they work together. For detailed documentation on individual components, see the dedicated pages for each component.

## System Overview

iced-x86 is a library for working with x86/x64 machine code. It provides functionality for decoding raw bytes into instructions, analyzing those instructions, formatting them into human-readable assembly code, and encoding them back to machine code.

```mermaid
graph TD
    subgraph "Core Components"
        Instruction["Instruction"]
        Decoder["Decoder"]
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
        Formatter["Formatter"]
        InstructionInfo["InstructionInfo"]
        CodeAssembler["CodeAssembler"]
    end
    
    subgraph "Supporting Types"
        Code["Code Enum"]
        Register["Register Enum"]
        OpKind["OpKind Enum"]
        MemorySize["MemorySize Enum"]
    end
    
    Decoder -->|"decodes to"| Instruction
    RawBytes["Raw Bytes"] -->|"input"| Decoder
    
    Instruction -->|"encoded by"| Encoder
    Encoder -->|"produces"| EncodedBytes["Encoded Bytes"]
    
    Instruction -->|"formatted by"| Formatter
    Formatter -->|"produces"| AssemblyText["Assembly Text"]
    
    Instruction -->|"analyzed by"| InstructionInfo
    
    CodeAssembler -->|"creates"| Instruction
    
    BlockEncoder -->|"uses"| Encoder
    Instruction -->|"input to"| BlockEncoder
    BlockEncoder -->|"produces"| EncodedBlock["Encoded Block"]
    
    Instruction --- Code
    Instruction --- Register
    Instruction --- OpKind
    Instruction --- MemorySize
```

Sources:
- [src/rust/iced-x86/src/lib.rs:150-156]()
- [src/rust/iced-x86/src/instruction.rs:52-71]()
- [src/rust/iced-x86/src/decoder.rs:495-502]()

## The Instruction Struct

The `Instruction` struct is the central data structure in iced-x86. It represents a decoded x86 instruction and contains all necessary information about that instruction, including its opcode, operands, prefixes, and more.

```mermaid
classDiagram
    class Instruction {
        +next_rip: u64
        +mem_displ: u64
        +flags1: u32
        +immediate: u32
        +code: Code
        +mem_base_reg: Register
        +mem_index_reg: Register
        +regs: [Register; 4]
        +op_kinds: [OpKind; 4]
        +scale: InstrScale
        +displ_size: u8
        +len: u8
        
        +ip() : u64
        +code() : Code
        +mnemonic() : Mnemonic
        +op_count() : u32
        +len() : usize
        +op_kind() : OpKind
        +op_register() : Register
        +memory_base() : Register
        +memory_index() : Register
        +memory_displacement64() : u64
        +memory_size() : MemorySize
    }
```

The `Instruction` struct has methods to access all aspects of the instruction, including operands, prefixes, and other attributes. It serves as the central point of integration between all other components.

Sources:
- [src/rust/iced-x86/src/instruction.rs:52-71]()
- [src/rust/iced-x86/src/instruction.rs:76-605]()

## Key Components and their Functions

### Decoder

The `Decoder` translates binary machine code into `Instruction` objects. It supports different bitness modes (16/32/64-bit) and has options for handling various special cases.

```mermaid
graph TD
    subgraph "Decoder"
        RawBytes["Raw Bytes"]
        CodeReader["CodeReader"]
        DecoderState["State"]
        DecoderOptions["DecoderOptions"]
        OpCodeHandler["OpCodeHandler"]
        Instruction["Instruction"]
    end
    
    RawBytes -->|"read by"| CodeReader
    CodeReader -->|"fed to"| DecoderState
    DecoderOptions -->|"configures"| DecoderState
    DecoderState -->|"uses"| OpCodeHandler
    OpCodeHandler -->|"creates"| Instruction
```

The `Decoder` maintains an internal state that tracks information about the current instruction being decoded, including prefixes, operand sizes, and addressing modes.

Sources:
- [src/rust/iced-x86/src/decoder.rs:495-580]()
- [src/rust/iced-x86/src/decoder.rs:599-641]()

### Encoder

The `Encoder` converts `Instruction` objects back to binary machine code. It ensures that the encoded instructions are valid and match the expected binary representation.

### Block Encoder

The `BlockEncoder` provides more advanced encoding capabilities, handling blocks of instructions rather than individual ones. It can automatically handle branch instruction encodings, label references, and other complex encoding scenarios.

```mermaid
graph LR
    subgraph "Block Encoding"
        Instruction["Instructions"]
        Labels["Labels"]
        BlockEncoder["BlockEncoder"]
        EncodedBlock["Encoded Block"]
        BlockEncoderOptions["BlockEncoderOptions"]
    end
    
    Instruction -->|"input to"| BlockEncoder
    Labels -->|"referenced by"| Instruction
    BlockEncoderOptions -->|"configures"| BlockEncoder
    BlockEncoder -->|"produces"| EncodedBlock
```

Sources:
- [src/rust/iced-x86/src/block_enc/enums.rs]()
- [src/rust/iced-x86/README.md:404-464]()

### Formatters

`Formatter` components convert `Instruction` objects to human-readable assembly syntax. iced-x86 supports multiple assembly dialects through different formatter implementations.

| Formatter Type | Description |
|----------------|-------------|
| `MasmFormatter` | Microsoft MASM syntax |
| `NasmFormatter` | NASM (Netwide Assembler) syntax |
| `GasFormatter` | GNU Assembler (AT&T) syntax |
| `IntelFormatter` | Intel XED syntax |
| `FastFormatter` | High-performance MASM-like syntax (≈3.3x faster) |

Sources:
- [src/rust/iced-x86/src/formatter/enums.rs]()
- [src/rust/iced-x86/README.md:83-94]()

### Instruction Info

The `InstructionInfo` component provides detailed information about instructions, including:
- Registers read and written
- Memory locations accessed
- Flags affected
- Control flow information
- CPU feature requirements

This component is essential for code analysis, optimization, and transformation applications.

### Code Assembler

The `CodeAssembler` provides a higher-level API for creating instructions programmatically. Instead of manually constructing `Instruction` objects, you can use a more intuitive fluent interface:

```
a.mov(eax, dword_ptr(rdx + rcx*4 + 0x12));
```

This component is particularly useful for code generation and binary patching scenarios.

Sources:
- [src/rust/iced-x86/README.md:177-270]()

## Instruction Processing Pipeline

The following diagram illustrates how data flows through the core components during typical usage scenarios:

```mermaid
flowchart LR
    subgraph "Decoding"
        RawBytes["Raw Bytes"] --> Decoder
        Decoder --> Instruction
    end
    
    subgraph "Analysis"
        Instruction --> InstructionInfo
        InstructionInfo --> ControlFlow["Control Flow Info"]
        InstructionInfo --> RegisterAccess["Register Access Info"]
        InstructionInfo --> MemoryAccess["Memory Access Info"]
        InstructionInfo --> FlagsInfo["RFLAGS Info"]
    end
    
    subgraph "Formatting"
        Instruction --> Formatter
        Formatter --> AssemblyText["Assembly Text"]
    end
    
    subgraph "Encoding"
        Instruction --> Encoder
        Encoder --> EncodedBytes["Encoded Bytes"]
        
        Instruction --> BlockEncoder
        BlockEncoder --> EncodedBlock["Encoded Block"]
    end
    
    subgraph "Creation"
        CodeAssembler --> Instruction
    end
```

Sources:
- [src/rust/iced-x86/README.md:81-175]()
- [src/rust/iced-x86/README.md:404-464]()

## Feature-Based Architecture

iced-x86 uses a feature-based architecture that allows components to be selectively included or excluded based on your needs. This helps minimize binary size and dependencies when you only need a subset of functionality.

| Feature | Description |
|---------|-------------|
| `decoder` | Enable instruction decoding |
| `encoder` | Enable instruction encoding |
| `block_encoder` | Enable block encoding (requires `encoder`) |
| `op_code_info` | Enable opcode metadata access (requires `encoder`) |
| `instr_info` | Enable instruction information analysis |
| `gas` | Enable GNU Assembler formatter |
| `intel` | Enable Intel (XED) formatter |
| `masm` | Enable MASM formatter |
| `nasm` | Enable NASM formatter |
| `fast_fmt` | Enable high-performance formatter |
| `code_asm` | Enable the `CodeAssembler` |

Sources:
- [src/rust/iced-x86/Cargo.toml:18-41]()
- [src/rust/iced-x86/README.md:42-61]()

## Language Implementations

While the core functionality is implemented in Rust, iced-x86 supports multiple programming languages:

```mermaid
graph TD
    subgraph "Core Implementation"
        RustCore["Rust Core Library"]
    end
    
    subgraph "Language Implementations"
        CSharp["C# Implementation"]
        Java["Java Implementation"]
        JavaScript["JavaScript/WASM"]
        Python["Python Bindings"]
        Lua["Lua Bindings"]
    end
    
    RustCore -->|"binds to"| JavaScript
    RustCore -->|"binds to"| Python
    RustCore -->|"binds to"| Lua
    
    CSharp -.->|"shared design"| RustCore
    Java -.->|"ported from"| CSharp
    
    subgraph "Binding Technologies"
        WasmBindgen["wasm-bindgen"]
        PyO3["PyO3"]
        Loona["Loona"]
    end
    
    JavaScript --- WasmBindgen
    Python --- PyO3
    Lua --- Loona
```

Each language implementation provides the same core functionality, with bindings and wrappers appropriate for the target language ecosystem.

Sources:
- [src/rust/iced-x86-js/Cargo.toml]()
- [src/rust/iced-x86-py/Cargo.toml]()
- [src/rust/iced-x86-lua/Cargo.toml]()

## Next Steps

For more detailed information about specific components, refer to these pages:

- [Instruction Structure](#2.1) - Detailed explanation of the Instruction structure
- [Decoder](#2.2) - In-depth documentation of the Decoder
- [Encoder](#2.3) - Documentation of the Encoder
- [Block Encoder](#2.4) - Explanation of the Block Encoder
- [Formatters](#2.5) - Documentation of the various Formatters
- [Instruction Info](#2.6) - Explanation of the instruction analysis system

Sources:
- JSON table of contents provided with the prompt

---

# Page: Instruction Structure

# Instruction Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/csharp/Intel/Generator/Enums/Instruction/InstrFlags1.cs](src/csharp/Intel/Generator/Enums/Instruction/InstrFlags1.cs)
- [src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs](src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/DecoderTests/DecoderTest.cs](src/csharp/Intel/Iced.UnitTests/Intel/DecoderTests/DecoderTest.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/DecoderTests/MiscTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/DecoderTests/MiscTests.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/AssemblerRegisters2.g.cs](src/csharp/Intel/Iced/Intel/Assembler/AssemblerRegisters2.g.cs)
- [src/csharp/Intel/Iced/Intel/Decoder.cs](src/csharp/Intel/Iced/Intel/Decoder.cs)
- [src/csharp/Intel/Iced/Intel/Instruction.cs](src/csharp/Intel/Iced/Intel/Instruction.cs)
- [src/rust/iced-x86/src/block_enc/enums.rs](src/rust/iced-x86/src/block_enc/enums.rs)
- [src/rust/iced-x86/src/code.rs](src/rust/iced-x86/src/code.rs)
- [src/rust/iced-x86/src/decoder.rs](src/rust/iced-x86/src/decoder.rs)
- [src/rust/iced-x86/src/decoder/tests/misc_tests.rs](src/rust/iced-x86/src/decoder/tests/misc_tests.rs)
- [src/rust/iced-x86/src/decoder/tests/mod.rs](src/rust/iced-x86/src/decoder/tests/mod.rs)
- [src/rust/iced-x86/src/encoder/enums.rs](src/rust/iced-x86/src/encoder/enums.rs)
- [src/rust/iced-x86/src/enums.rs](src/rust/iced-x86/src/enums.rs)
- [src/rust/iced-x86/src/formatter/enums.rs](src/rust/iced-x86/src/formatter/enums.rs)
- [src/rust/iced-x86/src/formatter/enums_shared.rs](src/rust/iced-x86/src/formatter/enums_shared.rs)
- [src/rust/iced-x86/src/instruction.rs](src/rust/iced-x86/src/instruction.rs)
- [src/rust/iced-x86/src/memory_size.rs](src/rust/iced-x86/src/memory_size.rs)
- [src/rust/iced-x86/src/mnemonic.rs](src/rust/iced-x86/src/mnemonic.rs)
- [src/rust/iced-x86/src/register.rs](src/rust/iced-x86/src/register.rs)

</details>



This page provides a comprehensive explanation of the `Instruction` structure, which is the central data type in iced-x86. The `Instruction` structure represents a decoded x86 instruction and stores all relevant information about it, including its operation code, operands, prefixes, and memory references. For information about how instructions are decoded, see [Decoder](#2.2), and for how they are encoded back to bytes, see [Encoder](#2.3).

## Core Structure

The `Instruction` structure is designed to efficiently represent any x86 instruction while keeping memory usage minimal. It has a fixed size of 40 bytes in both the Rust and C# implementations.

```mermaid
classDiagram
    class Instruction {
        +next_rip: u64
        +mem_displ: u64
        +flags1: u32
        +immediate: u32
        +code: Code
        +mem_base_reg: Register
        +mem_index_reg: Register
        +regs[4]: Register
        +op_kinds[4]: OpKind
        +scale: InstrScale
        +displ_size: u8
        +len: u8
        +pad: u8
        
        +ip(): u64
        +set_ip(value: u64)
        +code(): Code
        +mnemonic(): Mnemonic
        +op_count(): u32
        +len(): usize
        +op_kind(operand: u32): OpKind
        +memory_segment(): Register
        +memory_base(): Register
        +memory_index(): Register
        +memory_displacement64(): u64
        +set_memory_displacement64(value: u64)
    }
```

Sources: [src/rust/iced-x86/src/instruction.rs:56-71](), [src/rust/iced-x86/src/instruction.rs:72-74](), [src/csharp/Intel/Iced/Intel/Instruction.cs:47-62]()

The `Instruction` structure contains the following main components:

1. **Basic Information**
   - `code`: The instruction code (operation code) identifying the specific instruction type (ADD, MOV, etc.)
   - `len`: The length of the encoded instruction (1-15 bytes)
   - `next_rip`: The next instruction pointer value (address of next instruction)

2. **Operands**
   - `op_kinds`: Array of operand types (register, memory, immediate, etc.)
   - `regs`: Array of registers used by the instruction
   - `immediate`: Immediate value (if present)

3. **Memory Reference**
   - `mem_base_reg`: Base register used in memory reference
   - `mem_index_reg`: Index register used in memory reference
   - `mem_displ`: Memory displacement value
   - `scale`: Scale value for indexed memory addressing
   - `displ_size`: Size of the displacement in bytes

4. **Flags**
   - `flags1`: Packed flags including prefixes, masking, broadcasting, etc.

## Addressing an Instruction

An x86 instruction has associated instruction pointer (IP) values that represent its position in code. The `Instruction` structure maintains a 64-bit value `next_rip` that holds the address of the next instruction. The following methods provide access to various IP values:

```mermaid
sequenceDiagram
    participant User
    participant Instruction
    User->>Instruction: ip()
    Instruction->>User: next_rip - len
    User->>Instruction: next_ip()
    Instruction->>User: next_rip
    User->>Instruction: set_ip(value)
    Instruction->>User: next_rip = value + len
    User->>Instruction: set_next_ip(value)
    Instruction->>User: next_rip = value
```

Sources: [src/rust/iced-x86/src/instruction.rs:101-225](), [src/csharp/Intel/Iced/Intel/Instruction.cs:162-205]()

Methods for working with instruction addresses include:
- `ip()` / `IP`: Gets the instruction's address
- `next_ip()` / `NextIP`: Gets the address of the next instruction
- `set_ip()` / `IP` (setter): Sets the instruction's address
- `set_next_ip()` / `NextIP` (setter): Sets the address of the next instruction

These methods have 16-bit, 32-bit, and 64-bit variants to support different addressing modes.

## Instruction Code and Mnemonic

Every instruction has a `code` field that uniquely identifies the specific x86 instruction variant. The library provides the following methods to work with instruction codes:

- `code()`: Gets the instruction code (e.g., `Code::Add_rm32_r32`)
- `mnemonic()`: Gets the mnemonic of the instruction (e.g., `Mnemonic::Add`)
- `is_invalid()`: Checks if it's an invalid instruction

The `Code` enum contains thousands of values representing all supported x86 instructions with their specific encoding variants. The `Mnemonic` enum represents the instruction's mnemonic name without encoding details.

Sources: [src/rust/iced-x86/src/instruction.rs:247-283](), [src/rust/iced-x86/src/code.rs:13-912](), [src/rust/iced-x86/src/mnemonic.rs:9-150]()

## Instruction Operands

An x86 instruction can have up to 5 operands, each with its own type and properties. The `Instruction` structure provides methods to access operand information:

```mermaid
classDiagram
    class Instruction {
        +op_count(): u32
        +op0_kind(): OpKind
        +op1_kind(): OpKind
        +op2_kind(): OpKind
        +op3_kind(): OpKind
        +op4_kind(): OpKind
        +op_kind(operand: u32): OpKind
        +op_kinds(): Iterator~OpKind~
    }

    class OpKind {
        <<enumeration>>
        Register
        NearBranch16
        NearBranch32
        NearBranch64
        FarBranch16
        FarBranch32
        Immediate8
        Immediate16
        Immediate32
        Immediate64
        Memory
        MemorySegSI
        MemorySegESI
        MemorySegRSI
    }

    Instruction --> OpKind: uses
```

Sources: [src/rust/iced-x86/src/instruction.rs:285-637](), [src/rust/iced-x86/src/enums.rs:296-471]()

### Operand Kinds

The `OpKind` enum defines the different types of operands:

- **Registers**: `OpKind::Register` - CPU register operand
- **Memory**: `OpKind::Memory` - Memory reference operand
- **Immediate**: Various immediate value types (8-bit, 16-bit, 32-bit, 64-bit)
- **Branch targets**: Near and far branch targets

### Accessing Operands

The `Instruction` structure provides several methods to access operand information:

- `op_count()`: Gets the number of operands (0-5)
- `op_kind(operand)`: Gets an operand's kind
- `op_kinds()`: Returns an iterator over all operand kinds
- `op0_kind()`, `op1_kind()`, etc.: Gets a specific operand's kind

For register operands, you can access the register using:
- `op_register(operand)`: Gets a register operand

For immediate operands, you can access the immediate value using:
- `immediate(operand)`: Gets an immediate operand's value

For memory operands, you can access memory details using:
- `memory_base()`: Gets the base register
- `memory_index()`: Gets the index register
- `memory_displacement64()`: Gets the displacement value
- `memory_index_scale()`: Gets the scale value (1, 2, 4, or 8)
- `memory_size()`: Gets the size of the memory location

## Instruction Flags and Prefixes

X86 instructions can have various prefixes that modify their behavior. The `Instruction` structure stores these prefixes in the `flags1` field and provides methods to access them:

```mermaid
classDiagram
    class Instruction {
        +flags1: u32
        +has_xacquire_prefix(): bool
        +has_xrelease_prefix(): bool
        +has_rep_prefix(): bool
        +has_repe_prefix(): bool
        +has_repne_prefix(): bool
        +has_lock_prefix(): bool
        +is_broadcast(): bool
        +memory_segment(): Register
        +segment_prefix(): Register
    }

    class InstrFlags1 {
        <<constant>>
        +SEGMENT_PREFIX_MASK: u32
        +SEGMENT_PREFIX_SHIFT: u32
        +BROADCAST: u32
        +SUPPRESS_ALL_EXCEPTIONS: u32
        +ZEROING_MASKING: u32
        +REPE_PREFIX: u32
        +REPNE_PREFIX: u32
        +LOCK_PREFIX: u32
    }

    Instruction --> InstrFlags1: uses
```

Sources: [src/rust/iced-x86/src/instruction.rs:16-38](), [src/rust/iced-x86/src/instruction.rs:363-487](), [src/csharp/Intel/Iced/Intel/Instruction.cs:13-35]()

Important prefix-related methods include:

- `has_xacquire_prefix()`: Checks if the instruction has the XACQUIRE prefix (F2)
- `has_xrelease_prefix()`: Checks if the instruction has the XRELEASE prefix (F3)
- `has_rep_prefix()` / `has_repe_prefix()`: Checks if the instruction has the REP/REPE prefix (F3)
- `has_repne_prefix()`: Checks if the instruction has the REPNE prefix (F2)
- `has_lock_prefix()`: Checks if the instruction has the LOCK prefix (F0)

Additional instruction flags:

- `is_broadcast()`: Checks if the data is broadcast (EVEX instructions)
- `zeroing_masking()`: Checks if zeroing masking is used (vs. merging masking)
- `suppress_all_exceptions()`: Checks if all exceptions are suppressed

## Memory Operands

Memory operands are a complex part of x86 instructions. The `Instruction` structure provides several fields and methods to work with memory operands:

```mermaid
classDiagram
    class Instruction {
        +mem_displ: u64
        +mem_base_reg: Register
        +mem_index_reg: Register
        +scale: InstrScale
        +displ_size: u8
        
        +memory_base(): Register
        +memory_index(): Register
        +memory_displacement64(): u64
        +memory_index_scale(): u32
        +memory_size(): MemorySize
        +memory_segment(): Register
        +segment_prefix(): Register
    }

    class Register {
        <<enumeration>>
        None
        AL
        CL
        DL
        BL
        AH
        CH
        DH
        BH
        AX
        CX
        DX
        BX
        SP
        BP
        SI
        DI
        EAX
        ECX
        EDX
    }

    class MemorySize {
        <<enumeration>>
        Unknown
        UInt8
        UInt16
        UInt32
        UInt64
        UInt128
        Int8
        Int16
        Int32
        Int64
    }

    Instruction --> Register: uses
    Instruction --> MemorySize: uses
```

Sources: [src/rust/iced-x86/src/instruction.rs:781-1036](), [src/rust/iced-x86/src/memory_size.rs:9-45](), [src/rust/iced-x86/src/register.rs:9-44]()

Important memory-related methods include:

- `memory_base()`: Gets the base register (e.g., RAX, RBX, etc.)
- `memory_index()`: Gets the index register
- `memory_displacement64()`: Gets the memory displacement value
- `memory_index_scale()`: Gets the index register scale (1, 2, 4, or 8)
- `memory_size()`: Gets the size of the memory reference (e.g., 4 bytes for dword)
- `memory_segment()`: Gets the effective segment register
- `segment_prefix()`: Gets the segment override prefix (if any)

## Creating and Modifying Instructions

The `Instruction` structure provides methods to create new instructions or modify existing ones:

```mermaid
flowchart LR
    subgraph "Creation Methods"
        New["Instruction::new()"]
        Decoder["Decoder::decode()"]
        CodeAssembler["CodeAssembler::create_*()"]
    end
    
    subgraph "Modification Methods"
        SetCode["set_code()"]
        SetOpKind["set_op_kind()"]
        SetRegister["set_op_register()"]
        SetImmediate["set_immediate_*()"]
        SetMemory["set_memory_*()"]
    end
    
    New --> Instruction
    Decoder --> Instruction
    CodeAssembler --> Instruction
    
    Instruction --> SetCode
    Instruction --> SetOpKind
    Instruction --> SetRegister
    Instruction --> SetImmediate
    Instruction --> SetMemory
```

Sources: [src/rust/iced-x86/src/instruction.rs:78-86](), [src/rust/iced-x86/src/decoder.rs:666-709]()

Instructions can be created in several ways:

1. Using `Instruction::new()` to create an empty instruction and then setting its properties
2. Using the `Decoder` to decode bytes into an instruction
3. Using the `CodeAssembler` to create instructions programmatically

Once an instruction is created, its properties can be modified using setter methods:

- `set_code()`: Sets the instruction code
- `set_op_kind()`: Sets an operand's kind
- `set_op_register()`: Sets a register operand
- `set_immediate_*()`: Sets an immediate operand (various integer types)
- `set_memory_*()`: Sets memory operand properties

## Equality and Comparison

The `Instruction` structure provides methods to compare instructions:

```mermaid
flowchart LR
    Equals["equals()"] -->|"Compare most fields"| Result1["Equal/Not Equal"]
    EqualsAllBits["equals_all_bits()"] -->|"Compare all fields"| Result2["Equal/Not Equal"]
```

Sources: [src/rust/iced-x86/src/instruction.rs:86-98](), [src/csharp/Intel/Iced/Intel/Instruction.cs:77-157]()

Two methods for comparing instructions:

- `equals()`/`==`: Compares instructions, ignoring certain fields like the instruction pointer
- `equals_all_bits()`: Compares all fields, including instruction pointer

## Integration with Other Components

The `Instruction` structure is central to the iced-x86 library and interacts with several other components:

```mermaid
flowchart TD
    Decoder -->|"creates"| Instruction
    Instruction -->|"encoded by"| Encoder
    Instruction -->|"analyzed by"| InstructionInfo
    Instruction -->|"formatted by"| Formatter
    BlockEncoder -->|"encodes blocks of"| Instruction
    CodeAssembler -->|"creates"| Instruction

    subgraph "Supporting Components"
        Code["Code Enum"]
        Register["Register Enum"]
        OpKind["OpKind Enum"]
        MemorySize["MemorySize Enum"]
    end

    Instruction --- Code
    Instruction --- Register
    Instruction --- OpKind
    Instruction --- MemorySize
```

Sources: [src/rust/iced-x86/src/instruction.rs:52-55](), [src/rust/iced-x86/src/decoder.rs:495-502](), [src/csharp/Intel/Iced/Intel/Decoder.cs:50-95]()

Key relationships:

1. **Decoder**: Creates instructions by decoding bytes
2. **Encoder**: Converts instructions back to bytes
3. **Formatter**: Converts instructions to human-readable assembly text
4. **InstructionInfo**: Provides detailed information about an instruction's behavior
5. **BlockEncoder**: Encodes blocks of instructions with branch fixing
6. **CodeAssembler**: Provides a high-level API for creating instructions

## Memory Layout Considerations

The `Instruction` structure's memory layout is carefully designed for efficiency:

```mermaid
classDiagram
    class Instruction {
        +next_rip: u64 [8 bytes]
        +mem_displ: u64 [8 bytes]
        +flags1: u32 [4 bytes]
        +immediate: u32 [4 bytes]
        +code: Code [2 bytes]
        +mem_base_reg: Register [1 byte]
        +mem_index_reg: Register [1 byte]
        +regs[4]: Register [4 bytes]
        +op_kinds[4]: OpKind [4 bytes]
        +scale: InstrScale [1 byte]
        +displ_size: u8 [1 byte]
        +len: u8 [1 byte]
        +pad: u8 [1 byte]
    }
```

Sources: [src/rust/iced-x86/src/instruction.rs:72-74](), [src/csharp/Intel/Iced/Intel/Instruction.cs:47-62]()

The `Instruction` structure has a total size of 40 bytes, which is designed to balance between memory efficiency and performance. Some implementation details:

1. Fields are ordered to minimize padding and optimize alignment
2. Some fields use bit-packing to store multiple values efficiently
3. The structure size is the same across Rust and C# implementations

## Example Usage

Here's an example of how to work with an `Instruction`:

```
// Create a decoder
let bytes = b"\x01\x18"; // ADD [RAX],EBX
let mut decoder = Decoder::new(64, bytes, DecoderOptions::NONE);

// Decode an instruction
let instr = decoder.decode();

// Access instruction properties
assert_eq!(instr.code(), Code::Add_rm32_r32);
assert_eq!(instr.mnemonic(), Mnemonic::Add);
assert_eq!(instr.len(), 2);
assert_eq!(instr.op_count(), 2);

// Access operands
assert_eq!(instr.op_kind(0), OpKind::Memory);
assert_eq!(instr.memory_base(), Register::RAX);
assert_eq!(instr.memory_index(), Register::None);
assert_eq!(instr.op_kind(1), OpKind::Register);
assert_eq!(instr.op_register(1), Register::EBX);
```

Sources: [src/rust/iced-x86/src/instruction.rs:289-298](), [src/rust/iced-x86/src/decoder.rs:622-665]()

---

# Page: Decoder

# Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/UnitTests/Intel/Decoder/DecoderTest16.txt](src/UnitTests/Intel/Decoder/DecoderTest16.txt)
- [src/UnitTests/Intel/Decoder/DecoderTest32.txt](src/UnitTests/Intel/Decoder/DecoderTest32.txt)
- [src/UnitTests/Intel/Decoder/DecoderTest64.txt](src/UnitTests/Intel/Decoder/DecoderTest64.txt)
- [src/UnitTests/Intel/Formatter/InstructionInfos64.txt](src/UnitTests/Intel/Formatter/InstructionInfos64.txt)
- [src/csharp/Intel/Generator/Enums/Instruction/InstrFlags1.cs](src/csharp/Intel/Generator/Enums/Instruction/InstrFlags1.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/DecoderTests/DecoderTest.cs](src/csharp/Intel/Iced.UnitTests/Intel/DecoderTests/DecoderTest.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/DecoderTests/MiscTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/DecoderTests/MiscTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/DecEncTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/DecEncTests.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/AssemblerRegisters2.g.cs](src/csharp/Intel/Iced/Intel/Assembler/AssemblerRegisters2.g.cs)
- [src/csharp/Intel/Iced/Intel/Decoder.cs](src/csharp/Intel/Iced/Intel/Decoder.cs)
- [src/csharp/Intel/Iced/Intel/DecoderInternal/OpCodeHandlers_Legacy.cs](src/csharp/Intel/Iced/Intel/DecoderInternal/OpCodeHandlers_Legacy.cs)
- [src/csharp/Intel/Iced/Intel/Instruction.cs](src/csharp/Intel/Iced/Intel/Instruction.cs)
- [src/rust/iced-x86/src/decoder/handlers.rs](src/rust/iced-x86/src/decoder/handlers.rs)
- [src/rust/iced-x86/src/decoder/table_de/evex_reader.rs](src/rust/iced-x86/src/decoder/table_de/evex_reader.rs)
- [src/rust/iced-x86/src/decoder/table_de/mod.rs](src/rust/iced-x86/src/decoder/table_de/mod.rs)
- [src/rust/iced-x86/src/decoder/table_de/vex_reader.rs](src/rust/iced-x86/src/decoder/table_de/vex_reader.rs)
- [src/rust/iced-x86/src/decoder/tests/misc_tests.rs](src/rust/iced-x86/src/decoder/tests/misc_tests.rs)
- [src/rust/iced-x86/src/decoder/tests/mod.rs](src/rust/iced-x86/src/decoder/tests/mod.rs)
- [src/rust/iced-x86/src/encoder/tests/dec_enc.rs](src/rust/iced-x86/src/encoder/tests/dec_enc.rs)
- [src/rust/iced-x86/src/instruction_internal.rs](src/rust/iced-x86/src/instruction_internal.rs)

</details>



The Decoder is a core component in the iced-x86 library responsible for translating binary x86/x64 machine code into `Instruction` objects. It supports 16-bit, 32-bit, and 64-bit instruction sets and handles all instruction encoding formats including Legacy, VEX, EVEX, XOP, and MVEX. This document explains the Decoder's architecture, usage, and internal decoding process. For information about the structure of decoded instructions, see [Instruction Structure](#2.1).

## Decoder Overview

The Decoder reads a stream of bytes, interprets them according to x86 instruction encoding rules, and constructs fully populated `Instruction` objects. It maintains state during the decoding process, handling instruction prefixes, opcodes, ModRM bytes, SIB bytes, displacements, and immediates. The Decoder is highly optimized for performance while maintaining accuracy.

## Architecture

### High-Level Decoder Flow

```mermaid
graph TD
    subgraph "Input"
        ByteStream["Machine Code Bytes"]
    end
    
    subgraph "Decoder"
        CodeReader["CodeReader"] --> PrefixDecoder["Prefix Handling"]
        PrefixDecoder --> OpcodeDecoder["Opcode Handling"]
        OpcodeDecoder --> ModRMDecoder["ModRM Parsing"]
        ModRMDecoder --> SIBDecoder["SIB Parsing"]
        ModRMDecoder --> DisplacementDecoder["Displacement Reading"]
        SIBDecoder --> DisplacementDecoder
        OpcodeDecoder --> ImmediateDecoder["Immediate Reading"]
        DisplacementDecoder --> InstructionBuilder["Instruction Builder"]
        ImmediateDecoder --> InstructionBuilder
    end
    
    subgraph "Output"
        Instruction["Instruction Object"]
    end
    
    ByteStream --> CodeReader
    InstructionBuilder --> Instruction
```

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:325-389]()

### Core Components Interaction

```mermaid
graph TD
    subgraph "Decoder System"
        Decoder["Decoder"] --> State["Decoder State"]
        Decoder --> OpcodeHandlers["OpCode Handlers"]
        Decoder --> CodeReader["CodeReader"]
        OpcodeHandlers --> InstructionObject["Instruction"]
        State --> OpcodeHandlers
    end
    
    subgraph "Handler Types"
        OpcodeHandlers --> LegacyHandlers["Legacy Handlers"]
        OpcodeHandlers --> VEXHandlers["VEX Handlers"]
        OpcodeHandlers --> EVEXHandlers["EVEX Handlers"]
        OpcodeHandlers --> XOPHandlers["XOP Handlers"]
        OpcodeHandlers --> MVEXHandlers["MVEX Handlers"]
    end
    
    Input["Machine Code"] --> CodeReader
    InstructionObject --> Output["Decoded Instruction"]
```

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:52-96](), [src/csharp/Intel/Iced/Intel/DecoderInternal/OpCodeHandlers_Legacy.cs:21-185]()

## Decoder API

### Creating a Decoder

The Decoder class provides several factory methods for creating instances:

```csharp
// Create a decoder with specified bitness, code reader, and IP
Decoder.Create(int bitness, CodeReader reader, ulong ip, DecoderOptions options = DecoderOptions.None)

// Create a decoder with specified bitness and byte array
Decoder.Create(int bitness, byte[] data, ulong ip, DecoderOptions options = DecoderOptions.None)

// Simplified versions that use IP = 0
Decoder.Create(int bitness, CodeReader reader, DecoderOptions options = DecoderOptions.None)
Decoder.Create(int bitness, byte[] data, DecoderOptions options = DecoderOptions.None)
```

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:234-277]()

### Decoder Options

The Decoder behavior can be customized with `DecoderOptions` flags:

| Option | Description |
|--------|-------------|
| `None` | Default behavior |
| `NoInvalidCheck` | Don't check for invalid instructions (faster) |
| `AMD` | AMD decoder: decode some invalid instructions as AMD intends |
| `Intel` | Intel decoder (default): instructions AMD supports but Intel doesn't are invalid |
| `KNC` | Decode Knights Corner (KNC) instructions |
| `MPX` | Decode MPX instructions |
| `CET` | Decode CET instructions |
| `LZCNT` | Use LZCNT encoding, else it's BSR/BSF |
| `TZCNT` | Use TZCNT encoding, else it's BSR/BSF |
| `WBNOINVD` | Use WBNOINVD encoding, else it's WBINVD |
| `CLDEMOTE` | Decode CLDEMOTE instructions |
| `RDPRU` | Decode RDPRU instructions |
| `NoWaitBB0F` | WAIT + 0FBBh isn't jmpw/jmpd [reg16/32] |
| `Prefer66` | Prefer 66 prefix over F2/F3 prefixes |
| `PreferF2` | Prefer F2 prefix over F3/66 prefixes |
| `PreferF3` | Prefer F3 prefix over F2/66 prefixes |
| `Jmpe` | Decode jmpe instructions |
| `OldFpu` | Decode some FPU instructions that only exist on older CPUs |
| `MovTr` | Decode mov TR,reg and mov reg,TR instructions |
| `Loadall` | Decode LOADALL instruction |
| `Loadall286` | Decode LOADALL286 instruction |
| `IcebpIsInt1` | ICEBP is INT1 |
| `NoLahfSahf64` | LAHF/SAHF are invalid in 64-bit mode |

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:83-86]()

### Decoding Instructions

The Decoder provides two methods for decoding instructions:

```csharp
// Decode the next instruction and return it
Instruction Decode()

// Decode the next instruction and populate the out parameter
void Decode(out Instruction instruction)
```

The second method is more efficient when reusing an existing `Instruction` variable.

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:318-389]()

### Error Handling

Errors during decoding can be checked using the `LastError` property:

```csharp
DecoderError LastError { get; }
```

Possible values are:
- `None`: No error
- `NoMoreBytes`: The input stream ended unexpectedly
- `InvalidInstruction`: An invalid instruction was encountered

It's recommended to check `Instruction.IsInvalid` to determine if decoding was successful.

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:302-315]()

## Internal Decoder State

The Decoder maintains several internal state structures to track the decoding process:

```mermaid
classDiagram
    class Decoder {
        +instructionPointer: ulong
        +reader: CodeReader
        +state: State
        +options: DecoderOptions
        +is64bMode: bool
        +defaultCodeSize: CodeSize
        +defaultOperandSize: OpSize
        +defaultAddressSize: OpSize
        +Decode(): Instruction
    }
    
    class State {
        +modrm: uint
        +mod: uint
        +reg: uint
        +rm: uint
        +zs: ZState
        +vvvv: uint
        +operandSize: OpSize
        +addressSize: OpSize
    }
    
    class ZState {
        +instructionLength: uint
        +extraRegisterBase: uint
        +extraIndexRegisterBase: uint
        +extraBaseRegisterBase: uint
        +flags: StateFlags
        +mandatoryPrefix: MandatoryPrefixByte
        +segmentPrio: byte
    }
    
    Decoder --> State: contains
    State --> ZState: contains
```

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:53-96](), [src/csharp/Intel/Iced/Intel/Decoder.cs:97-124]()

## Decoding Process

### Core Decoding Algorithm

The core decoding process follows these steps:

1. Initialize the instruction and decoder state
2. Set the default operand and address size based on code bitness
3. Read the first byte to process prefixes (REX, mandatory prefixes, etc.)
4. Dispatch to the appropriate opcode handler based on the opcode byte
5. Read ModRM byte if required by the instruction
6. Process operands (registers, memory references, immediates)
7. Set instruction properties (length, next IP, etc.)
8. Handle flags (invalid instructions, lock prefix, IP-relative addressing)
9. Return the completed instruction

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:334-389]()

### Instruction Encoding Formats

The Decoder handles several instruction encoding formats through specialized methods:

```mermaid
graph LR
    Decoder["Decoder.Decode()"] --> CheckEncoding["Check Encoding Format"]
    
    CheckEncoding --> Legacy["Legacy Format"]
    CheckEncoding --> VEX["VEX Format"]
    CheckEncoding --> EVEX["EVEX Format"]
    CheckEncoding --> XOP["XOP Format"]
    CheckEncoding --> MVEX["MVEX Format"]
    
    Legacy --> LegacyHandler["Legacy OpCode Handler"]
    VEX --> VEXHandler["VEX OpCode Handler"]
    EVEX --> EVEXHandler["EVEX OpCode Handler"]
    XOP --> XOPHandler["XOP OpCode Handler"]
    MVEX --> MVEXHandler["MVEX OpCode Handler"]
    
    LegacyHandler --> BuildInstr["Build Instruction"]
    VEXHandler --> BuildInstr
    EVEXHandler --> BuildInstr
    XOPHandler --> BuildInstr
    MVEXHandler --> BuildInstr
```

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:475-789]()

### Handling Instruction Prefixes

The decoder carefully processes instruction prefixes following x86 architecture rules:

| Prefix Type | Handling |
|-------------|----------|
| REX prefixes (64-bit mode) | Sets operand size, extends register numbers |
| Segment overrides (CS, DS, ES, FS, GS, SS) | Affects memory operand segment |
| LOCK prefix (F0h) | Sets lock flag for atomic operations |
| REPE/REPNE prefixes (F3h/F2h) | Sets repeat flags, may be interpreted as mandatory prefixes |
| Operand-size prefix (66h) | Toggles between 16/32-bit operand size |
| Address-size prefix (67h) | Toggles between 16/32/64-bit addressing |

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:138-185](), [src/csharp/Intel/Iced/Intel/DecoderInternal/OpCodeHandlers_Legacy.cs:79-186]()

### ModRM and SIB Processing

The ModRM byte and optional SIB byte are crucial for determining operands:

```mermaid
graph TB
    ModRM["ModRM Byte"] --> MOD["MOD (2 bits)<br>Memory/Register Mode"]
    ModRM --> REG["REG (3 bits)<br>Register Operand"]
    ModRM --> RM["R/M (3 bits)<br>Register/Memory Operand"]
    
    MOD -->|"00"| MemoryNoDisp["Memory Mode<br>No Displacement"]
    MOD -->|"01"| MemoryDisp8["Memory Mode<br>8-bit Displacement"]
    MOD -->|"10"| MemoryDisp32["Memory Mode<br>32-bit Displacement"]
    MOD -->|"11"| RegisterMode["Register Mode"]
    
    RM -->|"100" AND MOD≠"11"| SIB["SIB Byte"]
    
    SIB --> SCALE["SCALE (2 bits)<br>Index Scale (1,2,4,8)"]
    SIB --> INDEX["INDEX (3 bits)<br>Index Register"]
    SIB --> BASE["BASE (3 bits)<br>Base Register"]
```

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:455-474](), [src/csharp/Intel/Iced/Intel/Decoder.cs:896-1051]()

## OpCode Handlers

The decoder uses specialized opcode handlers to decode different types of instructions. These handlers are organized into tables based on encoding format and opcode:

```mermaid
graph TD
    subgraph "Handler Tables"
        Legacy["Legacy Handlers<br>(MAP0)"]
        VEX["VEX Handlers<br>(0F, 0F38, 0F3A)"]
        EVEX["EVEX Handlers<br>(0F, 0F38, 0F3A)"]
        XOP["XOP Handlers<br>(MAP8, MAP9, MAP10)"]
        MVEX["MVEX Handlers<br>(0F, 0F38, 0F3A)"]
    end
    
    subgraph "Handler Types"
        Simple["OpCodeHandler_Simple<br>(Basic Instructions)"]
        Group["OpCodeHandler_Group<br>(Instruction Groups)"]
        ModRM["OpCodeHandler_ModRM<br>(ModRM-based)"]
        Prefix["OpCodeHandler_Prefix<br>(Prefix Handling)"]
    end
    
    Legacy --> Simple & Group & ModRM & Prefix
    VEX --> VEXHandlers["VEX-specific Handlers"]
    EVEX --> EVEXHandlers["EVEX-specific Handlers"]
    XOP --> XOPHandlers["XOP-specific Handlers"]
    MVEX --> MVEXHandlers["MVEX-specific Handlers"]
```

Sources: [src/csharp/Intel/Iced/Intel/DecoderInternal/OpCodeHandlers_Legacy.cs:21-224](), [src/rust/iced-x86/src/decoder/handlers.rs:63-198]()

## Using the Decoder

### Basic Usage Example

```csharp
// Create a decoder for 64-bit code
byte[] machineCode = new byte[] { 0x48, 0x89, 0xD8 }; // mov rax, rbx
var decoder = Decoder.Create(64, machineCode);

// Decode the first instruction
var instruction = decoder.Decode();

// Check if the instruction is valid
if (!instruction.IsInvalid) {
    Console.WriteLine($"Instruction: {instruction.Mnemonic} {instruction.Op0Kind} {instruction.Op1Kind}");
}

// Decode all instructions in a byte array
decoder = Decoder.Create(64, machineCode);
foreach (var instr in decoder) {
    // Process each instruction
}
```

### Error Handling Example

```csharp
var decoder = Decoder.Create(64, machineCode);
var instruction = decoder.Decode();

if (instruction.IsInvalid) {
    var error = decoder.LastError;
    switch (error) {
        case DecoderError.NoMoreBytes:
            Console.WriteLine("Unexpected end of input");
            break;
        case DecoderError.InvalidInstruction:
            Console.WriteLine("Invalid instruction encoding");
            break;
    }
}
```

## Implementation Details

### Instruction Length Calculation

The decoder tracks instruction length by incrementing a counter as it reads each byte. The final length is stored in the `Instruction` object:

```csharp
uint instrLen = state.zs.instructionLength;
Debug.Assert(0 <= instrLen && instrLen <= IcedConstants.MaxInstructionLength);
instruction.Length = (int)instrLen;
```

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:356-358]()

### RIP-Relative Addressing

In 64-bit mode, the decoder handles RIP-relative addressing by calculating the effective address:

```csharp
if ((flags & StateFlags.IpRel64) != 0) {
    var addr = instruction.MemoryDisplacement64 + ip;
    instruction.MemoryDisplacement64 = addr;
}
```

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:365-370]()

### Reading Immediate Values

The decoder reads immediate values from the instruction stream based on the operand size:

```csharp
[MethodImpl(MethodImplOptions.AggressiveInlining)]
internal uint ReadByte() { /* ... */ }

[MethodImpl(MethodImplOptions.AggressiveInlining)]
internal uint ReadUInt16() => ReadByte() | (ReadByte() << 8);

[MethodImpl(MethodImplOptions.AggressiveInlining)]
internal uint ReadUInt32() => ReadByte() | (ReadByte() << 8) | (ReadByte() << 16) | (ReadByte() << 24);

[MethodImpl(MethodImplOptions.AggressiveInlining)]
internal ulong ReadUInt64() => (ulong)ReadUInt32() | ((ulong)ReadUInt32() << 32);
```

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:279-300]()

## Performance Considerations

The Decoder is designed for high performance with several optimizations:

1. Aggressive inlining of key methods to reduce call overhead
2. Using `OpCodeHandler` tables for efficient opcode dispatch
3. Minimizing memory allocations during the decoding process
4. Optimized instruction length tracking
5. Efficient state management with specialized structures

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:279-412]()

## Extending the Decoder

While the Decoder itself doesn't have a public extension mechanism, its behavior can be customized through `DecoderOptions`. For advanced scenarios, creating a custom `CodeReader` implementation can provide additional flexibility.

## Related Components

The Decoder works closely with several other components in the iced-x86 library:

1. **Instruction** - The data structure produced by the Decoder that represents a decoded instruction
2. **CodeReader** - Provides bytes to the Decoder from various sources
3. **Encoder** - Converts Instructions back into machine code bytes
4. **Formatter** - Converts Instructions to text representation
5. **InstructionInfo** - Provides detailed information about Instructions

Sources: [src/csharp/Intel/Iced/Intel/Decoder.cs:52-96](), [src/csharp/Intel/Iced/Intel/Instruction.cs:12-47]()

---

# Page: Encoder

# Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/UnitTests/Intel/Decoder/DecoderTest16.txt](src/UnitTests/Intel/Decoder/DecoderTest16.txt)
- [src/UnitTests/Intel/Decoder/DecoderTest32.txt](src/UnitTests/Intel/Decoder/DecoderTest32.txt)
- [src/UnitTests/Intel/Decoder/DecoderTest64.txt](src/UnitTests/Intel/Decoder/DecoderTest64.txt)
- [src/UnitTests/Intel/Encoder/OpCodeInfos.txt](src/UnitTests/Intel/Encoder/OpCodeInfos.txt)
- [src/UnitTests/Intel/Formatter/InstructionInfos64.txt](src/UnitTests/Intel/Formatter/InstructionInfos64.txt)
- [src/csharp/Intel/Generator/Encoder/EncoderTypesGen.cs](src/csharp/Intel/Generator/Encoder/EncoderTypesGen.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/DecEncTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/DecEncTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/MiscTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/MiscTests.cs)
- [src/csharp/Intel/Iced/Intel/Code.g.cs](src/csharp/Intel/Iced/Intel/Code.g.cs)
- [src/csharp/Intel/Iced/Intel/DecoderInternal/OpCodeHandlers_Legacy.cs](src/csharp/Intel/Iced/Intel/DecoderInternal/OpCodeHandlers_Legacy.cs)
- [src/csharp/Intel/Iced/Intel/Encoder.cs](src/csharp/Intel/Iced/Intel/Encoder.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/EncoderOpCodeHandler.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/EncoderOpCodeHandler.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/Enums.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/Enums.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/OpCodeHandlers.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/OpCodeHandlers.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/OpCodeInfoData.g.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/OpCodeInfoData.g.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/OpHandlers.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/OpHandlers.cs)
- [src/csharp/Intel/Iced/Intel/MemoryOperand.cs](src/csharp/Intel/Iced/Intel/MemoryOperand.cs)
- [src/rust/iced-x86/src/encoder.rs](src/rust/iced-x86/src/encoder.rs)
- [src/rust/iced-x86/src/encoder/handlers_table.rs](src/rust/iced-x86/src/encoder/handlers_table.rs)
- [src/rust/iced-x86/src/encoder/mem_op.rs](src/rust/iced-x86/src/encoder/mem_op.rs)
- [src/rust/iced-x86/src/encoder/op_code_data.rs](src/rust/iced-x86/src/encoder/op_code_data.rs)
- [src/rust/iced-x86/src/encoder/op_code_handler.rs](src/rust/iced-x86/src/encoder/op_code_handler.rs)
- [src/rust/iced-x86/src/encoder/op_code_tbl.rs](src/rust/iced-x86/src/encoder/op_code_tbl.rs)
- [src/rust/iced-x86/src/encoder/ops.rs](src/rust/iced-x86/src/encoder/ops.rs)
- [src/rust/iced-x86/src/encoder/tests/dec_enc.rs](src/rust/iced-x86/src/encoder/tests/dec_enc.rs)
- [src/rust/iced-x86/src/encoder/tests/mod.rs](src/rust/iced-x86/src/encoder/tests/mod.rs)

</details>



The Encoder is a core component of the iced-x86 library responsible for converting instructions back to machine code bytes. It complements the [Decoder](#2.2) by performing the reverse operation – while the Decoder translates raw bytes into `Instruction` objects, the Encoder converts `Instruction` objects back into bytes. If you need to encode multiple instructions with branch target fixing, see the [Block Encoder](#2.4) instead.

## Overview

The Encoder takes an `Instruction` object (either created manually or obtained from the Decoder) and produces the bytes that represent that instruction. It handles all x86 and x86-64-specific encoding rules, including operand sizes, addressing modes, prefixes, and the various instruction encoding formats (legacy, VEX, EVEX, XOP, etc.).

```mermaid
flowchart LR
    subgraph "Encoding Process"
        Instruction["Instruction"]
        OpCodeHandler["OpCodeHandler"]
        EncodedBytes["Encoded Bytes"]
        
        Instruction --> |"select handler"| OpCodeHandler
        OpCodeHandler --> |"encode"| EncodedBytes
    end
```

Sources: [src/rust/iced-x86/src/encoder.rs](), [src/csharp/Intel/Iced/Intel/Encoder.cs]()

## Architecture

The Encoder is part of the instruction processing pipeline of the iced-x86 library. It works with `Instruction` objects and produces byte arrays that can be written to memory or saved to a file.

```mermaid
flowchart LR
    subgraph "Instruction Processing Pipeline"
        RawBytes["Raw Bytes"]
        Decoder["Decoder"]
        Instruction["Instruction"]
        Encoder["Encoder"]
        EncodedBytes["Encoded Bytes"]
        
        RawBytes --> Decoder
        Decoder --> Instruction
        Instruction --> Encoder
        Encoder --> EncodedBytes
    end
```

Sources: [src/rust/iced-x86/src/encoder.rs](), [src/csharp/Intel/Iced/Intel/Encoder.cs]()

## Implementation Details

### Initialization

The Encoder is initialized with a bitness value (16, 32, or 64) that determines the target architecture. In Rust, it manages an internal buffer to store the encoded bytes, while in C# it uses a `CodeWriter` interface to write the encoded bytes.

```rust
// Rust initialization
let mut encoder = Encoder::new(64); // For 64-bit code

// C# initialization
var encoder = Encoder.Create(64, new CodeWriterImpl());
```

Sources: [src/rust/iced-x86/src/encoder.rs:42-59](), [src/csharp/Intel/Iced/Intel/Encoder.cs:40-58]()

### Encoding Process

The encoding process consists of the following steps:

1. The Encoder receives an `Instruction` object and an optional RIP (instruction pointer) value
2. It validates the instruction's code and operands
3. It selects the appropriate OpCodeHandler based on the instruction's Code
4. The handler generates the encoded bytes, taking into account:
   - Operand sizes
   - Addressing modes
   - Prefixes (segment, operand size, address size, lock, REP, etc.)
   - Special encoding rules for VEX, EVEX, XOP, and MVEX instructions

```mermaid
flowchart TD
    Start["Encode Instruction"] --> ValidateInstruction["Validate Instruction"]
    ValidateInstruction --> SelectHandler["Select OpCodeHandler"]
    SelectHandler --> EncodeBytes["Generate Encoded Bytes"]
    EncodeBytes --> UpdateConstantOffsets["Update Constant Offsets"]
    UpdateConstantOffsets --> End["Return Encoded Bytes"]
    
    subgraph "EncodeOperation"
        SelectHandler
        EncodePrefixes["Encode Prefixes"]
        EncodeOpCode["Encode OpCode"]
        EncodeModRM["Encode ModRM/SIB"]
        EncodeDisplacement["Encode Displacement"]
        EncodeImmediate["Encode Immediate"]
        
        EncodePrefixes --> EncodeOpCode
        EncodeOpCode --> EncodeModRM
        EncodeModRM --> EncodeDisplacement
        EncodeDisplacement --> EncodeImmediate
    end
```

Sources: [src/rust/iced-x86/src/encoder/op_code_handler.rs](), [src/csharp/Intel/Iced/Intel/EncoderInternal/EncoderOpCodeHandler.cs]()

### Handler Selection

The Encoder uses the instruction's `Code` value to look up the appropriate handler in a table. These handlers are specialized for different instruction formats and encoding schemes.

```mermaid
flowchart LR
    Instruction["Instruction"] --> Code["Code"]
    Code --> HandlerTable["Handler Table"]
    HandlerTable --> |"lookup"| Handler["OpCodeHandler"]
    
    subgraph "Handler Types"
        LegacyHandler["Legacy Handler"]
        VexHandler["VEX Handler"]
        EvexHandler["EVEX Handler"]
        XopHandler["XOP Handler"]
        MvexHandler["MVEX Handler"]
    end
    
    Handler --> LegacyHandler
    Handler --> VexHandler
    Handler --> EvexHandler
    Handler --> XopHandler
    Handler --> MvexHandler
```

Sources: [src/rust/iced-x86/src/encoder/handlers_table.rs](), [src/rust/iced-x86/src/encoder/op_code_handler.rs]()

### Constant Offsets

After encoding, the Encoder provides information about the positions of key elements within the encoded instruction through the `ConstantOffsets` structure. This information can be useful for inspecting or modifying the encoded instruction.

| Offset Field | Description |
|--------------|-------------|
| `immediate_offset` | Start offset of the immediate value |
| `immediate_size` | Size of the immediate value in bytes |
| `immediate_offset2` | Start offset of the second immediate value (if any) |
| `immediate_size2` | Size of the second immediate value in bytes |
| `displacement_offset` | Start offset of the displacement value |
| `displacement_size` | Size of the displacement value in bytes |

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs:97-117]()

## Encoding Options

The Encoder provides several options to control the encoding process:

### VEX Encoding Options

- `prevent_vex2`: When set to `true`, forces the use of 3-byte VEX encoding instead of 2-byte VEX encoding
- `vex_wig`: Controls the VEX.W bit for instructions where it's ignored
- `vex_lig`: Controls the VEX.L bit for instructions where it's ignored

### EVEX Encoding Options

- `evex_wig`: Controls the EVEX.W bit for instructions where it's ignored
- `evex_lig`: Controls the EVEX.L'L bits for instructions where they're ignored

### MVEX Encoding Options

- `mvex_wig`: Controls the MVEX.W bit for instructions where it's ignored

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs:455-557](), [src/csharp/Intel/Iced/Intel/Encoder.cs:45-65]()

## Special Cases and Error Handling

### Memory Operands

Memory operands with certain registers (BP, EBP, RBP, R13) require a displacement even if none is specified in the instruction. The Encoder automatically adds a zero displacement in these cases.

```
// Example: MOV EAX, [EBP] is encoded as MOV EAX, [EBP+0]
```

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs:356-452]()

### Error Handling

The Encoder returns error messages in the following scenarios:

1. Invalid bitness (not 16, 32, or 64)
2. Invalid instruction code
3. Instruction not supported in the current bitness (e.g., 64-bit instructions in 32-bit mode)
4. Invalid operand combinations
5. Invalid use of LOCK prefix
6. Invalid use of segment prefixes

The error messages are returned as strings that describe the specific error.

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs:226-243](), [src/csharp/Intel/Iced/Intel/EncoderInternal/EncoderOpCodeHandler.cs]()

## Memory Operand Structure

The Encoder works with memory operands specified through the `MemoryOperand` structure, which supports various addressing modes:

```
[base + index*scale + displacement]
```

The structure has the following fields:

| Field | Description |
|-------|-------------|
| `base` | Base register (e.g., EAX, RBP) |
| `index` | Index register (e.g., ECX, R8) |
| `scale` | Scale factor for index (1, 2, 4, or 8) |
| `displacement` | Displacement value |
| `displ_size` | Size of displacement (0, 1, 2, 4, or 8) |
| `is_broadcast` | Whether this memory reference uses broadcasting (EVEX/MVEX) |
| `segment_prefix` | Segment override prefix (ES, CS, SS, DS, FS, GS) |

Sources: [src/rust/iced-x86/src/encoder/mem_op.rs](), [src/csharp/Intel/Iced/Intel/MemoryOperand.cs]()

## Usage Examples

### Basic Encoding

```rust
// Rust
let mut encoder = Encoder::new(64);
let instr = Instruction::with2(Code::Add_r64_rm64, Register::RAX, Register::RCX).unwrap();
let encoded_size = encoder.encode(&instr, 0).unwrap();
let encoded_bytes = encoder.take_buffer();
// encoded_bytes now contains [0x48, 0x03, 0xC1]
```

```csharp
// C#
var encoder = Encoder.Create(64, new CodeWriterImpl());
var instr = Instruction.Create(Code.Add_r64_rm64, Register.RAX, Register.RCX);
uint encodedSize = encoder.Encode(instr, 0);
// The encoded bytes [0x48, 0x03, 0xC1] are written to the code writer
```

### Encoding With Memory Operands

```rust
// Rust
let mut encoder = Encoder::new(64);
let memory = MemoryOperand::with_base_displ(Register::RBP, 0x20);
let instr = Instruction::with2(Code::Mov_r64_rm64, Register::RAX, memory).unwrap();
let encoded_size = encoder.encode(&instr, 0).unwrap();
let encoded_bytes = encoder.take_buffer();
// encoded_bytes now contains [0x48, 0x8B, 0x45, 0x20]
```

```csharp
// C#
var encoder = Encoder.Create(64, new CodeWriterImpl());
var memory = new MemoryOperand(Register.RBP, displacement: 0x20);
var instr = Instruction.Create(Code.Mov_r64_rm64, Register.RAX, memory);
uint encodedSize = encoder.Encode(instr, 0);
// The encoded bytes [0x48, 0x8B, 0x45, 0x20] are written to the code writer
```

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs:31-96](), [src/csharp/Intel/Iced/Intel/EncoderInternal/EncoderOpCodeHandler.cs]()

## Conclusion

The Encoder is a central component in the iced-x86 library that enables converting `Instruction` objects back to machine code bytes. It supports all x86 and x86-64 instruction formats and encoding schemes, and provides options for controlling the encoding process. The Encoder is used by the BlockEncoder for encoding blocks of instructions with branch target fixing, and can be used directly for encoding individual instructions.

---

# Page: Block Encoder

# Block Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/csharp/Intel/Generator/Encoder/EncoderTypesGen.cs](src/csharp/Intel/Generator/Encoder/EncoderTypesGen.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/MiscTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/MiscTests.cs)
- [src/csharp/Intel/Iced/Intel/Encoder.cs](src/csharp/Intel/Iced/Intel/Encoder.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/EncoderOpCodeHandler.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/EncoderOpCodeHandler.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/Enums.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/Enums.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/OpCodeHandlers.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/OpCodeHandlers.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/OpHandlers.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/OpHandlers.cs)
- [src/csharp/Intel/Iced/Intel/MemoryOperand.cs](src/csharp/Intel/Iced/Intel/MemoryOperand.cs)
- [src/rust/iced-x86/src/block_enc.rs](src/rust/iced-x86/src/block_enc.rs)
- [src/rust/iced-x86/src/block_enc/block.rs](src/rust/iced-x86/src/block_enc/block.rs)
- [src/rust/iced-x86/src/block_enc/instr/call_instr.rs](src/rust/iced-x86/src/block_enc/instr/call_instr.rs)
- [src/rust/iced-x86/src/block_enc/instr/ip_relmem_instr.rs](src/rust/iced-x86/src/block_enc/instr/ip_relmem_instr.rs)
- [src/rust/iced-x86/src/block_enc/instr/jcc_instr.rs](src/rust/iced-x86/src/block_enc/instr/jcc_instr.rs)
- [src/rust/iced-x86/src/block_enc/instr/jmp_instr.rs](src/rust/iced-x86/src/block_enc/instr/jmp_instr.rs)
- [src/rust/iced-x86/src/block_enc/instr/mod.rs](src/rust/iced-x86/src/block_enc/instr/mod.rs)
- [src/rust/iced-x86/src/block_enc/instr/simple_br_instr.rs](src/rust/iced-x86/src/block_enc/instr/simple_br_instr.rs)
- [src/rust/iced-x86/src/block_enc/instr/simple_instr.rs](src/rust/iced-x86/src/block_enc/instr/simple_instr.rs)
- [src/rust/iced-x86/src/block_enc/instr/xbegin_instr.rs](src/rust/iced-x86/src/block_enc/instr/xbegin_instr.rs)
- [src/rust/iced-x86/src/encoder.rs](src/rust/iced-x86/src/encoder.rs)
- [src/rust/iced-x86/src/encoder/handlers_table.rs](src/rust/iced-x86/src/encoder/handlers_table.rs)
- [src/rust/iced-x86/src/encoder/mem_op.rs](src/rust/iced-x86/src/encoder/mem_op.rs)
- [src/rust/iced-x86/src/encoder/op_code_handler.rs](src/rust/iced-x86/src/encoder/op_code_handler.rs)
- [src/rust/iced-x86/src/encoder/op_code_tbl.rs](src/rust/iced-x86/src/encoder/op_code_tbl.rs)
- [src/rust/iced-x86/src/encoder/ops.rs](src/rust/iced-x86/src/encoder/ops.rs)
- [src/rust/iced-x86/src/encoder/tests/mod.rs](src/rust/iced-x86/src/encoder/tests/mod.rs)

</details>



The Block Encoder component in iced-x86 provides functionality for encoding blocks of instructions, with special handling for branch instructions when code is relocated from one memory location to another. Unlike the basic [Encoder](#2.3) which processes instructions individually, the Block Encoder handles entire instruction blocks, automatically fixing branches that would break when code is moved.

## Purpose and Functionality

Block Encoder serves several key purposes:

1. Encoding multiple instructions as a coherent block
2. Automatically adjusting branch targets when code is relocated
3. Optimizing branch encodings based on target distance
4. Converting between short, near, and indirect branch forms as needed
5. Generating compact, correctly-functioning code regardless of instruction placement

This component is essential for scenarios like JIT compilation, dynamic code generation, and code relocation.

## Core Structures

### Block Encoder Components

```mermaid
classDiagram
    class BlockEncoder {
        -blocks: Vec~(Block, usize, usize)~
        -all_instrs: Vec~(InstrBase, Box~dyn Instr~)~
        -all_ips: Vec~u64~
        -benc: BlockEncInt
        +encode(bitness, block, options): Result~BlockEncoderResult~
        +encode_slice(bitness, blocks, options): Result~Vec~BlockEncoderResult~~
        -encode2(): Result
    }
    
    class InstructionBlock {
        +instructions: &[Instruction]
        +rip: u64
        +new(instructions, rip): Self
    }
    
    class BlockEncoderResult {
        +rip: u64
        +code_buffer: Vec~u8~
        +reloc_infos: Vec~RelocInfo~
        +new_instruction_offsets: Vec~u32~
        +constant_offsets: Vec~ConstantOffsets~
    }
    
    class RelocInfo {
        +address: u64
        +kind: RelocKind
        +new(kind, address): Self
    }
    
    class BlockEncoderOptions {
        <<enum>>
        +NONE
        +DONT_FIX_BRANCHES
        +RETURN_NEW_INSTRUCTION_OFFSETS
        +RETURN_CONSTANT_OFFSETS
        +RETURN_RELOC_INFOS
    }
    
    BlockEncoder ..> InstructionBlock: "processes"
    BlockEncoder ..> BlockEncoderOptions: "uses"
    BlockEncoder --> BlockEncoderResult: "produces"
    BlockEncoderResult o-- RelocInfo: "contains"
```

Sources: [src/rust/iced-x86/src/block_enc.rs:30-153](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc.rs:30-153)

### Instruction Handlers

The Block Encoder uses specialized handlers for different instruction types:

```mermaid
classDiagram
    class Instr {
        <<trait>>
        +get_target_instr(): (&mut TargetInstr, u64)
        +optimize(base, ctx, gained): bool
        +encode(base, ctx): Result~(ConstantOffsets, bool)~
    }
    
    class JccInstr {
        -bitness: u8
        -instruction: Instruction
        -target_instr: TargetInstr
        -pointer_data: Option~Rc~RefCell~BlockData~~~
        -instr_kind: InstrKind
        -short_instruction_size: u8
        -near_instruction_size: u8
        -long_instruction_size64: u8
    }
    
    class JmpInstr {
        -bitness: u8
        -instruction: Instruction
        -target_instr: TargetInstr
        -pointer_data: Option~Rc~RefCell~BlockData~~~
        -instr_kind: InstrKind
        -short_instruction_size: u8
        -near_instruction_size: u8
    }
    
    class CallInstr {
        -bitness: u8
        -instruction: Instruction
        -target_instr: TargetInstr
        -orig_instruction_size: u8
        -pointer_data: Option~Rc~RefCell~BlockData~~~
        -use_orig_instruction: bool
    }
    
    class SimpleBranchInstr {
        -bitness: u8
        -instruction: Instruction
        -target_instr: TargetInstr
        -pointer_data: Option~Rc~RefCell~BlockData~~~
        -instr_kind: InstrKind
    }
    
    class IpRelMemOpInstr {
        -instruction: Instruction
        -instr_kind: InstrKind
        -eip_instruction_size: u8
        -rip_instruction_size: u8
        -target_instr: TargetInstr
    }
    
    class SimpleInstr {
        -instruction: Instruction
    }
    
    Instr <|.. JccInstr: "implements"
    Instr <|.. JmpInstr: "implements"
    Instr <|.. CallInstr: "implements"
    Instr <|.. SimpleBranchInstr: "implements"
    Instr <|.. IpRelMemOpInstr: "implements"
    Instr <|.. SimpleInstr: "implements"
```

Sources: 
- [src/rust/iced-x86/src/block_enc/instr/mod.rs:51-58](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/mod.rs:51-58)
- [src/rust/iced-x86/src/block_enc/instr/jcc_instr.rs:19-29](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/jcc_instr.rs:19-29)
- [src/rust/iced-x86/src/block_enc/instr/jmp_instr.rs:19-28](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/jmp_instr.rs:19-28)
- [src/rust/iced-x86/src/block_enc/instr/call_instr.rs:10-17](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/call_instr.rs:10-17)
- [src/rust/iced-x86/src/block_enc/instr/simple_instr.rs:8-10](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/simple_instr.rs:8-10)

## Encoding Process

The Block Encoder follows a multi-step process when encoding instructions:

```mermaid
flowchart TD
    Init["Initialize BlockEncoder\nnew(bitness, blocks, options)"]
    ClassifyInstrs["Classify instructions\nCreateInstructionHandlers"]
    FindTargets["Identify branch targets"]
    Optimize["Run optimization loop\n(up to 5 passes)"]
    FinalizeSizes["Finalize instruction sizes"]
    Encode["Encode all instructions"]
    CreateResult["Produce BlockEncoderResult(s)"]
    
    Init --> ClassifyInstrs
    ClassifyInstrs --> FindTargets
    FindTargets --> Optimize
    Optimize --> FinalizeSizes
    FinalizeSizes --> Encode
    Encode --> CreateResult
    
    subgraph "Optimization Phase"
        OptimizeLoop["For each optimization pass"]
        ForBlock["For each block"]
        ForInstr["For each instruction"]
        TryOptimize["Try to optimize\ninstr.optimize()"]
        UpdateSize["Update size if optimized"]
        CheckMore["More optimizations?"]
        
        OptimizeLoop --> ForBlock
        ForBlock --> ForInstr
        ForInstr --> TryOptimize
        TryOptimize --> UpdateSize
        UpdateSize --> ForInstr
        ForInstr -- "All processed" --> ForBlock
        ForBlock -- "All blocks" --> CheckMore
        CheckMore -- "Yes" --> OptimizeLoop
        CheckMore -- "No" --> EndOpt["End optimization"]
    end
    
    Optimize --> OptimizeLoop
```

Sources: 
- [src/rust/iced-x86/src/block_enc.rs:148-242](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc.rs:148-242)
- [src/rust/iced-x86/src/block_enc.rs:352-385](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc.rs:352-385)

## Branch Optimization

A key functionality of the Block Encoder is optimizing branch instructions based on their target distance:

```mermaid
flowchart TD
    Start["Start branch optimization"]
    GetTargetAddr["Get target address"]
    CalcDistance["Calculate distance to target"]
    TryShort["Can use short branch?\n(i8 displacement)"]
    TryNear["Can use near branch?\n(i32 displacement or same block)"]
    UseShort["Use short form\n(e.g., je short target)"]
    UseNear["Use near form\n(e.g., je near target)"]
    UseLong["Use long form\n(e.g., jne short skip + jmp qword ptr [mem])"]
    Done["Complete"]
    
    Start --> GetTargetAddr
    GetTargetAddr --> CalcDistance
    CalcDistance --> TryShort
    TryShort -- "Yes" --> UseShort
    TryShort -- "No" --> TryNear
    TryNear -- "Yes" --> UseNear
    TryNear -- "No" --> UseLong
    UseShort --> Done
    UseNear --> Done
    UseLong --> Done
```

Sources:
- [src/rust/iced-x86/src/block_enc/instr/jcc_instr.rs:91-139](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/jcc_instr.rs:91-139)
- [src/rust/iced-x86/src/block_enc/instr/jmp_instr.rs:71-119](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/jmp_instr.rs:71-119)

### Branch Encoding Forms

The Block Encoder uses different encoding forms for branch instructions based on the target distance:

| Branch Type | Short Form | Near Form | Long Form (64-bit only) |
|-------------|------------|-----------|-------------------------|
| Conditional Jump (JCC) | `je short target` (2 bytes) | `je near target` (6 bytes) | `jne short skip` + `jmp qword ptr [mem]` (8+ bytes) |
| Unconditional Jump | `jmp short target` (2 bytes) | `jmp near target` (5 bytes) | `jmp qword ptr [mem]` (6+ bytes) |
| Call | N/A | `call near target` (5 bytes) | `call qword ptr [mem]` (6+ bytes) |
| Loop/RCX | `loop short target` (2 bytes) | `loop short tmp` + `jmp short skip` + `tmp: jmp near target` (8+ bytes) | Complex sequence with memory indirection |

Sources:
- [src/rust/iced-x86/src/block_enc/instr/jcc_instr.rs:191-207](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/jcc_instr.rs:191-207)
- [src/rust/iced-x86/src/block_enc/instr/jmp_instr.rs:133-145](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/jmp_instr.rs:133-145)
- [src/rust/iced-x86/src/block_enc/instr/call_instr.rs:87-102](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/call_instr.rs:87-102)

## API Reference

### BlockEncoder Methods

The primary public methods of the `BlockEncoder` are:

```rust
// Encode a single block of instructions
pub fn encode(
    bitness: u32,               // 16, 32, or 64
    block: InstructionBlock<'_>, // Block to encode
    options: u32                // BlockEncoderOptions flags
) -> Result<BlockEncoderResult, IcedError>

// Encode multiple blocks of instructions
pub fn encode_slice(
    bitness: u32,                   // 16, 32, or 64
    blocks: &[InstructionBlock<'_>], // Blocks to encode
    options: u32                    // BlockEncoderOptions flags
) -> Result<Vec<BlockEncoderResult>, IcedError>
```

Sources: [src/rust/iced-x86/src/block_enc.rs:286-349](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc.rs:286-349)

### BlockEncoderOptions

Options that control the behavior of the Block Encoder:

| Option | Description |
|--------|-------------|
| `NONE` | Default behavior |
| `DONT_FIX_BRANCHES` | Don't optimize or fix branches that are too short/long |
| `RETURN_NEW_INSTRUCTION_OFFSETS` | Return offsets of instructions in the encoded output |
| `RETURN_CONSTANT_OFFSETS` | Return offsets of constants (immediates, displacements) |
| `RETURN_RELOC_INFOS` | Return relocation information |

Source: [src/rust/iced-x86/src/block_enc/enums.rs](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/enums.rs)

## Example Usage

Basic usage example for encoding a block of instructions:

```rust
// Original bytes: je short $-2, add dh,cl, sbb r9d,ebx
let bytes = b"\x75\xFC\x00\xCE\x41\x19\xD9";
let decoder = Decoder::with_ip(64, bytes, 0x1234_5678_9ABC_DEF0, DecoderOptions::NONE);
let instructions: Vec<_> = decoder.into_iter().collect();

// Create a block at new location (orig_rip + 8)
let block = InstructionBlock::new(&instructions, 0x1234_5678_9ABC_DEF8);
let result = match BlockEncoder::encode(64, block, BlockEncoderOptions::NONE) {
    Err(err) => panic!("Failed: {}", err),
    Ok(result) => result.code_buffer,
};
// result contains b"\x75\xF4\x00\xCE\x41\x19\xD9" - note adjusted jump target
```

Source: [src/rust/iced-x86/src/block_enc.rs:264-282](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc.rs:264-282)

Example with multiple blocks:

```rust
// Create multiple blocks of instructions
let block1 = InstructionBlock::new(&instructions1, 0x1234_5678_9ABC_DEF8);
let block2 = InstructionBlock::new(&instructions2, 0x8000_4000_2000_1000);

// Encode both blocks, handling branches between them
let results = match BlockEncoder::encode_slice(64, &[block1, block2], BlockEncoderOptions::NONE) {
    Err(err) => panic!("Failed: {}", err),
    Ok(result) => result,
};
// results[0].code_buffer and results[1].code_buffer contain the encoded bytes
```

Source: [src/rust/iced-x86/src/block_enc.rs:316-343](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc.rs:316-343)

## Implementation Details

### Block Encoder Architecture

The Block Encoder is built around several key components that work together:

```mermaid
flowchart TB
    BlockEncoder["BlockEncoder"]
    Encoder["Encoder"]
    InstrHandlers["Instruction Handlers"]
    Optimizers["Branch Optimizers"]
    MemoryManager["Pointer Data Manager"]
    EncodedBytes["Encoded Bytes"]
    
    BlockEncoder -->|"creates"| InstrHandlers
    BlockEncoder -->|"uses"| Encoder
    InstrHandlers -->|"optimize branches"| Optimizers
    Optimizers -->|"may allocate"| MemoryManager
    InstrHandlers -->|"encode using"| Encoder
    MemoryManager -->|"stored at end of"| EncodedBytes
    Encoder -->|"produces"| EncodedBytes
```

Sources:
- [src/rust/iced-x86/src/block_enc.rs:111-146](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc.rs:111-146)
- [src/rust/iced-x86/src/block_enc/block.rs:10-36](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/block.rs:10-36)

### InstrBase and InstrContext

Key supporting structures for instruction handling:

```mermaid
classDiagram
    class InstrBase {
        +size: u32
        +orig_ip: u64
        +done: bool
    }
    
    class InstrContext {
        +block: &mut Block
        +all_ips: &mut [u64]
        +ip: u64
    }
    
    class TargetInstr {
        <<enum>>
        Uninitialized
        Instruction(usize)
        Address(u64)
        IsOwner
        +is_in_block(block: &Block): bool
        +address(ctx: &mut InstrContext<'_>): u64
    }
    
    Instr -- InstrBase: "uses"
    Instr -- InstrContext: "processes with"
    Instr -- TargetInstr: "identifies targets with"
```

Sources: 
- [src/rust/iced-x86/src/block_enc/instr/mod.rs:37-49](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/mod.rs:37-49)
- [src/rust/iced-x86/src/block_enc/instr/mod.rs:69-116](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/mod.rs:69-116)

## Limitations and Considerations

1. **RIP-relative memory operands**: In 64-bit mode, if an instruction uses RIP-relative addressing, the data must be within ±2GB of the new instruction location. If not, the Block Encoder will return an error.

2. **Branch distances**: In 64-bit mode, branch targets that are too far away (>2GB) are rewritten as indirect jumps through memory. While this allows reaching any address, it adds a slight performance overhead.

3. **Optimization iterations**: The Block Encoder performs at most 5 optimization passes. This is sufficient for most code, but extremely complex code with many interdependent branches might not achieve optimal encoding in all cases.

4. **Memory usage**: For long branches in 64-bit mode, the Block Encoder allocates additional memory at the end of the code block to store target addresses. This increases the overall code size.

Sources:
- [src/rust/iced-x86/src/block_enc/instr/ip_relmem_instr.rs:120-123](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc/instr/ip_relmem_instr.rs:120-123)
- [src/rust/iced-x86/src/block_enc.rs:352-355](https://github.com/icedland/iced/blob/master/src/rust/iced-x86/src/block_enc.rs:352-355)

---

# Page: Formatters

# Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/csharp/Intel/Iced.UnitTests/Intel/FormatterTests/Gas/MiscTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/FormatterTests/Gas/MiscTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/FormatterTests/Intel/MiscTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/FormatterTests/Intel/MiscTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/FormatterTests/Masm/MiscTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/FormatterTests/Masm/MiscTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/FormatterTests/Nasm/MiscTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/FormatterTests/Nasm/MiscTests.cs)
- [src/csharp/Intel/Iced/Intel/FormatterOptions.cs](src/csharp/Intel/Iced/Intel/FormatterOptions.cs)
- [src/csharp/Intel/Iced/Intel/GasFormatter.cs](src/csharp/Intel/Iced/Intel/GasFormatter.cs)
- [src/csharp/Intel/Iced/Intel/IntelFormatter.cs](src/csharp/Intel/Iced/Intel/IntelFormatter.cs)
- [src/csharp/Intel/Iced/Intel/MasmFormatter.cs](src/csharp/Intel/Iced/Intel/MasmFormatter.cs)
- [src/csharp/Intel/Iced/Intel/NasmFormatter.cs](src/csharp/Intel/Iced/Intel/NasmFormatter.cs)
- [src/rust/iced-x86/src/formatter/fmt_opts.rs](src/rust/iced-x86/src/formatter/fmt_opts.rs)
- [src/rust/iced-x86/src/formatter/mod.rs](src/rust/iced-x86/src/formatter/mod.rs)

</details>



The Formatters system in iced-x86 is responsible for converting decoded `Instruction` objects into human-readable assembly code text. It supports multiple assembly syntaxes, including Intel, MASM, NASM, and GAS (AT&T), with highly customizable formatting options.

## Overview

Formatters translate the binary representation of instructions (decoded by the [Decoder](#2.2)) into human-readable text. Different assembly languages use different syntaxes, and iced-x86 supports the most common ones through specialized formatter implementations.

```mermaid
flowchart LR
    subgraph "Instruction Processing"
        Decoder["Decoder"] -->|decodes| Instruction["Instruction"]
        Instruction -->|formatted by| Formatter["Formatter"]
        Formatter -->|produces| Assembly["Assembly Text"]
    end

    subgraph "Formatter Types"
        Formatter --> Intel["IntelFormatter"]
        Formatter --> MASM["MasmFormatter"]
        Formatter --> NASM["NasmFormatter"]
        Formatter --> GAS["GasFormatter"]
        Formatter --> Fast["FastFormatter"]
    end

    subgraph "Configuration"
        FormatterOptions["FormatterOptions"]
        SymbolResolver["ISymbolResolver"]
        FormatterOutput["FormatterOutput"]
    end

    FormatterOptions --> Formatter
    SymbolResolver --> Formatter
    Formatter --> FormatterOutput
```

Sources: [src/rust/iced-x86/src/formatter/mod.rs:1-748]()

## Formatter Interface

At the heart of the formatting system is the `Formatter` trait (Rust) or interface (C#), which defines the API for formatting instructions.

```mermaid
classDiagram
    class Formatter {
        +format(instruction, output)
        +format_mnemonic(instruction, output)
        +format_operand(instruction, output, operand)
        +format_all_operands(instruction, output)
        +operand_count(instruction)
        +options()
        +options_mut()
    }

    class FormatterOutput {
        +write(text, kind)
        +write_prefix(instruction, text, prefix)
        +write_mnemonic(instruction, text)
        +write_number(instruction, operand, instruction_operand, text, value, number_kind, kind)
        +write_decorator(instruction, operand, instruction_operand, text, decorator)
        +write_register(instruction, operand, instruction_operand, text, register)
        +write_symbol(instruction, operand, instruction_operand, address, symbol)
    }

    Formatter ..> FormatterOutput
```

The `Formatter` interface provides methods to:
- Format entire instructions (`format`)
- Format just mnemonics and prefixes (`format_mnemonic`)
- Format individual operands (`format_operand`)
- Format all operands (`format_all_operands`)
- Get the number of operands that will be formatted (`operand_count`)
- Access formatter options (`options`, `options_mut`)

Sources: [src/rust/iced-x86/src/formatter/mod.rs:367-634]()

The `FormatterOutput` interface is responsible for writing the formatted text with appropriate styling information. Implementations can use this information to apply syntax highlighting.

Sources: [src/rust/iced-x86/src/formatter/mod.rs:143-267]()

## Formatter Implementations

iced-x86 provides several formatter implementations, each targeting a specific assembly syntax:

### IntelFormatter

Formats instructions in Intel (XED) syntax, where:
- Operand order is destination, source (e.g., `mov eax, ebx`)
- Memory operands use square brackets (e.g., `[eax+ebx*4+10h]`)
- Hex numbers typically have an 'h' suffix (e.g., `10h`)

Sources: [src/csharp/Intel/Iced/Intel/IntelFormatter.cs:1-143]()

### MasmFormatter

Formats instructions in Microsoft Assembler (MASM) syntax, which is similar to Intel syntax but with some MASM-specific features:
- Data types specified with directives like `BYTE PTR`, `WORD PTR`, etc.
- Support for MASM-specific directives and pseudo-ops

Sources: [src/csharp/Intel/Iced/Intel/MasmFormatter.cs:1-150]()

### NasmFormatter

Formats instructions in Netwide Assembler (NASM) syntax, which is similar to Intel syntax but with some differences:
- Uses size specifiers like `byte`, `word`, etc. without the `PTR` keyword
- Different handling of some directives and pseudo-ops

Sources: [src/csharp/Intel/Iced/Intel/NasmFormatter.cs:1-185]()

### GasFormatter

Formats instructions in GNU Assembler (AT&T) syntax, which differs significantly from Intel syntax:
- Operand order is source, destination (e.g., `movl %ebx, %eax`)
- Register names are prefixed with `%` (unless configured otherwise)
- Immediate values are prefixed with `$`
- Memory operands use different notation (e.g., `10(%eax,%ebx,4)`)
- Instructions often have size suffixes (e.g., `movl` for 32-bit move)

Sources: [src/csharp/Intel/Iced/Intel/GasFormatter.cs:1-160]()

### FastFormatter

A simplified formatter with fewer options, designed for maximum performance when a fully customizable output isn't required.

Sources: [src/rust/iced-x86/src/formatter/mod.rs:48-49]()

## Formatter Options

The `FormatterOptions` class provides extensive customization options for controlling how instructions are formatted. Each formatter implementation has default options suitable for its syntax, but these can be customized.

```mermaid
classDiagram
    class FormatterOptions {
        +UppercasePrefixes: bool
        +UppercaseMnemonics: bool
        +UppercaseRegisters: bool
        +UppercaseKeywords: bool
        +UppercaseDecorators: bool
        +UppercaseAll: bool
        +FirstOperandCharIndex: int
        +TabSize: int
        +SpaceAfterOperandSeparator: bool
        +SpaceAfterMemoryBracket: bool
        +SpaceBetweenMemoryAddOperators: bool
        +SpaceBetweenMemoryMulOperators: bool
        +ScaleBeforeIndex: bool
        +AlwaysShowScale: bool
        +AlwaysShowSegmentRegister: bool
        +ShowZeroDisplacements: bool
        +HexPrefix: string
        +HexSuffix: string
        +NumberBase: NumberBase
        +SignedMemoryDisplacements: bool
        +RipRelativeAddresses: bool
        +ShowBranchSize: bool
        +UsePseudoOps: bool
        +ShowSymbolAddress: bool
        +with_gas(): FormatterOptions
        +with_intel(): FormatterOptions
        +with_masm(): FormatterOptions
        +with_nasm(): FormatterOptions
    }
```

Key categories of options include:

### Text Casing Options
- `UppercasePrefixes` - uppercase prefixes (e.g., `REP` vs. `rep`)
- `UppercaseMnemonics` - uppercase mnemonics (e.g., `MOV` vs. `mov`)
- `UppercaseRegisters` - uppercase registers (e.g., `EAX` vs. `eax`)
- `UppercaseKeywords` - uppercase keywords (e.g., `BYTE PTR` vs. `byte ptr`)
- `UppercaseAll` - uppercase everything except numbers

### Spacing and Layout
- `FirstOperandCharIndex` - column where first operand appears
- `TabSize` - tab size or 0 to use spaces
- `SpaceAfterOperandSeparator` - add space after commas
- `SpaceAfterMemoryBracket` - add space inside memory brackets
- `SpaceBetweenMemoryAddOperators` - add spaces around + and - in memory operands
- `SpaceBetweenMemoryMulOperators` - add spaces around * in memory operands

### Number Formatting
- `HexPrefix` / `HexSuffix` - prefix/suffix for hex numbers (e.g., "0x" or "h")
- `DecimalPrefix` / `DecimalSuffix` - prefix/suffix for decimal numbers
- `OctalPrefix` / `OctalSuffix` - prefix/suffix for octal numbers
- `BinaryPrefix` / `BinarySuffix` - prefix/suffix for binary numbers
- `DigitSeparator` - separator between digit groups (e.g., "_")
- `NumberBase` - default number base (hex, decimal, octal, binary)
- `LeadingZeros` - show leading zeros in numbers

### Memory Operand Options
- `ScaleBeforeIndex` - show scale before index register
- `AlwaysShowScale` - always show scale factor even if it's 1
- `AlwaysShowSegmentRegister` - always show segment register
- `ShowZeroDisplacements` - show zero displacements
- `SignedMemoryDisplacements` - show memory displacements as signed
- `RipRelativeAddresses` - use RIP-relative addressing

### Syntax-Specific Options
- `GasNakedRegisters` - GAS: don't prefix registers with %
- `GasShowMnemonicSizeSuffix` - GAS: show size suffix on mnemonics
- `MasmAddDsPrefix32` - MASM: add DS: prefix in 32-bit mode
- `NasmShowSignExtendedImmediateSize` - NASM: show sign-extended immediate size

Sources: [src/csharp/Intel/Iced/Intel/FormatterOptions.cs:12-481](), [src/rust/iced-x86/src/formatter/fmt_opts.rs:93-1100]()

## Formatting Process

The formatting process consists of three main steps:

```mermaid
sequenceDiagram
    participant C as Client Code
    participant F as Formatter
    participant O as FormatterOutput

    C->>F: format(instruction, output)
    activate F
    F->>F: format_mnemonic(instruction, output)
    F->>O: write_mnemonic(instruction, text)
    F->>F: format_all_operands(instruction, output)
    loop For each operand
        F->>F: format_operand(instruction, output, operand)
        F->>O: write_register/write_number/write_symbol
        alt If not last operand
            F->>F: format_operand_separator(instruction, output)
            F->>O: write(",", FormatterTextKind.Punctuation)
        end
    end
    deactivate F
```

1. **Format Mnemonic**: The instruction's mnemonic and any prefixes are formatted.
2. **Format Operands**: Each operand is formatted based on its type:
   - Registers are formatted as register names
   - Immediates are formatted as numbers
   - Memory operands are formatted with appropriate syntax
   - Branch targets may be formatted as symbols if a symbol resolver is provided
3. **Output Assembly Text**: The formatted text is written to the output with appropriate styling information.

Sources: [src/rust/iced-x86/src/formatter/mod.rs:290-365](), [src/rust/iced-x86/src/formatter/mod.rs:425-474]()

## Symbol Resolution

Formatters support symbol resolution through the `ISymbolResolver` interface. This allows replacing raw addresses with symbolic names, making the assembly code more readable.

```mermaid
classDiagram
    class ISymbolResolver {
        +TryGetSymbol(instruction, operand, instructionOperand, address, addressSize, symbol): bool
    }

    class Formatter {
        -symbolResolver: ISymbolResolver
    }

    Formatter --> ISymbolResolver
```

When a symbol resolver is provided, the formatter will call it to try to resolve addresses to symbols when formatting branch targets and memory operands.

## Using Formatters

Here's a typical pattern for using formatters:

1. Create a formatter with desired options
2. (Optional) Provide a symbol resolver
3. Create an output implementation
4. Decode instructions
5. Format each instruction using the formatter

Each formatter implementation has constructors that accept options and a symbol resolver:

- Default constructor uses standard options for the syntax
- Constructor with options allows customizing the formatting
- Constructor with symbol resolver enables resolving addresses to symbols

## Comparison of Syntax Styles

The following table shows how the same instruction would be formatted in different syntaxes:

| Instruction | Intel/XED | MASM | NASM | GAS (AT&T) |
|-------------|-----------|------|------|------------|
| 8B 4C 24 08 | mov ecx,[esp+8] | mov ecx,[esp+8] | mov ecx,[esp+8] | movl 8(%esp),%ecx |
| 8D 14 8D 00 00 00 00 | lea edx,[ecx*4] | lea edx,[ecx*4] | lea edx,[ecx*4] | leal (,%ecx,4),%edx |
| 80 05 12 34 56 78 FF | add byte ptr [12345678h],0FFh | add byte ptr [12345678h],0FFh | add byte [12345678h],0FFh | addb $0xFF,0x12345678 |
| FF 15 12 34 56 78 | call [12345678h] | call dword ptr [12345678h] | call [12345678h] | call *0x12345678 |

## Conclusion

The Formatters system in iced-x86 provides flexible and powerful capabilities for converting instructions to human-readable assembly code in various syntaxes. The extensive formatting options allow tailoring the output to match specific coding styles or assembly language requirements.

For information about decoding instructions, see [Decoder](#2.2). To learn about encoding instructions back to bytes, see [Encoder](#2.3) and [Block Encoder](#2.4).

---

# Page: Instruction Info

# Instruction Info

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_16.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_16.txt)
- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_32.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_32.txt)
- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_64.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_64.txt)
- [src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs](src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDef.cs](src/csharp/Intel/Generator/Tables/InstructionDef.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDefs.txt](src/csharp/Intel/Generator/Tables/InstructionDefs.txt)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs](src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InfoHandlerFlags.cs](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InfoHandlerFlags.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs)
- [src/rust/iced-x86/src/block_enc/enums.rs](src/rust/iced-x86/src/block_enc/enums.rs)
- [src/rust/iced-x86/src/code.rs](src/rust/iced-x86/src/code.rs)
- [src/rust/iced-x86/src/decoder.rs](src/rust/iced-x86/src/decoder.rs)
- [src/rust/iced-x86/src/encoder/enums.rs](src/rust/iced-x86/src/encoder/enums.rs)
- [src/rust/iced-x86/src/enums.rs](src/rust/iced-x86/src/enums.rs)
- [src/rust/iced-x86/src/formatter/enums.rs](src/rust/iced-x86/src/formatter/enums.rs)
- [src/rust/iced-x86/src/formatter/enums_shared.rs](src/rust/iced-x86/src/formatter/enums_shared.rs)
- [src/rust/iced-x86/src/info/enums.rs](src/rust/iced-x86/src/info/enums.rs)
- [src/rust/iced-x86/src/info/factory.rs](src/rust/iced-x86/src/info/factory.rs)
- [src/rust/iced-x86/src/info/info_table.rs](src/rust/iced-x86/src/info/info_table.rs)
- [src/rust/iced-x86/src/instruction.rs](src/rust/iced-x86/src/instruction.rs)
- [src/rust/iced-x86/src/memory_size.rs](src/rust/iced-x86/src/memory_size.rs)
- [src/rust/iced-x86/src/mnemonic.rs](src/rust/iced-x86/src/mnemonic.rs)
- [src/rust/iced-x86/src/register.rs](src/rust/iced-x86/src/register.rs)

</details>



The Instruction Info system provides detailed information about how x86 instructions access memory and registers. This component enables analysis of register usage, memory access patterns, and CPU flag effects for any instruction decoded by iced-x86. The system is primarily used for instruction analysis, code flow analysis, and optimization purposes.

For information about the basic Instruction structure itself, see [Instruction Structure](#2.1).

## Overview of the Instruction Info System

The Instruction Info system centers around two main components:

1. **InstructionInfo** - An object containing detailed information about an instruction's effects
2. **InstructionInfoFactory** - A factory class that creates instruction info objects efficiently

```mermaid
flowchart TD
    subgraph "InstructionInfo Creation Flow"
        Decoder["Decoder"] --> Instruction["Instruction"]
        Instruction --> Factory["InstructionInfoFactory"]
        Factory --> InfoObj["InstructionInfo"]
    end

    InfoObj --> A["UsedRegisters[]"]
    InfoObj --> B["UsedMemory[]"]
    InfoObj --> C["FlowControl info"]
    InfoObj --> D["CPU flags info"]
```

Sources: [src/rust/iced-x86/src/info/factory.rs:52-56]()

## The InstructionInfo Object

The `InstructionInfo` object provides a comprehensive view of how an instruction affects the state of the system, including:

- Which registers are read, written, or both
- Which memory locations are accessed and how
- Which CPU flags are read, written, or cleared
- Special information like stack access patterns

The object uses specialized collections to store information about registers and memory access:

```mermaid
classDiagram
    class InstructionInfo {
        usedRegisters: RegisterInfo[]
        usedMemory: MemoryInfo[]
        +UsedRegisters() RegisterInfoIter
        +UsedMemory() MemoryInfoIter
        +FlowControl() FlowControl
        +FlagsRead() CpuidFeature
        +FlagsWritten() CpuidFeature
        +FlagsCleared() CpuidFeature
        +FlagsUndefined() CpuidFeature
        +StackInfo() StackInfo
    }
    
    class RegisterInfo {
        register: Register
        access: OpAccess
    }
    
    class MemoryInfo {
        address: MemoryAddress
        access: OpAccess
        size: usize
        sizeInfo: MemorySizeInfo
    }
    
    InstructionInfo --> RegisterInfo: contains
    InstructionInfo --> MemoryInfo: contains
```

Sources: [src/rust/iced-x86/src/info/factory.rs:52-56](), [src/rust/iced-x86/src/info/enums.rs]()

## Register and Memory Access Types

The system uses the `OpAccess` enum to describe how registers and memory are accessed:

| Access Type | Description |
|-------------|-------------|
| `Read` | The operand is read |
| `Write` | The operand is written |
| `ReadWrite` | The operand is both read and written |
| `CondRead` | The operand is conditionally read |
| `CondWrite` | The operand is conditionally written |
| `NoMemAccess` | No memory access (special case) |

Sources: [src/rust/iced-x86/src/info/enums.rs]()

## Creating and Using InstructionInfoFactory

The `InstructionInfoFactory` is designed to efficiently create `InstructionInfo` objects. It maintains internal data structures to avoid allocations during analysis.

```mermaid
sequenceDiagram
    participant Client
    participant Factory as InstructionInfoFactory
    participant Tables as "Static Info Tables"
    participant InfoObj as InstructionInfo
    
    Client->>Factory: new()
    Client->>Factory: info(instruction)
    Factory->>Tables: Look up instruction code
    Tables-->>Factory: Return encoded instruction info
    Factory->>InfoObj: Decode and populate
    Factory-->>Client: Return InstructionInfo
```

Basic usage example:

```rust
// Create a factory that can be reused for multiple instructions
let mut factory = InstructionInfoFactory::new();

// Get info about an instruction
let info = factory.info(&instruction);

// Analyze register usage
for reg_info in info.used_registers() {
    // Process register access info
}

// Analyze memory usage
for mem_info in info.used_memory() {
    // Process memory access info
}
```

Sources: [src/rust/iced-x86/src/info/factory.rs:54-91]()

## Configuration Options

The `InstructionInfoOptions` provides ways to customize what information is included:

| Option | Description |
|--------|-------------|
| `NONE` | Include all information (default) |
| `NO_MEMORY_USAGE` | Don't include memory usage information |
| `NO_REGISTER_USAGE` | Don't include register usage information |

```rust
// Only get register usage, exclude memory usage info
let info = factory.info_options(&instruction, InstructionInfoOptions::NO_MEMORY_USAGE);
```

Sources: [src/rust/iced-x86/src/info/factory.rs:22-41]()

## Implementation Details

The instruction info system relies on pre-generated lookup tables to efficiently determine instruction properties. These tables are created during the build process, based on instruction definitions in the project.

```mermaid
flowchart TD
    A["InstructionDefs.txt"] --> B["Generator"]
    B --> C["info_table.rs"]
    
    D["Instruction"] --> E["InstructionInfoFactory"]
    C --> E
    E --> F["InstructionInfo"]
    
    subgraph "Build Time"
        A
        B
        C
    end
    
    subgraph "Runtime"
        D
        E
        F
    end
```

Key implementation files:

1. **Table Generation**: The tables are generated from instruction definitions
2. **Table Structure**: Encoded information about each instruction's properties
3. **Decoding Logic**: Logic to decode the table entries into `InstructionInfo` objects

Sources: [src/csharp/Intel/Generator/Tables/InstructionDefs.txt](), [src/rust/iced-x86/src/info/info_table.rs]()

## Register-Specific Information

For each register accessed by an instruction, the system provides detailed information:

```mermaid
classDiagram
    class RegisterInfo {
        +register: Register
        +access: OpAccess
    }
    
    class Register {
        None
        AL, AH, AX, EAX, RAX
        ...
        ZMM0-ZMM31
        ...
    }
    
    class OpAccess {
        +Read
        +Write
        +ReadWrite
        +CondRead
        +CondWrite
        +NoMemAccess
    }
    
    RegisterInfo --> Register: uses
    RegisterInfo --> OpAccess: uses
```

The system is capable of tracking register usage across different register sizes. For example, it understands that writing to `EAX` affects `AX` and `AL`.

Sources: [src/rust/iced-x86/src/register.rs:15-42](), [src/rust/iced-x86/src/info/enums.rs]()

## Memory Access Information

For memory operands, the system provides information about:

1. The memory address being accessed (base register, index register, scale, etc.)
2. How the memory is accessed (read, write, etc.)
3. The size of the memory access
4. Additional information like element size for vector operations

```mermaid
classDiagram
    class MemoryInfo {
        +address: MemoryAddress
        +access: OpAccess
        +size: usize
        +sizeInfo: MemorySizeInfo
    }
    
    class MemorySizeInfo {
        +size: usize
        +elementSize: usize
        +memorySize: MemorySize
        +elementType: MemorySize
        +isSigned: bool
        +isBroadcast: bool
    }
    
    MemoryInfo --> MemorySizeInfo: uses
```

The memory information allows for detailed analysis of how instructions affect memory, including advanced vector instructions with complex memory access patterns.

Sources: [src/rust/iced-x86/src/memory_size.rs:17-31]()

## CPU Flags Information

The instruction info system also tracks how instructions affect CPU flags (EFLAGS/RFLAGS):

1. Which flags are read
2. Which flags are written (modified)
3. Which flags are cleared (set to 0)
4. Which flags have undefined values after execution

This information is particularly useful for analyzing code flow and optimizing code sequences.

Sources: [src/rust/iced-x86/src/info/enums.rs]()

## Integration with the Decoder

The instruction info system is typically used in conjunction with the decoder:

```mermaid
flowchart LR
    A["Byte Stream"] --> B["Decoder"]
    B --> C["Instruction"]
    C --> D["InstructionInfoFactory"]
    D --> E["InstructionInfo"]
    
    E --> F["Register Analysis"]
    E --> G["Memory Analysis"]
    E --> H["Flag Analysis"]
```

Sources: [src/rust/iced-x86/src/decoder.rs](), [src/rust/iced-x86/src/info/factory.rs]()

## Sample Use Cases

The instruction info system enables several important use cases:

1. **Register Tracking**: Determine which registers are modified by a sequence of instructions
2. **Memory Access Analysis**: Find all memory locations accessed by an instruction or instruction sequence
3. **Code Flow Analysis**: Understand how CPU flags affect conditional branches
4. **Optimization**: Identify opportunities for instruction reordering or elimination
5. **Security Analysis**: Detect instructions that might cause security issues or side effects

## Multi-Language Support

The instruction info system is implemented in both Rust and C#, with identical behavior across languages:

```mermaid
flowchart TD
    A["InstructionDefs.txt"] --> B["Generator"]
    
    B --> C["Rust Implementation"]
    B --> D["C# Implementation"] 
    B --> E["Other Languages"]
    
    C -.-> F["Rust API"]
    D -.-> G["C# API"]
    E -.-> H["Other APIs"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
```

Sources: [src/rust/iced-x86/src/info/factory.rs](), [src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs]()

## Conclusion

The Instruction Info system provides a powerful way to analyze x86 instructions, gaining deep insight into how they interact with registers, memory, and CPU flags. By using the `InstructionInfoFactory` and analyzing the resulting `InstructionInfo` objects, developers can build sophisticated tools for code analysis, optimization, and security review.

---

# Page: Language Implementations

# Language Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [build/build-dotnet](build/build-dotnet)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/build-rust](build/build-rust)
- [build/ci-install-rust.sh](build/ci-install-rust.sh)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/npm-fix-json.py](build/npm-fix-json.py)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/Directory.Build.props](src/csharp/Directory.Build.props)
- [src/csharp/Iced.snk](src/csharp/Iced.snk)
- [src/csharp/Intel/Generator/Formatters/FormatterConstants.cs](src/csharp/Intel/Generator/Formatters/FormatterConstants.cs)
- [src/csharp/Intel/Generator/Generator.csproj](src/csharp/Intel/Generator/Generator.csproj)
- [src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj](src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj)
- [src/csharp/Intel/Iced.sln](src/csharp/Intel/Iced.sln)
- [src/csharp/Intel/Iced/Iced.csproj](src/csharp/Intel/Iced/Iced.csproj)
- [src/csharp/Intel/Iced/Intel/FormatterConstants.cs](src/csharp/Intel/Iced/Intel/FormatterConstants.cs)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj)
- [src/csharp/Intel/README.md](src/csharp/Intel/README.md)
- [src/java/iced-x86/README.md](src/java/iced-x86/README.md)
- [src/java/iced-x86/pom.xml](src/java/iced-x86/pom.xml)
- [src/rust/iced-x86-fzgt/Cargo.toml](src/rust/iced-x86-fzgt/Cargo.toml)
- [src/rust/iced-x86-js/Cargo.toml](src/rust/iced-x86-js/Cargo.toml)
- [src/rust/iced-x86-js/README.md](src/rust/iced-x86-js/README.md)
- [src/rust/iced-x86-lua/Cargo.toml](src/rust/iced-x86-lua/Cargo.toml)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/Cargo.toml](src/rust/iced-x86-py/Cargo.toml)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/docs/conf.py](src/rust/iced-x86-py/docs/conf.py)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/setup.py](src/rust/iced-x86-py/setup.py)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/Cargo.toml](src/rust/iced-x86/Cargo.toml)
- [src/rust/iced-x86/README.md](src/rust/iced-x86/README.md)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)
- [src/rust/iced-x86/src/lib.rs](src/rust/iced-x86/src/lib.rs)
- [src/rust/loona/Cargo.toml](src/rust/loona/Cargo.toml)

</details>



This page provides a comprehensive overview of the different programming language implementations available in the iced-x86 library. Iced-x86 is unique among disassembler/assembler libraries in that it offers native implementations in multiple languages and bindings to others, providing consistent functionality across various programming ecosystems.

## Multi-Language Architecture

Iced-x86 is available in multiple programming languages, with two independent core implementations (Rust and C#) and several language bindings. The following diagram illustrates the relationship between these implementations:

```mermaid
graph TD
    subgraph "Core Implementations"
        RustCore["Rust Implementation"]
        CSharpCore["C# Implementation"]
    end
    
    subgraph "Language Bindings"
        JSBindings["JavaScript/WebAssembly Bindings"]
        PythonBindings["Python Bindings"]
        LuaBindings["Lua Bindings"]
    end
    
    subgraph "Ports"
        JavaPort["Java Port"]
    end
    
    subgraph "Binding Technologies"
        wasmBindgen["wasm-bindgen"]
        PyO3["PyO3"]
        Loona["Loona"]
    end
    
    subgraph "Code Generation"
        Generator["C# Generator"]
    end
    
    RustCore -- "binds to" --> JSBindings
    RustCore -- "binds to" --> PythonBindings
    RustCore -- "binds to" --> LuaBindings
    
    wasmBindgen -- "enables" --> JSBindings
    PyO3 -- "enables" --> PythonBindings
    Loona -- "enables" --> LuaBindings
    
    CSharpCore -- "ported to" --> JavaPort
    
    Generator -- "generates code for" --> RustCore
    Generator -- "generates code for" --> CSharpCore
    Generator -- "generates code for" --> JavaPort
    Generator -- "generates code for" --> JSBindings
    Generator -- "generates code for" --> PythonBindings
    Generator -- "generates code for" --> LuaBindings
```

This architecture ensures that all language implementations provide consistent functionality while allowing each to leverage language-specific features and idioms.

Sources: [README.md:9-10](), [.github/workflows/build.yml](), [.github/workflows/release.yml](), [src/csharp/Intel/Generator/Generator.csproj]()

## Supported Languages and Versions

The following table summarizes the languages supported by iced-x86 and their minimum version requirements:

| Language | Type | Minimum Version | Package Repository |
|----------|------|----------------|-------------------|
| Rust | Core | 1.63.0 | crates.io |
| C# | Core | .NET Standard 2.0/.NET Framework 4.5 | NuGet |
| Java | Port | Java 8 | Maven Central |
| JavaScript | Binding | N/A (WebAssembly) | npm |
| Python | Binding | Python 3.8 | PyPI |
| Lua | Binding | Lua 5.1/5.2/5.3/5.4 | N/A |

Sources: [src/rust/iced-x86/Cargo.toml:13-15](), [src/csharp/Intel/Iced/Iced.csproj:4](), [src/java/iced-x86/pom.xml:75-76](), [src/rust/iced-x86-py/setup.py:36](), [src/rust/iced-x86-lua/Cargo.toml:14-21]()

## Core Implementation: Rust

The Rust implementation provides a comprehensive feature set that can be selectively enabled through feature flags. It's available as a crate on crates.io.

### Feature Flags

The Rust implementation uses feature flags to allow users to include only the functionality they need, reducing binary size:

```mermaid
graph TD
    subgraph "Rust Feature Flags"
        Base["std/no_std"]
        Processor["decoder/encoder"]
        Advanced["block_encoder/op_code_info"]
        Info["instr_info"]
        Formatters["gas/intel/masm/nasm/fast_fmt"]
        Optional["code_asm/serde/mvex"]
    end
    
    Base --> Processor
    Processor --> Advanced
    Processor --> Info
    Processor --> Formatters
    Base --> Optional
```

Key feature flags include:
- `decoder`: Enables instruction decoding
- `encoder`: Enables instruction encoding
- `block_encoder`: Enables the block encoder for handling multiple instructions
- `instr_info`: Enables instruction information retrieval
- Formatters: `gas`, `intel`, `masm`, `nasm`, `fast_fmt`
- `std`/`no_std`: Control standard library usage
- `code_asm`: Enables the code assembler API
- `mvex`: Enables Knights Corner MVEX instructions

Sources: [src/rust/iced-x86/Cargo.toml:18-41](), [src/rust/iced-x86/README.md:42-62](), [src/rust/iced-x86/src/lib.rs:80-88]()

### Usage Example

```rust
// Import the core components
use iced_x86::{Decoder, DecoderOptions, Formatter, NasmFormatter};

// Create a decoder for 64-bit code
let code_bytes = [...];
let decoder = Decoder::with_ip(64, code_bytes, 0x1000, DecoderOptions::NONE);

// Decode and format instructions
let formatter = NasmFormatter::new();
for instruction in decoder {
    let formatted = formatter.format(&instruction);
    println!("{:016X} {}", instruction.ip(), formatted);
}
```

Sources: [src/rust/iced-x86/README.md:81-175]()

## Core Implementation: C#

The C# implementation is the original implementation of iced-x86 and is available as a NuGet package. It provides the same functionality as the Rust implementation with a C#-idiomatic API.

### Supported Frameworks

- .NET Standard 2.0/2.1
- .NET Framework 4.5+

### Core Components

```mermaid
graph TD
    subgraph "C# Core Components"
        Decoder["Decoder"]
        Instruction["Instruction"]
        Formatter["Formatter"]
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
        InstructionInfo["InstructionInfo"]
        Assembler["Assembler"]
    end
    
    Decoder --> Instruction
    Instruction --> Formatter
    Instruction --> InstructionInfo
    Instruction --> Encoder
    Encoder --> BlockEncoder
    Assembler --> Instruction
```

Sources: [src/csharp/Intel/Iced/Iced.csproj](), [src/csharp/Intel/README.md:19-68]()

## Java Implementation

The Java implementation is a port of the C# codebase, providing the same functionality with a Java-idiomatic API. It's available on Maven Central.

### Maven Configuration

```xml
<dependency>
    <groupId>io.github.icedland.iced</groupId>
    <artifactId>iced-x86</artifactId>
    <version>1.21.0</version>
</dependency>
```

### Core Components

The Java implementation mirrors the C# structure, with classes like `Decoder`, `Instruction`, `Formatter`, and `Encoder`.

Sources: [src/java/iced-x86/pom.xml:1-40](), [src/java/iced-x86/README.md:1-15]()

## Rust-based Language Bindings

Three additional language implementations are provided as bindings to the Rust core library.

### JavaScript/WebAssembly Bindings

The JavaScript bindings use WebAssembly to make the Rust implementation available in JavaScript environments.

```mermaid
graph TD
    subgraph "JavaScript/WebAssembly Binding"
        RustCore["Rust Core"]
        WasmBindgen["wasm-bindgen"]
        JsApi["JavaScript API"]
        WasmModule["WebAssembly Module"]
    end
    
    RustCore --> WasmBindgen
    WasmBindgen --> WasmModule
    WasmModule --> JsApi
```

#### Features and Usage

- Available on npm as the `iced-x86` package
- Customizable feature set to reduce WASM file size
- Supports all major browsers and Node.js

```javascript
const { Decoder, DecoderOptions, Formatter, FormatterSyntax } = require("iced-x86");

// Create a decoder for 64-bit code
const decoder = new Decoder(64, codeBytes, DecoderOptions.None);
decoder.ip = 0x1000;

// Create a formatter
const formatter = new Formatter(FormatterSyntax.Nasm);

// Format instructions
for (const instruction of decoder.decodeAll()) {
    console.log(formatter.format(instruction));
    instruction.free(); // Free WASM memory
}
formatter.free(); // Free WASM memory
decoder.free(); // Free WASM memory
```

Sources: [src/rust/iced-x86-js/Cargo.toml:1-40](), [src/rust/iced-x86-js/README.md:1-80]()

### Python Bindings

The Python bindings use PyO3 to expose the Rust implementation to Python.

```mermaid
graph TD
    subgraph "Python Binding"
        RustCore["Rust Core"]
        PyO3["PyO3"]
        PythonModule["_iced_x86_py"]
        PythonApi["Python API"]
    end
    
    RustCore --> PyO3
    PyO3 --> PythonModule
    PythonModule --> PythonApi
```

#### Features and Usage

- Available on PyPI as the `iced-x86` package
- Supports Python 3.8+ (CPython and PyPy)
- Provides a Pythonic API

```python
from iced_x86 import *

# Create a decoder for 64-bit code
decoder = Decoder(64, code_bytes, ip=0x1000)

# Create a formatter
formatter = Formatter(FormatterSyntax.NASM)

# Format instructions
for instruction in decoder:
    print(f"{instruction.ip:016X} {formatter.format(instruction)}")
```

Sources: [src/rust/iced-x86-py/Cargo.toml:1-30](), [src/rust/iced-x86-py/README.md:1-60](), [src/rust/iced-x86-py/setup.py:26-62]()

### Lua Bindings

The Lua bindings use the Loona library to expose the Rust implementation to Lua.

```mermaid
graph TD
    subgraph "Lua Binding"
        RustCore["Rust Core"]
        LoonaLib["Loona"]
        LuaModule["iced_x86"]
    end
    
    RustCore --> LoonaLib
    LoonaLib --> LuaModule
```

#### Features and Support

- Supports Lua 5.1, 5.2, 5.3, and 5.4
- Provides similar API to other language implementations

Sources: [src/rust/iced-x86-lua/Cargo.toml:1-52]()

## Code Generation

To ensure consistency across language implementations, iced-x86 uses a central code generator written in C#. This generator creates instruction definitions, enums, and other core components for all language implementations.

```mermaid
graph TD
    subgraph "Code Generation System"
        Generator["C# Generator"]
        Definitions["Instruction Definitions"]
        
        RustOutput["Rust Files"]
        CSharpOutput["C# Files"]
        JavaOutput["Java Files"]
        JSOutput["JS Type Definitions"]
        PythonOutput["Python Module Files"]
        LuaOutput["Lua Module Files"]
    end
    
    Generator -- "reads" --> Definitions
    Generator -- "generates" --> RustOutput
    Generator -- "generates" --> CSharpOutput
    Generator -- "generates" --> JavaOutput
    Generator -- "generates" --> JSOutput
    Generator -- "generates" --> PythonOutput
    Generator -- "generates" --> LuaOutput
```

The generator produces code for:
- Instruction definitions and information tables
- Enum definitions (Register, Code, OpKind, etc.)
- Formatter tables (mnemonic strings, etc.)

This approach ensures that all implementations handle instructions identically, preventing inconsistencies between languages.

Sources: [build/build-rust:39-44](), [src/csharp/Intel/Generator/Generator.csproj]()

## Build and Release Process

The iced-x86 project uses GitHub Actions for CI/CD, with separate workflows for building and releasing each language implementation.

### Build Workflow

```mermaid
graph TD
    subgraph "GitHub CI Build Workflow"
        Trigger["Push to master/PR"]
        Build["build.yml"]
        
        BuildRust["Build Rust"]
        BuildCSharp["Build C#"]
        BuildJava["Build Java"]
        BuildJS["Build JS/WASM"]
        BuildPython["Build Python"]
        BuildLua["Build Lua"]
        
        Test["Run tests"]
    end
    
    Trigger --> Build
    Build --> BuildRust & BuildCSharp & BuildJava & BuildJS & BuildPython & BuildLua
    BuildRust & BuildCSharp & BuildJava & BuildJS & BuildPython & BuildLua --> Test
```

### Release Workflow

```mermaid
graph TD
    subgraph "GitHub Release Workflow"
        Release["Create GitHub Release"]
        Workflow["release.yml"]
        
        Build["Build all platforms"]
        Package["Create packages"]
        Publish["Publish packages"]
        
        CratesIO["crates.io"]
        NuGet["NuGet"]
        Maven["Maven Central"]
        PyPI["PyPI"]
        NPM["npm"]
    end
    
    Release --> Workflow
    Workflow --> Build
    Build --> Package
    Package --> Publish
    Publish --> CratesIO & NuGet & Maven & PyPI & NPM
```

The release workflow:
1. Builds all language implementations on Windows, macOS, and Linux
2. Creates packages for each implementation
3. Publishes the packages to their respective package repositories

Sources: [.github/workflows/build.yml:1-266](), [.github/workflows/release.yml:1-688]()

## Cross-Language Consistency and Shared Design

Despite the multiple implementations, iced-x86 maintains consistency across languages through:

1. **Shared code generation** - Core definitions are generated from a single source
2. **Common test suites** - All implementations are tested against the same test cases
3. **Consistent API design** - Similar API patterns are used across languages
4. **Coordinated versioning** - All implementations use the same version number

This approach allows users to choose their preferred language while ensuring the same behavior and capabilities across all implementations.

Sources: [build/build-rust:39-44](), [src/csharp/Directory.Build.props:3-7](), [src/rust/iced-x86/Cargo.toml:3](), [src/java/iced-x86/pom.xml:9](), [src/rust/iced-x86-py/setup.py:27]()

---

# Page: C# Implementation

# C# Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [build/build-dotnet](build/build-dotnet)
- [src/csharp/.gitignore](src/csharp/.gitignore)
- [src/csharp/Iced.snk](src/csharp/Iced.snk)
- [src/csharp/Intel/Generator/Formatters/FormatterConstants.cs](src/csharp/Intel/Generator/Formatters/FormatterConstants.cs)
- [src/csharp/Intel/Generator/Generator.csproj](src/csharp/Intel/Generator/Generator.csproj)
- [src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj](src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj)
- [src/csharp/Intel/Iced.sln](src/csharp/Intel/Iced.sln)
- [src/csharp/Intel/Iced/Iced.csproj](src/csharp/Intel/Iced/Iced.csproj)
- [src/csharp/Intel/Iced/Intel/FormatterConstants.cs](src/csharp/Intel/Iced/Intel/FormatterConstants.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj)
- [src/csharp/Intel/README.md](src/csharp/Intel/README.md)
- [src/java/iced-x86/README.md](src/java/iced-x86/README.md)
- [src/java/iced-x86/pom.xml](src/java/iced-x86/pom.xml)

</details>



This document provides a detailed technical overview of the C# implementation of the iced-x86 library. The C# implementation is a complete, high-performance x86/x64 instruction decoder, encoder, formatter, and assembler written entirely in C#. For information about other language implementations, see [Language Support](#1.3) and their respective documentation ([Rust Implementation](#3.2), [JavaScript Bindings](#3.3), [Python Bindings](#3.4), [Lua Bindings](#3.5), and [Java Implementation](#3.6)).

## Architecture Overview

The C# implementation follows the core architecture pattern of the iced-x86 project with all key components implemented as 100% native C# code. It provides a complete feature set while being optimized for the .NET platform.

**Diagram: C# Implementation Architecture**
```mermaid
graph TD
    subgraph "Core Components"
        Instruction["Instruction"]
        Decoder["Decoder"]
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
        Formatters["Formatters"]
        InstructionInfo["InstructionInfo"]
        CodeAssembler["CodeAssembler"]
    end
    
    subgraph "Supporting Components"
        CodeReaders["CodeReaders"]
        CodeWriters["CodeWriters"]
        RegisterInfo["Register Information"]
        EnumHelpers["Enum Helpers"]
    end
    
    subgraph "Formatters"
        Formatters --> MasmFmt["MasmFormatter"]
        Formatters --> NasmFmt["NasmFormatter"]
        Formatters --> GasFmt["GasFormatter"]
        Formatters --> IntelFmt["IntelFormatter"]
        Formatters --> FastFmt["FastFormatter"]
    end
    
    Decoder --> Instruction
    Instruction --> Encoder
    Instruction --> BlockEncoder
    Instruction --> Formatters
    Instruction --> InstructionInfo
    
    CodeReaders --> Decoder
    CodeWriters --> Encoder
    CodeWriters --> BlockEncoder
    
    Instruction --- RegisterInfo
    Instruction --- EnumHelpers
    
    CodeAssembler --> Instruction
    CodeAssembler --> BlockEncoder
```

Sources: [src/csharp/Intel/README.md:19-31](), [src/csharp/Intel/Iced/Iced.csproj:4-21]()

## Framework Support and Capabilities

The C# implementation is designed to work across multiple .NET platforms and versions, providing flexibility for different deployment scenarios.

| Target Framework | Description |
|-----------------|-------------|
| .NET Standard 2.0 | Broad compatibility with .NET Core, .NET Framework, Xamarin, etc. |
| .NET Standard 2.1 | Enhanced performance with newer APIs |
| .NET Framework 4.5+ | Support for older .NET Framework applications |

**Key Features:**
- 100% managed C# code (no native dependencies)
- High performance: decodes >130 MB/s
- Memory efficient: only 40 bytes per decoded instruction with no heap allocations
- Comprehensive instruction set support (Intel and AMD)
- Multiple assembly syntax formatters (MASM, NASM, Gas/AT&T, Intel/XED)

Sources: [src/csharp/Intel/Iced/Iced.csproj:4-41](), [src/csharp/Intel/README.md:5-17]()

## Project Structure

The C# implementation is organized into several projects within the solution:

**Diagram: C# Solution Structure**
```mermaid
graph LR
    subgraph "Main Library"
        Iced["Iced
        Core Library"]
    end
    
    subgraph "Supporting Projects"
        Generator["Generator
        (Code Generation)"]
        UnitTests["Iced.UnitTests
        (Test Suite)"]
        IcedFuzzer["IcedFuzzer
        (Fuzzing Tests)"]
        IcedFuzzerCore["IcedFuzzer.Core
        (Fuzzing Utilities)"]
    end
    
    Generator -->|"generates code for"| Iced
    Iced -->|"tested by"| UnitTests
    Iced -->|"fuzzed by"| IcedFuzzer
    IcedFuzzerCore -->|"supports"| IcedFuzzer
```

Sources: [src/csharp/Intel/Iced.sln:5-66](), [src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj:1-16](), [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj:1-14]()

## Namespaces and Key Classes

The C# implementation is organized under the `Iced.Intel` namespace, which contains all the core functionality of the library.

**Primary Namespaces:**
- `Iced.Intel` - Core types and interfaces
- `Iced.Intel.FormatterInternal` - Internal formatter implementation
- `Iced.Intel.DecoderInternal` - Internal decoder implementation
- `Iced.Intel.EncoderInternal` - Internal encoder implementation

**Key Classes by Component:**

1. **Instruction Processing**
   - `Instruction` - Central struct representing an x86 instruction
   - `Decoder` - Decodes bytes into instructions
   - `Encoder` - Encodes instructions to bytes
   - `BlockEncoder` - Advanced encoding capabilities
   - `InstructionInfo` - Provides detailed instruction metadata
   
2. **Formatting**
   - `Formatter` - Base abstract class for all formatters
   - `MasmFormatter`, `NasmFormatter`, `GasFormatter`, `IntelFormatter` - Syntax-specific formatters
   - `FastFormatter` - High-performance formatter (less feature-rich)
   - `FormatterOptions` - Configuration options for formatters
   - `StringOutput` - Common output implementation

3. **Assembling**
   - `Assembler` - Creates instructions from mnemonic specifications
   - `Label` - Represents a code location for the assembler
   - `AssemblerRegisters` - Provides register references

4. **Utilities**
   - `CodeReader` - Abstract class for reading instruction bytes
   - `ByteArrayCodeReader` - Reads from byte arrays
   - `StreamCodeReader` - Reads from streams
   - `CodeWriter` - Abstract class for writing encoded bytes
   - `StreamCodeWriter` - Writes to streams

Sources: [src/csharp/Intel/README.md:19-69]()

## Build System and NuGet Package

The C# implementation is built using the .NET SDK build system and packaged as a NuGet package for easy distribution and consumption.

**Diagram: Build and Packaging Process**
```mermaid
flowchart TD
    subgraph "Build Process"
        Source["Source Code"]
        Generator["Code Generator"]
        Compilation["Compilation"]
        Tests["Unit Tests"]
        Package["NuGet Package"]
    end
    
    Source --> Generator
    Generator -->|"generates code"| Source
    Source --> Compilation
    Compilation --> Tests
    Compilation -->|"if tests pass"| Package
    
    subgraph "Conditional Features"
        FeatureFlags["Feature Flags"]
        Decoder["DECODER"]
        MVEX["MVEX"]
        Encoder["ENCODER"]
        BlockEncoder["BLOCK_ENCODER"]
        CodeAssembler["CODE_ASSEMBLER"]
        InstrInfo["INSTR_INFO"]
        Formatters["Formatters (GAS/INTEL/MASM/NASM)"]
    end
    
    FeatureFlags --> Decoder & MVEX & Encoder & BlockEncoder & CodeAssembler & InstrInfo & Formatters
    FeatureFlags -->|"controls"| Compilation
```

The build system supports building with different feature flags, allowing for customization of the included functionality. This can optimize binary size by excluding features that aren't needed.

Sources: [build/build-dotnet:42-131](), [src/csharp/Intel/Iced/Iced.csproj:1-62]()

### NuGet Package Details

The C# implementation is published as the NuGet package "Iced" with the following characteristics:

- **Package ID**: `Iced`
- **Targets**: .NET Standard 2.0, .NET Standard 2.1, .NET Framework 4.5
- **Features**:
  - Full API documentation via XML docs
  - Strong-named assembly
  - SourceLink support for debugging into source code
  - Symbol package (snupkg) for enhanced debugging
  - No external dependencies

Sources: [src/csharp/Intel/Iced/Iced.csproj:3-60]()

## Core Components Implementation

### Instruction Structure

The `Instruction` struct is the central data structure in the C# implementation, representing a single x86/x64 instruction. It's designed to be compact (40 bytes) and contain all necessary information about an instruction.

**Key Features of the `Instruction` Struct:**
- Contains opcode, operands, prefixes, and other instruction data
- Provides methods to access and manipulate instruction properties
- Implements value semantics for efficient handling
- Can be created via the `Decoder` or manually via `Instruction.Create()` methods
- Contains methods for analyzing properties such as flow control information

### Decoder Implementation

The Decoder component translates byte sequences into `Instruction` objects:

**Diagram: Decoder Architecture**
```mermaid
flowchart TD
    subgraph "Decoder Components"
        DecoderClass["Decoder Class"]
        CodeReader["CodeReader"]
        OpCodeHandlers["OpCode Handlers"]
        InstructionCreation["Instruction Creation"]
    end
    
    Input["Input Bytes"] -->|"read by"| CodeReader
    CodeReader -->|"feeds"| DecoderClass
    DecoderClass -->|"uses"| OpCodeHandlers
    OpCodeHandlers -->|"creates"| InstructionCreation
    InstructionCreation -->|"returns"| Instruction["Instruction Object"]
    
    subgraph "Configuration"
        Bitness["Bitness (16/32/64)"]
        DecoderOptions["Decoder Options"]
    end
    
    Bitness -->|"configures"| DecoderClass
    DecoderOptions -->|"configures"| DecoderClass
```

The C# Decoder implementation achieves high performance through optimized code paths and minimal allocations. It supports all x86 and x64 instructions, including the latest instruction set extensions.

### Formatter Implementation

The C# implementation provides multiple formatters for different assembly syntax styles:

**Formatter Class Hierarchy:**
```mermaid
classDiagram
    Formatter <|-- MasmFormatter
    Formatter <|-- NasmFormatter
    Formatter <|-- GasFormatter
    Formatter <|-- IntelFormatter
    Formatter <|-- FastFormatter
    
    class Formatter {
        +Format(Instruction, FormatterOutput)
        #FormatMnemonic(...)
        #FormatOperand(...)
        #FormatPrefix(...)
    }
    
    class MasmFormatter {
        -FormatOperandMasm(...)
        -FormatMemoryOperandMasm(...)
    }
    
    class NasmFormatter {
        -FormatOperandNasm(...)
        -FormatMemoryOperandNasm(...)
    }
    
    class GasFormatter {
        -FormatOperandGas(...)
        -FormatMemoryOperandGas(...)
    }
    
    class IntelFormatter {
        -FormatOperandIntel(...)
        -FormatMemoryOperandIntel(...)
    }
    
    class FastFormatter {
        -OptimizedFormatters()
    }
```

The formatters provide extensive customization through the `FormatterOptions` class, allowing control over various aspects of the formatted output such as digit separators, mnemonic padding, and operand spacing.

Sources: [src/csharp/Intel/README.md:34-46]()

### Encoder and Block Encoder

The Encoder converts `Instruction` objects back to bytes. The BlockEncoder extends this functionality to handle multiple instructions and can perform address-sensitive operations like fixing branch displacements.

**Diagram: Encoder and Block Encoder**
```mermaid
flowchart TD
    subgraph "Encoder Components"
        EncoderClass["Encoder"]
        BlockEncoderClass["BlockEncoder"]
        OpCodeHandlersEnc["OpCode Handlers"]
        CodeWriter["CodeWriter"]
    end
    
    Instruction["Instruction Object"] -->|"encoded by"| EncoderClass
    Instructions["Multiple Instructions"] -->|"encoded by"| BlockEncoderClass
    EncoderClass -->|"uses"| OpCodeHandlersEnc
    BlockEncoderClass -->|"uses"| EncoderClass
    EncoderClass -->|"writes to"| CodeWriter
    BlockEncoderClass -->|"writes to"| CodeWriter
    CodeWriter -->|"produces"| OutputBytes["Output Bytes"]
    
    subgraph "Block Encoder Features"
        BranchFixing["Branch Fixing"]
        RipRelativeFixing["RIP-Relative Fixing"]
        CodeAlignment["Code Alignment"]
    end
    
    BlockEncoderClass --- BranchFixing
    BlockEncoderClass --- RipRelativeFixing
    BlockEncoderClass --- CodeAlignment
```

The BlockEncoder is particularly useful for scenarios like code relocation or JIT compilation, where code might need to be moved around in memory.

Sources: [src/csharp/Intel/README.md:53-60]()

### Assembler Implementation

The C# implementation includes a complete assembler API that allows programmatic creation of instructions:

**Diagram: Assembler Architecture**
```mermaid
flowchart TD
    subgraph "Assembler Components"
        AssemblerClass["Assembler"]
        LabelClass["Label"]
        AssemblerRegisters["AssemblerRegisters"]
        LabelManager["Label Manager"]
    end
    
    AssemblerAPI["Assembler API Calls"] -->|"constructs"| AssemblerClass
    AssemblerClass -->|"manages"| LabelManager
    AssemblerClass -->|"creates"| Instructions["Instruction Objects"]
    LabelClass -->|"used by"| AssemblerClass
    AssemblerRegisters -->|"provides registers to"| AssemblerClass
    Instructions -->|"passed to"| BlockEncoder["Block Encoder"]
    BlockEncoder -->|"produces"| FinalCode["Final Machine Code"]
```

The assembler API allows for code like `asm.mov(eax, edx)` to create instructions programmatically, mirroring the natural syntax of assembly language while providing compile-time type safety.

Sources: [src/csharp/Intel/README.md:47-52](), [src/csharp/Intel/README.md:154-258]()

## Performance Optimizations

The C# implementation employs several performance optimizations:

1. **Minimal Memory Allocation**
   - Instruction struct is only 40 bytes
   - Decoder doesn't allocate heap memory during decoding
   - Use of value types where appropriate to reduce GC pressure

2. **Efficient Algorithms**
   - Optimized instruction decoding paths
   - Fast lookup tables for common operations
   - Special case handling for frequent instructions

3. **Platform-Specific Optimizations**
   - Use of `Span<T>` on newer .NET platforms for improved memory handling
   - Conditional compilation for platform-specific optimizations
   - Optimized primitive operations

4. **Feature Toggles**
   - Ability to build with only needed features to reduce binary size
   - Conditional inclusion of instruction sets (VEX, EVEX, XOP, etc.)

Sources: [src/csharp/Intel/Iced/Iced.csproj:58-59](), [build/build-dotnet:47-94]()

## Testing Infrastructure

The C# implementation includes comprehensive testing to ensure correctness and compatibility:

**Diagram: Testing Architecture**
```mermaid
flowchart TD
    subgraph "Testing Components"
        UnitTests["Unit Tests"]
        FuzzingTests["Fuzzing Tests"]
        CodeCoverage["Code Coverage"]
        CrossValidation["Cross-Validation Tests"]
    end
    
    UnitTests -->|"verifies"| CoreFunctionality["Core Functionality"]
    FuzzingTests -->|"validates"| DecoderRobustness["Decoder Robustness"]
    FuzzingTests -->|"validates"| EncoderCorrectness["Encoder Correctness"]
    CrossValidation -->|"compares with"| OtherDisassemblers["Other Disassemblers/Assemblers"]
    UnitTests -->|"reports"| CodeCoverage
```

The testing infrastructure includes:
- Extensive unit tests with XUnit
- Fuzzing tests to verify robustness with random inputs
- Cross-validation with other disassemblers and assemblers
- Code coverage tracking with GitHub Actions and Codecov

Sources: [src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj:1-31](), [src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj:1-16](), [build/build-dotnet:97-123]()

## Code Generation

Like the rest of the iced-x86 project, parts of the C# implementation are generated from shared instruction definitions. This ensures consistency across all language implementations and reduces maintenance burden.

**Diagram: Code Generation Process**
```mermaid
flowchart TD
    subgraph "Generator Components"
        Generator["C# Generator"]
        InstructionDefs["Instruction Definitions"]
        RegisterDefs["Register Definitions"]
        EnumDefinitions["Enum Definitions"]
    end
    
    InstructionDefs -->|"processed by"| Generator
    RegisterDefs -->|"processed by"| Generator
    EnumDefinitions -->|"processed by"| Generator
    
    Generator -->|"generates"| OpCodeEnum["OpCode Enums"]
    Generator -->|"generates"| RegisterEnum["Register Enums"]
    Generator -->|"generates"| InstructionHandlers["Instruction Handlers"]
    Generator -->|"generates"| DecoderTables["Decoder Tables"]
    Generator -->|"generates"| FormatterTables["Formatter Tables"]
    Generator -->|"generates"| AssemblerCode["Assembler Code"]
```

The code generator is a C# console application that reads instruction definitions and outputs C# source files with the generated code. This approach allows for maintainable updates when new instructions are added or existing ones modified.

Sources: [src/csharp/Intel/Generator/Generator.csproj:1-11](), [build/build-dotnet:36-41]()

## Usage Examples

For detailed usage examples for the C# implementation, refer to the README.md file in the C# project. It provides examples for common tasks such as:

1. Decoding and formatting instructions
2. Assembling instructions
3. Disassembling with symbol resolution
4. Using colorized text output
5. Moving code in memory (hooking functions)
6. Getting instruction information
7. Getting virtual addresses of memory operands

Sources: [src/csharp/Intel/README.md:70-887]()

## Distribution and Versioning

The C# implementation is distributed as the NuGet package "Iced" and follows semantic versioning along with the rest of the iced-x86 project. All language implementations aim to be synchronized in terms of features and version numbers.

The library is licensed under the MIT license, allowing for broad use in both open-source and commercial applications.

Sources: [src/csharp/Intel/Iced/Iced.csproj:13-14](), [README.md:27-29]()

---

# Page: Rust Implementation

# Rust Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build-rust](build/build-rust)
- [build/ci-install-rust.sh](build/ci-install-rust.sh)
- [build/npm-fix-json.py](build/npm-fix-json.py)
- [src/csharp/Directory.Build.props](src/csharp/Directory.Build.props)
- [src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs](src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs)
- [src/rust/iced-x86-fzgt/Cargo.toml](src/rust/iced-x86-fzgt/Cargo.toml)
- [src/rust/iced-x86-js/Cargo.toml](src/rust/iced-x86-js/Cargo.toml)
- [src/rust/iced-x86-js/README.md](src/rust/iced-x86-js/README.md)
- [src/rust/iced-x86-lua/Cargo.toml](src/rust/iced-x86-lua/Cargo.toml)
- [src/rust/iced-x86-py/Cargo.toml](src/rust/iced-x86-py/Cargo.toml)
- [src/rust/iced-x86-py/docs/conf.py](src/rust/iced-x86-py/docs/conf.py)
- [src/rust/iced-x86-py/setup.py](src/rust/iced-x86-py/setup.py)
- [src/rust/iced-x86/Cargo.toml](src/rust/iced-x86/Cargo.toml)
- [src/rust/iced-x86/README.md](src/rust/iced-x86/README.md)
- [src/rust/iced-x86/src/block_enc/enums.rs](src/rust/iced-x86/src/block_enc/enums.rs)
- [src/rust/iced-x86/src/code.rs](src/rust/iced-x86/src/code.rs)
- [src/rust/iced-x86/src/decoder.rs](src/rust/iced-x86/src/decoder.rs)
- [src/rust/iced-x86/src/encoder/enums.rs](src/rust/iced-x86/src/encoder/enums.rs)
- [src/rust/iced-x86/src/enums.rs](src/rust/iced-x86/src/enums.rs)
- [src/rust/iced-x86/src/formatter/enums.rs](src/rust/iced-x86/src/formatter/enums.rs)
- [src/rust/iced-x86/src/formatter/enums_shared.rs](src/rust/iced-x86/src/formatter/enums_shared.rs)
- [src/rust/iced-x86/src/instruction.rs](src/rust/iced-x86/src/instruction.rs)
- [src/rust/iced-x86/src/lib.rs](src/rust/iced-x86/src/lib.rs)
- [src/rust/iced-x86/src/memory_size.rs](src/rust/iced-x86/src/memory_size.rs)
- [src/rust/iced-x86/src/mnemonic.rs](src/rust/iced-x86/src/mnemonic.rs)
- [src/rust/iced-x86/src/register.rs](src/rust/iced-x86/src/register.rs)
- [src/rust/loona/Cargo.toml](src/rust/loona/Cargo.toml)

</details>



This page documents the Rust implementation of the iced-x86 library, which is a high-performance x86/x64 instruction decoder, encoder, and formatter designed for both standard and no_std environments. This implementation serves as both a standalone Rust library and as the foundation for WebAssembly, Python, and Lua bindings. For information about other language implementations, see [C# Implementation](#3.1), [JavaScript Bindings](#3.3), [Python Bindings](#3.4), [Lua Bindings](#3.5), and [Java Implementation](#3.6).

## Core Architecture

The Rust implementation features a modular design that separates key functionalities into discrete components, allowing users to include only the features they need through Rust's feature flag system.

```mermaid
graph TD
    subgraph "Core Components"
        Instruction["Instruction"]
        Decoder["Decoder"]
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
        Formatter["Formatter"]
        InstructionInfo["InstructionInfo"]
        CodeAssembler["CodeAssembler"]
    end
    
    Decoder -->|"decodes to"| Instruction
    Instruction -->|"encoded by"| Encoder
    Instruction -->|"analyzed by"| InstructionInfo
    Instruction -->|"formatted by"| Formatter
    Encoder -->|"uses"| BlockEncoder
    CodeAssembler -->|"creates"| Instruction
    
    subgraph "Formatters"
        Formatter --> MasmFormatter["MasmFormatter"]
        Formatter --> NasmFormatter["NasmFormatter"]
        Formatter --> GasFormatter["GasFormatter"]
        Formatter --> IntelFormatter["IntelFormatter"]
        Formatter --> FastFormatter["FastFormatter"]
    end
    
    subgraph "Supporting Types"
        Code["Code Enum"]
        Register["Register Enum"]
        OpKind["OpKind Enum"]
        MemorySize["MemorySize"]
    end
    
    Instruction --- Code
    Instruction --- Register
    Instruction --- OpKind
    Instruction --- MemorySize
```

Sources: [src/rust/iced-x86/src/lib.rs:126-186](), [src/rust/iced-x86/src/instruction.rs:52-73](), [src/rust/iced-x86/src/decoder.rs:495-547]()

## Feature Flag System

The library uses Rust's feature flag system to allow conditional compilation of components, enabling users to minimize binary size by including only the necessary functionality.

```mermaid
graph TD
    subgraph "Feature Flags"
        decoder["decoder"]
        encoder["encoder"]
        block_encoder["block_encoder"]
        op_code_info["op_code_info"]
        instr_info["instr_info"]
        formatters["formatters (gas/intel/masm/nasm/fast_fmt)"]
        code_asm["code_asm"]
        std["std"]
        no_std["no_std"]
        mvex["mvex"]
    end
    
    subgraph "Core Components" 
        Instruction["Instruction"]
        Decoder["Decoder"]
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
        InstructionInfo["InstructionInfo"]
        Formatters["Formatters"]
        CodeAssembler["CodeAssembler"]
    end
    
    decoder -->|"enables"| Decoder
    encoder -->|"enables"| Encoder
    block_encoder -->|"enables"| BlockEncoder
    instr_info -->|"enables"| InstructionInfo
    formatters -->|"enables"| Formatters
    code_asm -->|"enables"| CodeAssembler
    mvex -->|"enables"| MvexSupport["MVEX Instructions"]
    
    std -->|"uses"| StdLib["Standard Library"]
    no_std -->|"uses"| Alloc["alloc crate"]
    
    subgraph "Compilation Options"
        no_vex["no_vex"]
        no_evex["no_evex"]
        no_xop["no_xop"]
    end
    
    no_vex -->|"disables"| VexInstructions["VEX Instructions"]
    no_evex -->|"disables"| EvexInstructions["EVEX Instructions"]
    no_xop -->|"disables"| XopInstructions["XOP Instructions"]
```

Sources: [src/rust/iced-x86/Cargo.toml:17-44](), [src/rust/iced-x86/src/lib.rs:82-102]()

## Instruction Representation

The `Instruction` struct is the central data type that represents a decoded x86/x64 instruction. It is compact (40 bytes) and contains all necessary information about an instruction, including its operands, prefixes, and addressing information.

```mermaid
classDiagram
    class Instruction {
        -next_rip: u64
        -mem_displ: u64
        -flags1: u32
        -immediate: u32
        -code: Code
        -mem_base_reg: Register
        -mem_index_reg: Register
        -regs: [Register; 4]
        -op_kinds: [OpKind; 4]
        -scale: InstrScale
        -displ_size: u8
        -len: u8
        +new()
        +ip() u64
        +next_ip() u64
        +code() Code
        +mnemonic() Mnemonic
        +op_count() u32
        +len() usize
        +memory_base() Register
        +memory_index() Register
        +memory_displacement64() u64
        +memory_size() MemorySize
    }
```

The `Instruction` struct provides methods to access:
- Instruction metadata (code, mnemonic, length)
- Operand information (registers, immediates, memory references)
- Addressing information (memory base/index registers, displacement, scale)
- Prefixes (REP, REPE, REPNE, LOCK, XACQUIRE, XRELEASE)

Sources: [src/rust/iced-x86/src/instruction.rs:52-1159]()

## Decoder

The `Decoder` is responsible for translating binary machine code into `Instruction` objects. It supports 16-bit, 32-bit, and 64-bit modes and provides various options to control the decoding process.

```mermaid
flowchart TD
    subgraph "Decoder Process"
        start["Initialize Decoder"]
        decode["Decode Instruction"]
        next["Move to Next Instruction"]
        end["End of Input"]
    end
    
    start --> decode
    decode --> next
    next -->|"More bytes"| decode
    next -->|"No more bytes"| end
    
    subgraph "DecoderOptions"
        none["NONE: Default options"]
        invalid["NO_INVALID_CHECK: Allow invalid encodings"]
        amd["AMD: AMD decoder"]
        other["Other specialized options..."]
    end
    
    subgraph "Decoder Components"
        prefix["Prefix Handling"]
        modrm["ModR/M Parsing"]
        sib["SIB Parsing"]
        displ["Displacement Parsing"]
        imm["Immediate Parsing"]
        opcode["Opcode Handlers"]
    end
    
    decode --> prefix
    prefix --> opcode
    opcode --> modrm
    modrm --> sib
    sib --> displ
    displ --> imm
```

The `Decoder` provides several methods for iteration and decoding:
- `decode()`: Decodes the next instruction
- `decode_out()`: Decodes into an existing `Instruction` object
- `can_decode()`: Checks if there are more bytes to decode
- Iterator implementation to iterate through all instructions

Sources: [src/rust/iced-x86/src/decoder.rs:495-802](), [src/rust/iced-x86/src/decoder.rs:319-396]()

## Cross-Language Bindings

The Rust implementation serves as the foundation for bindings to other languages through various binding technologies.

```mermaid
graph TD
    subgraph "Core Implementation"
        RustCore["Rust Core Library\n(iced-x86)"]
    end
    
    subgraph "Language Bindings"
        JS["JavaScript/WASM\n(wasm-bindgen)"]
        Python["Python\n(PyO3)"]
        Lua["Lua\n(Loona)"]
    end
    
    subgraph "Independent Implementations"
        CSharp["C# Implementation\n(primary implementation)"]
        Java["Java Implementation\n(ported from C#)"]
    end
    
    RustCore -->|"compiles to"| JS
    RustCore -->|"binds to"| Python
    RustCore -->|"binds to"| Lua
    
    CSharp -.->|"shared design"| RustCore
    CSharp -->|"ported to"| Java
    
    subgraph "Build System"
        Generator["C# Code Generator"]
        Cargo["Cargo Build System"]
        WASM["wasm-pack"]
        PyO3Build["maturin/setuptools-rust"]
    end
    
    Generator -->|"generates code for"| RustCore
    Cargo -->|"builds"| RustCore
    WASM -->|"packages"| JS
    PyO3Build -->|"packages"| Python
```

Sources: [src/rust/iced-x86-js/Cargo.toml:1-64](), [src/rust/iced-x86-py/Cargo.toml:1-40](), [src/rust/iced-x86-lua/Cargo.toml:1-35]()

## Library Structure

The Rust implementation is organized into modules that correspond to the main functional components:

| Module | Description | Feature Flag |
|--------|-------------|--------------|
| `instruction` | Core `Instruction` struct | Always included |
| `decoder` | Binary instruction decoding | `decoder` |
| `encoder` | Instruction encoding | `encoder` |
| `block_enc` | Block encoder for instruction sequences | `block_encoder` |
| `formatter` | Text formatting for instructions | `gas`, `intel`, `masm`, `nasm`, `fast_fmt` |
| `info` | Instruction metadata and analysis | `instr_info` |
| `code_asm` | High-level assembler API | `code_asm` |
| `register` | Register definitions and utilities | Always included |
| `code` | Instruction code definitions | Always included |
| `memory_size` | Memory size definitions | Always included |
| `enums` | Various enum types | Always included |

Sources: [src/rust/iced-x86/src/lib.rs:126-186]()

## Memory and Performance Considerations

The Rust implementation focuses on performance and memory efficiency:

1. **Compact Instruction Representation**: The `Instruction` struct is only 40 bytes, making it efficient to store and pass around.

2. **No Heap Allocations**: The decoder doesn't allocate memory during decoding, improving performance especially for decoding large amounts of code.

3. **Zero-Cost Abstractions**: Leverages Rust's zero-cost abstractions for efficient code.

4. **Feature Flags**: Allow users to include only the features they need, reducing binary size.

5. **Fast Formatting**: The `FastFormatter` provides highly optimized formatting at the cost of some flexibility.

6. **No-std Support**: Works in environments without the standard library, using only the `alloc` crate for collections.

Sources: [src/rust/iced-x86/src/instruction.rs:72-74](), [src/rust/iced-x86/README.md:1-22]()

## Encoder and Block Encoder

The encoder system converts `Instruction` objects back to machine code bytes.

```mermaid
flowchart TD
    subgraph "Encoding System"
        Encoder["Encoder\n(Single instruction)"]
        BlockEncoder["BlockEncoder\n(Multiple instructions)"]
        CodeAssembler["CodeAssembler\n(High-level API)"]
    end
    
    Instruction["Instruction"] -->|"encode"| Encoder
    Encoder -->|"produces"| Bytes["Machine Code Bytes"]
    
    Instructions["Multiple Instructions"] -->|"encode with blocks"| BlockEncoder
    BlockEncoder -->|"produces"| BlockBytes["Block of Machine Code"]
    
    CodeAssembler -->|"creates"| Instructions
    CodeAssembler -->|"uses"| BlockEncoder
    
    subgraph "BlockEncoder Features"
        Branches["Branch Handling"]
        Labels["Label Resolution"]
        RIPRelative["RIP-relative Address Fixing"]
    end
    
    BlockEncoder --- Branches
    BlockEncoder --- Labels
    BlockEncoder --- RIPRelative
```

The encoder system consists of:

1. **Encoder**: Encodes a single instruction to machine code bytes.

2. **BlockEncoder**: Handles encoding multiple instructions, particularly useful for code with branches and labels.

3. **CodeAssembler**: A high-level API for creating instructions programmatically, which then uses BlockEncoder to produce the final machine code.

Sources: [src/rust/iced-x86/README.md:177-271]()

## Formatters

The formatter system converts `Instruction` objects to human-readable assembly text in various syntax styles.

```mermaid
classDiagram
    class Formatter {
        <<trait>>
        +format(instruction, output)
        +format_mnemonic(instruction, output)
        +format_operand(instruction, operand, output)
        +format_register(register, output)
        +format_memory_operand(instruction, operand, output)
        +options_mut() FormatOptions
    }
    
    class MasmFormatter {
        +new()
        +with_options()
    }
    
    class NasmFormatter {
        +new()
        +with_options()
    }
    
    class GasFormatter {
        +new()
        +with_options()
    }
    
    class IntelFormatter {
        +new()
        +with_options()
    }
    
    class FastFormatter {
        +new()
        +with_options()
    }
    
    class FormatterOptions {
        +digit_separator: String
        +first_operand_char_index: u32
        +tab_size: u32
        +space_after_operand_separator: bool
        +show_branch_size: bool
        +...()
    }
    
    Formatter <|-- MasmFormatter
    Formatter <|-- NasmFormatter
    Formatter <|-- GasFormatter
    Formatter <|-- IntelFormatter
    Formatter <|-- FastFormatter
    
    MasmFormatter --> FormatterOptions
    NasmFormatter --> FormatterOptions
    GasFormatter --> FormatterOptions
    IntelFormatter --> FormatterOptions
    FastFormatter --> FormatterOptions
```

The formatter system supports multiple assembly syntax styles:

1. **MASM**: Microsoft Assembler syntax
2. **NASM**: Netwide Assembler syntax
3. **GAS**: GNU Assembler syntax (AT&T)
4. **Intel**: Intel XED syntax
5. **FastFormatter**: A highly optimized formatter for MASM syntax

Each formatter has numerous options to customize the output format, such as:
- Digit separators
- Operand spacing
- Number base (hexadecimal, decimal, octal, binary)
- Prefix/suffix styles
- Branch size notation

Sources: [src/rust/iced-x86/src/formatter/enums.rs:1-294](), [src/rust/iced-x86/README.md:81-175]()

## Code Generation

Much of the Rust code is generated by a C# generator to ensure consistency across language implementations. Generated code includes:

1. **Enum Definitions**: Code, Register, OpKind, and other enumerations
2. **Instruction Information**: Tables of instruction properties
3. **Decoder Tables**: Tables used by the decoder
4. **Constants**: Shared constants across implementations

Generated code is marked with comments like:
```rust
// GENERATOR-BEGIN: EnumName
// ⚠️This was generated by GENERATOR!🦹‍♂️
// ... generated code ...
// GENERATOR-END: EnumName
```

Sources: [src/rust/iced-x86/src/code.rs:13-16](), [src/rust/iced-x86/src/register.rs:21-23](), [src/csharp/Intel/Generator/Enums/Rust/RustEnumsGenerator.cs:1-292]()

## Versioning and Compatibility

The Rust implementation follows semantic versioning and maintains a minimum supported Rust version (MSRV) policy:

- Current version: 1.21.0
- MSRV: 1.63.0

The library is designed to be stable both at the API level and binary level, ensuring backward compatibility within major versions.

Sources: [src/rust/iced-x86/Cargo.toml:1-16](), [src/rust/iced-x86/README.md:1-22](), [build/build-rust:28-30]()

## Conclusion

The Rust implementation of iced-x86 provides a fast, memory-efficient, and flexible library for working with x86/x64 machine code. Through its modular design and feature flag system, it can be tailored to specific needs, from minimal embedded environments to full-featured applications. The implementation serves both as a standalone Rust library and as the foundation for bindings to other languages.

---

# Page: JavaScript Bindings

# JavaScript Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/Intel/Generator/Enums/RustJS/RustJSEnumsGenerator.cs](src/csharp/Intel/Generator/Enums/RustJS/RustJSEnumsGenerator.cs)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/rust/iced-x86-js/src/block_encoder.rs](src/rust/iced-x86-js/src/block_encoder.rs)
- [src/rust/iced-x86-js/src/decoder.rs](src/rust/iced-x86-js/src/decoder.rs)
- [src/rust/iced-x86-js/src/encoder.rs](src/rust/iced-x86-js/src/encoder.rs)
- [src/rust/iced-x86-js/src/formatter.rs](src/rust/iced-x86-js/src/formatter.rs)
- [src/rust/iced-x86-js/src/info.rs](src/rust/iced-x86-js/src/info.rs)
- [src/rust/iced-x86-js/src/instruction.rs](src/rust/iced-x86-js/src/instruction.rs)
- [src/rust/iced-x86-js/src/lib.rs](src/rust/iced-x86-js/src/lib.rs)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)

</details>



The JavaScript bindings provide access to the iced-x86 disassembler, encoder, and instruction analysis functionality through JavaScript via WebAssembly (WASM). These bindings allow JavaScript applications, both in Node.js and browser environments, to use the high-performance Rust implementation of iced-x86. This page documents the architecture, installation, core components, and usage of the JavaScript bindings.

For information about other language implementations, see [Rust Implementation](#3.2), [C# Implementation](#3.1), and [Python Bindings](#3.4).

## Architecture

The JavaScript bindings are built using wasm-bindgen, which allows the Rust core library to be compiled to WebAssembly and exposed to JavaScript with a natural API. The bindings are feature-flagged, allowing users to include only the functionality they need, reducing bundle size.

```mermaid
graph TB
    subgraph "Rust Core Library"
        rustCore["iced-x86-rust"]
        features["Feature Flags"]
    end
    
    subgraph "Compilation Tools"
        wasmBindgen["wasm-bindgen"]
        wasmPack["wasm-pack"]
    end
    
    subgraph "JavaScript API"
        jsModule["iced-x86 npm package"]
        jsClasses["Exported JS Classes"]
    end
    
    rustCore --> wasmBindgen
    features --> wasmBindgen
    wasmBindgen --> wasmPack
    wasmPack --> jsModule
    jsModule --> jsClasses
    
    subgraph "Exposed Components"
        decoder["Decoder"]
        formatter["Formatter"]
        instruction["Instruction"]
        encoder["Encoder"]
        blockEncoder["BlockEncoder"]
        infoFactory["InstructionInfoFactory"]
    end
    
    jsClasses --> decoder & formatter & instruction & encoder & blockEncoder & infoFactory
```

Sources: [src/rust/iced-x86-js/src/lib.rs:1-276](), [.github/workflows/build.yml:164-195]()

## Installation and Usage

The JavaScript bindings are available as an npm package that can be installed with:

```bash
npm install iced-x86
```

The package includes both CommonJS and ES modules formats, making it usable in Node.js applications and modern browsers using bundlers like webpack.

### Component Relationships

The following diagram shows the relationships between the main components of the JavaScript API:

```mermaid
graph LR
    subgraph "Core Components"
        decoder["Decoder"]
        instruction["Instruction"]
        formatter["Formatter"]
        encoder["Encoder"]
        blockEncoder["BlockEncoder"]
        infoFactory["InstructionInfoFactory"]
        info["InstructionInfo"]
    end
    
    decoder -->|"decode()"| instruction
    instruction -->|"format()"| formatter
    instruction -->|"encode()"| encoder
    instruction -->|"add()"| blockEncoder
    blockEncoder -->|"encode()"| byteArray["Encoded Bytes"]
    instruction -->|"info()"| infoFactory
    infoFactory -->|creates| info
    info -->|provides| usedRegisters["UsedRegister[]"]
    info -->|provides| usedMemory["UsedMemory[]"]
```

Sources: [src/rust/iced-x86-js/src/decoder.rs:1-390](), [src/rust/iced-x86-js/src/instruction.rs:1-700](), [src/rust/iced-x86-js/src/formatter.rs:1-900]()

## Core Components

### Decoder

The `Decoder` class is responsible for turning machine code bytes into `Instruction` objects. It supports all x86 and x86-64 instructions, including advanced instruction sets like AVX, AVX-512, and more.

```javascript
const { Decoder, DecoderOptions } = require("iced-x86");

// Example bytes (add [rax],ebx)
const bytes = new Uint8Array([0x01, 0x18]);
const decoder = new Decoder(64, bytes, DecoderOptions.None);
decoder.ip = 0x1000n; // Optional: Set the instruction pointer 

const instruction = decoder.decode();
// Remember to free the WASM memory when done
decoder.free();
instruction.free();
```

Key methods:
- `decode()` - Decodes the next instruction
- `decodeOut(instruction)` - Decodes the next instruction into an existing Instruction object
- `decodeAll()` - Decodes all instructions and returns an array
- `canDecode` - Checks if there are more bytes to decode

Sources: [src/rust/iced-x86-js/src/decoder.rs:1-390]()

### Instruction

The `Instruction` class represents a decoded x86 instruction with all its properties, such as opcode, operands, prefixes, etc. This is the central data structure that other components operate on.

Key properties:
- `code` - The instruction code (a `Code` enum value)
- `mnemonic` - The mnemonic (e.g., MOV, ADD)
- `opCount` - Number of operands
- `length` - Length of the instruction in bytes
- `ip` - Instruction pointer

Sources: [src/rust/iced-x86-js/src/instruction.rs:1-700]()

### Formatter

The `Formatter` class converts `Instruction` objects into human-readable assembly text in various syntaxes (MASM, NASM, GAS/AT&T, Intel/XED).

```javascript
const { Formatter, FormatterSyntax } = require("iced-x86");

const formatter = new Formatter(FormatterSyntax.Nasm);
// Configure formatter options
formatter.uppercaseMnemonics = true;
formatter.digitSeparator = "`";

// Format an instruction
const disasmText = formatter.format(instruction);
// Format just the mnemonic
const mnemonicText = formatter.formatMnemonic(instruction);
// Format specific operand
const op0Text = formatter.formatOperand(instruction, 0);

// Free WASM memory when done
formatter.free();
```

Key configurations:
- `uppercaseMnemonics` - Uppercase mnemonics (`MOV` vs `mov`)
- `uppercaseRegisters` - Uppercase registers (`RAX` vs `rax`)
- `hexPrefix` / `hexSuffix` - Prefix/suffix for hex numbers
- `spaceAfterOperandSeparator` - Add space after comma

Sources: [src/rust/iced-x86-js/src/formatter.rs:1-900]()

### Encoder

The `Encoder` class converts `Instruction` objects back to machine code bytes.

```javascript
const { Encoder } = require("iced-x86");

const encoder = new Encoder(64); // 64-bit mode
const length = encoder.encode(instruction, 0x1000n); // Encode with IP = 0x1000
const encodedBytes = encoder.takeBuffer();

// Free WASM memory when done
encoder.free();
```

Sources: [src/rust/iced-x86-js/src/encoder.rs:1-270]()

### BlockEncoder

The `BlockEncoder` class encodes multiple instructions as a block, handling more complex scenarios like branch instructions with relative offsets.

```javascript
const { BlockEncoder, BlockEncoderOptions } = require("iced-x86");

const blockEncoder = new BlockEncoder(64, BlockEncoderOptions.None);
blockEncoder.add(instruction1);
blockEncoder.add(instruction2);
// ...etc
const encodedBytes = blockEncoder.encode(0x1000n); // Base IP

// Free WASM memory when done
blockEncoder.free();
```

Sources: [src/rust/iced-x86-js/src/block_encoder.rs:1-71]()

### InstructionInfo

The `InstructionInfo` class provides detailed information about an instruction, such as which registers and memory locations it accesses and how it accesses them.

```javascript
const { InstructionInfoFactory } = require("iced-x86");

const factory = new InstructionInfoFactory();
const info = factory.info(instruction);

// Examine used registers
for (const reg of info.usedRegisters()) {
    console.log(`Register: ${reg.register}, Access: ${reg.access}`);
    reg.free(); // Free WASM memory
}

// Examine used memory locations
for (const mem of info.usedMemory()) {
    console.log(`Memory at [${mem.base}+${mem.index}*${mem.scale}+${mem.displacement}]`);
    mem.free(); // Free WASM memory
}

// Free WASM memory when done
factory.free();
info.free();
```

Sources: [src/rust/iced-x86-js/src/info.rs:1-320]()

## Memory Management

Since the JavaScript bindings are built with WebAssembly, it's important to properly free the memory used by the objects to prevent memory leaks:

```javascript
// Create objects
const decoder = new Decoder(64, bytes, DecoderOptions.None);
const instruction = decoder.decode();
const formatter = new Formatter(FormatterSyntax.Nasm);

// Use objects
// ...

// Free memory when done
decoder.free();
instruction.free();
formatter.free();
```

This is particularly important in long-running applications or when processing large amounts of code.

## Example: Disassembling Code

Here's a complete example that disassembles some bytes, formats the instructions, and displays them:

```javascript
const { Decoder, DecoderOptions, Formatter, FormatterSyntax } = require("iced-x86");

// Example machine code (several x86-64 instructions)
const bytes = new Uint8Array([
    0x48, 0x89, 0x5C, 0x24, 0x10, // mov [rsp+10h],rbx
    0x48, 0x89, 0x74, 0x24, 0x18, // mov [rsp+18h],rsi
    0x55,                         // push rbp
    0x57,                         // push rdi
    0x41, 0x56,                   // push r14
    0x48, 0x8D, 0xAC, 0x24, 0x00, 0xFF, 0xFF, 0xFF // lea rbp,[rsp-100h]
]);

// Create the decoder for 64-bit code
const decoder = new Decoder(64, bytes, DecoderOptions.None);
decoder.ip = 0x1000n; // Base address (optional)

// Create the formatter
const formatter = new Formatter(FormatterSyntax.Intel);
formatter.digitSeparator = "`";
formatter.firstOperandCharIndex = 10;

// Decode all instructions
try {
    while (decoder.canDecode) {
        const instr = decoder.decode();
        const disasm = formatter.format(instr);
        console.log(`${instr.ip.toString(16).padStart(16, '0')} ${disasm}`);
        instr.free();
    }
} finally {
    // Always free WASM memory
    decoder.free();
    formatter.free();
}
```

## Build Process and CI/CD

The JavaScript bindings are built using wasm-pack, which compiles the Rust code to WebAssembly and generates the necessary JavaScript wrapper code. The build process is automated through GitHub Actions workflows.

```mermaid
flowchart TD
    subgraph "Build Process"
        rustSrc["Rust Source Files"]
        cargo["Cargo Build"]
        wasmPack["wasm-pack"]
        npmPkg["npm Package"]
    end
    
    subgraph "CI/CD"
        buildJS["build-js-wasm Job"]
        tests["JavaScript Tests"]
        artifact["Upload Artifact"]
        publish["Publish to npm"]
    end
    
    rustSrc --> cargo
    cargo --> wasmPack
    wasmPack --> npmPkg
    
    buildJS --> wasmPack
    wasmPack --> tests
    tests --> artifact
    artifact -->|"On Release"| publish
```

The build workflow compiles the JavaScript bindings with different feature combinations to ensure compatibility and runs tests to verify functionality. When a release is created, the bindings are published to npm.

Sources: [.github/workflows/build.yml:164-195](), [.github/workflows/release.yml:122-158](), [build/build-js:1-162]()

## Feature Flags

The JavaScript bindings support various feature flags that control which components are included in the build. This allows users to include only the features they need, reducing the size of the WebAssembly module.

Main feature flags:
- `decoder` - Enable the decoder
- `encoder` - Enable the encoder
- `block_encoder` - Enable the block encoder (requires `encoder`)
- `instr_info` - Enable instruction information
- `gas`, `intel`, `masm`, `nasm` - Enable specific formatters
- `fast_fmt` - Enable the fast formatter
- `mvex` - Enable support for MVEX instructions

The `getIcedFeatures()` function can be used to determine which features are available at runtime.

Sources: [src/rust/iced-x86-js/src/lib.rs:242-276]()

## Usage Notes

### Browser Compatibility

The JavaScript bindings use BigInt for 64-bit integers, which is supported in all modern browsers but requires Node.js 10.4.0 or later.

### Bundle Size

To reduce bundle size for browser applications, consider using a bundler that can tree-shake unused code and specify only the features you need when importing:

```javascript
// Import only what you need
import { Decoder, DecoderOptions, Instruction } from "iced-x86";
```

### Performance Considerations

While the WebAssembly implementation provides good performance, there is some overhead when crossing the JS/WASM boundary. For best performance:
- Reuse objects like `Instruction` with `decodeOut` instead of creating new ones
- Batch operations where possible
- Always free WASM memory when done with objects

## Conclusion

The JavaScript bindings for iced-x86 provide a powerful way to work with x86 instructions in JavaScript applications. With support for decoding, encoding, formatting, and analyzing instructions, they enable a wide range of applications from disassemblers to code analysis tools.

Sources: [src/rust/iced-x86-js/src/lib.rs:1-276](), [src/rust/iced-x86-js/src/decoder.rs:1-390](), [src/rust/iced-x86-js/src/formatter.rs:1-900](), [src/rust/iced-x86-js/src/instruction.rs:1-700](), [src/rust/iced-x86-js/src/encoder.rs:1-270](), [src/rust/iced-x86-js/src/block_encoder.rs:1-71](), [src/rust/iced-x86-js/src/info.rs:1-320]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)

</details>



This document describes the Python bindings for iced-x86, a high-performance x86 (16/32/64-bit) instruction decoder, encoder, and formatter library. The Python bindings provide Python developers with access to the full functionality of the Rust-based iced-x86 core library.

For information about other language implementations, see [Language Support](#1.3).

## Overview

The iced-x86 Python bindings are built using PyO3, a Rust library that facilitates creating Python extensions in Rust. These bindings expose the core functionality of iced-x86 to Python developers, including instruction decoding, encoding, formatting, and analysis capabilities.

```mermaid
graph TD
    subgraph "Language Implementations"
        PythonBindings["Python Bindings"]
    end
    
    subgraph "Rust Core"
        CoreLib["iced-x86 Rust Core"]
        PyO3["PyO3 Bridge"]
    end
    
    subgraph "Python Modules"
        PythonModule["iced_x86 Python Module"]
        Decoder["Decoder"]
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
        Formatter["Formatter"]
        InstructionInfo["InstructionInfo"]
    end
    
    CoreLib -->|exposed via| PyO3
    PyO3 -->|creates| PythonBindings
    PythonBindings -->|installed as| PythonModule
    PythonModule -->|provides| Decoder
    PythonModule -->|provides| Encoder
    PythonModule -->|provides| BlockEncoder
    PythonModule -->|provides| Formatter
    PythonModule -->|provides| InstructionInfo
```

Sources: [src/rust/iced-x86-py/README.md:1-12]()

## Installation and Requirements

### Requirements

- Python 3.8 or later (including PyPy)
- Platforms: Windows, macOS, Linux (including manylinux and musllinux)

### Installation

The Python bindings are available on PyPI and can be installed using pip:

```
python -m pip install -U iced-x86
```

For most platforms, pre-built wheels are available, making installation straightforward. If pip tries to build from source, you'll need:

- Rust toolchain (1.63.0 or later)
- Python development tools (setuptools, wheel, setuptools-rust)

Sources: [src/rust/iced-x86-py/README.md:15-23](), [src/rust/iced-x86-py/build-wheels.sh:18-20]()

## Architecture

The Python bindings are structured to provide a Pythonic interface to the Rust core library while maintaining high performance.

```mermaid
graph TD
    subgraph "Python Layer"
        PythonUser["Python User Code"]
        PythonModule["iced_x86 Module"]
        PythonTypes["Python Type Wrappers"]
    end
    
    subgraph "Binding Layer"
        PyO3["PyO3 Bridge"]
        TypeConversion["Type Conversion"]
    end
    
    subgraph "Rust Core"
        RustLib["iced-x86 Rust Library"]
        CoreComponents["Core Components<br>(Decoder, Encoder, etc.)"]
        RustFeatures["Feature Flags"]
    end
    
    PythonUser -->|uses| PythonModule
    PythonModule -->|exposes| PythonTypes
    PythonTypes -->|converted via| TypeConversion
    TypeConversion -->|uses| PyO3
    PyO3 -->|calls| RustLib
    RustLib -->|contains| CoreComponents
    RustLib -->|configured with| RustFeatures
    
    classDef pythonNode fill:#f9f9f9,stroke:#333;
    classDef rustNode fill:#f9f9f9,stroke:#333;
    classDef bindingNode fill:#f9f9f9,stroke:#333;
    
    class PythonUser,PythonModule,PythonTypes pythonNode;
    class RustLib,CoreComponents,RustFeatures rustNode;
    class PyO3,TypeConversion bindingNode;
```

### Key Components

1. **Python Type Wrappers**: Provide Pythonic interfaces to Rust types
2. **PyO3 Bridge**: Handles the conversion between Python and Rust types
3. **Feature Flags**: Control which features are available in the bindings

The Python bindings expose the following key components from the Rust core:

| Component | Purpose |
|-----------|---------|
| `Instruction` | Represents a decoded x86 instruction |
| `Decoder` | Decodes byte streams into instructions |
| `Encoder` | Encodes instructions back to bytes |
| `BlockEncoder` | Encodes blocks of instructions with additional features |
| `Formatter` | Converts instructions to text in various assembly syntaxes |
| `InstructionInfo` | Provides detailed information about instructions |

Sources: [src/rust/iced-x86/src/iced_features.rs:1-80](), [src/rust/iced-x86-py/README.md:1-12]()

## Type System

The Python bindings use a slightly different approach for handling enums compared to typical Python code:

```mermaid
graph TD
    subgraph "Rust Types"
        RustEnum["Rust Enums"]
        RustStruct["Rust Structs"]
    end
    
    subgraph "Python Types"
        PythonModule["Python Modules<br>(for Enums)"]
        PythonClass["Python Classes<br>(for Structs)"]
        PythonConstants["Python Constants<br>(Enum Values)"]
        TypeHints["Type Annotations<br>(Module_ types)"]
    end
    
    RustEnum -->|exposed as| PythonModule
    RustEnum -->|values become| PythonConstants
    RustEnum -->|typed with| TypeHints
    RustStruct -->|exposed as| PythonClass
```

For performance reasons, Rust enums are not converted to Python enums. Instead:

1. Each Rust enum is represented as a Python module
2. Enum values are constants in the module
3. For type annotations, a module name with underscore (e.g., `Register_`) is used

This approach provides better performance while still enabling type checking with tools like mypy.

Sources: [src/rust/iced-x86-py/README.md:180-200]()

## Features and Usage

The Python bindings provide access to the core functionality of iced-x86:

1. **Instruction Decoding**: Convert binary code to `Instruction` objects
2. **Instruction Formatting**: Convert instructions to readable assembly text
3. **Instruction Encoding**: Convert instructions back to binary code
4. **Instruction Information**: Get details about registers, memory operands, etc.
5. **Code Block Encoding**: Handle encoding with branch fixups and relocations

### Example Use Cases

- Disassembly of binary code
- Analysis of instruction behavior
- Creation and encoding of instructions
- Moving code in memory (for hooks or patches)
- Formatting instructions in various assembly syntaxes

The README provides detailed examples for each of these use cases, showing the API in action.

Sources: [src/rust/iced-x86-py/README.md:68-789]()

## Build System

The Python binding package is built using a combination of setuptools-rust and custom build scripts.

```mermaid
flowchart TD
    subgraph "Build Triggers"
        PR["Pull Request"]
        Release["Release Creation"]
    end
    
    subgraph "Build Process"
        BuildScript["build-python Script"]
        SetuptoolsRust["setuptools-rust"]
        WheelBuild["Wheel Building"]
        SDist["Source Dist Creation"]
    end
    
    subgraph "Platform Builds"
        LinuxX64["Linux x64 Wheels"]
        LinuxX86["Linux x86 Wheels"]
        MacOSX64["macOS x64 Wheels"]
        WindowsX64["Windows x64 Wheels"]
        WindowsX86["Windows x86 Wheels"]
        PyPy["PyPy Wheels"]
        MuslLinux["musllinux Wheels"]
    end
    
    subgraph "Testing"
        PyTest["pytest"]
        DocTest["Sphinx doctests"]
    end
    
    subgraph "Documentation"
        SphinxDocs["Sphinx Documentation"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI Repository"]
    end
    
    PR --> BuildScript
    Release --> BuildScript
    
    BuildScript --> SetuptoolsRust
    BuildScript --> WheelBuild
    BuildScript --> SDist
    
    WheelBuild --> LinuxX64
    WheelBuild --> LinuxX86
    WheelBuild --> MacOSX64
    WheelBuild --> WindowsX64
    WheelBuild --> WindowsX86
    WheelBuild --> PyPy
    WheelBuild --> MuslLinux
    
    LinuxX64 & LinuxX86 & MacOSX64 & WindowsX64 & WindowsX86 & PyPy & MuslLinux --> PyTest
    
    BuildScript --> SphinxDocs
    SphinxDocs --> DocTest
    
    SDist --> PyPI
    LinuxX64 & LinuxX86 & MacOSX64 & WindowsX64 & WindowsX86 & PyPy & MuslLinux --> PyPI
```

The build system includes several key components:

1. **build-python script**: Main entry point for building the Python package
2. **setuptools-rust**: Integrates Rust build process with Python packaging
3. **CI wheel building**: Scripts for building wheels for different platforms and Python versions
4. **Documentation generation**: Using Sphinx to generate Python API docs

Sources: [.github/workflows/build.yml:200-222](), [.github/workflows/release.yml:164-555](), [build/build-python:1-245](), [build/py-build-wheels-linux.sh:1-39](), [src/rust/iced-x86-py/build-wheels.sh:1-85]()

## CI/CD Pipeline

The iced-x86 project uses GitHub Actions for continuous integration and delivery of the Python bindings:

```mermaid
flowchart TD
    subgraph "CI Triggers"
        Push["Push to master"]
        PR["Pull Request"]
        ReleaseCreate["Create Release"]
    end
    
    subgraph "CI Jobs"
        LinuxCI["Linux Build & Test"]
        WindowsCI["Windows Build & Test"]
        MacOSCI["macOS Build & Test"]
    end
    
    subgraph "Python Versions"
        Py38["Python 3.8"]
        Py39["Python 3.9"]
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        PyPy["PyPy 3.8"]
    end
    
    subgraph "Architectures"
        X64["x64/AMD64"]
        X86["x86/i686"]
        Aarch64["ARM64/aarch64"]
    end
    
    subgraph "Linux Platforms"
        Manylinux["manylinux"]
        Musllinux["musllinux"]
    end
    
    subgraph "Release Process"
        UploadArtifacts["Upload Artifacts"]
        PublishPyPI["Publish to PyPI"]
    end
    
    Push --> LinuxCI & WindowsCI & MacOSCI
    PR --> LinuxCI & WindowsCI & MacOSCI
    ReleaseCreate --> LinuxCI & WindowsCI & MacOSCI
    
    LinuxCI & WindowsCI & MacOSCI --> Py38 & Py39 & Py310 & Py311 & PyPy
    
    LinuxCI --> X64 & X86 & Aarch64
    WindowsCI --> X64 & X86
    MacOSCI --> X64
    
    LinuxCI --> Manylinux & Musllinux
    
    ReleaseCreate --> UploadArtifacts --> PublishPyPI
```

The CI/CD pipeline:

1. Builds and tests the bindings on multiple platforms and Python versions
2. Generates wheels for each platform and Python version
3. Publishes the wheels to PyPI when a release is created

This ensures consistent quality across all supported platforms and makes installation easy for end users.

Sources: [.github/workflows/build.yml:200-222](), [.github/workflows/release.yml:164-555](), [build/ci-py-build-wheels.sh:1-98]()

## Development and Testing

To build and test the Python bindings from source:

1. **Prerequisites**:
   - Rust toolchain
   - Python 3.8 or later
   - Development packages: `pip install -r requirements.txt`

2. **Building**:
   ```
   python setup.py bdist_wheel
   pip install iced-x86 --no-index -f dist --only-binary iced-x86
   ```

3. **Testing**:
   ```
   python -m pytest
   ```

4. **Building Documentation**:
   ```
   python -m sphinx --color -n -W --keep-going -b html docs docs/_build
   ```

The project uses tox to test against multiple Python versions:

```
tox -e py38,py39,py310,py311,pypy3
```

Sources: [src/rust/iced-x86-py/README.md:25-66](), [src/rust/iced-x86-py/tox.ini:1-12]()

## Conclusion

The Python bindings for iced-x86 provide a high-performance, feature-rich interface to the core library for Python developers. With support for multiple platforms and Python versions, these bindings make powerful x86 instruction analysis and manipulation capabilities accessible to Python programmers.

The bindings are carefully designed to maintain the performance of the Rust core while providing a Pythonic interface, making them suitable for a wide range of applications from reverse engineering to code generation.

---

# Page: Lua Bindings

# Lua Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/rust/iced-x86-lua/lua/BlockEncoderOptions.lua](src/rust/iced-x86-lua/lua/BlockEncoderOptions.lua)
- [src/rust/iced-x86-lua/lua/types/iced_x86/MemoryOperand.lua](src/rust/iced-x86-lua/lua/types/iced_x86/MemoryOperand.lua)
- [src/rust/iced-x86-lua/src/dec.rs](src/rust/iced-x86-lua/src/dec.rs)
- [src/rust/iced-x86-lua/src/fpui.rs](src/rust/iced-x86-lua/src/fpui.rs)
- [src/rust/iced-x86-lua/src/instr.rs](src/rust/iced-x86-lua/src/instr.rs)
- [src/rust/iced-x86-lua/src/lib.rs](src/rust/iced-x86-lua/src/lib.rs)
- [src/rust/iced-x86-lua/src/lua_macros.rs](src/rust/iced-x86-lua/src/lua_macros.rs)
- [src/rust/iced-x86-lua/src/mem_op.rs](src/rust/iced-x86-lua/src/mem_op.rs)
- [src/rust/iced-x86-lua/src/opci.rs](src/rust/iced-x86-lua/src/opci.rs)
- [src/rust/iced-x86-lua/src/ud.rs](src/rust/iced-x86-lua/src/ud.rs)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)
- [src/rust/loona/src/error.rs](src/rust/loona/src/error.rs)
- [src/rust/loona/src/lib.rs](src/rust/loona/src/lib.rs)
- [src/rust/loona/src/libc.rs](src/rust/loona/src/libc.rs)
- [src/rust/loona/src/lua.rs](src/rust/loona/src/lua.rs)
- [src/rust/loona/src/macros.rs](src/rust/loona/src/macros.rs)
- [src/rust/loona/src/prelude.rs](src/rust/loona/src/prelude.rs)
- [src/rust/loona/src/tofrom.rs](src/rust/loona/src/tofrom.rs)

</details>



This document describes the Lua bindings for iced-x86, which enable Lua programs to use the iced-x86 library for x86/x86-64 instruction decoding, encoding, and manipulation. These bindings are built on top of the Rust core implementation using the Loona binding library. For information about other language bindings, see [JavaScript Bindings](#3.3), [Python Bindings](#3.4), and [Java Implementation](#3.6).

## Architecture

The Lua bindings follow a similar pattern to the other language bindings (Python, JavaScript) in the iced-x86 ecosystem, connecting Lua to the core Rust implementation.

### Binding Architecture

```mermaid
graph TD
    subgraph "Core Implementation"
        RustCore["Rust Core Library<br/>(iced-x86)"]
    end
    
    subgraph "Language Bindings"
        LuaBindings["Lua Bindings<br/>(iced-x86-lua)"]
        Loona["Loona Binding Library"]
    end
    
    subgraph "Lua Code"
        LuaUser["Lua User Code"]
    end
    
    RustCore -->|"provides core functionality"| LuaBindings
    Loona -->|"binding utilities"| LuaBindings
    LuaBindings -->|"exposes API"| LuaUser
```

Sources: [src/rust/iced-x86-lua/src/lib.rs](), [src/rust/loona/src/lib.rs]()

### Implementation Structure

```mermaid
graph TD
    subgraph "Rust Core Types"
        CoreInstruction["iced_x86::Instruction"]
        CoreDecoder["iced_x86::Decoder"]
        CoreEncoder["iced_x86::Encoder"]
        CoreFormatter["iced_x86::Formatter"]
    end
    
    subgraph "Lua Binding Types"
        InstrStruct["Instruction struct"]
        DecoderStruct["Decoder struct"]
        EncoderStruct["Encoder struct"] 
        FormatterStruct["Formatter struct"]
    end
    
    subgraph "Loona Binding Mechanism"
        LuaStructModule["lua_struct_module!"]
        LuaImplUserdata["lua_impl_userdata!"]
        LuaPubMethods["lua_pub_methods!"]
        WrappedUserData["WrappedUserData<T>"]
    end
    
    CoreInstruction -->|"wrapped by"| InstrStruct
    CoreDecoder -->|"wrapped by"| DecoderStruct
    CoreEncoder -->|"wrapped by"| EncoderStruct
    CoreFormatter -->|"wrapped by"| FormatterStruct
    
    LuaStructModule -->|"creates module"| InstrStruct
    LuaStructModule -->|"creates module"| DecoderStruct
    LuaStructModule -->|"creates module"| EncoderStruct
    LuaStructModule -->|"creates module"| FormatterStruct
    
    LuaImplUserdata -->|"implements userdata"| InstrStruct
    LuaImplUserdata -->|"implements userdata"| DecoderStruct
    LuaImplUserdata -->|"implements userdata"| EncoderStruct
    LuaImplUserdata -->|"implements userdata"| FormatterStruct
    
    LuaPubMethods -->|"exports methods"| InstrStruct
    LuaPubMethods -->|"exports methods"| DecoderStruct
    LuaPubMethods -->|"exports methods"| EncoderStruct
    LuaPubMethods -->|"exports methods"| FormatterStruct
    
    WrappedUserData -->|"stores"| InstrStruct
    WrappedUserData -->|"stores"| DecoderStruct
    WrappedUserData -->|"stores"| EncoderStruct
    WrappedUserData -->|"stores"| FormatterStruct
```

Sources: [src/rust/iced-x86-lua/src/instr.rs](), [src/rust/iced-x86-lua/src/dec.rs](), [src/rust/loona/src/lua.rs:186-192]()

## Key Components

The Lua bindings expose the main components of the iced-x86 library:

### Instruction Class

The `Instruction` class represents an x86/x86-64 instruction and provides methods to access its properties.

```mermaid
classDiagram
    class Instruction {
        +new() Instruction
        +copy() Instruction
        +code() Code
        +mnemonic() Mnemonic
        +op_count() int
        +len() int
        +ip() int
        +next_ip() int
        +op0_kind() OpKind
        +op1_kind() OpKind
        +op_kind(operand) OpKind
        +memory_base() Register
        +memory_index() Register
        +memory_displacement() int
        +op0_register() Register
        +op1_register() Register
        +op_register(operand) Register
        +immediate8/16/32/64() int
        +has_lock_prefix() boolean
        +has_rep_prefix() boolean
    }
```

Sources: [src/rust/iced-x86-lua/src/instr.rs:16-21](), [src/rust/iced-x86-lua/src/instr.rs:147-921]()

### Decoder Class

The `Decoder` class is used to decode binary machine code into `Instruction` objects.

```mermaid
classDiagram
    class Decoder {
        +new(bitness, data, options, ip) Decoder
        +decode() Instruction
        +decode_out(instr) boolean
        +can_decode() boolean
        +position() int
        +ip() int
        +bitness() int
        +last_error() DecoderError
        +iter_out() function
    }
```

Sources: [src/rust/iced-x86-lua/src/dec.rs:15-21](), [src/rust/iced-x86-lua/src/dec.rs:59-425]()

### Other Important Classes

- **Encoder**: Encodes instructions back to machine code
- **BlockEncoder**: Encodes blocks of instructions with branch optimization
- **Formatter**: Formats instructions to assembly text in various syntaxes
- **OpCodeInfo**: Provides information about instruction opcodes
- **MemoryOperand**: Represents a memory operand in an instruction

## Implementation Details

### Binding Mechanism

The Lua bindings use the Loona library to create a bridge between Rust and Lua:

1. **Struct Wrapping**: Rust structures wrap the core iced-x86 types.
2. **Userdata Implementation**: The `LuaUserData` trait is implemented for these structures.
3. **Method Exporting**: Methods are exported to Lua using the `lua_pub_methods!` macro.
4. **Module Creation**: Lua modules are created using the `lua_struct_module!` macro.

```rust
// Example of how the Instruction class is defined
lua_struct_module! { luaopen_iced_x86_Instruction : Instruction }
lua_impl_userdata! { Instruction }

pub(crate) struct Instruction {
    pub(crate) inner: iced_x86::Instruction,
}

// Example of exporting methods
lua_pub_methods! { static INSTRUCTION_EXPORTS =>
    unsafe fn new(lua) -> 1 {
        unsafe {
            let _ = Instruction::push_new(lua);
        }
    }
    
    unsafe fn code(lua, this: &Instruction) -> 1 {
        unsafe { lua.push(this.inner.code() as u32); }
    }
    
    // More methods...
}
```

Sources: [src/rust/iced-x86-lua/src/instr.rs:13-27](), [src/rust/loona/src/macros.rs:13-47]()

### Memory Management

The Loona library handles memory management for Rust objects exposed to Lua:

1. **Userdata Wrapping**: Rust objects are wrapped in a `WrappedUserData<T>` struct.
2. **Unique Identification**: Each userdata type has a unique ID to ensure type safety.
3. **Garbage Collection**: Lua's garbage collector handles the cleanup of Rust objects.

```rust
// How userdata is wrapped
#[repr(C)]
struct WrappedUserData<T: LuaUserData> {
    id: u32,
    ud: T,
}
```

Sources: [src/rust/loona/src/lua.rs:186-192]()

## Build and Testing

### Build Process

The Lua bindings are built as part of the iced-x86 CI/CD pipeline:

1. **Setup Environment**: Install Rust, Lua, and required tools
2. **Build Bindings**: Compile the Rust code into a library
3. **Test**: Run tests against multiple Lua versions

```mermaid
flowchart TD
    A["Install Rust"] --> B["Install StyLua"]
    B --> C["Install Lua (5.1-5.4)"]
    C --> D["Install luarocks & busted"]
    D --> E["Build Lua bindings"]
    E --> F["Run tests"]
```

Sources: [.github/workflows/build.yml:231-266]()

### Testing

The build process tests the Lua bindings against multiple Lua versions:

- Lua 5.1
- Lua 5.2
- Lua 5.3
- Lua 5.4

This ensures compatibility across different Lua versions.

Sources: [.github/workflows/build.yml:253-259]()

## Usage Examples

### Decoding Instructions

```lua
local Decoder = require("iced_x86.Decoder")
local Code = require("iced_x86.Code")
local Register = require("iced_x86.Register")
local OpKind = require("iced_x86.OpKind")

-- xrelease lock add [rax],ebx
local data = "\240\243\001\024"
local decoder = Decoder.new(64, data)
local instr = decoder:decode()

assert(instr:code() == Code.Add_rm32_r32)
assert(instr:op_count() == 2)
assert(instr:op0_kind() == OpKind.Memory)
assert(instr:memory_base() == Register.RAX)
assert(instr:op1_kind() == OpKind.Register)
assert(instr:op1_register() == Register.EBX)
assert(instr:has_lock_prefix())
assert(instr:has_xrelease_prefix())
```

Sources: [src/rust/iced-x86-lua/src/dec.rs:278-303]()

### Creating Instructions

```lua
local Instruction = require("iced_x86.Instruction")
local Code = require("iced_x86.Code")
local Register = require("iced_x86.Register")
local MemoryOperand = require("iced_x86.MemoryOperand")

-- Create: lea rbp,[rsp-100h]
local instr = Instruction.create_reg_mem(
    Code.Lea_r64_m,
    Register.RBP,
    MemoryOperand.new(Register.RSP, nil, 1, -0x100)
)
```

### Formatting Instructions

```lua
local Decoder = require("iced_x86.Decoder")
local Formatter = require("iced_x86.Formatter")
local FormatterSyntax = require("iced_x86.FormatterSyntax")

-- Decode some instructions
local data = "\144\243\144" -- nop and pause
local decoder = Decoder.new(64, data)

-- Create a formatter
local formatter = Formatter.new(FormatterSyntax.NASM)
formatter.digit_separator = "_"
formatter.first_operand_char_index = 10

-- Format instructions
for instr in decoder:iter_out() do
    local disasm = formatter:format(instr)
    print(string.format("0x%016X %s", instr:ip(), disasm))
end
```

## Integration with iced-x86 Ecosystem

The Lua bindings are one part of the iced-x86 multi-language support system:

```mermaid
graph TD
    subgraph "Core Implementation"
        RustCore["Rust Core (iced-x86)"]
    end
    
    subgraph "Language Implementations"
        CSharp["C# Implementation"]
        Java["Java Implementation"]
        JS["JavaScript/WASM"]
        Python["Python Bindings"]
        Lua["Lua Bindings"]
    end
    
    RustCore -->|"source for"| JS
    RustCore -->|"source for"| Python
    RustCore -->|"source for"| Lua
    
    CSharp -.->|"shared design"| RustCore
    Java -.->|"ported from"| CSharp
    
    subgraph "Binding Technologies"
        Wasm["wasm-bindgen"]
        PyO3["PyO3"]
        LoonaLib["Loona"]
    end
    
    Wasm -->|"connects"| JS
    PyO3 -->|"connects"| Python
    LoonaLib -->|"connects"| Lua
```

Sources: [.github/workflows/build.yml:113-266](), [.github/dependabot.yml:18-37]()

## Feature Support

The Lua bindings support the same core features as the main iced-x86 library:

| Feature | Supported |
|---------|-----------|
| 16/32/64-bit modes | ✓ |
| All Intel/AMD instructions | ✓ |
| Instruction decoding | ✓ |
| Instruction encoding | ✓ |
| Block encoding | ✓ |
| Instruction formatting (MASM, NASM, GAS, Intel) | ✓ |
| Instruction information | ✓ |
| Instruction creation | ✓ |

Sources: [src/rust/iced-x86/src/iced_features.rs:1-81]()

The Lua bindings are a full-featured implementation of the iced-x86 library, providing Lua developers with access to the same powerful instruction handling capabilities available in other language implementations.

Sources: [src/rust/iced-x86-lua/src/lib.rs:70-88]()

---

# Page: Java Implementation

# Java Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [build/build-dotnet](build/build-dotnet)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/Iced.snk](src/csharp/Iced.snk)
- [src/csharp/Intel/Generator/Formatters/FormatterConstants.cs](src/csharp/Intel/Generator/Formatters/FormatterConstants.cs)
- [src/csharp/Intel/Generator/Generator.csproj](src/csharp/Intel/Generator/Generator.csproj)
- [src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj](src/csharp/Intel/Iced.UnitTests/Iced.UnitTests.csproj)
- [src/csharp/Intel/Iced.sln](src/csharp/Intel/Iced.sln)
- [src/csharp/Intel/Iced/Iced.csproj](src/csharp/Intel/Iced/Iced.csproj)
- [src/csharp/Intel/Iced/Intel/FormatterConstants.cs](src/csharp/Intel/Iced/Intel/FormatterConstants.cs)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/Assert.cs)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer.Core/IcedFuzzer.Core.csproj)
- [src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj](src/csharp/Intel/IcedFuzzer/IcedFuzzer/IcedFuzzer.csproj)
- [src/csharp/Intel/README.md](src/csharp/Intel/README.md)
- [src/java/iced-x86/README.md](src/java/iced-x86/README.md)
- [src/java/iced-x86/pom.xml](src/java/iced-x86/pom.xml)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)

</details>



The Java implementation of iced-x86 is a complete port of the C# implementation, providing a high-performance x86/x64 instruction decoder, encoder, assembler, and formatter for Java developers. This document explains how the Java implementation is structured, built, and used. For information about other language implementations, see [Language Support](#1.3).

## Overview

The Java implementation offers all the core functionality of iced-x86 in pure Java code without relying on native libraries. It is designed to be compatible with Java 8 or later, making it suitable for a wide range of projects.

```mermaid
graph TD
    subgraph "Implementation Architecture"
        CSharp["C# Implementation"]
        Java["Java Implementation"]
        Rust["Rust Core Library"]
        JS["JavaScript (WASM)"]
        Python["Python Bindings"]
        Lua["Lua Bindings"]
    end
    
    CSharp -.->|"ported to"| Java
    Rust -.->|"shared design"| CSharp
    Rust -->|"binds to"| JS
    Rust -->|"binds to"| Python
    Rust -->|"binds to"| Lua
```

Unlike the JavaScript, Python, and Lua implementations which bind to the Rust core, the Java implementation is a complete port of the C# implementation. This means it's 100% Java code with no native dependencies.

Sources: [README.md:22](), [src/java/iced-x86/README.md:1-15]()

## Key Features

The Java implementation offers the following features:

| Feature | Description |
|---------|-------------|
| Decoder | Decodes x86/x64 instructions from byte arrays at >100 MB/s |
| Encoder | Encodes instructions back to bytes |
| Formatters | Formats instructions in MASM, NASM, Gas (AT&T), and Intel (XED) syntax |
| Code Assembler | Provides a fluent API for creating instructions |
| Instruction Info | Gets instruction info (read/written registers/memory/flags) |
| Block Encoder | Handles advanced encoding scenarios including branch fixing |

The implementation has been optimized for performance and memory efficiency:
- Small decoded instructions (only 40 bytes)
- The decoder doesn't allocate any memory during decoding
- 100% Java code for portability

Sources: [src/java/iced-x86/README.md:3-15]()

## Component Architecture

The Java implementation follows the same component design as the C# implementation, with equivalent classes for all major functionality:

```mermaid
graph TD
    subgraph "Core Components"
        Decoder["Decoder"]
        Instruction["Instruction"]
        Encoder["Encoder"]
        BlockEncoder["BlockEncoder"]
        CodeAssembler["CodeAssembler"]
        Formatter["Formatter"]
        InfoFactory["InstructionInfoFactory"]
    end
    
    Decoder -->|"decodes to"| Instruction
    Instruction -->|"encoded by"| Encoder
    Instruction -->|"analyzed by"| InfoFactory
    Instruction -->|"formatted by"| Formatter
    Encoder -->|"uses"| BlockEncoder
    CodeAssembler -->|"creates"| Instruction
```

The core components work together to provide a comprehensive solution for x86/x64 instruction processing:

- **Decoder**: Translates byte arrays into `Instruction` objects
- **Instruction**: Represents a decoded x86/x64 instruction
- **Encoder**: Translates `Instruction` objects back to bytes
- **BlockEncoder**: Provides advanced encoding capabilities for blocks of instructions with branch fixing
- **CodeAssembler**: Provides a fluent API for creating instructions
- **Formatter**: Converts instructions to human-readable assembly text in various syntax styles
- **InstructionInfoFactory**: Provides detailed information about instructions (used registers, memory, etc.)

Sources: [src/java/iced-x86/README.md:29-102](), [src/java/iced-x86/README.md:104-216]()

## Package Structure

The Java implementation organizes its code into the following packages:

```mermaid
graph TD
    subgraph "Package Hierarchy"
        Root["com.github.icedland.iced.x86"]
        Dec["com.github.icedland.iced.x86.dec"]
        Enc["com.github.icedland.iced.x86.enc"]
        Fmt["com.github.icedland.iced.x86.fmt"]
        Asm["com.github.icedland.iced.x86.asm"]
        Internal["com.github.icedland.iced.x86.internal"]
    end
    
    Root --> Dec
    Root --> Enc
    Root --> Fmt
    Root --> Asm
    Root --> Internal
    
    subgraph "Formatter Packages"
        MasmFmt["com.github.icedland.iced.x86.fmt.masm"]
        NasmFmt["com.github.icedland.iced.x86.fmt.nasm"]
        GasFmt["com.github.icedland.iced.x86.fmt.gas"]
        IntelFmt["com.github.icedland.iced.x86.fmt.intel"]
    end
    
    Fmt --> MasmFmt
    Fmt --> NasmFmt
    Fmt --> GasFmt
    Fmt --> IntelFmt
```

- **com.github.icedland.iced.x86**: Root package containing core classes like `Instruction`
- **com.github.icedland.iced.x86.dec**: Decoder classes
- **com.github.icedland.iced.x86.enc**: Encoder and block encoder classes
- **com.github.icedland.iced.x86.asm**: Assembler classes
- **com.github.icedland.iced.x86.fmt**: Base formatter classes and common formatter functionality
- **com.github.icedland.iced.x86.fmt.masm**: MASM formatter implementation
- **com.github.icedland.iced.x86.fmt.nasm**: NASM formatter implementation
- **com.github.icedland.iced.x86.fmt.gas**: GAS (AT&T) formatter implementation
- **com.github.icedland.iced.x86.fmt.intel**: Intel (XED) formatter implementation
- **com.github.icedland.iced.x86.internal**: Internal implementation details not meant for public use

Sources: [src/java/iced-x86/README.md:30-333]()

## Build and Release Process

The Java implementation uses Maven for building, testing, and packaging. The build process is automated through GitHub Actions workflows.

```mermaid
flowchart TD
    subgraph "Build and Release Process"
        Checkout["Checkout Repository"]
        SetupJava["Setup Java 8"]
        BuildJava["Build and Test\n./build/build-java"]
        UploadArtifacts["Upload Build Artifacts"]
        DeployMaven["Deploy to Maven Central"]
    end
    
    Checkout --> SetupJava
    SetupJava --> BuildJava
    BuildJava --> UploadArtifacts
    UploadArtifacts --> DeployMaven
```

The key components of the build process:

1. **Build and Test**:
   - Compiles the Java code using Maven
   - Runs JUnit tests to verify functionality
   - Builds on multiple operating systems (Linux, macOS, Windows)

2. **Release Process**:
   - Artifacts are signed with GPG
   - The signed artifacts are uploaded to Maven Central
   - Automatic Module Name is set to `com.github.icedland.iced.x86`

The pom.xml file configures the build to target Java 8, ensuring broad compatibility with different Java versions.

Sources: [.github/workflows/build.yml:84-107](), [.github/workflows/release.yml:56-86](), [src/java/iced-x86/pom.xml:61-185]()

## Usage Examples

### Decoding and Formatting Instructions

This example shows how to decode binary code into instructions and format them as assembly text:

```java
// Create a decoder for 64-bit code
Decoder decoder = new Decoder(64, codeBytes);
decoder.setIP(startAddress);

// Decode all instructions
ArrayList<Instruction> instructions = new ArrayList<>();
while (decoder.canDecode()) {
    instructions.add(decoder.decode());
}

// Format the instructions using NASM syntax
NasmFormatter formatter = new NasmFormatter();
formatter.getOptions().setDigitSeparator("`");
formatter.getOptions().setFirstOperandCharIndex(10);
StringOutput output = new StringOutput();

for (Instruction instr : instructions) {
    formatter.format(instr, output);
    System.out.println(output.toStringAndReset());
}
```

### Assembling Instructions

This example shows how to create instructions using the code assembler:

```java
// Create an assembler for 64-bit code
CodeAssembler assembler = new CodeAssembler(64);

// Create labels
CodeLabel label1 = assembler.createLabel();
CodeLabel data1 = assembler.createLabel();

// Add instructions
assembler.push(r15);
assembler.add(rax, r15);
assembler.mov(rax, mem_ptr(rax));
assembler.cmp(dword_ptr(rax, rcx, 8, 0x10), -1);
assembler.jne(label1);

// Add more instructions...
assembler.label(label1);
assembler.pop(r15);
assembler.ret();

// Assemble to bytes at specified address
ByteArrayOutputStream output = new ByteArrayOutputStream();
assembler.assemble(b -> output.write(b), baseAddress);
byte[] machineCode = output.toByteArray();
```

The Java implementation also provides examples for other use cases like:
- Using a symbol resolver
- Colorizing formatted text
- Moving code in memory (for hooking functions)
- Getting instruction information (read/written registers, memory, flags)

Sources: [src/java/iced-x86/README.md:30-102](), [src/java/iced-x86/README.md:104-216]()

## Integration

To use the Java implementation in your project, add the following Maven dependency:

```xml
<dependency>
    <groupId>io.github.icedland.iced</groupId>
    <artifactId>iced-x86</artifactId>
    <version>1.21.0</version>
</dependency>
```

For Gradle projects:

```groovy
implementation 'io.github.icedland.iced:iced-x86:1.21.0'
```

The library is published to Maven Central and requires Java 8 or later.

Sources: [src/java/iced-x86/pom.xml:7-9](), [src/java/iced-x86/README.md:1-15]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_16.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_16.txt)
- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_32.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_32.txt)
- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_64.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_64.txt)
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDef.cs](src/csharp/Intel/Generator/Tables/InstructionDef.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDefs.txt](src/csharp/Intel/Generator/Tables/InstructionDefs.txt)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerMultiByteNopTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerMultiByteNopTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerRegisterTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerRegisterTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests16.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests16.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests32.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests32.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTestsBase.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTestsBase.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs](src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs](src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/AssemblerMemoryOperand.cs](src/csharp/Intel/Iced/Intel/Assembler/AssemblerMemoryOperand.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs](src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InfoHandlerFlags.cs](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InfoHandlerFlags.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs)
- [src/rust/iced-x86/src/info/enums.rs](src/rust/iced-x86/src/info/enums.rs)
- [src/rust/iced-x86/src/info/factory.rs](src/rust/iced-x86/src/info/factory.rs)
- [src/rust/iced-x86/src/info/info_table.rs](src/rust/iced-x86/src/info/info_table.rs)

</details>



The Code Generation system in iced-x86 is responsible for automatically generating substantial portions of the codebase across all supported language implementations (C#, Rust, JavaScript, Python, Lua, and Java). This system ensures consistency and correctness across these implementations by generating code from a single authoritative source.

This page covers the design, implementation, and workflow of the code generation system. For information about the CodeAssembler API, which is a user-facing feature for programmatically creating x86 instructions, see [Code Assembler](#4.3).

## System Architecture

The code generation system reads instruction definitions from text files and generates various code artifacts including instruction information tables, assembler APIs, enumerations, and test cases.

```mermaid
graph TD
    subgraph "Source Data"
        InstructionDefs["InstructionDefs.txt"]
        RegisterDefs["Register Definitions"]
        OpCodeDefs["OpCode Definitions"]
        MemorySizeDefs["Memory Size Definitions"]
    end
    
    subgraph "Generator Components"
        Generator["C# Generator"]
        ASGen["AssemblerSyntaxGenerator"]
        EnumsGen["EnumsGenerator"]
        DefsReader["InstructionDefsReader"]
    end
    
    InstructionDefs --> DefsReader
    DefsReader --> Generator
    RegisterDefs --> Generator
    OpCodeDefs --> Generator
    MemorySizeDefs --> Generator
    
    Generator --> ASGen
    Generator --> EnumsGen
    
    subgraph "Generated Code"
        CSharpCode["C# Implementation"]
        RustCode["Rust Implementation"]
        PyCode["Python Bindings"]
        JSCode["JavaScript/WASM"]
        LuaCode["Lua Bindings"]
        JavaCode["Java Implementation"]
    end
    
    ASGen --> CSharpCode
    ASGen --> RustCode
    EnumsGen --> CSharpCode
    EnumsGen --> RustCode
    EnumsGen --> PyCode
    EnumsGen --> JSCode
    EnumsGen --> LuaCode
    EnumsGen --> JavaCode
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:17-47](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:17-47)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:20-65](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:20-65)

## Source Data

### Instruction Definitions

The primary source of data is the instruction definitions file (`InstructionDefs.txt`), which contains a structured definition of every x86 instruction supported by the library.

Here's an example of an instruction definition:

```
# Code: Add_rm8_r8
INSTRUCTION: 00 /r | ADD r/m8, r8 | INTEL8086
    ops: rw=rm r=reg | UInt8
    rflags: w=oszacp
    flags: lock xacquire xrelease
    gas: suffix=b
END
```

This defines:
- The instruction code (`Add_rm8_r8`)
- The encoding (`00 /r`)
- The mnemonic and operands (`ADD r/m8, r8`)
- The processor that introduced the instruction (`INTEL8086`)
- Operand access (`rw=rm r=reg`) - here register/memory operand is read and written, register operand is read
- Operand size (`UInt8`)
- Flags affected (`w=oszacp`) - writes to overflow, sign, zero, auxiliary carry, carry, and parity flags
- Instruction flags (`lock xacquire xrelease`) - supports lock prefix and xacquire/xrelease prefixes
- Assembler-specific information (`gas: suffix=b`) - Gas assembler uses 'b' suffix

Sources:
- [src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-70](src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-70)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:61-79](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:61-79)

## Generator Components

The code generation system consists of several key components that work together to parse the source data and generate code.

```mermaid
classDiagram
    class InstructionDefsReader {
        +Read(): InstructionDefs
        -ParseInstruction(): InstructionDef
        -ParseOperands(): OpCodeOperandKindDef[]
        -ParseFlags(): InstructionDefFlags
    }
    
    class AssemblerSyntaxGenerator {
        #defs: InstructionDef[]
        #regDefs: RegisterDef[]
        #Generate(): void
        #GenerateRegisters(): void
        #GenerateRegisterClasses(): void
        #GenerateMemorySizeFunctions(): void
        #GenerateOpCodes(): void
    }
    
    class CSharpAssemblerSyntaxGenerator {
        -GenerateCode(): void
        -GenerateDeclareDataCode(): void
        -GenerateTests(): void
    }
    
    class InstructionDef {
        +Code: EnumValue
        +Mnemonic: EnumValue
        +OpKindDefs: OpCodeOperandKindDef[]
        +Flags1: InstructionDefFlags1
        +Encoding: EncodingKind
    }
    
    AssemblerSyntaxGenerator <|-- CSharpAssemblerSyntaxGenerator
    AssemblerSyntaxGenerator --> InstructionDef : uses
    InstructionDefsReader --> InstructionDef : creates
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:17-96](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:17-96)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:16-37](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:16-37)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:20-127](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:20-127)

### InstructionDefsReader

This component reads and parses the instruction definitions from `InstructionDefs.txt`. It builds internal structures that represent the instructions, their operands, and other properties.

Key features:
- Parses the instruction encoding
- Processes operand definitions
- Handles instruction flags and attributes
- Builds data structures used by other generator components

Sources:
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:127-190](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:127-190)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:390-450](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:390-450)

### AssemblerSyntaxGenerator

This is the base class for all assembler syntax generators. It processes the instruction definitions and generates code for the assembler API.

Key methods:
- `GenerateRegisters()`: Generates register definitions
- `GenerateRegisterClasses()`: Generates register class implementations
- `GenerateMemorySizeFunctions()`: Generates functions for memory operand sizes
- `GenerateOpCodes()`: Generates methods for each instruction

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:208-218](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:208-218)
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:270-448](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:270-448)

### Language-Specific Generators

The system includes language-specific generators that extend the base `AssemblerSyntaxGenerator`:

- `CSharpAssemblerSyntaxGenerator`: Generates C# code for the assembler

These generators handle the specifics of each language's syntax and features.

Sources:
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:16-29](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:16-29)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:380-414](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:380-414)

## Generated Code

The code generation system produces various types of code for different languages:

### 1. Assembler API

For C#, the generator produces `Assembler.g.cs`, which implements the assembler API for creating x86 instructions.

Example of generated code:

```csharp
/// <summary>add instruction.<br/>
/// <br/>
/// <c>ADD r/m8, r8</c><br/>
/// <br/>
/// <c>00 /r</c><br/>
/// <br/>
/// <c>8086+</c><br/>
/// <br/>
/// <c>16/32/64-bit</c></summary>
public void add(AssemblerRegister8 dst, AssemblerRegister8 src) {
    AddInstruction(Instruction.Create(Code.Add_rm8_r8, dst, src));
}
```

The assembler API includes methods for every x86 instruction, with overloads for different operand types.

Sources:
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs:215-218](src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs:215-218)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:647-675](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:647-675)

### 2. Instruction Information Tables

The generator produces instruction information tables for different languages, which contain data about each instruction's properties.

For Rust:
```rust
pub(crate) static TABLE: [(u32, u32); 4936] = [
    (0x0000_0000, 0x0090_0000),// INVALID
    (0x0000_0000, 0x0090_0000),// DeclareByte
    (0x0000_0000, 0x0090_0000),// DeclareWord
    // ...
];
```

For C#:
```csharp
internal static readonly uint[] Data = new uint[9872] {
    0x00000000, 0x00900000,// INVALID
    0x00000000, 0x00900000,// DeclareByte
    0x00000000, 0x00900000,// DeclareWord
    // ...
};
```

These tables encode information about each instruction, such as:
- Flags affected
- Operand access (read/write)
- Implicit registers used
- Flow control behavior

Sources:
- [src/rust/iced-x86/src/info/info_table.rs:7-25](src/rust/iced-x86/src/info/info_table.rs:7-25)
- [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs:11-21](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs:11-21)

### 3. Test Code

The generator produces test code to verify the correctness of the assembler implementation.

```csharp
[Fact]
public void add_r8_r8() {
    TestAssembler(c => c.add(dl, bl), Instruction.Create(Code.Add_rm8_r8, Register.DL, Register.BL));
}

[Fact]
public void add_m_r8() {
    TestAssembler(c => c.add(__byte_ptr[rcx], bl), Instruction.Create(Code.Add_rm8_r8, 
        new MemoryOperand(Register.RCX, Register.None, 1, 0x0, 0, false, Register.None), Register.BL));
}
```

The tests cover all instructions and operand combinations, ensuring that the assembler API works correctly.

Sources:
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs:214-222](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs:214-222)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:454-487](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:454-487)

## Code Generation Process

The code generation process involves several steps, from reading the source data to producing the final code files.

```mermaid
sequenceDiagram
    participant Generator
    participant Reader as "InstructionDefsReader"
    participant ASG as "AssemblerSyntaxGen"
    participant FileSystem
    
    Generator->>Reader: Read instruction definitions
    Reader->>Generator: Return parsed definitions
    Generator->>ASG: Initialize with definitions
    
    ASG->>ASG: GenerateRegisters()
    ASG->>ASG: GenerateRegisterClasses()
    ASG->>ASG: GenerateMemorySizeFunctions()
    ASG->>ASG: GenerateOpCodes()
    
    ASG->>FileSystem: Write assembler code
    ASG->>FileSystem: Write test code
    Generator->>FileSystem: Write instruction info tables
    Generator->>FileSystem: Write enumerations
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:212-218](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:212-218)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:380-414](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:380-414)

## Handling Complexity

The code generation system handles various complexities inherent in the x86 instruction set:

### 1. Different Encoding Formats

The system handles different instruction encoding formats:
- Legacy encoding
- VEX encoding (for AVX instructions)
- EVEX encoding (for AVX-512 instructions)

```mermaid
graph TD
    subgraph "Instruction Encodings"
        Legacy["Legacy Format"]
        VEX["VEX Format (AVX)"]
        EVEX["EVEX Format (AVX-512)"]
    end
    
    subgraph "OpCode Selection"
        Selector["OpCodeSelector"]
    end
    
    Legacy --> Selector
    VEX --> Selector
    EVEX --> Selector
    
    subgraph "Generated Code"
        Method["Assembler Method"]
    end
    
    Selector --> Method
```

The generator includes logic for selecting the appropriate encoding based on the instruction, operands, and assembler preferences.

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:284-294](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:284-294)
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:713-723](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:713-723)

### 2. Different Operand Types

The generator handles various operand types and their combinations:

| Operand Type  | Example                 | Generated Method                              |
|---------------|-------------------------|-----------------------------------------------|
| Register      | `ADD rax, rcx`          | `add(AssemblerRegister64, AssemblerRegister64)` |
| Memory        | `ADD [rax], rcx`        | `add(AssemblerMemoryOperand, AssemblerRegister64)` |
| Immediate     | `ADD rax, 5`            | `add(AssemblerRegister64, int)`               |
| Branch Target | `JMP label`             | `jmp(Label)`                                  |

The system also handles special cases like:
- Immediate operands of different sizes
- Sign-extended immediates
- Memory operands with different addressing modes
- Broadcasting (for SIMD instructions)

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:452-491](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:452-491)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:542-632](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:542-632)

### 3. Different Bitness Modes

The system generates code that works correctly in all x86 bitness modes:
- 16-bit
- 32-bit
- 64-bit

```mermaid
graph TD
    subgraph "Bitness Detection"
        Detect["InstructionBitnessDetector"]
        OpCodeSelector["OpCodeSelector"]
    end
    
    subgraph "Test Generation"
        Test16["AssemblerTests16.g.cs"]
        Test32["AssemblerTests32.g.cs"]
        Test64["AssemblerTests64.g.cs"]
    end
    
    Detect --> OpCodeSelector
    OpCodeSelector --> Test16
    OpCodeSelector --> Test32
    OpCodeSelector --> Test64
```

The generator includes logic for detecting the bitness supported by each instruction and generating appropriate code and tests.

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:790-833](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:790-833)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:450-453](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:450-453)

## Generation of Instruction Information

An important part of the generation process is creating instruction information tables that encode details about each instruction's behavior.

```mermaid
graph TD
    InstructionDef["InstructionDef"]
    InfoGenerator["InstructionInfoGenerator"]
    InfoTable["Instruction Info Table"]
    
    subgraph "Information Types"
        FlagsInfo["Flags Affected"]
        OperandAccess["Operand Access (R/W)"]
        ImplicitRegs["Implicit Registers"]
        FlowControl["Flow Control Type"]
    end
    
    InstructionDef --> InfoGenerator
    FlagsInfo --> InfoGenerator
    OperandAccess --> InfoGenerator
    ImplicitRegs --> InfoGenerator
    FlowControl --> InfoGenerator
    
    InfoGenerator --> InfoTable
    
    subgraph "Runtime Usage"
        InfoTable --> InstructionInfoFactory["InstructionInfoFactory"]
        InstructionInfoFactory --> InstructionInfo["InstructionInfo"]
    end
```

The generated instruction information is used at runtime by components like the `InstructionInfoFactory` to provide detailed information about each instruction.

Sources:
- [src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs:36-70](src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs:36-70)
- [src/rust/iced-x86/src/info/factory.rs:54-80](src/rust/iced-x86/src/info/factory.rs:54-80)

## Benefits of Code Generation

The code generation approach provides several key benefits:

1. **Consistency**: Ensures all language implementations share the same behavior and capabilities
2. **Maintenance**: Centralizes changes to a single source, simplifying updates and bug fixes
3. **Correctness**: Generates comprehensive tests that verify implementation correctness
4. **Completeness**: Makes it easier to support the full x86 instruction set across all languages

This is especially valuable for the x86 instruction set, which is extremely large (thousands of instructions) and complex (with many encoding variants and special cases).

## Conclusion

The code generation system is a fundamental part of the iced-x86 project infrastructure. By generating code from a single source of truth, it ensures consistency across multiple language implementations while handling the complexity of the x86 instruction set.

This approach enables the project to support a wide range of languages and platforms while maintaining high quality and correctness standards. It also provides a solid foundation for adding new instructions and features as the x86 architecture continues to evolve.

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDefs.txt](src/csharp/Intel/Generator/Tables/InstructionDefs.txt)

---

# Page: Instruction Definitions

# Instruction Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/UnitTests/Intel/Encoder/OpCodeInfos.txt](src/UnitTests/Intel/Encoder/OpCodeInfos.txt)
- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_16.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_16.txt)
- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_32.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_32.txt)
- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_64.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_64.txt)
- [src/csharp/Intel/Generator/Tables/InstructionDef.cs](src/csharp/Intel/Generator/Tables/InstructionDef.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDefs.txt](src/csharp/Intel/Generator/Tables/InstructionDefs.txt)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs)
- [src/csharp/Intel/Iced/Intel/Code.g.cs](src/csharp/Intel/Iced/Intel/Code.g.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/OpCodeInfoData.g.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/OpCodeInfoData.g.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs](src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InfoHandlerFlags.cs](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InfoHandlerFlags.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs)
- [src/rust/iced-x86/src/encoder/op_code_data.rs](src/rust/iced-x86/src/encoder/op_code_data.rs)
- [src/rust/iced-x86/src/info/enums.rs](src/rust/iced-x86/src/info/enums.rs)
- [src/rust/iced-x86/src/info/factory.rs](src/rust/iced-x86/src/info/factory.rs)
- [src/rust/iced-x86/src/info/info_table.rs](src/rust/iced-x86/src/info/info_table.rs)

</details>



This page explains how x86 instruction definitions are specified in the iced-x86 codebase and how they form the foundation for instruction encoding, decoding, and information retrieval across all language implementations. For information about creating instructions programmatically, see [Code Assembler](#4.3).

## Overview

The iced-x86 library relies on a centralized definition of x86 instructions to ensure consistency across its components (decoder, encoder, formatter) and language implementations (Rust, C#, JavaScript, etc.). These definitions are stored in a text-based format that is processed by code generators to produce the data tables and constants used throughout the codebase.

```mermaid
flowchart TD
    subgraph "Instruction Definition System"
        InstrDefs["InstructionDefs.txt"]
        Reader["InstructionDefsReader"]
        CodeGen["Code Generator"]
        Tables["Generated Tables"]
    end
    
    InstrDefs -->|"parsed by"| Reader
    Reader -->|"provides to"| CodeGen
    CodeGen -->|"generates"| Tables
    
    subgraph "Language Implementations"
        Rust["Rust Tables"]
        CSharp["C# Tables"]
        JS["JavaScript Tables"]
        Python["Python Tables"]
    end
    
    Tables -->|"exported to"| Rust
    Tables -->|"exported to"| CSharp
    Tables -->|"exported to"| JS
    Tables -->|"exported to"| Python
    
    subgraph "Runtime Components"
        Decoder["Decoder"]
        Encoder["Encoder"]
        InfoFactory["InstructionInfoFactory"]
        Formatter["Formatter"]
    end
    
    Rust -.->|"used by"| Decoder
    Rust -.->|"used by"| Encoder
    Rust -.->|"used by"| InfoFactory
    Rust -.->|"used by"| Formatter
```

Sources: [src/csharp/Intel/Generator/Tables/InstructionDefs.txt:1-1306](src/csharp/Intel/Generator/Tables/InstructionDefs.txt:1-1306), [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:19-64](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:19-64)

## Definition Format

Instruction definitions are stored in a text file with a specific format. Each instruction definition begins with an `INSTRUCTION:` line and ends with an `END` line. Between these markers, various attributes of the instruction are specified.

```mermaid
graph TD
    subgraph "Instruction Definition Structure"
        Header["INSTRUCTION: opcode | assembly syntax | CPU support"]
        Attributes["Attributes (sections)"]
        End["END"]
    end

    subgraph "Attribute Types"
        Mnemonic["mnemonic: instruction name"]
        Operands["ops: operand types and access"]
        RFlags["rflags: CPU flag effects"]
        Flags["flags: instruction characteristics"]
        Formatting["formatting options for assemblers"]
    end

    Header --> Attributes
    Attributes --> End
    Attributes --> Mnemonic
    Attributes --> Operands
    Attributes --> RFlags
    Attributes --> Flags
    Attributes --> Formatting
```

Here's a simplified example of an instruction definition:

```
INSTRUCTION: 00 /r | ADD r/m8, r8 | INTEL8086
    mnemonic: ADD
    ops: rw=rm r=reg | UInt8
    rflags: w=oszacp
    flags: lock xacquire xrelease
    gas: suffix=b
END
```

Sources: [src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-94](src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-94), [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:335-638](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:335-638)

### Header Section

The header line has the format:

```
INSTRUCTION: opcode-string | assembly-string | CPU-support
```

- **opcode-string**: Specifies the instruction opcode and encoding (e.g., `00 /r`)
- **assembly-string**: Shows the instruction's assembly syntax (e.g., `ADD r/m8, r8`)
- **CPU-support**: Indicates which CPU first introduced the instruction (e.g., `INTEL8086`)

Sources: [src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-66](src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-66), [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:347-350](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:347-350)

### Key Attributes

1. **mnemonic**: The instruction mnemonic (e.g., `ADD`, `MOV`, `JMP`)
   ```
   mnemonic: ADD
   ```

2. **code-mnemonic**: Optional alternative mnemonic used in Code enum values
   ```
   code-mnemonic: DeclareByte
   ```

3. **ops**: Operand specification, including access modes (read/write) and types
   ```
   ops: rw=rm r=reg | UInt8
   ```
   - `rw=rm`: First operand is a read-write memory or register operand
   - `r=reg`: Second operand is a read-only register operand
   - `UInt8`: Operand size is 8 bits

4. **rflags**: CPU flags affected by the instruction
   ```
   rflags: w=oszacp
   ```
   - `w=oszacp`: Writes to Overflow, Sign, Zero, Auxiliary, Carry, and Parity flags
   - Other modes include `r=` (read), `u=` (undefined), `0=` (cleared), `1=` (set)

5. **flags**: Various instruction characteristics
   ```
   flags: lock xacquire xrelease
   ```
   - Supports `LOCK` prefix
   - Supports `XACQUIRE` and `XRELEASE` prefixes
   - Other flags include mode support (`16`, `32`, `64`), privilege level (`cpl0`-`cpl3`), etc.

6. **Formatter-specific attributes**: Options for different assembly syntax formatters
   ```
   gas: suffix=b
   intel: flags=force-size=default
   masm: flags=force-size=default
   nasm: sx-push-imm8
   ```

Sources: [src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-94](src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-94), [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:425-625](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:425-625)

## Parsing and Processing

The `InstructionDefsReader` class is responsible for reading and parsing instruction definitions from the text file. It converts the text-based definitions into `InstructionDef` objects that can be used for code generation.

```mermaid
flowchart TD
    subgraph "Parsing Process"
        ReadFile["Read Definition File"]
        ParseDefs["Parse Each Definition"]
        CreateObj["Create InstructionDef Objects"]
        Validate["Validate Definitions"]
        Sort["Sort Definitions"]
    end
    
    ReadFile --> ParseDefs
    ParseDefs --> CreateObj
    CreateObj --> Validate
    Validate --> Sort
    
    subgraph "Error Handling"
        DetectErr["Detect Errors"]
        ReportErr["Report Error Messages"]
        SkipErr["Skip Invalid Definitions"]
    end
    
    ParseDefs -->|"errors"| DetectErr
    DetectErr --> ReportErr
    ReportErr --> SkipErr
    SkipErr -->|"continue"| ParseDefs
    
    subgraph "Components"
        ParseOpcode["Parse Opcode String"]
        ParseInstr["Parse Instruction String"]
        ParseFlags["Parse Flags"]
        ParseOperands["Parse Operands"]
        ParseRFlags["Parse RFlags"]
        ParseImplied["Parse Implied Accesses"]
    end
    
    ParseDefs --> ParseOpcode
    ParseDefs --> ParseInstr
    CreateObj --> ParseFlags
    CreateObj --> ParseOperands
    CreateObj --> ParseRFlags
    CreateObj --> ParseImplied
```

Sources: [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:243-323](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:243-323)

The parsing process involves several key steps:

1. **Reading the file**: The file is read line by line, and each instruction definition block is identified.
2. **Parsing headers**: The opcode string, assembly syntax, and CPU support are extracted.
3. **Parsing attributes**: Each attribute line is parsed and converted to the appropriate internal representation.
4. **Validation**: The definitions are validated for correctness and consistency.
5. **Error handling**: Any errors during parsing are collected and reported.
6. **Sorting**: The instruction definitions are sorted by their assigned Code enum values.

Sources: [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:335-638](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:335-638)

## Code Generation System

The parsed instruction definitions are used by the code generator to produce various tables and enums that are used throughout the codebase.

```mermaid
flowchart TD
    subgraph "Code Generation Process"
        InstrDefs["Parsed Instruction Definitions"]
        GenCode["Code Generator"]
        
        subgraph "Generated Artifacts"
            CodeEnum["Code Enum"]
            InfoTable["Instruction Info Table"]
            OpAccess["Operation Access Tables"]
            EncoderTables["Encoder Tables"]
            DecoderTables["Decoder Tables"]
        end
    end
    
    InstrDefs --> GenCode
    GenCode --> CodeEnum
    GenCode --> InfoTable
    GenCode --> OpAccess
    GenCode --> EncoderTables
    GenCode --> DecoderTables
    
    subgraph "Language Implementations"
        RustCode["Rust Implementation"]
        CSharpCode["C# Implementation"]
        JSCode["JavaScript Implementation"]
        PythonCode["Python Implementation"]
    end
    
    CodeEnum -->|"exported to"| RustCode
    CodeEnum -->|"exported to"| CSharpCode
    CodeEnum -->|"exported to"| JSCode
    CodeEnum -->|"exported to"| PythonCode
    
    InfoTable -->|"exported to"| RustCode
    InfoTable -->|"exported to"| CSharpCode
    InfoTable -->|"exported to"| JSCode
    InfoTable -->|"exported to"| PythonCode
```

Sources: [src/rust/iced-x86/src/info/info_table.rs:7-234](src/rust/iced-x86/src/info/info_table.rs:7-234), [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs:11-235](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs:11-235)

### Generated Artifacts

1. **Code Enum**: Contains values for every unique instruction, used to identify instructions throughout the codebase
   - Example: `Code.Add_rm8_r8`, `Code.Xor_r32_rm32`

2. **Instruction Info Tables**: Contain encoded information about instructions, including:
   - Flag access (read, write, undefined, etc.)
   - Implicit register and memory accesses
   - Operand access modes
   - CPU modes and privilege levels

3. **Operation Access Tables**: Define how instructions access operands (read, write, read-write, etc.)
   - Used by the `InstructionInfoFactory` to determine register and memory access information

4. **Encoder Tables**: Contain information needed for encoding instructions
   - Opcode bytes, prefixes, allowed operand types, etc.

5. **Decoder Tables**: Contain information needed for decoding instruction bytes
   - Opcode maps, operand decoding rules, etc.

Sources: [src/csharp/Intel/Iced/Intel/Code.g.cs:10-30](src/csharp/Intel/Iced/Intel/Code.g.cs:10-30), [src/rust/iced-x86/src/info/info_table.rs:7-50](src/rust/iced-x86/src/info/info_table.rs:7-50), [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InfoHandlerFlags.cs:9-25](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InfoHandlerFlags.cs:9-25)

## Instruction Information Factory

The `InstructionInfoFactory` is a core component that uses the generated instruction information tables to provide detailed information about instructions at runtime. It analyzes instructions and reports how they access registers and memory.

```mermaid
flowchart TD
    subgraph "Instruction Info Factory Components"
        subgraph "Input"
            Instruction["Instruction Object"]
            Options["Information Options"]
        end
        
        subgraph "Processing"
            RetrieveInfo["Retrieve Info from Tables"]
            AnalyzeOperands["Analyze Operands"]
            AnalyzeImplicit["Analyze Implicit Accesses"]
            AnalyzeFlags["Analyze Flag Accesses"]
        end
        
        subgraph "Output"
            RegAccess["Register Accesses"]
            MemAccess["Memory Accesses"]
            FlagAccess["Flag Accesses"]
            InstrInfo["InstructionInfo Object"]
        end
    end
    
    Instruction --> RetrieveInfo
    Options --> RetrieveInfo
    RetrieveInfo --> AnalyzeOperands
    AnalyzeOperands --> AnalyzeImplicit
    AnalyzeImplicit --> AnalyzeFlags
    
    AnalyzeOperands --> RegAccess
    AnalyzeOperands --> MemAccess
    AnalyzeFlags --> FlagAccess
    
    RegAccess --> InstrInfo
    MemAccess --> InstrInfo
    FlagAccess --> InstrInfo
```

Sources: [src/rust/iced-x86/src/info/factory.rs:157-269](src/rust/iced-x86/src/info/factory.rs:157-269), [src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs:73-177](src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs:73-177)

The `InstructionInfoFactory` works as follows:

1. **Retrieves information from tables**: Uses the instruction's `Code` value to look up encoded information in the generated tables.
2. **Analyzes operands**: Examines each operand to determine its access mode (read, write, etc.) and associated registers or memory.
3. **Analyzes implicit accesses**: Identifies registers and memory that are implicitly accessed by the instruction.
4. **Builds register access list**: Creates a list of all registers accessed by the instruction, their access modes, and sizes.
5. **Builds memory access list**: Creates a list of all memory locations accessed by the instruction, including segment, base, index, and scale information.

Sources: [src/rust/iced-x86/src/info/factory.rs:276-336](src/rust/iced-x86/src/info/factory.rs:276-336), [src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs:205-295](src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs:205-295)

## Relationship to Other Components

Instruction definitions form the foundation for multiple components in the iced-x86 codebase:

```mermaid
flowchart TD
    subgraph "Core Definition"
        InstrDefs["Instruction Definitions"]
    end
    
    subgraph "Generated Components"
        CodeEnum["Code Enum"]
        InfoTables["Info Tables"]
        EncoderTables["Encoder Tables"]
        DecoderTables["Decoder Tables"]
        FormatterTables["Formatter Tables"]
    end
    
    InstrDefs -->|"generates"| CodeEnum
    InstrDefs -->|"generates"| InfoTables
    InstrDefs -->|"generates"| EncoderTables
    InstrDefs -->|"generates"| DecoderTables
    InstrDefs -->|"generates"| FormatterTables
    
    subgraph "Runtime Components"
        Decoder["Decoder"]
        Encoder["Encoder"]
        BlockEncoder["Block Encoder"]
        InfoFactory["Instruction Info Factory"]
        Formatter["Formatter"]
        CodeAssembler["Code Assembler"]
    end
    
    DecoderTables -->|"used by"| Decoder
    EncoderTables -->|"used by"| Encoder
    EncoderTables -->|"used by"| BlockEncoder
    InfoTables -->|"used by"| InfoFactory
    FormatterTables -->|"used by"| Formatter
    CodeEnum -->|"used by"| CodeAssembler
    EncoderTables -->|"used by"| CodeAssembler
```

Sources: [src/rust/iced-x86/src/info/factory.rs:162-164](src/rust/iced-x86/src/info/factory.rs:162-164), [src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs:77-81](src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs:77-81)

The instruction definitions impact:

1. **Decoder**: Determines how bytes are interpreted as instructions
2. **Encoder**: Determines how instructions are converted back to bytes
3. **Instruction Info Factory**: Provides detailed information about instructions
4. **Formatter**: Controls how instructions are formatted in different assembly syntaxes
5. **Code Assembler**: Determines the valid instructions that can be created

## Example: The Anatomy of an Instruction Definition

Let's examine a real instruction definition for the `ADD r/m8, r8` instruction:

```
# Code: Add_rm8_r8
INSTRUCTION: 00 /r | ADD r/m8, r8 | INTEL8086
	ops: rw=rm r=reg | UInt8
	rflags: w=oszacp
	flags: lock xacquire xrelease
	gas: suffix=b
END
```

This definition specifies:

1. **Code enum value**: `Add_rm8_r8`
2. **Opcode**: `00 /r` (basic opcode 00 with a ModR/M byte using the reg field)
3. **Assembly syntax**: `ADD r/m8, r8` (ADD instruction with 8-bit register/memory and 8-bit register operands)
4. **CPU support**: `INTEL8086` (introduced in the Intel 8086 processor)
5. **Operands**: 
   - First operand (`rm`): read-write, can be register or memory, 8 bits
   - Second operand (`reg`): read-only, must be register, 8 bits
6. **RFLAGS**: Writes to the OSZACP flags (Overflow, Sign, Zero, Auxiliary, Carry, Parity)
7. **Flags**: Supports LOCK, XACQUIRE, and XRELEASE prefixes
8. **GAS formatter**: Adds a 'b' suffix when formatting in GAS (GNU Assembler) syntax

Sources: [src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-70](src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-70)

## Table Schema for Generated Instruction Information

The generated instruction information tables store encoded data for each instruction. Here's a simplified view of the table structure:

| Field | Description | Example |
|-------|-------------|---------|
| **Code Value** | Enum value for the instruction | `Add_rm8_r8` (5) |
| **Flags1** | Encodes operand access, flag access, etc. | `0x0006_6036` |
| **Flags2** | Encodes CPU mode, encoding kind, etc. | `0x0000_0000` |
| **Mnemonic** | The instruction mnemonic | `ADD` |
| **Op Types** | Operand types and sizes | `r/m8, r8` |
| **CPU Support** | CPU generation that introduced the instruction | `INTEL8086` |

Sources: [src/rust/iced-x86/src/info/info_table.rs:13-16](src/rust/iced-x86/src/info/info_table.rs:13-16), [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs:16-20](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs:16-20)

## Conclusion

Instruction definitions are a fundamental part of the iced-x86 library, providing a centralized source of truth for x86 instruction information. By defining instructions in a structured text format and generating code from these definitions, the library ensures consistency across multiple components and language implementations while maintaining a maintainable codebase.

The instruction definition system enables:

1. **Consistency**: All components work with the same instruction definitions
2. **Maintainability**: Changes to instruction definitions are automatically propagated to all components
3. **Multi-language support**: Generated code is exported to all supported language implementations
4. **Extensibility**: New instructions can be added by simply adding new definitions

---

# Page: Assembler Generation

# Assembler Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/Assembler/Rust/RustAssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/Rust/RustAssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/RustConstants.cs](src/csharp/Intel/Generator/RustConstants.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerMultiByteNopTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerMultiByteNopTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerRegisterTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerRegisterTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests16.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests16.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests32.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests32.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTestsBase.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTestsBase.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs](src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs](src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/AssemblerMemoryOperand.cs](src/csharp/Intel/Iced/Intel/Assembler/AssemblerMemoryOperand.cs)
- [src/rust/iced-x86/src/code_asm.rs](src/rust/iced-x86/src/code_asm.rs)
- [src/rust/iced-x86/src/code_asm/asm_traits.rs](src/rust/iced-x86/src/code_asm/asm_traits.rs)
- [src/rust/iced-x86/src/code_asm/code_asm_methods.rs](src/rust/iced-x86/src/code_asm/code_asm_methods.rs)
- [src/rust/iced-x86/src/code_asm/fn_asm_impl.rs](src/rust/iced-x86/src/code_asm/fn_asm_impl.rs)
- [src/rust/iced-x86/src/code_asm/fn_asm_pub.rs](src/rust/iced-x86/src/code_asm/fn_asm_pub.rs)
- [src/rust/iced-x86/src/code_asm/mem.rs](src/rust/iced-x86/src/code_asm/mem.rs)
- [src/rust/iced-x86/src/code_asm/op_state.rs](src/rust/iced-x86/src/code_asm/op_state.rs)
- [src/rust/iced-x86/src/code_asm/reg.rs](src/rust/iced-x86/src/code_asm/reg.rs)
- [src/rust/iced-x86/src/code_asm/registers.rs](src/rust/iced-x86/src/code_asm/registers.rs)
- [src/rust/iced-x86/src/code_asm/tests/instr16.rs](src/rust/iced-x86/src/code_asm/tests/instr16.rs)
- [src/rust/iced-x86/src/code_asm/tests/instr32.rs](src/rust/iced-x86/src/code_asm/tests/instr32.rs)
- [src/rust/iced-x86/src/code_asm/tests/instr64.rs](src/rust/iced-x86/src/code_asm/tests/instr64.rs)
- [src/rust/iced-x86/src/code_asm/tests/mod.rs](src/rust/iced-x86/src/code_asm/tests/mod.rs)

</details>



The Assembler Generation system is responsible for creating the fluent API code that allows users to write assembly language instructions programmatically in various programming languages. This component automatically generates language-specific code that lets developers write assembly instructions with natural syntax like `assembler.add(eax, ecx)` instead of manually creating instruction objects. For information about how to use the generated assembler API, see [Code Assembler](#4.3).

## System Overview

The Assembler Generation system takes instruction definitions from a central source and produces language-specific code that allows for a consistent developer experience across languages. It generates register definitions, memory operand handling, instruction methods, and corresponding test cases.

```mermaid
graph TD
    subgraph "Input Definitions"
        InstructionDefs["InstructionDefs.txt"]
        RegisterDefs["Register Definitions"]
        MemorySizeDefs["Memory Size Definitions"]
    end

    subgraph "Generator Components"
        AssemblerSyntaxGenerator["AssemblerSyntaxGenerator (Base)"]
        CSharpGenerator["CSharpAssemblerSyntaxGenerator"]
        RustGenerator["RustAssemblerSyntaxGenerator"]
    end
    
    subgraph "Generated C# Code"
        CSharpRegisters["AssemblerRegisters.g.cs"]
        CSharpRegisterClasses["AssemblerRegister.g.cs"]
        CSharpMemoryOperands["AssemblerRegisters2.g.cs"]
        CSharpAssembler["Assembler.g.cs"]
        CSharpTests["AssemblerTestsXX.g.cs"]
    end
    
    subgraph "Generated Rust Code"
        RustRegisters["registers.rs"]
        RustMemoryOperands["mem.rs"]
        RustAssemblerMethods["fn_asm_impl.rs"]
        RustTests["tests/instrXX.rs"]
    end

    InstructionDefs --> AssemblerSyntaxGenerator
    RegisterDefs --> AssemblerSyntaxGenerator
    MemorySizeDefs --> AssemblerSyntaxGenerator
    
    AssemblerSyntaxGenerator --> CSharpGenerator
    AssemblerSyntaxGenerator --> RustGenerator
    
    CSharpGenerator --> CSharpRegisters
    CSharpGenerator --> CSharpRegisterClasses
    CSharpGenerator --> CSharpMemoryOperands
    CSharpGenerator --> CSharpAssembler
    CSharpGenerator --> CSharpTests
    
    RustGenerator --> RustRegisters
    RustGenerator --> RustMemoryOperands
    RustGenerator --> RustAssemblerMethods
    RustGenerator --> RustTests
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:16-217]()
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:15-64]()
- [src/csharp/Intel/Generator/Assembler/Rust/RustAssemblerSyntaxGenerator.cs:16-37]()

## Architecture Components

### Base Generator

The `AssemblerSyntaxGenerator` is the abstract base class that defines the common functionality for all language-specific generators. It provides methods for analyzing instruction definitions, grouping similar instructions, and determining how to generate the appropriate code.

```mermaid
classDiagram
    class AssemblerSyntaxGenerator {
        #GenTypes genTypes
        #InstructionDef[] defs
        #RegisterDef[] regDefs
        #MemorySizeDef[] memDefs
        #Dictionary~GroupKey, OpCodeInfoGroup~ groups
        #RegisterClassInfo[] regClasses
        #MemorySizeFuncInfo[] memSizeFnInfos
        +Generate()
        #GenerateRegisters()
        #GenerateRegisterClasses()
        #GenerateMemorySizeFunctions()
        #Generate(Dictionary, OpCodeInfoGroup[])
        -GenerateOpCodes()
        -BuildSelectorGraph()
    }
    
    class CSharpAssemblerSyntaxGenerator {
        -IdentifierConverter idConverter
        -CSharpDocCommentWriter docWriter
        -EnumType registerType
        -EnumType memoryOperandSizeType
        +GenerateRegisters()
        +GenerateRegisterClasses()
        +GenerateMemorySizeFunctions()
        +Generate(Dictionary, OpCodeInfoGroup[])
        -GenerateCode()
        -GenerateTests()
    }
    
    class RustAssemblerSyntaxGenerator {
        -IdentifierConverter idConverter
        -EnumType registerType
        -EnumType memoryOperandSizeType
        +GenerateRegisters()
        +GenerateRegisterClasses()
        +GenerateMemorySizeFunctions()
        +Generate(Dictionary, OpCodeInfoGroup[])
    }
    
    AssemblerSyntaxGenerator <|-- CSharpAssemblerSyntaxGenerator
    AssemblerSyntaxGenerator <|-- RustAssemblerSyntaxGenerator
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:17-259]()
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:16-64]()
- [src/csharp/Intel/Generator/Assembler/Rust/RustAssemblerSyntaxGenerator.cs:18-38]()

### Key Data Structures

The generation system uses several important data structures to process and organize instruction information:

1. **GroupKey and OpCodeInfoGroup**: Group related instructions based on mnemonic and signature
2. **RegisterClassInfo**: Information about register classes (GPR8, GPR16, GPR32, XMM, YMM, etc.)
3. **MemorySizeFuncInfo**: Information about memory operand sizes and their formatting
4. **RenderArg**: Represents instruction method arguments for code generation

```mermaid
graph TD
    subgraph "Instruction Organization"
        Instructions["Instruction Definitions"]
        Groups["OpCodeInfoGroups"]
        GroupKeys["GroupKeys"]
        OpCodeNodes["OpCodeNodes"]
        OpCodeSelectors["OpCodeSelectors"]
    end
    
    subgraph "Register Organization"
        RegisterClasses["RegisterClassInfo"]
        RegisterKinds["Register Kinds"]
        RegisterDefinitions["Register Definitions"]
    end
    
    subgraph "Memory Operand Organization"
        MemSizeFuncs["MemorySizeFuncInfo"]
        MemSizes["Memory Sizes"]
        MemOperands["Memory Operands"]
    end
    
    Instructions -->|"grouped by"| GroupKeys
    GroupKeys -->|"create"| Groups
    Groups -->|"build selector graph"| OpCodeNodes
    OpCodeNodes -->|"contains"| OpCodeSelectors
    
    RegisterDefinitions -->|"classified into"| RegisterKinds
    RegisterKinds -->|"mapped to"| RegisterClasses
    
    MemSizes -->|"mapped to"| MemSizeFuncs
    MemSizeFuncs -->|"used to create"| MemOperands
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:22-245]()
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:116-204]()
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:529-635]()

## Code Generation Process

The code generation process follows several distinct stages:

### 1. Register Generation

The system generates register-related code first, creating the register constants, classes, and methods that allow for working with registers in a type-safe manner.

For C#, this includes:
- `AssemblerRegisters` class with static register fields
- `AssemblerRegister8`, `AssemblerRegister16`, etc. structs for different register types
- Register operator overloads for creating memory operands

For example in C#:
```csharp
public static readonly AssemblerRegister32 eax = new AssemblerRegister32(Register.EAX);
public static readonly AssemblerRegister32 ecx = new AssemblerRegister32(Register.ECX);
```

Sources:
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:62-84]()
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:86-330]()

### 2. Memory Operand Generation

Next, the system generates code for working with memory operands, including size hints and formatting:

For C#:
- Memory operand factory methods like `__byte_ptr`, `__word_ptr`, etc.
- Memory operand classes and methods

```csharp
public static readonly AssemblerMemoryOperandFactory __byte_ptr = 
    new AssemblerMemoryOperandFactory(MemoryOperandSize.Byte);
public static readonly AssemblerMemoryOperandFactory __dword_bcst = 
    new AssemblerMemoryOperandFactory(MemoryOperandSize.Dword, Register.None, AssemblerOperandFlags.Broadcast);
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:126-202]()
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:342-377]()

### 3. Instruction Method Generation

The core of the generation process is creating methods for each assembly instruction. This involves:

1. **Analyzing instructions**: Determining operand types, constraints, and flags
2. **Grouping similar instructions**: Instructions with the same mnemonic but different operand types
3. **Creating selector graphs**: For determining which instruction variant to use
4. **Generating method code**: Creating the actual code for the assembler methods

```mermaid
flowchart TD
    A["Read Instruction Definitions"] --> B["Group Instructions by Mnemonic"]
    B --> C["Analyze Operand Types and Constraints"]
    C --> D["Build Selector Graph for Instruction Groups"]
    D --> E["Generate Method Code for Each Group"]
    E --> F["Generate Test Code"]
    
    subgraph "Selector Graph Construction"
        D1["Create Root Node"] --> D2["Add Selectors for Register Types"]
        D2 --> D3["Add Selectors for Memory Sizes"]
        D3 --> D4["Add Selectors for Immediate Values"]
        D4 --> D5["Add Selectors for Special Cases"]
    end
    
    D --> D1
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:270-446]()
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:503-735]()
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:380-414]()

Example of generated C# instruction method:
```csharp
public void add(AssemblerRegister32 dst, AssemblerRegister32 src) {
    AddInstruction(Instruction.Create(Code.Add_rm32_r32, dst, src));
}

public void add(AssemblerMemoryOperand dst, AssemblerRegister32 src) {
    AddInstruction(Instruction.Create(Code.Add_rm32_r32, dst.ToMemoryOperand(Bitness), src));
}
```

Sources:
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs:234-237]()
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs:240-243]()

### 4. Test Generation

Finally, the system generates test code to verify that the generated assembler methods work correctly:

```csharp
[Fact]
public void add_r32_r32() {
    TestAssembler(c => c.add(edx, ebx), 
                 Instruction.Create(Code.Add_rm32_r32, Register.EDX, Register.EBX));
}

[Fact]
public void add_m_r32() {
    TestAssembler(c => c.add(__dword_ptr[ecx], ebx), 
                 Instruction.Create(Code.Add_rm32_r32, 
                                   new MemoryOperand(Register.ECX, Register.None, 1, 0x0, 0, false, Register.None), 
                                   Register.EBX));
}
```

Sources:
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:450-526]()
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests32.g.cs:234-242]()

## Instruction Variant Selection

One of the most complex parts of the Assembler Generation system is determining which instruction variant to use for a given method call. This is accomplished through selector graphs.

### Selector Graphs

The system builds a tree-like structure of selectors to determine which instruction variant to use at runtime based on the operands provided:

```mermaid
flowchart TD
    A["add(dst, src)"] --> B{"dest == AL?"}
    B -->|Yes| C[Use Add_AL_imm8]
    B -->|No| D{"imm <= byte?"}
    D -->|Yes| E[Use Add_rm8_imm8]
    D -->|No| F[Use Add_rm8_imm8]
    
    G["add(eax, imm)"] --> H{"dest == EAX?"}
    H -->|Yes| I[Use Add_EAX_imm32]
    H -->|No| J{"imm <= sbyte?"}
    J -->|Yes| K[Use Add_rm32_imm8]
    J -->|No| L[Use Add_rm32_imm32]
```

The selector graph is used to generate code that selects the appropriate instruction variant at runtime:

```csharp
public void add(AssemblerRegister32 dst, int imm) {
    Code code;
    if (dst == Register.EAX) {
        code = Code.Add_EAX_imm32;
    } else code = imm >= sbyte.MinValue && imm <= sbyte.MaxValue ? Code.Add_rm32_imm8 : Code.Add_rm32_imm32;
    AddInstruction(Instruction.Create(code, dst, imm));
}
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:503-789]()
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs:276-284]()

### Special Cases

The system handles various special cases for instructions:

1. **Register-specific variants**: Different instruction codes for specific registers (e.g., AL vs other 8-bit registers)
2. **Memory size variants**: Different instructions based on operand size
3. **VEX/EVEX encoding**: Options for choosing between different encoding schemes
4. **Broadcast variants**: Support for AVX-512 broadcast functionality
5. **Immediate value sizes**: Different instruction codes based on immediate value size

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:298-317]()
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:627-728]()

## Language-Specific Implementation Details

### C# Implementation

The C# implementation generates several key files:

1. `AssemblerRegisters.g.cs`: Static register constants
2. `AssemblerRegister.g.cs`: Register type-specific structs
3. `AssemblerRegisters2.g.cs`: Memory operand factory methods
4. `Assembler.g.cs`: Instruction methods
5. `AssemblerTests16.g.cs`, `AssemblerTests32.g.cs`, `AssemblerTests64.g.cs`: Tests for each supported bitness

For C#, the system generates:
- Type-safe register structs with operator overloads
- Memory operand classes with segment override methods
- Fluent prefix methods for instruction modifiers
- Overloaded instruction methods for all variant combinations

Sources:
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:62-377]()
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:380-527]()
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs:15-358]()

### Rust Implementation

The Rust implementation generates similar components but adapted to Rust's idioms:

1. `registers.rs`: Register constants and structs
2. `mem.rs`: Memory operand types and implementations
3. `fn_asm_impl.rs`: Instruction method implementations
4. `tests/instr16.rs`, `tests/instr32.rs`, `tests/instr64.rs`: Tests for each supported bitness

For Rust, the system generates:
- Trait-based register implementations
- Memory operand structs with implementation of operators
- Rust-idiomatic error handling with Result types

Sources:
- [src/rust/iced-x86/src/code_asm.rs:17-32]()
- [src/rust/iced-x86/src/code_asm.rs:54-182]()
- [src/rust/iced-x86/src/code_asm/code_asm_methods.rs:29-212]()

## Usage Examples

The generated assembler code provides a fluent API for creating assembly instructions in both C# and Rust:

### C# Example

```csharp
var assembler = new Assembler(64);

// Creating a simple instruction
assembler.mov(rax, rcx);

// Using memory operands
assembler.mov(rax, __qword_ptr[rcx + rdx*4 + 0x1234]);

// Working with labels
var label = assembler.CreateLabel();
assembler.jne(label);
// ... more code ...
assembler.Label(ref label);

// Using prefixes
assembler.lock.xchg(rax, __qword_ptr[rcx]);

// Using AVX instructions with broadcast and masking
assembler.vmulpd(zmm1.k2().z(), zmm2, __qword_bcst[rax]);
```

### Rust Example

```rust
let mut a = CodeAssembler::new(64)?;

// Creating a simple instruction
a.mov(rax, rcx)?;

// Using memory operands
a.mov(rax, qword_ptr(rcx + rdx * 4 + 0x1234))?;

// Working with labels
let mut label = a.create_label();
a.jne(label)?;
// ... more code ...
a.set_label(&mut label)?;

// Using prefixes
a.lock().xchg(rax, qword_ptr(rcx))?;

// Using AVX instructions with broadcast and masking
a.vmulpd(zmm1.k2().z(), zmm2, qword_bcst(rax))?;
```

Sources:
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs:21-29]()
- [src/rust/iced-x86/src/code_asm.rs:70-141]()

## Test Generation

The Assembler Generation system also generates comprehensive tests for each instruction variant:

1. Tests for register-to-register operations
2. Tests for memory-to-register and register-to-memory operations
3. Tests for immediate value variants
4. Tests for different bitness modes (16, 32, 64 bit)
5. Tests for special cases like broadcast and masking

Example of a generated test method (C#):

```csharp
[Fact]
public void adc_r8_i() {
    { /* if (dst == Register.AL) */
        TestAssembler(c => c.adc(al, -5), Instruction.Create(Code.Adc_AL_imm8, Register.AL, -5));
    } /* else */ TestAssembler(c => c.adc(dl, -5), Instruction.Create(Code.Adc_rm8_imm8, Register.DL, -5));
}
```

Sources:
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:450-526]()
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests32.g.cs:101-106]()
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTestsBase.cs:19-87]()

## Conclusion

The Assembler Generation system is a powerful component of the iced-x86 library that enables a consistent, type-safe, and intuitive way to programmatically create assembly code across multiple programming languages. By automatically generating language-specific code from a common set of instruction definitions, it ensures consistency and correctness while providing an excellent developer experience.

The system handles the complexity of x86/x64 instruction encoding rules, operand constraints, and special cases, allowing developers to focus on the assembly code they want to generate rather than the low-level details of instruction encoding.

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:16-148]()
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:15-38]()
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs:15-45]()
- [src/rust/iced-x86/src/code_asm.rs:54-95]()

---

# Page: Code Assembler

# Code Assembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/Assembler/Rust/RustAssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/Rust/RustAssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/RustConstants.cs](src/csharp/Intel/Generator/RustConstants.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerMultiByteNopTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerMultiByteNopTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerRegisterTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerRegisterTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests16.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests16.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests32.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests32.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTestsBase.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTestsBase.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs](src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs](src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/AssemblerMemoryOperand.cs](src/csharp/Intel/Iced/Intel/Assembler/AssemblerMemoryOperand.cs)
- [src/rust/iced-x86/src/code_asm.rs](src/rust/iced-x86/src/code_asm.rs)
- [src/rust/iced-x86/src/code_asm/asm_traits.rs](src/rust/iced-x86/src/code_asm/asm_traits.rs)
- [src/rust/iced-x86/src/code_asm/code_asm_methods.rs](src/rust/iced-x86/src/code_asm/code_asm_methods.rs)
- [src/rust/iced-x86/src/code_asm/fn_asm_impl.rs](src/rust/iced-x86/src/code_asm/fn_asm_impl.rs)
- [src/rust/iced-x86/src/code_asm/fn_asm_pub.rs](src/rust/iced-x86/src/code_asm/fn_asm_pub.rs)
- [src/rust/iced-x86/src/code_asm/mem.rs](src/rust/iced-x86/src/code_asm/mem.rs)
- [src/rust/iced-x86/src/code_asm/op_state.rs](src/rust/iced-x86/src/code_asm/op_state.rs)
- [src/rust/iced-x86/src/code_asm/reg.rs](src/rust/iced-x86/src/code_asm/reg.rs)
- [src/rust/iced-x86/src/code_asm/registers.rs](src/rust/iced-x86/src/code_asm/registers.rs)
- [src/rust/iced-x86/src/code_asm/tests/instr16.rs](src/rust/iced-x86/src/code_asm/tests/instr16.rs)
- [src/rust/iced-x86/src/code_asm/tests/instr32.rs](src/rust/iced-x86/src/code_asm/tests/instr32.rs)
- [src/rust/iced-x86/src/code_asm/tests/instr64.rs](src/rust/iced-x86/src/code_asm/tests/instr64.rs)
- [src/rust/iced-x86/src/code_asm/tests/mod.rs](src/rust/iced-x86/src/code_asm/tests/mod.rs)

</details>



The Code Assembler is a high-level API in iced-x86 that provides an intuitive way to programmatically create x86/x64 machine code. Unlike directly using the `Instruction` class, the Code Assembler offers a more natural syntax that closely resembles assembly language. For information about encoding individual instructions, see [Encoder](#2.3), and for encoding blocks of instructions with automatic branch offset calculation, see [Block Encoder](#2.4).

## Overview

The Code Assembler provides a fluent interface for creating instructions, managing labels, and encoding the resulting machine code. It's implemented in both C# and Rust with similar APIs, making it accessible from multiple languages.

```mermaid
graph TD
    subgraph "Code Assembler Components"
        CA["CodeAssembler/Assembler"]
        Labels["Label System"]
        RegisterOperands["Register Operands"]
        MemoryOperands["Memory Operands"]
        InstructionMethods["Instruction Methods"]
        PrefixHandling["Prefix Handling"]
    end
    
    CA --> Labels
    CA --> RegisterOperands
    CA --> MemoryOperands
    CA --> InstructionMethods
    CA --> PrefixHandling
    
    CA --> BE["BlockEncoder"]
    BE --> EncodedBytes["Encoded Machine Code"]
    
    Decoder["Decoder"] -.-> |"can decode"| EncodedBytes
    
    subgraph "Instruction Creation Flow"
        User["User Code"] --> |"calls"| InstructionMethods
        InstructionMethods --> |"creates"| Instruction["Instruction Objects"]
        Instruction --> |"added to"| InstructionList["Instruction List"]
        InstructionList --> |"encoded by"| BE
    end
```

Sources: [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs:4-196](), [src/rust/iced-x86/src/code_asm.rs:29-145]()

## Key Components

The Code Assembler is composed of several key components that work together:

### Assembler Class

The main class (`Assembler` in C# or `CodeAssembler` in Rust) manages:
- An instruction list
- Label tracking and resolution
- Instruction creation methods
- Prefix state

```mermaid
classDiagram
    class Assembler {
        +InstructionList instructions
        +int Bitness
        +bool PreferVex
        +bool PreferShortBranch
        +Label CreateLabel()
        +void Label(ref Label)
        +void AddInstruction(Instruction)
        +BlockEncoderResult Assemble(CodeWriter, ulong)
    }
    
    class CodeAssembler {
        +Vec~Instruction~ instructions
        +u32 bitness
        +CodeLabel create_label()
        +Result set_label(CodeLabel)
        +Result assemble(u64) -> Vec~u8~
    }
    
    class Label {
        +string Name
        +ulong Id
        +int InstructionIndex
    }
    
    class CodeLabel {
        +u64 id
        +usize instruction_index
    }
    
    Assembler --> "many" Label : manages
    CodeAssembler --> "many" CodeLabel : manages
```

Sources: [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs:15-107](), [src/rust/iced-x86/src/code_asm.rs:145-194]()

### Register Operands

Register operands are strongly-typed representations of CPU registers:

```csharp
// C# example
public void mov(AssemblerRegister32 dst, AssemblerRegister32 src) {
    AddInstruction(Instruction.Create(Code.Mov_rm32_r32, dst, src));
}
```

Register operands include:
- General purpose registers (8/16/32/64-bit)
- Vector registers (MM/XMM/YMM/ZMM/TMM)
- Segment registers
- Control registers
- Debug registers
- Bound registers
- Mask registers

Sources: [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:97-326]()

### Memory Operands

Memory operands represent memory addresses and can be created in several ways:

```csharp
// C# examples
__dword_ptr[eax]                     // [eax]
__dword_ptr[ebx + ecx*4 + 0x1234]   // [ebx + ecx*4 + 0x1234]
__qword_ptr.gs[rax]                 // gs:[rax]
```

```rust
// Rust examples
dword_ptr(eax)                    // [eax]
dword_ptr(ebx + ecx * 4 + 0x1234) // [ebx + ecx*4 + 0x1234]
qword_ptr(rax).gs()               // gs:[rax]
```

Memory operands include size information and optional broadcast attributes for SIMD instructions.

Sources: [src/csharp/Intel/Iced/Intel/Assembler/AssemblerMemoryOperand.cs:9-63](), [src/rust/iced-x86/src/code_asm/mem.rs:9-17]()

### Label System

The label system allows referencing target addresses for branch instructions:

```csharp
// C# example
var loop = assembler.CreateLabel();
assembler.Label(ref loop);        // Define label here
assembler.jmp(loop);              // Jump to label
```

```rust
// Rust example
let mut loop_label = assembler.create_label();
assembler.set_label(&mut loop_label)?;  // Define label here
assembler.jmp(loop_label)?;             // Jump to label
```

Anonymous labels are also supported for simple local branches:

```csharp
// C# example
assembler.AnonymousLabel();       // Define anonymous label
assembler.jmp(assembler.B);       // Jump backward to anonymous label
assembler.jmp(assembler.F);       // Jump forward to next anonymous label
```

Sources: [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs:92-159](), [src/rust/iced-x86/src/code_asm/code_asm_methods.rs:294-362]()

## Using the Code Assembler

### Basic Usage

```csharp
// C# example
var assembler = new Assembler(64);  // 64-bit mode
assembler.mov(rax, 42);
assembler.add(rax, rbx);
assembler.ret();

// Encode the instructions
var writer = new CodeWriterImpl();
assembler.Assemble(writer, 0x1000);  // Base address 0x1000
byte[] machineCode = writer.ToArray();
```

```rust
// Rust example
let mut assembler = CodeAssembler::new(64)?;  // 64-bit mode
assembler.mov(rax, 42)?;
assembler.add(rax, rbx)?;
assembler.ret()?;

// Encode the instructions
let machine_code = assembler.assemble(0x1000)?;  // Base address 0x1000
```

Sources: [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs:32-59](), [src/rust/iced-x86/src/code_asm/tests/mod.rs:34-52]()

### Instruction Prefixes

Instruction prefixes can be applied using fluent methods:

```csharp
// C# examples
assembler.@lock.add(__dword_ptr[rax], 1);
assembler.rep.stosb();
assembler.xacquire.@lock.add(__dword_ptr[rax], 1);
```

```rust
// Rust examples
assembler.lock().add(dword_ptr(rax), 1)?;
assembler.rep().stosb()?;
assembler.xacquire().lock().add(dword_ptr(rax), 1)?;
```

Sources: [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs:225-293](), [src/rust/iced-x86/src/code_asm/code_asm_methods.rs:49-194]()

### Advanced SIMD Instructions

The Code Assembler supports advanced SIMD features like opmasks, zeroing, broadcasting, and rounding:

```csharp
// C# examples
assembler.vmovups(zmm0.k1.z, zmm1);  // With k1 mask and zeroing
assembler.vsqrtpd(zmm0, __qword_bcst[rax]);  // With broadcasting
assembler.vrndscalepd(zmm1, zmm2.k3.z, zmm3, 0);  // With mask and zeroing
```

```rust
// Rust examples
assembler.vmovups(zmm0.k1().z(), zmm1)?;  // With k1 mask and zeroing
assembler.vsqrtpd(zmm0, qword_bcst(rax))?;  // With broadcasting
assembler.vrndscalepd(zmm1, zmm2.k3().z(), zmm3, 0)?;  // With mask and zeroing
```

Sources: [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs:100-108]()

### Data Declaration

The Code Assembler provides methods for embedding raw data:

```csharp
// C# examples
assembler.db(0x90, 0x90, 0x90);  // Three NOP instructions
assembler.dw(0x1234, 0x5678);
assembler.dd(0x12345678);
assembler.dq(0x123456789ABCDEF0);
```

```rust
// Rust examples
assembler.db(&[0x90, 0x90, 0x90])?;  // Three NOP instructions
assembler.dw(&[0x1234, 0x5678])?;
assembler.dd(&[0x12345678])?;
assembler.dq(&[0x123456789ABCDEF0])?;
```

Sources: [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:414-447](), [src/rust/iced-x86/src/code_asm/code_asm_methods.rs:772-952]()

## Implementation Details

### Code Generation

Most of the instruction methods in the Code Assembler are generated rather than hand-written, due to the large number of x86 instructions. The generation happens through:

1. `AssemblerSyntaxGenerator` - Base generator class
2. `CSharpAssemblerSyntaxGenerator` - C# implementation
3. `RustAssemblerSyntaxGenerator` - Rust implementation

These generators create the necessary methods based on instruction definitions, ensuring consistency across language implementations.

```mermaid
graph TD
    subgraph "Code Generation System"
        InstrDefs["Instruction Definitions"]
        Generator["AssemblerSyntaxGenerator"]
        CSG["CSharpAssemblerSyntaxGenerator"]
        RSG["RustAssemblerSyntaxGenerator"]
    end
    
    InstrDefs --> Generator
    Generator --> CSG
    Generator --> RSG
    
    CSG --> CSharpCode["C# Assembler Methods"]
    RSG --> RustCode["Rust Assembler Methods"]
    
    subgraph "Generated Components"
        CSharpCode --> AssemblerCS["Assembler.g.cs"]
        CSharpCode --> RegistersCS["AssemblerRegisters.g.cs"]
        RustCode --> AsmImplRS["fn_asm_impl.rs"]
        RustCode --> AsmPubRS["fn_asm_pub.rs"]
    end
```

Sources: [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:16-43](), [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:15-37]()

### Encoding Process

When encoding instructions, the Code Assembler uses the BlockEncoder to handle tasks like resolving labels and optimizing branch displacements:

```mermaid
sequenceDiagram
    participant User
    participant Assembler as Assembler/CodeAssembler
    participant InstrList as Instruction List
    participant BlockEncoder
    participant CodeWriter
    
    User->>Assembler: Create instructions
    Assembler->>InstrList: Add instructions
    User->>Assembler: Assemble(writer, rip)
    Assembler->>BlockEncoder: Create InstructionBlock
    BlockEncoder->>BlockEncoder: Resolve labels
    BlockEncoder->>BlockEncoder: Fix branch offsets
    BlockEncoder->>CodeWriter: Write encoded bytes
    CodeWriter-->>User: Return encoded bytes
```

Sources: [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs:162-195](), [src/rust/iced-x86/src/code_asm.rs:233-294]()

## Best Practices

1. **Set correct bitness**: Always initialize the assembler with the correct bitness (16, 32, or 64) for your target environment.

2. **Use strongly-typed registers**: Take advantage of the strongly-typed register system to avoid errors. The compiler will catch incompatible register usage.

3. **Memory operand sizes**: Be explicit about memory operand sizes using the provided helpers (`__byte_ptr`, `__word_ptr`, etc. in C# or `byte_ptr()`, `word_ptr()` in Rust).

4. **Label management**: Create all labels before you need them, and ensure all labels are defined exactly once.

5. **Error handling**: In Rust, check the `Result` from each instruction method call. In C#, validation is performed during assembly.

## Conclusion

The Code Assembler provides a high-level, intuitive API for generating x86/x64 machine code programmatically. It balances ease of use with power and flexibility, making it suitable for a wide range of code generation scenarios.

---

# Page: Build and Release Pipeline

# Build and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/.gitignore](src/csharp/.gitignore)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)

</details>



This page documents the automated build, test, and release infrastructure for the iced-x86 project across all supported language implementations. It covers the CI/CD workflows, build processes for different languages, and the release mechanism used to publish packages to their respective repositories.

## Overview

The iced-x86 project uses GitHub Actions to automate its build and release pipelines. The system supports multiple language implementations:

- C# (distributed via NuGet)
- Rust (distributed via crates.io)
- JavaScript/WASM (distributed via npm)
- Python (distributed via PyPI)
- Lua bindings
- Java (distributed via Maven Central)

### CI/CD Architecture

```mermaid
flowchart TD
    subgraph "CI/CD Triggers"
        Push["Push to master"]
        PR["Pull Request"]
        Release["GitHub Release"]
    end
    
    subgraph "GitHub Actions Workflows"
        BuildYml["build.yml"]
        ReleaseYml["release.yml"]
    end
    
    Push --> BuildYml
    PR --> BuildYml
    Release --> ReleaseYml
    
    subgraph "Build Jobs"
        BuildDotnet["build-dotnet"]
        BuildJava["build-java"]
        BuildRust["build-rust"]
        BuildJS["build-rust-js-wasm"]
        BuildPythonLinux["build-rust-python-linux-x64"]
        BuildLua["build-rust-lua"]
    end
    
    BuildYml --> BuildDotnet & BuildJava & BuildRust & BuildJS & BuildPythonLinux & BuildLua
    
    subgraph "Artifacts and Testing"
        DotnetArtifacts["NuGet packages"]
        JavaArtifacts["JAR files"]
        JSArtifacts["npm package"]
        Coverage["Code coverage"]
        PyArtifacts["Python wheels"]
    end
    
    BuildDotnet --> DotnetArtifacts
    BuildDotnet --> Coverage
    BuildJava --> JavaArtifacts
    BuildJS --> JSArtifacts
    BuildRust --> Coverage
    BuildPythonLinux --> PyArtifacts
```

Sources: [.github/workflows/build.yml:1-266](), [.github/workflows/release.yml:1-688]()

## Continuous Integration

The continuous integration pipeline is defined in `.github/workflows/build.yml`. It is triggered by pushes to the master branch and pull requests targeting the master branch.

### Build Workflow Configuration

The build workflow configures common environment variables that are used across all build jobs:

```
CI_REQ_DOTNET_SDK_VER: '8.0.x'
CI_NODE_MIN_VER: 'latest'
RUSTFLAGS: '-D warnings'
MACOSX_DEPLOYMENT_TARGET: '10.12'
JAVA_DISTRIBUTION: 'temurin'
JAVA_VERSION: '8'
```

Sources: [.github/workflows/build.yml:20-27]()

### Build Jobs

The build workflow consists of several parallel jobs, each responsible for building and testing a specific language implementation.

#### C# Build Job

```mermaid
flowchart LR
    Setup["Setup .NET SDK"] --> Build["./build/build-dotnet"]
    Build --> Test["Run tests"]
    Test --> Upload["Upload artifacts"]
    Upload --> UploadCoverage["Upload coverage"]
```

Sources: [.github/workflows/build.yml:35-79]()

#### Java Build Job

```mermaid
flowchart LR
    Setup["Setup Java"] --> Build["./build/build-java"]
    Build --> Upload["Upload artifacts"]
```

Sources: [.github/workflows/build.yml:84-108](), [build/build-java:1-54]()

#### Rust Build Job

```mermaid
flowchart LR
    Setup["Install Rust"] --> DotNet["Setup .NET SDK"]
    DotNet --> InstallKcov["Install kcov"]
    InstallKcov --> Build["./build/build-rust"]
    Build --> Upload["Upload artifacts"]
    Upload --> UploadCoverage["Upload coverage"]
```

Sources: [.github/workflows/build.yml:113-158]()

#### JavaScript/WASM Build Job

```mermaid
flowchart LR
    Setup["Install Rust"] --> Node["Setup Node.js"]
    Node --> WasmPack["Install wasm-pack"]
    WasmPack --> Build["./build/build-js"]
    Build --> Upload["Upload artifacts"]
```

Sources: [.github/workflows/build.yml:164-195](), [build/build-js:1-162]()

#### Python Build Job

```mermaid
flowchart LR
    Setup["Install Rust"] --> Python["Setup Python 3.8"]
    Python --> InstallTools["Install Python tools"]
    InstallTools --> Build["./build/build-python"]
```

Sources: [.github/workflows/build.yml:200-226](), [build/build-python:1-246]()

#### Lua Build Job

```mermaid
flowchart LR
    Setup["Install Rust"] --> StyLua["Install StyLua"]
    StyLua --> Lua["Install Lua and luarocks"]
    Lua --> Build["./build/build-lua"]
```

Sources: [.github/workflows/build.yml:231-266]()

## Release Process

The release process is defined in `.github/workflows/release.yml`. It is triggered when a new release is created in GitHub.

### Release Workflow

The release workflow executes similar build jobs as the CI workflow but with additional steps to publish the packages to their respective repositories.

```mermaid
flowchart TD
    Release["GitHub Release"] --> BuildJobs["Build Jobs"]
    BuildJobs --> UploadFiles["Upload files job"]
    
    subgraph "Build Jobs"
        BuildDotnet["build-dotnet"]
        BuildJava["build-java"]
        BuildRust["build-rust"]
        BuildJS["build-rust-js-wasm"]
        BuildPython["All Python build jobs"]
    end
    
    subgraph "Package Repositories"
        NuGet["NuGet.org"]
        CratesIo["crates.io"]
        NPM["npmjs.com"]
        PyPI["PyPI.org"]
        Maven["Maven Central"]
    end
    
    UploadFiles --> NuGet
    UploadFiles --> CratesIo
    UploadFiles --> NPM
    UploadFiles --> PyPI
    UploadFiles --> Maven
```

Sources: [.github/workflows/release.yml:561-687]()

### Python Build Process

The Python build process is especially complex due to the need to support multiple platforms (Windows, macOS, Linux), architectures (x86, x64, aarch64), and Python versions (3.8+, PyPy).

```mermaid
flowchart TD
    subgraph "Python Build Jobs"
        LinuxArm["Linux aarch64"]
        LinuxX64["Linux x64"]
        LinuxX86["Linux x86"]
        MuslLinuxX64["musllinux x64"]
        MacOSX64["macOS x64"]
        WindowsX64["Windows x64"]
        WindowsX86["Windows x86"]
    end
    
    subgraph "Python Versions"
        Py38["Python 3.8"]
        Py39["Python 3.9"]
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        PyPy38["PyPy 3.8"]
    end
    
    LinuxX64 --> Scripts["build-python / ci-py-build-wheels.sh"]
    LinuxX86 --> Scripts
    MuslLinuxX64 --> Scripts
    MacOSX64 --> Scripts
    WindowsX64 --> Scripts
    WindowsX86 --> Scripts
    
    Scripts --> Wheels["Python wheels"]
    
    Wheels --> SDist["Source distribution"]
    Wheels --> Py38Wheel["cp38 wheel"]
    Wheels --> Py39Wheel["cp39 wheel"]
    Wheels --> Py310Wheel["cp310 wheel"]
    Wheels --> Py311Wheel["cp311 wheel"]
    Wheels --> PyPyWheel["pypy3 wheel"]
    
    subgraph "Upload to PyPI"
        SDist
        Py38Wheel
        Py39Wheel
        Py310Wheel
        Py311Wheel
        PyPyWheel
    end
```

Sources: [.github/workflows/release.yml:174-555](), [build/ci-py-build-wheels.sh:1-98](), [src/rust/iced-x86-py/build-wheels.sh:1-86]()

### Upload Files Job

The `upload-files` job in the release workflow is responsible for publishing packages to their respective repositories:

1. NuGet packages to nuget.org
2. Rust crate to crates.io
3. Python wheels to PyPI
4. npm package to npmjs.com
5. Java JAR to Maven Central

Sources: [.github/workflows/release.yml:638-687]()

## Package Building Details

### C# Package

The C# implementation is built using .NET SDK and packaged as a NuGet package. The build script:

1. Compiles the C# code
2. Runs unit tests
3. Generates code coverage reports
4. Creates NuGet packages

Sources: [.github/workflows/build.yml:43-51]()

### Rust Package

The Rust implementation is compiled and tested with different feature combinations to ensure compatibility. The build process:

1. Compiles the Rust code with different feature flags
2. Runs unit tests
3. Generates code coverage reports
4. Creates a crate ready for publishing to crates.io

Sources: [.github/workflows/build.yml:125-137]()

### JavaScript/WASM Package

The JavaScript implementation is built using wasm-pack, which compiles Rust code to WebAssembly:

1. Compiles Rust code to WASM
2. Packages the WASM module with JavaScript bindings
3. Tests the package
4. Creates an npm package

Sources: [.github/workflows/build.yml:186-188](), [build/build-js:95-117]()

### Python Package

The Python bindings are built using the setuptools-rust extension. The build process:

1. Compiles Rust code as a Python extension
2. Builds platform-specific wheels
3. Builds the source distribution (sdist)
4. Tests the package
5. Prepares for PyPI upload

Sources: [build/build-python:106-134](), [src/rust/iced-x86-py/build-wheels.sh:55-85]()

### Java Package

The Java implementation is built using Maven:

1. Compiles Java code
2. Runs unit tests
3. Creates a JAR file
4. Prepares for Maven Central upload

Sources: [build/build-java:22-31]()

## Features and Configuration

The library's features are configurable across different language implementations, allowing users to include only the components they need.

### Feature Configuration

```mermaid
flowchart TD
    subgraph "Formatter Features"
        Gas["gas"]
        Intel["intel"]
        Masm["masm"]
        Nasm["nasm"]
        FastFmt["fast_fmt"]
    end
    
    subgraph "Core Features"
        Decoder["decoder"]
        Encoder["encoder"]
        BlockEncoder["block_encoder"]
        OpCodeInfo["op_code_info"]
        InstrInfo["instr_info"]
    end
    
    subgraph "Optional Features"
        NoVex["no_vex"]
        NoEvex["no_evex"]
        NoXop["no_xop"]
        NoD3now["no_d3now"]
        Mvex["mvex"]
    end
```

Sources: [src/rust/iced-x86/src/iced_features.rs:1-81](), [src/csharp/Intel/Iced/Intel/IcedFeatures.cs:1-159]()

## Development Environment Setup

Developers who want to work on iced-x86 need to set up their development environment:

1. Install Rust (for all implementations)
2. Install .NET SDK (for C# implementation)
3. Install Node.js and wasm-pack (for JavaScript/WASM implementation)
4. Install Python 3.8+ and development tools (for Python implementation)
5. Install Java 8+ and Maven (for Java implementation)
6. Install Lua and luarocks (for Lua implementation)

Sources: [src/rust/iced-x86-py/README.md:26-35]()

## Summary

The iced-x86 build and release pipeline is a sophisticated system that allows the project to maintain consistent quality across multiple language implementations. The automated workflows ensure that every change is properly tested before being released, and the release process is streamlined to publish packages to their respective repositories with minimal manual intervention.

The modular structure of the build system allows for independent development and testing of each language implementation while maintaining a unified release process.

Sources: [.github/workflows/build.yml:1-266](), [.github/workflows/release.yml:1-688]()

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/.gitignore](src/csharp/.gitignore)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)

</details>



This document describes the build process for the iced-x86 codebase, covering how to build the project from source across all supported language implementations. For information about the Continuous Integration and Deployment pipeline, see [CI/CD Workflow](#5.2).

## Overview

The iced-x86 project supports multiple programming languages, each with its own build process while sharing common core components. The project can be built on Windows, macOS, and Linux platforms.

```mermaid
flowchart TD
    subgraph "Build System"
        BuildScripts["Build Scripts"]
        GithubWorkflows["GitHub Workflows"]
        PackageManagers["Package Managers"]
    end
    
    subgraph "Language Implementations"
        RustCore["Rust Core"]
        CSharp["C# Implementation"]
        JavaScript["JavaScript/WASM"]
        Python["Python Bindings"]
        Lua["Lua Bindings"]
        Java["Java Port"]
    end
    
    BuildScripts --> |"build-rust"| RustCore
    BuildScripts --> |"build-dotnet"| CSharp
    BuildScripts --> |"build-js"| JavaScript
    BuildScripts --> |"build-python"| Python
    BuildScripts --> |"build-lua"| Lua
    BuildScripts --> |"build-java"| Java
    
    GithubWorkflows --> |"build.yml"| BuildScripts
    GithubWorkflows --> |"release.yml"| BuildScripts
    
    PackageManagers --> |"cargo"| RustCore
    PackageManagers --> |"dotnet"| CSharp
    PackageManagers --> |"npm/wasm-pack"| JavaScript
    PackageManagers --> |"pip/setuptools-rust"| Python
    PackageManagers --> |"luarocks"| Lua
    PackageManagers --> |"maven"| Java
```

Sources: [.github/workflows/build.yml:1-266](), [.github/workflows/release.yml:1-688]()

## Prerequisites

To build the entire project, you need the following tools installed:

| Language | Required Tools | Minimum Version |
|----------|----------------|----------------|
| Rust     | Rust toolchain | 1.63.0 (MSRV) |
| C#       | .NET SDK | 8.0.x |
| JavaScript | Node.js, npm, wasm-pack | Latest |
| Python   | Python | 3.8+ |
| Lua      | Lua, luarocks | 5.1+ |
| Java     | JDK, Maven | 8+ |

Sources: [.github/workflows/build.yml:21-26](), [src/rust/iced-x86-py/build-wheels.sh:19-20](), [src/rust/iced-x86-py/README.md:32]()

## Build Scripts

The build process is orchestrated through shell scripts in the `build/` directory. Each script handles building a specific language implementation:

```mermaid
flowchart LR
    subgraph "Build Scripts"
        direction TB
        BuildRust["build-rust"]
        BuildDotnet["build-dotnet"]
        BuildJS["build-js"]
        BuildPython["build-python"]
        BuildLua["build-lua"]
        BuildJava["build-java"]
    end
    
    subgraph "Helper Scripts"
        CiPyBuildWheels["ci-py-build-wheels.sh"]
        PyBuildWheelsLinux["py-build-wheels-linux.sh"]
    end
    
    BuildPython --> CiPyBuildWheels
    BuildPython --> PyBuildWheelsLinux
```

Sources: [build/build-python:1-246](), [build/build-js:1-162](), [build/build-java:1-54](), [build/ci-py-build-wheels.sh:1-98](), [build/py-build-wheels-linux.sh:1-40]()

## Feature Flags and Configurations

Iced-x86 uses feature flags to enable or disable specific functionality. This allows for smaller build sizes when only a subset of features is needed.

### Rust Feature Flags

```mermaid
flowchart TD
    subgraph "Core Features"
        decoder["decoder"]
        encoder["encoder"]
        block_encoder["block_encoder"]
        instr_api["instr_api"]
        instr_info["instr_info"]
        op_code_info["op_code_info"]
    end
    
    subgraph "Formatters"
        masm["masm"]
        nasm["nasm"]
        gas["gas"]
        intel["intel"]
        fast_fmt["fast_fmt"]
    end
    
    subgraph "Instruction Sets"
        no_vex["no_vex"]
        no_evex["no_evex"]
        no_xop["no_xop"]
        no_d3now["no_d3now"]
        mvex["mvex"]
    end
    
    encoder --> block_encoder
    encoder --> op_code_info
```

Sources: [src/rust/iced-x86/src/iced_features.rs:1-81](), [src/csharp/Intel/Iced/Intel/IcedFeatures.cs:1-159]()

## Language-Specific Build Processes

### Rust Core

The Rust core is the foundation of the project and can be built with or without the standard library support.

```bash
# Build with default features
./build/build-rust

# Build with specific features
cargo build --no-default-features --features "decoder encoder"

# Build with MSRV (Minimum Supported Rust Version)
cargo +1.63.0 build
```

Sources: [.github/workflows/build.yml:137]()

### C# Implementation

The C# implementation is built using the .NET SDK and produces a NuGet package.

```bash
# Build C# implementation
./build/build-dotnet

# Quick check (faster build for CI)
./build/build-dotnet --quick-check
```

The build output is located at `src/csharp/Intel/Iced/bin/Release/`.

Sources: [.github/workflows/build.yml:49-51](), [.github/workflows/release.yml:43]()

### JavaScript/WASM Bindings

The JavaScript bindings use WebAssembly compiled from Rust code.

```bash
# Build JavaScript bindings
./build/build-js

# Quick check (faster build for CI)
./build/build-js --quick-check
```

The build process:
1. Uses `wasm-pack` to compile Rust to WASM
2. Processes the output for npm packaging
3. Runs tests with Node.js

The final package is located at `src/rust/iced-x86-js/pkg/release/`.

Sources: [.github/workflows/build.yml:188](), [build/build-js:95-116]()

### Python Bindings

Python bindings are built using setuptools-rust, which integrates Rust compilation into Python's build process.

```mermaid
flowchart TD
    subgraph "Python Build Process"
        direction TB
        VerifyDeps["Verify Dependencies"]
        PatchCargo["Patch Cargo.toml"]
        GenerateSDist["Generate Source Distribution"]
        BuildWheel["Build Wheel"]
        TestWheel["Test Wheel"]
        BuildDocs["Generate Documentation"]
    end
    
    VerifyDeps --> PatchCargo
    PatchCargo --> GenerateSDist
    PatchCargo --> BuildWheel
    BuildWheel --> TestWheel
    TestWheel --> BuildDocs
```

```bash
# Build Python bindings
./build/build-python

# Build only the source distribution
./build/build-python --sdist-only

# Build without generating docs
./build/build-python --no-docs
```

For multiple platforms and Python versions, specialized scripts build wheels:

```bash
# Build wheels for Linux
./build/py-build-wheels-linux.sh "quay.io/pypa/manylinux2014_x86_64"

# Build wheels for Windows/macOS
./build/ci-py-build-wheels.sh
```

Sources: [build/build-python:1-246](), [build/ci-py-build-wheels.sh:1-98](), [build/py-build-wheels-linux.sh:1-40](), [src/rust/iced-x86-py/build-wheels.sh:1-86]()

### Lua Bindings

Lua bindings are built from the Rust core using Loona binding generator.

```bash
# Build Lua bindings
./build/build-lua

# Quick check
./build/build-lua --quick-check
```

Sources: [.github/workflows/build.yml:245-265]()

### Java Implementation

The Java implementation is built using Maven.

```bash
# Build Java implementation
./build/build-java

# Quick check
./build/build-java --quick-check
```

The build output is located at `src/java/iced-x86/target/`.

Sources: [.github/workflows/build.yml:101](), [build/build-java:1-54]()

## CI Build Process

The CI build process is defined in GitHub Actions workflows. The main workflow is triggered on pushes to master and pull requests.

```mermaid
flowchart TD
    subgraph "Build Trigger"
        PushMaster["Push to master"]
        PullRequest["Pull Request"]
    end
    
    subgraph "Build Workflow"
        BuildYml["build.yml"]
        
        subgraph "Build Jobs"
            BuildDotnet["build-dotnet"]
            BuildJava["build-java"]
            BuildRust["build-rust"]
            BuildJS["build-rust-js-wasm"]
            BuildPython["build-rust-python-linux-x64"]
            BuildLua["build-rust-lua"]
        end
    end
    
    PushMaster --> BuildYml
    PullRequest --> BuildYml
    
    BuildYml --> BuildDotnet
    BuildYml --> BuildJava
    BuildYml --> BuildRust
    BuildYml --> BuildJS
    BuildYml --> BuildPython
    BuildYml --> BuildLua
    
    BuildDotnet --> ArtefactNuGet["Upload NuGet Package"]
    BuildDotnet --> CoverageCS["Upload C# Coverage"]
    BuildJS --> ArtefactNpm["Upload npm Package"]
    BuildRust --> CoverageRust["Upload Rust Coverage"]
```

For releases, a separate workflow is triggered when a new GitHub release is created:

```mermaid
flowchart TD
    subgraph "Release Trigger"
        Release["Create GitHub Release"]
    end
    
    subgraph "Release Workflow"
        ReleaseYml["release.yml"]
        
        subgraph "Build Jobs"
            BuildDotnet["build-dotnet"]
            BuildJava["build-java"]
            BuildRust["build-rust"]
            BuildJS["build-rust-js-wasm"]
            BuildPython["build-rust-python-*"]
        end
        
        UploadFiles["upload-files"]
    end
    
    Release --> ReleaseYml
    ReleaseYml --> BuildDotnet & BuildJava & BuildRust & BuildJS & BuildPython
    BuildDotnet & BuildJava & BuildRust & BuildJS & BuildPython --> UploadFiles
    
    UploadFiles --> PublishNuGet["Publish to NuGet"]
    UploadFiles --> PublishCratesIo["Publish to crates.io"]
    UploadFiles --> PublishPyPI["Publish to PyPI"]
    UploadFiles --> PublishNPM["Publish to npm"]
    UploadFiles --> PublishMaven["Publish to Maven Central"]
```

Sources: [.github/workflows/build.yml:1-266](), [.github/workflows/release.yml:1-688]()

## Python Wheel Building

Python wheel building is complex due to support for multiple platforms, architectures, and Python versions.

```mermaid
flowchart TD
    subgraph "Python Wheel Building Process"
        PyBuildWheels["py-build-wheels-linux.sh"]
        CiPyBuildWheels["ci-py-build-wheels.sh"]
        BuildWheels["build-wheels.sh"]
        
        subgraph "Platform-specific Builds"
            LinuxX64["Linux x64"]
            LinuxX86["Linux x86"]
            LinuxAArch64["Linux AArch64"]
            MuslLinux["MuslLinux"]
            MacOSX64["macOS x64"]
            WindowsX64["Windows x64"]
            WindowsX86["Windows x86"]
        end
        
        subgraph "Python Versions"
            Py38["Python 3.8"]
            Py39["Python 3.9"]
            Py310["Python 3.10"]
            Py311["Python 3.11"]
            PyPy["PyPy"]
        end
    end
    
    PyBuildWheels --> DockerContainer["Docker Container"]
    DockerContainer --> BuildWheels
    CiPyBuildWheels --> BuildWheels
    
    BuildWheels --> LinuxX64 & LinuxX86 & LinuxAArch64 & MuslLinux & MacOSX64 & WindowsX64 & WindowsX86
    LinuxX64 & LinuxX86 & LinuxAArch64 & MuslLinux & MacOSX64 & WindowsX64 & WindowsX86 --> Py38 & Py39 & Py310 & Py311 & PyPy
```

The Python wheel building process:
1. Uses Docker containers for Linux builds to ensure compatibility
2. Builds with the minimum supported Rust version (1.63.0)
3. Creates wheels for various Python versions and platforms
4. Tests the wheels before deployment

Sources: [src/rust/iced-x86-py/build-wheels.sh:1-86](), [build/ci-py-build-wheels.sh:1-98](), [build/py-build-wheels-linux.sh:1-40](), [.github/workflows/release.yml:174-555]()

## Building Locally

To build the project locally, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/icedland/iced.git
   cd iced
   ```

2. Build the desired language implementation:
   ```bash
   # For Rust
   ./build/build-rust
   
   # For C#
   ./build/build-dotnet
   
   # For JavaScript
   ./build/build-js
   
   # For Python
   ./build/build-python
   
   # For Lua
   ./build/build-lua
   
   # For Java
   ./build/build-java
   ```

Each script will verify dependencies, build the code, and run tests to ensure everything works correctly.

Sources: [build/build-python:219-245](), [build/build-js:146-161](), [build/build-java:52-53]()

## Dependency Management

Dependency management is primarily handled through each language's package manager:

- Rust: Cargo (Cargo.toml)
- C#: NuGet (*.csproj)
- JavaScript: npm (package.json)
- Python: pip (requirements.txt, setup.py)
- Java: Maven (pom.xml)

The project uses GitHub's Dependabot to keep dependencies up to date, which is configured in `.github/dependabot.yml`.

Sources: [.github/dependabot.yml:1-42](), [src/rust/iced-x86-py/MANIFEST.in:1-6](), [src/rust/iced-x86-py/pyproject.toml:1-3]()

## Summary

The iced-x86 build system is designed to support multiple language implementations from a shared Rust core. Each language has its own build script that handles the specific requirements of that language ecosystem. The CI/CD pipeline automates the build, test, and release process across all supported languages and platforms.

For more information about the CI/CD pipeline and testing framework, refer to [CI/CD Workflow](#5.2) and [Testing Framework](#5.3).

---

# Page: CI/CD Workflow

# CI/CD Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the iced-x86 project. It covers how the codebase is automatically built, tested, and deployed across multiple language implementations. For information about the actual build process and how to build the project manually, see [Build Process](#5.1).

## Overview

The iced-x86 project maintains implementations for multiple programming languages (Rust, C#, Java, JavaScript, Python, and Lua), requiring a sophisticated CI/CD pipeline to ensure consistent quality across all implementations. The pipeline is built using GitHub Actions and consists of two main workflows:

1. **CI Workflow** - Triggered on push to master and pull requests, responsible for building and testing the code
2. **CD Workflow** - Triggered when creating a GitHub release, responsible for building and publishing packages

```mermaid
flowchart TD
    subgraph "CI/CD Triggers"
        Push["Push to master"]
        PR["Pull Request"]
        Release["Create Release"]
    end
    
    subgraph "GitHub Actions Workflows"
        BuildYml["build.yml"]
        ReleaseYml["release.yml"]
    end
    
    Push --> BuildYml
    PR --> BuildYml
    Release --> ReleaseYml
    
    subgraph "Results"
        Tests["Run Tests"]
        Coverage["Generate Coverage"]
        Packages["Publish Packages"]
    end
    
    BuildYml --> Tests
    BuildYml --> Coverage
    ReleaseYml --> Tests
    ReleaseYml --> Packages
```

Sources: [.github/workflows/build.yml:2-18](), [.github/workflows/release.yml:1-5]()

## CI Workflow Configuration

The CI workflow is defined in `.github/workflows/build.yml` and is responsible for testing code changes on push to master and on pull requests. It ensures that changes don't break existing functionality.

### Trigger Conditions

The workflow is triggered only when specific files change, to avoid running unnecessarily:

```mermaid
flowchart TD
    Push["Push to master"] --> PathFilter
    PR["Pull Request"] --> PathFilter
    
    subgraph "Path Filters"
        PathFilter{".github/workflows/build.yml\nbuild/**\nsrc/**\n!**.md"}
    end
    
    PathFilter -- "Match" --> RunCI["Run CI Workflow"]
    PathFilter -- "No Match" --> Skip["Skip CI Workflow"]
```

Sources: [.github/workflows/build.yml:3-18]()

### Environment Configuration

The workflow sets up several environment variables that are shared across all jobs:

| Variable | Value | Purpose |
|----------|-------|---------|
| `CI_REQ_DOTNET_SDK_VER` | '8.0.x' | Required .NET SDK version |
| `CI_NODE_MIN_VER` | 'latest' | Required Node.js version |
| `RUSTFLAGS` | '-D warnings' | Treat Rust warnings as errors |
| `MACOSX_DEPLOYMENT_TARGET` | '10.12' | Min macOS version for binaries |
| `JAVA_DISTRIBUTION` | 'temurin' | Java distribution to use |
| `JAVA_VERSION` | '8' | Java version to use |

Sources: [.github/workflows/build.yml:21-27]()

### Build Jobs

The CI workflow consists of several build jobs, one for each language implementation:

```mermaid
flowchart TD
    subgraph "CI Workflow Jobs"
        BuildDotnet["build-dotnet\nC# Build & Test"]
        BuildJava["build-java\nJava Build & Test"]
        BuildRust["build-rust\nRust Build & Test"]
        BuildJS["build-rust-js-wasm\nJS/WASM Build & Test"]
        BuildPython["build-rust-python-linux-x64\nPython Build & Test"]
        BuildLua["build-rust-lua\nLua Build & Test"]
    end
    
    subgraph "Artifacts"
        NuPkg["NuGet Packages"]
        JavaArtifacts["Java Artifacts"]
        NPMArtifacts["NPM Package"]
        Coverage["Coverage Reports"]
    end
    
    BuildDotnet --> NuPkg
    BuildDotnet --> Coverage
    BuildJava --> JavaArtifacts
    BuildRust --> Coverage
    BuildJS --> NPMArtifacts
```

Sources: [.github/workflows/build.yml:35-260]()

#### C# Build Job

The C# build job:
1. Sets up the .NET SDK
2. Runs the `build/build-dotnet` script with `--quick-check` flag
3. Uploads NuGet packages as artifacts
4. Uploads coverage report
5. Sends coverage data to Codecov when running on master branch

Sources: [.github/workflows/build.yml:35-78]()

#### Java Build Job

The Java build job:
1. Sets up Java 8
2. Runs the `build/build-java` script with `--quick-check` flag
3. Uploads Java artifacts

Sources: [.github/workflows/build.yml:84-107]()

#### Rust Build Job

The Rust build job:
1. Installs Rust
2. Installs kcov for coverage
3. Runs the `build/build-rust` script with tests and coverage generation
4. Uploads coverage report
5. Sends coverage data to Codecov when running on master branch

Sources: [.github/workflows/build.yml:113-158]()

#### JavaScript/WASM Build Job

The JavaScript build job:
1. Installs Rust
2. Sets up Node.js
3. Installs wasm-pack
4. Runs the `build/build-js` script
5. Uploads npm package as artifact

Sources: [.github/workflows/build.yml:164-195]()

#### Python Build Job

The Python build job:
1. Installs Rust
2. Sets up Python 3.8
3. Installs Python requirements
4. Runs the `build/build-python` script

Sources: [.github/workflows/build.yml:200-226]()

#### Lua Build Job

The Lua build job:
1. Installs Rust
2. Installs StyLua for formatting
3. Installs Lua and dependencies
4. Runs the `build/build-lua` script

Sources: [.github/workflows/build.yml:232-265]()

## CD Workflow Configuration

The CD workflow is defined in `.github/workflows/release.yml` and is triggered when a new release is created in GitHub. It builds packages for all supported languages and platforms, and publishes them to their respective package repositories.

### Release Build Jobs

The CD workflow includes the same build jobs as the CI workflow but runs them on multiple platforms:

```mermaid
flowchart TD
    Release["GitHub Release Created"] --> ReleaseYml["release.yml Workflow"]
    
    ReleaseYml --> BuildDotnet["Build C# (Windows/Linux/macOS)"]
    ReleaseYml --> BuildJava["Build Java (Windows/Linux/macOS)"]
    ReleaseYml --> BuildRust["Build Rust (Windows/Linux/macOS)"]
    ReleaseYml --> BuildJS["Build JS (Windows/Linux/macOS)"]
    ReleaseYml --> BuildPythonLinuxX64["Build Python (Linux x64)"]
    ReleaseYml --> BuildPythonLinuxX86["Build Python (Linux x86)"]
    ReleaseYml --> BuildPythonMacOS["Build Python (macOS)"]
    ReleaseYml --> BuildPythonWinX64["Build Python (Windows x64)"]
    ReleaseYml --> BuildPythonWinX86["Build Python (Windows x86)"]
    
    BuildDotnet & BuildJava & BuildRust & BuildJS & BuildPythonLinuxX64 & BuildPythonLinuxX86 & BuildPythonMacOS & BuildPythonWinX64 & BuildPythonWinX86 --> UploadFiles["upload-files Job"]
    
    UploadFiles --> NuGet["Upload to NuGet"]
    UploadFiles --> CratesIo["Upload to crates.io"]
    UploadFiles --> PyPI["Upload to PyPI"]
    UploadFiles --> NPM["Upload to npm"]
    UploadFiles --> MavenCentral["Upload to Maven Central"]
```

Sources: [.github/workflows/release.yml:7-687]()

### Python Wheel Building

Python wheel building is more complex due to the need to support multiple platforms, Python versions, and PyPy:

```mermaid
flowchart TD
    subgraph "Python Build Jobs"
        LinuxX64["build-rust-python-linux-x64"]
        LinuxX86["build-rust-python-linux-x86"]
        MuslLinuxX64["build-rust-python-musllinux-x64"]
        MacOSX64["build-rust-python-macos-x64"]
        WinX64["build-rust-python-windows-x64"]
        WinX86["build-rust-python-windows-x86"]
    end
    
    LinuxX64 --> DockerManyLinux["Docker manylinux2014_x86_64"]
    LinuxX86 --> DockerManyLinuxI686["Docker manylinux2014_i686"]
    MuslLinuxX64 --> DockerMuslLinux["Docker musllinux_1_1_x86_64"]
    
    DockerManyLinux & DockerManyLinuxI686 & DockerMuslLinux --> BuildWheelsScript["build-wheels.sh Script"]
    MacOSX64 & WinX64 & WinX86 --> PyBuildWheelsScript["ci-py-build-wheels.sh Script"]
    
    BuildWheelsScript & PyBuildWheelsScript --> WheelArtifacts["Python Wheel Artifacts"]
```

Sources: [.github/workflows/release.yml:163-555](), [src/rust/iced-x86-py/build-wheels.sh:1-85](), [build/ci-py-build-wheels.sh:1-98](), [build/py-build-wheels-linux.sh:1-40]()

### Upload Files Job

The final job in the release workflow is `upload-files`, which is responsible for publishing packages to their respective package repositories:

```mermaid
flowchart TD
    subgraph "Artifacts"
        NuPkg["NuGet Packages"]
        JavaArtifacts["Java Artifacts"]
        NPMArtifacts["NPM Package"]
        PyWheels["Python Wheels"]
    end
    
    NuPkg --> VerifyDownloads["Verify Downloads"]
    JavaArtifacts --> VerifyDownloads
    NPMArtifacts --> VerifyDownloads
    PyWheels --> VerifyDownloads
    
    VerifyDownloads --> UploadChecks["Upload Checks"]
    
    UploadChecks --> PublishNuGet["Publish to NuGet"]
    UploadChecks --> PublishCratesIo["Publish to crates.io"]
    UploadChecks --> PublishPyPI["Publish to PyPI"]
    UploadChecks --> PublishNPM["Publish to npm"]
    UploadChecks --> PublishMaven["Publish to Maven Central"]
```

Sources: [.github/workflows/release.yml:561-687]()

## Build Scripts

The project uses a set of shell scripts to handle the build process for each language implementation. These scripts provide a consistent way to build and test the code both locally and in CI.

### Common Script Structure

Most build scripts follow a similar pattern:
1. Determine the root directory
2. Parse command-line arguments
3. Set up the environment
4. Run build and test steps
5. Generate artifacts

Sources: [build/build-python:1-35](), [build/build-js:1-31]()

### Python Build Script

The Python build script (`build/build-python`) handles building and testing the Python bindings:

```mermaid
flowchart TD
    Script["build-python Script"]
    
    Script --> VerifyLicense["Verify License File"]
    Script --> GenerateSDist["Generate Source Distribution"]
    Script --> PatchCargoToml["Patch Cargo.toml for Local Build"]
    Script --> GenerateWheel["Generate Wheel"]
    Script --> TestWheel["Test Wheel"]
    Script --> GenerateDocs["Generate Documentation"]
    Script --> MiscTests["Run Clippy, Fmt, PyLint, MyPy"]
    Script --> UndoPatch["Undo Cargo.toml Patch"]
```

Sources: [build/build-python:1-246]()

### JavaScript Build Script

The JavaScript build script (`build/build-js`) handles building and testing the JavaScript/WASM bindings:

```mermaid
flowchart TD
    Script["build-js Script"]
    
    Script --> BuildAndCheck["Build and Check Code"]
    Script --> TestCode["Test the Code"]
    Script --> GenRelease["Generate npm Package"]
```

Sources: [build/build-js:1-162]()

## Release Process

The release process starts by creating a new release in the GitHub UI, which triggers the release workflow.

### Creating a GitHub Release

1. Navigate to the "Releases" tab in the GitHub repository
2. Click "Draft a new release"
3. Set the tag version and title
4. Write release notes
5. Click "Publish release"

### Package Publishing Process

Once a release is created, the release workflow:

1. Builds packages for all supported languages and platforms
2. Collects artifacts from all build jobs
3. Verifies the artifacts
4. Publishes packages to their respective repositories:
   - NuGet for C# (.nupkg files)
   - crates.io for Rust
   - PyPI for Python (.whl and .tar.gz files)
   - npm for JavaScript (.tgz files)
   - Maven Central for Java

Sources: [.github/workflows/release.yml:561-687]()

## Dependency Management

The project uses Dependabot to keep dependencies up to date across all language implementations.

### Dependabot Configuration

Dependabot is configured to check for updates in:
- GitHub Actions workflows
- NuGet packages (C#)
- Maven packages (Java)
- Cargo crates (Rust)
- npm packages (JavaScript)

Updates are checked daily and automatically create pull requests when new versions are available.

```mermaid
flowchart TD
    Dependabot["Dependabot"]
    
    Dependabot --> GHActions["GitHub Actions Updates"]
    Dependabot --> NuGet["C# NuGet Updates"]
    Dependabot --> Maven["Java Maven Updates"]
    Dependabot --> Cargo["Rust Cargo Updates"]
    Dependabot --> NPM["JavaScript npm Updates"]
    
    GHActions & NuGet & Maven & Cargo & NPM --> PRs["Create Pull Requests"]
    PRs --> CI["CI Workflow Validation"]
    CI -- "Pass" --> Merge["Merge Updates"]
```

Sources: [.github/dependabot.yml:1-42]()

## Feature Flags and Conditional Building

The project uses feature flags to control which components are built. This is implemented differently in each language:

### Rust Feature Flags

In Rust, features are defined in `Cargo.toml` and checked via the `IcedFeatures` struct:

| Feature | Description |
|---------|-------------|
| `gas` | gas (AT&T) formatter |
| `intel` | Intel (xed) formatter |
| `masm` | masm formatter |
| `nasm` | nasm formatter |
| `fast_fmt` | fast formatter |
| `decoder` | decoder functionality |
| `encoder` | encoder functionality |
| `block_encoder` | block encoder functionality |
| `op_code_info` | opcode information |
| `instr_info` | instruction information |

Sources: [src/rust/iced-x86/src/iced_features.rs:1-80]()

### C# Conditional Compilation

In C#, features are controlled by preprocessor symbols:

| Symbol | Description |
|--------|-------------|
| `GAS` | gas (AT&T) formatter |
| `INTEL` | Intel (xed) formatter |
| `MASM` | masm formatter |
| `NASM` | nasm formatter |
| `FAST_FMT` | fast formatter |
| `DECODER` | decoder functionality |
| `ENCODER` | encoder functionality |
| `BLOCK_ENCODER` | block encoder functionality |
| `OPCODE_INFO` | opcode information |
| `INSTR_INFO` | instruction information |

Sources: [src/csharp/Intel/Iced/Intel/IcedFeatures.cs:1-158]()

## Conclusion

The iced-x86 project maintains a sophisticated CI/CD pipeline to ensure consistent quality across multiple language implementations. The pipeline automates building, testing, and deploying the code, making it easier to maintain and extend the project. The use of GitHub Actions and language-specific build scripts provides a flexible and efficient workflow for development and release.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/UnitTests/Intel/Decoder/DecoderTest16.txt](src/UnitTests/Intel/Decoder/DecoderTest16.txt)
- [src/UnitTests/Intel/Decoder/DecoderTest32.txt](src/UnitTests/Intel/Decoder/DecoderTest32.txt)
- [src/UnitTests/Intel/Decoder/DecoderTest64.txt](src/UnitTests/Intel/Decoder/DecoderTest64.txt)
- [src/UnitTests/Intel/Formatter/InstructionInfos64.txt](src/UnitTests/Intel/Formatter/InstructionInfos64.txt)
- [src/csharp/Intel/Generator/Encoder/EncoderTypesGen.cs](src/csharp/Intel/Generator/Encoder/EncoderTypesGen.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/DecEncTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/DecEncTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/MiscTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/MiscTests.cs)
- [src/csharp/Intel/Iced/Intel/DecoderInternal/OpCodeHandlers_Legacy.cs](src/csharp/Intel/Iced/Intel/DecoderInternal/OpCodeHandlers_Legacy.cs)
- [src/csharp/Intel/Iced/Intel/Encoder.cs](src/csharp/Intel/Iced/Intel/Encoder.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/EncoderOpCodeHandler.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/EncoderOpCodeHandler.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/Enums.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/Enums.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/OpCodeHandlers.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/OpCodeHandlers.cs)
- [src/csharp/Intel/Iced/Intel/EncoderInternal/OpHandlers.cs](src/csharp/Intel/Iced/Intel/EncoderInternal/OpHandlers.cs)
- [src/csharp/Intel/Iced/Intel/MemoryOperand.cs](src/csharp/Intel/Iced/Intel/MemoryOperand.cs)
- [src/rust/iced-x86/src/encoder.rs](src/rust/iced-x86/src/encoder.rs)
- [src/rust/iced-x86/src/encoder/handlers_table.rs](src/rust/iced-x86/src/encoder/handlers_table.rs)
- [src/rust/iced-x86/src/encoder/mem_op.rs](src/rust/iced-x86/src/encoder/mem_op.rs)
- [src/rust/iced-x86/src/encoder/op_code_handler.rs](src/rust/iced-x86/src/encoder/op_code_handler.rs)
- [src/rust/iced-x86/src/encoder/op_code_tbl.rs](src/rust/iced-x86/src/encoder/op_code_tbl.rs)
- [src/rust/iced-x86/src/encoder/ops.rs](src/rust/iced-x86/src/encoder/ops.rs)
- [src/rust/iced-x86/src/encoder/tests/dec_enc.rs](src/rust/iced-x86/src/encoder/tests/dec_enc.rs)
- [src/rust/iced-x86/src/encoder/tests/mod.rs](src/rust/iced-x86/src/encoder/tests/mod.rs)

</details>



The iced-x86 project employs a comprehensive testing framework to ensure correctness and reliability across its various components and language implementations. This page documents the architecture, methodologies, and tools used for testing the decoder, encoder, and related components within the project.

## Overview

The testing framework consists of a collection of test utilities, methodologies, and data files designed to validate the functionality of the iced-x86 library across different instruction sets, encoding formats, and edge cases. It focuses on ensuring:

1. Accurate decoding of x86/x64 machine code
2. Precise encoding of instructions
3. Consistency between encoding and decoding operations
4. Correct handling of all instruction variants and edge cases
5. Identical behavior across different language implementations (Rust, C#, Java, etc.)

```mermaid
flowchart TB
    subgraph "Testing Framework"
        TestData["Test Data Files"] --> DecoderTests
        TestData --> EncoderTests
        TestData --> RoundTripTests
        
        DecoderTests["Decoder Tests"] --> TestResults["Test Results"]
        EncoderTests["Encoder Tests"] --> TestResults
        RoundTripTests["Decode-Encode-Decode Tests"] --> TestResults
        InvalidInstrTests["Invalid Instruction Tests"] --> TestResults
        CrossPlatformTests["Cross-Platform Consistency Tests"] --> TestResults
    end
```

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs](), [src/rust/iced-x86/src/encoder/tests/dec_enc.rs](), [src/UnitTests/Intel/Decoder/DecoderTest64.txt](), [src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/DecEncTests.cs]()

## Test Data Structure

The foundation of the testing framework is a set of comprehensive test data files containing thousands of test cases. These files define expected behavior for every supported instruction in different modes (16-bit, 32-bit, and 64-bit).

### Test Case Format

Test cases are defined in plain text files with a structured format:

```
<hex bytes>, <instruction name>, <mnemonic>, <operand count>, <operand details>, [<flags>]
```

For example:
```
48 01 CE, Add_rm64_r64, Add, 2, op0=r;rsi op1=r;rcx
```

This represents:
- Machine code bytes: `48 01 CE`
- Instruction name: `Add_rm64_r64`
- Mnemonic: `Add`
- Number of operands: `2`
- Operand details: first operand is register RSI, second is register RCX

Test files also include cases for invalid instructions and special encoding requirements.

```mermaid
classDiagram
    class "TestCase" {
        +string HexBytes
        +string InstructionName
        +string Mnemonic
        +int OperandCount
        +string OperandDetails
        +string Flags
    }
    
    class "DecoderTestInfo" {
        +uint Bitness
        +Code Code
        +string HexBytes
        +string EncodedHexBytes
        +ulong IP
        +DecoderOptions Options
    }
    
    "TestCase" --> "DecoderTestInfo" : parsed into
```

Sources: [src/UnitTests/Intel/Decoder/DecoderTest64.txt:1-102](), [src/UnitTests/Intel/Decoder/DecoderTest32.txt:1-100](), [src/UnitTests/Intel/Decoder/DecoderTest16.txt:1-100]()

## Testing Methodologies

### Decoder Testing

Decoder testing verifies that binary machine code is correctly decoded into instruction objects with the proper properties.

Key aspects tested include:
- Correct identification of opcode, prefixes, and modifiers
- Proper extraction of operands
- Correct handling of different addressing modes
- Accurate calculation of instruction length
- Proper handling of 16-bit, 32-bit, and 64-bit modes

### Encoder Testing

Encoder testing validates that instruction objects are correctly encoded into machine code.

Key aspects tested include:
- Generation of correct machine code bytes
- Proper application of prefixes and modifiers
- Efficient encoding of operands
- Selection of optimal instruction encodings
- Handling of displacement and immediate values

### Round-Trip Testing

Round-trip testing combines decoder and encoder testing to ensure consistency between the two operations:

1. Decode an instruction from machine code
2. Encode the resulting instruction object
3. Verify that the encoded bytes match the original bytes

This methodology ensures that both the decoder and encoder have a consistent understanding of instruction semantics.

```mermaid
sequenceDiagram
    participant Original as "Original Bytes"
    participant Decoder
    participant Instruction as "Instruction Object"
    participant Encoder
    participant Encoded as "Encoded Bytes"
    
    Original->>Decoder: Decode
    Decoder->>Instruction: Create
    Instruction->>Encoder: Encode
    Encoder->>Encoded: Generate
    Encoded->>Original: Compare
```

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs:31-95](), [src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/DecEncTests.cs:14-67]()

### Invalid Instruction Testing

The framework includes extensive testing for invalid instructions and edge cases:

- Instructions with invalid prefixes
- Instructions with invalid operand combinations
- Instructions with invalid bit patterns
- Instructions not supported in specific modes (16/32/64-bit)

This ensures that the library handles error conditions gracefully and provides appropriate feedback.

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs:164-210](), [src/rust/iced-x86/src/encoder/tests/dec_enc.rs:16-81]()

## Test Implementation Details

### Prefix Validation

Extensive tests validate the handling of instruction prefixes:

- REX prefixes (in 64-bit mode)
- Mandatory prefixes (66h, F3h, F2h)
- VEX, EVEX, and XOP prefixes
- Lock prefixes
- Segment override prefixes

The tests verify both valid use cases and proper handling of invalid combinations.

```mermaid
flowchart TD
    subgraph "Prefix Testing"
        LockPrefix["Lock Prefix Tests"]
        REXPrefix["REX Prefix Tests"]
        MandatoryPrefix["Mandatory Prefix Tests"]
        VEXPrefix["VEX/EVEX/XOP Prefix Tests"]
        
        LockPrefix --> ValidLock["Valid Lock Usage"]
        LockPrefix --> InvalidLock["Invalid Lock Usage"]
        
        REXPrefix --> ValidREX["Valid REX Usage"]
        REXPrefix --> InvalidREX["Invalid REX Usage"]
        
        MandatoryPrefix --> ValidMandatory["Valid Mandatory Prefix"]
        MandatoryPrefix --> InvalidMandatory["Invalid Mandatory Prefix"]
        
        VEXPrefix --> ValidVEX["Valid VEX/EVEX/XOP"]
        VEXPrefix --> InvalidVEX["Invalid VEX/EVEX/XOP"]
    end
```

Sources: [src/rust/iced-x86/src/encoder/tests/dec_enc.rs:16-273]()

### WIG and LIG Instruction Testing

The framework includes specific tests for instructions with WIG (W-bit ignored) and LIG (L-bit ignored) behavior in VEX and EVEX encodings:

- Verifies that changing ignored bits doesn't affect instruction semantics
- Tests that non-ignored bits properly change instruction behavior
- Ensures consistent behavior across different encoding forms

Sources: [src/rust/iced-x86/src/encoder/tests/dec_enc.rs:310-496]()

### Memory Operand Testing

The testing framework thoroughly validates memory operand handling:

- Different base and index register combinations
- Various scale factors
- Different displacement sizes
- SIB encodings
- RIP-relative addressing
- Segment override prefixes

Special attention is given to edge cases like enforced SIB encodings and compressed displacements in EVEX instructions.

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs:356-452]()

## Cross-Platform Testing

The testing framework ensures consistent behavior across different language implementations:

- Identical test cases and methodologies for all implementations
- Cross-validation between Rust, C#, and other language versions
- Consistency in error handling and edge cases
- Identical encoding/decoding results across platforms

This approach ensures that users get the same reliable behavior regardless of which language implementation they use.

```mermaid
flowchart TD
    subgraph "Cross-Language Testing"
        TestData["Common Test Data"]
        
        TestData --> RustTests["Rust Tests"]
        TestData --> CSharpTests["C# Tests"]
        TestData --> JavaTests["Java Tests"]
        TestData --> OtherTests["Other Language Tests"]
        
        RustResults["Rust Results"] --> Comparison
        CSharpResults["C# Results"] --> Comparison
        JavaResults["Java Results"] --> Comparison
        OtherResults["Other Results"] --> Comparison
        
        RustTests --> RustResults
        CSharpTests --> CSharpResults
        JavaTests --> JavaResults
        OtherTests --> OtherResults
        
        Comparison["Results Comparison"]
    end
```

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs](), [src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/DecEncTests.cs]()

## Specialized Test Categories

### EVEX and VEX Specific Tests

The framework includes specialized tests for EVEX and VEX encodings:

- K-mask register tests
- Z-masking tests
- Broadcast memory operands
- Rounding control
- Suppress all exceptions (SAE)
- Vector length tests

These tests ensure proper handling of advanced AVX-512 features.

Sources: [src/rust/iced-x86/src/encoder/tests/dec_enc.rs:534-687]()

### OpCode Information Tests

The framework tests detailed instruction metadata through the `OpCodeInfo` system:

- Mnemonic validation
- Instruction flags
- CPU feature requirements
- Available modes (16/32/64-bit)
- Operand kinds and access types

This ensures accurate instruction information is provided to users.

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs:813-941]()

## Test Execution Pattern

The testing framework follows a consistent pattern for executing tests:

1. **Setup**: Create decoders/encoders with appropriate parameters
2. **Execution**: Perform the operation being tested
3. **Verification**: Compare results against expected values
4. **Edge Cases**: Test boundary conditions and special cases
5. **Error Handling**: Verify appropriate handling of error conditions

This methodical approach ensures thorough testing of all components.

```mermaid
flowchart LR
    Setup["Setup Test Environment"] --> Execute["Execute Operation"]
    Execute --> Verify["Verify Results"]
    Verify --> EdgeCases["Test Edge Cases"]
    EdgeCases --> ErrorHandling["Verify Error Handling"]
```

Sources: [src/rust/iced-x86/src/encoder/tests/mod.rs:46-95](), [src/csharp/Intel/Iced.UnitTests/Intel/EncoderTests/MiscTests.cs:13-59]()

## Summary

The iced-x86 testing framework provides comprehensive validation of the library's functionality through:

1. Extensive test data covering the full x86/x64 instruction set
2. Methodical testing of decoder and encoder components
3. Round-trip validation to ensure consistency
4. Thorough testing of edge cases and error conditions
5. Cross-platform validation across language implementations

This robust testing approach ensures the reliability and accuracy of the iced-x86 library in all supported scenarios.