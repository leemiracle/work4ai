<!-- source: DeepWiki mcp.deepwiki.com · repo iamahsanmehmood/openskp · page 4 Writing and Editing .skp Files · fetched 2026-11-16 -->

# Writing and Editing .skp Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dart/lib/src/create.dart](packages/dart/lib/src/create.dart)
- [packages/dart/test/create_test.dart](packages/dart/test/create_test.dart)
- [packages/dotnet/OpenSkp.Tests/CreateTests.cs](packages/dotnet/OpenSkp.Tests/CreateTests.cs)
- [packages/dotnet/OpenSkp/Create.cs](packages/dotnet/OpenSkp/Create.cs)
- [packages/python/src/openskp/create.py](packages/python/src/openskp/create.py)
- [packages/python/src/openskp/edit.py](packages/python/src/openskp/edit.py)
- [packages/python/tests/test_create.py](packages/python/tests/test_create.py)
- [packages/python/tests/test_edit.py](packages/python/tests/test_edit.py)
- [packages/typescript/src/create.ts](packages/typescript/src/create.ts)
- [packages/typescript/tests/create.test.ts](packages/typescript/tests/create.test.ts)

</details>



This page provides a high-level overview of OpenSKP's legacy v17 `.skp` file generation and editing capabilities. OpenSKP includes a zero-SDK, from-scratch binary writer that constructs MFC `CArchive` object streams matching SketchUp 2013–2020 file requirements, alongside a round-trip editing pipeline that loads existing files and rebuilds them programmatically [packages/python/src/openskp/create.py:1-11(), packages/python/src/openskp/edit.py:1-18()]. 

For detailed technical specifications, internal byte structures, and implementation algorithms, consult the child pages linked throughout this document.

---

## 4.1 SkpBuilder Architecture

The core generation engine centers around `SkpBuilder` and its supporting component definition builders, which manage object serialization, slot allocation, and graph references [packages/python/src/openskp/create.py:115-122()]. The writer constructs geometry by serializing vertices, edges, loops, and faces into an internal `ArchiveWriter` stream, automatically deduplicating shared vertices and edges by coordinate equality [packages/python/src/openskp/create.py:12-16()].

Persistent identifiers (`pids`), drawbase records, and class references are allocated sequentially during serialization. When object hierarchies or tag streams grow large, the architecture handles large tag escapes using 0x7FFF markers [packages/python/src/openskp/create.py:77-85()].

For comprehensive details on slot management, drawbase formatting, and geometry deduplication, see [SkpBuilder Architecture](#4.1).

```mermaid
graph TD
    UserCode["User Code API"] --> SkpBuilder["SkpBuilder (packages/python/src/openskp/create.py)"]
    SkpBuilder --> CompDef["ComponentDefinitionBuilder"]
    SkpBuilder --> ArchiveWriter["ArchiveWriter Stream"]
    ArchiveWriter --> SlotAlloc["Slot & PID Allocation"]
    SlotAlloc --> Drawbase["Drawbase & Geometry Records"]
```
Sources: [packages/python/src/openskp/create.py:1-122]()

---

## 4.2 Blank v17 Scaffold and Tail Patching

Because header structures, material managers, and style tables involve complex un-reversed MFC binary layouts, new files are initialized by embedding a minimal empty-document template (`blank_v17.skp`) [packages/python/src/openskp/create.py:77-85()]. The writer verifies this scaffold using an embedded SHA-256 hash before inserting geometry [packages/python/src/openskp/create.py:115-120()].

When new entities are added, archive slot adjustments shift internal byte offsets within the document tail. Additionally, the writer patches the default scaffold camera to a standard orthographic isometric view [packages/python/src/openskp/create.py:59-62()].

For detailed information on SHA verification, tail ref shifting tables, and camera parameter patching, see [Blank v17 Scaffold and Tail Patching](#4.2).

```mermaid
graph TD
    Scaffold["Embedded blank_v17.skp Scaffold"] --> SHA["SHA-256 Verification"]
    SHA --> InsertGeom["Geometry Insertion"]
    InsertGeom --> TailShift["Tail Reference Shifting"]
    TailShift --> CameraPatch["Camera Orientation Patching"]
    CameraPatch --> OutputFile["Final .skp Output"]
```
Sources: [packages/python/src/openskp/create.py:77-120]()

---

## 4.3 Editing Existing Files (`open_existing`)

Because legacy `.skp` files cannot be safely patched in place due to global serialization requirements, existing files are modified via a comprehensive replay pipeline [packages/python/src/openskp/edit.py:1-18()]. The `open_existing` function parses an input file using `openskp.legacy` and feeds its definitions, materials, layers, and root instances back into `SkpBuilder` [packages/python/src/openskp/edit.py:90-110()].

This process handles component dependency ordering, surfaces fidelity warnings for unmappable structures (such as colorized materials or projective UV mappings), and runs round-trip validation tests [packages/python/src/openskp/edit.py:37-76()].

For a breakdown of the replay state machine, warning lists, and fidelity scopes, see [Editing Existing Files (open_existing)](#4.3).

```mermaid
graph TD
    SourceSkp["Existing Legacy .skp File"] --> LegacyReader["openskp.legacy._walk Parser"]
    LegacyReader --> ReplayEngine["open_existing Replay Pipeline"]
    ReplayEngine --> DefOrdering["Definition Ordering & Resolution"]
    ReplayEngine --> Warnings["Fidelity Warnings Collector"]
    ReplayEngine --> Builder["SkpBuilder Re-instantiation"]
```
Sources: [packages/python/src/openskp/edit.py:1-127]()

---

## 4.4 Annotations, Images and Construction Entities

Beyond standard boundary geometry and meshes, the writing subsystem supports secondary drafting elements and spatial annotations. This includes text labels, dimension lines, section planes, construction lines, and construction points [packages/python/src/openskp/create.py:1-68()].

Image entities and textured materials are integrated into the entity serialization pipeline with explicit coordinate anchoring, allowing generated `.skp` files to include professional documentation markings and reference bitmaps without external SDK dependencies [packages/python/src/openskp/create.py:13-34()].

For specific builder methods, parameter structures, and serialization rules for annotations and construction geometry, see [Annotations, Images and Construction Entities](#4.4).

```mermaid
graph TD
    BuilderAPI["SkpBuilder / Definition Builder"] --> TextEntity["Text Annotations"]
    BuilderAPI --> DimEntity["Dimension Entities"]
    BuilderAPI --> ConstGeom["Construction Lines & Points"]
    BuilderAPI --> ImageEntity["Image & Texture Entities"]
    TextEntity & DimEntity & ConstGeom & ImageEntity --> ArchiveWriter["ArchiveWriter Stream"]
```
Sources: [packages/python/src/openskp/create.py:1-68]()

---

