<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/jiter · extra page String Decoding · fetched 2026-11-25 -->

# String Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter/src/simd_aarch64.rs](crates/jiter/src/simd_aarch64.rs)
- [crates/jiter/src/string_decoder.rs](crates/jiter/src/string_decoder.rs)

</details>



This document covers the string parsing and decoding system within jiter's core parsing components. It details how JSON strings are processed, including escape sequence handling, UTF-8 validation, and SIMD optimizations for high-performance parsing.

For information about the broader parsing system architecture, see [Parsing Components](#2.3). For number parsing specifics, see [Number Decoding](#2.3.2).

## Architecture Overview

The string decoding system is built around the `AbstractStringDecoder` trait which provides a flexible interface for different string parsing strategies. The system uses a "tape" buffer approach to handle escape sequences efficiently while optimizing for the common case of escape-free strings.

### String Decoder Architecture

```mermaid
graph TB
    subgraph "String Decoder Interface"
        ASD["AbstractStringDecoder<'t, 'j>"]
        ASD --> SD["StringDecoder"]
        ASD --> SDR["StringDecoderRange"]
    end
    
    subgraph "Output Types"
        SO["StringOutput<'t, 'j>"]
        SO --> SOT_Tape["StringOutputType::Tape(&str)"]
        SO --> SOT_Data["StringOutputType::Data(&str)"]
        Range["Range<usize>"]
    end
    
    subgraph "Processing Components"
        SC["StringChunk"]
        SC --> SC_End["StringEnd"]
        SC --> SC_Backslash["Backslash"]
        
        Tape["Tape (Vec<u8>)"]
        
        DC["decode_chunk()"]
        DT["decode_to_tape()"]
        PE["parse_escape()"]
    end
    
    subgraph "Optimization Layer"
        SIMD["SIMD (AArch64)"]
        Fallback["Fallback Implementation"]
        ASCII["ASCII Fast Path"]
    end
    
    SD --> SO
    SDR --> Range
    
    SD --> DC
    SD --> DT
    DT --> Tape
    DT --> PE
    
    DC --> SIMD
    DC --> Fallback
    DC --> SC
    
    SO --> ASCII
    
    style ASD fill:#e1f5fe
    style SD fill:#f3e5f5
    style SO fill:#e8f5e8
    style SIMD fill:#fff3e0
```

**Sources:** [crates/jiter/src/string_decoder.rs:11-23](), [crates/jiter/src/string_decoder.rs:25-25](), [crates/jiter/src/string_decoder.rs:411-411]()

## Core Components

### AbstractStringDecoder Trait

The `AbstractStringDecoder` trait defines the interface for string parsing with lifetime parameters `'t` (tape lifetime) and `'j` (JSON data lifetime). The tape must be a reusable buffer to minimize allocations.

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `decode` | `data: &'j [u8]`, `index: usize`, `tape: &'t mut Tape`, `allow_partial: bool` | `JsonResult<(Self::Output, usize)>` | Parse string starting at index |

**Sources:** [crates/jiter/src/string_decoder.rs:11-23]()

### StringOutput System

The `StringOutput` type provides memory-efficient string representation through a safety boundary that tracks ASCII-only status. This invariant allows the parser to skip expensive UTF-8 validation when the string is known to be ASCII.

```mermaid
graph LR
    subgraph "StringOutput Safety Boundary"
        SO["StringOutput<'t, 'j>"]
        SO --> SOT["StringOutputType<'t, 'j>"]
        SO --> ASCII_FLAG["ascii_only: bool"]
    end
    
    subgraph "Output Variants"
        SOT --> Tape_Ref["Tape(&'t str)"]
        SOT --> Data_Ref["Data(&'j str)"]
    end
    
    subgraph "Conversions"
        SO --> String_Conv["String"]
        SO --> Cow_Conv["Cow<'j, str>"]
    end
    
    subgraph "Safety Constructors"
        Tape_Unsafe["unsafe fn tape(data, ascii_only)"]
        Data_Unsafe["unsafe fn data(data, ascii_only)"]
    end
    
    Tape_Unsafe --> SO
    Data_Unsafe --> SO
```

**Sources:** [crates/jiter/src/string_decoder.rs:38-107](), [crates/jiter/src/string_decoder.rs:28-34]()

## Processing Workflow

### String Parsing Flow

The string decoder follows a two-phase approach: a fast path for escape-free strings (borrowing directly from the source data) and a slow path for strings with escape sequences (copying to the `Tape`).

```mermaid
graph TD
    Start["decode(data, index, tape, allow_partial)"]
    Start --> StartIndex["start = index + 1"]
    
    StartIndex --> DecodeChunk["decode_chunk(data, start, true, allow_partial)"]
    
    DecodeChunk --> ChunkResult{StringChunk Result}
    
    ChunkResult --> StringEnd["StringChunk::StringEnd"]
    ChunkResult --> Backslash["StringChunk::Backslash"]
    
    StringEnd --> FastPath["Fast Path: to_str()"]
    FastPath --> DataOutput["StringOutput::data()"]
    
    Backslash --> SlowPath["Slow Path: decode_to_tape()"]
    SlowPath --> EscapeLoop["Escape Processing Loop"]
    EscapeLoop --> HandleEscape["Handle Escape Sequences"]
    HandleEscape --> TapeOutput["StringOutput::tape()"]
    
    subgraph "Escape Processing"
        HandleEscape --> SimpleEscape["Simple: \\n, \\t, \\r, etc."]
        HandleEscape --> UnicodeEscape["Unicode: \\uXXXX"]
        UnicodeEscape --> ParseU4["parse_u4()"]
        UnicodeEscape --> SurrogatePair["Surrogate Pair Handling"]
    end
```

**Sources:** [crates/jiter/src/string_decoder.rs:115-133](), [crates/jiter/src/string_decoder.rs:135-196]()

### Escape Sequence Handling

The decoder supports all standard JSON escape sequences. When a backslash is encountered, the `decode_to_tape` function switches to copying data into the provided `Tape` buffer and processing escapes.

| Escape | Byte | Decoded |
|--------|------|---------|
| `\"` | `b'"'` | `"` |
| `\\` | `b'\\'` | `\` |
| `\/` | `b'/'` | `/` |
| `\b` | `b'b'` | `\x08` |
| `\f` | `b'f'` | `\x0C` |
| `\n` | `b'n'` | `\n` |
| `\r` | `b'r'` | `\r` |
| `\t` | `b't'` | `\t` |
| `\uXXXX` | `b'u'` | Unicode character via `parse_escape` |

**Sources:** [crates/jiter/src/string_decoder.rs:149-172](), [crates/jiter/src/string_decoder.rs:358-406]()

## SIMD Optimizations

### AArch64 SIMD Implementation

On AArch64 platforms, string parsing leverages NEON SIMD instructions to process 16 bytes at a time. The implementation checks for quotes (end of string), backslashes (escape start), control characters (invalid), and non-ASCII bytes.

```mermaid
graph TB
    subgraph "decode_string_chunk() Flow"
        Input["data, index, ascii_only, allow_partial"]
        Input --> LoadChunk["Load 16-byte SIMD chunk"]
        
        LoadChunk --> MaskCalc["string_ascii_mask()"]
        MaskCalc --> MaskCheck{All ASCII?}
        
        MaskCheck -->|Yes| Continue["index += 16, continue"]
        MaskCheck -->|No| ArrayDecode["StringChunk::decode_array()"]
        
        ArrayDecode --> Result{Result}
        Result -->|Some| Return["Return result"]
        Result -->|None| SetNonASCII["ascii_only = false"]
        
        Continue --> LoadChunk
        SetNonASCII --> LoadChunk
        
        subgraph "SIMD Mask Operations"
            MaskCalc --> Quote["simd_eq_16(byte_vec, QUOTE_16)"]
            MaskCalc --> Backslash["simd_eq_16(byte_vec, BACKSLASH_16)"]
            MaskCalc --> Control["simd_lt_16(byte_vec, CONTROL_16)"]
            MaskCalc --> NonASCII["simd_gt_16(byte_vec, ASCII_MAX_16)"]
        end
    end
    
    subgraph "Fallback"
        NoChunk["No 16-byte chunk available"]
        NoChunk --> Fallback["StringChunk::decode_fallback()"]
    end
    
    LoadChunk --> NoChunk
```

**Sources:** [crates/jiter/src/simd_aarch64.rs:194-221](), [crates/jiter/src/simd_aarch64.rs:223-239](), [crates/jiter/src/string_decoder.rs:207-215]()

### Character Classification

The system uses lookup tables for efficient character classification when SIMD is not available or when processing the remainder of a string.

```mermaid
graph LR
    subgraph "Classification Tables"
        JSON_ASCII["JSON_ASCII[256]"]
        CHAR_TYPE["CHAR_TYPE[256]"]
    end
    
    subgraph "JSON_ASCII Values"
        JSON_ASCII --> CT_False["Control Chars: false"]
        JSON_ASCII --> QU_False["Quote: false"]
        JSON_ASCII --> BS_False["Backslash: false"]
        JSON_ASCII --> Simple_True["Simple ASCII: true"]
        JSON_ASCII --> HI_False["High Bytes: false"]
    end
    
    subgraph "CHAR_TYPE Values"
        CHAR_TYPE --> CT_Control["ControlChar"]
        CHAR_TYPE --> CT_Quote["Quote"]
        CHAR_TYPE --> CT_Backslash["Backslash"]
        CHAR_TYPE --> CT_Other["Other"]
    end
    
    ByteInput["Input Byte"] --> JSON_ASCII
    ByteInput --> CHAR_TYPE
```

**Sources:** [crates/jiter/src/string_decoder.rs:281-306](), [crates/jiter/src/string_decoder.rs:321-345]()

## StringDecoderRange

`StringDecoderRange` is a specialized implementation used when the actual string content isn't needed immediately, but the string must be validated and its boundaries identified. It returns a `Range<usize>` pointing into the original JSON data.

```mermaid
graph TD
    SDR["StringDecoderRange::decode()"]
    SDR --> SkipQuote["index += 1, start = index"]
    
    SkipQuote --> ChunkLoop["decode_chunk() loop"]
    ChunkLoop --> ChunkType{StringChunk}
    
    ChunkType -->|StringEnd| ReturnRange["Return start..index range"]
    ChunkType -->|Backslash| HandleEscape["Handle escape validation"]
    
    HandleEscape --> ValidateEscape["Validate escape sequence"]
    ValidateEscape --> NextChunk["Continue to next chunk"]
    NextChunk --> ChunkLoop
```

**Sources:** [crates/jiter/src/string_decoder.rs:411-453]()

## Error Handling

The string decoder provides detailed error types and locations for malformed JSON strings.

| Error Type | Condition | Location |
|------------|-----------|----------|
| `ControlCharacterWhileParsingString` | Control char (< 0x20) | Current index |
| `EofWhileParsingString` | Unexpected end of input | Data length or current index |
| `InvalidEscape` | Invalid escape sequence | Escape character index |
| `InvalidUnicodeCodePoint` | Invalid UTF-8 sequence | UTF-8 error position + 1 |
| `LoneLeadingSurrogateInHexEscape` | Malformed surrogate pair | Unicode escape index |
| `UnexpectedEndOfHexEscape` | Incomplete `\uXXXX` | Incomplete position |

**Sources:** [crates/jiter/src/string_decoder.rs:235-235](), [crates/jiter/src/string_decoder.rs:246-246](), [crates/jiter/src/string_decoder.rs:353-353](), [crates/jiter/src/string_decoder.rs:361-380]()

---

