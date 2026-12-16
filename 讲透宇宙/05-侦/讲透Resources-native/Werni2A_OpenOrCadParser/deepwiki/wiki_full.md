# Page: Overview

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

# Page: Getting Started: Build & Dependencies

# Getting Started: Build & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [README.md](README.md)
- [build_and_test.sh](build_and_test.sh)
- [cli/CMakeLists.txt](cli/CMakeLists.txt)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [src/StreamFactory.cpp](src/StreamFactory.cpp)
- [src/VisitorPattern.hpp](src/VisitorPattern.hpp)
- [src/XmlExporter.hpp](src/XmlExporter.hpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/src/test.cpp](test/src/test.cpp)
- [vcpkg.json](vcpkg.json)

</details>



### Purpose and Scope
This document details the build system configuration, manifest-based dependency management, target layout, compiler flags, and build automation scripts for `OpenOrCadParser`. The project uses modern CMake, `vcpkg` for dependency resolution, and supports multi-platform compilation under C++20.

Sources: [CMakeLists.txt:1-58](), [vcpkg.json:1-19](), [build_and_test.sh:1-27]()

---

## Dependencies & Manifest (`vcpkg.json`)

External package dependencies for the library, CLI utility, and test suite are managed declaratively using a `vcpkg` manifest configuration file located at `vcpkg.json` [vcpkg.json:1-19]. The project relies on the following upstream components:

* `boost-program-options`: Command-line parsing for the CLI tool (`cli/CMakeLists.txt`) [cli/CMakeLists.txt:1-2].
* `catch2`: Unit testing framework utilized in the test suite (`test/CMakeLists.txt`) [test/CMakeLists.txt:1-2].
* `compoundfilereader`: Compound File Binary Format (CFBF) parsing library (`lib/CMakeLists.txt`) [lib/CMakeLists.txt:3-4].
* `fmt`: Formatting library used extensively across logging and stream parsing [lib/CMakeLists.txt:110-111].
* `magic-enum`: Reflection utilities for enum-to-string conversions [lib/CMakeLists.txt:111-112].
* `nameof`: Compile-time identifier naming utilities [lib/CMakeLists.txt:112-113].
* `spdlog`: High-performance logging library used by `ContainerContext` and parsers [lib/CMakeLists.txt:113-115].
* `tinyxml2`: XML Document Object Model parser [lib/CMakeLists.txt:115-116].
* `vcpkg-cmake`: Host tool integration for CMake [vcpkg.json:13-16].

Sources: [vcpkg.json:1-19](), [lib/CMakeLists.txt:1-118](), [cli/CMakeLists.txt:1-28](), [test/CMakeLists.txt:1-2]

---

## Build System & CMake Architecture

The project root contains a top-level `CMakeLists.txt` file [CMakeLists.txt:1-59] that establishes minimum version requirements (`VERSION 3.8`) [CMakeLists.txt:1], enforces the C++20 standard (`CMAKE_CXX_STANDARD 20`) [CMakeLists.txt:14-15], and defines compilation option switches such as `ENABLE_UNIT_TESTING` [CMakeLists.txt:7].

```mermaid
graph TD
    RootCMake["CMakeLists.txt"] -->|Finds Packages| Pkgs["fmt, magic_enum, nameof, spdlog"]
    RootCMake -->|Adds Subdirectory| LibDir["lib/CMakeLists.txt"]
    RootCMake -->|Adds Subdirectory| CliDir["cli/CMakeLists.txt"]
    RootCMake -->|ENABLE_UNIT_TESTING=ON| TestDir["test/CMakeLists.txt"]
    LibDir -->|Defines Target| LibTarget["OpenOrCadParser"]
    CliDir -->|Defines Target| CliTarget["OpenOrCadParser-cli"]
    TestDir -->|Defines Target| TestTarget["test"]
    CliTarget -->|Links| LibTarget
    TestTarget -->|Links| LibTarget
```

Sources: [CMakeLists.txt:1-58](), [lib/CMakeLists.txt:1-118](), [cli/CMakeLists.txt:1-28](), [test/CMakeLists.txt:1-36]()

---

## Target Layout & Compilation Flags

The codebase is partitioned into three principal CMake targets defined across subdirectories:

1. **`OpenOrCadParser` (`lib/`)**: A shared library (`SHARED`) containing core parsing logic, containers, primitive handlers, streams, and structures [lib/CMakeLists.txt:1-98]. Windows symbol export is enabled via `CMAKE_WINDOWS_EXPORT_ALL_SYMBOLS` [lib/CMakeLists.txt:1].
2. **`OpenOrCadParser-cli` (`cli/`)**: A command-line interface executable that links against `${NAME_LIB}` and `Boost::program_options` [cli/CMakeLists.txt:12-22].
3. **`test` (`test/`)**: A Catch2-based test executable conditionally compiled when `ENABLE_UNIT_TESTING` is active [test/CMakeLists.txt:16-35]. It aggregates automatically generated test cases matching `Test_*.cpp` [test/CMakeLists.txt:5].

### Compiler Configuration & Flags
The root `CMakeLists.txt` and target subdirectories apply strict warning and optimization compiler flags depending on the toolchain:
* **GNU/GCC**: `-Wall`, `-Werror`, and `-Wextra` are enabled globally [CMakeLists.txt:17-19]. Debug builds append `-g3`, while release configurations apply `-O3` and link-time optimization (`-flto`) [CMakeLists.txt:24-29].
* **MSVC**: Disables specific deprecation warnings (`/wd4996`) for both the core library target and test executable to suppress unsecure function warnings from legacy headers [lib/CMakeLists.txt:103], [test/CMakeLists.txt:21].

Sources: [CMakeLists.txt:1-29](), [lib/CMakeLists.txt:1-118](), [cli/CMakeLists.txt:1-28](), [test/CMakeLists.txt:1-36]()

---

## Automation Script (`build_and_test.sh`)

The `build_and_test.sh` script automates the full fetch-build-test pipeline used in continuous integration environments and local developer setups.

```mermaid
graph TD
    ScriptStart["build_and_test.sh"] -->|1. Fetch Test Repositories| TestingPyDl["testing.py --download_repos"]
    TestingPyDl -->|2. Generate C++ Tests| TestingPyGen["testing.py --generate_unit_tests"]
    TestingPyGen -->|3. Configure & Compile| CMakeBuild["cmake --preset release -DENABLE_UNIT_TESTING=ON"]
    CMakeBuild -->|4. Execute Test Suite| RunTestsPy["run_tests.py"]
    RunTestsPy -->|5. Write Error Counter Logs| TestingPyWrite["testing.py --write_err_cnt"]
```

The script execution steps perform the following sequence:
1. Downloads third-party test designs specified in `repos.yaml` using `testing.py` [build_and_test.sh:6].
2. Generates C++ unit test files into `test/src/generated_tests` [build_and_test.sh:11].
3. Configures and builds the project using CMake release presets with unit testing enabled [build_and_test.sh:16-17].
4. Executes regression and unit tests via `run_tests.py` [build_and_test.sh:22].
5. Writes back error counter summaries into the test database via `testing.py` [build_and_test.sh:27].

Sources: [build_and_test.sh:1-27]()

---

# Page: CLI Usage

# CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [src/General.hpp](src/General.hpp)
- [src/main.cpp](src/main.cpp)
- [test/py/testing.py](test/py/testing.py)
- [test/src/Helper.hpp](test/src/Helper.hpp)

</details>



## Purpose and Scope
This page details the implementation and usage of `OpenOrCadParser-cli`, the command-line interface executable for OpenOrCadParser. It covers command-line option parsing, the execution flow within `main.cpp`, logging initialization via `spdlog`, and parser configuration mapping [src/main.cpp:1-208]().

Sources: `[src/main.cpp:1-208]()`

---

## Command-Line Options
The CLI is built on top of Boost Program Options [src/main.cpp:4-29](). The `parseArgs()` function defines and processes the following parameters [src/main.cpp:15-26]():

* `-i [ --input ] arg`: Input file path (`.DSN`, `.DBK`, `.OLB`, `.OBK`). Required [src/main.cpp:21](). Validates that the input file exists and is a regular file [src/main.cpp:45-61]().
* `-t [ --print_tree ]`: Prints the Composite File Binary Format (CFBF) container stream hierarchy tree [src/main.cpp:19-20]().
* `-e [ --extract ]`: Extracts binary streams from the CFBF container into temporary/output directories [src/main.cpp:20-21]().
* `-o [ --output ] arg`: Output directory path. Required if `--extract` is active; validates and creates the directory if missing [src/main.cpp:22](), [src/main.cpp:69-97]().
* `-v [ --verbosity ] arg`: Sets the logging verbosity level from `0` (off) to `6` (trace). Defaults to `4` (`info`) [src/main.cpp:23](), [src/main.cpp:132-158]().
* `-s [ --stop ]`: Stops parsing when encountering low-severity errors [src/main.cpp:24](). Disables skipping of unknown or invalid structures/primitives [src/main.cpp:163-171]().
* `-k [ --keep ]`: Keeps temporary extracted files after the parser completes execution [src/main.cpp:25]().
* `-j [ --jobs ] arg`: Number of parallel worker threads (jobs) used for stream parsing. Defaults to `1` [src/main.cpp:25-26](), [src/main.cpp:99-103]().

Sources: `[src/main.cpp:15-104]()`

---

## Main Execution Flow (`main.cpp`)
The `main()` function orchestrates argument validation, logger setup, configuration construction, and container processing [src/main.cpp:106-208](). Depending on the flags provided, it either prints the container tree, extracts internal streams, or fully parses the database into memory.

```mermaid
graph TD
    Start["main() Entry"] --> parseArgs["parseArgs()"]
    parseArgs --> InitLog["Configure spdlog Sinks"]
    InitLog --> SetVerbosity["Map Verbosity Level (0-6)"]
    SetVerbosity --> BuildCfg["Construct OOCP::ParserConfig cfg"]
    BuildCfg --> InitContainer["OOCP::Container parser(inputFile, cfg)"]
    InitContainer --> CheckAction{"Action Flag?"}
    CheckAction -->|"--print_tree"| PrintTree["parser.printContainerTree()"]
    CheckAction -->|"--extract"| Extract["parser.extractContainer(outputPath)"]
    CheckAction -->|"Default"| ParseDb["parser.parseDatabaseFile()"]
```
*Figure 1: Main execution flow bridging command-line input to core container actions [src/main.cpp:106-208]().*

Sources: `[src/main.cpp:106-208]()`

---

## Logging Setup and Verbosity
Logging is managed via `spdlog`, initializing a multi-sink logger that outputs concurrently to a console color sink (`stdout_color_sink_mt`) and a basic file sink (`OpenOrCadParser.log`) [src/main.cpp:120-130](). 

The integer verbosity argument passed to `--verbosity` maps directly to `spdlog::level` enum thresholds [src/main.cpp:132-158]():

```mermaid
graph TD
    VerbosityArg["Verbosity Integer"] --> Switch["Switch verbosity"]
    Switch -->|"0"| L0["spdlog::level::off"]
    Switch -->|"1"| L1["spdlog::level::critical"]
    Switch -->|"2"| L2["spdlog::level::err"]
    Switch -->|"3"| L3["spdlog::level::warn"]
    Switch -->|"4"| L4["spdlog::level::info"]
    Switch -->|"5"| L5["spdlog::level::debug"]
    Switch -->|"6"| L6["spdlog::level::trace"]
    L0 & L1 & L2 & L3 & L4 & L5 & L6 --> Sinks["stdout_color_sink_mt & basic_file_sink_mt"]
```
*Figure 2: Verbosity mapping flow to spdlog logging levels [src/main.cpp:132-160]().*

Sources: `[src/main.cpp:120-160]()`

---

# Page: OrCAD File Format Background

# OrCAD File Format Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/container_structure.md](doc/container_structure.md)
- [doc/file_container.md](doc/file_container.md)
- [doc/file_format_changes.md](doc/file_format_changes.md)
- [doc/img/example_kicad_import_package.png](doc/img/example_kicad_import_package.png)
- [doc/orcad_application_history.md](doc/orcad_application_history.md)
- [doc/related_projects.md](doc/related_projects.md)
- [src/Exception.hpp](src/Exception.hpp)
- [src/PageSettings.cpp](src/PageSettings.cpp)
- [src/PageSettings.hpp](src/PageSettings.hpp)
- [src/Structures/StructBusEntry.hpp](src/Structures/StructBusEntry.hpp)

</details>



## Purpose and Scope

This page documents the underlying file container architecture, storage layout, version evolution, application history, and ecosystem context of OrCAD design (`.DSN`) and library (`.OLB`) files. It bridges the physical Microsoft Compound File Binary File Format (CFBF) specification to the internal representations managed by `OpenOrCadParser`.

Sources: `doc/file_container.md:1-8`, `doc/container_structure.md:1-5`

---

## File Container Architecture (CFBF)

