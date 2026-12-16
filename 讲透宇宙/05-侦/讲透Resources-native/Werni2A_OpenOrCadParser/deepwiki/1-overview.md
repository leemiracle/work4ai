<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenOrCadParser · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [doc/container_structure.md](doc/container_structure.md)
- [doc/file_container.md](doc/file_container.md)
- [doc/file_format_changes.md](doc/file_format_changes.md)
- [doc/orcad_application_history.md](doc/orcad_application_history.md)
- [src/Container.cpp](src/Container.cpp)
- [src/Container.hpp](src/Container.hpp)
- [src/Exception.hpp](src/Exception.hpp)
- [src/Stream.hpp](src/Stream.hpp)
- [src/Structures/StructBookMarkSymbolInst.cpp](src/Structures/StructBookMarkSymbolInst.cpp)

</details>



OpenOrCadParser is a C++20 library and toolchain designed to parse Cadence OrCAD Capture binary file formats [README.md:2-4](). The project focuses primarily on schematics (`*.DSN` and their backup files `*.DBK`) and symbol libraries (`*.OLB`/`*.OBK`) [README.md:6](). Because OrCAD binary structures map closely to Compound File Binary Format (CFBF) containers, the parser handles nested storage streams, extracts binary records, and builds an in-memory domain model consisting of structures, primitives, and streams [README.md:4](), [src/Container.cpp:41-47](), [doc/file_container.md:1-4]().

### High-Level Architecture

The parsing pipeline operates hierarchically, moving from the raw container file down to individual geometric primitives. The `OOCP::Container` class manages the CFBF file lifecycle, extraction, and threading [src/Container.hpp:28-99](), [src/Container.cpp:41-75](). Dispatched streams (`OOCP::Stream`) process distinct logical files inside the container [src/Stream.hpp:22-78](), and records are decoded via `OOCP::GenericParser` and structure-specific implementations before being traversed by visitors like `XmlExporter` [README.md:8-10]().

```mermaid
graph TD
    CFBF["CFBF Container File (*.DSN/*.OLB)"] -->|OOCP::Container managed in src/Container.cpp| ContainerParser["OOCP::Container (src/Container.cpp)"]
    ContainerParser -->|StreamFactory::build| Streams["OOCP::Stream subclasses (src/Streams/)"]
    Streams -->|GenericParser & readStructure| Structures["OOCP::Structure models (src/Structures/)"]
    Structures -->|OOCP::PrimBase inheritance| Primitives["OOCP::Primitive drawing objects (src/Primitives/)"]
    Primitives -->|OOCP::Visitor pattern| Exporters["XmlExporter & KiCad Importer"]
```
Sources: `README.md:2-10()`, `src/Container.cpp:41-75()`, `src/Container.hpp:28-99()`, `src/Stream.hpp:22-78()`

### Repository Layout

The repository is organized into core library components, CLI entry points, test suites, and documentation files [CMakeLists.txt:43-48]().

```mermaid
graph LR
    Root["OpenOrCadParser/"] --> Src["src/ (Library & CLI implementation)"]
    Root --> Test["test/ (Catch2 unit tests & test harness)"]
    Root --> Doc["doc/ (File format specs & XSD schemas)"]
    Src --> LibFiles["Container.cpp, Stream.hpp, GenericParser.cpp"]
    Src --> SubDirs["Streams/, Structures/, Primitives/, Enums/"]
    Test --> TestFiles["test/src/ (FileErrorDatabase.cpp, etc.)"]
    Doc --> DocFiles["container_structure.md, parser.md"]
```
Sources: `CMakeLists.txt:43-48()`, `README.md:18-25()`

---

## 1.1. Getting Started: Build & Dependencies

Building OpenOrCadParser requires a C++20 compliant compiler, CMake (version 3.8 or higher), and a vcpkg manifest environment to resolve dependencies such as Boost, fmt, magic_enum, spdlog, and TinyXML2 [README.md:34-68](), [CMakeLists.txt:1-42](). Presets are provided for standard release configurations [README.md:53-54](). 

For detailed instructions covering compiler flags, target layouts (`lib`, `cli`, `test`), and the bootstrap script, see [Getting Started: Build & Dependencies](#1.1).
Sources: `README.md:34-68()`, `CMakeLists.txt:1-42()`

---

## 1.2. CLI Usage

The command-line interface `OpenOrCadParser-cli` provides options to inspect, extract, and parse OrCAD database files [README.md:71-89](). Key configuration flags include `--input` for targeting files, `--extract` for unpacking CFBF containers, `--print_tree` for hierarchy dumps, and `--verbosity` for adjusting logging severity [README.md:74-84]().

For detailed information on `main.cpp` execution flow, command-line option parsing via Boost.ProgramOptions, and spdlog logging configuration, see [CLI Usage](#1.2).
Sources: `README.md:71-89()`, `src/Container.cpp:41-64()`

---

## 1.3. OrCAD File Format Background

OrCAD Capture uses Microsoft's Compound File Binary File Format (CFBF) to encapsulate design schematics and symbol libraries [doc/file_container.md:1-4](). The format evolved across multiple product generations—from OrCAD SDT and OrCAD 9.2 through OrCAD 17.4 and 22.1—introducing new streams (such as `NetBundleMapData` and `CISSchematicStore`) while maintaining backward compatibility [doc/container_structure.md:1-71](), [doc/file_format_changes.md:1-69]().

For deeper background on container architecture, application history, and official XSD validation references, see [OrCAD File Format Background](#1.3).
Sources: `doc/container_structure.md:1-71()`, `doc/file_container.md:1-8()`, `doc/file_format_changes.md:1-69()`

---

