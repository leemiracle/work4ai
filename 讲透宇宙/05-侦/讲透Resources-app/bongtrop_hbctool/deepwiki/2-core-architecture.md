<!-- source: DeepWiki mcp.deepwiki.com · repo bongtrop/hbctool · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hasm.py](hbctool/hasm.py)
- [hbctool/hbc/__init__.py](hbctool/hbc/__init__.py)
- [hbctool/util.py](hbctool/util.py)

</details>



The core architecture of `hbctool` manages the bidirectional translation between binary Hermes Bytecode (`.hbc`) containers and human-readable Hermes Assembly (`HASM`) directories. A binary file flows through a central dispatcher, gets parsed by version-specific handlers using low-level bit I/O utilities and data-driven structure definitions, and is emitted as an editable HASM workspace. The reverse pipeline reads the HASM workspace and re-encodes it back into binary bytecode.

```mermaid
graph TD
    BinaryFile["BinaryHBCFile"] -->|"hbctool/hbc/__init__.py:load"| Dispatcher["HBCDispatcher"]
    Dispatcher -->|"HBC[version]"| VersionHandler["VersionHandlerClass"]
    VersionHandler -->|"hbctool/hasm.py:dump"| HASMDir["HASMDirectory"]
    HASMDir -->|"hbctool/hasm.py:load"| VersionHandlerBack["VersionHandlerClassBack"]
    VersionHandlerBack -->|"hbctool/hbc/__init__.py:dump"| BinaryFileOut["BinaryHBCFileOut"]

    sub-heading-1["Pipeline Flow"]
```
Sources: [hbctool/hbc/__init__.py:27-53](), [hbctool/hasm.py:33-68](), [hbctool/hasm.py:131-158]()

---

## 2.1 HBC Version Dispatcher

The HBC Version Dispatcher acts as the entry point for inspecting and routing binary Hermes Bytecode streams. It verifies the global file `MAGIC` constant (`0x1700000000000000` or `2240826417119764422`), reads the bytecode version number from the `INIT_HEADER`, and delegates parsing to the appropriate version handler class mapped in the `HBC` dictionary [hbctool/hbc/__init__.py:11-35](). 

It provides four primary functions: `load(f)` for parsing binary streams, `loado(obj)` for loading from in-memory objects, `dump(hbc, f)` for writing binary output, and `dumpo(hbc)` for exporting object representations [hbctool/hbc/__init__.py:27-53]().

For details, see [HBC Version Dispatcher](#2.1).

Sources: [hbctool/hbc/__init__.py:1-53]()

---

## 2.2 HASM Assembly Format

The HASM format represents a disassambled Hermes bytecode container as a structured directory containing metadata (`metadata.json`), string tables (`string.json`), and instruction code (`instruction.hasm`) [hbctool/hasm.py:44-68](). 

The `hbctool/hasm.py` module handles the translation between in-memory `hbc` handler objects and flat files. The `dump()` function serializes strings, metadata, and instructions [hbctool/hasm.py:33-68](), while `load()` parses `metadata.json`, restores strings, and processes the text-based function headers and opcodes via regular expression matching to rebuild the handler state [hbctool/hasm.py:130-158]().

For details, see [HASM Assembly Format](#2.2).

Sources: [hbctool/hasm.py:1-158]()

---

## 2.3 Bit-level I/O Utilities

Hermes bytecode files pack fields at arbitrary bit offsets rather than strict byte boundaries. The `hbctool/util.py` module supplies `BitReader` and `BitWriter` classes to handle granular bit-level reading and writing across stream positions [hbctool/util.py:6-168]().

```mermaid
graph LR
    Stream["RawBinaryStream"] -->|"hbctool/util.py:BitReader"| Reader["BitReader"]
    Reader -->|"hbctool/util.py:read"| FieldParser["StructureFieldParser"]
    FieldParser -->|"hbctool/util.py:readuint/readbits"| Memory["In-MemoryValue"]
    
    Memory -->|"hbctool/util.py:write"| FieldWriter["StructureFieldWriter"]
    FieldWriter -->|"hbctool/util.py:BitWriter"| Writer["BitWriter"]
    Writer -->|"hbctool/util.py:pad"| StreamOut["AlignedBinaryStream"]

    sub-heading-2["Bit I/O Pipeline"]
```
Sources: [hbctool/util.py:6-261]()

These utilities manage internal bit accumulators, byte alignment padding (`pad()`), and conversion helpers (`readuint`, `readint`, `writeuint`, `writebits`) required to decode compact binary structures [hbctool/util.py:76-88, 155-261]().

For details, see [Bit-level I/O Utilities](#2.3).

Sources: [hbctool/util.py:1-339]()

---

## 2.4 Data-Driven Structure and Opcode Definitions

Version modules rely on declarative schema files rather than hardcoded parsing logic. Structure definitions (`structure.json`) describe the sequential layout of binary segments like file headers, function headers, and table offsets. Meanwhile, `opcode.json` (derived from upstream `BytecodeList.def` via `opcode_generator.py`) maps instruction names to their specific operand types, bit widths, and encoding rules.

For details, see [Data-Driven Structure and Opcode Definitions](#2.4).

Sources: [hbctool/hbc/__init__.py:1-53]()

---

