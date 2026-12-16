<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/jiter · page 5 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/jiter/Cargo.toml](crates/jiter/Cargo.toml)
- [crates/jiter/src/lib.rs](crates/jiter/src/lib.rs)
- [crates/jiter/src/number_decoder.rs](crates/jiter/src/number_decoder.rs)
- [crates/jiter/src/py_string_cache.rs](crates/jiter/src/py_string_cache.rs)
- [crates/jiter/src/python.rs](crates/jiter/src/python.rs)
- [crates/jiter/src/serde.rs](crates/jiter/src/serde.rs)
- [crates/jiter/src/simd_aarch64.rs](crates/jiter/src/simd_aarch64.rs)
- [crates/jiter/src/string_decoder.rs](crates/jiter/src/string_decoder.rs)
- [crates/jiter/tests/serde.rs](crates/jiter/tests/serde.rs)

</details>



This glossary defines technical terms, internal abstractions, and domain-specific jargon used within the `jiter` codebase. It serves as a reference for onboarding engineers to understand how high-level JSON concepts map to specific Rust and Python implementations.

## Core Concepts

### Jiter
The primary iterable JSON parser. Unlike standard tree-based parsers that load the entire JSON into memory, `Jiter` allows for manual, field-by-field navigation of the JSON stream.
*   **Implementation**: Defined in `crates/jiter/src/lib.rs`.
*   **Usage**: It uses a `Parser` internally to maintain state and provides methods like `next_object`, `next_array`, and `next_str` [crates/jiter/src/lib.rs:59-88]().

### Tape
A reusable internal buffer used during string decoding to handle escaped characters.
*   **Mechanism**: When a string contains backslashes (escapes), the parser cannot simply return a slice of the input data. It instead decodes the characters into the `Tape` [crates/jiter/src/string_decoder.rs:6-7]().
*   **Efficiency**: The `Tape` is cleared and reused across multiple string decodes to minimize allocations [crates/jiter/src/string_decoder.rs:143-144]().

### Peek
An enumeration representing the next token type in the JSON stream without consuming it.
*   **Implementation**: `crate::parse::Peek`.
*   **Role**: Used by the `Jiter` and `PythonParser` to decide which "take" method to call next (e.g., if `Peek::Array` is returned, the caller should call `array_first`) [crates/jiter/src/python.rs:124-171]().

---

## String Decoding Jargon

### StringOutput
A wrapper that represents the result of a string parse. It tracks whether the string is stored on the `Tape` or is a direct slice of the input `Data` [crates/jiter/src/string_decoder.rs:27-34]().
*   **Safety**: It carries an `ascii_only` flag used to optimize Python string creation [crates/jiter/src/string_decoder.rs:44-52]().

### StringChunk
An optimization unit for string scanning.
*   **Implementation**: `StringChunk` [crates/jiter/src/string_decoder.rs:217-220]().
*   **SIMD**: On `aarch64`, `decode_string_chunk` uses SIMD instructions to scan 16 bytes at a time for the next `"` or `\` [crates/jiter/src/string_decoder.rs:207-210]().

### String Cache Mode
Determines which strings are cached as Python objects during `python_parse`.
*   **Modes**: `All` (cache everything), `Keys` (cache object keys only), `None` (no caching) [crates/jiter/src/py_string_cache.rs:10-16]().
*   **Implementation**: Controlled via `StringCacheMode` and applied through the `StringMaybeCache` trait [crates/jiter/src/py_string_cache.rs:47-53]().

---

## Number Handling

### NumberInt
An abstraction for JSON integers that handles overflow by switching from `i64` to `BigInt`.
*   **Implementation**: `enum NumberInt` [crates/jiter/src/number_decoder.rs:21-25]().
*   **Source**: [crates/jiter/src/number_decoder.rs:21-25]().

### LosslessFloat
A specialized type for Python that preserves the exact string representation of a float until conversion is requested, avoiding IEEE-754 precision loss during the initial parse [crates/jiter/src/python.rs:30-33]().

---

## Data Flow & System Mapping

### Mapping: Python Integration to Code Entities
This diagram bridges the gap between Python-space requests and the Rust-space parser implementation.

"Natural Language / Python Space" -> "Code Entity Space"
```mermaid
graph TD
    subgraph "Python Interface"
        A["jiter.from_json()"] -- calls --> B["PythonParse::python_parse"]
    end

    subgraph "Rust Orchestration"
        B -- selects --> C["PythonParser"]
        C -- uses --> D["Parser"]
        C -- uses --> E["Tape"]
    end

    subgraph "Specialized Decoders"
        D -- delegates --> F["StringDecoder"]
        D -- delegates --> G["NumberAny::decode"]
        F -- may_use --> E
    end

    subgraph "Result Construction"
        F -- returns --> H["StringOutput"]
        H -- interacts_with --> I["PyStringCache"]
        I -- produces --> J["Bound<'py, PyString>"]
    end
```
**Sources**: [crates/jiter/src/python.rs:21-77](), [crates/jiter/src/python.rs:98-121](), [crates/jiter/src/py_string_cache.rs:129-138]().

### Mapping: String Decoding Strategy
This diagram maps the logical decision-making process for decoding JSON strings to specific code functions and structures.

"Natural Language Space" -> "Code Entity Space"
```mermaid
graph TD
    subgraph "Entry Point"
        Start["JSON String Found"] --> SD["StringDecoder::decode"]
    end

    subgraph "Fast Path (No Escapes)"
        SD -- calls --> DC["decode_chunk"]
        DC -- returns --> SE["StringChunk::StringEnd"]
        SE -- result --> SO_Data["StringOutput::Data (&str)"]
    end

    subgraph "Slow Path (Escapes Found)"
        DC -- returns --> BS["StringChunk::Backslash"]
        BS -- calls --> DTT["decode_to_tape"]
        DTT -- uses --> T["Tape (Vec<u8>)"]
        DTT -- result --> SO_Tape["StringOutput::Tape (&str)"]
    end

    subgraph "Python Conversion"
        SO_Data -- "cached_py_string_maybe_ascii" --> Cache["PyStringCache"]
        SO_Tape -- "cached_py_string_maybe_ascii" --> Cache
    end
```
**Sources**: [crates/jiter/src/string_decoder.rs:109-132](), [crates/jiter/src/string_decoder.rs:135-143](), [crates/jiter/src/py_string_cache.rs:129-138]().

---

## Abbreviations Table

| Abbreviation | Meaning | Context |
| :--- | :--- | :--- |
| **MSRV** | Minimum Supported Rust Version | Currently 1.88 [Cargo.toml:16]() |
| **LTO** | Link Time Optimization | Enabled for benchmarks [Cargo.toml:20]() |
| **SIMD** | Single Instruction, Multiple Data | Used for AArch64 string/int parsing [crates/jiter/src/simd_aarch64.rs:51]() |
| **LRU** | Least Recently Used | The replacement policy for the `PyStringCache` [crates/jiter/src/py_string_cache.rs:145-146]() |

**Sources**: [Cargo.toml:16-20](), [crates/jiter/src/simd_aarch64.rs:51](), [crates/jiter/src/py_string_cache.rs:145-146]().