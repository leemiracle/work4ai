<!-- source: DeepWiki mcp.deepwiki.com · repo anestisb/vdexExtractor · page 3 DEX and CDEX File Format · fetched 2026-11-16 -->

# DEX and CDEX File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dex.c](src/dex.c)
- [src/dex.h](src/dex.h)

</details>



This page documents the binary format of standard DEX and Compact DEX (CDEX) files as modeled in the vdexExtractor codebase. It covers magic byte identification, header memory layouts, section organization, ID table structures, class and code item representations, and CDEX-specific encoding differences.

For the parsing API built on top of these structures (accessor functions, LEB128 utilities, CRC computation), see [DEX Parsing API](#3.1). For instruction-level encoding within code items, see [Instruction Processing](#3.2). For how DEX/CDEX files are embedded within Vdex containers, see [Vdex File Processing](#4).

---

## File Type Identification

The `dexType` enum ([src/dex.h:75]()) classifies any buffer as one of three values:

| Value | Meaning |
|---|---|
| `kDexInvalid` (0) | Not a recognized DEX or CDEX file |
| `kNormalDex` (1) | Standard DEX file |
| `kCompactDex` (2) | Compact DEX (CDEX) file |

The function `dex_checkType` ([src/dex.c:346-356]()) performs a `memcmp` against the leading magic bytes of a buffer and returns the appropriate `dexType`. All subsequent accessor functions dispatch on this type to read from either `dexHeader` or `cdexHeader`.

### Magic Bytes and Supported Versions

**Standard DEX** magic is the 4-byte sequence `dex\n`, followed by a 4-byte version string and a null terminator. Supported versions are defined in `kDexMagicVersions` ([src/dex.h:59-67]()):

| Version String | Android Release |
|---|---|
| `035\0` | Baseline |
| `037\0` | — |
| `038\0` | Android O |
| `039\0` | Beyond Android O |

**Compact DEX** magic is the 4-byte sequence `cdex`, followed by a version string. The only supported version is defined in `kCDexMagicVersions` ([src/dex.h:69-73]()):

| Version String | Android Release |
|---|---|
| `001\0` | Android P and above |

The `dexMagic` struct ([src/dex.h:77-80]()) holds both fields:

```
typedef struct __attribute__((packed)) {
  char dex[4];   // "dex\n" or "cdex"
  char ver[4];   // e.g. "035\0"
} dexMagic;
```

---

## Header Structures

### Standard DEX: `dexHeader`

Defined at [src/dex.h:82-106](). All fields are `u4` (32-bit unsigned little-endian), packed with no padding.

**Diagram: `dexHeader` Field Layout**

```mermaid
block-beta
  columns 1
  block:hdr["dexHeader (112 bytes)"]
    A["magic (8 bytes): dexMagic"]
    B["checksum: u4 — Adler-32 of bytes after this field"]
    C["signature (20 bytes): SHA-1"]
    D["fileSize: u4"]
    E["headerSize: u4 — must equal sizeof(dexHeader)"]
    F["endianTag: u4"]
    G["linkSize: u4 / linkOff: u4"]
    H["mapOff: u4"]
    I["stringIdsSize: u4 / stringIdsOff: u4"]
    J["typeIdsSize: u4 / typeIdsOff: u4"]
    K["protoIdsSize: u4 / protoIdsOff: u4"]
    L["fieldIdsSize: u4 / fieldIdsOff: u4"]
    M["methodIdsSize: u4 / methodIdsOff: u4"]
    N["classDefsSize: u4 / classDefsOff: u4"]
    O["dataSize: u4 / dataOff: u4"]
  end
```

Sources: [src/dex.h:82-106]()

### Compact DEX: `cdexHeader`

Defined at [src/dex.h:108-138](). It is a strict superset of `dexHeader` — the first 112 bytes are identical, followed by six additional CDEX-only fields.

| Field | Type | Description |
|---|---|---|
| `featureFlags` | `u4` | Bitmask of optional CDEX features enabled |
| `debugInfoOffsetsPos` | `u4` | File offset of the debug info offsets section |
| `debugInfoOffsetsTableOffset` | `u4` | Offset of the lookup table within the debug info offsets section |
| `debugInfoBase` | `u4` | Base value used when decoding debug info offsets |
| `ownedDataBegin` | `u4` | Start of data section exclusively owned by this CDEX file |
| `ownedDataEnd` | `u4` | End (exclusive) of data section exclusively owned by this CDEX file |

The `ownedDataBegin` and `ownedDataEnd` fields are critical when extracting CDEX files from a Vdex container, because multiple CDEX files within a single Vdex share a data section. The backend uses these fields to reconstruct the standalone CDEX file by appending the owned data slice. See [Processing Backends](#4.2) for details.

**Diagram: `cdexHeader` Extension over `dexHeader`**

```mermaid
block-beta
  columns 1
  block:base["dexHeader fields (112 bytes) — identical layout"]
    F1["magic, checksum, signature, fileSize, headerSize, endianTag"]
    F2["linkSize, linkOff, mapOff"]
    F3["stringIds, typeIds, protoIds, fieldIds, methodIds, classDefs, data"]
  end
  block:ext["cdexHeader-only extension (24 bytes)"]
    E1["featureFlags: u4"]
    E2["debugInfoOffsetsPos: u4"]
    E3["debugInfoOffsetsTableOffset: u4"]
    E4["debugInfoBase: u4"]
    E5["ownedDataBegin: u4"]
    E6["ownedDataEnd: u4"]
  end
  base --> ext
```

Sources: [src/dex.h:108-138](), [src/dex.c:580-608]()

---

## Section Organization

Every DEX or CDEX file is organized as a set of indexed sections. The header contains a `(size, offset)` pair for each section. Offsets are byte offsets from the start of the file.

**Diagram: DEX Section Map**

```mermaid
flowchart TD
  H["dexHeader / cdexHeader"]
  SI["String ID Table\n(stringIdsSize × dexStringId)"]
  TI["Type ID Table\n(typeIdsSize × dexTypeId)"]
  PI["Proto ID Table\n(protoIdsSize × dexProtoId)"]
  FI["Field ID Table\n(fieldIdsSize × dexFieldId)"]
  MI["Method ID Table\n(methodIdsSize × dexMethodId)"]
  CD["Class Def Table\n(classDefsSize × dexClassDef)"]
  DA["Data Section\n(string data, code items,\nclass data, annotations, ...)"]
  MAP["Map List\n(dexMapList at mapOff)"]

  H -->|"stringIdsOff"| SI
  H -->|"typeIdsOff"| TI
  H -->|"protoIdsOff"| PI
  H -->|"fieldIdsOff"| FI
  H -->|"methodIdsOff"| MI
  H -->|"classDefsOff"| CD
  H -->|"dataOff"| DA
  H -->|"mapOff"| MAP

  SI -->|"stringDataOff → data section"| DA
  PI -->|"parametersOff → data section"| DA
  CD -->|"classDataOff → data section"| DA
  CD -->|"staticValuesOff → data section"| DA
```

Sources: [src/dex.h:82-106](), [src/dex.c:468-578]()

> **CDEX data address:** In standard DEX, all section offsets are relative to the start of the file buffer. In CDEX, the data section may be located at a different base address, resolved by `dex_getDataAddr` ([src/dex.c:610-616]()). For normal DEX, it returns `cursor`; for CDEX, it returns `cursor + dex_getDataOff(cursor)`. All data-relative lookups (string data, class data, proto parameters) use `dex_getDataAddr` rather than the raw buffer pointer.

---

## ID Table Entry Structures

These fixed-size, packed structs form the index tables that reference data in the data section.

**Diagram: ID Structures and Their Relationships**

```mermaid
erDiagram
  dexStringId {
    u4 stringDataOff
  }
  dexTypeId {
    u4 descriptorIdx
  }
  dexProtoId {
    u4 shortyIdx
    u4 returnTypeIdx
    u4 parametersOff
  }
  dexFieldId {
    u2 classIdx
    u2 typeIdx
    u4 nameIdx
  }
  dexMethodId {
    u2 classIdx
    u2 protoIdx
    u4 nameIdx
  }
  dexClassDef {
    u4 classIdx
    u4 accessFlags
    u4 superclassOdx
    u4 interfacesOff
    u4 sourceFileIdx
    u4 annotationsOff
    u4 classDataOff
    u4 staticValuesOff
  }

  dexTypeId ||--|| dexStringId : "descriptorIdx -> string"
  dexFieldId ||--|| dexTypeId : "classIdx -> type"
  dexFieldId ||--|| dexTypeId : "typeIdx -> type"
  dexFieldId ||--|| dexStringId : "nameIdx -> string"
  dexMethodId ||--|| dexTypeId : "classIdx -> type"
  dexMethodId ||--|| dexProtoId : "protoIdx -> proto"
  dexMethodId ||--|| dexStringId : "nameIdx -> string"
  dexProtoId ||--|| dexStringId : "shortyIdx -> string"
  dexProtoId ||--|| dexTypeId : "returnTypeIdx -> type"
  dexClassDef ||--|| dexTypeId : "classIdx -> type"
```

Sources: [src/dex.h:140-175]()

---

## Class Data Structures

Class bodies are stored in the data section, referenced by `dexClassDef.classDataOff`. They are encoded as a sequence of ULEB128 values, not as fixed-size structs.

### `dexClassDataHeader`

Parsed by `dex_readClassDataHeader` ([src/dex.c:816-821]()):

| Field | Type | Description |
|---|---|---|
| `staticFieldsSize` | ULEB128 → `u4` | Number of static fields |
| `instanceFieldsSize` | ULEB128 → `u4` | Number of instance fields |
| `directMethodsSize` | ULEB128 → `u4` | Number of direct methods |
| `virtualMethodsSize` | ULEB128 → `u4` | Number of virtual methods |

### `dexField`

Parsed by `dex_readClassDataField` ([src/dex.c:823-826]()):

| Field | Type | Description |
|---|---|---|
| `fieldIdx` | ULEB128 → `u4` | Index delta into field ID table |
| `accessFlags` | ULEB128 → `u4` | Encoded access flags (may include hidden API bits) |

### `dexMethod`

Parsed by `dex_readClassDataMethod` ([src/dex.c:828-832]()):

| Field | Type | Description |
|---|---|---|
| `methodIdx` | ULEB128 → `u4` | Index delta into method ID table |
| `accessFlags` | ULEB128 → `u4` | Encoded access flags |
| `codeOff` | ULEB128 → `u4` | Byte offset to the code item, or 0 if abstract/native |

---

## Code Item Structures

### Standard DEX: `dexCode`

Defined at [src/dex.h:198-218](). 4-byte aligned, all fields are fixed-size.

| Field | Type | Description |
|---|---|---|
| `registersSize` | `u2` | Total register count (locals + parameters) |
| `insSize` | `u2` | Words of incoming arguments |
| `outsSize` | `u2` | Words of outgoing argument space |
| `triesSize` | `u2` | Number of `try_item` entries |
| `debugInfoOff` | `u4` | File offset to debug info stream |
| `insnsSize` | `u4` | Instruction array length in 16-bit code units |
| `insns[1]` | `u2[]` | Bytecode array |

### Compact DEX: `cdexCode`

Defined at [src/dex.h:220-231](). 2-byte aligned with a compact encoding.

| Field | Type | Description |
|---|---|---|
| `fields` | `u2` | Packed nibbles: `[registers_size:4][ins_size:4][outs_size:4][tries_size:4]` |
| `insnsCountAndFlags` | `u2` | `flags:5` (pre-header flags) \| `insnsCount:11` |
| `insns[1]` | `u2[]` | Bytecode array |

The compact encoding requires decoding via `dex_DecodeCDexFields` ([src/dex.c:1302-1349]()). When any of the 4-bit nibble fields overflow (value ≥ 16), the excess is stored in optional **pre-header** `u2` words placed immediately before the `cdexCode` struct in memory. The presence of each pre-header word is indicated by bits in `insnsCountAndFlags`:

| Bit Flag Constant | Bit Position | Pre-header Contains |
|---|---|---|
| `kFlagPreHeaderRegisterSize` | 0 | Extra `registersSize` |
| `kFlagPreHeaderInsSize` | 1 | Extra `insSize` |
| `kFlagPreHeaderOutsSize` | 2 | Extra `outsSize` |
| `kFlagPreHeaderTriesSize` | 3 | Extra `triesSize` |
| `kFlagPreHeaderInsnsSize` | 4 | Extra `insnsCount` (split over two `u2` words: high 16 bits then low 16 bits) |

The instruction count shift is defined as `kInsnsSizeShift = 5`, so `insnsCountAndFlags >> 5` gives the low 11 bits of the instruction count.

Sources: [src/dex.h:33-48](), [src/dex.h:220-231](), [src/dex.c:1302-1349]()

---

## Checksum

Both `dexHeader` and `cdexHeader` include a `checksum` field at byte offset 8 (immediately after the 8-byte magic). The checksum is an **Adler-32** of all bytes in the file starting from byte offset 12 (i.e., excluding the magic and the checksum field itself).

- `dex_computeDexCRC` ([src/dex.c:692-698]()) computes the Adler-32 using zlib's `adler32`.
- `dex_repairDexCRC` ([src/dex.c:700-703]()) recomputes and writes it back in-place.

The constant `non_sum = sizeof(dexMagic) + sizeof(u4)` (= 8 + 4 = 12) determines the skip region.

---

## Validation Functions

| Function | Location | What it checks |
|---|---|---|
| `dex_checkType` | [src/dex.c:346-356]() | Magic prefix only; returns `dexType` |
| `dex_isValidDex` | [src/dex.c:358-378]() | `headerSize == sizeof(dexHeader)` AND magic AND version string in `kDexMagicVersions` |
| `dex_isValidCDex` | [src/dex.c:380-402]() | `headerSize == sizeof(cdexHeader)` AND magic AND version string in `kCDexMagicVersions` |

Sources: [src/dex.c:346-402](), [src/dex.h:51-73]()

---

## Accessor Dispatch Pattern

Every header field has a corresponding accessor function in `dex.c` that dispatches on `dex_checkType` to read from the correct struct type. For example, `dex_getStringIdsSize` ([src/dex.c:468-474]()) reads from `dexHeader` or `cdexHeader` depending on the detected type. CDEX-only fields (`featureFlags`, `debugInfoOffsetsPos`, etc.) use `CHECK(dex_checkType(cursor) == kCompactDex)` to enforce they are only called on CDEX buffers.

**Diagram: Accessor Dispatch**

```mermaid
flowchart TD
  caller["Caller passes const u1* cursor"]
  check["dex_checkType(cursor)\nmemcmp kDexMagic / kCDexMagic"]
  normal["Cast to dexHeader*\nread field"]
  compact["Cast to cdexHeader*\nread field"]
  cdex_only["CDEX-only accessors\n(dex_getFeatureFlags,\ndex_getOwnedDataBegin, ...)"]
  guard["CHECK(kCompactDex)\naborts if called on normal DEX"]

  caller --> check
  check -->|"kNormalDex"| normal
  check -->|"kCompactDex"| compact
  compact --> cdex_only
  cdex_only --> guard
```

Sources: [src/dex.c:468-608](), [src/dex.h:292-322]()

---

## Access Flag Encoding (Hidden API Bits)

Android's hidden API restriction mechanism encodes extra metadata into the access flags field of class data entries in a Vdex file. The unhiding process is handled by `dex_unhideAccessFlags` ([src/dex.c:1373-1381]()) and `dex_decodeAccessFlagsFromDex` ([src/dex.c:1364-1371]()).

The encoding uses two bits within the `accessFlags` ULEB128:
- **First bit:** `kAccVisibilityFlags` determines if the first hidden bit is set (checked via `IsFirstBitSet`).
- **Second bit:** Depends on whether `kAccNative` is set — either `kAccDexHiddenBitNative` or `kAccDexHiddenBit`.

The `dex_unhideAccessFlags` function walks back through the ULEB128 stream using `dex_reverseSearchULeb128`, then overwrites the flags value in-place with `dex_updateULeb128`. For methods, it walks back an extra ULEB128 field (the `methodIdx` delta) before reaching the `accessFlags`.

Sources: [src/dex.c:1364-1381](), [src/dex.h:417-420]()

---

