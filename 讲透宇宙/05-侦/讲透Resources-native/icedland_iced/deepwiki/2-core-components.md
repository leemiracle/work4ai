<!-- source: DeepWiki mcp.deepwiki.com · repo icedland/iced · page 2 Core Components · fetched 2026-11-16 -->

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

