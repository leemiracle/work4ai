<!-- source: DeepWiki mcp.deepwiki.com · repo icedland/iced · page 1 Overview · fetched 2026-11-16 -->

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

