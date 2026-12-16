<!-- source: DeepWiki mcp.deepwiki.com · repo WINSDK/bite · page 3 Instruction Decoders · fetched 2026-11-16 -->

# Instruction Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder-x86_64/src/long_mode/display.rs](decoder-x86_64/src/long_mode/display.rs)
- [decoder-x86_64/src/long_mode/mod.rs](decoder-x86_64/src/long_mode/mod.rs)
- [decoder-x86_64/src/protected_mode/display.rs](decoder-x86_64/src/protected_mode/display.rs)
- [decoder-x86_64/src/protected_mode/mod.rs](decoder-x86_64/src/protected_mode/mod.rs)
- [decoder/src/lib.rs](decoder/src/lib.rs)

</details>



The Instruction Decoders system provides the core functionality for parsing binary machine code instructions from various CPU architectures. This subsystem is responsible for transforming raw bytes from a binary file into structured instruction objects that can be analyzed, displayed, and processed by other components of BiTE. 

For information about the processor system that uses these decoders, see [Processor System](#2.1).

## Architecture Overview

The decoder system uses a trait-based architecture that allows for a consistent interface across multiple CPU architectures while permitting architecture-specific implementations. This design makes it easy to extend BiTE with new architecture support while reusing common infrastructure.

### Instruction Decoder Architecture

```mermaid
classDiagram
    class Decodable {
        <<trait>>
        +type Instruction: Decoded
        +decode(reader: &mut Reader) -> Result
        +max_width() -> usize
    }
    
    class Decoded {
        <<trait>>
        +width() -> usize
        +tokens(symbols: &Index) -> Vec~Token~
        +update_rel_addrs(addr, prev_inst)
    }
    
    class Reader {
        -start: *const u8
        -position: *const u8
        -end: *const u8
        -mark: *const u8
        +next() -> Option~u8~
        +mark()
        +offset() -> usize
    }
    
    class ToTokens {
        <<trait>>
        +tokenize(stream, symbols)
    }
    
    class X86_64Decoder {
        +decode(reader) -> Result
    }
    
    class ARMDecoder {
        +decode(reader) -> Result
    }
    
    class RISCVDecoder {
        +decode(reader) -> Result
    }
    
    class MIPSDecoder {
        +decode(reader) -> Result
    }
    
    Decodable <|.. X86_64Decoder
    Decodable <|.. ARMDecoder
    Decodable <|.. RISCVDecoder
    Decodable <|.. MIPSDecoder
    
    Decoded --|> ToTokens
    
    X86_64Decoder --> "X86_64Instruction"
    ARMDecoder --> "ARMInstruction"
    RISCVDecoder --> "RISCVInstruction"
    MIPSDecoder --> "MIPSInstruction"
```

Sources: [decoder/src/lib.rs:59-78]()

## Core Decoding Framework

The core framework provides the shared interfaces and utilities needed by all architecture-specific decoders.

### Decoder Traits

The decoder system is built around two primary traits:

1. **Decodable**: Implemented by architecture-specific decoder types. Provides methods to decode instruction bytes into structured instruction objects.

2. **Decoded**: Implemented by architecture-specific instruction types. Defines properties and behaviors that all decoded instructions must provide.

```mermaid
flowchart TD
    A["Input Binary"] --> B["Reader~bytes~"]
    B --> C["Decoder.decode()"]
    
    C --> D{"Success?"}
    D -->|"Yes"| E["Instruction Object"]
    D -->|"No"| F["Error"]
    
    E --> G["Tokenization"]
    G --> H["Display"]
    
    subgraph "Decodable Trait"
        C
    end
    
    subgraph "Decoded Trait"
        E --> I["width()"]
        E --> J["tokenize()"]
        E --> K["update_rel_addrs()"]
    end
```

The key traits are defined in the decoder crate:

- **Decodable**: A trait that defines how to decode binary instructions
  ```rust
  pub trait Decodable {
      type Instruction: Decoded;
      fn decode(&self, reader: &mut Reader) -> Result<Self::Instruction, Error>;
      fn max_width(&self) -> usize;
  }
  ```

- **Decoded**: A trait that defines properties and behaviors of decoded instructions
  ```rust
  pub trait Decoded: ToTokens {
      fn width(&self) -> usize;
      fn tokens(&self, symbols: &Index) -> Vec<Token>;
      fn update_rel_addrs(&mut self, addr: usize, prev_inst: Option<&Self>);
  }
  ```

- **ToTokens**: A trait for converting instructions to display tokens
  ```rust
  pub trait ToTokens {
      fn tokenize(&self, stream: &mut TokenStream, symbols: &Index);
  }
  ```

Sources: [decoder/src/lib.rs:59-71](), [decoder/src/lib.rs:73-78]()

### Reader Implementation

The `Reader` struct provides a safe and efficient way to read binary data while decoding instructions. It maintains internal pointers to manage the current position, marking positions for later reference, and handling buffer bounds.

```mermaid
classDiagram
    class Reader {
        -start: *const u8
        -position: *const u8
        -end: *const u8
        -mark: *const u8
        +new(data: &[u8]) -> Reader
        +next() -> Option~u8~
        +next_n(buf: &mut [u8]) -> Option~()~
        +mark()
        +offset() -> usize
        +total_offset() -> usize
    }
```

Key methods of the `Reader` include:
- `next()`: Retrieve the next byte from the input stream
- `mark()`: Mark the current position for later reference
- `offset()`: Determine how many bytes were consumed since the last mark

Sources: [decoder/src/lib.rs:80-158]()

### Error Handling

The decoder framework includes a robust error handling system to gracefully handle unexpected or invalid instruction encodings.

```mermaid
classDiagram
    class Error {
        +kind: ErrorKind
        -size: u8
        +new(kind: ErrorKind, size: usize) -> Self
        +size() -> usize
    }
    
    class ErrorKind {
        <<enum>>
        InvalidOpcode
        InvalidOperand
        InvalidPrefixes
        InvalidRegister
        ExhaustedInput
        TooLong
        IncompleteDecoder
        Incomplete
        Nonconforming
        Undefined
        Unpredictable
    }
    
    Error *-- ErrorKind
```

The error system categorizes decoding errors into specific kinds, helping tools understand exactly what went wrong during decoding.

Sources: [decoder/src/lib.rs:8-57]()

## Architecture-Specific Decoders

The framework supports multiple CPU architectures through specialized decoders. Each architecture implements the common interfaces while handling its unique instruction encoding.

### x86_64 Decoder

The x86_64 decoder handles both 32-bit (protected mode) and 64-bit (long mode) x86 instructions.

```mermaid
classDiagram
    class Instruction {
        +regs[]: RegSpec
        +opcode: Opcode
        +operand_count: u8
        +operands[]: OperandSpec
        +width(): usize
        +opcode(): Opcode
        +operand(idx): Operand
    }
    
    class RegSpec {
        +num: u8
        +bank: RegisterBank
        +class(): RegisterClass
        +width(): u8
        +name(): &'static str
    }
    
    class Operand {
        <<enum>>
        +ImmediateI8(i8)
        +ImmediateU8(u8)
        +Register(RegSpec)
        +DisplacementU32(u32)
        +DisplacementU64(u64)
        +RegDeref(RegSpec)
        +RegDisp(RegSpec, i32)
        +...
    }
    
    class Opcode {
        <<enum>>
        +ADD
        +SUB
        +MOV
        +CALL
        +JMP
        +...
    }
    
    Instruction *-- "1..n" RegSpec
    Instruction o-- "1" Opcode
    Instruction o-- "0..n" Operand
    Operand o-- RegSpec
```

The x86_64 decoder handles the complex encoding of x86 instructions, including prefixes, operand decoding, and instruction validation.

Sources: [decoder-x86_64/src/long_mode/mod.rs:359-486](), [decoder-x86_64/src/protected_mode/mod.rs:304-396]()

### Register Specifications

Each architecture has a specific system for representing CPU registers. The `RegSpec` structure encapsulates register information, including:

- Register number
- Register bank/class (e.g., general purpose, floating point, vector)
- Register width and properties

```mermaid
classDiagram
    class RegSpec {
        +num: u8
        +bank: RegisterBank
        +num() -> u8
        +class() -> RegisterClass
        +name() -> &'static str
        +width() -> u8
    }
    
    class RegisterClass {
        +kind: RegisterBank
        +name() -> &'static str
        +width() -> u8
    }
    
    class RegisterBank {
        <<enum>>
        +Q, D, W, B, rB
        +CR, DR, S
        +X, Y, Z
        +ST, MM, K
        +RIP, EIP, RFlags, EFlags
    }
    
    RegSpec *-- RegisterBank
    RegisterClass *-- RegisterBank
```

The x86_64 implementation has a rich set of registers across multiple classes, including general-purpose registers, segment registers, vector registers, and special-purpose registers.

Sources: [decoder-x86_64/src/long_mode/mod.rs:30-348](), [decoder-x86_64/src/protected_mode/mod.rs:30-291]()

## Instruction Representation

Each decoded instruction is represented as a structured object with properties like:

- Opcode: The specific operation to be performed
- Operands: The data or registers the instruction operates on
- Width: The size of the instruction in bytes
- Machine-specific flags and prefixes

### Operands System

Operands represent the arguments to machine instructions and can take many forms depending on the architecture.

```mermaid
classDiagram
    class Operand {
        <<enum>>
        +ImmediateI8(i8)
        +ImmediateU8(u8)
        +ImmediateI16(i16)
        +ImmediateU16(u16)
        +ImmediateI32(i32)
        +ImmediateI64(i64)
        +Register(RegSpec)
        +RegDeref(RegSpec)
        +RegDisp(RegSpec, i32)
        +RegIndexBaseScaleDisp(RegSpec, RegSpec, u8, i32)
        +...
        +is_memory() -> bool
        +width() -> Option~u8~
    }
    
    class OperandTokenization {
        +tokenize(stream, symbols, imm_override)
        +tokenize_symbolic(stream, symbols, addr) -> bool
    }
    
    Operand -- OperandTokenization
```

The operand system is particularly rich in the x86 architecture, supporting complex addressing modes like base+index+scale+displacement.

Sources: [decoder-x86_64/src/long_mode/mod.rs:359-814](), [decoder-x86_64/src/protected_mode/mod.rs:304-756]()

## Tokenization and Display

The decoder system includes functionality to convert decoded instructions into displayable tokens, including support for resolving symbolic addresses and formatting with appropriate syntax.

```mermaid
flowchart TD
    A["Decoded Instruction"] --> B["tokenize()"]
    B --> C["TokenStream"]
    
    C --> D{"Memory Operand?"}
    D -->|"Yes"| E["Format [reg+offset]"]
    D -->|"No"| F["Format based on type"]
    
    F --> G{"Immediate Value?"}
    G -->|"Yes"| H["Try symbolic resolution"]
    G -->|"No"| I["Format as register/etc."]
    
    H --> J{"Symbol Found?"}
    J -->|"Yes"| K["Show symbol name"]
    J -->|"No"| L["Show hex value"]
    
    E --> M["Final TokenStream"]
    K --> M
    L --> M
    I --> M
```

The tokenization system converts instructions into a stream of styled tokens that can be rendered in the UI, with support for:

- Syntax highlighting
- Symbol resolution (converting addresses to function/variable names)
- Architecture-specific formatting conventions

Sources: [decoder-x86_64/src/long_mode/display.rs:262-712](), [decoder-x86_64/src/protected_mode/display.rs:254-661]()

### Hex Encoding

The decoder implements efficient methods for formatting immediate values and addresses as hexadecimal strings:

- `encode_hex`: For signed integer values
- `encode_uhex`: For unsigned integer values

These functions generate hexadecimal representations with appropriate prefixes and padding.

Sources: [decoder/src/lib.rs:182-264]()

## Integration with BiTE

The instruction decoders play a critical role in BiTE's binary analysis pipeline:

```mermaid
flowchart LR
    A["Binary File"] --> B["File Format Detection"]
    B --> C["Section Extraction"]
    C --> D["Architecture Detection"]
    
    D --> E["Select Appropriate Decoder"]
    E --> F["Decode Instructions"]
    F --> G["Build Instruction Map"]
    G --> H["Create Code Blocks"]
    H --> I["Tokenize for Display"]
    I --> J["Render in GUI"]
    
    subgraph "Instruction Decoders System"
        E
        F
        G
    end
```

The decoded instructions feed into the higher-level analysis components of BiTE, enabling features like:

- Disassembly listings
- Control flow analysis
- Cross-references
- Function identification

## Supporting New Architectures

To add support for a new CPU architecture, implement the following components:

1. Create a new decoder crate that implements the `Decodable` trait
2. Define instruction, operand, and register types specific to the architecture
3. Implement the `Decoded` trait for the instruction type
4. Add appropriate display/tokenization functionality
5. Integrate with architecture detection in the processor system

The modular design makes it straightforward to extend BiTE with support for additional architectures while maintaining a consistent user experience.

Sources: [decoder/src/lib.rs:73-78]()

---

