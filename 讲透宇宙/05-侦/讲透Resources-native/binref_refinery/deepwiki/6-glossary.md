<!-- source: DeepWiki mcp.deepwiki.com · repo binref/refinery · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [refinery/__init__.py](refinery/__init__.py)
- [refinery/lib/argformats.py](refinery/lib/argformats.py)
- [refinery/lib/exceptions.py](refinery/lib/exceptions.py)
- [refinery/lib/executable.py](refinery/lib/executable.py)
- [refinery/lib/frame.py](refinery/lib/frame.py)
- [refinery/lib/inno/__init__.py](refinery/lib/inno/__init__.py)
- [refinery/lib/inno/archive.py](refinery/lib/inno/archive.py)
- [refinery/lib/inno/emulator.py](refinery/lib/inno/emulator.py)
- [refinery/lib/inno/ifps.py](refinery/lib/inno/ifps.py)
- [refinery/lib/inno/symbols.py](refinery/lib/inno/symbols.py)
- [refinery/lib/intervals.py](refinery/lib/intervals.py)
- [refinery/lib/lief.py](refinery/lib/lief.py)
- [refinery/lib/loader.py](refinery/lib/loader.py)
- [refinery/lib/meta.py](refinery/lib/meta.py)
- [refinery/lib/patterns/__init__.py](refinery/lib/patterns/__init__.py)
- [refinery/lib/structures.py](refinery/lib/structures.py)
- [refinery/lib/tools.py](refinery/lib/tools.py)
- [refinery/units/__init__.py](refinery/units/__init__.py)
- [refinery/units/compression/blz.py](refinery/units/compression/blz.py)
- [refinery/units/compression/lz4.py](refinery/units/compression/lz4.py)
- [refinery/units/formats/archive/innopwd.py](refinery/units/formats/archive/innopwd.py)
- [refinery/units/formats/archive/xtinno.py](refinery/units/formats/archive/xtinno.py)
- [refinery/units/formats/archive/xtnode.py](refinery/units/formats/archive/xtnode.py)
- [refinery/units/formats/exe/vstack.py](refinery/units/formats/exe/vstack.py)
- [refinery/units/formats/ifps.py](refinery/units/formats/ifps.py)
- [refinery/units/formats/ifpsstr.py](refinery/units/formats/ifpsstr.py)
- [refinery/units/meta/cm.py](refinery/units/meta/cm.py)
- [refinery/units/meta/push.py](refinery/units/meta/push.py)
- [refinery/units/pattern/__init__.py](refinery/units/pattern/__init__.py)
- [refinery/units/pattern/carve.py](refinery/units/pattern/carve.py)
- [refinery/units/pattern/defang.py](refinery/units/pattern/defang.py)
- [refinery/units/pattern/dnsdomain.py](refinery/units/pattern/dnsdomain.py)
- [refinery/units/pattern/resplit.py](refinery/units/pattern/resplit.py)
- [refinery/units/pattern/resub.py](refinery/units/pattern/resub.py)
- [refinery/units/pattern/rex.py](refinery/units/pattern/rex.py)
- [refinery/units/pattern/urlguards.py](refinery/units/pattern/urlguards.py)
- [refinery/units/pattern/xtp.py](refinery/units/pattern/xtp.py)
- [setup.py](setup.py)
- [test/lib/test_argformats.py](test/lib/test_argformats.py)
- [test/lib/test_emulator.py](test/lib/test_emulator.py)
- [test/lib/test_frame.py](test/lib/test_frame.py)
- [test/lib/test_interval.py](test/lib/test_interval.py)
- [test/lib/test_meta.py](test/lib/test_meta.py)
- [test/lib/test_structures.py](test/lib/test_structures.py)
- [test/units/compression/test_blz.py](test/units/compression/test_blz.py)
- [test/units/compression/test_lz4.py](test/units/compression/test_lz4.py)
- [test/units/crypto/hash/test_imphash.py](test/units/crypto/hash/test_imphash.py)
- [test/units/formats/archive/test_innopwd.py](test/units/formats/archive/test_innopwd.py)
- [test/units/formats/archive/test_xtace.py](test/units/formats/archive/test_xtace.py)
- [test/units/formats/archive/test_xtinno.py](test/units/formats/archive/test_xtinno.py)
- [test/units/formats/archive/test_xtnode.py](test/units/formats/archive/test_xtnode.py)
- [test/units/formats/exe/test_vstack.py](test/units/formats/exe/test_vstack.py)
- [test/units/formats/test_ifps.py](test/units/formats/test_ifps.py)
- [test/units/meta/test_push.py](test/units/meta/test_push.py)
- [test/units/meta/test_put.py](test/units/meta/test_put.py)
- [test/units/pattern/test_carve.py](test/units/pattern/test_carve.py)
- [test/units/pattern/test_defang.py](test/units/pattern/test_defang.py)
- [test/units/pattern/test_resplit.py](test/units/pattern/test_resplit.py)
- [test/units/pattern/test_resub.py](test/units/pattern/test_resub.py)
- [test/units/pattern/test_rex.py](test/units/pattern/test_rex.py)
- [test/units/pattern/test_urlguards.py](test/units/pattern/test_urlguards.py)
- [test/units/pattern/test_xtp.py](test/units/pattern/test_xtp.py)
- [test/units/test_grabbag.py](test/units/test_grabbag.py)
- [test/units/test_misc.py](test/units/test_misc.py)
- [update.ps1](update.ps1)
- [update.sh](update.sh)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the `refinery` codebase. It serves as a reference for onboarding engineers to understand how natural language concepts map to specific code entities.

