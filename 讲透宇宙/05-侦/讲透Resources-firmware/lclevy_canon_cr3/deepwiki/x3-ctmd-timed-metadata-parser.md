<!-- source: DeepWiki mcp.deepwiki.com · repo lclevy/canon_cr3 · extra page Ctmd — Timed Metadata Parser · fetched 2026-11-16 -->

# Ctmd — Timed Metadata Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/Ctmd.py](CRaw3/Ctmd.py)

</details>



## Purpose and Scope

The `Ctmd` class is responsible for parsing Canon Timed Metadata (`CTMD`) records found within Canon CR3 and CRM raw files. Timed metadata tracks parameters such as high-frequency timestamps, focal length adjustments, exposure settings, and embedded TIFF metadata blocks across individual frames or "rolls" of pictures. This document details the binary structures, record routing logic, parsing pipeline, and display functions implemented in `CRaw3/Ctmd.py`.

Sources: [CRaw3/Ctmd.py:1-92]()

---

## Binary Structures and Header Layouts

The `Ctmd` parser relies heavily on Python's `struct` module to unpack big-endian index headers and little-endian record payloads. 

### Index Header and Entries
The CTMD container begins with an index structure that maps out the record types and their respective sizes:
* `S_CTMD_INDEX_HEADER`: Unpacks big-endian (`>`) three 4-byte integers (`LLL`), identifying the total number of index entries [CRaw3/Ctmd.py:8]().
* `S_CTMD_INDEX_ENTRY`: Unpacks two 2-byte integers and a 4-byte integer (`HHL`), producing a `ctmd_index_entry` namedtuple containing the `type` and `size` of each metadata record [CRaw3/Ctmd.py:9-10]().

### Record Headers and Primitive Formats
Individual records follow a standardized header layout (`S_CTMD_RECORD_HEADER`) defined as little-endian (`<`) with format `LHBBHH` (record size, record type, and auxiliary flag bytes) [CRaw3/Ctmd.py:22-23](). 

The parser handles several specific record types with dedicated binary formats:

| Record Type Constant | Value | Struct Format (`<`) | NamedTuple | Description |
| :--- | :--- | :--- | :--- | :--- |
| `CTMD_TYPE_TIMESTAMP` | `1` | `HHBBBBBB` | `ctmd_timestamp` | Year, month, day, hour, minute, second, millisecond [CRaw3/Ctmd.py:27-29]() |
| `CTMD_TYPE_FOCAL` | `4` | `HH` | `ctmd_focal` | Focal length numerator and denominator [CRaw3/Ctmd.py:30-32]() |
| `CTMD_TYPE_EXPOSURE` | `5` | `HHHHL` | `ctmd_exposure` | F-number, exposure time fractions, and ISO [CRaw3/Ctmd.py:33-35]() |
| `CTMD_TIFF_TYPES` | `7, 8, 9` | `LL` (Sub-header) | `TiffIfd` object | Embedded TIFF blocks and subtags [CRaw3/Ctmd.py:24-25]() |

Sources: [CRaw3/Ctmd.py:8-35]()

---

## Parsing Flow and Record Routing

The `Ctmd` initialization method `__init__()` parses the primary index list from the raw byte stream [CRaw3/Ctmd.py:12-21](). The core extraction logic is executed in the `parse()` method, which iterates over file offsets and routes records based on their `record_type` [CRaw3/Ctmd.py:37-74]().

```mermaid
graph TD
    A["Raw Data Stream"/.CR3.] --> B["Ctmd.__init__"]
    B --> C["Unpack S_CTMD_INDEX_HEADER & S_CTMD_INDEX_ENTRY"]
    C --> D["Ctmd.parse"]
    D --> E{"record_type in CTMD_TIFF_TYPES (7, 8, 9)?"}
    E -->|Yes| F["Unpack S_CTMD_TIFF_HEADER"]
    F --> G["Delegate to TiffIfd"]
    E -->|No| H{"record_type matches primitive?"}
    H -->|TIMESTAMP (1)| I["Unpack S_CTMD_TIMESTAMP"]
    H -->|FOCAL (4)| J["Unpack S_CTMD_FOCAL"]
    H -->|EXPOSURE (5)| K["Unpack S_CTMD_EXPOSURE"]
    H -->|Unknown| L["Store raw pointer / Skip unpacking"]
```

### Routing Logic Details
1. **TIFF Payloads (`CTMD_TIFF_TYPES` = `[7, 8, 9]`)**: When a record falls into these types, `parse()` loops through inner payloads using `S_CTMD_TIFF_HEADER` and delegates tag decoding to the `TiffIfd` class [CRaw3/Ctmd.py:49-57]().
2. **Primitive Metadata**: Timestamps, focal lengths, and exposures are unpacked directly into their respective namedtuples (`NT_CTMD_TIMESTAMP`, `NT_CTMD_FOCAL`, `NT_CTMD_EXPOSURE`) [CRaw3/Ctmd.py:60-68]().
3. **Unknown Records**: Any unrecognized record types are stored with a `None` content field and raw offset markers for later inspection [CRaw3/Ctmd.py:69-70]().

Sources: [CRaw3/Ctmd.py:12-74]()

---

## Display and Output Formatting

The `display()` method traverses the ordered dictionary `self.ctmd_list` and prints a structured summary of all parsed metadata records [CRaw3/Ctmd.py:76-92](). 

```mermaid
classDiagram
    class Ctmd {
        +list index_list
        +OrderedDict ctmd_list
        +bytes data
        +__init__(data, length, base, name)
        +parse(data) dict
        +display() void
    }
    class TiffIfd {
        +display(level) void
    }
    Ctmd --> TiffIfd : "Delegates TIFF tags to"
```

For TIFF-based records, `display()` iterates through internal subdirectories and invokes `TiffIfd.display()` [CRaw3/Ctmd.py:83-86](). For known primitive types (timestamp, exposure, focal length), it prints the namedtuple contents directly [CRaw3/Ctmd.py:88-89](). For unparsed or unknown binary chunks, it prints a hex-encoded representation via `hexlify()` [CRaw3/Ctmd.py:90-92]().

Sources: [CRaw3/Ctmd.py:76-92]()

---

## Sources
- [CRaw3/Ctmd.py]()

---

