<!-- source: DeepWiki mcp.deepwiki.com · repo pawitp/protobuf-decoder · page 4 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [src/hexUtils.js](src/hexUtils.js)
- [src/hexUtils.test.js](src/hexUtils.test.js)
- [src/intUtils.js](src/intUtils.js)
- [src/protobufDecoder.js](src/protobufDecoder.js)
- [src/protobufPartDecoder.jsx](src/protobufPartDecoder.jsx)
- [src/protobufPartDecoder.test.js](src/protobufPartDecoder.test.js)
- [src/varintUtils.js](src/varintUtils.js)
- [vite.config.js](vite.config.js)

</details>



This glossary defines technical terms, Protobuf wire-format concepts, and codebase-specific entities used within the `protobuf-decoder` project.

## Codebase Entities & Logic

This section maps internal software components to their specific roles in the decoding pipeline.

### System Mapping: Data Flow to Code Entities

The following diagram illustrates how raw input transitions through the codebase to become a structured UI display.

**Input Processing and Decoding Flow**
```mermaid
graph TD
  subgraph "Natural Language Space"
    Input["Raw Hex/Base64 String"]
    Wire["Wire-Format Structure"]
    Interpret["Type Interpretation"]
    Display["UI Table"]
  end

  subgraph "Code Entity Space"
    parseInput["hexUtils.js: parseInput()"]
    decodeProto["protobufDecoder.js: decodeProto()"]
    BufferReader["protobufDecoder.js: BufferReader"]
    decodePart["protobufPartDecoder.jsx: decodeVarintParts / decodeFixed32"]
    ProtobufDisplay["ProtobufDisplay.jsx"]
  end

  Input --> parseInput
  parseInput -->|"Returns Buffer"| decodeProto
  decodeProto -->|"Uses"| BufferReader
  decodeProto -->|"Produces Parts"| decodePart
  decodePart -->|"Heuristics"| ProtobufDisplay
```
**Sources:** [src/hexUtils.js:3-11](), [src/protobufDecoder.js:73-135](), [src/protobufPartDecoder.jsx:5-59]()

### Core Definitions

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **BufferReader** | A stateful wrapper around a `Buffer` that maintains an `offset` and provides methods for sequential reading. | [src/protobufDecoder.js:3-63]() |
| **Checkpoint** | A mechanism in `BufferReader` to save the current `offset`, allowing the parser to roll back if a decoding branch fails. | [src/protobufDecoder.js:56-62]() |
| **JSBI** | A JavaScript BigInt library used to handle 64-bit integers with precision, as standard JS Numbers lose precision above $2^{53}-1$. | [package-lock.json:12-12](), [src/varintUtils.js:1-25]() |
| **Two's Complement** | A mathematical operation on binary numbers used to represent signed integers. Implemented to interpret unsigned wire values as potential signed ints. | [src/intUtils.js:17-27]() |
| **ZigZag Encoding** | (Referred to as `sint` in code) A method of mapping signed integers to unsigned integers so that small negative numbers have small varint encodings. | [src/intUtils.js:3-15]() |

**Sources:** [src/protobufDecoder.js:3-63](), [src/varintUtils.js:1-25](), [src/intUtils.js:3-27]()

---

## Protobuf Wire-Format Concepts

These terms refer to the underlying Google Protocol Buffers specification as implemented in this decoder.

### Wire Types (TYPES)
The decoder identifies the "Wire Type" from the lower 3 bits of the tag.

| Type Constant | Value | Description |
|:---|:---|:---|
| `VARINT` | 0 | Variable-length integer (1-10 bytes). |
| `FIXED64` | 1 | 8-byte fixed length (double, int64, fixed64). |
| `LENDELIM` | 2 | Length-delimited (strings, bytes, embedded messages). |
| `FIXED32` | 5 | 4-byte fixed length (float, int32, fixed32). |
| `MSG_LEN_DELIMITER` | -1 | Internal type for gRPC or length-prefixed stream delimiters. |

**Sources:** [src/protobufDecoder.js:65-71]()

### Tag Decoding Logic
Every field in a protobuf message starts with a key, which is a varint representing `(field_number << 3) | wire_type`.

**Tag Parsing Diagram**
```mermaid
graph LR
  subgraph "Bitwise Operations"
    Tag["Varint Tag"]
    Type["indexType & 0b111"]
    Index["indexType >> 3"]
  end

  subgraph "Code Implementation"
    readVarInt["BufferReader.readVarInt()"]
    decodeProtoLogic["decodeProto() logic"]
  end

  Tag --> readVarInt
  readVarInt --> decodeProtoLogic
  decodeProtoLogic --> Type
  decodeProtoLogic --> Index
```
**Sources:** [src/protobufDecoder.js:99-102]()

---

## Technical Abbreviations & Utilities

### Decoding Utilities

*   **LEB128**: Little-Endian Base 128, the algorithm used for `varint` encoding. The decoder loops until a byte with the high bit (0x80) unset is found.
    *   *Implementation:* [src/varintUtils.js:3-25]()
*   **gRPC Header**: A 5-byte prefix (1 byte compression flag + 4 bytes length) sometimes found in gRPC frames. The decoder attempts to skip this automatically.
    *   *Implementation:* [src/protobufDecoder.js:25-38]()
*   **LENDELIM Heuristics**: Length-delimited fields are first attempted to be decoded as UTF-8 strings. If the `TextDecoder` fails (invalid sequences), the system falls back to a hex "bytes" display.
    *   *Implementation:* [src/protobufPartDecoder.jsx:61-71]()

### Endianness Handling
Protobuf uses **Little-Endian** for fixed32 and fixed64 types. The utility `bufferLeToBeHex` is used to reverse these bytes for a more human-readable "Big-Endian" hex string when displaying large integers.

**Sources:** [src/hexUtils.js:23-34](), [src/protobufPartDecoder.jsx:5-39]()