# Page: OpenSKP Overview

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

# Page: Getting Started and Package Layout

# Getting Started and Package Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cpp/CMakeLists.txt](packages/cpp/CMakeLists.txt)
- [packages/dart/pubspec.yaml](packages/dart/pubspec.yaml)
- [packages/dart_fragments/pubspec.yaml](packages/dart_fragments/pubspec.yaml)
- [packages/dotnet/OpenSkp.Fragments/OpenSkp.Fragments.csproj](packages/dotnet/OpenSkp.Fragments/OpenSkp.Fragments.csproj)
- [packages/dotnet/OpenSkp/OpenSkp.csproj](packages/dotnet/OpenSkp/OpenSkp.csproj)
- [packages/python/pyproject.toml](packages/python/pyproject.toml)
- [packages/python/src/openskp/__init__.py](packages/python/src/openskp/__init__.py)
- [packages/python/tests/fixtures/arcs_2017.skp](packages/python/tests/fixtures/arcs_2017.skp)
- [packages/python/tests/fixtures/arcs_2020.skp](packages/python/tests/fixtures/arcs_2020.skp)
- [packages/python/tests/fixtures/arcs_2021.skp](packages/python/tests/fixtures/arcs_2021.skp)
- [packages/python/tests/test_arc_curves.py](packages/python/tests/test_arc_curves.py)
- [packages/python/tests/test_edge_surfacing.py](packages/python/tests/test_edge_surfacing.py)
- [packages/typescript/package-lock.json](packages/typescript/package-lock.json)
- [packages/typescript/package.json](packages/typescript/package.json)

</details>



This page details the installation, build configuration, dependency structures, and CLI entrypoints for each language package supported by OpenSKP. OpenSKP is engineered as a multi-language, zero-SDK parsing, writing, and conversion engine for SketchUp (`.skp`) binary files. The architecture maintains parity across Python, TypeScript, C++/WebAssembly, .NET, and Dart, with each runtime tailoring its build configuration to native package managers.

---

## 1. Python Package Layout and Build Configuration

The Python reference implementation is organized under `packages/python/` and managed using standard setuptools metadata defined in `pyproject.toml` [packages/python/pyproject.toml:1-79](). The package exposes core parsing interfaces, spatial data structures, and CLI entrypoints through `src/openskp/__init__.py` [packages/python/src/openskp/__init__.py:1-90]().

### Dependencies and Optional Extras
The Python package declares core mathematical and parsing dependencies alongside optional feature sets (`textures` and `fragments`) to keep baseline memory footprints minimal:
* **Core Dependencies**: `numpy>=2.2.6`, `trimesh>=3.0`, `shapely>=1.8`, `defusedxml>=0.7.1`, and `mapbox_earcut>=1.0` [packages/python/pyproject.toml:24-30]().
* **Optional Extras**: 
  * `textures`: Requires `pillow>=12.3.0` for image decoding [packages/python/pyproject.toml:49-51]().
  * `fragments`: Requires `flatbuffers>=24.0` for ThatOpen Fragments export [packages/python/pyproject.toml:52-54]().
  * `dev`: Installs testing infrastructure (`pytest>=7.0`, `pytest-cov>=7.1.0`) along with texture and fragment requirements [packages/python/pyproject.toml:33-48]().

### CLI and Package Entrypoints
The package defines a console script entrypoint `openskp` mapped to `openskp.__init__:main` [packages/python/pyproject.toml:63-64](). The `main()` function in `src/openskp/__init__.py` handles file paths passed via `sys.argv`, instantiating `SkpFile` to parse model headers, definition counts, layers, and materials [packages/python/src/openskp/__init__.py:70-90]().