## Core Concepts

### Unit
The fundamental building block of refinery. A **Unit** is a class that performs a specific transformation on binary data.
- **Implementation**: Units inherit from `refinery.units.Unit` [refinery/units/__init__.py:10-15]().
- **Execution**: The core logic resides in the `process` method [refinery/units/__init__.py:11-11](). Reversible units implement a `reverse` method [refinery/units/__init__.py:12-12]().
- **Entry Points**: Units marked as `Entry` are exposed as standalone shell commands [refinery/__init__.py:18-20]().

### Pipeline
A sequence of units connected together where the output of one unit becomes the input of the next.
- **Syntax**: In Python, the bitwise OR operator `|` is overloaded to chain units [refinery/units/__init__.py:85-87]().
- **Data Flow**: Data flows from left to right. A pipeline can be fed by a byte string and terminated by an output sink like `...` (identity) or a file stream [refinery/units/__init__.py:105-116]().

### Framing
A protocol for handling multiple chunks of data simultaneously within a single pipeline execution.
- **Initialization**: Triggered by the `[` argument at the end of a command [refinery/lib/frame.py:8-9]().
- **Serialization**: Frames are serialized using a specific header starting with the `MAGIC` constant `FEED1985C0CAC01AC0DE` [refinery/lib/frame.py:154-155]().
- **Nesting**: Frames can be nested into a "Frame Tree" [refinery/lib/frame.py:35-41]().

### Multibin
A specialized syntax for unit arguments that allows preprocessing data with "handlers" before the unit receives it.
- **Handlers**: Prefixes like `h:` (hex), `b64:` (base64), or `md5:` (hashing) [refinery/lib/argformats.py:12-18]().
- **Delayed Evaluation**: Arguments that depend on the input data (like `copy` or `cut`) use the `DelayedArgument` system [refinery/lib/argformats.py:79-84]().

---

## Data Model Entities

### Chunk
The primary data container used during pipeline execution. It inherits from `bytearray` but includes an attached metadata dictionary.
- **Class**: `refinery.lib.frame.Chunk` [refinery/lib/frame.py:178-182]().
- **Metadata**: Accessible via the `meta` attribute, which is an instance of `LazyMetaOracle` [refinery/lib/frame.py:202-202]().

### LazyMetaOracle
A dictionary-like object attached to every `Chunk` that manages metadata variables.
- **Lazy Evaluation**: Many "magic" variables (like `md5`, `entropy`, or `magic` file type) are only calculated when accessed [refinery/lib/meta.py:68-72]().
- **Implementation**: Defined in `refinery.lib.meta.LazyMetaOracle` [refinery/lib/meta.py:132-132]().

