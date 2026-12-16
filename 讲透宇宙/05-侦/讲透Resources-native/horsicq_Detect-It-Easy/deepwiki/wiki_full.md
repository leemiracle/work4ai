# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/db-release.yml](.github/workflows/db-release.yml)
- [.github/workflows/update_db.yml](.github/workflows/update_db.yml)
- [CODE-FORMATTING.md](CODE-FORMATTING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [autotools/dbupdater/task.py](autotools/dbupdater/task.py)
- [changelog.txt](changelog.txt)
- [db/_metadata/PE.txt](db/_metadata/PE.txt)
- [db/info.ini](db/info.ini)
- [db_extra/info.ini](db_extra/info.ini)
- [detectiteasy.cmake](detectiteasy.cmake)
- [die_version.txt](die_version.txt)
- [docker/diec.sh](docker/diec.sh)
- [docs/1.png](docs/1.png)
- [docs/2.png](docs/2.png)
- [docs/3.png](docs/3.png)
- [docs/4.png](docs/4.png)
- [docs/5.png](docs/5.png)
- [docs/BUILD.md](docs/BUILD.md)
- [docs/RUN.md](docs/RUN.md)

</details>



Detect It Easy (DiE) is a cross-platform file identification and static inspection framework used by malware analysts, cybersecurity experts, and reverse engineers [README.md:8](). It combines native format parsers with an extensible DiE-JS analysis layer (`db/`, `db_extra/`), supporting compact signatures and multi-stage static analysis across Windows, Linux, and macOS [README.md:8](). 

DiE is structured around a modular core detection engine and multiple interfaces (`die`, `diec`, `diel`) [changelog.txt:103](), allowing users to identify file types, compilers, packers, protectors, and deep heuristic anomalies [README.md:38-45]().

Sources: [README.md:8](), [README.md:38-45](), [changelog.txt:103]()

## System Architecture Overview

The system architecture bridges the user-facing interfaces with the underlying C++/Qt core and script-based detection engines.

```mermaid
graph TD
    User["User"] --> |"Interacts with"| Interfaces["Interfaces: die / diec / diel"]
    Interfaces --> Core["Core Detection Engine"]
    Core --> BinaryParser["Native Format Parsers (PE/ELF/MACH)"]
    Core --> ScriptEngine["DiE-JS Execution Layer (.sg)"]
    ScriptEngine --> MainDB["Main Database (db/)"]
    ScriptEngine --> ExtraDB["Extra Database (db_extra/)"]
    Core --> HeuristicModule["Generic Heuristic Engine (__GenericHeuristicAnalysis_By_DosX.7.sg)"]
    
    Core --> Results["Detection Results (bDetected, sName, sVersion, sOptions)"]
```
Sources: [README.md:8](), [README.md:38-43](), [changelog.txt:103]()

---

## 1.1. Installation

Detect It Easy provides multiple installation methods across different operating systems, pre-built binaries, package manager bundles, and containerized deployments [README.md:62-96](), [docs/BUILD.md:1-288](). On Linux distributions such as Ubuntu, Fedora, openSUSE, and Arch Linux, DiE can be built from source using Qt 5 or Qt6 dependencies and CMake or autotools build configurations [docs/BUILD.md:16-173](). For containerized usage, a formal `Dockerfile` and automated scripts are provided [Dockerfile:1-13](), [docs/RUN.md:30]().

For detailed instructions on compiling from source, platform-specific packages, and Docker deployment, see [Installation](#1.1).

Sources: [README.md:62-96](), [docs/BUILD.md:1-288](), [Dockerfile:1-13](), [docs/RUN.md:30]()

---

## 1.2. Usage

DiE supports multiple operational workflows ranging from interactive graphical analysis to headless batch automation [README.md:99-103](). Users can launch the full graphical interface (`die`), execute high-throughput command-line batch scans (`diec`), or use the lightweight GUI variant (`diel`) [README.md:99-103](), [docs/RUN.md:6](). The command-line scanner supports various output formats including JSON, CSV, and TSV for automated parsing and integration into forensic pipelines [changelog.txt:119,164]().

For detailed command-line options, scan modes, GUI operations, and automated workflows, see [Usage](#1.2).

Sources: [README.md:99-103](), [changelog.txt:119,164](), [docs/RUN.md:6]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/db-release.yml](.github/workflows/db-release.yml)
- [.github/workflows/update_db.yml](.github/workflows/update_db.yml)
- [CODE-FORMATTING.md](CODE-FORMATTING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [autotools/dbupdater/task.py](autotools/dbupdater/task.py)
- [changelog.txt](changelog.txt)
- [db/_metadata/PE.txt](db/_metadata/PE.txt)
- [db/info.ini](db/info.ini)
- [db_extra/info.ini](db_extra/info.ini)
- [detectiteasy.cmake](detectiteasy.cmake)
- [die_version.txt](die_version.txt)
- [docker/diec.sh](docker/diec.sh)
- [docs/1.png](docs/1.png)
- [docs/2.png](docs/2.png)
- [docs/3.png](docs/3.png)
- [docs/4.png](docs/4.png)
- [docs/5.png](docs/5.png)
- [docs/BUILD.md](docs/BUILD.md)
- [docs/RUN.md](docs/RUN.md)

</details>



This document covers the various methods for installing Detect It Easy (DiE) across different platforms and environments. DiE is available through multiple distribution channels including package managers, pre-built releases, Docker containers, and source compilation.

## Installation Methods Overview

DiE can be installed through several approaches depending on your platform and requirements:

```mermaid
graph TD
    UserNeed["User Installation Need"] --> PackageManager["Package Manager Installation"]
    UserNeed --> PreBuilt["Pre-built Release Installation"]
    UserNeed --> Docker["Docker Container"]
    UserNeed --> Source["Build from Source"]
    
    PackageManager --> WindowsPkg["Windows: Chocolatey/Microsoft Store"]
    PackageManager --> LinuxPkg["Linux: Distribution Packages"]
    
    PreBuilt --> Releases["GitHub Releases"]
    PreBuilt --> AppImage["Linux AppImage"]
    
    Docker --> DockerBuild["docker build"]
    Docker --> DockerRun["docker run"]
    
    Source --> AutoTools["configure / make"]
    Source --> CMake["cmake / detectiteasy.cmake"]
    Source --> VisualStudio["Visual Studio / MSBuild"]
    Source --> MinGW["MinGW / MSYS2 pacman"]
```

**Installation Method Decision Matrix**

| Method | Use Case | Platforms | Maintenance |
|--------|----------|-----------|-------------|
| Package Manager | Standard installation, automatic updates | Windows, Linux | Distribution-managed |
| Pre-built Release | Quick setup, no compilation | All platforms | Manual updates |
| Docker | Isolated environment, CI/CD | All platforms | Container-managed |
| Source Build | Latest features, customization | All platforms | Self-managed |

Sources: [README.md:8-12](), [docs/BUILD.md:1-235]()

## Package Manager Installation

### Windows Package Managers

DiE is available through multiple Windows package managers:
- **Microsoft Store**: Official application port [changelog.txt:22]()

### Linux Distribution Packages

DiE is packaged for several Linux distributions and security suites:
- **Parrot OS & Kali Linux**: Native packages and bundles [changelog.txt:10-49]()
- **Arch Linux**: AUR package support [changelog.txt:79]()
- **openSUSE & Fedora**: RPM packages and build configurations [changelog.txt:21](), [docs/BUILD.md:51-96]()
- **Specialized Distributions**: Termux (CLI), NixOS, FreeBSD, and AppImage bundles [changelog.txt:6-10]()

Sources: [changelog.txt:6-79](), [docs/BUILD.md:51-120]()

## Pre-built Release Installation

### GitHub Releases

Download pre-compiled binaries and signed packages directly from the official repository:
- **Stable & Beta Releases**: [DIE-engine releases](https://github.com/horsicq/DIE-engine/releases) [README.md:12]()
- **macOS Bundles**: Signed `.zip` and `.pkg` installers supporting Apple M1/Intel processors [changelog.txt:90-102]()

### Linux AppImage

For portable Linux execution without installation dependencies:

```bash
# Download AppImage
wget https://github.com/horsicq/DIE-engine/releases/download/Beta/Detect_It_Easy-3.22-x86_64.AppImage

# Make executable
chmod +x Detect_It_Easy-3.22-x86_64.AppImage

# Run directly
./Detect_It_Easy-3.22-x86_64.AppImage
```

Sources: [README.md:12](), [docs/RUN.md:9-23](), [changelog.txt:90-130]()

## Docker Installation

### Building Docker Image

The `Dockerfile` is based on Ubuntu 24.04, downloads the `.deb` release package for version 4.0.0, and mounts the rule database [Dockerfile:1-13]().

```bash
# Clone repository recursively
git clone --recursive https://github.com/horsicq/Detect-It-Easy.git
cd Detect-It-Easy

# Build Docker image
sudo docker build . -t horsicq:diec
```

### Running with Docker

The container entrypoint exposes the command-line utility `diec` [Dockerfile:13](). Helper scripts simplify execution against host files [docs/RUN.md:25-31]():

```bash
# Run analysis via wrapper script
docker/diec.sh [FileName]
```

Sources: [docs/BUILD.md:1-7](), [docs/RUN.md:25-31](), [Dockerfile:1-13]()

## Building from Source

### Prerequisites and Dependencies

Building from source requires a compatible Qt framework (Qt5 or Qt6), build tools (`gcc`, `make`, `cmake`), and Git submodules [docs/BUILD.md:9-173]().

```mermaid
graph TD
    SourceRepo["git clone --recursive DIE-engine"] --> ConfigStage["Configuration Script ./configure"]
    ConfigStage --> BuildSystemSelection{"Build System"}
    
    BuildSystemSelection -->|"Automake"| MakeBuild["make -j4 && sudo make install"]
    BuildSystemSelection -->|"CMake"| CMakeBuild["cmake -S . -B build && make"]
    BuildSystemSelection -->|"Qt qmake"| QMakeBuild["build_dpkg.sh / build_mac.sh"]

    MakeBuild --> BinariesOutput["Compiled Binaries"]
    CMakeBuild --> BinariesOutput
    QMakeBuild --> BinariesOutput
```

### Linux Build Process

#### Debian / Ubuntu (Qt5 / Automake)
```bash
sudo apt-get install qtbase5-dev qtscript5-dev qttools5-dev-tools libqt5svg5-dev git build-essential -y
git clone --recursive https://github.com/horsicq/DIE-engine.git
cd DIE-engine
chmod +x configure
./configure
make -j4
sudo make install
```

#### Linux (Qt6 / CMake)
```bash
sudo apt-get install build-essential qt6-base-dev qt6-base-dev-tools qt6-tools-dev-tools qt6-5compat-dev libqt6svg6-dev qt6-declarative-dev
git clone --recursive https://github.com/horsicq/DIE-engine.git
cd DIE-engine
mkdir build && cd build
cmake ..
make -j4
```

Sources: [docs/BUILD.md:9-50](), [docs/BUILD.md:121-173]()

### Windows and macOS Build Processes

- **Windows (Visual Studio 2019 / Qt 5.15.2)**: Configure paths in `build_win32.bat` / `build_win64.bat` and execute [docs/BUILD.md:199-215]().
- **Windows (Legacy XP / VS2013)**: Use `build_winxp.bat` with Qt 5.6.3 [docs/BUILD.md:185-197]().
- **macOS**: Configure `QMAKE_PATH` in `build_mac.sh` and run against Qt 5.15.2 [docs/BUILD.md:175-184]().

Sources: [docs/BUILD.md:175-216]()

## Post-Installation Verification & Executable Variants

### Executable Variants and Code Mapping

DiE provides three distinct runtime targets depending on whether a graphical interface or headless console operation is required.

```mermaid
graph LR
    subgraph CodeSpace ["Code Entity Space"]
        die_cpp["main.cpp / die"]
        diec_cpp["console main / diec"]
        diel_cpp["lite gui / diel"]
    end

    InstallationDone["Installation Complete"] --> die_cpp
    InstallationDone --> diec_cpp
    InstallationDone --> diel_cpp
    
    die_cpp -- "Launches" --> FullGUI["Full Graphical Interface"]
    diec_cpp -- "Launches" --> CLI["Headless Console Scanner"] 
    diel_cpp -- "Launches" --> LiteGUI["Lightweight Scanner GUI"]
```

### File Structure Layout

The DiE engine expects format signature files in the `db` directory [Dockerfile:11](). In standard Linux package deployments, this database resides under `/usr/lib/die/db` [Dockerfile:8, 11]().

Sources: [docs/RUN.md:3-7](), [Dockerfile:8-13]()

---

# Page: Usage

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/db-release.yml](.github/workflows/db-release.yml)
- [.github/workflows/update_db.yml](.github/workflows/update_db.yml)
- [CODE-FORMATTING.md](CODE-FORMATTING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [autotools/dbupdater/task.py](autotools/dbupdater/task.py)
- [changelog.txt](changelog.txt)
- [db/_metadata/PE.txt](db/_metadata/PE.txt)
- [db/info.ini](db/info.ini)
- [db_extra/info.ini](db_extra/info.ini)
- [detectiteasy.cmake](detectiteasy.cmake)
- [die_version.txt](die_version.txt)
- [docker/diec.sh](docker/diec.sh)
- [docs/1.png](docs/1.png)
- [docs/2.png](docs/2.png)
- [docs/3.png](docs/3.png)
- [docs/4.png](docs/4.png)
- [docs/5.png](docs/5.png)
- [docs/BUILD.md](docs/BUILD.md)
- [docs/RUN.md](docs/RUN.md)

</details>



This page documents the basic usage patterns, command-line interface (`diec`) options, scan modes, graphical interface operations (`die` and `diel`), and common workflows for Detect It Easy (DiE).

---

## Interface Overview & Architecture

Detect It Easy provides three distinct binary targets tailored for different operational contexts: interactive analysis, rapid scanning, and automated pipeline integration. The underlying architecture shares a common scan engine and signature database across all three entry points.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["Full GUI App"]
        CLI["Command Line Tool"]
        LITE["Lite Scanner App"]
    end

    subgraph "Code Entity Space"
        die["die (XMainWindow)"]
        diec["diec (main.cpp)"]
        diel["diel (XLiteWindow)"]
    end

    subgraph "Core Engine"
        Engine["XScanEngine / DiE-JS Runtime"]
        DB["Signature Database (db/ & db_extra/)"]
    end

    UI --> die
    CLI --> diec
    LITE --> diel

    die --> Engine
    diec --> Engine
    diel --> Engine
    
    Engine --> DB
```

**Sources:** [README.md:97-105](), [docs/RUN.md:5-7]()

---

## Command-Line Interface (`diec`)

The console version, `diec`, is engineered for batch processing, automated security pipelines, and CI/CD artifact analysis.

### Syntax and Basic Execution
```bash
diec [options] <file_or_directory>
```
[docs/RUN.md:5-7]()

### Output Formats and Serialization
`diec` supports multiple output formats for integration into parsing pipelines:
* **Plain Text**: Default human-readable terminal output with optional colored output flags [changelog.txt:92]().
* **JSON**: Programmatic output for ingestion by external tooling [changelog.txt:164]().
* **CSV / TSV**: Tabular exports for spreadsheet analysis and database imports [changelog.txt:119]().

### Advanced CLI Capabilities
* **Recursive Scanning**: Traversal of directory trees via recursive flags [changelog.txt:107]().
* **Buffer Size Configuration**: Adjustable memory buffer sizes for high-performance scanning [changelog.txt:24]().

```mermaid
sequenceDiagram
    participant User
    participant CLI as "diec (main.cpp)"
    participant Engine as "XScanEngine"
    participant DB as "db/ (DiE-JS Scripts)"

    User->>CLI: diec --json /path/to/sample
    CLI->>Engine: Initialize scan context
    Engine->>DB: Load .sg scripts & metadata
    loop For each file / entry
        DB->>Engine: Execute detect()
        Engine->>Engine: Evaluate predicates & signatures
    end
    Engine-->>CLI: Compile result structures
    CLI-->>User: Emit JSON payload
```

**Sources:** [README.md:57-60](), [changelog.txt:23-24](), [changelog.txt:107](), [changelog.txt:119](), [changelog.txt:164]()

---

## Graphical Interfaces (`die` and `diel`)

### Full GUI (`die`)
The full application (`die`, implemented around core window classes) provides an extensive reverse engineering and inspection suite:
* **Format-Specific Widgets**: Specialized inspectors for PE, ELF, Mach-O, and APK file structures, parsing headers, sections, data directories, imports, and exports [changelog.txt:36](), [changelog.txt:91](), [changelog.txt:128]().
* **Low-Level Inspection**: Built-in hex editor and multi-architecture disassembler supporting x86, ARM, MIPS, PowerPC, and M68K [changelog.txt:140-141]().
* **Visualization Widget**: Visual entropy mapping and structure visualization [changelog.txt:37](), [changelog.txt:60]().
* **YARA & Heuristics Integration**: Dedicated widgets for running bundled YARA rules and heuristic analysis passes [changelog.txt:50]().

### Lite GUI (`diel`)
`diel` provides a streamlined "scanner-only" user interface. It omits heavy inspection widgets like the disassembler and hex editor, minimizing memory overhead when rapid identification is required [README.md:103](), [changelog.txt:117]().

**Sources:** [README.md:103](), [changelog.txt:36](), [changelog.txt:50](), [changelog.txt:60](), [changelog.txt:91](), [changelog.txt:117](), [changelog.txt:128](), [changelog.txt:140-141]()

---

## Workflow Integration & Containerization

### Docker Container Deployment
For isolated or containerized pipelines, the official Dockerfile packages `diec` with the core database:

```bash
docker build . -t horsicq:diec
docker/diec.sh [FileName]
```
[README.md:94](), [docs/RUN.md:30](), [Dockerfile:1-13]()

```mermaid
graph TD
    subgraph "Container Image"
        Dockerfile["Dockerfile"] --> Deb["die Debian Package"]
        Deb --> Bin["/usr/bin/diec"]
        Dir["./db"] --> DBPath["/usr/lib/die/db"]
    end

    subgraph "Execution Flow"
        Bin --> Entry["ENTRYPOINT diec"]
        Entry --> Scan["Scan Target File"]
    end
```

**Sources:** [README.md:94](), [docs/RUN.md:30](), [Dockerfile:1-13]()

### Common Use Cases
* **Malware Analysis**: Identifying obfuscators, packers (e.g., UPX, VMProtect), and cryptographic protectors [README.md:109]().
* **Software Forensics**: Inspecting compiler versions, linkers, and language toolchains to establish binary provenance [README.md:111]().
* **Compliance Audits**: Verifying that compiled artifacts do not contain unexpected embedded components or unauthorized third-party libraries [README.md:110]().

**Sources:** [README.md:107-112]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg](db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg)
- [db/Binary/_init](db/Binary/_init)
- [db/Binary/audio.1.sg](db/Binary/audio.1.sg)
- [db/Binary/formats.1.sg](db/Binary/formats.1.sg)
- [db/Binary/graphics.1.sg](db/Binary/graphics.1.sg)
- [db/NPM/_NPM.0.sg](db/NPM/_NPM.0.sg)
- [db/NPM/_init](db/NPM/_init)
- [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg](db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg)
- [db/PE/_init](db/PE/_init)
- [db/PE/library_GoldSrc.3.sg](db/PE/library_GoldSrc.3.sg)
- [db/PE/tool_ImpRec.6.sg](db/PE/tool_ImpRec.6.sg)
- [db/_db_caching](db/_db_caching)
- [db/_debug](db/_debug)
- [db/_init](db/_init)
- [db/_runtime_helpers](db/_runtime_helpers)
- [db/bytecodeparsers](db/bytecodeparsers)
- [db/cab](db/cab)
- [db/chunkparsers](db/chunkparsers)
- [db/language](db/language)
- [db/read](db/read)
- [db/soundchips](db/soundchips)
- [db/zip-file](db/zip-file)
- [help/Archive.md](help/Archive.md)
- [help/Binary.md](help/Binary.md)
- [help/COM.md](help/COM.md)
- [help/ELF.md](help/ELF.md)
- [help/Global.md](help/Global.md)
- [help/LE.md](help/LE.md)
- [help/MACH.md](help/MACH.md)
- [help/MSDOS.md](help/MSDOS.md)
- [help/NE.md](help/NE.md)
- [help/PE.md](help/PE.md)
- [help/Signatures.md](help/Signatures.md)
- [help/Util.md](help/Util.md)

</details>



The Core Framework provides the fundamental architecture and runtime infrastructure that powers DiE's detection capabilities. It consists of the initialization system, binary reading utilities, character set handling, and the foundational APIs that support all file format analysis and detection rule execution.

For information about the specific detection engines that build upon this framework, see [Detection Engine](#2.1). For details about the binary analysis objects and APIs, see [Analysis Objects and APIs](#2.3). For details on the underlying binary reading utilities, see [Binary Reading System](#2.2).

## Architecture Overview

The Core Framework establishes the runtime environment for DiE's detection system through a layered architecture of utilities, extensions, and foundational objects.

**Core Framework Architecture**
```mermaid
graph TB
    subgraph "Framework Initialization [db/_init]"
        _init["includeScript('_init')"]
        meta["meta()"]
        result["result()"]
        bDetected["bDetected variable"]
    end
    
    subgraph "Binary Reading System [db/read]"
        readUtils["read utilities"]
        BitReader["BitReader Object"]
        decEncoding["decEncoding()"]
        charStat["charStat()"]
    end
    
    subgraph "String Extensions [db/read]"
        appendS["String.prototype.appendS()"]
        addIfNone["String.prototype.addIfNone()"]
        padStart["String.prototype.padStart()"]
    end
    
    subgraph "Utility Functions [help/Util.md]"
        Hex["Hex()"]
        Bin["Bin()"]
        isWithin["isWithin()"]
        outArray["outArray()"]
    end
    
    subgraph "Format-Specific Objects"
        PE_obj["PE Class"]
        ELF_obj["ELF Class"]
        MACH_obj["MACH Class"]
    end
    
    subgraph "Detection Support"
        language["language.js"]
        debug["_debug.js"]
    end
    
    _init --> meta
    meta --> result
    result --> bDetected
    
    readUtils --> BitReader
    readUtils --> decEncoding
    readUtils --> charStat
    
    language --> _init
    debug --> _init
```
Sources: [db/_init:1-15](), [db/read:1-18](), [db/language:1-7](), [db/_debug:1-4]()

## Framework Initialization System

The framework initialization system manages detection state and provides the core API for detection rule execution through the `meta()` and `result()` functions.

**Detection State Management**
```mermaid
graph LR
    subgraph "Global State Variables [db/_init]"
        bDetected["bDetected"]
        sType["sType"]  
        sName["sName"]
        sVersion["sVersion"]
        sOptions["sOptions"]
        sLang["sLang"]
        sLangVersion["sLangVersion"]
    end
    
    subgraph "Core Result Functions"
        meta["meta(sType, sName, ...)"]
        result["result()"]
        _setResult["_setResult()"]
        _setLang["_setLang()"]
    end
    
    meta --> bDetected
    meta --> sType
    meta --> sName
    
    result --> bDetected
    result --> _setResult
    result --> _setLang
    
    _setResult --> sType
    _setResult --> sName
    _setResult --> sVersion
```

The `meta()` function initializes detection parameters [db/_init:38-57](), while `result()` processes and commits the detection state to the engine [db/_init:75-107](). The framework also enforces duplicate-result thresholds to prevent log clutter [db/_init:18-26]().

For deep architectural details on bootstrapping, signature matching, caching (`_db_caching`), and result registration, see [Detection Engine](#2.1).

Sources: [db/_init:8-26](), [db/_init:38-57](), [db/_init:75-107]()

## Binary Reading System

The binary reading system provides comprehensive utilities for parsing binary data, handling legacy character encodings, and performing low-level file operations. For details, see [Binary Reading System](#2.2).

| Constant | Value | Purpose |
|----------|-------|---------|
| `_BE` | `true` | Big-Endian byte order [db/read:11]() |
| `_LE` | `false` | Little-Endian byte order [db/read:11]() |
| `CS_ALL` | `true` | charStat requires all characters [db/read:15]() |
| `TOEOF` | `-1` | Search until End of File [db/read:17]() |

The framework includes a vast collection of legacy code pages including `CP437`, `CP866`, `CP1251`, `KOI8R`, and specialized sets like `CPSpeccy` or `CPATASCII` [db/read:21-102](). Chunk parsers, byte code parsers, and `BitReader` utilities build directly upon these foundational tables [db/Binary/audio.1.sg:10-12]().

Sources: [db/read:11-102](), [db/read:114-120](), [db/Binary/audio.1.sg:10-12]()

## Analysis Objects and APIs

DiE exposes file analysis capabilities through high-level JavaScript objects that wrap internal C++ logic. For details, see [Analysis Objects and APIs](#2.3).

**Analysis Object Hierarchy**
```mermaid
graph TB
    subgraph "Base Analysis"
        Binary["Binary Class"]
    end
    
    subgraph "Format Specialized"
        PE["PE Class"]
        ELF["ELF Class"]
        MACH["MACH Class"]
        MSDOS["MSDOS Class"]
    end
    
    Binary -- "Inherited by" --> PE
    Binary -- "Inherited by" --> ELF
    Binary -- "Inherited by" --> MACH
    MSDOS -- "Inherited by" --> PE
```

- **Binary Class**: The base class for all file analysis, providing `compare()`, `findSignature()`, and basic `readByte()` methods [help/Binary.md:1-15]().
- **PE Class**: Extends Binary with Windows-specific logic like `isNET()`, `getSectionName()`, and resource parsing [help/PE.md:5-18]().
- **ELF/MACH Classes**: Provide Unix and macOS specific header and segment analysis [help/ELF.md:1-20](), [help/MACH.md:1-20]().

Sources: [help/Binary.md:1-15](), [help/PE.md:5-18](), [help/ELF.md:1-20](), [help/MACH.md:1-20]()

## Language Detection Integration

The framework includes a language detection system that manages programming language identification with conflict resolution.

| Function | Purpose |
|----------|---------|
| `_isLangPresent(sLang)` | Check if a language has already been detected [db/language:9]() |
| `_setLang(sLang, sVersion)` | Records the programming language used to create the file [db/_init:88-94]() |
| `_isLangDetected()` | Returns the count of unique languages identified [db/language:13]() |

Sources: [db/language:9-49](), [db/_init:88-94]()

## Integration Points

The Core Framework provides integration points for higher-level detection systems through standardized interfaces.

**Detection Rule Integration**
```mermaid
graph TB
    subgraph "Detection Rule (.sg file)"
        detect_func["function detect()"]
        meta_call["meta('type', 'name')"]
        X_compare["X.compare('magic')"]
        res_call["return result()"]
    end
    
    subgraph "Core Framework"
        meta_impl["meta() implementation"]
        X_proxy["X (Alias for PE/Binary)"]
        result_impl["result() implementation"]
    end
    
    detect_func --> meta_call
    meta_call --> meta_impl
    detect_func --> X_compare
    X_compare --> X_proxy
    detect_func --> res_call
    res_call --> result_impl
```
Sources: [db/Binary/audio.1.sg:9-29](), [db/Binary/graphics.1.sg:4-30](), [db/_init:38-107]()

---

# Page: Detection Engine

# Detection Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [db/APK/_init](db/APK/_init)
- [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg](db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg)
- [db/Binary/audio.1.sg](db/Binary/audio.1.sg)
- [db/Binary/formats.1.sg](db/Binary/formats.1.sg)
- [db/Binary/graphics.1.sg](db/Binary/graphics.1.sg)
- [db/COM/_init](db/COM/_init)
- [db/DEX/_init](db/DEX/_init)
- [db/ELF/_ELF.0.sg](db/ELF/_ELF.0.sg)
- [db/ELF/_init](db/ELF/_init)
- [db/IPA/_init](db/IPA/_init)
- [db/JAR/_init](db/JAR/_init)
- [db/LE/_LE.0.sg](db/LE/_LE.0.sg)
- [db/LE/_init](db/LE/_init)
- [db/LX/_LX.0.sg](db/LX/_LX.0.sg)
- [db/LX/_init](db/LX/_init)
- [db/MACH/_MACH.0.sg](db/MACH/_MACH.0.sg)
- [db/MACH/_init](db/MACH/_init)
- [db/MSDOS/_MSDOS.0.sg](db/MSDOS/_MSDOS.0.sg)
- [db/MSDOS/_init](db/MSDOS/_init)
- [db/NE/_NE.0.sg](db/NE/_NE.0.sg)
- [db/NE/_init](db/NE/_init)
- [db/PE/_FixDetects.9.sg](db/PE/_FixDetects.9.sg)
- [db/PE/_PE.0.sg](db/PE/_PE.0.sg)
- [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg](db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg)
- [db/PE/_init](db/PE/_init)
- [db/PE/library_GoldSrc.3.sg](db/PE/library_GoldSrc.3.sg)
- [db/PE/tool_ImpRec.6.sg](db/PE/tool_ImpRec.6.sg)
- [db/ZIP/_init](db/ZIP/_init)
- [db/_db_caching](db/_db_caching)
- [db/_debug](db/_debug)
- [db/_init](db/_init)
- [db/_runtime_helpers](db/_runtime_helpers)
- [db/bytecodeparsers](db/bytecodeparsers)
- [db/cab](db/cab)
- [db/chunkparsers](db/chunkparsers)
- [db/language](db/language)
- [db/read](db/read)
- [db/soundchips](db/soundchips)
- [db/zip-file](db/zip-file)

</details>



The Detection Engine forms the core architectural component of Detect-It-Easy (DiE). It is responsible for bootstrapping the DiE-JS runtime environment, orchestrating the `meta()` / `detect()` / `result()` script lifecycle, executing signature matching and heuristic scans, managing result registration with duplicate-threshold safeguards, and applying post-scan corrections via `_FixDetects`.

## Bootstrap and Script Lifecycle

Detection rules are evaluated within a sandboxed JavaScript runtime environment initialized by `db/_init`. Every rule script follows a strict lifecycle governed by three core functions: `meta()` for metadata registration, `detect()` as the rule entry point, and `result()` for committing findings.

```mermaid
graph TB
    subgraph "Rule Script Execution"
        A["Script Load"] --> B["meta(sTypeInput, sNameInput, ...)"]
        B --> C["detect()"]
        C --> D{{"bDetected == true?"}}
        D -->|Yes| E["result()"]
        D -->|No| F["result() (Resets State)"]
        E --> G["_setResult() & _setLang()"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
**Figure 1: Detection Script Lifecycle (`db/_init`)**
Sources: [db/_init:28-107]()

- `meta(sTypeInput, sNameInput, sVersionInput, sOptionsInput, sLangInput, sLangVersionInput)`: Initializes or resets global detection attributes (`sType`, `sName`, `sVersion`, `sOptions`, `sLang`, `sLangVersion`) and sets `bDetected = false` [db/_init:38-57]().
- `detect()`: The primary entry point function implemented by individual `.sg` rule files [db/Binary/audio.1.sg:27-34](). It performs file format queries, signature comparisons, and bytecode parsing.
- `result()`: Finalizes execution. If `bDetected` is true, it checks duplicate thresholds via `oDuplicateResultThresholds`, registers the finding via `_setResult()`, and assigns programming languages via `_setLang()`. Regardless of match status, it resets temporary state variables [db/_init:75-107]().

## Signature Matching and Result Registration

The engine exposes global file and binary wrappers (`File`, `X`, `PE`, `Binary`, `MSDOS`, etc.) that allow scripts to execute pattern matching against target files.

```mermaid
graph LR
    subgraph "Code Entity Space"
        X_c["X.c() / Binary.compare()"] --> MatchCheck{"Signature Match?"}
        MatchCheck -->|Yes| SetFlag["bDetected = 1"]
        SetFlag --> CallResult["result()"]
        CallResult --> RegCheck{{"_getNumberOfResults(sType)"}}
        RegCheck -->|Below Threshold| Commit["_setResult(sType, sName, ...)"`
        RegCheck -->|Exceeds Threshold| Drop["Return resultValue"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
**Figure 2: Signature Matching and Threshold Enforcement**
Sources: [db/_init:18-107](), [db/Binary/audio.1.sg:27-37]()

To prevent result pollution and noisy output, the engine implements duplicate thresholds defined in `oDuplicateResultThresholds`:
- `tool`: Max 2 entries [db/_init:19-19]()
- `linker`: Max 1 entry [db/_init:20-20]()
- `compiler`: Max 2 entries [db/_init:21-21]()
- `packer`: Max 2 entries [db/_init:22-22]()
- `cryptor`: Max 2 entries [db/_init:23-23]()
- `protector` / `protection`: Max 3 entries [db/_init:24-25]()

## Caching Infrastructure (`_db_caching`)

To optimize repetitive scan operations, complex structural analyses (such as PE header parsing, .NET metadata inspection, and heuristic checks) use caching maps. For instance, `__GenericHeuristicAnalysis_By_DosX.7.sg` utilizes `PE_Cached` and `initializeCache()` to store intermediate analysis state [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:98-123](). 

The database compilation and minification pipeline (`autotools/dbcompiler`) implements parallel file processing and content hashing using checksum utilities to invalidate stale cache entries across rule updates.

Sources: [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:97-123](), [autotools/dbcompiler/task.js:56-120]()

## False Positive Correction (`_FixDetects`)

Once individual rule scripts execute and register their primary findings, format-specific post-processing scripts such as `db/PE/_FixDetects.9.sg` execute to resolve conflicting detections or known false positives.

```mermaid
graph TB
    subgraph "Code Entity Space"
        FD["detect() in _FixDetects.9.sg"] --> RFP["removeFalsePositive()"]
        RFP --> CheckPres{{"_isResultPresent() matches?"}}
        CheckPres -->|Yes| RemRes["_removeResult()"]
        FD --> CompCheck{{"Compiler count > 1?"}}
        CompCheck -->|Yes| RemVC["_removeResult('compiler', 'Microsoft Visual C/C++')"]
        FD --> VSCheck{{"MSIL/C# & Visual Studio present?"}}
        VSCheck -->|Yes| SetCS["_setLang('C#')"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
**Figure 3: Post-Processing and False Positive Resolution (`_FixDetects.9.sg`)**
Sources: [db/PE/_FixDetects.9.sg:6-41]()

The `removeFalsePositive()` function evaluates structural rule dependencies, such as ensuring that generic linker anomalies or conflicting tool signatures (e.g., "AHpacker" vs "ExE Pack", or "Turbo Linker" vs "Microsoft Linker") are reconciled before final output generation [db/PE/_FixDetects.9.sg:7-41]().

Sources: [db/PE/_FixDetects.9.sg:1-41]()

---

# Page: Binary Reading System

# Binary Reading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg](db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg)
- [db/Binary/audio.1.sg](db/Binary/audio.1.sg)
- [db/Binary/formats.1.sg](db/Binary/formats.1.sg)
- [db/Binary/graphics.1.sg](db/Binary/graphics.1.sg)
- [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg](db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg)
- [db/PE/_init](db/PE/_init)
- [db/PE/library_GoldSrc.3.sg](db/PE/library_GoldSrc.3.sg)
- [db/PE/tool_ImpRec.6.sg](db/PE/tool_ImpRec.6.sg)
- [db/_db_caching](db/_db_caching)
- [db/_debug](db/_debug)
- [db/_init](db/_init)
- [db/_runtime_helpers](db/_runtime_helpers)
- [db/bytecodeparsers](db/bytecodeparsers)
- [db/cab](db/cab)
- [db/chunkparsers](db/chunkparsers)
- [db/language](db/language)
- [db/read](db/read)
- [db/soundchips](db/soundchips)
- [db/zip-file](db/zip-file)
- [dbs_min/db/Binary/audio.1.sg](dbs_min/db/Binary/audio.1.sg)
- [dbs_min/db/Binary/format_video.MOV.1.sg](dbs_min/db/Binary/format_video.MOV.1.sg)
- [dbs_min/db/PE/_FixDetects.9.sg](dbs_min/db/PE/_FixDetects.9.sg)
- [dbs_min/db/_init](dbs_min/db/_init)
- [dbs_min/db/_runtime_helpers](dbs_min/db/_runtime_helpers)
- [dbs_min/db/bytecodeparsers](dbs_min/db/bytecodeparsers)
- [dbs_min/db/chunkparsers](dbs_min/db/chunkparsers)
- [dbs_min/db/rar-file](dbs_min/db/rar-file)
- [dbs_min/db/read](dbs_min/db/read)

</details>



The Binary Reading System provides core utilities for reading and manipulating binary data, handling character encodings, and performing low-level file operations in Detect-It-Easy. This system forms the foundation for all file analysis operations, providing standardized interfaces for accessing file data, converting between character encodings, and performing common binary data operations.

For information about the higher-level analysis objects that use these reading utilities, see [Analysis Objects and APIs](#2.3). For details about the detection engine that orchestrates these operations, see [Detection Engine](#2.1).

## Core Reading Architecture

The Binary Reading System is implemented primarily in `db/read` and provides a comprehensive set of utilities for binary file analysis, bytecode/chunk parsers, and character encodings.

```mermaid
graph TB
    subgraph "BinaryReadingSystem"
        FileAccess["FileAccessLayer"]
        CharEnc["CharacterEncodingSystem"]
        BitReader["BitReader"]
        DataValidators["DataValidationFunctions"]
        Utils["UtilityFunctions"]
    end
    
    subgraph "EncodingTables"
        CP437["CP437"]
        CP866["CP866"] 
        CP1251["CP1251"]
        CP1252["CP1252"]
        OtherTables["OtherEncodingTables"]
    end
    
    subgraph "CoreFunctions"
        decEncoding["decEncoding()"]
        decAnsi["decAnsi()"]
        readVarUInt["readVarUInt()"]
        charStat["charStat()"]
        isWithin["isWithin()"]
    end
    
    subgraph "UtilityFunctions"
        Hex["Hex()"]
        Bin["Bin()"]  
        Oct["Oct()"]
        Base64["toBase64()"]
        CRC["CRCFunctions"]
    end
    
    FileAccess --> BitReader
    CharEnc --> CP437
    CharEnc --> CP866
    CharEnc --> CP1251
    CharEnc --> CP1252
    CharEnc --> OtherTables
    
    CharEnc --> decEncoding
    CharEnc --> decAnsi
    
    FileAccess --> readVarUInt
    DataValidators --> charStat
    DataValidators --> isWithin
    
    Utils --> Hex
    Utils --> Bin
    Utils --> Oct
    Utils --> Base64
    Utils --> CRC
```

Sources: [db/read:1-948]()

## Character Encoding System

The system provides comprehensive support for legacy character encodings commonly found in binary files and legacy software.

### Encoding Tables

The character encoding system includes predefined tables for various legacy encodings, starting from `0x7F` to ensure coverage of undefined characters in standard sets [db/read:19-20]().

| Encoding | Constant | Description | Usage Context |
|----------|----------|-------------|---------------|
| CP437 | `CP437` | IBM PC/DOS US [db/read:21-25]() | Default DOS encoding |
| CP866 | `CP866` | DOS Cyrillic [db/read:26-30]() | Russian DOS systems |
| CP1251 | `CP1251` | Windows Cyrillic [db/read:31-35]() | Russian Windows |
| CP1252 | `CP1252` | Western European [db/read:36-40]() | Windows ANSI |
| KOI8-R | `KOI8R` | RFC 1489 [db/read:41-45]() | Morse code based Russian |
| JIS X 0201 | `JISX0201` | Half-width katakana [db/read:46-50]() | Japanese systems |
| Commodore PET | `CPFullCPETshifted` | PETSCII [db/read:75-93]() | 8-bit home computers |
| ZX Spectrum | `CPSpeccy` | Sinclair Spectrum tokens [db/read:94-102]() | Tracker/Code analysis |

```mermaid
graph LR
    subgraph "EncodingProcessing"
        decEncoding["decEncoding(ansi, dectbl, zstop, tbl01F)"]
        decAnsi["decAnsi(ofs, len, dectbl, zstop, tbl01F)"]
    end
    
    subgraph "ControlCharacterTables"
        Chars0to1F["Chars0to1F"]
        Chars0to1FLF["Chars0to1FLF"]
        Chars0to1FCRLF["Chars0to1FCRLF"]
        Chars0to1FSpeccy["Chars0to1FSpeccy"]
    end
    
    subgraph "PlatformSpecificEncodings"
        CPAmiga["CPAmiga"]
        CPRISCOS["CPRISCOS"]
        CPSpeccy["CPSpeccy"]
        CPAtariST["CPAtariST"]
    end
    
    decEncoding --> Chars0to1F
    decEncoding --> CPAmiga
    decAnsi --> decEncoding
    
    Chars0to1F --> Chars0to1FLF
    Chars0to1F --> Chars0to1FCRLF
    Chars0to1F --> Chars0to1FSpeccy
```

Sources: [db/read:20-112]()

### Core Encoding Functions

The `decEncoding()` function converts byte arrays to JavaScript strings using specified encoding tables [db/read:114-119]():

- **Parameters**: `ansi` (byte array), `dectbl` (encoding table), `zstop` (null termination), `tbl01F` (control character table).
- **Returns**: Decoded string suitable for JavaScript processing.
- **Special handling**: Supports 7-bit variations, shift states, and platform-specific character mappings.

The `decAnsi()` function provides direct file reading with encoding conversion:

- **Parameters**: `ofs` (file offset), `len` (byte count), `dectbl` (encoding table), additional options.
- **Returns**: Decoded string from file data.
- **Usage**: Primary interface for reading encoded strings from files.

Sources: [db/read:93-155]()

## BitReader Class

The `BitReader` class provides bit-level access to binary data with support for different endianness modes [db/read:267-306]().

```mermaid
graph TD
    subgraph "BitReaderClass"
        Constructor["BitReader(nOffset, nEndian)"]
        Properties["Properties"]
        Methods["Methods"]
    end
    
    subgraph "BitReaderProperties"
        n["n: bits in buffer"]
        buf["buf: bit buffer"]
        offset["offset: file position"]
        endian["endian: _BE or _LE"]
    end
    
    subgraph "BitReaderMethods"
        init["init(nOffset)"]
        read["read(nBits)"]
        consume["consume(nBytes)"]
        seek["seek(nOfs)"]
        bseek["bseek(nOfs)"]
    end
    
    Constructor --> Properties
    Constructor --> Methods
    
    Properties --> n
    Properties --> buf
    Properties --> offset
    Properties --> endian
    
    Methods --> init
    Methods --> read
    Methods --> consume
    Methods --> seek
    Methods --> bseek
```

### BitReader Usage Patterns

The BitReader supports both little-endian (`_LE`) and big-endian (`_BE`) bit ordering [db/read:11]():

- **Little-endian mode**: Bits are read from LSB, suitable for formats like Deflate.
- **Big-endian mode**: Bits are read from MSB, used in formats like OGG/FLAC.
- **Buffer management**: Automatically manages bit buffer and byte alignment.
- **File positioning**: Provides both byte-level and bit-level seeking.

Sources: [db/read:11-14](), [db/read:267-306]()

## Data Validation Functions

The system provides comprehensive data validation and analysis functions for determining data characteristics.

### Character Statistics

The `charStat()` function analyzes character sequences to determine their composition [db/read:563-604]():

```mermaid
graph LR
    subgraph "CharStatFunction"
        Input["InputStringOrArray"]
        Analysis["CharacterAnalysis"]
        Categories["CharacterCategories"]
        Output["ClassificationString"]
    end
    
    subgraph "CharacterCategories"
        zeros["'00': null bytes"]
        tabs["'t ': tabs/spaces"]
        ascii["'asc': ASCII printable"]
        extended["'xsc': extended ASCII"]
        numeric["'num': numerical"]
        control["'ctl': control chars"]
        foreign["'foreign': high-bit set"]
    end
    
    Input --> Analysis
    Analysis --> Categories
    Categories --> zeros
    Categories --> tabs
    Categories --> ascii
    Categories --> extended
    Categories --> numeric
    Categories --> control
    Categories --> foreign
    Categories --> Output
```

**Return Values**:
- `"allnum"`: Entirely numerical content.
- `"allasc"`: Pure ASCII text.
- `"allxsc"`: Extended ASCII compatible.
- `"allforeign"`: Non-ASCII encoding detected.
- `"any"`: Mixed or unclassifiable content.

Sources: [db/read:563-604]()

### Range Validation Functions

The system provides precise range checking functions:

- **`isWithin(a, mina, maxa)`**: Inclusive range check using `<=` operators [db/read:167-173]().
- **`isInside(a, mina, maxa)`**: Exclusive range check using `<` operators [db/read:176-182]().
- **Usage**: Critical for validating file format fields and preventing buffer overflows.

Sources: [db/read:167-182]()

## Utility Functions

### Number Formatting

The system provides standardized number formatting for debugging and output [db/read:185-225]():

| Function | Purpose | Format | Example |
|----------|---------|--------|---------|
| `Hex(a, padz)` | Hexadecimal | Zero-padded with 'h' suffix | `"0042h"` |
| `Bin(a, padz)` | Binary | Zero-padded with 'b' suffix | `"1010b"` |
| `Oct(a, padz)` | Octal | Zero-padded with 'o' suffix | `"755o"` |

### Advanced Data Operations

```mermaid
graph TB
    subgraph "AdvancedUtilities"
        VarInt["VariableLengthIntegers"]
        Arrays["ArrayProcessing"]
        Gaps["GapAnalysis"]
        Intersections["IntersectionDetection"]
        Base64Ops["Base64Operations"]
    end
    
    subgraph "UtilityFunctionsList"
        readVarUInt["readVarUInt(ofs)"]
        outArray["outArray(a, base, pad)"]
        findGaps["findGaps(lst, mingap)"]
        findIntersections["findIntersections(lst, detectone)"]
        toBase64["toBase64(buf)"]
    end
    
    VarInt --> readVarUInt
    Arrays --> outArray
    Gaps --> findGaps
    Intersections --> findIntersections
    Base64Ops --> toBase64
```

### Variable-Length Integer Reading

The `readVarUInt()` function reads MIDI-style variable-length quantities [db/read:241-250]():

- **Format**: 7 bits of data per byte, with continuation bit in MSB.
- **Returns**: `[length, value]` array where length indicates bytes consumed.
- **Error handling**: Returns `[0, value]` for invalid data.
- **Usage**: Common in multimedia formats and compressed data streams.

Sources: [db/read:241-250]()

## Bytecode and Chunk Parsers

In addition to base reading utilities, the system includes dedicated bytecode and chunk parsers (such as `db/bytecodeparsers` and `db/chunkparsers`) used for deep inspection of tracker modules, sound chips, and complex binary formats [db/bytecodeparsers:6-15]().

- **`parseMUAP98()`**: Parses PC98xx MUAP tracker bytecode streams and checks command validity [db/bytecodeparsers:100-104]().
- **Constants**: `BCParseToReasonable`, `BCParseToEoF`, `BCParseToEndMarker`, and `BCInvalidFormat` control parser loop execution boundaries [db/bytecodeparsers:18-22]().

Sources: [db/bytecodeparsers:6-104]()

## Integration with Detection System

The Binary Reading System integrates with the detection rules via the `Binary` class API [db/Binary/audio.1.sg:35-155]().

```mermaid
graph TB
    subgraph "DetectionIntegration"
        FileObject["X (PE / Binary Object)"]
        ReadingSystem["BinaryReadingSystem db/read"]
        DetectionRules["DetectionRules .sg"]
    end
    
    subgraph "UsagePatterns"
        DirectAccess["X.U8(), X.U16(), X.U32()"]
        EncodedStrings["X.SA(), X.SC()"]
        PatternMatching["X.fSig(), X.c()"]
        CustomReading["decAnsi(), charStat()"]
    end
    
    FileObject --> ReadingSystem
    ReadingSystem --> DetectionRules
    
    DetectionRules --> DirectAccess
    DetectionRules --> EncodedStrings  
    DetectionRules --> PatternMatching
    DetectionRules --> CustomReading
```

### Common Usage Patterns

Detection scripts commonly use Binary Reading System functions for:

1. **String extraction**: `X.SC(offset, length, 'CP437')` for legacy text [db/Binary/audio.1.sg:121-122]().
2. **Data validation**: `isWithin()` to verify version ranges [db/Binary/audio.1.sg:55]().
3. **Pattern analysis**: Searching for signatures like `X.c("'[1tracker module]'0D0A")` [db/Binary/audio.1.sg:35]().
4. **Bytecode parsing**: Using `db/bytecodeparsers` for sanity checks on executable data [db/bytecodeparsers:6-15]().

Sources: [db/Binary/audio.1.sg:35-155](), [db/bytecodeparsers:6-15]()

---

# Page: Analysis Objects and APIs

# Analysis Objects and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Binary/_init](db/Binary/_init)
- [db/NPM/_NPM.0.sg](db/NPM/_NPM.0.sg)
- [db/NPM/_init](db/NPM/_init)
- [help/APK.md](help/APK.md)
- [help/Archive.md](help/Archive.md)
- [help/Binary.js](help/Binary.js)
- [help/Binary.md](help/Binary.md)
- [help/COM.md](help/COM.md)
- [help/DOTNET.md](help/DOTNET.md)
- [help/ELF.js](help/ELF.js)
- [help/ELF.md](help/ELF.md)
- [help/Global.js](help/Global.js)
- [help/Global.md](help/Global.md)
- [help/JAR.md](help/JAR.md)
- [help/LE.md](help/LE.md)
- [help/MACH.js](help/MACH.js)
- [help/MACH.md](help/MACH.md)
- [help/MSDOS.js](help/MSDOS.js)
- [help/MSDOS.md](help/MSDOS.md)
- [help/NE.md](help/NE.md)
- [help/PE.js](help/PE.js)
- [help/PE.md](help/PE.md)
- [help/Signatures.md](help/Signatures.md)
- [help/Util.md](help/Util.md)

</details>



This document covers the programmatic interfaces that Detect-It-Easy provides to signature scripts for file analysis. These APIs consist of analysis objects (`Binary`, `PE`, `ELF`, `MACH`, `DOTNET`, `MSDOS`, `NE`, etc.) and global utility functions that enable comprehensive file format detection and analysis.

For information about the underlying detection engine architecture, see [Detection Engine](#2.1). For details about low-level binary reading operations, see [Binary Reading System](#2.2).

Sources: [help/Binary.md:1-3](), [help/PE.md:1-9](), [help/Global.md:1-3](), [help/DOTNET.md:1-5]()

## Object Hierarchy and Inheritance Model

DiE's analysis APIs are built around a hierarchical object model where format-specific classes inherit functionality from base classes, providing both common operations and specialized analysis capabilities.

```mermaid
graph TD
    Binary["Binary (help/Binary.js)"] --> PE["PE (help/PE.js)"]
    Binary --> ELF["ELF (help/ELF.js)"]
    Binary --> MACH["MACH (help/MACH.js)"]
    Binary --> MSDOS["MSDOS (help/MSDOS.js)"]
    Binary --> DOTNET["DOTNET (help/DOTNET.md)"]
    MSDOS --> PE
    MSDOS --> NE["NE (help/NE.md)"]
    Global["Global (help/Global.md)"] -.-> ScriptContext["Script Execution Context"]
```

**Inheritance Characteristics:**
- All format-specific classes inherit `Binary` class methods with their own format prefix (e.g., `Binary.compareEP` maps to format-specific methods like `PE.compareEP` or `ELF.compareEP`) [help/PE.md:7-7](), [help/ELF.md:6-6](), [help/DOTNET.md:9-9]().
- `PE` and `NE` formats also inherit functions from the `MSDOS` class [help/PE.md:8-8](), [help/NE.md:4-4]().
- Each class provides specialized methods for its respective file format parser.
- Global functions are available universally across all script evaluation contexts [help/Global.md:3-3]().

Sources: [help/Binary.md:1-3](), [help/PE.md:5-9](), [help/ELF.md:5-6](), [help/MSDOS.js:1-5](), [help/Global.md:1-11](), [help/DOTNET.md:7-9](), [help/NE.md:3-4]()

## Binary Class Foundation

The `Binary` class serves as the foundational analysis object, providing core file manipulation, signature searching, hash calculation, and data reading capabilities that all other format-specific classes inherit [help/Binary.md:1-3](), [help/Binary.js:1-12]().

### Core API Categories

| Category | Key Methods | Purpose |
|----------|-------------|---------|
| **File Information** | `getSize()`, `getFileBaseName()`, `getFileDirectory()` | Basic file property and path extraction [help/Binary.md:18-19](), [help/Binary.js:86-94]() |
| **Binary Comparison** | `compare()`, `compareEP()`, `findSignature()`, `isSignaturePresent()` | Hexadecimal pattern matching and scanning [help/Binary.md:27-28](), [help/Binary.md:91-92](), [help/Binary.md:111-137]() |
| **Data Reading** | `readByte()`, `readDword()`, `read_uint32()`, `read_float()` | Raw typed data access with endianness support [help/Binary.md:146-191]() |
| **String Operations** | `getString()`, `findString()` | Text extraction and string searching [help/Binary.js:70-76](), [help/Binary.js:124-132]() |
| **Hash Functions** | `calculateMD5()`, `calculateEntropy()` | Cryptographic hashing and entropy analysis [help/Binary.js:7-19]() |
| **Address Operations** | `RVAToOffset()`, `VAToOffset()` | Address translation helpers [help/ELF.md:221-231]() |

### Signature Comparison Syntax
The `compare()` method supports a rich signature notation [help/Binary.md:34-49]():
- `..` or `??`: Represent any arbitrary byte.
- `**`: Represents a non-null byte.
- `%%`: Represents an ANSI character.
- `#`: Absolute jump offset wildcard (e.g., `"68########55"`).
- `$`: Relative jump offset wildcard (e.g., `"E8$$$$$$$$55"`).
- Single quotes `'...'` for literal text matching (e.g., `"01'Test'01"`).

Sources: [help/Binary.md:16-200](), [help/Binary.js:1-184]()

## Format-Specific Analysis Classes

Each file format gets a specialized analysis class that extends `Binary` functionality with format-specific parsing structures and APIs.

### PE Class - Windows Executables

```mermaid
graph TB
    PEClass["PE (help/PE.js)"] --> Sections["Section Operations<br/>getNumberOfSections()<br/>getSectionName()<br/>isSectionNamePresent()"]
    PEClass --> Imports["Import Analysis<br/>getNumberOfImports()<br/>getImportLibraryName()<br/>isLibraryPresent()"]
    PEClass --> Resources["Resource Management<br/>getResourceSection()<br/>getManifest()<br/>getFileVersion()"]
    PEClass --> DotNet[".NET Support<br/>isNET()<br/>isNet()<br/>getNetVersion()"]
    PEClass --> Exports["Export Functions<br/>getExportSection()<br/>getExportFunctionName()"]
```

**Key PE-Specific Capabilities:**
- **Section Analysis**: Retrieve section counts [help/PE.md:86-86](), names [help/PE.md:88-88](), virtual/file sizes [help/PE.md:90-94](), and characteristic flags [help/PE.md:98-98]().
- **Import/Export Table Processing**: Calculate import table hashes (`getImportHash32()`, `getImportHash64()`) [help/PE.md:166-168]() and verify library and function presence (`isLibraryPresent()`, `isLibraryFunctionPresent()`) [help/PE.md:160-162]().
- **.NET Metadata**: Detect CLI assemblies via `isNET()` / `isNet()` [help/PE.md:40-42]().

Sources: [help/PE.md:24-171](), [help/PE.js:1-240]()

### DOTNET Class - CLI Assembly Analysis

The `DOTNET` class provides deep inspection of .NET/CLI metadata, backed by the `XCLIAssembly` format parser [help/DOTNET.md:1-3]().

| Method | Description |
|--------|-------------|
| `getNetVersion()` | Get CLI metadata version string (e.g., `"v4.0.30319"`) [help/DOTNET.md:21-21]() |
| `getNetAssemblyName()` | Get the .NET assembly name from the metadata `Assembly` table [help/DOTNET.md:25-25]() |
| `isNetStringPresent()` | Check `#Strings`/`#US` stream for a target ANSI/Unicode string [help/DOTNET.md:29-29]() |
| `isNetTypePresent()` | Verify existence of a specific managed type by namespace and name [help/DOTNET.md:49-49]() |
| `isNetMethodPresent()` | Check for specific managed methods within types [help/DOTNET.md:51-51]() |

Sources: [help/DOTNET.md:1-54]()

### ELF Class - Unix/Linux Executables

```mermaid
graph TB
    ELFClass["ELF (help/ELF.js)"] --> ELFSections["Section Management<br/>getNumberOfSections()<br/>getSectionNumber()<br/>getSectionFileOffset()"]
    ELFClass --> Programs["Program Headers<br/>getNumberOfPrograms()<br/>getProgramFileOffset()"]
    ELFClass --> ELFHeaders["ELF Header Info<br/>getElfHeader_machine()<br/>getElfHeader_type()<br/>getElfHeader_entry()"]
    ELFClass --> Libraries["Library Dependencies<br/>isLibraryPresent()<br/>getRunPath()"]
```

**ELF-Specific Features:**
- **Header Inspection**: Access target machine architecture via `getElfHeader_machine()` [help/ELF.md:117-118]() and ELF type via `getElfHeader_type()` [help/ELF.md:101-102]().
- **Dynamic Linking**: Identify required shared libraries via `isLibraryPresent()` [help/ELF.md:191-192]() and runtime search paths via `getRunPath()` [help/ELF.md:211-212]().

Sources: [help/ELF.md:17-230](), [help/ELF.js:1-265]()

### MACH Class - macOS Executables

The `MACH` class provides analysis for Apple's Mach-O executable format and universal binaries.

**Core MACH Operations:**
- `getNumberOfSections()`, `getNumberOfSegments()`: Structural segment and section analysis [help/MACH.md:9-13]().
- `isLibraryPresent()`: Library dependency checking [help/MACH.md:5-5]().
- `getLibraryCurrentVersion()`: Library version extraction [help/MACH.md:25-25]().
- `getEntryPointOffset()`: Entry point file offset identification [help/MACH.js:230-230]().

Sources: [help/MACH.md:1-40](), [help/MACH.js:1-240]()

### MSDOS and NE Classes - Legacy Executables

The `MSDOS` class handles MS-DOS MZ executables and provides foundational checks used by newer formats.
- **Format Detection**: `isNE()`, `isLE()`, `isLX()` [help/MSDOS.js:117-127]().
- **NE (New Executable)**: Inherits from both `Binary` and `MSDOS`, offering specialized routines like `isDll()`, `isDriver()`, `isFont()`, and table presence checks [help/NE.md:3-18]().

Sources: [help/MSDOS.js:1-148](), [help/NE.md:1-18]()

Sources: [help/PE.md:24-171](), [help/PE.js:1-240](), [help/DOTNET.md:1-54](), [help/ELF.md:17-230](), [help/MACH.md:1-40](), [help/MSDOS.js:1-148](), [help/NE.md:1-18]()

## Global Functions and Script Utilities

Global functions provide script management, logging, result registration, and environment detection capabilities available across all analysis rule contexts [help/Global.md:1-3]().

### Script Management Functions

```mermaid
graph LR
    Global["Global (help/Global.md)"] --> Include["includeScript()<br/>Load external scripts"]
    Global --> Results["Result Functions<br/>_setResult()<br/>_isResultPresent()<br/>result()"]
    Global --> Logging["Logging & Debug<br/>_log()<br/>_encodingList()"]
    Global --> Control["Scan Control<br/>_isStop<br/>_breakScan()"]
```

### Key Global Functions

| Function | Purpose | Usage Example |
|----------|---------|---------------|
| `includeScript(name)` | Load additional helper scripts [help/Global.md:15-15]() | `includeScript("PE");` |
| `_setResult(type, name, ver, opt)` | Register a detection result [help/Global.md:57-58]() | `_setResult("Packer", "UPX", "3.95", "");` |
| `_log(message)` | Output debug information to console/log [help/Global.md:29-30]() | `_log("Size: " + Binary.getSize());` |
| `_isStop` | Check whether scan cancellation was requested [help/Global.md:107-107]() | `if (_isStop) return;` |
| `_getOS()` | Retrieve current operating system identifier [help/Global.md:168-169]() | `var os = _getOS();` |

Sources: [help/Global.md:12-185](), [help/Global.js:1-24]()

## Analysis Object Usage in Detection Scripts

Detection scripts follow a standardized lifecycle within DiE's detection engine.

### Script Execution Flow

```mermaid
graph TD
    ScriptStart["Script Execution Starts"]
    
    ScriptStart --> ObjectAccess["Access Analysis Object<br/>(PE, ELF, Binary, DOTNET)"]
    ObjectAccess --> FileAnalysis["File Analysis<br/>compare(), findSignature()<br/>getSectionName(), etc."]
    FileAnalysis --> Detection["Detection Logic<br/>Pattern matching<br/>Metadata evaluation"]
    Detection --> ResultSet["Register Results<br/>_setResult(type, name, version, options)<br/>bDetected = true"]
    ResultSet --> Return["return result()"]
    
    ObjectAccess --> GlobalFuncs["Global Functions<br/>_log(), includeScript()"]
    GlobalFuncs --> FileAnalysis
```

### Example: .NET Obfuscator Detection
Using the `DOTNET` class for high-level metadata inspections in a signature script [help/DOTNET.md:61-73]():

```javascript
meta("protector", "ConfuserEx");

function detect() {
    if (DOTNET.isNetGlobalCctorPresent()) {
        if (DOTNET.isNetStringPresent("ConfuserEx")) {
            sName = "ConfuserEx";
            sVersion = DOTNET.getNetVersion();
            bDetected = true;
        }
    }
    return result();
}
```

Sources: [help/DOTNET.md:55-86](), [help/Global.md:52-56](), [help/Binary.md:51-89]()

---

# Page: File Format Analysis

# File Format Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Binary/_init](db/Binary/_init)
- [db/ELF/_ELF.0.sg](db/ELF/_ELF.0.sg)
- [db/LE/_LE.0.sg](db/LE/_LE.0.sg)
- [db/LX/_LX.0.sg](db/LX/_LX.0.sg)
- [db/MACH/_MACH.0.sg](db/MACH/_MACH.0.sg)
- [db/MSDOS/_MSDOS.0.sg](db/MSDOS/_MSDOS.0.sg)
- [db/NE/_NE.0.sg](db/NE/_NE.0.sg)
- [db/NPM/_NPM.0.sg](db/NPM/_NPM.0.sg)
- [db/NPM/_init](db/NPM/_init)
- [db/PE/_PE.0.sg](db/PE/_PE.0.sg)
- [help/Archive.md](help/Archive.md)
- [help/Binary.md](help/Binary.md)
- [help/COM.md](help/COM.md)
- [help/ELF.md](help/ELF.md)
- [help/Global.md](help/Global.md)
- [help/LE.md](help/LE.md)
- [help/MACH.md](help/MACH.md)
- [help/MSDOS.md](help/MSDOS.md)
- [help/NE.md](help/NE.md)
- [help/PE.md](help/PE.md)
- [help/Signatures.md](help/Signatures.md)
- [help/Util.md](help/Util.md)

</details>



File format analysis in Detect It Easy provides specialized capabilities for analyzing different types of executable files, archives, and binary formats. This system implements format-specific analyzer classes that inherit from a common binary analysis framework, enabling deep inspection of file structures, metadata extraction, and security-oriented analysis.

For information about the underlying detection engine that orchestrates these analyzers, see [Detection Engine](#2.1). For details about the binary reading utilities that power these analyzers, see [Binary Reading System](#2.2). For comprehensive API documentation of each analyzer class, see [Analysis Objects and APIs](#2.3).

## Format Analyzer Architecture

The file format analysis system is built around a hierarchical class structure where specialized analyzers (`PE`, `ELF`, `MACH`, `MSDOS`) inherit from the core `Binary` class [help/PE.md:5-9](), [help/ELF.md:5-6](). This allows detection rules to use both generic binary methods and format-specific logic.

```mermaid
graph TB
    subgraph "Core_Analysis_Framework"
        Binary["Binary_Class"]
        MSDOS["MSDOS_Class"]
    end
    
    subgraph "Executable_Format_Analyzers"
        PE["PE_Class"]
        ELF["ELF_Class"]
        MACH["MACH_Class"]
        NE["NE_Class"]
        LX["LX_Class"]
        LE["LE_Class"]
    end
    
    Binary --> PE
    Binary --> ELF  
    Binary --> MACH
    Binary --> MSDOS
    MSDOS --> NE
    MSDOS --> LX
    MSDOS --> LE
    
    subgraph "JS_Interface_Mapping"
        J_PE["var_File_PE"]
        J_ELF["var_File_ELF"]
        J_DOS["var_File_MSDOS"]
    end
```
**Format Analyzer Inheritance and JS Interface Mapping**

In the DiE-JS framework, each format initializes its global scope by extending core binary functionalities with format-specific methods [help/PE.md:7-8](), [help/ELF.md:6]().

Sources: [help/PE.md:5-9](), [help/ELF.md:5-6]()

## Windows Portable Executable Analysis
**For details, see [PE File Analysis](#3.1)**

The `PE` class provides comprehensive analysis of Windows executables (`.exe`, `.dll`, `.sys`) [help/PE.md:1-3](). Detection rules leverage this object to identify operating system versions, specific sections like `.rossym` [db/PE/_PE.0.sg:13-16](), section properties [help/PE.md:86-98](), import tables [help/PE.md:144-155](), and linker/compiler information.

Sources: [help/PE.md:1-3](), [db/PE/_PE.0.sg:13-16]()

## Unix/Linux ELF and macOS Mach-O Analysis
**For details, see [ELF and MACH Analysis](#3.3)**

The `ELF` and `MACH` analyzers handle Unix, Linux, and macOS executable formats [help/ELF.md:1-3](), [help/MACH.md:1-3](). They allow detection scripts to query section headers [help/ELF.md:16-24](), program headers [help/ELF.md:76-81](), symbol tables, and library dependencies [help/ELF.md:189-197]().

Sources: [help/ELF.md:1-3](), [help/MACH.md:1-3]()

## Binary and Archive Analysis
**For details, see [Binary and Archive Analysis](#3.2)**

The framework includes generic analysis for files that do not follow a standard executable structure via the `Binary` class [help/Binary.md:1-3](), as well as container formats and archives. These analyzers focus on raw byte comparison [help/Binary.md:27-31](), signature searching [help/Binary.md:111-114](), and extension-based detection.

```mermaid
graph LR
    subgraph "Format_Specific_Detection"
        D_PE["PE_detect"]
        D_ELF["ELF_detect"]
        D_MACH["MACH_detect"]
        D_DOS["MSDOS_detect"]
    end

    subgraph "Logic_Implementation"
        PE_S["db_PE__PE_0_sg"]
        ELF_S["db_ELF__ELF_0_sg"]
        MACH_S["db_MACH__MACH_0_sg"]
        DOS_S["db_MSDOS__MSDOS_0_sg"]
    end

    D_PE --> PE_S
    D_ELF --> ELF_S
    D_MACH --> MACH_S
    D_DOS --> DOS_S
```
**Mapping Detection Logic to Script Files**

Each format analyzer executes primary detection scripts to identify base operating system characteristics and signatures [db/PE/_PE.0.sg:4-22](), [db/ELF/_ELF.0.sg:4-20](), [db/MSDOS/_MSDOS.0.sg:4-19]().

Sources: [help/Binary.md:1-3](), [db/PE/_PE.0.sg:4-22](), [db/ELF/_ELF.0.sg:4-20](), [db/MSDOS/_MSDOS.0.sg:4-19]()

## Legacy and Retro Platform Formats
**For details, see [Legacy and Retro Platform Formats](#3.4)**

DiE maintains specialized support for legacy formats including MS-DOS (MZ), New Executable (NE), and Linear Executable (LX/LE) [help/MSDOS.md:1-3](). The `MSDOS` object provides methods to analyze DOS stubs [help/MSDOS.md:61-78]() and Rich signatures [help/MSDOS.md:97-104]().

Sources: [help/MSDOS.md:1-3]()

---

# Page: PE File Analysis

# PE File Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Amiga/compiler_Maxon_C++.4.sg](db/Amiga/compiler_Maxon_C++.4.sg)
- [db/Amiga/cruncher_TNM_Cruncher.1.sg](db/Amiga/cruncher_TNM_Cruncher.1.sg)
- [db/Amiga/cruncher_Time_Cruncher.1.sg](db/Amiga/cruncher_Time_Cruncher.1.sg)
- [db/Amiga/cruncher_Titanics_Cruncher.1.sg](db/Amiga/cruncher_Titanics_Cruncher.1.sg)
- [db/ELF/_ELF.0.sg](db/ELF/_ELF.0.sg)
- [db/LE/_LE.0.sg](db/LE/_LE.0.sg)
- [db/LX/_LX.0.sg](db/LX/_LX.0.sg)
- [db/MACH/_MACH.0.sg](db/MACH/_MACH.0.sg)
- [db/MSDOS/_MSDOS.0.sg](db/MSDOS/_MSDOS.0.sg)
- [db/NE/_NE.0.sg](db/NE/_NE.0.sg)
- [db/PE/_Microsoft.6.sg](db/PE/_Microsoft.6.sg)
- [db/PE/_PE.0.sg](db/PE/_PE.0.sg)
- [db/PE/_debug_data.5.sg](db/PE/_debug_data.5.sg)
- [db/PE/_linkers.6.sg](db/PE/_linkers.6.sg)
- [db/PE/installer_Microsoft_Class_Installer.1.sg](db/PE/installer_Microsoft_Class_Installer.1.sg)
- [db/PE/installer_Microsoft_Compound-based_installer.1.sg](db/PE/installer_Microsoft_Compound-based_installer.1.sg)
- [db/PE/other_Microsoft_Help.1.sg](db/PE/other_Microsoft_Help.1.sg)

</details>



## Purpose and Scope

This document details the Portable Executable (PE) file analysis capabilities within Detect It Easy (DiE). The PE format is used by Windows executables (`.exe`), dynamic link libraries (`.dll`), and device drivers (`.sys`). DiE's PE analysis module provides comprehensive examination of PE file structures including sections, import/export tables, resources, and .NET metadata to identify compilers, packers, protectors, obfuscation techniques, and runtime characteristics.

The PE analysis system supports both 32-bit (PE32) and 64-bit (PE32+) executables, with specialized handling for .NET managed code assemblies via the `DOTNET` class.

Sources: [db/PE/_PE.0.sg:4-22](), [db/PE/_Microsoft.6.sg:41-85]()

## PE Class Architecture

The `PE` class provides the primary interface for analyzing PE files, inheriting from the `Binary` class and extending it with PE-specific functionality. The class is enhanced during initialization with helper methods, section arrays, and resource arrays.

### PE Class Core Methods

```mermaid
classDiagram
    class PE {
        +isDll() bool
        +isConsole() bool
        +isDriver() bool
        +isNET() bool
        +is64() bool
        +isPEPlus() bool
        +getNumberOfSections() quint16
        +getSectionName(nNumber) QString
        +getSectionFileOffset(nNumber) quint32
        +getSectionFileSize(nNumber) quint32
        +getSectionCharacteristics(nNumber) quint32
        +isSectionNamePresent(sSectionName) bool
        +getNumberOfImports() qint32
        +getImportLibraryName(nNumber) QString
        +getImportFunctionName(nImport, nFunctionNumber) QString
        +isLibraryPresent(sLibraryName) bool
        +isExportPresent() bool
        +getNumberOfExportFunctions() qint32
        +getNumberOfResources() quint32
        +getResourceOffsetByNumber(nNumber) qint64
        +getResourceSizeByNumber(nNumber) qint64
        +getResourceNameByNumber(nNumber) QString
        +isResourceNamePresent(sName) bool
        +getNETVersion() QString
        +isNETStringPresent(sString) bool
        +isNetTypePresent(sNamespace, sTypeName) bool
        +isNetGlobalCctorPresent() bool
        +RVAToOffset(nRVA) qint64
        +VAToOffset(nVA) qint64
        +OffsetToVA(nOffset) qint64
        +OffsetToRVA(nOffset) qint64
        +getAddressOfEntryPoint() quint32
        +getEntryPointOffset() qint64
        +compareEP(sSignature, nOffset) bool
    }
```

Sources: [db/PE/_Microsoft.6.sg:51-62](), [db/PE/_PE.0.sg:7-19](), [help/DOTNET.md:9-10]()

## PE Structure Components

### Section Analysis

PE sections contain the actual code and data. DiE provides comprehensive section analysis through the `Section` object structure.

```mermaid
classDiagram
    class Section {
        +Number int
        +Name string
        +VirtualSize quint32
        +VirtualAddress quint32
        +FileSize quint32
        +FileOffset quint32
        +Characteristics quint32
    }
    
    class PE {
        +section[] Section
        +getNumberOfSections() quint16
    }
    
    PE --> Section : "contains array of"
```

Sections are frequently used in detection rules to locate specific data markers. For example, the `.rdata` section is often scanned for .NET configuration strings [db/PE/_Microsoft.6.sg:51-55]().

Sources: [db/PE/_Microsoft.6.sg:51-62](), [db/PE/_Microsoft.6.sg:137-146]()

### Debug Data Analysis

DiE parses the PE Debug Directory to identify build artifacts and symbol information. The script `_debug_data.5.sg` iterates through records using `PE.getNumberOfDebugDataRecords()` [db/PE/_debug_data.5.sg:11-15]().

Common debug types handled include:
*   **CODEVIEW**: Typically points to PDB files [db/PE/_debug_data.5.sg:28-28]().
*   **VC_FEATURE**: Visual C++ specific metadata [db/PE/_debug_data.5.sg:29-29]().
*   **Borland TDS**: Turbo Debugger Symbols, identified by the `0x52FB` magic word at the data offset [db/PE/_debug_data.5.sg:73-81]().

Sources: [db/PE/_debug_data.5.sg:1-87]()

### Resource Analysis

PE resources are accessed via the `PE.resource` array. Rules often check for specific resource types, such as ZIP archives (Type 280) in Microsoft Class Installers [db/PE/installer_Microsoft_Class_Installer.1.sg:8-10]().

Sources: [db/PE/installer_Microsoft_Class_Installer.1.sg:1-15]()

## .NET Metadata Analysis

Managed executables are analyzed using the `DOTNET` class, which is backed by the `XCLIAssembly` format [help/DOTNET.md:3-5]().

### DOTNET Class Reference

| Function | Description |
| :--- | :--- |
| `getNetVersion()` | Gets CLI metadata version (e.g., `v4.0.30319`) [help/DOTNET.md:21-21]() |
| `isNetStringPresent(s)` | Checks for ANSI string in `#Strings` or `#US` stream [help/DOTNET.md:29-29]() |
| `isNetGlobalCctorPresent()` | Checks for `<Module>::.cctor` [help/DOTNET.md:47-47]() |
| `isNetTypePresent(ns, name)` | Checks for a specific .NET type [help/DOTNET.md:49-49]() |
| `isNetMethodPresent(ns, t, m)` | Checks for a specific .NET method [help/DOTNET.md:51-51]() |

### Advanced .NET Detection Logic

Detection rules like `_Microsoft.6.sg` use complex logic to differentiate between .NET Framework and .NET Core.

```mermaid
graph TD
    A["PE.isNet()"] -->|Yes| B{"Find Config Offset"}
    B --> C["findNetFrameworkConfigOffset()
    Search for '.NETFramework,Version=v'"]
    B --> D["findNetCoreConfigOffset()
    Search for '.NETCoreApp,Version=v' in .rdata"]
    C --> E["Extract Version String"]
    D --> E
    E --> F["PE.getNETVersion()
    Appends CLR version"]
```

Sources: [db/PE/_Microsoft.6.sg:50-130](), [help/DOTNET.md:1-54]()

## Detection Engine Integration

The PE analysis results are refined through a verification phase to remove false positives and resolve overlaps.

### False Positive Resolution Flow

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        Engine["DetectionEngine"]
        FixScript["_FixDetects.9.sg"]
        ResTable["_setResult()"]
    end

    subgraph "Natural Language Logic"
        CheckFP["removeFalsePositive()"]
        IsRes["_isResultPresent()"]
        RemRes["_removeResult()"]
    end

    Engine --> FixScript
    FixScript --> IsRes
    IsRes -->|Conflict Found| RemRes
    RemRes --> ResTable
```

Sources: [db/PE/_linkers.6.sg:11-102](), [db/PE/_PE.0.sg:6-22]()

## Summary of Analysis Capabilities

| Feature | Code Reference |
| :--- | :--- |
| **OS Identification** | `PE.getOperationSystemName()` [db/PE/_PE.0.sg:8-9]() |
| **Rich Signature** | `PE.isRichSignaturePresent()` [db/PE/_Microsoft.6.sg:101-101]() |
| **TLS Presence** | `PE.isTLSPresent()` [db/PE/_Microsoft.6.sg:101-101]() |
| **Export Check** | `PE.isExportFunctionPresent(name)` [db/PE/_Microsoft.6.sg:157-157]() |
| **Signature Search** | `PE.findSignature(offset, size, sig)` [db/PE/_Microsoft.6.sg:60-60]() |

Sources: [db/PE/_Microsoft.6.sg:50-180](), [db/PE/_PE.0.sg:1-23](), [db/PE/_debug_data.5.sg:1-87]()

---

# Page: Binary and Archive Analysis

# Binary and Archive Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/ACE](db/ACE)
- [db/Binary/ROM_1.sg](db/Binary/ROM_1.sg)
- [db/Binary/archive_HIP.1.sg](db/Binary/archive_HIP.1.sg)
- [db/Binary/archive_PAK.1.sg](db/Binary/archive_PAK.1.sg)
- [db/Binary/audio_CXT.1.sg](db/Binary/audio_CXT.1.sg)
- [db/Binary/bin.IDA.1.sg](db/Binary/bin.IDA.1.sg)
- [db/Binary/format_Img.UDIF.1.sg](db/Binary/format_Img.UDIF.1.sg)
- [db/Binary/format_MS-DBG.1.sg](db/Binary/format_MS-DBG.1.sg)
- [db/Binary/format_MS-VHD.1.sg](db/Binary/format_MS-VHD.1.sg)
- [db/Binary/format_MS-XNA.1.sg](db/Binary/format_MS-XNA.1.sg)
- [db/Binary/format_RIFF.1.sg](db/Binary/format_RIFF.1.sg)
- [db/Binary/format_U-Boot.1.sg](db/Binary/format_U-Boot.1.sg)
- [db/Binary/format_bin.COL.1.sg](db/Binary/format_bin.COL.1.sg)
- [db/Binary/format_bin.JSC.1.sg](db/Binary/format_bin.JSC.1.sg)
- [db/Binary/format_bin.LUA.1.sg](db/Binary/format_bin.LUA.1.sg)
- [db/Binary/format_bin.SWF.1.sg](db/Binary/format_bin.SWF.1.sg)
- [db/Binary/format_doc.CHM.1.sg](db/Binary/format_doc.CHM.1.sg)
- [db/Binary/format_doc.DJVU.1.sg](db/Binary/format_doc.DJVU.1.sg)
- [db/Binary/format_doc.HLP.1.sg](db/Binary/format_doc.HLP.1.sg)
- [db/Binary/image_KTX.1.sg](db/Binary/image_KTX.1.sg)
- [db/Binary/shellcode_donut.1.sg](db/Binary/shellcode_donut.1.sg)
- [db/Binary/shellcode_pe_to_shellcode.1.sg](db/Binary/shellcode_pe_to_shellcode.1.sg)
- [db/CurIcoBPP](db/CurIcoBPP)
- [db/ISO9660/_ISO9660.0.sg](db/ISO9660/_ISO9660.0.sg)
- [db/ISO9660/_init](db/ISO9660/_init)
- [db/MSDOS/RAR.6.sg](db/MSDOS/RAR.6.sg)
- [db/PE/Cab.6.sg](db/PE/Cab.6.sg)
- [db/PE/arj.6.sg](db/PE/arj.6.sg)
- [db/PE/rar.6.sg](db/PE/rar.6.sg)
- [db/PYC/_PYC.0.sg](db/PYC/_PYC.0.sg)
- [db/PYC/_init](db/PYC/_init)
- [db/PYC/packer_UPP.1.sg](db/PYC/packer_UPP.1.sg)
- [db/QtFramework](db/QtFramework)
- [db/ZIP/format_Minecraft_Bedrock.1.sg](db/ZIP/format_Minecraft_Bedrock.1.sg)
- [db/ZIP/format_SafeNova.1.sg](db/ZIP/format_SafeNova.1.sg)
- [db/arj](db/arj)
- [db/duration](db/duration)
- [db_extra/PE/protector_QQProtect.2.sg](db_extra/PE/protector_QQProtect.2.sg)

</details>



This page documents how Detect It Easy (DiE) analyzes generic binary files, archives, and performs extension-based file type detection. This subsystem handles files that do not fall under specialized executable format detectors like PE, ELF, or MACH. The analysis covers three main areas: archive format detection (ZIP, RAR, ARJ, ACE, CAB, 7z, PAK), extension-based heuristics, and binary format identification including ROMs, media, game containers, and other raw binary structures.

## Analysis Framework Overview

The binary and archive analysis architecture processes files through specialized detection scripts located in `db/Binary/`, `db/ZIP/`, and framework helper files. The workflow dispatches input files based on signatures, extensions, or container structures.

**Diagram: Binary and Archive Analysis Architecture**
```mermaid
graph TD
    Input["FileInput"] --> Router["AnalysisRouter"]
    Router --> ExtHeur["__MiniExtensionsHeuristic_By_DosX.7.sg"]
    Router --> ArchDet["archive_PAK.1.sg"]
    Router --> ArjDet["db/arj"]
    Router --> AceDet["db/ACE"]
    Router --> CabDet["db/PE/Cab.6.sg"]
    
    ExtHeur --> ExtDB["extensionsDbArray"]
    ExtDB --> LangDet["LanguageDetection"]
    ExtDB --> FormatDet["FormatDetection"]
    
    ArchDet --> PAK["detect()"]
    ArjDet --> ARJ["detect_ARJ()"]
    AceDet --> ACE["detect_ACE()"]
    CabDet --> CAB["cab_resource()"]
```

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:12-110](), [db/Binary/archive_PAK.1.sg:1-31](), [db/arj:1-82](), [db/ACE:1-50](), [db/PE/Cab.6.sg:1-33]()

## Extension-Based Heuristics

The extension-based detection system provides rapid file type identification based on file extensions and content type classification. This is implemented primarily through `__MiniExtensionsHeuristic_By_DosX.7.sg`.

**Diagram: Extension Heuristic Detection Flow**
```mermaid
flowchart TD
    Start["Binary.isHeuristicScan()"] --> GetExt["Binary.getFileSuffix()"]
    GetExt --> CheckBinary["Binary.isPlainText()"]
    CheckBinary --> SearchDB["SearchextensionsDbArray"]
    SearchDB --> MatchFound{"ExtensionMatch?"}
    MatchFound -->|"Yes"| ValidateBinary["ValidateBinaryTextMatch"]
    ValidateBinary --> CheckResults["_getNumberOfResults()"]
    CheckResults --> SetResult["_setResult()"]
    MatchFound -->|"No"| NoDetection["NoDetection"]
    SetResult --> ReturnNull["returnNull"]
```

The system maintains an extensive database of file extensions categorized by type and binary/text nature:

| Category | Examples | Binary Flag |
|----------|----------|---------|
| Language | `.py`, `.js`, `.cpp`, `.rs` | `false` |
| Format | `.img`, `.iso`, `.cab`, `.apk` | `true` |
| Image | `.png`, `.jpg`, `.bmp`, `.psd` | `true` |
| Document | `.pdf`, `.doc`, `.epub` | `true` |

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:12-101]()

## Archive Detection System

The archive detection subsystem handles a wide variety of compressed and packed container formats. Detection rules are distributed across format-specific scripts that inspect file headers, overlays, or embedded resources.

### Archive Formats and Implementation

* **PAK Archives**: Generic archive formats are identified via magic numbers such as `'DPAK'`, `'PACK'`, `'RWPACK'`, `'MUDGE4'`, or `'KPKA'` [db/Binary/archive_PAK.1.sg:9-26]().
* **ARJ Archives**: Implemented in `db/arj`, `detect_ARJ(bFile, bShowOptions)` checks the `60EA` marker [db/arj:19](), extracts the host OS byte, password presence, and compression methods [db/arj:25-80]().
* **ACE Archives**: Implemented in `db/ACE`, `detect_ACE(bFile)` looks for `'**ACE**'` at offset 7 [db/ACE:25](), verifies solid flags, and iterates over internal file headers to map archive contents using `Archive.add()` [db/ACE:29-47]().
* **CAB Files**: Implemented in `db/PE/Cab.6.sg`, CAB archives are detected in PE overlays, resources, or within `.rsrc` section paddings using `detect_Cab()` [db/PE/Cab.6.sg:6-29]().
* **HIP Archives**: Used by EvilEngine games, `archive_HIP.1.sg` matches `'HIPA'` followed by `'PACK'` and extracts build date strings [db/Binary/archive_HIP.1.sg:9-15]().

**Example: PAK Archive Signature Checking** [db/Binary/archive_PAK.1.sg:8-29]():
```javascript
function detect() {
    if (Binary.compare("'DPAK'0000010018")) {
        sVersion = "Lego Creator";
        bDetected = true;
    } else if (Binary.compare("'RWPACK'0000000080")) {
        sName = "PAK Compiler";
        sOptions = "Raymond Wilson";
        sVersion = "2008";
        bDetected = true;
    }
    return result();
}
```

Sources: [db/Binary/archive_PAK.1.sg:1-31](), [db/arj:1-82](), [db/ACE:1-50](), [db/PE/Cab.6.sg:1-33](), [db/Binary/archive_HIP.1.sg:1-18]()

## Specialized Binary and Media Analysis

### ROM and Console Cartridge Formats
The `ROM_1.sg` detection script parses cartridge, tape, and CD-delivered software images for retro gaming hardware and emulators (Apple II, Atari, Bally, Casio Loopy, Commodore, Entex, Epoch, Funtech Super Acan, Hartung Game Master, etc.) [db/Binary/ROM_1.sg:3-122](). It uses byte checks, header offsets, and size validations (`X.Sz()`) to identify specific disk images and ROM structures [db/Binary/ROM_1.sg:20-120]().

### Game Containers and Asset Packages
* **Microsoft XNA / XACT**: `format_MS-XNA.1.sg` detects `.XNB` packages, `.XWB` (Wave Bank), `.XSB` (Sound Bank), and `.XGS` files, reading version numbers, target platforms (`w` for Windows, `x` for Xbox 360, `m` for Windows Phone, `i` for iOS, etc.), and compression flags [db/Binary/format_MS-XNA.1.sg:7-75]().
* **Minecraft Bedrock**: `format_Minecraft_Bedrock.1.sg` inspects ZIP-based containers for specific suffixes like `.mcworld`, `.mcpack`, and `.mcaddon` [db/ZIP/format_Minecraft_Bedrock.1.sg:12-25]().

Sources: [db/Binary/ROM_1.sg:1-122](), [db/Binary/format_MS-XNA.1.sg:1-78](), [db/ZIP/format_Minecraft_Bedrock.1.sg:1-29]()

## Framework Utilities

### Data Reading and Endianness
The `read` utility script defines fundamental constants and helpers for binary data manipulation [db/read:1-102]():
* **Endianness**: `_BE = true` (Big Endian), `_LE = false` (Little Endian) [db/read:11]().
* **Encodings**: Support for code pages like `CP437`, `CP866`, `KOI8R`, and character translation arrays for retro systems (`CPAtariST`, `CPSpeccy`) [db/read:21-102]().

### Chunk Parsers
Complex container parsing is delegated to script helpers:
* `parseAmigaHunks(baseofs)`: Traverses Amiga hunk formats [db/chunkparsers:18-37]().
* `parseAtariBinary(baseofs)`: Handles Atari DOS block files with intersection checks to prevent infinite loops on malformed structures [db/chunkparsers:46-64]().

Sources: [db/read:1-112](), [db/chunkparsers:1-64]()

---

# Page: ELF and MACH Analysis

# ELF and MACH Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/ELF/compiler_MWCC.4.sg](db/ELF/compiler_MWCC.4.sg)
- [db/MACH/compiler_Rust.4.sg](db/MACH/compiler_Rust.4.sg)
- [db/MACH/compiler_gcc.4.sg](db/MACH/compiler_gcc.4.sg)
- [db/MACH/library_Carbon.3.sg](db/MACH/library_Carbon.3.sg)
- [db/MACH/library_Cocoa.3.sg](db/MACH/library_Cocoa.3.sg)
- [db/MACH/library_QT.3.sg](db/MACH/library_QT.3.sg)
- [db/MACH/library_WebKit.3.sg](db/MACH/library_WebKit.3.sg)
- [db/MACH/packer_UPX.2.sg](db/MACH/packer_UPX.2.sg)
- [help/Binary.js](help/Binary.js)
- [help/ELF.js](help/ELF.js)
- [help/Global.js](help/Global.js)
- [help/MACH.js](help/MACH.js)
- [help/MSDOS.js](help/MSDOS.js)
- [help/PE.js](help/PE.js)

</details>



This document covers the analysis capabilities for Unix/Linux ELF (Executable and Linkable Format) files and macOS Mach-O (Mach Object) executables in Detect It Easy (DiE). The ELF and MACH analysis classes provide specialized parsing, section inspection, and detection methods for these Unix-family executable formats.

For Windows PE executable analysis, see [PE File Analysis](#3.1). For generic binary file analysis that applies to all formats, see [Binary and Archive Analysis](#3.2).

## Analysis Class Architecture

The ELF and MACH analysis classes inherit from the base `Binary` class, providing both format-specific parsing capabilities and access to general binary manipulation functions. In the DiE-JS framework, these objects are instantiated during script bootstrap and expose APIs used within detection rules.

```mermaid
graph TD
    subgraph "Binary Class Base"
        BinaryClass["Binary"]:::codeClass
    end

    subgraph "Format Specific Classes"
        ELFClass["ELF"]:::codeClass
        MACHClass["MACH"]:::codeClass
    end

    BinaryClass --> ELFClass
    BinaryClass --> MACHClass

    subgraph "Core Methods"
        ReadMethod["Binary.readWord()"]:::codeFunc
        SigMethod["Binary.isSignaturePresent()"]:::codeFunc
        ELFSecMethod["ELF.getSectionNumber()"]:::codeFunc
        MACHLibMethod["MACH.isLibraryPresent()"]:::codeFunc
    end

    BinaryClass -.-> ReadMethod
    BinaryClass -.-> SigMethod
    ELFClass -.-> ELFSecMethod
    MACHClass -.-> MACHLibMethod

    classDef codeClass font-family:monospace,font-weight:bold;
    classDef codeFunc font-family:monospace;
```

Sources: [help/Binary.js:1-177](), [help/ELF.js:1-289](), [help/MACH.js:1-242]()

## ELF Analysis Framework

The `ELF` class provides comprehensive analysis of Unix/Linux executable, shared object, and core dump formats. ELF files contain section headers and program headers that define code, data, and metadata layout.

### Core ELF Analysis Components

Analysis scripts utilize the `ELF` object to inspect sections like `.comment` or symbol tables for compiler and toolchain metadata.

```mermaid
graph TB
    subgraph "Natural Language Space"
        FindComment["Locate .comment Section"]
        SearchCompiler["Search Compiler Signature"]
        ExtractVersion["Extract Version String"]
    end

    subgraph "Code Entity Space"
        GetSecNum["ELF.getSectionNumber()"]:::codeFunc
        FindStr["ELF.findString()"]:::codeFunc
        GetStr["ELF.getString()"]:::codeFunc
    end

    FindComment --> GetSecNum
    SearchCompiler --> FindStr
    ExtractVersion --> GetStr

    classDef codeFunc font-family:monospace;
```

Sources: [help/ELF.js:37](), [help/ELF.js:191](), [help/ELF.js:209](), [db/ELF/compiler_MWCC.4.sg:8-25]()

### ELF Detection Example: MW MIPS C Compiler
The following logic demonstrates how ELF section analysis identifies the Metrowerks MIPS C compiler:
1. Call `ELF.getSectionNumber(".comment")` to find the target metadata section [db/ELF/compiler_MWCC.4.sg:8]().
2. Use `ELF.findString()` within the section boundaries to look for `"MW MIPS C Compiler"` [db/ELF/compiler_MWCC.4.sg:11-15]().
3. Extract the version string using `ELF.getString()` and regular expression matching [db/ELF/compiler_MWCC.4.sg:20-23]().

Sources: [db/ELF/compiler_MWCC.4.sg:1-30]()

## MACH Analysis Framework

The `MACH` class analyzes macOS Mach-O executable format files. Mach-O files organize code and data into segments and sections, utilizing load commands to specify dynamic libraries and dependencies.

### MACH-O Library and Entry Point Detection

Mach-O analysis frequently relies on identifying linked dynamic libraries (`.dylib`) or matching entry point byte sequences to determine toolchains and packers.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CheckLib["Check Dynamic Libraries"]
        MatchEP["Match Entry Point Signature"]
        CheckSections["Verify Section Count"]
    end

    subgraph "Code Entity Space"
        IsLibPres["MACH.isLibraryPresent()"]:::codeFunc
        CmpEP["MACH.compareEP()"]:::codeFunc
        NumSec["MACH.getNumberOfSections()"]:::codeFunc
    end

    CheckLib --> IsLibPres
    MatchEP --> CmpEP
    CheckSections --> NumSec

    classDef codeFunc font-family:monospace;
```

Sources: [help/MACH.js:21](), [help/MACH.js:113](), [help/MACH.js:124](), [db/MACH/compiler_gcc.4.sg:25-27](), [db/MACH/compiler_Rust.4.sg:10-20](), [db/MACH/packer_UPX.2.sg:8-12]()

### MACH Detection Examples

- **GCC Detection**: Uses `MACH.isLibraryPresent("libgcc_s.1.dylib")` to verify runtime dependencies [db/MACH/compiler_gcc.4.sg:25-27]().
- **Rust Detection**: Compares entry point bytes across multiple architecture variants (x86_64, ARM64) using `MACH.compareEP()` [db/MACH/compiler_Rust.4.sg:10-31]().
- **UPX Packer Detection**: Checks section counts (`MACH.getNumberOfSections() == 2`) and searches for UPX signatures using `MACH.findString()` [db/MACH/packer_UPX.2.sg:8-12]().

Sources: [db/MACH/compiler_gcc.4.sg:25-27](), [db/MACH/compiler_Rust.4.sg:10-31](), [db/MACH/packer_UPX.2.sg:8-12]()

## Legacy and Extended Formats

DiE also supports related executable formats sharing structural ancestry with DOS or OS/2 environments, parsed through specialized helper methods.

### MSDOS and NE Support
Legacy DOS MZ headers and New Executable (NE) structures are handled via the `MSDOS` class, which provides mechanisms to check format flags and extract offsets:
- `MSDOS.isNE()`: Checks if the file is a New Executable [help/MSDOS.js:117]().
- `MSDOS.isLE()` / `MSDOS.isLX()`: Checks for Linear Executable formats [help/MSDOS.js:122-127]().

Sources: [help/MSDOS.js:117-127]()

## Summary of Analysis Objects

The following objects are exposed in the DiE scripting environment for Unix and legacy format analysis:

| Object | Target Format | Key Methods / APIs |
| :--- | :--- | :--- |
| `ELF` | Linux/Unix Executable | `getSectionNumber()`, `findString()`, `is64()`, `RVAToOffset()` |
| `MACH` | macOS Mach-O | `isLibraryPresent()`, `compareEP()`, `getNumberOfSections()`, `is64()` |
| `MSDOS` | DOS Executable | `isNE()`, `isLE()`, `isLX()`, `getEntryPointOffset()` |
| `Binary` | Generic Fallback | `compare()`, `readByte()`, `calculateEntropy()`, `findSignature()` |

Sources: [help/Binary.js:1-177](), [help/ELF.js:1-249](), [help/MACH.js:1-242](), [help/MSDOS.js:1-148]()

---

# Page: Legacy and Retro Platform Formats

# Legacy and Retro Platform Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/APK/_init](db/APK/_init)
- [db/Amiga/_Amiga.0.sg](db/Amiga/_Amiga.0.sg)
- [db/Amiga/_init](db/Amiga/_init)
- [db/Archive/_init](db/Archive/_init)
- [db/AtariST/_AtariST.0.sg](db/AtariST/_AtariST.0.sg)
- [db/AtariST/_init](db/AtariST/_init)
- [db/COM/_init](db/COM/_init)
- [db/DEX/_init](db/DEX/_init)
- [db/ELF/_init](db/ELF/_init)
- [db/IPA/_init](db/IPA/_init)
- [db/JAR/_init](db/JAR/_init)
- [db/JPEG/_Jpeg.0.sg](db/JPEG/_Jpeg.0.sg)
- [db/LE/_init](db/LE/_init)
- [db/LX/_init](db/LX/_init)
- [db/LX/sfx_PKZIP-SFX.1.sg](db/LX/sfx_PKZIP-SFX.1.sg)
- [db/LX/sfx_RAR-SFX.1.sg](db/LX/sfx_RAR-SFX.1.sg)
- [db/MACH/_init](db/MACH/_init)
- [db/MSDOS/_init](db/MSDOS/_init)
- [db/MSDOS/compiler_Microsoft_Fortran.4.sg](db/MSDOS/compiler_Microsoft_Fortran.4.sg)
- [db/MSDOS/compiler_Microsoft_Quick_Basic.4.sg](db/MSDOS/compiler_Microsoft_Quick_Basic.4.sg)
- [db/MSDOS/compiler_Realia_Cobol.4.sg](db/MSDOS/compiler_Realia_Cobol.4.sg)
- [db/MSDOS/extender_Zurenava_DOS_Extender.0a.sg](db/MSDOS/extender_Zurenava_DOS_Extender.0a.sg)
- [db/MSDOS/library_John_Socha_Library.3.sg](db/MSDOS/library_John_Socha_Library.3.sg)
- [db/NE/_init](db/NE/_init)
- [db/NE/compiler_Borland_C++.1.sg](db/NE/compiler_Borland_C++.1.sg)
- [db/NE/compiler_Borland_Pascal.1.sg](db/NE/compiler_Borland_Pascal.1.sg)
- [db/NE/compiler_Watcom_C.1.sg](db/NE/compiler_Watcom_C.1.sg)
- [db/NE/installer_Setup-Specialist.1.sg](db/NE/installer_Setup-Specialist.1.sg)
- [db/NE/library_BIDS_Class_Library.1.sg](db/NE/library_BIDS_Class_Library.1.sg)
- [db/NE/library_Borland_Custom_Controls.1.sg](db/NE/library_Borland_Custom_Controls.1.sg)
- [db/NE/library_Borland_Runtime.1.sg](db/NE/library_Borland_Runtime.1.sg)
- [db/NE/library_Object_Windows.1.sg](db/NE/library_Object_Windows.1.sg)
- [db/ZIP/_init](db/ZIP/_init)
- [db/archive-file](db/archive-file)

</details>



This page details the implementation, architecture, and script-level support for legacy and retro platform formats in Detect It Easy (DiE). This includes MS-DOS (MZ), COM files, 16-bit Windows and OS/2 New Executables (NE), Linear Executables (LE/LX), retro workstation systems such as Amiga and Atari ST, as well as associated DOS extenders, old compilers, and runtime libraries.

---

## 1. MS-DOS and COM Format Infrastructure

The MS-DOS subsystem provides baseline utilities for handling 16-bit real-mode MZ executables and memory models. When an MS-DOS file or DOS extender is targeted, the DiE-JS framework aliases the global file object to `MSDOS` and `X` [db/MSDOS/_init:4-5]().

The initialization script `db/MSDOS/_init` injects core geometric and segment-translation methods directly into the `MSDOS` namespace:
- `MSDOS.getBaseOffset(nOffset)`: Computes the base physical offset immediately following the MZ header using the header paragraph count read from offset `0x08` [db/MSDOS/_init:12-16]().
- `MSDOS.addressToOffset(nSegment, nOffset)`: Translates 16-bit segment/offset address pairs into flat file offsets [db/MSDOS/_init:25-31]().
- `MSDOS.getEntryPointOffset(nOffset)`: Resolves the physical entry point offset by evaluating the CS:IP register values located at offsets `0x16` and `0x14` [db/MSDOS/_init:41-46]().
- `MSDOS.getNEOffset(nOffset)`: Retrieves the offset pointing to a nested New Executable header via the dword pointer at offset `0x3C` [db/MSDOS/_init:53-57]().

DOS extenders and legacy packers are detected via entry-point signature comparisons (`compareEP`), such as the Zurenava DOS Extender detection rule [db/MSDOS/extender_Zurenava_DOS_Extender.0a.sg:7-10]().

```mermaid
graph TD
    A["MSDOSFileRead"] --> B["MSDOS.getBaseOffset"]
    A --> C["MSDOS.addressToOffset"]
    A --> D["MSDOS.getEntryPointOffset"]
    A --> E["MSDOS.getNEOffset"]
    B --> F["db/MSDOS/_init:12-17"]
    C --> G["db/MSDOS/_init:25-31"]
    D --> H["db/MSDOS/_init:41-46"]
    E --> I["db/MSDOS/_init:53-57"]
```
*Figure 1: Natural Language to Code Entity Space mapping for MS-DOS calculation utilities.*

Sources: `db/MSDOS/_init:1-57`, `db/MSDOS/extender_Zurenava_DOS_Extender.0a.sg:1-13`

---

## 2. 16-bit Windows and OS/2 New Executable (NE) Analysis

Support for the New Executable (`NE`) format spans 16-bit Windows binaries and OS/2 applications. The environment initializes the `NE` object scope via `db/NE/_init` [db/NE/_init:4-5]().

Detection logic for compilers, linkers, and proprietary class libraries (such as Borland BIDS, Borland Runtime, Object Windows, and Custom Controls) typically validates the DOS header (`0x5A4D`), extracts the New Header offset from `0x3C`, and verifies the `NE` signature (`0x454E`) [db/NE/library_BIDS_Class_Library.1.sg:8-11](). Once confirmed, scripts query the imported names table offset to search for specific library tokens [db/NE/library_BIDS_Class_Library.1.sg:12-14]().

| Library / Component | Primary Detection Script | Target Signature / Token |
| :--- | :--- | :--- |
| Borland BIDS Class Library | `db/NE/library_BIDS_Class_Library.1.sg` [db/NE/library_BIDS_Class_Library.1.sg:14-23]() | `'bids402'`, `'BIDS40'`, `'BIDS45'` |
| Borland Runtime | `db/NE/library_Borland_Runtime.1.sg` [db/NE/library_Borland_Runtime.1.sg:14-19]() | `'BC40RTL'`, `'BC450RTL'` |
| Borland Object Windows | `db/NE/library_Object_Windows.1.sg` [db/NE/library_Object_Windows.1.sg:14-19]() | `'Owl200'`, `'Owl250'` |
| Borland Custom Controls | `db/NE/library_Borland_Custom_Controls.1.sg` [db/NE/library_Borland_Custom_Controls.1.sg:14-16]() | `'BWCC'` |

Sources: `db/NE/_init:1-5`, `db/NE/library_BIDS_Class_Library.1.sg:1-27`, `db/NE/library_Borland_Runtime.1.sg:1-24`, `db/NE/library_Object_Windows.1.sg:1-25`, `db/NE/library_Borland_Custom_Controls.1.sg:1-21`

---

## 3. Linear Executable Formats (LE / LX) and SFX Archives

Linear Executable formats (`LE` and `LX`), utilized by OS/2, DOS extenders (like DOS/4GW descendants), and protected-mode environments, establish isolated namespaces through `db/LE/_init` [db/LE/_init:4-5]() and `db/LX/_init` [db/LX/_init:4-5]().

These formats frequently encapsulate self-extracting (SFX) archives. Detection scripts analyze linear header structures to identify embedded archive payloads such as PKZIP-SFX [db/LX/sfx_PKZIP-SFX.1.sg]() and RAR-SFX [db/LX/sfx_RAR-SFX.1.sg]().

Sources: `db/LE/_init:1-5`, `db/LX/_init:1-5`, `db/LX/sfx_PKZIP-SFX.1.sg:1-1`, `db/LX/sfx_RAR-SFX.1.sg:1-1`

---

## 4. Retro Workstations and Operating Systems (Amiga and Atari ST)

Non-x86 microcomputer and workstation architectures are supported via dedicated environment definitions and detection scripts.

- **Amiga Support**: Initialized via `db/Amiga/_init` [db/Amiga/_init:4-5](), processing standard Amiga Hunk executables and associated metadata.
- **Atari ST Support**: Initialized via `db/AtariST/_init` [db/AtariST/_init:4-5](). The main scan script `db/AtariST/_AtariST.0.sg` queries verbosity flags to extract operational system names, versions, and options directly from the `AtariST` API [db/AtariST/_AtariST.0.sg:6-13]().

```mermaid
graph TD
    A["AtariSTScanContext"] -->|Calls| B["AtariST.isVerbose"]
    B -->|True| C["AtariST.getOperationSystemName"]
    B -->|True| D["AtariST.getOperationSystemVersion"]
    B -->|True| E["AtariST.getOperationSystemOptions"]
    C --> F["db/AtariST/_AtariST.0.sg:8"]
    D --> G["db/AtariST/_AtariST.0.sg:9"]
    E --> H["db/AtariST/_AtariST.0.sg:10"]
```
*Figure 2: Natural Language to Code Entity Space mapping for Atari ST operating system properties.*

Sources: `db/Amiga/_init:1-5`, `db/AtariST/_init:1-5`, `db/AtariST/_AtariST.0.sg:1-16`

---

# Page: Detection Rules Database

# Detection Rules Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/db-release.yml](.github/workflows/db-release.yml)
- [.github/workflows/update_db.yml](.github/workflows/update_db.yml)
- [Dockerfile](Dockerfile)
- [autotools/dbupdater/task.py](autotools/dbupdater/task.py)
- [db/ELF/_ELF.0.sg](db/ELF/_ELF.0.sg)
- [db/LE/_LE.0.sg](db/LE/_LE.0.sg)
- [db/LX/_LX.0.sg](db/LX/_LX.0.sg)
- [db/MACH/_MACH.0.sg](db/MACH/_MACH.0.sg)
- [db/MSDOS/_MSDOS.0.sg](db/MSDOS/_MSDOS.0.sg)
- [db/NE/_NE.0.sg](db/NE/_NE.0.sg)
- [db/PE/_PE.0.sg](db/PE/_PE.0.sg)
- [db/_metadata/PE.txt](db/_metadata/PE.txt)
- [db/info.ini](db/info.ini)
- [db_extra/info.ini](db_extra/info.ini)
- [detectiteasy.cmake](detectiteasy.cmake)
- [docker/diec.sh](docker/diec.sh)

</details>



The Detection Rules Database is the core knowledge base of Detect It Easy (DiE). It consists of an extensive collection of script-based signatures used to identify software components, development tools, packers, protectors, and other characteristics of binary files. The database is organized into primary repositories: the main database (`db`), the extra database (`db_extra`), and custom user paths (`db_custom`), along with format-specific metadata configurations located in `_metadata` directories [detectiteasy.cmake:4-6]().

For information about the detection engine that executes these rules, see [Detection Engine](#2.1). For details on creating custom rules, see [Creating Custom Detection Rules](#6.2).

## Database Architecture and Maintenance

The database utilizes a JavaScript-based scripting format (`.sg` files) that allows for complex logic beyond simple byte-pattern matching. These rules are packaged, tracked, and deployed through automated CI/CD workflows and build integration scripts [detectiteasy.cmake:4-6](), [.github/workflows/update_db.yml:37-46]().

### Database Maintenance Workflow

```mermaid
graph TD
    subgraph "SourceRepositories"
        DB_MAIN["db/"]
        DB_EXTRA["db_extra/"]
        DB_CUSTOM["db_custom/"]
    end

    subgraph "CICDPipeline"
        COMP["update_db.yml<br/>task.py"]
        REL["db-release.yml<br/>action-gh-release"]
    end

    subgraph "Deployment"
        CMAKE["detectiteasy.cmake<br/>install"]
        ZIP["db.zip"]
    end

    DB_MAIN --> COMP
    DB_EXTRA --> COMP
    COMP --> REL
    REL --> ZIP
    DB_MAIN --> CMAKE
    DB_EXTRA --> CMAKE
    DB_CUSTOM --> CMAKE
```
Sources: [.github/workflows/update_db.yml:37-61](), [.github/workflows/db-release.yml:19-27](), [detectiteasy.cmake:4-6]()

### Metadata and Rule Categories
Each binary format directory contains a `_metadata` subdirectory (such as `db/_metadata/PE.txt`) that maps individual script files to functional detection categories including `#build`, `#compression`, `#protection`, `#installer`, `#debug-data`, and `#heuristic` [db/_metadata/PE.txt:1-7]().

Sources: [db/_metadata/PE.txt:1-7]()

## Rule File Structure and Scripting API

Each detection rule is a standalone script utilizing the DiE Scripting API. A typical rule defines metadata via `meta()` and implements a `detect()` function setting properties like `sName`, `sVersion`, `bDetected`, and `sOptions` [db/PE/_PE.0.sg:4-22](), [db/MSDOS/_MSDOS.0.sg:4-19]().

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ID["IdentificationName"]
        VER["SoftwareVersion"]
        CAT["RuleCategory"]
        OS["OperatingSystem"]
    end

    subgraph "CodeEntitySpace"
        SN["sName"]
        SV["sVersion"]
        META["meta()"]
        OP["PE.getOperationSystemName()"]
        RES["result()"]
    end

    ID -.-> SN
    VER -.-> SV
    CAT -.-> META
    OS -.-> OP
    SN & SV & OP -.-> RES
```
Sources: [db/PE/_PE.0.sg:4-22](), [db/MSDOS/_MSDOS.0.sg:4-19](), [db/ELF/_ELF.0.sg:4-20]()

## Specialized Detection Domains

The database is partitioned into specialized domains covering different technological ecosystems and file formats. Detailed information for each area can be found in the respective child pages:

- **Microsoft Tools Detection**: Rules for Microsoft development tools, Visual Studio versions, .NET Framework/Core runtimes, Warbird protection, installers, and SDK components. For details, see [Microsoft Tools Detection](#4.1).
- **Packer and Protector Detection**: Detection signatures for packers, protectors, cryptors, and obfuscators (such as UPX, MPRESS, VMProtect, ASProtect, Denuvo, and SecuROM). For details, see [Packer and Protector Detection](#4.2).
- **Compiler and Linker Detection**: Identification of compilers, linkers, language toolchains, and runtime environments (MinGW, Delphi, Free Pascal, DMC, TASM, Python, Go). For details, see [Compiler and Linker Detection](#4.3).
- **Legacy DOS and COM Detection**: Specialized rules for 16-bit MS-DOS executables, COM files, legacy viruses, bootloaders, and early protectors. For details, see [Legacy DOS and COM Detection](#4.4).
- **Libraries, Game Engines and Installers**: Comprehensive coverage for .NET and native libraries, game engines (Unity, Godot, Unreal, Director), installers, and SFX archives. For details, see [Libraries, Game Engines and Installers](#4.5).

Sources: [detectiteasy.cmake:4-6](), [db/_metadata/PE.txt:1-185]()

---

# Page: Microsoft Tools Detection

# Microsoft Tools Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/PE/_Microsoft.6.sg](db/PE/_Microsoft.6.sg)
- [db/PE/compiler_Delphi.4.sg](db/PE/compiler_Delphi.4.sg)
- [db/PE/installer_Gremlin_Patcher.1.sg](db/PE/installer_Gremlin_Patcher.1.sg)
- [db/PE/installer_Microsoft_Class_Installer.1.sg](db/PE/installer_Microsoft_Class_Installer.1.sg)
- [db/PE/installer_Microsoft_Compound-based_installer.1.sg](db/PE/installer_Microsoft_Compound-based_installer.1.sg)
- [db/PE/library_Perl.3.sg](db/PE/library_Perl.3.sg)
- [db/PE/other_Microsoft_Help.1.sg](db/PE/other_Microsoft_Help.1.sg)
- [db/PE/packer_PyInstaller.2.sg](db/PE/packer_PyInstaller.2.sg)
- [db/PE/protection_Microsoft_Warbird.2.sg](db/PE/protection_Microsoft_Warbird.2.sg)
- [db/PE/protection_Softlocx.1.sg](db/PE/protection_Softlocx.1.sg)
- [db/PE/protector_VMProtect.2.sg](db/PE/protector_VMProtect.2.sg)
- [db/PE/tool_Microsoft_VisualStudio_NET.6.sg](db/PE/tool_Microsoft_VisualStudio_NET.6.sg)
- [db/PE/tool_de4dot.6.sg](db/PE/tool_de4dot.6.sg)

</details>



The Microsoft Tools Detection system identifies Microsoft development tools, compilers, runtime libraries, installers, protection mechanisms, and frameworks used to build Windows executables and binaries. This detection capability is implemented through sophisticated signature matching, metadata analysis, and heuristic evaluation of PE files.

For detection of third-party packers and protectors, see [Packer and Protector Detection](4.2). For general compiler detection including non-Microsoft tools, see [Compiler and Linker Detection](4.3).

## Detection Scope and Capabilities

The Microsoft Tools Detection system identifies the following categories of Microsoft software within `db/PE/_Microsoft.6.sg`:

| Category | Examples | Detection Method |
|----------|----------|------------------|
| .NET Runtime | .NET Framework, .NET Core, .NET Native | String patterns in `.rdata`, metadata analysis |
| C/C++ Compiler | Visual C++, MSVC Runtime, Linker | Entry point signatures, Rich headers, exports |
| Visual Basic | VB.NET, VB 4.0-6.0 | Runtime DLL dependencies, metadata |
| MASM Assembler | MASM 6.13-10.00 | Rich signature analysis |
| MFC Libraries | MFC 4.0-14.0 | Import table analysis, static linking detection |
| Microsoft Linker | Linker 5.10-10.00 | Rich signatures, DOS stub patterns |
| Protection / VM | Microsoft Warbird | Section analysis (`?g_Encry`), system calls |
| Installers | MSI (Compound-based), Java Class Installer | EP signatures, compound file headers, resource scanning |

Sources: [db/PE/_Microsoft.6.sg:1-175](), [db/PE/protection_Microsoft_Warbird.2.sg:1-22]()

## .NET Framework and Core Detection Architecture

The detection script initializes multiple string variables (`linkerName`, `cppCompilerName`, `dotNetLibraryName`, etc.) [db/PE/_Microsoft.6.sg:13-34]() and differentiates between .NET Framework, .NET Core, and .NET Native implementations using specialized helper functions.

### .NET Detection Flow

```mermaid
graph TD
    NodeA["PE.isNet()"] --> NodeB{"Is .NET PE?"}
    NodeB -->|Yes| NodeC["findNetFrameworkConfigOffset()"]
    NodeB -->|No| NodeD["Check .NET Native signatures"]
    
    NodeC --> NodeE{"Framework config found?"}
    NodeE -->|Yes| NodeF["Extract .NET Framework version"]
    NodeE -->|No| NodeG["findNetCoreConfigOffset()"]
    
    NodeG --> NodeH{"Core config found?"}
    NodeH -->|Yes| NodeI["Extract .NET Core version"]
    NodeH -->|No| NodeJ["Default to .NET Framework"]
    
    NodeD --> NodeK{"Native signatures present?"}
    NodeK -->|Yes| NodeL["Set .NET Native with debug/release"]
    NodeK -->|No| NodeM["No .NET detected"]
    
    NodeF --> NodeN["Append CLR version"]
    NodeI --> NodeN
    NodeJ --> NodeN
    NodeL --> NodeO["Set Native MSIL/C# language"]
```

Sources: [db/PE/_Microsoft.6.sg:50-187]()

The detection logic relies on specific functions defined within `detect()`:
- `findNetFrameworkConfigOffset()` - Searches for `.NETFramework,Version=v` strings [db/PE/_Microsoft.6.sg:65-67]().
- `findNetCoreConfigOffset()` - Searches for `.NETCoreApp,Version=v` or binary pattern signatures in the `.rdata` section [db/PE/_Microsoft.6.sg:50-63]().
- `getNetConfigStringByOffset()` - Cleans and extracts configuration string parameters [db/PE/_Microsoft.6.sg:69-83]().

### .NET Native and Debug Header Detection

.NET Native binaries and debug headers are checked via section scanning, export presence (`DotNetRuntimeDebugHeader`), and specific entry point prologue analysis (`sub rsp, 0x28`) [db/PE/_Microsoft.6.sg:134-175]().

```mermaid
graph LR
    NodeA["EntryPointCheck"] --> NodeB["4883EC28 pattern + Rich signature"]
    NodeB --> NodeC["Section count >= 6"]
    NodeC --> NodeD["EAT present"]
    NodeD --> NodeE{"Debug build indicators?"}
    NodeE -->|Yes| NodeF["DotNetRuntimeDebugHeader export"]
    NodeE -->|No| NodeG["DOTNET_ signatures in .rdata"]
    NodeF --> NodeH["Mark as debug"]
    G --> NodeI["Mark as release"]
```

Sources: [db/PE/_Microsoft.6.sg:134-175]()

## Microsoft Warbird Protection Detection

Microsoft Warbird is an enterprise protection and virtualization system used by Windows system binaries and kernel drivers. It is detected via rule files targeting specific section markers and system call patterns.

```mermaid
graph TD
    NodeA["detect()"] --> NodeB{"PE.section['?g_Encry'] present?"}
    NodeB -->|Yes| NodeC{"NtQuerySystemInformation imported?"}
    NodeC -->|Yes| NodeD{"'?g_EncryptedSegmentSystemCall_' found?"}
    NodeD -->|Yes| NodeE["Set sOptions = 'VM'"]
    NodeB -->|No| NodeF{"Is .sys and PAGEVRFY/PAGEwx section?"}
    NodeF -->|Yes| NodeG["Set bDetected = true"]
```

Sources: [db/PE/protection_Microsoft_Warbird.2.sg:11-20]()

## Specialized Tools and Installers

DiE includes dedicated rule definitions for recognizing Microsoft installer packages, configuration generators, and administrative utilities:

- **Microsoft Visual Studio .NET Settings Generator**: Identified in managed assemblies by searching for specific generated class names (`Microsoft.VisualStudio.Editors.SettingsDesigner.SettingsSingleFileGenerator`) in section 0 [db/PE/tool_Microsoft_VisualStudio_NET.6.sg:11-16]().
- **Microsoft Compound-based Installer (MSI)**: Detected by matching compound file overlay signatures (`d0cf11e0a1b11ae1`) alongside entry point prologues [db/PE/installer_Microsoft_Compound-based_installer.1.sg:6-12]().
- **Microsoft Class Installer for Java**: Identified by checking resource ZIP headers (`PK\x03\x04`) within type `280` resources [db/PE/installer_Microsoft_Class_Installer.1.sg:6-17]().

Sources: [db/PE/tool_Microsoft_VisualStudio_NET.6.sg:1-16](), [db/PE/installer_Microsoft_Compound-based_installer.1.sg:1-12](), [db/PE/installer_Microsoft_Class_Installer.1.sg:1-19]()

## Detection Result Structure

The detection routines populate standard result metadata fields exposed by the DiE scripting framework:

| Variable | Description | Code Entity Assignment |
|----------|-------------|-------------------------|
| `sName` | Tool or compiler family name | `dotNetLibraryName`, `linkerName` |
| `sVersion` | Version string (CLR, Framework, Core) | `dotNetLibraryVersion`, `clrVersion` |
| `sOptions` | Architecture or mode options (`VM`, `Loader`, `debug`) | `sOptions` string modifications |
| `bDetected` | Boolean detection flag | Set to `true` upon successful signature match |

Sources: [db/PE/_Microsoft.6.sg:13-34](), [db/PE/protection_Microsoft_Warbird.2.sg:9-21]()

---

# Page: Packer and Protector Detection

# Packer and Protector Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/COM/packer_BVorontsov.2.sg](db/COM/packer_BVorontsov.2.sg)
- [db/COM/packer_JESCORE.2.sg](db/COM/packer_JESCORE.2.sg)
- [db/PDF/_PDF.0.sg](db/PDF/_PDF.0.sg)
- [db/PE/installer_Advanced_installer.1.sg](db/PE/installer_Advanced_installer.1.sg)
- [db/PE/library_LCL.5.sg](db/PE/library_LCL.5.sg)
- [db/PE/library_Steam.4.sg](db/PE/library_Steam.4.sg)
- [db/PE/library_Vulkan.4.sg](db/PE/library_Vulkan.4.sg)
- [db/PE/packer_AHpacker.2.sg](db/PE/packer_AHpacker.2.sg)
- [db/PE/packer_Cxfreeze.2.sg](db/PE/packer_Cxfreeze.2.sg)
- [db/PE/packer_Fatpack.2.sg](db/PE/packer_Fatpack.2.sg)
- [db/PE/packer_MEW.2.sg](db/PE/packer_MEW.2.sg)
- [db/PE/packer_MPRESS.2.sg](db/PE/packer_MPRESS.2.sg)
- [db/PE/packer_MoleBox.2.sg](db/PE/packer_MoleBox.2.sg)
- [db/PE/packer_NTPacker.2.sg](db/PE/packer_NTPacker.2.sg)
- [db/PE/packer_PECompact.2.sg](db/PE/packer_PECompact.2.sg)
- [db/PE/packer_PKLITE.2.sg](db/PE/packer_PKLITE.2.sg)
- [db/PE/packer_Packed_Infected_PE.2.sg](db/PE/packer_Packed_Infected_PE.2.sg)
- [db/PE/packer_Petite.2.sg](db/PE/packer_Petite.2.sg)
- [db/PE/packer_Squishy.2.sg](db/PE/packer_Squishy.2.sg)
- [db/PE/packer_TinyLoad.2.sg](db/PE/packer_TinyLoad.2.sg)
- [db/PE/packer_xor_packer.2.sg](db/PE/packer_xor_packer.2.sg)
- [db/PE/protection_Denuvo.5.sg](db/PE/protection_Denuvo.5.sg)
- [db/PE/protector_ASProtect.2.sg](db/PE/protector_ASProtect.2.sg)
- [db/PE/protector_Armadillo.2.sg](db/PE/protector_Armadillo.2.sg)
- [db/PE/protector_Arxan.2.sg](db/PE/protector_Arxan.2.sg)
- [db/PE/protector_Code_Virtualizer.2.sg](db/PE/protector_Code_Virtualizer.2.sg)
- [db/PE/protector_EXEFog.2.sg](db/PE/protector_EXEFog.2.sg)
- [db/PE/protector_MaskPE.2.sg](db/PE/protector_MaskPE.2.sg)
- [db/PE/protector_PELock.2.sg](db/PE/protector_PELock.2.sg)
- [db/PE/protector_Private_EXE_Protector.2.sg](db/PE/protector_Private_EXE_Protector.2.sg)
- [db/PE/protector_RLP.2.sg](db/PE/protector_RLP.2.sg)
- [db/PE/protector_SecuROM.2.sg](db/PE/protector_SecuROM.2.sg)
- [db/PE/protector_SpicesNet.2.sg](db/PE/protector_SpicesNet.2.sg)
- [db/PE/protector_StarForce.2.sg](db/PE/protector_StarForce.2.sg)
- [db/PE/protector_Ste@lth_PE.2.sg](db/PE/protector_Ste@lth_PE.2.sg)
- [db/PE/protector_VBox.2.sg](db/PE/protector_VBox.2.sg)
- [db/PE/protector_VMProtect_NET.2.sg](db/PE/protector_VMProtect_NET.2.sg)
- [db/PE/protector_Virbox.2.sg](db/PE/protector_Virbox.2.sg)
- [db/PE/protector_notcpuid.2.sg](db/PE/protector_notcpuid.2.sg)
- [db/PE/tool_LordPE.2.sg](db/PE/tool_LordPE.2.sg)
- [db_extra/COM/packer_packers.2.sg](db_extra/COM/packer_packers.2.sg)
- [db_extra/PE/cryptor_The_Best_Cryptor.2.sg](db_extra/PE/cryptor_The_Best_Cryptor.2.sg)
- [db_extra/PE/installer_TInstall.1.sg](db_extra/PE/installer_TInstall.1.sg)
- [db_extra/PE/protector_Protection_Plus_SDK.2.sg](db_extra/PE/protector_Protection_Plus_SDK.2.sg)
- [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg](db_extra/PE/protector_Rockey4nd_Enveloper.2.sg)

</details>



## Purpose and Scope

This document describes the packer and protector detection capabilities in Detect It Easy (DiE), explaining how the system identifies packed, protected, and encrypted executables through signature-based and heuristic methods. This includes traditional packers, code protectors, application virtualizers, cryptors, and licensing/DRM frameworks such as Denuvo, SecuROM, MPRESS, PECompact, and Rockey4nd.

**Packers** are tools that compress executable files to reduce size. **Protectors** add anti-tampering, anti-debugging, and obfuscation features to prevent reverse engineering. **Cryptors** encrypt executable code and data. **Application virtualizers** create isolated execution environments. While these tools have legitimate uses for software protection and distribution, they are also commonly used to obfuscate malicious code. DiE's detection capabilities help analysts quickly identify protected files and their specific protection mechanisms.

Sources: [db/PE/packer_MPRESS.2.sg:8-10](), [db/PE/protector_SecuROM.2.sg:5-7](), [db/PE/protection_Denuvo.5.sg:8-10]()

## Protection Detection in DiE Architecture

Protection detection is a core functionality of DiE's signature database, covering packers, protectors, and cryptors primarily for PE and binary files.

**Protection Detection Architecture**

```mermaid
graph TD
    subgraph "Protection Detection Architecture"
        FileInput["File Input"] --> FormatDetermination["Format Determination"]
        FormatDetermination --> |"PE Format"| PEAnalysis["PE Analysis Object"]
        PEAnalysis --> PackerSigs["Packer Signatures<br/>(MPRESS, PECompact, TinyLoad, Fatpack)"]
        PEAnalysis --> ProtectorSigs["Protector Signatures<br/>(SecuROM, Denuvo, Rockey4nd, Protection Plus)"]
        PEAnalysis --> CryptorSigs["Cryptor Signatures<br/>(xor_packer, pkr_ce1a)"]
        PEAnalysis --> SectionAnalysis["Section Analysis<br/>(.MPRESS1, .fpack, .ptext)"]
        PEAnalysis --> EntryPointAnalysis["Entry Point Signatures<br/>(PE.compareEP)"]
        PEAnalysis --> OverlayAnalysis["Overlay Analysis<br/>(PE.compareOverlay)"]
        PEAnalysis --> ImportAnalysis["Import/API Analysis<br/>(PE.isFunctionPresent, PE.isLibraryPresent)"]
        
        PackerSigs --> Results["Detection Results"]
        ProtectorSigs --> Results
        CryptorSigs --> Results
        SectionAnalysis --> Results
        EntryPointAnalysis --> Results
        OverlayAnalysis --> Results
        ImportAnalysis --> Results
    end
```

Sources: [db/PE/packer_MPRESS.2.sg:10-70](), [db/PE/protection_Denuvo.5.sg:11-174](), [db/PE/packer_PECompact.2.sg:7-107]()

## Protection Detection Techniques

DiE employs multiple techniques to identify packed, protected, and encrypted files:

### 1. Entry Point Signatures

The most common method is identifying distinctive byte patterns at the entry point using `PE.compareEP`.

**Entry Point Signature Detection Process**

```mermaid
flowchart TD
    subgraph "Entry Point Detection Process"
        GetEP["PE.getEntryPointOffset()"] --> CompareEP["PE.compareEP(signature)"]
        CompareEP --> |"Match Found"| IdentifyProtection["Identify Protection Type"]
        CompareEP --> |"No Match"| SectionAnalysis["Check Section Names"]
        IdentifyProtection --> SetVersion["Set sVersion, sOptions"]
    end
```

**TinyLoad Entry Point Detection:**
TinyLoad uses specific architecture-dependent entry point signatures across various versions:
```javascript
// TinyLoad versioning based on EP signatures [db/PE/packer_TinyLoad.2.sg:8-44]
if (PE.compareEP("554889E54883EC30C745FCFF000000488B0514420D00C70000000000E80E0000008945FC")) {
    sVersion = "1.0";
    bDetected = true;
} else if (PE.compareEP("554889E54883EC30C745FCFF000000488B05B4310D00C70000000000E80E0000008945FC")) {
    sVersion = "2.0";
    bDetected = true;
}
```

**PECompact Entry Point and Build Parsing:**
PECompact detects multiple historical variants via entry point signatures and parses internal build magic identifiers:
```javascript
// PECompact build number resolution [db/PE/packer_PECompact.2.sg:53-93]
var nOffset = PE.findString(0, 0x600, "PEC2");
if (nOffset != -1) {
    var nBuildNumber = PE.readDword(nOffset + 4);
    switch (nBuildNumber) {
        case 20240: sVersion = "2.78a"; break;
        case 20285: sVersion = "2.92.0"; break;
        case 20302: sVersion = "2.98.06"; break;
        case 20345: sVersion = "3.03.21b"; break;
    }
}
```

Sources: [db/PE/packer_TinyLoad.2.sg:8-44](), [db/PE/packer_PECompact.2.sg:8-94]()

### 2. Section Analysis

Protectors and packers create distinctive sections identifiable by name, characteristics, or order.

**Section-Based Detection Process**

```mermaid
flowchart TD
    subgraph "Section Detection Methods"
        ReadSections["PE.section[name]"] --> CheckNames["PE.isSectionNamePresent(name)"]
        ReadSections --> CheckCharacteristics["PE.section[i].Characteristics"]
        ReadSections --> CheckOrder["PE.nLastSection Indexing"]
        CheckNames --> |"Known Pattern"| IdentifyProtection["Identify Protection"]
        CheckCharacteristics --> |"Suspicious Values"| IdentifyProtection
        CheckOrder --> |"notcpuid/SecuROM Pattern"| IdentifyProtection
    end
```

**notcpuid Section Characteristic Detection:**
notcpuid is identified by examining the last section name and its specific characteristics:
```javascript
// notcpuid detection [db/PE/protector_notcpuid.2.sg:11-20]
if (PE.getSectionName(PE.nLastSection) === ".ptext" && PE.section[PE.nLastSection].Characteristics === 0xe0000020 && PE.getEntryPointSection() === PE.nLastSection) {
    sVersion = PE.compareEP("554889E55153525657") ? "1.0.5" : "1.X+";
    bDetected = true;
}
```

**Rockey4nd Enveloper Section Checks:**
```javascript
// Rockey4nd Enveloper section check [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg:57-64]
if (PE.isSectionNamePresent("RY4SHL") && PE.compareEP("e8........c32280ba3038857f8a439b192afdfbe18bca237b58847aaaf84ebbac795ee5561788ff1550c3")) {
    sName = "Rockey4nd Enveloper";
    sVersion = "2.30";
    bDetected = true;
}
```

Sources: [db/PE/protector_notcpuid.2.sg:11-20](), [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg:57-64]()

### 3. Signature-Based Content Detection

Protectors often embed strings, licensing schemas, or byte patterns within specific sections or across the entire file footprint.

**Signature Detection Process**

```mermaid
flowchart TD
    subgraph "Content Signature Detection"
        FindSignature["PE.isSignaturePresent(offset, size, pattern)"] --> |"Found"| IdentifyProtection["Identify Protection"]
        FindString["PE.findString(offset, length, string)"] --> |"Found"| ParseData["Parse Embedded Data"]
        CheckSDK["PE.isSignaturePresent(0, size, sdkSchema)"] --> |"Match"| ExtractSDKVersion["Extract SDK Version"]
        IdentifyProtection --> SetResults["Set sVersion, sOptions"]
        ParseData --> SetResults
        ExtractSDKVersion --> SetResults
    end
```

**Protection PLUS SDK Schema Detection:**
Protection PLUS is identified by searching for distinctive license file schema paths in ASCII and UTF-16LE formats:
```javascript
// Protection PLUS SDK detection [db_extra/PE/protector_Protection_Plus_SDK.2.sg:10-17]
var size = PE.getSize();
if (PE.isSignaturePresent(0, size, "2F536F6674776172654B65792F50726976617465446174612F4C6963656E73652F") ||
    PE.isSignaturePresent(0, size, "2F0053006F006600740077006100720065004B00650079002F00500072006900760061007400650044006100740061002F004C006900630065006E00730065002F00")) {
    sVersion = "5.x";
    bDetected = true;
}
```

**MPRESS Version Extraction:**
MPRESS stores version strings in the DOS stub area or header locations.
```javascript
// MPRESS version string extraction [db/PE/packer_MPRESS.2.sg:18-22]
var nOffset = PE.findString(0x1f0, 16, "v");
if (nOffset != -1) {
    sVersion = PE.getString(nOffset + 1, 0x1ff - nOffset);
}
```

Sources: [db_extra/PE/protector_Protection_Plus_SDK.2.sg:10-17](), [db/PE/packer_MPRESS.2.sg:11-25]()

### 4. API and Import Heuristics

Complex protectors and DRM engines (such as Denuvo) combine code signatures, section metrics, import analysis, and auxiliary platform libraries (`steam_api64.dll`, `eossdk-win64-shipping.dll`, `uplay_r1_loader64.dll`) to determine exact protection variants and distribution stores.

**Denuvo Detection Logic:**
Denuvo checks for specific section structures, entry point patterns, associated runtime helper libraries, and export markers:
```javascript
// Denuvo detection logic and store correlation [db/PE/protection_Denuvo.5.sg:14-108]
if (PE.getNumberOfSections() > 10 && PE.isSectionNamePresentExp(/^\.[ex](text|code)$/)) {
    if (PE.compareEP("48 8D 0D ?? ?? ?? ?? E9 ?? ?? ?? ??")) {
        sVersion = "2.0a";
        bDetected = true;
    }
    if (PE.isLibraryPresent("steam_api64.dll")) {
        sOptions = "Steam";
        bDetected = true;
    }
}
```

Sources: [db/PE/protection_Denuvo.5.sg:11-108]()

## Protection Categories and Detection Examples

### Traditional Packers

| Packer | Architecture | Detection Method |
|--------|--------------|------------------|
| MPRESS | x86/x64/.NET | DOS Stub String & EP Patterns |
| TinyLoad | x64 | Architecture EP Signatures |
| PECompact | x86/x64 | Entry Point Patterns & Build Number Parsing |
| Squishy | x64 | Section Name + EP Pattern |

**Fatpack Detection:**
Fatpack checks TLS presence, section characteristics, and resource payload structures:
```javascript
// Fatpack detection [db/PE/packer_Fatpack.2.sg:14-41]
if (!PE.isNet() && PE.is64() && PE.isTLSPresent()) {
    if (PE.getNumberOfImports() === 1 && PE.isImportPositionHashPresent(0, 0x74244911)) {
        bDetected = true;
    }
}
```

Sources: [db/PE/packer_MPRESS.2.sg:11-60](), [db/PE/packer_TinyLoad.2.sg:8-44](), [db/PE/packer_Fatpack.2.sg:14-41]()

### Code Protectors and Anti-Analysis

These tools focus on preventing debugging, tampering, and reverse engineering.

| Protector | Key Indicator | File Path |
|-----------|---------------|-----------|
| Denuvo | `.arch` / `.xtls` sections, `denuvo_atd` | [db/PE/protection_Denuvo.5.sg]() |
| SecuROM | `.securom` / `.dsstext` sections | [db/PE/protector_SecuROM.2.sg]() |
| Rockey4nd | `RY4SHL` section / Enveloper EP | [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg]() |
| Protection PLUS | SoftwareKey License Schema Paths | [db_extra/PE/protector_Protection_Plus_SDK.2.sg]() |
| notcpuid | `.ptext` section characteristics | [db/PE/protector_notcpuid.2.sg]() |

Sources: [db/PE/protection_Denuvo.5.sg:14-168](), [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg:57-64](), [db_extra/PE/protector_Protection_Plus_SDK.2.sg:10-17]()

## Detection API Reference

The following table summarizes the `PE` object methods frequently used in packer and protector detection scripts:

| Method | Description |
|--------|-------------|
| `PE.compareEP(sig)` | Compares bytes at the Entry Point against a hex signature. |
| `PE.isSectionNamePresent(name)` | Checks if a section with the given name exists. |
| `PE.isSectionNamePresentExp(rx)` | Checks if a section matching a regular expression exists. |
| `PE.compareOverlay(sig)` | Checks the file overlay for a specific byte/string pattern. |
| `PE.isSignaturePresent(off, sz, sig)` | Searches for a signature within a specific range. |
| `PE.findString(off, sz, str)` | Finds a string offset within a specific range. |
| `PE.readDword(off)` | Reads a 32-bit unsigned integer at an offset. |
| `PE.isLibraryPresent(lib)` | Checks if an imported library is present. |
| `PE.is64()` / `PE.is32()` | Checks the binary architecture. |
| `PE.isNet()` | Determines if the file is a .NET assembly. |

Sources: [db/PE/packer_MPRESS.2.sg:18-48](), [db/PE/protection_Denuvo.5.sg:14-105](), [db/PE/packer_PECompact.2.sg:54-56]()

---

# Page: Compiler and Linker Detection

# Compiler and Linker Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Amiga/compiler_Maxon_C++.4.sg](db/Amiga/compiler_Maxon_C++.4.sg)
- [db/Amiga/cruncher_TNM_Cruncher.1.sg](db/Amiga/cruncher_TNM_Cruncher.1.sg)
- [db/Amiga/cruncher_Time_Cruncher.1.sg](db/Amiga/cruncher_Time_Cruncher.1.sg)
- [db/Amiga/cruncher_Titanics_Cruncher.1.sg](db/Amiga/cruncher_Titanics_Cruncher.1.sg)
- [db/Binary/data_overlay_null_padding.1.sg](db/Binary/data_overlay_null_padding.1.sg)
- [db/Borland](db/Borland)
- [db/FASM](db/FASM)
- [db/FPC](db/FPC)
- [db/MFC](db/MFC)
- [db/PE/_NetCompilersLibs.4.sg](db/PE/_NetCompilersLibs.4.sg)
- [db/PE/_linkers.6.sg](db/PE/_linkers.6.sg)
- [db/PE/compiler_DMC.6.sg](db/PE/compiler_DMC.6.sg)
- [db/PE/compiler_Excelsior_JET.4.sg](db/PE/compiler_Excelsior_JET.4.sg)
- [db/PE/compiler_FASM.4.sg](db/PE/compiler_FASM.4.sg)
- [db/PE/compiler_Free_Pascal.6.sg](db/PE/compiler_Free_Pascal.6.sg)
- [db/PE/compiler_Go.4.sg](db/PE/compiler_Go.4.sg)
- [db/PE/compiler_IBM_VisualAge_C.6.sg](db/PE/compiler_IBM_VisualAge_C.6.sg)
- [db/PE/compiler_Intel_C.6.sg](db/PE/compiler_Intel_C.6.sg)
- [db/PE/compiler_Kotlin.4.sg](db/PE/compiler_Kotlin.4.sg)
- [db/PE/compiler_LCC-Win32.4.sg](db/PE/compiler_LCC-Win32.4.sg)
- [db/PE/compiler_Lahey_Fortran_90.4.sg](db/PE/compiler_Lahey_Fortran_90.4.sg)
- [db/PE/compiler_MinGW.6.sg](db/PE/compiler_MinGW.6.sg)
- [db/PE/compiler_Nim.4.sg](db/PE/compiler_Nim.4.sg)
- [db/PE/compiler_PureBasic.4.sg](db/PE/compiler_PureBasic.4.sg)
- [db/PE/compiler_TASM32.4.sg](db/PE/compiler_TASM32.4.sg)
- [db/PE/format_AutoHotKey.3.sg](db/PE/format_AutoHotKey.3.sg)
- [db/PE/installer_Adobe_installers.1.sg](db/PE/installer_Adobe_installers.1.sg)
- [db/PE/installer_Astrum.1.sg](db/PE/installer_Astrum.1.sg)
- [db/PE/installer_Wise_Installer.1.sg](db/PE/installer_Wise_Installer.1.sg)
- [db/PE/packer_Nuitka.2.sg](db/PE/packer_Nuitka.2.sg)
- [db/PE/packer_pkr_ce1a.2.sg](db/PE/packer_pkr_ce1a.2.sg)
- [db/PE/protector_Eazfuscator.2.sg](db/PE/protector_Eazfuscator.2.sg)
- [db/PE/sfx_Cab.1.sg](db/PE/sfx_Cab.1.sg)
- [db/PE/sfx_WinZip.1.sg](db/PE/sfx_WinZip.1.sg)
- [db/RosASM](db/RosASM)
- [db/SpASM](db/SpASM)
- [db/TASM32](db/TASM32)
- [db/python](db/python)
- [db/wxWidgets](db/wxWidgets)

</details>



This page covers Detect It Easy's (DiE) extensive database of detection rules for identifying compilers, linkers, runtimes, and language toolchains (such as MinGW, Delphi, Free Pascal, DMC, TASM, Python, Go, and others). These rules analyze binary signatures, PE headers, entry point patterns, and shared framework components to determine the exact toolchain used during compilation and linking.

For Microsoft-specific development tools, see [Microsoft Tools Detection](4.1). For obfuscation and protection tools, see [Packer and Protector Detection](4.2). For legacy DOS tools, see [Legacy DOS and COM Detection](4.4).

## Detection Architecture & Code Mapping

The compiler and linker detection system operates via DiE's signature-based detection engine (`.sg` rules) executing custom DiE-JavaScript scripts. The architecture bridges high-level toolchain identification concepts directly to the underlying detection functions and script files.

### Compiler & Toolchain Detection Flow

```mermaid
graph TD
    Input["PE/Binary Input"] --> CheckRule["Rule Dispatcher"]
    CheckRule --> MinGWRule["MinGW Detection<br/>db/PE/compiler_MinGW.6.sg"]
    CheckRule --> FPCRule["Free Pascal Detection<br/>db/PE/compiler_Free_Pascal.6.sg"]
    CheckRule --> DMCRule["Digital Mars C/C++<br/>db/PE/compiler_DMC.6.sg"]
    CheckRule --> LinkerRule["Linkers Detection<br/>db/PE/_linkers.6.sg"]

    MinGWRule --> GetMinGWVersion["getMinGWVersion()"]
    FPCRule --> CompareEP["PE.compareEP() / PE.findString()"]
    DMCRule --> CheckNet["PE.isNet()"]
    LinkerRule --> GetLinkerVer["PE.getMajorLinkerVersion()"]
```

Sources: `[db/PE/compiler_MinGW.6.sg:9-33](), [db/PE/compiler_Free_Pascal.6.sg:9-49](), [db/PE/compiler_DMC.6.sg:8-12](), [db/PE/_linkers.6.sg:11-20]()`

---

## Linker Detection Methods

Linker detection primarily relies on analyzing PE header information, linker version stamps, and DOS stub signatures. 

### PE Header and Version Analysis

The linker detection engine (`[db/PE/_linkers.6.sg]()`) extracts version information using `PE.getMajorLinkerVersion()` and `PE.getMinorLinkerVersion()` [db/PE/_linkers.6.sg:12-20](). It identifies specific linkers based on major/minor version pairs and custom signatures in the PE/DOS headers:

| Tool / Linker | Major Version | Minor Version | Key Identification Logic | File Reference |
|---|---|---|---|---|
| **GNU Linker ld** | 2 | `<= 40`, `56` | Matches PE optional header linker fields; stamps `*` on minor `56` | `[db/PE/_linkers.6.sg:28-33]()` |
| **LCC Linker** | 2 / 1 | `55`, `3` | Matches minor version `55` (with `*`) or version `1.3` | `[db/PE/_linkers.6.sg:22-44]()` |
| **Polink** | 2 | `50` | Matches Pelles C linker signature | `[db/PE/_linkers.6.sg:34-38]()` |
| **Turbo Linker** | Varies | Varies | Identifies Borland/Turbo Linker strings and `.tls` section for Delphi | `[db/PE/_linkers.6.sg:48-55]()` |
| **Watcom Linker** | 2 | `18` | Matches Windows NT/95 signature strings or linker version `2.18` | `[db/PE/_linkers.6.sg:63-77]()` |
| **PowerBASIC Linker** | 2 | `52` | Sets language to `Basic` | `[db/PE/_linkers.6.sg:78-81]()` |
| **Symantec C/C++** | 7 | `32` | Sets version to `7.2` | `[db/PE/_linkers.6.sg:85-89]()` |

Sources: `[db/PE/_linkers.6.sg:11-102]()`

---

## Compiler and Toolchain Implementations

### MinGW Detection

MinGW executables are detected in `[db/PE/compiler_MinGW.6.sg]()`. The script checks PE linker characteristics, examines `.rsrc` sections to rule out Microsoft linker stubs, and extracts GCC version strings via `getMinGWVersion()` searching the `.rdata` section for `"GCC: "` or `"gcc-"` [db/PE/compiler_MinGW.6.sg:9-33](). It also verifies `.buildid` and `.eh_frame` characteristics to identify stripped or unstripped MinGW binaries [db/PE/compiler_MinGW.6.sg:66-91]().

```mermaid
graph TD
    MinGWStart["detect() in compiler_MinGW.6.sg"] --> CheckLinker["PE.getMajorLinkerVersion() == 2"]
    CheckLinker --> CheckMinor["Minor Version Check <=30, 36, 41, 44, 56"]
    CheckMinor --> ScanRData["getMinGWVersion() searches .rdata for 'GCC:'"]
    ScanRData --> CheckStripped["PE.isOverlayPresent() / .eh_frame"]
    CheckStripped --> MinGWResult["Set sLang = 'C/C++' & result()"]
```

Sources: `[db/PE/compiler_MinGW.6.sg:35-96]()`

### Free Pascal and Lazarus

Free Pascal Compiler (FPC) detection (`[db/PE/compiler_Free_Pascal.6.sg]`) combines entry point comparisons (`PE.compareEP()`) across various FPC versions (0.99 to 2.6.0) with string scanning for `"FPC "` inside data sections (`PE.findString()`) [db/PE/compiler_Free_Pascal.6.sg:9-49](). It also detects Lazarus GUI applications by searching for resource name offsets (`PE.getResourceNameOffset("LAZ_PIC_DIALOG_TEMPLATE")`) [db/PE/compiler_Free_Pascal.6.sg:55-58]().

Sources: `[db/PE/compiler_Free_Pascal.6.sg:9-63]()`

### Digital Mars C/C++ (DMC)

Digital Mars executables are analyzed in `[db/PE/compiler_DMC.6.sg]()`. It excludes .NET assemblies (`PE.isNet()`), matches specific `MZ` headers containing `"Requires Win32   $"`, checks for the presence of the `.CRT$XIA` section, and maps linker versions (`majorVersion` and `minorVersion`) to DMC product versions (e.g., `8.38-8.45` and `8.52-8.57`) [db/PE/compiler_DMC.6.sg:9-28]().

Sources: `[db/PE/compiler_DMC.6.sg:8-32]()`

### Turbo Assembler 32 (TASM32)

TASM32 detection (`[db/PE/compiler_TASM32.4.sg]()`) includes the Borland framework script (`includeScript("Borland")`) and maps the TLINK32 linker version (major `2`, minor `25`) to TASM version `5.X` [db/PE/compiler_TASM32.4.sg:9-18]().

Sources: `[db/PE/compiler_TASM32.4.sg:7-25]()`

### Python Runtimes and Nuitka Compiler

Python toolchain integration uses helper scripts like `[db/python]()`, which defines `getPythonVersionByDll()` to parse python DLL filenames and extract version numbers [db/python:9-32](). This is utilized by packers/compilers such as Nuitka (`[db/PE/packer_Nuitka.2.sg]()`) to identify embedded Python runtimes and OneFile compilation modes [db/PE/packer_Nuitka.2.sg:9-34]().

Sources: `[db/python:9-32](), [db/PE/packer_Nuitka.2.sg:9-34]()`

---

## Framework Files and Shared Logic

DiE uses centralized framework scripts to prevent redundant checks across multiple rules.

### Framework and Shared Script Architecture

```mermaid
graph TD
    ScriptExecution["Script Execution Engine"] --> IncludeFPC["includeScript('FPC')"]
    ScriptExecution --> IncludeBorland["includeScript('Borland')"]
    ScriptExecution --> PythonHelper["db/python<br/>getPythonVersionByDll()"]
    ScriptExecution --> MFCDetect["db/MFC<br/>PE.isLibraryPresentExp()"]
    ScriptExecution --> FASMCheck["db/FASM<br/>bFASM variable"]
    ScriptExecution --> RosASMCheck["db/RosASM<br/>bRosASM variable"]
```

Sources: `[db/PE/compiler_MinGW.6.sg:7](), [db/PE/compiler_TASM32.4.sg:9](), [db/python:9-32](), [db/MFC:9-16](), [db/FASM:10-11](), [db/RosASM:8-11]()`

### Assembler and C++ Runtimes

- **FASM Framework (`[db/FASM]()`)**: Tests the PE DOS stub to detect FASM as a compiler and prevents it from being misidentified as a linker (since FASM has no linker) [db/FASM:5-11]().
- **RosASM Framework (`[db/RosASM]()`)**: Checks for `"RosAsm Assembler"` at offset `0xb0` or matches specific DOS stub bytecode to set `bRosASM` [db/RosASM:7-14]().
- **MFC Framework (`[db/MFC]()`)**: Tests for MFC libraries twice (as a library and compiler) using `PE.isLibraryPresentExp()` and scanning `.data` sections for `'CMFCComObject'` [db/MFC:4-16]().

Sources: `[db/FASM:5-11](), [db/RosASM:7-14](), [db/MFC:4-16]()`

---

# Page: Legacy DOS and COM Detection

# Legacy DOS and COM Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Amiga/compiler_AmigaBasic.4.sg](db/Amiga/compiler_AmigaBasic.4.sg)
- [db/Amiga/compiler_Aztec_C.4.sg](db/Amiga/compiler_Aztec_C.4.sg)
- [db/Amiga/compiler_DICE_C.4.sg](db/Amiga/compiler_DICE_C.4.sg)
- [db/Amiga/compiler_GNU_C.4.sg](db/Amiga/compiler_GNU_C.4.sg)
- [db/Amiga/cruncher_AMOS_Compiler_Cruncher.1.sg](db/Amiga/cruncher_AMOS_Compiler_Cruncher.1.sg)
- [db/Amiga/cruncher_BHC3_Relocatable.1.sg](db/Amiga/cruncher_BHC3_Relocatable.1.sg)
- [db/Amiga/cruncher_Chryseis_Cruncher.1.sg](db/Amiga/cruncher_Chryseis_Cruncher.1.sg)
- [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg](db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg)
- [db/COM/packer_BVorontsov.2.sg](db/COM/packer_BVorontsov.2.sg)
- [db/COM/packer_JESCORE.2.sg](db/COM/packer_JESCORE.2.sg)
- [db/MSDOS/SFX_RTPatch_SFX.1.sg](db/MSDOS/SFX_RTPatch_SFX.1.sg)
- [db/MSDOS/compiler_Realia_SPITBOL.4.sg](db/MSDOS/compiler_Realia_SPITBOL.4.sg)
- [db/MSDOS/extender_RTLink_VM_Manager.0a.sg](db/MSDOS/extender_RTLink_VM_Manager.0a.sg)
- [db/MSDOS/virus.1.sg](db/MSDOS/virus.1.sg)
- [db/PDF/_PDF.0.sg](db/PDF/_PDF.0.sg)
- [db_extra/COM/packer_packers.2.sg](db_extra/COM/packer_packers.2.sg)
- [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg](db_extra/PE/protector_Rockey4nd_Enveloper.2.sg)

</details>



## Purpose and Scope

This document covers Detect It Easy's detection capabilities for MS-DOS executables, COM files, and legacy cryptors, protectors, and viruses targeting 16-bit DOS and legacy environments. The system provides specialized analysis for DOS file formats, COM executables, and maintains an extensive database of detection rules for identifying vintage software protection schemes, compilers, and development tools from the DOS era.

For general binary file analysis, see [Binary and Archive Analysis](#3.2). For modern executable protection detection, see [Packer and Protector Detection](#4.2).

Sources: [db/COM/packer_BVorontsov.2.sg:1-12](), [db/MSDOS/virus.1.sg:1-15]()

## DOS and COM File Format Analysis Framework

The DOS detection system operates through the `MSDOS` and `COM` analysis objects, which provide specialized methods for analyzing 16-bit DOS executables and memory-image COM files.

### MSDOS and COM Object Implementation

The `MSDOS` object (aliased as `X` or `File` within its scope) provides helper functions to navigate the DOS header and calculate file offsets from segmented addresses. Similarly, COM file rules leverage binary comparison and entry point inspection via `COM.compare()` [db/COM/packer_BVorontsov.2.sg:8-10]() and `Binary.compare()` [db_extra/COM/packer_packers.2.sg:7-13]().

Diagram: MSDOS Header Navigation and Address Calculation
```mermaid
graph TB
    subgraph "MSDOS Header Navigation"
        readWord["MSDOS.readWord(offset)"]
        readDword["MSDOS.readDword(offset)"]
    end

    subgraph "Address Calculation Logic"
        getBaseOffset["MSDOS.getBaseOffset(nOffset)"]
        addressToOffset["MSDOS.addressToOffset(nSegment, nOffset)"]
        getEntryPointOffset["MSDOS.getEntryPointOffset(nOffset)"]
        getNEOffset["MSDOS.getNEOffset(nOffset)"]
    end

    readWord --> getBaseOffset
    readWord --> addressToOffset
    readWord --> getEntryPointOffset
    readDword --> getNEOffset
    
    getBaseOffset -- "Uses Header at 0x08" --> addressToOffset
    addressToOffset -- "Uses CS:IP at 0x16:0x14" --> getEntryPointOffset
```
Sources: [db/MSDOS/_init:4-58](), [db/COM/packer_BVorontsov.2.sg:1-12]()

## Detection Rule Structure for DOS and COM Files

DOS and COM detection rules follow the standard DiE-JS signature format but employ platform-specific analysis techniques. Rules typically use entry point pattern matching combined with byte-level analysis.

Diagram: Detection Flow for Legacy Formats
```mermaid
graph LR
    subgraph "Code Entity Space"
        DetectFunc["detect() function"]
        MSDOSObj["MSDOS / COM object"]
        CompareEP["compareEP() / compare()"]
        ResultFunc["result()"]
    end

    subgraph "Natural Language Logic"
        PatternMatch["Match Hex Signature"]
        Metadata["Assign Version/Lang"]
        Output["Return Detection Result"]
    end

    DetectFunc --> MSDOSObj
    MSDOSObj --> CompareEP
    CompareEP -- "Hex String" --> PatternMatch
    PatternMatch -- "If True" --> Metadata
    Metadata --> ResultFunc
    ResultFunc --> Output
```
Sources: [db/COM/packer_BVorontsov.2.sg:1-12](), [db/COM/packer_JESCORE.2.sg:1-18]()

## Legacy Protectors, Cryptors, Viruses, and Packers

The database includes specialized rules for identifying malicious or protective code commonly found in legacy environments, including COM packers and MSDOS virus strains.

### Detection Categories

| Category | Description | Example Rule & Source |
| :--- | :--- | :--- |
| **Virus** | Detection of 16-bit file infectors | `TaiPan.438`, `Burglar.1150` [db/MSDOS/virus.1.sg:7-13]() |
| **Packer** | COM and executable compression | `B. Vorontsov`, `JESCORE` [db/COM/packer_BVorontsov.2.sg:5-10](), [db/COM/packer_JESCORE.2.sg:5-15]() |
| **Extender** | DOS extenders and VM managers | `.RTLink VM Manager` [db/MSDOS/extender_RTLink_VM_Manager.0a.sg:4-9]() |
| **SFX** | Self-extracting archives | `RTPatch SFX` [db/MSDOS/SFX_RTPatch_SFX.1.sg:4-10]() |

Sources: [db/MSDOS/virus.1.sg:4-13](), [db/COM/packer_BVorontsov.2.sg:1-12](), [db/COM/packer_JESCORE.2.sg:1-18](), [db/MSDOS/extender_RTLink_VM_Manager.0a.sg:4-9](), [db/MSDOS/SFX_RTPatch_SFX.1.sg:4-10]()

## Cross-Platform Legacy Detection (Amiga)

The legacy detection framework extends to other vintage platforms like Amiga. The `Amiga` object provides `compareEP` functionality for 68k-based executables.

| Compiler | Version | Language | Signature Snippet | Source |
| :--- | :--- | :--- | :--- | :--- |
| **Aztec C** | 5.0a | C | `4ef9########2a4f61..` [db/Amiga/compiler_Aztec_C.4.sg:8-11]() | [db/Amiga/compiler_Aztec_C.4.sg:1-37]() |
| **AmigaBasic** | N/A | BASIC | `23c0........23c8....` [db/Amiga/compiler_AmigaBasic.4.sg:8-10]() | [db/Amiga/compiler_AmigaBasic.4.sg:1-15]() |

Sources: [db/Amiga/compiler_Aztec_C.4.sg:1-37](), [db/Amiga/compiler_AmigaBasic.4.sg:1-15]()

## Summary of Initialized Objects

The following objects are initialized for legacy and specific format detection:
* **MSDOS**: [db/MSDOS/_init:4-5]()
* **NE (New Executable)**: [db/NE/_init:4-5]()
* **LE (Linear Executable)**: [db/LE/_init:4-5]()
* **LX (Linear Executable eXtended)**: [db/LX/_init:4-5]()
* **MACH (Mach-O)**: [db/MACH/_init:4-5]()

Sources: [db/MSDOS/_init:1-5](), [db/NE/_init:1-5](), [db/LE/_init:1-5](), [db/LX/_init:1-5](), [db/MACH/_init:1-5]()

---

# Page: Libraries, Game Engines and Installers

# Libraries, Game Engines and Installers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Binary/data_overlays.6.sg](db/Binary/data_overlays.6.sg)
- [db/PE/archive_7z.6.sg](db/PE/archive_7z.6.sg)
- [db/PE/compiler_DarkBASIC.4.sg](db/PE/compiler_DarkBASIC.4.sg)
- [db/PE/custom_sfx_installers.1.sg](db/PE/custom_sfx_installers.1.sg)
- [db/PE/game_engine_AGS.3.sg](db/PE/game_engine_AGS.3.sg)
- [db/PE/game_engine_Atlas.3.sg](db/PE/game_engine_Atlas.3.sg)
- [db/PE/game_engine_ClickteamFusion.3.sg](db/PE/game_engine_ClickteamFusion.3.sg)
- [db/PE/game_engine_DEV7.3.sg](db/PE/game_engine_DEV7.3.sg)
- [db/PE/game_engine_Director.3.sg](db/PE/game_engine_Director.3.sg)
- [db/PE/game_engine_Godot.3.sg](db/PE/game_engine_Godot.3.sg)
- [db/PE/game_engine_RenderWare.3.sg](db/PE/game_engine_RenderWare.3.sg)
- [db/PE/game_engine_Sputm.3.sg](db/PE/game_engine_Sputm.3.sg)
- [db/PE/game_engine_Wintermute.3.sg](db/PE/game_engine_Wintermute.3.sg)
- [db/PE/installer_CreateInstall.1.sg](db/PE/installer_CreateInstall.1.sg)
- [db/PE/installer_Excelsior_Installer.1.sg](db/PE/installer_Excelsior_Installer.1.sg)
- [db/PE/installer_Gentee_Installer.1.sg](db/PE/installer_Gentee_Installer.1.sg)
- [db/PE/installer_Ghost_Installer.1.sg](db/PE/installer_Ghost_Installer.1.sg)
- [db/PE/installer_Inno_Setup_Module.1.sg](db/PE/installer_Inno_Setup_Module.1.sg)
- [db/PE/installer_InstallAnywhere.1.sg](db/PE/installer_InstallAnywhere.1.sg)
- [db/PE/installer_InstallShield.1.sg](db/PE/installer_InstallShield.1.sg)
- [db/PE/installer_InstallUs.1.sg](db/PE/installer_InstallUs.1.sg)
- [db/PE/installer_Myriad_Install.1.sg](db/PE/installer_Myriad_Install.1.sg)
- [db/PE/installer_Nullsoft_Scriptable_Install_System.1.sg](db/PE/installer_Nullsoft_Scriptable_Install_System.1.sg)
- [db/PE/installer_PackageForTheWeb.1.sg](db/PE/installer_PackageForTheWeb.1.sg)
- [db/PE/installer_Pantaray_QSetup.1.sg](db/PE/installer_Pantaray_QSetup.1.sg)
- [db/PE/installer_VMWare.1.sg](db/PE/installer_VMWare.1.sg)
- [db/PE/installer_WiX_Toolset_installer.1.sg](db/PE/installer_WiX_Toolset_installer.1.sg)
- [db/PE/library_Audiokinetic.4.sg](db/PE/library_Audiokinetic.4.sg)
- [db/PE/library_AutoMapper.4.sg](db/PE/library_AutoMapper.4.sg)
- [db/PE/library_Bogus.4.sg](db/PE/library_Bogus.4.sg)
- [db/PE/library_BouncyCastle.4.sg](db/PE/library_BouncyCastle.4.sg)
- [db/PE/library_CommunityToolkit.Mvvm.4.sg](db/PE/library_CommunityToolkit.Mvvm.4.sg)
- [db/PE/library_Direct3D.4.sg](db/PE/library_Direct3D.4.sg)
- [db/PE/library_EPPlus.4.sg](db/PE/library_EPPlus.4.sg)
- [db/PE/library_FluentAssertions.4.sg](db/PE/library_FluentAssertions.4.sg)
- [db/PE/library_Flurl.Http.4.sg](db/PE/library_Flurl.Http.4.sg)
- [db/PE/library_Hangfire.4.sg](db/PE/library_Hangfire.4.sg)
- [db/PE/library_Microsoft.Playwright.4.sg](db/PE/library_Microsoft.Playwright.4.sg)
- [db/PE/library_MySqlConnector.4.sg](db/PE/library_MySqlConnector.4.sg)
- [db/PE/library_NAudio.4.sg](db/PE/library_NAudio.4.sg)
- [db/PE/library_NLog.4.sg](db/PE/library_NLog.4.sg)
- [db/PE/library_Npgsql.4.sg](db/PE/library_Npgsql.4.sg)
- [db/PE/library_Quartz.NET.4.sg](db/PE/library_Quartz.NET.4.sg)
- [db/PE/library_QuestPDF.4.sg](db/PE/library_QuestPDF.4.sg)
- [db/PE/library_Refit.4.sg](db/PE/library_Refit.4.sg)
- [db/PE/library_Selenium.WebDriver.4.sg](db/PE/library_Selenium.WebDriver.4.sg)
- [db/PE/library_StackExchange.Redis.4.sg](db/PE/library_StackExchange.Redis.4.sg)
- [db/PE/packer_ASPack.2.sg](db/PE/packer_ASPack.2.sg)
- [db/PE/packer_RLPack.2.sg](db/PE/packer_RLPack.2.sg)
- [db/PE/packer_WWPack32.2.sg](db/PE/packer_WWPack32.2.sg)
- [db/PE/player_players.1.sg](db/PE/player_players.1.sg)
- [db/PE/protector_PE-Shield.2.sg](db/PE/protector_PE-Shield.2.sg)
- [db/PE/sfx_12Ghosts_Zip2.1.sg](db/PE/sfx_12Ghosts_Zip2.1.sg)
- [db/PE/sfx_LZH_SFX.1.sg](db/PE/sfx_LZH_SFX.1.sg)
- [db/PE/sfx_Paquet.1.sg](db/PE/sfx_Paquet.1.sg)
- [db/PE/sfx_WinRAR.1.sg](db/PE/sfx_WinRAR.1.sg)
- [db/PE/sfx_Zip_SFX.2.sg](db/PE/sfx_Zip_SFX.2.sg)
- [db/PE/sfx_rar.1.sg](db/PE/sfx_rar.1.sg)
- [db_extra/PE/installer_SetupBuilder.1.sg](db_extra/PE/installer_SetupBuilder.1.sg)
- [db_extra/PE/installer_instyler.1.sg](db_extra/PE/installer_instyler.1.sg)

</details>



## Purpose and Scope

This page documents the detection rules and pattern-matching strategies used by Detect It Easy (DiE) to identify third-party native and managed libraries, game development frameworks, deployment installers, and self-extracting (SFX) archive modules. These rules reside primarily within the `.sg` (DiE JavaScript) script databases (`db/` and `db_extra/`), leveraging PE headers, overlay data, export tables, import libraries, and string metadata to accurately classify application components.

Sources: `db/PE/game_engine_Director.3.sg:1-40`, `db/PE/library_Direct3D.4.sg:1-43`

---

## 1. Game Engine Detection Subsystem

Game engine detection rules inspect specific structural fingerprints left by framework runtimes, such as embedded resource markers, specialized section naming conventions, exported runtime functions, and version copyright strings.

### Key Game Engine Detection Rules
* **Director (Macromedia/Adobe):** Analyzes export functions like `_FindEmbeddedMovie` or checks product name and copyright strings in version metadata (`db/PE/game_engine_Director.3.sg:7-35`).
* **Clickteam Fusion:** Validates export presence (`zi32Support`) combined with specific overlay byte signatures (`db/PE/game_engine_ClickteamFusion.3.sg:11-15`).
* **Adventure Game Studio (AGS):** Detects custom overlay signatures (`434c49421a`) or description string markers (`db/PE/game_engine_AGS.3.sg:8-16`).
* **RenderWare:** Identifies engine usage via proprietary compiler section names such as `_rwdseg` or `_rwcseg` (`db/PE/game_engine_RenderWare.3.sg:8-10`).
* **Godot, Wintermute, Atlas, DEV7:** Match specific runtime file description fields and internal virtual machine identifiers (`db/PE/game_engine_Godot.3.sg:8-11`, `db/PE/game_engine_Wintermute.3.sg:8-11`, `db/PE/game_engine_Atlas.3.sg:8-11`, `db/PE/game_engine_DEV7.3.sg:8-12`).

```mermaid
graph TD
    Start[FileAnalysisStart] --> CheckPE{IsPE}
    CheckPE -->|Yes| EngineRules[GameEngineScriptEvaluation]
    EngineRules -->|Director| DirCheck["game_engine_Director.3.sg: PE.isExportFunctionPresent('_FindEmbeddedMovie')"]
    EngineRules -->|Clickteam| CC_Check["game_engine_ClickteamFusion.3.sg: PE.compareOverlay()"]
    EngineRules -->|RenderWare| RW_Check["game_engine_RenderWare.3.sg: PE.isSectionNamePresent('_rwdseg')"]
    DirCheck --> Reg[ResultRegistration]
    CC_Check --> Reg
    RW_Check --> Reg
    
    Sources: db/PE/game_engine_Director.3.sg:7-39, db/PE/game_engine_ClickteamFusion.3.sg:11-17, db/PE/game_engine_RenderWare.3.sg:8-11
```

Sources: `db/PE/game_engine_Director.3.sg:1-40`, `db/PE/game_engine_ClickteamFusion.3.sg:1-17`, `db/PE/game_engine_AGS.3.sg:1-21`, `db/PE/game_engine_RenderWare.3.sg:1-12`, `db/PE/game_engine_Godot.3.sg:1-14`

---

## 2. Library and Framework Identification

DiE categorizes both native graphics/audio libraries and managed .NET NuGet dependencies by iterating through dependency tables, export address tables (EAT), or metadata tokens.

### Native Libraries
* **Direct3D:** Iterates through imported libraries and export function names using regex matching (`/d3dx?(\d{1,2})/i`) to determine the exact DirectX version (`db/PE/library_Direct3D.4.sg:11-26`).
* **Audiokinetic Wwise:** Checks for thread-local storage allocation symbols (`AkTlsAllocateSlot`) in both imports and exports (`db/PE/library_Audiokinetic.4.sg:9-14`).

### Managed (.NET) Libraries
Managed library rules inspect metadata for popular NuGet packages and frameworks embedded in assembly references, including:
* Cryptography and Utilities: `BouncyCastle` (`db/PE/library_BouncyCastle.4.sg:1-5`), `FluentAssertions` (`db/PE/library_FluentAssertions.4.sg:1-5`), `Bogus` (`db/PE/library_Bogus.4.sg:1-5`).
* Data and Networking: `MySqlConnector` (`db/PE/library_MySqlConnector.4.sg:1-5`), `Npgsql` (`db/PE/library_Npgsql.4.sg:1-5`), `StackExchange.Redis` (`db/PE/library_StackExchange.Redis.4.sg:1-5`), `Flurl.Http` (`db/PE/library_Flurl.Http.4.sg:1-5`).
* Infrastructure and Logging: `NLog` (`db/PE/library_NLog.4.sg:1-5`), `Hangfire` (`db/PE/library_Hangfire.4.sg:1-5`), `Quartz.NET` (`db/PE/library_Quartz.NET.4.sg:1-5`), `AutoMapper` (`db/PE/library_AutoMapper.4.sg:1-5`), `NAudio` (`db/PE/library_NAudio.4.sg:1-5`).

```mermaid
graph TD
    LibraryScan[LibraryDetectionRoutine] --> NativeCheck[NativeLibraryScan]
    LibraryScan --> ManagedCheck[.NETAssemblyScan]
    
    NativeCheck --> D3D["library_Direct3D.4.sg: PE.getNumberOfImports() & PE.getImportLibraryName()"]
    NativeCheck --> Wwise["library_Audiokinetic.4.sg: PE.isFunctionPresent('AkTlsAllocateSlot')"]
    
    ManagedCheck --> NuGetRefs[InspectManagedMetadataReferences]
    NuGetRefs --> NLog["library_NLog.4.sg"]
    NuGetRefs --> Redis["library_StackExchange.Redis.4.sg"]
    
    D3D --> FinalRes[result()]
    Wwise --> FinalRes
    NLog --> FinalRes
    Redis --> FinalRes
    
    Sources: db/PE/library_Direct3D.4.sg:10-43, db/PE/library_Audiokinetic.4.sg:9-15
```

Sources: `db/PE/library_Direct3D.4.sg:1-43`, `db/PE/library_Audiokinetic.4.sg:1-16`, `db/PE/library_BouncyCastle.4.sg:1-5`, `db/PE/library_NLog.4.sg:1-5`, `db/PE/library_StackExchange.Redis.4.sg:1-5`

---

## 3. Installers and Self-Extracting (SFX) Archives

Installers and SFX modules are identified by analyzing entry point byte patterns combined with trailing overlay payloads or archive header signatures.

### Installer Signatures
* **Instyler:** Validates compiler entry stubs (Borland Delphi variants) alongside specific installer overlay magic headers (`PE.compareOverlay("'IS'011a")`) (`db_extra/PE/installer_instyler.1.sg:7-11`).
* **InstallShield, SetupBuilder, WiX Toolset, InstallAnywhere:** Identified via embedded resource blocks, string tables, or specific bootstrapper stub characteristics.

### SFX Archive Modules
* **LZH SFX:** Evaluates entry point byte sequences for custom unpacker stubs coupled with archive headers (`'-lh'..'-'`) in the file overlay (`db/PE/sfx_LZH_SFX.1.sg:7-18`).
* **WinRAR / Zip SFX:** Scans for archive-specific magic numbers and self-extracting stub headers appended to executable bodies.

```mermaid
graph TD
    SFXScan[SFXAndInstallerAnalysis] --> EPCheck[PE.compareEP]
    EPCheck --> MatchStub{StubRecognized}
    MatchStub -->|Yes| OverlayCheck[PE.compareOverlay or PE.getOverlayOffset]
    OverlayCheck --> ValidateMagic{MatchArchiveHeader}
    ValidateMagic -->|'-lh'..'-'| LZH["sfx_LZH_SFX.1.sg: LZH SFX Detected"]
    ValidateMagic -->|'IS'011a| Instyler["installer_instyler.1.sg: Instyler Detected"]
    LZH --> ReturnRes[result()]
    Instyler --> ReturnRes
    
    Sources: db/PE/sfx_LZH_SFX.1.sg:6-23, db_extra/PE/installer_instyler.1.sg:6-14
```

Sources: `db/PE/sfx_LZH_SFX.1.sg:1-24`, `db_extra/PE/installer_instyler.1.sg:1-15`

---

# Page: Heuristic Analysis

# Heuristic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg](db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg)
- [db/Binary/audio.1.sg](db/Binary/audio.1.sg)
- [db/Binary/formats.1.sg](db/Binary/formats.1.sg)
- [db/Binary/graphics.1.sg](db/Binary/graphics.1.sg)
- [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg](db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg)
- [db/PE/_init](db/PE/_init)
- [db/PE/library_GoldSrc.3.sg](db/PE/library_GoldSrc.3.sg)
- [db/PE/tool_ImpRec.6.sg](db/PE/tool_ImpRec.6.sg)
- [db/_db_caching](db/_db_caching)
- [db/_debug](db/_debug)
- [db/_init](db/_init)
- [db/_runtime_helpers](db/_runtime_helpers)
- [db/bytecodeparsers](db/bytecodeparsers)
- [db/cab](db/cab)
- [db/chunkparsers](db/chunkparsers)
- [db/language](db/language)
- [db/read](db/read)
- [db/soundchips](db/soundchips)
- [db/zip-file](db/zip-file)

</details>



The heuristic analysis system provides advanced behavioral and pattern-based detection capabilities that examine structural anomalies, obfuscation techniques, and suspicious characteristics beyond simple signature matching. This system operates when heuristic scanning is explicitly enabled via `PE.isHeuristicScan()` or `Binary.isHeuristicScan()` and performs deep inspection of file formats, bytecode patterns, and behavioral indicators [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:112-140](), [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg:8-125]().

For signature-based detection rules, see [Detection Rules Database](#4). For specific file format analysis capabilities, see [File Format Analysis](#3).

## Architecture Overview

The heuristic analysis system operates through specialized detection engines that analyze different aspects of executable files and binary data. It leverages modular script execution (`__GenericHeuristicAnalysis_By_DosX.7.sg`, `__MiniJavaScriptHeuristic_By_DosX.7.sg`) and structured logging flags (`logType`) [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:97-140](), [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg:8-23]().

### Heuristic Analysis Flow

```mermaid
graph TD
    Input["File Input"] --> HeurCheck{"isHeuristicScan()"}
    HeurCheck -->|false| Warning["Log warning: '--verbose' suggested"]
    HeurCheck -->|true| Dispatcher["detect() / main()"]
    
    Dispatcher --> InitCache["initializeCache()"]
    InitCache --> CoreScan["__GenericHeuristicAnalysis_By_DosX.7.sg: main()"]
    
    CoreScan --> NetCheck{"PE_Cached.isDotNet"}
    NetCheck -->|true| NetObf["scanForObfuscations_NET()"]
    NetCheck -->|false| NativeObf["scanForObfuscations_Native()"]
    
    NetObf --> CommonScans["Heuristic Modules"]
    NativeObf --> CommonScans
    
    CommonScans --> ResultProc["result() / _setResult()"]
    ResultProc --> VerboseCheck{"PE.isVerbose()"}
    
    VerboseCheck -->|true| LangScan["_setLang()"]
    VerboseCheck -->|false| Complete["Scan completed"]
    LangScan --> Complete
```
Sources: [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:112-140](), [db/_init:75-107](), [db/language:17-47]()

## Generic Heuristic Analysis Engine

The core heuristic engine, implemented in `__GenericHeuristicAnalysis_By_DosX.7.sg`, handles complex PE and binary anomaly checks, cache management, and packer heuristics. For details, see [Generic Heuristic Analysis Engine](#5.1).

Sources: [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:97-128]()

## Extension-based Heuristics

Extension-based heuristics validate file contents against expected suffixes using `Binary.getFileSuffix()` and `Binary.isPlainText()`, supporting specialized parsing for scripts, batch files, and mini JavaScript modules. For details, see [Extension-based Heuristics](#5.2).

### File Type Validation Flow

```mermaid
graph LR
    BinaryObj["Binary Object"] --> Suffix["Binary.getFileSuffix()"]
    Suffix --> CheckType{"Binary.isPlainText()"}
    
    CheckType -->|false| Bytecode["options = 'bytecode'"]
    CheckType -->|true| ContentScan["Binary.getString()"]
    
    ContentScan --> Segments["Segment Parsing"]
    Segments --> Minified{"minified/compiled check"}
    Minified -->|true| SetResult["_setResult(~language, JavaScript)"]
    Minified -->|false| SetResult
```
Sources: [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg:14-123]()

Sources: [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg:14-123]()

## .NET Obfuscation and Anti-Analysis Detection

Managed-code heuristics inspect .NET assemblies for control flow obfuscation, integer confusion, virtualization markers, anti-tampering measures, and sandbox evasion techniques. For details, see [.NET Obfuscation and Anti-Analysis Detection](#5.3).

Sources: [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:112-140]()

## YARA and PEiD Rule Integration

The detection database integrates YARA rules and legacy PEiD signatures to flag anomalies, packers, cryptographic routines, and known malware footprints. For details, see [YARA and PEiD Rule Integration](#5.4).

Sources: [db/PE/tool_ImpRec.6.sg:5-15]()

## Result Processing and Logging

Heuristic findings are processed using the global result framework (`result()` and `_setResult()`) which handles duplicate thresholds and language association (`_setLang()`) [db/_init:18-106](), [db/language:17-47]().

| Option Component | Description | Source Code Reference |
|---|---|---|
| `~language` | Heuristically detected programming language | [db/language:46]() |
| `HEUR` | Prefix for generic heuristic findings | [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:107]() |
| `bytecode` | Detected non-text script content | [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg:26]() |

Sources: [db/_init:75-107](), [db/language:17-47](), [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:107](), [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg:26]()

---

# Page: Generic Heuristic Analysis Engine

# Generic Heuristics Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg](db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg)
- [db/Binary/audio.1.sg](db/Binary/audio.1.sg)
- [db/Binary/formats.1.sg](db/Binary/formats.1.sg)
- [db/Binary/graphics.1.sg](db/Binary/graphics.1.sg)
- [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg](db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg)
- [db/PE/_init](db/PE/_init)
- [db/PE/library_GoldSrc.3.sg](db/PE/library_GoldSrc.3.sg)
- [db/PE/tool_ImpRec.6.sg](db/PE/tool_ImpRec.6.sg)
- [db/_db_caching](db/_db_caching)
- [db/_debug](db/_debug)
- [db/_init](db/_init)
- [db/_runtime_helpers](db/_runtime_helpers)
- [db/bytecodeparsers](db/bytecodeparsers)
- [db/cab](db/cab)
- [db/chunkparsers](db/chunkparsers)
- [db/language](db/language)
- [db/read](db/read)
- [db/soundchips](db/soundchips)
- [db/zip-file](db/zip-file)
- [dbs_min/db/Binary/archive_DXA.1.sg](dbs_min/db/Binary/archive_DXA.1.sg)
- [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg](dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg)
- [dbs_min/db/PE/library_DHCPCSVC.4.sg](dbs_min/db/PE/library_DHCPCSVC.4.sg)
- [dbs_min/db/PE/library_ESENT.4.sg](dbs_min/db/PE/library_ESENT.4.sg)
- [dbs_min/db/PE/library_Fox_Pro.4.sg](dbs_min/db/PE/library_Fox_Pro.4.sg)
- [dbs_min/db/PE/library_GoldSrc.3.sg](dbs_min/db/PE/library_GoldSrc.3.sg)
- [dbs_min/db/PE/library_Nvidia_DLSS_NR.4.sg](dbs_min/db/PE/library_Nvidia_DLSS_NR.4.sg)
- [dbs_min/db/PE/library_Nvidia_DLSS_NTC.4.sg](dbs_min/db/PE/library_Nvidia_DLSS_NTC.4.sg)
- [dbs_min/db/PE/packer_Nuitka.2.sg](dbs_min/db/PE/packer_Nuitka.2.sg)
- [dbs_min/db/PE/protector_ASM_Guard.2.sg](dbs_min/db/PE/protector_ASM_Guard.2.sg)
- [dbs_min/db/PE/protector_BatchToApp.2.sg](dbs_min/db/PE/protector_BatchToApp.2.sg)
- [dbs_min/db/_metadata/PE.txt](dbs_min/db/_metadata/PE.txt)
- [dbs_min/db/info.ini](dbs_min/db/info.ini)
- [dbs_min/db/language](dbs_min/db/language)
- [dbs_min/db/python](dbs_min/db/python)
- [dbs_min/db_extra/info.ini](dbs_min/db_extra/info.ini)
- [dbs_min/timestamp.log](dbs_min/timestamp.log)

</details>



The Generic Heuristic Analysis Engine (`__GenericHeuristicAnalysis_By_DosX.7.sg`) is the core behavioral and pattern-matching component of Detect It Easy (DiE). It inspects executable files for obfuscation, packers, protectors, licensing systems, debugging data, structural anomalies, and potential malicious code through deep static inspection, bytecode evaluation, and native emulation heuristics [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:26-32]().

## Architecture Overview

The heuristic engine coordinates execution via entry points (`detect()` and `main()`) that check scan flags, initialize cached metadata, dispatch platform-specific inspection routines, and finalize the execution context [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3-3]().

```mermaid
graph TB
    subgraph "Execution Bootstrap Entity Space"
        detect["detect()"]
        main["main()"]
        envCheck["stubForWrongEnvironment()"]
        engCheck["stubForLegacyEngines()"]
    end

    subgraph "Lifecycle & Caching Entity Space"
        initCache["initializeCache()"]
        unloadCache["unloadCache()"]
        peCached["PE_Cached Object"]
    end

    subgraph "Dispatch Entity Space"
        netBranch["PE_Cached.isDotNet"]
        netScans["scanForObfuscations_NET()<br/>scanForAntiAnalysis_NET()"]
        nativeScans["scanForObfuscations_Native()<br/>scanForAntiAnalysis_Native()"]
        sharedScans["scanForPackersAndCryptors_NET_and_Native()<br/>scanForLicensingSystems_NET_and_Native()<br/>scanForBadFileFormat_NET_and_Native()"]
    end

    detect --> envCheck
    detect --> engCheck
    detect --> main
    main --> initCache
    initCache --> peCached
    main --> netBranch
    netBranch -- "true" --> netScans
    netBranch -- "false" --> nativeScans
    main --> sharedScans
    main --> unloadCache
```

**Sources:** [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:113-145](), [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3-3]()

## Cache Lifecycle Management

To optimize performance during deep recursive scans across sections, resources, and imports, the engine builds a volatile cache mapping (`PE_Cached`) during initialization and purges it upon completion [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:6-13]().

| Function / Component | Role | Description |
|----------------------|------|-------------|
| `initializeCache()` | Setup | Queries PE characteristics, section layouts, entry point attributes, and populates `PE_Cached` properties [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:6-12]() |
| `unloadCache()` | Teardown | Deletes all keys from `PE_Cached` and resets instruction tracking buffers [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:13-13]() |
| `PE_Cached` | Data Store | Holds cached flags (`isDotNet`, `is64`, `numberOfSections`, etc.) to prevent redundant API calls [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:6-11]() |

```mermaid
graph LR
    subgraph "Cache Lifecycle Code Entities"
        init["initializeCache()"]
        populate["PE_Cached Property Assignment"]
        use["Scan Modules Read PE_Cached"]
        unload["unloadCache()"]
    end

    init --> populate
    populate --> use
    use --> unload
```

**Sources:** [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:6-13]()

## Native Scan and Anomaly Heuristics

When processing native PE binaries (`PE_Cached.isDotNet === false`), the engine invokes native obfuscation and anti-analysis routines alongside cross-platform inspection functions [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3-3]().

```mermaid
graph TD
    subgraph "Native Analysis Entity Space"
        nativeObf["scanForObfuscations_Native()"]
        nativeAnti["scanForAntiAnalysis_Native()"]
        fileAnom["scanNameForAnomalies_FileSystem_NET_and_Native()"]
    end

    subgraph "Inspection Targets"
        epPattern["Entry Point Opcode & Emulation<br/>emulateAndGetEpAsmPattern()"]
        dosStub["DOS Stub Integrity<br/>dosStubOffset / dosStubSize"]
        sectionLayout["Section Name & Count Validation<br/>numberOfSections / section[]"]
        resources["Unmanaged Resource Names<br/>numberOfUnmanagedResources"]
    end

    nativeObf --> epPattern
    nativeObf --> dosStub
    nativeObf --> sectionLayout
    nativeObf --> resources
    nativeAnti --> fileAnom
```

**Sources:** [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3-25]()

## Packer and Cryptor Heuristics

The engine coordinates packer, cryptor, and protector identification across both managed (.NET) and native application structures via dedicated cross-platform scanners [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3-3]().

| Scanner Function | Target Domain | Key Detection Focus |
|------------------|---------------|---------------------|
| `scanForPackersAndCryptors_NET_and_Native()` | Universal | Known packer signatures, section entropy anomalies, abnormal section characteristics [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3-3]() |
| `scanForLicensingSystems_NET_and_Native()` | Universal | DRM, licensing wrappers, and commercial protection stubs [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3-3]() |
| `scanForBadFileFormat_NET_and_Native()` | Universal | Malformed headers, overlapping section physical offsets, truncated binaries [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3-3]() |

**Sources:** [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3-3]()

## Logging and Result Reporting

Diagnostic feedback and logging use hierarchical `logType` levels to control output verbosity [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:99-108]().

```mermaid
graph LR
    subgraph "Logging Entity Space"
        warn["logType.warning (-2)"]
        about["logType.about (-1)"]
        nothing["logType.nothing (0)"]
        any["logType.any (1)"]
        net["logType.net (2)"]
        emul["logType.emulation (3)"]
    end

    subgraph "Execution Output"
        logCall["log(type, message)"]
        stdoutCall["stdout(message)"]
    end

    warn --> logCall
    about --> logCall
    nothing --> logCall
    any --> logCall
    net --> logCall
    emul --> logCall
    logCall --> stdoutCall
```

**Sources:** [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:99-108](), [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3-5]()

---

# Page: Extension-based Heuristics

# Extension-based Heuristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Binary/__MiniBatchHeuristic_By_DosX.7.sg](db/Binary/__MiniBatchHeuristic_By_DosX.7.sg)
- [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg](db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg)
- [db/MSDOS/SFX_RTPatch_SFX.1.sg](db/MSDOS/SFX_RTPatch_SFX.1.sg)
- [db/MSDOS/compiler_Realia_SPITBOL.4.sg](db/MSDOS/compiler_Realia_SPITBOL.4.sg)
- [db/MSDOS/extender_RTLink_VM_Manager.0a.sg](db/MSDOS/extender_RTLink_VM_Manager.0a.sg)
- [dbs_min/db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg](dbs_min/db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg)
- [dbs_min/db/PE/compiler_DMC.6.sg](dbs_min/db/PE/compiler_DMC.6.sg)
- [dbs_min/db/PE/compiler_Intel_C.6.sg](dbs_min/db/PE/compiler_Intel_C.6.sg)
- [dbs_min/db/PE/game_engine_lchcdap.3.sg](dbs_min/db/PE/game_engine_lchcdap.3.sg)
- [dbs_min/db/PE/library_Mikmod.4.sg](dbs_min/db/PE/library_Mikmod.4.sg)
- [dbs_min/db/PE/library_Nvidia_DLSS.4.sg](dbs_min/db/PE/library_Nvidia_DLSS.4.sg)
- [dbs_min/db/PE/library_TimeZoneConverter.4.sg](dbs_min/db/PE/library_TimeZoneConverter.4.sg)
- [dbs_min/db/PE/library_prometheus-net.4.sg](dbs_min/db/PE/library_prometheus-net.4.sg)
- [dbs_min/db/PE/packer_pkr_ce1a.2.sg](dbs_min/db/PE/packer_pkr_ce1a.2.sg)

</details>



Extension-based heuristics provide file type detection based on file extensions, content analysis, and binary/text classification. This system serves as a fallback detection mechanism when more specific format analyzers cannot identify a file, ensuring comprehensive coverage across diverse file types.

For advanced pattern-based detection capabilities, see [Generic Heuristic Analysis Engine](#5.1). For format-specific analysis of executables and binaries, see [File Format Analysis](#3).

## Purpose and Architecture

Extension-based heuristics operate as part of DiE's multi-layered detection framework, providing broad file type classification when signature-based detection methods are insufficient. The system combines file extension analysis with binary/text content classification to categorize files into appropriate types and formats.

### Detection Flow Architecture

```mermaid
flowchart TD
    FileInput["FileInput"] --> HeuristicCheck{"Binary.isHeuristicScan()"}
    HeuristicCheck -->|Yes| ExtractExtension["Binary.getFileSuffix().toLowerCase()"]
    HeuristicCheck -->|No| Skip["SkipExtensionHeuristics"]
    
    ExtractExtension --> ContentCheck["!Binary.isPlainText()"]
    ContentCheck --> DatabaseLookup["ExtensionDatabaseLookup"]
    
    DatabaseLookup --> MatchLoop["MatchExtensionAndBinaryFlag"]
    MatchLoop --> ResultCheck{"_getNumberOfResults() < 1"}
    ResultCheck -->|Yes| SetResult["_setResult(type, name, '', 'by extension')"]
    ResultCheck -->|No| SkipDuplicate["SkipAlreadyDetected"]
    
    SetResult --> Complete["DetectionComplete"]
    SkipDuplicate --> Complete
    Skip --> Complete
```

The extension-based heuristics only activate during heuristic scanning mode, preventing interference with more precise detection methods.

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:12-13]()

### Extension Database Structure

The core extension database uses a structured approach to map file extensions to their corresponding types and characteristics:

```mermaid
erDiagram
    ExtensionEntry {
        array ext "File extensions"
        string type "Category type"
        string name "Display name"
        boolean bin "Binary flag"
    }
    
    Categories {
        string language "Programming languages"
        string format "File formats"
        string audio "Audio formats"
    }
    
    ExtensionEntry ||--|| Categories : categorizes
```

**Extension Entry Structure:**
- `ext`: Array of file extensions (e.g., `["cpp", "hpp"]`)
- `type`: Category classification (`"language"`, `"format"`, `"audio"`)
- `name`: Human-readable description (`"C++"`, `"JPEG Image"`)
- `bin`: Binary content flag (`true` for binary, `false` for text)

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:17-101]()

## Extension Database Categories

### Programming Languages

The system recognizes numerous programming languages and script types:

| Extension | Language | Binary Flag |
|-----------|----------|-------------|
| `c`, `h` | C | false |
| `cpp`, `hpp` | C++ | false |
| `cs` | C# | false |
| `java` | Java | false |
| `py` | Python | false |
| `json` | JavaScript Object Notation | false |
| `php` | PHP | false |
| `rb` | Ruby | false |

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:21-31]()

### Binary Formats

Binary file formats encompass executable files, libraries, and system components:

| Extension | Format Type | Binary Flag |
|-----------|-------------|-------------|
| `so` | Shared Object Library | true |
| `dylib` | Dynamic Library (macOS) | true |
| `lib` | Library File | true |
| `obj` | Object File | true |
| `pe` | Portable Executable | true |
| `apk` | Android Package | true |

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:64-75]()

### Multimedia and Graphics

Graphics, audio, and video formats receive specialized classification:

| Extension | Media Type | Binary Flag |
|-----------|------------|-------------|
| `png` | Portable Network Graphics | true |
| `jpg`, `jpeg` | JPEG Image | true |
| `bmp` | Bitmap Image | true |
| `tiff` | Tagged Image File Format | true |

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:88-91]()

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:17-101]()

## Specialized Batch and Script Mini-Heuristics

In addition to broad extension mappings, DiE includes specialized mini-heuristics for batch scripts and JavaScript sources to inspect deeper structural characteristics or obfuscation markers.

### Batch Heuristic Analysis

The batch script analyzer (`__MiniBatchHeuristic_By_DosX.7.sg`) targets `.bat` and `.cmd` extensions to detect UTF-16LE obfuscation headers and non-textual payload embedding.

```mermaid
flowchart TD
    Start["detect()"] --> IsHeuristic{"Binary.isHeuristicScan()"}
    IsHeuristic -->|Yes| SuffixCheck{"Suffix is bat/cmd?"}
    SuffixCheck -->|Yes| Main["main()"]
    
    Main --> UTF16Check{"Binary.compare('FF FE')"}
    UTF16Check -->|True| SetUTF["options = 'UTF-16LE Obfuscation'"]
    UTF16Check -->|False| PlainCheck{"!Binary.isPlainText()"}
    
    PlainCheck -->|True| SetNonText["options += 'Non-Textual Content'"]
    
    SetUTF --> FinalResult["_setResult('~protection', 'Generic', '', options)"]
    SetNonText --> FinalResult
```

Sources: [db/Binary/__MiniBatchHeuristic_By_DosX.7.sg:8-43]()

### JavaScript Mini-Heuristics

The JavaScript heuristic analyzer (`__MiniJavaScriptHeuristic_By_DosX.7.sg`) inspects files with extensions such as `.js`, `.jse`, `.jsc`, `.jsx`, `.mjs`, `.cjs`, and `.sg`. It analyzes plain text structure, tokenizes strings, and determines if a file is minified, compiled, or contains bytecode.

```mermaid
flowchart TD
    JSStart["detect()"] --> JSSuffix{"Suffix in js/jse/jsc/jsx/mjs/cjs/sg?"}
    JSSuffix -->|Yes| JSPlainText{"Binary.isPlainText()"}
    
    JSPlainText -->|Yes| SizeCheck{"Binary.getSize() > 1024"}
    SizeCheck -->|Yes| Tokenize["Extract and Tokenize Strings"]
    Tokenize --> CheckMinified{"Test against minification regex patterns"}
    CheckMinified -->|Match| SetMinified["e = 'minified/compiled'"]
    
    JSPlainText -->|No| SetBytecode["e = 'bytecode'"]
    
    SetMinified --> SetResultJS["_setResult('~language', 'JavaScript', '', e)"]
    SetBytecode --> SetResultJS
```

Sources: [dbs_min/db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg:1-17]()

## MSDOS and Legacy Detection

Heuristics also extend to legacy formats where entry point (EP) patterns are matched against known compiler and packer stubs.

| Category | Tool/Compiler | Code Reference |
|----------|---------------|----------------|
| Compiler | Realia SPITBOL | [db/MSDOS/compiler_Realia_SPITBOL.4.sg:7]() |
| Extender | .RTLink VM Manager | [db/MSDOS/extender_RTLink_VM_Manager.0a.sg:7]() |
| SFX | RTPatch SFX | [db/MSDOS/SFX_RTPatch_SFX.1.sg:7]() |

These scripts use `MSDOS.compareEP()` to identify signatures at the start of the executable code.

Sources: [db/MSDOS/compiler_Realia_SPITBOL.4.sg:7](), [db/MSDOS/extender_RTLink_VM_Manager.0a.sg:7](), [db/MSDOS/SFX_RTPatch_SFX.1.sg:7]()

## Detection Logic Implementation

### Main Detection Function

The detection algorithm in `__MiniExtensionsHeuristic_By_DosX.7.sg` performs dual matching - both extension and binary content type must align for a positive detection.

```javascript
const currentFileExtension = Binary.getFileSuffix().toLowerCase();
const isBinaryFile = !Binary.isPlainText();
// ... lookup in extensionsDb ...
if (extGroup[j] === currentFileExtension && extensionsDb[i].bin === isBinaryFile) {
    if (_getNumberOfResults(extensionsDb[i]) < 1) {
        _setResult("~" + extensionsDb[i].type, extensionsDb[i].name, "", "by extension");
        return;
    }
}
```

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:15-16]()

### Binary Content Classification

The system distinguishes between binary and text files using `Binary.isPlainText()` to prevent misclassification:

- **Text files**: Source code, configuration files, markup languages (e.g., `bin: false`).
- **Binary files**: Executables, libraries, multimedia, archives (e.g., `bin: true`).

This dual-factor authentication prevents false positives where a `.c` file might be detected as C source code when it's actually binary data with a misleading extension.

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:16]()

## Integration with Detection Framework

### Result Processing

Extension-based heuristics integrate with DiE's result system through standardized result formatting:

```javascript
_setResult("~" + extensionsDb[i].type, extensionsDb[i].name, String(), "by extension");
```

The tilde prefix (`~`) indicates heuristic detection, distinguishing these results from signature-based detection. The empty version string and "by extension" source attribution provide traceability.

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:275]()

### Conflict Resolution

The system prevents duplicate detections by checking existing results before adding new ones:

```javascript
if (_getNumberOfResults(extensionsDb[i]) < 1) {
    _setResult("~" + extensionsDb[i].type, extensionsDb[i].name, String(), "by extension");
}
```

This ensures extension-based detection serves as a fallback rather than overriding more precise detection methods.

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:274-276]()

Sources: [db/Binary/__MiniExtensionsHeuristic_By_DosX.7.sg:1-101](), [db/Binary/__MiniBatchHeuristic_By_DosX.7.sg:1-43](), [dbs_min/db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg:1-27]()

---

# Page: .NET Obfuscation and Anti-Analysis Detection

# .NET Obfuscation and Anti-Analysis Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/PE/library_LCL.5.sg](db/PE/library_LCL.5.sg)
- [db/PE/protection_Denuvo.5.sg](db/PE/protection_Denuvo.5.sg)
- [db/PE/protector_VMProtect_NET.2.sg](db/PE/protector_VMProtect_NET.2.sg)
- [db_extra/PE/protector_Protection_Plus_SDK.2.sg](db_extra/PE/protector_Protection_Plus_SDK.2.sg)
- [dbs_min/db/Binary/archive_DXA.1.sg](dbs_min/db/Binary/archive_DXA.1.sg)
- [dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg](dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg)
- [dbs_min/db/PE/library_DHCPCSVC.4.sg](dbs_min/db/PE/library_DHCPCSVC.4.sg)
- [dbs_min/db/PE/library_ESENT.4.sg](dbs_min/db/PE/library_ESENT.4.sg)
- [dbs_min/db/PE/library_Fox_Pro.4.sg](dbs_min/db/PE/library_Fox_Pro.4.sg)
- [dbs_min/db/PE/library_GoldSrc.3.sg](dbs_min/db/PE/library_GoldSrc.3.sg)
- [dbs_min/db/PE/library_Nvidia_DLSS_NR.4.sg](dbs_min/db/PE/library_Nvidia_DLSS_NR.4.sg)
- [dbs_min/db/PE/library_Nvidia_DLSS_NTC.4.sg](dbs_min/db/PE/library_Nvidia_DLSS_NTC.4.sg)
- [dbs_min/db/PE/packer_Nuitka.2.sg](dbs_min/db/PE/packer_Nuitka.2.sg)
- [dbs_min/db/PE/protector_ASM_Guard.2.sg](dbs_min/db/PE/protector_ASM_Guard.2.sg)
- [dbs_min/db/PE/protector_BatchToApp.2.sg](dbs_min/db/PE/protector_BatchToApp.2.sg)
- [dbs_min/db/_metadata/PE.txt](dbs_min/db/_metadata/PE.txt)
- [dbs_min/db/info.ini](dbs_min/db/info.ini)
- [dbs_min/db/language](dbs_min/db/language)
- [dbs_min/db/python](dbs_min/db/python)
- [dbs_min/db_extra/info.ini](dbs_min/db_extra/info.ini)
- [dbs_min/timestamp.log](dbs_min/timestamp.log)
- [help/DOTNET.md](help/DOTNET.md)

</details>



This document covers Detect It Easy's (DiE) specialized heuristic analysis capabilities for detecting .NET obfuscation techniques, anti-analysis mechanisms, and protection systems. The system performs deep bytecode analysis and metadata inspection to identify various code transformation and anti-reverse engineering techniques commonly employed by .NET protectors and obfuscators.

## Architecture Overview

The .NET obfuscation detection system is primarily implemented within the Generic Heuristic Analysis module `[dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:1](). It targets managed .NET assemblies through structural analysis and bytecode pattern matching.

### Heuristic Execution Flow

The detection process is triggered within the `main()` function of the heuristic engine, which initializes a cache and branches into .NET-specific scanning functions if the file is identified as a CLI assembly `[dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:3]`.

```mermaid
graph TB
    subgraph "Heuristic Entry"
        MainFunc["main()"]
        InitCache["initializeCache()"]
        IsNetCheck["PE_Cached.isDotNet"]
    end
    
    subgraph "Core Detection Functions"
        ObfuscationScan["scanForObfuscations_NET()"]
        AntiAnalysisScan["scanForAntiAnalysis_NET()"]
    end
    
    subgraph "Detection Categories"
        EPMod["Entry Point Modifications"]
        StructAnom["Structural Anomalies"]
        BytecodePat["Bytecode Patterns"]
        AntiTamp["Anti-Tamper Systems"]
        MathObf["Mathematical Obfuscation"]
    end
    
    MainFunc --> InitCache
    InitCache --> IsNetCheck
    IsNetCheck -- "true" --> ObfuscationScan
    IsNetCheck -- "true" --> AntiAnalysisScan
    
    ObfuscationScan --> EPMod
    ObfuscationScan --> StructAnom
    ObfuscationScan --> BytecodePat
    ObfuscationScan --> MathObf
    AntiAnalysisScan --> AntiTamp
```
Sources: `[dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:1-25]()`

## .NET Analysis API

The engine utilizes a specialized `DOTNET` class (backed by `XCLIAssembly`) to interact with .NET metadata streams like `#Strings`, `#US` (User Strings), and `#Blob` `[help/DOTNET.md:1-5]()`.

### Key DOTNET Functions

| Function | Purpose |
|----------|---------|
| `getNetVersion()` | Retrieves CLI metadata version (e.g., `v4.0.30319`) `[help/DOTNET.md:21-21]()` |
| `isNetStringPresent(sString)` | Checks for ANSI strings in `#Strings` or `#US` streams `[help/DOTNET.md:29-29]()` |
| `isNetGlobalCctorPresent()` | Detects the existence of `<Module>::.cctor` `[help/DOTNET.md:47-47]()` |
| `isNetTypePresent(ns, name)` | Validates the existence of a specific .NET Type `[help/DOTNET.md:49-49]()` |
| `findSignatureInBlob_NET(sig)` | Searches for binary patterns within the `#Blob` stream `[help/DOTNET.md:39-39]()` |

Sources: `[help/DOTNET.md:21-51]()`

## Detection Mechanisms

### Structural and Metadata Analysis

The engine inspects the assembly for anomalies that suggest the presence of a protector or obfuscator. This includes checking for unusual section names, modified DOS stubs, or missing standard entry points `[dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:14-24]()`.

```mermaid
graph LR
    subgraph "PE Object API"
        Sections["PE.section[] array"]
        Resources["PE.resource[] array"]
        Imports["PE.getNumberOfImports()"]
    end
    
    subgraph "Heuristic Checks"
        StrangeSec["isStrangeSectionsPresent()"]
        NetCctor["isNetCctorPresent()"]
        BadCctor["isBadCctor()"]
    end
    
    Sections --> StrangeSec
    PE --> NetCctor
    NetCctor --> BadCctor
```
Sources: `[dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:15-24]()`

### Bytecode Pattern Analysis

The system performs pattern matching on .NET CIL (Common Intermediate Language) opcodes and metadata streams to identify specific obfuscation transformations:
* **Control Flow Obfuscation:** Detected by scanning for anomalous switch/branch patterns and complex basic block structures.
* **Mathematical / Int Confusion:** Identifying constant-folding and arithmetic obfuscation loops via `#Blob` and CIL instruction streams.
* **Anti-Tamper & Anti-ILDASM:** Detecting attributes like `SuppressIldasmAttribute` and structural checksum verifications.

Sources: `[dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:14-25]()`, `[help/DOTNET.md:39-54]()`

## Integration with Detection Rules

Beyond generic heuristics, DiE uses specific signature files (`.sg`) to identify well-known .NET protectors. These rules often combine metadata checks with the `DOTNET` API.

### Example: Obfuscator Attribute Detection
Obfuscators often leave traces in the form of custom attributes in metadata streams or strings:

| Attribute / Signature | Associated Tool / Protector |
|-----------------------|-----------------------------|
| `ConfusedByAttribute` | Confuser / ConfuserEx |
| `DotfuscatorAttribute` | PreEmptive Dotfuscator |
| `PoweredByAttribute` | RedGate SmartAssembly |
| `ObfuscatedByAgileDotNetAttribute` | Agile.NET |

Sources: `[help/DOTNET.md:62-73]()`, `[dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:14-25]()`

## Logging and Result Reporting

The detection system uses a unified logging mechanism to report findings. Results are categorized by `logType` and stored using result registration APIs `[dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:1-5]()`.

```mermaid
graph LR
    subgraph "Reporting Logic"
        SetLang["_setLang()"]
        SetRes["_setResult()"]
        IsVerbose["File.isVerbose()"]
    end
    
    subgraph "Output Types"
        Language["'language' result"]
        HeurLang["'~language' (Heuristic)"]
        Options["Result options/version"]
    end
    
    SetLang --> IsVerbose
    IsVerbose --> SetRes
    SetRes --> Language
    SetRes --> HeurLang
    SetRes --> Options
```
Sources: `[dbs_min/db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:1-5]()`

---

# Page: YARA and PEiD Rule Integration

# YARA and PEiD Rule Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE-FORMATTING.md](CODE-FORMATTING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [changelog.txt](changelog.txt)
- [die_version.txt](die_version.txt)
- [docs/1.png](docs/1.png)
- [docs/2.png](docs/2.png)
- [docs/3.png](docs/3.png)
- [docs/4.png](docs/4.png)
- [docs/5.png](docs/5.png)
- [docs/BUILD.md](docs/BUILD.md)
- [docs/RUN.md](docs/RUN.md)
- [yara_rules/DiE_BasicHeuristics_by_DosX.yar](yara_rules/DiE_BasicHeuristics_by_DosX.yar)
- [yara_rules/DiE_EnhancedHeuristics_by_DosX.yar](yara_rules/DiE_EnhancedHeuristics_by_DosX.yar)
- [yara_rules/DiE_InterestingThings_by_DosX.yar](yara_rules/DiE_InterestingThings_by_DosX.yar)
- [yara_rules/crypto_signature.yar](yara_rules/crypto_signature.yar)
- [yara_rules/malware_analisys.yar](yara_rules/malware_analisys.yar)
- [yara_rules/packer.yar](yara_rules/packer.yar)
- [yara_rules/packer_compiler_signatures.yar](yara_rules/packer_compiler_signatures.yar)
- [yara_rules/peid.yar](yara_rules/peid.yar)

</details>



## Purpose and Scope

Detect It Easy (DiE) combines native format parsers and a specialized DiE-JS analysis layer with external rule ecosystems. Specifically, DiE bundles a comprehensive collection of YARA rules (`yara_rules/`) covering structural anomalies, packers, cryptographic artifacts, and malware analysis patterns, alongside legacy PEiD userdb signatures (`peid_rules/`). This integration allows analysts to leverage industry-standard YARA pattern matching and traditional PEiD signatures directly within the DiE scanning pipeline.

Sources: `README.md:8-8` [changelog.txt:185-187](), `changelog.txt:27-27` [yara_rules/DiE_EnhancedHeuristics_by_DosX.yar:1-22]()

---

## Bundled YARA Rulesets Architecture

The YARA integration subsystem relies on several specialized `.yar` files located in the root repository under `yara_rules/`. These files are categorized by their detection focus, ranging from advanced heuristics to cryptographic signatures and packer fingerprints.

| Ruleset File | Primary Focus | Key Characteristics & Modules |
| :--- | :--- | :--- |
| `DiE_EnhancedHeuristics_by_DosX.yar` | PE Header & Section Anomalies | Uses `import "pe"` and `import "math"` to evaluate structural integrity (`Anomaly__ZeroSizedOptionalHeader`, `Anomaly__WritableCodeSection`, `Anomaly__SectionHighEntropy`) [yara_rules/DiE_EnhancedHeuristics_by_DosX.yar:1-150]() |
| `DiE_InterestingThings_by_DosX.yar` | Toolchains, Linkers, Packers | Detects Microsoft Linker Rich signatures, .NET Native compilers, Qt frameworks, and common packers (UPX, MPRESS, PEPack) [yara_rules/DiE_InterestingThings_by_DosX.yar:32-176]() |
| `crypto_signature.yar` | Cryptographic Constants & Algorithms | Identifies embedded crypto constants, hashing primitives, and key exchange structures |
| `malware_analisys.yar` | Threat Indicators & Behavior | Houses generic patterns and strings associated with malicious payloads and evasion techniques |
| `packer.yar` / `packer_compiler_signatures.yar` | Compression & Protection | Broad coverage of legacy and modern packers, protectors, and compilation toolchains |

Sources: `yara_rules/DiE_EnhancedHeuristics_by_DosX.yar:1-22`, `yara_rules/DiE_InterestingThings_by_DosX.yar:1-44` [yara_rules/packer.yar:1-1](), `yara_rules/crypto_signature.yar:1-1]()

---

## Legacy PEiD and UserDB Signature Integration

In addition to YARA rules, DiE integrates legacy PEiD userdb signatures [changelog.txt:27-27](). Historically maintained as text-based userdb signatures (`UserDB.TXT`), these have been converted into YARA-compatible syntax [yara_rules/peid.yar:1-6](). 

The converted PEiD signature base (`peid.yar`) targets entry-point (`at pe.entry_point`) byte sequences for classic packers, compilers, and protection suites [yara_rules/peid.yar:26-30]().

```mermaid
graph TD
    subcode["Natural Language & Legacy Space"]
    PEiD["Legacy PEiD UserDB.TXT"]
    YaraConv["peid2yara.py Converter"]
    YaraEngine["YARA Scanning Engine"]
    PEFile["PE Binary Target"]

    PEiD -->|"Translation script"| YaraConv
    YaraConv -->|"Generates rules"| CodeSpace["peid.yar"]
    CodeSpace -->|"Loaded by"| YaraEngine
    PEFile -->|"Scanned at entry point"| YaraEngine

    subgraph CodeSpace ["Code Entity Space"]
        CodeFile["yara_rules/peid.yar"]
        RuleDef["rule NsPacK_V33..."]
        Cond["condition: $a at pe.entry_point"]
        CodeFile --> RuleDef
        RuleDef --> Cond
    end

    classDef default font-family:monospace;
```
*Diagram 1: Bridging Legacy PEiD Signatures to YARA Code Entities (`yara_rules/peid.yar`)*

Sources: [changelog.txt:27-27](), `yara_rules/peid.yar:1-35`

---

## Execution Flow and Integration Pipeline

When a file is subjected to a scan involving YARA and PEiD modules, the execution engine dispatches the file buffer to the YARA library context alongside the native DiE-JS scripts.

```mermaid
graph TD
    Start["File Scan Initiated"] --> LoadRules["Load yara_rules/ and peid.yar"]
    LoadRules --> ParsePE["Evaluate PE Module Imports (pe, math)"]
    ParsePE --> EvalRules["Execute YARA Rule Conditions"]
    
    subgraph EngineSpace ["Code Execution Pipeline"]
        EvalRules --> CheckAnomaly["DiE_EnhancedHeuristics_by_DosX.yar"]
        EvalRules --> CheckTools["DiE_InterestingThings_by_DosX.yar"]
        EvalRules --> CheckPEiD["peid.yar ($a at pe.entry_point)"]
    end

    CheckAnomaly --> Collect["Collect Matches & Metadata"]
    CheckTools --> Collect
    CheckPEiD --> Collect
    Collect --> Result["Register Results in DiE GUI / CLI"]

    classDef default font-family:monospace;
```
*Diagram 2: YARA and PEiD Rule Execution Pipeline (`yara_rules/DiE_EnhancedHeuristics_by_DosX.yar`, `yara_rules/peid.yar`)*

Sources: `yara_rules/DiE_EnhancedHeuristics_by_DosX.yar:18-35`, `yara_rules/DiE_InterestingThings_by_DosX.yar:14-30`, `yara_rules/peid.yar:26-30`

---

## Rule Authoring Guidelines and Performance Requirements

Integrating custom YARA rules or PEiD signatures into `yara_rules/` requires adherence to strict performance and structural standards to prevent scanning latency:

1. **Cheap Preconditions**: Rules must evaluate inexpensive format gates (e.g., `IsPE`, `IsNative`, `pe.machine`) before executing complex string or byte patterns [yara_rules/DiE_EnhancedHeuristics_by_DosX.yar:18-32]().
2. **Module Imports**: Explicitly import necessary YARA modules (`import "pe"`, `import "math"`) [yara_rules/DiE_EnhancedHeuristics_by_DosX.yar:11-12]().
3. **Entry Point Restrictions**: PEiD-derived rules should restrict matching to entry points or specific bounded ranges (`$a at pe.entry_point`) rather than unbounded whole-file scans [yara_rules/peid.yar:28-28]().

Sources: `yara_rules/DiE_EnhancedHeuristics_by_DosX.yar:11-32`, `yara_rules/peid.yar:26-30`

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE-FORMATTING.md](CODE-FORMATTING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [changelog.txt](changelog.txt)
- [die_version.txt](die_version.txt)
- [docs/1.png](docs/1.png)
- [docs/2.png](docs/2.png)
- [docs/3.png](docs/3.png)
- [docs/4.png](docs/4.png)
- [docs/5.png](docs/5.png)
- [docs/BUILD.md](docs/BUILD.md)
- [docs/RUN.md](docs/RUN.md)

</details>



This document provides a high-level overview of advanced features, customization options, and tooling in Detect-It-Easy (DiE). It covers sophisticated analysis methods, performance optimization, custom rule development, scripting APIs, and database build tooling.

For foundational detection concepts, see [Detection Engine](#2.1). For specific file format analysis, see [File Format Analysis](#3). For basic heuristic techniques, see [Heuristic Analysis](#5).

## Advanced Analysis Capabilities

DiE provides several sophisticated analysis methods that go beyond basic signature matching, including overlay analysis, entropy calculation, import hash computation, and deep metadata extraction [README.md:22-25]().

### Multi-Layer File Analysis

DiE's analysis engine operates on multiple abstraction layers, from raw binary data to high-level semantic analysis:

Title: "Analysis Layers and Detection Methods"
```mermaid
graph TB
    subgraph "Analysis_Layers"
        RawBinary["Raw Binary Layer<br/>Binary class"]
        FormatSpecific["Format-Specific Layer<br/>PE, ELF, MACH classes"]  
        Heuristic["Heuristic Analysis Layer<br/>Entropy, patterns, behavior"]
        Semantic["Semantic Analysis Layer<br/>Compiler detection, packer ID"]
    end
    
    subgraph "Detection_Methods"
        SignatureMatch["compare()"]
        PatternSearch["findSignature()"]
        EntropyCalc["calculateEntropy()"]
        HashAnalysis["getImportHash32()"]
        MetadataExtract["getVersionStringInfo()"]
    end
    
    subgraph "Advanced_Features"
        OverlayAnalysis["compareOverlay()"]
        ResourceAnalysis["isResourcesPresent()"]
        RichSignature["isRichSignaturePresent()"]
        NETAnalysis["isNETStringPresent()"]
        TimingProfile["startTiming()"]
    end
    
    RawBinary --> SignatureMatch
    RawBinary --> PatternSearch
    FormatSpecific --> HashAnalysis
    FormatSpecific --> MetadataExtract
    Heuristic --> EntropyCalc
    Semantic --> OverlayAnalysis
    Semantic --> ResourceAnalysis
    Semantic --> RichSignature
    FormatSpecific --> NETAnalysis
    RawBinary --> TimingProfile
```
Sources: [db/Binary/audio.1.sg:15-25](), [db/Binary/formats.1.sg:59-65](), [db/PDF/_PDF.0.sg:7-21]()

### 6.1 Overlay and Resource Analysis

Analysis of data appended to executables (overlays) and internal resource structures is critical for identifying installers and SFX archives. DiE provides specific functions to handle these regions without scanning the entire file. For details, see [Overlay and Resource Analysis](#6.1).

Sources: [db/Binary/audio.1.sg:15-22](), [db/Binary/formats.1.sg:62-65]()

## Extensibility Framework

DiE's plugin architecture allows for custom format analyzers and detection rules through a structured framework of base classes and specialized implementations [README.md:28-33]().

### Detection Rule Architecture

Title: "Script Execution Flow and API Interaction"
```mermaid
graph LR
    subgraph "Script_Components"
        MetaFunction["meta() function"]
        DetectFunction["detect() function"] 
        HelperFunctions["includeScript() helpers"]
        GlobalVars["bDetected, sName, sVersion"]
    end
    
    subgraph "API_Objects"
        BinaryAPI["Binary object"]
        PEAPI["PE object"]
        PDFAPI["PDF object"]
        XAPI["X (FileProxy) object"]
    end
    
    subgraph "Detection_Logic"
        SignatureCheck["compare() / c()"]
        PatternMatch["fSig() / fStr()"]
        MetadataCheck["getFileFormatVersion()"]
        ResultHandling["result() function"]
    end
    
    MetaFunction --> DetectFunction
    DetectFunction --> HelperFunctions
    HelperFunctions --> BinaryAPI
    HelperFunctions --> PEAPI
    DetectFunction --> PDFAPI
    DetectFunction --> XAPI
    BinaryAPI --> SignatureCheck
    PDFAPI --> MetadataCheck
    XAPI --> PatternMatch
    DetectFunction --> ResultHandling
```
Sources: [db/_init:8-14](), [db/_init:38-57](), [db/_init:75-107](), [db/Binary/audio.1.sg:9-13]()

### 6.2 Creating Custom Detection Rules

Users can extend the database by creating `.sg` files in the `db_custom` directory. This allows for organization-specific signatures or experimental rules without modifying the core database. Rules must adhere to strict performance requirements, utilizing cheap structural gates and antipatterns before executing expensive signature scans [CONTRIBUTING.md:26-36](), [CODE-FORMATTING.md:1-6](). For details, see [Creating Custom Detection Rules](#6.2).

Sources: [autotools/dbcompiler/task.js:7-8](), [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg:9-68](), [CONTRIBUTING.md:26-36]()

## 6.3 Scripting API Reference

The DiE scripting environment is powered by a custom JavaScript framework (`DiE-JS`). It provides high-level objects like `PE`, `Binary`, and `X` to perform complex binary operations [README.md:22-25]().

### Core Framework Objects
| Object | Role | Reference |
| :--- | :--- | :--- |
| `Binary` | Generic binary analysis and comparisons | [db/Binary/graphics.1.sg:7-25]() |
| `X` | Advanced file proxy for tracker/audio parsing | [db/Binary/audio.1.sg:17-23]() |
| `PE` | Specialized Windows Executable analysis | [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg:57-65]() |
| `PDF` | Specialized PDF document analysis | [db/PDF/_PDF.0.sg:7-17]() |

For a complete list of methods and constants, see [Scripting API Reference](#6.3).

Sources: [db/_init:8-14](), [db/Binary/audio.1.sg:9-13]()

## Performance and Maintenance

### 6.4 Database Build, Minification and Release Tooling

To improve load times and runtime efficiency, DiE supports a minified database format. The `dbcompiler` tool and associated build tasks process raw scripts into an optimized structure, handling dependencies defined via `includeScript` [autotools/dbcompiler/task.js:126-173](), [db/read:1-6](). For details, see [Database Build, Minification and Release Tooling](#6.4).

Sources: [autotools/dbcompiler/task.js:126-173](), [db/read:1-6]()

### Global Result Management
The `result()` function in `db/_init` manages how detections are reported, including thresholds for duplicate results to prevent UI clutter from multiple generic signatures [db/_init:18-26](), [db/_init:75-87]().

| Setting | Threshold |
| :--- | :--- |
| `linker` | [db/_init:18-26]() |
| `compiler` | [db/_init:18-26]() |
| `packer` | [db/_init:18-26]() |
| `protector` | [db/_init:18-26]() |

Sources: [db/_init:18-26](), [db/_init:75-87]()

---

# Page: Overlay and Resource Analysis

# Overlay and Resource Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/APK/protector_TPRT.2.sg](db/APK/protector_TPRT.2.sg)
- [db/Binary/archive_PEA.1.sg](db/Binary/archive_PEA.1.sg)
- [db/Binary/data_overlays.6.sg](db/Binary/data_overlays.6.sg)
- [db/Binary/debug_data_debugData.1.sg](db/Binary/debug_data_debugData.1.sg)
- [db/Binary/format_bin.KeePass.1.sg](db/Binary/format_bin.KeePass.1.sg)
- [db/Binary/sfx_Makeself.1.sg](db/Binary/sfx_Makeself.1.sg)
- [db/Binary/win_resources.1.sg](db/Binary/win_resources.1.sg)
- [db/DEX/protector_TPRT.2.sg](db/DEX/protector_TPRT.2.sg)
- [db/PE/_debug_data.5.sg](db/PE/_debug_data.5.sg)
- [db/PE/library_MacroMix.4.sg](db/PE/library_MacroMix.4.sg)
- [db/PE/packer_ASPack.2.sg](db/PE/packer_ASPack.2.sg)
- [db/PE/packer_RLPack.2.sg](db/PE/packer_RLPack.2.sg)
- [db/PE/packer_WWPack32.2.sg](db/PE/packer_WWPack32.2.sg)
- [db/PE/packer_Windows_PE_Packer_by_Chenzs108.2.sg](db/PE/packer_Windows_PE_Packer_by_Chenzs108.2.sg)
- [db/PE/packer_troglodyte9.2.sg](db/PE/packer_troglodyte9.2.sg)
- [db/PE/protector_ACProtect.2.sg](db/PE/protector_ACProtect.2.sg)
- [db/PE/protector_Alcatraz.2.sg](db/PE/protector_Alcatraz.2.sg)
- [db/PE/protector_PE-Shield.2.sg](db/PE/protector_PE-Shield.2.sg)
- [db/PE/sfx_Paquet.1.sg](db/PE/sfx_Paquet.1.sg)
- [db/PE/tool_DeDe.6.sg](db/PE/tool_DeDe.6.sg)
- [db_extra/PE/installer_instyler.1.sg](db_extra/PE/installer_instyler.1.sg)

</details>



This document covers DiE's capabilities for analyzing PE file overlays, embedded resources, and debug data. Overlays are data appended to PE files after the last section, commonly used by installers, packers, and self-extracting archives to store additional data. Resources are structured data embedded within PE files using the standard Windows resource format. Debug data provides symbol and compiler metadata.

For information about general PE file structure analysis, see [PE File Analysis](#3.1). For detection of specific packer and installer signatures, see [Packer and Protector Detection](#4.2).

## PE Overlay Analysis

PE overlays contain data that exists beyond the standard PE file structure, typically used by installers and packers to store compressed archives, configuration data, or additional executable components. DiE provides comprehensive APIs for detecting and analyzing overlay content.

### Overlay Detection Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
        FileInput["Binary object / PE object"]
        OverlayCheck["Binary.isOverlay() / PE.isOverlayPresent()"]
        OffsetGet["PE.getOverlayOffset()"]
        SizeGet["PE.getOverlaySize()"]
        CompareOverlay["Binary.compare() / PE.compareOverlay()"]
        DataOverlaysScript["db/Binary/data_overlays.6.sg"]
        InstylerScript["db_extra/PE/installer_instyler.1.sg"]
        
        FileInput --> OverlayCheck
        OverlayCheck -->|true| OffsetGet
        OverlayCheck -->|true| SizeGet
        OffsetGet --> CompareOverlay
        DataOverlaysScript --> CompareOverlay
        InstylerScript --> CompareOverlay
    end
```
**Sources:** [db/Binary/data_overlays.6.sg:7-8](), [db_extra/PE/installer_instyler.1.sg:7-8]()

### Overlay Detection APIs

The PE analysis framework provides several key methods for overlay analysis:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `PE.isOverlayPresent()` | Check if file has overlay data | boolean |
| `PE.getOverlayOffset()` | Get file offset where overlay begins | number |
| `PE.getOverlaySize()` | Get size of overlay data in bytes | number |
| `PE.compareOverlay(pattern)` | Match pattern at overlay start | boolean |
| `Binary.isOverlay()` | Check if current binary context is an overlay | boolean |

**Sources:** [db/Binary/data_overlays.6.sg:7](), [db/Binary/data_overlays.6.sg:158]()

### Generic Data Overlay Detection
DiE includes a specialized `data_overlays.6.sg` rule that identifies a vast array of installer and archive data residing in the overlay by checking for magic signatures at the start of the overlay data using `Binary.compare()` [db/Binary/data_overlays.6.sg:6-7].

| Target | Signature | Source |
|--------|-----------|--------|
| 7-zip Installer | `';!@Install@!UTF-8!'` | [db/Binary/data_overlays.6.sg:11-13]() |
| Inno Setup | `'zlb'1A` or `'idska32'1A` | [db/Binary/data_overlays.6.sg:58-60]() |
| Setup Factory | `e0e0e1e1e2e2e3e3e4e4e5e5e6e6e7e7` | [db/Binary/data_overlays.6.sg:102-105]() |
| WinRAR | `'***messages***'` | [db/Binary/data_overlays.6.sg:130-132]() |
| Adobe Flash | `'FWS'` or `'CWS'` | [db/Binary/data_overlays.6.sg:153-155]() |

**Sources:** [db/Binary/data_overlays.6.sg:1-163]()

## PE Resource Analysis

PE resources provide structured access to embedded data like icons, strings, dialogs, and custom data types. DiE analyzes resources to detect development tools, installers, and embedded components.

### Resource Enumeration and Logic

```mermaid
graph TB
    subgraph "Resource Enumeration"
        ResourceArray["PE.resource[] array"]
        ResourceLoop["for (var i = 0; i < PE.resource.length; i++)"]
        
        ResourceArray --> ResourceLoop
    end
    
    subgraph "Resource Properties"
        ResourceType["PE.resource[i].Type"]
        ResourceOffset["PE.resource[i].Offset"] 
        ResourceSize["PE.resource[i].Size"]
        ResourceName["PE.resource[name]"]
        
        ResourceLoop --> ResourceType
        ResourceLoop --> ResourceOffset
        ResourceLoop --> ResourceSize
        ResourceLoop --> ResourceName
    end
```
**Sources:** [db/PE/Cab.6.sg:7-11]()

### Resource Detection Patterns

Resources are commonly used to embed installer data and compressed archives. DiE can identify specific resource types or look for known named resources:

| Method | Usage | Detection Example |
|---------------|--------------|------------------|
| `PE.resource[name]` | Check for existence of specific named resource | `PE.resource["STARTDLG"]` for WinRAR |
| `Binary.isResource()` | Contextual check for resource analysis | Identifying resource contexts |

**Sources:** [db/Binary/win_resources.1.sg:1-29]()

## Debug Data Analysis

DiE analyzes debug data records both via PE directory structures (`_debug_data.5.sg`) and raw binary footers (`debug_data_debugData.1.sg`).

```mermaid
graph TB
    subgraph "Debug Data Script Execution"
        DebugDataScript["db/PE/_debug_data.5.sg"]
        NumRecords["PE.getNumberOfDebugDataRecords()"]
        GetType["PE.getDebugDataType(i)"]
        UnknownHandler["detectUnknownDebugData(nDataOffset)"]
        ReadWord["PE.readWord(nDataOffset)"]
        SetResult["_setResult()"]

        DebugDataScript --> NumRecords
        NumRecords -->| > 0 | GetType
        GetType -->| "UNKNOWN" | UnknownHandler
        UnknownHandler --> ReadWord
        ReadWord --> SetResult
    end
```
**Sources:** [db/PE/_debug_data.5.sg:10-86]()

| Format | Identification Logic | Source |
|--------|----------------------|--------|
| **Borland** | Magic `0x52FB` at start of binary | [db/Binary/debug_data_debugData.1.sg:14-15]() |
| **Watcom** | Magic `0x8386` at `size - 14` | [db/Binary/debug_data_debugData.1.sg:34-35]() |
| **CodeView** | Magic `0x424E` (NB) at `size - 8` | [db/Binary/debug_data_debugData.1.sg:42-43]() |
| **DWARF** | Magic `0x534954` at `size - 16` | [db/Binary/debug_data_debugData.1.sg:52-53]() |
| **PDB Link** | `Binary.isDebugData()` + `'RSDS'` | [db/Binary/debug_data_debugData.1.sg:67-68]() |

**Sources:** [db/Binary/debug_data_debugData.1.sg:1-76](), [db/PE/_debug_data.5.sg:1-65]()

## Multi-Stage Detection Logic

Detection rules often combine Entry Point (EP) signatures with overlay/resource checks to confirm a tool's presence.

1.  **Entry Point Check**: Using `PE.compareEP()` to identify the compiler or stub (e.g., Borland Delphi for Instyler).
2.  **Overlay Verification**: Using `PE.compareOverlay()` or `PE.compare()` to find specific installer headers.
3.  **Import Hashing**: Using `PE.isImportPositionHashPresent()` combined with section name checks (e.g., `PESHiELD`) to detect protectors even if the EP is modified.

**Sources:** [db_extra/PE/installer_instyler.1.sg:7-8](), [db/PE/protector_PE-Shield.2.sg:28-35]()

---

# Page: Creating Custom Detection Rules

# Creating Custom Detection Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/format-js.yml](.github/workflows/format-js.yml)
- [.prettierrc](.prettierrc)
- [CODE-FORMATTING.md](CODE-FORMATTING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [changelog.txt](changelog.txt)
- [dbs_min/db/NE/library_LoadVMD.4.sg](dbs_min/db/NE/library_LoadVMD.4.sg)
- [dbs_min/db/PDF/_PDF.0.sg](dbs_min/db/PDF/_PDF.0.sg)
- [dbs_min/db/PE/_Microsoft.6.sg](dbs_min/db/PE/_Microsoft.6.sg)
- [dbs_min/db/PE/game_engine_RenderWare.3.sg](dbs_min/db/PE/game_engine_RenderWare.3.sg)
- [dbs_min/db/PE/game_engine_Unity.3.sg](dbs_min/db/PE/game_engine_Unity.3.sg)
- [dbs_min/db/PE/library_DVM.4.sg](dbs_min/db/PE/library_DVM.4.sg)
- [dbs_min/db/PE/packer_MPRESS.2.sg](dbs_min/db/PE/packer_MPRESS.2.sg)
- [dbs_min/db/PE/packer_NTPacker.2.sg](dbs_min/db/PE/packer_NTPacker.2.sg)
- [dbs_min/db/PE/protector_Thinstall.2.sg](dbs_min/db/PE/protector_Thinstall.2.sg)
- [dbs_min/db_custom/_ai_provenance](dbs_min/db_custom/_ai_provenance)
- [dbs_min/db_extra/PE/protector_Protection_Plus_SDK.2.sg](dbs_min/db_extra/PE/protector_Protection_Plus_SDK.2.sg)
- [dbs_min/db_extra/PE/protector_Rockey4nd_Enveloper.2.sg](dbs_min/db_extra/PE/protector_Rockey4nd_Enveloper.2.sg)
- [die_version.txt](die_version.txt)
- [docs/1.png](docs/1.png)
- [docs/2.png](docs/2.png)
- [docs/3.png](docs/3.png)
- [docs/4.png](docs/4.png)
- [docs/5.png](docs/5.png)
- [docs/BUILD.md](docs/BUILD.md)
- [docs/RUN.md](docs/RUN.md)

</details>



This leaf page details the creation and management of custom detection rules for Detect It Easy (DiE). It covers writing custom `.sg` files (implemented in DiE-JS), organizing rules within the `db_custom` directory, handling AI provenance records, adhering to strict coding standards and performance requirements, and utilizing PEiD-format signatures.

---

## 1. Detection Rule Structure and Lifecycle

Detection rules in Detect It Easy are written as JavaScript-like script files with the `.sg` extension. Each rule follows a strict execution lifecycle consisting of metadata declaration via `meta()`, binary inspection and pattern matching inside `detect()`, and status reporting via `result()` [CODE-FORMATTING.md:52-68]().

```mermaid
graph TB
    subgraph "Execution Lifecycle"
        meta_init["meta() Initialization"] --> detect_exec["detect() Logic Execution"]
        detect_exec --> result_proc["result() Output Processing"]
    end
    
    subgraph "Global Scope Variables"
        meta_init --> vars["bDetected, sName, sVersion, sOptions, sLang"]
    end
    
    subgraph "Core Framework Bindings"
        detect_exec --> binary_cls["Binary Class API"]
        detect_exec --> pe_cls["PE Class API"]
        detect_exec --> match_helpers["findSignature() / compareEP()"]
    end
```
*Figure 1: Detection rule lifecycle and execution architecture linking metadata initialization to core framework APIs.*

Sources: [CONTRIBUTING.md:41-47](), [CODE-FORMATTING.md:52-68]()

Every standalone rule follows a standardized file layout containing author comments, optional metadata, helper includes, and the mandatory `detect()` block [CODE-FORMATTING.md:73-88]().

Sources: [CODE-FORMATTING.md:73-88]()

---

## 2. The `db_custom` Directory and AI Provenance Rules

DiE divides its signature databases into core (`db`), extended (`db_extra`), and user-defined custom (`db_custom`) directories [.github/workflows/format-js.yml:35](). 

### Directory Layout & Provenance Tracking
* **`db_custom/`**: Designated for user-created or locally tested `.sg` files. During compilation and minification via `dbcompiler`, rules inside `db_custom` are processed alongside core databases [autotools/dbcompiler/task.js:7]().
* **AI Provenance (`_ai_provenance`)**: When rules are generated, assisted, or translated using AI tooling, provenance metadata and generation parameters are logged inside designated tracking files such as `_ai_provenance` within the custom database tree [dbs_min/db_custom/_ai_provenance]().

```mermaid
graph LR
    root["Repository Root"] --> db_core["db/ (Core Signatures)"]
    root --> db_extra["db_extra/ (Extended Signatures)"]
    root --> db_custom["db_custom/ (Custom Signatures)"]
    
    db_custom --> custom_sg["Custom .sg Rules"]
    db_custom --> ai_prov["_ai_provenance Metadata"]
    
    db_core --> compiler_task["autotools/dbcompiler/task.js"]
    db_extra --> compiler_task
    db_custom --> compiler_task
```
*Figure 2: Database directory layout routing custom rules and provenance tracking into the compilation engine.*

Sources: [autotools/dbcompiler/task.js:7](), [dbs_min/db_custom/_ai_provenance](), [.github/workflows/format-js.yml:35]()

Sources: [autotools/dbcompiler/task.js:7](), [dbs_min/db_custom/_ai_provenance](), [.github/workflows/format-js.yml:35]()

---

## 3. Contribution Guidelines, Formatting, and Performance Requirements

To maintain codebase health, custom rules must comply with strict formatting and runtime performance rules enforced by CI workflows and code reviews [.github/workflows/format-js.yml:1-70]().

### Formatting Rules & VS Code Setup
All detection rules must be formatted using Microsoft Visual Studio Code's built-in **TypeScript and JavaScript Language Features** formatter (`vscode.typescript-language-features`) [CODE-FORMATTING.md:1-5](). 
* Use **4 spaces** for indentation (no hard tabs) [CONTRIBUTING.md:21]().
* Trailing whitespace is automatically stripped by GitHub Actions workflow `.github/workflows/format-js.yml` [,.github/workflows/format-js.yml:58]().

```mermaid
graph TB
    author_file["Author writes .sg Rule"] --> vscode_fmt["VS Code: TypeScript and JavaScript Formatter"]
    vscode_fmt --> indent["4 Spaces, No Tabs, Semicolons Inserted"]
    indent --> git_workflow["GitHub Actions: format-js.yml"]
    git_workflow --> validate["Whitespace Check & Auto-Commit Styling"]
```
*Figure 3: Data flow for code formatting enforcement via VS Code and automated GitHub Actions workflows.*

Sources: [CODE-FORMATTING.md:1-40](), [.github/workflows/format-js.yml:33-70]()

### Performance Design
Detection rules are evaluated across thousands of files and must reject non-matching files as cheaply as possible. Because JavaScript conditions evaluate from left to right, order is a critical performance consideration [CONTRIBUTING.md:26-28]().

1. **Cheap Preconditions First**: Place structural checks (file size, section count, architecture flags, entry point bounds) before executing expensive scans [CONTRIBUTING.md:30]().
2. **Antipatterns & Exclusions**: Guard positive matches with appropriate negative checks or antipattern exclusions [CONTRIBUTING.md:31]().
3. **Restricted Search Ranges**: Never execute whole-file scans via `findSignature()` as an initial check. Restrict searches to targeted sections or header boundaries [CONTRIBUTING.md:32-33]().

```javascript
// ✅ Good: Cheap structural gates before bounded signature search
function detect() {
    if (PE.compareEP("60909090E8........") &&
        PE.getNumberOfSections() === 3 &&
        PE.getEntryPointSection() === PE.nLastSection &&
        PE.isSignaturePresent(PE.getEntryPointOffset(), 0x200, "'Example marker'")) {
        bDetected = true;
    }

    return result();
}
```
*(Source: [CONTRIBUTING.md:54-65]())*

Sources: [CONTRIBUTING.md:26-68](), [CODE-FORMATTING.md:1-40]()

---

## 4. Framework Classes and Pattern Matching APIs

Custom rules interact with the parsed binary using specialized class APIs exposed by the DiE core framework.

### Core Analysis Classes & Methods

| Class | Role / Target Format | Key Inspection Methods |
|-------|----------------------|------------------------|
| `Binary` | Generic file inspection | `compare()`, `findSignature()`, `getSize()` [CONTRIBUTING.md:42] |
| `PE` | Windows Portable Executable | `compareEP()`, `isSectionNamePresent()`, `isNet()` [_Microsoft.6.sg:4] |
| `COM` | Legacy DOS COM executables | `compare()`, `readByte()` |

```mermaid
graph TB
    subgraph "Script Execution Context"
        detect_fn["detect() Function"]
    end
    
    subgraph "Inheritance Hierarchy"
        bin_base["Binary Class"] --> pe_sub["PE Class"]
        bin_base --> elf_sub["ELF Class"]
        bin_base --> mach_sub["MACH Class"]
    end
    
    detect_fn --> bin_base
    pe_sub --> pe_methods["compareEP(), isNet(), isSectionNamePresent()"]
    bin_base --> bin_methods["compare(), findSignature(), readByte()"]
```
*Figure 4: Object-oriented hierarchy bridging script detection calls to core parser classes.*

Sources: [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg:57](), [dbs_min/db/PE/_Microsoft.6.sg:4]()

Sources: [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg:57](), [dbs_min/db/PE/_Microsoft.6.sg:4]()

---

## 5. PEiD-Format Rules and Legacy Signatures

In addition to DiE-JS `.sg` scripts, Detect It Easy supports scanning methods utilizing legacy PEiD-format rule structures and user database (`userdb.txt`) signatures [changelog.txt:27].

* **Signature Syntax**: PEiD signatures map a software name, subsection requirements, and hex signature sequences with wildcard nibbles (`?`).
* **Integration**: Legacy definitions are parsed by the engine's signature subsystem, allowing integration of community signature packs alongside native DiE-JS rules without manual porting.

Sources: [changelog.txt:27]()

---

# Page: Scripting API Reference

# Scripting API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Binary/_init](db/Binary/_init)
- [db/NPM/_NPM.0.sg](db/NPM/_NPM.0.sg)
- [db/NPM/_init](db/NPM/_init)
- [help/APK.md](help/APK.md)
- [help/Archive.md](help/Archive.md)
- [help/Binary.js](help/Binary.js)
- [help/Binary.md](help/Binary.md)
- [help/COM.md](help/COM.md)
- [help/ELF.js](help/ELF.js)
- [help/ELF.md](help/ELF.md)
- [help/Global.js](help/Global.js)
- [help/Global.md](help/Global.md)
- [help/JAR.md](help/JAR.md)
- [help/LE.md](help/LE.md)
- [help/MACH.js](help/MACH.js)
- [help/MACH.md](help/MACH.md)
- [help/MSDOS.js](help/MSDOS.js)
- [help/MSDOS.md](help/MSDOS.md)
- [help/NE.md](help/NE.md)
- [help/PE.js](help/PE.js)
- [help/PE.md](help/PE.md)
- [help/Signatures.md](help/Signatures.md)
- [help/Util.md](help/Util.md)

</details>



This document provides a complete reference for the Detect It Easy (DiE) scripting API, covering all classes, objects, and methods available for creating file detection rules [help/Global.md:1-4](). The scripting system utilizes JavaScript-like syntax to inspect binary files and identify compilers, packers, libraries, and other software components [help/Binary.md:1-3]().

For information regarding custom detection rule authoring, see [Creating Custom Detection Rules](#6.2). For overlay and resource analysis routines, see [Overlay and Resource Analysis](#6.1).

## API Architecture and Class Hierarchy

The DiE scripting API relies on a hierarchical inheritance system where specialized format analyzers extend base classes, supplying both generic data-reading methods and format-specific inspection routines [help/PE.md:5-9](), [help/ELF.md:5-6]().

### Core Class Inheritance Structure

```mermaid
graph TD
    Binary["Binary"]
    MSDOS["MSDOS"]
    PE["PE"]
    ELF["ELF"] 
    MACH["MACH"]
    Archive["Archive"]
    COM["COM"]
    DOTNET["DOTNET"]
    NE["NE"]
    
    Binary --> MSDOS
    Binary --> ELF
    Binary --> MACH
    Binary --> Archive
    Binary --> COM
    Binary --> DOTNET
    
    MSDOS --> PE
    MSDOS --> NE
    
    Binary -.->|"InheritsAllMethods"| PE
    Binary -.->|"InheritsAllMethods"| ELF
    Binary -.->|"InheritsAllMethods"| MACH
    Binary -.->|"InheritsAllMethods"| DOTNET
```

Sources: [help/PE.md:5-9](), [help/ELF.md:5-6](), [help/MACH.md:1-3](), [help/Binary.md:1-3](), [help/DOTNET.md:7-9](), [help/NE.md:1-5]()

### Script Execution Context

```mermaid
graph LR
    subgraph "ScriptEnvironment"
        Script["DetectionScript"]
        GlobalVars["sName_sVersion_sOptions_bDetected"]
        GlobalFuncs["includeScript_log_result"]
    end
    
    subgraph "CodeEntities" 
        FileObj["Binary_PE_ELF_MACH"]
        UtilObj["Util_shlu64_div64"]
    end
    
    subgraph "DetectionEngine"
        Engine["XBinary"]
        Results["_setResult"]
    end
    
    Script --> GlobalVars
    Script --> GlobalFuncs
    Script --> FileObj
    Script --> UtilObj
    FileObj --> Engine
    GlobalVars --> Results
    Engine --> Results
```

Sources: [help/Global.md:1-185](), [db/Binary/_init:1-7](), [help/Util.md:1-131]()

## Core Binary Analysis Class

The `Binary` class provides low-level file analysis routines [help/Binary.md:1-3]() and acts as the foundational base class for all file format analyzers [help/Binary.js:1-5]().

### Essential Data Reading Methods

| Method | Description | Return Type | Sources |
|--------|-------------|-------------|---------|
| `readByte(nOffset)` | Read unsigned 8-bit value | `quint8` | [help/Binary.md:146-146](), [help/Binary.js:142-146]() |
| `readWord(nOffset)` | Read unsigned 16-bit value | `quint16` | [help/Binary.md:151-151](), [help/Binary.js:160-164]() |
| `readDword(nOffset)` | Read unsigned 32-bit value | `quint32` | [help/Binary.md:156-156](), [help/Binary.js:148-152]() |
| `readQword(nOffset)` | Read unsigned 64-bit value | `quint64` | [help/Binary.md:161-161](), [help/Binary.js:154-158]() |
| `read_uint32(nOffset, bBigEndian)` | Read 32-bit integer with endianness control | `quint32` | [help/Binary.md:180-180]() |
| `read_float(nOffset, bBigEndian)` | Read 32-bit float value | `float` | [help/Binary.md:189-189]() |
| `getString(nOffset, nMaxSize)` | Read null-terminated or bounded string | `QString` | [help/Binary.js:124-132]() |

Sources: [help/Binary.md:146-191](), [help/Binary.js:124-183]()

### Pattern Matching and Search

| Method | Description | Return Type | Sources |
|--------|-------------|-------------|---------|
| `compare(sSignature, nOffset)` | Compare bytes with a hex pattern string | `bool` | [help/Binary.md:27-28](), [help/Binary.js:21-44]() |
| `compareEP(sSignature, nOffset)` | Compare bytes at the entry point | `bool` | [help/Binary.md:91-92]() |
| `findSignature(nOffset, nSize, sSignature)` | Search for hex pattern in range | `qint64` | [help/Binary.md:111-112](), [help/Binary.js:78-84]() |
| `findString(nOffset, nSize, sString)` | Search for string in range | `qint64` | [help/Binary.md:116-117](), [help/Binary.js:70-76]() |
| `isSignaturePresent(nOffset, nSize, sSignature)` | Check if pattern exists in a region | `bool` | [help/Binary.md:136-137](), [help/Binary.js:134-140]() |

Sources: [help/Binary.md:27-140](), [help/Binary.js:21-84]()

## File Format-Specific Classes

### PE (Portable Executable) Class

The `PE` class handles Windows PE files (EXE, DLL, SYS) by inheriting from both `Binary` and `MSDOS` classes [help/PE.md:1-9]().

#### Section Analysis Methods

```javascript
// Section enumeration and property retrieval
PE.getNumberOfSections();
PE.getSectionName(nNumber);
PE.getSectionVirtualSize(nNumber);
PE.getSectionFileOffset(nNumber);
PE.isSectionNamePresent(sSectionName);
```

Sources: [help/PE.md:86-104](), [help/PE.js:324-345]()

#### Import Table Operations

```javascript
PE.getNumberOfImports();
PE.getImportLibraryName(nNumber);
PE.getNumberOfImportThunks(nNumber);
PE.getImportFunctionName(nImport, nFunctionNumber);
PE.isLibraryPresent(sLibraryName);
PE.isLibraryFunctionPresent(sLibraryName, sFunctionName);
```

Sources: [help/PE.md:148-163](), [help/PE.js:175-181]()

### DOTNET (.NET / CLI) Class

Metadata inspection for managed assemblies is exposed through the `DOTNET` class [help/PE.md:40-44]().

```javascript
DOTNET.getNetVersion();
DOTNET.isNetStringPresent(sString);
DOTNET.isNetTypePresent(sNamespace, sTypeName);
DOTNET.isNetMethodPresent(sNamespace, sTypeName, sMethodName);
DOTNET.isNetGlobalCctorPresent();
DOTNET.findSignatureInBlob_NET(sSignature);
```

Sources: [help/DOTNET.md:21-85]()

### ELF (Executable and Linkable Format) Class

The `ELF` class implements Unix/Linux binary analysis capabilities [help/ELF.md:1-3]().

```javascript
ELF.getElfHeader_type();
ELF.getElfHeader_machine();
ELF.getElfHeader_entry();
ELF.isSectionNamePresent(sSectionName);
ELF.isLibraryPresent(sLibraryName);
ELF.isStringInTablePresent(sSectionName, sString);
ELF.is64();
```

Sources: [help/ELF.md:19-210](), [help/ELF.js:45-219]()

### MACH (Mach-O) Class

The `MACH` class processes macOS binaries and libraries [help/MACH.md:1-3]().

```javascript
MACH.isLibraryPresent(sLibrary)
MACH.getNumberOfSections();
MACH.getNumberOfSegments();
MACH.getLibraryCurrentVersion(sLibrary);
MACH.getEntryPointOffset();
MACH.is64();
```

Sources: [help/MACH.md:3-37](), [help/MACH.js:108-230]()

## Global Functions and Script Management

Global functions and script control variables are available across all detection script contexts [help/Global.md:1-4]().

### Global Script Management Functions

| Function | Description | Sources |
|----------|-------------|---------|
| `includeScript(sScriptName)` | Include another script from `$APP/db` | [help/Global.md:14-18]() |
| `_log(sString)` | Output debug message to console or log | [help/Global.md:29-33]() |
| `result()` | Retrieve formatted result string | [help/Global.md:52-55]() |
| `_setResult(sType, sName, sVersion, sOptions)` | Explicitly set detection result values | [help/Global.md:57-64]() |
| `_isResultPresent(sType, sName)` | Check if a result item already exists | [help/Global.md:73-78]() |
| `_breakScan()` | Terminate the current scan operation | [help/Global.md:116-117]() |

Sources: [help/Global.md:14-124](), [help/Global.js:1-24]()

### Environment Detection

```javascript
if (_isConsoleMode()) {
    // Console-specific execution path
}

var engineVer = _getEngineVersion();
var osName = _getOS();
var qtVer = _getQtVersion();
```

Sources: [help/Global.md:130-185]()

## Signature Pattern System

Signatures support hex digits, wildcard parameters, absolute jumps (`#`), relative jumps (`$`), and single-quoted literal strings [help/Binary.md:27-37](), [help/Binary.js:21-27]().

### Wildcard Parameter Table

| Parameter | Description | Sources |
|-----------|-------------|---------|
| `..` / `??` | Represent any byte | [help/Binary.md:42-43](), [help/Binary.js:23-23]() |
| `**` | Not null byte | [help/Binary.md:44-44]() |
| `%%` | ANSI character | [help/Binary.md:45-45]() |
| `%&` | ANSI number | [help/Binary.md:46-46]() |
| `!%` | Not ANSI character | [help/Binary.md:47-47]() |
| `_%` | Not ANSI and not null | [help/Binary.md:48-48]() |

Sources: [help/Binary.md:38-49](), [help/Binary.js:21-28]()

## Utility Functions and Mathematical Operations

The `Util` class supplies shift operations, 64-bit divisions, and time formatting routines [help/Util.md:1-3]().

```javascript
// Bit shifts
var shiftLeft = Util.shlu64(nValue, nShift);
var shiftRight = Util.shru64(nValue, nShift);
var signedLeft = Util.shl64(nValue, nShift);
var signedRight = Util.shr64(nValue, nShift);

// Divisions
var uDiv = Util.divu64(nDividend, nDivisor);
var sDiv = Util.div64(nDividend, nDivisor);

// Formatting
var timeStr = Util.secondsToTimeStr(3661); // "1h 1m 1s"
```

Sources: [help/Util.md:14-115]()

---

# Page: Database Build, Minification and Release Tooling

# Database Build, Minification and Release Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/create_beta.yml](.github/workflows/create_beta.yml)
- [.github/workflows/db-release.yml](.github/workflows/db-release.yml)
- [.github/workflows/update_db.yml](.github/workflows/update_db.yml)
- [Dockerfile](Dockerfile)
- [autotools/dbcompiler/package-lock.json](autotools/dbcompiler/package-lock.json)
- [autotools/dbcompiler/package.json](autotools/dbcompiler/package.json)
- [autotools/dbcompiler/task.js](autotools/dbcompiler/task.js)
- [autotools/dbcompiler/worker.js](autotools/dbcompiler/worker.js)
- [autotools/dbupdater/task.py](autotools/dbupdater/task.py)
- [autotools/partner/CONFIG](autotools/partner/CONFIG)
- [db/_metadata/PE.txt](db/_metadata/PE.txt)
- [db/info.ini](db/info.ini)
- [db_extra/info.ini](db_extra/info.ini)
- [dbs_min/db/.vscode/settings.json](dbs_min/db/.vscode/settings.json)
- [dbs_min/db_custom/.vscode/about.txt](dbs_min/db_custom/.vscode/about.txt)
- [dbs_min/db_custom/.vscode/settings.json](dbs_min/db_custom/.vscode/settings.json)
- [dbs_min/db_extra/.vscode/about.txt](dbs_min/db_extra/.vscode/about.txt)
- [dbs_min/db_extra/.vscode/settings.json](dbs_min/db_extra/.vscode/settings.json)
- [dbs_min_generate.cmd](dbs_min_generate.cmd)
- [detectiteasy.cmake](detectiteasy.cmake)
- [docker/diec.sh](docker/diec.sh)

</details>



### Purpose and Scope

This document details the build, minification, packaging, and release tooling used to maintain, compile, and distribute detection rule databases for Detect It Easy (DiE). The toolchain spans a multi-threaded Node.js compilation pipeline (`autotools/dbcompiler`), Python-based database statistics utilities (`autotools/dbupdater`), continuous integration workflows (`.github/workflows/`), containerization configurations (`Dockerfile`), and CMake integration rules (`detectiteasy.cmake`).

---

## 1. Database Compilation and Minification Pipeline (`autotools/dbcompiler`)

The database compilation subsystem transforms raw signature sources (`db`, `db_extra`, `db_custom`) into an optimized, minified distribution directory (`dbs_min`). 

### Orchestrator (`task.js`)

The main entry point, `autotools/dbcompiler/task.js`, manages file discovery, dependency caching, and parallel worker pool allocation.

- **Input Directories**: Configured as `db`, `db_custom`, and `db_extra` [autotools/dbcompiler/task.js:7-7]().
- **Output Directory**: `dbs_min` [autotools/dbcompiler/task.js:8-8]().
- **Concurrency**: Bounded by `MAX_PARALLEL = 16` worker threads [autotools/dbcompiler/task.js:10-10]().
- **Caching Mechanism**: Employs an Adler-32 and CRC-32 composite hash key (`computeKeyForPath`) stored within a Brotli-compressed `.compiler_cache` file to avoid redundant minification of unchanged files [autotools/dbcompiler/task.js:25-124]().

```mermaid
title "Database Minification Pipeline Architecture"
graph TD
    subgraph "Source Space"
        A["db / db_extra / db_custom"] --> B["autotools/dbcompiler/task.js"]
    end
    subgraph "Caching & Parallelism"
        B --> C["computeKeyForPath()"]
        C --> D[".compiler_cache (Brotli Compressed)"]
        B --> E["Worker Pool (MAX_PARALLEL = 16)"]
    end
    subgraph "Worker Execution"
        E --> F["autotools/dbcompiler/worker.js"]
        F --> G["parseJSCodeSafe()"]
        F --> H["UglifyJS Minification"]
    end
    subgraph "Output Space"
        F --> I["dbs_min Output Directory"]
    end
    
    classDef default stroke:#333,stroke-width:2px;
```
*Sources: [autotools/dbcompiler/task.js:7-135](), [autotools/dbcompiler/worker.js:1-142]()*

### Worker Processor (`worker.js`)

Each file is dispatched to `autotools/dbcompiler/worker.js` using Node.js `worker_threads` [autotools/dbcompiler/task.js:128-135](). The worker handles safe parsing and syntax transformation of `.sg` script files and JSON configurations:

1. **Change Detection**: `writeIfChanged` compares newly processed output against existing disk state to minimize disk I/O [autotools/dbcompiler/worker.js:6-17]().
2. **Safe JavaScript Parsing**: `parseJSCodeSafe` traverses JavaScript fragments while accurately ignoring string literals, regular expressions, and single/multi-line comments [autotools/dbcompiler/worker.js:35-142]().
3. **Syntax Normalization**: 
   - `replaceLetWithVarSafe` converts modern `let` declarations to legacy `var` statements for older JavaScript engine compatibility [autotools/dbcompiler/worker.js:147-167]().
   - `replaceArrowFunctions` transpiles ES6 arrow functions (`() => {}`) into traditional function expressions (`function(){}`) [autotools/dbcompiler/worker.js:173-192]().
   - `fixDeleteStatements` ensures variable deletion statements are properly formatted [autotools/dbcompiler/worker.js:194-208]().

```mermaid
title "Worker Script Transformation Workflow"
graph TD
    I[Input File] --> W[worker.js]
    W --> S{shouldMinify?}
    S -- Yes --> P[parseJSCodeSafe]
    P --> L[replaceLetWithVarSafe]
    L --> A[replaceArrowFunctions]
    A --> U[UglifyJS Compression]
    U --> C[writeIfChanged]
    S -- No --> C
    C --> O[Output dbs_min]

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: [autotools/dbcompiler/worker.js:6-208]()*

---

## 2. Database Packaging and Partner Configurations

Once minified into `dbs_min`, the databases are bundled for distribution. 

### Local Build Script (`dbs_min_generate.cmd`)
For local Windows development and manual releases, `dbs_min_generate.cmd` invokes the Node.js compiler, records a timestamp log, and triggers compression scripts [dbs_min_generate.cmd:1-5]().

### Partner Configuration Mapping (`autotools/partner/CONFIG`)
The partner config maps raw repository directories to compiled distribution targets [autotools/partner/CONFIG:1-13]():

| Parameter | Path | Description |
| :--- | :--- | :--- |
| `RAW_MAIN` | `/db` | Raw main signature database |
| `RAW_EXTRA` | `/db_extra` | Raw extra signature database |
| `COMPILED_MAIN` | `/dbs_min/db` | Minified main database |
| `COMPILED_EXTRA` | `/dbs_min/db_extra` | Minified extra database |
| `RAW_MAIN_META` | `/db/info.ini` | Main database metadata & release date [db/info.ini:1]() |
| `RAW_EXTRA_META` | `/db_extra/info.ini` | Extra database metadata & release date [db_extra_meta/info.ini:1-2] (via [autotools/partner/CONFIG:10-10]()) |

*Sources: [dbs_min_generate.cmd:1-5](), [autotools/partner/CONFIG:1-13](), [db/info.ini:1]()*

---

## 3. Continuous Integration and Release Automation

GitHub Actions workflows automate database packaging, statistical reporting, and binary pre-releases.

### Database Updates & Stats (`update_db.yml`)
The workflow triggered on pushes to `master` performs the following pipeline [pkg: .github/workflows/update_db.yml]:
1. Checks out the repository and configures Git CRLF line endings [.github/workflows/update_db.yml:19-28]().
2. Packages `db` and `db_extra` into a unified `db.zip` archive [.github/workflows/update_db.yml:29-38]().
3. Computes MD5 checksums (`db.zip.md5`) [.github/workflows/update_db.yml:39-46]().
4. Executes `autotools/dbupdater/task.py` using Python 3.13 to generate rule statistics for both databases into `db_stat.txt` and `db_extra_stat.txt` [.github/workflows/update_db.yml:15-54]().
5. Publishes or updates the `current-database` GitHub pre-release containing the zip archive, MD5 hash, and formatted rule counts [.github/workflows/update_db.yml:74-100]().

### Database Releases (`db-release.yml`)
Maintains a rolling `db` release tag linked directly to the version identifier specified in `db/info.ini` [.github/workflows/db-release.yml:1-49]().

### Beta Binary Builds (`create_beta.yml`)
Clones the upstream `DIE-engine` repository recursively, installs Qt5 development dependencies on Ubuntu 24.04, executes `build_dpkg.sh`, and publishes generated `.deb` packages as GitHub release assets [.github/workflows/create_beta.yml:1-43]().

```mermaid
title "CI/CD Release & Update Pipelines"
graph TD
    subgraph "Trigger Events"
        P[Push to master] --> U[update_db.yml]
        P --> R[db-release.yml]
        P --> B[create_beta.yml]
    end
    subgraph "Update DB Workflow"
        U --> Z[Zip db & db_extra]
        Z --> M[Calculate MD5 Checksum]
        Z --> S[Run autotools/dbupdater/task.py]
        S --> G[Publish softprops/action-gh-release]
    end
    subgraph "Binary Build Workflow"
        B --> DIE[Clone DIE-engine]
        DIE --> Q[Install Qt5 Deps]
        Q --> DPKG[Build .deb Packages]
        DPKG --> REL[Publish Beta Release]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: [.github/workflows/update_db.yml:1-100](), [.github/workflows/db-release.yml:1-49](), [.github/workflows/create_beta.yml:1-43]()*

---

## 4. Containerization and CMake Integration

### Dockerfile Deployment
The root `Dockerfile` builds an Ubuntu 24.04 container image for command-line file analysis using `diec`:
- Pulls a specified release version (`DIE_VERSION=4.0.0`) of the `DIE-engine` Debian package from GitHub releases [Dockerfile:1-7]().
- Purges the default bundled database (`rm -rf /usr/lib/die/db`) [Dockerfile:8-8]() and copies the host's custom `./db` directory into `/usr/lib/die/db` [Dockerfile:10-11]().
- Sets the container entrypoint to `/usr/bin/diec` [Dockerfile:12-13]().

### CMake Build Integration (`detectiteasy.cmake`)
The CMake fragment defines installation rules for embedding detection rule assets into package destinations:
- Conditionally checks for `X_RESOURCES` definition [detectiteasy.cmake:1-3]().
- Installs `db/`, optional `db_extra/`, and optional `db_custom/` directories to the target resource root [detectiteasy.cmake:4-7]().

```mermaid
title "Deployment Integration Architecture"
graph TD
    subgraph "Docker Deployment"
        D[Dockerfile] --> U[Ubuntu 24.04 Base]
        U --> P[Download DIE-engine .deb]
        P --> CP[Copy Host ./db -> /usr/lib/die/db]
        CP --> EN[Entrypoint: diec]
    end
    subgraph "CMake Integration"
        CM[detectiteasy.cmake] --> X{X_RESOURCES Defined?}
        X -- Yes --> INST[Install db, db_extra, db_custom]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: [Dockerfile:1-13](), [detectiteasy.cmake:1-7]()*

---

Sources:
- [db/info.ini:1]()
- [db_extra/info.ini:1]()
- [.github/workflows/update_db.yml:1-100]()
- [.github/workflows/create_beta.yml:1-43]()
- [.github/workflows/db-release.yml:1-49]()
- [autotools/dbcompiler/task.js:1-202]()
- [autotools/dbcompiler/worker.js:1-208]()
- [dbs_min_generate.cmd:1-5]()
- [detectiteasy.cmake:1-7]()
- [Dockerfile:1-13]()
- [autotools/partner/CONFIG:1-13]()
- [db/_metadata/PE.txt:1-185]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE-FORMATTING.md](CODE-FORMATTING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [changelog.txt](changelog.txt)
- [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg](db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg)
- [db/Binary/_init](db/Binary/_init)
- [db/Binary/audio.1.sg](db/Binary/audio.1.sg)
- [db/Binary/formats.1.sg](db/Binary/formats.1.sg)
- [db/Binary/graphics.1.sg](db/Binary/graphics.1.sg)
- [db/NPM/_NPM.0.sg](db/NPM/_NPM.0.sg)
- [db/NPM/_init](db/NPM/_init)
- [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg](db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg)
- [db/PE/_init](db/PE/_init)
- [db/PE/library_GoldSrc.3.sg](db/PE/library_GoldSrc.3.sg)
- [db/PE/tool_ImpRec.6.sg](db/PE/tool_ImpRec.6.sg)
- [db/_db_caching](db/_db_caching)
- [db/_debug](db/_debug)
- [db/_init](db/_init)
- [db/_runtime_helpers](db/_runtime_helpers)
- [db/bytecodeparsers](db/bytecodeparsers)
- [db/cab](db/cab)
- [db/chunkparsers](db/chunkparsers)
- [db/language](db/language)
- [db/read](db/read)
- [db/soundchips](db/soundchips)
- [db/zip-file](db/zip-file)
- [die_version.txt](die_version.txt)
- [docs/1.png](docs/1.png)
- [docs/2.png](docs/2.png)
- [docs/3.png](docs/3.png)
- [docs/4.png](docs/4.png)
- [docs/5.png](docs/5.png)
- [docs/BUILD.md](docs/BUILD.md)
- [docs/RUN.md](docs/RUN.md)
- [help/Archive.md](help/Archive.md)
- [help/Binary.md](help/Binary.md)
- [help/COM.md](help/COM.md)
- [help/ELF.md](help/ELF.md)
- [help/Global.md](help/Global.md)
- [help/LE.md](help/LE.md)
- [help/MACH.md](help/MACH.md)
- [help/MSDOS.md](help/MSDOS.md)
- [help/NE.md](help/NE.md)
- [help/PE.md](help/PE.md)
- [help/Signatures.md](help/Signatures.md)
- [help/Util.md](help/Util.md)
- [yara_rules/DiE_BasicHeuristics_by_DosX.yar](yara_rules/DiE_BasicHeuristics_by_DosX.yar)
- [yara_rules/DiE_EnhancedHeuristics_by_DosX.yar](yara_rules/DiE_EnhancedHeuristics_by_DosX.yar)
- [yara_rules/DiE_InterestingThings_by_DosX.yar](yara_rules/DiE_InterestingThings_by_DosX.yar)
- [yara_rules/crypto_signature.yar](yara_rules/crypto_signature.yar)
- [yara_rules/malware_analisys.yar](yara_rules/malware_analisys.yar)
- [yara_rules/packer.yar](yara_rules/packer.yar)
- [yara_rules/packer_compiler_signatures.yar](yara_rules/packer_compiler_signatures.yar)
- [yara_rules/peid.yar](yara_rules/peid.yar)

</details>



This glossary provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used within the **Detect It Easy (DiE)** project. It covers the DiE-JS scripting runtime, file format terminology, detection categories, heuristic terminology, and build system concepts.

## Purpose and Scope

The scope of this document is to serve as a comprehensive reference for developers, contributors, and reverse engineers interacting with the DiE codebase, script databases (`db/`), analysis modules, and build environments.

Sources: [README.md:8-25]()

---

## 1. Core Scripting Concepts (DiE-JS)

The DiE engine utilizes a customized JavaScript (ES5) runtime environment to execute detection rules located in `.sg` files.

*   **`meta()`**: A core function called at the beginning of a detection script to define the target metadata, including type, name, version, options, language, and language version. [db/_init:38-57]()
*   **`init()`**: A deprecated alias for `meta()`, maintained for backward compatibility. [db/_init:59-62]()
*   **`result()`**: Finalizes the detection process. If `bDetected` is set to `true`, it registers the finding with the engine via `_setResult()`. It enforces duplicate result thresholds using `oDuplicateResultThresholds`. [db/_init:75-107]()
*   **`bDetected`**: A global boolean flag within scripts. Setting `bDetected = true` signals to the core framework that a positive match has occurred. [db/_init:8-14]()
*   **`oDuplicateResultThresholds`**: A configuration dictionary mapping detection types (`tool`, `linker`, `compiler`, `packer`, `cryptor`, `protector`, `protection`) to maximum allowed duplicate results per scan. [db/_init:18-26]()

### Detection Categories (`sType`)
Standardized classification labels passed as the first argument to `meta()`:
*   `compiler`: Source-to-machine-code translators (e.g., GCC, MSVC, Delphi).
*   `linker`: Object and library combiners.
*   `packer`: Executable compressors/packers (e.g., UPX, MPRESS).
*   `protector`: Reverse-engineering deterrents and license managers (e.g., VMProtect, ASProtect).
*   `tool`: Installers and general utilities (e.g., Inno Setup, NSIS).
*   `language`: Target programming language inferred from code structures or runtimes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Identify Compiler Toolchain"]
        NL2["Detect Executable Packer"]
        NL3["Register Detection Result"]
    end

    subgraph "Code Entity Space"
        CE1["meta('compiler', sName, sVersion)"]
        CE2["meta('packer', sName, sVersion)"]
        CE3["result() -> _setResult()"]
    end

    NL1 -- "Mapped to" --> CE1
    NL2 -- "Mapped to" --> CE2
    NL3 -- "Executed by" --> CE3

    style CE1 font-family:monospace
    style CE2 font-family:monospace
    style CE3 font-family:monospace
```
Sources: [db/_init:18-57](), [db/_init:75-107]()

---

## 2. Binary Reading System and Endianness Jargon

The DiE framework provides low-level file reading primitives and character set conversion maps to support both modern and legacy binary formats.

*   **`_BE` / `_LE`**: Global endianness flags (`_BE = true` for Big-Endian, `_LE = false` for Little-Endian) passed to multi-byte reading functions like `read_uint16()` and `read_uint32()`. [db/read:11-14]()
*   **BitReader**: An internal utility and object structure for reading sub-byte bit streams with explicit endianness handling. [db/read:14]()
*   **Code Pages (`CP437`, `CP866`, `CP1251`, `CP1252`, `KOI8R`, `CPAmiga`, `CPAtariST`, `CPSpeccy`)**: Custom string decoding tables mapping byte arrays to Unicode strings for retro platform and multi-lingual file analysis. [db/read:21-102]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Read Big-Endian Word"]
        B["Decode CP437 String"]
    end

    subgraph "Code Entity Space"
        A1["read_uint16(nOffset, _BE)"]
        B1["X.SC(nOffset, nLen, 'CP437')"]
    end

    A -- "Implemented via" --> A1
    B -- "Implemented via" --> B1

    style A1 font-family:monospace
    style B1 font-family:monospace
```
Sources: [db/read:11-102]()

---

## 3. File Format Analysis and Object APIs

File format parsers expose specialized class hierarchies extending the base `Binary` class.

*   **EP (Entry Point)**: The virtual address or file offset where program execution begins. Checked via `compareEP()`. [help/PE.md:11-13](), [help/Binary.md:91-92]()
*   **Overlay**: Unmapped data appended to the physical end of an executable file, frequently utilized by self-extracting archives and installers. [db/Binary/audio.1.sg:15-25]()
*   **Import / Export Tables**: Structures within PE (`PE`), ELF (`ELF`), and Mach-O (`MACH`) binaries enumerating imported external functions and exported symbols. [help/PE.md:144-163]()
*   **Class Inheritance Hierarchy**: `Binary` serves as the root class providing fundamental search and reading primitives, which format-specific classes like `PE`, `MSDOS`, `ELF`, and `MACH` inherit from and extend. [help/PE.md:5-9]()

Sources: [help/Binary.md:1-192](), [help/PE.md:1-202]()

---

## 4. Heuristic Terminology and Engine Concepts

Heuristic analysis goes beyond strict static signature matching to evaluate structural anomalies, entropy, and control-flow patterns.

*   **Generic Heuristic Analysis Engine (`__GenericHeuristicAnalysis_By_DosX`)**: An advanced multi-pass PE heuristic engine authored by DosX that detects obfuscation, packers, anti-debugging, and virtualized code. [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:26-38](), [README.md:36-38]()
*   **`logType`**: An enumeration dictionary defining log verbosity levels within heuristic modules (`warning: -2`, `about: -1`, `nothing: 0`, `any: 1`, `net: 2`, `emulation: 3`). [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:99-106]()
*   **`heurLabel`**: The standard string prefix (`"HEUR"`) used to classify probabilistic heuristic detections versus exact signature matches. [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:107]()
*   **Anti-Analysis**: Defensive techniques (anti-debugging, anti-dumping, VM detection) identified via static heuristic pattern matching in managed and native code. [README.md:67-76]()

Sources: [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:95-107](), [README.md:34-76]()

---

## 5. Build System, Tooling, and Environment Concepts

The DiE project is structured around cross-platform compilation targets, command-line interfaces, and signature compilation pipelines.

*   **DIEC**: The headless Command-Line Interface (CLI) version of Detect It Easy, used for automated batch file scanning and integration scripts. [README.md:8]()
*   **DIEL**: The lightweight GUI version optimized for rapid scanning.
*   **DB Database (`db/`, `db_extra`, `db_custom`)**: The repository layout containing `.sg` signature and script files processed by the detection engine. [changelog.txt:39]()
*   **Build Toolchains**: Support across CMake, Autotools, qmake, and platform-specific shell scripts (`build_dpkg.sh`, `build_mac.sh`, `build_win32.bat`). [docs/BUILD.md:39-216]()

Sources: [README.md:8](), [changelog.txt:39](), [docs/BUILD.md:1-288]()