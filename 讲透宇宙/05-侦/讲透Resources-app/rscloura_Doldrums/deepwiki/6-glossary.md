<!-- source: DeepWiki mcp.deepwiki.com · repo rscloura/Doldrums · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logo.png](logo.png)
- [src/v2_10/ClassId.py](src/v2_10/ClassId.py)
- [src/v2_10/Constants.py](src/v2_10/Constants.py)
- [src/v2_10/Kind.py](src/v2_10/Kind.py)

</details>



This page defines core Dart Virtual Machine (VM) and snapshot concepts used throughout the Doldrums codebase, mapping natural language technical terms directly to their corresponding Python classes, enums, constants, and data structures.

---

## 1. Snapshot and Snapshot Header

A **Snapshot** is a serialized representation of a Dart heap, containing objects, classes, functions, and metadata required to jump-start the Dart VM without re-running initialization scripts. The **Snapshot Header** precedes the snapshot data and defines its structural properties, such as magic numbers, length, and snapshot type.

In Doldrums, header layout parameters are defined as constants, and snapshot kinds are categorized via an enumeration.

```
SnapshotHeaderParsing
[ConstantsPy] --> [MagicField]
[ConstantsPy] --> [LengthField]
[ConstantsPy] --> [KindField]
[KindPy] --> [FullAotKind]
```
*(Sources: [src/v2_10/Constants.py:1-8](), [src/v2_10/Kind.py:3-10]())*

- **`kMagicOffset` / `kMagicSize`**: Identifies the beginning offset and byte size of the snapshot magic signature [src/v2_10/Constants.py:1-2]().
- **`kLengthOffset` / `kLengthSize`**: Specifies where the total length of the snapshot stream is stored [src/v2_10/Constants.py:3-4]().
- **`kKindOffset` / `kKindSize`**: Specifies the offset for the snapshot kind identifier [src/v2_10/Constants.py:5-6]().
- **`Kind`**: Enum representing the operational mode of the snapshot, such as `FULL`, `FULL_JIT`, or `FULL_AOT` [src/v2_10/Kind.py:3-10]().

Sources: [src/v2_10/Constants.py:1-8](), [src/v2_10/Kind.py:3-10]()

---

## 2. Class IDs (CIDs)

A **Class ID (CID)** is a numeric identifier assigned to every distinct class or primitive type within the Dart VM heap. Predefined CIDs represent fundamental system types (such as `OBJECT`, `SMI`, `STRING`, `ARRAY`) and establish a stable index range prior to loading user-defined classes.

```
ClassIdRouting
[ClassIdEnum] --> [ObjectCid]
[ClassIdEnum] --> [InstanceCid]
[ClassIdEnum] --> [TypedDataCid]
```
*(Sources: [src/v2_10/ClassId.py:5-174]())*

- **`ClassId`**: An enumeration mapping VM class identifiers from `ILLEGAL` (0) up to predefined system limits (`NUM_PREDEFINED`) [src/v2_10/ClassId.py:5-174]().
- **`OBJECT` (3)**: The root base class for all Dart reference objects [src/v2_10/ClassId.py:22]().
- **`INSTANCE` (42)**: The base CID for standard user-defined class instances [src/v2_10/ClassId.py:61]().
- **`SMI` (52)**: Small integers represented directly as tagged immediate values [src/v2_10/ClassId.py:71]().

Sources: [src/v2_10/ClassId.py:5-174]()

---

## 3. AOT Symbols and Blobs

**AOT (Ahead-of-Time) Symbols** are exported ELF symbols embedded within a Flutter binary (`libapp.so`). They point to four distinct memory blobs separating VM and Isolate heaps into data segments and instruction segments.

```
AotSymbolResolution
[ConstantsPy] --> [VmSnapshotData]
[ConstantsPy] --> [VmSnapshotInstructions]
[ConstantsPy] --> [IsolateSnapshotData]
[ConstantsPy] --> [IsolateSnapshotInstructions]
```
*(Sources: [src/v2_10/Constants.py:43-48]())*

- **`_kDartVmSnapshotData`**: Points to global VM-wide class structures and shared runtime constants [src/v2_10/Constants.py:44]().
- **`_kDartVmSnapshotInstructions`**: Points to shared native machine code stubs executed by the Dart VM [src/v2_10/Constants.py:45]().
- **`_kDartIsolateSnapshotData`**: Points to application-specific isolate heap objects, class definitions, and symbol tables [src/v2_10/Constants.py:46]().
- **`_kDartIsolateSnapshotInstructions`**: Points to compiled application native functions (`libapp.so` absolute code offsets) [src/v2_10/Constants.py:47]().

Sources: [src/v2_10/Constants.py:43-48]()

---

## 4. Typed Data and Memory Views

**Typed Data** refers to homogeneous arrays of primitive numeric data (e.g., `Int8`, `Float32`) optimized for performance. **Views** and **External Typed Data** allow overlaying or pointing directly to raw underlying byte buffers without copying memory.

```
TypedDataClassification
[ClassIdModule] --> [IsTypedDataBaseClass]
[ClassIdModule] --> [IsTypedDataViewClass]
[ClassIdModule] --> [IsExternalTypedDataClass]
```
*(Sources: [src/v2_10/ClassId.py:6-18](), [src/v2_10/Constants.py:17-19]())*

- **`isTypedDataBaseClass(cid)`**: Checks if a given CID falls within the contiguous range of typed data classes [src/v2_10/ClassId.py:6-7]().
- **`isTypedDataViewClass(cid)`**: Determines if a CID represents a view wrapper using remainder arithmetic against `kTypedDataCidRemainderView` [src/v2_10/ClassId.py:9-12](), [src/v2_10/Constants.py:18]().
- **`isExternalTypedDataClass(cid)`**: Identifies external memory allocations using `kTypedDataCidRemainderExternal` [src/v2_10/ClassId.py:13-15](), [src/v2_10/Constants.py:19]().

Sources: [src/v2_10/ClassId.py:6-18](), [src/v2_10/Constants.py:17-19]()

---

## 5. Object Alignment and Word Size

Heap objects within Dart snapshots adhere to strict alignment and pointer sizing rules determined by target CPU architectures (such as ARM64, ARMv7, or x64).

- **`kWordSize`**: The size of a pointer/word in bytes, set to `8` for 64-bit architectures [src/v2_10/Constants.py:12]().
- **`kObjectAlignment`**: The byte-alignment boundary requirement for heap-allocated objects, typically `16` bytes [src/v2_10/Constants.py:14]().
- **`kMaxObjectAlignment`**: The maximum supported alignment constraint for custom data structures [src/v2_10/Constants.py:10]().

Sources: [src/v2_10/Constants.py:10-15]()