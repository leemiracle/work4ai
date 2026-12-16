<!-- source: DeepWiki mcp.deepwiki.com · repo iamahsanmehmood/openskp · page 2 SketchUp File Formats · fetched 2026-11-16 -->

# SketchUp File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/BINARY_FORMAT.md](docs/BINARY_FORMAT.md)
- [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- [docs/LANGUAGE_PARITY.md](docs/LANGUAGE_PARITY.md)
- [packages/cpp/README.md](packages/cpp/README.md)
- [packages/dart/lib/src/tlv.dart](packages/dart/lib/src/tlv.dart)
- [packages/dart/test/vff_construction_geometry_test.dart](packages/dart/test/vff_construction_geometry_test.dart)
- [packages/dotnet/OpenSkp.Tests/VffConstructionGeometryTests.cs](packages/dotnet/OpenSkp.Tests/VffConstructionGeometryTests.cs)
- [packages/dotnet/OpenSkp/Tlv.cs](packages/dotnet/OpenSkp/Tlv.cs)
- [packages/python/src/openskp/parser.py](packages/python/src/openskp/parser.py)

</details>



## Purpose and Scope

OpenSKP parses, writes, and converts SketchUp (`.skp`) files across two major architectural format eras without requiring a proprietary SDK [README.md:32-34](). This page provides a high-level overview of these two binary container formats—the modern VFF ZIP/TLV format (SketchUp 2021+) and the legacy MFC `CArchive` format (SketchUp 2013–2020)—and how the codebase routes and decodes them. 

For deep technical details, tag reference tables, ZIP safety caps, and byte-level layouts, refer to the child pages:
- [Modern VFF Container and TLV Encoding](#2.1)
- [Legacy MFC CArchive Format](#2.2)

For raw format specifications, see `docs/BINARY_FORMAT.md` [docs/BINARY_FORMAT.md:1-5]() and the docstrings in the legacy modules [docs/BINARY_FORMAT.md:7-15]().

```mermaid
graph TD
    A["SKP File Input"] --> B{"Container Check"}
    B -->|"VFF Header (FF FE FF 0E)"| C["Modern VFF Container"]
    B -->|"MFC CArchive Stream"| D["Legacy MFC Container"]
    C --> E["ZIP Extraction (model.dat, meta.dat)"]
    E --> F["TLV Parser (Tlv.ParseRecursive)"]
    D --> G["Store Map & Class References (legacy)"]
    F --> H["SkpModel / Geometry Extraction"]
    G --> H

    subgraph "Code Entity Space"
    C
    D
    E
    F["Tlv.ParseRecursive (packages/dotnet/OpenSkp/Tlv.cs)"]
    G["legacy modules (packages/python/src/openskp/legacy.py)"]
    H["GeometryBuilder / SkpModel"]
    end
```
Sources: [docs/BINARY_FORMAT.md:7-19](), [packages/dotnet/OpenSkp/Tlv.cs:109-150](), [packages/python/src/openskp/parser.py:99-170]()

---

## Modern VFF Container and TLV Encoding (2021+)

SketchUp files from 2021 onward encapsulate data inside a proprietary VFF binary header followed by a standard ZIP archive [docs/BINARY_FORMAT.md:17-19](). The primary payload resides in `model.dat`, which encodes geometry, hierarchy, and scene data using Tag-Length-Value (TLV) structures [docs/BINARY_FORMAT.md:37-41](). 

The parser leverages recursive tag traversal (`Tlv.ParseRecursive` in .NET/Dart and `parse_tlv_recursive` in Python) governed by a predefined set of container tags (`CONTAINER_TAGS`) [packages/dotnet/OpenSkp/Tlv.cs:28-42](), [packages/python/src/openskp/parser.py:28-35](). To protect against malformed or hostile files, depth is restricted by safety caps such as `MaxDepth = 64` [packages/dotnet/OpenSkp/Tlv.cs:101-107]().

For detailed information on ZIP layout (`model.dat`, `meta.dat`, `material.xml`, `style.xml`), TLV record framing, tag tables, and lazy iteration, see [Modern VFF Container and TLV Encoding](#2.1).

Sources: [docs/BINARY_FORMAT.md:17-69](), [packages/dotnet/OpenSkp/Tlv.cs:10-42](), [packages/python/src/openskp/parser.py:28-35]()

---

## Legacy MFC CArchive Format (2013–2020)

Files from SketchUp 2013 through 2020 use a classic Microsoft Foundation Classes (MFC) `CArchive` object-graph stream instead of a ZIP container [docs/BINARY_FORMAT.md:7-15](). This format relies on an object store map, class references, back-references, version-specific serialization quirks (such as versions 3, 4, 5, and version 20 filler data), and annotation anchors.

OpenSKP parses both modern and legacy containers transparently behind the uniform `parse()` and `buildScene()` API [docs/BINARY_FORMAT.md:7-15](), converting legacy object streams into the identical downstream model representation (`SkpModel`).

For detailed documentation on store maps, class IDs, version quirks, and reference tracking, see [Legacy MFC CArchive Format](#2.2).

```mermaid
graph TD
    A["SkpFile.Open / open()"] --> B{"Detect Format"}
    B -->|"ZIP / VFF"| C["TlvNode Tree"]
    B -->|"MFC CArchive"| D["Legacy Store Map"]
    C --> E["GeometryBuilder / SkpModel"]
    D --> E
    E --> F["Scene Baking (buildScene)"]

    subgraph "Code Entity Space"
    A["SkpFile (SkpFile.cs / SkpFile.java / legacy.py)"]
    C["TlvNode (Tlv.cs / model.py)"]
    D["LegacyReader (legacy.py)"]
    E["SkpModel (model.py / Model.cs)"]
    F["Scene (geometry.py / SceneBuilder)"]
    end
```
Sources: [docs/BINARY_FORMAT.md:7-15](), [docs/DEVELOPER_GUIDE.md:52-87](), [packages/dotnet/OpenSkp/Tlv.cs:6-17]()

Sources: [docs/BINARY_FORMAT.md:1-15](), [docs/DEVELOPER_GUIDE.md:52-87](), [packages/dotnet/OpenSkp/Tlv.cs:6-17]()

---

