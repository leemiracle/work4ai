<!-- source: DeepWiki mcp.deepwiki.com · repo lclevy/canon_cr3 · extra page TiffIfd — TIFF/EXIF/MakerNote Parsing · fetched 2026-11-16 -->

# TiffIfd — TIFF/EXIF/MakerNote Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/TiffIfd.py](CRaw3/TiffIfd.py)

</details>



This page documents the `TiffIfd` class and helper functions in `CRaw3/TiffIfd.py`, which provide TIFF Image File Directory (IFD) parsing, EXIF metadata extraction, and MakerNote decoding capabilities used across Canon CR3 and legacy formats.

## Purpose and Scope

The `TiffIfd` module parses structured TIFF-based metadata blocks found inside CR3 containers (such as within CTMD timed metadata or embedded preview boxes) and legacy formats. It defines standard TIFF data types, Canon-specific tag constants, raw parsing routines using Python's `struct` module, and formatting helpers to inspect tags, offsets, and values.

Sources: [CRaw3/TiffIfd.py:1-146]()

---

## TIFF / MakerNote Architecture and Code Mapping

The following diagram bridges conceptual TIFF parsing steps to their specific implementation classes and functions within `CRaw3/TiffIfd.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["TIFF Header Verification"] --> B["IFD Entry Iteration"]
      B --> C["Type-Based Value Decoding"]
      C --> D["Console Display"]
    end

    subgraph "Code Entity Space"
      E["TiffIfd.__init__"] --> F["TiffIfd.S_IFD_ENTRY_REC"]
      F --> G["TiffIfd.print_entry"]
      G --> H["TiffIfd.display"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources: [CRaw3/TiffIfd.py:56-146]()

---

## TIFF Types and Tag Constants

`TiffIfd` defines standard TIFF type identifiers along with their respective byte lengths and string representations, as well as critical Canon tag constants.

### Supported TIFF Types

The module maps TIFF type codes to lengths and descriptive names:
- `TIFF_TYPE_UCHAR` (1) / `TIFF_TYPE_CHAR` (6): 1 byte
- `TIFF_TYPE_STRING` (2): 1 byte per character
- `TIFF_TYPE_USHORT` (3) / `TIFF_TYPE_SHORT` (8): 2 bytes
- `TIFF_TYPE_ULONG` (4) / `TIFF_TYPE_LONG` (9) / `TIFF_TYPE_FLOAT4` (11): 4 bytes
- `TIFF_TYPE_URATIONAL` (5) / `TIFF_TYPE_RATIONAL` (10): 8 bytes (`4+4`)
- `TIFF_TYPE_BYTESEQ` (7): 1 byte sequence
- `TIFF_TYPE_FLOAT8` (12): 8 bytes

These are stored in class-level arrays `tiffTypeLen`, `tiffTypeStr`, and `tiffTypeNames` [CRaw3/TiffIfd.py:52-54].

### Key Tag Constants

Key EXIF and MakerNote tags handled or referenced in the parser include:
- EXIF Image Attributes: `TIFF_EXIF_Model` (`0x110`), `TIFF_EXIF_ImageWidth` (`0x100`), `TIFF_EXIF_ImageHeight` (`0x101`) [CRaw3/TiffIfd.py:16-20].
- Preview/Thumbnail Offsets: `TIFF_EXIF_PreviewImageStart` / `TIFF_EXIF_StripOffsets` (`0x111`), `TIFF_EXIF_PreviewImageLength` / `TIFF_EXIF_StripByteCounts` (`0x117`), `TIFF_EXIF_ThumbnailOffset` (`0x201`), `TIFF_EXIF_ThumbnailLength` (`0x202`) [CRaw3/TiffIfd.py:17-24].
- MakerNotes and Sub-blocks: `TIFF_MAKERNOTE` (`0x927c`), `TIFF_EXIF` (`0x8769`), `TIFF_GPS` (`0x8825`), `TIFF_MAKERNOTE_SENSORINFO` (`0xe0`), `TIFF_MAKERNOTE_CAMERASETTINGS` (`1`) [CRaw3/TiffIfd.py:26-36].

Sources: [CRaw3/TiffIfd.py:16-54]()

---

## IFD Parsing Implementation

The `TiffIfd.__init__` constructor initializes the parser state, validates the TIFF header when present, and extracts individual IFD entries into a structured dictionary.

```mermaid
graph TD
    I["TiffIfd.__init__"] --> J{"has_header?"}
    J -- Yes --> K["Check Byte Order 'II' & Marker 0x2a"]
    J -- No --> L["Set ptr = 0"]
    K --> M["Read Entry Count n"]
    L --> M
    M --> N["Loop n Entries"]
    N --> O["Unpack S_IFD_ENTRY_REC '<HHLL'"]
    O --> P["Store NT_IFD_ENTRY in self.ifd"]
    P --> Q{"get_next?"}
    Q -- Yes --> R["Read Next IFD Offset"]
```

### Key Functions
- `getShortLE(d, a)` [CRaw3/TiffIfd.py:6-7](): Unpacks a 16-bit little-endian unsigned short from byte array `d` at offset `a`.
- `getLongLE(d, a)` [CRaw3/TiffIfd.py:9-10](): Unpacks a 32-bit little-endian unsigned long from byte array `d` at offset `a`.
- `TiffIfd.__init__(self, data, length, base, name, display=True, has_header=True, get_next=False)` [CRaw3/TiffIfd.py:59-94](): Parses the byte stream. It expects little-endian byte order (`b'II'`) and TIFF magic marker `0x2a`. Each 12-byte IFD entry is unpacked using `S_IFD_ENTRY_REC` (`Struct('<HHLL')`) [CRaw3/TiffIfd.py:56] into named tuples `NT_IFD_ENTRY` (`offset`, `tag`, `type`, `length`, `value`) [CRaw3/TiffIfd.py:57].

Sources: [CRaw3/TiffIfd.py:6-94]()

---

## Entry Formatting and Display

The module includes utilities to format tag values according to their TIFF data types and print a hierarchical debug representation.

- `print_entry(self, type, length, val, max)` [CRaw3/TiffIfd.py:95-141](): Inspects the entry `type` and formats the value or referenced buffer data (handling `UCHAR`, `STRING`, `USHORT`, `ULONG`, `BYTESEQ`, and `URATIONAL` types). Limits output using the `max` parameter.
- `display(self, depth=0)` [CRaw3/TiffIfd.py:143-146](): Iterates through all entries in `self.ifd`, printing indentation based on `depth`, entry file offset, tag ID in decimal and hexadecimal, type name, length, and raw/value data.

Sources: [CRaw3/TiffIfd.py:95-146]()

---

