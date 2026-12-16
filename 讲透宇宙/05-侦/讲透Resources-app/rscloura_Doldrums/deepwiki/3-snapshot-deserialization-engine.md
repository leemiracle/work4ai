<!-- source: DeepWiki mcp.deepwiki.com · repo rscloura/Doldrums · page 3 Snapshot Deserialization Engine · fetched 2026-11-16 -->

# Snapshot Deserialization Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_10/Cluster.py](src/v2_10/Cluster.py)
- [src/v2_10/Snapshot.py](src/v2_10/Snapshot.py)

</details>



The snapshot deserialization engine is responsible for parsing serialized Dart VM and isolate heap streams from AOT binaries into structured, traversable Python object graphs. Operating across version-specific packages like `src/v2_10/` and `src/v2_12/`, the engine handles stream navigation, header verification, architecture-specific constants configuration, and two-pass object allocation and filling via cluster handlers.

For details on how individual sub-components operate, refer to the child pages:
- Snapshot Reader: [Snapshot Reader](#3.1)
- Cluster Deserializers: [Cluster Deserializers](#3.2)
- Class IDs and Type Classification: [Class IDs and Type Classification](#3.3)
- Low-Level Support Modules: [Low-Level Support Modules](#3.4)

---

## 3.1. Snapshot Reader

The core orchestration of the snapshot parsing process is driven by the `Snapshot` class defined in `src/v2_10/Snapshot.py`. It accepts raw binary heap data, reads and validates the header, sets up architectural word sizes and alignment rules, establishes base pre-allocated objects, and executes the multi-phase cluster allocation and reference-filling passes.

```mermaid
graph TD
    subcode ["Snapshot.__init__"]
    parseH ["Snapshot.parseHeader"]
    fieldS ["Snapshot.fieldSetup"]
    baseObj ["Snapshot.addBaseObjects"]
    allocC ["Snapshot.readClusterAlloc"]
    fillC ["cluster.readFill"]

    subcode --> parseH
    parseH --> fieldS
    fieldS --> baseObj
    baseObj --> allocC
    allocC --> fillC
```
*Figure 1: High-level initialization flow of the `Snapshot` reader pipeline.*

Sources: `[src/v2_10/Snapshot.py:10-41]`, `[src/v2_10/Snapshot.py:42-54]`

For complete details on stream reading, header/kind parsing, reference table mechanics, and `getSummary()` generation, see [Snapshot Reader](#3.1).

---

## 3.2. Cluster Deserializers

Heap objects in Doldrums are grouped into serialization clusters managed by `Cluster.py`. The engine routes class IDs (`cid`) via `getDeserializerForCid()` to distinct handlers that instantiate appropriate deserializers for classes, functions, code objects, object pools, instances, and typed data blocks.

```mermaid
graph TD
    getCid ["Cluster.getDeserializerForCid"]
    alloc ["readAlloc"]
    fill ["readFill"]
    classDeser ["ClassDeserializer"]
    patchDeser ["PatchClassDeserializer"]
    roDeser ["RODataDeserializer"]

    getCid --> classDeser
    getCid --> patchDeser
    getCid --> roDeser
    classDeser --> alloc
    classDeser --> fill
```
*Diagram 2: Cluster dispatch and lifecycle phases.*

Sources: `[src/v2_10/Cluster.py:9-22]`, `[src/v2_10/Cluster.py:33-47]`

For detailed breakdowns of `readAlloc`/`readFill` passes and the complete catalog of per-CID deserializers, see [Cluster Deserializers](#3.2).

---

## 3.3. Class IDs and Type Classification

The deserialization engine maps raw numeric identifiers to Dart runtime structures using `ClassId` enums and classification helpers. This includes identifying core types, typed-data base/view/external buffers, foreign function interface (FFI) bindings, WebAssembly (WASM) classes, and performing remainder arithmetic against architectural constants.

Sources: `[src/v2_10/ClassId.py:1-50]`, `[src/v2_10/Cluster.py:4-8]`

For a full categorization of class IDs, typed data flags, and arithmetic rules, see [Class IDs and Type Classification](#3.3).

---

## 3.4. Low-Level Support Modules

Low-level stream navigation, numeric decoding, word-size adjustments, alignment calculations, and unboxed field bitmasks are handled by support modules. These include `Constants.py`, `Utils.py` (with `StreamUtils`, `DecodeUtils`, `NumericUtils`), `TypedData.py`, and `UnboxedFieldBitmap.py`.

Sources: `[src/v2_10/Utils.py:1-40]`, `[src/v2_10/UnboxedFieldBitmap.py:1-25]`

For detailed technical references on stream helpers, primitive decoding routines, and bitfield parsing, see [Low-Level Support Modules](#3.4).

---

