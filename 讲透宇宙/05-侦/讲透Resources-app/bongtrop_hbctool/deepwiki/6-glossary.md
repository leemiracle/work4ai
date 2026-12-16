<!-- source: DeepWiki mcp.deepwiki.com · repo bongtrop/hbctool · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hbctool/hasm.py](hbctool/hasm.py)
- [hbctool/hbc/__init__.py](hbctool/hbc/__init__.py)
- [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h](hbctool/hbc/hbc84/raw/BytecodeFileFormat.h)
- [hbctool/hbc/hbc84/raw/BytecodeList.def](hbctool/hbc/hbc84/raw/BytecodeList.def)
- [hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h](hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h)
- [hbctool/util.py](hbctool/util.py)
- [image/hbctool_example.gif](image/hbctool_example.gif)
- [image/hbctool_example.mp4](image/hbctool_example.mp4)

</details>



## Purpose and Scope
This wiki page provides a comprehensive glossary of technical terms, data structures, file formats, and architectural components used across the `hbctool` codebase. Each entry details its definition, role in Hermes Bytecode (`HBC`) processing, and precise code citations.

---

## Terminology Reference

### HBC (Hermes Bytecode)
The compiled binary format produced by the Hermes JavaScript compiler from React Native JavaScript source bundles. It is optimized for fast startup times and low memory consumption on Android devices.
* **Sources:** `README.md:5-9` [README.md:5-9]()

### HASM (Hermes Assembly)
A human-readable text representation of Hermes Bytecode generated during the disassembly process. It exposes function signatures, register counts, symbol lists, and instruction opcodes with their operands, allowing security analysts and developers to patch or inspect bytecode.
* **Sources:** `hbctool/hasm.py:8-31` [hbctool/hasm.py:8-31]()

### Magic Number
A constant 64-bit signature located at the very beginning of a Hermes Bytecode file, used to validate file integrity and verify compatibility before parsing. The standard execution magic number is `2240826417119764422` (`0x1F1903C103BC1FC6`).
* **Sources:** `hbctool/hbc/__init__.py:11-11` [hbctool/hbc/__init__.py:11-11](), `hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:26-26` [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:26-26]()

### Metro Bundler
React Native’s default JavaScript bundler that aggregates source files into a single bundle (commonly named `index.android.bundle`), which is subsequently compiled into an HBC file when Hermes is enabled.
* **Sources:** `README.md:63-63` [README.md:63-63]()

### SmallFuncHeader & FuncHeader
Compact function headers used to store function metadata (such as parameter count, register count, and bytecode size). If function attributes exceed standard bitfield capacities, overflow mechanisms are utilized.
* **Sources:** `hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:1-201` [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:1-201]()

### Overflow String Entry
An entry in the overflow string table used when a string's length or file offset exceeds the bitfield limits allocated in standard entries like `SmallStringTableEntry`.
* **Sources:** `hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:162-197` [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:162-197]()

### SLP Tags (Serialized Literal Pool Tags)
Bit-packed tags used in object key, object value, and array literal buffers to indicate both the data type (e.g., `NullTag`, `TrueTag`, `FalseTag`, `NumberTag`, `IntegerTag`, `ShortStringTag`, `LongStringTag`, `ByteStringTag`) and the sequence length of serialized literals.
* **Sources:** `hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:65-77` [hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:65-77]()

### BitReader / BitWriter
Low-level stream utility classes that manage bit-level and byte-level reading and writing, stream alignment (`pad`), and bit-field extraction for binary serialization and deserialization.
* **Sources:** `hbctool/util.py:6-168` [hbctool/util.py:6-168]()

### opcode_mapper
Data mapping tables and translator logic that convert binary opcode representations into human-readable HASM instruction mnemonics and encode operands back into binary streams.
* **Sources:** `hbctool/hasm.py:11-28` [hbctool/hasm.py:11-28]()

### structure.json
A declarative configuration file defining the exact binary segment layout, field widths, and parsing sequence required to unpack and export file headers and internal tables for a specific Hermes Bytecode version.
* **Sources:** `hbctool/hbc/__init__.py:12-15` [hbctool/hbc/__init__.py:12-15]()

---

## Architectural Mapping Diagrams

The following diagram bridges natural language conceptual terms to their underlying code entities within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Magic Number"]
        B["Bit I/O Engine"]
        C["Assembly Form"]
        D["Literal Pool Tags"]
    end

    subgraph "Code Entity Space"
        E["hbctool/hbc/__init__.py:MAGIC"]
        F["hbctool/util.py:BitReader / BitWriter"]
        G["hbctool/hasm.py:dump() / load()"]
        H["hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:TagType"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
* **Sources:** `hbctool/hbc/__init__.py:11-11` [hbctool/hbc/__init__.py:11-11](), `hbctool/util.py:6-168` [hbctool/util.py:6-168](), `hbctool/hasm.py:33-68` [hbctool/hasm.py:33-68](), `hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:65-77` [hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:65-77]()

---

## Data Flow and Parsing Pipeline

This diagram illustrates how parsing utilities interact during the disassembly and assembly life cycle of a Hermes Bytecode file.

```mermaid
graph LR
    File["HBC File"] --> Reader["BitReader\nhbctool/util.py"]
    Reader --> Parser["Version Handler\nhbctool/hbc/"]
    Parser --> Dump["HASM Exporter\nhbctool/hasm.py"]
    Dump --> Output["HASM Directory\nmetadata.json, string.json, instruction.hasm"]
```
* **Sources:** `hbctool/hbc/__init__.py:27-36` [hbctool/hbc/__init__.py:27-36](), `hbctool/hasm.py:33-68` [hbctool/hasm.py:33-68](), `hbctool/util.py:89-168` [hbctool/util.py:89-168]()