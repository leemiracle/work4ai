<!-- source: DeepWiki mcp.deepwiki.com · repo iamahsanmehmood/openskp · page 3 Parsing Pipeline · fetched 2026-11-16 -->

# Parsing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/python/src/openskp/_core.py](packages/python/src/openskp/_core.py)
- [packages/python/src/openskp/legacy.py](packages/python/src/openskp/legacy.py)
- [packages/python/src/openskp/model.py](packages/python/src/openskp/model.py)
- [packages/python/tests/test_parser.py](packages/python/tests/test_parser.py)
- [packages/typescript/src/geometry.ts](packages/typescript/src/geometry.ts)
- [packages/typescript/src/index.ts](packages/typescript/src/index.ts)
- [packages/typescript/src/model.ts](packages/typescript/src/model.ts)
- [packages/typescript/src/parser.ts](packages/typescript/src/parser.ts)
- [packages/typescript/tests/lazy-definitions.test.ts](packages/typescript/tests/lazy-definitions.test.ts)
- [packages/typescript/tests/vff-construction-geometry.test.ts](packages/typescript/tests/vff-construction-geometry.test.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of the parsing pipeline in `openskp`, detailing how raw binary `.skp` buffers are dispatched, converted into intermediate representations, and materialized into structured data models. OpenSKP supports two distinct container eras transparently: modern VFF/ZIP containers (SketchUp 2021+) and legacy MFC `CArchive` streams (SketchUp 2013–2020) [packages/python/src/openskp/legacy.py:1-32, packages/typescript/src/index.ts:87-114](). 

For deep technical specifics on sub-topics, refer to the respective child pages:
- [Geometry Extraction](#3.1)
- [Data Model (SkpModel)](#3.2)
- [Scene Baking and Instancing](#3.3)
- [Performance and Memory Strategies](#3.4)

---

## 1. Dispatch and Format Detection

When a file is opened via `SkpFile.open()` or parsed from an array buffer, the entry point performs an initial magic header check (`0xFF 0xFE 0xFF 0x0E`) to validate the file stream [packages/typescript/src/index.ts:101-108](). It then inspects the container structure to route the buffer either to the modern VFF/ZIP extraction engine or to the legacy MFC archive walker.

```mermaid
graph TD
  A["SkpFile.open"] --> B["parseToRaw(buffer)"]
  B --> C{"Header Magic Valid?"}
  C -->|No| D["SkpParseError (stage: header)"]
  C -->|Yes| E{"isLegacy(data)?"}
  E -->|Yes| F["parseLegacyToRaw(data)"]
  E -->|No| G["extractSkpContents(data)"]
```
*Figure 1: Dispatch flow bridging entry points to container parsers.*

Sources: [packages/typescript/src/index.ts:87-114](), [packages/python/src/openskp/legacy.py:1-35]()

---

## 2. Raw Parsed Intermediate Representation

Modern VFF files unpack a ZIP container housing `model.dat`, `meta.dat`, and XML attribute stores (`material.xml`, `style.xml`) [packages/typescript/src/index.ts:115-135](). The binary `model.dat` structure is parsed into Type-Length-Value (TLV) tree nodes using `parseTlvRecursive()` or streamed lazily via `iterTopLevelLazy()` [packages/python/src/openskp/_core.py:79-130, packages/typescript/src/parser.ts:12-135](). 

Legacy MFC files (`legacy.py`) process a single global 1-based store map through an `_Archive` walker class, converting MFC class records and back-references into an equivalent intermediate dictionary shape [packages/python/src/openskp/legacy.py:1-177]().

```mermaid
graph TD
  sub5["Code Entity Space"]
  sub5 --> A["model.dat (VFF)"]
  sub5 --> B["MFC CArchive (Legacy)"]
  A --> C["parseTlvRecursive / iterTopLevelLazy"]
  B --> D["_Archive.read_object()"]
  C --> E["TlvNode / RawParsed Intermediate"]
  D --> E
```
*Figure 2: Intermediate parsing structures mapping binary formats to unified nodes.*

Sources: [packages/python/src/openskp/legacy.py:118-177](), [packages/python/src/openskp/_core.py:79-130](), [packages/typescript/src/parser.ts:80-135]()

---

## 3. Model Construction and Subsystem Integration

Once raw TLV trees or legacy records are decoded into intermediate buffers, geometry extractors (`GeometryBuilder`) parse vertices, directed edges, loops, and faces [packages/typescript/src/geometry.ts:50-77](). Attribute dictionaries, layers, materials, and styles are mapped into the unified `SkpModel` data structure [packages/typescript/src/model.ts:8-31]().

For details on how vertices, edges, and UV transforms are extracted, see [Geometry Extraction](#3.1). For details on definitions, layers, and materials, see [Data Model (SkpModel)](#3.2). For triangulation and transform walking, see [Scene Baking and Instancing](#3.3). For performance optimisations like lazy TLV iteration and packed vertex stores, see [Performance and Memory Strategies](#3.4).

Sources: [packages/typescript/src/geometry.ts:50-77](), [packages/typescript/src/model.ts:8-31]()

---

