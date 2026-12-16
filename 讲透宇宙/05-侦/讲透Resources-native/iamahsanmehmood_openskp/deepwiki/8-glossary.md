<!-- source: DeepWiki mcp.deepwiki.com · repo iamahsanmehmood/openskp · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/BINARY_FORMAT.md](docs/BINARY_FORMAT.md)
- [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- [docs/LANGUAGE_PARITY.md](docs/LANGUAGE_PARITY.md)
- [packages/cpp/README.md](packages/cpp/README.md)
- [packages/cpp/tests/CMakeLists.txt](packages/cpp/tests/CMakeLists.txt)
- [packages/dart/lib/src/legacy.dart](packages/dart/lib/src/legacy.dart)
- [packages/dart/lib/src/tlv.dart](packages/dart/lib/src/tlv.dart)
- [packages/dart/test/vff_construction_geometry_test.dart](packages/dart/test/vff_construction_geometry_test.dart)
- [packages/dotnet/OpenSkp.Tests/VffConstructionGeometryTests.cs](packages/dotnet/OpenSkp.Tests/VffConstructionGeometryTests.cs)
- [packages/dotnet/OpenSkp/Legacy.cs](packages/dotnet/OpenSkp/Legacy.cs)
- [packages/dotnet/OpenSkp/Tlv.cs](packages/dotnet/OpenSkp/Tlv.cs)
- [packages/python/src/openskp/create.py](packages/python/src/openskp/create.py)
- [packages/python/src/openskp/edit.py](packages/python/src/openskp/edit.py)
- [packages/python/src/openskp/parser.py](packages/python/src/openskp/parser.py)
- [packages/python/tests/test_create.py](packages/python/tests/test_create.py)
- [packages/python/tests/test_edit.py](packages/python/tests/test_edit.py)
- [packages/typescript/src/legacy.ts](packages/typescript/src/legacy.ts)

</details>



### Purpose and Scope
This wiki page provides formal technical definitions for OpenSKP and SketchUp-specific binary formats, data structures, and architectural terms. Each entry includes implementation details, data flow roles, and exact code pointers across the multi-language codebase.

---

## Terminology Reference

### VFF (Virtual File Format)
The modern container format introduced in SketchUp 2021+. A VFF file consists of a proprietary binary header followed by an embedded ZIP archive containing `model.dat`, material definitions, and thumbnails [docs/BINARY_FORMAT.md:17-44]().
* **Code Pointers:** `packages/python/src/openskp/parser.py`, `packages/typescript/src/index.ts`, `packages/cpp/src/vff.cpp`.
* Sources: [docs/BINARY_FORMAT.md:1-44](), [README.md:30-35]()

### TLV (Tag-Length-Value)
The binary serialization protocol used inside `model.dat` for modern VFF files. Each record consists of a 2-byte little-endian tag, a 4-byte `uint32` length, and a payload of length bytes or nested child elements [docs/BINARY_FORMAT.md:45-58]().
* **Code Pointers:** `packages/python/src/openskp/parser.py`, `packages/dotnet/OpenSkp/Tlv.cs`, `packages/dart/lib/src/tlv.dart`.
* Sources: [docs/BINARY_FORMAT.md:45-58]()

### MFC CArchive
The classic object-stream serialization format used by SketchUp 2013–2020 files. Unlike VFF ZIP archives, legacy files store an uncompressed MFC object graph with a global 1-based store map [packages/typescript/src/legacy.ts:1-9]().
* **Code Pointers:** `packages/python/src/openskp/legacy.py`, `packages/typescript/src/legacy.ts`, `packages/dotnet/OpenSkp/Legacy.cs`.
* Sources: [packages/typescript/src/legacy.ts:1-9](), [packages/dotnet/OpenSkp/Legacy.cs:1-21]()

### Store Map
The global allocation table maintained during MFC `CArchive` deserialization that tracks every instantiated object and class definition by a sequential 1-based index (slot) [packages/typescript/src/legacy.ts:1-9]().
* **Code Pointers:** `packages/python/src/openskp/legacy.py`, `packages/dotnet/OpenSkp/Legacy.cs`.
* Sources: [packages/typescript/src/legacy.ts:1-9](), [packages/dotnet/OpenSkp/Legacy.cs:1-21]()

### Slot
An integer index within the store map or builder registry representing an object reference or class definition slot in legacy streams [packages/dotnet/OpenSkp/Legacy.cs:75-88]().
* **Code Pointers:** `packages/python/src/openskp/create.py`, `packages/dotnet/OpenSkp/Legacy.cs`.
* Sources: [packages/dotnet/OpenSkp/Legacy.cs:75-88]()

### Back-ref
An MFC object reference pointing back to an already-serialized or deserialized object stored at a specific store map slot.
* **Code Pointers:** `packages/python/src/openskp/legacy.py`, `packages/typescript/src/legacy.ts`.
* Sources: [packages/typescript/src/legacy.ts:1-9]()

### Class-ref
An MFC header sequence identifying the object type being instantiated, encoded either as a short 16-bit word (`0x8000 | slot`) or via an overflow escape [packages/dotnet/OpenSkp/Legacy.cs:75-88]().
* **Code Pointers:** `packages/python/src/openskp/legacy.py`, `packages/dotnet/OpenSkp/Legacy.cs:75-88]().
* Sources: [packages/dotnet/OpenSkp/Legacy.cs:75-88]()

### Big-tag Escape
An MFC protocol extension required when class slots exceed `0x7FFF`, encoded as the 16-bit marker `0x7FFF` followed by a 32-bit integer (`0x80000000 | slot`) [packages/dotnet/OpenSkp/Legacy.cs:75-88]().
* **Code Pointers:** `packages/python/src/openskp/legacy.py`, `packages/dotnet/OpenSkp/Legacy.cs:75-88]().
* Sources: [packages/dotnet/OpenSkp/Legacy.cs:75-88]()