OrCAD design (`.DSN`) and library (`.OLB`) files rely on [Microsoft's Compound File Binary File Format (CFBF)](https://docs.microsoft.com/en-us/openspecs/windows_protocols/ms-cfb/53989ce4-7b05-4f8d-829b-d08d6148375b) or legacy OLE 1.0/2.0 formats (`doc/file_container.md:3`). Linux `file` utility identification detects version 2 containers (`doc/file_container.md:3`), which can be inspected using tools like `CompoundFileReader` or `OpenMCDF` (`doc/file_container.md:3-5`).

Unlike standard Microsoft Office documents that embed specific application Class IDs (CLSIDs) in the root storage object, OrCAD utilizes a generic application-independent CLSIDs (`{00000000-0000-0000-0000-000000000000}`) (`doc/file_container.md:7`). Consequently, container type detection cannot rely solely on root CLSIDs and requires structural stream inspection (`doc/file_container.md:7`).

Sources: `doc/file_container.md:1-8`

---

## Container Structure & Stream Organization

The file layout organizes design metadata, hierarchical schematic pages, symbols, and cache entries into a hierarchical file-system-like tree of directories and binary streams. Directories are denoted as containers, while streams contain raw record data parsed by `OpenOrCadParser`.

```
- [S] AdminData (DSN only)
- [S] BundleMapData
- [S] Cache
- [D] Cells
  - [S] Cells Directory
- [D] CIS
  - [D] CISSchematicStore -> [S] CISSchematicStream
  - [D] VariantStore -> [D] BOM -> [S] BOMDataStream
- [S] DsnStream (DSN only)
- [D] Graphics -> [S] $Types$
- [S] HSObjects (DSN only)
- [S] Library
- [S] NetBundleMapData (Introduced in newer versions, identified with 0x67)
- [D] Packages -> [S] Package Name streams
- [D] Parts
- [D] Symbols -> [S] ERC, Symbol streams
- [D] Views -> [D] View Name -> [D] Pages, Hierarchy, Schematic stream
```

### Stream Mapping to Code Entities

```mermaid
graph TD
    CFBF["CFBF Container"] --> AdminData["AdminData stream"]
    CFBF --> NetBundle["NetBundleMapData stream (0x67)"]
    CFBF --> PageSettings["Views/Pages/Page Name"]
    
    AdminData --> StreamAdminData["StreamAdminData.hpp"]
    NetBundle --> StructNetMap["NetDbIdMapping / Struct0x67"]
    PageSettings --> PageSettingsCpp["PageSettings.cpp / PageSettings.hpp"]

    subcode1["Code Entity Space"]
    PageSettingsCpp -.-> ReadFunc["PageSettings::read()"]
```
*Figure 1: Diagram bridging CFBF stream names to `OpenOrCadParser` code entities.*

Sources: `doc/container_structure.md:1-72`, `src/PageSettings.hpp:1-97`, `src/PageSettings.cpp:1-107`

---

## Format Version Evolution & Changes

File formats evolve across OrCAD releases due to schema enhancements, new primitives (such as elliptical arcs or net groups), and deprecation of legacy structures. `OpenOrCadParser` relies on explicit format checking and version arguments passed to structures like `PageSettings::read(FileFormatVersion aVersion)` (`[src/PageSettings.cpp:10]()`) and throws exceptions like `MissingFileFormatCheck` (`[src/Exception.hpp:46-53]()`) or `FileFormatChanged` (`[src/Exception.hpp:28-34]()`) when parser expectations diverge from container versions.

Major format milestones include:
- **OrCAD 9.2.3 & 10.x:** Initial standard binary layouts (`doc/file_format_changes.md:11-17`).
- **OrCAD 16.2:** Introduction of line-style adjustments, junction dot size controls, and elliptical arcs (`doc/file_format_changes.md:25-29`).
- **OrCAD 16.6:** NetGroup enhancements, hierarchical block shapes, and the introduction of XML import/export schemas (`doc/file_format_changes.md:30-38`).
- **OrCAD 17.2 (QIR #3):** Introduction of design password protection mechanisms (`doc/file_format_changes.md:52-56`).
- **OrCAD 17.4 & 22.1:** Modern Capture database revisions (`doc/file_format_changes.md:61-68`).

### Version Control & Parsing Flow

```mermaid
graph TD
    File["OrCAD File Stream"] --> VersionCheck["FileFormatVersion Check"]
    VersionCheck -->|Mismatch| Err["FileFormatChanged / MissingFileFormatCheck"]
    VersionCheck -->|Supported| PageRead["PageSettings::read()"]
    PageRead --> FieldDecode["ReadUint32 / ReadUint16 Fields"]

    subcode2["Code Entity Space"]
    VersionCheck -.-> ExCP["Exception.hpp"]
    PageRead -.-> PageHpp["PageSettings.hpp"]
```
*Figure 2: Diagram bridging version evolution handling to parser exception classes (`Exception.hpp`) and reader logic (`PageSettings.cpp`).*

Sources: `doc/file_format_changes.md:1-80`, `src/Exception.hpp:1-54`, `src/PageSettings.cpp:1-107`

---

## OrCAD Application History

Historically, OrCAD evolved from DOS-based Schematic Design Tools (SDT) using `.sch` schematics and `.pcb` layouts (OrCAD SDT III, 386+, SDT IV) (`doc/orcad_application_history.md:1-20`). 

Legacy layout products (`Layout` and `Layout Plus`) generated `.MAX` files and were discontinued after OrCAD v16.0, replaced by Allegro-based toolsets (`doc/orcad_application_history.md:10-12`). Modern OrCAD Capture applications utilize `.DSN` for hierarchical schematics and `.OLB` for component libraries (`doc/orcad_application_history.md:14`).

Sources: `doc/orcad_application_history.md:1-31`

---

## Related Projects & Ecosystem

Several open-source and commercial utilities interact with OrCAD files or provide migration paths:
- **`orlib2ki` & `pyorlib2ki`:** C and Python-based utilities targeting OrCAD XML library conversion to KiCad (`doc/related_projects.md:3-13`).
- **`OrView`:** Legacy viewer utility for OrCAD v4.x and 32-bit DOS schematic files (`doc/related_projects.md:15-24`).
- **AutoVue EDA Professional:** Commercial viewer supporting OrCAD versions 15.7 through 16.6 (`doc/related_projects.md:26-31`).
- **Altium Designer:** Commercial EDA suite featuring built-in OrCAD design importers (`doc/related_projects.md:33-42`).

Sources: `doc/related_projects.md:1-42`

---

# Page: Core Parsing Architecture

# Core Parsing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Container.cpp](src/Container.cpp)
- [src/Container.hpp](src/Container.hpp)
- [src/Stream.hpp](src/Stream.hpp)
- [src/StreamFactory.hpp](src/StreamFactory.hpp)
- [src/Structures/StructBookMarkSymbolInst.cpp](src/Structures/StructBookMarkSymbolInst.cpp)

</details>



This page provides a high-level overview of the core parsing architecture in `OpenOrCadParser`, covering container opening, stream dispatch, byte-level reading primitives, record structures, and deferred offset management. 

For deep technical details, implementation specifics, and edge cases, please refer to the respective child pages linked in each section below.

---

## 2.1 Container & Extraction

The parsing lifecycle begins when an OLE Compound File Binary Format (CFBF) container (such as a `.dsn`, `.olb`, or `.dbk` file) is opened by `OOCP::Container` [src/Container.hpp:28-99](). The container constructor initializes a unique temporary directory path within the system temporary folder, extracts the CFBF container contents there using `OOCP::ContainerExtractor`, and configures the logging subsystem [src/Container.cpp:41-64](). Upon destruction, temporary files are cleaned up unless persistence is requested via `ParserConfig` [src/Container.cpp:66-75]().

```mermaid
graph TD
    Container["OOCP::Container"] -->|extractContainer| Extractor["OOCP::ContainerExtractor"]
    Container -->|configures| Logger["spdlog Logger"]
    Container -->|destroys tmp| Cleanup["fs::remove_all"]
```
Sources: `[src/Container.cpp:41-75]()`, `[src/Container.hpp:28-99]()`

For details on container context management, CFBF tree printing, and temporary file extraction, see [Container & Extraction](#2.1).

---

## 2.2 DataStream: Byte-level Reading

Byte-level operations are centralized around `DataStream` primitives managed within a `StreamContext`. Every `OOCP::Stream` encapsulates an input stream [src/Stream.hpp:77](), handling file opening (`openFile`), closing (`closeFile`), and robust exception catching (`exceptionHandling`) [src/Stream.hpp:38-72](). When parsing fails, `StreamContext` tracks byte offsets to generate diagnostic error reports [src/Stream.hpp:52-72]().

Sources: `[src/Stream.hpp:22-78]()`

For details on primitive readers, string decoding, unknown data printing, and EoF sanitization, see [DataStream: Byte-level Reading](#2.2).

---

## 2.3 GenericParser, Records & Prefixes

Streams contain binary records and hierarchical structures governed by preambles and version headers. The `OOCP::GenericParser` class automates the reading of structure prefixes [src/Structures/StructBookMarkSymbolInst.cpp:16-22]() and file format version predictions. Structures implement a virtual `read` method (e.g., `OOCP::StructBookMarkSymbolInst::read`) that coordinates base structure parsing and future offset validation [src/Structures/StructBookMarkSymbolInst.cpp:13-30]().

```mermaid
graph TD
    Stream["OOCP::Stream"] -->|calls read| Struct["OOCP::StructBookMarkSymbolInst::read"]
    Struct -->|instantiates| Parser["OOCP::GenericParser"]
    Parser -->|auto_read_prefixes| FutureLst["OOCP::FutureDataLst"]
    Struct -->|parses base| BaseStruct["OOCP::StructGraphicInst::read"]
```
Sources: `[src/Structures/StructBookMarkSymbolInst.cpp:13-30]()`

For details on preamble parsing, record dispatching, and parser notes, see [GenericParser, Records & Prefixes](#2.3).

---

## 2.4 FutureData & Checkpoints

To handle variable-length records, undocumented fields, and layout changes across OrCAD versions, the parser uses deferred offset tracking via `OOCP::FutureData` and `OOCP::FutureDataLst` [src/Structures/StructBookMarkSymbolInst.cpp:20-26](). These classes track expected stream pointers and allow checkpoint sanitization (`sanitizeCheckpoints`) to recover gracefully from layout drift or parsing discrepancies [src/Structures/StructBookMarkSymbolInst.cpp:26]().

Sources: `[src/Stream.hpp:52-72]()`, `[src/Structures/StructBookMarkSymbolInst.cpp:13-30]()`

For details on deferred offset tracking, checkpoint validation, and exception handling, see [FutureData & Checkpoints](#2.4).

---

## 2.5 StreamFactory Dispatch

Once a CFBF container is extracted into individual files on disk, `OOCP::Container::parseDatabaseFile` iterates over the directory tree and delegates path inspection to `OOCP::StreamFactory::build` [src/Container.cpp:142-168](). `StreamFactory` maps specific CFBF stream paths and naming patterns to concrete `OOCP::Stream` subclasses (such as library, design, or schematic streams) [src/StreamFactory.hpp:12-16](). 

Sources: `[src/Container.cpp:142-168]()`, `[src/StreamFactory.hpp:12-16]()`

For details on pattern matching, stream type enumerations, and the `Stream` base interface, see [StreamFactory Dispatch](#2.5).

---

# Page: Container & Extraction

# Container & Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CfbfStreamLocation.hpp](src/CfbfStreamLocation.hpp)
- [src/Container.cpp](src/Container.cpp)
- [src/Container.hpp](src/Container.hpp)
- [src/ContainerContext.hpp](src/ContainerContext.hpp)
- [src/ContainerExtractor.cpp](src/ContainerExtractor.cpp)
- [src/ContainerExtractor.hpp](src/ContainerExtractor.hpp)
- [src/Primitives/PrimBase.hpp](src/Primitives/PrimBase.hpp)
- [src/Record.hpp](src/Record.hpp)
- [src/Stream.hpp](src/Stream.hpp)
- [src/Streams/StreamAdminData.cpp](src/Streams/StreamAdminData.cpp)
- [src/Structures/StructBookMarkSymbolInst.cpp](src/Structures/StructBookMarkSymbolInst.cpp)
- [src/Structures/StructDevice.hpp](src/Structures/StructDevice.hpp)

</details>



## Purpose and Scope

This page details the implementation of container handling, extraction, context management, and stream location tracking within `OpenOrCadParser`. OrCAD design and library files (DSN, DBK, OLB, OBK) are stored as Microsoft Compound File Binary Format (CFBF) containers (also known as OLE Compound Documents). The parser uses a dedicated extraction engine (`OOCP::ContainerExtractor`) [src/ContainerExtractor.hpp:18-101]() to unpack these containers into a structured temporary directory hierarchy, allowing individual streams to be accessed as regular files by `OOCP::Container` [src/Container.hpp:28-100]() and mapped via `OOCP::CfbfStreamLocation` [src/CfbfStreamLocation.hpp:19-96]().

---

## 1. Container Management (`OOCP::Container`)

The `OOCP::Container` class represents the top-level entry point for parsing an OrCAD database file. Upon construction, it generates a cryptographically secure random UUID to create a unique temporary extraction folder under the system temp directory (`OpenOrCadParser/<uuid>`), extracts the CFBF container into it, initializes logging, and subsequently dispatches stream parsing jobs [src/Container.cpp:41-75]().

```cpp
// Example construction flow in OOCP::Container
OOCP::Container::Container(const fs::path& aCfbfContainer, ParserConfig aCfg)
    : mDb{}, mFileCtr{0U}, mFileErrCtr{0U}, mCtx{aCfbfContainer, "", aCfg, mDb}, mCfg{aCfg}
{
    // ... extracts container and configures logger ...
}
```

During destruction, if `mKeepTmpFiles` is set to `false` in `ParserConfig`, `OOCP::Container` cleans up the temporary extracted files from disk [src/Container.cpp:66-75](). The database parsing routine (`OOCP::Container::parseDatabaseFile`) recursively iterates over the extracted directory, builds stream objects via `OOCP::StreamFactory`, and distributes them across sequential and parallel execution queues [src/Container.cpp:142-189]().

Sources: [src/Container.hpp:28-100](), [src/Container.cpp:41-189]()

---

## 2. Container Extraction Engine (`OOCP::ContainerExtractor`)

The `OOCP::ContainerExtractor` class handles low-level reading and unpacking of CFBF containers. It wraps the third-party `CFB::CompoundFileReader` library to parse the container header, File Allocation Table (FAT), DIFAT, and directory sectors [src/ContainerExtractor.hpp:18-101](), [src/ContainerExtractor.cpp:21-51]().

### Key Responsibilities
- **Buffer Allocation**: Reads the entire CFBF file into a managed byte buffer (`std::unique_ptr<uint8_t[]>`) [src/ContainerExtractor.cpp:35-48]().
- **Tree Traversal**: Enumerates internal files and directories using callback methods (`CFB::CompoundFileReader::EnumFiles`) [src/ContainerExtractor.cpp:130-155]().
- **Path Resolution**: Reconstructs internal container paths into filesystem-compatible hierarchies via `OOCP::ContainerExtractor::getInternalPath` [src/ContainerExtractor.cpp:157-180]().
- **Container Tree Printing**: Outputs the internal CFBF directory structure and stream sizes to the logging subsystem using `OOCP::ContainerExtractor::printContainerTree` [src/ContainerExtractor.cpp:128-155]().

```mermaid
graph TD
    A["Container::Container"] -->|Calls| B["ContainerExtractor::extract"]
    B -->|Reads file into buffer| C["CompoundFileReader"]
    C -->|Enumerates entries| D["ContainerExtractor::getInternalPath"]
    D -->|Dumps streams to disk| E["ExtractedTmpDirectory"]

    subCode1["src/Container.cpp:41-57"]
    subCode2["src/ContainerExtractor.cpp:21-51"]
    subCode3["src/ContainerExtractor.cpp:182-202"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
Sources: [src/ContainerExtractor.hpp:18-101](), [src/ContainerExtractor.cpp:21-202]()

---

## 3. Context & Configuration (`ContainerContext` & `ParserConfig`)

The parser state is maintained through context objects that propagate configuration settings, database references, and logging facilities across parser boundaries [src/ContainerContext.hpp:24-72]().

### `ParserConfig`
Defines operational flags controlling parsing strictness and resource management:
- `mThreadCount`: Number of parallel execution threads (defaults to hardware concurrency) [src/ContainerContext.hpp:26-27]().
- `mSkipUnknownPrim` / `mSkipInvalidPrim`: Controls handling of unknown or malformed drawing primitives [src/ContainerContext.hpp:29-30]().
- `mSkipUnknownStruct` / `mSkipInvalidStruct`: Controls handling of unknown or malformed record structures [src/ContainerContext.hpp:32-33]().
- `mKeepTmpFiles`: Determines whether temporary extracted files remain on disk after parsing completes [src/ContainerContext.hpp:35]().

### `ContainerContext`
Holds references to the input container path, extracted file path, file format version, and an `spdlog::logger` instance [src/ContainerContext.hpp:51-72]().

Sources: [src/ContainerContext.hpp:24-72]()

---

## 4. CFBF Stream Location Addressing (`CfbfStreamLocation`)

To keep track of where a given stream resides inside the original CFBF container hierarchy, `OOCP::CfbfStreamLocation` maps extracted filesystem paths back to logical CFBF stream vectors [src/CfbfStreamLocation.hpp:19-96]().

### Core Features
- **Relative Path Resolution**: Computes relative paths from the extraction root directory and strips binary file extensions (`.bin`) [src/CfbfStreamLocation.hpp:22-42]().
- **Pattern Matching**: Provides `OOCP::CfbfStreamLocation::matches_pattern` to check if a stream location matches a predefined structural template, supporting `std::nullopt` as a wildcard for directory segments [src/CfbfStreamLocation.hpp:68-92]().

```cpp
// Example pattern matching check
bool matchesLib = location.matches_pattern({std::nullopt, "Library"});
```

Sources: [src/CfbfStreamLocation.hpp:19-96]()

---

## 5. Architectural Data Flow

The following diagram illustrates how raw OrCAD database files transition from a compressed CFBF container on disk to extracted files, stream objects, and parsed database records.

```mermaid
graph TD
    RawFile["OrCADDatabaseFile.dsn"] -->|Passed to constructor| ContainerClass["OOCP::Container"]
    ContainerClass -->|Invokes| Extractor["OOCP::ContainerExtractor"]
    Extractor -->|Unpacks via CompoundFileReader| TmpDir["TempDirectory/<uuid>/"]
    TmpDir -->|Scanned by recursive_directory_iterator| StreamFactoryFunc["OOCP::StreamFactory::build"]
    StreamFactoryFunc -->|Wraps path with| StreamLoc["OOCP::CfbfStreamLocation"]
    StreamLoc -->|Allocates| StreamSubclass["OOCP::Stream / StreamLibrary"]
    StreamSubclass -->|Reads binary data via| DataStreamReader["OOCP::DataStream"]
    DataStreamReader -->|Populates| DomainDatabase["OOCP::Database"]

    classDef codeEntity fill:none,stroke:#000,stroke-width:1px;
    class ContainerClass,Extractor,StreamFactoryFunc,StreamLoc,StreamSubclass,DataStreamReader,DomainDatabase codeEntity;
```
Sources: [src/Container.cpp:41-168](), [src/ContainerExtractor.cpp:182-202](), [src/CfbfStreamLocation.hpp:19-42]()

---

# Page: DataStream: Byte-level Reading

# DataStream: Byte-level Reading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DataStream.cpp](src/DataStream.cpp)
- [src/DataStream.hpp](src/DataStream.hpp)
- [src/StreamContext.hpp](src/StreamContext.hpp)
- [src/Streams/StreamCache.cpp](src/Streams/StreamCache.cpp)

</details>



The purpose of this section is to document the low-level byte reading primitives, string management, end-of-file (EoF) validation, unknown-data logging, data assumption, stream padding, and contextual wrapping implemented within OpenOrCadParser. The core class responsible for these tasks is `OOCP::DataStream`, which extends `std::ifstream`, paired with `OOCP::StreamContext` for stream-specific lifecycle and logging management.

## 1. Core Primitives and Class Overview

`OOCP::DataStream` acts as the primary interface through which individual streams extracted from Compound File Binary Format (CFBF) containers are read and parsed. It provides typed reading helpers for signed and unsigned integers, byte vectors, fixed/variable-length strings, alignment padding, and debugging helpers.

```
+-------------------------------------------------------+
|                    OOCP::DataStream                   |
+-------------------------------------------------------+
| - mCtx: StreamContext&                                |
+-------------------------------------------------------+
| + readInt8() / readUint8()                            |
| + readInt16() / readUint16()                          |
| + readInt32() / readUint32()                          |
| + readBytes(size_t aLen)                              |
| + discardBytes(size_t aLen)                           |
| + peek(size_t aLen)                                   |
| + readStringZeroTerm()                                |
| + readStringLenTerm()                                 |
| + readStringLenZeroTerm()                             |
| + isEoF()                                             |
| + sanitizeNoEoF()                                     |
| + sanitizeEoF()                                       |
| + assumeData(vector<uint8_t>, string)                 |
| + padRest(size_t, size_t, bool)                       |
| + printUnknownData(size_t, string)                    |
+-------------------------------------------------------+
```

Sources: `src/DataStream.hpp`, `src/DataStream.cpp`

## 2. Integer and Binary Block Reading

`DataStream` provides methods to read fixed-width integers and raw blocks of bytes. Every reading function automatically invokes `sanitizeNoEoF()` to ensure that reading operations do not overrun the underlying stream boundaries.

- **Integer Readers**: `readInt8()`, `readInt16()`, `readInt32()`, `readUint8()`, `readUint16()`, and `readUint32()` read exact numbers of bytes and cast them into their respective primitive types [src/DataStream.hpp:112-170]().
- **Byte Blocks**: `readBytes(size_t aLen)` retrieves a `std::vector<uint8_t>` of length `aLen` [src/DataStream.cpp:20-31](). `discardBytes(size_t aLen)` skips forward by `aLen` bytes using `seekg()` [src/DataStream.cpp:15-18]().
- **Peeking**: `peek(size_t aLen)` reads a sequence of bytes without advancing the stream position, restoring the original offset after completion [src/DataStream.hpp:68-83]().

Sources: `src/DataStream.hpp`, `src/DataStream.cpp`

## 3. String Reading Strategies

OrCAD files encode strings in multiple formats across different streams and structures. `DataStream` implements three specific string-decoding routines, complete with sanity checks and length limits to prevent corrupt binary data from triggering runaway allocations:

1. **Zero-Terminated Strings (`readStringZeroTerm`)**: Reads characters sequentially until a null terminator (`\0`) is encountered. It enforces a safeguard limit of 3,500 characters [src/DataStream.cpp:33-70]().
2. **Length-Terminated Strings (`readStringLenTerm`)**: Reads a `uint16_t` length prefix followed by that many characters, ensuring no internal null bytes are present [src/DataStream.cpp:72-114]().
3. **Length and Zero-Terminated Strings (`readStringLenZeroTerm`)**: Combines both approaches by reading a `uint16_t` length header, reading a zero-terminated string, and validating that the resulting string length matches the header specification [src/DataStream.cpp:116-135]().

Sources: `src/DataStream.cpp`

## 4. EoF Sanitization and Error Handling

To enforce strict structural adherence during parsing, `DataStream` provides validation primitives for end-of-file states:

- `isEoF()`: Checks if the next read operation would return `EOF` by inspecting the stream peek state [src/DataStream.hpp:45-48]().
- `sanitizeNoEoF()`: Throws a `std::runtime_error` if an unexpected end of file is reached during a read [src/DataStream.hpp:50-57]().
- `sanitizeEoF()`: Throws a `std::runtime_error` if parsing completes while bytes remain unread in the stream [src/DataStream.hpp:59-66]().

Sources: `src/DataStream.hpp`

## 5. Unknown Data Logging, Assumption, and Padding

When reverse-engineering undocumented sections of OrCAD files (such as in `StreamCache`), parsers often encounter magic bytes, constant padding, or unknown blocks. `DataStream` includes built-in debugging and assertion utilities to handle these:

- `printUnknownData(size_t aLen, const std::string& aComment)`: Reads `aLen` bytes and formats them into a hexadecimal/ASCII dump via `spdlog` debug output [src/DataStream.cpp:137-146]().
- `assumeData(const std::vector<uint8_t>& aExpectedData, const std::string& aComment)`: Reads a block of bytes and asserts that they match expected constant values (e.g., verifying zero-padding or magic headers) [src/DataStream.cpp:249-252]().
- `padRest(size_t aStartOffset, size_t aBlockSize, bool aPadIsZero)`: Ensures that a fixed-size structure or block has been fully consumed. If `aPadIsZero` is true, it verifies that all remaining bytes up to `aBlockSize` are `0x00`; otherwise, it discards or logs the remaining bytes [src/DataStream.cpp:148-186]().

Sources: `src/DataStream.cpp`, `src/Streams/StreamCache.cpp`

## 6. StreamContext Integration

`StreamContext` inherits from `ContainerContext` and binds a specific CFBF file stream to its corresponding `DataStream` instance (`mDs`), stream location (`mCfbfStreamLocation`), and an isolated logger instance writing to a dedicated log file under the extraction directory [src/StreamContext.hpp:25-42]().

```
+-----------------------------------------------------------------+
|                        StreamContext                            |
+-----------------------------------------------------------------+
| - mInputStream: fs::path                                        |
| - mCfbfStreamLocation: CfbfStreamLocation                       |
| - mDs: DataStream                                               |
| - mImgCtr: size_t                                               |
| - mAttemptedParsing: bool                                       |
| - mParsedSuccessfully: std::optional<bool>                      |
+-----------------------------------------------------------------+
                         │ embeds / owns
                         ▼
             +-----------------------+
             |      DataStream       |
             +-----------------------+
             | - std::ifstream       |
             | - mCtx: StreamContext&|
             +-----------------------+
```

Sources: `src/StreamContext.hpp`, `src/DataStream.hpp`

Sources: `src/DataStream.hpp`, `src/DataStream.cpp`, `src/StreamContext.hpp`, `src/Streams/StreamCache.cpp`

---

# Page: GenericParser, Records & Prefixes

# GenericParser, Records & Prefixes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/parser/example_structure.md](doc/parser/example_structure.md)
- [doc/parser/parser_prefixes.md](doc/parser/parser_prefixes.md)
- [doc/parser/parser_primitive.md](doc/parser/parser_primitive.md)
- [doc/parser/parser_string.md](doc/parser/parser_string.md)
- [doc/parser/parser_structure.md](doc/parser/parser_structure.md)
- [src/ContainerContext.cpp](src/ContainerContext.cpp)
- [src/GenericParser.cpp](src/GenericParser.cpp)
- [src/GenericParser.hpp](src/GenericParser.hpp)
- [src/GetStreamHelper.hpp](src/GetStreamHelper.hpp)
- [src/RecordFactory.cpp](src/RecordFactory.cpp)
- [src/Streams/StreamSchematic.cpp](src/Streams/StreamSchematic.cpp)
- [src/Structures/StructGeneralProperties.cpp](src/Structures/StructGeneralProperties.cpp)
- [src/Structures/StructPlacedInstance.cpp](src/Structures/StructPlacedInstance.cpp)
- [src/Structures/StructPlacedInstance.hpp](src/Structures/StructPlacedInstance.hpp)

</details>



This page covers the core stream-parsing mechanisms implemented in `OOCP::GenericParser`, the factory-based structure instantiation via `OOCP::RecordFactory`, the base `OOCP::Record` interface, and the structural byte-level layout patterns (prefixes, preambles, and checkpoints) documented in the parser notes.

---

## 1. Prefix Prediction and Preamble Reading (`GenericParser`)

OrCAD binary structures begin with a variable number of fixed-size prefix blocks followed by a magic preamble byte sequence (`0xff, 0xe4, 0x5c, 0x39`) [src/GenericParser.cpp:33](), [doc/parser/parser_structure.md:1-17](). The `OOCP::GenericParser` class provides helper routines to scan, predict, and consume these control sequences before parsing individual field values.

When encountering unaligned byte regions or recovering from stream drift, `OOCP::GenericParser::discard_until_preamble` searches the underlying `DataStream` for the preamble magic number, discards invalid bytes, and rewinds the stream offset [src/GenericParser.cpp:25-70]().

```mermaid
graph TD
    A["Start Parsing Structure"] --> B["OOCP::GenericParser::auto_read_prefixes"]
    B --> C["Try prefix count from 10 down to 1"]
    C --> D{"OOCP::GenericParser::read_prefixes succeeds?"}
    D -- "No" --> C
    D -- "Yes" --> E["OOCP::GenericParser::readPreamble"]
    E --> F["Checkpoint Validation FutureDataLst"]
    
    subgraph "Code Entities"
        B
        C
        D
        E
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Prefix prediction and preamble alignment data flow.*

Sources: `[src/GenericParser.cpp:25-151]()`, `[doc/parser/parser_structure.md:1-26]()`

---

## 2. Structure Dispatch and Record Factory (`RecordFactory`)

Once prefixes and preambles are consumed, composite objects (structures) are instantiated dynamically based on their decoded `Structure` enum type. `OOCP::RecordFactory::build` acts as the central dispatcher mapping stream identifiers to concrete C++ record classes [src/RecordFactory.cpp:70-76]().

```mermaid
graph TD
    A["OOCP::GenericParser::readStructure"] --> B["Read Structure Type Enum"]
    B --> C["OOCP::RecordFactory::build"]
    C --> D{"Switch on Structure Enum"}
    D --> E["Structure::Alias -> StructAlias"]
    D --> F["Structure::PlacedInstance -> StructPlacedInstance"]
    D --> G["Structure::LibraryPart -> StructLibraryPart"]
    D --> H["Structure::Port -> StructPort"]
    E --> I["Call Record::read"]
    F --> I
    G --> I
    H --> I

    subgraph "Code Entities"
        A
        C
        D
        E
        F
        G
        H
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 2: Structure dispatch and record factory instantiation flow.*

Sources: `[src/RecordFactory.cpp:70-170]()`, `[src/Structures/StructPlacedInstance.cpp:17-60]()`

---

## 3. The `Record` Base Interface (`Record.hpp`)

All parsed domain entities and structures inherit from the abstract base class `OOCP::Record`. A `Record` instance wraps stream parsing logic and provides object type identification and string serialization [src/Structures/StructPlacedInstance.hpp:21-47]().

Key responsibilities defined by `OOCP::Record`:
- **Context Access**: Holds reference to a `StreamContext` for stream I/O and logging operations.
- **Virtual Reading**: Implements `virtual void read(FileFormatVersion aVersion)` to parse field data from the stream [src/Structures/StructPlacedInstance.hpp:33]().
- **Type Identification**: Implements `virtual Structure getObjectType() const` to return the specific `Structure` enum value [src/Structures/StructPlacedInstance.hpp:40]().

Sources: `[src/Structures/StructPlacedInstance.hpp:21-47]()`

---

## 4. Parser Notes & Binary Layout Characteristics

Documentation inside `doc/parser/` highlights several repeating byte-level idioms across OrCAD files:

- **String Format**: Strings are stored with a 2-byte unsigned length prefix followed by a null-terminated ASCII/ANSI character sequence [doc/parser/parser_string.md:1-13]().
- **Prefix Length Specifiers**: Each prefix contains a length definition that serves as a checkpoint offset [doc/parser/parser_prefixes.md:1-16](). These checkpoints are validated using `FutureDataLst::checkpoint()` and `FutureDataLst::sanitizeCheckpoints()` during parsing [src/Streams/StreamSchematic.cpp:22-24](), [doc/parser/parser_structure.md:18-26]().
- **Primitives vs Structures**: Unlike structures which start with prefixes and preambles, primitives (such as lines, arcs, and text blocks) place their preamble at the *end* of the primitive block [doc/parser/parser_primitive.md:1-13]().

Sources: `[doc/parser/parser_string.md:1-14]`, `[doc/parser/parser_prefixes.md:1-16]()`, `[doc/parser/parser_primitive.md:1-13]()`, `[doc/parser/parser_structure.md:1-26]()`

---

# Page: FutureData & Checkpoints

# FutureData & Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/container_structure.md](doc/container_structure.md)
- [doc/file_container.md](doc/file_container.md)
- [doc/file_format_changes.md](doc/file_format_changes.md)
- [doc/orcad_application_history.md](doc/orcad_application_history.md)
- [src/Exception.hpp](src/Exception.hpp)
- [src/FutureData.hpp](src/FutureData.hpp)
- [src/Streams/StreamNetBundleMapData.cpp](src/Streams/StreamNetBundleMapData.cpp)

</details>



## Purpose and Scope

The `FutureData` and `FutureDataLst` mechanisms provide deferred offset tracking, forward-looking validation, and strict structural synchronization during binary stream parsing in OpenOrCadParser. Because OrCAD binary formats (`DSN`, `OLB`) frequently store size descriptors or block length headers ahead of payload data, parsers use these classes to pre-register expected byte ranges, parse structures sequentially, and assert that the parser's read head aligns precisely with expectations at checkpoint boundaries. Additionally, `Exception.hpp` defines specialized parsing exceptions used for stream verification and error recovery.

Sources: `[src/FutureData.hpp:1-69]`, `[src/Exception.hpp:1-54]`

---

## FutureData Class Architecture

The `FutureData` class represents a bounded byte range within a stream, defined by an absolute start offset and an absolute stop offset calculated relative to preamble structures `[src/FutureData.hpp:19-31]`.

```
Title: "FutureData Offset Calculation and Structure"
graph TD
    A["FutureData::FutureData"] --> B["PREAMBLE_STRIDE = 9U"]
    B --> C["mAbsStartOffset = aPreambleOffset + 9U"]
    C --> D["mAbsStopOffset = mAbsStartOffset + aSize"]
    D --> E["mParsed = false"]
```

Sources: `[src/FutureData.hpp:19-69]`

Key methods on `FutureData`:
- `getStartOffset()` and `getStopOffset()`: Return absolute stream boundaries `[src/FutureData.hpp:33-41]`.
- `getByteLen()`: Computes the exact length of the expected block `[src/FutureData.hpp:43-46]`.
- `setParsed(bool)` and `getParsed()`: Track whether a parsing routine has verified passage through this block `[src/FutureData.hpp:48-56]`.
- `string()`: Formats offset range and verification status for logging `[src/FutureData.hpp:58-62]`.

Sources: `[src/FutureData.hpp:19-69]`

---

## FutureDataLst Collection & Checkpoint State Machine

`FutureDataLst` inherits from `std::vector<FutureData>` and is bound to a `StreamContext` via reference `[src/FutureData.hpp:71-78]`. It provides lookup helpers, removal methods, and execution checkpoints.

```
Title: "FutureDataLst Checkpoint State Flow"
graph TD
    A["FutureDataLst::checkpoint"] --> B["currOffset = mCtx.get().mDs.getCurrentOffset()"]
    B --> C{Match found by StopOffset?}
    C -->|Yes| D{Already Parsed?}
    D -->|Yes| E["Log Error & Throw std::runtime_error (Duplicate Checkpoint)"]
    D -->|No| F["futureData.setParsed(true)"]
    C -->|No| G{Collection Empty?}
    G -->|Yes| H["Log Trace: Checkpoint not found"]
    G -->|No| I["Log Error & Throw std::runtime_error (Incorrect Position)"]
```

Sources: `[src/FutureData.hpp:146-189]`

Key routines provided by `FutureDataLst`:
- **Offset Queries**: `getByStartOffset()` and `getByStopOffset()` search the list for specific absolute boundaries `[src/FutureData.hpp:80-112]`.
- **Item Removal**: `removeByStartOffset()` and `removeByStopOffset()` permit dynamic removal of tracking entries if blocks are skipped or handled out-of-band `[src/FutureData.hpp:114-144]`.
- **`checkpoint()`**: Compares the data stream's current read position (`mDs.getCurrentOffset()`) against registered stop offsets. If a match is found and unparsed, it marks it as parsed. If already parsed, it flags a duplicate checkpoint error. If no match is found while elements remain, it throws an error `[src/FutureData.hpp:146-189]`.
- **`sanitizeCheckpoints()`**: Iterates through all registered `FutureData` items and asserts that `mParsed` is true for every single one. If any entry remains unparsed, it dumps debug information and throws `std::runtime_error` `[src/FutureData.hpp:191-214]`.

Sources: `[src/FutureData.hpp:71-233]`

---

## Practical Stream Usage: StreamNetBundleMapData

Stream parsers leverage `FutureDataLst` alongside `GenericParser` to ensure that automatic prefix readings and sub-structures consume the exact number of bytes specified by the container format. For example, `StreamNetBundleMapData::read` registers and validates local future data blocks `[src/Streams/StreamNetBundleMapData.cpp:34-47]`.

```
Title: "Stream Parsing Integration with FutureDataLst"
graph TD
    A["OOCP::StreamNetBundleMapData::read"] --> B["localFutureLst{mCtx}"]
    B --> C["parser.auto_read_prefixes(Structure::NetGroup, localFutureLst)"]
    C --> D["parser.readPreamble()"]
    D --> E["localFutureLst.checkpoint()"]
    E --> F["ds.assumeData(...)"]
    F --> G["localFutureLst.checkpoint()"]
    G --> H["localFutureLst.sanitizeCheckpoints()"]
```

Sources: `[src/Streams/StreamNetBundleMapData.cpp:12-48]`

Sources: `[src/Streams/StreamNetBundleMapData.cpp:1-70]`

---

## Error Recovery & Exception.hpp

When parsing anomalies occur—such as layout mismatches between file format versions, unrecognized enum mappings, or broken stream sizes—OpenOrCadParser throws specific structured exceptions defined in `Exception.hpp` `[src/Exception.hpp:1-54]`.

```
Title: "Exception Hierarchy and Error Handling"
graph TD
    A["std::exception"] --> B["std::invalid_argument"]
    A --> C["std::runtime_error"]
    B --> D["InvalidEnumEntry"]
    C --> E["FileFormatChanged"]
    C --> F["MisinterpretedData"]
    C --> G["MissingFileFormatCheck"]
```

Sources: `[src/Exception.hpp:1-54]`

Exception types defined in `Exception.hpp`:
- `InvalidEnumEntry<T, TVal>`: Thrown when an enum conversion via `magic_enum` encounters an unmapped integer value `[src/Exception.hpp:19-25]`.
- `FileFormatChanged`: Indicates that a structure layout differs across OrCAD file format versions `[src/Exception.hpp:28-34]`.
- `MisinterpretedData`: Thrown when block length assertions fail (e.g., `start offset + expected length != current offset`) `[src/Exception.hpp:36-44]`.
- `MissingFileFormatCheck`: Signals that a parser function omitted a required version check for a given `FileFormatVersion` `[src/Exception.hpp:46-53]`.

Sources: `[src/Exception.hpp:1-54]`

---

# Page: StreamFactory Dispatch

# StreamFactory Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [src/Container.cpp](src/Container.cpp)
- [src/Container.hpp](src/Container.hpp)
- [src/Stream.hpp](src/Stream.hpp)
- [src/StreamFactory.cpp](src/StreamFactory.cpp)
- [src/StreamFactory.hpp](src/StreamFactory.hpp)
- [src/Structures/StructBookMarkSymbolInst.cpp](src/Structures/StructBookMarkSymbolInst.cpp)
- [src/VisitorPattern.hpp](src/VisitorPattern.hpp)
- [src/XmlExporter.hpp](src/XmlExporter.hpp)

</details>



## Purpose and Scope

The **StreamFactory Dispatch** subsystem is responsible for translating individual raw files extracted from a Compound File Binary Format (CFBF) container (such as a DSN, OLB, or DBK file) into strongly-typed, domain-specific `Stream` objects. Because OrCAD files store diverse design entities—such as libraries, schematics, pages, hierarchical structures, and computer-aided manufacturing metadata—in a hierarchical file-system-like CFBF structure, `OOCP::StreamFactory` uses pattern matching against file path locations to dispatch each stream to its corresponding parser implementation.

This page details the `OOCP::Stream` base interface, the pattern matching infrastructure provided by `OOCP::CfbfStreamLocation`, the factory dispatch logic in `OOCP::StreamFactory`, and how the container iteration feeds these components.

Sources: `src/Stream.hpp`, `src/StreamFactory.hpp`, `src/StreamFactory.cpp`, `src/Container.cpp`

---

## The Stream Base Interface (`OOCP::Stream`)

All stream parsers inherit from the abstract base class `OOCP::Stream`, defined in `[src/Stream.hpp:22-78]()`. This interface establishes the lifecycle contract for parsing a single CFBF stream:

- **`read(FileFormatVersion aVersion)`**: Pure virtual method implemented by concrete stream subclasses [src/Stream.hpp:36]() to parse the stream's binary records.
- **`to_string()`**: Pure virtual method returning a string representation of the parsed stream data [src/Stream.hpp:34]().
- **`getStreamType()`**: Pure virtual method returning the corresponding `StreamType` enum value [src/Stream.hpp:74]().
- **Lifecycle Helpers**: `openFile()` and `closeFile()` manage input stream state and log stream sizes [src/Stream.hpp:38-50]().
- **Error Handling**: `exceptionHandling()` catches parsing exceptions and emits detailed diagnostic reports containing the container path, current file path, and byte stream offset [src/Stream.hpp:52-72]().

Each `Stream` instance maintains a `StreamContext` (`mCtx`), which wraps the `ContainerContext`, input file path, byte reader (`DataStream`), and logging facilities [src/Stream.hpp:77]().

```mermaid
classDiagram
    class Stream {
        <<abstract>>
        #StreamContext mCtx
        +openFile() void
        +closeFile() void
        +exceptionHandling() void
        +read(FileFormatVersion aVersion)* void
        +to_string()* string
        +getStreamType()* StreamType
    }
    class StreamAdminData {
        +read() void
        +to_string() string
        +getStreamType() StreamType
    }
    class StreamCache {
        +read() void
        +to_string() string
        +getStreamType() StreamType
    }
    class StreamDsnStream {
        +read() void
        +to_string() string
        +getStreamType() StreamType
    }
    class StreamLibrary {
        +read() void
        +to_string() string
        +getStreamType() StreamType
    }

    Stream <|-- StreamAdminData
    Stream <|-- StreamCache
    Stream <|-- StreamDsnStream
    Stream <|-- StreamLibrary
```
*Figure 1: Stream base interface and concrete subclass hierarchy.*

Sources: `src/Stream.hpp`

---

## Stream Factory and Pattern Matching (`OOCP::StreamFactory`)

The factory class `OOCP::StreamFactory` (`[src/StreamFactory.hpp:12-16]`) exposes a single static method, `OOCP::StreamFactory::build()`, defined in `[src/StreamFactory.cpp:28]()`. 

### Dispatch Logic & Pattern Matching

When `build()` receives a container context and an extracted file path, it constructs an `OOCP::CfbfStreamLocation` object representing the path relative to the extracted CFBF root [src/StreamFactory.cpp:30](). It then matches the path against known patterns using wildcard support (`std::nullopt` represents wildcard segments).

If a match is found, the factory instantiates and returns the appropriate `std::unique_ptr<Stream>` subclass. If a stream path is recognized in OrCAD formats but lacks an implementation in the parser, a warning is logged and a null pointer is returned.

```mermaid
graph TD
    A["Container::parseDatabaseFile"] --> B["fs::recursive_directory_iterator"]
    B --> C["StreamFactory::build(ContainerContext&, fs::path&)"]
    C --> D["CfbfStreamLocation(aInputStream, aCtx.mExtractedCfbfPath)"]
    D --> E{"Pattern Match?"}
    E -->|"/AdminData"| F["make_unique<StreamAdminData>"]
    E -->|"/Cache"| G["make_unique<StreamCache>"]
    E -->|"/DsnStream"| H["make_unique<StreamDsnStream>"]
    E -->|"/Library"| I["make_unique<StreamLibrary>"]
    E -->|"/Graphics/$Types$"| J["make_unique<StreamDTypeD>"]
    E -->|Unimplemented Pattern| K["Logger Warn & Return Null"]
    
    F --> L["Database::mStreams"]
    G --> L
    H --> L
    I --> L
    J --> L
```
*Figure 2: Dispatch and pattern matching data flow bridging natural language paths to code entities.*

Sources: `src/StreamFactory.cpp`, `src/StreamFactory.hpp`, `src/Container.cpp`

---

## Container Integration & Data Flow

The integration between the CFBF container extraction and stream dispatch occurs during the execution of `OOCP::Container::parseDatabaseFile()` (`[src/Container.cpp:142-169]()`). 

1. **Extraction**: The container is unpacked into a unique temporary directory via `Container::extractContainer()` [src/Container.cpp:56]().
2. **Iteration**: `parseDatabaseFile()` performs a recursive directory iteration over the extracted files [src/Container.cpp:149]().
3. **Dispatch**: For each regular file found, `StreamFactory::build()` is invoked [src/Container.cpp:160]().
4. **Registration**: Valid stream pointers returned by the factory are collected into `mDb.mStreams` [src/Container.cpp:167]() before being distributed to sequential or parallel parsing job queues.

Sources: `src/Container.cpp`

---

# Page: Stream Parsers

# Stream Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [src/StreamFactory.cpp](src/StreamFactory.cpp)
- [src/VisitorPattern.hpp](src/VisitorPattern.hpp)
- [src/XmlExporter.hpp](src/XmlExporter.hpp)

</details>



The purpose of this section is to provide a high-level overview of the stream parsers implemented under `src/Streams/` in `OpenOrCadParser`. OrCAD design (`.dsn`) and library (`.olb`) files are structured as Compound File Binary Format (CFBF) containers holding distinct data streams. The `OOCP::StreamFactory` inspects stream paths within the container and dispatches them to specialized `OOCP::Stream` subclasses for byte-level parsing and structure extraction.

For complete details on specific stream categories, refer to the child pages:
- [Library & Package Streams](#3.1)
- [Design, Schematic & Page Streams](#3.2)
- [Hierarchy, Cache & Auxiliary Streams](#3.3)

---

### Stream Dispatch Architecture

```mermaid
graph TD
    CFBFContainer["CFBFContainerFile"] --> |"ContainerExtractor"| StreamFactoryCode["OOCP::StreamFactory::build"]
    StreamFactoryCode --> |"/Library"| StreamLibrary["OOCP::StreamLibrary"]
    StreamFactoryCode --> |"/DsnStream"| StreamDsnStream["OOCP::StreamDsnStream"]
    StreamFactoryCode --> |"/Cache"| StreamCache["OOCP::StreamCache"]
    StreamFactoryCode --> |"/AdminData"| StreamAdminData["OOCP::StreamAdminData"]
```
*Sources: [lib/CMakeLists.txt:29-43](), [src/StreamFactory.cpp:28-56]()*

---

## 3.1 Library & Package Streams

Library and package streams are responsible for reading parts, symbols, fonts, and bill-of-materials metadata stored in `.olb` files or embedded design caches. These streams parse primitive graphical shapes and hierarchical library definitions into structured objects like `OOCP::StructLibraryPart` and `OOCP::StreamPackage`.

For comprehensive technical details, see [Library & Package Streams](#3.1).

*Sources: [lib/CMakeLists.txt:30-43](), [src/VisitorPattern.hpp:105-119]()*

---

## 3.2 Design, Schematic & Page Streams

Design, schematic, and page streams process the core schematic hierarchy of a `.dsn` file. `OOCP::StreamDsnStream` handles top-level design configuration, while `OOCP::StreamSchematic` and `OOCP::StreamPage` parse individual schematic sheets, wire connections, ports, and placed instances.

For comprehensive technical details, see [Design, Schematic & Page Streams](#3.2).

*Sources: [lib/CMakeLists.txt:33-42](), [src/VisitorPattern.hpp:109-118]()*

---

## 3.3 Hierarchy, Cache & Auxiliary Streams

Auxiliary streams manage cross-sheet references, design caches, net bundle mapping data, administrative properties, and electrical rule checking (ERC) data. Classes such as `OOCP::StreamHierarchy`, `OOCP::StreamCache`, and `OOCP::StreamERC` extract metadata that supports design traversal and verification.

For comprehensive technical details, see [Hierarchy, Cache & Auxiliary Streams](#3.3).

*Sources: [lib/CMakeLists.txt:29-39](), [src/VisitorPattern.hpp:105-115]()*

---

### Stream Traversal and Export Pipeline

```mermaid
graph TD
    ParsedStreams["ParsedStreamObjects"] --> |"accept(Visitor&)"| VisitorInterface["OOCP::Visitor"]
    VisitorInterface --> |"implements"| XmlExportCode["OOCP::XmlExporter"]
    XmlExportCode --> |"visit(const StreamPackage&)"| XmlPackage["XmlExporter::visit(const StreamPackage& aObj)"]
    XmlExportCode --> |"visit(const StructLibraryPart&)"| XmlPart["XmlExporter::visit(const StructLibraryPart& aObj)"]
```
*Sources: [src/VisitorPattern.hpp:85-154](), [src/XmlExporter.hpp:33-233]*

---

# Page: Library & Package Streams

# Library & Package Streams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Streams/StreamBOMDataStream.cpp](src/Streams/StreamBOMDataStream.cpp)
- [src/Streams/StreamBOMDataStream.hpp](src/Streams/StreamBOMDataStream.hpp)
- [src/Streams/StreamDirectoryStruct.cpp](src/Streams/StreamDirectoryStruct.cpp)
- [src/Streams/StreamDirectoryStruct.hpp](src/Streams/StreamDirectoryStruct.hpp)
- [src/Streams/StreamERC.cpp](src/Streams/StreamERC.cpp)
- [src/Streams/StreamERC.hpp](src/Streams/StreamERC.hpp)
- [src/Streams/StreamLibrary.cpp](src/Streams/StreamLibrary.cpp)
- [src/Streams/StreamLibrary.hpp](src/Streams/StreamLibrary.hpp)
- [src/Streams/StreamPackage.cpp](src/Streams/StreamPackage.cpp)
- [src/Streams/StreamPackage.hpp](src/Streams/StreamPackage.hpp)

</details>



This page documents the technical implementation and data flow for OrCAD library, package, directory, and BOM data streams within `OpenOrCadParser`. These streams reside under `src/Streams/` and are responsible for decoding component metadata, font definitions, part cell configurations, hierarchical directory structures, and bill-of-materials data from CFBF container streams.

---

## 1. StreamLibrary: Metadata, Fonts, and Part Fields

`StreamLibrary` handles the root configuration and metadata stream for both design (`.DSN`) and library (`.OLB`) files. It extracts database identification headers, creation/modification timestamps, Win32 font structures (`LOGFONTA`), property-to-part-field mappings, page settings, and part alias lists.

### Implementation and Execution Flow

When `StreamLibrary::read()` is invoked, it predicts the file format version via `GenericParser` if unknown [src/Streams/StreamLibrary.cpp:26-30](). It then reads a zero-terminated introduction string and sanitizes the fixed-size OrCAD buffer padding [src/Streams/StreamLibrary.cpp:34-47]().

```mermaid
graph TD
    Start["StreamLibrary::read"] --> CheckVersion{{"aVersion == Unknown?"}}
    CheckVersion -- Yes --> Predict["GenericParser::predictVersion"]
    CheckVersion -- No --> ReadIntro["ds.readStringZeroTerm"]
    Predict --> ReadIntro
    ReadIntro --> Pad["ds.padRest 32 bytes"]
    Pad --> DetectDB{{"Introduction starts_with?"}}
    DetectDB -- "OrCAD Windows Design" --> SetDesign["mDbType = DatabaseType::Design"]
    DetectDB -- "OrCAD Windows Library" --> SetLibrary["mDbType = DatabaseType::Library"]
    SetDesign --> ReadMeta["Read version, timestamps, LOGFONTA fonts"]
    SetLibrary --> ReadMeta
    ReadMeta --> ReadFields["Read strLstPartField & PageSettings"]
    ReadFields --> ReadStrLst["Read strLst & partAliases"]
    ReadStrLst --> End["ds.sanitizeEoF"]
    
    style Start fill:none,stroke:#000,stroke-width:2px
    style End fill:none,stroke:#000,stroke-width:2px
```

*Sources: [src/Streams/StreamLibrary.cpp:19-193](), [src/Streams/StreamLibrary.hpp:21-71]()*

---

## 2. StreamPackage: Part Cells and Library Parts

`StreamPackage` parses component packaging structures, including part cells, library parts, and container package definitions.

### Structure Dispatch

The parser reads an array count of part cells (`lenPartCells`), dynamically instantiating `StructPartCell` objects via `GenericParser::readStructure()` [src/Streams/StreamPackage.cpp:18-24](). For each part cell, it reads an inner array of library parts (`lenLibraryParts`) instantiating `StructLibraryPart` [src/Streams/StreamPackage.cpp:26-33](). Finally, it parses the primary `StructPackage` object [src/Streams/StreamPackage.cpp:36]().

```mermaid
graph TD
    A["StreamPackage::read"] --> B["ds.readUint16 lenPartCells"]
    B --> C{{"Loop i < lenPartCells"}}
    C -->|Yes| D["parser.readStructure -> StructPartCell"]
    D --> E["ds.readUint16 lenLibraryParts"]
    E --> F{{"Loop j < lenLibraryParts"}}
    F -->|Yes| G["parser.readStructure -> StructLibraryPart"]
    F -->|No| C
    G --> F
    C -->|No| H["parser.readStructure -> StructPackage"]
    H --> I["ds.sanitizeEoF"]

    style A fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```

*Sources: [src/Streams/StreamPackage.cpp:11-42](), [src/Streams/StreamPackage.hpp:21-50]()*

---

## 3. Directory Streams (`StreamDirectoryStruct`)

Directory streams maintain indexes of symbols, packages, cells, parts, views, graphics, and export blocks within the database container. All specialized directory streams inherit from `StreamDirectoryStruct`.

### Class Hierarchy

```mermaid
graph TD
    Stream["Stream"] --> StreamDirectoryStruct["StreamDirectoryStruct"]
    StreamDirectoryStruct --> StreamCellsDirectory["StreamCellsDirectory"]
    StreamDirectoryStruct --> StreamExportBlocksDirectory["StreamExportBlocksDirectory"]
    StreamDirectoryStruct --> StreamGraphicsDirectory["StreamGraphicsDirectory"]
    StreamDirectoryStruct --> StreamPackagesDirectory["StreamPackagesDirectory"]
    StreamDirectoryStruct --> StreamPartsDirectory["StreamPartsDirectory"]
    StreamDirectoryStruct --> StreamSymbolsDirectory["StreamSymbolsDirectory"]
    StreamDirectoryStruct --> StreamViewsDirectory["StreamViewsDirectory"]

    style Stream fill:none,stroke:#000,stroke-width:2px
```

### Directory Record Layout

Each `StreamDirectoryStruct` reads a `lastModifiedDate` timestamp followed by an item count [src/Streams/StreamDirectoryStruct.cpp:17-20](). Each `DirItemType` record contains:
* `name`: Zero-terminated string identifier [src/Streams/StreamDirectoryStruct.cpp:27]().
* `componentType`: Mapped via `ToComponentType()` [src/Streams/StreamDirectoryStruct.cpp:31]().
* `fileFormatVersion`: Validated against known version identifiers (e.g., `445` through `472`) [src/Streams/StreamDirectoryStruct.cpp:40-54]().
* `timezone`: 16-bit signed integer offset [src/Streams/StreamDirectoryStruct.cpp:56]().

*Sources: [src/Streams/StreamDirectoryStruct.hpp:18-223](), [src/Streams/StreamDirectoryStruct.cpp:11-68]()*

---

## 4. StreamBOMDataStream: Bill-of-Materials Data Parsing

`StreamBOMDataStream` processes flat BOM-related data strings separated by a specific magic byte identifier (`0xf9`) [src/Streams/StreamBOMDataStream.cpp:30-51]().

### Parsing Logic
1. Reads an `expectedByteLen` 32-bit unsigned integer [src/Streams/StreamBOMDataStream.cpp:17]().
2. Compares `expectedByteLen` against the actual file size minus the length header size [src/Streams/StreamBOMDataStream.cpp:23-28]().
3. Iterates through the stream while byte values match `0xf9`, accumulating characters into distinct property strings [src/Streams/StreamBOMDataStream.cpp:35-51]().

*Sources: [src/Streams/StreamBOMDataStream.hpp:15-36](), [src/Streams/StreamBOMDataStream.cpp:10-57]()*

---

# Page: Design, Schematic & Page Streams

# Design, Schematic & Page Streams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/related_projects.md](doc/related_projects.md)
- [src/ContainerContext.cpp](src/ContainerContext.cpp)
- [src/GenericParser.cpp](src/GenericParser.cpp)
- [src/PageSettings.cpp](src/PageSettings.cpp)
- [src/PageSettings.hpp](src/PageSettings.hpp)
- [src/Streams/StreamDsnStream.hpp](src/Streams/StreamDsnStream.hpp)
- [src/Streams/StreamPage.cpp](src/Streams/StreamPage.cpp)
- [src/Streams/StreamPage.hpp](src/Streams/StreamPage.hpp)
- [src/Streams/StreamSchematic.cpp](src/Streams/StreamSchematic.cpp)
- [src/Structures/StructBusEntry.hpp](src/Structures/StructBusEntry.hpp)
- [src/Structures/StructGeneralProperties.cpp](src/Structures/StructGeneralProperties.cpp)

</details>



## Purpose and Scope

This section covers the stream parsers responsible for interpreting top-level design containers (`StreamDsnStream`), schematic folder hierarchies (`StreamSchematic`), and individual schematic sheet contents (`StreamPage`) within an OrCAD DSN file. These streams constitute the core hierarchical structure of a schematic design project, mapping design files, schematic folders, pages, and their associated graphical and electrical primitives.

Sources: `src/Streams/StreamDsnStream.hpp`, `src/Streams/StreamSchematic.cpp`, `src/Streams/StreamPage.hpp`, `src/Streams/StreamPage.cpp`

---

## 1. Design Stream Parser (`StreamDsnStream`)

The `StreamDsnStream` class represents the primary design configuration stream within the CFBF container hierarchy. It inherits from the base `Stream` interface and manages top-level design initialization.

* **Class Definition:** `OOCP::StreamDsnStream` is defined in `[src/Streams/StreamDsnStream.hpp:15-36]()`.
* **Stream Type:** Returns `StreamType::DsnStream` via `[src/Streams/StreamDsnStream.hpp:32-35]()`.
* **Behavior:** Implements the `read()` virtual method to process design-level initialization data.

Sources: `src/Streams/StreamDsnStream.hpp`

---

## 2. Schematic Stream Parser (`StreamSchematic`)

The `StreamSchematic` class parses schematic folder objects, which group multiple schematic pages together under a common hierarchy.

* **Parsing Implementation:** Located in `[src/Streams/StreamSchematic.cpp:8-67]`.
* **Key Steps in `read()`:**
  1. Automatically reads block prefixes using `GenericParser::auto_read_prefixes()` and `FutureDataLst` checkpointing `[src/Streams/StreamSchematic.cpp:15-24]()`.
  2. Reads the schematic name string using `DataStream::readStringLenZeroTerm()` `[src/Streams/StreamSchematic.cpp:28-30]()`.
  3. Reads the count of pages contained within the schematic (`schematicPages`) and loops to read individual page name strings `[src/Streams/StreamSchematic.cpp:34-42]()`.
  4. Consumes auxiliary length-prefixed unknown blocks and sanitizes end-of-file state `[src/Streams/StreamSchematic.cpp:44-64]()`.

Sources: `[src/Streams/StreamSchematic.cpp:1-68]()`

---

## 3. Schematic Page Stream Parser (`StreamPage`)

`StreamPage` parses individual schematic sheet files, extracting canvas properties, title blocks, net associations, wires, placed component instances, ports, global signals, off-page connectors, and bus structures.

### Parsing Order and Contained Structures

The `StreamPage::read()` method parses records sequentially using `GenericParser`:

```mermaid
graph TD
    Start["StreamPage::read()"] --> Pfx["parser.auto_read_prefixes()"]
    Pfx --> Name["ds.readStringLenZeroTerm() [name]"]
    Name --> Size["ds.readStringLenZeroTerm() [pageSize]"]
    Size --> Settings["pageSettings.read()"]
    Settings --> Blocks["Read TitleBlocks, T0x34s, T0x35s"]
    Blocks --> Wires["Read StructWire instances"]
    Wires --> Instances["Read StructPlacedInstance instances"]
    Instances --> Electrical["Read Ports, Globals, OffPageConnectors, ERCObjects"]
    Electrical --> Misc["Read BusEntries, GraphicInsts, Structs 10 & 11"]
    Misc --> End["sanitizeCheckpoints() & sanitizeEoF()"]
```
Sources: `[src/Streams/StreamPage.cpp:12-191]()`

### Contained Data Structures

The `StreamPage` class stores parsed entities in strongly typed vectors of unique pointers to `Record` subclasses:

| Member Variable | C++ Type | Description |
| :--- | :--- | :--- |
| `name` | `std::string` | Name of the schematic page (`[src/Streams/StreamPage.hpp:64]`) |
| `pageSize` | `std::string` | Descriptive page dimension string (`[src/Streams/StreamPage.hpp:65]`) |
| `pageSettings` | `PageSettings` | Canvas configuration, grid settings, and date timestamps (`[src/Streams/StreamPage.hpp:66]`) |
| `titleBlocks` | `std::vector<std::unique_ptr<StructTitleBlock>>` | Page title block drawing elements (`[src/Streams/StreamPage.hpp:68]`) |
| `t0x34s` / `t0x35s` | `std::vector<std::unique_ptr<StructT0x34>>` etc. | Undocumented internal page structures (`[src/Streams/StreamPage.hpp:69-70]`) |
| `wires` | `std::vector<std::unique_ptr<StructWire>>` | Schematic wire segments (`[src/Streams/StreamPage.hpp:71]`) |
| `placedInstances` | `std::vector<std::unique_ptr<StructPlacedInstance>>` | Placed component instances (`[src/Streams/StreamPage.hpp:72]`) |
| `ports` | `std::vector<std::unique_ptr<StructPort>>` | Sheet input/output ports (`[src/Streams/StreamPage.hpp:73]`) |
| `globals` | `std::vector<std::unique_ptr<StructGlobal>>` | Global power and signal symbols (`[src/Streams/StreamPage.hpp:74]`) |
| `offPageConnectors` | `std::vector<std::unique_ptr<StructOffPageConnector>>` | Inter-sheet connectors (`[src/Streams/StreamPage.hpp:75]`) |
| `ercObjects` | `std::vector<std::unique_ptr<StructERCObject>>` | Electrical Rule Check markers (`[src/Streams/StreamPage.hpp:76]`) |
| `busEntries` | `std::vector<std::unique_ptr<StructBusEntry>>` | Bus tap entries (`[src/Streams/StreamPage.hpp:77]`) |
| `graphicInsts` | `std::vector<std::unique_ptr<StructGraphicInst>>` | Miscellaneous graphical drawings (`[src/Streams/StreamPage.hpp:78]`) |

Sources: `[src/Streams/StreamPage.hpp:64-78]`, `[src/Streams/StreamPage.cpp:12-188]`

---

## 4. Page Canvas & Grid Configuration (`PageSettings`)

The `PageSettings` class captures sheet geometry, grid properties, metric flags, and display options.

* **Class Inheritance:** Inherits from `Other` (`[src/PageSettings.hpp:16]`).
* **Reading Logic:** Implemented in `[src/PageSettings.cpp:10-107]`.
* **Key Fields:**
  * Creation and modification timestamps (`createDateTime`, `modifyDateTime`) `[src/PageSettings.hpp:54-55]`.
  * Canvas width and height (`width`, `height`) `[src/PageSettings.hpp:57-58]`.
  * Pin-to-pin spacing (`pinToPin`) `[src/PageSettings.hpp:60]`.
  * Grid reference counts and widths (`horizontalCount`, `verticalCount`, `horizontalWidth`, `verticalWidth`) `[src/PageSettings.hpp:62-66]`.
  * Display and print visibility flags (`borderDisplayed`, `gridRefDisplayed`, `titleblockDisplayed`, `ansiGridRefs`, `isMetric`) `[src/PageSettings.hpp:86-96]`.

Sources: `[src/PageSettings.hpp:16-97]`, `[src/PageSettings.cpp:1-107]`

---

## Code Entity Architecture Diagrams

### Stream Page Parsing Flow
The diagram below maps the functional parsing steps in `StreamPage.cpp` to code entities and data readers.

```mermaid
graph TD
    StreamPage["OOCP::StreamPage"] --> ReadMethod["read(FileFormatVersion)"]
    ReadMethod --> Parser["OOCP::GenericParser"]
    Parser --> Future["OOCP::FutureDataLst"]
    ReadMethod --> Settings["OOCP::PageSettings::read()"]
    ReadMethod --> StructLoop["parser.readStructure()"]
    StructLoop --> Wire["OOCP::StructWire"]
    StructLoop --> Port["OOCP::StructPort"]
    StructLoop --> Instance["OOCP::StructPlacedInstance"]
    StructLoop --> Title["OOCP::StructTitleBlock"]
```
Sources: `[src/Streams/StreamPage.cpp:12-188]`, `[src/Streams/StreamPage.hpp:28-79]`, `[src/PageSettings.cpp:10-107]`

### Schematic Page Data Model Hierarchy
This diagram associates the `StreamPage` domain container with its contained configuration and geometric record types.

```mermaid
graph TD
    StreamPageContainer["OOCP::StreamPage"] --> PageSet["OOCP::PageSettings"]
    StreamPageContainer --> WireVec["std::vector<StructWire>"]
    StreamPageContainer --> PortVec["std::vector<StructPort>"]
    StreamPageContainer --> InstVec["std::vector<StructPlacedInstance>"]
    StreamPageContainer --> BusVec["std::vector<StructBusEntry>"]
    StreamPageContainer --> GlobalVec["std::vector<StructGlobal>"]
```
Sources: `[src/Streams/StreamPage.hpp:64-79]`, `[src/PageSettings.hpp:16-97]`

---

# Page: Hierarchy, Cache & Auxiliary Streams

# Hierarchy, Cache & Auxiliary Streams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DataStream.cpp](src/DataStream.cpp)
- [src/DataStream.hpp](src/DataStream.hpp)
- [src/Enums/ComponentType.hpp](src/Enums/ComponentType.hpp)
- [src/Enums/Structure.hpp](src/Enums/Structure.hpp)
- [src/Primitives/PrimSymbolVector.cpp](src/Primitives/PrimSymbolVector.cpp)
- [src/Streams/StreamAdminData.hpp](src/Streams/StreamAdminData.hpp)
- [src/Streams/StreamCache.cpp](src/Streams/StreamCache.cpp)
- [src/Streams/StreamHSObjects.cpp](src/Streams/StreamHSObjects.cpp)
- [src/Streams/StreamHierarchy.cpp](src/Streams/StreamHierarchy.cpp)
- [src/Streams/StreamHierarchy.hpp](src/Streams/StreamHierarchy.hpp)
- [src/Streams/StreamNetBundleMapData.hpp](src/Streams/StreamNetBundleMapData.hpp)

</details>



This page covers the technical implementation of secondary, hierarchy, cache, and administrative streams within OpenOrCadParser. These streams—specifically `StreamHierarchy`, `StreamCache`, `StreamHSObjects`, `StreamNetBundleMapData`, `StreamAdminData`, and `StreamERC`—manage multi-sheet schematic hierarchy linkages, net bundle definitions, cached component descriptions, and workspace metadata inside OrCAD `DSN` and `DBK` container files.

---

## 3.3.1 `StreamHierarchy` & Hierarchical Structure Parsing

The `StreamHierarchy` class (`[src/Streams/StreamHierarchy.hpp:23-56]()`) parses hierarchical design relationships, sheet connections, net database ID mappings, and structural elements binding parent schematics to child blocks.

The parsing routine (`[src/Streams/StreamHierarchy.cpp:11-121]()`) initiates by checking the file format version. If version is `FileFormatVersion::Unknown`, it triggers version prediction via `parser.predictVersion()` (`[src/Streams/StreamHierarchy.cpp:18-22]()`). It then sequentially parses unknown prefixes, schematic names, and specific hierarchical structure vectors:
1. `StructSthInHierarchy2` collections (`[src/Streams/StreamHierarchy.cpp:32-45]()`)
2. `StructNetDbIdMapping` net database ID mappings (`[src/Streams/StreamHierarchy.cpp:47-62]()`)
3. `StructSthInHierarchy3` collections (`[src/Streams/StreamHierarchy.cpp:64-73]()`)
4. `StructT0x5b` records based on bitwise version flags (`[src/Streams/StreamHierarchy.cpp:75-84]()`)
5. `StructSthInHierarchy1` and associated `StructSomeHierarchyBase` objects (`[src/Streams/StreamHierarchy.cpp:91-115]()`)

```mermaid
graph TD
    A["StreamHierarchy::read"] --> B["GenericParser::predictVersion"]
    B --> C["DataStream::readStringLenZeroTerm (schematicName)"]
    C --> D["Parse StructSthInHierarchy2 Loop"]
    D --> E["Parse StructNetDbIdMapping Loop"]
    E --> F["Parse StructSthInHierarchy3 Loop"]
    F --> G["Parse StructT0x5b Loop"]
    G --> H["Parse StructSthInHierarchy1 & StructSomeHierarchyBase Loop"]
    H --> I["DataStream::sanitizeEoF"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Natural Language to Code Entity Space — `StreamHierarchy` Parsing Flow*

Sources: `[src/Streams/StreamHierarchy.hpp:1-56](), [src/Streams/StreamHierarchy.cpp:11-121]()`

---

## 3.3.2 `StreamCache` Design Object Caching

`StreamCache` (`[src/Streams/StreamCache.cpp:12-157]`) processes the internal cache stream, which holds pre-compiled or cached part descriptions, library references, reference designators, and associated structural primitives.

The parsing implementation evaluates early-out conditions for empty caches (expecting 10 zero bytes via `DataStream::assumeData()`) (`[src/Streams/StreamCache.cpp:39-48]`). For populated caches, it loops through item entries, reading optional reference designators (`someRefDes`), symbol names, identity pairs (`some_id0` and `some_id1`), and terminating structural records via `GenericParser::readStructure()` (`[src/Streams/StreamCache.cpp:54-148]()`).

```mermaid
graph TD
    A["OOCP::StreamCache::read"] --> B["GenericParser::tryRead (Empty Cache Check)"]
    B -- Yes --> C["DataStream::assumeData (10 Zeros)"]
    B -- No --> D["Loop Over Entries (!ds.isEoF)"]
    D --> E["DataStream::readStringLenZeroTerm (name)"]
    E --> F["DataStream::peek / Compare IDs"]
    F --> G["Read someVal / Optional Strings"]
    G --> H["GenericParser::readStructure"]
    H --> I["DataStream::sanitizeEoF"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Code Entity Space — `StreamCache` Execution Path*

Sources: `[src/Streams/StreamCache.cpp:12-157]()`

---

## 3.3.3 Auxiliary Streams (`StreamHSObjects`, `StreamAdminData`, `StreamNetBundleMapData`)

Several auxiliary streams represent administrative or structural placeholders within the CFBF container. These streams perform minimal parsing or enforce strict zero-padding assumptions:

- **`StreamHSObjects`**: Validates hierarchical symbol object payloads by asserting fixed blocks of zero bytes via `DataStream::assumeData()` (`[src/Streams/StreamHSObjects.cpp:10-23]()`).
- **`StreamAdminData`**: Subclasses `Stream` (`[src/Streams/StreamAdminData.hpp:15-36]()`) to handle administrative workspace metadata.
- **`StreamNetBundleMapData`**: Subclass of `Stream` (`[src/Streams/StreamNetBundleMapData.hpp:14-35]()`) dedicated to net bundle mapping definitions.
- **`StreamERC`**: Manages Electrical Rule Check (ERC) configuration and instance mapping data associated with schematic validation.

```mermaid
graph LR
    A["StreamFactory Dispatch"] --> B["StreamHierarchy"]
    A --> C["StreamCache"]
    A --> D["StreamHSObjects"]
    A --> E["StreamAdminData"]
    A --> F["StreamNetBundleMapData"]
    A --> G["StreamERC"]

    D --> H["DataStream::assumeData (Zero Blocks)"]
    C --> I["GenericParser::readStructure"]
    B --> J["StructSthInHierarchy Series"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 3: Code Entity Space — Auxiliary & Hierarchy Stream Dispatch Architecture*

Sources: `[src/Streams/StreamHSObjects.cpp:10-23](), [src/Streams/StreamAdminData.hpp:15-36](), [src/Streams/StreamNetBundleMapData.hpp:14-35]()`

---

# Page: Data Model: Structures, Primitives & Enums

# Data Model: Structures, Primitives & Enums

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Primitives/PrimBezier.hpp](src/Primitives/PrimBezier.hpp)
- [src/Primitives/PrimPolygon.hpp](src/Primitives/PrimPolygon.hpp)
- [src/Primitives/PrimPolyline.hpp](src/Primitives/PrimPolyline.hpp)
- [src/Primitives/PrimRect.hpp](src/Primitives/PrimRect.hpp)
- [src/Structures/StructERCSymbol.hpp](src/Structures/StructERCSymbol.hpp)
- [src/Structures/StructGlobalSymbol.hpp](src/Structures/StructGlobalSymbol.hpp)
- [src/Structures/StructOffPageSymbol.hpp](src/Structures/StructOffPageSymbol.hpp)
- [src/Structures/StructPinShapeSymbol.hpp](src/Structures/StructPinShapeSymbol.hpp)
- [src/Structures/StructSthInPages0.hpp](src/Structures/StructSthInPages0.hpp)
- [src/Structures/StructTitleBlockSymbol.hpp](src/Structures/StructTitleBlockSymbol.hpp)

</details>



The domain object model of OpenOrCadParser defines the C++ data structures used to represent parsed OrCAD schematic, design, and library contents. The object model is categorized into **101 Structures**, **23 Primitives**, and **13 Enums**. These components are parsed from binary streams and instantiated via record factories before being traversed by exporters or analysis utilities.

---

## 4.1 Geometric Primitives

Geometric primitives serve as the foundational drawing elements for symbols, shapes, and graphical annotations within schematic pages and library parts. All graphical primitives inherit from the base class `PrimBase` and support standard attributes such as line styles, line widths, fill styles, and coordinate point vectors (`Point`).

Concrete primitives include lines, rectangles [src/Primitives/PrimRect.hpp:22-50](), ellipses, arcs, bezier curves [src/Primitives/PrimBezier.hpp:21-44](), polygons [src/Primitives/PrimPolygon.hpp:22-47](), polylines [src/Primitives/PrimPolyline.hpp:20-43](), bitmaps, comment text, and symbol vectors.

For details, see [Geometric Primitives](#4.1).

### Diagram: Primitive Class Hierarchy

```mermaid
classDiagram
    direction TB
    class PrimBase["PrimBase"] {
        +StreamContext& mCtx
        +read(FileFormatVersion aVersion)
        +getObjectType() Primitive
    }
    class PrimRect["PrimRect"] {
        +int32_t x1
        +int32_t y1
        +int32_t x2
        +int32_t y2
        +getLineStyle() LineStyle
        +getLineWidth() LineWidth
    }
    class PrimPolygon["PrimPolygon"] {
        +FillStyle fillStyle
        +HatchStyle hatchStyle
        +vector<Point> points
    }
    class PrimPolyline["PrimPolyline"] {
        +vector<Point> points
    }
    class PrimBezier["PrimBezier"] {
        +vector<Point> points
    }

    PrimBase <|-- PrimRect
    PrimBase <|-- PrimPolygon
    PrimBase <|-- PrimPolyline
    PrimBase <|-- PrimBezier
```
Sources: `src/Primitives/PrimRect.hpp`, `src/Primitives/PrimPolygon.hpp`, `src/Primitives/PrimPolyline.hpp`, `src/Primitives/PrimBezier.hpp`

---

## 4.2 Symbols, Pins & Library Parts

Symbols and library parts define reusable component templates, pin mappings, and graphical definitions stored in design databases and component libraries (OLB). The symbol family includes specialized variants for electrical rule checking (`StructERCSymbol`) [src/Structures/StructERCSymbol.hpp:17-41](), global connectors (`StructGlobalSymbol`) [src/Structures/StructGlobalSymbol.hpp:20-42](), off-page connectors (`StructOffPageSymbol`) [src/Structures/StructOffPageSymbol.hpp:21-43](), pin shapes (`StructPinShapeSymbol`) [src/Structures/StructPinShapeSymbol.hpp:20-42](), and title blocks (`StructTitleBlockSymbol`) [src/Structures/StructTitleBlockSymbol.hpp:20-42](). These classes inherit from `StructSymbol`, which manages bounding boxes (`StructSymbolBBox`), display properties (`StructSymbolDisplayProp`), and vector pins (`SymbolPin`).

For details, see [Symbols, Pins & Library Parts](#4.2).

### Diagram: Symbol Entity Architecture

```mermaid
classDiagram
    direction TB
    class StructSymbol["StructSymbol"] {
        +string name
        +string sourceLibrary
        +Color color
    }
    class StructERCSymbol["StructERCSymbol"] {
        +StructSymbolBBox symbolBBox
    }
    class StructGlobalSymbol["StructGlobalSymbol"] {
        +vector<unique_ptr<StructSymbolPin>> symbolPins
        +vector<unique_ptr<StructSymbolDisplayProp>> symbolDisplayProps
    }
    class StructOffPageSymbol["StructOffPageSymbol"] {
        +vector<unique_ptr<StructSymbolPin>> symbolPins
    }
    class StructPinShapeSymbol["StructPinShapeSymbol"] {
        +vector<unique_ptr<StructSymbolPin>> symbolPins
    }
    class StructTitleBlockSymbol["StructTitleBlockSymbol"] {
        +vector<unique_ptr<StructSymbolPin>> symbolPins
        +vector<unique_ptr<StructSymbolDisplayProp>> symbolDisplayProps
    }

    StructSymbol <|-- StructERCSymbol
    StructSymbol <|-- StructGlobalSymbol
    StructSymbol <|-- StructOffPageSymbol
    StructSymbol <|-- StructPinShapeSymbol
    StructSymbol <|-- StructTitleBlockSymbol
```
Sources: `src/Structures/StructERCSymbol.hpp`, `src/Structures/StructGlobalSymbol.hpp`, `src/Structures/StructOffPageSymbol.hpp`, `src/Structures/StructPinShapeSymbol.hpp`, `src/Structures/StructTitleBlockSymbol.hpp`

---

## 4.3 Page Objects: Wires, Ports, Instances & Graphics

Schematic page contents consist of electrical connectivity elements and instantiated graphical components. This group covers wires (`Wire`, `WireScalar`, `WireBus`), bus entries, ports, global net markers, off-page connectors, electrical rule check objects (`ERCObject`), placed hierarchical or flat component instances (`PlacedInstance`), title blocks, and graphical annotation instances (`GraphicInst`, `GraphicXxxInst`).

For details, see [Page Objects: Wires, Ports, Instances & Graphics](#4.3).

Sources: `src/Structures/StructSthInPages0.hpp`

---

## 4.4 Hierarchy & Misc Structures

Hierarchical schematic navigation and auxiliary database records are handled by structural block definitions such as `StructSthInHierarchy1`, `StructSthInHierarchy2`, `StructSthInHierarchy3`, and `SomeHierarchyBase`. This category also encompasses database ID mappings (`NetDbIdMapping`), undocumented format structures (`T0x10`, `T0x34`, `T0x35`, `T0x45`, `T0x5b`), general property bags (`GeneralProperties`), and symbol display property records (`StructSymbolDisplayProp`).

For details, see [Hierarchy & Misc Structures](#4.4).

Sources: `src/Structures/StructSthInPages0.hpp`

---

## 4.5 Enums and Win32 Types

The parser utilizes strongly-typed enums for properties such as component types, colors (`Color`) [src/Structures/StructSthInPages0.hpp:14](), fill styles, hatch styles, line styles, line widths, port types, and rotations. Conversions and string mappings are aided by `magic_enum`. Additionally, Win32 compatibility structures such as `LOGFONTA` are used for font metric deserialization.

For details, see [Enums and Win32 Types](#4.5).

Sources: `src/Structures/StructSthInPages0.hpp`

---

# Page: Geometric Primitives

# 4.1 Geometric Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Primitives/Point.cpp](src/Primitives/Point.cpp)
- [src/Primitives/Point.hpp](src/Primitives/Point.hpp)
- [src/Primitives/PrimBezier.cpp](src/Primitives/PrimBezier.cpp)
- [src/Primitives/PrimBezier.hpp](src/Primitives/PrimBezier.hpp)
- [src/Primitives/PrimBitmap.cpp](src/Primitives/PrimBitmap.cpp)
- [src/Primitives/PrimBitmap.hpp](src/Primitives/PrimBitmap.hpp)
- [src/Primitives/PrimCommentText.hpp](src/Primitives/PrimCommentText.hpp)
- [src/Primitives/PrimEllipse.cpp](src/Primitives/PrimEllipse.cpp)
- [src/Primitives/PrimEllipse.hpp](src/Primitives/PrimEllipse.hpp)
- [src/Primitives/PrimLine.cpp](src/Primitives/PrimLine.cpp)
- [src/Primitives/PrimLine.hpp](src/Primitives/PrimLine.hpp)
- [src/Primitives/PrimPolygon.cpp](src/Primitives/PrimPolygon.cpp)
- [src/Primitives/PrimPolygon.hpp](src/Primitives/PrimPolygon.hpp)
- [src/Primitives/PrimPolyline.cpp](src/Primitives/PrimPolyline.cpp)
- [src/Primitives/PrimPolyline.hpp](src/Primitives/PrimPolyline.hpp)
- [src/Primitives/PrimRect.cpp](src/Primitives/PrimRect.cpp)
- [src/Primitives/PrimRect.hpp](src/Primitives/PrimRect.hpp)
- [src/Primitives/PrimSymbolVector.hpp](src/Primitives/PrimSymbolVector.hpp)

</details>



## Purpose and Scope

This page documents the geometric primitives subsystem in `OpenOrCadParser` (`src/Primitives/`), which models graphical drawing elements found within OrCAD design and library files (such as rectangles, lines, ellipses, polygons, polylines, beziers, bitmaps, and comment text). These primitives inherit from `PrimBase` and are parsed from binary streams using stream contexts (`StreamContext`), format version checks (`FileFormatVersion`), and generic preamble parsing (`GenericParser`).

Sources: [src/Primitives/PrimBase.hpp](), [src/General.hpp]()

---

## 1. Base Class and Point Infrastructure (`PrimBase` & `Point`)

All drawing primitives inherit from `PrimBase`, which provides common context via `StreamContext&` containing the active data stream (`mDs`) and logging infrastructure (`mLogger`). 

Coordinate management across multi-point primitives (`PrimPolyline`, `PrimPolygon`, `PrimBezier`) relies on the `Point` class, which extracts 2D coordinate pairs from the byte stream.

```mermaid
classDiagram
    direction TB
    class PrimBase {
        <<abstract>>
        #StreamContext& mCtx
        +read(FileFormatVersion aVersion)*
        +getObjectType()* Primitive
    }
    class Point {
        +StreamContext& mCtx
        +int32_t x
        +int32_t y
        +read()
    }
    class PrimLine {
        +int32_t x1, y1, x2, y2
        +read()
    }
    class PrimRect {
        +int32_t x1, y1, x2, y2
        +FillStyle fillStyle
        +HatchStyle hatchStyle
        +read()
    }
    PrimBase <|-- PrimLine
    PrimBase <|-- PrimRect
    Point --> PrimPolyline : "contains"
```
*Figure 4.1.1: Primitives inheritance and Point structure relationship.*

Sources: [src/Primitives/PrimBase.hpp](), [src/Primitives/Point.hpp]()

---

## 2. Rectangles, Ellipses, and Lines

Basic geometric shapes are defined by bounding coordinates or explicit endpoints, paired with line styles, line widths, and optional fill/hatch configurations depending on the file format version (`FileFormatVersion`).

* **`PrimRect`**: Defined by `x1`, `y1`, `x2`, `y2`, line attributes, and fill/hatch parameters. Expected structure size varies across format versions A, B, and C [src/src/Primitives/PrimRect.cpp:16-34](). It validates byte lengths using `FileFormatChanged` exceptions [src/Primitives/PrimRect.cpp:36-58]().
* **`PrimEllipse`**: Similar to rectangles, bounded by `x1`, `y1`, `x2`, `y2`, with version-dependent byte structures (24 bytes for version A, 32 bytes for B, 40 bytes for C) [src/Primitives/PrimEllipse.cpp:13-37]().
* **`PrimLine`**: Represents straight segments with start and end points along with line style and line width properties.

Sources: [src/Primitives/PrimRect.cpp:1-91](), [src/Primitives/PrimEllipse.cpp:1-99]()

---

## 3. Multi-Point Primitives: Polyline, Polygon, and Bezier

Complex vector graphics are represented by ordered collections of `Point` objects preceded by point counts and style descriptors.

```mermaid
sequenceDiagram
    participant DS as DataStream
    participant Poly as PrimPolygon
    participant Parser as GenericParser

    Poly->>Parser: predictVersion() [if Unknown]
    Poly->>DS: readUint32() [byteLength]
    Poly->>DS: assumeData({0,0,0,0})
    Poly->>DS: read LineStyle & LineWidth [Version >= B]
    Poly->>DS: read FillStyle & HatchStyle [Version >= C]
    Poly->>DS: readUint16() [pointCount]
    loop pointCount times
        Poly->>Point: read()
    end
    Poly->>Parser: readPreamble()
```
*Figure 4.1.2: Parsing flow for `PrimPolygon` illustrating version-gated attribute reading.*

* **`PrimPolyline`**: Requires a minimum of 2 points [src/src/Primitives/PrimPolyline.cpp:58-62](). Expected byte lengths are calculated dynamically via `getExpectedStructSize(FileFormatVersion aVersion, size_t aPointCount)` [src/Primitives/PrimPolyline.cpp:13-27]().
* **`PrimPolygon`**: Requires styling (`FillStyle`, `HatchStyle`) for versions C and above [src/Primitives/PrimPolygon.cpp:60-64](), with default fallback values for older formats [src/Primitives/PrimPolygon.cpp:65-70]().
* **`PrimBezier`**: Enforces strict mathematical validation on point counts [src/Primitives/PrimBezier.cpp:60-96](). Since Bezier segments overlap at endpoints, the number of points ($n_p$) must satisfy the relation $3 \cdot n_b + 1 = n_p$, where $n_b$ is the number of segments [src/Primitives/PrimBezier.cpp:75-79]().

Sources: [src/Primitives/PrimPolyline.cpp:1-92](), [src/Primitives/PrimPolygon.cpp:1-111](), [src/Primitives/PrimBezier.cpp:1-127]()

---

## 4. Special Primitives: Bitmap, Comment Text, and Symbol Vector

Specialized primitives handle embedded images, text annotations, and macro symbol vectors.

* **`PrimBitmap`**: Extracts embedded raster image payloads into `rawImgData` [src/Primitives/PrimBitmap.cpp:57-67](). It automatically reconstructs BMP file headers via `writeBmpFile()` or detects alternative image formats (JPEG, PNG) via magic byte inspection in `writeDifferentImageFile()` [src/Primitives/PrimBitmap.cpp:95-214](). Extracted images are written to the output directory path `mCtx.mExtractedCfbfPath` [src/Primitives/PrimBitmap.cpp:69-76]().
* **`PrimCommentText`**: Encapsulates text label strings (`name`) positioned at `locX`, `locY` within bounding coordinates `x1`, `y1`, `x2`, `y2`, referencing a font entry via `textFontIdx` which maps to Win32 `LOGFONTA` structures [src/Primitives/PrimCommentText.hpp:1-100]().

Sources: [src/Primitives/PrimBitmap.cpp:1-214](), [src/Primitives/PrimBitmap.hpp:1-106](), [src/Primitives/PrimCommentText.hpp:1-100]()

---

## 5. Primitive Dispatch and Object Type Identification

Every primitive implements `getObjectType()` returning a member of the `Primitive` enum, enabling visitors and stream handlers to discriminate concrete types during traversal.

Sources: [src/Primitives/PrimBitmap.hpp:44-47](), [src/Primitives/PrimPolyline.hpp:40-43]()

---

# Page: Symbols, Pins & Library Parts

# Symbols, Pins & Library Parts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PinShape.hpp](src/PinShape.hpp)
- [src/Primitives/PrimArc.cpp](src/Primitives/PrimArc.cpp)
- [src/Primitives/PrimArc.hpp](src/Primitives/PrimArc.hpp)
- [src/Streams/StreamSymbol.hpp](src/Streams/StreamSymbol.hpp)
- [src/Structures/StructERCSymbol.cpp](src/Structures/StructERCSymbol.cpp)
- [src/Structures/StructERCSymbol.hpp](src/Structures/StructERCSymbol.hpp)
- [src/Structures/StructGlobalSymbol.cpp](src/Structures/StructGlobalSymbol.cpp)
- [src/Structures/StructGlobalSymbol.hpp](src/Structures/StructGlobalSymbol.hpp)
- [src/Structures/StructLibraryPart.cpp](src/Structures/StructLibraryPart.cpp)
- [src/Structures/StructOffPageSymbol.cpp](src/Structures/StructOffPageSymbol.cpp)
- [src/Structures/StructOffPageSymbol.hpp](src/Structures/StructOffPageSymbol.hpp)
- [src/Structures/StructPackage.cpp](src/Structures/StructPackage.cpp)
- [src/Structures/StructPartCell.cpp](src/Structures/StructPartCell.cpp)
- [src/Structures/StructPinShapeSymbol.cpp](src/Structures/StructPinShapeSymbol.cpp)
- [src/Structures/StructPinShapeSymbol.hpp](src/Structures/StructPinShapeSymbol.hpp)
- [src/Structures/StructSthInPages0.cpp](src/Structures/StructSthInPages0.cpp)
- [src/Structures/StructSthInPages0.hpp](src/Structures/StructSthInPages0.hpp)
- [src/Structures/StructSymbol.hpp](src/Structures/StructSymbol.hpp)
- [src/Structures/StructSymbolPin.cpp](src/Structures/StructSymbolPin.cpp)
- [src/Structures/StructSymbolPin.hpp](src/Structures/StructSymbolPin.hpp)
- [src/Structures/StructSymbolPinBus.cpp](src/Structures/StructSymbolPinBus.cpp)
- [src/Structures/StructSymbolPinBus.hpp](src/Structures/StructSymbolPinBus.hpp)
- [src/Structures/StructSymbolPinScalar.cpp](src/Structures/StructSymbolPinScalar.cpp)
- [src/Structures/StructSymbolPinScalar.hpp](src/Structures/StructSymbolPinScalar.hpp)
- [src/Structures/StructTitleBlockSymbol.cpp](src/Structures/StructTitleBlockSymbol.cpp)
- [src/Structures/StructTitleBlockSymbol.hpp](src/Structures/StructTitleBlockSymbol.hpp)

</details>



## Purpose and Scope
This page details the implementation of schematic and library symbols, pin primitives, pin shapes, library parts, packages, part cells, devices, and aliases within OpenOrCadParser. These domain structures model the graphical and logical components of OrCAD DSN and OLB files, converting binary stream records into object hierarchies that support downstream visitors and exporters.

---

## 1. Base Symbols & Bounding Boxes

The foundation for symbol parsing is anchored by `StructSthInPages0`, which functions as a common container for symbol-like records [src/Structures/StructSthInPages0.cpp:14-123] and inherits from `Record` [src/Structures/StructSthInPages0.hpp:22-22]. It parses a symbol's name, source library reference, color attributes, and a collection of drawing primitives [src/Structures/StructSthInPages0.cpp:45-93].

```mermaid
graph TD
    Record["Record"] --> StructSthInPages0["StructSthInPages0"]
    StructSthInPages0 --> StructSymbol["StructSymbol"]
    StructSymbol --> StructERCSymbol["StructERCSymbol"]
    StructSymbol --> StructGlobalSymbol["StructGlobalSymbol"]
    StructSymbol --> StructOffPageSymbol["StructOffPageSymbol"]
    StructSymbol --> StructPinShapeSymbol["StructPinShapeSymbol"]
    StructSymbol --> StructTitleBlockSymbol["StructTitleBlockSymbol"]
    
    subclassLibrary["Library & Parts"]
    Record --> StructLibraryPart["StructLibraryPart"]
    Record --> StructPackage["StructPackage"]
    Record --> StructPartCell["StructPartCell"]
    Record --> StructDevice["StructDevice"]
    Record --> StructAlias["StructAlias"]
```
*Sources: [src/Structures/StructSthInPages0.hpp:22-58]*, [src/Structures/StructERCSymbol.hpp:17-41], [src/Structures/StructTitleBlockSymbol.hpp:20-46]*

`StructSymbol` serves as the abstract base class for specific symbol categories found on schematic pages, encapsulating common properties like bounding boxes and pin lists.

Sources: [src/Structures/StructSthInPages0.hpp:22-58], [src/Structures/StructSthInPages0.cpp:15-123]

---

## 2. Specialized Symbol Subclasses

OrCAD defines several specialized symbol types that inherit from base symbol structures, distinguished by their CFBF prefixes and associated auxiliary data:

* **`StructERCSymbol`**: Represents Electrical Rule Check (ERC) markers on a schematic page. It incorporates a `StructSymbolBBox` and parses additional raw stream data [src/Structures/StructERCSymbol.cpp:14-50].
* **`StructGlobalSymbol`**: Models global power and signal symbols, containing a collection of `StructSymbolPin` elements and display properties [src/Structures/StructGlobalSymbol.cpp:12-53].
* **`StructOffPageSymbol`**: Represents off-page connectors linking nets across different schematic pages, parsing attached pins and display properties [src/Structures/StructOffPageSymbol.cpp:12-53].
* **`StructPinShapeSymbol`**: Handles specialized pin shape symbols [src/Structures/StructPinShapeSymbol.cpp:13-54].
* **`StructTitleBlockSymbol`**: Models the title block frame on schematic sheets, reading internal symbol pins and display properties [src/Structures/StructTitleBlockSymbol.cpp:12-59].

Sources: [src/Structures/StructERCSymbol.cpp:14-50], [src/Structures/StructGlobalSymbol.cpp:12-53], [src/Structures/StructOffPageSymbol.cpp:12-53], [src/Structures/StructPinShapeSymbol.cpp:13-54], [src/Structures/StructTitleBlockSymbol.cpp:12-59]

---

## 3. Pins and Shapes (`StructSymbolPin`, `PinShape`)

Pins define electrical connection points on symbols and library parts. They are parsed via `StructSymbolPin`, which handles both scalar and bus pin variants based on record prefixes [src/Structures/StructSymbolPin.cpp:17-62].

```mermaid
graph TD
    Parser["GenericParser::readStructure"] --> ReadPin["StructSymbolPin::read"]
    ReadPin --> CheckPrefix["parser.auto_read_prefixes"]
    CheckPrefix --> ReadName["ds.readStringLenZeroTerm"]
    ReadName --> ReadCoords["ds.readInt32 (startX, startY, hotptX, hotptY)"]
    ReadCoords --> ReadShape["ToPinShape (16-bit bitmask)"]
    ReadShape --> ReadPort["ToPortType"]
    ReadPort --> ReadProps["StructSymbolDisplayProp parsing loop"]
```
*Sources: [src/Structures/StructSymbolPin.cpp:17-62]*, [src/PinShape.hpp:122-165]*

### Pin Properties & `PinShape`
The `PinShape` struct decodes a 16-bit integer bitmask into boolean flags governing graphical attributes such as clock indicators, dots, orientation, net styles, no-connect flags, and global attributes [src/PinShape.hpp:19-31]. `ToShapeType()` maps these boolean flags to high-level `ShapeType` enumerations (`Clock`, `Dot`, `Line`, `Short`, etc.) [src/PinShape.hpp:71-119].

`StructSymbolPin::getPinLength()` computes the geometric length of a pin using its start and hotspot coordinates, adjusting for shape modifiers [src/Structures/StructSymbolPin.cpp:64-82].

Sources: [src/Structures/StructSymbolPin.cpp:17-82], [src/PinShape.hpp:19-195]

---

## 4. Library Parts, Packages, PartCells, Devices & Aliases

Library definitions in OLB files or internal DSN caches contain complex part hierarchies.

* **`StructLibraryPart`**: Represents a master library component. It reads an absolute source library path, a list of primitive drawing elements (`primitives`), symbol pins (`StructSymbolPin`), display properties, and general properties [src/Structures/StructLibraryPart.cpp:16-152]. It includes robust error recovery logic to discard unknown or trailing bytes between primitives [src/Structures/StructLibraryPart.cpp:66-91].
* **`StructPackage`, `StructPartCell`, `StructDevice`, `StructAlias`**: Model multi-part packages, part cells, physical devices, and component aliases within library streams.

Sources: [src/Structures/StructLibraryPart.cpp:16-152]

---

# Page: Page Objects: Wires, Ports, Instances & Graphics

# Page Objects: Wires, Ports, Instances & Graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RecordFactory.cpp](src/RecordFactory.cpp)
- [src/Streams/StreamSymbol.cpp](src/Streams/StreamSymbol.cpp)
- [src/Structures/StructAlias.cpp](src/Structures/StructAlias.cpp)
- [src/Structures/StructBookMarkSymbolInst.hpp](src/Structures/StructBookMarkSymbolInst.hpp)
- [src/Structures/StructBusEntry.cpp](src/Structures/StructBusEntry.cpp)
- [src/Structures/StructGlobal.cpp](src/Structures/StructGlobal.cpp)
- [src/Structures/StructGlobal.hpp](src/Structures/StructGlobal.hpp)
- [src/Structures/StructGraphicArcInst.hpp](src/Structures/StructGraphicArcInst.hpp)
- [src/Structures/StructGraphicBezierInst.hpp](src/Structures/StructGraphicBezierInst.hpp)
- [src/Structures/StructGraphicBitMapInst.hpp](src/Structures/StructGraphicBitMapInst.hpp)
- [src/Structures/StructGraphicBoxInst.cpp](src/Structures/StructGraphicBoxInst.cpp)
- [src/Structures/StructGraphicBoxInst.hpp](src/Structures/StructGraphicBoxInst.hpp)
- [src/Structures/StructGraphicCommentTextInst.cpp](src/Structures/StructGraphicCommentTextInst.cpp)
- [src/Structures/StructGraphicCommentTextInst.hpp](src/Structures/StructGraphicCommentTextInst.hpp)
- [src/Structures/StructGraphicEllipseInst.hpp](src/Structures/StructGraphicEllipseInst.hpp)
- [src/Structures/StructGraphicInst.cpp](src/Structures/StructGraphicInst.cpp)
- [src/Structures/StructGraphicInst.hpp](src/Structures/StructGraphicInst.hpp)
- [src/Structures/StructGraphicLineInst.cpp](src/Structures/StructGraphicLineInst.cpp)
- [src/Structures/StructGraphicLineInst.hpp](src/Structures/StructGraphicLineInst.hpp)
- [src/Structures/StructPlacedInstance.cpp](src/Structures/StructPlacedInstance.cpp)
- [src/Structures/StructPlacedInstance.hpp](src/Structures/StructPlacedInstance.hpp)
- [src/Structures/StructPort.cpp](src/Structures/StructPort.cpp)
- [src/Structures/StructPort.hpp](src/Structures/StructPort.hpp)
- [src/Structures/StructT0x10.cpp](src/Structures/StructT0x10.cpp)
- [src/Structures/StructT0x10.hpp](src/Structures/StructT0x10.hpp)
- [src/Structures/StructTitleBlock.cpp](src/Structures/StructTitleBlock.cpp)
- [src/Structures/StructTitleBlock.hpp](src/Structures/StructTitleBlock.hpp)
- [src/Structures/StructWire.cpp](src/Structures/StructWire.cpp)
- [src/Structures/StructWire.hpp](src/Structures/StructWire.hpp)
- [src/Structures/StructWireBus.cpp](src/Structures/StructWireBus.cpp)
- [src/Structures/StructWireBus.hpp](src/Structures/StructWireBus.hpp)
- [src/Structures/StructWireScalar.hpp](src/Structures/StructWireScalar.hpp)

</details>



### Purpose and Scope

This page documents the domain object structures in OpenOrCadParser responsible for representing schematic page elements. These include electrical connectivity objects (`WireScalar`, `WireBus`, `BusEntry`, `Port`, `Global`, `OffPageConnector`, `ERCObject`), graphical drawing primitives wrapped as instances (`GraphicXxxInst` family, `GraphicInst`), design instances (`PlacedInstance`), and annotations (`TitleBlock`). These records are instantiated via `RecordFactory::build` when parsing schematic page streams and follow standard parsing patterns utilizing `GenericParser` and `FutureDataLst`.

Sources: `[src/RecordFactory.cpp:67-170](), [src/Structures/StructGraphicBoxInst.cpp:1-30]()`

---

### Connectivity Objects: Wires, Bus Entries, Ports & Connectors

Schematic pages rely on specialized structures to represent electrical connections. Wires are split into scalar and bus variants, while multi-wire bundles connect through bus entries and cross-page/hierarchy boundaries via ports, globals, and off-page connectors.

*   **`StructWireScalar` & `StructWireBus`**: Represent individual net connections and bus lines respectively. They are instantiated by `RecordFactory` (`[src/RecordFactory.cpp:67-68]()`).
*   **`StructBusEntry`**: Handles taps connecting scalar wires to a bus (`[src/RecordFactory.cpp:80-82]()`).
*   **`StructPort`**: Represents sheet-to-sheet or hierarchical ports. As implemented in `[src/Structures/StructPort.cpp:13-33]()`, `StructPort` inherits from `StructGraphicInst`, reads its prefixes and graphic properties, and consumes padding via `ds.printUnknownData`.
*   **`StructGlobal`**: Represents global power/ground symbols (`[src/Structures/StructGlobal.cpp:13-30]()`), also inheriting from `StructGraphicInst`.
*   **`StructOffPageConnector`**: Handles off-page net continuation markers (`[src/RecordFactory.cpp:134-136]`).
*   **`StructERCObject`**: Represents Electrical Rule Check markers placed on the schematic (`[src/RecordFactory.cpp:86-88]()`).

```mermaid
graph TD
    RF["RecordFactory::build"] --> WS["StructWireScalar\n[src/RecordFactory.cpp:68]"]
    RF --> WB["StructWireBus\n[src/RecordFactory.cpp:67]"]
    RF --> BE["StructBusEntry\n[src/RecordFactory.cpp:80]"]
    RF --> PO["StructPort\n[src/Structures/StructPort.cpp:13]"]
    RF --> GL["StructGlobal\n[src/Structures/StructGlobal.cpp:13]"]
    RF --> OPC["StructOffPageConnector\n[src/RecordFactory.cpp:134]"]
    RF --> ERC["StructERCObject\n[src/RecordFactory.cpp:86]"]
    
    PO --> SGI["StructGraphicInst"]
    GL --> SGI
```
Sources: `[src/RecordFactory.cpp:67-136](), [src/Structures/StructPort.cpp:13-33](), [src/Structures/StructGlobal.cpp:13-30]()`

---

### Graphical Instances Family (`GraphicInst` & `GraphicXxxInst`)

OrCAD schematic pages support embedded graphical shapes (lines, boxes, ellipses, arcs, polygons, etc.) that provide visual layout context. In the parser architecture, these are represented by a base class `StructGraphicInst` and a concrete family of subclasses.

Each shape in this family follows an identical parsing pattern:
1. Initialize a `FutureDataLst` local context.
2. Call `parser.auto_read_prefixes(...)` matching the specific `Structure` enum.
3. Delegate core graphic property reading to `StructGraphicInst::read(localFutureLst)`.
4. Sanitize checkpoints using `localFutureLst.sanitizeCheckpoints()`.

| Structure Class | Enum Type | Implementation File |
| :--- | :--- | :--- |
| `StructGraphicArcInst` | `Structure::GraphicArcInst` | `[src/RecordFactory.cpp:98]()` |
| `StructGraphicBezierInst` | `Structure::GraphicBezierInst` | `[src/RecordFactory.cpp:101]()` |
| `StructGraphicBitMapInst` | `Structure::GraphicBitMapInst` | `[src/RecordFactory.cpp:104]()` |
| `StructGraphicBoxInst` | `Structure::GraphicBoxInst` | `[src/Structures/StructGraphicBoxInst.cpp:13]()` |
| `StructGraphicCommentTextInst` | `Structure::GraphicCommentTextInst` | `[src/Structures/StructGraphicCommentTextInst.cpp:12]()` |
| `StructGraphicEllipseInst` | `Structure::GraphicEllipseInst` | `[src/RecordFactory.cpp:113]()` |
| `StructGraphicLineInst` | `Structure::GraphicLineInst` | `[src/Structures/StructGraphicLineInst.cpp:12]()` |
| `StructGraphicOleEmbedInst` | `Structure::GraphicOleEmbedInst` | `[src/RecordFactory.cpp:119]()` |
| `StructGraphicPolygonInst` | `Structure::GraphicPolygonInst` | `[src/RecordFactory.cpp:122]()` |
| `StructGraphicPolylineInst` | `Structure::GraphicPolylineInst` | `[src/RecordFactory.cpp:125]()` |

Sources: `[src/RecordFactory.cpp:98-127](), [src/Structures/StructGraphicBoxInst.cpp:13-30](), [src/Structures/StructGraphicLineInst.cpp:12-29](), [src/Structures/StructGraphicCommentTextInst.cpp:12-29]()`

---

### Instances, Title Blocks & Auxiliary Page Objects

Beyond basic geometry and connectivity, schematic pages contain placed component instances and sheet metadata metadata blocks.

*   **`StructPlacedInstance`**: Represents an instantiated component instance placed on a schematic page (`[src/RecordFactory.cpp:149-151]()`). It links schematic occurrences to library parts.
*   **`StructTitleBlock`**: Represents the sheet title block frame and text fields (`[src/Structures/StructTitleBlock.cpp:12-30]()`). It inherits from `StructGraphicInst` and reads additional trailing block data via `ds.printUnknownData(12, ...)`.
*   **`StructBookMarkSymbolInst`**: Represents bookmark annotations (`[src/RecordFactory.cpp:77-79]()`).

```mermaid
sequenceDiagram
    participant DS as DataStream
    participant GP as GenericParser
    participant TB as StructTitleBlock
    participant FDL as FutureDataLst

    TB->>GP: auto_read_prefixes(Structure::TitleBlock, localFutureLst)
    GP->>DS: Read record headers & prefixes
    TB->>StructGraphicInst: read(localFutureLst)
    StructGraphicInst->>FDL: Track checkpoints
    TB->>DS: printUnknownData(12, ...)
    TB->>FDL: sanitizeCheckpoints()
```
Sources: `[src/RecordFactory.cpp:77-151](), [src/Structures/StructTitleBlock.cpp:12-30]()`

---

# Page: Hierarchy & Misc Structures

# Hierarchy & Misc Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Primitives/PrimCommentText.cpp](src/Primitives/PrimCommentText.cpp)
- [src/Structures/StructAlias.hpp](src/Structures/StructAlias.hpp)
- [src/Structures/StructGeneralProperties.hpp](src/Structures/StructGeneralProperties.hpp)
- [src/Structures/StructNetDbIdMapping.cpp](src/Structures/StructNetDbIdMapping.cpp)
- [src/Structures/StructNetDbIdMapping.hpp](src/Structures/StructNetDbIdMapping.hpp)
- [src/Structures/StructSomeHierarchyBase.hpp](src/Structures/StructSomeHierarchyBase.hpp)
- [src/Structures/StructSthInHierarchy1.cpp](src/Structures/StructSthInHierarchy1.cpp)
- [src/Structures/StructSthInHierarchy1.hpp](src/Structures/StructSthInHierarchy1.hpp)
- [src/Structures/StructSthInHierarchy2.cpp](src/Structures/StructSthInHierarchy2.cpp)
- [src/Structures/StructSthInHierarchy2.hpp](src/Structures/StructSthInHierarchy2.hpp)
- [src/Structures/StructSthInHierarchy3.cpp](src/Structures/StructSthInHierarchy3.cpp)
- [src/Structures/StructSthInHierarchy3.hpp](src/Structures/StructSthInHierarchy3.hpp)
- [src/Structures/StructSymbolDisplayProp.cpp](src/Structures/StructSymbolDisplayProp.cpp)
- [src/Structures/StructT0x34.cpp](src/Structures/StructT0x34.cpp)
- [src/Structures/StructT0x35.cpp](src/Structures/StructT0x35.cpp)
- [src/Structures/StructT0x45.cpp](src/Structures/StructT0x45.cpp)
- [src/Structures/StructT0x45.hpp](src/Structures/StructT0x45.hpp)
- [src/Structures/StructT0x5b.cpp](src/Structures/StructT0x5b.cpp)
- [src/Structures/StructT0x5b.hpp](src/Structures/StructT0x5b.hpp)

</details>



## Purpose & Scope
This section covers the technical implementation of hierarchical structures, database ID mappings, general and symbol display properties, and undocumented hex-prefixed record types (`T0xNN`) within `OpenOrCadParser`. These structures handle design hierarchy traversal metadata, property rendering configurations, and auxiliary binary record formats that do not fit into pure geometric primitives or standard page objects.

Sources:
- `src/Structures/StructSymbolDisplayProp.cpp:1-106`
- `src/Structures/StructSthInHierarchy2.cpp:1-31`

---

## Hierarchy Base & Specific Structures

Hierarchical relationships in OrCAD DSN files are represented via base classes and specific structure implementations that use `GenericParser` and `FutureDataLst` for prefix and preamble management.

* **`StructSomeHierarchyBase`**: Acts as the base class for specific hierarchy node implementations.
* **`StructSthInHierarchy1`**: Implements basic record parsing using `parser.auto_read_prefixes()` and checkpointing (`src/Structures/StructSthInHierarchy1.cpp:19-27`).
* **`StructSthInHierarchy2`**: Inherits from `StructSomeHierarchyBase` (`src/Structures/StructSthInHierarchy2.hpp:17`) and parses hierarchy stream records (`src/Structures/StructSthInHierarchy2.cpp:12-30`).
* **`StructSthInHierarchy3`**: Handles alternate hierarchical link records using `GenericParser` (`src/Structures/StructSthInHierarchy3.cpp:12-30`).

### Diagram: Hierarchy Class Architecture
```mermaid
classDiagram
    direction TB
    class Record {
        <<interface>>
    }
    class StructSomeHierarchyBase {
        +read(FileFormatVersion aVersion)
    }
    class StructSthInHierarchy1 {
        +read(FileFormatVersion aVersion)
        +getObjectType() Structure
    }
    class StructSthInHierarchy2 {
        +read(FileFormatVersion aVersion)
        +getObjectType() Structure
    }
    class StructSthInHierarchy3 {
        +read(FileFormatVersion aVersion)
        +getObjectType() Structure
    }

    Record <|-- StructSthInHierarchy1
    Record <|-- StructSomeHierarchyBase
    Record <|-- StructSthInHierarchy3
    StructSomeHierarchyBase <|-- StructSthInHierarchy2
```
Sources:
- `src/Structures/StructSomeHierarchyBase.hpp`
- `src/Structures/StructSthInHierarchy1.cpp:12-31`
- `src/Structures/StructSthInHierarchy2.hpp:17-38`
- `src/Structures/StructSthInHierarchy2.cpp:12-31`
- `src/Structures/StructSthInHierarchy3.cpp:12-31`

---

## Symbol Display Properties (`StructSymbolDisplayProp`)

`StructSymbolDisplayProp` (`src/Structures/StructSymbolDisplayProp.cpp:14`) parses configuration records that dictate how symbol properties are displayed on schematics or library parts.

### Parsing Flow & Bitfields
1. **Preamble & Prefixes**: Calls `parser.auto_read_prefixes()` and `parser.readPreamble()` (`src/Structures/StructSymbolDisplayProp.cpp:25-27`).
2. **String Index**: Reads a `uint32_t` `nameIdx` pointing to the library's string list `lib->strLst` (`src/Structures/StructSymbolDisplayProp.cpp:31-41`).
3. **Coordinates**: Reads 16-bit signed integers `x` and `y` (`src/Structures/StructSymbolDisplayProp.cpp:48-49`).
4. **RotFontIdBitField**: Unpacks a 16-bit bitfield combining `textFontIdx` (14 bits) and `rotation` (2 bits) (`src/Structures/StructSymbolDisplayProp.cpp:52-64`):
   ```cpp
   struct RotFontIdBitField
   {
       RotFontIdBitField(uint16_t aInit)
       {
           textFontIdx = (aInit & 0x3fff) >> 0U;
           rotation    = (aInit & 0xc000) >> 14U;
       }
       uint16_t textFontIdx : 14;
       uint16_t rotation : 2;
   };
   ```
5. **Color & Visibility**: Reads `propColor` as a `Color` enum, followed by unknown trailing bytes and checkpoint sanitization (`src/Structures/StructSymbolDisplayProp.cpp:87-102`).

### Diagram: Symbol Display Property Data Flow
```mermaid
flowchart TD
    Start["StructSymbolDisplayProp::read"] --> ReadPrefix["parser.auto_read_prefixes"]
    ReadPrefix --> ReadNameIdx["ds.readUint32() -> nameIdx"]
    ReadNameIdx --> CheckLib["Check library strLst"]
    CheckLib --> ReadCoords["ds.readInt16() -> x, y"]
    ReadCoords --> ReadBitfield["ds.readUint16() -> RotFontIdBitField"]
    ReadBitfield --> ExtractFields["Extract textFontIdx & rotation"]
    ExtractFields --> ReadColor["ds.readUint8() -> propColor"]
    ReadColor --> UnknownData["ds.printUnknownData & check"]
    UnknownData --> End["Checkpoint & Sanitize"]
```
Sources:
- `src/Structures/StructSymbolDisplayProp.cpp:14-106`

---

## Undocumented Hex-Prefixed Types (`T0xNN`)

Several structures are named according to hex identifiers (`T0x10`, `T0x34`, `T0x35`, `T0x45`, `T0x5b`) representing internal or evolving binary layout records.

* **`StructT0x34` & `StructT0x35`**: Parse styled graphic record definitions (`src/Structures/StructT0x34.cpp:11-57`, `src/Structures/StructT0x35.cpp:11-66`). They extract an object ID, an unknown string, an unknown integer, and graphical styling properties:
  - `color`: Converted via `ToColor()`
  - `lineStyle`: Converted via `ToLineStyle()`
  - `lineWidth`: Converted via `ToLineWidth()`
* **`StructT0x35` Extension**: Unlike `StructT0x34`, `StructT0x35` reads an additional length-prefixed `len0` 16-bit integer and loops to parse a sequence of unknown 4-byte blocks (`src/Structures/StructT0x35.cpp:54-61`).
* **`StructT0x10`, `StructT0x45`, `StructT0x5b`**: Auxiliary structure definitions inheriting from `Record` or `StructSomeHierarchyBase` (`src/Structures/StructT0x45.hpp:17`) utilized during container stream disassembly.

Sources:
- `src/Structures/StructT0x34.cpp:11-57`
- `src/Structures/StructT0x35.cpp:11-66`
- `src/Structures/StructT0x45.hpp:17-38`

---

## Database ID Mapping & General Properties

* **`StructNetDbIdMapping`**: Handles mapping between internal database net identifiers and schematic net objects across design files.
* **`StructGeneralProperties`**: Manages container-level or block-level property bags associated with design rules and document metadata.

Sources:
- `src/Structures/StructNetDbIdMapping.cpp`
- `src/Structures/StructGeneralProperties.hpp`

---

# Page: Enums and Win32 Types

# Enums and Win32 Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [repos.yaml](repos.yaml)
- [src/Enums/Color.hpp](src/Enums/Color.hpp)
- [src/Enums/ComponentType.hpp](src/Enums/ComponentType.hpp)
- [src/Enums/FillStyle.hpp](src/Enums/FillStyle.hpp)
- [src/Enums/HatchStyle.hpp](src/Enums/HatchStyle.hpp)
- [src/Enums/ImplementationType.hpp](src/Enums/ImplementationType.hpp)
- [src/Enums/LineStyle.hpp](src/Enums/LineStyle.hpp)
- [src/Enums/LineWidth.hpp](src/Enums/LineWidth.hpp)
- [src/Enums/PortType.hpp](src/Enums/PortType.hpp)
- [src/Enums/Rotation.hpp](src/Enums/Rotation.hpp)
- [src/Enums/Structure.hpp](src/Enums/Structure.hpp)
- [src/Primitives/PrimSymbolVector.cpp](src/Primitives/PrimSymbolVector.cpp)
- [src/Streams/StreamHierarchy.cpp](src/Streams/StreamHierarchy.cpp)
- [src/Streams/StreamHierarchy.hpp](src/Streams/StreamHierarchy.hpp)
- [src/Win32/LOGFONTA.hpp](src/Win32/LOGFONTA.hpp)

</details>



## Purpose and Scope
This section details the low-level type system, enumeration classes, Magic Enum conversion utilities, Win32 API structures (`LOGFONTA`), and global helper routines (`General.hpp`) used across OpenOrCadParser (`OOCP`). These types provide standard interpretations for OrCAD's binary records, graphical attributes, styling properties, and font configurations.

---

## 1. Core Enumerations: Structure and ComponentType
OrCAD files encode structure identifiers and component classifications as numeric values in stream records. OpenOrCadParser maps these to typed enums (`Structure` and `ComponentType`) to drive stream dispatching and structure parsing.

### Structure Enum
The `Structure` enum (`[src/Enums/Structure.hpp:15-96]()`) identifies specific binary records encountered in CFBF streams (e.g., schematic pages, parts, pins, wires, and graphical instances).

```cpp
enum class Structure
{
    SthInPages0 = 2,
    DsnStream = 4,
    PartCell = 6,
    SchLib = 9,
    Page = 10,
    PartInstance = 11,
    DrawnInstance = 12,
    PlacedInstance = 13,
    WireScalar = 20,
    WireBus = 21,
    Port = 23,
    LibraryPart = 24,
    SymbolPinScalar = 26,
    SymbolPinBus = 27,
    BusEntry = 29,
    Package = 31,
    Device = 32,
    GlobalSymbol = 33,
    PortSymbol = 34,
    OffPageSymbol = 35,
    Global = 37,
    OffPageConnector = 38,
    SymbolDisplayProp = 39,
    SymbolVector = 48,
    Alias = 49,
    GraphicBoxInst = 55,
    GraphicLineInst = 56,
    GraphicArcInst = 57,
    GraphicEllipseInst = 58,
    GraphicPolygonInst = 59,
    GraphicPolylineInst = 60,
    GraphicCommentTextInst = 61,
    GraphicBitMapInst = 62,
    TitleBlockSymbol = 64,
    TitleBlock = 65,
    ERCObject = 77,
    GraphicBezierInst = 88,
    GraphicOleEmbedInst = 89,
    NetGroup = 103
};
```

### ComponentType Enum
The `ComponentType` enum (`[src/Enums/ComponentType.hpp:17-60]()`) categorizes library and design components. It includes special bounds-handling (`HACKY_VALUE = 100`) to deal with out-of-range integer identifiers found in legacy files.

Sources: `[src/Enums/Structure.hpp:15-96]()`, `[src/Enums/ComponentType.hpp:17-60]()`

---

## 2. Magic Enum Conversion Helpers
To avoid manual switch-case boilerplate, OpenOrCadParser uses the third-party `magic_enum` library combined with inline template helpers. Every enum provides `To<EnumName>`, `to_string`, and stream output operators (`operator<<`).

```mermaid
graph TD
    A["RawUInt8/UInt16"] -->|ToStructure / ToComponentType| B["ToEnum<Enum, T>"]
    B -->|magic_enum::enum_cast| C["Typed Enum Instance"]
    C -->|magic_enum::enum_name| D["to_string()"]
    D -->|ostream insertion| E["Stream Output"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 4.5.1: Enum Conversion and Stringification Data Flow.*

For instance, `ToStructure` and `ToComponentType` wrap raw byte or word reads safely:
```cpp
[[maybe_unused]]
static constexpr Structure ToStructure(uint8_t aVal)
{
    return ToEnum<Structure, decltype(aVal)>(aVal);
}

[[maybe_unused]]
static constexpr ComponentType ToComponentType(uint16_t aVal)
{
    if(aVal > 100U)
    {
        aVal = 100U; // Fallback for out-of-range values
    }
    return ToEnum<ComponentType, decltype(aVal)>(aVal);
}
```
Sources: `[src/Enums/Structure.hpp:98-116]()`, `[src/Enums/ComponentType.hpp:62-86]()`

---

## 3. Graphical, Styling and Geometry Enums
OrCAD primitives and structures utilize dedicated enums for line styling, width, color palettes, and rotations:

*   **Color**: Defines 49 discrete color values mapping to OrCAD UI and palette definitions (`[src/Enums/Color.hpp:15-66]()`).
*   **FillStyle**: Manages solid, transparent, or hatched fills (`[src/Enums/FillStyle.hpp:17-22]()`).
*   **HatchStyle**: Specifies line patterns (horizontal, vertical, diagonal, mesh) when `FillStyle::HatchPattern` is selected (`[src/Enums/HatchStyle.hpp:14-25]()`).
*   **Rotation**: Encodes 90-degree increments (`Deg_0 = 0`, `Deg_90 = 1`, `Deg_180 = 2`, `Deg_270 = 3`) (`[src/Enums/Rotation.hpp:14-20]()`).
*   **LineStyle / LineWidth / PortType**: Control primitive stroke rendering and hierarchical port semantics.

Sources: `[src/Enums/Color.hpp:15-66]`, `[src/Enums/FillStyle.hpp:17-22]`, `[src/Enums/HatchStyle.hpp:14-25]`, `[src/Enums/Rotation.hpp:14-20]()`

---

## 4. Win32 API Interoperability: `LOGFONTA`
OrCAD font structures stored within design files mirror the Win32 GDI `LOGFONTA` logical font structure. OpenOrCadParser implements a C++ representation matching the exact memory layout of the Windows API struct.

```mermaid
graph TD
    subgraph "File Stream Space"
        F1["Raw Binary Stream Bytes"]
    end

    subgraph "Code Entity Space"
        L1["tagLOGFONTA Class"]
        L2["lfHeight / lfWidth"]
        L3["lfFaceName Buffer 32 bytes"]
        L1 --> L2
        L1 --> L3
    end

    F1 -->|mDs.readBytes| L1
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 4.5.2: Bridging Binary Font Data to `tagLOGFONTA`.*

### Implementation Details
The `tagLOGFONTA` class (`[src/Win32/LOGFONTA.hpp:19-128]()`) reads raw byte buffers directly via `std::memcpy` and enforces safety clamps on font weight, precision, and quality:

```cpp
class tagLOGFONTA
{
public:
    void read(StreamContext& aCtx)
    {
        aCtx.mLogger.debug(getOpeningMsg(getMethodName(this, __func__), aCtx.mDs.getCurrentOffset()));
        const auto buffer = aCtx.mDs.readBytes(sizeof(*this));
        std::memcpy(this, buffer.data(), sizeof(*this));

        if(lfQuality > 6U)
        {
            throw std::runtime_error(fmt::format("lfQuality <= 6 must hold but lfQuality = {}", lfQuality));
        }
        aCtx.mLogger.debug(getClosingMsg(getMethodName(this, __func__), aCtx.mDs.getCurrentOffset()));
    }

    int32_t lfHeight;
    int32_t lfWidth;
    int32_t lfEscapement;
    int32_t lfOrientation;
    int32_t lfWeight;
    uint8_t lfItalic;
    uint8_t lfUnderline;
    uint8_t lfStrikeOut;
    uint8_t lfCharSet;
    uint8_t lfOutPrecision;
    uint8_t lfClipPrecision;
    uint8_t lfQuality;
    uint8_t lfPitchAndFamily;
    char    lfFaceName[32];
};

typedef tagLOGFONTA LOGFONTA;
static_assert(sizeof(LOGFONTA) == 60U);
```

Sources: `[src/Win32/LOGFONTA.hpp:19-132]()`

---

## Summary of Code Entities and Files
The following diagram connects natural language domain concepts to their respective source files in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        N1["Structure Enums"]
        N2["Component Types"]
        N3["Font Definitions"]
        N4["Hatch Patterns"]
    end

    subgraph "Code Entity Space"
        C1["OOCP::Structure --- src/Enums/Structure.hpp"]
        C2["OOCP::ComponentType --- src/Enums/ComponentType.hpp"]
        C3["OOCP::LOGFONTA --- src/Win32/LOGFONTA.hpp"]
        C4["OOCP::HatchStyle --- src/Enums/HatchStyle.hpp"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 4.5.3: Mapping Domain Concepts to Code Entities.*

Sources: `[src/Enums/Structure.hpp:1-117]()`, `[src/Enums/ComponentType.hpp:1-87]()`, `[src/Win32/LOGFONTA.hpp:1-133]()`, `[src/Enums/HatchStyle.hpp:1-45]()`

---

# Page: Traversal & Export

# Traversal & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [src/StreamFactory.cpp](src/StreamFactory.cpp)
- [src/VisitorPattern.hpp](src/VisitorPattern.hpp)
- [src/XmlExporter.hpp](src/XmlExporter.hpp)

</details>



## Purpose & Scope
This page provides a high-level overview of the traversal mechanisms and output generation pathways implemented in `OpenOrCadParser`. Once CFBF streams are parsed into the domain object model (consisting of streams, structures, and primitives), visitors traverse these hierarchies to perform serialization or data export. 

For detailed deep-dives, see the child pages:
- [Visitor Pattern](#5.1)
- [XML Exporter](#5.2)

Sources: `[src/VisitorPattern.hpp:1-182]()`, `[src/XmlExporter.hpp:1-335]()`

---

## 5.1 Visitor Pattern
The parser leverages the Visitor design pattern to decouple the object model from operations performed on it. The central interface is `OOCP::Visitor`, which declares pure virtual `visit` overloads for every stream type, data structure, and geometric primitive in the domain model (`[src/VisitorPattern.hpp:85-182]()`). 

Concrete classes implement `OOCP::Visitor` to inspect or export parsed data without modifying the underlying domain classes. Each node in the object hierarchy implements an `accept` method that dispatches the visitor to its children.

```mermaid
classDiagram
    class "OOCP::Visitor" {
        +visit(Library)
        +visit(StreamPage)
        +visit(StructPackage)
        +visit(PrimLine)
    }
    class "OOCP::XmlExporter" {
        +visit(Library)
        +visit(StreamPackage)
        +visit(PrimLine)
    }
    class "OOCP::Visitor" <|-- "OOCP::XmlExporter"
    
    title "Visitor Pattern Architecture"
```
Sources: `[src/VisitorPattern.hpp:85-182]()`, `[src/XmlExporter.hpp:33-43]()`

For full details on interface definitions, `accept` chaining, and participation across all primitives, see [Visitor Pattern](#5.1).

---

## 5.2 XML Exporter
The `XmlExporter` class is a concrete implementation of `OOCP::Visitor` (`[src/XmlExporter.hpp:33-43]`). It uses the `tinyxml2` library (`[lib/CMakeLists.txt:7]`) to build a Document Object Model (DOM) tree representing the parsed OrCAD design or library file, and serializes it to disk (`[src/XmlExporter.hpp:45-54]()`).

```mermaid
graph TD
    A["OOCP::ContainerContext"] --> B["OOCP::StreamFactory"]
    B --> C["Parsed Domain Model"]
    C --> D["OOCP::XmlExporter"]
    D --> E["tinyxml2::XMLDocument"]
    E --> F["XML File Output"]

    title "XML Export Pipeline"
```
Sources: `[lib/CMakeLists.txt:7]`, `[src/XmlExporter.hpp:33-54]`, `[src/StreamFactory.cpp:28-32]`

While the XML exporter serves as a reference implementation for data extraction, attention has shifted toward direct importer directions (such as direct KiCad conversion paths). Note that the XML exporter target is currently commented out in the primary build configuration (`[lib/CMakeLists.txt:94]()`).

For details on exported element shapes, DOM node mapping, and deprecation status relative to KiCad workflows, see [XML Exporter](#5.2).

Sources: `[lib/CMakeLists.txt:94]`, `[src/XmlExporter.hpp:1-335]()`

---

# Page: Visitor Pattern

# Visitor Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [src/CfbfStreamLocation.hpp](src/CfbfStreamLocation.hpp)
- [src/ContainerContext.hpp](src/ContainerContext.hpp)
- [src/ContainerExtractor.cpp](src/ContainerExtractor.cpp)
- [src/Primitives/PrimBase.hpp](src/Primitives/PrimBase.hpp)
- [src/Record.hpp](src/Record.hpp)
- [src/StreamFactory.cpp](src/StreamFactory.cpp)
- [src/Structures/StructDevice.hpp](src/Structures/StructDevice.hpp)
- [src/VisitorPattern.hpp](src/VisitorPattern.hpp)
- [src/XmlExporter.hpp](src/XmlExporter.hpp)

</details>



## Purpose and Scope
The Visitor Pattern implementation in OpenOrCadParser provides a decoupled mechanism to traverse, inspect, and export the hierarchical domain model—comprising CFBF streams, parsed structures, geometric primitives, and library elements. By separating the traversal algorithms and export logic from the core data classes (`Record`, `PrimBase`, `Stream`), the parser can support multiple consumption paths (such as XML serialization via `tinyxml2`) without polluting the domain models with formatting-specific code.

---

## 1. The `OOCP::Visitor` Interface

The central contract for all traversal and export logic is the `OOCP::Visitor` abstract base class defined in `[src/VisitorPattern.hpp:83-154]()`. It declares pure virtual `visit()` overloads for every concrete type in the OpenOrCadParser object model, including:
- High-level containers and metadata (`Library`, `PageSettings`, `Point`)
- Geometric primitives (`PrimArc`, `PrimBezier`, `PrimBitmap`, `PrimCommentText`, `PrimEllipse`, `PrimLine`, `PrimPolygon`, `PrimPolyline`, `PrimRect`, `PrimSymbolVector`)
- Stream objects (`StreamAdminData`, `StreamBOMDataStream`, `StreamCache`, `StreamDirectoryStruct`, `StreamDsnStream`, `StreamDTypeD`, `StreamERC`, `StreamHierarchy`, `StreamHSObjects`, `StreamLibrary`, `StreamNetBundleMapData`, `StreamPackage`, `StreamPage`, `StreamSchematic`, `StreamSymbol`)
- Domain structures (`StructAlias`, `StructDevice`, `StructSymbolPin`, `StructWire`, etc.)

```cpp
namespace OOCP
{
class Visitor
{
public:
    virtual ~Visitor() {}

    virtual void visit(const Library& aObj)                      = 0;
    virtual void visit(const PageSettings& aObj)                 = 0;
    virtual void visit(const Point& aObj)                        = 0;
    virtual void visit(const PrimArc& aObj)                      = 0;
    // ... additional visit overloads for primitives, streams, and structures
};
}
```

Sources: `[src/VisitorPattern.hpp:83-95]()`

---

## 2. Structural Accept Mechanism

To participate in the visitor traversal, domain objects implement a virtual `accept` method. This dispatches control back to the visitor by passing the concrete instance type. For example, structural classes such as `StructDevice` define object type identifiers and accept hooks as demonstrated in `[src/Structures/StructDevice.hpp:37-45]()`:

```cpp
class StructDevice : public Record
{
public:
    // ...
    Structure getObjectType() const override
    {
        return Structure::Device;
    }
};
```

Sources: `[src/Structures/StructDevice.hpp:20-45]()`

---

## 3. Concrete Visitor Implementation: `XmlExporter`

The primary concrete implementation of `OOCP::Visitor` is `OOCP::XmlExporter`, located in `[src/XmlExporter.hpp:33-34]()`. It inherits from `OOCP::Visitor` and overrides relevant `visit()` methods to construct a `tinyxml2` XML Document representation of the parsed OrCAD design or library.

```cpp
namespace OOCP
{
class XmlExporter : public Visitor
{
public:
    XmlExporter(const fs::path& aExportPath)
        : mExportBasePath{aExportPath}, mXml{}, mCurXmlElem{mXml.RootElement()}, mLib{nullptr} {}

    void exportXml();

    virtual void visit(const Library& aObj) override;
    virtual void visit(const PrimArc& aObj) override;
    virtual void visit(const PrimBezier& aObj) override;
    virtual void visit(const PrimEllipse& aObj) override;
    virtual void visit(const PrimLine& aObj) override;
    virtual void visit(const PrimPolygon& aObj) override;
    virtual void visit(const PrimPolyline& aObj) override;
    virtual void visit(const PrimRect& aObj) override;
    virtual void visit(const PrimSymbolVector& aObj) override;
    virtual void visit(const StreamPackage& aObj) override;
    virtual void visit(const StructLibraryPart& aObj) override;
    virtual void visit(const StructPackage& aObj) override;
    // Unused element visits are stubbed out inline
};
}
```

Sources: `[src/XmlExporter.hpp:33-83]()`, `[src/XmlExporter.hpp:128-235]()`

---

## 4. Traversal Architecture & Data Flow

### Diagram: Natural Language Space to Code Entity Space (Visitor Subsystem)
This diagram bridges high-level architectural concepts with actual C++ classes and methods involved in the visitor pipeline.

```mermaid
classDiagram
    direction TB
    class Visitor {
        <<interface>>
        +visit(Library& aObj)
        +visit(PrimArc& aObj)
        +visit(StructDevice& aObj)
        +visit(StreamPackage& aObj)
    }
    class XmlExporter {
        -XMLDocument mXml
        -XMLElement mCurXmlElem
        +exportXml()
        +visit(Library& aObj)
        +visit(PrimArc& aObj)
        +visit(StructDevice& aObj)
    }
    class Record {
        <<abstract>>
        +read()
        +to_string()
    }
    class StructDevice {
        +string unitRef
        +string refDes
        +accept(Visitor& aVisitor)
        +getObjectType()
    }
    class PrimBase {
        <<abstract>>
        +getObjectType()
    }
    class PrimArc {
        +accept(Visitor& aVisitor)
    }

    Visitor <|-- XmlExporter : "inherits"
    Record <|-- StructDevice : "inherits"
    PrimBase <|-- PrimArc : "inherits"
    XmlExporter ..> StructDevice : "visits via accept()"
    XmlExporter ..> PrimArc : "visits via accept()"
```
Sources: `[src/VisitorPattern.hpp:83-95]`, `[src/XmlExporter.hpp:33-36]`, `[src/Structures/StructDevice.hpp:20-45]`, `[src/Primitives/PrimBase.hpp:9-22]()`

### Diagram: Visitor Execution Flow Sequence
The sequence below illustrates how an external runner instantiates an exporter visitor and interacts with parsed data structures.

```mermaid
sequenceDiagram
    participant CLI as "MainOrCppCli"
    participant Exp as "OOCP::XmlExporter"
    participant Lib as "OOCP::Library"
    participant Dev as "OOCP::StructDevice"

    CLI->>Exp: XmlExporter(exportPath)
    CLI->>Lib: accept(XmlExporter)
    Lib->>Exp: visit(Library)
    Note over Exp: Creates root XML element
    Lib->>Dev: accept(XmlExporter)
    Dev->>Exp: visit(StructDevice)
    Note over Exp: Serializes device properties to DOM
    CLI->>Exp: exportXml()
    Note over Exp: Saves tinyxml2 DOM to disk
```
Sources: `[src/XmlExporter.hpp:33-54]`, `[src/VisitorPattern.hpp:83-95]`, `[src/Structures/StructDevice.hpp:37-40]()`

---

# Page: XML Exporter

# XML Exporter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [src/StreamFactory.cpp](src/StreamFactory.cpp)
- [src/VisitorPattern.hpp](src/VisitorPattern.hpp)
- [src/XmlExporter.cpp](src/XmlExporter.cpp)
- [src/XmlExporter.hpp](src/XmlExporter.hpp)
- [test/test_cases/0000.OLB](test/test_cases/0000.OLB)
- [test/test_cases/0000.xml](test/test_cases/0000.xml)
- [test/test_cases/0001.OLB](test/test_cases/0001.OLB)
- [test/test_cases/0001.xml](test/test_cases/0001.xml)
- [test/test_cases/0002.OLB](test/test_cases/0002.OLB)
- [test/test_cases/0002.xml](test/test_cases/0002.xml)
- [test/test_cases/0003.OLB](test/test_cases/0003.OLB)
- [test/test_cases/0003.xml](test/test_cases/0003.xml)

</details>



The `XmlExporter` is a legacy visitor implementation within `OpenOrCadParser` designed to serialize parsed OrCAD design and library structures into structured XML documents using the `tinyxml2` DOM library [src/XmlExporter.hpp:33-54](). This page details the internal architecture of `XmlExporter`, its DOM-building mechanics, exported element schemas, and its deprecation status relative to modern data workflows.

---

## 1. Architecture and Interface

The `XmlExporter` class inherits from the core `OOCP::Visitor` interface defined in `src/VisitorPattern.hpp` [src/VisitorPattern.hpp:85](). By implementing the `visit` method overloads for various domain objects (such as `Library`, `StreamPackage`, `StructLibraryPart`, and geometric primitives like `PrimArc` and `PrimRect`), it walks the object tree and builds an XML DOM tree in memory [src/XmlExporter.hpp:33-261]().

```mermaid
graph TD
    A["OOCP::Visitor"] --> B["OOCP::XmlExporter"]
    B --> C["tinyxml2::XMLDocument"]
    B --> D["fs::path mExportBasePath"]
    B --> E["tinyxml2::XMLElement* mCurXmlElem"]
    
    subclass A VisitorPattern.hpp
    subclass B XmlExporter.hpp
    subclass C tinyxml2
```
*Figure 1: Class hierarchy bridge from `OOCP::Visitor` to `OOCP::XmlExporter`.*

Sources: `[src/VisitorPattern.hpp:85-88](), [src/XmlExporter.hpp:33-43]()`

---

## 2. DOM Building & Element Shapes

When visiting a `Library` object, `XmlExporter` iterates over contained packages, clearing the working XML document and setting up standard XML declarations and root `<Lib>` elements [src/XmlExporter.cpp:3-32](). 

Geometric primitives and structures are mapped into nested XML elements with descriptive attribute sets (`Defn` nodes). For example:
* **Arcs & Ellipses**: Export bounding coordinates (`x1`, `x2`, `y1`, `y2`), start/end angles, line style, and line width (`endX`, `endY`, `lineWidth`) [src/XmlExporter.cpp:34-112]().
* **Rectangles & Polygons**: Export fill styles, hatch styles, line properties, and collections of coordinate points (`BezierPoint`, `PolygonPoint`, `PolylinePoint`) [src/XmlExporter.cpp:60-198]().

An example output structure generated from unit tests illustrates the expected schema for component packages and default font definitions:

```xml
<?xml version="1.0" encoding="UTF-8" standalone="no" ?>
<Lib xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <Package>
    <Defn alphabeticNumbering="2" isHomogeneous="1" name="0000" refdesPrefix="U"/>
    <LibPart>
      <Defn CellName="0000"/>
      <NormalView>
        <SymbolDisplayProp>
          <Defn locX="7" locY="-14" name="Part Reference" rotation="0"/>
        </SymbolDisplayProp>
      </NormalView>
    </LibPart>
  </Package>
</Lib>
```

Sources: `[src/XmlExporter.cpp:3-198](), [test/test_cases/0000.xml:1-145]()`

---

## 3. Data Flow and Serialization Execution

The traversal and file generation flow proceeds by accepting the visitor on container roots, building nodes hierarchically via `tinyxml2` calls, and ultimately saving the result to disk through `XmlExporter::exportXml()` [src/XmlExporter.hpp:45-54]().

```mermaid
sequenceDiagram
    participant Main as "OOCP Application"
    participant Lib as "OOCP::Library"
    participant Exp as "OOCP::XmlExporter"
    participant Doc as "tinyxml2::XMLDocument"
    participant Disk as "filesystem::path"

    Main->>Lib: accept(XmlExporter)
    Lib->>Exp: visit(Library& aObj)
    loop For each Package
        Exp->>Doc: Clear() & NewDeclaration()
        Exp->>Doc: NewElement("Lib")
        Exp->>Pkg: package->accept(XmlExporter)
        Pkg->>Exp: visit(StructPackage& aObj) / visit(PrimXxx&)
        Exp->>Doc: SaveFile(mExportFilePath)
        Doc->>Disk: Write XML file
    end
```
*Figure 2: Execution data flow for exporting parsed library packages into individual XML files.*

Sources: `[src/XmlExporter.hpp:45-54](), [src/XmlExporter.cpp:3-32]()`

---

## 4. Deprecation Status vs. KiCad Importer

While `XmlExporter` provides a functional text-based serialization of OrCAD symbol libraries, its active usage within the build pipeline has been phased out:
* **Build Integration**: In `lib/CMakeLists.txt`, `XmlExporter.cpp` is explicitly commented out from the active compilation sources (`# ${LIB_SRC_DIR}/XmlExporter.cpp`) [lib/CMakeLists.txt:94-94]().
* **Architecture Shift**: The project has shifted its primary translation focus toward direct in-memory database representation and direct importers (such as KiCad symbol/schematic output generation) rather than producing intermediary Cadence-like `olb.xsd` compliant XML files.
* **Maintenance**: The visitor hooks remain fully declared in `src/XmlExporter.hpp` [src/XmlExporter.hpp:56-261]() to preserve complete coverage of the `OOCP::Visitor` interface, but full visitor routines for design-level streams and pages are stubbed out as empty inline overrides.

Sources: `[lib/CMakeLists.txt:94-94](), [src/XmlExporter.hpp:56-261]()`

---

# Page: Testing & Tooling

# Testing & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/tests.md](doc/tests.md)
- [run_tests.py](run_tests.py)
- [test/py/requirements.txt](test/py/requirements.txt)

</details>



## Overview

Testing a parser for an undocumented, proprietary binary format like OrCAD presents unique challenges. Hardcoded unit tests are insufficient because expected outputs for complex schematics and symbol libraries are rarely known a priori. Instead, OpenOrCadParser employs a black-box regression testing pipeline that tracks parse error counts across hundreds of real-world open-source designs. 

This parent page provides a high-level overview of the regression test harness, CI workflows, code formatting scripts, and auxiliary Rust utilities. For deep technical details, refer to the child pages:
- Test Harness & Generated Tests: See [Test Harness & Generated Tests](#6.1)
- CI Pipelines: See [CI Pipelines](#6.2)
- Code Style & Dev Tooling: See [Code Style & Dev Tooling](#6.3)
- cfb_utils (Rust CFBF Pack/Unpack): See [cfb_utils (Rust CFBF Pack/Unpack)](#6.4)

Sources: `[doc/tests.md:1-8]()`

---

## Regression Testing & Test Harness

The regression suite treats external open-source design repositories as black boxes. Instead of asserting exact structural layouts, the test harness parses large collections of `.DSN`, `.OLB`, and related files, measuring the aggregate number of parsing errors and comparing them against established thresholds stored in inventory files. Multi-threaded sharding accelerates execution, while file-locking mechanisms prevent race conditions during parallel error-count logging.

```mermaid
graph TD
  A["run_tests.py"] -->|SpawnsShards| B["TestThread"]
  B -->|ExecutesBinary| C["build/test/test (Catch2)"]
  C -->|ValidatesAgainst| D["repos.yaml"]
  C -->|SynchronizesVia| E["test_err_cnt.log.lock"]
```

For details on test generation scripts, the database schema, and error-count assertions, see [Test Harness & Generated Tests](#6.1).

Sources: `[run_tests.py:37-98]`, `[doc/tests.md:5-8]()`

---

## Continuous Integration Pipelines

Automated validation across multiple operating systems ensures that parser changes do not introduce platform-specific compilation issues or regressions. The Continuous Integration pipeline leverages GitHub Actions to bootstrap dependencies via `vcpkg`, download test design suites, and execute the complete build and test matrix on Ubuntu, macOS, and Windows environments.

For details on workflow steps, job configurations, and environment bootstrapping, see [CI Pipelines](#6.2).

Sources: `[run_tests.py:1-111]`

---

## Code Style & Development Tooling

To maintain a consistent codebase across contributions, OpenOrCadParser relies on automated formatting and static analysis rules. Code style is enforced using `clang-format` and `clang-tidy`, driven by wrapper scripts such as `format.sh`. Additionally, repository hygiene is maintained through standardized `.editorconfig` and `.gitignore` configurations.

For details on style rules, configuration files, and formatting scripts, see [Code Style & Dev Tooling](#6.3).

Sources: `[run_tests.py:1-111]`

---

## Auxiliary Tools (cfb_utils)

Inspecting and debugging low-level Compound File Binary Format (CFBF) streams often requires dedicated container-level tooling. The repository includes `cfb_utils`, a companion Rust crate providing command-line utilities (`cfb_pack` and `cfb_unpack`) to unpack OrCAD containers into directory trees for inspection or rebuild them from modified stream files.

```mermaid
graph TD
  A["testing.py"] -->|DownloadsRepos| B["OpenSourceDesigns"]
  C["format.sh"] -->|InvokesClangFormat| D["SourceFiles"]
  E["cfb_utils"] -->|PacksUnpacks| F["CFBFContainers"]
  G["run_tests.py"] -->|ExecutesSuite| H["Catch2Suite"]
```

For details on the Rust implementation, binary usage, and container manipulation workflows, see [cfb_utils (Rust CFBF Pack/Unpack)](#6.4).

Sources: `[doc/tests.md:1-21]()`

---

# Page: Test Harness & Generated Tests

# Test Harness & Generated Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cli/CMakeLists.txt](cli/CMakeLists.txt)
- [doc/parser/parser.md](doc/parser/parser.md)
- [doc/tests.md](doc/tests.md)
- [repos.yaml](repos.yaml)
- [run_tests.py](run_tests.py)
- [src/General.hpp](src/General.hpp)
- [src/Streams/StreamDsnStream.cpp](src/Streams/StreamDsnStream.cpp)
- [src/Win32/LOGFONTA.hpp](src/Win32/LOGFONTA.hpp)
- [src/main.cpp](src/main.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/designs/.gitkeep](test/designs/.gitkeep)
- [test/py/FileErrorDatabase.py](test/py/FileErrorDatabase.py)
- [test/py/requirements.txt](test/py/requirements.txt)
- [test/py/testing.py](test/py/testing.py)
- [test/src/Helper.hpp](test/src/Helper.hpp)
- [test/src/generated_tests/.gitkeep](test/src/generated_tests/.gitkeep)
- [test/src/test.cpp](test/src/test.cpp)

</details>



## Overview & Scope

The testing infrastructure of OpenOrCadParser validates parser robustness across thousands of third-party OrCAD design (`.DSN`, `.DBK`) and library (`.OLB`, `.OBK`) files. Because manual unit test creation is impractical for complex binary formats, the repository utilizes a Python-driven test harness (`testing.py`) that inventories repositories via `repos.yaml`, automatically generates Catch2 C++ unit test source files, tracks error metrics, and executes tests in parallel using `run_tests.py` with multi-process file locking.

Sources: [test/py/testing.py:1-227](), [repos.yaml:1-5104](), [test/src/Helper.hpp:1-102](), [run_tests.py:1-110]()

---

## 6.1.1 Inventory & Database (`repos.yaml` & `FileErrorDatabase.py`)

The repository inventory is maintained in `repos.yaml`, which tracks upstream git repository URLs, specific commit hashes, and relative paths to design files along with their permitted error thresholds. The Python class `FileErrorDatabase` parses this inventory to map test files to expected parser error counts.

```yaml
repositories:
- author: '18959263172'
  commit: 01db990c2791b6885e954c82436d81ef32385529
  files:
  - errors: 290
    options: null
    path: ./library/TRANSISTOR_2_0_0.OBK
  - errors: 0
    options: null
    path: ./library/TRANSISTOR.OLB
```

The database structures record authors, commits, and file-level metadata used during test generation.

Sources: [repos.yaml:1-38](), [test/py/FileErrorDatabase.py:1-100]()

---

## 6.1.2 Python Harness (`testing.py`)

The script `test/py/testing.py` acts as the command-line orchestrator for test generation and repository management. It supports three primary operations: downloading repositories (`--download_repos`), generating Catch2 unit test files (`--generate_unit_tests`), and writing back updated error counts (`--write_back_error_count`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CLI Arguments"] --> B["Repository Download"]
        B --> C["Test Generation"]
        C --> D["Error Count Sync"]
    end

    subgraph "Code Entity Space"
        E["argparse.ArgumentParser [test/py/testing.py:139-190]()"] --> F["add_new_repo_to_database [test/py/testing.py:38-68]()"]
        F --> G["create_repo_cpp_unit_test [test/py/testing.py:97-137]()"]
        G --> H["write_back_err_count [test/py/testing.py:69-95]()"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Figure 6.1.1: Mapping of harness operations to Python functions.*

### Key Functions
* `get_files_of_interest()`: Recursively searches directories for files matching `ExtensionsOfInterest` (`*.OBK`, `*.OLB`, `*.DSN`, `*.DBK`) [test/py/testing.py:17-36]().
* `add_new_repo_to_database()`: Clones missing git repositories using `gitpython` and registers their files into `FileErrorDatabase` [test/py/testing.py:38-68]().
* `create_repo_cpp_unit_test()`: Emits a Catch2 C++ source file per repository containing `TEST_CASE` blocks that invoke `OOCP::Container` and `check_error_count()` [test/py/testing.py:97-137]().

Sources: [test/py/testing.py:1-210]()

---

## 6.1.3 C++ Test Helper & Error Tracking (`Helper.hpp`)

Generated C++ tests rely on utilities defined in `test/src/Helper.hpp`. This header configures the parser environment, suppresses verbose logging during batch runs, and enforces synchronized error-count logging across parallel processes.

```cpp
inline OOCP::ParserConfig get_parser_config()
{
    OOCP::ParserConfig cfg{};
    cfg.mThreadCount       = std::size_t{std::thread::hardware_concurrency()};
    cfg.mSkipUnknownPrim   = false;
    cfg.mSkipInvalidPrim   = false;
    cfg.mSkipUnknownStruct = false;
    cfg.mSkipInvalidStruct = false;
    cfg.mKeepTmpFiles      = false;
    return cfg;
}
```

### File-Locked Error Verification
When a test executes, `check_error_count()` compares actual parser errors (`aActualErrCnt`) against expected errors (`aExpectedErrCnt`). To avoid race conditions when multiple test shards write to `test_err_cnt.log`, it uses atomic file locking via an `.lock` file [test/src/Helper.hpp:70-99]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        I["Compare Error Counts"] --> J["Acquire File Lock"]
        J --> K["Append Delta to Log"]
        K --> L["Release Lock"]
    end

    subgraph "Code Entity Space"
        M["check_error_count [test/src/Helper.hpp:50-99]()"] --> N["std::fopen lockFilePath, ax [test/src/Helper.hpp:79-79]()"]
        N --> O["err_cnt_file << msg [test/src/Helper.hpp:87-87]()"]
        O --> P["std::fclose / fs::remove [test/src/Helper.hpp:91-92]()"]
    end

    I -.-> M
    J -.-> N
    K -.-> O
    L -.-> P
```
*Figure 6.1.2: Synchronization flow for error logging.*

Sources: [test/src/Helper.hpp:24-100]()

---

## 6.1.4 Sharded Test Execution (`run_tests.py`)

The script `run_tests.py` executes the compiled Catch2 test binary across multiple concurrent execution shards to reduce CI build times [run_tests.py:1-110]().

### Sharded Execution Architecture
* **`TestThread` Class**: Inherits from `threading.Thread` and spawns the test executable with `--shard-count` and `--shard-index` arguments [run_tests.py:37-71]().
* **Synchronization**: Uses a global `threading.Lock` to serialize console output and aggregate return codes from all test shards [run_tests.py:33-71]().
* **Lock Cleanup**: Automatically unlinks stale `test_err_cnt.log.lock` files left behind by previously terminated runs [run_tests.py:73-82]().

Sources: [run_tests.py:37-110]()

---

## 6.1.5 Catch2 Suite Integration (`test/CMakeLists.txt`)

Generated test files under `test/src/generated_tests/` are automatically discovered and compiled into the test executable via CMake globbing [test/CMakeLists.txt:1-36]().

```cmake
# Add automatically generated test files
file(GLOB TEST_MISC_SRC ${TEST_SRC_DIR}/generated_tests/Test_*.cpp)

set(SOURCES
   ${TEST_MISC_SRC}
)

add_executable(${NAME_TEST} ${SOURCES} ${HEADERS})

target_link_libraries(${NAME_TEST} PRIVATE
                      fmt::fmt
                      Catch2::Catch2WithMain
                      magic_enum::magic_enum
                      nameof::nameof
                      spdlog::spdlog
                      ${NAME_LIB}
)
```

Sources: [test/CMakeLists.txt:1-36]()

---

# Page: CI Pipelines

# CI Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakePresets.json](CMakePresets.json)
- [build_and_test.sh](build_and_test.sh)
- [vcpkg.json](vcpkg.json)

</details>



## Purpose and Scope

The CI pipelines and automation scripts for OpenOrCadParser ensure cross-platform compilation and regression verification across Linux (Ubuntu), macOS, and Windows. The automation framework handles package dependency bootstrapping via `vcpkg`, downloads proprietary and open test design fixtures, auto-generates C++ unit test suites, compiles the library and CLI tooling using `CMakePresets.json`, and executes test suites.

Sources: [.github/workflows/main.yml:1-101](), [vcpkg.json:1-19](), [CMakePresets.json:1-23](), [build_and_test.sh:1-27]()

---

## GitHub Actions Workflow Architecture

The primary continuous integration configuration resides in `.github/workflows/main.yml` and triggers on every git push [.github/workflows/main.yml:1-3]. It defines three parallel job runners: `build-ubuntu`, `build-macos`, and `build-windows` [.github/workflows/main.yml:5-102].

```mermaid
graph TD
    Trigger["Push Event"] --> UB["build-ubuntu (ubuntu-22.04)"]
    Trigger --> MC["build-macos (macos-14)"]
    Trigger --> WIN["build-windows (windows-2022)"]

    subgraph JobSteps
        UB --> U1["actions/checkout@v3"]
        U1 --> U2["bootstrap-vcpkg.sh"]
        U2 --> U3["testing.py --download_repos"]
        U3 --> U4["testing.py --generate_unit_tests"]
        U4 --> U5["cmake --preset release"]
        U5 --> U6["run_tests.py"]
    end

    Sources: [.github/workflows/main.yml:1-101]()
```

### Ubuntu Job (`build-ubuntu`)
Running on `ubuntu-22.04`, this job applies a workaround for phased package updates, installs `cmake`, clones the `vcpkg` repository, and executes `./vcpkg/bootstrap-vcpkg.sh` [.github/workflows/main.yml:7-20]. It then installs python requirements, downloads test repositories using `test/py/testing.py`, generates generated test files, and compiles with parallelization determined by `nproc` [.github/workflows/main.yml:21-40].

### macOS Job (`build-macos`)
Running on `macos-14`, the environment uses `brew` to install `cmake` and `git`, bootstraps `vcpkg`, downloads test designs, generates unit tests, and builds using a parallel job cap of 2 [.github/workflows/main.yml:42-72].

### Windows Job (`build-windows`)
Running on `windows-2022`, this job bootstraps `vcpkg` via `.\vcpkg\bootstrap-vcpkg.bat`, configures Git for long path support (`core.longpaths true`), sets UTF-8 encoding variables for Python, and invokes the build preset [.github/workflows/main.yml:74-102].

Sources: [.github/workflows/main.yml:1-101]()

---

## Dependency Management & Vcpkg Bootstrap

OpenOrCadParser declares external library dependencies in `vcpkg.json`, pinning a specific baseline (`4d9c5616fe02f0f9d253a11c94f9f582b91115ee`) [vcpkg.json:1-19]. Dependencies include `boost-program-options`, `catch2`, `compoundfilereader`, `fmt`, `magic-enum`, `nameof`, `spdlog`, `tinyxml2`, and `vcpkg-cmake` [vcpkg.json:4-16].

Build configurations are standardized via `CMakePresets.json`, which defines a `release` configure preset [CMakePresets.json:3-13] and a `release` build preset [CMakePresets.json:15-22]. The preset automatically links `VCPKG_ROOT` via the `CMAKE_TOOLCHAIN_FILE` cache variable [CMakePresets.json:10-12].

Sources: [vcpkg.json:1-19](), [CMakePresets.json:1-23]()

---

## Test Design Download & Code Generation Pipeline

Before building targets that require unit testing (`-DENABLE_UNIT_TESTING=ON`), CI workflows execute Python-based orchestration scripts located in `test/py/` [ .github/workflows/main.yml:21-29, 52-60, 83-95].

```mermaid
graph TD
    RepoYAML["repos.yaml"] --> TestingPy["test/py/testing.py"]
    ReqTxt["test/py/requirements.txt"] --> PipInstall["pip install"]
    
    PipInstall --> TestingPy
    TestingPy -->|"--download_repos true"| DesignDir["test/designs"]
    TestingPy -->|"--generate_unit_tests true"| GenTests["test/src/generated_tests"]
    
    GenTests --> CMakeBuild["cmake --preset release"]
    DesignDir --> CMakeBuild
    CMakeBuild --> RunTests["run_tests.py"]

    Sources: [.github/workflows/main.yml:21-40](), [build_and_test.sh:6-22]()
```

1. **Python Dependencies**: Pip installs packages specified in `test/py/requirements.txt` [.github/workflows/main.yml:23].
2. **Repository Download**: `python test/py/testing.py --download_repos true` reads `repos.yaml` and populates the `test/designs` directory [.github/workflows/main.yml:24].
3. **Test Generation**: `python test/py/testing.py --generate_unit_tests true` parses design structures and outputs generated Catch2 test sources into `test/src/generated_tests` [.github/workflows/main.yml:28].

Sources: [.github/workflows/main.yml:21-29](), [build_and_test.sh:3-11]()

---

## Local Automation Script (`build_and_test.sh`)

Local environments replicate CI execution via `build_and_test.sh`. The script sequences the entire pipeline from design acquisition to error-counter write-back:

```mermaid
graph LR
    Script["build_and_test.sh"] --> S1["testing.py (-r)"]
    S1 --> S2["testing.py (-g)"]
    S2 --> S3["cmake build"]
    S3 --> S4["run_tests.py"]
    S4 --> S5["testing.py (-w)"]

    Sources: [build_and_test.sh:1-27]()
```

* **Download**: Invokes `test/py/testing.py -r True -d repos.yaml -t test/designs` [build_and_test.sh:6].
* **Generate**: Invokes `test/py/testing.py -g 1 -d repos.yaml -u test/src/generated_tests -t test/designs` [build_and_test.sh:11].
* **Build**: Configures and builds using `cmake --preset release -DENABLE_UNIT_TESTING=ON` and `cmake --build --preset release` [build_and_test.sh:16-17].
* **Test & Log**: Executes `run_tests.py` and writes back error counters using `testing.py -w 1` referencing `test_err_cnt.log` [build_and_test.sh:21-27].

Sources: [build_and_state.sh:1-27](), [build_and_test.sh:1-27]()

---

# Page: Code Style & Dev Tooling

# Code Style & Dev Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang-tidy](.clang-tidy)
- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [doc/parser/parser.md](doc/parser/parser.md)
- [format.sh](format.sh)
- [src/Streams/StreamDsnStream.cpp](src/Streams/StreamDsnStream.cpp)
- [test/py/FileErrorDatabase.py](test/py/FileErrorDatabase.py)

</details>



## Purpose and Scope
This section details the code style guidelines, static analysis rules, formatting automation scripts, and workspace configuration conventions enforced across the OpenOrCadParser codebase. Maintaining a uniform codebase style is critical for parsing binary file formats where byte offsets, structures, and low-level bit manipulations require high readability and predictability.

---

## 1. C++ Code Formatting (`.clang-format` and `format.sh`)

The project enforces strict C++ formatting rules via LLVM/Clang-Format configured in `[.clang-format:1-38]()`. The style targets C++20 standards [`[.clang-format:37-37]()`] and utilizes Allman-style braces (`BreakBeforeBraces: Allman`) [`[.clang-format:17-17]()`].

Key formatting parameters defined in `[.clang-format:1-38]()`:
- **Column Limit**: 120 characters [`[.clang-format:18-18]()`].
- **Indentation**: 4 spaces with no tabs (`UseTab: Never`) [`[.clang-format:21-21](), [.clang-format:38-38]()`].
- **Brace Wrapping**: Namespaces wrap to a new line (`AfterNamespace: true`) [`[.clang-format:14-14]()`], and `while` clauses break before brace (`BeforeWhile: true`) [`[.clang-format:15-15]()`].
- **Pointer/Reference Alignment**: Pointers and references align to the left (`PointerAlignment: Left`, `ReferenceAlignment: Left`) [`[.clang-format:26-27]()`].
- **Include Sorting**: Case-sensitive sorting (`SortIncludes: CaseSensitive`) with preserved blocks (`IncludeBlocks: Preserve`) [`[.clang-format:29-30]()`].

Automation of this formatting is provided by the shell script `[format.sh:1-6]`, which executes `clang-format-15` recursively across all source files in the `src/` directory:

```bash
find "$REPO_DIR/src" -iname "*.[ch]pp" -exec clang-format-15 --style=file:"$REPO_DIR/.clang-format" -i {} \;
```

```mermaid
title "Formatting Pipeline Architecture"
graph TD
    Developer["Developer Workspace"] -->| "Modified .cpp/.hpp files" | FormatScript["format.sh"]
    FormatScript -->| "Reads configuration" | ClangFormat[".clang-format"]
    ClangFormat -->| "Applies rules (Allman, Indent:4, Col:120)" | TargetFiles["src/**/*.cpp & src/**/*.hpp"]
    TargetFiles -->| "Formatted Code" | GitRepo["Git Index"]

    subgraph "Code Entity Space"
        FormatScript
        ClangFormat
        TargetFiles
    end
```
Sources: `[.clang-format:1-38]`, `[format.sh:1-6]`

---

## 2. Static Analysis (`.clang-tidy`)

Static analysis is configured through `[.clang-tidy:1-5]()`. The configuration activates a broad set of diagnostic checks while explicitly excluding specific check categories that conflict with the codebase architecture (such as fuchsia, google, zircon, abseil, llvm, and trailing return type modernizations).

```yaml
Checks:          '*,-fuchsia-*,-google-*,-zircon-*,-abseil-*,-modernize-use-trailing-return-type,-llvm*'
WarningsAsErrors: ''
HeaderFilterRegex: ''
FormatStyle:     none
```
[`[.clang-tidy:1-5]()`]

Sources: `[.clang-tidy:1-5]`

---

## 3. Editor & Workspace Consistency (`.editorconfig`)

Cross-editor consistency is maintained via `[.editorconfig:1-22]`, establishing baseline text encoding, line endings, and indentation rules for all contributors regardless of their local development environment.

- **Universal Defaults**: UTF-8/LF line endings (`end_of_line = lf`), trailing whitespace trimming (`trim_trailing_whitespace = true`), and disabled final newlines (`insert_final_newline = false`) [`[.editorconfig:3-6]()`].
- **C++ Files (`*.{cpp,hpp}`)**: Space indentation of size 4 (`indent_style = space`, `indent_size = 4`) [`[.editorconfig:8-11]()`].
- **CMake Files (`CMakeLists.txt, *.cmake`)**: Space indentation of size 4 [`[.editorconfig:13-17]()`].
- **Python Files (`*.py`)**: Space indentation of size 4 [`[.editorconfig:18-21]()`].

```mermaid
title "EditorConfig Enforcement Flow"
graph LR
    Editor["Code Editor / IDE"] -->| "Reads settings" | EditorConfig[".editorconfig"]
    EditorConfig -->| "Applies rules" | TargetScope["Files: .cpp, .hpp, .py, CMakeLists.txt"]
    TargetScope -->| "Enforces" | Constraints["LF Line Endings, 4-Space Indent, Trim Whitespace"]

    subgraph "Code Entity Space"
        EditorConfig
        TargetScope
    end
```
Sources: `[.editorconfig:1-22]`

---

## 4. Repository Exclusions (`.gitignore`)

The `.gitignore` file (`[.gitignore:1-8]()`) prevents build artifacts, cached Python bytecode, downloaded test suites, and package manager states from entering version control.

Ignored file patterns include:
- Python compilation artifacts (`__pycache__`) [`[.gitignore:1-1]()`]
- IDE configurations (`.vscode/`) [`[.gitignore:2-2]()`]
- Binary outputs and logs (`*.bin`, `*.log`) [`[.gitignore:3-4]()`]
- CMake and local build output directories (`build/`) [`[.gitignore:5-5]()`]
- Downloaded test schematic designs (`test/designs`) [`[.gitignore:6-6]()`]
- Generated test source files (`test/src/generated_tests`) [`[.gitignore:7-7]()`]
- Package manager installations (`vcpkg_installed`) [`[.gitignore:8-8]()`]

```mermaid
title "Workspace File Exclusion Architecture"
graph TD
    WorkingTree["Local Working Tree"] --> CheckIgnore{".gitignore Filters"}
    CheckIgnore -->| "Matches *.bin, build/, test/designs" | Ignored["Excluded from Git Index"]
    CheckIgnore -->| "Unmatched files" | Tracked["Tracked Source Files (.cpp, .py, CMakeLists.txt)"]

    subgraph "Code Entity Space"
        CheckIgnore
        WorkingTree
    end
```
Sources: `[.gitignore:1-8]`

---

# Page: cfb_utils (Rust CFBF Pack/Unpack)

# cfb_utils (Rust CFBF Pack/Unpack)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cfb_utils/.gitignore](cfb_utils/.gitignore)
- [cfb_utils/Cargo.lock](cfb_utils/Cargo.lock)
- [cfb_utils/Cargo.toml](cfb_utils/Cargo.toml)
- [cfb_utils/README.md](cfb_utils/README.md)
- [cfb_utils/src/bin/cfb_pack.rs](cfb_utils/src/bin/cfb_pack.rs)
- [cfb_utils/src/bin/cfb_unpack.rs](cfb_utils/src/bin/cfb_unpack.rs)

</details>



## Purpose and Scope

The `cfb_utils` crate is a Rust-based auxiliary toolset within the OpenOrCadParser repository that provides standalone command-line utilities for inspecting, unpacking, and rebuilding Compound File Binary Format (CFBF) containers [cfb_utils/README.md:1-4](), [cfb_utils/Cargo.toml:13-19](). OrCAD design files (`.DSN`), library files (`.OLB`), and backup files (`.DBK`/`.OBK`) rely on CFBF containers. `cfb_utils` maps internal CFBF storages to filesystem directories and CFBF streams to flat files (and vice versa) to facilitate low-level data debugging, hex inspection, and test-case generation [cfb_utils/README.md:3]().

---

## Crate Structure and Dependencies

The crate is configured as an independent Rust 2021 edition package [cfb_utils/Cargo.toml:1-4]() containing two distinct binary targets: `cfb_unpack` and `cfb_pack` [cfb_utils/Cargo.toml:13-19](). 

Key external dependencies defined in `Cargo.toml` include:
* `cfb` (`0.10.0`): Provides foundational CFBF parsing, tree traversal, stream reading, and storage creation primitives [cfb_utils/Cargo.toml:7](), [cfb_utils/Cargo.lock:12-20]().
* `walkdir` (`2`): Enables recursive filesystem traversal during container packing [cfb_utils/Cargo.toml:8](), [cfb_utils/Cargo.lock:67-74]().
* `pathdiff` (`0.1.0`): Computes relative paths between directories and entries [cfb_utils/Cargo.toml:9](), [cfb_utils/Cargo.lock:46-50]().
* `path-slash` (`0.2.1`): Normalizes path separators across platforms [cfb_utils/Cargo.toml:10](), [cfb_utils/Cargo.lock:40-44]().
* `byteorder` (`1.5.0`): Handles binary endianness operations [cfb_utils/Cargo.toml:11](), [cfb_utils/Cargo.lock:6-9]().

Sources: [cfb_utils/Cargo.toml:1-19](), [cfb_utils/Cargo.lock:1-108]()

---

## Unpacking Pipeline (`cfb_unpack`)

The `cfb_unpack` utility opens an existing CFBF file and exports its internal hierarchical structure into a target directory on the host filesystem [cfb_utils/src/bin/cfb_unpack.rs:10-16]().

### Execution Flow & Key Functions

1. **Argument Parsing & Initialization**: `main` reads CLI arguments expecting an input CFBF file path and an output root directory, validates the argument count, and canonicalizes the input path [cfb_utils/src/bin/cfb_unpack.rs:61-80]().
2. **Container Opening**: `cfb_unpack` opens the CFBF container using `cfb::open` [cfb_utils/src/bin/cfb_unpack.rs:29]() and initializes the target directory with `fs::create_dir_all` [cfb_utils/src/bin/cfb_unpack.rs:31]().
3. **Tree Walking**: It iterates over all entries in the container via `cfb.walk()` [cfb_utils/src/bin/cfb_unpack.rs:33]().
4. **Path Construction**: `construct_external_path` strips the leading `/` character from the internal CFBF path and joins it with the destination filesystem root [cfb_utils/src/bin/cfb_unpack.rs:18-23]().
5. **Storage vs. Stream Branching**:
   * If an entry is a storage (`entry.is_storage()`), a corresponding filesystem directory is created using `fs::create_dir_all` [cfb_utils/src/bin/cfb_unpack.rs:38-41]().
   * If an entry is a stream (`entry.is_stream()`), the stream is opened with `cfb.open_stream`, read entirely into a byte buffer (`stream.read_to_end`), parent directories are ensured, and the raw bytes are written to a new file (`File::create`, `file.write_all`) [cfb_utils/src/bin/cfb_unpack.rs:43-57]().

```mermaid
graph TD
    Start["main()"] --> Args["Env Args Validation"]
    Args --> Can["Path Canonicalization"]
    Can --> Unpack["cfb_unpack()"]
    Unpack --> Open["cfb::open()"]
    Open --> Walk["cfb.walk()"]
    Walk --> Check{"Entry Type?"}
    
    Check -->|Storage| ExtStorage["construct_external_path()"]
    ExtStorage --> MkDir["fs::create_dir_all()"]
    
    Check -->|Stream| ExtStream["construct_external_path()"]
    ExtStream --> OpenStream["cfb.open_stream()"]
    OpenStream --> ReadBytes["stream.read_to_end()"]
    ReadBytes --> WriteFile["File::create() & write_all()"]
```

Sources: [cfb_utils/src/bin/cfb_unpack.rs:10-82]()

---

## Packing Pipeline (`cfb_pack`)

The `cfb_pack` utility performs the inverse operation: it takes an unpacked directory tree from the filesystem and recompiles it into a valid CFBF container file [cfb_utils/src/bin/cfb_pack.rs:12-18]().

### Execution Flow & Key Functions

1. **Argument Parsing & Initialization**: `main` validates that exactly two arguments (`unpacked_cfb_root_dir` and `output_cfb_file`) are provided, then canonicalizes the source directory path [cfb_utils/src/bin/cfb_pack.rs:56-75]().
2. **Container Creation**: `cfb_pack` initializes a new CFBF file using `cfb::create` [cfb_utils/src/bin/cfb_pack.rs:20-24]().
3. **Recursive Directory Traversal**: `WalkDir::new` iterates through all files and subdirectories under the unpacked root [cfb_utils/src/bin/cfb_pack.rs:26]().
4. **Relative Path Normalization**: `pathdiff::diff_paths` computes the relative path of each entry, which is converted to a string and normalized by replacing Windows backslashes (`\`) with forward slashes (`/`) to form an absolute internal CFBF path starting with `/` [cfb_utils/src/bin/cfb_pack.rs:28-35](). Root path entries (`/`) are skipped [cfb_utils/src/bin/cfb_pack.rs:36-39]().
5. **Storage and Stream Rebuilding**:
   * Files (`entry.metadata().unwrap().is_file()`) are read into memory via `fs::read` and written into a newly created container stream via `cfb.create_stream` and `stream.write_all` [cfb_utils/src/bin/cfb_pack.rs:41-47]().
   * Directories (`entry.metadata().unwrap().is_dir()`) trigger the creation of nested storages via `cfb.create_storage_all` [cfb_utils/src/bin/cfb_pack.rs:49-52]().

```mermaid
graph TD
    StartPack["main()"] --> ArgsPack["Env Args Validation"]
    ArgsPack --> CanPack["Path Canonicalization"]
    CanPack --> PackFn["cfb_pack()"]
    PackFn --> CreateCfb["cfb::create()"]
    CreateCfb --> WalkDir["WalkDir::new()"]
    WalkDir --> Diff["pathdiff::diff_paths()"]
    Diff --> Normalize["Replace \\ with /"]
    Normalize --> CheckEntry{"File or Dir?"}
    
    CheckEntry -->|File| ReadFs["fs::read()"]
    ReadFs --> CreateStream["cfb.create_stream()"]
    CreateStream --> WriteStream["stream.write_all()"]
    
    CheckEntry -->|Dir| CreateStorage["cfb.create_storage_all()"]
```

Sources: [cfb_utils/src/bin/cfb_pack.rs:12-77]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [repos.yaml](repos.yaml)
- [src/DataStream.cpp](src/DataStream.cpp)
- [src/DataStream.hpp](src/DataStream.hpp)
- [src/Enums/Color.hpp](src/Enums/Color.hpp)
- [src/Enums/FillStyle.hpp](src/Enums/FillStyle.hpp)
- [src/Enums/HatchStyle.hpp](src/Enums/HatchStyle.hpp)
- [src/Enums/ImplementationType.hpp](src/Enums/ImplementationType.hpp)
- [src/Enums/LineStyle.hpp](src/Enums/LineStyle.hpp)
- [src/Enums/LineWidth.hpp](src/Enums/LineWidth.hpp)
- [src/Enums/PortType.hpp](src/Enums/PortType.hpp)
- [src/Enums/Rotation.hpp](src/Enums/Rotation.hpp)
- [src/General.hpp](src/General.hpp)
- [src/Streams/StreamCache.cpp](src/Streams/StreamCache.cpp)
- [src/Win32/LOGFONTA.hpp](src/Win32/LOGFONTA.hpp)
- [src/main.cpp](src/main.cpp)
- [test/py/testing.py](test/py/testing.py)
- [test/src/Helper.hpp](test/src/Helper.hpp)

</details>



## Purpose and Scope

This page provides technical definitions and code pointers for core domain terms, file formats, parser components, data structures, and utility functions specific to **OpenOrCadParser** (`OOCP`). It serves as a reference for developers navigating the codebase architecture, binary stream parsers, and data models.

---

## 1. File Formats & Containers

### CFBF (Compound File Binary Format)
* **Definition**: A structured storage container format (OLE/COM compound file) used by OrCAD to encapsulate hierarchical streams of binary data.
* **Code Pointer**: Handled via container extraction and parsing utilities [src/Container.hpp]().

### DSN / DBK / OLB / OBK
* **Definition**: The primary file extensions for OrCAD binary databases:
  * `.DSN`: OrCAD Capture Design file (schematics, pages, hierarchy).
  * `.DBK`: OrCAD Design Backup file.
  * `.OLB`: OrCAD Library file (symbols, packages, pin definitions).
  * `.OBK`: OrCAD Library Backup file.
* **Code Pointer**: Referenced across test pipelines and file collectors [test/py/testing.py:17-18]().

### DatabaseType
* **Definition**: An enumeration distinguishing whether a container represents a schematic design or a component library.
* **Code Pointer**: Defined in [src/General.hpp:52-56]().

### FileFormatVersion
* **Definition**: An internal enumeration (`FileFormatVersion::A` through `FileFormatVersion::P`) used to track evolving binary format revisions across different OrCAD application generations.
* **Code Pointer**: Defined in [src/General.hpp:31-50]().

```mermaid
graph TD
    A["FileFormatVersion::A to P"] --> B["DatabaseType::Design or Library"]
    B --> C["CFBF Container File (.DSN / .OLB)"]
    C --> D["ContainerContext"]

    sub: "Sources: src/General.hpp:31-56"
```
*Sources: src/General.hpp:31-56()*

---

## 2. Core Architecture & Parsing Contexts

### OOCP (OpenOrCadParser)
* **Definition**: The root C++ namespace encompassing all classes, parsers, enums, and visitors for the parser library.
* **Code Pointer**: Root namespace declared throughout [src/General.hpp:21-195]().

### Stream
* **Definition**: The base interface representing a distinct binary stream inside a CFBF container (e.g., library streams, schematic pages, caches).
* **Code Pointer**: [src/Stream.hpp]() (implied by stream hierarchy under `src/Streams/`).

### Structure
* **Definition**: High-level domain objects parsed from binary streams, mapped via the `Structure` enumeration.
* **Code Pointer**: [src/Enums/Structure.hpp]() (referenced in stream readers like [src/Streams/StreamCache.cpp:144]()).

### Primitive
* **Definition**: Low-level graphical drawing elements (lines, arcs, polygons, text) making up symbols and schematic graphics.
* **Code Pointer**: [src/Enums/Primitive.hpp]().

### Record
* **Definition**: Encapsulated binary blocks read by the parser engine, representing structural records or property units.
* **Code Pointer**: [src/Record.hpp]().

### GenericParser
* **Definition**: The central parser engine responsible for reading record prefixes, predicting file format versions, and dispatching structure parsers.
* **Code Pointer**: [src/GenericParser.hpp]() (and utilized in [src/Streams/StreamCache.cpp:9-15]()).

### FutureDataLst
* **Definition**: A deferred offset tracking mechanism used for error recovery and postponed record parsing when unknown trailing bytes are encountered.
* **Code Pointer**: [src/FutureDataLst.hpp]().

### StreamContext
* **Definition**: Contextual state passed to individual stream parsers containing active loggers, configurations, and data streams.
* **Code Pointer**: Referenced in [src/Win32/LOGFONTA.hpp:13]() and [src/DataStream.hpp:25]().

### ContainerContext
* **Definition**: Global container state tracking extracted paths, file structures, and parser options across the entire CFBF archive.
* **Code Pointer**: Managed within [src/Container.hpp]() and referenced in [src/main.cpp:176]().

### ParserConfig
* **Definition**: Configuration structure controlling thread counts, debug output, and whether to skip unknown or invalid structures/primitives.
* **Code Pointer**: Defined in [test/src/Helper.hpp:25-37]().

```mermaid
graph TD
    CFBF["CFBF Container"] --> ContainerContext["ContainerContext"]
    ContainerContext --> StreamContext["StreamContext"]
    StreamContext --> GenericParser["GenericParser"]
    GenericParser --> Record["Record / Structure"]
    Record --> Primitive["Primitive"]

    sub: "Sources: src/GenericParser.hpp, src/StreamContext.hpp, src/Container.hpp"
```
*Sources: src/GenericParser.hpp, src/StreamContext.hpp, src/Container.hpp()*

---

## 3. DataStream Utilities & Diagnostics

### DataStream
* **Definition**: Custom binary file input stream extending `std::ifstream` with specialized primitives for reading integers, strings, and validating offsets.
* **Code Pointer**: Defined in [src/DataStream.hpp:27-224]() and implemented in [src/DataStream.cpp]().

### sanitizeEoF
* **Definition**: A validation method on `DataStream` that asserts the parsing cursor has exactly reached the end of the stream or block, throwing an exception if unexpected trailing bytes remain.
* **Code Pointer**: [src/DataStream.hpp:60-66]() and utilized in [src/Streams/StreamCache.cpp:43]().

### printUnknownData
* **Definition**: Diagnostic helper that reads a specified number of unknown bytes and dumps them in hexadecimal format to the debug logger.
* **Code Pointer**: [src/DataStream.cpp:137-146]() and [src/DataStream.hpp:203]() (used in [src/Streams/StreamCache.cpp:52]()).

### HACKY_VALUE
* **Definition**: Annotations and temporary heuristics embedded in parser logic to handle undocumented format variations or offset alignments.
* **Code Pointer**: Referenced in various experimental parser modules.

---

## 4. Domain Data & Win32 Types

### strLst
* **Definition**: A string list data structure commonly found in library and design streams to store metadata, pin names, or property bags.
* **Code Pointer**: [src/Streams/StreamLibrary.cpp]() (implied stream structures).

### textFonts
* **Definition**: Font table structures defining typography properties for schematic and symbol text rendering.
* **Code Pointer**: [src/Streams/StreamLibrary.cpp]() (implied stream structures).

### LOGFONTA
* **Definition**: Win32 logical font structure (`tagLOGFONTA`) mirrored in the parser to decode embedded font descriptors (`lfHeight`, `lfFaceName`, etc.) from OrCAD files.
* **Code Pointer**: Defined in [src/Win32/LOGFONTA.hpp:19-128]() with a strict size assertion (`static_assert(sizeof(LOGFONTA) == 60U)`).

### ERC
* **Definition**: Electrical Rule Check objects and symbols embedded in schematics to flag unconnected pins or rule violations.
* **Code Pointer**: Defined under `StreamERC` [src/Streams/StreamERC.hpp]() (implied).

### refdes
* **Definition**: Reference designator (e.g., `U1`, `R1`, `C1`) identifying component instances within a design cache or schematic page.
* **Code Pointer**: Read and logged as `someRefDes` in [src/Streams/StreamCache.cpp:66]().

### T0xNN structures
* **Definition**: Undocumented or reverse-engineered binary block types identified by hex markers (e.g., `T0x10`, `T0x34`, `T0x35`, `T0x45`, `T0x5b`) encountered in auxiliary streams like `StreamHSObjects`.
* **Code Pointer**: Implemented across auxiliary stream parsers under [src/Streams/]().

```mermaid
graph TD
    LOGFONTA["LOGFONTA struct"] --> Win32Font["Win32 Font Properties (lfFaceName, lfHeight)"]
    refdes["refdes"] --> StreamCache["StreamCache.cpp:66"]
    ERC["ERC Objects"] --> StreamERC["StreamERC.hpp"]
    T0xNN["T0xNN Structures"] --> StreamHSObjects["StreamHSObjects.cpp"]

    sub: "Sources: src/Win32/LOGFONTA.hpp, src/Streams/StreamCache.cpp"
```
*Sources: src/Win32/LOGFONTA.hpp:19-128, src/Streams/StreamCache.cpp:66()*