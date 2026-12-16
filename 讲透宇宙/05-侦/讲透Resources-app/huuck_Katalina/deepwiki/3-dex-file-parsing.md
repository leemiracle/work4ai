<!-- source: DeepWiki mcp.deepwiki.com · repo huuck/Katalina · page 3 DEX File Parsing · fetched 2026-11-16 -->

# DEX File Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dex.py](dex.py)

</details>



The purpose of this section is to outline how Katalina parses Android Executable (`.dex`) files into structured Python objects [dex.py:18-29] using a declarative binary parsing framework. Katalina leverages `kaitaistruct` and custom parsing definitions to interpret headers, tables, string pools, and bytecode definitions without relying on external native tooling during runtime execution.

For detailed breakdowns of the underlying structures, see [DEX Structures and Tables](#3.1). For details on the parsing runtime and variable-length quantity decoding, see [Kaitai Runtime and VLQ Decoding](#3.2).

---

## High-Level DEX Architecture and Parsing Pipeline

When Katalina initializes emulation on a target file, the raw binary stream is passed into the top-level `Dex` struct [dex.py:43-47]. The parser reads the `HeaderItem` [dex.py:50] to locate metadata offsets (`string_ids_off`, `type_ids_off`, `class_defs_off`, etc.) [dex.py:79-92], which then guide subsequent lazy or eager reads of pool tables and class definitions.

```mermaid
graph TD
    BinaryStream["Binary Stream"] -->|Instantiates| DexClass["Dex (KaitaiStruct) [dex.py:18]"]
    DexClass -->|Reads Header| Header["Dex.HeaderItem [dex.py:52]"]
    Header -->|Provides Offsets| Map["Dex.MapList [dex.py:94]"]
    Map -->|Indexes Pools| Pools["String, Type, Proto, Field, Method IDs"]
    Pools -->|Resolves| Classes["ClassDefs and EncodedValues [dex.py:107]"]

    sub-1["Natural Language to Code Entity Mapping"]
```
*Sources: [dex.py:18-106]*

---

## Core DEX Representation in Python

The primary entry point for parsing is the `Dex` class which extends `KaitaiStruct` [dex.py:18]. It expects a valid Kaitai stream (`_io`) and automatically triggers `_read()` to unpack the file header [dex.py:43-51].

- **`Dex`**: The root container for all DEX components [dex.py:18].
- **`HeaderItem`**: Validates the `dex\n` magic bytes, version strings, checksums, and table offsets [dex.py:52-93].
- **`MapList`**: Provides an overview map of all items inside the DEX file, cataloging item types, counts, and absolute offsets [dex.py:94-106].
- **`EncodedValue`**: Handles heterogeneous typed values used in static field initializers and annotations via `ValueTypeEnum` [dex.py:107-167].

```mermaid
graph LR
    IO["KaitaiStream"] -->|__init__| Parse["Dex._read() [dex.py:49]"]
    Parse --> Head["HeaderItem [dex.py:50]"]
    Parse --> Structs["EncodedValue [dex.py:107]"]
    Structs --> VLQ["vlq_base128_le.py"]

    sub-2["Stream and Struct Interaction"]
```
*Sources: [dex.py:43-167], [vlq_base128_le.py:1-50]*

---

## Child Page Links

- **[DEX Structures and Tables](#3.1)**: Covers `HeaderItem`, `string_ids`, `type_ids`, `proto_ids`, `field_ids`, `method_ids`, `class_defs`, and `MapList`.
- **[Kaitai Runtime and VLQ Decoding](#3.2)**: Covers the `kaitaistruct` dependency, stream handling in `__init__.py`, and variable-length integer parsing in `vlq_base128_le.py`.

---