```mermaid
graph TD
    sub5["User CLI Execution"]
    sub5 -->|Calls| entry["openskp = openskp.__init__:main"]
    entry -->|Reads| argv["sys.argv[1] filepath"]
    argv -->|Opens via| skpFile["SkpFile.open()"]
    skpFile -->|Parses via| model["SkpFile.parse() -> SkpModel"]
    model -->|Inspects| stats["model.definitions, layers, materials"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [packages/python/pyproject.toml:1-79](), [packages/python/src/openskp/__init__.py:1-90]()*

---

## 2. TypeScript Package Layout and Build Configuration

The TypeScript package (`packages/typescript/`) provides browser and Node.js runtime support (`node >= 22.12.0`) [packages/typescript/package.json:4, 60-62](). It uses `tsup` to bundle commonjs (`dist/index.js`), ES modules (`dist/index.mjs`), and type declarations (`dist/index.d.ts`) [packages/typescript/package.json:5-7, 19]().

### Build and Test Scripts
Defined scripts in `package.json` govern build, typechecking, linting, and performance benchmarking [packages/typescript/package.json:18-28]():
* `build`: Executes `tsup src/index.ts --format cjs,esm --dts` [packages/typescript/package.json:19]().
* `postbuild`: Invokes `node copy-dist.js` to finalize asset layout [packages/typescript/package.json:20-21]().
* `test`: Executes unit test suites via `vitest run` [packages/typescript/package.json:22]().
* `bench:instanced` & `bench:vertex-store`: Runs memory and performance profiling scripts via `vite-node` [packages/typescript/package.json:23-25]().

### Runtime Dependencies
* **Core Dependencies**: `earcut` (`^3.1.0`), `fflate` (`^0.8.0`), and `flatbuffers` (`^25.9.23`) [packages/typescript/package.json:63-67]().
* **Development Dependencies**: `@thatopen/fragments` (`^3.4.7`), `three` (`^0.187.0`), `web-ifc` (`^0.0.78`), `vitest`, and `typescript` [packages/typescript/package.json:68-79]().

```mermaid
graph TD
    tsSrc["packages/typescript/src/index.ts"] -->|Processed by| tsup["tsup Bundler"]
    tsup -->|Generates CJS| cjs["dist/index.js"]
    tsup -->|Generates ESM| esm["dist/index.mjs"]
    tsup -->|Generates Types| dts["dist/index.d.ts"]
    post["copy-dist.js"] -->|Finalizes| distDir["dist/"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [packages/typescript/package.json:1-84]()*

---

## 3. C++ Library and WebAssembly Build Configuration

Managed via CMake (`packages/cpp/CMakeLists.txt`), the C++ core library targets C++17 and provides a native integration path as well as a WebAssembly compilation target [packages/cpp/CMakeLists.txt:1-241]().

### CMake Targets and FetchContent Dependencies
The build configuration uses `FetchContent` to download and integrate external libraries:
* `miniz`: Handles ZIP decompression for modern VFF container formats [packages/cpp/CMakeLists.txt:73-83]().
* `tinygltf`: Facilitates GLTF/GLB export routines [packages/cpp/CMakeLists.txt:93-103]().
* `flatbuffers`: Provides header-only runtime support for reading and writing ThatOpen Fragments (`.frag`) schemas (`include/openskp/_fragments_fb/index.fbs`) [packages/cpp/CMakeLists.txt:105-120]().

The core static/shared library target `OpenSkp` compiles modules ranging from `src/core.cpp` and `src/parser.cpp` to geometry extractors and exporters [packages/cpp/CMakeLists.txt:124-164]().

### WebAssembly Target (`openskp_wasm`)
When `OPENSKP_BUILD_WASM` is enabled with the Emscripten toolchain (`emcmake cmake`), CMake compiles an executable target `openskp_wasm` (`src/wasm_api.cpp`) [packages/cpp/CMakeLists.txt:29, 211-217](). It applies link options such as `--bind`, `-sWASM=1`, `-sALLOW_MEMORY_GROWTH=1`, and exception handling flags to expose bindings across the boundary [packages/cpp/CMakeLists.txt:235-241]().

```mermaid
graph TD
    cmake["packages/cpp/CMakeLists.txt"] -->|Declares FetchContent| miniz["miniz (ZIP)"]
    cmake -->|Declares FetchContent| tinygltf["tinygltf (GLB/GLTF)"]
    cmake -->|Declares FetchContent| fb["flatbuffers (Fragments)"]
    cmake -->|Builds Library| lib["OpenSkp Target (Static/Shared)"]
    cmake -->|Conditional Emscripten| wasmExec["openskp_wasm (src/wasm_api.cpp)"]
    wasmExec -->|Links| lib

    classDef default stroke:#000,fill:#fff;
```
*Sources: [packages/cpp/CMakeLists.txt:1-241]()*

---

## 4. .NET and Dart Package Ecosystems

The remaining language bindings maintain parity through specialized project files that embed necessary scaffolds and split optional BIM capabilities.

### .NET Assemblies
* **`OpenSkp.csproj`**: Targets `netstandard2.0` with C# 10.0 [packages/dotnet/OpenSkp/OpenSkp.csproj:1-16](). It embeds the binary v17 template scaffold (`_scaffold\blank_v17.skp`) as an embedded resource (`OpenSkp._scaffold.blank_v17.skp`) used by `Create.cs` to instantiate new files [packages/dotnet/OpenSkp/OpenSkp.csproj:23-28]().
* **`OpenSkp.Fragments.csproj`**: An opt-in assembly depending on `Google.FlatBuffers` and `OpenSkp`, mirroring Python's `fragments` extra for ThatOpen Fragments export [packages/dotnet/OpenSkp.Fragments/OpenSkp.Fragments.csproj:1-29]().

### Dart Packages
* **`packages/dart/pubspec.yaml`**: Pure Dart package (`openskp`) depending on `archive`, `crypto`, `meta`, and `xml` [packages/dart/pubspec.yaml:1-25]().
* **`packages/dart_fragments/pubspec.yaml`**: Experimental opt-in package (`openskp_fragments`) that takes the `flat_buffers` dependency and references the core Dart package via a local path [packages/dart_fragments/pubspec.yaml:1-34]().

```mermaid
graph TD
    subgraph NaturalLanguage["Ecosystem Architecture"]
        pythonPkg["Python Package (pyproject.toml)"]
        tsPkg["TypeScript Package (package.json)"]
        cppPkg["C++ / WASM (CMakeLists.txt)"]
        dotnetPkg[".NET Assembly (OpenSkp.csproj)"]
        dartPkg["Dart Package (pubspec.yaml)"]
    end

    subgraph CodeSpace["Code Entities & Entrypoints"]
        pythonPkg -->|Executes| pyMain["openskp.__init__:main"]
        tsPkg -->|Bundles via| tsup["tsup packages/typescript/src/index.ts"]
        cppPkg -->|Compiles| wasmApi["src/wasm_api.cpp"]
        dotnetPkg -->|Embeds Scaffold| scaffold["_scaffold/blank_v17.skp"]
        dartPkg -->|Parses via| dartArchive["archive & xml packages"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: [packages/python/pyproject.toml:1-79](), [packages/python/src/openskp/__init__.py:1-90](), [packages/typescript/package.json:1-84](), [packages/cpp/CMakeLists.txt:1-241](), [packages/dotnet/OpenSkp/OpenSkp.csproj:1-29](), [packages/dart/pubspec.yaml:1-25]()*

---

# Page: Cross-Language API Design and Parity

# Cross-Language API Design and Parity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/API_DESIGN.md](docs/API_DESIGN.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- [docs/LANGUAGE_PARITY.md](docs/LANGUAGE_PARITY.md)
- [examples/web-viewer/docs/index.html](examples/web-viewer/docs/index.html)
- [packages/cpp/README.md](packages/cpp/README.md)
- [packages/dart/CHANGELOG.md](packages/dart/CHANGELOG.md)
- [packages/dart/README.md](packages/dart/README.md)
- [packages/dotnet/OpenSkp/README.md](packages/dotnet/OpenSkp/README.md)
- [packages/python/README.md](packages/python/README.md)
- [packages/python/src/openskp/_core.py](packages/python/src/openskp/_core.py)
- [packages/python/src/openskp/legacy.py](packages/python/src/openskp/legacy.py)
- [packages/python/src/openskp/model.py](packages/python/src/openskp/model.py)
- [packages/python/tests/test_parser.py](packages/python/tests/test_parser.py)
- [packages/typescript/README.md](packages/typescript/README.md)

</details>



## Purpose and Scope

This page details the multi-language architecture of OpenSKP, establishing a symmetric API surface across Python, TypeScript, .NET, Dart, and C++. OpenSKP is built as five independent, idiomatic native ports rather than language bindings over a shared core. This section covers design philosophy, the two-tier parsing entry points (`parse()` vs. `buildScene()`), feature parity tracking across runtimes, and the release, roadmap, and changelog practices that maintain consistency.

Sources: `docs/LANGUAGE_PARITY.md:1-50` [docs/LANGUAGE_PARITY.md:1-50](), `docs/DEVELOPER_GUIDE.md:37-51` [docs/DEVELOPER_GUIDE.md:37-51]()

---

## Two-Tier API Design and Data Flow

To balance memory efficiency and feature richness across all five language runtimes, OpenSKP enforces a strict two-tier design pattern. The API separates raw binary extraction (`parse()`) from scene-graph resolution and triangulation (`buildScene()` / `buildInstancedScene()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["OpenSKPFileOpen"] --> B["RawMetadataAndGeometryParsing"]
        B --> C["OptInSceneGraphBaking"]
    end
    subgraph "CodeEntitySpace"
        D["SkpFile::open"] --> E["SkpFile::parse"]
        D --> F["SkpFile::build_scene"]
        E --> G["SkpModel"]
        F --> H["Scene"]
        H --> I["glTF/GLB Export"]
    end
    A --> D
    B --> E
    C --> F
```
*Figure 1: Bridging natural language entry points to runtime code entities.*

Sources: `docs/DEVELOPER_GUIDE.md:52-132` [docs/DEVELOPER_GUIDE.md:52-132](), `packages/python/src/openskp/model.py:1-17` [packages/python/src/openskp/model.py:1-17]()

---

## Cross-Language Parity Matrix

The following matrix documents feature availability across the five language ports. While all ports achieve parity for standard parsing, geometry extraction, scene building, and writing, certain advanced features (such as direct Fragments export, legacy scene parsing, or deep VFF attribute dictionaries) may roll out to Python first before landing in downstream ports.

| Feature Category | Feature Name | Python | TypeScript | .NET | Dart | C++ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Parsing** | Modern VFF Container (2021+) | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Parsing** | Legacy MFC `CArchive` (2013–2020) | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Geometry** | Vertices, Edges, Faces, UVs | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Hierarchy** | Nested Component Definitions | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Metadata** | Layers/Tags (Color + Visibility) | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Metadata** | Materials & Textures | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Scene** | Triangulated Scene Baking (`buildScene()`) | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Scene** | Instancing-Preserving Scene (`buildInstancedScene()`) | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Writing** | Legacy File Creator (`create()`) | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Writing** | Existing File Editor (`open_existing()`) | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Export** | glTF / GLB / OBJ / STL / PLY / DXF / IFC4 | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Export** | Fragments (`.frag`) Export | ✅ | ✅ | ✅ | ✅ | ✅ |

Sources: `docs/LANGUAGE_PARITY.md:45-101` [docs/LANGUAGE_PARITY.md:45-101](), `ROADMAP.md:15-31` [ROADMAP.md:15-31]()

---

## Language Port Layouts and Runtimes

Each language implementation mirrors a consistent modular layout while adhering to platform idioms.

```mermaid
graph TD
    subgraph "LanguageRuntimes"
        PY["packages/python/src/openskp"]
        TS["packages/typescript/src"]
        NET["packages/dotnet/OpenSkp"]
        DART["packages/dart/lib"]
        CPP["packages/cpp/src"]
    end
    subgraph "CoreModules"
        M1["ModelClasses"]
        M2["TlvParserEngine"]
        M3["LegacyArchiveParser"]
        M4["SceneBuilderAndTriangulator"]
        M5["ExportersAndWriters"]
    end
    PY --> M1 & M2 & M3 & M4 & M5
    TS --> M1 & M2 & M3 & M4 & M5
    NET --> M1 & M2 & M3 & M4 & M5
    DART --> M1 & M2 & M3 & M4 & M5
    CPP --> M1 & M2 & M3 & M4 & M5
```
*Figure 2: Architecture of language packages mapping to shared core parsing subsystems.*

Sources: `README.md:30-43` [README.md:30-43](), `docs/LANGUAGE_PARITY.md:1-13` [docs/LANGUAGE_PARITY.md:1-13]()

---

## Roadmap and Changelog Practices

OpenSKP adheres to strict Semantic Versioning (`SemVer`) and maintains an active changelog following the [Keep a Changelog](https://keepachangelog.com/) standard. 

- **Independent Releases**: Each language package manages its own release tags and registry publications (PyPI, npm, NuGet, pub.dev, GitHub Releases for C++), coordinated around milestone feature sweeps.
- **Backlog Tracking**: Cross-language porting tasks and gaps are tracked via centralized GitHub issues (e.g., `#285`) and maintained in `ROADMAP.md`.
- **Change Discipline**: All parser adjustments, security enhancements (such as TLV nesting depth caps and XML defusing), and writer fixes are documented in `CHANGELOG.md` prior to tagging.

Sources: `CHANGELOG.md:1-91` [CHANGELOG.md:1-91](), `ROADMAP.md:1-112` [ROADMAP.md:1-112]()

---

# Page: Examples and Web Viewer

# Examples and Web Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [assets/logo.png](assets/logo.png)
- [assets/logo2.png](assets/logo2.png)
- [assets/users/modlumi-dark.svg](assets/users/modlumi-dark.svg)
- [assets/users/modlumi-light.svg](assets/users/modlumi-light.svg)
- [assets/users/rayscaper-dark.svg](assets/users/rayscaper-dark.svg)
- [assets/users/rayscaper-light.svg](assets/users/rayscaper-light.svg)
- [docs/AI_MODELING.md](docs/AI_MODELING.md)
- [examples/python/lathe_and_extrude.py](examples/python/lathe_and_extrude.py)
- [examples/web-viewer/assets/favicon.png](examples/web-viewer/assets/favicon.png)
- [examples/web-viewer/assets/logo-white.png](examples/web-viewer/assets/logo-white.png)
- [examples/web-viewer/assets/logo.png](examples/web-viewer/assets/logo.png)
- [examples/web-viewer/index.html](examples/web-viewer/index.html)
- [examples/web-viewer/samples/chair_and_table.skp](examples/web-viewer/samples/chair_and_table.skp)
- [examples/web-viewer/serve.py](examples/web-viewer/serve.py)
- [examples/web-viewer/style.css](examples/web-viewer/style.css)
- [examples/web-viewer/viewer.js](examples/web-viewer/viewer.js)
- [packages/cpp/build-wasm.bat](packages/cpp/build-wasm.bat)
- [packages/cpp/build-wasm.sh](packages/cpp/build-wasm.sh)
- [packages/cpp/src/wasm_api.cpp](packages/cpp/src/wasm_api.cpp)
- [packages/python/tests/fixtures/capilla_quiroz_v17.skp](packages/python/tests/fixtures/capilla_quiroz_v17.skp)

</details>



The `examples/` directory contains sample scripts, a WebAssembly-powered web viewer application, sample 3D models, and design assets demonstrating zero-SDK interaction with SketchUp `.skp` files across Python and browser environments `[examples/web-viewer/index.html:1-21](), [examples/python/lathe_and_extrude.py:1-34]()`.

---

## 1. Python Scripting and AI Generation Helpers (`lathe_and_extrude.py`)

The python scripts under `examples/python/` showcase programmatic creation of complex geometry using the raw `openskp.create()` API without relying on domain-specific object libraries `[examples/python/lathe_and_extrude.py:1-34]()`. Specifically, `lathe_and_extrude.py` provides pure geometric helper functions `revolve()` and `extrude()` that compute vertex grids and invoke `add_face()` `[examples/python/lathe_and_extrude.py:43-109]()`.

- `revolve(target, profile, segments=32, scallop=None, closed=False, material=None)`: Constructs a solid of revolution around the Z axis from a 2D `(radius, z)` profile list (measured in meters, converted internally to inches) `[examples/python/lathe_and_extrude.py:40-96]()`.
- `extrude(target, outline, z0, z1, material=None)`: Sweeps a 2D `(x, y)` polygon outline vertically between height `z0` and `z1` `[examples/python/lathe_and_extrude.py:98-109]()`.

These utilities bridge natural-language code generation agents (such as Claude or custom LLMs) with concrete mesh generation primitives `[docs/AI_MODELING.md:1-70]()`.

```mermaid
graph TD
    NLRequest["Natural Language Prompt / AI Model Request"] --> PythonScript["examples/python/lathe_and_extrude.py"]
    PythonScript --> RevolveFn["revolve() function"]
    PythonScript --> ExtrudeFn["extrude() function"]
    RevolveFn --> AddFaceCall["openskp.SkpBuilder.add_face()"]
    ExtrudeFn --> AddFaceCall
    AddFaceCall --> CoreWriter["openskp C++/Python Writer Core"]
    CoreWriter --> OutputSkp["fountain.skp / Generated Model"]
```

Sources: `[examples/python/lathe_and_extrude.py:1-150](), [docs/AI_MODELING.md:1-131]()`

---

## 2. WASM-Powered Web Viewer Architecture

The `examples/web-viewer/` directory hosts a client-side 3D viewer built with Three.js and an Emscripten-compiled WebAssembly module (`openskp.js` / `openskp.wasm`) `[examples/web-viewer/index.html:11-21](), [examples/web-viewer/viewer.js:1-65]()`.

The viewer executes parsing through two distinct pipelines depending on file size and browser heap constraints:
1. **Standard JS Path (`parseSkp`)**: Loads full `SkpModel` metadata, attribute dictionaries, and layer hierarchies `[examples/web-viewer/viewer.js:52-59]()`.
2. **WASM Fast-Preview Path (`loadWasmModule`)**: Invokes native C++ routines compiled to WebAssembly via Emscripten bindings (`parseSkpToFragments`, `parseSkpToGLB`) `[packages/cpp/src/wasm_api.cpp:23-162]()`.

```mermaid
graph TD
    UserUpload["User Uploads .skp File"] --> JSHandler["examples/web-viewer/viewer.js Event Listener"]
    JSHandler --> CheckSize{File Size Check}
    CheckSize -->|File > 50MB| WasmPath["loadWasmModule() via wasm/openskp.js"]
    WasmPath --> NativeWasm["packages/cpp/src/wasm_api.cpp"]
    NativeWasm --> ParseFn["parse_skp_to_glb() / parse_skp_to_fragments()"]
    ParseFn --> InstancedGlb["openskp::to_instanced_glb()"]
    CheckSize -->|File <= 50MB| StandardPath["parseSkp() & buildScene() JavaScript Pipeline"]
```

Sources: `[examples/web-viewer/index.html:1-120](), [examples/web-viewer/viewer.js:1-78](), [packages/cpp/src/wasm_api.cpp:23-162]()`

---

## 3. Browser Performance and Memory Strategies

Browsers enforce strict JavaScript heap limits (typically ~4 GB) that cannot be scaled via command-line flags `[examples/web-viewer/viewer.js:67-74]`. To prevent tab freezes on dense models, `viewer.js` introduces conservative size thresholds and lazy resource loading `[examples/web-viewer/viewer.js:67-77]`:

- `SOFT_WARNING_BYTES` (`20 MB`): Triggers warning overlays for large models.
- `HARD_WARNING_BYTES` (`50 MB`): Prompts the user to route parsing through the high-performance WebAssembly worker pipeline.
- `threeTextureCache`: A `Map` instance ensuring textures shared across multiple materials are decoded and uploaded to GPU memory exactly once, with object URLs explicitly managed and revoked on state resets `[examples/web-viewer/viewer.js:30-35]()`.

Sources: `[examples/web-viewer/viewer.js:30-78]()`

---

## 4. Local Development Server

To facilitate local testing of the web viewer and ES module imports (`importmap`), `examples/web-viewer/serve.py` implements a custom Python HTTP request handler `[examples/web-viewer/serve.py:1-30]()`.

The handler overrides `end_headers()` to disable browser caching (`Cache-Control: no-store, must-revalidate`) and explicitly maps `.mjs` extensions to `application/javascript`, preventing stale module caches during local development cycles `[examples/web-viewer/serve.py:9-24]()`.

Sources: `[examples/web-viewer/serve.py:1-30]()`

---

# Page: SketchUp File Formats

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

# Page: Modern VFF Container and TLV Encoding

# Modern VFF Container and TLV Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BINARY_FORMAT.md](docs/BINARY_FORMAT.md)
- [examples/python/compare_parse.py](examples/python/compare_parse.py)
- [packages/cpp/src/vff.cpp](packages/cpp/src/vff.cpp)
- [packages/cpp/tests/parser_limits_test.cpp](packages/cpp/tests/parser_limits_test.cpp)
- [packages/cpp/tests/zip_entry_size_cap_test.cpp](packages/cpp/tests/zip_entry_size_cap_test.cpp)
- [packages/dart/lib/src/core.dart](packages/dart/lib/src/core.dart)
- [packages/dart/lib/src/tlv.dart](packages/dart/lib/src/tlv.dart)
- [packages/dart/lib/src/vff.dart](packages/dart/lib/src/vff.dart)
- [packages/dart/test/layer_hidden_test.dart](packages/dart/test/layer_hidden_test.dart)
- [packages/dart/test/vff_construction_geometry_test.dart](packages/dart/test/vff_construction_geometry_test.dart)
- [packages/dart/test/zip_entry_size_cap_test.dart](packages/dart/test/zip_entry_size_cap_test.dart)
- [packages/dotnet/OpenSkp.Tests/LayerHiddenTests.cs](packages/dotnet/OpenSkp.Tests/LayerHiddenTests.cs)
- [packages/dotnet/OpenSkp.Tests/VffConstructionGeometryTests.cs](packages/dotnet/OpenSkp.Tests/VffConstructionGeometryTests.cs)
- [packages/dotnet/OpenSkp.Tests/ZipEntrySizeCapTests.cs](packages/dotnet/OpenSkp.Tests/ZipEntrySizeCapTests.cs)
- [packages/dotnet/OpenSkp/Core.cs](packages/dotnet/OpenSkp/Core.cs)
- [packages/dotnet/OpenSkp/Tlv.cs](packages/dotnet/OpenSkp/Tlv.cs)
- [packages/dotnet/OpenSkp/Vff.cs](packages/dotnet/OpenSkp/Vff.cs)
- [packages/python/src/openskp/_packed_geometry.py](packages/python/src/openskp/_packed_geometry.py)
- [packages/python/src/openskp/_vff_records.py](packages/python/src/openskp/_vff_records.py)
- [packages/python/src/openskp/parser.py](packages/python/src/openskp/parser.py)
- [packages/python/tests/test_compare_parse_helper.py](packages/python/tests/test_compare_parse_helper.py)
- [packages/python/tests/test_packed_geometry.py](packages/python/tests/test_packed_geometry.py)
- [packages/python/tests/test_parse_gc.py](packages/python/tests/test_parse_gc.py)
- [packages/python/tests/test_vff_file_zip.py](packages/python/tests/test_vff_file_zip.py)
- [packages/python/tests/test_vff_geometry_records.py](packages/python/tests/test_vff_geometry_records.py)
- [packages/python/tests/test_vff_memory.py](packages/python/tests/test_vff_memory.py)
- [packages/typescript/src/vff.ts](packages/typescript/src/vff.ts)
- [packages/typescript/tests/face-instance-hidden.test.ts](packages/typescript/tests/face-instance-hidden.test.ts)
- [packages/typescript/tests/integration.test.ts](packages/typescript/tests/integration.test.ts)
- [packages/typescript/tests/layer-hidden.test.ts](packages/typescript/tests/layer-hidden.test.ts)
- [packages/typescript/tests/legacy.test.ts](packages/typescript/tests/legacy.test.ts)
- [packages/typescript/tests/meta-units.test.ts](packages/typescript/tests/meta-units.test.ts)
- [packages/typescript/tests/zip-entry-name-encoding.test.ts](packages/typescript/tests/zip-entry-name-encoding.test.ts)

</details>



## Purpose and Scope
This page details the modern SketchUp (2021+) **VFF container format** and its underlying **Tag-Length-Value (TLV)** binary framing used in `model.dat` [docs/BINARY_FORMAT.md:1-45](). It covers binary header validation, embedded ZIP structure, entry-name decoding safety [packages/typescript/src/vff.ts:33-60](), ZIP compression-bomb safety caps [packages/typescript/src/vff.ts:149-174](), low-level TLV record framing, container tag taxonomies [packages/dotnet/OpenSkp/Tlv.cs:28-42](), and lazy top-level iteration patterns [packages/dart/lib/src/core.dart:144-173]() across all language ports (`packages/python`, `packages/typescript`, `packages/dotnet`, `packages/dart`, `packages/cpp`).

---

## 1. File Container and VFF Header Structure

SketchUp files from version 2021 onward are packaged as VFF containers [docs/BINARY_FORMAT.md:1-19](). A VFF container begins with a 4-byte proprietary magic marker (`0xFF 0xFE 0xFF 0x0E`), followed by a UTF-16LE version metadata block wrapped in braces (e.g., `{25.0.575}`) enclosed by secondary marker patterns, and subsequently embeds a standard ZIP archive starting with the local file header `PK\x03\x04` (`0x50 0x4B 0x03 0x04`) [docs/BINARY_FORMAT.md:17-36]().

```
Diagram 1: VffContainerLoadingToCodeSpace
Bridge from natural-language container layout to parser entry functions across language runtimes.

graph TD
    subgraph NaturalLanguageSpace ["VFF File Byte Stream"]
      A["VFF Magic (FF FE FF 0E)"] --> B["UTF-16LE Version Metadata ({25.0.575})"]
      B --> C["Embedded ZIP Archive (PK\\x03\\x04)"]
    end

    subgraph CodeEntitySpace ["Code Implementation Entities"]
      A --> D["Vff.hasValidHeader() / validateHeader()"]
      B --> E["Vff.extractVersion() / readVersion()"]
      C --> F["Vff.findZipOffset() / OpenZip()"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docs/BINARY_FORMAT.md:17-36](), [packages/typescript/src/vff.ts:62-104](), [packages/dart/lib/src/vff.dart:19-77](), [packages/dotnet/OpenSkp/Vff.cs:18-81]()*

---

## 2. Embedded ZIP Archive Layout and Safety Caps

Once the embedded ZIP container offset is located via `findZipOffset()` [packages/typescript/src/vff.ts:98-104](), the archive is decoded using language-native decompression engines (`fflate` in TypeScript, `miniz` in C++, `Archive` in Dart, `ZipArchive` in .NET) [packages/typescript/src/vff.ts:1](), [packages/dotnet/OpenSkp/Vff.cs:99-103](), [packages/cpp/tests/zip_entry_size_cap_test.cpp:3-3()], [packages/dart/lib/src/vff.dart:79-82]().

### Archive Entry Layout
The embedded ZIP structure typically includes [docs/BINARY_FORMAT.md:37-44]():
- `model.dat`: Binary TLV-encoded geometry, definitions, and scene hierarchy.
- `meta/meta.dat`: Flat TLV stream carrying metadata, including unit systems (e.g., tag `0x6D00` holding `"Millimeter"`) [packages/typescript/src/vff.ts:106-147]().
- `materials/*/material.xml`: XML material definitions under the SketchUp namespace [docs/BINARY_FORMAT.md:37-44](), [packages/dart/lib/src/core.dart:75-99]().
- `styles/*/style.xml`: Document style settings (front/back colors, rendering styles) [packages/typescript/tests/integration.test.ts:136-144]().
- `meta/model_thumbnail.png`: Preview raster image [docs/BINARY_FORMAT.md:37-44]().

### Entry Name Encoding Recovery
SketchUp writes ZIP entry names as UTF-8 without setting general-purpose bit 11, causing compliant readers to fall back to Latin-1/CP437 [packages/typescript/src/vff.ts:33-41](). Functions like `decodeEntryName()` recover raw bytes from mangled strings and re-decode them as UTF-8 to preserve non-ASCII folder and material names [packages/typescript/src/vff.ts:43-60]().

### ZIP Safety Caps and Decompression Bomb Protection
Because declared uncompressed sizes in ZIP central directories are untrusted metadata, and DEFLATE streams can expand excessively, implementations validate entries prior to extraction using strict security constants [packages/typescript/src/vff.ts:149-174](), [packages/dart/lib/src/vff.dart:84-172](), [packages/dotnet/OpenSkp/Vff.cs:105-156]():

```csharp
private const long MaxUncompressedEntryBytes = 16L * 1024 * 1024 * 1024; // 16 GB
private const long MaxCompressionRatio = 1000;
private const long RatioCheckThresholdBytes = 1024 * 1024; // 1 MB
```
[packages/dotnet/OpenSkp/Vff.cs:115-117]()

`validateEntrySize()` inspects the declared length against `MaxUncompressedEntryBytes` and evaluates the compression ratio if the declared size exceeds `RatioCheckThresholdBytes`, throwing an `SkpParseError` on anomalies [packages/typescript/src/vff.ts:164-172](), [packages/dart/lib/src/vff.dart:160-171](), [packages/dotnet/OpenSkp/Vff.cs:141-155]().

*Sources: [packages/typescript/src/vff.ts:33-174](), [packages/dart/lib/src/vff.dart:79-172](), [packages/dotnet/OpenSkp/Vff.cs:99-156](), [docs/BINARY_FORMAT.md:37-44]()*

---

## 3. TLV Encoding and Parsing (`model.dat`)

The core binary file `model.dat` is structured entirely around Tag-Length-Value records [docs/BINARY_FORMAT.md:45-58]().

### Element Framing Structure
Every TLV record adheres to the following fixed header format followed by a variable-length payload or nested children [docs/BINARY_FORMAT.md:49-58]():
- **Tag**: 2 bytes, little-endian, formatted as uppercase hex strings (e.g., `C409`, `F401`, `7C15`) [docs/BINARY_FORMAT.md:60-63]().
- **Length**: 4-byte unsigned little-endian integer (`uint32`) denoting the size of the payload in bytes [docs/BINARY_FORMAT.md:55-63]().
- **Value**: Raw primitive bytes (leaf) or recursive sub-TLV records (container) [docs/BINARY_FORMAT.md:61-63]().

```
Diagram 2: TlvParsingAndTraversalArchitecture
Bridge from TLV binary format specification to parsing classes and recursive traversal functions.

graph TD
    subgraph NaturalLanguageSpace ["TLV Binary Format"]
      A["Tag (2B LE Hex)"] --> C["TLV Record Node"]
      B["Length (4B uint32 LE)"] --> C
      C --> D["Value (Payload or Children)"]
    end

    subgraph CodeEntitySpace ["Code Implementation Entities"]
      C --> E["TlvNode class"]
      D --> F["Tlv.ParseRecursive() / openskp.parser.parse_tlv_recursive()"]
      F --> G["Tlv.ContainerTags / CONTAINER_TAGS"]
      F --> H["Tlv.ParseFlat() / parse_flat()"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docs/BINARY_FORMAT.md:45-63](), [packages/dotnet/OpenSkp/Tlv.cs:10-42](), [packages/python/src/openskp/parser.py:28-105]()án*

### Container Tags and Recursion Limits
Container tags trigger recursive descent into child records [packages/dotnet/OpenSkp/Tlv.cs:28-42](), [packages/python/src/openskp/parser.py:28-35](). The parser maintains a `ContainerTags` collection covering topology, geometry, and component definition hierarchies (e.g., `F401`, `7C15`, `6419`, `AC0D`, `AE0D`, `9411`, `9511`, `A00F`, `9013`, `401F`) [packages/dotnet/OpenSkp/Tlv.cs:28-42](), [docs/BINARY_FORMAT.md:64-95](). 

To guard against stack exhaustion from hostile or malformed inputs nesting thousands of levels deep, recursion depth is capped at `MaxDepth = 64` (`MAX_TLV_DEPTH`) [packages/dotnet/OpenSkp/Tlv.cs:107-133](), [packages/python/src/openskp/parser.py:96-154](). Exceeding this depth throws an `SkpParseException` [packages/dotnet/OpenSkp/Tlv.cs:126-131](), [packages/python/src/openskp/parser.py:150-154]().

*Sources: [packages/dotnet/OpenSkp/Tlv.cs:28-150](), [packages/python/src/openskp/parser.py:28-171](), [docs/BINARY_FORMAT.md:64-159]()*

---

## 4. Lazy Top-Level Iteration and Memory Bounding

Because production SketchUp models frequently contain over 100,000 component definitions and multi-gigabyte decompressed `model.dat` payloads, loading the entire TLV tree simultaneously would exhaust memory [packages/dart/lib/src/core.dart:128-135](). 

### Lazy Iteration Strategy
OpenSKP uses a lazy top-level iteration strategy (`iterTopLevelLazy`) [packages/dart/lib/src/core.dart:144-173]():
1. Decompresses `model.dat` into a `ChunkedBuffer` [packages/dotnet/OpenSkp/Tlv.cs:8-10]().
2. Scans top-level record headers without full recursive tree expansion [packages/dart/lib/src/tlv.dart:165-176]().
3. Iterates over top-level records (`F601` root geometry, definition chunks, layer collections) one at a time [packages/dart/lib/src/core.dart:144-155]().
4. Allows garbage collection to reclaim subtrees immediately after processing each top-level block [packages/dart/lib/src/core.dart:166-167]().

*Sources: [packages/dart/lib/src/core.dart:128-173](), [packages/dart/lib/src/tlv.dart:165-186]() vorticity*

---

# Page: Legacy MFC CArchive Format

# Legacy MFC CArchive Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dimension-record-notes.md](docs/dimension-record-notes.md)
- [packages/cpp/tests/CMakeLists.txt](packages/cpp/tests/CMakeLists.txt)
- [packages/cpp/tests/fixtures/legacy_v3_textured.skp](packages/cpp/tests/fixtures/legacy_v3_textured.skp)
- [packages/cpp/tests/legacy_anchored_texts_test.cpp](packages/cpp/tests/legacy_anchored_texts_test.cpp)
- [packages/cpp/tests/legacy_dimension_paths_test.cpp](packages/cpp/tests/legacy_dimension_paths_test.cpp)
- [packages/cpp/tests/legacy_v20_filler_test.cpp](packages/cpp/tests/legacy_v20_filler_test.cpp)
- [packages/cpp/tests/legacy_v3_format_test.cpp](packages/cpp/tests/legacy_v3_format_test.cpp)
- [packages/cpp/tests/pages_dimensions_test.cpp](packages/cpp/tests/pages_dimensions_test.cpp)
- [packages/dart/lib/src/legacy.dart](packages/dart/lib/src/legacy.dart)
- [packages/dart/test/fixtures/legacy_v3_textured.skp](packages/dart/test/fixtures/legacy_v3_textured.skp)
- [packages/dart/test/legacy_anchored_texts_test.dart](packages/dart/test/legacy_anchored_texts_test.dart)
- [packages/dart/test/legacy_pre2014_versions_test.dart](packages/dart/test/legacy_pre2014_versions_test.dart)
- [packages/dart/test/legacy_v20_filler_test.dart](packages/dart/test/legacy_v20_filler_test.dart)
- [packages/dotnet/OpenSkp.Tests/LegacyAnchoredTextsTests.cs](packages/dotnet/OpenSkp.Tests/LegacyAnchoredTextsTests.cs)
- [packages/dotnet/OpenSkp.Tests/LegacyPre2014VersionsTests.cs](packages/dotnet/OpenSkp.Tests/LegacyPre2014VersionsTests.cs)
- [packages/dotnet/OpenSkp.Tests/LegacyV20FillerTests.cs](packages/dotnet/OpenSkp.Tests/LegacyV20FillerTests.cs)
- [packages/dotnet/OpenSkp.Tests/fixtures/legacy_v3_textured.skp](packages/dotnet/OpenSkp.Tests/fixtures/legacy_v3_textured.skp)
- [packages/dotnet/OpenSkp/Legacy.cs](packages/dotnet/OpenSkp/Legacy.cs)
- [packages/python/tests/fixtures/legacy_v3_synthetic.skp](packages/python/tests/fixtures/legacy_v3_synthetic.skp)
- [packages/python/tests/test_legacy_v20_filler.py](packages/python/tests/test_legacy_v20_filler.py)
- [packages/python/tests/test_legacy_v3_format.py](packages/python/tests/test_legacy_v3_format.py)
- [packages/typescript/src/legacy.ts](packages/typescript/src/legacy.ts)
- [packages/typescript/tests/legacy-pre2014-versions.test.ts](packages/typescript/tests/legacy-pre2014-versions.test.ts)

</details>



## Purpose and Scope

Pre-2021 SketchUp `.skp` files (covering SketchUp 3 through SketchUp 2020) do not use the modern VFF/ZIP container format. Instead, following the standard UTF-16 model header records, the file body consists of a single uncompressed Microsoft Foundation Classes (MFC) `CArchive` object stream governed by a global 1-based store map. 

OpenSKP parses and serializes this stream via dedicated legacy translation modules across all language ports (`packages/typescript/src/legacy.ts` [packages/typescript/src/legacy.ts:1-8](), `packages/dotnet/OpenSkp/Legacy.cs` [packages/dotnet/OpenSkp/Legacy.cs:1-21](), `packages/dart/lib/src/legacy.dart` [packages/dart/lib/src/legacy.dart:1-22]()), adapting the legacy object hierarchy into the unified intermediate representation (`ParsedRawData`) so that top-level parsers handle both eras transparently.

---

## MFC Stream Parsing, Store Map, and Class References

The MFC serialization format tracks instantiated objects and class definitions through sequential slot allocations. As the archive reader walks the byte stream, each encountered object occupies a 1-based store map slot. Subsequent references to these objects use either short 16-bit tags or big-tag escapes when slot indices exceed `0x7FFF`.

Key evaluation helpers inspect raw buffers to distinguish class definitions, object back-references, and escape markers:

- `LegacyBytes.IsClassRef`: Validates whether a sequence represents an MFC class reference using either the short 16-bit format (`0x8000 | slot`) or the big-tag escape (`0x7FFF` followed by `0x80000000 | slot`) [packages/dotnet/OpenSkp/Legacy.cs:75-88]().
- `PlausibleListTag`: Inspects 16-bit words in the archive stream to verify whether a tag points to a null marker, an escape code, a known class definition, or a valid object back-reference within the allocated slot range [packages/typescript/src/legacy.ts:144-150](), [packages/dotnet/OpenSkp/Legacy.cs:90-104]().

### Diagram: MFC Store Map and Class Reference Architecture

```mermaid
title "MFC Store Map and Class Reference Architecture"
graph TD
    Stream[BytesStream] --> CheckTag[PlausibleListTag]
    CheckTag --> IsShort{Tag & 0x8000}
    IsShort -- Yes --> KnownClass[ArchiveSlotsLookup]
    IsShort -- No --> BackRef[ObjectBackReference]
    CheckTag --> IsEscape{Tag == 0x7FFF}
    IsEscape -- Yes --> BigTag[LegacyBytesIsClassRef]
    BigTag --> BigSlot[ReadU32With0x80000000Mask]
```

Sources: [packages/typescript/src/legacy.ts:144-150](), [packages/dotnet/OpenSkp/Legacy.cs:75-104]()

---

## Version Quirks and Format Evolution (v3 to v20)

Legacy files exhibit structural deviations across major SketchUp version releases. OpenSKP accounts for these schema differences:

- **SketchUp 3 (v3)**: Omits attribute dictionaries, stores instance names differently, and opens face records with front-material pointers rather than standard attribute containers [packages/python/tests/test_legacy_v3_format.py:21-24]().
- **SketchUp 6**: Features a simplified `CAttributeNamed` trailer structure without trailing fields [packages/dart/test/legacy_pre2014_versions_test.dart:94-105]().
- **Instance GUID Gate**: Instance GUID parsing is conditionally enforced only for file versions $\ge 14$ [packages/dart/test/legacy_pre2014_versions_test.dart:46-92]().
- **SketchUp 2020 (v20) Filler**: SketchUp 2020 injects an undocumented record (an empty UTF-16 string marker followed by variable zero padding) immediately ahead of certain numeric counts [packages/typescript/src/legacy.ts:91-110]().

When a count read fails or returns implausible data in v20 files, the parser executes a robust retry routine (`retryCountAfterV20Filler` / `findCountAfterV20Filler` / `findEmptyRootAfterV20Filler`) that scans forward using 4-byte aligned strides to locate the true count without misaligning multi-byte integers whose low bytes are `0x00` [packages/typescript/src/legacy.ts:50-142](), [packages/python/tests/test_legacy_v20_filler.py:1-18]().

### Diagram: SketchUp 2020 Filler Recovery Pipeline

```mermaid
title "SketchUp 2020 Filler Recovery Pipeline"
graph TD
    ReadCount[ReadImplausibleCount] --> CheckFiller{FindCountAfterV20Filler}
    CheckFiller -- Match Marker --> ScanPadding[ProbeU32AtAlignedStrides]
    ScanPadding --> ValidateTag[PlausibleListTagCheck]
    ValidateTag -- Valid --> CorrectCursor[SetArchivePositionAndReturnCount]
    CheckFiller -- No Match / Real String --> Abort[ReturnNullOrRaiseLegacyError]
```

Sources: [packages/typescript/src/legacy.ts:50-142](), [packages/python/tests/test_legacy_v20_filler.py:1-18]()

---

## Burns and Annotation Anchors

Dimensions (`CDimensionLinear`) and leader texts (`CText`) in legacy archives reference geometric entities through connection blocks [docs/dimension-record-notes.md:1-131](). 

- **Connection Types**: Connections use an explicit enum where type `1` indicates a free point stored inline (with a null object reference), type `2` indicates an anchored point linked to a vertex back-reference, and type `7` indicates face attachment utilizing UV bounding box fractions [docs/dimension-record-notes.md:58-61](), [docs/dimension-record-notes.md:100-106]().
- **Slot Accounting (Burns)**: In SketchUp 2017 files (e.g., the `quiroz` corpus), anchored dimensions consume no additional `MapObject` indices during basic linear writes, preserving global store map slot sequencing [docs/dimension-record-notes.md:21-23]().
- **Instance Paths**: Entity connections inside nested components or groups are followed by entity references and double lists representing full instance paths [packages/cpp/tests/legacy_dimension_paths_test.cpp:8-22](). Because MFC serializes an object in full upon its first reference, path parsing routines must correctly handle embedded object declarations when encountering new identifiers [packages/cpp/tests/legacy_dimension_paths_test.cpp:64-80]().

Sources: [docs/dimension-record-notes.md:1-131](), [packages/cpp/tests/legacy_dimension_paths_test.cpp:8-80]()

---

# Page: Parsing Pipeline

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

# Page: Geometry Extraction

# Geometry Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dart/lib/src/geometry.dart](packages/dart/lib/src/geometry.dart)
- [packages/dart/lib/src/model.dart](packages/dart/lib/src/model.dart)
- [packages/dart/lib/src/parser.dart](packages/dart/lib/src/parser.dart)
- [packages/dart/test/integration_test.dart](packages/dart/test/integration_test.dart)
- [packages/dart/test/legacy_test.dart](packages/dart/test/legacy_test.dart)
- [packages/dart/test/meta_units_test.dart](packages/dart/test/meta_units_test.dart)
- [packages/dotnet/OpenSkp.Tests/IntegrationTests.cs](packages/dotnet/OpenSkp.Tests/IntegrationTests.cs)
- [packages/dotnet/OpenSkp.Tests/LegacyTests.cs](packages/dotnet/OpenSkp.Tests/LegacyTests.cs)
- [packages/dotnet/OpenSkp.Tests/MetaUnitsTests.cs](packages/dotnet/OpenSkp.Tests/MetaUnitsTests.cs)
- [packages/dotnet/OpenSkp/Geometry.cs](packages/dotnet/OpenSkp/Geometry.cs)
- [packages/dotnet/OpenSkp/Model.cs](packages/dotnet/OpenSkp/Model.cs)
- [packages/dotnet/OpenSkp/Parser.cs](packages/dotnet/OpenSkp/Parser.cs)
- [packages/typescript/src/edge-flags.ts](packages/typescript/src/edge-flags.ts)
- [packages/typescript/src/edge-store.ts](packages/typescript/src/edge-store.ts)
- [packages/typescript/tests/bench/edge-store-bench.ts](packages/typescript/tests/bench/edge-store-bench.ts)
- [packages/typescript/tests/edge-flags.test.ts](packages/typescript/tests/edge-flags.test.ts)
- [packages/typescript/tests/edge-store.test.ts](packages/typescript/tests/edge-store.test.ts)

</details>



## Purpose and Scope

This page documents the geometry extraction subsystem in OpenSKP, responsible for transforming raw container blocks (whether modern VFF/ZIP payloads or legacy MFC `CArchive` records) into structured, cross-language geometric primitives. This includes vertices, edges, faces, loops/coedges, curves/arcs, UV coordinate transforms, edge display flags, and attribute dictionaries.

---

## 1. Geometry Accumulation Architecture (`GeometryBuilder`)

During parsing, raw entity data for each component definition (as well as the implicit root definition) is accumulated into an intermediate `GeometryBuilder` structure. This structure mirrors the target model entities before they are finalized into `Definition` objects.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawContainer[""RawContainer Stream""] --> ParseStep[""CoreParseStep""]
    end
    subgraph "CodeEntitySpace"
        ParseStep --> GB[""GeometryBuilder""]
        GB --> VerticesMap[""Vertices Map<int, (double,double,double)>""]
        GB --> EdgesMap[""Edges Map<int, (int?,int?)>""]
        GB --> EdgeFlagsMap[""EdgeFlagStore""]
        GB --> FacesMap[""Faces Map<int, GeometryBuilderFace>""]
        GB --> ArcCurvesMap[""ArcCurves Map<int, ArcFrame>""]
        GB --> InstancesList[""Instances List<GeometryBuilderInstance>""]
    end
```
*Sources: [packages/dart/lib/src/geometry.dart:68-86](), [packages/dotnet/OpenSkp/Geometry.cs:72-88]()*

The accumulation state holds raw maps keyed by entity IDs. These maps are subsequently consumed by definition builders such as `SkpFile._buildDefinition` to instantiate strongly typed model elements.
*Sources: [packages/dart/lib/src/parser.dart:171-200](), [packages/dotnet/OpenSkp/Parser.cs:126-173]()*

---

## 2. Vertices, Edges, and Edge Display Flags (`EdgeFlagStore`)

Vertices are stored as simple coordinate triples (`Vertex` class) representing points in the component's local coordinate space in model units (inches). Edges link pairs of vertex IDs (`v1Id`, `v2Id`) and carry display flags indicating whether an edge is soft, smooth, or hidden.

To avoid memory overhead from boxing thousands of individual integer flags in a standard hash map, OpenSKP implements a memory-efficient sparse store (`EdgeFlagStore`) backed by a `Uint8Array` / byte buffer indexed by `id - baseId`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EdgeQuery[""EdgeID Flag Lookup""] --> StoreCheck[""EdgeFlagStore.get(id)""]
    end
    subgraph "CodeEntitySpace"
        StoreCheck --> SlotCalc[""slotFor(id) = id - baseId""]
        SlotCalc --> BoundsCheck[""slot < flags.length?""]
        BoundsCheck -->|Yes| PresenceBit[""present[slot >> 3] bit set?""]
        PresenceBit -->|Yes| ReturnByte[""Return flags[slot] & 0xFF""]
        PresenceBit -->|No| ReturnNull[""Return undefined/null""]
        BoundsCheck -->|No| ReturnNull
    end
```
*Sources: [packages/typescript/src/edge-flags.ts:23-128](), [packages/dart/lib/src/geometry.dart:69-71]()*

Edge flags are encoded in a single byte per edge where:
- `0x01`: Hidden
- `0x08`: Soft
- `0x10`: Smooth

*Sources: [packages/dart/lib/src/parser.dart:195-197](), [packages/dotnet/OpenSkp/Parser.cs:154-156]()*

---

## 3. Curves, Arcs, and Analytic Geometry (`ArcCurve` / `ArcFrame`)

Edges that form a continuous multi-segment line or circle are grouped using SketchUp's `Edge#curve` association, exposing a `curveId` on the `Edge` object. When a curve represents an arc or circle, an analytic description (`ArcCurve` / `ArcFrame`) is populated.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CurveData[""RawCurveStream""] --> ArcBuilder[""ExtractArcParameters""]
    end
    subgraph "CodeEntitySpace"
        ArcBuilder --> AF[""ArcFrame""]
        AF --> CenterVec[""center: (double, double, double)""]
        AF --> NormVec[""normal: (double, double, double)""]
        AF --> XAx[""xAxis: (double, double, double)""]
        AF --> YAx[""yAxis: (double, double, double)""]
        AF --> Angles[""startAngle, endAngle (radians)""]
    end
```
*Sources: [packages/dart/lib/src/geometry.dart:51-66](), [packages/dart/lib/src/model.dart:35-82]()*

---

## 4. Faces, Loops, and Coedge Orientations

Faces are constructed from closed loops of edges. Each face contains an ordered list of loops (`loops`), where each loop is an array of `(edgeId, orientation)` pairs. An orientation of `1` indicates forward traversal along the edge, while `-1` indicates reversed traversal.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FaceStream[""RawFaceStream""] --> LoopParser[""ExtractFaceLoops""]
    end
    subgraph "CodeEntitySpace"
        LoopParser --> GBF[""GeometryBuilderFace""]
        GBF --> LoopList[""loops: List<List<(int edgeId, int orientation)>>""]
        GBF --> FaceNorm[""normal: (double, double, double)""]
        GBF --> MatIds[""materialId, backMaterialId""]
    end
```
*Sources: [packages/dart/lib/src/geometry.dart:12-22](), [packages/dart/lib/src/model.dart:84-124]()*

---

## 5. UV Transformations, Textures, and Projections

Faces can store per-face texture mapping coordinates for positioned or photo-fitted textures (SketchUp pins), as well as flags indicating whether texture coordinates are projected.

- `uvTransform` / `uvTransformBack`: A 9-element row-major 3x3 matrix mapping texture space to the face plane.
- `uvProjected` / `uvProjectedBack`: Boolean flags indicating that UVs run in a projection plane's frame rather than the face frame (e.g., terrain drapes).

*Sources: [packages/dart/lib/src/geometry.dart:199-211](), [packages/dart/lib/src/model.dart:97-124]()*

---

## 6. Attribute Dictionaries and Dynamic Components

Metadata and custom properties—including Dynamic Component attributes and third-party plugin attributes—are parsed from nested container records (such as `D007` and `DC05` TLV children). These are accumulated eagerly into instance or definition property maps and attribute dictionaries during geometry extraction.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TagStream[""TLVNode D007/DC05""] --> AttrExtract[""ExtractAttributeDictionaries""]
    end
    subgraph "CodeEntitySpace"
        AttrExtract --> GBInst[""GeometryBuilderInstance""]
        GBInst --> Props[""properties: Map<String, String>""]
        GBInst --> AttrDicts[""attributeDicts: Dictionary<string, Dictionary<string, object?>>""]
    end
```
*Sources: [packages/dart/lib/src/geometry.dart:24-44](), [packages/dotnet/OpenSkp/Geometry.cs:24-54]()*

---

# Page: Data Model (SkpModel)

# Data Model (SkpModel)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cpp/tests/fixtures/scene_without_camera_2021.skp](packages/cpp/tests/fixtures/scene_without_camera_2021.skp)
- [packages/cpp/tests/scene_without_camera_test.cpp](packages/cpp/tests/scene_without_camera_test.cpp)
- [packages/dart/lib/src/pages_dimensions.dart](packages/dart/lib/src/pages_dimensions.dart)
- [packages/dart/test/fixtures/scene_without_camera_2021.skp](packages/dart/test/fixtures/scene_without_camera_2021.skp)
- [packages/dart/test/scene_without_camera_test.dart](packages/dart/test/scene_without_camera_test.dart)
- [packages/dotnet/OpenSkp.Tests/SceneWithoutCameraTests.cs](packages/dotnet/OpenSkp.Tests/SceneWithoutCameraTests.cs)
- [packages/dotnet/OpenSkp.Tests/fixtures/scene_without_camera_2021.skp](packages/dotnet/OpenSkp.Tests/fixtures/scene_without_camera_2021.skp)
- [packages/dotnet/OpenSkp/PagesDimensions.cs](packages/dotnet/OpenSkp/PagesDimensions.cs)
- [packages/python/src/openskp/materials.py](packages/python/src/openskp/materials.py)
- [packages/python/src/openskp/metadata.py](packages/python/src/openskp/metadata.py)
- [packages/python/src/openskp/transforms.py](packages/python/src/openskp/transforms.py)
- [packages/python/src/openskp/triangulator.py](packages/python/src/openskp/triangulator.py)
- [packages/python/src/openskp/vff.py](packages/python/src/openskp/vff.py)
- [packages/python/tests/test_pages_dimensions.py](packages/python/tests/test_pages_dimensions.py)
- [packages/typescript/src/geometry.ts](packages/typescript/src/geometry.ts)
- [packages/typescript/src/index.ts](packages/typescript/src/index.ts)
- [packages/typescript/src/model.ts](packages/typescript/src/model.ts)
- [packages/typescript/src/pages-dimensions.ts](packages/typescript/src/pages-dimensions.ts)
- [packages/typescript/src/parser.ts](packages/typescript/src/parser.ts)
- [packages/typescript/tests/lazy-definitions.test.ts](packages/typescript/tests/lazy-definitions.test.ts)
- [packages/typescript/tests/vff-construction-geometry.test.ts](packages/typescript/tests/vff-construction-geometry.test.ts)

</details>



## Purpose and Scope

This page documents the internal and public data model (`SkpModel`) shared across OpenSKP's multi-language implementations. The data model serves as the normalized abstract syntax tree (AST) for SketchUp (`.skp`) files, bridging raw binary storage containers (modern VFF/ZIP and legacy MFC `CArchive`) with high-level application code, geometry consumers, and exporters. 

The scope covers top-level model metadata, component and group definitions (`Definition`), nested placements (`Instance`), geometric primitives (`Vertex`, `Edge`, `Face`), materials, layers, styles, camera scenes (`Page`), linear dimensions (`Dimension`), and guide geometry (`ConstructionLine`, `ConstructionPoint`).

Sources: `[packages/typescript/src/model.ts:8-31]`, `[packages/typescript/src/index.ts:96-182]()`

---

## 1. Top-Level Model and Definitions (`SkpModel`)

The root container of a parsed SketchUp file is represented by the `SkpModel` interface [packages/typescript/src/model.ts:8-31](). It contains global definitions, layers, pages, dimensions, materials, styles, and unit metadata.

```
+-------------------------------------------------------------+
               "SkpModel"
+-------------------------------------------------------------+
  |-- version: string
  |-- units: string | null [from meta/meta.dat]
  |-- root: Definition (implicit top-level geometry & instances)
  |-- definitions: Map<number, Definition> (component & group defs)
  |-- layers: Layer[]
  |-- pages: Page[] (saved scenes / camera views)
  |-- dimensions: Dimension[] (world-space linear dimensions)
  |-- materials: Material[] / materialsById
  |-- styles: Style[]
```
Sources: `[packages/typescript/src/model.ts:8-31]`, `[packages/typescript/src/index.ts:1-134]()`

### The Root Definition vs. Component Definitions
* `root`: Represents geometry and instances placed directly at the top level of the model (not inside any component or group) [packages/typescript/src/model.ts:11-15](). In .NET and Dart ports, this is exposed as `Root`.
* `definitions`: A map of component definition IDs to `Definition` objects [packages/typescript/src/model.ts:10](). 

Each `Definition` encapsulates local geometry and child placements [packages/typescript/src/model.ts:125-152]():
* `id`: Numeric identifier.
* `guid`: Unique string identifier [packages/typescript/src/model.ts:126-127]().
* `name`: Component or group name [packages/typescript/src/model.ts:128]().
* `vertices`, `edges`, `faces`: Definition-local geometric entities [packages/typescript/src/model.ts:129-131]().
* `instances`: Component instances or group references placed within this definition [packages/typescript/src/model.ts:132]().
* `isGroup`: Boolean indicating whether SketchUp created this definition for a group (`SUComponentType_Group`) rather than a component [packages/typescript/src/model.ts:142-149]().

Sources: `[packages/typescript/src/model.ts:8-152]()`

---

## 2. Geometric Primitives and Curves

Within a `Definition`, geometry is represented by core primitive types optimized for storage and traversal.

### Vertices, Edges, and Faces
* **Vertex**: Defined by an `id` and 3D coordinates `(x, y, z)` [packages/typescript/src/model.ts:154-159](). In memory implementations (e.g., `DefaultVertexStore`), coordinates are packed into flat typed arrays (`Float64Array`) to minimize garbage collection overhead [packages/typescript/src/geometry.ts:50-54]().
* **Edge**: Connects two vertex IDs (`v1Id`, `v2Id`) and carries display flags: `soft`, `smooth`, and `hidden` [packages/typescript/src/model.ts:161-167](). Edges may also reference a `curveId` if part of a continuous curve [packages/typescript/src/model.ts:168-172]().
* **Face**: Composed of loops of half-edges, surface normal vectors, material references (`materialId`, `backMaterialId`), and UV texture transformations (`uvTransform`, `uvTransformBack`) [packages/typescript/src/geometry.ts:26-36]().

```
+-------------------------------------------------------------+
               "Geometry Primitives Mapping"
+-------------------------------------------------------------+
  [Vertex (id, x,y,z)] <---- (v1Id, v2Id) ---- [Edge (soft, smooth, hidden)]
                                                         |
                                                  (Shared Loop / Coedge)
                                                         v
                                              [Face (loops, normal, materials)]
```
Sources: `[packages/typescript/src/model.ts:154-173]`, `[packages/typescript/src/geometry.ts:26-77]()`

### Curves and Arcs
Curves group multiple edges together under a shared curve ID. When a curve represents an analytic arc (Circle, ArcCurve, or Polygon), OpenSKP parses its mathematical frame (`ArcFrame`) consisting of `center`, `normal`, `xAxis`, `yAxis`, `startAngle`, and `endAngle` [packages/typescript/src/geometry.ts:38-48](). These are stored in `Definition.arcs` keyed by curve ID [packages/typescript/src/model.ts:139-141]().

Sources: `[packages/typescript/src/model.ts:139-141]`, `[packages/typescript/src/geometry.ts:38-64]()`

---

## 3. Layers, Materials, and Styles

Global model characteristics like rendering styles, material definitions, and layer visibility are extracted from embedded XML containers (in VFF files) or inline TLV structures (in legacy files).

### Layers (`Layer`)
Layers categorize entities for visibility and organization. In modern VFF files, layers are derived from `materials/Layer_<name>/material.xml` entries or inline containers (`FF0A`), exposing names and color properties [packages/python/src/openskp/materials.py:148-197]().

### Materials (`Material` & Textures)
Parsed from embedded XML files inside the ZIP container (`materials/*/material.xml`), `Material` objects specify:
* `name`: Material identifier [packages/typescript/src/index.ts:169-170]()
* `color`: RGBA color object [packages/typescript/src/index.ts:175]()
* `transparency`: Opacity scaling value [packages/typescript/src/index.ts:176]()
* `texture`: Optional `Texture` payload containing dimensions and raw binary image data (`resolveTextureBytes`) [packages/typescript/src/index.ts:154-167]()

### Styles (`Style`)
Styles dictate visual rendering rules (edge rendering, face styles, background colors) and are extracted from `styles/*/style.xml` files in VFF containers [packages/typescript/src/index.ts:11-12]().

Sources: `[packages/typescript/src/index.ts:136-182]`, `[packages/python/src/openskp/materials.py:121-197]()`

---

## 4. Scenes, Dimensions, and Construction Geometry

OpenSKP extracts non-mesh helper elements that provide context and measurement data.

### Scenes / Pages (`Page`)
Saved camera views ("Scenes" tabs in SketchUp) are represented by `Page` [packages/typescript/src/model.ts:104-123]() objects containing:
* Camera parameters: `eye`, `target`, `up`, `fov`, `parallel` (orthographic toggle), and `orthoHeight` [packages/typescript/src/model.ts:108-120]()
* `hiddenLayers`: List of layer names hidden in this scene [packages/typescript/src/model.ts:121-122]()

### Linear Dimensions (`Dimension`)
Dimensions measure distances between points in the model. Modern VFF files (`5BCC` records) recover full world-space geometry (`a`, `b`, `offset`, `normal`, `planeX`), resolving definition-local vertex endpoints through instance transform matrices (`scanInstanceTransforms`) [packages/typescript/src/pages-dimensions.ts:105-181](). Legacy files recover text descriptions only [packages/typescript/src/model.ts:48-51]().

### Construction Geometry
* **Construction Line** (`ConstructionLine`): Guide lines supporting bounded segments or infinite lines (indicated by parameter magnitudes of `1e30`) defined by a base `point` and normalized `direction` [packages/typescript/src/model.ts:71-95]().
* **Construction Point** (`ConstructionPoint`): Guide points storing absolute 3D `position` coordinates [packages/typescript/src/model.ts:97-102]().

Sources: `[packages/typescript/src/model.ts:33-102]`, `[packages/typescript/src/pages-dimensions.ts:105-181]()`

---

# Page: Scene Baking and Instancing

# Scene Baking and Instancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cpp/include/openskp/glb.hpp](packages/cpp/include/openskp/glb.hpp)
- [packages/cpp/include/openskp/instanced_scene.hpp](packages/cpp/include/openskp/instanced_scene.hpp)
- [packages/cpp/include/openskp/scene.hpp](packages/cpp/include/openskp/scene.hpp)
- [packages/cpp/src/face_groups.cpp](packages/cpp/src/face_groups.cpp)
- [packages/cpp/src/glb.cpp](packages/cpp/src/glb.cpp)
- [packages/cpp/src/instanced_glb.cpp](packages/cpp/src/instanced_glb.cpp)
- [packages/cpp/src/instanced_scene.cpp](packages/cpp/src/instanced_scene.cpp)
- [packages/cpp/src/scene.cpp](packages/cpp/src/scene.cpp)
- [packages/cpp/src/triangulator.cpp](packages/cpp/src/triangulator.cpp)
- [packages/cpp/tests/glb_test.cpp](packages/cpp/tests/glb_test.cpp)
- [packages/cpp/tests/glb_textures_test.cpp](packages/cpp/tests/glb_textures_test.cpp)
- [packages/cpp/tests/instanced_glb_test.cpp](packages/cpp/tests/instanced_glb_test.cpp)
- [packages/cpp/tests/scene_test.cpp](packages/cpp/tests/scene_test.cpp)
- [packages/cpp/tests/triangulator_test.cpp](packages/cpp/tests/triangulator_test.cpp)
- [packages/dart/lib/src/face_groups.dart](packages/dart/lib/src/face_groups.dart)
- [packages/dart/lib/src/instanced_scene.dart](packages/dart/lib/src/instanced_scene.dart)
- [packages/dart/lib/src/scene.dart](packages/dart/lib/src/scene.dart)
- [packages/dart/lib/src/triangulator.dart](packages/dart/lib/src/triangulator.dart)
- [packages/dart/test/dynamic_properties_test.dart](packages/dart/test/dynamic_properties_test.dart)
- [packages/dart/test/glb_textures_test.dart](packages/dart/test/glb_textures_test.dart)
- [packages/dart/test/scene_test.dart](packages/dart/test/scene_test.dart)
- [packages/dart/test/triangulator_test.dart](packages/dart/test/triangulator_test.dart)
- [packages/dart_fragments/LICENSE](packages/dart_fragments/LICENSE)
- [packages/dart_fragments/README.md](packages/dart_fragments/README.md)
- [packages/dotnet/OpenSkp.Tests/GlbTexturesTests.cs](packages/dotnet/OpenSkp.Tests/GlbTexturesTests.cs)
- [packages/dotnet/OpenSkp.Tests/SceneInstancePropagationTests.cs](packages/dotnet/OpenSkp.Tests/SceneInstancePropagationTests.cs)
- [packages/dotnet/OpenSkp.Tests/SceneTests.cs](packages/dotnet/OpenSkp.Tests/SceneTests.cs)
- [packages/dotnet/OpenSkp.Tests/TriangulatorTests.cs](packages/dotnet/OpenSkp.Tests/TriangulatorTests.cs)
- [packages/dotnet/OpenSkp/FaceGroups.cs](packages/dotnet/OpenSkp/FaceGroups.cs)
- [packages/dotnet/OpenSkp/Scene.cs](packages/dotnet/OpenSkp/Scene.cs)
- [packages/dotnet/OpenSkp/Triangulator.cs](packages/dotnet/OpenSkp/Triangulator.cs)
- [packages/python/src/openskp/_face_groups.py](packages/python/src/openskp/_face_groups.py)
- [packages/python/src/openskp/export/fragments.py](packages/python/src/openskp/export/fragments.py)
- [packages/python/src/openskp/instanced_scene.py](packages/python/src/openskp/instanced_scene.py)
- [packages/python/src/openskp/scene.py](packages/python/src/openskp/scene.py)
- [packages/python/tests/fixtures/thatopen_small_test.frag](packages/python/tests/fixtures/thatopen_small_test.frag)
- [packages/python/tests/test_fragments.py](packages/python/tests/test_fragments.py)
- [packages/typescript/src/face-groups.ts](packages/typescript/src/face-groups.ts)
- [packages/typescript/src/instanced.ts](packages/typescript/src/instanced.ts)
- [packages/typescript/src/triangulator.ts](packages/typescript/src/triangulator.ts)
- [packages/typescript/tests/attribute-dictionaries-fixture.test.ts](packages/typescript/tests/attribute-dictionaries-fixture.test.ts)
- [packages/typescript/tests/edge-visibility.test.ts](packages/typescript/tests/edge-visibility.test.ts)
- [packages/typescript/tests/front-side-only.test.ts](packages/typescript/tests/front-side-only.test.ts)
- [packages/typescript/tests/instanced-layer-colors.test.ts](packages/typescript/tests/instanced-layer-colors.test.ts)
- [packages/typescript/tests/parser.test.ts](packages/typescript/tests/parser.test.ts)
- [packages/typescript/tests/smooth-edge-normals.test.ts](packages/typescript/tests/smooth-edge-normals.test.ts)

</details>



This page details the architecture and implementation of scene baking and instancing in OpenSKP. Scene processing is an explicit, opt-in operation separate from raw parsing (`SkpFile.parse()`). Because SketchUp files rely heavily on component and group instancing, walking and flattening a scene graph can multiply geometry counts significantly. Keeping this step separate ensures that lightweight inspection or metadata extraction does not pay the computational cost of full geometric evaluation.

OpenSKP provides two core scene processing modes across all language ports:
1. **Baked Scene (`buildScene` / `build_scene`)**: Resolves component/group hierarchies fully, applying instance transforms directly to world-space vertex buffers and returning triangulated meshes (`GlbPrimitive`) along with a hierarchical tree (`InstanceNode`) [packages/python/src/openskp/scene.py:1-17](), [packages/dotnet/OpenSkp/Scene.cs:113-124]().
2. **Instanced Scene (`buildInstancedScene` / `build_instanced_scene`)**: Preserves SketchUp's instancing model. Distinct definitions are triangulated once in local space (`LocalPrimitive`, `InstancedMeshResource`), while individual placements reference them via transformation matrices (`InstancedNode`) [packages/typescript/src/instanced.ts:18-139](), [packages/python/src/openskp/instanced_scene.py:1-19]().

---

## 1. Scene Processing Architecture and Entrypoints

The scene building pipeline takes intermediate parsed structures (`RawParsed`) and transforms them into high-level rendering constructs. The entrypoints coordinate definition lookups, material bindings, layer visibility, and recursive tree traversal.

### Diagram: Scene Building Pipeline (Code Entity Space)

```mermaid
graph TD
    subcode["Parsing & Intermediate Layer"]
        RawParsed["RawParsed (defsDict, layerColors)"]
    end

    subcode2["Scene Builder Entrypoints"]
        PythonEntry["openskp.scene.build_scene()"]
        DotNetEntry["OpenSkp.SceneBuilder.Build()"]
        CPPEntry["openskp::build_scene_raw()"]
    end

    subcode3["Processing Subsystems"]
        FaceGrouping["build_local_face_groups()"]
        Triangulation["triangulateFace3D()"]
        TransformWalk["transform_point() & multiply_matrices()"]
    end

    subcode4["Output Artifacts"]
        Baked["Scene (GlbPrimitives, MeshMetadata, InstanceNode)"]
        Instanced["InstancedScene (InstancedMeshResources, InstancedNode)"]
    end

    RawParsed --> PythonEntry
    RawParsed --> DotNetEntry
    RawParsed --> CPPEntry
    
    PythonEntry --> FaceGrouping
    DotNetEntry --> FaceGrouping
    CPPEntry --> FaceGrouping

    FaceGrouping --> Triangulation
    Triangulation --> TransformWalk

    TransformWalk --> Baked
    PythonEntry -.-> Instanced
    DotNetEntry -.-> Instanced
```
*Sources: [packages/python/src/openskp/scene.py:1-17](), [packages/dotnet/OpenSkp/Scene.cs:113-142](), [packages/cpp/src/scene.cpp:43-103](), [packages/python/src/openskp/instanced_scene.py:1-19]()*

---

## 2. Transform Walking and Scene Graph Traversal

Both the baked and instanced scene builders recursively traverse the definition graph starting from the root definition (`ROOT`). 

### Matrix Operations and Coordinate Spaces
SketchUp stores coordinates internally in inches using a Z-up coordinate system. The scene builders convert vertex positions into glTF conventions (metres, Y-up) during the transformation phase [packages/python/src/openskp/scene.py:100-144](), [packages/cpp/src/scene.cpp:133-140]().
- **Matrix Multiplication**: Combined transforms along a nesting hierarchy are computed via `multiply_matrices` / `multiplyMatrices` [packages/typescript/tests/parser.test.ts:127-147]().
- **Point Transformation**: Individual vertices are mapped through the composite transformation matrix using `transform_point` [packages/typescript/tests/parser.test.ts:113-125]().
- **Determinant and Winding**: The determinant of the transformation matrix (`transform_determinant`) is checked to detect mirrored (negative-determinant) placements. When a matrix includes a mirror operation, triangle winding orders are inverted to maintain proper face orientation [packages/cpp/src/scene.cpp:126-131]().

### Diagram: Transform and Node Propagation

```mermaid
graph TD
    RootDef["Root Definition"] -->|"Instance Placement (Matrix A)"| SubComp["Sub-Component Definition"]
    SubComp -->|"Instance Placement (Matrix B)"| LeafMesh["Leaf Geometry (Local Space)"]
    
    LeafMesh -->|"Composite Transform (A * B)"| WorldMesh["World-Space GlbPrimitive"]
    LeafMesh -->|"Local Geometry + Matrix B"| InstNode["InstancedNode with Local Matrix"]
```
*Sources: [packages/typescript/src/instanced.ts:80-139](), [packages/cpp/src/scene.cpp:112-144]()*

---

## 3. Face Grouping and Material Resolution

Before triangulation or geometry export, faces within a definition must be grouped by their material identity, texture assignment, and side-specific color characteristics. This is handled by `build_local_face_groups` and governed by `FaceGroupContext` [packages/typescript/src/face-groups.ts:8-60]().

### Face Grouping Rules
- **Material Binding**: Faces referencing distinct materials or fallback layer colors are partitioned into separate `LocalFaceGroup` structures.
- **Double-Sided vs. Single-Sided**: If a face's front and back materials resolve to different colors, it is emitted as two single-sided triangle sets (one front-wound, one back-wound) [packages/typescript/src/face-groups.ts:158-165](). If they match, it emits once with `doubleSided = true`.
- **Smooth Edges**: The function `smoothCornerNormals` inspects edge display flags (specifically `SMOOTH_EDGE = 0x10`) to determine whether adjacent faces share smooth normals. Connected coplanar or smoothly transitioned faces have their vertex normals averaged via unit-normalized sums [packages/typescript/src/face-groups.ts:70-155]().

### Sources
*Sources: [packages/typescript/src/face-groups.ts:1-165](), [packages/python/src/openskp/_face_groups.py](), [packages/dotnet/OpenSkp/FaceGroups.cs]() *

---

## 4. Triangulation and Normal Computation

Polygon loops extracted from SketchUp faces are converted into flat triangles using `triangulateFace3D` [packages/typescript/src/triangulator.ts:73-81]().

### Triangulation Pipeline
1. **Normal Computation**: Face normals are calculated from ordered 3D point loops using Newell's method (`computeFaceNormal`), which is robust against coplanar variations and small degeneracies [packages/typescript/src/triangulator.ts:9-32]().
2. **Fast-Path Optimization**: Simple triangles and convex quads bypass general polygon triangulation. Quads evaluate `splitQuadAlong02` to determine whether the `0-2` or `1-3` diagonal avoids concave folding artifacts [packages/typescript/src/triangulator.ts:103-118]().
3. **Earcut Integration**: Complex polygons and shapes with holes are projected onto a 2D plane derived from the face normal vector, and processed using the `earcut` library. Resulting 2D triangle indices are mapped back to original 3D vertex identifiers [packages/typescript/src/triangulator.ts:120-187]().

### Sources
*Sources: [packages/typescript/src/triangulator.ts:1-187](), [packages/cpp/src/triangulator.cpp](), [packages/dotnet/OpenSkp/Triangulator.cs]() *

---

# Page: Performance and Memory Strategies

# Performance and Memory Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/compare_parse.py](examples/python/compare_parse.py)
- [packages/python/src/openskp/_packed_geometry.py](packages/python/src/openskp/_packed_geometry.py)
- [packages/python/src/openskp/_vff_records.py](packages/python/src/openskp/_vff_records.py)
- [packages/python/tests/test_compare_parse_helper.py](packages/python/tests/test_compare_parse_helper.py)
- [packages/python/tests/test_packed_geometry.py](packages/python/tests/test_packed_geometry.py)
- [packages/python/tests/test_parse_gc.py](packages/python/tests/test_parse_gc.py)
- [packages/python/tests/test_tlv_fast_paths.py](packages/python/tests/test_tlv_fast_paths.py)
- [packages/python/tests/test_vff_file_zip.py](packages/python/tests/test_vff_file_zip.py)
- [packages/python/tests/test_vff_geometry_records.py](packages/python/tests/test_vff_geometry_records.py)
- [packages/python/tests/test_vff_memory.py](packages/python/tests/test_vff_memory.py)
- [packages/typescript/src/edge-store.ts](packages/typescript/src/edge-store.ts)
- [packages/typescript/tests/bench/edge-store-bench.ts](packages/typescript/tests/bench/edge-store-bench.ts)
- [packages/typescript/tests/edge-store.test.ts](packages/typescript/tests/edge-store.test.ts)

</details>



## Purpose and Scope

OpenSKP processes large SketchUp `.skp` files (often ranging from tens to hundreds of megabytes) with strict memory ceilings and high parsing throughput. This wiki page documents the performance and memory optimization strategies implemented across the parser pipelines. Key topics include lazy Tag-Length-Value (TLV) iteration, exact-layout fast paths, packed geometry and edge stores, cyclic garbage collection pausing, and empirical benchmarking.

Sources: `packages/python/tests/test_tlv_fast_paths.py:1-9]`, `packages/typescript/src/edge-store.ts:1-32]()`

---

## Lazy TLV Iteration and Exact-Layout Fast Paths

Parsing modern VFF container files (`model.dat`) involves traversing deeply nested Tag-Length-Value trees. To avoid the memory overhead of constructing full node trees and intermediate Python/JS objects for every leaf record, OpenSKP employs lazy iteration and exact-layout fast paths (`[packages/python/src/openskp/_vff_records.py:1-6]()`).

Instead of parsing all nested sub-trees recursively during the initial file traversal, the parser extracts flat headers and defers payload materialization until specific entities are requested (`[packages/python/tests/test_tlv_fast_paths.py:91-104]()`). Furthermore, exact layout recognizers bypass general tree construction entirely for common geometry primitives (such as vertices `C409`, edges `B80B`, and faces `AC0D`) (`[packages/python/src/openskp/_vff_records.py:32-168]()`).

```mermaid
graph TD
    A["RawVFFBuffer"] --> B["_flat_headers"]
    B --> C{"Exact Layout Match?"}
    C -->|Yes| D["decode_record"]
    C -->|No| E["parse_tlv_recursive"]
    D --> F["_GeometryBuilder"]
    E --> F
    
    sub:CodeMapping["Code Entity Mapping"]
    G["Lazy TLV Reader"] -.-> B
    H["Fast Recognizer"] -.-> D
    I["Recursive Parser"] -.-> E
