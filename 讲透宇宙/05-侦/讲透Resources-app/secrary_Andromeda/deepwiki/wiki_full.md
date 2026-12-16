# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/APK.hpp](Andromeda/APK.hpp)
- [README.md](README.md)
- [third_party.md](third_party.md)

</details>



## Purpose and Scope

`Andromeda` is a fast C/C++ command-line interface (CLI) and interactive REPL designed to accelerate the initial reverse engineering workflow for Android Application Packages (APKs) [README.md:3-4]. By leveraging a native implementation with optimized parsers and third-party libraries, Andromeda provides a performance advantage over traditional Java-based tooling when performing rapid structural triage, parsing manifests, inspecting cryptographic certificates, disassembling Dalvik Executable (`.dex`) bytecode, and extracting embedded native libraries [README.md:3-4, Andromeda/APK.hpp:14-240].

This document serves as the high-level parent page for the Andromeda technical documentation. For deep dives into specific components, refer to the child pages:
- [Getting Started: Build and Run](#1.1) — Build prerequisites, compilation targets, and execution [README.md:12-20].
- [Project Layout and Licensing](#1.2) — Directory structure and vendored library licenses [third_party.md:1-13].

Sources: `README.md:3-4`, `README.md:12-20`, `Andromeda/APK.hpp:14-240`, `third_party.md:1-13`

---

## High-Level Architecture

The Andromeda architecture centers around the `andromeda::apk` facade class (`Andromeda/APK.hpp:14`), which orchestrates the parsing pipeline upon ingestion of an APK archive. The lifecycle flows from user input via the command line or interactive REPL down to individual specialized parsers and archive handlers.

```mermaid
graph TD
    CLI["CLI / Interactive REPL"] --> Facade["andromeda::apk\n(Andromeda/APK.hpp:14)"]
    Facade --> Unzip["utils::unzip_file\n(Andromeda/APK.hpp:31)"]
    Facade --> Cert["andromeda::certificate\n(Andromeda/APK.hpp:51)"]
    Facade --> Manifest["andromeda::manifest\n(Andromeda/APK.hpp:59)"]
    Facade --> Dex["andromeda::parsed_dex\n(Andromeda/APK.hpp:75)"]
    Facade --> Libs["get_libs()\n(Andromeda/APK.hpp:92)"]
```
Sources: `Andromeda/APK.hpp:14-92`

When an APK file is loaded, `andromeda::apk` performs the following core steps:
1. **Archive Extraction**: Unzips the APK package via `utils::unzip_file` to an internal working directory [Andromeda/APK.hpp:31].
2. **Certificate Parsing**: Locates and inspects signature files within the `META-INF/` directory via `andromeda::certificate` [Andromeda/APK.hpp:51-52].
3. **Manifest Decoding**: Locates and parses `AndroidManifest.xml` using `andromeda::manifest` to extract components, permissions, and entry points [Andromeda/APK.hpp:56-60].
4. **DEX Ingestion**: Iterates through the extracted contents to identify and parse all `.dex` files into `andromeda::parsed_dex` instances [Andromeda/APK.hpp:70-78].
5. **Native Library Handling**: Enumerates, extracts, and hashes embedded shared objects located under `lib/` via `get_libs()` and `digestpp` [Andromeda/APK.hpp:92-180].

Sources: `Andromeda/APK.hpp:31-180`

---

## Getting Started: Build and Run

Building and running Andromeda requires a standard POSIX environment with `clang`, `libz-dev`, and `libssl-dev` installed [README.md:13-17]. Compiling the project relies on the top-level `Makefile`, producing the binary under `./bin/andromeda` [README.md:18-19].

For detailed instructions covering dependency installation, Makefile compilation flags, running the binary against target APKs, and managing build artifacts with `.gitignore`, see [Getting Started: Build and Run](#1.1).

Sources: `README.md:12-20`

---

## Project Layout and Licensing

The Andromeda codebase is organized into core C++ application logic under the `Andromeda/` directory, vendored libraries under `libs/`, and Google's `slicer` DEX IR library under `slicer/`. These components integrate various permissive licenses (such as Apache 2.0 and MIT) to provide robust parsing of XML, ZIP archives, and DEX bytecode [third_party.md:1-13].

For a complete directory tree map and detailed third-party licensing information, see [Project Layout and Licensing](#1.2).

Sources: `third_party.md:1-13`

---

# Page: Getting Started: Build and Run

# Getting Started: Build and Run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



## Purpose and Scope
This section details the prerequisites, compilation configuration, platform-specific adaptations, execution procedures, and build artifact management required to build and run the Andromeda project from source. 

Sources: [README.md:1-12](), [Makefile:1-5]()

---

## System Dependencies
Building Andromeda requires a C++ compiler supporting C++17, along with development headers for zlib and OpenSSL. The core build relies on `clang++` as specified in the project Makefile [Makefile:2-2]().

The required host packages can be installed on Debian/Ubuntu-based distributions via package managers:
* **clang**: `apt install clang` [README.md:14-14]()
* **libz-dev**: `apt install libz-dev` [README.md:15-15]()
* **libssl-dev**: `apt install libssl-dev` [README.md:16-16]()

Sources: [README.md:12-17]()

---

## Makefile Targets and Configuration
The build process is managed by a POSIX-compatible `Makefile` that compiles the main CLI/REPL harness alongside vendored parsing components and third-party libraries [Makefile:1-26]().

### Compiler Flags and Source Files
The build system invokes `clang++` with specific optimization and inclusion flags [Makefile:2-6]():
* `CXX`: Set to `clang++` [Makefile:2-2]()
* `CFLAGS`: `-g -O0 -Ilibs -Islicer/export` [Makefile:4-4]()
* `LDFLAGS`: `-lz -lcrypto -std=c++1z` [Makefile:5-5]()
* `FILES`: Encompasses `Andromeda/Andromeda.cpp`, all files under `slicer/`, and vendored libraries (`libs/AxmlParser/AxmlParser.c`, `libs/pugixml/pugixml.cpp`, `libs/miniz/miniz.c`, `libs/disassambler/dissasembler.cc`) [Makefile:6-6]()

### Platform-Specific Adaptations
The `Makefile` dynamically inspects the host operating system via `uname` to apply necessary linking flags [Makefile:8-17]():
* **macOS (Darwin)**: Appends Homebrew OpenSSL paths (`-I/usr/local/opt/openssl@1.1/include` and `-L/usr/local/opt/openssl@1.1/lib`) [Makefile:10-13]()
* **Linux**: Appends the Filesystem library flag (`-lstdc++fs`) to support standard filesystem operations [Makefile:15-17]()

### Makefile Targets
* `bin/andromeda`: Ensures the `bin` directory exists and compiles all source inputs into the final executable [Makefile:19-20]()
* `bin`: Creates the `bin/` directory for build outputs [Makefile:22-23]()
* `clean`: Removes all compiled artifacts within the `bin/` directory (`rm -rf bin/*`) [Makefile:25-26]()

Sources: [Makefile:1-26]()

---

## Compilation and Build Flow
The following diagram maps the build process from the `Makefile` configuration rules down to the generated executable artifact and code entities.

```mermaid
graph TD
    Make["Makefile"] -->|Invokes| Clang["clang++ CXX"]
    Clang -->|Compiles| SrcFiles["Andromeda/Andromeda.cpp & slicer/*.cc & libs/*"]
    Clang -->|Links| Libs["-lz -lcrypto -lstdc++fs"]
    Libs --> Out["bin/andromeda"]
    
    subgraph "Code Entity Space"
        SrcFiles
        Out
    end

    subgraph "Build Rules"
        Make
        Clang
        Libs
    end
```
Sources: [Makefile:1-26]()

---

## Running Andromeda
Once successfully built, the executable resides in the `bin/` directory [README.md:19-19](). Andromeda accepts a target Android application package (`.apk`) as its primary command-line argument [README.md:19-19]():

```bash
./bin/andromeda android_app.apk
```

Executing this command initializes the `andromeda::apk` analysis core and drops the user into the interactive REPL terminal interface.

Sources: [README.md:18-20]()

---

## Build Artifacts and `.gitignore` Management
To keep the working tree clean, the project `.gitignore` configuration explicitly excludes temporary object files, dependency files, compiled static/dynamic libraries, precompiled headers, and all contents of the binary output directory (`bin/*`) [.gitignore:1-34]().

| Artifact Type | Extension / Pattern | Action in Build Lifecycle |
| :--- | :--- | :--- |
| **Dependency Files** | `*.d` | Ignored / Generated during compilation |
| **Object Files** | `*.o`, `*.obj`, `*.lo`, `*.slo` | Ignored intermediate compilation outputs |
| **Libraries** | `*.a`, `*.so`, `*.dylib`, `*.dll` | Ignored compiled linkages |
| **Executables** | `bin/*`, `*.exe`, `*.out` | Target binary output location |

Sources: [.gitignore:1-34](), [Makefile:19-24]()

---

## Execution Architecture
The following diagram illustrates the transition from executing the binary through the shell interface to initializing the application entry point within the codebase.

```mermaid
graph TD
    UserCmd["./bin/andromeda android_app.apk"] --> Exec["bin/andromeda"]
    Exec --> MainFn["Andromeda/Andromeda.cpp"]
    MainFn --> InitRepl["Interactive REPL Loop"]
    InitRepl --> ApkFacade["andromeda::apk Facade"]

    subgraph "Code Entity Space"
        MainFn
        InitRepl
        ApkFacade
    end

    subgraph "Execution Layer"
        UserCmd
        Exec
    end
```
Sources: [README.md:18-20](), [Makefile:19-20]()

---

# Page: Project Layout and Licensing

# Project Layout and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [third_party.md](third_party.md)

</details>



## Purpose and Scope

This document details the physical and logical directory layout of the `Andromeda` codebase, the organization of its internal modules, the vendored third-party dependencies located in `libs/` and `slicer/`, and the licensing terms governing the project. Andromeda is structured as a high-performance C++ command-line interface (CLI) and interactive Read-Eval-Print Loop (REPL) for initial Android APK reverse engineering `[README.md:3-4]()`.

Sources: `README.md:3-4()`, `third_party.md:1-13()`, `LICENSE:1-126()`

---

## Directory Map and Module Organization

The root directory contains the core source tree, third-party libraries, build configurations, and output directories. The layout isolates custom analysis logic (`Andromeda/`) from heavy parsing infrastructure and third-party helpers (`libs/`, `slicer/`).

```mermaid
graph TD
    Root["Andromeda Root"] --> Src["Andromeda/"]
    Root --> Libs["libs/"]
    Root --> Slicer["slicer/"]
    Root --> Bin["bin/"]
    Root --> Makefile["Makefile"]
    
    Src --> CoreFacade["andromeda::apk"]
    Src --> ManifestParser["andromeda::manifest"]
    Src --> CertParser["andromeda::certificate"]
    Src --> DexParser["andromeda::parsed_dex"]
    
    Libs --> Linenoise["linenoise/"]
    Libs --> Axml["axml/"]
    Libs --> Pugixml["pugixml/"]
    Libs --> Miniz["miniz/"]
    Libs --> Digestpp["digestpp/"]
    
    Slicer --> DexIr["dex_ir"]
    Slicer --> CodeIr["code_ir"]
    Slicer --> Builder["dex_ir_builder"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: High-level directory map and core code entity mapping.*

Sources: `README.md:12-20()`, `third_party.md:1-13()`

---

## Third-Party Components and Vendored Libraries

Andromeda vendors several specialized libraries to handle binary XML parsing, ZIP archive manipulation, DEX bytecode manipulation, interactive CLI input, and XML DOM traversal. These components are integrated directly into the source tree under `libs/` and `slicer/`.

| Component | Path / Origin | Purpose | License |
| :--- | :--- | :--- | :--- |
| **Google slicer** | `slicer/` | DEX Intermediate Representation (IR), parsing, and bytecode encoding | Apache License 2.0 `[third_party.md:1-1]` |
| **AxmlParser** | `libs/axml/` | Binary Android XML (AXML) decoding | Proprietary / Author Attribution (Claud Xiao) `[third_party.md:4-4]` |
| **Linenoise-cpp** | `libs/linenoise/` | Interactive REPL line editing, history, and tab-completion | Custom / MIT-style `[third_party.md:7-7]` |
| **miniz** | `libs/miniz/` | ZIP archive inflation and deflation | MIT / Integrated Public Domain `[third_party.md:10-10]` |
| **pugixml** | `libs/pugixml/` | Fast XML DOM parser for decoded manifest analysis | MIT License `[third_party.md:13-13]` |
| **digestpp** | `libs/digestpp/` | Header-only cryptographic hashing library (SHA-1, etc.) | Boost Software License |

```mermaid
graph LR
    AndromedaCLI["Andromeda CLI"] --> Miniz["miniz"]
    AndromedaCLI --> Slicer["Google Slicer"]
    AndromedaCLI --> Pugi["pugixml"]
    AndromedaCLI --> Axml["AxmlParser"]
    AndromedaCLI --> Line["linenoise"]
    AndromedaCLI --> Digest["digestpp"]
    
    Miniz --> ZipExtract["Archive Extraction"]
    Slicer --> DexDecode["DEX Disassembly & IR"]
    Pugi --> ManifestDOM["Manifest DOM Analysis"]
    Axml --> BinaryXML["AXML Decoding"]
    Line --> REPL["Interactive REPL"]
    Digest --> Hashing["Native Lib Hashing"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Component dependency graph linking Andromeda subsystems to vendored third-party libraries.*

Sources: `third_party.md:1-13()`

---

## Licensing Terms

Andromeda is distributed under the terms of the **Apache License, Version 2.0**. This license permits use, reproduction, modification, and distribution of the software, provided that recipients include a copy of the license, retain all copyright and attribution notices, and state any modified files clearly `[LICENSE:1-126]`.

Vendored components maintain their respective upstream licenses:
* Google slicer is licensed under the Apache License, Version 2.0 `[third_party.md:1-1]`.
* `miniz` and `pugixml` are distributed under permissive licenses (`[third_party.md:10-10]`, `[third_party.md:13-13]`).
* AxmlParser is provided by Claud Xiao `[third_party.md:4-4]`.

Sources: `LICENSE:1-126()`, `third_party.md:1-13()`

---

# Page: CLI and Interactive REPL

# CLI and Interactive REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/Andromeda.cpp](Andromeda/Andromeda.cpp)

</details>



## Purpose and Scope
This section provides an overview of the command-line interface (CLI) and interactive Read-Eval-Print Loop (REPL) for Andromeda, centered around the application entry point in `Andromeda/Andromeda.cpp`. The REPL provides an interactive shell for querying Android APK contents, inspecting manifests, analyzing DEX bytecode, and reviewing security attributes. 

This is a parent page. For detailed command definitions, see [Command Reference](#2.1). For terminal UX details, history, and color output helpers, see [Terminal UX: linenoise and Color Output](#2.2).

Sources: `Andromeda/Andromeda.cpp:1-120`

---

## Entry Point and Initialization
The executable starts in `main` within `Andromeda/Andromeda.cpp`. The application clears the screen using `utils::clrscr()`, prints the banner, and checks for command-line arguments. If fewer than two arguments are supplied, it prints usage information and exits.

```
+-------------------------------------------------------------+
| Andromeda Entry Point & Initialization                      |
+-------------------------------------------------------------+
| main(argc, argv)                                            |
|   ├── utils::clrscr()                                       |
|   ├── color_printf(...)                                     |
|   ├── Argument Validation (argc < 2 -> usage())             |
|   ├── setbuf(stdout, nullptr) [Disable stdout buffering]    |
|   └── fs::absolute(argv[1]) [Validate target APK path]      |
+-------------------------------------------------------------+
```
Sources: `Andromeda/Andromeda.cpp:101-120`

Standard output buffering is explicitly disabled via `setbuf(stdout, nullptr)` to ensure prompt responsiveness during interactive sessions [Andromeda/Andromeda.cpp:111-112].

Sources: `Andromeda/Andromeda.cpp:101-120`

---

## Interactive REPL and Command Dispatch
Once the target APK file path is validated, Andromeda establishes a tab-completion callback using the `linenoise` library [Andromeda/Andromeda.cpp:121-208]. The completion logic inspects the leading characters of the current edit buffer to suggest matching commands and aliases (e.g., `e` maps to `ep`, `entry_points`, `epe`, `entry_points_extended`, `exit`) [Andromeda/Andromeda.cpp:122-208].

```mermaid
graph TD
    A["User Input Buffer"] --> B{"First Character?"}
    B -->|"e"| C["linenoise::emplace_back(ep / entry_points / epe / exit)"]
    B -->|"a"| D["linenoise::emplace_back(activities)"]
    B -->|"d"| E["linenoise::emplace_back(dis / disassemble / dump_libs)"]
    B -->|"c"| F["linenoise::emplace_back(class / certificate / cls / clr)"]
    B -->|"m"| G["linenoise::emplace_back(manifest / methods)"]
    B -->|"s"| H["linenoise::emplace_back(strings / services / str)"]
    B -->|"l"| I["linenoise::emplace_back(libs / libs_hash / language)"]
```
*Figure 1: REPL Tab-Completion Mapping Flow.*

Sources: `Andromeda/Andromeda.cpp:121-208`

---

## Sub-Topics and Child Pages

- **Command Reference**: For a comprehensive list of all REPL commands and aliases (`ep`, `epe`, `activities`, `services`, `receivers`, `manifest`, `perms`, `classes`, `methods`, `dis`, `certificate`, `libs`, `strings`, `lang`, `clr`) and the underlying `andromeda::apk` methods they invoke, see [Command Reference](#2.1).
- **Terminal UX: linenoise and Color Output**: For details on the tab-completion callback implementation, command history management, unbuffered output handling, and `color::color_printf` wrappers, see [Terminal UX: linenoise and Color Output](#2.2).

Sources: `Andromeda/Andromeda.cpp:1-208`

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/APK.hpp](Andromeda/APK.hpp)
- [Andromeda/Andromeda.cpp](Andromeda/Andromeda.cpp)

</details>



The purpose of this page is to document the complete set of interactive Read-Eval-Print Loop (REPL) commands, shorthand aliases, and their corresponding method invocations within the `andromeda::apk` facade and associated parser classes. Andromeda processes user input during runtime, routing string tokens to specific analysis functions targeting APK components such as the manifest, DEX bytecodes, certificates, and native libraries.

Sources: [Andromeda/Andromeda.cpp:19-99](), [Andromeda/APK.hpp:14-247]()

## Command Dispatch and Execution Flow

When a user enters a command in the interactive REPL, the command dispatcher parses the string token and invokes the corresponding member function on the `andromeda::apk` instance or utility namespaces.

```mermaid
graph TD
    User["User REPL Input"] -->|ReadLine| Dispatcher["Andromeda Main Loop"]
    Dispatcher -->|Command Match| APKFacade["andromeda::apk"]
    APKFacade -->|Manifest Queries| Manifest["andromeda::manifest"]
    APKFacade -->|DEX Analysis| DEX["andromeda::parsed_dex"]
    APKFacade -->|Certificate Inspection| Cert["andromeda::certificate"]
    APKFacade -->|Library Extraction| Zip["miniz / mz_zip_reader"]
    
    subgraph "Code Entity Space"
        APKFacade -->|"dump_classes()"| DEX
        APKFacade -->|"get_libs()"| Zip
        Manifest -->|"print_entry_points()"| Manifest
    end
```
Sources: [Andromeda/Andromeda.cpp:101-208](), [Andromeda/APK.hpp:14-187]()

## REPL Commands and Aliases Reference

The table below maps each REPL command, its aliases, description, and the underlying C++ code entities handling the operation.

| Command | Aliases | Description | Underlying Code Entity / Function |
| :--- | :--- | :--- | :--- |
| `entry_points` | `ep` | Print limited list of entry points | `app_manifest->print_entry_points()` [Andromeda/Andromeda.cpp:24-25]() |
| `entry_points_extended` | `epe` | Print all possible entry points | Extended manifest analysis [Andromeda/Andromeda.cpp:26-27]() |
| `permissions` | `perms` | List APK requested permissions | `app_manifest->print_permissions()` [Andromeda/Andromeda.cpp:31-32]() |
| `activities` | - | List declared activities | `app_manifest->print_activities()` [Andromeda/Andromeda.cpp:33-35]() |
| `services` | - | List declared services | `app_manifest->print_services()` [Andromeda/Andromeda.cpp:36-38]() |
| `receivers` | - | List broadcast receivers | `app_manifest->print_receivers()` [Andromeda/Andromeda.cpp:39-42]() |
| `classes` | - | Print all classes across DEX files | `apk::dump_classes()` [Andromeda/APK.hpp:189-204]() |
| `class_info` | `class` | Print methods from a specific class | `apk::find_dump_class()` [Andromeda/APK.hpp:206-223]() |
| `find_class` | - | Search for a class name substring | `apk::find_dump_class()` [Andromeda/APK.hpp:206-223]() |
| `methods` | `funcs` | Print all methods across DEX files | `apk::dump_methods()` [Andromeda/APK.hpp:225-240]() |
| `disassemble` | `dis` | Disassemble a specific method | Method disassembly engine [Andromeda/Andromeda.cpp:54-55]() |
| `manifest` | - | Print decoded AndroidManifest.xml | `app_manifest->print_manifest()` [Andromeda/Andromeda.cpp:60-61]() |
| `is_debuggable` | - | Check debuggable flag in manifest | `app_manifest->is_debuggable()` [Andromeda/Andromeda.cpp:62-63]() |
| `certificate` | - | Print root certificate details | `cert->print_cert()` [Andromeda/Andromeda.cpp:64-65]() |
| `creation_date` | - | Print app creation date from cert | Certificate time parser [Andromeda/Andromeda.cpp:66-67]() |
| `libs` | - | List native library files | `apk::get_libs()` [Andromeda/APK.hpp:92-187]() |
| `dump_libs` | - | Extract all native libraries to disk | `apk::get_libs(..., true)` [Andromeda/APK.hpp:92-187]() |
| `dump_lib` | - | Extract specific native library | `apk::get_libs(..., true, target)` [Andromeda/APK.hpp:92-187]() |
| `libs_hash` | `libh` | Compute SHA-1 hashes of native libs | `apk::get_libs(..., true, ..., true)` [Andromeda/APK.hpp:92-97]() |
| `strings` | `strs` | Dump DEX string constant pool | String pool dumper [Andromeda/Andromeda.cpp:82-83]() |
| `string` | `str` | Search string constant pool | String search utility [Andromeda/Andromeda.cpp:84-85]() |
| `interesting_strings` | - | Heuristic scan for suspicious strings | Pattern matcher [Andromeda/Andromeda.cpp:86-87]() |
| `language` | `lang` | Detect primary app development language | Language heuristic scanner [Andromeda/Andromeda.cpp:91-92]() |
| `cls` | `clr` | Clear terminal screen | `utils::clrscr()` [Andromeda/Andromeda.cpp:95-96]() |

Sources: [Andromeda/Andromeda.cpp:19-99](), [Andromeda/APK.hpp:92-240]()

## Detailed Command Routing and Subsystem Interaction

### APK Facade Command Handlers

The `andromeda::apk` class acts as the central orchestrator holding references to parsed components (`manifest`, `certificate`, and `parsed_dex`). When REPL commands execute, they invoke member routines on these aggregated structures.

```mermaid
graph TD
    CommandInput["REPL Command"] -->|apk::dump_classes| DumpClasses["apk::dump_classes"]
    DumpClasses -->|Iterate| ParsedDexes["apk::parsed_dexes"]
    ParsedDexes -->|Call| GetClasses["parsed_dex::get_classes"]
    
    CommandInput -->|apk::get_libs| GetLibs["apk::get_libs"]
    GetLibs -->|Initialize| ZipReader["mz_zip_reader_init_file"]
    ZipReader -->|Extract| FileSystem["fs::create_directories"]
    
    CommandInput -->|apk::find_dump_class| FindClass["apk::find_dump_class"]
    FindClass -->|Case Insensitive Match| FindMatch["utils::find_case_insensitive"]
```
Sources: [Andromeda/APK.hpp:70-240]()

### Terminal Integration and Tab Completion

The command-line interface relies on the vendored `linenoise` library to provide interactive editing and tab-completion. The completion callback registers completions based on the initial character typed by the user (`editBuffer[0]`).

- **Character `e`**: Completes `exit`, `ep`, `entry_points`, `epe`, `entry_points_extended` [Andromeda/Andromeda.cpp:124-135]()
- **Character `a`**: Completes `activities` [Andromeda/Andromeda.cpp:136-139]()
- **Character `d`**: Completes `dis`, `disassemble`, `dump_lib`, `dump_libs` [Andromeda/Andromeda.cpp:140-147]()
- **Character `c`**: Completes `class`, `class_info`, `classes`, `certificate`, `creation_date`, `cls`, `clr` [Andromeda/Andromeda.cpp:148-162]()
- **Character `f`**: Completes `find_class`, `find_method`, `find_func`, `funcs` [Andromeda/Andromeda.cpp:163-170]()
- **Character `m`**: Completes `manifest`, `methods` [Andromeda/Andromeda.cpp:171-175]()
- **Character `r`**: Completes `revoke_date`, `receivers` [Andromeda/Andromeda.cpp:176-180]()
- **Character `s`**: Completes `strs`, `strings`, `str`, `string`, `services` [Andromeda/Andromeda.cpp:181-190]()
- **Character `i`**: Completes `is_debuggable`, `interesting_strings` [Andromeda/Andromeda.cpp:191-195]()
- **Character `l`**: Completes `libs`, `libs_hash`, `libh`, `language`, `lang` [Andromeda/Andromeda.cpp:196-205]()
- **Character `p`**: Completes `permissions` [Andromeda/Andromeda.cpp:206-208]()

Sources: [Andromeda/Andromeda.cpp:121-208]()

---

# Page: Terminal UX: linenoise and Color Output

# Terminal UX: linenoise and Color Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/Andromeda.cpp](Andromeda/Andromeda.cpp)
- [libs/color/color.hpp](libs/color/color.hpp)
- [libs/linenoise/linenoise.hpp](libs/linenoise/linenoise.hpp)

</details>



## Purpose and Scope
This section covers the terminal user interface infrastructure of Andromeda, including interactive line editing and history management via the vendored `linenoise` library, unbuffered standard output configuration, ANSI color formatting using `color::color_printf`, and screen clearing utilities (`utils::clrscr`).

---

## Unbuffered Standard Output
To ensure that prompt outputs, execution diagnostics, and analysis logs appear immediately without buffering delays during interactive REPL sessions, `main()` disables standard output buffering right after startup validation:

```cpp
// disable buffering
setbuf(stdout, nullptr);
```

Sources: `[Andromeda/Andromeda.cpp:111-112]()`

---

## Color Output Engine (`color::color_printf`)
The `color` namespace provides ANSI escape sequence helpers to format terminal text dynamically. 

### Color Codes and Formatting
The `color::code` enumeration defines standard and high-intensity foreground color identifiers ranging from `FG_BLACK` (30) to `FG_WHITE` (97) and `FG_LIGHT_CYAN` (96):

```cpp
namespace color
{
	enum code
	{
		FG_DEFAULT = 39,
		FG_BLACK = 30,
		FG_RED = 31,
		FG_GREEN = 32,
		FG_YELLOW = 33,
		FG_BLUE = 34,
		FG_MAGENTA = 35,
		FG_CYAN = 36,
		FG_LIGHT_GRAY = 37,
		FG_DARK_GRAY = 90,
		FG_LIGHT_RED = 91,
		FG_LIGHT_GREEN = 92,
		FG_LIGHT_YELLOW = 93,
		FG_LIGHT_BLUE = 94,
		FG_LIGHT_MAGENTA = 95,
		FG_LIGHT_CYAN = 96,
		FG_WHITE = 97
	};
...
```

Sources: `[libs/color/color.hpp:7-28]()`

### Variadic Printing Helper
`color::color_printf` accepts a `color::code`, a format string, and variadic arguments. It prepends the corresponding ANSI escape code (`\033[%dm`), prints the formatted payload using `vprintf`, and resets the terminal state back to `FG_DEFAULT` (`39`):

```cpp
	inline void color_printf(const code code, const char* __restrict __fmt, ...)
	{
		va_list args;
		va_start(args, __fmt);

		printf("\033[%dm", static_color_cast_or_int); // simplified
		printf("\033[%dm", static_cast<int>(code));
		vprintf(__fmt, args);
		va_end(args);
		printf("\033[%dm", static_cast<int>(FG_DEFAULT));
	}
```

Sources: `[libs/color/color.hpp:30-40]()`, `[Andromeda/Andromeda.cpp:16-17]()`, `[Andromeda/Andromeda.cpp:19-99]()`

```mermaid
graph TD
    A["UserCall: color::color_printf"] --> B["Emit ANSI Code: printf('\033[%dm', code)"]
    B --> C["Format Arguments: vprintf(__fmt, args)"]
    C --> D["Reset ANSI Code: printf('\033[%dm', FG_DEFAULT)"]
    
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
```
Sources: `[libs/color/color.hpp:30-40]()`

---

## Tab-Completion Callback Architecture
Interactive line editing and tab completion are powered by `linenoise.hpp`. In `main()`, a completion callback lambda is registered via `linenoise::SetCompletionCallback`. 

When a user presses the Tab key, `linenoise` passes the current input `editBuffer` and a destination `std::vector<std::string>& completions`. The callback inspects the initial characters of `editBuffer` and pushes matching command suggestions:

```cpp
	linenoise::SetCompletionCallback([](const char* editBuffer, std::vector<std::string>& completions)
	{
		if (editBuffer[0] == 'e')
		{
			if (strlen(editBuffer) > 1 && editBuffer[1] == 'x')
			{
				completions.emplace_back("exit");
			}

			completions.emplace_back("ep");
			completions.emplace_back("entry_points");
			completions.emplace_back("epe");
			completions.emplace_back("entry_points_extended");
		}
		else if (editBuffer[0] == 'a')
		{
			completions.emplace_back("activities");
		}
        ...
```

Sources: `[Andromeda/Andromeda.cpp:122-208]()`, `[libs/linenoise/linenoise.hpp:1-161]()`

```mermaid
graph TD
    UserInput["User types input & hits Tab"] --> LinenoiseCore["linenoise::linenoise (linenoise.hpp)"]
    LinenoiseCore --> Callback["Lambda: SetCompletionCallback (Andromeda.cpp)"]
    Callback --> CheckPrefix{"Inspect editBuffer[0]"}
    CheckPrefix -->|'e'| MatchE["emplace_back: exit, ep, entry_points"]
    CheckPrefix -->|'a'| MatchA["emplace_back: activities"]
    CheckPrefix -->|'c'| MatchC["emplace_back: class, classes, certificate, cls"]
    MatchE --> ReturnCompletions["Populate std::vector<std::string> completions"]
    MatchA --> ReturnCompletions
    MatchC --> ReturnCompletions
    ReturnCompletions --> RenderUI["Display completion options in terminal"]

    style UserInput fill:#fff,stroke:#000,stroke-width:2px
    style LinenoiseCore fill:#fff,stroke:#000,stroke-width:2px
    style Callback fill:#fff,stroke:#000,stroke-width:2px
    style CheckPrefix fill:#fff,stroke:#000,stroke-width:2px
    style MatchE fill:#fff,stroke:#000,stroke-width:2px
    style MatchA fill:#fff,stroke:#000,stroke-width:2px
    style MatchC fill:#fff,stroke:#000,stroke-width:2px
    style ReturnCompletions fill:#fff,stroke:#000,stroke-width:2px
    style RenderUI fill:#fff,stroke:#000,stroke-width:2px
```
Sources: `[Andromeda/Andromeda.cpp:122-208]`, `[libs/linenoise/linenoise.hpp:1-161]()`

---

## Screen Clearing and Initialization
At startup, `main()` initializes the terminal display by invoking `utils::clrscr()` to clear the screen prior to printing the Andromeda ASCII art banner and version info:

```cpp
int main(const int argc, char* argv[])
{
	utils::clrscr();
	color_printf(color::FG_LIGHT_RED, "A n d r o m e d a ");
	color_printf(color::FG_LIGHT_CYAN, " - Interactive Reverse Engineering Tool for Android Applications\n\n");
    ...
```

Sources: `[Andromeda/Andromeda.cpp:101-105]()`

---

# Page: APK Analysis Core

# APK Analysis Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/APK.hpp](Andromeda/APK.hpp)

</details>



The `andromeda::apk` facade class serves as the central orchestration point for static analysis of Android APK packages within Andromeda. Upon instantiation, it handles archive extraction, coordinates specialized sub-parsers for the application manifest, cryptographic certificates, DEX bytecode, and provides helper interfaces for native library extraction and string/pattern inspection.

Sources: [`Andromeda/APK.hpp:14-87`]()

Title: Andromeda APK Analysis Facade Architecture

```mermaid
graph TD
    A["CLI/REPL Input"] -->|Passes path| B["andromeda::apk (Andromeda/APK.hpp)"]
    B -->|Unzips package| C["utils::unzip_file"]
    B -->|Instantiates| D["andromeda::manifest (Andromeda/manifest.hpp)"]
    B -->|Instantiates| E["andromeda::certificate (Andromeda/cert.hpp)"]
    B -->|Instantiates| F["andromeda::parsed_dex (Andromeda/dex.hpp)"]
    B -->|Enumerates & Hashes| G["get_libs (Andromeda/APK.hpp)"]
    
    subclassDef default stroke:#000,fill:#fff;
```

Sources: [`Andromeda/APK.hpp:14-87`]()

---

## 3.1 Manifest Parsing and Entry Points

The APK manifest subsystem is responsible for decoding binary Android XML (`AXML`) files and extracting application metadata. Through the `andromeda::manifest` wrapper, Andromeda parses package names, requested permissions, application flags such as `debuggable`, and identifies entry-point components including activities, services, and broadcast receivers.

For technical details on binary XML decoding, `pugixml` integration, and entry-point reporting, see [Manifest Parsing and Entry Points](#3.1).

Sources: [`Andromeda/APK.hpp:56-67`]()

---

## 3.2 Certificate Inspection

Andromeda inspects the cryptographic signing material associated with an APK package. The `andromeda::certificate` component locates signature files residing within the `META-INF` directory (such as `.RSA`, `.EC`, or `.DSA` files) and parses PKCS#7 and X.509 structures utilizing OpenSSL BIOS routines to extract validity dates and issuer information.

For details on signature container location and OpenSSL integration, see [Certificate Inspection](#3.2).

Sources: [`Andromeda/APK.hpp:50-52`]()

---

## 3.3 DEX Parsing and Disassembly

DEX parsing forms the core of code analysis in Andromeda. The `andromeda::parsed_dex` wrapper utilizes Google's `slicer` library reader and intermediate representation (IR) to index classes, methods, and the underlying string pool. It supports lazy loading of class IR and method-level disassembly.

For details on DEX structure, slicer integration, and instruction decoding, see [DEX Parsing and Disassembly](#3.3).

Sources: [`Andromeda/APK.hpp:69-84`]()

---

## 3.4 Strings, Patterns and Language Detection

To assist reverse engineers in quickly identifying high-value indicators, Andromeda includes pattern-matching and string-dumping heuristics. The `patterns` subsystem evaluates strings for traits like URLs and email addresses, and detects primary development frameworks such as standard Java, Kotlin, or Xamarin.

For details on string search heuristics and framework detection, see [Strings, Patterns and Language Detection](#3.4).

Sources: [`Andromeda/APK.hpp:8`]()

---

## 3.5 Native Libraries and Hashing

APK packages frequently bundle native shared libraries under the `lib/` directory for various CPU architectures. The `apk::get_libs` member function scans the archive using `miniz`, filters entries matching the native library path prefix, extracts them to disk when requested, and computes SHA-1 hashes using `digestpp`.

Title: Native Library Extraction and Hashing Flow

```mermaid
graph TD
    A["apk::get_libs"] -->|Initializes archive| B["mz_zip_reader_init_file"]
    B -->|Iterates files| C{{"utils::starts_with(file_name, lib/)"}}
    C -->|Yes| D{{"extract == true?"}}
    D -->|Yes & Hash| E["utils::read_file_content"]
    E -->|Computes hash| F["digestpp::sha1"]
    D -->|No/Extract only| G["mz_zip_reader_extract_to_file"]
    C -->|No| H["Skip entry"]
```

Sources: [`Andromeda/APK.hpp:92-187`]()

---

# Page: Manifest Parsing and Entry Points

# Manifest Parsing and Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/manifest.hpp](Andromeda/manifest.hpp)
- [libs/AxmlParser/AxmlParser.c](libs/AxmlParser/AxmlParser.c)
- [libs/AxmlParser/AxmlParser.h](libs/AxmlParser/AxmlParser.h)
- [libs/pugixml/pugixml.hpp](libs/pugixml/pugixml.hpp)

</details>



## Purpose and Scope

This section covers the implementation of `andromeda::manifest` within the Andromeda codebase. The manifest module is responsible for parsing, decoding, and querying the `AndroidManifest.xml` file extracted from Android APKs. It bridges binary Android XML (`AXML`) format into standard text-based XML via `AxmlParser`, builds an in-memory DOM representation using `pugixml`, and extracts critical metadata including package names, requested permissions, application components (activities, services, broadcast receivers), intent filters, debugging flags, and primary entry points.

---

## Architecture and Data Flow

When an APK is processed, its binary manifest file (`AndroidManifest.xml`) is passed to the `andromeda::manifest` constructor. The pipeline reads the binary file from disk, translates it using the `AxmlParser` C library, writes the decoded plaintext XML back to disk, and parses it via `pugixml` to extract structural components.

```mermaid
graph TD
    A[""APK Extraction Phase""] -->|"Provides raw AXML path"| B[""andromeda::manifest::manifest(const std::string& xml_path)""]
    B -->|"Calls"| C[""andromeda::manifest::decode_manifest()""]
    C -->|"Reads binary AXML"| D[""utils::read_file()""]
    D -->|"Raw buffer"| E[""AxmlToXml()""]
    E -->|"Plaintext XML buffer"| F[""utils::write_file()""]
    F -->|"Overwrites path with text XML"| G[""pugi::xml_document::load_file()""]
    G -->|"Builds DOM tree"| H[""Extraction Logic""]
    H -->|"Extracts package & debuggable"| I[""manifest_package & debuggable""]
    H -->|"Extracts uses-permission"| J[""permissions vector""]
    H -->|"Extracts components via emplace_intents()"| K[""activities, services, receivers vectors""]

    classDef default stroke:#000,fill:none;
```
*Sources: [Andromeda/manifest.hpp:88-176](), [libs/AxmlParser/AxmlParser.h:46-46]()*

---

## Core Class Design: `andromeda::manifest`

The `andromeda::manifest` class encapsulates all parsed metadata from the Android manifest. Copy and move semantics are explicitly deleted to enforce a single-owner design pattern per analysis session.

### Member Fields and Enums

The class defines an internal `intent_target` enumeration to handle different component types uniformly during intent extraction [Andromeda/manifest.hpp:16-21]():
- `intent_target::activity`
- `intent_target::service`
- `intent_target::receiver`

Public fields store the extracted state of the application [Andromeda/manifest.hpp:110-116]():
- `std::vector<std::string> permissions`: List of requested permissions (`uses-permission`).
- `std::string manifest_package`: The Android package identifier.
- `std::vector<std::pair<std::string, std::vector<std::string>>> activities`: Pairs of activity class names and their associated intent actions.
- `std::vector<std::pair<std::string, std::vector<std::string>>> services`: Pairs of service class names and their associated intent actions.
- `std::vector<std::pair<std::string, std::vector<std::string>>> receivers`: Pairs of broadcast receiver class names and their associated intent actions.
- `std::string manifest_content`: Raw plaintext XML content of the decoded manifest.
- `bool debuggable`: Indicates whether `android:debuggable` is set to `true`.

*Sources: [Andromeda/manifest.hpp:10-116]()*, [Andromeda/manifest.hpp:178-181]()*

---

## AXML Decoding and Rewriting Pipeline

Android binaries store manifests in a compiled binary format (`AXML`). `andromeda::manifest::decode_manifest` handles conversion to readable XML [Andromeda/manifest.hpp:88-107]():

1. Reads the binary manifest file using `utils::read_file` [Andromeda/manifest.hpp:91]().
2. Invokes `AxmlToXml` from the vendored `AxmlParser` library to unpack binary chunks, strings, and attributes into an allocated text buffer [Andromeda/manifest.hpp:94](), [libs/AxmlParser/AxmlParser.h:46-46]().
3. Removes the original binary file from the filesystem [Andromeda/manifest.hpp:95]().
4. Writes the decoded XML text back to the same file path using `utils::write_file` [Andromeda/manifest.hpp:97]().
5. Caches the string representation in `manifest_content` [Andromeda/manifest.hpp:98]() and frees the C-style buffer [Andromeda/manifest.hpp:99]().

```mermaid
graph TD
    subg1[""andromeda::manifest""]
    A[""decode_manifest()""] -->|"utils::read_file"| B[""Binary AXML Buffer""]
    B -->|"AxmlToXml"| C[""Plaintext XML Buffer""]
    C -->|"fs::remove & utils::write_file"| D[""Rewritten AndroidManifest.xml""]
    C -->|"Copies to"| E[""manifest_content string""]

    classDef default stroke:#000,fill:none;
```
*Sources: [Andromeda/manifest.hpp:88-107](), [libs/AxmlParser/AxmlParser.h:46-46]()*

---

## DOM Extraction and Parsing Logic

Once the manifest file contains valid plaintext XML, `pugi::xml_document` loads the file from disk [Andromeda/manifest.hpp:127-128](). The constructor processes the DOM nodes sequentially:

### 1. Application-Level Attributes
- **Debuggable Flag**: Queries `manifest/application` for the attribute `android:debuggable`. If present and equal to `"true"`, `debuggable` is set to `true` [Andromeda/manifest.hpp:130-136]().
- **Application Class Name**: Extracts `android:name` from the `application` node. If the name starts with a dot (`.`), it is automatically prefixed with the `manifest_package` [Andromeda/manifest.hpp:138-145]().

### 2. Permissions
Iterates over all `uses-permission` child elements under `manifest`, extracting the `android:name` attribute into the `permissions` vector [Andromeda/manifest.hpp:147-152]().

### 3. Components and Intent Filters (`emplace_intents`)
Activities, services, and broadcast receivers are parsed using the helper function `emplace_intents` [Andromeda/manifest.hpp:53-86]():
- Resolves class names from `android:name`. If an `android:targetActivity` attribute exists (common in activity aliases), it takes precedence [Andromeda/manifest.hpp:55-60]().
- Relative dot-notation class names (e.g., `.MainActivity`) are expanded using `manifest_package` [Andromeda/manifest.hpp:62-65]().
- Extracts child `intent-filter` elements containing `action` nodes, building a list of action strings associated with the component [Andromeda/manifest.hpp:67-72]().
- Appends the resolved component name and intent action list into the appropriate container (`activities`, `services`, or `receivers`) [Andromeda/manifest.hpp:74-85]().

*Sources: [Andromeda/manifest.hpp:53-176]()*

---

## Entry Point Reporting

The `dump_entry_points` method outputs structured metadata to the terminal using `color_printf` helpers [Andromeda/manifest.hpp:189-231]().

```mermaid
graph TD
    A[""dump_entry_points(bool extended)""] -->|"Checks application_class_name_"| B[""Print Application Class""]
    A -->|"Scans activities for MAIN action"| C[""Print Main Activity Entry Point""]
    A -->|"If extended == true"| D[""Dump Activities, Services, Receivers & Intents""]

    classDef default stroke:#000,fill:none;
```

- **Application Class**: Printed if `application_class_name_` is non-empty [Andromeda/manifest.hpp:191-196]().
- **Main Activity**: Iterates through `activities` looking for an intent filter containing `android.intent.action.MAIN`, then prints the fully qualified class name [Andromeda/manifest.hpp:198-216]().
- **Extended Mode**: If `extended` is `true`, it prints all registered activities, services, and receivers along with their respective intent actions via `dump_intents` [Andromeda/manifest.hpp:218-230](), [Andromeda/manifest.hpp:23-51]().

*Sources: [Andromeda/manifest.hpp:23-51](), [Andromeda/manifest.hpp:189-231]()*

---

# Page: Certificate Inspection

# Certificate Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/cert.hpp](Andromeda/cert.hpp)

</details>



## Purpose and Scope

The `andromeda::certificate` component is responsible for locating, parsing, and extracting cryptographic signature metadata from Android application packages (APKs). During the APK analysis pipeline, Android applications must be signed with one or more digital certificates stored within the `META-INF/` directory of the archive (typically using `.RSA`, `.EC`, or `.DSA` container formats). 

The `andromeda::certificate` class parses these PKCS#7 signature blocks using OpenSSL APIs, extracts the root or signing certificate, formats its text representation, and retrieves validity window boundaries (creation and expiration/revoke dates).

Sources: [`Andromeda/cert.hpp:1-122`]()

---

## The `andromeda::certificate` Class Architecture

The `andromeda::certificate` class encapsulates the parsing state and results using standard smart pointers and internal flags. 

### Data Members and Methods

| Member Name | Type | Description |
| :--- | :--- | :--- |
| `is_cert` | `bool` | Flag indicating whether a valid signature container was successfully parsed [Andromeda/cert.hpp:15]() |
| `root_certificate` | `std::shared_ptr<char>` | Memory buffer storing the formatted textual representation of the X.509 certificate [Andromeda/cert.lp:17]() |
| `creation_date` | `std::shared_ptr<char>` | Memory buffer storing the certificate's `notBefore` validity timestamp [Andromeda/cert.hpp:18]() |
| `revoke_date` | `std::shared_ptr<char>` | Memory buffer storing the certificate's `notAfter` expiration timestamp [Andromeda/cert.hpp:19]() |

The primary constructor `certificate::certificate(const std::string& cert_dir)` executes the discovery and parsing workflow upon instantiation [Andromeda/cert.hpp:28-99](). Public accessors provide read-only views into the extracted certificate data [Andromeda/cert.hpp:104-118]().

Sources: [`Andromeda/cert.hpp:13-121`]()

---

## Certificate Discovery and PKCS#7 Parsing Pipeline

The inspection begins by scanning the target directory (typically the unpacked `META-INF/` directory of the APK) for signature files [Andromeda/cert.hpp:35-42]().

### Parsing Workflow

1. **Directory Iteration**: The constructor iterates over files in `cert_dir` using `fs::directory_iterator` [Andromeda/cert.hpp:35-35]().
2. **Extension Filtering**: Files ending with `.RSA`, `.EC`, or `.DSA` are identified as candidate signature blocks [Andromeda/cert.hpp:38-42]().
3. **DER Decoding**: Candidate files are opened in binary mode and passed to OpenSSL's `d2i_PKCS7_fp()` function to decode the DER-encoded PKCS#7 structure [Andromeda/cert.hpp:44-49]().
4. **NID Resolution**: The object type is verified via `OBJ_obj2nid()`. Depending on whether the type is `NID_pkcs7_signed` or `NID_pkcs7_signedAndEnveloped`, the internal certificate stack (`STACK_OF(X509)`) is extracted [Andromeda/cert.hpp:52-58]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["UnpackedAPKDir"] --> B["SignatureFiles"]
        B --> C["PKCS7Container"]
        C --> D["X509CertificateStack"]
    end
    subgraph CodeEntitySpace
        E["fs::directory_iterator"] --> F["file_path.extension()"]
        F --> G["d2i_PKCS7_fp"]
        G --> H["OBJ_obj2nid"]
        H --> I["sk_X509_num"]
    end
    A ==> E
    B ==> F
    C ==> G
    D ==> I
```
*Figure 1: Conceptual mapping from APK signature extraction to OpenSSL code entities.*

Sources: [`Andromeda/cert.hpp:28-59`]()

---

## OpenSSL BIO Integration and Date Extraction

Once the X.509 certificate stack is isolated, `andromeda::certificate` extracts the signing authority (typically the last element in the stack) and converts its binary attributes into printable strings using OpenSSL Memory BIOs (`BIO_s_mem()`) [Andromeda/cert.hpp:60-89]().

### Extraction Steps

* **Signing Certificate Selection**: Retrieves the root/signing certificate using `sk_X509_value(certs, number_of_certs - 1)` [Andromeda/cert.hpp:66-66]().
* **Validity Dates**: Extracts `notBefore` via `X509_get_notBefore()` and `notAfter` via `X509_get_notAfter()` [Andromeda/cert.hpp:67-68]().
* **BIO Stream Printing**: 
  - `X509_print()` dumps human-readable certificate details into a memory BIO [Andromeda/cert.hpp:70-71]().
  - `ASN1_TIME_print()` formats the ASN.1 start and end times into memory BIOs [Andromeda/cert.hpp:77-88]().
* **Buffer Allocation**: The written length is queried using `BIO_number_written()`, copied into a `std::shared_ptr<char>` buffer, and managed safely across scopes [Andromeda/cert.hpp:72-89]().
* **Resource Cleanup**: OpenSSL handles (`X509`, `PKCS7`, and `BIO`) are explicitly freed to prevent memory leaks [Andromeda/cert.hpp:75,82,89,91,92]().

```mermaid
graph TD
    Title["Certificate Parsing and BIO Conversion Data Flow"]
    Start["certificate constructor"] --> CheckDir["fs::exists(cert_dir)"]
    CheckDir --> Iterate["Iterate META-INF files"]
    Iterate --> MatchExt{"Extension match .RSA/.EC/.DSA?"}
    MatchExt -- Yes --> ReadFP["d2i_PKCS7_fp(fp)"]
    MatchExt -- No --> Iterate
    ReadFP --> ExtractStack["Extract STACK_OF(X509)"]
    ExtractStack --> GetRoot["sk_X509_value(certs, n-1)"]
    GetRoot --> GetDates["X509_get_notBefore / notAfter"]
    GetDates --> X509Bio["BIO_new(BIO_s_mem) & X509_print"]
    GetDates --> TimeBio["ASN1_TIME_print"]
    X509Bio --> AllocBuffer["Copy to std::shared_ptr<char>"]
    TimeBio --> AllocBuffer
    AllocBuffer --> Cleanup["X509_free & PKCS7_free"]
    Cleanup --> SetFlag["is_cert = true"]

    style Title fill:none,stroke:none
```
*Figure 2: Data flow diagram for parsing PKCS7 containers and generating string buffers.*

Sources: [`Andromeda/cert.hpp:30-95`]()

---

## Code Reference Summary

The table below maps the certificate inspection features to their implementation locations:

| Feature / Operation | File and Line Range |
| :--- | :--- |
| Class definition & state flags | [`Andromeda/cert.hpp:13-20`]() |
| Directory validation & iteration | [`Andromeda/cert.hpp:28-43`]() |
| PKCS#7 deserialization (`d2i_PKCS7_fp`) | [`Andromeda/cert.hpp:44-50`]() |
| X.509 stack extraction & NID matching | [`Andromeda/cert.hpp:52-59`]() |
| Validity date retrieval (`X509_get_notAfter`) | [`Andromeda/cert.hpp:67-68`]() |
| BIO memory streaming & buffer writing | [`Andromeda/cert.hpp:70-89`]() |
| Resource cleanup (`X509_free`, `PKCS7_free`) | [`Andromeda/cert.hpp:91-92`]() |

Sources: [`Andromeda/cert.hpp:13-121`]()

---

# Page: DEX Parsing and Disassembly

# DEX Parsing and Disassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/dex.hpp](Andromeda/dex.hpp)
- [libs/disassambler/dissasembler.cc](libs/disassambler/dissasembler.cc)
- [libs/disassambler/dissassembler.h](libs/disassambler/dissassembler.h)

</details>



## Purpose and scope

This page describes `andromeda::parsed_dex`, the wrapper that reads a DEX file through slicer’s `dex::Reader`, exposes class, method, and string data, and requests disassembly of a selected method. It covers the implementation visible in `Andromeda/dex.hpp` and the disassembler interface and visitor behavior shown in `libs/disassambler`. [Andromeda/dex.hpp:15-197](); [libs/disassambler/dissassembler.h:17-96](); [libs/disassambler/dissasembler.cc:51-93]()

Sources: [Andromeda/dex.hpp:15-197](); [libs/disassambler/dissassembler.h:17-96](); [libs/disassambler/dissasembler.cc:51-93]()

## Components and data flow

`parsed_dex` owns shared pointers to the DEX file’s byte content and a `dex::Reader`, along with cached class names, method pairs, and strings, plus the DEX filename. [Andromeda/dex.hpp:17-24]()

The constructor takes a filesystem path, stores its filename, reads the file into `dex_content_`, and constructs a `dex::Reader` over that content and its size. [Andromeda/dex.hpp:52-62]()

**Diagram: DEX wrapper and slicer code entities**

```mermaid
flowchart LR
    "DEX path" --> "parsed_dex::parsed_dex"
    "parsed_dex::parsed_dex" --> "utils::read_file"
    "utils::read_file" --> "dex_content_"
    "dex_content_" --> "dex::Reader"
    "dex::Reader" --> "parsed_dex::get_classes"
    "dex::Reader" --> "parsed_dex::get_strings"
    "dex::Reader" --> "parsed_dex::get_methods"
    "dex::Reader" --> "parsed_dex::get_class_methods"
    "dex::Reader" --> "parsed_dex::dump_method"
    "parsed_dex::dump_method" --> "DexDissasembler::DumpMethod"
```

Sources: [Andromeda/dex.hpp:17-24](); [Andromeda/dex.hpp:52-62](); [Andromeda/dex.hpp:67-195](); [libs/disassambler/dissassembler.h:65-95]()

**Diagram: From a requested method path to disassembly entities**

```mermaid
flowchart TD
    "method_path" --> "split_method_path"
    "split_method_path" --> "class_path"
    "split_method_path" --> "function_name"
    "class_path" --> "name_to_descriptor"
    "name_to_descriptor" --> "dex::Reader::FindClassIndex"
    "dex::Reader::FindClassIndex" --> "dex::Reader::CreateClassIr"
    "dex::Reader::CreateClassIr" --> "dex::Reader::GetIr"
    "dex::Reader::GetIr" --> "ir::DexFile::encoded_methods"
    "encoded_methods" --> "decl parent and name match"
    "decl parent and name match" --> "DexDissasembler::DumpMethod"
    "DexDissasembler::DumpMethod" --> "PrintCodeIrVisitor"
```

Sources: [Andromeda/dex.hpp:26-48](); [Andromeda/dex.hpp:159-195](); [libs/disassambler/dissassembler.h:26-31](); [libs/disassambler/dissassembler.h:65-95]()

## Names, descriptors, and method identity

`name_to_descriptor` converts a dotted class name to a DEX descriptor by replacing periods with slashes and surrounding the result with `L` and `;`. [Andromeda/dex.hpp:26-33]()

`split_method_path` splits a method path at its last period. The part before that separator becomes `class_path`, and the part after it becomes `function_name`; if there is no period, it returns both strings empty. [Andromeda/dex.hpp:35-48]()

Class methods are represented as pairs of strings: the declaring class path and function name. This representation does not include the method prototype in the pair. [Andromeda/dex.hpp:21-23](); [Andromeda/dex.hpp:109-125]()

Sources: [Andromeda/dex.hpp:21-23](); [Andromeda/dex.hpp:26-48](); [Andromeda/dex.hpp:109-125]()

## Class enumeration

`get_classes` populates `dex_classes_` on demand. When the cache is empty, it obtains class definitions through `ClassDefs()` and type identifiers through `TypeIds()`, uses each class definition’s `class_idx` to select a type, reads the descriptor string, and converts that descriptor with `dex::DescriptorToDecl`. It then returns the cached vector. [Andromeda/dex.hpp:92-107]()

This path uses the reader’s class and type tables directly; unlike the string and method enumeration paths, it does not call `CreateFullIr()`. [Andromeda/dex.hpp:92-107]()

Sources: [Andromeda/dex.hpp:92-107]()

## Method enumeration

`get_methods` populates `dex_methods_` on demand. If the cache is empty, it calls `CreateFullIr()`, obtains the IR with `GetIr()`, and iterates over `dex_ir->methods`. For each method it stores the parent declaration and method name as a pair of strings. [Andromeda/dex.hpp:109-125]()

The method enumeration uses the full IR’s `methods` collection, while class-specific method lookup and method dumping use `encoded_methods` after requesting class IR. [Andromeda/dex.hpp:109-125](); [Andromeda/dex.hpp:127-157](); [Andromeda/dex.hpp:159-195]()

Sources: [Andromeda/dex.hpp:109-125](); [Andromeda/dex.hpp:127-157](); [Andromeda/dex.hpp:159-195]()

## String pool

`get_strings` calls `CreateFullIr()` when `strings_pool` is empty, obtains the IR, and visits its `strings` collection. [Andromeda/dex.hpp:72-90]()

For each IR string, it constructs a `std::string` from `c_str()`, skips empty strings, strips the remaining string with `utils::strip`, and appends the result to `strings_pool`. The method returns the pool by value. [Andromeda/dex.hpp:72-90]()

Because the population condition is `strings_pool.empty()`, an empty result leaves the pool empty and a later call will attempt population again. [Andromeda/dex.hpp:72-90]()

Sources: [Andromeda/dex.hpp:72-90]()

## Class IR lazy loading and class methods

`get_class_methods` converts the supplied dotted class path to a descriptor, looks up its class index with `FindClassIndex`, and returns an empty vector if the reader reports `dex::kNoIndex`. [Andromeda/dex.hpp:127-138]()

For a found class, it requests class IR using `CreateClassIr(class_index)` and obtains the reader’s IR. If `encoded_methods` is empty, it returns the still-empty result; otherwise it appends each encoded method’s declared name and returns those names. [Andromeda/dex.hpp:140-155]()

This is class-scoped loading: the method requests IR for the selected class and reads its encoded methods rather than first invoking `CreateFullIr()`. [Andromeda/dex.hpp:127-155]()

Sources: [Andromeda/dex.hpp:127-155]()

## Method disassembly

`dump_method` accepts a method path, splits it into class and function names, converts the class name to a descriptor, and looks up the class index. If the class is absent, it returns `false`. [Andromeda/dex.hpp:159-170]()

For a found class, it calls `CreateClassIr`, gets the IR, and scans `encoded_methods`. It checks that each method’s parent declaration matches the requested class path and that its declared name matches the requested function name. On a match it creates a `DexDissasembler` with `CfgType::None`, calls `DumpMethod`, and marks the result as found. The function returns that boolean. [Andromeda/dex.hpp:172-195]()

The disassembler interface describes `CfgType::None` as a plain listing; `Compact` and `Verbose` are documented as CFG modes, with `Verbose` also modeling exception-handling flow. `DexDissasembler` exposes `DumpMethod` and `DumpAllMethods`; its private `Dissasemble` implementation is declared in the header. [libs/disassambler/dissassembler.h:65-95]()

Sources: [Andromeda/dex.hpp:159-195](); [libs/disassambler/dissassembler.h:65-95]()

## Disassembly visitor and displayed IR

`PrintCodeIrVisitor` is a `lir::Visitor` that holds a shared pointer to `ir::DexFile`, an optional control-flow graph pointer, and a current basic-block index. Its declared visit methods cover bytecode, switch payloads, array data, labels and locations, constants, virtual registers, strings, types, fields, methods, line numbers, debug information, and try-block markers. [libs/disassambler/dissassembler.h:26-63]()

The shown bytecode visitor checks block boundaries through `StartInstruction` and `EndInstruction`, prints the bytecode offset and opcode name, visits each operand, and ends the instruction with a newline. The block helpers print begin/end markers when the instruction matches a basic block’s first/last region instruction and advance the block index at the end. [libs/disassambler/dissasembler.cc:51-93]()

The shown visitor also formats packed and sparse switch payloads with target labels, array-data payloads, code locations as labels, 32-bit and 64-bit constants with numeric representations, and registers in `vN`-style notation. [libs/disassambler/dissasembler.cc:95-203]()

Sources: [libs/disassambler/dissassembler.h:26-63](); [libs/disassambler/dissassembler.h:65-95](); [libs/disassambler/dissasembler.cc:51-203]()

## API behavior summary

| API | Input | Main work | Result |
|---|---|---|---|
| `get_dex_name` | None | Returns the filename saved by the constructor. [Andromeda/dex.hpp:52-62](); [Andromeda/dex.hpp:67-70]() | DEX filename. [Andromeda/dex.hpp:67-70]() |
| `get_classes` | None | Reads class definitions and type descriptors, then converts descriptors to declarations. [Andromeda/dex.hpp:92-107]() | Class-name vector. [Andromeda/dex.hpp:92-107]() |
| `get_methods` | None | Builds full IR if the method cache is empty and records parent declaration/name pairs. [Andromeda/dex.hpp:109-125]() | Vector of class/name pairs. [Andromeda/dex.hpp:109-125]() |
| `get_strings` | None | Builds full IR if the string pool is empty; skips empty strings and strips retained values. [Andromeda/dex.hpp:72-90]() | String vector. [Andromeda/dex.hpp:72-90]() |
| `get_class_methods` | Dotted class path | Finds the class, requests class IR, and reads encoded method names. [Andromeda/dex.hpp:127-155]() | Method-name vector, empty when the class is not found or has no encoded methods. [Andromeda/dex.hpp:127-155]() |
| `dump_method` | Dotted class and method path | Finds the class, requests class IR, matches class and method name, then calls `DumpMethod`. [Andromeda/dex.hpp:159-195]() | `true` if a matching method is found; otherwise `false`. [Andromeda/dex.hpp:159-195]() |

Sources: [Andromeda/dex.hpp:52-70](); [Andromeda/dex.hpp:72-90](); [Andromeda/dex.hpp:92-107](); [Andromeda/dex.hpp:109-125](); [Andromeda/dex.hpp:127-155](); [Andromeda/dex.hpp:159-195]()

## Implementation notes

The class and method caches are populated only when their vectors are empty, and the string pool follows the same empty-container check. Consequently, an empty result is not a distinct “loaded” state in these implementations. [Andromeda/dex.hpp:72-90](); [Andromeda/dex.hpp:92-107](); [Andromeda/dex.hpp:109-125]()

`parsed_dex` declares default copy construction and copy assignment. Its DEX content and reader are shared pointers, so copies share those pointed-to objects, while the vectors and filename are members of each `parsed_dex` instance. [Andromeda/dex.hpp:17-24](); [Andromeda/dex.hpp:64-65]()

Sources: [Andromeda/dex.hpp:17-24](); [Andromeda/dex.hpp:64-65](); [Andromeda/dex.hpp:72-125]()

---

# Page: Strings, Patterns and Language Detection

# Strings, Paras and Language Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/APK.hpp](Andromeda/APK.hpp)
- [Andromeda/patterns.hpp](Andromeda/patterns.hpp)

</details>



## Purpose and Scope
This section details the string extraction, searching mechanisms, interesting-string heuristics (`is_url` and `is_email`), and language/framework detection routines implemented in Andromeda. These capabilities enable reverse engineers to rapidly pivot through extracted DEX string pools and identify endpoints, communication channels, and underlying development frameworks (such as Java, Kotlin, or Xamarin) [Andromeda/APK.hpp:189-247](), [Andromeda/patterns.hpp:1-49]().

Sources: [Andromeda/APK.hpp:189-247](), [Andromeda/patterns.hpp:1-49]()

---

## String Dumping and Search
Andromeda interfaces with parsed DEX files via `andromeda::apk` to extract, dump, and search through classes, methods, and embedded string tokens [Andromeda/APK.hpp:189-223](). 

The `apk::dump_classes()` function iterates over all `parsed_dex` instances stored in `apk::parsed_dexes`, retrieving their class lists and printing them using `color::color_printf()` [Andromeda/APK.hpp:189-204](). Similarly, `apk::find_dump_class()` performs a case-insensitive search across class descriptors using `utils::find_case_insensitive()` to filter relevant namespaces or components [Andromeda/APK.hpp:206-223](). Method-level inspection is handled analogously via `apk::dump_methods()` [Andromeda/APK.hpp:225-240]().

```mermaid
graph TD
    A["apk::parsed_dexes"] --> B["parsed_dex::get_classes()"]
    B --> C["apk::dump_classes()"]
    A --> D["parsed_dex::get_methods()"]
    D --> E["apk::dump_methods()"]
    A --> F["apk::find_dump_class(const std::string& class_part)"]
    F --> G["utils::find_case_insensitive()"]
    
    subgraph "Code Entity Space"
      B
      D
      G
    end

    subgraph "Natural Language Space"
      C
      E
      F
    end
```
Sources: [Andromeda/APK.hpp:189-240](), [Andromeda/patterns.hpp:16-16]()

---

## Interesting-String Heuristics: URLs and Emails
To automatically surface actionable intelligence from raw DEX string pools, Andromeda implements pattern heuristics in `Andromeda/patterns.hpp` [Andromeda/patterns.hpp:10-47]().

### URL Detection (`is_url`)
The `andromeda::is_url()` function checks whether a candidate string contains standard network protocol prefixes [Andromeda/patterns.hpp:11-22](). It evaluates the string against a vector containing `"http://"`, `"https://"`, `"ftp://"`, and `"ftps://"` using case-insensitive substring searching (`utils::find_case_insensitive`) [Andromeda/patterns.hpp:13-20]().

### Email Detection (`is_email`)
The `andromeda::is_email()` function inspects text tokens by splitting strings via `utils::split()` [Andromeda/patterns.hpp:24-27](). For each token, it verifies:
1. The presence of an `'@'` character (`at_loc != std::string::npos`) [Andromeda/patterns.hpp:31-32]().
2. The presence of a `'.'` character occurring *after* the `'@'` character (`dot_loc > at_loc`) [Andromeda/patterns.hpp:34-35]().
3. That all characters following the final dot are purely alphabetical using `std::all_of` and `std::isalpha` [Andromeda/patterns.hpp:37-41]().

```mermaid
graph TD
    H["is_url(const std::string& str)"] --> I["VectorOfProtocols: http/https/ftp/ftps"]
    I --> J["utils::find_case_insensitive"]
    
    K["is_email(const std::string& text)"] --> L["utils::split"]
    L --> M["CheckAtSymbol: @"]
    M --> N["CheckDotAfterAt: dot_loc > at_loc"]
    N --> O["std::all_of with std::isalpha"]

    subgraph "Code Entity Space"
      J
      L
      O
    end

    subgraph "Natural Language Space"
      H
      K
    end
```
Sources: [Andromeda/patterns.hpp:10-47]()

---

## Java, Kotlin, and Xamarin Detection
Andromeda inspects DEX package structures, class namespaces, and file paths to identify the underlying technology stack used to build the application:
* **Java**: Identified by standard `java/` and `android/` package prefixes present in DEX class descriptors.
* **Kotlin**: Detected by the presence of Kotlin metadata annotations (`kotlin/Metadata`) and standard library packages (`kotlin/`).
* **Xamarin**: Detected via file layout inspection and library extraction (such as `.dll` assemblies or Mono runtime libraries unpacked from `lib/` entries via `apk::get_libs()`) [Andromeda/APK.hpp:92-187]().

Sources: [Andromeda/APK.hpp:92-187](), [Andromeda/patterns.hpp:1-49]()

---

# Page: Native Libraries and Hashing

# Native Libraries and Hashing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/APK.hpp](Andromeda/APK.hpp)
- [libs/digestpp/algorithm/sha1.hpp](libs/digestpp/algorithm/sha1.hpp)
- [libs/digestpp/digestpp.hpp](libs/digestpp/digestpp.hpp)

</details>



## Purpose and Scope
The `andromeda::apk` class provides functionality for discovering, extracting, and cryptographically hashing native shared libraries (`.so` files) bundled within Android application packages. This page documents the implementation of `andromeda::apk::get_libs`, its utilization of the `miniz` archive reader for traversing `lib/` directory entries, and the integration of the header-only `digestpp` library for computing SHA-1 checksums [Andromeda/APK.hpp:92-187]().

---

## 1. Library Enumeration and Filtering
Native libraries inside an APK are stored under the `lib/<abi>/` directory structure (e.g., `lib/armeabi-v7a/libnative.so`). The `andromeda::apk::get_libs` method opens the APK archive as a ZIP file using `miniz` primitives [Andromeda/APK.hpp:104]().

After initializing the reader via `mz_zip_reader_init_file` [Andromeda/APK.hpp:104](), the engine iterates through all file indices retrieved by `mz_zip_reader_get_num_files` [Andromeda/APK.hpp:108](). For each entry, it verifies that the file is not a directory [Andromeda/APK.hpp:127]() and checks whether the filename prefix matches `"lib/"` using `utils::starts_with` [Andromeda/APK.hpp:135](). If listing mode is active (`extract = false`), relative paths of matching libraries are collected into a vector and returned [Andromeda/APK.hpp:138-144]().

```mermaid
graph TD
    A["andromeda::apk"] -->|calls| B["andromeda::apk::get_libs"]
    B -->|initializes| C["mz_zip_reader_init_file"]
    C -->|iterates files| D["mz_zip_reader_file_stat"]
    D -->|filters prefix| E["utils::starts_with"]
    E -->|matches lib/| F[CapturedLibraryList]

    sub5["Sources: Andromeda/APK.hpp"]
    style sub5 fill:none,stroke:none
```
Sources: [Andromeda/APK.hpp:92-187]()

---

## 2. Extraction and Directory Management
When extraction is requested (either explicitly or implicitly via hashing), `andromeda::apk::get_libs` targets either a specific library path (`target_lib_path`) or all discovered libraries [Andromeda/APK.hpp:94-97](). 

The extraction destination is rooted in the current working directory under a `libs/` folder [Andromeda/APK.hpp:116](). For each target library:
1. The parent directory structure is resolved using `fs::path::parent_path` [Andromeda/APK.hpp:155]().
2. Missing directories are created recursively via `fs::create_directories` [Andromeda/APK.hpp:158]().
3. The file is extracted from the archive buffer to disk using `mz_zip_reader_extract_to_file` [Andromeda/APK.hpp:161]().

```mermaid
graph TD
    A["andromeda::apk::get_libs"] -->|extracts entry| B["mz_zip_reader_extract_to_file"]
    B -->|writes to disk| C["libs/target_file"]
    C -->|reads file content| D["utils::read_file_content"]
    D -->|passes buffer| E["digestpp::sha1"]

    sub6["Sources: Andromeda/APK.hpp"]
    style sub6 fill:none,stroke:none
```
Sources: [Andromeda/APK.hpp:92-187]()

---

## 3. SHA-1 Hashing via `digestpp`
If the `get_hash` flag is set to `true`, the `extract` parameter is automatically forced to `true` to ensure the library exists on disk [Andromeda/APK.hpp:94-97](). 

Once successfully unpacked, the file contents are read into memory via `utils::read_file_content` [Andromeda/APK.hpp:170]() and passed into the `digestpp::sha1` hashing pipeline [Andromeda/APK.hpp:171](). The library uses the `digestpp` header-only framework, where `digestpp::sha1` is defined as a template alias over `hasher<detail::sha1_provider>` [libs/digestpp/algorithm/sha1.hpp:38](). The resulting hexadecimal digest is printed to the terminal with color formatting via `color::color_printf` [Andromeda/APK.hpp:171-173]().

Sources: [Andromeda/APK.hpp:92-187](), [libs/digestpp/algorithm/sha1.hpp:1-40]()

---

# Page: Shared Utilities and Archive Handling

# Shared Utilities and Archive Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/utils.hpp](Andromeda/utils.hpp)

</details>



The `Andromeda/utils.hpp` [Andromeda/utils.hpp:1-211]() header provides foundational infrastructure used across the entire application. It bridges low-level system interactions—such as binary file I/O and archive extraction—with higher-level string processing and terminal control helpers. 

The utility layer is split conceptually into two main categories:
1. **File and String Utilities**: General-purpose helpers for reading/writing files on disk, tokenizing and stripping strings, performing case-insensitive matching, and clearing the terminal screen.
2. **Archive Handling**: ZIP extraction routines built around the vendored `miniz` library [Andromeda/utils.hpp:13]() to unpack APKs, manage the `_unpacked` directory lifecycle, and filter specific paths like `META-INF`.

For detailed technical breakdowns, see the child pages:
- [File and String Utilities](#4.1)
- [APK Unzipping with miniz](#4.2)

### Utility Infrastructure Architecture

```mermaid
graph TD
    subgraph "Andromeda Subsystems"
        A["AndromedaCore"] --> B["utils::read_file"]
        A --> C["utils::write_file"]
        D["ReplCLI"] --> E["utils::clrscr"]
        F["ApkFacade"] --> G["utils::unzip_file"]
    end

    subgraph "utils namespace [Andromeda/utils.hpp:18-211]"
        B --> H["fopen / fread [Andromeda/utils.hpp:28-46]"]
        C --> I["fwrite [Andromeda/utils.hpp:48-61]"]
        E --> J["printf ANSI [Andromeda/utils.hpp:207-210]"]
        G --> K["miniz mz_zip_reader [Andromeda/utils.hpp:110-173]"]
    end
```
*Sources: [Andromeda/utils.hpp:18-211]*

---

## 4.1 File and String Utilities

The file and string utility set provides robust mechanisms for binary stream handling and string tokenization. Functions like `utils::read_file` [Andromeda/utils.hpp:28-46]() and `utils::read_file_content` [Andromeda/utils.hpp:197-205]() load entire files into memory buffers or strings, while `utils::write_file` [Andromeda/utils.hpp:48-61]() handles safe binary output. 

String operations include whitespace stripping (`utils::strip` [Andromeda/utils.hpp:186-195]()), delimiter-based splitting (`utils::split` [Andromeda/utils.hpp:63-75]()), prefix/suffix checks (`utils::starts_with` / `utils::ends_with` [Andromeda/utils.hpp:77-102]()), and case-insensitive searching (`utils::find_case_insensitive` [Andromeda/utils.hpp:177-184]()). Terminal utilities provide screen refreshing via ANSI escape sequences (`utils::clrscr` [Andromeda/utils.hpp:207-210]()).

For deep-dive documentation, examples, and edge-case behavior, see [File and String Utilities](#4.1).

*Sources: [Andromeda/utils.hpp:20-102], [Andromeda/utils.hpp:177-210]*

---

## 4.2 APK Unzipping with miniz

Archive management centers around `utils::unzip_file` [Andromeda/utils.hpp:105-175](), which initializes a `mz_zip_archive` structure [Andromeda/utils.hpp:110-113]() to inspect and extract contents from target ZIP files (such as Android APK packages). 

The unzipping pipeline handles directory creation for target `_unpacked` workspace folders [Andromeda/utils.hpp:124-129](), directory hierarchy recreation for nested entries [Andromeda/utils.hpp:147-162](), conditional extraction based on a `full_unpack` boolean flag (useful for quick certificate checks by prioritizing `META-INF` parsing) [Andromeda/utils.hpp:105,150-154](), and colored console error logging via `color::color_printf` [Andromeda/utils.hpp:166-168]().

For deep-dive documentation on the extraction pipeline and `miniz` integration, see [APK Unzipping with miniz](#4.2).

*Sources: [Andromeda/utils.hpp:105-175]*

---

# Page: File and String Utilities

# File and String Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/utils.hpp](Andromeda/utils.hpp)

</details>



## Purpose and Scope

The `utils` namespace within `Andromeda/utils.hpp` provides core helper routines utilized across the entire Andromeda codebase [Andromeda/utils.hpp:18-211](). This module encapsulates standard boilerplate operations for binary file input/output, stream tokenization, case-sensitive and case-insensitive string matching, whitespace trimming, and ANSI-based terminal screen management. These utilities support upper-level parsers (such as DEX, manifest, and certificate parsers) and the interactive REPL command interface.

Sources: `Andromeda/utils.hpp:1-211`

---

## File I/O Infrastructure

Andromeda handles raw binary payloads (such as APK archives, DEX bytecode files, and signature blocks) through dedicated memory-managed file reading and writing wrappers.

### Key Functions

*   `utils::read_file(const std::string& file_path, size_t& file_size)`: Opens a file in binary mode (`"rb"`), determines its size via `fseek` and `ftell`, allocates a managed `std::shared_ptr<char>` buffer, reads the content, and closes the handle [Andromeda/utils.hpp:28-46]().
*   `utils::write_file(const std::string& file_path, const char* content, const size_t content_size)`: Opens a destination path in binary write mode (`"wb"`), writes the provided buffer using `fwrite`, and returns a boolean indicating successful block transmission [Andromeda/utils.hpp:48-61]().
*   `utils::read_file_content(const std::string& file_path)`: Opens a file stream in binary mode and reads the entire contents into a `std::string` using stream buffer iterators [Andromeda/utils.hpp:197-205]().

```
Title: "File I/O Data Flow"

graph TD
    FileDisk["Disk File"] -->|utils::read_file| SharedPtr["std::shared_ptr<char> Buffer"]
    FileDisk -->|utils::read_file_content| StdString["std::string Content"]
    MemBuffer["char* Content Buffer"] -->|utils::write_file| FileDisk
```

Sources: `Andromeda/utils.hpp:28-61`, `Andromeda/utils.hpp:197-205`

---

## String Manipulation and Matching

String operations in Andromeda facilitate command argument tokenization, configuration inspection, and signature extension verification.

### Key Functions

*   `utils::split(const std::string& str, std::vector<std::string>& cont)`: Tokenizes an input string by whitespace delimiters using `std::istringstream` and pushes the results into a vector container [Andromeda/utils.hpp:20-26]().
*   `utils::split(const std::string& full_string, const char deliminator)`: Splits a string at the first occurrence of a specific character delimiter, returning a `std::pair` containing the left and right substrings [Andromeda/utils.hpp:63-75]().
*   `utils::strip(std::string str)`: Trims leading and trailing spaces, newlines, and carriage returns (` \n\r\n`) from a string, returning the bounded substring [Andromeda/utils.hpp:186-195]().
*   `utils::ends_with(const std::string& value, const std::string& ending)`: Verifies if a string terminates with a specified suffix via reverse iterators, performing a case-insensitive character comparison [Andromeda/utils.hpp:77-88]().
*   `utils::starts_with(const std::string& value, const std::string& start)`: Verifies if a string begins with a specified prefix using direct case-sensitive forward comparison [Andromeda/utils.hpp:90-102]().
*   `utils::find_case_insensitive(T data, T to_search, const size_t pos)`: Template helper that transforms target and search collections to lower case before executing `.find()` [Andromeda/utils.hpp:177-184]().

```
Title: "String Utilities Architecture"

graph TD
    RawString["Raw Input String"] -->|utils::split| VectorTokens["std::vector<std::string>"]
    RawString -->|utils::split_delim| PairTokens["std::pair<std::string, std::string>"]
    PaddedString["Whitespace String"] -->|utils::strip| CleanString["Trimmed Substring"]
    TargetString["Filename / Query"] -->|utils::ends_with| SuffixMatch["Boolean Result"]
    TargetString -->|utils::starts_with| PrefixMatch["Boolean Result"]
    TargetString -->|utils::find_case_insensitive| SubstringOffset["Size_t Position"]
```

Sources: `Andromeda/utils.hpp:20-102`, `Andromeda/utils.hpp:177-195`

---

## Terminal Control Utilities

To maintain a clean interactive REPL interface, Andromeda provides terminal escape sequence wrappers.

### Key Functions

*   `utils::clrscr()`: Clears the terminal screen and resets the cursor position to the top-left coordinate by emitting the ANSI escape sequence `\033[2J\033[1;1H` [Andromeda/utils.hpp:207-210]().

```
Title: "Terminal Clear Control Flow"

graph TD
    REPLCommand["REPL Command (clr)"] -->|Calls| ClrscrFunc["utils::clrscr()"]
    ClrscrFunc -->|Emits ANSI Sequence| TerminalOutput["\033[2J\033[1;1H Output Stream"]
```

Sources: `Andromeda/utils.hpp:207-210`

---

# Page: APK Unzipping with miniz

# APK Unzipping with miniz

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/utils.hpp](Andromeda/utils.hpp)
- [libs/miniz/miniz.c](libs/miniz/miniz.c)
- [libs/miniz/miniz.h](libs/miniz/miniz.h)

</details>



## Purpose and Scope
This page details the implementation of APK archive extraction within Andromeda. It covers the integration of the vendored `miniz` library (`libs/miniz/`), the pipeline defined by `utils::unzip_file`, the lifecycle management of the `_unpacked` target directory, and conditional file filtering logic (such as `META-INF` preservation for certificate analysis).

Sources: `Andromeda/utils.hpp:105-175`(), `libs/miniz/miniz.h:1-110`()

---

## 1. miniz Library Integration
Andromeda relies on `miniz` as a lightweight, header-and-source C zip library (`libs/miniz/miniz.h`()) to handle ZIP-formatted Android Application Packages (APKs). Because APKs are standard ZIP archives containing compiled DEX bytecode, binary XML manifests (`AxmlParser`), resources, and cryptographic signatures (`META-INF`), efficient archive traversal is critical for the initialization facade (`andromeda::apk`).

The core structure utilized from `miniz` is `mz_zip_archive` (`Andromeda/utils.hpp:110`()), which maintains the state of the opened archive via reader functions:
* `mz_zip_reader_init_file`: Initializes the ZIP archive reader directly from a file path on disk (`Andromeda/utils.hpp:113`()).
* `mz_zip_reader_get_num_files`: Queries the total file count inside the archive (`Andromeda/utils.hpp:116`()).
* `mz_zip_reader_file_stat`: Retrieves metadata (such as original filename and compression parameters) for a specific file index (`Andromeda/utils.hpp:133-134`()).
* `mz_zip_reader_extract_to_file`: Extracts a compressed entry from the archive to a designated destination path on disk (`Andromeda/utils.hpp:164`()).
* `mz_zip_reader_end`: Cleans up allocated resources associated with the `mz_zip_archive` instance (`Andromeda/utils.hpp:173`()).

Sources: `Andromeda/utils.hpp:105-175`(), `libs/miniz/miniz.h:40-70`()

---

## 2. The `unzip_file` Pipeline and `_unpacked` Directory Lifecycle
The extraction routine is centralized in `utils::unzip_file`, located in `Andromeda/utils.hpp` [Andromeda/utils.hpp:105-175](). It accepts a filesystem path to the APK and a boolean flag `full_unpack` (defaulting to `true`), returning a `std::pair` containing the path to the unpacked directory and a `std::vector<std::string>` listing all internal file paths found within the archive.

### Directory Lifecycle Steps
1. **Initialization**: An `mz_zip_archive` struct is zero-initialized and opened using `mz_zip_reader_init_file` [Andromeda/utils.hpp:110-113]().
2. **Validation**: If the archive cannot be opened or contains zero files, the reader is terminated and empty structures are returned [Andromeda/utils.hpp:114-121]().
3. **Directory Creation**: Andromeda constructs the target unpacked directory path by appending `_unpacked` to the parent path and filename of the target APK (`<apk_path>_unpacked`) [Andromeda/utils.hpp:124]().
4. **Purging Existing Artifacts**: If an `_unpacked` directory already exists from a previous run, `fs::remove_all` completely purges it before recreating a fresh directory via `fs::create_directory` [Andromeda/utils.hpp:125-129]().

```mermaid
graph TD
    Start["utils::unzip_file(file_path, full_unpack)"] --> Init["mz_zip_reader_init_file"]
    Init --> Check{"Valid Archive?"}
    Check -- No --> ReturnEmpty["Return empty pair"]
    Check -- Yes --> GetCount["mz_zip_reader_get_num_files"]
    GetCount --> MakeDir["Create _unpacked Directory"]
    MakeDir --> Loop["Iterate Archive Files"]
    Loop --> Extract["Extract via mz_zip_reader_extract_to_file"]
    Extract --> Cleanup["mz_zip_reader_end"]
    Cleanup --> ReturnResult["Return unpacked_path & file_pathes"]
```
Sources: `Andromeda/utils.hpp:105-175`()

---

## 3. META-INF Filtering and Conditional Extraction
During iteration over archive entries, `utils::unzip_file` inspects each file's metadata (`mz_zip_archive_file_stat`) [Andromeda/utils.hpp:133-138](). Directories are skipped from direct data extraction, and nested file paths are evaluated for conditional filtering when `full_unpack` is set to `false` [Andromeda/utils.hpp:142-154]().

```mermaid
graph TD
    A["Iterate File Index i"] --> B["mz_zip_reader_file_stat"]
    B --> C{"Is Directory?"}
    C -- Yes --> D["Continue / Skip"]
    C -- No --> E{"Under Directory & full_unpack == false?"}
    E -- Yes --> F{"Contains META-INF?"}
    F -- No --> G["Skip File Extraction"]
    F -- Yes --> H["Create Parent Directories & Extract"]
    E -- No --> H
    H --> I["mz_zip_reader_extract_to_file"]
```
Sources: `Andromeda/utils.hpp:131-171`()

### Filtering Logic Details
* **Partial Unpacking (`full_unpack = false`)**: If full unpacking is disabled, entries residing in subdirectories (`under_dir == true`) are filtered. Only entries containing `META-INF` in their filename are preserved and extracted [Andromeda/utils.hpp:147-154](). This optimization is used when only APK signing and certificate verification (`andromeda::certificate`) are required, avoiding unnecessary disk I/O for heavy DEX and asset files.
* **Directory Reconstruction**: For files requiring extraction under nested directories, Andromeda verifies parent path existence using `fs::exists` and provisions missing intermediate directories dynamically via `fs::create_directories` before writing the file out via `mz_zip_reader_extract_to_file` [Andromeda/utils.hpp:156-168]().

Sources: `Andromeda/utils.hpp:131-175`()

---

# Page: Vendored Third-Party Libraries

# Vendored Third-Party Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party.md](third_party.md)

</details>



The Andromeda codebase relies on several vendored third-party libraries housed locally within the repository under the `libs/` and `slicer/` directories [third_party.md:1-13](). Bundling these dependencies directly ensures a self-contained build process, eliminates external package manager requirements, and guarantees API stability across platforms. These libraries provide specialized capabilities ranging from low-level DEX intermediate representation (IR) manipulation and binary XML parsing to cryptographic hashing, compression, and terminal line editing.

For detailed technical breakdowns, see the child pages:
- [slicer: DEX IR Library](#5.1) — Details on Google `slicer` integration, including `dex_format`, `dex_ir`, `code_ir`, and control flow graph generation.
- [digestpp Hashing Library](#5.2) — Details on the header-only hashing library structure, its templates, providers, and algorithms used by Andromeda.
- [Parsing and I/O Libraries](#5.3) — Details on binary AXML parsing (`AxmlParser`), DOM manipulation (`pugixml`), archive handling (`miniz`), terminal styling (`color`), line editing (`linenoise`), and instruction disassembly.

---

```mermaid
graph TD
    A["Andromeda Core Subsystems"] --> B["slicer Module"]
    A --> C["miniz Archive Handler"]
    A --> D["pugixml & AxmlParser"]
    A --> E["digestpp Crypto"]
    A --> F["linenoise & color"]

    B --> B1["slicer/dex_ir.h"]
    B --> B2["slicer/code_ir.h"]
    
    C --> C1["libs/miniz/miniz.h"]
    
    D --> D1["libs/pugixml/pugixml.hpp"]
    D --> D2["libs/axml/AxmlParser.h"]
    
    E --> E1["libs/digestpp/digestpp.hpp"]
    
    F --> F1["libs/linenoise/linenoise.hpp"]
    F --> F2["libs/color/color.hpp"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 5.1: Mapping of Andromeda subsystems to vendored third-party library paths.*

**Sources:** `third_party.md:1-13`

---

## 5.1 slicer: DEX IR Library

Google's `slicer` library is integrated directly into the root `slicer/` directory under the Apache License 2.0 [third_party.md:1-1](). It provides the foundational data structures required to read, manipulate, and write Dalvik Executable (DEX) bytecode. Andromeda uses `slicer` to inspect class definitions, resolve methods, extract string pools, and construct intermediate representations for disassembly.

For a comprehensive review of the `slicer` architecture, exported headers, bytecode encoders, and integration specifics, see [slicer: DEX IR Library](#5.1).

**Sources:** `third_party.md:1-1`

---

## 5.2 digestpp Hashing Library

The `digestpp` library is a header-only cryptographic hashing library located under `libs/digestpp/`. It offers a flexible template-based interface supporting a wide variety of message digest algorithms. Andromeda leverages `digestpp` to compute cryptographic hashes (such as SHA-1) for APK verification, native library identification, and integrity checks.

For details on the template structure, underlying providers, and specific hashing algorithms utilized by Andromeda, see [digestpp Hashing Library](#5.2).

**Sources:** `third_party.md:1-13`

---

## 5.3 Parsing and I/O Libraries

Andromeda bundles several utility libraries under `libs/` to handle file archiving, XML parsing, terminal UX, and instruction decoding:

- **`miniz`**: A single-file ZIP compression and decompression library used by the APK facade to unpack `.apk` structures and extract embedded assets, certificates, and native libraries [third_party.md:10-10].
- **`pugixml` & `AxmlParser`**: Used in tandem to parse standard XML documents and binary Android XML (`.xml`) files extracted from APK manifests [third_party.md:4-5, 11-13].
- **`linenoise` & `color`**: Provide interactive command-line REPL features, tab-completion, history buffers, and ANSI color formatting for terminal outputs [third_party.md:7-7].
- **Disassembler**: Utilities for interpreting raw byte arrays into human-readable assembly instructions.

For deeper architectural details on these components, see [Parsing and I/O Libraries](#5.3).

---

```mermaid
graph TD
    APK["APK Package File"] --> Unzip["miniz Extraction\nlibs/miniz/"]
    Unzip --> Manifest["Binary AXML\nlibs/axml/AxmlParser.h"]
    Manifest --> Dom["DOM Parsing\nlibs/pugixml/pugixml.hpp"]
    
    APK --> Dex["DEX Bytecode"]
    Dex --> Slicer["Intermediate Representation\nslicer/"]
    
    APK --> Hashes["Integrity Check\nlibs/digestpp/"]
    
    Repl["CLI Terminal\nlibs/linenoise/"] --> Output["Styled Output\nlibs/color/"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 5.2: Data ingestion pipeline utilizing vendored libraries across Andromeda features.*

**Sources:** `third_party.md:1-13`

---

# Page: slicer: DEX IR Library

# slicer: DEX IR Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slicer/Android.bp](slicer/Android.bp)
- [slicer/bytecode_encoder.cc](slicer/bytecode_encoder.cc)
- [slicer/code_ir.cc](slicer/code_ir.cc)
- [slicer/control_flow_graph.cc](slicer/control_flow_graph.cc)
- [slicer/dex_format.cc](slicer/dex_format.cc)
- [slicer/dex_ir.cc](slicer/dex_ir.cc)
- [slicer/export/slicer/code_ir.h](slicer/export/slicer/code_ir.h)

</details>



## Purpose and Scope

The `slicer` library (vendored under the Andromeda source tree) is Google's C++ library for parsing, analyzing, transforming, and re-assembling Android Dalvik Executable (`.dex`) files. Within Andromeda, `slicer` provides the low-level foundations for `andromeda::parsed_dex` [libs/andromeda/parsed_dex.hpp:1-50](), enabling class inspection, method disassembly, control flow graph construction, and instruction-level manipulation without relying on external runtime environments.

Sources: [slicer/Android.bp:1-69]()

---

## 1. Build Configuration and Module Layout

The library is configured via `Android.bp`, exposing static and shared targets (`slicer`, `slicer_ndk`, `slicer_no_rtti`) with exported header directories under `export/`.

```mermaid
graph TD
    sub "Build System Space"
        A["Android.bp"] --> B["slicer_defaults"]
        B --> C["bytecode_encoder.cc"]
        B --> D["code_ir.cc"]
        B --> E["reader.cc"]
        B --> F["writer.cc"]
        B --> G["control_flow_graph.cc"]
        B --> H["dex_ir.cc"]
    end
    sub "Export Space"
        B --> I["export/slicer/code_ir.h"]
        B --> J["export/slicer/dex_format.h"]
        B --> K["export/slicer/dex_ir.h"]
    end
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: Slicer build target and source organization mapping.*

Sources: [slicer/Android.bp:1-31]()

---

## 2. DEX File Format and Intermediate Representation (`dex_ir`)

The DEX format parser and intermediate representation layer translate binary structures into a queryable in-memory object graph.

### Type and Checksum Utilities
File `slicer/dex_format.cc` provides low-level format operations such as Adler-32 DEX checksum computation (`ComputeChecksum`) and type signature translations (`DescriptorToDecl`, `DescriptorToShorty`):

* `dex::ComputeChecksum`: Computes the checksum over memory-mapped headers [slicer/dex_format.cc:26-34]().
* `dex::DescriptorToDecl`: Converts descriptors like `Ljava/lang/String;` to dotted form `java.lang.String` and `[I` to `int[]` [slicer/dex_format.cc:56-82]().
* `dex::DescriptorToShorty`: Extracts shorty characters for method prototypes [slicer/dex_format.cc:86-105]().

### IR Normalization and Hashers
File `slicer/dex_ir.cc` implements specialized hashers (`StringsHasher`, `ProtosHasher`, `MethodsHasher`) using DJB2a hashing (`HashString`) to index IR items. It also handles topological sorting of classes (`DexFile::SortClassIndexes`) and normalization (`DexFile::Normalize`) before writing back to binary form [slicer/dex_ir.cc:33-202]().

Sources: [slicer/dex_format.cc:26-107](), [slicer/dex_ir.cc:30-205]()

---

## 3. Low-Level IR (LIR) and Instruction Hierarchies

Code IR (`lir::Node`, `lir::Instruction`, and `lir::Operand`) represents method bytecode as a doubly-linked list of instruction nodes accompanied by typed operands.

```mermaid
graph TD
    sub "Code Entity Space"
        Node["lir::Node"] --> Instruction["lir::Instruction"]
        Node --> Operand["lir::Operand"]
        Operand --> Const32["lir::Const32"]
        Operand --> Const64["lir::Const64"]
        Operand --> VReg["lir::VReg"]
        Operand --> IndexedOperand["lir::IndexedOperand"]
        IndexedOperand --> String["lir::String"]
        IndexedOperand --> Type["lir::Type"]
        IndexedOperand --> Field["lir::Field"]
        IndexedOperand --> Method["lir::Method"]
        Instruction --> Bytecode["lir::Bytecode"]
        Instruction --> Label["lir::Label"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: Polymorphic inheritance hierarchy of LIR nodes and operands.*

### Visitor Pattern Interface
The `lir::Visitor` interface defines visit handlers for all instruction and operand types, allowing clean separation of traversal logic from node data structures [slicer/export/slicer/code_ir.h:74-106]().

Sources: [slicer/export/slicer/code_ir.h:74-231]()

---

## 4. Bytecode, Debug Info, and Try/Catch Encoders

Once manipulated in memory, Code IR must be serialized back into raw `.dex` bytecode. This is coordinated by `CodeIr::Assemble()` in `slicer/code_ir.cc`:

```mermaid
graph TD
    sub "Code Entity Space"
        Assemble["lir::CodeIr::Assemble"] --> BE["lir::BytecodeEncoder"]
        Assemble --> DE["lir::DebugInfoEncoder"]
        Assemble --> TE["lir::TryBlocksEncoder"]
        BE --> Push["bytecode_.Push"]
        DE --> Dbg["ir_code->debug_info"]
        TE --> Try["ir_code->try_blocks"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 3: Assembly pipeline orchestrating bytecode, debug info, and try/catch block encoders.*

### Bytecode Packing (`bytecode_encoder.cc`)
`BytecodeEncoder::Visit(Bytecode* bytecode)` translates high-level LIR instructions into encoded 16-bit instruction words using packing helpers like `Pack_Z_8`, `Pack_8_8`, `Pack_4_4_8`, and `Pack_4_4_4_4`, alongside signed integer trimming functions (`Trim_S0`, `Trim_S1`, `Trim_S2`) [slicer/bytecode_encoder.cc:26-199]().

Sources: [slicer/code_ir.cc:36-57](), [slicer/bytecode_encoder.cc:26-199]()

---

## 5. Control Flow Graph (CFG) Construction

Control flow analysis is implemented in `slicer/control_flow_graph.cc` via `ControlFlowGraph::CreateBasicBlocks(bool model_exceptions)` [slicer/control_flow_graph.cc:131-137](). The helper visitor `BasicBlocksVisitor` scans instructions, manages state transitions (`State::Outside`, `State::BlockHeader`, `State::BlockBody`), and terminates basic blocks upon encountering branch, switch, throw, or return instructions [slicer/control_flow_graph.cc:22-130]().

Sources: [slicer/control_flow_graph.cc:22-138]()

---

# Page: digestpp Hashing Library

# digestpp Hashing Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/digestpp/algorithm/sha2.hpp](libs/digestpp/algorithm/sha2.hpp)
- [libs/digestpp/detail/traits.hpp](libs/digestpp/detail/traits.hpp)
- [libs/digestpp/digestpp.hpp](libs/digestpp/digestpp.hpp)
- [libs/digestpp/hasher.hpp](libs/digestpp/hasher.hpp)

</details>



## Purpose and Scope
This page documents the structural design and integration of the header-only `digestpp` hashing library vendored under `libs/digestpp/` within the Andromeda codebase. `digestpp` provides a modern C++ template-based cryptography framework supporting numerous cryptographic hash functions and extendable output functions (XOFs). Andromeda relies on `digestpp` for computing cryptographic checksums (such as SHA-1) during APK analysis, specifically for native library identification and tracking [libs/digestpp/digestpp.hpp:1]().

Sources: `libs/digestpp/digestpp.hpp:1-21` [libs/digestpp/digestpp.hpp:1-21]()

---

## Library Architecture and Structure
The `digestpp` library is structured around a central class template `digestpp::hasher` that decouples the public hashing interface from the underlying cryptographic algorithm implementation (referred to as a hash provider) and optional feature mixins [libs/digestpp/hasher.hpp:24-37]().

```mermaid
graph TD
    A["digestpp::hasher<HashProvider, Mixin>"] --> B["Mixin<HashProvider>"]
    A --> C["HashProvider"]
    C --> D["detail::sha2_provider<T, Bits>"]
    C --> E["Other Providers (sha1, md5, sha3, etc.)"]
    A --> F["libs/digestpp/detail/traits.hpp"]
```
*Figure 1: `digestpp` Template Architecture mapping the public `hasher` interface to underlying algorithm providers and traits.*

Sources: `libs/digestpp/hasher.hpp:24-37` [libs/digestpp/hasher.hpp:24-37](), `libs/digestpp/detail/traits.hpp:13-27` [libs/digestpp/detail/traits.hpp:13-27]()

### The `hasher` Class Template
The primary public API entry point is `digestpp::hasher`, defined in `libs/digestpp/hasher.hpp` [libs/digestpp/hasher.hpp:35](). It inherits from a mixin template (defaulting to `mixin::null_mixin`) and manages state initialization, data absorption, and digest finalization.

Key constructors and template parameters:
* `HashProvider`: A class implementing the specific algorithm via a traditional init/update/final interface [libs/digestpp/hasher.hpp:30]().
* `Mixin`: A template injecting additional methods into the public API [libs/digestpp/hasher.hpp:31]().
* Default constructor (`hasher()`): Initializes fixed-size hash functions or default-sized variants [libs/digestpp/hasher.hpp:47-51]().
* Parameterized constructor (`hasher(size_t hashsize)`): Used for algorithms supporting variable output lengths (non-XOF dynamic sizing) [libs/digestpp/hasher.hpp:64-68]().

Sources: `libs/digestpp/hasher.hpp:35-68` [libs/digestpp/hasher.hpp:35-68]()

### Traits and Utilities
Type traits are located in `libs/digestpp/detail/traits.hpp` to evaluate compile-time properties of types passed into the hasher [libs/digestpp/detail/traits.hpp:5-11]().
* `digestpp::detail::is_xof<T>`: Inspects whether the provider `T` is an extendable output function [libs/digestpp/detail/traits.hpp:13-17]().
* `digestpp::detail::is_byte<T>`: Validates whether `T` is a valid byte type (`char`, `signed char`, or `unsigned char`) to permit safe raw buffer absorption [libs/digestpp/detail/traits.hpp:19-25]().

Sources: `libs/digestpp/detail/traits.hpp:5-27` [libs/digestpp/detail/traits.hpp:5-27]()

---

## Data Absorption and Flow
`digestpp::hasher` exposes heavily overloaded `absorb()` methods that accept various data sources, routing raw byte blocks directly to the underlying provider's `update()` function [libs/digestpp/hasher.hpp:83-173]().

```mermaid
sequenceDiagram
    participant User as "Andromeda Caller"
    participant Hasher as "digestpp::hasher<HashProvider>"
    participant Provider as "HashProvider (e.g. sha1/sha2_provider)"

    User->>Hasher: absorb(data, len) / absorb(std::string) / absorb(std::istream)
    Hasher->>Hasher: Check detail::is_byte<T> / stream buffering
    Hasher->>Provider: update(const unsigned char*, size_t)
    Provider-->>Hasher: Internal state updated
    User->>Hasher: hexdigest()
    Hasher->>Provider: final() + hex formatting
    Provider-->>Hasher: Digest bytes
    Hasher-->>User: std::string (Hex representation)
```
*Figure 2: Data flow during absorption and hex digest generation via `digestpp::hasher`.*

### Absorption Overloads
* **C-style Buffer Pointer**: Accepts pointers to byte arrays alongside a length parameter [libs/digestpp/hasher.hpp:83-88]().
* **`std::basic_string` / `std::string`**: Extracts data pointers from strings, handling empty string checks [libs/digestpp/hasher.hpp:95-119]().
* **`std::basic_istream`**: Streams data in chunks (using a `10,000` byte temporary buffer) to accommodate large files (such as APK entries or native shared libraries) without loading them entirely into memory [libs/digestpp/hasher.hpp:131-149]().
* **Iterator Ranges**: Iterates through arbitrary container sequences byte-by-byte [libs/digestpp/hasher.hpp:164-173]().

Sources: `libs/digestpp/hasher.hpp:83-173` [libs/digestpp/hasher.hpp:83-173]()

---

## Providers and Algorithm Collection
All supported cryptographic hash algorithms are exposed via `libs/digestpp/digestpp.hpp`, which includes individual algorithm headers [libs/digestpp/digestpp.hpp:5-21]().

```cpp
#include "hasher.hpp"
#include "algorithm/sha2.hpp"
#include "algorithm/sha3.hpp"
#include "algorithm/shake.hpp"
...
```
*Ref: `libs/digestpp/digestpp.hpp:5-21` [libs/digestpp/digestpp.hpp:5-21]()*

### SHA-2 Family Example
For instance, the SHA-2 family header (`libs/digestpp/algorithm/sha2.hpp`) defines several standard hash functions as type aliases over `digestpp::hasher` parameterized with `detail::sha2_provider` [libs/digestpp/algorithm/sha2.hpp:8-114]().

* `digestpp::sha512`: `hasher<detail::sha2_provider<uint64_t>>` [libs/digestpp/algorithm/sha2.hpp:39]()
* `digestpp::sha384`: `hasher<detail::sha2_provider<uint64_t, 384>>` [libs/digestpp/algorithm/sha2.hpp:63]()
* `digestpp::sha256`: `hasher<detail::sha2_provider<uint32_t, 256>>` [libs/digestpp/algorithm/sha2.hpp:89]()
* `digestpp::sha224`: `hasher<detail::sha2_provider<uint32_t, 224>>` [libs/digestpp/algorithm/sha2.hpp:113]()

### Andromeda Algorithmic Usage
While `digestpp` bundles a broad spectrum of algorithms (including MD5, SHA-1, SHA-3, BLAKE2, SM3, and Streebog) [libs/digestpp/digestpp.hpp:5-21](), Andromeda primarily utilizes hash algorithms such as SHA-1 (`digestpp::sha1`) when inspecting and fingerprinting extracted native shared libraries (`.so` files) located within the APK's `lib/` directory structure.

Sources: `libs/digestpp/digestpp.hpp:1-21` [libs/digestpp/digestpp.hpp:1-21](), `libs/digestpp/algorithm/sha2.hpp:1-116` [libs/digestpp/algorithm/sha2.hpp:1-116]()

---

# Page: Parsing and I/O Libraries

# Parsing and I/O Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/AxmlParser/AxmlParser.c](libs/AxmlParser/AxmlParser.c)
- [libs/AxmlParser/AxmlParser.h](libs/AxmlParser/AxmlParser.h)
- [libs/color/color.hpp](libs/color/color.hpp)
- [libs/miniz/miniz.h](libs/miniz/miniz.h)
- [libs/pugixml/pugiconfig.hpp](libs/pugixml/pugiconfig.hpp)
- [libs/pugixml/pugixml.cpp](libs/pugixml/pugixml.cpp)

</details>



This page documents the third-party parsing and I/O libraries vendored within the Andromeda codebase (`libs/`) [1.2](). These components provide low-level binary data decoding, structured DOM manipulation, compressed archive handling, and terminal interaction support. Specifically, this covers `AxmlParser` for binary Android XML, `pugixml` for XML Document Object Models, `miniz` for ZIP archive extraction, `color` for terminal output styling, and `linenoise` for REPL line editing and history management.

---

## 5.3.1 AxmlParser: Binary Android XML Decoding

Android applications package their manifests (`AndroidManifest.xml`) and layout files in a compiled binary XML format (AXML) rather than plain text. Andromeda vendors the C-based `AxmlParser` library (`libs/AxmlParser/AxmlParser.c` and `libs/AxmlParser/AxmlParser.h`) to parse, traverse, and convert these binary structures into readable XML streams [libs/AxmlParser/AxmlParser.h:1-47]().

### Core Structures and Implementation

The parser operates via a handle-based state machine driven by `Parser_t` and supporting metadata structs [libs/AxmlParser/AxmlParser.c:65-113]().

*   `StringTable_t`: Manages the binary AXML file's string pool, holding raw UTF-16LE or UTF-8 encoded string data block pointers and lookup offsets [libs/AxmlParser/AxmlParser.c:65-73]().
*   `Attribute_t` & `AttrStack_t`: Represents attribute records (namespace URI, name, string index, data type, and raw data value) for current XML tags [libs/AxmlParser/AxmlParser.c:75-88]().
*   `Parser_t`: Main parser context holding raw buffer pointers, buffer size, current cursor position (`cur`), string table references, namespace linked lists (`NsRecord_t`), and active tag metadata [libs/AxmlParser/AxmlParser.c:98-113]().

The parser recognizes several chunk magic numbers defined as constants [libs/AxmlParser/AxmlParser.c:25-36]():
*   `CHUNK_HEAD` (`0x00080003`): File header chunk.
*   `CHUNK_STRING` (`0x001c0001`): String pool table chunk.
*   `CHUNK_RESOURCE` (`0x00080180`): Resource ID map chunk.
*   `CHUNK_STARTNS` / `CHUNK_ENDNS` (`0x00100100` / `0x00100101`): Namespace boundary markers.
*   `CHUNK_STARTTAG` / `CHUNK_ENDTAG` (`0x00100102` / `0x00100103`): Element node boundaries.
*   `CHUNK_TEXT` (`0x00100104`): Text content chunks.

### Key API Functions

*   `AxmlOpen(char* buffer, size_t size)`: Initializes and returns an opaque `Parser_t` handle over raw binary XML buffer contents [libs/AxmlParser/AxmlParser.h:26](), [libs/AxmlParser/AxmlParser.c:287-320]().
*   `AxmlNext(void* axml)`: Iterates through the document chunks, returning an `AxmlEvent_t` event enum (`AE_STARTTAG`, `AE_ENDTAG`, `AE_TEXT`, `AE_ENDDOC`, etc.) [libs/AxmlParser/AxmlParser.h:10-18](), [libs/AxmlParser/AxmlParser.h:28]().
*   `AxmlToXml(char** outbuf, size_t* outsize, char* inbuf, size_t insize)`: High-level utility function that consumes raw binary AXML data and produces a reconstructed, text-based XML document buffer [libs/AxmlParser/AxmlParser.h:46]().

```mermaid
title "AxmlParser Data Flow to Code Entities"

graph TD
    A["Raw Binary AXML Buffer"] -->|Calls| B["AxmlOpen"]
    B -->|Allocates & Populates| C["Parser_t Context"]
    C -->|Reads String Pool| D["ParseStringChunk"]
    D -->|Populates| E["StringTable_t"]
    C -->|Iterates Events| F["AxmlNext"]
    F -->|Decodes Tags and Attributes| G["Attribute_t Stack"]
    F -->|Outputs Text/XML Conversion| H["AxmlToXml"]

    subschain["AxmlParser C Library Core"]
    C
    D
    E
    F
    G
    H
```

Sources: `libs/AxmlParser/AxmlParser.h`, `libs/AxmlParser/AxmlParser.c`

---

## 5.3.2 pugixml: XML Document Object Model

Once the binary manifest or auxiliary XML files are decoded into text representations, Andromeda uses `pugixml` (`libs/pugixml/pugixml.hpp`, `libs/pugixml/pugixml.cpp`, and `libs/pugiconfig.hpp`) to build an in-memory Document Object Model (DOM) [libs/pugiconfig.hpp:1-12]().

### Role in Manifest Parsing

`pugixml` enables XPath querying and fast node traversal over the text-converted manifest (`AndroidManifest.xml`). It provides:
*   Fast memory-managed node allocation using custom pool pages (`PUGIXML_MEMORY_PAGE_SIZE`) [libs/pugiconfig.hpp:39]().
*   Convenient C++ wrapper classes (`pugi::xml_document`, `pugi::xml_node`, `pugi::xml_attribute`) used by `andromeda::manifest` to query package names, permissions, components (activities, services, receivers), and the `debuggable` flag.

Sources: `libs/pugiconfig.hpp`, `libs/pugixml/pugixml.cpp`

---

## 5.3.3 miniz: Archive and Compression Handling

APK files are standard ZIP archives containing compiled DEX files, binary manifests, resources, and native libraries. Andromeda uses the header-only / single-file C library `miniz` (`libs/miniz/miniz.h`) to read and extract these contents without requiring heavy external dependencies like full libz or libzip [libs/miniz/miniz.h:1-52]().

### Archive Extraction Pipeline

`miniz` is integrated into Andromeda's archive handling layer (`andromeda::apk` and utility modules) to support:
*   Locating files within the archive using `mz_zip_reader_locate_file()` [libs/miniz/miniz.h:58]().
*   Extracting files directly to heap memory or disk using `mz_zip_extract_archive_file_to_heap()` [libs/miniz/miniz.h:50-52]() or associated reader APIs.
*   Filtering archive entries such as skipping or inspecting `META-INF/` signature files (`.RSA`, `.EC`, `.DSA`) during certificate inspection.

Sources: `libs/miniz/miniz.h`

---

## 5.3.4 Terminal I/O: color and linenoise

Andromeda provides an interactive REPL interface that relies on specialized I/O helper libraries for formatting and line editing.

### Color Output (`color.hpp`)

The `color` namespace (`libs/color/color.hpp`) wraps ANSI escape code printing to provide clear, readable CLI output without external terminal dependencies [libs/color/color.hpp:7-41]().

*   `color::code`: Enumerates standard and light ANSI foreground color codes ranging from `FG_BLACK` (`30`) to `FG_WHITE` (`97`), including defaults [libs/color/color.hpp:9-28]().
*   `color::color_printf`: Variadic helper function that sets the terminal foreground color, executes a formatted print via `vprintf`, and resets the color back to `FG_DEFAULT` [libs/color/color.hpp:30-40]().

```cpp
// Example usage pattern from libs/color/color.hpp
inline void color_printf(const code code, const char* __restrict __fmt, ...)
{
    va_list args;
    va_start(args, __fmt);
    printf("\033[%dm", static_cast<int>(code));
    vprintf(__fmt, args);
    va_end(args);
    printf("\033[%dm", static_cast<int>(FG_DEFAULT));
}
```

### linenoise Integration

For interactive REPL sessions, Andromeda uses `linenoise` (housed under REPL utilities) to handle line input, command history tracking, multi-line editing, and tab-completion callbacks. This enables smooth interactive exploration of classes, methods, and manifest items directly from the command line.

```mermaid
title "Terminal Interaction and REPL I/O Flow"

graph TD
    A["User Input / REPL Prompt"] -->|Edits Line| B["linenoise Library"]
    B -->|Tab Completion / History| A
    C["Command Execution"] -->|Formatted Status / Results| D["color::color_printf"]
    D -->|ANSI Escape Sequences| E["Terminal Output Stream"]

    subschain["Terminal I/O Components"]
    B
    D
```

Sources: `libs/color/color.hpp`

---

## 5.3.5 Disassembler Support and Supporting Parsers

In addition to AXML and archive parsing, Andromeda incorporates specialized disassembler modules and hashing libraries (`digestpp`) to support bytecode analysis [1.0](). These components process raw DEX bytecode instructions parsed via Google's `slicer` library and map them into human-readable smali-like instruction formats during REPL disassembly commands (`dis`) [2.1]().

Sources: `libs/AxmlParser/AxmlParser.c`, `libs/color/color.hpp`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/APK.hpp](Andromeda/APK.hpp)
- [Andromeda/cert.hpp](Andromeda/cert.hpp)
- [Andromeda/dex.hpp](Andromeda/dex.hpp)
- [Andromeda/manifest.hpp](Andromeda/manifest.hpp)
- [Andromeda/utils.hpp](Andromeda/utils.hpp)

</details>



## Purpose and Scope
This page defines the core technical terms, data formats, cryptographic primitives, third-party libraries, and internal abstractions used across the Andromeda codebase. Each entry details its conceptual meaning, role within Android or reverse engineering, and concrete code pointers to where it is parsed, manipulated, or utilized in the Andromeda repository.

---

## Technical Definitions and Code Pointers

### APK (Android Package)
- **Definition**: The file format used by the Android operating system for distribution and installation of mobile apps. It is fundamentally a ZIP archive containing compiled bytecode (`classes.dex`), an encoded manifest (`AndroidManifest.xml`), resources, assets, and cryptographic signatures (`META-INF/`).
- **Code Pointer**: Handled via `andromeda::apk` in `Andromeda/APK.hpp:14-87`, which coordinates unzipping, manifest parsing, certificate inspection, and DEX file discovery.
- **Sources**: `Andromeda/APK.hpp:14-87`

### DEX (Dalvik Executable)
- **Definition**: The executable file format containing bytecode (`.dex`) that runs on the Android Dalvik Virtual Machine or Android Runtime (ART). Multiple DEX files can exist in a single APK (`classes.dex`, `classes2.dex`, etc.).
- **Code Pointer**: Managed via `andromeda::parsed_dex` in `Andromeda/dex.hpp:17-196`, using Google's `slicer` library to parse headers, strings, type IDs, and class definitions.
- **Sources**: `Andromeda/dex.hpp:17-196`

### AXML (Android Binary XML)
- **Definition**: A compiled, binary-encoded version of XML files (such as `AndroidManifest.xml`) used inside APKs to optimize parsing speed and reduce storage size on Android devices.
- **Code Pointer**: Decoded back to plain human-readable XML via `AxmlToXml` inside `andromeda::manifest::decode_manifest` at `Andromeda/manifest.hpp:88-107`, utilizing the vendored `AxmlParser` library (`Andromeda/utils.hpp:14`).
- **Sources**: `Andromeda/manifest.hpp:88-107`, `Andromeda/utils.hpp:14`

### Manifest (`AndroidManifest.xml`)
- **Definition**: A mandatory XML file in every APK that describes the package name, app components (activities, services, receivers, providers), permissions required, hardware features, and the main application entry points.
- **Code Pointer**: Encapsulated by `andromeda::manifest` in `Andromeda/manifest.hpp:12-176`, which parses the decoded XML using `pugixml`.
- **Sources**: `Andromeda/manifest.hpp:12-176`

### Intent-Filter
- **Definition**: An expression in an app's manifest that specifies the types of intents an activity, service, or broadcast receiver can respond to, enabling dynamic component activation.
- **Code Pointer**: Extracted and stored via `andromeda::manifest::emplace_intents` in `Andromeda/manifest.hpp:53-86`, iterating over `<action>` child nodes.
- **Sources**: `Andromeda/manifest.hpp:53-86`

### Activity / Service / Receiver
- **Definition**: The fundamental building blocks of Android applications. An *Activity* represents a single screen with a user interface; a *Service* performs long-running operations in the background; a *Broadcast Receiver* responds to system-wide broadcast announcements.
- **Code Pointer**: Stored as vectors of name-intent pairs in `andromeda::manifest` (`Andromeda/manifest.hpp:112-114`) and populated via `emplace_intents` (`Andromeda/manifest.hpp:53-86`).
- **Sources**: `Andromeda/manifest.hpp:53-86`, `Andromeda/manifest.hpp:112-114`

### Entry Point
- **Definition**: The starting points of execution for an Android application, comprising the custom `Application` class, the main `Activity` (tagged with `android.intent.action.MAIN`), and declared app components.
- **Code Pointer**: Reported by `andromeda::manifest::dump_entry_points` in `Andromeda/manifest.hpp:189-231`.
- **Sources**: `Andromeda/manifest.hpp:189-231`

### PKCS#7
- **Definition**: Cryptographic Message Syntax Standard used in Android APK signing (`META-INF/*.RSA`, `*.EC`, `*.DSA`) to encapsulate the digital certificate and signature of the app developer.
- **Code Pointer**: Parsed from file streams via OpenSSL's `d2i_PKCS7_fp` in `andromeda::certificate` (`Andromeda/cert.hpp:49`).
- **Sources**: `Andromeda/cert.hpp:49`

### X.509
- **Definition**: A standard format for public key certificates used to verify the authenticity of the code signer in Android APKs.
- **Code Pointer**: Extracted from PKCS#7 structures and inspected via `sk_X509_value` and `X509_get_notAfter` in `andromeda::certificate` (`Andromeda/cert.hpp:66-68`).
- **Sources**: `Andromeda/cert.hpp:66-68`

### BIO
- **Definition**: OpenSSL's Basic I/O abstraction layer that simplifies reading and writing data across memory buffers, files, and sockets.
- **Code Pointer**: Used to capture X.509 certificate details and validity dates into memory buffers via `BIO_new(BIO_s_mem())` in `andromeda::certificate` (`Andromeda/cert.hpp:70-89`).
- **Sources**: `Andromeda/cert.hpp:70-89`

### ASN1_TIME
- **Definition**: An OpenSSL type representing Abstract Syntax Notation One (ASN.1) time types (such as UTCTime and GeneralizedTime) used for certificate issuance and expiration dates.
- **Code Pointer**: Printed and formatted to string buffers using `ASN1_TIME_print` in `andromeda::certificate` (`Andromeda/cert.hpp:78, 85`).
- **Sources**: `Andromeda/cert.hpp:78, 85`

### Slicer
- **Definition**: Google's open-source Android DEX bytecode manipulation and Intermediate Representation (IR) library (`libs/slicer`), used for parsing, modifying, and analyzing DEX files.
- **Code Pointer**: Included across `Andromeda/dex.hpp:6-10` and used via `dex::Reader`, `dex::Reader::CreateFullIr()`, and `dex::Reader::GetIr()` (`Andromeda/dex.hpp:76-77`).
- **Sources**: `Andromeda/dex.hpp:6-10`, `Andromeda/dex.hpp:76-77`

### IR (Intermediate Representation)
- **Definition**: A structured, high-level representation of DEX bytecode generated by `slicer` that simplifies inspecting classes, methods, fields, and instructions without dealing with raw binary offsets.
- **Code Pointer**: Accessed via `dex_reader_->GetIr()` in `andromeda::parsed_dex` (`Andromeda/dex.hpp:77, 114`).
- **Sources**: `Andromeda/dex.hpp:77, 114`

### Descriptor
- **Definition**: A compact string format used in DEX bytecode to represent types, classes, and method signatures (e.g., `Ljava/lang/String;` or `[I`).
- **Code Pointer**: Converted to and from declarations using `dex::DescriptorToDecl` and `name_to_descriptor` in `Andromeda/dex.hpp:26-33, 102`.
- **Sources**: `Andromeda/dex.hpp:26-33, 102`

### miniz
- **Definition**: A lossless, lightweight compression/decompression library compatible with zlib, packed into a single C source/header pair, used by Andromeda for handling ZIP archives and APK extraction.
- **Code Pointer**: Utilized via `mz_zip_reader_init_file` and `mz_zip_reader_extract_to_file` in `utils::unzip_file` (`Andromeda/utils.hpp:13, 113-164`).
- **Sources**: `Andromeda/utils.hpp:13, 113-164`

### pugixml
- **Definition**: A light-weight, fast C++ XML processing library featuring XPath support and a DOM-like interface, used for querying and parsing Android manifests.
- **Code Pointer**: Loaded and queried via `pugi::xml_document` and `pugi::xml_node` in `andromeda::manifest` (`Andromeda/manifest.hpp:8, 127-141`).
- **Sources**: `Andromeda/manifest.hpp:8, 127-141`

### linenoise
- **Definition**: A minimal, self-contained readline replacement providing command-line history, multi-line editing, and tab-completion.
- **Code Pointer**: Drives the interactive REPL command prompt loop (referenced in high-level architecture; see project layout).
- **Sources**: `Andromeda/APK.hpp:1-513`

### digestpp
- **Definition**: A header-only C++ cryptographic hash library providing template-based hashing algorithms (MD5, SHA-1, SHA-256, etc.).
- **Code Pointer**: Used to compute SHA-1 checksums of extracted native libraries via `digestpp::sha1()` in `andromeda::apk::get_libs` (`Andromeda/APK.hpp:10, 171`).
- **Sources**: `Andromeda/APK.hpp:10, 171`

### unzip_path
- **Definition**: The temporary directory path created on disk where Andromeda extracts the contents of a target APK during analysis.
- **Code Pointer**: Stored as a string member `std::string unzip_path` in `andromeda::apk` (`Andromeda/APK.hpp:21`) and populated in the constructor (`Andromeda/APK.hpp:32`).
- **Sources**: `Andromeda/APK.hpp:21, 32`

### Interesting Strings
- **Definition**: Heuristically flagged strings extracted from DEX constant pools that match patterns of interest, such as URLs, email addresses, IP addresses, or API keys.
- **Code Pointer**: Extracted via `andromeda::parsed_dex::get_strings` (`Andromeda/dex.hpp:72-90`) and analyzed by pattern-matching utilities (`Andromeda/APK.hpp:8`).
- **Sources**: `Andromeda/APK.hpp:8`, `Andromeda/dex.hpp:72-90`

### Debuggable
- **Definition**: An attribute (`android:debuggable="true"`) in the manifest application element that indicates whether an app can be attached to a debugger, presenting a notable security risk in production releases.
- **Code Pointer**: Checked and stored in `andromeda::manifest::debuggable` (`Andromeda/manifest.hpp:116, 130-136`).
- **Sources**: `Andromeda/manifest.hpp:116, 130-136`

### Xamarin
- **Definition**: A cross-platform framework enabling .NET mobile app development for Android, which leaves distinct structural signatures (such as specific bundled assemblies and Mono runtime libraries) inside APKs.
- **Code Pointer**: Detected through file enumeration and string heuristics across unpacked APK assets (`Andromeda/APK.hpp:92-187`).
- **Sources**: `Andromeda/APK.hpp:92-187`

---

## Architecture to Code Entity Mapping

The following diagram illustrates how high-level analysis concepts map to Andromeda's C++ classes and subsystems.

```mermaid
graph TD
    subgraph NaturalLanguage["Concept Space"]
        A["APK Archive"] --> B["Manifest (AXML)"]
        A --> C["Certificate (.RSA/.EC)"]
        A --> D["DEX Bytecode"]
        A --> E["Native Libraries"]
    end

    subgraph CodeSpace["Code Entity Space"]
        B --> F["andromeda::manifest (manifest.hpp)"]
        C --> G["andromeda::certificate (cert.hpp)"]
        D --> H["andromeda::parsed_dex (dex.hpp)"]
        E --> I["andromeda::apk::get_libs (APK.hpp)"]
        F --> J["pugi::xml_document & AxmlToXml"]
        G --> K["OpenSSL BIO & d2i_PKCS7_fp"]
        H --> L["slicer dex::Reader & DexDissasembler"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `Andromeda/APK.hpp:14-187`, `Andromeda/manifest.hpp:12-176`, `Andromeda/cert.hpp:13-121`, `Andromeda/dex.hpp:17-196`*