### MemoryFile
A file-like wrapper around byte sequences (bytes, bytearray, or memoryview) to provide `read`, `write`, and `seek` capabilities without copying data.
- **Class**: `refinery.lib.structures.MemoryFile` [refinery/lib/structures.py:122-126]().
- **Stream Detour**: A context manager `StreamDetour` allows temporarily seeking to a different offset and automatically returning to the original position [refinery/lib/structures.py:102-111]().

---

## System Architecture Diagrams

### From Command Line to Unit Execution
This diagram bridges the natural language command concepts to the internal classes that handle them.

Title: Pipeline Initialization and Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        CMD["Shell Command: 'emit data | xor 0xAA'"]
        ARG["Argument: '0xAA'"]
        PIPE["Pipe Operator: '|'"]
    end

    subgraph "Code Entity Space (refinery/units/__init__.py)"
        Entry["Entry Point"]
        Parser["refinery.lib.argparser.ArgumentParserWithKeywordHooks"]
        UnitClass["refinery.units.Unit"]
        RunMethod["Unit.run()"]
        ProcessMethod["Unit.process()"]
    end

    subgraph "Argument Handling (refinery/lib/argformats.py)"
        DBA["DelayedBinaryArgument"]
    end

    CMD --> Entry
    Entry --> Parser
    ARG --> DBA
    DBA --> UnitClass
    PIPE --> RunMethod
    RunMethod --> ProcessMethod
```
**Sources:** [refinery/units/__init__.py:14-15](), [refinery/lib/argformats.py:71-72](), [refinery/lib/argparser.py:177-177]().

### Data Representation and Metadata
This diagram shows how binary data is associated with its metadata during the lifecycle of a `Chunk`.

Title: Chunk and Metadata Association
```mermaid
graph LR
    subgraph "Natural Language Space"
        Data["Binary Content"]
        Meta["File Hashes / Path / Entropy"]
    end

    subgraph "Code Entity Space (refinery/lib/frame.py)"
        Chunk["class Chunk(bytearray)"]
    end

    subgraph "Metadata Engine (refinery/lib/meta.py)"
        Oracle["class LazyMetaOracle"]
        Derivation["_Derivation Protocol"]
    end

    Data -- "is stored in" --> Chunk
    Meta -- "is managed by" --> Oracle
    Chunk -- "has property .meta" --> Oracle
    Oracle -- "computes values via" --> Derivation
```
**Sources:** [refinery/lib/frame.py:178-182](), [refinery/lib/meta.py:132-142](), [refinery/lib/meta.py:68-88]().

---

## Domain-Specific Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Squeezing** | Concatenating all outputs of a unit into a single chunk using `[]` syntax. | [refinery/lib/frame.py:84-91]() |
| **Visibility** | Whether a chunk is processed by the current unit or forwarded as-is. | [refinery/lib/frame.py:96-99]() |
| **Multibin Handler** | A prefix in an argument that transforms the argument string (e.g., `hex:`, `b64:`). | [refinery/lib/argformats.py:4-19]() |
| **Magic Variable** | Metadata keys automatically available on chunks (e.g., `index`, `size`, `crc32`). | [refinery/lib/meta.py:66-89]() |
| **Final Handler** | A multibin handler that stops further recursive processing (e.g., `s:`, `copy:`). | [refinery/lib/argformats.py:24-28]() |
| **Stream Detour** | Temporarily changing the cursor of a `MemoryFile` using a context manager. | [refinery/lib/structures.py:102-121]() |

---

## Specialized Subsystems

### The Pattern System
Refinery uses a wrapper around Python's `re` module to allow combining patterns and handling both string and byte inputs seamlessly.
- **Pattern Wrapper**: `refinery.lib.patterns.pattern` [refinery/lib/patterns/__init__.py:93-102]().
- **Alphabet**: A specialized pattern for matching strings from a specific character set [refinery/lib/patterns/__init__.py:150-154]().

### Emulator Infrastructure
Used for advanced analysis of executables and scripts (like Inno Setup or Batch).
- **VStack**: An emulation unit for extracting patched memory regions [refinery/units/formats/exe/vstack.py:129-131]().
- **EmuState**: Tracks the state of an emulation session, including memory maps and registers [refinery/units/formats/exe/vstack.py:72-88]().

**Sources:** [refinery/lib/patterns/__init__.py:1-223](), [refinery/units/formats/exe/vstack.py:1-206]().