### Drawbase
The legacy wrapper structure encapsulating entity rendering attributes, display flags, and layer assignments for edges, faces, and construction geometry [docs/BINARY_FORMAT.md:85-95]().
* **Code Pointers:** `packages/python/src/openskp/create.py`, `packages/python/src/openskp/legacy.py`.
* Sources: [docs/BINARY_FORMAT.md:85-95]()

### Scaffold
The minimal empty-document binary template (`blank_v17.skp`) bundled with the package and used by the legacy writer to supply fixed header and material manager boilerplate [packages/python/src/openskp/create.py:77-101]().
* **Code Pointers:** `packages/python/src/openskp/create.py`, `packages/dotnet/OpenSkp/Create.cs`.
* Sources: [packages/python/src/openskp/create.py:77-101]()

### Pid
Persistent identifier (`entity_id`) assigned to model entities to track identity across serializations [docs/BINARY_FORMAT.md:155-159]().
* **Code Pointers:** `packages/python/src/openskp/parser.py`, `docs/BINARY_FORMAT.md:155-159]().
* Sources: [docs/BINARY_FORMAT.md:155-159]()

### Coedge
A directed reference to an edge within a face loop, storing an orientation flag (`0` for along the edge, `1` for against it) [docs/BINARY_FORMAT.md:117-129]().
* **Code Pointers:** `packages/python/src/openskp/parser.py`, `docs/BINARY_FORMAT.md:117-129]().
* Sources: [docs/BINARY_FORMAT.md:117-129]()

### Loop
A closed sequence of coedges defining the outer boundary or an inner hole of a face [docs/BINARY_FORMAT.md:117-129]().
* **Code Pointers:** `packages/python/src/openskp/parser.py`, `docs/BINARY_FORMAT.md:117-129]().
* Sources: [docs/BINARY_FORMAT.md:117-129]()

### ArcCurve
Geometric data representing true editable circular arcs or circles (`CArcCurve`), distinct from independent linear edge approximations.
* **Code Pointers:** `packages/python/src/openskp/create.py`, `packages/cpp/tests/arc_curves_test.cpp`.
* Sources: [packages/python/src/openskp/create.py:43-50]()

### Definition
A component definition template containing a set of geometry (vertices, edges, faces) that can be instantiated multiple times [docs/BINARY_FORMAT.md:133-143]().
* **Code Pointers:** `packages/python/src/openskp/parser.py`, `docs/BINARY_FORMAT.md:133-143]().
* Sources: [docs/BINARY_FORMAT.md:133-143]()

### Instance
A placed occurrence of a component definition within a parent context or root model, carrying a 3x4 affine transformation matrix [docs/BINARY_FORMAT.md:133-143]().
* **Code Pointers:** `packages/python/src/openskp/parser.py`, `docs/BINARY_FORMAT.md:133-143]().
* Sources: [docs/BINARY_FORMAT.md:133-143]()

### Root Definition
The top-level container holding loose geometry and top-level entity placements not wrapped inside a named component definition [docs/BINARY_FORMAT.md:144-154]().
* **Code Pointers:** `packages/python/src/openskp/parser.py`, `docs/BINARY_FORMAT.md:144-154]().
* Sources: [docs/BINARY_FORMAT.md:144-154]()

### Scene Baking
The opt-in process (`buildScene()`) that traverses the component hierarchy, resolves instance transforms to world space, and triangulates faces into renderable mesh primitives [docs/DEVELOPER_GUIDE.md:52-80]().
* **Code Pointers:** `packages/python/src/openskp/scene.py`, `docs/DEVELOPER_GUIDE.md:52-80]().
* Sources: [docs/DEVELOPER_GUIDE.md:52-80]()

### Instanced Scene
A scene structure (`buildInstancedScene()`) that preserves hierarchical instancing relationships, triangulating definitions once and storing node transforms separately to reduce memory duplication [docs/DEVELOPER_GUIDE.md:117-132]().
* **Code Pointers:** `packages/python/src/openskp/scene.py`, `docs/DEVELOPER_GUIDE.md:117-132]().
* Sources: [docs/DEVELOPER_GUIDE.md:117-132]()

