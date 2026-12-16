<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/jiter · extra page Number Decoding · fetched 2026-11-25 -->

# Number Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter/src/number_decoder.rs](crates/jiter/src/number_decoder.rs)
- [crates/jiter/tests/main.rs](crates/jiter/tests/main.rs)

</details>



The number decoding subsystem handles parsing of all numeric values in JSON input, including integers, floating-point numbers, and support for arbitrary-precision integers via `BigInt`. It also manages special values like `NaN` and `Infinity` when configured to do so.

For string parsing functionality, see [String Decoding](2.3.1). For overall parsing architecture, see [Parsing Components](2.3).

## Architecture Overview

The number decoding system is built around the `AbstractNumberDecoder` trait, which provides a common interface for different number parsing strategies.

```mermaid
graph TD
    subgraph "Number Decoder Trait System"
        ABD["AbstractNumberDecoder<br/>trait"]
        ABD --> NI["NumberInt<br/>decoder"]
        ABD --> NF["NumberFloat<br/>decoder"]
        ABD --> NA["NumberAny<br/>decoder"]
        ABD --> NR["NumberRange<br/>decoder"]
    end
    
    subgraph "Number Type Representations"
        NI --> NINT["NumberInt enum<br/>Int(i64) | BigInt(BigInt)"]
        NF --> F64["NumberFloat struct<br/>(f64)"]
        NA --> NANY["NumberAny enum<br/>Int(NumberInt) | Float(f64)"]
        NR --> RANGE["NumberRange struct<br/>range + is_int flag"]
    end
    
    subgraph "Core Parsing Logic"
        INTPARSE["IntParse enum<br/>Int | Float | FloatInf | FloatNaN"]
        INTCHUNK["IntChunk enum<br/>Ongoing | Done | Float"]
        INTPARSE --> INTCHUNK
    end
    
    subgraph "Architecture-Specific Optimizations"
        INTCHUNK --> SIMD["simd_aarch64<br/>decode_int_chunk"]
        INTCHUNK --> FALLBACK["decode_int_chunk_fallback<br/>portable implementation"]
    end
    
    subgraph "External Dependencies"
        LEXICAL["lexical_parse_float<br/>f64 parsing"]
        BIGINT["num_bigint::BigInt<br/>large integer support"]
    end
    
    NF --> LEXICAL
    NINT --> BIGINT
```

**Sources:** [crates/jiter/src/number_decoder.rs:14-16](), [crates/jiter/src/number_decoder.rs:21-25](), [crates/jiter/src/number_decoder.rs:69-69](), [crates/jiter/src/number_decoder.rs:134-137](), [crates/jiter/src/number_decoder.rs:10-10]()

## Number Type Representations

The system defines several types to represent parsed numbers, ensuring that integers are preserved without precision loss unless converted to floats.

### NumberInt
Represents a JSON integer. It can be a standard 64-bit signed integer or a `BigInt` if the value exceeds `i64` bounds and the `num-bigint` feature is enabled.
[crates/jiter/src/number_decoder.rs:21-25]()

### NumberFloat
A simple wrapper around `f64`.
[crates/jiter/src/number_decoder.rs:69-69]()

### NumberAny
A unified enum used when the specific numeric type (integer vs float) is not known upfront.
[crates/jiter/src/number_decoder.rs:134-137]()

### IntParse and IntChunk
Internal enums used during the parsing state machine to signal whether the current sequence of bytes looks like a valid integer or if it has transitioned into a float (e.g., encountered `.` or `e`).
[crates/jiter/src/number_decoder.rs:302-306](), [crates/jiter/src/number_decoder.rs:181-187]()

## Parsing Process Flow

Number parsing starts by inspecting the first byte to determine the sign or if it's a special value (`N` for `NaN`, `I` for `Infinity`).