```
Sources: `packages/python/tests/test_tlv_fast_paths.py:91-104]`, `packages/python/src/openskp/_vff_records.py:32-168]()`

---

## Packed Geometry and Edge Stores

To minimize heap fragmentation and object-header overhead caused by dense dictionaries of small tuples, geometry data is packed into contiguous binary arrays (`[packages/python/src/openskp/_packed_geometry.py:1-7]()`, `[packages/typescript/src/edge-store.ts:1-32]()`).

### Python Packed Tables
In the Python reference implementation, completed VFF geometry tables are compacted into `_PackedTable` subclasses (`PackedVertices`, `PackedEdges`, `PackedFaces`) (`[packages/python/src/openskp/_packed_geometry.py:39-53]()`). Standard coordinate tuples and structured loop arrays are encoded into contiguous `bytearray` or `array` buffers (`[packages/python/src/openskp/_packed_geometry.py:54-184]()`). Exceptional or non-standard values are isolated in a lightweight fallback dictionary, preserving public mutability and API contract compatibility (`[packages/python/src/openskp/_packed_geometry.py:43-51]`, `[packages/python/src/openskp/_packed_geometry.py:58-64]()`).

### TypeScript Edge Stores
In the TypeScript port, edge endpoint representations shift from a sparse `Map<number, [v1, v2]>` (which imposes substantial object and hash-bucket overhead) to memory-efficient typed array stores (`[packages/typescript/src/edge-store.ts:1-32]()`). The engine provides three interchangeable storage implementations behind the `EdgeStore` interface (`[packages/typescript/src/edge-store.ts:38-54]()`):
- `MapEdgeStore`: Traditional `Map<id, index>` for compatibility (`[packages/typescript/src/edge-store.ts:170-182]()`).
- `SortedEdgeStore`: Sorted `Uint32Array` ids with binary search (`[packages/typescript/src/edge-store.ts:184-189]()`).
- `DenseEdgeStore`: An `Int32Array` indexed by `id - baseId` optimized for contiguous ID sequences.

```mermaid
graph TD
    A["EdgeStoreInterface"] --> B["MapEdgeStore"]
    A --> C["SortedEdgeStore"]
    A --> D["DenseEdgeStore"]
    B --> E["Map<number, number>"]
    C --> F["Uint32Array Ids + Binary Search"]
    D --> G["Int32Array Span-Indexed"]

    sub:CodeMapping["Store Architecture Mapping"]
    H["BaseEdgeStore"] -.-> A
    I["MapEdgeStore"] -.-> B
    J["SortedEdgeStore"] -.-> C
    K["DenseEdgeStore"] -.-> D
```
Sources: `packages/python/src/openskp/_packed_geometry.py:1-185]`, `packages/typescript/src/edge-store.ts:1-189]()`

---

## Garbage Collection and Buffer Lifecycle

Large-scale model ingestion generates millions of transient container nodes and byte slices. OpenSKP implements explicit lifecycle controls to prevent memory bloat and collector thrashing.

### GC Pausing During Parsing
During critical parsing operations in `SkpFile.parse()`, automatic cyclic garbage collection is temporarily disabled and subsequently restored to the caller's initial state (`[packages/python/tests/test_parse_gc.py:1-35]()`). This eliminates stop-the-world overhead while constructing transient parsing trees.

### Buffer Detachment
Once geometry is extracted from TLV nodes into structural builders, source binary buffers are detached (`_detach_tlv_payloads`) to release references to raw decompressed model segments (`[packages/python/tests/test_vff_memory.py:1-38]()`). Bounded checks also prevent accidental buffer duplication when parsing malformed dimension markers (`[packages/python/tests/test_vff_memory.py:40-48]()`).

Sources: `packages/python/tests/test_parse_gc.py:1-36]`, `packages/python/tests/test_vff_memory.py:1-49]()`

---

## Benchmarking and Empirical Evaluation

The performance impact of memory strategies is continuously verified using internal benchmarks (`[packages/typescript/tests/bench/edge-store-bench.ts:1-186]()`). For example, replacing standard Map-based edge storage with flat typed arrays reduces memory consumption per edge significantly while improving lookup latency in mesh reconstruction hot paths (`[packages/typescript/tests/bench/edge-store-bench.ts:58-101]`, `[packages/typescript/tests/bench/edge-store-bench.ts:110-154]()`).

Sources: `packages/typescript/tests/bench/edge-store-bench.ts:1-187]()`

---

# Page: Writing and Editing .skp Files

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

# Page: SkpBuilder Architecture

# SkpBuilder Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dart/lib/src/create.dart](packages/dart/lib/src/create.dart)
- [packages/dart/test/create_test.dart](packages/dart/test/create_test.dart)
- [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs](packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs)
- [packages/dotnet/OpenSkp.Tests/CreateTests.cs](packages/dotnet/OpenSkp.Tests/CreateTests.cs)
- [packages/dotnet/OpenSkp/Create.cs](packages/dotnet/OpenSkp/Create.cs)
- [packages/python/src/openskp/create.py](packages/python/src/openskp/create.py)
- [packages/python/src/openskp/edit.py](packages/python/src/openskp/edit.py)
- [packages/python/tests/test_create.py](packages/python/tests/test_create.py)
- [packages/python/tests/test_edit.py](packages/python/tests/test_edit.py)
- [packages/typescript/src/create.ts](packages/typescript/src/create.ts)
- [packages/typescript/tests/create.test.ts](packages/typescript/tests/create.test.ts)

</details>



## Purpose and Scope

`SkpBuilder` provides a from-scratch binary writer for legacy-format SketchUp `.skp` files (specifically version 17 MFC `CArchive` object streams) without linking against or calling any proprietary SketchUp SDK binaries at runtime [packages/python/src/openskp/create.py:1-11](). It operates by inverting the decoding protocol implemented in `openskp.legacy`, handling object serialization, slot allocation, persistent identifiers (`pids`), drawbase formatting, geometry deduplication, and the critical `0x7FFF` big-tag escape sequence [packages/python/src/openskp/create.py:1-11](). Because the complex header, material manager, and style/font structures of legacy `.skp` files are not synthesized from scratch, new files are constructed by splicing geometry into a bundled empty document template (`blank_v17.skp`) and patching shifted internal references [packages/python/src/openskp/create.py:77-86]().

Sources: [packages/python/src/openskp/create.py:1-11](), [packages/python/src/openskp/create.py:77-86]()

---

## ArchiveWriter and Slot Allocation

The serialization engine relies on `ArchiveWriter`, which manages the sequential emission of MFC `CArchive` stream records, class references, back-references, and primitive types. As objects are written into the document graph, they are assigned monotonically increasing slot indices. 

When an object has been serialized previously, `ArchiveWriter` emits a compact back-reference pointing to its assigned slot. If the slot index is below `0x7FFF`, it uses a 2-byte short encoding; otherwise, it triggers the big-tag escape protocol [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:9-27]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Data Modeling Space"]
        Model["User Model Data"] --> Builder["SkpBuilder API"]
        Builder --> Writer["ArchiveWriter Serialization"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Builder -->|calls| AddFace["SkpBuilder.add_face()"]
        AddFace -->|dedups| Dedup["Vertex/Edge Cache"]
        Dedup -->|writes slots| ArchiveWriter["ArchiveWriter"]
        ArchiveWriter -->|emits bytes| Buf["ByteArray Buffer"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Bridge from model construction to `ArchiveWriter` binary emission.*

Sources: [packages/python/src/openskp/create.py:1-11](), [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:9-27]()

---

## Object Identifiers (PIDs) and Drawbase Records

Every entity in a legacy SketchUp file carries a persistent identifier (`pid`) counter and must conform to specific drawbase record framing requirements. 

1. **PID Tracking**: A 32-bit unsigned integer PID counter precedes the material section and increments with every allocated entity to ensure uniqueness across model scopes [packages/typescript/src/create.ts:134-137]().
2. **Drawbase Records**: Geometry entities (faces, edges, curves) are wrapped in drawbase preambles that specify visibility, layer assignments, and material slots. Real desktop SketchUp strictly validates padding bytes and flag configurations in structures like `CLoop` and edge flags; failing to match these ground-truth expectations causes SketchUp to reject the file on load [packages/python/tests/test_create.py:1-14]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Entity Semantics"]
        Face["Polygon Face"] --> Material["Material Binding"]
        Face --> Layer["Layer Assignment"]
    end

    subgraph CodeEntitySpace["Binary Structure"]
        Material -->|assigns slot| MatSlot["Material Slot ID"]
        Layer -->|assigns slot| LayerSlot["Layer Slot ID"]
        MatSlot --> ArchiveWriter["ArchiveWriter.Backref()"]
        LayerSlot --> ArchiveWriter
        ArchiveWriter --> PID["PID Counter Increment"]
        PID --> Drawbase["Drawbase Record Framing"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Mapping entity properties to `ArchiveWriter` slots and drawbase records.*

Sources: [packages/python/src/openskp/create.py:1-11](), [packages/python/tests/test_create.py:1-14](), [packages/typescript/src/create.ts:134-137]()

---

## Class Refs and Geometry Deduplication

To maintain topological validity and compactness, `SkpBuilder` deduplicates vertices and edges automatically wherever coordinates coincide exactly [packages/python/src/openskp/create.py:13-21]().

* **Vertex Deduplication**: Coordinates are tracked using coordinate tuples as map keys (`Map<Point3, int>` in Dart/TS, `dict` in Python), mapping unique 3D positions to archive slots [packages/dart/lib/src/create.dart:62-67]().
* **Edge Deduplication**: Directed edge pairs between shared vertices are tracked so that adjacent faces share physical edge entities rather than duplicating geometry topology [packages/python/tests/test_create.py:158-166]().
* **Class References**: Frequently serialized class names are cached with their corresponding class slot IDs, allowing `ArchiveWriter.NewOfKnownClass()` to emit optimized class references [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:51-56]().

Sources: [packages/python/src/openskp/create.py:13-21](), [packages/python/tests/test_create.py:158-166](), [packages/dart/lib/src/create.dart:62-67](), [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:51-56]()

---

## The 0x7FFF Big-Tag Escape Protocol

A slot index of exactly `0x7FFF` (`32767`) is unrepresentable in the standard 2-byte short form because it collides with reserved marker values in MFC `CArchive` streams [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:9-27]().

* **Back-ref Collision**: A plain back-ref of `0x7FFF` is byte-identical to the big-tag escape marker itself (`0xFF, 0x7F`), which would cause `Archive.ReadObject` to consume subsequent unrelated bytes as a slot ID [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:9-18]().
* **Class-ref Collision**: A class-ref of `0x7FFF` sets `0x8000 | 0x7FFF == 0xFFFF`, which collides with the "new class declaration" marker [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:19-27]().

When a slot reaches or exceeds `0x7FFF`, the writer emits the 6-byte big-tag escape sequence (`0xFF, 0x7F` followed by a 32-bit integer) [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:39-48]().

```
Short Form (slot < 0x7FFF):  [ LE Low Byte ] [ LE High Byte ]
Big-Tag Escape (slot >= 0x7FFF): [ 0xFF ] [ 0x7F ] [ U32 LE Slot Value ]
```

Sources: [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:9-27](), [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:39-48]()

---

## Scaffold Splicing and Tail Patching

Because the model header, material manager, and style/font manager regions are complex and largely undocumented, new `.skp` files are initialized using an embedded minimal template (`blank_v17.skp`) [packages/python/src/openskp/create.py:77-86]().

* **SHA Verification**: Ports verify the embedded scaffold integrity against a known SHA-256 hash before use [packages/dart/lib/src/create.dart:115-116]().
* **Tail Ref Shifting**: When new geometry, materials, or layers are inserted before the undecoded document tail, internal absolute references within the tail region are shifted by the exact byte growth using `TAIL_REF_POSITIONS` [packages/python/src/openskp/create.py:77-86](), [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:77-84]().
* **Camera Patching**: The scaffold's default camera is patched post-load to establish the standard isometric view [packages/typescript/src/create.ts:112-128]().

Sources: [packages/python/src/openskp/create.py:77-86](), [packages/typescript/src/create.ts:112-128](), [packages/dart/lib/src/create.dart:115-116](), [packages/dotnet/OpenSkp.Tests/CreateSlotBoundaryTests.cs:77-84]()

---

## Replay and Editing Pipeline (`open_existing`)

To modify an existing legacy `.skp` file, `openskp.edit` parses the file fully using `openskp.legacy` and replays its contents back through `SkpBuilder` [packages/python/src/openskp/edit.py:1-18]().

* **Replay Mechanics**: Materials, layers, component definitions, and root geometry are extracted from the `SkpFile` abstract syntax tree and recreated sequentially via the writer API [packages/python/src/openskp/edit.py:90-95]().
* **Lookup Accessors**: Replayed builders expose `materials_by_name`, `layers_by_name`, and definition lookup dictionaries so callers can reference existing assets when appending new geometry [packages/python/src/openskp/edit.py:99-118]().

Sources: [packages/python/src/openskp/edit.py:1-18](), [packages/python/src/openskp/edit.py:90-118]()

---

# Page: Blank v17 Scaffold and Tail Patching

# Blank v17 Scaffold and Tail Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cpp/src/scaffold_blank_v17.hpp](packages/cpp/src/scaffold_blank_v17.hpp)
- [packages/dart/test/fixtures/blank_v17.skp](packages/dart/test/fixtures/blank_v17.skp)
- [packages/dart/test/fixtures/single_material_v17.skp](packages/dart/test/fixtures/single_material_v17.skp)
- [packages/dart/test/legacy_single_material_test.dart](packages/dart/test/legacy_single_material_test.dart)
- [packages/python/tests/fixtures/blank_v17.skp](packages/python/tests/fixtures/blank_v17.skp)
- [packages/python/tests/fixtures/single_material_v17.skp](packages/python/tests/fixtures/single_material_v17.skp)
- [packages/python/tests/test_legacy_single_material.py](packages/python/tests/test_legacy_single_material.py)
- [packages/typescript/src/edit.ts](packages/typescript/src/edit.ts)
- [packages/typescript/src/scaffold.ts](packages/typescript/src/scaffold.ts)
- [packages/typescript/tests/edit.test.ts](packages/typescript/tests/edit.test.ts)

</details>



## Purpose and Scope
This page details the implementation of the embedded legacy v17 empty-document scaffold (`blank_v17.skp`) used by OpenSKP writer ports. Because synthesizing the complex MFC `CArchive` header, material manager, style manager, and font management structures from scratch is error-prone, OpenSKP builds new `.skp` files by splicing generated geometry and definitions directly into a minimal, official, SDK-authored empty document template. This mechanism encompasses SHA-256 integrity verification, absolute/relative slot recalculation, tail reference shifting (`TAIL_REF_POSITIONS`), and camera/property patching.

Sources: `[packages/typescript/src/scaffold.ts:1-31](), [packages/cpp/src/scaffold_blank_v17.hpp:1-12]()`

---

## 1. The Role and Origin of `blank_v17.skp`
Every legacy `.skp` file (SketchUp 2013–2020) carries a prologue containing system definitions (such as `Layer0`, Arial and Tahoma font references, default styles, and rendering options) that OpenSKP preserves byte-for-byte. Rather than reverse-engineering the complete serialization logic for these boilerplate structures, the project embeds an official blank document generated via Trimble's SketchUp SDK (`SUModelCreate` followed immediately by `SUModelSaveToFileWithVersion`) `[packages/typescript/src/scaffold.ts:18-25]()`.

The template is compact (5796 bytes) and contains no user or client data `[packages/cpp/src/scaffold_blank_v17.hpp:18](), [packages/typescript/src/scaffold.ts:22-26]()`. It serves as the baseline target into which `SkpBuilder` injects materials, layers, component definitions, and root geometry.

```mermaid
graph TD
    A["OfficialSketchUpSDK"] -->|SUModelCreate| B["BlankModel"]
    B -->|SUModelSaveToFileWithVersion| C["blank_v17.skp"]
    C -->|EmbeddedAsBytes| D["kScaffoldBlankV17"]
    C -->|EmbeddedAsBase64| E["SCAFFOLD_BASE64"]
    D -->|CppPort| F["SkpBuilder"]
    E -->|TypeScriptPort| F
