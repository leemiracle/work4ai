<!-- source: DeepWiki mcp.deepwiki.com · repo pawitp/protobuf-decoder · page 3 Decoding Engine · fetched 2026-11-16 -->

# Decoding Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/protobufDecoder.js](src/protobufDecoder.js)
- [src/protobufDecoder.test.js](src/protobufDecoder.test.js)

</details>



The Decoding Engine is a multi-stage pipeline responsible for transforming raw binary data (buffers) into structured, human-readable Protobuf fields. It operates by first parsing the binary stream according to the Protocol Buffers wire format and then applying heuristic-based interpretation to determine the most likely scalar types for the resulting data.

## Pipeline Overview

The engine follows a linear progression from raw input to interpreted parts:

1.  **Input Normalization**: Raw strings (Hex or Base64) are converted into `Buffer` objects.
2.  **Wire-Format Parsing**: The `decodeProto` function uses a `BufferReader` to segment the buffer into parts based on tag and wire type.
3.  **Field Interpretation**: Each part is passed through `protobufPartDecoder` to generate multiple candidate interpretations (e.g., a Varint might be a signed integer, a boolean, or a ZigZag encoded value).

### Architecture Diagram: Decoding Flow

The following diagram maps the logical decoding stages to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Input Handling"
        A["Raw Input (Hex/Base64)"] --> B["hexUtils.parseInput()"]
    end

    subgraph "Wire-Format Parsing (protobufDecoder.js)"
        B --> C["decodeProto()"]
        C --> D["BufferReader Class"]
        D --> E["decodeVarint() (varintUtils.js)"]
    end

    subgraph "Type Interpretation (protobufPartDecoder.jsx)"
        C --> F["decodeFixed32()"]
        C --> G["decodeFixed64()"]
        C --> H["decodeVarintPart()"]
        C --> I["decodeLendelim()"]
    end

    subgraph "Utility Layer"
        H --> J["interpretAsSignedType() (intUtils.js)"]
        H --> K["interpretAsTwosComplement() (intUtils.js)"]
        I --> L["decodeProto() (Recursive)"]
    end

    F & G & H & I --> M["ProtobufPart Component"]
```
**Sources:** [src/protobufDecoder.js:73-135](), [src/protobufPartDecoder.jsx:11-133](), [src/hexUtils.js:1-12]()

---

## 3.1 Wire-Format Parser (protobufDecoder)

The primary entry point for the decoding logic is `decodeProto` in `src/protobufDecoder.js`. It utilizes the `BufferReader` class to maintain state while traversing the byte stream. This layer handles the low-level mechanics of the Protobuf format, including:

*   **Tag and Type Extraction**: Splitting the `indexType` varint into a field index and a wire type using bitwise operations (`indexType & 0b111`).
*   **gRPC Support**: Detecting and skipping gRPC-specific headers (5-byte prefixes) via `trySkipGrpcHeader`.
*   **Streaming/Delimited Mode**: Optionally parsing length-delimited streams where messages are prefixed by their own size.
*   **Error Recovery**: Using a `checkpoint()` and `resetToCheckpoint()` mechanism to handle partial or corrupted data by moving failed segments into a `leftOver` buffer.

For details, see [Wire-Format Parser (protobufDecoder)](#3.1).

**Sources:** [src/protobufDecoder.js:3-63](), [src/protobufDecoder.js:73-135]()

---

## 3.2 Field-Type Decoder (protobufPartDecoder)

Once the wire-format parser identifies a field and its raw value, the `protobufPartDecoder` determines how to display that value. Because the Protobuf wire format is ambiguous (e.g., a `VARINT` could be an `int32`, `uint64`, or `bool`), this module generates a list of potential interpretations.

*   **Heuristics**: It intelligently suppresses redundant information, such as hiding unsigned integer results if they are identical to the signed interpretation.
*   **Length-Delimited Logic**: For `LENDELIM` fields, it attempts to recursively call `decodeProto` to find nested messages, falling back to UTF-8 strings or raw hex bytes.

For details, see [Field-Type Decoder (protobufPartDecoder)](#3.2).

**Sources:** [src/protobufPartDecoder.jsx:11-133]()

---

## 3.3 Varint Utilities (varintUtils)

Varints are the foundation of Protobuf encoding. The `varintUtils.js` module implements the LEB128 (Little Endian Base 128) decoding algorithm.

*   **Precision**: It uses the `JSBI` library to handle 64-bit integers that exceed JavaScript's `Number.MAX_SAFE_INTEGER`.
*   **Contract**: The `decodeVarint` function returns both the decoded `value` and the `length` (number of bytes consumed), allowing the `BufferReader` to advance its offset accurately.

For details, see [Varint Utilities (varintUtils)](#3.3).

**Sources:** [src/varintUtils.js:1-32](), [src/protobufDecoder.js:9-14]()

---

## 3.4 Integer & Hex Utilities (intUtils & hexUtils)

The engine relies on specialized utility modules to transform raw buffers into human-readable formats.

*   **intUtils**: Provides logic for ZigZag decoding (`interpretAsSignedType`) and Two's Complement interpretation (`interpretAsTwosComplement`) using `JSBI`.
*   **hexUtils**: Handles the initial ingestion of data, featuring auto-detection for Hex and Base64 strings, as well as formatting tools like `bufferToPrettyHex` for the UI.

For details, see [Integer Interpretation Utilities (intUtils & hexUtils)](#3.4).

**Sources:** [src/intUtils.js:1-25](), [src/hexUtils.js:1-55]()

---

## Decoding Logic Mapping

| Code Entity | Responsibility | Relevant Wire Types |
| :--- | :--- | :--- |
| `BufferReader` | Offset management and gRPC header skipping | All |
| `decodeVarint` | LEB128 decoding to `JSBI` objects | `VARINT`, Tags |
| `decodeProto` | Main loop; tag/type splitting | All |
| `interpretAsSignedType` | ZigZag decoding (sint32/sint64) | `VARINT` |
| `bufferLeToBeHex` | Endianness conversion for display | `FIXED32`, `FIXED64` |

**Sources:** [src/protobufDecoder.js:101-114](), [src/varintUtils.js:5-8](), [src/intUtils.js:5-10]()

---

