<!-- source: DeepWiki mcp.deepwiki.com · repo icedland/iced · page 3 Language Implementations · fetched 2026-11-16 -->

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