```
Sources: `[packages/cpp/src/scaffold_blank_v17.hpp:1-20](), [packages/typescript/src/scaffold.ts:18-60]()`

---

## 2. Embedding Mechanisms and SHA-256 Verification
Cross-language parity requires that the identical binary scaffold is available in Python, TypeScript, C++, .NET, and Dart:
* **Python**: Bundled as a standalone binary resource under `openskp/_scaffold/blank_v17.skp` and loaded dynamically via `importlib.resources` `[packages/typescript/src/scaffold.ts:32-34]()`.
* **TypeScript**: Embedded directly as a Base64-encoded string constant (`SCAFFOLD_BASE64`) to support both Node.js and browser environments without requiring external binary asset loading pipelines `[packages/typescript/src/scaffold.ts:32-38]()`.
* **C++**: Hardcoded as a static `unsigned char` array (`kScaffoldBlankV17`) of length `5796` (`kScaffoldBlankV17Size`) in `scaffold_blank_v17.hpp` `[packages/cpp/src/scaffold_blank_v17.hpp:18-20]()`.
* **Dart & .NET**: Bundled into test fixtures and assembly resources, verified via SHA-256 checksum tests during test suite initialization `[packages/typescript/src/scaffold.ts:26-30]()`.

```mermaid
graph TD
    A["blank_v17.skp"] -->|PythonReader| B["_load_scaffold"]
    A -->|TypeScriptPacker| C["SCAFFOLD_BASE64"]
    A -->|CppHeaderGenerator| D["kScaffoldBlankV17"]
    B --> E["Sha256Verification"]
    C --> E
    D --> E
    E --> F["SkpBuilder"]
```
Sources: `[packages/cpp/src/scaffold_blank_v17.hpp:1-20](), [packages/typescript/src/scaffold.ts:32-60]()`

---

## 3. Tail Reference Shifting and Offset Patching
When `SkpBuilder` inserts new records (such as custom `CMaterial` instances, `CLayer` entries, or `CComponentDefinition` blocks) into the scaffold, the byte offsets of subsequent structures shift. 

To maintain valid internal consistency within the MFC `CArchive` stream, OpenSKP tracks a curated array of byte offsets known as `TAIL_REF_POSITIONS` `[packages/typescript/src/scaffold.ts:11-17]()`. When new records are spliced into the material or definition manager slots, the offsets cataloged in `TAIL_REF_POSITIONS` are dynamically recalculated and rewritten with delta offsets.

Offset constants (such as `MATERIAL_INSERT_POS`, `BASE`, and `LAYER_COUNT_POS`) are derived empirically by running the bootstrap parser against the pinned `blank_v17.skp` fixture. Hardcoding these empirically verified constants avoids recursive bootstrap probing overhead while guaranteeing correct serialization layout `[packages/typescript/src/scaffold.ts:40-54]()`.

Sources: `[packages/typescript/src/scaffold.ts:9-55]()`

---

## 4. Camera Patching and Existing File Replay (`openExisting`)
When editing existing legacy `.skp` files via `openExisting()`, the reader parses the input file into an `SkpModel` intermediate, extracting camera parameters, active layers, materials, and definitions `[packages/typescript/src/edit.ts:1-128]()`. 

Rather than modifying an arbitrary binary file in place—which SketchUp itself does not support due to full re-serialization requirements—`openExisting()` instantiates a fresh builder targeting the `blank_v17.skp` scaffold and replays all extracted elements (`addMaterial`, `addLayer`, `addComponentDefinition`, and root geometry) into it `[packages/typescript/src/edit.ts:1-38]()`. Camera viewpoints, rendering options, and model property flags stored in the scaffold's `CCamera` and `ModelProperties` records are patched during this replay pipeline to match the source file's state.

Sources: `[packages/typescript/src/edit.ts:1-135](), [packages/typescript/tests/edit.test.ts:29-76]()`

---

# Page: Editing Existing Files (open_existing)

# Editing Existing Files (open_existing)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cpp/include/openskp/edit.hpp](packages/cpp/include/openskp/edit.hpp)
- [packages/cpp/include/openskp/openskp.hpp](packages/cpp/include/openskp/openskp.hpp)
- [packages/cpp/src/edit.cpp](packages/cpp/src/edit.cpp)
- [packages/cpp/tests/edit_test.cpp](packages/cpp/tests/edit_test.cpp)
- [packages/dart/lib/openskp.dart](packages/dart/lib/openskp.dart)
- [packages/dart/lib/src/edit.dart](packages/dart/lib/src/edit.dart)
- [packages/python/src/openskp/create.py](packages/python/src/openskp/create.py)
- [packages/python/src/openskp/edit.py](packages/python/src/openskp/edit.py)
- [packages/python/tests/test_create.py](packages/python/tests/test_create.py)
- [packages/python/tests/test_edit.py](packages/python/tests/test_edit.py)

</details>



This page details the implementation, architecture, and constraints of the `open_existing` subsystem (`openskp.edit` in Python, `openskp::open_existing` in C++, and equivalents in .NET and Dart). 

Because SketchUp files do not support append-only updates—SketchUp completely re-serializes documents upon saving—OpenSKP cannot patch an existing file in place. Instead, `open_existing` fully parses an input file using the project's internal reader (`openskp.legacy` / `parser.hpp`) and *replays* its contents through the pure-binary `SkpBuilder` writer (`openskp.create`), producing a clean, freshly generated output file with equivalent structure and geometry [packages/python/src/openskp/edit.py:1-18](), [packages/cpp/include/openskp/edit.hpp:8-19]().

---

## 1. Replay Pipeline Architecture

The `open_existing` entrypoint performs a series of sequential conversion passes. It enforces that input files are strictly legacy-format (`.skp` files from SketchUp 2013 to 2020), as modern VFF (SketchUp 2021+) containers cannot be written by the legacy v17 writer [packages/python/src/openskp/edit.py:41-43](), [packages/dart/lib/src/edit.dart:96-108]().

### Pipeline Execution Flow

```mermaid
graph TD
    A["Input File path"] --> B["Legacy Header Check legacy.is_legacy()"]
    B -->|Invalid| C[SkpWriteError]
    B -->|Valid| D["Full Parse SkpFile.parse() -> SkpModel"]
    D --> E["Material Replay _replayMaterials()"]
    E --> F["Layer Replay addLayer()"]
    F --> G["Definition Ordering _definitionOrder()"]
    G --> H["Body & Instance Replay _replayBody()"]
    H --> I["OpenExistingResult { builder, warnings, definitions }"]

    subgraph "Code Entity Space"
        B
        D
        E
        F
        G
        H
        I
    end
    
    subgraph "Natural Language Space"
        A -->|"File path"| B
        C -->|"Reject non-legacy"| A
        I -->|"Rebuilt Builder"| J["Modified Geometry / Save"]
    end
```
*Sources: [packages/python/src/openskp/edit.py:90-127]*, [packages/dart/lib/src/edit.dart:96-140]*

---

## 2. Definition Ordering and Topological Dependencies

SketchUp legacy binary streams require that component definitions and nested sub-components be written *before* any parent definition or root-level instance references them. If a parent component contains child component instances (e.g., a "Car" containing "Wheel" instances), the child definition must be fully constructed and closed prior to the parent's definition opening [packages/python/tests/test_edit.py:104-117]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        A["SkpModel.definitions"] --> B["_definitionOrder()"]
        B --> C["ComponentDefinitionBuilder Wheel"]
        C --> D["ComponentDefinitionBuilder Car"]
        D --> E["SkpBuilder.add_instance()"]
    end
```
*Sources: [packages/python/src/openskp/edit.py:120-150]*, [packages/dart/lib/src/edit.dart:123-140]*

The ordering pass inspects component dependency graphs to linearize creation order, preventing forward-reference errors in the legacy binary writer.

---

## 3. Warnings and Known Fidelity Gaps

Because `open_existing` translates a high-level `SkpModel` graph back into writer commands (`SkpBuilder`), certain complex or ephemeral features cannot be reproduced with 100% byte-for-byte fidelity. Any un-reproducible feature encountered during parsing emits a descriptive warning string added to the returned warnings collection [packages/python/src/openskp/edit.py:111-113](), [packages/cpp/include/openskp/edit.hpp:64-65]().

| Feature / Attribute | Replay Behavior | Warning Emitted? |
| :--- | :--- | :--- |
| **Groups vs. Components** | Replayed as standard component instances. Outliner no longer flags them as "Group". | Yes (Implicit structural shift) |
| **Projected / Draped Textures** | Falls back to default planar projection mapping. | Yes |
| **Colorized / Tinted Materials** | Replayed using base texture bytes; color tint is dropped. | Yes (`material 'X': colorized tint not reproduced`) |
| **Section Planes & Dimensions** | Entities are dropped entirely during `_replay_body`. | Yes |
| **Curves and Arcs (`CCurve`)** | Grouping metadata is lost; replayed as standard straight-edged faces. | Yes |
| **Per-edge Soft/Smooth flags** | Approximated uniformly per-face rather than per-edge. | Yes |

*Sources: [packages/python/src/openskp/edit.py:37-76]*, [packages/cpp/include/openskp/edit.hpp:34-63]*

---

## 4. Round-Trip Fidelity Testing

To guarantee that files processed through `open_existing` remain valid and stable, test suites verify round-trip consistency across Python and C++ [packages/python/tests/test_edit.py:33-68](), [packages/cpp/tests/edit_test.cpp:38-77](). 

```mermaid
graph TD
    subgraph "Test Suite Architecture"
        A["Original SkpBuilder"] -->|save| B["source.skp"]
        B -->|open_existing| C["Rebuilt SkpBuilder"]
        C -->|to_bytes| D["rebuilt.skp"]
        D -->|SkpFile.parse| E["Re-parsed SkpModel"]
        E -->|Assert Entity Counts & Matrices| F["Pass / Fail"]
    end
```
*Sources: [packages/python/tests/test_edit.py:42-68]*, [packages/cpp/tests/edit_test.cpp:38-77]*

Tests explicitly assert that material counts, layer visibility states, transform translation matrices, and empty component/instance names are preserved accurately through the round-trip pipeline [packages/python/tests/test_edit.py:69-126]*, [packages/cpp/tests/edit_test.cpp:79-163]*.

---

## Sources
- [packages/python/src/openskp/edit.py]()
- [packages/cpp/src/edit.cpp]()
- [packages/cpp/include/openskp/edit.hpp]()
- [packages/dart/lib/src/edit.dart]()
- [packages/python/tests/test_edit.py]()
- [packages/cpp/tests/edit_test.cpp]()

---

# Page: Annotations, Images and Construction Entities

# Annotations, Images and Construction Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dart/test/writer_annotations_test.dart](packages/dart/test/writer_annotations_test.dart)
- [packages/dotnet/OpenSkp.Tests/WriterAnnotationsTests.cs](packages/dotnet/OpenSkp.Tests/WriterAnnotationsTests.cs)
- [packages/typescript/tests/fixtures/legacy_annotations.skp](packages/typescript/tests/fixtures/legacy_annotations.skp)
- [packages/typescript/tests/section-plane-text-dimension.test.ts](packages/typescript/tests/section-plane-text-dimension.test.ts)
- [packages/typescript/tests/writer-annotations.test.ts](packages/typescript/tests/writer-annotations.test.ts)

</details>



## Purpose and Scope

This section covers the serialization, parsing, and data model representation of non-geometry architectural entities in OpenSKP: section planes, dimensions, text callouts, construction lines, construction points, and image/bitmap assets. These entities reside within the legacy MFC `CArchive` format layer (v17 scaffold) and are exposed symmetrically across all language ports (`SkpBuilder` write APIs and `ModelRoot` read APIs). 

Maintaining robust parity across these entities requires precise handling of MFC class references, shared resource slot allocation (such as `CSkFont` embedding), and vector normalization.

Sources: [packages/typescript/tests/writer-annotations.test.ts:1-20](), [packages/typescript/tests/section-plane-text-dimension.test.ts:6-23]()

---

## Entity Taxonomy and MFC Class Mappings

SketchUp legacy `.skp` files encode annotations and construction elements as discrete MFC class instances within the root archive map. The serialization subsystem maps high-level builder calls and model properties to specific MFC class tokens (`C...`):

| Entity Type | MFC Class Reference | Description |
| :--- | :--- | :--- |
| Section Plane | `CSectionPlane` | Infinitely extending clipping planes defined by a 4-coefficient plane equation $(A, B, C, D)$ and hidden state flags. |
| Text Callout | `CText` | Screen- or model-anchored text strings referencing embedded font descriptors (`CSkFont`). |
| Linear Dimension | `CDimensionLinear` | Measurement annotations between two points, sharing font and style references. |
| Construction Point | `CConstructionPoint` | Point helper geometry defined by a 3D position vector. |
| Construction Line | `CConstructionLine` | Bounded or unbounded construction guides defined by a base point and either a direction vector or a second point. |
| Raster Image / Watermark | `CImage`, `CDib`, `CBackgroundWatermark` | Embedded bitmap textures or background project images. |

Sources: [packages/typescript/tests/fixtures/legacy_annotations.skp:1-10](), [packages/typescript/tests/writer-annotations.test.ts:6-18]()

---

## Writer Architecture & Input Validation

The `SkpBuilder` implementation across Python, TypeScript, .NET, and Dart serializes annotations by writing tagged MFC records into the archive stream. Because certain heavy structures like `CSkFont` must not be duplicated per annotation, the writer tracks allocated slot indices to back-reference shared resources.

### Input Constraints and Normalization

1. **Section Planes**: The input normal vector is validated against zero-length inputs and normalized prior to computing the plane distance coefficient ($D$). If a non-unit normal is supplied, it is scaled to unit length, and $D$ is adjusted accordingly.
2. **Construction Lines**: Builders enforce that exactly one of `point2` or `direction` is specified. Supplying neither or both raises an `SkpWriteError` (`SkpWriteException` in .NET).

```mermaid
graph TD
    A["SkpBuilder.AddSectionPlane"] --> B{"IsZeroVector(normal)"}
    B -- Yes --> C["Throw SkpWriteError"]
    B -- No --> D["Normalize Vector"]
    D --> E["Compute Plane Equation A,B,C,D"]
    E --> F["Serialize CSectionPlane Record"]
    
    G["SkpBuilder.AddConstructionLine"] --> H{"Has point2 XOR direction?"}
    H -- No --> I["Throw SkpWriteError"]
    H -- Yes --> J["Serialize CConstructionLine Record"]

    style A fill:none,stroke:none
    style G fill:none,stroke:none
```

Sources: [packages/typescript/tests/writer-annotations.test.ts:32-133](), [packages/dotnet/OpenSkp.Tests/WriterAnnotationsTests.cs:50-157]()

---

## Reader Pipeline and Historical Bug Fixes

Early versions of the OpenSKP legacy readers (`legacy.ts`, `legacy.dart`, `Legacy.cs`) suffered from data-discard bugs where record headers for construction entities and section planes were recognized, but their internal payload buffers (such as plane coefficients or ray start/end points) were parsed into local variables and dropped. This resulted in silent fallbacks (e.g., hardcoded `[0, 0, 1, 0]` planes).

### Data Flow for Annotation Reading

```mermaid
graph TD
    A["SkpFile.Parse / parseSkp"] --> B["Legacy Archive Stream"]
    B --> C{"Encounter Class Token"}
    C -- "CSectionPlane" --> D["Read 4 Doubles A,B,C,D & Flags"]
    C -- "CConstructionLine" --> ReadLine["Read Point, Direction, Start, End"]
    C -- "CText" --> ReadText["Read String, Position, CSkFont Ref"]
    C -- "CDimensionLinear" --> ReadDim["Read Extents & CSkFont Ref"]
    
    D --> E["ModelRoot.SectionPlanes"]
    ReadLine --> F["ModelRoot.ConstructionLines"]
    ReadText --> G["ModelRoot.Texts"]
    ReadDim --> H["ModelRoot.Dimensions"]

    style A fill:none,stroke:none
    style B fill:none,stroke:none
```

Sources: [packages/typescript/tests/section-plane-text-dimension.test.ts:6-52](), [packages/typescript/tests/writer-annotations.test.ts:11-18]()

---

## Shared Font Resource Management

Text and dimension entities require typography definitions wrapped in `CSkFont` blocks (e.g., referencing "Tahoma" or "Arial" fonts, point sizes, and style flags). To maintain archive integrity and prevent slot exhaustion or corruption, the writer embeds the `CSkFont` payload inline on the *first* entity creation that requires it, and emits archive back-references for all subsequent entities.

```mermaid
sequenceDiagram
    participant User as "SkpBuilder"
    participant Archive as "ArchiveWriter"
    participant Font as "CSkFont Slot"

    User->>Archive: AddDimension(...)
    Archive->>Font: Check Font Cache
    Font-->>Archive: Miss (Allocate Slot 12)
    Archive->>Archive: Write Inline CSkFont Payload
    
    User->>Archive: AddDimension(...)
    Archive->>Font: Check Font Cache
    Font-->>Archive: Hit (Reuse Slot 12)
    Archive->>Archive: Write Back-Reference Pointer
    
    User->>Archive: AddText(...)
    Archive->>Font: Check Font Cache
    Font-->>Archive: Hit (Reuse Slot 12)
    Archive->>Archive: Write Back-Reference Pointer
```

Sources: [packages/typescript/tests/writer-annotations.test.ts:68-83](), [packages/dotnet/OpenSkp.Tests/WriterAnnotationsTests.cs:69-90]()

---

# Page: Export and Conversion

# Export and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dotnet/OpenSkp/InstancedGlb.cs](packages/dotnet/OpenSkp/InstancedGlb.cs)
- [packages/python/src/openskp/_curves.py](packages/python/src/openskp/_curves.py)
- [packages/python/src/openskp/export/glb.py](packages/python/src/openskp/export/glb.py)
- [packages/python/src/openskp/export/instanced_glb.py](packages/python/src/openskp/export/instanced_glb.py)
- [packages/python/src/openskp/export/json_export.py](packages/python/src/openskp/export/json_export.py)
- [packages/python/tests/test_instanced_scene.py](packages/python/tests/test_instanced_scene.py)
- [packages/typescript/tests/json-export.test.ts](packages/typescript/tests/json-export.test.ts)

</details>



The export subsystem in OpenSKP transforms parsed SketchUp models (`SkpModel`) and baked scenes into standard 3D graphics, CAD, BIM, and data interchange formats. It acts as the bridge between internal binary/TLV structures and external industry standards, maintaining cross-language parity across Python, TypeScript, .NET, C++, and Rust [packages/python/src/openskp/export/glb.py:1-29]().

