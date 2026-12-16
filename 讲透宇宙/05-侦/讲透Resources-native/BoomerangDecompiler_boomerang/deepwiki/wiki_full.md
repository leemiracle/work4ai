# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Contributing.md](Contributing.md)
- [Readme.md](Readme.md)
- [cmake-scripts/boomerang-utils.cmake](cmake-scripts/boomerang-utils.cmake)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/boomerang-gui/Decompiler.cpp](src/boomerang-gui/Decompiler.cpp)
- [src/boomerang-plugins/symbol/c/parser/CMakeLists.txt](src/boomerang-plugins/symbol/c/parser/CMakeLists.txt)
- [src/boomerang/CMakeLists.txt](src/boomerang/CMakeLists.txt)
- [src/boomerang/core/Project.cpp](src/boomerang/core/Project.cpp)
- [src/boomerang/core/Project.h](src/boomerang/core/Project.h)
- [src/boomerang/frontend/CMakeLists.txt](src/boomerang/frontend/CMakeLists.txt)
- [src/boomerang/frontend/MachineInstruction.cpp](src/boomerang/frontend/MachineInstruction.cpp)
- [src/boomerang/frontend/MachineInstruction.h](src/boomerang/frontend/MachineInstruction.h)
- [src/boomerang/ssl/parser/CMakeLists.txt](src/boomerang/ssl/parser/CMakeLists.txt)
- [src/boomerang/ssl/parser/InsNameElem.cpp](src/boomerang/ssl/parser/InsNameElem.cpp)
- [src/boomerang/ssl/parser/InsNameElem.h](src/boomerang/ssl/parser/InsNameElem.h)
- [src/boomerang/ssl/parser/SSL2ParserDriver.cpp](src/boomerang/ssl/parser/SSL2ParserDriver.cpp)

</details>



## Purpose and Scope

This wiki page provides a high-level overview of the Boomerang decompiler codebase [Readme.md:1-3](). Boomerang is a general-purpose, open-source machine-code decompiler that translates binary executables into high-level C source code [Readme.md:3-8](). This document outlines the core decompilation pipeline, the repository structure, and introduces the primary subsystems. 

For deep technical details, refer to the child pages covering building and running [1.1], project lifecycle and configuration settings [1.2], and the modular plugin architecture [1.3].

Sources: [Readme.md:1-8]()

---

## What Boomerang Is

Boomerang is designed to take compiled binary executables across multiple machine architectures and file formats and reconstruct readable C source code [Readme.md:3-8](). The architecture is built around a core library (`boomerang`) that handles intermediate representation (IR), dataflow analysis, type recovery, and code generation, while isolating platform-specific logic into dynamically loaded plugins [src/boomerang/CMakeLists.txt:30-40](), [src/CMakeLists.txt:25-31]().

Currently, the decompiler supports:
- **Architectures**: Intel x86 (IA-32), PowerPC (PPC), and STMicroelectronics ST20 [Readme.md:5]().
- **File Formats**: ELF, PE (Win32), Mach-O, DOS MZ, and DOS/4GW [Readme.md:6]().
- **Output Languages**: C [Readme.md:7]().

Because Boomerang relies heavily on a plugin-based design for file loading, instruction decoding, type recovery, and code generation, its core engine remains decoupled from specific target architectures and binary formats. For details on how these plugins are structured and dynamically loaded, see [Plugin Architecture](#1.3).

Sources: [Readme.md:3-8](), [src/boomerang/CMakeLists.txt:30-40](), [src/CMakeLists.txt:25-31]()

---

## Overall Decompilation Pipeline

The decompilation process flows through a sequential pipeline managed primarily by the `Project` class [src/boomerang/core/Project.cpp:109-248]() and the `ProgDecompiler` engine [src/boomerang/core/Project.cpp:223-224](). The major stages are:
1. **Load**: Binary files are parsed by format-specific `IFileLoader` plugins to populate sections and symbols into a central `BinaryFile` and `Prog` database [src/boomerang/core/Project.cpp:109-141]().
2. **Decode**: Disassembly frontends (`IFrontEnd` / `DefaultFrontEnd`) discover entry points and traverse instructions [src/boomerang/core/Project.cpp:184-190]().
3. **Lift**: Machine instructions are translated into Register Transfer Language (RTL) statements forming low-level control flow graphs (`LowLevelCFG`) [src/boomerang/frontend/MachineInstruction.h:38-58]().
4. **Analyze**: The `ProgDecompiler` executes structural, dataflow, and SSA analyses (such as dominator trees and phi placement) on procedure representations (`UserProc`) [src/boomerang/core/Project.cpp:223-224]().
5. **Type**: Type recovery engines (`ITypeRecovery`) infer and propagate data types across expressions and assignments [src/boomerang/core/Project.cpp:77-88]().
6. **CodeGen**: Code generator plugins (`ICodeGenerator`) structure control flow and emit high-level C source code [src/boomerang/core/Project.cpp:230-248]().

Title: Pipeline Architecture and Code Mapping
```mermaid
graph TD
    BinaryFile["BinaryFile (Binary Data)"] -->|Loaded by IFileLoader| Load["Project::loadBinaryFile()"]
    Load -->|Creates Prog Database| Prog["Prog Database"]
    Prog -->|Disassembled by IFrontEnd| Decode["Project::decodeBinaryFile()"]
    Decode -->|Lifted to RTLs| IR["LowLevelCFG / IRFragments"]
    IR -->|Analyzed by ProgDecompiler| Analysis["ProgDecompiler::decompile()"]
    Analysis -->|Processed by ITypeRecovery| TypeRec["ITypeRecovery Engine"]
    TypeRec -->|Emitted by ICodeGenerator| CodeGen["Project::generateCode()"]
    
    subgraph "Code Entities"
        ProjectClass["Project (Project.cpp)"]
        DecompilerClass["ProgDecompiler (ProgDecompiler.h)"]
        CodeGenClass["ICodeGenerator (ICodeGenerator.h)"]
    end
    
    Load -.-> ProjectClass
    Analysis -.-> DecompilerClass
    CodeGen -.-> CodeGenClass
```

Sources: [src/boomerang/core/Project.cpp:77-248](), [src/boomerang/frontend/MachineInstruction.h:38-58]()

---

## Repository Layout

The codebase is organized hierarchically under the root directory, separating core engine components, parsers, user interfaces, tests, and plugins [CMakeLists.txt:56-60](), [src/CMakeLists.txt:10-31]().

- `src/boomerang/`: Core decompiler library containing subdirectories for `core/` [src/boomerang/core/Project.h](), `db/`, `decomp/`, `frontend/`, `passes/`, `ssl/`, `type/`, `util/`, and `visitor/` [src/boomerang/CMakeLists.txt:11-19]().
- `src/boomerang-cli/`: Command-line interface driver (`CommandlineDriver`) [src/CMakeLists.txt:18]().
- `src/boomerang-gui/`: Qt-based graphical user interface (`Decompiler` worker and `MainWindow`) [src/CMakeLists.txt:22](), [src/boomerang-gui/Decompiler.cpp:31-40]().
- `src/boomerang-plugins/`: Modular plugins categorized into `codegen/`, `decoder/`, `frontend/`, `loader/`, `symbol/`, and `type/` [src/CMakeLists.txt:26-31]().
- `cmake-scripts/`: Custom CMake build helper functions (e.g., `BOOMERANG_ADD_LOADER`, `BOOMERANG_ADD_CODEGEN`) [cmake-scripts/boomerang-utils.cmake:45-121]().

Title: Repository Structure and Code Entities
```mermaid
graph TD
    Root["Root Directory"] --> CMake["CMakeLists.txt"]
    Root --> Src["src/"]
    Src --> CoreLib["boomerang (Library)"]
    Src --> CLI["boomerang-cli"]
    Src --> GUI["boomerang-gui"]
    Src --> Plugins["boomerang-plugins/"]
    
    subgraph "Key Source Files"
        ProjFile["Project.cpp / Project.h"]
        GuiDecompiler["Decompiler.cpp"]
        UtilsCMake["boomerang-utils.cmake"]
    end
    
    CoreLib -.-> ProjFile
    GUI -.-> GuiDecompiler
    CMake -.-> UtilsCMake
```

Sources: [CMakeLists.txt:56-60](), [src/CMakeLists.txt:10-31](), [src/boomerang/core/Project.cpp:1-20](), [src/boomerang-gui/Decompiler.cpp:30-40](), [cmake-scripts/boomerang-utils.cmake:45-121]()

---

## Links to Child Pages

For more detailed information on specific subsystems, consult the following child pages:

- **[Getting Started: Building and Running](#1.1)** — Covers the CMake build configuration, external dependencies (Qt, Capstone, vcpkg), output directory layouts, packaging, and CI scripts [CMakeLists.txt:15-21](), [Readme.md:21-33]().
- **[Project Lifecycle and Settings](#1.2)** — Details the `Project` class driver [src/boomerang/core/Project.h:37-219](), `Settings`, `IWatcher` callback integration [src/boomerang/core/Project.h:127-175](), and startup plugin initialization.
- **[Plugin Architecture](#1.3)** — Explains the Interface Component (IFC) contracts (`IFileLoader`, `IDecoder`, `IFrontEnd`, `ICodeGenerator`, `ITypeRecovery`, `ISymbolProvider`) and dynamic loading via `PluginManager`.

Sources: [CMakeLists.txt:15-21](), [Readme.md:21-33](), [src/boomerang/core/Project.h:37-219]()

---

# Page: Getting Started: Building and Running

# Getting Started: Building and Running

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake-scripts/FindCapstone.cmake](cmake-scripts/FindCapstone.cmake)
- [cmake-scripts/boomerang-configure.cmake](cmake-scripts/boomerang-configure.cmake)
- [cmake-scripts/boomerang-dependencies.cmake](cmake-scripts/boomerang-dependencies.cmake)
- [cmake-scripts/boomerang-flags.cmake](cmake-scripts/boomerang-flags.cmake)
- [cmake-scripts/boomerang-install.cmake](cmake-scripts/boomerang-install.cmake)
- [cmake-scripts/boomerang-output.cmake](cmake-scripts/boomerang-output.cmake)
- [cmake-scripts/boomerang-pack.cmake](cmake-scripts/boomerang-pack.cmake)
- [cmake-scripts/boomerang-tests.cmake](cmake-scripts/boomerang-tests.cmake)
- [cmake-scripts/boomerang-utils.cmake](cmake-scripts/boomerang-utils.cmake)
- [cmake-scripts/boomerang-version.cmake](cmake-scripts/boomerang-version.cmake)
- [cmake-scripts/boomerang-windeployqt.cmake](cmake-scripts/boomerang-windeployqt.cmake)
- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [docs/mainpage.dox](docs/mainpage.dox)
- [scripts/apply-clang-format.sh](scripts/apply-clang-format.sh)
- [scripts/check-commit.sh](scripts/check-commit.sh)
- [scripts/clang-tidy.sh](scripts/clang-tidy.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/boomerang-cli/CMakeLists.txt](src/boomerang-cli/CMakeLists.txt)
- [src/boomerang-gui/CMakeLists.txt](src/boomerang-gui/CMakeLists.txt)
- [src/boomerang-plugins/loader/machO/MachOBinaryLoader.h](src/boomerang-plugins/loader/machO/MachOBinaryLoader.h)
- [src/boomerang-plugins/symbol/CMakeLists.txt](src/boomerang-plugins/symbol/CMakeLists.txt)
- [src/boomerang-plugins/symbol/c/parser/.gitignore](src/boomerang-plugins/symbol/c/parser/.gitignore)
- [src/boomerang-plugins/symbol/c/parser/AnsiCParser.y](src/boomerang-plugins/symbol/c/parser/AnsiCParser.y)
- [src/boomerang-plugins/symbol/c/parser/AnsiCParserDriver.cpp](src/boomerang-plugins/symbol/c/parser/AnsiCParserDriver.cpp)
- [src/boomerang-plugins/symbol/c/parser/AnsiCParserDriver.h](src/boomerang-plugins/symbol/c/parser/AnsiCParserDriver.h)
- [src/boomerang-plugins/symbol/c/parser/AnsiCScanner.l](src/boomerang-plugins/symbol/c/parser/AnsiCScanner.l)
- [src/boomerang/CMakeLists.txt](src/boomerang/CMakeLists.txt)
- [src/boomerang/frontend/CMakeLists.txt](src/boomerang/frontend/CMakeLists.txt)
- [src/boomerang/frontend/MachineInstruction.cpp](src/boomerang/frontend/MachineInstruction.cpp)
- [src/boomerang/frontend/MachineInstruction.h](src/boomerang/frontend/MachineInstruction.h)
- [src/boomerang/frontend/TargetQueue.cpp](src/boomerang/frontend/TargetQueue.cpp)
- [src/boomerang/frontend/TargetQueue.h](src/boomerang/frontend/TargetQueue.h)
- [src/boomerang/ifc/ICodeGenerator.h](src/boomerang/ifc/ICodeGenerator.h)
- [src/boomerang/ifc/IDecoder.h](src/boomerang/ifc/IDecoder.h)
- [src/boomerang/ifc/IFileLoader.h](src/boomerang/ifc/IFileLoader.h)
- [src/boomerang/ifc/IFrontEnd.h](src/boomerang/ifc/IFrontEnd.h)
- [src/boomerang/ifc/ISymbolProvider.h](src/boomerang/ifc/ISymbolProvider.h)
- [src/boomerang/ifc/ITypeRecovery.h](src/boomerang/ifc/ITypeRecovery.h)
- [src/boomerang/ssl/statements/ImplicitAssign.h](src/boomerang/ssl/statements/ImplicitAssign.h)
- [src/boomerang/ssl/statements/PhiAssign.h](src/boomerang/ssl/statements/PhiAssign.h)
- [src/boomerang/visitor/expvisitor/BadMemofFinder.cpp](src/boomerang/visitor/expvisitor/BadMemofFinder.cpp)

</details>



## Purpose and Scope
This document details the build system configuration, dependency requirements, compilation flags, plugin output layouts, packaging workflows, continuous integration (CI) pipelines, and helper script utilities for the Boomerang decompiler. It targets developers and system builders configuring the environment, compiling the core library and plugins, running test suites, and packaging the software across Linux and macOS platforms.

---

## 1. CMake Build System and Configuration
Boomerang uses CMake (version 3.8 or higher) as its primary build system [CMakeLists.txt:9](). In-source builds are explicitly blocked by checking `CMAKE_BINARY_DIR STREQUAL CMAKE_SOURCE_DIR` [CMakeLists.txt:11-13](). 

The root `CMakeLists.txt` [CMakeLists.txt:1-61]() orchestrates configuration by including modular scripts located in `cmake-scripts/`:
- `boomerang-configure.cmake`: Defines user-configurable options such as building the GUI (`BOOMERANG_BUILD_GUI`), CLI (`BOOMERANG_BUILD_CLI`), unit tests (`BOOMERANG_BUILD_UNIT_TESTS`), and regression tests (`BOOMERANG_BUILD_REGRESSION_TESTS`) [cmake-scripts/boomerang-configure.cmake:1-18](). It also detects platform endianness using `TEST_BIG_ENDIAN` [cmake-scripts/boomerang-configure.cmake:28-35]() and checks system bitness [cmake-scripts/boomerang-configure.cmake:38-47]().
- `boomerang-flags.cmake`: Enforces C++17 standards (`CMAKE_CXX_STANDARD 17`) [cmake-scripts/boomerang-flags.cmake:24-27](), sets symbol visibility to hidden (`CMAKE_CXX_VISIBILITY_PRESET hidden`) [cmake-scripts/boomerang-flags.cmake:30-31](), and configures compiler-specific warning levels and flags for GCC, Clang, and MSVC [cmake-scripts/boomerang-flags.cmake:10-106]().

```mermaid
title "CMake Configuration and Build Pipeline"

graph TD
    A["CMakeLists.txt"] -->|Includes| B["cmake-scripts/boomerang-configure.cmake"]
    A -->|Includes| C["cmake-scripts/boomerang-flags.cmake"]
    A -->|Includes| D["cmake-scripts/boomerang-dependencies.cmake"]
    A -->|Includes| E["cmake-scripts/boomerang-output.cmake"]
    B -->|Sets Options| F["BOOMERANG_BUILD_CLI & BOOMERANG_BUILD_GUI"]
    C -->|Enforces| G["C++17 Standard & Warning Flags"]
    D -->|Finds Packages| H["Qt5, Capstone, Flex, Bison"]
    E -->|Configures| I["Output Binaries & Libraries"]
```
Sources: [CMakeLists.txt:1-61](), [cmake-scripts/boomerang-configure.cmake:1-51](), [cmake-scripts/boomerang-flags.cmake:1-133]()

---

## 2. Dependencies and Environment Setup
Boomerang relies on several external libraries and build tools, which are located and validated via `cmake-scripts/boomerang-dependencies.cmake`:
- **Qt5**: Required for core containers, GUI components (`Qt5Widgets`), and unit testing (`Qt5Test`) [cmake-scripts/boomerang-dependencies.cmake:9](), [cmake-scripts/boomerang-configure.cmake:12-14]().
- **Capstone**: Requires Capstone disassembly engine version 4.0.1 or higher [cmake-scripts/boomerang-dependencies.cmake:15]().
- **Flex and Bison**: Required to generate the SSL (SLED/Machine Specification Language) scanner and parser (`boomerang-ssl2-parser`) and the C symbol provider parser (`boomerang-ansic-parser`) [cmake-scripts/boomerang-dependencies.cmake:17-18](), [src/boomerang/CMakeLists.txt:37-38]().
- **vcpkg**: Automatically detected via the `VCPKG_ROOT` environment variable to configure the toolchain file (`vcpkg.cmake`) if present [CMakeLists.txt:15-17]().

Sources: [cmake-scripts/boomerang-dependencies.cmake:1-18](), [CMakeLists.txt:15-21]()

---

## 3. Plugin Output Layout and CMake Utilities
Boomerang features a modular plugin architecture. Loaders, code generators, and type recovery engines are compiled as separate shared libraries and placed into specific subdirectories under the output directory [cmake-scripts/boomerang-utils.cmake:45-131]().

The utility functions `BOOMERANG_ADD_LOADER`, `BOOMERANG_ADD_CODEGEN`, and `BOOMERANG_ADD_TYPERECOVERY` defined in `cmake-scripts/boomerang-utils.cmake` automatically configure target properties and installation destinations [cmake-scripts/boomerang-utils.cmake:45-131]().

```mermaid
title "Plugin Directory Output Layout"

graph TD
    Root["BOOMERANG_OUTPUT_DIR"] --> Bin["bin/ (Executables: boomerang-cli, boomerang-gui)"]
    Root --> Lib["lib/boomerang/"]
    Lib --> CoreLib["boomerang (Core Shared Library)"]
    Lib --> Plugins["plugins/"]
    Plugins --> Loader["loader/ (e.g., boomerang-elfLoader.so)"]
    Plugins --> Codegen["codegen/ (e.g., boomerang-cCodegen.so)"]
    Plugins --> TypeRec["typerecovery/ (e.g., boomerang-dfaTypeRecovery.so)"]
```
Sources: [cmake-scripts/boomerang-utils.cmake:45-131]()

---

## 4. Packaging, Testing, and CI Workflows
Continuous integration is driven by GitHub Actions `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-191](), which executes multiple validation jobs:
- `check-code-formatting`: Runs `scripts/run-clang-format.py` using `clang-format-10` [.github/workflows/ci.yml:6-18]().
- `linux-gcc` and `linux-clang`: Configure CMake with unit and regression tests enabled, execute `make package` to build ZIP distributions, run unit tests via `make test` or `ctest`, and run regression checks via `make check` [.github/workflows/ci.yml:19-95]().
- `linux-unit-test-coverage` and `linux-regression-test-coverage`: Collect code coverage metrics using `lcov` and upload reports to CodeCov [.github/workflows/ci.yml:96-169]().
- `mac`: Builds and tests on macOS environments using Homebrew dependencies [.github/workflows/ci.yml:170-191]().

Sources: [.github/workflows/ci.yml:1-191]()

---

## 5. Helper Scripts and Documentation
The repository includes several administrative and quality-assurance helper scripts in the `scripts/` directory:
- `run-clang-format.py`: Validates source code formatting against style guidelines [.github/workflows/ci.yml:17]().
- `clang-tidy.sh`: Runs static analysis checks using Clang-Tidy.
- `apply-clang-format.sh`: Automatically formats source files in place.
- `check-commit.sh`: Verifies commit message conventions and formatting before pushing.

Documentation targets can be generated via the `docs/` subdirectory, utilizing Doxygen (`docs/Doxyfile.in`) to produce comprehensive API documentation [CMakeLists.txt:56]().

Sources: [CMakeLists.txt:56](), [.github/workflows/ci.yml:17]()

---

# Page: Project Lifecycle and Settings

# Project Lifecycle and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-gui/Decompiler.cpp](src/boomerang-gui/Decompiler.cpp)
- [src/boomerang/core/BoomerangAPI.cpp](src/boomerang/core/BoomerangAPI.cpp)
- [src/boomerang/core/CMakeLists.txt](src/boomerang/core/CMakeLists.txt)
- [src/boomerang/core/Project.cpp](src/boomerang/core/Project.cpp)
- [src/boomerang/core/Project.h](src/boomerang/core/Project.h)
- [src/boomerang/core/Settings.cpp](src/boomerang/core/Settings.cpp)
- [tests/unit-tests/boomerang/core/ProjectTest.cpp](tests/unit-tests/boomerang/core/ProjectTest.cpp)
- [tests/unit-tests/boomerang/core/ProjectTest.h](tests/unit-tests/boomerang/core/ProjectTest.h)

</details>



## Purpose and Scope
This page covers the top-level orchestration of the Boomerang decompiler. It details the `Project` class as the central driver managing the decompilation lifecycle, configuration via `Settings`, plugin initialization through `PluginManager`, and event notification via `IWatcher` callbacks.

---

## 1. Top-Level Driver: The `Project` Class

The `Project` class serves as the central orchestration point for loading, decoding, decompiling, and generating code from binary executables. It owns and coordinates the key subsystems of the decompiler.

### State Ownership and Management
`Project` maintains ownership of the core data structures using smart pointers (`std::unique_ptr`):
* `m_settings`: Holds paths and operational flags [src/boomerang/core/Project.h:208]().
* `m_pluginManager`: Manages dynamically loaded plugins [src/boomerang/core/Project.h:213]().
* `m_loadedBinary`: Represents the raw binary file contents and image data [src/boomerang/core/Project.h:215]().
* `m_prog`: Represents the high-level program database (`Prog`), containing modules, procedures, and globals [src/boomerang/core/Project.h:216]().
* `m_fe`: A raw pointer to the architecture-specific frontend (`IFrontEnd`) [src/boomerang/core/Project.h:218]().

### Pipeline Lifecycle Methods
The decompilation pipeline is driven sequentially through explicit methods on `Project`:
1. `loadBinaryFile(const QString &filePath)`: Locates a suitable `IFileLoader` plugin, reads the binary file into memory, constructs a `BinaryFile` object, and initializes the `Prog` and frontend [src/boomerang/core/Project.cpp:109-141]().
2. `decodeBinaryFile()`: Triggers symbol loading and recursive-descent disassembly across entry points [src/boomerang/core/Project.cpp:171-208]().
3. `decompileBinaryFile()`: Instantiates a `ProgDecompiler` and runs the core analysis passes [src/boomerang/core/Project.cpp:211-227]().
4. `generateCode(Module *module)`: Iterates over loaded `ICodeGenerator` plugins to emit source code [src/boomerang/core/Project.cpp:230-248]().

```mermaid
graph TD
    subgraph "Project Lifecycle Flow"
        A["Project::loadBinaryFile"] --> B["Project::decodeBinaryFile"]
        B --> C["Project::decompileBinaryFile"]
        C --> D["Project::generateCode"]
    end

    subgraph "Code Entities"
        A --> E["BinaryFile"]
        B --> F["Prog & IFrontEnd"]
        C --> G["UserProc & ProgDecompiler"]
        D --> H["ICodeGenerator"]
    end
```
*Sources: `src/boomerang/core/Project.h:37-219`, `src/boomerang/core/Project.cpp:109-248`*

---

## 2. Configuration Management via `Settings`

Configuration paths and global options are encapsulated in the `Settings` class [src/boomerang/core/Settings.cpp:17-53](). Upon construction, `Settings` determines default paths relative to the application directory using Qt's `QCoreApplication::applicationDirPath()` [src/boomerang/core/Settings.cpp:21-25]().

Managed directories include:
* **Working Directory (`m_workingDirectory`)**: The base directory for relative path resolution [src/boomerang/core/Settings.cpp:19]().
* **Data Directory (`m_dataDirectory`)**: Location for signature files, type definitions, and shared resources (`share/boomerang`) [src/boomerang/core/Settings.cpp:22]().
* **Plugin Directory (`m_pluginDirectory`)**: Location where loadable backend, frontend, and loader plugins reside (`lib/boomerang/plugins`) [src/boomerang/core/Settings.cpp:23]().
* **Output Directory (`m_outputDirectory`)**: Destination folder for generated source code and debug dumps (`./output`) [src/boomerang/core/Settings.cpp:24]().

```mermaid
graph TD
    subgraph "Configuration Management"
        S["Settings"] --> WD["m_workingDirectory"]
        S --> DD["m_dataDirectory"]
        S --> PD["m_pluginDirectory"]
        S --> OD["m_outputDirectory"]
    end
```
*Sources: `src/boomerang/core/Settings.cpp:17-54`*

---

## 3. Startup and Plugin Loading

At application startup, the driver initializes the plugin subsystem. The `Project` delegates plugin discovery and loading to `PluginManager` [src/boomerang/core/Project.cpp:27]().

Plugins (such as file loaders, architectures, type recovery, and code generators) are loaded dynamically from the path configured in `Settings::getPluginDirectory()` [src/boomerang/core/Settings.cpp:42-46](). For instance, the GUI front-end initializes the project and loads all available plugins before any file operations occur [src/boomerang-gui/Decompiler.cpp:31-39]().

```mermaid
graph TD
    subgraph "Startup Sequence"
        U["Application Startup"] --> P["Project::Project"]
        P --> SM["Settings Initialization"]
        P --> PM["PluginManager::loadPlugins"]
        PM --> PL["Dynamic Library Loading"]
    end
```
*Sources: `src/boomerang/core/Project.cpp:25-29`, `src/boomerang-gui/Decompiler.cpp:31-39`*

---

## 4. Observer Pattern: Watcher Callbacks (`IWatcher`)

To support user interfaces (such as the Qt GUI) and logging without tightly coupling the core engine to UI components, `Project` implements an observer pattern using `IWatcher` [src/boomerang/core/Project.h:127-174]().

UI classes or loggers register as watchers via `Project::addWatcher(IWatcher *watcher)` [src/boomerang/core/Project.h:129](). Throughout the lifecycle, `Project` triggers alert callbacks to notify observers of progress and state changes:

* **Decoding Progress**: `alertStartDecode`, `alertInstructionDecoded`, `alertBadDecode`, `alertEndDecode` [src/boomerang/core/Project.h:141-154]()
* **Procedure Lifecycle**: `alertFunctionCreated`, `alertFunctionRemoved`, `alertSignatureUpdated`, `alertFunctionDecoded` [src/boomerang/core/Project.h:131-151]()
* **Decompilation Progress**: `alertStartDecompile`, `alertProcStatusChanged`, `alertDecompiling`, `alertEndDecompile` [src/boomerang/core/Project.h:157-170]()

For example, the GUI `Decompiler` class registers itself as a watcher to receive callbacks when functions are created or removed, updating its view models accordingly [src/boomerang-gui/Decompiler.cpp:37,170-208]().

```mermaid
graph TD
    subgraph "Observer Architecture"
        PRJ["Project"] -->|"alertFunctionCreated / alertStartDecode"| W["IWatcher Interface"]
        GUI["Decompiler (GUI)"] -.->|"implements"| W
    end
```
*Sources: `src/boomerang/core/Project.h:127-174`, `src/boomerang-gui/Decompiler.cpp:37,170-208`*

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake-scripts/boomerang-utils.cmake](cmake-scripts/boomerang-utils.cmake)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/boomerang-plugins/loader/machO/MachOBinaryLoader.h](src/boomerang-plugins/loader/machO/MachOBinaryLoader.h)
- [src/boomerang-plugins/loader/st20/ST20BinaryLoader.cpp](src/boomerang-plugins/loader/st20/ST20BinaryLoader.cpp)
- [src/boomerang/CMakeLists.txt](src/boomerang/CMakeLists.txt)
- [src/boomerang/core/plugin/Plugin.cpp](src/boomerang/core/plugin/Plugin.cpp)
- [src/boomerang/core/plugin/Plugin.h](src/boomerang/core/plugin/Plugin.h)
- [src/boomerang/core/plugin/PluginHandle.cpp](src/boomerang/core/plugin/PluginHandle.cpp)
- [src/boomerang/core/plugin/PluginManager.cpp](src/boomerang/core/plugin/PluginManager.cpp)
- [src/boomerang/core/plugin/PluginManager.h](src/boomerang/core/plugin/PluginManager.h)
- [src/boomerang/frontend/CMakeLists.txt](src/boomerang/frontend/CMakeLists.txt)
- [src/boomerang/frontend/MachineInstruction.cpp](src/boomerang/frontend/MachineInstruction.cpp)
- [src/boomerang/frontend/MachineInstruction.h](src/boomerang/frontend/MachineInstruction.h)
- [src/boomerang/ifc/ICodeGenerator.h](src/boomerang/ifc/ICodeGenerator.h)
- [src/boomerang/ifc/IDecoder.h](src/boomerang/ifc/IDecoder.h)
- [src/boomerang/ifc/IFileLoader.h](src/boomerang/ifc/IFileLoader.h)
- [src/boomerang/ifc/IFrontEnd.h](src/boomerang/ifc/IFrontEnd.h)
- [src/boomerang/ifc/ISymbolProvider.h](src/boomerang/ifc/ISymbolProvider.h)
- [src/boomerang/ifc/ITypeRecovery.h](src/boomerang/ifc/ITypeRecovery.h)
- [src/boomerang/ssl/statements/ImplicitAssign.h](src/boomerang/ssl/statements/ImplicitAssign.h)
- [src/boomerang/ssl/statements/PhiAssign.h](src/boomerang/ssl/statements/PhiAssign.h)

</details>



### Purpose and Scope

The Boomerang decompiler employs a modular plugin architecture to decouple core decompiler passes, IR manipulation, and data flow analysis from platform-specific components. This allows Boomerang to support multiple binary file formats (ELF, PE, Mach-O, DOS), target architectures (x86, PowerPC, ST20), code generators, type recovery engines, and symbol providers without recompiling the core library (`libboomerang`). 

This document details the interface contracts defined in `src/boomerang/ifc/`, the dynamic loading subsystem implemented via `PluginManager` and `PluginHandle`, and the procedure for integrating new plugins into the build system.

---

## 1. Core Interface (IFC) Contracts

Boomerang defines abstract base classes (interfaces) that act as contracts between the core decompiler engine and concrete plugin implementations. All interface headers reside in `src/boomerang/ifc/`.

| Interface Name | Primary Responsibility | Source File |
|----------------|------------------------|-------------|
| `IFileLoader` | Binary file parsing, section mapping, and symbol extraction. | `[src/boomerang/ifc/IFileLoader.h:27-94]()` |
| `IDecoder` | Instruction-level disassembly and lifting to intermediate representation. | `[src/boomerang/ifc/IDecoder.h:30-64]()` |
| `IFrontEnd` | Control flow graph (CFG) construction and procedure discovery. | `[src/boomerang/ifc/IFrontEnd.h:26-75]()` |
| `ICodeGenerator` | High-level source code emission (e.g., C generation). | `[src/boomerang/ifc/ICodeGenerator.h:31-49]()` |
| `ITypeRecovery` | Data-flow-based or constraint-based type inference. | `[src/boomerang/ifc/ITypeRecovery.h]()` |
| `ISymbolProvider` | Library signature catalogues and symbol file parsing. | `[src/boomerang/ifc/ISymbolProvider.h:27-44]()` |

### Detailed Interface Specifications

*   **`IFileLoader`**: Provides methods such as `canLoad(QIODevice &data)` to score file format compatibility, `loadFromMemory(QByteArray &data)` to parse headers and map sections into a `BinaryImage`, and entry point queries (`getMainEntryPoint()`, `getEntryPoint()`) [[src/boomerang/ifc/IFileLoader.h:41-76]()].
*   **`IDecoder`**: Defines `disassembleInstruction(Address pc, ptrdiff_t delta, MachineInstruction &result)` and `liftInstruction(const MachineInstruction &insn, LiftedInstruction &lifted)` to translate raw binary streams into `RTL` statement lists [[src/boomerang/ifc/IDecoder.h:40-55]()].
*   **`IFrontEnd`**: Coordinates the disassembly process across entry points (`disassembleEntryPoints()`, `disassembleAll()`, `disassembleProc()`) and handles architecture-specific peculiarities like import thunks and return-less calls [[src/boomerang/ifc/IFrontEnd.h:41-71]()].
*   **`ICodeGenerator`**: Exposes `generateCode(const Prog *program, Module *module, UserProc *proc, bool intermixRTL)` to traverse the analyzed program database and emit textual target-language code [[src/boomerang/ifc/ICodeGenerator.h:39-48]()].
*   **`ISymbolProvider`**: Manages external symbol files and signature catalogues via `readLibraryCatalog()` and `addSymbolsFromSymbolFile()` [[src/boomerang/ifc/ISymbolProvider.h:33-40]()].

```mermaid
classDiagram
    class IFileLoader {
        <<interface>>
        +initialize(BinaryFile *file, BinarySymbolTable *symbols)
        +canLoad(QIODevice &data) int
        +loadFromMemory(QByteArray &data) bool
        +getMainEntryPoint() Address
    }
    class IDecoder {
        <<interface>>
        +disassembleInstruction(Address pc, ptrdiff_t delta, MachineInstruction &result) bool
        +liftInstruction(const MachineInstruction &insn, LiftedInstruction &lifted) bool
        +getDict() RTLInstDict
    }
    class IFrontEnd {
        <<interface>>
        +disassembleEntryPoints() bool
        +disassembleAll() bool
        +liftProc(UserProc *proc) bool
    }
    class ICodeGenerator {
        <<interface>>
        +generateCode(const Prog *program, Module *module, UserProc *proc, bool intermixRTL)
    }
    class ISymbolProvider {
        <<interface>>
        +readLibraryCatalog(const Prog *prog, const QString &fileName) bool
        +getSignatureByName(const QString &functionName) Signature
    }

    IFrontEnd --> IDecoder : "uses"
    Project --> IFileLoader : "loads via"
    Project --> IFrontEnd : "drives"
    Project --> ICodeGenerator : "invokes"
```
*Sources: `[src/boomerang/ifc/IFileLoader.h:27-94](), [src/boomerang/ifc/IDecoder.h:30-64](), [src/boomerang/ifc/IFrontEnd.h:26-75](), [src/boomerang/ifc/ICodeGenerator.h:31-49](), [src/boomerang/ifc/ISymbolProvider.h:27-44]()`*

---

## 2. Dynamic Loading Mechanism (`PluginManager` and `PluginHandle`)

Boomerang plugins are packaged as shared libraries (`.so`, `.dylib`, or `.dll`) and placed into designated subdirectories under `lib/boomerang/plugins/` (e.g., `loader/`, `codegen/`, `frontend/`, `type/`, `symbol/`) [[cmake-scripts/boomerang-utils.cmake:56-94]()].

### Core Classes for Plugin Management

*   **`PluginManager`**: Discovers, loads, and maintains the lifecycle of all available plugins. It scans the plugin directory paths relative to the application binary.
*   **`PluginHandle`**: Wraps Qt's `QLibrary` mechanism to load individual shared libraries safely, resolve entry symbols, and query plugin metadata (name, type, version, dependencies).
*   **`Plugin`**: Represents an active, loaded plugin instance inside the decompiler, providing access to the underlying interface factory functions.

```mermaid
graph TD
    A[ProjectInitialization] --> B[PluginManager]
    B -->|Scans Directory| C[PluginHandle]
    C -->|Wraps QLibrary| D[SharedLibraryFile]
    D -->|Resolves Symbols| E[PluginInstance]
    E -->|Instantiates| F[IFileLoader / IDecoder / IFrontEnd]
    
    subgraph "Code Entity Space"
    B[PluginManager.cpp]
    C[PluginHandle.cpp]
    D[QLibrary]
    E[Plugin.cpp]
    F[ConcretePluginFactories]
    end
```
*Sources: `[src/boomerang/core/plugin/PluginManager.cpp](), [src/boomerang/core/plugin/PluginHandle.cpp](), [src/boomerang/core/plugin/Plugin.cpp]()`*

---

## 3. Adding a New Plugin

To add a new plugin to Boomerang (for example, a new loader or code generator), developers follow a structured integration pattern combining C++ implementation and CMake build configuration.

### Implementation Steps

1.  **Implement the Interface**: Create a concrete class inheriting from one of the IFC base classes (e.g., `IFileLoader`).
2.  **Export Plugin Metadata**: Implement the required plugin descriptor macros and factory functions so `PluginManager` can instantiate the plugin.
3.  **Configure CMake Build**: Use Boomerang's custom CMake utility functions defined in `[cmake-scripts/boomerang-utils.cmake]()`.

### Example CMake Integration

For loader plugins, use the `BOOMERANG_ADD_LOADER` macro, which automatically configures output directories, links against `libboomerang` and Qt5, and sets up installation rules:

```cmake
BOOMERANG_ADD_LOADER(
    NAME MyCustom
    SOURCES
        MyCustomLoader.cpp
        MyCustomLoader.h
    LIBRARIES
        AdditionalLib
)
```
*Sources: `[cmake-scripts/boomerang-utils.cmake:47-79]()`*

---

# Page: Binary Loading and Program Database

# Binary Loading and Program Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-cli/Console.cpp](src/boomerang-cli/Console.cpp)
- [src/boomerang-cli/Console.h](src/boomerang-cli/Console.h)
- [src/boomerang/db/Prog.cpp](src/boomerang/db/Prog.cpp)
- [src/boomerang/db/Prog.h](src/boomerang/db/Prog.h)
- [src/boomerang/db/binary/BinaryImage.cpp](src/boomerang/db/binary/BinaryImage.cpp)
- [src/boomerang/db/binary/BinaryImage.h](src/boomerang/db/binary/BinaryImage.h)
- [src/boomerang/db/binary/BinarySection.cpp](src/boomerang/db/binary/BinarySection.cpp)
- [src/boomerang/db/binary/BinarySection.h](src/boomerang/db/binary/BinarySection.h)
- [src/boomerang/passes/early/GlobalConstReplacePass.cpp](src/boomerang/passes/early/GlobalConstReplacePass.cpp)
- [src/boomerang/util/IntervalMap.h](src/boomerang/util/IntervalMap.h)
- [src/boomerang/util/IntervalSet.h](src/boomerang/util/IntervalSet.h)
- [tests/unit-tests/boomerang/db/ProgTest.cpp](tests/unit-tests/boomerang/db/ProgTest.cpp)
- [tests/unit-tests/boomerang/db/ProgTest.h](tests/unit-tests/boomerang/db/ProgTest.h)
- [tests/unit-tests/boomerang/db/binary/BinaryImageTest.cpp](tests/unit-tests/boomerang/db/binary/BinaryImageTest.cpp)
- [tests/unit-tests/boomerang/db/binary/BinarySectionTest.cpp](tests/unit-tests/boomerang/db/binary/BinarySectionTest.cpp)
- [tests/unit-tests/boomerang/db/binary/BinarySectionTest.h](tests/unit-tests/boomerang/db/binary/BinarySectionTest.h)

</details>



## Purpose and Scope

This page provides a high-level overview of how Boomerang converts an on-disk binary executable file into a structured, in-memory program database (`Prog`). The binary loading and database construction phase bridges raw file formats (such as ELF, PE, and Mach-O) with the intermediate representation and analysis engine. 

For detailed technical descriptions, implementation specifics, and contract definitions, refer to the child pages:
- Binary Loader Plugins ([Binary Loader Plugins](#2.1))
- Binary Image, Sections and Symbols ([Binary Image, Sections and Symbols](#2.2))
- Prog, Modules, Procedures and Globals ([Prog, Modules, Procedures and Globals](#2.3))
- Signatures and Symbol Providers ([Signatures and Symbol Providers](#2.4))

```mermaid
title "Binary Loading Pipeline to Code Entities"
graph TD
    File["Binary File on Disk"] -->|loaded by| Proj["Project"]
    Proj -->|invokes| Loader["IFileLoader Implementation"]
    Loader -->|supplies sections & symbols| Img["BinaryImage"]
    Img -->|populates| DB["Prog"]
    DB -->|creates root module| Mod["Module"]
    DB -->|discovers entry points| Proc["UserProc"]
```
Sources: `src/boomerang/core/Project.h`, `src/boomerang/db/Prog.cpp:53-62`, `src/boomerang/db/binary/BinaryImage.h`

---

## 2.1 Binary Loader Plugins

Binary file formats are handled via plugins implementing the `IFileLoader` contract. These loaders parse container formats—including ELF, PE/Win32, Mach-O, DOS EXE, DOS4GW, and ST20—extracting section layouts, relocation tables, and raw symbol information into a unified data structures.

For deep technical details on loader contracts, specific format quirks, and loader test suites, see [Binary Loader Plugins](#2.1).

Sources: `src/boomerang/db/Prog.cpp:16-21`, `tests/unit-tests/boomerang/db/ProgTest.cpp:38-54`

---

## 2.2 Binary Image, Sections and Symbols

Once a file is parsed, its raw bytes and sections are wrapped in `BinaryImage` and `BinarySection` objects. Boomerang utilizes interval-based maps (`IntervalMap` and `IntervalSet`) to track memory regions, attribute ranges, and defined data areas across sparse address spaces. The `BinarySymbolTable` maintains symbol mappings used during relocation and function discovery.

For details on section management, interval lookup maps, and debug information handling, see [Binary Image, Sections and Symbols](#2.2).

```mermaid
title "Binary Image and Section Architecture"
graph TD
    Image["BinaryImage"] -->|manages collection| SectList["SectionList"]
    SectList -->|contains| Section["BinarySection"]
    Section -->|tracks via interval map| Map["IntervalMap<Address, BinarySection>"]
    Section -->|tracks defined data| Set["IntervalSet<Address>"]
```
Sources: `src/boomerang/db/binary/BinaryImage.h`, `src/boomerang/util/IntervalMap.h`, `src/boomerang/util/IntervalSet.h`

---

## 2.3 Prog, Modules, Procedures and Globals

The `Prog` class serves as the central database and coordination hub for a decompilation project. It maintains the root module, module hierarchies, the global symbol set, and the central function repository. Functions are categorized into `UserProc` instances (fully decompiled code) and `LibProc` instances (external library stubs).

For details on the `Prog` database structure, module trees, procedure hierarchies, and global variable tracking, see [Prog, Modules, Procedures and Globals](#2.3).

```mermaid
title "Program Database Entity Hierarchy"
graph TD
    Prog["Prog"] -->|owns root| RootMod["Module"]
    RootMod -->|contains sub-modules| Mod["Module"]
    Mod -->|manages functions| Func["Function"]
    Func -->|concrete instance| UserProc["UserProc"]
    Func -->|stub instance| LibProc["LibProc"]
    Prog -->|references| Image["BinaryImage"]
    Prog -->|tracks globals| Global["GlobalSet"]
```
Sources: `src/boomerang/db/Prog.h:44-116`, `src/boomerang/db/Prog.cpp:53-62`

---

## 2.4 Signatures and Symbol Providers

Procedures and library functions require type signatures to describe parameters and return values. Boomerang implements a rich `Signature` hierarchy alongside architecture-specific subclasses. Library catalogues (`data/signatures/*.h`) provide pre-defined prototypes, while symbol provider plugins and the AnsiC parser import external type and symbol definitions.

For details on signature matching, parameter definitions, library catalogues, and the C symbol provider, see [Signatures and Symbol Providers](#2.4).

Sources: `src/boomerang/db/Prog.cpp:26-30`, `src/boomerang/db/signature/Signature.h`

---

# Page: Binary Loader Plugins

# Binary Loader Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/loader/dos4gw/DOS4GWBinaryLoader.cpp](src/boomerang-plugins/loader/dos4gw/DOS4GWBinaryLoader.cpp)
- [src/boomerang-plugins/loader/dos4gw/DOS4GWBinaryLoader.h](src/boomerang-plugins/loader/dos4gw/DOS4GWBinaryLoader.h)
- [src/boomerang-plugins/loader/elf/ElfBinaryLoader.cpp](src/boomerang-plugins/loader/elf/ElfBinaryLoader.cpp)
- [src/boomerang-plugins/loader/elf/ElfBinaryLoader.h](src/boomerang-plugins/loader/elf/ElfBinaryLoader.h)
- [src/boomerang-plugins/loader/exe/ExeBinaryLoader.cpp](src/boomerang-plugins/loader/exe/ExeBinaryLoader.cpp)
- [src/boomerang-plugins/loader/exe/ExeBinaryLoader.h](src/boomerang-plugins/loader/exe/ExeBinaryLoader.h)
- [src/boomerang-plugins/loader/machO/MachOBinaryLoader.cpp](src/boomerang-plugins/loader/machO/MachOBinaryLoader.cpp)
- [src/boomerang-plugins/loader/pe/Win32BinaryLoader.cpp](src/boomerang-plugins/loader/pe/Win32BinaryLoader.cpp)
- [src/boomerang-plugins/loader/pe/Win32BinaryLoader.h](src/boomerang-plugins/loader/pe/Win32BinaryLoader.h)
- [src/boomerang-plugins/symbol/c/CSymbolProvider.h](src/boomerang-plugins/symbol/c/CSymbolProvider.h)
- [src/boomerang-plugins/type/dfa/DFATypeRecovery.h](src/boomerang-plugins/type/dfa/DFATypeRecovery.h)
- [src/boomerang/db/binary/BinaryFile.cpp](src/boomerang/db/binary/BinaryFile.cpp)
- [src/boomerang/db/binary/BinaryFile.h](src/boomerang/db/binary/BinaryFile.h)
- [tests/unit-tests/boomerang-plugins/loader/CMakeLists.txt](tests/unit-tests/boomerang-plugins/loader/CMakeLists.txt)
- [tests/unit-tests/boomerang-plugins/loader/MicroX86DisTest.h](tests/unit-tests/boomerang-plugins/loader/MicroX86DisTest.h)
- [tests/unit-tests/boomerang-plugins/loader/elf/ElfBinaryLoaderTest.cpp](tests/unit-tests/boomerang-plugins/loader/elf/ElfBinaryLoaderTest.cpp)
- [tests/unit-tests/boomerang-plugins/loader/elf/ElfBinaryLoaderTest.h](tests/unit-tests/boomerang-plugins/loader/elf/ElfBinaryLoaderTest.h)
- [tests/unit-tests/boomerang-plugins/loader/pe/Win32BinaryLoaderTest.cpp](tests/unit-tests/boomerang-plugins/loader/pe/Win32BinaryLoaderTest.cpp)
- [tests/unit-tests/boomerang-plugins/loader/pe/Win32BinaryLoaderTest.h](tests/unit-tests/boomerang-plugins/loader/pe/Win32BinaryLoaderTest.h)

</details>



## Purpose and Scope

Binary loader plugins form the initial stage of Boomerang's decompilation pipeline. Their primary responsibility is to parse raw binary files across various executable formats (ELF, PE/Win32, Mach-O, DOS EXE, DOS/4GW LE/LX, and ST20), map their sections and segments into memory, populate the `BinaryImage` and `BinarySymbolTable`, and extract critical metadata such as entry points, machine architectures, and bitness [src/boomerang/db/binary/BinaryFile.h:52-107]().

All loaders implement the `IFileLoader` contract and operate as dynamically loaded plugins managed by Boomerang's plugin architecture [src/boomerang-plugins/loader/exe/ExeBinaryLoader.h:59-107]().

Sources: `src/boomerang/db/binary/BinaryFile.h:52-107](), `src/boomerang-plugins/loader/exe/ExeBinaryLoader.h:59-107`()

---

## The `IFileLoader` Contract

The `IFileLoader` interface defines the virtual contract that every format-specific loader must satisfy. When a binary file is opened by the `Project` driver, the appropriate loader plugin is instantiated and invoked through standard lifecycle methods:

*   `initialize(BinaryFile *file, BinarySymbolTable *symbols)`: Associates the loader with the `BinaryFile` container and its symbol table, setting up initial bitness [src/boomerang-plugins/loader/exe/ExeBinaryLoader.h:66]().
*   `canLoad(QIODevice &fl)`: Inspects the raw header bytes (magic numbers) of the I/O device to determine if the loader supports the format [src/boomerang-plugins/loader/exe/ExeBinaryLoader.h:69]().
*   `loadFromMemory(QByteArray &data)`: Parses the file layout, allocates memory structures, creates sections in the `BinaryImage`, and applies relocations [src/boomerang-plugins/loader/exe/ExeBinaryLoader.h:72]().
*   `getFormat()`: Returns the specific `LoadFmt` enum value (e.g., `LoadFmt::ELF`, `LoadFmt::PE`) [src/boomerang/db/binary/BinaryFile.h:27-36]().
*   `getMachine()`: Returns the target `Machine` architecture (`Machine::X86`, `Machine::PPC`, `Machine::ST20`) [src/boomerang/db/binary/BinaryFile.h:39-46]().
*   `getEntryPoint()` and `getMainEntryPoint()`: Retrieve the raw execution entry point and resolved `main`/`WinMain`/`__CMain` function addresses [src/boomerang-plugins/loader/exe/ExeBinaryLoader.h:86-90]().

Sources: `src/boomerang/db/binary/BinaryFile.h:27-107](), `src/boomerang-plugins/loader/exe/ExeBinaryLoader.h:59-107`()

---

## Supported Binary Format Loaders

### ELF Loader (`ElfBinaryLoader`)
The ELF loader parses 32-bit and 64-bit Executable and Linkable Format files.
*   **Header Parsing**: Validates the ELF magic bytes (`\x7FELF`), class (`ELFCLASS32` / `ELFCLASS64`), and endianness (`ELFDATA2LSB` / `ELFDATA2MSB`) [src/boomerang-plugins/loader/elf/ElfBinaryLoader.cpp:111-136]().
*   **Sections & Segments**: Iterates over section headers (`Elf32_Shdr`), ignoring empty sections, and registers them into the `BinaryImage` with appropriate code/data/read-only attributes [src/boomerang-plugins/loader/elf/ElfBinaryLoader.cpp:196-201]() [src/boomerang-plugins/loader/elf/ElfBinaryLoader.h:48]().
*   **Symbols & Relocations**: Extracts symbol tables (`.symtab`, `.dynsym`) via `addSymbolsForSection` and processes procedure linkage tables (`.plt`) to identify imported functions and stubs [src/boomerang-plugins/loader/elf/ElfBinaryLoader.h:98-127]().

Sources: `src/boomerang-plugins/loader/elf/ElfBinaryLoader.h:33-160](), `src/boomerang-plugins/loader/elf/ElfBinaryLoader.cpp:58-201`()

### PE / Win32 Loader (`Win32BinaryLoader`)
Handles Windows Portable Executable (`.exe` and `.dll`) files.
*   **PE Headers**: Parses `PEHeader` and `PEObject` (section headers) starting from the DOS header offset [src/boomerang-plugins/loader/pe/Win32BinaryLoader.h:38-120]().
*   **Entry Points & Main Heuristics**: Computes the entry point via image base and entry point RVA [src/boomerang-plugins/loader/pe/Win32BinaryLoader.cpp:116-119](). If standard symbols like `main`, `_main`, or `WinMain` are absent, it executes a heuristic scan of the initial instruction stream looking for indirect calls (`FF 15`) to `exit` or Borland state machines to locate the user entry point [src/boomerang-plugins/loader/pe/Win32BinaryLoader.cpp:122-216]().

Sources: `src/boomerang-plugins/loader/pe/Win32BinaryLoader.h:38-120](), `src/boomerang-plugins/loader/pe/Win32BinaryLoader.cpp:79-216`()

### Mach-O Loader (`MachOBinaryLoader`)
Handles Apple Mach-O binaries, including universal/fat binaries.
*   **Universal Binaries**: Tests for fat magic (`0xca 0xfe 0xba 0xbe`) and extracts architecture-specific slices (e.g., i386, PPC) [src/boomerang-plugins/loader/machO/MachOBinaryLoader.cpp:111-128]().
*   **Load Commands**: Parses load commands such as `LC_SEGMENT`, segment commands, sections, symbol stubs (`S_SYMBOL_STUBS`), and Objective-C runtime metadata sections (`SECT_OBJC_SYMBOLS`, `SECT_OBJC_MODULES`) [src/boomerang-plugins/loader/machO/MachOBinaryLoader.cpp:168-213]().

Sources: `src/boomerang-plugins/loader/machO/MachOBinaryLoader.cpp:48-213`()

### DOS EXE Loader (`ExeBinaryLoader`)
Manages 16-bit DOS MZ executable files.
*   **Header & Bitness**: Validates the `MZ` signature (`0x4D 0x5A`) in `ExeHeader`, sets file bitness to 16 bits, and calculates image sizes based on page counts and paragraph headers [src/boomerang-plugins/loader/exe/ExeBinaryLoader.cpp:36-90]().
*   **Segments & Relocations**: Reconstructs initial `CS:IP` and `SS:SP` relative addresses (`m_uInitPC`, `m_uInitSP`), allocates the image buffer, creates `$HEADER` and `.text` sections, and processes relocation table entries via `applyRelocations` [src/boomerang-plugins/loader/exe/ExeBinaryLoader.cpp:113-191]() [src/boomerang-plugins/loader/exe/ExeBinaryLoader.h:23-47]().

Sources: `src/boomerang-plugins/loader/exe/ExeBinaryLoader.h:23-47](), `src/boomerang-plugins/loader/exe/ExeBinaryLoader.cpp:30-191`()

### DOS4GW Loader (`DOS4GWBinaryLoader`)
Loads 32-bit Linear Executable (LE/LX) binaries executed under DOS extenders like DOS/4GW.
*   **LE/LX Headers**: Locates and parses `LXHeader` and `LXObject` tables [src/boomerang-plugins/loader/dos4gw/DOS4GWBinaryLoader.cpp:186-231]().
*   **Main Discovery**: Resolves `main` or `__CMain` symbols, or scans the initial instruction stream for standard prologues (e.g., `sub ebp, ebp` following a call) using a micro-disassembler `microX86Dis` [src/boomerang-plugins/loader/dos4gw/DOS4GWBinaryLoader.cpp:73-172]().

Sources: `src/boomerang-plugins/loader/dos4gw/DOS4GWBinaryLoader.cpp:40-237`()

---

## Data Flow and In-Memory Database Population

When a file is loaded, the loader translates file-format specific structures into Boomerang's unified database abstractions (`BinaryImage`, `BinarySection`, and `BinarySymbolTable`).

```mermaid
graph TD
    File["DiskFile(QByteArray)"] --> Proj["Project::loadBinaryFile"]
    Proj --> BF["BinaryFile(BinaryFile.cpp)"]
    BF --> LoaderSel["IFileLoader::canLoad"]
    LoaderSel -->|Match| Loader["FormatLoader(ElfBinaryLoader/Win32BinaryLoader/etc)"]
    
    subgraph LoaderExecution ["Loader Execution Space"]
        Loader --> ParseHdr["Parse Headers & Magic"]
        ParseHdr --> CreateSec["BinaryImage::createSection"]
        ParseHdr --> AddSyms["BinarySymbolTable::addSymbol"]
        ParseHdr --> Reloc["Apply Relocations"]
    end
    
    CreateSec --> Img["BinaryImage"]
    AddSyms --> Syms["BinarySymbolTable"]
    Img --> ProgDB["Prog Database"]
    Syms --> ProgDB

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Figure 1: Binary Loading and Database Population Flow*

Sources: `src/boomerang/db/binary/BinaryFile.cpp:17-22](), `src/boomerang-plugins/loader/elf/ElfBinaryLoader.cpp:98-201`()

---

## Loader Tests and Quality Assurance

Boomerang includes comprehensive unit and regression tests for loader plugins using Qt's testing framework (`QTest`).

*   **`ElfBinaryLoaderTest`**: Verifies ELF loading by parsing sample binaries (e.g., `hello-clang4-dynamic`, `hello`), checking correctness of section counts, entry points, and section attributes like `.interp`, `.plt`, and `.text` [tests/unit-tests/boomerang-plugins/loader/elf/ElfBinaryLoaderTest.cpp:37-60]() [tests/unit-tests/boomerang-plugins/loader/elf/ElfBinaryLoaderTest.h]().
*   **Parametrized Section Tests**: Uses `QTest::addColumn` and `QTest::newRow` datasets to assert exact virtual addresses, sizes, and indices for every parsed section in Solaris/ELF test binaries [tests/unit-tests/boomerang-plugins/loader/elf/ElfBinaryLoaderTest.cpp:89-130]().

```mermaid
graph TD
    TestRunner["QTest::qExec(ElfBinaryLoaderTest)"] --> TestLoad["ElfBinaryLoaderTest::testElfLoadClang"]
    TestLoad --> ProjLoad["Project::loadBinaryFile(HELLO_CLANG4)"]
    ProjLoad --> ElfLoader["ElfBinaryLoader::loadFromMemory"]
    ElfLoader --> Assertions["QCOMPARE / QVERIFY Checks"]
    
    subgraph TestVerification ["Test Assertions"]
        Assertions --> CheckFmt["binary->getFormat() == LoadFmt::ELF"]
        Assertions --> CheckMach["binary->getMachine() == Machine::X86"]
        Assertions --> CheckEntry["binary->getEntryPoint() == Address(...)"]
        Assertions --> CheckSects["image->getNumSections() == 29"]
    end

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Figure 2: Loader Test Execution and Verification Architecture*

Sources: `tests/unit-tests/boomerang-plugins/loader/elf/ElfBinaryLoaderTest.cpp:37-130](), `tests/unit-tests/boomerang-plugins/loader/elf/ElfBinaryLoaderTest.h`()

---

# Page: Binary Image, Sections and Symbols

# Binary Image, Sections and Symbols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/db/DebugInfo.cpp](src/boomerang/db/DebugInfo.cpp)
- [src/boomerang/db/binary/BinaryImage.cpp](src/boomerang/db/binary/BinaryImage.cpp)
- [src/boomerang/db/binary/BinaryImage.h](src/boomerang/db/binary/BinaryImage.h)
- [src/boomerang/db/binary/BinarySection.cpp](src/boomerang/db/binary/BinarySection.cpp)
- [src/boomerang/db/binary/BinarySection.h](src/boomerang/db/binary/BinarySection.h)
- [src/boomerang/db/binary/BinarySymbol.cpp](src/boomerang/db/binary/BinarySymbol.cpp)
- [src/boomerang/db/binary/BinarySymbol.h](src/boomerang/db/binary/BinarySymbol.h)
- [src/boomerang/db/binary/BinarySymbolTable.cpp](src/boomerang/db/binary/BinarySymbolTable.cpp)
- [src/boomerang/db/binary/BinarySymbolTable.h](src/boomerang/db/binary/BinarySymbolTable.h)
- [src/boomerang/util/IntervalMap.h](src/boomerang/util/IntervalMap.h)
- [src/boomerang/util/IntervalSet.h](src/boomerang/util/IntervalSet.h)
- [tests/unit-tests/boomerang/db/binary/BinaryImageTest.cpp](tests/unit-tests/boomerang/db/binary/BinaryImageTest.cpp)
- [tests/unit-tests/boomerang/db/binary/BinarySectionTest.cpp](tests/unit-tests/boomerang/db/binary/BinarySectionTest.cpp)
- [tests/unit-tests/boomerang/db/binary/BinarySectionTest.h](tests/unit-tests/boomerang/db/binary/BinarySectionTest.h)

</details>



This page documents the internal architecture used by Boomerang to represent the loaded binary file's raw content, memory sections, address-to-section mappings, symbol tables, and debug information. These components provide a file-format independent abstraction layer, allowing frontends and analysis passes to query raw bytes, resolve addresses, and manage symbols regardless of whether the original file was ELF, PE, or Mach-O.

---

## 1. BinaryImage and BinarySection Architecture

The `BinaryImage` class represents the in-memory image of the loaded binary file. It owns the raw binary data (`QByteArray`) and a collection of `BinarySection` objects that partition the address space into segments such as `.text`, `.data`, `.bss`, and `.rodata`.

### Core Data Structures
- **`BinaryImage`**: Located at `[src/boomerang/db/binary/BinaryImage.h:32-131]()`, it maintains raw file bytes `m_rawData` [src/boomerang/db/binary/BinaryImage.h:124]() and an `IntervalMap` indexing sections by their source address ranges `m_sectionMap` [src/boomerang/db/binary/BinaryImage.h:130](). It provides memory-reading routines (`readNative1`, `readNative2`, `readNative4`, `readNative8`, floats, and target addresses) [src/boomerang/db/binary/BinaryImage.h:107-117]() by mapping virtual/source addresses to host pointers via section offsets [src/boomerang/db/binary/BinaryImage.cpp:39-117]().
- **`BinarySection`**: Located at `[src/boomerang/db/binary/BinarySection.h:21-79]()`, it represents a contiguous range of memory with specific permissions and attributes (code, data, bss, read-only) [src/boomerang/db/binary/BinarySection.h:37-41]().
- **`BinarySectionImpl`**: Located at `[src/boomerang/db/binary/BinarySection.cpp:18-50]()`, the PIMPL implementation container holds complex attributes like `m_hasDefinedValue` (an `IntervalSet<Address>`) and `m_attributeMap` to track which sub-ranges contain initialized data versus uninitialized BSS storage [src/boomerang/db/binary/BinarySection.cpp:48-49]().

```mermaid
graph TD
    BI["BinaryImage"] -->|owns| QBA["QByteArray m_rawData"]
    BI -->|indexes via IntervalMap| IM["IntervalMap<Address, std::unique_ptr<BinarySection>> m_sectionMap"]
    IM -->|contains| BS["BinarySection"]
    BS -->|pimpl| BSI["BinarySectionImpl"]
    BSI -->|tracks defined areas| IS["IntervalSet<Address> m_hasDefinedValue"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class BI,QBA,IM,BS,BSI,IS default;
```
*Diagram 1: Structural Relationship between BinaryImage and BinarySection code entities.*

Sources: `[src/boomerang/db/binary/BinaryImage.h:32-131](), [src/boomerang/db/binary/BinarySection.h:21-79](), [src/boomerang/db/binary/BinarySection.cpp:18-50]()`

---

## 2. Interval Maps and Sets for Address and Range Management

Boomerang heavily relies on interval-based data structures to handle overlapping or contiguous memory ranges efficiently, such as section bounds, defined data regions, and attribute ranges.

### IntervalMap and IntervalSet Classes
- **`Interval<T>`**: Represents a closed-open or closed-closed range $[lower, upper)$ of type `T`.
- **`IntervalMap<Key, Value>`**: Located at `[src/boomerang/util/IntervalMap.h:23-220](),` this template class maps `Interval<Key>` ranges to `Value` types using an underlying `std::map` [src/boomerang/util/IntervalMap.h:27](). It supports insertions [src/boomerang/util/IntervalMap.h:52](), range queries via `equalRange` [src/boomerang/util/IntervalMap.h:155](), and point lookups via `find(key)` [src/boomerang/util/IntervalMap.h:107]().
- **`IntervalSet<T>`**: Located at `[src/boomerang/util/IntervalSet.h:21-182](),` this class implements a mathematical set of intervals backed by a `std::set` [src/boomerang/util/IntervalSet.h:25](). When new intervals are inserted, `IntervalSet` automatically merges overlapping or adjacent intervals [src/boomerang/util/IntervalSet.h:50-72]().

```mermaid
graph TD
    IMap["IntervalMap<Key, Value>"] -->|stores| DataMap["std::map<Interval<Key>, Value>"]
    ISet["IntervalSet<T>"] -->|stores merged ranges| DataSet["std::set<Interval<T>>"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class IMap,ISet,DataMap,DataSet default;
```
*Diagram 2: Internal composition of interval containers.*

Sources: `[src/boomerang/util/IntervalMap.h:23-220](), [src/boomerang/util/IntervalSet.h:21-182]()`

---

## 3. BinarySymbolTable and Symbol Management

The `BinarySymbolTable` class manages symbols extracted from the binary file (such as exported functions, imported symbols, and global data labels).

### Key Classes and Operations
- **`BinarySymbolTable`**: Located at `[src/boomerang/db/binary/BinarySymbolTable.h:32-87]()`, it provides dual-index lookup capability to retrieve symbols by either memory address or symbol name without violating container invariants [src/boomerang/db/binary/BinarySymbolTable.h:26-31]().
- **Data Indexing**:
  - `m_addrIndex`: Maps `Address` to `std::shared_ptr<BinarySymbol>` [src/boomerang/db/binary/BinarySymbolTable.h:81]().
  - `m_nameIndex`: Maps `QString` to `std::shared_ptr<BinarySymbol>` for non-local symbols [src/boomerang/db/binary/BinarySymbolTable.h:84]().
  - `m_symbolList`: Maintains an ordered `std::vector<BinarySymbol *>` for iteration [src/boomerang/db/binary/BinarySymbolTable.h:34,86]().
- **Symbol Creation & Renaming**: `createSymbol` [src/boomerang/db/binary/BinarySymbolTable.cpp:37-62]() checks for existing entries by address or name, while `renameSymbol` [src/boomerang/db/binary/BinarySymbolTable.cpp:93-119]() updates name bindings safely while preventing naming collisions.

```mermaid
graph TD
    BST["BinarySymbolTable"] -->|address index| AddrMap["std::map<Address, std::shared_ptr<BinarySymbol>> m_addrIndex"]
    BST -->|name index| NameMap["std::map<QString, std::shared_ptr<BinarySymbol>> m_nameIndex"]
    BST -->|flat list| SymList["std::vector<BinarySymbol*> m_symbolList"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class BST,AddrMap,NameMap,SymList default;
```
*Diagram 3: Symbol indexing structures in BinarySymbolTable.*

Sources: `[src/boomerang/db/binary/BinarySymbolTable.h:32-87](), [src/boomerang/db/binary/BinarySymbolTable.cpp:18-119]()`

---

## 4. DebugInfo Integration and Native Type/Symbol Extraction

When compiling and analyzing PE/Win32 binaries on Windows platforms, Boomerang integrates with the platform's `dbghelp` debugging library to extract rich type information, function parameters, and local variables.

### Implementation and Data Flow
- **Windows `dbghelp` Integration**: Located in `[src/boomerang/db/DebugInfo.cpp:31-214]()`, conditional compilation enables symbol and type traversal via APIs such as `SymGetTypeInfo` [src/boomerang/db/DebugInfo.cpp:53]().
- **Type Reconstruction**: `makeUDT` [src/boomerang/db/DebugInfo.cpp:48-96]() recursively walks User Defined Types (structures and unions), extracting member names, offsets, and nested types to construct Boomerang `CompoundType` instances [src/boomerang/db/DebugInfo.cpp:89]().
- **Local and Parameter Binding**: The `addSymbol` callback function [src/boomerang/db/DebugInfo.cpp:181-212]() inspects `SYMBOL_INFO` flags (`SYMFLAG_PARAMETER`, `SYMFLAG_LOCAL`, `SYMFLAG_REGREL`) [src/boomerang/db/DebugInfo.cpp:185,201]() and registers parameters and stack/register-relative local variables directly into `UserProc` and `Signature` instances [src/boomerang/db/DebugInfo.cpp:190,208]().

```mermaid
graph TD
    DI["DebugInfo::addSymbol"] -->|queries symInfo flags| Flags{SYMFLAG}
    Flags -->|SYMFLAG_PARAMETER| AddParam["proc->getSignature()->addParameter(...)"]
    Flags -->|SYMFLAG_LOCAL| AddLocal["uproc->addLocal(...)"]
    DI -->|calls recursively| MakeUDT["makeUDT / typeFromDebugInfo"]
    MakeUDT -->|builds| CType["CompoundType / NamedType"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class DI,Flags,AddParam,AddLocal,MakeUDT,CType default;
```
*Diagram 4: Data flow of debug information extraction into Boomerang procedure databases.*

Sources: `[src/boomerang/db/DebugInfo.cpp:31-214]()`

---

# Page: Prog, Modules, Procedures and Globals

# Prog, Modules, Procedures and Globals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-cli/Console.cpp](src/boomerang-cli/Console.cpp)
- [src/boomerang-cli/Console.h](src/boomerang-cli/Console.h)
- [src/boomerang/db/Global.cpp](src/boomerang/db/Global.cpp)
- [src/boomerang/db/Global.h](src/boomerang/db/Global.h)
- [src/boomerang/db/Prog.cpp](src/boomerang/db/Prog.cpp)
- [src/boomerang/db/Prog.h](src/boomerang/db/Prog.h)
- [src/boomerang/db/module/Class.cpp](src/boomerang/db/module/Class.cpp)
- [src/boomerang/db/module/Class.h](src/boomerang/db/module/Class.h)
- [src/boomerang/db/module/Module.cpp](src/boomerang/db/module/Module.cpp)
- [src/boomerang/db/module/Module.h](src/boomerang/db/module/Module.h)
- [src/boomerang/db/module/ModuleFactory.cpp](src/boomerang/db/module/ModuleFactory.cpp)
- [src/boomerang/db/module/ModuleFactory.h](src/boomerang/db/module/ModuleFactory.h)
- [src/boomerang/db/proc/LibProc.cpp](src/boomerang/db/proc/LibProc.cpp)
- [src/boomerang/db/proc/LibProc.h](src/boomerang/db/proc/LibProc.h)
- [src/boomerang/db/proc/Proc.cpp](src/boomerang/db/proc/Proc.cpp)
- [src/boomerang/db/proc/Proc.h](src/boomerang/db/proc/Proc.h)
- [src/boomerang/passes/early/GlobalConstReplacePass.cpp](src/boomerang/passes/early/GlobalConstReplacePass.cpp)
- [src/boomerang/type/CMakeLists.txt](src/boomerang/type/CMakeLists.txt)
- [src/boomerang/type/DataIntervalMap.cpp](src/boomerang/type/DataIntervalMap.cpp)
- [src/boomerang/type/DataIntervalMap.h](src/boomerang/type/DataIntervalMap.h)
- [tests/unit-tests/boomerang/db/GlobalTest.cpp](tests/unit-tests/boomerang/db/GlobalTest.cpp)
- [tests/unit-tests/boomerang/db/GlobalTest.h](tests/unit-tests/boomerang/db/GlobalTest.h)
- [tests/unit-tests/boomerang/db/ProgTest.cpp](tests/unit-tests/boomerang/db/ProgTest.cpp)
- [tests/unit-tests/boomerang/db/ProgTest.h](tests/unit-tests/boomerang/db/ProgTest.h)
- [tests/unit-tests/boomerang/db/proc/LibProcTest.cpp](tests/unit-tests/boomerang/db/proc/LibProcTest.cpp)
- [tests/unit-tests/boomerang/db/proc/LibProcTest.h](tests/unit-tests/boomerang/db/proc/LibProcTest.h)

</details>



## Purpose and Scope

This page details the structural database core of the Boomerang decompiler. The `Prog` class serves as the central database coordinating the entire decompilation state, maintaining binary file references, control flow graphs, global variables, and the hierarchical module and procedure trees. We examine the container classes (`Prog`, `Module`), the procedure hierarchy (`Function`, `UserProc`, `LibProc`), and global variable management backed by `DataIntervalMap`.

Sources: `[src/boomerang/db/Prog.h:44-188]()`, `[src/boomerang/db/Prog.cpp:53-62]()`

---

## Prog as the Central Database

The `Prog` class acts as the top-level repository for all program-wide analysis information. When a binary file is loaded via the project driver, `Prog` instantiates its root module, initializes a `LowLevelCFG`, and maintains collections of global variables, symbols, and entry points.

### Key Responsibilities and Data Structures
- **Binary Interface**: Maintains a pointer to the loaded `BinaryFile` object [src/boomerang/db/Prog.h:74-75] and provides address-to-symbol resolution.
- **CFG Management**: Owns the program-wide low-level control flow graph via `LowLevelCFG` [src/boomerang/db/Prog.h:77-78].
- **Function Lookups**: Provides helper methods like `getOrCreateFunction(Address)` and `getOrCreateLibraryProc(const QString &)` to retrieve or construct procedure entries on demand [src/boomerang/db/Prog.h:125-128].
- **Constants and Globals**: Manages string constants, float constants, and global variables [src/boomerang/db/Prog.h:169-174].

### Prog Database Entity Relationship

```mermaid
classDiagram
    direction TB
    class Prog {
        +QString m_name
        +Project *m_project
        +BinaryFile *m_binaryFile
        +LowLevelCFG *m_cfg
        +Module *m_rootModule
        +ModuleList m_moduleList
        +getOrCreateFunction(Address) Function*
        +getOrCreateLibraryProc(QString) LibProc*
        +getSectionByAddr(Address) BinarySection*
    }
    class Module {
        +QString m_name
        +Module *m_parent
        +FunctionList m_functionList
        +createFunction(QString, Address, bool) Function*
    }
    class Function {
        +Address m_entryAddress
        +Signature m_signature
        +CallerSet m_callers
        +getName() QString
    }
    class UserProc {
        +ProcCFG *m_cfg
        +ProcStatus m_status
    }
    class LibProc {
        +isLib() bool
    }
    class Global {
        +SharedType m_type
        +Address m_addr
        +QString m_name
        +getInitialValue() SharedExp
    }

    Prog --> Module : "m_rootModule / m_moduleList"
    Module --> Function : "m_functionList"
    Function <|-- UserProc
    Function <|-- LibProc
    Prog --> Global : "contains global set"
```
Sources: `[src/boomerang/db/Prog.h:44-188]`, `[src/boomerang/db/Prog.cpp:53-62]()`

---

## Module Tree

Functions and subordinate namespaces in Boomerang are organized into a tree of `Module` instances (`[src/boomerang/db/module/Module.h]()`). The root module is created automatically by `Prog` using the program's name [src/boomerang/db/Prog.cpp:60-61].

### Module Operations
- **Creation**: Sub-modules can be added hierarchically using `Prog::createModule(const QString &name, Module *parent, const IModuleFactory &modFactory)` [src/boomerang/db/Prog.h:88-89].
- **Lookup**: Modules are searched via `Prog::findModule(const QString &name)` [src/boomerang/db/Prog.h:102-103].
- **Location Mapping**: Modules map entry addresses to their corresponding `Function` instances for fast O(1) or O(log N) lookups.

### Module Hierarchy Structure

```mermaid
graph TD
    Prog["Prog: 'hello'"] --> RootMod["Module: 'hello' (Root)"]
    RootMod --> SubMod1["Module: 'io_subs'"]
    RootMod --> SubMod2["Module: 'math_subs'"]
    SubMod1 --> Proc1["LibProc: 'printf'"]
    SubMod2 --> Proc2["UserProc: 'proc_0x08048400'"]
```
Sources: `[src/boomerang/db/Prog.h:80-108]`, `[src/boomerang/db/Prog.cpp:88-146]()`

---

## Procedure Hierarchy: Function, UserProc, and LibProc

Procedures are represented by an abstract base class `Function` (`[src/boomerang/db/proc/Proc.h]`), which branches into two concrete implementations: `UserProc` for decompiled application code, and `LibProc` for external library stubs.

### Function Base Class
`Function` stores the procedure entry address, signature (`Signature`), the containing `Module`, and a set of caller `CallStatement` references (`m_callers`) [src/boomerang/db/proc/Proc.h:104-120].

### UserProc vs. LibProc
- **`UserProc`**: Represents procedures whose binary instructions are available, decoded, lifted into RTLs, converted to SSA form, and optimized. It manages its own `ProcCFG`, local variables, parameters, and decompilation status (`ProcStatus`) (`[src/boomerang/db/proc/UserProc.h]()`).
- **`LibProc`**: Represents imported or library functions where internal CFG analysis is omitted. Its behavior is strictly governed by its `Signature` and library catalogues (`[src/boomerang/db/proc/LibProc.cpp:33-68]()`). `LibProc::isNoReturn()` checks signature flags and frontend heuristics to determine if a call terminates control flow [src/boomerang/db/proc/LibProc.cpp:39-49].

### Procedure Inheritance Hierarchy

```mermaid
classDiagram
    direction BT
    class Function {
        <<abstract>>
        #Address m_entryAddress
        #std::shared_ptr~Signature~ m_signature
        +getEntryAddress() Address
        +getSignature() Signature
        +virtual isLib() bool*
        +virtual isNoData() bool*
    }
    class UserProc {
        +ProcCFG *m_cfg
        +ProcStatus m_status
        +isLib() bool
    }
    class LibProc {
        +isLib() bool
        +isNoReturn() bool
        +getProven(SharedExp) SharedExp
    }

    Function <|-- UserProc : "analyzed code"
    Function <|-- LibProc : "external stub"
```
Sources: `[src/boomerang/db/proc/Proc.h:32-120]`, `[src/boomerang/db/proc/LibProc.cpp:33-68]()`

---

## Globals and DataIntervalMap

Global variables are tracked across the binary memory image via the `Global` class (`[src/boomerang/db/Global.h]()`) and queried using interval maps (`[src/boomerang/type/DataIntervalMap.h]()`).

### Global Class Implementation
A `Global` object encapsulates a global variable's memory address (`m_addr`), its data type (`m_type`), its assigned name (`m_name`), and a pointer to the parent `Prog` instance [src/boomerang/db/Global.cpp:30-38]. 

- **Initial Value Retrieval**: `Global::getInitialValue()` reads the initial data from the underlying binary sections (`BinarySection`, `BinaryImage`) [src/boomerang/db/Global.cpp:47-60]. It recursively parses pointers, compounds (structs), arrays, integers, and floating-point values based on the variable's `SharedType` definition [src/boomerang/db/Global.cpp:63-212].
- **DataIntervalMap**: Used to map address intervals to types and global structures, ensuring efficient range queries when determining whether an arbitrary memory reference points to a known global variable.

### Global Resolution and Initial Value Flow

```mermaid
sequenceDiagram
    participant Analysis as Decompiler Pass
    participant Prog as Prog
    participant Global as Global
    participant Image as BinaryImage

    Analysis->>Prog: createGlobal(Address, Type)
    Prog->>Global: new Global(type, addr, name, prog)
    Analysis->>Global: getInitialValue()
    Global->>Prog: getSectionByAddr(m_addr)
    Global->>Image: readNative4 / readNativeFloat / readString
    Image-->>Global: raw memory / constant data
    Global-->>Analysis: SharedExp initial value tree (Const / Binary opList)
```
Sources: `[src/boomerang/db/Global.h]`, `[src/boomerang/db/Global.cpp:30-120]`, `[src/boomerang/type/DataIntervalMap.h]()`

---

# Page: Signatures and Symbol Providers

# Signatures and Symbol Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/signatures/common.hs](data/signatures/common.hs)
- [data/signatures/misc.h](data/signatures/misc.h)
- [data/signatures/posix/arpa/inet.h](data/signatures/posix/arpa/inet.h)
- [data/signatures/posix/nl_types.h](data/signatures/posix/nl_types.h)
- [data/signatures/posix/stdio.h](data/signatures/posix/stdio.h)
- [data/signatures/posix/stdlib.h](data/signatures/posix/stdlib.h)
- [data/signatures/posix/string.h](data/signatures/posix/string.h)
- [data/signatures/posix/stropts.h](data/signatures/posix/stropts.h)
- [data/signatures/posix/sys/times.h](data/signatures/posix/sys/times.h)
- [data/signatures/posix/sys/wait.h](data/signatures/posix/sys/wait.h)
- [data/signatures/socket.h](data/signatures/socket.h)
- [data/signatures/stdlib/signal.h](data/signatures/stdlib/signal.h)
- [data/signatures/stdlib/stdio.h](data/signatures/stdlib/stdio.h)
- [data/signatures/stdlib/stdlib.h](data/signatures/stdlib/stdlib.h)
- [data/signatures/stdlib/string.h](data/signatures/stdlib/string.h)
- [data/signatures/stdlib/time.h](data/signatures/stdlib/time.h)
- [src/boomerang-plugins/symbol/c/CSymbolProvider.cpp](src/boomerang-plugins/symbol/c/CSymbolProvider.cpp)
- [src/boomerang/db/signature/PPCSignature.cpp](src/boomerang/db/signature/PPCSignature.cpp)
- [src/boomerang/db/signature/PPCSignature.h](src/boomerang/db/signature/PPCSignature.h)
- [src/boomerang/db/signature/Parameter.cpp](src/boomerang/db/signature/Parameter.cpp)
- [src/boomerang/db/signature/Parameter.h](src/boomerang/db/signature/Parameter.h)
- [src/boomerang/db/signature/Return.cpp](src/boomerang/db/signature/Return.cpp)
- [src/boomerang/db/signature/Return.h](src/boomerang/db/signature/Return.h)
- [src/boomerang/db/signature/ST20Signature.cpp](src/boomerang/db/signature/ST20Signature.cpp)
- [src/boomerang/db/signature/ST20Signature.h](src/boomerang/db/signature/ST20Signature.h)
- [src/boomerang/db/signature/Signature.cpp](src/boomerang/db/signature/Signature.cpp)
- [src/boomerang/db/signature/Signature.h](src/boomerang/db/signature/Signature.h)
- [src/boomerang/db/signature/Win32Signature.cpp](src/boomerang/db/signature/Win32Signature.cpp)
- [src/boomerang/db/signature/Win32Signature.h](src/boomerang/db/signature/Win32Signature.h)
- [tests/regression-tests/expected-outputs/OSX/o4/ifthen/ifthen/ifthen.c](tests/regression-tests/expected-outputs/OSX/o4/ifthen/ifthen/ifthen.c)
- [tests/regression-tests/expected-outputs/OSX/o4/loop/loop/loop.c](tests/regression-tests/expected-outputs/OSX/o4/loop/loop/loop.c)
- [tests/regression-tests/expected-outputs/ppc/o4/ifthen/ifthen/ifthen.c](tests/regression-tests/expected-outputs/ppc/o4/ifthen/ifthen/ifthen.c)
- [tests/regression-tests/expected-outputs/ppc/o4/loop/loop/loop.c](tests/regression-tests/expected-outputs/ppc/o4/loop/loop/loop.c)
- [tests/regression-tests/expected-outputs/ppc/o4/sumarray/sumarray/sumarray.c](tests/regression-tests/expected-outputs/ppc/o4/sumarray/sumarray/sumarray.c)
- [tests/unit-tests/boomerang/db/signature/SignatureTest.cpp](tests/unit-tests/boomerang/db/signature/SignatureTest.cpp)
- [tests/unit-tests/boomerang/db/signature/SignatureTest.h](tests/unit-tests/boomerang/db/signature/SignatureTest.h)

</details>



## Purpose and Scope
This section covers how Boomerang models function interfaces through the `Signature` class and its architecture-specific subclasses (`Win32Signature`, `PPCSignature`, `ST20Signature`), parameter and return value management, library signature catalogues (`data/signatures/*.h`), and the C symbol provider plugin (`CSymbolProvider`) combined with the `AnsiCParserDriver`. These components allow the decompiler to understand calling conventions, handle external or library function prototypes, and map user-defined symbols onto procedures and globals in the program database (`Prog`).

---

## 1. The `Signature` Class and Architecture-Specific Subclasses

The base class `Signature` defines the interface for a function's calling convention, parameters, and return values [src/boomerang/db/signature/Signature.h:39-177](). It tracks whether a signature is unknown (`m_unknown`), forced by analysis or user input (`m_forced`), or uses variable arguments (`m_ellipsis`) [src/boomerang/db/signature/Signature.cpp:37-41]().

Architecture-specific subclasses inherit from `Signature` to implement calling-convention rules, such as stack offsets for parameters, return registers, and preservation rules (callee-save vs. caller-save registers).

Title: Signature Class Hierarchy and Subclasses
```mermaid
graph TD
    Signature["Signature (src/boomerang/db/signature/Signature.h)"] --> Win32Signature["Win32Signature (src/boomerang/db/signature/Win32Signature.h)"]
    Signature --> PPCSignature["PPCSignature (src/boomerang/db/signature/PPCSignature.h)"]
    Signature --> ST20Signature["ST20Signature (src/boomerang/db/signature/ST20Signature.h)"]
    Win32Signature --> Win32TcSignature["Win32TcSignature (src/boomerang/db/signature/Win32Signature.h)"]

    subgraph "Behaviors"
        Win32Signature -->|__stdcall| Win32Args["ESP-based arguments & EAX return"]
        Win32TcSignature -->|__thiscall| Win32TcArgs["ECX 'this' pointer + ESP arguments"]
        PPCSignature -->|Standard C| PPCArgs["G3-G10 registers & stack at SP+8"]
        ST20Signature -->|Standard C| ST20Args["A/B/C registers & stack at SP+4"]
    end
```
Sources: [src/boomerang/db/signature/Signature.h:39-177](), [src/boomerang/db/signature/Win32Signature.h:17-96](), [src/boomerang/db/signature/PPCSignature.h:17-70]()

- **`Signature`**: Core container providing generic manipulation of parameter vectors (`m_params`) and return vectors (`m_returns`) [src/boomerang/db/signature/Signature.cpp:37-68](). Supports equality comparisons, cloning, and name management [src/boomerang/db/signature/Signature.h:53-143]().
- **`Win32Signature`**: Implements the `__stdcall` calling convention for x86 Win32 binaries [src/boomerang/db/signature/Win32Signature.h:23-69](). Return values are placed in `%eax` (or `%st0` for floats) [src/boomerang/db/signature/Win32Signature.cpp:121-137](), and arguments are retrieved relative to `%esp` [src/boomerang/db/signature/Win32Signature.cpp:147-161]().
- **`Win32TcSignature`**: Implements `__thiscall` where the first parameter (`this`) is passed in `%ecx` [src/boomerang/db/signature/Win32Signature.h:77-95]() and remaining parameters are on the stack [src/boomerang/db/signature/Win32Signature.cpp:164-184]().
- **`PPCSignature`**: Implements the PowerPC standard C calling convention [src/boomerang/db/signature/PPCSignature.h:17-70](). Parameters 0-7 use general-purpose registers `%r3`-`%r10`, while subsequent parameters use the stack at `%r1 + 8` [src/boomerang/db/signature/PPCSignature.cpp:56-75]().
- **`ST20Signature`**: Implements calling conventions for the ST20 architecture, storing return values in register `%c` or `%a` and stack-based arguments at `%sp + 4` [src/boomerang/db/signature/ST20Signature.cpp:21-102]().

---

## 2. Parameter and Return Representation

A function signature manages its data exchange through `Parameter` and `Return` wrapper objects.

- **`Parameter`**: Associates a parameter name (e.g., `param0`, `this`), a `SharedType` (e.g., `IntegerType`, `PointerType`), a binding expression (`SharedExp`, typically a register or memory location), and optional bounds (`boundMax`) [src/boomerang/db/signature/Signature.cpp:139-165]().
- **`Return`**: Manages the expression returned by the procedure (such as `%eax` or a memory location) along with its associated data type [src/boomerang/db/signature/Signature.cpp:86-88]().

Methods on `Signature` such as `addParameter()`, `removeParameter()`, `addReturn()`, and `setParamType()` modify these collections while ensuring name uniqueness and type consistency [src/boomerang/db/signature/Signature.cpp:133-210]().

Sources: [src/boomerang/db/signature/Signature.cpp:37-251](), [src/boomerang/db/signature/Signature.h:84-143]()

---

## 3. Library Catalogues (`data/signatures/*.h`)

Boomerang ships with a comprehensive set of standard library header catalogues and header files located in the `data/signatures/` directory. These catalogues inform the decompiler about standard library functions (such as `malloc`, `printf`, `strcpy`) and their expected signatures.

- **`data/signatures/common.hs`**: Acts as a catalogue index listing groups of standard C, POSIX, and platform-specific headers [data/signatures/common.hs:1-95]().
- **Header Files (`data/signatures/stdlib/stdlib.h`, `data/signatures/posix/stdio.h`, etc.)**: Contain standard C declarations parsed by Boomerang to pre-populate library procedure signatures [data/signatures/stdlib/stdlib.h:1-79](), [data/signatures/posix/stdio.h:1-65]().

Title: Library Catalog Processing Flow
```mermaid
graph TD
    CommonHS["common.hs (data/signatures/common.hs)"] -->|Lists headers| CSymbolProvider["CSymbolProvider (CSymbolProvider.cpp)"]
    StdlibH["stdlib.h (data/signatures/stdlib/stdlib.h)"] -->|Parsed by| AnsiCParser["AnsiCParserDriver"]
    CSymbolProvider -->|readLibrarySignatures| AnsiCParser
    AnsiCParser -->|Produces Signatures| ProgDatabase["Prog Database (Prog.h)"]
```
Sources: [data/signatures/common.hs:1-15](), [data/signatures/stdlib/stdlib.h:1-79](), [src/boomerang-plugins/symbol/c/CSymbolProvider.cpp:34-94]()

---

## 4. C Symbol Provider Plugin and AnsiC Parser

The C symbol provider plugin (`CSymbolProvider`) implements the `ISymbolProvider` interface [src/boomerang-plugins/symbol/c/CSymbolProvider.cpp:28-31]() to read library catalogues, signature files, and custom symbol files.

- **`CSymbolProvider::readLibraryCatalog()`**: Opens a catalogue file (like `common.hs`), parses paths line by line, resolves relative paths, and delegates to `readLibrarySignatures()` [src/boomerang-plugins/symbol/c/CSymbolProvider.cpp:34-76]().
- **`CSymbolProvider::readLibrarySignatures()`**: Invokes `AnsiCParserDriver` to parse header files into C declarations, storing the resulting `Signature` instances in `m_librarySignatures` [src/boomerang-plugins/symbol/c/CSymbolProvider.cpp:79-94]().
- **`CSymbolProvider::addSymbolsFromSymbolFile()`**: Parses user-supplied symbol definition files, creating functions within modules (`prog->getOrInsertModuleForSymbol()`), assigning forced signatures where appropriate, or creating global variables [src/boomerang-plugins/symbol/c/CSymbolProvider.cpp:97-135]().

Sources: [src/boomerang-plugins/symbol/c/CSymbolProvider.cpp:28-146]()

---

# Page: Frontend: Disassembly and Lifting

# Frontend: Disassembly and Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/ssl/ppc.ssl](data/ssl/ppc.ssl)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.cpp](src/boomerang-plugins/decoder/st20/ST20Decoder.cpp)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.h](src/boomerang-plugins/decoder/st20/ST20Decoder.h)
- [src/boomerang/db/LowLevelCFG.cpp](src/boomerang/db/LowLevelCFG.cpp)
- [src/boomerang/db/LowLevelCFG.h](src/boomerang/db/LowLevelCFG.h)
- [src/boomerang/frontend/DefaultFrontEnd.cpp](src/boomerang/frontend/DefaultFrontEnd.cpp)
- [src/boomerang/frontend/DefaultFrontEnd.h](src/boomerang/frontend/DefaultFrontEnd.h)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h)
- [tests/unit-tests/boomerang/db/LowLevelCFGTest.cpp](tests/unit-tests/boomerang/db/LowLevelCFGTest.cpp)
- [tests/unit-tests/boomerang/db/LowLevelCFGTest.h](tests/unit-tests/boomerang/db/LowLevelCFGTest.h)

</details>



The purpose of this section is to provide an overview of Boomerang's frontend stage, which bridges raw binary machine code and the decompiler's intermediate register transfer language (RTL). The frontend handles binary disassembly, instruction decoding via machine-specific decoders or Capstone bindings, architectural translation using the Semantic Specification Language (SSL) dictionary, and low-level control flow graph (`LowLevelCFG`) construction.

As a parent page, this document provides a high-level architectural summary. For in-depth technical breakdowns, consult the linked child sections.

Sources: `src/boomerang/frontend/DefaultFrontEnd.cpp:42-48` [()](src/boomerang/frontend/DefaultFrontEnd.cpp:42-48), `src/boomerang/frontend/DefaultFrontEnd.h:37-43` [()](src/boomerang/frontend/DefaultFrontEnd.h:37-43)

```mermaid
graph TD
    subcode ["Natural/Code Space Mapping"]
    BinaryFile["Binary Image / BinaryFile"] -->|Disassemble| TargetQueue["TargetQueue & DefaultFrontEnd"]
    TargetQueue -->|MachineInstruction| IDecoder["IDecoder Plugins (CapstonePPCDecoder, CapstoneX86Decoder, ST20Decoder)"]
    IDecoder -->|Lift / RTLInstDict| RTL["RTL & LiftedInstruction"]
    RTL -->|Build CFG| LowLevelCFG["LowLevelCFG & BasicBlock"]
```
Sources: `src/boomerang/frontend/DefaultFrontEnd.cpp:42-230` [()](src/boomerang/frontend/DefaultFrontEnd.cpp:42-230), `src/boomerang/db/LowLevelCFG.h:34-47` [()](src/boomerang/db/LowLevelCFG.h:34-47)

---

## 3.1 DefaultFrontEnd and Target Discovery

The `DefaultFrontEnd` class serves as the default implementation for source-independent frontend operations [src/boomerang/frontend/DefaultFrontEnd.h:37-43](). It manages entry point discovery, recursive-descent disassembly using a `TargetQueue`, and the translation of basic blocks into low-level control flow graphs (`LowLevelCFG`).

For details on how procedures are lifted into `IRFragment` structures, how thunks and imports are processed, and how recursive-descent traversal populates basic blocks, see [DefaultFrontEnd and Target Discovery](#3.1).

Sources: `src/boomerang/frontend/DefaultFrontEnd.cpp:69-229` [()](src/boomerang/frontend/DefaultFrontEnd.cpp:69-229), `src/boomerang/frontend/DefaultFrontEnd.h:37-43` [()](src/boomerang/frontend/DefaultFrontEnd.h:37-43)

---

## 3.2 Instruction Decoders

Boomerang models decoded instructions through the `MachineInstruction` and `MIGroup` structures. Instruction decoders translate architecture-specific byte streams into internal representations. The decompiler supports both general-purpose decoding via libcapstone (such as `CapstoneX86Decoder` and `CapstonePPCDecoder`) and hand-written decoders (such as `ST20Decoder`).

For details on the decoder model, Capstone integration, register mapping, and decoder test suites, see [Instruction Decoders](#3.2).

Sources: `src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:86-90` [()](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:86-90), `src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp:134-136` [()](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp:134-136), `src/boomerang-plugins/decoder/st20/ST20Decoder.cpp:65-83` [()](src/boomerang-plugins/decoder/st20/ST20Decoder.cpp:65-83)

---

## 3.3 Architecture Frontend Plugins

Architectural frontends specialize the decoding and lifting pipeline for specific target instruction set architectures (ISAs). Classes like `X86FrontEnd` (incorporating helpers like `StringInstructionProcessor`), `PPCFrontEnd`, and `ST20FrontEnd` handle architecture-specific calling conventions, helper functions, and jump preprocessing.

For details on architecture-specific specializations and their respective verification tests, see [Architecture Frontend Plugins](#3.3).

Sources: `src/boomerang/frontend/DefaultFrontEnd.cpp:184-210` [()](src/boomerang/frontend/DefaultFrontEnd.cpp:184-210)

---

## 3.4 SSL Machine Specification Language

The Semantic Specification Language (SSL) defines machine instruction semantics, register sets, and bit-level representations through text files (`.ssl`) located in the data directory (e.g., `data/ssl/ppc.ssl`). Boomerang parses these specifications using a Flex/Bison scanner and parser into an `RTLInstDict` dictionary containing instruction templates, name tables (`InsNameElem`/`Table`), and register databases (`RegDB`).

For details on SSL syntax, parsing, instruction templates, and the register model, see [SSL Machine Specification Language](#3.4).

Sources: `data/ssl/ppc.ssl:1-46` [()](data/ssl/ppc.ssl:1-46), `src/boomerang-plugins/decoder/st20/ST20Decoder.h:15-79` [()](src/boomerang-plugins/decoder/st20/ST20Decoder.h:15-79)

---

```mermaid
graph TD
    subgraph FrontendPipeline ["Frontend Dataflow Pipeline"]
        DFE["DefaultFrontEnd"] -->|Disassemble| TQ["TargetQueue"]
        TQ -->|Address| DEC["IDecoder Implementation"]
        DEC -->|MachineInstruction| LIFT["LiftedInstruction"]
        LIFT -->|RTL & StmtList| LLCFG["LowLevelCFG"]
        LLCFG -->|BasicBlock Collections| PROC["UserProc / IRFragment"]
    end
```
Sources: `src/boomerang/frontend/DefaultFrontEnd.cpp:213-230` [()](src/boomerang/frontend/DefaultFrontEnd.cpp:213-230), `src/boomerang/frontend/DefaultFrontEnd.h:170-185` [()](src/boomerang/frontend/DefaultFrontEnd.h:170-185), `src/boomerang/db/LowLevelCFG.h:34-47` [()](src/boomerang/db/LowLevelCFG.h:34-47)

---

# Page: DefaultFrontEnd and Target Discovery

# DefaultFrontEnd and Target Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/ssl/ppc.ssl](data/ssl/ppc.ssl)
- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [docs/mainpage.dox](docs/mainpage.dox)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.cpp](src/boomerang-plugins/decoder/st20/ST20Decoder.cpp)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.h](src/boomerang-plugins/decoder/st20/ST20Decoder.h)
- [src/boomerang/db/LowLevelCFG.cpp](src/boomerang/db/LowLevelCFG.cpp)
- [src/boomerang/db/LowLevelCFG.h](src/boomerang/db/LowLevelCFG.h)
- [src/boomerang/frontend/DefaultFrontEnd.cpp](src/boomerang/frontend/DefaultFrontEnd.cpp)
- [src/boomerang/frontend/DefaultFrontEnd.h](src/boomerang/frontend/DefaultFrontEnd.h)
- [src/boomerang/frontend/LiftedInstruction.cpp](src/boomerang/frontend/LiftedInstruction.cpp)
- [src/boomerang/frontend/LiftedInstruction.h](src/boomerang/frontend/LiftedInstruction.h)
- [src/boomerang/frontend/TargetQueue.cpp](src/boomerang/frontend/TargetQueue.cpp)
- [src/boomerang/frontend/TargetQueue.h](src/boomerang/frontend/TargetQueue.h)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h)
- [tests/unit-tests/boomerang/db/LowLevelCFGTest.cpp](tests/unit-tests/boomerang/db/LowLevelCFGTest.cpp)
- [tests/unit-tests/boomerang/db/LowLevelCFGTest.h](tests/unit-tests/boomerang/db/LowLevelCFGTest.h)

</details>



The `DefaultFrontEnd` class serves as the core source-independent front-end implementation in Boomerang. Its primary responsibilities include binary entry point discovery, recursive-descent disassembly driven by the `TargetQueue`, construction of low-level control flow graphs (`LowLevelCFG`) composed of `BasicBlock` and `IRFragment` structures, and the management of library thunks and imported functions.

Sources: `[src/boomerang/frontend/DefaultFrontEnd.h:37-43](), [src/boomerang/frontend/DefaultFrontEnd.cpp:42-48]()`

---

## 1. Entry Point Discovery and Disassembly Drivers

The front end initializes program analysis by identifying entry points within the loaded binary. `DefaultFrontEnd::disassembleEntryPoints` queries the binary image limits, attempts to locate the primary entry point (e.g., `main`, `WinMain`, or `DriverEntry`), and falls back to a collection of standard entry points if a pattern-matched main function is absent.

```mermaid
graph TD
    A["DefaultFrontEnd::disassembleEntryPoints"] --> B["BinaryImage::getLimitTextLow"]
    A --> C["DefaultFrontEnd::findMainEntryPoint"]
    B --> D{"gotMain found?"}
    C --> D
    D -- Yes --> E["DefaultFrontEnd::disassembleFunctionAtAddr(mainAddr)"]
    D -- No --> F["DefaultFrontEnd::findEntryPoints"]
    F --> G["DefaultFrontEnd::disassembleFunctionAtAddr(entry)"]
    
    subgraph "Code Entities"
    A
    C
    E
    F
    G
    end
    
    subgraph "Natural Language"
    B
    D
    end
```
*Figure 1: Entry Point Discovery & Disassembly Flow*

Sources: `[src/boomerang/frontend/DefaultFrontEnd.cpp:69-138]()`

---

## 2. Recursive-Descent Disassembly via TargetQueue

Once an entry address is established, `DefaultFrontEnd::disassembleProc` executes a recursive-descent disassembly loop using `TargetQueue`. The `TargetQueue` tracks discovered control flow targets, ensuring that addresses are visited exactly once and avoiding redundant parsing of already completed basic blocks.

```cpp
// Target queue processing loop snippet
while ((addr = m_targetQueue.popAddress(*cfg)) != Address::INVALID) {
    std::list<MachineInstruction> bbInsns;
    // ... decode instruction and manage basic blocks ...
}
```

The queue manages targets via `TargetQueue::pushAddress` and `TargetQueue::popAddress`, interfacing directly with `LowLevelCFG` to check existing block boundaries.

```mermaid
graph TD
    TQ_Init["TargetQueue::initial(addr)"] --> TQ_Pop["TargetQueue::popAddress(cfg)"]
    TQ_Pop --> CheckCFG["LowLevelCFG::isStartOfCompleteBB"]
    CheckCFG -- "Not decoded" --> Decode["Decode Instruction"]
    Decode --> CheckBranch{"Control Transfer Instruction?"}
    CheckBranch -- "Yes (Jump/Call)" --> PushAddr["TargetQueue::pushAddress(cfg, newAddr, newBB)"]
    PushAddr --> EnsureBB["LowLevelCFG::ensureBBExists"]
    EnsureBB --> TQ_Pop
    
    subgraph "Code Entities"
    TQ_Init
    TQ_Pop
    CheckCFG
    PushAddr
    EnsureBB
    end
```
*Figure 2: TargetQueue Disassembly Loop*

Sources: `[src/boomerang/frontend/DefaultFrontEnd.cpp:213-227](), [src/boomerang/frontend/TargetQueue.cpp:22-72]()`

---

## 3. Low-Level CFG Construction and BasicBlock Management

As instructions are decoded, they are grouped into basic blocks using `LowLevelCFG::createBB`. If a target jumps into the middle of an existing complete block, `LowLevelCFG::ensureBBExists` dynamically splits the block to maintain CFG well-formedness.

| Method | Role in `LowLevelCFG` |
| :--- | :--- |
| `LowLevelCFG::createBB` | Creates a completed `BasicBlock` from instruction sequences, handling overlapping ranges by invoking `splitBB`. |
| `LowLevelCFG::createIncompleteBB` | Instantiates a placeholder `BasicBlock` when a forward or indirect branch points to an unparsed address. |
| `LowLevelCFG::ensureBBExists` | Validates or creates basic block boundaries at a specified address, splitting complete blocks if necessary. |

Sources: `[src/boomerang/db/LowLevelCFG.cpp:38-140](), [src/boomerang/db/LowLevelCFG.h:90-112]()`

---

## 4. Procedure Lifting (`liftProc`) and IRFragments

After the low-level CFG is populated with raw machine instructions and basic blocks, `liftProc` converts low-level RTLs (Register Transfer Lists) into high-level intermediate representation fragments (`IRFragment`). 

Derived front ends implement architecture-specific lifting logic (`liftProcImpl`), translating machine-specific instructions into platform-agnostic assignment, branch, and call statements [src/boomerang/frontend/DefaultFrontEnd.h:124-129]().

Sources: `[src/boomerang/frontend/DefaultFrontEnd.h:75-78]()`

---

## 5. Thunk, Import Handling, and Special Calls

During disassembly and lifting, `DefaultFrontEnd` processes inter-procedural edges, library thunks, and imported symbols:
* **Imported Functions**: `refersToImportedFunction` identifies memory expressions referencing imported symbol addresses [src/boomerang/frontend/DefaultFrontEnd.h:135-136]().
* **Proc Goto Preprocessing**: `preprocessProcGoto` converts indirect jumps to direct call statements when the jump destination maps to an imported function [src/boomerang/frontend/DefaultFrontEnd.h:152-155]().
* **Library Thunks**: `getAddrOfLibraryThunk` resolves thunk targets to establish correct call semantics for dynamically linked functions [src/boomerang/frontend/DefaultFrontEnd.h:160-165]().

Sources: `[src/boomerang/frontend/DefaultFrontEnd.cpp:1-1343]()`

---

# Page: Instruction Decoders

# Instruction Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake-scripts/boomerang-utils.cmake](cmake-scripts/boomerang-utils.cmake)
- [data/ssl/ppc.ssl](data/ssl/ppc.ssl)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/boomerang-plugins/codegen/c/CodeWriter.cpp](src/boomerang-plugins/codegen/c/CodeWriter.cpp)
- [src/boomerang-plugins/codegen/c/CodeWriter.h](src/boomerang-plugins/codegen/c/CodeWriter.h)
- [src/boomerang-plugins/decoder/CMakeLists.txt](src/boomerang-plugins/decoder/CMakeLists.txt)
- [src/boomerang-plugins/decoder/CapstoneDecoder.cpp](src/boomerang-plugins/decoder/CapstoneDecoder.cpp)
- [src/boomerang-plugins/decoder/CapstoneDecoder.h](src/boomerang-plugins/decoder/CapstoneDecoder.h)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.cpp](src/boomerang-plugins/decoder/st20/ST20Decoder.cpp)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.h](src/boomerang-plugins/decoder/st20/ST20Decoder.h)
- [src/boomerang/CMakeLists.txt](src/boomerang/CMakeLists.txt)
- [src/boomerang/frontend/CMakeLists.txt](src/boomerang/frontend/CMakeLists.txt)
- [src/boomerang/frontend/DefaultFrontEnd.cpp](src/boomerang/frontend/DefaultFrontEnd.cpp)
- [src/boomerang/frontend/DefaultFrontEnd.h](src/boomerang/frontend/DefaultFrontEnd.h)
- [src/boomerang/frontend/MachineInstruction.cpp](src/boomerang/frontend/MachineInstruction.cpp)
- [src/boomerang/frontend/MachineInstruction.h](src/boomerang/frontend/MachineInstruction.h)
- [src/boomerang/util/log/SeparateLogger.h](src/boomerang/util/log/SeparateLogger.h)
- [src/boomerang/visitor/expvisitor/ConstFinder.h](src/boomerang/visitor/expvisitor/ConstFinder.h)
- [src/boomerang/visitor/expvisitor/UsedLocalFinder.h](src/boomerang/visitor/expvisitor/UsedLocalFinder.h)
- [src/boomerang/visitor/stmtexpvisitor/StmtConstFinder.h](src/boomerang/visitor/stmtexpvisitor/StmtConstFinder.h)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h)

</details>



## Purpose and Scope
This page details the instruction decoding subsystem within the Boomerang decompiler. The decoding subsystem is responsible for translating raw binary program bytes into structured machine instruction representations (`MachineInstruction`) and subsequently lifting them into Register Transfer Lists (`RTL`) via the `IDecoder` interface. Specifically, this covers the instruction model (`MachineInstruction` and `MIGroup`), the `CapstoneDecoder` base class, concrete architecture decoders (`CapstoneX86Decoder` and `CapstonePPCDecoder`), hand-written decoding strategies (`ST20Decoder`), and the unit test framework used to verify instruction lifting accuracy.

Sources:
- `src/boomerang/ifc/IDecoder.h`
- `src/boomerang/frontend/MachineInstruction.h`

---

## 1. MachineInstruction and MIGroup Model

The core unit of decoding is the `MachineInstruction` class, which encapsulates all parsed properties of a single machine-level instruction prior to semantics lifting. 

Key fields and methods in `MachineInstruction`:
- `m_addr`: The instruction's virtual address (`Address`) [src/boomerang/frontend/MachineInstruction.h:41]().
- `m_id`: Architecture-specific unique instruction ID (e.g., mov, add) [src/boomerang/frontend/MachineInstruction.h:42]().
- `m_size`: Size of the instruction in bytes [src/boomerang/frontend/MachineInstruction.h:43]().
- `m_groups`: Bitfield tracking semantic group memberships [src/boomerang/frontend/MachineInstruction.h:44]().
- `m_mnem`: Fixed-size character array storing the instruction mnemonic [src/boomerang/frontend/MachineInstruction.h:46]().
- `m_opstr`: Operand string representation [src/boomerang/frontend/MachineInstruction.h:47]().
- `m_operands`: Vector of semantic expressions (`SharedExp`) representing individual instruction operands [src/boomerang/frontend/MachineInstruction.h:49]().
- `m_templateName`: The matching SSL IR template name [src/boomerang/frontend/MachineInstruction.h:50]().

To categorize instructions for control flow analysis during front-end processing, Boomerang defines the `MIGroup` enumeration:

```cpp
enum class MIGroup
{
    Call = 0,
    Jump,
    Computed,
    BoolAsgn,
    Ret,
    COUNT
};
```
*(See `src/boomerang/frontend/MachineInstruction.h:27-35`)*

Instruction classification is managed using bitfield helpers `setGroup` and `isInGroup` [src/boomerang/frontend/MachineInstruction.h:54-55]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Instruction Models"] --> B["MachineInstruction Struct"]
        A --> C["MIGroup Enum"]
    end
    subgraph "CodeEntitySpace"
        B --> D["src/boomerang/frontend/MachineInstruction.h::MachineInstruction"]
        C --> E["src/boomerang/frontend/MachineInstruction.h::MIGroup"]
        E --> F["Call / Jump / Ret Flags"]
    end
```
*Figure 1: Mapping instruction grouping concepts to codebase entities.*

Sources:
- `src/boomerang/frontend/MachineInstruction.h`

---

## 2. CapstoneDecoder Base Class

Most modern architecture decoders in Boomerang inherit from `CapstoneDecoder`, which integrates the multi-platform disassembly framework [Capstone](https://www.capstone-engine.org/). 

The `CapstoneDecoder` base class (`src/boomerang-plugins/decoder/CapstoneDecoder.h`) provides common functionality for:
- Managing the Capstone engine handle (`csh m_handle`).
- Loading and parsing architecture-specific SSL (Semantic Specification Language) files into an `RTLInstDict`.
- Translating Capstone generic structures into Boomerang's `MachineInstruction` format.

Sources:
- `src/boomerang-plugins/decoder/CapstoneDecoder.h`
- `src/boomerang-plugins/decoder/CapstoneDecoder.cpp`

---

## 3. x86 and PPC Capstone Decoders

### CapstoneX86Decoder
`CapstoneX86Decoder` implements `IDecoder` for x86 and x64 architectures [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp:134](). 
- **Initialization**: Configures Capstone operating mode (16-bit, 32-bit, or 64-bit) based on the loaded binary file's bitness [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp:158-164]().
- **Iterative Disassembly**: Utilizes `cs_disasm_iter` to parse instructions sequentially [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp:177]().
- **Operand Translation (`operandToExp`)**: Converts complex x86 addressing modes (base, index, scale, displacement) into SSL memory expressions like `m[base + index * scale + disp]` [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp:96-121]().

### CapstonePPCDecoder
`CapstonePPCDecoder` targets PowerPC 32-bit architectures [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:86]().
- **Disassembly**: Uses `cs_disasm` with big-endian mode enabled [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:87-99]().
- **Workarounds**: Includes logic to correct Capstone operand disassemblies for condition-register (CR) manipulation instructions [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:111-119]().
- **RTL Instantiation (`createRTLForInstruction`)**: Intercepts control-flow instructions like `BL`, `BCTR`, and `BCTRL` to construct explicit `CallStatement`, `CaseStatement`, and link-register assignments [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:179-200]().

```mermaid
graph TD
    Bytes["Binary File Buffer"] -->|cs_disasm / cs_disasm_iter| Capstone["Capstone Engine"]
    Capstone -->|cs_insn / cs_x86_op / cs_ppc_op| Decoder["CapstoneDecoder Subclass"]
    Decoder -->|operandToExp & fixRegNum| MI["MachineInstruction"]
    MI -->|instantiateRTL| RTL["LiftedInstruction / RTL"]
```
*Figure 2: Data flow from binary buffer through Capstone disassembly to Boomerang RTL.*

Sources:
- `src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp`
- `src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp`

---

## 4. Hand-Written ST20 Decoder

Unlike architectures that rely on Capstone, the INMOS ST20 architecture uses a custom, hand-written byte decoder: `ST20Decoder` [src/boomerang-plugins/decoder/st20/ST20Decoder.h:22]().

### Implementation Details
- **Prefix Processing**: ST20 instructions encode operands using prefix instructions (`pfix` for positive prefixes, `nfix` for negative prefixes) that accumulate into a running total (`total`) until an operand-bearing instruction or operate (`opr`) instruction is reached [src/boomerang-plugins/decoder/st20/ST20Decoder.cpp:99-214]().
- **Instruction Decoding Loop**: Reads bytes manually via `Util::readByte`, extracts the 4-bit function code and 4-bit operand, and calculates target addresses for jumps (`j`, `cj`) and calls (`call`) [src/boomerang-plugins/decoder/st20/ST20Decoder.cpp:100-208]().
- **SSL Integration**: Uses an internal `RTLInstDict` (`m_rtlDict`) initialized from `ssl/st20.ssl` to map instruction templates to their semantic RTL definitions [src/boomerang-plugins/decoder/st20/ST20Decoder.h:77]().

Sources:
- `src/boomerang-plugins/decoder/st20/ST20Decoder.h`
- `src/boomerang-plugins/decoder/st20/ST20Decoder.cpp`

---

## 5. Decoder Unit Testing

Decoders are validated through QTest-based unit test suites. For instance, `CapstonePPCDecoderTest` loads the PPC plugin and executes end-to-end tests verifying that raw byte sequences correctly disassemble into `MachineInstruction` objects and lift into expected RTL string representations [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp:28-54]().

Example test cases from the suite:
```cpp
TEST_DECODE("add r0, r1, r2", "\x7c\x01\x12\x14",
            "0x00001000    0 *32* r0 := r1 + r2\n"
);
```
*(See `tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp:64-66`)*

Sources:
- `tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp`

---

# Page: Architecture Frontend Plugins

# Architecture Frontend Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/frontend/ppc/PPCFrontEnd.cpp](src/boomerang-plugins/frontend/ppc/PPCFrontEnd.cpp)
- [src/boomerang-plugins/frontend/ppc/PPCFrontEnd.h](src/boomerang-plugins/frontend/ppc/PPCFrontEnd.h)
- [src/boomerang-plugins/frontend/st20/ST20FrontEnd.cpp](src/boomerang-plugins/frontend/st20/ST20FrontEnd.cpp)
- [src/boomerang-plugins/frontend/st20/ST20FrontEnd.h](src/boomerang-plugins/frontend/st20/ST20FrontEnd.h)
- [src/boomerang-plugins/frontend/x86/X86FrontEnd.cpp](src/boomerang-plugins/frontend/x86/X86FrontEnd.cpp)
- [src/boomerang-plugins/frontend/x86/X86FrontEnd.h](src/boomerang-plugins/frontend/x86/X86FrontEnd.h)
- [tests/unit-tests/boomerang-plugins/CMakeLists.txt](tests/unit-tests/boomerang-plugins/CMakeLists.txt)
- [tests/unit-tests/boomerang-plugins/frontend/CMakeLists.txt](tests/unit-tests/boomerang-plugins/frontend/CMakeLists.txt)
- [tests/unit-tests/boomerang-plugins/frontend/X86FrontEndTest.cpp](tests/unit-tests/boomerang-plugins/frontend/X86FrontEndTest.cpp)
- [tests/unit-tests/boomerang-plugins/frontend/X86FrontEndTest.h](tests/unit-tests/boomerang-plugins/frontend/X86FrontEndTest.h)

</details>



## Purpose and Scope
This page details the architecture-specific frontend plugins in Boomerang (`X86FrontEnd`, `PPCFrontEnd`, and `ST20FrontEnd`), which specialize `DefaultFrontEnd` to handle target-dependent behaviours such as instruction lifting nuances, architecture-specific runtime helper functions, specialized register or string instruction processing, and entry point discovery.

---

## 1. X86 FrontEnd Specialization

The `X86FrontEnd` class specializes `DefaultFrontEnd` for x86 architectures. It is responsible for loading the x86 Capstone decoder, processing x86-specific string instructions (`%rpt`, `%skip`) via `StringInstructionProcessor`, handling overlapped registers, and mapping compiler-specific helper routines (e.g., `__xtol`, `_ftol`, `__mingw_allocstack`) into equivalent low-level RTL operations.

### Key Classes and Functions
- `X86FrontEnd`: Main x86 frontend class declared in `[src/boomerang-plugins/frontend/x86/X86FrontEnd.h:26-94]()`.
- `X86FrontEnd::initialize`: Locates and binds the `Capstone x86 decoder plugin` `[src/boomerang-plugins/frontend/x86/X86FrontEnd.cpp:164-173]()`.
- `X86FrontEnd::liftProcImpl`: Extends default procedure lifting by invoking string instruction processing and overlapped register handling `[src/boomerang-plugins/frontend/x86/X86FrontEnd.cpp:52-87]()`.
- `X86FrontEnd::isHelperFunc`: Detects calls to known runtime helpers (`__xtol`, `_ftol`, `_ftol2`, `__mingw_allocstack`, etc.) and injects direct RTL representations or removes static library calls `[src/boomerang-plugins/frontend/x86/X86FrontEnd.cpp:90-150]()`.
- `X86FrontEnd::findMainEntryPoint`: Discovers main entry points or utilizes heuristic search patterns (such as `__libc_start_main` or Windows startup code) `[src/boomerang-plugins/frontend/x86/X86FrontEnd.cpp:176-200]()`.

```mermaid
graph TD
    Project["Project"] -->|gets plugin| PluginMgr["PluginManager"]
    PluginMgr -->|supplies plugin| X86FE["X86FrontEnd"]
    X86FE -->|inherits| DefaultFE["DefaultFrontEnd"]
    X86FE -->|initializes with| CapstoneDec["Capstone x86 decoder plugin"]
    X86FE -->|invokes in liftProcImpl| StringProc["StringInstructionProcessor"]
    X86FE -->|intercepts| HelperFunc["X86FrontEnd::isHelperFunc"]
```
*Sources: `[src/boomerang-plugins/frontend/x86/X86FrontEnd.cpp:14-173]()`, `[src/boomerang-plugins/frontend/x86/X86FrontEnd.h:26-94]()`*

---

## 2. PowerPC and ST20 Frontend Specializations

Beyond x86, Boomerang provides frontends for PowerPC (`PPCFrontEnd`) and ST20 (`ST20FrontEnd`) architectures. These frontends configure architecture-specific decoders and handle entry point resolutions.

### PPCFrontEnd
- Declared in `[src/boomerang-plugins/frontend/ppc/PPCFrontEnd.h:20-40]()` and implemented in `[src/boomerang-plugins/frontend/ppc/PPCFrontEnd.cpp:27-72]()`.
- Loads the `Capstone PPC decoder plugin` during construction `[src/boomerang-plugins/frontend/ppc/PPCFrontEnd.cpp:27-35]()`.
- Implements `findMainEntryPoint` to retrieve main or entry point addresses from the binary file `[src/boomerang-plugins/frontend/ppc/PPCFrontEnd.cpp:38-54]()`.

### ST20FrontEnd
- Declared in `[src/boomerang-plugins/frontend/st20/ST20FrontEnd.h:22-42]()` and implemented in `[src/boomerang-plugins/frontend/st20/ST20FrontEnd.cpp:25-71]()`.
- Loads the `ST20 decoder plugin` during construction `[src/boomerang-plugins/frontend/st20/ST20FrontEnd.cpp:25-33]()`.
- Defines plugin metadata via `BOOMERANG_DEFINE_PLUGIN` `[src/boomerang-plugins/frontend/st20/ST20FrontEnd.cpp:70-71]()`.

```mermaid
graph TD
    Proj2["Project"] -->|instantiates| PPCFE["PPCFrontEnd"]
    Proj2 -->|instantiates| STFE["ST20FrontEnd"]
    PPCFE -->|loads decoder| PPCDec["Capstone PPC decoder plugin"]
    STFE -->|loads decoder| STDec["ST20 decoder plugin"]
    PPCFE -->|inherits| DefaultFE2["DefaultFrontEnd"]
    STFE -->|inherits| DefaultFE2
```
*Sources: `[src/boomerang-plugins/frontend/ppc/PPCFrontEnd.cpp:27-72]()`, `[src/boomerang-plugins/frontend/ppc/PPCFrontEnd.h:20-40]()`, `[src/boomerang-plugins/frontend/st20/ST20FrontEnd.cpp:25-71]()`, `[src/boomerang-plugins/frontend/st20/ST20FrontEnd.h:22-42]()`*

---

## 3. Frontend Unit Testing

Frontend plugins are validated via unit tests located in the test suite. Specifically, `X86FrontEndTest` exercises instruction decoding, fragment lifting, branching constructs, and main entry point detection using sample binaries.

### Test Structure and Integration
- `X86FrontEndTest` class declaration: `[tests/unit-tests/boomerang-plugins/frontend/X86FrontEndTest.h:16-26]()`.
- Test cases (`test1`, `test2`, `test3`, `testBranch`, `testFindMain`): `[tests/unit-tests/boomerang-plugins/frontend/X86FrontEndTest.cpp:30-213]()`.
- CMake test registration via `BOOMERANG_ADD_TEST`: `[tests/unit-tests/boomerang-plugins/frontend/CMakeLists.txt:13-25]()`.

```mermaid
graph TD
    CTest["CMakeLists.txt"] -->|registers test via BOOMERANG_ADD_TEST| TestMacro["X86FrontEndTest"]
    TestMacro -->|runs test cases| TestImpl["X86FrontEndTest.cpp"]
    TestImpl -->|loads sample binary| SampleBin["HELLO_X86 / BRANCH_X86"]
    TestImpl -->|exercises| FEInstance["X86FrontEnd"]
    FEInstance -->|invokes| DecInstance["IDecoder"]
```
*Sources: `[tests/unit-tests/boomerang-plugins/frontend/CMakeLists.txt:13-25]()`, `[tests/unit-tests/boomerang-plugins/frontend/X86FrontEndTest.h:16-26]()`, `[tests/unit-tests/boomerang-plugins/frontend/X86FrontEndTest.cpp:30-213]()`*

---

# Page: SSL Machine Specification Language

# SSL Machine Specification Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [data/ssl/st20.ssl](data/ssl/st20.ssl)
- [data/ssl/x86.ssl](data/ssl/x86.ssl)
- [src/boomerang/ssl/CMakeLists.txt](src/boomerang/ssl/CMakeLists.txt)
- [src/boomerang/ssl/RTLInstDict.cpp](src/boomerang/ssl/RTLInstDict.cpp)
- [src/boomerang/ssl/RTLInstDict.h](src/boomerang/ssl/RTLInstDict.h)
- [src/boomerang/ssl/RegDB.cpp](src/boomerang/ssl/RegDB.cpp)
- [src/boomerang/ssl/RegDB.h](src/boomerang/ssl/RegDB.h)
- [src/boomerang/ssl/Register.cpp](src/boomerang/ssl/Register.cpp)
- [src/boomerang/ssl/Register.h](src/boomerang/ssl/Register.h)
- [src/boomerang/ssl/parser/.gitignore](src/boomerang/ssl/parser/.gitignore)
- [src/boomerang/ssl/parser/SSL2Parser.y](src/boomerang/ssl/parser/SSL2Parser.y)
- [src/boomerang/ssl/parser/SSL2Scanner.l](src/boomerang/ssl/parser/SSL2Scanner.l)
- [src/boomerang/ssl/parser/Table.cpp](src/boomerang/ssl/parser/Table.cpp)
- [src/boomerang/ssl/parser/Table.h](src/boomerang/ssl/parser/Table.h)
- [tests/unit-tests/boomerang/ssl/RegDBTest.cpp](tests/unit-tests/boomerang/ssl/RegDBTest.cpp)
- [tests/unit-tests/boomerang/ssl/RegDBTest.h](tests/unit-tests/boomerang/ssl/RegDBTest.h)

</details>



## Purpose and Scope
This page details Boomerang's Semantic Specification Language (SSL), which is used to define target machine architectures (such as x86, PowerPC, and ST20) in `.ssl` files. It covers the SSL syntax and structure, the Flex/Bison parsing pipeline (`SSL2Scanner.l` and `SSL2Parser.y`), the `RTLInstDict` instruction template dictionary, instruction name elements (`InsNameElem` and `Table`), and the register model implemented by `RegDB` and `Register`.

---

## 1. SSL Syntax and Structure (`.ssl` Files)
SSL files provide a declarative description of an instruction set architecture. They define:
* **Endianness**: Specified via `ENDIANNESS BIG;` or `ENDIANNESS LITTLE;` [data/ssl/x86.ssl:11]().
* **Constants**: Hexadecimal or decimal constant macros modeling manual values [data/ssl/x86.ssl:13-23]().
* **Registers**: Definitions for integer, floating-point, and flag registers using `INTEGER`, `FLOAT`, and `FLAGS` keywords, along with size and register numbers. Overlapping registers are modeled using `SHARES` or `COVERS` [data/ssl/x86.ssl:25-120]().
* **Flag Functions**: Reusable helper routines that compute flag register states (e.g., `ADDFLAGS8`, `SUBFLAGS8`) [data/ssl/x86.ssl:131-188]().
* **Instructions**: Instruction semantics mapped to Register Transfer Lists (RTLs) containing assignment and control-flow statements parameterized by instruction operands [data/ssl/st20.ssl:27-109]().

### Example SSL Snippet (x86 & ST20)
```ssl
ENDIANNESS LITTLE;

INTEGER %eax[32] -> 24;
INTEGER %ax[16] -> 0 SHARES %eax@[0..15];
INTEGER %al[8]  -> 8  SHARES %ax@[0..7];

INSTRUCTION "adc" (val) {
    *32* %Areg := %Areg + val
};
```

```mermaid
graph TD
    A["SSLSpecificationFile"] --> B["EndiannessDef"]
    A --> C["ConstantDefs"]
    A --> D["RegisterModel"]
    A --> E["FlagFunctions"]
    A --> F["InstructionTemplates"]
    
    D --> D1["INTEGER %eax[32]"]
    D --> D2["SHARES %eax@[0..15]"]
    
    F --> F1["RTLInstDict"]
    F1 --> F2["AssignStatements"]
    F1 --> F3["ControlFlowStatements"]

    linkStyle default stroke:#000000,stroke-width:2px;
```
*Sources: `data/ssl/x86.ssl`, `data/ssl/st20.ssl`*

---

## 2. Flex and Bison Scanner & Parser
SSL files are processed at runtime by a generated LALR(1) parser and lexical analyzer.
* **Lexical Analysis (`SSL2Scanner.l`)**: Scans tokens, keywords (`INTEGER`, `FLOAT`, `FLAGS`, `INSTRUCTION`), operators (`+`, `-`, `:=`, `->`), register identifiers (`%eax`), temporary variables (`tmp...`), and assignment types (`*[ijufc]?[1-9][0-9]**`) [src/boomerang/ssl/parser/SSL2Scanner.l:41-177]().
* **Syntactic Analysis (`SSL2Parser.y`)**: Uses a C++ variant-based Bison skeleton (`%api.value.type variant`) to parse the grammar, building expressions (`SharedExp`), statements (`SharedStmt`), RTLs (`SharedRTL`), and inserting instruction templates into the specification dictionary [src/boomerang/ssl/parser/SSL2Parser.y:1-122]().

```mermaid
graph TD
    SF["SSLFile (.ssl)"] --> SC["SSL2Scanner.l"]
    SC -->|Tokens| PS["SSL2Parser.y"]
    PS -->|Driver Calls| DRV["SSL2ParserDriver"]
    DRV -->|Populates| RID["RTLInstDict"]
    DRV -->|Builds| RDB["RegDB"]

    linkStyle default stroke:#000000,stroke-width:2px;
```
*Sources: `src/boomerang/ssl/parser/SSL2Scanner.l`, `src/boomerang/ssl/parser/SSL2Parser.y`*

---

## 3. RTLInstDict Instruction Templates
The `RTLInstDict` class acts as the central dictionary mapping unique instruction names and argument counts to their parameterized RTL templates [src/boomerang/ssl/RTLInstDict.h:33-130]().

### Key Functions
* `RTLInstDict::readSSLFile(const QString &sslFileName)`: Clears existing state and invokes `SSL2ParserDriver` to parse the specified SSL file [src/boomerang/ssl/RTLInstDict.cpp:58-86]().
* `RTLInstDict::instantiateRTL(const QString &name, Address natPC, const std::vector<SharedExp> &args)`: Retrieves the template matching the instruction name and parameter count, copies the RTL, substitutes formal parameters (`opParam`) with actual runtime arguments (`args`), and fixes up successors, jumps, and calls [src/boomerang/ssl/RTLInstDict.cpp:113-196]().

```mermaid
graph TD
    FD["FrontEndDecoder"] -->|Instruction Name & Args| RID["RTLInstDict::instantiateRTL"]
    RID -->|Lookup| TE["TableEntry (Params + RTL Template)"]
    TE -->|Deep Copy & Formal Substitution| IR["Instantiated RTL"]
    IR -->|Statement Simplification| SIMP["Assign / Branch / Call Fixup"]
    SIMP -->|Return| BB["BasicBlock / LowLevelCFG"]

    linkStyle default stroke:#000000,stroke-width:2px;
```
*Sources: `src/boomerang/ssl/RTLInstDict.h`, `src/boomerang/ssl/RTLInstDict.cpp`*

---

## 4. InsNameElem and Table
Instruction names and tabular decoding rules in complex architectures are structured using `InsNameElem` and `Table` classes. These entities allow the parser to handle instructions whose names or binary encodings vary based on bit patterns or register fields.
* `InsNameElem`: Represents elements of instruction names during parsing and pattern matching [src/boomerang/ssl/parser/SSL2Parser.y:119]().
* `Table`: Represents decoding tables populated during SSL file interpretation [src/boomerang/ssl/parser/SSL2Parser.y:118]().

*Sources: `src/boomerang/ssl/parser/SSL2Parser.y`*

---

## 5. Register Model and RegDB
Registers are modeled hierarchically using `RegID`, `Register`, and `RegDB` [src/boomerang/ssl/Register.h:29-116](), [src/boomerang/ssl/RegDB.h:26-141]().

### Core Classes
* `RegID`: A bit-packed structure containing the register number (`m_num`), register type (`m_regType`), and size in bits (`m_size`) [src/boomerang/ssl/Register.h:38-64]().
* `Register`: Encapsulates a `RegID` and its symbolic name (e.g., `%eax`), providing type information (`IntegerType`, `FloatType`, or `BooleanType`) [src/boomerang/ssl/Register.h:88-116](), [src/boomerang/ssl/Register.cpp:69-89]().
* `RegDB`: Manages the complete register database for an architecture, including name-to-ID mappings, register aliases, and overlap hierarchies (`SHARES`/`COVERS`) [src/boomerang/ssl/RegDB.h:26-141]().

### Overlapped Register Processing
When assignments target sub-registers (e.g., modifying `%ax` or `%ah` on x86), `RegDB::processOverlappedRegs` traverses the register forest (up and down parent-child relations) to emit additional assignment statements ensuring consistency across overlapping register views [src/boomerang/RegDB.cpp:168-214]().

```mermaid
graph TD
    DB["RegDB"] -->|Manages| REG["Register"]
    REG -->|Contains| RID["RegID (Type, Num, Size)"]
    DB -->|Parent-Child Relations| TREE["Register Forest (SHARES / COVERS)"]
    TREE -->|Assignment to Sub-register| POR["RegDB::processOverlappedRegs"]
    POR -->|Emits Sync Statements| RTL["Overlapped RTL Updates"]

    linkStyle default stroke:#000000,stroke-width:2px;
```
*Sources: `src/boomerang/ssl/RegDB.h`, `src/boomerang/ssl/RegDB.cpp`, `src/boomerang/ssl/Register.h`, `src/boomerang/ssl/Register.cpp`*

---

# Page: Intermediate Representation

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/passes/early/StatementPropagationPass.cpp](src/boomerang/passes/early/StatementPropagationPass.cpp)
- [src/boomerang/ssl/exp/Exp.cpp](src/boomerang/ssl/exp/Exp.cpp)
- [src/boomerang/ssl/exp/Exp.h](src/boomerang/ssl/exp/Exp.h)
- [src/boomerang/ssl/exp/Operator.cpp](src/boomerang/ssl/exp/Operator.cpp)
- [src/boomerang/ssl/exp/Operator.h](src/boomerang/ssl/exp/Operator.h)
- [src/boomerang/ssl/statements/ReturnStatement.cpp](src/boomerang/ssl/statements/ReturnStatement.cpp)
- [src/boomerang/ssl/statements/ReturnStatement.h](src/boomerang/ssl/statements/ReturnStatement.h)
- [src/boomerang/ssl/statements/Statement.cpp](src/boomerang/ssl/statements/Statement.cpp)
- [src/boomerang/ssl/statements/Statement.h](src/boomerang/ssl/statements/Statement.h)
- [src/boomerang/util/ExpPrinter.cpp](src/boomerang/util/ExpPrinter.cpp)
- [src/boomerang/util/ExpPrinter.h](src/boomerang/util/ExpPrinter.h)
- [tests/unit-tests/boomerang/ssl/exp/ExpTest.cpp](tests/unit-tests/boomerang/ssl/exp/ExpTest.cpp)
- [tests/unit-tests/boomerang/ssl/exp/ExpTest.h](tests/unit-tests/boomerang/ssl/exp/ExpTest.h)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.h](tests/unit-tests/boomerang/ssl/statements/StatementTest.h)

</details>



## Purpose and Scope

Boomerang utilizes an intermediate representation (IR) to bridge machine-specific binary code with architecture-independent analysis passes and back-end code generators. The IR models machine instructions, registers, memory accesses, control flow, and data dependencies using a tree-structured expression language (`Exp`) and register transfer lists (`RTL` / `Statement`). 

This page provides a high-level architectural overview of Boomerang's IR subsystems. For deep technical details, consult the following child pages:
- [Expressions (Exp tree and OPER)](#4.1)
- [Statements and RTLs](#4.2)
- [Type System](#4.3)
- [Visitors and Modifiers](#4.4)

---

## IR Component Architecture

The following diagram associates the conceptual IR layers with their corresponding core classes in the codebase.

```mermaid
graph TD
    subgraph "Expression Space"
        Exp["Exp [src/boomerang/ssl/exp/Exp.h]"] --> Oper["OPER [src/boomerang/ssl/exp/Operator.h]"]
        Exp --> SubClasses["Const, Unary, Binary, Ternary, Terminal, Location, RefExp, TypedExp"]
    end

    subgraph "Statement Space"
        Stmt["Statement [src/boomerang/ssl/statements/Statement.h]"] --> Assigns["Assign, PhiAssign, ImplicitAssign, BoolAssign"]
        Stmt --> Flow["GotoStatement, BranchStatement, CaseStatement, CallStatement, ReturnStatement"]
    end

    subgraph "Container & Framework Space"
        RTL["RTL [src/boomerang/ssl/RTL.h]"] --> Stmt
        Visitors["ExpVisitor / StmtVisitor [src/boomerang/visitor/]"] --> Exp
        Visitors --> Stmt
    end
```
**Sources:** `[src/boomerang/ssl/exp/Exp.h:44-61]`, `[src/boomerang/ssl/exp/Operator.h:19-159]`, `[src/boomerang/ssl/statements/Statement.h:85-97]`

---

## 4.1. Expressions (`Exp` and `OPER`)

Expressions form the backbone of the IR, representing values, memory references (`m[...]`), registers (`r[...]`), addresses (`a[...]`), and arithmetic/logical operations. The abstract base class `Exp` defines standard tree manipulation methods (`[src/boomerang/ssl/exp/Exp.h:44-61]()`), while operator semantics are enumerated by `OPER` (`[src/boomerang/ssl/exp/Operator.h:19-159]`). 

Specialized subclasses handle distinct node types such as constants (`Const`), single-operand nodes (`Unary`), multi-operand nodes (`Binary`, `Ternary`), SSA subscripts (`RefExp`), and typed expressions (`TypedExp`). Textual representation and printing are managed by `ExpPrinter` (`[src/boomerang/util/ExpPrinter.cpp:37-117]()`).

For details, see [Expressions (Exp tree and OPER)](#4.1).

**Sources:** `[src/boomerang/ssl/exp/Exp.h:44-61]`, `[src/boomerang/ssl/exp/Operator.h:19-159]`, `[src/boomerang/util/ExpPrinter.cpp:37-117]`

---

## 4.2. Statements and RTLs

Statements represent assignments, effects, and control flow changes. The abstract base class `Statement` (`[src/boomerang/ssl/statements/Statement.h:85-97]()`) classifies statement kinds via `StmtType` (`[src/boomerang/ssl/statements/Statement.h:45-56]()`), covering ordinary assignments (`Assign`), SSA merge nodes (`PhiAssign`), implicit definitions (`ImplicitAssign`), conditional operations (`BoolAssign`), and control flow instructions (`GotoStatement`, `BranchStatement`, `CaseStatement`, `CallStatement`, `ReturnStatement`).

Register Transfer Lists (`RTL`) act as containers grouping one or more statements translated from a single machine instruction or basic block fragment.

For details, see [Statements and RTLs](#4.2).

**Sources:** `[src/boomerang/ssl/statements/Statement.h:45-97]`

---

## 4.3. Type System

Boomerang incorporates a robust type system to infer data types during decompilation analysis. Types are modeled as a class hierarchy rooted at `Type`, including primitives (`IntegerType`, `FloatType`, `CharType`, `BooleanType`), derived types (`PointerType`, `ArrayType`, `CompoundType`, `UnionType`, `FuncType`, `SizeType`), and named wrappers (`NamedType`). Lattice operations (meet and join) compute type compatibility and resolve constraints during type recovery.

For details, see [Type System](#4.3).

**Sources:** `[src/boomerang/ssl/type/Type.h:1-100]`

---

## 4.4. Visitors and Modifiers

Traversing and mutating expression trees and statement lists is standardized through visitor and modifier design patterns. The framework provides `ExpVisitor`, `ExpModifier`, `StmtVisitor`, and `StmtModifier` interfaces (`[src/boomerang/ssl/exp/Exp.h:29-30]`, `[src/boomerang/ssl/statements/Statement.h:27-30]()`). Optimization and analysis passes build upon these frameworks using specialized utility classes such as `ExpSimplifier`, `ExpArithSimplifier`, `ExpAddressSimplifier`, subscripters, and `CallBypasser`.

For details, see [Visitors and Modifiers](#4.4).

**Sources:** `[src/boomerang/ssl/exp/Exp.h:29-30]`, `[src/boomerang/ssl/statements/Statement.h:27-30]`

---

## IR Processing Workflow

The following diagram illustrates how instructions flow from frontend lifting through statement analysis and visitor transformations.

```mermaid
graph TD
    subgraph "Lifting Phase"
        Dec["Machine Code"] --> SSL["SSL Specification"] --> RTLList["RTL Container"]
    end

    subgraph "IR Analysis & Transformation"
        RTLList --> StmtAnalysis["Statement Propagation"]
        StmtAnalysis --> ExpMod["ExpModifier / ExpSimplifier"]
        ExpMod --> TypeRecov["DFATypeRecovery"]
    end

    subgraph "Back-End Phase"
        TypeRecov --> Structuring["ControlFlowAnalyzer"] --> CodeGen["CCodeGenerator"]
    end
```
**Sources:** `[src/boomerang/ssl/statements/Statement.cpp:174-232]`, `[src/boomerang/passes/early/StatementPropagationPass.cpp:30-67]`

---

# Page: Expressions (Exp tree and OPER)

# Expressions (Exp tree and OPER)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/loader/elf/ElfTypes.h](src/boomerang-plugins/loader/elf/ElfTypes.h)
- [src/boomerang-plugins/loader/machO/macho-apple.h](src/boomerang-plugins/loader/machO/macho-apple.h)
- [src/boomerang-plugins/loader/machO/nlist.h](src/boomerang-plugins/loader/machO/nlist.h)
- [src/boomerang/ssl/exp/Binary.cpp](src/boomerang/ssl/exp/Binary.cpp)
- [src/boomerang/ssl/exp/Binary.h](src/boomerang/ssl/exp/Binary.h)
- [src/boomerang/ssl/exp/Const.cpp](src/boomerang/ssl/exp/Const.cpp)
- [src/boomerang/ssl/exp/Const.h](src/boomerang/ssl/exp/Const.h)
- [src/boomerang/ssl/exp/Exp.cpp](src/boomerang/ssl/exp/Exp.cpp)
- [src/boomerang/ssl/exp/Exp.h](src/boomerang/ssl/exp/Exp.h)
- [src/boomerang/ssl/exp/ExpHelp.cpp](src/boomerang/ssl/exp/ExpHelp.cpp)
- [src/boomerang/ssl/exp/ExpHelp.h](src/boomerang/ssl/exp/ExpHelp.h)
- [src/boomerang/ssl/exp/Location.cpp](src/boomerang/ssl/exp/Location.cpp)
- [src/boomerang/ssl/exp/Location.h](src/boomerang/ssl/exp/Location.h)
- [src/boomerang/ssl/exp/Operator.cpp](src/boomerang/ssl/exp/Operator.cpp)
- [src/boomerang/ssl/exp/Operator.h](src/boomerang/ssl/exp/Operator.h)
- [src/boomerang/ssl/exp/RefExp.cpp](src/boomerang/ssl/exp/RefExp.cpp)
- [src/boomerang/ssl/exp/RefExp.h](src/boomerang/ssl/exp/RefExp.h)
- [src/boomerang/ssl/exp/Terminal.cpp](src/boomerang/ssl/exp/Terminal.cpp)
- [src/boomerang/ssl/exp/Terminal.h](src/boomerang/ssl/exp/Terminal.h)
- [src/boomerang/ssl/exp/Ternary.cpp](src/boomerang/ssl/exp/Ternary.cpp)
- [src/boomerang/ssl/exp/Ternary.h](src/boomerang/ssl/exp/Ternary.h)
- [src/boomerang/ssl/exp/TypedExp.cpp](src/boomerang/ssl/exp/TypedExp.cpp)
- [src/boomerang/ssl/exp/TypedExp.h](src/boomerang/ssl/exp/TypedExp.h)
- [src/boomerang/ssl/exp/Unary.cpp](src/boomerang/ssl/exp/Unary.cpp)
- [src/boomerang/ssl/exp/Unary.h](src/boomerang/ssl/exp/Unary.h)
- [src/boomerang/util/ExpPrinter.cpp](src/boomerang/util/ExpPrinter.cpp)
- [src/boomerang/util/ExpPrinter.h](src/boomerang/util/ExpPrinter.h)
- [src/boomerang/util/Interval.h](src/boomerang/util/Interval.h)
- [src/boomerang/visitor/Visitor.h](src/boomerang/visitor/Visitor.h)
- [tests/unit-tests/boomerang/ssl/exp/ExpTest.cpp](tests/unit-tests/boomerang/ssl/exp/ExpTest.cpp)
- [tests/unit-tests/boomerang/ssl/exp/ExpTest.h](tests/unit-tests/boomerang/ssl/exp/ExpTest.h)

</details>



## Purpose and Scope
This page details Boomerang's intermediate representation (IR) expression subsystem. Expressions form the syntax trees used within RTLs (Register Transfer Lists) and statements to represent computations, memory accesses, register contents, constants, and SSA subscripts. We examine the abstract base class `Exp`, the operator enumeration `OPER`, specific expression subclasses (`Const`, `Unary`, `Binary`, `Ternary`, `Terminal`, `TypedExp`, `RefExp`, `Location`), and the utilities responsible for printing (`ExpPrinter`) and pattern matching (`ExpHelp`).

---

## 1. The `Exp` Base Class and Operator Enumeration (`OPER`)

At the core of Boomerang's IR lies the abstract base class `Exp`, defined in `[src/boomerang/ssl/exp/Exp.h:62-63]()`. All expressions inherit from `Exp` and utilize `std::shared_ptr<Exp>` (aliased as `SharedExp`) or `std::unique_ptr<Exp>` (aliased as `UniqExp`) for memory management, leveraging `std::enable_shared_from_this` `[src/boomerang/ssl/exp/Exp.h:62]()` to support visitor patterns and searching.

The operator of any expression is defined by the `OPER` enumeration in `[src/boomerang/ssl/exp/Operator.h:19-159]`. The enum classifies operations into several categories:
* **Integer Operations:** `opPlus`, `opMinus`, `opMult`, `opDiv`, `opMod`, and signed variants (`opMults`, `opDivs`, `opMods`) `[src/boomerang/ssl/exp/Operator.h:31-41]()`.
* **Low-Level Operations:** `opTruncu`, `opTruncs`, `opZfill`, `opSgnEx` `[src/boomerang/ssl/exp/Operator.h:43-46]()`.
* **Floating-Point Operations:** `opFPlus`, `opFMult`, `opSqrt`, `opFtoi`, `opItof`, etc. `[src/boomerang/ssl/exp/Operator.h:48-69]()`.
* **Logical & Comparison Operations:** `opAnd`, `opOr`, `opLNot`, `opEquals`, `opNotEqual`, `opLess`, `opGtr` `[src/boomerang/ssl/exp/Operator.h:70-84]()`.
* **Bit Manipulation:** `opBitAnd`, `opBitOr`, `opBitXor`, `opShL`, `opShR`, `opShRA` `[src/boomerang/ssl/exp/Operator.h:85-97]()`.
* **Variables & Locations:** `opRegOf` (`r[...]`), `opMemOf` (`m[...]`), `opAddrOf` (`a[...]`), `opLocal`, `opGlobal`, `opParam` `[src/boomerang/ssl/exp/Operator.h:108-116]`.
* **SSA and Infrastructure:** `opSubscript` (`e{stmt}`), `opNil`, `opList`, `opTypedExp` `[src/boomerang/ssl/exp/Operator.h:120-127]()`.

```mermaid
graph TD
    NL_Expr[""Expression Concept""] --> Code_Exp[""Exp Class (Exp.h)""]
    NL_Oper[""Operator Semantics""] --> Code_Oper[""OPER Enum (Operator.h)""]
    NL_Print[""Expression Formatting""] --> Code_Printer[""ExpPrinter (ExpPrinter.cpp)""]

    subclass[""Subclass Hierarchy""]
    Code_Exp --> subclass
    subclass --> Const[""Const""]
    subclass --> Unary[""Unary""]
    subclass --> Binary[""Binary""]
    subclass --> Ternary[""Ternary""]
    subclass --> Terminal[""Terminal""]
```
*Sources: [src/boomerang/ssl/exp/Exp.h:62-63](), [src/boomerang/ssl/exp/Operator.h:19-159](), [src/boomerang/util/ExpPrinter.cpp:10-22]()'*

---

## 2. Expression Subclasses (`Const`, `Unary`, `Binary`, `Ternary`, `Terminal`)

To optimize memory usage and avoid general N-ary tree overhead, Boomerang implements fixed-arity expression subclasses derived from `Exp`:

* **`Const` (`[src/boomerang/ssl/exp/Const.h:24-132]()`):** A terminal expression storing scalar values via `std::variant` supporting `int`, `QWord`, `double`, `Function *`, `QString`, and `const char *` `[src/boomerang/ssl/exp/Const.h:27-33]()`. It also holds an optional `SharedType` for type analysis (`[src/boomerang/ssl/exp/Const.h:131]()`).
* **`Terminal` (`[src/boomerang/ssl/exp/Terminal.h`]()):** Represents zero-parameter special locations such as the program counter (`%pc`, `opPC`), integer flags (`%flags`, `opFlags`), floating-point flags (`%fflags`, `opFflags`), or list terminators (`opNil`) `[src/boomerang/ssl/exp/Operator.h:141-158]()`.
* **`Unary` (`[src/boomerang/ssl/exp/Unary.h`]()):** Holds a single subexpression (`m_subExp1`) `[src/boomerang/ssl/exp/Unary.cpp:31]()`. Used for operations like `opNeg`, `opBitNot`, or base location wrappers.
* **`Binary` (`[src/boomerang/ssl/exp/Binary.h`]()):** Inherits from `Unary` and adds a second subexpression (`m_subExp2`) `[src/boomerang/ssl/exp/Binary.cpp:31-33]()`. Used for binary arithmetic, bitwise, and comparison operators.
* **`Ternary` (`[src/boomerang/ssl/exp/Ternary.h`]()):** Extends binary structures to hold three subexpressions, primarily used for conditional expressions (`opTern`, `? :`) and bitfield extractions (`opAt`, `@[...]`).

```mermaid
graph TD
    ExpBase[""Exp Base Class""] --> ConstCls[""Const (Scalar Variant)""]
    ExpBase --> TermCls[""Terminal (Registers/Flags)""]
    ExpBase --> UnaryCls[""Unary (1 SubExpr)""]
    UnaryCls --> BinaryCls[""Binary (2 SubExprs)""]
    BinaryCls --> TernaryCls[""Ternary (3 SubExprs)""]
    UnaryCls --> LocationCls[""Location (MemOf/RegOf)""]
    UnaryCls --> RefExpCls[""RefExp (SSA Subscript)""]
    UnaryCls --> TypedExpCls[""TypedExp (Explicit Type)""]
```
*Sources: [src/boomerang/ssl/exp/Exp.h:45-61](), [src/boomerang/ssl/exp/Const.h:24-34](), [src/boomerang/ssl/exp/Unary.cpp:29-33](), [src/boomerang/ssl/exp/Binary.cpp:31-34]()'*

---

## 3. Advanced Expressions (`Location`, `RefExp`, `TypedExp`)

Specialized expression classes provide higher-level semantics required during decompilation analyses:

* **`Location` (`[src/boomerang/ssl/exp/Location.h`]()):** Represents addressable machine locations. Common factory methods construct register references (`Location::regOf()`), memory references (`Location::memOf()`), globals, locals, and parameters (`[src/boomerang/ssl/exp/Exp.h:134-135]()`).
* **`RefExp` (`[src/boomerang/ssl/exp/RefExp.h`]()):** Implements Static Single Assignment (SSA) subscripting (`opSubscript`) by binding an expression to its defining statement (`SharedStmt m_def`) `[src/boomerang/ssl/exp/RefExp.h:19-22]`. Equality and comparison operators on `RefExp` account for versioning and implicit definitions (`[src/boomerang/ssl/exp/RefExp.cpp:39-111]()`).
* **`TypedExp` (`[src/boomerang/ssl/exp/TypedExp.h`]()):** Wraps an inner expression with an explicit `SharedType`, enforcing type constraints during type recovery passes.

*Sources: [src/boomerang/ssl/exp/Location.h](), [src/boomerang/ssl/exp/RefExp.h:19-22](), [src/boomerang/ssl/exp/RefExp.cpp:39-111]()'*

---

## 4. Printing and Helpers (`ExpPrinter`, `ExpHelp`)

Expression formatting is decoupled from the `Exp` classes via `ExpPrinter` (`[src/boomerang/util/ExpPrinter.h:21-39]()`). 
* `ExpPrinter` utilizes a static syntax table (`g_syntaxTable`) mapping `OPER` values to prefix, infix, and postfix formatting tokens (`[src/boomerang/util/ExpPrinter.cpp:37-117]()`).
* It automatically manages operator precedence and parenthesization rules using `childNeedsParentheses()` (`[src/boomerang/util/ExpPrinter.h:38]()`).
* `ExpHelp` and methods on `Exp` (`search`, `searchAll`, `searchReplace`, `searchReplaceAll`) provide pattern matching and substitution capabilities across expression trees (`[src/boomerang/ssl/exp/Exp.cpp:177-221]()`).

*Sources: [src/boomerang/ssl/exp/Exp.cpp:177-221](), [src/boomerang/util/ExpPrinter.h:21-39](), [src/boomerang/util/ExpPrinter.cpp:37-117]()'*

---

# Page: Statements and RTLs

# Statements and RTLs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/passes/early/StatementPropagationPass.cpp](src/boomerang/passes/early/StatementPropagationPass.cpp)
- [src/boomerang/ssl/statements/Assign.cpp](src/boomerang/ssl/statements/Assign.cpp)
- [src/boomerang/ssl/statements/Assign.h](src/boomerang/ssl/statements/Assign.h)
- [src/boomerang/ssl/statements/Assignment.cpp](src/boomerang/ssl/statements/Assignment.cpp)
- [src/boomerang/ssl/statements/Assignment.h](src/boomerang/ssl/statements/Assignment.h)
- [src/boomerang/ssl/statements/BoolAssign.cpp](src/boomerang/ssl/statements/BoolAssign.cpp)
- [src/boomerang/ssl/statements/BoolAssign.h](src/boomerang/ssl/statements/BoolAssign.h)
- [src/boomerang/ssl/statements/BranchStatement.cpp](src/boomerang/ssl/statements/BranchStatement.cpp)
- [src/boomerang/ssl/statements/BranchStatement.h](src/boomerang/ssl/statements/BranchStatement.h)
- [src/boomerang/ssl/statements/CaseStatement.cpp](src/boomerang/ssl/statements/CaseStatement.cpp)
- [src/boomerang/ssl/statements/CaseStatement.h](src/boomerang/ssl/statements/CaseStatement.h)
- [src/boomerang/ssl/statements/GotoStatement.cpp](src/boomerang/ssl/statements/GotoStatement.cpp)
- [src/boomerang/ssl/statements/GotoStatement.h](src/boomerang/ssl/statements/GotoStatement.h)
- [src/boomerang/ssl/statements/ImplicitAssign.cpp](src/boomerang/ssl/statements/ImplicitAssign.cpp)
- [src/boomerang/ssl/statements/ReturnStatement.cpp](src/boomerang/ssl/statements/ReturnStatement.cpp)
- [src/boomerang/ssl/statements/ReturnStatement.h](src/boomerang/ssl/statements/ReturnStatement.h)
- [src/boomerang/ssl/statements/Statement.cpp](src/boomerang/ssl/statements/Statement.cpp)
- [src/boomerang/ssl/statements/Statement.h](src/boomerang/ssl/statements/Statement.h)
- [src/boomerang/ssl/statements/StatementHelper.cpp](src/boomerang/ssl/statements/StatementHelper.cpp)
- [src/boomerang/ssl/statements/StatementHelper.h](src/boomerang/ssl/statements/StatementHelper.h)
- [src/boomerang/ssl/statements/TypingStatement.cpp](src/boomerang/ssl/statements/TypingStatement.cpp)
- [src/boomerang/ssl/statements/TypingStatement.h](src/boomerang/ssl/statements/TypingStatement.h)
- [src/boomerang/visitor/stmtmodifier/StmtSubscripter.h](src/boomerang/visitor/stmtmodifier/StmtSubscripter.h)
- [tests/unit-tests/boomerang/ssl/RTLTest.cpp](tests/unit-tests/boomerang/ssl/RTLTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/StatementHelperTest.cpp](tests/unit-tests/boomerang/ssl/statements/StatementHelperTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/StatementHelperTest.h](tests/unit-tests/boomerang/ssl/statements/StatementHelperTest.h)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.h](tests/unit-tests/boomerang/ssl/statements/StatementTest.h)
- [tests/unit-tests/boomerang/visitor/CMakeLists.txt](tests/unit-tests/boomerang/visitor/CMakeLists.txt)
- [tests/unit-tests/boomerang/visitor/stmtexpvisitor/StmtConstFinderTest.cpp](tests/unit-tests/boomerang/visitor/stmtexpvisitor/StmtConstFinderTest.cpp)
- [tests/unit-tests/boomerang/visitor/stmtexpvisitor/StmtConstFinderTest.h](tests/unit-tests/boomerang/visitor/stmtexpvisitor/StmtConstFinderTest.h)
- [tests/unit-tests/boomerang/visitor/stmtmodifier/StmtSubscripterTest.cpp](tests/unit-tests/boomerang/visitor/stmtmodifier/StmtSubscripterTest.cpp)
- [tests/unit-tests/boomerang/visitor/stmtmodifier/StmtSubscripterTest.h](tests/unit-tests/boomerang/visitor/stmtmodifier/StmtSubscripterTest.h)

</details>



## Purpose and Scope

Register Transfer Lists (RTLs) and individual `Statement` objects form the core building blocks of Boomerang's intermediate representation (IR). While expressions (`Exp`) model data values and memory locations, statements model operations, assignments, control flow transfers, and procedure boundaries. 

This page provides a high-level overview of the `Statement` class hierarchy, assignment subclasses, control flow statements, RTL container structures, and helper utilities. For procedure calls and returns, see the dedicated child pages:
- [CallStatement and Call Semantics](#4.2.1)
- [ReturnStatement and Return Analysis](#4.2.2)

---

## The Statement Base Class and Statement Types

The abstract base class `Statement` (`[src/boomerang/ssl/statements/Statement.h:88-98]()`) represents any IR instruction or side-effect. Each statement possesses a unique identifier, back-pointers to its containing `IRFragment` (`[src/boomerang/db/IRFragment.h]()`) and `UserProc` (`[src/boomerang/db/proc/UserProc.h]()`), and support for the visitor pattern (`StmtVisitor`, `StmtModifier`).

Statements are categorized by the `StmtType` enum (`[src/boomerang/ssl/statements/Statement.h:45-57]()`):

| StmtType | Class / Representation | Description |
| --- | --- | --- |
| `Assign` | `Assign` (`[src/boomerang/ssl/statements/Assign.h]()`) | Ordinary assignment: $x := y$ |
| `PhiAssign` | `PhiAssign` (`[src/boomerang/ssl/statements/PhiAssign.h]()`) | SSA phi-node: $x := \phi(a, b, c)$ |
| `ImpAssign` | `ImplicitAssign` (`[src/boomerang/ssl/statements/ImplicitAssign.h]()`) | Implicit definition (parameters/globals): $x := -$ |
| `BoolAssign` | `BoolAssign` (`[src/boomerang/ssl/statements/BoolAssign.h]()`) | Condition-code set operation (`setCC` instructions) |
| `Call` | `CallStatement` (`[src/boomerang/ssl/statements/CallStatement.h]()`) | Procedure call: $\text{rets} := \text{CALL } \text{foo}(\text{args})$ |
| `Ret` | `ReturnStatement` (`[src/boomerang/ssl/statements/ReturnStatement.h]()`) | Procedure return |
| `Branch` | `BranchStatement` (`[src/boomerang/ssl/statements/BranchStatement.h]()`) | Conditional branch / if-then transfer |
| `Goto` | `GotoStatement` (`[src/boomerang/ssl/statements/GotoStatement.h]()`) | Unconditional jump |
| `Case` | `CaseStatement` (`[src/boomerang/ssl/statements/CaseStatement.h]()`) | Multi-way switch statement |

### Statement Class Hierarchy

```mermaid
graph TD
    Statement["Statement"] --> GotoStatement["GotoStatement"]
    Statement --> BranchStatement["BranchStatement"]
    Statement --> CaseStatement["CaseStatement"]
    Statement --> CallStatement["CallStatement"]
    Statement --> ReturnStatement["ReturnStatement"]
    Statement --> TypingStatement["TypingStatement"]
    TypingStatement --> Assignment["Assignment"]
    Assignment --> Assign["Assign"]
    Assignment --> PhiAssign["PhiAssign"]
    Assignment --> ImplicitAssign["ImplicitAssign"]
    Assignment --> BoolAssign["BoolAssign"]
```

*Sources: `[src/boomerang/ssl/statements/Statement.h:88-98]()`*

---

## Assignment Subclasses

Assignments inherit from `Assignment` (and ultimately `TypingStatement`), representing statements that store a value into a left-hand side (LHS) location.

- **`Assign`**: Represents standard register, memory, or temporary variable assignments (`[src/boomerang/ssl/statements/Assign.h:30-37]()`). Supports optional guards for conditional execution.
- **`PhiAssign`**: Used in Static Single Assignment (SSA) form to merge variable versions from different control flow paths (`[src/boomerang/ssl/statements/Statement.h:49]()`).
- **`ImplicitAssign`**: Represents values initialized without an explicit source instruction, such as function parameters entering a procedure (`[src/boomerang/ssl/statements/Statement.h:50]()`).
- **`BoolAssign`**: Models instructions that evaluate condition codes into a boolean destination (e.g., x86 `setCC`) (`[src/boomerang/ssl/statements/BoolAssign.h:21-24]()`).

*Sources: `[src/boomerang/ssl/statements/Statement.h:45-57]`, `[src/boomerang/ssl/statements/Assign.h:30-48]`, `[src/boomerang/ssl/statements/BoolAssign.h:21-34]()`*

---

## Control Flow Statements

Control Flow Transfer (CTI) instructions modify or inspect procedure execution paths.

- **`GotoStatement`**: Handles unconditional jumps to fixed or computed addresses (`[src/boomerang/ssl/statements/GotoStatement.h]()`).
- **`BranchStatement`**: Extends `GotoStatement` with conditional jump semantics (`BranchType`), holding high-level condition expressions (`[src/boomerang/ssl/statements/BranchStatement.h]()`).
- **`CaseStatement`**: Manages switch/case jump tables and multi-way branch targets (`[src/boomerang/ssl/statements/CaseStatement.h]()`).

*Sources: `[src/boomerang/ssl/statements/GotoStatement.h]`, `[src/boomerang/ssl/statements/BranchStatement.h]`, `[src/boomerang/ssl/statements/CaseStatement.h]()`*

---

## Calls and Returns

Procedure calls and returns coordinate inter-procedural control flow, argument passing, and side effects.

- **`CallStatement`**: Manages call targets, actual arguments, definition collectors (`DefCollector`), use collectors (`UseCollector`), and calling convention lowering. For complete details, see [CallStatement and Call Semantics](#4.2.1).
- **`ReturnStatement`**: Manages return values, modified locations (`modifieds`), exit-point dataflow collectors, and interacts with the `UnusedReturnRemover` pass. For complete details, see [ReturnStatement and Return Analysis](#4.2.2).

*Sources: `[src/boomerang/ssl/statements/CallStatement.h]`, `[src/boomerang/ssl/statements/ReturnStatement.h]()`*

---

## RTL Containers and Statement Helpers

A Register Transfer List (`RTL`) container groups a sequence of statements corresponding to a single machine instruction (or lifted semantic block). 

### RTL and Statement Model

```mermaid
graph LR
    IRFragment["IRFragment"] --> RTLContainer["RTL"]
    RTLContainer --> StmtList["std::list<SharedStmt>"]
    StmtList --> AssignNode["Assign"]
    StmtList --> BranchNode["BranchStatement"]
    StmtList --> CallNode["CallStatement"]
```

* `RTL`: Represents a list of statements associated with a machine instruction address (`[src/boomerang/ssl/RTL.h]()`).
* `StatementHelper`: Provides shared utilities for normalizing and converting architecture-specific condition codes into relational operators (`[src/boomerang/ssl/statements/StatementHelper.cpp:20-81]()`).

*Sources: `[src/boomerang/ssl/RTL.h]`, `[src/boomerang/ssl/statements/StatementHelper.cpp:20-81]()`*

---

# Page: CallStatement and Call Semantics

# CallStatement and Call Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp](src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp)
- [src/boomerang/db/DefCollector.cpp](src/boomerang/db/DefCollector.cpp)
- [src/boomerang/db/DefCollector.h](src/boomerang/db/DefCollector.h)
- [src/boomerang/db/UseCollector.cpp](src/boomerang/db/UseCollector.cpp)
- [src/boomerang/db/UseCollector.h](src/boomerang/db/UseCollector.h)
- [src/boomerang/ssl/statements/CallStatement.cpp](src/boomerang/ssl/statements/CallStatement.cpp)
- [src/boomerang/ssl/statements/CallStatement.h](src/boomerang/ssl/statements/CallStatement.h)
- [tests/unit-tests/boomerang/ssl/statements/CallStatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/CallStatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h](tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h)

</details>



### Purpose and Scope

The `CallStatement` class models high-level function calls within Boomerang's Intermediate Representation (IR). It extends `GotoStatement` [src/boomerang/ssl/statements/CallStatement.h]() and acts as the central hub for inter-procedural semantics, managing procedure call destinations, argument passing, return values, definitions (`DefCollector`), live variable uses (`UseCollector`), variable localisation, ellipsis processing for variadic functions, and indirect-to-direct call conversions.

Sources: `src/boomerang/ssl/statements/CallStatement.h`

---

### Call Destinations and Procedure Association

A `CallStatement` stores the destination of a call, which can be either a static address (`Address`) or a computed expression (`SharedExp`) representing an indirect call [src/boomerang/ssl/statements/CallStatement.cpp:47-58](). 

Key properties related to call destinations include:
* **Destination Address / Expression (`m_dest`)**: Inherited from `GotoStatement`, determining whether the call is direct or computed (indirect).
* **Destination Procedure (`m_destProc`)**: A pointer to the resolved `Function` (`UserProc` or `LibProc`) instance (`Function *m_destProc`), accessed via `getDestProc()` and set via `setDestProc(Function *)` [src/boomerang/ssl/statements/CallStatement.h:126-131]().
* **Return After Call (`m_returnAfterCall`)**: A boolean flag indicating if the call is effectively followed by an immediate return, commonly used for tail-call optimizations (e.g., `jmp` instructions functioning as calls on x86) [src/boomerang/ssl/statements/CallStatement.h:133-142]().

```mermaid
graph TD
    CS["CallStatement"] --> Dest["m_dest (Address or SharedExp)"]
    CS --> Proc["m_destProc (Function*)"]
    CS --> Sig["m_signature (Signature)"]
    Proc --> UP["UserProc / LibProc"]
```
*Figure 1: Call Destination Architecture linking control flow to procedure database entries.*
Sources: `src/boomerang/ssl/statements/CallStatement.cpp`, `src/boomerang/ssl/statements/CallStatement.h`

---

### Arguments, Defines, and Callee Returns

Inter-procedural data flow is tracked via argument lists, definitions, and signature mappings:

* **Arguments (`m_arguments`)**: A `StatementList` containing expressions passed to the callee. Managed via `getArguments()`, `setArguments()`, and `getArgumentExp()` [src/boomerang/ssl/statements/CallStatement.h:93-124]().
* **Defines (`m_defines`)**: A `StatementList` tracking locations (registers and memory) modified or defined by the call [src/boomerang/ssl/statements/CallStatement.h:179-184]().
* **Callee Return (`m_calleeReturn`)**: A shared pointer to the `ReturnStatement` of the callee procedure, used during type recovery and dataflow analysis to synchronize return values [src/boomerang/ssl/statements/CallStatement.cpp:63-68](), [src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp:83-110]().

| Method / Member | Return Type | Description |
| :--- | :--- | :--- |
| `getArguments()` | `StatementList &` | List of argument assignments passed to the callee. |
| `setSigArguments()` | `void` | Populates arguments based on signature information (library calls). |
| `getDefines()` | `StatementList &` | Locations defined/modified by the called procedure. |
| `getCalleeReturn()` | `const std::shared_ptr<ReturnStatement> &` | Retrieves the return statement of the target function. |

Sources: `src/boomerang/ssl/statements/CallStatement.h`, `src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp`

---

### Def/Use Collectors in Calls (`DefCollector` and `UseCollector`)

`CallStatement` embeds two critical collector objects to manage dataflow facts across procedure boundaries:

1. **`DefCollector` (`m_defCol`)**: Collects definitions reaching the call site, maintaining mapping data for locations defined before or during the call.
2. **`UseCollector` (`m_useCol`)**: Collects variables live at the call site (uses before definitions) that are required by the callee or subsequent blocks. Methods such as `useBeforeDefine(SharedExp x)` and `useColfromSSAForm(const SharedStmt &s)` populate and translate uses into SSA form [src/boomerang/ssl/statements/CallStatement.h:151-170]().

```mermaid
graph TD
    ProgState["UserProc SSA State"] -->| "Reaching Defs" | DefCol["CallStatement::m_defCol (DefCollector)"]
    ProgState -->| "Live Registers/Memory" | UseCol["CallStatement::m_useCol (UseCollector)"]
    DefCol -->| "DefCollector::collectDef" | AssignNode["Assign / ImplicitAssign"]
    UseCol -->| "UseCollector::fromSSAForm" | RefExpNode["RefExp Subscripts"]
```
*Figure 2: Dataflow Collector Operation showing DefCollector and UseCollector integration within `CallStatement`.*
Sources: `src/boomerang/db/DefCollector.h`, `src/boomerang/db/DefCollector.cpp`, `src/boomerang/db/UseCollector.h`, `src/boomerang/ssl/statements/CallStatement.h`

---

### Localisation, Bypassing, and Parameter Flow

When propagating constants or substituting expressions across call boundaries, Boomerang utilizes visitors and modifiers:
* **Localiser (`Localiser`)**: Replaces parameter references with their actual argument expressions or reaching definitions at the call site.
* **CallBypasser (`CallBypasser`)**: Adjusts collected definitions when a definition source references another call statement, bypassing intermediate assignments to simplify expression trees.
* **Visitor Integration**: `CallStatement` implements `accept(StmtVisitor *)`, `accept(StmtExpVisitor *)`, `accept(StmtModifier *)`, and `accept(StmtPartModifier *)` to allow recursive traversal and transformation of arguments, destination expressions, and collector sets [src/boomerang/ssl/statements/CallStatement.cpp:114-222]().

Sources: `src/boomerang/ssl/statements/CallStatement.cpp`, `src/boomerang/ssl/statements/CallStatement.h`

---

### Ellipsis (Varargs) Processing and Indirect-to-Direct Conversion

Variadic functions and indirect calls require specialized handling phases:
* **Ellipsis Processing (`doEllipsisProcessing`)**: Analyzes call sites targeting variadic functions (e.g., `printf`) to dynamically determine the number and types of arguments passed via the stack or registers based on format strings or signature analysis [tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h:56-58]().
* **Indirect-to-Direct Conversion (`tryConvertToDirect`)**: Examines computed call destinations (`m_dest`). If analysis resolves the target address statically (e.g., through constant propagation or jump table resolution), the `CallStatement` is converted from an indirect call into a direct call targeting a known `Function` entry point [tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h:59]().

Sources: `tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h`, `src/boomerang/ssl/statements/CallStatement.cpp`

---

# Page: ReturnStatement and Return Analysis

# ReturnStatement and Return Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/decomp/UnusedReturnRemover.cpp](src/boomerang/decomp/UnusedReturnRemover.cpp)
- [src/boomerang/decomp/UnusedReturnRemover.h](src/boomerang/decomp/UnusedReturnRemover.h)
- [src/boomerang/passes/early/StatementPropagationPass.cpp](src/boomerang/passes/early/StatementPropagationPass.cpp)
- [src/boomerang/passes/late/UnusedParamRemovalPass.h](src/boomerang/passes/late/UnusedParamRemovalPass.h)
- [src/boomerang/ssl/statements/ReturnStatement.cpp](src/boomerang/ssl/statements/ReturnStatement.cpp)
- [src/boomerang/ssl/statements/ReturnStatement.h](src/boomerang/ssl/statements/ReturnStatement.h)
- [src/boomerang/ssl/statements/Statement.cpp](src/boomerang/ssl/statements/Statement.cpp)
- [src/boomerang/ssl/statements/Statement.h](src/boomerang/ssl/statements/Statement.h)
- [src/boomerang/util/CFGDotWriter.h](src/boomerang/util/CFGDotWriter.h)
- [tests/unit-tests/boomerang/ssl/CMakeLists.txt](tests/unit-tests/boomerang/ssl/CMakeLists.txt)
- [tests/unit-tests/boomerang/ssl/statements/ImplicitAssignTest.cpp](tests/unit-tests/boomerang/ssl/statements/ImplicitAssignTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/ImplicitAssignTest.h](tests/unit-tests/boomerang/ssl/statements/ImplicitAssignTest.h)
- [tests/unit-tests/boomerang/ssl/statements/PhiAssignTest.cpp](tests/unit-tests/boomerang/ssl/statements/PhiAssignTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/PhiAssignTest.h](tests/unit-tests/boomerang/ssl/statements/PhiAssignTest.h)
- [tests/unit-tests/boomerang/ssl/statements/ReturnStatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/ReturnStatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/ReturnStatementTest.h](tests/unit-tests/boomerang/ssl/statements/ReturnStatementTest.h)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.h](tests/unit-tests/boomerang/ssl/statements/StatementTest.h)

</details>



## Purpose and Scope

This page details the implementation of procedure exit semantics in Boomerang via `ReturnStatement` (`[src/boomerang/ssl/statements/ReturnStatement.h](30-153)`). It covers how modified registers and memory locations are tracked at procedure exit, how return values are synchronized through the analysis pipeline, how `DefCollector` captures reaching definitions, and how `UnusedReturnRemover` interacts with callers to prune dead return values.

Sources: `[src/boomerang/ssl/statements/ReturnStatement.h](30-153)`

---

## Structure and Data Members of `ReturnStatement`

`ReturnStatement` inherits from the abstract base class `Statement` (`[src/boomerang/ssl/statements/Statement.h](98-204)`) and represents the high-level return instruction of a procedure. Its internal state is partitioned into three core collections that track procedure exit effects:

1. **`m_col` (`DefCollector`)**: A collection of reaching definitions at the exit of the procedure (`[src/boomerang/ssl/statements/ReturnStatement.h](141-141)`). These definitions are initially unsorted and unfiltered.
2. **`m_modifieds` (`StatementList`)**: A list of implicit assignments (`ImplicitAssign`) or assignments representing all locations modified by the enclosing procedure (`[src/boomerang/ssl/statements/ReturnStatement.h](146-146)`). This list transmits type information and forms the basis of callee-save / ABI compliance checks.
3. **`m_returns` (`StatementList`)**: A list of assignments (`Assign`) representing values explicitly returned to callers (`[src/boomerang/ssl/statements/ReturnStatement.h](152-152)`). 
4. **`m_retAddr` (`Address`)**: The native machine address of the return instruction (`[src/boomerang/ssl/statements/ReturnStatement.h](128-128)`).

Sources: `[src/boomerang/ssl/statements/ReturnStatement.h](30-153)`

---

## Progression and Synchronization of Returns

The derivation of return values follows a strict three-phase progression managed by `ReturnStatement` member functions:

1. **Collection Phase**: Reaching definitions are gathered into `m_col` (`[src/boomerang/ssl/statements/ReturnStatement.h](141-141)`).
2. **Modification Phase**: `updateModifieds()` (`[src/boomerang/ssl/statements/ReturnStatement.h](102-102)`) processes `m_col` to populate `m_modifieds`, sorting and filtering them according to the procedure's ABI signature.
3. **Return Phase**: `updateReturns()` (`[src/boomerang/ssl/statements/ReturnStatement.h](106-106)`) copies entries from `m_modifieds` into `m_returns`, equipping them with right-hand-side expressions representing the returned values.

Sources: `[src/boomerang/ssl/statements/ReturnStatement.h](92-153)`, `[src/boomerang/ssl/statements/ReturnStatement.cpp](30-262)`

---

## Diagram: Return Analysis Architecture and Code Entities

The following diagram bridges natural language concepts of return analysis to the concrete C++ classes and methods implemented in the codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Conceptual Return Phases"]
        A["1. Capture Exit Definitions"] --> B["2. Filter Modified Locations"]
        B --> C["3. Prune Unused Caller Returns"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["DefCollector m_col<br/>src/boomerang/db/DefCollector.h"]
        E["ReturnStatement::updateModifieds()<br/>src/boomerang/ssl/statements/ReturnStatement.cpp"]
        F["UnusedReturnRemover::removeUnusedParamsAndReturns()<br/>src/boomerang/decomp/UnusedReturnRemover.cpp"]
    end

    A ==> D
    B ==> E
    C ==> F

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: `[src/boomerang/ssl/statements/ReturnStatement.h](125-153)`, `[src/boomerang/decomp/UnusedReturnRemover.cpp](83-165)`

---

## DefCollector at Procedure Exit

At the exit basic block or fragment of a procedure, `ReturnStatement` encapsulates a `DefCollector` instance (`m_col`) (`[src/boomerang/ssl/statements/ReturnStatement.h](141-141)`). 

* **Reaching Definitions**: `m_col` accumulates all definitions that reach the end of the procedure CFG (`[src/boomerang/ssl/statements/ReturnStatement.cpp](184-187)`).
* **Visitor Integration**: When visitors such as `StmtExpVisitor` traverse a `ReturnStatement`, they inspect both `m_col` and `m_modifieds` to ensure dataflow dependencies (like reaching definitions used in expressions) are correctly accounted for during SSA reconstruction and propagation (`[src/boomerang/ssl/statements/ReturnStatement.cpp](205-240)`).

Sources: `[src/boomerang/ssl/statements/ReturnStatement.cpp](184-260)`

---

## Interplay with `UnusedReturnRemover`

The `UnusedReturnRemover` class (`[src/boomerang/decomp/UnusedReturnRemover.cpp](37-40)`) works in tandem with `ReturnStatement` to eliminate return values that are not used by any caller.

### Algorithm Flow
1. It iterates through non-library decoded procedures in deterministic order of their entry addresses (`[src/boomerang/decomp/UnusedReturnRemover.cpp](45-60)`).
2. For each procedure, it inspects all callers (`proc->getCallers()`) and queries their `UseCollector` instances to build a `unionOfCallerLiveLocs` set (`[src/boomerang/decomp/UnusedReturnRemover.cpp](121-131)`).
3. It iterates over the entries in `proc->getRetStmt()` (`[src/boomerang/ssl/statements/ReturnStatement.h](38-42)`). If a return definition's left-hand side is absent from `unionOfCallerLiveLocs`, the return statement removes it via `erase()` (`[src/boomerang/decomp/UnusedReturnRemover.cpp](137-155)`).
4. Removing returns triggers downstream type analysis (`PassID::LocalTypeAnalysis`) and unused statement removal (`PassID::UnusedStatementRemoval`) to propagate cleanup effects through the caller-callee graph (`[src/boomerang/decomp/UnusedReturnRemover.cpp](64-71)`).

Sources: `[src/boomerang/decomp/UnusedReturnRemover.cpp](43-165)`

---

## Diagram: Data Flow within Return Analysis

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Data Flow Stages"]
        G["Exit BasicBlock"] --> H["DefCollector m_col"]
        H --> I["ReturnStatement::updateModifieds()"]
        I --> J["ReturnStatement::m_modifieds"]
        J --> K["ReturnStatement::updateReturns()"]
        K --> L["ReturnStatement::m_returns"]
        L --> M["UnusedReturnRemover"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        N["IRFragment<br/>src/boomerang/db/IRFragment.h"]
        O["DefCollector<br/>src/boomerang/db/DefCollector.h"]
        P["ReturnStatement<br/>src/boomerang/ssl/statements/ReturnStatement.h"]
        Q["UnusedReturnRemover<br/>src/boomerang/decomp/UnusedReturnRemover.cpp"]
    end

    G === N
    H === O
    I === P
    J === P
    K === P
    L === P
    M === Q

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: `[src/boomerang/ssl/statements/ReturnStatement.h](125-153)`, `[src/boomerang/decomp/UnusedReturnRemover.cpp](83-165)`

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/ssl/type/ArrayType.cpp](src/boomerang/ssl/type/ArrayType.cpp)
- [src/boomerang/ssl/type/ArrayType.h](src/boomerang/ssl/type/ArrayType.h)
- [src/boomerang/ssl/type/BooleanType.cpp](src/boomerang/ssl/type/BooleanType.cpp)
- [src/boomerang/ssl/type/BooleanType.h](src/boomerang/ssl/type/BooleanType.h)
- [src/boomerang/ssl/type/CharType.cpp](src/boomerang/ssl/type/CharType.cpp)
- [src/boomerang/ssl/type/CharType.h](src/boomerang/ssl/type/CharType.h)
- [src/boomerang/ssl/type/CompoundType.cpp](src/boomerang/ssl/type/CompoundType.cpp)
- [src/boomerang/ssl/type/CompoundType.h](src/boomerang/ssl/type/CompoundType.h)
- [src/boomerang/ssl/type/FloatType.cpp](src/boomerang/ssl/type/FloatType.cpp)
- [src/boomerang/ssl/type/FloatType.h](src/boomerang/ssl/type/FloatType.h)
- [src/boomerang/ssl/type/FuncType.cpp](src/boomerang/ssl/type/FuncType.cpp)
- [src/boomerang/ssl/type/FuncType.h](src/boomerang/ssl/type/FuncType.h)
- [src/boomerang/ssl/type/IntegerType.cpp](src/boomerang/ssl/type/IntegerType.cpp)
- [src/boomerang/ssl/type/IntegerType.h](src/boomerang/ssl/type/IntegerType.h)
- [src/boomerang/ssl/type/NamedType.cpp](src/boomerang/ssl/type/NamedType.cpp)
- [src/boomerang/ssl/type/NamedType.h](src/boomerang/ssl/type/NamedType.h)
- [src/boomerang/ssl/type/PointerType.cpp](src/boomerang/ssl/type/PointerType.cpp)
- [src/boomerang/ssl/type/PointerType.h](src/boomerang/ssl/type/PointerType.h)
- [src/boomerang/ssl/type/SizeType.cpp](src/boomerang/ssl/type/SizeType.cpp)
- [src/boomerang/ssl/type/SizeType.h](src/boomerang/ssl/type/SizeType.h)
- [src/boomerang/ssl/type/Type.cpp](src/boomerang/ssl/type/Type.cpp)
- [src/boomerang/ssl/type/Type.h](src/boomerang/ssl/type/Type.h)
- [src/boomerang/ssl/type/UnionType.cpp](src/boomerang/ssl/type/UnionType.cpp)
- [src/boomerang/ssl/type/UnionType.h](src/boomerang/ssl/type/UnionType.h)
- [src/boomerang/util/log/Log.cpp](src/boomerang/util/log/Log.cpp)
- [src/boomerang/util/log/Log.h](src/boomerang/util/log/Log.h)
- [tests/regression-tests/expected-outputs/x86/fedora3_true/fedora3_true/fedora3_true.c](tests/regression-tests/expected-outputs/x86/fedora3_true/fedora3_true/fedora3_true.c)
- [tests/unit-tests/boomerang/ssl/type/BooleanTypeTest.cpp](tests/unit-tests/boomerang/ssl/type/BooleanTypeTest.cpp)
- [tests/unit-tests/boomerang/ssl/type/BooleanTypeTest.h](tests/unit-tests/boomerang/ssl/type/BooleanTypeTest.h)
- [tests/unit-tests/boomerang/ssl/type/CharTypeTest.cpp](tests/unit-tests/boomerang/ssl/type/CharTypeTest.cpp)
- [tests/unit-tests/boomerang/ssl/type/CharTypeTest.h](tests/unit-tests/boomerang/ssl/type/CharTypeTest.h)
- [tests/unit-tests/boomerang/ssl/type/FloatTypeTest.cpp](tests/unit-tests/boomerang/ssl/type/FloatTypeTest.cpp)
- [tests/unit-tests/boomerang/ssl/type/FloatTypeTest.h](tests/unit-tests/boomerang/ssl/type/FloatTypeTest.h)
- [tests/unit-tests/boomerang/ssl/type/MeetTest.cpp](tests/unit-tests/boomerang/ssl/type/MeetTest.cpp)
- [tests/unit-tests/boomerang/ssl/type/TypeTest.cpp](tests/unit-tests/boomerang/ssl/type/TypeTest.cpp)
- [tests/unit-tests/boomerang/ssl/type/TypeTest.h](tests/unit-tests/boomerang/ssl/type/TypeTest.h)
- [tests/unit-tests/boomerang/ssl/type/UnionTypeTest.cpp](tests/unit-tests/boomerang/ssl/type/UnionTypeTest.cpp)
- [tests/unit-tests/boomerang/ssl/type/UnionTypeTest.h](tests/unit-tests/boomerang/ssl/type/UnionTypeTest.h)
- [tests/unit-tests/boomerang/type/DataIntervalMapTest.cpp](tests/unit-tests/boomerang/type/DataIntervalMapTest.cpp)
- [tests/unit-tests/boomerang/type/DataIntervalMapTest.h](tests/unit-tests/boomerang/type/DataIntervalMapTest.h)

</details>



## Purpose and Scope

The Boomerang type system provides low-level and high-level type representations for variables, expressions, and memory locations within the decompiler's intermediate representation (IR). It underpins dataflow-based type recovery [src/boomerang/ssl/type/Type.h:199-200](), enabling Boomerang to infer C-compatible data types (such as integers, floating-point numbers, pointers, arrays, structures, and unions) from untyped machine code.

Sources: `[src/boomerang/ssl/type/Type.h:62-67]()`

---

## 4.3.1 Type Hierarchy and Core Base Class

All types inherit from the abstract base class `Type` [src/boomerang/ssl/type/Type.h:68](), which manages a runtime identifier via the `TypeClass` enum [src/boomerang/ssl/type/Type.h:34-48]() and signedness attributes via the `Sign` enum [src/boomerang/ssl/type/Type.h:52-59](). Types are shared using `std::shared_ptr<Type>` (aliased as `SharedType`) [src/boomerang/ssl/type/Type.h:29](), utilizing reference counting for memory safety throughout the analysis pipeline.

The base class defines pure virtual functions that concrete subclasses must implement, including size queries (`getSize`) [src/boomerang/ssl/type/Type.h:155](), C-type string formatting (`getCtype`) [src/boomerang/ssl/type/Type.h:190](), lattice meet operations (`meetWith`) [src/boomerang/ssl/type/Type.h:199-200](), and cloning (`clone`) [src/boomerang/ssl/type/Type.h:152](). It also provides helper methods like `resolvesToTYPE()` [src/boomerang/ssl/type/Type.h:111-121]() to unwrap named types during analysis.

Diagram: Type System Class Hierarchy (Natural Language to Code Entity Space)
```mermaid
classDiagram
    class Type {
        <<abstract>>
        #TypeClass m_id
        +getId() TypeClass
        +getSize() Size
        +getCtype(bool final) QString
        +meetWith(SharedType other, bool &changed, bool useHighestPtr) SharedType
        +clone() SharedType
    }
    class IntegerType {
        -Sign m_sign
        -Size m_size
    }
    class FloatType {
        -Size m_size
    }
    class CharType {
    }
    class BooleanType {
    }
    class PointerType {
        -SharedType m_pointsTo
    }
    class ArrayType {
        -SharedType m_baseType
        -uint64 m_length
    }
    class CompoundType {
        -std::vector~SharedType~ m_types
        -std::vector~QString~ m_names
    }
    class UnionType {
        -UnionEntries m_entries
    }
    class NamedType {
        -QString m_name
    }
    class FuncType {
        -std::shared_ptr~Signature~ m_signature
    }
    class SizeType {
        -Size m_size
    }

    Type <|-- IntegerType : "Integer"
    Type <|-- FloatType : "Float"
    Type <|-- CharType : "Char"
    Type <|-- BooleanType : "Boolean"
    Type <|-- PointerType : "Pointer"
    Type <|-- ArrayType : "Array"
    Type <|-- CompoundType : "Compound"
    Type <|-- UnionType : "Union"
    Type <|-- NamedType : "Named"
    Type <|-- FuncType : "Func"
    Type <|-- SizeType : "Size"
```
Sources: `[src/boomerang/ssl/type/Type.h:34-69](), [src/boomerang/ssl/type/Type.h:111-200]()`

---

## 4.3.2 Concrete Type Subclasses

Boomerang implements distinct subclasses corresponding to each entry in the `TypeClass` enumeration [src/boomerang/ssl/type/Type.h:34-48]():

*   **IntegerType**: Represents signed, unsigned, or unknown signedness integers of arbitrary bit widths (e.g., 8, 16, 32, 64 bits) [src/boomerang/ssl/type/Type.h:40](). Signedness is tracked via the `Sign` enum (`UnsignedStrong`, `Unsigned`, `Unknown`, `Signed`, `SignedStrong`) [src/boomerang/ssl/type/Type.h:52-59]().
*   **FloatType**: Represents floating-point values [src/boomerang/ssl/type/Type.h:41](), typically 32-bit (single) or 64-bit (double) precision.
*   **CharType**: Represents character data [src/boomerang/ssl/type/Type.h:39]().
*   **BooleanType**: Represents boolean flags or single-bit condition codes [src/boomerang/ssl/type/Type.h:38]().
*   **PointerType**: Represents memory addresses pointing to a base type (`getPointsTo()`) [src/boomerang/ssl/type/Type.h:42]().
*   **ArrayType**: Represents homogeneous fixed-length or unbounded arrays (`ARRAY_UNBOUNDED`) [src/boomerang/ssl/type/Type.h:43](), wrapping a base type and length [src/boomerang/ssl/type/ArrayType.cpp:13-17]().
*   **CompoundType**: Represents aggregate structures and classes [src/boomerang/ssl/type/CompoundType.h:18-21]() containing ordered members with specific names, types, and byte/bit offsets [src/boomerang/ssl/type/CompoundType.cpp:90-190](). Supports super-struct and sub-struct relationships [src/boomerang/ssl/type/CompoundType.h:62-66]().
*   **UnionType**: Represents C union constructs where multiple types share overlapping memory locations [src/boomerang/ssl/type/UnionType.h:24-27](), implemented using a sorted map of `UnionEntries` [src/boomerang/ssl/type/UnionType.h:35]().
*   **NamedType**: Wraps user-defined or typedef'd type names (`typedef int MyInt;`) and resolves them dynamically against the global type registry [src/boomerang/ssl/type/NamedType.h](), [src/boomerang/ssl/type/NamedType.cpp:68-77]().
*   **FuncType**: Encapsulates function pointer signatures [src/boomerang/ssl/type/FuncType.cpp:16-20](), referencing a `Signature` object that defines parameters and return types.
*   **SizeType**: Represents raw uninterpreted bit sizes (often used as an intermediate fallback before precise type checking resolves the variable) [src/boomerang/ssl/type/Type.h:47]().

Sources: `[src/boomerang/ssl/type/Type.h:34-48](), [src/boomerang/ssl/type/ArrayType.cpp:13-17](), [src/boomerang/ssl/type/CompoundType.h:18-66](), [src/boomerang/ssl/type/UnionType.h:24-35](), [src/boomerang/ssl/type/NamedType.cpp:68-77]()`

---

## 4.3.3 Lattice Operations: The `meetWith` Mechanism

Type propagation and inference rely on lattice meet operations implemented via `Type::meetWith(...)` [src/boomerang/ssl/type/Type.h:199-200](). Given two conflicting or partially known type hypotheses for a variable, `meetWith` computes their greatest lower bound (or least upper bound depending on the analysis perspective, traditionally called *meet* in Boomerang's dataflow type analysis engine).

If two types are compatible or identical, `meetWith` returns the refined type and sets the `changed` boolean flag if the type information became more specific [src/boomerang/ssl/type/UnionType.h:75](), [src/boomerang/ssl/type/ArrayType.cpp:124-147](). If fundamentally unrelated types clash (e.g., an `IntegerType` and a `FloatType`), `meetWith` automatically constructs a `UnionType` encompassing both alternatives [src/boomerang/ssl/type/ArrayType.cpp:196](), [src/boomerang/ssl/type/NamedType.cpp:108]().

Diagram: Type Meet Lattice Resolution Flow
```mermaid
graph TD
    Start["Call meetWith(otherType, changed, useHighestPtr)"] --> CheckVoid{{"other resolves to Void?"}}
    CheckVoid -- Yes --> ReturnSelf["Return clone/self, unchanged"]
    CheckVoid -- No --> CheckEqual{{"*this == *other?"}}
    CheckEqual -- Yes --> ReturnSelf
    CheckEqual -- No --> CheckCompatible{{"Are types compatible?"}}
    CheckCompatible -- Yes --> RefineType["Compute refined type (e.g. merge sign/width)"]
    RefineType --> SetChanged["Set changed = true"]
    CheckCompatible -- No --> CreateUnion["Create UnionType via createUnion()"]
    CreateUnion --> SetChanged
```
Sources: `[src/boomerang/ssl/type/Type.h:199-200](), [src/boomerang/ssl/type/ArrayType.cpp:124-197](), [src/boomerang/ssl/type/UnionType.cpp:220-245]()`

---

## 4.3.4 Named Types and Global Type Resolution

`NamedType` instances refer to type definitions by name [src/boomerang/ssl/type/NamedType.cpp:15-18](). Boomerang maintains a global static map (`g_namedTypes`) inside `Type.cpp` [src/boomerang/ssl/type/Type.cpp:43]() that maps strings to concrete `SharedType` definitions. 

When analyzing binaries containing debug information or standard library headers, typedefs are registered using `Type::addNamedType(...)` [src/boomerang/ssl/type/Type.cpp:76]() and resolved during code generation or dataflow analysis via `resolvesTo()` [src/boomerang/ssl/type/NamedType.cpp:68-77]().

Sources: `[src/boomerang/ssl/type/Type.cpp:43-98](), [src/boomerang/ssl/type/NamedType.cpp:15-77]()`

---

## 4.3.5 Testing the Type System

The type system and its lattice operations are rigorously validated through unit tests located in `tests/unit-tests/boomerang/ssl/type/` [tests/unit-tests/boomerang/ssl/type/MeetTest.cpp](). 

`MeetTest` uses data-driven QTest tables (`testMeet_data`) [tests/unit-tests/boomerang/ssl/type/MeetTest.cpp:55]() to verify lattice meet behavior across all type combinations, ensuring that merging types produces expected target results without corrupting input operands [tests/unit-tests/boomerang/ssl/type/MeetTest.cpp:30-47]().

Sources: `[tests/unit-tests/boomerang/ssl/type/MeetTest.cpp:30-59]()`

---

# Page: Visitors and Modifiers

# Visitors and Modifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/ssl/RTL.cpp](src/boomerang/ssl/RTL.cpp)
- [src/boomerang/ssl/RTL.h](src/boomerang/ssl/RTL.h)
- [src/boomerang/util/ExpDotWriter.cpp](src/boomerang/util/ExpDotWriter.cpp)
- [src/boomerang/util/ExpDotWriter.h](src/boomerang/util/ExpDotWriter.h)
- [src/boomerang/visitor/CMakeLists.txt](src/boomerang/visitor/CMakeLists.txt)
- [src/boomerang/visitor/expmodifier/CallBypasser.cpp](src/boomerang/visitor/expmodifier/CallBypasser.cpp)
- [src/boomerang/visitor/expmodifier/ExpAddressSimplifier.h](src/boomerang/visitor/expmodifier/ExpAddressSimplifier.h)
- [src/boomerang/visitor/expmodifier/ExpArithSimplifier.cpp](src/boomerang/visitor/expmodifier/ExpArithSimplifier.cpp)
- [src/boomerang/visitor/expmodifier/ExpArithSimplifier.h](src/boomerang/visitor/expmodifier/ExpArithSimplifier.h)
- [src/boomerang/visitor/expmodifier/ExpCastInserter.cpp](src/boomerang/visitor/expmodifier/ExpCastInserter.cpp)
- [src/boomerang/visitor/expmodifier/ExpCastInserter.h](src/boomerang/visitor/expmodifier/ExpCastInserter.h)
- [src/boomerang/visitor/expmodifier/ExpModifier.cpp](src/boomerang/visitor/expmodifier/ExpModifier.cpp)
- [src/boomerang/visitor/expmodifier/ExpModifier.h](src/boomerang/visitor/expmodifier/ExpModifier.h)
- [src/boomerang/visitor/expmodifier/ExpSimplifier.cpp](src/boomerang/visitor/expmodifier/ExpSimplifier.cpp)
- [src/boomerang/visitor/expmodifier/ExpSimplifier.h](src/boomerang/visitor/expmodifier/ExpSimplifier.h)
- [src/boomerang/visitor/expmodifier/ExpSubscriptReplacer.cpp](src/boomerang/visitor/expmodifier/ExpSubscriptReplacer.cpp)
- [src/boomerang/visitor/expmodifier/ExpSubscriptReplacer.h](src/boomerang/visitor/expmodifier/ExpSubscriptReplacer.h)
- [src/boomerang/visitor/expmodifier/ExpSubscripter.cpp](src/boomerang/visitor/expmodifier/ExpSubscripter.cpp)
- [src/boomerang/visitor/expmodifier/SimpExpModifier.cpp](src/boomerang/visitor/expmodifier/SimpExpModifier.cpp)
- [src/boomerang/visitor/expmodifier/SimpExpModifier.h](src/boomerang/visitor/expmodifier/SimpExpModifier.h)
- [src/boomerang/visitor/expvisitor/ExpVisitor.cpp](src/boomerang/visitor/expvisitor/ExpVisitor.cpp)
- [src/boomerang/visitor/expvisitor/ExpVisitor.h](src/boomerang/visitor/expvisitor/ExpVisitor.h)
- [src/boomerang/visitor/stmtmodifier/StmtSubscriptReplacer.cpp](src/boomerang/visitor/stmtmodifier/StmtSubscriptReplacer.cpp)
- [src/boomerang/visitor/stmtmodifier/StmtSubscriptReplacer.h](src/boomerang/visitor/stmtmodifier/StmtSubscriptReplacer.h)
- [tests/unit-tests/boomerang/visitor/expmodifier/ExpAddrSimplifierTest.cpp](tests/unit-tests/boomerang/visitor/expmodifier/ExpAddrSimplifierTest.cpp)
- [tests/unit-tests/boomerang/visitor/expmodifier/ExpArithSimplifierTest.cpp](tests/unit-tests/boomerang/visitor/expmodifier/ExpArithSimplifierTest.cpp)
- [tests/unit-tests/boomerang/visitor/expmodifier/ExpSimplifierTest.cpp](tests/unit-tests/boomerang/visitor/expmodifier/ExpSimplifierTest.cpp)

</details>



The visitor and modifier framework in Boomerang provides a structured, extensible architecture for traversing, inspecting, and transforming Intermediate Representation (IR) trees—specifically expressions (`Exp`) and statements (`Statement`). By utilizing the Visitor and Modifier design patterns, compiler passes can perform operations like constant folding, arithmetic simplification, SSA subscripting, type cast insertion, and call bypassing without cluttering IR node classes with massive switch-case blocks.

---

## 1. The Visitor/Modifier Framework (`ExpVisitor`, `ExpModifier`, `StmtVisitor`, `StmtModifier`)

Boomerang divides tree traversals into two orthogonal dimensions:
1. **Inspection vs. Transformation**: Visitors (`ExpVisitor`, `StmtVisitor`) are read-only traversals used to find properties or patterns (e.g., finding used locations or constants). Modifiers (`ExpModifier`, `StmtModifier`) allow nodes to be rewritten, replaced, or annotated during traversal.
2. **Granularity**: Expression-level handlers (`ExpVisitor`, `ExpModifier`) operate on expression trees (`Exp`, `Unary`, `Binary`, `Const`, `Location`, etc.), while statement-level handlers (`StmtVisitor`, `StmtModifier`) iterate over statements (`Assign`, `CallStatement`, `BranchStatement`, etc.) and invoke expression modifiers on their sub-expressions.

The base class `ExpModifier` defines pre-modification (`preModify`) and post-modification (`postModify`) hooks for each expression subclass [src/boomerang/visitor/expmodifier/ExpModifier.h:37-111]().

```mermaid
graph TD
    EM["ExpModifier"] --> US["ExpSimplifier"]
    EM --> EA["ExpArithSimplifier"]
    EM --> EC["ExpCastInserter"]
    EM --> CB["CallBypasser"]
    EM --> ES["ExpSubscripter"]
    SM["StmtModifier"] --> SS["StmtSubscripter"]
    SM --> SC["StmtCastInserter"]

    subsch["Sources"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [src/boomerang/visitor/expmodifier/ExpModifier.h:37-111](), [src/boomerang/visitor/CMakeLists.txt:10-52]()*

---

## 2. Expression Simplifiers (`ExpSimplifier`, `ExpArithSimplifier`, `ExpAddressSimplifier`)

Simplifiers clean up and canonicalize IR expressions, reducing redundancy and executing constant folding.

### `ExpSimplifier`
`ExpSimplifier` handles algebraic, logical, and bitwise simplifications [src/boomerang/visitor/expmodifier/ExpSimplifier.cpp:25-115](). Key transformations include:
- **Constant Folding**: Evaluating binary operations where both operands are `Const` instances (e.g., `100 + 10` becomes `110`) [src/boomerang/visitor/expmodifier/ExpSimplifier.cpp:125-185]().
- **Double Negation / Inversion**: Simplifying `-(-x)` to `x`, `~~k` to `k`, and cancelling nested address-of/memory-of operations (`&(*ptr)` or `*(&addr)`) [src/boomerang/visitor/expmodifier/ExpSimplifier.cpp:74-78]().
- **De Morgan's Laws**: Transforming expressions like `~(x & y)` into `~x | ~y` and `!(x && y)` into `!x || !y` [src/boomerang/visitor/expmodifier/ExpSimplifier.cpp:91-112]().
- **Relational Inversions**: Simplifying `!(x == y)` into `x != y` [src/boomerang/visitor/expmodifier/ExpSimplifier.cpp:29-51]().

### `ExpArithSimplifier`
`ExpArithSimplifier` specializes in simplifying top-level addition and subtraction chains [src/boomerang/visitor/expmodifier/ExpArithSimplifier.h:18-37](). It partitions an expression into positive non-integer terms, negative non-integer terms, and integer constants [src/boomerang/visitor/expmodifier/ExpArithSimplifier.cpp:33-36](). It then cancels matching duplicate terms from opposing lists and aggregates constants [src/boomerang/visitor/expmodifier/ExpArithSimplifier.cpp:39-90]().

```mermaid
graph TD
    Expr["Binary (+/-)"] --> Part["partitionTerms()"]
    Part --> Cancel["cancelDuplicates()"]
    Cancel --> Accum["Accumulate Integers"]
    Accum --> Rebuild["Rebuild Simplified Exp"]

    subsch["Sources"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [src/boomerang/visitor/expmodifier/ExpArithSimplifier.cpp:25-90](), [src/boomerang/visitor/expmodifier/ExpArithSimplifier.h:18-37]() *

---

## 3. Subscripters and SSA Transformations (`ExpSubscripter`, `StmtSubscripter`)

To convert programs into Static Single Assignment (SSA) form and maintain variable versions, Boomerang uses subscripter modifiers:
- `ExpSubscripter` and `StmtSubscripter` wrap variable references with reaching definition information, producing `RefExp` nodes (e.g., transforming `eax` into `eax{10}` referencing statement 10) [src/boomerang/visitor/CMakeLists.txt:31,44]().
- `ExpSubscriptReplacer` and `StmtSubscriptReplacer` substitute specific reaching definitions with new expressions or statements during dataflow propagation and SSA elimination (`FromSSAForm`) [src/boomerang/visitor/CMakeLists.txt:32,45]().

---

## 4. Cast Inserters (`ExpCastInserter`, `StmtCastInserter`)

Type recovery in Boomerang relies on inferring types for expressions and inserting explicit type casts (`TypedExp`) where implicit conversions would otherwise cause type mismatches [src/boomerang/visitor/expmodifier/ExpCastInserter.cpp:22-141]().

`ExpCastInserter` performs two primary tasks:
1. **Signedness Checking (`checkSignedness`)**: Inspects expressions against required signedness (e.g., in unsigned comparisons like `opLessUns` or bit-shifts `opShR`), inserting an explicit `TypedExp` with an `IntegerType` cast if the current type signedness does not match [src/boomerang/visitor/expmodifier/ExpCastInserter.cpp:22-43, 89-125]().
2. **Memory Reference Typing (`checkMemofType`)**: Ensures that memory references (`m[...]`) have pointer types consistent with the statement's expected type definition [src/boomerang/visitor/expmodifier/ExpCastInserter.cpp:52-65]().

---

## 5. CallBypasser

When analysing procedures, expressions often reference variables defined by function calls (`RefExp` pointing to a `CallStatement`). The `CallBypasser` modifier eliminates these temporary call-site definitions by replacing them with the argument or return values propagated through the call boundary [src/boomerang/visitor/expmodifier/CallBypasser.cpp:17-55]().

When visiting a `RefExp` whose definition is a `CallStatement`, `CallBypasser` invokes `CallStatement::bypassRef()` and recursively re-visits the result if modifications occurred [src/boomerang/visitor/expmodifier/CallBypasser.cpp:23-49]().

```mermaid
graph TD
    Start["CallBypasser::postModify(RefExp)"] --> CheckDef{"def is CallStatement?"}
    CheckDef -->|Yes| Bypass["CallStatement::bypassRef()"]
    CheckDef -->|No| ReturnOriginal["Return Original RefExp"]
    Bypass --> WasChanged{"Changed?"}
    WasChanged -->|Yes| Recurse["Recursive CallBypasser Accept"]
    WasChanged -->|No| ReturnBypassed["Return Bypassed Exp"]
    Recurse --> ReturnBypassed

    subsch["Sources"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [src/boomerang/visitor/expmodifier/CallBypasser.cpp:17-55]() *

---

# Page: Decompilation Engine

# Decompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp](src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp)
- [src/boomerang/db/BasicBlock.cpp](src/boomerang/db/BasicBlock.cpp)
- [src/boomerang/db/BasicBlock.h](src/boomerang/db/BasicBlock.h)
- [src/boomerang/db/IRFragment.cpp](src/boomerang/db/IRFragment.cpp)
- [src/boomerang/db/IRFragment.h](src/boomerang/db/IRFragment.h)
- [src/boomerang/db/proc/ProcCFG.cpp](src/boomerang/db/proc/ProcCFG.cpp)
- [src/boomerang/db/proc/ProcCFG.h](src/boomerang/db/proc/ProcCFG.h)
- [src/boomerang/db/proc/UserProc.cpp](src/boomerang/db/proc/UserProc.cpp)
- [src/boomerang/db/proc/UserProc.h](src/boomerang/db/proc/UserProc.h)
- [src/boomerang/decomp/ProcDecompiler.cpp](src/boomerang/decomp/ProcDecompiler.cpp)
- [src/boomerang/decomp/ProcDecompiler.h](src/boomerang/decomp/ProcDecompiler.h)
- [src/boomerang/passes/CMakeLists.txt](src/boomerang/passes/CMakeLists.txt)
- [src/boomerang/passes/Pass.h](src/boomerang/passes/Pass.h)
- [src/boomerang/passes/PassManager.cpp](src/boomerang/passes/PassManager.cpp)
- [src/boomerang/passes/PassManager.h](src/boomerang/passes/PassManager.h)
- [src/boomerang/passes/early/FragSimplifyPass.cpp](src/boomerang/passes/early/FragSimplifyPass.cpp)
- [src/boomerang/passes/early/FragSimplifyPass.h](src/boomerang/passes/early/FragSimplifyPass.h)
- [src/boomerang/passes/early/StatementInitPass.cpp](src/boomerang/passes/early/StatementInitPass.cpp)
- [src/boomerang/ssl/statements/PhiAssign.cpp](src/boomerang/ssl/statements/PhiAssign.cpp)
- [src/boomerang/util/CFGDotWriter.cpp](src/boomerang/util/CFGDotWriter.cpp)
- [tests/regression-tests/regression-tester.py](tests/regression-tests/regression-tester.py)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.cpp](tests/unit-tests/boomerang/db/proc/UserProcTest.cpp)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.h](tests/unit-tests/boomerang/db/proc/UserProcTest.h)

</details>



The decompilation engine serves as the analysis core of Boomerang, responsible for transforming low-level control flow graphs and Register Transfer Lists (RTLs) into optimized, structured, and typed high-level representations. The orchestration centers around the `ProcDecompiler` driver [src/boomerang/decomp/ProcDecompiler.cpp:28-30], which processes procedure databases (`UserProc`) [src/boomerang/db/proc/UserProc.h:53] through a pipeline of passes managed by the `PassManager` [src/boomerang/passes/PassManager.cpp:47-97].

Title: Decompilation Engine Core Architecture
```mermaid
graph TD
  A["UserProc"] -->|Contains| B["ProcCFG"]
  A -->|Maintained by| C["DataFlow"]
  D["ProcDecompiler"] -->|Drives| A
  D -->|Executes| E["PassManager"]
  E -->|Runs| F["IPass"]
  F -->|Updates| A
```
Sources: [src/boomerang/db/proc/UserProc.h:53](), [src/boomerang/decomp/ProcDecompiler.cpp:28-30](), [src/boomerang/passes/PassManager.cpp:47-97]()

---

## 5.1 UserProc and the Procedure CFG

Each function under analysis is represented by a `UserProc` object, which tracks execution status (`ProcStatus`), symbol mappings, local variables, parameters, and proven facts [src/boomerang/db/proc/UserProc.h:26-198]. The control flow structure of the procedure is encapsulated in a `ProcCFG`, composed of `IRFragment` nodes that hold sequential RTL blocks [src/boomerang/db/proc/ProcCFG.cpp:29-33]. 

For details on procedure status tracking, symbol maps, local variable management, CFG compression, and DOT output serialization, see [UserProc and the Procedure CFG](#5.1).

Sources: [src/boomerang/db/proc/UserProc.h:26-198](), [src/boomerang/db/proc/ProcCFG.cpp:29-33]()

---

## 5.2 ProcDecompiler Driver

The `ProcDecompiler` class implements the recursive decompilation algorithm over the call graph [src/boomerang/decomp/ProcDecompiler.cpp:28-33]. It coordinates early, middle, and late decompilation phases, handles recursive strongly connected components (SCCs) via recursion groups, and resolves indirect jumps using the `IndirectJumpAnalyzer` [src/boomerang/decomp/ProcDecompiler.cpp:16,128-155].

For details on the traversal strategy, phase ordering, recursion cycle handling, and liveness analysis, see [ProcDecompiler Driver](#5.2).

Sources: [src/boomerang/decomp/ProcDecompiler.cpp:28-36](), [src/boomerang/decomp/ProcDecompiler.cpp:128-155]()

Title: Decompilation Pipeline Phases
```mermaid
graph LR
  U["UserProc"] -->|Early Phase| E["StatementInit / Propagation"]
  E -->|Middle Phase| M["Preservation / Fixes"]
  M -->|Late Phase| L["Type Analysis / SSA Removal"]
  L -->|Output| C["CCodeGenerator"]
```
Sources: [src/boomerang/decomp/ProcDecompiler.cpp:75-139]()

---

## 5.3 Dataflow Analysis and SSA Form

Boomerang transforms procedure variables into Static Single Assignment (SSA) form to enable precise dataflow tracking. This involves computing dominators using the Lengauer-Tarjan algorithm, calculating dominance frontiers, placing $\phi$-assignments (`PhiAssign`), and renaming block variables via `BlockVarRenamePass` [src/boomerang/passes/PassManager.cpp:54-56].

For details on dominance algorithms, $\phi$-node placement, implicit definitions, and escape analysis, see [Dataflow Analysis and SSA Form](#5.3).

Sources: [src/boomerang/passes/PassManager.cpp:54-56]()

---

## 5.4 Pass Manager and Pass Catalogue

The `PassManager` singleton maintains a registry of transformation passes mapped by `PassID` [src/boomerang/passes/PassManager.cpp:47-86]. Each pass implements the `IPass` interface [src/boomerang/passes/Pass.h:54-75], providing procedure-local or global modifications ranging from constant propagation and branch analysis to SSA elimination and unused statement removal.

For details on the pass execution registry, pass-specific behaviors, and the complete catalogue of early, dataflow, call, middle, and late passes, see [Pass Manager and Pass Catalogue](#5.4).

Sources: [src/boomerang/passes/PassManager.cpp:47-86](), [src/boomerang/passes/Pass.h:19-75]()

---

## 5.5 Type Recovery

Type recovery infers high-level data types for expressions, memory locations, parameters, and local variables. It utilizes the `ITypeRecovery` interface, driven by Dataflow Analysis (DFA) type recovery plugins (`DFATypeRecovery`) and local type analysis passes (`LocalTypeAnalysisPass`) to propagate constraints and insert necessary casts [src/boomerang/db/proc/UserProc.cpp:18], [src/boomerang/passes/PassManager.cpp:71].

For details on the type lattice, type recovery algorithms, local type analysis, and cast insertion mechanisms, see [Type Recovery](#5.5).

Sources: [src/boomerang/db/proc/UserProc.cpp:18](), [src/boomerang/passes/PassManager.cpp:71]()

---

# Page: UserProc and the Procedure CFG

# UserProc and the Procedure CFG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp](src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp)
- [src/boomerang/db/BasicBlock.cpp](src/boomerang/db/BasicBlock.cpp)
- [src/boomerang/db/BasicBlock.h](src/boomerang/db/BasicBlock.h)
- [src/boomerang/db/IRFragment.cpp](src/boomerang/db/IRFragment.cpp)
- [src/boomerang/db/IRFragment.h](src/boomerang/db/IRFragment.h)
- [src/boomerang/db/proc/ProcCFG.cpp](src/boomerang/db/proc/ProcCFG.cpp)
- [src/boomerang/db/proc/ProcCFG.h](src/boomerang/db/proc/ProcCFG.h)
- [src/boomerang/db/proc/UserProc.cpp](src/boomerang/db/proc/UserProc.cpp)
- [src/boomerang/db/proc/UserProc.h](src/boomerang/db/proc/UserProc.h)
- [src/boomerang/decomp/ProcDecompiler.cpp](src/boomerang/decomp/ProcDecompiler.cpp)
- [src/boomerang/decomp/ProcDecompiler.h](src/boomerang/decomp/ProcDecompiler.h)
- [src/boomerang/passes/CMakeLists.txt](src/boomerang/passes/CMakeLists.txt)
- [src/boomerang/passes/Pass.h](src/boomerang/passes/Pass.h)
- [src/boomerang/passes/PassManager.cpp](src/boomerang/passes/PassManager.cpp)
- [src/boomerang/passes/PassManager.h](src/boomerang/passes/PassManager.h)
- [src/boomerang/passes/early/FragSimplifyPass.cpp](src/boomerang/passes/early/FragSimplifyPass.cpp)
- [src/boomerang/passes/early/FragSimplifyPass.h](src/boomerang/passes/early/FragSimplifyPass.h)
- [src/boomerang/passes/early/StatementInitPass.cpp](src/boomerang/passes/early/StatementInitPass.cpp)
- [src/boomerang/ssl/statements/PhiAssign.cpp](src/boomerang/ssl/statements/PhiAssign.cpp)
- [src/boomerang/util/CFGDotWriter.cpp](src/boomerang/util/CFGDotWriter.cpp)
- [tests/regression-tests/regression-tester.py](tests/regression-tests/regression-tester.py)
- [tests/unit-tests/TestUtils.cpp](tests/unit-tests/TestUtils.cpp)
- [tests/unit-tests/TestUtils.h](tests/unit-tests/TestUtils.h)
- [tests/unit-tests/boomerang/db/BasicBlockTest.cpp](tests/unit-tests/boomerang/db/BasicBlockTest.cpp)
- [tests/unit-tests/boomerang/db/BasicBlockTest.h](tests/unit-tests/boomerang/db/BasicBlockTest.h)
- [tests/unit-tests/boomerang/db/CMakeLists.txt](tests/unit-tests/boomerang/db/CMakeLists.txt)
- [tests/unit-tests/boomerang/db/IRFragmentTest.cpp](tests/unit-tests/boomerang/db/IRFragmentTest.cpp)
- [tests/unit-tests/boomerang/db/IRFragmentTest.h](tests/unit-tests/boomerang/db/IRFragmentTest.h)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.cpp](tests/unit-tests/boomerang/db/proc/UserProcTest.cpp)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.h](tests/unit-tests/boomerang/db/proc/UserProcTest.h)

</details>



The `UserProc` class and its associated Procedure Control Flow Graph (`ProcCFG`) form the core representation of an analyzed function in Boomerang. While abstract library functions are represented by `LibProc`, binary functions whose machine code and intermediate representation (IR) are fully available are instantiated as `UserProc` instances. This page details the internal state of `UserProc`, its tracking of variables, parameters, and proven facts, its integration with `ProcCFG`, and its rendering and structural transformations.

Sources: `src/boomerang/db/proc/UserProc.h:50-57`(), `src/boomerang/db/proc/UserProc.cpp:48-53`()

---

## 1. UserProc State and Lifecycle Management

A `UserProc` object inherits from `Function` and maintains the entire intermediate decompilation context for a single function address. This state includes its execution lifecycle stage (`ProcStatus`), a mapping of machine-dependent expressions to symbolic names, local variables, parameters, and proven mathematical facts.

### ProcStatus Lifecycle
The decompilation state of a `UserProc` is tracked using the `ProcStatus` strongly-typed enumeration, ensuring procedures progress through defined analysis phases:

* `ProcStatus::Undecoded`: The procedure has been identified via symbol tables or control flow transfers, but its machine instructions have not yet been decoded.
* `ProcStatus::Decoded`: Instructions have been decoded into a low-level CFG and lifted into Register Transfer Language (RTL) fragments.
* `ProcStatus::Visited`: The procedure is actively being traversed during recursive decompilation (`ProcDecompiler`).
* `ProcStatus::InCycle`: The procedure is part of a strongly connected component (recursion group) in the call graph and awaits group-level analysis.
* `ProcStatus::Preserveds`: Preservation analysis has evaluated which registers and stack locations are preserved across calls.
* `ProcStatus::MiddleDone`: Intermediate analyses (SSA conversion, constant propagation, type inference) are complete.
* `ProcStatus::FinalDone`: Late optimizations, SSA removal, and parameter/local searches have finished.
* `ProcStatus::CodegenDone`: High-level C source code has been emitted for this procedure.

Sources: `src/boomerang/db/proc/UserProc.h:26-36`(), `src/boomerang/decomp/ProcDecompiler.cpp:39-169`()

### Symbol Maps, Locals, and Proven Facts
`UserProc` maintains several key data repositories:
* **Symbol Map (`SymbolMap`)**: A multimap (`std::multimap<SharedConstExp, SharedExp, lessExpStar>`) linking machine-dependent memory or register expressions (e.g., `m[r28{0} - 8]`) to high-level symbolic names or typed variables.
* **Parameters and Locals**: Managed via `StatementList` containers (`m_parameters`), mapping explicit function arguments and stack/register locals to their corresponding SSA declarations.
* **Proven Facts (`m_provenTrue`)**: A cache (`ExpExpMap`) storing proven mathematical or relational equivalences discovered during analysis (e.g., mapping an expression to a simplified constant or register relation).

Sources: `src/boomerang/db/proc/UserProc.h:55-70`(), `src/boomerang/db/proc/UserProc.cpp:68-83`()

```mermaid
graph TD
    UP["UserProc"] --> Status["ProcStatus (Undecoded -> CodegenDone)"]
    UP --> CFG["ProcCFG (m_cfg)"]
    UP --> DF["DataFlow (m_df)"]
    UP --> SymbolMap["SymbolMap (m_symbolMap)"]
    UP --> Params["Parameters (m_parameters)"]
    UP --> Proven["Proven Facts (m_provenTrue)"]
    
    CFG --> Frag["IRFragment"]
    Frag --> BB["BasicBlock"]
    Frag --> RTLs["RTLList"]
    RTLs --> RTL["RTL"]
    RTL --> Stmt["Statement / Assign / CallStatement"]
```
*Sources: `src/boomerang/db/proc/UserProc.h:50-116`(), `src/boomerang/db/proc/ProcCFG.cpp:29-33`()*

---

## 2. Procedure CFG (`ProcCFG`) and IR Fragments (`IRFragment`)

The control flow graph of a `UserProc` is encapsulated by `ProcCFG`, which manages a collection of `IRFragment` nodes. 

### Fragment Architecture
Unlike raw machine-instruction basic blocks (`BasicBlock`), `IRFragment` nodes encapsulate high-level IR (`RTLList`) statements. A `ProcCFG` is constructed by lifting machine instructions into `BasicBlock` structures and subsequently converting or wrapping them into `IRFragment` containers.

Key operations provided by `ProcCFG`:
* `createFragment(FragType fragType, std::unique_ptr<RTLList> rtls, BasicBlock *bb)`: Allocates and registers a new IR fragment within the procedure.
* `splitFragment(IRFragment *frag, Address splitAddr)`: Dynamically splits an existing fragment at a specific instruction address, updating control flow edges.
* `removeFragment(IRFragment *frag)`: Unlinks and deletes a fragment, adjusting predecessor and successor edge arrays and removing incoming calls if necessary.
* `isWellFormed()`: Validates that all constituent fragments belong to the owning `UserProc` and that bi-directional edge pointers between predecessors and successors are consistent.

Sources: `src/boomerang/db/proc/ProcCFG.cpp:29-72`(), `src/boomerang/db/proc/ProcCFG.cpp:75-106`(), `src/boomerang/db/proc/ProcCFG.cpp:109-153`(), `src/boomerang/db/proc/ProcCFG.cpp:205-234`()

```mermaid
graph LR
    ProcDecompiler["ProcDecompiler::tryDecompileRecursive"] -->|executes| PassInit["PassManager::executePass(PassID::StatementInit)"]
    PassInit -->|numbers stmts| NumStmts["UserProc::numberStatements"]
    NumStmts --> Early["earlyDecompile"]
    Early --> CheckCallees["Decode / Decompile Callees"]
    CheckCallees --> Middle["middleDecompile"]
    Middle --> Late["lateDecompile"]
    Late --> FinalDone["UserProc::setStatus(ProcStatus::FinalDone)"]
```
*Sources: `src/boomerang/decomp/ProcDecompiler.cpp:33-169`(), `src/boomerang/db/proc/UserProc.cpp:135-146`()*

---

## 3. CFG Compression and GraphViz Output

To facilitate debugging, visualization, and structural analysis, Boomerang provides utilities to serialize procedure control flow and dataflow graphs into Graphviz (`.dot`) formats.

* **CFG Compression (`CFGCompressor`)**: Optimizes the CFG topology by collapsing redundant linear sequences of single-predecessor/single-successor fragments into unified blocks, reducing graph complexity prior to structuring passes.
* **Dot Serialization (`CFGDotWriter`, `DFGWriter`, `UseGraphWriter`)**: Translates `ProcCFG` nodes, edges, statements, and dataflow links into human-readable DOT text files, allowing developers to visually inspect SSA subscript assignments, dominance trees, and expression use-def chains.

Sources: `src/boomerang/db/proc/UserProc.cpp:30-35`(), `src/boomerang/util/CFGDotWriter.cpp`()

---

## 4. Unit Testing and Verification

`UserProc` and `ProcCFG` behaviors are extensively covered by unit tests in the test suite. These tests verify statement removal, assignment insertion, parameter management, and signature promotion.

* `UserProcTest::testRemoveStatement`: Verifies that statements are cleanly unlinked from fragments and that dependent cached proven facts (`m_provenTrue`) are purged.
* `UserProcTest::testInsertAssignAfter`: Validates correct insertion order of `Assign` statements into specific RTL containers or entry fragments.
* `UserProcTest::testIsNoReturn`: Tests detection of non-returning procedures (e.g., functions terminating with `exit` or infinite loops).

Sources: `tests/unit-tests/boomerang/db/proc/UserProcTest.cpp:39-165`(), `tests/unit-tests/boomerang/db/proc/UserProc.h:20-58`()

---

# Page: ProcDecompiler Driver

# ProcDecompiler Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp](src/boomerang-plugins/codegen/c/CCodeGenerator.cpp)
- [src/boomerang-plugins/codegen/c/CCodeGenerator.h](src/boomerang-plugins/codegen/c/CCodeGenerator.h)
- [src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp](src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp)
- [src/boomerang/db/BasicBlock.cpp](src/boomerang/db/BasicBlock.cpp)
- [src/boomerang/db/BasicBlock.h](src/boomerang/db/BasicBlock.h)
- [src/boomerang/db/IRFragment.cpp](src/boomerang/db/IRFragment.cpp)
- [src/boomerang/db/IRFragment.h](src/boomerang/db/IRFragment.h)
- [src/boomerang/db/proc/ProcCFG.cpp](src/boomerang/db/proc/ProcCFG.cpp)
- [src/boomerang/db/proc/ProcCFG.h](src/boomerang/db/proc/ProcCFG.h)
- [src/boomerang/decomp/IndirectJumpAnalyzer.cpp](src/boomerang/decomp/IndirectJumpAnalyzer.cpp)
- [src/boomerang/decomp/IndirectJumpAnalyzer.h](src/boomerang/decomp/IndirectJumpAnalyzer.h)
- [src/boomerang/decomp/InterferenceFinder.cpp](src/boomerang/decomp/InterferenceFinder.cpp)
- [src/boomerang/decomp/LivenessAnalyzer.cpp](src/boomerang/decomp/LivenessAnalyzer.cpp)
- [src/boomerang/decomp/ProcDecompiler.cpp](src/boomerang/decomp/ProcDecompiler.cpp)
- [src/boomerang/decomp/ProcDecompiler.h](src/boomerang/decomp/ProcDecompiler.h)
- [src/boomerang/decomp/UnusedReturnRemover.cpp](src/boomerang/decomp/UnusedReturnRemover.cpp)
- [src/boomerang/decomp/UnusedReturnRemover.h](src/boomerang/decomp/UnusedReturnRemover.h)
- [src/boomerang/passes/early/StatementInitPass.cpp](src/boomerang/passes/early/StatementInitPass.cpp)
- [src/boomerang/passes/late/UnusedParamRemovalPass.h](src/boomerang/passes/late/UnusedParamRemovalPass.h)
- [src/boomerang/ssl/statements/PhiAssign.cpp](src/boomerang/ssl/statements/PhiAssign.cpp)
- [src/boomerang/util/CFGDotWriter.cpp](src/boomerang/util/CFGDotWriter.cpp)
- [src/boomerang/util/CFGDotWriter.h](src/boomerang/util/CFGDotWriter.h)
- [tests/regression-tests/regression-tester.py](tests/regression-tests/regression-tester.py)

</details>



## Purpose and Scope
The `ProcDecompiler` driver is the core orchestration engine responsible for driving the decompilation of individual procedures (`UserProc`) and traversing the program's interprocedural call graph [src/boomerang/decomp/ProcDecompiler.cpp:33](). It manages the recursive decompilation workflow, enforces phase ordering (early, middle, and late passes), detects and resolves strongly connected components (cycles/recursion groups), handles indirect jump resolution, and coordinates liveness and interference analyses.

---

## 1. Recursive Decompilation over the Call Graph (`ProcDecompiler`)

The primary entry point for procedure decompilation is `ProcDecompiler::decompileRecursive(UserProc *proc)` [src/boomerang/decomp/ProcDecompiler.cpp:33](), which delegates to `tryDecompileRecursive(UserProc *proc)` [src/boomerang/decomp/ProcDecompiler.cpp:39](). 

The driver maintains a call stack (`m_callStack`) to track active procedure ancestry during a depth-first search (DFS) over the call graph [src/boomerang/decomp/ProcDecompiler.cpp:69](). If a callee has not been decoded yet (e.g., discovered via switch analysis or indirect flow), `Prog::reDecode` is invoked [src/boomerang/decomp/ProcDecompiler.cpp:59]().

```mermaid
graph TD
    A["ProcDecompiler::decompileRecursive"] --> B["ProcDecompiler::tryDecompileRecursive"]
    B --> C{{"proc->isDecompiled()?"}}
    C -- Yes --> D["Return FinalDone"]
    C -- No --> E{{"proc->getStatus() < Decoded?"}}
    E -- Yes --> F["Prog::reDecode(proc)"]
    E -- No --> G["Push proc to m_callStack"]
    F --> G
    G --> H["Early Phase: StatementInitPass"]
    H --> I{{"decodeChildren setting enabled?"}}
    I -- Yes --> J["Iterate CFG Call Fragments"]
    J --> K["decompileCallee(callee, proc)"]
    K --> L["Middle Phase & Late Phase / SCC Analysis"]
    I -- No --> L
    L --> M["Pop proc from m_callStack"]
```
Sources: `src/boomerang/decomp/ProcDecompiler.cpp:33-169`

---

## 2. Decompilation Phases: Early, Middle, and Late

`ProcDecompiler` sequences procedure analysis into three distinct operational phases, orchestrated via the `PassManager` and individual pass implementations.

### Early Phase
Triggered upon initial visit to a procedure, the early phase initializes low-level representations and lifts machine instructions into Intermediate Representation (IR) fragments within the procedure's `ProcCFG`:
- Executes `PassID::StatementInit` via `StatementInitPass` [src/boomerang/decomp/ProcDecompiler.cpp:75]() to clear previous state, lift instructions using the active `IFrontEnd` [src/boomerang/passes/early/StatementInitPass.cpp:31](), and prune unreachable control flow edges for `noreturn` calls [src/boomerang/passes/early/StatementInitPass.cpp:43]().
- Numbers statements (`proc->numberStatements()`) [src/boomerang/decomp/ProcDecompiler.cpp:78]() to establish a total ordering for SSA renaming and dataflow analysis.

### Middle Phase
Once callees (if any) are processed, `middleDecompile` executes core dataflow analyses, SSA construction, constant propagation, and type recovery. If a procedure is part of an un-analyzed recursion group (`ProcStatus::InCycle`), middle and late decompilation are deferred until the entire strongly connected component (SCC) is reached on the call stack [src/boomerang/decomp/ProcDecompiler.cpp:135]().

### Late Phase
`lateDecompile` finalizes the procedure's IR by converting out of SSA form (`FromSSAForm`), performing branch analysis, removing unused statements and parameters, and preparing the procedure structures for control flow structuring [src/boomerang/6-code-generation.md]() and backend C code generation (`CCodeGenerator`) [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:55]().

```mermaid
graph LR
    subgraph "ProcDecompiler Phases"
        P1["Early Decompilation\nStatementInitPass\nStatement Numbering"] --> P2["Middle Decompilation\nSSA Form & Dominators\nDataflow & Type Recovery"]
        P2 --> P3["Late Decompilation\nFromSSAForm\nUnused Removal\nCodegen Prep"]
    end
```
Sources: `src/boomerang/decomp/ProcDecompiler.cpp:75-155`, `src/boomerang/passes/early/StatementInitPass.cpp:26-89`

---

## 3. Handling Recursion Groups and Strongly Connected Components (SCCs)

When mutually recursive procedures or self-recursion creates cycles in the interprocedural call graph, standard topological descent fails. `ProcDecompiler` detects cycles using `m_recursionGroups` and `ProcStatus::InCycle`:
1. When recursion is encountered, procedures are marked as `InCycle` [src/boomerang/decomp/ProcDecompiler.cpp:135]().
2. The driver searches the `m_callStack` for the earliest ancestor belonging to the same recursion group [src/boomerang/decomp/ProcDecompiler.cpp:143]().
3. Once the entire strongly connected component (SCC) root is reached (`*f == proc`), `recursionGroupAnalysis` processes all mutually recursive procedures as an atomic unit [src/boomerang/decomp/ProcDecompiler.cpp:149]().

```mermaid
graph TD
    SCC1["UserProc A (InCycle)"] --> SCC2["UserProc B (InCycle)"]
    SCC2 --> SCC1
    SCC1 --> Check{{"Is SCC Root Reached?"}}
    Check -- Yes --> GroupAnalysis["recursionGroupAnalysis(ProcSet)"]
    Check -- No --> Wait["Continue DFS CallStack"]
```
Sources: `src/boomerang/decomp/ProcDecompiler.cpp:135-155`

---

## 4. Indirect Jump and Switch Analysis (`IndirectJumpAnalyzer`)

Computed jumps and indirect calls (commonly generated by switch-case statements, function pointers, or virtual method tables) are resolved by `IndirectJumpAnalyzer` [src/boomerang/decomp/IndirectJumpAnalyzer.cpp:1](). 

The analyzer matches expressions against predefined structural patterns (`SwitchForm`) to extract table bases, stride multipliers, and index variables:

| Switch Form Type | Pattern Description | Common Target / Architecture |
|------------------|---------------------|------------------------------|
| `SwitchType::a` | Array subscript access `<base>{}[<index>]{}` | Optimized C/C++ switch tables [src/boomerang/decomp/IndirectJumpAnalyzer.cpp:37]() |
| `SwitchType::A` | Memory reference `m[<expr> * 4 + T]` | Direct indexed jump table [src/boomerang/decomp/IndirectJumpAnalyzer.cpp:44]() |
| `SwitchType::O` | Memory reference with offset `m[...] + T` | Position-independent switch [src/boomerang/decomp/IndirectJumpAnalyzer.cpp:61]() |
| `SwitchType::R` | PC-relative table `%pc + m[%pc + ...]` | Architecture-specific (e.g., PowerPC/ARM) [src/boomerang/decomp/IndirectJumpAnalyzer.cpp:69]() |

Sources: `src/boomerang/decomp/IndirectJumpAnalyzer.cpp:37-109`

---

## 5. Liveness and Interference

To support register allocation, variable coalescing, and storage binding during late decompilation stages, Boomerang computes variable liveness and interference graphs:
- **`LivenessAnalyzer`**: Computes live-in and live-out sets for each `IRFragment` [src/boomerang/db/proc/ProcCFG.h:41]() in the procedure CFG by walking definition-use chains.
- **`InterferenceFinder`**: Analyzes overlapping live ranges of local variables, parameters, and temporary locations to build an interference graph utilized in subsequent backend transformations.

```mermaid
graph TD
    CFG["ProcCFG / IRFragments"] --> Liveness["LivenessAnalyzer\nCompute Live-In / Live-Out"]
    Liveness --> Interference["InterferenceFinder\nBuild Interference Graph"]
    Interference --> Codegen["Code Generation & Local Allocation"]
```
Sources: `src/boomerang/decomp/LivenessAnalyzer.cpp:1-50`, `src/boomerang/decomp/InterferenceFinder.cpp:1-50`

---

# Page: Dataflow Analysis and SSA Form

# Dataflow Analysis and SSA Form

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/db/DataFlow.cpp](src/boomerang/db/DataFlow.cpp)
- [src/boomerang/db/DataFlow.h](src/boomerang/db/DataFlow.h)
- [src/boomerang/db/DefCollector.cpp](src/boomerang/db/DefCollector.cpp)
- [src/boomerang/db/DefCollector.h](src/boomerang/db/DefCollector.h)
- [src/boomerang/db/UseCollector.cpp](src/boomerang/db/UseCollector.cpp)
- [src/boomerang/db/UseCollector.h](src/boomerang/db/UseCollector.h)
- [src/boomerang/decomp/CFGCompressor.cpp](src/boomerang/decomp/CFGCompressor.cpp)
- [src/boomerang/decomp/CFGCompressor.h](src/boomerang/decomp/CFGCompressor.h)
- [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp](src/boomerang/passes/dataflow/BlockVarRenamePass.cpp)
- [src/boomerang/passes/dataflow/BlockVarRenamePass.h](src/boomerang/passes/dataflow/BlockVarRenamePass.h)
- [src/boomerang/passes/early/StatementPropagationPass.h](src/boomerang/passes/early/StatementPropagationPass.h)
- [tests/unit-tests/boomerang/db/DataFlowTest.cpp](tests/unit-tests/boomerang/db/DataFlowTest.cpp)
- [tests/unit-tests/boomerang/db/proc/ProcCFGTest.cpp](tests/unit-tests/boomerang/db/proc/ProcCFGTest.cpp)
- [tests/unit-tests/boomerang/db/proc/ProcCFGTest.h](tests/unit-tests/boomerang/db/proc/ProcCFGTest.h)

</details>



## Purpose and Scope
Dataflow analysis in Boomerang transforms low-level procedure control flow graphs (`ProcCFG`) into Static Single Assignment (SSA) form. This transformation ensures that every variable is assigned exactly once, simplifying subsequent optimization passes, type recovery, and expression propagation. This phase is anchored by the `DataFlow` class [src/boomerang/db/DataFlow.h:31] and the `BlockVarRenamePass` [src/boomerang/passes/dataflow/BlockVarRenamePass.h:22], working in concert with definition collectors (`DefCollector`) [src/boomerang/db/DefCollector.h:28] and use collectors (`UseCollector`) [src/boomerang/db/UseCollector.h:27].

---

## 1. Dominator Tree and Dominance Frontiers (Lengauer-Tarjan)

To place $\phi$-functions correctly when converting to SSA form, Boomerang must first compute control-flow dominators and dominance frontiers for every `IRFragment` [src/boomerang/db/IRFragment.h] in a procedure's CFG.

### Lengauer-Tarjan Algorithm Implementation
The `DataFlow::calculateDominators()` method [src/boomerang/db/DataFlow.cpp:66-150] implements the Lengauer-Tarjan algorithm with path compression (following Appel's *Modern Compiler Implementation in Java*). 

1. **Depth-First Search (`dfs`)**: Traverses the `ProcCFG` from the entry fragment to assign pre-order traversal numbers (`m_dfnum`) and establish a spanning tree (`m_parent`, `m_vertex`) [src/boomerang/db/DataFlow.cpp:43-63].
2. **Semi-Dominator Calculation**: For each fragment in reverse pre-order, semi-dominators are computed by inspecting predecessors [src/boomerang/db/DataFlow.cpp:82-106].
3. **Path Compression (`getAncestorWithLowestSemi`)**: Uses path compression to achieve amortized $O(N \log N)$ performance when querying ancestors with the lowest semi-dominator [src/boomerang/db/DataFlow.cpp:153-168].
4. **Immediate Dominators (`m_idom`)**: Resolves deferred immediate dominator relationships [src/boomerang/db/DataFlow.cpp:131-139].

### Dominance Frontiers (`computeDF`)
Once immediate dominators are established, Boomerang computes the dominance frontier for every fragment via `DataFlow::computeDF()` [src/boomerang/db/DataFlow.cpp:197-238]. The dominance frontier of a node $n$ contains all nodes $y$ where $n$ dominates a predecessor of $y$, but does not strictly dominate $y$ itself. These frontiers dictate where $\phi$-assignments must be inserted.

```mermaid
graph TD
    subgraph "Code Entity Space: DataFlow Dominator Pipeline"
        A["DataFlow::calculateDominators()"] --> B["DataFlow::dfs()"]
        B --> C["DataFlow::recalcSpanningTree()"]
        C --> D["Semi-Dominator Theorem Loop"]
        D --> E["DataFlow::getAncestorWithLowestSemi()"]
        E --> F["DataFlow::computeDF()"]
        F --> G["DataFlow::doesDominate()"]
    end
```
*Sources: [src/boomerang/db/DataFlow.cpp:43-238]*, [src/boomerang/db/DataFlow.h:46-121]*

---

## 2. Phi Function Placement

After calculating dominance frontiers, Boomerang determines where $\phi$-functions (`PhiAssign`) must be inserted for each expression. 

- **Definition Sites (`m_defsites`)**: The decompiler records which fragments assign to specific variables or memory locations [src/boomerang/db/DataFlow.h:170].
- **$\phi$-Node Iteration**: Using the iterated dominance frontier (IDF) of definition sites, Boomerang inserts `PhiAssign` statements into target fragments (`m_A_phi`) [src/boomerang/db/DataFlow.h:167].
- **Entry Processing**: Phi nodes are instantiated as placeholders at control-flow merge points where multiple definitions of a variable meet.

```mermaid
graph TD
    subgraph "Code Entity Space: Phi Placement Data Structures"
        DS["DataFlow::m_defsites"] --> IDF["Iterated Dominance Frontier"]
        DF["DataFlow::m_DF"] --> IDF
        IDF --> AP["DataFlow::m_A_phi"]
        AP --> PA["PhiAssign Creation"]
    end
```
*Sources: [src/boomerang/db/DataFlow.h:163-174]*, [src/boomerang/db/DataFlow.cpp:31-150]*

---

## 3. Variable Renaming and SSA Form (`BlockVarRenamePass`)

The `BlockVarRenamePass` transforms un-versioned variables into SSA form by performing a pre-order walk of the dominator tree.

### Renaming Mechanics (`renameBlockVars`)
The core renaming logic resides in `BlockVarRenamePass::renameBlockVars()` [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp:68-175]:

1. **Phi Uses Update**: Iterates over phi statements in the current block to update use collectors for childless calls [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp:82-98].
2. **Statement Subscripting**: Subscripts used locations within regular statements (`subscriptUsedLocations`) [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp:101].
3. **DefCollector Synchronization**: Updates `DefCollector` objects attached to `CallStatement` and `ReturnStatement` instances using the current reaching definitions stack [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp:106-117].
4. **Push Definitions**: Pushes new variable definitions onto the variable stack (`stacks`) [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp:119].
5. **Successor Phi Patching**: Updates the appropriate operand slot in successor block $\phi$-functions with the top definition from the stack [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp:123-150].
6. **Dominator Tree Recursion**: Recursively visits all immediate child blocks in the dominator tree [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp:152-161].
7. **Pop Definitions**: Processes statements in reverse order to pop definitions off the stack, restoring state upon exiting the block scope [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp:167-172].

```mermaid
graph TD
    subgraph "Code Entity Space: BlockVarRenamePass Workflow"
        BVR["BlockVarRenamePass::execute()"] --> RBV["BlockVarRenamePass::renameBlockVars()"]
        RBV --> SUL["BlockVarRenamePass::subscriptUsedLocations()"]
        RBV --> UDC["DefCollector::updateDefs()"]
        RBV --> PD["BlockVarRenamePass::pushDefinitions()"]
        RBV --> SP["Successor Phi-Operand Patching"]
        RBV --> REC["Recursive Dominator Tree Walk"]
        RBV --> POP["BlockVarRenamePass::popDefinitions()"]
    end
```
*Sources: [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp:45-175]*, [src/boomerang/passes/dataflow/BlockVarRenamePass.h:22-48]*

---

## 4. Implicit Definitions and Escape Analysis

Not all variables originate from explicit assignments within a procedure. Boomerang handles uninitialized registers, globals, and parameters via implicit definitions and escape analysis.

- **Implicit Definitions (`convertImplicits`)**: Variables used without a prior definition in the procedure are wrapped with implicit assignment statements, linking them to procedure entry or global state.
- **Escape Analysis (`renameLocalsAndParams`)**: Controlled by the `renameLocalsAndParams` flag in `DataFlow` [src/boomerang/db/DataFlow.h:183], escape analysis determines whether local stack variables and parameters have their addresses taken. If a local variable's address does not escape the procedure (i.e., it is not passed to an unknown function or stored into arbitrary memory), it is eligible for SSA renaming and subsequent scalar promotion. If it escapes, it must remain in memory as part of the stack frame structure.

```mermaid
graph TD
    subgraph "Code Entity Space: Implicit and Escape Handling"
        DF["DataFlow::convertImplicits()"] --> ID["Implicit Definition Creation"]
        EA["Escape Analysis"] --> RLP["DataFlow::renameLocalsAndParams"]
        RLP -->|True| SSA["Promote Local to SSA Variable"]
        RLP -->|False| MEM["Retain Stack Memory Location"]
    end
```
*Sources: [src/boomerang/db/DataFlow.h:60-63]*, [src/boomerang/db/DataFlow.h:178-184]*

---

# Page: Pass Manager and Pass Catalogue

# Pass Manager and Pass Catalogue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/db/proc/UserProc.cpp](src/boomerang/db/proc/UserProc.cpp)
- [src/boomerang/db/proc/UserProc.h](src/boomerang/db/proc/UserProc.h)
- [src/boomerang/passes/CMakeLists.txt](src/boomerang/passes/CMakeLists.txt)
- [src/boomerang/passes/Pass.h](src/boomerang/passes/Pass.h)
- [src/boomerang/passes/PassManager.cpp](src/boomerang/passes/PassManager.cpp)
- [src/boomerang/passes/PassManager.h](src/boomerang/passes/PassManager.h)
- [src/boomerang/passes/call/CallArgumentUpdatePass.cpp](src/boomerang/passes/call/CallArgumentUpdatePass.cpp)
- [src/boomerang/passes/call/CallArgumentUpdatePass.h](src/boomerang/passes/call/CallArgumentUpdatePass.h)
- [src/boomerang/passes/call/CallDefineUpdatePass.cpp](src/boomerang/passes/call/CallDefineUpdatePass.cpp)
- [src/boomerang/passes/call/CallDefineUpdatePass.h](src/boomerang/passes/call/CallDefineUpdatePass.h)
- [src/boomerang/passes/dataflow/DominatorPass.h](src/boomerang/passes/dataflow/DominatorPass.h)
- [src/boomerang/passes/early/FragSimplifyPass.cpp](src/boomerang/passes/early/FragSimplifyPass.cpp)
- [src/boomerang/passes/early/FragSimplifyPass.h](src/boomerang/passes/early/FragSimplifyPass.h)
- [src/boomerang/passes/early/GlobalConstReplacePass.h](src/boomerang/passes/early/GlobalConstReplacePass.h)
- [src/boomerang/passes/early/StatementPropagationPass.cpp](src/boomerang/passes/early/StatementPropagationPass.cpp)
- [src/boomerang/passes/late/BranchAnalysisPass.cpp](src/boomerang/passes/late/BranchAnalysisPass.cpp)
- [src/boomerang/passes/late/BranchAnalysisPass.h](src/boomerang/passes/late/BranchAnalysisPass.h)
- [src/boomerang/passes/late/CallLivenessRemovalPass.cpp](src/boomerang/passes/late/CallLivenessRemovalPass.cpp)
- [src/boomerang/passes/late/FinalParameterSearchPass.cpp](src/boomerang/passes/late/FinalParameterSearchPass.cpp)
- [src/boomerang/passes/late/FinalParameterSearchPass.h](src/boomerang/passes/late/FinalParameterSearchPass.h)
- [src/boomerang/passes/late/FromSSAFormPass.cpp](src/boomerang/passes/late/FromSSAFormPass.cpp)
- [src/boomerang/passes/late/FromSSAFormPass.h](src/boomerang/passes/late/FromSSAFormPass.h)
- [src/boomerang/passes/late/ImplicitPlacementPass.h](src/boomerang/passes/late/ImplicitPlacementPass.h)
- [src/boomerang/passes/late/UnusedLocalRemovalPass.cpp](src/boomerang/passes/late/UnusedLocalRemovalPass.cpp)
- [src/boomerang/passes/late/UnusedLocalRemovalPass.h](src/boomerang/passes/late/UnusedLocalRemovalPass.h)
- [src/boomerang/passes/late/UnusedStatementRemovalPass.cpp](src/boomerang/passes/late/UnusedStatementRemovalPass.cpp)
- [src/boomerang/passes/middle/AssignRemovalPass.cpp](src/boomerang/passes/middle/AssignRemovalPass.cpp)
- [src/boomerang/passes/middle/AssignRemovalPass.h](src/boomerang/passes/middle/AssignRemovalPass.h)
- [src/boomerang/passes/middle/CallAndPhiFixPass.cpp](src/boomerang/passes/middle/CallAndPhiFixPass.cpp)
- [src/boomerang/passes/middle/DuplicateArgsRemovalPass.cpp](src/boomerang/passes/middle/DuplicateArgsRemovalPass.cpp)
- [src/boomerang/passes/middle/PreservationAnalysisPass.cpp](src/boomerang/passes/middle/PreservationAnalysisPass.cpp)
- [src/boomerang/passes/middle/SPPreservationPass.cpp](src/boomerang/passes/middle/SPPreservationPass.cpp)
- [src/boomerang/ssl/statements/ReturnStatement.cpp](src/boomerang/ssl/statements/ReturnStatement.cpp)
- [src/boomerang/ssl/statements/ReturnStatement.h](src/boomerang/ssl/statements/ReturnStatement.h)
- [src/boomerang/ssl/statements/Statement.cpp](src/boomerang/ssl/statements/Statement.cpp)
- [src/boomerang/ssl/statements/Statement.h](src/boomerang/ssl/statements/Statement.h)
- [src/boomerang/visitor/expmodifier/ExpSSAXformer.cpp](src/boomerang/visitor/expmodifier/ExpSSAXformer.cpp)
- [src/boomerang/visitor/expvisitor/UsedLocalFinder.cpp](src/boomerang/visitor/expvisitor/UsedLocalFinder.cpp)
- [src/boomerang/visitor/stmtmodifier/StmtSSAXFormer.cpp](src/boomerang/visitor/stmtmodifier/StmtSSAXFormer.cpp)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.cpp](tests/unit-tests/boomerang/db/proc/UserProcTest.cpp)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.h](tests/unit-tests/boomerang/db/proc/UserProcTest.h)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.h](tests/unit-tests/boomerang/ssl/statements/StatementTest.h)

</details>



## Purpose and Scope

The **Pass Manager and Pass Catalogue** subsystem forms the orchestration core of Boomerang's optimization, dataflow analysis, and code transformation pipelines. Operating primarily on individual procedures (`UserProc`), the pass infrastructure coordinates a structured sequence of analysis and rewriting steps. These range from early constant propagation and SSA construction to middle-phase preservation analysis and late-stage SSA deconstruction (`FromSSAForm`), type recovery, and dead code elimination.

This leaf page details the implementation of `PassManager`, the `IPass` interface, the `PassID` registry, and categorizes the complete catalogue of passes executed during decompilation.

---

## Pass Manager and Registry Architecture

The pass infrastructure is centered around three primary components:
1. **`IPass`**: An abstract base class defining the uniform interface for all compiler passes [`src/boomerang/passes/Pass.h:54-75`]().
2. **`PassID`**: An enumeration listing every registered pass in the decompiler [`src/boomerang/passes/Pass.h:19-49`]().
3. **`PassManager`**: A singleton registry and runner that instantiates, stores, and executes passes with optional verbose debugging and state verification [`src/boomerang/passes/PassManager.cpp:47-137]().

```mermaid
graph TD
    PM["PassManager (src/boomerang/passes/PassManager.cpp)"] -->|contains| Vec["m_passes (std::vector&lt;std::unique_ptr&lt;IPass&gt;&gt;)"]
    Vec -->|holds| IP["IPass (src/boomerang/passes/Pass.h)"]
    IP -->|subclassed by| Early["Early Passes (StatementPropagationPass, etc.)"]
    IP -->|subclassed by| DF["Dataflow Passes (DominatorPass, PhiPlacementPass, BlockVarRenamePass)"]
    IP -->|subclassed by| Mid["Middle Passes (PreservationAnalysisPass, AssignRemovalPass, etc.)"]
    IP -->|subclassed by| Late["Late Passes (FromSSAFormPass, BranchAnalysisPass, etc.)"]
    
    PM -->|executePass(PassID, UserProc*) coords| Proc["UserProc (src/boomerang/db/proc/UserProc.cpp)"]

    style PM fill:none,stroke:#000,stroke-width:2px
    style IP fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: PassManager and IPass architecture mapping to code entities.*

Each pass implements `IPass::execute(UserProc *proc)`, returning a boolean indicating whether any modifications were made to the procedure's intermediate representation [src/boomerang/passes/Pass.h:68-70](). Additionally, passes specify whether they are procedure-local (`isProcLocal()`), enabling potential parallel execution across independent call-graph nodes [src/boomerang/passes/Pass.h:64-66]().

Sources:
- `src/boomerang/passes/Pass.h`
- `src/boomerang/passes/PassManager.h`
- `src/boomerang/passes/PassManager.cpp`

---

## Early Phase Passes

Early passes run shortly after low-level Control Flow Graph (CFG) construction and initial Procedure Representation Tree building. Their main objective is initial cleanup, constant folding, and establishing reaching definitions.

| PassID | Class Name | Source File | Description |
| :--- | :--- | :--- | :--- |
| `StatementInit` | `StatementInitPass` | `src/boomerang/passes/early/StatementInitPass.cpp` | Initializes statement metadata, numbering, and statement-to-fragment links. |
| `GlobalConstReplace` | `GlobalConstReplacePass` | `src/boomerang/passes/early/GlobalConstReplacePass.cpp` | Replaces addresses referencing read-only globals with actual constant values or symbol references. |
| `StatementPropagation` | `StatementPropagationPass` | `src/boomerang/passes/early/StatementPropagationPass.cpp` | Propagates assignment right-hand sides into their uses across statements. |
| `FragSimplify` | `FragSimplifyPass` | `src/boomerang/passes/early/FragSimplifyPass.cpp` | Simplifies fragment structure, eliminating redundant empty jumps and collapsing basic blocks. |

Sources:
- `src/boomerang/passes/Pass.h`
- `src/boomerang/passes/PassManager.cpp`
- `src/boomerang/passes/early/StatementPropagationPass.cpp`

---

## Dataflow Analysis and SSA Construction Passes

Boomerang transforms low-level register and memory definitions into Static Single Assignment (SSA) form to facilitate precise dataflow queries and expression propagation.

1. **`DominatorPass` (`PassID::Dominators`)**: Computes immediate dominators and dominance frontiers across all `IRFragment` nodes in the `ProcCFG` using the Lengauer-Tarjan algorithm.
2. **`PhiPlacementPass` (`PassID::PhiPlacement`)**: Places $\phi$-functions at dominance tree join points for variables with multiple competing definitions.
3. **`BlockVarRenamePass` (`PassID::BlockVarRename`)**: Renames variable occurrences throughout the CFG, attaching subscripted definition IDs (`RefExp`) to expressions.

Sources:
- `src/boomerang/passes/dataflow/DominatorPass.h`
- `src/boomerang/passes/dataflow/PhiPlacementPass.h`
- `src/boomerang/passes/dataflow/BlockVarRenamePass.h`
- `src/boomerang/passes/PassManager.cpp`

---

## Call and Interprocedural Passes

Call and interprocedural passes manage argument passing, return values, and side effects across procedure call boundaries (`CallStatement`).

| PassID | Class Name | Description |
| :--- | :--- | :--- |
| `CallDefineUpdate` | `CallDefineUpdatePass` | Updates registers and memory locations defined by call targets according to ABI signatures. |
| `CallArgumentUpdate` | `CallArgumentUpdatePass` | Reconstructs and propagates argument expressions into call statement argument lists. |

Sources:
- `src/boomerang/passes/call/CallDefineUpdatePass.h`
- `src/boomerang/passes/call/CallArgumentUpdatePass.h`
- `src/boomerang/passes/PassManager.cpp`

---

## Middle Phase Passes

Middle-phase passes perform deep structural cleanup, eliminate redundant intermediate assignments, verify stack pointer preservation, and map parameters to symbols.

| PassID | Class Name | Description |
| :--- | :--- | :--- |
| `CallAndPhiFix` | `CallAndPhiFixPass` | Cleans up and resolves inconsistencies in $\phi$-nodes and call statement use/def collectors. |
| `SPPreservation` | `SPPreservationPass` | Analyzes and verifies stack pointer balance across basic blocks and loops. |
| `PreservationAnalysis` | `PreservationAnalysisPass` | Determines which registers and memory locations are preserved across procedure calls. |
| `StrengthReductionReversal` | `StrengthReductionReversalPass` | Reverses compiler optimizations like strength reduction (e.g., converting multiplications back to shifts or addressing modes). |
| `AssignRemoval` | `AssignRemovalPass` | Removes dead or redundant assignments whose defined variables have zero uses. |
| `DuplicateArgsRemoval` | `DuplicateArgsRemovalPass` | Eliminates duplicate arguments in call expressions and procedure signatures. |
| `ParameterSymbolMap` | `ParameterSymbolMapPass` | Maps formal procedure parameters to known symbol names and local variable storage. |

Sources:
- `src/boomerang/passes/middle/AssignRemovalPass.h`
- `src/boomerang/passes/middle/PreservationAnalysisPass.h`
- `src/boomerang/passes/middle/CallAndPhiFixPass.h`
- `src/boomerang/passes/PassManager.cpp`

---

## Late Phase and SSA-Deconstruction Passes

Late-phase passes prepare the procedure for high-level C code generation. This includes branch condition analysis, removing SSA subscriptions via `FromSSAFormPass`, performing local type analysis, and stripping dead statements, locals, and parameters.

```mermaid
graph TD
    Start["MiddleDone / SSA Form"] --> BA["BranchAnalysisPass"]
    BA --> LTA["LocalTypeAnalysisPass"]
    LTA --> FSSA["FromSSAFormPass (src/boomerang/passes/late/FromSSAFormPass.cpp)"]
    FSSA -->|1. map registers to locals| FSSA1["mapRegistersToLocals()"]
    FSSA -->|2. insert casts| FSSA2["insertCastsForStmt()"]
    FSSA -->|3. interference analysis| FSSA3["InterferenceFinder"]
    FSSA -->|4. phi removal & renaming| FSSA4["replacePhiByAssign()"]
    FSSA4 --> FPS["FinalParameterSearchPass"]
    FPS --> USR["UnusedStatementRemovalPass"]
    USR --> ULR["UnusedLocalRemovalPass"]
    ULR --> UPR["UnusedParamRemovalPass"]
    UPR --> Final["FinalDone / CodegenReady"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style FSSA fill:none,stroke:#000,stroke-width:2px
    style Final fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Late-phase pass execution flow centered on FromSSAFormPass.*

### Key Late Passes Implementation Details
- **`FromSSAFormPass`**: Removes SSA subscripts (`RefExp`) before code generation [src/boomerang/passes/late/FromSSAFormPass.cpp:38-178](). It builds an interference graph (`ConnectionGraph ig`) via `InterferenceFinder` to ensure conflicting live ranges receive distinct local variable allocations [src/boomerang/passes/late/FromSSAFormPass.cpp:61-105](). It also manages $\phi$-node elimination by converting $\phi$-assignments into ordinary assignments or copy operations.
- **`BranchAnalysisPass`**: Analyzes low-level branch conditions and flags, converting them into structured high-level conditional expressions (`BranchStatement`).
- **`UnusedStatementRemovalPass`, `UnusedLocalRemovalPass`, `UnusedParamRemovalPass`**: Iteratively sweep through the procedure definition to strip unreferenced statements, unread local variables, and unused parameters from the signature.

Sources:
- `src/boomerang/passes/late/FromSSAFormPass.h`
- `src/boomerang/passes/late/FromSSAFormPass.cpp`
- `src/boomerang/passes/late/BranchAnalysisPass.h`
- `src/boomerang/passes/late/UnusedStatementRemovalPass.h`
- `src/boomerang/passes/PassManager.cpp`

---

# Page: Type Recovery

# Type Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/type/dfa/DFATypeAnalyzer.cpp](src/boomerang-plugins/type/dfa/DFATypeAnalyzer.cpp)
- [src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp](src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp)
- [src/boomerang/passes/late/LocalTypeAnalysisPass.cpp](src/boomerang/passes/late/LocalTypeAnalysisPass.cpp)
- [src/boomerang/ssl/statements/CallStatement.cpp](src/boomerang/ssl/statements/CallStatement.cpp)
- [src/boomerang/ssl/statements/CallStatement.h](src/boomerang/ssl/statements/CallStatement.h)
- [tests/unit-tests/boomerang/ssl/statements/CallStatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/CallStatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h](tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h)

</details>



## Purpose and Scope

Type recovery in Boomerang bridges the gap between low-level, untyped Intermediate Representation (IR) and high-level C source code types. Because machine instructions do not retain high-level type information (such as structures, arrays, pointers, or function signatures), Boomerang uses a Data-Flow Analysis (DFA) based type recovery system. This system treats types as a lattice and iteratively propagates type constraints, meets, and descends through expressions, assignments, phi functions, and memory references (`memOf`). 

This section covers the `ITypeRecovery` interface, the DFA-based type recovery plugin (`DFATypeRecovery` and `DFATypeAnalyzer`), the `LocalTypeAnalysisPass` pipeline integration, and cast/type propagation mechanisms.

---

## 5.5.1 The `ITypeRecovery` Interface

The abstract interface `ITypeRecovery` defines the contract for type recovery plugins in Boomerang. It allows the core engine to invoke type analysis on a procedure without depending on a specific type recovery algorithm.

*   **Definition**: Defined as an interface class implemented by type plugins, such as the DFA type recovery engine `[src/boomerang-plugins/type/dfa/DFATypeRecovery.h]().`
*   **Core Method**: `recoverFunctionTypes(UserProc *proc)` which inspects the statements and data-flow graph of a given `UserProc` to infer and attach types to expressions, parameters, and locals.

```mermaid
graph TD
    Project[Project] -->|getTypeRecoveryEngine| ITypeRecovery[ITypeRecovery]
    ITypeRecovery -->|implemented by| DFATypeRecovery[DFATypeRecovery]
    DFATypeRecovery -->|uses| DFATypeAnalyzer[DFATypeAnalyzer]
    LocalTypeAnalysisPass[LocalTypeAnalysisPass] -->|invokes| ITypeRecovery
    
    subcol["Code Entity Space"]
    Project -.->|"boomerang/core/Project.h"| Project
    ITypeRecovery -.->|"boomerang/ifc/ITypeRecovery.h"| ITypeRecovery
    DFATypeRecovery -.->|"src/boomerang-plugins/type/dfa/DFATypeRecovery.h"| DFATypeRecovery
    DFATypeAnalyzer -.->|"src/boomerang-plugins/type/dfa/DFATypeAnalyzer.cpp"| DFATypeAnalyzer
    LocalTypeAnalysisPass -.->|"src/boomerang/passes/late/LocalTypeAnalysisPass.cpp"| LocalTypeAnalysisPass
    end
```
*Sources: `src/boomerang/passes/late/LocalTypeAnalysisPass.cpp:21-48`, `src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp:61-64`, `src/boomerang-plugins/type/dfa/DFATypeAnalyzer.cpp:31-72`*

---

## 5.5.2 DFA-Based Type Recovery Plugin (`DFATypeRecovery` / `DFATypeAnalyzer`)

The DFA type recovery engine (`DFATypeRecovery`) operates iteratively over a procedure's statements to solve type constraints using a lattice of types (integers, floats, pointers, arrays, compounds, unions, and void).

### `DFATypeRecovery` Driver
*   **Initialization**: Instantiated by the project when type analysis is enabled `[src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp:61-64]()`.
*   **Iteration Limit**: Runs up to a fixed iteration limit (`DFA_ITER_LIMIT = 100`) or until no further type changes occur.
*   **Array Reconstruction**: Scans for scaled array patterns (e.g., `m[idx * stride + base]`) and rewrites them into high-level array indices (`globalN[idx]`), updating global symbol metadata `[src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp:116-162]()`.

### `DFATypeAnalyzer` Visitor
`DFATypeAnalyzer` inherits from `StmtModifier` and visits statements to apply type meet operations and constraint pushing:

*   **Assignments (`visit(const std::shared_ptr<Assign> &stmt, bool &visitChildren)`)**: Ascends types from the right-hand side (RHS), computes a type meet with the left-hand side (LHS) type using `meetWith`, and descends the resulting type back into RHS sub-expressions `[src/boomerang-plugins/type/dfa/DFATypeAnalyzer.cpp:130-151]()`.
*   **Phi Nodes (`visit(const std::shared_ptr<PhiAssign> &stmt, bool &visitChildren)`)**: Gathers type definitions from all incoming control flow branches, computes the meet of all argument types, and updates both the phi target and its defining statements `[src/boomerang-plugins/type/dfa/DFATypeAnalyzer.cpp:75-127]()`.
*   **Memory Accesses (`visitAssignment`)**: When encountering memory expressions (`m[...]`), checks whether the address points to a valid pointer and extracts the `points-to` type to refine the assignment type `[src/boomerang-plugins/type/dfa/DFATypeAnalyzer.cpp:37-72]()`.

```mermaid
graph TD
    Start[DFATypeRecovery::recoverFunctionTypes] --> Loop[Iterate Statements]
    Loop --> Analyzer[DFATypeAnalyzer Visitor]
    Analyzer -->|Assign| MatchAssign[Meet RHS Type with LHS Type]
    Analyzer -->|PhiAssign| MatchPhi[Meet All Incoming Argument Types]
    Analyzer -->|MemOf| MatchMem[Ascend Pointer Address Type]
    MatchAssign --> Changed{Type Changed?}
    MatchPhi --> Changed
    MatchMem --> Changed
    Changed -->|Yes| Loop
    Changed -->|No| End[Type Recovery Complete]

    subcol["Code Entity Space"]
    Start -.->|"src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp"| DFATypeRecovery
    Analyzer -.->|"src/boomerang-plugins/type/dfa/DFATypeAnalyzer.cpp"| DFATypeAnalyzer
    end
```
*Sources: `src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp:61-162`, `src/boomerang-plugins/type/dfa/DFATypeAnalyzer.cpp:31-151`*

---

## 5.5.3 `LocalTypeAnalysisPass`

Type analysis is integrated into Boomerang's late pass pipeline via `LocalTypeAnalysisPass` `[src/boomerang/passes/late/LocalTypeAnalysisPass.cpp:21-23]()`.

*   **Pipeline Execution**: Executed after expression propagation and SSA form transformations, but prior to converting expressions to high-level local variables `[src/boomerang/passes/late/LocalTypeAnalysisPass.cpp:39-42]()`.
*   **Implicit Placement**: Ensures implicit assignments (e.g., for stack parameters and globals) are placed before type recovery runs `[src/boomerang/passes/late/LocalTypeAnalysisPass.cpp:34]().`
*   **Engine Dispatch**: Queries the project for the active `ITypeRecovery` engine and invokes `recoverFunctionTypes(proc)` if `useTypeAnalysis` settings are enabled `[src/boomerang/passes/late/LocalTypeAnalysisPass.cpp:36-43]()`.

| Pass Name | PassID | Target Procedure (`UserProc`) Actions |
|---|---|---|
| `LocalTypeAnalysis` | `PassID::LocalTypeAnalysis` | 1. Executes `PassID::ImplicitPlacement`<br/>2. Retrieves `ITypeRecovery` from `Project`<br/>3. Invokes `recoverFunctionTypes(proc)` |

*Sources: `src/boomerang/passes/late/LocalTypeAnalysisPass.cpp:21-48`*

---

## 5.5.4 Cast Insertion and Type Propagation

Once types are inferred across expressions and statements, discrepancies between expected and actual expression types require cast insertion or type coercions.

*   **Type Meets (`meetWith`)**: When two expressions share a data-flow link, their types are merged using the lattice `meetWith` operation. For instance, combining an integer constant with a pointer type resolves appropriately based on pointer arithmetic or assignment constraints.
*   **Call Statements and Arguments**: `CallStatement` manages argument expressions and return value definitions, tracking parameter types and synchronizing callee signatures with caller expectations `[src/boomerang/ssl/statements/CallStatement.h:119-122]().`
*   **Type Getters/Setters**: Statements and expressions implement `getTypeForExp()` and `setTypeForExp()` to allow visitors and analyzers to inspect and mutate types dynamically during data-flow analysis `[src/boomerang/ssl/statements/CallStatement.h:80-87]()`.

*Sources: `src/boomerang/ssl/statements/CallStatement.h:80-122`, `src/boomerang-plugins/type/dfa/DFATypeAnalyzer.cpp:60-68`*

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp](src/boomerang-plugins/codegen/c/CCodeGenerator.cpp)
- [src/boomerang-plugins/codegen/c/CCodeGenerator.h](src/boomerang-plugins/codegen/c/CCodeGenerator.h)
- [src/boomerang/decomp/IndirectJumpAnalyzer.cpp](src/boomerang/decomp/IndirectJumpAnalyzer.cpp)
- [src/boomerang/decomp/IndirectJumpAnalyzer.h](src/boomerang/decomp/IndirectJumpAnalyzer.h)
- [src/boomerang/decomp/InterferenceFinder.cpp](src/boomerang/decomp/InterferenceFinder.cpp)
- [src/boomerang/decomp/LivenessAnalyzer.cpp](src/boomerang/decomp/LivenessAnalyzer.cpp)

</details>



## Purpose and Scope

The code generation stage represents the final phase of the Boomerang decompiler pipeline. Its primary responsibility is to transform fully analyzed, type-recovered, and SSA-deconstructed intermediate representation (`IR`) procedures back into readable, high-level source code—predominantly C [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:55-57](). 

This phase bridges the gap between low-level control flow graphs and structured programming language constructs by executing two core sub-tasks:
1. **Control Flow Structuring**: Analyzing unstructured machine-code jumps and transforming them into structured statements like `if-else` conditionals, `while` loops, `do-while` loops, and `switch-case` blocks.
2. **Code Emission and Formatting**: Traversing the structured nodes, formatting expressions, statements, and type declarations, and writing the final output to disk via specialized writers [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:55-118]().

For deep technical details, see the child pages:
- [Control Flow Structuring](#6.1)
- [C Code Generator and Output](#6.2)

```mermaid
graph TD
    A["Analyzed Procedures (UserProc)"] --> B["Control Flow Structuring (ControlFlowAnalyzer)"]
    B --> C["Structured CFG Nodes"]
    C --> D["C Code Emission (CCodeGenerator)"]
    D --> E["File Output (CodeWriter)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `src/boomerang-plugins/codegen/c/CCodeGenerator.cpp`, `src/boomerang-plugins/codegen/c/CCodeGenerator.h`*

---

## 6.1 Control Flow Structuring

Unstructured machine code often contains arbitrary jumps (`goto` equivalents), loops with multiple entries or exits, and complex conditional branches. Before generating clean C code, Boomerang must reconstruct a hierarchy of structured control flow nodes from the low-level `ProcCFG` and `IRFragment` structures.

The structuring engine identifies intervals, detects loop headers, classifies loops (pretested, posttested, and endless), and structures multi-way conditionals. This hierarchy of structured nodes replaces the flat block-and-jump topology, directly dictating the nested block layout that the code generator will subsequently print.

For detailed algorithms, interval analysis, and structured node types, see [Control Flow Structuring](#6.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        L1["Loop Detection & Classification"]
        L2["Conditional Structuring"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C1["ControlFlowAnalyzer"]
        C2["IRFragment"]
        C3["ProcCFG"]
    end

    L1 --> C1
    L2 --> C1
    C1 --> C2
    C1 --> C3

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `src/boomerang-plugins/codegen/c/CCodeGenerator.h`*

---

## 6.2 C Code Generator and Output

Once the control flow is structured, the back end invokes the C code generator plugin (`CCodeGenerator`) to emit valid C syntax [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:49-52](). The generator iterates through the program's modules, procedures, and global variables [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:55-118](), handling items such as:
- **Prototypes and Declarations**: Forward declarations for functions and definitions of global variables [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:61-88]().
- **Expressions and Operators**: Translating Boomerang expression trees (`Exp`, `Binary`, `Unary`, `TypedExp`, etc.) into properly parenthesized C expressions using operator precedence rules (`OpPrec`) [src/boomerang-plugins/codegen/c/CCodeGenerator.h:37-81]().
- **Statements and Types**: Emitting assignments, memory references (`m[...]`), function calls, and return statements mapped to their corresponding C type representations [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:121-206]().

The output stream is managed by helper classes like `CodeWriter` to ensure proper formatting, indentation, and file writing.

For detailed information on emission visitors, statement translation, and formatting options, see [C Code Generator and Output](#6.2).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N1["Expression Formatting"]
        N2["Statement Emission"]
        N3["File Stream Writing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E1["CCodeGenerator"]
        E2["CodeWriter"]
        E3["OpPrec"]
    end

    N1 --> E1
    N2 --> E1
    N3 --> E2
    E1 --> E3

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `src/boomerang-plugins/codegen/c/CCodeGenerator.cpp`, `src/boomerang-plugins/codegen/c/CCodeGenerator.h`*

---

# Page: Control Flow Structuring

# Control Flow Structuring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp](src/boomerang-plugins/codegen/c/CCodeGenerator.cpp)
- [src/boomerang-plugins/codegen/c/CCodeGenerator.h](src/boomerang-plugins/codegen/c/CCodeGenerator.h)
- [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h](src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h)
- [src/boomerang/decomp/IndirectJumpAnalyzer.cpp](src/boomerang/decomp/IndirectJumpAnalyzer.cpp)
- [src/boomerang/decomp/IndirectJumpAnalyzer.h](src/boomerang/decomp/IndirectJumpAnalyzer.h)
- [src/boomerang/decomp/InterferenceFinder.cpp](src/boomerang/decomp/InterferenceFinder.cpp)
- [src/boomerang/decomp/LivenessAnalyzer.cpp](src/boomerang/decomp/LivenessAnalyzer.cpp)

</details>



The purpose of control flow structuring is to bridge the gap between unstructured or low-level control flow graphs (`ProcCFG` and `IRFragment`) and the high-level structured control flow constructs expected by target language code generators (such as `CCodeGenerator`). The `ControlFlowAnalyzer` class analyzes loops, conditionals, and case statements, populating metadata (`FragStructInfo`) that drives the emission of structured C statements like `while`, `do-while`, `for`, `if-else`, and `switch`.

---

## Control Flow Enums and Structures

The analysis relies on several core enumerated types and structures defined in `ControlFlowAnalyzer.h` to categorize nodes within a procedure's control flow graph:

- `StructType`: Classifies the structural role of a node (`Loop`, `Cond`, `LoopCond`, or `Seq`) [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:23-30]().
- `UnstructType`: Classifies unstructured jumps (`Structured`, `JumpInOutLoop`, or `JumpIntoCase`) [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:33-40]().
- `LoopType`: Identifies loop headers (`PreTested` for `while`, `PostTested` for `do-while`, or `Endless` for `for(;;)`) [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:43-50]().
- `CondType`: Identifies conditional headers (`IfThen`, `IfThenElse`, `IfElse`, or `Case`) [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:53-61]().
- `TravType`: Specifies depth-first traversal stamping passes (`Untraversed`, `DFS_LNum`, `DFS_RNum`, `DFS_Case`, `DFS_PDom`) [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:64-72]().
- `FragStructInfo`: Aggregates traversal indices, loop headers, follow nodes, latch nodes, and structural classifications for each `IRFragment` [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:89-126]().

### Structuring Metadata Overview

| Enum / Structure | Key Members / Values | Role in Structuring |
| :--- | :--- | :--- |
| `StructType` | `Loop`, `Cond`, `LoopCond`, `Seq` [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:23-30]() | Determines primary block categorization. |
| `LoopType` | `PreTested`, `PostTested`, `Endless` [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:43-50]() | Distinguishes `while`, `do-while`, and infinite loops. |
| `CondType` | `IfThen`, `IfThenElse`, `IfElse`, `Case` [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:53-61]() | Differentiates conditional branches and switch constructs. |
| `FragStructInfo` | `m_loopHead`, `m_latchNode`, `m_loopFollow`, `m_condFollow` [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:89-126]() | Stores relationship pointers used during code generation. |

Sources: `src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h` [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:23-126]()

---

## ControlFlowAnalyzer Implementation

The `ControlFlowAnalyzer` class operates on a `ProcCFG` to structure control flow [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:133-144](). It performs interval and depth-first traversal passes to identify back edges, loop headers, latch nodes, and post-dominator relationships.

```mermaid
graph TD
    A["ProcCFG"] -->|passed to| B["ControlFlowAnalyzer::structureCFG"]
    B -->|performs DFS stamps| C["FragStructInfo"]
    C -->|identifies loopHead| D["Loop Structuring"]
    C -->|identifies immPDom| E["Conditional Structuring"]
    D -->|feeds| F["CCodeGenerator"]
    E -->|feeds| F
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Control Flow Structuring components.*

Sources: `src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h` [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:133-144](), `src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.cpp`

---

## Integration with C Code Generator

The `CCodeGenerator` class consumes the structuring metadata provided by `ControlFlowAnalyzer` to emit high-level control flow syntax [src/boomerang-plugins/codegen/c/CCodeGenerator.h:13-15](). Depending on the `LoopType` and `CondType` associated with each `IRFragment`, the code generator invokes specific formatting routines:

- Pre-tested loops (`while`): Emits `addPretestedLoopHeader` and `addPretestedLoopEnd` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:159-164]().
- Endless loops (`for(;;)`) [src/boomerang-plugins/codegen/c/CCodeGenerator.h:165-170]().
- Post-tested loops (`do-while`): Emits `addPostTestedLoopHeader` and `addPostTestedLoopEnd` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:173-177]().
- Case conditionals (`switch-case`): Emits `addCaseCondHeader`, `addCaseCondOption`, `addCaseCondOptionEnd`, `addCaseCondElse`, and `addCaseCondEnd` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:180-193]().
- If-else conditionals: Emits `addIfCondHeader`, `addIfCondEnd`, `addIfElseCondHeader`, and `addIfElseCondOption` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:195-209]().

```mermaid
graph TD
    CFG["ProcCFG"] --> CFA["ControlFlowAnalyzer::structureCFG"]
    CFA --> FSI["FragStructInfo"]
    FSI --> CCG["CCodeGenerator::generateCode"]
    CCG -->|PreTested| WL["addPretestedLoopHeader"]
    CCG -->|PostTested| DL["addPostTestedLoopHeader"]
    CCG -->|Case| SW["addCaseCondHeader"]
    CCG -->|IfThenElse| IF["addIfElseCondHeader"]
```
*Figure 2: Data flow from CFG structuring analysis to C code generation routines.*

Sources: `src/boomerang-plugins/codegen/c/CCodeGenerator.h` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:13-209](), `src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h` [src/boomerang-plugins/codegen/c/ControlFlowAnalyzer.h:133-144]()

---

# Page: C Code Generator and Output

# C Code Generator and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/signatures/fortran.h](data/signatures/fortran.h)
- [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp](src/boomerang-plugins/codegen/c/CCodeGenerator.cpp)
- [src/boomerang-plugins/codegen/c/CCodeGenerator.h](src/boomerang-plugins/codegen/c/CCodeGenerator.h)
- [src/boomerang-plugins/codegen/c/CodeWriter.cpp](src/boomerang-plugins/codegen/c/CodeWriter.cpp)
- [src/boomerang-plugins/codegen/c/CodeWriter.h](src/boomerang-plugins/codegen/c/CodeWriter.h)
- [src/boomerang-plugins/decoder/CMakeLists.txt](src/boomerang-plugins/decoder/CMakeLists.txt)
- [src/boomerang-plugins/decoder/CapstoneDecoder.cpp](src/boomerang-plugins/decoder/CapstoneDecoder.cpp)
- [src/boomerang-plugins/decoder/CapstoneDecoder.h](src/boomerang-plugins/decoder/CapstoneDecoder.h)
- [src/boomerang/decomp/IndirectJumpAnalyzer.cpp](src/boomerang/decomp/IndirectJumpAnalyzer.cpp)
- [src/boomerang/decomp/IndirectJumpAnalyzer.h](src/boomerang/decomp/IndirectJumpAnalyzer.h)
- [src/boomerang/decomp/InterferenceFinder.cpp](src/boomerang/decomp/InterferenceFinder.cpp)
- [src/boomerang/decomp/LivenessAnalyzer.cpp](src/boomerang/decomp/LivenessAnalyzer.cpp)
- [src/boomerang/util/log/SeparateLogger.h](src/boomerang/util/log/SeparateLogger.h)
- [src/boomerang/visitor/expvisitor/ConstFinder.h](src/boomerang/visitor/expvisitor/ConstFinder.h)
- [src/boomerang/visitor/expvisitor/UsedLocalFinder.h](src/boomerang/visitor/expvisitor/UsedLocalFinder.h)
- [src/boomerang/visitor/stmtexpvisitor/StmtConstFinder.h](src/boomerang/visitor/stmtexpvisitor/StmtConstFinder.h)
- [tests/regression-tests/expected-outputs/OSX/phi/phi/phi.c](tests/regression-tests/expected-outputs/OSX/phi/phi/phi.c)
- [tests/regression-tests/expected-outputs/elf32-ppc/fibo/fibo/fibo.c](tests/regression-tests/expected-outputs/elf32-ppc/fibo/fibo/fibo.c)
- [tests/regression-tests/expected-outputs/ppc/fibo2/fibo2/fibo2.c](tests/regression-tests/expected-outputs/ppc/fibo2/fibo2/fibo2.c)
- [tests/regression-tests/expected-outputs/ppc/o4/fibo/fibo/fibo.c](tests/regression-tests/expected-outputs/ppc/o4/fibo/fibo/fibo.c)
- [tests/regression-tests/expected-outputs/ppc/o4/fibo2/fibo2/fibo2.c](tests/regression-tests/expected-outputs/ppc/o4/fibo2/fibo2/fibo2.c)
- [tests/regression-tests/expected-outputs/x86/asgngoto/asgngoto/asgngoto.c](tests/regression-tests/expected-outputs/x86/asgngoto/asgngoto/asgngoto.c)
- [tests/regression-tests/expected-outputs/x86/fibo3/fibo3/fibo3.c](tests/regression-tests/expected-outputs/x86/fibo3/fibo3/fibo3.c)
- [tests/regression-tests/expected-outputs/x86/fibo4/fibo4/fibo4.c](tests/regression-tests/expected-outputs/x86/fibo4/fibo4/fibo4.c)

</details>



## Purpose and Scope
This page details the implementation of Boomerang's back-end C code generation subsystem, anchored by the `CCodeGenerator` plugin and the `CodeWriter` utility. The code generator takes analyzed intermediate representations (`UserProc`, `IRFragment`, structured control flow, expression trees, and data types) and emits idiomatic C source code, handling operator precedence, declarations, prototypes, global variables, control structures, and function bodies. The `CodeWriter` manages file handles and writes the resulting text streams into modular output directories based on the program's module hierarchy.

Sources: [`src/boomerang-plugins/codegen/c/CCodeGenerator.h`](src/boomerang-plugins/codegen/c/CCodeGenerator.h), [`src/boomerang-plugins/codegen/c/CodeWriter.h`](src/boomerang-plugins/codegen/c/CodeWriter.h)

---

## Code Generation Architecture & Core Classes

The C code generation phase is initiated via the `ICodeGenerator` interface implemented by `CCodeGenerator` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:89-94](). It interacts with the `Project` database (`Prog`, `Module`, `UserProc`) to traverse global variables, function prototypes, and procedure bodies.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["CodeGeneratorPlugin"]
    B["StructuredControlFlow"]
    C["TypeRenderer"]
    end

    subgraph "CodeEntitySpace"
    D["CCodeGenerator"]
    E["ControlFlowAnalyzer"]
    F["CodeWriter"]
    G["UserProc"]
    end

    A --> D
    B --> E
    D --> F
    G --> D
```
*Figure 1: Natural Language to Code Entity Mapping for Code Generation Subsystem.*

Sources: [`src/boomerang-plugins/codegen/c/CCodeGenerator.h`](src/boomerang-plugins/codegen/c/CCodeGenerator.h), [`src/boomerang-plugins/codegen/c/CodeWriter.h`](src/boomerang-plugins/codegen/c/CodeWriter.h)

---

## Expression Emission and Operator Precedence

To ensure correct C syntax without redundant parentheses, `CCodeGenerator` utilizes an explicit operator precedence framework via the `OpPrec` enumeration.

```cpp
enum class OpPrec : uint8_t
{
    Invalid  = 0,
    Scope    = 1,  ///< (LTR) Primary scope resolution
    Prim     = 2,  ///< (LTR) Primary
    Unary    = 3,  ///< (RTL) Unary
    PtrMem   = 4,  ///< (LTR) C++ Pointer to Member
    Mult     = 5,  ///< (LTR) Multiplicative
    Add      = 6,  ///< (LTR) Additive
    BitShift = 7,  ///< (LTR) Bitwise Shift
    Comp3Way = 8,  ///< (LTR) 3-way comparison operator (C++20)
    Rel      = 9,  ///< (LTR) Relational
    Equal    = 10, ///< (LTR) Equality
    BitAnd   = 11, ///< (LTR) Bitwise AND
    BitXor   = 12, ///< (LTR) Bitwise Exclusive OR
    BitOr    = 13, ///< (LTR) Bitwise Inclusive OR
    LogAnd   = 14, ///< (LTR) Logical AND
    LogOr    = 15, ///< (LTR) Logical OR
    Cond     = 16, ///< (RTL) Ternary conditional operator
    Assign   = 16, ///< (RTL) Assignment
    Comma    = 17, ///< (LTR) Comma
    None     = 0xFF,
};
```

When expressions are emitted, the generator compares the precedence of child operators against the parent operator context to decide whether parentheses are required. Special cases like bit-extraction (`opAt`), array indices (`opArrayIndex`), and memory dereferences (`m[...]`) are translated directly into valid C constructs or pointer expressions.

Sources: [`src/boomerang-plugins/codegen/c/CCodeGenerator.h`](src/boomerang-plugins/codegen/c/CCodeGenerator.h), [`src/boomerang-plugins/codegen/c/CCodeGenerator.cpp`](src/boomerang-plugins/codegen/c/CCodeGenerator.cpp)

---

## Statement and Control Flow Emission

`CCodeGenerator` converts low-level and structured IR statements into C syntax. The main driver method `generateCode(const Prog *prog, Module *cluster, UserProc *proc, bool intermixRTL)` iterates through modules, procedures, and global variables [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:55-118]().

### Control Flow Structures
Structured control flow nodes supplied by the `ControlFlowAnalyzer` are translated into standard C blocks:
- **Pretested Loops**: `while (cond) { ... }` via `addPretestedLoopHeader` / `addPretestedLoopEnd` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:159-163]()
- **Endless Loops**: `for(;;) { ... }` via `addEndlessLoopHeader` / `addEndlessLoopEnd` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:166-170]()
- **Posttested Loops**: `do { ... } while (cond);` via `addPostTestedLoopHeader` / `addPostTestedLoopEnd` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:173-177]()
- **Switch/Case Conditionals**: `switch(cond) { case val: ... default: ... }` via `addCaseCondHeader`, `addCaseCondOption`, and `addCaseCondElse` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:180-193]()
- **Conditional Branches**: `if (cond) { ... } else { ... }` via `addIfCondHeader`, `addIfElseCondOption`, and `addIfCondEnd` [src/boomerang-plugins/codegen/c/CCodeGenerator.h:196-209]()

### Statement Handlers
- **Assignments**: Processed in `addAssignmentStatement`, handling `%PC` filtering, self-assignments (`a = a`), bitfield assignments (`opAt`), and short-form operators (`+=`, `++`) [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:121-206]().
- **Calls & Returns**: `addCallStatement` and `addReturnStatement` format procedure invocations and return expressions [src/boomerang-plugins/codegen/c/CCodeGenerator.h:115-132]().

Sources: [`src/boomerang-plugins/codegen/c/CCodeGenerator.cpp`](src/boomerang-plugins/codegen/c/CCodeGenerator.cpp), [`src/boomerang-plugins/codegen/c/CCodeGenerator.h`](src/boomerang-plugins/codegen/c/CCodeGenerator.h)

---

## Code Writer and File Output

The `CodeWriter` class manages writing formatted code lines to disk, segregating output streams per `Module` [src/boomerang-plugins/codegen/c/CodeWriter.cpp:40-63]().

```mermaid
graph TD
    A["CCodeGenerator"] -->|QStringList lines| B["CodeWriter"]
    B -->|Lookup Module| C["WriteDestMap"]
    C -->|Get outPath| D["Module"]
    C -->|Open File Stream| E["WriteDest"]
    E -->|Flush & Write| F["FileSystem (.c files)"]
```
*Figure 2: Data Flow and Architecture of CodeWriter File Emission.*

### Key Operations in `CodeWriter`
- **`writeCode(const Module *module, const QStringList &lines)`**: Checks if a file stream (`WriteDest`) already exists for the given `Module`. If not, it resolves the module's output path via `module->getOutPath("c")`, ensures parent directories exist, and opens a `QFile` stream [src/boomerang-plugins/codegen/c/CodeWriter.cpp:40-58]().
- **`WriteDest` Inner Class**: Wraps an `OStream` and `QFile` configured for text writing, ensuring automated flushing and safe resource cleanup on destruction [src/boomerang-plugins/codegen/c/CodeWriter.h:26-51](), [src/boomerang-plugins/codegen/c/CodeWriter.cpp:18-32]().

Sources: [`src/boomerang-plugins/codegen/c/CodeWriter.cpp`](src/boomerang-plugins/codegen/c/CodeWriter.cpp), [`src/boomerang-plugins/codegen/c/CodeWriter.h`](src/boomerang-plugins/codegen/c/CodeWriter.h)

---

## Sample Expected Outputs

Below is a representative expected output demonstrating function prototypes, local variable type comments, structured `if-else` conditionals, and `switch` statements generated by Boomerang:

```c
int main(int argc, char *argv[]);
void atexit(atexitfunc param1);
void MAIN__(char param1);


/** address: 0x08048824 */
int main(int argc, char *argv[])
{
    char local0; 		// m[esp - 40]

    f_setarg(argc, argv);
    f_setsig();
    f_init();
    atexit(0x8048584);
    MAIN__(local0);
    exit(0);
    return;
}

/** address: 0x080486cc */
void MAIN__(char param1)
{
    __size32 local0; 		// m[esp - 16]

    s_wsle(0x8049afc);
    do_lio(0x80489ac, 0x80489a8, "Input num:Input out of rangeTwo!Three!Four!", 10);
    e_wsle();
    
    local0 = 0x8048760;
    if (param1 == 2) {
        local0 = 0x8048793;
    }
    if (param1 == 3) {
        local0 = 0x80487c3;
    }
    switch(local0) {
    case 0x8048760:
        s_wsle(0x8049b24);
        break;
    case 0x8048793:
        s_wsle(0x8049b38);
        break;
    }
    return;
}
```

Sources: [`tests/regression-tests/expected-outputs/x86/asgngoto/asgngoto/asgngoto.c`](tests/regression-tests/expected-outputs/x86/asgngoto/asgngoto/asgngoto.c), [`tests/regression-tests/expected-outputs/OSX/phi/phi/phi.c`](tests/regression-tests/expected-outputs/OSX/phi/phi/phi.c)

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-cli/CommandlineDriver.cpp](src/boomerang-cli/CommandlineDriver.cpp)
- [src/boomerang-cli/CommandlineDriver.h](src/boomerang-cli/CommandlineDriver.h)
- [src/boomerang-cli/Main.cpp](src/boomerang-cli/Main.cpp)
- [src/boomerang-gui/Decompiler.h](src/boomerang-gui/Decompiler.h)
- [src/boomerang-gui/Main.cpp](src/boomerang-gui/Main.cpp)
- [src/boomerang-gui/MainWindow.cpp](src/boomerang-gui/MainWindow.cpp)
- [src/boomerang-gui/MainWindow.h](src/boomerang-gui/MainWindow.h)
- [src/boomerang-gui/MainWindow.ui](src/boomerang-gui/MainWindow.ui)
- [src/boomerang-gui/RTLEditor.cpp](src/boomerang-gui/RTLEditor.cpp)
- [src/boomerang-gui/RTLEditor.h](src/boomerang-gui/RTLEditor.h)
- [src/boomerang-gui/SettingsDlg.cpp](src/boomerang-gui/SettingsDlg.cpp)
- [src/boomerang-gui/SettingsDlg.h](src/boomerang-gui/SettingsDlg.h)
- [src/boomerang-gui/SettingsDlg.ui](src/boomerang-gui/SettingsDlg.ui)
- [src/boomerang/core/Settings.h](src/boomerang/core/Settings.h)
- [src/boomerang/core/Watcher.cpp](src/boomerang/core/Watcher.cpp)
- [src/boomerang/core/Watcher.h](src/boomerang/core/Watcher.h)
- [tests/unit-tests/boomerang-cli/CommandLineDriverTest.cpp](tests/unit-tests/boomerang-cli/CommandLineDriverTest.cpp)

</details>



The Boomerang decompiler provides two distinct front-end user interfaces built on top of the shared core library (`libboomerang`): a command-line interface (`boomerang-cli`) and a Qt-based graphical user interface (`boomerang-gui`). Both interfaces utilize the top-level `Project` and `Settings` infrastructure to drive binary loading, decoding, analysis, and code generation [src/boomerang-cli/CommandlineDriver.cpp:26-28](), [src/boomerang/core/Settings.h:25-26](), [src/boomerang-gui/Decompiler.h:32-33]().

---

## 7.1 Command Line Interface

The command-line interface is orchestrated by `CommandlineDriver` and entry point code in `Main.cpp`. It provides automated batch processing, option parsing for configuration flags, and an interactive console mode driven by user input or replay scripts [src/boomerang-cli/CommandlineDriver.cpp:104-199](), [src/boomerang-cli/CommandlineDriver.h:21-52](). 

For full technical details on command-line option parsing, `Main.cpp`, interactive console commands, and replay scripts, see [Command Line Interface](#7.1).

```mermaid
graph TD
    A["Main Entry Point"] --> B["CommandlineDriver"]
    B -->|Populates| C["Settings"]
    B -->|Drives| D["Project"]
    B -->|Optional| E["Console"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: CLI Control Flow and Code Entities*

**Sources:**
- `src/boomerang-cli/CommandlineDriver.cpp` [src/boomerang-cli/CommandlineDriver.cpp:26-32]()
- `src/boomerang-cli/CommandlineDriver.h` [src/boomerang-cli/CommandlineDriver.h:21-52]()
- `src/boomerang/core/Settings.h` [src/boomerang/core/Settings.h:25-103]()

---

## 7.2 Qt GUI

The graphical user interface (`boomerang-gui`) provides an interactive workstation environment for inspecting binaries, control flow graphs, RTLs, and decompiled C source code. It separates the heavy lifting of decompilation from the UI thread by executing tasks inside a threaded `Decompiler` worker object, which implements the `IWatcher` callback interface to report progress [src/boomerang-gui/MainWindow.cpp:27-40](), [src/boomerang-gui/Decompiler.h:32-48]().

For detailed coverage of `MainWindow`, the `Decompiler` background worker, `RTLEditor`, `SettingsDlg`, and the progress watcher interface, see [Qt GUI](#7.2).

```mermaid
graph TD
    A["MainWindow"] -->|Controls Thread| B["Decompiler Worker"]
    B -->|Implements| C["IWatcher"]
    A -->|Opens| D["RTLEditor"]
    A -->|Configures via| E["SettingsDlg"]
    B -->|Wraps| F["Project"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Qt GUI Architecture and Code Entities*

**Sources:**
- `src/boomerang-gui/MainWindow.cpp` [src/boomerang-gui/MainWindow.cpp:27-40]()
- `src/boomerang-gui/Decompiler.h` [src/boomerang-gui/Decompiler.h:32-48]()
- `src/boomerang-gui/RTLEditor.cpp` [src/boomerang-gui/RTLEditor.cpp:19-27]()
- `src/boomerang-gui/SettingsDlg.cpp` [src/boomerang-gui/SettingsDlg.cpp:24-28]()
- `src/boomerang/core/Watcher.h` [src/boomerang/core/Watcher.h:21-74]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-cli/CommandlineDriver.cpp](src/boomerang-cli/CommandlineDriver.cpp)
- [src/boomerang-cli/CommandlineDriver.h](src/boomerang-cli/CommandlineDriver.h)
- [src/boomerang-cli/Console.cpp](src/boomerang-cli/Console.cpp)
- [src/boomerang-cli/Console.h](src/boomerang-cli/Console.h)
- [src/boomerang-gui/SettingsDlg.cpp](src/boomerang-gui/SettingsDlg.cpp)
- [src/boomerang-gui/SettingsDlg.ui](src/boomerang-gui/SettingsDlg.ui)
- [src/boomerang/core/Settings.h](src/boomerang/core/Settings.h)
- [src/boomerang/db/Prog.cpp](src/boomerang/db/Prog.cpp)
- [src/boomerang/db/Prog.h](src/boomerang/db/Prog.h)
- [src/boomerang/passes/early/GlobalConstReplacePass.cpp](src/boomerang/passes/early/GlobalConstReplacePass.cpp)
- [tests/unit-tests/boomerang-cli/CommandLineDriverTest.cpp](tests/unit-tests/boomerang-cli/CommandLineDriverTest.cpp)
- [tests/unit-tests/boomerang/db/ProgTest.cpp](tests/unit-tests/boomerang/db/ProgTest.cpp)
- [tests/unit-tests/boomerang/db/ProgTest.h](tests/unit-tests/boomerang/db/ProgTest.h)

</details>



## Purpose and Scope

The Command Line Interface (CLI) provides a text-based frontend to the Boomerang decompiler library (`libboomerang`). It is implemented via the `CommandlineDriver` and `Console` classes in the `boomerang-cli` executable target (`[src/boomerang-cli/CommandlineDriver.h:21-83]()`, `[src/boomerang-cli/Console.h:53-101]()`). This interface is responsible for parsing command-line options, populating global and project-level settings, orchestrating the decompiler pipeline (load, decode, decompile, code generation), running an interactive command console, and executing automated replay scripts.

---

## 1. CommandlineDriver Option Parsing and Execution Flow

The `CommandlineDriver` class serves as the primary controller for the CLI application (`[src/boomerang-cli/CommandlineDriver.h:21-83]()`). When launched, `Main.cpp` instantiates a `CommandlineDriver` and invokes `applyCommandline()` with the argument list (`[src/boomerang-cli/CommandlineDriver.cpp:104-111]()`). 

Option parsing iterates through arguments sequentially (`[src/boomerang-cli/CommandlineDriver.cpp:115-127]()`), recognizing flags for help, version, logging levels, debugging toggles, and analysis restrictions. Recognized options update state directly within the project's `Settings` instance (`[src/boomerang/core/Settings.h:49-103]()`). Unrecognized or improperly formatted arguments trigger help text generation and exit codes (`[src/boomerang-cli/CommandlineDriver.cpp:38-101]()`).

### Architecture and Execution Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["Command Line Arguments"] --> Driver["CommandlineDriver"]
        Interactive["Interactive Shell / Replay File"] --> Console["Console"]
    end

    subgraph "Code Entity Space"
        Driver -->|applyCommandline| Settings["Settings"]
        Driver -->|decompile| Proj["Project"]
        Console -->|handleCommand| Proj
        Proj --> ProgDB["Prog"]
        Proj --> Loader["Binary Loader Plugins"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** `[src/boomerang-cli/CommandlineDriver.h:21-83](), [src/boomerang-cli/CommandlineDriver.cpp:104-111](), [src/boomerang/core/Settings.h:49-103]()`

---

## 2. Command-Line Flags and Settings Integration

Options passed to `boomerang-cli` modify fields inside the `Settings` object (`[src/boomerang/core/Settings.h:49-103]()`). The flags are categorized into several functional groups:

- **Symbols**: `-s <addr> <name>` defines symbols, and `-sf <filename>` loads symbol/signature files (`[src/boomerang-cli/CommandlineDriver.cpp:48-51]()`).
- **Decoding & Decompilation**: `--decode-only`, `--ssl <file>`, `-e <addr>` (decode/decompile specific procedure), `-E <addr>` (no callees + decode), `-ic` (decode through indirect calls), `-S <min>` (timeout), and `-t` (trace instructions) (`[src/boomerang-cli/CommandlineDriver.cpp:52-61]()`).
- **Output**: `-v` (verbose), `--log-level <n>`, `-o <output_path>`, `-r` (print RTLs), `-gd <dot_file>`, `-gc` (call graph dot), and `-gs` (symbol file generation) (`[src/boomerang-cli/CommandlineDriver.cpp:63-72]()`).
- **Debugging**: Switches like `-dc`, `-dd`, `-dg`, `-dl`, `-dp`, `-dt`, and `-du` enable detailed component-level debug tracing (`[src/boomerang-cli/CommandlineDriver.cpp:78-85]()`).
- **Restrictions**: Flags prefixed with lowercase/uppercase letters (e.g., `-nc` for no callees, `-nd` for no dataflow, `-nT` for no type analysis) restrict specific optimization or analysis passes (`[src/boomerang-cli/CommandlineDriver.cpp:87-99]()`).

**Sources:** `[src/boomerang-cli/CommandlineDriver.cpp:38-101](), [src/boomerang/core/Settings.h:49-103]()`

---

## 3. Interactive Mode and Console Commands

When invoked with `-i` (with an optional script file), `CommandlineDriver` enters interactive mode via `interactiveMain()`, which delegates input processing to the `Console` class (`[src/boomerang-cli/Console.h:53-101](), [src/boomerang-cli/Console.cpp:31-60]()`).

### Console Command Dispatch

The `Console` class maps text strings to `CommandType` enumerations (`[src/boomerang-cli/Console.cpp:31-47]()`). Input lines are split into a primary command and arguments using `splitCommand()`, which correctly handles quoted string literals (`[src/boomerang-cli/Console.cpp:101-154]()`).

```mermaid
graph TD
    Input["Console Input Line"] --> Split["Console::splitCommand"]
    Split -->|Success| Proc["Console::processCommand"]
    Proc --> Match{CommandType}
    
    Match -->|"decode"| Dec["Console::handleDecode"]
    Match -->|"decompile"| Decomp["Console::handleDecompile"]
    Match -->|"codegen"| CG["Console::handleCodegen"]
    Match -->|"replay"| Rep["Console::handleReplay"]
    Match -->|"exit / quit"| Exit["Console::handleExit"]
    Match -->|"help"| Help["Console::handleHelp"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Supported interactive commands include:
- `decode <file>`: Loads and decodes a binary (`[src/boomerang-cli/Console.cpp:188-213]()`).
- `decompile`: Runs analysis passes over loaded procedures.
- `codegen`: Triggers backend code generation.
- `move`, `add`, `delete`, `rename`: Manipulate database elements (modules, functions, symbols).
- `info`: Displays project status and loaded symbols.
- `print`: Outputs RTL or intermediate representations.
- `replay <file>`: Executes scripts of console commands.

**Sources:** `[src/boomerang-cli/Console.h:20-46](), [src/boomerang-cli/Console.cpp:31-178]()`

---

## 4. Replay Scripts

Automated regression and batch tasks are supported through replay script files via `Console::replayFile()` (`[src/boomerang-cli/Console.cpp:63-98]()`). 

`replayFile()` opens the target file in read-only text mode and reads commands line-by-line (`[src/boomerang-cli/Console.cpp:71-84]()`). Each line is echoed to standard output (`[src/boomerang-cli/Console.cpp:85]()`) and passed directly to `handleCommand()` (`[src/boomerang-cli/Console.cpp:86]()`). If any command returns a failure status (other than `CommandStatus::ExitProgram`), script execution terminates immediately to prevent cascading errors (`[src/boomerang-cli/Console.cpp:88-94]()`).

**Sources:** `[src/boomerang-cli/Console.cpp:63-98]()`

---

# Page: Qt GUI

# Qt GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-cli/Main.cpp](src/boomerang-cli/Main.cpp)
- [src/boomerang-gui/Decompiler.cpp](src/boomerang-gui/Decompiler.cpp)
- [src/boomerang-gui/Decompiler.h](src/boomerang-gui/Decompiler.h)
- [src/boomerang-gui/Main.cpp](src/boomerang-gui/Main.cpp)
- [src/boomerang-gui/MainWindow.cpp](src/boomerang-gui/MainWindow.cpp)
- [src/boomerang-gui/MainWindow.h](src/boomerang-gui/MainWindow.h)
- [src/boomerang-gui/MainWindow.ui](src/boomerang-gui/MainWindow.ui)
- [src/boomerang-gui/RTLEditor.cpp](src/boomerang-gui/RTLEditor.cpp)
- [src/boomerang-gui/RTLEditor.h](src/boomerang-gui/RTLEditor.h)
- [src/boomerang-gui/SettingsDlg.h](src/boomerang-gui/SettingsDlg.h)
- [src/boomerang/core/Project.cpp](src/boomerang/core/Project.cpp)
- [src/boomerang/core/Project.h](src/boomerang/core/Project.h)
- [src/boomerang/core/Watcher.cpp](src/boomerang/core/Watcher.cpp)
- [src/boomerang/core/Watcher.h](src/boomerang/core/Watcher.h)

</details>



## Purpose and Scope

The Qt GUI frontend (`boomerang-gui`) provides a desktop user interface for the Boomerang decompiler library (`libboomerang`). It isolates long-running tasks—such as binary loading, disassembly, decompilation analysis, and code generation—in a background worker thread managed by the `Decompiler` class [src/boomerang-gui/MainWindow.cpp:27-40](). It utilizes Boomerang's `IWatcher` interface [src/boomerang/core/Watcher.h:21-24]() to stream real-time progress updates, database creations, and state changes back to the main UI thread via Qt signals and slots [src/boomerang-gui/Decompiler.h:49-75]().

---

## 1. MainWindow and Decompiler Worker Object

The graphical user interface is anchored by `MainWindow`, which initializes the application layout (`Ui::MainWindow`), registers metatypes such as `Address`, instantiates the `Decompiler` worker object, and moves it to a dedicated background `QThread` (`m_decompilerThread`) [src/boomerang-gui/MainWindow.cpp:27-40]().

`Decompiler` inherits from both `QObject` and `IWatcher` [src/boomerang-gui/Decompiler.h:32-33](). It encapsulates a core `Project` instance (`m_project`) [src/boomerang-gui/Decompiler.h:107]() which serves as the top-level driver for libboomerang. When the user interacts with workflow controls in `MainWindow` (such as loading an input file or initiating decompilation), signals are dispatched across thread boundaries to execute corresponding slots on the `Decompiler` worker [src/boomerang-gui/MainWindow.cpp:66-73]().

### Threading and Component Architecture

```mermaid
graph TD
    subgraph "Main UI Thread"
        MW[MainWindow] --> UI[Ui::MainWindow]
        MW --> TH[QThread m_decompilerThread]
    end

    subgraph "Worker Thread"
        DC[Decompiler] --> PRJ[Project]
    end

    TH -.->|"moveToThread"| DC
    MW -->|"Signals / Slots"| DC
    DC -.->|"IWatcher Callbacks"| PRJ

    style MW fill:#none,stroke:#000,stroke-width:2px
    style DC fill:#none,stroke:#000,stroke-width:2px
    style PRJ fill:#none,stroke:#000,stroke-width:2px
```

Sources: `src/boomerang-gui/MainWindow.cpp`, `src/boomerang-gui/MainWindow.h`, `src/boomerang-gui/Decompiler.cpp`, `src/boomerang-gui/Decompiler.h`

---

## 2. Watcher Progress Interface (`IWatcher` & `Decompiler`)

Boomerang's core library decouples analysis output from frontend display mechanisms via the `IWatcher` virtual interface [src/boomerang/core/Watcher.h:21-24](). `Project` maintains a set of registered watchers (`m_watchers`) and invokes their callback functions during various stages of program analysis [src/boomerang/core/Project.h:127-175](), [src/boomerang/core/Project.cpp:37]().

`Decompiler` implements `IWatcher` to intercept these notifications [src/boomerang-gui/Decompiler.h:32-48]`:
- `onFunctionCreated()` [src/boomerang-gui/Decompiler.cpp:182-208]() / `onFunctionRemoved()` [src/boomerang-gui/Decompiler.cpp:211-219]() track the discovery of library procedures or user procedures.
- `onDecompileInProgress()` [src/boomerang-gui/Decompiler.cpp:176-179]() tracks individual procedure decompilation progress.
- `onDecompileDebugPoint()` [src/boomerang-gui/Decompiler.cpp:244-247]() handles debugging breakpoints during decompilation.

Upon receiving these callbacks, `Decompiler` emits corresponding Qt signals (`userProcCreated`, `procDecompileStarted`, `debugPointHit`, etc.) [src/boomerang-gui/Decompiler.h:49-75](). `MainWindow` connects these signals to UI slot handlers that update tree views, tables, and workflow states [src/boomerang-gui/MainWindow.cpp:41-65]().

### Watcher and Signal/Slot Data Flow

```mermaid
sequenceDiagram
    participant PRJ as "Project"
    participant DC as "Decompiler (IWatcher)"
    participant MW as "MainWindow (UI Thread)"

    PRJ->>DC: "onFunctionCreated(Function *function)"
    DC->>MW: "userProcCreated(QString name, Address entryAddr)"
    MW->>MW: "showNewUserProc(...) [Updates tblUserProcs]"
    
    PRJ->>DC: "onDecompileInProgress(UserProc *p)"
    DC->>MW: "procDecompileStarted(QString procName)"
    MW->>MW: "showDecompilingProc(...) [Updates Workflow Status]"
```

Sources: `src/boomerang/core/Watcher.h`, `src/boomerang/core/Project.cpp`, `src/boomerang/core/Project.h`, `src/boomerang-gui/Decompiler.cpp`, `src/boomerang-gui/Decompiler.h`, `src/boomerang-gui/MainWindow.cpp`

---

## 3. Key GUI Components (`RTLEditor` & `SettingsDlg`)

Beyond the primary workflow view, `boomerang-gui` provides specialized dialogs and editors:

- **`RTLEditor`**: Inherits from `QPlainTextEdit` [src/boomerang-gui/RTLEditor.h:26]() to display Low-Level Register Transfer Language (RTL) instructions for a given procedure [src/boomerang-gui/RTLEditor.cpp:19-27](). It interacts with `Decompiler::getRTLForProc()` to format procedure IR into text representations [src/boomerang-gui/RTLEditor.cpp:30-39](), [src/boomerang-gui/Decompiler.cpp:228-241]().
- **`SettingsDlg`**: Inherits from `QDialog` [src/boomerang-gui/SettingsDlg.h:29]() to provide an inspection and modification interface for decompiler configuration parameters (`Settings`) [src/boomerang-gui/SettingsDlg.h:47]().

Sources: `src/boomerang-gui/RTLEditor.h`, `src/boomerang-gui/RTLEditor.cpp`, `src/boomerang-gui/Decompiler.cpp`, `src/boomerang-gui/SettingsDlg.h`

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/util/Address.cpp](src/boomerang/util/Address.cpp)
- [src/boomerang/util/Address.h](src/boomerang/util/Address.h)
- [src/boomerang/util/ByteUtil.cpp](src/boomerang/util/ByteUtil.cpp)
- [src/boomerang/util/ByteUtil.h](src/boomerang/util/ByteUtil.h)
- [src/boomerang/util/Util.cpp](src/boomerang/util/Util.cpp)
- [src/boomerang/util/Util.h](src/boomerang/util/Util.h)

</details>



The **Utilities and Infrastructure** module provides foundational shared code, data structures, low-level abstractions, endianness conversion routines, address representations, logging facilities, and visualization graph writers used across all layers of the Boomerang decompiler. 

For detailed technical references, refer to the child pages:
- [Core Utilities: Address, Bytes, Intervals](#8.1)
- [IR Collections and Logging](#8.2)

---

## 8.1 Core Utilities: Address, Bytes, and Intervals

The core utility layer establishes fundamental types for handling source and host memory addresses, endianness normalization, bit manipulation, and interval containers. 

The `Address` class [src/boomerang/util/Address.h:25-127]() represents machine-independent source code addresses, supporting arithmetic operations, source bit-width configuration (`Address::setSourceBits`) [src/boomerang/util/Address.h:44](), and zero/invalid sentinels [src/boomerang/util/Address.h:31-32](). In parallel, `HostAddress` [src/boomerang/util/Address.h:130-200]() handles host-specific memory pointers for emulation and binary loading.

Byte-level manipulation and endianness corrections are centralized in `ByteUtil.h` [src/boomerang/util/ByteUtil.h:20-118](), providing `Endian` enums (`Little`, `Big`) [src/boomerang/util/ByteUtil.h:20-25](), endianness swapping functions (`swapEndian`, `normEndian`) [src/boomerang/util/ByteUtil.h:41-73](), and safe memory read/write routines (`readDWord`, `writeDWord`) [src/boomerang/util/ByteUtil.h:77-87](). General helper functions in `Util` namespace handle string escaping (`escapeStr`) [src/boomerang/util/Util.h:34](), container searches, and stack offset extraction (`getStackOffset`, `getStackRegisterIndex`) [src/boomerang/util/Util.h:90-97]().

For detailed implementations of interval maps, sets, and helper test suites, see [Core Utilities: Address, Bytes, Intervals](#8.1).

```mermaid
graph TD
    A["Address"] -->|Manages| B["SourceAddress32Or64"]
    C["HostAddress"] -->|Wraps| D["VoidPointer"]
    E["ByteUtil"] -->|Provides| F["EndianHandling"]
    E -->|Provides| G["BitMasksAndSignExtension"]
    H["UtilNamespace"] -->|Provides| I["StackOffsetHelpers"]
    H -->|Provides| J["StringEscaping"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 8.1: Core Utilities Component Mapping*

**Sources:**
- `src/boomerang/util/Address.h` [src/boomerang/util/Address.h:25-200]()
- `src/boomerang/util/Address.cpp` [src/boomerang/util/Address.cpp:17-92]()
- `src/boomerang/util/Util.h` [src/boomerang/util/Util.h:27-98]()
- `src/boomerang/util/Util.cpp` [src/boomerang/util/Util.cpp:24-112]()
- `src/boomerang/util/ByteUtil.h` [src/boomerang/util/ByteUtil.h:20-118]()
- `src/boomerang/util/ByteUtil.cpp` [src/boomerang/util/ByteUtil.cpp:15-103]()

---

## 8.2 IR Collections, Logging, and Visualization

Boomerang relies on specialized collections tailored for intermediate representation (IR) elements, expressions, and statements, as well as robust logging and graph export facilities. 

Specialized container classes manage sets of locations, statements, and assignments (`LocationSet`, `StatementList`, `StatementSet`, `AssignSet`), enabling efficient dataflow tracking and graph analyses like `ConnectionGraph`. 

For diagnostics and debugging, the logging subsystem (`Log`, `SeparateLogger`) routes diagnostic output across various verbosity levels and subsystems. Furthermore, visualization writers enable exporting expressions (`Exp`), control flow graphs (`CFG`), and dataflow graphs (`DFG`) into Graphviz `.dot` format for graphical inspection and debugging.

For detailed container structures, algorithms, and logging configurations, see [IR Collections and Logging](#8.2).

```mermaid
graph TD
    subgraph "LoggingAndDebug"
        L["Log"] --> SL["SeparateLogger"]
    end
    subgraph "Collections"
        LS["LocationSet"] --> SLst["StatementList"]
        SLst --> AS["AssignSet"]
    end
    subgraph "GraphWriters"
        CFGW["CFGDotWriter"] --> Dot["DotGraphFile"]
        DFGW["DFGDotWriter"] --> Dot
        ExpW["ExpDotWriter"] --> Dot
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 8.2: IR Collections and Logging Subsystem Mapping*

**Sources:**
- `src/boomerang/util/Address.h` [src/boomerang/util/Address.h:1-203]()
- `src/boomerang/util/Util.h` [src/boomerang/util/Util.h:1-98]()

---

# Page: Core Utilities: Address, Bytes, Intervals

# Core Utilities: Address, Bytes, Intervals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/loader/elf/ElfTypes.h](src/boomerang-plugins/loader/elf/ElfTypes.h)
- [src/boomerang-plugins/loader/machO/macho-apple.h](src/boomerang-plugins/loader/machO/macho-apple.h)
- [src/boomerang-plugins/loader/machO/nlist.h](src/boomerang-plugins/loader/machO/nlist.h)
- [src/boomerang/ssl/exp/ExpHelp.cpp](src/boomerang/ssl/exp/ExpHelp.cpp)
- [src/boomerang/ssl/exp/ExpHelp.h](src/boomerang/ssl/exp/ExpHelp.h)
- [src/boomerang/util/Address.cpp](src/boomerang/util/Address.cpp)
- [src/boomerang/util/Address.h](src/boomerang/util/Address.h)
- [src/boomerang/util/ByteUtil.cpp](src/boomerang/util/ByteUtil.cpp)
- [src/boomerang/util/ByteUtil.h](src/boomerang/util/ByteUtil.h)
- [src/boomerang/util/Interval.h](src/boomerang/util/Interval.h)
- [src/boomerang/util/Util.cpp](src/boomerang/util/Util.cpp)
- [src/boomerang/util/Util.h](src/boomerang/util/Util.h)
- [src/boomerang/visitor/Visitor.h](src/boomerang/visitor/Visitor.h)
- [tests/unit-tests/boomerang/util/AssignSetTest.cpp](tests/unit-tests/boomerang/util/AssignSetTest.cpp)
- [tests/unit-tests/boomerang/util/AssignSetTest.h](tests/unit-tests/boomerang/util/AssignSetTest.h)
- [tests/unit-tests/boomerang/util/IntervalMapTest.cpp](tests/unit-tests/boomerang/util/IntervalMapTest.cpp)
- [tests/unit-tests/boomerang/util/IntervalMapTest.h](tests/unit-tests/boomerang/util/IntervalMapTest.h)
- [tests/unit-tests/boomerang/util/UtilTest.cpp](tests/unit-tests/boomerang/util/UtilTest.cpp)
- [tests/unit-tests/boomerang/util/UtilTest.h](tests/unit-tests/boomerang/util/UtilTest.h)

</details>



This page details the core utility layer of the Boomerang decompiler codebase, encompassing target-independent memory address representations (`Address` and `HostAddress`), endianness and byte-level manipulation routines (`ByteUtil`), right-open interval abstractions (`Interval`), and miscellaneous helper routines (`Util`). These foundational components are leveraged extensively across binary loading, instruction decoding, intermediate representation (IR) management, and dataflow analysis.

---

## 1. Address and HostAddress Management

Boomerang distinguishes between addresses on the target binary's architecture (`Address`) and pointers on the host machine executing the decompiler (`HostAddress`). This separation allows cross-architecture decompilation where target pointer widths (e.g., 32-bit or 64-bit source machines) may differ from the host execution environment.

The `Address` class (`[src/boomerang/util/Address.h:25-127]()`) encapsulates a source machine address value of type `uintptr_t`. It tracks the source architecture's bit width via a static member `m_sourceBits` (`[src/boomerang/util/Address.h:125]()`), defaulting to 32 bits (`[src/boomerang/util/Address.cpp:19]()`), which can be configured dynamically using `Address::setSourceBits()` (`[src/boomerang/util/Address.h:44]()`). Masking ensures that address operations respect the configured bit count (`[src/boomerang/util/Address.h:66]()`).

`HostAddress` (`[src/boomerang/util/Address.h:130-200]()`) represents raw host pointers or calculated offsets in the host's memory space, providing safe conversions and pointer arithmetic relative to loaded binary images.

### Diagram: Address and HostAddress Entity Architecture

```mermaid
graph TD
    A["Address"] --> B["m_value (uintptr_t)"]
    A --> C["m_sourceBits (Static Byte)"]
    A --> D["getSourceMask()"]
    
    HA["HostAddress"] --> HB["m_value (uintptr_t)"]
    HA --> HC["HostAddress(const void *ptr)"]
    HA --> HD["HostAddress(Address srcAddr, ptrdiff_t hostDiff)"]

    style A fill:#ffffff,stroke:#000000,stroke-width:1px
    style HA fill:#ffffff,stroke:#000000,stroke-width:1px
```
Sources: `[src/boomerang/util/Address.h:25-200](), [src/boomerang/util/Address.cpp:10-92]()`

---

## 2. Byte Manipulation and Endianness Helpers

Binary analysis requires handling multiple endianness models. The `ByteUtil` module (`[src/boomerang/util/ByteUtil.h:20-118]()`) provides enumerations, bit masks, endian swappers, readers, writers, and sign-extension utilities.

### Endianness Representation and Normalization
The `Endian` enum defines `Little`, `Big`, and `Invalid` states (`[src/boomerang/util/ByteUtil.h:20-25]()`). 
Functions such as `Util::swapEndian()` (`[src/boomerang/util/ByteUtil.h:41-62]()`) reverse byte order for `SWord`, `DWord`, and `QWord` types. `Util::normEndian()` (`[src/boomerang/util/ByteUtil.h:71-73]()`) conditionally swaps bytes if the source endianness differs from the host architecture.

### Memory Access Routines
Safe data retrieval and serialization respecting target endianness are implemented via:
*   `Util::readByte()`, `Util::readWord()`, `Util::readDWord()`, `Util::readQWord()` (`[src/boomerang/util/ByteUtil.h:77-80]()`)
*   `Util::writeByte()`, `Util::writeWord()`, `Util::writeDWord()`, `Util::writeQWord()` (`[src/boomerang/util/ByteUtil.h:84-87]()`)

### Sign Extension and Magic Testing
*   `Util::signExtend<TgtType>()` (`[src/boomerang/util/ByteUtil.h:99-109]()`) handles sign extension of arbitrary-width integers, overcoming integer promotion side effects.
*   `Util::testMagic()` (`[src/boomerang/util/ByteUtil.h:117]()`) matches raw byte buffers against expected magic number byte sequences.

### Diagram: Endianness Conversion Data Flow

```mermaid
graph TD
    InputBuffer["Raw Buffer Byte Pointer"] --> ReadFunc["Util::readDWord(src, srcEndian)"]
    ReadFunc --> CheckEndian{"srcEndian == Host Endian?"}
    CheckEndian -- "No" --> Swap["Util::swapEndian(value)"]
    CheckEndian -- "Yes" --> ReturnVal["Return Normalized Value"]
    Swap --> ReturnVal

    style InputBuffer fill:#ffffff,stroke:#000000,stroke-width:1px
    style ReadFunc fill:#ffffff,stroke:#000000,stroke-width:1px
    style CheckEndian fill:#ffffff,stroke:#000000,stroke-width:1px
    style Swap fill:#ffffff,stroke:#000000,stroke-width:1px
    style ReturnVal fill:#ffffff,stroke:#000000,stroke-width:1px
```
Sources: `[src/boomerang/util/ByteUtil.h:20-118](), [src/boomerang/util/ByteUtil.cpp]()`

---

## 3. Intervals and Interval Maps

The `Interval<T>` template class (`[src/boomerang/util/Interval.h:20-111]()`) models right-open intervals `[lower, upper)` utilized for memory section mapping, address range checks, and symbol tracking.

### Key Methods and Operations
*   `contains(const T &value)` (`[src/boomerang/util/Interval.h:69]()`): Returns `true` if `value` falls within `[lower, upper)`. Note that the upper bound returns `false` due to the right-open definition.
*   `canMergeWith(const Interval<T> &other)` (`[src/boomerang/util/Interval.h:76-79]()`): Checks if two intervals overlap or are adjacent without holes.
*   `containsInterval(const Interval<T> &other)` (`[src/boomerang/util/Interval.h:83-86]()`): Verifies complete containment.
*   Operator `+` (`[src/boomerang/util/Interval.h:100-106, 118-121]()`): Merges two compatible intervals into a bounding union interval.

Sources: `[src/boomerang/util/Interval.h:20-121](), [tests/unit-tests/boomerang/util/IntervalMapTest.h:16-28]()`

---

## 4. General Utility Functions

The `Util` namespace (`[src/boomerang/util/Util.h:27-98]()`) provides helper routines for string escaping, stream formatting, collections, and stack offset extraction.

### Core Helpers
*   `Util::escapeStr(const char *str)` (`[src/boomerang/util/Util.h:34](), [src/boomerang/util/Util.cpp:26-60]()`): Escapes non-printable characters and quotes into C/C++ string literal equivalents (e.g., `\n`, `\t`, `\"`).
*   `Util::alignStream(OStream &str, int align)` (`[src/boomerang/util/Util.h:36](), [src/boomerang/util/Util.cpp:63-67]()`): Pads output streams for formatting.
*   `Util::inRange(const T &value, const U1 &rangeStart, const U2 &rangeEnd)` (`[src/boomerang/util/Util.h:59-64]()`): Half-open range inclusion test.
*   `Util::isContained(const Cont &cont, const T &value)` (`[src/boomerang/util/Util.h:67-72]()`): Linear search container containment check.
*   `Util::getStackOffset(SharedConstExp e, int sp)` (`[src/boomerang/util/Util.cpp:70-100]()`): Extracts immediate stack offsets from memory expressions (e.g., `m[sp + 4]` yields `4`).
*   `Util::getStackRegisterIndex(const Prog *prog)` (`[src/boomerang/util/Util.cpp:103-112]()`): Returns the architecture-specific stack register index (e.g., `REG_X86_ESP` for X86, `REG_PPC_G1` for PowerPC).

Sources: `[src/boomerang/util/Util.h:27-98](), [src/boomerang/util/Util.cpp:24-112]()`

---

## 5. Unit Testing Suite

Core utilities are verified by dedicated unit tests using Qt's testing framework (`QTest`).
*   `UtilTest` (`[tests/unit-tests/boomerang/util/UtilTest.cpp:18-123]()`) validates string escaping, bit mask calculations, endian swapping, serialization reads/writes, and sign extension.
*   `IntervalMapTest` (`[tests/unit-tests/boomerang/util/IntervalMapTest.h:16-28]()`) ensures correctness of interval insertion, lookup, merging, and range queries.
*   `AssignSetTest` (`[tests/unit-tests/boomerang/util/AssignSetTest.cpp:18-201]()`) verifies assignment set operations such as set unions, intersections, differences, and subset checks.

Sources: `[tests/unit-tests/boomerang/util/UtilTest.cpp:1-127](), [tests/unit-tests/boomerang/util/IntervalMapTest.h:16-28](), [tests/unit-tests/boomerang/util/AssignSetTest.cpp:18-204]()`

---

# Page: IR Collections and Logging

# IR Collections and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/ssl/type/Type.cpp](src/boomerang/ssl/type/Type.cpp)
- [src/boomerang/ssl/type/Type.h](src/boomerang/ssl/type/Type.h)
- [src/boomerang/ssl/type/UnionType.cpp](src/boomerang/ssl/type/UnionType.cpp)
- [src/boomerang/ssl/type/UnionType.h](src/boomerang/ssl/type/UnionType.h)
- [src/boomerang/util/ArgSourceProvider.cpp](src/boomerang/util/ArgSourceProvider.cpp)
- [src/boomerang/util/ArgSourceProvider.h](src/boomerang/util/ArgSourceProvider.h)
- [src/boomerang/util/CMakeLists.txt](src/boomerang/util/CMakeLists.txt)
- [src/boomerang/util/ConnectionGraph.cpp](src/boomerang/util/ConnectionGraph.cpp)
- [src/boomerang/util/ConnectionGraph.h](src/boomerang/util/ConnectionGraph.h)
- [src/boomerang/util/LocationSet.cpp](src/boomerang/util/LocationSet.cpp)
- [src/boomerang/util/LocationSet.h](src/boomerang/util/LocationSet.h)
- [src/boomerang/util/StatementList.cpp](src/boomerang/util/StatementList.cpp)
- [src/boomerang/util/StatementList.h](src/boomerang/util/StatementList.h)
- [src/boomerang/util/StatementSet.cpp](src/boomerang/util/StatementSet.cpp)
- [src/boomerang/util/StatementSet.h](src/boomerang/util/StatementSet.h)
- [src/boomerang/util/log/Log.cpp](src/boomerang/util/log/Log.cpp)
- [src/boomerang/util/log/Log.h](src/boomerang/util/log/Log.h)
- [src/boomerang/visitor/stmtexpvisitor/UsedLocsVisitor.h](src/boomerang/visitor/stmtexpvisitor/UsedLocsVisitor.h)
- [tests/unit-tests/boomerang/ssl/type/UnionTypeTest.cpp](tests/unit-tests/boomerang/ssl/type/UnionTypeTest.cpp)
- [tests/unit-tests/boomerang/ssl/type/UnionTypeTest.h](tests/unit-tests/boomerang/ssl/type/UnionTypeTest.h)
- [tests/unit-tests/boomerang/util/ConnectionGraphTest.cpp](tests/unit-tests/boomerang/util/ConnectionGraphTest.cpp)
- [tests/unit-tests/boomerang/util/ConnectionGraphTest.h](tests/unit-tests/boomerang/util/ConnectionGraphTest.h)
- [tests/unit-tests/boomerang/util/LocationSetTest.cpp](tests/unit-tests/boomerang/util/LocationSetTest.cpp)
- [tests/unit-tests/boomerang/util/LocationSetTest.h](tests/unit-tests/boomerang/util/LocationSetTest.h)
- [tests/unit-tests/boomerang/util/StatementListTest.cpp](tests/unit-tests/boomerang/util/StatementListTest.cpp)
- [tests/unit-tests/boomerang/util/StatementListTest.h](tests/unit-tests/boomerang/util/StatementListTest.h)

</details>



This page documents the utility data structures and infrastructure components under `src/boomerang/util/`, specifically focusing on Intermediate Representation (IR) collections (`LocationSet`, `StatementList`, `StatementSet`, `ConnectionGraph`), the logging subsystem (`Log`, `SeparateLogger`, `ILogSink`), and graph visualization dot writers.

---

## 1. IR Collections (`LocationSet`, `StatementList`, and `StatementSet`)

Boomerang utilizes specialized container classes to manage sets of locations (registers and memory expressions) and statements during dataflow analysis, SSA construction, and type recovery.

### `LocationSet`
`LocationSet` inherits from `ExpSet<Exp, lessExpStar>` and is specialized for storing collections of expressions representing variable locations or memory references [src/boomerang/util/LocationSet.h:26-27](). Because expressions can be subscripted using `RefExp` (representing versioned definitions), `LocationSet` provides dedicated lookup and management methods:
* `containsImplicit(SharedExp e)`: Checks whether an implicit definition (`e{-}` or `e{0}`) exists in the set for an unsubscripted location `e` [src/boomerang/util/LocationSet.h:41](), [src/boomerang/util/LocationSet.cpp:86-114]().
* `findNS(SharedExp e)`: Searches for a subscripted variant matching the unsubscripted expression `e` [src/boomerang/util/LocationSet.h:49](), [src/boomerang/util/LocationSet.cpp:60-83]().
* `findDifferentRef(const std::shared_ptr<RefExp> &ref, SharedExp &differentRef)`: Finds an alternate definition of the same base expression with a different statement reference number [src/boomerang/util/LocationSet.h:54](), [src/boomerang/util/LocationSet.cpp:117-151]().
* `addSubscript(const SharedStmt &def)`: Applies a variable subscript to each element in the set using the given defining statement [src/boomerang/util/LocationSet.h:58](), [src/boomerang/util/LocationSet.cpp:154-164]().

### `StatementList` and `StatementSet`
`StatementList` is a non-owning container wrapping `std::list<SharedStmt>` [src/boomerang/util/StatementList.h:28-32](). It supports statement ordering, insertion, removal, and dataflow operations:
* `makeIsect(StatementList &a, LocationSet &b)`: Computes the intersection of a statement list (assumed to be assignments) with a `LocationSet`, keeping only statements whose LHS matches a location in `b` [src/boomerang/util/StatementList.h:86](), [src/boomerang/util/StatementList.cpp:80-106]().
* `removeFirstDefOf(SharedExp loc)`: Erases and returns the first assignment defining `loc` [src/boomerang/util/StatementList.h:98](), [src/boomerang/util/StatementList.cpp:121-138]().
* `findOnLeft(SharedExp loc)`: Finds the first assignment statement where `loc` appears on the left-hand side [src/boomerang/util/StatementList.h:105](), [src/boomerang/util/StatementList.cpp:169-194]().

```mermaid
graph TD
  A["LocationSet"] -->|inherits| B["ExpSet<Exp, lessExpStar>"]
  A -->|manages| C["RefExp Subscripts"]
  D["StatementList"] -->|wraps| E["std::list<SharedStmt>"]
  D -->|supports| F["makeIsect"]
  D -->|supports| G["findOnLeft"]
  H["StatementSet"] -->|wraps| I["std::set<SharedStmt>"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/boomerang/util/LocationSet.h:26-61](), [src/boomerang/util/LocationSet.cpp:1-164]*, [src/boomerang/util/StatementList.h:28-112]*, [src/boomerang/util/StatementList.cpp:23-194]()*

---

## 2. Dataflow Connections (`ConnectionGraph`)

`ConnectionGraph` tracks equivalences, data dependencies, and connections between expressions or variables. It is heavily used during expression propagation and phi-node placement analysis to determine which locations share dataflow paths or must be unified.

*Sources: [src/boomerang/util/ConnectionGraph.h:1-30](), [src/boomerang/util/ConnectionGraph.cpp:1-100]*

---

## 3. Logging Subsystem (`Log`, `SeparateLogger`, Sinks)

The logging infrastructure provides centralized, severity-filtered diagnostic output supporting multiple concurrent output targets via log sinks.

### `Log` and `LogLevel`
The `Log` class acts as a singleton-managed dispatcher (`Log::getOrCreateLog()`) [src/boomerang/util/log/Log.h:73](), [src/boomerang/util/log/Log.cpp:48-55](). It supports several verbosity levels defined in `LogLevel`:
* `LogLevel::Fatal` (0)
* `LogLevel::Error` (1)
* `LogLevel::Warning` (2)
* `LogLevel::Message` / `Default` (3)
* `LogLevel::Verbose1` (4)
* `LogLevel::Verbose2` (5) [src/boomerang/util/log/Log.h:33-42]()

Convenience macros wrap logging calls with source code location (`__FILE__`, `__LINE__`):
* `LOG_FATAL(...)` [src/boomerang/util/log/Log.h:200]()
* `LOG_ERROR(...)` [src/boomerang/util/log/Log.h:201]()
* `LOG_WARN(...)` [src/boomerang/util/log/Log.h:202]()
* `LOG_MSG(...)` [src/boomerang/util/log/Log.h:203]()
* `LOG_VERBOSE(...)` [src/boomerang/util/log/Log.h:204]()

### Log Sinks
Output is routed to sinks implementing `ILogSink`. Built-in sink implementations include:
* `ConsoleLogSink`: Writes formatted log lines to standard output [src/boomerang/util/log/Log.cpp:111]()
* `FileLogSink`: Writes log streams to disk files (e.g., `boomerang.log`) [src/boomerang/util/log/Log.cpp:113-114]()

```mermaid
graph TD
  A["Macro_LOG_MSG"] -->|invokes| B["Log::getOrCreateLog"]
  B -->|checks level| C["Log::canLog"]
  C -->|dispatches| D["Log::write"]
  D -->|sinks to| E["ConsoleLogSink"]
  D -->|sinks to| F["FileLogSink"]
  G["SeparateLogger"] -->|specialized output| D

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/boomerang/util/log/Log.h:33-207](), [src/boomerang/util/log/Log.cpp:25-242]*

---

## 4. Graph and IR Dot Writers

To aid in debugging and visualization, Boomerang implements several dot format exporters located in `src/boomerang/util/`:
* `CFGDotWriter`: Generates Graphviz DOT output for Control Flow Graphs of procedures.
* `DFGWriter`: Outputs Data Flow Graphs.
* `CallGraphDotWriter`: Visualizes inter-procedural call graphs.
* `ExpDotWriter`: Renders expression ASTs as graphs.
* `UseGraphWriter`: Exports use-def chain structures.

```mermaid
graph TD
  A["BoomerangPassOrEngine"] -->|visualizes CFG| B["CFGDotWriter"]
  A -->|visualizes DFG| C["DFGWriter"]
  A -->|visualizes CallGraph| D["CallGraphDotWriter"]
  A -->|visualizes Expression| E["ExpDotWriter"]
  A -->|visualizes Use-Def| F["UseGraphWriter"]
  
  B -->|writes .dot| G["GraphvizOutput"]
  C -->|writes .dot| G
  D -->|writes .dot| G
  E -->|writes .dot| G
  F -->|writes .dot| G

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/boomerang/util/CMakeLists.txt:19-32]()*

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp](src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp)
- [src/boomerang/db/BasicBlock.cpp](src/boomerang/db/BasicBlock.cpp)
- [src/boomerang/db/BasicBlock.h](src/boomerang/db/BasicBlock.h)
- [src/boomerang/db/IRFragment.cpp](src/boomerang/db/IRFragment.cpp)
- [src/boomerang/db/IRFragment.h](src/boomerang/db/IRFragment.h)
- [src/boomerang/db/proc/ProcCFG.cpp](src/boomerang/db/proc/ProcCFG.cpp)
- [src/boomerang/db/proc/ProcCFG.h](src/boomerang/db/proc/ProcCFG.h)
- [src/boomerang/decomp/ProcDecompiler.cpp](src/boomerang/decomp/ProcDecompiler.cpp)
- [src/boomerang/decomp/ProcDecompiler.h](src/boomerang/decomp/ProcDecompiler.h)
- [src/boomerang/passes/early/StatementInitPass.cpp](src/boomerang/passes/early/StatementInitPass.cpp)
- [src/boomerang/ssl/statements/PhiAssign.cpp](src/boomerang/ssl/statements/PhiAssign.cpp)
- [src/boomerang/util/CFGDotWriter.cpp](src/boomerang/util/CFGDotWriter.cpp)
- [tests/regression-tests/regression-tester.py](tests/regression-tests/regression-tester.py)
- [tests/unit-tests/CMakeLists.txt](tests/unit-tests/CMakeLists.txt)
- [tests/unit-tests/boomerang-cli/CMakeLists.txt](tests/unit-tests/boomerang-cli/CMakeLists.txt)
- [tests/unit-tests/boomerang-cli/CommandLineDriverTest.h](tests/unit-tests/boomerang-cli/CommandLineDriverTest.h)
- [tests/unit-tests/boomerang/CMakeLists.txt](tests/unit-tests/boomerang/CMakeLists.txt)
- [tests/unit-tests/boomerang/type/CMakeLists.txt](tests/unit-tests/boomerang/type/CMakeLists.txt)

</details>



The purpose of this page is to provide a high-level overview of the testing and quality assurance strategy used in the Boomerang decompiler. Boomerang employs a multi-layered testing approach, combining QTest-based unit tests for individual modules, automated regression tests over a large suite of sample binaries (`tests/regression-tests/regression-tester.py`), smoke tests for non-deterministic or specialized binaries, and static analysis/formatting checks integrated into the CI workflow.

For detailed information, please refer to the child pages:
- [Unit Test Suite](#9.1)
- [Regression and Recompilation Tests](#9.2)
- [Contributing, Style and Licensing](#9.3)

---

## Overview of the Testing Strategy

Boomerang's testing infrastructure ensures code correctness from fine-grained component logic (such as expression visitors, type lattices, and IR manipulation) to end-to-end binary decompilation output. 

```mermaid
graph TD
    subgraph "QualityAssurance"
        A["UnitTests"] --> B["CMakeBuildSystem"]
        C["RegressionTests"] --> D["regression-tester.py"]
        E["StaticAnalysis"] --> F["ClangFormatAndTidy"]
    end
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `tests/regression-tests/regression-tester.py:1-240`, `tests/unit-tests/boomerang/CMakeLists.txt:1-17`*

---

## 9.1 Unit Test Suite

Unit tests in Boomerang are implemented using the Qt `QTest` framework and are organized per module under the `tests/unit-tests/boomerang/` directory. CMake submodules organize tests for core components, database structures, intermediate representations, types, utilities, and visitors (`tests/unit-tests/boomerang/CMakeLists.txt:11-16`).

Helpers such as `TestUtils` and the custom CMake macro `BOOMERANG_ADD_TEST` streamline the integration of new unit test binaries into the build pipeline.

For deep technical details, see [Unit Test Suite](#9.1).

*Sources: `tests/unit-tests/boomerang/CMakeLists.txt:1-17`*

---

## 9.2 Regression and Recompilation Tests

End-to-end verification of the decompiler pipeline is handled via the regression test harness located at `tests/regression-tests/regression-tester.py`. This script executes Boomerang against various architecture samples (`elf32-ppc`, `OSX`, `ppc`, `x86`, and `windows`) and compares generated outputs against expected files.

```mermaid
graph TD
    subgraph "RegressionPipeline"
        PY["regression-tester.py"] --> BIN["SampleBinaries"]
        BIN --> DEC["ProcDecompiler"]
        DEC --> OUT["OutputsDirectory"]
        OUT --> CMP["ExpectedOutputs"]
    end
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `tests/regression-tests/regression-tester.py:20-240`, `src/boomerang/decomp/ProcDecompiler.cpp:33-75`*

The harness manages three distinct categories of binaries:
1. **Regression Tests**: Binaries with deterministic outputs checked against reference files (`tests/regression-tests/regression-tester.py:21-240`).
2. **Smoke Tests**: Binaries monitored solely for crashes or pipeline failures due to non-deterministic output (`tests/regression-tests/regression-tester.py:242-271`).
3. **Disabled Tests**: Binaries explicitly bypassed due to failure or excessive execution duration (`tests/regression-tests/regression-tester.py:273-277`).

For deep technical details, see [Regression and Recompilation Tests](#9.2).

*Sources: `tests/regression-tests/regression-tester.py:1-288`*

---

## 9.3 Contributing, Style and Licensing

To maintain code quality and uniformity across contributions, Boomerang relies on strict formatting rules, automated formatting and linting scripts (`clang-format` and `clang-tidy`), commit hooks, and Doxygen documentation standards. Every source file must contain the appropriate project license header referencing `LICENSE.TERMS`.

For deep technical details, see [Contributing, Style and Licensing](#9.3).

*Sources: `tests/regression-tests/regression-tester.py:1-8`*

---

# Page: Unit Test Suite

# Unit Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit-tests/CMakeLists.txt](tests/unit-tests/CMakeLists.txt)
- [tests/unit-tests/TestUtils.cpp](tests/unit-tests/TestUtils.cpp)
- [tests/unit-tests/TestUtils.h](tests/unit-tests/TestUtils.h)
- [tests/unit-tests/boomerang-cli/CMakeLists.txt](tests/unit-tests/boomerang-cli/CMakeLists.txt)
- [tests/unit-tests/boomerang-cli/CommandLineDriverTest.h](tests/unit-tests/boomerang-cli/CommandLineDriverTest.h)
- [tests/unit-tests/boomerang/CMakeLists.txt](tests/unit-tests/boomerang/CMakeLists.txt)
- [tests/unit-tests/boomerang/db/BasicBlockTest.cpp](tests/unit-tests/boomerang/db/BasicBlockTest.cpp)
- [tests/unit-tests/boomerang/db/BasicBlockTest.h](tests/unit-tests/boomerang/db/BasicBlockTest.h)
- [tests/unit-tests/boomerang/db/CMakeLists.txt](tests/unit-tests/boomerang/db/CMakeLists.txt)
- [tests/unit-tests/boomerang/db/DataFlowTest.h](tests/unit-tests/boomerang/db/DataFlowTest.h)
- [tests/unit-tests/boomerang/db/IRFragmentTest.cpp](tests/unit-tests/boomerang/db/IRFragmentTest.cpp)
- [tests/unit-tests/boomerang/db/IRFragmentTest.h](tests/unit-tests/boomerang/db/IRFragmentTest.h)
- [tests/unit-tests/boomerang/db/binary/BinaryImageTest.h](tests/unit-tests/boomerang/db/binary/BinaryImageTest.h)
- [tests/unit-tests/boomerang/ssl/statements/BoolAssignTest.cpp](tests/unit-tests/boomerang/ssl/statements/BoolAssignTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/BoolAssignTest.h](tests/unit-tests/boomerang/ssl/statements/BoolAssignTest.h)
- [tests/unit-tests/boomerang/ssl/statements/BranchStatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/BranchStatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/BranchStatementTest.h](tests/unit-tests/boomerang/ssl/statements/BranchStatementTest.h)
- [tests/unit-tests/boomerang/ssl/statements/CaseStatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/CaseStatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/CaseStatementTest.h](tests/unit-tests/boomerang/ssl/statements/CaseStatementTest.h)
- [tests/unit-tests/boomerang/type/CMakeLists.txt](tests/unit-tests/boomerang/type/CMakeLists.txt)
- [tests/unit-tests/boomerang/util/CMakeLists.txt](tests/unit-tests/boomerang/util/CMakeLists.txt)
- [tests/unit-tests/boomerang/util/IntervalSetTest.cpp](tests/unit-tests/boomerang/util/IntervalSetTest.cpp)
- [tests/unit-tests/boomerang/util/IntervalSetTest.h](tests/unit-tests/boomerang/util/IntervalSetTest.h)
- [tests/unit-tests/boomerang/util/StatementSetTest.cpp](tests/unit-tests/boomerang/util/StatementSetTest.cpp)
- [tests/unit-tests/boomerang/util/StatementSetTest.h](tests/unit-tests/boomerang/util/StatementSetTest.h)

</details>



## Purpose and Scope

The Boomerang unit test suite provides isolated verification of core classes, algorithms, database structures, and utility helpers without requiring full binary compilation or end-to-end decompilation runs. Built on top of the **Qt Test (QTest)** framework, the unit tests are structured to mirror the source tree, integrated seamlessly into the CMake build system via custom helper macros, and equipped with dedicated test harness utilities (`TestUtils`) to supply mock projects, environments, and custom type formatters.

---

## 1. Test Suite Layout and Directory Architecture

The test suite resides under the `tests/unit-tests/` directory [tests/unit-tests/CMakeLists.txt](). Its directory layout explicitly mirrors the library structure under `src/boomerang/`:

* `tests/unit-tests/boomerang/core/` — Tests for top-related components and settings.
* `tests/unit-tests/boomerang/db/` — Database tests including `ProgTest`, `UserProcTest`, `BasicBlockTest`, `IRFragmentTest`, and binary image/symbol table tests [tests/unit-tests/boomerang/CMakeLists.txt:11-16]().
* `tests/unit-tests/boomerang/ssl/` — Statement and expression tests (e.g., `BoolAssignTest`, `BranchStatementTest`) [tests/unit-tests/boomerang/CMakeLists.txt:13]().
* `tests/unit-tests/boomerang/type/` — Type lattice, join/meet operations, and type system tests [tests/unit-tests/boomerang/CMakeLists.txt:14]().
* `tests/unit-tests/boomerang/util/` — Core containers and utilities such as `IntervalMapTest`, `LocationSetTest`, and `StatementListTest` [tests/unit-tests/boomerang/CMakeLists.txt:15]().
* `tests/unit-tests/boomerang/visitor/` — AST and IR visitor tests [tests/unit-tests/boomerang/CMakeLists.txt:16]().
* `tests/unit-tests/boomerang-cli/` — Command-line driver tests [tests/unit-tests/CMakeLists.txt:23]().
* `tests/unit-tests/boomerang-plugins/` — Plugin-specific validation tests.

```mermaid
graph TD
    Root["tests/unit-tests/CMakeLists.txt"] --> Core["boomerang/core/CMakeLists.txt"]
    Root --> DB["boomerang/db/CMakeLists.txt"]
    Root --> SSL["boomerang/ssl/CMakeLists.txt"]
    Root --> Type["boomerang/type/CMakeLists.txt"]
    Root --> Util["boomerang/util/CMakeLists.txt"]
    Root --> Visitor["boomerang/visitor/CMakeLists.txt"]
    
    DB --> BBTest["BasicBlockTest.cpp"]
    DB --> IRTest["IRFragmentTest.cpp"]
    Util --> IntTest["IntervalMapTest.cpp"]
    SSL --> BoolTest["BoolAssignTest.cpp"]

    sub5["Test Infrastructure"]
    Root --> TestUtils["TestUtils.h / TestUtils.cpp"]
```
*Sources: [tests/unit-tests/CMakeLists.txt](), [tests/unit-tests/boomerang/CMakeLists.txt](), [tests/unit-tests/boomerang/db/CMakeLists.txt]()*

---

## 2. CMake Integration and `BOOMERANG_ADD_TEST` Macro

Per-module test directories contain a `CMakeLists.txt` file that registers individual test executables using the `BOOMERANG_ADD_TEST` custom CMake macro [tests/unit-tests/boomerang/db/CMakeLists.txt:12-19](). 

The `BOOMERANG_ADD_TEST` macro automatically handles compilation, MOC (Meta-Object Compiler) processing for QTest classes, linking against the `boomerang` core library, thread libraries, and specified plugin dependencies [tests/unit-tests/boomerang/db/CMakeLists.txt:12-62]().

For repetitive utility testing, tests can also be instantiated cleanly within a CMake `foreach` loop [tests/unit-tests/boomerang/util/CMakeLists.txt:30-39]().

```cmake
BOOMERANG_ADD_TEST(
    NAME BasicBlockTest
    SOURCES BasicBlockTest.h BasicBlockTest.cpp
    LIBRARIES
        ${DEBUG_LIB}
        boomerang
        ${CMAKE_THREAD_LIBS_INIT}
)
```

```mermaid
graph TD
    CMake["tests/unit-tests/boomerang/db/CMakeLists.txt"] --> Macro["BOOMERANG_ADD_TEST(...)"]
    Macro --> Executable["BasicBlockTest Executable"]
    Executable --> QTest["QTest Framework"]
    Executable --> LibBoomerang["boomerang Library"]
    Executable --> LibUtils["boomerang-test-utils"]

    sub6["CMake Build Flow"]
```
*Sources: [tests/unit-tests/boomerang/db/CMakeLists.txt:12-19](), [tests/unit-tests/boomerang/util/CMakeLists.txt:30-39]()*

---

## 3. Test Utilities and Base Classes (`TestUtils`)

The `boomerang-test-utils` static library [tests/unit-tests/CMakeLists.txt:19]() provides base classes and helper functions that simplify test case setup, environment initialization, and failure reporting.

### Key Base Classes

* **`TestProject`**: Inherits from `Project` [tests/unit-tests/TestUtils.h:24-28]() and automatically configures data and plugin paths relative to the test base directory (`BOOMERANG_TEST_BASE`) [tests/unit-tests/TestUtils.cpp:19-23]().
* **`BoomerangTest`**: Inherits from `QObject` [tests/unit-tests/TestUtils.h:31-38](). Implements `initTestCase()` to initialize global logging (`Log::getOrCreateLog()`) and register meta-types like `SharedTypeWrapper` and `SharedExpWrapper` for QTest reporting [tests/unit-tests/TestUtils.cpp:26-32]().
* **`BoomerangTestWithProject`**: Extends `BoomerangTest` to embed a `TestProject` instance (`m_project`) [tests/unit-tests/TestUtils.h:41-45]().
* **`BoomerangTestWithPlugins`**: Extends `BoomerangTestWithProject` and automatically loads all available plugins during test case initialization via `m_project.loadPlugins()` [tests/unit-tests/TestUtils.h:48-58]().

### Custom QTest String Converters

To allow QTest macros (like `QCOMPARE`) to output readable representations of Boomerang's complex AST, type, and statement classes, `TestUtils.cpp` supplies custom `toString` overloads [tests/unit-tests/TestUtils.cpp:59-130]().

| Function Signature | Target Class / Type | Purpose in QTest |
| :--- | :--- | :--- |
| `char *toString(const SharedConstExp& exp)` | `Exp` (Expressions) | Formats expressions for assertions [tests/unit-tests/TestUtils.cpp:59-62]() |
| `char *toString(const SharedConstStmt &stmt)` | `Statement` | Formats statements for assertions [tests/unit-tests/TestUtils.cpp:65-68]() |
| `char *toString(const Type& ty)` | `Type` | Formats type objects [tests/unit-tests/TestUtils.cpp:77-80]() |
| `char *toString(const LocationSet& locSet)` | `LocationSet` | Prints expression sets [tests/unit-tests/TestUtils.cpp:83-90]() |
| `char *toString(BBType type)` | `BBType` | Maps basic block enum to string [tests/unit-tests/TestUtils.cpp:109-124]() |
| `char *toString(Address addr)` | `Address` | Formats memory addresses [tests/unit-tests/TestUtils.cpp:127-130]() |

### Helper Functions

* `getFullSamplePath(const QString& relpath)`: Resolves paths within `data/samples/` [tests/unit-tests/TestUtils.cpp:40-43]().
* `compareLongStrings(const QString& actual, const QString& expected)`: Line-by-line string comparison for generated IR or code [tests/unit-tests/TestUtils.cpp:46-56]().
* `createInsns(Address baseAddr, std::size_t count)`: Generates mock machine instruction vectors [tests/unit-tests/TestUtils.cpp:133-143]().
* `createRTLs(Address baseAddr, std::size_t numRTLs, std::size_t numStmtsPerRTL)`: Generates mock RTL containers [tests/unit-tests/TestUtils.cpp:146-162]().
* `SAMPLE(path)`: Macro shortcut utilizing `m_project` settings to fetch sample binary paths [tests/unit-tests/TestUtils.h:115]().

```mermaid
graph TD
    BoomerangTest --> BoomerangTestWithProject
    BoomerangTestWithProject --> BoomerangTestWithPlugins
    BoomerangTestWithProject --> TestProject
    
    TestProject --> Project["Project Base Class"]
    
    QTestFramework["QTest Framework"] --> ToString["toString Overloads"]
    ToString --> Exp["SharedConstExp"]
    ToString --> Stmt["SharedConstStmt"]
    ToString --> Addr["Address"]
    ToString --> BBType["BBType Enum"]

    sub7["Test Utilities Architecture"]
```
*Sources: [tests/unit-tests/TestUtils.h:24-58](), [tests/unit-tests/TestUtils.cpp:26-130]()*

---

## 4. Anatomy of a Unit Test

A typical unit test file consists of a header declaring a test class derived from `BoomerangTest` (or one of its project/plugin-enabled variants) with private slots corresponding to individual test cases [tests/unit-tests/boomerang/db/BasicBlockTest.h:19-29](). 

The implementation file defines the test logic using standard QTest macros such as `QCOMPARE`, `QVERIFY`, and `QFETCH` [tests/unit-tests/boomerang/db/BasicBlockTest.cpp:15-76](), and concludes with the `QTEST_GUILESS_MAIN` macro to generate the executable entry point [tests/unit-tests/boomerang/db/BasicBlockTest.cpp:79]().

### Example: `BasicBlockTest`

The following snippet demonstrates testing `BasicBlock` types and address bounds:

```cpp
void BasicBlockTest::testType()
{
    {
        BasicBlock bb(Address(0x1000));
        QCOMPARE(bb.getType(), BBType::Invalid);
        QVERIFY(bb.isType(BBType::Invalid));

        bb.setType(BBType::Oneway);
        QVERIFY(bb.isType(BBType::Oneway));
    }
}
```
*Sources: [tests/unit-tests/boomerang/db/BasicBlockTest.cpp:15-32]()*

### Example: `BoolAssignTest`

Statement tests verify cloning, search-and-replace, definition analysis, and expression printing:

```cpp
void BoolAssignTest::testClone()
{
    std::shared_ptr<BoolAssign> bas(new BoolAssign(Location::regOf(REG_X86_EAX), BranchType::JE, Location::regOf(REG_X86_ECX)));
    SharedStmt clone = bas->clone();

    QVERIFY(&(*clone) != &(*bas));
    QVERIFY(clone->isBool());
    QVERIFY(clone->getID() != (uint32)-1);
    QVERIFY(clone->getID() != bas->getID());
}
```
*Sources: [tests/unit-tests/boomerang/ssl/statements/BoolAssignTest.cpp:41-55]()*

```mermaid
sequenceDiagram
    participant Runner as QTest Main Runner
    participant TestClass as BasicBlockTest
    participant Target as BasicBlock Class

    Runner->>TestClass: initTestCase()
    Runner->>TestClass: testType()
    TestClass->>Target: BasicBlock bb(Address(0x1000))
    Target-->>TestClass: bb created (BBType::Invalid)
    TestClass->>Target: bb.setType(BBType::Oneway)
    TestClass->>Runner: QCOMPARE / QVERIFY assertions pass
    Runner->>TestClass: cleanupTestCase()
```
*Sources: [tests/unit-tests/boomerang/db/BasicBlockTest.cpp:15-79](), [tests/unit-tests/TestUtils.cpp:26-37]()*

---

# Page: Regression and Recompilation Tests

# Regression and Recompilation Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/samples/x86/fbranch](data/samples/x86/fbranch)
- [src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp](src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp)
- [src/boomerang/db/BasicBlock.cpp](src/boomerang/db/BasicBlock.cpp)
- [src/boomerang/db/BasicBlock.h](src/boomerang/db/BasicBlock.h)
- [src/boomerang/db/IRFragment.cpp](src/boomerang/db/IRFragment.cpp)
- [src/boomerang/db/IRFragment.h](src/boomerang/db/IRFragment.h)
- [src/boomerang/db/proc/ProcCFG.cpp](src/boomerang/db/proc/ProcCFG.cpp)
- [src/boomerang/db/proc/ProcCFG.h](src/boomerang/db/proc/ProcCFG.h)
- [src/boomerang/decomp/ProcDecompiler.cpp](src/boomerang/decomp/ProcDecompiler.cpp)
- [src/boomerang/decomp/ProcDecompiler.h](src/boomerang/decomp/ProcDecompiler.h)
- [src/boomerang/passes/early/StatementInitPass.cpp](src/boomerang/passes/early/StatementInitPass.cpp)
- [src/boomerang/ssl/statements/PhiAssign.cpp](src/boomerang/ssl/statements/PhiAssign.cpp)
- [src/boomerang/util/CFGDotWriter.cpp](src/boomerang/util/CFGDotWriter.cpp)
- [tests/recompilation-tests/fbranch.c](tests/recompilation-tests/fbranch.c)
- [tests/regression-tests/CMakeLists.txt](tests/regression-tests/CMakeLists.txt)
- [tests/regression-tests/expected-outputs/OSX/banner/banner/banner.c](tests/regression-tests/expected-outputs/OSX/banner/banner/banner.c)
- [tests/regression-tests/expected-outputs/OSX/condcodexform/condcodexform/condcodexform.c](tests/regression-tests/expected-outputs/OSX/condcodexform/condcodexform/condcodexform.c)
- [tests/regression-tests/expected-outputs/OSX/funcptr/funcptr/funcptr.c](tests/regression-tests/expected-outputs/OSX/funcptr/funcptr/funcptr.c)
- [tests/regression-tests/expected-outputs/OSX/minmax2/minmax2/minmax2.c](tests/regression-tests/expected-outputs/OSX/minmax2/minmax2/minmax2.c)
- [tests/regression-tests/expected-outputs/OSX/o4/fbranch/fbranch/fbranch.c](tests/regression-tests/expected-outputs/OSX/o4/fbranch/fbranch/fbranch.c)
- [tests/regression-tests/expected-outputs/OSX/o4/funcptr/funcptr/funcptr.c](tests/regression-tests/expected-outputs/OSX/o4/funcptr/funcptr/funcptr.c)
- [tests/regression-tests/expected-outputs/OSX/o4/manyparams/manyparams/manyparams.c](tests/regression-tests/expected-outputs/OSX/o4/manyparams/manyparams/manyparams.c)
- [tests/regression-tests/expected-outputs/OSX/paramchain/paramchain/paramchain.c](tests/regression-tests/expected-outputs/OSX/paramchain/paramchain/paramchain.c)
- [tests/regression-tests/expected-outputs/OSX/phi2/phi2/phi2.c](tests/regression-tests/expected-outputs/OSX/phi2/phi2/phi2.c)
- [tests/regression-tests/expected-outputs/OSX/sumarray/sumarray/sumarray.c](tests/regression-tests/expected-outputs/OSX/sumarray/sumarray/sumarray.c)
- [tests/regression-tests/expected-outputs/OSX/twoproc/twoproc/twoproc.c](tests/regression-tests/expected-outputs/OSX/twoproc/twoproc/twoproc.c)
- [tests/regression-tests/expected-outputs/OSX/twoproc2/twoproc2/twoproc2.c](tests/regression-tests/expected-outputs/OSX/twoproc2/twoproc2/twoproc2.c)
- [tests/regression-tests/expected-outputs/ppc/banner/banner/banner.c](tests/regression-tests/expected-outputs/ppc/banner/banner/banner.c)
- [tests/regression-tests/expected-outputs/ppc/condcodexform/condcodexform/condcodexform.c](tests/regression-tests/expected-outputs/ppc/condcodexform/condcodexform/condcodexform.c)
- [tests/regression-tests/expected-outputs/ppc/daysofxmas/daysofxmas/daysofxmas.c](tests/regression-tests/expected-outputs/ppc/daysofxmas/daysofxmas/daysofxmas.c)
- [tests/regression-tests/expected-outputs/ppc/fib/fib/fib.c](tests/regression-tests/expected-outputs/ppc/fib/fib/fib.c)
- [tests/regression-tests/expected-outputs/ppc/fibo/fibo/fibo.c](tests/regression-tests/expected-outputs/ppc/fibo/fibo/fibo.c)
- [tests/regression-tests/expected-outputs/ppc/fibo_iter/fibo_iter/fibo_iter.c](tests/regression-tests/expected-outputs/ppc/fibo_iter/fibo_iter/fibo_iter.c)
- [tests/regression-tests/expected-outputs/ppc/frontier/frontier/frontier.c](tests/regression-tests/expected-outputs/ppc/frontier/frontier/frontier.c)
- [tests/regression-tests/expected-outputs/ppc/funcptr/funcptr/funcptr.c](tests/regression-tests/expected-outputs/ppc/funcptr/funcptr/funcptr.c)
- [tests/regression-tests/expected-outputs/ppc/global3/global3/global3.c](tests/regression-tests/expected-outputs/ppc/global3/global3/global3.c)
- [tests/regression-tests/expected-outputs/ppc/o4/fbranch/fbranch/fbranch.c](tests/regression-tests/expected-outputs/ppc/o4/fbranch/fbranch/fbranch.c)
- [tests/regression-tests/expected-outputs/ppc/o4/fib/fib/fib.c](tests/regression-tests/expected-outputs/ppc/o4/fib/fib/fib.c)
- [tests/regression-tests/expected-outputs/ppc/o4/fromssa2/fromssa2/fromssa2.c](tests/regression-tests/expected-outputs/ppc/o4/fromssa2/fromssa2/fromssa2.c)
- [tests/regression-tests/expected-outputs/ppc/o4/phi/phi/phi.c](tests/regression-tests/expected-outputs/ppc/o4/phi/phi/phi.c)
- [tests/regression-tests/expected-outputs/ppc/o4/phi2/phi2/phi2.c](tests/regression-tests/expected-outputs/ppc/o4/phi2/phi2/phi2.c)
- [tests/regression-tests/expected-outputs/ppc/phi/phi/phi.c](tests/regression-tests/expected-outputs/ppc/phi/phi/phi.c)
- [tests/regression-tests/expected-outputs/ppc/phi2/phi2/phi2.c](tests/regression-tests/expected-outputs/ppc/phi2/phi2/phi2.c)
- [tests/regression-tests/expected-outputs/ppc/set/set/set.c](tests/regression-tests/expected-outputs/ppc/set/set/set.c)
- [tests/regression-tests/expected-outputs/ppc/sumarray/sumarray/sumarray.c](tests/regression-tests/expected-outputs/ppc/sumarray/sumarray/sumarray.c)
- [tests/regression-tests/expected-outputs/x86/branch-linux/branch-linux/branch-linux.c](tests/regression-tests/expected-outputs/x86/branch-linux/branch-linux/branch-linux.c)
- [tests/regression-tests/expected-outputs/x86/branch/branch/branch.c](tests/regression-tests/expected-outputs/x86/branch/branch/branch.c)
- [tests/regression-tests/expected-outputs/x86/bswap/bswap/bswap.c](tests/regression-tests/expected-outputs/x86/bswap/bswap/bswap.c)
- [tests/regression-tests/expected-outputs/x86/callchain/callchain/callchain.c](tests/regression-tests/expected-outputs/x86/callchain/callchain/callchain.c)
- [tests/regression-tests/expected-outputs/x86/chararray/chararray/chararray.c](tests/regression-tests/expected-outputs/x86/chararray/chararray/chararray.c)
- [tests/regression-tests/expected-outputs/x86/encrypt/encrypt/encrypt.c](tests/regression-tests/expected-outputs/x86/encrypt/encrypt/encrypt.c)
- [tests/regression-tests/expected-outputs/x86/fbranch/fbranch/fbranch.c](tests/regression-tests/expected-outputs/x86/fbranch/fbranch/fbranch.c)
- [tests/regression-tests/expected-outputs/x86/fbranch2/fbranch2/fbranch2.c](tests/regression-tests/expected-outputs/x86/fbranch2/fbranch2/fbranch2.c)
- [tests/regression-tests/expected-outputs/x86/fbranch_sahf/fbranch_sahf/fbranch_sahf.c](tests/regression-tests/expected-outputs/x86/fbranch_sahf/fbranch_sahf/fbranch_sahf.c)
- [tests/regression-tests/expected-outputs/x86/fib/fib/fib.c](tests/regression-tests/expected-outputs/x86/fib/fib/fib.c)
- [tests/regression-tests/expected-outputs/x86/fibo_iter/fibo_iter/fibo_iter.c](tests/regression-tests/expected-outputs/x86/fibo_iter/fibo_iter/fibo_iter.c)
- [tests/regression-tests/expected-outputs/x86/funcptr/funcptr/funcptr.c](tests/regression-tests/expected-outputs/x86/funcptr/funcptr/funcptr.c)
- [tests/regression-tests/expected-outputs/x86/minmax2/minmax2/minmax2.c](tests/regression-tests/expected-outputs/x86/minmax2/minmax2/minmax2.c)
- [tests/regression-tests/expected-outputs/x86/nestedswitch/nestedswitch/nestedswitch.c](tests/regression-tests/expected-outputs/x86/nestedswitch/nestedswitch/nestedswitch.c)
- [tests/regression-tests/regression-tester.py](tests/regression-tests/regression-tester.py)

</details>



The regression and recompilation testing infrastructure in Boomerang validates the correctness, stability, and completeness of the decompilation pipeline [tests/regression-tests/regression-tester.py:1-19](). By running compiled sample binaries through the decompiler CLI (`boomerang-cli`) and comparing the generated C source code and intermediate outputs against known-good expected outputs, the test suite catches regressions across multiple target architectures (such as x86, PowerPC, OSX, DOS, and Windows) [tests/regression-tests/regression-tester.py:21-240]().

---

## 1. The Regression Test Harness (`regression-tester.py`)

The regression harness is implemented as a standalone Python 3 script (`tests/regression-tests/regression-tester.py`) [tests/regression-tests/regression-tester.py:1](). It orchestrates the end-to-end execution of `boomerang-cli` against a curated collection of test binaries and performs automated directory comparisons.

### Test Harness Execution Flow

```mermaid
graph TD
    A["MainScript"] --> B["clean_old_outputs"]
    B --> C["IterateRegressionTests"]
    C --> D["ExecuteBoomerangCLI"]
    D --> E["GenerateOutputsDirectory"]
    E --> F["CompareWithExpectedOutputs"]
    F --> G["ReportDifferencesOrSuccess"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
Sources: [tests/regression-tests/regression-tester.py:1-286]()

The harness performs the following steps during an execution cycle:
1. **Output Cleanup**: Removes and recreates the local `outputs/` directory using `clean_old_outputs()` [tests/regression-tests/regression-tester.py:281-286]().
2. **Binary Invocation**: Spawns `boomerang-cli` for each test entry defined in `regression_tests` [tests/regression-tests/regression-tester.py:21-240]().
3. **Smoke Verification**: Executes binaries in `smoke_tests` to check strictly for crashes or fatal execution failures without enforcing content diffs [tests/regression-tests/regression-tester.py:243-271]().
4. **Result Diffing**: Utilizes file and directory comparison tools (`filecmp.dircmp`, `difflib`) to compare generated files in `outputs/` against expected counterparts located in `tests/regression-tests/expected-outputs/`.

Sources: [tests/regression-tests/regression-tester.py:10-18](), [tests/regression-tests/regression-tester.py:281-286]()

---

## 2. Test Categories and Binaries

The regression-tester categorizes test samples into three distinct lists based on their determinism and stability:

| Test List Variable | Purpose | Sample Count / Examples |
| :--- | :--- | :--- |
| `regression_tests` | Fully deterministic tests compared against canonical output files. | ~140 items (`elf32-ppc/fibo`, `ppc/banner`, `x86/fib`, `windows/typetest.exe`) [tests/regression-tests/regression-tester.py:21-240]() |
| `smoke_tests` | Binaries with non-deterministic output or platform-specific variance; checked only for lack of crashes/errors. | ~20 items (`dos/BENCHFN.EXE`, `OSX/o4/fbranch`, `windows/hello_release.exe`) [tests/regression-tests/regression-tester.py:243-271]() |
| `disabled_tests` | Explicitly excluded tests due to known decompilation failures or excessive execution time. | 2 items (`elf/hello-clang4-static`, `windows/hello.exe`) [tests/regression-tests/regression-tester.py:273-278]() |

### Test Classification Architecture

```mermaid
graph TD
    subgraph TestCategorization ["Test Categorization (regression-tester.py)"]
        RT[regression_tests] -->|Compare Output Files| RC[Full Diff Verification]
        ST[smoke_tests] -->|Check Exit Status| SC[Crash & Failure Check Only]
        DT[disabled_tests] -->|Skip Execution| DC[Excluded from CI Run]
    end

    style RT fill:none,stroke:#000,stroke-width:2px
    style ST fill:none,stroke:#000,stroke-width:2px
    style DT fill:none,stroke:#000,stroke-width:2px
    style RC fill:none,stroke:#000,stroke-width:2px
    style SC fill:none,stroke:#000,stroke-width:2px
    style DC fill:none,stroke:#000,stroke-width:2px
```
Sources: [tests/regression-tests/regression-tester.py:21-278]()

Sources: [tests/regression-tests/regression-tester.py:21-278]()

---

## 3. Expected Outputs Structure per Architecture

Expected outputs are mirrored under `tests/regression-tests/expected-outputs/` following the directory structure of the input samples. Each architecture and optimization level maintains its own expected directory tree containing generated C source files (`.c`), symbol tables, and CFG export representations.

For example, a test execution for `ppc/fibo` loads `data/samples/ppc/fibo` and generates outputs compared against:
`tests/regression-tests/expected-outputs/ppc/fibo/fibo/fibo.c` [tests/regression-tests/regression-tester.py:104]()

Similarly, OSX, x86, and DOS binaries maintain parallel directory trees:
- `tests/regression-tests/expected-outputs/OSX/banner/banner/banner.c`
- `tests/regression-tests/expected-outputs/x86/fib/fib/fib.c`
- `tests/regression-tests/expected-outputs/ppc/o4/fib/fib/fib.c`

Sources: [tests/regression-tests/regression-tester.py:21-240]()

---

## 4. Recompilation Tests

Recompilation tests (`tests/recompilation-tests/`) extend regression verification by feeding the C code generated by Boomerang back into a native host compiler (such as GCC or Clang). 

### Recompilation Pipeline

```mermaid
graph LR
    Bin["Binary Sample"] -->|"boomerang-cli"| Gen["Generated C Source (.c)"]
    Gen -->|"Native Compiler (gcc/clang)"| Exec["Recompiled Binary"]
    Exec -->|"Execution & Verification"| TestResult["Runtime Correctness"]

    style Bin fill:none,stroke:#000,stroke-width:2px
    style Gen fill:none,stroke:#000,stroke-width:2px
    style Exec fill:none,stroke:#000,stroke-width:2px
    style TestResult fill:none,stroke:#000,stroke-width:2px
```
Sources: [tests/recompilation-tests/fbranch.c]()

Recompilation tests verify that:
1. The decompiler emits syntactically valid C code that compiles without errors.
2. The semantic behavior of the decompiled procedures preserves execution semantics (verified where test harness runners execute the recompiled binaries against test assertions).

Sources: [tests/recompilation-tests/fbranch.c]()

---

## 5. CMake Integration and Build Rules

Regression tests are integrated into the CMake build system via the `BOOMERANG_BUILD_REGRESSION_TESTS` option [tests/regression-tests/CMakeLists.txt:9]() and executed using the `check` target [tests/regression-tests/CMakeLists.txt:18-22]().

The build configuration copies the regression script to the binary output directory and registers a custom command:
- **Dependency**: Requires `boomerang-cli` target and Python 3 interpreter [tests/regression-tests/CMakeLists.txt:10, 19, 21]()
- **Command**: Executes `python3 -u ./regression-tester.py $<TARGET_FILE:boomerang-cli>` within the binary build directory [tests/regression-tests/CMakeLists.txt:19]()

Sources: [tests/regression-tests/CMakeLists.txt:9-23]()

---

# Page: Contributing, Style and Licensing

# Contributing, Style and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitignore](.gitignore)
- [Contributing.md](Contributing.md)
- [LICENSE.TERMS](LICENSE.TERMS)
- [Readme.md](Readme.md)
- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [docs/mainpage.dox](docs/mainpage.dox)
- [scripts/apply-clang-format.sh](scripts/apply-clang-format.sh)
- [scripts/check-commit.sh](scripts/check-commit.sh)
- [scripts/clang-tidy.sh](scripts/clang-tidy.sh)
- [src/boomerang-plugins/symbol/c/parser/CMakeLists.txt](src/boomerang-plugins/symbol/c/parser/CMakeLists.txt)
- [src/boomerang/frontend/TargetQueue.cpp](src/boomerang/frontend/TargetQueue.cpp)
- [src/boomerang/frontend/TargetQueue.h](src/boomerang/frontend/TargetQueue.h)
- [src/boomerang/ssl/parser/CMakeLists.txt](src/boomerang/ssl/parser/CMakeLists.txt)
- [src/boomerang/ssl/parser/InsNameElem.cpp](src/boomerang/ssl/parser/InsNameElem.cpp)
- [src/boomerang/ssl/parser/InsNameElem.h](src/boomerang/ssl/parser/InsNameElem.h)
- [src/boomerang/ssl/parser/SSL2ParserDriver.cpp](src/boomerang/ssl/parser/SSL2ParserDriver.cpp)

</details>



## Purpose and Scope
This page details the contributor workflows, code style enforcement tools (`clang-format` and `clang-tidy`), automated checks, documentation generation via Doxygen, and project licensing terms for the Boomerang decompiler. It serves as a comprehensive guide for developers wishing to contribute clean, compliant, and well-documented code to the codebase.

Sources: `[Readme.md:112-118](), [LICENSE.TERMS:1-37]()`

---

## 1. Contributing Workflow and Git Conventions

Boomerang adheres to the **gitflow workflow model**. Bug fixes, minor enhancements, and new features must follow a structured branching and pull request process:

- **Branching Strategy**: Developers must branch off from the `develop` branch using `git checkout -b` for bug fixes or small enhancements `[Readme.md:112-115]()`.
- **Large Features**: For major architectural additions, developers must open an issue on the issue tracker before writing code to discuss the implementation strategy `[Readme.md:116-116]()`.
- **Pull Requests**: Changes are submitted as pull requests targeting the `develop` branch `[Readme.md:114-115]().`

```mermaid
graph TD
    Issue["IssueTracker"] -->|DiscussFeature| DevBranch["developBranch"]
    DevBranch -->|CheckoutFeature| FeatBranch["FeatureBranch"]
    FeatBranch -->|CommitChanges| CIBuild["CIWorkflow"]
    CIBuild -->|SubmitPR| DevBranch
```
Sources: `[Readme.md:112-118]()`

---

## 2. Code Style and Formatting (`clang-format` and `clang-tidy`)

To maintain a consistent codebase style, Boomerang provides strict configuration files and automated helper scripts.

### Code Formatting Rules (`.clang-format`)
The codebase configuration is defined in the `.clang-format` file at the repository root `[.clang-format:1-114]()`. It is based on the WebKit style with specific C++11/C++17 customizations:
- **Standard**: C++11/C++17 rules with a column limit of `100` characters `[.clang-format:3-9]()`.
- **Indentation**: 4 spaces, no tabs (`UseTab: Never`) `[.clang-format:5-7]().`
- **Brace Wrapping**: Custom brace placement is enforced, requiring newlines after classes, functions, namespaces, enums, structs, and unions (`AfterClass: true`, `AfterFunction: true`, `AfterNamespace: true`) `[.clang-format:38-46]()`.
- **Include Grouping**: Includes are strictly categorized and sorted using `IncludeBlocks: Regroup`, prioritizing local headers starting with `"boomerang/` over standard library or Qt headers `[.clang-format:63-75]()`.

### Automated Scripts
Developers can format code and run static analysis using utility scripts located in the `scripts/` directory:
- **`scripts/apply-clang-format.sh`**: Cleans the `src` directory, runs `run-clang-format.py`, applies the patch, amends the commit, and invokes commit checks `[scripts/apply-clang-format.sh:1-6]()`.
- **`scripts/clang-tidy.sh`**: Scans all C++ source and header files under `src/` (excluding machine scanners, parsers, and Mach-O objective-C wrappers) against the compile database (`build/compile_commands.json`) using `clang-tidy` `[scripts/clang-tidy.sh:1-8]()`.

```mermaid
graph TD
    SourceFiles["src/*.cpp / src/*.h"] -->|Input| TidyScript["scripts/clang-tidy.sh"]
    CompileJSON["build/compile_commands.json"] -->|Config| TidyScript
    TidyScript -->|Execute| ClangTidy["clang-tidy"]
    SourceFiles -->|FormatInput| FormatScript["scripts/apply-clang-format.sh"]
    FormatConf[".clang-format"] -->|StyleRules| FormatScript
    FormatScript -->|Apply| GitCommit["git commit -a --amend"]
```
Sources: `[.clang-format:1-114](), [scripts/clang-tidy.sh:1-8](), [scripts/apply-clang-format.sh:1-6]()`

---

## 3. Documentation Generation (Doxygen)

Boomerang utilizes **Doxygen** to extract API documentation from source annotations. The build system integrates Doxygen generation via CMake configuration `[docs/CMakeLists.txt:10-29]()`.

- **Configuration Template**: `docs/Doxyfile.in` controls Doxygen parameters such as project name, input directories (`src/` and `docs/`), recursive parsing settings, and source browsing options `[docs/Doxyfile.in:1-127]()`.
- **Exclusions**: Machine-specific generated sources (`*/machine/*`), unit testing routines (`*/unit_testing/*`), and legacy code (`*/attic/*`) are excluded from Doxygen output `[docs/Doxyfile.in:130-132]()`.
- **Build Target**: When Doxygen is found, CMake configures the `docs` custom target, which executes `${DOXYGEN_EXECUTABLE} Doxyfile` within the binary output directory `[docs/CMakeLists.txt:12-27]()`.

```mermaid
graph TD
    DoxyIn["docs/Doxyfile.in"] -->|Configure| CMakeTarget["docs/CMakeLists.txt"]
    CMakeTarget -->|AddCustomTarget| DoxTarget["docsTarget"]
    DoxTarget -->|RunDoxygen| DoxygenBin["doxygen Doxyfile"]
    SrcFiles["src/"] -->|ParseComments| DoxygenBin
    DoxygenBin -->|GenerateHTML| HtmlOutput["docs/html/"]
```
Sources: `[docs/Doxyfile.in:1-193](), [docs/CMakeLists.txt:10-29]()`

---

## 4. Licensing and Legal Terms

Boomerang is an open-source decompiler distributed under a permissive BSD-style license `[Readme.md:3](), [LICENSE.TERMS:1-37]()`. 

- **Copyright Holders**: Copyright is held by The University of Queensland, Shane Sendall, David Ung, Sun Microsystems Inc., Mike Van Emmerik, Trent Waddington, and the modern Boomerang developers (`[LICENSE.TERMS:1-7]()`).
- **Redistribution Conditions**: 
  1. Redistributions of source code must retain the copyright notice, the list of conditions, and the disclaimer `[LICENSE.TERMS:10-14]()`.
  2. Redistributions in binary form must reproduce the copyright notice and documentation details `[LICENSE.TERMS:10-18]()`.
  3. Neither the names of the copyright holders nor contributors may be used to endorse or promote derived products without explicit written permission `[LICENSE.TERMS:20-23]()`.
- **Disclaimer**: Software is provided "as is", without warranty of any kind, express or implied, including merchantability and fitness for a particular purpose `[LICENSE.TERMS:25-37]()`.

Sources: `[Readme.md:1-3](), [LICENSE.TERMS:1-37]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [data/ssl/ppc.ssl](data/ssl/ppc.ssl)
- [data/ssl/st20.ssl](data/ssl/st20.ssl)
- [data/ssl/x86.ssl](data/ssl/x86.ssl)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.cpp](src/boomerang-plugins/decoder/st20/ST20Decoder.cpp)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.h](src/boomerang-plugins/decoder/st20/ST20Decoder.h)
- [src/boomerang/db/DataFlow.cpp](src/boomerang/db/DataFlow.cpp)
- [src/boomerang/db/DataFlow.h](src/boomerang/db/DataFlow.h)
- [src/boomerang/db/proc/UserProc.cpp](src/boomerang/db/proc/UserProc.cpp)
- [src/boomerang/db/proc/UserProc.h](src/boomerang/db/proc/UserProc.h)
- [src/boomerang/decomp/CFGCompressor.cpp](src/boomerang/decomp/CFGCompressor.cpp)
- [src/boomerang/decomp/CFGCompressor.h](src/boomerang/decomp/CFGCompressor.h)
- [src/boomerang/frontend/DefaultFrontEnd.cpp](src/boomerang/frontend/DefaultFrontEnd.cpp)
- [src/boomerang/frontend/DefaultFrontEnd.h](src/boomerang/frontend/DefaultFrontEnd.h)
- [src/boomerang/passes/CMakeLists.txt](src/boomerang/passes/CMakeLists.txt)
- [src/boomerang/passes/Pass.h](src/boomerang/passes/Pass.h)
- [src/boomerang/passes/PassManager.cpp](src/boomerang/passes/PassManager.cpp)
- [src/boomerang/passes/PassManager.h](src/boomerang/passes/PassManager.h)
- [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp](src/boomerang/passes/dataflow/BlockVarRenamePass.cpp)
- [src/boomerang/passes/dataflow/BlockVarRenamePass.h](src/boomerang/passes/dataflow/BlockVarRenamePass.h)
- [src/boomerang/passes/early/FragSimplifyPass.cpp](src/boomerang/passes/early/FragSimplifyPass.cpp)
- [src/boomerang/passes/early/FragSimplifyPass.h](src/boomerang/passes/early/FragSimplifyPass.h)
- [src/boomerang/passes/early/StatementPropagationPass.cpp](src/boomerang/passes/early/StatementPropagationPass.cpp)
- [src/boomerang/passes/early/StatementPropagationPass.h](src/boomerang/passes/early/StatementPropagationPass.h)
- [src/boomerang/ssl/RTLInstDict.cpp](src/boomerang/ssl/RTLInstDict.cpp)
- [src/boomerang/ssl/RTLInstDict.h](src/boomerang/ssl/RTLInstDict.h)
- [src/boomerang/ssl/exp/Exp.cpp](src/boomerang/ssl/exp/Exp.cpp)
- [src/boomerang/ssl/exp/Exp.h](src/boomerang/ssl/exp/Exp.h)
- [src/boomerang/ssl/exp/Operator.cpp](src/boomerang/ssl/exp/Operator.cpp)
- [src/boomerang/ssl/exp/Operator.h](src/boomerang/ssl/exp/Operator.h)
- [src/boomerang/ssl/parser/SSL2Parser.y](src/boomerang/ssl/parser/SSL2Parser.y)
- [src/boomerang/ssl/parser/SSL2Scanner.l](src/boomerang/ssl/parser/SSL2Scanner.l)
- [src/boomerang/ssl/statements/ReturnStatement.cpp](src/boomerang/ssl/statements/ReturnStatement.cpp)
- [src/boomerang/ssl/statements/ReturnStatement.h](src/boomerang/ssl/statements/ReturnStatement.h)
- [src/boomerang/ssl/statements/Statement.cpp](src/boomerang/ssl/statements/Statement.cpp)
- [src/boomerang/ssl/statements/Statement.h](src/boomerang/ssl/statements/Statement.h)
- [src/boomerang/util/ExpPrinter.cpp](src/boomerang/util/ExpPrinter.cpp)
- [src/boomerang/util/ExpPrinter.h](src/boomerang/util/ExpPrinter.h)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h)
- [tests/unit-tests/boomerang/db/DataFlowTest.cpp](tests/unit-tests/boomerang/db/DataFlowTest.cpp)
- [tests/unit-tests/boomerang/db/proc/ProcCFGTest.cpp](tests/unit-tests/boomerang/db/proc/ProcCFGTest.cpp)
- [tests/unit-tests/boomerang/db/proc/ProcCFGTest.h](tests/unit-tests/boomerang/db/proc/ProcCFGTest.h)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.cpp](tests/unit-tests/boomerang/db/proc/UserProcTest.cpp)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.h](tests/unit-tests/boomerang/db/proc/UserProcTest.h)
- [tests/unit-tests/boomerang/ssl/exp/ExpTest.cpp](tests/unit-tests/boomerang/ssl/exp/ExpTest.cpp)
- [tests/unit-tests/boomerang/ssl/exp/ExpTest.h](tests/unit-tests/boomerang/ssl/exp/ExpTest.h)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.h](tests/unit-tests/boomerang/ssl/statements/StatementTest.h)

</details>



## Purpose and Scope

This wiki page defines Boomerang-specific terms, abbreviations, data structures, and algorithmic concepts. Each entry includes technical explanations, implementation details, and code pointers into the codebase to facilitate navigation and development.

---

## 1. Core Representation and Data Structures

### SSL (Semantic Specification Language)
A domain-specific language used to describe the machine instruction semantics and register architectures for target processors (e.g., x86, PowerPC, ST20). SSL specifications define register models, flag adjustment routines, and instruction transfer templates.
* Files: `data/ssl/x86.ssl:1-127` [data/ssl/x86.ssl:1-127](), `src/boomerang/ssl/parser/SSL2Parser.y:1-50` [src/boomerang/ssl/parser/SSL2Parser.y:1-50]()

### RTL (Register Transfer List)
A container class holding a sequence of low-level `Statement` objects that collectively implement the semantics of a single machine instruction or IR operation. An `RTL` belongs to an `IRFragment`.
* Class Definition: `src/boomerang/ssl/RTL.h:1-50` [src/boomerang/ssl/RTL.h:1-50]()

### UserProc
The primary class representing a user-defined, decompileable procedure within the program database (`Prog`). It inherits from `Function` and manages the procedure CFG (`ProcCFG`), dataflow information (`DataFlow`), local variables, parameters, and decompilation status.
* Class Definition: `src/boomerang/db/proc/UserProc.h:53-465` [src/boomerang/db/proc/UserProc.h:53-464]()
* Implementation: `src/boomerang/db/proc/UserProc.cpp:48-53` [src/boomerang/db/proc/UserProc.cpp:48-53]()

### IRFragment
A basic block equivalent in Boomerang's intermediate representation, containing a sequence of `RTL` containers and maintaining predecessor and successor edges within a `ProcCFG`.
* Reference: `src/boomerang/db/proc/UserProc.cpp:116-126` [src/boomerang/db/proc/UserProc.cpp:116-126]()

### OPER
An enumeration type representing all operator kinds in Boomerang's expression (`Exp`) tree, spanning arithmetic operators, comparisons, memory accesses (`opMemOf`), register references (`opRegOf`), and SSA subscripts (`opSubscript`).
* File: `src/boomerang/ssl/exp/Operator.h:1-100` [src/boomerang/ssl/exp/Operator.h:1-100]()

### MIGroup
An instruction classification bitmask used by instruction decoders to categorize machine instructions into functional groups such as calls, jumps, or returns.
* Usage: `src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:139-141` [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:139-141]()

```mermaid
graph TD
    Prog[Prog] --> Module[Module]
    Module --> UserProc[UserProc]
    UserProc --> ProcCFG[ProcCFG]
    ProcCFG --> IRFragment[IRFragment]
    IRFragment --> RTL[RTL]
    RTL --> Statement[Statement]
    Statement --> Assign[Assign]
```
*Figure 1: Mapping Natural Language Space to Code Entity Space for Database and IR Hierarchies.*

Sources:
- `data/ssl/x86.ssl:1-127` [data/ssl/x86.ssl:1-127]()
- `src/boomerang/ssl/parser/SSL2Parser.y:1-50` [src/boomerang/ssl/parser/SSL2Parser.y:1-50]()
- `src/boomerang/db/proc/UserProc.h:26-465` [src/boomerang/db/proc/UserProc.h:26-464]()
- `src/boomerang/db/proc/UserProc.cpp:48-126` [src/boomerang/db/proc/UserProc.cpp:48-126]()
- `src/boomerang/ssl/exp/Operator.h:1-100` [src/boomerang/ssl/exp/Operator.h:1-100]()
- `src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:139-141` [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:139-141]()

---

## 2. Analysis, SSA, and Dataflow

### ProcStatus
An enumeration tracking the lifecycle and analysis stage of a `UserProc`, ranging from raw decoding through SSA conversion, typing, and code generation.
* States: `Undecoded`, `Decoded`, `Visited`, `InCycle`, `Preserveds`, `MiddleDone`, `FinalDone`, `CodegenDone`
* Definition: `src/boomerang/db/proc/UserProc.h:26-36` [src/boomerang/db/proc/UserProc.h:26-36]()

### PhiAssign
A Static Single Assignment (SSA) statement representing a join point where multiple definitions of a variable merge depending on incoming control flow paths.
* Usage Example: `src/boomerang/db/proc/UserProc.h:170-171` [src/boomerang/db/proc/UserProc.h:170-171]()

### DefCollector & UseCollector
Helper classes responsible for collecting sets of defined locations (`DefCollector`) and used locations (`UseCollector`) across procedures, call statements, and basic block boundaries during dataflow analysis.
* Includes: `src/boomerang/db/DataFlow.h:1-30` [src/boomerang/db/DataFlow.h:1-30](), `src/boomerang/db/UseCollector.h:1-30` [src/boomerang/db/UseCollector.h:1-30]()

### Dominance Frontier
The set of all CFG nodes where a dominator relationship ceases to hold. Computed using the Lengauer-Tarjan algorithm during SSA construction to determine exact placement points for `PhiAssign` nodes.
* Implementation: `src/boomerang/db/DataFlow.cpp:66-150` [src/boomerang/db/DataFlow.cpp:66-150](), `src/boomerang/db/DataFlow.cpp:197-238` [src/boomerang/db/DataFlow.cpp:197-238]()

### FromSSAForm
A late-stage decompilation pass responsible for translating procedures out of SSA form by eliminating subscript annotations and replacing `PhiAssign` nodes with ordinary copy assignments.
* Pass Registry: `src/boomerang/passes/PassManager.cpp:1-50` [src/boomerang/passes/PassManager.cpp:1-50]()

```mermaid
graph TD
    DataFlow[DataFlow] --> CalcDom[calculateDominators]
    CalcDom --> CompDF[computeDF]
    CompDF --> Phi[PhiAssign]
    Phi --> DefColl[DefCollector]
    Phi --> UseColl[UseCollector]
```
*Figure 2: Mapping Natural Language Space to Code Entity Space for Dataflow and SSA Subsystems.*

Sources:
- `src/boomerang/db/proc/UserProc.h:26-36` [src/boomerang/db/proc/UserProc.h:26-36]()
- `src/boomerang/db/DataFlow.h:1-30` [src/boomerang/db/DataFlow.h:1-30]()
- `src/boomerang/db/UseCollector.h:1-30` [src/boomerang/db/UseCollector.h:1-30]()
- `src/boomerang/db/DataFlow.cpp:66-238` [src/boomerang/db/DataFlow.cpp:66-238]()
- `src/boomerang/passes/PassManager.cpp:1-50` [src/boomerang/passes/PassManager.cpp:1-50]()

---

## 3. Control Flow and Semantics

### CTI (Control Transfer Instruction)
Instructions that alter sequential program execution flow, including conditional/unconditional branches, subroutine calls, returns, and computed jumps. Handled via statement subclasses such as `BranchStatement`, `CallStatement`, `CaseStatement`, and `ReturnStatement`.
* References: `src/boomerang/frontend/DefaultFrontEnd.cpp:30-33` [src/boomerang/frontend/DefaultFrontEnd.cpp:30-33]()

### DFA Type Recovery
A type inference engine implemented as a plugin that uses Data-Flow Analysis (DFA) lattices to propagate type constraints across expressions, assignments, and procedure boundaries, resolving pointer, integer, and compound types.
* Interface: `src/boomerang/ifc/ITypeRecovery.h:1-40` [src/boomerang/ifc/ITypeRecovery.h:1-40]()
* Usage: `src/boomerang/db/proc/UserProc.cpp:18-19` [src/boomerang/db/proc/UserProc.cpp:18-19]()

Sources:
- `src/boomerang/frontend/DefaultFrontEnd.cpp:30-33` [src/boomerang/frontend/DefaultFrontEnd.cpp:30-33]()
- `src/boomerang/ifc/ITypeRecovery.h:1-40` [src/boomerang/ifc/ITypeRecovery.h:1-40]()
- `src/boomerang/db/proc/UserProc.cpp:18-19` [src/boomerang/db/proc/UserProc.cpp:18-19]()