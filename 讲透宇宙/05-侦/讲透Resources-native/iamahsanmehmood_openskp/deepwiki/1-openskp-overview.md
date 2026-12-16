<!-- source: DeepWiki mcp.deepwiki.com · repo iamahsanmehmood/openskp · page 1 OpenSKP Overview · fetched 2026-11-16 -->

# OpenSKP Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/API_DESIGN.md](docs/API_DESIGN.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- [docs/LANGUAGE_PARITY.md](docs/LANGUAGE_PARITY.md)
- [examples/web-viewer/docs/index.html](examples/web-viewer/docs/index.html)
- [packages/cpp/CMakeLists.txt](packages/cpp/CMakeLists.txt)
- [packages/cpp/README.md](packages/cpp/README.md)
- [packages/dart/README.md](packages/dart/README.md)
- [packages/dart/pubspec.yaml](packages/dart/pubspec.yaml)
- [packages/dart_fragments/pubspec.yaml](packages/dart_fragments/pubspec.yaml)
- [packages/dotnet/OpenSkp.Fragments/OpenSkp.Fragments.csproj](packages/dotnet/OpenSkp.Fragments/OpenSkp.Fragments.csproj)
- [packages/dotnet/OpenSkp/OpenSkp.csproj](packages/dotnet/OpenSkp/OpenSkp.csproj)
- [packages/dotnet/OpenSkp/README.md](packages/dotnet/OpenSkp/README.md)
- [packages/python/README.md](packages/python/README.md)
- [packages/python/pyproject.toml](packages/python/pyproject.toml)
- [packages/typescript/README.md](packages/typescript/README.md)
- [packages/typescript/package-lock.json](packages/typescript/package-lock.json)
- [packages/typescript/package.json](packages/typescript/package.json)

</details>



OpenSKP is a zero-SDK, multi-language open-source toolkit for parsing, writing, and converting SketchUp (`.skp`) binary files [README.md:30-41](). Operating independently of any proprietary SketchUp installation or SDK, OpenSKP provides native support for both the modern **VFF container** (SketchUp 2021+) and the legacy **MFC `CArchive` container** (SketchUp 2013–2020) across five programming languages: Python, TypeScript, .NET, Dart, and C++ [README.md:34](). 

This page serves as the high-level parent guide to the repository structure, supported format generations, and core operational architecture. For granular implementation specifics, consult the linked child sections.

---

## Architecture and Code Entities Mapping

The following diagram bridges natural language concepts of OpenSKP's pipeline to their concrete code entities and entry points across the codebase.

```mermaid
graph TD
    File[""InputFile""-->|Opens|"SkpFile"
    subgraph "Core Parsing"
        SkpFile[""SkpFile / openskp::SkpFile""-->|.parse()|"SkpModel"
        SkpFile-->|.buildScene()|"Scene"
        SkpFile-->|.buildInstancedScene()|"InstancedScene"
    end
    subgraph "Format Handling"
        "SkpModel"-->|VFF Container|"src/vff.cpp"
        "SkpModel"-->|Legacy MFC|"src/legacy.cpp"
    end
    subgraph "Conversion Targets"
        "Scene"-->|to_glb|"src/glb.cpp"
        "Scene"-->|to_ifc|"src/ifc_export.cpp"
        "Scene"-->|to_fragments|"src/fragments_export.cpp"
    end
```
*Diagram: Natural language execution steps mapped to core OpenSKP classes and modules.*

Sources: `README.md:30-43](), [docs/DEVELOPER_GUIDE.md:52-80](), [packages/cpp/CMakeLists.txt:125-154]()`

---

## Repository Layout and Supported Formats

The codebase is organized as a monorepo containing independent, idiomatic packages per language alongside shared documentation and specifications [docs/DEVELOPER_GUIDE.md:47-50](). 

### Supported Formats Overview
* **Modern VFF Container (SketchUp 2021+)**: ZIP-based container encapsulating structured files (`model.dat`, `meta.dat`, `material.xml`, `style.xml`) with TLV (Tag-Length-Value) record framing [README.md:53]().
* **Legacy MFC `CArchive` Container (SketchUp 2013–2020)**: Classic serialized binary format utilizing class references, back-references, and a store map architecture [README.md:54]().
* **Output / Conversion Formats**: glTF/GLB, Wavefront OBJ/MTL, STL, PLY, AutoCAD DXF, IFC4 BIM, ThatOpen Fragments (`.frag`), and JSON metadata schemas [README.md:40-42]().

Sources: `README.md:30-43](), [docs/DEVELOPER_GUIDE.md:37-51]()`

---

## Child Pages

For detailed documentation on specific subsystems, refer to the child pages below:

### 1.1. Getting Started and Package Layout
Installation instructions, build commands, dependency configurations, and CLI entrypoints for Python (`pyproject.toml`), TypeScript (`package.json`), .NET (`OpenSkp.csproj`), Dart (`pubspec.yaml`), and C++ (`CMakeLists.txt`). For details, see [Getting Started and Package Layout](#1.1).
Sources: `packages/python/pyproject.toml:1-31](), [packages/typescript/package.json:1-28](), [packages/dotnet/OpenSkp/OpenSkp.csproj:1-29](), [packages/dart/pubspec.yaml:1-25](), [packages/cpp/CMakeLists.txt:1-180]()`

### 1.2. Cross-Language API Design and Parity
Analysis of the symmetric API surface across the five language ports, featuring feature parity matrices, unreleased backlogs, and release cadence practices. For details, see [Cross-Language API Design and Parity](#1.2).
Sources: `docs/LANGUAGE_PARITY.md:1-45](), [ROADMAP.md:1-35]()`

### 1.3. Examples and Web Viewer
Walkthroughs of the `examples/` directory including Python utility scripts, sample assets, and the WASM-powered interactive browser viewer. For details, see [Examples and Web Viewer](#1.3).
Sources: `README.md:1-10](), [examples/web-viewer/docs/index.html:1-55]()`

---