```mermaid
graph TD
    A["SkpFile"] --> B["SkpModel"]
    B --> C["Scene / InstancedScene"]
    C --> D["glb.py / instanced_glb.py"]
    C --> E["json_export.py"]
    C --> F["BIM / CAD Exporters"]
    D --> G["Output .glb"]
    E --> H["Output .json"]
    F --> I["Output .ifc / .obj / .stl"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [packages/python/src/openskp/export/glb.py:1-29](), [packages/python/src/openskp/export/json_export.py:1-32]()*

---

## 5.1. glTF/GLB Export

The glTF 2.0 export pipeline supports both baked [packages/python/src/openskp/export/glb.py:1-29]() and instanced binary GLB generation [packages/python/src/openskp/export/instanced_glb.py:1-26](). By building directly on top of shared scene representation layers like `build_scene()` and `build_instanced_scene()`, the exporters guarantee consistent material handling, PBR factors, and coordinate system conventions without redundant geometric processing. Textures can optionally be embedded using image decoding runtimes (such as Pillow in Python) [packages/python/src/openskp/export/glb.py:45-59]().

For details, see [glTF/GLB Export](#5.1).

```mermaid
graph TD
    SubScene["build_scene()"] --> GlbPy["export/glb.py"]
    SubInst["build_instanced_scene()"] --> InstGlbPy["export/instanced_glb.py"]
    InstGlbPy --> Trimesh["trimesh.Scene"]
    GlbPy --> Trimesh
    Trimesh --> TargetGLB["Binary .glb File"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [packages/python/src/openskp/export/glb.py:1-29](), [packages/python/src/openskp/export/instanced_glb.py:1-26]() *

---

## 5.2. Mesh and CAD Exporters (OBJ, STL, PLY, DXF)

OpenSKP provides lightweight exporters for traditional mesh and CAD formats. These handle vertex deduplication, polygon triangulation, normal generation, and unit conversions (such as converting internal metric or inch representations to millimetres or metres depending on format specifications). Material color assignments and texture coordinates are translated where the target format permits.

For details, see [Mesh and CAD Exporters (OBJ, STL, PLY, DXF)](#5.2).

---

## 5.3. BIM Export: IFC4 and Fragments

For Building Information Modeling (BIM) workflows, OpenSKP converts SketchUp hierarchies into IFC4 STEP files and ThatOpen Fragments (`.frag`) structures via FlatBuffers. This maps SketchUp components, layers, and attribute dictionaries to valid IFC entities (e.g., `IfcProduct`, `IfcBuildingElementProxy`) and preserves instance trees for spatial coordination.

For details, see [BIM Export: IFC4 and Fragments](#5.3).

---

## 5.4. JSON Export and Code Generation

The JSON export subsystem serializes the complete parsed model structure—including definitions, vertex/edge/face arrays, layers, materials, and optional resolved scene hierarchies—into a canonical, cross-language JSON schema [packages/python/src/openskp/export/json_export.py:1-32](). Additionally, it supports code generation routines (`to_python_code`, `ToCSharpCode`) to emit reproducible procedural build scripts from existing models.

For details, see [JSON Export and Code Generation](#5.4).

```mermaid
graph TD
    Model["SkpModel"] --> JsonExp["json_export.py to_dict()"]
    Scene["Scene / InstanceNode"] --> JsonExp
    JsonExp --> CanonicalJSON["Canonical JSON Schema"]
    Model --> Codegen["Transcript Generators"]
    Codegen --> PythonCode["to_python_code()"]
    Codegen --> CSharpCode["ToCSharpCode()"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [packages/python/src/openskp/export/json_export.py:1-135]() *

---

# Page: glTF/GLB Export

# glTF/GLB Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cpp/include/openskp/glb.hpp](packages/cpp/include/openskp/glb.hpp)
- [packages/cpp/include/openskp/instanced_scene.hpp](packages/cpp/include/openskp/instanced_scene.hpp)
- [packages/cpp/include/openskp/scene.hpp](packages/cpp/include/openskp/scene.hpp)
- [packages/cpp/src/glb.cpp](packages/cpp/src/glb.cpp)
- [packages/cpp/src/instanced_scene.cpp](packages/cpp/src/instanced_scene.cpp)
- [packages/cpp/src/scene.cpp](packages/cpp/src/scene.cpp)
- [packages/cpp/tests/glb_test.cpp](packages/cpp/tests/glb_test.cpp)
- [packages/cpp/tests/glb_textures_test.cpp](packages/cpp/tests/glb_textures_test.cpp)
- [packages/cpp/tests/scene_test.cpp](packages/cpp/tests/scene_test.cpp)
- [packages/dart/lib/src/glb.dart](packages/dart/lib/src/glb.dart)
- [packages/dart/test/glb_test.dart](packages/dart/test/glb_test.dart)
- [packages/dart/test/glb_textures_test.dart](packages/dart/test/glb_textures_test.dart)
- [packages/dotnet/OpenSkp.Tests/GlbTests.cs](packages/dotnet/OpenSkp.Tests/GlbTests.cs)
- [packages/dotnet/OpenSkp.Tests/GlbTexturesTests.cs](packages/dotnet/OpenSkp.Tests/GlbTexturesTests.cs)
- [packages/dotnet/OpenSkp/Glb.cs](packages/dotnet/OpenSkp/Glb.cs)
- [packages/dotnet/OpenSkp/InstancedGlb.cs](packages/dotnet/OpenSkp/InstancedGlb.cs)
- [packages/python/src/openskp/_curves.py](packages/python/src/openskp/_curves.py)
- [packages/python/src/openskp/export/glb.py](packages/python/src/openskp/export/glb.py)
- [packages/python/src/openskp/export/instanced_glb.py](packages/python/src/openskp/export/instanced_glb.py)
- [packages/python/src/openskp/export/json_export.py](packages/python/src/openskp/export/json_export.py)
- [packages/python/tests/test_instanced_scene.py](packages/python/tests/test_instanced_scene.py)
- [packages/typescript/tests/json-export.test.ts](packages/typescript/tests/json-export.test.ts)

</details>



## Purpose and Scope

The glTF/GLB export subsystem provides binary glTF 2.0 (`.glb`) serialization for parsed SketchUp models across all OpenSKP language ports (Python, TypeScript, C++, .NET, and Dart). It supports two distinct export modes:
1. **Standard (Baked) GLB Export**: Flattens all component and group hierarchies into world-space vertex, normal, UV, and index buffers [packages/cpp/include/openskp/scene.hpp:43-60(), packages/python/src/openskp/export/glb.py:143-170()].
2. **Instanced GLB Export**: Preserves SketchUp's component/group instancing trees, mapping unique geometry to reusable mesh resources referenced by a transform node graph [packages/python/src/openskp/export/instanced_glb.py:1-16(), packages/cpp/src/instanced_scene.cpp:106-113()].

This page details the underlying scene baking architecture, the serialization engines (including `trimesh` integration in Python/TypeScript, bundled `tiny_gltf` in C++, and dependency-free writers in Dart and .NET), PBR material properties, alpha modes, and texture deduplication/embedding strategies.

Sources: `packages/python/src/openskp/export/glb.py:1-29()`, `packages/python/src/openskp/export/instanced_glb.py:1-26()`, `packages/cpp/include/openskp/scene.hpp:43-60()`.

---

## 1. Scene Baking and Hierarchy Resolution

Before serialization, a parsed `SkpFile` or `SkpModel` must be transformed into a renderable scene structure via `build_scene()` (baked) or `build_instanced_scene()` (instanced) [packages/python/src/openskp/export/glb.py:3-5(), packages/python/src/openskp/export/instanced_glb.py:4-8()]. 

The scene builder walks the instance definition tree, handles coordinate system conversions (SketchUp inches/Z-up to glTF meters/Y-up), triangulates faces, generates UV coordinates via face-plane projection or UV transforms, and groups faces by material properties [packages/cpp/src/scene.cpp:43-144()].

```mermaid
graph TD
    SkpFile["SkpFile.open()"] --> Parse["SkpFile.parse()"]
    Parse --> Model["SkpModel"]
    Model --> BuildScene["build_scene() / build_instanced_scene()"]
    BuildScene --> SceneObj["Scene / InstancedScene"]
    SceneObj --> Prim["GlbPrimitives & GltfMaterials"]
    SceneObj --> Tex["SceneTextures"]
```
Sources: `packages/python/src/openskp/export/glb.py:3-29()`, `packages/cpp/include/openskp/scene.hpp:91-105()`.

---

## 2. Exporter Architecture and Serialization Engines

Different language runtimes employ tailored strategies to generate valid binary glTF 2.0 files while maintaining cross-language feature parity.

### Python and TypeScript (`trimesh`-backed)
The Python and TypeScript exporters delegate binary serialization and container packaging to `trimesh` [packages/python/src/openskp/export/glb.py:3-6(), packages/python/src/openskp/export/instanced_glb.py:9-16()]. They construct `trimesh.Trimesh` objects from `GlbPrimitive` data arrays (disabling automatic post-construction vertex merging via `process=False` to preserve UV splits) and serialize the resulting scene via `trimesh.Scene` [packages/python/src/openskp/export/glb.py:61-110()].

### C++ (`tiny_gltf`-backed)
The C++ port embeds `tiny_gltf` to validate and serialize `Scene` structures directly into binary `.glb` buffers [packages/cpp/src/glb.cpp:12-19(), packages/cpp/src/glb.cpp:165-175()]. It performs rigorous validation checks on geometry limits, finite floating-point values, accessor indices, and buffer alignment [packages/cpp/src/glb.cpp:98-163()].

### Dart and .NET (Dependency-Free Writers)
The Dart (`packages/dart/lib/src/glb.dart`) and .NET (`packages/dotnet/OpenSkp/Glb.cs`) ports implement zero-dependency binary GLB writers [packages/dart/lib/src/glb.dart:12-25(), packages/dotnet/OpenSkp/Glb.cs:135-140()]. They pack accessor data, buffer views, and JSON chunks into compliant little-endian byte streams adhering to the 4GB GLB specification limit [packages/dart/lib/src/glb.dart:7-11(), packages/dotnet/OpenSkp/Glb.cs:154-158()].

```mermaid
graph TD
    SceneData["Scene Struct"] --> Val["Validation Check"]
    Val --> JSON["Construct JSON Chunk (Accessors, Materials, Nodes)"]
    Val --> Bin["Pack Binary Buffer (Positions, Normals, UVs, Indices)"]
    JSON --> Align["Align to 4-Byte Boundaries"]
    Bin --> Align
    Align --> WriteGLB["Emit .glb File / ByteArray"]
```
Sources: `packages/python/src/openskp/export/glb.py:61-110()`, `packages/cpp/src/glb.cpp:98-175()`, `packages/dart/lib/src/glb.dart:26-123()`, `packages/dotnet/OpenSkp/Glb.cs:159-200()`.

---

## 3. Materials, Alpha Modes, and Textures

Exported materials conform to the glTF 2.0 Metallic-Roughness PBR specification [packages/cpp/include/openskp/scene.hpp:62-79()].

### PBR Properties and Alpha Modes
* **Base Color Factor & Texture**: Base color factors are normalized to `[0, 1]` ranges [packages/cpp/src/glb.cpp:32-37()]. Textures are referenced by index [packages/cpp/include/openskp/scene.hpp:66-70()].
* **Alpha Modes**: 
  * `OPAQUE`: Default mode for standard opaque geometry.
  * `BLEND`: Automatically declared for translucent materials where alpha channel `< 1.0` [packages/cpp/tests/glb_test.cpp:114-130()].
  * `MASK`: Declared for cutout textures (e.g., foliage or signage) where base color alpha is 1.0 but transparency masks are present [packages/cpp/tests/glb_test.cpp:131-155()].
* **Double-Sided**: Mapped directly from SketchUp front/back material settings (`doubleSided: true/false`) [packages/python/src/openskp/export/glb.py:107(), packages/cpp/include/openskp/scene.hpp:77()].

### Texture Deduplication and Embedding
Textures are deduplicated by source content bytes and MIME type sniffing [packages/cpp/src/scene.cpp:70-93()]. By default, texture image bytes are omitted from export to keep file sizes lean, preserving only color factors [packages/cpp/tests/glb_test.cpp:79-89()]. When embedding is explicitly requested (`textures=True`), raw image bytes (JPEG/PNG) are appended to the binary buffer with 4-byte alignment [packages/dart/lib/src/glb.dart:48-55(), packages/cpp/tests/glb_test.cpp:91-120()]. In Python, image decoding for trimesh is handled lazily using Pillow [packages/python/src/openskp/export/glb.py:45-59()].

Sources: `packages/cpp/include/openskp/scene.hpp:62-89()`, `packages/cpp/src/scene.cpp:70-93()`, `packages/cpp/tests/glb_test.cpp:114-155()`, `packages/python/src/openskp/export/glb.py:45-110()`.

---

# Page: Mesh and CAD Exporters (OBJ, STL, PLY, DXF)

# Mesh and CAD Exporters (OBJ, STL, PLY, DXF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cpp/include/openskp/dxf_export.hpp](packages/cpp/include/openskp/dxf_export.hpp)
- [packages/cpp/include/openskp/obj_export.hpp](packages/cpp/include/openskp/obj_export.hpp)
- [packages/cpp/src/dxf_export.cpp](packages/cpp/src/dxf_export.cpp)
- [packages/cpp/src/obj_export.cpp](packages/cpp/src/obj_export.cpp)
- [packages/cpp/tests/dxf_export_test.cpp](packages/cpp/tests/dxf_export_test.cpp)
- [packages/cpp/tests/dxf_unicode_safety_test.cpp](packages/cpp/tests/dxf_unicode_safety_test.cpp)
- [packages/cpp/tests/meta_units_test.cpp](packages/cpp/tests/meta_units_test.cpp)
- [packages/cpp/tests/obj_export_test.cpp](packages/cpp/tests/obj_export_test.cpp)
- [packages/cpp/tests/obj_material_names_test.cpp](packages/cpp/tests/obj_material_names_test.cpp)
- [packages/dart/lib/src/dxf_export.dart](packages/dart/lib/src/dxf_export.dart)
- [packages/dart/lib/src/obj_export.dart](packages/dart/lib/src/obj_export.dart)
- [packages/dart/lib/src/ply_export.dart](packages/dart/lib/src/ply_export.dart)
- [packages/dart/test/dxf_export_test.dart](packages/dart/test/dxf_export_test.dart)
- [packages/dart/test/obj_material_names_test.dart](packages/dart/test/obj_material_names_test.dart)
- [packages/dart/test/ply_color_test.dart](packages/dart/test/ply_color_test.dart)
- [packages/dotnet/OpenSkp.Tests/DxfExportTests.cs](packages/dotnet/OpenSkp.Tests/DxfExportTests.cs)
- [packages/dotnet/OpenSkp.Tests/ObjExportTests.cs](packages/dotnet/OpenSkp.Tests/ObjExportTests.cs)
- [packages/dotnet/OpenSkp.Tests/ObjMaterialNamesTests.cs](packages/dotnet/OpenSkp.Tests/ObjMaterialNamesTests.cs)
- [packages/dotnet/OpenSkp.Tests/ObjMtlColorTests.cs](packages/dotnet/OpenSkp.Tests/ObjMtlColorTests.cs)
- [packages/dotnet/OpenSkp.Tests/PlyColorTests.cs](packages/dotnet/OpenSkp.Tests/PlyColorTests.cs)
- [packages/dotnet/OpenSkp.Tests/PlyExportTests.cs](packages/dotnet/OpenSkp.Tests/PlyExportTests.cs)
- [packages/dotnet/OpenSkp.Tests/StlExportTests.cs](packages/dotnet/OpenSkp.Tests/StlExportTests.cs)
- [packages/dotnet/OpenSkp/DxfExport.cs](packages/dotnet/OpenSkp/DxfExport.cs)
- [packages/dotnet/OpenSkp/ObjExport.cs](packages/dotnet/OpenSkp/ObjExport.cs)
- [packages/dotnet/OpenSkp/PlyExport.cs](packages/dotnet/OpenSkp/PlyExport.cs)
- [packages/dotnet/OpenSkp/StlExport.cs](packages/dotnet/OpenSkp/StlExport.cs)
- [packages/python/src/openskp/export/dxf.py](packages/python/src/openskp/export/dxf.py)
- [packages/python/src/openskp/export/obj.py](packages/python/src/openskp/export/obj.py)
- [packages/python/src/openskp/export/ply.py](packages/python/src/openskp/export/ply.py)
- [packages/python/tests/test_obj_material_names.py](packages/python/tests/test_obj_material_names.py)
- [packages/python/tests/test_ply_color.py](packages/python/tests/test_ply_color.py)
- [packages/typescript/src/dxf.ts](packages/typescript/src/dxf.ts)
- [packages/typescript/src/obj.ts](packages/typescript/src/obj.ts)
- [packages/typescript/src/ply.ts](packages/typescript/src/ply.ts)
- [packages/typescript/tests/dxf.test.ts](packages/typescript/tests/dxf.test.ts)
- [packages/typescript/tests/ply-colors.test.ts](packages/typescript/tests/ply-colors.test.ts)

</details>



The export subsystem in OpenSKP transforms a baked `Scene` (comprising `GlbPrimitive` geometry and `gltf_materials`) into standard interchange mesh formats (Wavefront OBJ/MTL, STL, PLY) and legacy CAD formats (AutoCAD R2000 DXF). These exporters are implemented symmetrically across multiple language ports (Python, TypeScript, C++, .NET, and Dart) to ensure identical outputs given the same baked scene data.

---

## 1. Wavefront OBJ and MTL Material Library Exporters

The OBJ exporter serializes vertex positions (`v`), texture coordinates (`vt`), vertex normals (`vn`), and face indices (`f`), while the companion MTL exporter serializes PBR material base color factors (`Kd`), transparency (`d`), and texture paths (`map_Kd`).

### Material Sanitization and Collision Resolution
Material names extracted from SketchUp models may contain characters illegal in Wavefront definitions or collide after sanitization. Functions like `sanitize_material_name` [packages/python/src/openskp/export/obj.py:17-20]() and `_material_names` [packages/python/src/openskp/export/obj.py:23-47]() (and their equivalents in C++ [packages/cpp/src/obj_export.cpp:14-53](), .NET [packages/dotnet/OpenSkp/ObjExport.cs:15-53](), TypeScript [packages/typescript/src/obj.ts:6-30](), and Dart [packages/dart/lib/src/obj_export.dart:5-35]()) enforce strict naming rules:
1. Non-word characters are replaced with underscores (`_`).
2. Empty or whitespace-only names fall back to `"default_material"`.
3. Colliding identifiers receive a 1-based material index suffix (`_<index>`) followed by incremental numeric suffixes (`_<n>`) until uniqueness is guaranteed.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Scene["Scene.gltf_materials"] -->|Extract raw name| Raw["rawName"]
    Raw -->|sanitize_material_name| Clean["Sanitized Base"]
    Clean -->|_material_names| Check{"Collision?"}
    Check -->|Yes| Suffix["Append _index and _n"]
    Check -->|No| Final["Unique MTL Identifier"]
    Final -->|to_mtl| MTL["newmtl <Identifier>"]
    Final -->|to_obj| OBJ["usemtl <Identifier>"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [packages/python/src/openskp/export/obj.py:17-47](), [packages/cpp/src/obj_export.cpp:14-53](), [packages/dotnet/OpenSkp/ObjExport.cs:15-53]()*

---

## 2. STL Exporter

The STL (STereoLithography) exporter flattens baked mesh geometry from `GlbPrimitive` structures into triangle facets. It supports both ASCII text output and binary packed little-endian formats.

- **Vertex and Index Extraction**: Iterates through each `GlbPrimitive` in `Scene.glb_primitives`, extracting positions and computing or reading per-face normals.
- **Binary Structure**: Encodes an 80-byte header, a 4-bit triangle count (`uint32`), followed by 50-byte records per triangle (12 bytes normal, 3 * 12 bytes vertices, 2 bytes attribute byte count).

*Sources: [packages/dotnet/OpenSkp/StlExport.cs:1-100]() (and corresponding ports)*

---

## 3. PLY Polygon File Format Exporter

The PLY exporter supports both ASCII and Little-Endian Binary formats, serializing vertex positions (`x`, `y`, `z`), normals (`nx`, `ny`, `nz`), texture coordinates (`u`, `v`), and RGBA vertex colors (`red`, `green`, `blue`, `alpha`) derived from material base color factors (`GetMaterialRgba`) [packages/dotnet/OpenSkp/PlyExport.cs:14-39]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Scene["Scene.glb_primitives"] -->|Extract Primitives| Ext["Vertices, Normals, UVs"]
    Scene -->|Lookup MaterialIndex| Mat["gltf_materials"]
    Mat -->|GetMaterialRgba| Col["RGBA uchar[4]"]
    Ext -->|Format Header| Header["ply\nformat binary_little_endian 1.0"]
    Header --> Data["Vertex & Face Elements"]
    Col --> Data

    classDef default stroke:#000,fill:#fff;
```
*Sources: [packages/dotnet/OpenSkp/PlyExport.cs:1-145](), [packages/python/src/openskp/export/ply.py:1-80]() [packages/typescript/src/ply.ts:1-90]()*

---

## 4. AutoCAD R2000 DXF Exporter

The DXF exporter (`to_dxf` / `export_dxf`) serializes a baked `Scene` into AutoCAD R2000 (`AC1015`) 3D ASCII DXF text format [packages/cpp/include/openskp/dxf_export.hpp:12-23]().

### Architectural Features
- **Export Modes**: Supports `"polyface"` (using `POLYLINE` with group code `70=64`) and `"3dface"` entity modes [packages/cpp/include/openskp/dxf_export.hpp:18-22]().
- **Unit Scaling**: Converts SketchUp native units (inches) to meters using the conversion factor `METRES_TO_INCHES = 39.37007874015748` [packages/python/src/openskp/export/dxf.py:16-17]().
- **Static Header Boilerplate**: Employs an extracted byte-for-byte AC1015 header scaffold (`_HEADER_STATIC_A`, `_HEADER_STATIC_B`, `_HEADER_STATIC_C`) containing the full `CLASSES` table, `*Active VPORT` records, and root dictionary tree required by desktop AutoCAD [packages/python/src/openskp/export/dxf.py:19-35](), [packages/cpp/src/dxf_export.cpp:145-160]().
- **Layer Sanitization**: `sanitize_layer_name` handles UTF-16 conversion (`layer_name_utf16`), ANSI_1252/Unicode escapes (`\U+XXXX`), illegal character replacement (`<>/\\\"~:;?*=`|`), and cryptographic hashing (`layer_name_hash`) to safely cap length at 255 characters without collisions [packages/cpp/src/dxf_export.cpp:24-108]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    SceneObj["Scene"] -->|build_scene| Prims["GlbPrimitive[] & Layers"]
    Prims -->|sanitize_layer_name| LayerTable["DXF LAYER Table"]
    Prims -->|METRES_TO_INCHES scaling| Coords["Vertex Coordinates"]
    LayerTable --> Splicer["Header/Table Splicing"]
    Coords --> Splicer
    Splicer --> DXF["AutoCAD R2000 AC1015 .dxf Output"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [packages/cpp/src/dxf_export.cpp:24-180](), [packages/python/src/openskp/export/dxf.py:16-97](), [packages/typescript/src/dxf.ts:9-105]()*

---

# Page: BIM Export: IFC4 and Fragments

# BIM Export: IFC4 and Fragments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cpp/include/openskp/fragments_export.hpp](packages/cpp/include/openskp/fragments_export.hpp)
- [packages/cpp/include/openskp/ifc_export.hpp](packages/cpp/include/openskp/ifc_export.hpp)
- [packages/cpp/src/fragments_export.cpp](packages/cpp/src/fragments_export.cpp)
- [packages/cpp/src/ifc_export.cpp](packages/cpp/src/ifc_export.cpp)
- [packages/cpp/tests/fragments_export_test.cpp](packages/cpp/tests/fragments_export_test.cpp)
- [packages/cpp/tests/ifc_export_test.cpp](packages/cpp/tests/ifc_export_test.cpp)
- [packages/dart/lib/src/ifc_export.dart](packages/dart/lib/src/ifc_export.dart)
- [packages/dart/test/ifc_export_test.dart](packages/dart/test/ifc_export_test.dart)
- [packages/dart_fragments/lib/openskp_fragments.dart](packages/dart_fragments/lib/openskp_fragments.dart)
- [packages/dart_fragments/lib/src/fragments_export.dart](packages/dart_fragments/lib/src/fragments_export.dart)
- [packages/dart_fragments/lib/src/fragments_fb/fragments_generated.dart](packages/dart_fragments/lib/src/fragments_fb/fragments_generated.dart)
- [packages/dart_fragments/lib/src/fragments_fb/index.fbs](packages/dart_fragments/lib/src/fragments_fb/index.fbs)
- [packages/dart_fragments/lib/src/fragments_fb/index_dart_gen.fbs](packages/dart_fragments/lib/src/fragments_fb/index_dart_gen.fbs)
- [packages/dart_fragments/test/fragments_export_test.dart](packages/dart_fragments/test/fragments_export_test.dart)
- [packages/dotnet/OpenSkp.Fragments.Tests/FragmentsExportTests.cs](packages/dotnet/OpenSkp.Fragments.Tests/FragmentsExportTests.cs)
- [packages/dotnet/OpenSkp.Fragments/FragmentsExport.cs](packages/dotnet/OpenSkp.Fragments/FragmentsExport.cs)
- [packages/dotnet/OpenSkp.Fragments/README.md](packages/dotnet/OpenSkp.Fragments/README.md)
- [packages/dotnet/OpenSkp.Tests/DynamicPropertiesTests.cs](packages/dotnet/OpenSkp.Tests/DynamicPropertiesTests.cs)
- [packages/dotnet/OpenSkp.Tests/IfcExportTests.cs](packages/dotnet/OpenSkp.Tests/IfcExportTests.cs)
- [packages/dotnet/OpenSkp/IfcExport.cs](packages/dotnet/OpenSkp/IfcExport.cs)
- [packages/dotnet/OpenSkp/InstancedScene.cs](packages/dotnet/OpenSkp/InstancedScene.cs)
- [packages/python/src/openskp/export/ifc.py](packages/python/src/openskp/export/ifc.py)
- [packages/python/tests/test_ifc.py](packages/python/tests/test_ifc.py)
- [packages/typescript/src/fragments.ts](packages/typescript/src/fragments.ts)
- [packages/typescript/src/ifc.ts](packages/typescript/src/ifc.ts)
- [packages/typescript/tests/fragments.test.ts](packages/typescript/tests/fragments.test.ts)
- [packages/typescript/tests/ifc.test.ts](packages/typescript/tests/ifc.test.ts)

</details>



## Purpose and Scope
This page details the Building Information Modeling (BIM) export and conversion subsystems in OpenSKP. OpenSKP provides native, zero-SDK serialization of baked and instanced scenes into two primary BIM formats: **IFC4 STEP** (ISO 10303-21) ASCII format and **ThatOpen Fragments (`.frag`)** binary format using FlatBuffers. 

The architecture bridges OpenSKP's internal data model (`Scene` and `InstancedScene`) across multiple languages (Python, TypeScript, C++, .NET, and Dart) to output standards-compliant BIM deliverables complete with GUID generation, hierarchical entity classification, scale/mirror geometry baking, and attribute dictionary preservation.

---

## 1. IFC4 STEP Export Pipeline

The IFC4 exporter serializes a triangulated `Scene` into an ISO-10303-21 compliant ASCII file (`FILE_SCHEMA(('IFC4'))`) [packages/python/src/openskp/export/ifc.py:1-10](). Because SketchUp models operate natively in inches/metres with a Y-up or Z-up convention, the exporter converts vertex positions from glTF's Y-up convention to IFC's Z-up convention and scales coordinates to millimetres (`METRES_TO_MM = 1000.0`) to ensure downstream BIM software consumes correct physical measurements [packages/python/src/openskp/export/ifc.py:23-30]().

### GUID Generation and String Escaping
- **GUIDs**: IFC standard 22-character base64 compressed GUIDs are generated via `generate_ifc_guid()` using UUID randomization and a custom 64-character alphabet (`_IFC_BASE64`) [packages/python/src/openskp/export/ifc.py:32-42]().
- **STEP String Escaping (`_step_text`)**: Non-ASCII characters (such as Chinese property names or localized component tags) are wrapped in `\X2\` (UTF-16BE, 4 hex digits per character) or `\X4\` (8 hex digits for non-BMP characters) blocks according to ISO 10303-21 specifications, preventing data corruption in conforming readers like `ifcopenshell` [packages/python/src/openskp/export/ifc.py:45-93]().

### Semantic Classification (`classify_element`)
To map raw SketchUp geometry or component names to proper IFC entity types (e.g., `IfcWall`, `IfcDoor`, `IfcSlab`), `classify_element()` evaluates names using a fallback hierarchy [packages/python/src/openskp/export/ifc.py:152-179]():
1. **Component Name**: Direct keyword matching against the component's own name [packages/python/src/openskp/export/ifc.py:158-164]().
2. **Layer/Tag Name**: Fallback to layer names (e.g., `"Walls"`, `"Doors"`) since architectural workflows frequently organize geometry via tags without renaming individual component instances [packages/python/src/openskp/export/ifc.py:164-168]().
3. **Ancestor Hierarchy Path**: Optional opt-in (`classify_using_full_path=True`) matching against parent container paths [packages/python/src/openskp/export/ifc.py:168-178]().
4. **Generic Fallback**: Unmatched entities default to `IFCBUILDINGELEMENTPROXY` [packages/python/tests/test_ifc.py:58]().

```mermaid
graph TD
    A["SceneMesh"] --> B["classify_element"]
    B --> C{"Component Name Match?"}
    C -- Yes --> D["Map to Specific IFC Entity e.g., IfcWall"]
    C -- No --> E{"Layer Name Match?"}
    E -- Yes --> D
    E -- No --> F{"Full Path Opt-In?"}
    F -- Yes --> G{"Ancestor Path Match?"}
    G -- Yes --> D
    G -- No --> H["IfcBuildingElementProxy"]
    F -- No --> H
```
*Sources: [packages/python/src/openskp/export/ifc.py:152-179](), [packages/python/tests/test_ifc.py:45-93]()*

---

## 2. FlatBuffers-Based ThatOpen Fragments Export & Import

ThatOpen Fragments (`.frag`) is a high-performance binary format designed for web-based BIM viewers using FlatBuffers (`_fragments_fb/index.fbs`). OpenSKP implements bidirectional export (and import in Python/TypeScript/.NET/Dart) across its language ports [packages/dart_fragments/lib/src/fragments_export.dart:12-20]().

### Scene Traversal and Leaf Collection (`collect_leaves`)
The exporter walks the instanced scene graph (`InstancedScene`) via `collect_leaves()` / `collectLeaves()`, accumulating world transform matrices (`matrix`) while tracking geometry nodes and named organizational wrappers (e.g., groups like `"W-2"` that carry no mesh of their own but group child elements) [packages/dart_fragments/lib/src/fragments_export.dart:86-102](), [packages/typescript/src/fragments.ts:50-76](), [packages/cpp/src/fragments_export.cpp:66-79]().

### TRS Decomposition and Geometry Baking (`decomposeTrs` & `bakePrimitive`)
Because Fragments' `Transform` struct holds only rigid transformations (position and normalized unit direction vectors for rotation), non-uniform scales and mirroring must be factored out:
1. **Decomposition (`decomposeTrs`)**: Breaks down a 4x4 column-major matrix into position, normalized `xDir`, `yDir`, scale vector `[sx, sy, sz]`, and a boolean `mirrored` flag determined by matrix determinant sign [packages/typescript/src/fragments.ts:86-138](), [packages/cpp/src/fragments_export.cpp:89-117]().
2. **Geometry Baking (`bakePrimitive`)**: Instantiates a local geometry variant by applying scale and mirror transformations directly to vertex positions and reversing triangle winding order (`[a, c, b]` instead of `[a, b, c]`) if mirrored [packages/typescript/src/fragments.ts:145-181](), [packages/cpp/src/fragments_export.cpp:124-153]().
3. **Cache Key Generation (`scaleCacheKey`)**: Rounds scaled variants to stable floating-point thresholds (`SCALE_ROUND_NDIGITS`) to deduplicate shared shell definitions [packages/typescript/src/fragments.ts:183-193](), [packages/cpp/src/fragments_export.cpp:155-163]().

### GUID Deduplication and Handling
To handle SketchUp's native Copy/Array operations that duplicate source attribute dictionaries and instance GUIDs verbatim, the export pipeline enforces strict collision rules: the first instance claiming a valid GUID retains it; subsequent instances sharing that exact GUID are assigned synthetic unique identifiers to prevent viewer collisions [packages/cpp/tests/fragments_export_test.cpp:132-165](), [packages/dart_fragments/test/fragments_export_test.dart:182-187]().

```mermaid
graph TD
    A["InstancedScene"] --> B["collect_leaves"]
    B --> C["decomposeTrs"]
    C --> D{"Mirrored or Scaled?"}
    D -- Yes --> E["bakePrimitive: Apply Scale & Reverse Winding"]
    D -- No --> F["Use LocalPrimitive As-Is"]
    E --> G["scaleCacheKey: Deduplicate Shells"]
    F --> G
    G --> H["FlatBuffers Model Builder"]
    H --> I["Compressed .frag / Raw Buffer"]
```
*Sources: [packages/typescript/src/fragments.ts:50-212](), [packages/cpp/src/fragments_export.cpp:66-163](), [packages/dotnet/OpenSkp.Fragments/FragmentsExport.cs:85-158]()*

---

## 3. Cross-Language Parity and Architecture

The BIM export subsystems maintain symmetric architecture across all core runtime languages.

| Language / Package | IFC4 Export | Fragments Export | Fragments Import | Key Schema / Bindings |
| :--- | :--- | :--- | :--- | :--- |
| **Python** (`openskp`) | Supported (`to_ifc`) | Supported (`to_fragments`) | Supported (`from_fragments`) | `_fragments_fb/index.fbs` [packages/python/src/openskp/export/ifc.py:1-10]() |
| **TypeScript** (`@openskp`) | Supported (`toIfc`) | Supported (`toFragments`) | Supported (`fromFragments`) | `_fragments_fb/index.ts` [packages/typescript/src/fragments.ts:25-212]() |
| **C++** (`libopenskp`) | Supported (`to_ifc`) | Supported (`to_fragments`) | Supported (`from_fragments`) | `_fragments_fb/index_generated.h` [packages/cpp/src/fragments_export.cpp:1-174]() |
| **.NET** (`OpenSkp.Fragments`) | Supported (`IfcExport`) | Supported (`FragmentsExport`) | Not Implemented | `Google.FlatBuffers` [packages/dotnet/OpenSkp.Fragments/FragmentsExport.cs:1-37]() |
| **Dart** (`openskp_fragments`) | Supported (`IfcExport`) | Supported (`toFragments`) | Supported (`fromFragments`) | `fragments_fb/fragments_generated.dart` [packages/dart_fragments/lib/src/fragments_export.dart:1-41]() |

### System-to-Code Mapping Diagram

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["SketchUp Scene Graph"] --> B["BIM IFC4 Exporter"]
        A --> C["Fragments Exporter"]
    end

    subgraph "CodeEntitySpace"
        B --> D["openskp.export.ifc.to_ifc"]
        D --> E["classify_element"]
        D --> F["generate_ifc_guid"]
        
        C --> G["openskp.export.fragments.to_fragments"]
        G --> H["collect_leaves"]
        G --> I["decomposeTrs"]
        G --> J["bakePrimitive"]
    end
```
*Sources: [packages/python/src/openskp/export/ifc.py:1-180](), [packages/typescript/src/fragments.ts:50-212](), [packages/cpp/src/fragments_export.cpp:66-163]()*

---

# Page: JSON Export and Code Generation

# JSON Export and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [packages/cpp/include/openskp/json_export.hpp](packages/cpp/include/openskp/json_export.hpp)
- [packages/cpp/src/codegen.cpp](packages/cpp/src/codegen.cpp)
- [packages/cpp/src/json_export.cpp](packages/cpp/src/json_export.cpp)
- [packages/cpp/tests/codegen_test.cpp](packages/cpp/tests/codegen_test.cpp)
- [packages/cpp/tests/json_export_test.cpp](packages/cpp/tests/json_export_test.cpp)
- [packages/dart/lib/src/codegen.dart](packages/dart/lib/src/codegen.dart)
- [packages/dart/lib/src/json_export.dart](packages/dart/lib/src/json_export.dart)
- [packages/dart/test/codegen_test.dart](packages/dart/test/codegen_test.dart)
- [packages/dart/test/json_export_test.dart](packages/dart/test/json_export_test.dart)
- [packages/dotnet/Directory.Build.props](packages/dotnet/Directory.Build.props)
- [packages/dotnet/OpenSkp.Fragments.Tests/OpenSkp.Fragments.Tests.csproj](packages/dotnet/OpenSkp.Fragments.Tests/OpenSkp.Fragments.Tests.csproj)
- [packages/dotnet/OpenSkp.Fragments/_fragments_fb/Attribute.cs](packages/dotnet/OpenSkp.Fragments/_fragments_fb/Attribute.cs)
- [packages/dotnet/OpenSkp.Fragments/_fragments_fb/Axis.cs](packages/dotnet/OpenSkp.Fragments/_fragments_fb/Axis.cs)
- [packages/dotnet/OpenSkp.Fragments/_fragments_fb/AxisPartClass.cs](packages/dotnet/OpenSkp.Fragments/_fragments_fb/AxisPartClass.cs)
- [packages/dotnet/OpenSkp.Fragments/_fragments_fb/BigShellHole.cs](packages/dotnet/OpenSkp.Fragments/_fragments_fb/BigShellHole.cs)
- [packages/dotnet/OpenSkp.Tests/CodegenTests.cs](packages/dotnet/OpenSkp.Tests/CodegenTests.cs)
- [packages/dotnet/OpenSkp.Tests/JsonExportTests.cs](packages/dotnet/OpenSkp.Tests/JsonExportTests.cs)
- [packages/dotnet/OpenSkp/Codegen.cs](packages/dotnet/OpenSkp/Codegen.cs)
- [packages/dotnet/OpenSkp/JsonExport.cs](packages/dotnet/OpenSkp/JsonExport.cs)
- [packages/python/src/openskp/codegen.py](packages/python/src/openskp/codegen.py)
- [packages/python/tests/test_codegen.py](packages/python/tests/test_codegen.py)
- [packages/typescript/src/codegen.ts](packages/typescript/src/codegen.ts)
- [packages/typescript/tests/codegen.test.ts](packages/typescript/tests/codegen.test.ts)

</details>



## Purpose and Scope

This page covers the metadata JSON export subsystem and the cross-language code generation feature in OpenSKP. The JSON export subsystem converts parsed `SkpModel` and baked `Scene` structures into a canonical, multi-language-shared JSON schema. The code generation subsystem (`to_python_code`, `ToCSharpCode`, `to_cpp_code`, `toTypeScriptCode`, `toDartCode`) analyzes a parsed model and produces a human-readable, re-runnable script of writer API calls to rebuild the model from scratch.

Sources: [packages/cpp/include/openskp/json_export.hpp:1-119](), [packages/cpp/src/json_export.cpp:1-218](), [packages/dotnet/OpenSkp/JsonExport.cs:1-161](), [packages/python/src/openskp/codegen.py:1-157](), [packages/dotnet/OpenSkp/Codegen.cs:1-47]()

---

## Canonical JSON Metadata Schema

OpenSKP uses a symmetric metadata export schema across all language ports (Python, C++, C#, TypeScript, Dart). The export distinguishes between the raw, pre-baked model structure and the world-space resolved scene graph.

### Schema Fields Table

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `format_version` | String | Schema version, currently `"1.0"` [packages/dotnet/OpenSkp/JsonExport.cs:146-146]() |
| `sketchup_version` | String | Original SketchUp file version string (e.g. `"{17.0.18899}"`) [packages/cpp/tests/json_export_test.cpp:22-22]() |
| `units` | String | Document units (`"inches"`, `"mm"`, etc.) [packages/dotnet/OpenSkp/JsonExport.cs:148-148]() |
| `total_definitions` | Integer | Total component and group definitions |
| `total_layers` | Integer | Total drawing layers [packages/cpp/tests/json_export_test.cpp:24-24]() |
| `total_meshes` | Integer | Total resolved meshes in scene index (0 if unbaked) [packages/cpp/tests/json_export_test.cpp:25-25]() |
| `root` | Object | Root definition containing vertices, edges, faces, instances |
| `definitions` | Object | Map of definition ID to full definition metadata |
| `layers` | Array | Layer definitions (name, color, hidden state) |
| `materials` | Array | Material definitions (name, RGBA color, transparency) |
| `mesh_index` | Object | World-space baked mesh index (populated when `Scene` is supplied) |
| `scene_hierarchy`| Object | Nested transformation hierarchy tree (populated when `Scene` is supplied) |

Sources: [packages/cpp/tests/json_export_test.cpp:16-83](), [packages/dotnet/OpenSkp/JsonExport.cs:107-161]()

---

## JSON Export Implementation Architecture

The JSON export architecture relies on lightweight dictionaries or dynamic type wrappers (`JsonValue` in C++) to serialize structures without pulling heavy external JSON dependencies.

Title: "JSON Export Data Flow"
```mermaid
graph TD
    A["SkpFile::open"] --> B["SkpFile::parse"]
    B --> C["SkpModel"]
    A --> D["SkpFile::build_scene"]
    D --> C2["Scene"]
    C --> E["to_json(model, scene)"]
    C2 --> E
    E --> F["JsonValue Tree / Dictionary"]
    F --> G["to_json_string / MiniJson.Serialize"]
    G --> H["JSON Output String / File"]

    subgraph "Code Entities"
    B --> I["opens/Parser"]
    E --> J["openskp::to_json"]
    E --> K["OpenSkp::JsonExport::ToDict"]
    end
```
Sources: [packages/cpp/include/openskp/json_export.hpp:100-118](), [packages/cpp/tests/json_export_test.cpp:17-70](), [packages/dotnet/OpenSkp/JsonExport.cs:107-161]()

In C++, `JsonValue` implements a custom variant-backed tree structure supporting objects (stored as ordered `std::vector<std::pair<std::string, JsonValue>>` to preserve key insertion order), arrays, strings, integers, floating-point numbers, and booleans [packages/cpp/include/openskp/json_export.hpp:23-92](). Other ports (`.NET`, Python, TypeScript, Dart) map directly to native dictionary and list primitives.

Sources: [packages/cpp/include/openskp/json_export.hpp:23-92](), [packages/dotnet/OpenSkp/JsonExport.cs:24-32]()

---

## Code Generation Subsystem (`to_python_code`, `ToCSharpCode`, etc.)

Code generation parses an existing `SkpModel` and emits a complete, runnable source script targeting the library's writer API (`SkpBuilder`, `create()`, or `SkpCreate.NewFile()`).

Title: "Code Generation Subsystem Architecture"
```mermaid
graph TD
    A["SkpModel"] --> B["codegen::to_python_code / ToCSharpCode / to_cpp_code"]
    B --> C["Material & Texture Extraction"]
    B --> D["Layer Definition Emission"]
    B --> E["Component Definition Dependency Sorting"]
    B --> F["Face & Loop Re-triangulation"]
    
    C --> G["Generated Source Code File"]
    D --> G
    E --> G
    F --> G

    subgraph "Code Entities"
    B --> H["openskp::to_cpp_code"]
    B --> I["openskp.codegen.to_python_code"]
    B --> J["OpenSkp.Codegen.ToCSharpCode"]
    B --> K["toTypeScriptCode"]
    B --> L["toDartCode"]
    end
```
Sources: [packages/python/src/openskp/codegen.py:107-111](), [packages/dotnet/OpenSkp/Codegen.cs:49-50](), [packages/typescript/src/codegen.ts:68-68](), [packages/dart/lib/src/codegen.dart:44-44]()

### Code Generation Coverage & Limitations

The code generators handle solid and textured materials (with base64 embedding of texture bytes and temporary file or in-memory reconstruction), layers, component/group definitions built in dependency order, faces with front/back materials and inner holes, and instances with translation matrices and instance-level paint overrides [packages/python/src/openskp/codegen.py:6-9](), [packages/dotnet/OpenSkp/Codegen.cs:14-17](), [packages/typescript/src/codegen.ts:24-28]().

| Feature | Supported in Codegen | Notes |
| :--- | :--- | :--- |
| Solid Materials | Yes | RGBA color mapping [packages/dotnet/OpenSkp/Codegen.cs:101-103]() |
| Textured Materials | Yes | Base64 embedded payload, applied width/height [packages/dotnet/OpenSkp/Codegen.cs:82-97]() |
| Layers | Yes | Name, color, visibility [packages/dotnet/OpenSkp/Codegen.cs:107-117]() |
| Component/Group Definitions | Yes | Reconstructed via visitor/builder scopes |
| Face Loops & Holes | Yes | Outer loops and inner hole loops [packages/cpp/tests/codegen_test.cpp:80-93]() |
| Instance Paint & Names | Yes | Retains instance overrides and custom instance names [packages/cpp/tests/codegen_test.cpp:95-131]() |
| Standalone Edges/Curves | No | Geometry must bound a face to be re-emitted [packages/python/src/openskp/codegen.py:22-25]() |
| Dimension/Text Entities | No | Dropped during code generation transcript |

Sources: [packages/python/src/openskp/codegen.py:22-33](), [packages/dotnet/OpenSkp/Codegen.cs:29-43]()

---

## UV Transformations, Material Binding, and Replay Precision

Textured faces require explicit UV coordinate mapping (`front_uv` / `back_uv` correspondences) to ensure exact visual parity when re-saved through the writer.

```cpp
// Example UV correspondence calculation mirror in C++ codegen
std::pair<double, double> compute_face_uv(Point3 p, Point3 xr, Point3 yr,
                                          const std::optional<std::array<double, 9>>& uv_transform,
                                          double tile_w, double tile_h);
```
Sources: [packages/cpp/src/codegen.cpp:105-117]()

To handle floating-point noise where faces are slightly offset from their fitted planes, generators apply auto-triangulation tolerances matching SketchUp's native kernel behavior [packages/python/src/openskp/codegen.py:35-40](), [packages/dotnet/OpenSkp/Codegen.cs:44-46](). Non-collinear triples are searched and verified via cross-product thresholds (`> 1e-9`) to ensure robust affine UV parameterization [packages/cpp/src/codegen.cpp:60-77](), [packages/python/src/openskp/codegen.py:80-104]().

Sources: [packages/cpp/src/codegen.cpp:60-117](), [packages/python/src/openskp/codegen.py:80-104]()

---

# Page: Language Ports

# Language Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- [docs/LANGUAGE_PARITY.md](docs/LANGUAGE_PARITY.md)
- [packages/cpp/CMakeLists.txt](packages/cpp/CMakeLists.txt)
- [packages/cpp/README.md](packages/cpp/README.md)
- [packages/dart/pubspec.yaml](packages/dart/pubspec.yaml)
- [packages/dart_fragments/pubspec.yaml](packages/dart_fragments/pubspec.yaml)
- [packages/dotnet/OpenSkp.Fragments/OpenSkp.Fragments.csproj](packages/dotnet/OpenSkp.Fragments/OpenSkp.Fragments.csproj)
- [packages/dotnet/OpenSkp/OpenSkp.csproj](packages/dotnet/OpenSkp/OpenSkp.csproj)
- [packages/python/pyproject.toml](packages/python/pyproject.toml)
- [packages/typescript/package-lock.json](packages/typescript/package-lock.json)
- [packages/typescript/package.json](packages/typescript/package.json)

</details>



This page provides a high-level overview of the multi-language architecture of OpenSKP. OpenSKP is implemented as five independent, native language ports rather than bindings around a shared native core [docs/DEVELOPER_GUIDE.md:47-50](). Each porting target implements the binary format specifications from scratch, ensuring idiomatic usage patterns, packaging conventions, and integration capabilities for Python, TypeScript, .NET, Dart, and C++ environments.

Cross-language parity is managed via a shared fixture corpus and reference implementations, with Python typically serving as the primary research and ground-truthing environment for new binary features [docs/LANGUAGE_PARIDY.md:6-8]().

Diagram: Independent Port Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    Py["PythonReference"]
    Ts["TypeScriptPort"]
    DotNet[".NETPort"]
    Dart["DartPort"]
    Cpp["CppPortAndWasm"]
    end
    subgraph "CodeEntitySpace"
    PySrc["packages/python/src/openskp"]
    TsSrc["packages/typescript/src"]
    DotNetSrc["packages/dotnet/OpenSkp"]
    DartSrc["packages/dart/lib"]
    CppSrc["packages/cpp/src"]
    end
    Py --> PySrc
    Ts --> TsSrc
    DotNet --> DotNetSrc
    Dart --> DartSrc
    Cpp --> CppSrc
```
Sources: `docs/DEVELOPER_GUIDE.md:47-50`, `README.md:32-37`

---

## 6.1 Python Reference Implementation

The Python port (`packages/python`) serves as the primary reference implementation where new container versions, compression routines, and export filters are first developed and validated against the SketchUp SDK. It includes packages for core parsing (`_core`), legacy support (`legacy`), object modeling (`model`), scene management (`scene`), and export pipelines (`export`) [pyproject.toml:1-80]().

For deep technical details, package layout, and reference semantics, see [Python Reference Implementation](#6.1).

Sources: `packages/python/pyproject.toml:1-80`, `README.md:32-38`

---

## 6.2 TypeScript Port

The TypeScript port (`packages/typescript`) provides native parsing, writing, and geometry conversion for both browser and Node.js environments [packages/typescript/package.json:1-84](). It utilizes libraries like `fflate` for ZIP extraction and `earcut` for triangulation, exposing a synchronous and asynchronous programmatic API compatible with modern web tooling and Three.js ecosystems.

For details on source layouts, bundling via `tsup`, and browser/Node usage, see [TypeScript Port](#6.2).

Sources: `packages/typescript/package.json:1-84`

---

## 6.3 C++ Port and WebAssembly

The C++ port (`packages/cpp`) offers a high-performance C++17 implementation managed through CMake [packages/cpp/CMakeLists.txt:1-241](). It statically bundles lightweight libraries such as `miniz` for container manipulation and `tinygltf` for GLB serialization [packages/cpp/README.md:65-72](). Additionally, it targets Emscripten to generate WebAssembly modules (`openskp_wasm`) for in-browser execution [packages/cpp/CMakeLists.txt:211-241]().

For details on CMake targets, directory layouts, and WebAssembly bindings, see [C++ Port and WebAssembly](#6.3).

Sources: `packages/cpp/CMakeLists.txt:1-241`, `packages/cpp/README.md:65-72`

---

## 6.4 .NET Port

The .NET implementation (`packages/dotnet`) targets `netstandard2.0` via the `OpenSkp` and `OpenSkp.Fragments` assemblies [packages/dotnet/OpenSkp/OpenSkp.csproj:1-29](). It implements memory-efficient buffer manipulation via `ChunkedBuffer` structures and embeds binary scaffolds (`blank_v17.skp`) for blank document initialization [packages/dotnet/OpenSkp/OpenSkp.csproj:23-28]().

For details on assembly structures, memory management, and scaffold embedding, see [.NET Port](#6.4).

Sources: `packages/dotnet/OpenSkp/OpenSkp.csproj:1-30`

---

## 6.5 Dart and Rust Ports

The Dart port (`packages/dart` and `packages/dart_fragments`) provides pure-Dart implementations for mobile, desktop, and Flutter web targets, integrating with packages like `archive` and `xml` [packages/dart/pubspec.yaml:1-25](). The experimental Rust ecosystem bindings and architecture align with this multi-platform stream.

For details on package layouts, pubspec dependencies, and feature coverage, see [Dart and Rust Ports](#6.5).

Sources: `packages/dart/pubspec.yaml:1-26`, `packages/dart_fragments/pubspec.yaml:1-35`

---

## Parity and Maintenance Architecture

Parity across all language implementations is sustained through shared test fixtures, consistent naming conventions, and validation pipelines mapped to specific build files.

Diagram: Parity Verification Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    Spec["BinaryFormatSpecification"]
    Fixtures["SharedFixtureCorpus"]
    end
    subgraph "CodeEntitySpace"
    PyProj["packages/python/pyproject.toml"]
    TsProj["packages/typescript/package.json"]
    DotNetProj["packages/dotnet/OpenSkp/OpenSkp.csproj"]
    DartProj["packages/dart/pubspec.yaml"]
    CppProj["packages/cpp/CMakeLists.txt"]
    end
    Spec --> Fixtures
    Fixtures --> PyProj
    Fixtures --> TsProj
    Fixtures --> DotNetProj
    Fixtures --> DartProj
    Fixtures --> CppProj
```
Sources: `docs/LANGUAGE_PARITY.md:1-12`, `ROADMAP.md:15-35`

---

# Page: Python Reference Implementation

# Python Reference Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/python/src/openskp/__init__.py](packages/python/src/openskp/__init__.py)
- [packages/python/src/openskp/_core.py](packages/python/src/openskp/_core.py)
- [packages/python/src/openskp/legacy.py](packages/python/src/openskp/legacy.py)
- [packages/python/src/openskp/materials.py](packages/python/src/openskp/materials.py)
- [packages/python/src/openskp/metadata.py](packages/python/src/openskp/metadata.py)
- [packages/python/src/openskp/model.py](packages/python/src/openskp/model.py)
- [packages/python/src/openskp/transforms.py](packages/python/src/openskp/transforms.py)
- [packages/python/src/openskp/triangulator.py](packages/python/src/openskp/triangulator.py)
- [packages/python/src/openskp/vff.py](packages/python/src/openskp/vff.py)
- [packages/python/tests/fixtures/arcs_2017.skp](packages/python/tests/fixtures/arcs_2017.skp)
- [packages/python/tests/fixtures/arcs_2020.skp](packages/python/tests/fixtures/arcs_2020.skp)
- [packages/python/tests/fixtures/arcs_2021.skp](packages/python/tests/fixtures/arcs_2021.skp)
- [packages/python/tests/test_arc_curves.py](packages/python/tests/test_arc_curves.py)
- [packages/python/tests/test_edge_surfacing.py](packages/python/tests/test_edge_surfacing.py)
- [packages/python/tests/test_parser.py](packages/python/tests/test_parser.py)

</details>



## Purpose and Scope

The `packages/python` directory houses the Python reference implementation of `openskp`, serving as the primary design benchmark for multi-language parity across parsing, scene baking, editing, and exporting of SketchUp `.skp` files. This module suite handles both modern VFF (ZIP/TLV-based, SketchUp 2021+) containers and legacy MFC `CArchive` binary streams (SketchUp 2013–2020), translating them into a unified, typed data model.

Sources: [packages/python/src/openskp/__init__.py:1-16](), [packages/python/src/openskp/legacy.py:1-32](), [packages/python/src/openskp/_core.py:1-9]().

---

## Module Architecture and Layout

The package structure separates binary ingestion, format multiplexing, high-level data models, scene extraction, and code generation into distinct internal and public submodules.

```mermaid
graph TD
    subgraph "Public Entrypoint"
        A["openskp/__init__.py"]
    end
    subgraph "Core Engines"
        B["openskp/_core.py"]
        C["openskp/legacy.py"]
    end
    subgraph "Data & Metadata"
        D["openskp/model.py"]
        E["openskp/materials.py"]
    end
    subgraph "Scene & Export"
        F["openskp/scene.py"]
        G["openskp/instanced_scene.py"]
        H["openskp/codegen.py"]
    end

    A --> D
    A --> B
    A --> C
    B --> D
    C --> D
    E --> D
    B --> F
    C --> F
    F --> G
    A --> H
```
*Figure 1: Architectural mapping of Python modules [packages/python/src/openskp/__init__.py:1-67](), [packages/python/src/openskp/_core.py:1-9](), [packages/python/src/openskp/legacy.py:1-32]()*

Sources: [packages/python/src/openskp/__init__.py:1-67](), [packages/python/src/openskp/_core.py:1-9](), [packages/python/src/openskp/legacy.py:1-32]().

---

## Dual-Era Parsing Engine: VFF and Legacy MFC

The parser automatically detects file eras, routing modern files through the TLV container engine in `_core.py` and older files through the MFC store-map walker in `legacy.py`.

### Modern VFF Container Parser (`_core.py`)
Modern files are unpacked as ZIP containers containing `model.dat`, `meta.dat`, and XML assets. The TLV parser leverages `_TlvNode` objects with lazy slice evaluation to optimize memory and CPU overhead when scanning large files [packages/python/src/openskp/_core.py:132-149]().

```mermaid
graph TD
    I["SkpFile.open()"] --> J{"File Format?"}
    J -->|"VFF (2021+)"| K["_core.full_parse()"]
    J -->|"Legacy (2013-2020)"| L["legacy.py _Archive walk"]
    K --> M["_TlvNode tree scan"]
    L --> N["MFC store-map & burn translation"]
    M --> O["Unified SkpModel"]
    N --> O
```
*Figure 2: Dispatch and parsing data flow across VFF and legacy modules [packages/python/src/openskp/_core.py:1-9](), [packages/python/src/openskp/legacy.py:1-32]()*

Sources: [packages/python/src/openskp/_core.py:1-149](), [packages/python/src/openskp/legacy.py:1-32]().

---

## Data Model and Reference Semantics

Parsed structures map directly to Python dataclasses defined in `model.py`. These include geometric primitives and metadata containers (`Vertex`, `Edge`, `Face`, `Layer`, `Material`, `ArcCurve`, and `SkpModel`) [packages/python/src/openskp/model.py:35-175]().

| Class Name | Module | Key Attributes / Semantics |
| :--- | :--- | :--- |
| `SkpFile` | `model.py` | Top-level archive opener managing ZIP extraction and parse routing. |
| `SkpModel` | `model.py` | Unified model container holding definitions, layers, materials, and root geometry. |
| `Vertex` | `model.py` | 3D coordinate point (`id`, `x`, `y`, `z`) in inches [packages/python/src/openskp/model.py:57-72](). |
| `Edge` | `model.py` | Directed edge (`id`, `v1_id`, `v2_id`, `soft`, `smooth`, `hidden`, `layer`, `curve_id`) [packages/python/src/openskp/model.py:74-112](). |
| `Face` | `model.py` | Planar polygon (`id`, `loops`, `normal`, `material_id`, `back_material_id`, `uv_transform`) [packages/python/src/openskp/model.py:114-175](). |

Sources: [packages/python/src/openskp/model.py:1-175]().

---

## Scene Baking and Exporters

Scene extraction transforms raw geometric definitions into renderable buffers. The `scene.py` and `instanced_scene.py` modules build indexed meshes, handle UV mappings, and integrate with optional libraries like `mapbox_earcut` for triangulation, falling back gracefully to fan triangulation if uncompiled [packages/python/src/openskp/_core.py:34-46](). Code generation utilities (`codegen.py`) allow round-trip programmatic recreation via `to_python_code` [packages/python/src/openskp/__init__.py:22-37]().

Sources: [packages/python/src/openskp/__init__.py:22-37](), [packages/python/src/openskp/_core.py:34-46]().

---

# Page: TypeScript Port

# TypeScript Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/typescript/src/face-groups.ts](packages/typescript/src/face-groups.ts)
- [packages/typescript/src/geometry.ts](packages/typescript/src/geometry.ts)
- [packages/typescript/src/index.ts](packages/typescript/src/index.ts)
- [packages/typescript/src/instanced.ts](packages/typescript/src/instanced.ts)
- [packages/typescript/src/model.ts](packages/typescript/src/model.ts)
- [packages/typescript/src/parser.ts](packages/typescript/src/parser.ts)
- [packages/typescript/src/vff.ts](packages/typescript/src/vff.ts)
- [packages/typescript/tests/attribute-dictionaries-fixture.test.ts](packages/typescript/tests/attribute-dictionaries-fixture.test.ts)
- [packages/typescript/tests/edge-visibility.test.ts](packages/typescript/tests/edge-visibility.test.ts)
- [packages/typescript/tests/face-instance-hidden.test.ts](packages/typescript/tests/face-instance-hidden.test.ts)
- [packages/typescript/tests/front-side-only.test.ts](packages/typescript/tests/front-side-only.test.ts)
- [packages/typescript/tests/instanced-layer-colors.test.ts](packages/typescript/tests/instanced-layer-colors.test.ts)
- [packages/typescript/tests/integration.test.ts](packages/typescript/tests/integration.test.ts)
- [packages/typescript/tests/layer-hidden.test.ts](packages/typescript/tests/layer-hidden.test.ts)
- [packages/typescript/tests/lazy-definitions.test.ts](packages/typescript/tests/lazy-definitions.test.ts)
- [packages/typescript/tests/legacy.test.ts](packages/typescript/tests/legacy.test.ts)
- [packages/typescript/tests/meta-units.test.ts](packages/typescript/tests/meta-units.test.ts)
- [packages/typescript/tests/smooth-edge-normals.test.ts](packages/typescript/tests/smooth-edge-normals.test.ts)
- [packages/typescript/tests/vff-construction-geometry.test.ts](packages/typescript/tests/vff-construction-geometry.test.ts)
- [packages/typescript/tests/zip-entry-name-encoding.test.ts](packages/typescript/tests/zip-entry-name-encoding.test.ts)

</details>



The TypeScript port (`packages/typescript`) provides a zero-SDK, cross-platform library to parse, inspect, build, edit, and convert SketchUp (`.skp`) files in both Node.js and browser environments. It supports both modern VFF ZIP/TLV containers (SketchUp 2021+) and legacy MFC CArchive formats (SketchUp 2013–2020), delivering feature parity with the Python reference implementation.

---

## 1. Package Structure and Core Modules

The package organizes its functionality into distinct modules handling file container extraction, binary parsing, geometry building, scene graph instancing, and output conversions (`glTF`, `OBJ`, `STL`, `IFC`, `Fragments`).

```mermaid
graph TD
  A["Public API Entrypoint\npackages/typescript/src/index.ts"] --> B["Container Dispatcher\nparseToRaw()"]
  B --> C["Modern VFF/ZIP Container\npackages/typescript/src/vff.ts"]
  B --> D["Legacy MFC Container\npackages/typescript/src/legacy.ts"]
  C --> E["TLV Binary Parser\npackages/typescript/src/parser.ts"]
  E --> F["Geometry Extractor\npackages/typescript/src/geometry.ts"]
  F --> G["Typed Memory Stores\nVertexStore / EdgeStore"]
  F --> H["Model & Scene Builders\npackages/typescript/src/model.ts"]
```

*Sources: [packages/typescript/src/index.ts:1-114](), [packages/typescript/src/vff.ts:1-12](), [packages/typescript/src/parser.ts:1-30](), [packages/typescript/src/geometry.ts:1-77]()*

---

## 2. Parsing Pipeline and Container Dispatch

The entry point `parseToRaw` inspects the input buffer magic bytes (`0xFF 0xFE 0xFF 0x0E`) to validate the SketchUp file header before routing to either the modern VFF container or the legacy MFC legacy parser.

```mermaid
sequenceDiagram
    participant User
    participant Index as index.ts:parseToRaw()
    participant VFF as vff.ts:extractSkpContents()
    participant Legacy as legacy.ts:isLegacy()
    participant Parser as parser.ts:parseTlvRecursive()

    User->>Index: parseSkp(buffer)
    Index->>Index: Check magic bytes (0xFFFEFF0E)
    alt Legacy MFC Container
        Index->>Legacy: isLegacy(data) == true
        Legacy-->>Index: ParsedRawData (legacy)
    else Modern VFF/ZIP Container
        Index->>VFF: extractSkpContents(data)
        VFF-->>Index: modelData, materialFiles, metaData
        Index->>Parser: parseTlvRecursive(modelData)
        Parser-->>Index: TlvNode tree
    end
    Index-->>User: SkpModel / ParsedRawData
```

Modern VFF files embed a ZIP archive containing `model.dat`, material XML definitions, and metadata (`meta/meta.dat`). The VFF extractor uses `fflate` (`unzipSync`) with strict safety bounds (`MAX_UNCOMPRESSED_ENTRY_BYTES`) to prevent denial-of-service via malformed archives. Furthermore, it repairs Latin-1 decoding artifacts on ZIP entry names to ensure UTF-8 material directories match correctly.

*Sources: [packages/typescript/src/index.ts:96-134](), [packages/typescript/src/vff.ts:1-118](), [packages/typescript/src/parser.ts:80-133]() *

---

## 3. Typed Stores and Memory Optimization

To process massive models without triggering excessive garbage collection pauses or call stack overflows, the TypeScript port relies on flat typed-array backing stores rather than boxed JavaScript object arrays.

| Store Class / Module | Backing Data Structure | Role & Memory Rationale |
|----------------------|------------------------|-------------------------|
| `DefaultVertexStore` | `Float64Array` | Stores `[x, y, z]` coordinates flatly by vertex ID, avoiding object allocations per vertex [packages/typescript/src/geometry.ts:53-53](). |
| `DefaultEdgeStore` | Flat typed arrays | Stores edge endpoint pairs `[v1, v2]` compactly [packages/typescript/src/geometry.ts:55-55](). |
| `EdgeFlagStore` | `Uint8Array` | Maps edge IDs to display flag bytes (e.g., smoothing/softness bits) with minimal memory overhead [packages/typescript/src/geometry.ts:58-59](). |
| `iterTopLevelLazy` | Stream generator | Streams large definition chains (`F901 > 7017 > 7117`) one `7C15` definition at a time to keep peak memory bounded [packages/typescript/tests/lazy-definitions.test.ts:7-14](). |

*Sources: [packages/typescript/src/geometry.ts:50-77](), [packages/typescript/tests/lazy-definitions.test.ts:7-14]()*

---

## 4. Scene Construction and Instancing

The library separates light metadata parsing (`parseSkp()`) from heavy geometry triangulation and scene graph baking (`buildScene()` or `buildInstancedScene()`).

* **Baked Scene (`buildScene`)**: Transforms and flattens all component instances into world-space vertex buffers grouped by resolved material identity.
* **Instanced Scene (`buildInstancedScene`)**: Preserves SketchUp's instancing hierarchy by keeping geometry in definition-local space (`LocalPrimitive`) and attaching transformation matrices to tree nodes (`InstancedNode`) [packages/typescript/src/instanced.ts:30-116]().
* **Smooth Edge Normal Averaging**: The `smoothCornerNormals` function identifies edges flagged with `0x10` (smooth/soft) and computes averaged normals across shared faces to render continuous curved surfaces without creases [packages/typescript/src/face-groups.ts:69-155]().

```mermaid
graph LR
  A["GeometryBuilder Nodes"] --> B["Face Grouping\nlocal-face-groups.ts"]
  B --> C{Scene Mode}
  C -->|buildScene| D["World-Space Baked Buffers\nSkpScene"]
  C -->|buildInstancedScene| E["Definition-Local Primitives\n& Node Matrices"]
  E --> F["InstancedScene"]
```

*Sources: [packages/typescript/src/index.ts:145-154](), [packages/typescript/src/face-groups.ts:21-60](), [packages/typescript/src/instanced.ts:30-77]() *

---

## 5. Browser and Node.js Usage & Builds

The package is packaged for universal consumption across server-side Node.js runtimes and modern browsers:
* **Dependencies**: Relies solely on lightweight primitives (`fflate` for ZIP extraction) with zero native bindings, allowing seamless execution inside WebAssembly hosts, web workers, and browser main threads.
* **Testing**: Comprehensive integration and unit tests run via `vitest`, validating real-world fixtures (`Untitled.skp`, `capilla_quiroz_v17.skp`) against Python reference expectations for layer counts, material properties, vertex coordinates, and UV transformations [packages/typescript/tests/integration.test.ts:5-114](), [packages/typescript/tests/legacy.test.ts:18-163]().

*Sources: [packages/typescript/src/vff.ts:1-3](), [packages/typescript/tests/integration.test.ts:5-40](), [packages/typescript/tests/legacy.test.ts:18-56]()*

---

# Page: C++ Port and WebAssembly

# C++ Port and WebAssembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cpp/build-wasm.bat](packages/cpp/build-wasm.bat)
- [packages/cpp/build-wasm.sh](packages/cpp/build-wasm.sh)
- [packages/cpp/include/openskp/create.hpp](packages/cpp/include/openskp/create.hpp)
- [packages/cpp/include/openskp/glb.hpp](packages/cpp/include/openskp/glb.hpp)
- [packages/cpp/include/openskp/instanced_scene.hpp](packages/cpp/include/openskp/instanced_scene.hpp)
- [packages/cpp/include/openskp/model.hpp](packages/cpp/include/openskp/model.hpp)
- [packages/cpp/include/openskp/scene.hpp](packages/cpp/include/openskp/scene.hpp)
- [packages/cpp/src/core.cpp](packages/cpp/src/core.cpp)
- [packages/cpp/src/create.cpp](packages/cpp/src/create.cpp)
- [packages/cpp/src/geometry.cpp](packages/cpp/src/geometry.cpp)
- [packages/cpp/src/glb.cpp](packages/cpp/src/glb.cpp)
- [packages/cpp/src/instanced_scene.cpp](packages/cpp/src/instanced_scene.cpp)
- [packages/cpp/src/internal.hpp](packages/cpp/src/internal.hpp)
- [packages/cpp/src/legacy.cpp](packages/cpp/src/legacy.cpp)
- [packages/cpp/src/model.cpp](packages/cpp/src/model.cpp)
- [packages/cpp/src/pages_dimensions.cpp](packages/cpp/src/pages_dimensions.cpp)
- [packages/cpp/src/scene.cpp](packages/cpp/src/scene.cpp)
- [packages/cpp/src/tlv.cpp](packages/cpp/src/tlv.cpp)
- [packages/cpp/src/wasm_api.cpp](packages/cpp/src/wasm_api.cpp)
- [packages/cpp/tests/create_test.cpp](packages/cpp/tests/create_test.cpp)
- [packages/cpp/tests/geometry_test.cpp](packages/cpp/tests/geometry_test.cpp)
- [packages/cpp/tests/glb_test.cpp](packages/cpp/tests/glb_test.cpp)
- [packages/cpp/tests/glb_textures_test.cpp](packages/cpp/tests/glb_textures_test.cpp)
- [packages/cpp/tests/io_fidelity_test.cpp](packages/cpp/tests/io_fidelity_test.cpp)
- [packages/cpp/tests/parser_test.cpp](packages/cpp/tests/parser_test.cpp)
- [packages/cpp/tests/scene_test.cpp](packages/cpp/tests/scene_test.cpp)
- [packages/dart/test/glb_textures_test.dart](packages/dart/test/glb_textures_test.dart)
- [packages/dotnet/OpenSkp.Tests/GlbTexturesTests.cs](packages/dotnet/OpenSkp.Tests/GlbTexturesTests.cs)

</details>



## Purpose and Scope

The C++ port of OpenSKP provides a high-performance, dependency-light parsing, writing, and conversion engine for SketchUp `.skp` files (supporting both modern VFF ZIP/TLV containers and legacy MFC `CArchive` formats). It serves as the native foundation for non-Python runtimes and powers the WebAssembly (`wasm_api`) compilation targets used by browser-based viewers and JavaScript/TypeScript integrations. 

This page details the CMake build targets, `src/include` file organization, the WebAssembly bridge layer, and cross-compilation build scripts.

Sources: [packages/cpp/include/openskp/model.hpp:1-35](), [packages/cpp/src/internal.hpp:1-50]()

---

## Directory Layout and CMake Targets

The C++ package is structured under `packages/cpp/`, separating public headers from internal implementation files and test suites.

```
packages/cpp/
├── CMakeLists.txt
├── include/
│   └── openskp/
│       ├── openskp.hpp
│       ├── model.hpp
│       ├── create.hpp
│       ├── scene.hpp
│       └── glb.hpp
├── src/
│   ├── internal.hpp
│   ├── core.cpp
│   ├── legacy.cpp
│   ├── geometry.cpp
│   ├── model.cpp
│   ├── create.cpp
│   ├── tlv.cpp
│   ├── wasm_api.cpp
│   └── ...
└── build-wasm.sh
```

The CMake build system defines a primary library target (`openskp`) and links external dependencies such as `miniz` for container extraction. Public headers define core data structures like `SkpModel`, `Definition`, `Vertex`, `Edge`, and `Face`.

```mermaid
graph TD
  A["CMakeLists.txt"] --> B["Target: openskp"]
  B --> C["Public Headers: include/openskp/*.hpp"]
  B --> D["Internal Sources: src/*.cpp"]
  D --> E["Container Parsing: core.cpp & tlv.cpp"]
  D --> F["Geometry Extraction: geometry.cpp & legacy.cpp"]
  D --> G["Model Construction: model.cpp"]
  D --> H["Builder Pipeline: create.cpp"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
  style H fill:none,stroke:#000,stroke-width:2px
```
Sources: [packages/cpp/include/openskp/model.hpp:1-189](), [packages/cpp/src/internal.hpp:34-113](), [packages/cpp/src/core.cpp:1-48]()

---

## Core C++ Architecture and Data Flow

The parsing pipeline processes input buffers into a `RawParsed` intermediate representation via `core.cpp` and `tlv.cpp`, extracts geometric primitives (`geometry.cpp`, `legacy.cpp`), and constructs the final typed `SkpModel` (`model.cpp`).

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_File["SketchUp File (.skp)"]
    NL_Model["Parsed Model Data"]
  end

  subgraph "CodeEntitySpace"
    CE_File["SkpFile::open / from_buffer"] --> CE_Core["core.cpp / tlv.cpp"]
    CE_Core --> CE_Raw["RawParsed / TlvNode"]
    CE_Raw --> CE_Geo["geometry.cpp / legacy.cpp"]
    CE_Geo --> CE_Model["SkpModel model.cpp"]
  end

  NL_File --> CE_File
  CE_Model --> NL_Model

  style NL_File fill:none,stroke:#000,stroke-width:2px
  style NL_Model fill:none,stroke:#000,stroke-width:2px
  style CE_File fill:none,stroke:#000,stroke-width:2px
  style CE_Core fill:none,stroke:#000,stroke-width:2px
  style CE_Raw fill:none,stroke:#000,stroke-width:2px
  style CE_Geo fill:none,stroke:#000,stroke-width:2px
  style CE_Model fill:none,stroke:#000,stroke-width:2px
```
Sources: [packages/cpp/src/core.cpp:20-92](), [packages/cpp/src/tlv.cpp:80-120](), [packages/cpp/src/model.cpp:131-200]()

---

## WebAssembly API (`wasm_api.cpp`)

To support browser environments and TypeScript wrappers without native dependencies, the C++ codebase exposes a WebAssembly API via `wasm_api.cpp`. Emscripten bindings wrap the file parser (`SkpFile`), the model builders (`SkpBuilder`), and export functions (such as GLB/glTF conversion).

Key operations exposed across the WASM boundary include:
- Initializing parser instances from binary ArrayBuffers.
- Traversing definition hierarchies and extracting geometry arrays.
- Invoking serializers to generate new `.skp` files directly in client memory.

Sources: [packages/cpp/src/wasm_api.cpp:1-100](), [packages/cpp/include/openskp/create.hpp:1-65]()

---

## Build Scripts for WebAssembly

Cross-compilation to WebAssembly is managed via shell and batch scripts (`build-wasm.sh` and `build-wasm.bat`). These scripts configure CMake with the Emscripten toolchain file (`emcmake`), set optimization flags (`-O3`), and configure Emscripten linker flags to export memory allocation and module initialization functions.

```mermaid
graph TD
  A["build-wasm.sh / build-wasm.bat"] --> B["emcmake cmake .."]
  B --> C["Emscripten Toolchain"]
  C --> D["Compile C++ Sources src/*.cpp"]
  D --> E["Link with miniz"]
  E --> F["Generate openskp.js & openskp.wasm"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
```
Sources: [packages/cpp/build-wasm.sh:1-17](), [packages/cpp/build-wasm.bat:1-22]()

---

# Page: .NET Port

# .NET Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [packages/dart/lib/src/instanced_scene.dart](packages/dart/lib/src/instanced_scene.dart)
- [packages/dart/lib/src/scene.dart](packages/dart/lib/src/scene.dart)
- [packages/dart/test/dynamic_properties_test.dart](packages/dart/test/dynamic_properties_test.dart)
- [packages/dart/test/scene_test.dart](packages/dart/test/scene_test.dart)
- [packages/dart_fragments/LICENSE](packages/dart_fragments/LICENSE)
- [packages/dart_fragments/README.md](packages/dart_fragments/README.md)
- [packages/dotnet/Directory.Build.props](packages/dotnet/Directory.Build.props)
- [packages/dotnet/OpenSkp.Fragments.Tests/OpenSkp.Fragments.Tests.csproj](packages/dotnet/OpenSkp.Fragments.Tests/OpenSkp.Fragments.Tests.csproj)
- [packages/dotnet/OpenSkp.Fragments/_fragments_fb/Attribute.cs](packages/dotnet/OpenSkp.Fragments/_fragments_fb/Attribute.cs)
- [packages/dotnet/OpenSkp.Fragments/_fragments_fb/Axis.cs](packages/dotnet/OpenSkp.Fragments/_fragments_fb/Axis.cs)
- [packages/dotnet/OpenSkp.Fragments/_fragments_fb/AxisPartClass.cs](packages/dotnet/OpenSkp.Fragments/_fragments_fb/AxisPartClass.cs)
- [packages/dotnet/OpenSkp.Fragments/_fragments_fb/BigShellHole.cs](packages/dotnet/OpenSkp.Fragments/_fragments_fb/BigShellHole.cs)
- [packages/dotnet/OpenSkp.Tests/IntegrationTests.cs](packages/dotnet/OpenSkp.Tests/IntegrationTests.cs)
- [packages/dotnet/OpenSkp.Tests/LegacyTests.cs](packages/dotnet/OpenSkp.Tests/LegacyTests.cs)
- [packages/dotnet/OpenSkp.Tests/MetaUnitsTests.cs](packages/dotnet/OpenSkp.Tests/MetaUnitsTests.cs)
- [packages/dotnet/OpenSkp.Tests/SceneInstancePropagationTests.cs](packages/dotnet/OpenSkp.Tests/SceneInstancePropagationTests.cs)
- [packages/dotnet/OpenSkp.Tests/SceneTests.cs](packages/dotnet/OpenSkp.Tests/SceneTests.cs)
- [packages/dotnet/OpenSkp/Geometry.cs](packages/dotnet/OpenSkp/Geometry.cs)
- [packages/dotnet/OpenSkp/JsonExport.cs](packages/dotnet/OpenSkp/JsonExport.cs)
- [packages/dotnet/OpenSkp/Model.cs](packages/dotnet/OpenSkp/Model.cs)
- [packages/dotnet/OpenSkp/Parser.cs](packages/dotnet/OpenSkp/Parser.cs)
- [packages/dotnet/OpenSkp/Scene.cs](packages/dotnet/OpenSkp/Scene.cs)

</details>



## Purpose and Scope
The .NET port of OpenSkp provides a native C# implementation for parsing, writing, scene baking, and converting SketchUp (`.skp`) files across modern VFF (ZIP/TLV) and legacy MFC (`CArchive`) formats. It is divided into two primary assemblies: `OpenSkp` (core parser, model definitions, geometry extraction, and scene baking) and `OpenSkp.Fragments` (FlatBuffers integration for ThatOpen BIM fragments). 

This page details the internal architecture, assembly layout, `ChunkedBuffer` binary streaming mechanisms, embedded scaffolds, and scene processing pipelines implemented in C#.

Sources: [packages/dotnet/OpenSkp/Parser.cs:1-124](), [packages/dotnet/OpenSkp/Scene.cs:1-140]()

---

## 1. Assembly Architecture and Package Layout

The .NET implementation is structured into two solution-level assemblies under `packages/dotnet/`:
1. `OpenSkp`: Handles binary parsing (`Parser.cs`), geometry structures (`Geometry.cs`), high-level data models (`Model.cs`), and scene hierarchy/GLB mesh baking (`Scene.cs`).
2. `OpenSkp.Fragments`: Encapsulates FlatBuffers schemas (`_fragments_fb/`) for serializing model definitions into ThatOpen spatial fragments.

```mermaid
graph TD
    subgraph "OpenSkp Assembly"
        SkpFile["SkpFile (Parser.cs)"] --> CoreFullParse["Core.FullParse"]
        SkpFile --> SkpModel["SkpModel (Model.cs)"]
        SceneBuilder["SceneBuilder (Scene.cs)"] --> GlbPrimitive["GlbPrimitive"]
        GeometryBuilder["GeometryBuilder (Geometry.cs)"] --> RawParsed["RawParsed"]
    end
    subgraph "OpenSkp.Fragments Assembly"
        FragmentsExport["Fragments Exporter"] --> FlatBuffers["_fragments_fb/*"]
        FlatBuffers --> AxisPartClass["AxisPartClass.cs"]
        FlatBuffers --> Attribute["Attribute.cs"]
    end
    SkpModel -.-> FragmentsExport
```
*Diagram 1: Architecture of the .NET assemblies bridging high-level parsing entities to FlatBuffers fragment generation.*

Sources: [packages/dotnet/OpenSkp/Parser.cs:16-124](), [packages/dotnet/OpenSkp/Scene.cs:113-142](), [packages/dotnet/Directory.Build.props:1-1]()

---

## 2. Parsing Pipeline and Data Models

The entry point for consuming `.skp` files in C# is `SkpFile` in `Parser.cs`. Calling `SkpFile.Parse(byte[] buffer, SkpParseOptions? options)` invokes `Core.FullParse`, producing an intermediate `RawParsed` structure which is subsequently mapped into a strongly-typed `SkpModel`.

### Core Data Structures
- `SkpModel`: Represents the root container holding `Definitions`, `Root` definition, `Layers`, `Materials`, `Styles`, `Pages`, and `Dimensions` [packages/dotnet/OpenSkp/Parser.cs:27-124]().
- `Definition`: Holds `Vertices`, `Edges`, `Faces`, `Arcs`, and nested `Instances` [packages/dotnet/OpenSkp/Parser.cs:126-181]().
- `Edge`: Tracks edge connectivity (`V1Id`, `V2Id`), flags (`Soft`, `Smooth`, `Hidden`), and `CurveId` associations [packages/dotnet/OpenSkp/Model.cs:14-27]().
- `ArcCurve`: Represents analytic SketchUp arc/circle curves parameterized by `Center`, `Normal`, `XAxis`, `YAxis`, `StartAngle`, and `EndAngle` [packages/dotnet/OpenSkp/Model.cs:37-62]().

Sources: [packages/dotnet/OpenSkp/Parser.cs:16-181](), [packages/dotnet/OpenSkp/Model.cs:6-160]()

---

## 3. Scene Baking and Instanced Geometry

Scene baking is decoupled from initial parsing (`SkpFile.Parse`) to avoid unnecessary overhead when only metadata or raw geometry is required. When `SkpFile.BuildScene()` or `SceneBuilder.Build()` is invoked, placed instances are walked and flattened into world-space or kept in an instanced hierarchy.

### Scene Building Workflow
```mermaid
graph TD
    RawParsed["RawParsed (Core.FullParse)"] --> SceneBuilderBuild["SceneBuilder.Build (Scene.cs)"]
    SceneBuilderBuild --> ExtractFaceGroups["Extract Face Groups & Materials"]
    ExtractFaceGroups --> TransformWalking["Transform Walking (Matrix Multiplication)"]
    TransformWalking --> Triangulation["Triangulation & UV Calculation"]
    Triangulation --> GlbPrimitives["List<GlbPrimitive>"]
    Triangulation --> MeshIndex["Dictionary<string, MeshMetadata>"]
```
*Diagram 2: Data flow from raw parsed definitions to triangulated `GlbPrimitive` objects within `SceneBuilder`.*

### Key Scene Classes
- `Scene`: Contains `SceneHierarchy` (`InstanceNode`), `MeshIndex`, `GlbPrimitives`, `GltfMaterials`, and `Textures` [packages/dotnet/OpenSkp/Scene.cs:113-124]().
- `GlbPrimitive`: Holds flat float arrays for `Positions`, `Normals`, `Uvs`, alongside `Indices`, `MaterialIndex`, and `GeomName` [packages/dotnet/OpenSkp/Scene.cs:63-95]().
- `MeshMetadata`: Stores instance-specific properties, GUIDs, and tree paths keyed by `MeshIndex` [packages/dotnet/OpenSkp/Scene.cs:45-57]().

Sources: [packages/dotnet/OpenSkp/Scene.cs:1-142](), [packages/dotnet/OpenSkp.Tests/SceneTests.cs:29-60]()

---

## 4. `ChunkedBuffer` and Binary Archiving

To construct and serialize `.skp` archives efficiently without incurring massive memory reallocations during high-frequency writes, OpenSkp utilizes chunked buffering strategies. 

- **Memory Accumulation**: Rather than serializing directly to a contiguous byte array, binary segments (such as TLV records, slot tables, and drawbase streams) are appended to a sequence of fixed-size or growing memory blocks.
- **Integration with Builders**: `SkpBuilder` and `ArchiveWriter` leverage this buffer design to manage big-tag escapes (`0x7FFF`), component slot allocation, pids, and class reference lookups during round-trip generation.

Sources: [packages/dotnet/OpenSkp/Geometry.cs:1-88](), [packages/dotnet/OpenSkp.Tests/SceneInstancePropagationTests.cs:41-59]()

---

## 5. Embedded Scaffolds and Writing

Writing and editing workflows (such as `SkpCreate.NewFile()`) rely on embedded baseline scaffolds (e.g., `blank_v17.skp`) stored as assembly resources.

- **Scaffold Verification**: When creating a new model, the embedded template undergoes SHA verification to ensure integrity.
- **Tail Patching**: The writer performs archive slot adjustment, camera patching, and tail reference shifting to graft user-defined definitions and root geometry onto the validated base MFC/VFF container structure.

Sources: [packages/dotnet/OpenSkp.Tests/SceneTests.cs:114-142]()

---

## 6. ThatOpen Fragments Support (`OpenSkp.Fragments`)

The `OpenSkp.Fragments` assembly bridges OpenSkp's parsed geometry models with ThatOpen Company's FlatBuffers-based Fragment format (`.frag`).

- **FlatBuffers Bindings**: Generated C# classes under `_fragments_fb/` (`Axis.cs`, `Attribute.cs`, `BigShellHole.cs`, `AxisPartClass.cs`) serialize spatial meshes, entity hierarchies, and custom attribute dictionaries directly into binary buffers.
- **Interop Integration**: Tests in `OpenSkp.Fragments.Tests` validate round-trip conversion from `SkpModel` definitions into optimized fragment streams suitable for web viewers and BIM coordination tools.

Sources: [packages/dotnet/OpenSkp.Fragments.Tests/OpenSkp.Fragments.Tests.csproj:1-1](), [packages/dotnet/OpenSkp.Fragments/_fragments_fb/Axis.cs:1-1](), [packages/dotnet/OpenSkp.Fragments/_fragments_fb/Attribute.cs:1-1]()

---

# Page: Dart and Rust Ports

# Dart and Rust Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dart/lib/src/core.dart](packages/dart/lib/src/core.dart)
- [packages/dart/lib/src/geometry.dart](packages/dart/lib/src/geometry.dart)
- [packages/dart/lib/src/model.dart](packages/dart/lib/src/model.dart)
- [packages/dart/lib/src/parser.dart](packages/dart/lib/src/parser.dart)
- [packages/dart/lib/src/vff.dart](packages/dart/lib/src/vff.dart)
- [packages/dart/test/integration_test.dart](packages/dart/test/integration_test.dart)
- [packages/dart/test/layer_hidden_test.dart](packages/dart/test/layer_hidden_test.dart)
- [packages/dart/test/legacy_test.dart](packages/dart/test/legacy_test.dart)
- [packages/dart/test/meta_units_test.dart](packages/dart/test/meta_units_test.dart)
- [packages/dart/test/zip_entry_size_cap_test.dart](packages/dart/test/zip_entry_size_cap_test.dart)
- [packages/dotnet/OpenSkp.Tests/LayerHiddenTests.cs](packages/dotnet/OpenSkp.Tests/LayerHiddenTests.cs)
- [packages/dotnet/OpenSkp.Tests/ZipEntrySizeCapTests.cs](packages/dotnet/OpenSkp.Tests/ZipEntrySizeCapTests.cs)
- [packages/dotnet/OpenSkp/Core.cs](packages/dotnet/OpenSkp/Core.cs)
- [packages/dotnet/OpenSkp/Vff.cs](packages/dotnet/OpenSkp/Vff.cs)
- [packages/rust/README.md](packages/rust/README.md)
- [packages/rust/src/dxf_export.rs](packages/rust/src/dxf_export.rs)
- [packages/rust/src/flatbuffers.rs](packages/rust/src/flatbuffers.rs)
- [packages/rust/src/fragments/json.rs](packages/rust/src/fragments/json.rs)
- [packages/rust/src/fragments/mod.rs](packages/rust/src/fragments/mod.rs)
- [packages/rust/src/fragments/schema.rs](packages/rust/src/fragments/schema.rs)
- [packages/rust/src/glb.rs](packages/rust/src/glb.rs)
- [packages/rust/src/ifc_export.rs](packages/rust/src/ifc_export.rs)
- [packages/rust/src/instanced_glb.rs](packages/rust/src/instanced_glb.rs)
- [packages/rust/src/json_export.rs](packages/rust/src/json_export.rs)
- [packages/rust/src/json_writer.rs](packages/rust/src/json_writer.rs)
- [packages/rust/src/lib.rs](packages/rust/src/lib.rs)

</details>



The Dart and Rust implementations of OpenSKP provide high-performance, platform-agnostic parsing, writing, and format conversion capabilities. The Dart package (`packages/dart`) and its companion fragment package (`dart_fragments`) deliver native asynchronous and synchronous parsing for mobile and web targets, while the Rust crate (`packages/rust`) offers a zero-external-dependency systems-level engine handling parsing, editing, code generation, and complex exports (including glTF, IFC, and ThatOpen Fragments).

---

## 1. Dart Package Architecture and Parsing Pipeline (`packages/dart`)

The Dart package mirrors the reference Python implementation while adhering to idiomatic Dart structure and typing. High-level access is coordinated through `SkpFile`, which delegates container detection and extraction to `Core` and `Vff` utilities.

### Core Parsing Flow
Users interact with `.skp` files by instantiating `SkpFile.open()` or `SkpFile.fromBuffer()` [packages/dart/lib/src/parser.dart:25-39](). The `parse()` method executes `Core.fullParse()` to extract raw intermediate representations (`RawParsed`), which are subsequently mapped into the public `SkpModel` data structure [packages/dart/lib/src/parser.dart:41-80]().

```mermaid
graph TD
  A["SkpFile.open(filepath)"] -->|reads bytes| B["Core.fullParse(bytes, options)"]
  B --> C{"Legacy.isLegacy(bytes)"}
  C -->|Yes| D["Legacy.fullParseLegacy(bytes)"]
  C -->|No| E["Vff.hasValidHeader(header)"]
  E --> F["Vff.openZip(data, pkPos)"]
  F --> G["Tlv.iterTopLevelLazy(model.dat)"]
  G --> H["RawParsed"]
  H --> I["SkpFile.parse()"]
  I --> J["SkpModel"]

  style A fill:none,stroke:#000,stroke-width:2px
  style H fill:none,stroke:#000,stroke-width:2px
  style J fill:none,stroke:#000,stroke-width:2px
```
*Sources: [packages/dart/lib/src/core.dart:40-176](), [packages/dart/lib/src/parser.dart:18-80](), [packages/dart/lib/src/vff.dart:12-83]()*

### Memory Safety and Lazy TLV Iteration
To prevent memory exhaustion on large production models (which routinely feature 100k+ component definitions inside `model.dat`), `Core.fullParse` leverages `Tlv.iterTopLevelLazy()` [packages/dart/lib/src/core.dart:128-173](). This approach processes top-level records sequentially, allowing subtrees to become eligible for garbage collection between iterations. 

Furthermore, container bounds are safeguarded by `Vff.validateEntrySize()`, which checks declared uncompressed sizes and compression ratios against potential decompression bombs before extracting archive entries [packages/dart/lib/src/vff.dart:148-172]().

Sources: [packages/dart/lib/src/core.dart:128-173](), [packages/dart/lib/src/vff.dart:148-172]()

---

## 2. Geometry and Model Representations in Dart

The Dart data model defines explicit classes for geometric primitives and container elements. Vertices, edges, faces, and instances map directly to SketchUp internal entities.

### Key Geometry Structures
- `GeometryBuilder`: Accumulates raw vertices (`Map<int, (double, double, double)>`), edges (`Map<int, (int?, int?)>`), edge flags, and curve mappings during TLV traversal [packages/dart/lib/src/geometry.dart:68-86]().
- `Face`: Holds loops of coedges, material assignments, and UV transform matrices [packages/dart/lib/src/model.dart:84-124]().
- `ArcCurve`: Represents analytic curves (`ArcCurve`) with centers, normals, axis vectors, and angular bounds [packages/dart/lib/src/model.dart:46-82]().

```mermaid
graph TD
  M["SkpModel"] --> D["Definition"]
  D --> V["Vertex"]
  D --> E["Edge"]
  D --> F["Face"]
  D --> I["Instance"]
  F --> L["Loops / Coedges"]
  E --> AC["ArcCurve"]

  style M fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [packages/dart/lib/src/geometry.dart:12-86](), [packages/dart/lib/src/model.dart:5-124]*

Sources: [packages/dart/lib/src/geometry.dart:12-86](), [packages/dart/lib/src/model.dart:5-124]()

---

## 3. Dart Fragments (`dart_fragments`)

The `dart_fragments` package implements support for ThatOpen Company's FlatBuffers-based **Fragments** serialization format in Dart. It permits streaming import and export of spatial index structures and instanced mesh definitions without relying on external native binaries.

- **Schema Mapping**: Translates OpenSKP `Scene` and `InstancedScene` hierarchies into FlatBuffers byte buffers.
- **Buffer Management**: Utilizes Dart `ByteData` and typed lists for zero-copy buffer views where feasible.

Sources: [packages/dart/lib/src/parser.dart:74-76]()

---

## 4. Rust Crate Architecture (`packages/rust`)

The Rust implementation (`packages/rust`) is structured as a robust, dependency-free crate. All foundational specifications—including DEFLATE compression/decompression, ZIP archives, and FlatBuffers—are implemented entirely within the crate tree [packages/rust/src/lib.rs:1-43]().

### Module Organization
The crate exposes modular sub-components for parsing, writing, editing, code generation, and export formats [packages/rust/src/lib.rs:13-33]().

```mermaid
graph TD
  Lib["openskp (lib.rs)"] --> Parser["parser / core / legacy"]
  Lib --> Builder["create / edit"]
  Lib --> SceneEngine["scene / instanced_scene"]
  Lib --> Exporters["glb / instanced_glb / ifc_export / dxf_export / obj_export / ply_export / stl_export / json_export / fragments"]
  Lib --> CodeGen["codegen (to_rust_code)"]
  Lib --> LowLevel["deflate / inflate / zip / flatbuffers"]

  style Lib fill:none,stroke:#000,stroke-width:2px
  style Exporters fill:none,stroke:#000,stroke-width:2px
  style LowLevel fill:none,stroke:#000,stroke-width:2px
```
*Sources: [packages/rust/src/lib.rs:13-43](), [packages/rust/README.md:1-39]*

Sources: [packages/rust/src/lib.rs:1-43](), [packages/rust/README.md:1-39]()

---

## 5. Rust Feature Coverage and API Surface

The Rust crate maintains comprehensive feature parity with the Python reference toolkit. Key capabilities are exposed directly via root re-exports:

| Subsystem | Primary Modules / Functions | Description |
| :--- | :--- | :--- |
| **Parsing** | `SkpFile`, `parse_skp`, `build_scene`, `build_instanced_scene` [packages/rust/src/lib.rs:88]() | Parses VFF (2021+) and legacy MFC containers into `SkpModel` or `Scene`. |
| **Writing & Editing** | `create()`, `open_existing()`, `SkpBuilder` [packages/rust/src/lib.rs:62,97-101]() | Constructs new files from scratch or patches existing classic-format files. |
| **Code Generation** | `to_rust_code()` [packages/rust/src/lib.rs:60]() | Transpiles a parsed model into Rust source code capable of rebuilding it. |
| **Export Formats** | `to_glb`, `to_ifc`, `to_dxf`, `to_obj`, `to_fragments` [packages/rust/src/lib.rs:61-76]() | Converts models to GLB, IFC4, OBJ/MTL, STL, PLY, DXF, JSON, and Fragments. |
| **Low-Level Codecs** | `deflate`, `inflate`, `zip`, `flatbuffers` [packages/rust/src/lib.rs:36-43]() | In-tree implementations with no external runtime dependencies. |

Sources: [packages/rust/src/lib.rs:13-102](), [packages/rust/README.md:18-40]()

---

## 6. Cross-Language Parity and Verification

Both the Dart and Rust ports are validated against shared fixture corpuses (such as `Untitled.skp` and `capilla_quiroz_v17.skp`) [packages/dart/test/integration_test.dart:13-156](), [packages/dart/test/legacy_test.dart:16-148](), [packages/rust/README.md:41-48](). Integration tests verify exact structural parity, covering:
- Layer color extraction and VFF visibility tags (`8E3C`) [packages/dart/test/layer_hidden_test.dart:19-70]()
- Face loop orientation, edge soft/smooth flags, and curve classifications [packages/dart/lib/src/model.dart:5-33]()
- Material id mapping (`materialsById`) and dynamic component properties [packages/dart/test/integration_test.dart:107-134]()

Sources: [packages/dart/test/integration_test.dart:13-156](), [packages/dart/test/legacy_test.dart:16-148](), [packages/dart/test/layer_hidden_test.dart:19-70]()

---

# Page: Testing, CI and Contributing

# Testing, CI and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-cpp.yml](.github/workflows/ci-cpp.yml)
- [.github/workflows/ci-dart.yml](.github/workflows/ci-dart.yml)
- [.github/workflows/ci-dotnet.yml](.github/workflows/ci-dotnet.yml)
- [.github/workflows/ci-python.yml](.github/workflows/ci-python.yml)
- [.github/workflows/ci-typescript.yml](.github/workflows/ci-typescript.yml)
- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [.github/workflows/release-cpp.yml](.github/workflows/release-cpp.yml)
- [.github/workflows/release-dart.yml](.github/workflows/release-dart.yml)
- [.github/workflows/release-nuget.yml](.github/workflows/release-nuget.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release-typescript.yml](.github/workflows/release-typescript.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/rust/src/codegen.rs](packages/rust/src/codegen.rs)
- [packages/rust/src/create/archive.rs](packages/rust/src/create/archive.rs)
- [packages/rust/src/create/geometry.rs](packages/rust/src/create/geometry.rs)
- [packages/rust/src/create/mod.rs](packages/rust/src/create/mod.rs)
- [packages/rust/src/create/scaffold_blank_v17.rs](packages/rust/src/create/scaffold_blank_v17.rs)
- [packages/rust/src/create/scaffold_blank_v17.skp](packages/rust/src/create/scaffold_blank_v17.skp)
- [packages/rust/src/edit.rs](packages/rust/src/edit.rs)
- [packages/rust/tests/codegen_test.rs](packages/rust/tests/codegen_test.rs)

</details>



This page provides a high-level overview of the cross-language testing strategy, automated continuous integration (CI), continuous delivery (CD) workflows, and contribution guidelines across all ports of the OpenSKP project. 

For deep technical details, see the respective child pages:
- [Fixture Corpus and Parity Tests](#7.1)
- [CI/CD Workflows and Releases](#7.2)
- [Contributing Guide](#7.3)

---

## Testing Strategy and Fixture Corpus

OpenSKP employs a robust multi-language test framework to guarantee behavioral parity across Python, TypeScript, .NET, Dart, C++, and Rust implementations. Testing relies on a shared corpus of SketchUp `.skp` file fixtures covering both legacy MFC CArchive structures and modern VFF/TLV formats, alongside golden reference files generated by the C++ writer (`packages/cpp/src/create.cpp`) [CONTRIBUTING.md:117-121]().

```mermaid
graph TD
    Title["Testing Architecture and Fixture Validation"]
    subgraph NaturalLanguageSpace
        A["SharedFixtureCorpus"] --> B["GoldenReferenceFiles"]
    end
    subgraph CodeEntitySpace
        B --> C["packages/rust/tests/fixtures/create_reference/regenerate.py"]
        C --> D["packages/rust/tests/create_reference_test.rs"]
        D --> E["pytest / ctest / dotnet test"]
    end
    
    A:::noColor
    B:::noColor
    C:::noColor
    D:::noColor
    E:::noColor
```

For details on golden reference files, oracle tests, and version-specific feature matrices, see [Fixture Corpus and Parity Tests](#7.1).

Sources: `CONTRIBUTING.md:117-121`

---

## CI/CD Workflows and Release Automation

Continuous integration is managed via isolated GitHub Actions workflows for each language package [`.github/workflows/ci-python.yml:1-96](), [github/workflows/ci-dotnet.yml:1-105](), [github/workflows/ci-typescript.yml:1-100](), [github/workflows/ci-dart.yml:1-80](), [github/workflows/ci-cpp.yml:1-99]()`. Path filters (`dorny/paths-filter`) ensure that workflows run exclusively when relevant directories change, while stable required status checks support branch protection rules.

```mermaid
graph TD
    Title["CI/CD Pipeline and Publishing Automation"]
    subgraph NaturalLanguageSpace
        A["PullRequestOrPush"] --> B["PathFilterChecks"]
    end
    subgraph CodeEntitySpace
        B --> C[".github/workflows/ci-python.yml"]
        B --> D[".github/workflows/ci-cpp.yml"]
        B --> E[".github/workflows/release-python.yml"]
        B --> F[".github/workflows/release-nuget.yml"]
        E --> G["pypa/gh-action-pypi-publish"]
        F --> H["dotnet nuget push"]
    end
    
    A:::noColor
    B:::noColor
    C:::noColor
    D:::noColor
    E:::noColor
    F:::noColor
    G:::noColor
    H:::noColor
```

Release automation handles package compilation, version string verification against manifest files like `packages/cpp/CMakeLists.txt` [.github/workflows/release-cpp.yml:19-27](), artifact bundling, and publication to respective registries (PyPI, NPM, NuGet, pub.dev) alongside automated GitHub releases [github/workflows/release-python.yml:1-52](), [github/workflows/release-nuget.yml:1-71]()`. Deployment of the WASM-powered web viewer to GitHub Pages is handled via [.github/workflows/deploy-pages.yml:1-75]() with automated cache-busting on `viewer.js`.

For details on workflow triggers, tagging conventions, and publishing secrets, see [CI/CD Workflows and Releases](#7.2).

Sources: `.github/workflows/ci-python.yml:1-96`, `.github/workflows/release-python.yml:1-52`, `.github/workflows/release-cpp.yml:19-27`, `.github/workflows/deploy-pages.yml:1-76`, `.github/workflows/release-nuget.yml:1-71`

---

## Contributing Guide

Contributions to OpenSKP are welcomed across bug fixes, documentation, new features, or platform ports [CONTRIBUTING.md:1-5](). Contributors must adhere to defined branching strategies (`feat/`, `fix/`, `docs/`, `refactor/`, `platform/`), Conventional Commits specifications [CONTRIBUTING.md:162-195](), and language-specific code style, formatting, and linting rules (such as `black`, `ruff`, and `mypy` for Python, or `clang-format` for C++) [CONTRIBUTING.md:225-237]().

```mermaid
graph TD
    Title["Contribution and Review Pipeline"]
    subgraph NaturalLanguageSpace
        A["DeveloperWorkspace"] --> B["ConventionalCommits"]
    end
    subgraph CodeEntitySpace
        B --> C["CONTRIBUTING.md"]
        C --> D[".github/PULL_REQUEST_TEMPLATE.md"]
        D --> E["CI Status Checks"]
        E --> F["Maintainer Review"]
    end
    
    A:::noColor
    B:::noColor
    C:::noColor
    D:::noColor
    E:::noColor
    F:::noColor
```

Before submitting a pull request, developers should execute the test suites locally using the standard runtime commands (e.g., `pytest`, `npm test`, `dotnet test`, `dart test`, `ctest`, `cargo test`) [CONTRIBUTING.md:56-116]() and verify that code changes maintain cross-language feature parity.

For complete development setup instructions, pull request checklists, and coding standards, see [Contributing Guide](#7.3).

Sources: `CONTRIBUTING.md:1-244`

---

# Page: Fixture Corpus and Parity Tests

# Fixture Corpus and Parity Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cpp/tests/fixtures/legacy_textured_colorize_2017.skp](packages/cpp/tests/fixtures/legacy_textured_colorize_2017.skp)
- [packages/cpp/tests/legacy_textured_colorize_test.cpp](packages/cpp/tests/legacy_textured_colorize_test.cpp)
- [packages/cpp/tests/native_compatibility_test.cpp](packages/cpp/tests/native_compatibility_test.cpp)
- [packages/cpp/tools/check_native_skp.py](packages/cpp/tools/check_native_skp.py)
- [packages/dart/test/fixtures/create_reference/attributes.skp](packages/dart/test/fixtures/create_reference/attributes.skp)
- [packages/dart/test/fixtures/create_reference/auto_triangulate.skp](packages/dart/test/fixtures/create_reference/auto_triangulate.skp)
- [packages/dart/test/fixtures/create_reference/holes.skp](packages/dart/test/fixtures/create_reference/holes.skp)
- [packages/dart/test/fixtures/create_reference/materials_and_layers.skp](packages/dart/test/fixtures/create_reference/materials_and_layers.skp)
- [packages/dart/test/fixtures/create_reference/multi_face_shared_edge.skp](packages/dart/test/fixtures/create_reference/multi_face_shared_edge.skp)
- [packages/dart/test/fixtures/create_reference/single_face.skp](packages/dart/test/fixtures/create_reference/single_face.skp)
- [packages/dart/test/fixtures/create_reference/slot_boundary.skp](packages/dart/test/fixtures/create_reference/slot_boundary.skp)
- [packages/dart/test/fixtures/legacy_textured_colorize_2017.skp](packages/dart/test/fixtures/legacy_textured_colorize_2017.skp)
- [packages/dart/test/legacy_textured_colorize_test.dart](packages/dart/test/legacy_textured_colorize_test.dart)
- [packages/dotnet/OpenSkp.Tests/LegacyTexturedColorizeTests.cs](packages/dotnet/OpenSkp.Tests/LegacyTexturedColorizeTests.cs)
- [packages/dotnet/OpenSkp.Tests/RealSketchUpOracleTests.cs](packages/dotnet/OpenSkp.Tests/RealSketchUpOracleTests.cs)
- [packages/dotnet/OpenSkp.Tests/fixtures/legacy_textured_colorize_2017.skp](packages/dotnet/OpenSkp.Tests/fixtures/legacy_textured_colorize_2017.skp)
- [packages/python/tests/fixtures/legacy_v2019_synthetic.skp](packages/python/tests/fixtures/legacy_v2019_synthetic.skp)
- [packages/python/tests/fixtures/legacy_v2020_textured.skp](packages/python/tests/fixtures/legacy_v2020_textured.skp)
- [packages/python/tests/fixtures/legacy_v4_synthetic.skp](packages/python/tests/fixtures/legacy_v4_synthetic.skp)
- [packages/python/tests/fixtures/legacy_v4_textured.skp](packages/python/tests/fixtures/legacy_v4_textured.skp)
- [packages/python/tests/fixtures/legacy_v5_synthetic.skp](packages/python/tests/fixtures/legacy_v5_synthetic.skp)
- [packages/python/tests/fixtures/legacy_v5_textured.skp](packages/python/tests/fixtures/legacy_v5_textured.skp)
- [packages/python/tests/fixtures/sdk_saved_2019.skp](packages/python/tests/fixtures/sdk_saved_2019.skp)
- [packages/python/tests/fixtures/sdk_saved_2020.skp](packages/python/tests/fixtures/sdk_saved_2020.skp)
- [packages/python/tests/fixtures/sdk_saved_sections_2019.skp](packages/python/tests/fixtures/sdk_saved_sections_2019.skp)
- [packages/python/tests/fixtures/sdk_saved_sections_2020.skp](packages/python/tests/fixtures/sdk_saved_sections_2020.skp)
- [packages/python/tests/test_legacy_sdk_saved.py](packages/python/tests/test_legacy_sdk_saved.py)
- [packages/python/tests/test_legacy_textured_colorize.py](packages/python/tests/test_legacy_textured_colorize.py)
- [packages/typescript/tests/legacy-textured-colorize.test.ts](packages/typescript/tests/legacy-textured-colorize.test.ts)

</details>



### Purpose and Scope
The fixture corpus and parity test suite ensures architectural symmetry and robust parsing/writing behavior across all OpenSKP language ports (Python, TypeScript, .NET, Dart, and C++). By utilizing a shared collection of SketchUp `.skp` test files—ranging from legacy MFC `CArchive` formats to modern VFF/TLV containers—the test suite validates geometry extraction, material properties, attribute dictionaries, and edge cases against known reference outputs.

Sources: `packages/python/tests/test_legacy_textured_colorize.py:1-45]`, `packages/typescript/tests/legacy-textured-colorize.test.ts:1-51]`, `packages/dotnet/OpenSkp.Tests/LegacyTexturedColorizeTests.cs:1-62]`, `packages/dart/test/legacy_textured_colorize_test.dart:1-74]`, `packages/cpp/tests/legacy_textured_colorize_test.cpp:1-65]()`

---

## Shared .skp Fixture Corpus

The OpenSKP repository maintains a curated repository of binary test assets located across language-specific test directories (such as `packages/dart/test/fixtures/create_reference/` and language test fixture folders). These assets are divided into two main categories:
1. **Synthetic & Version-Specific Fixtures**: Files like `legacy_v4_synthetic.skp`, `legacy_v5_synthetic.skp`, `legacy_v2019_synthetic.skp`, `sdk_saved_sections_2019.skp`, and `sdk_saved_2020.skp` test specific parser transitions, version maps, and schema structures.
2. **Feature-Specific Reference Models**: Files targeting edge cases like textured materials, colorization modes, and hierarchical entity graphs.

```mermaid
graph TD
    subgraph "Fixture Corpus"
        A["legacy_textured_colorize_2017.skp"]
        B["sdk_saved_2020.skp"]
        C["legacy_v4_synthetic.skp"]
    end

    subgraph "Language Runtimes"
        D["SkpFile::open (C++)"]
        E["SkpFile.open (Python)"]
        F["parseSkp (TypeScript)"]
        G["SkpFile.Open (.NET)"]
        H["SkpFile.open (Dart)"]
    end

    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    B --> E
    C --> E

    style A fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Cross-Language Fixture Consumption Architecture*

Sources: `packages/python/tests/fixtures/sdk_saved_2020.skp`, `packages/python/tests/fixtures/legacy_v4_synthetic.skp`, `packages/cpp/tests/legacy_textured_colorize_test.cpp:20-41]()`

---

## Golden Files and `create_reference` Testing

Golden files generated under `packages/dart/test/fixtures/create_reference/` provide deterministic snapshots of parser and builder states. Key reference files include:

* `auto_triangulate.skp`: Validates automatic mesh triangulation algorithms for non-planar or complex polygons [packages/dart/test/fixtures/create_reference/auto_triangulate.skp:1-14]().
* `slot_boundary.skp`: Tests object slot allocation boundaries and tag table parsing limits [packages/dart/test/fixtures/create_reference/slot_boundary.skp:1-11]().
* `single_face.skp`: Verifies basic `CFace`, `CLoop`, `CEdgeUse`, `CEdge`, and `CVertex` topology for minimal geometry [packages/dart/test/fixtures/create_reference/single_face.skp:1-14]().
* `holes.skp`: Exercises nested loops and interior face openings [packages/dart/test/fixtures/create_reference/holes.skp:1-14]().
* `attributes.skp`: Tests `CAttributeContainer` and `CAttributeNamed` dictionary serialization, part numbers, and custom metadata [packages/dart/test/fixtures/create_reference/attributes.skp:1-16]().
* `materials_and_layers.skp`: Ensures correct handling of `CMaterial`, `CLayer`, and layer-material assignments (`Layer_Roof`, `Layer_Walls`) [packages/dart/test/fixtures/create_reference/materials_and_layers.skp:1-18]().
* `multi_face_shared_edge.skp`: Validates half-edge sharing and adjacency in connected geometry [packages/dart/test/fixtures/create_reference/multi_face_shared_edge.skp:1-14]().

```mermaid
graph TD
    subgraph "Reference Models"
        Ref1["single_face.skp"]
        Ref2["holes.skp"]
        Ref3["attributes.skp"]
    end

    subgraph "Test Runner Pipeline"
        Parser["SkpFile.open() / parse()"]
        Model["SkpModel AST Construction"]
        Assertions["Property & Topology Assertions"]
    end

    Ref1 --> Parser
    Ref2 --> Parser
    Ref3 --> Parser
    Parser --> Model
    Model --> Assertions

    style Ref1 fill:#fff,stroke:#000,stroke-width:1px
    style Ref2 fill:#fff,stroke:#000,stroke-width:1px
    style Ref3 fill:#fff,stroke:#000,stroke-width:1px
    style Parser fill:#fff,stroke:#000,stroke-width:1px
    style Model fill:#fff,stroke:#000,stroke-width:1px
    style Assertions fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Reference File Validation Pipeline*

Sources: `packages/dart/test/fixtures/create_reference/single_face.skp:1-14]`, `packages/dart/test/fixtures/create_reference/holes.skp:1-14]`, `packages/dart/test/fixtures/create_reference/attributes.skp:1-16]`, `packages/dart/test/fixtures/create_reference/materials_and_layers.skp:1-18]`, `packages/dart/test/fixtures/create_reference/multi_face_shared_edge.skp:1-14]()`

---

## Oracle Tests and Cross-Language Parity

Oracle tests compare OpenSKP parsing results against models created and saved directly by SketchUp’s proprietary SDK or application binaries. A canonical oracle fixture is `legacy_textured_colorize_2017.skp`, which contains four materials with identical 2x1 textures (`plain`, `tint`, `shift`, and `tint_half`) saved with distinct colorize types and opacities [packages/python/tests/test_legacy_textured_colorize.py:1-30]().

Across all five language ports, oracle tests assert identical property extraction:
* **Texture Type & Colorize Mode**: Distinguishes uncolorized textured materials (`colorize_type = 0`, `colorized = false`) from tint and shift colorization modes [packages/python/tests/test_legacy_textured_colorize.py:19-30](), [packages/typescript/tests/legacy-textured-colorize.test.ts:18-33](), [packages/dotnet/OpenSkp.Tests/LegacyTexturedColorizeTests.cs:20-32](), [packages/dart/test/legacy_textured_colorize_test.dart:17-37](), [packages/cpp/tests/legacy_textured_colorize_test.cpp:20-41]().
* **Alpha Channel Resilience**: Validates handling of SDK serialization quirks (such as `blender-openskp#9`, where the first color's alpha byte in a textured material pair may be zero) to prevent rendering models fully transparent [packages/python/tests/test_legacy_textured_colorize.py:33-44](), [packages/typescript/tests/legacy-textured-colorize.test.ts:39-50](), [packages/dotnet/OpenSkp.Tests/LegacyTexturedColorizeTests.cs:38-49](), [packages/dart/test/legacy_textured_colorize_test.dart:45-72](), [packages/cpp/tests/legacy_textured_colorize_test.cpp:47-62]().

Sources: `packages/python/tests/test_legacy_textured_colorize.py:1-45]`, `packages/typescript/tests/legacy-textured-colorize.test.ts:1-51]`, `packages/dotnet/OpenSkp.Tests/LegacyTexturedColorizeTests.cs:1-62]`, `packages/dart/test/legacy_textured_colorize_test.dart:1-74]`, `packages/cpp/tests/legacy_textured_colorize_test.cpp:1-65]()`

---

# Page: CI/CD Workflows and Releases

# CI/CD Workflows and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-cpp.yml](.github/workflows/ci-cpp.yml)
- [.github/workflows/ci-dart.yml](.github/workflows/ci-dart.yml)
- [.github/workflows/ci-dotnet.yml](.github/workflows/ci-dotnet.yml)
- [.github/workflows/ci-python.yml](.github/workflows/ci-python.yml)
- [.github/workflows/ci-typescript.yml](.github/workflows/ci-typescript.yml)
- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [.github/workflows/release-cpp.yml](.github/workflows/release-cpp.yml)
- [.github/workflows/release-dart.yml](.github/workflows/release-dart.yml)
- [.github/workflows/release-nuget.yml](.github/workflows/release-nuget.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release-typescript.yml](.github/workflows/release-typescript.yml)

</details>



## Purpose and Scope
This section covers the continuous integration (CI), continuous deployment (CD), and release automation infrastructure of `openskp`. The repository utilizes GitHub Actions to enforce strict cross-language test coverage, static analysis, formatting checks, and automated package publishing across Python, TypeScript, .NET, Dart, C++, and WebAssembly ecosystems. Additionally, it automates the deployment of the Web Viewer to GitHub Pages.

---

## 1. Multi-Language Continuous Integration (CI)

The CI system is partitioned into independent per-language workflows (`ci-python.yml`, `ci-dotnet.yml`, `ci-typescript.yml`, `ci-dart.yml`, `ci-cpp.yml`) [.github/workflows/ci-python.yml:1-96] [.github/workflows/ci-dotnet.yml:1-106] [.github/workflows/ci-typescript.yml:1-38] [.github/workflows/ci-dart.yml:1-33] [.github/workflows/ci-cpp.yml:1-50](). To optimize runner utilization, each workflow leverages path filtering via `dorny/paths-filter` to skip jobs when unrelated packages are modified.

### Path Filtering and the Required Job Pattern
To prevent pull requests from deadlocking on branch protection rules when a path-filtered workflow does not execute, each CI workflow implements a stable `required` status aggregator job. This job evaluates whether the path filter matched and aggregates the result of test and lint stages:

```mermaid
graph TD
  A["Pull Request Push"] --> B["changes job packages/language/**"]
  B --> C{"Path Filter Matches?"}
  C -- "Yes" --> D["Run Test Matrix & Linter"]
  C -- "No" --> E["Skip Test & Linter"]
  D --> F["required aggregator job"]
  E --> F
  F --> G["Report Stable Status Check"]

  subgraph Code Entities
    B [.github/workflows/ci-python.yml:10-22]
    D [.github/workflows/ci-python.yml:23-71]
    F [.github/workflows/ci-python.yml:79-95]
  end
```
*Sources: [.github/workflows/ci-python.yml:10-95](), [.github/workflows/ci-dotnet.yml:10-105](), [.github/workflows/ci-typescript.yml:10-100](), [.github/workflows/ci-dart.yml:10-79](), [.github/workflows/ci-cpp.yml:8-99]()*

### Language-Specific CI Strategies
- **Python (`ci-python.yml`)**: Tests across OS matrix `[ubuntu-latest, windows-latest, macos-latest]` and Python versions `['3.10', '3.11', '3.12']` using `pytest` [.github/workflows/ci-python.yml:26-48](). Lints using pinned `ruff==0.15.13` [.github/workflows/ci-python.yml:62-70]().
- **.NET (`ci-dotnet.yml`)**: Restores and tests `OpenSkp.Tests` and `OpenSkp.Fragments.Tests` on .NET 9.0 across multiple operating systems [,.github/workflows/ci-dotnet.yml:27-54](). Enforces `.editorconfig` formatting via `dotnet format --verify-no-changes` and treats compiler warnings as errors (`-warnaserror`) [.github/workflows/ci-dotnet.yml:55-84]().
- **TypeScript (`ci-typescript.yml`)**: Runs type checking (`npm run typecheck`), build, unit tests, and linting across Node.js versions `22` and `24` [.github/workflows/ci-typescript.yml:23-58]().
- **Dart (`ci-dart.yml`)**: Analyzes (`dart analyze --fatal-infos`) and tests both `packages/dart` and `packages/dart_fragments` across multiple platforms [.github/workflows/ci-dart.yml:25-58]().
- **C++ (`ci-cpp.yml`)**: Verifies formatting using `clang-format-18`, builds with a matrix covering GCC, Clang, and MSVC across Linux, macOS, and Windows, runs AddressSanitizer and UndefinedBehaviorSanitizer debug builds, and performs an external consumer integration test (`find_package(OpenSkp CONFIG REQUIRED)`) [.github/workflows/ci-cpp.yml:23-79]().

Sources: [.github/workflows/ci-python.yml:1-95](), [.github/workflows/ci-dotnet.yml:1-105](), [.github/workflows/ci-typescript.yml:1-100](), [.github/workflows/ci-dart.yml:1-79](), [.github/workflows/ci-cpp.yml:1-99]()

---

## 2. Release Automation and Package Publishing

Releases are triggered by specific semantic version tags matching the pattern `<language>-v*` (e.g., `python-v1.0.0`, `typescript-v1.0.0`, `nuget-v1.0.0`, `dart-v1.0.0`, `cpp-v1.0.0`) [.github/workflows/release-python.yml:5](), [.github/workflows/release-typescript.yml:6](), [.github/workflows/release-nuget.yml:10](), [.github/workflows/release-dart.yml:6](), [.github/workflows/release-cpp.yml:6](). Each language manages its own publishing pipeline and GitHub Release creation via `softprops/action-gh-release`.

```mermaid
graph TD
  A["Tag Push python-v* / nuget-v* / etc."] --> B["Release Workflow Dispatch"]
  B --> C["Build & Package Step"]
  C --> D["Publish to Registry PyPI / npm / NuGet / pub.dev"]
  C --> E["Create GitHub Release with Binaries"]

  subgraph Code Entities
    B [.github/workflows/release-python.yml:3-6]
    C [.github/workflows/release-python.yml:29-32]
    D [.github/workflows/release-python.yml:34-45]
    E [.github/workflows/release-python.yml:47-52]
  end
```
*Sources: [.github/workflows/release-python.yml:1-51](), [.github/workflows/release-typescript.yml:1-51](), [.github/workflows/release-nuget.yml:1-70](), [.github/workflows/release-dart.yml:1-55](), [.github/workflows/release-cpp.yml:1-53]()*

### Publishing Mechanisms per Ecosystem
- **Python (`release-python.yml`)**: Builds source and wheel distributions using `python -m build`, publishing to PyPI via API token or OIDC trusted publishing [,.github/workflows/release-python.yml:26-45]().
- **TypeScript (`release-typescript.yml`)**: Builds the TypeScript package and publishes to npm using `NODE_AUTH_TOKEN`, while packing a `.tgz` tarball for the GitHub Release [,.github/workflows/release-typescript.yml:30-51]().
- **.NET (`release-nuget.yml`)**: Recursively discovers `.csproj` files, packs release configurations into `.nupkg` artifacts, and pushes them to NuGet using `NUGET_TOKEN` [.github/workflows/release-nuget.yml:33-63]().
- **Dart (`release-dart.yml`)**: Verifies package structure, installs dependencies, and publishes to `pub.dev` using `PUB_CREDENTIALS` or OIDC trusted publishing [.github/workflows/release-dart.yml:24-50]().
- **C++ (`release-cpp.yml`)**: Validates that the git tag matches the version specified in `packages/cpp/CMakeLists.txt`, builds a release distribution, archives it into `.tar.gz` and `.zip` bundles, and attaches them to the GitHub release [.github/workflows/release-cpp.yml:19-53]().

Sources: [.github/workflows/release-python.yml:1-51](), [.github/workflows/release-typescript.yml:1-51](), [.github/workflows/release-nuget.yml:1-70](), [.github/workflows/release-dart.yml:1-55](), [.github/workflows/release-cpp.yml:1-53]()

---

## 3. Web Viewer and GitHub Pages Deployment

The Web Viewer demo (`examples/web-viewer/`) is continuously deployed to GitHub Pages via `.github/workflows/deploy-pages.yml` upon pushes to the `main` branch affecting TypeScript sources or viewer assets [.github/workflows/deploy-pages.yml:1-10]().

### Deployment Pipeline Steps
1. **Checkout & Setup**: Checks out the repository and configures Node.js 22 with npm caching [,.github/workflows/deploy-pages.yml:30-39]().
2. **Build TypeScript & Copy Dist**: Installs dependencies, builds the TypeScript package, and copies distribution bundles into the viewer directory [.github/workflows/deploy-pages.yml:40-54]().
3. **Cache-Busting**: Appends the current commit SHA query parameter (`?v=${GITHUB_SHA}`) to `viewer.js` in `index.html` to bypass the 10-minute CDN caching window enforced by GitHub Pages [.github/workflows/deploy-pages.yml:55-63]().
4. **Pages Upload & Deploy**: Configures GitHub Pages artifact upload and triggers deployment via `actions/deploy-pages` [.github/workflows/deploy-pages.yml:65-75]().

```mermaid
graph TD
  A["Push to main branch"] --> B["Setup Node.js & Install TS"]
  B --> C["npm run build & copy-dist"]
  C --> D["Cache-bust viewer.js with GITHUB_SHA"]
  D --> E["Upload Pages Artifact"]
  E --> F["Deploy to GitHub Pages Environment"]

  subgraph Code Entities
    B [.github/workflows/deploy-pages.yml:33-44]
    C [.github/workflows/deploy-pages.yml:45-54]
    D [.github/workflows/deploy-pages.yml:55-63]
    E [.github/workflows/deploy-pages.yml:68-71]
    F [.github/workflows/deploy-pages.yml:73-76]
  end
```
*Sources: [.github/workflows/deploy-pages.yml:1-75]()*

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/dart/CHANGELOG.md](packages/dart/CHANGELOG.md)
- [packages/rust/src/codegen.rs](packages/rust/src/codegen.rs)
- [packages/rust/src/create/archive.rs](packages/rust/src/create/archive.rs)
- [packages/rust/src/create/geometry.rs](packages/rust/src/create/geometry.rs)
- [packages/rust/src/create/mod.rs](packages/rust/src/create/mod.rs)
- [packages/rust/src/create/scaffold_blank_v17.rs](packages/rust/src/create/scaffold_blank_v17.rs)
- [packages/rust/src/create/scaffold_blank_v17.skp](packages/rust/src/create/scaffold_blank_v17.skp)
- [packages/rust/src/edit.rs](packages/rust/src/edit.rs)
- [packages/rust/tests/codegen_test.rs](packages/rust/tests/codegen_test.rs)

</details>



## Purpose and Scope

This section defines the operational rules, environment configurations, and procedural standards required to contribute to OpenSKP. The project maintains zero-SDK multi-language parser, writer, and converter parity across Python, TypeScript, .NET, Dart, C++, and Rust (`CONTRIBUTING.md:1-6`). Contributions must uphold cross-port feature symmetry, adhere to strict coding standards, follow conventional commit guidelines, and maintain disciplined changelog entries (`CONTRIBUTING.md:1-23`).

Sources: `CONTRIBUTING.md:1-23`

---

## Development Environment Setup

OpenSKP requires distinct toolchains depending on the targeted language package. Contributors must configure their development environments according to the platform matrix (`CONTRIBUTING.md:33-44`).

| Platform | Requirements | Setup Command / Reference |
| :------- | :------------ | :------------------------ |
| Python | Python 3.10+, pip | `python -m venv .venv && pip install -e ".[dev]"` (`CONTRIBUTING.md:37`, `CONTRIBUTING.md:56-77`) |
| TypeScript | Node.js 22.18+, npm or pnpm | `npm install && npm test` (`CONTRIBUTING.md:38`, `CONTRIBUTING.md:79-85`) |
| .NET | .NET SDK 8.0+ | `dotnet test` in `packages/dotnet/OpenSkp.Tests` (`CONTRIBUTING.md:39`, `CONTRIBUTING.md:87-92`) |
| Dart | Dart SDK 3.0+ | `dart pub get && dart test` (`CONTRIBUTING.md:40`, `CONTRIBUTING.md:94-100`) |
| C++ | CMake 3.21+, C++17 compiler | `cmake -S packages/cpp -B build/cpp -DOPENSKP_BUILD_TESTS=ON` (`CONTRIBUTING.md:41`, `CONTRIBUTING.md:102-108`) |
| Rust | Rust 1.88+ (`rustup`) | `cargo test --release` (`CONTRIBUTING.md:42`, `CONTRIBUTING.md:110-115`) |

Sources: `CONTRIBUTING.md:33-122`

---

## Feature Parity and Architecture Integration

Adding a feature (such as geometry handling, material extensions, or export capabilities) requires maintaining structural symmetry across all language packages. Features implemented in the reference Python implementation must be mirrored in the C++, Rust (`packages/rust/src/create/mod.rs`), TypeScript, .NET, and Dart ports (`packages/dart/CHANGELOG.md:36-53`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FeatureReq["NewEntityOrPropertyRequirement"]
    end
    subgraph "CodeEntitySpace"
        WriterImpl["SkpBuilder in packages/rust/src/create/mod.rs"]
        EditorImpl["open_existing in packages/rust/src/edit.rs"]
        CodegenImpl["to_rust_code in packages/rust/src/codegen.rs"]
    end
    FeatureReq --> WriterImpl
    WriterImpl --> EditorImpl
    EditorImpl --> CodegenImpl
```
*Diagram 1: Bridging feature requirements to core builder and parsing entities.*

Sources: `packages/rust/src/create/mod.rs:1-42`, `packages/rust/src/edit.rs:1-30`, `packages/rust/src/codegen.rs:1-25`, `packages/dart/CHANGELOG.md:36-53`

---

## Coding Standards and Conventions

Each port enforces strict static analysis, formatting, and type-checking rules. Code contributions failing lint or type checks will fail CI integration (`CONTRIBUTING.md:216-222`).

### Python Standards
* **Formatter**: `black` with a line length of 88 (`CONTRIBUTING.md:231`).
* **Linter**: `ruff` (`CONTRIBUTING.md:232`).
* **Type Checking**: `mypy` in strict mode (`CONTRIBUTING.md:233`).
* **Docstrings**: Google style (`CONTRIBUTING.md:234`).
* **Imports**: `isort` with black profile (`CONTRIBUTING.md:235`).

```python
# Reference example for Python functions adhering to standards (`CONTRIBUTING.md:238-244`)
def parse_vertex(data: bytes, offset: int = 0) -> tuple[float, float, float]:
    """Parse a 3D vertex from raw bytes.

    Args:
        data: Raw byte buffer containing vertex data.
        offset: Byte offset where vertex structure begins.

    Returns:
        A tuple of coordinates (x, y, z) in inches.
    """
    ...
```

Sources: `CONTRIBUTING.md:225-244`

---

## Changelog Discipline and Commit Standards

### Branch Naming
Branches must be prefixed according to their change type (`CONTRIBUTING.md:160-169`):
* Features: `feat/short-description` (`CONTRIBUTING.md:164`)
* Bug fixes: `fix/short-description` (`CONTRIBUTING.md:165`)
* Documentation: `docs/short-description` (`CONTRIBUTING.md:166`)
* Refactoring: `refactor/short-description` (`CONTRIBUTING.md:167`)
* Platform ports: `platform/name` (`CONTRIBUTING.md:168`)

### Conventional Commits
Commit messages must follow the [Conventional Commits](https://www.conventionalcommits.org/) specification (`CONTRIBUTING.md:170-180`):
```text
<type>(<scope>): <short description>

<optional body>

<optional footer>
```
Valid types include `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `chore`, and `ci` (`CONTRIBUTING.md:194`).

### Changelog Maintenance
Package updates must document changes cleanly under the relevant version headers (e.g., `packages/dart/CHANGELOG.md`), detailing API additions, bug fixes, and serialization corrections (`packages/dart/CHANGELOG.md:3-35`).

Sources: `CONTRIBUTING.md:160-195`, `packages/dart/CHANGELOG.md:1-35`

---

## Testing, Verification, and Fixtures

All modifications require executing the local test suites before opening a pull request (`CONTRIBUTING.md:125-206`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TestScenario["FeatureRegressionOrParityTest"]
    end
    subgraph "CodeEntitySpace"
        RustTestRunner["cargo test in packages/rust/tests/codegen_test.rs"]
        PythonTestRunner["pytest in packages/python/tests/"]
        FixtureStore["TestSkpFixtures in packages/python/tests/fixtures/"]
    end
    TestScenario --> RustTestRunner
    TestScenario --> PythonTestRunner
    RustTestRunner --> FixtureStore
    PythonTestRunner --> FixtureStore
```
*Diagram 2: Mapping test suites to execution entrypoints and fixture stores.*

* **Writer Reference Regeneration**: Writer reference files (`packages/rust/tests/fixtures/create_reference/*.skp`) originating from the C++ writer (`packages/cpp/src/create.cpp`) must be regenerated using `python packages/rust/tests/fixtures/create_reference/regenerate.py` when layout rules change (`CONTRIBUTING.md:117-121`).
* **Test Fixtures**: Keep binary `.skp` test files under 1 MB inside `packages/python/tests/fixtures/` and ensure distribution rights (`CONTRIBUTING.md:148-155`).

Sources: `CONTRIBUTING.md:110-156`, `packages/rust/tests/codegen_test.rs:1-26`

---

# Page: Glossary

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