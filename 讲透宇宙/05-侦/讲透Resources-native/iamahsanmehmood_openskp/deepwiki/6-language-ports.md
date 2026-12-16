<!-- source: DeepWiki mcp.deepwiki.com · repo iamahsanmehmood/openskp · page 6 Language Ports · fetched 2026-11-16 -->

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

