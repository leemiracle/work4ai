<!-- source: DeepWiki mcp.deepwiki.com · repo Storyyeller/Krakatau · page 9 Advanced Parsing Components · fetched 2026-11-16 -->

# Advanced Parsing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/assemble/base_parser.rs](src/lib/assemble/base_parser.rs)
- [src/lib/assemble/flags.rs](src/lib/assemble/flags.rs)
- [src/lib/assemble/label.rs](src/lib/assemble/label.rs)

</details>



This document covers the low-level parsing utilities that form the foundation of Krakatau's assembly system. These components provide token management, flag parsing, and label handling primitives used by the higher-level class parser.

For information about the complete assembly system and class parsing, see [Assembler](#3.2). For details about the assembly language syntax itself, see [Assembly Language Specification](#5).

## Overview

The advanced parsing components consist of three main utilities:

- **BaseParser**: Core token stream management and primitive parsing operations
- **Flag System**: Java access flag parsing and accumulation 
- **Label Handling**: Position tracking for bytecode labels

These components operate at a lower abstraction level than the main class parser, providing reusable parsing primitives and specialized handling for common assembly language constructs.

## BaseParser Token Management

The `BaseParser` struct provides the fundamental token stream management for all assembly parsing operations. It wraps a peekable iterator over tokens and provides methods for safe token consumption with comprehensive error handling.

### Core Architecture

```mermaid
graph TD
    TokenStream["Token Stream<br/>Vec&lt;Token&gt;"] --> BaseParser["BaseParser<br/>Peekable Iterator"]
    BaseParser --> TokenOps["Token Operations<br/>next(), peek(), tryv()"]
    BaseParser --> TypeChecks["Type Checking<br/>assert_type(), has_type()"]
    BaseParser --> IntParsing["Integer Parsing<br/>u8(), u16(), i32(), etc."]
    BaseParser --> ErrorHandler["Error Generation<br/>ErrorMaker integration"]
    
    TokenOps --> ClassParser["Higher-level Parsers<br/>ClassParser"]
    TypeChecks --> ClassParser
    IntParsing --> ClassParser
    ErrorHandler --> ClassParser
```

Sources: [src/lib/assemble/base_parser.rs:21-33]()

### Token Consumption Methods

The `BaseParser` provides several methods for consuming tokens from the stream:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `next()` | Consume next token, error if EOF | `Result<Token, Error>` |
| `peek()` | Look at next token without consuming | `Result<Token, Error>` |
| `tryv(val)` | Try to consume specific string value | `bool` |
| `tryv2(val)` | Try to consume, return span if successful | `Option<Span>` |
| `val(val)` | Require specific string value | `Result<(), Error>` |

Sources: [src/lib/assemble/base_parser.rs:39-81]()

### Integer Parsing System

The parser includes a macro-based system for parsing integers of various types with range validation:

```mermaid
graph LR
    IntToken["Integer Token<br/>TokenType::IntLit"] --> IntMethod["int() method<br/>validates token type"]
    IntMethod --> MacroMethods["Macro-generated methods<br/>u8(), u16(), u32(), i8(), i16(), i32()"]
    MacroMethods --> RangeCheck["Range Validation<br/>MIN <= value <= MAX"]
    RangeCheck --> Result["Parsed Integer<br/>or Error"]
```

The `define_int_parse!` macro generates type-specific parsing methods that automatically validate ranges:

Sources: [src/lib/assemble/base_parser.rs:10-118]()

### Error Integration

`BaseParser` integrates with the error handling system through `ErrorMaker`, allowing it to generate detailed error messages with source location information. The parser implements `Deref` to provide direct access to error generation methods.

Sources: [src/lib/assemble/base_parser.rs:121-127]()

## Flag Parsing System

The flag parsing system handles Java access flags, which are represented as string tokens in assembly files and must be converted to their corresponding bit values.

### Flag Mapping

The system uses a static array `FLAG_PAIRS` containing 24 flag mappings from string names to bit values:

```mermaid
graph TD
    FlagTokens["Flag Tokens<br/>public, private, static, etc."] --> BinarySearch["Binary Search<br/>FLAG_PAIRS array"]
    BinarySearch --> BitValue["Flag Bit Value<br/>0x0001, 0x0002, etc."]
    BitValue --> Accumulator["FlagList<br/>Bitwise OR accumulation"]
    Accumulator --> FinalFlags["Combined Flags<br/>u16 bitset"]
```

### Flag Types

The supported flags cover all Java access modifiers and attributes:

| Category | Flags | Bit Values |
|----------|-------|------------|
| Access Modifiers | `public`, `private`, `protected` | `0x0001`, `0x0002`, `0x0004` |
| Class Modifiers | `static`, `final`, `abstract`, `interface` | `0x0008`, `0x0010`, `0x0400`, `0x0200` |
| Method Modifiers | `native`, `synchronized`, `strictfp` | `0x0100`, `0x0020`, `0x0800` |
| Special Flags | `synthetic`, `bridge`, `varargs` | `0x1000`, `0x0040`, `0x0080` |

Sources: [src/lib/assemble/flags.rs:5-30]()

### FlagList Accumulator

The `FlagList` struct provides a stateful accumulator for building flag bitsets:

- `new()`: Creates empty flag list
- `push(span)`: Attempts to add flag, returns error if invalid
- `flush()`: Returns final bitset and consumes the accumulator

The implementation uses binary search for efficient flag lookup and bitwise OR for accumulation.

Sources: [src/lib/assemble/flags.rs:40-58]()

## Label and Position Handling

The label system provides position tracking for bytecode instructions and jump targets through a simple `Pos` struct.

```mermaid
graph LR
    BytecodePos["Bytecode Position<br/>u32 offset"] --> PosStruct["Pos(u32)<br/>Position wrapper"]
    PosStruct --> LabelRef["Label References<br/>Jump targets, etc."]
```

This minimal structure wraps a 32-bit position value used for tracking locations within bytecode sequences.

Sources: [src/lib/assemble/label.rs:1-3]()

## Integration with Assembly Pipeline

These advanced parsing components integrate into the broader assembly parsing pipeline:

```mermaid
graph TD
    subgraph "Assembly Pipeline"
        Tokenizer["Tokenizer<br/>String → Tokens"]
        BaseParser["BaseParser<br/>Token Management"]
        FlagParser["Flag Parsing<br/>Access Flags"]
        LabelTracker["Label Tracking<br/>Positions"]
        ClassParser["ClassParser<br/>High-level Assembly"]
    end
    
    Tokenizer --> BaseParser
    BaseParser --> FlagParser
    BaseParser --> LabelTracker
    BaseParser --> ClassParser
    FlagParser --> ClassParser
    LabelTracker --> ClassParser
    
    ClassParser --> ConstantPool["Constant Pool<br/>Builder"]
    ClassParser --> BinaryGen["Binary Generation<br/>Class File Output"]
```

The `BaseParser` serves as the foundation, providing token stream management that both the flag parsing system and higher-level class parser depend on. The flag system operates as a specialized component called by the class parser when processing access modifiers, while label tracking supports bytecode generation and jump target resolution.

Sources: [src/lib/assemble/base_parser.rs:21-33](), [src/lib/assemble/flags.rs:40-58](), [src/lib/assemble/label.rs:1-3]()