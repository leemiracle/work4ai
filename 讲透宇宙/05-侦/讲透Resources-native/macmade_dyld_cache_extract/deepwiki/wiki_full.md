# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Resources/FileWindow.png](Resources/FileWindow.png)
- [Resources/MainWindow.png](Resources/MainWindow.png)
- [dyld_cache_extract.xcodeproj/project.pbxproj](dyld_cache_extract.xcodeproj/project.pbxproj)
- [dyld_cache_extract.xcodeproj/project.xcworkspace/contents.xcworkspacedata](dyld_cache_extract.xcodeproj/project.xcworkspace/contents.xcworkspacedata)

</details>



## Purpose and Scope
`dyld_cache_extract` is a macOS utility designed to inspect and extract individual or all dynamic libraries (`.dylib`) from the `dyld_shared_cache` files found on macOS and iOS systems [README.md:16-21](). Delivered in dual formats—a command-line interface (CLI) and a native Cocoa graphical user interface (GUI)—the project encapsulates its core parsing logic within a shared C++ static library (`libDCE.a`) [dyld_cache_extract.xcodeproj/project.pbxproj:36]().

This page serves as a high-level parent overview of the repository structure, architecture, and delivery mechanisms. For detailed instructions on building and execution, see [Getting Started and Usage](#1.1). For details on the directory layout and Xcode targets, see [Project Layout and Targets](#1.2).

Sources: `README.md:1-51`, `dyld_cache_extract.xcodeproj/project.pbxproj:1-58`

---

## Obsolescence Notice
The `dyld_cache_extract` project is officially marked as **obsolete** [README.md:6](). Users and developers looking for modern alternatives or continued maintenance are advised to migrate to the successor project, [`dyld-cache-dump`](https://github.com/macmade/dyld-cache-dump) [README.md:11-15]().

Sources: `README.md:1-15`

---

## Dual Delivery Architecture: CLI and GUI
The codebase delivers functionality through two primary user-facing interfaces built on top of the DCE core engine (`libDCE.a`) [dyld_cache_extract.xcodeproj/project.pbxproj:36]().

1. **Command-Line Interface (CLI)**: A lightweight command-line utility (`dyld_cache_extract`) providing direct parsing, cache inspection (`--info`), and library extraction (`--extract`, `--extract-all`) [README.md:25-35]().
2. **Graphical User Interface (GUI)**: A native macOS application (`DCE-GUI`) featuring cache file discovery in `/var/db/dyld`, recent files tracking, interactive table bindings (`ImageItem.m`, `FileItem.m`), and window controllers (`MainWindowController.m`, `FileWindowController.m`) [dyld_cache_extract.xcodeproj/project.pbxproj:12-21]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shared Cache File"] --> B["Command-Line Interface Tool"]
        A --> C["macOS Cocoa GUI Application"]
    end
    subgraph "Code Entity Space"
        CacheFile["CacheFile.cpp"] --> CLI["main.cpp"]
        CacheFile --> GUI["MainWindowController.m"]
        CacheFile --> Lib["libDCE.a"]
    end
    B -.-> CLI
    C -.-> GUI
    CLI --> Lib
    GUI --> Lib

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Dual delivery architecture mapping natural language system concepts to `main.cpp`, `MainWindowController.m`, and `libDCE.a`.*

Sources: `README.md:16-35`, `dyld_cache_extract.xcodeproj/project.pbxproj:10-36`

---

## Xcode Targets and Submodules
The Xcode workspace `dyld_cache_extract.xcodeproj` organizes the codebase into three main build targets and integrates supporting submodules:

```mermaid
graph TD
    subgraph "Xcode Targets"
        T1["libDCE.a (Static Library Target)"]
        T2["dyld_cache_extract (Command Line Target)"]
        T3["DCE-GUI (Application Target)"]
    end
    
    subgraph "Source Subsystems"
        S1["BinaryStream.cpp / CacheFile.cpp"]
        S2["main.cpp"]
        S3["MainWindowController.m / FileWindowController.m"]
    end

    T1 --> S1
    T2 --> S2
    T3 --> S3
    T3 --> T1
    T2 --> T1

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Xcode target dependency mapping linking build targets to underlying implementation files like `BinaryStream.cpp` and `FileWindowController.m`.*

For details on the project layout, source directories (`DCE/`, `DCE-GUI/`, `dyld_cache_extract/`), and submodule wiring, see [Project Layout and Targets](#1.2).

Sources: `dyld_cache_extract.xcodeproj/project.pbxproj:1-58`

---

## Child Pages
- **[Getting Started and Usage](#1.1)**: Cloning with submodules, building via Xcode schemes, and CLI flag syntax (`--help`, `--info`, `--extract`, `--extract-all`).
- **[Project Layout and Targets](#1.2)**: Comprehensive mapping of repository directories (`DCE/`, `DCE-GUI/`, `dyld_cache_extract/`, `Submodules/`) to build artifacts.

Sources: `README.md:1-51`

---

# Page: Getting Started and Usage

# Getting Started and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [Resources/FileWindow.png](Resources/FileWindow.png)
- [Resources/MainWindow.png](Resources/MainWindow.png)
- [dyld_cache_extract.xcodeproj/project.xcworkspace/contents.xcworkspacedata](dyld_cache_extract.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [dyld_cache_extract/Arguments.cpp](dyld_cache_extract/Arguments.cpp)
- [dyld_cache_extract/main.cpp](dyld_cache_extract/main.cpp)

</details>



## Purpose and Scope
This section covers the practical aspects of setting up the `dyld_cache_extract` repository, cloning submodules, building the project within Xcode, utilizing the command-line interface (CLI) flags, and navigating the macOS graphical user interface (GUI) application.

Sources: [`README.md:1-35`](), [`dyld_cache_extract/main.cpp:1-110`]()

---

## Repository Cloning and Submodules
The repository relies on several external submodules located under the `Submodules/` directory: `PIMPL`, `GitHubUpdates`, and `xcconfig` [`.gitmodules:1-10`](). To clone the repository along with all required submodules, execute:

```bash
git clone --recursive https://github.com/macmade/dyld_cache_extract.git
```

If the repository was already cloned without the `--recursive` flag, initialize and update submodules via:

```bash
git submodule update --init --recursive
```

Sources: [`.gitmodules:1-10`]()

---

## Building in Xcode
The project is structured around an Xcode project file [`dyld_cache_extract.xcodeproj/project.xcworkspace/contents.xcworkspacedata:1-8`](). 

1. Open `dyld_cache_extract.xcodeproj` in Xcode.
2. Select the desired scheme:
   - **dyld_cache_extract (CLI)**: Builds the command-line tool.
   - **dyld_cache_extract (GUI)**: Builds the Cocoa macOS application.
   - **DCE**: Builds the underlying static library (`libDCE.a`).
3. Press `Cmd + B` to build or `Cmd + R` to run.

Sources: [`dyld_cache_extract.xcodeproj/project.xcworkspace/contents.xcworkspacedata:1-8`](), [`README.md:16-24`]()

---

## Command-Line Interface (CLI) Usage

The CLI utility supports inspecting shared cache headers, listing contained libraries, and extracting specific or all images [^1].

| Flag / Arguments | Description |
| :--- | :--- |
| `--help` | Shows the help dialog and available options [`dyld_cache_extract/main.cpp:100`](). |
| `--info [PATH]` | Displays detailed metadata and structure information about a `dyld_shared_cache` file [`dyld_cache_extract/main.cpp:102`](). |
| `--extract-all [PATH] [OUT_DIR]` | Extracts all libraries from the specified cache file into the target directory [`dyld_cache_extract/main.cpp:104`](). |
| `--extract [LIB] [PATH] [OUT_DIR]` | Extracts a specific target library from the shared cache [`dyld_cache_extract/main.cpp:106`](). |

### CLI Execution and Parsing Architecture

```mermaid
graph TD
    Start["CLI Execution (main.cpp:35)"] --> Parse["Arguments::Arguments(argc, argv)"]
    Parse --> CheckHelp{"args.ShowUsage()?"}
    
    CheckHelp -- Yes --> PrintH["PrintUsage() (main.cpp:92)"]
    CheckHelp -- No --> InitCache["DCE::CacheFile file(args.GetCacheFile())"]
    
    InitCache --> Validate{"file.Exists() & IsValid()?"}
    Validate -- No --> Err["Print Error & Exit (-1)"]
    Validate -- Yes --> CheckMode{"args.PrintInfo()?"}
    
    CheckMode -- Yes --> PrintInfo["std::cout << file (main.cpp:65)"]
    CheckMode -- No --> CheckExtract{"args.Extract()?"}
    
    CheckExtract -- Yes --> BranchLib{"args.GetLibraryName().length()?"}
    BranchLib -- Yes --> ExtImg["file.ExtractImage(...) (main.cpp:71)"]
    BranchLib -- No --> ExtAll["file.ExtractAll(...) (main.cpp:80)"]

    Sources["Sources: dyld_cache_extract/main.cpp:35-90, dyld_cache_extract/Arguments.cpp:37-182"]
```

Sources: [`dyld_cache_extract/main.cpp:35-110`](), [`dyld_cache_extract/Arguments.cpp:37-182`](), [`README.md:25-35`]()

---

## Graphical User Interface (GUI) Walkthrough

The project includes a Cocoa macOS application counterpart providing an interactive interface for file discovery, inspection, and extraction.

### Main Window
The main application window handles discovery of system shared cache files located in `/var/db/dyld/`, tracking recent selections, and presenting available images in a table view bound via Cocoa bindings.

```mermaid
graph LR
    Launch["Application Launch"] --> WinCtrl["MainWindowController"]
    WinCtrl --> Scan["Discover Caches in /var/db/dyld"]
    Scan --> Table["Populate Image Table View"]
    Table --> Inspect["Double-click / Inspect File"]

    Sources["Sources: Resources/MainWindow.png"]
```

*(Reference: Main Window UI Layout)*  
![Main Window](Resources/MainWindow.png "Main Window")

### File Inspection Window
Selecting a cache opens the inspection window (`FileWindowController`), offering metadata inspection, asynchronous extraction queues, duplicate handling prompts, and drag-and-drop file promise generation.

*(Reference: File Inspection Window UI Layout)*  
![File Window](Resources/FileWindow.png "File Window")

Sources: [`README.md:16-24`](), [`Resources/MainWindow.png:1-38`](), [`Resources/FileWindow.png:1-31`]()

---

# Page: Project Layout and Targets

# Project Layout and Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyld_cache_extract.xcodeproj/project.pbxproj](dyld_cache_extract.xcodeproj/project.pbxproj)

</details>



## Purpose and Scope

This page maps the repository directory structure (`DCE/`, `DCE-GUI/`, `dyld_cache_extract/`, and `Submodules/`) to the three primary Xcode build targets defined in `dyld_cache_extract.xcodeproj`: the core static parsing library (`libDCE.a`), the command-line interface (`dyld_cache_extract`), and the Cocoa macOS application (`DCE-GUI`). 

Understanding this layout allows developers to isolate engine logic, CLI argument handling, and UI controller layers during compilation and debugging.

Sources: [dyld_cache_extract.xcodeproj/project.pbxproj:1-58]()

---

## Directory Layout and Target Architecture

The repository is structured around a modular architecture where the core parsing logic is completely decoupled from presentation layers. The following diagram bridges the natural language description of directories to the actual code entities and build targets.

```mermaid
graph TD
    Root["Repository Root"] --> DCE["DCE/ (Core Engine)"]
    Root --> CLI["dyld_cache_extract/ (CLI)"]
    Root --> GUI["DCE-GUI/ (macOS App)"]
    Root --> Sub["Submodules/ (Dependencies)"]

    DCE --> LibDCE["libDCE.a Target"]
    CLI --> CLIExecutable["dyld_cache_extract Target"]
    GUI --> GUIApp["DCE-GUI Target"]
    Sub --> Updates["GitHubUpdates.framework"]

    subgraph "Code Entity Space"
        LibDCE --> DCECacheFile["DCE::CacheFile / DCECacheFile"]
        CLIExecutable --> MainCpp["main.cpp"]
        GUIApp --> MainWindowController["MainWindowController.m"]
    end
```

**Figure 1:** *Mapping repository directories and target code entities.*

Sources: [dyld_cache_extract.xcodeproj/project.pbxproj:1-58]()

---

## Target Dependency Graph

The Xcode workspace compiles the core engine first into a static library, which is then consumed by both the command-line utility and the graphical user interface application.

```mermaid
graph LR
    Lib["libDCE.a"] --> CLI_Target["dyld_cache_extract"]
    Lib --> GUI_Target["DCE-GUI"]
    Sub_GH["GitHubUpdates"] --> GUI_Target

    subgraph "Build Targets"
        Lib
        CLI_Target
        GUI_Target
    end
```

**Figure 2:** *Target dependency relationship graph.*

Sources: [dyld_cache_extract.xcodeproj/project.pbxproj:29-36]()

---

## Detailed Target Mapping

### 1. Core Engine Library (`libDCE.a`)
* **Directory:** `DCE/`
* **Target Type:** Static Library (`.a`)
* **Description:** Contains the C++ parsing pipeline for dyld shared caches and Mach-O binaries, along with an Objective-C bridge layer (`DCECacheFile`, `DCEImageInfo`, `DCEMappingInfo`, `DCEMachOFile`) [0548296A1DEF24B40076C9E4]() to enable seamless consumption by Cocoa code.
* **Key Components:**
  * Binary stream parsing utilities (`BinaryStream.cpp`) [05CC188A1DEF13720044BCED]()
  * Cache file and image management (`CacheFile.cpp`, `ImageInfo.cpp`) [05CC188B1DEF13720044BCED]()
  * Mach-O load command parsing modules under `MachO/Commands/` [05CC188D1DEF13720044BCED]()

Sources: [dyld_cache_extract.xcodeproj/project.pbxproj:36-58]()

### 2. Command-Line Interface (`dyld_cache_extract`)
* **Directory:** `dyld_cache_extract/`
* **Target Type:** Command-Line Tool Executable
* **Description:** Provides a terminal interface supporting arguments like `--help`, `--info`, `--extract`, and `--extract-all`. It links against `libDCE.a` to perform headless cache inspection and extraction.
* **Key Components:**
  * Entry point logic (`main.cpp`) [05144B211DCBBF3E0074B01E]()

Sources: [dyld_cache_extract.xcodeproj/project.pbxproj:10-10]()

### 3. macOS Application (`DCE-GUI`)
* **Directory:** `DCE-GUI/`
* **Target Type:** Cocoa Application (`.app`)
* **Description:** Provides a native macOS graphical interface for discovering shared caches in `/var/db/dyld`, inspecting images, viewing metadata, and extracting slices with interactive duplicate-handling alerts and drag-and-drop support.
* **Key Components:**
  * Application delegate and window controllers (`MainWindowController.m`, `FileWindowController.m`, `AboutWindowController.m`) [054829611DEF1C060076C9E4](), [056B95481DEF557D0038641A](), [056B95551DEF5B310038641A]()
  * Interface definitions (`MainWindowController.xib`, `FileWindowController.xib`, `AboutWindowController.xib`) [054829641DEF1CD30076C9E4](), [056B954E1DEF567D0038641A](), [056B95531DEF5B290038641A]()
  * Helpers and formatters (`HexNumberFormatter.m`, `UnsignedNumberFormatter.m`, `ObjectPair.m`) [0528A8051DEF7AC500C9D525](), [05C33B871DEF4510000AC35E](), [05C33B9C1DEF49B1000AC35E]()

Sources: [dyld_cache_extract.xcodeproj/project.pbxproj:11-35]()

### 4. Submodules (`Submodules/`)
* **Directory:** `Submodules/`
* **Description:** Houses external dependencies and build configuration helpers, including `GitHubUpdates` for update checking [05779F141EF6CF7400AD792A]() and shared build settings configuration files.

Sources: [dyld_cache_extract.xcodeproj/project.pbxproj:29-30]()

---

# Page: DCE Core Library

# DCE Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/CacheFile.hpp](DCE/include/DCE/CacheFile.hpp)
- [DCE/source/CacheFile.cpp](DCE/source/CacheFile.cpp)

</details>



The DCE Core Library (`libDCE.a`) serves as the core C++ parsing and extraction engine for `dyld_cache_extract`. It is designed as a multi-layered architecture responsible for low-level binary stream reading, dyld shared cache structure parsing (`CacheFile`), internal Mach-O reconstruction, and an Objective-C bridge layer enabling integration with Cocoa applications [DCE/source/CacheFile.cpp:45-76](), [DCE/include/DCE/CacheFile.hpp:44-79]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shared Cache Parser"]
        B["Binary I/O Stream"]
        C["Mach-O Binaries"]
        D["Objective-C Wrappers"]
    end
    subgraph "Code Entity Space"
        E["DCE::CacheFile"]
        F["DCE::BinaryStream"]
        G["DCE::MachO::File"]
        H["DCECacheFile"]
    end
    A --> E
    B --> F
    C --> G
    D --> H

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: [DCE/source/CacheFile.cpp:45-76](), [DCE/include/DCE/CacheFile.hpp:44-79]()*

## Layered Architecture Overview

The library separates concerns across distinct subsystems, moving from raw byte parsing up to application-facing Objective-C objects. 

```mermaid
graph TD
    subgraph "Cocoa Framework"
        ObjC["DCECacheFile / DCEMachOFile"]
    end
    subgraph "Core Engine"
        Cache["DCE::CacheFile"]
        MachO["DCE::MachO::File"]
    end
    subgraph "Foundation Utilities"
        Stream["DCE::BinaryStream"]
    end
    ObjC --> Cache
    Cache --> MachO
    Cache --> Stream
    MachO --> Stream

    style ObjC fill:none,stroke:#000,stroke-width:1px
    style Cache fill:none,stroke:#000,stroke-width:1px
    style MachO fill:none,stroke:#000,stroke-width:1px
    style Stream fill:none,stroke:#000,stroke-width:1px
```
*Sources: [DCE/source/CacheFile.cpp:45-76](), [DCE/include/DCE/CacheFile.hpp:44-79]()*

---

## 2.1 CacheFile Parsing Pipeline

The `DCE::CacheFile` class manages the lifecycle of parsing a dyld shared cache file. Using the PIMPL idiom to hide internal data structures, it coordinates header validation, mapping information parsing, image info discovery, and nested Mach-O binary parsing [DCE/source/CacheFile.cpp:45-76]().

For deep technical details on the parsing stages, binary stream utilities, image extraction, and LINKEDIT reconstruction, see [CacheFile Parsing Pipeline](#2.1).

*Sources: [DCE/source/CacheFile.cpp:45-76](), [DCE/include/DCE/CacheFile.hpp:44-79]()*

---

## 2.2 Mach-O Parsing Subsystem

Encapsulated under the `DCE::MachO` namespace, this subsystem handles the parsing of individual Mach-O file headers, load commands, and section data extracted from the shared cache. It abstracts 32-bit and 64-bit architectural differences transparently.

For details on the command catalog (segments, symbol tables, dylibs, encryption info, etc.), see [Mach-O Parsing Subsystem](#2.2).

*Sources: [DCE/include/DCE/CacheFile.hpp:39-39]()`

---

## 2.3 Objective-C Bridge Layer

To support the macOS Cocoa application (`DCE-GUI`), `libDCE.a` provides an Objective-C wrapper layer. Classes such as `DCECacheFile`, `DCEImageInfo`, `DCEMappingInfo`, and `DCEMachOFile` wrap their C++ counterparts, bridging C++ std::function blocks to blocks and ensuring thread-safe access with `@synchronized` blocks.

For complete coverage of the Objective-C bridge layer, see [Objective-C Bridge Layer](#2.3).

*Sources: [DCE/include/DCE/CacheFile.hpp:44-79]()*

---

# Page: CacheFile Parsing Pipeline

# CacheFile Parsing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/CacheFile.hpp](DCE/include/DCE/CacheFile.hpp)
- [DCE/include/DCE/ImageInfo.hpp](DCE/include/DCE/ImageInfo.hpp)
- [DCE/include/DCE/MappingInfo.hpp](DCE/include/DCE/MappingInfo.hpp)
- [DCE/source/CacheFile.cpp](DCE/source/CacheFile.cpp)

</details>



## Purpose and Scope

The `DCE::CacheFile` class serves as the core parsing and representation engine for `dyld` shared cache files within the `libDCE` library. It reads binary cache images, parses header structures, region mappings, individual dylib image descriptions, and embedded Mach-O binaries, making them available for inspection and extraction. 

This is a **PARENT** page. It provides a high-level overview of the `CacheFile` parsing architecture and PIMPL (Pointer to IMPLementation) idiom. For granular details on low-level binary reading or image reconstruction, refer to the child pages:
- BinaryStream I/O: See [BinaryStream I/O](#2.1.1).
- Image Extraction and Reconstruction: See [Image Extraction and __LINKEDIT Reconstruction](#2.1.2).

Sources: `DCE/include/DCE/CacheFile.hpp:44-79`, `DCE/source/CacheFile.cpp:46-76`

---

## The PIMPL Idiom in `DCE::CacheFile`

To maintain binary compatibility, hide internal dependencies, and keep headers clean of implementation details, `DCE::CacheFile` uses the PIMPL (Pointer to IMPLementation) idiom via the `XS::PIMPL::Object` base class template. 

The public interface defines high-level accessors and extraction routines (`CacheFile::GetPath()`, `CacheFile::ExtractImage()`), while all heavy parsing state—such as file handles, raw vectors of metadata, and parser sub-routines—is encapsulated within the private `IMPL` inner class (`[DCE/source/CacheFile.cpp:46-76]()`).

```mermaid
graph TD
    CacheFile["DCE::CacheFile"] -->|inherits| PIMPLObject["XS::PIMPL::Object< CacheFile >"]
    PIMPLObject -->|contains pointer| IMPL["XS::PIMPL::Object< DCE::CacheFile >::IMPL"]
    IMPL -->|manages vector| ImageInfo["std::vector< DCE::ImageInfo >"]
    IMPL -->|manages vector| MappingInfo["std::vector< DCE::MappingInfo >"]
    IMPL -->|manages vector| MachOFile["std::vector< DCE::MachO::File >"]
```

Sources: `DCE/include/DCE/CacheFile.hpp:44-57`, `DCE/source/CacheFile.cpp:46-76`

---

## Parsing Stages in `DCE::CacheFile`

When a `CacheFile` instance is instantiated with a target file path (`[DCE/include/DCE/CacheFile.hpp:59]`), the `IMPL::Parse()` method coordinates a sequential multi-stage parsing pipeline across the binary stream (`[DCE/source/CacheFile.cpp:55-59]()`):

1. **Header Parsing**: Extracts the cache identifier, version strings, architecture metadata, and primary offsets (`[DCE/source/CacheFile.cpp:56]()`).
2. **Mapping Info Parsing**: Parses virtual memory mapping descriptions (`MappingInfo`) detailing region protections, file offsets, and virtual addresses (`[DCE/source/CacheFile.cpp:57]()`).
3. **Image Info Parsing**: Extracts metadata (`ImageInfo`) for each bundled dylib image, including load addresses, modification times, inodes, and file paths (`[DCE/source/CacheFile.cpp:58]()`).
4. **Mach-O File Parsing**: Iterates through the image catalog to reconstruct and parse individual Mach-O binaries (`[DCE/source/CacheFile.cpp:59]()`).

```mermaid
graph TD
    Start["CacheFile::CacheFile(path)"] --> Parse["IMPL::Parse()"]
    Parse --> Header["IMPL::ParseHeader(BinaryStream)"]
    Header --> Mapping["IMPL::ParseMappingInfos(BinaryStream)"]
    Mapping --> Images["IMPL::ParseImageInfos(BinaryStream)"]
    Images --> MachO["IMPL::ParseMachOFiles(BinaryStream)"]
    MachO --> Complete["Parsed DCE::CacheFile Ready"]
```

Sources: `DCE/include/DCE/CacheFile.hpp:58-59`, `DCE/source/CacheFile.cpp:55-76`

---

## Child Topics Overview

### 2.1.1 BinaryStream I/O
All parsing stages rely on `DCE::BinaryStream`, a low-level utility class responsible for typed binary reading, endianness handling, and safe stream seeking across the shared cache file buffers. 

For implementation details, see [BinaryStream I/O](#2.1.1).

Sources: `DCE/include/DCE/BinaryStream.hpp:30-80`

### 2.1.2 Image Extraction and __LINKEDIT Reconstruction
Once parsed, individual images or the entire cache can be exported to disk via `CacheFile::ExtractImage()` or `CacheFile::ExtractAll()` (`[DCE/include/DCE/CacheFile.hpp:75-76]()`). This process computes slice sizes, resolves symbol table offsets, reconstructs the `__LINKEDIT` segment, and handles duplicate files according to the `ExtractDuplicateHandling` policy enum (`[DCE/include/DCE/CacheFile.hpp:48-54]()`).

For implementation details, see [Image Extraction and __LINKEDIT Reconstruction](#2.1.2).

Sources: `DCE/include/DCE/CacheFile.hpp:48-79`, `DCE/source/CacheFile.cpp:158-211`

---

# Page: BinaryStream I/O

# BinaryStream I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/BinaryStream.hpp](DCE/include/DCE/BinaryStream.hpp)
- [DCE/source/BinaryStream.cpp](DCE/source/BinaryStream.cpp)

</details>



## Purpose and Scope
`DCE::BinaryStream` provides the foundational low-level binary input/output abstraction used across the entire `libDCE` parsing and extraction engine. It wraps standard C++ file streams (`std::ifstream`) using the PIMPL (Pointer to IMPLementation) idiom to expose typed read operations, explicit endianness conversion (big-endian and little-endian support), fixed-point decoding, null-terminated string extraction, and stream-seeking primitives required to parse Mach-O binaries and dyld shared cache files.

---

## Class Architecture and PIMPL Pattern

The `DCE::BinaryStream` class inherits from `XS::PIMPL::Object< BinaryStream >` [DCE/include/DCE/BinaryStream.hpp:40-41]. Its internal state is isolated within a nested `IMPL` structure defined in the compilation unit [DCE/source/BinaryStream.cpp:39-51]. This `IMPL` structure maintains an active `std::ifstream` file stream handle alongside the target file path string [DCE/source/BinaryStream.cpp:49-50].

```mermaid
classDiagram
    class BinaryStream {
        +BinaryStream()
        +BinaryStream(std::string path)
        +ReadUnsignedChar() uint8_t
        +ReadBigEndianUnsignedInteger() uint32_t
        +ReadLittleEndianUnsignedInteger() uint32_t
        +SeekG(std::streampos pos) std::istream&
        +SeekG(std::streamoff off, std::ios_base::seekdir dir) std::istream&
        +TellG() std::streampos
        +IsGood() bool
    }
    class IMPL {
        +std::ifstream _stream
        +std::string _path
        +IMPL()
        +IMPL(const std::string& path)
    }
    BinaryStream --> IMPل : "contains via XS::PIMPL::Object"
    IMPL --> std_ifstream : "manages"
```
*(Sources: [DCE/include/DCE/BinaryStream.hpp:40-41](), [DCE/source/BinaryStream.cpp:39-51]() )*

---

## Typed Binary Reading Interface

`BinaryStream` exposes typed accessors for primitive integer and character types, allowing parsers to read fixed-width fields directly into native variables without manual casting or buffer management.

### Primitive and Endian-Specific Reads
- **Unsigned and Signed Primitives**: Methods such as `ReadUnsignedChar`, `ReadSignedChar`, `ReadUnsignedShort`, `ReadSignedShort`, `ReadUnsignedInteger`, `ReadSignedInteger`, `ReadUnsignedLong`, and `ReadSignedLong` read standard-width integers directly from the underlying stream [DCE/include/DCE/BinaryStream.hpp:49-66].
- **Endianness Conversion**: To correctly interpret multi-byte architectures within dyld caches and Mach-O files, explicit endianness readers are provided:
  - `ReadBigEndianUnsignedShort` / `ReadLittleEndianUnsignedShort` [DCE/include/DCE/BinaryStream.hpp:54-55]
  - `ReadBigEndianUnsignedInteger` / `ReadLittleEndianUnsignedInteger` [DCE/include/DCE/BinaryStream.hpp:59-60]
  - `ReadBigEndianUnsignedLong` / `ReadLittleEndianUnsignedLong` [DCE/include/DCE/BinaryStream.hpp:64-65]

```mermaid
graph TD
    A["BinaryStream::ReadBigEndianUnsignedInteger"] --> B["Read 4 raw bytes into uint8_t c[4]"]
    B --> C["Cast bytes to uint32_t n1, n2, n3, n4"]
    C --> D["Combine via bitwise shifts: (n1 << 24) | (n2 << 16) | (n3 << 8) | n4"]
    D --> E["Return uint32_t value"]
```
*(Sources: [DCE/include/DCE/BinaryStream.hpp:59-60](), [DCE/source/BinaryStream.cpp:176-203]() )*

### Specialized Readers
- **Fixed-Point Numbers**: `ReadBigEndianFixedPoint` and `ReadLittleEndianFixedPoint` parse fixed-point numeric representations given specified integer and fractional bit lengths [DCE/include/DCE/BinaryStream.hpp:67-68].
- **Strings**: `ReadNULLTerminatedString` reads sequential characters from the stream until a null terminator (`\0`) is encountered [DCE/include/DCE/BinaryStream.hpp:70].

---

## Stream Control and Seeking Utilities

To navigate binary structures and inspect parser error states, `BinaryStream` forwards and adapts standard `std::istream` operations.

### Stream State and Position Queries
- `IsGood`, `IsEOF`, `IsFail`, and `IsBad` expose the underlying stream error and status flags [DCE/include/DCE/BinaryStream.hpp:72-75].
- `TellG` returns the current get pointer position as a `std::streampos` [DCE/include/DCE/BinaryStream.hpp:81].
- `GCount` returns the number of characters extracted by the last unformatted input operation [DCE/include/DCE/BinaryStream.hpp:84].

### Navigation and Buffering
- `SeekG(std::streampos pos)` and `SeekG(std::streamoff off, std::ios_base::seekdir dir)` position the input pointer [DCE/include/DCE/BinaryStream.hpp:97-98].
- `Peek`, `Get`, `Sync`, `PutBack`, and `Unget` provide fine-grained character-level stream manipulation [DCE/include/DCE/BinaryStream.hpp:77-80, 95-96].
- `Read`, `ReadSome`, and overloaded `Get` variants handle block data transfers into character buffers [DCE/include/DCE/BinaryStream.hpp:83-94].

*(Sources: [DCE/include/DCE/BinaryStream.hpp:72-98](), [DCE/source/BinaryStream.cpp:62-248]() )*

---

# Page: Image Extraction and __LINKEDIT Reconstruction

# Image Extraction and __LINKEDIT Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/CacheFile.hpp](DCE/include/DCE/CacheFile.hpp)
- [DCE/source/CacheFile.cpp](DCE/source/CacheFile.cpp)
- [DCE/source/MachO/Commands/SegmentCommand.cpp](DCE/source/MachO/Commands/SegmentCommand.cpp)
- [DCE/source/MachO/Commands/SegmentCommand64.cpp](DCE/source/MachO/Commands/SegmentCommand64.cpp)

</details>



## Purpose and Scope
This section covers the core extraction engine responsible for materializing individual Mach-O binaries from a parsed dynamic linker (`dyld`) shared cache file. It details how the library computes slice sizes, processes duplicate output policies via the `ExtractDuplicateHandling` enum, drives both single and batch extractions through `CacheFile::ExtractImage` and `CacheFile::ExtractAll`, and reconstructs the monolithic `__LINKEDIT` segments [DCE/include/DCE/CacheFile.hpp:48-77]().

Sources: [DCE/include/DCE/CacheFile.hpp:48-77]()

---

## Duplicate-Handling Policy Enum
When extracting images to disk, potential collisions may occur if an output file already exists at the target path. The library defines an enumeration `ExtractDuplicateHandling` within the `CacheFile` class to govern policy decisions through a callback interface [DCE/include/DCE/CacheFile.hpp:48-54]().

*   `ExtractDuplicateHandlingStop`: Halts the extraction process immediately upon encountering an existing file.
*   `ExtractDuplicateHandlingSkip`: Bypasses the conflicting file and continues extraction with subsequent images.
*   `ExtractDuplicateHandlingOverwrite`: Overwrites the existing file on disk with the newly extracted image slice.

```cpp
typedef enum
{
    ExtractDuplicateHandlingStop      = 0,
    ExtractDuplicateHandlingSkip      = 1,
    ExtractDuplicateHandlingOverwrite = 2
}
ExtractDuplicateHandling;
```

Sources: [DCE/include/DCE/CacheFile.hpp:48-54]()

---

## Extraction Control: `ExtractImage` and `ExtractAll`
The public interface provides two primary extraction entry points on `CacheFile`:

1.  `CacheFile::ExtractImage`: Locates a specific image matching `imagePath`, resolves its associated `ImageInfo` and `MachO::File` structures, and writes it to `outDirPath` using the provided `duplicateHandler` callback [DCE/include/DCE/CacheFile.hpp:75]().
2.  `CacheFile::ExtractAll`: Iterates over all parsed images contained within the shared cache and invokes extraction for each one [DCE/include/DCE/CacheFile.hpp:76]().

### Extraction Workflow Data Flow

```mermaid
graph TD
    A["CacheFile::ExtractAll"] -->|Iterates over image list| B["CacheFile::ExtractImage"]
    B -->|Searches imagePath| C["CacheFile::GetImageInfos"]
    C -->|Matches ImageInfo| D["IMPL::SaveMachOFile"]
    D -->|Applies Policy| E["ExtractDuplicateHandling Callback"]
    E -->|Stop / Skip / Overwrite| F[Disk Output]

    sub:CacheFile::ExtractAll[CacheFile::ExtractAll]
    sub:CacheFile::ExtractImage[CacheFile::ExtractImage]
    sub:IMPL::SaveMachOFile[IMPL::SaveMachOFile]
```
Sources: [DCE/include/DCE/CacheFile.hpp:75-76](), [DCE/source/CacheFile.cpp:158-211]()

---

## Slice Size Computation and Offset Mapping
Because a `dyld` shared cache packs numerous libraries into a single continuous address space, individual Mach-O binaries do not possess standard standalone file offsets for all segments. `CacheFile` utilizes `MappingInfo` and `ImageInfo` structures to determine slice bounds. 

When `IMPL::SaveMachOFile` executes, it calculates the file offsets for each load command by mapping virtual memory addresses (`vmAddress`) to cache file offsets. For segments residing inside the shared cache, headers, load commands, and section data must be relocated or read directly from the appropriate shared cache mapping region.

### Slice Mapping Architecture

```mermaid
graph TD
    A["BinaryStream"] -->|Reads cache regions| B["CacheFile::ParseMachOFiles"]
    B -->|Extracts headers & commands| C["MachO::File"]
    C -->|Calculates slice boundaries| D["IMPL::SaveMachOFile"]
    D -->|Writes segment data| E["SegmentCommand::Read"]
    D -->|Writes segment 64 data| F["SegmentCommand64::Read"]

    sub:CacheFile::ParseMachOFiles[CacheFile::ParseMachOFiles]
    sub:IMPL::SaveMachOFile[IMPL::SaveMachOFile]
    sub:SegmentCommand::Read[SegmentCommand::Read]
    sub:SegmentCommand64::Read[SegmentCommand64::Read]
```
Sources: [DCE/source/CacheFile.cpp:59-61](), [DCE/source/MachO/Commands/SegmentCommand.cpp:74-105](), [DCE/source/MachO/Commands/SegmentCommand64.cpp:74-105]()

---

## `__LINKEDIT` Reconstruction
In a standard `dyld` shared cache, the `__LINKEDIT` segments of all constituent libraries are stripped or coalesced into a single global region to save space and optimize load times. When extracting a standalone Mach-O file, a raw copy would have invalid or broken `__LINKEDIT` offsets (such as symbol tables, string tables, and code signatures).

To produce a valid, independently loadable MachO binary, the extraction engine reconstructs the `__LINKEDIT` segment by:
*   Parsing segment definitions via `SegmentCommand` [DCE/source/MachO/Commands/SegmentCommand.cpp:74-105]() and `SegmentCommand64` [DCE/source/MachO/Commands/SegmentCommand64.cpp:74-105]().
*   Adjusting file offsets (`_fileOffset`) and file sizes (`_fileSize`) to point to the correct sub-ranges within the extracted image buffer.
*   Ensuring symbol tables (`LC_SYMTAB`) and dynamic link-edit information (`LC_DYLD_INFO`) point to valid byte offsets within the newly bounded file.

Sources: [DCE/source/MachO/Commands/SegmentCommand.cpp:74-105](), [DCE/source/MachO/Commands/SegmentCommand64.cpp:74-105]()

---

# Page: Mach-O Parsing Subsystem

# Mach-O Parsing Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/MachO/File.hpp](DCE/include/DCE/MachO/File.hpp)
- [DCE/include/DCE/MachO/Header.hpp](DCE/include/DCE/MachO/Header.hpp)
- [DCE/include/DCE/MachO/LoadCommand.hpp](DCE/include/DCE/MachO/LoadCommand.hpp)

</details>



## Purpose and Scope

The Mach-O Parsing Subsystem is responsible for interpreting individual Mach-O binaries extracted from the dynamic loader shared cache. It provides an object-oriented C++ abstraction layer over raw binary data, exposing classes for file structures, headers, and polymorphic load commands. 

This is a parent page providing a high-level overview of the core Mach-O abstractions (`MachO::File`, `MachO::Header`, and `MachO::LoadCommand`). For deep technical details regarding specific command implementations, see the [Load Command Catalog](#2.2.1).

---

## Core Abstractions

The subsystem is structured around three primary classes under the `DCE::MachO` namespace, all leveraging the PIMPL (Pointer to IMPLementation) idiom via `XS::PIMPL::Object`.

### MachO::File

`DCE::MachO::File` represents a complete Mach-O binary file or shared cache slice [DCE/include/DCE/MachO/File.hpp:47-57](). It coordinates the parsing sequence by reading the binary header and iterating through the sequential load commands defined within the stream [DCE/include/DCE/MachO/File.hpp:53-56]().

### MachO::Header

`DCE::MachO::Header` models the fixed-size Mach-O header (`mach_header` or `mach_header_64`) [DCE/include/DCE/MachO/Header.hpp:43-61](). It provides methods to inspect architecture bitness (`Is32Bits`, `Is64Bits`), CPU types, file types, and metadata regarding the load commands block [DCE/include/DCE/MachO/Header.hpp:51-60]().

### MachO::LoadCommand

`DCE::MachO::LoadCommand` serves as the base class for all Mach-O load commands [DCE/include/DCE/MachO/LoadCommand.hpp:45-57](). It features a factory method (`FromStream`) that instantiates concrete command subclasses based on command identifiers, alongside virtual methods for parsing and metadata retrieval [DCE/include/DCE/MachO/LoadCommand.hpp:51-56]().

Sources:
- `DCE/include/DCE/MachO/File.hpp` [DCE/include/DCE/MachO/File.hpp:1-61]()
- `DCE/include/DCE/MachO/Header.hpp` [DCE/include/DCE/MachO/Header.hpp:1-65]()
- `DCE/include/DCE/MachO/LoadCommand.hpp` [DCE/include/DCE/MachO/LoadCommand.hpp:1-61]()

---

## Subsystem Architecture

The following diagram illustrates the structural relationships between the core classes of the Mach-O parsing subsystem and their utility dependencies.

Diagram: Mach-O Core Class Hierarchy
```mermaid
classDiagram
    class File {
        +bool Read(BinaryStream &stream)
        +Header GetHeader() const
        +vector~shared_ptr~LoadCommand~~ GetLoadCommands() const
    }
    class Header {
        +bool Read(BinaryStream &stream)
        +bool Is32Bits() const
        +bool Is64Bits() const
        +uint32_t GetMagic() const
        +uint32_t GetCPUType() const
        +uint32_t GetCPUSubType() const
        +uint32_t GetFileType() const
        +uint32_t GetCommandsCount() const
        +uint32_t GetCommandsSize() const
        +uint32_t GetFlags() const
    }
    class LoadCommand {
        +static shared_ptr~LoadCommand~ FromStream(const Header &header, BinaryStream &stream)
        +virtual bool Read(const Header &header, BinaryStream &stream)
        +virtual uint32_t GetCommand() const
        +virtual uint32_t GetCommandSize() const
    }

    File --> Header : "contains"
    File --> LoadCommand : "owns multiple"
    LoadCommand --> Header : "references"
```
Sources:
- `DCE/include/DCE/MachO/File.hpp` [DCE/include/DCE/MachO/File.hpp:47-57]()
- `DCE/include/DCE/MachO/Header.hpp` [DCE/include/DCE/MachO/Header.hpp:43-61]()
- `DCE/include/DCE/MachO/LoadCommand.hpp` [DCE/include/DCE/MachO/LoadCommand.hpp:45-57]()

---

## Parsing Sequence Flow

When a binary stream is evaluated, `MachO::File` orchestrates the parsing of headers followed by streaming and factory-based instantiation of load commands.

Diagram: Mach-O Parsing Flow
```mermaid
sequenceDiagram
    participant BinaryStream as "BinaryStream"
    participant MachOFile as "MachO::File"
    participant MachOHeader as "MachO::Header"
    participant LoadCommand as "MachO::LoadCommand"

    MachOFile->>MachOHeader: Read(stream)
    MachOHeader-->>MachOFile: Header parsed
    loop For each command count
        MachOFile->>LoadCommand: FromStream(header, stream)
        LoadCommand->>BinaryStream: Read command bytes
        LoadCommand-->>MachOFile: Concrete LoadCommand instance
    end
```
Sources:
- `DCE/include/DCE/MachO/File.hpp` [DCE/include/DCE/MachO/File.hpp:53-53]()
- `DCE/include/DCE/MachO/Header.hpp` [DCE/include/DCE/MachO/Header.hpp:49-49]()
- `DCE/include/DCE/MachO/LoadCommand.hpp` [DCE/include/DCE/MachO/LoadCommand.hpp:51-51]()

---

## Load Command Catalog

For detailed information on concrete load command subclasses (such as segment commands, symbol tables, dylibs, encryption info, and thread commands), see [Load Command Catalog](#2.2.1).

Sources:
- `DCE/include/DCE/MachO/LoadCommand.hpp` [DCE/include/DCE/MachO/LoadCommand.hpp:45-57]()

---

# Page: Load Command Catalog

# Load Command Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/MachO/Commands/DyLibCommand.hpp](DCE/include/DCE/MachO/Commands/DyLibCommand.hpp)
- [DCE/include/DCE/MachO/Commands/DyldInfoCommand.hpp](DCE/include/DCE/MachO/Commands/DyldInfoCommand.hpp)
- [DCE/include/DCE/MachO/Commands/SegmentCommand.hpp](DCE/include/DCE/MachO/Commands/SegmentCommand.hpp)
- [DCE/include/DCE/MachO/Commands/SegmentCommand64.hpp](DCE/include/DCE/MachO/Commands/SegmentCommand64.hpp)
- [DCE/include/DCE/MachO/Commands/SymTabCommand.hpp](DCE/include/DCE/MachO/Commands/SymTabCommand.hpp)
- [DCE/include/DCE/MachO/Commands/UUIDCommand.hpp](DCE/include/DCE/MachO/Commands/UUIDCommand.hpp)
- [DCE/include/DCE/MachO/Commands/VersionMinCommand.hpp](DCE/include/DCE/MachO/Commands/VersionMinCommand.hpp)
- [DCE/source/MachO/Commands/SymTabCommand.cpp](DCE/source/MachO/Commands/SymTabCommand.cpp)
- [DCE/source/MachO/Commands/ThreadCommand.cpp](DCE/source/MachO/Commands/ThreadCommand.cpp)

</details>



## Purpose and Scope

The `MachO::Commands` subsystem is responsible for parsing, storing, and exposing the data structures associated with individual Mach-O load commands (`LC_*`) encountered within Mach-O headers. Located within `DCE Core Library`, each load command is modeled as a dedicated C++ class inheriting from the abstract base class `LoadCommand` and employing the `XS::PIMPL::Object` pattern for ABI stability and encapsulation.

Sources: `[DCE/include/DCE/MachO/Commands/SegmentCommand.hpp:38-44]`, `[DCE/include/DCE/MachO/Commands/SymTabCommand.hpp:38-44]()`

---

## Load Command Architecture and Class Hierarchy

Every command class extends `LoadCommand` and implements the virtual method `Read( const Header & header, BinaryStream & stream )` to parse its specific payload from a binary stream. Private members are sequestered inside a nested `IMPL` structure managed via `XS::PIMPL::Object`.

```mermaid
classDiagram
    direction TB
    class LoadCommand {
        <<abstract>>
        +Read(const Header & header, BinaryStream & stream)*
        +GetCommand() uint32_t*
        +GetCommandSize() uint32_t*
    }
    class SegmentCommand {
        +GetName() string
        +GetVMAddress() uint32_t
        +GetVMSize() uint32_t
        +GetFileOffset() uint32_t
        +GetFileSize() uint32_t
    }
    class SegmentCommand64 {
        +GetName() string
        +GetVMAddress() uint64_t
        +GetVMSize() uint64_t
        +GetFileOffset() uint64_t
        +GetFileSize() uint64_t
    }
    class SymTabCommand {
        +GetSymbolsOffset() uint32_t
        +GetSymbolsCount() uint32_t
        +GetStringsOffset() uint32_t
        +GetStringsSize() uint32_t
    }
    class DyLibCommand {
        <<class>>
    }
    class DyldInfoCommand {
        <<class>>
    }
    class UUIDCommand {
        <<class>>
    }
    class VersionMinCommand {
        <<class>>
    }
    class ThreadCommand {
        <<class>>
    }

    LoadCommand <|-- SegmentCommand : "inherits"
    LoadCommand <|-- SegmentCommand64 : "inherits"
    LoadCommand <|-- SymTabCommand : "inherits"
    LoadCommand <|-- DyLibCommand : "inherits"
    LoadCommand <|-- DyldInfoCommand : "inherits"
    LoadCommand <|-- UUIDCommand : "inherits"
    LoadCommand <|-- VersionMinCommand : "inherits"
    LoadCommand <|-- ThreadCommand : "inherits"
```

Sources: `[DCE/include/DCE/MachO/Commands/SegmentCommand.hpp:44-64]`, `[DCE/include/DCE/MachO/Commands/SegmentCommand64.hpp:44-64]`, `[DCE/include/DCE/MachO/Commands/SymTabCommand.hpp:44-58]`, `[DCE/include/DCE/MachO/Commands/DyLibCommand.hpp:44-49]`, `[DCE/include/DCE/MachO/Commands/DyldInfoCommand.hpp:44-50]`, `[DCE/include/DCE/MachO/Commands/UUIDCommand.hpp:44-50]`, `[DCE/include/DCE/MachO/Commands/VersionMinCommand.hpp:44-50]`, `[DCE/source/MachO/Commands/ThreadCommand.cpp:40-47]()`

---

## Segment Commands (`SegmentCommand` & `SegmentCommand64`)

Segment commands represent regions of virtual memory mapped from the Mach-O file. 

*   `SegmentCommand`: Handles 32-bit segment commands (`LC_SEGMENT`), exposing 32-bit virtual memory addresses (`uint32_t`) and file offsets `[DCE/include/DCE/MachO/Commands/SegmentCommand.hpp:44-64]()`.
*   `SegmentCommand64`: Handles 64-bit segment commands (`LC_SEGMENT_64`), exposing 64-bit virtual memory addresses (`uint64_t`) and file sizes `[DCE/include/DCE/MachO/Commands/SegmentCommand64.hpp:44-64]()`.

Both classes expose the segment name (`GetName`), virtual address bounds (`GetVMAddress`, `GetVMSize`), file mapping locations (`GetFileOffset`, `GetFileSize`), memory protection flags (`GetMaxProt`, `GetInitProt`), section counts (`GetSectionsCount`), and segment flags (`GetFlags`).

Sources: `[DCE/include/DCE/MachO/Commands/SegmentCommand.hpp:44-64]`, `[DCE/include/DCE/MachO/Commands/SegmentCommand64.hpp:44-64]()`

---

## Symbol Table Command (`SymTabCommand`)

The `SymTabCommand` class encapsulates the `LC_SYMTAB` load command, pointing to the image's symbol table and string table.

### Parsing Logic and Data Flow

```mermaid
sequenceDiagram
    participant BinaryStream as BinaryStream
    participant SymTabCommand as SymTabCommand
    participant IMPL as XS::PIMPL::Object::IMPL

    BinaryStream->>SymTabCommand: Read(header, stream)
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_command]
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_commandSize]
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_symbolsOffset]
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_symbolsCount]
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_stringsOffset]
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_stringsSize]
    SymTabCommand->>BinaryStream: SeekG(_commandSize - 24, cur)
    SymTabCommand->>IMPL: Store values
```

Sources: `[DCE/include/DCE/MachO/Commands/SymTabCommand.hpp:44-58]`, `[DCE/source/MachO/Commands/SymTabCommand.cpp:69-93]()`

---

## Additional Load Command Subclasses

The catalog also provides lightweight or placeholder implementations for other essential command types:

| Class Name | Header Path | Role / Associated Mach-O Command |
| :--- | :--- | :--- |
| `DyLibCommand` | `[DCE/include/DCE/MachO/Commands/DyLibCommand.hpp:31-54]()` | Represents dynamic library dependency commands (`LC_LOAD_DYLIB`, `LC_ID_DYLIB`, etc.). |
| `DyldInfoCommand` | `[DCE/include/DCE/MachO/Commands/DyldInfoCommand.hpp:31-54]()` | Represents dynamic linker information (`LC_DYLD_INFO`, `LC_DYLD_INFO_ONLY`). |
| `UUIDCommand` | `[DCE/include/DCE/MachO/Commands/UUIDCommand.hpp:31-54]()` | Represents the 128-bit unique identifier command (`LC_UUID`). |
| `VersionMinCommand` | `[DCE/include/DCE/MachO/Commands/VersionMinCommand.hpp:31-54]()` | Represents minimum OS version requirements (`LC_VERSION_MIN_MACOSX`, etc.). |
| `ThreadCommand` | `[DCE/source/MachO/Commands/ThreadCommand.cpp:30-71]()` | Represents thread and execution state commands (`LC_THREAD`, `LC_UNIXTHREAD`). |

Sources: `[DCE/include/DCE/MachO/Commands/DyLibCommand.hpp:31-54]`, `[DCE/include/DCE/MachO/Commands/DyldInfoCommand.hpp:31-54]`, `[DCE/include/DCE/MachO/Commands/UUIDCommand.hpp:31-54]`, `[DCE/include/DCE/MachO/Commands/VersionMinCommand.hpp:31-54]`, `[DCE/source/MachO/Commands/ThreadCommand.cpp:30-71]()`

---

# Page: Objective-C Bridge Layer

# Objective-C Bridge Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/Objective-C/DCECacheFile.h](DCE/include/DCE/Objective-C/DCECacheFile.h)
- [DCE/include/DCE/Objective-C/DCEImageInfo.h](DCE/include/DCE/Objective-C/DCEImageInfo.h)
- [DCE/include/DCE/Objective-C/DCEMachOFile.h](DCE/include/DCE/Objective-C/DCEMachOFile.h)
- [DCE/include/DCE/Objective-C/DCEMappingInfo.h](DCE/include/DCE/Objective-C/DCEMappingInfo.h)
- [DCE/source/Objective-C/DCECacheFile.mm](DCE/source/Objective-C/DCECacheFile.mm)
- [DCE/source/Objective-C/DCEImageInfo.mm](DCE/source/Objective-C/DCEImageInfo.mm)
- [DCE/source/Objective-C/DCEMachOFile.mm](DCE/source/Objective-C/DCEMachOFile.mm)
- [DCE/source/Objective-C/DCEMappingInfo.mm](DCE/source/Objective-C/DCEMappingInfo.mm)

</details>



## Purpose and Scope
The Objective-C bridge layer provides a clean, idiomatic Cocoa/Objective-C interface over the underlying C++ parsing and extraction engine (`libDCE.a`). It enables macOS applications and GUI components (such as `DCE-GUI`) to interact with cache files, image info structures, mapping info, and Mach-O files without directly managing C++ memory or C++ standard library types. This layer handles object life-cycle bridging via internal pointer fields, thread-safe access using `@synchronized`, and block-to-lambda translation for file extraction duplicate handlers.

Sources: `[DCE/include/DCE/Objective-C/DCECacheFile.h:25-76]`, `[DCE/source/Objective-C/DCECacheFile.mm:30-43]()`

---

## Objective-C Wrapper Architecture
The bridge layer consists of four core Objective-C classes, each wrapping a corresponding C++ class via private implementation variables (`PIMPL`-like pattern at the Objective-C level).

*   `DCECacheFile`: Wraps `DCE::CacheFile` `[DCE/source/Objective-C/DCECacheFile.mm:35-38]()`. Manages cache-level properties (`exists`, `isValid`, `path`, `version`, `architecture`), collections of image/mapping/Mach-O metadata, and image extraction operations `[DCE/include/DCE/Objective-C/DCECacheFile.h:52-74]`.
*   `DCEImageInfo`: Wraps `DCE::ImageInfo` `[DCE/source/Objective-C/DCEImageInfo.mm:34-37]()`. Exposes image attributes like `address`, `modificationTime`, `inode`, `path`, and computed `modificationDate` `[DCE/include/DCE/Objective-C/DCEImageInfo.h:39-45]`.
*   `DCEMappingInfo`: Wraps `DCE::MappingInfo` `[DCE/source/Objective-C/DCEMappingInfo.mm:34-37]()`.
*   `DCEMachOFile`: Wraps `DCE::MachO::File` `[DCE/source/Objective-C/DCEMachOFile.mm:34-37]()`.

```mermaid
graph TD
    subgraph "Natural Language Space: Cocoa Client"
        Client["Cocoa Client / DCE-GUI"]
    end

    subgraph "Code Entity Space: Objective-C Bridge"
        DCECacheFile["DCECacheFile"]
        DCEImageInfo["DCEImageInfo"]
        DCEMappingInfo["DCEMappingInfo"]
        DCEMachOFile["DCEMachOFile"]
    end

    subgraph "Code Entity Space: C++ Core Engine"
        CPP_CacheFile["DCE::CacheFile"]
        CPP_ImageInfo["DCE::ImageInfo"]
        CPP_MappingInfo["DCE::MappingInfo"]
        CPP_MachOFile["DCE::MachO::File"]
    end

    Client --> DCECacheFile
    DCECacheFile -->|"_file"| CPP_CacheFile
    DCECacheFile -->|"imageInfos"| DCEImageInfo
    DCECacheFile -->|"mappingInfos"| DCEMappingInfo
    DCECacheFile -->|"machOFiles"| DCEMachOFile
    DCEImageInfo -->|"_info"| CPP_ImageInfo
    DCEMappingInfo -->|"_info"| CPP_MappingInfo
    DCEMachOFile -->|"_file"| CPP_MachOFile

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[DCE/include/DCE/Objective-C/DCECacheFile.h:52-74]`, `[DCE/include/DCE/Objective-C/DCEImageInfo.h:39-51]`, `[DCE/include/DCE/Objective-C/DCEMappingInfo.h:39-46]`, `[DCE/include/DCE/Objective-C/DCEMachOFile.h:39-46]`, `[DCE/source/Objective-C/DCECacheFile.mm:35-38]`, `[DCE/source/Objective-C/DCEImageInfo.mm:34-37]`, `[DCE/source/Objective-C/DCEMappingInfo.mm:34-37]`, `[DCE/source/Objective-C/DCEMachOFile.mm:34-37]()`

---

## Thread Safety and `@synchronized` Access
Because Objective-C objects can be queried across multiple concurrent threads in UI applications, `DCECacheFile` and `DCEImageInfo` protect all underlying C++ calls using `@synchronized( self )` blocks. This guarantees thread-safe property evaluations and prevents data races on the underlying C++ class instances.

```objective-c
- ( BOOL )exists
{
    @synchronized( self )
    {
        return _file.Exists();
    }
}
```

Similarly, property getters on `DCEImageInfo` wrap C++ calls inside synchronization blocks:

```objective-c
- ( uint64_t )address
{
    @synchronized( self )
    {
        return _info.GetAddress();
    }
}
```

Sources: `[DCE/source/Objective-C/DCECacheFile.mm:68-74]`, `[DCE/source/Objective-C/DCEImageInfo.mm:55-61]()`

---

## Block-to-Lambda Bridging
To support extraction duplicate handling in Objective-C while utilizing the C++ extraction methods (`DCE::CacheFile::ExtractImage` and `DCE::CacheFile::ExtractAll`), the bridge layer defines `DCECacheFileExtractDuplicateHandler` blocks and translates them into standard C++ lambdas.

The duplicate handling enum defines three strategies:
*   `DCECacheFileExtractDuplicateHandlingStop` (`0`)
*   `DCECacheFileExtractDuplicateHandlingSkip` (`1`)
*   `DCECacheFileExtractDuplicateHandlingOverwrite` (`2`)

```mermaid
graph TD
    subgraph "Natural Language Space: Extraction Call"
        ExtCall["extractImage:toDirectory:duplicateHandler:"]
    end

    subgraph "Code Entity Space: Objective-C Block"
        Block["DCECacheFileExtractDuplicateHandler block"]
    end

    subgraph "Code Entity Space: C++ Lambda Bridge"
        Lambda["C++ Lambda capture [ = ]"]
        CPP_Extract["DCE::CacheFile::ExtractImage"]
    end

    ExtCall -->|passes block| Lambda
    Lambda -->|"converts std::string to NSString"| Block
    Block -->|"returns DCECacheFileExtractDuplicateHandling"| Lambda
    Lambda -->|"maps to DCE::CacheFile::ExtractDuplicateHandling"| CPP_Extract

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

The implementation converts `std::string` paths into `NSString` instances, invokes the Objective-C block, and maps the returned `DCECacheFileExtractDuplicateHandling` value back to `DCE::CacheFile::ExtractDuplicateHandling`:

```objective-c
- ( BOOL )extractImage: ( NSString * )path toDirectory: ( NSString * )outDir duplicateHandler: ( DCECacheFileExtractDuplicateHandler )handler
{
    if( handler == nullptr )
    {
        return NO;
    }
    
    return _file.ExtractImage
    (
        path.UTF8String,
        outDir.UTF8String,
        [ = ]( const std::string & s1, const std::string & s2 )
        {
            DCECacheFileExtractDuplicateHandling res;
            NSString                           * ns1 = [ NSString stringWithUTF8String: s1.c_str() ];
            NSString                           * ns2 = [ NSString stringWithUTF8String: s2.c_str() ];

            if( ns1 == nil || ns2 == nil )
            {
                return DCE::CacheFile::ExtractDuplicateHandlingStop;
            }

            res = handler( ns1, ns2 );
        
            if( res == DCECacheFileExtractDuplicateHandlingSkip )
            {
                return DCE::CacheFile::ExtractDuplicateHandlingSkip;
            }
            else if( res == DCECacheFileExtractDuplicateHandlingOverwrite )
            {
                return DCE::CacheFile::ExtractDuplicateHandlingOverwrite;
            }
            
            return DCE::CacheFile::ExtractDuplicateHandlingStop;
        }
    );
}
```

Sources: `[DCE/include/DCE/Objective-C/DCECacheFile.h:42-50]`, `[DCE/source/Objective-C/DCECacheFile.mm:217-253]()`

---

# Page: Command-Line Tool

# Command-Line Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyld_cache_extract/Arguments.cpp](dyld_cache_extract/Arguments.cpp)
- [dyld_cache_extract/main.cpp](dyld_cache_extract/main.cpp)

</details>



The `dyld_cache_extract` command-line tool provides a native terminal interface for inspecting and extracting libraries from macOS dynamic linker shared cache (`dyld_shared_cache`) files. Acting as a thin wrapper around the `libDCE.a` core engine, the command-line utility delegates all binary parsing and extraction logic to `DCE::CacheFile` [dyld_cache_extract/main.cpp:31] while managing argument parsing and command dispatching locally.

For detailed information on specific subsystems, refer to the child pages:
- [Argument Parsing](#3.1) — Details on the `Arguments` class PIMPL implementation and CLI flag grammar.
- [Main Execution Flow](#3.2) — Details on validation, info printing via `operator<<`, extraction branching, and process exit codes.

---

## Architecture Overview

The command-line binary is built from two primary source units: `main.cpp` [dyld_cache_extract/main.cpp:25-28], which controls the entry point and execution branching, and `Arguments.cpp` [dyld_cache_extract/Arguments.cpp:25-28], which encapsulates command-line flag parsing.

```mermaid
graph TD
    subgraph "CLI Entity Space"
        A["main()"] --> B["Arguments"]
        A --> C["DCE::CacheFile"]
        B --> D["_showUsage"]
        B --> E["_printInfo"]
        B --> F["_extract"]
        C --> G["ExtractImage()"]
        C --> H["ExtractAll()"]
    end
    
    subgraph "Natural Language Space"
        CLI["CLI Entry Point"] --> ArgParse["Argument Parser"]
        CLI --> Engine["Shared Cache Engine"]
        ArgParse --> Flags["Flag Validation"]
        Engine --> Extract["Extraction Logic"]
    end

    A -.-> CLI
    B -.-> ArgParse
    C -.-> Engine

    Sources: [dyld_cache_extract/main.cpp:35-90](), [dyld_cache_extract/Arguments.cpp:37-182]()
```

Sources: [dyld_cache_extract/main.cpp:35-90](), [dyld_cache_extract/Arguments.cpp:37-182]()

---

## Core Components and Child Links

The command-line executable initializes by constructing an `Arguments` instance from `argc` and `argv` [dyld_cache_extract/main.cpp:37], then validates and processes the requested command [dyld_cache_extract/main.cpp:40-87].

### Argument Parsing

Argument validation is managed by the `Arguments` class, which hides its internal state using the PIMPL pattern (`XS::PIMPL::Object<Arguments>::IMPL`) [dyld_cache_extract/Arguments.cpp:37-55]. It recognizes operations such as `--help`, `--info`, `--extract`, and `--extract-all` [dyld_cache_extract/Arguments.cpp:122-175].

For full implementation details, see [Argument Parsing](#3.1).

Sources: [dyld_cache_extract/Arguments.cpp:37-196]()

### Execution Flow and Dispatch

Once arguments are parsed, `main()` checks file existence [dyld_cache_extract/main.cpp:49] and validity [dyld_cache_extract/main.cpp:56] using `DCE::CacheFile`. Depending on the flags set, it either prints metadata using the stream insertion operator `operator<<` [dyld_cache_extract/main.cpp:65] or invokes shared cache extraction routines [dyld_cache_extract/main.cpp:69-86].

```mermaid
graph TD
    Start["main(argc, argv)"] --> InitArgs["Arguments args(argc, argv)"]
    InitArgs --> CheckUsage{"args.ShowUsage()"}
    CheckUsage -- Yes --> PrintU["PrintUsage()"] --> Exit0["return 0"]
    CheckUsage -- No --> InitFile["DCE::CacheFile file(args.GetCacheFile())"]
    InitFile --> CheckExists{"file.Exists()"}
    CheckExists -- False --> Err1["Stderr: cannot open file"] --> ExitErr["return -1"]
    CheckExists -- True --> CheckValid{"file.IsValid()"}
    CheckValid -- False --> Err2["Stderr: invalid cache file"] --> ExitErr
    CheckValid -- True --> CheckAction{"args.PrintInfo()"}
    CheckAction -- True --> PrintInfo["std::cout << file"] --> Exit0
    CheckAction -- False --> CheckExtract{"args.Extract()"}
    CheckExtract -- True --> CheckLib{"args.GetLibraryName().length() > 0"}
    CheckLib -- True --> ExtImg["file.ExtractImage(...)"] --> ExitResult["Return Status"]
    CheckLib -- False --> ExtAll["file.ExtractAll(...)"] --> ExitResult

    Sources: [dyld_cache_extract/main.cpp:35-90]()
```

For full implementation details, see [Main Execution Flow](#3.2).

Sources: [dyld_cache_extract/main.cpp:35-90]()

---

# Page: Argument Parsing

# Argument Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyld_cache_extract/Arguments.cpp](dyld_cache_extract/Arguments.cpp)
- [dyld_cache_extract/main.cpp](dyld_cache_extract/main.cpp)

</details>



## Purpose and Scope

This leaf page details the command-line argument parsing subsystem of the `dyld_cache_extract` CLI tool. It covers the `Arguments` class, its Private Implementation (`PIMPL`) pattern architecture using the `XS::PIMPL` framework, and the exact grammar and index mappings used to parse command-line flags (`[dyld_cache_extract/Arguments.cpp:37-182]()`).

Sources: `[dyld_cache_extract/Arguments.cpp:37-182]()`, `[dyld_cache_extract/main.cpp:35-90]()`

---

## `Arguments` PIMPL Architecture

The `Arguments` class wraps command-line arguments (`argc`, `argv`) and exposes a clean public C++ interface while delegating all mutable state and parsing logic to a private `IMPL` inner class (`[dyld_cache_extract/Arguments.cpp:37-55]`).

```
+-------------------------------------------------------------                         +
| Public Interface: Arguments                                                          |
| - Arguments(int argc, const char **argv)                                             |
| - bool ShowUsage() const                                                             |
| - bool PrintInfo() const                                                             |
| - bool Extract() const                                                               |
| - std::string GetCacheFile() const                                                   |
| - std::string GetOutputDirectory() const                                             |
| - std::string GetLibraryName() const                                                 |
+-------------------------------------------------------------                         +
                                         |
                                         | owns via XS::PIMPL::Object<Arguments>
                                         v
+--------------------------------------------------------------------------------------+
| Private Implementation: XS::PIMPL::Object<Arguments>::IMPL                           |
| - int _argc                                                                          |
| - const char **_argv                                                                 |
| - bool _showUsage                                                                    |
| - bool _printInfo                                                                    |
| - bool _extract                                                                      |
| - std::string _cacheFile                                                             |
| - std::string _outDir                                                                |
| - std::string _library                                                               |
+--------------------------------------------------------------------------------------+
```

### Public API and Getters

The public methods of `Arguments` act as transparent getters forwarding calls directly to `this->impl` (`[dyld_cache_extract/Arguments.cpp:70-98]()`):

* `Arguments::ShowUsage()`: Returns `true` if usage information should be printed (`[dyld_cache_extract/Arguments.cpp:70-73]()`).
* `Arguments::PrintInfo()`: Returns `true` if `--info` was specified with a valid target (`[dyld_cache_extract/Arguments.cpp:75-78]()`).
* `Arguments::Extract()`: Returns `true` if `--extract` or `--extract-all` was specified (`[dyld_cache_extract/Arguments.cpp:80-83]()`).
* `Arguments::GetCacheFile()`: Returns the target `dyld_shared_cache` file path (`[dyld_cache_extract/Arguments.cpp:85-88]()`).
* `Arguments::GetOutputDirectory()`: Returns the destination directory for extractions (`[dyld_cache_extract/Arguments.cpp:90-93]()`).
* `Arguments::GetLibraryName()`: Returns the specific image name when extracting a single library (`[dyld_cache_extract/Arguments.cpp:95-98]()`).

Sources: `[dyld_cache_extract/Arguments.cpp:37-98]()`

---

## Supported Flag Grammar and Parsing Logic

The constructor `XS::PIMPL::Object<Arguments>::IMPL::IMPL(int argc, const char **argv)` iterates through the argument vector sequentially to recognize supported command flags (`[dyld_cache_extract/Arguments.cpp:108-176]()`). If no valid operational flag is recognized, `_showUsage` defaults to `true` (`[dyld_cache_extract/Arguments.cpp:103-106]`, `[dyld_cache_extract/Arguments.cpp:178-181]`).

### Flag Grammar Specification

| Flag | Argument Requirements | IMPL State Updates | Source Line Reference |
| :--- | :--- | :--- | :--- |
| `--help` | None | `_showUsage = true` | `[dyld_cache_extract/Arguments.cpp:122-127]()` |
| `--info` | `[PATH]` | `_cacheFile = argv[i + 1]`, `_printInfo = true` | `[dyld_cache_extract/Arguments.cpp:129-142]()` |
| `--extract-all` | `[PATH]` `[OUT_DIR]` | `_cacheFile = argv[i + 1]`, `_outDir = argv[i + 2]`, `_extract = true` | `[dyld_cache_extract/Arguments.cpp:144-158]()` |
| `--extract` | `[LIB]` `[PATH]` `[OUT_DIR]` | `_library = argv[i + 2]`, `_cacheFile = argv[i + 1]`, `_outDir = argv[i + 3]`, `_extract = true` | `[dyld_cache_extract/Arguments.cpp:160-175]()` |

### Parsing Flow Diagram

```mermaid
graph TD
    Start["main(argc, argv)"] --> Init["Arguments args(argc, argv)"]
    Init --> IMPLInit["IMPL::IMPL(int argc, const char **argv)"]
    IMPLInit --> Loop{"For each argv[i]"}
    
    Loop --> CheckHelp{"arg == \"--help\""}
    CheckHelp -- Yes --> SetHelp["_showUsage = true"] --> EndParse
    CheckHelp -- No --> CheckInfo{"arg == \"--info\""}
    
    CheckInfo -- Yes --> ParseInfo["_cacheFile = argv[i+1]<br/>_printInfo = true"] --> EndParse
    CheckInfo -- No --> CheckExtractAll{"arg == \"--extract-all\""}
    
    CheckExtractAll -- Yes --> ParseExtractAll["_cacheFile = argv[i+1]<br/>_outDir = argv[i+2]<br/>_extract = true"] --> EndParse
    CheckExtractAll -- No --> CheckExtract{"arg == \"--extract\""}
    
    CheckExtract -- Yes --> ParseExtract["_library = argv[i+2]<br/>_cacheFile = argv[i+1]<br/>_outDir = argv[i+3]<br/>_extract = true"] --> EndParse
    CheckExtract -- No --> Loop
    
    EndParse --> Validate{"_printInfo || _extract"}
    Validate -- False --> Fallback["_showUsage = true"]
    Validate -- True --> Finish["Ready"]
```

Sources: `[dyld_cache_extract/Arguments.cpp:108-182]()`

---

## Integration with Main Execution Flow

Once instantiated in `main`, the `Arguments` object governs control branching (`[dyld_cache_extract/main.cpp:37-87]()`). 

```mermaid
graph TD
    Main["main(int argc, const char *argv[])"] --> CreateArgs["Arguments args(argc, argv)"]
    CreateArgs --> CheckUsage{ "args.ShowUsage()" }
    
    CheckUsage -- True --> CallUsage["PrintUsage()"] --> Exit0["return 0"]
    CheckUsage -- False --> CheckInfo{ "args.PrintInfo()" }
    
    CheckInfo -- True --> InitCache1["DCE::CacheFile file(args.GetCacheFile())"] --> PrintInfo["std::cout << file"]
    CheckInfo -- False --> CheckExtract{ "args.Extract()" }
    
    CheckExtract -- True --> CheckLib{ "args.GetLibraryName().length() > 0" }
    CheckLib -- Yes --> ExtractImage["file.ExtractImage(...)"]
    CheckLib -- No --> ExtractAll["file.ExtractAll(...)"]
```

Sources: `[dyld_cache_extract/main.cpp:35-87]`, `[dyld_cache_extract/Arguments.cpp:64-98]()`

---

# Page: Main Execution Flow

# Main Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/dyld_cache_extract.xcscheme](dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/dyld_cache_extract.xcscheme)
- [dyld_cache_extract/Arguments.cpp](dyld_cache_extract/Arguments.cpp)
- [dyld_cache_extract/main.cpp](dyld_cache_extract/main.cpp)

</details>



## Purpose and Scope
This page documents the main execution pipeline of the `dyld_cache_extract` command-line utility [dyld_cache_extract/main.cpp:35-90](). It details initialization, validation sequences, stream-based metadata printing via `operator<<`, extraction branching strategies, duplicate-handling override policies, and process exit code semantics.

---

## 1. Initialization and Validation Pipeline
The entry point of the command-line interface is `main()` defined in `dyld_cache_extract/main.cpp` [dyld_cache_extract/main.cpp:35-90](). Upon startup, the utility instantiates an `Arguments` object to parse command-line flags and a `DCE::CacheFile` target wrapper [dyld_cache_extract/main.cpp:37-38]().

```mermaid
graph TD
    Start["main"] --> ParseArgs["Arguments args(argc, argv)"]
    ParseArgs --> CheckUsage{"args.ShowUsage()?"}
    CheckUsage -->|Yes| PrintUsage["PrintUsage()"]
    PrintUsage --> ExitZero["return 0"]
    CheckUsage -->|No| InitCache["DCE::CacheFile file(args.GetCacheFile())"]
    InitCache --> CheckExists{"file.Exists()?"}
    CheckExists -->|No| ErrExists["std::cerr << Error - cannot open"]
    ErrExists --> ExitNeg["return -1"]
    CheckExists -->|Yes| CheckValid{"file.IsValid()?"}
    CheckValid -->|No| ErrValid["std::cerr << Error - invalid DYLD cache"]
    CheckValid -->|Yes| BranchAction["Proceed to Action Execution"]
```
Sources: `dyld_cache_extract/main.cpp:35-61](), [dyld_cache_extract/Arguments.cpp:67-182]()`

The validation logic proceeds through specific safety checks:
1. **Usage Check**: If `args.ShowUsage()` evaluates to `true` (triggered by `--help` or default state when no valid actions are parsed), `PrintUsage()` is executed and the program returns `0` [dyld_cache_extract/main.cpp:40-45]().
2. **File Existence**: `file.Exists()` verifies that the specified cache path exists on disk. If false, an error message is written to `std::cerr` and the program exits with `-1` [dyld_cache_extract/main.cpp:49-54]().
3. **File Validity**: `file.IsValid()` ensures the file format conforms to a valid dynamic linker shared cache structure. If parsing fails, an error is reported to `std::cerr` with an exit code of `-1` [dyld_cache_extract/main.cpp:56-61]().

---

## 2. Info Printing via Stream Operator
Once validation succeeds, if the user requested information display (`args.PrintInfo()`), the application invokes the overloaded stream insertion operator (`operator<<`) for `DCE::CacheFile` [dyld_cache_extract/main.cpp:63-66]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        M["main.cpp"] -->|calls| PI["args.PrintInfo()"]
        PI -->|triggers| Stream["std::cout << file"]
        Stream -->|invokes| CF["DCE::CacheFile operator<<"]
    end
```
Sources: `dyld_cache_extract/main.cpp:63-66]()`

When `args.PrintInfo()` is true, `std::cout << file << std::endl;` prints structural metadata regarding the shared cache mappings, header values, and image catalogues directly to standard output [dyld_cache_extract/main.cpp:63-66]().

---

## 3. Extraction Branching and Duplicate Handling
If the print info flag is not set and extraction is requested (`args.Extract()`), the execution flow branches based on whether a specific library name was provided via command-line arguments [dyld_cache_extract/main.cpp:67-87]().

```mermaid
graph TD
    Branch["args.Extract() == true"] --> CheckLib{"args.GetLibraryName().length() > 0?"}
    CheckLib -->|Yes| ExtractImg["file.ExtractImage(args.GetLibraryName(), args.GetOutputDirectory(), lambda)"]
    CheckLib -->|No| ExtractAll["file.ExtractAll(args.GetOutputDirectory(), lambda)"]
    ExtractImg --> ResultCheck{"Success?"}
    ExtractAll --> ResultCheck
    ResultCheck -->|No| ErrExtract["std::cerr << Error - cannot extract"] --> ExitNeg["return -1"]
    ResultCheck -->|Yes| ExitZero["return 0"]
```
Sources: `dyld_cache_extract/main.cpp:67-87]()`

### Duplicate Handling Policy
Both `file.ExtractImage()` and `file.ExtractAll()` accept a lambda function callback that governs duplicate handling strategy [dyld_cache_extract/main.cpp:71,80](). The codebase sets an overwrite policy explicitly:
```cpp
[ = ]( const std::string &, const std::string & ) { return DCE::CacheFile::ExtractDuplicateHandlingOverwrite; }
```
This forces conflicting library extractions to overwrite existing files on disk [dyld_cache_extract/main.cpp:71,80]().

---

## 4. Exit Code Semantics
The `main()` function concludes by returning one of three exit codes depending on the execution outcome:

| Exit Code | Condition | Source Reference |
|-----------|-----------|------------------|
| `0` | Successful execution (Help displayed, Info printed, or Extraction completed successfully) | [dyld_cache_extract/main.cpp:44,66,89]() |
| `-1` | File open failure (`file.Exists() == false`) | [dyld_cache_extract/main.cpp:53]() |
| `-1` | Invalid cache structure (`file.IsValid() == false`) | [dyld_cache_extract/main.cpp:60]() |
| `-1` | Single image or full extraction failure (`ExtractImage` / `ExtractAll` returns `false`) | [dyld_cache_extract/main.cpp:75,84]() |

Sources: `dyld_cache_extract/main.cpp:35-90]()`

---

# Page: DCE-GUI macOS Application

# DCE-GUI macOS Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE-GUI/Classes/ApplicationDelegate.m](DCE-GUI/Classes/ApplicationDelegate.m)
- [DCE-GUI/Info.plist](DCE-GUI/Info.plist)

</details>



`DCE-GUI` is the native Cocoa application target for the `dyld_cache_extract` project, providing a graphical user interface built on top of the Objective-C bridge layer (`libDCE.a`). It enables users to browse default system dynamic linker caches (located in `/var/db/dyld`), inspect shared cache headers, view embedded Mach-O images, configure extraction parameters, and extract individual or bulk libraries asynchronously.

The application architecture follows standard macOS Model-View-Controller (MVC) patterns, utilizing `NSApplication` delegate lifecycle management, window controllers for individual windows, Cocoa bindings, and interface builders (`.xib` files).

```mermaid
graph TD
    NSApp["NSApplication"] -->|"Principal Class"| AppDel["ApplicationDelegate"]
    AppDel -->|"Owns"| MainWC["MainWindowController"]
    AppDel -->|"Manages Array"| FileWCs["FileWindowController"]
    AppDel -->|"Lazy Instantiation"| AboutWC["AboutWindowController"]
    AppDel -->|"Integrates"| Updater["GitHubUpdater"]

    style AppDel fill:#none,stroke:#333,stroke-width:2px
    style MainWC fill:#none,stroke:#333,stroke-width:2px
    style FileWCs fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [DCE-GUI/Classes/ApplicationDelegate.m:39-50](), [DCE-GUI/Info.plist:31-32]()*

---

## 4.1 Application Delegate and Window Lifecycle

The application delegate (`ApplicationDelegate`) orchestrates the launch sequence, sets up the main application windows, handles document opening via modal panels or URL events, and manages the collection of active file inspection windows. During launch, it initializes the main window controller (`MainWindowController`), centers and displays its window, and kicks off background update checks via the `GitHubUpdater` module.

Window lifecycle management relies heavily on notification observers (`NSWindowWillCloseNotification`) to dynamically add and remove `FileWindowController` instances from the application's active window tracking array, ensuring proper memory management and cascading window placement.

For details, see [Application Delegate and Window Lifecycle](#4.1).

*Sources: [DCE-GUI/Classes/ApplicationDelegate.m:39-158]()*

---

## 4.2 Main Window

The primary entry point interface is governed by `MainWindowController`. It is responsible for scanning and discovering dyld shared cache files on the host system (specifically targeting `/var/db/dyld`), tracking recent files, and populating table views using Key-Value Observing (KVO) and Cocoa bindings. 

Users can select discovered caches, inspect basic cache attributes, and open them for deep inspection or extraction via dedicated child windows.

For details, see [Main Window](#4.2).

---

## 4.3 File Inspection Window

Detailed cache examination and extraction are handled by `FileWindowController`. This controller manages a secondary window interface featuring a metadata popover, an extensive list of contained Mach-O images, asynchronous extraction queues, duplicate file alerts, and drag-and-drop file promise generation. 

It acts as the primary GUI client interfacing with the underlying `DCECacheFile` and `DCEMachOFile` Objective-C bridge wrappers.

For details, see [File Inspection Window](#4.3).

---

## 4.4 GUI Support Classes and Resources

To support the interface and business logic, `DCE-GUI` includes a variety of helper utilities and resource files. These include custom object pair wrappers (`ObjectPair`), specialized formatters for file sizes and addresses, custom view subclasses like `WhiteView`, persistence helpers for recent files and preferences, the `MainMenu.xib` interface file, and application icons.

For details, see [GUI Support Classes and Resources](#4.4).

---

# Page: Application Delegate and Window Lifecycle

# Application Delegate and Window Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE-GUI/Classes/AboutWindowController.h](DCE-GUI/Classes/AboutWindowController.h)
- [DCE-GUI/Classes/AboutWindowController.m](DCE-GUI/Classes/AboutWindowController.m)
- [DCE-GUI/Classes/ApplicationDelegate.m](DCE-GUI/Classes/ApplicationDelegate.m)
- [DCE-GUI/Interface/Images/Icon.icns](DCE-GUI/Interface/Images/Icon.icns)
- [dyld_cache_extract.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist](dyld_cache_extract.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist)

</details>



This page details the application delegate architecture, window initialization, document opening via open panels, window cascading, close observation, background updates integration, and the About window lifecycle within the `dyld_cache_extract` macOS GUI application (`DCE-GUI`).

## Application Launch Bootstrap and Lifecycle Management

The application lifecycle is anchored by the `ApplicationDelegate` class [DCE-GUI/Classes/ApplicationDelegate.m:39-50](). When the application finishes launching, the `applicationDidFinishLaunching:` method initializes core UI properties and triggers background update checks via the `GitHubUpdates` framework [DCE-GUI/Classes/ApplicationDelegate.m:56-66]().

During initialization, `ApplicationDelegate` performs the following steps:
1. Allocates an empty `NSMutableArray` for tracking open file window controllers (`self.windowControllers`) [DCE-GUI/Classes/ApplicationDelegate.m:60]()
2. Instantiates the primary application window controller (`self.mainWindowController = [MainWindowController new]`) [DCE-GUI/Classes/ApplicationDelegate.m:61]()
3. Centers the main window and orders it to the front (`[self.mainWindowController.window center]` and `[self.mainWindowController.window makeKeyAndOrderFront:nil]`) [DCE-GUI/Classes/ApplicationDelegate.m:63-64]()
4. Triggers background checks for newer releases using the outlets-wired `GitHubUpdater` (`[self.updater checkForUpdatesInBackground]`) [DCE-GUI/Classes/ApplicationDelegate.m:44](), [DCE-GUI/Classes/ApplicationDelegate.m:65]()

Sources: [DCE-GUI/Classes/ApplicationDelegate.m:39-66]()

## Open Document and Window Cascading Flow

Opening shared cache files is handled through standard Cocoa open panels managed by `ApplicationDelegate` [DCE-GUI/Classes/ApplicationDelegate.m:87-142]().

When `openDocument:` is invoked, an `NSOpenPanel` is configured with strict constraints [DCE-GUI/Classes/ApplicationDelegate.m:87-101]():
- `canChooseFiles = YES` [DCE-GUI/Classes/ApplicationDelegate.m:95]()
- `canChooseDirectories = NO` [DCE-GUI/Classes/ApplicationDelegate.m:96]()
- `canCreateDirectories = NO` [DCE-GUI/Classes/ApplicationDelegate.m:97]()
- `showsHiddenFiles = YES` [DCE-GUI/Classes/ApplicationDelegate.m:99]()
- `treatsFilePackagesAsDirectories = YES` [DCE-GUI/Classes/ApplicationDelegate.m:100]()
- `allowsMultipleSelection = NO` [DCE-GUI/Classes/ApplicationDelegate.m:101]()

If the user selects a valid file (`NSModalResponseOK`), the selected `NSURL` is passed to `openURL:` [DCE-GUI/Classes/ApplicationDelegate.m:103-114](). 

```mermaid
graph TD
    A["openDocument:"] --> B["NSOpenPanel"]
    B --> C{"NSModalResponseOK?"}
    C -- "Yes" --> D["openURL: url"]
    C -- "No" --> E["Abort"]
    D --> F{"windowControllers.count == 0?"}
    F -- "Yes" --> G["Center Window"]
    F -- "No" --> H["cascadeTopLeftFromPoint:"]
    G --> I["Add NSWindowWillCloseNotification Observer"]
    H --> I
    I --> J["makeKeyAndOrderFront:"]
    J --> K["Add to windowControllers"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Application Launch & Open URL Flow bridging natural language actions to `ApplicationDelegate` methods.*

Sources: [DCE-GUI/Classes/ApplicationDelegate.m:87-142]()

## Window Close Observers and Memory Management

To prevent memory leaks and track active file inspection views, `ApplicationDelegate` registers an `NSWindowWillCloseNotification` observer for each `FileWindowController` instance [DCE-GUI/Classes/ApplicationDelegate.m:139]().

When a file window closes, `windowWillClose:` executes the following cleanup sequence [DCE-GUI/Classes/ApplicationDelegate.m:68-85]():
1. Extracts the target `NSWindow` from `notification.object` [DCE-GUI/Classes/ApplicationDelegate.m:70]()
2. Retrieves the associated `FileWindowController` via `window.windowController` [DCE-GUI/Classes/ApplicationDelegate.m:77]()
3. Unregisters the notification observer using `[[NSNotificationCenter defaultCenter] removeObserver:self name:NSWindowWillCloseNotification object:window]` [DCE-GUI/Classes/ApplicationDelegate.m:79]()
4. Safely removes the controller from `self.windowControllers` if it matches `[FileWindowController class]` [DCE-GUI/Classes/ApplicationDelegate.m:81-84]()

Sources: [DCE-GUI/Classes/ApplicationDelegate.m:68-85]()

## About Window Controller Integration

The About window is managed lazily by `AboutWindowController` [DCE-GUI/Classes/ApplicationDelegate.m:144-157]() and [DCE-GUI/Classes/AboutWindowController.m:40-57]().

When `showAboutWindow:` is called, `ApplicationDelegate` checks if `self.aboutWindowController` is `nil`. If unallocated, it initializes a new instance, centers the window, and brings it to the foreground [DCE-GUI/Classes/ApplicationDelegate.m:146-152](). Otherwise, it brings the existing window forward [DCE-GUI/Classes/ApplicationDelegate.m:153-156]().

Inside `AboutWindowController`, the `windowDidLoad` lifecycle method configures the appearance and binds bundle metadata [DCE-GUI/Classes/AboutWindowController.m:47-55]():
- `self.window.titlebarAppearsTransparent = YES` [DCE-GUI/Classes/AboutWindowController.m:49]()
- `self.window.titleVisibility = NSWindowTitleHidden` [DCE-GUI/Classes/AboutWindowController.m:50]()
- Binds `name`, `version`, and `copyright` properties from `[NSBundle mainBundle]` Info dictionary keys `CFBundleName`, `CFBundleShortVersionString`, and `NSHumanReadableCopyright` [DCE-GUI/Classes/AboutWindowController.m:52-54]().

```mermaid
graph TD
    A["showAboutWindow:"] --> B{"aboutWindowController == nil?"}
    B -- "Yes" --> C["AboutWindowController new"]
    B -- "No" --> D["Make Key and Order Front"]
    C --> E["windowDidLoad"]
    E --> F["Set Transparent Titlebar"]
    E --> G["Extract NSBundle Info.plist Keys"]
    G --> H["CFBundleName"]
    G --> I["CFBundleShortVersionString"]
    G --> J["NSHumanReadableCopyright"]
    C --> D

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: About Window Controller Lifecycle & Metadata Mapping connecting `showAboutWindow:` to `AboutWindowController` properties.*

Sources: [DCE-GUI/Classes/ApplicationDelegate.m:144-157](), [DCE-GUI/Classes/AboutWindowController.m:40-57]()

---

# Page: Main Window

# Main Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE-GUI/Classes/ApplicationDelegate.h](DCE-GUI/Classes/ApplicationDelegate.h)
- [DCE-GUI/Classes/FileItem.h](DCE-GUI/Classes/FileItem.h)
- [DCE-GUI/Classes/MainWindowController.h](DCE-GUI/Classes/MainWindowController.h)
- [DCE-GUI/Classes/MainWindowController.m](DCE-GUI/Classes/MainWindowController.m)
- [DCE-GUI/Interface/en.lproj/MainWindowController.xib](DCE-GUI/Interface/en.lproj/MainWindowController.xib)
- [DCE-GUI/main.m](DCE-GUI/main.m)
- [Resources/Icon.psd](Resources/Icon.psd)

</details>



## Purpose and Scope

The `MainWindowController` class (`[DCE-GUI/Classes/MainWindowController.h:34-36]()`) manages the primary user interface of the `dyld_cache_extract` macOS application. Its core responsibilities include dynamic file discovery within the system dyld cache directory (`/var/db/dyld`), aggregation of recent file paths via the `Preferences` singleton (`[DCE-GUI/Classes/MainWindowController.m:121]()`), binding collection data to an `NSArrayController` (`[DCE-GUI/Classes/MainWindowController.h:38]()`), and monitoring user selection changes using Key-Value Observing (KVO) (`[DCE-GUI/Classes/MainWindowController.m:76]()`).

Sources: `[DCE-GUI/Classes/MainWindowController.h:34-36]`, `[DCE-GUI/Classes/MainWindowController.m:76]`, `[DCE-GUI/Classes/MainWindowController.m:121]()`

---

## File Discovery and Recent Files Integration

When the main window loads or when preferences update, `MainWindowController` executes `[DCE-GUI/Classes/MainWindowController.m:112-157]()` to populate the file list. The method performs the following steps:

1. Clears existing objects from the array controller (`[DCE-GUI/Classes/MainWindowController.m:119]()`).
2. Fetches recent file paths from `[Preferences sharedInstance].recentFiles` (`[DCE-GUI/Classes/MainWindowController.m:121]()`).
3. Enumerates contents of `/var/db/dyld/` using `NSFileManager` (`[DCE-GUI/Classes/MainWindowController.m:123]()`).
4. Filters out directory paths and files possessing path extensions (`[DCE-GUI/Classes/MainWindowController.m:127-135]()`).
5. Instantiates `FileItem` objects for each valid path (`[DCE-GUI/Classes/MainWindowController.h:34-41]`, `[DCE-GUI/Classes/MainWindowController.m:147-154]()`).
6. Applies a case-insensitive localized sort descriptor keyed on `title` (`[DCE-GUI/Classes/MainWindowController.m:156]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: File Discovery"
        A["MainWindowController::loadFiles"] --> B["Preferences::sharedInstance"]
        B --> C["NSFileManager::contentsOfDirectoryAtPath"]
        C --> D{"File Filter Validation"}
        D -->|Valid Cache| E["FileItem::init"]
        E --> F["NSArrayController::addObject"]
        F --> G["NSArrayController::setSortDescriptors"]
    end
```

Sources: `[DCE-GUI/Classes/MainWindowController.h:34-41]`, `[DCE-GUI/Classes/MainWindowController.m:112-157]`, `[DCE-GUI/Classes/FileItem.h:34-41]()`

---

## Data Model and Table Bindings

The UI representation relies on `FileItem` objects (`[DCE-GUI/Classes/FileItem.h:34-41]()`), exposing properties bound directly to the interface defined in `[DCE-GUI/Interface/en.lproj/MainWindowController.xib:10-72]()`.

| Property | Type | Description | Code Reference |
| --- | --- | --- | --- |
| `title` | `NSString *` | File name (`lastPathComponent`) | `[DCE-GUI/Classes/FileItem.h:36]`, `[DCE-GUI/Classes/MainWindowController.m:149]()` |
| `subtitle` | `NSString *` | Parent directory path | `[DCE-GUI/Classes/FileItem.h:37]`, `[DCE-GUI/Classes/MainWindowController.m:150]()` |
| `icon` | `NSImage *` | Associated resource image (`Library`) | `[DCE-GUI/Classes/FileItem.h:38]`, `[DCE-GUI/Classes/MainWindowController.m:151]()` |
| `path` | `NSString *` | Absolute filesystem path | `[DCE-GUI/Classes/FileItem.h:39]`, `[DCE-GUI/Classes/MainWindowController.m:148]()` |

Sources: `[DCE-GUI/Classes/FileItem.h:34-41]`, `[DCE-GUI/Classes/MainWindowController.m:147-154]`, `[DCE-GUI/Interface/en.lproj/MainWindowController.xib:10-72]()`

---

## KVO Selection and Actions

`MainWindowController` registers as an observer for `selectionIndexes` on its `NSArrayController` instance within `windowDidLoad` (`[DCE-GUI/Classes/MainWindowController.m:76]()`). When selection changes, `observeValueForKeyPath:ofObject:change:context:` updates the `hasSelection` boolean property (`[DCE-GUI/Classes/MainWindowController.m:81-91]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: KVO & Actions"
        H["MainWindowController::windowDidLoad"] --> I["NSArrayController::addObserver"]
        I --> J["MainWindowController::observeValueForKeyPath"]
        J --> K["MainWindowController::hasSelection"]
        L["MainWindowController::openSelectedFile"] --> M["NSArrayController::selectedObjects"]
        M --> N["ApplicationDelegate::openURL"]
    end
```

When the user triggers `openSelectedFile:` (`[DCE-GUI/Classes/MainWindowController.m:93-110]()`), the controller retrieves the first selected `FileItem` from `arrayController`, constructs an `NSURL` representation of its path, and forwards it to the application delegate via `openURL:` (`[DCE-GUI/Classes/ApplicationDelegate.h:36]()`).

Sources: `[DCE-GUI/Classes/MainWindowController.m:76]`, `[DCE-GUI/Classes/MainWindowController.m:81-110]`, `[DCE-GUI/Classes/ApplicationDelegate.h:36]()`

---

# Page: File Inspection Window

# File Inspection Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE-GUI/Classes/FileWindowController.h](DCE-GUI/Classes/FileWindowController.h)
- [DCE-GUI/Classes/FileWindowController.m](DCE-GUI/Classes/FileWindowController.m)
- [DCE-GUI/Classes/ImageItem.h](DCE-GUI/Classes/ImageItem.h)
- [DCE-GUI/Classes/ImageItem.m](DCE-GUI/Classes/ImageItem.m)
- [DCE-GUI/Interface/en.lproj/FileWindowController.xib](DCE-GUI/Interface/en.lproj/FileWindowController.xib)

</details>



## Purpose and Scope
The File Inspection Window component manages the detailed inspection, searching, metadata viewing, and image extraction for a single opened `dyld` shared cache file within the Cocoa graphical user interface. Centered around `FileWindowController` and its companion model classes (`ImageItem` and `ObjectPair`), this module bridges core C++ extraction capabilities (`DCECacheFile`) with Cocoa bindings, table views, search predicates, and asynchronous execution flows.

---

## 1. Initialization and Window Lifecycle
The file inspection window is instantiated when an existing dyld shared cache file is selected or dropped onto the application. 

The lifecycle begins with `initWithURL:` [DCE-GUI/Classes/FileWindowController.m:66-84](), which initializes a `DCECacheFile` instance from the provided `NSURL`. If the underlying file cannot be loaded, initialization fails and returns `nil`.

```objc
- ( nullable instancetype )initWithURL: ( NSURL * )url
{
    if( ( self = [ self init ] ) )
    {
        DCECacheFile * file = [ [ DCECacheFile alloc ] initWithURL: url ];

        if( file == nil )
        {
            return nil;
        }

        self.url   = url;
        self.file  = file;
        self.items = @[];
        self.infos = @[];
    }
    
    return self;
}
```

When the nib loads via `windowDidLoad` [DCE-GUI/Classes/FileWindowController.m:91-194](), the controller performs several initialization steps:
1. Registers a key-value observation (KVO) observer on the `itemsController` for `selectionIndexes` [DCE-GUI/Classes/FileWindowController.m:98]().
2. Validates whether the file exists and is a valid dyld shared cache [DCE-GUI/Classes/FileWindowController.m:107](). If invalid or missing, an asynchronous sheet modal alert is dispatched on the main queue, followed by closing the window [DCE-GUI/Classes/FileWindowController.m:109-153]().
3. Records the valid file path into `Preferences` as a recent file [DCE-GUI/Classes/FileWindowController.m:158-165]().
4. Iterates through the collection of `imageInfos` exposed by `DCECacheFile`, wrapping each into an `ImageItem` and adding them to `itemsController` [DCE-GUI/Classes/FileWindowController.m:167-175]().

Sources: [DCE-GUI/Classes/FileWindowController.m:61-194]()

### Initialization Flow Diagram
```mermaid
graph TD
    A["-initWithURL:"] --> B["DCECacheFile initWithURL:"]
    B --> C{"File Valid?"}
    C -->|No| D["Return nil"]
    C -->|Yes| E["windowDidLoad"]
    E --> F["Add KVO Observer for selectionIndexes"]
    E --> G{"file.exists && file.isValid"}
    G -->|False| H["Dispatch Missing/Invalid Alert Sheet"]
    G -->|True| I["Add to Preferences recentFiles"]
    I --> J["Populate itemsController with ImageItem objects"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [DCE-GUI/Classes/FileWindowController.m:61-194]()

---

## 2. Image List Model (`ImageItem`)
Each row in the inspection window's image table view corresponds to an `ImageItem` instance [DCE-GUI/Classes/ImageItem.h:36-45](). 

`ImageItem` encapsulates a `DCEImageInfo` object and parses its path to expose clean bound properties:
* `title`: The last path component (e.g., framework or library filename) [DCE-GUI/Classes/ImageItem.m:52]().
* `subtitle`: The directory path excluding the last path component [DCE-GUI/Classes/ImageItem.m:53]().
* `icon`: A dynamically resolved `NSImage` based on file extension or bundle type [DCE-GUI/Classes/ImageItem.m:55-78]().

The icon resolution distinguishes between `.framework` bundles, `.bundle` directories, `.dylib` dynamic libraries, and general system file icons retrieved via `NSWorkspace` [DCE-GUI/Classes/ImageItem.m:55-78]().

Sources: [DCE-GUI/Classes/ImageItem.m:30-85](), [DCE-GUI/Classes/ImageItem.h:30-47]()

---

## 3. Interface Layout and Bindings (`FileWindowController.xib`)
The graphical presentation is defined in `FileWindowController.xib` and connected to `FileWindowController` outlets [DCE-GUI/Interface/en.lproj/FileWindowController.xib:10-17]().

Key interface wiring includes:
* **Search Field**: Bound via an `NSPredicate` filter on `itemsController` using the format `title contains[c] ($value) or subtitle contains[c] ($value)` [DCE-GUI/Interface/en.lproj/FileWindowController.xib:43-48]().
* **Control Enabler**: UI elements such as export buttons and search fields are disabled while `extracting` evaluates to `true`, using the `NSNegateBoolean` value transformer [DCE-GUI/Interface/en.lproj/FileWindowController.xib:38-42, 59-63, 78-82]().
* **Metadata Popover**: Outlets connect `infoPopover` to display file metadata backed by `infosController` and `ObjectPair` items [DCE-GUI/Interface/en.lproj/FileWindowController.xib:12-13]().

Sources: [DCE-GUI/Interface/en.lproj/FileWindowController.xib:10-84]()

---

## 4. Metadata and Extraction Actions
`FileWindowController` manages user actions including exporting selections (`exportSelection:`) and displaying file metadata (`showInfo:`) [DCE-GUI/Classes/FileWindowController.m:50-51]().

### Component Relationship Diagram
```mermaid
graph TD
    FWC["FileWindowController"] --> CC["DCECacheFile"]
    FWC --> II["ImageItem"]
    FWC --> OP["ObjectPair"]
    FWC --> IC["NSArrayController itemsController"]
    FWC --> IFC["NSArrayController infosController"]
    FWC --> IP["NSPopover infoPopover"]
    II --> DII["DCEImageInfo"]

    style FWC fill:#fff,stroke:#333,stroke-width:2px
    style CC fill:#fff,stroke:#333,stroke-width:2px
    style II fill:#fff,stroke:#333,stroke-width:2px
    style DII fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [DCE-GUI/Classes/FileWindowController.m:38-55](), [DCE-GUI/Classes/ImageItem.h:36-45]()

### Asynchronous Operations and Alerts
Extraction processes are handled asynchronously to keep the main event loop responsive. Thread safety is maintained during modal alert dialog presentations via `showAlertOnMainThread:useModalSession:completion:` [DCE-GUI/Classes/FileWindowController.m:53]().

Sources: [DCE-GUI/Classes/FileWindowController.m:50-54]()

---

# Page: GUI Support Classes and Resources

# GUI Support Classes and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE-GUI/Classes/FileItem.m](DCE-GUI/Classes/FileItem.m)
- [DCE-GUI/Classes/HexNumberFormatter.h](DCE-GUI/Classes/HexNumberFormatter.h)
- [DCE-GUI/Classes/HexNumberFormatter.m](DCE-GUI/Classes/HexNumberFormatter.m)
- [DCE-GUI/Classes/ObjectPair.h](DCE-GUI/Classes/ObjectPair.h)
- [DCE-GUI/Classes/ObjectPair.m](DCE-GUI/Classes/ObjectPair.m)
- [DCE-GUI/Classes/Preferences.h](DCE-GUI/Classes/Preferences.h)
- [DCE-GUI/Classes/Preferences.m](DCE-GUI/Classes/Preferences.m)
- [DCE-GUI/Classes/UnsignedNumberFormatter.h](DCE-GUI/Classes/UnsignedNumberFormatter.h)
- [DCE-GUI/Classes/UnsignedNumberFormatter.m](DCE-GUI/Classes/UnsignedNumberFormatter.m)
- [DCE-GUI/Classes/WhiteView.h](DCE-GUI/Classes/WhiteView.h)
- [DCE-GUI/Classes/WhiteView.m](DCE-GUI/Classes/WhiteView.m)
- [DCE-GUI/Defaults.plist](DCE-GUI/Defaults.plist)
- [DCE-GUI/Interface/Images/Bundle.png](DCE-GUI/Interface/Images/Bundle.png)
- [DCE-GUI/Interface/Images/Framework.png](DCE-GUI/Interface/Images/Framework.png)
- [DCE-GUI/Interface/Images/Library.png](DCE-GUI/Interface/Images/Library.png)
- [DCE-GUI/Interface/en.lproj/AboutWindowController.xib](DCE-GUI/Interface/en.lproj/AboutWindowController.xib)
- [DCE-GUI/Interface/en.lproj/MainMenu.xib](DCE-GUI/Interface/en.lproj/MainMenu.xib)

</details>



## Purpose and Scope
This section details the supporting utility classes, data formatters, application settings management, XIB interface definitions, and visual assets used throughout the `DCE-GUI` macOS application target. These components provide foundational infrastructure—such as preferences persistence, thread-safe recent file tracking, numeric cell formatting, custom view drawing, and menu bindings—decoupling core UI logic from boilerplate operations.

---

## 1. Preferences and Recent Files Management

The `Preferences` class is implemented as a thread-safe singleton (`[Preferences sharedInstance]`) that wraps `NSUserDefaults` and provides bindings-compatible accessor properties and notifications (`DCE-GUI/Classes/Preferences.h:34-44`, `DCE-GUI/Classes/Preferences.m:50-65`). It automatically registers default values from `Defaults.plist` on initialization (`DCE-GUI/Classes/Preferences.m:74-78`).

Recent files are maintained within an array bounded to a maximum of 10 entries (`DCE-GUI/Classes/Preferences.m:178-181`), filtering out system caches residing in `/var/db/dyld` (`DCE-GUI/Classes/Preferences.m:166-169`).

```mermaid
graph TD
    UI["UI Bindings / XIB"] -->|Accesses| Prefs["Preferences::sharedInstance"]
    Prefs -->|Reads/Writes| Defaults["NSUserDefaults::standardUserDefaults"]
    Defaults -->|Registers| Plist["Defaults.plist"]
    Prefs -->|Calls| AddMethod["Preferences::addRecentFile:"]
    AddMethod -->|Validates Path & Filter| RecentArray["Preferences::recentFiles"]
    RecentArray -->|Stores up to 10 entries| UserDefaultsKey["PreferencesKeyRecentFiles"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Preferences Data Flow and Recent Files Management bridging UI bindings to `NSUserDefaults`.*

Sources: `DCE-GUI/Classes/Preferences.h:30-47`, `DCE-GUI/Classes/Preferences.m:30-189`, `DCE-GUI/Defaults.plist`

---

## 2. Number Formatters

To present Mach-O addresses, offsets, and sizes cleanly within Cocoa table views and text fields, `DCE-GUI` defines two custom `NSNumberFormatter` subclasses:

*   **`HexNumberFormatter`**: Overrides `stringFromNumber:` and `stringForObjectValue:` to format numeric values into hexadecimal strings with a `0x` prefix using uppercase formatting (`DCE-GUI/Classes/HexNumberFormatter.m:40-56`).
*   **`UnsignedNumberFormatter`**: Overrides string conversion methods to output format as unsigned decimal strings (`%llu`) (`DCE-GUI/Classes/UnsignedNumberFormatter.m:40-56`).

```mermaid
graph TD
    InputCell["NSTableView Cell"] -->|Binds Value| FormatterDecision{{"Formatter Type?"}}
    FormatterDecision -->|Hex Display| HexClass["HexNumberFormatter"]
    FormatterDecision -->|Decimal Size| DecClass["UnsignedNumberFormatter"]
    HexClass -->|Applies 0x%llX| HexOut["0x... Hex String"]
    DecClass -->|Applies %llu| DecOut["Unsigned Decimal String"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Numeric Formatter Resolution for TableView cell display.*

Sources: `DCE-GUI/Classes/HexNumberFormatter.h:30-38`, `DCE-GUI/Classes/HexNumberFormatter.m:40-57`, `DCE-GUI/Classes/UnsignedNumberFormatter.h:31-39`, `DCE-GUI/Classes/UnsignedNumberFormatter.m:40-57`

---

## 3. UI Utility Classes

The GUI architecture employs lightweight container and view subclasses to assist interface rendering and object management:

*   **`ObjectPair`**: A container class holding two arbitrary Objective-C objects (`first` and `second`) initialized via `initWithFirst:second:` (`DCE-GUI/Classes/ObjectPair.h:34-41`, `DCE-GUI/Classes/ObjectPair.m:40-53`).
*   **`WhiteView`**: A custom `NSView` subclass overriding `drawRect:` to fill its background bounds entirely with white color (`DCE-GUI/Classes/WhiteView.h:35-37`, `DCE-GUI/Classes/WhiteView.m:40-49`).
*   **`FileItem`**: A data model placeholder class used for representing file entries (`DCE-GUI/Classes/FileItem.m:40-42`).

Sources: `DCE-GUI/Classes/ObjectPair.h:30-43`, `DCE-GUI/Classes/ObjectPair.m:40-53`, `DCE-GUI/Classes/WhiteView.h:31-39`, `DCE-GUI/Classes/WhiteView.m:40-49`, `DCE-GUI/Classes/FileItem.m:30-42`

---

## 4. Interface Resources and XIBs

Interface Builder documents define the application menus and dialog structures:

*   **`MainMenu.xib`**: Manages the application menu hierarchy (`DCE-GUI/Interface/en.lproj/MainMenu.xib:21-72`), File operations (`DCE-GUI/Interface/en.lproj/MainMenu.xib:73-111`), Recent Documents submenu (`DCE-GUI/Interface/en.lproj/MainMenu.xib:87-99`), and links target actions to `ApplicationDelegate` and `NSApplication`.
*   **`AboutWindowController.xib`**: Implements the HUD window layout (`DCE-GUI/Interface/en.lproj/AboutWindowController.xib:16-20`), incorporating visual effect views (`DCE-GUI/Interface/en.lproj/AboutWindowController.xib:25-26`), application icon bindings (`DCE-GUI/Interface/en.lproj/AboutWindowController.xib:28-35`), and text field bindings for version, name, and copyright metadata (`DCE-GUI/Interface/en.lproj/AboutWindowController.xib:36-68`).
*   **App Assets**: Includes distinct graphic representations for bundle types (`Bundle.png`), frameworks (`Framework.png`), and libraries (`Library.png`).

Sources: `DCE-GUI/Interface/en.lproj/MainMenu.xib:1-111`, `DCE-GUI/Interface/en.lproj/AboutWindowController.xib:1-78`, `DCE-GUI/Interface/Images/Framework.png`, `DCE-GUI/Interface/Images/Bundle.png`, `DCE-GUI/Interface/Images/Library.png`

---

# Page: Build, Tooling and Project Meta

# Build, Tooling and Project Meta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyld_cache_extract.xcodeproj/project.pbxproj](dyld_cache_extract.xcodeproj/project.pbxproj)

</details>



Overview of build configuration, CI and repository conventions for `dyld_cache_extract`.

The build, tooling, and project metadata architecture of `dyld_cache_extract` governs how the core C++ engine, command-line interface, and Cocoa macOS application are compiled, linked, version-controlled, and tested. The project relies entirely on Xcode build configurations, Git submodules for external dependencies, and GitHub Actions for continuous integration.

For a comprehensive overview of how targets, dependencies, submodules, and repository workflows interoperate, see the child sections below.

## Xcode Project and Schemes

The `dyld_cache_extract.xcodeproj` project file [dyld_cache_extract.xcodeproj/project.pbxproj:1-58]() organizes the codebase into distinct targets: `libDCE` (the static C++ parsing library), `dyld_cache_extract` (the CLI utility), and `dyld_cache_extract (GUI)` (the Cocoa macOS application). Build configurations utilize external `.xcconfig` files managed via Git submodules to unify compiler flags, deployment targets, and architecture settings. Schemes define pre-action hooks, custom launch arguments, and debug/release behaviors, including code signing and sanitizer integration.

For details, see [Xcode Project and Schemes](#5.1).

```mermaid
graph TD
    subgraph "Xcode Project Structure"
        PBX["dyld_cache_extract.xcodeproj"] --> LibDCE["libDCE"]
        PBX --> CLI["dyld_cache_extract"]
        PBX --> GUI["dyld_cache_extract_GUI"]
    end
    subgraph "Build Integration"
        LibDCE --> |"Linked by"| CLI
        LibDCE --> |"Linked by"| GUI
        Config["xcconfigSubmodule"] --> |"Configures"| PBX
    end

    classDef default stroke:#333,fill:none;
```
Sources: `dyld_cache_extract.xcodeproj/project.pbxproj:1-58`

## Submodules and Dependencies

External dependencies and shared configuration layers are integrated into the repository via Git submodules under the `Submodules/` directory. These include the shared `.xcconfig` build definition framework and the `GitHubUpdates` framework used by the GUI target to check for newer releases. Within the codebase, the PIMPL (Pointer to Implementation) idiom is heavily employed across core parser classes (such as `DCE::CacheFile` and `DCE::Arguments`) to isolate internal C++ headers and third-party details from public interface consumers.

For details, see [Submodules and Dependencies](#5.2).

```mermaid
graph TD
    subgraph "Repository Conventions"
        Git["GitRepository"] --> Submodules["SubmodulesDirectory"]
        Submodules --> XCConfig["xcconfigSubmodule"]
        Submodules --> GHUpdates["GitHubUpdatesFramework"]
    end
    subgraph "Source Architecture"
        GHUpdates --> |"Integrated in"| GUIApp["dyld_cache_extract_GUI"]
        XCConfig --> |"Build Settings"| BuildSystem["XcodeBuildSystem"]
    end

    classDef default stroke:#333,fill:none;
```
Sources: `dyld_cache_extract.xcodeproj/project.pbxproj:1-58`

## CI and Repository Policies

Continuous integration, automated builds, and repository governance are established through GitHub Actions workflows and standard open-source metadata files. The GitHub Actions configuration executes automated macOS builds and test suites on push and pull requests, validating that both the static library and client targets compile cleanly under strict warning levels. Repository policies encompass licensing, code of conduct, funding configurations, and comprehensive `.gitignore` rules to maintain a clean source tree.

For details, see [CI and Repository Policies](#5.3).

```mermaid
graph TD
    subgraph "CI and Automation"
        GH["GitHubActionsWorkflow"] --> BuildCheck["BuildVerification"]
        GH --> TestRun["TestExecution"]
    end
    subgraph "Repository Meta"
        Repo["GitHubRepository"] --> License["LicenseAndPolicies"]
        Repo --> GitIgnore["GitIgnoreRules"]
    end

    classDef default stroke:#333,fill:none;
```
Sources: `dyld_cache_extract.xcodeproj/project.pbxproj:1-58`

---

# Page: Xcode Project and Schemes

# Xcode Project and Schemes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyld_cache_extract.xcodeproj/project.pbxproj](dyld_cache_extract.xcodeproj/project.pbxproj)
- [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme](dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme)
- [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE.xcscheme](dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE.xcscheme)

</details>



## Purpose and Scope
This section details the structure of the Xcode project (`dyld_cache_extract.xcodeproj`), its underlying build targets, inter-target dependencies, build configurations via `xcconfig` integration, static/dynamic analysis tools, sanitizers, and scheme execution actions. It maps out how the C++ core library (`DCE`), the Cocoa graphical application (`DCE-GUI`), and the command-line interface (`dyld_cache_extract`) are organized and built within the Xcode ecosystem.

---

## 1. Xcode Targets and Dependencies
The project defines three primary build targets within `dyld_cache_extract.xcodeproj`:
1. **`DCE`**: A C++ static library (`libDCE.a`) that encapsulates the core shared cache parsing, Mach-O inspection, and extraction logic [dyld_cache_extract.xcodeproj/project.pbxproj:36]().
2. **`DCE-GUI`**: A Cocoa macOS application (`Dyld Cache Extractor.app`) that provides a graphical user interface for browsing cache files and extracting images [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:18]().
3. **`dyld_cache_extract`**: A command-line utility target linked against `libDCE.a` for scriptable and terminal-based cache extraction.

The GUI target (`DCE-GUI`) explicitly depends on the `DCE` static library and links external frameworks such as `GitHubUpdates.framework` for update management [dyld_cache_extract.xcodeproj/project.pbxproj:29, 36]().

### Target Architecture Mapping
The following diagram maps the logical build components to their corresponding Xcode project definitions and filesystem entities:

```mermaid
graph TD
    Project["dyld_cache_extract.xcodeproj"] --> TargetDCE["DCE Target (libDCE.a)"]
    Project --> TargetGUI["DCE-GUI Target (Dyld Cache Extractor.app)"]
    Project --> TargetCLI["dyld_cache_extract Target (CLI)"]

    TargetGUI -->|"links"| TargetDCE
    TargetGUI -->|"embeds"| Framework["GitHubUpdates.framework"]

    subgraph "Code Entities"
        TargetDCE --> LibFile["libDCE.a (05CC17651DEF10C50044BCED)"]
        TargetGUI --> AppFile["Dyld Cache Extractor.app (05CC18B51DEF14FC0044BCED)"]
    end
```
*Sources: `dyld_cache_extract.xcodeproj/project.pbxproj`, `dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme`*

---

## 2. Sanitizer Configuration in Schemes
To ensure memory safety and catch undefined behaviors during development, the `DCE-GUI` scheme enables advanced runtime sanitizers for the `LaunchAction` build configuration [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:42-56]().

The following sanitizers are active in the Debug launch phase:
* **AddressSanitizer (ASan)**: Enabled via `enableAddressSanitizer = "YES"` to detect out-of-bounds accesses, use-after-free bugs, and memory leaks [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:46]().
* **Stack Use After Return**: Enabled via `enableASanStackUseAfterReturn = "YES"` to catch dangling stack pointers [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:47]().
* **Undefined Behavior Sanitizer (UBSan)**: Enabled via `enableUBSanitizer = "YES"` with `stopOnEveryUBSanitizerIssue = "YES"` to trap integer overflows, null-pointer dereferences, and invalid typecasts immediately [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:48, 53]().
* **Main Thread Checker**: Configured with `stopOnEveryMainThreadCheckerIssue = "YES"` to catch UIKit/AppKit API calls executed off the main thread [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:54]().

### Sanitizer Execution Flow
```mermaid
graph TD
    Launch["DCE-GUI LaunchAction"] --> ASan["AddressSanitizer check"]
    Launch --> UBSan["UndefinedBehaviorSanitizer check"]
    Launch --> MTC["MainThreadChecker check"]

    ASan -->|"Memory Error"| Halt1["Trap & Breakpoint"]
    UBSan -->|"Behavior Violation"| Halt2["Stop On Issue = YES"]
    MTC -->|"Off-thread UI Call"| Halt3["Debugger Halt"]
```
*Sources: `dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme`*

---

## 3. Scheme Actions and Lifecycle
Xcode schemes define how targets are built, tested, run, profiled, analyzed, and archived. The `DCE-GUI` and `DCE` schemes separate configurations between Debug and Release phases [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:5-91](), [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE.xcscheme:5-76]().

| Scheme Action | Build Configuration | Key Settings / Parameters |
| :--- | :--- | :--- |
| **BuildAction** | `Debug` / `Release` | Parallelizes buildables (`parallelizeBuildables = "YES"`), builds implicit dependencies [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:5-7](). |
| **TestAction** | `Debug` | Executes unit tests with LLDB debugger attached [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:25-29](). |
| **LaunchAction** | `Debug` | Runs `Dyld Cache Extractor.app` with ASan, UBSan, and Main Thread Checker active [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:42-56](). |
| **ProfileAction** | `Release` | Optimizes binary for profiling and performance analysis without sanitizers [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:68-73](). |
| **AnalyzeAction** | `Debug` | Runs the Clang Static Analyzer over all source files [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:85-87](). |
| **ArchiveAction** | `Release` | Generates the distribution archive and reveals it in the Xcode Organizer [dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme:88-91](). |

*Sources: `dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE-GUI.xcscheme`, `dyld_cache_extract.xcodeproj/xcshareddata/xcschemes/DCE.xcscheme`*

---

# Page: Submodules and Dependencies

# Submodules and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [dyld_cache_extract.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist](dyld_cache_extract.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist)

</details>



## Purpose and Scope

This section documents the external dependencies and git submodule architecture used across the `dyld_cache_extract` codebase. The repository relies on git submodules located within the `Submodules/` directory to share common utilities, build configuration styles, and update mechanisms across both the core C++ library (`libDCE.a`), the command-line interface, and the Cocoa GUI application.

Sources: [.gitmodules:1-9]()

---

## Git Submodules Configuration

The project configuration for external repositories is tracked via the root `.gitmodules` configuration file. It registers three distinct submodules under the `Submodules/` namespace, pointing to respective upstream repositories maintained under `https://github.com/macmade/`.

```
[submodule "Submodules/PIMPL"]
	path = Submodules/PIMPL
	url = https://github.com/macmade/PIMPL.git
[submodule "Submodules/GitHubUpdates"]
	path = Submodules/GitHubUpdates
	url = https://github.com/macmade/GitHubUpdates.git
[submodule "Submodules/xcconfig"]
	path = Submodules/xcconfig
	url = https://github.com/macmade/xcconfig.git
```

Sources: [.gitmodules:1-9]()

---

## Submodule Architecture and Code Integration

The submodules serve specialized architectural roles within the project's build graph and source organization:

1. **`Submodules/PIMPL`**: Provides header utilities and macros supporting the Pointer to Implementation (PIMPL) idiom. This is heavily utilized across the core C++ extraction engine (`DCE::CacheFile`, `DCE::Arguments`, etc.) to decouple compilation dependencies and maintain a stable ABI across library boundaries.
2. **`Submodules/GitHubUpdates`**: Integrated into the macOS application target (`DCE-GUI`) to handle periodic background checks against the GitHub API for newer releases, managing update notifications for end users.
3. **`Submodules/xcconfig`**: Supplies centralized, modular Xcode build configuration files (`.xcconfig`) that enforce consistent compiler flags, warning levels, deployment targets, and code-signing configurations across all project targets.

### Submodule Wiring Architecture

The following diagram bridges the high-level repository organization to the concrete file system submodules and their consumption paths within the project:

```mermaid
graph TD
    Root[".gitmodules"] --> PIMPLSub["Submodules/PIMPL"]
    Root --> GHSub["Submodules/GitHubUpdates"]
    Root --> XCSub["Submodules/xcconfig"]

    PIMPLSub --> DCELib["DCE Core Library (libDCE.a)"]
    GHSub --> GUILib["DCE-GUI Application"]
    XCSub --> BuildConfigs["Xcode Build Configurations"]

    subgraph "Code Entity Space"
        DCELib
        GUILib
        BuildConfigs
    end

    subgraph "Git Submodule Space"
        PIMPLSub
        GHSub
        XCSub
    end
```

Sources: [.gitmodules:1-9]()

---

## Dependency Consumption Flow

During local checkouts or CI pipelines, submodules must be initialized and updated recursively to ensure that all build targets can resolve their header inclusion paths and dependent static libraries. 

```mermaid
graph LR
    GitClone["git clone --recurse-submodules"] --> InitSub["git submodule update --init --recursive"]
    InitSub --> PopPath["Submodules/PIMPL, GitHubUpdates, xcconfig"]
    PopPath --> XcodeBuild["Xcode Build / xcodebuild"]
    XcodeBuild --> TargetLink["Target Compilation & Linking"]

    subgraph "Execution Flow"
        GitClone --> InitSub
        InitSub --> PopPath
        PopPath --> XcodeBuild
        XcodeBuild --> TargetLink
    end
```

Sources: [.gitmodules:1-9]()

---

# Page: CI and Repository Policies

# CI and Repository Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/ci-mac.yaml](.github/workflows/ci-mac.yaml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope
This page documents the repository automation, continuous integration pipelines, licensing frameworks, community standards, and version control configurations for `dyld_cache_extract`. It details how GitHub Actions executes automated macOS builds across multiple build schemes, how community contributions are governed, and how project files are scoped under version control.

Sources: [.github/workflows/ci-mac.yaml:1-28](), [CODE_OF_CONDUCT.md:1-128](), [LICENSE:1-21](), [.gitignore:1-37]()

---

## 1. Continuous Integration (CI) Pipeline

The continuous integration architecture for `dyld_cache_extract` is driven by GitHub Actions. The workflow is defined in `.github/workflows/ci-mac.yaml` and executes automatically on every `push` event [chiha/.github/workflows/ci-mac.yaml:1-3]().

### Workflow Matrix and Execution Flow
The `ci` job runs on `macos-latest` runners [[:github/workflows/ci-mac.yaml:4-5]()]. It uses a matrix strategy to test combinations of build schemes, configurations, and project targets:

* **Schemes**: `dyld_cache_extract` (CLI and library targets) and `DCE-GUI` (Cocoa application target) [[:github/workflows/ci-mac.yaml:9-12]()].
* **Configurations**: `Debug` and `Release` [[:github/workflows/ci-mac.yaml:9-12]()].
* **Project**: `dyld_cache_extract.xcodeproj` [[:github/workflows/ci-mac.yaml:9-12]()].

The workflow steps execute sequentially for each matrix permutation:
1. **Repository Checkout**: Uses `actions/checkout@v1` with `submodules: 'recursive'` to ensure all internal library dependencies and xcconfig submodules are fetched [[:github/workflows/ci-mac.yaml:15-17]()].
2. **Xcode Build**: Uses `macmade/action-xcodebuild@v1.0.0` to compile the designated scheme and configuration targeting macOS [[:github/workflows/ci-mac.yaml:19-19](), [[:github/workflows/ci-mac.yaml:9-12]()]].
3. **Notification**: Uses `macmade/action-slack@v1.0.0` to post build results (success or failure) to the `#ci` Slack channel via webhook [[:github/workflows/ci-mac.yaml:21-29]()].

```mermaid
graph TD
    PushEvent["Push Event"] --> MatrixJob["GitHubActionsJob:ci"]
    
    subgraph MatrixStrategy ["Matrix Strategy (ci-mac.yaml)"]
        CLI_D["dyld_cache_extract / Debug"]
        CLI_R["dyld_cache_extract / Release"]
        GUI_D["DCE-GUI / Debug"]
        GUI_R["DCE-GUI / Release"]
    end

    MatrixJob --> CLI_D
    MatrixJob --> CLI_R
    MatrixJob --> GUI_D
    MatrixJob --> GUI_R

    CLI_D --> CheckoutStep["actions/checkout@v1"]
    CLI_R --> CheckoutStep
    GUI_D --> CheckoutStep
    GUI_R --> CheckoutStep

    CheckoutStep --> BuildStep["macmade/action-xcodebuild@v1.0.0"]
    BuildStep --> SlackStep["macmade/action-slack@v1.0.0"]
    SlackStep --> SlackChannel["Slack Channel: #ci"]

    classDef default font-family:monospace;
```
*Figure 5.3.1: CI Workflow Matrix and Execution Pipeline.*

Sources: [.github/workflows/ci-mac.yaml:1-28]()

---

## 2. Licensing and Open Source Governance

### MIT License
The project is distributed under the terms of the MIT License, protecting software usage, modification, and distribution rights while disclaiming warranties [[:LICENSE:1-21]()].
* **Copyright Holder**: Jean-David Gadina (`www.xs-labs.com`) [[:LICENSE:3-3]()].
* **Permissions**: Commercial use, modification, distribution, and private use.

Sources: [LICENSE:1-21]()

### Code of Conduct
Community engagement is governed by the Contributor Covenant Code of Conduct (version 2.0) [[:CODE_OF_CONDUCT.md:1-129]()]. It outlines explicit behavioral standards, enforcement responsibilities, and an impact-based moderation ladder managed by project leaders at `xs-labs.com` [[:CODE_OF_CONDUCT.md:39-64]()]:
1. **Correction**: Private written warning for minor infractions [[:CODE_OF_CONDUCT.md:74-81]()].
2. **Warning**: Temporary communication restrictions [[:CODE_OF_CONDUCT.md:83-94]()].
3. **Temporary Ban**: Banned from interaction for a specified duration [[:CODE_OF_CONDUCT.md:95-105]()].
4. **Permanent Ban**: Permanent expulsion for repeated or severe harassment [[:CODE_OF_CONDUCT.md:106-114]()].

Sources: [CODE_OF_CONDUCT.md:1-128]()

### Project Funding
Financial sponsorship and funding configuration are established via GitHub Sponsors integration [[:.github/FUNDING.yml:1-2]()].
* **Config Entity**: `github: macmade` [[:.github/FUNDING.yml:1-1]()].

Sources: [.github/FUNDING.yml:1]()

```mermaid
graph TD
    RootGovernance["Repository Governance"] --> LicenseFile["LICENSE: MIT License"]
    RootGovernance --> ConductFile["CODE_OF_CONDUCT.md: Contributor Covenant v2.0"]
    RootGovernance --> FundingFile[".github/FUNDING.yml: GitHub Sponsors"]

    ConductFile --> EnforcementLadder["Enforcement Ladder"]
    EnforcementLadder --> Level1["1. Correction"]
    EnforcementLadder --> Level2["2. Warning"]
    EnforcementLadder --> Level3["3. Temporary Ban"]
    EnforcementLadder --> Level4["4. Permanent Ban"]

    classDef default font-family:monospace;
```
*Figure 5.3.2: Governance and Compliance Document Hierarchy.*

Sources: [LICENSE:1-21](), [CODE_OF_CONDUCT.md:1-128](), [.github/FUNDING.yml:1]()

---

## 3. Version Control Exclusions (`.gitignore`)

The `.gitignore` configuration excludes platform-specific temporary files, editor metadata, and user workspace states from being committed to version control [[:.gitignore:1-38]()].

| Category | Excluded Patterns / Directories | Source Reference |
| :--- | :--- | :--- |
| **macOS System** | `.DS_Store`, `.Trashes`, `Icon?`, `._*`, `.Spotlight-V100` | [.gitignore:1-11]() |
| **Windows System** | `Thumbs.db` | [.gitignore:13-14]() |
| **Xcode User Data** | `*.pbxuser`, `*.mode1v3`, `*.mode2v3`, `*.perspectivev3`, `*.xccheckout`, `*.profraw`, `xcuserdata` (exceptions made for default templates) | [.gitignore:16-27]() |
| **Visual Studio** | `*.suo`, `*.sdf`, `*.opensdf`, `*.vcxproj.user`, `*.csproj.user`, `*.VC.db`, `*.VC.opendb`, `ipch` | [.gitignore:29-37]() |

Sources: [.gitignore:1-37]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE-GUI/Classes/FileWindowController.m](DCE-GUI/Classes/FileWindowController.m)
- [DCE/include/DCE/CacheFile.hpp](DCE/include/DCE/CacheFile.hpp)
- [DCE/include/DCE/Objective-C/DCECacheFile.h](DCE/include/DCE/Objective-C/DCECacheFile.h)
- [DCE/include/DCE/Objective-C/DCEImageInfo.h](DCE/include/DCE/Objective-C/DCEImageInfo.h)
- [DCE/source/CacheFile.cpp](DCE/source/CacheFile.cpp)
- [DCE/source/Objective-C/DCECacheFile.mm](DCE/source/Objective-C/DCECacheFile.mm)

</details>



## Purpose and Scope

This page provides comprehensive technical definitions for core concepts, system architecture components, design patterns, data structures, and enums used throughout the `dyld_cache_extract` codebase. Each entry details its role in the system and provides direct code pointers to its implementation in the C++ core library (`libDCE.a`), the Objective-C bridge layer, or the Cocoa GUI application.

---

## Core Architectural Concepts

### dyld Shared Cache
A single pre-linked, optimized file containing multiple dynamic libraries (dylibs) and bundles provided by macOS (`/var/db/dyld/`). It reduces launch times and memory footprints by sharing common system libraries across processes.
- **Code Pointers:** `[DCE/include/DCE/CacheFile.hpp:44-79]()`, `[DCE/source/CacheFile.cpp:46-76]()`
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:44-79]()`, `[DCE/source/CacheFile.cpp:46-76]()`

### DCE (dyld_cache_extract)
The primary namespace and project identifier for the C++ parsing and extraction engine (`libDCE.a`), along with its associated command-line interface and macOS application targets.
- **Code Pointers:** `[DCE/include/DCE/CacheFile.hpp:42-80]()`, `[DCE/source/Objective-C/DCECacheFile.mm:44-256]()`
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:42-80]`, `[DCE/source/Objective-C/DCECacheFile.mm:44-256]()`

### PIMPL Idiom (Pointer to Implementation)
A C++ design pattern used extensively in `libDCE.a` to decouple class interfaces from their implementations, eliminate build-time dependencies, and ensure binary compatibility. Implemented via the `XS::PIMPL` helper library.
- **Code Pointers:** `[DCE/source/CacheFile.cpp:46-76]()`, `[DCE/include/DCE/CacheFile.hpp:40-40]()`
- **Sources:** `[DCE/source/CacheFile.cpp:46-76]()`, `[DCE/include/DCE/CacheFile.hpp:40-40]()`

---

## Data Structures and Mappings

### Mapping Info (`MappingInfo`)
Represents a virtual memory region mapping defined within the dyld shared cache header, mapping file offsets to memory addresses and protection flags.
- **Code Pointers:** `[DCE/include/DCE/CacheFile.hpp:72-72]()`, `[DCE/source/CacheFile.cpp:74-74]()`
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:72-72]`, `[DCE/source/CacheFile.cpp:74-74]()`

### Image Info (`ImageInfo` / `DCEImageInfo`)
Metadata describing an individual Mach-O image (dylib or bundle) embedded inside the shared cache, tracking properties such as its load address, inode, modification timestamp, and disk file path.
- **Code Pointers:** `[DCE/include/DCE/CacheFile.hpp:71-71]`, `[DCE/include/DCE/Objective-C/DCEImageInfo.h:39-51]()`
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:71-71]`, `[DCE/include/DCE/Objective-C/DCEImageInfo.h:39-51]()`

### LINKEDIT Segment (`__LINKEDIT`)
A critical Mach-O segment containing raw link-edit data (symbol tables, string tables, relocation entries, and dynamic loader info) that must be relocated and reconstructed when extracting individual dylibs out of a monolithic shared cache.
- **Code Pointers:** `[DCE/source/CacheFile.cpp:158-211]()`
- **Sources:** `[DCE/source/CacheFile.cpp:158-211]()`

---

## Enums and Policies

### Duplicate Handling Enums
Policies governing file extraction behavior when a destination file already exists on disk. Supported behaviors include stopping execution, skipping the file, or overwriting it.

| Enum (C++) | Enum (Objective-C) | Value | Description |
| :--- | :--- | :--- | :--- |
| `ExtractDuplicateHandlingStop` | `DCECacheFileExtractDuplicateHandlingStop` | `0` | Aborts the extraction process immediately. |
| `ExtractDuplicateHandlingSkip` | `DCECacheFileExtractDuplicateHandlingSkip` | `1` | Skips extracting the current conflicting item. |
| `ExtractDuplicateHandlingOverwrite` | `DCECacheFileExtractDuplicateHandlingOverwrite` | `2` | Overwrites the existing file on disk. |

- **Code Pointers:** `[DCE/include/DCE/CacheFile.hpp:48-54]`, `[DCE/include/DCE/Objective-C/DCECacheFile.h:42-48]()`
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:48-54]`, `[DCE/include/DCE/Objective-C/DCECacheFile.h:42-48]()`

---

## Natural Language Space to Code Entity Bridges

The following diagrams bridge high-level architectural terminology to their exact concrete code representations in `libDCE.a` and the Objective-C bridging layer.

### Diagram: Core Engine Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        CacheFileConcept["Cache File Parser"]
        ImageInfoConcept["Embedded Image Metadata"]
        MappingConcept["Memory Mapping Region"]
        StreamConcept["Binary Reader Utility"]
    end

    subgraph "Code Entity Space"
        CacheFileClass["DCE::CacheFile"]
        ImageInfoClass["DCE::ImageInfo"]
        MappingInfoClass["DCE::MappingInfo"]
        BinaryStreamClass["DCE::BinaryStream"]
    end

    CacheFileConcept --> CacheFileClass
    ImageInfoConcept --> ImageInfoClass
    MappingConcept --> MappingInfoClass
    StreamConcept --> BinaryStreamClass
```
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:44-79]()`, `[DCE/source/CacheFile.cpp:46-76]()`

### Diagram: Objective-C Bridge and Extraction Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        ObjCWrapper["Objective-C Cache Wrapper"]
        DuplicatePolicy["Extraction Duplicate Policy"]
        ExtractionTrigger["Extract Image Method"]
    end

    subgraph "Code Entity Space"
        DCECacheFileObjC["DCECacheFile"]
        DuplicateEnum["DCECacheFileExtractDuplicateHandling"]
        ExtractMethod["-extractImage:toDirectory:duplicateHandler:"]
    end

    ObjCWrapper --> DCECacheFileObjC
    DuplicatePolicy --> DuplicateEnum
    ExtractionTrigger --> ExtractMethod
```
- **Sources:** `[DCE/include/DCE/Objective-C/DCECacheFile.h:42-74]()`, `[DCE/source/Objective-C/DCECacheFile.mm:44-256]()`