### Earcut
An ear clipping triangulation algorithm used across ports (and `earcut` bindings in TypeScript, .NET, Dart, C++) to decompose arbitrary polygons with holes into valid triangles [docs/DEVELOPER_GUIDE.md:70-75]().
* **Code Pointers:** `packages/typescript/src/geometry.ts`, `docs/DEVELOPER_GUIDE.md:70-75]().
* Sources: [docs/DEVELOPER_GUIDE.md:70-75]()

### V20 Filler
An undocumented empty-string record and zero-padding bytes inserted by SketchUp 2020 before certain counts in legacy archives, handled via lookahead byte correction [packages/typescript/src/legacy.ts:31-116]().
* **Code Pointers:** `packages/typescript/src/legacy.ts`, `packages/dotnet/OpenSkp/Legacy.cs`.
* Sources: [packages/typescript/src/legacy.ts:31-116]()

### Burns
Internal parser heuristics and state flags handling format quirks across legacy schema versions (v3 through v2019) [ROADMAP.md:78-101]().
* **Code Pointers:** `packages/python/src/openskp/legacy.py`.
* Sources: [ROADMAP.md:78-101]()

### Attribute Dictionary
A named container of custom key-value metadata attached to model entities, supporting multiple primitive types and nested lists [docs/LANGUAGE_PARITY.md:61-66]().
* **Code Pointers:** `packages/python/src/openskp/parser.py`, `packages/python/src/openskp/create.py`.
* Sources: [docs/LANGUAGE_PARITY.md:61-66]()

### Dynamic Components
Parametric components utilizing specialized attribute dictionaries to store formulas, user selections, and behavior attributes [README.md:50-60]().
* **Code Pointers:** `packages/python/src/openskp/parser.py`.
* Sources: [README.md:50-60]()

### GlbPrimitive
A discrete mesh primitive structure within a glTF/GLB export, bundling vertex attributes, indices, and material bindings [docs/LANGUAGE_PARITY.md:95-97]().
* **Code Pointers:** `packages/python/src/openskp/export/glb.py`, `packages/cpp/tests/glb_test.cpp`.
* Sources: [docs/LANGUAGE_PARITY.md:95-97]()

### ChunkedBuffer
An optimized contiguous byte buffer manager used in performance-critical export and parsing pipelines to minimize memory allocations.
* **Code Pointers:** `packages/dotnet/OpenSkp/ChunkedBuffer.cs`.
* Sources: [README.md:15-18]()

### Fragments
ThatOpen's FlatBuffers-based BIM container format (`.frag`) supported for direct export and import without intermediate IFC steps [README.md:40-43]().
* **Code Pointers:** `packages/python/src/openskp/export/fragments.py`, `packages/cpp/src/fragments.cpp`.
* Sources: [README.md:40-43]()

### Meta Units
Model unit metadata scaling factors and unit type definitions used during export conversions to normalize measurements [packages/cpp/tests/meta_units_test.cpp:1-41]().
* **Code Pointers:** `packages/cpp/tests/meta_units_test.cpp`.
* Sources: [packages/cpp/tests/meta_units_test.cpp:1-41]()

---

## Architecture Mappings

### Diagram: Legacy MFC Container Entities to Code Modules
The following diagram maps high-level legacy parsing concepts to their corresponding code entities and functions in the implementation.

```mermaid
graph TD
    A["Legacy_MFC_Container"] --> B["Archive_Reader_legacy.py"]
    B --> C["Store_Map_Slots"]
    B --> D["Class_Ref_Parsing"]
    D --> E["Big_Tag_Escape_Handling"]
    C --> F["Drawbase_Extraction"]
    F --> G["Entity_Instantiation"]
    
    subgraph "Code Entity Space"
        B --> H["legacy._walk()"]
        C --> I["legacy.Archive"]
        D --> J["legacy.Archive.read_object()"]
        E --> K["LegacyBytes.IsClassRef()"]
        F --> L["legacy.parse_drawbase()"]
    end
```
Sources: [packages/typescript/src/legacy.ts:1-150](), [packages/dotnet/OpenSkp/Legacy.cs:75-105]()

### Diagram: Modern VFF/TLV Parsing to Scene Baking
The following diagram maps modern file containers and scene transformations to parser and scene code structures.

```mermaid
graph TD
    A["VFF_Container_ZIP"] --> B["model.dat_TLV_Stream"]
    B --> C["Parser_Core_parser.py"]
    C --> D["SkpModel_Definitions_and_Instances"]
    D --> E["Scene_Baking_buildScene()"]
    E --> F["Earcut_Triangulation"]
    F --> G["GlbPrimitive_Output"]

    subgraph "Code Entity Space"
        B --> H["Tlv.read_element()"]
        C --> I["parser.full_parse()"]
        D --> J["model.SkpModel"]
        E --> K["scene.build_scene()"]
        F --> L["geometry.earcut()"]
        G --> M["export.to_glb()"]
    end
```
Sources: [docs/BINARY_FORMAT.md:17-159](), [docs/DEVELOPER_GUIDE.md:52-80]()