```mermaid
flowchart TD
    START["IntParse::parse(data, index, first)"] --> SIGN{{"Check first byte"}}
    
    SIGN -->|"'-'"| NEG["Set negative flag<br/>advance index"]
    SIGN -->|"'N'"| NAN["Return IntParse::FloatNaN"]
    SIGN -->|"'I'"| INF["Return IntParse::FloatInf"]
    SIGN -->|"digit"| POS["Set positive flag"]
    
    NEG --> DIGIT{{"Check first digit"}}
    POS --> DIGIT
    
    DIGIT -->|"'0'"| ZERO["Handle zero case<br/>check for '.', 'e', 'E'"]
    DIGIT -->|"'1'-'9'"| PARSE["Parse integer digits"]
    
    ZERO -->|"next is '.'"| FLOAT_MODE["Return IntParse::Float"]
    ZERO -->|"next is 'e'/'E'"| FLOAT_MODE
    ZERO -->|"next is digit"| ERROR["InvalidNumber error"]
    ZERO -->|"end or other"| INT_ZERO["Return IntParse::Int(0)"]
    
    PARSE --> CHUNK["IntChunk::parse_small<br/>decode_int_chunk_fallback"]
    
    CHUNK --> CHUNK_RESULT{{"IntChunk result"}}
    CHUNK_RESULT -->|"Done(value)"| INT_RESULT["Return IntParse::Int(value)"]
    CHUNK_RESULT -->|"Float"| FLOAT_MODE
    CHUNK_RESULT -->|"Ongoing(value)"| BIG_INT
    
    BIG_INT --> CHECK_FEATURE{{"num-bigint feature?"}}
    CHECK_FEATURE -->|"disabled"| NUMBER_ERROR["NumberOutOfRange error"]
    CHECK_FEATURE -->|"enabled"| BIG_LOOP["BigInt parsing loop<br/>IntChunk::parse_big"]
    
    BIG_LOOP --> BIG_RESULT{{"BigInt chunk result"}}
    BIG_RESULT -->|"Ongoing"| BIG_CONTINUE["Accumulate in BigInt<br/>continue loop"]
    BIG_RESULT -->|"Done"| BIG_FINAL["Return BigInt result"]
    BIG_RESULT -->|"Float"| FLOAT_MODE
```

**Sources:** [crates/jiter/src/number_decoder.rs:189-300](), [crates/jiter/src/number_decoder.rs:308-327](), [crates/jiter/src/number_decoder.rs:333-349]()

## Performance Optimizations

Jiter employs chunked parsing for integers to minimize the number of multiplications and utilize SIMD where available.

### Integer Parsing Strategy
1.  **Small Integers**: Attempt to parse the first 1-18 digits into a `u64`. If the number ends, it is returned as `NumberInt::Int(i64)`. [crates/jiter/src/number_decoder.rs:243-250]()
2.  **Large Integers**: If the number continues beyond 18 digits, it switches to `BigInt` accumulation. [crates/jiter/src/number_decoder.rs:260-271]()
3.  **SIMD Acceleration**: On AArch64, `simd_aarch64::decode_int_chunk` is used to process 16 bytes at a time. Other platforms use `decode_int_chunk_fallback` which processes up to 18 bytes. [crates/jiter/src/number_decoder.rs:252-258]()

### Constants and Limits
- **MAX_DIGITS**: To prevent DOS attacks, Jiter limits integer parsing to 4300 characters. [crates/jiter/src/number_decoder.rs:312-312]()
- **POW_10**: A lookup table for powers of 10 is used to efficiently combine parsed chunks. [crates/jiter/src/number_decoder.rs:252-271]()

## Float Parsing and Special Values

If `IntParse` returns `Float`, the decoder switches to `NumberFloat::decode`, which utilizes the `lexical-parse-float` crate for high-performance, accurate IEEE-754 conversion.

### Special Value Handling
Jiter can be configured via `allow_inf_nan` to support non-standard JSON values:
- `NaN`: Handled by `consume_nan`. [crates/jiter/src/number_decoder.rs:480-491]()
- `Infinity` / `-Infinity`: Handled by `consume_inf_f64`. [crates/jiter/src/number_decoder.rs:192-199]()

If `allow_inf_nan` is `false` (default JSON spec), encountering these values results in a `JsonError`.

| Value | Representation | Result if `allow_inf_nan=true` | Result if `allow_inf_nan=false` |
| :--- | :--- | :--- | :--- |
| `NaN` | `f64::NAN` | Success | `ExpectedSomeValue` |
| `Infinity` | `f64::INFINITY` | Success | `ExpectedSomeValue` |
| `-Infinity` | `f64::NEG_INFINITY` | Success | `InvalidNumber` |

**Sources:** [crates/jiter/src/number_decoder.rs:85-129](), [crates/jiter/src/number_decoder.rs:182-190](), [crates/jiter/tests/main.rs:100-100]()

## Error Handling

The decoder validates JSON grammar strictly:
- **Leading Zeros**: `0123` is invalid. [crates/jiter/src/number_decoder.rs:205-207]()
- **Trailing Decimals**: `123.` is invalid. [crates/jiter/src/number_decoder.rs:106-117]()
- **Multiple Signs**: `--123` is invalid. [crates/jiter/src/number_decoder.rs:96-99]()

When an error occurs, Jiter provides the exact byte index, which is then mapped to a `LinePosition` (line and column) for user-friendly reporting. [crates/jiter/tests/main.rs:118-124]()

**Sources:** [crates/jiter/src/number_decoder.rs:12-12](), [crates/jiter/src/number_decoder.rs:493-542]()

---

